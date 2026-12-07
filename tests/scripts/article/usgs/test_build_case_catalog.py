# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Contracts for the reader-facing USGS--TracerLPM case catalogue."""

from __future__ import annotations

import pandas as pd
import pytest

from scripts.article.usgs.build_case_catalog import (
    _index_markdown,
    _public_unavailable_ledger,
)


def test_public_unavailable_ledger_drops_machine_local_case_paths() -> None:
    source = pd.DataFrame(
        {
            "candidate_key": ["CASE-1"],
            "causal_label": ["Documented exclusion"],
            "case_json": [r"C:\pyages-runs\campaign\cases\CASE-1\case.json"],
        }
    )

    public = _public_unavailable_ledger(source)

    assert list(public.columns) == ["candidate_key", "causal_label"]
    assert public.to_dict(orient="records") == [
        {"candidate_key": "CASE-1", "causal_label": "Documented exclusion"}
    ]


@pytest.mark.parametrize(
    "path",
    [
        r"C:\private\unexpected.json",
        "/home/researcher/private/unexpected.json",
        "/Users/researcher/private/unexpected.json",
    ],
)
def test_public_unavailable_ledger_rejects_other_absolute_paths(path: str) -> None:
    source = pd.DataFrame(
        {
            "candidate_key": ["CASE-1"],
            "case_json": [r"C:\private\expected-to-be-removed.json"],
            "unexpected_provenance": [path],
        }
    )

    with pytest.raises(ValueError, match="absolute local path"):
        _public_unavailable_ledger(source)


def test_catalog_index_registers_every_case_card_in_the_hidden_toctree() -> None:
    records = [
        {"candidate_key": "CASE-1", "identity": {"n_free_parameters": 1}},
        {"candidate_key": "CASE-2", "identity": {"n_free_parameters": 2}},
    ]

    index = _index_markdown(records, "2026-12-07", 0, 238)

    assert "\ncases/CASE-1\n" in index
    assert "\ncases/CASE-2\n" in index
