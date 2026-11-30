# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Scientific definitions shared by the two non-Ploemeur article campaigns."""

from __future__ import annotations

from pathlib import Path

from pyages.calibration.methods.mh import MetropolisHastings, MHConfig
from pyages.calibration.problem import CalibrationProblem
from pyages.config.paths import DIRECTORY_LPM_DATA
from pyages.config.runtime import DisplayOptions
from pyages.lpm import build_lpm

TABLE3_DATE = 2010.0
TABLE3_TRACERS = ("cfc11", "cfc12", "cfc113", "sf6")


def build_table3_model(name: str, parameters: dict[str, float]):
    """Build one LPM with the article's versioned parameter definitions."""

    model = build_lpm(name, directory_lpm=str(DIRECTORY_LPM_DATA))
    model.p.update(parameters)
    return model


def run_table3_chain(
    observations,
    output: Path,
    *,
    seed: int,
    steps: int,
    thinning: int,
):
    """Run the componentwise Table 3 calibration protocol."""

    display = DisplayOptions()
    display.text = False
    display.figure = False
    display.figure_save = False
    display.figure_close = True
    display.directory = output
    problem = CalibrationProblem(
        observations,
        "exp_shifted",
        display_options=display,
        sample_count=10_000,
        explore_objective=False,
        explore_reachable=False,
    ).prepare()
    sampler = MetropolisHastings(
        config=MHConfig(
            nsteps=steps,
            thinning=thinning,
            prior_option=False,
            likelihood=True,
            record_trajectory=False,
            display_traj=False,
            display_text=False,
            seed=seed,
            initial_params={"mu": 10.0, "shift": 10.0},
            componentwise_source="model",
        )
    )
    return sampler, sampler.run(problem)


__all__ = [
    "TABLE3_DATE",
    "TABLE3_TRACERS",
    "build_table3_model",
    "run_table3_chain",
]
