# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Regression tests for English USGS objective-surface labels."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from scripts.qualification import reconstruct_usgs_objective_surfaces as surfaces


def test_visible_objective_surface_labels_are_scientific_english() -> None:
    source = Path(surfaces.__file__).read_text(encoding="utf-8")
    obsolete_labels = (
        "Domaine physique complet",
        "Faibles valeurs sur le domaine complet",
        "Zoom automatique",
        "Tirages froids tempered",
        "Publi\u00e9",
        "Meilleur tempered",
        "M\u00e9diane tempered",
        "traceurs :",
        "grille objective compl\u00e8te",
        "\u00e9chelle log",
        "plafonn\u00e9 \u00e0",
        "cha\u00eenes froides",
    )

    assert not any(label in source for label in obsolete_labels)
    assert surfaces.PUBLISHED_LABEL == "Published"
    assert surfaces.BEST_TARGET_TEMPERATURE_DRAW_LABEL == "Best target-temperature draw"
    assert (
        surfaces.TARGET_TEMPERATURE_POSTERIOR_MEDIAN_LABEL
        == "Target-temperature posterior median"
    )


def test_generated_readme_uses_target_temperature_terminology() -> None:
    frame = pd.DataFrame(
        [
            {
                "candidate_key": "CASE",
                "lpm_name": "DM",
                "final_class": "Q-S_strict",
                "direct_l1_relative_l1_percent": 1.0,
                "direct_chi2_relative_l1_percent": 2.0,
                "best_target_temperature_draw_relative_l1_percent": 3.0,
            }
        ]
    )

    readme = surfaces._readme(frame, 301)

    assert "Complete 2D objective surfaces" in readme
    assert "best target-temperature draw" in readme
    assert "target-temperature posterior median" in readme
    assert "tempered" not in readme
