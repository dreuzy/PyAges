# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

import json
import subprocess
import sys
from importlib import import_module
from pathlib import Path

import pandas as pd
import yaml

REPO_ROOT = Path(__file__).resolve().parents[2]
MODULE_ROOT = "sites.ploemeur.studies.HYP-26-0172"
RUNNER = import_module(f"{MODULE_ROOT}.scripts.run_article_compat")
VALIDATOR = import_module(f"{MODULE_ROOT}.scripts.validate_article_proximity")


def _write_qualified_campaign(root: Path) -> None:
    shifted = pd.DataFrame(
        [
            {
                "well": "F09",
                "calibration": "full_record",
                "t50_median": 4.18214276748354,
                "t50_q10": 1.5347973473410734,
                "t50_q90": 8.084426157245694,
            },
            {
                "well": "F09",
                "calibration": "2014_2015_independent",
                "t50_median": 13.293199181279455,
                "t50_q10": 6.209902953217556,
                "t50_q90": 20.275530815577365,
            },
            {
                "well": "F11",
                "calibration": "full_record",
                "t50_median": 85.38361427202526,
                "t50_q10": 84.69608000853371,
                "t50_q90": 85.98655860286935,
            },
            {
                "well": "F11",
                "calibration": "2014_2015_independent",
                "t50_median": 57.403466756850555,
                "t50_q10": 52.564688040862734,
                "t50_q90": 61.45252762137039,
            },
        ]
    )
    for column, value in (
        ("max_split_rhat", 1.005),
        ("min_bulk_ess", 800.0),
        ("min_tail_ess", 700.0),
    ):
        shifted[column] = value
    shifted_root = root / "shifted_exponential"
    shifted_root.mkdir(parents=True)
    shifted.to_csv(
        shifted_root / "ploemeur_shiftedexp_final_summary.csv", index=False
    )

    ig_rows = []
    for well in ("F09", "F11"):
        for workflow in (
            "full_series",
            "span_2012_2024_conditioned_on_full",
            "window_2014_2015_conditioned",
        ):
            value = 40.0
            if well == "F09" and workflow == "full_series":
                value = 5.82
            if well == "F11" and workflow == "full_series":
                value = 97.446
            if well == "F11" and workflow == "window_2014_2015_conditioned":
                value = 98.667
            ig_rows.append(
                {
                    "well": well,
                    "workflow": workflow,
                    "t50_median": value,
                    "max_split_rhat": 1.006,
                    "min_bulk_ess": 650.0,
                    "min_tail_ess": 500.0,
                }
            )
    ig_root = root / "inverse_gaussian"
    ig_root.mkdir(parents=True)
    pd.DataFrame(ig_rows).to_csv(
        ig_root / "ploemeur_ig_stabilized_results.csv", index=False
    )
    pd.DataFrame(
        {
            "max_pdf_abs_error": [0.0],
            "max_cdf_abs_error": [0.0],
            "t50_abs_error": [0.0],
            "max_cfc_abs_error_pptv": [1.0e-12],
        }
    ).to_csv(ig_root / "distribution_equivalence_checks.csv", index=False)


def test_reference_contract_is_versioned_and_scoped():
    reference = yaml.safe_load(VALIDATOR.REFERENCE_PATH.read_text(encoding="utf-8"))

    assert reference["schema_version"] == 1
    assert len(reference["shifted_exponential"]["cases"]) == 4
    assert len(reference["inverse_gaussian"]["cases"]) == 3
    assert set(reference["required_relations"]) == {
        "shifted_F09_full_younger_than_independent_window",
        "ig_F11_full_older_than_shifted_full",
        "ig_F11_conditioned_window_older_than_shifted_independent_window",
    }


def test_article_proximity_validator_accepts_qualified_campaign(tmp_path):
    campaign = tmp_path / "article_compat"
    _write_qualified_campaign(campaign)
    output = campaign / "validation"

    passed = VALIDATOR.validate_campaign(
        campaign_root=campaign,
        reference_path=VALIDATOR.REFERENCE_PATH,
        output_directory=output,
    )

    assert passed
    assert json.loads((output / "proximity_summary.json").read_text())["status"] == (
        "PASS"
    )
    checks = pd.read_csv(output / "proximity_checks.csv")
    assert set(checks["status"]) == {"PASS"}
    assert (output / "proximity_report.md").is_file()
    assert (output / "validation_manifest.json").is_file()


def test_article_proximity_validator_rejects_age_regression(tmp_path):
    campaign = tmp_path / "article_compat"
    _write_qualified_campaign(campaign)
    summary_path = (
        campaign
        / "shifted_exponential"
        / "ploemeur_shiftedexp_final_summary.csv"
    )
    shifted = pd.read_csv(summary_path)
    shifted.loc[
        (shifted["well"] == "F09")
        & (shifted["calibration"] == "full_record"),
        "t50_median",
    ] = 50.0
    shifted.to_csv(summary_path, index=False)

    passed = VALIDATOR.validate_campaign(
        campaign_root=campaign,
        reference_path=VALIDATOR.REFERENCE_PATH,
        output_directory=campaign / "validation",
    )

    assert not passed
    checks = pd.read_csv(campaign / "validation" / "proximity_checks.csv")
    assert "FAIL" in set(checks["status"])


def test_article_compat_plan_is_localized_and_non_executing():
    result = subprocess.run(
        [sys.executable, "-m", f"{MODULE_ROOT}.scripts.run_article_compat"],
        cwd=REPO_ROOT,
        text=True,
        capture_output=True,
        check=False,
    )

    assert result.returncode == 0, result.stdout + result.stderr
    assert "run_ploemeur_shifted_exponential_final" in result.stdout
    assert "run_ploemeur_targeted_ig_reproduction" in result.stdout
    assert "validate_article_proximity" in result.stdout
    assert str(RUNNER.DEFAULT_OUTPUT) in result.stdout


def test_article_compat_resume_uses_gated_ig_resume(tmp_path):
    commands = RUNNER.campaign_commands(
        phase="resume", output=tmp_path, workers=2
    )

    assert commands[0][1][3:5] == ["--stage", "resume"]
    assert commands[1][1][2].endswith("validate_article_proximity")


def test_article_compat_name_is_reserved_from_matrix_profiles():
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            f"{MODULE_ROOT}.scripts.run_matrix",
            "--profile",
            "article_compat",
        ],
        cwd=REPO_ROOT,
        text=True,
        capture_output=True,
        check=False,
    )

    assert result.returncode != 0
    assert "reserved for the separate article-compatible campaign" in result.stderr
