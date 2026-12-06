# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Build the consolidated report for the 900 directly replayable USGS cases."""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any

import matplotlib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

matplotlib.use("Agg")


DISTANCE_CLOSE = 0.01
DISTANCE_MODERATE = 0.05
DISTANCE_LARGE = 0.10

CLASS_LABELS = {
    "A": "point publié proche du minimum commun",
    "B": "minimum commun, déplacement modéré",
    "C": "minimum commun, déplacement important",
    "D": "déplacement surtout porté par le χ²",
    "E": "déplacement surtout porté par la L1",
    "F": "dépendance modérée à la fonction objectif",
    "G": "minima L1 et χ² distincts",
}

CAUSE_LABELS = {
    "A_direct_initial": "Équivalence directe initiale",
    "B_history_cells_and_oldest_boundary": (
        "Chronique : cellules constantes + bord ancien"
    ),
    "C_uz_physical_value_and_history_cells": (
        "UZ physique + cellules de chronique"
    ),
    "D_dm_vba_internal_grid": "DM : grille interne et arrêt TracerLPM",
}

PARAMETER_BANDS = [
    "P0 — ≤ 1 %",
    "P1 — 1 à 5 %",
    "P2 — 5 à 10 %",
    "P3 — > 10 %",
]


def _arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Consolidate the 705 and 195 direct TracerLPM analyses."
    )
    parser.add_argument("audit_root", type=Path)
    parser.add_argument("output_directory", type=Path)
    parser.add_argument("report", type=Path)
    parser.add_argument(
        "--legacy-run",
        type=Path,
        help="Completed 195-case deterministic run; newest optimized run by default.",
    )
    return parser.parse_args()


def _latest_legacy_run(root: Path) -> Path:
    candidates = sorted(
        root.glob("deterministic_legacy_compatibility_195_optimized_*")
    )
    if not candidates:
        raise FileNotFoundError("No optimized 195-case deterministic run found")
    return candidates[-1]


def _safe_sqrt_ratio(numerator: pd.Series, denominator: pd.Series) -> pd.Series:
    ratio = numerator.astype(float) / denominator.astype(float)
    return np.sqrt(np.maximum(ratio, 0.0))


def _parameter_band(distance: float) -> str:
    if distance <= DISTANCE_CLOSE:
        return PARAMETER_BANDS[0]
    if distance <= DISTANCE_MODERATE:
        return PARAMETER_BANDS[1]
    if distance <= DISTANCE_LARGE:
        return PARAMETER_BANDS[2]
    return PARAMETER_BANDS[3]


def _metric_grade(
    rms_sigma: float,
    max_sigma: float,
    rms_relative: float,
    max_relative: float,
) -> str:
    strict = (
        rms_sigma <= 0.25
        and max_sigma <= 0.5
        and rms_relative <= 5.0
        and max_relative <= 10.0
    )
    if strict:
        return "C0 — équivalence stricte"
    sigma_acceptable = rms_sigma <= 1.0 and max_sigma <= 2.0
    relative_acceptable = rms_relative <= 10.0 and max_relative <= 20.0
    if sigma_acceptable and relative_acceptable:
        return "C1 — proximité acceptable"
    if sigma_acceptable or relative_acceptable:
        return "C2 — accord partiel"
    return "C3 — divergence"


def _symmetric_relative_percent(left: pd.Series, right: pd.Series) -> np.ndarray:
    denominator = np.abs(left.to_numpy(float)) + np.abs(right.to_numpy(float))
    numerator = 200.0 * np.abs(left.to_numpy(float) - right.to_numpy(float))
    return np.divide(
        numerator,
        denominator,
        out=np.zeros_like(numerator),
        where=denominator > 0.0,
    )


def _load_cases(root: Path, legacy_run: Path) -> pd.DataFrame:
    path_705 = root / "deterministic_equivalent_705" / (
        "deterministic_705_case_analysis.csv"
    )
    path_195 = legacy_run / "analysis" / "case_analysis.csv"
    frame_705 = pd.read_csv(path_705)
    frame_195 = pd.read_csv(path_195)
    if len(frame_705) != 705 or len(frame_195) != 195:
        raise ValueError(
            f"Unexpected cohort sizes: {len(frame_705)} and {len(frame_195)}"
        )

    frame_705["cohort"] = "705 initiaux"
    frame_705["causal_class"] = "A_direct_initial"
    frame_705["causal_label"] = CAUSE_LABELS["A_direct_initial"]
    frame_195["cohort"] = "195 corrigés"
    frame_195["causal_label"] = frame_195["causal_class"].map(CAUSE_LABELS)
    frame = pd.concat([frame_705, frame_195], ignore_index=True, sort=False)
    if len(frame) != 900 or frame["candidate_key"].nunique() != 900:
        raise ValueError("The direct cohorts do not form 900 unique cases")

    frame["deterministic_class_label"] = frame["deterministic_class"].map(
        CLASS_LABELS
    )
    frame["maximum_parameter_distance"] = frame[
        ["l1_distance_to_published", "chi_distance_to_published"]
    ].max(axis=1)
    frame["parameter_band"] = frame["maximum_parameter_distance"].map(
        _parameter_band
    )
    frame["both_parameters_within_1pct"] = (
        (frame["l1_distance_to_published"] <= DISTANCE_CLOSE)
        & (frame["chi_distance_to_published"] <= DISTANCE_CLOSE)
    )
    frame["both_parameters_within_5pct"] = (
        (frame["l1_distance_to_published"] <= DISTANCE_MODERATE)
        & (frame["chi_distance_to_published"] <= DISTANCE_MODERATE)
    )
    frame["objectives_agree_within_1pct"] = (
        frame["l1_distance_to_chi"] <= DISTANCE_CLOSE
    )
    frame["published_rms_sigma"] = _safe_sqrt_ratio(
        frame["published_chi_square"], frame["n_observations"]
    )
    frame["l1_optimum_rms_sigma"] = _safe_sqrt_ratio(
        frame["chi_at_l1_optimum"], frame["n_observations"]
    )
    frame["chi_optimum_rms_sigma"] = _safe_sqrt_ratio(
        frame["chi_at_chi_optimum"], frame["n_observations"]
    )
    for column in (
        "large_parameter_shift",
        "objective_divergent",
        "any_boundary_contact",
        "optimizer_disagreement",
    ):
        frame[column] = frame[column].fillna(False).astype(bool)
    frame["needs_review_union"] = frame[
        [
            "large_parameter_shift",
            "objective_divergent",
            "any_boundary_contact",
            "optimizer_disagreement",
        ]
    ].any(axis=1)
    return frame


def _load_tracer_fit(root: Path, legacy_run: Path) -> pd.DataFrame:
    paths_705 = sorted(
        (root / "deterministic_equivalent_705" / "results").glob(
            "*/tracer_fit.csv"
        )
    )
    if len(paths_705) != 705:
        raise ValueError(f"Expected 705 tracer-fit files, found {len(paths_705)}")
    parts = []
    for path in paths_705:
        part = pd.read_csv(path)
        part["cohort"] = "705 initiaux"
        parts.append(part)
    part_195 = pd.read_csv(legacy_run / "analysis" / "tracer_fit_all.csv")
    part_195["cohort"] = "195 corrigés"
    parts.append(part_195)
    frame = pd.concat(parts, ignore_index=True, sort=False)
    if frame["candidate_key"].nunique() != 900:
        raise ValueError("Tracer details do not cover the 900 direct cases")

    comparisons = {
        "direct": "published_modeled",
        "l1_archive": "l1_optimum_modeled",
        "chi_archive": "chi_optimum_modeled",
    }
    for prefix, modeled in comparisons.items():
        frame[f"{prefix}_sigma"] = (
            frame[modeled] - frame["archived_modeled"]
        ) / frame["sigma"]
        frame[f"{prefix}_symmetric_relative_pct"] = (
            _symmetric_relative_percent(frame[modeled], frame["archived_modeled"])
        )
    return frame


def _aggregate_tracer_metrics(tracer_fit: pd.DataFrame) -> pd.DataFrame:
    rows: list[dict[str, Any]] = []
    for key, group in tracer_fit.groupby("candidate_key", sort=False):
        row: dict[str, Any] = {
            "candidate_key": key,
            "n_tracers_detailed": len(group),
        }
        for prefix in ("direct", "l1_archive", "chi_archive"):
            sigma = group[f"{prefix}_sigma"].to_numpy(float)
            relative = group[
                f"{prefix}_symmetric_relative_pct"
            ].to_numpy(float)
            row[f"{prefix}_rms_sigma"] = float(np.sqrt(np.mean(sigma**2)))
            row[f"{prefix}_max_abs_sigma"] = float(np.max(np.abs(sigma)))
            row[f"{prefix}_rms_symmetric_relative_pct"] = float(
                np.sqrt(np.mean(relative**2))
            )
            row[f"{prefix}_max_symmetric_relative_pct"] = float(
                np.max(relative)
            )
            row[f"{prefix}_grade"] = _metric_grade(
                row[f"{prefix}_rms_sigma"],
                row[f"{prefix}_max_abs_sigma"],
                row[f"{prefix}_rms_symmetric_relative_pct"],
                row[f"{prefix}_max_symmetric_relative_pct"],
            )
        rows.append(row)
    return pd.DataFrame(rows)


def _load_parameters(root: Path, legacy_run: Path) -> pd.DataFrame:
    cases_705 = pd.read_csv(
        root
        / "deterministic_equivalent_705"
        / "deterministic_705_case_analysis.csv"
    )
    rows: list[dict[str, Any]] = []
    for case in cases_705.itertuples(index=False):
        ranges = json.loads(case.parameter_ranges_json)
        published = json.loads(case.published_parameters_json)
        l1_values = json.loads(case.l1_parameters_json)
        chi_values = json.loads(case.chi_parameters_json)
        for parameter, value in published.items():
            lower, upper = ranges[parameter]
            width = float(upper) - float(lower)
            rows.append(
                {
                    "candidate_key": case.candidate_key,
                    "cohort": "705 initiaux",
                    "lpm_name": case.lpm_name,
                    "deterministic_class": case.deterministic_class,
                    "parameter": parameter,
                    "lower": float(lower),
                    "upper": float(upper),
                    "published": float(value),
                    "l1_optimum": float(l1_values[parameter]),
                    "chi_optimum": float(chi_values[parameter]),
                    "l1_minus_published_range_fraction": (
                        (float(l1_values[parameter]) - float(value)) / width
                    ),
                    "chi_minus_published_range_fraction": (
                        (float(chi_values[parameter]) - float(value)) / width
                    ),
                    "l1_minus_chi_range_fraction": (
                        (float(l1_values[parameter]) - float(chi_values[parameter]))
                        / width
                    ),
                }
            )
    parameters_195 = pd.read_csv(
        legacy_run / "analysis" / "parameter_analysis.csv"
    )
    parameters_195["cohort"] = "195 corrigés"
    parameters = pd.concat(
        [pd.DataFrame(rows), parameters_195], ignore_index=True, sort=False
    )
    if parameters["candidate_key"].nunique() != 900:
        raise ValueError("Parameter details do not cover the 900 direct cases")
    return parameters


def _group_summary(frame: pd.DataFrame, column: str) -> pd.DataFrame:
    rows = []
    for value, group in frame.groupby(column, dropna=False, sort=False):
        n = len(group)
        rows.append(
            {
                column: value,
                "n": n,
                "class_a_n": int((group["deterministic_class"] == "A").sum()),
                "class_a_pct": 100.0
                * float((group["deterministic_class"] == "A").mean()),
                "both_within_1pct_n": int(
                    group["both_parameters_within_1pct"].sum()
                ),
                "both_within_5pct_n": int(
                    group["both_parameters_within_5pct"].sum()
                ),
                "large_shift_n": int(group["large_parameter_shift"].sum()),
                "large_shift_pct": 100.0
                * float(group["large_parameter_shift"].mean()),
                "objective_divergent_n": int(
                    group["objective_divergent"].sum()
                ),
                "objective_divergent_pct": 100.0
                * float(group["objective_divergent"].mean()),
                "l1_concentrations_close_n": int(
                    group["l1_concentrations_close"].sum()
                ),
                "l1_concentrations_close_pct": 100.0
                * float(group["l1_concentrations_close"].mean()),
                "published_fit_under_0p25_sigma_n": int(
                    (group["published_rms_sigma"] <= 0.25).sum()
                ),
                "median_maximum_parameter_distance": float(
                    group["maximum_parameter_distance"].median()
                ),
            }
        )
    return pd.DataFrame(rows).sort_values("n", ascending=False)


def _tracer_presence_summary(frame: pd.DataFrame) -> pd.DataFrame:
    exploded = frame.assign(tracer=frame["tracers"].str.split("+")).explode(
        "tracer"
    )
    exploded = exploded.drop_duplicates(["candidate_key", "tracer"])
    return _group_summary(exploded, "tracer")


def _quadrant(row: pd.Series) -> str:
    parameters_close = row["l1_distance_to_published"] <= DISTANCE_MODERATE
    concentrations_close = bool(row["l1_concentrations_close"])
    if parameters_close and concentrations_close:
        return "Q1 — accord global"
    if not parameters_close and concentrations_close:
        return "Q2 — non-unicité probable"
    if parameters_close and not concentrations_close:
        return "Q3 — sensibilité élevée"
    return "Q4 — divergence substantielle"


def _priority(row: pd.Series) -> str:
    if row["deterministic_class"] == "G" or row["quadrant"].startswith("Q4"):
        return "R1 — examiner en premier"
    if (
        row["large_parameter_shift"]
        or row["objective_divergent"]
        or not row["l1_concentrations_close"]
    ):
        return "R2 — analyse ciblée"
    if row["any_boundary_contact"] or row["optimizer_disagreement"]:
        return "R3 — contrôle numérique"
    return "R0 — aucun signal direct"


def _select_archetypes(frame: pd.DataFrame) -> pd.DataFrame:
    chosen = []
    for code, group in frame.groupby("deterministic_class", sort=True):
        features = np.log10(
            np.maximum(
                group[
                    [
                        "maximum_parameter_distance",
                        "l1_distance_to_chi",
                        "l1_archive_rms_sigma",
                    ]
                ].to_numpy(float),
                1.0e-8,
            )
        )
        centre = np.nanmedian(features, axis=0)
        distance = np.sqrt(np.nansum((features - centre) ** 2, axis=1))
        row = group.iloc[int(np.nanargmin(distance))].copy()
        row["archetype_reason"] = (
            f"cas le plus proche du profil médian de la classe {code}"
        )
        chosen.append(row)
    return pd.DataFrame(chosen).sort_values("deterministic_class")


def _format_number(value: Any) -> str:
    if value is None or (isinstance(value, float) and not math.isfinite(value)):
        return "—"
    if isinstance(value, (bool, np.bool_)):
        return "oui" if bool(value) else "non"
    if isinstance(value, (int, np.integer)):
        return str(int(value))
    if isinstance(value, (float, np.floating)):
        value = float(value)
        if value == 0.0:
            return "0"
        if abs(value) < 1.0e-3 or abs(value) >= 1.0e4:
            return f"{value:.3e}"
        return f"{value:.4g}"
    return str(value)


def _markdown_table(frame: pd.DataFrame, columns: list[str]) -> list[str]:
    view = frame.loc[:, columns]
    lines = [
        "| " + " | ".join(columns) + " |",
        "| " + " | ".join("---" for _ in columns) + " |",
    ]
    for row in view.itertuples(index=False, name=None):
        lines.append("| " + " | ".join(_format_number(v) for v in row) + " |")
    return lines


def _plot_portfolio(output: Path) -> None:
    labels = ["Rejoués et optimisés", "Références composites", "Archive incohérente"]
    values = [900, 202, 36]
    colors = ["#4c78a8", "#f2cf5b", "#e45756"]
    fig, ax = plt.subplots(figsize=(9, 5))
    bars = ax.bar(labels, values, color=colors)
    ax.bar_label(bars, labels=[str(value) for value in values], padding=3)
    ax.set_ylabel("Nombre de cas")
    ax.set_title("Périmètre des 1 138 simulations consolidées")
    ax.set_ylim(0, 980)
    fig.tight_layout()
    fig.savefig(output / "portfolio_1138.png", dpi=180)
    plt.close(fig)


def _plot_compatibility_mechanisms(output: Path) -> None:
    labels = [
        "Chroniques\npar cellules",
        "UZ physique\n+ chroniques",
        "Numérique DM_VB",
    ]
    values = [156, 6, 33]
    colors = ["#4c78a8", "#72b7b2", "#f58518"]
    fig, ax = plt.subplots(figsize=(9, 5.5))
    bars = ax.bar(labels, values, color=colors)
    ax.bar_label(bars, labels=[str(value) for value in values], padding=3)
    ax.set_ylabel("Nombre de cas supplémentaires reproduits")
    ax.set_title("Pourquoi les 195 cas historiques deviennent rejouables")
    ax.set_ylim(0, 175)
    fig.tight_layout()
    fig.savefig(output / "compatibility_mechanisms_195.png", dpi=180)
    plt.close(fig)


def _plot_classes(frame: pd.DataFrame, output: Path) -> None:
    counts = frame["deterministic_class"].value_counts().sort_index()
    fig, ax = plt.subplots(figsize=(10, 5.5))
    bars = ax.bar(counts.index, counts.values, color="#4c78a8")
    ax.bar_label(bars, labels=[str(v) for v in counts.values], padding=3)
    ax.set_xlabel("Classe déterministe")
    ax.set_ylabel("Nombre de cas")
    ax.set_title("Classification des paramètres sur les 900 cas directs")
    ax.set_ylim(0, max(counts.values) * 1.12)
    fig.tight_layout()
    fig.savefig(output / "classes_900.png", dpi=180)
    plt.close(fig)


def _plot_parameter_scatter(frame: pd.DataFrame, output: Path) -> None:
    fig, ax = plt.subplots(figsize=(9, 7))
    for cohort, group in frame.groupby("cohort"):
        ax.scatter(
            np.maximum(group["l1_distance_to_published"], 1.0e-7),
            np.maximum(group["chi_distance_to_published"], 1.0e-7),
            s=28,
            alpha=0.58,
            label=cohort,
        )
    for value, style in ((DISTANCE_CLOSE, "--"), (DISTANCE_MODERATE, ":")):
        ax.axvline(value, color="0.35", linestyle=style)
        ax.axhline(value, color="0.35", linestyle=style)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel("Distance paramètres publiés → minimum L1")
    ax.set_ylabel("Distance paramètres publiés → minimum χ²")
    ax.set_title("Récupération des paramètres, normalisée par leur plage")
    ax.legend()
    fig.tight_layout()
    fig.savefig(output / "parameter_distances_900.png", dpi=180)
    plt.close(fig)


def _plot_quadrants(frame: pd.DataFrame, output: Path) -> None:
    matrix = np.array(
        [
            [
                int((frame["quadrant"] == "Q1 — accord global").sum()),
                int((frame["quadrant"] == "Q3 — sensibilité élevée").sum()),
            ],
            [
                int(
                    (frame["quadrant"] == "Q2 — non-unicité probable").sum()
                ),
                int(
                    (frame["quadrant"] == "Q4 — divergence substantielle").sum()
                ),
            ],
        ]
    )
    fig, ax = plt.subplots(figsize=(9, 6), layout="constrained")
    image = ax.imshow(matrix, cmap="Blues")
    for row in range(2):
        for column in range(2):
            ax.text(
                column,
                row,
                str(matrix[row, column]),
                ha="center",
                va="center",
                fontsize=18,
                color="white" if matrix[row, column] > 300 else "black",
            )
    ax.set_xticks([0, 1], ["Concentrations proches", "Concentrations différentes"])
    ax.set_yticks([0, 1], ["Paramètres ≤ 5 %", "Paramètres > 5 %"])
    ax.set_title("Paramètres L1 et concentrations par rapport à TracerLPM")
    fig.colorbar(image, ax=ax, label="Nombre de cas")
    fig.savefig(output / "quadrants_900.png", dpi=180)
    plt.close(fig)


def _plot_observation_fit(frame: pd.DataFrame, output: Path) -> None:
    labels = ["Point publié", "Minimum L1", "Minimum χ²"]
    columns = [
        "published_rms_sigma",
        "l1_optimum_rms_sigma",
        "chi_optimum_rms_sigma",
    ]
    under_025 = [int((frame[column] <= 0.25).sum()) for column in columns]
    under_1 = [int((frame[column] <= 1.0).sum()) for column in columns]
    x = np.arange(len(labels))
    fig, ax = plt.subplots(figsize=(9, 5.5))
    first = ax.bar(x - 0.18, under_025, 0.36, label="RMS ≤ 0,25 σ")
    second = ax.bar(x + 0.18, under_1, 0.36, label="RMS ≤ 1 σ")
    ax.bar_label(first, padding=3)
    ax.bar_label(second, padding=3)
    ax.set_xticks(x, labels)
    ax.set_ylim(0, 960)
    ax.set_ylabel("Nombre de cas")
    ax.set_title("Ajustement modèle–observations sur les 900 cas")
    ax.legend()
    fig.tight_layout()
    fig.savefig(output / "observation_fit_900.png", dpi=180)
    plt.close(fig)


def _plot_runtime(frame: pd.DataFrame, output: Path) -> None:
    columns = {
        "L1 — L-BFGS-B": "l1_lbfgsb_runtime_seconds",
        "L1 — Powell": "l1_powell_runtime_seconds",
        "χ² — L-BFGS-B": "chi_lbfgsb_runtime_seconds",
        "χ² — Powell": "chi_powell_runtime_seconds",
    }
    values = [float(frame[column].fillna(0.0).sum()) / 3600.0 for column in columns.values()]
    fig, ax = plt.subplots(figsize=(9, 5.5))
    bars = ax.bar(columns.keys(), values, color=["#4c78a8", "#72b7b2", "#e45756", "#f58518"])
    ax.bar_label(bars, labels=[f"{v:.2f} h" for v in values], padding=3)
    ax.set_ylabel("Temps cumulé enregistré (heures)")
    ax.set_title("Répartition du temps des optimiseurs")
    ax.tick_params(axis="x", rotation=18)
    fig.tight_layout()
    fig.savefig(output / "runtime_optimizers_900.png", dpi=180)
    plt.close(fig)


def _plot_risk_groups(
    by_lpm: pd.DataFrame, by_tracer: pd.DataFrame, output: Path
) -> None:
    lpm = by_lpm.loc[by_lpm["n"] >= 10].sort_values("large_shift_pct")
    tracer = by_tracer.loc[by_tracer["n"] >= 20].sort_values("large_shift_pct")
    fig, axes = plt.subplots(1, 2, figsize=(13, 6))
    axes[0].barh(lpm["lpm_name"], lpm["large_shift_pct"], color="#4c78a8")
    axes[0].set_title("Par LPM (N ≥ 10)")
    axes[0].set_xlabel("Cas avec déplacement > 5 % (%)")
    axes[1].barh(tracer["tracer"], tracer["large_shift_pct"], color="#f58518")
    axes[1].set_title("Par présence de traceur (N ≥ 20)")
    axes[1].set_xlabel("Cas avec déplacement > 5 % (%)")
    fig.suptitle("Signaux de déplacement paramétrique — associations, non causalité")
    fig.tight_layout()
    fig.savefig(output / "risk_by_lpm_tracer.png", dpi=180)
    plt.close(fig)


def _plot_archetype(
    row: pd.Series,
    parameters: pd.DataFrame,
    tracer_fit: pd.DataFrame,
    output: Path,
) -> str:
    key = str(row["candidate_key"])
    case_parameters = parameters.loc[parameters["candidate_key"] == key].copy()
    case_fit = tracer_fit.loc[tracer_fit["candidate_key"] == key].copy()
    widths = case_parameters["upper"] - case_parameters["lower"]
    for column in ("published", "l1_optimum", "chi_optimum"):
        case_parameters[f"{column}_normalized"] = (
            case_parameters[column] - case_parameters["lower"]
        ) / widths
    figure, axes = plt.subplots(1, 2, figsize=(13, 5.5))
    y = np.arange(len(case_parameters))
    axes[0].scatter(case_parameters["published_normalized"], y, label="publié", marker="o")
    axes[0].scatter(case_parameters["l1_optimum_normalized"], y, label="L1", marker="s")
    axes[0].scatter(case_parameters["chi_optimum_normalized"], y, label="χ²", marker="^")
    axes[0].set_yticks(y, case_parameters["parameter"])
    axes[0].set_xlim(-0.03, 1.03)
    axes[0].set_xlabel("Position dans la plage autorisée")
    axes[0].set_title("Paramètres")
    axes[0].legend()

    x = np.arange(len(case_fit))
    width = 0.25
    axes[1].bar(
        x - width,
        case_fit["published_residual_sigma"],
        width,
        label="publié",
    )
    axes[1].bar(x, case_fit["l1_residual_sigma"], width, label="L1")
    axes[1].bar(
        x + width,
        case_fit["chi_residual_sigma"],
        width,
        label="χ²",
    )
    axes[1].axhline(0.0, color="black", linewidth=0.8)
    axes[1].set_xticks(x, case_fit["tracer"], rotation=25)
    axes[1].set_ylabel("Résidu modèle–observation (σ)")
    axes[1].set_title("Concentrations")
    axes[1].legend()
    figure.suptitle(f"Classe {row['deterministic_class']} — {key}")
    figure.tight_layout()
    filename = f"archetype_{row['deterministic_class']}_{key}.png"
    figure.savefig(output / filename, dpi=180)
    plt.close(figure)
    return filename


def _pct(number: int, total: int) -> str:
    return f"{100.0 * number / total:.1f} %".replace(".", ",")


def _build_report(
    frame: pd.DataFrame,
    parameters: pd.DataFrame,
    tracer_fit: pd.DataFrame,
    archetypes: pd.DataFrame,
    by_cause: pd.DataFrame,
    by_lpm: pd.DataFrame,
    by_tracer: pd.DataFrame,
    unavailable: pd.DataFrame,
    output: Path,
    report: Path,
) -> None:
    n = len(frame)
    class_counts = frame["deterministic_class"].value_counts().sort_index()
    both_1 = int(frame["both_parameters_within_1pct"].sum())
    both_5 = int(frame["both_parameters_within_5pct"].sum())
    agree_1 = int(frame["objectives_agree_within_1pct"].sum())
    large = int(frame["large_parameter_shift"].sum())
    objective = int(frame["objective_divergent"].sum())
    direct_rms = int((frame["direct_rms_sigma"] <= 0.25).sum())
    direct_strict = int((frame["direct_grade"] == "C0 — équivalence stricte").sum())
    published_fit = int((frame["published_rms_sigma"] <= 0.25).sum())
    l1_fit = int((frame["l1_optimum_rms_sigma"] <= 0.25).sum())
    chi_fit = int((frame["chi_optimum_rms_sigma"] <= 0.25).sum())
    l1_close = int(frame["l1_concentrations_close"].sum())
    chi_close = int(frame["chi_concentrations_close"].sum())
    prefix = output.name

    cause_table = by_cause.rename(
        columns={
            "causal_label": "origine",
            "class_a_n": "classe A",
            "both_within_5pct_n": "deux objectifs ≤ 5 %",
            "large_shift_n": "déplacement > 5 %",
            "objective_divergent_n": "L1/χ² divergents",
            "l1_concentrations_close_n": "concentrations L1 proches",
        }
    )
    lpm_table = by_lpm.loc[by_lpm["n"] >= 10].copy()
    lpm_table = lpm_table.sort_values("large_shift_pct", ascending=False).rename(
        columns={
            "large_shift_pct": "> 5 % (%)",
            "objective_divergent_pct": "L1/χ² divergents (%)",
            "l1_concentrations_close_pct": "concentrations proches (%)",
        }
    )
    tracer_table = by_tracer.loc[by_tracer["n"] >= 20].copy()
    tracer_table = tracer_table.sort_values(
        "large_shift_pct", ascending=False
    ).rename(
        columns={
            "large_shift_pct": "> 5 % (%)",
            "objective_divergent_pct": "L1/χ² divergents (%)",
            "l1_concentrations_close_pct": "concentrations proches (%)",
        }
    )
    priority = frame.sort_values(
        [
            "priority_rank",
            "maximum_parameter_distance",
            "l1_archive_rms_sigma",
        ],
        ascending=[True, False, False],
    ).head(20)
    priority_table = priority[
        [
            "candidate_key",
            "review_priority",
            "deterministic_class",
            "lpm_name",
            "tracers",
            "maximum_parameter_distance",
            "l1_archive_rms_sigma",
            "quadrant",
        ]
    ].copy()
    priority_table["maximum_parameter_distance"] *= 100.0
    priority_table = priority_table.rename(
        columns={
            "candidate_key": "cas",
            "review_priority": "priorité",
            "deterministic_class": "classe",
            "lpm_name": "LPM",
            "tracers": "traceurs",
            "maximum_parameter_distance": "distance max (%)",
            "l1_archive_rms_sigma": "L1–archive RMS (σ)",
        }
    )

    lines = [
        "# Analyse complète des 900 optimisations directes TracerLPM",
        "",
        "## Conclusion principale",
        "",
        (
            f"Les résultats directs couvrent **{n} cas sur 1 138**. Les "
            f"concentrations TracerLPM sont reproduites au point publié sous "
            f"0,25 σ RMS dans **{direct_rms}/{n}** cas. Pour les paramètres, "
            f"les minima L1 et χ² restent tous deux à moins de 5 % des plages "
            f"publiées dans **{both_5}/{n} ({_pct(both_5, n)})** cas ; "
            f"**{large}/{n} ({_pct(large, n)})** demandent donc une analyse "
            "paramétrique ciblée."
        ),
        "",
        "Cette conclusion repose sur les calculs effectivement terminés, et non sur une extrapolation des 705 premiers cas.",
        "",
        f"![Périmètre]({prefix}/figures/portfolio_1138.png)",
        "",
        "## 1. Périmètre exact",
        "",
        "| statut | nombre | interprétation |",
        "|---|---:|---|",
        "| Rejoués et optimisés directement | 900 | 705 cas initiaux + 195 cas après restitution des conventions historiques |",
        "| Références composites | 202 | réalisations et poids individuels non publiés ; pas de cible forward unique |",
        "| Cibles d’archive incohérentes | 36 | 23 poids/valeurs internes manquants et 13 χ² incompatibles avec le traceur dominant annoncé |",
        "| **Total** | **1 138** | inventaire consolidé |",
        "",
        "Les 238 cas non rejouables ne sont pas classés comme échecs de PyAges : l’archive ne fournit pas une cible individuelle suffisante pour appliquer le même test.",
        "",
        "## 2. Ce qui est testé",
        "",
        "Quatre comparaisons sont maintenues séparées :",
        "",
        "1. **Rejouabilité** : existe-t-il une cible TracerLPM individuelle et auto-cohérente ?",
        "2. **Forward** : aux paramètres publiés, PyAges reproduit-il la concentration archivée ?",
        "3. **Paramètres** : une optimisation multi-départ L1 et une optimisation multi-départ χ² retrouvent-elles les paramètres publiés ?",
        "4. **Prédiction et ajustement** : les concentrations aux minima restent-elles proches de TracerLPM, et proches des observations ?",
        "",
        "La distance paramétrique est une RMS des écarts divisés par la largeur de chaque plage autorisée. Une distance de 0,05 signifie donc 5 % de la plage, pas 5 % de la valeur du paramètre.",
        "",
        "### 2.1 Ce qui a été changé numériquement pour reproduire TracerLPM",
        "",
        "Les 195 cas ajoutés aux 705 premiers n’ont pas été obtenus en modifiant les paramètres publiés ni la définition scientifique des LPM. Ils ont été rejoués en restituant des conventions numériques historiques qui n’étaient pas celles du calcul PyAges continu par défaut :",
        "",
        "| mécanisme restitué | cas supplémentaires | différence par rapport au calcul PyAges standard |",
        "|---|---:|---|",
        "| Chroniques par cellules | 156 | `sampling=left_cell` maintient la valeur d’un nœud jusqu’au suivant, au lieu d’interpoler linéairement ; `outside_oldest=extend_oldest` prolonge la plus ancienne valeur au lieu d’imposer zéro avant le premier nœud. |",
        "| Valeur physique d’UZ | 6 | utilisation du délai UZ réellement archivé et employé par le calcul, avec les mêmes conventions de chronique, plutôt qu’une valeur reconstruite. |",
        "| Conventions internes de `DM_VB` | 33 | backend `legacy_tracerlpm_dm` : pas interne de 1/12 an si `DP < 1`, sinon 1/24 an, rabattement de la date sur la grille, évaluation aux milieux des cellules — y compris pour ³He(trit) — et critère d’arrêt historique. |",
        "| **Total** | **195** | **195/195 cas reproduits sous 0,25 σ RMS sans changer les paramètres archivés.** |",
        "",
        f"![Mécanismes de compatibilité]({prefix}/figures/compatibility_mechanisms_195.png)",
        "",
        "Pour `DM_VB`, la concordance 33/33 constitue une preuve très forte du mécanisme, mais pas une certification bit à bit de l’ancien binaire XLL : le backend est une réimplémentation statique des conventions documentées dans le VBA TracerLPM 1.1.",
        "",
        "Ces changements ne redéfinissent ni la variance du modèle de dispersion, ni les demi-vies, ni les chroniques sources. Ils changent la **réalisation numérique** de la convolution. Avec des incertitudes faibles ou une chronique très variable, cette seule différence peut produire plusieurs σ d’écart.",
        "",
        "### 2.2 Ce que cela change ici — et ce que cela ne change pas",
        "",
        "| contexte | règle à appliquer | conséquence |",
        "|---|---|---|",
        "| Reproduction de l’archive TracerLPM | activer explicitement les conventions historiques nécessaires | la cible, la fonction objectif, l’optimisation directe et un éventuel MCMC comparent exactement le même forward historique |",
        "| Nouvelle étude PyAges | conserver le backend continu et les valeurs par défaut `linear` + `zero`, sauf justification scientifique contraire | le calcul standard reste la représentation mathématique moderne ; il n’est pas silencieusement remplacé par le mode legacy |",
        "| Comparaison entre campagnes | archiver le backend, la politique de chronique et l’UZ effectivement utilisés | deux minima ne sont comparables que s’ils optimisent la même fonction objectif |",
        "",
        "Configuration de provenance employée pour la campagne historique :",
        "",
        "```yaml",
        "tracerlpm_compatibility:",
        "  sampling: left_cell",
        "  outside_oldest: extend_oldest",
        "  integration_backend: legacy_tracerlpm_dm",
        "  uz_value: physical",
        "```",
        "",
        "Le backend historique est donc un **mode de compatibilité explicite**, et non une correction générale du forward PyAges. Il ne doit jamais être sélectionné automatiquement parce qu’un fichier ou un modèle paraît ancien.",
        "",
        "Dans le portefeuille consolidé, les 705 premiers cas n’avaient pas besoin de cette restitution ; elle est appliquée aux 195 cas historiques ajoutés. Le manifeste de la campagne MCMC correspondante déclare bien les quatre options ci-dessus : le MCMC en cours évalue donc le même forward que l’optimisation directe de ces 195 cas.",
        "",
        "Enfin, l’optimisation explore parfois des dispersions presque nulles qui demanderaient des grilles numériquement déraisonnables. Le mode legacy limite désormais ces grilles et rejette proprement ces propositions. Dans les campagnes d’inversion seulement, `penalize_convolution_errors=True` transforme ce rejet en grande pénalité objective afin que l’optimiseur continue ; l’API stricte conserve l’exception. Cette sécurité change le traitement des propositions invalides, pas la valeur du forward pour les propositions valides.",
        "",
        "## 3. Résultats sur les paramètres",
        "",
        f"- deux minima à moins de 1 % du point publié : **{both_1}/{n}** ({_pct(both_1, n)}) ;",
        f"- deux minima à moins de 5 % : **{both_5}/{n}** ({_pct(both_5, n)}) ;",
        f"- au moins un minimum au-delà de 5 % : **{large}/{n}** ({_pct(large, n)}) ;",
        f"- minima L1 et χ² mutuellement distants de moins de 1 % : **{agree_1}/{n}** ({_pct(agree_1, n)}) ;",
        f"- dépendance à l’objectif supérieure à 1 % : **{objective}/{n}** ({_pct(objective, n)}).",
        "",
        "Bandes selon le plus éloigné des deux minima :",
        "",
    ]
    parameter_bands = (
        frame["parameter_band"]
        .value_counts()
        .reindex(PARAMETER_BANDS, fill_value=0)
        .rename_axis("bande")
        .reset_index(name="N")
    )
    lines.extend(_markdown_table(parameter_bands, ["bande", "N"]))
    lines.extend(
        [
            "",
            f"![Distances paramétriques]({prefix}/figures/parameter_distances_900.png)",
            "",
            "### Classification A–G",
            "",
            f"![Classes]({prefix}/figures/classes_900.png)",
            "",
            "| classe | nombre | sens |",
            "|---|---:|---|",
        ]
    )
    for code, count in class_counts.items():
        lines.append(f"| {code} | {count} | {CLASS_LABELS[code]} |")
    lines.extend(
        [
            "",
            "La classe A est volontairement stricte : les deux minima doivent être proches du point publié **et** proches l’un de l’autre. C’est pourquoi son effectif n’est pas exactement égal au simple compteur ‘deux objectifs sous 1 %’.",
            "",
            "## 4. Résultats sur les concentrations",
            "",
            "### 4.1 Reproduction du forward",
            "",
            f"Le critère historique de 0,25 σ RMS est satisfait dans **{direct_rms}/{n}** cas. Le contrôle multicritère plus strict — RMS, pire traceur et écart relatif — est satisfait sans avertissement dans **{direct_strict}/{n}** cas. Les quatre autres restent sous 0,25 σ RMS mais dépassent au moins une limite locale ou relative.",
            "",
            "### 4.2 Concentrations après optimisation",
            "",
            f"Par rapport aux concentrations TracerLPM archivées, le minimum L1 reste dans la zone stricte ou acceptable dans **{l1_close}/{n}** cas ({_pct(l1_close, n)}), et le minimum χ² dans **{chi_close}/{n}** cas ({_pct(chi_close, n)}).",
            "",
            "Le test ‘proche’ combine RMS ≤ 1 σ, pire traceur ≤ 2 σ, RMS relative symétrique ≤ 10 % et maximum relatif ≤ 20 %. Il ne dépend donc pas d’un seul seuil en σ.",
            "",
            "### 4.3 Ajustement aux observations",
            "",
            f"Sous 0,25 σ RMS modèle–observations : **{published_fit}/{n}** au point publié, **{l1_fit}/{n}** au minimum L1 et **{chi_fit}/{n}** au minimum χ². Le χ² améliore logiquement cette métrique plus souvent ; la L1 minimise un autre critère.",
            "",
            f"![Ajustement aux observations]({prefix}/figures/observation_fit_900.png)",
            "",
            "### 4.4 Lecture conjointe paramètres–concentrations",
            "",
        ]
    )
    quadrant_counts = (
        frame["quadrant"]
        .value_counts()
        .sort_index()
        .rename_axis("quadrant")
        .reset_index(name="N")
    )
    lines.extend(_markdown_table(quadrant_counts, ["quadrant", "N"]))
    lines.extend(
        [
            "",
            f"![Quadrants]({prefix}/figures/quadrants_900.png)",
            "",
            "Q2 correspond au cas classique de non-unicité : les paramètres changent mais les concentrations restent voisines. Q3 correspond à une forte sensibilité prédictive malgré des paramètres proches. Q4 concentre les divergences les plus substantielles.",
            "",
            "## 5. Résultats selon l’origine du cas",
            "",
        ]
    )
    lines.extend(
        _markdown_table(
            cause_table,
            [
                "origine",
                "n",
                "classe A",
                "deux objectifs ≤ 5 %",
                "déplacement > 5 %",
                "L1/χ² divergents",
                "concentrations L1 proches",
            ],
        )
    )
    lines.extend(
        [
            "",
            "## 6. LPM et traceurs associés aux cas difficiles",
            "",
            "Les tableaux suivants décrivent des associations. Ils ne démontrent pas qu’un traceur est fautif, car traceurs, LPM, plages de paramètres et sites ne sont pas distribués indépendamment.",
            "",
            "### Par LPM",
            "",
        ]
    )
    lines.extend(
        _markdown_table(
            lpm_table,
            [
                "lpm_name",
                "n",
                "> 5 % (%)",
                "L1/χ² divergents (%)",
                "concentrations proches (%)",
            ],
        )
    )
    lines.extend(["", "### Par présence de traceur", ""])
    lines.extend(
        _markdown_table(
            tracer_table,
            [
                "tracer",
                "n",
                "> 5 % (%)",
                "L1/χ² divergents (%)",
                "concentrations proches (%)",
            ],
        )
    )
    lines.extend(
        [
            "",
            f"![Signaux par LPM et traceur]({prefix}/figures/risk_by_lpm_tracer.png)",
            "",
            "Le signal principal est porté par `BMM-DM-DM` et par les jeux comprenant SF6, 3H ou 3He(trit). Cette surreprésentation doit être testée à structure de modèle et site comparables avant toute conclusion causale.",
            "",
            "## 7. Cas à examiner en priorité",
            "",
            "La priorité R1 regroupe la classe G et le quadrant Q4. R2 regroupe les autres déplacements importants, divergences d’objectif ou divergences prédictives. R3 est un contrôle numérique ; il ne signifie pas que le résultat est faux.",
            "",
        ]
    )
    lines.extend(
        _markdown_table(
            priority_table,
            [
                "cas",
                "priorité",
                "classe",
                "LPM",
                "traceurs",
                "distance max (%)",
                "L1–archive RMS (σ)",
                "quadrant",
            ],
        )
    )
    lines.extend(
        [
            "",
            "La liste exhaustive est fournie dans `priority_cases_900.csv`.",
            "",
            "## 8. Cas emblématiques par classe",
            "",
            "Chaque cas est choisi près du profil médian de sa classe dans l’espace : distance au publié, séparation L1–χ² et distance prédictive L1–archive. Il illustre sa classe ; il ne remplace pas l’inventaire exhaustif.",
            "",
        ]
    )
    for archetype in archetypes.itertuples(index=False):
        key = str(archetype.candidate_key)
        filename = str(archetype.figure)
        lines.extend(
            [
                f"### Classe {archetype.deterministic_class} — `{key}`",
                "",
                f"- origine : {archetype.causal_label} ;",
                f"- LPM : `{archetype.lpm_name}` ; traceurs : `{archetype.tracers}` ;",
                f"- distance publié → L1 : {_format_number(archetype.l1_distance_to_published)} ;",
                f"- distance publié → χ² : {_format_number(archetype.chi_distance_to_published)} ;",
                f"- distance L1 → χ² : {_format_number(archetype.l1_distance_to_chi)} ;",
                f"- quadrant : {archetype.quadrant}.",
                "",
                f"![Cas {key}]({prefix}/figures/{filename})",
                "",
                "Paramètres :",
                "",
            ]
        )
        case_parameters = parameters.loc[
            parameters["candidate_key"] == key,
            [
                "parameter",
                "lower",
                "upper",
                "published",
                "l1_optimum",
                "chi_optimum",
            ],
        ]
        lines.extend(
            _markdown_table(
                case_parameters,
                [
                    "parameter",
                    "lower",
                    "upper",
                    "published",
                    "l1_optimum",
                    "chi_optimum",
                ],
            )
        )
        lines.extend(["", "Concentrations :", ""])
        case_fit = tracer_fit.loc[
            tracer_fit["candidate_key"] == key,
            [
                "tracer",
                "observed",
                "archived_modeled",
                "published_modeled",
                "l1_optimum_modeled",
                "chi_optimum_modeled",
                "published_residual_sigma",
                "l1_residual_sigma",
                "chi_residual_sigma",
            ],
        ]
        lines.extend(
            _markdown_table(
                case_fit,
                [
                    "tracer",
                    "observed",
                    "archived_modeled",
                    "published_modeled",
                    "l1_optimum_modeled",
                    "chi_optimum_modeled",
                    "published_residual_sigma",
                    "l1_residual_sigma",
                    "chi_residual_sigma",
                ],
            )
        )
        lines.append("")

    runtime_columns = [
        "l1_lbfgsb_runtime_seconds",
        "l1_powell_runtime_seconds",
        "chi_lbfgsb_runtime_seconds",
        "chi_powell_runtime_seconds",
    ]
    runtime_hours = float(frame[runtime_columns].fillna(0.0).sum().sum()) / 3600.0
    lines.extend(
        [
            "## 9. Temps de calcul",
            "",
            f"Les temps enregistrés par les optimiseurs totalisent **{runtime_hours:.2f} h** cumulées. Ils incluent les résultats réutilisés pour la cohorte des 705 et ne doivent donc pas être confondus avec le temps mur de la dernière commande.",
            "",
            "- assemblage des 705 cas : 36,1 min de temps mur sur six processus, avec réutilisation de 57 résultats L1 et 684 résultats χ² compatibles ;",
            "- calcul complet des 195 cas corrigés : 4,14 h de temps mur sur huit processus, puis reprise isolée d’un cas en 43 s ;",
            "- la L1 représente la majorité du coût enregistré, car sa surface non différentiable demande davantage d’exploration.",
            "",
            f"![Temps des optimiseurs]({prefix}/figures/runtime_optimizers_900.png)",
            "",
            "## 10. Ce que l’on peut conclure",
            "",
            "- La compatibilité forward est démontrée pour 900 cibles individuelles, avec quatre avertissements seulement sous le contrôle multicritère strict.",
            f"- La récupération paramétrique est forte dans {both_5}/{n} cas ; les {large} autres ne doivent pas être masqués par le seul accord des concentrations.",
            "- Les différences restantes sont majoritairement compatibles avec non-identifiabilité, compensation paramétrique, dépendance à la fonction objectif ou minimum de bord ; elles ne constituent pas automatiquement un défaut du forward.",
            "- Les 202 composites et 36 archives incohérentes requièrent des informations TracerLPM supplémentaires, pas une nouvelle optimisation PyAges à cible inchangée.",
            "- Aucun nouveau MCMC n’est utilisé pour déclarer ces 900 cas corrects. Les conclusions présentes sont déterministes ; les MCMC qualifiés existants peuvent être réutilisés séparément pour l’incertitude.",
            "",
            "## 11. Actions proposées",
            "",
            "1. examiner les cas R1 en traçant les profils L1 et χ² autour des deux minima ;",
            "2. séparer, parmi les déplacements > 5 %, les vallées plates des minima réellement distincts par un profilage unidimensionnel des paramètres dominants ;",
            "3. contrôler les signaux BMM-DM-DM/SF6/3H à site et dimension comparables avant de modifier un forward ;",
            "4. ne relancer un MCMC que lorsque le minimum déterministe visé et la fonction objectif ont été choisis ;",
            "5. demander les réalisations et poids individuels des 202 composites, puis les poids/valeurs internes des 36 archives incohérentes.",
            "",
            "## 12. Fichiers produits",
            "",
            f"- `{prefix}/case_analysis_900.csv` : inventaire exhaustif par cas ;",
            f"- `{prefix}/parameter_analysis_900.csv` : inventaire par paramètre ;",
            f"- `{prefix}/tracer_fit_900.csv` : inventaire par concentration ;",
            f"- `{prefix}/priority_cases_900.csv` : triage exhaustif ;",
            f"- `{prefix}/unavailable_cases_238.csv` : 202 composites et 36 archives incohérentes ;",
            f"- `{prefix}/by_causal_origin.csv`, `by_lpm.csv`, `by_tracer_presence.csv` : statistiques groupées ;",
            f"- `{prefix}/archetypes_900.csv` : sept cas emblématiques ;",
            f"- `{prefix}/summary.json` : synthèse machine-readable.",
            "",
        ]
    )
    report.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    args = _arguments()
    root = args.audit_root.resolve()
    legacy_run = (
        args.legacy_run.resolve()
        if args.legacy_run is not None
        else _latest_legacy_run(root)
    )
    output = args.output_directory.resolve()
    report = args.report.resolve()
    figures = output / "figures"
    figures.mkdir(parents=True, exist_ok=True)

    cases = _load_cases(root, legacy_run)
    tracer_fit = _load_tracer_fit(root, legacy_run)
    tracer_metrics = _aggregate_tracer_metrics(tracer_fit)
    duplicated_metrics = (
        set(cases.columns) & set(tracer_metrics.columns)
    ) - {"candidate_key"}
    frame = cases.drop(columns=sorted(duplicated_metrics)).merge(
        tracer_metrics, on="candidate_key", how="left", validate="one_to_one"
    )
    frame["l1_concentrations_close"] = frame["l1_archive_grade"].isin(
        ["C0 — équivalence stricte", "C1 — proximité acceptable"]
    )
    frame["chi_concentrations_close"] = frame["chi_archive_grade"].isin(
        ["C0 — équivalence stricte", "C1 — proximité acceptable"]
    )
    frame["quadrant"] = frame.apply(_quadrant, axis=1)
    frame["review_priority"] = frame.apply(_priority, axis=1)
    priority_order = {
        "R1 — examiner en premier": 1,
        "R2 — analyse ciblée": 2,
        "R3 — contrôle numérique": 3,
        "R0 — aucun signal direct": 4,
    }
    frame["priority_rank"] = frame["review_priority"].map(priority_order)
    parameters = _load_parameters(root, legacy_run)

    classification = pd.read_csv(root / "deep_root_cause_classification_433.csv")
    unavailable = classification.loc[
        classification["causal_class"].isin(
            ["A_reference_composite", "E_archive_target_internally_unreconciled"]
        )
    ].copy()
    if len(unavailable) != 238:
        raise ValueError(f"Expected 238 unavailable cases, found {len(unavailable)}")

    by_cause = _group_summary(frame, "causal_label")
    by_lpm = _group_summary(frame, "lpm_name")
    by_tracer = _tracer_presence_summary(frame)
    by_tracer_set = _group_summary(frame, "tracers")
    by_cohort = _group_summary(frame, "cohort")
    archetypes = _select_archetypes(frame)

    _plot_portfolio(figures)
    _plot_compatibility_mechanisms(figures)
    _plot_classes(frame, figures)
    _plot_parameter_scatter(frame, figures)
    _plot_quadrants(frame, figures)
    _plot_observation_fit(frame, figures)
    _plot_runtime(frame, figures)
    _plot_risk_groups(by_lpm, by_tracer, figures)
    figure_names = []
    for _, row in archetypes.iterrows():
        figure_names.append(
            _plot_archetype(row, parameters, tracer_fit, figures)
        )
    archetypes = archetypes.copy()
    archetypes["figure"] = figure_names

    frame.to_csv(output / "case_analysis_900.csv", index=False)
    parameters.to_csv(output / "parameter_analysis_900.csv", index=False)
    tracer_fit.to_csv(output / "tracer_fit_900.csv", index=False)
    frame.sort_values(
        ["priority_rank", "maximum_parameter_distance"],
        ascending=[True, False],
    ).to_csv(output / "priority_cases_900.csv", index=False)
    unavailable.to_csv(output / "unavailable_cases_238.csv", index=False)
    by_cause.to_csv(output / "by_causal_origin.csv", index=False)
    by_lpm.to_csv(output / "by_lpm.csv", index=False)
    by_tracer.to_csv(output / "by_tracer_presence.csv", index=False)
    by_tracer_set.to_csv(output / "by_tracer_set.csv", index=False)
    by_cohort.to_csv(output / "by_cohort.csv", index=False)
    archetypes.to_csv(output / "archetypes_900.csv", index=False)

    _build_report(
        frame,
        parameters,
        tracer_fit,
        archetypes,
        by_cause,
        by_lpm,
        by_tracer,
        unavailable,
        output,
        report,
    )

    runtime_columns = [
        "l1_lbfgsb_runtime_seconds",
        "l1_powell_runtime_seconds",
        "chi_lbfgsb_runtime_seconds",
        "chi_powell_runtime_seconds",
    ]
    summary = {
        "n_inventory": 1138,
        "n_direct": len(frame),
        "n_composite_unavailable": int(
            (unavailable["causal_class"] == "A_reference_composite").sum()
        ),
        "n_archive_incoherent": int(
            (
                unavailable["causal_class"]
                == "E_archive_target_internally_unreconciled"
            ).sum()
        ),
        "class_counts": {
            str(key): int(value)
            for key, value in frame["deterministic_class"]
            .value_counts()
            .sort_index()
            .items()
        },
        "both_objectives_within_1pct": int(
            frame["both_parameters_within_1pct"].sum()
        ),
        "both_objectives_within_5pct": int(
            frame["both_parameters_within_5pct"].sum()
        ),
        "large_parameter_shift": int(frame["large_parameter_shift"].sum()),
        "objectives_agree_within_1pct": int(
            frame["objectives_agree_within_1pct"].sum()
        ),
        "objective_divergent": int(frame["objective_divergent"].sum()),
        "direct_forward_under_0p25_sigma": int(
            (frame["direct_rms_sigma"] <= 0.25).sum()
        ),
        "direct_multimetric_strict": int(
            (frame["direct_grade"] == "C0 — équivalence stricte").sum()
        ),
        "l1_concentrations_close": int(frame["l1_concentrations_close"].sum()),
        "chi_concentrations_close": int(frame["chi_concentrations_close"].sum()),
        "published_fit_under_0p25_sigma": int(
            (frame["published_rms_sigma"] <= 0.25).sum()
        ),
        "l1_fit_under_0p25_sigma": int(
            (frame["l1_optimum_rms_sigma"] <= 0.25).sum()
        ),
        "chi_fit_under_0p25_sigma": int(
            (frame["chi_optimum_rms_sigma"] <= 0.25).sum()
        ),
        "quadrant_counts": {
            str(key): int(value)
            for key, value in frame["quadrant"].value_counts().items()
        },
        "priority_counts": {
            str(key): int(value)
            for key, value in frame["review_priority"].value_counts().items()
        },
        "compatibility_mechanisms": {
            "history_left_cell_extend_oldest": 156,
            "physical_uz_plus_history": 6,
            "legacy_tracerlpm_dm": 33,
            "total": 195,
        },
        "compatibility_is_opt_in": True,
        "recorded_optimizer_runtime_hours": float(
            frame[runtime_columns].fillna(0.0).sum().sum()
        )
        / 3600.0,
        "legacy_run": str(legacy_run),
        "report": str(report),
    }
    (output / "summary.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(json.dumps(summary, ensure_ascii=False))


if __name__ == "__main__":
    main()
