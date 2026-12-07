# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1
# pyright: reportArgumentType=false

"""Assemble independently executed USGS shards into one campaign root."""

from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path
from typing import Any, Iterable

import pandas as pd

from .common import execution_metadata, semantic_tree_manifest, sha256_file, write_json


def _included_keys(campaign: Path) -> list[str]:
    registry = pd.read_csv(campaign / "case_registry.csv", dtype=str).fillna("")
    included = registry[registry["campaign_status"].eq("included_full_campaign")]
    keys = included["candidate_key"].astype(str).tolist()
    if len(keys) != 1138 or len(set(keys)) != 1138:
        raise RuntimeError(f"expected 1138 unique included cases, got {len(keys)}")
    return keys


def _content_signature(root: Path) -> dict[str, str]:
    return {
        path.relative_to(root).as_posix(): sha256_file(path)
        for path in sorted(item for item in root.rglob("*") if item.is_file())
    }


def _copy_identical_or_new(source: Path, target: Path) -> str:
    if not target.exists():
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(source, target)
        return "copied"
    if not target.is_dir() or _content_signature(source) != _content_signature(target):
        raise RuntimeError(f"divergent duplicate result for {target.name}")
    return "identical_duplicate"


def _result_root(path: Path) -> Path:
    path = path.resolve()
    return path / "results" if (path / "results").is_dir() else path


def _prepared_semantic(campaign: Path) -> str:
    path = campaign / "prepared_inputs_manifest.json"
    if not path.is_file():
        raise RuntimeError(f"result shard lacks prepared input contract: {path}")
    payload = json.loads(path.read_text(encoding="utf-8"))
    value = str(payload.get("semantic_sha256", ""))
    if not value:
        raise RuntimeError(f"invalid prepared input contract: {path}")
    return value


def assemble_results(  # noqa: C901
    campaign: Path, result_roots: Iterable[Path]
) -> dict[str, Any]:
    """Merge result shards, refusing every divergent duplicate case."""
    campaign = campaign.resolve()
    keys = _included_keys(campaign)
    allowed = set(keys)
    destination = campaign / "results"
    destination.mkdir(parents=True, exist_ok=True)
    target_inputs = _prepared_semantic(campaign)
    inputs = [_result_root(path) for path in result_roots]
    if not inputs:
        inputs = [destination]

    inventory: list[dict[str, object]] = []
    seen_sources: list[dict[str, object]] = []
    for source_number, root in enumerate(inputs, start=1):
        if not root.is_dir():
            raise FileNotFoundError(root)
        source_campaign = root.parent if root.name == "results" else None
        if (
            source_campaign is None
            or _prepared_semantic(source_campaign) != target_inputs
        ):
            raise RuntimeError(
                f"result source {source_number} was not generated from the target inputs"
            )
        source_manifest = semantic_tree_manifest(root)
        seen_sources.append(
            {
                "source_number": source_number,
                "semantic_sha256": source_manifest["semantic_sha256"],
                "file_count": len(source_manifest["files"]),
            }
        )
        for source_case in sorted(item for item in root.iterdir() if item.is_dir()):
            key = source_case.name
            if key not in allowed:
                raise RuntimeError(
                    f"unexpected result case {key!r} in source {source_number}"
                )
            if source_case.resolve() == (destination / key).resolve():
                disposition = "already_in_campaign"
            else:
                disposition = _copy_identical_or_new(source_case, destination / key)
            inventory.append(
                {
                    "candidate_key": key,
                    "source_number": source_number,
                    "disposition": disposition,
                    "case_semantic_sha256": semantic_tree_manifest(source_case)[
                        "semantic_sha256"
                    ],
                }
            )

        failure_root = source_campaign / "failures"
        if failure_root.is_dir():
            for source_failure in sorted(failure_root.glob("*.json")):
                target = campaign / "failures" / source_failure.name
                if target.is_file() and sha256_file(target) != sha256_file(
                    source_failure
                ):
                    raise RuntimeError(
                        f"divergent duplicate failure {source_failure.name}"
                    )
                if not target.exists():
                    target.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(source_failure, target)

    rows: list[dict[str, object]] = []
    for key in keys:
        root = destination / key
        pilot = len(list((root / "pilot" / "chains").glob("chain_*.json")))
        production = len(list((root / "production" / "chains").glob("chain_*.json")))
        rows.append(
            {
                "candidate_key": key,
                "direct_success": (root / "direct" / "result.json").is_file(),
                "mcmc_success": (root / "analysis" / "result.json").is_file(),
                "pilot_chains": pilot,
                "production_chains": production,
                "direct_failure": (
                    campaign / "failures" / f"{key}__direct.json"
                ).is_file(),
                "mcmc_failure": (campaign / "failures" / f"{key}__mcmc.json").is_file(),
            }
        )
    summary = pd.DataFrame(rows)
    assembled = campaign / "assembled"
    assembled.mkdir(parents=True, exist_ok=True)
    summary.to_csv(assembled / "case_inventory.csv", index=False)
    pd.DataFrame(inventory).to_csv(assembled / "source_inventory.csv", index=False)
    counts = {
        "expected_cases": len(keys),
        "result_case_directories": int(
            sum((destination / key).is_dir() for key in keys)
        ),
        "direct_successes": int(summary["direct_success"].sum()),
        "direct_failures": int(summary["direct_failure"].sum()),
        "mcmc_successes": int(summary["mcmc_success"].sum()),
        "mcmc_failures": int(summary["mcmc_failure"].sum()),
        "completed_pilot_chains": int(summary["pilot_chains"].sum()),
        "completed_production_chains": int(summary["production_chains"].sum()),
    }
    contract = {
        "schema_version": 1,
        "campaign_kind": "pyages-article-usgs-relative-l1",
        "input_shards": seen_sources,
        "counts": counts,
        "results_manifest": semantic_tree_manifest(destination),
    }
    write_json(assembled / "assembly_contract.json", contract, canonical=True)
    write_json(assembled / "assembly_execution.json", execution_metadata())
    return contract


def main() -> None:
    """Assemble completed USGS shards from command-line inputs."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--campaign", type=Path, required=True)
    parser.add_argument("--results", type=Path, action="append", default=[])
    arguments = parser.parse_args()
    contract = assemble_results(arguments.campaign, arguments.results)
    print(json.dumps(contract["counts"], ensure_ascii=False))


if __name__ == "__main__":
    main()
