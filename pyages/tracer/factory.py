# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Construct built-in, external, or explicitly sourced data-backed tracers."""

from __future__ import annotations

import hashlib
from pathlib import Path

from pyages.tracer.extensions import (
    TRACER_PLUGIN_API_VERSION,
    TracerOrigin,
    TracerProvenance,
)
from pyages.tracer.registry import (
    ResolvedTracerDefinition,
    _validate_tracer_name,
    get_tracer_definition,
    list_available_tracers,
)
from pyages.tracer.tracer_root import Tracer


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def resolve_tracer_data_directory(
    name: str,
    directory: str | Path | None = None,
) -> Path:
    """Return the root normal construction will use for ``name``.

    An explicit directory is authoritative and deliberately bypasses plugin
    discovery, conflict resolution, and built-in fallback.
    """
    if directory is not None:
        _validate_tracer_name(name)
        return Path(directory)
    return Path(get_tracer_definition(name).definition.data_directory)


def _provenance_for(
    tracer: Tracer,
    directory: Path,
    *,
    origin: TracerOrigin,
    resolved: ResolvedTracerDefinition | None,
) -> TracerProvenance:
    signature = tracer.scientific_signature()
    tracer_directory = directory / tracer.name
    recharge_path = tracer_directory / "recharge.csv"
    return TracerProvenance(
        tracer_name=tracer.name,
        origin=origin,
        provider_distribution=(
            resolved.provider_distribution if resolved is not None else None
        ),
        provider_version=resolved.provider_version if resolved is not None else None,
        entry_point_target=(
            resolved.entry_point_target if resolved is not None else None
        ),
        plugin_api_version=(
            resolved.definition.api_version
            if resolved is not None
            else TRACER_PLUGIN_API_VERSION
        ),
        definition_sha256=_sha256(tracer_directory / f"{tracer.name}.yaml"),
        recharge_sha256=(
            _sha256(recharge_path) if signature.recharge_mode == "chronicle" else None
        ),
        scientific_signature_version=signature.version,
        scientific_sha256=signature.sha256,
    )


def build_tracer(
    name: str,
    directory: str | Path | None = None,
) -> Tracer:
    """Build one tracer through the common extension and provenance boundary."""
    if directory is not None:
        root = resolve_tracer_data_directory(name, directory)
        tracer = Tracer(root, name)
        tracer._attach_provenance(
            _provenance_for(
                tracer,
                root,
                origin="explicit-directory",
                resolved=None,
            )
        )
        return tracer

    resolved = get_tracer_definition(name)
    root = Path(resolved.definition.data_directory)
    tracer = Tracer(root, name)
    tracer._attach_provenance(
        _provenance_for(
            tracer,
            root,
            origin="built-in" if resolved.entry_point_target is None else "plugin",
            resolved=resolved,
        )
    )
    return tracer


def describe_tracer_provenance(
    name: str,
    directory: str | Path | None = None,
) -> TracerProvenance:
    """Return provider and content provenance using normal construction rules."""
    provenance = build_tracer(name, directory).provenance
    if provenance is None:  # pragma: no cover - factory invariant
        raise RuntimeError("Tracer provenance was not attached")
    return provenance


__all__ = [
    "build_tracer",
    "describe_tracer_provenance",
    "list_available_tracers",
    "resolve_tracer_data_directory",
]
