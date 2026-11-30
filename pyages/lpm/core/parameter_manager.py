# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1
# This file makes sure the Python model and its YAML parameter sheet describe
# the same parameters, units, and ordering.

"""Make the Python model agree with its ``params.yaml`` parameter sheet.

There are two descriptions of every LPM parameter:

* the model class gives its current value and unit;
* ``params.yaml`` gives its scientific domain, calibration range, starting
  value, MH step, and optional prior.

For ``exp_shifted``, both descriptions must speak about exactly ``mu`` and
``shift`` and must use years. A YAML file that omits ``shift`` or labels ``mu``
in days is not the sheet for that Python model and is rejected immediately.

This class also preserves the meaning of arrays used by calibration. Humans
prefer ``{"mu": 10, "shift": 30}``, while numerical routines often carry
``[10, 30]``. ``ParameterManager`` remembers that the first position is ``mu``
and the second is ``shift``, even if the YAML entries appear in another order.

An existing LPM keeps the parameter sheet with which it was constructed.
Editing the file affects the next LPM, not a calibration already under way.
"""

from __future__ import annotations

import math
from collections.abc import Mapping
from pathlib import Path
from typing import Any, cast

from pyages.data_io import lpm_params


class ParameterManager:
    """Keep the checked parameter rules belonging to one constructed LPM.

    A useful mental model is that the LPM owns the current point, for example
    ``mu=10``, while this object owns the rules around that point, for example
    ``mu > 0`` and "search from 1 to 100 years". It also remembers which
    parameter occupies each position in arrays passed to numerical algorithms.

    Parameters
    ----------
    model_name : str
        Registered LPM identifier and expected value of the YAML ``model``
        field.
    directory_lpm : str or pathlib.Path
        Root containing ``<model_name>/params.yaml``.
    parameter_names : list[str]
        Complete parameter-name sequence declared by the model. Its order gives
        the meaning of positions in calibration arrays.
    parameter_units : mapping of str to str
        Constructor-declared units. Every unit present in YAML must agree with
        this mapping, whose keys must match ``parameter_names`` exactly.

    Raises
    ------
    FileNotFoundError
        If required parameter metadata is absent.
    ValueError
        If the YAML declaration is malformed or disagrees with
        ``parameter_names``.
    """

    def __init__(
        self,
        model_name: str,
        directory_lpm: str | Path,
        parameter_names: list[str],
        parameter_units: Mapping[str, str],
    ) -> None:
        """Load one parameter sheet and match it to the model class.

        Empty or duplicate constructor names are rejected before file access.
        YAML must then contain exactly those names and compatible units. Its
        declaration order may differ, because every vector-facing result is
        reordered to follow ``parameter_names``.

        The checked rules, report copy, and file identifier are captured
        together, so all three describe the sheet with which this LPM started.
        """
        self._model_name = model_name
        self._directory_lpm = Path(directory_lpm).expanduser().resolve()
        self._parameter_names = list(parameter_names)
        self._parameter_units = dict(parameter_units)
        if not self._parameter_names or any(
            not isinstance(name, str) or not name for name in self._parameter_names
        ):
            raise ValueError("parameter_names must contain non-empty strings")
        if len(set(self._parameter_names)) != len(self._parameter_names):
            raise ValueError("parameter_names must not contain duplicates")
        if set(self._parameter_units) != set(self._parameter_names):
            missing = sorted(set(self._parameter_names) - set(self._parameter_units))
            extra = sorted(set(self._parameter_units) - set(self._parameter_names))
            raise ValueError(
                "parameter_units must match parameter_names "
                f"(missing={missing}, extra={extra})"
            )
        if any(
            not isinstance(unit, str) or not unit.strip()
            for unit in self._parameter_units.values()
        ):
            raise ValueError("parameter_units must contain non-empty strings")
        if any(unit != unit.strip() for unit in self._parameter_units.values()):
            raise ValueError(
                "parameter_units must not contain leading or trailing whitespace"
            )
        self._snapshot: lpm_params.LpmParameterSnapshot
        self._load_parameter_metadata()

    def _params_file_path(self) -> Path:
        """Return the ``.../<model name>/params.yaml`` file used by this LPM."""
        return self._directory_lpm / self._model_name / "params.yaml"

    def _load_parameter_metadata(self) -> None:
        """Load the parameter sheet and prove that it describes this model.

        The YAML reader has already checked the rules inside the file. Here the
        file is compared with the independent description in the Python class.
        This catches, for example, pairing ``exp_shifted`` with a sheet that
        declares ``mu`` but forgets ``shift``.

        Raises
        ------
        FileNotFoundError
            If the parameter file is missing.
        ValueError
            If the schema is malformed or inconsistent with the model
            constructor.
        """
        if not self._params_file_path().exists():
            raise FileNotFoundError(
                f"Missing params.yaml for {self._model_name} "
                "(required for calibration ranges)."
            )
        snapshot = lpm_params.load_parameter_snapshot(
            self._model_name,
            self._directory_lpm,
        )
        schema = snapshot.schema
        expected = set(self._parameter_names)
        actual = set(schema.names)
        if actual != expected:
            missing = sorted(expected - actual)
            extra = sorted(actual - expected)
            raise ValueError(
                f"{self._model_name}: params.yaml names do not match the model "
                f"(missing={missing}, extra={extra})"
            )
        declared_units = {
            parameter.name: parameter.unit
            for parameter in schema.parameters
            if parameter.unit is not None
        }
        mismatched_units = {
            name: (declared_unit, self._parameter_units[name])
            for name, declared_unit in declared_units.items()
            if declared_unit != self._parameter_units[name]
        }
        if mismatched_units:
            raise ValueError(
                f"{self._model_name}: params.yaml units do not match the model "
                f"(mismatches={mismatched_units})"
            )
        self._snapshot = snapshot

    @property
    def parameters_sha256(self) -> str:
        """Return the serial-number-like identifier of the sheet in use."""
        return self._snapshot.parameters_sha256

    def parameter_document(self) -> dict[str, Any]:
        """Return a report-friendly copy of the model's original YAML sheet.

        Mutating the result cannot change calibration rules inside this manager.
        It is intended for reports and provenance code that need the original
        organization rather than the checked calculation rules.
        """
        return self._snapshot.document_copy()

    def configured_steps(self) -> dict[str, float]:
        """Return MH move scales from the construction-time YAML snapshot.

        These values tune proposal size; they are not hard parameter limits and
        they do not describe prior uncertainty.
        """
        return lpm_params.get_steps(self._snapshot.schema)

    def configured_priors(self) -> dict[str, dict[str, Any]]:
        """Return editable copies of construction-time prior assumptions."""
        return lpm_params.get_priors(self._snapshot.schema)

    def initial_values(self) -> dict[str, float]:
        """Return a fresh mapping of YAML starts in constructor-defined order.

        Every value has already been checked against both its mathematical
        domain and its inclusive operational calibration range. These are YAML
        suggestions for starting calibration; asking for them does not change
        the model's current parameter values.
        """
        values_by_name = self._snapshot.schema.initial_values
        return {name: values_by_name[name] for name in self._parameter_names}

    def _finite_parameter_values(
        self,
        params: Mapping[str, object],
    ) -> dict[str, float] | None:
        """Read one ordinary number for every expected parameter name.

        ``None`` means that a name is missing or unexpected, or that a value is
        not a usable finite number.
        """
        if not isinstance(params, Mapping) or set(params) != set(self._parameter_names):
            return None
        values: dict[str, float] = {}
        for name in self._parameter_names:
            try:
                value = float(cast(Any, params[name]))
            except (TypeError, ValueError):
                return None
            if not math.isfinite(value):
                return None
            values[name] = value
        return values

    def param_within_calibration_range(self, params: dict[str, float]) -> bool:
        """Check whether a candidate may be explored by this calibration.

        This is an operational check, not merely a scientific one. A value can
        return ``False`` here while :meth:`param_within_domain` returns ``True``
        if the model equation allows it but the configured search interval does
        not.

        Parameters
        ----------
        params : dict[str, float]
            Candidate values keyed by every managed parameter name.

        Returns
        -------
        bool
            ``True`` only when names match exactly and each finite numeric value
            lies inside its inclusive operational calibration interval.
        """
        values = self._finite_parameter_values(params)
        if values is None:
            return False
        calibration_ranges = self._snapshot.schema.calibration_ranges
        for name, value in values.items():
            lower, upper = calibration_ranges[name]
            if value < lower or value > upper:
                return False
        return True

    def param_within_domain(self, params: dict[str, float]) -> bool:
        """Check whether a candidate is meaningful for the model equations.

        Missing names, extra names, non-numeric values, and non-finite values
        return ``False`` instead of raising. Endpoint inclusion follows the
        validated YAML schema. This can accept values outside the narrower
        calibration range.
        """
        values = self._finite_parameter_values(params)
        domains = self._snapshot.schema.domains
        return values is not None and all(
            domains[name].contains(value) for name, value in values.items()
        )

    def get_calibration_range_width(self, param_name: str) -> float:
        """Return the distance between one search interval's two limits.

        Parameters
        ----------
        param_name : str
            Managed parameter name. An unknown name raises ``KeyError``.

        Returns
        -------
        float
            Non-negative width in the parameter's declared physical unit.
        """
        lower, upper = self.get_calibration_range(param_name)
        return upper - lower

    def get_calibration_range(self, key: str) -> tuple[float, float]:
        """Return the inclusive interval calibration may search for a parameter.

        An unknown parameter name raises ``KeyError``. The returned tuple is a
        simple pair and cannot change the rules held by the model.
        """
        return self._snapshot.schema.calibration_ranges[key]

    def get_calibration_ranges(self) -> dict[str, tuple[float, float]]:
        """Return every search interval in the model's parameter order.

        The mapping can be safely modified by callers without changing this
        manager's checked lower and upper bounds.
        """
        return {
            name: self.get_calibration_range(name) for name in self._parameter_names
        }

    def get_domain(self, key: str) -> lpm_params.LPMParameterDomain:
        """Return every scientifically meaningful value for one parameter.

        Domains may be unbounded and may exclude finite endpoints. An unknown
        parameter name raises ``KeyError``.
        """
        return self._snapshot.schema.domains[key]
