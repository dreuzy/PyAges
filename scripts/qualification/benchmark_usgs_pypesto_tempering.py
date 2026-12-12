# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Qualify pyPESTO adaptive parallel tempering on frozen USGS cases.

This optional experiment reuses the pilot states and covariance from
``benchmark_usgs_mh_proposals.py``.  It deliberately keeps pyPESTO outside the
PyAges runtime dependencies and writes every artifact below ``--output``.
Independent tempered ensembles provide the cold chains required for R-hat;
the total number of proposal attempts can therefore be matched to the native
MH benchmark.
"""

# pyright: reportMissingImports=false, reportArgumentType=false

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import platform
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from copy import deepcopy
from dataclasses import dataclass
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

try:
    import pypesto
    from pypesto import Objective, Problem
    from pypesto.sample import (
        AdaptiveMetropolisSampler,
        AdaptiveParallelTemperingSampler,
    )
except ImportError as error:  # pragma: no cover - exercised in the optional env
    raise SystemExit(
        "This qualification needs the optional package pypesto==0.8.0. "
        "Run it from an isolated environment; do not add pyPESTO to the "
        "mandatory PyAges dependencies."
    ) from error

from pyages.calibration.methods.mh.diagnostics import (  # noqa: E402
    bulk_ess,
    split_rhat,
    tail_ess,
)
from pyages.calibration.posterior import PosteriorTarget  # noqa: E402
from pyages.convolution.errors import ConvolutionError  # noqa: E402
from scripts.article.usgs import objective as usgs_objective  # noqa: E402
from scripts.article.usgs import runtime as usgs_runtime  # noqa: E402

DEFAULT_CASES = ("BISCPAS1-07__L7", "BISCPAS1-25__L25")


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest().upper()


def _write_json(path: Path, payload: Mapping[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(
        json.dumps(payload, indent=2, sort_keys=True, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    temporary.replace(path)


def _write_csv(frame: pd.DataFrame, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    frame.to_csv(temporary, index=False, float_format="%.17g")
    temporary.replace(path)


def _case_path(source: Path, key: str) -> Path:
    overlay = source / "inputs" / "uz_overlay" / "cases" / key / "case.json"
    if overlay.is_file():
        return overlay
    path = source / "inputs" / "cases" / key / "case.json"
    if not path.is_file():
        raise FileNotFoundError(path)
    return path


class NegativeLogPosterior:
    """Pickleable pyPESTO objective backed by the prepared PyAges target."""

    def __init__(self, target: PosteriorTarget) -> None:
        self.target = target
        self.evaluations = 0
        self.failed_evaluations = 0

    def __call__(self, values: np.ndarray) -> float:
        self.evaluations += 1
        try:
            evaluation = self.target.evaluate_sampler_prepared(
                np.asarray(values, dtype=float).tolist()
            )
        except (ConvolutionError, ArithmeticError, ValueError):
            self.failed_evaluations += 1
            return math.inf
        if not math.isfinite(evaluation.log_posterior):
            self.failed_evaluations += 1
            return math.inf
        return -float(evaluation.log_posterior)


class InstrumentedAdaptiveMetropolisSampler(AdaptiveMetropolisSampler):
    """Record proposal acceptance without changing pyPESTO transitions."""

    def __init__(self, options: dict[str, Any] | None = None) -> None:
        super().__init__(options=options)
        self.proposal_attempts = 0
        self.proposal_acceptances = 0

    def _perform_step(
        self,
        x: np.ndarray,
        lpost: np.ndarray,
        lprior: np.ndarray,
        beta: float,
    ):
        previous = np.array(x, dtype=float, copy=True)
        state = super()._perform_step(x, lpost, lprior, beta)
        self.proposal_attempts += 1
        if not np.array_equal(previous, state[0]):
            self.proposal_acceptances += 1
        return state


class InstrumentedAdaptiveParallelTemperingSampler(AdaptiveParallelTemperingSampler):
    """Retain swap, temperature, and replica-flow histories from pyPESTO."""

    def initialize(self, problem: Problem, x0: np.ndarray | list[np.ndarray]):
        super().initialize(problem, x0)
        chain_count = len(self.samplers)
        self.swap_history: list[list[bool]] = []
        self.beta_history: list[np.ndarray] = [np.array(self.betas, copy=True)]
        self.replica_labels = np.arange(chain_count, dtype=int)
        self.replica_position_history: list[np.ndarray] = [
            np.arange(chain_count, dtype=int)
        ]

    def swap_samples(self) -> Sequence[bool]:
        swapped = list(super().swap_samples())
        for edge in reversed(range(len(swapped))):
            if swapped[edge]:
                self.replica_labels[edge], self.replica_labels[edge + 1] = (
                    self.replica_labels[edge + 1],
                    self.replica_labels[edge],
                )
        positions = np.empty(len(self.replica_labels), dtype=int)
        for position, label in enumerate(self.replica_labels):
            positions[label] = position
        self.swap_history.append(swapped)
        self.replica_position_history.append(positions)
        return swapped

    def adjust_betas(self, i_sample: int, swapped: Sequence[bool]):
        super().adjust_betas(i_sample, swapped)
        self.beta_history.append(np.array(self.betas, copy=True))


def _negative_log_posterior(
    sampler: InstrumentedAdaptiveMetropolisSampler,
) -> NegativeLogPosterior:
    """Return the initialized PyAges objective from one inner sampler."""

    if sampler.problem is None:
        raise RuntimeError("pyPESTO inner sampler is not initialized")
    objective = getattr(sampler.problem.objective, "fun", None)
    if not isinstance(objective, NegativeLogPosterior):
        raise TypeError("pyPESTO inner sampler does not contain the PyAges objective")
    return objective


@dataclass(frozen=True, slots=True)
class EnsembleTask:
    source: Path
    reference: Path
    output: Path
    key: str
    ensemble_id: int
    temperatures: int
    samples: int
    burn_in: float
    max_temperature: float
    restart_trace: Path | None = None
    seed_offset: int = 0


def _round_trip_counts(position_history: np.ndarray) -> list[int]:
    hottest = position_history.shape[1] - 1
    counts: list[int] = []
    for replica in range(position_history.shape[1]):
        phase = "seek_cold"
        count = 0
        for position in position_history[:, replica]:
            if phase == "seek_cold" and position == 0:
                phase = "seek_hot"
            elif phase == "seek_hot" and position == hottest:
                phase = "return_cold"
            elif phase == "return_cold" and position == 0:
                count += 1
                phase = "seek_hot"
        counts.append(count)
    return counts


def _pilot_payload(reference: Path, key: str) -> dict[str, Any]:
    path = reference / "runs" / key / "pilot" / "pilot_complete.json"
    if not path.is_file():
        raise FileNotFoundError(path)
    return cast(dict[str, Any], json.loads(path.read_text(encoding="utf-8")))


def _restart_state(
    path: Path,
    *,
    temperatures: int,
    parameters: int,
) -> tuple[list[np.ndarray], np.ndarray]:
    """Load the final replica states and temperature ladder from one trace.

    This is a warm restart rather than a bitwise continuation: pyPESTO's
    adaptive proposal history and NumPy RNG state are not part of the trace
    contract.  Retaining every terminal temperature state and the terminal
    beta ladder nevertheless avoids collapsing a well-mixed tempered ensemble
    back onto a duplicated cold start.
    """
    if not path.is_file():
        raise FileNotFoundError(path)
    with np.load(path) as archive:
        trace = np.asarray(archive["trace_x"], dtype=float)
        beta_history = np.asarray(archive["beta_history"], dtype=float)
    expected_trace_prefix = (temperatures,)
    if trace.ndim != 3 or trace.shape[0:1] != expected_trace_prefix:
        raise ValueError(
            f"restart trace has shape {trace.shape!r}; expected "
            f"({temperatures}, samples, {parameters})"
        )
    if trace.shape[1] < 1 or trace.shape[2] != parameters:
        raise ValueError(
            f"restart trace has shape {trace.shape!r}; expected "
            f"({temperatures}, samples, {parameters})"
        )
    if beta_history.ndim != 2 or beta_history.shape[1] != temperatures:
        raise ValueError(
            f"restart beta history has shape {beta_history.shape!r}; expected "
            f"(samples, {temperatures})"
        )
    states = np.array(trace[:, -1, :], dtype=float, copy=True)
    betas = np.array(beta_history[-1], dtype=float, copy=True)
    if not np.all(np.isfinite(states)):
        raise ValueError("restart states must all be finite")
    if not np.all(np.isfinite(betas)) or np.any(betas <= 0.0):
        raise ValueError("restart betas must all be finite and positive")
    if not np.isclose(betas[0], 1.0) or np.any(np.diff(betas) > 0.0):
        raise ValueError("restart betas must start at one and be non-increasing")
    return [np.array(state, copy=True) for state in states], betas


def _ensemble_seed(task: EnsembleTask) -> int:
    base = usgs_objective.chain_seed(task.key, "production", task.ensemble_id)
    if task.seed_offset == 0:
        return base
    if task.seed_offset < 0:
        raise ValueError("seed_offset must be non-negative")
    sequence = np.random.SeedSequence([base, task.seed_offset])
    return int(sequence.generate_state(1, dtype=np.uint32)[0])


def _problem(source: Path, key: str, runtime_path: Path):
    case = json.loads(_case_path(source, key).read_text(encoding="utf-8"))
    return usgs_runtime.build_problem(source, case, runtime_path)


def _moment_columns(problem: Any, trace: np.ndarray) -> dict[str, np.ndarray]:
    if problem.lpm is None:
        raise RuntimeError("prepared problem has no LPM")
    lpm = deepcopy(problem.lpm)
    moment_names = list(lpm.moments_name())
    values = np.empty((len(trace), len(moment_names)), dtype=float)
    for row, parameters in enumerate(trace):
        lpm.set_param_from_array(parameters)
        values[row] = lpm.moments()
    return {name: values[:, index] for index, name in enumerate(moment_names)}


def _atomic_npz(path: Path, **arrays: np.ndarray) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    with temporary.open("wb") as stream:
        np.savez_compressed(stream, **arrays)
    temporary.replace(path)


def _run_ensemble(task: EnsembleTask) -> dict[str, Any]:
    root = task.output / "runs" / task.key / f"ensemble_{task.ensemble_id:03d}"
    csv_path = root / "cold_chain.csv.gz"
    json_path = root / "summary.json"
    trace_path = root / "tempered_trace.npz"
    if csv_path.is_file() and json_path.is_file() and trace_path.is_file():
        return cast(dict[str, Any], json.loads(json_path.read_text(encoding="utf-8")))

    pilot = _pilot_payload(task.reference, task.key)
    names = [str(name) for name in pilot["free_parameters"]]
    ranges = cast(Mapping[str, Sequence[float]], pilot["parameter_ranges"])
    lower = np.array([float(ranges[name][0]) for name in names])
    upper = np.array([float(ranges[name][1]) for name in names])
    starts = cast(Sequence[Mapping[str, float]], pilot["final_states"])
    start = np.array(
        [float(starts[task.ensemble_id - 1][name]) for name in names], dtype=float
    )
    restart_betas: np.ndarray | None = None
    if task.restart_trace is None:
        initial = [np.array(start, copy=True) for _ in range(task.temperatures)]
    else:
        initial, restart_betas = _restart_state(
            task.restart_trace,
            temperatures=task.temperatures,
            parameters=len(names),
        )
        start = np.array(initial[0], copy=True)
        initial_array = np.asarray(initial, dtype=float)
        if np.any(initial_array < lower) or np.any(initial_array > upper):
            raise ValueError("restart states must lie inside parameter bounds")
    covariance = np.asarray(pilot["native_covariance"], dtype=float)
    multiplier = float(pilot["proposal_multiplier"])
    covariance = covariance * multiplier**2

    problem = _problem(
        task.source,
        task.key,
        root / "runtime",
    )
    target = PosteriorTarget(
        problem,
        likelihood=usgs_objective.RelativeL1PercentLikelihood(),
        prior=None,
    )
    adapter = NegativeLogPosterior(target)
    pesto_problem = Problem(
        objective=Objective(fun=adapter, x_names=names),
        lb=lower,
        ub=upper,
        x_names=names,
        copy_objective=False,
    )
    internal = InstrumentedAdaptiveMetropolisSampler(
        options={"cov0": covariance, "show_progress": False}
    )
    sampler_options = {
        "max_temp": task.max_temperature,
        "show_progress": False,
        "warm_start_parallel_chains": 1.0,
    }
    if restart_betas is None:
        sampler = InstrumentedAdaptiveParallelTemperingSampler(
            internal_sampler=internal,
            n_chains=task.temperatures,
            options=sampler_options,
        )
    else:
        sampler = InstrumentedAdaptiveParallelTemperingSampler(
            internal_sampler=internal,
            betas=restart_betas.tolist(),
            options=sampler_options,
        )
    seed = _ensemble_seed(task)
    np.random.seed(seed)
    started = time.perf_counter()
    sampler.initialize(pesto_problem, initial)
    sampler.sample(task.samples)
    runtime_seconds = time.perf_counter() - started

    result = sampler.get_samples()
    trace_x = np.asarray(result.trace_x, dtype=float)
    negative_log_posterior = np.asarray(result.trace_neglogpost, dtype=float)
    beta_history = np.asarray(sampler.beta_history, dtype=float)
    swap_history = np.asarray(sampler.swap_history, dtype=bool)
    position_history = np.asarray(sampler.replica_position_history, dtype=int)
    round_trips = _round_trip_counts(position_history)
    burn_count = int(math.floor(trace_x.shape[1] * task.burn_in))
    cold = trace_x[0, burn_count:]
    cold_negative_log_posterior = negative_log_posterior[0, burn_count:]
    frame = pd.DataFrame(cold, columns=pd.Index(names))
    frame.insert(0, "retained_draw", np.arange(1, len(frame) + 1))
    frame.insert(0, "chain_id", task.ensemble_id)
    frame["negative_log_posterior"] = cold_negative_log_posterior
    frame["log_target"] = -cold_negative_log_posterior
    frame["relative_l1_percent"] = 2.0 * cold_negative_log_posterior
    for name, values in _moment_columns(problem, cold).items():
        frame[name] = values
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    temporary_csv = csv_path.with_name(csv_path.name + ".tmp")
    frame.to_csv(
        temporary_csv,
        index=False,
        float_format="%.17g",
        compression={"method": "gzip", "mtime": 0},
    )
    temporary_csv.replace(csv_path)
    _atomic_npz(
        trace_path,
        trace_x=trace_x,
        trace_neglogpost=negative_log_posterior,
        beta_history=beta_history,
        swap_history=swap_history,
        replica_position_history=position_history,
    )

    edge_acceptance = (
        np.mean(swap_history, axis=0) if swap_history.size else np.empty(0, dtype=float)
    )
    inner_samplers = cast(
        Sequence[InstrumentedAdaptiveMetropolisSampler], sampler.samplers
    )
    proposal_attempts = [int(item.proposal_attempts) for item in inner_samplers]
    proposal_acceptances = [int(item.proposal_acceptances) for item in inner_samplers]
    target_evaluations = [
        int(_negative_log_posterior(item).evaluations) for item in inner_samplers
    ]
    failed_evaluations = [
        int(_negative_log_posterior(item).failed_evaluations) for item in inner_samplers
    ]
    summary: dict[str, Any] = {
        "candidate_key": task.key,
        "ensemble_id": task.ensemble_id,
        "seed": seed,
        "temperatures": task.temperatures,
        "samples": task.samples,
        "burn_in": task.burn_in,
        "retained_cold_draws": len(frame),
        "initial_parameters": dict(zip(names, start.tolist(), strict=True)),
        "initial_parameters_by_temperature": [
            dict(zip(names, values.tolist(), strict=True)) for values in initial
        ],
        "restart_mode": "terminal_tempered_state" if task.restart_trace else "none",
        "restart_trace": str(task.restart_trace.resolve())
        if task.restart_trace
        else None,
        "restart_trace_sha256": _sha256(task.restart_trace)
        if task.restart_trace
        else None,
        "seed_offset": task.seed_offset,
        "final_cold_parameters": dict(zip(names, trace_x[0, -1].tolist(), strict=True)),
        "minimum_relative_l1_percent": float(frame["relative_l1_percent"].min()),
        "median_relative_l1_percent": float(frame["relative_l1_percent"].median()),
        "runtime_seconds": runtime_seconds,
        "proposal_attempts_by_temperature": proposal_attempts,
        "proposal_acceptances_by_temperature": proposal_acceptances,
        "proposal_acceptance_rate_by_temperature": [
            accepted / attempted if attempted else math.nan
            for accepted, attempted in zip(
                proposal_acceptances, proposal_attempts, strict=True
            )
        ],
        "target_evaluations_by_temperature": target_evaluations,
        "failed_target_evaluations_by_temperature": failed_evaluations,
        "target_evaluations": sum(target_evaluations),
        "initial_betas": beta_history[0].tolist(),
        "final_betas": beta_history[-1].tolist(),
        "final_temperatures": (1.0 / beta_history[-1]).tolist(),
        "swap_acceptance_rate_by_edge": edge_acceptance.tolist(),
        "round_trips_by_replica": round_trips,
        "round_trips_total": sum(round_trips),
        "cold_visits_by_replica": np.sum(position_history == 0, axis=0).tolist(),
        "hot_visits_by_replica": np.sum(
            position_history == task.temperatures - 1, axis=0
        ).tolist(),
        "cold_chain_sha256": _sha256(csv_path),
        "tempered_trace_sha256": _sha256(trace_path),
    }
    _write_json(json_path, summary)
    return summary


def _diagnostics(frames: list[pd.DataFrame], names: list[str]) -> list[dict[str, Any]]:
    moment_names = ["mean", "std", "p10", "p25", "p50", "p75", "p90"]
    rows: list[dict[str, Any]] = []
    for name in list(dict.fromkeys(names + moment_names)):
        if name not in frames[0]:
            continue
        values = np.vstack([frame[name].to_numpy(dtype=float) for frame in frames])
        included = name in names or bool(np.any(values != values.flat[0]))
        if included:
            try:
                rhat = float(split_rhat(values))
                bulk = float(bulk_ess(values))
                tail = float(tail_ess(values))
            except (FloatingPointError, ValueError):
                rhat, bulk, tail = math.inf, 0.0, 0.0
        else:
            rhat, bulk, tail = math.nan, math.nan, math.nan
        rows.append(
            {
                "parameter": name,
                "rhat": rhat,
                "bulk_ess": bulk,
                "tail_ess": tail,
                "included_in_qualification": included,
                "passes_usgs": bool(
                    not included or (rhat <= 1.10 and bulk >= 100 and tail >= 100)
                ),
                "passes_strict": bool(
                    not included or (rhat <= 1.01 and bulk >= 300 and tail >= 300)
                ),
            }
        )
    return rows


def _case_summary(
    reference: Path,
    output: Path,
    key: str,
    ensemble_summaries: list[dict[str, Any]],
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    pilot = _pilot_payload(reference, key)
    names = [str(name) for name in pilot["free_parameters"]]
    frames = [
        pd.read_csv(
            output / "runs" / key / f"ensemble_{ensemble_id:03d}" / "cold_chain.csv.gz"
        )
        for ensemble_id in range(1, len(ensemble_summaries) + 1)
    ]
    diagnostics = _diagnostics(frames, names)
    for row in diagnostics:
        row["candidate_key"] = key
    included = [row for row in diagnostics if row["included_in_qualification"]]
    mh = pd.read_csv(reference / "case_candidate_summary.csv")
    mh = mh.loc[mh["candidate_key"] == key]
    if mh.empty:
        raise ValueError(f"reference summary has no row for {key}")
    total_target_evaluations = int(pilot["pilot_target_evaluations"]) + sum(
        int(item["target_evaluations"]) for item in ensemble_summaries
    )
    summary: dict[str, Any] = {
        "candidate_key": key,
        "algorithm": "pypesto_adaptive_parallel_tempering",
        "qualified_usgs": bool(
            included and all(bool(row["passes_usgs"]) for row in included)
        ),
        "qualified_strict": bool(
            included and all(bool(row["passes_strict"]) for row in included)
        ),
        "max_rhat": max(float(row["rhat"]) for row in included),
        "min_bulk_ess": min(float(row["bulk_ess"]) for row in included),
        "min_tail_ess": min(float(row["tail_ess"]) for row in included),
        "pilot_target_evaluations": int(pilot["pilot_target_evaluations"]),
        "production_target_evaluations": sum(
            int(item["target_evaluations"]) for item in ensemble_summaries
        ),
        "total_target_evaluations": total_target_evaluations,
        "production_proposal_attempts": sum(
            sum(cast(list[int], item["proposal_attempts_by_temperature"]))
            for item in ensemble_summaries
        ),
        "runtime_seconds_sum": sum(
            float(item["runtime_seconds"]) for item in ensemble_summaries
        ),
        "swap_acceptance_rate_min": min(
            min(cast(list[float], item["swap_acceptance_rate_by_edge"]))
            for item in ensemble_summaries
        ),
        "swap_acceptance_rate_mean": float(
            np.mean(
                [
                    rate
                    for item in ensemble_summaries
                    for rate in cast(list[float], item["swap_acceptance_rate_by_edge"])
                ]
            )
        ),
        "round_trips_total": sum(
            int(item["round_trips_total"]) for item in ensemble_summaries
        ),
        "mh_any_qualified_usgs": bool(mh["qualified_usgs"].any()),
        "mh_best_max_rhat": float(mh["max_rhat"].min()),
        "mh_best_min_bulk_ess": float(mh["min_bulk_ess"].max()),
        "mh_best_min_tail_ess": float(mh["min_tail_ess"].max()),
        "rhat_better_than_all_mh": bool(
            max(float(row["rhat"]) for row in included) < mh["max_rhat"].min()
        ),
        "bulk_ess_better_than_all_mh": bool(
            min(float(row["bulk_ess"]) for row in included) > mh["min_bulk_ess"].max()
        ),
        "tail_ess_better_than_all_mh": bool(
            min(float(row["tail_ess"]) for row in included) > mh["min_tail_ess"].max()
        ),
    }
    return summary, diagnostics


def _protocol(
    source: Path,
    reference: Path,
    cases: Sequence[str],
    ensembles: int,
    temperatures: int,
    samples: int,
    burn_in: float,
    max_temperature: float,
) -> dict[str, Any]:
    pilot_paths = {
        key: reference / "runs" / key / "pilot" / "pilot_complete.json" for key in cases
    }
    return {
        "format_version": 1,
        "purpose": "equal-attempt pyPESTO adaptive parallel tempering qualification",
        "source": str(source.resolve()),
        "reference": str(reference.resolve()),
        "cases": list(cases),
        "ensembles": ensembles,
        "temperatures": temperatures,
        "samples_per_ensemble": samples,
        "burn_in": burn_in,
        "max_temperature": max_temperature,
        "production_proposal_attempts": ensembles * temperatures * samples,
        "initialization": "each ensemble and all its temperatures start from the matching shared-pilot final state",
        "proposal": "pyPESTO AdaptiveMetropolisSampler initialized with shared-pilot native covariance and PyAges proposal multiplier",
        "tempering": "pyPESTO AdaptiveParallelTemperingSampler 0.8.0 defaults except max_temp and disabled progress",
        "likelihood": usgs_objective.RelativeL1PercentLikelihood().to_dict(),
        "gates": {
            "usgs": {"max_rhat": 1.10, "min_bulk_ess": 100, "min_tail_ess": 100},
            "strict": {"max_rhat": 1.01, "min_bulk_ess": 300, "min_tail_ess": 300},
        },
        "python": platform.python_version(),
        "pypesto": pypesto.__version__,
        "numpy": np.__version__,
        "pandas": pd.__version__,
        "sha256": {
            "runner": _sha256(Path(__file__).resolve()),
            "reference_summary": _sha256(reference / "case_candidate_summary.csv"),
            **{f"case:{key}": _sha256(_case_path(source, key)) for key in cases},
            **{f"pilot:{key}": _sha256(path) for key, path in pilot_paths.items()},
        },
    }


def run(
    *,
    source: Path,
    reference: Path,
    output: Path,
    cases: Sequence[str],
    ensembles: int,
    temperatures: int,
    samples: int,
    burn_in: float,
    max_temperature: float,
    workers: int,
) -> list[dict[str, Any]]:
    if ensembles < 2 or temperatures < 2 or samples < 4:
        raise ValueError("need at least 2 ensembles, 2 temperatures, and 4 samples")
    if not 0.0 <= burn_in < 1.0:
        raise ValueError("burn-in must be in [0, 1)")
    if workers < 1:
        raise ValueError("workers must be positive")
    protocol = _protocol(
        source,
        reference,
        cases,
        ensembles,
        temperatures,
        samples,
        burn_in,
        max_temperature,
    )
    protocol_path = output / "protocol.json"
    if protocol_path.is_file():
        existing = json.loads(protocol_path.read_text(encoding="utf-8"))
        if existing != protocol:
            raise ValueError(f"output contains a different protocol: {protocol_path}")
    else:
        _write_json(protocol_path, protocol)

    tasks = [
        EnsembleTask(
            source=source.resolve(),
            reference=reference.resolve(),
            output=output.resolve(),
            key=key,
            ensemble_id=ensemble_id,
            temperatures=temperatures,
            samples=samples,
            burn_in=burn_in,
            max_temperature=max_temperature,
        )
        for key in cases
        for ensemble_id in range(1, ensembles + 1)
    ]
    summaries_by_case: dict[str, list[dict[str, Any]]] = {key: [] for key in cases}
    with ProcessPoolExecutor(max_workers=workers) as executor:
        future_tasks = {executor.submit(_run_ensemble, task): task for task in tasks}
        for completed, future in enumerate(as_completed(future_tasks), start=1):
            task = future_tasks[future]
            summary = future.result()
            summaries_by_case[task.key].append(summary)
            print(
                json.dumps(
                    {
                        "completed_ensembles": completed,
                        "total_ensembles": len(tasks),
                        "candidate_key": task.key,
                        "ensemble_id": task.ensemble_id,
                        "runtime_seconds": summary["runtime_seconds"],
                        "round_trips": summary["round_trips_total"],
                    }
                ),
                flush=True,
            )

    case_summaries: list[dict[str, Any]] = []
    all_diagnostics: list[dict[str, Any]] = []
    for key in cases:
        ordered = sorted(summaries_by_case[key], key=lambda item: item["ensemble_id"])
        if len(ordered) != ensembles:
            raise RuntimeError(f"incomplete ensemble set for {key}")
        summary, diagnostics = _case_summary(reference, output, key, ordered)
        case_summaries.append(summary)
        all_diagnostics.extend(diagnostics)
    _write_csv(pd.DataFrame(case_summaries), output / "case_summary.csv")
    _write_csv(pd.DataFrame(all_diagnostics), output / "diagnostic_summary.csv")
    _write_csv(
        pd.DataFrame(
            [
                summary
                for summaries in summaries_by_case.values()
                for summary in sorted(summaries, key=lambda item: item["ensemble_id"])
            ]
        ),
        output / "ensemble_summary.csv",
    )
    return case_summaries


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--reference", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--case", action="append", dest="cases")
    parser.add_argument("--ensembles", type=int, default=6)
    parser.add_argument("--temperatures", type=int, default=6)
    parser.add_argument("--samples", type=int, default=833)
    parser.add_argument("--burn-in", type=float, default=0.2)
    parser.add_argument("--max-temperature", type=float, default=50_000.0)
    parser.add_argument("--workers", type=int, default=3)
    args = parser.parse_args(argv)
    summaries = run(
        source=args.source,
        reference=args.reference,
        output=args.output,
        cases=tuple(args.cases or DEFAULT_CASES),
        ensembles=args.ensembles,
        temperatures=args.temperatures,
        samples=args.samples,
        burn_in=args.burn_in,
        max_temperature=args.max_temperature,
        workers=args.workers,
    )
    print(json.dumps(summaries, indent=2), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
