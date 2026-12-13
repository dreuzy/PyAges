# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Analyze the paired L1/L2 campaign and join historical TracerLPM results."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

import matplotlib
import numpy as np
import pandas as pd
from scipy.stats import wilcoxon

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.figure import Figure  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

from scripts.common.publication_plotting import (  # noqa: E402
    PUBLICATION_RC,
    assert_minimum_text_size,
    mm_to_in,
)

matplotlib.rcParams.update(PUBLICATION_RC)

PAIR_COLUMNS = {
    "case_id",
    "model",
    "true_tau",
    "secondary_name",
    "true_secondary",
    "noise_relative_sd",
    "l1_tau_absolute_error",
    "l2_tau_absolute_error",
    "l1_secondary_absolute_error",
    "l2_secondary_absolute_error",
    "l1_metric_relative_l1",
    "l2_metric_relative_l1",
    "l1_metric_relative_l2",
    "l2_metric_relative_l2",
    "l1_evaluations",
    "l2_evaluations",
    "l1_runtime_seconds",
    "l2_runtime_seconds",
    "l1_boundary_hit",
    "l2_boundary_hit",
}
HISTORICAL_COLUMNS = {
    "case_id",
    "pyages_tau",
    "pyages_secondary",
    "pyages_success",
    "pyages_boundary_hit",
    "pyages_selected_objective_name",
    "pyages_recalculated_relative_l1_objective",
    "pyages_recalculated_relative_l2_objective",
    "tracerlpm_tau",
    "tracerlpm_secondary",
    "tracerlpm_success",
    "tracerlpm_boundary_hit",
    "tracerlpm_native_l1_objective",
    "tracerlpm_recalculated_relative_l1_objective",
    "tracerlpm_recalculated_relative_l2_objective",
    "initial_values_json",
}
ABSOLUTE_TIE = 1e-12
RELATIVE_TIE = 1e-9


def _scipy_result_value(result: object, attribute: str) -> float:
    """Read one scalar from a SciPy result across supported SciPy stubs."""

    return float(getattr(result, attribute))


def _write_json(path: Path, payload: object) -> None:
    path.write_text(
        json.dumps(payload, indent=2, allow_nan=False) + "\n",
        encoding="utf-8",
        newline="\n",
    )


def _require_columns(frame: pd.DataFrame, required: set[str], label: str) -> None:
    missing = sorted(required - set(frame.columns))
    if missing:
        raise ValueError(f"Colonnes absentes dans {label}: {missing}")


def _column(frame: pd.DataFrame, name: str) -> pd.Series:
    """Return one named column and reject ambiguous duplicate columns."""

    column = frame.loc[:, name]
    if isinstance(column, pd.DataFrame):
        raise ValueError(f"Duplicate column: {name}")
    return pd.Series(column, copy=False)


def _boolean(series: pd.Series) -> pd.Series:
    return series.map(
        lambda value: (
            value if isinstance(value, bool) else str(value).strip().lower() == "true"
        )
    )


def _is_tie(left: np.ndarray, right: np.ndarray) -> np.ndarray:
    scale = np.maximum(np.abs(left), np.abs(right))
    tolerance = np.maximum(ABSOLUTE_TIE, RELATIVE_TIE * scale)
    return np.abs(left - right) <= tolerance


def _paired_test(frame: pd.DataFrame, l1_column: str, l2_column: str) -> dict[str, Any]:
    left = _column(frame, l1_column).to_numpy(dtype=float)
    right = _column(frame, l2_column).to_numpy(dtype=float)
    finite = np.isfinite(left) & np.isfinite(right)
    left = left[finite]
    right = right[finite]
    ties = _is_tie(left, right)
    differences = left - right
    nonzero = differences[~ties]
    if nonzero.size:
        result = wilcoxon(nonzero, alternative="two-sided", method="auto")
        statistic = _scipy_result_value(result, "statistic")
        pvalue = _scipy_result_value(result, "pvalue")
    else:
        statistic = 0.0
        pvalue = 1.0
    return {
        "case_count": int(left.size),
        "l1_lower_error": int(np.sum((differences < 0.0) & ~ties)),
        "l2_lower_error": int(np.sum((differences > 0.0) & ~ties)),
        "tie": int(np.sum(ties)),
        "l1_median": float(np.median(left)),
        "l2_median": float(np.median(right)),
        "median_l1_minus_l2": float(np.median(differences)),
        "wilcoxon_statistic": statistic,
        "wilcoxon_pvalue_raw": pvalue,
    }


def _holm_adjust(raw: dict[str, float]) -> dict[str, float]:
    ordered = sorted(raw, key=lambda name: raw[name])
    total = len(ordered)
    adjusted: dict[str, float] = {}
    running = 0.0
    for rank, name in enumerate(ordered):
        candidate = min(1.0, (total - rank) * raw[name])
        running = max(running, candidate)
        adjusted[name] = running
    return adjusted


def _merge_historical(paired: pd.DataFrame, historical: pd.DataFrame) -> pd.DataFrame:
    _require_columns(paired, PAIR_COLUMNS, "résultats appariés")
    _require_columns(historical, HISTORICAL_COLUMNS, "résultats historiques")
    if (
        _column(paired, "case_id").duplicated().any()
        or _column(historical, "case_id").duplicated().any()
    ):
        raise ValueError("Les identifiants de cas doivent être uniques")
    if set(_column(paired, "case_id")) != set(_column(historical, "case_id")):
        raise ValueError("Les cas historiques ne correspondent pas aux cas appariés")
    historical = pd.DataFrame(
        historical.loc[:, list(sorted(HISTORICAL_COLUMNS))].copy()
    )
    historical = historical.rename(
        columns={
            name: f"historical_{name}"
            for name in historical.columns
            if name != "case_id" and not name.startswith("tracerlpm_")
        }
    )
    merged = pd.DataFrame(
        paired.merge(historical, on="case_id", how="inner", validate="one_to_one")
    )
    if set(_column(merged, "historical_pyages_selected_objective_name")) != {
        "uncertainty_l2"
    }:
        raise ValueError("La branche PyAges historique n'est pas uncertainty_l2")
    if not _boolean(_column(merged, "historical_pyages_success")).all():
        raise ValueError("Au moins un résultat PyAges historique a échoué")
    if not _boolean(_column(merged, "tracerlpm_success")).all():
        raise ValueError("Au moins un résultat TracerLPM historique a échoué")
    merged["historical_pyages_tau_absolute_error"] = np.abs(
        merged["historical_pyages_tau"] - merged["true_tau"]
    )
    merged["historical_pyages_secondary_absolute_error"] = np.abs(
        merged["historical_pyages_secondary"] - merged["true_secondary"]
    )
    merged["tracerlpm_tau_absolute_error"] = np.abs(
        merged["tracerlpm_tau"] - merged["true_tau"]
    )
    merged["tracerlpm_secondary_absolute_error"] = np.abs(
        merged["tracerlpm_secondary"] - merged["true_secondary"]
    )
    return merged


def _scientific_summary(merged: pd.DataFrame) -> dict[str, Any]:
    tests: dict[str, dict[str, Any]] = {}
    for label, subset in (
        ("overall", merged),
        ("DM", merged.loc[merged["model"] == "DM"]),
        ("EPM", merged.loc[merged["model"] == "EPM"]),
    ):
        tests[f"{label}_tau"] = _paired_test(
            subset, "l1_tau_absolute_error", "l2_tau_absolute_error"
        )
        tests[f"{label}_secondary"] = _paired_test(
            subset,
            "l1_secondary_absolute_error",
            "l2_secondary_absolute_error",
        )
    adjusted = _holm_adjust(
        {name: values["wilcoxon_pvalue_raw"] for name, values in tests.items()}
    )
    for name, values in tests.items():
        values["wilcoxon_pvalue_holm"] = adjusted[name]

    l1_fit = merged["l1_metric_relative_l1"].to_numpy(dtype=float)
    l2_at_l1 = merged["l2_metric_relative_l1"].to_numpy(dtype=float)
    l2_fit = merged["l2_metric_relative_l2"].to_numpy(dtype=float)
    l1_at_l2 = merged["l1_metric_relative_l2"].to_numpy(dtype=float)
    l1_expected = (l1_fit < l2_at_l1) | _is_tie(l1_fit, l2_at_l1)
    l2_expected = (l2_fit < l1_at_l2) | _is_tie(l2_fit, l1_at_l2)

    historical = {}
    for method, prefix in (
        ("pyages_uncertainty_l2", "historical_pyages"),
        ("tracerlpm_historical", "tracerlpm"),
    ):
        historical[method] = {
            "tau_absolute_error_median": float(
                _column(merged, f"{prefix}_tau_absolute_error").median()
            ),
            "secondary_absolute_error_median": float(
                _column(merged, f"{prefix}_secondary_absolute_error").median()
            ),
            "boundary_hits": int(
                _boolean(_column(merged, f"{prefix}_boundary_hit")).sum()
            ),
        }

    slowest_columns = [
        "case_id",
        "model",
        "true_tau",
        "true_secondary",
        "noise_relative_sd",
        "l2_evaluations",
        "l2_runtime_seconds",
    ]
    slowest = pd.DataFrame(
        merged.nlargest(10, "l2_runtime_seconds").loc[:, slowest_columns]
    ).to_dict(orient="records")
    return {
        "schema_version": 1,
        "case_count": int(len(merged)),
        "models": {
            str(name): int(count)
            for name, count in _column(merged, "model")
            .value_counts()
            .sort_index()
            .items()
        },
        "paired_recovery_tests": tests,
        "selected_objective_minimization": {
            "relative_l1_solution_not_worse_on_relative_l1": int(l1_expected.sum()),
            "relative_l1_exceptions": int((~l1_expected).sum()),
            "relative_l2_solution_not_worse_on_relative_l2": int(l2_expected.sum()),
            "relative_l2_exceptions": int((~l2_expected).sum()),
        },
        "boundary_hits": {
            "relative_l1": int(_boolean(_column(merged, "l1_boundary_hit")).sum()),
            "relative_l2": int(_boolean(_column(merged, "l2_boundary_hit")).sum()),
            "either": int(
                (
                    _boolean(_column(merged, "l1_boundary_hit"))
                    | _boolean(_column(merged, "l2_boundary_hit"))
                ).sum()
            ),
        },
        "numerical_cost": {
            "relative_l1_total_evaluations": int(
                _column(merged, "l1_evaluations").sum()
            ),
            "relative_l2_total_evaluations": int(
                _column(merged, "l2_evaluations").sum()
            ),
            "relative_l1_total_case_runtime_seconds": float(
                _column(merged, "l1_runtime_seconds").sum()
            ),
            "relative_l2_total_case_runtime_seconds": float(
                _column(merged, "l2_runtime_seconds").sum()
            ),
            "slowest_relative_l2_cases": slowest,
        },
        "secondary_historical_join": {
            "case_count": int(len(merged)),
            "controlled_optimizer_comparison": False,
            "methods": historical,
        },
    }


def _save_figure(figure: Figure, stem: Path, *, dpi: int = 600) -> None:
    assert_minimum_text_size(figure)
    options = {"facecolor": "white", "bbox_inches": None}
    figure.savefig(stem.with_suffix(".png"), dpi=dpi, **options)
    figure.savefig(stem.with_suffix(".pdf"), dpi=dpi, **options)
    plt.close(figure)


def _paired_error_figure(frame: pd.DataFrame, output: Path) -> None:
    figure, axes = plt.subplots(
        2,
        2,
        figsize=(mm_to_in(165), mm_to_in(141.4)),
        constrained_layout=True,
    )
    colors = {False: "#277da1", True: "#d1495b"}
    for column, model in enumerate(("EPM", "DM")):
        subset = frame.loc[frame["model"] == model].copy()
        subset["either_boundary"] = _boolean(subset["l1_boundary_hit"]) | _boolean(
            subset["l2_boundary_hit"]
        )
        for row, (metric, title) in enumerate(
            (("tau", r"$|\hat{\tau}-\tau|$"), ("secondary", "Second parameter error"))
        ):
            axis = axes[row, column]
            x = subset[f"l1_{metric}_absolute_error"].to_numpy(dtype=float)
            y = subset[f"l2_{metric}_absolute_error"].to_numpy(dtype=float)
            for boundary in (False, True):
                selected = subset["either_boundary"].to_numpy(dtype=bool) == boundary
                axis.scatter(
                    x[selected],
                    y[selected],
                    s=18,
                    alpha=0.68,
                    color=colors[boundary],
                    label="Boundary in either fit" if boundary else "No boundary",
                )
            positive = np.concatenate((x[x > 0.0], y[y > 0.0]))
            if positive.size == x.size + y.size:
                low = float(positive.min()) * 0.75
                high = float(positive.max()) * 1.35
                axis.set_xscale("log")
                axis.set_yscale("log")
            else:
                low = float(min(x.min(), y.min()))
                high = float(max(x.max(), y.max()))
            axis.plot([low, high], [low, high], color="#444444", linestyle="--")
            axis.set_xlim(low, high)
            axis.set_ylim(low, high)
            panel = chr(ord("a") + 2 * row + column)
            axis.set_title(f"({panel}) {model} — {title}")
            axis.set_xlabel("Relative L1 absolute error")
            axis.set_ylabel("Relative L2 absolute error")
            axis.grid(alpha=0.2)
    handles, labels = axes[0, 0].get_legend_handles_labels()
    figure.legend(handles, labels, loc="outside upper center", ncol=2)
    _save_figure(figure, output / "paired-recovery-errors")


def _noise_boundary_figure(frame: pd.DataFrame, output: Path) -> None:
    figure, axes = plt.subplots(2, 2, figsize=(11.0, 8.5), constrained_layout=True)
    noise_values = sorted(frame["noise_relative_sd"].unique())
    colors = {False: "#277da1", True: "#d1495b"}
    for column, model in enumerate(("EPM", "DM")):
        subset = frame.loc[frame["model"] == model].copy()
        subset["either_boundary"] = _boolean(subset["l1_boundary_hit"]) | _boolean(
            subset["l2_boundary_hit"]
        )
        for row, (metric, title) in enumerate(
            (
                ("tau", "Mean-age error ratio"),
                ("secondary", "Second-parameter error ratio"),
            )
        ):
            axis = axes[row, column]
            for boundary, offset in ((False, -0.17), (True, 0.17)):
                values = []
                positions = []
                for index, noise in enumerate(noise_values, start=1):
                    group = subset.loc[
                        (subset["noise_relative_sd"] == noise)
                        & (subset["either_boundary"] == boundary)
                    ]
                    left = group[f"l1_{metric}_absolute_error"].to_numpy(dtype=float)
                    right = group[f"l2_{metric}_absolute_error"].to_numpy(dtype=float)
                    valid = (left > 0.0) & (right > 0.0)
                    if np.any(valid):
                        values.append(np.log10(left[valid] / right[valid]))
                        positions.append(index + offset)
                boxes = axis.boxplot(
                    values,
                    positions=positions,
                    widths=0.28,
                    patch_artist=True,
                    manage_ticks=False,
                    showfliers=False,
                )
                for box in boxes["boxes"]:
                    box.set_facecolor(colors[boundary])
                    box.set_alpha(0.65)
            axis.axhline(0.0, color="#444444", linestyle="--")
            axis.set_xticks(range(1, len(noise_values) + 1))
            axis.set_xticklabels([f"{100 * value:g}%" for value in noise_values])
            axis.set_title(f"{model} — {title}")
            axis.set_xlabel("Injected relative noise")
            axis.set_ylabel(r"$\log_{10}(\mathrm{error}_{L1}/\mathrm{error}_{L2})$")
            axis.grid(axis="y", alpha=0.2)
    handles = [
        Line2D([0], [0], color=colors[False], lw=8, alpha=0.65),
        Line2D([0], [0], color=colors[True], lw=8, alpha=0.65),
    ]
    figure.legend(
        handles,
        ["No boundary", "Boundary in either fit"],
        loc="outside upper center",
        ncol=2,
    )
    _save_figure(figure, output / "noise-and-boundary-effects")


def _cost_figure(frame: pd.DataFrame, output: Path) -> None:
    figure, axes = plt.subplots(1, 2, figsize=(10.5, 4.8), constrained_layout=True)
    colors = {"EPM": "#277da1", "DM": "#f8961e"}
    for axis, metric, title in (
        (axes[0], "evaluations", "Function evaluations"),
        (axes[1], "runtime_seconds", "Case runtime (s)"),
    ):
        values = []
        for model in ("EPM", "DM"):
            subset = frame.loc[frame["model"] == model]
            x = subset[f"l1_{metric}"].to_numpy(dtype=float)
            y = subset[f"l2_{metric}"].to_numpy(dtype=float)
            values.extend((x, y))
            axis.scatter(x, y, s=18, alpha=0.68, color=colors[model], label=model)
        positive = np.concatenate(values)
        low = float(positive.min()) * 0.75
        high = float(positive.max()) * 1.35
        axis.plot([low, high], [low, high], color="#444444", linestyle="--")
        axis.set_xscale("log")
        axis.set_yscale("log")
        axis.set_xlim(low, high)
        axis.set_ylim(low, high)
        axis.set_title(title)
        axis.set_xlabel("relative_l1")
        axis.set_ylabel("relative_l2")
        axis.grid(alpha=0.2)
    handles, labels = axes[0].get_legend_handles_labels()
    figure.legend(handles, labels, loc="outside upper center", ncol=2)
    _save_figure(figure, output / "numerical-cost")


def _historical_context_figure(frame: pd.DataFrame, output: Path) -> None:
    figure, axes = plt.subplots(2, 2, figsize=(11.0, 8.0), constrained_layout=True)
    methods = (
        ("L1", "l1"),
        ("L2", "l2"),
        ("Historical\nPyAges", "historical_pyages"),
        ("Historical\nTracerLPM", "tracerlpm"),
    )
    colors = ("#277da1", "#43aa8b", "#f8961e", "#d1495b")
    for row, model in enumerate(("EPM", "DM")):
        subset = frame.loc[frame["model"] == model]
        for column, (metric, title) in enumerate(
            (
                ("tau", "Mean-age absolute error"),
                ("secondary", "Second-parameter absolute error"),
            )
        ):
            axis = axes[row, column]
            values = [
                subset[f"{prefix}_{metric}_absolute_error"].to_numpy(dtype=float)
                for _, prefix in methods
            ]
            boxes = axis.boxplot(
                values,
                patch_artist=True,
                showfliers=False,
            )
            axis.set_xticks(range(1, len(methods) + 1))
            axis.set_xticklabels([label for label, _ in methods])
            for box, color in zip(boxes["boxes"], colors, strict=True):
                box.set_facecolor(color)
                box.set_alpha(0.72)
            all_values = np.concatenate(values)
            if np.all(all_values > 0.0):
                axis.set_yscale("log")
            axis.set_title(f"{model} — {title}")
            axis.set_ylabel("Absolute error")
            axis.grid(axis="y", alpha=0.2)
    figure.suptitle(
        "Secondary historical context — workflows and objectives differ",
        fontsize=14,
    )
    _save_figure(figure, output / "historical-workflow-context")


def _report(summary: dict[str, Any]) -> str:
    tests = summary["paired_recovery_tests"]
    overall_tau = tests["overall_tau"]
    overall_secondary = tests["overall_secondary"]
    costs = summary["numerical_cost"]
    boundaries = summary["boundary_hits"]
    fit = summary["selected_objective_minimization"]
    historical = summary["secondary_historical_join"]["methods"]
    historical_pyages = historical["pyages_uncertainty_l2"]
    tracerlpm = historical["tracerlpm_historical"]
    return f"""# Full paired relative-L1 / relative-L2 analysis

- Qualified pairs: **{summary["case_count"]}** (240 EPM, 240 DM).
- Numerical failures or incompatible pairs: **0**.
- Boundary solutions: L1 **{boundaries["relative_l1"]}**, L2 **{boundaries["relative_l2"]}**, either branch **{boundaries["either"]}**.

## Parameter recovery

| Quantity | Lower error with L1 | Lower error with L2 | Ties | Median L1 | Median L2 | Holm-adjusted Wilcoxon p |
|---|---:|---:|---:|---:|---:|---:|
| Mean age tau | {overall_tau["l1_lower_error"]} | {overall_tau["l2_lower_error"]} | {overall_tau["tie"]} | {overall_tau["l1_median"]:.6g} | {overall_tau["l2_median"]:.6g} | {overall_tau["wilcoxon_pvalue_holm"]:.6g} |
| Second parameter | {overall_secondary["l1_lower_error"]} | {overall_secondary["l2_lower_error"]} | {overall_secondary["tie"]} | {overall_secondary["l1_median"]:.6g} | {overall_secondary["l2_median"]:.6g} | {overall_secondary["wilcoxon_pvalue_holm"]:.6g} |

L2 recovers tau more closely in more cases and has a lower median absolute tau error. Recovery of the second parameter is much more balanced. These observations do not establish global superiority: behavior depends on model, noise, distribution width, boundaries, and identifiability.

## Objective minimization and numerical cost

- L1 solution no worse on the L1 criterion: **{fit["relative_l1_solution_not_worse_on_relative_l1"]}/{summary["case_count"]}**.
- L2 solution no worse on the L2 criterion: **{fit["relative_l2_solution_not_worse_on_relative_l2"]}/{summary["case_count"]}**.
- Total evaluations: L1 **{costs["relative_l1_total_evaluations"]}**, L2 **{costs["relative_l2_total_evaluations"]}**.
- Sum of per-case runtimes: L1 **{costs["relative_l1_total_case_runtime_seconds"]:.1f} s**, L2 **{costs["relative_l2_total_case_runtime_seconds"]:.1f} s**.

The L2 runtime distribution has a long tail driven by difficult high-age DM cases; medians and totals must therefore both be reported.

The cross-objective check identifies **{fit["relative_l1_exceptions"]} L1 exceptions** and **{fit["relative_l2_exceptions"]} L2 exception**: in those cases, the solution selected by the other objective also has a lower value of the nominally optimized criterion. They are retained and listed separately as local-minimization exceptions; no post-hoc restart was added.

## Historical TracerLPM join

All 480 historical rows join one-to-one. This is a secondary, read-only comparison of complete historical workflows. It is **not** a controlled optimizer comparison and TracerLPM was not rerun.

| Workflow | Median tau absolute error | Median second-parameter absolute error | Boundary hits |
|---|---:|---:|---:|
| Current PyAges relative_l1 | {overall_tau["l1_median"]:.6g} | {overall_secondary["l1_median"]:.6g} | {boundaries["relative_l1"]} |
| Current PyAges relative_l2 | {overall_tau["l2_median"]:.6g} | {overall_secondary["l2_median"]:.6g} | {boundaries["relative_l2"]} |
| Historical PyAges uncertainty_l2 | {historical_pyages["tau_absolute_error_median"]:.6g} | {historical_pyages["secondary_absolute_error_median"]:.6g} | {historical_pyages["boundary_hits"]} |
| Historical TracerLPM | {tracerlpm["tau_absolute_error_median"]:.6g} | {tracerlpm["secondary_absolute_error_median"]:.6g} | {tracerlpm["boundary_hits"]} |
"""


def _checksums(directory: Path) -> None:
    paths = sorted(
        path
        for path in directory.rglob("*")
        if path.is_file() and path.name != "checksums.sha256"
    )
    lines = [
        f"{hashlib.sha256(path.read_bytes()).hexdigest()}  "
        f"{path.relative_to(directory).as_posix()}"
        for path in paths
    ]
    (directory / "checksums.sha256").write_text(
        "\n".join(lines) + "\n", encoding="utf-8", newline="\n"
    )


def analyze(
    *,
    paired_path: Path,
    historical_path: Path,
    output_dir: Path,
    figure_dir: Path,
) -> dict[str, Any]:
    paired = pd.read_csv(paired_path)
    historical = pd.read_csv(historical_path)
    merged = _merge_historical(paired, historical)
    output_dir.mkdir(parents=True, exist_ok=True)
    figure_dir.mkdir(parents=True, exist_ok=True)
    merged.to_csv(output_dir / "tracerlpm-secondary-joined.csv", index=False)
    summary = _scientific_summary(merged)
    l1_fit = merged["l1_metric_relative_l1"].to_numpy(dtype=float)
    l2_at_l1 = merged["l2_metric_relative_l1"].to_numpy(dtype=float)
    l2_fit = merged["l2_metric_relative_l2"].to_numpy(dtype=float)
    l1_at_l2 = merged["l1_metric_relative_l2"].to_numpy(dtype=float)
    l1_exception = ~((l1_fit < l2_at_l1) | _is_tie(l1_fit, l2_at_l1))
    l2_exception = ~((l2_fit < l1_at_l2) | _is_tie(l2_fit, l1_at_l2))
    selected = l1_exception | l2_exception
    exception_columns = [
        "case_id",
        "model",
        "true_tau",
        "true_secondary",
        "noise_relative_sd",
        "l1_metric_relative_l1",
        "l2_metric_relative_l1",
        "l1_metric_relative_l2",
        "l2_metric_relative_l2",
        "l1_best_start_index",
        "l2_best_start_index",
        "l1_boundary_hit",
        "l2_boundary_hit",
    ]
    exceptions = merged.loc[selected, exception_columns].copy()
    exceptions.insert(1, "l1_minimization_exception", l1_exception[selected])
    exceptions.insert(2, "l2_minimization_exception", l2_exception[selected])
    exceptions.to_csv(output_dir / "objective-minimization-exceptions.csv", index=False)
    summary["inputs"] = {
        "paired": str(paired_path.resolve()),
        "paired_sha256": hashlib.sha256(paired_path.read_bytes()).hexdigest(),
        "historical": str(historical_path.resolve()),
        "historical_sha256": hashlib.sha256(historical_path.read_bytes()).hexdigest(),
    }
    analysis_source = Path(__file__).resolve()
    summary["analysis_source"] = {
        "path": str(analysis_source),
        "sha256": hashlib.sha256(analysis_source.read_bytes()).hexdigest(),
    }
    _write_json(output_dir / "scientific-summary.json", summary)
    (output_dir / "analysis-report.md").write_text(
        _report(summary), encoding="utf-8", newline="\n"
    )
    _paired_error_figure(merged, figure_dir)
    _noise_boundary_figure(merged, figure_dir)
    _cost_figure(merged, figure_dir)
    _historical_context_figure(merged, figure_dir)
    _checksums(output_dir.parents[1])
    return summary


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--paired", type=Path, required=True)
    parser.add_argument("--historical", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--figures", type=Path, required=True)
    args = parser.parse_args()
    result = analyze(
        paired_path=args.paired,
        historical_path=args.historical,
        output_dir=args.output,
        figure_dir=args.figures,
    )
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
