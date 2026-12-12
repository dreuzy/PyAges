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


@dataclass(frozen=True, slots=True)
class CasePlan:
    key: str
    stages: tuple[int, ...]
    strategy: str = "standard"
    max_temperature: float = 100.0
    temperatures: int = 6
    proposal_multiplier: float = 0.35
    objective_window: float = 8.0
    qualification_required: bool = True
    non_qualified_final_status: str = "pilot_complete"


ESS_EXTENSION_PLANS = (
    CasePlan("HPAQPAS1-74__L1164", (3_000, 5_000)),
    CasePlan("BISCPAS1-01__L2", (6_000, 9_000)),
    CasePlan("CLOWPAS1-59__L321", (9_000, 14_000)),
    CasePlan("CLOWPAS1-43__L309", (16_000, 22_000)),
    CasePlan("OZRKPAS1-21__L164", (12_000, 18_000), "valley_aligned", 300.0),
    CasePlan("CVALPAS1-17__L1072", (12_000, 18_000), "valley_aligned", 300.0),
    CasePlan("BISCPAS1-07__L7", (15_000, 25_000), "valley_aligned", 1_000.0),
)

PRIORITY_A_PLANS = (
    CasePlan("CVALPAS1-17__L1072", (20_000, 22_000), "valley_aligned", 300.0),
    CasePlan("GLACPAS1-80__L700", (4_000, 6_000)),
    CasePlan("GLACPAS1-02__L644", (3_000, 5_000)),
    CasePlan("PDBRPAS1-50__L625", (8_000, 11_000)),
    CasePlan("PDBRPAS1-40__L617", (10_000, 14_000)),
    CasePlan("GLACPAS1-64__L705", (4_000, 6_000)),
    CasePlan("OZRKPAS1-47__L158", (8_000, 11_000)),
    CasePlan("CMORPAS1-37__L770", (8_000, 11_000)),
    CasePlan("EDTRPAS1-45__L70", (3_000, 5_000)),
    CasePlan("COPLPAS1-46__L847", (6_000, 8_000)),
    CasePlan("COPLPAS1-32__L801", (4_000, 6_000)),
    CasePlan("HPAQPAS1-77__L1165", (4_000, 6_000)),
    CasePlan("OZRKPAS1-29__L165", (10_000, 14_000)),
    CasePlan("GLACPAS1-59__L671", (7_000, 9_000)),
    CasePlan("OZRKPAS1-52__L147", (12_000, 16_000)),
    CasePlan("HPAQPAS1-22__L1151", (17_000, 24_000)),
)

# Cases for which the completed campaigns already identify a defensible
# production protocol.  HPAQ77 is deliberately moved from a standard
# length-only extension to the valley-aligned protocol after its 6,000-step
# replay passed R-hat and tail ESS but remained at 76.2 bulk ESS.
RECOVERY_LIKELY_PLANS = (
    CasePlan("HPAQPAS1-77__L1165", (9_000, 13_000), "valley_aligned", 300.0),
    CasePlan("PDBRPAS1-17__L603", (12_000, 20_000), "valley_aligned", 300.0),
    CasePlan("PDBRPAS1-47__L622", (19_000, 26_000), "valley_aligned", 300.0),
    CasePlan("CLOWPAS1-31__L297", (12_000, 20_000), "valley_aligned", 300.0),
    CasePlan("NACPPASGB-51__L410", (12_000, 20_000), "valley_aligned", 300.0),
    CasePlan("PDBRPAS1-21__L605", (12_000, 20_000), "valley_aligned", 300.0),
    CasePlan("SECPPASG-C-47__L475", (12_000, 20_000), "valley_aligned", 300.0),
    CasePlan("GLACPAS1-51__L669", (12_000, 20_000), "valley_aligned", 300.0),
    CasePlan("GLACPAS1-62__L673", (15_000, 20_000), "valley_aligned", 300.0),
    CasePlan("SECPPASG-C-38__L476", (12_000, 20_000), "valley_aligned", 300.0),
    CasePlan("FLORPAS1-02__L85", (15_000, 21_000), "valley_aligned", 300.0),
    CasePlan("HPAQPAS1-70__L1162", (13_000, 20_000), "valley_aligned", 300.0),
    CasePlan("PDBRPAS1-10__L596", (13_000, 20_000), "valley_aligned", 300.0),
    CasePlan("PDBRPAS1-11__L597", (14_000, 20_000), "valley_aligned", 300.0),
    CasePlan("PDBRPAS1-48__L623", (15_000, 20_000), "valley_aligned", 300.0),
    CasePlan("SECPPASG-C-39__L473", (18_000, 24_000), "valley_aligned", 300.0),
    CasePlan("CMORPAS1-41__MULTI", (16_000, 22_000), "valley_aligned", 300.0),
    CasePlan("PDBRPAS1-08__L594", (16_000, 22_000), "valley_aligned", 300.0),
    CasePlan("PDBRPAS1-36__L633", (8_000, 12_000), "valley_aligned", 300.0),
)

# One-stage diagnostic pilots.  Failure to meet the final USGS gates is an
# expected pilot outcome and therefore does not make the runner fail.  These
# cases are promoted to a capped production run only after checking proposal
# acceptance, temperature exchange, replica round trips, and diagnostic gain.
RECOVERY_PILOT_PLANS = (
    CasePlan(
        "PDBRPAS1-27__L640",
        (8_000,),
        "valley_aligned",
        1_000.0,
        temperatures=8,
        qualification_required=False,
    ),
    CasePlan(
        "PDBRPAS1-33__L632",
        (8_000,),
        "valley_aligned",
        1_000.0,
        temperatures=8,
        qualification_required=False,
    ),
    CasePlan(
        "PDBRPAS1-42__L635",
        (8_000,),
        "valley_aligned",
        1_000.0,
        temperatures=8,
        qualification_required=False,
    ),
    CasePlan(
        "OZRKPAS1-07__L151",
        (8_000,),
        "valley_aligned",
        1_000.0,
        temperatures=8,
        qualification_required=False,
    ),
    CasePlan(
        "PDBRPAS1-18__L631",
        (8_000,),
        "valley_aligned",
        1_000.0,
        temperatures=8,
        qualification_required=False,
    ),
    CasePlan(
        "PDBRPAS1-43__L634",
        (8_000,),
        "valley_aligned",
        1_000.0,
        temperatures=8,
        qualification_required=False,
    ),
    *(
        CasePlan(
            key,
            (8_000,),
            "valley_aligned",
            1_000.0,
            temperatures=8,
            qualification_required=False,
        )
        for key in (
            "BISCPAS1-03__L4",
            "BISCPAS1-21__L21",
            "HPAQPAS1-64__L1161",
            "CACBPAS1-29__L986",
            "CMORPAS1-51__L786",
            "GLACPAS1-75__L677",
            "HPAQPAS1-71__L1163",
            "PDBRPAS1-51__L626",
            "PDBRPAS1-04__L590",
            "BISCPAS1-18__L18",
            "PDBRPAS1-28__L609",
            "HPAQPAS1-34__L1154",
            "SECPPASG-BW-22__L470",
            "PDBRPAS1-23__L606",
            "PDBRPAS1-53__L628",
            "CACBPAS1-06__L982",
            "PDBRPAS1-05__L591",
        )
    ),
)

# Targeted production extensions for the recovery-pilot cases that already
# satisfy, or nearly satisfy, split-R-hat and need primarily more effective
# samples.  The first stage is the linear-ESS projection rounded upward; the
# second is a capped fallback.  Runs keep the exact pilot protocol
# (valley-aligned covariance, eight temperatures, Tmax=1000), so the completed
# 8,000-step pilot is a deterministic prefix of each longer replay.  A case is
# stopped as soon as all USGS gates pass.
RECOVERY_ACCESSIBLE_PLANS = (
    CasePlan(
        "PDBRPAS1-27__L640",
        (12_000, 16_000),
        "valley_aligned",
        1_000.0,
        temperatures=8,
    ),
    CasePlan(
        "PDBRPAS1-51__L626",
        (12_000, 16_000),
        "valley_aligned",
        1_000.0,
        temperatures=8,
    ),
    CasePlan(
        "HPAQPAS1-64__L1161",
        (16_000, 22_000),
        "valley_aligned",
        1_000.0,
        temperatures=8,
    ),
    CasePlan(
        "CACBPAS1-29__L986",
        (16_000, 22_000),
        "valley_aligned",
        1_000.0,
        temperatures=8,
    ),
    CasePlan(
        "OZRKPAS1-07__L151",
        (16_000, 22_000),
        "valley_aligned",
        1_000.0,
        temperatures=8,
    ),
    CasePlan(
        "PDBRPAS1-43__L634",
        (20_000, 28_000),
        "valley_aligned",
        1_000.0,
        temperatures=8,
    ),
    CasePlan(
        "BISCPAS1-18__L18",
        (20_000, 28_000),
        "valley_aligned",
        1_000.0,
        temperatures=8,
    ),
)

# Capped production runs promoted from the 8,000-step diagnostic pilot.  Every
# case satisfies the registered communication checks (cold acceptance in
# [0.15, 0.45], adjacent-swap acceptance >= 0.15 and at least 60 round trips)
# and the first diagnostic-progress rule (R-hat <= 1.30 and both ESS >= 20).
# Lengths follow round_up_1000(1.5 * 8000 * max(100 / bulk, 100 / tail, 1)),
# capped at 30,000 steps for 3D cases and 35,000 for severe 2D cases.  These are
# terminal productions: an unqualified result is recorded, not extended again.
RECOVERY_PROMOTED_PLANS = (
    CasePlan(
        "PDBRPAS1-33__L632",
        (27_000,),
        "valley_aligned",
        1_000.0,
        temperatures=8,
        qualification_required=False,
        non_qualified_final_status="production_complete_unqualified",
    ),
    CasePlan(
        "PDBRPAS1-42__L635",
        (30_000,),
        "valley_aligned",
        1_000.0,
        temperatures=8,
        qualification_required=False,
        non_qualified_final_status="production_complete_unqualified",
    ),
    CasePlan(
        "PDBRPAS1-18__L631",
        (30_000,),
        "valley_aligned",
        1_000.0,
        temperatures=8,
        qualification_required=False,
        non_qualified_final_status="production_complete_unqualified",
    ),
    *(
        CasePlan(
            key,
            (35_000,),
            "valley_aligned",
            1_000.0,
            temperatures=8,
            qualification_required=False,
            non_qualified_final_status="production_complete_unqualified",
        )
        for key in (
            "CMORPAS1-51__L786",
            "HPAQPAS1-71__L1163",
            "SECPPASG-BW-22__L470",
            "PDBRPAS1-05__L591",
        )
    ),
)

# Final bounded recovery for cases that remain unqualified after the registered
# recovery workflow.  The first eight plans are the known unresolved cases:
# five diagnostic pilots without sufficient R-hat/ESS progress and three
# recovery-likely productions that reached their cap.  Their lengths use
# round_up_5000(1.2 * N * max(100 / bulk, 100 / tail, 1)), capped at 60,000.
# The seven promoted cases are conditional fallbacks and are filtered out at
# launch when their completed predecessor result is already USGS-qualified.
# All plans retain the well-communicating 8-temperature, Tmax=1000 ladder and
# are terminal: no further length-only extension is scheduled automatically.
RECOVERY_HARD_PLANS = (
    CasePlan(
        "BISCPAS1-21__L21",
        (55_000,),
        "valley_aligned",
        1_000.0,
        temperatures=8,
        qualification_required=False,
        non_qualified_final_status="hard_recovery_complete_unqualified",
    ),
    CasePlan(
        "CACBPAS1-06__L982",
        (60_000,),
        "valley_aligned",
        1_000.0,
        temperatures=8,
        qualification_required=False,
        non_qualified_final_status="hard_recovery_complete_unqualified",
    ),
    CasePlan(
        "HPAQPAS1-34__L1154",
        (55_000,),
        "valley_aligned",
        1_000.0,
        temperatures=8,
        qualification_required=False,
        non_qualified_final_status="hard_recovery_complete_unqualified",
    ),
    CasePlan(
        "PDBRPAS1-04__L590",
        (60_000,),
        "valley_aligned",
        1_000.0,
        temperatures=8,
        qualification_required=False,
        non_qualified_final_status="hard_recovery_complete_unqualified",
    ),
    CasePlan(
        "PDBRPAS1-53__L628",
        (60_000,),
        "valley_aligned",
        1_000.0,
        temperatures=8,
        qualification_required=False,
        non_qualified_final_status="hard_recovery_complete_unqualified",
    ),
    CasePlan(
        "FLORPAS1-02__L85",
        (45_000,),
        "valley_aligned",
        1_000.0,
        temperatures=8,
        qualification_required=False,
        non_qualified_final_status="hard_recovery_complete_unqualified",
    ),
    CasePlan(
        "HPAQPAS1-70__L1162",
        (60_000,),
        "valley_aligned",
        1_000.0,
        temperatures=8,
        qualification_required=False,
        non_qualified_final_status="hard_recovery_complete_unqualified",
    ),
    CasePlan(
        "CMORPAS1-41__MULTI",
        (60_000,),
        "valley_aligned",
        1_000.0,
        temperatures=8,
        qualification_required=False,
        non_qualified_final_status="hard_recovery_complete_unqualified",
    ),
    *(
        CasePlan(
            key,
            (60_000,),
            "valley_aligned",
            1_000.0,
            temperatures=8,
            qualification_required=False,
            non_qualified_final_status="hard_recovery_complete_unqualified",
        )
        for key in (
            "PDBRPAS1-33__L632",
            "PDBRPAS1-42__L635",
            "PDBRPAS1-18__L631",
            "CMORPAS1-51__L786",
            "HPAQPAS1-71__L1163",
            "SECPPASG-BW-22__L470",
            "PDBRPAS1-05__L591",
        )
    ),
)

PLAN_SETS = {
    "ess_extension": ESS_EXTENSION_PLANS,
    "priority_a": PRIORITY_A_PLANS,
    "recovery_accessible": RECOVERY_ACCESSIBLE_PLANS,
    "recovery_hard": RECOVERY_HARD_PLANS,
    "recovery_likely": RECOVERY_LIKELY_PLANS,
    "recovery_pilot": RECOVERY_PILOT_PLANS,
    "recovery_promoted": RECOVERY_PROMOTED_PLANS,
}

ENSEMBLES = 6
TEMPERATURES = 6
BURN_IN = 0.2
MAX_RETRIES = 3


def _tempering_benchmark() -> Any:
    """Import the optional campaign backend only when numerical work starts."""
    from scripts.qualification import benchmark_usgs_pypesto_tempering

    return benchmark_usgs_pypesto_tempering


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


def _qualified_keys_from_completed_root(root: Path) -> set[str]:
    progress_path = root.resolve() / "progress.json"
    if not progress_path.is_file():
        raise ValueError(f"qualified-result progress file is missing: {progress_path}")
    payload = json.loads(progress_path.read_text(encoding="utf-8"))
    if payload.get("phase") != "complete":
        raise ValueError(f"qualified-result root is not complete: {root.resolve()}")
    cases = payload.get("cases")
    if not isinstance(cases, Mapping):
        raise ValueError(f"qualified-result cases are missing: {progress_path}")
    return {
        str(key)
        for key, value in cases.items()
        if isinstance(value, Mapping) and bool(value.get("qualified_usgs"))
    }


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
        competitive = pooled.loc[
            pooled["relative_l1_percent"] <= minimum + plan.objective_window
        ]
        if len(competitive) < 100:
            competitive = pooled.nsmallest(
                min(1_000, len(pooled)), "relative_l1_percent"
            )
        covariance = _positive_definite_covariance(
            competitive.loc[:, names].to_numpy(dtype=float), ranges
        )
        payload["native_covariance"] = covariance.tolist()
        payload["proposal_multiplier"] = plan.proposal_multiplier
        payload["ess_extension_strategy"] = {
            "name": plan.strategy,
            "source_draws": len(pooled),
            "competitive_draws": len(competitive),
            "objective_limit": minimum + plan.objective_window,
            "objective_window": plan.objective_window,
            "proposal_multiplier": plan.proposal_multiplier,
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
    pt = _tempering_benchmark()
    ensemble_task = pt.EnsembleTask(
        source=Path(str(task["source"])),
        reference=Path(str(task["reference"])),
        output=Path(str(task["stage_output"])),
        key=str(task["key"]),
        ensemble_id=int(task["ensemble_id"]),
        temperatures=int(task["temperatures"]),
        samples=int(task["samples"]),
        burn_in=BURN_IN,
        max_temperature=float(task["max_temperature"]),
    )
    return pt._run_ensemble(ensemble_task)


def _duration(seconds: float) -> str:
    return str(timedelta(seconds=max(0, round(seconds))))


def _progress_markdown(
    *,
    plans: Sequence[CasePlan],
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
        "| Cas | Stratégie | T/Tmax | État | Étape | R-hat | ESS bulk | ESS tail | USGS |",
        "|---|---|---:|---|---:|---:|---:|---:|---|",
    ]
    for plan in plans:
        row = state[plan.key]
        lines.append(
            f"| `{plan.key}` | {plan.strategy} | "
            f"{plan.temperatures}/{plan.max_temperature:g} | {row['status']} | "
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
    plans: Sequence[CasePlan],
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
            plans=plans,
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
            "temperatures": plan.temperatures,
            "stage_index": stage_index,
        }
        for plan, stage_index in active
        for ensemble_id in range(1, ENSEMBLES + 1)
    ]


def _run_tasks(
    *,
    tasks: Sequence[Mapping[str, Any]],
    plans: Sequence[CasePlan],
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
                    completed_work += int(task["samples"]) * int(task["temperatures"])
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
                    plans,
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
    pt = _tempering_benchmark()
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


def _final_report(
    state: Mapping[str, Mapping[str, Any]], plans: Sequence[CasePlan]
) -> str:
    passed = sum(bool(row.get("qualified_usgs")) for row in state.values())
    lines = [
        "# Rapport final — extension ESS tempered",
        "",
        f"Fin UTC : `{_utc_now()}`  ",
        f"Cas passant les seuils USGS : **{passed}/{len(state)}**",
        "",
        "| Cas | Stratégie | Températures | Tmax | État | Pas/ensemble | R-hat | ESS bulk | ESS tail | USGS |",
        "|---|---|---:|---:|---|---:|---:|---:|---:|---|",
    ]
    for plan in plans:
        row = state[plan.key]
        lines.append(
            f"| `{plan.key}` | {plan.strategy} | {plan.temperatures} | "
            f"{plan.max_temperature:g} | {row['status']} | "
            f"{row.get('samples', '—')} | {row.get('max_rhat', '—')} | "
            f"{row.get('min_bulk_ess', '—')} | {row.get('min_tail_ess', '—')} | "
            f"{row.get('qualified_usgs', '—')} |"
        )
    lines.append("")
    return "\n".join(lines)


def run(  # noqa: C901 - transactional campaign extension has explicit gates
    *,
    campaign: Path,
    source: Path,
    output: Path,
    workers: int,
    prepare_only: bool,
    plans: Sequence[CasePlan] = ESS_EXTENSION_PLANS,
) -> int:
    plans = tuple(plans)
    if not plans:
        raise ValueError("plans must contain at least one case")
    keys = [plan.key for plan in plans]
    if len(set(keys)) != len(keys):
        raise ValueError("plans must contain unique case keys")
    for plan in plans:
        if not plan.stages or any(samples < 4 for samples in plan.stages):
            raise ValueError(f"invalid stages for {plan.key}: {plan.stages}")
        if plan.temperatures < 2:
            raise ValueError(
                f"temperatures must be at least 2 for {plan.key}: {plan.temperatures}"
            )
        if plan.max_temperature <= 1.0:
            raise ValueError(
                f"max_temperature must exceed 1 for {plan.key}: {plan.max_temperature}"
            )
        if plan.strategy == "valley_aligned" and (
            plan.proposal_multiplier <= 0.0 or plan.objective_window <= 0.0
        ):
            raise ValueError(f"invalid valley-aligned tuning for {plan.key}")
    output.mkdir(parents=True, exist_ok=True)
    protocol = {
        "format_version": 2,
        "created_at_utc": _utc_now(),
        "campaign": str(campaign.resolve()),
        "source": str(source.resolve()),
        "workers": workers,
        "ensembles": ENSEMBLES,
        "default_temperatures": TEMPERATURES,
        "burn_in": BURN_IN,
        "retries": MAX_RETRIES,
        "plans": [
            {
                **asdict(plan),
                "stages": list(plan.stages),
            }
            for plan in plans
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
        plan.key: _prepare_reference(campaign, output, plan) for plan in plans
    }
    state: dict[str, dict[str, Any]] = {
        plan.key: {
            "strategy": plan.strategy,
            "status": "prepared",
            "stage": 0,
            "qualified_usgs": False,
        }
        for plan in plans
    }
    maximum_work = sum(
        samples * plan.temperatures * ENSEMBLES
        for plan in plans
        for samples in plan.stages
    )
    started = time.monotonic()
    completed_work = 0
    _refresh_progress(
        output,
        plans,
        state,
        started,
        "prepared" if prepare_only else "starting",
        workers,
        completed_work,
        maximum_work,
    )
    if prepare_only:
        return 0

    active = {plan.key: 0 for plan in plans}
    for stage_round in range(max(len(plan.stages) for plan in plans)):
        scheduled = [
            (plan, stage_round)
            for plan in plans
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
            plans=plans,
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
            if qualified:
                status = "passed"
            elif (
                stage_index + 1 >= len(plan.stages) and not plan.qualification_required
            ):
                status = plan.non_qualified_final_status
            else:
                status = "stage_failed_gates"
            state[plan.key].update(
                {
                    "status": status,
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
            plans,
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

    final = _final_report(state, plans)
    _atomic_text(output / "FINAL_REPORT.md", final)
    _atomic_text(output / "COMPLETE.marker", f"Completed at {_utc_now()}\n")
    _refresh_progress(
        output,
        plans,
        state,
        started,
        "complete",
        workers,
        completed_work,
        maximum_work,
    )
    required = {plan.key for plan in plans if plan.qualification_required}
    return int(any(not state[key].get("qualified_usgs") for key in required))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--campaign", type=Path, required=True)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument(
        "--plan-set", choices=sorted(PLAN_SETS), default="ess_extension"
    )
    parser.add_argument(
        "--skip-qualified-from",
        type=Path,
        action="append",
        default=[],
        help="completed extension root whose qualified cases must be skipped",
    )
    parser.add_argument("--prepare-only", action="store_true")
    args = parser.parse_args(argv)
    if not 6 <= args.workers <= 9:
        parser.error("workers must be between 6 and 9")
    selected_plans = tuple(PLAN_SETS[args.plan_set])
    skipped_keys: set[str] = set()
    qualified_roots: list[Path] = []
    for root in args.skip_qualified_from:
        resolved_root = root.resolve()
        try:
            qualified = _qualified_keys_from_completed_root(resolved_root)
        except (OSError, ValueError, json.JSONDecodeError) as error:
            parser.error(str(error))
        qualified_roots.append(resolved_root)
        skipped_keys.update(
            plan.key for plan in selected_plans if plan.key in qualified
        )
    selected_plans = tuple(
        plan for plan in selected_plans if plan.key not in skipped_keys
    )
    if not selected_plans:
        parser.error("all cases in the selected plan are already qualified")
    output = args.output.resolve()
    if qualified_roots:
        output.mkdir(parents=True, exist_ok=True)
        selection = {
            "format_version": 1,
            "created_at_utc": _utc_now(),
            "plan_set": args.plan_set,
            "qualified_roots": [str(root) for root in qualified_roots],
            "skipped_qualified_keys": sorted(skipped_keys),
            "selected_keys": [plan.key for plan in selected_plans],
        }
        selection_path = output / "selection.json"
        if selection_path.is_file():
            existing = json.loads(selection_path.read_text(encoding="utf-8"))
            comparable = {
                key: value for key, value in existing.items() if key != "created_at_utc"
            }
            expected = {
                key: value
                for key, value in selection.items()
                if key != "created_at_utc"
            }
            if comparable != expected:
                parser.error(f"incompatible existing selection: {selection_path}")
        else:
            _atomic_json(selection_path, selection)
    return run(
        campaign=args.campaign.resolve(),
        source=args.source.resolve(),
        output=output,
        workers=args.workers,
        prepare_only=args.prepare_only,
        plans=selected_plans,
    )


if __name__ == "__main__":
    raise SystemExit(main())
