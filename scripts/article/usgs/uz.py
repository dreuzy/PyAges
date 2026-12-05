# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Build the deterministic unsaturated-zone overlay for the USGS campaign.

Unsaturated-zone (UZ) travel time delays a tracer before it reaches the water
table; it is therefore distinct from saturated groundwater age.  This module
preserves the physical delay reported by the source while creating explicit
effective-delay variants for the discretized forward calculation.
"""

from __future__ import annotations

import copy
import csv
import json
import math
import shutil
from pathlib import Path
from typing import Any, Iterable, Mapping

import numpy as np

from .common import semantic_tree_manifest, sha256_file, write_json
from .runtime import build_problem, published_free

ACTIVE_TREATMENTS = {"-99", "by uz parm"}
INACTIVE_TREATMENTS = {"0"}
VALIDATION_OFFSETS = (-0.25, 0.0, 0.25)
FINAL_OFFSET = 0.25
FINAL_VARIANT = "uz_policy_plus_half_step"
EXPECTED_POSITIVE_CASES = 116
EXPECTED_MODIFIED_OBSERVATIONS = 332


def _treatment(value: object) -> str:
    return str(value).strip().lower()


def _write_csv(path: Path, rows: Iterable[Mapping[str, object]]) -> None:
    materialized = list(rows)
    if not materialized:
        raise RuntimeError(f"refusing to write an empty CSV: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    with temporary.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(
            stream, fieldnames=list(materialized[0]), lineterminator="\n"
        )
        writer.writeheader()
        writer.writerows(materialized)
    temporary.replace(path)


def positive_uz_cases(campaign: Path) -> list[tuple[Path, dict[str, Any]]]:
    """Return source cases containing at least one positive UZ travel time."""

    rows = []
    for path in sorted((campaign / "inputs" / "cases").glob("*/case.json")):
        case = json.loads(path.read_text(encoding="utf-8"))
        if any(float(item["uz_years"]) > 0.0 for item in case["observations"]):
            rows.append((path, case))
    if len(rows) != EXPECTED_POSITIVE_CASES:
        raise RuntimeError(
            f"expected {EXPECTED_POSITIVE_CASES} positive-UZ cases, got {len(rows)}"
        )
    return rows


def _active_cohort(case: Mapping[str, Any]) -> str:
    codes = {
        _treatment(item["uz_treatment"])
        for item in case["observations"]
        if float(item["uz_years"]) > 0.0
        and _treatment(item["uz_treatment"]) in ACTIVE_TREATMENTS
    }
    unexpected = {
        _treatment(item["uz_treatment"])
        for item in case["observations"]
        if float(item["uz_years"]) > 0.0
        and _treatment(item["uz_treatment"])
        not in ACTIVE_TREATMENTS | INACTIVE_TREATMENTS
    }
    if unexpected:
        raise RuntimeError(
            f"{case['candidate_key']}: unexpected UZ treatments {sorted(unexpected)}"
        )
    if len(codes) != 1:
        raise RuntimeError(
            f"{case['candidate_key']}: expected one active UZ cohort, got {sorted(codes)}"
        )
    return next(iter(codes))


def transform_case(
    source_case: Mapping[str, Any], *, offset: float, variant: str
) -> tuple[dict[str, Any], list[dict[str, object]]]:
    """Apply one UZ timing policy without changing saturated-age parameters."""

    case = copy.deepcopy(dict(source_case))
    changes: list[dict[str, object]] = []
    for observation in case["observations"]:
        years = float(observation["uz_years"])
        code = _treatment(observation["uz_treatment"])
        original_apply = bool(observation["apply_uz"])
        observation["uz_years_physical"] = years
        observation["uz_years_effective"] = years
        observation["uz_rounding_rule"] = "none"
        observation["uz_grid_phase_offset_years"] = 0.0
        if years <= 0.0:
            action = "zero_duration_unchanged"
        elif code in ACTIVE_TREATMENTS:
            observation["apply_uz"] = True
            observation["uz_years"] = years + offset
            observation["uz_years_effective"] = years + offset
            observation["uz_rounding_rule"] = (
                "physical_plus_grid_phase_offset" if offset != 0.0 else "physical_value"
            )
            observation["uz_grid_phase_offset_years"] = offset
            action = "activated_constant" if code == "-99" else "kept_parameter_active"
        elif code in INACTIVE_TREATMENTS:
            observation["apply_uz"] = False
            action = "explicit_zero_treatment_unchanged"
        else:
            raise RuntimeError(
                f"{case['candidate_key']}/{observation['element']}: "
                f"unknown UZ treatment {code!r}"
            )
        changes.append(
            {
                "candidate_key": str(case["candidate_key"]),
                "element": str(observation["element"]),
                "tracer": str(observation["tracer"]),
                "uz_treatment": code,
                "original_uz_years": years,
                "corrected_uz_years": float(observation["uz_years"]),
                "original_apply_uz": original_apply,
                "corrected_apply_uz": bool(observation["apply_uz"]),
                "action": action,
                "variant": variant,
            }
        )
    return case, changes


def _predict(campaign: Path, case: Mapping[str, Any], runtime: Path) -> np.ndarray:
    problem = build_problem(campaign, case, runtime)
    assert problem.lpm is not None
    published = published_free(case)
    names = list(problem.lpm.get_param_names())
    return np.asarray(
        problem.predict([float(published[name]) for name in names]), dtype=float
    )


def _validate_variant(
    campaign: Path,
    source_case: Mapping[str, Any],
    candidate: Mapping[str, Any],
    *,
    variant: str,
    offset: float,
    runtime: Path,
) -> dict[str, object]:
    modeled = _predict(campaign, candidate, runtime)
    archived = np.asarray(
        [float(item["published_modeled"]) for item in candidate["observations"]]
    )
    sigma = np.asarray([float(item["sigma"]) for item in candidate["observations"]])
    difference = (modeled - archived) / sigma
    rms = float(np.sqrt(np.mean(np.square(difference))))
    return {
        "candidate_key": str(candidate["candidate_key"]),
        "study_area": str(candidate["study_area"]),
        "lpm_name": str(candidate["model"]["tracerlpm_name"]),
        "cohort": _active_cohort(source_case),
        "variant": variant,
        "phase_offset_years": offset,
        "n_observations": len(difference),
        "rms_difference_sigma": rms,
        "max_abs_difference_sigma": float(np.max(np.abs(difference))),
        "forward_equivalent_0p25_sigma": rms <= 0.25,
    }


def build_overlay(
    campaign: Path, *, validate_forward: bool = True, replace: bool = False
) -> dict[str, Any]:
    """Materialize all 116 corrected cases without altering base inputs."""
    campaign = campaign.resolve()
    root = campaign / "inputs" / "uz_overlay"
    if root.exists():
        if not replace:
            raise RuntimeError(f"UZ overlay already exists: {root}")
        if root.resolve() != (campaign / "inputs" / "uz_overlay").resolve():
            raise RuntimeError(f"refusing to replace unexpected path: {root}")
        shutil.rmtree(root)
    cases_root = root / "cases"
    runtime_root = campaign / "runtime" / "uz_validation"
    rows = positive_uz_cases(campaign)
    changes: list[dict[str, object]] = []
    overlay_index: list[dict[str, object]] = []
    validation_rows: list[dict[str, object]] = []
    for source_path, source_case in rows:
        key = str(source_case["candidate_key"])
        if validate_forward:
            for offset in VALIDATION_OFFSETS:
                variant = (
                    "uz_policy_minus_half_step"
                    if math.isclose(offset, -0.25)
                    else "uz_policy_nominal"
                    if math.isclose(offset, 0.0)
                    else FINAL_VARIANT
                )
                candidate, _ = transform_case(
                    source_case, offset=offset, variant=variant
                )
                validation_rows.append(
                    _validate_variant(
                        campaign,
                        source_case,
                        candidate,
                        variant=variant,
                        offset=offset,
                        runtime=runtime_root / variant / key,
                    )
                )
        final_case, case_changes = transform_case(
            source_case, offset=FINAL_OFFSET, variant=FINAL_VARIANT
        )
        final_case["task_preprocessing"] = {
            "schema_version": 1,
            "source_case": source_path.relative_to(campaign).as_posix(),
            "source_case_sha256": sha256_file(source_path),
            "policy": FINAL_VARIANT,
            "phase_offset_years": FINAL_OFFSET,
        }
        overlay_path = cases_root / key / "case.json"
        write_json(overlay_path, final_case)
        overlay_hash = sha256_file(overlay_path)
        for change in case_changes:
            change["source_case"] = source_path.relative_to(campaign).as_posix()
            change["source_case_sha256"] = sha256_file(source_path)
            change["overlay_case"] = overlay_path.relative_to(campaign).as_posix()
            change["overlay_case_sha256"] = overlay_hash
            changes.append(change)
        overlay_index.append(
            {
                "candidate_key": key,
                "source_case": source_path.relative_to(campaign).as_posix(),
                "source_case_sha256": sha256_file(source_path),
                "overlay_case": overlay_path.relative_to(campaign).as_posix(),
                "overlay_case_sha256": overlay_hash,
            }
        )
    if len(changes) != EXPECTED_MODIFIED_OBSERVATIONS:
        raise RuntimeError(
            f"expected {EXPECTED_MODIFIED_OBSERVATIONS} overlay rows, got {len(changes)}"
        )
    _write_csv(root / "overlay_index.csv", overlay_index)
    _write_csv(root / "overlay_manifest.csv", changes)
    if validation_rows:
        _write_csv(root / "direct_variant_validation.csv", validation_rows)
    policy = {
        "schema_version": 1,
        "positive_uz_cases": len(rows),
        "modified_observations": len(changes),
        "active_treatments": sorted(ACTIVE_TREATMENTS),
        "inactive_treatments": sorted(INACTIVE_TREATMENTS),
        "physical_duration": "original uz_years retained in overlay_manifest.csv",
        "grid_alignment": "global center-to-edge offset for 0.5-year histories",
        "final_offset_years": FINAL_OFFSET,
        "final_variant": FINAL_VARIANT,
        "validation_offsets_years": list(VALIDATION_OFFSETS),
        "forward_validation_performed": bool(validation_rows),
    }
    write_json(root / "policy.json", policy, canonical=True)
    manifest = semantic_tree_manifest(root)
    write_json(root / "manifest.json", manifest, canonical=True)
    return policy


__all__ = ["build_overlay", "positive_uz_cases", "transform_case"]
