# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Compose two registered LPMs without duplicating their probability laws.

``weight`` is the fraction assigned to the first component and ``1 - weight``
is assigned to the second.  Component identities are fixed by the ``mixture``
section of ``mixture/params.yaml``; their calibratable parameters are exposed
through the qualified names ``first__...`` and ``second__...``.
"""

from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path
from typing import Any

import numpy as np
import numpy.typing as npt

from pyages.data_io import lpm_params
from pyages.lpm.core.convolution_strategy import ConvolutionStrategy
from pyages.lpm.core.lpm_base import LpmBase
from pyages.lpm.core.mixture_spec import (
    component_directory_override,
    parse_binary_mixture_spec,
)
from pyages.lpm.core.registry import register_lpm

_SLOTS = ("first", "second")


@register_lpm("mixture")
class MixtureLpm(LpmBase):
    """Represent a weighted binary mixture of two ordinary LPMs."""

    convolution_strategy = ConvolutionStrategy.MIXTURE

    def __init__(self, directory_lpm: str | Path | None = None) -> None:
        """Build the two configured components and expose one flat parameter set."""
        if directory_lpm is None:
            raise ValueError("directory_lpm must be provided, got None")
        root = Path(directory_lpm).expanduser().resolve()
        document = lpm_params.load_parameter_document("mixture", root)
        spec = parse_binary_mixture_spec(document)

        # Import locally: the factory discovers this decorated class before it
        # constructs it, so delaying the import also avoids a module cycle.
        from pyages.lpm.factory import build_lpm

        components = tuple(
            build_lpm(
                name,
                directory_lpm=component_directory_override(root, name),
            )
            for name in spec.component_names
        )
        if any(
            component.convolution_strategy is ConvolutionStrategy.MIXTURE
            for component in components
        ):
            raise ValueError("mixture: nested mixture components are not supported")
        self._components = components
        self._component_names = spec.component_names

        parameter_values: dict[str, float] = {"weight": 0.5}
        parameter_units: dict[str, str] = {"weight": "-"}
        for slot, component in zip(_SLOTS, components, strict=True):
            for name, value in component.p.items():
                qualified = self._qualified_name(slot, name)
                parameter_values[qualified] = float(value)
                parameter_units[qualified] = component.parameter_units[name]

        super().__init__("mixture", parameter_values, parameter_units, root)
        self._validate_component_parameter_metadata()
        self._sync_components()

    @staticmethod
    def _qualified_name(slot: str, name: str) -> str:
        """Return the unambiguous top-level name of one child parameter."""
        return f"{slot}__{name}"

    def _component_mapping(
        self,
        values: Mapping[str, float],
        slot: str,
        component: LpmBase,
    ) -> dict[str, float]:
        """Extract one child's native parameter mapping from flat values."""
        return {
            name: float(values[self._qualified_name(slot, name)])
            for name in component.get_param_names()
        }

    def _components_accept(self, values: Mapping[str, float]) -> bool:
        """Return whether both children accept their proposed native values."""
        return all(
            component.param_within_domain(
                self._component_mapping(values, slot, component)
            )
            for slot, component in zip(_SLOTS, self._components, strict=True)
        )

    def _validate_component_parameter_metadata(self) -> None:
        """Ensure every top-level search interval lies in its child domain."""
        for slot, component in zip(_SLOTS, self._components, strict=True):
            for name in component.get_param_names():
                qualified = self._qualified_name(slot, name)
                lower, upper = self.get_calibration_range(qualified)
                domain = component.get_parameter_domain(name)
                if not domain.contains(lower) or not domain.contains(upper):
                    raise ValueError(
                        "mixture: calibration range for "
                        f"{qualified!r} lies outside the {component.name!r} "
                        f"domain of {name!r}"
                    )
        initial = dict(zip(self.p, self.param_init(), strict=True))
        if not self._components_accept(initial):
            raise ValueError(
                "mixture: initial component parameters are outside a child domain"
            )

    def _sync_components(self) -> None:
        """Apply the flat top-level state to both reusable child objects."""
        if not self._components_accept(self.p):
            raise ValueError("mixture component parameters are outside their domain")
        for slot, component in zip(_SLOTS, self._components, strict=True):
            mapping = self._component_mapping(self.p, slot, component)
            component.set_param_from_array([mapping[name] for name in component.p])

    def _validated_weight(self) -> float:
        """Return the current first-component fraction after direct-mutation checks."""
        try:
            weight = float(self.p["weight"])
        except (KeyError, TypeError, ValueError) as exc:
            raise ValueError("mixture weight must be numeric") from exc
        if not np.isfinite(weight) or not 0.0 <= weight <= 1.0:
            raise ValueError("mixture weight must be finite and in [0, 1]")
        return weight

    def weighted_components(self) -> tuple[tuple[float, LpmBase], ...]:
        """Return synchronized components and their normalized probabilities."""
        self._sync_components()
        weight = self._validated_weight()
        return ((weight, self._components[0]), (1.0 - weight, self._components[1]))

    @staticmethod
    def _scalar_result(value: npt.ArrayLike, *, operation: str) -> float:
        """Extract one ordinary float from a scalar-compatible LPM result."""
        result = np.asarray(value, dtype=float)
        if result.size != 1:
            raise ValueError(
                f"mixture {operation} expected one value, got shape {result.shape}"
            )
        return float(result.reshape(-1)[0])

    def set_param_from_array(self, param: npt.ArrayLike) -> None:
        """Atomically replace the flat state only when both children accept it."""
        candidate = self._complete_parameter_mapping(
            self._parameter_mapping_from_array(param)
        )
        if not super().param_within_domain(candidate) or not self._components_accept(
            candidate
        ):
            raise ValueError(
                "LPM parameters are outside the mathematical domain for 'mixture'"
            )
        child_mappings = tuple(
            self._component_mapping(candidate, slot, component)
            for slot, component in zip(_SLOTS, self._components, strict=True)
        )
        self.p.update(candidate)
        for component, mapping in zip(self._components, child_mappings, strict=True):
            component.set_param_from_array([mapping[name] for name in component.p])

    def load_initial_parameters(self) -> None:
        """Load the mixture YAML starts and immediately synchronize children."""
        self.set_param_from_array(self.param_init())

    def param_within_domain(self, params: dict[str, float]) -> bool:
        """Check the mixture sheet and both component mathematical domains."""
        try:
            candidate = self._complete_parameter_mapping(params)
        except (TypeError, ValueError):
            return False
        return super().param_within_domain(candidate) and self._components_accept(
            candidate
        )

    def param_within_domain_array(self, params: npt.ArrayLike) -> bool:
        """Check an ordered flat vector against all three domain descriptions."""
        try:
            candidate = self._complete_parameter_mapping(
                self._parameter_mapping_from_array(params)
            )
        except ValueError:
            return False
        return self.param_within_domain(candidate)

    def param_within_calibration_range(self, params: dict[str, float]) -> bool:
        """Reject operational candidates that violate either child domain."""
        try:
            candidate = self._complete_parameter_mapping(params)
        except (TypeError, ValueError):
            return False
        return super().param_within_calibration_range(
            candidate
        ) and self._components_accept(candidate)

    def param_within_calibration_range_array(self, params: npt.ArrayLike) -> bool:
        """Check one ordered calibration vector without changing model state."""
        try:
            candidate = self._complete_parameter_mapping(
                self._parameter_mapping_from_array(params)
            )
        except ValueError:
            return False
        return self.param_within_calibration_range(candidate)

    def pdf(self, t: npt.ArrayLike) -> npt.ArrayLike:
        """Return the weighted component densities or plotting approximations."""
        weighted = self.weighted_components()
        values = np.zeros_like(np.asarray(t, dtype=float), dtype=float)
        for weight, component in weighted:
            values = values + weight * np.asarray(component.pdf(t), dtype=float)
        return float(values) if values.ndim == 0 else values

    def cdf(self, t: npt.ArrayLike) -> npt.ArrayLike:
        """Return the exact weighted cumulative probability."""
        weighted = self.weighted_components()
        values = np.zeros_like(np.asarray(t, dtype=float), dtype=float)
        for weight, component in weighted:
            values = values + weight * np.asarray(component.cdf(t), dtype=float)
        return float(values) if values.ndim == 0 else values

    def mean(self) -> float:
        """Return the probability-weighted component means."""
        return float(
            sum(
                weight * component.mean()
                for weight, component in self.weighted_components()
            )
        )

    def std(self) -> float:
        """Return spread including within- and between-component variance."""
        weighted = self.weighted_components()
        mixture_mean = sum(weight * component.mean() for weight, component in weighted)
        variance = sum(
            weight * (component.std() ** 2 + (component.mean() - mixture_mean) ** 2)
            for weight, component in weighted
        )
        return float(np.sqrt(max(0.0, variance)))

    def cdf_inv(self, p: npt.ArrayLike) -> npt.ArrayLike:
        """Return generalized quantiles using monotone bisection across jumps."""
        probabilities = self._validated_probabilities(p)
        result = np.empty_like(probabilities, dtype=float)
        flat_probabilities = probabilities.reshape(-1)
        flat_result = result.reshape(-1)
        mean = self.mean()
        std = self.std()
        for index, probability_value in enumerate(flat_probabilities):
            probability = float(probability_value)
            if (
                probability == 0.0
                or self._scalar_result(self.cdf(0.0), operation="CDF") >= probability
            ):
                flat_result[index] = 0.0
                continue
            if probability == 1.0:
                component_quantiles: list[float] = []
                for _weight, component in self.weighted_components():
                    try:
                        component_quantiles.append(
                            self._scalar_result(
                                component.cdf_inv(1.0),
                                operation=f"{component.name} quantile",
                            )
                        )
                    except (ValueError, RuntimeError):
                        component_quantiles.append(float("inf"))
                flat_result[index] = max(component_quantiles)
                continue

            lower = 0.0
            upper = max(1.0, mean + 8.0 * std)
            while (
                self._scalar_result(self.cdf(upper), operation="CDF") < probability
                and upper < 1.0e12
            ):
                upper *= 2.0
            if self._scalar_result(self.cdf(upper), operation="CDF") < probability:
                raise RuntimeError(
                    f"Could not bracket mixture cdf_inv(p={probability})"
                )
            for _ in range(80):
                midpoint = 0.5 * (lower + upper)
                if (
                    self._scalar_result(self.cdf(midpoint), operation="CDF")
                    >= probability
                ):
                    upper = midpoint
                else:
                    lower = midpoint
            flat_result[index] = upper
        return float(result.item()) if probabilities.ndim == 0 else result

    def fixed_scientific_state(self) -> Mapping[str, Any]:
        """Record ordered component implementations and fixed child settings."""
        components: list[dict[str, Any]] = []
        for slot, component in zip(_SLOTS, self._components, strict=True):
            provenance = component.provenance
            components.append(
                {
                    "slot": slot,
                    "name": component.name,
                    "provenance": (
                        None if provenance is None else provenance.as_dict()
                    ),
                    "fixed_scientific_state": component.fixed_scientific_state(),
                }
            )
        return {"operator": "binary_mixture", "components": components}

    def component_provenance(self) -> tuple[Any, ...]:
        """Return child identity cards for recursive result provenance."""
        return tuple(component.provenance for component in self._components)


__all__ = ["MixtureLpm"]
