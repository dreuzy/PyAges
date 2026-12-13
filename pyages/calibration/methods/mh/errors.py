# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1
# This file names the diagnostic failures reported by multi-chain MH runs.

"""Define errors for unsuccessful MH diagnostics and proposal evaluation.

Diagnostic errors distinguish failed thresholds from unavailable statistics.
Proposal evaluation errors report exhaustion of the configured recovery
budget for convolution failures.
"""

from __future__ import annotations


class MHConvergenceError(RuntimeError):
    """The chains failed a diagnostic threshold required for posterior output."""


class MHDiagnosticsUnavailableError(RuntimeError):
    """The retained draws could not produce finite convergence diagnostics."""


class MHProposalEvaluationError(RuntimeError):
    """The configured budget for failed proposal evaluations was exhausted."""


class TemperedFallbackUnavailableError(ImportError):
    """The optional pyPESTO backend required by the fallback is unavailable."""


__all__ = [
    "MHConvergenceError",
    "MHDiagnosticsUnavailableError",
    "MHProposalEvaluationError",
    "TemperedFallbackUnavailableError",
]
