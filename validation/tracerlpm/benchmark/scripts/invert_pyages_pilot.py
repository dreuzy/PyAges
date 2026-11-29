# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Invert no-noise one- and two-parameter pilots with current PyAges."""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path
from typing import Literal

import numpy as np
import yaml

from pyages import __version__
from pyages.calibration import InversionResult, ObjectiveSpec, invert_lpm
from pyages.tracer.tracer_root import Tracer

from .generate_inputs import BENCHMARK_ROOT
from .generate_inversion_pilot import (
    DEFAULT_CONFIG,
    OUTPUT_DIR,
    SOURCE_REPOSITORY_ROOT,
    expanded_cases,
)
from .pyages_inversion_adapter import PARAMETER_NAMES, prepare_problem

RESULT_DIR = BENCHMARK_ROOT / "generated" / "inversion"
RESULT_SCHEMA_VERSION = 2
OBJECTIVE_NAMES = ("relative_l1", "relative_l2", "uncertainty_l2")
OPTIMIZER_NAMES = ("auto", "powell", "l-bfgs-b")


def invert(
    config_path: Path = DEFAULT_CONFIG,
    observation_dir: Path = OUTPUT_DIR,
    result_dir: Path = RESULT_DIR,
    case_ids: set[str] | None = None,
    objective_name: str | None = None,
    optimizer_name: str | None = None,
) -> dict:
    """Run every selected inversion case and write its detailed result."""
    config_bytes = config_path.read_bytes()
    config = yaml.safe_load(config_bytes)
    objective = _objective_spec(config, objective_name)
    config_sha256 = hashlib.sha256(config_bytes).hexdigest()
    summaries = []
    for case in expanded_cases(config):
        if case_ids is not None and case["case_id"] not in case_ids:
            continue
        if case["model"] not in PARAMETER_NAMES:
            raise ValueError("Le pilote PyAges accepte EMM, EPM ou DM")
        summary = _invert_case(
            config,
            case,
            observation_dir,
            objective=objective,
            optimizer_name=optimizer_name,
            config_sha256=config_sha256,
        )
        _write_case_result(summary, result_dir / case["case_id"])
        summaries.append(summary)
    return {"schema_version": RESULT_SCHEMA_VERSION, "cases": summaries}


def _objective_spec(config: dict, requested: str | None) -> ObjectiveSpec:
    """Resolve one explicit public objective for the complete selected run."""
    name = requested or config["objective"].get("selected", "uncertainty_l2")
    aliases = {"weighted_l2": "uncertainty_l2"}
    name = aliases.get(name, name)
    relative_floor = float(config["objective"].get("relative_floor", 1e-12))
    if name == "relative_l1":
        return ObjectiveSpec.relative_l1(relative_floor=relative_floor)
    if name == "relative_l2":
        return ObjectiveSpec.relative_l2(relative_floor=relative_floor)
    if name == "uncertainty_l2":
        return ObjectiveSpec(
            loss="l2", scale="uncertainty", relative_floor=relative_floor
        )
    raise ValueError(
        f"Objectif inconnu {name!r}; valeurs attendues: {', '.join(OBJECTIVE_NAMES)}"
    )


def _invert_case(
    config: dict,
    case: dict,
    observation_dir: Path,
    *,
    objective: ObjectiveSpec,
    optimizer_name: str | None,
    config_sha256: str,
) -> dict:
    observations, problem, adapter, starts, bounds, observation_sha256 = (
        _prepare_case(config, case, observation_dir)
    )
    optimizer, options = _optimizer_settings(str(case["model"]), optimizer_name)
    result = invert_lpm(
        problem,
        objective=objective,
        optimizer=optimizer,
        starts=starts,
        options=options,
    )
    rows = _concentration_rows(observations, result.residuals)
    return _build_summary(
        case,
        result,
        bounds,
        starts,
        rows,
        config_sha256=config_sha256,
        observation_sha256=observation_sha256,
        coordinate_system=adapter.coordinate_provenance(),
    )


def _prepare_case(
    config: dict,
    case: dict,
    observation_dir: Path,
) -> tuple:
    """Build the immutable target inputs shared by execution and resume checks."""
    observations = _load_observations(observation_dir, case["case_id"])
    tracers = _load_tracers(observations, observation_dir)
    observed = np.asarray(
        [float(row["observed_concentration"]) for row in observations]
    )
    scales = _objective_scales(config, case, observations, tracers, observed)
    problem, adapter, starts, bounds = prepare_problem(
        config,
        case,
        observations,
        scales,
        tracer_data_directory=SOURCE_REPOSITORY_ROOT / "data_core" / "data_tracer",
    )
    observation_path = observation_dir / f"{case['case_id']}.csv"
    return (
        observations,
        problem,
        adapter,
        starts,
        bounds,
        hashlib.sha256(observation_path.read_bytes()).hexdigest(),
    )


def case_fingerprint(
    config_path: Path,
    observation_dir: Path,
    case_id: str,
) -> dict[str, str]:
    """Return the exact provenance expected for one resumable case."""
    config_bytes = config_path.read_bytes()
    config = yaml.safe_load(config_bytes)
    matching = [case for case in expanded_cases(config) if case["case_id"] == case_id]
    if len(matching) != 1:
        raise ValueError(f"Cas absent ou ambigu dans la configuration: {case_id}")
    _, problem, _, starts, bounds, observation_sha256 = _prepare_case(
        config, matching[0], observation_dir
    )
    return {
        "config_sha256": hashlib.sha256(config_bytes).hexdigest(),
        "observation_sha256": observation_sha256,
        "target_sha256": problem.target_signature().sha256,
        "bounds_sha256": _json_sha256(bounds),
        "initializations_sha256": _json_sha256(starts),
    }


def _load_observations(observation_dir: Path, case_id: str) -> list[dict]:
    path = observation_dir / f"{case_id}.csv"
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def _load_tracers(observations: list[dict], observation_dir: Path) -> dict[str, Tracer]:
    tracers = {}
    for row in observations:
        root = (
            observation_dir / "normalized_tracers"
            if row["tracer"] == "cfc12"
            else SOURCE_REPOSITORY_ROOT / "data_core" / "data_tracer"
        )
        tracers[row["tracer"]] = Tracer(root, row["tracer"])
    return tracers


def _objective_scales(
    config: dict,
    case: dict,
    observations: list[dict],
    tracers: dict[str, Tracer],
    observed: np.ndarray,
) -> np.ndarray:
    configured = config["objective"]["relative_standard_deviation"]
    relative_std = (
        float(case["noise"]["relative_standard_deviation"])
        if configured == "match_noise"
        else float(configured)
    )
    floor_fraction = float(
        config["objective"]["absolute_floor_fraction_of_tracer_maximum"]
    )
    return np.asarray(
        [
            max(
                relative_std * value,
                floor_fraction * tracers[row["tracer"]].max_value(),
            )
            for row, value in zip(observations, observed, strict=False)
        ]
    )


def _optimizer_settings(
    model_name: str,
    requested: str | None = None,
) -> tuple[Literal["powell", "l-bfgs-b"], dict[str, float | int]]:
    """Preserve the pilot's optimizer and numerical controls through the API."""
    selected = requested or "auto"
    if selected not in OPTIMIZER_NAMES:
        raise ValueError(
            f"Optimiseur inconnu {selected!r}; valeurs attendues: "
            f"{', '.join(OPTIMIZER_NAMES)}"
        )
    if selected == "auto":
        selected = "powell" if model_name == "EPM" else "l-bfgs-b"
    if selected == "powell":
        return "powell", {"xtol": 1e-7, "ftol": 1e-10, "maxiter": 2000}
    return "l-bfgs-b", {"ftol": 1e-12, "maxiter": 2000}


def _json_sha256(value: object) -> str:
    encoded = json.dumps(
        value,
        sort_keys=True,
        separators=(",", ":"),
        allow_nan=False,
    ).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def _concentration_rows(observations: list[dict], residuals: tuple) -> list[dict]:
    """Retain the legacy concentration CSV columns from public residuals."""
    rows = []
    for source, residual in zip(observations, residuals, strict=True):
        rows.append(
            {
                "tracer": source["tracer"],
                "observed": float(residual.observed),
                "calculated": float(residual.modeled),
                "residual": float(residual.residual),
                "normalized_residual": float(residual.standardized_residual),
            }
        )
    return rows


def _build_summary(
    case: dict,
    result: InversionResult,
    bounds: dict[str, tuple[float, float]],
    starts: list[dict[str, float]],
    rows: list[dict],
    *,
    config_sha256: str,
    observation_sha256: str,
    coordinate_system: dict,
) -> dict:
    parameter_names = PARAMETER_NAMES[str(case["model"])]
    estimated = {name: float(result.parameters[name]) for name in parameter_names}
    truth = {name: float(case["true_parameters"][name]) for name in parameter_names}
    true_tau = float(case["true_parameters"]["tau"])
    attempts = []
    for attempt in result.attempts:
        serialized = attempt.to_dict()
        initial = [float(attempt.initial_parameters[name]) for name in parameter_names]
        candidate = (
            None
            if attempt.parameters is None
            else [float(attempt.parameters[name]) for name in parameter_names]
        )
        attempts.append(
            {
                "initial": initial,
                "estimated": candidate,
                "objective": (
                    float(attempt.objective_value)
                    if np.isfinite(attempt.objective_value)
                    else None
                ),
                "success": bool(attempt.success),
                **serialized,
            }
        )
    return {
        "schema_version": RESULT_SCHEMA_VERSION,
        "case_id": case["case_id"],
        "model": case["model"],
        "true_tau": true_tau,
        "estimated_tau": estimated["tau"],
        "tau_absolute_error": abs(estimated["tau"] - true_tau),
        "true_parameters": truth,
        "parameters": estimated,
        "estimated_parameters": estimated,
        "parameter_bounds": {
            name: [float(value) for value in bounds[name]] for name in parameter_names
        },
        "initial_values": starts,
        "parameter_absolute_errors": {
            name: abs(estimated[name] - truth[name]) for name in parameter_names
        },
        "objective": result.objective.to_dict(),
        "objective_name": result.objective_name,
        "objective_value": float(result.objective_value),
        # Compatibility: this field remains chi-square even when another
        # deterministic objective selected the fitted state.
        "objective_chi_square": float(result.metrics["chi_square"]),
        "metrics": dict(result.metrics),
        "optimizer_success": bool(result.success),
        "optimizer_message": str(result.message),
        "optimizer": result.optimizer,
        "optimizer_options": dict(result.optimizer_options),
        "optimizer_status": int(result.status),
        "iterations": int(result.iterations),
        "evaluations": int(result.evaluations),
        "runtime_seconds": float(result.runtime_seconds),
        "best_attempt_index": int(result.best_attempt_index),
        "attempt_count": len(result.attempts),
        "maximum_recalculated_relative_error": float(
            result.metrics["maximum_absolute_relative_residual"]
        ),
        "concentrations": rows,
        "residuals": [record.to_dict() for record in result.residuals],
        "attempts": attempts,
        "target_sha256": result.target_sha256,
        "provenance": {
            "inversion_api": "pyages.calibration.invert_lpm",
            "pyages_version": __version__,
            "config_sha256": config_sha256,
            "observation_sha256": observation_sha256,
            "target_sha256": result.target_sha256,
            "bounds_sha256": _json_sha256(bounds),
            "initializations_sha256": _json_sha256(starts),
            "coordinate_system": coordinate_system,
        },
    }


def _write_case_result(summary: dict, target: Path) -> None:
    target.mkdir(parents=True, exist_ok=True)
    (target / "pyages-result.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8"
    )
    rows = summary["concentrations"]
    with (target / "pyages-concentrations.csv").open(
        "w", encoding="utf-8", newline=""
    ) as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    parser.add_argument("--observations", type=Path, default=OUTPUT_DIR)
    parser.add_argument("--results", type=Path, default=RESULT_DIR)
    parser.add_argument("--case", action="append", dest="case_ids")
    parser.add_argument(
        "--objective",
        choices=[*OBJECTIVE_NAMES, "weighted_l2"],
        default=None,
    )
    parser.add_argument("--optimizer", choices=OPTIMIZER_NAMES, default=None)
    args = parser.parse_args()
    print(
        json.dumps(
            invert(
                config_path=args.config,
                observation_dir=args.observations,
                result_dir=args.results,
                case_ids=None if args.case_ids is None else set(args.case_ids),
                objective_name=args.objective,
                optimizer_name=args.optimizer,
            ),
            indent=2,
        )
    )
