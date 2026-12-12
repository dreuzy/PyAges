# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Audit and post-process the canonical shifted-exponential MCMC campaign.

This module is deliberately read-only with respect to the canonical campaign.  It
selects the five final chains declared by the campaign manifest, verifies every
declared SHA-256 digest, and writes geometry and exploratory modality products to
a new output directory.  It never imports or invokes a sampler.
"""

# The repository root is inserted before importing shared article helpers.
# ruff: noqa: E402

from __future__ import annotations

import argparse
import hashlib
import json
import logging
import math
import os
import platform
import subprocess
import sys
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Iterable, Sequence, cast
from zoneinfo import ZoneInfo

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import scipy
from matplotlib.axes import Axes
from scipy.ndimage import gaussian_filter, gaussian_filter1d, label
from scipy.signal import find_peaks
from scipy.stats import pearsonr, spearmanr

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.common.mcmc_descriptive import summarize_draws
from scripts.common.publication_plotting import PUBLICATION_RC, mm_to_in
from scripts.common.reporting import markdown_table

RUNS_ROOT = Path(os.environ.get("PYAGES_RUNS_DIR", Path.home() / "pyages-runs"))
CANONICAL_DEFAULT = RUNS_ROOT / "article-1.0.2" / "shifted_exponential"
OUTPUT_PREFIX = "reviewer-rc1-m4-postprocessing-1.0.2"
EXPECTED_CASES = tuple(
    (index, float(mu), float(t0))
    for index, (mu, t0) in enumerate(
        (
            (1, 1),
            (1, 10),
            (1, 20),
            (1, 30),
            (1, 40),
            (10, 1),
            (10, 10),
            (10, 20),
            (10, 30),
            (10, 40),
            (20, 1),
            (20, 10),
            (20, 20),
            (20, 30),
            (30, 1),
            (30, 10),
            (30, 20),
            (40, 1),
            (40, 10),
        ),
        start=1,
    )
)
PARAMETERS = ("mu", "t0", "mtt")
REASONABLE_BANDWIDTHS = (0.75, 1.0, 1.5)
BANDWIDTH_MULTIPLIERS = (0.5, *REASONABLE_BANDWIDTHS, 2.0)
KDE_GRID_SIZE = 2048
PEAK_PROMINENCE_FRACTION = 0.05
PEAK_MINIMUM_HEIGHT_FRACTION = 0.05
PEAK_MINIMUM_SEPARATION_BANDWIDTHS = 0.75
ROBUST_VALLEY_RATIO = 0.80
JOINT_SMOOTHING_SIGMAS = (1.0, 1.5, 2.0)


def _scipy_result_value(result: object, attribute: str) -> float:
    """Read one scalar from a SciPy result across supported SciPy stubs."""
    return float(getattr(result, attribute))


def _column(frame: pd.DataFrame, name: str) -> pd.Series:
    """Return one named column and reject ambiguous duplicate columns."""
    column = frame.loc[:, name]
    if isinstance(column, pd.DataFrame):
        raise CampaignAuditError(f"Duplicate column: {name}")
    return pd.Series(column, copy=False)


class CampaignAuditError(RuntimeError):
    """Raised when the canonical campaign does not satisfy the frozen contract."""


@dataclass(frozen=True)
class FinalChain:
    """One manifest-selected final chain."""

    case: int
    chain: int
    steps: int
    path: Path
    sha256: str
    retained_samples: int


@dataclass(frozen=True)
class CampaignAudit:
    """Validated canonical campaign inputs used by the post-processing."""

    root: Path
    manifest_path: Path
    manifest_sha256: str
    manifest: dict[str, Any]
    final_chains: tuple[FinalChain, ...]
    artifact_hashes: dict[str, str]
    source_hashes: dict[str, str]
    superseded_chains: tuple[str, ...]


@dataclass(frozen=True)
class CaseSamples:
    """Five final retained chains for one target configuration."""

    case: int
    target_mu: float
    target_t0: float
    steps: int
    mu_by_chain: tuple[np.ndarray, ...]
    t0_by_chain: tuple[np.ndarray, ...]

    @property
    def mu(self) -> np.ndarray:
        """Return all retained mean-age draws across selected chains."""
        return np.concatenate(self.mu_by_chain)

    @property
    def t0(self) -> np.ndarray:
        """Return all retained shift draws across selected chains."""
        return np.concatenate(self.t0_by_chain)

    @property
    def mtt(self) -> np.ndarray:
        """Return paired draw-wise mean transit times across selected chains."""
        return self.mu + self.t0


def sha256_file(path: Path) -> str:
    """Return a lowercase SHA-256 digest without modifying ``path``."""
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _json_dump(path: Path, payload: Any) -> None:
    path.write_text(
        json.dumps(payload, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
        newline="\n",
    )


def _manifest_cases(manifest: dict[str, Any]) -> tuple[tuple[int, float, float], ...]:
    try:
        return tuple(
            (int(case), float(mu), float(t0))
            for case, mu, t0 in manifest["protocol"]["cases"]
        )
    except (KeyError, TypeError, ValueError) as exc:
        raise CampaignAuditError("Malformed protocol.cases in manifest") from exc


def _expected_retained(steps: int, burn_in: float, thinning: int) -> int:
    return sum(
        index > burn_in * steps and index % thinning == 0 for index in range(steps)
    )


def _verify_declared_hashes(
    base: Path, declared: dict[str, str], *, label_text: str
) -> dict[str, str]:
    actual: dict[str, str] = {}
    for relative, expected in sorted(declared.items()):
        path = (base / relative).resolve()
        if not path.is_file():
            raise CampaignAuditError(f"Missing declared {label_text}: {path}")
        digest = sha256_file(path)
        if digest != expected:
            raise CampaignAuditError(
                f"SHA-256 mismatch for {label_text} {relative}: "
                f"expected {expected}, found {digest}"
            )
        actual[relative.replace("\\", "/")] = digest
    return actual


def _verify_source_hashes_at_commit(
    revision: str, declared: dict[str, str]
) -> dict[str, str]:
    """Verify campaign sources from the recorded Git object, not the live checkout."""
    actual: dict[str, str] = {}
    for relative, expected in sorted(declared.items()):
        completed = subprocess.run(
            ["git", "show", f"{revision}:{relative}"],
            cwd=ROOT,
            capture_output=True,
            check=False,
        )
        if completed.returncode != 0:
            raise CampaignAuditError(
                f"Cannot read campaign source {relative} at revision {revision}"
            )
        digest = hashlib.sha256(completed.stdout).hexdigest()
        if digest != expected:
            raise CampaignAuditError(
                f"SHA-256 mismatch for campaign source {relative} at {revision}: "
                f"expected {expected}, found {digest}"
            )
        actual[relative.replace("\\", "/")] = digest
    return actual


def audit_campaign(canonical: Path) -> CampaignAudit:  # noqa: C901
    """Perform the mandatory read-only provenance and final-chain audit."""
    canonical = canonical.resolve()
    manifest_path = canonical / "manifest.json"
    if not manifest_path.is_file():
        raise CampaignAuditError(f"Canonical manifest is missing: {manifest_path}")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest.get("evidence_layer") != "new_campaign_current_code":
        raise CampaignAuditError("Unexpected campaign evidence_layer")
    if bool(manifest.get("repository", {}).get("dirty", True)):
        raise CampaignAuditError("Canonical campaign was created from a dirty worktree")
    if _manifest_cases(manifest) != EXPECTED_CASES:
        raise CampaignAuditError(
            "The 19 manifest configurations differ from the contract"
        )

    protocol = manifest.get("protocol", {})
    if int(protocol.get("chains", 0)) != 5:
        raise CampaignAuditError("The canonical protocol does not declare five chains")
    burn_in = float(protocol.get("burn_in", math.nan))
    thinning = int(protocol.get("thinning_for_diagnostics", 0))
    if not math.isclose(burn_in, 0.20) or thinning != 1:
        raise CampaignAuditError(
            f"Unexpected retention convention: burn_in={burn_in}, thinning={thinning}"
        )

    artifact_hashes = _verify_declared_hashes(
        canonical,
        dict(manifest.get("artifact_sha256", {})),
        label_text="canonical artifact",
    )
    source_hashes = _verify_source_hashes_at_commit(
        str(manifest.get("git_head", "")),
        dict(manifest.get("source_sha256", {})),
    )

    lengths = {
        int(key): int(value)
        for key, value in protocol.get("final_steps_by_case", {}).items()
    }
    expected_lengths = {case: 10_000 for case, _, _ in EXPECTED_CASES}
    expected_lengths[10] = 20_000
    if lengths != expected_lengths:
        raise CampaignAuditError(
            f"Unexpected final chain lengths: expected {expected_lengths}, found {lengths}"
        )

    final_chains: list[FinalChain] = []
    superseded: list[str] = []
    chains_dir = canonical / "chains"
    for case, _, _ in EXPECTED_CASES:
        steps = lengths[case]
        retained = _expected_retained(steps, burn_in, thinning)
        expected_count = 15_999 if case == 10 else 7_999
        if retained != expected_count:
            raise CampaignAuditError(
                f"Retention formula gives {retained} samples for case {case}"
            )
        for chain in range(1, 6):
            relative = f"chains/case_{case:02d}_chain_{chain}_n{steps}.npz"
            path = canonical / relative
            expected_hash = artifact_hashes.get(relative)
            if expected_hash is None:
                raise CampaignAuditError(f"Final chain is not declared: {relative}")
            with np.load(path, allow_pickle=False) as archive:
                required = {"mu", "t0", "mtt", "objective", "seed", "steps"}
                if not required.issubset(archive.files):
                    raise CampaignAuditError(f"Missing arrays in {relative}")
                arrays = {
                    name: np.asarray(archive[name], dtype=float)
                    for name in ("mu", "t0", "mtt", "objective")
                }
                if any(values.shape != (retained,) for values in arrays.values()):
                    shapes = {name: values.shape for name, values in arrays.items()}
                    raise CampaignAuditError(
                        f"Unexpected retained arrays in {relative}: {shapes}"
                    )
                if not all(np.isfinite(values).all() for values in arrays.values()):
                    raise CampaignAuditError(f"Non-finite values in {relative}")
                if not np.array_equal(arrays["mtt"], arrays["mu"] + arrays["t0"]):
                    raise CampaignAuditError(
                        f"Stored MTT is not exactly mu+t0 in {relative}"
                    )
                if int(archive["steps"]) != steps:
                    raise CampaignAuditError(
                        f"Stored step count mismatch in {relative}"
                    )
                expected_seed = 420_000 + 100 * case + (chain - 1)
                if int(archive["seed"]) != expected_seed:
                    raise CampaignAuditError(f"Stored seed mismatch in {relative}")
            final_chains.append(
                FinalChain(case, chain, steps, path, expected_hash, retained)
            )

            old = chains_dir / f"case_{case:02d}_chain_{chain}_n10000.npz"
            if steps != 10_000 and old.is_file():
                superseded.append(old.relative_to(canonical).as_posix())

    if len(final_chains) != 95:
        raise CampaignAuditError(
            f"Expected 95 selected chains, found {len(final_chains)}"
        )
    if len(superseded) != 5:
        raise CampaignAuditError(
            f"Expected five superseded case-10 chains, found {len(superseded)}"
        )

    diagnostics = pd.read_csv(canonical / "convergence_diagnostics.csv")
    summaries = pd.read_csv(canonical / "posterior_summaries.csv")
    if len(diagnostics) != 57 or len(summaries) != 57:
        raise CampaignAuditError("Canonical diagnostics must contain 19 x 3 rows")
    for case, _, _ in EXPECTED_CASES:
        expected_pooled = 79_995 if case == 10 else 39_995
        subset = summaries.loc[summaries["case"] == case]
        if set(subset["parameter"]) != set(PARAMETERS):
            raise CampaignAuditError(f"Incomplete summary parameters for case {case}")
        if set(subset["pooled_samples"].astype(int)) != {expected_pooled}:
            raise CampaignAuditError(f"Unexpected pooled count for case {case}")

    return CampaignAudit(
        root=canonical,
        manifest_path=manifest_path,
        manifest_sha256=sha256_file(manifest_path),
        manifest=manifest,
        final_chains=tuple(final_chains),
        artifact_hashes=artifact_hashes,
        source_hashes=source_hashes,
        superseded_chains=tuple(superseded),
    )


def load_case_samples(audit: CampaignAudit, case: int) -> CaseSamples:
    """Load exactly the five final chains selected by ``audit``."""
    target = {index: (mu, t0) for index, mu, t0 in EXPECTED_CASES}[case]
    selected = sorted(
        (chain for chain in audit.final_chains if chain.case == case),
        key=lambda item: item.chain,
    )
    if [item.chain for item in selected] != [1, 2, 3, 4, 5]:
        raise CampaignAuditError(f"Final-chain selection failed for case {case}")
    mu_by_chain: list[np.ndarray] = []
    t0_by_chain: list[np.ndarray] = []
    for item in selected:
        with np.load(item.path, allow_pickle=False) as archive:
            mu = np.asarray(archive["mu"], dtype=float).copy()
            t0 = np.asarray(archive["t0"], dtype=float).copy()
            stored_mtt = np.asarray(archive["mtt"], dtype=float)
        calculated_mtt = mu + t0
        if not np.array_equal(stored_mtt, calculated_mtt):
            raise CampaignAuditError(
                f"MTT identity changed after audit for case {case}, chain {item.chain}"
            )
        mu_by_chain.append(mu)
        t0_by_chain.append(t0)
    return CaseSamples(
        case=case,
        target_mu=target[0],
        target_t0=target[1],
        steps=selected[0].steps,
        mu_by_chain=tuple(mu_by_chain),
        t0_by_chain=tuple(t0_by_chain),
    )


def _canonical_tables(audit: CampaignAudit) -> tuple[pd.DataFrame, pd.DataFrame]:
    summaries = pd.read_csv(audit.root / "posterior_summaries.csv")
    diagnostics = pd.read_csv(audit.root / "convergence_diagnostics.csv")
    return summaries, diagnostics


def calculate_case_metrics(
    audit: CampaignAudit, cases: Sequence[CaseSamples]
) -> pd.DataFrame:
    """Calculate paired posterior metrics and join canonical diagnostics."""
    canonical_summaries, canonical_diagnostics = _canonical_tables(audit)
    rows: list[dict[str, Any]] = []
    for samples in cases:
        values_by_parameter = {
            "mu": samples.mu,
            "t0": samples.t0,
            "mtt": samples.mtt,
        }
        targets = {
            "mu": samples.target_mu,
            "t0": samples.target_t0,
            "mtt": samples.target_mu + samples.target_t0,
        }
        row: dict[str, Any] = {
            "case": samples.case,
            "target_mu": samples.target_mu,
            "target_t0": samples.target_t0,
            "target_mtt": targets["mtt"],
            "final_steps_per_chain": samples.steps,
            "chains": len(samples.mu_by_chain),
            "pooled_samples": len(samples.mu),
            "pearson_mu_t0": _scipy_result_value(
                pearsonr(samples.mu, samples.t0), "statistic"
            ),
            "spearman_mu_t0": _scipy_result_value(
                spearmanr(samples.mu, samples.t0), "statistic"
            ),
        }
        for parameter, values in values_by_parameter.items():
            summary = summarize_draws(values)
            target = targets[parameter]
            for name, value in summary.items():
                row[f"{parameter}_{name}"] = value
            row[f"{parameter}_sd_over_target"] = summary["sd"] / target
            row[f"{parameter}_half_width_q10_q90_over_target"] = (
                summary["q90"] - summary["q10"]
            ) / (2.0 * target)

            canonical = canonical_summaries.loc[
                (canonical_summaries["case"] == samples.case)
                & (canonical_summaries["parameter"] == parameter)
            ]
            if len(canonical) != 1:
                raise CampaignAuditError(
                    f"Missing canonical posterior summary for case {samples.case}, "
                    f"parameter {parameter}"
                )
            canonical_row = canonical.iloc[0]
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
                if not math.isclose(
                    summary[statistic],
                    float(canonical_row[statistic]),
                    rel_tol=1e-12,
                    abs_tol=1e-12,
                ):
                    raise CampaignAuditError(
                        f"Canonical quantile mismatch for case {samples.case}, "
                        f"{parameter}, {statistic}"
                    )

            diagnostic = canonical_diagnostics.loc[
                (canonical_diagnostics["case"] == samples.case)
                & (canonical_diagnostics["parameter"] == parameter)
            ]
            if len(diagnostic) != 1:
                raise CampaignAuditError(
                    f"Missing canonical diagnostics for case {samples.case}, "
                    f"parameter {parameter}"
                )
            diagnostic_row = diagnostic.iloc[0]
            for statistic in ("split_rhat", "bulk_ess", "tail_ess", "mcse_mean"):
                row[f"{parameter}_{statistic}"] = float(diagnostic_row[statistic])
        rows.append(row)
    return pd.DataFrame(rows).sort_values("case").reset_index(drop=True)


def _kde_support(values: np.ndarray, reference_bandwidth: float) -> tuple[float, float]:
    lower = max(0.0, float(np.min(values)) - 8.0 * reference_bandwidth)
    upper = float(np.max(values)) + 8.0 * reference_bandwidth
    if not upper > lower:
        upper = lower + 1.0
    return lower, upper


def binned_gaussian_kde(
    values: np.ndarray,
    multiplier: float,
    *,
    grid_size: int = KDE_GRID_SIZE,
    support: tuple[float, float] | None = None,
) -> tuple[np.ndarray, np.ndarray, float]:
    """Return a deterministic binned Gaussian KDE with Scott bandwidth.

    The pooled retained draws define Scott's reference bandwidth
    ``sd * n**(-1/5)``.  ``multiplier`` implements the requested smoothing
    sensitivity.  Binning followed by Gaussian convolution is deterministic and
    permits the complete retained sample to be used without subsampling.
    """
    draws = np.asarray(values, dtype=float)
    if draws.ndim != 1 or len(draws) < 2 or not np.isfinite(draws).all():
        raise ValueError("KDE values must be a finite one-dimensional sample")
    if multiplier <= 0.0 or grid_size < 128:
        raise ValueError("KDE multiplier and grid size must be positive")
    reference = float(np.std(draws, ddof=1) * len(draws) ** (-1.0 / 5.0))
    reference = max(reference, float(np.finfo(float).eps))
    lower, upper = support or _kde_support(draws, reference)
    edges = np.linspace(lower, upper, grid_size + 1)
    grid = (edges[:-1] + edges[1:]) / 2.0
    spacing = float(edges[1] - edges[0])
    counts, _ = np.histogram(draws, bins=edges)
    density = counts.astype(float) / (len(draws) * spacing)
    density = gaussian_filter1d(
        density,
        sigma=(reference * multiplier) / spacing,
        mode="constant",
        truncate=4.0,
    )
    integral = float(np.trapezoid(density, grid))
    if integral <= 0.0:
        raise ValueError("KDE normalization failed")
    return grid, density / integral, reference


def detect_kde_peaks(
    grid: np.ndarray, density: np.ndarray, reference_bandwidth: float
) -> list[dict[str, float]]:
    """Detect material local KDE maxima using explicit fixed criteria."""
    spacing = float(grid[1] - grid[0])
    maximum = float(np.max(density))
    distance = max(
        1,
        int(
            math.ceil(
                PEAK_MINIMUM_SEPARATION_BANDWIDTHS * reference_bandwidth / spacing
            )
        ),
    )
    indices, properties = find_peaks(
        density,
        height=PEAK_MINIMUM_HEIGHT_FRACTION * maximum,
        prominence=PEAK_PROMINENCE_FRACTION * maximum,
        distance=distance,
    )
    peaks: list[dict[str, float]] = []
    for position, height, prominence in zip(
        indices,
        properties["peak_heights"],
        properties["prominences"],
        strict=True,
    ):
        peaks.append(
            {
                "position": float(grid[position]),
                "height": float(height),
                "prominence": float(prominence),
            }
        )
    return peaks


def _minimum_valley_ratio(
    grid: np.ndarray, density: np.ndarray, peaks: Sequence[dict[str, float]]
) -> float:
    if len(peaks) < 2:
        return math.nan
    ordered = sorted(peaks, key=lambda item: item["position"])
    ratios = []
    for left, right in zip(ordered[:-1], ordered[1:], strict=True):
        between = (grid >= left["position"]) & (grid <= right["position"])
        valley = float(np.min(density[between]))
        ratios.append(valley / min(left["height"], right["height"]))
    return float(min(ratios))


def _stable_reference_peaks(
    rows: Sequence[dict[str, Any]], reference_bandwidth: float
) -> int:
    by_multiplier = {float(row["bandwidth_multiplier"]): row for row in rows}
    reference = json.loads(by_multiplier[1.0]["peak_positions_json"])
    stable = 0
    for position in reference:
        if all(
            any(
                abs(float(candidate) - float(position)) <= reference_bandwidth
                for candidate in json.loads(
                    by_multiplier[multiplier]["peak_positions_json"]
                )
            )
            for multiplier in REASONABLE_BANDWIDTHS
        ):
            stable += 1
    return stable


def screen_modality(
    cases: Sequence[CaseSamples],
) -> tuple[
    pd.DataFrame, pd.DataFrame, dict[tuple[int, str], tuple[np.ndarray, np.ndarray]]
]:
    """Screen marginal modes across bandwidths and individual chains."""
    rows: list[dict[str, Any]] = []
    summaries: list[dict[str, Any]] = []
    reference_curves: dict[tuple[int, str], tuple[np.ndarray, np.ndarray]] = {}
    for samples in cases:
        pooled_by_parameter = {
            "mu": samples.mu,
            "t0": samples.t0,
            "mtt": samples.mtt,
        }
        chain_by_parameter = {
            "mu": samples.mu_by_chain,
            "t0": samples.t0_by_chain,
            "mtt": tuple(
                mu + t0
                for mu, t0 in zip(samples.mu_by_chain, samples.t0_by_chain, strict=True)
            ),
        }
        for parameter in PARAMETERS:
            values = pooled_by_parameter[parameter]
            reference = float(np.std(values, ddof=1) * len(values) ** (-0.2))
            support = _kde_support(values, reference)
            parameter_rows: list[dict[str, Any]] = []
            chain_peak_counts = []
            for chain_values in chain_by_parameter[parameter]:
                chain_grid, chain_density, chain_reference = binned_gaussian_kde(
                    chain_values, 1.0, support=support
                )
                chain_peak_counts.append(
                    len(detect_kde_peaks(chain_grid, chain_density, chain_reference))
                )
            for multiplier in BANDWIDTH_MULTIPLIERS:
                grid, density, calculated_reference = binned_gaussian_kde(
                    values, multiplier, support=support
                )
                peaks = detect_kde_peaks(grid, density, calculated_reference)
                if multiplier == 1.0:
                    reference_curves[(samples.case, parameter)] = (grid, density)
                row = {
                    "case": samples.case,
                    "parameter": parameter,
                    "bandwidth_rule": "Scott sd*n^(-1/5), binned Gaussian KDE",
                    "bandwidth_multiplier": multiplier,
                    "reference_bandwidth": calculated_reference,
                    "effective_bandwidth": calculated_reference * multiplier,
                    "grid_size": KDE_GRID_SIZE,
                    "prominence_fraction_of_max_density": PEAK_PROMINENCE_FRACTION,
                    "minimum_separation_reference_bandwidths": (
                        PEAK_MINIMUM_SEPARATION_BANDWIDTHS
                    ),
                    "peak_count": len(peaks),
                    "peak_positions_json": json.dumps(
                        [peak["position"] for peak in peaks], separators=(",", ":")
                    ),
                    "peak_heights_json": json.dumps(
                        [peak["height"] for peak in peaks], separators=(",", ":")
                    ),
                    "peak_prominences_json": json.dumps(
                        [peak["prominence"] for peak in peaks], separators=(",", ":")
                    ),
                    "minimum_valley_ratio": _minimum_valley_ratio(grid, density, peaks),
                    "chain_peak_counts_json": json.dumps(
                        chain_peak_counts, separators=(",", ":")
                    ),
                    "chains_with_multiple_peaks": sum(
                        count >= 2 for count in chain_peak_counts
                    ),
                }
                parameter_rows.append(row)

            reasonable = [
                row
                for row in parameter_rows
                if row["bandwidth_multiplier"] in REASONABLE_BANDWIDTHS
            ]
            stable_peaks = _stable_reference_peaks(parameter_rows, reference)
            reference_row = next(
                row for row in parameter_rows if row["bandwidth_multiplier"] == 1.0
            )
            robust = (
                stable_peaks >= 2
                and all(int(row["peak_count"]) >= 2 for row in reasonable)
                and float(reference_row["minimum_valley_ratio"]) <= ROBUST_VALLEY_RATIO
                and int(reference_row["chains_with_multiple_peaks"]) >= 3
            )
            any_reasonable_multiple = any(
                int(row["peak_count"]) >= 2 for row in reasonable
            )
            narrow_only = (
                int(parameter_rows[0]["peak_count"]) >= 2
                and not any_reasonable_multiple
            )
            if robust:
                classification = "robust_multimodal_candidate"
            elif any_reasonable_multiple:
                classification = "shoulder_or_smoothing_sensitive"
            elif narrow_only:
                classification = "narrow_bandwidth_artifact"
            else:
                classification = "single_continuous_marginal"
            for row in parameter_rows:
                row["stable_reference_peaks"] = stable_peaks
                row["classification"] = classification
                rows.append(row)
            summaries.append(
                {
                    "case": samples.case,
                    "parameter": parameter,
                    "classification": classification,
                    "stable_reference_peaks": stable_peaks,
                    "reference_peak_count": reference_row["peak_count"],
                    "reference_peak_positions_json": reference_row[
                        "peak_positions_json"
                    ],
                    "reference_minimum_valley_ratio": reference_row[
                        "minimum_valley_ratio"
                    ],
                    "chains_with_multiple_peaks": reference_row[
                        "chains_with_multiple_peaks"
                    ],
                }
            )
    return pd.DataFrame(rows), pd.DataFrame(summaries), reference_curves


def _hdr_component_count(
    mu: np.ndarray, t0: np.ndarray, sigma: float
) -> tuple[int, list[float]]:
    low_mu, high_mu = np.quantile(mu, [0.001, 0.999])
    low_t0, high_t0 = np.quantile(t0, [0.001, 0.999])
    histogram, _, _ = np.histogram2d(
        mu,
        t0,
        bins=120,
        range=((float(low_mu), float(high_mu)), (float(low_t0), float(high_t0))),
    )
    smoothed = gaussian_filter(histogram, sigma=sigma, mode="constant")
    ordered = np.sort(smoothed.ravel())[::-1]
    cumulative = np.cumsum(ordered)
    cutoff_index = int(np.searchsorted(cumulative, 0.95 * cumulative[-1]))
    threshold = float(ordered[min(cutoff_index, len(ordered) - 1)])
    components, count = cast(
        tuple[np.ndarray, int],
        label(smoothed >= threshold, structure=np.ones((3, 3))),
    )
    masses = []
    for component in range(1, count + 1):
        masses.append(float(histogram[components == component].sum() / histogram.sum()))
    material = sorted((mass for mass in masses if mass >= 0.01), reverse=True)
    return len(material), material


def screen_joint_geometry(cases: Sequence[CaseSamples]) -> pd.DataFrame:
    """Screen whether the joint posterior forms one continuous 95% region."""
    rows = []
    for samples in cases:
        counts = []
        sigma_rows = []
        for sigma in JOINT_SMOOTHING_SIGMAS:
            count, masses = _hdr_component_count(samples.mu, samples.t0, sigma)
            counts.append(count)
            sigma_rows.append(
                {
                    "case": samples.case,
                    "smoothing_sigma_bins": sigma,
                    "hdr_mass_fraction": 0.95,
                    "minimum_component_mass_fraction": 0.01,
                    "material_component_count": count,
                    "component_masses_json": json.dumps(masses, separators=(",", ":")),
                }
            )
        classification = (
            "separated_groups_candidate"
            if all(count >= 2 for count in counts)
            else "continuous_joint_region"
        )
        for row in sigma_rows:
            row["classification"] = classification
            rows.append(row)
    return pd.DataFrame(rows)


def _style_density_axis(axis: Axes, parameter: str) -> None:
    labels = {"mu": r"$\mu$ (yr)", "t0": r"$t_0$ (yr)", "mtt": "MTT (yr)"}
    axis.set_xlabel(labels[parameter])
    axis.set_ylabel("Density")
    axis.spines[["top", "right"]].set_visible(False)


def _plot_interval_marker(
    axis: Axes,
    target: float,
    median: float,
    q10: float,
    q90: float,
    *,
    color: str,
    y_fraction: float,
) -> None:
    ymax = axis.get_ylim()[1]
    y = y_fraction * ymax
    axis.hlines(y, q10, q90, color=color, linewidth=2.2)
    axis.plot(median, y, marker="o", color=color, markersize=4)
    axis.axvline(target, color=color, linestyle=":", linewidth=1.0)


def render_figure2(
    audit: CampaignAudit,
    case9: CaseSamples,
    metrics: pd.DataFrame,
    curves: dict[tuple[int, str], tuple[np.ndarray, np.ndarray]],
    output: Path,
) -> tuple[Path, Path, Path]:
    """Render the joint posterior and all three marginal densities in two panels."""
    grid_path = audit.root / "figure2_objective_grid_sqrt_J_data_over_4.csv"
    grid_frame = pd.read_csv(grid_path)
    surface = (
        grid_frame.pivot(index="shift", columns="mu", values="sqrt_J_data_over_4")
        .sort_index()
        .sort_index(axis=1)
    )
    row = metrics.loc[metrics["case"] == 9].iloc[0]
    stride = max(1, len(case9.mu) // 8_000)

    with plt.rc_context(PUBLICATION_RC):
        fig = plt.figure(figsize=(mm_to_in(180), mm_to_in(76)), layout="constrained")
        axes = fig.subplots(1, 2, width_ratios=(1.1, 1.0))
        axis = axes[0]
        colour = axis.pcolormesh(
            surface.columns.to_numpy(float),
            surface.index.to_numpy(float),
            surface.to_numpy(float),
            shading="auto",
            cmap="viridis_r",
            rasterized=True,
        )
        fig.colorbar(colour, ax=axis, pad=0.02, label=r"$\sqrt{J/4}$")
        axis.scatter(
            case9.mu[::stride],
            case9.t0[::stride],
            s=2.2,
            color="white",
            edgecolors="black",
            linewidths=0.12,
            alpha=0.35,
            rasterized=True,
        )
        axis.scatter(
            [case9.target_mu],
            [case9.target_t0],
            marker="*",
            s=75,
            color="#d62728",
            edgecolor="black",
            linewidth=0.5,
            zorder=5,
            label="Target",
        )
        axis.set(xlabel=r"$\mu$ (yr)", ylabel=r"$t_0$ (yr)", xlim=(0, 50), ylim=(0, 50))
        axis.legend(loc="upper right")
        axis.set_title("(a) Joint posterior and objective")

        axis = axes[1]
        colors = {"mu": "#1f77b4", "t0": "#ff7f0e", "mtt": "#2ca02c"}
        labels = {"mu": r"$\mu$", "t0": r"$t_0$", "mtt": "MTT"}
        for parameter in ("mu", "t0", "mtt"):
            kde_grid, density = curves[(9, parameter)]
            axis.plot(
                kde_grid,
                density,
                color=colors[parameter],
                linewidth=1.8,
                label=labels[parameter],
            )
            if parameter == "mtt":
                axis.fill_between(
                    kde_grid, density, color=colors[parameter], alpha=0.10
                )
        axis.set(xlabel="Age (yr)", ylabel="Density", xlim=(0, 50))
        axis.spines[["top", "right"]].set_visible(False)
        _plot_interval_marker(
            axis,
            case9.target_mu,
            float(row["mu_median"]),
            float(row["mu_q10"]),
            float(row["mu_q90"]),
            color=colors["mu"],
            y_fraction=0.14,
        )
        _plot_interval_marker(
            axis,
            case9.target_t0,
            float(row["t0_median"]),
            float(row["t0_q10"]),
            float(row["t0_q90"]),
            color=colors["t0"],
            y_fraction=0.09,
        )
        _plot_interval_marker(
            axis,
            case9.target_mu + case9.target_t0,
            float(row["mtt_median"]),
            float(row["mtt_q10"]),
            float(row["mtt_q90"]),
            color=colors["mtt"],
            y_fraction=0.04,
        )
        axis.legend(frameon=False)
        axis.set_title("(b) Marginal posteriors")

        png = output / "figure2_revised.png"
        pdf = output / "figure2_revised.pdf"
        tiff = output / "figure2_revised.tiff"
        fig.savefig(png, dpi=600, facecolor="white", bbox_inches=None)
        fig.savefig(pdf, dpi=600, facecolor="white", bbox_inches=None)
        fig.savefig(
            tiff,
            dpi=600,
            facecolor="white",
            bbox_inches=None,
            pil_kwargs={"compression": "tiff_lzw"},
        )
        plt.close(fig)
    return png, pdf, tiff


def render_case_diagnostics(
    samples: CaseSamples,
    curves: dict[tuple[int, str], tuple[np.ndarray, np.ndarray]],
    output: Path,
) -> Path:
    """Render one compact complete per-case geometry diagnostic."""
    with plt.rc_context(PUBLICATION_RC):
        fig, axes = plt.subplots(
            2, 2, figsize=(mm_to_in(165), mm_to_in(125)), layout="constrained"
        )
        axis = axes[0, 0]
        colors = plt.get_cmap("tab10")
        for index, (mu, t0) in enumerate(
            zip(samples.mu_by_chain, samples.t0_by_chain, strict=True)
        ):
            stride = max(1, len(mu) // 1200)
            axis.scatter(
                mu[::stride],
                t0[::stride],
                s=2,
                alpha=0.25,
                color=colors(index),
                rasterized=True,
                label=f"Chain {index + 1}",
            )
        axis.scatter(
            [samples.target_mu],
            [samples.target_t0],
            marker="*",
            s=70,
            color="black",
            label="Target",
        )
        axis.set(xlabel=r"$\mu$ (yr)", ylabel=r"$t_0$ (yr)")
        axis.legend(ncol=2, loc="best")
        axis.set_title(f"Case {samples.case}: joint draws by chain")

        values_by_parameter = {
            "mu": samples.mu,
            "t0": samples.t0,
            "mtt": samples.mtt,
        }
        targets = {
            "mu": samples.target_mu,
            "t0": samples.target_t0,
            "mtt": samples.target_mu + samples.target_t0,
        }
        for axis, parameter in zip(axes.flat[1:], PARAMETERS, strict=True):
            reference_grid, _ = curves[(samples.case, parameter)]
            support = (float(reference_grid[0]), float(reference_grid[-1]))
            for multiplier in REASONABLE_BANDWIDTHS:
                grid, density, _ = binned_gaussian_kde(
                    values_by_parameter[parameter], multiplier, support=support
                )
                axis.plot(
                    grid,
                    density,
                    linewidth=1.3,
                    label=f"{multiplier:g}× Scott",
                )
            axis.axvline(targets[parameter], color="black", linestyle=":")
            _style_density_axis(axis, parameter)
            axis.legend()
            axis.set_title(f"{parameter}: bandwidth sensitivity")
        path = output / f"case_{samples.case:02d}_geometry.png"
        fig.savefig(path, dpi=300, facecolor="white", bbox_inches=None)
        plt.close(fig)
    return path


def _modality_by_case(modality_summary: pd.DataFrame) -> dict[int, str]:
    result = {}
    for case, subset in modality_summary.groupby("case"):
        classifications = set(subset["classification"])
        if "robust_multimodal_candidate" in classifications:
            value = "robust_multimodal_candidate"
        elif "shoulder_or_smoothing_sensitive" in classifications:
            value = "shoulder_or_smoothing_sensitive"
        elif "narrow_bandwidth_artifact" in classifications:
            value = "narrow_bandwidth_artifact"
        else:
            value = "single_continuous_marginals"
        result[int(str(case))] = value
    return result


def build_appendix_table(
    metrics: pd.DataFrame,
    modality_summary: pd.DataFrame,
    joint: pd.DataFrame,
) -> pd.DataFrame:
    """Build the compact 19-case Appendix C proposal."""
    modality = _modality_by_case(modality_summary)
    joint_classification = joint.groupby("case")["classification"].first().to_dict()
    columns = [
        "case",
        "target_mu",
        "target_t0",
        "target_mtt",
        "pearson_mu_t0",
        "spearman_mu_t0",
        "mu_sd_over_target",
        "t0_sd_over_target",
        "mtt_sd_over_target",
        "mu_half_width_q10_q90_over_target",
        "t0_half_width_q10_q90_over_target",
        "mtt_half_width_q10_q90_over_target",
    ]
    table = pd.DataFrame(metrics.loc[:, columns].copy())
    case_numbers = table.loc[:, "case"].to_numpy(dtype=int)
    table["marginal_modality_screen"] = [modality[value] for value in case_numbers]
    table["joint_geometry_screen"] = [
        joint_classification[value] for value in case_numbers
    ]
    return pd.DataFrame(table)


def render_appendix_figure(table: pd.DataFrame, output: Path) -> tuple[Path, Path]:
    """Render a compact cross-case geometry overview for optional Appendix C use."""
    cases = table["case"].to_numpy(int)
    with plt.rc_context(PUBLICATION_RC):
        fig, axes = plt.subplots(
            2, 1, figsize=(mm_to_in(165), mm_to_in(115)), layout="constrained"
        )
        axis = axes[0]
        axis.plot(cases, table["pearson_mu_t0"], "o-", label="Pearson")
        axis.plot(cases, table["spearman_mu_t0"], "s--", label="Spearman")
        axis.axhline(0.0, color="0.5", linewidth=0.8)
        axis.set(ylabel=r"Correlation $\mu$–$t_0$", xticks=cases)
        axis.legend(ncol=2)
        axis.spines[["top", "right"]].set_visible(False)

        axis = axes[1]
        axis.plot(cases, table["mu_sd_over_target"], "o-", label=r"$\mu$")
        axis.plot(cases, table["t0_sd_over_target"], "s-", label=r"$t_0$")
        axis.plot(cases, table["mtt_sd_over_target"], "^-", label="MTT")
        axis.set(
            xlabel="Synthetic case",
            ylabel="Posterior SD / target",
            xticks=cases,
        )
        axis.legend(ncol=3)
        axis.spines[["top", "right"]].set_visible(False)
        png = output / "appendix_geometry_overview.png"
        pdf = output / "appendix_geometry_overview.pdf"
        fig.savefig(png, dpi=600, facecolor="white", bbox_inches=None)
        fig.savefig(pdf, dpi=600, facecolor="white", bbox_inches=None)
        plt.close(fig)
    return png, pdf


def _case9_controls(metrics: pd.DataFrame) -> dict[str, float]:
    row = metrics.loc[metrics["case"] == 9].iloc[0]
    controls = {
        "pooled_samples": int(row["pooled_samples"]),
        "pearson_mu_t0": float(row["pearson_mu_t0"]),
        "mtt_median": float(row["mtt_median"]),
        "mtt_q10": float(row["mtt_q10"]),
        "mtt_q90": float(row["mtt_q90"]),
        "median_pearson_all_cases": float(_column(metrics, "pearson_mu_t0").median()),
    }
    expected = {
        "pooled_samples": (39_995, 0.0),
        "pearson_mu_t0": (-0.9711, 5e-4),
        "mtt_median": (40.275, 0.01),
        "mtt_q10": (37.90, 0.02),
        "mtt_q90": (43.74, 0.02),
        "median_pearson_all_cases": (-0.951, 0.002),
    }
    for name, (target, tolerance) in expected.items():
        if not math.isclose(
            float(controls[name]), float(target), rel_tol=0.0, abs_tol=tolerance
        ):
            raise CampaignAuditError(
                f"Control {name} diverged: {controls[name]} versus {target} "
                f"(tolerance {tolerance})"
            )
    return controls


def _summary_payload(
    metrics: pd.DataFrame,
    modality_summary: pd.DataFrame,
    joint: pd.DataFrame,
) -> dict[str, Any]:
    robust = modality_summary.loc[
        modality_summary["classification"] == "robust_multimodal_candidate"
    ]
    shoulders = modality_summary.loc[
        modality_summary["classification"] == "shoulder_or_smoothing_sensitive"
    ]
    narrow = modality_summary.loc[
        modality_summary["classification"] == "narrow_bandwidth_artifact"
    ]
    separated = sorted(
        joint.loc[joint["classification"] == "separated_groups_candidate", "case"]
        .astype(int)
        .unique()
        .tolist()
    )
    uncertainty = {
        parameter: {
            "median_sd_over_target": float(
                _column(metrics, f"{parameter}_sd_over_target").median()
            ),
            "median_half_width_q10_q90_over_target": float(
                _column(metrics, f"{parameter}_half_width_q10_q90_over_target").median()
            ),
        }
        for parameter in PARAMETERS
    }
    return {
        "case_count": len(metrics),
        "median_pearson_mu_t0": float(_column(metrics, "pearson_mu_t0").median()),
        "pearson_range": [
            float(_column(metrics, "pearson_mu_t0").min()),
            float(_column(metrics, "pearson_mu_t0").max()),
        ],
        "median_spearman_mu_t0": float(_column(metrics, "spearman_mu_t0").median()),
        "uncertainty": uncertainty,
        "robust_multimodal_candidates": robust[["case", "parameter"]].to_dict(
            "records"
        ),
        "smoothing_sensitive_shoulders": shoulders[["case", "parameter"]].to_dict(
            "records"
        ),
        "narrow_bandwidth_artifacts": narrow[["case", "parameter"]].to_dict("records"),
        "joint_separated_group_candidates": separated,
        "exploratory_caveat": (
            "KDE mode screening is exploratory and smoothing-sensitive; it does "
            "not constitute a formal proof of unimodality."
        ),
    }


def _write_summary_markdown(
    output: Path,
    summary: dict[str, Any],
    controls: dict[str, float],
    appendix: pd.DataFrame,
) -> None:
    robust = summary["robust_multimodal_candidates"]
    shoulders = summary["smoothing_sensitive_shoulders"]
    separated = summary["joint_separated_group_candidates"]
    text = f"""# Shifted-exponential posterior geometry post-processing

## Scope and provenance

This report is a read-only post-processing of the canonical PyAges 1.0.2
shifted-exponential campaign. No sampler or MCMC chain was run. The five final
manifest-selected chains were pooled per case; the five superseded 10,000-step
case-10 files were audited but never selected.

## Main results

- Median Pearson correlation between `mu` and `t0`: **{summary["median_pearson_mu_t0"]:.6f}**.
- Pearson range: **{summary["pearson_range"][0]:.6f}** to **{summary["pearson_range"][1]:.6f}**.
- Robust marginal multimodality candidates: **{len(robust)}** ({robust or "none"}).
- Smoothing-sensitive shoulders: **{len(shoulders)}** ({shoulders or "none"}).
- Joint separated-group candidates: **{separated or "none"}**.
- Median normalized posterior SD: `mu` **{summary["uncertainty"]["mu"]["median_sd_over_target"]:.4f}**, `t0` **{summary["uncertainty"]["t0"]["median_sd_over_target"]:.4f}**, MTT **{summary["uncertainty"]["mtt"]["median_sd_over_target"]:.4f}**.

The negative `mu`–`t0` ridge is equifinality: individual parameter uncertainty
can be large while the paired quantity `MTT = mu + t0` is substantially better
constrained. A shoulder or a peak visible only under narrow smoothing is not
classified as robust multimodality.

## Case 9 controls

- Retained samples: **{int(controls["pooled_samples"])}**.
- Pearson `mu`–`t0`: **{controls["pearson_mu_t0"]:.6f}**.
- MTT median: **{controls["mtt_median"]:.6f} yr**.
- MTT central 10–90% interval: **{controls["mtt_q10"]:.6f}–{controls["mtt_q90"]:.6f} yr**.

## Exploratory modality screen

The reference KDE uses Scott's rule, `sd * n^(-1/5)`, on all retained pooled
draws. Multipliers 0.75, 1.0, and 1.5 define the reasonable sensitivity range;
0.5 and 2.0 are retained as extremes. Peaks require at least 5% of maximum-density
prominence and a separation of 0.75 reference bandwidth. A robust candidate must
persist across all reasonable bandwidths, have a reference-KDE valley ratio at
most 0.80, and appear as multiple peaks in at least three of five chain-specific
reference KDEs. This is an exploratory, smoothing-sensitive screen and is not a
formal test or proof of unimodality.

## Proposed placement

- **Main text:** quantify the negative correlation and explain equifinality.
- **Revised Figure 2:** joint ridge, paired marginal intervals, and the tighter MTT posterior.
- **Appendix C:** the compact 19-case correlation/modality table and cross-case overview.
- **Archive only:** all bandwidth rows, joint-HDR sensitivity, and 19 per-case diagnostics.

Human scientific validation remains required for the peak prominence, separation,
valley, and cross-chain thresholds and for any language interpreting a shoulder or
candidate mode.

## Appendix table proposal

{markdown_table(appendix, numeric_round=5)}
"""
    (output / "summary.md").write_text(text, encoding="utf-8", newline="\n")


def _artifact_checksums(output: Path, *, exclude: Iterable[str] = ()) -> dict[str, str]:
    excluded = set(exclude)
    return {
        path.relative_to(output).as_posix(): sha256_file(path)
        for path in sorted(output.rglob("*"))
        if path.is_file() and path.relative_to(output).as_posix() not in excluded
    }


def _default_output() -> Path:
    timestamp = datetime.now(ZoneInfo("Europe/Paris")).strftime("%Y%m%d-%H%M%S")
    return RUNS_ROOT / f"{OUTPUT_PREFIX}-{timestamp}"


def run_postprocessing(canonical: Path, output: Path) -> dict[str, Any]:
    """Run the complete read-only post-processing into a new directory."""
    audit = audit_campaign(canonical)
    output = output.resolve()
    if output.exists():
        raise FileExistsError(f"Refusing to overwrite existing output: {output}")
    if output == audit.root or audit.root in output.parents:
        raise ValueError("Derived output must be outside the canonical campaign")
    output.mkdir(parents=True)
    diagnostics_directory = output / "diagnostics"
    diagnostics_directory.mkdir()

    log_path = output / "execution.log"
    logger = logging.getLogger("shifted_exponential_geometry")
    logger.handlers.clear()
    logger.setLevel(logging.INFO)
    handler = logging.FileHandler(log_path, encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    logger.addHandler(handler)
    logger.info("Canonical audit passed: %s", audit.root)
    logger.info("Selected %d final chains", len(audit.final_chains))
    logger.info("Superseded chains excluded: %s", audit.superseded_chains)

    cases = [load_case_samples(audit, case) for case, _, _ in EXPECTED_CASES]
    metrics = calculate_case_metrics(audit, cases)
    controls = _case9_controls(metrics)
    logger.info("Numerical controls passed: %s", controls)

    modality, modality_summary, curves = screen_modality(cases)
    joint = screen_joint_geometry(cases)
    appendix = build_appendix_table(metrics, modality_summary, joint)
    summary = _summary_payload(metrics, modality_summary, joint)

    metrics.to_csv(output / "case_metrics.csv", index=False, lineterminator="\n")
    modality.to_csv(output / "modality_screen.csv", index=False, lineterminator="\n")
    modality_summary.to_csv(
        output / "modality_summary.csv", index=False, lineterminator="\n"
    )
    joint.to_csv(output / "joint_geometry.csv", index=False, lineterminator="\n")
    appendix.to_csv(output / "appendix_table.csv", index=False, lineterminator="\n")
    (output / "appendix_table.md").write_text(
        "# Appendix C table proposal\n\n"
        + markdown_table(appendix, numeric_round=5)
        + "\n",
        encoding="utf-8",
        newline="\n",
    )
    _json_dump(output / "summary.json", summary | {"case9_controls": controls})
    _write_summary_markdown(output, summary, controls, appendix)

    render_figure2(audit, cases[8], metrics, curves, output)
    render_appendix_figure(appendix, output)
    for samples in cases:
        render_case_diagnostics(samples, curves, diagnostics_directory)
    logger.info("Rendered revised Figure 2, appendix overview, and 19 diagnostics")

    after = audit_campaign(canonical)
    if after.artifact_hashes != audit.artifact_hashes:
        raise CampaignAuditError("Canonical campaign hashes changed during analysis")
    logger.info("Post-run canonical hash audit passed")
    handler.flush()

    derived_hashes = _artifact_checksums(
        output, exclude={"manifest.json", "checksums.sha256"}
    )
    manifest = {
        "schema_version": 1,
        "created_at": datetime.now(ZoneInfo("Europe/Paris")).isoformat(),
        "analysis": "shifted_exponential_posterior_geometry",
        "version": "1.0.2",
        "read_only_postprocessing": True,
        "mcmc_executed": False,
        "canonical_campaign": str(audit.root),
        "canonical_manifest_sha256": audit.manifest_sha256,
        "canonical_git_head": audit.manifest["git_head"],
        "canonical_artifact_sha256": audit.artifact_hashes,
        "canonical_source_sha256": audit.source_hashes,
        "selected_final_chains": [
            {
                "case": item.case,
                "chain": item.chain,
                "steps": item.steps,
                "retained_samples": item.retained_samples,
                "path": item.path.relative_to(audit.root).as_posix(),
                "sha256": item.sha256,
            }
            for item in audit.final_chains
        ],
        "superseded_chains_excluded": list(audit.superseded_chains),
        "retention_rule": (
            "zero-based iteration i retained iff i > burn_in*nsteps and "
            "i % thinning == 0; burn_in=0.2, thinning=1"
        ),
        "parameter_definitions": {
            "mu": "mean/scale of exponential component excluding shift, year",
            "t0": "lower support shift (canonical name: shift), year",
            "mtt": "paired draw-wise mean transit time mu+t0, year",
        },
        "kde_protocol": {
            "rule": "Scott sd*n^(-1/5), deterministic binned Gaussian KDE",
            "bandwidth_multipliers": list(BANDWIDTH_MULTIPLIERS),
            "reasonable_multipliers": list(REASONABLE_BANDWIDTHS),
            "grid_size": KDE_GRID_SIZE,
            "prominence_fraction_of_max_density": PEAK_PROMINENCE_FRACTION,
            "minimum_peak_height_fraction": PEAK_MINIMUM_HEIGHT_FRACTION,
            "minimum_separation_reference_bandwidths": (
                PEAK_MINIMUM_SEPARATION_BANDWIDTHS
            ),
            "robust_valley_ratio_maximum": ROBUST_VALLEY_RATIO,
            "minimum_chains_with_multiple_peaks": 3,
            "interpretation": "exploratory smoothing-sensitive screen",
        },
        "figure2_inputs": {
            "objective_surface": ("figure2_objective_grid_sqrt_J_data_over_4.csv"),
            "posterior": "manifest-selected final case-09 chains",
        },
        "software": {
            "python": platform.python_version(),
            "numpy": np.__version__,
            "pandas": pd.__version__,
            "scipy": scipy.__version__,
            "matplotlib": matplotlib.__version__,
        },
        "derived_artifact_sha256": derived_hashes,
    }
    _json_dump(output / "manifest.json", manifest)
    checksums = _artifact_checksums(output, exclude={"checksums.sha256"})
    (output / "checksums.sha256").write_text(
        "".join(f"{digest}  {relative}\n" for relative, digest in checksums.items()),
        encoding="utf-8",
        newline="\n",
    )
    logger.removeHandler(handler)
    handler.close()
    return manifest


def main(argv: Sequence[str] | None = None) -> int:
    """Audit the canonical campaign or create its post-processing products."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--canonical", type=Path, default=CANONICAL_DEFAULT)
    parser.add_argument("--output", type=Path, default=None)
    parser.add_argument(
        "--audit-only",
        action="store_true",
        help="Verify provenance, hashes, retention, and final-chain selection only",
    )
    args = parser.parse_args(argv)
    if args.audit_only:
        audit = audit_campaign(args.canonical)
        print(
            json.dumps(
                {
                    "canonical": str(audit.root),
                    "manifest_sha256": audit.manifest_sha256,
                    "selected_final_chains": len(audit.final_chains),
                    "superseded_chains_excluded": list(audit.superseded_chains),
                    "status": "passed",
                },
                indent=2,
            )
        )
        return 0
    output = args.output or _default_output()
    run_postprocessing(args.canonical, output)
    print(output.resolve())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
