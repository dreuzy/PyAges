# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1
# csv.DictWriter's literal-key generic is narrower than the assembled monitor
# row, whose keys are validated against HISTORY_FIELDS immediately before use.
# pyright: reportArgumentType=false

"""Maintain an independent progress and ETA sheet for a tempered campaign."""

from __future__ import annotations

import argparse
import csv
import json
import math
import os
import re
import subprocess
import time
import traceback
from collections import defaultdict
from collections.abc import Iterable, Mapping, Sequence
from datetime import datetime, timedelta, timezone
from pathlib import Path
from statistics import median
from typing import Any
from zoneinfo import ZoneInfo

PARIS = ZoneInfo("Europe/Paris")
HISTORY_FIELDS = (
    "updated_at_local",
    "stage",
    "pilots_complete",
    "pilots_total",
    "ensembles_complete",
    "ensembles_total",
    "science_cases_complete",
    "science_cases_total",
    "active_failures",
    "remaining_seconds_central",
    "estimated_end_local",
    "estimate_confidence",
)


def _read_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, json.JSONDecodeError):
        return {}
    return value if isinstance(value, dict) else {}


def _atomic_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(text, encoding="utf-8")
    temporary.replace(path)


def _atomic_json(path: Path, payload: Mapping[str, Any]) -> None:
    _atomic_text(
        path,
        json.dumps(payload, indent=2, sort_keys=True, ensure_ascii=False) + "\n",
    )


def _csv_keys(path: Path) -> tuple[str, ...]:
    try:
        with path.open(encoding="utf-8-sig", newline="") as stream:
            return tuple(
                str(row["candidate_key"])
                for row in csv.DictReader(stream)
                if row.get("candidate_key")
            )
    except OSError:
        return ()


def _number(payload: Mapping[str, Any], name: str) -> float | None:
    value = payload.get(name)
    if isinstance(value, (int, float)) and math.isfinite(float(value)):
        return float(value)
    return None


def _percentile(values: Sequence[float], fraction: float) -> float | None:
    clean = sorted(value for value in values if math.isfinite(value) and value >= 0)
    if not clean:
        return None
    position = fraction * (len(clean) - 1)
    lower = math.floor(position)
    upper = math.ceil(position)
    if lower == upper:
        return clean[lower]
    weight = position - lower
    return clean[lower] * (1.0 - weight) + clean[upper] * weight


def _statistics(values: Sequence[float]) -> dict[str, float | int | None]:
    return {
        "count": len(values),
        "q10_seconds": _percentile(values, 0.10),
        "q25_seconds": _percentile(values, 0.25),
        "median_seconds": _percentile(values, 0.50),
        "q75_seconds": _percentile(values, 0.75),
        "q90_seconds": _percentile(values, 0.90),
    }


def _runtime_sum(paths: Iterable[Path]) -> float:
    total = 0.0
    for path in paths:
        value = _number(_read_json(path), "runtime_seconds")
        if value is not None:
            total += value
    return total


def _pilot_runtimes(campaign: Path) -> dict[str, float]:
    runtimes: dict[str, float] = {}
    root = campaign / "reference" / "runs"
    for marker in root.glob("*/pilot/pilot_complete.json"):
        key = marker.parents[1].name
        chain_paths = marker.parent.glob("**/chain_*.json")
        value = _runtime_sum(chain_paths)
        if value > 0:
            runtimes[key] = value
    return runtimes


def _ensemble_runtimes(campaign: Path) -> dict[str, list[float]]:
    runtimes: dict[str, list[float]] = defaultdict(list)
    root = campaign / "tempered" / "runs"
    for summary in root.glob("*/ensemble_*/summary.json"):
        value = _number(_read_json(summary), "runtime_seconds")
        if value is not None:
            runtimes[summary.parents[1].name].append(value)
    return dict(runtimes)


def _result_payloads(campaign: Path) -> dict[str, dict[str, Any]]:
    return {
        result.parent.name: _read_json(result)
        for result in (campaign / "cases").glob("*/result.json")
    }


def _process_alive(pid: object) -> bool:
    if not isinstance(pid, int) or pid <= 0:
        return False
    if os.name == "nt":
        import ctypes

        process_query_limited_information = 0x1000
        handle = ctypes.windll.kernel32.OpenProcess(
            process_query_limited_information, False, pid
        )
        if not handle:
            return False
        ctypes.windll.kernel32.CloseHandle(handle)
        return True
    try:
        os.kill(pid, 0)
    except (OSError, PermissionError, SystemError):
        return False
    return True


def _campaign_start(campaign: Path) -> datetime:
    match = re.search(r"_(\d{8}T\d{6})$", campaign.name)
    if match:
        return datetime.strptime(match.group(1), "%Y%m%dT%H%M%S").replace(tzinfo=PARIS)
    protocol = campaign / "campaign_protocol.json"
    timestamp = (
        protocol.stat().st_mtime if protocol.exists() else campaign.stat().st_mtime
    )
    return datetime.fromtimestamp(timestamp, timezone.utc).astimezone(PARIS)


def _latest_activity(paths: Iterable[Path], fallback: datetime) -> datetime:
    timestamps = [path.stat().st_mtime for path in paths if path.exists()]
    if not timestamps:
        return fallback
    return datetime.fromtimestamp(max(timestamps), timezone.utc).astimezone(PARIS)


def _format_duration(seconds: float | None) -> str:
    if seconds is None or not math.isfinite(seconds):
        return "indisponible"
    seconds = max(0, round(seconds))
    if seconds < 120:
        return f"{seconds} s"
    days, remainder = divmod(seconds, 86400)
    hours, remainder = divmod(remainder, 3600)
    minutes, _ = divmod(remainder, 60)
    parts = []
    if days:
        parts.append(f"{days} j")
    if hours or days:
        parts.append(f"{hours} h")
    parts.append(f"{minutes} min")
    return " ".join(parts)


def _format_datetime(value: datetime | None) -> str:
    return value.astimezone(PARIS).strftime("%d/%m/%Y à %H:%M") if value else "—"


def _estimate_confidence(science_ensembles: int, ratios: int) -> tuple[str, str]:
    if science_ensembles >= 100 and ratios >= 15:
        return "robuste", "les temps couvrent de nombreux cas scientifiques"
    if science_ensembles >= 24 and ratios >= 5:
        return "stabilisée", "plusieurs cas scientifiques complets sont observés"
    if science_ensembles:
        return "préliminaire", "peu d’ensembles scientifiques sont encore terminés"
    return (
        "très préliminaire",
        "la production scientifique n’a pas commencé; les contrôles calibrent le ratio",
    )


def _ratio_bounds(
    ratios: Sequence[float], science_ensembles: int
) -> tuple[float, float, float]:
    central = median(ratios) if ratios else 4.5
    low = _percentile(ratios, 0.10) or central
    high = _percentile(ratios, 0.90) or central
    if science_ensembles == 0:
        return min(low, central * 0.65), central, max(high, central * 1.8)
    if science_ensembles < 24:
        return min(low, central * 0.75), central, max(high, central * 1.5)
    if science_ensembles < 100:
        return min(low, central * 0.85), central, max(high, central * 1.25)
    return low, central, high


def _remaining_compute(
    keys: Sequence[str],
    pilots: Mapping[str, float],
    ensembles: Mapping[str, Sequence[float]],
    pilot_default: float,
    ratio: float,
) -> float:
    total = 0.0
    for key in keys:
        expected = pilots.get(key, pilot_default) * ratio
        total += max(0.0, expected - sum(ensembles.get(key, ())))
    return total


def _collect(campaign: Path) -> dict[str, Any]:
    now = datetime.now(timezone.utc).astimezone(PARIS)
    protocol = _read_json(campaign / "campaign_protocol.json")
    progress = _read_json(campaign / "progress.json")
    supervisor = _read_json(campaign / "supervisor_status.json")
    monitor = _read_json(campaign / "suivi_monitor_status.json")
    science_keys = _csv_keys(campaign / "selection.csv")
    control_keys = tuple(map(str, protocol.get("control_keys", ())))
    all_keys = control_keys + science_keys
    workers = int(protocol.get("workers", 1))
    ensembles_per_case = int(protocol.get("ensembles", 1))
    pilots = _pilot_runtimes(campaign)
    ensembles = _ensemble_runtimes(campaign)
    results = _result_payloads(campaign)
    pilot_values = list(pilots.values())
    ensemble_values = [value for values in ensembles.values() for value in values]
    pilot_stats = _statistics(pilot_values)
    ensemble_stats = _statistics(ensemble_values)
    pilot_median = float(pilot_stats["median_seconds"] or 0.0)
    pilot_low = float(pilot_stats["q10_seconds"] or pilot_median)
    pilot_high = float(pilot_stats["q90_seconds"] or pilot_median)
    ratios = [
        sum(ensembles[key]) / pilots[key]
        for key in results
        if pilots.get(key, 0) > 0 and len(ensembles.get(key, ())) == ensembles_per_case
    ]
    science_set = set(science_keys)
    science_ensemble_count = sum(
        len(values) for key, values in ensembles.items() if key in science_set
    )
    ratio_low, ratio_central, ratio_high = _ratio_bounds(ratios, science_ensemble_count)
    missing_pilots = max(0, len(all_keys) - len(pilots))
    pilot_remaining = (
        missing_pilots * pilot_low,
        missing_pilots * pilot_median,
        missing_pilots * pilot_high,
    )
    production_remaining = (
        _remaining_compute(all_keys, pilots, ensembles, pilot_low, ratio_low),
        _remaining_compute(all_keys, pilots, ensembles, pilot_median, ratio_central),
        _remaining_compute(all_keys, pilots, ensembles, pilot_high, ratio_high),
    )
    post_values = [
        value
        for payload in results.values()
        if (value := _number(payload, "outside_chain_observed_seconds")) is not None
    ]
    post_stats = _statistics(post_values)
    results_remaining = max(0, len(all_keys) - len(results))
    post_remaining = tuple(
        results_remaining * float(post_stats[name] or 0.0)
        for name in ("q10_seconds", "median_seconds", "q90_seconds")
    )
    remaining = tuple(
        pilot_remaining[index] / workers
        + max(production_remaining[index] / workers, post_remaining[index])
        for index in range(3)
    )
    remaining = (
        min(remaining[0], remaining[1]),
        remaining[1],
        max(remaining[1], remaining[2]),
    )
    start = _campaign_start(campaign)
    complete = (campaign / "COMPLETE.marker").is_file()
    stopped = (campaign / "STOP").is_file()
    if complete:
        remaining = (0.0, 0.0, 0.0)
    end_pilot = now + timedelta(seconds=pilot_remaining[1] / workers)
    ends = tuple(now + timedelta(seconds=value) for value in remaining)
    active_failures = len(list((campaign / "failures").glob("*.json")))
    activity_paths = [
        campaign / "progress.json",
        *list((campaign / "reference" / "runs").glob("*/pilot/pilot_complete.json")),
        *list((campaign / "tempered" / "runs").glob("*/ensemble_*/summary.json")),
        *list((campaign / "cases").glob("*/result.json")),
        *list((campaign / "failures").glob("*.json")),
    ]
    last_activity = _latest_activity(activity_paths, start)
    confidence, confidence_reason = _estimate_confidence(
        science_ensemble_count, len(ratios)
    )
    return {
        "updated_at_local": now.isoformat(timespec="seconds"),
        "campaign_start_local": start.isoformat(timespec="seconds"),
        "elapsed_seconds": max(0.0, (now - start).total_seconds()),
        "stage": str(progress.get("stage", "initialisation")),
        "workers": workers,
        "pilots_complete": len(pilots),
        "pilots_total": len(all_keys),
        "ensembles_complete": len(ensemble_values),
        "ensembles_total": len(all_keys) * ensembles_per_case,
        "science_cases_complete": len(science_set.intersection(results)),
        "science_cases_total": len(science_keys),
        "controls_complete": len(set(control_keys).intersection(results)),
        "controls_total": len(control_keys),
        "results_complete": len(results),
        "results_total": len(all_keys),
        "active_failures": active_failures,
        "supervisor_status": str(supervisor.get("status", "inconnu")),
        "supervisor_pid": supervisor.get("pid"),
        "supervisor_alive": _process_alive(supervisor.get("pid")),
        "runner_pid": progress.get("runner_pid"),
        "runner_alive": _process_alive(progress.get("runner_pid")),
        "monitor_status": str(monitor.get("status", "ponctuel")),
        "monitor_pid": monitor.get("pid"),
        "monitor_alive": _process_alive(monitor.get("pid")),
        "automatic_recovery_enabled": bool(monitor.get("recovery_enabled", False)),
        "automatic_restarts": int(monitor.get("recovery_restart_count", 0)),
        "last_scientific_activity_local": last_activity.isoformat(timespec="seconds"),
        "idle_seconds": max(0.0, (now - last_activity).total_seconds()),
        "complete": complete,
        "stopped": stopped,
        "pilot_runtime": pilot_stats,
        "ensemble_runtime": ensemble_stats,
        "postprocess_runtime": post_stats,
        "production_to_pilot_ratios": _statistics(ratios),
        "science_ensembles_observed": science_ensemble_count,
        "pilot_compute_seconds_remaining": {
            "low": pilot_remaining[0],
            "central": pilot_remaining[1],
            "high": pilot_remaining[2],
        },
        "production_compute_seconds_remaining": {
            "low": production_remaining[0],
            "central": production_remaining[1],
            "high": production_remaining[2],
        },
        "remaining_seconds": {
            "low": remaining[0],
            "central": remaining[1],
            "high": remaining[2],
        },
        "estimated_pilots_end_local": end_pilot.isoformat(timespec="seconds"),
        "estimated_end_local": {
            "early": ends[0].isoformat(timespec="seconds"),
            "central": ends[1].isoformat(timespec="seconds"),
            "late": ends[2].isoformat(timespec="seconds"),
        },
        "estimate_confidence": confidence,
        "estimate_confidence_reason": confidence_reason,
    }


def _markdown(snapshot: Mapping[str, Any]) -> str:
    remaining = snapshot["remaining_seconds"]
    estimated_end = snapshot["estimated_end_local"]
    updated = datetime.fromisoformat(str(snapshot["updated_at_local"]))
    last_activity = datetime.fromisoformat(
        str(snapshot["last_scientific_activity_local"])
    )
    pilot_stats = snapshot["pilot_runtime"]
    ensemble_stats = snapshot["ensemble_runtime"]
    post_stats = snapshot["postprocess_runtime"]
    status = "TERMINÉE" if snapshot["complete"] else "EN COURS"
    if snapshot["stopped"] and not snapshot["complete"]:
        status = "ARRÊTÉE"
    lines = [
        "# Fiche de suivi — campagne USGS tempered",
        "",
        f"> **{status}** — mise à jour automatique le "
        f"{_format_datetime(updated)} (Europe/Paris).",
        "",
        "## Progression",
        "",
        "| Indicateur | Terminé | Total | Progression |",
        "|---|---:|---:|---:|",
    ]
    for label, complete_name, total_name in (
        ("Pilotes", "pilots_complete", "pilots_total"),
        ("Ensembles tempered", "ensembles_complete", "ensembles_total"),
        (
            "Cas scientifiques entièrement analysés",
            "science_cases_complete",
            "science_cases_total",
        ),
        ("Contrôles", "controls_complete", "controls_total"),
    ):
        complete = int(snapshot[complete_name])
        total = int(snapshot[total_name])
        percent = 100.0 * complete / total if total else 0.0
        lines.append(f"| {label} | {complete} | {total} | {percent:.1f} % |")
    lines.extend(
        [
            "",
            f"Phase courante : **{snapshot['stage']}**  ",
            f"Temps écoulé depuis la création : **{_format_duration(float(snapshot['elapsed_seconds']))}**  ",
            f"Calcul parallèle : **{snapshot['workers']} processus**  ",
            f"Échecs techniques actifs : **{snapshot['active_failures']}**",
            "",
            "## Estimation de fin",
            "",
            f"- Fin centrale estimée : **{_format_datetime(datetime.fromisoformat(str(estimated_end['central'])))}**.",
            f"- Fourchette actuelle : **{_format_datetime(datetime.fromisoformat(str(estimated_end['early'])))}** à **{_format_datetime(datetime.fromisoformat(str(estimated_end['late'])))}**.",
            f"- Temps restant central : **{_format_duration(float(remaining['central']))}** "
            f"(fourchette {_format_duration(float(remaining['low']))} à {_format_duration(float(remaining['high']))}).",
            f"- Fin estimée des pilotes : **{_format_datetime(datetime.fromisoformat(str(snapshot['estimated_pilots_end_local'])))}**.",
            f"- Confiance : **{snapshot['estimate_confidence']}** — {snapshot['estimate_confidence_reason']}.",
            "",
            "L’estimation est recalculée avec les durées réellement observées. "
            "Elle se resserrera après les premiers ensembles des cas scientifiques; "
            "la fourchette est volontairement large tant que seuls les contrôles "
            "renseignent la production tempered.",
            "",
            "## Durées observées",
            "",
            "| Opération | Observations | Médiane | Intervalle observé P10–P90 |",
            "|---|---:|---:|---:|",
            f"| Pilote complet d’un cas | {pilot_stats['count']} | "
            f"{_format_duration(pilot_stats['median_seconds'])} | "
            f"{_format_duration(pilot_stats['q10_seconds'])} – {_format_duration(pilot_stats['q90_seconds'])} |",
            f"| Ensemble tempered | {ensemble_stats['count']} | "
            f"{_format_duration(ensemble_stats['median_seconds'])} | "
            f"{_format_duration(ensemble_stats['q10_seconds'])} – {_format_duration(ensemble_stats['q90_seconds'])} |",
            f"| Post-traitement d’un cas | {post_stats['count']} | "
            f"{_format_duration(post_stats['median_seconds'])} | "
            f"{_format_duration(post_stats['q10_seconds'])} – {_format_duration(post_stats['q90_seconds'])} |",
            "",
            "## Santé technique",
            "",
            f"- Superviseur : **{snapshot['supervisor_status']}**, "
            f"PID `{snapshot['supervisor_pid']}`, vivant : **{snapshot['supervisor_alive']}**.",
            f"- Calculateur : PID `{snapshot['runner_pid']}`, vivant : **{snapshot['runner_alive']}**.",
            f"- Suivi automatique : **{snapshot['monitor_status']}**, "
            f"PID `{snapshot['monitor_pid']}`, vivant : **{snapshot['monitor_alive']}**, "
            f"relance automatique : **{snapshot['automatic_recovery_enabled']}** "
            f"({snapshot['automatic_restarts']} relance).",
            f"- Dernière activité scientifique : **{_format_datetime(last_activity)}** "
            f"(il y a {_format_duration(float(snapshot['idle_seconds']))}).",
            "",
            "## Méthode d’estimation",
            "",
            "Le temps restant additionne les pilotes manquants répartis sur les "
            "processus et le plus grand des deux postes suivants : production "
            "tempered parallèle ou post-traitements séquentiels. Le coût de production "
            "est projeté cas par cas à partir de son pilote et du ratio production/pilote "
            "des cas déjà terminés. Les bornes P10–P90 sont élargies lorsque "
            "l’échantillon est encore faible. Les tâches déjà lancées mais non encore "
            "écrites restent comptées dans le travail résiduel.",
            "",
            "Historique machine : `SUIVI_HISTORIQUE.csv`. Détail calculable : "
            "`suivi.json`. Cette fiche est indépendante du protocole scientifique et "
            "ne modifie aucun résultat de la campagne.",
            "",
        ]
    )
    return "\n".join(lines)


def _append_history(campaign: Path, snapshot: Mapping[str, Any]) -> None:
    path = campaign / "SUIVI_HISTORIQUE.csv"
    previous: dict[str, str] = {}
    try:
        with path.open(encoding="utf-8-sig", newline="") as stream:
            rows = list(csv.DictReader(stream))
            if rows:
                previous = rows[-1]
    except OSError:
        pass
    row = {
        "updated_at_local": snapshot["updated_at_local"],
        "stage": snapshot["stage"],
        "pilots_complete": snapshot["pilots_complete"],
        "pilots_total": snapshot["pilots_total"],
        "ensembles_complete": snapshot["ensembles_complete"],
        "ensembles_total": snapshot["ensembles_total"],
        "science_cases_complete": snapshot["science_cases_complete"],
        "science_cases_total": snapshot["science_cases_total"],
        "active_failures": snapshot["active_failures"],
        "remaining_seconds_central": round(
            float(snapshot["remaining_seconds"]["central"]), 3
        ),
        "estimated_end_local": snapshot["estimated_end_local"]["central"],
        "estimate_confidence": snapshot["estimate_confidence"],
    }
    progress_names = (
        "stage",
        "pilots_complete",
        "ensembles_complete",
        "science_cases_complete",
        "active_failures",
    )
    if previous and all(
        str(row[name]) == previous.get(name) for name in progress_names
    ):
        previous_time = datetime.fromisoformat(previous["updated_at_local"])
        current_time = datetime.fromisoformat(str(row["updated_at_local"]))
        if current_time - previous_time < timedelta(minutes=15):
            return
    write_header = not path.exists()
    with path.open("a", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=HISTORY_FIELDS)
        if write_header:
            writer.writeheader()
        writer.writerow(row)


def _refresh(campaign: Path) -> dict[str, Any]:
    snapshot = _collect(campaign)
    _atomic_json(campaign / "suivi.json", snapshot)
    _atomic_text(campaign / "FICHE_SUIVI.md", _markdown(snapshot))
    _append_history(campaign, snapshot)
    return snapshot


def _launch_recovery(campaign: Path) -> int | None:
    command = _read_json(campaign / "supervisor_status.json").get("command")
    if not isinstance(command, list) or not all(
        isinstance(item, str) for item in command
    ):
        return None
    environment = os.environ.copy()
    for name in (
        "OMP_NUM_THREADS",
        "OPENBLAS_NUM_THREADS",
        "MKL_NUM_THREADS",
        "NUMEXPR_NUM_THREADS",
    ):
        environment[name] = "1"
    runner = Path(command[1])
    log_path = campaign / "logs" / "campaign.log"
    with log_path.open("a", encoding="utf-8") as log:
        timestamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
        log.write(f"\n[{timestamp}] suivi monitor: automatic runner recovery\n")
    with log_path.open("ab", buffering=0) as log:
        process = subprocess.Popen(
            command,
            cwd=runner.resolve().parents[2],
            env=environment,
            stdout=log,
            stderr=subprocess.STDOUT,
            creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0,
        )
    return process.pid


def _monitor(campaign: Path, interval: float, recover: bool) -> int:
    status_path = campaign / "suivi_monitor_status.json"
    existing = _read_json(status_path)
    if _process_alive(existing.get("pid")) and existing.get("pid") != os.getpid():
        return 3
    restart_count = int(existing.get("recovery_restart_count", 0))
    recovery_runner_pid: int | None = None
    while True:
        try:
            _atomic_json(
                status_path,
                {
                    "pid": os.getpid(),
                    "status": "running",
                    "interval_seconds": interval,
                    "recovery_enabled": recover,
                    "recovery_restart_count": restart_count,
                },
            )
            snapshot = _refresh(campaign)
            needs_recovery = (
                recover
                and not snapshot["runner_alive"]
                and not snapshot["supervisor_alive"]
                and not _process_alive(recovery_runner_pid)
            )
            if needs_recovery:
                recovery_runner_pid = _launch_recovery(campaign)
                if recovery_runner_pid is None:
                    raise RuntimeError("recovery command is unavailable")
                restart_count += 1
            _atomic_json(
                status_path,
                {
                    "pid": os.getpid(),
                    "status": "running",
                    "interval_seconds": interval,
                    "last_refresh_local": snapshot["updated_at_local"],
                    "recovery_enabled": recover,
                    "recovery_restart_count": restart_count,
                    "recovery_runner_pid": recovery_runner_pid,
                },
            )
            if snapshot["complete"] or snapshot["stopped"]:
                final_status = "complete" if snapshot["complete"] else "stopped"
                _atomic_json(
                    status_path,
                    {
                        "pid": os.getpid(),
                        "status": final_status,
                        "last_refresh_local": snapshot["updated_at_local"],
                        "recovery_enabled": recover,
                        "recovery_restart_count": restart_count,
                    },
                )
                return 0
        except BaseException as error:  # the monitor must survive transient I/O
            _atomic_json(
                status_path,
                {
                    "pid": os.getpid(),
                    "status": "recovering_after_error",
                    "last_error": f"{type(error).__name__}: {error}",
                    "traceback": traceback.format_exc(),
                    "recovery_enabled": recover,
                    "recovery_restart_count": restart_count,
                    "updated_at_utc": datetime.now(timezone.utc).isoformat(
                        timespec="seconds"
                    ),
                },
            )
        time.sleep(interval)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--campaign", type=Path, required=True)
    parser.add_argument("--interval", type=float, default=60.0)
    parser.add_argument("--once", action="store_true")
    parser.add_argument("--recover", action="store_true")
    args = parser.parse_args(argv)
    campaign = args.campaign.resolve()
    if not (campaign / "campaign_protocol.json").is_file():
        parser.error(f"not a campaign directory: {campaign}")
    if args.once:
        _refresh(campaign)
        return 0
    return _monitor(campaign, max(10.0, args.interval), args.recover)


if __name__ == "__main__":
    raise SystemExit(main())
