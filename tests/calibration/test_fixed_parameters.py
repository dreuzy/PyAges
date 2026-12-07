# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""End-to-end contracts for calibration-time fixed LPM parameters."""

from __future__ import annotations

from pathlib import Path

import pytest

from pyages.calibration.inversion import invert_lpm
from pyages.calibration.methods.mh import MetropolisHastings
from pyages.calibration.methods.mh.config import MHConfig
from pyages.calibration.methods.simplex import SIMPLEX, Simplex
from pyages.calibration.problem import CalibrationProblem
from pyages.config.models import (
    MetropolisHastingsCfg,
    MHProposalTuningCfg,
    SingleDateCalibrationCfg,
)
from pyages.convolution import ConvolutionTracers
from pyages.lpm import build_lpm
from pyages.workflows.runtime.mh import run_mh_calibration
from pyages.workflows.single_date.config import load_config

ROOT = Path(__file__).resolve().parents[2]


def _prepared_shifted_problem(
    tmp_path: Path,
    *,
    fixed_shift: float = 7.0,
) -> CalibrationProblem:
    truth = build_lpm("exp_shifted")
    truth.set_param_from_array([20.0, fixed_shift])
    tracers = ConvolutionTracers(names=["cfc11"], date=2010.0)
    observations = tracers.convolve(truth, return_type="concentrations")
    observations.set_relative_errors(0.05)
    return CalibrationProblem(
        observations,
        "exp_shifted",
        fixed_parameters={"shift": fixed_shift},
        explore_objective=False,
        explore_reachable=False,
    ).prepare()


def test_configuration_accepts_finite_named_fixed_parameters() -> None:
    config = SingleDateCalibrationCfg(fixed_parameters={"shift": 7})

    assert config.fixed_parameters == {"shift": 7.0}

    with pytest.raises(ValueError, match="numeric, not boolean"):
        SingleDateCalibrationCfg(fixed_parameters={"shift": True})
    with pytest.raises(ValueError, match="non-empty strings"):
        SingleDateCalibrationCfg(fixed_parameters={"": 7.0})
    with pytest.raises(ValueError):
        SingleDateCalibrationCfg(fixed_parameters={"shift": float("inf")})


def test_repository_example_is_valid_and_fits_only_mu() -> None:
    config_path = (
        ROOT / "examples" / "natural" / "ploemeur" / "exemple_ploemeur_fixed_shift.yaml"
    )

    config = load_config(config_path.parent, config_path)

    assert config.run.deterministic_inversion is True
    assert config.run.metropolis_hastings is False
    assert config.run.simplex is False
    assert config.calibration.fixed_parameters == {"shift": 10.0}
    assert (config.data.data_dir / config.data.name).is_file()


def test_lpm_exposes_only_free_coordinates_without_losing_fixed_state() -> None:
    model = build_lpm("exp_shifted")

    model.configure_fixed_parameters({"shift": 7.0})

    assert model.get_param_names() == ["mu"]
    assert model.get_parameters_to_array() == [10.0]
    assert model.get_calibration_ranges() == {"mu": (0.1, 70.0)}
    assert model.configured_parameter_steps() == {"mu": 1.5}
    assert set(model.configured_parameter_priors()) == {"mu"}
    assert model.calibration_fixed_parameters() == {"shift": 7.0}
    assert model.p == {"mu": 10.0, "shift": 7.0}

    model.set_param_from_array([25.0])

    assert model.p == {"mu": 25.0, "shift": 7.0}
    assert model.param_within_calibration_range_array([25.0])


@pytest.mark.parametrize(
    ("fixed", "message"),
    [
        ({"unknown": 1.0}, "Unknown fixed parameters"),
        ({"shift": 100.0}, "outside the calibration ranges"),
        ({"mu": 10.0, "shift": 7.0}, "At least one LPM parameter"),
    ],
)
def test_lpm_rejects_invalid_fixed_parameter_plans(fixed, message) -> None:
    model = build_lpm("exp_shifted")

    with pytest.raises(ValueError, match=message):
        model.configure_fixed_parameters(fixed)


def test_problem_clones_and_signature_retain_the_fixed_plan(tmp_path: Path) -> None:
    problem = _prepared_shifted_problem(tmp_path)
    other = _prepared_shifted_problem(tmp_path, fixed_shift=8.0)
    clone = problem.clone_prepared()

    assert problem.lpm is not None
    assert clone.lpm is not None
    assert clone.lpm.calibration_fixed_parameters() == {"shift": 7.0}
    assert clone.lpm.p["shift"] == 7.0
    assert clone.target_signature() == problem.target_signature()
    assert other.target_signature() != problem.target_signature()


def test_all_calibration_engines_use_only_the_free_parameter(tmp_path: Path) -> None:
    problem = _prepared_shifted_problem(tmp_path)

    inversion = invert_lpm(problem, optimizer="nelder-mead")
    simplex = Simplex(SIMPLEX)
    simplex_samples = simplex.run(problem.clone_prepared())
    mh = MetropolisHastings(
        MHConfig(
            nsteps=30,
            burn_in=0.1,
            thinning=2,
            prior_option=True,
            seed=42,
        )
    )
    mh_samples = mh.run(problem.clone_prepared())

    assert set(inversion.parameters) == {"mu"}
    assert dict(inversion.fixed_parameters) == {"shift": 7.0}
    assert inversion.to_dict()["fixed_parameters"] == {"shift": 7.0}
    assert simplex_samples.get_param_names() == ["mu"]
    assert "shift" not in simplex_samples.frame
    assert simplex_samples.lpm_template.p["shift"] == 7.0
    assert simplex.configuration_metadata()["fixed_parameter_shift"] == 7.0
    assert mh_samples.get_param_names() == ["mu"]
    assert "shift" not in mh_samples.frame
    assert mh_samples.lpm_template.p["shift"] == 7.0
    assert mh.configuration_metadata()["fixed_parameter_shift"] == 7.0


def test_managed_mh_pilot_persists_fixed_parameter_provenance(
    tmp_path: Path,
) -> None:
    problem = _prepared_shifted_problem(tmp_path)
    output = tmp_path / "mh"
    config = MetropolisHastingsCfg(
        nsteps=30,
        burn_in=0.1,
        thinning=2,
        prior_option=True,
        proposal_tuning=MHProposalTuningCfg(enabled=True, nsteps=20, burn_in=0.2),
    )

    samples = run_mh_calibration(
        config,
        output,
        lambda _directory: problem.clone_prepared(),
    )

    assert samples.get_param_names() == ["mu"]
    covariance_header = (
        (output / "proposal_covariance.tsv").read_text(encoding="utf-8").splitlines()[0]
    )
    assert covariance_header.split("\t") == ["parameter", "mu"]
    parameters = (output / "parameters_calibration.txt").read_text(encoding="utf-8")
    assert "fixed_parameter_shift\t7.0" in parameters
    assert "prior_distribution_shift" not in parameters
