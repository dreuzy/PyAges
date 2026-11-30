# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

from __future__ import annotations

import pandas as pd
import pytest

from validation.tracerlpm.benchmark.scripts.analyze_objective_campaign import (
    _holm_adjust,
    _paired_test,
)


def test_paired_test_counts_wins_ties_and_keeps_direction() -> None:
    frame = pd.DataFrame(
        {
            "l1": [1.0, 3.0, 2.0, 4.0],
            "l2": [2.0, 2.0, 2.0, 1.0],
        }
    )
    result = _paired_test(frame, "l1", "l2")
    assert result["l1_lower_error"] == 1
    assert result["l2_lower_error"] == 2
    assert result["tie"] == 1
    assert result["median_l1_minus_l2"] == pytest.approx(0.5)


def test_holm_adjustment_is_monotone_and_bounded() -> None:
    adjusted = _holm_adjust({"a": 0.001, "b": 0.03, "c": 0.04})
    assert adjusted["a"] == pytest.approx(0.003)
    assert adjusted["b"] == pytest.approx(0.06)
    assert adjusted["c"] == pytest.approx(0.06)
    assert all(0.0 <= value <= 1.0 for value in adjusted.values())
