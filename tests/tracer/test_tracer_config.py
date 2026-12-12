# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Contracts for typed tracer configuration loading."""

from __future__ import annotations

import numpy as np
import pytest

import pyages.tracer.config as tracer_config
import pyages.tracer.tracer_from_data as tracer_from_data
from pyages.tracer.config import (
    TracerConfig,
    load_tracer_config,
    qualification_is_recommended,
)
from pyages.tracer.errors import TracerConfigError, TracerDataError


def test_error_types_are_exposed_only_by_the_canonical_module() -> None:
    for module in (tracer_config, tracer_from_data):
        assert not hasattr(module, "TracerConfigError")
        assert not hasattr(module, "TracerDataError")


def test_mapping_is_normalized_and_metadata_is_ignored() -> None:
    config = TracerConfig.from_mapping(
        "sample",
        {
            "unit": "TU",
            "recharge_constant": "2.5",
            "production_rate": 0,
            "half_life": 10,
            "datemin": 1900,
            "datemax": 2100,
            "qualification": "idealized",
            "metadata": {"source": "test"},
        },
    )

    assert config.unit == "TU"
    assert config.recharge_constant == pytest.approx(2.5)
    assert config.production_rate == pytest.approx(0.0)
    assert config.decay_rate == pytest.approx(0.06931471805599453)
    assert config.datemin == pytest.approx(1900.0)
    assert config.datemax == pytest.approx(2100.0)
    assert config.qualification == "idealized"
    assert qualification_is_recommended(config.qualification)


def test_qualification_metadata_is_optional_with_compatible_defaults(tmp_path) -> None:
    path = tmp_path / "legacy.yaml"
    path.write_text("unit: TU\n", encoding="utf-8")

    config = load_tracer_config(path, "legacy")

    assert config.qualification is None
    assert not qualification_is_recommended(config.qualification)


@pytest.mark.parametrize(
    ("qualification", "recommended"),
    [
        ("qualified", True),
        ("idealized", True),
        ("site_specific", False),
        ("illustrative", False),
        ("incomplete", False),
        (None, False),
    ],
)
def test_catalogue_recommendation_is_derived_from_qualification(
    qualification, recommended
) -> None:
    assert qualification_is_recommended(qualification) is recommended


def test_numeric_fields_report_the_tracer_and_field() -> None:
    with pytest.raises(
        TracerConfigError,
        match="Tracer sample: recharge_constant must be numeric",
    ):
        TracerConfig.from_mapping(
            "sample",
            {"unit": "TU", "recharge_constant": "many"},
        )


@pytest.mark.parametrize(
    ("field", "value", "message"),
    [
        ("recharge_constant", True, "not boolean"),
        ("production_rate", np.nan, "must be finite"),
        ("datemin", np.inf, "must be finite"),
        ("half_life", False, "not boolean"),
    ],
)
def test_scientific_numbers_reject_booleans_and_nonfinite_values(
    field, value, message
) -> None:
    with pytest.raises(TracerConfigError, match=message):
        TracerConfig.from_mapping("sample", {"unit": "TU", field: value})


def test_recharge_switch_requires_a_real_boolean() -> None:
    with pytest.raises(TracerConfigError, match="recharge must be true or false"):
        TracerConfig.from_mapping("sample", {"unit": "TU", "recharge": "false"})


def test_qualification_metadata_uses_controlled_values() -> None:
    with pytest.raises(TracerConfigError, match="qualification"):
        TracerConfig.from_mapping(
            "sample",
            {"unit": "TU", "qualification": "experimental"},
        )


@pytest.mark.parametrize(
    "removed_field",
    [
        "implementation_status",
        "scientific_status",
        "recommended_for_age_inference",
    ],
)
def test_superseded_three_field_draft_is_not_part_of_the_schema(
    removed_field,
) -> None:
    with pytest.raises(TracerConfigError, match="Unknown parameter"):
        TracerConfig.from_mapping(
            "sample",
            {"unit": "TU", removed_field: "unused"},
        )


def test_recharge_chronicle_and_constant_are_mutually_exclusive() -> None:
    with pytest.raises(TracerConfigError, match="either recharge: true"):
        TracerConfig.from_mapping(
            "sample",
            {"unit": "TU", "recharge": True, "recharge_constant": 1.0},
        )


def test_scientific_scope_is_checked_and_defensively_copied() -> None:
    source = {"model": "ideal", "excluded": ["gas exchange"]}
    config = TracerConfig.from_mapping(
        "sample",
        {"unit": "TU", "scientific_scope": source},
    )

    source["model"] = "changed"
    assert config.scientific_scope == {
        "model": "ideal",
        "excluded": ["gas exchange"],
    }

    with pytest.raises(TracerConfigError, match="scientific_scope"):
        TracerConfig.from_mapping(
            "sample",
            {"unit": "TU", "scientific_scope": "not a dictionary"},
        )


@pytest.mark.parametrize("unit", [None, "unknown", "pCm%", "tu"])
def test_tracer_config_requires_a_canonical_explicit_unit(unit) -> None:
    with pytest.raises(TracerConfigError, match="unit"):
        TracerConfig.from_mapping("sample", {"unit": unit})


def test_loader_distinguishes_invalid_yaml_from_invalid_configuration(tmp_path) -> None:
    malformed = tmp_path / "malformed.yaml"
    malformed.write_text("unit: [", encoding="utf-8")
    with pytest.raises(TracerDataError, match="Error parsing YAML"):
        load_tracer_config(malformed, "malformed")

    scalar = tmp_path / "scalar.yaml"
    scalar.write_text("42\n", encoding="utf-8")
    with pytest.raises(TracerConfigError, match="must be a dictionary"):
        load_tracer_config(scalar, "scalar")


def test_loader_reports_a_missing_file(tmp_path) -> None:
    with pytest.raises(TracerDataError, match="YAML configuration file not found"):
        load_tracer_config(tmp_path / "missing.yaml", "missing")
