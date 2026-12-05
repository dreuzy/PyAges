# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Optimize the 195 replayable TracerLPM compatibility cases.

The campaign evaluates two deterministic objectives from several starts while
keeping the explicit historical forward conventions enabled.  Results are
checkpointed per case, so an interrupted campaign can be resumed safely.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import platform
import subprocess
import sys
import tempfile
import time
import traceback
from concurrent.futures import ProcessPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping, cast

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import numpy as np
import pandas as pd

from pyages.calibration.inversion import invert_lpm
from pyages.calibration.objective import ObjectiveSpec, comparison_metrics
from scripts.article.usgs.runtime import build_problem

REPLAYABLE_CLASSES = {
    "B_history_cells_and_oldest_boundary",
    "C_uz_physical_value_and_history_cells",
    "D_dm_vba_internal_grid",
}
RELATIVE_FLOOR = 1.0e-12
WORKERS = 6


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _json_value(value: object) -> object:
    if isinstance(value, np.generic):
        return _json_value(value.item())
    if isinstance(value, np.ndarray):
        return [_json_value(item) for item in value.tolist()]
    if isinstance(value, Mapping):
        return {str(key): _json_value(item) for key, item in value.items()}
    if isinstance(value, (tuple, list)):
        return [_json_value(item) for item in value]
    if isinstance(value, float) and not math.isfinite(value):
        return None
    return value


def _write_json(path: Path, payload: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(
        json.dumps(
            _json_value(payload),
            indent=2,
            ensure_ascii=False,
            allow_nan=False,
        )
        + "\n",
        encoding="utf-8",
    )
    temporary.replace(path)


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest().upper()


def _git_value(*args: str) -> str:
    try:
        return subprocess.run(
            ["git", *args],
            cwd=Path(__file__).resolve().parents[3],
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()
    except Exception:  # noqa: BLE001 - provenance must survive unavailable Git
        return "unavailable"


def _campaign_for(case_path: Path, case: Mapping[str, Any]) -> Path:
    preprocessing = case.get("task_preprocessing", {})
    source = preprocessing.get("source_campaign")
    if source:
        return Path(str(source))
    for parent in case_path.parents:
        if parent.name == "inputs":
            return parent.parent
    raise ValueError(f"cannot locate campaign for {case_path}")


def _selection(classification: Path) -> pd.DataFrame:
    source = pd.read_csv(classification, keep_default_na=False)
    selected = cast(
        pd.DataFrame,
        source.loc[source["causal_class"].isin(tuple(REPLAYABLE_CLASSES))],
    ).copy()
    candidate_keys = cast(pd.Series, selected["candidate_key"])
    if len(selected) != 195 or candidate_keys.nunique() != 195:
        raise RuntimeError(
            f"expected 195 unique replayable cases, found {len(selected)}"
        )
    columns = [
        "candidate_key",
        "causal_class",
        "causal_label",
        "lpm_name",
        "input_variant",
        "fit_type",
        "n_observations",
        "objective_reconciliation_status",
        "case_json",
    ]
    return (
        cast(pd.DataFrame, selected.loc[:, columns])
        .sort_values("candidate_key")
        .reset_index(drop=True)
    )


def _starts(problem, published: Mapping[str, float]) -> list[dict[str, float]]:
    if problem.lpm is None:
        raise RuntimeError("prepared problem has no LPM")
    names = list(problem.lpm.get_param_names())
    ranges = problem.lpm.get_calibration_ranges()
    candidates: list[dict[str, float]] = [dict(published)]
    for factor in (0.9, 1.1):
        candidates.append(
            {
                name: min(
                    max(float(published[name]) * factor, ranges[name][0]),
                    ranges[name][1],
                )
                for name in names
            }
        )
    for fractions in (
        tuple(0.5 for _ in names),
        tuple(0.2 if index % 2 == 0 else 0.8 for index in range(len(names))),
        tuple(0.8 if index % 2 == 0 else 0.2 for index in range(len(names))),
    ):
        candidates.append(
            {
                name: ranges[name][0]
                + fractions[index] * (ranges[name][1] - ranges[name][0])
                for index, name in enumerate(names)
            }
        )
    unique: list[dict[str, float]] = []
    seen: set[tuple[float, ...]] = set()
    for candidate in candidates:
        signature = tuple(round(float(candidate[name]), 14) for name in names)
        if signature not in seen:
            seen.add(signature)
            unique.append(candidate)
    return unique


def _score(problem, parameters: Mapping[str, float]) -> dict[str, float]:
    if problem.lpm is None:
        raise RuntimeError("prepared problem has no LPM")
    names = list(problem.lpm.get_param_names())
    observed, errors = problem.prepared_observation_arrays()
    modeled = np.asarray(
        problem.predict([float(parameters[name]) for name in names]),
        dtype=float,
    )
    metrics = comparison_metrics(
        observed,
        modeled,
        errors,
        relative_floor=RELATIVE_FLOOR,
    )
    return {
        **{str(key): float(value) for key, value in metrics.items()},
        "relative_l1_percent": 100.0 * float(metrics["relative_l1"]),
    }


def _parameter_distance(
    first: Mapping[str, float],
    second: Mapping[str, float],
    ranges: Mapping[str, list[float]],
) -> float:
    differences = []
    for name, bounds in ranges.items():
        width = float(bounds[1]) - float(bounds[0])
        if width > 0.0:
            differences.append((float(first[name]) - float(second[name])) / width)
    return float(np.sqrt(np.mean(np.square(differences)))) if differences else 0.0


def _boundary_fraction(
    parameters: Mapping[str, float],
    ranges: Mapping[str, list[float]],
) -> float:
    fractions = []
    for name, bounds in ranges.items():
        low, high = map(float, bounds)
        width = high - low
        if width > 0.0:
            fractions.append(
                min(float(parameters[name]) - low, high - float(parameters[name]))
                / width
            )
    return float(min(fractions)) if fractions else math.nan


def _optimizer_payload(result) -> dict[str, object]:
    return {
        "optimizer": str(result.optimizer),
        "success": bool(result.success),
        "status": int(result.status),
        "message": str(result.message),
        "objective_value": float(result.objective_value),
        "parameters": {
            str(name): float(value) for name, value in result.parameters.items()
        },
        "iterations": int(result.iterations),
        "evaluations": int(result.evaluations),
        "runtime_seconds": float(result.runtime_seconds),
        "best_attempt_index": int(result.best_attempt_index),
        "attempts": [
            {
                "start": {
                    str(name): float(value)
                    for name, value in attempt.initial_parameters.items()
                },
                "parameters": (
                    None
                    if attempt.parameters is None
                    else {
                        str(name): float(value)
                        for name, value in attempt.parameters.items()
                    }
                ),
                "objective_value": (
                    float(attempt.objective_value)
                    if math.isfinite(float(attempt.objective_value))
                    else None
                ),
                "success": bool(attempt.success),
                "status": int(attempt.status),
                "message": str(attempt.message),
                "iterations": int(attempt.iterations),
                "evaluations": int(attempt.evaluations),
            }
            for attempt in result.attempts
        ],
    }


def _optimize(
    problem,
    published: Mapping[str, float],
    objective_name: str,
) -> dict[str, object]:
    if objective_name == "relative_l1":
        objective = ObjectiveSpec.relative_l1(relative_floor=RELATIVE_FLOOR)
    elif objective_name == "chi_square":
        objective = ObjectiveSpec.pyages_default()
    else:  # pragma: no cover - internal boundary
        raise ValueError(objective_name)

    started = time.perf_counter()
    starts = _starts(problem, published)
    lbfgs = invert_lpm(
        problem,
        objective=objective,
        optimizer="l-bfgs-b",
        starts=starts,
        options={"maxiter": 800, "ftol": 1.0e-12, "gtol": 1.0e-8, "maxls": 40},
        penalize_convolution_errors=True,
    )
    if problem.lpm is None:  # pragma: no cover - checked above
        raise RuntimeError("prepared problem has no LPM")
    ranges = problem.lpm.get_calibration_ranges()
    powell_starts = [dict(published), dict(lbfgs.parameters)]
    powell_starts.append(
        {
            name: 0.5 * (float(bounds[0]) + float(bounds[1]))
            for name, bounds in ranges.items()
        }
    )
    powell = None
    powell_failure = None
    try:
        powell = invert_lpm(
            problem,
            objective=objective,
            optimizer="powell",
            starts=powell_starts,
            options={"maxiter": 800, "xtol": 1.0e-7, "ftol": 1.0e-9},
            penalize_convolution_errors=True,
        )
    except Exception as error:  # noqa: BLE001 - retain batch diagnostic
        powell_failure = {
            "optimizer": "powell",
            "success": False,
            "status": -1,
            "message": f"{type(error).__name__}: {error}",
            "objective_value": None,
            "parameters": None,
            "iterations": 0,
            "evaluations": 0,
            "runtime_seconds": None,
            "best_attempt_index": -1,
            "attempts": [],
        }

    candidates = [lbfgs] + ([] if powell is None else [powell])
    selected = min(candidates, key=lambda item: float(item.objective_value))
    selected_parameters = {
        str(name): float(value) for name, value in selected.parameters.items()
    }
    published_scores = _score(problem, published)
    selected_scores = _score(problem, selected_parameters)
    score_key = "relative_l1" if objective_name == "relative_l1" else "chi_square"
    published_objective = float(published_scores[score_key])
    selected_objective = float(selected_scores[score_key])
    guard = selected_objective > published_objective * (1.0 + 1.0e-12)
    selected_optimizer = str(selected.optimizer)
    status = "success" if selected.success else "best_finite_nonconverged"
    if guard:
        selected_parameters = dict(published)
        selected_scores = dict(published_scores)
        selected_objective = published_objective
        selected_optimizer = "published-point-guard"
        status = "optimizers_failed_to_improve_published_point"

    return {
        "status": status,
        "objective_name": objective_name,
        "objective": objective.to_dict(),
        "selected_optimizer": selected_optimizer,
        "selected_objective": selected_objective,
        "selected_parameters": selected_parameters,
        "published_objective": published_objective,
        "published_scores": published_scores,
        "selected_scores": selected_scores,
        "published_guard_applied": guard,
        "optimizers": [
            _optimizer_payload(lbfgs),
            _optimizer_payload(powell) if powell is not None else powell_failure,
        ],
        "starts_count_l_bfgs_b": len(starts),
        "starts_count_powell": len(powell_starts),
        "wall_seconds": time.perf_counter() - started,
    }


def _run_case(row: Mapping[str, object], output: Path) -> dict[str, object]:
    key = str(row["candidate_key"])
    case_root = output / "results" / key
    result_path = case_root / "result.json"
    if result_path.is_file():
        return json.loads(result_path.read_text(encoding="utf-8"))
    started = time.perf_counter()
    try:
        case_path = Path(str(row["case_json"]))
        case = json.loads(case_path.read_text(encoding="utf-8"))
        case["tracerlpm_compatibility"] = {
            "enabled": True,
            "sampling": "left_cell",
            "outside_oldest": "extend_oldest",
            "integration_backend": "legacy_tracerlpm_dm",
            "uz_value": "physical",
        }
        campaign = _campaign_for(case_path, case)
        with tempfile.TemporaryDirectory(prefix="pyages_legacy_opt_") as temporary:
            problem = build_problem(campaign, case, Path(temporary))
            if problem.lpm is None:
                raise RuntimeError("prepared problem has no LPM")
            names = list(problem.lpm.get_param_names())
            published = {
                name: float(case["model"]["parameters"][name]) for name in names
            }
            ranges = {
                str(name): [float(bounds[0]), float(bounds[1])]
                for name, bounds in problem.lpm.get_calibration_ranges().items()
            }
            l1 = _optimize(problem, published, "relative_l1")
            chi = _optimize(problem, published, "chi_square")
            l1_parameters = {
                str(name): float(value)
                for name, value in cast(
                    Mapping[str, Any], l1["selected_parameters"]
                ).items()
            }
            chi_parameters = {
                str(name): float(value)
                for name, value in cast(
                    Mapping[str, Any], chi["selected_parameters"]
                ).items()
            }
            published_scores = _score(problem, published)
            l1_scores = _score(problem, l1_parameters)
            chi_scores = _score(problem, chi_parameters)
            observed, errors = problem.prepared_observation_arrays()
            observed = np.asarray(observed, dtype=float)
            errors = np.asarray(errors, dtype=float)
            archived = np.asarray(
                [float(item["published_modeled"]) for item in case["observations"]],
                dtype=float,
            )

            def modeled(parameters: Mapping[str, float]) -> np.ndarray:
                return np.asarray(
                    problem.predict([float(parameters[name]) for name in names]),
                    dtype=float,
                )

            modeled_published = modeled(published)
            modeled_l1 = modeled(l1_parameters)
            modeled_chi = modeled(chi_parameters)
            direct_difference = (modeled_published - archived) / errors
            tracer_rows = []
            for item, obs, sigma, arc, pub, at_l1, at_chi in zip(
                case["observations"],
                observed,
                errors,
                archived,
                modeled_published,
                modeled_l1,
                modeled_chi,
                strict=True,
            ):
                tracer_rows.append(
                    {
                        "candidate_key": key,
                        "causal_class": str(row["causal_class"]),
                        "lpm_name": str(row["lpm_name"]),
                        "tracer": str(item["tracer"]),
                        "observed": float(obs),
                        "sigma": float(sigma),
                        "archived_modeled": float(arc),
                        "published_modeled": float(pub),
                        "l1_optimum_modeled": float(at_l1),
                        "chi_optimum_modeled": float(at_chi),
                        "published_residual_sigma": float((pub - obs) / sigma),
                        "l1_residual_sigma": float((at_l1 - obs) / sigma),
                        "chi_residual_sigma": float((at_chi - obs) / sigma),
                        "published_minus_archive_sigma": float((pub - arc) / sigma),
                    }
                )

            case_root.mkdir(parents=True, exist_ok=True)
            pd.DataFrame(tracer_rows).to_csv(
                case_root / "tracer_fit.csv",
                index=False,
                float_format="%.17g",
            )
            direct_rms = float(np.sqrt(np.mean(np.square(direct_difference))))
            payload = {
                "candidate_key": key,
                "status": "success",
                "causal_class": str(row["causal_class"]),
                "causal_label": str(row["causal_label"]),
                "lpm_name": str(row["lpm_name"]),
                "fit_type": str(row["fit_type"]),
                "input_variant": str(row["input_variant"]),
                "objective_reconciliation_status": str(
                    row["objective_reconciliation_status"]
                ),
                "case_path": str(case_path),
                "case_sha256": _sha256_file(case_path),
                "target_sha256": problem.target_signature().sha256,
                "n_observations": len(case["observations"]),
                "n_free_parameters": len(names),
                "tracers": [str(item["tracer"]) for item in case["observations"]],
                "free_parameters": names,
                "parameter_ranges": ranges,
                "published_parameters": published,
                "direct_rms_sigma_recomputed": direct_rms,
                "direct_equivalent_0p25_sigma_recomputed": bool(direct_rms <= 0.25),
                "compatibility": case["tracerlpm_compatibility"],
                "objectives": {"relative_l1": l1, "chi_square": chi},
                "scores": {
                    "published": published_scores,
                    "relative_l1_optimum": l1_scores,
                    "chi_square_optimum": chi_scores,
                },
                "parameter_distances": {
                    "l1_to_published": _parameter_distance(
                        l1_parameters, published, ranges
                    ),
                    "chi_to_published": _parameter_distance(
                        chi_parameters, published, ranges
                    ),
                    "l1_to_chi": _parameter_distance(
                        l1_parameters, chi_parameters, ranges
                    ),
                },
                "boundary_fractions": {
                    "published": _boundary_fraction(published, ranges),
                    "relative_l1_optimum": _boundary_fraction(l1_parameters, ranges),
                    "chi_square_optimum": _boundary_fraction(chi_parameters, ranges),
                },
                "tracer_fit_file": "tracer_fit.csv",
                "wall_seconds_this_campaign": time.perf_counter() - started,
            }
        _write_json(result_path, payload)
        return payload
    except Exception as error:  # noqa: BLE001 - batch must retain each failure
        failure = {
            "candidate_key": key,
            "status": "failed",
            "error_type": type(error).__name__,
            "error": str(error),
            "traceback": traceback.format_exc(),
            "wall_seconds_this_campaign": time.perf_counter() - started,
        }
        _write_json(case_root / "failure.json", failure)
        return failure


def _progress(selection: pd.DataFrame, output: Path) -> dict[str, int]:
    rows = []
    progress_columns = cast(
        pd.DataFrame, selection.loc[:, ["candidate_key", "causal_class"]]
    )
    for candidate_key, causal_class in progress_columns.itertuples(
        index=False, name=None
    ):
        root = output / "results" / str(candidate_key)
        result_path = root / "result.json"
        failure_path = root / "failure.json"
        if result_path.is_file():
            payload = json.loads(result_path.read_text(encoding="utf-8"))
            status = "success"
        elif failure_path.is_file():
            payload = json.loads(failure_path.read_text(encoding="utf-8"))
            status = "failed"
        else:
            payload = {}
            status = "pending"
        rows.append(
            {
                "candidate_key": str(candidate_key),
                "status": status,
                "causal_class": str(causal_class),
                "wall_seconds_this_campaign": payload.get("wall_seconds_this_campaign"),
            }
        )
    pd.DataFrame(rows).to_csv(output / "progress.csv", index=False)
    counts = pd.Series([row["status"] for row in rows]).value_counts().to_dict()
    normalized = {str(key): int(value) for key, value in counts.items()}
    _write_json(
        output / "progress.json",
        {"timestamp_utc": _utc_now(), "counts": normalized},
    )
    return normalized


def _manifest(
    classification: Path,
    output: Path,
    selection: pd.DataFrame,
    workers: int,
    started: float,
    status: str,
) -> dict[str, object]:
    return {
        "schema_version": 1,
        "status": status,
        "scope": "195 replayable TracerLPM historical-compatibility cases",
        "selection_count": len(selection),
        "selection_by_causal_class": {
            str(key): int(value)
            for key, value in selection["causal_class"].value_counts().items()
        },
        "compatibility": {
            "sampling": "left_cell",
            "outside_oldest": "extend_oldest",
            "integration_backend": "legacy_tracerlpm_dm",
            "uz_value": "physical",
        },
        "objectives": {
            "relative_l1": "sum(abs((modeled-observed)/observed))",
            "chi_square": "sum(((modeled-observed)/sigma)^2)",
        },
        "optimizer_protocol": {
            "l_bfgs_b": "published, +/-10%, midpoint, two dispersed starts",
            "powell": "published, best L-BFGS-B, midpoint",
            "workers": workers,
        },
        "mcmc": "not launched",
        "classification": str(classification),
        "classification_sha256": _sha256_file(classification),
        "selection": str(output / "selection_195.csv"),
        "script": str(Path(__file__).resolve()),
        "script_sha256": _sha256_file(Path(__file__).resolve()),
        "repository_commit": _git_value("rev-parse", "HEAD"),
        "repository_status": _git_value("status", "--short"),
        "python": sys.version,
        "platform": platform.platform(),
        "started_utc": datetime.fromtimestamp(started, timezone.utc).isoformat(),
        "updated_utc": _utc_now(),
        "elapsed_seconds": time.time() - started,
    }


def main() -> None:
    """Run the deterministic legacy-compatibility optimization campaign."""
    parser = argparse.ArgumentParser()
    parser.add_argument("classification", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--workers", type=int, default=WORKERS)
    parser.add_argument("--case", action="append", default=[])
    parser.add_argument("--prepare-only", action="store_true")
    args = parser.parse_args()
    if args.workers < 1:
        raise ValueError("workers must be >= 1")

    started = time.time()
    args.output.mkdir(parents=True, exist_ok=True)
    selection = _selection(args.classification)
    selection.to_csv(
        args.output / "selection_195.csv",
        index=False,
        float_format="%.17g",
    )
    _write_json(
        args.output / "run_manifest.started.json",
        _manifest(
            args.classification,
            args.output,
            selection,
            args.workers,
            started,
            "running",
        ),
    )
    _progress(selection, args.output)
    if args.prepare_only:
        return

    selected = selection
    if args.case:
        requested = set(args.case)
        selected = cast(
            pd.DataFrame,
            selection.loc[selection["candidate_key"].isin(tuple(requested))],
        )
        missing = requested - set(selected["candidate_key"])
        if missing:
            raise KeyError(f"cases not in the 195-case selection: {sorted(missing)}")

    records = cast(list[dict[str, Any]], selected.to_dict(orient="records"))
    failures = 0
    with ProcessPoolExecutor(max_workers=args.workers) as executor:
        future_to_key = {
            executor.submit(_run_case, record, args.output): str(
                record["candidate_key"]
            )
            for record in records
        }
        for completed, future in enumerate(as_completed(future_to_key), start=1):
            key = future_to_key[future]
            try:
                result = future.result()
            except Exception as error:  # noqa: BLE001 - parent batch boundary
                result = {"status": "failed", "error": repr(error)}
            if result.get("status") != "success":
                failures += 1
            print(
                f"[{completed:03d}/{len(records):03d}] {key} "
                f"{result.get('status')} "
                f"{float(cast(Any, result.get('wall_seconds_this_campaign', 0.0))):.2f}s",
                flush=True,
            )
            if completed % 5 == 0 or completed == len(records):
                _progress(selection, args.output)

    counts = _progress(selection, args.output)
    status = "complete" if counts.get("success", 0) == 195 else "partial"
    manifest = _manifest(
        args.classification,
        args.output,
        selection,
        args.workers,
        started,
        status,
    )
    manifest["counts"] = counts
    manifest["selected_this_invocation"] = len(records)
    manifest["failures_this_invocation"] = failures
    _write_json(args.output / "run_manifest.json", manifest)
    print(json.dumps(manifest, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
