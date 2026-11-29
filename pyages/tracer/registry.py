# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Discover built-in and external tracer data without eager plugin imports."""

from __future__ import annotations

import re
from dataclasses import dataclass
from importlib import metadata
from pathlib import Path
from typing import Literal

from pyages import __version__
from pyages.config import paths as config_paths
from pyages.tracer.extensions import (
    TRACER_ENTRY_POINT_GROUP,
    TRACER_PLUGIN_API_VERSION,
    TracerDefinition,
)

_TRACER_NAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]*$")


@dataclass(frozen=True, slots=True)
class TracerCatalogItem:
    """Describe one advertised tracer using metadata only."""

    name: str
    status: Literal["available", "conflict", "invalid"]
    providers: tuple[str, ...]
    targets: tuple[str, ...]
    built_in: bool


@dataclass(frozen=True, slots=True)
class ResolvedTracerDefinition:
    """Combine a validated tracer definition with provider identity."""

    name: str
    definition: TracerDefinition
    provider_distribution: str
    provider_version: str
    entry_point_target: str | None


@dataclass(frozen=True, slots=True)
class _ExternalCandidate:
    entry_point: metadata.EntryPoint
    provider_distribution: str
    provider_version: str

    @property
    def target(self) -> str:
        """Return the advertised import target without loading it."""
        return self.entry_point.value


_BUILTIN_NAMES: set[str] = set()
_EXTERNAL_CANDIDATES: dict[str, list[_ExternalCandidate]] = {}
_LOADED_DEFINITIONS: dict[str, ResolvedTracerDefinition] = {}
_builtins_discovered = False
_builtin_root: Path | None = None
_entry_points_discovered = False


class TracerRegistryError(ValueError):
    """Base error for failures at the tracer extension boundary."""


class UnknownTracer(TracerRegistryError):
    """No built-in or installed provider advertises the requested name."""


class TracerNameConflict(TracerRegistryError):
    """Several providers claim the same portable tracer name."""


class TracerPluginLoadError(TracerRegistryError):
    """Importing the selected external tracer definition failed."""


class InvalidTracerPlugin(TracerRegistryError):
    """A loaded external definition violates the public plugin contract."""


def _valid_tracer_name(name: object) -> bool:
    return isinstance(name, str) and _TRACER_NAME.fullmatch(name) is not None


def _validate_tracer_name(name: str) -> None:
    if not _valid_tracer_name(name):
        raise ValueError(
            "Tracer names must be one safe path component containing only "
            "letters, digits, underscores, dots, and hyphens"
        )


def _discover_builtins() -> None:
    global _builtin_root, _builtins_discovered
    current_root = Path(config_paths.DIRECTORY_TRACER_DATA)
    if _builtins_discovered and _builtin_root == current_root:
        return
    _BUILTIN_NAMES.clear()
    _BUILTIN_NAMES.update(
        path.name
        for path in current_root.iterdir()
        if path.is_dir() and not path.name.startswith(".")
    )
    _LOADED_DEFINITIONS.clear()
    _builtin_root = current_root
    _builtins_discovered = True


def _distribution_identity(entry_point: metadata.EntryPoint) -> tuple[str, str]:
    distribution = getattr(entry_point, "dist", None)
    if distribution is None:
        return "unknown", "unknown"
    name = distribution.metadata.get("Name") or getattr(distribution, "name", None)
    version = getattr(distribution, "version", None)
    return str(name or "unknown"), str(version or "unknown")


def _installed_entry_points() -> tuple[metadata.EntryPoint, ...]:
    return tuple(metadata.entry_points(group=TRACER_ENTRY_POINT_GROUP))


def _discover_entry_points() -> None:
    global _entry_points_discovered
    if _entry_points_discovered:
        return
    candidates: dict[str, list[_ExternalCandidate]] = {}
    for entry_point in _installed_entry_points():
        provider_name, provider_version = _distribution_identity(entry_point)
        candidates.setdefault(entry_point.name, []).append(
            _ExternalCandidate(
                entry_point=entry_point,
                provider_distribution=provider_name,
                provider_version=provider_version,
            )
        )
    _EXTERNAL_CANDIDATES.clear()
    _EXTERNAL_CANDIDATES.update(candidates)
    _entry_points_discovered = True


def discover_tracers() -> None:
    """Populate the process-local built-in and external tracer catalogue."""
    _discover_builtins()
    _discover_entry_points()


def _spellings_for(name: str) -> tuple[str, ...]:
    folded = name.casefold()
    return tuple(
        candidate
        for candidate in set(_BUILTIN_NAMES) | set(_EXTERNAL_CANDIDATES)
        if candidate.casefold() == folded
    )


def _providers_for(name: str) -> tuple[str, ...]:
    providers: list[str] = []
    for spelling in sorted(_spellings_for(name)):
        if spelling in _BUILTIN_NAMES:
            providers.append(f"pyages {__version__} (built-in as {spelling})")
        providers.extend(
            f"{candidate.provider_distribution} {candidate.provider_version} "
            f"(as {spelling})"
            for candidate in _EXTERNAL_CANDIDATES.get(spelling, ())
        )
    return tuple(providers)


def _targets_for(name: str) -> tuple[str, ...]:
    targets: list[str] = []
    for spelling in sorted(_spellings_for(name)):
        if spelling in _BUILTIN_NAMES:
            targets.append(f"data_core:data_tracer/{spelling}")
        targets.extend(
            candidate.target for candidate in _EXTERNAL_CANDIDATES.get(spelling, ())
        )
    return tuple(targets)


def _provider_count(name: str) -> int:
    return sum(
        int(spelling in _BUILTIN_NAMES) + len(_EXTERNAL_CANDIDATES.get(spelling, ()))
        for spelling in _spellings_for(name)
    )


def _has_conflict(name: str) -> bool:
    return _provider_count(name) > 1


def list_tracer_catalog() -> list[TracerCatalogItem]:
    """Return a sorted metadata catalogue, including unusable advertisements."""
    discover_tracers()
    names = sorted(
        set(_BUILTIN_NAMES) | set(_EXTERNAL_CANDIDATES),
        key=lambda item: (item.casefold(), item),
    )
    return [
        TracerCatalogItem(
            name=name,
            status=(
                "invalid"
                if not _valid_tracer_name(name)
                else "conflict"
                if _has_conflict(name)
                else "available"
            ),
            providers=_providers_for(name),
            targets=_targets_for(name),
            built_in=name in _BUILTIN_NAMES,
        )
        for name in names
    ]


def list_available_tracers() -> list[str]:
    """Return names with one unambiguous metadata provider."""
    return [item.name for item in list_tracer_catalog() if item.status == "available"]


def _unknown_tracer(name: str) -> UnknownTracer:
    available = ", ".join(list_available_tracers())
    return UnknownTracer(
        f"Unknown tracer: '{name}'. Available tracers: {available or '(none)'}"
    )


def _validate_external_definition(
    name: str,
    candidate: _ExternalCandidate,
    loaded: object,
) -> ResolvedTracerDefinition:
    if not isinstance(loaded, TracerDefinition):
        raise InvalidTracerPlugin(
            f"Tracer plugin '{name}' from {candidate.provider_distribution} must "
            "expose an instance of pyages.tracer.TracerDefinition"
        )
    if loaded.api_version != TRACER_PLUGIN_API_VERSION:
        raise InvalidTracerPlugin(
            f"Tracer plugin '{name}' uses api_version={loaded.api_version}; "
            f"PyAges supports api_version={TRACER_PLUGIN_API_VERSION}"
        )
    data_directory = Path(loaded.data_directory)
    definition_file = data_directory / name / f"{name}.yaml"
    if not definition_file.is_file():
        raise InvalidTracerPlugin(
            f"Tracer plugin '{name}' definition file is missing: {definition_file}"
        )
    return ResolvedTracerDefinition(
        name=name,
        definition=loaded,
        provider_distribution=candidate.provider_distribution,
        provider_version=candidate.provider_version,
        entry_point_target=candidate.target,
    )


def get_tracer_definition(name: str) -> ResolvedTracerDefinition:
    """Resolve one tracer to a unique validated provider definition."""
    discover_tracers()
    if not _valid_tracer_name(name):
        raise _unknown_tracer(name)
    if _has_conflict(name):
        providers = ", ".join(_providers_for(name))
        raise TracerNameConflict(
            f"Tracer name '{name}' is provided more than once: {providers}. "
            "Uninstall or rename one provider; PyAges will not choose silently."
        )
    cached = _LOADED_DEFINITIONS.get(name)
    if cached is not None:
        return cached
    if name in _BUILTIN_NAMES:
        resolved = ResolvedTracerDefinition(
            name=name,
            definition=TracerDefinition(config_paths.DIRECTORY_TRACER_DATA),
            provider_distribution="pyages",
            provider_version=__version__,
            entry_point_target=None,
        )
        _LOADED_DEFINITIONS[name] = resolved
        return resolved
    candidates = _EXTERNAL_CANDIDATES.get(name, ())
    if not candidates:
        raise _unknown_tracer(name)
    candidate = candidates[0]
    try:
        loaded = candidate.entry_point.load()
    except Exception as exc:
        raise TracerPluginLoadError(
            f"Could not load tracer plugin '{name}' from "
            f"{candidate.provider_distribution} ({candidate.target}): {exc}"
        ) from exc
    resolved = _validate_external_definition(name, candidate, loaded)
    _LOADED_DEFINITIONS[name] = resolved
    return resolved


def is_registered(name: str) -> bool:
    """Return whether a name has exactly one valid metadata provider."""
    return name in list_available_tracers()


def _reset_registry_state_for_tests() -> None:
    """Clear external discovery and loaded-definition caches."""
    global _entry_points_discovered
    _EXTERNAL_CANDIDATES.clear()
    _LOADED_DEFINITIONS.clear()
    _entry_points_discovered = False


__all__ = [
    "InvalidTracerPlugin",
    "ResolvedTracerDefinition",
    "TracerCatalogItem",
    "TracerNameConflict",
    "TracerPluginLoadError",
    "TracerRegistryError",
    "UnknownTracer",
    "discover_tracers",
    "get_tracer_definition",
    "is_registered",
    "list_available_tracers",
    "list_tracer_catalog",
]
