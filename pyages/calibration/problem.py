# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1
# This file validates observations and prepares their tracer histories and LPM
# once for all fitting algorithms. It then provides the shared objective,
# systematic exploration, and target identity used throughout calibration.

"""Scientific state and objective shared by calibration methods.

``CalibrationProblem`` is the boundary between input preparation and search
algorithms.  It constructs one LPM and one ordered collection of tracer
convolutions, validates observation units, resolves missing uncertainties, and
exposes the prepared forward calculation independently from residual scoring.
The historical chi-square objective remains the fixed target consumed by the
existing optimizers and posterior samplers.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from copy import deepcopy
from pathlib import Path
from typing import TYPE_CHECKING

import numpy as np
import numpy.typing as npt

import pyages.calibration.target_signature as target_signatures
from pyages.calibration.exploration.systematic import SystematicSampling
from pyages.calibration.objective import squared_normalized_residuals
from pyages.config.runtime import DisplayOptions
from pyages.convolution import ConvolutionTracers
from pyages.convolution.settings import ConvolutionSettings
from pyages.lpm.factory import build_lpm

if TYPE_CHECKING:
    from pyages.concentrations import Concentrations
    from pyages.lpm.core.lpm_base import LpmBase
    from pyages.tracer.protocols import BatchConvolutionTracerProtocol


def resolve_observation_errors(
    observations: Concentrations,
    *,
    tracer_data_directory: str | Path | None = None,
    tracer_objects: Iterable[BatchConvolutionTracerProtocol] | None = None,
    missing_error_relative_fraction: float = 0.01,
    convolution_settings: ConvolutionSettings | None = None,
) -> ConvolutionTracers:
    """Validate units and resolve zero errors from uniform response scales.

    This is the shared scientific input boundary used by calibration and by
    workflows that must persist or analyse the exact effective uncertainties
    before constructing a :class:`CalibrationProblem`.  ``tracer_objects`` is
    used for responses that were constructed together and cannot be recovered
    as independent catalogue names.
    """
    observation_names = observations.observation_tracer_names()
    if tracer_objects is None:
        tracers = ConvolutionTracers(
            names=observation_names,
            date=observations.frame["date"],
            tracer_data_dir=tracer_data_directory,
            grid_settings=convolution_settings,
        )
    else:
        if tracer_data_directory is not None:
            raise ValueError(
                "tracer_data_directory cannot be combined with tracer_objects"
            )
        tracers = ConvolutionTracers.from_tracers(
            tracer_objects,
            date=observations.frame["date"],
            grid_settings=convolution_settings,
        )
        if tracers.tracer_names() != observation_names:
            raise ValueError(
                "Tracer objects must match observation rows in the same order: "
                f"{tracers.tracer_names()} != {observation_names}"
            )
    tracers.validate_observation_units(observations)
    observations.fill_missing_errors_from_scales(
        tracers.response_scales_at_sampling_dates(),
        fraction=missing_error_relative_fraction,
    )
    errors = observations.frame["error"].to_numpy(dtype=float)
    if np.any(errors <= 0.0) or not np.all(np.isfinite(errors)):
        raise ValueError(
            "Observation errors must be finite and strictly positive after "
            "resolving missing values"
        )
    return tracers


class CalibrationProblem:
    """Observations, LPM and tracers required by a calibration.

    A problem is prepared once, then passed to deterministic
    :func:`~pyages.calibration.inversion.invert_lpm` or a workflow method such
    as :class:`Simplex` or :class:`MetropolisHastings`. It owns the physical
    forward calculation and historical chi-square target, but the public
    deterministic objective choice belongs to :class:`ObjectiveSpec`.
    Systematic exploration is available through :attr:`sampling` but is not a
    parent class of the problem.
    """

    def __init__(
        self,
        observations: Concentrations,
        lpm_type: str,
        *,
        display_options: DisplayOptions | None = None,
        lpm_directory: str | Path | None = None,
        tracer_data_directory: str | Path | None = None,
        tracer_objects: Iterable[BatchConvolutionTracerProtocol] | None = None,
        missing_error_relative_fraction: float = 0.01,
        sample_count: int = 1000,
        explore_objective: bool = True,
        explore_reachable: bool = True,
        fixed_parameters: Mapping[str, float] | None = None,
        convolution_settings: ConvolutionSettings | None = None,
    ) -> None:
        """Store calibration inputs without preparing scientific objects yet.

        Construction is deliberately cheap.  ``tracer_objects`` may contain
        already constructed coupled responses in exact observation-row order;
        it is mutually exclusive with ``tracer_data_directory``. Call
        :meth:`prepare` or
        :meth:`initialize` before passing the problem to a calibration method.
        Systematic parameter-space exploration is allocated lazily through
        :attr:`sampling` because ordinary calibrations do not need its grid.
        """
        self.observations = observations
        self.lpm_type = lpm_type
        self.lpm_directory = Path(lpm_directory) if lpm_directory is not None else None
        self.tracer_data_directory = (
            Path(tracer_data_directory) if tracer_data_directory is not None else None
        )
        self.tracer_objects = (
            tuple(tracer_objects) if tracer_objects is not None else None
        )
        if self.tracer_objects is not None and self.tracer_data_directory is not None:
            raise ValueError(
                "tracer_data_directory cannot be combined with tracer_objects"
            )
        self.missing_error_relative_fraction = missing_error_relative_fraction
        self.sample_count = sample_count
        self.explore_objective = explore_objective
        self.explore_reachable = explore_reachable
        self.fixed_parameters = dict(fixed_parameters or {})
        self.convolution_settings = convolution_settings
        self.display_options = display_options or DisplayOptions()

        self.lpm: LpmBase | None = None
        self.tracers: ConvolutionTracers | None = None
        self._sampling: SystematicSampling | None = None
        self._prepared = False
        self._prepared_observations_frame = None

    def prepare(self) -> CalibrationProblem:
        """Initialize and return this problem for fluent construction."""
        self.initialize()
        return self

    @property
    def is_prepared(self) -> bool:
        """Whether the scientific model and tracer convolutions are ready."""
        return self._prepared

    @property
    def sampling(self) -> SystematicSampling:
        """Create and return this problem's optional systematic exploration."""
        self.ensure_prepared()
        if self._sampling is None:
            self._sampling = self._build_sampling()
        return self._sampling

    def _build_sampling(self) -> SystematicSampling:
        """Build systematic exploration only when a caller requests it."""
        return SystematicSampling(
            self.lpm_type,
            self.observations.observation_tracer_names(),
            date=self.observations.frame["date"],
            observations=self.observations,
            sample_count=self.sample_count,
            explore_objective=self.explore_objective,
            explore_reachable=self.explore_reachable,
            display_options=self.display_options,
            lpm_directory=self.lpm_directory,
            tracer_data_directory=self.tracer_data_directory,
            tracer_objects=self.tracer_objects,
            grid_settings=self.convolution_settings,
        )

    def initialize(self) -> None:
        """Build and cross-check the forward model required by calibration.

        The order of these operations is part of the scientific contract:
        units are checked before missing errors are inferred, and tracer
        convolutions are prepared only after the observation boundary is
        valid.  Reinitialization replaces any cached systematic exploration.
        """
        # Publish no partial state if any preparation step fails.
        self._prepared = False
        self.lpm = None
        self.tracers = None
        self._prepared_observations_frame = None
        self._sampling = None

        # Model parameters and calibration ranges come from the selected LPM.
        lpm = build_lpm(self.lpm_type, self.lpm_directory)
        lpm.configure_fixed_parameters(self.fixed_parameters)
        # Preserve observation row order and resolve zero uncertainty
        # placeholders once, never inside an optimizer or MCMC transition.
        tracers = resolve_observation_errors(
            self.observations,
            tracer_data_directory=self.tracer_data_directory,
            tracer_objects=self.tracer_objects,
            missing_error_relative_fraction=self.missing_error_relative_fraction,
            convolution_settings=self.convolution_settings,
        )
        tracers.prepare(lpm)

        # Commit the fully prepared scientific state atomically. The dataframe
        # snapshot detects later row, value, unit, or uncertainty mutations.
        self.lpm = lpm
        self.tracers = tracers
        self._prepared_observations_frame = self.observations.frame.copy(deep=True)
        self._prepared = True

    def ensure_prepared(self) -> None:
        """Raise a clear error when the problem has not been initialized."""
        if not self.is_prepared:
            raise RuntimeError(
                "CalibrationProblem.initialize() must be called before calibration."
            )
        assert self._prepared_observations_frame is not None
        if not self.observations.frame.equals(self._prepared_observations_frame):
            raise RuntimeError(
                "Observations changed after CalibrationProblem.initialize(); "
                "prepare a new problem from the modified observations."
            )

    def clone_prepared(
        self,
        *,
        display_options: DisplayOptions | None = None,
    ) -> CalibrationProblem:
        """Create an independent problem over the same prepared target.

        The returned problem owns a deep copy of the mutable LPM, fresh
        convolution evaluators, a fresh observation snapshot, and no lazily
        allocated systematic sampling. Immutable tracer grids and their loaded
        tracer inputs are reused, avoiding repeated file reads and numerical
        preparation when several chains target the same data.

        ``display_options`` may select a chain-specific output directory. When
        omitted, the current display settings are copied. The observations
        remain the common input object and are protected by the same mutation
        check as an ordinarily prepared problem.
        """
        self.ensure_prepared()
        assert self.lpm is not None
        assert self.tracers is not None
        assert self._prepared_observations_frame is not None

        clone = CalibrationProblem(
            self.observations,
            self.lpm_type,
            display_options=deepcopy(
                self.display_options if display_options is None else display_options
            ),
            lpm_directory=self.lpm_directory,
            tracer_data_directory=self.tracer_data_directory,
            tracer_objects=self.tracer_objects,
            missing_error_relative_fraction=self.missing_error_relative_fraction,
            sample_count=self.sample_count,
            explore_objective=self.explore_objective,
            explore_reachable=self.explore_reachable,
            fixed_parameters=self.fixed_parameters,
            convolution_settings=self.convolution_settings,
        )
        clone.lpm = deepcopy(self.lpm)
        clone.tracers = self.tracers.clone_prepared()
        clone._prepared_observations_frame = self._prepared_observations_frame.copy(
            deep=True
        )
        clone._prepared = True
        return clone

    def prepared_observation_arrays(self) -> tuple[np.ndarray, np.ndarray]:
        """Return detached concentration and uncertainty vectors.

        Both arrays follow ``observations.observation_keys()`` order and come
        from the immutable preparation snapshot, not from a subsequently
        replaced DataFrame. Mutating either returned array cannot change the
        problem.
        """
        self.ensure_prepared()
        assert self._prepared_observations_frame is not None
        return (
            self._prepared_observations_frame["concentration"].to_numpy(
                dtype=float, copy=True
            ),
            self._prepared_observations_frame["error"].to_numpy(dtype=float, copy=True),
        )

    def target_signature(self) -> target_signatures.CalibrationTargetSignature:
        """Return the immutable scientific identity of this prepared problem.

        The signature is recalculated from the resolved model, effective
        ordered observations, and prepared tracer grids. Consequently callers
        can compare independently constructed problems immediately before a
        numerical method starts, while reporting-only state such as display
        directories cannot create a false mismatch.
        """
        self.ensure_prepared()
        assert self.lpm is not None
        assert self.tracers is not None
        return target_signatures.build_calibration_target_signature(
            self.lpm,
            self.observations,
            self.tracers,
        )

    def objective_function(
        self,
        parameters,
        observed_values,
        observed_errors,
        *,
        return_concentrations: bool = False,
    ):
        r"""Evaluate chi-square for one LPM parameter vector.

        For ordered observations :math:`y_i`, forward predictions
        :math:`m_i(\theta)`, and finite positive one-sigma errors
        :math:`\sigma_i`, this returns

        .. math::

           \chi^2(\theta)=\sum_i
           \left[\frac{m_i(\theta)-y_i}{\sigma_i}\right]^2.

        Errors are assumed independent and Gaussian. Calibration ranges and
        priors are handled by calibration methods, not here. The modeled values
        are always produced by the physical forward model; optimizer-specific
        penalties are not hidden in concentrations.

        Parameters
        ----------
        parameters : array-like
            LPM parameters in ``lpm.get_param_names()`` order and native units.
        observed_values, observed_errors : array-like
            Concentrations and one-sigma uncertainties in matching tracer order
            and units.
        return_concentrations : bool
            Also return modeled concentrations when true.

        Returns
        -------
        float or tuple
            Dimensionless chi-square, optionally paired with modeled
            concentrations.

        Notes
        -----
        Persisted result tables retain the schema field ``obj_function`` for
        :math:`\sqrt{\chi^2/n}`. Systematic maps use the explicit field
        ``half_log_chi_square`` for :math:`0.5\log(\chi^2)`.

        """
        self.ensure_prepared()
        assert self.lpm is not None
        return self.objective_function_for_lpm(
            self.lpm,
            parameters,
            observed_values,
            observed_errors,
            return_concentrations=return_concentrations,
        )

    def predict(self, parameters: npt.ArrayLike) -> list[float]:
        """Evaluate the prepared forward model for one parameter vector.

        This method deliberately performs no residual aggregation. Deterministic
        inversion can therefore apply several objective definitions to exactly
        the same physical predictions. The committed problem LPM is updated to
        the supplied parameters, matching the historical objective behavior.

        Parameters
        ----------
        parameters
            Numeric values in ``lpm.get_param_names()`` order and native units.

        Returns
        -------
        list of float
            One modeled concentration per prepared observation, in
            ``observations.observation_keys()`` order and declared units.

        Notes
        -----
        Use :meth:`predict_for_lpm` with a private LPM copy when evaluating a
        proposal that must not mutate the problem's committed model.
        """
        self.ensure_prepared()
        assert self.lpm is not None
        return self.predict_for_lpm(self.lpm, parameters)

    def predict_for_lpm(
        self,
        lpm: LpmBase,
        parameters: npt.ArrayLike,
    ) -> list[float]:
        """Evaluate the forward model with an explicitly supplied working LPM.

        Callers that require isolation, including deterministic inversion and
        posterior proposals, supply a private LPM copy so the problem's
        committed model is not mutated during candidate evaluation.

        Parameters
        ----------
        lpm
            Working model to configure. This object is mutated in place.
        parameters
            Numeric values in ``lpm.get_param_names()`` order and native units.

        Returns
        -------
        list of float
            Modeled concentrations in prepared observation order.

        Notes
        -----
        The supplied LPM must represent the same model family as the prepared
        problem. The method reuses the problem's prepared tracer convolutions;
        it does not validate or copy an unrelated model on the caller's behalf.
        """
        self.ensure_prepared()
        return self._predict_for_lpm_prepared(lpm, parameters)

    def _predict_for_lpm_prepared(
        self,
        lpm: LpmBase,
        parameters: npt.ArrayLike,
    ) -> list[float]:
        """Run the already prepared forward model without repeating guards.

        This protected hot path is bound only after :meth:`ensure_prepared`
        succeeds. Public callers continue to use :meth:`predict_for_lpm`,
        which checks observation immutability on every independent call.
        """
        assert self.tracers is not None
        lpm.set_param_from_array(parameters)
        return self.tracers.convolve(lpm)

    def _predict_for_current_lpm_prepared(self, lpm: LpmBase) -> list[float]:
        """Run the prepared forward model after a caller has set the LPM.

        Posterior sampling uses this narrower hot path after atomically checking
        calibration bounds and applying a proposal to its private LPM copy.
        """
        assert self.tracers is not None
        return self.tracers.convolve(lpm)

    def objective_function_for_lpm(
        self,
        lpm: LpmBase,
        parameters,
        observed_values,
        observed_errors,
        *,
        return_concentrations: bool = False,
    ):
        r"""Evaluate historical chi-square on an explicitly supplied LPM.

        The supplied model is the only mutable object changed by this method.
        Samplers use a private candidate LPM so a proposal cannot alter the
        problem's committed model before the transition is accepted.

        This method always computes
        :math:`\sum_i[(m_i-y_i)/\sigma_i]^2`; it does not consult
        :class:`ObjectiveSpec`. Use :meth:`predict_for_lpm` followed by
        ``ObjectiveSpec.evaluate()`` for a configurable deterministic score.
        """
        self.ensure_prepared()
        errors = np.asarray(observed_errors, dtype=float)
        if np.any(errors <= 0.0) or not np.all(np.isfinite(errors)):
            raise ValueError("Calibration errors must be finite and strictly positive.")
        modeled = self.predict_for_lpm(lpm, parameters)
        objective = float(
            np.sum(squared_normalized_residuals(observed_values, modeled, errors))
        )
        if return_concentrations:
            return objective, modeled
        return objective

    def analyze(self, results=None) -> None:
        """Run the optional systematic reachable/objective analysis."""
        self.sampling.analyze(results)


__all__ = [
    "CalibrationProblem",
    "resolve_observation_errors",
]
