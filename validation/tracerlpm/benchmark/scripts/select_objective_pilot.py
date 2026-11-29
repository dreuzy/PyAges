# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Select the deterministic stratified pilot for the paired objective study."""

from __future__ import annotations

import csv
import hashlib
import json
import math
from datetime import datetime
from pathlib import Path

import yaml

from .generate_inversion_pilot import expanded_cases
from .run_objective_benchmark import DEFAULT_CONFIGS

STRATA = (
    ("low_age_wide", 5.0, "wide", 0.10, False),
    ("low_age_intermediate", 5.0, "intermediate", 0.20, False),
    ("mid_age_narrow_low_noise", 20.0, "narrow", 0.01, True),
    ("mid_age_wide_high_noise", 20.0, "wide", 0.20, True),
    ("mid_age_intermediate_low_noise", 20.0, "intermediate", 0.05, False),
    ("mid_age_intermediate_high_noise", 20.0, "intermediate", 0.20, True),
    ("high_age_wide", 50.0, "wide", 0.10, False),
    ("high_age_intermediate", 50.0, "intermediate", 0.20, False),
)
WIDTHS = {
    "EPM": {"wide": 0.05, "intermediate": 2.0, "narrow": 9.0},
    "DM": {"wide": 1.0, "intermediate": 0.2, "narrow": 0.02},
}


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _expanded(config_paths: tuple[Path, ...]) -> dict[str, dict]:
    cases = {}
    for config_path in config_paths:
        config = yaml.safe_load(config_path.read_text(encoding="utf-8"))
        for case in expanded_cases(config):
            case_id = str(case["case_id"])
            if case_id in cases:
                raise ValueError(f"Identifiant dupliqué entre configurations: {case_id}")
            cases[case_id] = case
    return cases


def _historical_rows(path: Path) -> dict[str, dict]:
    with path.open(encoding="utf-8", newline="") as stream:
        return {row["case_id"]: row for row in csv.DictReader(stream)}


def _display_secondary(case: dict) -> float:
    if case["model"] == "EPM":
        return float(case["true_parameters"]["eta"]) - 1.0
    return float(case["true_parameters"]["DP"])


def select(
    *,
    historical_results: Path,
    output: Path,
    config_paths: tuple[Path, ...] = DEFAULT_CONFIGS,
    observation_dir: Path | None = None,
) -> dict:
    """Write the predeclared 16-case design before any pilot inversion."""
    cases = _expanded(tuple(path.resolve() for path in config_paths))
    historical = _historical_rows(historical_results)
    if set(cases) != set(historical):
        raise ValueError("Les résultats historiques ne correspondent pas aux 480 cas")
    selected = []
    for model in ("EPM", "DM"):
        for stratum, tau, width_class, noise, prefer_boundary in STRATA:
            width = WIDTHS[model][width_class]
            candidates = [
                case
                for case in cases.values()
                if case["model"] == model
                and math.isclose(float(case["true_parameters"]["tau"]), tau)
                and math.isclose(_display_secondary(case), width)
                and math.isclose(
                    float(case["noise"]["relative_standard_deviation"]), noise
                )
            ]
            if prefer_boundary:
                boundary = [
                    case
                    for case in candidates
                    if historical[case["case_id"]]["pyages_boundary_hit"] == "True"
                ]
                if boundary:
                    candidates = boundary
            if not candidates:
                raise ValueError(f"Strate vide: {model} {stratum}")
            case = sorted(candidates, key=lambda item: item["case_id"])[0]
            history = historical[case["case_id"]]
            selected.append(
                {
                    "case_id": case["case_id"],
                    "model": model,
                    "stratum": stratum,
                    "true_tau": tau,
                    "width_class": width_class,
                    "true_secondary": width,
                    "noise_relative_sd": noise,
                    "seed": int(case["noise"]["seed"]),
                    "historical_boundary_hit": history["pyages_boundary_hit"] == "True",
                    "historical_objective": history[
                        "pyages_selected_objective_name"
                    ],
                }
            )
    case_ids = [item["case_id"] for item in selected]
    if len(case_ids) != 16 or len(set(case_ids)) != 16:
        raise AssertionError("Le plan pilote doit contenir exactement 16 cas uniques")
    payload = {
        "schema_version": 1,
        "created_at": datetime.now().astimezone().isoformat(),
        "selection_method": (
            "fixed model/age/width/noise strata; lexicographically first case, "
            "preferring a historical uncertainty_l2 boundary hit only in "
            "predeclared boundary strata"
        ),
        "historical_results": str(historical_results.resolve()),
        "historical_results_sha256": _sha256(historical_results),
        "configs": [
            {"path": str(path.resolve()), "sha256": _sha256(path.resolve())}
            for path in config_paths
        ],
        "observations": (
            None
            if observation_dir is None
            else {
                "path": str(observation_dir.resolve()),
                "mode": "read_only_reference",
                "manifests": [
                    {"path": str(path.resolve()), "sha256": _sha256(path.resolve())}
                    for path in sorted(
                        observation_dir.glob(
                            "manifest-tracerlpm-robustness-*-noise-v1.yaml"
                        )
                    )
                ],
            }
        ),
        "case_count": len(case_ids),
        "case_ids": case_ids,
        "historical_boundary_case_count": sum(
            item["historical_boundary_hit"] for item in selected
        ),
        "cases": selected,
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(
        json.dumps(payload, indent=2, allow_nan=False) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    return payload


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--historical-results", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--observations", type=Path, required=True)
    parser.add_argument("--config", action="append", type=Path, dest="configs")
    args = parser.parse_args()
    payload = select(
        historical_results=args.historical_results,
        output=args.output,
        config_paths=tuple(args.configs or DEFAULT_CONFIGS),
        observation_dir=args.observations,
    )
    print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()
