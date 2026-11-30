# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1
# This file lets calibration distribute water among user-defined age classes
# without imposing an exponential, gamma, or other fixed curve shape.

"""Represent water ages by fractions assigned to configurable age classes.

Instead of assuming one named probability curve, this shape-free model divides
the age axis into intervals. With edges ``[0, 5, 20, 100]``, for example, it
estimates the water fractions aged 0--5, 5--20, and 20--100 years. Density is
uniform inside each interval, but the fractions of total water are calibrated.

The last interval represents old water and can be described in two ways:

``bounded``
    Every edge, including the final maximum age, is written in ``params.yaml``.
``support_open``
    The last written edge starts the old-water class and ``support_end_max``
    supplies a finite calculation limit for that otherwise open-ended idea.

Calibration uses internal unconstrained values rather than fractions directly.
The :meth:`ShapeFreeNOldBinLpm.fractions` method converts them into non-negative
fractions that always sum to one. This avoids impossible trial states such as
negative water fractions or a total of 130%.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
import numpy.typing as npt

from pyages.config.paths import DIRECTORY_LPM_DATA
from pyages.data_io import lpm_params
from pyages.lpm.core.convolution_strategy import ConvolutionStrategy
from pyages.lpm.core.lpm_base import LpmBase
from pyages.lpm.core.registry import register_lpm
from pyages.lpm.models._stick_breaking import stick_breaking_weights

MODEL_NAME = "shapefree_n_oldbin"
VALID_MODES = {"bounded", "support_open"}


@dataclass(frozen=True)
class ShapeFreeSpec:
    """Keep the checked age-class boundaries and old-water convention."""

    mode: str
    edges: np.ndarray
    support_end_max: float | None = None

    @property
    def n_bins(self) -> int:
        """Return the number of water-age classes represented by the edges."""
        if self.mode == "support_open":
            return len(self.edges)
        return len(self.edges) - 1

    def effective_edges(self) -> np.ndarray:
        """Return finite class limits usable by calculations and plots.

        In ``support_open`` mode, append the configured calculation endpoint to
        close the final old-water class numerically.
        """
        if self.mode == "bounded":
            return self.edges.copy()

        support_end = self.support_end_max
        if support_end is None or not np.isfinite(support_end):
            raise ValueError(f"{MODEL_NAME}: invalid support end {support_end!r}")
        support_end = max(float(support_end), float(self.edges[-1]))
        return np.concatenate([self.edges, np.asarray([support_end], dtype=float)])


def _as_float_array(values: list[Any], *, field_name: str) -> np.ndarray:
    """Read one YAML list as an ordered series of ordinary numbers.

    Errors name the model field so a user can correct the parameter sheet
    without having to interpret a later numerical-library error.
    """

    try:
        array = np.asarray(values, dtype=float)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{MODEL_NAME}: invalid {field_name}: {values!r}") from exc
    if array.ndim != 1:
        raise ValueError(f"{MODEL_NAME}: {field_name} must be a 1D sequence")
    return array


def _load_model_spec(
    directory_lpm: str | Path | None,
) -> tuple[Path, lpm_params.LpmParameterSnapshot]:
    """Locate and load the exact shape-free parameter sheet for this model."""

    resolved_dir = (
        Path(directory_lpm) if directory_lpm is not None else DIRECTORY_LPM_DATA
    )
    snapshot = lpm_params.load_parameter_snapshot(MODEL_NAME, resolved_dir)
    return resolved_dir, snapshot


def _load_shape_spec(spec: dict[str, Any]) -> ShapeFreeSpec:
    """Read and check how the parameter sheet divides the water-age axis.

    In bounded mode all bin limits come from ``edges``.  In support-open mode,
    the last configured edge begins the old-water bin and
    ``support_end_max`` supplies its finite computational endpoint.
    """

    shapefree_cfg = spec.get("shapefree")
    if not isinstance(shapefree_cfg, dict):
        raise ValueError(f"{MODEL_NAME}: params.yaml is missing a 'shapefree' section")

    mode = str(shapefree_cfg.get("mode", "bounded")).strip().lower()
    if mode not in VALID_MODES:
        raise ValueError(
            f"{MODEL_NAME}: unsupported shapefree.mode={mode!r}, expected one of {sorted(VALID_MODES)}"
        )

    edges = _validated_edges(shapefree_cfg)
    if mode == "bounded":
        return ShapeFreeSpec(mode=mode, edges=edges)
    return ShapeFreeSpec(
        mode=mode,
        edges=edges,
        support_end_max=_validated_support_end(shapefree_cfg, edges[-1]),
    )


def _validated_edges(config: dict[str, Any]) -> np.ndarray:
    """Check ordered finite age-class limits beginning at zero years."""

    edges = _as_float_array(list(config.get("edges", [])), field_name="shapefree.edges")
    if edges.size < 2:
        raise ValueError(
            f"{MODEL_NAME}: shapefree.edges must define at least two edges"
        )
    if not np.isfinite(edges).all():
        raise ValueError(f"{MODEL_NAME}: shapefree.edges must be finite")
    if not np.all(np.diff(edges) > 0.0):
        raise ValueError(f"{MODEL_NAME}: shapefree.edges must be strictly increasing")
    if not np.isclose(edges[0], 0.0):
        raise ValueError(f"{MODEL_NAME}: shapefree.edges must start at 0.0")

    return edges


def _validated_support_end(config: dict[str, Any], old_bin_start: float) -> float:
    """Check the calculation endpoint chosen for the open old-water class."""

    support_end_max = config.get("support_end_max")
    if support_end_max is None:
        raise ValueError(
            f"{MODEL_NAME}: support_open mode requires shapefree.support_end_max"
        )
    try:
        support_end_max = float(support_end_max)
    except (TypeError, ValueError) as exc:
        raise ValueError(
            f"{MODEL_NAME}: invalid shapefree.support_end_max={support_end_max!r}"
        ) from exc
    if not np.isfinite(support_end_max):
        raise ValueError(f"{MODEL_NAME}: shapefree.support_end_max must be finite")
    if support_end_max <= old_bin_start:
        raise ValueError(
            f"{MODEL_NAME}: shapefree.support_end_max ({support_end_max}) "
            f"must be greater than the open old-bin start ({old_bin_start})"
        )
    return support_end_max


def _parameter_defaults(
    spec: dict[str, Any], n_fraction_bins: int
) -> tuple[dict[str, float], dict[str, str]]:
    """Read the internal values used to divide total water among age classes.

    With ``n`` age classes, only ``n - 1`` allocation decisions are needed. The
    final old-water class receives whatever fraction remains after the younger
    classes have been allocated.
    """

    parameter_defs = spec.get("parameters")
    if not isinstance(parameter_defs, list) or not parameter_defs:
        raise ValueError(
            f"{MODEL_NAME}: params.yaml must define at least one parameter"
        )

    expected_count = n_fraction_bins - 1
    if len(parameter_defs) != expected_count:
        raise ValueError(
            f"{MODEL_NAME}: expected {expected_count} latent parameters for {n_fraction_bins} bins, "
            f"got {len(parameter_defs)}"
        )

    values: dict[str, float] = {}
    units: dict[str, str] = {}
    for index, param in enumerate(parameter_defs, start=1):
        if not isinstance(param, dict):
            raise ValueError(f"{MODEL_NAME}: parameter #{index} must be a mapping")
        name = str(param.get("name", "")).strip()
        if not name:
            raise ValueError(f"{MODEL_NAME}: parameter #{index} is missing a name")
        values[name] = float(param.get("init", 0.0))
        units[name] = str(param.get("unit", "-"))
    return values, units


@register_lpm(MODEL_NAME)
class ShapeFreeNOldBinLpm(LpmBase):
    """Calibrate water fractions in fixed, piecewise-uniform age classes.

    YAML fixes the class boundaries. Calibration changes only how the total
    water fraction is shared among them. The final class represents old water.
    """

    convolution_strategy = ConvolutionStrategy.PIECEWISE_UNIFORM

    def __init__(self, directory_lpm=None):
        """Load age classes and initialize the values controlling their fractions."""
        resolved_dir, snapshot = _load_model_spec(directory_lpm)
        spec = snapshot.document_copy()
        self._shape = _load_shape_spec(spec)
        parameter_values, parameter_units = _parameter_defaults(
            spec, self._shape.n_bins
        )
        super().__init__(
            MODEL_NAME, parameter_values, parameter_units, str(resolved_dir)
        )
        if self._parameter_document_sha256 != snapshot.parameters_sha256:
            raise RuntimeError(
                f"{MODEL_NAME}: params.yaml changed during model construction"
            )

    def bin_edges(self) -> np.ndarray:
        """Return the ordered ages separating the current water-age classes."""
        return self._shape.effective_edges()

    def fixed_scientific_state(self) -> dict[str, Any]:
        """Record the age-class geometry that calibration does not change."""
        return {
            "mode": self._shape.mode,
            "edges": self._shape.edges.tolist(),
            "support_end_max": self._shape.support_end_max,
        }

    def bin_widths(self) -> np.ndarray:
        """Return the duration in years covered by each age class."""
        return np.diff(self.bin_edges())

    def fractions(self) -> np.ndarray:
        """Convert calibration values into one water fraction per age class.

        Each internal value allocates part of the fraction not yet assigned,
        moving from young to old classes. The final class receives the remainder.
        The result is therefore always non-negative and sums to one, while the
        calibration algorithm may freely explore ordinary real-valued inputs.
        """
        return stick_breaking_weights(self.get_parameters_to_array())

    def _pdf_array(self, t_arr: np.ndarray, edges: np.ndarray) -> np.ndarray:
        """Assign a constant density inside each configured age class.

        Bins are left-closed and right-open, except for the last bin, which also
        includes the finite support endpoint.  This assigns every edge to one
        bin and preserves a density value at the maximum modeled age.
        """

        result = np.zeros_like(t_arr, dtype=float)
        widths = np.diff(edges)
        fractions = self.fractions()
        n_bins = len(widths)
        for idx, (left, right, width, fraction) in enumerate(
            zip(edges[:-1], edges[1:], widths, fractions, strict=False)
        ):
            if fraction <= 0.0 or width <= 0.0:
                continue
            if idx == n_bins - 1:
                mask = (t_arr >= left) & (t_arr <= right)
            else:
                mask = (t_arr >= left) & (t_arr < right)
            result[mask] = fraction / width
        return result

    def pdf(self, t: npt.ArrayLike) -> npt.ArrayLike:
        """Return the density implied by class fractions and class widths."""
        t_arr = np.asarray(t, dtype=float)
        result = self._pdf_array(t_arr, self.bin_edges())
        return float(result) if np.isscalar(t) else result

    def _cdf_from_edges_scalar(self, value: float, edges: np.ndarray) -> float:
        """Return the water fraction no older than one age.

        Inside a class, the fraction grows linearly because water ages are
        assumed uniform within that class.
        """

        if value <= edges[0]:
            return 0.0
        if value >= edges[-1]:
            return 1.0

        fractions = self.fractions()
        cumulative_before = 0.0
        widths = np.diff(edges)
        for left, right, width, fraction in zip(
            edges[:-1], edges[1:], widths, fractions, strict=False
        ):
            if width <= 0.0:
                continue
            if value < right:
                local = (value - left) / width
                return float(np.clip(cumulative_before + fraction * local, 0.0, 1.0))
            cumulative_before += fraction
        return 1.0

    def cdf(self, t: npt.ArrayLike) -> npt.ArrayLike:
        """Return the fraction of water no older than each requested age."""
        t_arr = np.asarray(t, dtype=float)
        edges = self.bin_edges()
        if t_arr.ndim == 0:
            return self._cdf_from_edges_scalar(float(t_arr), edges)
        return np.asarray(
            [self._cdf_from_edges_scalar(float(value), edges) for value in t_arr],
            dtype=float,
        )

    def cdf_and_partial_first_moment(
        self,
        t: npt.ArrayLike,
    ) -> tuple[npt.ArrayLike, npt.ArrayLike]:
        """Return cumulative water and cumulative age-weighted water.

        For every bin, the integral is evaluated analytically up to the queried
        age.  The result supports continuous convolution without approximating
        the piecewise-uniform law on a separate numerical age grid.
        """
        values = np.asarray(t, dtype=float)
        cdf = np.asarray(self.cdf(values), dtype=float)
        first_moment = np.zeros_like(values, dtype=float)
        edges = self.bin_edges()
        for left, right, width, fraction in zip(
            edges[:-1],
            edges[1:],
            np.diff(edges),
            self.fractions(),
            strict=False,
        ):
            if fraction <= 0.0 or width <= 0.0:
                continue
            upper = np.clip(values, left, right)
            first_moment += np.where(
                values > left,
                fraction * (upper - left) * (upper + left) / (2.0 * width),
                0.0,
            )
        if values.ndim == 0:
            return float(cdf), float(first_moment)
        return cdf, first_moment

    def _cdf_inv_scalar(self, probability: float, edges: np.ndarray) -> float:
        """Invert one probability by locating its bin and interpolating within it."""

        p = probability
        if p <= 0.0:
            return float(edges[0])
        if p >= 1.0:
            return float(edges[-1])

        fractions = self.fractions()
        widths = np.diff(edges)
        cumulative_before = 0.0
        for idx, (width, fraction) in enumerate(zip(widths, fractions, strict=False)):
            cumulative_after = cumulative_before + fraction
            if width <= 0.0:
                cumulative_before = cumulative_after
                continue
            # The small tolerance keeps probabilities on a cumulative boundary
            # in the preceding non-empty bin despite floating-point roundoff.
            if fraction > 0.0 and p <= cumulative_after + 1e-15:
                local = np.clip((p - cumulative_before) / fraction, 0.0, 1.0)
                return float(edges[idx] + local * width)
            cumulative_before = cumulative_after
        return float(edges[-1])

    def cdf_inv(self, p: float | npt.ArrayLike) -> float | npt.ArrayLike:
        """Evaluate the analytical inverse CDF for probabilities in ``[0, 1]``."""
        p_arr = self._validated_probabilities(p)
        edges = self.bin_edges()
        if p_arr.ndim == 0:
            return self._cdf_inv_scalar(float(p_arr), edges)
        return np.asarray(
            [self._cdf_inv_scalar(float(value), edges) for value in p_arr], dtype=float
        )

    def mean(self) -> float:
        """Return the mean age of the piecewise-uniform distribution."""
        edges = self.bin_edges()
        midpoints = 0.5 * (edges[:-1] + edges[1:])
        return float(np.dot(self.fractions(), midpoints))

    def std(self) -> float:
        """Return the standard deviation of the piecewise-uniform distribution."""
        edges = self.bin_edges()
        fractions = self.fractions()
        second_moment = np.sum(
            fractions
            * ((edges[:-1] ** 2 + edges[:-1] * edges[1:] + edges[1:] ** 2) / 3.0)
        )
        variance = max(0.0, float(second_moment - self.mean() ** 2))
        return float(np.sqrt(variance))
