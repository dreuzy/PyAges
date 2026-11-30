# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1
# This file converts a value already known to contain one item into an ordinary
# Python boolean, floating-point number, or integer.

"""Convert one-value results from scientific libraries to ordinary Python types.

A *scalar* is one value, such as ``3.2``, as opposed to an array containing many
values. NumPy, pandas, and other libraries sometimes return scalar-like objects
whose declared type also allows arrays. That broad declaration can confuse
static code checks even when the caller has already proved that the result
contains exactly one value.

The three small functions below make the intended conversion explicit::

    numeric_value = scalar_float(value)
    count = scalar_int(value)
    flag = scalar_bool(value)

They do not check that an array has length one. The caller must establish that
the input is truly scalar before using them. Conversion errors are deliberately
left visible rather than replaced with a guessed value.
"""

from __future__ import annotations

from typing import SupportsFloat, SupportsIndex, SupportsInt, cast


def scalar_bool(value: object) -> bool:
    """Return an ordinary boolean after the caller established one-value input."""
    return bool(cast(bool, value))


def scalar_float(value: object) -> float:
    """Return an ordinary float after the caller established one-value input."""
    convertible = cast(str | bytes | bytearray | SupportsFloat | SupportsIndex, value)
    return float(convertible)


def scalar_int(value: object) -> int:
    """Return an ordinary integer after the caller established one-value input."""
    convertible = cast(str | bytes | bytearray | SupportsInt | SupportsIndex, value)
    return int(convertible)
