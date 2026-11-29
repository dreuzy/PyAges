# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Tests for descriptive single-chain statistics shared by reports."""

import numpy as np
import pytest

from scripts.common.mcmc_descriptive import (
    autocorrelation_and_integrated_time,
    summarize_draws,
)


def test_autocorrelation_is_unbiased_and_limited_to_requested_lag() -> None:
    values = np.array([1.0, 2.0, 4.0, 3.0, 5.0])

    autocorrelation, integrated_time = autocorrelation_and_integrated_time(
        values,
        max_lag=2,
    )

    centered = values - values.mean()
    expected = np.array(
        [
            np.dot(centered[: len(values) - lag], centered[lag:]) / (len(values) - lag)
            for lag in range(3)
        ]
    )
    expected /= expected[0]
    assert autocorrelation == pytest.approx(expected)
    assert integrated_time >= 1.0


def test_constant_chain_has_neutral_descriptive_autocorrelation() -> None:
    autocorrelation, integrated_time = autocorrelation_and_integrated_time(
        np.ones(5),
        max_lag=10,
    )

    assert autocorrelation.tolist() == [1.0]
    assert integrated_time == 1.0


def test_summarize_draws_exposes_article_quantiles() -> None:
    summary = summarize_draws(np.arange(1.0, 9.0))

    assert set(summary) == {
        "mean",
        "median",
        "sd",
        "q025",
        "q10",
        "q25",
        "q75",
        "q90",
        "q975",
    }
    assert summary["median"] == pytest.approx(4.5)
