# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Read one dated recharge history and enforce its calculation contract.

A recharge history is deliberately simple: one ``date`` column followed by one
``concentration`` column.  Centralizing the checks here ensures that normal
tracer construction and the diagnostic command accept exactly the same files.
An invalid history therefore cannot enter a calculation merely because the
user forgot to run ``pyages check tracer`` first.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

import pyages.tracer.errors as _tracer_errors


def load_recharge_history(path: str | Path) -> pd.DataFrame:
    """Return a checked two-column recharge history.

    Dates must be finite, unique, and strictly increasing. Concentrations must
    be finite. At least two rows are required because the data-backed tracer
    interpolates between successive measurements.
    """
    history_path = Path(path)
    try:
        frame = pd.read_csv(history_path, comment="#")
    except FileNotFoundError as exc:
        raise _tracer_errors.TracerDataError(
            f"Recharge chronicle CSV file not found: {history_path}"
        ) from exc
    except (OSError, UnicodeError, pd.errors.ParserError) as exc:
        raise _tracer_errors.TracerDataError(
            f"Error reading recharge chronicle {history_path}: {exc}"
        ) from exc

    if list(frame.columns) != ["date", "concentration"]:
        raise _tracer_errors.TracerDataError(
            f"Recharge chronicle {history_path} columns must be exactly "
            "'date,concentration'"
        )
    if len(frame) < 2:
        raise _tracer_errors.TracerDataError(
            f"Recharge chronicle {history_path} requires at least two rows"
        )

    try:
        dates = frame["date"].to_numpy(dtype=float)
        concentrations = frame["concentration"].to_numpy(dtype=float)
    except (TypeError, ValueError) as exc:
        raise _tracer_errors.TracerDataError(
            f"Recharge chronicle {history_path} contains non-numeric values"
        ) from exc

    if not np.all(np.isfinite(dates)) or not np.all(np.isfinite(concentrations)):
        raise _tracer_errors.TracerDataError(
            f"Recharge chronicle {history_path} values must all be finite"
        )
    if not np.all(np.diff(dates) > 0.0):
        raise _tracer_errors.TracerDataError(
            f"Recharge chronicle {history_path} dates must be unique and "
            "strictly increasing"
        )

    # The returned frame owns normalized floating-point arrays. Later code can
    # therefore interpolate without retaining object-dtype or caller-owned data.
    return pd.DataFrame(
        {
            "date": dates.copy(),
            "concentration": concentrations.copy(),
        }
    )


__all__ = ["load_recharge_history"]
