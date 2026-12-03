# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1
# This file contains the one PyAges version number reused everywhere.

"""Keep one release number for all PyAges outputs.

The command line, result descriptions, extension catalogues, and
``pyages.__version__`` must all report the same value. They therefore import
``__version__`` from this small file instead of keeping separate copies.

For example, a result produced by this revision records version ``1.1.0rc2``. This
file only states the version; it does not inspect the installed package or
calculate a version from Git history.
"""

__version__ = "1.1.0rc2"
