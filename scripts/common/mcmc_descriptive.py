# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Descriptive single-chain statistics used in simulation reports."""

from __future__ import annotations

import numpy as np


def autocorrelation(values: np.ndarray, *, max_lag: int) -> np.ndarray:
    """Return the unbiased descriptive autocorrelation through ``max_lag``."""

    draws = np.asarray(values, dtype=float)
    if draws.ndim != 1:
        raise ValueError("values must be a one-dimensional chain")
    if max_lag < 0:
        raise ValueError("max_lag must be non-negative")

    centered = draws - draws.mean()
    count = len(draws)
    denominator = float(np.dot(centered, centered))
    if count < 2 or denominator == 0.0:
        return np.ones(1)

    fft_size = 1 << (2 * count - 1).bit_length()
    spectrum = np.fft.rfft(centered, n=fft_size)
    covariance = np.fft.irfft(spectrum * np.conjugate(spectrum), n=fft_size)[:count]
    covariance /= np.arange(count, 0, -1)
    result = covariance / covariance[0]
    return result[: min(max_lag, count - 1) + 1]


def autocorrelation_and_integrated_time(
    values: np.ndarray, *, max_lag: int
) -> tuple[np.ndarray, float]:
    """Return an unbiased descriptive ACF and its monotone integrated time."""

    acf = autocorrelation(values, max_lag=max_lag)

    pair_sums = []
    for start in range(1, len(acf) - 1, 2):
        pair = float(acf[start] + acf[start + 1])
        if pair <= 0.0:
            break
        pair_sums.append(pair)
    integrated_time = 1.0
    if pair_sums:
        integrated_time = max(
            1.0,
            1.0 + 2.0 * float(np.minimum.accumulate(pair_sums).sum()),
        )
    return acf, integrated_time


def summarize_draws(values: np.ndarray) -> dict[str, float]:
    """Return the shared scalar summary used by article simulation tables."""

    draws = np.asarray(values, dtype=float)
    return {
        "mean": float(np.mean(draws)),
        "median": float(np.median(draws)),
        "sd": float(np.std(draws, ddof=1)),
        "q025": float(np.quantile(draws, 0.025)),
        "q10": float(np.quantile(draws, 0.10)),
        "q25": float(np.quantile(draws, 0.25)),
        "q75": float(np.quantile(draws, 0.75)),
        "q90": float(np.quantile(draws, 0.90)),
        "q975": float(np.quantile(draws, 0.975)),
    }


__all__ = [
    "autocorrelation",
    "autocorrelation_and_integrated_time",
    "summarize_draws",
]
