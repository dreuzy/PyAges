# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1
# This file defines the tracer tools that users and external packages may import
# without depending on internal file locations.

"""Public entrance to environmental tracer construction.

The most common use is::

    from pyages.tracer import build_tracer

    cfc11 = build_tracer("cfc11")
    concentration = cfc11.get_concentration(date=1990.0, time=20.0)

Here ``date`` is the recharge date and ``time`` is the elapsed travel time. The
example therefore asks for the CFC-11 concentration carried in 2010 by water
recharged in 1990.

Reading path
------------
For a pedagogical reading of the internal code:

1. ``simple_tracers.py`` shows the idea without external files;
2. ``protocols.py`` lists what convolution needs from a tracer;
3. ``decay.py`` and ``config.py`` interpret the scientific settings;
4. ``parent_daughter.py`` explains coupled tracers such as tritium/helium-3;
5. ``tracer_from_data.py`` builds a tracer from YAML and recharge data;
6. ``registry.py`` and ``factory.py`` find and construct named tracers.

The names exported below form the stable public access point. Other module
locations may change as the package is reorganized.
"""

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
from pyages.tracer.parent_daughter import (
    ParentStableDaughterComponent,
    ParentStableDaughterScientificSignature,
    ParentStableDaughterTracer,
    build_parent_stable_daughter_tracers,
    build_tritium_helium_tracers,
    parent_stable_daughter_response,
)
from pyages.tracer.response_scale import uniform_response_scale
from pyages.tracer.tracer_from_data import Tracer, TracerScientificSignature

__all__ = [
    "TRACER_ENTRY_POINT_GROUP",
    "TRACER_PLUGIN_API_VERSION",
    "ParentStableDaughterComponent",
    "ParentStableDaughterScientificSignature",
    "ParentStableDaughterTracer",
    "Tracer",
    "TracerDefinition",
    "TracerProvenance",
    "TracerScientificSignature",
    "build_parent_stable_daughter_tracers",
    "build_tracer",
    "build_tritium_helium_tracers",
    "describe_tracer_provenance",
    "list_available_tracers",
    "parent_stable_daughter_response",
    "resolve_tracer_data_directory",
    "uniform_response_scale",
]
