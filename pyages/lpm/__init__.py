# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1
# This file defines the public import surface for lumped-parameter models (LPMs).
# Callers can build a configured or random water-age model by its short name,
# author an external model against stable base classes, and store calibration
# rows without importing the internal registry or other core implementation.

"""Public LPM construction, extension, strategy, and sample-table contracts.

External packages should import :class:`LpmBase`, :class:`LpmScipy`,
:class:`ConvolutionStrategy`, and :class:`LpmDefinition` from this module.
Their implementation modules live below ``pyages.lpm.core``, but those private
paths are not part of the compatibility promise made to plugin authors.
"""

from pyages.lpm.core.convolution_strategy import ConvolutionStrategy
from pyages.lpm.core.lpm_base import LpmBase
from pyages.lpm.core.lpm_scipy import LpmScipy
from pyages.lpm.extensions import LpmDefinition, LpmProvenance
from pyages.lpm.factory import build_lpm, build_random_lpm, list_available_lpms
from pyages.lpm.samples import LpmSampleTable

__all__ = [
    "ConvolutionStrategy",
    "LpmBase",
    "LpmDefinition",
    "LpmProvenance",
    "LpmSampleTable",
    "LpmScipy",
    "build_lpm",
    "build_random_lpm",
    "list_available_lpms",
]
