# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Contract tests for the shifted-exponential discretization benchmark."""

from __future__ import annotations

import hashlib
import json
from dataclasses import replace

import numpy as np
import pytest

from pyages.convolution import Convolution
from pyages.lpm import build_lpm
from pyages.tracer import build_tracer
from scripts.qualification import (
    benchmark_shifted_exponential_discretization as benchmark,
)
from scripts.qualification.benchmark_shifted_exponential_discretization import (
    EXPECTED_ARTIFACT_PATHS,
    ExperimentConfig,
    _prepared_simpson_exponential_sweep,
    adaptive_expectation,
    composite_simpson_sweep,
    run_affine_case,
    run_experiment,
    tracer_response_curve,
    write_manifest,
)
from scripts.qualification.independent_shifted_exponential_grid import (
    analytical_reference as independent_analytical_reference,
)
from scripts.qualification.independent_shifted_exponential_grid import (
    cdf_partial_moment_batch as independent_cdf_partial_moment_batch,
)


def test_regular_simpson_exposes_grid_phase_aliasing_on_affine_response() -> None:
    shifts = np.array([20.0, 20.01])
    ages = np.linspace(0.0, 100.0, 201)
    response = 2.0 + 0.01 * ages

    values = composite_simpson_sweep(
        ages,
        response,
        shifts,
        scale=0.1,
    )

    assert values[0] > 7.0
    assert values[1] < 0.2
    assert abs(values[1] - values[0]) > 7.0


def test_independent_equation_level_reference_remains_exact() -> None:
    shifts = np.array([2.15, 20.17, 59.85])
    scales = np.array([0.08, 0.35, 8.0])

    reference = independent_analytical_reference(shifts, scales)
    evaluated = independent_cdf_partial_moment_batch(shifts, scales)

    np.testing.assert_allclose(evaluated, reference, rtol=2.0e-15, atol=2.0e-15)


def test_prepared_simpson_suffix_sweep_matches_direct_prepared_rule() -> None:
    ages = np.linspace(0.0, 70.0, 1001)
    response = 5.0 + np.sin(ages / 8.0)
    shifts = np.array([20.013, 20.127, 20.499, 21.003])
    spacing = ages[1] - ages[0]
    weights = np.ones(ages.size)
    weights[1:-1:2] = 4.0
    weights[2:-1:2] = 2.0
    weights *= spacing / 3.0

    direct = composite_simpson_sweep(
        ages,
        response,
        shifts,
        scale=0.1,
    )
    prepared = _prepared_simpson_exponential_sweep(
        ages,
        weights * response,
        shifts,
        scale=0.1,
        shift_origin=20.0,
    )

    np.testing.assert_allclose(prepared, direct, rtol=2.0e-14, atol=1.0e-14)


def test_affine_pyages_path_matches_closed_form_while_regular_grid_does_not() -> None:
    frame = run_affine_case(ExperimentConfig.quick())
    pyages = frame.loc[frame["method"] == "pyages_cdf_pfm"]
    regular = frame.loc[frame["method"].str.startswith("simpson_")]

    assert pyages["relative_error"].abs().max() < 2.0e-13
    assert regular["relative_error"].abs().max() > 0.1


def test_adaptive_reference_matches_cfc11_pyages_at_narrow_scale() -> None:
    config = ExperimentConfig.quick()
    tracer = build_tracer("cfc11")
    response = tracer_response_curve(tracer, config.observation_date)
    upper_age = config.observation_date - tracer.datemin
    model = build_lpm("exp_shifted")
    model.set_param_from_array([0.1, 20.17])
    convolution = Convolution(tracer, config.observation_date)
    convolution.prepare(model)

    adaptive, _, tail_bound = adaptive_expectation(
        response,
        upper_age=upper_age,
        scale=0.1,
        shift=20.17,
        relative_tolerance=config.adaptive_relative_tolerance,
        absolute_tolerance=config.adaptive_absolute_tolerance,
        tail_probability=config.adaptive_tail_probability,
    )

    np.testing.assert_allclose(
        convolution.convolve(model),
        adaptive,
        rtol=2.0e-12,
        atol=1.0e-10,
    )
    assert tail_bound < 1.0e-9


def test_experiment_refuses_to_mix_results_in_nonempty_output(tmp_path) -> None:
    sentinel = tmp_path / "existing.txt"
    sentinel.write_text("keep\n", encoding="utf-8")

    with pytest.raises(FileExistsError, match="output directory is not empty"):
        run_experiment(tmp_path, ExperimentConfig.quick())

    assert sentinel.read_text(encoding="utf-8") == "keep\n"


def test_failed_experiment_does_not_publish_partial_output(
    monkeypatch, tmp_path
) -> None:
    output = tmp_path / "evidence"

    def fail_after_first_artifact(*unused_args, **unused_kwargs):
        raise RuntimeError("injected failure")

    monkeypatch.setattr(benchmark, "run_cfc11_case", fail_after_first_artifact)

    with pytest.raises(RuntimeError, match="injected failure"):
        run_experiment(output, ExperimentConfig.quick())

    assert not output.exists()
    assert not tuple(tmp_path.glob(".evidence.staging-*"))


def test_successful_experiment_atomically_publishes_staging_directory(
    monkeypatch, tmp_path
) -> None:
    output = tmp_path / "evidence"

    def write_minimal_evidence(staging, unused_config):
        (staging / "complete.txt").write_text("complete\n", encoding="utf-8")
        return {"status": "PASS"}

    monkeypatch.setattr(
        benchmark, "_run_experiment_in_directory", write_minimal_evidence
    )

    result = run_experiment(output, ExperimentConfig.quick())

    assert result == {"status": "PASS"}
    assert (output / "complete.txt").read_text(encoding="utf-8") == "complete\n"
    assert not tuple(tmp_path.glob(".evidence.staging-*"))


def test_manifest_hashes_every_declared_artifact(tmp_path) -> None:
    for index, relative in enumerate(EXPECTED_ARTIFACT_PATHS):
        artifact = tmp_path / relative
        artifact.parent.mkdir(parents=True, exist_ok=True)
        artifact.write_text(f"artifact {index}\n", encoding="utf-8")

    write_manifest(tmp_path, ExperimentConfig.quick())

    manifest = json.loads((tmp_path / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["schema_version"] == 2
    assert set(manifest["artifacts"]) == set(manifest["artifacts_sha256"])
    assert set(manifest["artifacts"]) == set(manifest["artifact_bytes"])
    assert {
        "scripts/qualification/benchmark_shifted_exponential_discretization.py",
        "scripts/qualification/shifted_discretization/config.py",
        "scripts/qualification/shifted_discretization/numerics.py",
        "scripts/qualification/shifted_discretization/cases.py",
        "scripts/qualification/shifted_discretization/timing.py",
        "scripts/qualification/shifted_discretization/plotting.py",
        "scripts/qualification/shifted_discretization/reporting.py",
        "scripts/qualification/shifted_discretization/evidence.py",
    }.issubset(manifest["code"])
    for relative, expected_hash in manifest["artifacts_sha256"].items():
        artifact = tmp_path / relative
        assert hashlib.sha256(artifact.read_bytes()).hexdigest() == expected_hash
        assert artifact.stat().st_size == manifest["artifact_bytes"][relative]


@pytest.mark.extensive
def test_minimal_experiment_writes_report_tables_and_figures(tmp_path) -> None:
    config = replace(
        ExperimentConfig.quick(),
        shift_count=9,
        scales=(0.1,),
        regular_intervals=(10, 20),
        timing_shift_count=2,
        figure_dpi=72,
    )

    result = run_experiment(tmp_path, config)

    assert result["status"] == "PASS"
    expected = {
        "REPORT.md",
        "analytical_sweep.csv",
        "cfc11_sweep.csv",
        "cfc11_time_curve.csv",
        "cfc11_time_curve_summary.csv",
        "regularity_summary.csv",
        "timing_summary.csv",
        "adaptive_tolerance_timings.csv",
        "pyages_hot_path_audit.csv",
        "simpson_convergence.csv",
        "simpson_requirements.csv",
        "simpson_cost_probe.csv",
        "same_tolerance_costs.csv",
        "summary.json",
        "manifest.json",
        "figures/figure1_affine_regular_grid_aliasing.pdf",
        "figures/figure1_affine_regular_grid_aliasing.png",
        "figures/figure1a_affine_concentration_aliasing.pdf",
        "figures/figure1a_affine_concentration_aliasing.png",
        "figures/figure1b_affine_grid_phase.pdf",
        "figures/figure1b_affine_grid_phase.png",
        "figures/figure1c_affine_width_sensitivity.pdf",
        "figures/figure1c_affine_width_sensitivity.png",
        "figures/figure2_cfc11_prediction_regularity.pdf",
        "figures/figure2_cfc11_prediction_regularity.png",
        "figures/figure2a_cfc11_concentration_aliasing.pdf",
        "figures/figure2a_cfc11_concentration_aliasing.png",
        "figures/figure2b_cfc11_residual_regularity.pdf",
        "figures/figure2b_cfc11_residual_regularity.png",
        "figures/figure2c_cfc11_accuracy_envelope.pdf",
        "figures/figure2c_cfc11_accuracy_envelope.png",
        "figures/figure3_repeated_evaluation_cost.pdf",
        "figures/figure3_repeated_evaluation_cost.png",
        "figures/figure3a_repeated_evaluation_cost.pdf",
        "figures/figure3a_repeated_evaluation_cost.png",
        "figures/figure3b_relative_evaluation_cost.pdf",
        "figures/figure3b_relative_evaluation_cost.png",
        "figures/figure4_simpson_resolution_requirement.pdf",
        "figures/figure4_simpson_resolution_requirement.png",
        "figures/figure5_cfc11_time_curve_aliasing.pdf",
        "figures/figure5_cfc11_time_curve_aliasing.png",
        "figures/figure6_same_tolerance_speed_ratio.pdf",
        "figures/figure6_same_tolerance_speed_ratio.png",
    }
    assert expected.issubset(
        {
            str(path.relative_to(tmp_path)).replace("\\", "/")
            for path in tmp_path.rglob("*")
            if path.is_file()
        }
    )
    summary = json.loads((tmp_path / "summary.json").read_text(encoding="utf-8"))
    assert summary["status"] == "PASS"
    manifest = json.loads((tmp_path / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["schema_version"] == 2
    assert set(manifest["artifacts"]) == set(manifest["artifacts_sha256"])
    assert set(manifest["artifacts"]) == set(manifest["artifact_bytes"])
    for relative, expected_hash in manifest["artifacts_sha256"].items():
        artifact = tmp_path / relative
        assert hashlib.sha256(artifact.read_bytes()).hexdigest() == expected_hash
        assert artifact.stat().st_size == manifest["artifact_bytes"][relative]
    report = (tmp_path / "REPORT.md").read_text(encoding="utf-8")
    assert "aliasing de la grille régulière" in report
    timing = np.genfromtxt(
        tmp_path / "timing_summary.csv", delimiter=",", names=True, dtype=None
    )
    assert len(timing) == 4
