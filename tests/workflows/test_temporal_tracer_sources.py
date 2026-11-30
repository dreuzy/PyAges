# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Focused temporal contracts for shared tracer-source resolution."""

from __future__ import annotations

from unittest.mock import Mock

import pandas as pd

from pyages.concentrations import Concentrations
from pyages.config.models import (
    TemporalCalibrationCfg,
    TemporalConfig,
)
from pyages.workflows.runtime.calibration import CalibrationRunResults
from pyages.workflows.temporal import calibration as temporal_calibration
from pyages.workflows.temporal import context as temporal_context


def test_temporal_config_resolves_relative_tracer_root(tmp_path) -> None:
    tracer_root = tmp_path / "tracers"
    tracer_root.mkdir()
    config = TemporalConfig.model_validate(
        {
            "schema_version": 3,
            "workflow": {"kind": "temporal", "mode": "span"},
            "data": {"file": "observations.tsv"},
            "lpm": {"models": ["exp"]},
            "tracers": {"data_directory": "tracers"},
        },
        context={"root_dir": tmp_path},
    )

    assert config.tracers.data_directory == tracer_root


def test_temporal_error_resolution_receives_explicit_tracer_root(
    tmp_path, monkeypatch
) -> None:
    dataset = tmp_path / "observations.tsv"
    pd.DataFrame(
        {
            "element": ["study_tracer"],
            "concentration": [1.0],
            "error": [0.1],
            "unit": ["pptv"],
            "date": [2010.0],
        }
    ).to_csv(dataset, sep="\t", index=False)
    tracer_root = tmp_path / "tracers"
    resolved = Mock()
    monkeypatch.setattr(temporal_context, "resolve_observation_errors", resolved)

    observations = temporal_context._load_concentrations(
        dataset,
        error_rel=None,
        tracer_data_directory=tracer_root,
    )

    resolved.assert_called_once_with(
        observations,
        tracer_data_directory=tracer_root,
        missing_error_relative_fraction=0.01,
    )


def test_temporal_calibration_propagates_tracer_root(tmp_path, monkeypatch) -> None:
    run_methods = Mock(return_value=CalibrationRunResults(()))
    monkeypatch.setattr(
        temporal_calibration,
        "run_calibration_methods",
        run_methods,
    )
    tracer_root = tmp_path / "tracers"
    observations = Concentrations.from_dataframe(
        pd.DataFrame(
            {
                "element": ["study_tracer"],
                "concentration": [1.0],
                "error": [0.1],
                "unit": ["pptv"],
                "date": [2010.0],
            }
        )
    )

    temporal_calibration.run_model_calibration(
        observations=observations,
        lpm_type="exp",
        output_directory=tmp_path / "results",
        lpm_directory=None,
        tracer_data_directory=tracer_root,
        calibration_cfg=TemporalCalibrationCfg(),
    )

    request = run_methods.call_args.args[0]
    assert request.target.tracer_data_directory == tracer_root
