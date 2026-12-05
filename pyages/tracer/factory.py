# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Construct a ready-to-use tracer from its public name.

The role mirrors :mod:`pyages.lpm.factory`. The tracer catalogue first says
where the data come from; this file then creates the actual :class:`Tracer`.

For example, ``build_tracer("cfc11")``:

1. asks the catalogue which package supplies ``cfc11``;
2. selects the parent directory containing ``cfc11/cfc11.yaml``;
3. constructs the tracer, which reads its configuration and recharge history;
4. calculates identifiers for the exact source files and effective scientific
   settings;
5. attaches that identity card and returns the tracer.

Passing ``directory=...`` deliberately skips the installed catalogue and reads
the named tracer from the chosen parent directory. This is useful for a study
with a local data revision, and the identity card records that explicit origin.

This file does not perform convolution or decide whether a tracer is suitable
for a study.
"""

from __future__ import annotations

import hashlib
import warnings
from pathlib import Path

from pyages.tracer.config import ChronicleOldestPolicy, ChronicleSampling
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
from pyages.tracer.tracer_from_data import Tracer


def _sha256(path: Path) -> str:
    """Return a serial-number-like identifier for the exact file contents."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def resolve_tracer_data_directory(
    name: str,
    directory: str | Path | None = None,
) -> Path:
    """Return the parent directory normal construction will use for ``name``.

    With no explicit directory, the catalogue selects built-in or externally
    packaged data. An explicit directory takes priority and deliberately skips
    add-on discovery and name-conflict handling.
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
    """Create the tracer identity card after its effective data are loaded.

    File identifiers describe the exact YAML and, when present, recharge CSV.
    The scientific identifier additionally describes the normalized values
    actually used by the response calculation.
    """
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
        qualification=tracer.qualification,
    )


def build_tracer(
    name: str,
    directory: str | Path | None = None,
    *,
    acknowledge_nonqualified: bool = False,
    sampling: ChronicleSampling | None = None,
    outside_oldest: ChronicleOldestPolicy | None = None,
) -> Tracer:
    """Build one checked tracer and attach its reproducibility identity card.

    Parameters
    ----------
    name
        Tracer name such as ``"cfc11"``, ``"3H"``, or an installed external
        name.
    directory
        Optional parent directory containing ``<name>/<name>.yaml``. When
        omitted, use the location selected by the catalogue.
    acknowledge_nonqualified
        Suppress the explicit warning for a definition whose metadata says it
        is not recommended for groundwater-age inference. This flag records
        caller acknowledgement only; it does not change the calculation.
    sampling
        Optional recharge-history policy. ``"linear"`` is the modern default;
        ``"left_cell"`` reproduces TracerLPM's historical constant cells.
    outside_oldest
        Optional policy before the oldest history knot. ``"zero"`` is the
        modern finite-history default; ``"extend_oldest"`` continues the
        oldest value for historical TracerLPM compatibility.
    """
    if directory is not None:
        root = resolve_tracer_data_directory(name, directory)
        tracer = Tracer(
            root,
            name,
            sampling=sampling,
            outside_oldest=outside_oldest,
        )
        tracer._attach_provenance(
            _provenance_for(
                tracer,
                root,
                origin="explicit-directory",
                resolved=None,
            )
        )
        return _warn_if_nonqualified(
            tracer,
            acknowledge_nonqualified=acknowledge_nonqualified,
        )

    resolved = get_tracer_definition(name)
    root = Path(resolved.definition.data_directory)
    tracer = Tracer(
        root,
        name,
        sampling=sampling,
        outside_oldest=outside_oldest,
    )
    tracer._attach_provenance(
        _provenance_for(
            tracer,
            root,
            origin="built-in" if resolved.entry_point_target is None else "plugin",
            resolved=resolved,
        )
    )
    return _warn_if_nonqualified(
        tracer,
        acknowledge_nonqualified=acknowledge_nonqualified,
    )


def _warn_if_nonqualified(
    tracer: Tracer,
    *,
    acknowledge_nonqualified: bool,
) -> Tracer:
    """Keep explicit access while making non-qualified use unmistakable."""
    if (
        tracer.qualification is not None
        and not tracer.is_recommended_for_age_inference
        and not acknowledge_nonqualified
    ):
        warnings.warn(
            f"Tracer {tracer.name!r} has qualification="
            f"{tracer.qualification!r} and is not recommended for age "
            "inference. It remains available for reproducibility and explicit "
            "experimental use. Pass acknowledge_nonqualified=True only after "
            "reviewing its scientific_scope and documentation.",
            UserWarning,
            stacklevel=2,
        )
    return tracer


def describe_tracer_provenance(
    name: str,
    directory: str | Path | None = None,
    *,
    sampling: ChronicleSampling | None = None,
    outside_oldest: ChronicleOldestPolicy | None = None,
) -> TracerProvenance:
    """Return the identity card that normal construction would attach.

    The tracer is constructed so the returned information describes the files
    and normalized scientific settings that are genuinely usable, not merely a
    directory advertisement.
    """
    provenance = build_tracer(
        name,
        directory,
        acknowledge_nonqualified=True,
        sampling=sampling,
        outside_oldest=outside_oldest,
    ).provenance
    if provenance is None:  # pragma: no cover - factory invariant
        raise RuntimeError("Tracer provenance was not attached")
    return provenance


__all__ = [
    "build_tracer",
    "describe_tracer_provenance",
    "list_available_tracers",
    "resolve_tracer_data_directory",
]
