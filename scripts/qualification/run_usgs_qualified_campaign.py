# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Run the complete, registered USGS posterior-qualification workflow.

The lower-level USGS runners intentionally keep the ordinary-MH campaign, the
common tempering protocol, and each diagnostic-guided recovery campaign
separate.  This orchestrator is the single resumable entry point that can run
the 1,138-case ordinary campaign, build its audit, apply the registered rescue
stages in order, skip cases already qualified by an earlier stage, and launch
the one registered warm restart when required.  It refuses to report success
unless all 705 standard-posterior cases meet the USGS 1.10/100/100 gates.

The workflow is specific to the frozen USGS article cohort.  It does not infer
new per-case tuning for an unrelated dataset.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import subprocess
import sys
import time
from collections import Counter
from dataclasses import asdict
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Callable, Mapping, Sequence

from scripts.article.usgs.run import BURN_IN as STANDARD_BURN_IN
from scripts.article.usgs.run import CHAINS as STANDARD_CHAINS
from scripts.article.usgs.run import PILOT_STEPS as STANDARD_PILOT_STEPS
from scripts.article.usgs.run import PRODUCTION_STEPS as STANDARD_PRODUCTION_STEPS
from scripts.article.usgs.run import PROPOSAL_REDUCTION as STANDARD_PROPOSAL_REDUCTION
from scripts.article.usgs.run import THINNING as STANDARD_THINNING
from scripts.qualification.run_usgs_tempered_campaign import (
    RECOVERED_CONTROL_KEYS,
    CampaignConfig,
)
from scripts.qualification.run_usgs_tempered_ess_extension import PLAN_SETS
from scripts.qualification.run_usgs_tempered_warm_extension import (
    BURN_IN as WARM_BURN_IN,
)
from scripts.qualification.run_usgs_tempered_warm_extension import (
    MAX_STAGES as WARM_MAX_STAGES,
)
from scripts.qualification.run_usgs_tempered_warm_extension import (
    MAX_TEMPERATURE as WARM_MAX_TEMPERATURE,
)
from scripts.qualification.run_usgs_tempered_warm_extension import (
    STAGE_SAMPLES as WARM_STAGE_SAMPLES,
)
from scripts.qualification.run_usgs_tempered_warm_extension import (
    TEMPERATURES as WARM_TEMPERATURES,
)

ROOT = Path(__file__).resolve().parents[2]
EXPECTED_STANDARD_CASES = 1138
EXPECTED_TARGET_CASES = 705
EXPECTED_BASELINE_QUALIFIED = 470
EXPECTED_INITIAL_UNQUALIFIED = 235
WARM_KEY = "HPAQPAS1-71__L1163"
EXPECTED_STANDARD_MCMC_FAILURES = {"CVALPAS1-05__L1085"}
FORMAT_VERSION = 1
QUALIFICATION_GATES = {
    "max_rhat": 1.10,
    "min_bulk_ess": 100.0,
    "min_tail_ess": 100.0,
}
EXTENSION_SEQUENCE = (
    "ess_extension",
    "priority_a",
    "recovery_likely",
    "recovery_pilot",
    "recovery_accessible",
    "recovery_promoted",
    "recovery_hard",
)
STAGE_DIRECTORIES = {
    "common_tempering": "00_common_tempering",
    "common_qualified": "05_common_qualified",
    "ess_extension": "10_ess_extension",
    "priority_a": "20_priority_a",
    "recovery_likely": "30_recovery_likely",
    "recovery_pilot": "40_recovery_pilot",
    "recovery_accessible": "50_recovery_accessible",
    "recovery_promoted": "60_recovery_promoted",
    "recovery_hard": "70_recovery_hard",
    "warm_hpaqp71": "80_warm_hpaqp71",
}


def _utc_now() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")


def _atomic_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(f"{path.name}.{id(path)}.tmp")
    temporary.write_text(text, encoding="utf-8")
    temporary.replace(path)


def _atomic_json(path: Path, payload: Mapping[str, Any]) -> None:
    _atomic_text(
        path,
        json.dumps(payload, indent=2, sort_keys=True, ensure_ascii=False) + "\n",
    )


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest().upper()


def _bool(value: object) -> bool:
    if isinstance(value, bool):
        return value
    return str(value).strip().lower() == "true"


def _float(value: object) -> float | None:
    if value in (None, ""):
        return None
    if not isinstance(value, (int, float, str)):
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def _atomic_csv(path: Path, rows: Sequence[Mapping[str, Any]]) -> None:
    if not rows:
        raise ValueError(f"cannot write an empty CSV: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(f"{path.name}.{id(path)}.tmp")
    with temporary.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    temporary.replace(path)


def _included_registry_rows(source: Path) -> list[dict[str, str]]:
    registry = source / "case_registry.csv"
    if not registry.is_file():
        raise FileNotFoundError(registry)
    rows = [
        row
        for row in _read_csv(registry)
        if row.get("campaign_status") == "included_full_campaign"
    ]
    keys = [row.get("candidate_key", "") for row in rows]
    if len(rows) != EXPECTED_STANDARD_CASES or len(set(keys)) != len(rows):
        raise ValueError(
            "standard USGS campaign drift: expected "
            f"{EXPECTED_STANDARD_CASES} unique included cases, found {len(rows)}"
        )
    return rows


def _standard_complete(source: Path) -> bool:
    """Return whether the full ordinary-MH campaign has its terminal contract."""
    execution_path = source / "run_execution.json"
    if not execution_path.is_file():
        return False
    execution = json.loads(execution_path.read_text(encoding="utf-8"))
    if not (
        execution.get("status") == "complete"
        and execution.get("stage") == "all"
        and int(execution.get("selected_cases", -1)) == EXPECTED_STANDARD_CASES
    ):
        return False
    try:
        rows = _included_registry_rows(source)
    except (FileNotFoundError, ValueError):
        return False
    for row in rows:
        key = row["candidate_key"]
        result_root = source / "results" / key
        if not (result_root / "direct" / "result.json").is_file():
            return False
        analysis = result_root / "analysis" / "result.json"
        failure = source / "failures" / f"{key}__mcmc.json"
        if not analysis.is_file() and not (
            key in EXPECTED_STANDARD_MCMC_FAILURES and failure.is_file()
        ):
            return False
    return True


def _archive_retryable_standard_failures(source: Path) -> None:
    """Archive non-registered failures so the standard runner can retry them."""
    history = source / "failures" / "orchestrator_retry_history"
    stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    counter = 0
    for row in _included_registry_rows(source):
        key = row["candidate_key"]
        for stage, result in (
            ("direct", source / "results" / key / "direct" / "result.json"),
            ("mcmc", source / "results" / key / "analysis" / "result.json"),
        ):
            failure = source / "failures" / f"{key}__{stage}.json"
            registered = stage == "mcmc" and key in EXPECTED_STANDARD_MCMC_FAILURES
            if result.is_file() or registered or not failure.is_file():
                continue
            history.mkdir(parents=True, exist_ok=True)
            counter += 1
            archived = history / f"{failure.stem}__retry_{stamp}_{counter:03d}.json"
            while archived.exists():
                counter += 1
                archived = history / f"{failure.stem}__retry_{stamp}_{counter:03d}.json"
            failure.replace(archived)


def _mechanistic_class(
    *, direct_equivalent: bool, analysis: Mapping[str, Any] | None
) -> str:
    if analysis is None:
        return "H_mcmc_failure"
    if not direct_equivalent:
        return "A_forward_non_equivalent"
    qualified = analysis.get("mcmc_qualification_status") == "qualified"
    acceptance = _float(analysis.get("acceptance_rate_mean"))
    bulk = _float(analysis.get("min_bulk_ess"))
    boundary = _bool(analysis.get("boundary_contact"))
    if not qualified and (
        (acceptance is not None and acceptance <= 0.001)
        or (bulk is not None and bulk <= 7.0)
    ):
        return "G_frozen_sampler"
    if not qualified:
        return "F_boundary_or_multibasin" if boundary else "I_nonconverged_interior"
    correlation = _float(analysis.get("maximum_absolute_posterior_correlation"))
    if boundary or (correlation is not None and correlation >= 0.90):
        return "C_qualified_weak_identification"
    return "B_conditional_concordance_or_control"


def _build_standard_audit(source: Path, destination: Path) -> None:
    """Build the compact audit consumed by every qualification stage."""
    if not _standard_complete(source):
        raise ValueError("ordinary-MH campaign is not complete")
    output: list[dict[str, Any]] = []
    for priority, registry in enumerate(_included_registry_rows(source), start=1):
        key = registry["candidate_key"]
        result_root = source / "results" / key
        direct = json.loads(
            (result_root / "direct" / "result.json").read_text(encoding="utf-8")
        )
        protocol_path = result_root / "protocol.json"
        if not protocol_path.is_file():
            raise FileNotFoundError(protocol_path)
        protocol = json.loads(protocol_path.read_text(encoding="utf-8"))
        analysis_path = result_root / "analysis" / "result.json"
        analysis = (
            json.loads(analysis_path.read_text(encoding="utf-8"))
            if analysis_path.is_file()
            else None
        )
        failure_path = source / "failures" / f"{key}__mcmc.json"
        failure = (
            json.loads(failure_path.read_text(encoding="utf-8"))
            if failure_path.is_file() and analysis is None
            else {}
        )
        equivalent = _bool(direct["forward_equivalence_0p25_sigma"])
        qualified = bool(
            analysis is not None
            and analysis.get("mcmc_qualification_status") == "qualified"
        )
        output.append(
            {
                "cohort": "portable_standard_1138",
                "candidate_key": key,
                "mcmc_priority": priority,
                "lpm_name": registry.get("lpm_name", ""),
                "study_area": registry.get("study_area", ""),
                "input_variant": direct.get("input_variant", ""),
                "direct_equivalent": equivalent,
                "direct_rms_sigma": direct.get("pyages_minus_archived_rms_sigma", ""),
                "published_l1_percent": direct.get("published_pyages_scores", {}).get(
                    "relative_l1_percent", ""
                ),
                "mcmc_status": (
                    analysis.get("mcmc_qualification_status", "not_qualified")
                    if analysis is not None
                    else "failed"
                ),
                "qualified_usgs": qualified,
                "comparison_scope": (
                    analysis.get("comparison_scope", "") if analysis is not None else ""
                ),
                "max_rhat": analysis.get("max_rhat", "") if analysis else "",
                "min_bulk_ess": (analysis.get("min_bulk_ess", "") if analysis else ""),
                "min_tail_ess": (analysis.get("min_tail_ess", "") if analysis else ""),
                "acceptance_mean": (
                    analysis.get("acceptance_rate_mean", "") if analysis else ""
                ),
                "minimum_l1_percent": (
                    analysis.get("minimum_relative_l1_percent", "") if analysis else ""
                ),
                "boundary_contact": (
                    analysis.get("boundary_contact", "") if analysis else ""
                ),
                "mcmc_failed": analysis is None,
                "failure_type": failure.get("error_type", ""),
                "failure_message": failure.get("error", ""),
                "n_free_parameters": len(protocol["free_parameters"]),
                "free_parameters": json.dumps(protocol["free_parameters"]),
                "parameter_ranges": json.dumps(
                    protocol["parameter_ranges"], sort_keys=True
                ),
                "max_abs_posterior_correlation": (
                    analysis.get("maximum_absolute_posterior_correlation", "")
                    if analysis
                    else ""
                ),
                "mechanistic_class": _mechanistic_class(
                    direct_equivalent=equivalent, analysis=analysis
                ),
            }
        )
    _atomic_csv(destination, output)


def _target_audit_rows(audit: Path) -> dict[str, dict[str, str]]:
    rows = _read_csv(audit)
    required = {
        "candidate_key",
        "direct_equivalent",
        "n_free_parameters",
        "mcmc_status",
        "max_rhat",
        "min_bulk_ess",
        "min_tail_ess",
    }
    missing = required.difference(rows[0] if rows else {})
    if missing:
        raise ValueError(f"audit is missing columns: {sorted(missing)!r}")
    selected = {
        row["candidate_key"]: row
        for row in rows
        if _bool(row["direct_equivalent"])
        and int(row["n_free_parameters"]) in (1, 2, 3)
    }
    if len(selected) != EXPECTED_TARGET_CASES:
        raise ValueError(
            "USGS posterior cohort drift: expected "
            f"{EXPECTED_TARGET_CASES}, found {len(selected)}"
        )
    baseline = sum(row["mcmc_status"] == "qualified" for row in selected.values())
    if baseline != EXPECTED_BASELINE_QUALIFIED:
        raise ValueError(
            "ordinary-MH qualification drift: expected "
            f"{EXPECTED_BASELINE_QUALIFIED}, found {baseline}"
        )
    inconsistent = sorted(
        key
        for key, row in selected.items()
        if row["mcmc_status"] == "qualified" and not _passes_gates(row)
    )
    if inconsistent:
        raise ValueError(
            "ordinary-MH qualified rows fail the registered 1.10/100/100 gates: "
            f"{inconsistent[:10]!r}"
        )
    return selected


def _validate_recent_recoveries(
    target: Mapping[str, Mapping[str, str]], recent_mh: Path
) -> None:
    rows = _read_csv(recent_mh)
    required = {"candidate_key", "qualified_usgs"}
    missing = required.difference(rows[0] if rows else {})
    if missing:
        raise ValueError(f"recent-MH summary is missing columns: {sorted(missing)!r}")
    initially_unqualified = {
        key for key, row in target.items() if row["mcmc_status"] != "qualified"
    }
    recovered = {
        row["candidate_key"]
        for row in rows
        if row["candidate_key"] in initially_unqualified
        and _bool(row["qualified_usgs"])
    }
    expected = set(RECOVERED_CONTROL_KEYS)
    if recovered != expected:
        raise ValueError(
            "recent-MH recovered-control drift: expected "
            f"{sorted(expected)!r}, found {sorted(recovered)!r}"
        )


def _common_controls(
    source: Path, audit: Path, recent_mh: Path, output: Path
) -> dict[str, Any]:
    config = CampaignConfig(
        source=source,
        audit=audit,
        recent_mh=recent_mh,
        output=output,
    )
    return {
        "ensembles": config.ensembles,
        "temperatures": config.temperatures,
        "samples_per_ensemble": config.samples,
        "burn_in": config.burn_in,
        "max_temperature": config.max_temperature,
        "pilot_steps": config.pilot_steps,
        "pilot_reduction": config.pilot_reduction,
        "retries_per_run": config.retries_per_run,
    }


def _plan_payload(plan_set: str) -> list[dict[str, Any]]:
    return [
        {"plan_set": plan_set, **asdict(plan), "stages": list(plan.stages)}
        for plan in PLAN_SETS[plan_set]
    ]


def _registered_routes(
    target: Mapping[str, Mapping[str, str]], common: Mapping[str, Any]
) -> dict[str, Any]:
    initial = {key for key, row in target.items() if row["mcmc_status"] != "qualified"}
    if len(initial) != EXPECTED_INITIAL_UNQUALIFIED:
        raise ValueError(
            "initial unqualified population drift: expected "
            f"{EXPECTED_INITIAL_UNQUALIFIED}, found {len(initial)}"
        )
    routes: dict[str, list[dict[str, Any]]] = {
        key: [{"stage": "common_tempering", **common}] for key in sorted(initial)
    }
    planned_keys: set[str] = set()
    for plan_set in EXTENSION_SEQUENCE:
        for plan in PLAN_SETS[plan_set]:
            if plan.key not in initial:
                raise ValueError(
                    f"registered {plan_set} case is outside the cohort: {plan.key}"
                )
            planned_keys.add(plan.key)
            routes[plan.key].append(
                {
                    "stage": plan_set,
                    "strategy": plan.strategy,
                    "samples_per_temperature": list(plan.stages),
                    "temperatures": plan.temperatures,
                    "max_temperature": plan.max_temperature,
                    "proposal_multiplier": plan.proposal_multiplier,
                    "objective_window": plan.objective_window,
                    "qualification_required": plan.qualification_required,
                    "terminal_unqualified_status": plan.non_qualified_final_status,
                }
            )
    if len(planned_keys) != 63:
        raise ValueError(
            f"registered targeted-plan drift: expected 63 cases, found {len(planned_keys)}"
        )
    routes[WARM_KEY].append(
        {
            "stage": "warm_hpaqp71",
            "strategy": "terminal_tempered_state_warm_restart",
            "temperatures": WARM_TEMPERATURES,
            "max_temperature": WARM_MAX_TEMPERATURE,
            "samples_per_stage": WARM_STAGE_SAMPLES,
            "maximum_stages": WARM_MAX_STAGES,
            "stage_burn_in": WARM_BURN_IN,
        }
    )
    return {
        "format_version": FORMAT_VERSION,
        "purpose": "registered escalation routes for initially unqualified USGS cases",
        "case_count": len(routes),
        "targeted_plan_case_count": len(planned_keys),
        "routes": routes,
    }


def _protocol(
    *,
    source: Path,
    audit: Path,
    recent_mh: Path,
    output: Path,
    workers: int,
    run_standard: bool,
) -> dict[str, Any]:
    common = _common_controls(source, audit, recent_mh, output)
    return {
        "format_version": FORMAT_VERSION,
        "purpose": "complete registered USGS posterior qualification",
        "created_at_utc": _utc_now(),
        "inputs": {
            "source": str(source),
            "audit": str(audit),
            "audit_sha256": _sha256(audit),
            "audit_origin": "generated_standard_campaign"
            if run_standard
            else "provided",
            "recent_mh": str(recent_mh),
            "recent_mh_sha256": _sha256(recent_mh),
        },
        "workers": workers,
        "expected": {
            "target_cases": EXPECTED_TARGET_CASES,
            "ordinary_qualified": EXPECTED_BASELINE_QUALIFIED,
            "initially_unqualified": EXPECTED_INITIAL_UNQUALIFIED,
            "final_qualified": EXPECTED_TARGET_CASES,
        },
        "qualification_gates": QUALIFICATION_GATES,
        "ordinary_mh": {
            "run_by_orchestrator": run_standard,
            "expected_cases": EXPECTED_STANDARD_CASES,
            "expected_registered_failure_keys": sorted(EXPECTED_STANDARD_MCMC_FAILURES),
            "command": "python -m scripts.article.usgs run",
            "chains": STANDARD_CHAINS,
            "pilot_steps_excluded": STANDARD_PILOT_STEPS,
            "production_steps": STANDARD_PRODUCTION_STEPS,
            "burn_in": STANDARD_BURN_IN,
            "thinning": STANDARD_THINNING,
            "proposal_multiplier": (f"{STANDARD_PROPOSAL_REDUCTION} * 2.38/sqrt(d)"),
            "starts": "published point plus five deterministic Halton interior points",
        },
        "common_tempering": common,
        "extension_sequence": list(EXTENSION_SEQUENCE),
        "plans": {plan_set: _plan_payload(plan_set) for plan_set in EXTENSION_SEQUENCE},
        "warm_restart": {
            "candidate_key": WARM_KEY,
            "temperatures": WARM_TEMPERATURES,
            "max_temperature": WARM_MAX_TEMPERATURE,
            "stage_samples": WARM_STAGE_SAMPLES,
            "maximum_stages": WARM_MAX_STAGES,
            "burn_in": WARM_BURN_IN,
        },
    }


def _write_or_validate_protocol(output: Path, protocol: Mapping[str, Any]) -> None:
    path = output / "orchestrator_protocol.json"
    if not path.is_file():
        _atomic_json(path, protocol)
        return
    existing = json.loads(path.read_text(encoding="utf-8"))
    existing.pop("created_at_utc", None)
    expected = dict(protocol)
    expected.pop("created_at_utc", None)
    if existing != expected:
        raise ValueError(f"incompatible existing orchestrator protocol: {path}")


def _validate_existing_baseline_mode(output: Path, run_standard: bool) -> None:
    path = output / "orchestrator_protocol.json"
    if not path.is_file():
        return
    protocol = json.loads(path.read_text(encoding="utf-8"))
    ordinary = protocol.get("ordinary_mh", {})
    existing_mode = ordinary.get("run_by_orchestrator")
    if existing_mode is not run_standard:
        raise ValueError(
            "existing orchestrator output uses a different ordinary-MH baseline mode: "
            f"{path}"
        )


def _common_complete(root: Path) -> bool:
    if not (root / "COMPLETE.marker").is_file():
        return False
    progress_path = root / "progress.json"
    if not progress_path.is_file():
        return False
    progress = json.loads(progress_path.read_text(encoding="utf-8"))
    return (
        progress.get("stage") == "complete"
        and int(progress.get("science_cases_complete", -1)) == 233
        and int(progress.get("active_failures", -1)) == 0
    )


def _extension_complete(root: Path) -> bool:
    if not (root / "COMPLETE.marker").is_file():
        return False
    progress_path = root / "progress.json"
    if not progress_path.is_file():
        return False
    progress = json.loads(progress_path.read_text(encoding="utf-8"))
    return progress.get("phase") == "complete" and isinstance(
        progress.get("cases"), dict
    )


def _warm_complete(root: Path) -> bool:
    if not (root / "COMPLETE.marker").is_file():
        return False
    summary_path = root / "final_summary.json"
    if not summary_path.is_file():
        return False
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    return summary.get("status") in {"qualified", "budget_exhausted_unqualified"}


def _qualified_from_extension(root: Path) -> set[str]:
    if not _extension_complete(root):
        return set()
    progress = json.loads((root / "progress.json").read_text(encoding="utf-8"))
    return {
        str(key)
        for key, value in progress["cases"].items()
        if isinstance(value, dict) and _bool(value.get("qualified_usgs"))
    }


def _materialize_common_qualified_root(common_root: Path, destination: Path) -> None:
    cases: dict[str, dict[str, Any]] = {}
    for result_path in sorted((common_root / "cases").glob("*/result.json")):
        record = json.loads(result_path.read_text(encoding="utf-8"))
        if _bool(record.get("qualified_usgs")) and _passes_gates(record):
            key = str(record.get("candidate_key", result_path.parent.name))
            cases[key] = {
                "qualified_usgs": True,
                "max_rhat": _float(record.get("max_rhat")),
                "min_bulk_ess": _float(record.get("min_bulk_ess")),
                "min_tail_ess": _float(record.get("min_tail_ess")),
            }
    destination.mkdir(parents=True, exist_ok=True)
    _atomic_json(
        destination / "progress.json",
        {
            "format_version": FORMAT_VERSION,
            "phase": "complete",
            "source": str(common_root.resolve()),
            "cases": cases,
        },
    )
    _atomic_text(destination / "COMPLETE.marker", "status=complete\n")


def _update_progress(
    output: Path,
    state: dict[str, Any],
    *,
    phase: str,
    active_stage: str | None,
) -> None:
    state.update(
        {
            "format_version": FORMAT_VERSION,
            "updated_at_utc": _utc_now(),
            "phase": phase,
            "active_stage": active_stage,
        }
    )
    _atomic_json(output / "progress.json", state)


def _run_command(
    *,
    stage: str,
    command: Sequence[str],
    output: Path,
    state: dict[str, Any],
    complete: Callable[[], bool],
    retries: int,
    before_attempt: Callable[[], None] | None = None,
) -> None:
    stages = state.setdefault("stages", {})
    if complete():
        stages[stage] = {"status": "reused", "completed_at_utc": _utc_now()}
        _update_progress(output, state, phase="running", active_stage=stage)
        return
    log_path = output / "logs" / f"{stage}.log"
    log_path.parent.mkdir(parents=True, exist_ok=True)
    for attempt in range(1, retries + 1):
        if before_attempt is not None:
            before_attempt()
        stages[stage] = {
            "status": "running",
            "attempt": attempt,
            "command": list(command),
            "started_at_utc": _utc_now(),
        }
        _update_progress(output, state, phase="running", active_stage=stage)
        with log_path.open("a", encoding="utf-8") as log:
            log.write(
                f"\n[{_utc_now()}] attempt {attempt}/{retries}: "
                + subprocess.list2cmdline(command)
                + "\n"
            )
            log.flush()
            completed = subprocess.run(
                list(command),
                cwd=ROOT,
                stdout=log,
                stderr=subprocess.STDOUT,
                check=False,
            )
            log.write(f"[{_utc_now()}] exit code {completed.returncode}\n")
        if complete():
            stages[stage] = {
                "status": "complete",
                "attempt": attempt,
                "exit_code": completed.returncode,
                "completed_at_utc": _utc_now(),
            }
            _update_progress(output, state, phase="running", active_stage=stage)
            return
        stages[stage] = {
            "status": "retry_required",
            "attempt": attempt,
            "exit_code": completed.returncode,
            "updated_at_utc": _utc_now(),
        }
        _update_progress(output, state, phase="running", active_stage=stage)
        if attempt < retries:
            time.sleep(min(10, attempt * 2))
    raise RuntimeError(
        f"stage {stage!r} did not produce its complete contract after {retries} attempts; "
        f"see {log_path}"
    )


def _passes_gates(record: Mapping[str, Any]) -> bool:
    rhat = _float(record.get("max_rhat"))
    bulk = _float(record.get("min_bulk_ess"))
    tail = _float(record.get("min_tail_ess"))
    return bool(
        rhat is not None
        and bulk is not None
        and tail is not None
        and rhat <= QUALIFICATION_GATES["max_rhat"]
        and bulk >= QUALIFICATION_GATES["min_bulk_ess"]
        and tail >= QUALIFICATION_GATES["min_tail_ess"]
    )


def _evidence(
    source: str, record: Mapping[str, Any]
) -> dict[str, str | float | bool | None]:
    return {
        "qualification_source": source,
        "qualified": True,
        "max_rhat": _float(record.get("max_rhat")),
        "min_bulk_ess": _float(record.get("min_bulk_ess")),
        "min_tail_ess": _float(record.get("min_tail_ess")),
    }


def _collect_final_evidence(  # noqa: C901 - merges each registered evidence layer
    *,
    target: Mapping[str, Mapping[str, str]],
    recent_mh: Path,
    common_root: Path,
    extension_roots: Mapping[str, Path],
    warm_root: Path,
) -> dict[str, dict[str, str | float | bool | None]]:
    evidence: dict[str, dict[str, str | float | bool | None]] = {}
    for key, row in target.items():
        if row["mcmc_status"] == "qualified" and _passes_gates(row):
            evidence[key] = _evidence("ordinary_mh", row)

    recent_rows = _read_csv(recent_mh)
    required = {
        "candidate_key",
        "qualified_usgs",
        "max_rhat",
        "min_bulk_ess",
        "min_tail_ess",
    }
    missing = required.difference(recent_rows[0] if recent_rows else {})
    if missing:
        raise ValueError(f"recent-MH summary is missing columns: {sorted(missing)!r}")
    for row in recent_rows:
        key = row["candidate_key"]
        if (
            key in target
            and key not in evidence
            and _bool(row["qualified_usgs"])
            and _passes_gates(row)
        ):
            evidence[key] = _evidence("qualified_proposal_benchmark", row)

    for result_path in sorted((common_root / "cases").glob("*/result.json")):
        record = json.loads(result_path.read_text(encoding="utf-8"))
        key = str(record.get("candidate_key", result_path.parent.name))
        if (
            key in target
            and _bool(record.get("qualified_usgs"))
            and _passes_gates(record)
        ):
            evidence[key] = _evidence("common_tempering", record)

    for plan_set in EXTENSION_SEQUENCE:
        root = extension_roots[plan_set]
        if not _extension_complete(root):
            continue
        progress = json.loads((root / "progress.json").read_text(encoding="utf-8"))
        source = (
            plan_set
            if plan_set in {"ess_extension", "priority_a"}
            else "targeted_recovery"
        )
        for key, record in progress["cases"].items():
            if (
                key in target
                and _bool(record.get("qualified_usgs"))
                and _passes_gates(record)
            ):
                evidence[key] = _evidence(source, record)

    if _warm_complete(warm_root):
        record = json.loads(
            (warm_root / "final_summary.json").read_text(encoding="utf-8")
        )
        key = str(record.get("candidate_key"))
        if (
            key in target
            and _bool(record.get("qualified_usgs"))
            and _passes_gates(record)
        ):
            evidence[key] = _evidence("warm_restart", record)
    return evidence


def _write_case_status(
    path: Path,
    target: Mapping[str, Mapping[str, str]],
    evidence: Mapping[str, Mapping[str, Any]],
) -> None:
    rows = []
    for key in sorted(target):
        item = evidence.get(key, {})
        rows.append(
            {
                "candidate_key": key,
                "n_free_parameters": target[key]["n_free_parameters"],
                "qualified": bool(item),
                "qualification_source": item.get("qualification_source", ""),
                "max_rhat": item.get("max_rhat", ""),
                "min_bulk_ess": item.get("min_bulk_ess", ""),
                "min_tail_ess": item.get("min_tail_ess", ""),
            }
        )
    temporary = path.with_name(f"{path.name}.{id(path)}.tmp")
    path.parent.mkdir(parents=True, exist_ok=True)
    with temporary.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    temporary.replace(path)


def _final_report(payload: Mapping[str, Any]) -> str:
    counts = payload["counts"]
    lines = [
        "# Qualification globale des postérieurs USGS",
        "",
        f"Mise à jour UTC : `{payload['completed_at_utc']}`  ",
        f"État : **{payload['status']}**  ",
        f"Cas qualifiés : **{counts['qualified']}/{counts['target']}**  ",
        f"Cas non qualifiés : **{counts['unqualified']}**",
        "",
        "## Source de la qualification finale",
        "",
        "| Source | Cas |",
        "|---|---:|",
    ]
    for source, count in sorted(payload["qualification_sources"].items()):
        lines.append(f"| `{source}` | {count} |")
    if payload["unqualified_cases"]:
        lines.extend(
            [
                "",
                "## Cas restant non qualifiés",
                "",
                *[f"- `{key}`" for key in payload["unqualified_cases"]],
            ]
        )
    lines.extend(
        [
            "",
            "Le succès global exige R-hat ≤ 1,10, ESS bulk ≥ 100 et ESS tail ≥ 100",
            "pour chacun des 705 cas. Les paramètres complets de chaque escalade sont",
            "conservés dans `registered_case_routes.json` et les protocoles des étapes.",
            "",
        ]
    )
    return "\n".join(lines)


def run(args: argparse.Namespace) -> int:  # noqa: C901 - explicit scientific stages
    source = args.source.resolve()
    recent_mh = args.recent_mh.resolve()
    output = args.output.resolve()
    if not source.is_dir():
        raise FileNotFoundError(source)
    if not recent_mh.is_file():
        raise FileNotFoundError(recent_mh)
    output.mkdir(parents=True, exist_ok=True)
    _validate_existing_baseline_mode(output, args.run_standard)

    state: dict[str, Any] = {"stages": {}}
    progress_path = output / "progress.json"
    if progress_path.is_file():
        existing = json.loads(progress_path.read_text(encoding="utf-8"))
        if isinstance(existing.get("stages"), dict):
            state["stages"] = existing["stages"]

    if args.run_standard:
        audit = output / "standard_case_audit.csv"
        _update_progress(output, state, phase="running", active_stage="ordinary_mh")
        standard_command = [
            sys.executable,
            "-m",
            "scripts.article.usgs",
            "run",
            "--campaign",
            str(source),
            "--workers",
            str(args.workers),
        ]
        _run_command(
            stage="ordinary_mh",
            command=standard_command,
            output=output,
            state=state,
            complete=lambda: _standard_complete(source),
            retries=args.stage_retries,
            before_attempt=lambda: _archive_retryable_standard_failures(source),
        )
        _build_standard_audit(source, audit)
    else:
        if args.audit is None:
            raise ValueError("audit is required unless --run-standard is enabled")
        audit = args.audit.resolve()
        if not audit.is_file():
            raise FileNotFoundError(audit)

    target = _target_audit_rows(audit)
    _validate_recent_recoveries(target, recent_mh)
    protocol = _protocol(
        source=source,
        audit=audit,
        recent_mh=recent_mh,
        output=output,
        workers=args.workers,
        run_standard=args.run_standard,
    )
    _write_or_validate_protocol(output, protocol)
    routes = _registered_routes(target, protocol["common_tempering"])
    _atomic_json(output / "registered_case_routes.json", routes)
    if args.plan_only:
        return 0

    roots = {
        stage: output / directory for stage, directory in STAGE_DIRECTORIES.items()
    }
    _update_progress(output, state, phase="running", active_stage="common_tempering")

    common_command = [
        sys.executable,
        "-m",
        "scripts.qualification.run_usgs_tempered_campaign",
        "--source",
        str(source),
        "--audit",
        str(audit),
        "--recent-mh",
        str(recent_mh),
        "--output",
        str(roots["common_tempering"]),
        "--workers",
        str(args.workers),
    ]
    _run_command(
        stage="common_tempering",
        command=common_command,
        output=output,
        state=state,
        complete=lambda: _common_complete(roots["common_tempering"]),
        retries=args.stage_retries,
    )

    common_qualified_root = roots["common_qualified"]
    _materialize_common_qualified_root(roots["common_tempering"], common_qualified_root)
    completed_extensions: list[Path] = [common_qualified_root]
    for plan_set in EXTENSION_SEQUENCE:
        root = roots[plan_set]
        if _extension_complete(root):
            completed_extensions.append(root)
            state["stages"][plan_set] = {
                "status": "reused",
                "completed_at_utc": _utc_now(),
            }
            _update_progress(output, state, phase="running", active_stage=plan_set)
            continue
        prior_qualified: set[str] = set()
        for prior in completed_extensions:
            prior_qualified.update(_qualified_from_extension(prior))
        remaining = [
            plan for plan in PLAN_SETS[plan_set] if plan.key not in prior_qualified
        ]
        if not remaining:
            state["stages"][plan_set] = {
                "status": "skipped_all_already_qualified",
                "completed_at_utc": _utc_now(),
            }
            _update_progress(output, state, phase="running", active_stage=plan_set)
            continue
        command = [
            sys.executable,
            "-m",
            "scripts.qualification.run_usgs_tempered_ess_extension",
            "--campaign",
            str(roots["common_tempering"]),
            "--source",
            str(source),
            "--output",
            str(root),
            "--workers",
            str(args.workers),
            "--plan-set",
            plan_set,
        ]
        for prior in completed_extensions:
            command.extend(("--skip-qualified-from", str(prior)))
        _run_command(
            stage=plan_set,
            command=command,
            output=output,
            state=state,
            complete=lambda root=root: _extension_complete(root),
            retries=args.stage_retries,
        )
        completed_extensions.append(root)

    hard_root = roots["recovery_hard"]
    all_extension_qualified: set[str] = set()
    for completed_root in completed_extensions:
        all_extension_qualified.update(_qualified_from_extension(completed_root))
    warm_root = roots["warm_hpaqp71"]
    if WARM_KEY in all_extension_qualified:
        state["stages"]["warm_hpaqp71"] = {
            "status": "skipped_already_qualified",
            "completed_at_utc": _utc_now(),
        }
        _update_progress(output, state, phase="running", active_stage="warm_hpaqp71")
    else:
        hard_plan = next(
            plan for plan in PLAN_SETS["recovery_hard"] if plan.key == WARM_KEY
        )
        samples = hard_plan.stages[-1]
        reference = hard_root / "references" / WARM_KEY
        resume_from = hard_root / "attempts" / WARM_KEY / f"stage_01_{samples}"
        warm_command = [
            sys.executable,
            "-m",
            "scripts.qualification.run_usgs_tempered_warm_extension",
            "--source",
            str(source),
            "--reference",
            str(reference),
            "--resume-from",
            str(resume_from),
            "--output",
            str(warm_root),
            "--key",
            WARM_KEY,
            "--workers",
            str(min(args.workers, 6)),
            "--temperatures",
            str(WARM_TEMPERATURES),
            "--max-temperature",
            str(WARM_MAX_TEMPERATURE),
            "--stage-samples",
            str(WARM_STAGE_SAMPLES),
            "--max-stages",
            str(WARM_MAX_STAGES),
            "--burn-in",
            str(WARM_BURN_IN),
        ]
        _run_command(
            stage="warm_hpaqp71",
            command=warm_command,
            output=output,
            state=state,
            complete=lambda: _warm_complete(warm_root),
            retries=args.stage_retries,
        )

    extension_roots = {name: roots[name] for name in EXTENSION_SEQUENCE}
    evidence = _collect_final_evidence(
        target=target,
        recent_mh=recent_mh,
        common_root=roots["common_tempering"],
        extension_roots=extension_roots,
        warm_root=warm_root,
    )
    unqualified = sorted(set(target).difference(evidence))
    source_counts = Counter(
        str(item["qualification_source"]) for item in evidence.values()
    )
    final = {
        "format_version": FORMAT_VERSION,
        "completed_at_utc": _utc_now(),
        "status": "qualified" if not unqualified else "incomplete_qualification",
        "qualification_gates": QUALIFICATION_GATES,
        "counts": {
            "target": len(target),
            "qualified": len(evidence),
            "unqualified": len(unqualified),
        },
        "qualification_sources": dict(sorted(source_counts.items())),
        "unqualified_cases": unqualified,
        "stage_roots": {
            "ordinary_mh": str(source),
            **{name: str(path) for name, path in roots.items()},
        },
    }
    _write_case_status(output / "case_status.csv", target, evidence)
    _atomic_json(output / "final_summary.json", final)
    _atomic_text(output / "FINAL_REPORT.md", _final_report(final))
    if unqualified:
        _atomic_json(output / "INCOMPLETE_QUALIFICATION.json", final)
        _update_progress(output, state, phase="incomplete", active_stage=None)
        return 2
    (output / "INCOMPLETE_QUALIFICATION.json").unlink(missing_ok=True)
    _atomic_text(
        output / "COMPLETE.marker",
        f"status=qualified\ncompleted_at_utc={final['completed_at_utc']}\n",
    )
    (output / "ORCHESTRATOR_FAILED.json").unlink(missing_ok=True)
    _update_progress(output, state, phase="complete", active_stage=None)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument(
        "--audit",
        type=Path,
        help="existing ordinary-MH audit (required without --run-standard)",
    )
    parser.add_argument(
        "--run-standard",
        action="store_true",
        help="run/resume the complete 1,138-case ordinary-MH campaign and build its audit",
    )
    parser.add_argument("--recent-mh", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--stage-retries", type=int, default=3)
    parser.add_argument(
        "--plan-only",
        action="store_true",
        help="write and validate the complete per-case workflow without computing",
    )
    args = parser.parse_args(argv)
    if not 6 <= args.workers <= 9:
        parser.error("workers must be between 6 and 9")
    if args.stage_retries < 1:
        parser.error("stage-retries must be positive")
    if args.run_standard and args.audit is not None:
        parser.error("--audit and --run-standard are mutually exclusive")
    if args.run_standard and args.plan_only:
        parser.error("--plan-only requires an existing --audit")
    if not args.run_standard and args.audit is None:
        parser.error("--audit is required unless --run-standard is enabled")
    try:
        return run(args)
    except BaseException as error:
        output = args.output.resolve()
        output.mkdir(parents=True, exist_ok=True)
        _atomic_json(
            output / "ORCHESTRATOR_FAILED.json",
            {
                "failed_at_utc": _utc_now(),
                "error_type": type(error).__name__,
                "error": str(error),
            },
        )
        raise


if __name__ == "__main__":
    raise SystemExit(main())
