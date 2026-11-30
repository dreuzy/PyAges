# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1
# This file translates two familiar descriptions of radioactive decay into the
# single decay rate used by tracer calculations.

"""Express radioactive decay in the common form used by every tracer.

A radioactive tracer decreases according to::

    remaining concentration = initial concentration * exp(-beta * time)

``beta`` is the decay rate. When time is expressed in years, its unit is
inverse years. A larger beta means faster disappearance.

The same decay can be described in two other ways:

* the *half-life* is the time after which half the initial amount remains;
* the *mean lifetime* is the inverse of the decay rate.

PyAges accepts either description in a tracer YAML file and converts it to
``beta``:

* ``beta = ln(2) / half_life``;
* ``beta = 1 / mean_lifetime``.

The YAML must not provide both values because two inconsistent descriptions
would make the scientific calculation ambiguous. A tracer without either field
is treated as having no radioactive decay.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

import numpy as np


def rate_from_half_life(half_life: float) -> float:
    """Convert a strictly positive half-life to the decay rate ``beta``.

    The returned rate uses the inverse of the half-life's time unit. For
    example, a half-life given in years produces a rate in inverse years.
    """
    if isinstance(half_life, bool):
        raise ValueError("half-life must be numeric, not boolean")
    value = float(half_life)
    if not np.isfinite(value) or value <= 0:
        raise ValueError(f"half-life must be finite and positive, got {value}")
    return float(np.log(2.0) / value)


def half_life_from_rate(decay_rate: float) -> float:
    """Convert a strictly positive decay rate to its equivalent half-life.

    This is the inverse of :func:`rate_from_half_life`.  It is useful when a
    tracer configuration has already been normalized to the single decay-rate
    form used internally, but another calculation needs to report or reuse the
    familiar half-life.
    """
    if isinstance(decay_rate, bool):
        raise ValueError("decay rate must be numeric, not boolean")
    value = float(decay_rate)
    if not np.isfinite(value) or value <= 0:
        raise ValueError(f"decay rate must be finite and positive, got {value}")
    return float(np.log(2.0) / value)


def rate_from_mean_lifetime(mean_lifetime: float) -> float:
    """Convert a strictly positive mean lifetime to ``beta = 1 / lifetime``."""
    if isinstance(mean_lifetime, bool):
        raise ValueError("mean lifetime must be numeric, not boolean")
    value = float(mean_lifetime)
    if not np.isfinite(value) or value <= 0:
        raise ValueError(f"mean lifetime must be finite and positive, got {value}")
    return 1.0 / value


def rate_from_config(config: Mapping[str, Any]) -> float | None:
    """Read the optional decay description from a parsed tracer YAML section.

    The function returns one decay rate when either ``half_life`` or
    ``decay_mean_lifetime`` is present. It returns ``None`` when the tracer is
    stable. Supplying both fields raises an error rather than choosing one.
    """
    has_half_life = "half_life" in config
    has_mean_lifetime = "decay_mean_lifetime" in config
    if has_half_life and has_mean_lifetime:
        raise ValueError("Specify only half_life or decay_mean_lifetime, not both")
    if has_half_life:
        return rate_from_half_life(config["half_life"])
    if has_mean_lifetime:
        return rate_from_mean_lifetime(config["decay_mean_lifetime"])
    return None
