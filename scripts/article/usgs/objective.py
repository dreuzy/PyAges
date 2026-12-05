# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Relative-L1 likelihood and MCMC primitives for the USGS campaign."""

from __future__ import annotations

import hashlib
import json
import math
import os
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Mapping, Sequence, cast

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import numpy as np
import pandas as pd
from numpy.typing import ArrayLike

from pyages.calibration.likelihood import LikelihoodEvaluation
from pyages.calibration.methods.mh import MetropolisHastings, MHConfig
from pyages.calibration.methods.mh.diagnostics import bulk_ess, split_rhat, tail_ess
from pyages.calibration.methods.mh.pilot import (
    automatic_proposal_multiplier,
    pooled_within_chain_covariance,
)
from pyages.calibration.objective import ObjectiveSpec, comparison_metrics

from . import runtime as source_runner

SOURCE = Path()
CAMPAIGN = Path()
CASE_CATEGORIES: dict[str, str] = {}
CASES: tuple[str, ...] = ()
CHAINS = 6
PILOT_STEPS = 1_500
PRODUCTION_STEPS = 5_000
BURN_IN = 0.2
THINNING = 5
RELATIVE_FLOOR = 1.0e-12
RELATIVE_LAPLACE_SCALE = 0.02
MAX_RHAT = 1.10
MIN_ESS = 100.0
MAX_CONVOLUTION_ERROR_REJECTIONS = 0


def json_value(value: object) -> object:
    if isinstance(value, np.generic):
        return value.item()
    if isinstance(value, np.ndarray):
        return value.tolist()
    if isinstance(value, Mapping):
        return {str(key): json_value(item) for key, item in value.items()}
    if isinstance(value, (tuple, list)):
        return [json_value(item) for item in value]
    return value


def write_json(path: Path, payload: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(
        json.dumps(json_value(payload), indent=2, ensure_ascii=False, allow_nan=False)
        + "\n",
        encoding="utf-8",
    )
    temporary.replace(path)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest().upper()


def load_case(key: str) -> dict[str, Any]:
    case, _ = source_runner.load_case(SOURCE, key)
    return case


def make_problem(
    key: str, runtime: Path
) -> tuple[dict[str, Any], source_runner.TracerLpmCalibrationProblem]:
    case = load_case(key)
    return case, source_runner.build_problem(SOURCE, case, runtime)


@dataclass(frozen=True, slots=True)
class RelativeL1PercentLikelihood:
    """Laplace target matching half the TracerLPM percentage-L1 score."""

    relative_scale: float = RELATIVE_LAPLACE_SCALE
    relative_floor: float = RELATIVE_FLOOR

    @property
    def name(self) -> str:
        return "relative_l1_percent_laplace"

    @property
    def supports_observation_contributions(self) -> bool:
        return True

    def evaluate_log_likelihood(
        self,
        observed: ArrayLike,
        modeled: ArrayLike,
        errors: ArrayLike,
    ) -> LikelihoodEvaluation:
        observed_array = np.asarray(observed, dtype=float)
        modeled_array = np.asarray(modeled, dtype=float)
        error_array = np.asarray(errors, dtype=float)
        if error_array.shape == () and observed_array.shape != ():
            error_array = np.full_like(observed_array, float(error_array))
        if not (
            observed_array.shape == modeled_array.shape == error_array.shape
            and observed_array.ndim == 1
            and observed_array.size > 0
        ):
            raise ValueError("relative-L1 likelihood inputs must be equal 1-D vectors")
        if not (
            np.all(np.isfinite(observed_array))
            and np.all(np.isfinite(modeled_array))
            and np.all(np.isfinite(error_array))
            and np.all(error_array > 0.0)
        ):
            raise ValueError(
                "relative-L1 likelihood inputs must be finite with positive errors"
            )
        denominator = np.maximum(np.abs(observed_array), self.relative_floor)
        relative = np.abs(modeled_array - observed_array) / denominator
        target_contributions = -relative / self.relative_scale
        normalization = -np.log(2.0 * self.relative_scale * denominator)
        likelihood_contributions = target_contributions + normalization
        percent_l1 = 100.0 * float(np.sum(relative))
        return LikelihoodEvaluation(
            log_likelihood=float(np.sum(likelihood_contributions)),
            log_target=float(np.sum(target_contributions)),
            log_likelihood_contributions=tuple(
                float(value) for value in likelihood_contributions
            ),
            log_target_contributions=tuple(
                float(value) for value in target_contributions
            ),
            deviance=percent_l1,
        )

    def prepare(self, observed: ArrayLike, errors: ArrayLike):
        """Bind fixed observations and relative denominators once per chain."""
        observed_array = np.asarray(observed, dtype=float)
        error_array = np.asarray(errors, dtype=float)
        if error_array.shape == () and observed_array.shape != ():
            error_array = np.full_like(observed_array, float(error_array))
        if not (
            observed_array.shape == error_array.shape
            and observed_array.ndim == 1
            and observed_array.size > 0
        ):
            raise ValueError("relative-L1 likelihood inputs must be equal 1-D vectors")
        if not (
            np.all(np.isfinite(observed_array))
            and np.all(np.isfinite(error_array))
            and np.all(error_array > 0.0)
        ):
            raise ValueError(
                "relative-L1 likelihood inputs must be finite with positive errors"
            )
        observed_array = np.array(observed_array, dtype=float, copy=True)
        denominator = np.maximum(np.abs(observed_array), self.relative_floor)
        normalization = -np.log(2.0 * self.relative_scale * denominator)
        for values in (observed_array, denominator, normalization):
            values.setflags(write=False)

        def evaluate(modeled: ArrayLike) -> LikelihoodEvaluation:
            modeled_array = np.asarray(modeled, dtype=float)
            if modeled_array.shape != observed_array.shape:
                raise ValueError(
                    "modeled values must match the prepared relative-L1 observations"
                )
            if not np.all(np.isfinite(modeled_array)):
                raise ValueError("relative-L1 modeled values must be finite")
            relative = np.abs(modeled_array - observed_array) / denominator
            target_contributions = -relative / self.relative_scale
            likelihood_contributions = target_contributions + normalization
            percent_l1 = 100.0 * float(np.sum(relative))
            return LikelihoodEvaluation(
                log_likelihood=float(np.sum(likelihood_contributions)),
                log_target=float(np.sum(target_contributions)),
                log_likelihood_contributions=tuple(
                    float(value) for value in likelihood_contributions
                ),
                log_target_contributions=tuple(
                    float(value) for value in target_contributions
                ),
                deviance=percent_l1,
            )

        return evaluate

    def to_dict(self) -> dict[str, object]:
        return {
            "name": self.name,
            "family": "laplace",
            "residual_scale": "relative_to_absolute_observed_value",
            "relative_scale": self.relative_scale,
            "relative_floor": self.relative_floor,
            "solver_objective": "100 * sum(abs((modeled-observed)/observed))",
            "log_target": "-solver_objective/2",
        }


def score_parameters(
    problem: source_runner.TracerLpmCalibrationProblem,
    parameters: Mapping[str, float],
) -> dict[str, float]:
    if problem.lpm is None:
        raise RuntimeError("calibration problem has no prepared LPM")
    names = problem.lpm.get_param_names()
    observed, errors = problem.prepared_observation_arrays()
    modeled = np.asarray(
        problem.predict([float(parameters[name]) for name in names]), dtype=float
    )
    metrics = comparison_metrics(
        observed,
        modeled,
        errors,
        relative_floor=RELATIVE_FLOOR,
    )
    return {
        **{str(key): float(value) for key, value in metrics.items()},
        "relative_l1_percent": 100.0 * float(metrics["relative_l1"]),
    }


def chain_seed(key: str, stage: str, chain_id: int) -> int:
    digest = int(hashlib.sha256(key.encode("utf-8")).hexdigest()[:7], 16)
    offset = 0 if stage == "pilot" else 10_000_000
    return 2_026_120_000 + offset + digest + chain_id


def _chain_paths(key: str, stage: str, chain_id: int) -> tuple[Path, Path]:
    root = CAMPAIGN / "results" / key / stage / "chains"
    return root / f"chain_{chain_id:03d}.csv.gz", root / f"chain_{chain_id:03d}.json"


def run_chain(task: Mapping[str, object]) -> dict[str, object]:
    key = str(task["key"])
    stage = str(task["stage"])
    chain_id = int(cast(Any, task["chain_id"]))
    csv_path, json_path = _chain_paths(key, stage, chain_id)
    if csv_path.is_file() and json_path.is_file():
        return cast(
            dict[str, object], json.loads(json_path.read_text(encoding="utf-8"))
        )
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    _, problem = make_problem(
        key,
        CAMPAIGN / "results" / key / "runtime" / stage / f"chain_{chain_id:03d}",
    )
    if problem.lpm is None:
        raise RuntimeError("calibration problem has no prepared LPM")
    names = list(problem.lpm.get_param_names())
    initial_values = cast(Mapping[str, float], task["initial"])
    initial = {str(name): float(value) for name, value in initial_values.items()}
    if stage == "pilot":
        config = MHConfig(
            nsteps=PILOT_STEPS,
            burn_in=BURN_IN,
            thinning=1,
            prior_option=False,
            likelihood=True,
            seed=chain_seed(key, stage, chain_id),
            initial_params=initial,
            record_trajectory=False,
            display_traj=False,
            display_text=False,
            derive_moments=False,
            proposal_kind="componentwise",
            componentwise_source="model",
            max_convolution_error_rejections=MAX_CONVOLUTION_ERROR_REJECTIONS,
        )
    elif stage == "production":
        covariance_rows = cast(Sequence[Sequence[float]], task["proposal_covariance"])
        covariance = tuple(
            tuple(float(value) for value in row) for row in covariance_rows
        )
        config = MHConfig(
            nsteps=PRODUCTION_STEPS,
            burn_in=BURN_IN,
            thinning=THINNING,
            prior_option=False,
            likelihood=True,
            seed=chain_seed(key, stage, chain_id),
            initial_params=initial,
            record_trajectory=False,
            display_traj=False,
            display_text=False,
            proposal_kind="correlated",
            proposal_covariance=covariance,
            proposal_multiplier=float(cast(Any, task["proposal_multiplier"])),
            max_convolution_error_rejections=MAX_CONVOLUTION_ERROR_REJECTIONS,
        )
    else:
        raise ValueError(stage)
    likelihood = RelativeL1PercentLikelihood()
    sampler = MetropolisHastings(config, likelihood_spec=likelihood)
    samples = sampler.run(problem)
    frame = samples.frame.copy()
    frame.insert(0, "retained_draw", np.arange(1, len(frame) + 1))
    frame.insert(0, "chain_id", chain_id)
    observation_keys = list(problem.observations.observation_keys())
    observed, errors = problem.prepared_observation_arrays()
    modeled = frame[observation_keys].to_numpy(dtype=float)
    frame["relative_l1_percent"] = np.square(
        frame["obj_function"].to_numpy(dtype=float)
    ) * len(observed)
    frame["relative_l1"] = frame["relative_l1_percent"] / 100.0
    frame["chi_square"] = np.sum(
        np.square((modeled - np.asarray(observed)) / np.asarray(errors)), axis=1
    )
    frame["log_target"] = -0.5 * frame["relative_l1_percent"]
    temporary = csv_path.with_name(csv_path.name + ".tmp")
    frame.to_csv(
        temporary,
        index=False,
        float_format="%.17g",
        compression={"method": "gzip", "mtime": 0},
    )
    temporary.replace(csv_path)
    final = {name: float(frame.iloc[-1][name]) for name in names}
    best = frame.loc[frame["relative_l1_percent"].idxmin()]
    summary: dict[str, object] = {
        "candidate_key": key,
        "stage": stage,
        "chain_id": chain_id,
        "seed": config.seed,
        "initial_parameters": initial,
        "final_parameters": final,
        "best_parameters": {name: float(best[name]) for name in names},
        "acceptance_rate": float(sampler.acceptance_rate),
        "retained_draws": len(frame),
        "minimum_relative_l1_percent": float(frame["relative_l1_percent"].min()),
        "median_relative_l1_percent": float(frame["relative_l1_percent"].median()),
        "minimum_chi_square": float(frame["chi_square"].min()),
        "config": asdict(config),
        "likelihood": likelihood.to_dict(),
        "csv_sha256": sha256_file(csv_path),
    }
    write_json(json_path, summary)
    return summary


def diagnostic_rows(
    frames: list[pd.DataFrame],
    names: list[str],
    moment_names: list[str],
) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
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
                "passes": bool(
                    not included
                    or (rhat <= MAX_RHAT and bulk >= MIN_ESS and tail >= MIN_ESS)
                ),
            }
        )
    return rows


__all__ = [
    "ObjectiveSpec",
    "RelativeL1PercentLikelihood",
    "_chain_paths",
    "automatic_proposal_multiplier",
    "diagnostic_rows",
    "make_problem",
    "pooled_within_chain_covariance",
    "run_chain",
    "score_parameters",
    "source_runner",
]
