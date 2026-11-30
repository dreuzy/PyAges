# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1
# This is the entrance to the PyAges Python package. It deliberately exposes
# only the version number; scientific tools are imported from their dedicated
# subpackages.

"""Define what becomes available after a simple ``import pyages``.

Concrete example::

    import pyages

    print(pyages.__version__)

Only ``__version__`` is made available at this level. Constructing an LPM,
running a calibration, or drawing a figure requires an explicit import from the
corresponding subpackage, for example::

    from pyages.lpm import build_lpm

Keeping this entrance small has two practical benefits: ``import pyages`` stays
quick, and importing the package alone does not initialize scientific or
plotting code.

Reading the other files at this level
-------------------------------------
Files beginning with an underscore are internal helpers shared by several
subpackages:

* ``_version.py`` contains the single release number;
* ``_scalar_conversion.py`` converts one-value library results to ordinary
  Python types;
* ``_unit_contract.py`` checks concentration-unit labels;
* ``_extension_catalog.py`` supports the LPM and tracer catalogues;
* ``_plotting.py`` supplies common low-level figure operations.

``qualification.py`` is different: it runs a complete artificial recovery
experiment across model construction, tracer calculation, and calibration.
"""

from pyages._version import __version__

__all__ = ["__version__"]
