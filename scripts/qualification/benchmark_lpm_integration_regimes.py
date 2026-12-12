# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1
# pyright: reportArgumentType=false

"""Run the multi-distribution continuous-integration qualification.

The campaign identifies distribution and parameter regimes in which prepared
CDF--partial-first-moment convolution materially reduces repeated evaluation
cost.  It validates all continuous built-in families against adaptive PDF
quadrature and compares them with an accuracy-matched fixed midpoint grid.
Results are staged separately and published atomically so partial and complete
runs cannot be mixed.
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
import tempfile
from collections.abc import Sequence
from dataclasses import asdict, replace
from pathlib import Path
from typing import Any

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from pyages.tracer import build_tracer
from scripts.qualification.lpm_integration_regimes.catalog import select_cases
from scripts.qualification.lpm_integration_regimes.config import ExperimentConfig
from scripts.qualification.lpm_integration_regimes.evidence import (
    EXPECTED_ARTIFACT_PATHS,
    write_manifest,
)
from scripts.qualification.lpm_integration_regimes.numerics import (
    tracer_response_curve,
)
from scripts.qualification.lpm_integration_regimes.plotting import (
    plot_gain_by_model,
    plot_resolution_map,
    plot_speed_regimes,
)
from scripts.qualification.lpm_integration_regimes.reporting import build_report
from scripts.qualification.lpm_integration_regimes.study import (
    build_case_table,
    build_resolution_requirements,
    classify_gains,
    run_accuracy_validation,
    run_fixed_grid_convergence,
    run_repeated_costs,
)

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_OUTPUT = ROOT / "results" / "lpm_integration_regimes"

__all__ = [
    "DEFAULT_OUTPUT",
    "EXPECTED_ARTIFACT_PATHS",
    "ExperimentConfig",
    "main",
    "run_experiment",
]


def _run_experiment_in_directory(
    output: Path,
    config: ExperimentConfig,
) -> dict[str, Any]:
    output.mkdir(parents=True, exist_ok=True)
    figures = output / "figures"
    figures.mkdir(parents=True, exist_ok=True)
    cases = select_cases(config.case_ids)
    tracer = build_tracer("cfc11")
    response = tracer_response_curve(tracer, config.observation_date)

    print("Describing distribution cases", flush=True)
    case_table = build_case_table(cases, response)
    case_table.to_csv(output / "case_catalog.csv", index=False)

    accuracy = run_accuracy_validation(cases, response, tracer, config)
    accuracy.to_csv(output / "accuracy_validation.csv", index=False)

    convergence = run_fixed_grid_convergence(cases, response, case_table, config)
    convergence.to_csv(output / "fixed_grid_convergence.csv", index=False)
    requirements = build_resolution_requirements(convergence, config)
    requirements.to_csv(output / "fixed_grid_requirements.csv", index=False)

    timings = run_repeated_costs(
        cases,
        response,
        tracer,
        requirements,
        config,
    )
    timings.to_csv(output / "timing_summary.csv", index=False)
    gains = classify_gains(timings, case_table, config).merge(
        requirements.loc[
            :,
            [
                "case_id",
                "target_relative_error",
                "required_intervals",
                "required_grid_spacing_years",
            ],
        ],
        on=["case_id", "target_relative_error"],
        how="left",
        validate="one_to_one",
    )
    gains.to_csv(output / "gain_classification.csv", index=False)

    print("Rendering figures and report", flush=True)
    plot_resolution_map(requirements, case_table, figures, config)
    plot_speed_regimes(gains, figures, config)
    plot_gain_by_model(gains, figures, config)
    build_report(
        output,
        config,
        case_table,
        accuracy,
        convergence,
        requirements,
        gains,
    )

    focus_target = min(config.target_relative_errors)
    focus = gains.loc[gains["target_relative_error"] == focus_target]
    production_max = float(accuracy["pyages_absolute_relative_error"].max())
    adaptive_max = float(accuracy["adaptive_absolute_relative_error"].max())
    summary = {
        "status": (
            "PASS" if production_max < 5.0e-5 and adaptive_max < 5.0e-5 else "REVIEW"
        ),
        "case_count": len(cases),
        "model_count": int(case_table["model"].nunique()),
        "models": sorted(case_table["model"].unique().tolist()),
        "focus_target_relative_error": focus_target,
        "pyages_maximum_absolute_relative_error": production_max,
        "adaptive_maximum_absolute_relative_error": adaptive_max,
        "fixed_grid_target_reached_count": int(
            (focus["resolution_status"] == "tested").sum()
        ),
        "fixed_grid_gain_at_least_10x_count": int(
            focus["fixed_grid_gain_at_least_10x"].sum()
        ),
        "fixed_grid_gain_at_least_100x_count": int(
            focus["fixed_grid_gain_at_least_100x"].sum()
        ),
        "fixed_grid_matched_gain_at_least_10x_count": int(
            focus["matched_fixed_grid_gain_at_least_10x"].sum()
        ),
        "fixed_grid_matched_gain_at_least_100x_count": int(
            focus["matched_fixed_grid_gain_at_least_100x"].sum()
        ),
        "fixed_grid_unresolved_lower_bound_at_least_10x_count": int(
            focus["unresolved_lower_bound_at_least_10x"].sum()
        ),
        "fixed_grid_unresolved_lower_bound_at_least_100x_count": int(
            focus["unresolved_lower_bound_at_least_100x"].sum()
        ),
        "adaptive_gain_at_least_2x_count": int(
            focus["adaptive_gain_at_least_2x"].sum()
        ),
        "fixed_grid_to_pyages_ratio_minimum": float(
            focus["fixed_grid_to_pyages_time_ratio"].min()
        ),
        "fixed_grid_to_pyages_ratio_median": float(
            focus["fixed_grid_to_pyages_time_ratio"].median()
        ),
        "fixed_grid_to_pyages_ratio_maximum": float(
            focus["fixed_grid_to_pyages_time_ratio"].max()
        ),
        "adaptive_to_pyages_ratio_minimum": float(
            focus["adaptive_to_pyages_time_ratio"].min()
        ),
        "adaptive_to_pyages_ratio_median": float(
            focus["adaptive_to_pyages_time_ratio"].median()
        ),
        "adaptive_to_pyages_ratio_maximum": float(
            focus["adaptive_to_pyages_time_ratio"].max()
        ),
        "config": asdict(config),
    }
    (output / "summary.json").write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    write_manifest(output, config, set(case_table["model"]))
    return summary


def _require_available_output(output: Path) -> None:
    if not output.exists():
        return
    if not output.is_dir():
        raise FileExistsError(f"output path exists and is not a directory: {output}")
    if next(output.iterdir(), None) is not None:
        raise FileExistsError(
            "output directory is not empty; use a new directory so separate "
            f"qualification runs cannot mix: {output}"
        )


def run_experiment(output: Path, config: ExperimentConfig) -> dict[str, Any]:
    """Validate, execute, and atomically publish one evidence set."""
    config.validate()
    output = output.resolve()
    _require_available_output(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    staging = Path(
        tempfile.mkdtemp(prefix=f".{output.name}.staging-", dir=output.parent)
    )
    try:
        summary = _run_experiment_in_directory(staging, config)
        if output.exists():
            output.rmdir()
        staging.rename(output)
        return summary
    finally:
        if staging.exists():
            shutil.rmtree(staging, ignore_errors=True)


def main(argv: Sequence[str] | None = None) -> int:
    """Run the integration-regime benchmark from command-line arguments."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT,
        help="new or empty directory populated atomically after a complete run",
    )
    parser.add_argument(
        "--quick",
        action="store_true",
        help="run the reduced contract profile (not publication evidence)",
    )
    parser.add_argument("--timing-repeat", type=int)
    args = parser.parse_args(argv)
    config = ExperimentConfig.quick() if args.quick else ExperimentConfig()
    if args.timing_repeat is not None:
        config = replace(config, timing_repeat=args.timing_repeat)
    summary = run_experiment(args.output, config)
    print(json.dumps(summary, indent=2, sort_keys=True), flush=True)
    return 0 if summary["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
