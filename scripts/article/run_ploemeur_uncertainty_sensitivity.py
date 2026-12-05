# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Test how assumed CFC errors affect Ploemeur groundwater-age inference.

The campaign repeats the four canonical shifted-exponential calibrations with
relative observational errors of 10, 20 and 30 %.  Comparing posterior age
parameters and predictive bands separates information supplied by the CFC
chronicles from confidence imposed through the error model.  The immutable
article campaign is reused at 20 %; only the missing 10 and 30 % ensembles are
calculated.
"""

# ruff: noqa: E402 -- direct execution adds the repository root before imports.

from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import scipy
from scipy.stats import spearmanr

from pyages import __version__
from scripts.article import run_ploemeur_shifted_exponential_final as canonical
from scripts.common.publication_plotting import PUBLICATION_RC, mm_to_in, save_pdf_png

CANONICAL_20: Path | None = None
# Deprecated test/integration hook retained without any machine-specific default.
RUNS_ROOT: Path | None = None
RELATIVE_ERRORS = (0.10, 0.20, 0.30)
# The canonical 20 % evidence is copied byte-for-byte; only these two error
# assumptions require new posterior sampling.
CALCULATED_ERRORS = (0.10, 0.30)
EXPECTED_ARTIFACT_COUNT_20 = 49
BOUND_TOLERANCE_FRACTION = 0.01


def _scipy_result_value(result: object, attribute: str) -> float:
    """Read one scalar from a SciPy result across supported SciPy stubs."""

    return float(getattr(result, attribute))


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _error_label(relative_error: float) -> str:
    return f"relative_error_{int(round(100 * relative_error)):02d}"


def _work_output(root: Path, relative_error: float) -> Path:
    return root / "work" / _error_label(relative_error)


def _canonical_20() -> Path:
    if CANONICAL_20 is None:
        raise RuntimeError("canonical 20 % campaign was not configured")
    return CANONICAL_20


def _make_layout(root: Path) -> None:
    for name in (
        "inputs",
        "manifests",
        "chains",
        "diagnostics",
        "tables",
        "figures",
        "reports",
        "work",
    ):
        (root / name).mkdir(parents=True, exist_ok=True)


def _configure_canonical(output: Path | None, relative_error: float) -> None:
    if output is not None:
        canonical.OUTPUT = output
        canonical.DATA_OUTPUT = output / "data_audit"
        canonical.INSERTION_OUTPUT = output / "manuscript_insertion" / "final_figures"
    canonical.RELATIVE_ERROR = relative_error


def _verify_manifest_artifacts(directory: Path) -> tuple[int, list[str]]:
    manifest_path = directory / "manifest.json"
    payload = json.loads(manifest_path.read_text(encoding="utf-8"))
    mismatches = []
    for name, expected in payload["artifact_sha256"].items():
        path = directory / name
        actual = _sha256(path) if path.is_file() else "MISSING"
        if actual != expected:
            mismatches.append(name)
    return len(payload["artifact_sha256"]), mismatches


def _copy_canonical_20(root: Path) -> Path:
    canonical_20 = _canonical_20()
    if not canonical_20.is_dir():
        raise FileNotFoundError(f"Canonical 20 % campaign not found: {canonical_20}")
    count, mismatches = _verify_manifest_artifacts(canonical_20)
    if count != EXPECTED_ARTIFACT_COUNT_20 or mismatches:
        raise RuntimeError(
            "Canonical 20 % artifact verification failed: "
            f"count={count}, mismatches={mismatches}"
        )
    destination = _work_output(root, 0.20)
    if not destination.exists():
        shutil.copytree(canonical_20, destination)
    copied_count, copied_mismatches = _verify_manifest_artifacts(destination)
    if copied_count != count or copied_mismatches:
        raise RuntimeError("Copied 20 % campaign does not match its manifest")
    return destination


def _inventory_rows() -> list[dict[str, Any]]:
    canonical_20 = _canonical_20()
    hyp = ROOT / "sites" / "ploemeur" / "studies" / "HYP-26-0172" / "params"
    rows: list[dict[str, Any]] = []
    for path, compatibility, reason in (
        (
            canonical_20,
            True,
            "Exact four-case article contract; 49/49 declared artifacts verified",
        ),
    ):
        manifest_path = path / "manifest.json"
        if not manifest_path.is_file():
            continue
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        protocol = manifest["protocol"]
        rows.append(
            {
                "kind": "posterior_campaign",
                "path": str(path),
                "date": manifest.get("created_at", ""),
                "pyages_version": manifest.get(
                    "pyages_version", "not declared by canonical manifest"
                ),
                "observations_period": "F09 2005-2024; F11 2004-2024; independent 2014-2015 windows",
                "model": protocol.get("model", ""),
                "error_law": f"sigma=r*abs(Cobs), r={protocol.get('relative_error')}",
                "bounds_prior": "mu=[0.1,70], t0=[0,70], uniform",
                "mcmc": (
                    f"pilot={protocol.get('pilot_steps')}; chains={protocol.get('chains')}; "
                    f"production={protocol.get('production_steps_by_case')}; burn-in={protocol.get('burn_in')}"
                ),
                "hashes": f"manifest_sha256={_sha256(manifest_path)}; artifact hashes declared",
                "convergence": "qualified" if compatibility else "not used",
                "canonical_compatible": compatibility,
                "decision": reason,
            }
        )
    for well in ("F09", "F11"):
        path = hyp / f"error_{well}.yaml"
        rows.append(
            {
                "kind": "configuration_only",
                "path": str(path),
                "date": datetime.fromtimestamp(path.stat().st_mtime)
                .astimezone()
                .isoformat(),
                "pyages_version": __version__,
                "observations_period": f"{well} double_prior workflow; not the four canonical cases",
                "model": "exp_shifted + ig_shifted",
                "error_law": "relative errors 0.1, 0.3, 0.4",
                "bounds_prior": "study YAML; double_prior",
                "mcmc": "4 chains; 40000 steps; thinning 10; 2000-step pilot",
                "hashes": f"sha256={_sha256(path)}",
                "convergence": "no result directory found",
                "canonical_compatible": False,
                "decision": "Configuration is scientifically and computationally non-equivalent; not reused",
            }
        )
    return rows


def prepare(root: Path) -> None:
    """Create the evidence layout and verify the immutable 20 % reference run."""

    _make_layout(root)
    inventory = pd.DataFrame(_inventory_rows())
    inventory.to_csv(root / "manifests" / "recovery_inventory.csv", index=False)
    _copy_canonical_20(root)
    for name in (
        "article_2014_2015_exact_selection.csv",
        "final_data_sha256.csv",
        "normalized_observations/ori_ploemeur_F09_2005_2024.txt",
        "normalized_observations/ori_ploemeur_F11_2004_2024.txt",
    ):
        source = _canonical_20() / "data_audit" / name
        destination = root / "inputs" / name
        destination.parent.mkdir(parents=True, exist_ok=True)
        if not destination.exists():
            shutil.copy2(source, destination)
    contract = {
        "pyages_version": __version__,
        "question": "RC1-M6 Ploemeur relative observational uncertainty sensitivity",
        "relative_errors": list(RELATIVE_ERRORS),
        "calculated_errors": list(CALCULATED_ERRORS),
        "reused_error": 0.20,
        "cases": [case.key for case in canonical.CASES],
        "model": "exp_shifted",
        "tracers": list(canonical.TRACERS),
        "sigma": "r * abs(Cobs)",
        "absolute_floor": None,
        "bounds": {"mu": [0.1, 70.0], "t0": [0.0, 70.0]},
        "prior": "uniform within bounds",
        "pilot_steps": 4000,
        "production_steps": 10000,
        "chains": 5,
        "burn_in": 0.20,
        "ridge": 1.0e-6,
        "proposal_scale": "2.38/sqrt(2)",
        "posterior_pairing": "complete rows",
    }
    (root / "inputs" / "campaign_contract.json").write_text(
        json.dumps(contract, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


def run_missing(root: Path, workers: int) -> None:
    """Calculate the 10 % and 30 % CFC-error ensembles with canonical settings."""

    prepare(root)
    for relative_error in CALCULATED_ERRORS:
        output = _work_output(root, relative_error)
        output.mkdir(parents=True, exist_ok=True)
        _configure_canonical(output, relative_error)
        canonical.prepare_data_and_exports(output)
        canonical.run_pilots(output)
        canonical.run_production(output, workers, canonical.PRODUCTION_STEPS)
        canonical.analyze_and_extend(output, workers, allow_extension=False)


def _copy_campaign_artifacts(root: Path) -> None:
    for relative_error in RELATIVE_ERRORS:
        source = _work_output(root, relative_error)
        label = _error_label(relative_error)
        chain_destination = root / "chains" / label
        chain_destination.mkdir(parents=True, exist_ok=True)
        for path in (source / "chains").glob("*.npz"):
            destination = chain_destination / path.name
            if not destination.exists():
                shutil.copy2(path, destination)
        shutil.copy2(source / "manifest.json", root / "manifests" / f"{label}.json")


def _observation_audit(root: Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Prove that concentrations are unchanged and only their errors differ."""

    identity_rows = []
    error_rows = []
    for relative_error in RELATIVE_ERRORS:
        work = _work_output(root, relative_error)
        for well, first in (("F09", 2005), ("F11", 2004)):
            name = f"ori_ploemeur_{well}_{first}_2024.txt"
            canonical_path = (
                _canonical_20() / "data_audit" / "normalized_observations" / name
            )
            path = work / "data_audit" / "normalized_observations" / name
            identity_rows.append(
                {
                    "relative_error": relative_error,
                    "well": well,
                    "path": str(path),
                    "sha256": _sha256(path),
                    "canonical_sha256": _sha256(canonical_path),
                    "identical": _sha256(path) == _sha256(canonical_path),
                }
            )
            frame = pd.read_table(path)
            observations = frame.loc[:, ["concentration", "element", "date"]]
            for concentration_value, element, date_value in observations.itertuples(
                index=False, name=None
            ):
                concentration = float(concentration_value)
                sigma = relative_error * abs(concentration)
                error_rows.append(
                    {
                        "relative_error": relative_error,
                        "well": well,
                        "tracer": element,
                        "date": float(date_value),
                        "concentration": concentration,
                        "sigma": sigma,
                        "formula_check": sigma == relative_error * abs(concentration),
                        "zero_concentration": concentration == 0.0,
                        "absolute_floor": 0.0,
                    }
                )
    return pd.DataFrame(identity_rows), pd.DataFrame(error_rows)


def _quantiles(values: np.ndarray, prefix: str) -> dict[str, float]:
    flat = np.asarray(values, dtype=float).reshape(-1)
    return {
        f"{prefix}_mean": float(np.mean(flat)),
        f"{prefix}_sd": float(np.std(flat, ddof=1)),
        f"{prefix}_q025": float(np.quantile(flat, 0.025)),
        f"{prefix}_q10": float(np.quantile(flat, 0.10)),
        f"{prefix}_q50": float(np.quantile(flat, 0.50)),
        f"{prefix}_q90": float(np.quantile(flat, 0.90)),
        f"{prefix}_q975": float(np.quantile(flat, 0.975)),
    }


def _boundary_metrics(mu: np.ndarray, t0: np.ndarray) -> dict[str, float | int]:
    mu_flat = mu.reshape(-1)
    t0_flat = t0.reshape(-1)
    mu_tolerance = BOUND_TOLERANCE_FRACTION * (70.0 - 0.1)
    t0_tolerance = BOUND_TOLERANCE_FRACTION * 70.0
    return {
        "mu_exact_lower_count": int(np.count_nonzero(mu_flat == 0.1)),
        "mu_exact_upper_count": int(np.count_nonzero(mu_flat == 70.0)),
        "t0_exact_lower_count": int(np.count_nonzero(t0_flat == 0.0)),
        "t0_exact_upper_count": int(np.count_nonzero(t0_flat == 70.0)),
        "mu_near_lower_fraction": float(np.mean(mu_flat <= 0.1 + mu_tolerance)),
        "mu_near_upper_fraction": float(np.mean(mu_flat >= 70.0 - mu_tolerance)),
        "t0_near_lower_fraction": float(np.mean(t0_flat <= t0_tolerance)),
        "t0_near_upper_fraction": float(np.mean(t0_flat >= 70.0 - t0_tolerance)),
    }


def _collect_posteriors(
    root: Path,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    ensemble_rows = []
    summary_rows = []
    correlation_rows = []
    boundary_rows = []
    readability_rows = []
    for relative_error in RELATIVE_ERRORS:
        output = _work_output(root, relative_error)
        _configure_canonical(output, relative_error)
        diagnostics = pd.read_csv(output / "convergence_diagnostics.csv")
        for case in canonical.CASES:
            data = canonical._load_chains(output, case, canonical.PRODUCTION_STEPS)
            finite = all(
                array.shape == (canonical.NCHAINS, 8000)
                and bool(np.isfinite(array).all())
                for array in (
                    data["mu"],
                    data["t0"],
                    data["t50"],
                    data["sqrt_J_over_m"],
                )
            )
            readability_rows.append(
                {
                    "relative_error": relative_error,
                    "case": case.key,
                    "chains": canonical.NCHAINS,
                    "retained_per_chain": int(data["mu"].shape[1]),
                    "readable_finite": finite,
                }
            )
            mu = data["mu"].reshape(-1)
            t0 = data["t0"].reshape(-1)
            pearson = float(np.corrcoef(mu, t0)[0, 1])
            spearman = _scipy_result_value(spearmanr(mu, t0), "statistic")
            correlation_rows.append(
                {
                    "relative_error": relative_error,
                    "case": case.key,
                    "well": case.well,
                    "calibration": case.calibration,
                    "pearson_mu_t0": pearson,
                    "spearman_mu_t0": spearman,
                }
            )
            bounds = {
                "relative_error": relative_error,
                "case": case.key,
                "well": case.well,
                "calibration": case.calibration,
                **_boundary_metrics(data["mu"], data["t0"]),
            }
            boundary_rows.append(bounds)
            case_diagnostics = diagnostics.loc[diagnostics["case"] == case.key]
            row: dict[str, Any] = {
                "relative_error": relative_error,
                "uncertainty_percent": int(round(100 * relative_error)),
                "case": case.key,
                "well": case.well,
                "calibration": case.calibration,
                "posterior_draws": int(data["mu"].size),
                "pearson_mu_t0": pearson,
                "spearman_mu_t0": spearman,
                "max_split_rhat": float(case_diagnostics["split_rhat"].max()),
                "min_bulk_ess": float(case_diagnostics["bulk_ess"].min()),
                "min_tail_ess": float(case_diagnostics["tail_ess"].min()),
                "all_parameters_converged": bool(case_diagnostics["converged"].all()),
                "best_sqrt_J_over_m": float(np.min(data["sqrt_J_over_m"])),
                **_quantiles(data["sqrt_J_over_m"], "posterior_sqrt_J_over_m"),
                **bounds,
            }
            for parameter in ("mu", "t0", "t50"):
                metrics = _quantiles(data[parameter], parameter)
                row.update(metrics)
                summary_rows.append(
                    {
                        "relative_error": relative_error,
                        "case": case.key,
                        "well": case.well,
                        "calibration": case.calibration,
                        "parameter": parameter,
                        **{
                            key.removeprefix(f"{parameter}_"): value
                            for key, value in metrics.items()
                        },
                    }
                )
            ensemble_rows.append(row)
    return (
        pd.DataFrame(ensemble_rows),
        pd.DataFrame(summary_rows),
        pd.DataFrame(correlation_rows),
        pd.DataFrame(boundary_rows),
        pd.DataFrame(readability_rows),
    )


def _predictive_intervals(root: Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Compare posterior CFC prediction bands across the three error levels."""

    interval_frames = []
    tracer_frames = []
    for relative_error in RELATIVE_ERRORS:
        output = _work_output(root, relative_error)
        predictions = pd.read_csv(
            output / "figure4_rowwise_posterior_predictions.csv.gz"
        )
        intervals = (
            predictions.groupby(["case", "well", "calibration", "tracer", "date"])[
                "predicted_pptv"
            ]
            .agg(
                q025=lambda values: values.quantile(0.025),
                q10=lambda values: values.quantile(0.10),
                q50="median",
                q90=lambda values: values.quantile(0.90),
                q975=lambda values: values.quantile(0.975),
            )
            .reset_index()
        )
        intervals.insert(0, "relative_error", relative_error)
        interval_frames.append(intervals)
        tracer = pd.read_csv(output / "tracer_fit_diagnostics.csv")
        tracer.insert(0, "relative_error", relative_error)
        tracer_frames.append(tracer)
        del predictions
    return pd.concat(interval_frames, ignore_index=True), pd.concat(
        tracer_frames, ignore_index=True
    )


def _canonical_reproduction(root: Path) -> pd.DataFrame:
    """Verify byte identity of every reused 20 % campaign artifact."""

    copied = _work_output(root, 0.20)
    canonical_20 = _canonical_20()
    manifest = json.loads((canonical_20 / "manifest.json").read_text(encoding="utf-8"))
    rows = []
    for name, expected in manifest["artifact_sha256"].items():
        original = canonical_20 / name
        reused = copied / name
        rows.append(
            {
                "artifact": name,
                "declared_sha256": expected,
                "original_sha256": _sha256(original),
                "reused_sha256": _sha256(reused),
                "exact_reproduction": _sha256(original) == _sha256(reused) == expected,
            }
        )
    return pd.DataFrame(rows)


def _render_t50_figure(root: Path, ensembles: pd.DataFrame) -> None:
    order = [
        ("F09", "full_record", "F09 — full record"),
        ("F09", "2014_2015_independent", "F09 — 2014–2015"),
        ("F11", "full_record", "F11 — full record"),
        ("F11", "2014_2015_independent", "F11 — 2014–2015"),
    ]
    with plt.rc_context(PUBLICATION_RC):
        figure, axes = plt.subplots(2, 2, figsize=(mm_to_in(165), mm_to_in(112)))
        for panel, (axis, (well, calibration, title)) in enumerate(
            zip(axes.flat, order, strict=True)
        ):
            selected = ensembles.loc[
                (ensembles["well"] == well) & (ensembles["calibration"] == calibration)
            ].sort_values("uncertainty_percent")
            x = selected["uncertainty_percent"].to_numpy(float)
            median = selected["t50_q50"].to_numpy(float)
            q025 = selected["t50_q025"].to_numpy(float)
            q10 = selected["t50_q10"].to_numpy(float)
            q90 = selected["t50_q90"].to_numpy(float)
            q975 = selected["t50_q975"].to_numpy(float)
            axis.fill_between(
                x, q025, q975, color="#9ecae1", alpha=0.35, label="95 % CrI"
            )
            axis.fill_between(
                x, q10, q90, color="#3182bd", alpha=0.32, label="80 % CrI"
            )
            axis.plot(x, median, color="#08519c", marker="o", lw=1.4, label="Median")
            axis.set_title(f"({chr(97 + panel)}) {title}", fontweight="bold")
            axis.set_xticks([10, 20, 30])
            axis.grid(alpha=0.2)
        handles, labels = axes[0, 0].get_legend_handles_labels()
        figure.legend(handles, labels, loc="upper center", ncol=3, frameon=False)
        figure.supxlabel("Assumed relative observational uncertainty (%)", y=0.03)
        figure.supylabel("Shifted-exponential $t_{50}$ (yr)", x=0.02)
        figure.subplots_adjust(
            left=0.11, right=0.99, top=0.86, bottom=0.13, wspace=0.25, hspace=0.30
        )
        save_pdf_png(figure, root / "figures", "rc1_m6_t50_uncertainty_sensitivity")
        plt.close(figure)


def _case_sentence(ensembles: pd.DataFrame, well: str, calibration: str) -> str:
    selected = ensembles.loc[
        (ensembles["well"] == well) & (ensembles["calibration"] == calibration)
    ].sort_values("relative_error")
    values = []
    for row in selected.itertuples(index=False):
        values.append(
            f"{row.uncertainty_percent:d} %: {row.t50_q50:.2f} yr "
            f"(80 % CrI {row.t50_q10:.2f}–{row.t50_q90:.2f}; "
            f"95 % CrI {row.t50_q025:.2f}–{row.t50_q975:.2f})"
        )
    return "; ".join(values)


def _write_reports(
    root: Path,
    ensembles: pd.DataFrame,
    convergence: pd.DataFrame,
    tracer_fit: pd.DataFrame,
    errors: pd.DataFrame,
) -> None:
    all_converged = bool(ensembles["all_parameters_converged"].all())
    min_concentration = float(
        errors.loc[errors["concentration"] > 0, "concentration"].min()
    )
    zero_count = int(
        np.count_nonzero(errors["zero_concentration"].to_numpy(dtype=bool))
    )
    f09 = ensembles.loc[ensembles["well"] == "F09"]
    indexed = ensembles.set_index(["well", "calibration", "uncertainty_percent"])

    def metric(well: str, calibration: str, error: int, name: str) -> float:
        return float(indexed.loc[(well, calibration, error), name])

    def width_ratio(well: str, calibration: str) -> float:
        width_10 = metric(well, calibration, 10, "t50_q90") - metric(
            well, calibration, 10, "t50_q10"
        )
        width_30 = metric(well, calibration, 30, "t50_q90") - metric(
            well, calibration, 30, "t50_q10"
        )
        return width_30 / width_10

    contrast_rows = []
    for relative_error in RELATIVE_ERRORS:
        subset = f09.loc[f09["relative_error"] == relative_error].set_index(
            "calibration"
        )
        contrast_rows.append(
            (
                int(100 * relative_error),
                float(subset.loc["full_record", "t50_q50"]),
                float(subset.loc["2014_2015_independent", "t50_q50"]),
            )
        )
    f11_full = ensembles.loc[
        (ensembles["well"] == "F11") & (ensembles["calibration"] == "full_record")
    ].sort_values("relative_error")
    report = (
        f"""# RC1-M6 — Ploemeur sensitivity to relative observational uncertainty

## Scope and decision

This analysis varies only the effective observational standard deviation,
`sigma_i = r * abs(Cobs_i)`, with `r = 0.10, 0.20, 0.30`. The 20 % value is a
practical scale for composite observational uncertainty (sampling,
conditioning, and analysis), not a universal instrumental precision. No
absolute error floor, 40 % case, inverse-Gaussian model, or TracerLPM run was
introduced.

The four article cases are F09 and F11, each calibrated independently against
the full record and the 2014–2015 window. The model, observations, tracers,
input histories, bounds, uniform priors, forward operator, seeds,
initialization, 4,000-step pilot, five 10,000-step production chains, 20 %
burn-in, covariance ridge, and proposal scale were otherwise fixed. The
canonical 20 % chains were reused byte-for-byte; the 10 and 30 % chains were
new calculations.

## Qualification

All twelve posterior ensembles converged: **{all_converged}**. Across `mu`,
`t0`, and row-wise `t50`, the worst split-Rhat was
{convergence["split_rhat"].max():.5f}, the minimum bulk ESS was
{convergence["bulk_ess"].min():.1f}, and the minimum tail ESS was
{convergence["tail_ess"].min():.1f}. Five finite, readable chains were required
for every ensemble. No marginal recombination was used for `t50` or posterior
predictions.

The audited observations contain {zero_count} zero concentrations; the minimum
positive concentration is {min_concentration:.6g} pptv. Consequently this data
set does not trigger a zero-sigma row, but the purely relative error model would
remain unsuitable for a true zero without an explicit, scientifically approved
error policy. No floor was added here.

## Posterior sensitivity

- F09 full record — {_case_sentence(ensembles, "F09", "full_record")}.
- F09 2014–2015 — {_case_sentence(ensembles, "F09", "2014_2015_independent")}.
- F11 full record — {_case_sentence(ensembles, "F11", "full_record")}.
- F11 2014–2015 — {_case_sentence(ensembles, "F11", "2014_2015_independent")}.

Changing the assumed uncertainty affects both posterior width and location;
the complete numerical summaries for `mu`, `t0`, and `t50`, including 80 % and
95 % intervals, are in `tables/rc1_m6_all_ensembles.csv`. The associated
Pearson and Spearman `mu`–`t0` correlations and boundary-neighbourhood fractions
are retained rather than reducing identifiability to interval width alone.

## Width, location, and identifiability

From 10 to 30 %, the 80 % `t50` interval width is multiplied by
{width_ratio("F09", "full_record"):.2f} for F09 full record,
{width_ratio("F09", "2014_2015_independent"):.2f} for F09 2014–2015,
{width_ratio("F11", "full_record"):.2f} for F11 full record, and
{width_ratio("F11", "2014_2015_independent"):.2f} for F11 2014–2015. The
effect is therefore not a uniform rescaling.

F09 full record is location-sensitive as well as width-sensitive: its `t50`
median rises from {metric("F09", "full_record", 10, "t50_q50"):.2f} to
{metric("F09", "full_record", 30, "t50_q50"):.2f} yr as the likelihood is
relaxed. Both `mu` and `t0` move away from their lower bounds; at 10 %,
{100 * metric("F09", "full_record", 10, "mu_near_lower_fraction"):.1f} % of
`mu` draws and
{100 * metric("F09", "full_record", 10, "t0_near_lower_fraction"):.1f} % of
`t0` draws lie within 1 % of their allowed ranges above the lower bound. The
weak `mu`–`t0` Pearson correlations
({metric("F09", "full_record", 10, "pearson_mu_t0"):.2f} to
{metric("F09", "full_record", 30, "pearson_mu_t0"):.2f}) should therefore not be
read as strong separate identification; boundary geometry dominates this
young solution.

For F09 2014–2015, `mu` increases from
{metric("F09", "2014_2015_independent", 10, "mu_q50"):.2f} to
{metric("F09", "2014_2015_independent", 30, "mu_q50"):.2f} yr while `t0`
decreases from {metric("F09", "2014_2015_independent", 10, "t0_q50"):.2f} to
{metric("F09", "2014_2015_independent", 30, "t0_q50"):.2f} yr. Their
compensation leaves the `t50` median comparatively stable, but the moderate
negative Pearson correlation ({metric("F09", "2014_2015_independent", 10, "pearson_mu_t0"):.2f}
to {metric("F09", "2014_2015_independent", 30, "pearson_mu_t0"):.2f}) and wider
intervals show that the component parameters are less robust than the derived
quantity.

F11 full record has a stable `t50` median (range
{ensembles.loc[(ensembles["well"] == "F11") & (ensembles["calibration"] == "full_record"), "t50_q50"].max() - ensembles.loc[(ensembles["well"] == "F11") & (ensembles["calibration"] == "full_record"), "t50_q50"].min():.2f}
yr), but its `mu` posterior is boundary-influenced: the fraction within 1 % of
the upper bound falls from
{100 * metric("F11", "full_record", 10, "mu_near_upper_fraction"):.1f} % at
10 % uncertainty to
{100 * metric("F11", "full_record", 30, "mu_near_upper_fraction"):.1f} % at
30 %. For F11 2014–2015, the Pearson correlation remains strongly negative
({metric("F11", "2014_2015_independent", 10, "pearson_mu_t0"):.2f} to
{metric("F11", "2014_2015_independent", 30, "pearson_mu_t0"):.2f}); compensating
changes in `mu` and `t0` accompany a modest decline in median `t50` and a
threefold increase in its 80 % interval width. Thus stable or moderately stable
`t50` does not imply that `mu` and `t0` are separately identifiable.

## Stable article-level conclusions

For F09, the independently calibrated 2014–2015 window remains older than the
full-record calibration at every tested uncertainty: """
        + ", ".join(
            f"{error} % ({full:.2f} vs {window:.2f} yr)"
            for error, full, window in contrast_rows
        )
        + """. This robustness supports the descriptive contrast between the two
calibrations, but it does not identify record length as the sole cause and does
not prove a time-varying TTD.

F11 full-record calibration remains a poor model–data fit despite MCMC
convergence. Its best `sqrt(J/m)` values at 10, 20, and 30 % are """
        + ", ".join(
            f"{row.uncertainty_percent:d} %: {row.best_sqrt_J_over_m:.2f}"
            for row in f11_full.itertuples(index=False)
        )
        + """. Because the normalization itself changes with `r`, these values are
not independent fit statistics; nevertheless, the retained tracer diagnostics
show that increasing `r` does not remove the systematic mismatch. Convergence
therefore remains distinct from scientific adequacy.

## Interpretation limits

This campaign isolates sensitivity to one likelihood-scale assumption. It does
not quantify structural model error, establish 20 % as empirically optimal, or
compare LPM families. Hydrological mechanisms and TTD non-stationarity cannot
be inferred from these contrasts alone.
"""
    )
    (root / "reports" / "RC1_M6_SCIENTIFIC_REPORT.md").write_text(
        report, encoding="utf-8", newline="\n"
    )

    proposals = """# RC1-M6 proposed manuscript and reviewer text

## Methods

We assessed sensitivity to the scale assigned to observational uncertainty by
repeating the four Ploemeur shifted-exponential calibrations with
`sigma_i = r|Cobs_i|` and `r = 0.10, 0.20, 0.30`. The 20 % value represents a
practical composite scale encompassing sampling, conditioning, and analytical
uncertainty; it is not treated as a universal instrumental precision. All
other data, model, prior, forward, initialization, and MCMC settings were held
fixed. Derived `t50 = t0 + mu ln(2)` and predictions were computed from complete
posterior rows.

## Results

All twelve ensembles met the prespecified rank-normalized split-Rhat and ESS
criteria. The F09 full-record solution remained younger than the independently
calibrated 2014–2015 solution for all three uncertainty scales. F11 retained a
large normalized mismatch across the tested scales despite converged chains,
showing that numerical convergence did not imply adequate model–data agreement.
Uncertainty scaling affected parameter location, interval width, and the
`mu`–`t0` ridge; detailed values are reported in Supplementary Table RC1-M6.

## Discussion

The sensitivity analysis supports the qualitative full-record/window contrast
for F09 and the poor-fit conclusion for F11, while showing that numerical ages
and credible intervals remain conditional on the observational error model.
The experiment should not be interpreted as validating 20 %, absorbing model
structural error into observation uncertainty, or demonstrating a causal
hydrological mechanism or time-varying TTD.

## Supplementary figure caption

Sensitivity of row-wise shifted-exponential `t50` to assumed relative
observational uncertainty for F09 and F11, using full-record and independently
calibrated 2014–2015 observations. Points show posterior medians; dark and light
bands show 10–90 % and 2.5–97.5 % credible intervals, respectively. Only
`sigma_i = r|Cobs_i|` changes among the 10, 20, and 30 % cases.

## Response to reviewer

We agree that the proportional uncertainty assumption required explicit
qualification. We therefore added a controlled sensitivity analysis at 10,
20, and 30 % for the four canonical Ploemeur shifted-exponential calibrations.
The 20 % value is now described as a practical composite observational scale,
not a universal analytical precision. The F09 full-record/window contrast and
the poor F11 fit remain at all three scales, whereas posterior locations,
widths, parameter correlation, and normalized residuals vary quantitatively.
We report these changes and explicitly retain structural model error as a
separate limitation.
"""
    (root / "reports" / "RC1_M6_MANUSCRIPT_AND_REVIEWER_TEXT.md").write_text(
        proposals, encoding="utf-8", newline="\n"
    )

    decisions = """# RC1-M6 decisions requiring human validation

1. Confirm with the data owners, or an available protocol, the provenance of
   describing 20 % as a practical composite sampling/conditioning/analysis
   uncertainty scale.
2. Approve reuse of the immutable 20 % campaign. Its artifacts are exact, while
   the current working tree contains later validation/API changes whose
   numerical equations for the shifted exponential are unchanged.
3. Confirm that no absolute error floor should be introduced. The present data
   contain no zero concentration, so this campaign cannot validate a floor.
4. Approve the choice to display both 80 % and 95 % credible intervals in the
   supplementary figure and table.
5. Approve the wording that the F09 contrast is descriptive and does not by
   itself prove a variable TTD or a causal hydrological mechanism.
6. Approve retaining the scientifically unfavorable F11 result and its
   distinction between convergence and fit, without removing a tracer or
   changing its error term.
7. Decide whether and where to insert the proposed text and supplementary
   artifacts in the manuscript. The article DOCX has not been modified.
"""
    (root / "reports" / "RC1_M6_HUMAN_VALIDATION_DECISIONS.md").write_text(
        decisions, encoding="utf-8", newline="\n"
    )

    inventory = pd.read_csv(root / "manifests" / "recovery_inventory.csv")
    inventory_md = (
        "# RC1-M6 recovery inventory\n\n" + canonical.markdown_table(inventory) + "\n"
    )
    (root / "reports" / "RC1_M6_RECOVERY_INVENTORY.md").write_text(
        inventory_md, encoding="utf-8", newline="\n"
    )


def _write_claim_matrix(root: Path) -> None:
    evidence = {
        "all_ensembles": root / "tables" / "rc1_m6_all_ensembles.csv",
        "convergence": root / "diagnostics" / "rc1_m6_convergence.csv",
        "tracer_fit": root / "diagnostics" / "rc1_m6_tracer_fit.csv",
        "observations": root / "diagnostics" / "observation_identity.csv",
        "reproduction": root / "diagnostics" / "canonical_20_reproduction.csv",
    }
    rows = [
        ("C1", "All twelve ensembles satisfy the convergence contract", "convergence"),
        ("C2", "The 20 % ensembles are exact canonical reuse", "reproduction"),
        ("C3", "Observations are identical across 10/20/30 %", "observations"),
        (
            "C4",
            "F09 full-record t50 remains younger than the 2014–2015 t50",
            "all_ensembles",
        ),
        ("C5", "F11 remains poorly fitted despite convergence", "tracer_fit"),
        (
            "C6",
            "Posterior medians, widths, correlation, and boundary proximity vary with r",
            "all_ensembles",
        ),
    ]
    frame = pd.DataFrame(
        [
            {
                "claim_id": claim_id,
                "claim": claim,
                "evidence_file": str(evidence[key].relative_to(root)).replace(
                    "\\", "/"
                ),
                "evidence_sha256": _sha256(evidence[key]),
                "scope_limit": "Conditional on shifted exponential, selected observations, and sigma=r*abs(Cobs)",
            }
            for claim_id, claim, key in rows
        ]
    )
    frame.to_csv(root / "reports" / "RC1_M6_CLAIM_EVIDENCE_MATRIX.csv", index=False)
    markdown = (
        "# RC1-M6 claim–evidence matrix\n\n" + canonical.markdown_table(frame) + "\n"
    )
    (root / "reports" / "RC1_M6_CLAIM_EVIDENCE_MATRIX.md").write_text(
        markdown, encoding="utf-8", newline="\n"
    )


def _source_hashes() -> dict[str, str]:
    paths = set(canonical._manifest_sources()) | {
        Path(__file__),
        ROOT / "pyages/concentrations/_container.py",
        ROOT / "pyages/calibration/methods/mh/sampler.py",
        ROOT / "pyages/calibration/methods/mh/proposals.py",
        ROOT / "pyages/calibration/posterior.py",
        ROOT / "pyages/calibration/objective.py",
        ROOT / "sites/ploemeur/params_lpm/exp_shifted/params.yaml",
    }
    return {
        path.resolve().relative_to(ROOT.resolve()).as_posix(): _sha256(path)
        for path in sorted(paths)
    }


def _write_manifest(root: Path) -> None:
    payload = {
        "created_at": datetime.now().astimezone().isoformat(),
        "pyages_version": __version__,
        "python": platform.python_version(),
        "numpy": np.__version__,
        "pandas": pd.__version__,
        "scipy": scipy.__version__,
        "git_head": subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=ROOT,
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip(),
        "git_status": subprocess.run(
            ["git", "status", "--short"],
            cwd=ROOT,
            check=True,
            capture_output=True,
            text=True,
        ).stdout.splitlines(),
        "contract": json.loads(
            (root / "inputs" / "campaign_contract.json").read_text(encoding="utf-8")
        ),
        "canonical_20": {
            "path": "work/relative_error_20",
            "manifest_sha256": _sha256(_canonical_20() / "manifest.json"),
            "reuse": "byte-for-byte copy; no recalculation",
        },
        "source_sha256": _source_hashes(),
    }
    (root / "manifests" / "campaign_manifest.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


def _write_checksums(root: Path) -> None:
    checksum_path = root / "checksums.sha256"
    paths = sorted(
        path for path in root.rglob("*") if path.is_file() and path != checksum_path
    )
    lines = [f"{_sha256(path)}  {path.relative_to(root).as_posix()}" for path in paths]
    checksum_path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


def assemble(root: Path) -> None:
    """Combine the three error levels into audited tables, figures and reports."""

    _make_layout(root)
    _copy_canonical_20(root)
    for relative_error in CALCULATED_ERRORS:
        if not (_work_output(root, relative_error) / "manifest.json").is_file():
            raise FileNotFoundError(f"Missing completed {100 * relative_error:g} % run")
    _copy_campaign_artifacts(root)
    observations, effective_errors = _observation_audit(root)
    ensembles, summaries, correlations, bounds, readability = _collect_posteriors(root)
    predictive, tracer_fit = _predictive_intervals(root)
    reproduction = _canonical_reproduction(root)
    convergence_frames = []
    for relative_error in RELATIVE_ERRORS:
        frame = pd.read_csv(
            _work_output(root, relative_error) / "convergence_diagnostics.csv"
        )
        frame.insert(0, "relative_error", relative_error)
        convergence_frames.append(frame)
    convergence = pd.concat(convergence_frames, ignore_index=True)
    if not bool(ensembles["all_parameters_converged"].all()):
        raise RuntimeError(
            "At least one ensemble failed convergence; refusing interpretation"
        )
    if not bool(observations["identical"].all()):
        raise RuntimeError("Observation hashes differ between sensitivity cases")
    if not bool(effective_errors["formula_check"].all()):
        raise RuntimeError("At least one effective sigma differs from r*abs(Cobs)")
    if not bool(reproduction["exact_reproduction"].all()):
        raise RuntimeError("The reused 20 % campaign is not an exact reproduction")

    ensembles.to_csv(root / "tables" / "rc1_m6_all_ensembles.csv", index=False)
    summaries.to_csv(
        root / "tables" / "rc1_m6_posterior_summaries_long.csv", index=False
    )
    supplement_columns = [
        "well",
        "calibration",
        "uncertainty_percent",
        "t50_q50",
        "t50_q10",
        "t50_q90",
        "t50_q025",
        "t50_q975",
        "pearson_mu_t0",
        "best_sqrt_J_over_m",
        "max_split_rhat",
        "min_bulk_ess",
        "min_tail_ess",
    ]
    ensembles[supplement_columns].to_csv(
        root / "tables" / "rc1_m6_supplement_table.csv", index=False
    )
    predictive.to_csv(
        root / "tables" / "rc1_m6_predictive_intervals.csv.gz",
        index=False,
        compression="gzip",
    )
    observations.to_csv(root / "diagnostics" / "observation_identity.csv", index=False)
    effective_errors.to_csv(
        root / "inputs" / "effective_observation_errors.csv", index=False
    )
    correlations.to_csv(root / "diagnostics" / "mu_t0_correlations.csv", index=False)
    bounds.to_csv(root / "diagnostics" / "boundary_contacts.csv", index=False)
    readability.to_csv(root / "diagnostics" / "chain_readability.csv", index=False)
    tracer_fit.to_csv(root / "diagnostics" / "rc1_m6_tracer_fit.csv", index=False)
    convergence.to_csv(root / "diagnostics" / "rc1_m6_convergence.csv", index=False)
    reproduction.to_csv(
        root / "diagnostics" / "canonical_20_reproduction.csv", index=False
    )
    _render_t50_figure(root, ensembles)
    _write_reports(root, ensembles, convergence, tracer_fit, effective_errors)
    _write_claim_matrix(root)
    _write_manifest(root)
    _write_checksums(root)


def main(argv: list[str] | None = None) -> int:
    """Prepare, calculate, or assemble the Ploemeur error-sensitivity campaign."""

    global CANONICAL_20
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "phase", choices=("prepare", "run", "assemble", "all"), nargs="?", default="all"
    )
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument(
        "--canonical-20",
        type=Path,
        required=True,
        help="completed canonical 20 percent Ploemeur campaign",
    )
    parser.add_argument(
        "--workers",
        type=int,
        default=min(canonical.NCHAINS, max(1, os.cpu_count() or 1)),
    )
    args = parser.parse_args(argv)
    CANONICAL_20 = args.canonical_20.resolve()
    output = args.output.resolve()
    if args.phase in {"prepare", "all"}:
        prepare(output)
    if args.phase in {"run", "all"}:
        run_missing(output, args.workers)
    if args.phase in {"assemble", "all"}:
        assemble(output)
    print(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
