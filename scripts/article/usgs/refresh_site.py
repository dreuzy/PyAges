# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Refresh the USGS reader pages from the checked-in frozen catalogue."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from scripts.article.usgs.build_case_catalog import refresh_existing_catalog


def main() -> None:
    """Regenerate the checked-in USGS reader artifacts."""
    parser = argparse.ArgumentParser(
        description=(
            "Regenerate aggregate figures and Markdown without executing a model, "
            "optimizer, or sampler."
        )
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("docs/studies/usgs-tracerlpm"),
    )
    arguments = parser.parse_args()
    report = refresh_existing_catalog(arguments.output)
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
