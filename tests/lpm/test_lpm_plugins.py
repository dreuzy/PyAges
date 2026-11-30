# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Contracts for unloaded entry-point discovery and external LPM construction."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pytest

import pyages.lpm as public_lpm
import pyages.lpm.core.registry as registry
from pyages.lpm import (
    ConvolutionStrategy,
    LpmBase,
    LpmDefinition,
    LpmScipy,
    build_lpm,
    list_available_lpms,
)


class ExternalTestLpm(LpmBase):
    """Small uniform distribution used only at the plugin boundary."""

    def __init__(self, scale=10.0, directory_lpm=None):
        super().__init__(
            "external_test",
            {"scale": scale},
            {"scale": "year"},
            directory_lpm,
        )

    def pdf(self, t):
        values = np.asarray(t, dtype=float)
        result = np.where(
            (values >= 0.0) & (values <= self.p["scale"]),
            1.0 / self.p["scale"],
            0.0,
        )
        return float(result) if values.ndim == 0 else result

    def cdf(self, t):
        values = np.asarray(t, dtype=float)
        result = np.clip(values / self.p["scale"], 0.0, 1.0)
        return float(result) if values.ndim == 0 else result

    def mean(self):
        return self.p["scale"] / 2.0

    def std(self):
        return self.p["scale"] / np.sqrt(12.0)

    def cdf_and_partial_first_moment(self, t):
        values = np.asarray(t, dtype=float)
        bounded = np.clip(values, 0.0, self.p["scale"])
        cdf = bounded / self.p["scale"]
        moment = bounded**2 / (2.0 * self.p["scale"])
        if values.ndim == 0:
            return float(cdf), float(moment)
        return cdf, moment


@dataclass
class FakeEntryPoint:
    """Minimal importlib entry-point double with observable lazy loading."""

    name: str
    value: str
    loaded: object
    load_count: int = 0
    dist: object | None = None
    load_error: Exception | None = None

    def load(self):
        self.load_count += 1
        if self.load_error is not None:
            raise self.load_error
        return self.loaded


@pytest.fixture(autouse=True)
def isolated_external_catalog(monkeypatch):
    registry.discover_lpms()
    registry._reset_registry_state_for_tests()
    monkeypatch.setattr(registry, "_installed_entry_points", lambda: ())
    yield
    registry._reset_registry_state_for_tests()


def _parameter_root(
    tmp_path: Path,
    *,
    initial: float = 10.0,
    unit: str = "year",
) -> Path:
    root = tmp_path / f"parameters-{initial:g}"
    model = root / "external_test"
    model.mkdir(parents=True)
    (model / "params.yaml").write_text(
        f"""\
model: external_test
version: 1
parameters:
  - name: scale
    label: scale
    unit: {unit}
    description: Uniform support.
    domain: {{min: 0.0, min_inclusive: false, max: null}}
    calibration_range: [1.0, 100.0]
    init: {initial}
    step: 1.0
    prior: {{type: uniform, min: 1.0, max: 100.0, unit: {unit}}}
""",
        encoding="utf-8",
    )
    return root


def _advertise(monkeypatch, *entry_points: FakeEntryPoint) -> None:
    monkeypatch.setattr(
        registry,
        "_installed_entry_points",
        lambda: tuple(entry_points),
    )


def test_public_lpm_api_exposes_every_external_author_contract() -> None:
    """Keep plugin source independent of implementation modules below ``core``."""
    assert public_lpm.__all__ == [
        "ConvolutionStrategy",
        "LpmBase",
        "LpmDefinition",
        "LpmProvenance",
        "LpmSampleTable",
        "LpmScipy",
        "build_lpm",
        "build_random_lpm",
        "list_available_lpms",
    ]
    assert ConvolutionStrategy.CONTINUOUS.name == "CONTINUOUS"
    assert issubclass(LpmScipy, LpmBase)


def test_listing_reads_metadata_without_loading_plugin(monkeypatch, tmp_path) -> None:
    definition = LpmDefinition(ExternalTestLpm, _parameter_root(tmp_path))
    entry_point = FakeEntryPoint(
        "external_test", "example.model:definition", definition
    )
    _advertise(monkeypatch, entry_point)

    assert "external_test" in list_available_lpms()
    assert entry_point.load_count == 0


def test_build_loads_once_and_uses_packaged_parameters(monkeypatch, tmp_path) -> None:
    parameter_root = _parameter_root(tmp_path)
    definition = LpmDefinition(ExternalTestLpm, parameter_root)
    entry_point = FakeEntryPoint(
        "external_test", "example.model:definition", definition
    )
    _advertise(monkeypatch, entry_point)

    first = build_lpm("external_test")
    second = build_lpm("external_test")

    assert first.lpm_data_directory == parameter_root
    assert second.name == "external_test"
    assert entry_point.load_count == 1
    assert first.provenance is not None
    assert first.provenance.provider_distribution == "unknown"
    assert first.provenance.provider_version == "unknown"
    assert first.provenance.entry_point_target == "example.model:definition"
    parameter_file = parameter_root / "external_test" / "params.yaml"
    assert (
        first.provenance.parameters_sha256
        == hashlib.sha256(parameter_file.read_bytes()).hexdigest()
    )


def test_explicit_parameter_directory_has_priority(monkeypatch, tmp_path) -> None:
    packaged = _parameter_root(tmp_path / "packaged", initial=10.0)
    override = _parameter_root(tmp_path / "override", initial=20.0)
    entry_point = FakeEntryPoint(
        "external_test",
        "example.model:definition",
        LpmDefinition(ExternalTestLpm, packaged),
    )
    _advertise(monkeypatch, entry_point)

    model = build_lpm("external_test", directory_lpm=override)

    assert model.lpm_data_directory == override
    assert model.param_init() == [20.0]
    assert model.p == {"scale": 10.0}


def test_declared_parameter_units_must_match_the_model(monkeypatch, tmp_path) -> None:
    parameter_root = _parameter_root(tmp_path, unit="day")
    _advertise(
        monkeypatch,
        FakeEntryPoint(
            "external_test",
            "example.model:definition",
            LpmDefinition(ExternalTestLpm, parameter_root),
        ),
    )

    with pytest.raises(ValueError, match="units do not match the model"):
        build_lpm("external_test")


def test_construction_hashes_the_same_parameter_bytes_it_parses(
    monkeypatch, tmp_path
) -> None:
    parameter_root = _parameter_root(tmp_path)
    parameter_file = (parameter_root / "external_test" / "params.yaml").resolve()
    entry_point = FakeEntryPoint(
        "external_test",
        "example.model:definition",
        LpmDefinition(ExternalTestLpm, parameter_root),
    )
    _advertise(monkeypatch, entry_point)
    real_read_bytes = Path.read_bytes
    reads = 0

    def counted_read_bytes(path: Path) -> bytes:
        nonlocal reads
        if path.resolve() == parameter_file:
            reads += 1
        return real_read_bytes(path)

    monkeypatch.setattr(Path, "read_bytes", counted_read_bytes)

    model = build_lpm("external_test")

    assert model.provenance is not None
    assert reads == 1


def test_relative_provider_directory_is_stable_after_chdir(
    monkeypatch, tmp_path
) -> None:
    parameter_root = _parameter_root(tmp_path)
    monkeypatch.chdir(tmp_path)
    definition = LpmDefinition(ExternalTestLpm, parameter_root.name)
    assert definition.parameter_directory == parameter_root.resolve()
    monkeypatch.chdir(tmp_path.parent)
    _advertise(
        monkeypatch,
        FakeEntryPoint(
            "external_test",
            "example.model:definition",
            definition,
        ),
    )

    model = build_lpm("external_test")

    assert model.lpm_data_directory == parameter_root.resolve()


def test_conflict_is_reported_without_loading_either_plugin(
    monkeypatch, tmp_path
) -> None:
    definition = LpmDefinition(ExternalTestLpm, _parameter_root(tmp_path))
    first = FakeEntryPoint("external_test", "one:definition", definition)
    second = FakeEntryPoint("external_test", "two:definition", definition)
    _advertise(monkeypatch, first, second)

    assert "external_test" not in list_available_lpms()
    item = next(
        item for item in registry.list_lpm_catalog() if item.name == "external_test"
    )
    assert item.status == "conflict"
    with pytest.raises(registry.LpmNameConflict, match="provided more than once"):
        build_lpm("external_test")
    assert first.load_count == second.load_count == 0


@pytest.mark.parametrize("api_version", [999, True, 1.0])
def test_incompatible_plugin_api_is_rejected(
    monkeypatch, tmp_path, api_version
) -> None:
    entry_point = FakeEntryPoint(
        "external_test",
        "example.model:definition",
        LpmDefinition(
            ExternalTestLpm,
            _parameter_root(tmp_path),
            api_version=api_version,
        ),
    )
    _advertise(monkeypatch, entry_point)

    with pytest.raises(registry.InvalidLpmPlugin, match="api_version="):
        build_lpm("external_test")


def test_plugin_constructor_must_work_with_only_the_parameter_directory(
    monkeypatch, tmp_path
) -> None:
    class RequiredScientificArgumentLpm(ExternalTestLpm):
        def __init__(self, required_scale, directory_lpm=None):
            super().__init__(required_scale, directory_lpm)

    entry_point = FakeEntryPoint(
        "external_test",
        "example.model:definition",
        LpmDefinition(RequiredScientificArgumentLpm, _parameter_root(tmp_path)),
    )
    _advertise(monkeypatch, entry_point)

    with pytest.raises(registry.InvalidLpmPlugin, match="constructible with only"):
        build_lpm("external_test")


def test_wrong_entry_point_object_type_is_rejected(monkeypatch) -> None:
    entry_point = FakeEntryPoint(
        "external_test",
        "example.model:not_a_definition",
        object(),
    )
    _advertise(monkeypatch, entry_point)

    with pytest.raises(registry.InvalidLpmPlugin, match="must expose an instance"):
        build_lpm("external_test")


def test_model_class_must_inherit_from_public_lpm_base(monkeypatch, tmp_path) -> None:
    entry_point = FakeEntryPoint(
        "external_test",
        "example.model:definition",
        LpmDefinition(dict, _parameter_root(tmp_path)),
    )
    _advertise(monkeypatch, entry_point)

    with pytest.raises(registry.InvalidLpmPlugin, match="must inherit from LpmBase"):
        build_lpm("external_test")


def test_missing_packaged_parameter_file_is_rejected(monkeypatch, tmp_path) -> None:
    entry_point = FakeEntryPoint(
        "external_test",
        "example.model:definition",
        LpmDefinition(ExternalTestLpm, tmp_path / "missing-data"),
    )
    _advertise(monkeypatch, entry_point)

    with pytest.raises(registry.InvalidLpmPlugin, match="parameter file is missing"):
        build_lpm("external_test")


def test_entry_point_import_failure_keeps_provider_context(monkeypatch) -> None:
    entry_point = FakeEntryPoint(
        "external_test",
        "example.model:definition",
        object(),
        load_error=RuntimeError("provider import failed"),
    )
    _advertise(monkeypatch, entry_point)

    with pytest.raises(
        registry.LpmPluginLoadError,
        match="provider import failed",
    ):
        build_lpm("external_test")


def test_invalid_entry_point_name_remains_visible_but_unusable(monkeypatch) -> None:
    entry_point = FakeEntryPoint(
        "Invalid-Name",
        "example.model:definition",
        object(),
    )
    _advertise(monkeypatch, entry_point)

    item = next(
        item for item in registry.list_lpm_catalog() if item.name == "Invalid-Name"
    )
    assert item.status == "invalid"
    assert "Invalid-Name" not in list_available_lpms()
    with pytest.raises(registry.UnknownLPMType, match="Unknown LPM type"):
        build_lpm("Invalid-Name")
    assert entry_point.load_count == 0


def test_external_provider_cannot_shadow_a_builtin(monkeypatch, tmp_path) -> None:
    entry_point = FakeEntryPoint(
        "exp",
        "example.model:definition",
        LpmDefinition(ExternalTestLpm, _parameter_root(tmp_path)),
    )
    _advertise(monkeypatch, entry_point)

    with pytest.raises(registry.LpmNameConflict, match="provided more than once"):
        build_lpm("exp")
    assert entry_point.load_count == 0


def test_constructed_model_name_must_match_entry_point(monkeypatch, tmp_path) -> None:
    class MismatchedNameLpm(ExternalTestLpm):
        """Construct successfully, then expose a name different from its provider."""

        def __init__(self, directory_lpm=None):
            super().__init__(directory_lpm=directory_lpm)
            self.name = "different_name"

    entry_point = FakeEntryPoint(
        "external_test",
        "example.model:definition",
        LpmDefinition(MismatchedNameLpm, _parameter_root(tmp_path)),
    )
    _advertise(monkeypatch, entry_point)

    with pytest.raises(ValueError, match="constructed a model named 'different_name'"):
        build_lpm("external_test")
