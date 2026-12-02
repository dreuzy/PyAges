# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Exact summary statistics for a snapshot of a binary LPM mixture.

The public mixture model owns and synchronizes its child LPMs.  This private
helper only performs probability calculations on one already synchronized
snapshot.  Keeping those responsibilities separate is important for sampled
mixtures: a vector of quantiles must not reconstruct or resynchronize the
children at every CDF evaluation.

For ordered, numerically separated components the conditional construction of
a mixture gives its quantile directly.  General overlapping mixtures fall
back to monotone inversion.  Known Dirac ages are inspected explicitly so the
fallback returns the generalized inverse at a CDF jump, rather than a nearby
floating-point age.
"""

from __future__ import annotations

import math
from collections.abc import Sequence

import numpy as np
import numpy.typing as npt

from pyages.lpm.core.convolution_strategy import ConvolutionStrategy
from pyages.lpm.core.lpm_base import LpmBase

_SUMMARY_PROBABILITIES = np.asarray([0.10, 0.25, 0.50, 0.75, 0.90])
_MAX_BISECTION_STEPS = 128
_PROBABILITY_TOLERANCE = 64.0 * np.finfo(float).eps


def _scalar(value: npt.ArrayLike, *, operation: str) -> float:
    """Extract one finite-or-infinite scalar from an LPM operation."""
    result = np.asarray(value, dtype=float)
    if result.size != 1:
        raise ValueError(f"{operation} expected one value, got shape {result.shape}")
    return float(result.reshape(-1)[0])


def _validated_probabilities(p: npt.ArrayLike) -> np.ndarray:
    """Return numeric probabilities in the closed unit interval."""
    try:
        probabilities = np.asarray(p, dtype=float)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"Probabilities must be numeric, got {p!r}") from exc
    if np.any(~np.isfinite(probabilities)) or np.any(
        (probabilities < 0.0) | (probabilities > 1.0)
    ):
        raise ValueError(f"Probabilities must be finite and in [0, 1], got {p!r}")
    return probabilities


def binary_point_mass_quantiles(
    first_age: float,
    second_age: float,
    first_weight: float,
    p: npt.ArrayLike,
) -> npt.ArrayLike:
    """Return generalized quantiles of two atoms in their actual age order."""
    probabilities = _validated_probabilities(p)
    age_weight_pairs = (
        (float(first_age), float(first_weight)),
        (float(second_age), 1.0 - float(first_weight)),
    )
    if any(not np.isfinite(value) for pair in age_weight_pairs for value in pair):
        raise ValueError("Point-mass ages and weights must be finite")
    if not 0.0 <= first_weight <= 1.0:
        raise ValueError(f"Point-mass weight must be in [0, 1], got {first_weight}")
    positive = tuple(pair for pair in age_weight_pairs if pair[1] > 0.0)
    if len(positive) == 1 or positive[0][0] == positive[1][0]:
        result = np.full_like(probabilities, positive[0][0], dtype=float)
    else:
        younger, older = sorted(positive)
        result = np.where(
            probabilities <= younger[1],
            younger[0],
            older[0],
        )
    return float(result.item()) if probabilities.ndim == 0 else result


class BinaryMixtureAnalytics:
    """Calculate exact analytics from two fixed weighted component objects."""

    def __init__(
        self,
        weighted_components: Sequence[tuple[float, LpmBase]],
    ) -> None:
        """Validate and retain one normalized binary-component snapshot."""
        if len(weighted_components) != 2:
            raise ValueError(
                "Binary mixture analytics require exactly two components"
            )
        entries: list[tuple[float, LpmBase]] = []
        for raw_weight, component in weighted_components:
            weight = float(raw_weight)
            if not np.isfinite(weight) or weight < 0.0:
                raise ValueError("Mixture weights must be finite and nonnegative")
            entries.append((weight, component))
        total = math.fsum(weight for weight, _component in entries)
        if not math.isclose(total, 1.0, rel_tol=1.0e-12, abs_tol=1.0e-15):
            raise ValueError(f"Mixture weights must sum to one, got {total}")
        self._weighted = tuple(
            (weight / total, component) for weight, component in entries
        )
        self._positive = tuple(
            entry for entry in self._weighted if entry[0] > 0.0
        )

    def cdf(self, t: npt.ArrayLike) -> npt.ArrayLike:
        """Return the weighted CDF without reacquiring child components."""
        values = np.zeros_like(np.asarray(t, dtype=float), dtype=float)
        for weight, component in self._positive:
            values += weight * np.asarray(component.cdf(t), dtype=float)
        return float(values) if values.ndim == 0 else values

    def _cdf_scalar(self, age: float) -> float:
        """Evaluate the snapshot CDF at one age."""
        return _scalar(self.cdf(age), operation="mixture CDF")

    def _pdf_scalar(self, age: float) -> float:
        """Evaluate the ordinary density of a continuous mixture."""
        return float(
            math.fsum(
                weight
                * _scalar(component.pdf(age), operation="component PDF")
                for weight, component in self._positive
            )
        )

    def _is_continuous(self) -> bool:
        """Return whether child PDFs are mathematical rather than display aids."""
        continuous_strategies = {
            ConvolutionStrategy.CONTINUOUS,
            ConvolutionStrategy.PIECEWISE_UNIFORM,
        }
        return all(
            component.convolution_strategy in continuous_strategies
            for _weight, component in self._positive
        )

    def mean(self) -> float:
        """Return the probability-weighted component means."""
        return float(
            math.fsum(
                weight * float(component.mean())
                for weight, component in self._positive
            )
        )

    def std(self, *, mean: float | None = None) -> float:
        """Return total spread, including between-component variance."""
        mixture_mean = self.mean() if mean is None else float(mean)
        variance = math.fsum(
            weight
            * (
                float(component.std()) ** 2
                + (float(component.mean()) - mixture_mean) ** 2
            )
            for weight, component in self._positive
        )
        return float(math.sqrt(max(0.0, variance)))

    @staticmethod
    def _component_quantile(
        component: LpmBase,
        probability: float,
    ) -> float:
        """Return one scalar child generalized quantile."""
        try:
            value = component.cdf_inv(probability)
        except (ValueError, RuntimeError):
            if probability == 1.0:
                return float("inf")
            raise
        return _scalar(value, operation="component quantile")

    @staticmethod
    def _component_cdf(component: LpmBase, age: float) -> float:
        """Return one scalar child cumulative probability."""
        return _scalar(component.cdf(age), operation="component CDF")

    def _ordered_candidate(
        self,
        probability: float,
        first_index: int,
    ) -> float | None:
        """Return the exact conditional quantile when separation proves it."""
        second_index = 1 - first_index
        first_weight, first = self._weighted[first_index]
        second_weight, second = self._weighted[second_index]
        if first_weight == 0.0 or second_weight == 0.0:
            return None

        if probability <= first_weight:
            conditional = probability / first_weight
            candidate = self._component_quantile(first, conditional)
            separated = self._component_cdf(second, candidate) == 0.0
        else:
            conditional = (probability - first_weight) / second_weight
            candidate = self._component_quantile(second, conditional)
            separated = self._component_cdf(first, candidate) == 1.0
        if not np.isfinite(candidate):
            return None
        residual = self._cdf_scalar(candidate) - probability
        if separated and residual >= -_PROBABILITY_TOLERANCE:
            return candidate
        if self._is_continuous():
            return self._polished_continuous_candidate(
                probability,
                candidate,
            )
        return None

    def _polished_continuous_candidate(
        self,
        probability: float,
        candidate: float,
    ) -> float | None:
        """Apply a few safe Newton corrections to a conditional quantile."""
        age = candidate
        for _step in range(6):
            residual = self._cdf_scalar(age) - probability
            density = self._pdf_scalar(age)
            if not np.isfinite(density) or density <= 0.0:
                return None
            correction = residual / density
            scale = max(1.0, abs(age))
            if abs(correction) <= 8.0 * np.spacing(scale):
                return age - correction
            if not np.isfinite(correction) or abs(correction) > 0.25 * scale:
                return None
            age -= correction
            if not np.isfinite(age) or age < 0.0:
                return None
        return None

    def _conditional_quantile(self, probability: float) -> float | None:
        """Try the conditional construction in both possible age orders."""
        for first_index in (0, 1):
            candidate = self._ordered_candidate(probability, first_index)
            if candidate is not None:
                return candidate
        return None

    @staticmethod
    def _component_atom_ages(component: LpmBase) -> tuple[float, ...]:
        """Return exact CDF-jump ages exposed by existing LPM strategies."""
        strategy = getattr(component, "convolution_strategy", None)
        if strategy in {
            ConvolutionStrategy.DIRAC,
            ConvolutionStrategy.MIXED_DIRAC_CONTINUOUS,
        }:
            provider = getattr(component, "get_dirac_time", None)
            raw_ages = () if provider is None else (provider(),)
        elif strategy is ConvolutionStrategy.DIRAC_DOUBLE:
            provider = getattr(component, "get_dirac_double_time", None)
            raw_ages = () if provider is None else tuple(provider())
        else:
            raw_ages = ()
        return tuple(
            float(age) for age in raw_ages if np.isfinite(float(age))
        )

    def _atom_ages(self, lower: float, upper: float) -> tuple[float, ...]:
        """Return sorted child atoms that can affect the current bracket."""
        ages = {
            age
            for _weight, component in self._positive
            for age in self._component_atom_ages(component)
            if lower <= age <= upper
        }
        return tuple(sorted(ages))

    def _inspect_atoms(
        self,
        probability: float,
        lower: float,
        upper: float,
    ) -> tuple[float, float, float | None]:
        """Tighten a bracket or identify an exact generalized quantile jump."""
        for age in self._atom_ages(lower, upper):
            before = self._cdf_scalar(np.nextafter(age, -np.inf))
            at = self._cdf_scalar(age)
            if before < probability <= at:
                return lower, upper, age
            if at < probability:
                lower = max(lower, age)
            elif before >= probability:
                upper = min(upper, age)
        return lower, upper, None

    def _initial_bracket(self, probability: float) -> tuple[float, float]:
        """Bracket a mixture quantile with equal-probability child quantiles."""
        component_quantiles = tuple(
            self._component_quantile(component, probability)
            for _weight, component in self._positive
        )
        lower = min(component_quantiles)
        upper = max(component_quantiles)
        if self._cdf_scalar(upper) >= probability:
            return lower, upper

        upper = max(upper, self.mean() + 8.0 * self.std(), 1.0)
        while self._cdf_scalar(upper) < probability and upper < 1.0e12:
            upper *= 2.0
        if self._cdf_scalar(upper) < probability:
            raise RuntimeError(
                f"Could not bracket mixture cdf_inv(p={probability})"
            )
        return lower, upper

    def _inverted_quantile(self, probability: float) -> float:
        """Return the generalized inverse using a proven monotone bracket."""
        lower, upper = self._initial_bracket(probability)
        if self._cdf_scalar(lower) >= probability:
            return lower
        lower, upper, atom = self._inspect_atoms(probability, lower, upper)
        if atom is not None:
            return atom

        for _step in range(_MAX_BISECTION_STEPS):
            midpoint = lower + 0.5 * (upper - lower)
            if midpoint == lower or midpoint == upper:
                return upper
            if self._cdf_scalar(midpoint) >= probability:
                upper = midpoint
            else:
                lower = midpoint
        return upper

    def _quantile(self, probability: float) -> float:
        """Return one binary-mixture generalized quantile."""
        if len(self._positive) == 1:
            return self._component_quantile(self._positive[0][1], probability)
        if probability == 0.0:
            return min(
                self._component_quantile(component, 0.0)
                for _weight, component in self._positive
            )
        if probability == 1.0:
            return max(
                self._component_quantile(component, 1.0)
                for _weight, component in self._positive
            )
        conditional = self._conditional_quantile(probability)
        if conditional is not None:
            return conditional
        return self._inverted_quantile(probability)

    def cdf_inv(self, p: npt.ArrayLike) -> npt.ArrayLike:
        """Return scalar or array generalized quantiles with preserved shape."""
        probabilities = _validated_probabilities(p)
        result = np.empty_like(probabilities, dtype=float)
        for index, probability in enumerate(probabilities.reshape(-1)):
            result.reshape(-1)[index] = self._quantile(float(probability))
        return float(result.item()) if probabilities.ndim == 0 else result

    def moments(self) -> list[float]:
        """Return mean, standard deviation, and the five standard quantiles."""
        mean = self.mean()
        quantiles = np.asarray(self.cdf_inv(_SUMMARY_PROBABILITIES), dtype=float)
        return [mean, self.std(mean=mean), *quantiles.tolist()]


__all__ = ["BinaryMixtureAnalytics", "binary_point_mass_quantiles"]
