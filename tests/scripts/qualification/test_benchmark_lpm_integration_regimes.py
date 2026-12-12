# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Contracts for the isolated multi-distribution integration study."""

from __future__ import annotations

import numpy as np

from pyages.lpm import build_lpm
from scripts.qualification.lpm_integration_regimes.catalog import (
    build_case_catalog,
    parameter_vector,
    phased_parameters,
    select_cases,
)
from scripts.qualification.lpm_integration_regimes.numerics import (
    PiecewiseLinearResponse,
    _independent_scalar_pdf,
    adaptive_expectation,
    exact_piecewise_expectations,
)


def _configured_model(case):
    model = build_lpm(case.model)
    model.set_param_from_array(parameter_vector(model, case.parameter_mapping()))
    return model


def test_catalog_covers_every_continuous_cdf_moment_family_in_range() -> None:
    cases = build_case_catalog()

    assert len(cases) == 41
    assert {case.model for case in cases} == {
        "beta_bounded",
        "exp",
        "exp_shifted",
        "gamma",
        "generalized_gamma",
        "ig",
        "ig_shifted",
        "lognormal",
        "lomax_truncated",
        "pem",
        "uniform",
        "weibull",
    }
    for case in cases:
        model = _configured_model(case)
        assert model.param_within_calibration_range(case.parameter_mapping())


def test_independent_scalar_pdf_matches_models_away_from_boundaries() -> None:
    for case in build_case_catalog():
        model = _configured_model(case)
        ages = np.asarray(model.cdf_inv([0.1, 0.5, 0.9]), dtype=float)
        independent = _independent_scalar_pdf(model)
        expected = np.asarray(model.pdf(ages), dtype=float)
        evaluated = np.asarray([independent(float(age)) for age in ages])
        np.testing.assert_allclose(evaluated, expected, rtol=2.0e-12, atol=1.0e-13)


def test_adaptive_reference_handles_narrow_and_singular_distributions() -> None:
    response = PiecewiseLinearResponse(
        ages=np.array([0.0, 10.0, 20.0, 40.0, 70.0]),
        values=np.array([1.0, 4.0, 2.0, 5.0, 3.0]),
    )
    cases = select_cases(("ig_narrow_internal", "beta_bounded_u_shaped"))

    for case in cases:
        model = _configured_model(case)
        exact = exact_piecewise_expectations(model, response)["cfc11"]
        adaptive, evaluations, _ = adaptive_expectation(
            model,
            response,
            relative_tolerance=1.0e-9,
            absolute_tolerance=1.0e-10,
            tail_probability=1.0e-8,
        )
        np.testing.assert_allclose(adaptive, exact, rtol=2.0e-6, atol=1.0e-8)
        assert evaluations > 0


def test_phase_rules_keep_every_case_inside_its_mathematical_domain() -> None:
    for case in build_case_catalog():
        model = _configured_model(case)
        for phase in (0.0, 0.37, 0.91):
            mapping = phased_parameters(case, grid_spacing=0.35, phase_fraction=phase)
            assert model.param_within_domain(mapping)
