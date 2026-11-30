# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Unit contracts for robustness-study aggregation."""

from __future__ import annotations

import pytest

from validation.tracerlpm.benchmark.scripts.summarize_robustness_study import (
    SUMMARY_SCHEMA_VERSION,
    _case_row,
    _summarize_groups,
)


def _row(seed: int) -> dict:
    return {
        "model": "EPM",
        "true_tau": 20.0,
        "secondary_name": "r",
        "true_secondary": 1.0,
        "noise_relative_sd": 0.05,
        "pyages_tau": 20.0 + seed / 10.0,
        "pyages_secondary": 1.0,
        "pyages_success": True,
        "pyages_boundary_hit": False,
        "pyages_maximum_concentration_relative_error": 0.01,
        "tracerlpm_tau": 20.5 + seed / 10.0,
        "tracerlpm_secondary": 1.1,
        "tracerlpm_success": True,
        "tracerlpm_boundary_hit": False,
        "tracerlpm_maximum_concentration_relative_error": 0.02,
    }


def test_group_summary_keeps_tool_and_paired_statistics() -> None:
    summaries = _summarize_groups([_row(seed) for seed in range(10)])

    assert len(summaries) == 1
    summary = summaries[0]
    assert summary["count"] == 10
    assert summary["tools"]["pyages"]["successful"] == 10
    assert summary["tools"]["tracerlpm"]["boundary_hits"] == 0
    assert summary["paired_tracerlpm_minus_pyages"]["tau_mean"] == pytest.approx(0.5)
    assert summary["paired_tracerlpm_minus_pyages"]["secondary_mean"] == pytest.approx(
        0.1
    )


def test_group_summary_rejects_an_incomplete_seed_group() -> None:
    with pytest.raises(ValueError, match="Groupe incomplet"):
        _summarize_groups([_row(seed) for seed in range(9)])


def test_case_row_uses_versioned_public_objective_metrics(
    monkeypatch, tmp_path
) -> None:
    pyages = {
        "estimated_parameters": {"tau": 20.0, "eta": 3.0},
        "optimizer_success": True,
        "maximum_recalculated_relative_error": 0.01,
        "objective_chi_square": 99.0,
        "objective_name": "relative_l1",
        "objective_value": 0.125,
        "metrics": {
            "relative_l1": 0.125,
            "relative_l2_squared": 0.015625,
            "chi_square": 4.5,
        },
        "concentrations": [{"tracer": "cfc11", "observed": 10.0, "calculated": 11.0}],
    }
    fit = {
        "objective": 0.1,
        "estimatedAge": 19.5,
        "estimatedModelParameter": 2.1,
        "observations": {"CFC-11": 10.0},
        "attempts": [{"objective": 0.1, "calculatedConcentrations": {"CFC-11": 11.0}}],
    }
    tracer = {"status": "success", "fit": fit}
    report = tmp_path / "report.json"
    monkeypatch.setattr(
        "validation.tracerlpm.benchmark.scripts.summarize_robustness_study._load_results",
        lambda case, run_output: (pyages, tracer, report),
    )
    case = {
        "case_id": "case",
        "model": "EPM",
        "noise": {"seed": 1, "relative_standard_deviation": 0.05},
        "true_parameters": {"tau": 20.0, "eta": 3.0},
        "bounds": {"tau": [0.1, 200.0], "eta": [1.01, 11.0]},
        "initial_values": [[20.0, 3.0]],
    }

    row = _case_row("test", case, tmp_path)

    assert SUMMARY_SCHEMA_VERSION == 2
    assert row["schema_version"] == 2
    assert row["pyages_selected_objective_name"] == "relative_l1"
    assert row["pyages_selected_objective_value"] == pytest.approx(0.125)
    assert row["pyages_recalculated_relative_l1_objective"] == pytest.approx(0.125)
    assert row["pyages_recalculated_relative_l2_objective"] == pytest.approx(0.015625)
    assert row["pyages_native_weighted_l2_objective"] == pytest.approx(4.5)
