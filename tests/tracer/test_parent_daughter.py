# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Scientific contracts for a radioactive parent and its stable daughter."""

from __future__ import annotations

import numpy as np
import pytest

from pyages.convolution import ConvolutionTracers
from pyages.convolution.tracer_grid import evaluate_tracer_response
from pyages.lpm import build_lpm
from pyages.tracer import build_tracer
from pyages.tracer.parent_daughter import (
    ParentStableDaughterTracer,
    build_parent_stable_daughter_tracers,
    build_tritium_helium_tracers,
    parent_stable_daughter_response,
)
from pyages.tracer.protocols import (
    CalibrationTracerProtocol,
    ConvolutionTracerProtocol,
)
from pyages.tracer.response_scale import uniform_response_scale
from pyages.tracer.simple_tracers import DecayTracer, SyntheticTracer


def _constant_input(value: float = 8.0) -> SyntheticTracer:
    return SyntheticTracer(
        name="radioactive_input",
        unit="TU",
        datemin=1700.0,
        datemax=2100.0,
        concentration_fn=lambda date, age: (
            value * np.ones_like(np.asarray(age), dtype=float)
        ),
    )


def test_parent_stable_daughter_response_conserves_initial_amount() -> None:
    initial = np.asarray([8.0, 8.0, 8.0])
    ages = np.asarray([0.0, 12.32, 24.64])

    parent, daughter = parent_stable_daughter_response(initial, ages, 12.32)

    assert parent == pytest.approx([8.0, 4.0, 2.0])
    assert daughter == pytest.approx([0.0, 4.0, 6.0])
    np.testing.assert_allclose(parent + daughter, initial, rtol=0.0, atol=1e-14)


def test_pair_members_share_input_dates_and_satisfy_convolution_protocol() -> None:
    source = _constant_input()
    parent, daughter = build_parent_stable_daughter_tracers(
        source,
        12.32,
        parent_name="3H",
        daughter_name="3He_trit",
        daughter_unit="TU_equivalent",
    )

    assert isinstance(parent, ConvolutionTracerProtocol)
    assert isinstance(daughter, ConvolutionTracerProtocol)
    assert parent.input_tracer is daughter.input_tracer is source
    assert parent.datemin == daughter.datemin == 1700.0
    assert parent.datemax == daughter.datemax == 2100.0
    assert parent.unit == "TU"
    assert daughter.unit == "TU_equivalent"


def test_tritium_helium_builder_uses_explicit_names_and_units() -> None:
    parent, daughter = build_tritium_helium_tracers(
        _constant_input(),
        half_life=12.32,
    )

    assert (parent.name, parent.unit) == ("3H", "TU")
    assert (daughter.name, daughter.unit) == ("3He_trit", "TU_equivalent")
    assert parent.get_concentration(2000.0, 12.32) == pytest.approx(4.0)
    assert daughter.get_concentration(2000.0, 12.32) == pytest.approx(4.0)


def test_convolution_passes_recharge_dates_to_shared_input() -> None:
    source = SyntheticTracer(
        name="dated_input",
        unit="TU",
        datemin=1990.0,
        datemax=2010.0,
        concentration_fn=lambda date, age: np.asarray(date, dtype=float) - 1990.0,
    )
    daughter = ParentStableDaughterTracer(
        source,
        10.0,
        "daughter",
        name="daughter",
    )
    ages = np.asarray([0.0, 5.0, 10.0])

    values = evaluate_tracer_response(daughter, 2010.0, ages)
    expected_initial = np.asarray([20.0, 15.0, 10.0])
    expected = expected_initial * (1.0 - np.exp(-np.log(2.0) * ages / 10.0))

    assert values == pytest.approx(expected)


@pytest.mark.parametrize("lpm_name", ["dirac", "exp", "uniform", "gamma"])
def test_complete_lpm_convolution_conserves_parent_plus_stable_daughter(
    lpm_name: str,
) -> None:
    parent, daughter = build_parent_stable_daughter_tracers(
        _constant_input(8.0),
        12.32,
        daughter_unit="TU_equivalent",
    )
    tracers = ConvolutionTracers.from_tracers(
        [parent, daughter],
        date=2010.0,
    )

    parent_result, daughter_result = tracers.convolve(build_lpm(lpm_name))

    # Parent and daughter are integrated on separate adaptive grids.  Their
    # sum therefore conserves the input to the accuracy of the default
    # convolution settings, rather than to machine precision.
    assert parent_result + daughter_result == pytest.approx(8.0, rel=5e-5)


@pytest.mark.parametrize(
    ("initial", "age", "message"),
    [
        (-1.0, 1.0, "non-negative"),
        (1.0, -1.0, "non-negative"),
        (np.nan, 1.0, "finite"),
        (1.0, np.inf, "finite"),
    ],
)
def test_parent_stable_daughter_response_rejects_nonphysical_values(
    initial: float,
    age: float,
    message: str,
) -> None:
    with pytest.raises(ValueError, match=message):
        parent_stable_daughter_response(initial, age, 12.32)


def test_parent_daughter_component_is_explicit() -> None:
    with pytest.raises(ValueError, match="component"):
        ParentStableDaughterTracer(  # type: ignore[arg-type]
            _constant_input(), 12.32, "other"
        )


def test_tritium_builder_reuses_data_backed_source_half_life() -> None:
    source = build_tracer("3H")

    parent, daughter = build_tritium_helium_tracers(source)

    assert source.decay_half_life == pytest.approx(12.32)
    assert parent.half_life == pytest.approx(source.decay_half_life)
    assert daughter.half_life == pytest.approx(source.decay_half_life)
    assert isinstance(parent, CalibrationTracerProtocol)
    assert isinstance(daughter, CalibrationTracerProtocol)


def test_tritium_builder_rejects_half_life_that_disagrees_with_source() -> None:
    source = build_tracer("3H")

    with pytest.raises(ValueError, match="does not match"):
        build_tritium_helium_tracers(source, half_life=10.0)


def test_coupled_signature_records_source_component_and_half_life() -> None:
    source = build_tracer("3H")
    parent, daughter = build_tritium_helium_tracers(source)

    parent_signature = parent.scientific_signature()
    daughter_signature = daughter.scientific_signature()

    assert parent_signature.component == "parent"
    assert daughter_signature.component == "daughter"
    assert (
        parent_signature.input_scientific_sha256 == source.scientific_signature().sha256
    )
    assert (
        daughter_signature.input_scientific_sha256
        == parent_signature.input_scientific_sha256
    )
    assert parent_signature.sha256 != daughter_signature.sha256


def test_formula_input_requires_explicit_half_life_and_signature_for_calibration() -> (
    None
):
    source = _constant_input()

    with pytest.raises(ValueError, match="half_life is required"):
        build_tritium_helium_tracers(source)

    parent, _ = build_tritium_helium_tracers(source, half_life=12.32)
    with pytest.raises(TypeError, match="scientific_signature"):
        parent.scientific_signature()


def test_equivalent_formula_tracers_share_one_response_scale_definition() -> None:
    synthetic = SyntheticTracer(
        name="formula_decay",
        datemin=1900.0,
        datemax=2100.0,
        concentration_fn=lambda date, age: 100.0 * np.exp(-np.asarray(age) / 20.0),
    )
    analytical = DecayTracer(
        name="analytical_decay",
        initial_concentration=100.0,
        half_life=20.0 * np.log(2.0),
        datemin=1900.0,
        datemax=2100.0,
    )

    expected = uniform_response_scale(synthetic, 2010.0)
    assert uniform_response_scale(analytical, 2010.0) == pytest.approx(expected)
    assert synthetic.mean_value(2010.0) == pytest.approx(expected)
    assert analytical.mean_value(2010.0) == pytest.approx(expected)
