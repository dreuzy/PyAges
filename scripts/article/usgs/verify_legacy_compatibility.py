# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1
# pyright: reportArgumentType=false

"""Verify corrected TracerLPM compatibility semantics on classified cases."""

from __future__ import annotations

import argparse
import json
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any, cast

import numpy as np
import pandas as pd

from scripts.article.usgs.runtime import build_problem

REPLAYABLE_CLASSES = {
    "B_history_cells_and_oldest_boundary",
    "C_uz_physical_value_and_history_cells",
    "D_dm_vba_internal_grid",
}
OBJECTIVE_ABS_TOL = 1.0e-6
OBJECTIVE_REL_TOL = 1.0e-4


def _campaign_for(case_path: Path, case: dict[str, Any]) -> Path:
    preprocessing = case.get("task_preprocessing", {})
    source = preprocessing.get("source_campaign")
    if source:
        return Path(str(source))
    for parent in case_path.parents:
        if parent.name == "inputs":
            return parent.parent
    raise ValueError(f"cannot locate campaign for {case_path}")


def _rms(values: np.ndarray) -> float:
    return float(np.sqrt(np.mean(np.square(values))))


def _objective_reconciled(reported: float, recomputed: float) -> bool:
    tolerance = OBJECTIVE_ABS_TOL + OBJECTIVE_REL_TOL * max(1.0, abs(reported))
    return bool(abs(recomputed - reported) <= tolerance)


def _verify_one(row: dict[str, Any]) -> dict[str, Any]:
    key = str(row["candidate_key"])
    case_path = Path(str(row["case_json"]))
    try:
        case = json.loads(case_path.read_text(encoding="utf-8"))
        case["tracerlpm_compatibility"] = {
            "enabled": True,
            "sampling": "left_cell",
            "outside_oldest": "extend_oldest",
            "integration_backend": "legacy_tracerlpm_dm",
            "uz_value": "physical",
        }
        campaign = _campaign_for(case_path, case)
        with tempfile.TemporaryDirectory(prefix="pyages_legacy_verify_") as temporary:
            problem = build_problem(campaign, case, Path(temporary))
            if problem.lpm is None:
                raise RuntimeError("prepared problem has no LPM")
            names = list(problem.lpm.get_param_names())
            coordinates = [float(case["model"]["parameters"][name]) for name in names]
            modeled = np.asarray(problem.predict(coordinates), dtype=float)
        archived = np.asarray(
            [float(item["published_modeled"]) for item in case["observations"]],
            dtype=float,
        )
        observed = np.asarray(
            [float(item["observed"]) for item in case["observations"]],
            dtype=float,
        )
        sigma = np.asarray(
            [float(item["sigma"]) for item in case["observations"]],
            dtype=float,
        )
        direct = (modeled - archived) / sigma
        archived_residual = (archived - observed) / sigma
        pyages_residual = (modeled - observed) / sigma
        worst = int(np.argmax(np.abs(direct)))
        reported_chi = float(case["published_chi_square"])
        archive_chi = float(np.sum(np.square(archived_residual)))
        return {
            "candidate_key": key,
            "causal_class": row["causal_class"],
            "lpm_name": row["lpm_name"],
            "status": "success",
            "n_observations": len(modeled),
            "compatibility_rms_sigma": _rms(direct),
            "compatibility_max_abs_sigma": float(np.max(np.abs(direct))),
            "equivalent_0p25_sigma": bool(_rms(direct) <= 0.25),
            "worst_tracer": str(case["observations"][worst]["tracer"]),
            "tracerlpm_reported_chi_square": reported_chi,
            "archive_recomputed_chi_square": archive_chi,
            "pyages_chi_square_at_published_parameters": float(
                np.sum(np.square(pyages_residual))
            ),
            "archive_objective_reconciled": _objective_reconciled(
                reported_chi,
                archive_chi,
            ),
            "case_json": str(case_path),
            "error": "",
        }
    except Exception as exc:  # noqa: BLE001 - batch result must retain failures
        return {
            "candidate_key": key,
            "causal_class": row["causal_class"],
            "lpm_name": row["lpm_name"],
            "status": "error",
            "n_observations": 0,
            "compatibility_rms_sigma": np.nan,
            "compatibility_max_abs_sigma": np.nan,
            "equivalent_0p25_sigma": False,
            "worst_tracer": "",
            "tracerlpm_reported_chi_square": np.nan,
            "archive_recomputed_chi_square": np.nan,
            "pyages_chi_square_at_published_parameters": np.nan,
            "archive_objective_reconciled": False,
            "case_json": str(case_path),
            "error": f"{type(exc).__name__}: {exc}",
        }


def main() -> None:
    """Verify the complete legacy-compatibility evidence tree."""
    parser = argparse.ArgumentParser()
    parser.add_argument("classification", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--workers", type=int, default=6)
    args = parser.parse_args()
    if args.workers < 1:
        raise ValueError("workers must be >= 1")

    source = pd.read_csv(args.classification)
    selected = cast(
        pd.DataFrame,
        source.loc[source["causal_class"].isin(tuple(REPLAYABLE_CLASSES))],
    ).copy()
    records = cast(list[dict[str, Any]], selected.to_dict(orient="records"))
    with ProcessPoolExecutor(max_workers=args.workers) as executor:
        results = list(executor.map(_verify_one, records, chunksize=1))
    frame = pd.DataFrame(results).sort_values("candidate_key")
    args.output.mkdir(parents=True, exist_ok=True)
    output_csv = args.output / "legacy_compatibility_verification_cases.csv"
    frame.to_csv(output_csv, index=False, float_format="%.17g")

    successful = cast(pd.DataFrame, frame.loc[frame["status"] == "success"])
    summary = {
        "n_selected": int(len(frame)),
        "n_successful": int(len(successful)),
        "n_errors": int((frame["status"] == "error").sum()),
        "n_equivalent_0p25_sigma": int(successful["equivalent_0p25_sigma"].sum()),
        "n_objective_reconciled": int(successful["archive_objective_reconciled"].sum()),
        "n_objective_unreconciled": int(
            (~successful["archive_objective_reconciled"]).sum()
        ),
        "by_causal_class": {
            str(name): {
                "n": int(len(group)),
                "n_equivalent_0p25_sigma": int(group["equivalent_0p25_sigma"].sum()),
                "median_rms_sigma": float(
                    np.median(group["compatibility_rms_sigma"].to_numpy(dtype=float))
                ),
                "max_rms_sigma": float(group["compatibility_rms_sigma"].max()),
            }
            for name, group in successful.groupby("causal_class", sort=True)
        },
        "settings": {
            "sampling": "left_cell",
            "outside_oldest": "extend_oldest",
            "integration_backend": "legacy_tracerlpm_dm",
            "uz_value": "physical",
            "workers": args.workers,
        },
    }
    (args.output / "legacy_compatibility_verification_summary.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
