# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Define the information required from an external tracer-data package.

A separately installed package can add tracer YAML and recharge histories
without adding new calculation code. Such an add-on is called a *plugin* in
some identifiers. It advertises a :class:`TracerDefinition` through an
installation marker called an *entry point*.

PyAges then treats the external data like built-in tracer data: it locates
``<name>/<name>.yaml``, optionally reads ``<name>/recharge.csv``, constructs the
tracer, and records exactly which package and files were used.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Final, Literal

TRACER_ENTRY_POINT_GROUP: Final = "pyages.tracers"
TRACER_PLUGIN_API_VERSION: Final = 1

TracerOrigin = Literal["built-in", "plugin", "explicit-directory"]


@dataclass(frozen=True, slots=True)
class TracerDefinition:
    """Declare the parent directory containing an external tracer's data.

    The entry-point name supplies the tracer name. ``data_directory`` is the
    parent directory containing ``<name>/<name>.yaml`` and the optional
    ``<name>/recharge.csv`` file. For example, a tracer named ``my_tracer`` with
    root ``data`` uses ``data/my_tracer/my_tracer.yaml``.

    One package may advertise several tracer names that share the same parent
    directory.
    """

    data_directory: Path
    api_version: int = TRACER_PLUGIN_API_VERSION

    def __post_init__(self) -> None:
        """Store the supplied location as a Path without reading files yet."""
        object.__setattr__(self, "data_directory", Path(self.data_directory))


@dataclass(frozen=True, slots=True)
class TracerProvenance:
    """Record the identity card of one constructed tracer.

    The record answers four reproducibility questions:

    * Was the tracer built into PyAges, supplied by an add-on, or loaded from a
      directory explicitly chosen by the user?
    * Which package and version supplied it?
    * Which exact YAML and recharge files were read?
    * Which normalized scientific values actually determine the response?

    The SHA-256 fields are long identifiers that change when the corresponding
    contents change.
    """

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
    implementation_status: str
    scientific_status: str
    recommended_for_age_inference: bool

    def as_dict(self) -> dict[str, str | int | bool | None]:
        """Return an independent plain dictionary suitable for result files."""
        return asdict(self)


__all__ = [
    "TRACER_ENTRY_POINT_GROUP",
    "TRACER_PLUGIN_API_VERSION",
    "TracerDefinition",
    "TracerOrigin",
    "TracerProvenance",
]
