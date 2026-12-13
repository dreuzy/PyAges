# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Safety contracts for the development MH multi-scale benchmark."""

from __future__ import annotations

import json

import pytest

from scripts.qualification import benchmark_mh_multiscale as benchmark


def test_protocol_file_allows_exact_resume_and_rejects_drift(tmp_path) -> None:
    protocol = {"format_version": 1, "steps": 100, "candidates": ["native"]}

    benchmark._write_or_validate_protocol(tmp_path, protocol)
    benchmark._write_or_validate_protocol(tmp_path, dict(protocol))

    stored = json.loads((tmp_path / "protocol.json").read_text(encoding="utf-8"))
    assert stored == protocol
    with pytest.raises(ValueError, match="different protocol"):
        benchmark._write_or_validate_protocol(
            tmp_path,
            {**protocol, "steps": 101},
        )


@pytest.mark.parametrize(
    ("kwargs", "message"),
    [
        ({"steps": 19, "pilot_steps": 10, "chains": 2}, "steps"),
        ({"steps": 20, "pilot_steps": 3, "chains": 2}, "pilot_steps"),
        ({"steps": 20, "pilot_steps": 10, "chains": 1}, "chains"),
    ],
)
def test_benchmark_rejects_unusable_diagnostic_budgets(
    tmp_path,
    kwargs,
    message,
) -> None:
    with pytest.raises(ValueError, match=message):
        benchmark.run_benchmark(
            tmp_path,
            seed=123,
            cases=(("case", 1.0, 1.0),),
            **kwargs,
        )


def test_candidate_catalog_covers_coordinates_and_scale_mixtures() -> None:
    observed = {
        (candidate.coordinates, candidate.strategy)
        for candidate in benchmark.CANDIDATES
    }

    assert observed == {
        ("physical", "single_step_size"),
        ("physical", "multiple_step_sizes"),
        ("bounded_logit", "single_step_size"),
        ("bounded_logit", "multiple_step_sizes"),
    }
    assert {candidate.name for candidate in benchmark.CANDIDATES} == {
        "physical_single",
        "physical_multiple",
        "physical_multiple_compact",
        "bounded_logit_single",
        "bounded_logit_multiple",
        "bounded_logit_multiple_compact",
    }
    compact = tuple(
        candidate
        for candidate in benchmark.CANDIDATES
        if candidate.name.endswith("_compact")
    )
    assert all(
        candidate.step_size_multipliers == (0.5, 1.0, 2.0) for candidate in compact
    )
    assert all(
        candidate.step_size_probabilities == (0.15, 0.75, 0.1) for candidate in compact
    )


def test_protocol_hashes_the_complete_mh_implementation() -> None:
    protocol = benchmark._protocol(
        steps=100,
        pilot_steps=40,
        chains=2,
        seed=123,
        cases=(("case", 1.0, 1.0),),
    )
    sources = set(protocol["source_sha256"])

    assert protocol["format_version"] == 3
    assert {
        "pyages/calibration/methods/mh/config.py",
        "pyages/calibration/methods/mh/proposals.py",
        "pyages/calibration/methods/mh/run_config.py",
        "pyages/calibration/methods/mh/runner.py",
        "pyages/calibration/methods/mh/sampler.py",
        "pyages/calibration/methods/mh/transforms.py",
        "pyages/data_io/mh_results.py",
    } <= sources


def test_benchmark_rejects_empty_or_duplicate_candidate_sets(tmp_path) -> None:
    kwargs = {
        "steps": 20,
        "pilot_steps": 10,
        "chains": 2,
        "seed": 123,
        "cases": (("case", 1.0, 1.0),),
    }
    with pytest.raises(ValueError, match="must not be empty"):
        benchmark.run_benchmark(tmp_path / "empty", candidates=(), **kwargs)

    candidate = benchmark.CANDIDATES[0]
    with pytest.raises(ValueError, match="must be unique"):
        benchmark.run_benchmark(
            tmp_path / "duplicate",
            candidates=(candidate, candidate),
            **kwargs,
        )
