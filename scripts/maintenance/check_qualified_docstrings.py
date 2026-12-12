# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Enforce docstrings on the library and qualified reproducibility code.

The complete installed package is checked.  The project does not require
exhaustive API prose in every historical script, but it does require it in the
maintained helpers that define scientific evidence, diagnostics, or published
figures.  The explicit non-package paths extend that stricter surface without
turning one-off archival scripts into supported interfaces.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
QUALIFIED_PATHS = (
    "pyages",
    "scripts/common/provenance.py",
    "scripts/common/reporting.py",
    "scripts/article/reproduce_article.py",
    "scripts/article/postprocess_shifted_exponential_geometry.py",
    "scripts/article/usgs",
    "scripts/qualification/_archive_contract.py",
    "scripts/qualification/_archive_evidence.py",
    "scripts/qualification/_archive_verification.py",
    "scripts/qualification/build_ci_multichain_archive.py",
    "scripts/qualification/build_multichain_archive.py",
    "scripts/qualification/benchmark_lpm_integration_regimes.py",
    "scripts/qualification/lpm_integration_regimes",
    "scripts/release",
    "examples/natural/ploemeur_temporal/article_reproduction/diagnostics.py",
    "examples/natural/holten/holten_four_bin_plots.py",
    "sites/ploemeur/studies/HYP-26-0172/postprocessing/build_products.py",
    "sites/ploemeur/studies/HYP-26-0172/postprocessing/product_extraction.py",
    "sites/ploemeur/studies/HYP-26-0172/postprocessing/summary_figures.py",
    "sites/ploemeur/studies/HYP-26-0172/scripts/run_matrix.py",
    "sites/ploemeur/workflows/single_run.py",
)


def main() -> int:
    """Run Ruff's pydocstyle rules on the progressively qualified paths."""
    completed = subprocess.run(
        [sys.executable, "-m", "ruff", "check", "--select", "D", *QUALIFIED_PATHS],
        cwd=ROOT,
        check=False,
    )
    return completed.returncode


if __name__ == "__main__":
    raise SystemExit(main())
