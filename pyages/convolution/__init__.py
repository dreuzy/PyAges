# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1
# This file is the stable import surface for tracer/LPM convolution. It keeps
# callers independent of the internal split between grid preparation,
# integration, strategy dispatch, and batch formatting.

"""Predict tracer concentrations from groundwater-age distributions.

Use :class:`Convolution` for one tracer at one observation date and
:class:`ConvolutionTracers` for an ordered set of tracer/date pairs. Both take
an LPM whose probability distribution describes water ages in years and return
concentrations in the tracer's unit.

The remaining public names expose numerical controls and inspection results.
Most calculations only need ``Convolution`` or ``ConvolutionTracers``;
``PreparedTracerGrid`` and ``ConvolutionDiagnostics`` are useful when checking
resolution, represented probability mass, or cache reuse.
"""

from pyages.convolution.continuous_integration import ConvolutionDiagnostics
from pyages.convolution.convolution import Convolution
from pyages.convolution.errors import ConvolutionError
from pyages.convolution.legacy_tracerlpm import (
    LegacyTracerLpmCellResult,
    LegacyTracerLpmDmResult,
    convolve_legacy_tracerlpm_cells,
    convolve_legacy_tracerlpm_dm,
)
from pyages.convolution.multi_tracer import ConvolutionTracers
from pyages.convolution.settings import (
    DEFAULT_CONVOLUTION_SETTINGS,
    ConvolutionSettings,
)
from pyages.convolution.tracer_grid import PreparedTracerGrid

__all__ = [
    "Convolution",
    "ConvolutionDiagnostics",
    "ConvolutionError",
    "ConvolutionSettings",
    "ConvolutionTracers",
    "DEFAULT_CONVOLUTION_SETTINGS",
    "PreparedTracerGrid",
    "LegacyTracerLpmDmResult",
    "LegacyTracerLpmCellResult",
    "convolve_legacy_tracerlpm_cells",
    "convolve_legacy_tracerlpm_dm",
]
