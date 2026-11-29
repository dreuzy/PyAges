# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""End-to-end contracts for workflow-neutral temporal calibration methods."""

from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace

import pandas as pd
import pytest
import yaml

from pyages.calibration.problem import CalibrationProblem
from pyages.concentrations import Concentrations
from pyages.config.models import (
    DeterministicInversionCfg,
    MetropolisHastingsCfg,
    SimplexCfg,
    TemporalCalibrationCfg,
    TemporalRunCfg,
)
from pyages.config.runtime import DisplayOptions
from pyages.workflows.runtime.mh import run_mh_calibration
from pyages.workflows.single_date.calibration import run_all_calibrations
from pyages.workflows.temporal import run_temporal
from pyages.workflows.temporal.calibration import run_model_calibration

ROOT = Path(__file__).resolve().parents[2]
SOURCE_DATA = (
    ROOT
    / "examples"
    / "natural"
    / "ploemeur_temporal"
    / "data"
    / "ori_ploemeur_F09_2005_2024.txt"
)
LPM_DIRECTORY = ROOT / "data_core" / "data_lpm"


@pytest.fixture(autouse=True)
def _headless_matplotlib_backend(monkeypatch) -> None:
    monkeypatch.setenv("MPLBACKEND", "Agg")


def _two_date_dataset(tmp_path: Path) -> Path:
    frame = pd.read_table(SOURCE_DATA).iloc[:6].copy()
    path = tmp_path / "two_dates.tsv"
    frame.to_csv(path, sep="\t", index=False)
    return path


def _write_config(
    tmp_path: Path,
    *,
    mode: str,
    run: dict[str, bool],
    study_name: str,
) -> Path:
    payload = {
        "schema_version": 3,
        "data": {
            "file": str(_two_date_dataset(tmp_path)),
            "error_rel": 0.2,
            "missing_error_rel": 0.01,
        },
        "lpm": {"models": ["exp"], "directory": str(LPM_DIRECTORY)},
        "workflow": {"kind": "temporal", "mode": mode},
        "run": run,
        "calibration": {
            "exploration_resolution": 2,
            "posterior_draw_count": 1,
            "deterministic_inversion": {
                "loss": "l2",
                "scale": "uncertainty",
                "relative_floor": 1.0e-12,
                "optimizer": "powell",
            },
            "simplex": {"init_multiples_n": 1, "fuq_n": 1},
            "metropolis_hastings": {
                "nsteps": 21,
                "burn_in": 0.1,
                "thinning": 10,
                "seed": 12345,
                "diagnostics": {"require_convergence": False},
            },
        },
        "reporting": {
            "temporal": False,
            "distributions": False,
            "concentrations_2d": False,
        },
        "output": {
            "use_default": False,
            "directory": str(tmp_path / "results"),
            "study_name": study_name,
        },
    }
    path = tmp_path / f"{study_name}.yaml"
    path.write_text(yaml.safe_dump(payload, sort_keys=False), encoding="utf-8")
    return path


def _read_key_values(path: Path) -> dict[str, str]:
    return dict(
        line.split("\t", maxsplit=1)
        for line in path.read_text(encoding="utf-8").splitlines()
    )


def test_span_runs_all_methods_on_one_identical_target(tmp_path: Path) -> None:
    config = _write_config(
        tmp_path,
        mode="span",
        run={
            "deterministic_inversion": True,
            "simplex": True,
            "metropolis_hastings": True,
        },
        study_name="all_methods",
    )

    case_directory = run_temporal(config)

    lpm_directory = case_directory / "exp"
    deterministic = json.loads(
        (lpm_directory / "Deterministic_Inversion" / "inversion_result.json").read_text(
            encoding="utf-8"
        )
    )
    simplex_directory = lpm_directory / "forward_uncertainty_quantification"
    simplex_target = json.loads(
        (simplex_directory / "calibration_target.json").read_text(encoding="utf-8")
    )
    mh_provenance = _read_key_values(lpm_directory / "run_provenance.txt")

    assert deterministic["target_sha256"] == simplex_target["sha256"]
    assert deterministic["target_sha256"] == mh_provenance["target_sha256"]
    assert (simplex_directory / "lpm_dist_calibrated.txt").is_file()
    assert (lpm_directory / "lpm_dist_calibrated.txt").is_file()
    assert not (lpm_directory / "Metropolis_Hastings").exists()

    manifest = json.loads(
        (case_directory.parent / "result_manifest.json").read_text(encoding="utf-8")
    )
    assert manifest["details"]["calibrations"] == [
        "Deterministic_Inversion",
        "forward_uncertainty_quantification",
        "Metropolis_Hastings",
    ]


@pytest.mark.parametrize("mode", ["span", "successive"])
@pytest.mark.parametrize(
    ("method", "method_directory", "artifact"),
    [
        (
            "deterministic_inversion",
            "Deterministic_Inversion",
            "inversion_result.json",
        ),
        (
            "simplex",
            "forward_uncertainty_quantification",
            "lpm_dist_calibrated.txt",
        ),
    ],
)
def test_each_new_method_runs_independently_in_both_temporal_modes(
    tmp_path: Path,
    mode: str,
    method: str,
    method_directory: str,
    artifact: str,
) -> None:
    run = {
        "deterministic_inversion": False,
        "simplex": False,
        "metropolis_hastings": False,
    }
    run[method] = True
    config = _write_config(
        tmp_path,
        mode=mode,
        run=run,
        study_name=f"{mode}_{method}",
    )

    result_directory = run_temporal(config)

    if mode == "span":
        mode_directory = result_directory.parent
        case_directories = [result_directory]
    else:
        mode_directory = result_directory
        case_directories = sorted(
            path for path in mode_directory.iterdir() if path.name.startswith("date_")
        )
        assert len(case_directories) == 2
    for case_directory in case_directories:
        lpm_directory = case_directory / "exp"
        assert (lpm_directory / method_directory / artifact).is_file()
        disabled_directory = (
            "forward_uncertainty_quantification"
            if method == "deterministic_inversion"
            else "Deterministic_Inversion"
        )
        assert not (lpm_directory / disabled_directory).exists()
        assert not (lpm_directory / "run_provenance.txt").exists()
        assert not (lpm_directory / "parameters_calibration.txt").exists()

    manifest = json.loads(
        (mode_directory / "result_manifest.json").read_text(encoding="utf-8")
    )
    expected_method = (
        "Deterministic_Inversion"
        if method == "deterministic_inversion"
        else "forward_uncertainty_quantification"
    )
    assert manifest["details"]["calibrations"] == [expected_method]


def test_single_date_and_one_date_temporal_deterministic_results_are_equivalent(
    tmp_path: Path,
) -> None:
    frame = pd.read_table(SOURCE_DATA).iloc[:3].copy()
    frame["error"] = frame["concentration"] * 0.2
    observations = Concentrations.from_dataframe(frame)
    deterministic_config = DeterministicInversionCfg()
    simplex_config = SimplexCfg(init_multiples_n=1, fuq_n=1)
    mh_config = MetropolisHastingsCfg(nsteps=21, thinning=10)
    display = DisplayOptions()
    single_output = tmp_path / "single"
    display.directory = single_output
    context = SimpleNamespace(
        observations=observations,
        output_directory=single_output,
        saved_display=display,
        params=SimpleNamespace(
            lpm=SimpleNamespace(
                models=["exp"],
                directory=LPM_DIRECTORY,
                directory_override=LPM_DIRECTORY,
            ),
            tracers=SimpleNamespace(data_directory=None),
            data=SimpleNamespace(missing_error_rel=0.01),
            calibration=SimpleNamespace(
                deterministic_inversion=deterministic_config,
                simplex=simplex_config,
                metropolis_hastings=mh_config,
            ),
            run=SimpleNamespace(
                deterministic_inversion=True,
                simplex=False,
                metropolis_hastings=False,
            ),
        ),
    )

    single_results = run_all_calibrations(context)
    temporal_results = run_model_calibration(
        observations,
        "exp",
        tmp_path / "temporal",
        LPM_DIRECTORY,
        TemporalCalibrationCfg(
            exploration_resolution=2,
            deterministic_inversion=deterministic_config,
            simplex=simplex_config,
            metropolis_hastings=mh_config,
        ),
        run_cfg=TemporalRunCfg(
            deterministic_inversion=True,
            simplex=False,
            metropolis_hastings=False,
        ),
    )

    single = single_results.deterministic_inversion
    temporal = temporal_results.deterministic_inversion
    assert single is not None
    assert temporal is not None
    assert single.target_sha256 == temporal.target_sha256
    assert single.parameters == pytest.approx(temporal.parameters)
    assert single.objective_value == pytest.approx(temporal.objective_value)


def test_refactoring_preserves_exact_seeded_temporal_mh_samples(
    tmp_path: Path,
) -> None:
    frame = pd.read_table(SOURCE_DATA).iloc[:3].copy()
    frame["error"] = frame["concentration"] * 0.2
    mh_config = MetropolisHastingsCfg(
        nsteps=21,
        burn_in=0.1,
        thinning=10,
        seed=24680,
        diagnostics={"require_convergence": False},
    )

    def display(directory: Path) -> DisplayOptions:
        options = DisplayOptions()
        options.directory = directory
        return options

    legacy_observations = Concentrations.from_dataframe(frame.copy())
    legacy_directory = tmp_path / "legacy"
    legacy_template = CalibrationProblem(
        legacy_observations,
        "exp",
        display_options=display(legacy_directory),
        lpm_directory=LPM_DIRECTORY,
        sample_count=2,
        explore_reachable=False,
    ).prepare()
    legacy_samples = run_mh_calibration(
        mh_config,
        legacy_directory,
        lambda directory: legacy_template.clone_prepared(
            display_options=display(directory)
        ),
    )

    refactored_directory = tmp_path / "refactored"
    refactored_results = run_model_calibration(
        Concentrations.from_dataframe(frame.copy()),
        "exp",
        refactored_directory,
        LPM_DIRECTORY,
        TemporalCalibrationCfg(
            exploration_resolution=2,
            metropolis_hastings=mh_config,
        ),
    )
    refactored_samples = refactored_results.sample_tables["Metropolis_Hastings"]

    pd.testing.assert_frame_equal(legacy_samples.frame, refactored_samples.frame)
    legacy_provenance = _read_key_values(legacy_directory / "run_provenance.txt")
    refactored_provenance = _read_key_values(
        refactored_directory / "run_provenance.txt"
    )
    assert legacy_provenance["seed"] == refactored_provenance["seed"]
    assert (
        legacy_provenance["production_seed_001"]
        == refactored_provenance["production_seed_001"]
    )
    assert legacy_provenance["target_sha256"] == refactored_provenance["target_sha256"]
