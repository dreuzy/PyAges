# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1
# pyright: reportArgumentType=false

"""Evidence-backed French report for the multi-distribution campaign."""

from __future__ import annotations

from pathlib import Path
from typing import Any, cast

import numpy as np
import pandas as pd

from .config import ExperimentConfig


def _format(value: Any) -> str:
    if pd.isna(value):
        return "—"
    if isinstance(value, (bool, np.bool_)):
        return "oui" if bool(value) else "non"
    if isinstance(value, (int, np.integer)):
        return f"{int(value):,}".replace(",", " ")
    if isinstance(value, (float, np.floating)):
        number = float(value)
        if number == 0.0:
            return "0"
        if abs(number) >= 1.0e4 or abs(number) < 1.0e-3:
            return f"{number:.3g}"
        return f"{number:.3f}".rstrip("0").rstrip(".")
    return str(value)


def _markdown_table(frame: pd.DataFrame) -> str:
    columns = list(frame.columns)
    header = "| " + " | ".join(columns) + " |"
    separator = "| " + " | ".join("---" for _ in columns) + " |"
    rows = [
        "| " + " | ".join(_format(value) for value in row) + " |"
        for row in frame.itertuples(index=False, name=None)
    ]
    return "\n".join((header, separator, *rows))


def _model_summary(frame: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for model, group in frame.groupby("model", sort=True):
        rows.append(
            {
                "Distribution": model,
                "Cas": len(group),
                "Largeur 90 % min.–max. (ans)": (
                    f"{group['central_90_width_years'].min():.3g}–"
                    f"{group['central_90_width_years'].max():.3g}"
                ),
                "Grille/PyAges min.–méd.–max.": (
                    f"{group['fixed_grid_to_pyages_time_ratio'].min():.2g}–"
                    f"{group['fixed_grid_to_pyages_time_ratio'].median():.2g}–"
                    f"{group['fixed_grid_to_pyages_time_ratio'].max():.2g}"
                ),
                "Adaptatif/PyAges méd.": group[
                    "adaptive_to_pyages_time_ratio"
                ].median(),
                "Cible non atteinte": int(
                    (group["resolution_status"] != "tested").sum()
                ),
            }
        )
    return pd.DataFrame(rows)


def _width_summary(frame: pd.DataFrame) -> pd.DataFrame:
    classified = frame.copy()
    classified["Classe de largeur"] = pd.cut(
        classified["central_90_width_years"],
        bins=[0.0, 1.0, 5.0, 20.0, np.inf],
        labels=["< 1 an", "1–5 ans", "5–20 ans", "> 20 ans"],
        right=False,
    )
    rows = []
    for width_class in ("< 1 an", "1–5 ans", "5–20 ans", "> 20 ans"):
        group = classified.loc[classified["Classe de largeur"] == width_class]
        if group.empty:
            continue
        rows.append(
            {
                "Largeur centrale 90 %": str(width_class),
                "Cas": len(group),
                "Grille/PyAges médiane": group[
                    "fixed_grid_to_pyages_time_ratio"
                ].median(),
                "Grille/PyAges maximum": group["fixed_grid_to_pyages_time_ratio"].max(),
                "Cas ≥10× à précision atteinte": int(
                    group["matched_fixed_grid_gain_at_least_10x"].sum()
                ),
                "Adaptatif/PyAges médiane": group[
                    "adaptive_to_pyages_time_ratio"
                ].median(),
            }
        )
    return pd.DataFrame(rows)


def _target_summary(gains: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for target, group in gains.groupby("target_relative_error", sort=False):
        target_value = float(cast(Any, target))
        matched = group["resolution_status"] == "tested"
        rows.append(
            {
                "Erreur cible": f"{100 * target_value:g} %",
                "Cible atteinte": int(matched.sum()),
                "Gain ≥10×, précision atteinte": int(
                    group["matched_fixed_grid_gain_at_least_10x"].sum()
                ),
                "Gain ≥100×, précision atteinte": int(
                    group["matched_fixed_grid_gain_at_least_100x"].sum()
                ),
                "Cible non atteinte": int((~matched).sum()),
                "Bornes de gain ≥10×": int(
                    group["unresolved_lower_bound_at_least_10x"].sum()
                ),
            }
        )
    return pd.DataFrame(rows)


def _mechanism_contrasts(frame: pd.DataFrame) -> pd.DataFrame:
    identifiers = (
        "exp_narrow_origin",
        "exp_shifted_narrow",
        "uniform_narrow_moving",
        "pem_narrow_screen",
        "ig_narrow_internal",
        "lognormal_narrow_internal",
        "beta_bounded_narrow",
        "gamma_singular_origin",
        "beta_bounded_u_shaped",
        "weibull_heavy_tail",
        "generalized_gamma_broad",
    )
    selected = frame.set_index("case_id").loc[list(identifiers)].reset_index()
    return selected.loc[
        :,
        [
            "case_id",
            "central_90_width_years",
            "resolution_status",
            "timed_fixed_intervals",
            "fixed_grid_to_pyages_time_ratio",
        ],
    ].rename(
        columns={
            "case_id": "Cas",
            "central_90_width_years": "Largeur 90 % (ans)",
            "resolution_status": "Résolution",
            "timed_fixed_intervals": "N grille",
            "fixed_grid_to_pyages_time_ratio": "Grille/PyAges",
        }
    )


def build_report(
    output: Path,
    config: ExperimentConfig,
    case_table: pd.DataFrame,
    accuracy: pd.DataFrame,
    convergence: pd.DataFrame,
    requirements: pd.DataFrame,
    gains: pd.DataFrame,
) -> None:
    """Write a self-contained interpretation with manuscript placement advice."""
    target = min(config.target_relative_errors)
    focus = gains.loc[gains["target_relative_error"] == target].copy()
    tested = focus.loc[focus["resolution_status"] == "tested"]
    unresolved = focus.loc[focus["resolution_status"] != "tested"]
    matched_large = int(focus["matched_fixed_grid_gain_at_least_10x"].sum())
    matched_very_large = int(focus["matched_fixed_grid_gain_at_least_100x"].sum())
    unresolved_large = int(focus["unresolved_lower_bound_at_least_10x"].sum())
    unresolved_very_large = int(focus["unresolved_lower_bound_at_least_100x"].sum())
    top = (
        focus.nlargest(12, "fixed_grid_to_pyages_time_ratio")
        .loc[
            :,
            [
                "case_id",
                "model",
                "central_90_width_years",
                "timed_fixed_intervals",
                "resolution_status",
                "fixed_grid_to_pyages_time_ratio",
                "adaptive_to_pyages_time_ratio",
            ],
        ]
        .rename(
            columns={
                "case_id": "Cas",
                "model": "Distribution",
                "central_90_width_years": "Largeur 90 % (ans)",
                "timed_fixed_intervals": "N grille",
                "resolution_status": "Résolution",
                "fixed_grid_to_pyages_time_ratio": "Grille/PyAges",
                "adaptive_to_pyages_time_ratio": "Adaptatif/PyAges",
            }
        )
    )
    unresolved_table = unresolved.loc[
        :,
        [
            "case_id",
            "model",
            "timed_fixed_intervals",
            "maximum_relative_error_at_selected_grid",
            "fixed_grid_to_pyages_time_ratio",
        ],
    ].rename(
        columns={
            "case_id": "Cas",
            "model": "Distribution",
            "timed_fixed_intervals": "N maximal testé",
            "maximum_relative_error_at_selected_grid": "Erreur maximale",
            "fixed_grid_to_pyages_time_ratio": "Rapport de temps (borne)",
        }
    )
    moving = focus["category"].str.contains("moving")
    lines = [
        "# Domaine de gain de l’intégration CDF–premier moment partiel",
        "",
        "## Conclusion courte",
        "",
        (
            f"La campagne couvre **{case_table['model'].nunique()} familles continues** "
            f"et **{len(case_table)} jeux de paramètres**. À la cible la plus stricte "
            f"testée ({100 * target:g} % d’erreur relative maximale), "
            f"**{matched_large} cas** atteignent effectivement cette précision avec un "
            f"gain d’au moins {config.large_gain_ratio:g} fois, dont "
            f"**{matched_very_large}** dépasse {config.very_large_gain_ratio:g} fois. "
            f"Pour **{unresolved_large} autres cas**, 500 000 cellules ne suffisent pas "
            "encore et le rapport mesuré constitue seulement une borne inférieure "
            f"≥{config.large_gain_ratio:g} fois"
            + (
                f" (dont {unresolved_very_large} ≥{config.very_large_gain_ratio:g} fois). "
                if unresolved_very_large
                else ". "
            )
            + f"Face à la quadrature adaptative, **{int(focus['adaptive_gain_at_least_2x'].sum())}"
            + f"/{len(focus)} cas** dépassent le seuil de {config.adaptive_significant_ratio:g} fois."
        ),
        "",
        (
            "Le résultat central n’est donc ni « une distribution est toujours rapide », "
            "ni même « toute distribution étroite donne un grand gain ». Les cas "
            "déterminants ont une coupure mobile où la densité ne s’annule pas, ou une "
            "singularité intégrable à une extrémité. Un pic interne étroit mais lisse peut "
            "au contraire être résolu avec quelques centaines de points et rester moins "
            "coûteux sur la grille fixe préparée."
        ),
        "",
        "## Protocole",
        "",
        (
            "Chaque jeu de paramètres est intégré sur la fenêtre CFC‑11 de "
            f"{case_table.attrs.get('upper_age_years', 70):g} ans. La référence exacte "
            "utilise les incréments de CDF et de premier moment sur chaque segment "
            "linéaire du traceur. Une grille régulière au point milieu est évaluée sur "
            "trois réponses simultanément : constante (masse), linéaire (premier moment) "
            "et CFC‑11. La résolution retenue doit satisfaire la cible sur les trois, "
            "dans la pire position testée à l’intérieur d’une maille."
        ),
        "",
        (
            "Les temps correspondent à des évaluations répétées avec mise à jour des "
            "paramètres, après préparation de la réponse du traceur. Ils représentent le "
            "régime d’une optimisation ou d’un échantillonnage, et non le coût d’un calcul "
            "isolé incluant tous les chargements. Les seuils de lecture ont été fixés avant "
            f"l’analyse : gain important ≥{config.large_gain_ratio:g}×, très important "
            f"≥{config.very_large_gain_ratio:g}×; gain adaptatif notable "
            f"≥{config.adaptive_significant_ratio:g}×."
        ),
        "",
        "## Validation numérique",
        "",
        (
            "L’erreur relative maximale de la voie PyAges par rapport à l’intégrale "
            f"segmentaire est **{accuracy['pyages_absolute_relative_error'].max():.3g}**. "
            "Pour la référence adaptative indépendante fondée sur le PDF, elle est de "
            f"**{accuracy['adaptive_absolute_relative_error'].max():.3g}**."
        ),
        "",
        "Le contrôle couvre notamment une loi bêta en U à densité singulière aux deux "
        "bornes; la quadrature adaptative applique alors un changement de variable borné.",
        "",
        "## Résultats par largeur effective",
        "",
        _markdown_table(_target_summary(gains)),
        "",
        _markdown_table(_width_summary(focus)),
        "",
        "## Résultats par famille",
        "",
        (
            "Les intervalles min.–max. ci-dessous sont essentiels : ils montrent qu’un "
            "nom de distribution ne suffit pas à prévoir le gain; les paramètres peuvent "
            "faire passer une même famille d’un régime large à un régime très concentré."
        ),
        "",
        _markdown_table(_model_summary(focus)),
        "",
        "## Cas donnant les gains les plus forts",
        "",
        _markdown_table(top),
        "",
        "## Mécanismes et contre-exemples",
        "",
        (
            "Les exponentielles étroites illustrent l’effet de position : avec une borne "
            "fixée à zéro, la grille connaît déjà la coupure; lorsque cette même coupure "
            "se déplace, la résolution requise augmente fortement. Les lois uniforme et "
            "PEM étroites montrent le même effet avec deux bornes mobiles."
        ),
        "",
        (
            "Les inverse-gaussiennes et lognormales étroites sont les contre-exemples "
            "importants : leur pic interne est très fin, mais la densité reste lisse et "
            "s’annule vers les limites. La grille au point milieu atteint la cible avec "
            "environ 500 cellules et coûte moins cher que la voie CDF–premier moment dans "
            "l’implémentation testée. Une bêta bornée étroite avec α=β=2 se comporte de "
            "façon analogue parce que sa densité s’annule aux deux bornes."
        ),
        "",
        (
            "Enfin, les lois gamma de forme 0,5, bêta en U, Weibull de forme 0,5 et "
            "generalized gamma large montrent que la largeur seule ne prédit rien : elles "
            "sont larges, mais leur densité singulière près d’une extrémité impose une "
            "convergence très lente à l’échantillonnage ponctuel du PDF."
        ),
        "",
        _markdown_table(_mechanism_contrasts(focus)),
        "",
        "## Effet des bornes mobiles",
        "",
        (
            f"La médiane du rapport grille/PyAges vaut "
            f"**{focus.loc[moving, 'fixed_grid_to_pyages_time_ratio'].median():.2g}×** "
            "pour les catégories explicitement marquées par une borne mobile, contre "
            f"**{focus.loc[~moving, 'fixed_grid_to_pyages_time_ratio'].median():.2g}×** "
            "pour les autres cas. Cette comparaison ne neutralise pas la largeur : elle "
            "sert à confirmer une sensibilité à la position de la grille. Une borne mobile "
            "ne suffit toutefois pas : si la densité y tend vers zéro, comme pour "
            "l’inverse-gaussienne décalée, le gain peut rester limité."
        ),
        "",
        "## Cibles non atteintes par la grille maximale",
        "",
    ]
    if unresolved.empty:
        lines.append(
            "Toutes les cibles ont été atteintes dans la gamme de grilles testée."
        )
    else:
        maximum_intervals = f"{max(config.fixed_grid_intervals):,}".replace(",", " ")
        lines.extend(
            [
                (
                    f"Pour {len(unresolved)} cas, la cible n’est pas atteinte avec "
                    f"N={maximum_intervals}. Le rapport de temps affiché "
                    "est alors une **borne inférieure mesurée**, pas une comparaison à "
                    "précision exactement égale."
                ),
                "",
                _markdown_table(unresolved_table),
            ]
        )
    lines.extend(
        [
            "",
            "## Lecture pour l’article",
            "",
            "### Méthodes",
            "",
            (
                "Ajouter un paragraphe bref indiquant que la méthode intègre exactement "
                "chaque segment linéaire du traceur à partir de la masse et du premier "
                "moment de la distribution. Préciser que la qualification couvre les "
                "familles continues implémentant ces deux quantités, avec trois réponses "
                "tests et un déplacement sous-maille des paramètres de position."
            ),
            "",
            "### Résultats ou section 5.1",
            "",
            (
                "Conserver ici deux messages quantifiés seulement : (1) les gains les plus "
                "forts concernent les coupures mobiles non nulles et les densités "
                "singulières aux extrémités; (2) une distribution étroite mais lisse ne "
                "suffit pas à créer un gain. Donner séparément les comparaisons "
                f"≥10× à précision atteinte ({matched_large} ici) et les bornes inférieures "
                f"({unresolved_large} ici), puis renvoyer à l’annexe pour les familles et "
                "paramètres."
            ),
            "",
            "### Discussion",
            "",
            (
                "Expliquer que l’avantage pratique vient surtout des calibrations : "
                "l’optimiseur peut traverser des régimes très étroits ou déplacer une borne, "
                "même si l’optimum final paraît régulier. Le code doit donc rester fiable "
                "sur tout le domaine déclaré des paramètres, et pas uniquement autour du "
                "jeu finalement retenu."
            ),
            "",
            "### Annexe",
            "",
            (
                "L’annexe devrait porter l’essentiel de la démonstration : catalogue complet "
                "des cas, définition des largeurs et des phases, validation contre la "
                "quadrature adaptative, courbes de convergence, résolutions requises, "
                "rapports de temps par famille, cas où la cible n’est pas atteinte, et "
                "informations matérielles du manifeste."
            ),
            "",
            "## Limites d’interprétation",
            "",
            (
                "Les facteurs de temps sont indicatifs des gains potentiels pour les "
                "implémentations, tolérances et le matériel consignés dans le manifeste. "
                "Ils ne classent ni les bibliothèques ni toutes les méthodes d’intégration. "
                "La grille de comparaison utilise le point milieu, qui évite l’évaluation "
                "systématique aux extrémités de la fenêtre; les chiffres antérieurs "
                "obtenus avec Simpson pour l’exponentielle décalée constituent une étude "
                "complémentaire, pas une série à fusionner directement."
            ),
            "",
            (
                "La quadrature adaptative est une implémentation indépendante et générique, "
                "avec changements de variable pour les familles gamma et les supports "
                "bornés. Ses rapports de temps ne préjugent pas d’intégrateurs spécialisés "
                "écrits séparément pour chaque loi; ils indiquent le coût potentiel d’une "
                "solution adaptative flexible."
            ),
            "",
            (
                f"Parmi les comparaisons à précision testée, le rapport grille/PyAges va "
                f"de **{tested['fixed_grid_to_pyages_time_ratio'].min():.2g}×** à "
                f"**{tested['fixed_grid_to_pyages_time_ratio'].max():.2g}×**. "
                "Ces extrêmes doivent toujours être accompagnés des paramètres concernés."
                if not tested.empty
                else "Aucune comparaison n’a atteint la cible dans ce profil de calcul."
            ),
            "",
            "## Fichiers à utiliser",
            "",
            "- `case_catalog.csv` : paramètres et métriques physiques;",
            "- `accuracy_validation.csv` : contrôle des deux voies de calcul;",
            "- `fixed_grid_convergence.csv` : convergence complète;",
            "- `fixed_grid_requirements.csv` : résolution à chaque cible;",
            "- `gain_classification.csv` : tableau principal pour l’article;",
            "- `figures/` : trois synthèses graphiques;",
            "- `manifest.json` : code, entrées, environnement et empreintes des fichiers.",
            "",
        ]
    )
    (output / "REPORT.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
