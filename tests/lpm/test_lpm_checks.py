# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Fast checker contracts for valid, invalid, and unknown LPMs."""

import numpy as np

import pyages.lpm.checks as checks_module
from pyages.lpm import build_lpm
from pyages.lpm.checks import check_lpm


def _finding(report, check_name: str):
    """Return one named finding so failure assertions stay explicit and readable."""
    return next(finding for finding in report.findings if finding.check == check_name)


def test_continuous_lpm_check_exercises_affine_convolution() -> None:
    report = check_lpm("exp")

    assert not report.failed
    assert report.warnings == 0
    assert any(
        finding.check == "constant-and-affine-convolution" and finding.level == "OK"
        for finding in report.findings
    )


def test_discrete_lpm_check_marks_continuous_probe_not_applicable() -> None:
    report = check_lpm("dirac")

    assert not report.failed
    assert report.warnings == 1


def test_unknown_lpm_check_returns_a_failed_construction_report() -> None:
    report = check_lpm("not_installed")

    assert report.failed
    assert report.findings[0].check == "construction"


def test_negative_pdf_is_reported_without_stopping_later_checks(monkeypatch) -> None:
    model = build_lpm("exp")
    monkeypatch.setattr(
        model,
        "pdf",
        lambda ages: -np.ones_like(np.asarray(ages, dtype=float)),
    )
    monkeypatch.setattr(checks_module, "build_lpm", lambda *_args, **_kwargs: model)

    report = check_lpm("broken_pdf")

    probability = _finding(report, "probability-1")
    assert report.failed
    assert probability.level == "FAIL"
    assert "pdf returned negative values" in probability.message
    assert _finding(report, "constant-and-affine-convolution").level == "OK"


def test_wrong_cdf_shape_is_reported_as_probability_failure(monkeypatch) -> None:
    model = build_lpm("exp")
    monkeypatch.setattr(model, "cdf", lambda _ages: np.asarray([0.5]))
    monkeypatch.setattr(checks_module, "build_lpm", lambda *_args, **_kwargs: model)

    report = check_lpm("broken_cdf_shape")

    probability = _finding(report, "probability-1")
    assert probability.level == "FAIL"
    assert "cdf returned shape" in probability.message


def test_non_finite_standard_deviation_is_reported(monkeypatch) -> None:
    model = build_lpm("exp")
    monkeypatch.setattr(model, "std", lambda: float("nan"))
    monkeypatch.setattr(checks_module, "build_lpm", lambda *_args, **_kwargs: model)

    report = check_lpm("broken_std")

    probability = _finding(report, "probability-1")
    assert probability.level == "FAIL"
    assert "std must be finite and non-negative" in probability.message


def test_missing_strategy_method_is_reported_before_convolution(monkeypatch) -> None:
    model = build_lpm("exp")
    monkeypatch.setattr(model, "cdf_and_partial_first_moment", None)
    monkeypatch.setattr(checks_module, "build_lpm", lambda *_args, **_kwargs: model)

    report = check_lpm("broken_strategy")

    strategy = _finding(report, "strategy")
    convolution = _finding(report, "constant-and-affine-convolution")
    assert strategy.level == "FAIL"
    assert "missing methods" in strategy.message
    assert convolution.level == "FAIL"
