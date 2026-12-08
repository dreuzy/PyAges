# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

from __future__ import annotations

import json
import os
import zipfile
from pathlib import Path

import pytest

from scripts.article.usgs.common import semantic_tree_manifest, write_json
from scripts.article.usgs.prepare import (
    DEFAULT_ARCHIVE,
    DEFAULT_WORKBOOK,
    prepare_campaign,
)
from scripts.article.usgs.sources import (
    EXPECTED_MEMBERS,
    TRACERLPM_WORKBOOK_SHA256,
    USGS_ARCHIVE_SHA256,
    extract_and_audit,
    verify_sources,
)
from scripts.article.usgs.uz import build_overlay
from scripts.article.usgs.validate import validate_campaign


def test_authoritative_sources_have_frozen_hashes_and_inventory(tmp_path: Path) -> None:
    verify_sources(DEFAULT_ARCHIVE, DEFAULT_WORKBOOK)
    with zipfile.ZipFile(DEFAULT_ARCHIVE) as archive:
        assert tuple(sorted(archive.namelist())) == tuple(sorted(EXPECTED_MEMBERS))

    audit = extract_and_audit(DEFAULT_ARCHIVE, DEFAULT_WORKBOOK, tmp_path / "tables")
    assert audit["source_archive"]["sha256"] == USGS_ARCHIVE_SHA256
    assert audit["tracerlpm_workbook"]["sha256"] == TRACERLPM_WORKBOOK_SHA256
    table4 = next(
        row for row in audit["tables"] if row["file"] == "Table_4_LPM_ModOut.txt"
    )
    assert table4["data_row_count"] == 1282
    assert table4["column_count"] == 181


@pytest.mark.extensive
def test_full_prepare_population_and_uz_golden(tmp_path: Path) -> None:
    campaign = tmp_path / "usgs"
    plan = prepare_campaign(campaign)
    assert plan["counts"] == {
        "source_rows": 1282,
        "distinct_cases_after_multi_date_grouping": 1279,
        "included_cases": 1138,
        "blocked_cases": 141,
        "unique_histories": 164,
    }
    # Prepared CSV and text files retain the host line-ending convention. Keep
    # an exact golden for each supported convention rather than allowing an
    # arbitrary tree digest or making the Linux CI reject the Windows golden.
    expected_manifest = {
        "nt": {
            "semantic_sha256": "9E4C82D194DC9A6F4267B603955CE2C4504A5570BDEC09BB904D6920EB98CAF1",
            "file_count": 3906,
            "size_bytes": 87052041,
        },
        "posix": {
            "semantic_sha256": "11C0C0148769286CF03D55B058D847A13D96D7B506EB53763C29F72DDC270557",
            "file_count": 3906,
            "size_bytes": 86980683,
        },
    }
    assert plan["base_inputs_manifest"] == expected_manifest[os.name]
    policy = build_overlay(campaign, validate_forward=False)
    assert policy["positive_uz_cases"] == 116
    assert policy["modified_observations"] == 332
    assert policy["final_offset_years"] == 0.25
    write_json(
        campaign / "prepared_inputs_manifest.json",
        semantic_tree_manifest(campaign / "inputs"),
        canonical=True,
    )
    report = validate_campaign(campaign, write_report=False)
    assert report["status"] == "passed", json.dumps(report["errors"], indent=2)
