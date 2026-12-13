# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Validate a fresh Ploemeur calculation against article reference metrics.

This command deliberately consumes compact CSV summaries rather than raw MCMC
chains. It checks convergence, numerical IG equivalence, age proximity, and
the three qualitative relations retained in the resubmitted article.
"""

from __future__ import annotations

import argparse
import json
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd
import yaml

from scripts.common.provenance import sha256_file
from scripts.common.reporting import markdown_table

from .study_common import RESULTS_ROOT, STUDY_ROOT, write_json

REFERENCE_PATH = STUDY_ROOT / "expected" / "reference_metrics.yaml"
DEFAULT_CAMPAIGN_ROOT = RESULTS_ROOT / "article_compat"


@dataclass(frozen=True)
class Check:
    """One machine-readable campaign acceptance check."""

    category: str
    case: str
    metric: str
    expected: str
    actual: str
    tolerance: str
    status: str


def _format(value: float) -> str:
    return f"{float(value):.10g}"


def _scalar_float(value: Any) -> float:
    """Convert a scalar value returned by pandas to a built-in float."""
    return float(value)


def _require_columns(frame: pd.DataFrame, columns: set[str], label: str) -> None:
    missing = columns.difference(frame.columns)
    if missing:
        raise ValueError(f"{label} is missing columns: {sorted(missing)}")


def _unique_row(
    frame: pd.DataFrame, *, well: str, workflow_column: str, workflow: str, label: str
) -> pd.Series:
    selected = frame.loc[(frame["well"] == well) & (frame[workflow_column] == workflow)]
    if len(selected) != 1:
        raise ValueError(
            f"Expected one {label} row for {well}/{workflow}, found {len(selected)}"
        )
    return selected.iloc[0]


def _comparison_check(
    *,
    category: str,
    case: str,
    metric: str,
    actual: float,
    expected: float,
    tolerance: float,
) -> Check:
    delta = abs(actual - expected)
    return Check(
        category=category,
        case=case,
        metric=metric,
        expected=_format(expected),
        actual=_format(actual),
        tolerance=f"abs(delta) <= {_format(tolerance)}",
        status="PASS" if delta <= tolerance else "FAIL",
    )


def _threshold_check(
    *,
    category: str,
    case: str,
    metric: str,
    actual: float,
    operator: str,
    threshold: float,
) -> Check:
    if operator == "<":
        passed = actual < threshold
    elif operator == "<=":
        passed = actual <= threshold
    elif operator == ">=":
        passed = actual >= threshold
    elif operator == "==":
        passed = actual == threshold
    else:  # pragma: no cover - guarded by the versioned contract
        raise ValueError(f"Unsupported operator: {operator}")
    return Check(
        category=category,
        case=case,
        metric=metric,
        expected=f"{operator} {_format(threshold)}",
        actual=_format(actual),
        tolerance="contract threshold",
        status="PASS" if passed else "FAIL",
    )


def _relation_check(
    *,
    case: str,
    left_name: str,
    left: float,
    operator: str,
    right_name: str,
    right: float,
) -> Check:
    if operator != "<":  # pragma: no cover - all declared relations use '<'
        raise ValueError(f"Unsupported relation operator: {operator}")
    return Check(
        category="scientific_relation",
        case=case,
        metric=f"{left_name} {operator} {right_name}",
        expected="true",
        actual=f"{_format(left)} {operator} {_format(right)}",
        tolerance="qualitative ordering",
        status="PASS" if left < right else "FAIL",
    )


def _load_reference(path: Path) -> dict[str, Any]:
    with path.open(encoding="utf-8") as handle:
        reference = yaml.safe_load(handle) or {}
    if reference.get("schema_version") != 1:
        raise ValueError(f"Unsupported reference schema in {path}")
    return reference


def build_checks(
    shifted: pd.DataFrame,
    inverse_gaussian: pd.DataFrame,
    equivalence: pd.DataFrame,
    reference: dict[str, Any],
) -> list[Check]:
    """Return every convergence, proximity, equivalence, and relation check."""

    summary_columns = {
        "well",
        "t50_median",
        "max_split_rhat",
        "min_bulk_ess",
        "min_tail_ess",
    }
    _require_columns(
        shifted,
        summary_columns | {"calibration", "t50_q10", "t50_q90"},
        "shifted-exponential summary",
    )
    _require_columns(
        inverse_gaussian,
        summary_columns | {"workflow"},
        "inverse-Gaussian summary",
    )
    equivalence_columns = {
        "max_pdf_abs_error",
        "max_cdf_abs_error",
        "t50_abs_error",
        "max_cfc_abs_error_pptv",
    }
    _require_columns(equivalence, equivalence_columns, "IG equivalence summary")

    tolerance = reference["tolerance_policy"]
    absolute_floor = float(tolerance["absolute_floor_years"])
    relative_fraction = float(tolerance["relative_fraction"])
    checks: list[Check] = []

    checks.append(
        _threshold_check(
            category="completeness",
            case="shifted_exponential",
            metric="row_count",
            actual=float(len(shifted)),
            operator="==",
            threshold=float(reference["shifted_exponential"]["expected_rows"]),
        )
    )
    checks.append(
        _threshold_check(
            category="completeness",
            case="inverse_gaussian",
            metric="row_count",
            actual=float(len(inverse_gaussian)),
            operator="==",
            threshold=float(reference["inverse_gaussian"]["expected_rows"]),
        )
    )

    for specification in reference["shifted_exponential"]["cases"]:
        well = specification["well"]
        workflow = specification["workflow"]
        row = _unique_row(
            shifted,
            well=well,
            workflow_column="calibration",
            workflow=workflow,
            label="shifted-exponential",
        )
        case = f"{well}/{workflow}"
        for metric in ("t50_median", "t50_q10", "t50_q90"):
            expected = float(specification[metric])
            allowed = max(absolute_floor, abs(expected) * relative_fraction)
            checks.append(
                _comparison_check(
                    category="age_proximity",
                    case=case,
                    metric=metric,
                    actual=_scalar_float(row[metric]),
                    expected=expected,
                    tolerance=allowed,
                )
            )

    for specification in reference["inverse_gaussian"]["cases"]:
        well = specification["well"]
        workflow = specification["workflow"]
        row = _unique_row(
            inverse_gaussian,
            well=well,
            workflow_column="workflow",
            workflow=workflow,
            label="inverse-Gaussian",
        )
        expected = float(specification["t50_median"])
        allowed = max(absolute_floor, abs(expected) * relative_fraction)
        checks.append(
            _comparison_check(
                category="age_proximity",
                case=f"{well}/{workflow}",
                metric="t50_median",
                actual=_scalar_float(row["t50_median"]),
                expected=expected,
                tolerance=allowed,
            )
        )

    diagnostics = reference["diagnostics"]
    for label, frame in (
        ("shifted_exponential", shifted),
        ("inverse_gaussian", inverse_gaussian),
    ):
        checks.extend(
            (
                _threshold_check(
                    category="convergence",
                    case=label,
                    metric="max_split_rhat",
                    actual=_scalar_float(frame["max_split_rhat"].max()),
                    operator="<",
                    threshold=float(diagnostics["max_split_rhat_exclusive"]),
                ),
                _threshold_check(
                    category="convergence",
                    case=label,
                    metric="min_bulk_ess",
                    actual=_scalar_float(frame["min_bulk_ess"].min()),
                    operator=">=",
                    threshold=float(diagnostics["min_bulk_ess_inclusive"]),
                ),
                _threshold_check(
                    category="convergence",
                    case=label,
                    metric="min_tail_ess",
                    actual=_scalar_float(frame["min_tail_ess"].min()),
                    operator=">=",
                    threshold=float(diagnostics["min_tail_ess_inclusive"]),
                ),
            )
        )

    equivalence_contract = reference["distribution_equivalence"]
    for metric, reference_name in (
        ("max_pdf_abs_error", "max_pdf_abs_error"),
        ("max_cdf_abs_error", "max_cdf_abs_error"),
        ("t50_abs_error", "max_t50_abs_error_years"),
        ("max_cfc_abs_error_pptv", "max_cfc_abs_error_pptv"),
    ):
        checks.append(
            _threshold_check(
                category="distribution_equivalence",
                case="inverse_gaussian",
                metric=metric,
                actual=_scalar_float(equivalence[metric].max()),
                operator="<=",
                threshold=float(equivalence_contract[reference_name]),
            )
        )

    shifted_f09_full = _unique_row(
        shifted,
        well="F09",
        workflow_column="calibration",
        workflow="full_record",
        label="shifted-exponential",
    )
    shifted_f09_window = _unique_row(
        shifted,
        well="F09",
        workflow_column="calibration",
        workflow="2014_2015_independent",
        label="shifted-exponential",
    )
    shifted_f11_full = _unique_row(
        shifted,
        well="F11",
        workflow_column="calibration",
        workflow="full_record",
        label="shifted-exponential",
    )
    shifted_f11_window = _unique_row(
        shifted,
        well="F11",
        workflow_column="calibration",
        workflow="2014_2015_independent",
        label="shifted-exponential",
    )
    ig_f11_full = _unique_row(
        inverse_gaussian,
        well="F11",
        workflow_column="workflow",
        workflow="full_series",
        label="inverse-Gaussian",
    )
    ig_f11_window = _unique_row(
        inverse_gaussian,
        well="F11",
        workflow_column="workflow",
        workflow="window_2014_2015_conditioned",
        label="inverse-Gaussian",
    )
    relation_checks = (
        _relation_check(
            case="shifted_F09_full_younger_than_independent_window",
            left_name="shifted F09 full",
            left=_scalar_float(shifted_f09_full["t50_median"]),
            operator="<",
            right_name="shifted F09 independent window",
            right=_scalar_float(shifted_f09_window["t50_median"]),
        ),
        _relation_check(
            case="ig_F11_full_older_than_shifted_full",
            left_name="shifted F11 full",
            left=_scalar_float(shifted_f11_full["t50_median"]),
            operator="<",
            right_name="IG F11 full",
            right=_scalar_float(ig_f11_full["t50_median"]),
        ),
        _relation_check(
            case=("ig_F11_conditioned_window_older_than_shifted_independent_window"),
            left_name="shifted F11 independent window",
            left=_scalar_float(shifted_f11_window["t50_median"]),
            operator="<",
            right_name="IG F11 conditioned window",
            right=_scalar_float(ig_f11_window["t50_median"]),
        ),
    )
    declared_relations = set(reference["required_relations"])
    observed_relations = {check.case for check in relation_checks}
    if declared_relations != observed_relations:
        raise ValueError(
            "Declared scientific relations do not match implemented checks: "
            f"declared={sorted(declared_relations)}, "
            f"implemented={sorted(observed_relations)}"
        )
    checks.extend(relation_checks)
    return checks


def validate_campaign(
    *, campaign_root: Path, reference_path: Path, output_directory: Path
) -> bool:
    """Validate one campaign and write CSV, JSON, Markdown, and provenance."""

    shifted_path = (
        campaign_root
        / "shifted_exponential"
        / ("ploemeur_shiftedexp_final_summary.csv")
    )
    ig_root = campaign_root / "inverse_gaussian"
    ig_path = ig_root / "ploemeur_ig_stabilized_results.csv"
    equivalence_path = ig_root / "distribution_equivalence_checks.csv"
    required = (shifted_path, ig_path, equivalence_path, reference_path)
    missing = [path for path in required if not path.is_file()]
    if missing:
        raise FileNotFoundError(
            "Missing article-compatible campaign inputs: "
            + ", ".join(str(path) for path in missing)
        )

    reference = _load_reference(reference_path)
    checks = build_checks(
        pd.read_csv(shifted_path),
        pd.read_csv(ig_path),
        pd.read_csv(equivalence_path),
        reference,
    )
    passed = all(check.status == "PASS" for check in checks)

    output_directory.mkdir(parents=True, exist_ok=True)
    frame = pd.DataFrame(asdict(check) for check in checks)
    frame.to_csv(output_directory / "proximity_checks.csv", index=False)
    summary = {
        "schema_version": 1,
        "campaign": reference["campaign"],
        "status": "PASS" if passed else "FAIL",
        "checks": len(checks),
        "passed": sum(check.status == "PASS" for check in checks),
        "failed": sum(check.status == "FAIL" for check in checks),
    }
    write_json(output_directory / "proximity_summary.json", summary)
    report = f"""# HYP-26-0172 article-proximity validation

**Overall status: {summary["status"]}**

This report compares a fresh calculation with versioned values from the
resubmitted article. It is a stochastic proximity check, not a claim of
bit-for-bit reproduction and not an independent validation of the physical
model.

{markdown_table(frame)}
"""
    (output_directory / "proximity_report.md").write_text(
        report, encoding="utf-8", newline="\n"
    )
    manifest = {
        "schema_version": 1,
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "status": summary["status"],
        "inputs": {str(path.resolve()): sha256_file(path) for path in required},
        "outputs": {
            name: sha256_file(output_directory / name)
            for name in (
                "proximity_checks.csv",
                "proximity_summary.json",
                "proximity_report.md",
            )
        },
    }
    (output_directory / "validation_manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    return passed


def main(argv: list[str] | None = None) -> int:
    """Validate a completed localized article-compatible campaign."""

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--campaign-root", type=Path, default=DEFAULT_CAMPAIGN_ROOT)
    parser.add_argument("--reference", type=Path, default=REFERENCE_PATH)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    campaign_root = args.campaign_root.resolve()
    output = (
        args.output.resolve()
        if args.output is not None
        else campaign_root / "validation"
    )
    try:
        passed = validate_campaign(
            campaign_root=campaign_root,
            reference_path=args.reference.resolve(),
            output_directory=output,
        )
    except (FileNotFoundError, KeyError, TypeError, ValueError) as error:
        parser.exit(2, f"article-proximity validation error: {error}\n")
    print(f"Article-proximity validation: {'PASS' if passed else 'FAIL'}")
    print(output / "proximity_report.md")
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
