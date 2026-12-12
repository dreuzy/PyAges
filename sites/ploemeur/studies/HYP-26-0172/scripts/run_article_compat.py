# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Run the localized article-compatible Ploemeur CFC calculations."""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

from .study_common import REPO_ROOT, RESULTS_ROOT

MODULE_ROOT = "sites.ploemeur.studies.HYP-26-0172"
DEFAULT_OUTPUT = RESULTS_ROOT / "article_compat"


def campaign_commands(
    *, phase: str, output: Path, workers: int
) -> list[tuple[str, list[str]]]:
    """Return ordered commands while keeping every output below one root."""

    shifted = output / "shifted_exponential"
    inverse_gaussian = output / "inverse_gaussian"
    shifted_summary = shifted / "ploemeur_shiftedexp_final_summary.csv"
    shifted_command = [
        sys.executable,
        "-m",
        "scripts.article.run_ploemeur_shifted_exponential_final",
        "all",
        "--output",
        str(shifted),
        "--workers",
        str(workers),
    ]
    ig_command = [
        sys.executable,
        "-m",
        "scripts.article.run_ploemeur_targeted_ig_reproduction",
        "--stage",
        "all",
        "--output",
        str(inverse_gaussian),
        "--shifted-summary",
        str(shifted_summary),
    ]
    resume_ig_command = list(ig_command)
    resume_ig_command[4] = "resume"
    validate_command = [
        sys.executable,
        "-m",
        f"{MODULE_ROOT}.scripts.validate_article_proximity",
        "--campaign-root",
        str(output),
    ]
    if phase == "shifted":
        return [("shifted-exponential campaign", shifted_command)]
    if phase == "ig":
        return [("inverse-Gaussian campaign", ig_command)]
    if phase == "validate":
        return [("article-proximity validation", validate_command)]
    if phase == "resume":
        return [
            ("inverse-Gaussian campaign resume", resume_ig_command),
            ("article-proximity validation", validate_command),
        ]
    if phase in {"all", "plan"}:
        return [
            ("shifted-exponential campaign", shifted_command),
            ("inverse-Gaussian campaign", ig_command),
            ("article-proximity validation", validate_command),
        ]
    raise ValueError(f"Unsupported phase: {phase}")


def run_campaign(*, phase: str, output: Path, workers: int) -> int:
    """Execute a fresh or resumed campaign and stop at the first failure."""

    if phase == "all" and output.exists() and any(output.iterdir()):
        raise FileExistsError(
            f"Campaign root is not empty: {output}; use --phase resume or a new root"
        )
    if phase == "resume":
        shifted_summary = (
            output
            / "shifted_exponential"
            / "ploemeur_shiftedexp_final_summary.csv"
        )
        if not shifted_summary.is_file():
            raise FileNotFoundError(
                "Cannot resume IG before the shifted-exponential summary exists: "
                f"{shifted_summary}"
            )
    for label, command in campaign_commands(
        phase=phase, output=output, workers=workers
    ):
        print(f"\n=== {label} ===", flush=True)
        result = subprocess.run(command, cwd=REPO_ROOT, check=False)
        if result.returncode:
            print(
                f"HYP-26-0172 article-compatible campaign stopped during {label} "
                f"(return code {result.returncode}).",
                file=sys.stderr,
            )
            return result.returncode
    return 0


def main(argv: list[str] | None = None) -> int:
    """Plan, run, resume, or validate the article-compatible campaign."""

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--phase",
        choices=("plan", "shifted", "ig", "validate", "all", "resume"),
        default="plan",
    )
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--workers", type=int, default=2)
    args = parser.parse_args(argv)
    if not 1 <= args.workers <= 5:
        parser.error("--workers must be between 1 and 5")
    output = args.output.resolve()
    commands = campaign_commands(
        phase=args.phase, output=output, workers=args.workers
    )
    if args.phase == "plan":
        for label, command in commands:
            print(f"{label}: {' '.join(command)}")
        return 0
    try:
        return run_campaign(phase=args.phase, output=output, workers=args.workers)
    except (FileExistsError, FileNotFoundError) as error:
        parser.exit(2, f"article-compatible campaign error: {error}\n")


if __name__ == "__main__":
    raise SystemExit(main())
