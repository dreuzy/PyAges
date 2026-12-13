# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Regression contracts for the tracer data distributed with PyAges."""

from __future__ import annotations

import math
from pathlib import Path

import pandas as pd
import pytest
import yaml

from pyages.tracer.decay import rate_from_half_life
from pyages.tracer.tracer_from_data import Tracer

DATA_TRACER_DIR = Path(__file__).resolve().parents[2] / "data_core" / "data_tracer"


def _tracer(name: str) -> Tracer:
    return Tracer(DATA_TRACER_DIR, name=name)


def _chronicle(name: str) -> pd.DataFrame:
    return pd.read_csv(DATA_TRACER_DIR / name / "recharge.csv", comment="#")


@pytest.mark.parametrize(
    ("name", "datemin", "datemax", "point_count"),
    [
        ("cfc11", 1940.0, 2025.0, 171),
        ("cfc12", 1940.0, 2025.0, 171),
        ("cfc113", 1940.0, 2025.0, 171),
        ("sf6", 1940.0, 2023.0, 167),
    ],
)
def test_stable_atmospheric_tracer_contract(
    name: str, datemin: float, datemax: float, point_count: int
) -> None:
    tracer = _tracer(name)
    chronicle = _chronicle(name)

    assert list(chronicle.columns) == ["date", "concentration"]
    assert len(chronicle) == point_count
    assert tracer.unit == "pptv"
    assert tracer.datemin == datemin
    assert tracer.datemax == datemax

    # No decay and no production: elapsed time leaves the input unchanged.
    initial = tracer.get_concentration(date=datemin, time=0.0)
    assert tracer.get_concentration(date=datemin, time=37.0) == pytest.approx(initial)


def test_cfc12_header_preserves_first_record() -> None:
    tracer = _tracer("cfc12")

    assert tracer.get_concentration(date=1940.0, time=0.0) == pytest.approx(0.34)


def test_tritium_distributed_metadata_and_decay() -> None:
    tracer = _tracer("3H")
    chronicle = _chronicle("3H")

    assert len(chronicle) == 106
    assert tracer.unit == "TU"
    assert tracer.datemin == 1957.5
    assert tracer.datemax == 2010.0
    assert rate_from_half_life(12.32) == pytest.approx(math.log(2.0) / 12.32)

    initial = tracer.get_concentration(date=2000.0, time=0.0)
    assert tracer.get_concentration(date=2000.0, time=12.32) == pytest.approx(
        initial / 2.0
    )
    # Outside the chronicle the input is zero; zero output therefore confirms
    # that no in-situ production term is configured.
    assert tracer.get_concentration(date=1900.0, time=100.0) == pytest.approx(0.0)


def test_argon39_distributed_metadata_and_decay() -> None:
    tracer = _tracer("39Ar")

    assert tracer.unit == "fraction_modern"
    assert tracer.get_concentration(date=2000.0, time=0.0) == pytest.approx(1.0)
    assert tracer.get_concentration(date=2000.0, time=267.0) == pytest.approx(0.5)
    assert rate_from_half_life(267.0) == pytest.approx(math.log(2.0) / 267.0)


@pytest.mark.parametrize(
    ("name", "unit", "half_life"),
    [
        ("81Kr", "fraction_modern", 229_000.0),
        ("36Cl_ideal", "fraction_initial", 301_000.0),
    ],
)
def test_ideal_old_groundwater_tracers_decay_from_normalized_recharge(
    name: str,
    unit: str,
    half_life: float,
) -> None:
    tracer = _tracer(name)

    assert tracer.unit == unit
    assert tracer.convolution_dates is None
    assert tracer.get_concentration(date=0.0, time=0.0) == pytest.approx(1.0)
    assert tracer.get_concentration(date=0.0, time=half_life) == pytest.approx(0.5)
    assert tracer.get_concentration(
        date=0.0,
        time=2.0 * half_life,
    ) == pytest.approx(0.25)


def test_ideal_old_groundwater_tracers_have_one_canonical_yaml() -> None:
    for name in ("81Kr", "36Cl_ideal"):
        yaml_files = sorted(
            path.name for path in (DATA_TRACER_DIR / name).glob("*.yaml")
        )
        assert yaml_files == [f"{name}.yaml"]


def test_carbon14_variants_have_distinct_canonical_recharge_contracts() -> None:
    generic = _tracer("14C")
    north = _tracer("14C_NH")
    south = _tracer("14C_SH")

    assert generic.unit == north.unit == south.unit == "pmC"
    assert generic.get_concentration(date=2000.0, time=0.0) == pytest.approx(100.0)
    assert north.convolution_dates is not None
    assert south.convolution_dates is not None
    assert generic.convolution_dates is None
    for tracer in (generic, north, south):
        initial = tracer.get_concentration(date=2000.0, time=0.0)
        assert tracer.get_concentration(date=2000.0, time=5730.0) == pytest.approx(
            initial / 2.0
        )


def test_every_carbon14_directory_has_one_canonical_yaml() -> None:
    for name in ("14C", "14C_NH", "14C_SH"):
        yaml_files = sorted(
            path.name for path in (DATA_TRACER_DIR / name).glob("*.yaml")
        )
        assert yaml_files == [f"{name}.yaml"]


def test_every_builtin_declares_one_qualification() -> None:
    allowed_qualifications = {
        "qualified",
        "idealized",
        "site_specific",
        "illustrative",
        "incomplete",
    }
    for directory in DATA_TRACER_DIR.iterdir():
        if not directory.is_dir():
            continue
        values = yaml.safe_load(
            (directory / f"{directory.name}.yaml").read_text(encoding="utf-8")
        )
        assert values["qualification"] in allowed_qualifications
        assert not {
            "implementation_status",
            "scientific_status",
            "recommended_for_age_inference",
        }.intersection(values)


def test_quarantined_definitions_have_explicit_numerical_contracts() -> None:
    sulfate = _tracer("SO4")
    nitrate = _tracer("NO3")
    lithium = _tracer("Li")

    assert sulfate.unit == "mg/L"
    assert sulfate.get_concentration(2000.0, 0.0) == pytest.approx(10.0)
    assert sulfate.get_concentration(1950.0, 70.0) == pytest.approx(10.0)
    assert sulfate.qualification == "illustrative"
    assert sulfate.is_recommended_for_age_inference is False

    assert nitrate.unit == "mg/L"
    assert nitrate.get_concentration(2000.0, 0.0) == pytest.approx(0.0)
    assert nitrate.get_concentration(1950.0, 70.0) == pytest.approx(0.0)
    assert nitrate.qualification == "incomplete"
    assert nitrate.is_recommended_for_age_inference is False

    assert lithium.get_concentration(2000.0, 0.0) == pytest.approx(0.0)
    assert lithium.get_concentration(1950.0, 70.0) == pytest.approx(70.0)
    assert lithium.qualification == "illustrative"
    assert lithium.is_recommended_for_age_inference is False
