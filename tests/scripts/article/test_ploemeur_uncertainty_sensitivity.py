# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from pyages.concentrations import Concentrations
from scripts.article import run_ploemeur_shifted_exponential_final as canonical
from scripts.article import run_ploemeur_uncertainty_sensitivity as sensitivity


@pytest.fixture(autouse=True)
def _restore_canonical_globals():
    original = (
        canonical.OUTPUT,
        canonical.DATA_OUTPUT,
        canonical.INSERTION_OUTPUT,
        canonical.RELATIVE_ERROR,
    )
    yield
    (
        canonical.OUTPUT,
        canonical.DATA_OUTPUT,
        canonical.INSERTION_OUTPUT,
        canonical.RELATIVE_ERROR,
    ) = original


def test_output_directories_are_separate_for_10_20_30_percent(tmp_path: Path):
    paths = {
        sensitivity._work_output(tmp_path, relative_error)
        for relative_error in sensitivity.RELATIVE_ERRORS
    }
    assert len(paths) == 3
    assert {path.name for path in paths} == {
        "relative_error_10",
        "relative_error_20",
        "relative_error_30",
    }


@pytest.mark.parametrize("relative_error", [0.10, 0.20, 0.30])
def test_observations_are_unchanged_and_sigma_is_exact(relative_error: float):
    sensitivity._configure_canonical(sensitivity.CANONICAL_20, relative_error)
    case = canonical.CASES[0]
    source = pd.read_table(canonical._observation_path(case.well))
    observations = canonical._observations(case).frame

    pd.testing.assert_frame_equal(
        observations[["element", "concentration", "unit", "date"]],
        source[["element", "concentration", "unit", "date"]],
        check_dtype=False,
    )
    np.testing.assert_array_equal(
        observations["error"].to_numpy(float),
        relative_error * np.abs(source["concentration"].to_numpy(float)),
    )


def test_relative_error_policy_has_no_implicit_absolute_floor():
    observations = Concentrations.from_dataframe(
        pd.DataFrame(
            {
                "element": ["cfc11", "cfc11", "cfc11"],
                "concentration": [0.0, -2.0, 5.0],
                "unit": ["pptv", "pptv", "pptv"],
                "date": [2014.0, 2015.0, 2016.0],
            }
        )
    )
    observations.set_relative_errors(0.30)
    np.testing.assert_array_equal(observations.frame["error"], [0.0, 0.6, 1.5])


def test_windows_worker_receives_nondefault_relative_error(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    case = canonical.CASES[0]
    (tmp_path / "pilots").mkdir()
    (tmp_path / "chains").mkdir()
    np.save(canonical._covariance_path(tmp_path, case), np.eye(2))
    monkeypatch.setattr(
        canonical,
        "_pilot_initials",
        lambda output, selected: [{"mu": 10.0, "shift": 10.0}] * canonical.NCHAINS,
    )

    def fake_run_mh(case, seed, steps, output, covariance, initial):
        assert canonical.RELATIVE_ERROR == 0.30
        return (
            pd.DataFrame(
                {
                    "mu": [10.0, 11.0],
                    "t0": [2.0, 3.0],
                    "t50": [8.9, 10.6],
                    "sqrt_J_over_m": [1.0, 0.9],
                }
            ),
            0.25,
            0.01,
        )

    monkeypatch.setattr(canonical, "_run_mh", fake_run_mh)
    result = canonical._production_job(
        (case.key, 1, 0, canonical.PRODUCTION_STEPS, str(tmp_path), 0.30)
    )
    assert Path(result).is_file()
    with np.load(result) as saved:
        assert saved["requested_steps"] == canonical.PRODUCTION_STEPS


def test_historical_20_percent_default_is_retained(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    recorded = []
    canonical.RELATIVE_ERROR = 0.20
    monkeypatch.setattr(
        canonical, "prepare_data_and_exports", lambda output: recorded.append(output)
    )
    assert canonical.main(["prepare", "--output", str(tmp_path)]) == 0
    assert canonical.RELATIVE_ERROR == 0.20
    assert recorded == [tmp_path.resolve()]


def test_canonical_20_artifacts_and_inventory_are_qualified(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    canonical_20 = (
        tmp_path / "article-1.0.2" / "campaign" / "ploemeur_shifted_exponential"
    )
    canonical_20.mkdir(parents=True)
    artifact_hashes = {}
    for index in range(sensitivity.EXPECTED_ARTIFACT_COUNT_20):
        artifact = canonical_20 / f"artifact_{index:02d}.txt"
        artifact.write_text(f"qualified artifact {index}\n", encoding="utf-8")
        artifact_hashes[artifact.name] = sensitivity._sha256(artifact)
    manifest = {
        "created_at": "2026-01-01T00:00:00+00:00",
        "artifact_sha256": artifact_hashes,
        "protocol": {
            "model": "exp_shifted",
            "relative_error": 0.20,
            "pilot_steps": 2_000,
            "chains": 5,
            "production_steps_by_case": {"F09": 40_000, "F11": 40_000},
            "burn_in": 5_000,
        },
    }
    (canonical_20 / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    monkeypatch.setattr(sensitivity, "CANONICAL_20", canonical_20)
    monkeypatch.setattr(sensitivity, "RUNS_ROOT", tmp_path / "runs")

    count, mismatches = sensitivity._verify_manifest_artifacts(canonical_20)
    assert count == sensitivity.EXPECTED_ARTIFACT_COUNT_20
    assert mismatches == []

    inventory = pd.DataFrame(sensitivity._inventory_rows())
    canonical_row = inventory.loc[inventory["path"] == str(canonical_20)].iloc[0]
    assert bool(canonical_row["canonical_compatible"])
    configurations = inventory.loc[inventory["kind"] == "configuration_only"]
    assert not configurations["canonical_compatible"].any()
    assert configurations["convergence"].eq("no result directory found").all()
