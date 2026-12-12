# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import pytest

from scripts.article.usgs.assemble import assemble_results
from scripts.article.usgs.run import (
    archive_objective_reconciled,
    configure,
    direct_starts,
    write_run_documents,
)


def _registry(root: Path) -> list[str]:
    keys = [f"case-{number:04d}" for number in range(1138)]
    pd.DataFrame(
        {
            "candidate_key": keys,
            "campaign_status": ["included_full_campaign"] * len(keys),
            "study_area": ["area"] * len(keys),
            "lpm_name": ["EM"] * len(keys),
        }
    ).to_csv(root / "case_registry.csv", index=False)
    return keys


def test_runner_selection_is_stable_shardable_and_filterable(tmp_path: Path) -> None:
    keys = _registry(tmp_path)
    selected = configure(tmp_path, workers=2, shard="2/4")
    assert selected == tuple(keys[1::4])

    case_file = tmp_path / "selected.txt"
    case_file.write_text(f"{keys[2]}\n{keys[9]}\n", encoding="utf-8")
    selected = configure(tmp_path, workers=1, case_file=case_file)
    assert selected == (keys[2], keys[9])

    with pytest.raises(ValueError, match="shard"):
        configure(tmp_path, workers=1, shard="0/3")

    (tmp_path / "prepared_inputs_manifest.json").write_text(
        json.dumps({"semantic_sha256": "golden"}), encoding="utf-8"
    )
    configure(tmp_path, workers=3, shard="1/4")
    write_run_documents(status="running", stage="all")
    contract = json.loads((tmp_path / "run_contract.json").read_text(encoding="utf-8"))
    execution = json.loads(
        (tmp_path / "run_execution.json").read_text(encoding="utf-8")
    )
    assert "execution" not in contract
    assert "workers" not in contract["protocol"]
    assert execution["workers"] == 3
    assert execution["status"] == "running"


def test_six_direct_starts_are_deterministic() -> None:
    ranges = {"mean_age": [1.0, 101.0], "model_parameter_1": [0.1, 0.9]}
    published = {"mean_age": 30.0, "model_parameter_1": 0.4}
    first = direct_starts(list(ranges), ranges, published)
    assert first == direct_starts(list(ranges), ranges, published)
    assert len(first) == 6
    assert first[0] == published
    assert all(
        low <= row[name] <= high
        for row in first
        for name, (low, high) in ranges.items()
    )


def test_archive_objective_reconciliation_uses_campaign_tolerance() -> None:
    assert archive_objective_reconciled(0.1, 0.1001005)
    assert archive_objective_reconciled(10.0, 10.0010005)
    assert not archive_objective_reconciled(0.1, 0.100102)
    assert not archive_objective_reconciled(10.0, 10.001002)


def test_assembler_copies_results_and_refuses_divergence(tmp_path: Path) -> None:
    campaign = tmp_path / "campaign"
    campaign.mkdir()
    keys = _registry(campaign)
    shard = tmp_path / "shard"
    prepared = {"schema_version": 1, "files": [], "semantic_sha256": "golden"}
    (campaign / "prepared_inputs_manifest.json").write_text(
        json.dumps(prepared), encoding="utf-8"
    )
    shard.mkdir()
    (shard / "prepared_inputs_manifest.json").write_text(
        json.dumps(prepared), encoding="utf-8"
    )
    direct = shard / "results" / keys[0] / "direct"
    direct.mkdir(parents=True)
    (direct / "result.json").write_text(
        json.dumps({"candidate_key": keys[0], "status": "success"}),
        encoding="utf-8",
    )
    contract = assemble_results(campaign, [shard])
    assert contract["counts"]["direct_successes"] == 1
    assert (campaign / "results" / keys[0] / "direct" / "result.json").is_file()

    (direct / "result.json").write_text("{}", encoding="utf-8")
    with pytest.raises(RuntimeError, match="divergent duplicate"):
        assemble_results(campaign, [shard])
