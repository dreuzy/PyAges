# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Explicit scientific cases spanning the continuous built-in LPM families."""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
from scipy.special import gamma as gamma_function
from scipy.special import gammaln


@dataclass(frozen=True)
class CaseSpec:
    """One named model state and the rule used to sample grid phase."""

    case_id: str
    model: str
    regime: str
    category: str
    parameters: tuple[tuple[str, float], ...]
    phase_rule: str = "none"
    note: str = ""

    def parameter_mapping(self) -> dict[str, float]:
        """Return a detached ordered parameter mapping."""

        return dict(self.parameters)


def _case(
    case_id: str,
    model: str,
    regime: str,
    category: str,
    parameters: dict[str, float],
    phase_rule: str = "none",
    note: str = "",
) -> CaseSpec:
    return CaseSpec(
        case_id=case_id,
        model=model,
        regime=regime,
        category=category,
        parameters=tuple(parameters.items()),
        phase_rule=phase_rule,
        note=note,
    )


def _pem_parameters(lower: float, width: float, tau: float = 20.0) -> dict[str, float]:
    n1 = math.exp(lower / tau)
    return {
        "tau_aq": tau,
        "n1": n1,
        "n_delta": n1 * math.expm1(width / tau),
    }


def _generalized_gamma_scale(
    mean: float,
    alpha: float,
    power: float,
) -> float:
    factor = math.exp(gammaln(alpha + 1.0 / power) - gammaln(alpha))
    return mean / factor


def build_case_catalog() -> tuple[CaseSpec, ...]:
    """Return representative in-range cases for every continuous LPM family.

    Most values lie inside the default calibration ranges.  The cases are not
    a random parameter sample: they deliberately isolate narrow distributions,
    moving bounds, internal peaks, broad laws, endpoint singularities, and
    heavy tails.  This makes both positive and negative timing results legible.
    """

    mean = 20.17
    weibull_mean_factor = {
        shape: float(gamma_function(1.0 + 1.0 / shape)) for shape in (0.5, 2.0, 10.0)
    }
    cases = (
        _case(
            "exp_narrow_origin",
            "exp",
            "narrow",
            "fixed lower bound",
            {"mu": 0.1},
            note="Sharp decrease from age zero.",
        ),
        _case(
            "exp_intermediate",
            "exp",
            "intermediate",
            "fixed lower bound",
            {"mu": 2.0},
        ),
        _case(
            "exp_broad",
            "exp",
            "broad",
            "fixed lower bound",
            {"mu": 20.0},
        ),
        _case(
            "exp_shifted_narrow",
            "exp_shifted",
            "narrow",
            "moving lower bound",
            {"mu": 0.1, "shift": mean},
            "translate",
        ),
        _case(
            "exp_shifted_intermediate",
            "exp_shifted",
            "intermediate",
            "moving lower bound",
            {"mu": 2.0, "shift": mean},
            "translate",
        ),
        _case(
            "exp_shifted_broad",
            "exp_shifted",
            "broad",
            "moving lower bound",
            {"mu": 20.0, "shift": mean},
            "translate",
        ),
        _case(
            "gamma_singular_origin",
            "gamma",
            "endpoint singular",
            "fixed lower bound",
            {"k": 0.5, "scale": 20.0},
            "gamma_mean",
        ),
        _case(
            "gamma_typical",
            "gamma",
            "intermediate",
            "internal peak",
            {"k": 2.0, "scale": mean / 2.0},
            "gamma_mean",
        ),
        _case(
            "gamma_concentrated",
            "gamma",
            "concentrated",
            "internal peak",
            {"k": 10.0, "scale": mean / 10.0},
            "gamma_mean",
        ),
        _case(
            "gamma_narrow_young",
            "gamma",
            "narrow",
            "young internal peak",
            {"k": 10.0, "scale": 0.1},
            "gamma_mean",
        ),
        _case(
            "weibull_heavy_tail",
            "weibull",
            "broad",
            "fixed lower bound",
            {"k": 0.5, "lambda": mean / weibull_mean_factor[0.5]},
            "weibull_mean",
        ),
        _case(
            "weibull_typical",
            "weibull",
            "intermediate",
            "internal peak",
            {"k": 2.0, "lambda": mean / weibull_mean_factor[2.0]},
            "weibull_mean",
        ),
        _case(
            "weibull_concentrated",
            "weibull",
            "concentrated",
            "internal peak",
            {"k": 10.0, "lambda": mean / weibull_mean_factor[10.0]},
            "weibull_mean",
        ),
        _case(
            "weibull_narrow_young",
            "weibull",
            "narrow",
            "young internal peak",
            {"k": 10.0, "lambda": 0.5},
            "weibull_mean",
        ),
        *(
            _case(
                f"lognormal_{label}",
                "lognormal",
                label,
                "internal peak",
                {"mu": mean, "sigma": sigma},
                "physical_mean",
            )
            for label, sigma in (
                ("narrow_internal", 0.1),
                ("concentrated", 2.0),
                ("typical", 10.0),
                ("broad", 50.0),
            )
        ),
        *(
            _case(
                f"ig_{label}",
                "ig",
                label,
                "internal peak",
                {"mu": mean, "sigma": sigma},
                "physical_mean",
            )
            for label, sigma in (
                ("narrow_internal", 0.1),
                ("concentrated", 2.0),
                ("typical", 10.0),
                ("broad", 50.0),
            )
        ),
        *(
            _case(
                f"ig_shifted_{label}",
                "ig_shifted",
                label,
                "moving lower bound and internal peak",
                {"mu": 10.0, "sigma": sigma, "shift": 10.17},
                "translate",
            )
            for label, sigma in (
                ("narrow", 0.1),
                ("typical", 2.0),
                ("broad", 10.0),
            )
        ),
        *(
            _case(
                f"uniform_{label}_moving",
                "uniform",
                label,
                "two moving bounds",
                {"tmin": mean, "delta": width},
                "translate",
            )
            for label, width in (
                ("narrow", 0.5),
                ("intermediate", 2.0),
                ("broad", 20.0),
            )
        ),
        _case(
            "beta_bounded_narrow",
            "beta_bounded",
            "narrow",
            "two moving bounds",
            {"alpha": 2.0, "beta": 2.0, "tmin": mean, "delta": 0.5},
            "translate",
        ),
        _case(
            "beta_bounded_concentrated",
            "beta_bounded",
            "concentrated",
            "bounded internal peak",
            {"alpha": 10.0, "beta": 10.0, "tmin": 10.17, "delta": 20.0},
            "translate",
        ),
        _case(
            "beta_bounded_u_shaped",
            "beta_bounded",
            "endpoint singular",
            "two moving bounds",
            {"alpha": 0.5, "beta": 0.5, "tmin": 10.17, "delta": 20.0},
            "translate",
        ),
        _case(
            "beta_bounded_skewed",
            "beta_bounded",
            "skewed",
            "two moving bounds",
            {"alpha": 2.0, "beta": 5.0, "tmin": 10.17, "delta": 20.0},
            "translate",
        ),
        *(
            _case(
                f"pem_{label}_screen",
                "pem",
                label,
                "two moving bounds",
                _pem_parameters(mean, width),
                "pem_translate",
            )
            for label, width in (
                ("narrow", 0.5),
                ("intermediate", 2.0),
                ("broad", 20.0),
            )
        ),
        _case(
            "generalized_gamma_broad",
            "generalized_gamma",
            "broad",
            "fixed lower bound",
            {
                "alpha": 0.5,
                "power": 0.5,
                "scale": _generalized_gamma_scale(mean, 0.5, 0.5),
            },
            "generalized_gamma_mean",
        ),
        _case(
            "generalized_gamma_typical",
            "generalized_gamma",
            "intermediate",
            "internal peak",
            {"alpha": 2.0, "power": 1.0, "scale": mean / 2.0},
            "generalized_gamma_mean",
        ),
        _case(
            "generalized_gamma_concentrated",
            "generalized_gamma",
            "concentrated",
            "internal peak",
            {
                "alpha": 10.0,
                "power": 5.0,
                "scale": _generalized_gamma_scale(mean, 10.0, 5.0),
            },
            "generalized_gamma_mean",
        ),
        _case(
            "lomax_heavy_tail",
            "lomax_truncated",
            "heavy tail",
            "finite heavy tail",
            {"shape": 0.5, "scale": 5.0, "max_age": 70.0},
        ),
        _case(
            "lomax_typical",
            "lomax_truncated",
            "intermediate",
            "finite heavy tail",
            {"shape": 2.0, "scale": 10.0, "max_age": 70.0},
        ),
        _case(
            "lomax_young_concentrated",
            "lomax_truncated",
            "young concentrated",
            "fixed lower bound",
            {"shape": 10.0, "scale": 10.0, "max_age": 70.0},
        ),
    )
    identifiers = [case.case_id for case in cases]
    if len(identifiers) != len(set(identifiers)):
        raise RuntimeError("integration-regime case identifiers must be unique")
    return cases


def select_cases(case_ids: tuple[str, ...]) -> tuple[CaseSpec, ...]:
    """Select requested cases in catalogue order and reject unknown names."""

    cases = build_case_catalog()
    if not case_ids:
        return cases
    requested = set(case_ids)
    unknown = requested - {case.case_id for case in cases}
    if unknown:
        raise ValueError(f"unknown integration-regime cases: {sorted(unknown)}")
    return tuple(case for case in cases if case.case_id in requested)


def phased_parameters(
    case: CaseSpec,
    grid_spacing: float,
    phase_fraction: float,
) -> dict[str, float]:
    """Move a case through one fixed-grid cell while preserving its regime."""

    parameters = case.parameter_mapping()
    offset = grid_spacing * phase_fraction
    if case.phase_rule == "none":
        return parameters
    if case.phase_rule == "translate":
        name = "shift" if "shift" in parameters else "tmin"
        parameters[name] += offset
    elif case.phase_rule == "physical_mean":
        parameters["mu"] += offset
    elif case.phase_rule == "gamma_mean":
        parameters["scale"] += offset / parameters["k"]
    elif case.phase_rule == "weibull_mean":
        factor = float(gamma_function(1.0 + 1.0 / parameters["k"]))
        parameters["lambda"] += offset / factor
    elif case.phase_rule == "generalized_gamma_mean":
        alpha = parameters["alpha"]
        power = parameters["power"]
        factor = math.exp(gammaln(alpha + 1.0 / power) - gammaln(alpha))
        parameters["scale"] += offset / factor
    elif case.phase_rule == "pem_translate":
        tau = parameters["tau_aq"]
        lower = tau * math.log(parameters["n1"])
        upper = tau * math.log(parameters["n1"] + parameters["n_delta"])
        parameters.update(_pem_parameters(lower + offset, upper - lower, tau))
    else:
        raise ValueError(f"unsupported phase rule {case.phase_rule!r}")
    return parameters


def parameter_vector(model: object, mapping: dict[str, float]) -> np.ndarray:
    """Order a named mapping according to one constructed LPM."""

    names = list(model.get_param_names())  # type: ignore[attr-defined]
    if set(names) != set(mapping):
        raise ValueError(
            f"parameter mismatch for {model.name}: expected {names}, got {list(mapping)}"  # type: ignore[attr-defined]
        )
    return np.asarray([mapping[name] for name in names], dtype=float)
