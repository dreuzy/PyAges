# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Shardable, resumable direct-to-MCMC runner for the USGS campaign.

This task-local campaign deliberately ignores every earlier deterministic
optimization. Cases are processed individually in ascending source-row order,
without a second stratified selection. For each remaining case it:

1. rebuilds the forward problem from the source case or the task-local UZ
   overlay;
2. evaluates the published coordinates directly;
3. starts six MCMC chains from the published point and five reproducible
   space-filling points;
4. runs an excluded pilot, estimates a pooled proposal covariance, runs the
   production chain, and analyzes the case immediately.

No file in ``pyages`` or in the frozen source campaign is modified.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import traceback
from concurrent.futures import Future, ProcessPoolExecutor, as_completed
from pathlib import Path
from typing import Any, Callable, Mapping, cast

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import numpy as np
import pandas as pd
import psutil

from . import objective as reference
from .common import execution_metadata, sha256_file, utc_now


def _as_float(value: object, *, field: str) -> float:
    """Narrow JSON/pandas scalar values before numeric formatting or reduction."""
    if isinstance(value, (int, float, str)):
        return float(value)
    raise TypeError(f"expected numeric value for {field}, got {value!r}")


CAMPAIGN = Path(os.environ.get("PYAGES_USGS_CAMPAIGN", ".")).resolve()
SOURCE = CAMPAIGN
OVERLAY = SOURCE / "inputs" / "uz_overlay" / "cases"

WORKERS = 1
CHAINS = 6
PILOT_STEPS = 1_500
PRODUCTION_STEPS = 5_000
BURN_IN = 0.20
THINNING = 5
PROPOSAL_REDUCTION = 0.25
PRIMES = (2, 3, 5, 7, 11, 13)
OBJECTIVE_ABS_TOL = 1.0e-6
OBJECTIVE_REL_TOL = 1.0e-4

CASES: tuple[str, ...] = ()
CATEGORIES: dict[str, str] = {}


def archive_objective_reconciled(reported: float, recomputed: float) -> bool:
    """Apply the campaign's published-objective reconciliation tolerance."""
    tolerance = OBJECTIVE_ABS_TOL + OBJECTIVE_REL_TOL * max(1.0, abs(reported))
    return bool(abs(recomputed - reported) <= tolerance)


def json_value(value: object) -> object:
    """Convert campaign values to finite JSON-compatible objects."""
    if isinstance(value, np.generic):
        return json_value(value.item())
    if isinstance(value, np.ndarray):
        return [json_value(item) for item in value.tolist()]
    if isinstance(value, Mapping):
        return {str(key): json_value(item) for key, item in value.items()}
    if isinstance(value, (tuple, list)):
        return [json_value(item) for item in value]
    if isinstance(value, float) and not math.isfinite(value):
        return None
    return value


def write_json(path: Path, payload: object) -> None:
    """Write a campaign JSON artifact atomically."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(
        json.dumps(json_value(payload), indent=2, ensure_ascii=False, allow_nan=False)
        + "\n",
        encoding="utf-8",
    )
    temporary.replace(path)


def configure(  # noqa: C901
    campaign: Path,
    *,
    workers: int,
    shard: str | None = None,
    case_file: Path | None = None,
    max_cases: int | None = None,
) -> tuple[str, ...]:
    """Configure parent and spawned workers from one portable campaign root."""
    global CAMPAIGN, SOURCE, OVERLAY, WORKERS, CASES, CATEGORIES
    CAMPAIGN = campaign.resolve()
    SOURCE = CAMPAIGN
    OVERLAY = SOURCE / "inputs" / "uz_overlay" / "cases"
    WORKERS = workers
    if workers < 1:
        raise ValueError("workers must be positive")
    registry_path = CAMPAIGN / "case_registry.csv"
    if not registry_path.is_file():
        raise FileNotFoundError(registry_path)
    registry = pd.read_csv(registry_path, dtype=str).fillna("")
    registry = registry[registry["campaign_status"].eq("included_full_campaign")]
    keys = registry["candidate_key"].astype(str).tolist()
    if len(keys) != 1138 or len(set(keys)) != 1138:
        raise RuntimeError(f"expected 1138 unique included cases, got {len(keys)}")
    if case_file is not None:
        if case_file.suffix.lower() == ".csv":
            requested_frame = pd.read_csv(case_file, dtype=str)
            if "candidate_key" not in requested_frame:
                raise RuntimeError("case CSV must contain candidate_key")
            requested = requested_frame["candidate_key"].astype(str).tolist()
        else:
            requested = [
                line.strip()
                for line in case_file.read_text(encoding="utf-8").splitlines()
                if line.strip() and not line.lstrip().startswith("#")
            ]
        unknown = sorted(set(requested) - set(keys))
        if unknown:
            raise RuntimeError(f"case file contains unknown cases: {unknown[:10]}")
        requested_set = set(requested)
        keys = [key for key in keys if key in requested_set]
    if shard:
        try:
            index_text, total_text = shard.split("/", 1)
            index, total = int(index_text), int(total_text)
        except (ValueError, AttributeError) as exc:
            raise ValueError("shard must use one-based I/N syntax") from exc
        if total < 1 or not 1 <= index <= total:
            raise ValueError("shard must satisfy 1 <= I <= N")
        keys = keys[index - 1 :: total]
    if max_cases is not None:
        if max_cases < 1:
            raise ValueError("max_cases must be positive")
        keys = keys[:max_cases]
    if not keys:
        raise RuntimeError("case selection is empty")
    CASES = tuple(keys)
    by_key = registry.set_index("candidate_key")
    CATEGORIES = {
        key: f"{by_key.loc[key, 'study_area']} / {by_key.loc[key, 'lpm_name']}"
        for key in CASES
    }
    os.environ["PYAGES_USGS_CAMPAIGN"] = str(CAMPAIGN)
    reference.CAMPAIGN = CAMPAIGN
    reference.SOURCE = SOURCE
    reference.CASES = CASES
    reference.CASE_CATEGORIES = CATEGORIES
    reference.CHAINS = CHAINS
    reference.PILOT_STEPS = PILOT_STEPS
    reference.PRODUCTION_STEPS = PRODUCTION_STEPS
    reference.BURN_IN = BURN_IN
    reference.THINNING = THINNING
    reference.load_case = load_case
    return CASES


def load_case(key: str) -> dict[str, Any]:
    """Load a task-local overlay case or its frozen source case."""
    overlay_path = OVERLAY / key / "case.json"
    if overlay_path.is_file():
        return json.loads(overlay_path.read_text(encoding="utf-8"))
    case, _ = reference.source_runner.load_case(SOURCE, key)
    return case


def input_case_path(key: str) -> tuple[Path, str]:
    """Return the effective case path and its provenance label."""
    overlay_path = OVERLAY / key / "case.json"
    if overlay_path.is_file():
        return overlay_path, "task_local_uz_overlay"
    return SOURCE / "inputs" / "cases" / key / "case.json", "frozen_source"


# Configure the objective implementation in every spawned process.  The
# campaign path is inherited through PYAGES_USGS_CAMPAIGN on Windows.
reference.CAMPAIGN = CAMPAIGN
reference.SOURCE = SOURCE
reference.CASES = CASES
reference.CASE_CATEGORIES = CATEGORIES
reference.CHAINS = CHAINS
reference.PILOT_STEPS = PILOT_STEPS
reference.PRODUCTION_STEPS = PRODUCTION_STEPS
reference.BURN_IN = BURN_IN
reference.THINNING = THINNING
reference.load_case = load_case


def rms(values: np.ndarray) -> float:
    """Return the root-mean-square value of an array."""
    return float(np.sqrt(np.mean(np.square(np.asarray(values, dtype=float)))))


def run_direct_case(key: str) -> dict[str, object]:
    """Evaluate published LPM coordinates without fitting them again.

    This isolates forward-model agreement: differences are expressed in units
    of each tracer's stated observational uncertainty.
    """
    target = CAMPAIGN / "results" / key / "direct" / "result.json"
    if target.is_file():
        return json.loads(target.read_text(encoding="utf-8"))
    case, problem = reference.make_problem(
        key, CAMPAIGN / "results" / key / "runtime" / "direct"
    )
    assert problem.lpm is not None
    published = reference.source_runner.published_free(case)
    names = list(problem.lpm.get_param_names())
    modeled = np.asarray(
        problem.predict([float(published[name]) for name in names]), dtype=float
    )
    observed, errors = problem.prepared_observation_arrays()
    observed = np.asarray(observed, dtype=float)
    errors = np.asarray(errors, dtype=float)
    archived = np.asarray(
        [float(item["published_modeled"]) for item in case["observations"]], dtype=float
    )
    difference = (modeled - archived) / errors
    residual = (modeled - observed) / errors
    archived_residual = (archived - observed) / errors
    tracer_rows = []
    for item, obs, err, arc, mod, delta in zip(
        case["observations"],
        observed,
        errors,
        archived,
        modeled,
        difference,
        strict=True,
    ):
        tracer_rows.append(
            {
                "candidate_key": key,
                "element": str(item["element"]),
                "tracer": str(item["tracer"]),
                "observed": float(obs),
                "sigma": float(err),
                "archived_modeled": float(arc),
                "pyages_modeled": float(mod),
                "pyages_minus_archived_sigma": float(delta),
                "uz_years": float(item.get("uz_years", 0.0)),
                "uz_years_physical": float(
                    item.get("uz_years_physical", item.get("uz_years", 0.0))
                ),
                "uz_years_effective": float(
                    item.get("uz_years_effective", item.get("uz_years", 0.0))
                ),
                "uz_rounding_rule": str(item.get("uz_rounding_rule", "none")),
                "apply_uz": bool(item.get("apply_uz", False)),
                "uz_treatment": str(item.get("uz_treatment", "")),
            }
        )
    tracer_path = target.parent / "tracer_comparison.csv"
    tracer_path.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(tracer_rows).to_csv(tracer_path, index=False, float_format="%.17g")
    case_path, input_variant = input_case_path(key)
    tracerlpm_reported_chi_square = float(case["published_chi_square"])
    archive_recomputed_chi_square = float(np.sum(np.square(archived_residual)))
    pyages_chi_square_at_published_parameters = float(np.sum(np.square(residual)))
    reference_composite = bool(case.get("reference_composite_non_replayable", False))
    forward_equivalent = bool(rms(difference) <= 0.25)
    payload = {
        "candidate_key": key,
        "status": "success",
        "input_variant": input_variant,
        "input_case": case_path.relative_to(CAMPAIGN).as_posix(),
        "input_case_sha256": sha256_file(case_path),
        "published_parameters": published,
        "published_pyages_scores": reference.score_parameters(problem, published),
        "tracerlpm_reported_chi_square": tracerlpm_reported_chi_square,
        "archive_recomputed_chi_square": archive_recomputed_chi_square,
        "pyages_chi_square_at_published_parameters": (
            pyages_chi_square_at_published_parameters
        ),
        "archive_objective_reconciled": archive_objective_reconciled(
            tracerlpm_reported_chi_square,
            archive_recomputed_chi_square,
        ),
        "pyages_residual_rms_sigma": rms(residual),
        "archived_residual_rms_sigma": rms(archived_residual),
        "pyages_minus_archived_rms_sigma": rms(difference),
        "pyages_minus_archived_max_abs_sigma": float(np.max(np.abs(difference))),
        "reference_composite_non_replayable": reference_composite,
        "forward_equivalence_0p25_sigma": forward_equivalent,
        "forward_validation_status": (
            "reference_composite_non_replayable"
            if reference_composite
            else "equivalent_0p25_sigma"
            if forward_equivalent
            else "direct_mismatch"
        ),
        "tracer_comparison_file": tracer_path.relative_to(CAMPAIGN).as_posix(),
        "target_sha256": problem.target_signature().sha256,
    }
    write_json(target, payload)
    return payload


def halton(index: int, base: int) -> float:
    """Return one deterministic radical-inverse Halton coordinate."""
    result = 0.0
    factor = 1.0
    value = index
    while value:
        factor /= base
        result += factor * (value % base)
        value //= base
    return result


def direct_starts(
    names: list[str],
    ranges: Mapping[str, list[float]],
    published: Mapping[str, float],
) -> list[dict[str, float]]:
    """Build the published and deterministic interior pilot starts."""
    if len(names) > len(PRIMES):
        raise ValueError(f"unsupported dimension {len(names)}")
    starts = [dict(published)]
    for sequence_index in range(1, CHAINS):
        start = {}
        for dimension, name in enumerate(names):
            low, high = map(float, ranges[name])
            fraction = 0.10 + 0.80 * halton(sequence_index, PRIMES[dimension])
            start[name] = low + fraction * (high - low)
        starts.append(start)
    if len(starts) != CHAINS:
        raise AssertionError("exactly six starts are required")
    return starts


def prepare_protocol(key: str) -> dict[str, object]:
    """Write or reuse the immutable MCMC protocol for one case."""
    target = CAMPAIGN / "results" / key / "protocol.json"
    if target.is_file():
        return json.loads(target.read_text(encoding="utf-8"))
    case, problem = reference.make_problem(
        key, CAMPAIGN / "results" / key / "runtime" / "protocol"
    )
    assert problem.lpm is not None
    names = list(problem.lpm.get_param_names())
    ranges = {
        str(name): [float(bounds[0]), float(bounds[1])]
        for name, bounds in problem.lpm.get_calibration_ranges().items()
    }
    published = reference.source_runner.published_free(case)
    payload = {
        "candidate_key": key,
        "free_parameters": names,
        "parameter_ranges": ranges,
        "published_parameters": published,
        "pilot_starts": direct_starts(names, ranges, published),
        "start_policy": "published coordinates plus five deterministic Halton interior points",
        "uses_previous_optimization": False,
        "chains": CHAINS,
        "pilot_steps": PILOT_STEPS,
        "production_steps": PRODUCTION_STEPS,
        "burn_in": BURN_IN,
        "thinning": THINNING,
        "likelihood": reference.RelativeL1PercentLikelihood().to_dict(),
    }
    write_json(target, payload)
    return payload


def prepare_proposal(key: str) -> dict[str, object]:
    """Derive and record a pooled production proposal from pilot chains."""
    target = CAMPAIGN / "results" / key / "proposal.json"
    if target.is_file():
        return json.loads(target.read_text(encoding="utf-8"))
    protocol = json.loads(
        (CAMPAIGN / "results" / key / "protocol.json").read_text(encoding="utf-8")
    )
    names = list(protocol["free_parameters"])
    matrices = []
    final_states = []
    acceptance = []
    for chain_id in range(1, CHAINS + 1):
        csv_path, json_path = reference._chain_paths(key, "pilot", chain_id)
        frame = pd.read_csv(csv_path, compression="gzip")
        matrices.append(frame[names].to_numpy(dtype=float))
        summary = json.loads(json_path.read_text(encoding="utf-8"))
        final_states.append(summary["final_parameters"])
        acceptance.append(float(summary["acceptance_rate"]))
    covariance = reference.pooled_within_chain_covariance(
        matrices, relative_ridge=1.0e-6
    )
    automatic = reference.automatic_proposal_multiplier(len(names))
    payload = {
        "candidate_key": key,
        "free_parameters": names,
        "production_starts": final_states,
        "covariance": covariance,
        "automatic_proposal_multiplier": automatic,
        "proposal_reduction": PROPOSAL_REDUCTION,
        "proposal_multiplier": PROPOSAL_REDUCTION * automatic,
        "pilot_acceptance_rates": acceptance,
        "pilot_acceptance_mean": float(np.mean(acceptance)),
        "pilot_draws_excluded_from_posterior": True,
    }
    write_json(target, payload)
    return payload


def normalized_distance(
    first: Mapping[str, float],
    second: Mapping[str, float],
    ranges: Mapping[str, list[float]],
) -> float:
    """Return RMS parameter distance normalized by calibration ranges."""
    values = [
        (float(first[name]) - float(second[name]))
        / (float(bounds[1]) - float(bounds[0]))
        for name, bounds in ranges.items()
        if float(bounds[1]) > float(bounds[0])
    ]
    return float(np.sqrt(np.mean(np.square(values)))) if values else 0.0


def analyze_case(key: str) -> dict[str, object]:
    """Pool production chains and write diagnostics for one case."""
    target = CAMPAIGN / "results" / key / "analysis" / "result.json"
    if target.is_file():
        return json.loads(target.read_text(encoding="utf-8"))
    case, problem = reference.make_problem(
        key, CAMPAIGN / "results" / key / "runtime" / "analysis"
    )
    assert problem.lpm is not None
    protocol = json.loads(
        (CAMPAIGN / "results" / key / "protocol.json").read_text(encoding="utf-8")
    )
    names = list(protocol["free_parameters"])
    ranges = protocol["parameter_ranges"]
    published = {
        str(name): float(value)
        for name, value in protocol["published_parameters"].items()
    }
    frames = []
    chain_summaries = []
    for chain_id in range(1, CHAINS + 1):
        csv_path, json_path = reference._chain_paths(key, "production", chain_id)
        frames.append(pd.read_csv(csv_path, compression="gzip"))
        chain_summaries.append(json.loads(json_path.read_text(encoding="utf-8")))
    diagnostics = reference.diagnostic_rows(
        frames, names, list(problem.lpm.moments_name())
    )
    target.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(diagnostics).to_csv(
        target.parent / "mcmc_diagnostics.csv", index=False, float_format="%.17g"
    )
    pooled = pd.concat(frames, ignore_index=True)
    posterior = {
        name: {
            "mean": float(pooled[name].mean()),
            "median": float(pooled[name].median()),
            "q025": float(pooled[name].quantile(0.025)),
            "q975": float(pooled[name].quantile(0.975)),
        }
        for name in names
    }
    median = {name: posterior[name]["median"] for name in names}
    best_row = pooled.loc[pooled["relative_l1_percent"].idxmin()]
    best = {name: float(best_row[name]) for name in names}
    solution_rows = []
    for method, parameters in (
        ("TracerLPM publié", published),
        ("MCMC meilleur", best),
        ("MCMC médiane", median),
    ):
        solution_rows.append(
            {
                "candidate_key": key,
                "method": method,
                **parameters,
                **reference.score_parameters(problem, parameters),
                "normalized_parameter_distance_to_published": normalized_distance(
                    parameters, published, ranges
                ),
            }
        )
    pd.DataFrame(solution_rows).to_csv(
        target.parent / "method_solutions.csv", index=False, float_format="%.17g"
    )
    included = [row for row in diagnostics if row["included_in_qualification"]]
    qualified = bool(included and all(row["passes"] for row in included))
    chain_medians = np.asarray(
        [[float(frame[name].median()) for name in names] for frame in frames]
    )
    widths = np.asarray(
        [float(ranges[name][1]) - float(ranges[name][0]) for name in names]
    )
    separation = 0.0
    for first in range(len(chain_medians)):
        for second in range(first + 1, len(chain_medians)):
            separation = max(
                separation,
                float(
                    np.sqrt(
                        np.mean(
                            np.square(
                                (chain_medians[first] - chain_medians[second]) / widths
                            )
                        )
                    )
                ),
            )
    parameter_frame = cast(pd.DataFrame, pooled.loc[:, names])
    correlations = parameter_frame.corr().to_numpy(dtype=float)
    max_abs_correlation = (
        0.0
        if len(names) == 1
        else float(np.max(np.abs(correlations[np.triu_indices(len(names), 1)])))
    )
    boundary_contact = any(
        posterior[name]["q025"]
        <= float(ranges[name][0])
        + 0.025 * (float(ranges[name][1]) - float(ranges[name][0]))
        or posterior[name]["q975"]
        >= float(ranges[name][1])
        - 0.025 * (float(ranges[name][1]) - float(ranges[name][0]))
        for name in names
    )
    direct = json.loads(
        (CAMPAIGN / "results" / key / "direct" / "result.json").read_text(
            encoding="utf-8"
        )
    )
    max_rhat = max(_as_float(row["rhat"], field="rhat") for row in included)
    min_bulk = min(_as_float(row["bulk_ess"], field="bulk_ess") for row in included)
    min_tail = min(_as_float(row["tail_ess"], field="tail_ess") for row in included)
    payload = {
        "candidate_key": key,
        "status": "success",
        "input_variant": direct["input_variant"],
        "direct_equivalence": bool(direct["forward_equivalence_0p25_sigma"]),
        "direct_rms_difference_sigma": float(direct["pyages_minus_archived_rms_sigma"]),
        "comparison_scope": (
            "cross_software_eligible"
            if direct["forward_equivalence_0p25_sigma"]
            else "diagnostic_only_forward_non_equivalent"
        ),
        "uses_previous_optimization": False,
        "mcmc_qualification_status": "qualified" if qualified else "not_qualified",
        "max_rhat": max_rhat,
        "min_bulk_ess": min_bulk,
        "min_tail_ess": min_tail,
        "acceptance_rate_min": min(
            float(row["acceptance_rate"]) for row in chain_summaries
        ),
        "acceptance_rate_mean": float(
            np.mean([float(row["acceptance_rate"]) for row in chain_summaries])
        ),
        "acceptance_rate_max": max(
            float(row["acceptance_rate"]) for row in chain_summaries
        ),
        "retained_draws_total": len(pooled),
        "posterior_summary": posterior,
        "posterior_median_parameters": median,
        "best_sample_parameters": best,
        "published_relative_l1_percent": reference.score_parameters(problem, published)[
            "relative_l1_percent"
        ],
        "minimum_relative_l1_percent": float(best_row["relative_l1_percent"]),
        "maximum_chain_median_separation_normalized": separation,
        "maximum_absolute_posterior_correlation": max_abs_correlation,
        "boundary_contact": boundary_contact,
        "method_solutions_file": "method_solutions.csv",
        "diagnostics_file": "mcmc_diagnostics.csv",
    }
    write_json(target, payload)
    return json.loads(target.read_text(encoding="utf-8"))


def run_mcmc_case(key: str) -> dict[str, object]:
    """Estimate one case's groundwater-age parameters with six seeded chains."""
    target = CAMPAIGN / "results" / key / "analysis" / "result.json"
    if target.is_file():
        return json.loads(target.read_text(encoding="utf-8"))
    if not (CAMPAIGN / "results" / key / "direct" / "result.json").is_file():
        run_direct_case(key)
    protocol = prepare_protocol(key)
    pilot_starts = cast(list[Mapping[str, float]], protocol["pilot_starts"])
    for chain_id, initial in enumerate(pilot_starts, start=1):
        reference.run_chain(
            {
                "key": key,
                "stage": "pilot",
                "chain_id": chain_id,
                "initial": initial,
            }
        )
    proposal = prepare_proposal(key)
    production_starts = cast(list[Mapping[str, float]], proposal["production_starts"])
    for chain_id in range(1, CHAINS + 1):
        reference.run_chain(
            {
                "key": key,
                "stage": "production",
                "chain_id": chain_id,
                "initial": production_starts[chain_id - 1],
                "proposal_covariance": proposal["covariance"],
                "proposal_multiplier": proposal["proposal_multiplier"],
            }
        )
    return analyze_case(key)


def failure_path(key: str, stage: str) -> Path:
    """Return the durable failure-record path for one case stage."""
    return CAMPAIGN / "failures" / f"{key}__{stage}.json"


def capture_failure(key: str, stage: str, error: BaseException) -> None:
    """Persist a structured case-stage failure for resumable execution."""
    write_json(
        failure_path(key, stage),
        {
            "candidate_key": key,
            "stage": stage,
            "timestamp_utc": utc_now(),
            "error_type": type(error).__name__,
            "error": repr(error),
            "traceback": traceback.format_exc(),
        },
    )


def result_exists(key: str, stage: str) -> bool:
    """Return whether one case stage has its terminal result."""
    relative = (
        Path("direct") / "result.json"
        if stage == "direct"
        else Path("analysis") / "result.json"
    )
    return (CAMPAIGN / "results" / key / relative).is_file()


def stage_counts() -> dict[str, dict[str, int]]:
    """Count successful, failed, and pending cases by campaign stage."""
    output = {}
    for stage in ("direct", "mcmc"):
        success = sum(result_exists(key, stage) for key in CASES)
        failures = sum(failure_path(key, stage).is_file() for key in CASES)
        output[stage] = {
            "success": success,
            "failures": failures,
            "pending": len(CASES) - success - failures,
        }
    return output


def write_progress(phase: str, active: list[str] | tuple[str, ...] = ()) -> None:
    """Write human-readable and tabular progress snapshots."""
    counts = stage_counts()
    completed = sum(value["success"] + value["failures"] for value in counts.values())
    total = len(CASES) * len(counts)
    lines = [
        "# Progression — extension MCMC cas par cas",
        "",
        f"Mise à jour UTC : `{utc_now()}`  ",
        f"État : **{phase}**  ",
        f"Cas sélectionnés : **{len(CASES)}**  ",
        f"Processus : **{WORKERS}**  ",
        "Optima déterministes antérieurs utilisés : **non**.  ",
        f"Avancement : **{100.0 * completed / total:.2f} %** ({completed}/{total}).",
        "",
        "| Étape | Succès | Échecs conservés | En attente |",
        "|---|---:|---:|---:|",
    ]
    for stage, values in counts.items():
        lines.append(
            f"| {stage} | {values['success']} | {values['failures']} | {values['pending']} |"
        )
    if active:
        lines.extend(["", "Actifs : " + ", ".join(f"`{key}`" for key in active)])
    lines.extend(
        [
            "",
            "Chaque cas exécute six chaînes pilotes exclues, construit une covariance, exécute six chaînes de production puis est analysé immédiatement.",
            "",
        ]
    )
    CAMPAIGN.mkdir(parents=True, exist_ok=True)
    (CAMPAIGN / "PROGRESSION.md").write_text("\n".join(lines), encoding="utf-8")
    rows = [
        {"timestamp_utc": utc_now(), "phase": phase, "stage": stage, **values}
        for stage, values in counts.items()
    ]
    pd.DataFrame(rows).to_csv(CAMPAIGN / "progress.csv", index=False)


def write_summary() -> None:
    """Regenerate the current case summary and provisional analysis."""
    rows = []
    registry = pd.read_csv(CAMPAIGN / "case_registry.csv", dtype=str).fillna("")
    selection = registry.set_index("candidate_key")
    for priority, key in enumerate(CASES, start=1):
        row: dict[str, object] = {
            "candidate_key": key,
            "mcmc_priority": priority,
            "lpm_name": str(selection.loc[key]["lpm_name"]),
            "study_area": str(selection.loc[key]["study_area"]),
        }
        direct_path = CAMPAIGN / "results" / key / "direct" / "result.json"
        analysis_path = CAMPAIGN / "results" / key / "analysis" / "result.json"
        if direct_path.is_file():
            direct = json.loads(direct_path.read_text(encoding="utf-8"))
            row.update(
                input_variant=direct["input_variant"],
                direct_equivalent=direct["forward_equivalence_0p25_sigma"],
                direct_rms_sigma=direct["pyages_minus_archived_rms_sigma"],
                published_l1_percent=direct["published_pyages_scores"][
                    "relative_l1_percent"
                ],
            )
        if analysis_path.is_file():
            analysis = json.loads(analysis_path.read_text(encoding="utf-8"))
            row.update(
                mcmc_status=analysis["mcmc_qualification_status"],
                comparison_scope=analysis["comparison_scope"],
                max_rhat=analysis["max_rhat"],
                min_bulk_ess=analysis["min_bulk_ess"],
                min_tail_ess=analysis["min_tail_ess"],
                acceptance_mean=analysis["acceptance_rate_mean"],
                minimum_l1_percent=analysis["minimum_relative_l1_percent"],
                boundary_contact=analysis["boundary_contact"],
            )
        rows.append(row)
    frame = pd.DataFrame(rows)
    summary_root = CAMPAIGN / "summary_current"
    summary_root.mkdir(parents=True, exist_ok=True)
    frame.to_csv(summary_root / "case_summary.csv", index=False, float_format="%.17g")
    completed = cast(
        pd.DataFrame,
        (
            frame.loc[frame["mcmc_status"].notna(), :]
            if "mcmc_status" in frame
            else frame.iloc[0:0]
        ),
    )
    lines = [
        "# Analyse provisoire — problème direct vers MCMC",
        "",
        "Cette campagne est indépendante des optimisations déterministes précédentes.",
        "",
        f"Calculs directs terminés : **{int(frame['direct_rms_sigma'].notna().sum()) if 'direct_rms_sigma' in frame else 0}/{len(frame)}**.  ",
        f"MCMC analysées : **{len(completed)}/{len(frame)}**.",
        "",
    ]
    if len(completed):
        qualified = int((completed["mcmc_status"] == "qualified").sum())
        comparable = int(
            (completed["comparison_scope"] == "cross_software_eligible").sum()
        )
        lines.extend(
            [
                f"MCMC qualifiées : **{qualified}/{len(completed)}**.  ",
                f"Comparaisons interlogiciels éligibles : **{comparable}/{len(completed)}**.",
                "",
                "| Cas | Entrée | Direct | MCMC | R-hat max | ESS bulk min | Acceptation | J min (%) |",
                "|---|---|---|---|---:|---:|---:|---:|",
            ]
        )
        ordered = completed.sort_values(by="mcmc_priority").head(40)
        summary_rows = cast(list[dict[str, object]], ordered.to_dict(orient="records"))
        for item in summary_rows:
            lines.append(
                f"| `{item['candidate_key']}` | {item['input_variant']} | "
                f"{'équiv.' if bool(item['direct_equivalent']) else 'diagnostic'} | "
                f"{item['mcmc_status']} | "
                f"{_as_float(item['max_rhat'], field='max_rhat'):.4g} | "
                f"{_as_float(item['min_bulk_ess'], field='min_bulk_ess'):.4g} | "
                f"{_as_float(item['acceptance_mean'], field='acceptance_mean'):.3f} | "
                f"{_as_float(item['minimum_l1_percent'], field='minimum_l1_percent'):.5g} |"
            )
    lines.extend(
        [
            "",
            "Les cas dont le modèle direct n'est pas équivalent sont simulés pour le diagnostic du code, mais exclus des conclusions interlogiciels.",
            "",
        ]
    )
    (CAMPAIGN / "ANALYSE_PROVISOIRE.md").write_text("\n".join(lines), encoding="utf-8")


def manifest() -> dict[str, object]:
    """Build the semantic run contract for the configured selection."""
    selection_payload = "\n".join(CASES).encode("utf-8")
    semantic = {
        "schema_version": 1,
        "campaign_kind": "pyages-article-usgs-relative-l1",
        "selection_mode": "prepared registry order, optionally filtered or sharded",
        "selected_cases": len(CASES),
        "uses_previous_deterministic_optimization": False,
        "protocol": {
            "objective": reference.ObjectiveSpec.relative_l1().to_dict(),
            "likelihood": reference.RelativeL1PercentLikelihood().to_dict(),
            "chains": CHAINS,
            "pilot_steps": PILOT_STEPS,
            "production_steps": PRODUCTION_STEPS,
            "burn_in": BURN_IN,
            "thinning": THINNING,
            "proposal_multiplier": f"{PROPOSAL_REDUCTION} * 2.38/sqrt(d)",
            "start_policy": "published point plus five deterministic Halton interior points",
        },
        "selection_sha256": hashlib.sha256(selection_payload).hexdigest().upper(),
        "script_sha256": sha256_file(Path(__file__)),
        "reference_script_sha256": sha256_file(Path(reference.__file__)),
        "prepared_inputs_manifest_sha256": sha256_file(
            CAMPAIGN / "prepared_inputs_manifest.json"
        ),
    }
    return semantic


def write_run_documents(*, status: str, stage: str) -> None:
    """Keep the reproducible run contract separate from volatile execution data."""
    write_json(CAMPAIGN / "run_contract.json", manifest())
    write_json(
        CAMPAIGN / "run_execution.json",
        {
            "schema_version": 1,
            "status": status,
            "stage": stage,
            "workers": WORKERS,
            "selected_cases": len(CASES),
            **execution_metadata(),
        },
    )


def run_stage(stage: str, function: Callable[[str], dict[str, object]]) -> None:
    """Execute pending cases for one stage with durable failure capture."""
    pending = [
        key
        for key in CASES
        if not result_exists(key, stage) and not failure_path(key, stage).is_file()
    ]
    if not pending:
        write_progress(f"{stage}: déjà complet")
        return
    print(f"{utc_now()} {stage}: {len(pending)} cas, {WORKERS} processus", flush=True)
    active: dict[Future[dict[str, object]], str] = {}
    with ProcessPoolExecutor(max_workers=WORKERS) as executor:
        for key in pending:
            active[executor.submit(function, key)] = key
        write_progress(stage, list(active.values())[:WORKERS])
        completed = 0
        processed = 0
        for future in as_completed(active):
            key = active[future]
            try:
                result = future.result()
            except BaseException as error:
                capture_failure(key, stage, error)
                print(
                    f"{utc_now()} {stage}: ECHEC {key}: {ascii(error)}",
                    flush=True,
                )
            else:
                completed += 1
                if stage == "direct":
                    detail = (
                        "RMS="
                        f"{_as_float(result['pyages_minus_archived_rms_sigma'], field='direct_rms_sigma'):.5g} sigma "
                        f"eq={result['forward_equivalence_0p25_sigma']}"
                    )
                else:
                    detail = (
                        f"{result['mcmc_qualification_status']} "
                        f"Rhat={result.get('max_rhat')} "
                        "Jmin="
                        f"{_as_float(result['minimum_relative_l1_percent'], field='minimum_l1_percent'):.5g}%"
                    )
                print(
                    f"{utc_now()} {stage}: {completed}/{len(pending)} {key} {detail}",
                    flush=True,
                )
            processed += 1
            progress_interval = 25 if stage == "direct" else 1
            summary_interval = 50 if stage == "direct" else 5
            if processed % progress_interval == 0 or processed == len(active):
                write_progress(stage)
            if processed % summary_interval == 0 or processed == len(active):
                write_summary()
    write_progress(f"{stage}: terminé")


def smoke_test() -> None:
    """Exercise problem construction, starts, and direct scoring on one case."""
    key = CASES[0]
    case, problem = reference.make_problem(key, CAMPAIGN / "smoke" / "runtime")
    assert problem.lpm is not None
    published = reference.source_runner.published_free(case)
    names = list(problem.lpm.get_param_names())
    ranges = {
        str(name): [float(bounds[0]), float(bounds[1])]
        for name, bounds in problem.lpm.get_calibration_ranges().items()
    }
    starts = direct_starts(names, ranges, published)
    if len(starts) != CHAINS or starts[0] != published:
        raise AssertionError("direct start policy failed")
    scores = reference.score_parameters(problem, published)
    if not math.isfinite(float(scores["relative_l1_percent"])):
        raise AssertionError("non-finite direct score")
    print(
        f"smoke test OK: {key}, d={len(names)}, Jpub={scores['relative_l1_percent']:.6g}%",
        flush=True,
    )


def acquire_lock() -> None:
    """Acquire or refresh the single-supervisor campaign lock."""
    path = CAMPAIGN / "supervisor.lock.json"
    if path.is_file():
        payload = json.loads(path.read_text(encoding="utf-8"))
        pid = int(payload.get("pid", -1))
        if pid > 0 and psutil.pid_exists(pid) and pid != os.getpid():
            raise RuntimeError(f"campaign supervisor already running with PID {pid}")
    write_json(path, {"pid": os.getpid(), "started_utc": utc_now()})


def run_all() -> None:
    """Run the direct and MCMC stages for the configured case selection."""
    CAMPAIGN.mkdir(parents=True, exist_ok=True)
    acquire_lock()
    # A previous supervisor may have stopped while printing a successful
    # result. Remove only a stale failure marker whose final result exists.
    for stage in ("direct", "mcmc"):
        for key in CASES:
            stale = failure_path(key, stage)
            if stale.is_file() and result_exists(key, stage):
                stale.unlink()
    write_run_documents(status="running", stage="all")
    write_progress("initialisation")
    write_summary()
    run_stage("direct", run_direct_case)
    run_stage("mcmc", run_mcmc_case)
    write_summary()
    write_progress("terminé")
    write_run_documents(status="complete", stage="all")
    write_json(
        CAMPAIGN / "supervisor.lock.json",
        {"pid": os.getpid(), "finished_utc": utc_now(), "status": "complete"},
    )


def execute(*, stage: str = "all", smoke: bool = False) -> None:
    """Execute a configured selection, preserving resumable terminal files."""
    if smoke:
        smoke_test()
        return
    if stage == "all":
        run_all()
        return
    CAMPAIGN.mkdir(parents=True, exist_ok=True)
    acquire_lock()
    write_run_documents(status="running", stage=stage)
    function = run_direct_case if stage == "direct" else run_mcmc_case
    run_stage(stage, function)
    write_summary()
    write_run_documents(status="complete", stage=stage)
    write_json(
        CAMPAIGN / "supervisor.lock.json",
        {"pid": os.getpid(), "finished_utc": utc_now(), "status": "complete"},
    )


def main() -> None:
    """Configure and execute the USGS campaign from command-line options."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--campaign", type=Path, required=True)
    parser.add_argument("--smoke", action="store_true")
    parser.add_argument("--stage", choices=("direct", "mcmc", "all"), default="all")
    parser.add_argument(
        "--workers", type=int, default=max(1, min(os.cpu_count() or 1, 12))
    )
    parser.add_argument("--shard", help="one-based I/N case partition")
    parser.add_argument("--case-file", type=Path)
    parser.add_argument("--max-cases", type=int, help="test-only registry prefix")
    arguments = parser.parse_args()
    configure(
        arguments.campaign,
        workers=arguments.workers,
        shard=arguments.shard,
        case_file=arguments.case_file,
        max_cases=arguments.max_cases,
    )
    execute(stage=arguments.stage, smoke=arguments.smoke)


if __name__ == "__main__":
    main()
