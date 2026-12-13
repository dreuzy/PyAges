# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Launch one manuscript experiment in a fresh external result directory.

This convenience entry point is for a focused rerun.  Use
``reproduce_article`` when the complete cross-experiment publication contract,
including preflight and final validation, is required.
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def _fresh_output(case_id: str, under_robustness: bool = False) -> Path:
    """Reserve a timestamped path without reusing earlier scientific evidence."""

    stamp = datetime.now().astimezone().strftime("%Y%m%dT%H%M%S%z")
    external_root = Path(
        os.environ.get(
            "PYAGES_ARTICLE_RESULTS_DIR", ROOT.parent / "pyages-article-results"
        )
    ).resolve()
    base = external_root / (
        "robustness/reproductions" if under_robustness else "article_reproductions"
    )
    output = base / case_id / stamp
    if output.exists():
        raise FileExistsError(f"Refusing to reuse full-run directory: {output}")
    return output


def _subprocess(module: str, case_id: str) -> int:
    """Run every phase of one canonical case in its reserved directory."""

    output = _fresh_output(case_id)
    command = [sys.executable, "-m", module, "all", "--output", str(output)]
    print("Fresh full-run output:", output, flush=True)
    return subprocess.run(command, cwd=ROOT, check=False).returncode


def main() -> int:
    """Select a focused manuscript experiment from its stable case identifier."""

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "case",
        choices=(
            "s3_1_tracerlpm",
            "s3_2_shifted_exponential",
            "s4_1_holten",
            "s4_2_ploemeur",
            "holten_prior_dirichlet1",
        ),
    )
    args = parser.parse_args()
    if args.case == "s3_1_tracerlpm":
        raise SystemExit(
            "A full s3_1_tracerlpm rerun is not yet portable: execute the "
            "external TracerLPM/Excel campaign described in "
            "validation/tracerlpm/README.md, then run `python -m "
            "scripts.article.run_case postprocess s3_1_tracerlpm`."
        )
    modules = {
        "s3_2_shifted_exponential": "scripts.article.run_final_shifted_exponential",
        "s4_1_holten": "scripts.article.run_final_holten_h4",
        "s4_2_ploemeur": "scripts.article.run_ploemeur_shifted_exponential_final",
    }
    if args.case in modules:
        return _subprocess(modules[args.case], args.case)

    from scripts.article import run_holten_prior_robustness as runner

    output = _fresh_output(args.case, under_robustness=True)
    runner.OUTPUT = output
    print("Fresh full-run output:", output, flush=True)
    return runner.main()


if __name__ == "__main__":
    raise SystemExit(main())
