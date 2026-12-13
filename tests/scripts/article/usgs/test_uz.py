# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

from __future__ import annotations

from scripts.article.usgs.uz import transform_case


def test_uz_overlay_treatment_and_phase_contract() -> None:
    source = {
        "candidate_key": "synthetic",
        "observations": [
            {
                "element": "a",
                "tracer": "3H",
                "uz_years": 2.0,
                "uz_treatment": "-99",
                "apply_uz": False,
            },
            {
                "element": "b",
                "tracer": "CFC-12",
                "uz_years": 3.0,
                "uz_treatment": "by UZ parm",
                "apply_uz": True,
            },
            {
                "element": "c",
                "tracer": "SF6",
                "uz_years": 4.0,
                "uz_treatment": "0",
                "apply_uz": False,
            },
        ],
    }
    overlay, changes = transform_case(source, offset=0.25, variant="golden")
    assert [row["uz_years"] for row in overlay["observations"]] == [2.25, 3.25, 4.0]
    assert [row["apply_uz"] for row in overlay["observations"]] == [True, True, False]
    assert [row["uz_years_physical"] for row in overlay["observations"]] == [
        2.0,
        3.0,
        4.0,
    ]
    assert [row["uz_years_effective"] for row in overlay["observations"]] == [
        2.25,
        3.25,
        4.0,
    ]
    assert [row["uz_rounding_rule"] for row in overlay["observations"]] == [
        "physical_plus_grid_phase_offset",
        "physical_plus_grid_phase_offset",
        "none",
    ]
    assert [row["uz_grid_phase_offset_years"] for row in overlay["observations"]] == [
        0.25,
        0.25,
        0.0,
    ]
    assert source["observations"][0]["uz_years"] == 2.0
    assert [row["action"] for row in changes] == [
        "activated_constant",
        "kept_parameter_active",
        "explicit_zero_treatment_unchanged",
    ]
