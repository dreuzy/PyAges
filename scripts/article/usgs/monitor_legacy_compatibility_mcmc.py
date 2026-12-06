# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Maintain a human-readable progress file for the legacy MCMC campaign.

The monitor is deliberately independent from the campaign process.  It only
reads the atomic JSON artefacts produced by the workers and atomically rewrites
``PROGRESSION.md`` and ``progress_monitor.json``.  It can therefore be started
or restarted without disturbing the MCMC workers.
"""

from __future__ import annotations

import argparse
import csv
import json
import time
from dataclasses import asdict, dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

import psutil

CHAINS_PER_STAGE = 6
PILOT_STEPS = 1_500
PRODUCTION_STEPS = 5_000
ETA_HISTORY_WEIGHT_SECONDS = 30 * 60
LOCAL_TIMEZONE = ZoneInfo("Europe/Paris")


@dataclass(frozen=True)
class CaseProgress:
    """Progress inferred from the durable files of one selected case."""

    candidate_key: str
    causal_class: str
    lpm_name: str
    status: str
    direct_complete: bool
    pilot_chains_complete: int
    production_chains_complete: int
    qualification: str | None
    updated_utc: str | None


def _read_json(path: Path) -> dict[str, Any] | None:
    if not path.is_file():
        return None
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None
    return payload if isinstance(payload, dict) else None


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(text, encoding="utf-8")
    temporary.replace(path)


def _write_json(path: Path, payload: object) -> None:
    _write_text(
        path,
        json.dumps(payload, indent=2, ensure_ascii=False, allow_nan=False) + "\n",
    )


def _selection(campaign: Path) -> list[dict[str, str]]:
    selection_path = campaign / "selection_195.csv"
    with selection_path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def _mtime_utc(path: Path) -> str | None:
    try:
        value = datetime.fromtimestamp(path.stat().st_mtime, timezone.utc)
    except OSError:
        return None
    return value.isoformat()


def _case_progress(campaign: Path, row: dict[str, str]) -> CaseProgress:
    key = row["candidate_key"]
    root = campaign / "results" / key
    direct_path = root / "direct" / "result.json"
    analysis_path = root / "analysis" / "result.json"
    failure_path = campaign / "failures" / f"{key}__mcmc.json"
    pilot_count = len(list((root / "pilot" / "chains").glob("chain_*.json")))
    production_count = len(list((root / "production" / "chains").glob("chain_*.json")))
    analysis = _read_json(analysis_path)

    if analysis is not None:
        status = "completed"
        updated_path = analysis_path
    elif failure_path.is_file():
        status = "failed"
        updated_path = failure_path
    elif direct_path.is_file() or pilot_count or production_count:
        status = "active"
        candidates = [
            path
            for path in (
                direct_path,
                *sorted((root / "pilot" / "chains").glob("chain_*.json")),
                *sorted((root / "production" / "chains").glob("chain_*.json")),
            )
            if path.is_file()
        ]
        updated_path = max(candidates, key=lambda path: path.stat().st_mtime)
    else:
        status = "pending"
        updated_path = None

    qualification = None
    if analysis is not None:
        raw_qualification = analysis.get("mcmc_qualification_status")
        if raw_qualification is not None:
            qualification = str(raw_qualification)

    return CaseProgress(
        candidate_key=key,
        causal_class=row.get("causal_class", ""),
        lpm_name=row.get("lpm_name", ""),
        status=status,
        direct_complete=direct_path.is_file(),
        pilot_chains_complete=pilot_count,
        production_chains_complete=production_count,
        qualification=qualification,
        updated_utc=_mtime_utc(updated_path) if updated_path else None,
    )


def _parse_utc(value: object) -> datetime | None:
    if not isinstance(value, str):
        return None
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def _duration(seconds: float | None) -> str:
    if seconds is None or seconds < 0:
        return "—"
    rounded = int(seconds)
    days, remainder = divmod(rounded, 86_400)
    hours, remainder = divmod(remainder, 3_600)
    minutes = remainder // 60
    pieces: list[str] = []
    if days:
        pieces.append(f"{days} j")
    if hours or days:
        pieces.append(f"{hours} h")
    pieces.append(f"{minutes} min")
    return " ".join(pieces)


def _local_time(value: datetime | str | None) -> str:
    parsed = _parse_utc(value) if isinstance(value, str) else value
    if parsed is None:
        return "—"
    return parsed.astimezone(LOCAL_TIMEZONE).strftime("%Y-%m-%d %H:%M %Z")


def _campaign_state(
    campaign: Path,
    cases: list[CaseProgress],
    supervisor_pid: int | None,
) -> tuple[str, bool]:
    total = len(cases)
    terminal = sum(case.status in {"completed", "failed"} for case in cases)
    final_manifest = _read_json(campaign / "run_manifest.json")
    if terminal == total or (
        final_manifest is not None
        and final_manifest.get("status") in {"complete", "partial"}
    ):
        return "terminée", True
    if supervisor_pid is not None and not psutil.pid_exists(supervisor_pid):
        return "processus superviseur arrêté", True
    return "en cours", False


def _progress_payload(
    campaign: Path,
    supervisor_pid: int | None,
) -> tuple[dict[str, Any], bool]:
    now = datetime.now(timezone.utc)
    previous = _read_json(campaign / "progress_monitor.json") or {}
    rows = _selection(campaign)
    cases = [_case_progress(campaign, row) for row in rows]
    manifest = _read_json(campaign / "run_manifest.started.json") or {}
    session_started = _parse_utc(manifest.get("started_utc"))
    session_elapsed_seconds = (
        max(0.0, (now - session_started).total_seconds())
        if session_started
        else None
    )

    previous_session_started = _parse_utc(
        previous.get("session_started_utc", previous.get("started_utc"))
    )
    same_session = bool(
        session_started
        and previous_session_started
        and abs((session_started - previous_session_started).total_seconds()) < 1.0
    )
    if same_session:
        active_elapsed_before_session = float(
            previous.get("active_elapsed_before_session_seconds", 0.0) or 0.0
        )
        weighted_fraction_at_session_start = float(
            previous.get("weighted_fraction_at_session_start", 0.0) or 0.0
        )
    else:
        active_elapsed_before_session = float(
            previous.get(
                "active_elapsed_seconds",
                previous.get("elapsed_seconds", 0.0),
            )
            or 0.0
        )
        previous_summary = previous.get("summary", {})
        weighted_fraction_at_session_start = float(
            previous_summary.get("chain_step_weighted_fraction", 0.0)
            if isinstance(previous_summary, dict)
            else 0.0
        )

    active_elapsed_seconds = (
        active_elapsed_before_session + session_elapsed_seconds
        if session_elapsed_seconds is not None
        else active_elapsed_before_session or None
    )

    completed = sum(case.status == "completed" for case in cases)
    failed = sum(case.status == "failed" for case in cases)
    active = sum(case.status == "active" for case in cases)
    pending = len(cases) - completed - failed - active
    pilot = sum(case.pilot_chains_complete for case in cases)
    production = sum(case.production_chains_complete for case in cases)
    expected_per_stage = len(cases) * CHAINS_PER_STAGE
    completed_steps = pilot * PILOT_STEPS + production * PRODUCTION_STEPS
    expected_steps = expected_per_stage * (PILOT_STEPS + PRODUCTION_STEPS)
    weighted_fraction = completed_steps / expected_steps if expected_steps else 0.0

    remaining_seconds = None
    estimated_completion = None
    estimate_basis = None
    session_weighted_delta = max(
        0.0, weighted_fraction - weighted_fraction_at_session_start
    )
    historical_weighted_rate = (
        weighted_fraction_at_session_start / active_elapsed_before_session
        if active_elapsed_before_session > 0
        and weighted_fraction_at_session_start > 0
        else None
    )
    if (
        session_elapsed_seconds is not None
        and session_elapsed_seconds > 0
        and session_weighted_delta > 0
    ):
        if historical_weighted_rate is not None:
            history_weight = min(
                active_elapsed_before_session, ETA_HISTORY_WEIGHT_SECONDS
            )
            weighted_rate = (
                historical_weighted_rate * history_weight
                + session_weighted_delta
            ) / (history_weight + session_elapsed_seconds)
            estimate_basis = (
                "blended_historical_and_current_session_weighted_rate"
            )
        else:
            weighted_rate = session_weighted_delta / session_elapsed_seconds
            estimate_basis = "current_session_weighted_rate"
        remaining_seconds = max(0.0, (1.0 - weighted_fraction) / weighted_rate)
    elif historical_weighted_rate is not None:
        remaining_seconds = max(
            0.0, (1.0 - weighted_fraction) / historical_weighted_rate
        )
        estimate_basis = "cumulative_active_weighted_rate"
    if remaining_seconds is not None:
        estimated_completion = now + timedelta(seconds=remaining_seconds)

    state, should_stop = _campaign_state(campaign, cases, supervisor_pid)
    qualifications: dict[str, int] = {}
    for case in cases:
        if case.qualification:
            qualifications[case.qualification] = (
                qualifications.get(case.qualification, 0) + 1
            )

    throughput = None
    if active_elapsed_seconds and active_elapsed_seconds > 0:
        throughput = completed / (active_elapsed_seconds / 3_600)

    payload: dict[str, Any] = {
        "schema_version": 1,
        "campaign": str(campaign),
        "state": state,
        "supervisor_pid": supervisor_pid,
        "updated_utc": now.isoformat(),
        "started_utc": session_started.isoformat() if session_started else None,
        "session_started_utc": (
            session_started.isoformat() if session_started else None
        ),
        "session_elapsed_seconds": session_elapsed_seconds,
        "active_elapsed_before_session_seconds": active_elapsed_before_session,
        "active_elapsed_seconds": active_elapsed_seconds,
        "elapsed_seconds": active_elapsed_seconds,
        "weighted_fraction_at_session_start": weighted_fraction_at_session_start,
        "summary": {
            "total_cases": len(cases),
            "completed_cases": completed,
            "failed_cases": failed,
            "active_cases_detected": active,
            "pending_cases": pending,
            "pilot_chains_complete": pilot,
            "production_chains_complete": production,
            "expected_chains_per_stage": expected_per_stage,
            "chain_step_weighted_fraction": weighted_fraction,
            "throughput_completed_cases_per_hour": throughput,
            "estimated_remaining_seconds": remaining_seconds,
            "estimate_basis": estimate_basis,
            "estimated_completion_utc": (
                estimated_completion.isoformat()
                if estimated_completion is not None
                else None
            ),
            "qualifications": qualifications,
        },
        "cases": [asdict(case) for case in cases],
    }
    return payload, should_stop


def _markdown(payload: dict[str, Any]) -> str:
    summary = payload["summary"]
    total = summary["total_cases"]
    completed = summary["completed_cases"]
    failed = summary["failed_cases"]
    active = summary["active_cases_detected"]
    pending = summary["pending_cases"]
    expected = summary["expected_chains_per_stage"]
    weighted_percent = 100.0 * summary["chain_step_weighted_fraction"]
    throughput = summary["throughput_completed_cases_per_hour"]
    throughput_text = f"{throughput:.2f} cas/h" if throughput is not None else "—"
    qualifications = summary["qualifications"]
    qualified = qualifications.get("qualified", 0)
    not_qualified = qualifications.get("not_qualified", 0)

    cases = [CaseProgress(**case) for case in payload["cases"]]
    active_cases = [case for case in cases if case.status == "active"]
    recent = sorted(
        (case for case in cases if case.status == "completed"),
        key=lambda case: case.updated_utc or "",
        reverse=True,
    )[:10]

    lines = [
        "# Suivi de la campagne MCMC TracerLPM",
        "",
        (
            "> Fichier généré automatiquement à partir des résultats présents "
            "sur disque. Les estimations de durée sont indicatives, car le coût "
            "varie fortement selon les modèles."
        ),
        "",
        "## Vue d’ensemble",
        "",
        "| Indicateur | Valeur |",
        "|---|---:|",
        f"| État | **{payload['state']}** |",
        f"| Cas terminés | **{completed} / {total}** ({100 * completed / total:.1f} %) |",
        f"| Cas en activité détectée | {active} |",
        f"| Cas en attente | {pending} |",
        f"| Cas en échec | **{failed}** |",
        f"| Qualifiés parmi les cas terminés | {qualified} |",
        f"| Non qualifiés parmi les cas terminés | {not_qualified} |",
        (
            f"| Chaînes pilotes terminées | "
            f"{summary['pilot_chains_complete']} / {expected} |"
        ),
        (
            f"| Chaînes de production terminées | "
            f"{summary['production_chains_complete']} / {expected} |"
        ),
        f"| Avancement MCMC pondéré par les pas | **{weighted_percent:.1f} %** |",
        f"| Temps écoulé | {_duration(payload['elapsed_seconds'])} |",
        f"| Débit observé | {throughput_text} |",
        (
            f"| Temps restant estimé | "
            f"{_duration(summary['estimated_remaining_seconds'])} |"
        ),
        (f"| Fin estimée | {_local_time(summary['estimated_completion_utc'])} |"),
        f"| Dernière mise à jour | {_local_time(payload['updated_utc'])} |",
        "",
        "## Cas actuellement visibles comme actifs",
        "",
    ]

    if active_cases:
        lines.extend(
            [
                "| Cas | LPM | Pilotes | Production | Dernière activité |",
                "|---|---|---:|---:|---|",
            ]
        )
        for case in active_cases:
            lines.append(
                f"| `{case.candidate_key}` | {case.lpm_name} | "
                f"{case.pilot_chains_complete}/{CHAINS_PER_STAGE} | "
                f"{case.production_chains_complete}/{CHAINS_PER_STAGE} | "
                f"{_local_time(case.updated_utc)} |"
            )
    else:
        lines.append("Aucun fichier intermédiaire actif détecté pour le moment.")

    lines.extend(["", "## Dix derniers cas terminés", ""])
    if recent:
        lines.extend(
            [
                "| Cas | LPM | Qualification | Terminé vers |",
                "|---|---|---|---|",
            ]
        )
        for case in recent:
            lines.append(
                f"| `{case.candidate_key}` | {case.lpm_name} | "
                f"{case.qualification or '—'} | {_local_time(case.updated_utc)} |"
            )
    else:
        lines.append("Aucun cas terminé pour le moment.")

    lines.extend(
        [
            "",
            "## Lecture des chiffres",
            "",
            (
                "L’avancement pondéré attribue 1 500 pas à chaque chaîne pilote "
                "et 5 000 pas à chaque chaîne de production. Une chaîne en cours "
                "n’est comptée qu’après l’écriture de son résumé JSON."
            ),
            "",
            (
                "Un cas est dit « actif » seulement dès qu’un artefact durable a "
                "été écrit. Le nombre réel de workers occupés peut donc être "
                "supérieur pendant le calcul d’une première chaîne."
            ),
            "",
        ]
    )
    return "\n".join(lines)


def update(campaign: Path, supervisor_pid: int | None) -> bool:
    """Refresh both progress files and return whether monitoring may stop."""
    payload, should_stop = _progress_payload(campaign, supervisor_pid)
    _write_json(campaign / "progress_monitor.json", payload)
    _write_text(campaign / "PROGRESSION.md", _markdown(payload))
    return should_stop


def main() -> None:
    """Monitor legacy-compatibility MCMC progress and refresh its report."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("campaign", type=Path)
    parser.add_argument("--interval", type=float, default=30.0)
    parser.add_argument("--supervisor-pid", type=int)
    parser.add_argument("--once", action="store_true")
    args = parser.parse_args()

    campaign = args.campaign.resolve()
    if not campaign.is_dir():
        parser.error(f"campaign directory does not exist: {campaign}")
    if args.interval <= 0:
        parser.error("--interval must be positive")

    while True:
        should_stop = update(campaign, args.supervisor_pid)
        if args.once or should_stop:
            break
        time.sleep(args.interval)


if __name__ == "__main__":
    main()
