# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1
# This file reads the small YAML sheet that describes how one tracer behaves.

"""Read and check the scientific settings in a tracer YAML file.

Concrete example
----------------
The tritium file contains settings equivalent to::

    unit: TU
    recharge: true
    half_life: 12.32

This means:

* concentrations are expressed in tritium units;
* the recharge history must be read from ``recharge.csv``;
* after recharge, tritium decays with a half-life of 12.32 years.

This module converts the YAML dictionary into a :class:`TracerConfig` object.
That object gives the rest of PyAges one predictable set of fields, including a
single decay rate even when the YAML originally described a half-life.

Checks performed here
---------------------
Before any tracer calculation starts, the code checks that numerical fields
really contain numbers, production is not negative, the unit is explicit, and
the YAML does not give two competing descriptions of radioactive decay.

A readable YAML file containing an invalid scientific choice raises
``TracerConfigError``. A file that is absent, unreadable, or malformed raises
``TracerDataError``. This distinction tells the user whether to correct a
setting or inspect the file itself.
"""

from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass
from math import isfinite
from pathlib import Path
from typing import Any, Literal, Mapping, cast

import yaml

import pyages.tracer.errors as _tracer_errors
from pyages._unit_contract import validate_unit_label
from pyages.tracer.decay import rate_from_config

_CORE_KEYS = {
    "recharge_constant",
    "recharge",
    "production_rate",
    "half_life",
    "decay_mean_lifetime",
    "unit",
    "datemin",
    "datemax",
    "implementation_status",
    "scientific_status",
    "recommended_for_age_inference",
}

TracerImplementationStatus = Literal["tested", "incomplete"]
TracerScientificStatus = Literal[
    "qualified",
    "idealized",
    "site_specific",
    "illustrative",
    "legacy_unverified",
    "unspecified",
]

_IMPLEMENTATION_STATUSES = frozenset({"tested", "incomplete"})
_SCIENTIFIC_STATUSES = frozenset(
    {
        "qualified",
        "idealized",
        "site_specific",
        "illustrative",
        "legacy_unverified",
        "unspecified",
    }
)


@dataclass(frozen=True)
class TracerConfig:
    """Gather the checked settings needed to construct one tracer.

    ``recharge_constant`` and ``has_chronicle`` describe the concentration at
    entry into the groundwater system. ``production_rate`` adds tracer produced
    during travel, while ``decay_rate`` removes radioactive tracer during
    travel. ``datemin`` and ``datemax`` bound valid recharge dates when no CSV
    chronicle supplies those bounds. The status fields separately describe
    technical completeness, scientific interpretation, and default catalogue
    recommendation; they never alter the numerical response.

    The object cannot be modified after creation.
    """

    unit: str
    recharge_constant: float | None = None
    has_chronicle: bool = False
    production_rate: float | None = None
    decay_rate: float | None = None
    datemin: float | None = None
    datemax: float | None = None
    implementation_status: TracerImplementationStatus = "tested"
    scientific_status: TracerScientificStatus = "unspecified"
    recommended_for_age_inference: bool = True
    scientific_scope: dict[str, Any] | None = None

    @classmethod
    def from_mapping(cls, name: str, values: Mapping[str, Any]) -> "TracerConfig":
        """Check one parsed YAML dictionary and organize its scientific values.

        ``name`` is included in error messages. ``scientific_scope`` is retained
        for users who need the model's stated inclusions and exclusions. Other
        descriptive nested sections may remain in the YAML, but an unknown
        single-value scientific field is rejected because a spelling mistake
        could otherwise be silently ignored.
        """
        for key, value in values.items():
            if key not in _CORE_KEYS and not isinstance(value, (dict, list)):
                raise _tracer_errors.TracerConfigError(
                    f"Unknown parameter in {name}.yaml: '{key}'"
                )

        decay_rate = _normalized_decay_rate(values, name)
        has_chronicle, recharge_constant = _normalized_recharge_source(values, name)

        production_rate = _optional_float(values, "production_rate", name)
        if production_rate is not None and production_rate < 0:
            raise _tracer_errors.TracerConfigError(
                f"Tracer {name}: Geoproduction rate must be non-negative, "
                f"got {production_rate}"
            )

        try:
            unit = validate_unit_label(
                values.get("unit"),
                context=f"Tracer {name} unit",
            )
        except ValueError as exc:
            raise _tracer_errors.TracerConfigError(str(exc)) from exc

        datemin = _optional_float(values, "datemin", name)
        datemax = _optional_float(values, "datemax", name)
        if datemin is not None and datemax is not None and datemin >= datemax:
            raise _tracer_errors.TracerConfigError(
                f"Tracer {name}: datemin ({datemin}) must be less than "
                f"datemax ({datemax})"
            )

        scientific_scope = _normalized_scientific_scope(values, name)
        implementation_status = cast(
            TracerImplementationStatus,
            _choice(
                values,
                "implementation_status",
                name,
                allowed=_IMPLEMENTATION_STATUSES,
                default="tested",
            ),
        )
        scientific_status = cast(
            TracerScientificStatus,
            _choice(
                values,
                "scientific_status",
                name,
                allowed=_SCIENTIFIC_STATUSES,
                default="unspecified",
            ),
        )
        recommended_for_age_inference = _optional_bool(
            values,
            "recommended_for_age_inference",
            name,
            default=True,
        )

        return cls(
            unit=unit,
            recharge_constant=recharge_constant,
            has_chronicle=has_chronicle,
            production_rate=production_rate,
            decay_rate=decay_rate,
            datemin=datemin,
            datemax=datemax,
            implementation_status=implementation_status,
            scientific_status=scientific_status,
            recommended_for_age_inference=recommended_for_age_inference,
            scientific_scope=scientific_scope,
        )


def _normalized_decay_rate(values: Mapping[str, Any], name: str) -> float | None:
    """Normalize either supported decay convention to one finite rate."""
    half_life = _optional_float(values, "half_life", name)
    mean_lifetime = _optional_float(values, "decay_mean_lifetime", name)
    decay_description: dict[str, float] = {}
    if half_life is not None:
        decay_description["half_life"] = half_life
    if mean_lifetime is not None:
        decay_description["decay_mean_lifetime"] = mean_lifetime
    try:
        return rate_from_config(decay_description)
    except (TypeError, ValueError) as exc:
        raise _tracer_errors.TracerConfigError(f"Tracer {name}: {exc}") from exc


def _normalized_recharge_source(
    values: Mapping[str, Any], name: str
) -> tuple[bool, float | None]:
    """Return one unambiguous chronicle-or-constant recharge choice."""
    has_chronicle = _optional_bool(values, "recharge", name, default=False)
    recharge_constant = _optional_float(values, "recharge_constant", name)
    if has_chronicle and recharge_constant is not None:
        raise _tracer_errors.TracerConfigError(
            f"Tracer {name}: choose either recharge: true or "
            "recharge_constant, not both"
        )
    if recharge_constant is not None and recharge_constant < 0:
        raise _tracer_errors.TracerConfigError(
            f"Tracer {name}: recharge_constant must be non-negative, "
            f"got {recharge_constant}"
        )
    return has_chronicle, recharge_constant


def _normalized_scientific_scope(
    values: Mapping[str, Any], name: str
) -> dict[str, Any] | None:
    """Copy optional interpretation metadata without sharing YAML containers."""
    scientific_scope = values.get("scientific_scope")
    if scientific_scope is None:
        return None
    if not isinstance(scientific_scope, Mapping):
        raise _tracer_errors.TracerConfigError(
            f"Tracer {name}: scientific_scope must be a dictionary"
        )
    return deepcopy(dict(scientific_scope))


def _optional_float(
    values: Mapping[str, Any], key: str, tracer_name: str
) -> float | None:
    """Read an optional numerical field, returning ``None`` when it is absent."""
    if key not in values or values[key] is None:
        return None
    if isinstance(values[key], bool):
        raise _tracer_errors.TracerConfigError(
            f"Tracer {tracer_name}: {key} must be numeric, not boolean"
        )
    try:
        numeric = float(values[key])
    except (TypeError, ValueError) as exc:
        raise _tracer_errors.TracerConfigError(
            f"Tracer {tracer_name}: {key} must be numeric, got {values[key]!r}"
        ) from exc
    if not isfinite(numeric):
        raise _tracer_errors.TracerConfigError(
            f"Tracer {tracer_name}: {key} must be finite, got {values[key]!r}"
        )
    return numeric


def _optional_bool(
    values: Mapping[str, Any],
    key: str,
    tracer_name: str,
    *,
    default: bool,
) -> bool:
    """Read one optional boolean without treating non-empty text as true."""
    if key not in values:
        return default
    value = values[key]
    if not isinstance(value, bool):
        raise _tracer_errors.TracerConfigError(
            f"Tracer {tracer_name}: {key} must be true or false, got {value!r}"
        )
    return value


def _choice(
    values: Mapping[str, Any],
    key: str,
    tracer_name: str,
    *,
    allowed: frozenset[str],
    default: str,
) -> str:
    """Read one controlled status label without accepting close spellings."""
    if key not in values:
        return default
    value = values[key]
    if not isinstance(value, str) or value not in allowed:
        choices = ", ".join(sorted(allowed))
        raise _tracer_errors.TracerConfigError(
            f"Tracer {tracer_name}: {key} must be one of: {choices}"
        )
    return value


def load_tracer_config(path: str | Path, name: str) -> TracerConfig:
    """Read one YAML file and return its checked :class:`TracerConfig`.

    The expected built-in layout is
    ``data_core/data_tracer/<name>/<name>.yaml``. This function receives the
    complete path so external packages and study-specific directories follow
    the same reading and checking route.
    """
    config_path = Path(path)
    try:
        with config_path.open("r", encoding="utf-8") as stream:
            values = yaml.safe_load(stream)
    except FileNotFoundError as exc:
        raise _tracer_errors.TracerDataError(
            f"YAML configuration file not found: {config_path}\n"
            f"Please create a .yaml configuration file for tracer '{name}'"
        ) from exc
    except yaml.YAMLError as exc:
        raise _tracer_errors.TracerDataError(
            f"Error parsing YAML configuration {config_path}: {exc}"
        ) from exc
    except OSError as exc:
        raise _tracer_errors.TracerDataError(
            f"Error reading YAML configuration {config_path}: {exc}"
        ) from exc

    if not isinstance(values, dict):
        raise _tracer_errors.TracerConfigError(
            f"YAML configuration must be a dictionary, got {type(values).__name__}"
        )
    return TracerConfig.from_mapping(name, values)
