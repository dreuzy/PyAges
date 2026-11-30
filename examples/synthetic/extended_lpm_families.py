# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Inspect the four extended continuous transit-time distributions."""

# ruff: noqa: E402 -- support direct execution from a source checkout.

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from pyages.lpm import build_lpm

MODEL_NAMES = (
    "beta_bounded",
    "generalized_gamma",
    "lomax_truncated",
    "shapefree_smooth",
)


def main() -> None:
    """Print initialized parameters and a few interpretable age summaries."""
    for name in MODEL_NAMES:
        model = build_lpm(name)
        model.load_initial_parameters()
        median = float(np.asarray(model.cdf_inv(0.5), dtype=float))
        print(
            f"{name:20s} "
            f"parameters={model.p} "
            f"mean={model.mean():.6g} yr "
            f"std={model.std():.6g} yr "
            f"median={median:.6g} yr"
        )


if __name__ == "__main__":
    main()
