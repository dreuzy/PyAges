# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pandas as pd

from scripts.article import campaign_comparison, reproduce_article

CONTRACT = (
    "pyages.calibration.methods.mh.diagnostics:"
    "rank_normalized_folded_rhat_bulk_tail_ess:v1"
)


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _campaign(
    root: Path,
    *,
    median: float = 10.0,
    residual: float = 0.2,
    contract: str | None = CONTRACT,
    comparison_threshold: float | None = None,
    complete: bool = True,
    converged: bool = True,
    pooled_samples: int = 5_000,
    steps_per_chain: int = 10_000,
) -> Path:
    stage = root / "shifted_exponential"
    stage.mkdir(parents=True)
    pd.DataFrame(
        [
            {
                "case": 1,
                "parameter": "mu",
                "median": median,
                "q025": 8.0,
                "q975": 12.0,
                "pooled_samples": pooled_samples,
                "case_converged": converged,
            }
        ]
    ).to_csv(stage / "posterior_summaries.csv", index=False)
    pd.DataFrame(
        [
            {
                "case": 1,
                "parameter": "mu",
                "split_rhat": 1.002,
                "bulk_ess": 800.0,
                "tail_ess": 700.0,
                "mcse_mean": 0.01,
                "converged": converged,
                "steps_per_chain": steps_per_chain,
            }
        ]
    ).to_csv(stage / "convergence_diagnostics.csv", index=False)
    pd.DataFrame(
        [
            {
                "case": 1,
                "tracer": "cfc11",
                "standardized_residual": residual,
                "posterior_median_normalized_RMSE": abs(residual),
            }
        ]
    ).to_csv(stage / "fit_diagnostics.csv", index=False)
    protocol: dict[str, object] = {
        "final_steps_by_case": {"1": steps_per_chain},
        "chains": 5,
        "convergence_thresholds": {
            "split_rhat": {"operator": "<", "value": 1.01},
            "bulk_ess": {"operator": ">=", "value": 300.0},
            "tail_ess": {"operator": ">=", "value": 300.0},
        },
    }
    if comparison_threshold is not None:
        protocol["comparison_thresholds"] = {
            "posterior": {"absolute": comparison_threshold},
            "fit": {"absolute": comparison_threshold},
        }
    artifacts = {path.name: _sha256(path) for path in sorted(stage.glob("*.csv"))}
    stage_manifest: dict[str, object] = {
        "protocol": protocol,
        "artifact_sha256": artifacts,
    }
    if not complete:
        stage_manifest.pop("artifact_sha256")
    (stage / "manifest.json").write_text(json.dumps(stage_manifest), encoding="utf-8")
    campaign_manifest: dict[str, object] = {
        "schema_version": 2,
        "stages": {"shifted_exponential": {"status": "success", "returncode": 0}},
    }
    if contract is not None:
        campaign_manifest["diagnostic_contract"] = contract
    (root / "campaign_manifest.json").write_text(
        json.dumps(campaign_manifest), encoding="utf-8"
    )
    return root


def _snapshot(root: Path) -> dict[str, str]:
    return {
        path.relative_to(root).as_posix(): _sha256(path)
        for path in sorted(root.rglob("*"))
        if path.is_file()
    }


def _empty_campaign(root: Path) -> Path:
    root.mkdir(parents=True)
    (root / "campaign_manifest.json").write_text(
        json.dumps(
            {
                "schema_version": 2,
                "diagnostic_contract": CONTRACT,
                "stages": {},
            }
        ),
        encoding="utf-8",
    )
    return root


def test_compare_identical_campaigns_is_reproducible_and_read_only(tmp_path):
    baseline = _campaign(tmp_path / "baseline")
    candidate = _campaign(tmp_path / "candidate")
    before = {"baseline": _snapshot(baseline), "candidate": _snapshot(candidate)}

    result = campaign_comparison.compare_campaigns(
        baseline, candidate, tmp_path / "report"
    )

    assert result["status"] == "identical"
    assert result["read_only_campaigns"] is True
    assert before == {
        "baseline": _snapshot(baseline),
        "candidate": _snapshot(candidate),
    }
    assert set(campaign_comparison.REPORT_FILES) == {
        path.name for path in (tmp_path / "report").iterdir()
    }


def test_compare_accepts_difference_only_under_recorded_threshold(tmp_path):
    baseline = _campaign(tmp_path / "baseline", comparison_threshold=0.1)
    candidate = _campaign(
        tmp_path / "candidate",
        median=10.05,
        residual=0.25,
        comparison_threshold=0.1,
    )

    result = campaign_comparison.compare_campaigns(
        baseline, candidate, tmp_path / "report"
    )
    posterior = pd.read_csv(tmp_path / "report" / "posterior_comparison.csv")

    assert result["status"] == "accepted_difference"
    median = posterior.loc[posterior["metric"] == "median"].iloc[0]
    assert median["status"] == "accepted_difference"
    assert median["threshold_absolute"] == 0.1


def test_compare_reports_scientific_difference_over_manifest_threshold(tmp_path):
    baseline = _campaign(tmp_path / "baseline", comparison_threshold=0.1)
    candidate = _campaign(
        tmp_path / "candidate",
        median=10.5,
        comparison_threshold=0.1,
        converged=False,
        pooled_samples=0,
        steps_per_chain=20_000,
    )

    result = campaign_comparison.compare_campaigns(
        baseline, candidate, tmp_path / "report"
    )

    assert result["status"] == "scientific_difference"
    assert any(item["identifier"] == "Figure 2" for item in result["affected"])
    decisions = pd.read_csv(tmp_path / "report" / "decision_comparison.csv")
    changed = decisions.loc[decisions["status"] == "scientific_difference", "metric"]
    assert {"case_converged", "converged", "pooling_enabled"}.issubset(changed)
    assert any("steps" in metric for metric in changed)


def test_compare_requires_human_review_when_scientific_threshold_is_absent(tmp_path):
    baseline = _campaign(tmp_path / "baseline")
    candidate = _campaign(tmp_path / "candidate", median=10.05)

    result = campaign_comparison.compare_campaigns(
        baseline, candidate, tmp_path / "report"
    )

    assert result["status"] == "human_review_required"
    posterior = pd.read_csv(tmp_path / "report" / "posterior_comparison.csv")
    median = posterior.loc[posterior["metric"] == "median"].iloc[0]
    assert median["status"] == "human_review_required"
    assert "no scientific comparison threshold" in median["review_reason"]


def test_compare_marks_incomplete_manifest_without_inventing_a_decision(tmp_path):
    baseline = _campaign(tmp_path / "baseline")
    candidate = _campaign(tmp_path / "candidate", contract=None, complete=False)

    result = campaign_comparison.compare_campaigns(
        baseline, candidate, tmp_path / "report"
    )

    assert result["status"] == "incomplete"
    assert result["manifest_issues"]


def test_compare_never_declares_empty_campaigns_identical(tmp_path):
    baseline = _empty_campaign(tmp_path / "baseline")
    candidate = _empty_campaign(tmp_path / "candidate")

    result = campaign_comparison.compare_campaigns(
        baseline, candidate, tmp_path / "report"
    )

    assert result["status"] == "incomplete"
    assert (
        sum(
            "no successful numerical stage" in issue["issue"]
            for issue in result["manifest_issues"]
        )
        == 2
    )


def test_compare_rejects_registered_artifacts_outside_stage(tmp_path):
    baseline = _campaign(tmp_path / "baseline")
    candidate = _campaign(tmp_path / "candidate")
    outside = tmp_path / "outside.csv"
    outside.write_text("value\n1\n", encoding="utf-8")
    unsafe_paths = {
        baseline: "../../outside.csv",
        candidate: str(outside.resolve()),
    }
    for campaign, unsafe_path in unsafe_paths.items():
        manifest_path = campaign / "shifted_exponential/manifest.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        manifest["artifact_sha256"] = {unsafe_path: _sha256(outside)}
        manifest_path.write_text(json.dumps(manifest), encoding="utf-8")

    result = campaign_comparison.compare_campaigns(
        baseline, candidate, tmp_path / "report"
    )
    artifacts = pd.read_csv(tmp_path / "report/artifact_comparison.csv")

    assert result["status"] == "incomplete"
    invalid_paths = [
        issue
        for issue in result["manifest_issues"]
        if "invalid registered artifact path" in issue["issue"]
    ]
    assert len(invalid_paths) == 2
    assert artifacts.empty
    assert not artifacts["path"].astype(str).str.contains("outside.csv").any()


def test_compare_requires_matching_successful_stage_sets(tmp_path):
    baseline = _campaign(tmp_path / "baseline")
    candidate = _campaign(tmp_path / "candidate")
    manifest_path = candidate / "campaign_manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["stages"] = {}
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")

    result = campaign_comparison.compare_campaigns(
        baseline, candidate, tmp_path / "report"
    )

    assert result["status"] == "incomplete"
    assert any(
        "successful numerical stage sets differ" in issue["issue"]
        for issue in result["manifest_issues"]
    )


def test_compare_rejects_diagnostic_interpretation_across_contracts(tmp_path):
    baseline = _campaign(tmp_path / "baseline")
    candidate = _campaign(
        tmp_path / "candidate", contract="historical:classical_split_rhat:v0"
    )

    result = campaign_comparison.compare_campaigns(
        baseline, candidate, tmp_path / "report"
    )

    assert result["status"] == "incompatible_diagnostic_contract"
    assert result["diagnostic_contract"]["compatible"] is False


def test_reproduce_article_routes_compare_without_running_a_campaign(tmp_path):
    baseline = _campaign(tmp_path / "baseline")
    candidate = _campaign(tmp_path / "candidate")
    output = tmp_path / "report"

    result = reproduce_article.main(
        [
            "compare",
            "--baseline",
            str(baseline),
            "--candidate",
            str(candidate),
            "--output",
            str(output),
        ]
    )

    assert result == 0
    assert (
        json.loads((output / "comparison.json").read_text(encoding="utf-8"))["status"]
        == "identical"
    )
