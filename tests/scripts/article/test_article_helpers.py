# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Tests for explicit article-runner data and protocol construction."""

from __future__ import annotations

from types import SimpleNamespace
from typing import Any

import numpy as np

from scripts.article import run_final_shifted_exponential as shifted


def test_pending_production_jobs_are_named_and_skip_existing_chains(
    monkeypatch, tmp_path
) -> None:
    monkeypatch.setattr(shifted, "CASES", ((1, 2.0, 3.0), (2, 4.0, 5.0)))
    monkeypatch.setattr(shifted, "NCHAINS", 2)
    existing = shifted._chain_path(tmp_path, 1, 0, 1_000)
    existing.parent.mkdir(parents=True)
    existing.write_bytes(b"complete")
    covariances = {1: np.eye(2), 2: 2.0 * np.eye(2)}

    jobs = shifted._pending_production_jobs(
        tmp_path,
        covariances,
        1_000,
        case_indices={1},
    )

    assert len(jobs) == 1
    job = jobs[0]
    assert job.output == tmp_path
    assert (job.case_index, job.mu, job.t0) == (1, 2.0, 3.0)
    assert (job.chain, job.steps) == (1, 1_000)
    np.testing.assert_array_equal(job.covariance, covariances[1])


def test_shifted_exponential_manifest_keeps_scientific_protocol_local(
    monkeypatch, tmp_path
) -> None:
    captured: dict[str, Any] = {}
    monkeypatch.setattr(
        shifted,
        "repository_provenance",
        lambda unused_root: {"git_head": "abc123"},
    )
    monkeypatch.setattr(shifted, "_manifest_sources", tuple)
    monkeypatch.setattr(
        shifted,
        "write_json_atomic",
        lambda path, payload: captured.update(path=path, payload=payload),
    )

    def git_query(args, **unused):
        output = "abc123\n" if args[1:3] == ["rev-parse", "HEAD"] else "1 .M file\n"
        return SimpleNamespace(stdout=output)

    monkeypatch.setattr(shifted.subprocess, "run", git_query)

    shifted._manifest(tmp_path, {1: 10_000})

    payload = captured["payload"]
    protocol = payload["protocol"]
    assert captured["path"] == tmp_path / "manifest.json"
    assert protocol["final_steps_by_case"] == {1: 10_000}
    assert protocol["seed_rule"].startswith("pilot=410000")
    assert protocol["convergence_thresholds"] == {
        "split_rhat": {"operator": "<", "value": shifted.MAX_RHAT},
        "bulk_ess": {"operator": ">=", "value": shifted.MIN_BULK_ESS},
        "tail_ess": {"operator": ">=", "value": shifted.MIN_TAIL_ESS},
    }
    assert payload["git_head"] == "abc123"
    assert payload["git_status_porcelain_v2"] == ["1 .M file"]
