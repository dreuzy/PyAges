# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Multi-distribution qualification of continuous LPM integration regimes."""

from .catalog import CaseSpec, build_case_catalog
from .config import ExperimentConfig

__all__ = ["CaseSpec", "ExperimentConfig", "build_case_catalog"]
