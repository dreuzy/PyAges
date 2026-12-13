# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1
# pyright: reportArgumentType=false

"""Run and report the complete, resumable USGS tempering campaign.

The campaign deliberately keeps orchestration outside the PyAges runtime.  It
freezes a scientific cohort from the historical audit, prepares one common MH
pilot per case, runs six independently tempered ensembles, and atomically
regenerates human-readable progress reports.  Every expensive artefact is
individually resumable.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import platform
import sys
import traceback
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Mapping, Sequence, TypeVar, cast

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.article.usgs.common import sha256_file  # noqa: E402

CONTROL_KEYS = (
    "BISCPAS1-06__L6",
    "BISCPAS1-33__L33",
    "CVALPAS1-05__L1085",
)
RECOVERED_CONTROL_KEYS = CONTROL_KEYS[:2]
EXPECTED_SCIENCE_CASES = 233
FORMAT_VERSION = 1
Task = TypeVar("Task")


@dataclass(frozen=True, slots=True)
class CampaignConfig:
    """Immutable controls for one campaign."""

    source: Path
    audit: Path
    recent_mh: Path
    output: Path
    workers: int = 8
    ensembles: int = 6
    temperatures: int = 6
    samples: int = 2_150
    burn_in: float = 0.2
    max_temperature: float = 100.0
    pilot_steps: int = 1_500
    pilot_reduction: float = 0.25
    retries_per_run: int = 3


def utc_now() -> str:
    """Return a stable UTC timestamp."""
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _json_value(value: Any) -> Any:
    """Return strict JSON values, replacing non-finite floats with null."""
    if isinstance(value, Mapping):
        return {str(key): _json_value(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_json_value(item) for item in value]
    if isinstance(value, (np.bool_, bool)):
        return bool(value)
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, (np.floating, float)):
        number = float(value)
        return number if math.isfinite(number) else None
    if pd.isna(value):
        return None
    return value


def _atomic_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(text, encoding="utf-8")
    temporary.replace(path)


def _atomic_json(path: Path, payload: Mapping[str, Any]) -> None:
    _atomic_text(
        path,
        json.dumps(
            _json_value(payload),
            indent=2,
            sort_keys=True,
            ensure_ascii=False,
            allow_nan=False,
        )
        + "\n",
    )


def _atomic_csv(frame: pd.DataFrame, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    frame.to_csv(temporary, index=False, float_format="%.17g")
    temporary.replace(path)


def _sha256(path: Path) -> str:
    return sha256_file(path)


def _bool_series(series: pd.Series) -> pd.Series:
    if pd.api.types.is_bool_dtype(series):
        return series.fillna(False).astype(bool)
    return series.astype(str).str.strip().str.lower().eq("true")


def _series_column(frame: pd.DataFrame, name: str) -> pd.Series:
    """Return one named DataFrame column with its concrete pandas type."""
    return cast(pd.Series, frame[name])


def _effective_case_path(source: Path, key: str) -> Path:
    overlay = source / "inputs" / "uz_overlay" / "cases" / key / "case.json"
    if overlay.is_file():
        return overlay
    base = source / "inputs" / "cases" / key / "case.json"
    if not base.is_file():
        raise FileNotFoundError(base)
    return base


def load_science_cohort(audit_path: Path, recent_mh_path: Path) -> pd.DataFrame:
    """Return the 233 direct-equivalent, still-unqualified 1--3D cases."""
    audit = pd.read_csv(audit_path)
    required = {
        "candidate_key",
        "n_free_parameters",
        "mcmc_status",
        "direct_equivalent",
        "mechanistic_class",
        "lpm_name",
        "input_variant",
    }
    missing = required.difference(audit.columns)
    if missing:
        raise ValueError(f"audit is missing columns: {sorted(missing)!r}")
    selected = audit.loc[
        audit["n_free_parameters"].isin((1, 2, 3))
        & audit["mcmc_status"].ne("qualified")
        & _bool_series(_series_column(audit, "direct_equivalent"))
    ].copy()

    recent = pd.read_csv(recent_mh_path)
    recovered: set[str] = set()
    if {"candidate_key", "qualified_usgs"}.issubset(recent.columns):
        recovered = set(
            recent.loc[
                _bool_series(_series_column(recent, "qualified_usgs")),
                "candidate_key",
            ]
            .astype(str)
            .tolist()
        )
    selected = selected.loc[~selected["candidate_key"].isin(recovered)].copy()
    if len(selected) != EXPECTED_SCIENCE_CASES:
        raise ValueError(
            "scientific cohort drift: expected "
            f"{EXPECTED_SCIENCE_CASES}, obtained {len(selected)}"
        )
    if selected["candidate_key"].duplicated().any():
        raise ValueError("scientific cohort contains duplicate candidate keys")
    return selected.reset_index(drop=True)


def _proportional_interleave(frame: pd.DataFrame) -> list[int]:
    """Return row indices interleaved by class, LPM, and input variant."""
    strata = ["mechanistic_class", "lpm_name", "input_variant"]
    groups: dict[tuple[str, ...], list[int]] = {}
    ordered = frame.sort_values(
        [column for column in ("mcmc_priority", "candidate_key") if column in frame]
    )
    for index, row in ordered.iterrows():
        key = tuple(str(row[column]) for column in strata)
        groups.setdefault(key, []).append(int(cast(Any, index)))
    totals = {key: len(indices) for key, indices in groups.items()}
    used = {key: 0 for key in groups}
    result: list[int] = []
    total = len(frame)
    while len(result) < total:
        position = len(result) + 1
        available = [key for key, indices in groups.items() if indices]
        chosen = max(
            available,
            key=lambda key: (
                position * totals[key] / total - used[key],
                tuple(reversed(key)),
            ),
        )
        result.append(groups[chosen].pop(0))
        used[chosen] += 1
    return result


def build_campaign_order(cohort: pd.DataFrame) -> pd.DataFrame:
    """Build 23 complete blocks of ten and a final three-case block."""
    queues = {
        dimension: _proportional_interleave(
            cohort.loc[cohort["n_free_parameters"].eq(dimension)]
        )
        for dimension in (1, 2, 3)
    }
    schedule: list[int] = []
    for _ in range(18):
        schedule.extend((2, 1, 2, 2, 3, 2, 2, 2, 2, 2))
    for _ in range(5):
        schedule.extend((2, 1, 2, 2, 2, 2, 2, 2, 2, 2))
    schedule.extend((2, 2, 2))
    if len(schedule) != EXPECTED_SCIENCE_CASES:
        raise AssertionError("invalid campaign schedule length")
    ordered_indices: list[int] = []
    for dimension in schedule:
        if not queues[dimension]:
            raise ValueError(f"campaign schedule exhausted dimension {dimension}")
        ordered_indices.append(queues[dimension].pop(0))
    if any(queues.values()):
        raise ValueError("campaign order did not consume the complete cohort")
    ordered = cohort.loc[ordered_indices].reset_index(drop=True).copy()
    ordered.insert(0, "campaign_order", np.arange(1, len(ordered) + 1))
    ordered.insert(1, "batch", (ordered["campaign_order"] - 1) // 10 + 1)
    return ordered


def _best_recent_rows(recent: pd.DataFrame) -> pd.DataFrame:
    work = recent.copy()
    work["_qualified"] = _bool_series(_series_column(work, "qualified_usgs"))
    work["_rhat"] = pd.to_numeric(work.get("max_rhat"), errors="coerce")
    work = work.sort_values(
        ["candidate_key", "_qualified", "_rhat"],
        ascending=[True, False, True],
        na_position="last",
    )
    return work.drop_duplicates("candidate_key", keep="first")


def build_reference_summary(
    audit_path: Path,
    recent_mh_path: Path,
    keys: Sequence[str],
) -> pd.DataFrame:
    """Build the compact ordinary-MH reference consumed by the PT benchmark."""
    audit = pd.read_csv(audit_path).drop_duplicates("candidate_key", keep="first")
    recent = _best_recent_rows(pd.read_csv(recent_mh_path))
    recent = recent.set_index("candidate_key", drop=False)
    audit = audit.set_index("candidate_key", drop=False)
    rows: list[dict[str, Any]] = []
    for key in keys:
        source: Mapping[str, Any]
        if key in RECOVERED_CONTROL_KEYS and key in recent.index:
            source = cast(Mapping[str, Any], recent.loc[key].to_dict())
        elif key in audit.index:
            source = cast(Mapping[str, Any], audit.loc[key].to_dict())
        else:
            raise ValueError(f"no baseline row found for {key}")
        status = str(source.get("mcmc_status", ""))
        qualified = source.get("qualified_usgs", status == "qualified")
        if not isinstance(qualified, (bool, np.bool_)):
            qualified = str(qualified).lower() == "true"
        rows.append(
            {
                "candidate_key": key,
                "qualified_usgs": bool(qualified),
                "max_rhat": pd.to_numeric(source.get("max_rhat"), errors="coerce"),
                "min_bulk_ess": pd.to_numeric(
                    source.get("min_bulk_ess"), errors="coerce"
                ),
                "min_tail_ess": pd.to_numeric(
                    source.get("min_tail_ess"), errors="coerce"
                ),
            }
        )
    return pd.DataFrame(rows)


def _protocol(config: CampaignConfig, selection: pd.DataFrame) -> dict[str, Any]:
    runner = Path(__file__).resolve()
    dependencies = (
        runner,
        ROOT / "scripts" / "qualification" / "benchmark_usgs_mh_proposals.py",
        ROOT / "scripts" / "qualification" / "benchmark_usgs_pypesto_tempering.py",
        ROOT / "scripts" / "article" / "usgs" / "objective.py",
        ROOT / "scripts" / "article" / "usgs" / "runtime.py",
        ROOT / "pyages" / "calibration" / "methods" / "mh" / "pilot.py",
        ROOT / "pyages" / "calibration" / "methods" / "mh" / "sampler.py",
    )
    return {
        "format_version": FORMAT_VERSION,
        "purpose": "complete USGS adaptive parallel-tempering campaign",
        "science_case_count": len(selection),
        "control_keys": list(CONTROL_KEYS),
        "source": str(config.source.resolve()),
        "audit": str(config.audit.resolve()),
        "recent_mh": str(config.recent_mh.resolve()),
        "workers": config.workers,
        "ensembles": config.ensembles,
        "temperatures": config.temperatures,
        "samples_per_ensemble": config.samples,
        "burn_in": config.burn_in,
        "max_temperature": config.max_temperature,
        "pilot_steps": config.pilot_steps,
        "pilot_reduction": config.pilot_reduction,
        "retries_per_run": config.retries_per_run,
        "qualification_gates": {
            "usgs": {"max_rhat": 1.10, "min_bulk_ess": 100, "min_tail_ess": 100},
            "strict": {
                "max_rhat": 1.01,
                "min_bulk_ess": 300,
                "min_tail_ess": 300,
            },
        },
        "classification": {
            "frozen_acceptance_max": 0.001,
            "frozen_bulk_ess_max": 7.0,
            "swap_bottleneck_max": 0.05,
            "boundary_fraction": 0.025,
        },
        "python": platform.python_version(),
        "sha256": {
            "audit": _sha256(config.audit),
            "recent_mh": _sha256(config.recent_mh),
            **{
                str(path.relative_to(ROOT)).replace("\\", "/"): _sha256(path)
                for path in dependencies
            },
            **{
                f"case:{key}": _sha256(_effective_case_path(config.source, key))
                for key in tuple(CONTROL_KEYS)
                + tuple(selection["candidate_key"].astype(str))
            },
        },
    }


def prepare_campaign(config: CampaignConfig) -> pd.DataFrame:
    """Freeze selection, order, baseline, and immutable protocol."""
    config.output.mkdir(parents=True, exist_ok=True)
    cohort = load_science_cohort(config.audit, config.recent_mh)
    selection = build_campaign_order(cohort)
    selection_path = config.output / "selection.csv"
    if selection_path.is_file():
        existing = pd.read_csv(selection_path)
        if (
            existing["candidate_key"].astype(str).tolist()
            != selection["candidate_key"].astype(str).tolist()
        ):
            raise ValueError("existing selection.csv differs from the frozen cohort")
    else:
        _atomic_csv(selection, selection_path)

    controls = pd.read_csv(config.audit)
    controls = controls.loc[controls["candidate_key"].isin(CONTROL_KEYS)].copy()
    controls["control_role"] = controls["candidate_key"].map(
        {
            RECOVERED_CONTROL_KEYS[0]: "positive_control",
            RECOVERED_CONTROL_KEYS[1]: "positive_control",
            CONTROL_KEYS[2]: "numerical_sentinel",
        }
    )
    controls = controls.set_index("candidate_key").reindex(CONTROL_KEYS).reset_index()
    _atomic_csv(controls, config.output / "controls.csv")

    all_keys = tuple(CONTROL_KEYS) + tuple(selection["candidate_key"].astype(str))
    reference = config.output / "reference"
    reference.mkdir(parents=True, exist_ok=True)
    reference_summary = build_reference_summary(
        config.audit, config.recent_mh, all_keys
    )
    reference_path = reference / "case_candidate_summary.csv"
    if reference_path.is_file():
        existing = pd.read_csv(reference_path)
        if existing["candidate_key"].astype(str).tolist() != list(all_keys):
            raise ValueError("existing reference summary differs from campaign keys")
    else:
        _atomic_csv(reference_summary, reference_path)

    protocol = _protocol(config, selection)
    protocol_path = config.output / "campaign_protocol.json"
    if protocol_path.is_file():
        existing = json.loads(protocol_path.read_text(encoding="utf-8"))
        if existing != _json_value(protocol):
            raise ValueError("campaign output contains a different immutable protocol")
    else:
        _atomic_json(protocol_path, protocol)
    return selection


def _pilot_marker(reference: Path, key: str) -> Path:
    return reference / "runs" / key / "pilot" / "pilot_complete.json"


def _pilot_complete(reference: Path, key: str) -> bool:
    marker = _pilot_marker(reference, key)
    if not marker.is_file():
        return False
    try:
        payload = json.loads(marker.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return False
    return all(
        name in payload
        for name in (
            "free_parameters",
            "parameter_ranges",
            "final_states",
            "native_covariance",
            "proposal_multiplier",
        )
    )


def _pilot_worker(payload: Mapping[str, Any]) -> dict[str, Any]:
    from scripts.qualification import benchmark_usgs_mh_proposals as mh_benchmark

    reference = Path(str(payload["reference"]))
    controls = mh_benchmark.BenchmarkControls(
        source=Path(str(payload["source"])),
        output=reference,
        chains=int(payload["chains"]),
        pilot_steps=int(payload["pilot_steps"]),
        production_steps=20,
        burn_in=float(payload["burn_in"]),
        thinning=1,
        proposal_reduction=float(payload["proposal_reduction"]),
    )
    key = str(payload["key"])
    mh_benchmark._pilot(key, controls)
    marker = _pilot_marker(reference, key)
    result = json.loads(marker.read_text(encoding="utf-8"))
    # The proposal benchmark renamed these fields while the historical PT
    # qualifier intentionally retained its stable on-disk contract.
    result.setdefault("native_covariance", result.get("physical_covariance"))
    result.setdefault("logit_covariance", result.get("bounded_logit_covariance"))
    _atomic_json(marker, result)
    return {"candidate_key": key, "pilot_complete": True}


def _ensemble_paths(tempered: Path, key: str, ensemble_id: int) -> tuple[Path, ...]:
    root = tempered / "runs" / key / f"ensemble_{ensemble_id:03d}"
    return (
        root / "cold_chain.csv.gz",
        root / "summary.json",
        root / "tempered_trace.npz",
    )


def _ensemble_complete(tempered: Path, key: str, ensemble_id: int) -> bool:
    return all(
        path.is_file() and path.stat().st_size > 0
        for path in _ensemble_paths(tempered, key, ensemble_id)
    )


def _tempered_worker(payload: Mapping[str, Any]) -> dict[str, Any]:
    from scripts.qualification import benchmark_usgs_pypesto_tempering as pt

    task = pt.EnsembleTask(
        source=Path(str(payload["source"])),
        reference=Path(str(payload["reference"])),
        output=Path(str(payload["tempered"])),
        key=str(payload["key"]),
        ensemble_id=int(payload["ensemble_id"]),
        temperatures=int(payload["temperatures"]),
        samples=int(payload["samples"]),
        burn_in=float(payload["burn_in"]),
        max_temperature=float(payload["max_temperature"]),
    )
    return cast(dict[str, Any], pt._run_ensemble(task))


def _failure_path(output: Path, stage: str, identity: str) -> Path:
    safe = identity.replace("/", "_").replace("\\", "_")
    return output / "failures" / f"{stage}__{safe}.json"


def _record_failure(
    output: Path,
    stage: str,
    identity: str,
    attempt: int,
    error: BaseException,
) -> None:
    path = _failure_path(output, stage, identity)
    previous: dict[str, Any] = {}
    if path.is_file():
        try:
            previous = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            previous = {}
    history = list(previous.get("history", []))
    history.append(
        {
            "timestamp_utc": utc_now(),
            "attempt_in_run": attempt,
            "error_type": type(error).__name__,
            "error": repr(error),
            "traceback": traceback.format_exc(),
        }
    )
    _atomic_json(
        path,
        {
            "stage": stage,
            "identity": identity,
            "attempts_total": len(history),
            "history": history[-20:],
        },
    )


def _clear_failure(output: Path, stage: str, identity: str) -> None:
    path = _failure_path(output, stage, identity)
    if path.is_file():
        resolved = output / "failures" / "resolved" / path.name
        resolved.parent.mkdir(parents=True, exist_ok=True)
        path.replace(resolved)


def _run_retry_pool(
    *,
    config: CampaignConfig,
    stage: str,
    tasks: Sequence[Task],
    identity: Callable[[Task], str],
    worker: Callable[[Task], Mapping[str, Any]],
    on_success: Callable[[Task, Mapping[str, Any]], None],
) -> list[Task]:
    pending = list(tasks)
    for attempt in range(1, config.retries_per_run + 1):
        if not pending:
            break
        failed: list[Task] = []
        with ProcessPoolExecutor(max_workers=config.workers) as executor:
            futures = {executor.submit(worker, task): task for task in pending}
            for future in as_completed(futures):
                task = futures[future]
                task_id = identity(task)
                try:
                    result = future.result()
                except BaseException as error:  # worker failures must be recorded
                    _record_failure(config.output, stage, task_id, attempt, error)
                    failed.append(task)
                else:
                    _clear_failure(config.output, stage, task_id)
                    on_success(task, result)
        pending = failed
    return pending


def _case_result_path(output: Path, key: str) -> Path:
    return output / "cases" / key / "result.json"


def _load_metadata(config: CampaignConfig, key: str) -> dict[str, Any]:
    for path in (config.output / "selection.csv", config.output / "controls.csv"):
        frame = pd.read_csv(path)
        row = frame.loc[frame["candidate_key"].astype(str).eq(key)]
        if not row.empty:
            return cast(dict[str, Any], row.iloc[0].to_dict())
    raise KeyError(key)


def _boundary_contact(
    frames: Sequence[pd.DataFrame],
    names: Sequence[str],
    ranges: Mapping[str, Sequence[float]],
) -> bool:
    pooled = pd.concat(frames, ignore_index=True)
    for name in names:
        low, high = map(float, ranges[name])
        width = high - low
        if (
            float(pooled[name].quantile(0.025)) <= low + 0.025 * width
            or float(pooled[name].quantile(0.975)) >= high - 0.025 * width
        ):
            return True
    return False


def _classify(
    summary: Mapping[str, Any],
    ensemble_summaries: Sequence[Mapping[str, Any]],
    boundary_contact: bool,
) -> tuple[str, list[str]]:
    if bool(summary["qualified_strict"]):
        final_class = "Q-S_strict"
    elif bool(summary["qualified_usgs"]):
        final_class = "Q-U_usgs_only"
    else:
        cold_acceptance = [
            float(
                cast(Sequence[float], row["proposal_acceptance_rate_by_temperature"])[0]
            )
            for row in ensemble_summaries
        ]
        if (
            float(np.mean(cold_acceptance)) <= 0.001
            or float(summary["min_bulk_ess"]) <= 7.0
        ):
            final_class = "G_frozen_sampler"
        elif boundary_contact:
            final_class = "F_boundary_or_multibasin"
        else:
            final_class = "I_nonconverged_interior"
    flags: list[str] = []
    if int(summary["round_trips_total"]) == 0:
        flags.append("no_round_trip")
    if float(summary["swap_acceptance_rate_min"]) < 0.05:
        flags.append("swap_bottleneck")
    if float(summary["max_rhat"]) > 1.10:
        flags.append("cold_chains_separated")
    if boundary_contact:
        flags.append("boundary_contact")
    return final_class, flags


def _plot_case(
    destination: Path,
    frames: Sequence[pd.DataFrame],
    traces: Sequence[Mapping[str, np.ndarray]],
    names: Sequence[str],
) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    destination.mkdir(parents=True, exist_ok=True)
    fig, axis = plt.subplots(figsize=(10, 5), constrained_layout=True)
    for chain_id, frame in enumerate(frames, start=1):
        axis.plot(
            np.arange(1, len(frame) + 1),
            frame["relative_l1_percent"],
            linewidth=0.7,
            alpha=0.8,
            label=f"ensemble {chain_id}",
        )
    axis.set(xlabel="Tirage froid retenu", ylabel="J — erreur L1 relative (%)")
    axis.set_yscale("symlog", linthresh=1.0e-3)
    axis.legend(ncol=3, fontsize=8)
    temporary = destination / "objective_trace.png.tmp"
    fig.savefig(temporary, dpi=150, format="png")
    plt.close(fig)
    temporary.replace(destination / "objective_trace.png")

    pooled = pd.concat(frames, ignore_index=True)
    color = pooled["relative_l1_percent"].to_numpy(dtype=float)
    color_max = float(np.nanquantile(color, 0.95))
    color_min = float(np.nanmin(color))
    if len(names) == 1:
        fig, axis = plt.subplots(figsize=(8, 5), constrained_layout=True)
        axis.scatter(pooled[names[0]], color, s=4, alpha=0.35)
        axis.set(xlabel=names[0], ylabel="J — erreur L1 relative (%)")
        axis.set_yscale("symlog", linthresh=1.0e-3)
    else:
        pairs = [(0, 1)] if len(names) == 2 else [(0, 1), (0, 2), (1, 2)]
        fig, axes = plt.subplots(
            1,
            len(pairs),
            figsize=(6 * len(pairs), 5),
            constrained_layout=True,
            squeeze=False,
        )
        scatter = None
        for axis, (left, right) in zip(axes[0], pairs, strict=True):
            scatter = axis.scatter(
                pooled[names[left]],
                pooled[names[right]],
                c=color,
                s=4,
                alpha=0.45,
                cmap="viridis_r",
                vmin=color_min,
                vmax=color_max,
            )
            axis.set(xlabel=names[left], ylabel=names[right])
        if scatter is not None:
            fig.colorbar(scatter, ax=list(axes[0]), label="J (%)", shrink=0.8)
    temporary = destination / "objective_landscape.png.tmp"
    fig.savefig(temporary, dpi=150, format="png")
    plt.close(fig)
    temporary.replace(destination / "objective_landscape.png")

    edge_rates = [
        np.mean(np.asarray(trace["swap_history"], dtype=float), axis=0)
        for trace in traces
    ]
    fig, axes = plt.subplots(1, 2, figsize=(12, 4), constrained_layout=True)
    mean_rates = np.mean(np.vstack(edge_rates), axis=0)
    axes[0].bar(np.arange(1, len(mean_rates) + 1), mean_rates)
    axes[0].axhline(0.05, color="red", linestyle="--", linewidth=1)
    axes[0].set(
        xlabel="Arête entre températures",
        ylabel="Taux d'échange moyen",
        ylim=(0.0, 1.0),
    )
    positions = np.asarray(traces[0]["replica_position_history"], dtype=float)
    stride = max(1, len(positions) // 1_500)
    for replica in range(positions.shape[1]):
        axes[1].plot(
            np.arange(0, len(positions), stride),
            positions[::stride, replica],
            linewidth=0.6,
            alpha=0.75,
        )
    axes[1].set(
        xlabel="Transition (ensemble 1)",
        ylabel="Indice de température de la réplique",
    )
    temporary = destination / "tempering_diagnostics.png.tmp"
    fig.savefig(temporary, dpi=150, format="png")
    plt.close(fig)
    temporary.replace(destination / "tempering_diagnostics.png")


def _case_markdown(result: Mapping[str, Any]) -> str:
    flags = ", ".join(cast(Sequence[str], result["flags"])) or "aucun"
    return "\n".join(
        [
            f"# {result['candidate_key']}",
            "",
            f"Mise à jour UTC : `{result['completed_at_utc']}`  ",
            f"LPM : **{result.get('lpm_name', 'inconnu')}** — dimension **{result.get('n_free_parameters', '?')}**  ",
            f"Classe initiale : **{result.get('mechanistic_class', 'inconnue')}**  ",
            f"Classe après tempering : **{result['final_class']}**  ",
            f"Drapeaux : `{flags}`",
            "",
            "## Qualification",
            "",
            "| Critère | Valeur |",
            "|---|---:|",
            f"| Qualifié USGS | {result['qualified_usgs']} |",
            f"| Qualifié strict | {result['qualified_strict']} |",
            f"| R-hat maximal | {result['max_rhat']:.6g} |",
            f"| ESS bulk minimal | {result['min_bulk_ess']:.6g} |",
            f"| ESS tail minimal | {result['min_tail_ess']:.6g} |",
            f"| J publié (%) | {result.get('published_l1_percent')} |",
            f"| J minimal visité (%) | {result['minimum_relative_l1_percent']:.6g} |",
            f"| J médian froid (%) | {result['median_relative_l1_percent']:.6g} |",
            f"| Taux d'échange minimal | {result['swap_acceptance_rate_min']:.6g} |",
            f"| Round trips | {result['round_trips_total']} |",
            "",
            "## Figures",
            "",
            "![Trace de la fonction objectif](figures/objective_trace.png)",
            "",
            "![États visités et fonction objectif](figures/objective_landscape.png)",
            "",
            "![Diagnostics du tempering](figures/tempering_diagnostics.png)",
            "",
            "> La carte de l'objectif représente les états visités par les chaînes ; elle ne constitue pas une évaluation exhaustive de la surface.",
            "",
        ]
    )


def finalize_case(config: CampaignConfig, key: str) -> dict[str, Any]:
    """Build diagnostics, plots, and the atomic terminal result for one case."""
    existing = _case_result_path(config.output, key)
    if existing.is_file():
        return cast(dict[str, Any], json.loads(existing.read_text(encoding="utf-8")))
    from scripts.qualification import benchmark_usgs_pypesto_tempering as pt

    tempered = config.output / "tempered"
    ensemble_summaries = [
        json.loads(
            _ensemble_paths(tempered, key, ensemble_id)[1].read_text(encoding="utf-8")
        )
        for ensemble_id in range(1, config.ensembles + 1)
    ]
    summary, diagnostics = pt._case_summary(
        config.output / "reference", tempered, key, ensemble_summaries
    )
    marker = json.loads(
        _pilot_marker(config.output / "reference", key).read_text(encoding="utf-8")
    )
    names = [str(name) for name in marker["free_parameters"]]
    ranges = cast(Mapping[str, Sequence[float]], marker["parameter_ranges"])
    frames = [
        pd.read_csv(_ensemble_paths(tempered, key, ensemble_id)[0])
        for ensemble_id in range(1, config.ensembles + 1)
    ]
    traces: list[dict[str, np.ndarray]] = []
    for ensemble_id in range(1, config.ensembles + 1):
        with np.load(_ensemble_paths(tempered, key, ensemble_id)[2]) as archive:
            traces.append(
                {name: np.array(archive[name], copy=True) for name in archive.files}
            )
    boundary = _boundary_contact(frames, names, ranges)
    final_class, flags = _classify(summary, ensemble_summaries, boundary)
    pooled = pd.concat(frames, ignore_index=True)
    metadata = _load_metadata(config, key)
    result: dict[str, Any] = {
        **metadata,
        **summary,
        "candidate_key": key,
        "completed_at_utc": utc_now(),
        "minimum_relative_l1_percent": float(pooled["relative_l1_percent"].min()),
        "median_relative_l1_percent": float(pooled["relative_l1_percent"].median()),
        "boundary_contact": boundary,
        "final_class": final_class,
        "flags": flags,
    }
    destination = config.output / "cases" / key
    _plot_case(destination / "figures", frames, traces, names)
    _atomic_csv(pd.DataFrame(diagnostics), destination / "diagnostics.csv")
    _atomic_text(destination / "CASE_REPORT.md", _case_markdown(result))
    _atomic_json(existing, result)
    return result


def _case_status(config: CampaignConfig, key: str) -> tuple[str, int]:
    result = _case_result_path(config.output, key)
    ensemble_count = sum(
        _ensemble_complete(config.output / "tempered", key, ensemble_id)
        for ensemble_id in range(1, config.ensembles + 1)
    )
    if result.is_file():
        return "complete", ensemble_count
    if ensemble_count:
        return "tempering", ensemble_count
    if _pilot_complete(config.output / "reference", key):
        return "pilot_complete", 0
    return "pending", 0


def _inventory(config: CampaignConfig, selection: pd.DataFrame) -> pd.DataFrame:
    rows: list[dict[str, Any]] = []
    for _, source in selection.iterrows():
        key = str(source["candidate_key"])
        status, ensembles = _case_status(config, key)
        row = {
            "campaign_order": int(source["campaign_order"]),
            "batch": int(source["batch"]),
            "candidate_key": key,
            "lpm_name": source.get("lpm_name"),
            "n_free_parameters": source.get("n_free_parameters"),
            "input_variant": source.get("input_variant"),
            "initial_class": source.get("mechanistic_class"),
            "status": status,
            "completed_ensembles": ensembles,
            "qualified_usgs": None,
            "qualified_strict": None,
            "max_rhat": None,
            "min_bulk_ess": None,
            "min_tail_ess": None,
            "minimum_relative_l1_percent": None,
            "final_class": None,
            "flags": None,
            "report": f"cases/{key}/CASE_REPORT.md" if status == "complete" else None,
        }
        result_path = _case_result_path(config.output, key)
        if result_path.is_file():
            result = json.loads(result_path.read_text(encoding="utf-8"))
            for name in (
                "qualified_usgs",
                "qualified_strict",
                "max_rhat",
                "min_bulk_ess",
                "min_tail_ess",
                "minimum_relative_l1_percent",
                "final_class",
            ):
                row[name] = result.get(name)
            row["flags"] = ",".join(result.get("flags", []))
        rows.append(row)
    return pd.DataFrame(rows)


def _markdown_value(value: Any) -> str:
    if value is None or pd.isna(value):
        return "—"
    if isinstance(value, float):
        return f"{value:.5g}"
    return str(value).replace("|", "\\|")


def _inventory_markdown(inventory: pd.DataFrame) -> str:
    completed = int(inventory["status"].eq("complete").sum())
    lines = [
        "# Inventaire de la campagne tempered",
        "",
        f"Mise à jour UTC : `{utc_now()}`  ",
        f"Cas scientifiques terminés : **{completed}/{len(inventory)}**",
        "",
        "| # | Bloc | Cas | LPM | d | Classe initiale | État | USGS | Strict | R-hat | ESS bulk/tail | J min (%) | Classe finale | Rapport |",
        "|---:|---:|---|---|---:|---|---|---|---|---:|---|---:|---|---|",
    ]
    for _, row in inventory.iterrows():
        report = f"[ouvrir]({row['report']})" if isinstance(row["report"], str) else "—"
        ess = f"{_markdown_value(row['min_bulk_ess'])}/{_markdown_value(row['min_tail_ess'])}"
        lines.append(
            "| "
            + " | ".join(
                (
                    _markdown_value(row["campaign_order"]),
                    _markdown_value(row["batch"]),
                    _markdown_value(row["candidate_key"]),
                    _markdown_value(row["lpm_name"]),
                    _markdown_value(row["n_free_parameters"]),
                    _markdown_value(row["initial_class"]),
                    _markdown_value(row["status"]),
                    _markdown_value(row["qualified_usgs"]),
                    _markdown_value(row["qualified_strict"]),
                    _markdown_value(row["max_rhat"]),
                    ess,
                    _markdown_value(row["minimum_relative_l1_percent"]),
                    _markdown_value(row["final_class"]),
                    report,
                )
            )
            + " |"
        )
    lines.append("")
    return "\n".join(lines)


def _analysis_markdown(inventory: pd.DataFrame, title: str) -> str:
    complete = inventory.loc[inventory["status"].eq("complete")].copy()
    lines = [title, "", f"Mise à jour UTC : `{utc_now()}`", ""]
    if complete.empty:
        return "\n".join(lines + ["Aucun cas scientifique terminé.", ""])
    usgs = int(_bool_series(complete["qualified_usgs"]).sum())
    strict = int(_bool_series(complete["qualified_strict"]).sum())
    lines.extend(
        [
            f"Cas terminés : **{len(complete)}**  ",
            f"Qualifiés USGS : **{usgs}/{len(complete)}**  ",
            f"Qualifiés stricts : **{strict}/{len(complete)}**",
            "",
            "## Classes finales",
            "",
            "| Classe | Nombre |",
            "|---|---:|",
        ]
    )
    for name, count in complete["final_class"].value_counts().items():
        lines.append(f"| {name} | {count} |")
    lines.extend(
        [
            "",
            "## Résultats par dimension",
            "",
            "| d | Terminés | USGS | Strict |",
            "|---:|---:|---:|---:|",
        ]
    )
    for dimension, group in complete.groupby("n_free_parameters", dropna=False):
        lines.append(
            f"| {_markdown_value(dimension)} | {len(group)} | "
            f"{int(_bool_series(group['qualified_usgs']).sum())} | "
            f"{int(_bool_series(group['qualified_strict']).sum())} |"
        )
    lines.extend(
        [
            "",
            "## Transitions de classification",
            "",
            "| Classe initiale | Classe finale | Nombre |",
            "|---|---|---:|",
        ]
    )
    transitions = (
        complete.groupby(["initial_class", "final_class"], dropna=False)
        .size()
        .sort_values(ascending=False)
    )
    for (initial, final), count in transitions.items():
        lines.append(
            f"| {_markdown_value(initial)} | {_markdown_value(final)} | {count} |"
        )
    if len(complete) == len(inventory):
        conclusion = (
            f"> Campagne complète : les {len(inventory)} cas scientifiques sont "
            "terminés. Les températures chaudes servent au diagnostic de "
            "communication ; les critères R-hat et ESS utilisent uniquement les "
            "chaînes froides."
        )
    else:
        conclusion = (
            f"> Les conclusions restent provisoires tant que les {len(inventory)} "
            "cas ne sont pas terminés. Les températures chaudes servent au "
            "diagnostic de communication ; les critères R-hat et ESS utilisent "
            "uniquement les chaînes froides."
        )
    lines.extend(
        [
            "",
            conclusion,
            "",
        ]
    )
    return "\n".join(lines)


def refresh_reports(
    config: CampaignConfig, selection: pd.DataFrame, stage: str
) -> None:
    inventory = _inventory(config, selection)
    _atomic_csv(inventory, config.output / "tables" / "case_inventory.csv")
    _atomic_text(config.output / "INVENTAIRE_CAS.md", _inventory_markdown(inventory))
    _atomic_text(
        config.output / "ANALYSE_CUMULATIVE.md",
        _analysis_markdown(inventory, "# Analyse cumulative de la campagne tempered"),
    )
    completed_orders = set(
        inventory.loc[inventory["status"].eq("complete"), "campaign_order"].astype(int)
    )
    prefix = 0
    while prefix + 1 in completed_orders:
        prefix += 1
    boundaries = list(range(10, prefix + 1, 10))
    if prefix == len(inventory):
        boundaries.append(len(inventory))
    for boundary in sorted(set(boundaries)):
        checkpoint = config.output / "checkpoints" / f"CHECKPOINT_{boundary:04d}.md"
        if checkpoint.is_file():
            continue
        subset = inventory.loc[inventory["campaign_order"].le(boundary)].copy()
        title = f"# Checkpoint cumulatif — {boundary} cas planifiés"
        text = _analysis_markdown(subset, title)
        last = subset.tail(10)
        text += "\n## Dernier bloc\n\n"
        text += "| Cas | Classe initiale | Classe finale | USGS | R-hat |\n"
        text += "|---|---|---|---|---:|\n"
        for _, row in last.iterrows():
            text += (
                f"| {row['candidate_key']} | {row['initial_class']} | "
                f"{row['final_class']} | {row['qualified_usgs']} | "
                f"{_markdown_value(row['max_rhat'])} |\n"
            )
        _atomic_text(checkpoint, text)

    controls = []
    for key in CONTROL_KEYS:
        status, ensembles = _case_status(config, key)
        controls.append({"key": key, "status": status, "ensembles": ensembles})
    failures = (
        list((config.output / "failures").glob("*.json"))
        if (config.output / "failures").is_dir()
        else []
    )
    completed = int(inventory["status"].eq("complete").sum())
    pilots = sum(
        _pilot_complete(config.output / "reference", key)
        for key in tuple(CONTROL_KEYS) + tuple(selection["candidate_key"].astype(str))
    )
    ensemble_total = (len(selection) + len(CONTROL_KEYS)) * config.ensembles
    ensemble_complete = sum(
        _ensemble_complete(config.output / "tempered", key, ensemble_id)
        for key in tuple(CONTROL_KEYS) + tuple(selection["candidate_key"].astype(str))
        for ensemble_id in range(1, config.ensembles + 1)
    )
    progress = {
        "updated_at_utc": utc_now(),
        "stage": stage,
        "runner_pid": os.getpid(),
        "pilots_complete": pilots,
        "pilots_total": len(selection) + len(CONTROL_KEYS),
        "ensembles_complete": ensemble_complete,
        "ensembles_total": ensemble_total,
        "science_cases_complete": completed,
        "science_cases_total": len(selection),
        "prefix_complete": prefix,
        "active_failures": len(failures),
        "controls": controls,
    }
    _atomic_json(config.output / "progress.json", progress)
    control_lines = [
        f"- `{row['key']}` : {row['status']} ({row['ensembles']}/{config.ensembles} ensembles)"
        for row in controls
    ]
    lines = [
        "# Progression — campagne USGS tempered complète",
        "",
        f"Mise à jour UTC : `{progress['updated_at_utc']}`  ",
        f"Phase : **{stage}**  ",
        f"Pilotes : **{pilots}/{progress['pilots_total']}**  ",
        f"Ensembles tempered : **{ensemble_complete}/{ensemble_total}**  ",
        f"Cas scientifiques terminés : **{completed}/{len(selection)}**  ",
        f"Préfixe planifié complètement analysé : **{prefix}/{len(selection)}**  ",
        f"Échecs techniques actifs : **{len(failures)}**",
        "",
        "## Contrôles",
        "",
        *control_lines,
        "",
        "Les calculs sont reprenables. Un résultat de cas n'est terminal qu'après écriture des six ensembles, des diagnostics, des figures et du rapport individuel.",
        "",
    ]
    _atomic_text(config.output / "PROGRESSION.md", "\n".join(lines))


def run_pilots(
    config: CampaignConfig, selection: pd.DataFrame, keys: Sequence[str]
) -> list[str]:
    reference = config.output / "reference"
    pending = [key for key in keys if not _pilot_complete(reference, key)]
    tasks = [
        {
            "key": key,
            "source": str(config.source),
            "reference": str(reference),
            "chains": config.ensembles,
            "pilot_steps": config.pilot_steps,
            "burn_in": config.burn_in,
            "proposal_reduction": config.pilot_reduction,
        }
        for key in pending
    ]

    def success(_task: Mapping[str, Any], _result: Mapping[str, Any]) -> None:
        refresh_reports(config, selection, "pilots")

    failed = _run_retry_pool(
        config=config,
        stage="pilot",
        tasks=tasks,
        identity=lambda task: str(task["key"]),
        worker=_pilot_worker,
        on_success=success,
    )
    return [str(task["key"]) for task in failed]


def _all_ensembles_complete(config: CampaignConfig, key: str) -> bool:
    return all(
        _ensemble_complete(config.output / "tempered", key, ensemble_id)
        for ensemble_id in range(1, config.ensembles + 1)
    )


def run_tempered(
    config: CampaignConfig, selection: pd.DataFrame, keys: Sequence[str]
) -> list[str]:
    tempered = config.output / "tempered"
    for key in keys:
        if (
            _all_ensembles_complete(config, key)
            and not _case_result_path(config.output, key).is_file()
        ):
            finalize_case(config, key)
    tasks = [
        {
            "key": key,
            "ensemble_id": ensemble_id,
            "source": str(config.source),
            "reference": str(config.output / "reference"),
            "tempered": str(tempered),
            "temperatures": config.temperatures,
            "samples": config.samples,
            "burn_in": config.burn_in,
            "max_temperature": config.max_temperature,
        }
        for key in keys
        if _pilot_complete(config.output / "reference", key)
        for ensemble_id in range(1, config.ensembles + 1)
        if not _ensemble_complete(tempered, key, ensemble_id)
    ]

    def success(task: Mapping[str, Any], _result: Mapping[str, Any]) -> None:
        key = str(task["key"])
        if _all_ensembles_complete(config, key):
            finalize_case(config, key)
        refresh_reports(config, selection, "tempering")

    failed = _run_retry_pool(
        config=config,
        stage="tempered",
        tasks=tasks,
        identity=lambda task: f"{task['key']}__ensemble_{int(task['ensemble_id']):03d}",
        worker=_tempered_worker,
        on_success=success,
    )
    return [
        f"{task['key']}__ensemble_{int(task['ensemble_id']):03d}" for task in failed
    ]


def _pilot_manifest(config: CampaignConfig, keys: Sequence[str]) -> None:
    complete = {
        key: _sha256(_pilot_marker(config.output / "reference", key))
        for key in keys
        if _pilot_complete(config.output / "reference", key)
    }
    _atomic_json(
        config.output / "pilot_manifest.json",
        {
            "updated_at_utc": utc_now(),
            "complete": len(complete),
            "expected": len(keys),
            "sha256": complete,
        },
    )


def run_campaign(config: CampaignConfig, phase: str) -> int:
    selection = prepare_campaign(config)
    refresh_reports(config, selection, "prepared")
    if phase == "prepare":
        return 0
    science = tuple(selection["candidate_key"].astype(str))
    controls = tuple(CONTROL_KEYS)

    control_pilot_failures = run_pilots(config, selection, controls)
    if phase == "pilots":
        science_pilot_failures = run_pilots(config, selection, science)
        _pilot_manifest(config, controls + science)
        refresh_reports(config, selection, "pilots_complete")
        return int(bool(control_pilot_failures or science_pilot_failures))

    control_tempered_failures = run_tempered(config, selection, controls)
    science_pilot_failures = run_pilots(config, selection, science)
    _pilot_manifest(config, controls + science)
    science_tempered_failures = run_tempered(config, selection, science)
    refresh_reports(config, selection, "finalizing")

    all_keys = controls + science
    incomplete = [
        key for key in all_keys if not _case_result_path(config.output, key).is_file()
    ]
    failures = (
        control_pilot_failures
        + control_tempered_failures
        + science_pilot_failures
        + science_tempered_failures
    )
    if incomplete or failures:
        _atomic_json(
            config.output / "run_incomplete.json",
            {
                "updated_at_utc": utc_now(),
                "incomplete_cases": incomplete,
                "failed_tasks_this_run": failures,
            },
        )
        refresh_reports(config, selection, "retry_required")
        return 1
    _atomic_text(
        config.output / "COMPLETE.marker",
        f"Campaign completed at {utc_now()}\n",
    )
    refresh_reports(config, selection, "complete")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--audit", type=Path, required=True)
    parser.add_argument("--recent-mh", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--ensembles", type=int, default=6)
    parser.add_argument("--temperatures", type=int, default=6)
    parser.add_argument("--samples", type=int, default=2_150)
    parser.add_argument("--burn-in", type=float, default=0.2)
    parser.add_argument("--max-temperature", type=float, default=100.0)
    parser.add_argument("--pilot-steps", type=int, default=1_500)
    parser.add_argument("--pilot-reduction", type=float, default=0.25)
    parser.add_argument("--retries-per-run", type=int, default=3)
    parser.add_argument("--phase", choices=("prepare", "pilots", "all"), default="all")
    args = parser.parse_args(argv)
    config = CampaignConfig(
        source=args.source.resolve(),
        audit=args.audit.resolve(),
        recent_mh=args.recent_mh.resolve(),
        output=args.output.resolve(),
        workers=args.workers,
        ensembles=args.ensembles,
        temperatures=args.temperatures,
        samples=args.samples,
        burn_in=args.burn_in,
        max_temperature=args.max_temperature,
        pilot_steps=args.pilot_steps,
        pilot_reduction=args.pilot_reduction,
        retries_per_run=args.retries_per_run,
    )
    if not 1 <= config.workers <= 12:
        raise ValueError("workers must be between 1 and 12 on this workstation")
    if config.ensembles < 2 or config.temperatures < 2 or config.samples < 4:
        raise ValueError("invalid tempering controls")
    return run_campaign(config, args.phase)


if __name__ == "__main__":
    raise SystemExit(main())
