# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Small deterministic contracts for the full tempering campaign."""

from __future__ import annotations

import pandas as pd

from scripts.qualification.run_usgs_tempered_campaign import (
    _analysis_markdown,
    build_campaign_order,
)


def _row(index: int, dimension: int) -> dict[str, object]:
    return {
        "candidate_key": f"CASE-{index:03d}",
        "n_free_parameters": dimension,
        "mcmc_priority": index,
        "mechanistic_class": ("F", "G", "I")[index % 3],
        "lpm_name": ("DM", "EPM")[index % 2],
        "input_variant": "frozen_source",
    }


def test_campaign_order_is_complete_unique_and_dimension_balanced() -> None:
    rows = []
    cursor = 0
    for dimension, count in ((1, 23), (2, 192), (3, 18)):
        rows.extend(_row(cursor + offset, dimension) for offset in range(count))
        cursor += count
    ordered = build_campaign_order(pd.DataFrame(rows))
    assert len(ordered) == 233
    assert ordered["candidate_key"].is_unique
    assert ordered["campaign_order"].tolist() == list(range(1, 234))
    assert ordered["batch"].max() == 24
    for batch in range(1, 19):
        counts = ordered.loc[
            ordered["batch"].eq(batch), "n_free_parameters"
        ].value_counts()
        assert counts.to_dict() == {2: 8, 1: 1, 3: 1}
    for batch in range(19, 24):
        counts = ordered.loc[
            ordered["batch"].eq(batch), "n_free_parameters"
        ].value_counts()
        assert counts.to_dict() == {2: 9, 1: 1}
    assert ordered.tail(3)["n_free_parameters"].tolist() == [2, 2, 2]


def _analysis_inventory(statuses: tuple[str, ...]) -> pd.DataFrame:
    """Return the minimum inventory needed by the cumulative report."""
    return pd.DataFrame(
        {
            "status": statuses,
            "qualified_usgs": [True] * len(statuses),
            "qualified_strict": [False] * len(statuses),
            "final_class": ["Q-U"] * len(statuses),
            "n_free_parameters": [2] * len(statuses),
            "initial_class": ["I"] * len(statuses),
        }
    )


def test_analysis_report_marks_a_complete_campaign_as_final() -> None:
    report = _analysis_markdown(
        _analysis_inventory(("complete", "complete")),
        "# Analyse",
    )

    assert "Campagne complète : les 2 cas scientifiques sont terminés" in report
    assert "conclusions restent provisoires" not in report


def test_analysis_report_keeps_an_incomplete_campaign_provisional() -> None:
    report = _analysis_markdown(
        _analysis_inventory(("complete", "pending")),
        "# Analyse",
    )

    assert "conclusions restent provisoires tant que les 2 cas" in report
    assert "Campagne complète" not in report
