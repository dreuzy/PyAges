# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Cross-component contracts for one construction-time LPM parameter snapshot."""

from __future__ import annotations

import json
import shutil

import yaml

from pyages.calibration.methods.mh.prior import Prior
from pyages.calibration.methods.mh.proposals import ComponentwiseRandomWalk
from pyages.calibration.target_signature import build_calibration_target_signature
from pyages.config.paths import DIRECTORY_LPM_DATA
from pyages.convolution import ConvolutionTracers
from pyages.lpm import build_lpm


def test_parameter_consumers_share_the_construction_snapshot(tmp_path) -> None:
    parameter_root = tmp_path / "parameters"
    shutil.copytree(DIRECTORY_LPM_DATA / "exp", parameter_root / "exp")
    parameter_file = parameter_root / "exp" / "params.yaml"
    model = build_lpm("exp", directory_lpm=parameter_root)
    assert model.provenance is not None
    original_digest = model.provenance.parameters_sha256
    detached_document = model.parameter_document()
    detached_document["parameters"][0]["init"] = 99.0
    assert model.parameter_document()["parameters"][0]["init"] == 10.0
    detached_steps = model.configured_parameter_steps()
    detached_steps["mu"] = 99.0
    assert model.configured_parameter_steps() == {"mu": 0.2}
    detached_priors = model.configured_parameter_priors()
    detached_priors["mu"]["min"] = 99.0
    assert model.configured_parameter_priors()["mu"]["min"] == 0.1

    tracers = ConvolutionTracers(names=["cfc11"], date=2010.0)
    observations = tracers.convolve(model, return_type="concentrations")
    observations.set_relative_errors(0.05)
    original_signature = build_calibration_target_signature(
        model,
        observations,
        tracers,
    )

    revised_document = yaml.safe_load(parameter_file.read_text(encoding="utf-8"))
    parameter = revised_document["parameters"][0]
    parameter["init"] = 45.0
    parameter["step"] = 9.0
    parameter["prior"]["min"] = 40.0
    parameter["prior"]["max"] = 50.0
    parameter_file.write_text(
        yaml.safe_dump(revised_document, sort_keys=False),
        encoding="utf-8",
    )

    proposal = ComponentwiseRandomWalk("model", 0.1)
    proposal.prepare(model)
    assert proposal.steps is not None
    assert proposal.steps.tolist() == [0.2]

    prior = Prior(option=True, typ="parametric")
    prior.load(model)
    assert json.loads(prior.resolved_metadata(model)["prior_parameters_mu"]) == [
        0.1,
        100.0,
    ]
    assert model.param_init() == [10.0]
    assert model.provenance.parameters_sha256 == original_digest
    assert (
        build_calibration_target_signature(model, observations, tracers)
        == original_signature
    )

    revised_model = build_lpm("exp", directory_lpm=parameter_root)
    assert revised_model.provenance is not None
    assert revised_model.param_init() == [45.0]
    assert revised_model.provenance.parameters_sha256 != original_digest
    assert (
        build_calibration_target_signature(revised_model, observations, tracers)
        != original_signature
    )
