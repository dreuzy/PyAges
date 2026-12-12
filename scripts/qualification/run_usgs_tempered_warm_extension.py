# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Warm-restart one completed USGS adaptive-tempering case.

The saved trace contract contains every terminal temperature state and the
terminal beta ladder, but not pyPESTO's adaptive-proposal history or NumPy RNG
state. This runner therefore performs an auditable warm restart, not a bitwise
continuation. Independent 20k-step stages are appended chain by chain after a
stage-local burn-in, and qualification is evaluated on the complete retained
history after every stage.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
import traceback
from concurrent.futures import ProcessPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path
from typing import TYPE_CHECKING, Any, Mapping, Sequence, cast

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

if TYPE_CHECKING:
    from scripts.qualification.benchmark_usgs_pypesto_tempering import EnsembleTask

ENSEMBLES = 6
TEMPERATURES = 8
MAX_TEMPERATURE = 1_000.0
STAGE_SAMPLES = 20_000
MAX_STAGES = 3
BURN_IN = 0.2


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _atomic_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(f"{path.name}.{os.getpid()}.tmp")
    temporary.write_text(text, encoding="utf-8")
    temporary.replace(path)


def _atomic_json(path: Path, payload: Mapping[str, Any]) -> None:
    _atomic_text(
        path,
        json.dumps(payload, indent=2, sort_keys=True, allow_nan=False) + "\n",
    )


def _atomic_frame(frame: pd.DataFrame, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(f"{path.name}.{os.getpid()}.tmp")
    frame.to_csv(temporary, index=False, float_format="%.17g")
    temporary.replace(path)


def _atomic_gzip(frame: pd.DataFrame, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(f"{path.name}.{os.getpid()}.tmp")
    frame.to_csv(
        temporary,
        index=False,
        float_format="%.17g",
        compression={"method": "gzip", "mtime": 0},
    )
    temporary.replace(path)


def _trace_path(root: Path, key: str, ensemble: int) -> Path:
    return root / "runs" / key / f"ensemble_{ensemble:03d}" / "tempered_trace.npz"


def _cold_path(root: Path, key: str, ensemble: int) -> Path:
    return root / "runs" / key / f"ensemble_{ensemble:03d}" / "cold_chain.csv.gz"


def _load_benchmark() -> Any:
    """Import the optional pyPESTO benchmark only when tempering starts."""
    from scripts.qualification import benchmark_usgs_pypesto_tempering

    return benchmark_usgs_pypesto_tempering


def _ensemble_worker(task: EnsembleTask) -> dict[str, Any]:
    return cast(dict[str, Any], _load_benchmark()._run_ensemble(task))


def _combined_frames(
    base: Path,
    stages: Sequence[Path],
    key: str,
) -> list[pd.DataFrame]:
    frames: list[pd.DataFrame] = []
    for ensemble in range(1, ENSEMBLES + 1):
        paths = [_cold_path(base, key, ensemble)] + [
            _cold_path(stage, key, ensemble) for stage in stages
        ]
        parts = [pd.read_csv(path) for path in paths]
        combined = pd.concat(parts, ignore_index=True)
        combined["chain_id"] = ensemble
        combined["retained_draw"] = np.arange(1, len(combined) + 1)
        frames.append(combined)
    return frames


def _diagnostic_summary(
    diagnostics: Sequence[Mapping[str, Any]],
) -> dict[str, float | bool]:
    included = [row for row in diagnostics if bool(row["included_in_qualification"])]
    if not included:
        raise ValueError(
            "no varying parameter or moment was available for qualification"
        )
    return {
        "qualified_usgs": all(bool(row["passes_usgs"]) for row in included),
        "qualified_strict": all(bool(row["passes_strict"]) for row in included),
        "max_rhat": max(float(row["rhat"]) for row in included),
        "min_bulk_ess": min(float(row["bulk_ess"]) for row in included),
        "min_tail_ess": min(float(row["tail_ess"]) for row in included),
    }


def _progress_markdown(
    *,
    key: str,
    stage: int,
    maximum_stages: int,
    samples_per_stage: int,
    summary: Mapping[str, Any],
    status: str,
) -> str:
    return "\n".join(
        [
            "# Progression — reprise chaude tempered",
            "",
            f"Mise à jour UTC : `{_utc_now()}`  ",
            f"Cas : `{key}`  ",
            f"État : **{status}**  ",
            f"Étape : **{stage}/{maximum_stages}** de {samples_per_stage:,} pas  ",
            f"Tirages retenus cumulés par chaîne : **{summary['retained_draws_per_chain']:,}**  ",
            f"R-hat maximal : **{summary['max_rhat']:.6f}**  ",
            f"ESS bulk minimale : **{summary['min_bulk_ess']:.3f}**  ",
            f"ESS tail minimale : **{summary['min_tail_ess']:.3f}**  ",
            f"Qualification USGS : **{'oui' if summary['qualified_usgs'] else 'non'}**",
            "",
        ]
    )


def _validate_inputs(
    *,
    reference: Path,
    resume_from: Path,
    key: str,
    temperatures: int,
) -> list[str]:
    benchmark = _load_benchmark()
    pilot = benchmark._pilot_payload(reference, key)
    names = [str(name) for name in cast(Sequence[object], pilot["free_parameters"])]
    if len(cast(Sequence[object], pilot["final_states"])) < ENSEMBLES:
        raise ValueError("pilot reference has fewer than six ensemble states")
    for ensemble in range(1, ENSEMBLES + 1):
        trace = _trace_path(resume_from, key, ensemble)
        cold = _cold_path(resume_from, key, ensemble)
        if not cold.is_file():
            raise FileNotFoundError(cold)
        benchmark._restart_state(
            trace,
            temperatures=temperatures,
            parameters=len(names),
        )
    return names


def run(args: argparse.Namespace) -> int:
    benchmark = _load_benchmark()
    source = args.source.resolve()
    reference = args.reference.resolve()
    resume_from = args.resume_from.resolve()
    output = args.output.resolve()
    names = _validate_inputs(
        reference=reference,
        resume_from=resume_from,
        key=args.key,
        temperatures=args.temperatures,
    )
    output.mkdir(parents=True, exist_ok=True)
    complete_marker = output / "COMPLETE.marker"
    if complete_marker.is_file():
        return 0
    _atomic_text(output / "RUNNING.marker", f"started_utc={_utc_now()}\n")
    _atomic_json(
        output / "protocol.json",
        {
            "format_version": 1,
            "purpose": "warm continuation of one completed USGS tempered case",
            "candidate_key": args.key,
            "source": str(source),
            "reference": str(reference),
            "resume_from": str(resume_from),
            "ensembles": ENSEMBLES,
            "temperatures": args.temperatures,
            "max_temperature": args.max_temperature,
            "stage_samples": args.stage_samples,
            "maximum_stages": args.max_stages,
            "stage_burn_in": args.burn_in,
            "restart_contract": (
                "terminal state at every temperature plus terminal beta ladder; "
                "proposal adaptation and RNG restart explicitly"
            ),
            "qualification_history": (
                "base retained cold chain concatenated with each stage after its "
                "stage-local burn-in"
            ),
            "started_utc": _utc_now(),
        },
    )

    completed_stages: list[Path] = []
    final_summary: dict[str, Any] | None = None
    started = time.monotonic()
    base_retained_draws = len(pd.read_csv(_cold_path(resume_from, args.key, 1)))
    for stage_index in range(1, args.max_stages + 1):
        stage_root = (
            output
            / "attempts"
            / args.key
            / f"stage_{stage_index:02d}_{args.stage_samples}"
        )
        restart_root = resume_from if stage_index == 1 else completed_stages[-1]
        tasks = [
            benchmark.EnsembleTask(
                source=source,
                reference=reference,
                output=stage_root,
                key=args.key,
                ensemble_id=ensemble,
                temperatures=args.temperatures,
                samples=args.stage_samples,
                burn_in=args.burn_in,
                max_temperature=args.max_temperature,
                restart_trace=_trace_path(restart_root, args.key, ensemble),
                seed_offset=stage_index * 10_000,
            )
            for ensemble in range(1, ENSEMBLES + 1)
        ]
        summaries: list[dict[str, Any]] = []
        with ProcessPoolExecutor(max_workers=min(args.workers, ENSEMBLES)) as executor:
            futures = {executor.submit(_ensemble_worker, task): task for task in tasks}
            for future in as_completed(futures):
                summaries.append(future.result())
        summaries.sort(key=lambda row: int(row["ensemble_id"]))
        completed_stages.append(stage_root)

        combined = _combined_frames(resume_from, completed_stages, args.key)
        diagnostics = benchmark._diagnostics(combined, names)
        for row in diagnostics:
            row["candidate_key"] = args.key
        gates = _diagnostic_summary(diagnostics)
        retained = len(combined[0])
        final_summary = {
            "candidate_key": args.key,
            "stage": stage_index,
            "stage_samples": args.stage_samples,
            "extension_samples": stage_index * args.stage_samples,
            "retained_draws_per_chain": retained,
            "base_retained_draws_per_chain": base_retained_draws,
            "extension_retained_draws_per_chain": retained - base_retained_draws,
            "runtime_seconds": time.monotonic() - started,
            "ensemble_summaries": summaries,
            **gates,
        }
        _atomic_frame(
            pd.DataFrame(diagnostics), stage_root / "cumulative_diagnostics.csv"
        )
        _atomic_json(stage_root / "cumulative_summary.json", final_summary)
        for ensemble, frame in enumerate(combined, start=1):
            _atomic_gzip(
                frame,
                _cold_path(output / "combined", args.key, ensemble),
            )
        status = "qualified" if gates["qualified_usgs"] else "running"
        _atomic_json(
            output / "progress.json",
            {"status": status, **final_summary},
        )
        _atomic_text(
            output / "PROGRESSION.md",
            _progress_markdown(
                key=args.key,
                stage=stage_index,
                maximum_stages=args.max_stages,
                samples_per_stage=args.stage_samples,
                summary=final_summary,
                status=status,
            ),
        )
        if gates["qualified_usgs"]:
            break

    if final_summary is None:
        raise RuntimeError("no warm-extension stage was evaluated")
    final_status = (
        "qualified"
        if bool(final_summary["qualified_usgs"])
        else "budget_exhausted_unqualified"
    )
    final_payload = {
        "status": final_status,
        "completed_utc": _utc_now(),
        **final_summary,
    }
    _atomic_json(output / "final_summary.json", final_payload)
    _atomic_text(
        output / "FINAL_REPORT.md",
        _progress_markdown(
            key=args.key,
            stage=int(final_summary["stage"]),
            maximum_stages=args.max_stages,
            samples_per_stage=args.stage_samples,
            summary=final_summary,
            status=final_status,
        ),
    )
    _atomic_text(
        complete_marker, f"status={final_status}\ncompleted_utc={_utc_now()}\n"
    )
    (output / "RUNNING.marker").unlink(missing_ok=True)
    return 0 if final_status == "qualified" else 2


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--reference", type=Path, required=True)
    parser.add_argument("--resume-from", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--key", required=True)
    parser.add_argument("--workers", type=int, default=6)
    parser.add_argument("--temperatures", type=int, default=TEMPERATURES)
    parser.add_argument("--max-temperature", type=float, default=MAX_TEMPERATURE)
    parser.add_argument("--stage-samples", type=int, default=STAGE_SAMPLES)
    parser.add_argument("--max-stages", type=int, default=MAX_STAGES)
    parser.add_argument("--burn-in", type=float, default=BURN_IN)
    args = parser.parse_args(argv)
    if args.workers < 1:
        parser.error("workers must be positive")
    if args.temperatures < 2:
        parser.error("temperatures must be at least two")
    if args.stage_samples < 100:
        parser.error("stage-samples must be at least 100")
    if args.max_stages < 1:
        parser.error("max-stages must be positive")
    if not 0.0 <= args.burn_in < 1.0:
        parser.error("burn-in must be in [0, 1)")
    try:
        return run(args)
    except BaseException as error:
        output = args.output.resolve()
        output.mkdir(parents=True, exist_ok=True)
        _atomic_json(
            output / "FAILED.json",
            {
                "failed_utc": _utc_now(),
                "error_type": type(error).__name__,
                "error": str(error),
                "traceback": traceback.format_exc(),
            },
        )
        (output / "RUNNING.marker").unlink(missing_ok=True)
        raise


if __name__ == "__main__":
    raise SystemExit(main())
