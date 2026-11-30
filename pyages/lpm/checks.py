# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Perform a quick health check on a built-in or externally installed LPM.

The command checks practical questions that should hold for every implementation:

* Can the model and its parameter sheet be loaded together?
* Are its starting and middle-range parameters accepted?
* Are probabilities finite, non-negative, ordered, and consistent?
* Does the declared convolution method have the information it requires?
* For a continuous or composite model, does convolution reproduce simple known
  cases?

Passing is necessary but does not prove that a new LPM is scientifically
appropriate. Hydrogeological interpretation, identifiability, broad parameter
coverage, and comparison with independent references require dedicated studies.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Any, Callable, Literal, cast

import numpy as np

from pyages.convolution.continuous_integration import convolve_prepared_grid
from pyages.convolution.convolution import Convolution
from pyages.convolution.settings import DEFAULT_CONVOLUTION_SETTINGS
from pyages.convolution.tracer_grid import PreparedTracerGrid
from pyages.lpm.core.convolution_strategy import ConvolutionStrategy
from pyages.lpm.factory import build_lpm
from pyages.tracer.simple_tracers import SyntheticTracer

if TYPE_CHECKING:
    from pyages.lpm.core.lpm_base import LpmBase

type CheckLevel = Literal["OK", "WARNING", "FAIL"]


@dataclass(frozen=True, slots=True)
class LpmCheckFinding:
    """Record the outcome of one health-check question.

    Parameters
    ----------
    level : {"OK", "WARNING", "FAIL"}
        Severity used by the CLI and by :attr:`LpmCheckReport.failed`.
    check : str
        Stable, human-readable check identifier such as ``"parameters"`` or
        ``"probability-1"``.
    message : str
        Successful detail, advisory explanation, or caught failure diagnostic.
    """

    level: CheckLevel
    check: str
    message: str


@dataclass(frozen=True, slots=True)
class LpmCheckReport:
    """Collect the complete quick health check for one named model.

    A report is returned even when model construction fails. In that case its
    sole finding is a ``FAIL`` named ``construction``. Later independent checks
    are accumulated instead of stopping at the first numerical failure, which
    gives plugin authors a more useful diagnostic pass.
    """

    model_name: str
    findings: tuple[LpmCheckFinding, ...]

    @property
    def failed(self) -> bool:
        """Return whether at least one mandatory check failed.

        Warnings do not make the report fail; CLI callers use this value to
        choose their process exit status after all checks have been collected.
        """
        return any(finding.level == "FAIL" for finding in self.findings)

    @property
    def warnings(self) -> int:
        """Count advisory or non-applicable findings in the completed report.

        The count excludes hard failures and successes, allowing callers to
        display warnings separately without reimplementing severity filtering.
        """
        return sum(finding.level == "WARNING" for finding in self.findings)


def _array_result(value: object, shape: tuple[int, ...], name: str) -> np.ndarray:
    """Check that one answer has one finite value per requested input age.

    If 100 ages are supplied, the model must return 100 aligned answers rather
    than one value or a differently shaped table.
    """
    result = np.asarray(value, dtype=float)
    if result.shape != shape:
        raise ValueError(f"{name} returned shape {result.shape}, expected {shape}")
    if not np.all(np.isfinite(result)):
        raise ValueError(f"{name} returned non-finite values")
    return result


def _representative_parameter_sets(model: LpmBase) -> tuple[np.ndarray, ...]:
    """Choose two simple, reproducible parameter cases for the quick check.

    The YAML starting values are always used. The center of every calibration
    range is also used when it gives a different case. This is useful coverage,
    not an exhaustive exploration of the model.
    """
    initial = np.asarray(model.param_init(), dtype=float)
    ranges = tuple(model.get_calibration_ranges().values())
    midpoint = np.asarray([(low + high) / 2.0 for low, high in ranges], dtype=float)
    candidates = [initial]
    if not np.array_equal(initial, midpoint):
        candidates.append(midpoint)
    return tuple(candidates)


def _probability_grid(model: LpmBase) -> tuple[np.ndarray, np.ndarray]:
    """Choose ages that cover the central distribution and most of its old tail.

    The grid includes the 10th, 50th, 90th, 99th, and 99.9th percentiles plus
    regularly spaced ages. This catches many obvious probability errors while
    keeping the check fast.
    """
    probabilities = np.asarray([0.1, 0.5, 0.9, 0.99, 0.999], dtype=float)
    quantiles = _array_result(
        model.cdf_inv(probabilities),
        probabilities.shape,
        "cdf_inv",
    )
    if np.any(quantiles < 0.0) or np.any(np.diff(quantiles) < -1.0e-10):
        raise ValueError("cdf_inv must return non-negative, nondecreasing ages")
    upper = max(float(quantiles[-1]), float(model.mean() + 8.0 * model.std()), 1.0)
    ages = np.unique(
        np.concatenate((np.asarray([0.0]), np.linspace(0.0, upper, 257), quantiles))
    )
    return ages, quantiles


def _check_probability_contract(model: LpmBase) -> None:
    """Check the elementary probability facts expected from every LPM.

    Mean age and spread must be finite and non-negative. Density cannot be
    negative. The fraction of water younger than an age must stay between zero
    and one and cannot decrease as age increases. Finally, asking for a
    percentile and evaluating the CDF at that age must give consistent answers.
    """
    mean = float(model.mean())
    std = float(model.std())
    if not np.isfinite(mean) or mean < 0.0:
        raise ValueError(f"mean must be finite and non-negative, got {mean}")
    if not np.isfinite(std) or std < 0.0:
        raise ValueError(f"std must be finite and non-negative, got {std}")

    ages, quantiles = _probability_grid(model)
    cdf = _array_result(model.cdf(ages), ages.shape, "cdf")
    pdf = _array_result(model.pdf(ages), ages.shape, "pdf")
    tolerance = 1.0e-10
    if np.any(cdf < -tolerance) or np.any(cdf > 1.0 + tolerance):
        raise ValueError("cdf returned values outside [0, 1]")
    if np.any(np.diff(cdf) < -tolerance):
        raise ValueError("cdf is not nondecreasing")
    if np.any(pdf < -tolerance):
        raise ValueError("pdf returned negative values")
    if float(cdf[-1]) < 0.99:
        raise ValueError(f"cdf reaches only {cdf[-1]:.6g} on its 0.999 quantile grid")

    quantile_cdf = _array_result(model.cdf(quantiles), quantiles.shape, "cdf")
    if np.any(quantile_cdf + 1.0e-8 < np.asarray([0.1, 0.5, 0.9, 0.99, 0.999])):
        raise ValueError("cdf_inv is inconsistent with cdf")


def _affine_grid(
    edges: np.ndarray, intercept: float, slope: float
) -> PreparedTracerGrid:
    """Create a simple test history equal to intercept plus slope times age.

    A zero slope gives a constant tracer history; any other slope gives a
    straight line. The expected age-averaged result can be calculated exactly
    from the water fraction and its age-weighted fraction. These two cases
    therefore test the real continuous calculation without field data.
    """
    midpoints = 0.5 * (edges[:-1] + edges[1:])
    return PreparedTracerGrid(
        date=0.0,
        edges=edges,
        k_left=intercept + slope * edges[:-1],
        k_mid=intercept + slope * midpoints,
        k_right=intercept + slope * edges[1:],
    )


def _check_continuous_convolution(model: LpmBase) -> None:
    """Compare continuous convolution with two cases whose answers are known.

    A constant tracer history should remain constant after age averaging. A
    tracer history changing linearly with age has an answer determined by water
    fraction and mean age. Reproducing both cases checks the link between the
    LPM and the real convolution engine without needing field data.
    """
    upper_quantile = _array_result(model.cdf_inv(0.999), (), "cdf_inv")
    upper = max(float(upper_quantile.item()), 1.0)
    edges = np.linspace(0.0, upper, 9)
    cdf, moment = model.cdf_and_partial_first_moment(edges)
    cdf_array = _array_result(cdf, edges.shape, "cdf_and_partial_first_moment CDF")
    moment_array = _array_result(
        moment,
        edges.shape,
        "cdf_and_partial_first_moment moment",
    )
    if np.any(np.diff(moment_array) < -1.0e-10):
        raise ValueError("partial first moment is not nondecreasing")
    direct_cdf = _array_result(model.cdf(edges), edges.shape, "cdf")
    if not np.allclose(cdf_array, direct_cdf, rtol=1.0e-10, atol=1.0e-12):
        raise ValueError("moment provider CDF differs from cdf")

    mass = float(cdf_array[-1] - cdf_array[0])
    raw_moment = float(moment_array[-1] - moment_array[0])
    for intercept, slope, label in ((3.0, 0.0, "constant"), (2.0, 0.5, "affine")):
        result, diagnostics = convolve_prepared_grid(
            _affine_grid(edges, intercept, slope),
            model.cdf_and_partial_first_moment,
            model.name,
            DEFAULT_CONVOLUTION_SETTINGS,
        )
        expected = intercept * mass + slope * raw_moment
        if not np.isclose(result, expected, rtol=1.0e-11, atol=1.0e-11):
            raise ValueError(
                f"{label} tracer convolution returned {result}, expected {expected}"
            )
        if not np.isclose(diagnostics.window_mass, mass, atol=1.0e-12):
            raise ValueError(f"{label} tracer convolution reports the wrong mass")


def _check_mixture_convolution(model: LpmBase) -> str:
    """Check production convolution against explicit weighted child results."""
    provider = getattr(model, "weighted_components", None)
    if not callable(provider):
        raise ValueError("MIXTURE strategy is missing weighted_components")
    components = tuple(cast(Any, provider)())
    for intercept, slope, label in ((3.0, 0.0, "constant"), (2.0, 0.01, "affine")):
        tracer = SyntheticTracer(
            datemin=0.0,
            datemax=200.0,
            concentration_fn=lambda _date, age, a=intercept, b=slope: (
                a + b * np.asarray(age)
            ),
        )
        mixture_convolution = Convolution(tracer, date=200.0)
        result = mixture_convolution.convolve(model)
        expected = sum(
            float(weight) * Convolution(tracer, date=200.0).convolve(component)
            for weight, component in components
        )
        if not np.isclose(result, expected, rtol=1.0e-11, atol=1.0e-11):
            raise ValueError(
                f"{label} mixture convolution returned {result}, expected {expected}"
            )
        if not np.isclose(
            mixture_convolution.window_mass(model),
            sum(
                float(weight) * Convolution(tracer, date=200.0).window_mass(component)
                for weight, component in components
            ),
            rtol=1.0e-12,
            atol=1.0e-12,
        ):
            raise ValueError(f"{label} mixture convolution reports the wrong mass")
    return "weighted component linearity"


def _check_strategy_contract(model: LpmBase) -> str:
    """Check that the model supplies what its chosen convolution route needs.

    For example, a model that spreads ages continuously must provide cumulative
    water fractions, whereas a one-age Dirac model must provide that exact age.
    Checking the required methods here produces a clear error before a real
    tracer calculation starts. This quick check tests numerical results only
    for continuous models; the other calculation routes have their own tests.
    """
    strategy = model.convolution_strategy
    requirements: dict[ConvolutionStrategy, tuple[str, ...]] = {
        ConvolutionStrategy.CONTINUOUS: ("cdf_and_partial_first_moment",),
        ConvolutionStrategy.DIRAC: ("get_dirac_time",),
        ConvolutionStrategy.DIRAC_DOUBLE: ("get_dirac_double_time",),
        ConvolutionStrategy.MIXED_DIRAC_CONTINUOUS: (
            "get_dirac_time",
            "continuous_cdf_and_partial_first_moment",
        ),
        ConvolutionStrategy.PIECEWISE_UNIFORM: (
            "bin_edges",
            "fractions",
        ),
        ConvolutionStrategy.MIXTURE: ("weighted_components",),
    }
    if strategy not in requirements:
        raise ValueError(f"unsupported convolution strategy {strategy!r}")
    missing = [
        name
        for name in requirements[strategy]
        if not callable(getattr(model, name, None))
    ]
    if missing:
        raise ValueError(f"{strategy.name} strategy is missing methods {missing}")
    return strategy.name


def _append_check(
    findings: list[LpmCheckFinding],
    check_name: str,
    operation: Callable[[], str | None],
) -> None:
    """Run one check, record its result, and continue with the other questions.

    Exceptions are converted to failure messages so other independent checks
    can continue. This broad catch is intentional at the diagnostic boundary;
    normal model construction and numerical APIs still raise their exceptions.
    """
    try:
        detail = operation()
    except Exception as exc:
        findings.append(LpmCheckFinding("FAIL", check_name, str(exc)))
    else:
        findings.append(LpmCheckFinding("OK", check_name, detail or "passed"))


def _check_parameter_sets(model: LpmBase) -> str:
    """Confirm representative vectors satisfy operational and mathematical bounds.

    Here a vector simply means the ordered list of parameter values. The return
    message gives the number of different lists checked; otherwise
    ``ValueError`` includes the first invalid one.
    """
    parameter_sets = _representative_parameter_sets(model)
    for values in parameter_sets:
        if not model.param_within_calibration_range_array(values):
            raise ValueError(f"parameter vector outside calibration ranges: {values}")
        if not model.param_within_domain_array(values):
            raise ValueError(f"parameter vector outside mathematical domains: {values}")
    return f"{len(parameter_sets)} deterministic parameter set(s)"


def _append_model_checks(
    model: LpmBase,
    findings: list[LpmCheckFinding],
) -> None:
    """Append origin, parameter, probability, and tracer-calculation checks.

    Probability behavior is evaluated for every representative parameter set.
    Continuous models additionally use the production integration engine;
    other strategies receive an explicit non-applicable warning rather than a
    misleading success.
    """
    if model.provenance is None:
        findings.append(LpmCheckFinding("FAIL", "provenance", "missing provenance"))
    else:
        provider = (
            f"{model.provenance.provider_distribution} "
            f"{model.provenance.provider_version}"
        )
        findings.append(LpmCheckFinding("OK", "provenance", provider))

    _append_check(findings, "parameters", lambda: _check_parameter_sets(model))
    _append_check(findings, "strategy", lambda: _check_strategy_contract(model))

    for index, values in enumerate(_representative_parameter_sets(model), start=1):

        def probability_check(values=values, index=index) -> str:
            """Check one saved parameter list against basic probability rules.

            The default arguments retain this iteration's values. Without them,
            every deferred check could accidentally use only the final list.
            """
            model.set_param_from_array(values)
            _check_probability_contract(model)
            return f"parameter set {index}"

        _append_check(findings, f"probability-{index}", probability_check)

    if model.convolution_strategy == ConvolutionStrategy.CONTINUOUS:
        _append_check(
            findings,
            "constant-and-affine-convolution",
            lambda: _check_continuous_convolution(model),
        )
    elif model.convolution_strategy == ConvolutionStrategy.MIXTURE:
        _append_check(
            findings,
            "component-linearity-convolution",
            lambda: _check_mixture_convolution(model),
        )
    else:
        findings.append(
            LpmCheckFinding(
                "WARNING",
                "constant-and-affine-convolution",
                f"not applicable to {model.convolution_strategy.name}",
            )
        )


def check_lpm(
    model_name: str,
    directory_lpm: str | Path | None = None,
) -> LpmCheckReport:
    """Run the quick, reproducible health check for one advertised LPM.

    Parameters
    ----------
    model_name : str
        Single accepted built-in or installed external model name.
    directory_lpm : str, pathlib.Path, or None
        Optional parameter-root override containing
        ``<model_name>/params.yaml``. When omitted, use the data supplied with
        the selected model package.

    Returns
    -------
    LpmCheckReport
        Construction and later findings. Expected add-on, parameter-sheet, or
        numerical failures appear in the report rather than being raised.

    Notes
    -----
    The checker applies PyAges's common numerical rules to the YAML starting
    values and to the middle of each search interval. It is deliberately quick
    and always uses the same test values. It does not prove that probabilities
    sum to one for every possible parameter set, that the model is suitable for
    a hydrogeological setting, that observations can distinguish its
    parameters, or that it agrees with independent scientific references.
    Those questions require tests designed specifically for the model.
    """
    findings: list[LpmCheckFinding] = []

    try:
        model = build_lpm(model_name, directory_lpm=directory_lpm)
    except Exception as exc:
        return LpmCheckReport(
            model_name,
            (LpmCheckFinding("FAIL", "construction", str(exc)),),
        )
    findings.append(
        LpmCheckFinding(
            "OK",
            "construction",
            f"{type(model).__module__}.{type(model).__qualname__}",
        )
    )

    _append_model_checks(model, findings)
    return LpmCheckReport(model_name, tuple(findings))


__all__ = ["LpmCheckFinding", "LpmCheckReport", "check_lpm"]
