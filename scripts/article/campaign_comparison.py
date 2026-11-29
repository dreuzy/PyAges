# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Read-only comparison of two article reproduction campaigns.

The comparator deliberately consumes only durable campaign evidence: campaign
and stage manifests, final CSV/JSON products, and registered artifact hashes.
It never opens or rewrites raw chains.  Numerical differences are accepted only
when both campaigns record the same applicable comparison threshold.  In the
absence of such a threshold, a non-identical scientific value is sent to human
review rather than being judged with a tolerance invented here.
"""

from __future__ import annotations

import hashlib
import json
import math
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

from scripts.common.io import write_json_atomic

COMPARISON_SCHEMA_VERSION = 1
SUPPORTED_CAMPAIGN_SCHEMA_VERSIONS = frozenset({1, 2})


@dataclass(frozen=True)
class StageSpec:
    name: str
    directories: tuple[str, ...]
    figures: tuple[str, ...]
    claims: tuple[str, ...]


STAGE_SPECS = (
    StageSpec(
        "shifted_exponential",
        ("shifted_exponential",),
        ("Figure 2", "Table 4"),
        (
            "shifted-exponential posterior medians and credible intervals",
            "shifted-exponential convergence and pooling qualification",
        ),
    ),
    StageSpec(
        "holten_h4",
        ("holten_h4", "holten_h4_final"),
        ("Figure 3",),
        (
            "Holten H4 age-fraction estimates",
            "Holten H4 convergence and observable-fit claims",
        ),
    ),
    StageSpec(
        "holten_prior",
        ("holten_prior_dirichlet1",),
        ("Figure C1",),
        ("Holten prior-sensitivity conclusion",),
    ),
    StageSpec(
        "ploemeur_shifted",
        (
            "ploemeur_shifted_exponential",
            "ploemeur_shifted_exponential_final",
        ),
        ("Figure 4",),
        (
            "Ploemeur shifted-exponential age comparison",
            "Ploemeur tracer-fit and convergence conclusions",
        ),
    ),
    StageSpec(
        "ploemeur_ig",
        ("ploemeur_physical_ig", "ploemeur_targeted_ig_reproduction"),
        (),
        (
            "Ploemeur physical-IG convergence conclusion",
            "Ploemeur physical-IG versus shifted-exponential conclusion",
            "physical/legacy inverse-Gaussian equivalence claim",
        ),
    ),
)

STAGE_BY_NAME = {spec.name: spec for spec in STAGE_SPECS}
STAGE_RECORD_ALIASES = {
    "shifted_exponential": "shifted_exponential",
    "holten_h4": "holten_h4",
    "holten_prior": "holten_prior",
    "ploemeur_shifted": "ploemeur_shifted",
    "ploemeur_ig": "ploemeur_ig",
}

IDENTITY_COLUMNS = (
    "case",
    "case_id",
    "well",
    "well_id",
    "workflow",
    "stage",
    "parameter",
    "space",
    "fraction",
    "prior",
    "model",
    "calibration",
    "tracer",
    "element",
    "date",
    "chain",
    "posterior_t50_quantile",
    "configuration",
)

DECISION_TOKENS = (
    "converg",
    "passed",
    "pass",
    "pooled",
    "pooling",
    "extension",
    "steps_per_chain",
    "retained_draws",
    "chains",
    "withheld",
    "qualified",
    "verified",
)
DIAGNOSTIC_TOKENS = ("rhat", "r_hat", "ess", "mcse")
FIT_TOKENS = (
    "residual",
    "rmse",
    "misfit",
    "objective",
    "mae",
    "absolute_error",
    "abs_error",
    "fit_",
    "_fit",
)

REPORT_FILES = (
    "posterior_comparison.csv",
    "diagnostic_comparison.csv",
    "decision_comparison.csv",
    "fit_comparison.csv",
    "artifact_comparison.csv",
    "affected_outputs.csv",
    "manifest_issues.csv",
    "comparison.json",
    "comparison.md",
)


@dataclass
class CampaignEvidence:
    root: Path
    manifest_path: Path
    manifest: dict[str, Any]
    stage_roots: dict[str, Path]
    stage_manifests: dict[str, dict[str, Any]]
    stage_manifest_paths: dict[str, Path]
    issues: list[dict[str, str]] = field(default_factory=list)

    @property
    def diagnostic_contract(self) -> str | None:
        value = self.manifest.get("diagnostic_contract")
        return str(value) if value not in (None, "") else None

    @property
    def successful_numerical_stages(self) -> set[str]:
        return _successful_numerical_stages(self.manifest)


@dataclass(frozen=True)
class Threshold:
    absolute: float | None = None
    relative: float | None = None
    source: str = ""


def _now() -> str:
    return datetime.now(ZoneInfo("Europe/Paris")).isoformat()


def _read_json(path: Path) -> dict[str, Any]:
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError) as error:
        raise ValueError(f"cannot read JSON manifest {path}: {error}") from error
    if not isinstance(payload, dict):
        raise ValueError(f"manifest must contain a JSON object: {path}")
    return payload


def _is_relative_to(path: Path, parent: Path) -> bool:
    try:
        path.relative_to(parent)
    except ValueError:
        return False
    return True


def _stage_from_path(path: Path) -> str | None:
    parts = {part.lower() for part in path.parts}
    for spec in STAGE_SPECS:
        if any(directory.lower() in parts for directory in spec.directories):
            return spec.name
    return None


def _find_stage_roots(root: Path, manifest: Mapping[str, Any]) -> dict[str, Path]:
    roots: dict[str, Path] = {}
    if _stage_from_path(root) is not None and (root / "manifest.json").is_file():
        roots[_stage_from_path(root) or ""] = root

    candidates: list[Path] = []
    for spec in STAGE_SPECS:
        for directory in spec.directories:
            candidates.extend(
                (
                    root / directory,
                    root / "final_article_simulations" / directory,
                    root / "robustness" / directory,
                    root / "results" / directory,
                    root / "results" / "final_article_simulations" / directory,
                    root / "results" / "robustness" / directory,
                )
            )
        selected = next(
            (
                path
                for path in candidates
                if path.is_dir() and _stage_from_path(path) == spec.name
            ),
            None,
        )
        if selected is not None:
            roots.setdefault(spec.name, selected)

    records = manifest.get("stages", {})
    wanted = (
        {STAGE_RECORD_ALIASES[name] for name in records if name in STAGE_RECORD_ALIASES}
        if isinstance(records, dict)
        else set()
    )
    missing = wanted - set(roots)
    if missing:
        for path in root.rglob("manifest.json"):
            if any(part in {"article_package", "provenance"} for part in path.parts):
                continue
            stage = _stage_from_path(path.parent.relative_to(root))
            if stage is not None and stage in missing:
                roots[stage] = path.parent
                missing.remove(stage)
                if not missing:
                    break
    return roots


def _issue(side: str, scope: str, issue: str) -> dict[str, str]:
    return {"side": side, "scope": scope, "issue": issue}


def _load_campaign_manifest(
    path: Path, side: str, issues: list[dict[str, str]]
) -> dict[str, Any]:
    if path.is_file():
        try:
            return _read_json(path)
        except ValueError as error:
            issues.append(_issue(side, "campaign", str(error)))
    else:
        issues.append(_issue(side, "campaign", f"missing campaign manifest: {path}"))
    return {}


def _validate_campaign_manifest(
    manifest: Mapping[str, Any], side: str, issues: list[dict[str, str]]
) -> None:
    expected_fields = (
        ("diagnostic_contract", str),
        ("stages", dict),
    )
    for key, expected in expected_fields:
        value = manifest.get(key)
        valid = value is not None and (
            expected is object or isinstance(value, expected)
        )
        if not valid:
            issues.append(
                _issue(
                    side,
                    "campaign",
                    f"missing or invalid campaign manifest field {key!r}",
                )
            )
    schema_version = manifest.get("schema_version")
    if (
        not isinstance(schema_version, int)
        or isinstance(schema_version, bool)
        or schema_version not in SUPPORTED_CAMPAIGN_SCHEMA_VERSIONS
    ):
        supported = ", ".join(
            str(version) for version in sorted(SUPPORTED_CAMPAIGN_SCHEMA_VERSIONS)
        )
        issues.append(
            _issue(
                side,
                "campaign",
                "missing or unsupported campaign manifest field "
                f"'schema_version' (supported: {supported})",
            )
        )


def _successful_numerical_stages(manifest: Mapping[str, Any]) -> set[str]:
    records = manifest.get("stages", {})
    if not isinstance(records, dict):
        return set()
    return {
        STAGE_RECORD_ALIASES[name]
        for name, record in records.items()
        if name in STAGE_RECORD_ALIASES
        and isinstance(record, dict)
        and record.get("status") == "success"
    }


def _load_stage_manifest(
    *,
    stage: str,
    stage_root: Path | None,
    side: str,
    issues: list[dict[str, str]],
) -> tuple[Path | None, dict[str, Any] | None]:
    if stage_root is None:
        issues.append(
            _issue(
                side,
                stage,
                "successful campaign stage has no discoverable result directory",
            )
        )
        return None, None
    path = stage_root / "manifest.json"
    if not path.is_file():
        issues.append(_issue(side, stage, f"missing stage manifest: {path}"))
        return path, None
    try:
        payload = _read_json(path)
    except ValueError as error:
        issues.append(_issue(side, stage, str(error)))
        return path, None
    for key in ("protocol", "artifact_sha256"):
        if not isinstance(payload.get(key), dict):
            issues.append(
                _issue(
                    side,
                    stage,
                    f"missing or invalid stage manifest field {key!r}",
                )
            )
    registered = payload.get("artifact_sha256", {})
    if isinstance(registered, Mapping):
        _validate_registered_artifacts(stage_root, registered, side, stage, issues)
    return path, payload


def _validate_registered_artifacts(
    root: Path,
    registered: Mapping[str, Any],
    side: str,
    stage: str,
    issues: list[dict[str, str]],
) -> None:
    relevant_suffixes = {
        ".csv",
        ".json",
        ".md",
        ".pdf",
        ".png",
        ".tif",
        ".tiff",
        ".svg",
    }
    for raw_path, expected in registered.items():
        path, _, error = _resolve_registered_artifact(root, raw_path)
        if error is not None or path is None:
            issues.append(
                _issue(
                    side,
                    stage,
                    f"invalid registered artifact path {raw_path!r}: {error}",
                )
            )
            continue
        if path.suffix.lower() not in relevant_suffixes:
            continue
        if not path.is_file():
            issues.append(
                _issue(side, stage, f"registered artifact is missing: {raw_path}")
            )
        elif _sha256(path).lower() != str(expected).lower():
            issues.append(
                _issue(
                    side,
                    stage,
                    f"registered artifact SHA-256 mismatch: {raw_path}",
                )
            )


def _resolve_registered_artifact(
    root: Path, raw_path: Any
) -> tuple[Path | None, str | None, str | None]:
    """Resolve a manifest artifact without allowing it to escape its stage."""

    normalized = str(raw_path).replace("\\", "/")
    declared = Path(normalized)
    if not normalized or declared.is_absolute() or declared.drive:
        return None, None, "path must be relative to the stage directory"
    try:
        resolved_root = root.resolve()
        resolved = (resolved_root / declared).resolve()
    except (OSError, RuntimeError) as error:
        return None, None, f"path cannot be resolved: {error}"
    if resolved == resolved_root or not _is_relative_to(resolved, resolved_root):
        return None, None, "path must remain within the stage directory"
    return resolved, resolved.relative_to(resolved_root).as_posix(), None


def _load_campaign(root: Path, side: str) -> CampaignEvidence:
    root = root.resolve()
    manifest_path = root / "campaign_manifest.json"
    issues: list[dict[str, str]] = []
    if not root.is_dir():
        raise ValueError(f"{side} campaign is not a directory: {root}")
    manifest = _load_campaign_manifest(manifest_path, side, issues)
    _validate_campaign_manifest(manifest, side, issues)

    discovered_stage_roots = _find_stage_roots(root, manifest)
    stage_manifests: dict[str, dict[str, Any]] = {}
    stage_manifest_paths: dict[str, Path] = {}
    expected_stages = _successful_numerical_stages(manifest)
    if not expected_stages:
        issues.append(
            _issue(
                side,
                "campaign",
                "campaign manifest contains no successful numerical stage",
            )
        )
    stage_roots = {
        stage: discovered_stage_roots[stage]
        for stage in expected_stages
        if stage in discovered_stage_roots
    }
    for stage in sorted(expected_stages):
        path, payload = _load_stage_manifest(
            stage=stage,
            stage_root=stage_roots.get(stage),
            side=side,
            issues=issues,
        )
        if path is not None:
            stage_manifest_paths[stage] = path
        if payload is not None:
            stage_manifests[stage] = payload
    return CampaignEvidence(
        root=root,
        manifest_path=manifest_path,
        manifest=manifest,
        stage_roots=stage_roots,
        stage_manifests=stage_manifests,
        stage_manifest_paths=stage_manifest_paths,
        issues=issues,
    )


def _metric_category(column: str) -> str | None:
    name = column.strip().lower().replace("-", "_")
    if any(token in name for token in DIAGNOSTIC_TOKENS):
        return "diagnostic"
    if any(token in name for token in DECISION_TOKENS):
        return "decision"
    if any(token in name for token in FIT_TOKENS):
        return "fit"
    if name in {"mean", "median", "sd", "std", "2.5%", "50%", "97.5%"}:
        return "posterior"
    if name.startswith("q") and name[1:].replace("_", "").isdigit():
        return "posterior"
    if any(
        token in name
        for token in (
            "_mean",
            "_median",
            "_sd",
            "_q025",
            "_q10",
            "_q25",
            "_q50",
            "_q75",
            "_q90",
            "_q975",
        )
    ):
        return "posterior"
    return None


def _serializable_value(value: Any) -> Any:
    if value is None:
        return None
    if isinstance(value, (np.bool_, bool)):
        return bool(value)
    if isinstance(value, (np.integer, int)) and not isinstance(value, bool):
        return int(value)
    if isinstance(value, (np.floating, float)):
        return None if not math.isfinite(float(value)) else float(value)
    if pd.isna(value):
        return None
    return str(value)


def _row_key(row: pd.Series, columns: Iterable[str], occurrence: int) -> str:
    payload = {column: _serializable_value(row[column]) for column in columns}
    if not payload:
        payload = {"row": occurrence}
    return json.dumps(
        payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    )


def _table_records(evidence: CampaignEvidence) -> dict[tuple[str, str, str, str], Any]:
    records: dict[tuple[str, str, str, str], Any] = {}
    for stage, root in sorted(evidence.stage_roots.items()):
        for path in sorted(root.rglob("*.csv")):
            lowered_parts = {part.lower() for part in path.relative_to(root).parts}
            if lowered_parts & {"chains", "pilots", "data_audit"}:
                continue
            try:
                frame = pd.read_csv(path)
            except (OSError, UnicodeDecodeError, pd.errors.ParserError):
                continue
            metric_columns = {
                str(column): _metric_category(str(column)) for column in frame.columns
            }
            metric_columns = {
                column: category
                for column, category in metric_columns.items()
                if category is not None
            }
            if not metric_columns:
                continue
            identity = [
                column for column in IDENTITY_COLUMNS if column in frame.columns
            ]
            relative = path.relative_to(root).as_posix()
            duplicate_counts: dict[str, int] = {}
            for row_position, (_, row) in enumerate(frame.iterrows()):
                base_key = _row_key(row, identity, row_position)
                occurrence = duplicate_counts.get(base_key, 0)
                duplicate_counts[base_key] = occurrence + 1
                key = base_key if occurrence == 0 else f"{base_key}#{occurrence + 1}"
                for column, category in metric_columns.items():
                    value = _serializable_value(row[column])
                    records[(stage, relative, key, column)] = (category, value)
                    if column.lower() == "pooled_samples":
                        records[(stage, relative, key, "pooling_enabled")] = (
                            "decision",
                            bool(value is not None and float(value) > 0.0),
                        )
    return records


def _flatten_scalars(value: Any, prefix: str = "") -> Iterable[tuple[str, Any]]:
    if isinstance(value, Mapping):
        for key, item in value.items():
            path = f"{prefix}.{key}" if prefix else str(key)
            yield from _flatten_scalars(item, path)
    elif isinstance(value, list):
        for index, item in enumerate(value):
            yield from _flatten_scalars(item, f"{prefix}[{index}]")
    else:
        yield prefix, _serializable_value(value)


def _decision_records(
    evidence: CampaignEvidence,
) -> dict[tuple[str, str, str, str], Any]:
    records: dict[tuple[str, str, str, str], Any] = {}
    for stage, payload in evidence.stage_manifests.items():
        protocol = payload.get("protocol", {})
        for path, value in _flatten_scalars(protocol):
            lowered = path.lower()
            if any(token in lowered for token in DECISION_TOKENS):
                records[(stage, "manifest.json", "{}", f"protocol.{path}")] = (
                    "decision",
                    value,
                )
    for stage, root in evidence.stage_roots.items():
        for path in sorted(root.rglob("*gate*.json")):
            try:
                payload = _read_json(path)
            except ValueError:
                continue
            relative = path.relative_to(root).as_posix()
            for field_name, value in _flatten_scalars(payload):
                lowered = field_name.lower()
                if any(token in lowered for token in DECISION_TOKENS):
                    records[(stage, relative, "{}", field_name)] = (
                        "decision",
                        value,
                    )
    return records


def _as_float(value: Any) -> float | None:
    if isinstance(value, bool) or value is None:
        return None
    try:
        result = float(value)
    except (TypeError, ValueError):
        return None
    return result if math.isfinite(result) else None


def _threshold_number(value: Any) -> float | None:
    if isinstance(value, Mapping) and "value" in value:
        value = value["value"]
    return _as_float(value)


ABSOLUTE_THRESHOLD_NAMES = {
    "absolute",
    "abs",
    "max_absolute_difference",
    "absolute_max",
}
RELATIVE_THRESHOLD_NAMES = {
    "relative",
    "rel",
    "max_relative_difference",
    "relative_max",
}


def _named_threshold(policy: Mapping[str, Any], names: set[str]) -> float | None:
    for key, value in policy.items():
        result = _threshold_number(value)
        if str(key).lower() in names and result is not None:
            return result
    return None


def _threshold_from_policy(value: Any, source: str) -> Threshold | None:
    number = _threshold_number(value)
    if number is not None:
        return Threshold(absolute=number, source=source)
    if not isinstance(value, Mapping):
        return None
    absolute = _named_threshold(value, ABSOLUTE_THRESHOLD_NAMES)
    relative = _named_threshold(value, RELATIVE_THRESHOLD_NAMES)
    if absolute is None and relative is None:
        return None
    return Threshold(absolute, relative, source)


def _parse_threshold_block(
    block: Mapping[str, Any], source: str
) -> dict[tuple[str, str], Threshold]:
    policies: dict[tuple[str, str], Threshold] = {}
    category_aliases = {
        "posterior": "posterior",
        "posterior_summaries": "posterior",
        "summaries": "posterior",
        "diagnostic": "diagnostic",
        "diagnostics": "diagnostic",
        "fit": "fit",
        "fit_metrics": "fit",
        "residuals": "fit",
    }
    for raw_category, raw_policy in block.items():
        category = category_aliases.get(str(raw_category).lower())
        if category is None:
            continue
        category_policy = _threshold_from_policy(raw_policy, source)
        if not isinstance(raw_policy, Mapping):
            if category_policy is not None:
                policies[(category, "*")] = category_policy
            continue
        if category_policy is not None:
            policies[(category, "*")] = category_policy
        for metric, raw_metric_policy in raw_policy.items():
            if str(metric).lower() in (
                ABSOLUTE_THRESHOLD_NAMES | RELATIVE_THRESHOLD_NAMES
            ):
                continue
            metric_policy = _threshold_from_policy(raw_metric_policy, source)
            if metric_policy is not None:
                policies[(category, str(metric))] = metric_policy
    return policies


def _comparison_thresholds(
    evidence: CampaignEvidence, stage: str
) -> dict[tuple[str, str], Threshold]:
    policies: dict[tuple[str, str], Threshold] = {}
    payloads = (("campaign_manifest.json", evidence.manifest),)
    if stage in evidence.stage_manifests:
        payloads += ((f"{stage}/manifest.json", evidence.stage_manifests[stage]),)
    accepted_names = {
        "comparison_thresholds",
        "scientific_comparison_thresholds",
        "acceptance_thresholds",
    }
    for source, payload in payloads:
        stack: list[Mapping[Any, Any]] = [payload]
        while stack:
            item = stack.pop()
            if not isinstance(item, Mapping):
                continue
            for key, value in item.items():
                if str(key).lower() in accepted_names and isinstance(value, Mapping):
                    policies.update(_parse_threshold_block(value, source))
                elif isinstance(value, Mapping):
                    stack.append(value)
    return policies


def _select_threshold(
    policies: Mapping[tuple[str, str], Threshold], category: str, metric: str
) -> Threshold | None:
    return policies.get((category, metric)) or policies.get((category, "*"))


def _same_threshold(left: Threshold | None, right: Threshold | None) -> bool:
    if left is None or right is None:
        return left is right
    return left.absolute == right.absolute and left.relative == right.relative


def _values_equal(left: Any, right: Any) -> bool:
    if left is None or right is None:
        return left is right
    left_number = _as_float(left)
    right_number = _as_float(right)
    if left_number is not None and right_number is not None:
        return left_number == right_number
    return left == right


def _numeric_difference_status(
    baseline: float,
    candidate: float,
    baseline_threshold: Threshold | None,
    candidate_threshold: Threshold | None,
) -> tuple[str, float, float, str]:
    absolute_delta = abs(candidate - baseline)
    relative_delta = (
        absolute_delta / abs(baseline)
        if baseline != 0.0
        else (0.0 if absolute_delta == 0.0 else math.inf)
    )
    if not _same_threshold(baseline_threshold, candidate_threshold):
        return (
            "human_review_required",
            absolute_delta,
            relative_delta,
            "comparison threshold is missing from one campaign or changed between campaigns",
        )
    if baseline_threshold is None:
        return (
            "human_review_required",
            absolute_delta,
            relative_delta,
            "no scientific comparison threshold is recorded in the manifests",
        )
    checks = []
    if baseline_threshold.absolute is not None:
        checks.append(absolute_delta <= baseline_threshold.absolute)
    if baseline_threshold.relative is not None:
        checks.append(relative_delta <= baseline_threshold.relative)
    accepted = bool(checks) and all(checks)
    return (
        "accepted_difference" if accepted else "scientific_difference",
        absolute_delta,
        relative_delta,
        "within recorded comparison threshold"
        if accepted
        else "exceeds recorded comparison threshold",
    )


def _difference_status(
    *,
    category: str,
    metric: str,
    baseline: Any,
    candidate: Any,
    baseline_threshold: Threshold | None,
    candidate_threshold: Threshold | None,
    contracts_compatible: bool,
    baseline_present: bool = True,
    candidate_present: bool = True,
) -> tuple[str, float | None, float | None, str]:
    if not baseline_present or not candidate_present:
        if "threshold" in metric.lower():
            return (
                "human_review_required",
                None,
                None,
                "a recorded threshold policy is missing from one campaign",
            )
        return (
            "scientific_difference",
            None,
            None,
            "row or recorded decision exists in only one campaign",
        )
    if _values_equal(baseline, candidate):
        return "identical", 0.0, 0.0, ""
    if "threshold" in metric.lower():
        return (
            "human_review_required",
            None,
            None,
            "recorded threshold policies differ",
        )
    if baseline is None or candidate is None:
        return (
            "human_review_required",
            None,
            None,
            "a recorded scientific value is unavailable in one campaign",
        )
    if category == "decision":
        return (
            "scientific_difference",
            None,
            None,
            "recorded convergence, extension, or pooling evidence changed",
        )
    if category == "diagnostic" and not contracts_compatible:
        return (
            "incompatible",
            None,
            None,
            "diagnostic contracts differ; numerical diagnostics are not comparable",
        )
    left_number = _as_float(baseline)
    right_number = _as_float(candidate)
    if left_number is None or right_number is None:
        return (
            "human_review_required",
            None,
            None,
            "non-numeric scientific values differ",
        )
    return _numeric_difference_status(
        left_number,
        right_number,
        baseline_threshold,
        candidate_threshold,
    )


def _compare_records(
    baseline: CampaignEvidence,
    candidate: CampaignEvidence,
    baseline_records: Mapping[tuple[str, str, str, str], Any],
    candidate_records: Mapping[tuple[str, str, str, str], Any],
    category: str,
    contracts_compatible: bool,
) -> pd.DataFrame:
    columns = (
        "stage",
        "source",
        "row_key",
        "metric",
        "baseline_value",
        "candidate_value",
        "absolute_delta",
        "relative_delta",
        "threshold_absolute",
        "threshold_relative",
        "threshold_source",
        "status",
        "review_reason",
    )
    rows = []
    baseline_policies: dict[str, dict[tuple[str, str], Threshold]] = {}
    candidate_policies: dict[str, dict[tuple[str, str], Threshold]] = {}
    keys = {
        key
        for key, (record_category, unused) in baseline_records.items()
        if record_category == category
    } | {
        key
        for key, (record_category, unused) in candidate_records.items()
        if record_category == category
    }
    for stage, source, row_key, metric in sorted(keys):
        baseline_entry = baseline_records.get((stage, source, row_key, metric))
        candidate_entry = candidate_records.get((stage, source, row_key, metric))
        baseline_value = baseline_entry[1] if baseline_entry else None
        candidate_value = candidate_entry[1] if candidate_entry else None
        baseline_policies.setdefault(stage, _comparison_thresholds(baseline, stage))
        candidate_policies.setdefault(stage, _comparison_thresholds(candidate, stage))
        left_threshold = _select_threshold(baseline_policies[stage], category, metric)
        right_threshold = _select_threshold(candidate_policies[stage], category, metric)
        status, absolute_delta, relative_delta, reason = _difference_status(
            category=category,
            metric=metric,
            baseline=baseline_value,
            candidate=candidate_value,
            baseline_threshold=left_threshold,
            candidate_threshold=right_threshold,
            contracts_compatible=contracts_compatible,
            baseline_present=baseline_entry is not None,
            candidate_present=candidate_entry is not None,
        )
        agreed_threshold = (
            left_threshold if _same_threshold(left_threshold, right_threshold) else None
        )
        rows.append(
            {
                "stage": stage,
                "source": source,
                "row_key": row_key,
                "metric": metric,
                "baseline_value": baseline_value,
                "candidate_value": candidate_value,
                "absolute_delta": absolute_delta,
                "relative_delta": relative_delta,
                "threshold_absolute": (
                    agreed_threshold.absolute if agreed_threshold else None
                ),
                "threshold_relative": (
                    agreed_threshold.relative if agreed_threshold else None
                ),
                "threshold_source": agreed_threshold.source
                if agreed_threshold
                else None,
                "status": status,
                "review_reason": reason,
            }
        )
    return pd.DataFrame(rows, columns=pd.Index(columns))


def _artifact_kind(path: str) -> str:
    suffix = Path(path).suffix.lower()
    if suffix in {".pdf", ".png", ".tif", ".tiff", ".svg"}:
        return "figure"
    if suffix in {".md", ".tex", ".docx"}:
        return "claim_or_report"
    if suffix in {".csv", ".json"}:
        return "data_or_evidence"
    return "other"


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _discover_unregistered_artifacts(
    stage: str, root: Path
) -> dict[tuple[str, str], str]:
    inventory: dict[tuple[str, str], str] = {}
    resolved_root = root.resolve()
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        try:
            resolved_path = path.resolve()
        except (OSError, RuntimeError):
            continue
        if not _is_relative_to(resolved_path, resolved_root):
            continue
        relative_path = path.relative_to(root)
        if set(part.lower() for part in relative_path.parts) & {"chains", "pilots"}:
            continue
        if path.suffix.lower() not in {
            ".csv",
            ".json",
            ".md",
            ".pdf",
            ".png",
            ".tif",
            ".tiff",
            ".svg",
        }:
            continue
        inventory[(stage, relative_path.as_posix())] = _sha256(path)
    return inventory


def _artifact_inventory(evidence: CampaignEvidence) -> dict[tuple[str, str], str]:
    inventory: dict[tuple[str, str], str] = {}
    for stage, root in evidence.stage_roots.items():
        manifest = evidence.stage_manifests.get(stage, {})
        registered = manifest.get("artifact_sha256", {})
        if isinstance(registered, Mapping):
            for raw_path, digest in registered.items():
                _, relative, error = _resolve_registered_artifact(root, raw_path)
                if error is None and relative is not None:
                    inventory[(stage, relative)] = str(digest)
            if registered:
                continue
        inventory.update(_discover_unregistered_artifacts(stage, root))
    return inventory


def _compare_artifacts(
    baseline: CampaignEvidence, candidate: CampaignEvidence
) -> pd.DataFrame:
    columns = (
        "stage",
        "path",
        "kind",
        "baseline_sha256",
        "candidate_sha256",
        "status",
    )
    left = _artifact_inventory(baseline)
    right = _artifact_inventory(candidate)
    rows = []
    for stage, path in sorted(set(left) | set(right)):
        baseline_hash = left.get((stage, path))
        candidate_hash = right.get((stage, path))
        if baseline_hash is None:
            status = "added"
        elif candidate_hash is None:
            status = "removed"
        elif baseline_hash == candidate_hash:
            status = "identical"
        else:
            status = "changed"
        rows.append(
            {
                "stage": stage,
                "path": path,
                "kind": _artifact_kind(path),
                "baseline_sha256": baseline_hash,
                "candidate_sha256": candidate_hash,
                "status": status,
            }
        )
    return pd.DataFrame(rows, columns=pd.Index(columns))


def _affected_outputs(
    comparisons: Iterable[pd.DataFrame], artifacts: pd.DataFrame
) -> pd.DataFrame:
    columns = ("stage", "kind", "identifier", "reason")
    changed_stages: set[str] = set()
    for frame in comparisons:
        if not frame.empty:
            changed_stages.update(
                frame.loc[frame["status"] != "identical", "stage"].astype(str)
            )
    if not artifacts.empty:
        changed_stages.update(
            artifacts.loc[artifacts["status"] != "identical", "stage"].astype(str)
        )
    rows = []
    for stage in sorted(changed_stages):
        spec = STAGE_BY_NAME.get(stage)
        if spec is None:
            continue
        for figure in spec.figures:
            rows.append(
                {
                    "stage": stage,
                    "kind": "figure_or_table",
                    "identifier": figure,
                    "reason": "underlying campaign evidence differs",
                }
            )
        for claim in spec.claims:
            rows.append(
                {
                    "stage": stage,
                    "kind": "claim",
                    "identifier": claim,
                    "reason": "supporting values, decisions, or artifacts differ",
                }
            )
    if not artifacts.empty:
        for row in artifacts.loc[
            (artifacts["status"] != "identical")
            & artifacts["kind"].isin(["figure", "claim_or_report"])
        ].itertuples(index=False):
            rows.append(
                {
                    "stage": row.stage,
                    "kind": row.kind,
                    "identifier": row.path,
                    "reason": f"registered artifact is {row.status}",
                }
            )
    return pd.DataFrame(rows, columns=pd.Index(columns)).drop_duplicates(
        ignore_index=True
    )


def _status_counts(frames: Iterable[pd.DataFrame]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for frame in frames:
        if frame.empty or "status" not in frame:
            continue
        for status, count in frame["status"].value_counts().items():
            counts[str(status)] = counts.get(str(status), 0) + int(count)
    return dict(sorted(counts.items()))


def _overall_status(
    *,
    issues: list[dict[str, str]],
    contracts_compatible: bool,
    counts: Mapping[str, int],
    artifact_counts: Mapping[str, int],
) -> str:
    if issues:
        return "incomplete"
    if not contracts_compatible:
        return "incompatible_diagnostic_contract"
    if counts.get("scientific_difference", 0):
        return "scientific_difference"
    if counts.get("human_review_required", 0) or counts.get("incompatible", 0):
        return "human_review_required"
    if counts.get("accepted_difference", 0):
        return "accepted_difference"
    if any(
        artifact_counts.get(status, 0) for status in ("added", "removed", "changed")
    ):
        return "human_review_required"
    return "identical"


def _write_csv(path: Path, frame: pd.DataFrame) -> None:
    frame.to_csv(path, index=False, lineterminator="\n")


def _markdown_summary(payload: Mapping[str, Any]) -> str:
    counts = payload["counts"]
    affected = payload["affected"]
    issues = payload["manifest_issues"]
    contract = payload["diagnostic_contract"]
    lines = [
        "# Comparaison de campagnes article",
        "",
        f"**Statut :** `{payload['status']}`",
        "",
        f"- Campagne historique : `{payload['baseline']}`",
        f"- Campagne candidate : `{payload['candidate']}`",
        f"- Contrat historique : `{contract['baseline']}`",
        f"- Contrat candidat : `{contract['candidate']}`",
        f"- Contrats compatibles : `{contract['compatible']}`",
        "",
        "## Bilan machine-readable",
        "",
        "| Statut élémentaire | Nombre |",
        "| --- | ---: |",
    ]
    lines.extend(f"| `{status}` | {count} |" for status, count in counts.items())
    if not counts:
        lines.append("| `aucun élément comparable` | 0 |")
    lines.extend(
        [
            "",
            "Les différences scientifiques ne sont acceptées automatiquement que "
            "si les deux manifests enregistrent le même seuil de comparaison. Une "
            "différence sans seuil est explicitement envoyée en revue humaine.",
            "",
            "## Sorties et affirmations potentiellement affectées",
            "",
        ]
    )
    if affected:
        lines.extend(
            f"- `{item['stage']}` — {item['kind']} : {item['identifier']}"
            for item in affected
        )
    else:
        lines.append("Aucune sortie ou affirmation détectée comme affectée.")
    lines.extend(["", "## Problèmes de manifeste", ""])
    if issues:
        lines.extend(
            f"- `{item['side']}` / `{item['scope']}` : {item['issue']}"
            for item in issues
        )
    else:
        lines.append("Aucun problème de manifeste détecté.")
    lines.extend(
        [
            "",
            "## Fichiers détaillés",
            "",
            *[f"- `{name}`" for name in REPORT_FILES if name != "comparison.md"],
            "",
        ]
    )
    return "\n".join(lines)


def compare_campaigns(
    baseline_root: Path, candidate_root: Path, output: Path
) -> dict[str, Any]:
    """Compare two campaigns and write a report without mutating either source."""

    baseline_root = baseline_root.resolve()
    candidate_root = candidate_root.resolve()
    output = output.resolve()
    for label, campaign in (("baseline", baseline_root), ("candidate", candidate_root)):
        if _is_relative_to(output, campaign):
            raise ValueError(
                f"comparison output must be outside the {label} campaign: {output}"
            )
    if output.exists() and not output.is_dir():
        raise ValueError(f"comparison output must be a directory: {output}")

    baseline = _load_campaign(baseline_root, "baseline")
    candidate = _load_campaign(candidate_root, "candidate")
    comparison_issues: list[dict[str, str]] = []
    if baseline.successful_numerical_stages != candidate.successful_numerical_stages:
        comparison_issues.append(
            _issue(
                "comparison",
                "campaign",
                "successful numerical stage sets differ: "
                f"baseline={sorted(baseline.successful_numerical_stages)!r}, "
                f"candidate={sorted(candidate.successful_numerical_stages)!r}",
            )
        )
    contracts_compatible = (
        baseline.diagnostic_contract is not None
        and baseline.diagnostic_contract == candidate.diagnostic_contract
    )

    baseline_records = _table_records(baseline)
    candidate_records = _table_records(candidate)
    baseline_records.update(_decision_records(baseline))
    candidate_records.update(_decision_records(candidate))
    posterior = _compare_records(
        baseline,
        candidate,
        baseline_records,
        candidate_records,
        "posterior",
        contracts_compatible,
    )
    diagnostics = _compare_records(
        baseline,
        candidate,
        baseline_records,
        candidate_records,
        "diagnostic",
        contracts_compatible,
    )
    decisions = _compare_records(
        baseline,
        candidate,
        baseline_records,
        candidate_records,
        "decision",
        contracts_compatible,
    )
    fit = _compare_records(
        baseline,
        candidate,
        baseline_records,
        candidate_records,
        "fit",
        contracts_compatible,
    )
    artifacts = _compare_artifacts(baseline, candidate)
    affected = _affected_outputs((posterior, diagnostics, decisions, fit), artifacts)
    issues = [*baseline.issues, *candidate.issues, *comparison_issues]
    semantic_counts = _status_counts((posterior, diagnostics, decisions, fit))
    artifact_counts = (
        {
            str(status): int(count)
            for status, count in artifacts["status"].value_counts().items()
        }
        if not artifacts.empty
        else {}
    )
    overall = _overall_status(
        issues=issues,
        contracts_compatible=contracts_compatible,
        counts=semantic_counts,
        artifact_counts=artifact_counts,
    )

    payload: dict[str, Any] = {
        "schema_version": COMPARISON_SCHEMA_VERSION,
        "generated_at": _now(),
        "status": overall,
        "read_only_campaigns": True,
        "baseline": str(baseline.root),
        "candidate": str(candidate.root),
        "diagnostic_contract": {
            "baseline": baseline.diagnostic_contract,
            "candidate": candidate.diagnostic_contract,
            "compatible": contracts_compatible,
        },
        "counts": semantic_counts,
        "artifact_counts": artifact_counts,
        "tables": {
            "posterior": "posterior_comparison.csv",
            "diagnostics": "diagnostic_comparison.csv",
            "decisions": "decision_comparison.csv",
            "fit": "fit_comparison.csv",
            "artifacts": "artifact_comparison.csv",
            "affected_outputs": "affected_outputs.csv",
            "manifest_issues": "manifest_issues.csv",
        },
        "affected": affected.to_dict(orient="records"),
        "manifest_issues": issues,
    }

    output.mkdir(parents=True, exist_ok=True)
    _write_csv(output / "posterior_comparison.csv", posterior)
    _write_csv(output / "diagnostic_comparison.csv", diagnostics)
    _write_csv(output / "decision_comparison.csv", decisions)
    _write_csv(output / "fit_comparison.csv", fit)
    _write_csv(output / "artifact_comparison.csv", artifacts)
    _write_csv(output / "affected_outputs.csv", affected)
    _write_csv(
        output / "manifest_issues.csv",
        pd.DataFrame(
            issues,
            columns=pd.Index(["side", "scope", "issue"]),
        ),
    )
    write_json_atomic(output / "comparison.json", payload)
    (output / "comparison.md").write_text(
        _markdown_summary(payload), encoding="utf-8", newline="\n"
    )
    return payload


__all__ = ["compare_campaigns"]
