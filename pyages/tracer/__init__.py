# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1
# This file exposes tracer classes, validation errors, and the lightweight
# interfaces used by convolution and calibration modules.
# It provides stable public imports for both data-backed environmental tracers
# and simple in-memory tracers used in tests or analytical examples.

"""Environmental tracer configuration and forward-model interfaces."""

from pyages.tracer.extensions import (
    TRACER_ENTRY_POINT_GROUP,
    TRACER_PLUGIN_API_VERSION,
    TracerDefinition,
    TracerProvenance,
)
from pyages.tracer.factory import (
    build_tracer,
    describe_tracer_provenance,
    list_available_tracers,
    resolve_tracer_data_directory,
)
from pyages.tracer.tracer_root import Tracer, TracerScientificSignature

__all__ = [
    "TRACER_ENTRY_POINT_GROUP",
    "TRACER_PLUGIN_API_VERSION",
    "Tracer",
    "TracerDefinition",
    "TracerProvenance",
    "TracerScientificSignature",
    "build_tracer",
    "describe_tracer_provenance",
    "list_available_tracers",
    "resolve_tracer_data_directory",
]
