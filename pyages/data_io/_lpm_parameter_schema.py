# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1
# This file checks that an LPM parameter sheet is scientifically usable.

"""Check that the rules written in an LPM ``params.yaml`` make sense together.

For each parameter, PyAges needs answers to several different questions. Take
the mean age ``mu`` as an example:

``domain``
    Where does the scientific formula make sense? A mean age may have to be
    strictly greater than zero.
``calibration_range``
    Which finite values may this study explore? For example, 1--100 years.
``init``
    At which value should calibration begin? For example, 20 years.
``step``
    How large should a typical Metropolis--Hastings trial move be? For example,
    about 2 years.
``prior``
    Which values were considered plausible before fitting the tracer data?

These answers are not interchangeable. A value of 150 years may be
scientifically possible but deliberately excluded from a 1--100 year
calibration. This module checks each answer and their relationships: the search
range must fit inside the scientific domain, and the initial value must fit
inside the search range.

The file itself is read by :mod:`pyages.data_io.lpm_params`. This module receives
the already parsed YAML dictionary and returns a protected, checked version for
the rest of PyAges.
"""

from __future__ import annotations

import copy
import math
from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType
from typing import Any, SupportsFloat, SupportsIndex


class LPMParamsError(ValueError):
    """Explain why a parameter sheet cannot safely be used.

    Error messages name the model, parameter, and faulty rule whenever possible
    so the correction can be made directly in ``params.yaml`` before starting a
    calibration.
    """


@dataclass(frozen=True, slots=True)
class LPMParameterDomain:
    """Describe every value for which one model parameter is meaningful.

    This is the broad scientific interval, not necessarily the narrower range
    explored in a particular calibration. ``None`` means "no limit on this
    side". For example, ``minimum=0`` with ``minimum_inclusive=False`` means
    that positive values are valid but zero itself is not.
    """

    minimum: float | None
    maximum: float | None
    minimum_inclusive: bool = True
    maximum_inclusive: bool = True

    def contains(self, value: float) -> bool:
        """Answer whether one proposed value is scientifically admissible.

        Infinite values and ``NaN`` are never accepted. At a finite boundary,
        the corresponding ``*_inclusive`` flag says whether equality is allowed
        (``mu >= 0``) or forbidden (``mu > 0``).
        """
        if not math.isfinite(value):
            return False
        if self.minimum is not None:
            if value < self.minimum or (
                value == self.minimum and not self.minimum_inclusive
            ):
                return False
        if self.maximum is not None:
            if value > self.maximum or (
                value == self.maximum and not self.maximum_inclusive
            ):
                return False
        return True


@dataclass(frozen=True, slots=True)
class LPMParameterDefinition:
    """Gather all checked rules applying to one named parameter.

    One instance corresponds to one item in the YAML ``parameters`` list. It
    deliberately keeps five different ideas separate:

    * ``domain``: values for which the scientific equation is valid;
    * ``calibration_range``: the finite interval the computation may explore;
    * ``init``: the proposed starting point;
    * ``step``: an optional proposal scale, not an uncertainty or hard bound;
    * ``prior``: an optional pre-observation probability assumption.

    ``unit`` gives the physical meaning and is compared with the unit declared
    by the model class. Labels and longer descriptions remain useful to readers
    of the YAML even though calculations do not need them.
    """

    name: str
    domain: LPMParameterDomain
    calibration_range: tuple[float, float]
    init: float
    step: float | None
    prior: Mapping[str, Any] | None
    unit: str | None = None

    def __deepcopy__(self, memo: dict[int, Any]) -> LPMParameterDefinition:
        """Reuse this immutable value in deep-copied LPM instances."""
        del memo
        return self


@dataclass(frozen=True, slots=True)
class LPMParameterSchema:
    """Gather the checked rules for every parameter of one LPM.

    Order matters because calibration programs often use arrays without names.
    For ``exp_shifted``, ``[10, 30]`` must consistently mean ``mu=10`` and
    ``shift=30``, never the reverse. The model constructor defines this reference
    order.

    The schema is protected from later modification. Its convenience properties
    return new dictionaries, so a caller may reorganize a result without
    changing the rules held by an LPM already in use.
    """

    model: str
    parameters: tuple[LPMParameterDefinition, ...]
    version: int = 1

    def __deepcopy__(self, memo: dict[int, Any]) -> LPMParameterSchema:
        """Reuse this immutable value in deep-copied LPM instances."""
        del memo
        return self

    @property
    def names(self) -> tuple[str, ...]:
        """Return the names in the order used by calibration arrays.

        For example, ``("mu", "shift")`` gives the human meaning of the two
        positions in an array such as ``[10, 30]``.
        """
        return tuple(parameter.name for parameter in self.parameters)

    @property
    def calibration_ranges(self) -> dict[str, tuple[float, float]]:
        """Return the finite interval this study may search for each parameter.

        These are practical limits chosen for calibration. They may be narrower
        than the full scientifically meaningful intervals in :attr:`domains`.
        """
        return {
            parameter.name: parameter.calibration_range for parameter in self.parameters
        }

    @property
    def domains(self) -> dict[str, LPMParameterDomain]:
        """Return the scientifically meaningful interval for each parameter."""
        return {parameter.name: parameter.domain for parameter in self.parameters}

    @property
    def initial_values(self) -> dict[str, float]:
        """Return the checked values from which calibration may start.

        Every value has already been shown to fit both the scientific domain
        and the finite calibration range.
        """
        return {parameter.name: parameter.init for parameter in self.parameters}


def _freeze(value: Any) -> Any:
    """Protect nested YAML information from accidental later modification.

    Priors may themselves contain dictionaries or lists. Protecting every level
    ensures that an existing model keeps the assumptions with which it started.
    """
    if isinstance(value, Mapping):
        return MappingProxyType({key: _freeze(item) for key, item in value.items()})
    if isinstance(value, (list, tuple)):
        return tuple(_freeze(item) for item in value)
    if isinstance(value, set):
        return frozenset(_freeze(item) for item in value)
    return copy.deepcopy(value)


def _thaw(value: Any) -> Any:
    """Make an independent editable copy for code that must consume a prior."""
    if isinstance(value, Mapping):
        return {key: _thaw(item) for key, item in value.items()}
    if isinstance(value, tuple):
        return [_thaw(item) for item in value]
    if isinstance(value, frozenset):
        return {_thaw(item) for item in value}
    return copy.deepcopy(value)


def _finite_float(value: object, *, message: str) -> float:
    """Read one ordinary finite number or report the supplied YAML error.

    Booleans, text that is not numeric, infinity, and ``NaN`` cannot represent
    a usable physical parameter, limit, or proposal step.
    """
    if isinstance(value, bool):
        raise LPMParamsError(message)
    if not isinstance(
        value,
        (str, bytes, bytearray, SupportsFloat, SupportsIndex),
    ):
        raise LPMParamsError(message)
    try:
        numeric_value = float(value)
    except (TypeError, ValueError) as exc:
        raise LPMParamsError(message) from exc
    if not math.isfinite(numeric_value):
        raise LPMParamsError(message)
    return numeric_value


def _optional_finite_float(value: object, *, message: str) -> float | None:
    """Read a finite boundary, allowing ``null`` to mean "no boundary"."""
    if value is None:
        return None
    return _finite_float(value, message=message)


def _validated_unit_label(value: object, *, message_prefix: str) -> str:
    """Validate a unit label exactly as written instead of silently fixing it.

    A trailing space in ``"year "`` looks harmless but prevents an exact match
    with the model's ``"year"``. PyAges reports the typo instead of guessing
    what the author intended.
    """
    if not isinstance(value, str) or not value.strip():
        raise LPMParamsError(f"{message_prefix} must be a non-empty string")
    if value != value.strip():
        raise LPMParamsError(
            f"{message_prefix} must not contain leading or trailing whitespace"
        )
    return value


def _validated_domain(
    raw_domain: object,
    *,
    model_name: str,
    parameter_name: str,
    calibration_range: tuple[float, float],
) -> LPMParameterDomain:
    """Understand where the scientific formula is allowed to operate.

    ``min`` and ``max`` set the limits; ``null`` means that a side has no limit.
    The ``*_inclusive`` fields distinguish, for example, ``mu >= 0`` from the
    stricter ``mu > 0``. If no domain is written, PyAges conservatively uses the
    calibration range itself as the valid interval.
    """
    if raw_domain is None:
        return LPMParameterDomain(calibration_range[0], calibration_range[1])
    if not isinstance(raw_domain, Mapping):
        raise LPMParamsError(
            f"{model_name}: domain for parameter {parameter_name!r} must be a mapping"
        )
    supported_keys = {"min", "max", "min_inclusive", "max_inclusive"}
    unknown_keys = sorted(str(key) for key in set(raw_domain) - supported_keys)
    if unknown_keys:
        raise LPMParamsError(
            f"{model_name}: domain for parameter {parameter_name!r} contains "
            f"unsupported fields {unknown_keys}"
        )
    minimum = _optional_finite_float(
        raw_domain.get("min"),
        message=f"{model_name}: invalid domain minimum for {parameter_name!r}",
    )
    maximum = _optional_finite_float(
        raw_domain.get("max"),
        message=f"{model_name}: invalid domain maximum for {parameter_name!r}",
    )
    minimum_inclusive = raw_domain.get("min_inclusive", True)
    maximum_inclusive = raw_domain.get("max_inclusive", True)
    if type(minimum_inclusive) is not bool or type(maximum_inclusive) is not bool:
        raise LPMParamsError(
            f"{model_name}: domain inclusivity for parameter {parameter_name!r} "
            "must be boolean"
        )
    if minimum is not None and maximum is not None:
        if minimum > maximum or (
            minimum == maximum and not (minimum_inclusive and maximum_inclusive)
        ):
            raise LPMParamsError(
                f"{model_name}: invalid mathematical domain for {parameter_name!r}"
            )
    return LPMParameterDomain(
        minimum,
        maximum,
        minimum_inclusive,
        maximum_inclusive,
    )


def _validated_prior(
    raw_prior: Mapping[str, Any],
    *,
    model_name: str,
    parameter_name: str,
) -> dict[str, Any]:
    """Check one statement of prior knowledge before using observations.

    A uniform prior needs a lower and upper value with genuine width. A normal
    prior needs a mean and a strictly positive standard deviation. This step
    checks the prior on its own; its overlap with the calibration range is
    checked later, once both pieces of information are available.
    """
    prior_type = raw_prior.get("type")
    if not isinstance(prior_type, str) or not prior_type:
        raise LPMParamsError(
            f"{model_name}: prior for parameter {parameter_name!r} must define a type"
        )
    if prior_type not in {"uniform", "normal"}:
        raise LPMParamsError(
            f"{model_name}: unsupported prior type {prior_type!r} "
            f"for parameter {parameter_name!r}"
        )

    prior = dict(raw_prior)
    if "unit" in raw_prior:
        prior["unit"] = _validated_unit_label(
            raw_prior["unit"],
            message_prefix=(
                f"{model_name}: prior unit for parameter {parameter_name!r}"
            ),
        )
    if prior_type == "uniform":
        if "min" not in raw_prior or "max" not in raw_prior:
            raise LPMParamsError(
                f"{model_name}: uniform prior for parameter {parameter_name!r} "
                "requires 'min' and 'max'"
            )
        minimum = _finite_float(
            raw_prior["min"],
            message=(
                f"{model_name}: uniform prior bounds for parameter "
                f"{parameter_name!r} must be finite"
            ),
        )
        maximum = _finite_float(
            raw_prior["max"],
            message=(
                f"{model_name}: uniform prior bounds for parameter "
                f"{parameter_name!r} must be finite"
            ),
        )
        if minimum >= maximum:
            raise LPMParamsError(
                f"{model_name}: uniform prior minimum must be lower than maximum "
                f"for parameter {parameter_name!r}"
            )
        prior["min"] = minimum
        prior["max"] = maximum
        return prior

    if "mean" not in raw_prior or "std" not in raw_prior:
        raise LPMParamsError(
            f"{model_name}: {prior_type} prior for parameter {parameter_name!r} "
            "requires 'mean' and 'std'"
        )
    mean = _finite_float(
        raw_prior["mean"],
        message=(
            f"{model_name}: {prior_type} prior mean for parameter "
            f"{parameter_name!r} must be finite"
        ),
    )
    standard_deviation = _finite_float(
        raw_prior["std"],
        message=(
            f"{model_name}: {prior_type} prior standard deviation for parameter "
            f"{parameter_name!r} must be finite and strictly positive"
        ),
    )
    if standard_deviation <= 0.0:
        raise LPMParamsError(
            f"{model_name}: {prior_type} prior standard deviation for parameter "
            f"{parameter_name!r} must be finite and strictly positive"
        )
    prior["mean"] = mean
    prior["std"] = standard_deviation
    return prior


def _validated_calibration_range(
    raw_parameter: Mapping[str, Any],
    *,
    model_name: str,
    parameter_name: str,
) -> tuple[float, float]:
    """Check the finite interval that calibration is allowed to explore.

    Exactly two ordinary numbers are required, written from lower to upper.
    Equal endpoints are allowed and mean that the parameter is fixed for this
    calibration. Whether the interval also fits the scientific domain is
    checked when the complete parameter definition is assembled.
    """
    if "bounds" in raw_parameter:
        raise LPMParamsError(
            f"{model_name}: parameter {parameter_name!r} uses unsupported "
            "'bounds'; define 'calibration_range' instead"
        )
    raw_range = raw_parameter.get("calibration_range")
    if not isinstance(raw_range, (list, tuple)) or len(raw_range) != 2:
        raise LPMParamsError(
            f"{model_name}: parameter {parameter_name!r} must define "
            "calibration_range with two values"
        )
    lower = _finite_float(
        raw_range[0],
        message=(
            f"{model_name}: invalid calibration range for parameter {parameter_name!r}"
        ),
    )
    upper = _finite_float(
        raw_range[1],
        message=(
            f"{model_name}: invalid calibration range for parameter {parameter_name!r}"
        ),
    )
    if lower > upper:
        raise LPMParamsError(
            f"{model_name}: lower bound exceeds upper bound for {parameter_name!r}"
        )
    return lower, upper


def _validated_step(
    raw_parameter: Mapping[str, Any],
    *,
    model_name: str,
    parameter_name: str,
) -> float | None:
    """Check the optional size of a typical MH trial movement.

    The step must be positive. It only controls how boldly the sampler explores
    a parameter; it is neither a scientific limit nor a statement of prior
    uncertainty. No ``step`` field produces ``None``.
    """
    if "step" not in raw_parameter:
        return None
    step = _finite_float(
        raw_parameter["step"],
        message=f"{model_name}: invalid proposal step for parameter {parameter_name!r}",
    )
    if step <= 0.0:
        raise LPMParamsError(
            f"{model_name}: proposal step for parameter {parameter_name!r} "
            "must be strictly positive"
        )
    return step


def _validated_optional_prior(
    raw_parameter: Mapping[str, Any],
    *,
    model_name: str,
    parameter_name: str,
) -> Mapping[str, Any] | None:
    """Check a prior when present and protect its assumptions from mutation."""
    raw_prior = raw_parameter.get("prior")
    if raw_prior is None:
        return None
    if not isinstance(raw_prior, Mapping):
        raise LPMParamsError(
            f"{model_name}: prior for parameter {parameter_name!r} must be a mapping"
        )
    return _freeze(
        _validated_prior(
            raw_prior,
            model_name=model_name,
            parameter_name=parameter_name,
        )
    )


def _validate_prior_unit_match(
    prior: Mapping[str, Any] | None,
    parameter_unit: str | None,
    *,
    model_name: str,
    parameter_name: str,
) -> None:
    """Prevent a prior from expressing a parameter in a different unit.

    For example, a prior labelled ``day`` cannot safely constrain a parameter
    declared in ``year`` because this parser does not perform unit conversion.
    Omitting the prior's unit remains valid; when it is written, it must match
    the parameter label exactly.
    """
    if prior is None or "unit" not in prior:
        return
    prior_unit = str(prior["unit"])
    if parameter_unit is None:
        raise LPMParamsError(
            f"{model_name}: prior unit for parameter {parameter_name!r} requires "
            "a parameter unit"
        )
    if prior_unit != parameter_unit:
        raise LPMParamsError(
            f"{model_name}: prior unit for parameter {parameter_name!r} must match "
            f"the parameter unit {parameter_unit!r}, got {prior_unit!r}"
        )


def _parameter_definition(
    raw_parameter: object,
    *,
    model_name: str,
    index: int,
) -> LPMParameterDefinition:
    """Assemble and cross-check every rule written for one parameter.

    The checks follow their natural nesting:

    1. the calibration range must lie inside the scientific domain;
    2. the initial value must lie inside the calibration range;
    3. the proposal step, when present, must be positive;
    4. a prior must leave usable values inside the calibration range.

    For example, a prior on 200--300 years cannot accompany a calibration range
    of 1--100 years because no candidate value could satisfy both.
    """
    if not isinstance(raw_parameter, Mapping):
        raise LPMParamsError(f"{model_name}: parameter #{index + 1} must be a mapping")

    name = raw_parameter.get("name")
    if not isinstance(name, str) or not name:
        raise LPMParamsError(f"{model_name}: parameter #{index + 1} has no valid name")

    unit: str | None = None
    if "unit" in raw_parameter:
        unit = _validated_unit_label(
            raw_parameter["unit"],
            message_prefix=f"{model_name}: unit for parameter {name!r}",
        )

    # Check from the outside inward: scientific domain, calibration range, then
    # the starting point chosen inside that range.
    lower, upper = _validated_calibration_range(
        raw_parameter,
        model_name=model_name,
        parameter_name=name,
    )

    domain = _validated_domain(
        raw_parameter.get("domain"),
        model_name=model_name,
        parameter_name=name,
        calibration_range=(lower, upper),
    )
    if not domain.contains(lower) or not domain.contains(upper):
        raise LPMParamsError(
            f"{model_name}: calibration_range for parameter {name!r} "
            "must lie inside its mathematical domain"
        )

    if "init" not in raw_parameter:
        raise LPMParamsError(f"{model_name}: parameter {name!r} has no initial value")
    initial = _finite_float(
        raw_parameter["init"],
        message=(
            f"{model_name}: initial value for parameter {name!r} "
            f"must be finite and within [{lower}, {upper}]"
        ),
    )
    if not lower <= initial <= upper:
        raise LPMParamsError(
            f"{model_name}: initial value for parameter {name!r} "
            f"must be finite and within [{lower}, {upper}]"
        )

    # Optional information still affects the calibration and must agree with the
    # same units and usable interval as the rest of the parameter sheet.
    step = _validated_step(
        raw_parameter,
        model_name=model_name,
        parameter_name=name,
    )
    prior = _validated_optional_prior(
        raw_parameter,
        model_name=model_name,
        parameter_name=name,
    )
    _validate_prior_unit_match(
        prior,
        unit,
        model_name=model_name,
        parameter_name=name,
    )
    if prior is not None and prior["type"] == "uniform":
        effective_lower = max(lower, float(prior["min"]))
        effective_upper = min(upper, float(prior["max"]))
        if effective_lower >= effective_upper:
            raise LPMParamsError(
                f"{model_name}: uniform prior for parameter {name!r} has no "
                "positive-width overlap with its calibration range"
            )

    return LPMParameterDefinition(
        name=name,
        domain=domain,
        calibration_range=(lower, upper),
        init=initial,
        step=step,
        prior=prior,
        unit=unit,
    )


def parse_parameter_schema(
    params: Mapping[str, Any],
    *,
    expected_model: str | None = None,
) -> LPMParameterSchema:
    """Check a parsed YAML dictionary and return its read-only numerical form.

    Most callers should use :func:`pyages.data_io.lpm_params.load_parameter_schema`
    so file errors and caching are handled consistently. This lower-level
    function is useful when the YAML has already been parsed, including in
    focused tests and plugin validation.

    Parameters
    ----------
    params : mapping
        Parsed contents of a ``params.yaml`` document.
    expected_model : str, optional
        Model identifier implied by the file location or caller.

    Returns
    -------
    LPMParameterSchema
        Immutable version-1 schema with validated parameter metadata.

    Raises
    ------
    LPMParamsError
        If the document version, parameter declarations, proposal steps, or
        supported parametric priors are invalid.
    """
    model_name = params.get("model")
    if not isinstance(model_name, str) or not model_name:
        label = expected_model or "LPM"
        raise LPMParamsError(f"{label}: params.yaml has no valid model identifier")
    if expected_model is not None and model_name != expected_model:
        raise LPMParamsError(
            f"{expected_model}: params.yaml declares model {model_name!r}"
        )

    version = params.get("version", 1)
    if isinstance(version, bool) or not isinstance(version, int) or version != 1:
        raise LPMParamsError(
            f"{model_name}: unsupported params.yaml version {version!r}; expected 1"
        )

    raw_parameters = params.get("parameters")
    if not isinstance(raw_parameters, list) or not raw_parameters:
        raise LPMParamsError(f"{model_name}: 'parameters' must be a non-empty list")

    definitions: list[LPMParameterDefinition] = []
    names: set[str] = set()
    for index, raw_parameter in enumerate(raw_parameters):
        definition = _parameter_definition(
            raw_parameter,
            model_name=model_name,
            index=index,
        )
        if definition.name in names:
            raise LPMParamsError(
                f"{model_name}: duplicate parameter name {definition.name!r}"
            )
        names.add(definition.name)
        definitions.append(definition)

    return LPMParameterSchema(
        model=model_name,
        parameters=tuple(definitions),
        version=version,
    )


__all__ = [
    "LPMParameterDefinition",
    "LPMParameterDomain",
    "LPMParameterSchema",
    "LPMParamsError",
    "parse_parameter_schema",
]
