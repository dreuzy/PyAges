# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Stable public contract for data-only external tracer packages."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Final, Literal

TRACER_ENTRY_POINT_GROUP: Final = "pyages.tracers"
TRACER_PLUGIN_API_VERSION: Final = 1

TracerOrigin = Literal["built-in", "plugin", "explicit-directory"]


@dataclass(frozen=True, slots=True)
class TracerDefinition:
    """Declare the packaged data root used by one tracer entry point.

    The entry-point name is the canonical tracer name. ``data_directory`` is
    the root containing ``<name>/<name>.yaml`` and the optional
    ``<name>/recharge.csv`` file. A package may advertise several entry-point
    names that all load the same definition when they share one data root.
    """

    data_directory: Path
    api_version: int = TRACER_PLUGIN_API_VERSION

    def __post_init__(self) -> None:
        """Normalize the data root without performing eager I/O validation."""
        object.__setattr__(self, "data_directory", Path(self.data_directory))


@dataclass(frozen=True, slots=True)
class TracerProvenance:
    """Describe the provider and exact data artifacts used by one tracer."""

    tracer_name: str
    origin: TracerOrigin
    provider_distribution: str | None
    provider_version: str | None
    entry_point_target: str | None
    plugin_api_version: int
    definition_sha256: str
    recharge_sha256: str | None
    scientific_signature_version: int
    scientific_sha256: str

    def as_dict(self) -> dict[str, str | int | None]:
        """Return a fresh JSON-compatible representation."""
        return asdict(self)


__all__ = [
    "TRACER_ENTRY_POINT_GROUP",
    "TRACER_PLUGIN_API_VERSION",
    "TracerDefinition",
    "TracerOrigin",
    "TracerProvenance",
]
