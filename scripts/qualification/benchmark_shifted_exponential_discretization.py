# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Run the shifted-exponential discretization qualification.

The benchmark varies the shifted-exponential scale and lower-support shift and
compares the production PyAges CDF--partial-first-moment convolution with a
closed-form affine case, independent adaptive CFC-11 quadrature, and fixed
regular-grid Simpson rules.  It evaluates accuracy, residual and chronology
regularity, grid-phase convergence, preparation cost, repeated cost, and the
one- and four-tracer prepared calibration hot paths.

This module is the stable import and command-line facade.  The implementation
is split by responsibility under
``scripts.qualification.shifted_discretization``; existing imports are
re-exported here for compatibility.  A run is first completed in an isolated
staging directory and is published by atomic rename only after all tables,
figures, report content, and provenance hashes have been produced.  A
non-empty output target is refused so evidence from separate runs cannot mix.
See the implementation package's ``README.md`` for architecture, schemas, and
extension guidance.
"""

from __future__ import annotations

import argparse
import json
import shutil
import tempfile
from collections.abc import Sequence
from dataclasses import asdict
from pathlib import Path
from typing import Any

import pandas as pd

from scripts.qualification.shifted_discretization.cases import (
    run_affine_case,
    run_cfc11_case,
    run_cfc11_time_curve,
    summarize_regularity,
)
from scripts.qualification.shifted_discretization.config import (
    SIMPSON_CONVERGENCE_INTERVALS,
    ExperimentConfig,
)
from scripts.qualification.shifted_discretization.evidence import (
    EXPECTED_ARTIFACT_PATHS,
    _git_value,
    _sha256,
    write_manifest,
)
from scripts.qualification.shifted_discretization.numerics import (
    PiecewiseLinearResponse,
    PreparedSimpsonKernel,
    _method_rows,
    _relative_error,
    _set_shifted_parameters,
    adaptive_expectation,
    affine_exact_expectation,
    composite_simpson_sweep,
    prepare_simpson_kernel,
    shifted_exponential_pdf,
    tracer_response_curve,
)
from scripts.qualification.shifted_discretization.plotting import (
    _figure_method_label,
    _method_color,
    _method_label,
    _set_scale_ticks,
    plot_affine_case,
    plot_affine_panels,
    plot_cfc11_case,
    plot_cfc11_panels,
    plot_cfc11_time_curve,
    plot_same_tolerance_speed_ratios,
    plot_simpson_convergence,
    plot_timings,
)
from scripts.qualification.shifted_discretization.reporting import (
    _campaign_projection_table,
    _format_duration,
    _format_large_count,
    _format_memory,
    _markdown_table,
    _pyages_hot_path_report_table,
    _report_tables,
    _same_tolerance_report_table,
    _simpson_requirement_report_table,
    _time_curve_report_table,
    build_report,
)
from scripts.qualification.shifted_discretization.timing import (
    _adaptive_timing_counts,
    _adaptive_timing_total,
    _median_elapsed,
    _piecewise_linear_shifted_exponential_expectation,
    _prepared_simpson_exponential_sweep,
    _pyages_group_fixed_total,
    _pyages_group_varying_total,
    _pyages_parameter_update_total,
    _pyages_timing_total,
    _simpson_phase_stress_shifts,
    _simpson_requirement_rows,
    _simpson_timing_total,
    attach_simpson_cost_estimates,
    build_same_tolerance_costs,
    response_upper_age,
    run_adaptive_tolerance_timings,
    run_pyages_hot_path_audit,
    run_simpson_convergence,
    run_simpson_cost_probe,
    run_timings,
)

__all__ = [
    "DEFAULT_OUTPUT",
    "EXPECTED_ARTIFACT_PATHS",
    "SIMPSON_CONVERGENCE_INTERVALS",
    "ExperimentConfig",
    "PiecewiseLinearResponse",
    "PreparedSimpsonKernel",
    "_adaptive_timing_counts",
    "_adaptive_timing_total",
    "_campaign_projection_table",
    "_figure_method_label",
    "_format_duration",
    "_format_large_count",
    "_format_memory",
    "_git_value",
    "_markdown_table",
    "_median_elapsed",
    "_method_color",
    "_method_label",
    "_method_rows",
    "_piecewise_linear_shifted_exponential_expectation",
    "_prepared_simpson_exponential_sweep",
    "_pyages_group_fixed_total",
    "_pyages_group_varying_total",
    "_pyages_hot_path_report_table",
    "_pyages_parameter_update_total",
    "_pyages_timing_total",
    "_relative_error",
    "_report_tables",
    "_same_tolerance_report_table",
    "_set_scale_ticks",
    "_set_shifted_parameters",
    "_sha256",
    "_simpson_phase_stress_shifts",
    "_simpson_requirement_report_table",
    "_simpson_requirement_rows",
    "_simpson_timing_total",
    "_time_curve_report_table",
    "adaptive_expectation",
    "affine_exact_expectation",
    "attach_simpson_cost_estimates",
    "build_report",
    "build_same_tolerance_costs",
    "composite_simpson_sweep",
    "main",
    "plot_affine_case",
    "plot_affine_panels",
    "plot_cfc11_case",
    "plot_cfc11_panels",
    "plot_cfc11_time_curve",
    "plot_same_tolerance_speed_ratios",
    "plot_simpson_convergence",
    "plot_timings",
    "prepare_simpson_kernel",
    "response_upper_age",
    "run_adaptive_tolerance_timings",
    "run_affine_case",
    "run_cfc11_case",
    "run_cfc11_time_curve",
    "run_experiment",
    "run_pyages_hot_path_audit",
    "run_simpson_convergence",
    "run_simpson_cost_probe",
    "run_timings",
    "shifted_exponential_pdf",
    "summarize_regularity",
    "tracer_response_curve",
    "write_manifest",
]

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_OUTPUT = ROOT / "results" / "shifted_exponential_discretization"


def _run_experiment_in_directory(
    output: Path,
    config: ExperimentConfig,
) -> dict[str, Any]:
    """Populate one isolated directory with the complete evidence set.

    Stages execute in dependency order: accuracy cases, regularity summaries,
    timing and convergence studies, matched-cost joins, figures, JSON summary,
    French report, and finally the integrity manifest.  The returned summary
    is the same mapping serialized to ``summary.json``.  This internal helper
    assumes that ``output`` is disposable staging space.
    """

    output = output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    figures = output / "figures"
    figures.mkdir(parents=True, exist_ok=True)

    print("Running analytic affine case", flush=True)
    analytical = run_affine_case(config)
    analytical.to_csv(output / "analytical_sweep.csv", index=False)

    cfc, cfc_metadata, response = run_cfc11_case(config)
    cfc.to_csv(output / "cfc11_sweep.csv", index=False)
    print("Generating a fixed-distribution CFC-11 time curve", flush=True)
    time_curve, time_curve_summary = run_cfc11_time_curve(config)
    time_curve.to_csv(output / "cfc11_time_curve.csv", index=False)
    time_curve_summary.to_csv(output / "cfc11_time_curve_summary.csv", index=False)
    combined = pd.concat((analytical, cfc), ignore_index=True)
    regularity = summarize_regularity(combined)
    regularity.to_csv(output / "regularity_summary.csv", index=False)

    timings = run_timings(config, response)
    timings.to_csv(output / "timing_summary.csv", index=False)
    print("Timing adaptive quadrature at matched tolerances", flush=True)
    adaptive_tolerance_timings = run_adaptive_tolerance_timings(config, response)
    adaptive_tolerance_timings.to_csv(
        output / "adaptive_tolerance_timings.csv", index=False
    )

    print("Auditing the prepared PyAges calibration hot path", flush=True)
    pyages_hot_path = run_pyages_hot_path_audit(config)
    pyages_hot_path.to_csv(output / "pyages_hot_path_audit.csv", index=False)

    simpson_convergence, simpson_requirements = run_simpson_convergence(
        config,
        response,
    )
    simpson_convergence.to_csv(output / "simpson_convergence.csv", index=False)
    print("Timing a large prepared Simpson grid", flush=True)
    simpson_cost_probe = run_simpson_cost_probe(config, response)
    simpson_cost_probe.to_csv(output / "simpson_cost_probe.csv", index=False)
    simpson_requirements = attach_simpson_cost_estimates(
        simpson_requirements,
        simpson_cost_probe,
    )
    simpson_requirements.to_csv(output / "simpson_requirements.csv", index=False)
    same_tolerance_costs = build_same_tolerance_costs(
        simpson_requirements,
        adaptive_tolerance_timings,
        pyages_hot_path,
    )
    same_tolerance_costs.to_csv(output / "same_tolerance_costs.csv", index=False)

    print("Rendering publication figures", flush=True)
    plot_affine_case(analytical, regularity, figures, config)
    plot_affine_panels(analytical, regularity, figures, config)
    plot_cfc11_case(cfc, regularity, figures, config)
    plot_cfc11_panels(cfc, regularity, figures, config)
    plot_timings(timings, figures, config)
    plot_simpson_convergence(simpson_convergence, figures, config)
    plot_cfc11_time_curve(time_curve, figures, config)
    plot_same_tolerance_speed_ratios(same_tolerance_costs, figures, config)

    pyages_cfc = regularity.loc[
        (regularity["case"] == "cfc11_2010")
        & (regularity["method"] == "pyages_cdf_pfm")
    ]
    regular_cfc = regularity.loc[
        (regularity["case"] == "cfc11_2010")
        & regularity["method"].str.startswith("simpson_")
    ]
    adaptive_timing = timings.loc[timings["method"] == "adaptive_quadrature"]
    focus_requirements = simpson_requirements.loc[
        simpson_requirements["scale_years"] == config.figure_focus_scale
    ]
    summary = {
        "status": "PASS"
        if float(regular_cfc["maximum_absolute_relative_error"].max()) > 0.1
        and float(pyages_cfc["maximum_absolute_relative_error"].max()) < 2.0e-4
        else "REVIEW",
        "cfc11_pyages_maximum_absolute_relative_error": float(
            pyages_cfc["maximum_absolute_relative_error"].max()
        ),
        "cfc11_regular_simpson_maximum_absolute_relative_error": float(
            regular_cfc["maximum_absolute_relative_error"].max()
        ),
        "adaptive_to_pyages_speed_ratio_minimum": float(
            adaptive_timing["speed_ratio_vs_pyages"].min()
        ),
        "adaptive_to_pyages_speed_ratio_maximum": float(
            adaptive_timing["speed_ratio_vs_pyages"].max()
        ),
        "simpson_focus_scale_requirements": {
            f"relative_error_{row.target_maximum_relative_error:g}": int(
                row.estimated_required_intervals
            )
            for row in focus_requirements.itertuples(index=False)
        },
        "pyages_prepared_hot_path": {
            str(int(row.tracer_count)): {
                "tracers": row.tracers,
                "preparation_seconds": float(row.preparation_seconds),
                "varying_parameters_seconds_per_evaluation": float(
                    row.varying_parameters_seconds_per_evaluation
                ),
                "varying_parameters_seconds_1000_evaluations": float(
                    row.varying_parameters_seconds_1000_evaluations
                ),
            }
            for row in pyages_hot_path.loc[
                pyages_hot_path["scale_years"] == config.figure_focus_scale
            ].itertuples(index=False)
        },
        "same_tolerance_focus_scale": {
            f"relative_error_{row.target_maximum_relative_error:g}": {
                "simpson_to_pyages_time_ratio": float(row.simpson_to_pyages_time_ratio),
                "adaptive_to_pyages_time_ratio": float(
                    row.adaptive_to_pyages_time_ratio
                ),
            }
            for row in same_tolerance_costs.loc[
                same_tolerance_costs["scale_years"] == config.figure_focus_scale
            ].itertuples(index=False)
        },
        "cfc11_time_curve": {
            str(row["method"]): {
                "maximum_absolute_relative_error": float(
                    row["maximum_absolute_relative_error"]
                ),
                "maximum_absolute_second_difference": float(
                    row["maximum_absolute_second_difference"]
                ),
            }
            for row in time_curve_summary.to_dict(orient="records")
        },
        "cfc11": cfc_metadata,
        "config": asdict(config),
    }
    (output / "summary.json").write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    build_report(
        output=output,
        config=config,
        summary=regularity,
        timings=timings,
        cfc_metadata=cfc_metadata,
        simpson_convergence=simpson_convergence,
        simpson_requirements=simpson_requirements,
        simpson_cost_probe=simpson_cost_probe,
        pyages_hot_path=pyages_hot_path,
        adaptive_tolerance_timings=adaptive_tolerance_timings,
        same_tolerance_costs=same_tolerance_costs,
        time_curve_summary=time_curve_summary,
    )
    write_manifest(output, config)
    return summary


def _require_available_output(output: Path) -> None:
    """Accept a missing or empty directory and reject every other target.

    A regular file is invalid, and a directory containing even one entry is
    rejected.  The check is intentionally strict because merging two runs
    would invalidate the artifact hashes and scientific provenance.
    """

    if not output.exists():
        return
    if not output.is_dir():
        raise FileExistsError(f"output path exists and is not a directory: {output}")
    if next(output.iterdir(), None) is not None:
        raise FileExistsError(
            "output directory is not empty; choose a new directory so separate "
            f"benchmark executions cannot be mixed: {output}"
        )


def run_experiment(
    output: Path,
    config: ExperimentConfig,
) -> dict[str, Any]:
    """Validate, execute, and atomically publish one complete benchmark run.

    ``output`` may be absent or an empty directory.  Work is performed in a
    temporary sibling and renamed into place only after successful manifest
    creation.  On failure the staging directory is removed and the requested
    output remains absent or empty.  The returned mapping contains the PASS or
    REVIEW verdict, headline diagnostics, CFC metadata, and serialized
    configuration.

    Raises:
        ValueError: If ``config`` violates the numerical protocol.
        FileExistsError: If ``output`` is a file or a non-empty directory.
        RuntimeError: If a numerical or evidence invariant fails.
    """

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
    """Parse CLI options, run the benchmark, and return a process exit code.

    ``--quick`` selects the contract-test protocol; ``--timing-repeat`` only
    overrides its named configuration field.  The JSON summary is printed to
    standard output.  Exit status is zero for ``PASS`` and one for ``REVIEW``;
    invalid inputs and execution failures propagate as exceptions.
    """

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT,
        help="new or empty directory atomically populated after a successful run",
    )
    parser.add_argument(
        "--quick",
        action="store_true",
        help="run the reduced contract-test matrix",
    )
    parser.add_argument(
        "--timing-repeat",
        type=int,
        help="override the number of timing repetitions",
    )
    args = parser.parse_args(argv)
    config = ExperimentConfig.quick() if args.quick else ExperimentConfig()
    if args.timing_repeat is not None:
        config = ExperimentConfig(
            **{**asdict(config), "timing_repeat": args.timing_repeat}
        )
    summary = run_experiment(args.output, config)
    print(json.dumps(summary, indent=2, sort_keys=True), flush=True)
    return 0 if summary["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
