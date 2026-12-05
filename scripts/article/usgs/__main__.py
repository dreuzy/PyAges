# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Stable command line for the portable USGS article campaign."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="python -m scripts.article.usgs")
    commands = parser.add_subparsers(dest="command", required=True)

    prepare = commands.add_parser("prepare", help="materialize deterministic inputs")
    prepare.add_argument("--campaign", type=Path, required=True)
    prepare.add_argument("--source-archive", type=Path)
    prepare.add_argument("--workbook", type=Path)
    prepare.add_argument(
        "--skip-forward-validation",
        action="store_true",
        help="build the UZ overlay without the 348 forward checks (not publication-ready)",
    )

    run = commands.add_parser("run", help="run or resume direct/MCMC cases")
    run.add_argument("--campaign", type=Path, required=True)
    run.add_argument("--stage", choices=("direct", "mcmc", "all"), default="all")
    run.add_argument(
        "--workers", type=int, default=max(1, min(os.cpu_count() or 1, 12))
    )
    run.add_argument("--shard", help="one-based I/N case partition")
    run.add_argument("--case-file", type=Path)
    run.add_argument("--max-cases", type=int, help="test-only registry prefix")
    run.add_argument(
        "--smoke", action="store_true", help="one forward evaluation, no MCMC"
    )

    assemble = commands.add_parser("assemble", help="merge independent result shards")
    assemble.add_argument("--campaign", type=Path, required=True)
    assemble.add_argument("--results", type=Path, action="append", default=[])

    validate = commands.add_parser("validate", help="check campaign contracts")
    validate.add_argument("--campaign", type=Path, required=True)
    validate.add_argument(
        "--level",
        choices=("prepared", "completed", "publication"),
        default="prepared",
    )
    return parser


def main() -> None:
    """Dispatch the portable USGS campaign subcommands."""
    arguments = _parser().parse_args()
    if arguments.command == "prepare":
        from .common import semantic_tree_manifest, write_json
        from .prepare import DEFAULT_ARCHIVE, DEFAULT_WORKBOOK, prepare_campaign
        from .uz import build_overlay
        from .validate import validate_campaign

        prepare_campaign(
            arguments.campaign,
            source_archive=arguments.source_archive or DEFAULT_ARCHIVE,
            workbook_path=arguments.workbook or DEFAULT_WORKBOOK,
        )
        policy = build_overlay(
            arguments.campaign,
            validate_forward=not arguments.skip_forward_validation,
        )
        write_json(
            arguments.campaign / "prepared_inputs_manifest.json",
            semantic_tree_manifest(arguments.campaign / "inputs"),
            canonical=True,
        )
        report = validate_campaign(arguments.campaign, level="prepared")
        output = {"counts": report["counts"], "uz": policy, "status": report["status"]}
        print(json.dumps(output, ensure_ascii=False))
        if report["status"] != "passed":
            raise SystemExit(1)
        return

    if arguments.command == "run":
        from .run import configure, execute

        keys = configure(
            arguments.campaign,
            workers=arguments.workers,
            shard=arguments.shard,
            case_file=arguments.case_file,
            max_cases=arguments.max_cases,
        )
        execute(stage=arguments.stage, smoke=arguments.smoke)
        print(json.dumps({"selected_cases": len(keys), "stage": arguments.stage}))
        return

    if arguments.command == "assemble":
        from .assemble import assemble_results

        contract = assemble_results(arguments.campaign, arguments.results)
        print(json.dumps(contract["counts"], ensure_ascii=False))
        return

    from .validate import validate_campaign

    report = validate_campaign(arguments.campaign, level=arguments.level)
    print(
        json.dumps(
            {"status": report["status"], "errors": report["errors"]}, ensure_ascii=False
        )
    )
    if report["status"] != "passed":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
