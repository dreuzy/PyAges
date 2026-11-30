# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Focused contracts for reporting concentration chronicles."""

from types import SimpleNamespace
from unittest.mock import Mock

import pandas as pd

from pyages.reporting import chronicles


def test_export_calibrated_results_uses_custom_tracer_directory(
    tmp_path, monkeypatch
) -> None:
    observations = SimpleNamespace(
        frame=pd.DataFrame({"date": [2010.0]}),
        unique_tracer_names=lambda: ["custom_tracer"],
    )
    lpm_results = Mock()
    lpm_results.select.return_value = ([object()], object(), object())
    tracers = Mock()
    tracer_factory = Mock(return_value=tracers)
    monkeypatch.setattr(chronicles, "ConvolutionTracers", tracer_factory)
    monkeypatch.setattr(
        chronicles,
        "evaluate_temporal_predictions",
        Mock(return_value=[object()]),
    )
    monkeypatch.setattr(chronicles, "normalize_series", Mock(return_value={}))
    monkeypatch.setattr(
        chronicles,
        "merge_model_into_table",
        Mock(return_value=pd.DataFrame({"date": [2010.0]})),
    )
    monkeypatch.setattr(chronicles, "save_concentrations_table", Mock())
    monkeypatch.setattr(chronicles, "save_distributions_tables", Mock())
    tracer_data_dir = tmp_path / "custom_tracers"

    chronicles.export_calibrated_results(
        observations,
        lpm_results,
        "Metropolis_Hastings",
        SimpleNamespace(directory=tmp_path, figure=False),
        posterior_draw_count=10,
        tracer_data_dir=tracer_data_dir,
    )

    tracer_factory.assert_called_once_with(
        names=["custom_tracer"],
        date=2010.0,
        tracer_data_dir=tracer_data_dir,
    )
    tracers.validate_observation_units.assert_called_once_with(observations)
