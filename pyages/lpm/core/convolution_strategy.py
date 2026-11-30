# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1
# This file tells convolution whether water ages form a continuous distribution,
# one or two exact ages, a mixture, or a set of uniform age classes.

"""Tell PyAges how to combine an LPM with the historical tracer input.

Convolution asks what tracer concentration water of each age would carry, then
averages those concentrations according to the LPM. The correct calculation
depends on how the LPM distributes water ages:

* a continuous exponential distribution requires integration over many ages;
* a Dirac distribution needs only the tracer value at one exact age;
* a two-Dirac distribution needs two tracer values and their weights;
* a mixed model combines an exact age with a continuous range;
* a shape-free model combines contributions from configured age classes;
* a generic mixture delegates to each component's own calculation route.

Each LPM selects one label below. The actual calculations live in
:mod:`pyages.convolution`; this file only provides the shared vocabulary that
connects a scientific model to the appropriate calculation.
"""

from enum import Enum, auto


class ConvolutionStrategy(Enum):
    """Classify the way an LPM spreads probability across water ages.

    Attributes
    ----------
    CONTINUOUS : enum
        Water can have any age over a continuous interval. Integrate the tracer
        response over that distribution.

    DIRAC : enum
        All water has one exact age. Read the tracer response at that age.

    DIRAC_DOUBLE : enum
        Water is split between two exact ages. Combine two tracer responses
        using their mixing fractions.

    MIXED_DIRAC_CONTINUOUS : enum
        Some water has one exact age and the rest follows a continuous
        distribution. Calculate both parts and combine them.

    PIECEWISE_UNIFORM : enum
        Water is divided among age intervals and is uniform within each one.

    MIXTURE : enum
        A normalized weighted collection delegates convolution to each child
        LPM and combines the resulting concentrations.
    """

    CONTINUOUS = auto()
    DIRAC = auto()
    DIRAC_DOUBLE = auto()
    MIXED_DIRAC_CONTINUOUS = auto()
    PIECEWISE_UNIFORM = auto()
    MIXTURE = auto()
