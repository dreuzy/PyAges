# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Maintain the catalogue that connects tracer names to data directories.

The object called a *registry* in the code is a catalogue. A user supplies a
short name such as ``cfc11`` or ``3H``; the catalogue identifies which package
supplies that tracer and the parent directory containing its files.

Concrete built-in example
-------------------------
For ``build_tracer("cfc11")``, this module:

1. scans PyAges's built-in tracer-data directory;
2. notices the folder named ``cfc11``;
3. associates that name with the parent data directory and PyAges version;
4. returns this information to ``factory.py``.

The factory then reads ``cfc11/cfc11.yaml`` and, when requested by that YAML,
``cfc11/recharge.csv``. This catalogue does not read or scientifically check
those files itself.

External tracer packages
------------------------
A separately installed package can advertise another tracer through an
installation marker called an *entry point*. The package is often called a
*plugin* in code identifiers. Listing the catalogue reads only the advertised
name, package version, and Python address; external code runs only after the
user selects that tracer.

Names differing only by letter case are treated as competing advertisements
when checking conflicts. PyAges never silently chooses according to package
installation order.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from importlib import metadata
from pathlib import Path
from typing import Literal

from pyages import __version__
from pyages._extension_catalog import ExtensionCatalog, ExternalProvider
from pyages.config import paths as config_paths
from pyages.tracer.extensions import (
    TRACER_ENTRY_POINT_GROUP,
    TRACER_PLUGIN_API_VERSION,
    TracerDefinition,
)

_TRACER_NAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]*$")


@dataclass(frozen=True, slots=True)
class TracerCatalogItem:
    """Describe one catalogue row without constructing the tracer.

    ``status`` is ``available`` for one usable advertisement, ``conflict`` when
    several packages claim the effective name, or ``invalid`` when the spelling
    cannot safely form a directory name.
    """

    name: str
    status: Literal["available", "conflict", "invalid"]
    providers: tuple[str, ...]
    targets: tuple[str, ...]
    built_in: bool


@dataclass(frozen=True, slots=True)
class ResolvedTracerDefinition:
    """Give the factory the selected data root and supplying-package identity.

    This is the usable result of catalogue lookup. The YAML and recharge data
    have still not been read.
    """

    name: str
    definition: TracerDefinition
    provider_distribution: str
    provider_version: str
    entry_point_target: str | None


_catalog = ExtensionCatalog[bool, ResolvedTracerDefinition](
    equivalence_key=str.casefold,
    builtin_provider=lambda name, _present: (
        f"pyages {__version__} (built-in as {name})"
    ),
    builtin_target=lambda name, _present: f"data_core:data_tracer/{name}",
    external_provider=lambda name, candidate: (
        f"{candidate.distribution} {candidate.version} (as {name})"
    ),
)
_BUILTIN_NAMES = _catalog.builtins
_EXTERNAL_CANDIDATES = _catalog.external
_LOADED_DEFINITIONS = _catalog.loaded
_builtins_discovered = False
_builtin_root: Path | None = None


class TracerRegistryError(ValueError):
    """Common error for failures while locating a named tracer."""


class UnknownTracer(TracerRegistryError):
    """No built-in or installed package advertises the requested name."""


class TracerNameConflict(TracerRegistryError):
    """Several packages claim the same effective tracer name."""


class TracerPluginLoadError(TracerRegistryError):
    """The selected external package could not load its advertised definition."""


class InvalidTracerPlugin(TracerRegistryError):
    """An external definition does not satisfy the published extension rules."""


def _valid_tracer_name(name: object) -> bool:
    """Return whether ``name`` can safely be one tracer directory name."""
    return isinstance(name, str) and _TRACER_NAME.fullmatch(name) is not None


def _validate_tracer_name(name: str) -> None:
    """Raise a clear error unless the tracer name is safe and unambiguous."""
    if not _valid_tracer_name(name):
        raise ValueError(
            "Tracer names must be one safe path component containing only "
            "letters, digits, underscores, dots, and hyphens"
        )


def _discover_builtins() -> None:
    """Collect built-in tracer names from subdirectories of the data root.

    Unlike LPMs, built-in tracers are data folders rather than Python classes.
    A folder is therefore enough to advertise a name; construction later checks
    that its YAML and optional CSV are usable.
    """
    global _builtin_root, _builtins_discovered
    current_root = Path(config_paths.DIRECTORY_TRACER_DATA)
    if _builtins_discovered and _builtin_root == current_root:
        return
    _BUILTIN_NAMES.clear()
    _BUILTIN_NAMES.update(
        {
            path.name: True
            for path in current_root.iterdir()
            if path.is_dir() and not path.name.startswith(".")
        }
    )
    _LOADED_DEFINITIONS.clear()
    _builtin_root = current_root
    _builtins_discovered = True


def _installed_entry_points() -> tuple[metadata.EntryPoint, ...]:
    """Return installation markers advertising external tracer-data packages."""
    return tuple(metadata.entry_points(group=TRACER_ENTRY_POINT_GROUP))


def _discover_entry_points() -> None:
    """Remember external advertisements without loading their Python objects."""
    _catalog.discover_entry_points(_installed_entry_points())


def discover_tracers() -> None:
    """Collect built-in folder names and installed external advertisements."""
    _discover_builtins()
    _discover_entry_points()


def _spellings_for(name: str) -> tuple[str, ...]:
    """Return advertised spellings treated as equivalent for conflict checks."""
    return _catalog.spellings_for(name)


def _providers_for(name: str) -> tuple[str, ...]:
    """Return readable labels for all packages claiming this effective name."""
    return _catalog.providers_for(name)


def _targets_for(name: str) -> tuple[str, ...]:
    """Return the data or Python addresses matching the package labels."""
    return _catalog.targets_for(name)


def _has_conflict(name: str) -> bool:
    """Return whether more than one package claims the effective name."""
    return _catalog.has_conflict(name)


def list_tracer_catalog() -> list[TracerCatalogItem]:
    """Return every advertised name, including conflicts and invalid spellings.

    This detailed view supports diagnostics. Use
    :func:`list_available_tracers` when only safely selectable names are needed.
    No external tracer code is loaded.
    """
    discover_tracers()
    names = _catalog.names()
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
    """Return names that have one clear supplying package and valid spelling."""
    return [item.name for item in list_tracer_catalog() if item.status == "available"]


def _unknown_tracer(name: str) -> UnknownTracer:
    """Build an error that also lists the currently available alternatives."""
    available = ", ".join(list_available_tracers())
    return UnknownTracer(
        f"Unknown tracer: '{name}'. Available tracers: {available or '(none)'}"
    )


def _validate_external_definition(
    name: str,
    candidate: ExternalProvider,
    loaded: object,
) -> ResolvedTracerDefinition:
    """Check the information sheet loaded from one external tracer package.

    It must be a :class:`TracerDefinition` using the supported extension-rules
    version, and its data root must contain ``<name>/<name>.yaml``. The YAML
    contents are checked later during ordinary tracer construction.
    """
    if not isinstance(loaded, TracerDefinition):
        raise InvalidTracerPlugin(
            f"Tracer plugin '{name}' from {candidate.distribution} must "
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
        provider_distribution=candidate.distribution,
        provider_version=candidate.version,
        entry_point_target=candidate.target,
    )


def get_tracer_definition(name: str) -> ResolvedTracerDefinition:
    """Find the single data root and package belonging to one tracer name.

    The lookup first collects all advertisements, rejects invalid or disputed
    names, and reuses a definition checked earlier in the same program. A
    built-in name is associated directly with PyAges's tracer-data root. For an
    external name, only the selected package is loaded and checked.

    The returned definition tells ``factory.py`` where to construct the tracer;
    it is not itself a tracer.
    """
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
            f"{candidate.distribution} ({candidate.target}): {exc}"
        ) from exc
    resolved = _validate_external_definition(name, candidate, loaded)
    _LOADED_DEFINITIONS[name] = resolved
    return resolved


def is_registered(name: str) -> bool:
    """Return whether a user can select ``name`` without ambiguity."""
    return name in list_available_tracers()


def _reset_registry_state_for_tests() -> None:
    """Forget external advertisements and checks during isolated tests."""
    _catalog.reset_external()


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
