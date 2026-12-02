# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Scientific and integration contracts for the generic binary LPM mixture."""

from __future__ import annotations

from pathlib import Path
from typing import cast

import numpy as np
import pytest
import yaml

from pyages.calibration import CalibrationProblem, invert_lpm
from pyages.convolution import Convolution, ConvolutionTracers
from pyages.data_io import lpm_params
from pyages.lpm import ConvolutionStrategy, build_lpm
from pyages.lpm.factory import describe_lpm_provenance
from pyages.lpm.models.mixture import MixtureLpm
from pyages.tracer.simple_tracers import SyntheticTracer
from tests.utils import paths as test_paths


def _parameter(
    name: str,
    *,
    unit: str,
    lower: float,
    upper: float,
    initial: float,
    lower_inclusive: bool = True,
) -> dict[str, object]:
    """Return one compact valid parameter declaration for custom mixtures."""
    return {
        "name": name,
        "unit": unit,
        "domain": {
            "min": lower,
            "min_inclusive": lower_inclusive,
            "max": None,
        },
        "calibration_range": [lower if lower_inclusive else max(lower, 0.1), upper],
        "init": initial,
        "step": 0.1,
    }


def _write_custom_mixture(
    root: Path,
    components: list[str],
    component_parameters: list[dict[str, object]],
) -> None:
    """Write only the composite sheet; children use their packaged sheets."""
    model_directory = root / "mixture"
    model_directory.mkdir(parents=True)
    weight = {
        "name": "weight",
        "unit": "-",
        "domain": {"min": 0.0, "max": 1.0},
        "calibration_range": [0.0, 1.0],
        "init": 0.5,
        "step": 0.05,
    }
    document = {
        "model": "mixture",
        "version": 1,
        "mixture": {"components": components},
        "parameters": [weight, *component_parameters],
    }
    (model_directory / "params.yaml").write_text(
        yaml.safe_dump(document, sort_keys=False),
        encoding="utf-8",
    )


def _default_mixture() -> MixtureLpm:
    """Build the packaged exponential/inverse-Gaussian mixture."""
    return cast(
        MixtureLpm,
        build_lpm("mixture", directory_lpm=test_paths.lpm_data_dir()),
    )


def test_default_mixture_exposes_qualified_parameters_and_provenance() -> None:
    model = _default_mixture()

    assert model.convolution_strategy is ConvolutionStrategy.MIXTURE
    assert model.get_param_names() == [
        "weight",
        "first__mu",
        "second__mu",
        "second__sigma",
    ]
    assert model.parameter_units == {
        "weight": "-",
        "first__mu": "year",
        "second__mu": "year",
        "second__sigma": "year",
    }
    assert [component.name for _weight, component in model.weighted_components()] == [
        "exp",
        "ig",
    ]
    assert model.provenance is not None
    assert [item.model_name for item in model.provenance.components] == ["exp", "ig"]

    described = describe_lpm_provenance(
        "mixture", directory_lpm=test_paths.lpm_data_dir()
    )
    assert described == model.provenance
    assert [item["model_name"] for item in described.as_dict()["components"]] == [
        "exp",
        "ig",
    ]


def test_probability_functions_and_moments_are_weighted_exactly() -> None:
    model = _default_mixture()
    model.set_param_from_array([0.25, 8.0, 20.0, 5.0])
    weighted = model.weighted_components()
    ages = np.array([0.0, 2.0, 10.0, 50.0])

    expected_pdf = sum(
        weight * np.asarray(component.pdf(ages)) for weight, component in weighted
    )
    expected_cdf = sum(
        weight * np.asarray(component.cdf(ages)) for weight, component in weighted
    )
    expected_mean = sum(weight * component.mean() for weight, component in weighted)
    expected_variance = sum(
        weight * (component.std() ** 2 + (component.mean() - expected_mean) ** 2)
        for weight, component in weighted
    )

    assert model.pdf(ages) == pytest.approx(expected_pdf)
    assert model.cdf(ages) == pytest.approx(expected_cdf)
    assert model.mean() == pytest.approx(expected_mean)
    assert model.std() == pytest.approx(np.sqrt(expected_variance))

    probabilities = np.array([0.1, 0.5, 0.9, 0.99])
    quantiles = np.asarray(model.cdf_inv(probabilities))
    assert model.cdf(quantiles) == pytest.approx(probabilities, abs=2.0e-14)


def test_parameter_assignment_synchronizes_children_and_is_atomic() -> None:
    model = _default_mixture()
    model.set_param_from_array([0.2, 4.0, 30.0, 6.0])

    weighted = model.weighted_components()
    assert weighted[0][0] == pytest.approx(0.2)
    assert weighted[0][1].p == {"mu": 4.0}
    assert weighted[1][1].p == {"mu": 30.0, "sigma": 6.0}

    before = dict(model.p)
    with pytest.raises(ValueError, match="outside the mathematical domain"):
        model.set_param_from_array([0.2, 4.0, 30.0, 0.0])
    assert model.p == before
    assert weighted[1][1].p == {"mu": 30.0, "sigma": 6.0}


@pytest.mark.parametrize("weight", [0.0, 0.3, 1.0])
def test_convolution_obeys_exact_mixture_linearity(weight: float) -> None:
    model = _default_mixture()
    model.set_param_from_array([weight, 8.0, 20.0, 5.0])
    tracer = SyntheticTracer(
        datemin=1900.0,
        concentration_fn=lambda _date, age: 2.0 + 0.01 * np.asarray(age),
    )
    mixture_convolution = Convolution(tracer, 2010.0)

    actual = mixture_convolution.convolve(model)
    expected = sum(
        component_weight * Convolution(tracer, 2010.0).convolve(component)
        for component_weight, component in model.weighted_components()
    )

    assert actual == pytest.approx(expected, rel=2.0e-13, abs=2.0e-13)
    assert mixture_convolution.diagnostics is not None
    assert mixture_convolution.diagnostics.window_mass == pytest.approx(
        mixture_convolution.window_mass(model),
        rel=2.0e-14,
        abs=2.0e-14,
    )


@pytest.mark.parametrize(
    ("weight", "standalone_name", "mixture_values", "standalone_values"),
    [
        (1.0, "exp", [1.0, 18.0, 35.0, 8.0], [18.0]),
        (0.0, "ig", [0.0, 12.0, 24.0, 6.0], [24.0, 6.0]),
    ],
    ids=["exponential-endpoint", "inverse-gaussian-endpoint"],
)
def test_endpoint_convolution_matches_independent_existing_model(
    weight: float,
    standalone_name: str,
    mixture_values: list[float],
    standalone_values: list[float],
) -> None:
    """At either endpoint, the mixture must reduce to the selected child LPM."""
    mixture = _default_mixture()
    mixture.set_param_from_array(mixture_values)
    standalone = build_lpm(
        standalone_name,
        directory_lpm=test_paths.lpm_data_dir(),
    )
    standalone.set_param_from_array(standalone_values)
    tracers = ConvolutionTracers(
        names=["cfc11", "cfc12", "sf6"],
        date=2010.0,
    )

    mixture_concentrations = (
        tracers.convolve(
            mixture,
            return_type="concentrations",
        )
        .frame["concentration"]
        .to_numpy(dtype=float)
    )
    standalone_concentrations = (
        tracers.convolve(
            standalone,
            return_type="concentrations",
        )
        .frame["concentration"]
        .to_numpy(dtype=float)
    )

    assert mixture.p["weight"] == weight
    np.testing.assert_allclose(
        mixture_concentrations,
        standalone_concentrations,
        rtol=2.0e-13,
        atol=2.0e-13,
    )


def test_mixture_can_combine_discrete_and_continuous_strategies(tmp_path: Path) -> None:
    _write_custom_mixture(
        tmp_path,
        ["dirac", "ig"],
        [
            _parameter("first__mu", unit="year", lower=0.0, upper=100.0, initial=10.0),
            _parameter(
                "second__mu",
                unit="year",
                lower=0.0,
                upper=70.0,
                initial=30.0,
                lower_inclusive=False,
            ),
            _parameter(
                "second__sigma",
                unit="year",
                lower=0.0,
                upper=70.0,
                initial=5.0,
                lower_inclusive=False,
            ),
        ],
    )
    model = cast(MixtureLpm, build_lpm("mixture", directory_lpm=tmp_path))
    model.set_param_from_array([0.3, 10.0, 30.0, 5.0])

    assert cast(float, model.cdf(9.999)) < 0.3
    assert cast(float, model.cdf(10.0)) >= 0.3
    assert model.cdf_inv(np.array([0.1, 0.3])) == pytest.approx([10.0, 10.0])

    tracer = SyntheticTracer(
        datemin=1900.0,
        concentration_fn=lambda _date, age: 5.0 + 0.02 * np.asarray(age),
    )
    convolution = Convolution(tracer, 2010.0)
    expected = sum(
        weight * Convolution(tracer, 2010.0).convolve(component)
        for weight, component in model.weighted_components()
    )
    assert convolution.convolve(model) == pytest.approx(expected, rel=2.0e-13)


def test_mixture_generalized_quantiles_are_exact_across_reversed_diracs(
    tmp_path: Path,
) -> None:
    """Quantile inversion must retain exact CDF jumps in either child order."""
    _write_custom_mixture(
        tmp_path,
        ["dirac", "dirac"],
        [
            _parameter(
                "first__mu", unit="year", lower=0.0, upper=100.0, initial=30.0
            ),
            _parameter(
                "second__mu", unit="year", lower=0.0, upper=100.0, initial=10.0
            ),
        ],
    )
    model = cast(MixtureLpm, build_lpm("mixture", directory_lpm=tmp_path))
    model.set_param_from_array([0.4, 30.0, 10.0])
    probabilities = np.array(
        [0.0, 0.1, 0.6, np.nextafter(0.6, 1.0), 0.9, 1.0]
    )

    assert model.cdf_inv(probabilities) == pytest.approx(
        [10.0, 10.0, 10.0, 30.0, 30.0, 30.0]
    )

    model.set_param_from_array([1.0, 30.0, 10.0])
    assert model.cdf_inv(np.array([0.0, 0.5, 1.0])) == pytest.approx(
        [30.0, 30.0, 30.0]
    )


def test_mixture_moments_acquire_one_component_snapshot(monkeypatch) -> None:
    """All seven summaries must share one synchronization of the children."""
    model = _default_mixture()
    original = model.weighted_components
    call_count = 0

    def counted_components():
        nonlocal call_count
        call_count += 1
        return original()

    monkeypatch.setattr(model, "weighted_components", counted_components)

    moments = model.moments()

    assert len(moments) == 7
    assert call_count == 1


def test_calibration_problem_uses_flat_mixture_parameters_and_isolated_clones() -> None:
    target = _default_mixture()
    target.load_initial_parameters()
    tracers = ConvolutionTracers(names=["cfc11", "sf6"], date=2010.0)
    observations = tracers.convolve(target, return_type="concentrations")
    observations.set_relative_errors(0.05)
    problem = CalibrationProblem(
        observations,
        "mixture",
        lpm_directory=test_paths.lpm_data_dir(),
        explore_objective=False,
        explore_reachable=False,
    ).prepare()
    assert problem.lpm is not None
    parameters = problem.lpm.param_init()
    observed = observations.frame["concentration"].to_numpy(dtype=float)
    errors = observations.frame["error"].to_numpy(dtype=float)

    objective = problem.objective_function(parameters, observed, errors)
    clone = problem.clone_prepared()
    assert clone.lpm is not None
    clone.lpm.set_param_from_array([0.25, 5.0, 30.0, 8.0])

    assert objective == pytest.approx(0.0, abs=1.0e-20)
    assert problem.lpm.get_parameters_to_array() == pytest.approx(parameters)
    assert clone.lpm.get_parameters_to_array() != pytest.approx(parameters)
    assert problem.target_signature().lpm.fixed_state_sha256 == (
        clone.target_signature().lpm.fixed_state_sha256
    )


@pytest.mark.parametrize(
    (
        "standalone_name",
        "standalone_values",
        "fixed_components",
        "expected_weight",
    ),
    [
        (
            "exp",
            [18.0],
            {"first__mu": 18.0, "second__mu": 35.0, "second__sigma": 8.0},
            1.0,
        ),
        (
            "ig",
            [24.0, 6.0],
            {"first__mu": 12.0, "second__mu": 24.0, "second__sigma": 6.0},
            0.0,
        ),
    ],
    ids=["recover-exponential", "recover-inverse-gaussian"],
)
def test_calibration_recovers_existing_model_as_mixture_endpoint(
    standalone_name: str,
    standalone_values: list[float],
    fixed_components: dict[str, float],
    expected_weight: float,
) -> None:
    """Synthetic data from an existing LPM must recover its mixture endpoint."""
    truth = build_lpm(
        standalone_name,
        directory_lpm=test_paths.lpm_data_dir(),
    )
    truth.set_param_from_array(standalone_values)
    tracers = ConvolutionTracers(
        names=["cfc11", "cfc12", "sf6"],
        date=2010.0,
    )
    observations = tracers.convolve(truth, return_type="concentrations")
    observations.set_relative_errors(0.05)
    problem = CalibrationProblem(
        observations,
        "mixture",
        lpm_directory=test_paths.lpm_data_dir(),
        fixed_parameters=fixed_components,
        explore_objective=False,
        explore_reachable=False,
    ).prepare()

    result = invert_lpm(problem, starts=[{"weight": 0.5}])

    assert result.success
    assert set(result.parameters) == {"weight"}
    assert result.parameters["weight"] == pytest.approx(expected_weight, abs=1.0e-12)
    assert dict(result.fixed_parameters) == fixed_components
    assert result.objective_value == pytest.approx(0.0, abs=1.0e-20)
    assert [record.modeled for record in result.residuals] == pytest.approx(
        observations.frame["concentration"].to_numpy(dtype=float),
        abs=1.0e-12,
    )


def test_calibration_recovers_an_interior_mixture_weight() -> None:
    """A genuine binary mixture must recover a known non-boundary weight."""
    truth = _default_mixture()
    truth.set_param_from_array([0.35, 18.0, 24.0, 6.0])
    fixed_components = {
        "first__mu": 18.0,
        "second__mu": 24.0,
        "second__sigma": 6.0,
    }
    tracers = ConvolutionTracers(
        names=["cfc11", "cfc12", "sf6"],
        date=2010.0,
    )
    observations = tracers.convolve(truth, return_type="concentrations")
    observations.set_relative_errors(0.05)
    problem = CalibrationProblem(
        observations,
        "mixture",
        lpm_directory=test_paths.lpm_data_dir(),
        fixed_parameters=fixed_components,
        explore_objective=False,
        explore_reachable=False,
    ).prepare()

    result = invert_lpm(problem, starts=[{"weight": 0.8}])

    assert result.success
    assert result.parameters == {"weight": pytest.approx(0.35, abs=1.0e-12)}
    assert result.objective_value == pytest.approx(0.0, abs=1.0e-20)


@pytest.mark.parametrize(
    ("components", "message"),
    [
        (["exp"], "exactly two"),
        (["exp", "mixture"], "nested mixtures"),
    ],
)
def test_invalid_component_specification_is_rejected(
    tmp_path: Path,
    components: list[str],
    message: str,
) -> None:
    _write_custom_mixture(
        tmp_path,
        components,
        [
            _parameter(
                "first__mu",
                unit="year",
                lower=0.0,
                upper=100.0,
                initial=10.0,
                lower_inclusive=False,
            )
        ],
    )

    with pytest.raises(lpm_params.LPMParamsError, match=message):
        build_lpm("mixture", directory_lpm=tmp_path)
