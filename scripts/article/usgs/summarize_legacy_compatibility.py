# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1
# pyright: reportArgumentType=false

"""Summarize deterministic optimization of corrected TracerLPM cases."""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any, Mapping, cast

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

DISTANCE_CLOSE = 0.01
DISTANCE_MODERATE = 0.05
BOUNDARY_FRACTION = 0.025

CLASS_LABELS = {
    "A": "Point publié proche du minimum commun",
    "B": "Minimum commun voisin du point publié",
    "C": "Minimum commun déplacé",
    "D": "Déplacement propre au χ²",
    "E": "Déplacement propre à la L1",
    "F": "Dépendance modérée à la fonction objectif",
    "G": "Minima L1 et χ² distincts",
}


def _safe_ratio(numerator: float, denominator: float) -> float:
    if not math.isfinite(numerator) or not math.isfinite(denominator):
        return math.nan
    if denominator == 0.0:
        return 0.0 if numerator == 0.0 else math.inf
    return numerator / denominator


def _primary_class(dl1: float, dchi: float, d12: float) -> tuple[str, str]:
    if d12 <= DISTANCE_CLOSE:
        if max(dl1, dchi) <= DISTANCE_CLOSE:
            code = "A"
        elif max(dl1, dchi) <= DISTANCE_MODERATE:
            code = "B"
        else:
            code = "C"
    elif dl1 <= DISTANCE_CLOSE and dchi > DISTANCE_CLOSE:
        code = "D"
    elif dchi <= DISTANCE_CLOSE and dl1 > DISTANCE_CLOSE:
        code = "E"
    elif max(dl1, dchi, d12) <= DISTANCE_MODERATE:
        code = "F"
    else:
        code = "G"
    return code, CLASS_LABELS[code]


def _optimizer_summary(
    payload: Mapping[str, Any],
    prefix: str,
) -> dict[str, Any]:
    def numeric(value: Any) -> float:
        try:
            return float(value)
        except (TypeError, ValueError):
            return math.nan

    values: dict[str, float] = {}
    successes: dict[str, bool] = {}
    evaluations: dict[str, float] = {}
    runtimes: dict[str, float] = {}
    for item in payload.get("optimizers", []):
        name = str(item.get("optimizer", "unknown"))
        values[name] = numeric(item.get("objective_value"))
        successes[name] = bool(item.get("success", False))
        evaluations[name] = numeric(item.get("evaluations"))
        runtimes[name] = numeric(item.get("runtime_seconds"))
    finite = [value for value in values.values() if math.isfinite(value)]
    if len(finite) >= 2:
        best = min(finite)
        worst = max(finite)
        tolerance = max(0.01 * max(abs(best), 1.0e-6), 1.0e-10)
        agreement = worst - best <= tolerance
    else:
        best = finite[0] if finite else math.nan
        worst = best
        agreement = False
    return {
        f"{prefix}_optimizer_agreement": agreement,
        f"{prefix}_optimizer_best": best,
        f"{prefix}_optimizer_worst": worst,
        f"{prefix}_optimizer_spread": worst - best,
        f"{prefix}_lbfgsb_value": values.get("l-bfgs-b", math.nan),
        f"{prefix}_powell_value": values.get("powell", math.nan),
        f"{prefix}_lbfgsb_success": successes.get("l-bfgs-b", False),
        f"{prefix}_powell_success": successes.get("powell", False),
        f"{prefix}_lbfgsb_evaluations": evaluations.get("l-bfgs-b", math.nan),
        f"{prefix}_powell_evaluations": evaluations.get("powell", math.nan),
        f"{prefix}_lbfgsb_runtime_seconds": runtimes.get("l-bfgs-b", math.nan),
        f"{prefix}_powell_runtime_seconds": runtimes.get("powell", math.nan),
    }


def _load_results(
    run_directory: Path,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    selection = pd.read_csv(run_directory / "selection_195.csv")
    expected = len(selection)
    paths = sorted((run_directory / "results").glob("*/result.json"))
    if len(paths) != expected:
        raise RuntimeError(f"expected {expected} completed results, found {len(paths)}")

    rows: list[dict[str, Any]] = []
    parameter_rows: list[dict[str, Any]] = []
    tracer_frames: list[pd.DataFrame] = []
    for path in paths:
        payload = json.loads(path.read_text(encoding="utf-8"))
        if payload.get("status") != "success":
            raise RuntimeError(f"non-success result: {path}")
        l1 = payload["objectives"]["relative_l1"]
        chi = payload["objectives"]["chi_square"]
        scores = payload["scores"]
        distances = payload["parameter_distances"]
        boundaries = payload["boundary_fractions"]
        dl1 = float(distances["l1_to_published"])
        dchi = float(distances["chi_to_published"])
        d12 = float(distances["l1_to_chi"])
        code, label = _primary_class(dl1, dchi, d12)
        l1_optimizer = _optimizer_summary(l1, "l1")
        chi_optimizer = _optimizer_summary(chi, "chi")
        l1_boundary = float(boundaries["relative_l1_optimum"]) <= BOUNDARY_FRACTION
        chi_boundary = float(boundaries["chi_square_optimum"]) <= BOUNDARY_FRACTION
        optimizer_disagreement = not bool(
            l1_optimizer["l1_optimizer_agreement"]
            and chi_optimizer["chi_optimizer_agreement"]
        )
        row = {
            "candidate_key": payload["candidate_key"],
            "causal_class": payload["causal_class"],
            "causal_label": payload["causal_label"],
            "lpm_name": payload["lpm_name"],
            "fit_type": payload["fit_type"],
            "input_variant": payload["input_variant"],
            "objective_reconciliation_status": payload[
                "objective_reconciliation_status"
            ],
            "n_observations": int(payload["n_observations"]),
            "n_free_parameters": int(payload["n_free_parameters"]),
            "nominal_degrees_of_freedom": int(payload["n_observations"])
            - int(payload["n_free_parameters"]),
            "tracers": "+".join(payload["tracers"]),
            "direct_rms_sigma": float(payload["direct_rms_sigma_recomputed"]),
            "published_l1_percent": float(scores["published"]["relative_l1_percent"]),
            "l1_at_l1_optimum_percent": float(
                scores["relative_l1_optimum"]["relative_l1_percent"]
            ),
            "l1_at_chi_optimum_percent": float(
                scores["chi_square_optimum"]["relative_l1_percent"]
            ),
            "published_chi_square": float(scores["published"]["chi_square"]),
            "chi_at_l1_optimum": float(scores["relative_l1_optimum"]["chi_square"]),
            "chi_at_chi_optimum": float(scores["chi_square_optimum"]["chi_square"]),
            "published_rms_sigma": float(
                scores["published"]["normalized_residual_rms"]
            ),
            "l1_optimum_rms_sigma": float(
                scores["relative_l1_optimum"]["normalized_residual_rms"]
            ),
            "chi_optimum_rms_sigma": float(
                scores["chi_square_optimum"]["normalized_residual_rms"]
            ),
            "l1_ratio_optimum_to_published": _safe_ratio(
                float(scores["relative_l1_optimum"]["relative_l1"]),
                float(scores["published"]["relative_l1"]),
            ),
            "chi_ratio_optimum_to_published": _safe_ratio(
                float(scores["chi_square_optimum"]["chi_square"]),
                float(scores["published"]["chi_square"]),
            ),
            "l1_distance_to_published": dl1,
            "chi_distance_to_published": dchi,
            "l1_distance_to_chi": d12,
            "maximum_parameter_shift": max(dl1, dchi),
            "published_boundary_fraction": float(boundaries["published"]),
            "l1_boundary_fraction": float(boundaries["relative_l1_optimum"]),
            "chi_boundary_fraction": float(boundaries["chi_square_optimum"]),
            "l1_boundary_contact": l1_boundary,
            "chi_boundary_contact": chi_boundary,
            "any_boundary_contact": l1_boundary or chi_boundary,
            "objective_divergent": d12 > DISTANCE_CLOSE,
            "large_parameter_shift": max(dl1, dchi) > DISTANCE_MODERATE,
            "optimizer_disagreement": optimizer_disagreement,
            "deterministic_class": code,
            "deterministic_class_label": label,
            "published_parameters_json": json.dumps(
                payload["published_parameters"], sort_keys=True
            ),
            "l1_parameters_json": json.dumps(l1["selected_parameters"], sort_keys=True),
            "chi_parameters_json": json.dumps(
                chi["selected_parameters"], sort_keys=True
            ),
            "wall_seconds_this_campaign": float(payload["wall_seconds_this_campaign"]),
            **l1_optimizer,
            **chi_optimizer,
        }
        row["needs_review"] = bool(
            row["objective_divergent"]
            or row["large_parameter_shift"]
            or row["any_boundary_contact"]
            or row["optimizer_disagreement"]
        )
        rows.append(row)

        for name in payload["free_parameters"]:
            lower, upper = payload["parameter_ranges"][name]
            width = float(upper) - float(lower)
            published = float(payload["published_parameters"][name])
            l1_value = float(l1["selected_parameters"][name])
            chi_value = float(chi["selected_parameters"][name])
            parameter_rows.append(
                {
                    "candidate_key": payload["candidate_key"],
                    "causal_class": payload["causal_class"],
                    "lpm_name": payload["lpm_name"],
                    "deterministic_class": code,
                    "parameter": name,
                    "lower": lower,
                    "upper": upper,
                    "published": published,
                    "l1_optimum": l1_value,
                    "chi_optimum": chi_value,
                    "l1_minus_published_range_fraction": (l1_value - published) / width,
                    "chi_minus_published_range_fraction": (chi_value - published)
                    / width,
                    "l1_minus_chi_range_fraction": (l1_value - chi_value) / width,
                }
            )
        tracer_frames.append(pd.read_csv(path.parent / "tracer_fit.csv"))

    return (
        pd.DataFrame(rows).sort_values("candidate_key").reset_index(drop=True),
        pd.DataFrame(parameter_rows),
        pd.concat(tracer_frames, ignore_index=True),
    )


def _aggregate(frame: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    rows: list[dict[str, Any]] = []
    grouped = frame.groupby(columns, dropna=False, sort=False)
    for key, group in grouped:
        keys = key if isinstance(key, tuple) else (key,)
        row = dict(zip(columns, keys, strict=True))
        row.update(
            {
                "n": len(group),
                "class_a_n": int((group["deterministic_class"] == "A").sum()),
                "both_within_1pct_n": int(
                    (
                        (group["l1_distance_to_published"] <= DISTANCE_CLOSE)
                        & (group["chi_distance_to_published"] <= DISTANCE_CLOSE)
                    ).sum()
                ),
                "both_within_5pct_n": int(
                    (
                        (group["l1_distance_to_published"] <= DISTANCE_MODERATE)
                        & (group["chi_distance_to_published"] <= DISTANCE_MODERATE)
                    ).sum()
                ),
                "objectives_agree_1pct_n": int(
                    (group["l1_distance_to_chi"] <= DISTANCE_CLOSE).sum()
                ),
                "l1_concentration_under_0p25sigma_n": int(
                    (group["l1_optimum_rms_sigma"] <= 0.25).sum()
                ),
                "chi_concentration_under_0p25sigma_n": int(
                    (group["chi_optimum_rms_sigma"] <= 0.25).sum()
                ),
                "needs_review_n": int(group["needs_review"].sum()),
                "median_l1_distance": float(group["l1_distance_to_published"].median()),
                "median_chi_distance": float(
                    group["chi_distance_to_published"].median()
                ),
                "median_runtime_seconds": float(
                    group["wall_seconds_this_campaign"].median()
                ),
                "total_runtime_seconds": float(
                    group["wall_seconds_this_campaign"].sum()
                ),
            }
        )
        rows.append(row)
    return pd.DataFrame(rows)


def _select_archetypes(frame: pd.DataFrame) -> pd.DataFrame:
    chosen: list[pd.Series] = []
    for _, group in frame.groupby("deterministic_class", sort=True):
        target = float(group["maximum_parameter_shift"].median())
        index = (group["maximum_parameter_shift"] - target).abs().idxmin()
        chosen.append(frame.loc[index])
    return pd.DataFrame(chosen).sort_values("deterministic_class")


def _plots(frame: pd.DataFrame, figures: Path) -> None:
    figures.mkdir(parents=True, exist_ok=True)
    colors = {
        "B_history_cells_and_oldest_boundary": "#4C78A8",
        "C_uz_physical_value_and_history_cells": "#F58518",
        "D_dm_vba_internal_grid": "#54A24B",
    }

    counts = frame["deterministic_class"].value_counts().sort_index()
    fig, axis = plt.subplots(figsize=(8.0, 4.5))
    bars = axis.bar(
        counts.index.to_numpy(), counts.to_numpy(dtype=float), color="#4C78A8"
    )
    axis.bar_label(bars)
    axis.set_xlabel("Classe de récupération des paramètres")
    axis.set_ylabel("Nombre de cas")
    axis.set_title("Classification déterministe des 195 cas corrigés")
    fig.tight_layout()
    fig.savefig(figures / "deterministic_classes.png", dpi=180)
    plt.close(fig)

    fig, axis = plt.subplots(figsize=(6.8, 6.0))
    floor = 1.0e-7
    for causal_class, group in frame.groupby("causal_class"):
        causal_class_name = str(causal_class)
        axis.scatter(
            np.maximum(group["l1_distance_to_published"], floor),
            np.maximum(group["chi_distance_to_published"], floor),
            s=30,
            alpha=0.75,
            label=group["causal_label"].iloc[0],
            color=colors.get(causal_class_name),
        )
    for value, style in ((DISTANCE_CLOSE, "--"), (DISTANCE_MODERATE, ":")):
        axis.axvline(value, color="#555555", linestyle=style, linewidth=1)
        axis.axhline(value, color="#555555", linestyle=style, linewidth=1)
    axis.set_xscale("log")
    axis.set_yscale("log")
    axis.set_xlabel("Distance paramètres publiés → minimum L1")
    axis.set_ylabel("Distance paramètres publiés → minimum χ²")
    axis.set_title("Proximité des paramètres, normalisée par leur plage")
    axis.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(figures / "parameter_distance_scatter.png", dpi=180)
    plt.close(fig)

    fig, axis = plt.subplots(figsize=(6.8, 6.0))
    floor = 1.0e-10
    axis.scatter(
        np.maximum(frame["published_rms_sigma"], floor),
        np.maximum(frame["l1_optimum_rms_sigma"], floor),
        s=28,
        alpha=0.65,
        label="minimum L1",
        color="#4C78A8",
    )
    axis.scatter(
        np.maximum(frame["published_rms_sigma"], floor),
        np.maximum(frame["chi_optimum_rms_sigma"], floor),
        s=28,
        alpha=0.65,
        label="minimum χ²",
        color="#E45756",
    )
    limit = max(
        float(frame["published_rms_sigma"].max()),
        float(frame["l1_optimum_rms_sigma"].max()),
        float(frame["chi_optimum_rms_sigma"].max()),
        0.25,
    )
    axis.plot([floor, limit], [floor, limit], color="#555555", linestyle="--")
    axis.axhline(0.25, color="#777777", linestyle=":")
    axis.set_xscale("log")
    axis.set_yscale("log")
    axis.set_xlabel("RMS σ modèle-observations au point publié")
    axis.set_ylabel("RMS σ modèle-observations au minimum déterministe")
    axis.set_title("Ajustement aux observations avant et après optimisation")
    axis.legend()
    fig.tight_layout()
    fig.savefig(figures / "concentration_rms_before_after.png", dpi=180)
    plt.close(fig)

    fig, axis = plt.subplots(figsize=(9.0, 4.8))
    labels: list[str] = []
    values: list[np.ndarray] = []
    for _, group in frame.groupby("causal_label", sort=False):
        labels.append(str(group["causal_label"].iloc[0]))
        values.append(group["wall_seconds_this_campaign"].to_numpy() / 60.0)
    axis.boxplot(values, tick_labels=labels, showfliers=True)
    axis.set_yscale("log")
    axis.set_ylabel("Temps par cas (minutes, échelle logarithmique)")
    axis.set_title("Coût du protocole déterministe multi-départ")
    axis.tick_params(axis="x", labelrotation=15)
    fig.tight_layout()
    fig.savefig(figures / "runtime_by_causal_class.png", dpi=180)
    plt.close(fig)


def _pct(numerator: int | float, denominator: int | float) -> str:
    return "n.d." if denominator == 0 else f"{100.0 * numerator / denominator:.1f} %"


def _format_float(value: float) -> str:
    absolute = abs(value)
    if absolute != 0.0 and (absolute < 1.0e-3 or absolute >= 1.0e4):
        return f"{value:.4e}"
    return f"{value:.6g}"


def _markdown_table(frame: pd.DataFrame, columns: list[str]) -> list[str]:
    view = cast(pd.DataFrame, frame.loc[:, columns]).copy()
    for column in view.columns:
        values = cast(pd.Series, view[column])
        if pd.api.types.is_float_dtype(values):
            view[column] = values.map(_format_float)

    def cell(value: Any) -> str:
        if pd.isna(value):
            return ""
        return str(value).replace("|", "\\|").replace("\n", " ")

    headers = [cell(column) for column in view.columns]
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join("---" for _ in headers) + " |",
    ]
    lines.extend(
        "| " + " | ".join(cell(value) for value in row) + " |"
        for row in view.itertuples(index=False, name=None)
    )
    return lines


def _report(
    frame: pd.DataFrame,
    parameters: pd.DataFrame,
    tracer_fit: pd.DataFrame,
    archetypes: pd.DataFrame,
    by_cause: pd.DataFrame,
    run_directory: Path,
    report_path: Path,
) -> None:
    total = len(frame)
    both_1 = int(
        (
            (frame["l1_distance_to_published"] <= DISTANCE_CLOSE)
            & (frame["chi_distance_to_published"] <= DISTANCE_CLOSE)
        ).sum()
    )
    both_5 = int(
        (
            (frame["l1_distance_to_published"] <= DISTANCE_MODERATE)
            & (frame["chi_distance_to_published"] <= DISTANCE_MODERATE)
        ).sum()
    )
    objective_agreement = int((frame["l1_distance_to_chi"] <= DISTANCE_CLOSE).sum())
    class_a = int((frame["deterministic_class"] == "A").sum())
    published_fit = int((frame["published_rms_sigma"] <= 0.25).sum())
    l1_fit = int((frame["l1_optimum_rms_sigma"] <= 0.25).sum())
    chi_fit = int((frame["chi_optimum_rms_sigma"] <= 0.25).sum())
    large_shift = int(frame["large_parameter_shift"].sum())
    objective_divergent = int(frame["objective_divergent"].sum())
    boundary_contact = int(frame["any_boundary_contact"].sum())
    optimizer_disagreement = int(frame["optimizer_disagreement"].sum())
    lines = [
        "# Optimisation déterministe des 195 cas corrigés",
        "",
        "## Conclusion en une phrase",
        "",
        (
            f"Sur {total} cas dont les concentrations TracerLPM sont maintenant "
            f"reproduites, {both_1} ({_pct(both_1, total)}) retrouvent les "
            "paramètres publiés à moins de 1 % de leur plage pour les deux "
            f"objectifs, et {both_5} ({_pct(both_5, total)}) à moins de 5 %."
        ),
        "",
        "Cette phrase porte sur les paramètres, pas seulement sur les concentrations.",
        "",
        "## Ce qui a précisément été testé",
        "",
        "Pour chaque cas, les paramètres publiés ont seulement servi de l'un des six points de départ. Deux optimisations déterministes indépendantes ont ensuite été réalisées :",
        "",
        "- L1 relative : somme des écarts absolus divisés par les concentrations observées ;",
        "- χ² : somme des carrés des écarts divisés par les incertitudes σ.",
        "",
        "Chaque objectif combine six démarrages L-BFGS-B et trois démarrages Powell. Il s'agit des meilleurs minima trouvés par ce protocole multi-départ ; ce n'est pas une preuve mathématique d'optimalité globale.",
        "",
        "La distance entre deux vecteurs de paramètres est la RMS des écarts paramètre par paramètre, chaque écart étant divisé par la largeur de la plage autorisée. Ainsi 0,01 signifie un déplacement RMS égal à 1 % des plages, et non une variation relative de 1 % de la valeur du paramètre.",
        "",
        "## Résultat global",
        "",
        f"- Classe A — point publié et minimum commun à moins de 1 % : **{class_a}/{total}** ({_pct(class_a, total)}).",
        f"- Paramètres L1 et χ² tous deux à moins de 1 % du publié, indépendamment de leur accord mutuel : **{both_1}/{total}** ({_pct(both_1, total)}).",
        f"- Paramètres L1 et χ² tous deux à moins de 5 % du publié : **{both_5}/{total}** ({_pct(both_5, total)}).",
        f"- Minima L1 et χ² eux-mêmes distants de moins de 1 % : **{objective_agreement}/{total}** ({_pct(objective_agreement, total)}).",
        f"- Déplacement paramétrique supérieur à 5 % pour au moins un objectif : **{large_shift}/{total}** ({_pct(large_shift, total)}).",
        f"- Minima L1 et χ² séparés de plus de 1 % : **{objective_divergent}/{total}** ({_pct(objective_divergent, total)}).",
        f"- Contact d'au moins un minimum avec le voisinage d'une borne : **{boundary_contact}/{total}** ({_pct(boundary_contact, total)}).",
        f"- L-BFGS-B et Powell ne convergent pas vers la même valeur d'objectif selon le critère numérique strict : **{optimizer_disagreement}/{total}** ({_pct(optimizer_disagreement, total)}). Ce dernier compteur est un diagnostic de minima locaux, pas un nombre de cas faux.",
        f"- L'union de ces indicateurs de triage contient **{int(frame['needs_review'].sum())}/{total}** cas ; elle ne doit pas être interprétée comme {int(frame['needs_review'].sum())} échecs.",
        "",
        f"![Classes déterministes]({run_directory.name}/analysis/figures/deterministic_classes.png)",
        "",
        f"![Distances des paramètres]({run_directory.name}/analysis/figures/parameter_distance_scatter.png)",
        "",
        "## Résultats par origine de la correction",
        "",
    ]
    cause_table = by_cause.rename(
        columns={
            "causal_label": "origine",
            "n": "N",
            "class_a_n": "classe A",
            "both_within_1pct_n": "deux objectifs <1 %",
            "both_within_5pct_n": "deux objectifs <5 %",
            "objectives_agree_1pct_n": "L1~χ² <1 %",
            "needs_review_n": "triage numérique",
        }
    )
    lines.extend(
        _markdown_table(
            cause_table,
            [
                "origine",
                "N",
                "classe A",
                "deux objectifs <1 %",
                "deux objectifs <5 %",
                "L1~χ² <1 %",
                "triage numérique",
            ],
        )
    )
    lines.extend(
        [
            "",
            "## Concentrations : contrôle distinct des paramètres",
            "",
            "Il faut distinguer deux comparaisons qui n'ont pas la même cible :",
            "",
            f"- reproduction du forward TracerLPM : PyAges et la concentration archivée sont sous 0,25 σ RMS dans **{int((frame['direct_rms_sigma'] <= 0.25).sum())}/{total}** cas au même point publié ;",
            f"- ajustement aux observations : le point publié est sous 0,25 σ RMS dans **{published_fit}/{total}** cas, le minimum L1 dans **{l1_fit}/{total}**, et le minimum χ² dans **{chi_fit}/{total}**.",
            "",
            "Il n'y a pas de contradiction entre 195/195 pour la première comparaison et 122/195 au point publié pour la seconde : TracerLPM peut être reproduit exactement tout en ayant lui-même un résidu non nul par rapport aux observations. De plus, la L1 relative ne minimise pas le RMS en σ ; elle peut donc améliorer son propre critère sans augmenter le nombre de cas sous 0,25 σ.",
            "",
            "- une grande distance paramétrique associée à des concentrations presque identiques signale surtout une non-identifiabilité ou une vallée plate ;",
            "- une divergence simultanée des paramètres et des concentrations entre L1 et χ² signale une dépendance réelle au choix de fonction objectif.",
            "",
            f"![Concentrations avant et après]({run_directory.name}/analysis/figures/concentration_rms_before_after.png)",
            "",
            "## Classes utilisées",
            "",
            "| classe | interprétation |",
            "|---|---|",
        ]
    )
    for code, label in CLASS_LABELS.items():
        count = int((frame["deterministic_class"] == code).sum())
        lines.append(f"| {code} | {label} — {count} cas |")
    lines.extend(
        [
            "",
            "## Cas emblématiques",
            "",
            "Un cas proche de la distance médiane de chaque classe présente est détaillé ci-dessous ; ce ne sont donc pas seulement les cas les plus extrêmes.",
            "",
        ]
    )
    for _, archetype in archetypes.iterrows():
        key = str(archetype["candidate_key"])
        lines.extend(
            [
                f"### Classe {archetype['deterministic_class']} — `{key}`",
                "",
                f"- origine : {archetype['causal_label']} ;",
                f"- modèle : `{archetype['lpm_name']}` ; traceurs : `{archetype['tracers']}` ;",
                f"- distance publié → L1 : {_format_float(float(archetype['l1_distance_to_published']))} ;",
                f"- distance publié → χ² : {_format_float(float(archetype['chi_distance_to_published']))} ;",
                f"- distance L1 → χ² : {_format_float(float(archetype['l1_distance_to_chi']))}.",
                "",
                "Paramètres :",
                "",
            ]
        )
        case_parameters = cast(
            pd.DataFrame,
            parameters.loc[parameters["candidate_key"] == key],
        ).rename(
            columns={
                "parameter": "paramètre",
                "published": "publié",
                "l1_optimum": "minimum L1",
                "chi_optimum": "minimum χ²",
            }
        )
        lines.extend(
            _markdown_table(
                case_parameters,
                ["paramètre", "lower", "upper", "publié", "minimum L1", "minimum χ²"],
            )
        )
        lines.extend(["", "Concentrations et résidus standardisés :", ""])
        case_fit = cast(
            pd.DataFrame,
            tracer_fit.loc[tracer_fit["candidate_key"] == key],
        ).rename(
            columns={
                "tracer": "traceur",
                "observed": "observé",
                "published_modeled": "modélisé publié",
                "l1_optimum_modeled": "modélisé L1",
                "chi_optimum_modeled": "modélisé χ²",
                "published_residual_sigma": "résidu publié (σ)",
                "l1_residual_sigma": "résidu L1 (σ)",
                "chi_residual_sigma": "résidu χ² (σ)",
            }
        )
        lines.extend(
            _markdown_table(
                case_fit,
                [
                    "traceur",
                    "observé",
                    "modélisé publié",
                    "modélisé L1",
                    "modélisé χ²",
                    "résidu publié (σ)",
                    "résidu L1 (σ)",
                    "résidu χ² (σ)",
                ],
            )
        )
        lines.append("")
    lines.extend(
        [
            "## Temps de calcul et contrôle numérique",
            "",
            f"Le temps cumulé des cas est de {frame['wall_seconds_this_campaign'].sum() / 3600.0:.2f} h ; la médiane par cas est de {frame['wall_seconds_this_campaign'].median() / 60.0:.2f} min. Le premier passage a été distribué sur huit processus (4,14 h de temps écoulé), puis l'unique cas interrompu a été repris seul en 43 s.",
            "",
            f"![Temps par origine]({run_directory.name}/analysis/figures/runtime_by_causal_class.png)",
            "",
            "Un essai d'optimisation proche d'une dispersion nulle a initialement exposé une instabilité de l'inverse-CDF : une grille théorique de 421 Pio aurait été demandée. Le backend de compatibilité utilise désormais, dans cette limite quasi déterministe, l'horizon incrémental historique plutôt qu'un quantile numériquement instable. Un test de régression couvre ce cas.",
            "",
            "## Ce que ce résultat permet — et ne permet pas — de conclure",
            "",
            "- Si un cas est en classe A, les concentrations et les paramètres publiés sont tous deux reproduits par un minimum commun L1/χ², à la résolution de 1 % des plages.",
            "- Si un cas est en classe B, le même bassin de minimum est retrouvé, mais le seuil strict de 1 % est dépassé ; il faut lire les valeurs paramètre par paramètre.",
            "- Les classes C à G ne prouvent pas à elles seules une erreur de forward : elles peuvent provenir d'une vallée plate, d'une non-identifiabilité, d'un minimum de bord ou de la différence entre L1 et χ².",
            "- Aucun MCMC n'a été relancé. Cette étape teste les minima déterministes ; l'incertitude postérieure doit être lue dans les MCMC déjà disponibles ou recalculée seulement pour les cas où elle manque réellement.",
            "- Pour les 11 cas dont le χ² archivé n'a pas été réconcilié, la comparaison directe concentrations/paramètres reste valide, mais la valeur publiée de fonction objectif ne constitue pas une référence fiable.",
            "",
            "## Fichiers produits",
            "",
            f"- `{run_directory.name}/analysis/case_analysis.csv` : une ligne par cas ;",
            f"- `{run_directory.name}/analysis/parameter_analysis.csv` : une ligne par paramètre ;",
            f"- `{run_directory.name}/analysis/tracer_fit_all.csv` : une ligne par concentration ;",
            f"- `{run_directory.name}/analysis/archetypes.csv` : cas emblématiques ;",
            f"- `{run_directory.name}/analysis/by_causal_class.csv`, `by_lpm.csv`, `by_tracer_set.csv` : statistiques groupées ;",
            f"- `{run_directory.name}/analysis/summary.json` : synthèse machine-readable.",
            "",
        ]
    )
    report_path.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    """Summarize deterministic and MCMC legacy-compatibility evidence."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run_directory", type=Path)
    parser.add_argument("report", type=Path)
    args = parser.parse_args()

    analysis = args.run_directory / "analysis"
    analysis.mkdir(parents=True, exist_ok=True)
    frame, parameters, tracer_fit = _load_results(args.run_directory)
    archetypes = _select_archetypes(frame)
    by_cause = _aggregate(frame, ["causal_class", "causal_label"])
    by_lpm = _aggregate(frame, ["lpm_name"])
    by_tracers = _aggregate(frame, ["tracers"])

    frame.to_csv(analysis / "case_analysis.csv", index=False, float_format="%.17g")
    parameters.to_csv(
        analysis / "parameter_analysis.csv", index=False, float_format="%.17g"
    )
    tracer_fit.to_csv(
        analysis / "tracer_fit_all.csv", index=False, float_format="%.17g"
    )
    archetypes.to_csv(analysis / "archetypes.csv", index=False, float_format="%.17g")
    by_cause.to_csv(analysis / "by_causal_class.csv", index=False, float_format="%.17g")
    by_lpm.to_csv(analysis / "by_lpm.csv", index=False, float_format="%.17g")
    by_tracers.to_csv(analysis / "by_tracer_set.csv", index=False, float_format="%.17g")
    _plots(frame, analysis / "figures")

    total = len(frame)
    summary = {
        "n": total,
        "class_counts": {
            str(key): int(value)
            for key, value in frame["deterministic_class"].value_counts().items()
        },
        "both_objectives_within_1pct": int(
            (
                (frame["l1_distance_to_published"] <= DISTANCE_CLOSE)
                & (frame["chi_distance_to_published"] <= DISTANCE_CLOSE)
            ).sum()
        ),
        "both_objectives_within_5pct": int(
            (
                (frame["l1_distance_to_published"] <= DISTANCE_MODERATE)
                & (frame["chi_distance_to_published"] <= DISTANCE_MODERATE)
            ).sum()
        ),
        "objectives_agree_within_1pct": int(
            (frame["l1_distance_to_chi"] <= DISTANCE_CLOSE).sum()
        ),
        "forward_archive_under_0p25_sigma": int(
            (frame["direct_rms_sigma"] <= 0.25).sum()
        ),
        "published_fit_under_0p25_sigma": int(
            (frame["published_rms_sigma"] <= 0.25).sum()
        ),
        "l1_fit_under_0p25_sigma": int((frame["l1_optimum_rms_sigma"] <= 0.25).sum()),
        "chi_fit_under_0p25_sigma": int((frame["chi_optimum_rms_sigma"] <= 0.25).sum()),
        "large_parameter_shift": int(frame["large_parameter_shift"].sum()),
        "objective_divergent": int(frame["objective_divergent"].sum()),
        "boundary_contact": int(frame["any_boundary_contact"].sum()),
        "optimizer_disagreement": int(frame["optimizer_disagreement"].sum()),
        "needs_review": int(frame["needs_review"].sum()),
        "total_case_runtime_seconds": float(frame["wall_seconds_this_campaign"].sum()),
        "median_case_runtime_seconds": float(
            frame["wall_seconds_this_campaign"].median()
        ),
    }
    (analysis / "summary.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    args.report.parent.mkdir(parents=True, exist_ok=True)
    _report(
        frame,
        parameters,
        tracer_fit,
        archetypes,
        by_cause,
        args.run_directory,
        args.report,
    )
    print(json.dumps(summary, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
