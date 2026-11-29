# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# SPDX-License-Identifier: CECILL-2.1

"""Installed-boundary smoke test for the external tracer example."""

import numpy as np

from pyages.tracer import build_tracer


def test_example_tracer_builds_and_responds() -> None:
    tracer = build_tracer("example_tracer")
    response = tracer.get_concentration(
        np.asarray([1990.0, 2010.0]),
        np.asarray([0.0, 0.0]),
    )

    assert tracer.provenance is not None
    assert tracer.provenance.origin == "plugin"
    assert tracer.unit == "pptv"
    np.testing.assert_allclose(response, np.asarray([1.0, 0.8]))
