# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Rerun the 195 corrected TracerLPM cases with the exhaustive MCMC protocol.

The source cases stay immutable.  Each case is loaded from the root-cause
classification, receives the explicit historical compatibility settings, and
is evaluated in a separate resumable output tree.  The sampling protocol is
the same relative-L1 campaign used by :mod:`scripts.article.usgs.run`:

* six excluded 1,500-transition pilot chains;
* pooled within-chain covariance;
* six 5,000-transition production chains, thinned by five;
* the published point plus five deterministic Halton starts.

The six workers requested on the command line parallelize cases.  Numerical
libraries remain limited to one thread inside every worker.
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
import time
import traceback
from concurrent.futures import Future, ProcessPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping, cast

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import numpy as np
import pandas as pd
import psutil

from . import objective as reference
from . import run as campaign_runner
from .optimize_legacy_compatibility import _campaign_for, _selection

WORKERS = 6
MAX_CONVOLUTION_ERROR_REJECTIONS = 5_000
COMPATIBILITY: dict[str, object] = {
    "enabled": True,
    "sampling": "left_cell",
    "outside_oldest": "extend_oldest",
    "integration_backend": "legacy_tracerlpm_dm",
    "uz_value": "physical",
}

_CURRENT_KEY = ""
_CURRENT_CASE_PATH = Path()
_CURRENT_SOURCE = Path()
_CURRENT_INPUT_VARIANT = ""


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
    except Exception:  # noqa: BLE001 - provenance survives unavailable Git
        return "unavailable"


def _load_compatible_case(key: str) -> dict[str, Any]:
    """Load the worker's selected case with explicit historical semantics."""
    if key != _CURRENT_KEY:
        raise KeyError(f"worker configured for {_CURRENT_KEY!r}, not {key!r}")
    case = json.loads(_CURRENT_CASE_PATH.read_text(encoding="utf-8"))
    case["tracerlpm_compatibility"] = dict(COMPATIBILITY)
    return cast(dict[str, Any], case)


def _configure_case(row: Mapping[str, object], output: Path) -> dict[str, Any]:
    """Configure imported campaign modules for one spawned worker and case."""
    global _CURRENT_KEY, _CURRENT_CASE_PATH, _CURRENT_SOURCE
    global _CURRENT_INPUT_VARIANT

    key = str(row["candidate_key"])
    case_path = Path(str(row["case_json"])).resolve()
    original = json.loads(case_path.read_text(encoding="utf-8"))
    source = _campaign_for(case_path, original).resolve()

    _CURRENT_KEY = key
    _CURRENT_CASE_PATH = case_path
    _CURRENT_SOURCE = source
    _CURRENT_INPUT_VARIANT = str(row["input_variant"])

    campaign_runner.CAMPAIGN = output.resolve()
    campaign_runner.SOURCE = source
    campaign_runner.OVERLAY = source / "inputs" / "uz_overlay" / "cases"
    campaign_runner.WORKERS = 1
    campaign_runner.CASES = (key,)
    campaign_runner.CATEGORIES = {key: f"{row['causal_class']} / {row['lpm_name']}"}

    reference.CAMPAIGN = output.resolve()
    reference.SOURCE = source
    reference.CASES = (key,)
    reference.CASE_CATEGORIES = dict(campaign_runner.CATEGORIES)
    reference.CHAINS = campaign_runner.CHAINS
    reference.PILOT_STEPS = campaign_runner.PILOT_STEPS
    reference.PRODUCTION_STEPS = campaign_runner.PRODUCTION_STEPS
    reference.BURN_IN = campaign_runner.BURN_IN
    reference.THINNING = campaign_runner.THINNING
    reference.MAX_CONVOLUTION_ERROR_REJECTIONS = MAX_CONVOLUTION_ERROR_REJECTIONS
    reference.load_case = _load_compatible_case

    return _load_compatible_case(key)


def _run_direct_case(row: Mapping[str, object], output: Path) -> dict[str, object]:
    """Write the compatibility-mode direct result expected by the MCMC runner."""
    key = str(row["candidate_key"])
    target = output / "results" / key / "direct" / "result.json"
    if target.is_file():
        return cast(dict[str, object], json.loads(target.read_text(encoding="utf-8")))

    case, problem = reference.make_problem(
        key, output / "results" / key / "runtime" / "direct"
    )
    if problem.lpm is None:
        raise RuntimeError("calibration problem has no prepared LPM")
    published = reference.source_runner.published_free(case)
    names = list(problem.lpm.get_param_names())
    modeled = np.asarray(
        problem.predict([float(published[name]) for name in names]), dtype=float
    )
    observed, errors = problem.prepared_observation_arrays()
    observed = np.asarray(observed, dtype=float)
    errors = np.asarray(errors, dtype=float)
    archived = np.asarray(
        [float(item["published_modeled"]) for item in case["observations"]],
        dtype=float,
    )
    difference = (modeled - archived) / errors
    residual = (modeled - observed) / errors
    archived_residual = (archived - observed) / errors

    tracer_rows = []
    for item, obs, error, archived_value, modeled_value, delta in zip(
        case["observations"],
        observed,
        errors,
        archived,
        modeled,
        difference,
        strict=True,
    ):
        tracer_rows.append(
            {
                "candidate_key": key,
                "element": str(item["element"]),
                "tracer": str(item["tracer"]),
                "observed": float(obs),
                "sigma": float(error),
                "archived_modeled": float(archived_value),
                "pyages_modeled": float(modeled_value),
                "pyages_minus_archived_sigma": float(delta),
                "uz_years": float(item.get("uz_years", 0.0)),
                "uz_years_physical": float(
                    item.get("uz_years_physical", item.get("uz_years", 0.0))
                ),
                "uz_years_effective": float(
                    item.get("uz_years_effective", item.get("uz_years", 0.0))
                ),
                "uz_rounding_rule": str(item.get("uz_rounding_rule", "none")),
                "apply_uz": bool(item.get("apply_uz", False)),
                "uz_treatment": str(item.get("uz_treatment", "")),
            }
        )

    tracer_path = target.parent / "tracer_comparison.csv"
    tracer_path.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(tracer_rows).to_csv(tracer_path, index=False, float_format="%.17g")
    reported_chi_square = float(case["published_chi_square"])
    archive_chi_square = float(np.sum(np.square(archived_residual)))
    pyages_chi_square = float(np.sum(np.square(residual)))
    direct_rms = campaign_runner.rms(difference)
    reference_composite = bool(case.get("reference_composite_non_replayable", False))
    forward_equivalent = bool(direct_rms <= 0.25)
    payload: dict[str, object] = {
        "candidate_key": key,
        "status": "success",
        "input_variant": _CURRENT_INPUT_VARIANT,
        "input_case": str(_CURRENT_CASE_PATH),
        "input_case_sha256": _sha256_file(_CURRENT_CASE_PATH),
        "source_campaign": str(_CURRENT_SOURCE),
        "compatibility": dict(COMPATIBILITY),
        "published_parameters": published,
        "published_pyages_scores": reference.score_parameters(problem, published),
        "tracerlpm_reported_chi_square": reported_chi_square,
        "archive_recomputed_chi_square": archive_chi_square,
        "pyages_chi_square_at_published_parameters": pyages_chi_square,
        "archive_objective_reconciled": (
            campaign_runner.archive_objective_reconciled(
                reported_chi_square, archive_chi_square
            )
        ),
        "pyages_residual_rms_sigma": campaign_runner.rms(residual),
        "archived_residual_rms_sigma": campaign_runner.rms(archived_residual),
        "pyages_minus_archived_rms_sigma": direct_rms,
        "pyages_minus_archived_max_abs_sigma": float(np.max(np.abs(difference))),
        "reference_composite_non_replayable": reference_composite,
        "forward_equivalence_0p25_sigma": forward_equivalent,
        "forward_validation_status": (
            "reference_composite_non_replayable"
            if reference_composite
            else "equivalent_0p25_sigma"
            if forward_equivalent
            else "direct_mismatch"
        ),
        "tracer_comparison_file": tracer_path.relative_to(output).as_posix(),
        "target_sha256": problem.target_signature().sha256,
    }
    _write_json(target, payload)
    return payload


def _run_case(row: Mapping[str, object], output: Path) -> dict[str, object]:
    """Run or resume all direct, pilot, production, and analysis stages."""
    key = str(row["candidate_key"])
    result_path = output / "results" / key / "analysis" / "result.json"
    started = time.perf_counter()
    try:
        _configure_case(row, output)
        if result_path.is_file():
            result = cast(
                dict[str, object],
                json.loads(result_path.read_text(encoding="utf-8")),
            )
        else:
            _run_direct_case(row, output)
            result = campaign_runner.run_mcmc_case(key)
        completion = {
            "candidate_key": key,
            "status": "success",
            "wall_seconds_this_invocation": time.perf_counter() - started,
            "target_sha256": json.loads(
                (output / "results" / key / "direct" / "result.json").read_text(
                    encoding="utf-8"
                )
            )["target_sha256"],
            "analysis": result,
        }
        _write_json(output / "results" / key / "completion.json", completion)
        failure_path = output / "failures" / f"{key}__mcmc.json"
        if failure_path.is_file():
            failure_path.unlink()
        return completion
    except BaseException as error:
        failure = {
            "candidate_key": key,
            "status": "failed",
            "timestamp_utc": _utc_now(),
            "error_type": type(error).__name__,
            "error": repr(error),
            "traceback": traceback.format_exc(),
            "wall_seconds_this_invocation": time.perf_counter() - started,
        }
        _write_json(output / "failures" / f"{key}__mcmc.json", failure)
        return failure


def _progress(selection: pd.DataFrame, output: Path) -> dict[str, int]:
    rows = []
    progress_columns = cast(
        pd.DataFrame,
        selection.loc[
            :,
            [
                "candidate_key",
                "causal_class",
                "lpm_name",
                "objective_reconciliation_status",
            ],
        ],
    )
    for (
        candidate_key,
        causal_class,
        lpm_name,
        reconciliation_status,
    ) in progress_columns.itertuples(index=False, name=None):
        key = str(candidate_key)
        analysis = output / "results" / key / "analysis" / "result.json"
        failure = output / "failures" / f"{key}__mcmc.json"
        completion = output / "results" / key / "completion.json"
        if analysis.is_file():
            status = "success"
            payload = (
                json.loads(completion.read_text(encoding="utf-8"))
                if completion.is_file()
                else {}
            )
        elif failure.is_file():
            status = "failed"
            payload = json.loads(failure.read_text(encoding="utf-8"))
        else:
            status = "pending"
            payload = {}
        rows.append(
            {
                "candidate_key": key,
                "status": status,
                "causal_class": str(causal_class),
                "lpm_name": str(lpm_name),
                "objective_reconciliation_status": str(reconciliation_status),
                "wall_seconds_this_invocation": payload.get(
                    "wall_seconds_this_invocation"
                ),
            }
        )
    frame = pd.DataFrame(rows)
    frame.to_csv(output / "progress.csv", index=False, float_format="%.17g")
    counts = {
        str(key): int(value)
        for key, value in frame["status"].value_counts().to_dict().items()
    }
    _write_json(
        output / "progress.json",
        {"timestamp_utc": _utc_now(), "counts": counts},
    )
    return counts


def _manifest(
    classification: Path,
    output: Path,
    selection: pd.DataFrame,
    workers: int,
    status: str,
    started: float,
) -> dict[str, object]:
    selection_payload = "\n".join(selection["candidate_key"].astype(str)).encode(
        "utf-8"
    )
    return {
        "schema_version": 1,
        "status": status,
        "scope": "195 corrected TracerLPM historical-compatibility cases",
        "selection_count": len(selection),
        "selection_by_causal_class": {
            str(key): int(value)
            for key, value in selection["causal_class"].value_counts().items()
        },
        "compatibility": dict(COMPATIBILITY),
        "mcmc_protocol": {
            "objective": reference.ObjectiveSpec.relative_l1().to_dict(),
            "likelihood": reference.RelativeL1PercentLikelihood().to_dict(),
            "chains": campaign_runner.CHAINS,
            "pilot_steps": campaign_runner.PILOT_STEPS,
            "production_steps": campaign_runner.PRODUCTION_STEPS,
            "burn_in": campaign_runner.BURN_IN,
            "thinning": campaign_runner.THINNING,
            "pilot_draws_excluded": True,
            "proposal_multiplier": (
                f"{campaign_runner.PROPOSAL_REDUCTION} * 2.38/sqrt(d)"
            ),
            "start_policy": (
                "published point plus five deterministic Halton interior points"
            ),
            "uses_previous_deterministic_optimization": False,
            "max_convolution_error_rejections_per_chain": (
                MAX_CONVOLUTION_ERROR_REJECTIONS
            ),
            "workers": workers,
        },
        "classification": str(classification.resolve()),
        "classification_sha256": _sha256_file(classification),
        "selection": str((output / "selection_195.csv").resolve()),
        "selection_sha256": hashlib.sha256(selection_payload).hexdigest().upper(),
        "script": str(Path(__file__).resolve()),
        "script_sha256": _sha256_file(Path(__file__).resolve()),
        "campaign_runner_sha256": _sha256_file(Path(campaign_runner.__file__)),
        "objective_runner_sha256": _sha256_file(Path(reference.__file__)),
        "repository_commit": _git_value("rev-parse", "HEAD"),
        "repository_status": _git_value("status", "--short"),
        "python": sys.version,
        "platform": platform.platform(),
        "started_utc": datetime.fromtimestamp(started, timezone.utc).isoformat(),
        "updated_utc": _utc_now(),
        "elapsed_seconds": time.time() - started,
    }


def _acquire_lock(output: Path) -> None:
    path = output / "supervisor.lock.json"
    if path.is_file():
        payload = json.loads(path.read_text(encoding="utf-8"))
        pid = int(payload.get("pid", -1))
        if pid > 0 and psutil.pid_exists(pid) and pid != os.getpid():
            raise RuntimeError(f"campaign supervisor already running with PID {pid}")
    _write_json(path, {"pid": os.getpid(), "started_utc": _utc_now()})


def _smoke(selection: pd.DataFrame) -> None:
    import tempfile

    row = cast(dict[str, object], selection.iloc[0].to_dict())
    with tempfile.TemporaryDirectory(prefix="pyages_legacy_mcmc_smoke_") as root:
        output = Path(root)
        case = _configure_case(row, output)
        direct = _run_direct_case(row, output)
        if case.get("tracerlpm_compatibility") != COMPATIBILITY:
            raise AssertionError("historical compatibility settings were not applied")
        if not bool(direct["forward_equivalence_0p25_sigma"]):
            raise AssertionError("smoke case is not forward-equivalent")
        print(
            "smoke test OK: "
            f"{row['candidate_key']}, "
            f"RMS={float(cast(Any, direct['pyages_minus_archived_rms_sigma'])):.6g} sigma, "
            f"target={direct['target_sha256']}",
            flush=True,
        )


def main() -> None:
    """Run the resumable legacy-compatibility MCMC campaign."""
    parser = argparse.ArgumentParser()
    parser.add_argument("classification", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--workers", type=int, default=WORKERS)
    parser.add_argument("--case", action="append", default=[])
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    if args.workers < 1:
        raise ValueError("workers must be >= 1")

    selection = _selection(args.classification)
    if args.case:
        requested = set(args.case)
        selected = cast(
            pd.DataFrame,
            selection.loc[selection["candidate_key"].isin(tuple(requested))],
        ).copy()
        missing = requested - set(selected["candidate_key"])
        if missing:
            raise KeyError(f"cases not in the 195-case selection: {sorted(missing)}")
        selection = cast(pd.DataFrame, selected.reset_index(drop=True))
    if args.smoke:
        _smoke(selection)
        return

    started = time.time()
    args.output.mkdir(parents=True, exist_ok=True)
    _acquire_lock(args.output)
    selection.to_csv(
        args.output / "selection_195.csv", index=False, float_format="%.17g"
    )
    _write_json(
        args.output / "run_manifest.started.json",
        _manifest(
            args.classification,
            args.output,
            selection,
            args.workers,
            "running",
            started,
        ),
    )
    _progress(selection, args.output)

    records = cast(list[dict[str, object]], selection.to_dict(orient="records"))
    pending = [
        row
        for row in records
        if not (
            args.output
            / "results"
            / str(row["candidate_key"])
            / "analysis"
            / "result.json"
        ).is_file()
    ]
    print(
        f"{_utc_now()} mcmc: {len(pending)} pending cases, {args.workers} processes",
        flush=True,
    )
    failures = 0
    with ProcessPoolExecutor(max_workers=args.workers) as executor:
        futures: dict[Future[dict[str, object]], str] = {
            executor.submit(_run_case, row, args.output): str(row["candidate_key"])
            for row in pending
        }
        for completed, future in enumerate(as_completed(futures), start=1):
            key = futures[future]
            try:
                result = future.result()
            except BaseException as error:
                failures += 1
                print(
                    f"[{completed:03d}/{len(pending):03d}] {key} "
                    f"worker failure: {error!r}",
                    flush=True,
                )
            else:
                if result.get("status") != "success":
                    failures += 1
                analysis = cast(Mapping[str, object], result.get("analysis", {}))
                print(
                    f"[{completed:03d}/{len(pending):03d}] {key} "
                    f"{result.get('status')} "
                    f"{analysis.get('mcmc_qualification_status', '')} "
                    f"{float(cast(Any, result.get('wall_seconds_this_invocation', 0.0))):.2f}s",
                    flush=True,
                )
            _progress(selection, args.output)

    counts = _progress(selection, args.output)
    status = (
        "complete"
        if counts.get("success", 0) == len(selection) and failures == 0
        else "partial"
    )
    manifest = _manifest(
        args.classification,
        args.output,
        selection,
        args.workers,
        status,
        started,
    )
    manifest["counts"] = counts
    manifest["failures_this_invocation"] = failures
    _write_json(args.output / "run_manifest.json", manifest)
    _write_json(
        args.output / "supervisor.lock.json",
        {"pid": os.getpid(), "finished_utc": _utc_now(), "status": status},
    )
    print(json.dumps(manifest, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
