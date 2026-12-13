# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1
# This file gathers the questions every water-age model must answer in the same
# way: probabilities, characteristic ages, parameters, and calibration limits.

"""Give every LPM the same scientific and practical vocabulary.

An exponential model, a Dirac model, and a shape-free model describe water ages
very differently. The rest of PyAges should nevertheless be able to ask each of
them the same questions:

* What are your current parameters and units?
* Is this proposed parameter set scientifically valid?
* What fraction of water is younger than a chosen age?
* What are the mean age, spread, and main quantiles (ages below which a chosen
  fraction of the water lies)?
* How should your age distribution be combined with a tracer history?

``LpmBase`` defines those shared questions and performs the checks common to all
models. Each particular model supplies only the answers specific to its
distribution.

For a first reading, follow this order inside the class:

1. construction and current parameters;
2. ``pdf``, ``cdf``, ``mean``, and ``std``;
3. initial values, domains, and calibration ranges;
4. quantiles and summary ages;
5. plotting and sample-loading conveniences.
"""

from __future__ import annotations

import abc
from collections.abc import Mapping
from pathlib import Path
from typing import TYPE_CHECKING, Any, ClassVar

import numpy as np
import numpy.typing as npt
import pandas as pd
from scipy import optimize

from pyages.lpm.core.convolution_strategy import ConvolutionStrategy
from pyages.lpm.core.parameter_manager import ParameterManager

if TYPE_CHECKING:
    from pyages.lpm.extensions import LpmProvenance


class LpmBase(abc.ABC):
    """Define the questions every groundwater transit-time model must answer.

    In practical terms, an LPM answers "what fraction of sampled water entered
    the system approximately *t* years ago?" It represents that answer as a
    probability distribution of non-negative transit times. Convolution then
    combines this age distribution with the historical tracer input to predict
    a concentration at the sampling date.

    Each particular model provides the probability density, cumulative
    distribution, mean, and standard deviation. Continuous models also provide
    the water fraction and the age-weighted water fraction up to a chosen age.
    The latter is called a *partial first moment* in the method names below; it
    lets the tracer calculation remain accurate over time intervals.

    Two sources of parameter information should not be confused:

    * :attr:`p` contains the values used by the model right now;
    * ``params.yaml`` contains the validity rules, search intervals, and
      suggested starting values used during calibration.

    Constructing the LPM connects these two descriptions and rejects mismatched
    parameter names, units, or mathematically invalid values.

    Parameters
    ----------
    name : str
        Registered model identifier. It must match the model directory and
        the ``model`` represented by ``params.yaml``.
    parameter_values : dict[str, float]
        Current model parameters. Their insertion order becomes the fixed
        reference order used in calibration arrays.
    parameter_units : dict[str, str]
        Physical unit associated with each model parameter.
    directory_lpm : str or pathlib.Path
        Root directory containing ``<name>/params.yaml``.

    Attributes
    ----------
    name : str
        Registered model identifier.
    p : dict[str, float]
        Current parameter values, which can be changed during calibration.
        Their order is the fixed reference order for unnamed arrays.
    convolution_strategy : ConvolutionStrategy
        Algorithm used to convolve this distribution with a tracer response.

    Raises
    ------
    ValueError
        If the directory or parameter description is invalid.
    FileNotFoundError
        If the model parameter file cannot be found.
    """

    # Most LPMs spread water over a continuous range of ages. Point-mass and
    # mixed models replace this choice with their appropriate calculation route.
    convolution_strategy: ClassVar[ConvolutionStrategy] = ConvolutionStrategy.CONTINUOUS

    def __init__(
        self,
        name: str,
        parameter_values: Mapping[str, float],
        parameter_units: Mapping[str, str],
        directory_lpm: str | Path | None,
    ) -> None:
        """Create a model only after its values and YAML rules agree.

        For example, ``ExponentialShiftedLpm(mu=10, shift=30)`` first records
        the ordered values ``{"mu": 10, "shift": 30}``. It then loads
        ``<directory_lpm>/exp_shifted/params.yaml`` and checks that the file
        declares the same two names, compatible units, and domains containing
        those values. This fails early if the wrong parameter directory was
        selected or if a constructor value would make the equations invalid.

        The YAML ``init`` values do not silently replace the constructor values.
        They remain explicit calibration starts available through
        :meth:`param_init` and :meth:`load_initial_parameters`.
        """
        if directory_lpm is None:
            raise ValueError("directory_lpm must be provided, got None")

        parameter_names = list(parameter_values)
        if set(parameter_units) != set(parameter_names):
            missing = sorted(set(parameter_names) - set(parameter_units))
            extra = sorted(set(parameter_units) - set(parameter_names))
            raise ValueError(
                "parameter_units must match parameter_values "
                f"(missing={missing}, extra={extra})"
            )
        if any(
            not isinstance(unit, str) or not unit.strip()
            for unit in parameter_units.values()
        ):
            raise ValueError("LPM parameter units must be non-empty strings")
        if any(unit != unit.strip() for unit in parameter_units.values()):
            raise ValueError(
                "LPM parameter units must not contain leading or trailing whitespace"
            )
        try:
            finite_parameters = all(
                np.isfinite(float(value)) for value in parameter_values.values()
            )
        except (TypeError, ValueError):
            finite_parameters = False
        if not finite_parameters:
            raise ValueError("LPM parameters must be finite numeric values")

        self.name = name
        # Keep the human-readable name order. It will give meaning to positions
        # in the unnamed arrays exchanged with calibration algorithms.
        self.p = dict(parameter_values)
        self.__u = dict(parameter_units)
        # Calibration normally exposes every scientific parameter. A workflow
        # may later pin a subset without removing those values from ``p``:
        # model formulas continue to see the complete state while optimizers
        # and samplers exchange only the remaining free coordinates.
        self._calibration_parameter_names = list(parameter_names)
        self._calibration_fixed_parameters: dict[str, float] = {}
        self._directory_lpm = Path(directory_lpm).expanduser().resolve()
        self._provenance: LpmProvenance | None = None
        self._param_manager = ParameterManager(
            model_name=name,
            directory_lpm=self._directory_lpm,
            parameter_names=parameter_names,
            parameter_units=self.__u,
        )
        if not self._param_manager.param_within_domain(self.p):
            raise ValueError(
                f"LPM parameters are outside the mathematical domain for {name!r}"
            )

    @abc.abstractmethod
    def pdf(self, t: npt.ArrayLike) -> npt.ArrayLike:
        """Describe how strongly each requested water age is represented.

        For a continuous LPM, a larger density means that ages near ``t`` carry
        more probability. A density is not itself a percentage; probabilities
        are obtained by integrating it over an age interval.

        Parameters
        ----------
        t : array-like
            Scalar or array of transit times in years.

        Returns
        -------
        float or numpy.ndarray
            Density values with the same shape as ``t``.
        """
        raise NotImplementedError

    @abc.abstractmethod
    def mean(self) -> float:
        """Return the probability-weighted average water age in years.

        Particular models should use an exact formula, when available, or the
        statistic supplied by their probability distribution. A value merely
        estimated from the points used for a plot would be less accurate.
        """
        raise NotImplementedError

    @abc.abstractmethod
    def std(self) -> float:
        """Return how widely water ages are spread around their mean, in years.

        The value is the population standard deviation of the complete
        distribution and must be consistent with the parameters currently
        stored in :attr:`p`.
        """
        raise NotImplementedError

    def random_uniform(self, rng: np.random.Generator | None = None) -> None:
        """Choose a random valid search value for every model parameter.

        Each value is drawn uniformly inside its calibration range. This is a
        convenient initialization experiment, not a draw from the scientific
        prior declared in YAML.

        Parameters
        ----------
        rng : numpy.random.Generator, optional
            Random generator. A new default generator is created when omitted.

        Notes
        -----
        This method changes the values stored in :attr:`p`.
        """
        ranges = tuple(self.get_calibration_ranges().values())
        if rng is None:
            rng = np.random.default_rng()
        param = [lower + (upper - lower) * rng.random() for lower, upper in ranges]
        self.set_param_from_array(param)

    def param_init(self) -> list[float]:
        """Return the YAML starting suggestion in the model's reference order.

        If :attr:`p` is ordered as ``mu, shift`` and YAML proposes ``mu=8`` and
        ``shift=20``, this method returns ``[8, 20]`` regardless of the order of
        entries in the file.

        Returns
        -------
        list[float]
            Initial parameter values ordered like :attr:`p`.

        Notes
        -----
        The current model is not modified.
        """
        initial = self._param_manager.initial_values()
        return [initial[name] for name in self._calibration_parameter_names]

    @property
    def lpm_data_directory(self) -> Path:
        """Return the effective root containing this model's parameter folder.

        The returned path is either the directory supplied with the selected
        model package or the directory explicitly chosen by the caller. It is
        the parent directory, not the model directory itself; the file used is
        ``lpm_data_directory / name / "params.yaml"``.

        This instance keeps the revision loaded during construction. Editing
        the file later affects only newly constructed models, which prevents a
        running calibration from changing its rules halfway through.
        """
        return self._directory_lpm

    @property
    def provenance(self) -> LpmProvenance | None:
        """Return the model's construction identity card, if one was recorded.

        The code calls this information *provenance*: it records where the
        model came from. :func:`pyages.lpm.build_lpm` stores the supplying
        package and version, the externally advertised Python object when
        applicable, the extension-format version, and the serial-number-like
        identifier of the parameter file. Creating a class directly leaves
        this value unset.
        """
        return self._provenance

    @property
    def _parameter_document_sha256(self) -> str:
        """Return the serial-number-like identifier of the checked YAML file."""
        return self._param_manager.parameters_sha256

    def parameter_document(self) -> dict[str, Any]:
        """Return a private copy of the YAML revision used for this model.

        This is useful when a report must show the exact configuration that
        accompanied model construction. The dictionary is detached from the
        model: changing it, or editing the source file later, cannot change the
        rules already held by this instance.
        """
        return self._param_manager.parameter_document()

    def configured_parameter_steps(self) -> dict[str, float]:
        """Return the Metropolis--Hastings move sizes read at model creation.

        Metropolis--Hastings is the sampling method abbreviated as ``MH`` in
        some configuration fields. A step controls how far it typically tries
        to move one parameter. It is neither a calibration limit nor a measure
        of prior uncertainty.
        """
        configured = self._param_manager.configured_steps()
        return {
            name: configured[name]
            for name in self._calibration_parameter_names
            if name in configured
        }

    def configured_parameter_priors(self) -> dict[str, dict[str, Any]]:
        """Return editable copies of assumptions made before using observations."""
        configured = self._param_manager.configured_priors()
        return {
            name: configured[name]
            for name in self._calibration_parameter_names
            if name in configured
        }

    def _normalized_fixed_parameters(
        self, fixed_parameters: Mapping[str, float]
    ) -> dict[str, float]:
        """Validate names and return finite fixed values in model order."""
        if not isinstance(fixed_parameters, Mapping):
            raise TypeError("fixed_parameters must be a mapping")
        unknown = sorted(set(fixed_parameters) - set(self.p))
        if unknown:
            raise ValueError(
                f"Unknown fixed parameters for {self.name!r}: {unknown}; "
                f"available parameters are {list(self.p)}"
            )
        if fixed_parameters and len(fixed_parameters) == len(self.p):
            raise ValueError(
                "At least one LPM parameter must remain free during calibration"
            )

        normalized: dict[str, float] = {}
        for name in self.p:
            if name not in fixed_parameters:
                continue
            raw_value = fixed_parameters[name]
            if isinstance(raw_value, (bool, np.bool_)):
                raise ValueError(f"Fixed parameter {name!r} must be a finite number")
            try:
                value = float(raw_value)
            except (TypeError, ValueError) as exc:
                raise ValueError(
                    f"Fixed parameter {name!r} must be a finite number"
                ) from exc
            if not np.isfinite(value):
                raise ValueError(f"Fixed parameter {name!r} must be a finite number")
            normalized[name] = value
        return normalized

    def configure_fixed_parameters(
        self,
        fixed_parameters: Mapping[str, float],
    ) -> None:
        """Pin selected model parameters for the lifetime of this LPM instance.

        Fixed values remain in :attr:`p` because the scientific equations need
        the complete model state. They disappear only from the ordered vectors,
        ranges, proposal metadata, and priors exposed to calibration methods.
        Calling this method with an empty mapping restores the ordinary
        all-parameters-free calibration view.
        """
        normalized = self._normalized_fixed_parameters(fixed_parameters)

        candidate = dict(self.p)
        candidate.update(normalized)
        if not self._param_manager.param_within_domain(candidate):
            raise ValueError(
                f"Fixed parameters are outside the mathematical domain for "
                f"{self.name!r}: {normalized}"
            )
        if not self._param_manager.param_within_calibration_range(candidate):
            raise ValueError(
                f"Fixed parameters are outside the calibration ranges for "
                f"{self.name!r}: {normalized}"
            )

        self.p.update(normalized)
        self._calibration_fixed_parameters = normalized
        self._calibration_parameter_names = [
            name for name in self.p if name not in normalized
        ]

    def calibration_fixed_parameters(self) -> dict[str, float]:
        """Return a detached ordered mapping of parameters pinned for calibration."""
        return dict(self._calibration_fixed_parameters)

    def _attach_provenance(self, provenance: LpmProvenance) -> None:
        """Attach the construction identity card exactly once."""
        if self._provenance is not None and self._provenance != provenance:
            raise RuntimeError("LPM provenance is already attached")
        self._provenance = provenance

    def fixed_scientific_state(self) -> Mapping[str, Any]:
        """Return scientific settings that are fixed and absent from ``p``.

        Most LPMs have no such settings. Models with fixed construction values
        or a fixed non-parametric shape provide them here so the construction
        identity card is complete. The result must contain only individual
        values, lists, or dictionaries that can be written reproducibly.
        """
        return {}

    def load_initial_parameters(self) -> None:
        """Replace every current parameter with its validated YAML start value.

        Values are applied in the reference order fixed by the constructor.
        The method changes :attr:`p` but does not reread the file from disk; it
        uses the checked rules retained when this model was created.
        """
        initial = self._param_manager.initial_values()
        self.p.update(
            {name: initial[name] for name in self._calibration_parameter_names}
        )
        self.p.update(self._calibration_fixed_parameters)

    def _complete_parameter_mapping(
        self,
        params: Mapping[str, float],
    ) -> dict[str, float]:
        """Expand one free-coordinate mapping with the configured fixed state."""
        provided = set(params)
        active = set(self._calibration_parameter_names)
        complete = set(self.p)
        if provided == active:
            candidate = dict(self._calibration_fixed_parameters)
            candidate.update(params)
        elif provided == complete:
            candidate = dict(params)
            if any(
                float(candidate[name]) != value
                for name, value in self._calibration_fixed_parameters.items()
            ):
                raise ValueError("Complete parameter mapping changes a fixed parameter")
        else:
            missing = sorted(active - provided)
            extra = sorted(provided - complete)
            raise ValueError(
                "Parameter names must match the free calibration parameters "
                f"(missing={missing}, extra={extra})"
            )
        return {name: float(candidate[name]) for name in self.p}

    def param_within_calibration_range(self, params: dict[str, float]) -> bool:
        """Return whether this calibration is allowed to explore the values.

        A scientifically valid value may still fail this narrower operational
        check. Use :meth:`param_within_domain` to ask only whether the model
        equations permit the values.

        Parameters
        ----------
        params : dict[str, float]
            Candidate values. Keys must exactly match :attr:`p`.

        Returns
        -------
        bool
            ``True`` only when every required name and value passes the checks.
        """
        try:
            candidate = self._complete_parameter_mapping(params)
        except (TypeError, ValueError):
            return False
        return self._param_manager.param_within_calibration_range(candidate)

    def param_within_domain(self, params: dict[str, float]) -> bool:
        """Return whether a complete named mapping satisfies every YAML domain.

        The mapping must contain exactly the model's parameter names and only
        finite numeric values. Open and closed minimum or maximum boundaries
        are evaluated according to the corresponding ``*_inclusive`` fields.
        """
        try:
            candidate = self._complete_parameter_mapping(params)
        except (TypeError, ValueError):
            return False
        return self._param_manager.param_within_domain(candidate)

    def _parameter_mapping_from_array(
        self,
        params: npt.ArrayLike,
    ) -> dict[str, float]:
        """Attach parameter names to one finite list of the expected length."""
        try:
            values = np.asarray(params, dtype=float)
        except (TypeError, ValueError) as exc:
            raise ValueError("LPM parameters must be numeric") from exc
        names = self._calibration_parameter_names
        expected_shape = (len(names),)
        if values.shape != expected_shape:
            raise ValueError(
                f"Expected parameter shape {expected_shape}, got {values.shape}"
            )
        if not np.all(np.isfinite(values)):
            raise ValueError("LPM parameters must be finite")
        return dict(zip(names, values.tolist(), strict=True))

    def param_within_calibration_range_array(self, params: npt.ArrayLike) -> bool:
        """Return whether an ordered vector lies in the calibration ranges.

        Parameters
        ----------
        params : array-like
            One-dimensional candidate values in the order of :attr:`p`.

        Returns
        -------
        bool
            ``True`` only for a correctly sized, finite vector in range.
        """
        try:
            candidate = self._parameter_mapping_from_array(params)
        except ValueError:
            return False
        return self.param_within_calibration_range(candidate)

    def _set_param_from_array_if_within_calibration_range(
        self,
        params: npt.ArrayLike,
    ) -> bool:
        """Validate calibration bounds and update the model in one hot-path pass.

        Fixed parameters have already been validated when they are configured,
        and every calibration range is constrained to its scientific domain by
        the parameter schema. The sampler can therefore avoid rebuilding and
        revalidating two complete parameter mappings for every proposal.
        """
        try:
            values = np.asarray(params, dtype=float)
        except (TypeError, ValueError):
            return False
        names = self._calibration_parameter_names
        if values.shape != (len(names),):
            return False

        candidate: dict[str, float] = {}
        for name, raw_value in zip(names, values, strict=True):
            value = float(raw_value)
            lower, upper = self._param_manager.get_calibration_range(name)
            if not np.isfinite(value) or value < lower or value > upper:
                return False
            candidate[name] = value
        self.p.update(candidate)
        return True

    def param_within_domain_array(self, params: npt.ArrayLike) -> bool:
        """Return whether an ordered finite vector satisfies all YAML domains.

        The vector must be one-dimensional, have exactly one value per model
        parameter, and follow the constructor-defined order exposed by
        :meth:`get_param_names`. Invalid shapes or values return ``False``.
        """
        try:
            candidate = self._parameter_mapping_from_array(params)
        except ValueError:
            return False
        return self.param_within_domain(candidate)

    @abc.abstractmethod
    def cdf(self, t: npt.ArrayLike) -> npt.ArrayLike:
        """Return the fraction of water whose transit time is at most ``t``.

        For example, ``cdf(20) == 0.75`` means that 75% of the modeled water is
        20 years old or younger.

        Implementations must accept scalar and array-like inputs, preserve the
        input shape, return values in ``[0, 1]``, and be nondecreasing with age.
        """
        raise NotImplementedError

    def cdf_and_partial_first_moment(
        self,
        t: npt.ArrayLike,
    ) -> tuple[npt.ArrayLike, npt.ArrayLike]:
        r"""Return the water fraction and age-weighted fraction up to ``t``.

        The first result answers "how much water is no older than ``t``?". The
        second also weights that water by age. Together, their differences at
        two age limits let convolution combine the LPM with a tracer-history
        segment accurately, without replacing the distribution by many tiny
        approximate points.

        For every age :math:`t`, this method returns

        .. math::

           F(t) = P(T \leq t)

        and

        .. math::

           M_1(t) = E[T\,1(T \leq t)].

        The continuous convolution engine uses both quantities to integrate a
        piecewise-linear tracer response without reconstructing the PDF.

        Parameters
        ----------
        t : array-like
            Scalar or array of transit times in years.

        Returns
        -------
        cdf : float or numpy.ndarray
            Cumulative probabilities with the same shape as ``t``.
        partial_first_moment : float or numpy.ndarray
            Raw partial first moments with the same shape as ``t``.

        Raises
        ------
        NotImplementedError
            If a continuous model does not provide this required calculation.

        Notes
        -----
        An implementation must accept either one age or several ages at once,
        and its first result must agree with :meth:`cdf`. Discrete and mixed
        models provide the different calculations required by their age
        distributions.
        """
        raise NotImplementedError(
            f"Continuous LPM '{self.name}' must implement "
            "cdf_and_partial_first_moment()"
        )

    @property
    def parameter_units(self) -> dict[str, str]:
        """Return an independent copy of units in the model's reference order.

        Mutating the returned dictionary cannot alter the model. Unit strings
        originate in the constructor and must correspond exactly to the keys
        in :attr:`p`.
        """
        return dict(self.__u)

    def _cdf_minus_p(self, t: float, p: float) -> float:
        """Measure how far the fraction younger than ``t`` is from target ``p``."""
        return self._cdf_scalar(t) - p

    def _cdf_scalar(self, t: float) -> float:
        """Ask a possibly array-oriented CDF for one ordinary numeric answer."""
        cdf_val = np.asarray(self.cdf(np.array([t], dtype=float)), dtype=float)
        if cdf_val.size != 1:
            raise ValueError(
                f"Expected scalar-compatible CDF output, got shape {cdf_val.shape}"
            )
        return float(cdf_val.reshape(-1)[0])

    @staticmethod
    def _validated_probabilities(p: npt.ArrayLike) -> np.ndarray:
        """Accept only genuine probabilities between zero and one."""
        try:
            probabilities = np.asarray(p, dtype=float)
        except (TypeError, ValueError) as exc:
            raise ValueError(f"Probabilities must be numeric, got {p!r}") from exc
        if np.any(~np.isfinite(probabilities)) or np.any(
            (probabilities < 0.0) | (probabilities > 1.0)
        ):
            raise ValueError(f"Probabilities must be finite and in [0, 1], got {p!r}")
        return probabilities

    def cdf_inv(self, p: npt.ArrayLike) -> npt.ArrayLike:
        """Find the age below which a requested fraction of water lies.

        For example, ``cdf_inv(0.5)`` is the median age: half of the modeled
        water is younger and half is older. The generic method tries increasing
        ages until the requested fraction is surrounded, then refines the age.
        Models with a direct formula may provide a faster implementation.

        Parameters
        ----------
        p : float
            Finite probability in the half-open interval ``[0, 1)``.

        Returns
        -------
        float
            Transit-time quantile in years.

        Raises
        ------
        ValueError
            If ``p`` is not scalar, finite, or in ``[0, 1)``.
        RuntimeError
            If the requested quantile cannot be bracketed before ``1e9`` years.
        """
        probabilities = self._validated_probabilities(p)
        if probabilities.ndim != 0:
            raise ValueError("The base cdf_inv implementation expects a scalar")
        probability = float(probabilities)
        if probability == 0.0:
            return 0.0
        if probability == 1.0:
            raise ValueError(f"cdf_inv expects 0 <= p < 1, got {probability}")

        lower = 0.0
        f_lower = self._cdf_minus_p(lower, probability)
        if f_lower >= 0.0:
            return lower

        upper = 10.0
        max_upper = 1.0e9
        f_upper = self._cdf_minus_p(upper, probability)
        while f_upper < 0.0 and upper < max_upper:
            upper *= 2.0
            f_upper = self._cdf_minus_p(upper, probability)

        if not np.isfinite(f_upper) or f_upper < 0.0:
            raise RuntimeError(
                f"Could not bracket cdf_inv(p={probability}) for model "
                f"'{self.name}' before t={upper}"
            )

        root = optimize.brentq(self._cdf_minus_p, lower, upper, args=(probability,))
        if isinstance(root, tuple):
            root = root[0]
        return float(root)

    def set_param_from_array(self, param: npt.ArrayLike) -> None:
        """Replace all current parameters from one ordered calibration array.

        For ``exp_shifted``, an array ``[10, 30]`` means ``mu=10`` and
        ``shift=30`` because that name order was fixed at construction. Every
        value is checked before any current parameter is changed, so a rejected
        array cannot leave the model half-updated.

        Parameters
        ----------
        param : array-like
            Finite values in the fixed reference order defined by :attr:`p`.

        Raises
        ------
        ValueError
            If the values are non-finite or do not form a vector of the exact
            expected length.

        Notes
        -----
        Validation completes before :attr:`p` is mutated.
        """
        candidate = self._complete_parameter_mapping(
            self._parameter_mapping_from_array(param)
        )
        if not self._param_manager.param_within_domain(candidate):
            raise ValueError(
                f"LPM parameters are outside the mathematical domain for {self.name!r}"
            )
        self.p.update(candidate)

    def get_parameters_to_array(self) -> list[float]:
        """Return current parameter values in constructor-defined array order.

        The returned list is a copy suitable for optimization and sampling;
        changing it does not mutate :attr:`p`.
        """
        return [self.p[name] for name in self._calibration_parameter_names]

    def get_param_names(self) -> list[str]:
        """Return parameter names in the fixed order used by calibration arrays.

        This order defines the positional meaning of arrays accepted by
        :meth:`set_param_from_array` and the corresponding range helpers.
        """
        return list(self._calibration_parameter_names)

    def get_calibration_range_width(self, param_name: str) -> float:
        """Return the width of one parameter's calibration range.

        Parameters
        ----------
        param_name : str
            Parameter name.

        Returns
        -------
        float
            Upper bound minus lower bound.
        """
        return self._param_manager.get_calibration_range_width(param_name)

    def get_calibration_range(self, key: str) -> tuple[float, float]:
        """Return one parameter's finite inclusive search interval.

        This operational range is read from ``params.yaml`` and lies inside
        the parameter's mathematical domain. An unknown key raises ``KeyError``.
        """
        return self._param_manager.get_calibration_range(key)

    def get_calibration_ranges(self) -> dict[str, tuple[float, float]]:
        """Return a fresh mapping of all finite search intervals in array order.

        Each pair includes both limits. Changing the returned dictionary cannot
        change the checked rules retained by the model.
        """
        ranges = self._param_manager.get_calibration_ranges()
        return {name: ranges[name] for name in self._calibration_parameter_names}

    def get_parameter_domain(self, key: str):
        """Return the mathematical domain declared for one parameter.

        The domain may be unbounded and records whether finite endpoints are
        included or excluded. It is distinct from the finite calibration
        interval and cannot be modified after construction.
        """
        return self._param_manager.get_domain(key)

    def _plot_range(self) -> tuple[float, float]:
        """Return an approximate age window intended only for visualization."""
        # Extending Q(0.98) keeps plots compact while showing most of the tail.
        return 0.0, 1.2 * self._quantile_scalar(0.98)

    def _quantile_scalar(self, probability: float) -> float:
        """Return one scalar quantile from a scalar-or-vector implementation."""
        value = np.asarray(self.cdf_inv(probability), dtype=float)
        if value.size != 1:
            raise ValueError(
                f"Expected one quantile for p={probability}, got shape {value.shape}"
            )
        return float(value.reshape(-1)[0])

    def sample_curve(self, kind: str, count: int) -> tuple[np.ndarray, npt.ArrayLike]:
        """Sample the PDF or CDF over a model-specific plotting window.

        Parameters
        ----------
        kind : str
            Quantity to evaluate: ``"pdf"`` or ``"cdf"``.
        count : int
            Number of sample points; must be at least two.

        Returns
        -------
        times : numpy.ndarray
            Evenly spaced transit times.
        values : array-like
            PDF or CDF evaluated at ``times``.

        Raises
        ------
        ValueError
            If ``kind`` is unknown or ``count`` is not an integer of at least
            two.

        Notes
        -----
        The plotting window is not the complete range of scientifically
        possible ages.
        """
        if kind not in {"pdf", "cdf"}:
            raise ValueError(f"kind must be 'pdf' or 'cdf', got {kind!r}")
        if (
            isinstance(count, (bool, np.bool_))
            or not isinstance(count, (int, np.integer))
            or count < 2
        ):
            raise ValueError(f"count must be an integer >= 2, got {count!r}")

        tmin, tmax = self._plot_range()
        t = np.linspace(tmin, tmax, count)
        if kind == "pdf":
            values = self.pdf(t)
        else:
            values = self.cdf(t)
        return t, values

    def load_sample(
        self,
        frame: pd.DataFrame,
        selection: str = "line",
        rng: np.random.Generator | None = None,
        row: int = 0,
    ) -> int | None:
        """Load one complete parameter row only after all its values pass checks.

        Parameters
        ----------
        frame : pd.DataFrame
            Candidate parameter rows. It must contain every parameter column.
        selection : str
            ``"random_line"`` selects one random row; ``"line"`` uses ``row``.
        rng : np.random.Generator or None
            Generator used by ``"random_line"``.
        row : int
            Zero-based positional row used by ``"line"``.

        Returns
        -------
        int or None
            Zero-based position of the selected row, or ``None`` for an empty
            frame.

        Raises
        ------
        KeyError
            If a required parameter column is missing.
        IndexError
            If ``row`` is outside the data frame.
        ValueError
            If the selection mode or selected values are invalid.

        Notes
        -----
        Validation completes before :attr:`p` is mutated.
        """
        row_count = len(frame.index)
        if row_count == 0:
            return None

        parameter_names = self.get_param_names()
        missing_columns = [name for name in parameter_names if name not in frame]
        if missing_columns:
            raise KeyError(f"Missing parameter columns: {missing_columns}")

        if selection == "random_line":
            if rng is None:
                rng = np.random.default_rng()
            line = int(rng.integers(row_count))
        elif selection == "line":
            if (
                isinstance(row, (bool, np.bool_))
                or not isinstance(row, (int, np.integer))
                or not 0 <= row < row_count
            ):
                raise IndexError(f"row must be in [0, {row_count - 1}], got {row!r}")
            line = int(row)
        else:
            raise ValueError(f"Unknown sample selection: {selection!r}")

        selected_values = [frame[key].iloc[line] for key in parameter_names]
        self.set_param_from_array(selected_values)
        return line

    def moments_name(self) -> list[str]:
        """Return stable labels aligned positionally with :meth:`moments`.

        The order is mean, standard deviation, then the 10th, 25th, 50th,
        75th, and 90th percentiles.
        """
        return ["mean", "std", "p10", "p25", "p50", "p75", "p90"]

    def moments(self) -> list[float]:
        """Return summary ages in the stable order documented by ``moments_name``.

        All seven values are expressed in years and are recomputed from the
        current parameter state: mean, standard deviation, and five selected
        quantiles from 10 to 90 percent.
        """
        probabilities = np.array([0.10, 0.25, 0.50, 0.75, 0.90])
        quantiles = np.asarray(self.cdf_inv(probabilities), dtype=float)
        if quantiles.size != probabilities.size:
            raise ValueError(
                f"Expected five summary quantiles, got shape {quantiles.shape}"
            )
        return [
            self.mean(),
            self.std(),
            *(float(value) for value in quantiles.reshape(-1)),
        ]
