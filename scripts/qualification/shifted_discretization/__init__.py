# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Implementation package for the shifted-exponential discretization study.

The study varies the scale ``mu`` and minimum age ``shift`` of an
``exp_shifted`` age distribution.  It compares the production PyAges
CDF--partial-first-moment convolution with an independent adaptive reference
and with regular-grid composite Simpson rules.  Besides accuracy, it measures
residual regularity, grid-phase sensitivity, preparation cost, repeated
evaluation cost, and the prepared calibration hot path.

Responsibilities are deliberately separated: :mod:`config` defines the
protocol, :mod:`numerics` contains independent equations, :mod:`cases` builds
the accuracy tables, :mod:`timing` measures cost and Simpson convergence,
:mod:`plotting` renders figures, :mod:`reporting` writes the French synthesis,
and :mod:`evidence` records hashes and runtime provenance.  The data flow and
table contracts are documented in the adjacent ``README.md``.

This package is an implementation detail.  Existing callers should continue
to import or execute
``scripts.qualification.benchmark_shifted_exponential_discretization``, which
is the stable compatibility facade and owns the end-to-end orchestration.
Importing this package does not run the benchmark or create files.
"""
