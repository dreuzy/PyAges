# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1
# pyright: reportArgumentType=false

"""Compare MH production proposals on a frozen set of prepared USGS cases.

The benchmark is intentionally separate from the historical USGS article
campaign.  It shares one componentwise pilot between all proposal candidates,
uses paired production seeds, writes only below ``--output``, and can resume an
interrupted run exactly after validating its immutable protocol.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import platform
import subprocess
import sys
import time
import traceback
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Mapping, Sequence, cast

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from pyages.calibration.methods.mh import (  # noqa: E402
    MetropolisHastings,
    MHConfig,
    MHProposalConfig,
)
from pyages.calibration.methods.mh.pilot import (  # noqa: E402
    automatic_proposal_multiplier,
    pooled_within_chain_covariance,
)
from pyages.calibration.methods.mh.transforms import (  # noqa: E402
    bounded_logit_from_lpm,
)
from scripts.article.usgs import objective, runtime  # noqa: E402
from scripts.article.usgs.common import (  # noqa: E402
    json_value,
    sha256_file,
    write_json,
)

HISTORICAL_FAILURE_SENTINEL = "CVALPAS1-05__L1085"
PRIMES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)


@dataclass(frozen=True, slots=True)
class Candidate:
    """One fixed production proposal learned from the common pilot."""

    name: str
    strategy: str
    coordinates: str
    step_size_multipliers: tuple[float, ...] | None = None
    step_size_probabilities: tuple[float, ...] | None = None

    def proposal_config(self) -> MHProposalConfig:
        """Return the same validated proposal controls used by YAML runs."""
        return MHProposalConfig(
            strategy=self.strategy,
            coordinates=self.coordinates,
            step_size_multipliers=self.step_size_multipliers,
            step_size_probabilities=self.step_size_probabilities,
        )


CANDIDATES = (
    Candidate("physical_single", "single_step_size", "physical"),
    Candidate(
        "physical_multiple",
        "multiple_step_sizes",
        "physical",
        (0.25, 1.0, 3.0),
        (0.2, 0.7, 0.1),
    ),
    Candidate(
        "physical_multiple_compact",
        "multiple_step_sizes",
        "physical",
        (0.5, 1.0, 2.0),
        (0.15, 0.75, 0.1),
    ),
    Candidate("bounded_logit_single", "single_step_size", "bounded_logit"),
    Candidate(
        "bounded_logit_multiple",
        "multiple_step_sizes",
        "bounded_logit",
        (0.25, 1.0, 3.0),
        (0.2, 0.7, 0.1),
    ),
    Candidate(
        "bounded_logit_multiple_compact",
        "multiple_step_sizes",
        "bounded_logit",
        (0.5, 1.0, 2.0),
        (0.15, 0.75, 0.1),
    ),
)


@dataclass(frozen=True, slots=True)
class BenchmarkControls:
    """Scientific and operational controls passed to a case worker."""

    source: Path
    output: Path
    chains: int
    pilot_steps: int
    production_steps: int
    burn_in: float
    thinning: int
    proposal_reduction: float


def _git_output(*arguments: str) -> str:
    result = subprocess.run(
        ("git", *arguments),
        cwd=ROOT,
        check=False,
        capture_output=True,
        text=True,
    )
    return result.stdout.strip() if result.returncode == 0 else ""


def _halton(index: int, base: int) -> float:
    result = 0.0
    factor = 1.0
    value = index
    while value:
        factor /= base
        result += factor * (value % base)
        value //= base
    return result


def deterministic_starts(
    names: Sequence[str],
    ranges: Mapping[str, Sequence[float]],
    published: Mapping[str, float],
    chains: int,
) -> tuple[dict[str, float], ...]:
    """Return the published start and deterministic interior Halton starts."""
    if chains < 2:
        raise ValueError("chains must be at least 2")
    if len(names) > len(PRIMES):
        raise ValueError(f"unsupported parameter dimension {len(names)}")
    starts = [dict(published)]
    for sequence_index in range(1, chains):
        start: dict[str, float] = {}
        for dimension, name in enumerate(names):
            low, high = map(float, ranges[name])
            fraction = 0.10 + 0.80 * _halton(sequence_index, PRIMES[dimension])
            start[name] = low + fraction * (high - low)
        starts.append(start)
    return tuple(starts)


def load_selection(
    path: Path,
    *,
    include_historical_failure: bool = False,
) -> tuple[str, ...]:
    """Load a unique ordered candidate-key selection from a prior audit CSV."""
    frame = pd.read_csv(path)
    if "candidate_key" not in frame:
        raise ValueError(f"selection has no candidate_key column: {path}")
    keys = tuple(str(value) for value in frame["candidate_key"])
    if not keys or len(set(keys)) != len(keys):
        raise ValueError("selection candidate keys must be non-empty and unique")
    if include_historical_failure and HISTORICAL_FAILURE_SENTINEL not in keys:
        keys += (HISTORICAL_FAILURE_SENTINEL,)
    return keys


def _effective_case_path(source: Path, key: str) -> tuple[Path, str]:
    overlay = source / "inputs" / "uz_overlay" / "cases" / key / "case.json"
    if overlay.is_file():
        return overlay, "task_local_uz_overlay"
    base = source / "inputs" / "cases" / key / "case.json"
    if not base.is_file():
        raise FileNotFoundError(base)
    return base, "frozen_source"


def _load_case(source: Path, key: str) -> tuple[dict[str, Any], Path, str]:
    path, variant = _effective_case_path(source, key)
    return json.loads(path.read_text(encoding="utf-8")), path, variant


def _source_hashes(
    source: Path,
    keys: Sequence[str],
    selection: Path,
) -> dict[str, str]:
    paths = (
        Path(__file__).resolve(),
        ROOT / "scripts" / "article" / "usgs" / "objective.py",
        ROOT / "scripts" / "article" / "usgs" / "runtime.py",
        ROOT / "pyages" / "calibration" / "methods" / "mh" / "config.py",
        ROOT / "pyages" / "calibration" / "methods" / "mh" / "pilot.py",
        ROOT / "pyages" / "calibration" / "methods" / "mh" / "proposals.py",
        ROOT / "pyages" / "calibration" / "methods" / "mh" / "sampler.py",
        ROOT / "pyages" / "calibration" / "methods" / "mh" / "transforms.py",
    )
    hashes = {path.relative_to(ROOT).as_posix(): sha256_file(path) for path in paths}
    hashes["selection"] = sha256_file(selection)
    manifest = source / "prepared_inputs_manifest.json"
    if manifest.is_file():
        hashes["prepared_inputs_manifest"] = sha256_file(manifest)
    for key in keys:
        case_path, _ = _effective_case_path(source, key)
        hashes[f"case:{key}"] = sha256_file(case_path)
    return hashes


def build_protocol(
    *,
    source: Path,
    selection: Path,
    keys: Sequence[str],
    candidates: Sequence[Candidate],
    controls: BenchmarkControls,
    workers: int,
) -> dict[str, Any]:
    """Build the immutable benchmark protocol used for exact resume checks."""
    return {
        "format_version": 1,
        "purpose": "paired USGS MH proposal benchmark",
        "source": str(source.resolve()),
        "selection": str(selection.resolve()),
        "keys": list(keys),
        "selection_case_count": len(keys),
        "candidates": [asdict(candidate) for candidate in candidates],
        "chains": controls.chains,
        "pilot_steps": controls.pilot_steps,
        "production_steps": controls.production_steps,
        "burn_in": controls.burn_in,
        "thinning": controls.thinning,
        "proposal_reduction": controls.proposal_reduction,
        "proposal_multiplier": "proposal_reduction * 2.38/sqrt(dimension)",
        "pilot": "one shared native componentwise pilot per case",
        "workers": workers,
        "usgs_gate": {"max_rhat": 1.10, "min_bulk_ess": 100, "min_tail_ess": 100},
        "strict_gate": {
            "max_rhat": 1.01,
            "min_bulk_ess": 300,
            "min_tail_ess": 300,
        },
        "likelihood": objective.RelativeL1PercentLikelihood().to_dict(),
        "python": platform.python_version(),
        "numpy": np.__version__,
        "pandas": pd.__version__,
        "git_head": _git_output("rev-parse", "HEAD"),
        "git_status": _git_output("status", "--porcelain=v1").splitlines(),
        "source_sha256": _source_hashes(source, keys, selection),
    }


def _write_or_validate_protocol(output: Path, protocol: Mapping[str, Any]) -> None:
    """Allow an exact resume and reject protocol drift in an existing output."""
    path = output / "protocol.json"
    normalized = cast(dict[str, Any], json_value(protocol))
    if path.is_file():
        if json.loads(path.read_text(encoding="utf-8")) != normalized:
            raise ValueError(f"output already contains a different protocol: {path}")
        return
    write_json(path, normalized, canonical=True)


def _atomic_csv(frame: pd.DataFrame, path: Path, **kwargs: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    frame.to_csv(temporary, index=False, **kwargs)
    temporary.replace(path)


def _chain_paths(
    output: Path,
    key: str,
    stage: str,
    chain_id: int,
    candidate: str | None = None,
) -> tuple[Path, Path]:
    root = output / "runs" / key
    root = root / "pilot" if candidate is None else root / candidate / stage
    root = root / "chains"
    return root / f"chain_{chain_id:03d}.csv.gz", root / f"chain_{chain_id:03d}.json"


def _augment_frame(problem: Any, frame: pd.DataFrame, chain_id: int) -> pd.DataFrame:
    result = frame.copy()
    result.insert(0, "retained_draw", np.arange(1, len(result) + 1))
    result.insert(0, "chain_id", chain_id)
    observation_keys = list(problem.observations.observation_keys())
    observed, errors = problem.prepared_observation_arrays()
    modeled = result[observation_keys].to_numpy(dtype=float)
    result["relative_l1_percent"] = np.square(
        result["obj_function"].to_numpy(dtype=float)
    ) * len(observed)
    result["relative_l1"] = result["relative_l1_percent"] / 100.0
    result["chi_square"] = np.sum(
        np.square((modeled - np.asarray(observed)) / np.asarray(errors)), axis=1
    )
    result["log_target"] = -0.5 * result["relative_l1_percent"]
    return result


def _run_or_load_chain(
    *,
    key: str,
    source: Path,
    output: Path,
    stage: str,
    chain_id: int,
    config: MHConfig,
    candidate: str | None,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    csv_path, json_path = _chain_paths(
        output, key, stage, chain_id, candidate=candidate
    )
    if csv_path.is_file() and json_path.is_file():
        return (
            pd.read_csv(csv_path, compression="gzip"),
            json.loads(json_path.read_text(encoding="utf-8")),
        )
    case, _, _ = _load_case(source, key)
    label = "pilot" if candidate is None else candidate
    problem = runtime.build_problem(
        source,
        case,
        output / "runs" / key / label / "runtime" / f"chain_{chain_id:03d}",
    )
    if problem.lpm is None:
        raise RuntimeError("prepared USGS problem has no LPM")
    started = time.perf_counter()
    sampler = MetropolisHastings(
        config,
        likelihood_spec=objective.RelativeL1PercentLikelihood(),
    )
    samples = sampler.run(problem)
    runtime_seconds = time.perf_counter() - started
    frame = _augment_frame(problem, samples.frame, chain_id)
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    temporary = csv_path.with_name(csv_path.name + ".tmp")
    frame.to_csv(
        temporary,
        index=False,
        float_format="%.17g",
        compression={"method": "gzip", "mtime": 0},
    )
    temporary.replace(csv_path)
    names = list(problem.lpm.get_param_names())
    best = frame.loc[frame["relative_l1_percent"].idxmin()]
    metadata = sampler.result_metadata()
    summary = {
        "candidate_key": key,
        "candidate": candidate,
        "stage": stage,
        "chain_id": chain_id,
        "seed": config.seed,
        "initial_parameters": dict(config.initial_params or {}),
        "final_parameters": {name: float(frame.iloc[-1][name]) for name in names},
        "best_parameters": {name: float(best[name]) for name in names},
        "retained_draws": len(frame),
        "minimum_relative_l1_percent": float(frame["relative_l1_percent"].min()),
        "median_relative_l1_percent": float(frame["relative_l1_percent"].median()),
        "runtime_seconds": runtime_seconds,
        **metadata,
        "csv_sha256": sha256_file(csv_path),
    }
    write_json(json_path, summary)
    return frame, cast(dict[str, Any], json_value(summary))


def _pilot(
    key: str,
    controls: BenchmarkControls,
) -> tuple[
    list[pd.DataFrame],
    list[dict[str, Any]],
    list[str],
    dict[str, tuple[float, float]],
    np.ndarray,
    np.ndarray,
]:
    marker = controls.output / "runs" / key / "pilot" / "pilot_complete.json"
    case, case_path, input_variant = _load_case(controls.source, key)
    problem = runtime.build_problem(
        controls.source,
        case,
        controls.output / "runs" / key / "pilot" / "runtime" / "protocol",
    )
    if problem.lpm is None:
        raise RuntimeError("prepared USGS problem has no LPM")
    names = list(problem.lpm.get_param_names())
    ranges: dict[str, tuple[float, float]] = {}
    for name in names:
        low, high = problem.lpm.get_calibration_range(name)
        ranges[name] = (float(low), float(high))
    starts = deterministic_starts(
        names,
        ranges,
        runtime.published_free(case),
        controls.chains,
    )
    frames: list[pd.DataFrame] = []
    summaries: list[dict[str, Any]] = []
    for chain_id, start in enumerate(starts, start=1):
        config = MHConfig(
            nsteps=controls.pilot_steps,
            burn_in=controls.burn_in,
            thinning=1,
            prior_option=False,
            likelihood=True,
            seed=objective.chain_seed(key, "pilot", chain_id),
            initial_params=start,
            record_trajectory=False,
            display_traj=False,
            display_text=False,
            derive_moments=False,
            proposal_kind="componentwise",
            componentwise_source="model",
            max_convolution_error_rejections=0,
        )
        frame, summary = _run_or_load_chain(
            key=key,
            source=controls.source,
            output=controls.output,
            stage="pilot",
            chain_id=chain_id,
            config=config,
            candidate=None,
        )
        frames.append(frame)
        summaries.append(summary)
    matrices = [frame[names].to_numpy(dtype=float) for frame in frames]
    physical_covariance = pooled_within_chain_covariance(
        matrices, relative_ridge=1.0e-6
    )
    transform = bounded_logit_from_lpm(problem.lpm)
    transformed = [transform.forward_matrix(matrix) for matrix in matrices]
    bounded_logit_covariance = pooled_within_chain_covariance(
        transformed, relative_ridge=1.0e-6
    )
    write_json(
        marker,
        {
            "candidate_key": key,
            "case_path": str(case_path),
            "case_sha256": sha256_file(case_path),
            "input_variant": input_variant,
            "free_parameters": names,
            "parameter_ranges": ranges,
            "initial_states": starts,
            "final_states": [summary["final_parameters"] for summary in summaries],
            "physical_covariance": physical_covariance,
            "bounded_logit_covariance": bounded_logit_covariance,
            "proposal_multiplier": controls.proposal_reduction
            * automatic_proposal_multiplier(len(names)),
            "pilot_target_evaluations": sum(
                int(summary["target_evaluations"]) for summary in summaries
            ),
        },
    )
    return (
        frames,
        summaries,
        names,
        ranges,
        physical_covariance,
        bounded_logit_covariance,
    )


def _diagnostics(
    frames: list[pd.DataFrame],
    names: list[str],
    moment_names: list[str],
) -> list[dict[str, Any]]:
    rows = objective.diagnostic_rows(frames, names, moment_names)
    for row in rows:
        included = bool(row["included_in_qualification"])
        rhat = float(cast(Any, row["rhat"]))
        bulk = float(cast(Any, row["bulk_ess"]))
        tail = float(cast(Any, row["tail_ess"]))
        row["passes_usgs"] = bool(
            not included or (rhat <= 1.10 and bulk >= 100.0 and tail >= 100.0)
        )
        row["passes_strict"] = bool(
            not included or (rhat <= 1.01 and bulk >= 300.0 and tail >= 300.0)
        )
    return rows


def _candidate_run(
    key: str,
    candidate: Candidate,
    controls: BenchmarkControls,
    pilot_summaries: list[dict[str, Any]],
    names: list[str],
    ranges: Mapping[str, tuple[float, float]],
    physical_covariance: np.ndarray,
    bounded_logit_covariance: np.ndarray,
) -> tuple[dict[str, Any], list[dict[str, Any]], list[dict[str, Any]]]:
    destination = controls.output / "runs" / key / candidate.name
    marker = destination / "benchmark_complete.json"
    if marker.is_file():
        payload = json.loads(marker.read_text(encoding="utf-8"))
        return payload["summary"], payload["diagnostics"], payload["components"]
    proposal = candidate.proposal_config()
    covariance = (
        physical_covariance
        if proposal.coordinates == "physical"
        else bounded_logit_covariance
    )
    covariance_tuple = tuple(tuple(float(value) for value in row) for row in covariance)
    multiplier = controls.proposal_reduction * automatic_proposal_multiplier(len(names))
    frames: list[pd.DataFrame] = []
    chain_summaries: list[dict[str, Any]] = []
    for chain_id, pilot_summary in enumerate(pilot_summaries, start=1):
        config = MHConfig(
            nsteps=controls.production_steps,
            burn_in=controls.burn_in,
            thinning=controls.thinning,
            prior_option=False,
            likelihood=True,
            seed=objective.chain_seed(key, "production", chain_id),
            initial_params=cast(Mapping[str, float], pilot_summary["final_parameters"]),
            record_trajectory=False,
            display_traj=False,
            display_text=False,
            derive_moments=True,
            proposal_kind=proposal.kernel_kind,
            proposal_covariance=covariance_tuple,
            proposal_multiplier=multiplier,
            proposal_coordinates=proposal.coordinates,
            step_size_multipliers=proposal.step_size_multipliers,
            step_size_probabilities=proposal.step_size_probabilities,
            max_convolution_error_rejections=0,
        )
        frame, summary = _run_or_load_chain(
            key=key,
            source=controls.source,
            output=controls.output,
            stage="production",
            chain_id=chain_id,
            config=config,
            candidate=candidate.name,
        )
        frames.append(frame)
        chain_summaries.append(summary)
    case, _, input_variant = _load_case(controls.source, key)
    problem = runtime.build_problem(
        controls.source,
        case,
        destination / "runtime" / "analysis",
    )
    if problem.lpm is None:
        raise RuntimeError("prepared USGS problem has no LPM")
    diagnostics = _diagnostics(frames, names, list(problem.lpm.moments_name()))
    included = [row for row in diagnostics if row["included_in_qualification"]]
    pooled = pd.concat(frames, ignore_index=True)
    widths = {name: ranges[name][1] - ranges[name][0] for name in names}
    boundary_contact = any(
        float(pooled[name].quantile(0.025)) <= ranges[name][0] + 0.025 * widths[name]
        or float(pooled[name].quantile(0.975)) >= ranges[name][1] - 0.025 * widths[name]
        for name in names
    )
    production_evaluations = sum(
        int(summary["target_evaluations"]) for summary in chain_summaries
    )
    pilot_evaluations = sum(
        int(summary["target_evaluations"]) for summary in pilot_summaries
    )
    total_evaluations = production_evaluations + pilot_evaluations
    min_bulk = min(float(row["bulk_ess"]) for row in included)
    min_tail = min(float(row["tail_ess"]) for row in included)
    summary = {
        "candidate_key": key,
        "input_variant": input_variant,
        "candidate": candidate.name,
        "proposal_strategy": candidate.strategy,
        "proposal_coordinates": candidate.coordinates,
        "step_size_multipliers": candidate.step_size_multipliers,
        "step_size_probabilities": candidate.step_size_probabilities,
        "chains": controls.chains,
        "pilot_steps": controls.pilot_steps,
        "production_steps": controls.production_steps,
        "retained_draws_total": len(pooled),
        "qualified_usgs": bool(
            included and all(row["passes_usgs"] for row in included)
        ),
        "qualified_strict": bool(
            included and all(row["passes_strict"] for row in included)
        ),
        "max_rhat": max(float(row["rhat"]) for row in included),
        "min_bulk_ess": min_bulk,
        "min_tail_ess": min_tail,
        "min_bulk_ess_per_target_evaluation": min_bulk / total_evaluations,
        "min_tail_ess_per_target_evaluation": min_tail / total_evaluations,
        "acceptance_rate_min": min(
            float(summary["acceptance_rate"]) for summary in chain_summaries
        ),
        "acceptance_rate_mean": float(
            np.mean([summary["acceptance_rate"] for summary in chain_summaries])
        ),
        "acceptance_rate_max": max(
            float(summary["acceptance_rate"]) for summary in chain_summaries
        ),
        "pilot_target_evaluations": pilot_evaluations,
        "production_target_evaluations": production_evaluations,
        "total_target_evaluations": total_evaluations,
        "runtime_seconds_sum": float(
            sum(float(summary["runtime_seconds"]) for summary in chain_summaries)
        ),
        "convolution_error_rejections": sum(
            int(summary["convolution_error_rejections"]) for summary in chain_summaries
        ),
        "transform_coordinate_rejections": sum(
            int(summary.get("transform_coordinate_rejections", 0))
            for summary in chain_summaries
        ),
        "minimum_relative_l1_percent": float(pooled["relative_l1_percent"].min()),
        "median_relative_l1_percent": float(pooled["relative_l1_percent"].median()),
        "boundary_contact": boundary_contact,
    }
    diagnostic_rows = [
        {"candidate_key": key, "candidate": candidate.name, **row}
        for row in diagnostics
    ]
    component_rows = [
        {
            "candidate_key": key,
            "candidate": candidate.name,
            "chain_id": summary["chain_id"],
            "metric": metric,
            "value": value,
        }
        for summary in chain_summaries
        for metric, value in summary.items()
        if metric.startswith("proposal_component_")
    ]
    payload = {
        "summary": summary,
        "diagnostics": diagnostic_rows,
        "components": component_rows,
    }
    write_json(marker, payload)
    return (
        cast(dict[str, Any], json_value(summary)),
        cast(list[dict[str, Any]], json_value(diagnostic_rows)),
        cast(list[dict[str, Any]], json_value(component_rows)),
    )


def _failure(
    output: Path,
    key: str,
    stage: str,
    candidate: str | None,
    error: BaseException,
) -> dict[str, Any]:
    row = {
        "candidate_key": key,
        "stage": stage,
        "candidate": candidate,
        "error_type": type(error).__name__,
        "error": repr(error),
        "traceback": traceback.format_exc(),
    }
    label = candidate or stage
    write_json(output / "failures" / f"{key}__{label}.json", row)
    return row


def _case_worker(
    key: str,
    candidates: tuple[Candidate, ...],
    controls: BenchmarkControls,
) -> dict[str, list[dict[str, Any]]]:
    result: dict[str, list[dict[str, Any]]] = {
        "summaries": [],
        "diagnostics": [],
        "components": [],
        "failures": [],
    }
    try:
        (
            _pilot_frames,
            pilot_summaries,
            names,
            ranges,
            physical_covariance,
            bounded_logit_covariance,
        ) = _pilot(key, controls)
    except Exception as error:
        result["failures"].append(_failure(controls.output, key, "pilot", None, error))
        return result
    for candidate in candidates:
        try:
            summary, diagnostics, components = _candidate_run(
                key,
                candidate,
                controls,
                pilot_summaries,
                names,
                ranges,
                physical_covariance,
                bounded_logit_covariance,
            )
            result["summaries"].append(summary)
            result["diagnostics"].extend(diagnostics)
            result["components"].extend(components)
        except Exception as error:
            result["failures"].append(
                _failure(controls.output, key, "production", candidate.name, error)
            )
    return result


def _aggregate_candidates(
    summaries: Sequence[Mapping[str, Any]],
    failures: Sequence[Mapping[str, Any]],
    candidates: Sequence[Candidate],
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Build candidate totals and paired differences from the physical baseline."""
    frame = pd.DataFrame(summaries)
    failure_frame = pd.DataFrame(failures)
    rows: list[dict[str, Any]] = []
    improvements: list[dict[str, Any]] = []
    baseline = (
        frame.loc[frame["candidate"] == "physical_single"].set_index("candidate_key")
        if not frame.empty
        else pd.DataFrame()
    )
    for candidate in candidates:
        selected = (
            frame.loc[frame["candidate"] == candidate.name]
            if not frame.empty
            else pd.DataFrame()
        )
        candidate_failures = (
            failure_frame.loc[failure_frame["candidate"] == candidate.name]
            if not failure_frame.empty and "candidate" in failure_frame
            else pd.DataFrame()
        )
        paired = 0
        improved = 0
        degraded = 0
        if not selected.empty and not baseline.empty:
            for record in selected.to_dict(orient="records"):
                key = str(record["candidate_key"])
                if key not in baseline.index:
                    continue
                base = baseline.loc[key]
                paired += 1
                is_improved = bool(record["qualified_usgs"]) and not bool(
                    base["qualified_usgs"]
                )
                is_degraded = not bool(record["qualified_usgs"]) and bool(
                    base["qualified_usgs"]
                )
                improved += int(is_improved)
                degraded += int(is_degraded)
                improvements.append(
                    {
                        "candidate_key": key,
                        "candidate": candidate.name,
                        "baseline_qualified_usgs": bool(base["qualified_usgs"]),
                        "candidate_qualified_usgs": bool(record["qualified_usgs"]),
                        "qualification_improved": is_improved,
                        "qualification_degraded": is_degraded,
                        "delta_max_rhat": float(record["max_rhat"])
                        - float(base["max_rhat"]),
                        "bulk_ess_ratio": float(record["min_bulk_ess"])
                        / max(float(base["min_bulk_ess"]), np.finfo(float).tiny),
                        "tail_ess_ratio": float(record["min_tail_ess"])
                        / max(float(base["min_tail_ess"]), np.finfo(float).tiny),
                    }
                )
        rows.append(
            {
                "candidate": candidate.name,
                "successful_cases": len(selected),
                "failed_cases": len(candidate_failures),
                "qualified_usgs_cases": (
                    int(selected["qualified_usgs"].sum()) if not selected.empty else 0
                ),
                "qualified_strict_cases": (
                    int(selected["qualified_strict"].sum()) if not selected.empty else 0
                ),
                "paired_with_baseline": paired,
                "qualification_improved_cases": improved,
                "qualification_degraded_cases": degraded,
                "median_max_rhat": (
                    float(selected["max_rhat"].median())
                    if not selected.empty
                    else math.nan
                ),
                "median_min_bulk_ess": (
                    float(selected["min_bulk_ess"].median())
                    if not selected.empty
                    else math.nan
                ),
                "median_min_tail_ess": (
                    float(selected["min_tail_ess"].median())
                    if not selected.empty
                    else math.nan
                ),
                "median_acceptance_rate": (
                    float(selected["acceptance_rate_mean"].median())
                    if not selected.empty
                    else math.nan
                ),
            }
        )
    return pd.DataFrame(rows), pd.DataFrame(improvements)


def _write_tables(
    output: Path,
    results: Mapping[str, list[dict[str, Any]]],
    candidates: Sequence[Candidate],
) -> None:
    summaries = results["summaries"]
    failures = results["failures"]
    _atomic_csv(pd.DataFrame(summaries), output / "case_candidate_summary.csv")
    _atomic_csv(pd.DataFrame(results["diagnostics"]), output / "diagnostic_summary.csv")
    _atomic_csv(
        pd.DataFrame(results["components"]), output / "proposal_component_summary.csv"
    )
    _atomic_csv(pd.DataFrame(failures), output / "failures.csv")
    aggregate, improvements = _aggregate_candidates(summaries, failures, candidates)
    _atomic_csv(aggregate, output / "candidate_summary.csv")
    _atomic_csv(improvements, output / "paired_improvements.csv")


def _validate_benchmark_controls(
    *,
    workers: int,
    chains: int,
    pilot_steps: int,
    production_steps: int,
    burn_in: float,
    thinning: int,
    candidates: Sequence[Candidate],
) -> None:
    """Reject unsafe or diagnostically unusable campaign controls."""
    if not 1 <= workers <= 64:
        raise ValueError("workers must be between 1 and 64")
    if chains < 2:
        raise ValueError("chains must be at least 2")
    if pilot_steps < 4:
        raise ValueError("pilot_steps must be at least 4")
    if production_steps < 20:
        raise ValueError("production_steps must be at least 20")
    if not 0.0 <= burn_in < 1.0:
        raise ValueError("burn_in must be in [0, 1)")
    if thinning < 1:
        raise ValueError("thinning must be positive")
    if not candidates or len({candidate.name for candidate in candidates}) != len(
        candidates
    ):
        raise ValueError("candidates must be non-empty with unique names")


def run_benchmark(
    *,
    source: Path,
    selection: Path,
    output: Path,
    candidates: tuple[Candidate, ...] = CANDIDATES,
    workers: int = 8,
    chains: int = 6,
    pilot_steps: int = 1_500,
    production_steps: int = 5_000,
    burn_in: float = 0.2,
    thinning: int = 5,
    proposal_reduction: float = 0.25,
    include_historical_failure: bool = False,
    max_cases: int | None = None,
) -> dict[str, list[dict[str, Any]]]:
    """Run or resume all selected cases using a bounded process pool."""
    _validate_benchmark_controls(
        workers=workers,
        chains=chains,
        pilot_steps=pilot_steps,
        production_steps=production_steps,
        burn_in=burn_in,
        thinning=thinning,
        candidates=candidates,
    )
    keys = load_selection(
        selection,
        include_historical_failure=include_historical_failure,
    )
    if max_cases is not None:
        if max_cases < 1:
            raise ValueError("max_cases must be positive")
        keys = keys[:max_cases]
    controls = BenchmarkControls(
        source=source.resolve(),
        output=output.resolve(),
        chains=chains,
        pilot_steps=pilot_steps,
        production_steps=production_steps,
        burn_in=burn_in,
        thinning=thinning,
        proposal_reduction=proposal_reduction,
    )
    protocol = build_protocol(
        source=source,
        selection=selection,
        keys=keys,
        candidates=candidates,
        controls=controls,
        workers=workers,
    )
    _write_or_validate_protocol(output, protocol)
    results: dict[str, list[dict[str, Any]]] = {
        "summaries": [],
        "diagnostics": [],
        "components": [],
        "failures": [],
    }
    with ProcessPoolExecutor(max_workers=workers) as executor:
        futures = {
            executor.submit(_case_worker, key, candidates, controls): key
            for key in keys
        }
        for completed, future in enumerate(as_completed(futures), start=1):
            key = futures[future]
            try:
                case_result = future.result()
            except Exception as error:
                case_result = {
                    "summaries": [],
                    "diagnostics": [],
                    "components": [],
                    "failures": [_failure(output, key, "worker", None, error)],
                }
            for category in results:
                results[category].extend(case_result[category])
            _write_tables(output, results, candidates)
            print(
                json.dumps(
                    {
                        "completed_cases": completed,
                        "total_cases": len(keys),
                        "candidate_key": key,
                        "successful_candidates": len(case_result["summaries"]),
                        "failures": len(case_result["failures"]),
                    }
                ),
                flush=True,
            )
    return results


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--selection", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--chains", type=int, default=6)
    parser.add_argument("--pilot-steps", type=int, default=1_500)
    parser.add_argument("--production-steps", type=int, default=5_000)
    parser.add_argument("--burn-in", type=float, default=0.2)
    parser.add_argument("--thinning", type=int, default=5)
    parser.add_argument("--proposal-reduction", type=float, default=0.25)
    parser.add_argument("--max-cases", type=int)
    parser.add_argument("--include-historical-failure", action="store_true")
    parser.add_argument(
        "--candidate",
        choices=tuple(candidate.name for candidate in CANDIDATES),
        action="append",
    )
    args = parser.parse_args(argv)
    selected = (
        CANDIDATES
        if not args.candidate
        else tuple(
            candidate
            for candidate in CANDIDATES
            if candidate.name in set(args.candidate)
        )
    )
    run_benchmark(
        source=args.source,
        selection=args.selection,
        output=args.output,
        candidates=selected,
        workers=args.workers,
        chains=args.chains,
        pilot_steps=args.pilot_steps,
        production_steps=args.production_steps,
        burn_in=args.burn_in,
        thinning=args.thinning,
        proposal_reduction=args.proposal_reduction,
        include_historical_failure=args.include_historical_failure,
        max_cases=args.max_cases,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
