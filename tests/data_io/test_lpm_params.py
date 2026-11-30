# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Tests for LPM params.yaml loader."""

from __future__ import annotations

import os
from pathlib import Path

import pytest
import yaml

from pyages.data_io import lpm_params


def _models() -> list[str]:
    return sorted(d.name for d in _data_dir().iterdir() if d.is_dir())


def _data_dir() -> Path:
    return Path(__file__).resolve().parents[2] / "data_core" / "data_lpm"


@pytest.mark.parametrize("model_name", _models())
def test_load_parameter_document_smoke(model_name):
    params = lpm_params.load_parameter_document(model_name, _data_dir())
    assert params["model"] == model_name


@pytest.mark.parametrize("model_name", _models())
def test_calibration_ranges_init_steps_priors(model_name):
    schema = lpm_params.load_parameter_schema(model_name, _data_dir())
    calibration_ranges = schema.calibration_ranges
    domains = schema.domains
    init = schema.initial_values
    steps = lpm_params.get_steps(schema)
    priors = lpm_params.get_priors(schema)

    assert calibration_ranges
    assert domains
    assert init
    assert steps
    assert priors


def _write_params(path: Path, *, initial: float = 10.0) -> None:
    model_dir = path / "custom"
    model_dir.mkdir(exist_ok=True)
    (model_dir / "params.yaml").write_text(
        f"""model: custom
parameters:
  - name: mu
    calibration_range: [0.1, 100.0]
    init: {initial}
    step: 1.0
    prior:
      type: uniform
      min: 0.1
      max: 100.0
""",
        encoding="utf-8",
    )


def test_load_parameter_schema_is_typed_and_immutable(tmp_path) -> None:
    _write_params(tmp_path)

    schema = lpm_params.load_parameter_schema("custom", tmp_path)

    assert schema.model == "custom"
    assert schema.version == 1
    assert schema.names == ("mu",)
    assert schema.parameters[0].calibration_range == (0.1, 100.0)
    assert schema.parameters[0].init == 10.0
    assert schema.parameters[0].unit is None
    returned_ranges = schema.calibration_ranges
    returned_ranges["mu"] = (1.0, 2.0)
    assert schema.calibration_ranges["mu"] == (0.1, 100.0)
    with pytest.raises(TypeError):
        schema.parameters[0].prior["type"] = "normal"


def test_removed_schema_accessor_aliases_are_absent(tmp_path) -> None:
    _write_params(tmp_path)
    schema = lpm_params.load_parameter_schema("custom", tmp_path)

    assert schema.calibration_ranges["mu"] == (0.1, 100.0)
    assert schema.domains["mu"].minimum == 0.1
    assert schema.initial_values["mu"] == 10.0
    for name in ("get_calibration_ranges", "get_domains", "get_init"):
        assert name not in lpm_params.__all__
        assert not hasattr(lpm_params, name)


def test_explicit_domain_is_distinct_from_the_calibration_range() -> None:
    schema = lpm_params.parse_parameter_schema(
        {
            "model": "custom",
            "parameters": [
                {
                    "name": "mu",
                    "domain": {
                        "min": 0.0,
                        "min_inclusive": False,
                        "max": None,
                    },
                    "calibration_range": [0.1, 100.0],
                    "init": 10.0,
                }
            ],
        }
    )

    parameter = schema.parameters[0]
    assert parameter.domain.minimum == 0.0
    assert not parameter.domain.minimum_inclusive
    assert parameter.domain.maximum is None
    assert parameter.calibration_range == (0.1, 100.0)


def test_declared_unit_is_validated_and_retained() -> None:
    schema = lpm_params.parse_parameter_schema(
        {
            "model": "custom",
            "parameters": [
                {
                    "name": "mu",
                    "unit": "year",
                    "calibration_range": [0.1, 100.0],
                    "init": 10.0,
                }
            ],
        }
    )

    assert schema.parameters[0].unit == "year"


@pytest.mark.parametrize("unit", [None, "", "   ", 1, True])
def test_declared_unit_must_be_a_nonempty_string(unit) -> None:
    with pytest.raises(lpm_params.LPMParamsError, match="unit.*non-empty string"):
        lpm_params.parse_parameter_schema(
            {
                "model": "custom",
                "parameters": [
                    {
                        "name": "mu",
                        "unit": unit,
                        "calibration_range": [0.1, 100.0],
                        "init": 10.0,
                    }
                ],
            }
        )


def test_declared_unit_rejects_surrounding_whitespace() -> None:
    with pytest.raises(lpm_params.LPMParamsError, match="leading or trailing"):
        lpm_params.parse_parameter_schema(
            {
                "model": "custom",
                "parameters": [
                    {
                        "name": "mu",
                        "unit": " year ",
                        "calibration_range": [0.1, 100.0],
                        "init": 10.0,
                    }
                ],
            }
        )


@pytest.mark.parametrize(
    ("parameter_unit", "prior_unit", "message"),
    [
        ("year", "day", "must match the parameter unit"),
        (None, "year", "requires a parameter unit"),
        ("year", " year ", "leading or trailing"),
        ("year", True, "non-empty string"),
    ],
)
def test_prior_unit_must_be_valid_and_match_parameter_unit(
    parameter_unit, prior_unit, message
) -> None:
    parameter = {
        "name": "mu",
        "calibration_range": [0.1, 100.0],
        "init": 10.0,
        "prior": {
            "type": "uniform",
            "min": 0.1,
            "max": 100.0,
            "unit": prior_unit,
        },
    }
    if parameter_unit is not None:
        parameter["unit"] = parameter_unit

    with pytest.raises(lpm_params.LPMParamsError, match=message):
        lpm_params.parse_parameter_schema(
            {"model": "custom", "parameters": [parameter]}
        )


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("calibration_range", [True, 2.0]),
        ("init", True),
        ("step", True),
    ],
)
def test_numeric_parameter_fields_reject_booleans(field, value) -> None:
    parameter = {
        "name": "mu",
        "calibration_range": [1.0, 2.0],
        "init": 1.5,
        "step": 0.1,
    }
    parameter[field] = value

    with pytest.raises(lpm_params.LPMParamsError):
        lpm_params.parse_parameter_schema(
            {"model": "custom", "parameters": [parameter]}
        )


def test_domain_rejects_unknown_fields_instead_of_weakening_limits() -> None:
    with pytest.raises(lpm_params.LPMParamsError, match="unsupported fields.*minimum"):
        lpm_params.parse_parameter_schema(
            {
                "model": "custom",
                "parameters": [
                    {
                        "name": "mu",
                        "domain": {"minimum": 0.0},
                        "calibration_range": [-1.0, 1.0],
                        "init": 0.0,
                    }
                ],
            }
        )


@pytest.mark.parametrize("with_calibration_range", [False, True])
def test_bounds_vocabulary_is_rejected_unambiguously(
    with_calibration_range: bool,
) -> None:
    parameter = {"name": "mu", "bounds": [0.1, 100.0], "init": 10.0}
    if with_calibration_range:
        parameter["calibration_range"] = [0.1, 100.0]

    with pytest.raises(
        lpm_params.LPMParamsError,
        match="unsupported 'bounds'; define 'calibration_range' instead",
    ):
        lpm_params.parse_parameter_schema(
            {
                "model": "custom",
                "parameters": [parameter],
            }
        )


def test_calibration_range_must_be_inside_the_formula_domain() -> None:
    with pytest.raises(lpm_params.LPMParamsError, match="mathematical domain"):
        lpm_params.parse_parameter_schema(
            {
                "model": "custom",
                "parameters": [
                    {
                        "name": "mu",
                        "domain": {
                            "min": 0.0,
                            "min_inclusive": False,
                            "max": None,
                        },
                        "calibration_range": [0.0, 100.0],
                        "init": 10.0,
                    }
                ],
            }
        )


def test_load_parameter_document_returns_a_defensive_copy(tmp_path) -> None:
    _write_params(tmp_path)

    first = lpm_params.load_parameter_document("custom", tmp_path)
    first["parameters"][0]["init"] = 99.0

    second = lpm_params.load_parameter_document("custom", tmp_path)
    assert second["parameters"][0]["init"] == 10.0


def test_parameter_snapshot_keeps_named_views_of_one_file_revision(tmp_path) -> None:
    _write_params(tmp_path)

    snapshot = lpm_params.load_parameter_snapshot("custom", tmp_path)
    document = snapshot.document_copy()
    document["parameters"][0]["init"] = 99.0

    assert snapshot.schema.parameters[0].init == 10.0
    assert snapshot.document_copy()["parameters"][0]["init"] == 10.0
    assert len(snapshot.parameters_sha256) == 64


def test_cache_invalidates_when_parameter_file_changes(tmp_path) -> None:
    _write_params(tmp_path, initial=10.0)
    assert (
        lpm_params.load_parameter_schema("custom", tmp_path).parameters[0].init == 10.0
    )

    _write_params(tmp_path, initial=25.25)

    assert (
        lpm_params.load_parameter_schema("custom", tmp_path).parameters[0].init == 25.25
    )


def test_cache_uses_content_when_size_and_timestamp_are_unchanged(tmp_path) -> None:
    _write_params(tmp_path, initial=10.0)
    path = tmp_path / "custom" / "params.yaml"
    assert (
        lpm_params.load_parameter_schema("custom", tmp_path).parameters[0].init == 10.0
    )
    original_stat = path.stat()

    _write_params(tmp_path, initial=20.0)
    assert path.stat().st_size == original_stat.st_size
    os.utime(path, ns=(original_stat.st_atime_ns, original_stat.st_mtime_ns))

    assert (
        lpm_params.load_parameter_schema("custom", tmp_path).parameters[0].init == 20.0
    )


def test_resolved_paths_share_one_cached_parse(tmp_path, monkeypatch) -> None:
    _write_params(tmp_path)
    lpm_params.clear_params_cache()
    calls = 0
    real_safe_load = yaml.safe_load

    def counted_safe_load(stream):
        nonlocal calls
        calls += 1
        return real_safe_load(stream)

    monkeypatch.setattr(lpm_params.yaml, "safe_load", counted_safe_load)
    lpm_params.load_parameter_document("custom", tmp_path.resolve())
    monkeypatch.chdir(tmp_path.parent)
    lpm_params.load_parameter_schema("custom", Path(tmp_path.name))

    assert calls == 1


def test_parameter_loading_api_exposes_documents_schemas_and_snapshots(
    tmp_path,
) -> None:
    _write_params(tmp_path)
    assert "load_parameter_document" in lpm_params.__all__
    assert "load_parameter_schema" in lpm_params.__all__
    assert "load_parameter_snapshot" in lpm_params.__all__
    assert "load_params" not in lpm_params.__all__
    assert not hasattr(lpm_params, "load_params")


@pytest.mark.parametrize(
    ("field", "value", "message"),
    [
        ("step", 0.0, "strictly positive"),
        ("prior", "uniform", "must be a mapping"),
    ],
)
def test_shared_schema_rejects_invalid_optional_metadata(field, value, message) -> None:
    params = {
        "model": "custom",
        "parameters": [
            {
                "name": "mu",
                "calibration_range": [0.1, 100.0],
                "init": 10.0,
                field: value,
            }
        ],
    }

    with pytest.raises(lpm_params.LPMParamsError, match=message):
        lpm_params.parse_parameter_schema(params)


@pytest.mark.parametrize(
    ("prior", "message"),
    [
        ({"min": 0.0, "max": 1.0}, "must define a type"),
        (
            {"type": "gaussian", "mean": 0.0, "std": 1.0},
            "unsupported prior type",
        ),
        ({"type": "lognormal", "args": [0.0, 1.0]}, "unsupported prior type"),
        ({"type": "uniform", "min": 0.0}, "requires 'min' and 'max'"),
        (
            {"type": "uniform", "min": 1.0, "max": 1.0},
            "minimum must be lower than maximum",
        ),
        (
            {"type": "normal", "mean": 0.0},
            "requires 'mean' and 'std'",
        ),
        (
            {"type": "normal", "mean": 0.0, "std": 0.0},
            "strictly positive",
        ),
    ],
)
def test_schema_rejects_invalid_parametric_priors(prior, message) -> None:
    params = {
        "model": "custom",
        "parameters": [
            {
                "name": "mu",
                "calibration_range": [0.0, 1.0],
                "init": 0.5,
                "prior": prior,
            }
        ],
    }

    with pytest.raises(lpm_params.LPMParamsError, match=message):
        lpm_params.parse_parameter_schema(params)


def test_schema_accepts_normal_prior() -> None:
    params = {
        "model": "custom",
        "version": 1,
        "parameters": [
            {
                "name": "mu",
                "calibration_range": [0.0, 10.0],
                "init": 1.0,
                "prior": {"type": "normal", "mean": 2.0, "std": 0.5},
            }
        ],
    }

    schema = lpm_params.parse_parameter_schema(params)
    assert lpm_params.get_priors(schema)["mu"] == {
        "type": "normal",
        "mean": 2.0,
        "std": 0.5,
    }


@pytest.mark.parametrize("version", [0, 2, "1", True])
def test_schema_rejects_unsupported_versions(version) -> None:
    params = {
        "model": "custom",
        "version": version,
        "parameters": [{"name": "mu", "calibration_range": [0.0, 1.0], "init": 0.5}],
    }

    with pytest.raises(lpm_params.LPMParamsError, match="expected 1"):
        lpm_params.parse_parameter_schema(params)
