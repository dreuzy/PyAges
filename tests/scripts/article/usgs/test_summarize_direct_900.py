# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from scripts.article.usgs.summarize_direct_900 import (
    PARAMETER_BANDS,
    _latest_legacy_run,
    _metric_grade,
    _parameter_band,
    _symmetric_relative_percent,
)


def test_parameter_bands_cover_all_declared_thresholds() -> None:
    assert _parameter_band(0.01) == PARAMETER_BANDS[0]
    assert _parameter_band(0.05) == PARAMETER_BANDS[1]
    assert _parameter_band(0.10) == PARAMETER_BANDS[2]
    assert _parameter_band(0.11) == PARAMETER_BANDS[3]


def test_multimetric_grades_separate_strict_partial_and_divergent_cases() -> None:
    assert _metric_grade(0.25, 0.5, 5.0, 10.0) == "C0 — équivalence stricte"
    assert _metric_grade(0.8, 1.5, 8.0, 15.0) == "C1 — proximité acceptable"
    assert _metric_grade(0.8, 1.5, 30.0, 40.0) == "C2 — accord partiel"
    assert _metric_grade(3.0, 4.0, 30.0, 40.0) == "C3 — divergence"


def test_symmetric_relative_percent_handles_zero_denominator() -> None:
    values = _symmetric_relative_percent(
        pd.Series([0.0, 2.0]), pd.Series([0.0, 1.0])
    )
    assert values[0] == 0.0
    assert values[1] == pytest.approx(200.0 / 3.0)


def test_latest_legacy_run_is_stable_and_requires_a_candidate(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError, match="No optimized 195-case"):
        _latest_legacy_run(tmp_path)

    first = tmp_path / "deterministic_legacy_compatibility_195_optimized_001"
    second = tmp_path / "deterministic_legacy_compatibility_195_optimized_002"
    first.mkdir()
    second.mkdir()
    assert _latest_legacy_run(tmp_path) == second
