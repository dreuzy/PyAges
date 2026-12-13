# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Contracts for the isolated USGS MH proposal benchmark."""

from __future__ import annotations

import json

import pandas as pd
import pytest

from scripts.qualification import benchmark_usgs_mh_proposals as benchmark


def test_candidate_catalog_covers_both_coordinates_and_step_size_strategies() -> None:
    assert {candidate.name for candidate in benchmark.CANDIDATES} == {
        "physical_single",
        "physical_multiple",
        "physical_multiple_compact",
        "bounded_logit_single",
        "bounded_logit_multiple",
        "bounded_logit_multiple_compact",
    }
    assert {
        (candidate.strategy, candidate.coordinates)
        for candidate in benchmark.CANDIDATES
    } == {
        ("single_step_size", "physical"),
        ("single_step_size", "bounded_logit"),
        ("multiple_step_sizes", "physical"),
        ("multiple_step_sizes", "bounded_logit"),
    }
    compact = [
        candidate
        for candidate in benchmark.CANDIDATES
        if candidate.name.endswith("_compact")
    ]
    assert all(
        candidate.step_size_multipliers == (0.5, 1.0, 2.0) for candidate in compact
    )
    assert all(
        candidate.step_size_probabilities == (0.15, 0.75, 0.1) for candidate in compact
    )


def test_selection_preserves_order_and_can_append_failure_sentinel(tmp_path) -> None:
    selection = tmp_path / "selection.csv"
    pd.DataFrame({"candidate_key": ["case_b", "case_a"]}).to_csv(selection, index=False)

    assert benchmark.load_selection(selection) == ("case_b", "case_a")
    assert benchmark.load_selection(selection, include_historical_failure=True) == (
        "case_b",
        "case_a",
        benchmark.HISTORICAL_FAILURE_SENTINEL,
    )


def test_selection_rejects_duplicate_keys(tmp_path) -> None:
    selection = tmp_path / "selection.csv"
    pd.DataFrame({"candidate_key": ["case_a", "case_a"]}).to_csv(selection, index=False)

    with pytest.raises(ValueError, match="non-empty and unique"):
        benchmark.load_selection(selection)


def test_deterministic_starts_include_published_then_interior_points() -> None:
    starts = benchmark.deterministic_starts(
        ["x", "y"],
        {"x": (0.0, 10.0), "y": (-5.0, 5.0)},
        {"x": 3.0, "y": 1.0},
        6,
    )

    assert starts[0] == {"x": 3.0, "y": 1.0}
    assert len(starts) == 6
    assert all(0.0 < start["x"] < 10.0 for start in starts[1:])
    assert all(-5.0 < start["y"] < 5.0 for start in starts[1:])


def test_protocol_file_allows_exact_resume_and_rejects_drift(tmp_path) -> None:
    protocol = {"format_version": 1, "keys": ["case"], "steps": 100}

    benchmark._write_or_validate_protocol(tmp_path, protocol)
    benchmark._write_or_validate_protocol(tmp_path, dict(protocol))

    assert (
        json.loads((tmp_path / "protocol.json").read_text(encoding="utf-8")) == protocol
    )
    with pytest.raises(ValueError, match="different protocol"):
        benchmark._write_or_validate_protocol(tmp_path, {**protocol, "steps": 101})


def test_aggregate_reports_paired_qualification_improvements() -> None:
    summaries = [
        {
            "candidate_key": "hard",
            "candidate": "physical_single",
            "qualified_usgs": False,
            "qualified_strict": False,
            "max_rhat": 1.2,
            "min_bulk_ess": 50.0,
            "min_tail_ess": 40.0,
            "acceptance_rate_mean": 0.2,
        },
        {
            "candidate_key": "hard",
            "candidate": "bounded_logit_single",
            "qualified_usgs": True,
            "qualified_strict": False,
            "max_rhat": 1.05,
            "min_bulk_ess": 150.0,
            "min_tail_ess": 120.0,
            "acceptance_rate_mean": 0.3,
        },
    ]

    aggregate, paired = benchmark._aggregate_candidates(
        summaries,
        [],
        (benchmark.CANDIDATES[0], benchmark.CANDIDATES[3]),
    )

    bounded_logit = aggregate.set_index("candidate").loc["bounded_logit_single"]
    assert bounded_logit["qualification_improved_cases"] == 1
    assert bounded_logit["qualification_degraded_cases"] == 0
    comparison = paired.loc[paired["candidate"] == "bounded_logit_single"].iloc[0]
    assert bool(comparison["qualification_improved"])
    assert comparison["bulk_ess_ratio"] == pytest.approx(3.0)
