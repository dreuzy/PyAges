# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1
# This file defines the two failure categories used while constructing tracers.

"""Tell configuration mistakes apart from missing or unusable tracer data.

``TracerConfigError`` reports a definition that was read successfully but asks
for an unsupported tracer type, option, unit, or decay configuration.
``TracerDataError`` reports failures to find or parse configuration and
chronicle files, as well as non-numeric, non-finite, or otherwise unusable
recharge histories.

Keeping these categories separate lets callers explain whether the user should
correct the YAML definition or inspect the underlying files and measurements.

For example, an unsupported decay option is a :class:`TracerConfigError`. A
missing ``recharge.csv`` file or a non-numeric concentration column is a
:class:`TracerDataError`.
"""


class TracerConfigError(Exception):
    """The YAML was readable but contains an invalid scientific choice."""


class TracerDataError(Exception):
    """A required file or a value in the recharge history cannot be used."""
