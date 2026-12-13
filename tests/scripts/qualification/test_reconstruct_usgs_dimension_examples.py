# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Contracts for reader-facing USGS objective profiles and slices."""

from __future__ import annotations

import json

import numpy as np
import pandas as pd

from scripts.qualification.reconstruct_usgs_dimension_examples import (
    _display_name,
    _interactive_3d_payload,
    _low_objective_limits,
    _near_slice_draws,
    _parameter_points,
    _surface_window,
)


def test_display_name_expands_registered_parameter_names() -> None:
    assert _display_name("fraction_component_1") == "mixture fraction"
    assert _display_name("c2__mean_age") == "component 2 mean age"


def test_near_slice_draws_selects_closest_ten_percent() -> None:
    draws = pd.DataFrame(
        {
            "held": np.arange(20, dtype=float),
            "other": np.arange(20, dtype=float) ** 2,
        }
    )

    selected = _near_slice_draws(draws, "held", 9.5)

    assert len(selected) == 2
    assert set(selected["held"]) == {9.0, 10.0}


def test_low_objective_limits_include_lowest_grid_region() -> None:
    x_values = np.linspace(0.0, 4.0, 5)
    y_values = np.linspace(0.0, 4.0, 5)
    values = np.add.outer((y_values - 3.0) ** 2, (x_values - 1.0) ** 2)

    x_limits, y_limits, threshold = _low_objective_limits(x_values, y_values, values)

    assert x_limits[0] <= 1.0 <= x_limits[1]
    assert y_limits[0] <= 3.0 <= y_limits[1]
    assert threshold >= 0.0


def test_surface_window_crops_to_low_objective_region() -> None:
    x_values = np.linspace(0.0, 10.0, 11)
    y_values = np.linspace(0.0, 10.0, 11)
    values = np.add.outer((y_values - 8.0) ** 2, (x_values - 2.0) ** 2)

    cropped_x, cropped_y, cropped_values = _surface_window(x_values, y_values, values)

    assert cropped_x[0] <= 2.0 <= cropped_x[-1]
    assert cropped_y[0] <= 8.0 <= cropped_y[-1]
    assert cropped_values.shape == (len(cropped_y), len(cropped_x))
    assert cropped_values.size < values.size


def test_parameter_points_require_complete_coordinates() -> None:
    record = {
        "parameters": [
            {
                "name": "x",
                "published": 1.0,
                "l1_optimum": 2.0,
                "chi_square_optimum": 3.0,
                "best_mcmc": 4.0,
                "posterior": {"median": 5.0},
            },
            {
                "name": "y",
                "published": 6.0,
                "l1_optimum": 7.0,
                "chi_square_optimum": 8.0,
                "best_mcmc": None,
                "posterior": {"median": 9.0},
            },
        ]
    }

    points = _parameter_points(record)

    assert points["Direct L1"] == {"x": 2.0, "y": 7.0}
    assert points["Posterior median"] == {"x": 5.0, "y": 9.0}
    assert "Best final draw" not in points


def test_interactive_payload_contains_four_finite_browser_scenes() -> None:
    names = ["x", "y", "z"]
    axis = np.linspace(0.0, 10.0, 51)
    pairs = [(0, 1), (0, 2), (1, 2)]
    grids = [
        (axis, axis, np.add.outer((axis - 5.0) ** 2, (axis - 5.0) ** 2) + 0.1)
        for _ in pairs
    ]
    draws = pd.DataFrame(
        {
            "x": np.linspace(2.0, 8.0, 5000),
            "y": np.linspace(3.0, 7.0, 5000),
            "z": np.linspace(4.0, 6.0, 5000),
            "relative_l1_percent": np.linspace(0.1, 5.0, 5000),
        }
    )
    record = {
        "identity": {"lpm_name": "DM", "tracers": "3H+14C"},
        "deterministic": {"l1_at_l1_optimum_percent": 0.1},
    }
    fixed = {name: 5.0 for name in names}
    points = {"Direct L1": fixed}

    payload = _interactive_3d_payload(
        "CASE", record, names, pairs, grids, fixed, points, draws
    )

    assert payload["format_version"] == 1
    assert len(payload["scenes"]) == 4
    assert len(payload["scenes"][0]["points"]) == 4000
    assert all(len(scene["x"]) <= 41 for scene in payload["scenes"][1:])
    json.dumps(payload, allow_nan=False)
