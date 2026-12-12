# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Recover known shifted-exponential transit-time distributions in 19 cases.

Synthetic CFC and SF6 tracer observations test whether the calibration
recovers both the exponential mean-age scale ``mu`` and the minimum transit
time ``t0``.  The qualified proposal is fixed: a 4,000-step pilot followed by
an empirical covariance and a Gaussian random walk scaled by 2.38/sqrt(2).
Pilot draws are excluded from the posterior.  This driver refuses Ploemeur
paths so synthetic evidence cannot be confused with site results.
"""

# The repository root must be added before importing the local package.
# ruff: noqa: E402

from __future__ import annotations

import argparse
import math
import platform
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import scipy

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from pyages._plotting import white_low_colormap
from pyages.calibration.methods.mh import MetropolisHastings, MHConfig
from pyages.calibration.methods.mh import diagnostics as mcmc_diagnostics
from pyages.calibration.methods.mh.proposals import regularize_empirical_covariance
from pyages.calibration.problem import CalibrationProblem
from pyages.config.runtime import DisplayOptions
from pyages.convolution import ConvolutionTracers
from pyages.lpm import build_lpm
from scripts.common.io import write_json_atomic
from scripts.common.mcmc_descriptive import (
    autocorrelation_and_integrated_time,
    summarize_draws,
)
from scripts.common.provenance import repository_provenance
from scripts.common.provenance import sha256_file as _sha256
from scripts.common.publication_plotting import (
    PUBLICATION_RC,
    mm_to_in,
    save_pdf_png,
)
from scripts.common.reporting import markdown_table

OUTPUT = ROOT / "results" / "final_article_simulations" / "shifted_exponential"
# Scientific design: four atmospheric tracers observed at one synthetic
# sampling date with proportional measurement uncertainty.
TRACERS = ("cfc11", "cfc12", "cfc113", "sf6")
DATE = 2010.0
RELATIVE_ERROR = 0.08

# Sampling protocol retained for the manuscript.
BURN_IN = 0.20
PILOT_STEPS = 4_000
PRODUCTION_STEPS = 10_000
EXTENDED_STEPS = 20_000
RIDGE = 1.0e-6
PROPOSAL_MULTIPLIER = 2.38 / math.sqrt(2.0)
MAX_ACF_LAG = 1_000
NCHAINS = 5

# Posterior summaries are published only after all parameters pass these gates.
MAX_RHAT = 1.01
MIN_BULK_ESS = 300.0
MIN_TAIL_ESS = 300.0
CASES = tuple(
    (index, 1.0 if mu == 0 else float(mu), 1.0 if shift == 0 else float(shift))
    for index, (mu, shift) in enumerate(
        (
            (mu, shift)
            for mu in range(0, 50, 10)
            for shift in range(0, 50, 10)
            if mu + shift <= 50
        ),
        start=1,
    )
)


@dataclass(frozen=True)
class ProductionJob:
    """One deterministic shifted-exponential production chain."""

    output: Path
    case_index: int
    mu: float
    t0: float
    chain: int
    steps: int
    covariance: np.ndarray


def _guard_output(path: Path) -> Path:
    resolved = path.resolve()
    if "ploemeur" in str(resolved).lower():
        raise ValueError("The shifted-exponential campaign refuses Ploemeur paths")
    resolved.mkdir(parents=True, exist_ok=True)
    return resolved


def _path_label(path: Path, base: Path = ROOT) -> str:
    try:
        return path.resolve().relative_to(base.resolve()).as_posix()
    except ValueError:
        return path.resolve().as_posix()


def _seed(case_index: int, chain: int) -> int:
    return 420_000 + 100 * case_index + chain


def _pilot_seed(case_index: int) -> int:
    return 410_000 + case_index


def _display(path: Path) -> DisplayOptions:
    display = DisplayOptions()
    display.text = False
    display.figure = False
    display.figure_save = False
    display.figure_close = True
    display.directory = path
    return display


def _model(mu: float, t0: float):
    model = build_lpm("exp_shifted", directory_lpm=str(ROOT / "data_core" / "data_lpm"))
    model.p.update({"mu": float(mu), "shift": float(t0)})
    return model


def _observations(mu: float, t0: float):
    """Generate synthetic tracer concentrations from one known age distribution."""

    tracers = ConvolutionTracers(names=list(TRACERS), date=DATE)
    observations = tracers.convolve(_model(mu, t0), return_type="concentrations")
    observations.set_relative_errors(RELATIVE_ERROR)
    return observations


def _run_chain(
    mu: float,
    t0: float,
    seed: int,
    steps: int,
    output: Path,
    covariance: np.ndarray | None,
) -> tuple[pd.DataFrame, float, float]:
    observations = _observations(mu, t0)
    problem = CalibrationProblem(
        observations,
        "exp_shifted",
        display_options=_display(output),
        sample_count=10_000,
        explore_objective=False,
        explore_reachable=False,
    ).prepare()
    kwargs: dict[str, Any] = {"componentwise_source": "model"}
    if covariance is not None:
        kwargs = {
            "proposal_kind": "correlated",
            "proposal_multiplier": PROPOSAL_MULTIPLIER,
            "proposal_covariance": tuple(
                tuple(float(v) for v in row) for row in covariance
            ),
        }
    mh = MetropolisHastings(
        config=MHConfig(
            nsteps=steps,
            burn_in=BURN_IN,
            thinning=1,
            prior_option=False,
            likelihood=True,
            record_trajectory=False,
            display_traj=False,
            display_text=False,
            seed=seed,
            initial_params={"mu": 10.0, "shift": 10.0},
            **kwargs,
        )
    )
    started = time.perf_counter()
    posterior = mh.run(problem)
    runtime = time.perf_counter() - started
    frame = posterior.frame.copy()
    frame["t0"] = frame["shift"]
    frame["mtt"] = frame["mu"] + frame["t0"]
    spec = mh.result_metadata()
    return frame, float(spec["acceptance_rate"]), runtime


def _pilot_path(output: Path, case_index: int) -> Path:
    return output / "pilots" / f"case_{case_index:02d}_pilot.npz"


def _covariance_path(output: Path, case_index: int) -> Path:
    return output / "pilots" / f"case_{case_index:02d}_covariance.npy"


def _chain_path(output: Path, case_index: int, chain: int, steps: int) -> Path:
    return output / "chains" / f"case_{case_index:02d}_chain_{chain + 1}_n{steps}.npz"


def run_pilots(output: Path) -> dict[int, np.ndarray]:
    """Estimate one proposal covariance per synthetic case from excluded draws."""

    _guard_output(output / "pilots")
    covariances: dict[int, np.ndarray] = {}
    for case_index, mu, t0 in CASES:
        covariance_path = _covariance_path(output, case_index)
        if covariance_path.exists():
            covariances[case_index] = np.load(covariance_path)
            continue
        frame, acceptance, runtime = _run_chain(
            mu, t0, _pilot_seed(case_index), PILOT_STEPS, output / "pilots", None
        )
        values = frame[["mu", "t0"]].to_numpy(float)
        covariance = regularize_empirical_covariance(values, RIDGE)
        np.save(covariance_path, covariance)
        np.savez_compressed(
            _pilot_path(output, case_index),
            mu=frame["mu"].to_numpy(float),
            t0=frame["t0"].to_numpy(float),
            mtt=frame["mtt"].to_numpy(float),
            objective=frame["obj_function"].to_numpy(float),
            acceptance=acceptance,
            runtime=runtime,
            seed=_pilot_seed(case_index),
        )
        covariances[case_index] = covariance
        print(f"pilot {case_index}/19", flush=True)
    return covariances


def _production_job(job: ProductionJob) -> str:
    path = _chain_path(job.output, job.case_index, job.chain, job.steps)
    if path.exists():
        return str(path)
    frame, acceptance, runtime = _run_chain(
        job.mu,
        job.t0,
        _seed(job.case_index, job.chain),
        job.steps,
        job.output / "chains",
        job.covariance,
    )
    np.savez_compressed(
        path,
        mu=frame["mu"].to_numpy(float),
        t0=frame["t0"].to_numpy(float),
        mtt=frame["mtt"].to_numpy(float),
        objective=frame["obj_function"].to_numpy(float),
        acceptance=acceptance,
        runtime=runtime,
        seed=_seed(job.case_index, job.chain),
        steps=job.steps,
    )
    return str(path)


def _pending_production_jobs(
    output: Path,
    covariances: dict[int, np.ndarray],
    steps: int,
    case_indices: set[int] | None,
) -> list[ProductionJob]:
    jobs: list[ProductionJob] = []
    for case_index, mu, t0 in CASES:
        if case_indices is not None and case_index not in case_indices:
            continue
        for chain in range(NCHAINS):
            if _chain_path(output, case_index, chain, steps).exists():
                continue
            jobs.append(
                ProductionJob(
                    output=output,
                    case_index=case_index,
                    mu=mu,
                    t0=t0,
                    chain=chain,
                    steps=steps,
                    covariance=covariances[case_index],
                )
            )
    return jobs


def run_production(
    output: Path,
    workers: int,
    steps: int,
    case_indices: set[int] | None = None,
) -> None:
    """Run missing, deterministically seeded posterior chains in parallel."""

    _guard_output(output / "chains")
    covariances = run_pilots(output)
    jobs = _pending_production_jobs(output, covariances, steps, case_indices)
    if not jobs:
        return
    with ProcessPoolExecutor(max_workers=max(1, workers)) as executor:
        futures = [executor.submit(_production_job, job) for job in jobs]
        for completed, future in enumerate(as_completed(futures), start=1):
            future.result()
            print(
                f"production {completed}/{len(futures)} (n={steps})",
                flush=True,
            )


def _load(path: Path) -> dict[str, Any]:
    with np.load(path) as data:
        return {key: data[key].copy() for key in data.files}


def collect_diagnostics(
    output: Path, lengths: dict[int, int]
) -> dict[str, pd.DataFrame]:
    """Measure convergence and recovery of ``mu``, ``t0`` and mean transit time."""

    summary_rows: list[dict[str, Any]] = []
    convergence_rows: list[dict[str, Any]] = []
    run_rows: list[dict[str, Any]] = []
    acf_rows: list[dict[str, Any]] = []
    for case_index, target_mu, target_t0 in CASES:
        steps = lengths[case_index]
        loaded = [
            _load(_chain_path(output, case_index, chain, steps))
            for chain in range(NCHAINS)
        ]
        for chain, data in enumerate(loaded):
            run_rows.append(
                {
                    "case": case_index,
                    "target_mu": target_mu,
                    "target_t0": target_t0,
                    "chain": chain + 1,
                    "seed": int(data["seed"]),
                    "steps": steps,
                    "stored_samples": len(data["mu"]),
                    "acceptance_rate": float(data["acceptance"]),
                    "runtime_seconds": float(data["runtime"]),
                    "best_sqrt_J_data_over_m": float(np.min(data["objective"])),
                    "chain_file": _path_label(
                        _chain_path(output, case_index, chain, steps), output
                    ),
                }
            )
        local: list[dict[str, Any]] = []
        for parameter, target in (
            ("mu", target_mu),
            ("t0", target_t0),
            ("mtt", target_mu + target_t0),
        ):
            chains = [np.asarray(data[parameter], dtype=float) for data in loaded]
            chain_matrix = np.asarray(chains, dtype=float)
            rh = mcmc_diagnostics.split_rhat(chain_matrix)
            bulk_ess = mcmc_diagnostics.bulk_ess(chain_matrix)
            tail_ess = mcmc_diagnostics.tail_ess(chain_matrix)
            iact_values = []
            acf1_values = []
            for chain, values in enumerate(chains):
                acf, iact = autocorrelation_and_integrated_time(
                    values, max_lag=MAX_ACF_LAG
                )
                iact_values.append(iact)
                acf1_values.append(float(acf[1]) if len(acf) > 1 else np.nan)
                acf_rows.extend(
                    {
                        "case": case_index,
                        "chain": chain + 1,
                        "parameter": parameter,
                        "lag": lag,
                        "acf": float(value),
                    }
                    for lag, value in enumerate(acf)
                )
            pooled = np.concatenate(chains)
            mean_mcse = mcmc_diagnostics.mcse_mean(chain_matrix)
            converged = bool(
                rh < MAX_RHAT and bulk_ess >= MIN_BULK_ESS and tail_ess >= MIN_TAIL_ESS
            )
            local.append(
                {
                    "parameter": parameter,
                    "target": target,
                    "pooled": pooled,
                    "rhat": rh,
                    "bulk_ess": bulk_ess,
                    "tail_ess": tail_ess,
                    "mcse_mean": mean_mcse,
                    "iact": float(max(iact_values)),
                    "acf1": float(np.nanmedian(acf1_values)),
                    "converged": converged,
                }
            )
            convergence_rows.append(
                {
                    "case": case_index,
                    "parameter": parameter,
                    "steps_per_chain": steps,
                    "split_rhat": rh,
                    "bulk_ess": bulk_ess,
                    "tail_ess": tail_ess,
                    "mcse_mean": mean_mcse,
                    "iact_max_chain": float(max(iact_values)),
                    "converged": converged,
                }
            )
        case_converged = all(item["converged"] for item in local)
        for item in local:
            pooled = item["pooled"]
            pooled_summary = (
                summarize_draws(pooled)
                if case_converged
                else {
                    name: np.nan
                    for name in (
                        "mean",
                        "median",
                        "sd",
                        "q025",
                        "q10",
                        "q25",
                        "q75",
                        "q90",
                        "q975",
                    )
                }
            )
            summary_rows.append(
                {
                    "case": case_index,
                    "target_mu": target_mu,
                    "target_t0": target_t0,
                    "target_mtt": target_mu + target_t0,
                    "parameter": item["parameter"],
                    "target": item["target"],
                    "steps_per_chain": steps,
                    "chains": NCHAINS,
                    "pooled_samples": len(pooled) if case_converged else 0,
                    "case_converged": case_converged,
                    **pooled_summary,
                    "acf1_median_chain": item["acf1"],
                    "iact_max_chain": item["iact"],
                    "bulk_ess": item["bulk_ess"],
                    "tail_ess": item["tail_ess"],
                    "mcse_mean": item["mcse_mean"] if case_converged else np.nan,
                    "split_rhat": item["rhat"],
                }
            )
    return {
        "summaries": pd.DataFrame(summary_rows),
        "convergence": pd.DataFrame(convergence_rows),
        "runs": pd.DataFrame(run_rows),
        "acf": pd.DataFrame(acf_rows),
    }


def _table4(
    output: Path, tables: dict[str, pd.DataFrame], lengths: dict[int, int]
) -> pd.DataFrame:
    summaries = tables["summaries"]
    runs = tables["runs"]
    rows = []
    for case_index, target_mu, target_t0 in CASES:
        observations = _observations(target_mu, target_t0)
        row: dict[str, Any] = {
            "case": case_index,
            "target_mu": target_mu,
            "target_t0": target_t0,
            "target_mtt": target_mu + target_t0,
            "relative_error": RELATIVE_ERROR,
            "steps_per_chain": lengths[case_index],
            "chains": NCHAINS,
        }
        for tracer, concentration in zip(
            TRACERS,
            observations.frame["concentration"].to_numpy(float),
            strict=True,
        ):
            row[f"C_{tracer}"] = concentration
        subset = summaries.loc[summaries["case"] == case_index].set_index("parameter")
        for parameter in ("mu", "t0", "mtt"):
            for statistic in (
                "mean",
                "median",
                "sd",
                "q025",
                "q10",
                "q25",
                "q75",
                "q90",
                "q975",
            ):
                row[f"posterior_{parameter}_{statistic}"] = float(
                    subset.loc[parameter, statistic]
                )
            row[f"{parameter}_bulk_ess"] = float(subset.loc[parameter, "bulk_ess"])
            row[f"{parameter}_tail_ess"] = float(subset.loc[parameter, "tail_ess"])
            row[f"{parameter}_ess"] = min(
                row[f"{parameter}_bulk_ess"], row[f"{parameter}_tail_ess"]
            )
            row[f"{parameter}_split_rhat"] = float(subset.loc[parameter, "split_rhat"])
        row["best_sqrt_J_data_over_m"] = float(
            runs.loc[runs["case"] == case_index, "best_sqrt_J_data_over_m"].min()
        )
        rows.append(row)
    table = pd.DataFrame(rows)
    table.to_csv(output / "table4_final.csv", index=False)
    (output / "table4_final.md").write_text(
        "# Table 4 — shifted exponential\n\n"
        "Production corrélée finale; `MTT = mu + t0`.\n\n"
        + markdown_table(table, numeric_round=5),
        encoding="utf-8",
        newline="\n",
    )
    return table


def _render_figure2(
    surface: pd.DataFrame,
    posterior: pd.DataFrame,
    output: Path,
) -> None:
    """Render all requested physical-width variants from canonical data."""

    for width_mm in (120, 110, 100):
        with plt.rc_context(PUBLICATION_RC):
            fig, axis = plt.subplots(
                figsize=(mm_to_in(width_mm), mm_to_in(width_mm * 0.76)),
                layout="constrained",
            )
            colour = axis.pcolormesh(
                surface.columns.to_numpy(float),
                surface.index.to_numpy(float),
                surface.to_numpy(float),
                shading="auto",
                cmap=white_low_colormap(base="jet"),
                rasterized=True,
            )
            bar = fig.colorbar(colour, ax=axis, pad=0.025)
            bar.set_label(r"Normalized RMS data misfit, $\sqrt{J/4}$")
            axis.scatter(
                posterior["mu"],
                posterior["t0"],
                s=7,
                facecolors="white",
                edgecolors="black",
                linewidths=0.25,
                alpha=0.52,
                label="Posterior samples",
            )
            axis.scatter(
                [10.0],
                [30.0],
                marker="*",
                s=105,
                facecolors="white",
                edgecolors="black",
                linewidths=1.1,
                label="Generating target",
            )
            axis.set(
                xlabel=r"Exponential timescale, $\mu$ (yr)",
                ylabel=r"Shift, $t_0$ (yr)",
                xlim=(0, 50),
                ylim=(0, 50),
            )
            axis.legend(loc="upper right", framealpha=0.92)
            if width_mm == 110:
                save_pdf_png(fig, output, "figure2_shifted_exponential_final")
                fig.savefig(
                    output / "figure2_shifted_exponential_final.tiff",
                    dpi=600,
                    facecolor="white",
                    bbox_inches=None,
                    pil_kwargs={"compression": "tiff_lzw"},
                )
            else:
                save_pdf_png(
                    fig,
                    output,
                    f"figure2_shifted_exponential_{width_mm}mm",
                )
            plt.close(fig)


def _figure2(output: Path, lengths: dict[int, int]) -> None:
    case_index = next(index for index, mu, t0 in CASES if mu == 10.0 and t0 == 30.0)
    steps = lengths[case_index]
    samples = []
    for chain in range(NCHAINS):
        data = _load(_chain_path(output, case_index, chain, steps))
        stride = max(1, len(data["mu"]) // 500)
        samples.append(
            pd.DataFrame({"mu": data["mu"][::stride], "t0": data["t0"][::stride]})
        )
    posterior = pd.concat(samples, ignore_index=True)
    observations = _observations(10.0, 30.0)
    problem = CalibrationProblem(
        observations,
        "exp_shifted",
        display_options=_display(output),
        sample_count=10_000,
        explore_objective=True,
        explore_reachable=False,
    ).prepare()
    sampling = problem.sampling
    sampling.compute_concentrations()
    sampling.objective_function_build()
    grid = sampling.objective_function_frame().rename(
        columns={"half_log_chi_square": "half_log_J"}
    )
    grid["sqrt_J_data_over_4"] = np.sqrt(
        np.exp(2.0 * grid["half_log_J"].to_numpy(float)) / 4.0
    )
    figure_grid = grid[["mu", "shift", "sqrt_J_data_over_4"]].copy()
    figure_grid.to_csv(
        output / "figure2_objective_grid_sqrt_J_data_over_4.csv", index=False
    )
    surface = (
        figure_grid.pivot(index="shift", columns="mu", values="sqrt_J_data_over_4")
        .sort_index()
        .sort_index(axis=1)
    )
    _render_figure2(surface, posterior, output)
    posterior.to_csv(output / "figure2_final_chain_samples.csv", index=False)


def _manifest_sources() -> tuple[Path, ...]:
    """Return every versioned source hashed by a new campaign manifest."""

    return (
        Path(__file__).resolve(),
        ROOT / "scripts" / "common" / "io.py",
        ROOT / "scripts" / "common" / "mcmc_descriptive.py",
        ROOT / "scripts" / "common" / "provenance.py",
        ROOT / "scripts" / "common" / "publication_plotting.py",
        ROOT / "scripts" / "common" / "reporting.py",
        ROOT / "pyages" / "calibration" / "methods" / "mh" / "diagnostics.py",
        ROOT / "pyages" / "calibration" / "methods" / "mh" / "proposals.py",
        ROOT / "pyages" / "calibration" / "methods" / "mh" / "sampler.py",
        ROOT / "pyages" / "convolution" / "convolution.py",
        ROOT / "pyages" / "lpm" / "models" / "exponential_shifted.py",
        ROOT / "data_core" / "data_lpm" / "exp_shifted" / "params.yaml",
    )


def _manifest(output: Path, lengths: dict[int, int]) -> None:
    sources = _manifest_sources()
    artifacts = [
        path
        for path in output.rglob("*")
        if path.is_file() and path.name != "manifest.json"
    ]
    payload = {
        "repository": repository_provenance(ROOT),
        "evidence_layer": "new_campaign_current_code",
        "created_at": pd.Timestamp.now(tz="Europe/Paris").isoformat(),
        "git_head": subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip(),
        "git_status_porcelain_v2": subprocess.run(
            ["git", "status", "--porcelain=v2"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=True,
        ).stdout.splitlines(),
        "versions": {
            "python": platform.python_version(),
            "numpy": np.__version__,
            "scipy": scipy.__version__,
            "pandas": pd.__version__,
        },
        "protocol": {
            "cases": CASES,
            "tracers": TRACERS,
            "date": DATE,
            "relative_error": RELATIVE_ERROR,
            "synthetic_noise_added": False,
            "bounds": {"mu": [0.1, 70.0], "t0": [0.0, 70.0]},
            "pilot_steps": PILOT_STEPS,
            "burn_in": BURN_IN,
            "ridge": RIDGE,
            "proposal_scale": "2.38/sqrt(2)",
            "chains": NCHAINS,
            "seed_rule": (
                "pilot=410000+case; production=420000+100*case+zero_based_chain"
            ),
            "final_steps_by_case": lengths,
            "thinning_for_diagnostics": 1,
            "diagnostics": (
                "central rank-normalized folded split-R-hat with bulk/tail ESS "
                "from pyages.calibration.methods.mh.diagnostics"
            ),
            "convergence_thresholds": {
                "split_rhat": {"operator": "<", "value": MAX_RHAT},
                "bulk_ess": {"operator": ">=", "value": MIN_BULK_ESS},
                "tail_ess": {"operator": ">=", "value": MIN_TAIL_ESS},
            },
        },
        "source_sha256": {_path_label(path): _sha256(path) for path in sources},
        "artifact_sha256": {
            _path_label(path, output): _sha256(path) for path in artifacts
        },
    }
    write_json_atomic(output / "manifest.json", payload)


def analyze_and_extend(output: Path, workers: int) -> dict[str, pd.DataFrame]:
    """Extend only failing cases, then write tables, Figure 2 and provenance."""

    lengths = {case_index: PRODUCTION_STEPS for case_index, _, _ in CASES}
    initial = collect_diagnostics(output, lengths)
    failing = set(
        initial["convergence"]
        .loc[
            (initial["convergence"]["bulk_ess"] < MIN_BULK_ESS)
            | (initial["convergence"]["tail_ess"] < MIN_TAIL_ESS)
            | (initial["convergence"]["split_rhat"] >= MAX_RHAT),
            "case",
        ]
        .astype(int)
    )
    if failing:
        print(f"targeted extension cases: {sorted(failing)}", flush=True)
        run_production(output, workers, EXTENDED_STEPS, failing)
        lengths.update({case_index: EXTENDED_STEPS for case_index in failing})
    tables = collect_diagnostics(output, lengths)
    tables["summaries"].to_csv(output / "posterior_summaries.csv", index=False)
    tables["convergence"].to_csv(output / "convergence_diagnostics.csv", index=False)
    tables["runs"].to_csv(output / "chain_diagnostics.csv", index=False)
    tables["acf"].to_csv(
        output / "autocorrelation_functions.csv.gz", index=False, compression="gzip"
    )
    _table4(output, tables, lengths)
    if bool(tables["convergence"]["converged"].all()):
        _figure2(output, lengths)
    else:
        print(
            "Figure 2 withheld: at least one final chain group did not converge",
            flush=True,
        )
    report_table = (
        tables["convergence"]
        .assign(minimum_ess=tables["convergence"][["bulk_ess", "tail_ess"]].min(axis=1))
        .groupby("case", as_index=False)
        .agg(
            max_split_rhat=("split_rhat", "max"),
            min_ess=("minimum_ess", "min"),
            steps_per_chain=("steps_per_chain", "max"),
            converged=("converged", "all"),
        )
    )
    if not isinstance(report_table, pd.DataFrame):
        raise TypeError("Convergence aggregation must produce a DataFrame")
    (output / "shifted_exponential_final.md").write_text(
        "# Production finale shifted-exponential\n\n"
        + markdown_table(report_table, numeric_round=5)
        + f"\n\nLes chaînes ne sont poolées dans Table 4 que si tous les diagnostics finaux du cas satisfont split-Rhat < {MAX_RHAT} et ESS bulk/tail ≥ {MIN_BULK_ESS:.0f}.\n",
        encoding="utf-8",
        newline="\n",
    )
    _manifest(output, lengths)
    return tables


def main(argv: list[str] | None = None) -> int:
    """Run selected synthetic cases through one phase or the complete workflow."""

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "phase",
        choices=("pilot", "production", "analyze", "all"),
        default="all",
        nargs="?",
        help="pilot proposal, posterior production, analysis, or all phases",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=OUTPUT,
        help="campaign directory; existing validated chain files are reused",
    )
    parser.add_argument("--workers", type=int, default=1, help="parallel chain workers")
    parser.add_argument("--case-min", type=int, default=1, help="first case index")
    parser.add_argument(
        "--case-max", type=int, default=len(CASES), help="last case index"
    )
    args = parser.parse_args(argv)
    if not (1 <= args.case_min <= args.case_max <= len(CASES)):
        parser.error(f"case range must satisfy 1 <= min <= max <= {len(CASES)}")
    selected_cases = set(range(args.case_min, args.case_max + 1))
    output = _guard_output(args.output)
    if args.phase in {"pilot", "all"}:
        run_pilots(output)
    if args.phase in {"production", "all"}:
        run_production(output, args.workers, PRODUCTION_STEPS, selected_cases)
    if args.phase in {"analyze", "all"}:
        analyze_and_extend(output, args.workers)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
