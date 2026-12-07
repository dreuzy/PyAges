# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1
# pyright: reportArgumentType=false

"""Run staged, restartable ESS extensions for selected USGS tempered cases."""

from __future__ import annotations

import argparse
import csv
import json
import math
import os
import shutil
import sys
import time
import traceback
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import asdict, dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any, Mapping, Sequence, cast

import numpy as np
import pandas as pd

REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
if str(REPOSITORY_ROOT) not in sys.path:
    sys.path.insert(0, str(REPOSITORY_ROOT))

from scripts.qualification import benchmark_usgs_pypesto_tempering as pt  # noqa: E402


@dataclass(frozen=True, slots=True)
class CasePlan:
    key: str
    stages: tuple[int, ...]
    strategy: str = "standard"
    max_temperature: float = 100.0


PLANS = (
    CasePlan("HPAQPAS1-74__L1164", (3_000, 5_000)),
    CasePlan("BISCPAS1-01__L2", (6_000, 9_000)),
    CasePlan("CLOWPAS1-59__L321", (9_000, 14_000)),
    CasePlan("CLOWPAS1-43__L309", (16_000, 22_000)),
    CasePlan("OZRKPAS1-21__L164", (12_000, 18_000), "valley_aligned", 300.0),
    CasePlan("CVALPAS1-17__L1072", (12_000, 18_000), "valley_aligned", 300.0),
    CasePlan("BISCPAS1-07__L7", (15_000, 25_000), "valley_aligned", 1_000.0),
)

ENSEMBLES = 6
TEMPERATURES = 6
BURN_IN = 0.2
MAX_RETRIES = 3


def _utc_now() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")


def _atomic_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(f"{path.name}.{os.getpid()}.tmp")
    temporary.write_text(text, encoding="utf-8")
    temporary.replace(path)


def _atomic_json(path: Path, payload: Mapping[str, Any]) -> None:
    _atomic_text(
        path,
        json.dumps(payload, indent=2, sort_keys=True, ensure_ascii=False) + "\n",
    )


def _write_frame(frame: pd.DataFrame, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(f"{path.name}.{os.getpid()}.tmp")
    frame.to_csv(temporary, index=False)
    temporary.replace(path)


def _append_event(path: Path, row: Mapping[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    exists = path.is_file()
    with path.open("a", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(row))
        if not exists:
            writer.writeheader()
        writer.writerow(row)


def _original_frames(campaign: Path, key: str) -> list[pd.DataFrame]:
    return [
        pd.read_csv(
            campaign
            / "tempered"
            / "runs"
            / key
            / f"ensemble_{ensemble:03d}"
            / "cold_chain.csv.gz"
        )
        for ensemble in range(1, ENSEMBLES + 1)
    ]


def _positive_definite_covariance(values: np.ndarray, ranges: np.ndarray) -> np.ndarray:
    covariance = np.atleast_2d(np.cov(values, rowvar=False))
    minimum_variance = np.square(np.maximum(ranges * 1.0e-5, 1.0e-10))
    covariance += np.diag(minimum_variance)
    eigenvalues, eigenvectors = np.linalg.eigh(covariance)
    floor = max(float(np.max(eigenvalues)) * 1.0e-8, 1.0e-14)
    eigenvalues = np.maximum(eigenvalues, floor)
    return (eigenvectors * eigenvalues) @ eigenvectors.T


def _prepare_reference(campaign: Path, output: Path, plan: CasePlan) -> Path:
    reference = output / "references" / plan.key
    source_reference = campaign / "reference"
    summary_source = source_reference / "case_candidate_summary.csv"
    summary_destination = reference / "case_candidate_summary.csv"
    if not summary_destination.is_file():
        summary_destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(summary_source, summary_destination)

    source_marker = (
        source_reference / "runs" / plan.key / "pilot" / "pilot_complete.json"
    )
    destination_marker = reference / "runs" / plan.key / "pilot" / "pilot_complete.json"
    payload = json.loads(source_marker.read_text(encoding="utf-8"))
    if plan.strategy == "valley_aligned":
        names = [str(name) for name in payload["free_parameters"]]
        raw_ranges = cast(Mapping[str, Sequence[float]], payload["parameter_ranges"])
        ranges = np.array(
            [float(raw_ranges[name][1]) - float(raw_ranges[name][0]) for name in names]
        )
        pooled = pd.concat(_original_frames(campaign, plan.key), ignore_index=True)
        minimum = float(pooled["relative_l1_percent"].min())
        competitive = pooled.loc[pooled["relative_l1_percent"] <= minimum + 8.0]
        if len(competitive) < 100:
            competitive = pooled.nsmallest(
                min(1_000, len(pooled)), "relative_l1_percent"
            )
        covariance = _positive_definite_covariance(
            competitive.loc[:, names].to_numpy(dtype=float), ranges
        )
        payload["native_covariance"] = covariance.tolist()
        payload["proposal_multiplier"] = 0.35
        payload["ess_extension_strategy"] = {
            "name": plan.strategy,
            "source_draws": len(pooled),
            "competitive_draws": len(competitive),
            "objective_limit": minimum + 8.0,
            "preserved_overdispersed_final_states": True,
        }
    else:
        payload["ess_extension_strategy"] = {
            "name": plan.strategy,
            "deterministic_prefix_of_original_run": True,
        }
    _atomic_json(destination_marker, payload)
    return reference


def _stage_output(root: Path, plan: CasePlan, stage_index: int) -> Path:
    samples = plan.stages[stage_index]
    return root / "attempts" / plan.key / f"stage_{stage_index + 1:02d}_{samples}"


def _ensemble_worker(task: Mapping[str, Any]) -> dict[str, Any]:
    ensemble_task = pt.EnsembleTask(
        source=Path(str(task["source"])),
        reference=Path(str(task["reference"])),
        output=Path(str(task["stage_output"])),
        key=str(task["key"]),
        ensemble_id=int(task["ensemble_id"]),
        temperatures=TEMPERATURES,
        samples=int(task["samples"]),
        burn_in=BURN_IN,
        max_temperature=float(task["max_temperature"]),
    )
    return pt._run_ensemble(ensemble_task)


def _duration(seconds: float) -> str:
    return str(timedelta(seconds=max(0, round(seconds))))


def _progress_markdown(
    *,
    state: Mapping[str, Mapping[str, Any]],
    started: float,
    stage_label: str,
    workers: int,
    completed_work: int,
    maximum_work: int,
) -> str:
    elapsed = time.monotonic() - started
    rate = completed_work / elapsed if elapsed > 0 else 0.0
    remaining = maximum_work - completed_work
    eta = remaining / rate if rate > 0 else math.nan
    lines = [
        "# Progression — extension ESS tempered",
        "",
        f"Mise à jour UTC : `{_utc_now()}`  ",
        f"Phase : **{stage_label}**  ",
        f"Processus parallèles : **{workers}**  ",
        f"Durée écoulée : **{_duration(elapsed)}**  ",
        f"Charge maximale effectuée : **{100.0 * completed_work / maximum_work:.1f} %**  ",
        f"Fin estimée au budget maximal : **{_duration(eta) if math.isfinite(eta) else 'calcul en cours'}**",
        "",
        "| Cas | Stratégie | État | Étape | R-hat | ESS bulk | ESS tail | USGS |",
        "|---|---|---|---:|---:|---:|---:|---|",
    ]
    for plan in PLANS:
        row = state[plan.key]
        lines.append(
            f"| `{plan.key}` | {plan.strategy} | {row['status']} | "
            f"{row.get('stage', 0)}/{len(plan.stages)} | "
            f"{row.get('max_rhat', '—')} | {row.get('min_bulk_ess', '—')} | "
            f"{row.get('min_tail_ess', '—')} | {row.get('qualified_usgs', '—')} |"
        )
    lines.extend(
        [
            "",
            "> Les cas sont arrêtés dès qu'ils passent les seuils USGS. Les étapes suivantes ne sont exécutées que pour les cas encore insuffisants.",
            "",
        ]
    )
    return "\n".join(lines)


def _refresh_progress(
    output: Path,
    state: Mapping[str, Mapping[str, Any]],
    started: float,
    stage_label: str,
    workers: int,
    completed_work: int,
    maximum_work: int,
) -> None:
    _atomic_json(
        output / "progress.json",
        {
            "updated_at_utc": _utc_now(),
            "runner_pid": os.getpid(),
            "phase": stage_label,
            "workers": workers,
            "completed_work": completed_work,
            "maximum_work": maximum_work,
            "cases": state,
        },
    )
    _atomic_text(
        output / "PROGRESSION.md",
        _progress_markdown(
            state=state,
            started=started,
            stage_label=stage_label,
            workers=workers,
            completed_work=completed_work,
            maximum_work=maximum_work,
        ),
    )


def _stage_tasks(
    source: Path,
    output: Path,
    references: Mapping[str, Path],
    active: Sequence[tuple[CasePlan, int]],
) -> list[dict[str, Any]]:
    return [
        {
            "source": str(source),
            "reference": str(references[plan.key]),
            "stage_output": str(_stage_output(output, plan, stage_index)),
            "key": plan.key,
            "ensemble_id": ensemble_id,
            "samples": plan.stages[stage_index],
            "max_temperature": plan.max_temperature,
            "stage_index": stage_index,
        }
        for plan, stage_index in active
        for ensemble_id in range(1, ENSEMBLES + 1)
    ]


def _run_tasks(
    *,
    tasks: Sequence[Mapping[str, Any]],
    workers: int,
    output: Path,
    state: Mapping[str, dict[str, Any]],
    started: float,
    stage_label: str,
    completed_work: int,
    maximum_work: int,
) -> tuple[dict[tuple[str, int], dict[str, Any]], int]:
    summaries: dict[tuple[str, int], dict[str, Any]] = {}
    pending = list(tasks)
    for attempt in range(1, MAX_RETRIES + 1):
        if not pending:
            break
        failed: list[Mapping[str, Any]] = []
        with ProcessPoolExecutor(max_workers=workers) as executor:
            futures = {
                executor.submit(_ensemble_worker, task): task for task in pending
            }
            for future in as_completed(futures):
                task = futures[future]
                key = str(task["key"])
                ensemble_id = int(task["ensemble_id"])
                try:
                    summary = future.result()
                except BaseException as error:
                    failed.append(task)
                    _append_event(
                        output / "logs" / "events.csv",
                        {
                            "timestamp_utc": _utc_now(),
                            "event": "ensemble_failure",
                            "candidate_key": key,
                            "stage": int(task["stage_index"]) + 1,
                            "samples": task["samples"],
                            "ensemble_id": ensemble_id,
                            "attempt": attempt,
                            "runtime_seconds": "",
                            "detail": repr(error),
                        },
                    )
                    _atomic_text(
                        output
                        / "failures"
                        / f"{key}__stage_{int(task['stage_index']) + 1:02d}__ensemble_{ensemble_id:03d}.txt",
                        traceback.format_exc(),
                    )
                else:
                    summaries[(key, ensemble_id)] = summary
                    completed_work += int(task["samples"]) * TEMPERATURES
                    state[key]["ensembles_complete_current_stage"] = sum(
                        summary_key[0] == key for summary_key in summaries
                    )
                    _append_event(
                        output / "logs" / "events.csv",
                        {
                            "timestamp_utc": _utc_now(),
                            "event": "ensemble_complete",
                            "candidate_key": key,
                            "stage": int(task["stage_index"]) + 1,
                            "samples": task["samples"],
                            "ensemble_id": ensemble_id,
                            "attempt": attempt,
                            "runtime_seconds": summary["runtime_seconds"],
                            "detail": "",
                        },
                    )
                _refresh_progress(
                    output,
                    state,
                    started,
                    stage_label,
                    workers,
                    completed_work,
                    maximum_work,
                )
        pending = failed
    if pending:
        identities = [
            f"{task['key']}/ensemble_{int(task['ensemble_id']):03d}" for task in pending
        ]
        raise RuntimeError(f"ensembles failed after retries: {identities}")
    return summaries, completed_work


def _evaluate_stage(
    output: Path,
    reference: Path,
    plan: CasePlan,
    stage_index: int,
) -> dict[str, Any]:
    stage_output = _stage_output(output, plan, stage_index)
    ensemble_summaries = [
        json.loads(
            (
                stage_output
                / "runs"
                / plan.key
                / f"ensemble_{ensemble_id:03d}"
                / "summary.json"
            ).read_text(encoding="utf-8")
        )
        for ensemble_id in range(1, ENSEMBLES + 1)
    ]
    summary, diagnostics = pt._case_summary(
        reference, stage_output, plan.key, ensemble_summaries
    )
    _atomic_json(stage_output / "case_summary.json", summary)
    _write_frame(pd.DataFrame(diagnostics), stage_output / "diagnostics.csv")
    return summary


def _final_report(state: Mapping[str, Mapping[str, Any]]) -> str:
    passed = sum(bool(row.get("qualified_usgs")) for row in state.values())
    lines = [
        "# Rapport final — extension ESS tempered",
        "",
        f"Fin UTC : `{_utc_now()}`  ",
        f"Cas passant les seuils USGS : **{passed}/{len(state)}**",
        "",
        "| Cas | Stratégie | État | Pas/ensemble | R-hat | ESS bulk | ESS tail | USGS |",
        "|---|---|---|---:|---:|---:|---:|---|",
    ]
    for plan in PLANS:
        row = state[plan.key]
        lines.append(
            f"| `{plan.key}` | {plan.strategy} | {row['status']} | "
            f"{row.get('samples', '—')} | {row.get('max_rhat', '—')} | "
            f"{row.get('min_bulk_ess', '—')} | {row.get('min_tail_ess', '—')} | "
            f"{row.get('qualified_usgs', '—')} |"
        )
    lines.append("")
    return "\n".join(lines)


def run(  # noqa: C901 - transactional campaign extension has explicit gates
    *, campaign: Path, source: Path, output: Path, workers: int, prepare_only: bool
) -> int:
    output.mkdir(parents=True, exist_ok=True)
    protocol = {
        "format_version": 1,
        "created_at_utc": _utc_now(),
        "campaign": str(campaign.resolve()),
        "source": str(source.resolve()),
        "workers": workers,
        "ensembles": ENSEMBLES,
        "temperatures": TEMPERATURES,
        "burn_in": BURN_IN,
        "retries": MAX_RETRIES,
        "plans": [
            {
                **asdict(plan),
                "stages": list(plan.stages),
            }
            for plan in PLANS
        ],
        "note": "standard runs reproduce the deterministic original prefix; valley_aligned runs preserve dispersed starts and replace only the proposal covariance",
    }
    protocol_path = output / "protocol.json"
    if protocol_path.is_file():
        existing = json.loads(protocol_path.read_text(encoding="utf-8"))
        comparable = {
            key: value for key, value in existing.items() if key != "created_at_utc"
        }
        expected = {
            key: value for key, value in protocol.items() if key != "created_at_utc"
        }
        if comparable != expected:
            raise ValueError(f"incompatible existing protocol: {protocol_path}")
    else:
        _atomic_json(protocol_path, protocol)

    references = {
        plan.key: _prepare_reference(campaign, output, plan) for plan in PLANS
    }
    state: dict[str, dict[str, Any]] = {
        plan.key: {
            "strategy": plan.strategy,
            "status": "prepared",
            "stage": 0,
            "qualified_usgs": False,
        }
        for plan in PLANS
    }
    maximum_work = sum(
        samples * TEMPERATURES * ENSEMBLES for plan in PLANS for samples in plan.stages
    )
    started = time.monotonic()
    completed_work = 0
    _refresh_progress(
        output,
        state,
        started,
        "prepared" if prepare_only else "starting",
        workers,
        completed_work,
        maximum_work,
    )
    if prepare_only:
        return 0

    active = {plan.key: 0 for plan in PLANS}
    for stage_round in range(max(len(plan.stages) for plan in PLANS)):
        scheduled = [
            (plan, stage_round)
            for plan in PLANS
            if plan.key in active
            and active[plan.key] == stage_round
            and stage_round < len(plan.stages)
        ]
        if not scheduled:
            break
        for plan, stage_index in scheduled:
            state[plan.key].update(
                {
                    "status": "running",
                    "stage": stage_index + 1,
                    "samples": plan.stages[stage_index],
                    "ensembles_complete_current_stage": 0,
                }
            )
        label = f"stage {stage_round + 1}"
        tasks = _stage_tasks(source, output, references, scheduled)
        _, completed_work = _run_tasks(
            tasks=tasks,
            workers=workers,
            output=output,
            state=state,
            started=started,
            stage_label=label,
            completed_work=completed_work,
            maximum_work=maximum_work,
        )
        for plan, stage_index in scheduled:
            summary = _evaluate_stage(output, references[plan.key], plan, stage_index)
            qualified = bool(summary["qualified_usgs"])
            state[plan.key].update(
                {
                    "status": "passed" if qualified else "stage_failed_gates",
                    "stage": stage_index + 1,
                    "samples": plan.stages[stage_index],
                    "max_rhat": round(float(summary["max_rhat"]), 6),
                    "min_bulk_ess": round(float(summary["min_bulk_ess"]), 3),
                    "min_tail_ess": round(float(summary["min_tail_ess"]), 3),
                    "qualified_usgs": qualified,
                }
            )
            _append_event(
                output / "logs" / "events.csv",
                {
                    "timestamp_utc": _utc_now(),
                    "event": "case_stage_evaluated",
                    "candidate_key": plan.key,
                    "stage": stage_index + 1,
                    "samples": plan.stages[stage_index],
                    "ensemble_id": "",
                    "attempt": "",
                    "runtime_seconds": "",
                    "detail": json.dumps(state[plan.key], ensure_ascii=False),
                },
            )
            if qualified or stage_index + 1 >= len(plan.stages):
                active.pop(plan.key, None)
            else:
                active[plan.key] = stage_index + 1
        _refresh_progress(
            output,
            state,
            started,
            f"stage {stage_round + 1} evaluated",
            workers,
            completed_work,
            maximum_work,
        )
        if (output / "STOP.request").is_file():
            for key in active:
                state[key]["status"] = "stopped_by_request"
            break

    final = _final_report(state)
    _atomic_text(output / "FINAL_REPORT.md", final)
    _atomic_text(output / "COMPLETE.marker", f"Completed at {_utc_now()}\n")
    _refresh_progress(
        output,
        state,
        started,
        "complete",
        workers,
        completed_work,
        maximum_work,
    )
    return int(any(not row.get("qualified_usgs") for row in state.values()))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--campaign", type=Path, required=True)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--prepare-only", action="store_true")
    args = parser.parse_args(argv)
    if not 6 <= args.workers <= 9:
        parser.error("workers must be between 6 and 9")
    return run(
        campaign=args.campaign.resolve(),
        source=args.source.resolve(),
        output=args.output.resolve(),
        workers=args.workers,
        prepare_only=args.prepare_only,
    )


if __name__ == "__main__":
    raise SystemExit(main())
