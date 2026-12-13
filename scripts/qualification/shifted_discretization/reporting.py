# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1
# pyright: reportArgumentType=false

"""Human-readable synthesis of the machine-readable benchmark tables.

The numerical experiments own all calculations.  This module selects,
formats, rounds, and explains their tables without rerunning a convolution or
timing.  :func:`build_report` writes the French ``REPORT.md`` used for review;
the CSV files remain the authoritative full-precision evidence.

Helper functions encode presentation conventions for units, large counts,
durations, memory, tested versus extrapolated Simpson requirements, and
campaign projections.  They expect the column contracts documented in the
package ``README.md`` and fail naturally if a producer/consumer schema drifts.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from .config import ExperimentConfig
from .plotting import _method_label

# Machine-readable tables and human-readable report


def _markdown_table(frame: pd.DataFrame) -> str:
    """Render a compact Markdown table without an optional dependency."""

    columns = list(frame.columns)
    header = "| " + " | ".join(columns) + " |"
    divider = "| " + " | ".join("---" for _ in columns) + " |"
    rows = [
        "| " + " | ".join(str(value) for value in row) + " |"
        for row in frame.itertuples(index=False, name=None)
    ]
    return "\n".join([header, divider, *rows])


def _report_tables(
    summary: pd.DataFrame,
    timings: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Return rounded tables used in the generated report."""

    selected = summary.loc[
        summary["method"].isin(
            [
                "pyages_cdf_pfm",
                *sorted(
                    method
                    for method in summary["method"].unique()
                    if str(method).startswith("simpson_")
                ),
            ]
        )
    ].copy()
    selected["method"] = selected["method"].map(_method_label)
    selected["relative error min (%)"] = 100.0 * selected["minimum_relative_error"]
    selected["relative error max (%)"] = 100.0 * selected["maximum_relative_error"]
    selected["max residual jump"] = selected["maximum_residual_jump"]
    affine = selected.loc[selected["case"] == "affine", :]
    cfc = selected.loc[selected["case"] == "cfc11_2010", :]
    report_columns = [
        "scale_years",
        "method",
        "relative error min (%)",
        "relative error max (%)",
        "max residual jump",
    ]
    timing = timings.copy()
    timing["numerical investment"] = timing.apply(
        lambda row: (
            f"{int(row['regular_grid_nodes'])} edges; "
            f"{int(row['cumulative_ordinates_per_evaluation'])} CDF/PFM ordinates"
            if row["method"] == "pyages_cdf_pfm"
            else (
                f"mean {row['integrand_evaluations_mean']:.0f}; "
                f"max {row['integrand_evaluations_maximum']:.0f} integrand calls"
                if row["method"] == "adaptive_quadrature"
                else f"{int(row['regular_grid_nodes'])} PDF ordinates"
            )
        ),
        axis=1,
    )
    timing["method"] = timing["method"].map(_method_label)
    timing["preparation (ms)"] = 1000.0 * timing["method_preparation_seconds"]
    timing["time (ms/evaluation)"] = 1000.0 * timing["median_seconds_per_evaluation"]
    timing["time/PyAges ratio"] = timing["speed_ratio_vs_pyages"]
    timing["100 evaluations (s)"] = timing["projected_repeated_seconds_100"]
    timing["500 evaluations (s)"] = timing["projected_repeated_seconds_500"]
    timing["1000 evaluations (s)"] = timing["projected_repeated_seconds_1000"]
    timing_columns = [
        "scale_years",
        "method",
        "numerical investment",
        "preparation (ms)",
        "time (ms/evaluation)",
        "time/PyAges ratio",
        "100 evaluations (s)",
        "500 evaluations (s)",
        "1000 evaluations (s)",
    ]
    return (
        affine.loc[:, report_columns].round(6),
        cfc.loc[:, report_columns].round(6),
        timing.loc[:, timing_columns].round(6),
    )


def _format_large_count(value: float | int) -> str:
    """Format numerical-work counts compactly for Markdown tables."""

    numeric = float(value)
    if numeric >= 1.0e9:
        return f"{numeric:.3g}"
    return f"{int(round(numeric)):,}".replace(",", " ")


def _format_duration(seconds: float) -> str:
    """Format a projected runtime over useful human timescales."""

    if seconds < 1.0e-3:
        return f"{1.0e6 * seconds:.2g} µs"
    if seconds < 1.0:
        return f"{1000.0 * seconds:.3g} ms"
    if seconds < 120.0:
        return f"{seconds:.3g} s"
    if seconds < 7200.0:
        return f"{seconds / 60.0:.3g} min"
    if seconds < 172800.0:
        return f"{seconds / 3600.0:.3g} h"
    if seconds < 365.25 * 86400.0:
        return f"{seconds / 86400.0:.3g} j"
    return f"{seconds / (365.25 * 86400.0):.3g} ans"


def _format_memory(mebibytes: float) -> str:
    """Format the memory lower bound of three double-precision vectors."""

    if mebibytes < 1024.0:
        return f"{mebibytes:.3g} Mio"
    gibibytes = mebibytes / 1024.0
    if gibibytes < 1024.0:
        return f"{gibibytes:.3g} Gio"
    return f"{gibibytes / 1024.0:.3g} Tio"


def _simpson_requirement_report_table(requirements: pd.DataFrame) -> pd.DataFrame:
    """Return the tested brackets and extrapolated Simpson investments."""

    rows = []
    for row in requirements.to_dict(orient="records"):
        target = float(row["target_maximum_relative_error"])
        target_label = f"{100.0 * target:g} %" if target >= 1.0e-4 else f"{target:.0e}"
        first_passing = float(row["first_passing_intervals"])
        last_failing = float(row["last_failing_intervals"])
        if np.isfinite(first_passing):
            bracket = (
                f"{_format_large_count(last_failing)}–"
                f"{_format_large_count(first_passing)}"
                if np.isfinite(last_failing)
                else f"≤ {_format_large_count(first_passing)}"
            )
            evidence = "mesuré"
        else:
            bracket = f"> {_format_large_count(last_failing)}"
            evidence = "extrapolé (ordre 1)"
        rows.append(
            {
                "mu (an)": f"{float(row['scale_years']):g}",
                "erreur max visée": target_label,
                "encadrement testé de N": bracket,
                "N retenu/estimé": _format_large_count(
                    row["estimated_required_intervals"]
                ),
                "preuve": evidence,
                "coût de 1 000 évaluations": _format_duration(
                    float(row["projected_seconds_1000_evaluations"])
                ),
                "mémoire min. (3 vecteurs)": _format_memory(
                    float(row["estimated_three_vector_memory_mib"])
                ),
            }
        )
    return pd.DataFrame(rows)


def _pyages_hot_path_report_table(hot_path: pd.DataFrame) -> pd.DataFrame:
    """Return a compact view of fixed and varying prepared PyAges timings."""

    table = hot_path.copy()
    table["mu (an)"] = table["scale_years"].map(lambda value: f"{value:g}")
    table["traceurs"] = table["tracer_count"].astype(int)
    table["bins préparés"] = table["prepared_bins_total"].astype(int)
    table["préparation (ms)"] = 1000.0 * table["preparation_seconds"]
    table["clone chaîne (µs)"] = 1.0e6 * table["chain_clone_seconds"]
    table["fixe (ms/éval.)"] = 1000.0 * table["fixed_parameters_seconds_per_evaluation"]
    table["variable (ms/éval.)"] = (
        1000.0 * table["varying_parameters_seconds_per_evaluation"]
    )
    table["setter (µs/éval.)"] = (
        1.0e6 * table["parameter_update_seconds_per_evaluation"]
    )
    table["1 000 variables (s)"] = table["varying_parameters_seconds_1000_evaluations"]
    columns = [
        "mu (an)",
        "traceurs",
        "bins préparés",
        "préparation (ms)",
        "clone chaîne (µs)",
        "fixe (ms/éval.)",
        "variable (ms/éval.)",
        "setter (µs/éval.)",
        "1 000 variables (s)",
    ]
    return table.loc[:, columns].round(6)


def _same_tolerance_report_table(
    comparison: pd.DataFrame,
    *,
    scale: float,
) -> pd.DataFrame:
    """Return one readable same-tolerance comparison for the focus scale."""

    selected = comparison.loc[comparison["scale_years"] == scale].copy()
    selected["tolérance relative"] = selected["target_maximum_relative_error"].map(
        lambda value: f"{value:g}"
    )
    selected["PyAges (ms/éval.)"] = 1000.0 * selected["pyages_seconds_per_evaluation"]
    selected["adaptatif (ms/éval.)"] = (
        1000.0 * selected["adaptive_seconds_per_evaluation"]
    )
    selected["adaptatif/PyAges"] = selected["adaptive_to_pyages_time_ratio"]
    selected["erreur adaptative observée"] = selected[
        "adaptive_observed_maximum_absolute_relative_error"
    ].map(lambda value: f"{value:.3g}")
    selected["appels adaptatifs moyens"] = selected[
        "adaptive_integrand_evaluations_mean"
    ]
    selected["N Simpson"] = selected["estimated_required_intervals"].map(
        _format_large_count
    )
    selected["Simpson (ms/éval.)"] = (
        1000.0 * selected["projected_seconds_per_evaluation"]
    )
    selected["Simpson/PyAges"] = selected["simpson_to_pyages_time_ratio"]
    columns = [
        "tolérance relative",
        "PyAges (ms/éval.)",
        "adaptatif (ms/éval.)",
        "adaptatif/PyAges",
        "erreur adaptative observée",
        "appels adaptatifs moyens",
        "N Simpson",
        "Simpson (ms/éval.)",
        "Simpson/PyAges",
    ]
    return selected.loc[:, columns].round(4)


def _time_curve_report_table(summary: pd.DataFrame) -> pd.DataFrame:
    """Return the accuracy and roughness diagnostics of the CFC chronology."""

    table = summary.copy()
    table["méthode"] = table["method"].map(_method_label)
    table["erreur relative max (%)"] = 100.0 * table["maximum_absolute_relative_error"]
    table["seconde différence max (pptv)"] = table["maximum_absolute_second_difference"]
    return table.loc[
        :,
        [
            "méthode",
            "erreur relative max (%)",
            "seconde différence max (pptv)",
        ],
    ].round(6)


def _campaign_projection_table(
    comparison: pd.DataFrame,
    pyages_hot_path: pd.DataFrame,
    config: ExperimentConfig,
) -> pd.DataFrame:
    """Project four-tracer forward work onto the audited proposal population."""

    selected = comparison.loc[
        comparison["scale_years"] == config.figure_focus_scale
    ].copy()
    four_trace = pyages_hot_path.loc[
        (pyages_hot_path["scale_years"] == config.figure_focus_scale)
        & (pyages_hot_path["tracer_count"] == 4)
    ].iloc[0]
    proposals = config.comparison_campaign_proposals
    pyages_hours = (
        proposals
        * float(four_trace["varying_parameters_seconds_per_evaluation"])
        / 3600.0
    )
    selected["tolérance"] = selected["target_maximum_relative_error"].map(
        lambda value: f"{value:g}"
    )
    selected["PyAges 4 traceurs (h)"] = pyages_hours
    selected["adaptatif 4 traceurs (h)"] = (
        proposals * 4.0 * selected["adaptive_seconds_per_evaluation"] / 3600.0
    )
    selected["Simpson 4 traceurs (h)"] = (
        proposals * 4.0 * selected["projected_seconds_per_evaluation"] / 3600.0
    )
    return selected.loc[
        :,
        [
            "tolérance",
            "PyAges 4 traceurs (h)",
            "adaptatif 4 traceurs (h)",
            "Simpson 4 traceurs (h)",
        ],
    ].round(3)


def build_report(
    *,
    output: Path,
    config: ExperimentConfig,
    summary: pd.DataFrame,
    timings: pd.DataFrame,
    cfc_metadata: dict[str, float | int],
    simpson_convergence: pd.DataFrame,
    simpson_requirements: pd.DataFrame,
    simpson_cost_probe: pd.DataFrame,
    pyages_hot_path: pd.DataFrame,
    adaptive_tolerance_timings: pd.DataFrame,
    same_tolerance_costs: pd.DataFrame,
    time_curve_summary: pd.DataFrame,
) -> str:
    """Build and write the complete French qualification report.

    The inputs are the regularity, timing, convergence, requirement, hot-path,
    matched-tolerance, and chronology-summary tables generated in the same
    run, plus CFC metadata and the validated configuration.  The report states
    accuracy and roughness findings, separates preparation from repeated cost,
    distinguishes measured Simpson brackets from extrapolations, and projects
    the audited campaign workload.  It is written to ``output / 'REPORT.md'``
    and the identical Markdown string is returned.
    """

    affine_table, cfc_table, timing_table = _report_tables(summary, timings)
    requirement_table = _simpson_requirement_report_table(simpson_requirements)
    hot_path_table = _pyages_hot_path_report_table(pyages_hot_path)
    same_tolerance_table = _same_tolerance_report_table(
        same_tolerance_costs,
        scale=config.figure_focus_scale,
    )
    time_curve_table = _time_curve_report_table(time_curve_summary)
    campaign_table = _campaign_projection_table(
        same_tolerance_costs,
        pyages_hot_path,
        config,
    )
    cfc_methods = summary.loc[summary["case"] == "cfc11_2010"]
    pyages_max = float(
        cfc_methods.loc[
            cfc_methods["method"] == "pyages_cdf_pfm",
            "maximum_absolute_relative_error",
        ].max()
    )
    simpson_max = float(
        cfc_methods.loc[
            cfc_methods["method"].str.startswith("simpson_"),
            "maximum_absolute_relative_error",
        ].max()
    )
    adaptive_timings = timings.loc[timings["method"] == "adaptive_quadrature"]
    minimum_speed_ratio = float(adaptive_timings["speed_ratio_vs_pyages"].min())
    maximum_speed_ratio = float(adaptive_timings["speed_ratio_vs_pyages"].max())
    adaptive_mean_min = float(adaptive_timings["integrand_evaluations_mean"].min())
    adaptive_mean_max = float(adaptive_timings["integrand_evaluations_mean"].max())
    adaptive_count_max = int(adaptive_timings["integrand_evaluations_maximum"].max())
    upper_age = float(cfc_metadata["upper_age_years"])
    pyages_bins = int(cfc_metadata["pyages_bins"])
    pyages_edges = pyages_bins + 1
    regular_spacings = ", ".join(
        f"N={value}: Δt={upper_age / value:g} an" for value in config.regular_intervals
    )
    focus_requirements = simpson_requirements.loc[
        simpson_requirements["scale_years"] == config.figure_focus_scale
    ].set_index("target_maximum_relative_error")
    one_percent_n = int(focus_requirements.loc[1.0e-2, "estimated_required_intervals"])
    tenth_percent_n = int(
        focus_requirements.loc[1.0e-3, "estimated_required_intervals"]
    )
    hundredth_percent_n = int(
        focus_requirements.loc[1.0e-4, "estimated_required_intervals"]
    )
    adaptive_precision_n = int(
        focus_requirements.loc[1.0e-10, "estimated_required_intervals"]
    )
    narrow = simpson_convergence.loc[
        simpson_convergence["intervals"].isin(config.regular_intervals)
        & simpson_convergence["scale_years"].isin((0.02, 0.05, 0.1))
    ].copy()
    narrow["erreur max (%)"] = 100.0 * narrow["maximum_absolute_relative_error"]
    narrow["mu (an)"] = narrow["scale_years"]
    narrow["N"] = narrow["intervals"].astype(int)
    narrow_table = narrow.loc[:, ["mu (an)", "N", "erreur max (%)"]].round(4)
    probe_intervals = int(simpson_cost_probe["probe_intervals"].iloc[0])
    fine_convergence = (
        simpson_convergence.sort_values("intervals")
        .groupby("scale_years", sort=False)
        .tail(4)
    )
    simpson_error_coefficients = (
        fine_convergence["maximum_absolute_relative_error"]
        * fine_convergence["intervals"]
        * fine_convergence["scale_years"]
    )
    simpson_error_coefficient = float(np.median(simpson_error_coefficients))
    simpson_error_coefficient_q10 = float(np.quantile(simpson_error_coefficients, 0.1))
    simpson_error_coefficient_q90 = float(np.quantile(simpson_error_coefficients, 0.9))
    simpson_seconds_per_ordinate = float(
        simpson_cost_probe["seconds_per_pdf_ordinate"].median()
    )
    simpson_time_coefficient = simpson_error_coefficient * simpson_seconds_per_ordinate
    adaptive_seconds_per_call = float(
        np.median(
            adaptive_tolerance_timings["median_seconds_per_evaluation"]
            / adaptive_tolerance_timings["integrand_evaluations_mean"]
        )
    )
    pyages_one_trace_median = float(
        pyages_hot_path.loc[
            pyages_hot_path["tracer_count"] == 1,
            "varying_parameters_seconds_per_evaluation",
        ].median()
    )
    pyages_four_trace_median = float(
        pyages_hot_path.loc[
            pyages_hot_path["tracer_count"] == 4,
            "varying_parameters_seconds_per_evaluation",
        ].median()
    )
    focus_costs = same_tolerance_costs.loc[
        same_tolerance_costs["scale_years"] == config.figure_focus_scale
    ].set_index("target_maximum_relative_error")
    focus_adaptive_ratio = float(
        focus_costs.loc[1.0e-10, "adaptive_to_pyages_time_ratio"]
    )
    focus_simpson_ratios = {
        tolerance: float(focus_costs.loc[tolerance, "simpson_to_pyages_time_ratio"])
        for tolerance in (1.0e-2, 1.0e-3, 1.0e-4, 1.0e-10)
    }
    curve_indexed = time_curve_summary.set_index("method")
    time_curve_pyages_error = float(
        curve_indexed.loc["pyages_cdf_pfm", "maximum_absolute_relative_error"]
    )
    time_curve_simpson_max = float(
        curve_indexed.loc[
            curve_indexed.index.to_series().str.startswith("simpson_"),
            "maximum_absolute_relative_error",
        ].max()
    )
    verdict = (
        "PASS — les cas ciblés exposent l’aliasing de la grille régulière, "
        "tandis que PyAges reste cohérent avec la référence adaptative indépendante."
        if simpson_max > 0.1 and pyages_max < 2.0e-4
        else "REVIEW — les deux seuils démonstratifs prédéclarés ne sont pas atteints."
    )
    text = f"""# Benchmark de discrétisation de l’exponentielle shiftée

## Verdict

**{verdict}**

Le chronométrage a été repris sur le chemin chaud réellement utilisé en
calibration : construction et lecture des traceurs hors boucle, `prepare()` une
seule fois, partage des grilles et noyaux immuables par `clone_prepared()`, puis
`set_param_from_array()` et convolution à chaque proposition. Le coût du réglage
des paramètres est donc inclus. Les identités des grilles et des noyaux restent
inchangées pendant tous les appels et aucune histoire de traceur n’est recalculée.

Pour `mu={config.figure_focus_scale:g}` an, Simpson régulier demande dans ce test
environ **{_format_large_count(one_percent_n)} intervalles pour 1 %**,
**{_format_large_count(tenth_percent_n)} pour 0,1 %** et
**{_format_large_count(hundredth_percent_n)} pour 0,01 %** d’erreur maximale sur
les phases testées. Atteindre la tolérance relative `1e-10` de la référence
adaptative demanderait par extrapolation d’ordre 1 environ
**{_format_large_count(adaptive_precision_n)} intervalles** : ce n’est plus une
stratégie matériellement compétitive. Cette extrapolation n’est pas présentée
comme une mesure directe.

Sur le balayage CFC-11, l’écart relatif absolu maximal de PyAges est
`{pyages_max:.6g}`, contre `{simpson_max:.6g}`
(`{100.0 * simpson_max:.1f} %`) pour N=200 ou N=1000. Sur cette machine, la
quadrature adaptative coûte entre `{minimum_speed_ratio:.2f}×` et
`{maximum_speed_ratio:.2f}×` le temps de l’évaluation PyAges préparée à un
traceur.

## Relation empirique entre précision et temps

![Rapports de temps à tolérance commune](figures/figure6_same_tolerance_speed_ratio.png)

Sur les résolutions fines testées, Simpson suit très précisément la loi

`erreur_max ≈ A / (mu × N)`, avec `A={simpson_error_coefficient:.3g} an`
(quantiles 10–90 % : `{simpson_error_coefficient_q10:.3g}`–
`{simpson_error_coefficient_q90:.3g}`).

Ce comportement d’ordre 1 vient du front mobile du support. Avec le débit
mesuré de `{1.0e9 * simpson_seconds_per_ordinate:.3g} ns` par ordonnée, on
obtient la loi de coût favorable

`temps_Simpson ≈ {simpson_time_coefficient:.3g} / (mu × tolérance) s`

par traceur et par proposition. Le coût augmente donc inversement à la largeur
du pic et à la tolérance demandée. PyAges ne suit pas cette divergence : son
temps médian préparé est `{1000.0 * pyages_one_trace_median:.3g} ms` pour un
traceur et `{1000.0 * pyages_four_trace_median:.3g} ms` pour quatre traceurs sur
les `mu` testés. L’adaptatif suit plutôt
`temps_adaptatif ≈ {1.0e6 * adaptive_seconds_per_call:.3g} µs × nombre_appels`.
Ses nœuds et subdivisions sont reconstruits à chaque proposition ; seule la
chronologie interpolée est réutilisée.

### Comparaison à tolérance demandée commune, `mu={config.figure_focus_scale:g}` an

{_markdown_table(same_tolerance_table)}

À `1e-10`, l’adaptatif est ici `{focus_adaptive_ratio:.2f}×` plus coûteux que le
chemin PyAges de calibration à un traceur. Pour Simpson, les rapports sont
`{focus_simpson_ratios[1.0e-2]:.2f}×`,
`{focus_simpson_ratios[1.0e-3]:.2f}×`,
`{focus_simpson_ratios[1.0e-4]:.2f}×` et
`{focus_simpson_ratios[1.0e-10]:.3g}×` aux tolérances respectives `1e-2`,
`1e-3`, `1e-4` et `1e-10`. Les temps adaptatifs de chaque ligne ont été
remesurés avec la tolérance correspondante : il ne s’agit pas du temps à
`1e-10` recopié sur les tolérances plus lâches.

### Projection sur les 44 343 000 propositions de la campagne auditée

{_markdown_table(campaign_table)}

Cette projection suppose quatre convolutions CFC-11 indépendantes et un coût
linéaire en nombre de traceurs. Elle sert à donner l’ordre de grandeur du gain,
pas à reconstruire les `101,45 h` réellement observées : la campagne mélange
des traceurs, des LPM simples et composites, ainsi que tout le travail du
sampler. Elle montre néanmoins pourquoi un surcoût de quelques millisecondes par
proposition devient rapidement plusieurs dizaines ou centaines d’heures.

## Symptôme sur une courbe forward CFC

![Courbe temporelle CFC-11](figures/figure5_cfc11_time_curve_aliasing.png)

La figure applique une distribution fixe (`mu={config.time_curve_scale:g}` an,
`shift={config.time_curve_shift:g}` an) au vecteur de réponses CFC-11 entre
`{config.time_curve_date_min:g}` et `{config.time_curve_date_max:g}`. La courbe
adaptative est lisse et PyAges la recouvre avec une erreur relative maximale de
`{time_curve_pyages_error:.3g}`. À l’inverse, la grille Simpson régulière atteint
jusqu’à `{100.0 * time_curve_simpson_max:.1f} %` d’erreur et transforme la
chronologie en oscillations artificielles. Quand la date change, la borne d’âge
et le pas de la grille régulière changent aussi ; le pic étroit traverse donc
successivement les phases de grille défavorables déjà observées dans le
balayage des paramètres.

{_markdown_table(time_curve_table)}

## Résolution nécessaire pour Simpson

![Convergence de Simpson](figures/figure4_simpson_resolution_requirement.png)

Pour chaque couple `(mu, N)`, l’erreur publiée est le maximum sur
`{config.simpson_anchor_count}` positions et `{config.simpson_phase_count}`
phases par pas de grille. La référence est l’intégrale fermée de la réponse
CFC-11 affine par morceaux : elle n’ajoute donc pas d’erreur de quadrature. Le
front mobile du support produit une convergence globale d’ordre 1, malgré
l’ordre formel supérieur de Simpson sur une intégrande lisse et fixe.

{_markdown_table(requirement_table)}

Les lignes « mesuré » donnent le premier N de la grille d’essais qui passe le
seuil, avec le dernier N qui échoue. Les lignes `1e-10` dépassent les
{_format_large_count(max(config.simpson_convergence_intervals))} intervalles
effectivement testés ; elles utilisent la médiane de `N × erreur` sur les quatre
résolutions les plus fines. Le temps projeté part du débit mesuré après
préparation sur N={_format_large_count(probe_intervals)}. La mémoire indiquée est
un minimum pour seulement trois vecteurs `float64` ; elle n’inclut ni temporaires
ni allocations Python.

### Cas très étroits

{_markdown_table(narrow_table)}

Les valeurs de `mu=0,02` et `0,05` an confirment que N=200 et N=1000 deviennent
encore moins fiables. Le critère utile n’est pas N seul, mais le rapport entre le
pas `Δt` et la largeur `mu`, ainsi que la phase du front par rapport aux nœuds.

## Coût préparé de PyAges

{_markdown_table(hot_path_table)}

Deux scénarios sont mesurés : un traceur CFC-11 et le groupe de production
`cfc11, cfc12, cfc113, sf6`. « fixe » reproduit le test historique où les mêmes
paramètres sont reconvolués ; « variable » est le coût pertinent pour une
simulation ou une calibration, car chaque appel valide et installe un nouveau
couple `(mu, shift)`. Le temps du setter est aussi isolé : la différence restante
vient de la convolution, pas d’une préparation cachée. Chaque ligne est la
médiane de `{config.pyages_hot_path_repeat}` répétitions de
`{config.pyages_hot_path_evaluation_count}` évaluations. La préparation et le
clone de chaîne sont payés une fois, hors de la boucle des propositions.

## Comparaison des opérateurs à faible N

![Coût des évaluations répétées](figures/figure3a_repeated_evaluation_cost.png)

{_markdown_table(timing_table)}

La préparation est comptée séparément pour chaque méthode. Simpson réutilise les
âges, les réponses du traceur et les poids ; chaque proposition ne recalcule que
les ordonnées de PDF et leur produit scalaire. PyAges réutilise sa grille de
traceur et son noyau d’intégration ; chaque proposition calcule vectoriellement
la CDF et le premier moment partiel, puis somme les contributions des bins.
L’adaptatif réutilise la chronologie interpolée mais doit réévaluer et subdiviser
l’intégrale scalaire à chaque proposition.

- Simpson N=200 et N=1000 utilisent 201 et 1 001 ordonnées de PDF ;
- PyAges utilise `{pyages_edges}` bords, soit `{2 * pyages_edges}` ordonnées
  cumulatives, pour `{pyages_bins}` bins ;
- l’adaptatif effectue ici en moyenne `{adaptive_mean_min:.0f}` à
  `{adaptive_mean_max:.0f}` appels d’intégrande par convolution, avec un maximum
  observé de `{adaptive_count_max}`.

Ces comptes ne sont pas des opérations élémentaires équivalentes. N=200 ou
N=1000 est très rapide précisément parce que la précision n’est pas comparable
sur les pics étroits. Le tableau de résolution ci-dessus est celui qu’il faut
utiliser pour comparer les coûts à précision donnée.

## Exactitude des balayages principaux

### Cas affine synthétique

{_markdown_table(affine_table)}

### CFC-11 en 2010

{_markdown_table(cfc_table)}

## Figure recommandée pour l’article

![Oscillations de concentration CFC-11](figures/figure2a_cfc11_concentration_aliasing.png)

`figure2a_cfc11_concentration_aliasing` reste la figure autonome recommandée :
elle montre directement l’accord PyAges–adaptatif et les oscillations de Simpson
pour `mu={config.figure_focus_scale:g}` an. `figure4` documente séparément le
nombre de pas requis, `figure5` montre le symptôme sur une chronologie CFC et
`figure6` donne directement le rapport de temps à tolérance commune.

## Protocole

- échelles exponentielles : `{", ".join(f"{value:g}" for value in config.scales)}` an ;
- shift : `{config.shift_min:g}`–`{config.shift_max:g}` an sur
  `{config.shift_count}` positions pour les figures ;
- Simpson illustratif : `{", ".join(str(value) for value in config.regular_intervals)}`
  intervalles (`{regular_spacings}`) ;
- référence adaptative : coordonnée normalisée `x=(age-shift)/mu`, ruptures de
  chronologie explicites, `epsrel={config.adaptive_relative_tolerance:g}` et
  `epsabs={config.adaptive_absolute_tolerance:g}` ;
- probabilité maximale de queue omise : `{config.adaptive_tail_probability:g}` ;
- date d’observation CFC-11 : `{config.observation_date:g}` ;
- grille traceur PyAges : `{pyages_bins}` bins, préparée une fois.

## Autres distributions à tester

Les meilleurs compléments sont une uniforme étroite (deux fronts de support),
une bêta bornée avec `alpha=beta` élevés (pic lisse intérieur), une inverse
gaussienne shiftée à faible `sigma`, et une lognormale à faible `sigma`. Elles
permettent de séparer trois causes : front discontinu, pic lisse très étroit et
asymétrie. Gamma et Weibull peuvent aussi se concentrer, mais exigent des
paramètres de forme plus extrêmes. Une Dirac n’est pas adaptée à ce test :
PyAges la traite analytiquement comme une masse ponctuelle.

## Portée et limites

- Les temps absolus décrivent cette machine ; les rapports et les ordres de
  grandeur sont plus transportables que les millisecondes.
- Les projections de Simpson supposent un coût linéaire en N et sont des bornes
  favorables : les très grands vecteurs subiront aussi la hiérarchie mémoire.
- Le test isole l’opérateur direct préparé ; il ne mesure ni MCMC, ni E/S, ni
  diagnostics, ni orchestration du workflow complet.
- La référence adaptative exploite le support shifté connu et les ruptures de
  chronologie : c’est un comparateur fort, pas une implémentation naïve.

## Reproduction

```powershell
python -m scripts.qualification.benchmark_shifted_exponential_discretization `
  --output C:\\pyages-runs\\shifted-exponential-discretization-rc
```

Le répertoire de sortie doit être nouveau ou vide. La publication des résultats
est atomique : une exécution interrompue ne remplace jamais un dossier complet.

Les preuves lisibles par machine sont `analytical_sweep.csv`, `cfc11_sweep.csv`,
`cfc11_time_curve.csv`, `cfc11_time_curve_summary.csv`,
`regularity_summary.csv`, `timing_summary.csv`,
`adaptive_tolerance_timings.csv`, `pyages_hot_path_audit.csv`,
`simpson_convergence.csv`, `simpson_requirements.csv`,
`simpson_cost_probe.csv`, `same_tolerance_costs.csv`, `summary.json` et
`manifest.json`.
"""
    (output / "REPORT.md").write_text(text, encoding="utf-8", newline="\n")
    return text
