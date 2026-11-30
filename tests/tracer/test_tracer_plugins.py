# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Contracts for lazy tracer discovery and data-only plugin construction."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pytest

import pyages.tracer as public_tracer
import pyages.tracer.registry as registry
from pyages.tracer import TracerDefinition, build_tracer, list_available_tracers


@dataclass
class FakeEntryPoint:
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
    registry.discover_tracers()
    registry._reset_registry_state_for_tests()
    monkeypatch.setattr(registry, "_installed_entry_points", lambda: ())
    yield
    registry._reset_registry_state_for_tests()


def _tracer_root(tmp_path: Path, name: str = "external_test") -> Path:
    root = tmp_path / "data_tracer"
    tracer_dir = root / name
    tracer_dir.mkdir(parents=True)
    (tracer_dir / f"{name}.yaml").write_text(
        """\
unit: pptv
recharge: false
recharge_constant: 2.5
datemin: 1900
datemax: 2100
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


def test_public_api_exposes_plugin_author_contract() -> None:
    assert public_tracer.TRACER_ENTRY_POINT_GROUP == "pyages.tracers"
    assert public_tracer.TRACER_PLUGIN_API_VERSION == 1
    assert public_tracer.TracerDefinition is TracerDefinition


def test_listing_reads_metadata_without_loading_plugin(monkeypatch, tmp_path) -> None:
    entry_point = FakeEntryPoint(
        "external_test",
        "example.tracers:definition",
        TracerDefinition(_tracer_root(tmp_path)),
    )
    _advertise(monkeypatch, entry_point)

    assert "external_test" in list_available_tracers()
    assert entry_point.load_count == 0


def test_build_loads_once_and_attaches_portable_provenance(
    monkeypatch, tmp_path
) -> None:
    root = _tracer_root(tmp_path)
    entry_point = FakeEntryPoint(
        "external_test",
        "example.tracers:definition",
        TracerDefinition(root),
    )
    _advertise(monkeypatch, entry_point)

    first = build_tracer("external_test")
    second = build_tracer("external_test")

    assert first.tracer_data_directory == root
    assert second.name == "external_test"
    assert entry_point.load_count == 1
    assert first.provenance is not None
    assert first.provenance.origin == "plugin"
    assert first.provenance.provider_distribution == "unknown"
    assert first.provenance.entry_point_target == "example.tracers:definition"
    assert first.provenance.recharge_sha256 is None
    assert len(first.provenance.definition_sha256) == 64
    assert len(first.provenance.scientific_sha256) == 64
    assert str(tmp_path) not in str(first.provenance.as_dict())


def test_one_distribution_can_publish_multiple_tracers_from_one_root(
    monkeypatch, tmp_path
) -> None:
    root = _tracer_root(tmp_path, "tracer_north")
    tracer_south = root / "tracer_south"
    tracer_south.mkdir()
    (tracer_south / "tracer_south.yaml").write_text(
        """\
unit: pptv
recharge: false
recharge_constant: 3.5
datemin: 1900
datemax: 2100
""",
        encoding="utf-8",
    )
    definition = TracerDefinition(root)
    north = FakeEntryPoint("tracer_north", "example:definition", definition)
    south = FakeEntryPoint("tracer_south", "example:definition", definition)
    _advertise(monkeypatch, north, south)

    assert {"tracer_north", "tracer_south"}.issubset(list_available_tracers())
    assert build_tracer("tracer_north").get_concentration(2010.0, 0.0) == 2.5
    assert build_tracer("tracer_south").get_concentration(2010.0, 0.0) == 3.5
    assert north.load_count == south.load_count == 1


def test_explicit_directory_bypasses_registry_and_conflicts(
    monkeypatch, tmp_path
) -> None:
    root = _tracer_root(tmp_path)
    first = FakeEntryPoint("external_test", "one:definition", object())
    second = FakeEntryPoint("external_test", "two:definition", object())
    _advertise(monkeypatch, first, second)

    tracer = build_tracer("external_test", directory=root)

    assert tracer.provenance is not None
    assert tracer.provenance.origin == "explicit-directory"
    assert tracer.provenance.provider_distribution is None
    assert first.load_count == second.load_count == 0


def test_explicit_directory_never_falls_back_to_builtin(tmp_path) -> None:
    with pytest.raises(Exception, match="YAML configuration file not found"):
        build_tracer("cfc11", directory=tmp_path)


def test_duplicate_plugins_conflict_without_loading(monkeypatch, tmp_path) -> None:
    definition = TracerDefinition(_tracer_root(tmp_path))
    first = FakeEntryPoint("external_test", "one:definition", definition)
    second = FakeEntryPoint("external_test", "two:definition", definition)
    _advertise(monkeypatch, first, second)

    assert "external_test" not in list_available_tracers()
    with pytest.raises(registry.TracerNameConflict, match="provided more than once"):
        build_tracer("external_test")
    assert first.load_count == second.load_count == 0


def test_case_only_collision_is_a_portable_conflict(monkeypatch, tmp_path) -> None:
    root = _tracer_root(tmp_path)
    lower = FakeEntryPoint("external_test", "one:definition", TracerDefinition(root))
    upper = FakeEntryPoint("External_Test", "two:definition", TracerDefinition(root))
    _advertise(monkeypatch, lower, upper)

    statuses = {
        item.name: item.status
        for item in registry.list_tracer_catalog()
        if item.name.casefold() == "external_test"
    }
    assert statuses == {"External_Test": "conflict", "external_test": "conflict"}
    assert lower.load_count == upper.load_count == 0


def test_external_provider_cannot_shadow_builtin(monkeypatch) -> None:
    entry_point = FakeEntryPoint("cfc11", "example:definition", object())
    _advertise(monkeypatch, entry_point)

    with pytest.raises(registry.TracerNameConflict, match="provided more than once"):
        build_tracer("cfc11")
    assert entry_point.load_count == 0


def test_incompatible_api_and_wrong_object_are_rejected(monkeypatch, tmp_path) -> None:
    root = _tracer_root(tmp_path)
    incompatible = FakeEntryPoint(
        "external_test",
        "example:definition",
        TracerDefinition(root, api_version=999),
    )
    _advertise(monkeypatch, incompatible)
    with pytest.raises(registry.InvalidTracerPlugin, match="api_version=999"):
        build_tracer("external_test")

    registry._reset_registry_state_for_tests()
    wrong = FakeEntryPoint("external_test", "example:not_definition", object())
    _advertise(monkeypatch, wrong)
    with pytest.raises(registry.InvalidTracerPlugin, match="must expose an instance"):
        build_tracer("external_test")


def test_missing_data_and_import_failure_keep_provider_context(
    monkeypatch, tmp_path
) -> None:
    missing = FakeEntryPoint(
        "external_test",
        "example:definition",
        TracerDefinition(tmp_path / "missing"),
    )
    _advertise(monkeypatch, missing)
    with pytest.raises(
        registry.InvalidTracerPlugin, match="definition file is missing"
    ):
        build_tracer("external_test")

    registry._reset_registry_state_for_tests()
    broken = FakeEntryPoint(
        "external_test",
        "broken:definition",
        object(),
        load_error=RuntimeError("provider import failed"),
    )
    _advertise(monkeypatch, broken)
    with pytest.raises(registry.TracerPluginLoadError, match="provider import failed"):
        build_tracer("external_test")


def test_invalid_advertisement_stays_visible_without_loading(monkeypatch) -> None:
    entry_point = FakeEntryPoint("bad/name", "example:definition", object())
    _advertise(monkeypatch, entry_point)

    item = next(
        item for item in registry.list_tracer_catalog() if item.name == "bad/name"
    )
    assert item.status == "invalid"
    assert entry_point.load_count == 0
