# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Build a self-contained, publication-facing package of final article results."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import tempfile
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path
from typing import Iterable
from zoneinfo import ZoneInfo

import pandas as pd
import yaml

from pyages import __version__
from pyages._scalar_conversion import scalar_float, scalar_int
from scripts.common.provenance import git_output
from scripts.common.provenance import sha256_file as sha256
from scripts.common.structured_data import (
    integer_field,
    list_field,
    mapping_field,
    require_mapping,
    string_field,
)

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_OUTPUT = ROOT / "results" / "article_package"
PROFILE_REGISTRY = ROOT / "article/reproduction_profiles.yaml"
PUBLICATION_ARTIFACTS = ROOT / "article/publication_artifacts.yaml"
IDENTITIES = ("pretag-candidate", "release-candidate", "final-release")
SOURCE_MANIFESTS = {
    "shifted_exponential": ROOT
    / "results/final_article_simulations/shifted_exponential/manifest.json",
    "holten_h4": ROOT
    / "results/final_article_simulations/holten_h4_final/manifest.json",
    "ploemeur_shifted_exponential": ROOT
    / "results/final_article_simulations/ploemeur_shifted_exponential_final/manifest.json",
    "holten_prior_dirichlet1": ROOT
    / "results/robustness/holten_prior_dirichlet1/manifest.json",
}


@dataclass(frozen=True)
class Artifact:
    """Describe one required article artifact and its validation contract."""

    identifier: str
    category: str
    source: Path
    destination: Path
    description: str


def _artifact(
    identifier: str,
    category: str,
    source: str,
    destination: str,
    description: str,
) -> Artifact:
    return Artifact(
        identifier,
        category,
        ROOT / source,
        Path(destination),
        description,
    )


ARTIFACTS = (
    _artifact(
        "figure1_svg",
        "figure",
        "docs/figures/figure1_pyages_architecture.svg",
        "figures/figure1_pyages_architecture.svg",
        "Figure 1, conceptual workflow",
    ),
    _artifact(
        "figure1_pdf",
        "figure",
        "docs/figures/figure1_pyages_architecture.pdf",
        "figures/figure1_pyages_architecture.pdf",
        "Figure 1, vector insertion file",
    ),
    _artifact(
        "figure1_png",
        "figure",
        "docs/figures/figure1_pyages_architecture.png",
        "figures/figure1_pyages_architecture.png",
        "Figure 1, raster preview",
    ),
    _artifact(
        "table3_cases",
        "table",
        "validation/tracerlpm/benchmark/generated/robustness-study/results.csv",
        "tables/table3_pyages_tracerlpm_cases.csv",
        "Table 3 and Supplement S2 paired PyAges-TracerLPM cases",
    ),
    _artifact(
        "table3_summary",
        "table",
        "validation/tracerlpm/benchmark/generated/robustness-study/summary.json",
        "tables/table3_pyages_tracerlpm_summary.json",
        "Table 3 and Supplement S2 machine-readable summary",
    ),
    _artifact(
        "tracerlpm_report",
        "report",
        "validation/tracerlpm/benchmark/generated/robustness-study/summary.md",
        "reports/00_pyages_tracerlpm.md",
        "Paired PyAges-TracerLPM robustness report",
    ),
    _artifact(
        "forward_results",
        "supporting_data",
        "validation/tracerlpm/benchmark/generated/pyages_comparison/case_results.csv",
        "supporting_data/supplement_s1_forward_results.csv",
        "Supplement S1 independent-forward comparison cases",
    ),
    _artifact(
        "forward_summary",
        "diagnostic",
        "validation/tracerlpm/benchmark/generated/pyages_comparison/summary.json",
        "diagnostics/supplement_s1_forward_summary.json",
        "Supplement S1 independent-forward summary",
    ),
    _artifact(
        "figure2_png",
        "figure",
        "results/final_article_simulations/shifted_exponential/figure2_shifted_exponential_final.png",
        "figures/figure2_shifted_exponential.png",
        "Figure 2, raster preview",
    ),
    _artifact(
        "figure2_pdf",
        "figure",
        "results/final_article_simulations/shifted_exponential/figure2_shifted_exponential_final.pdf",
        "figures/figure2_shifted_exponential.pdf",
        "Figure 2, vector insertion file",
    ),
    _artifact(
        "figure2_tiff",
        "figure",
        "results/final_article_simulations/shifted_exponential/figure2_shifted_exponential_final.tiff",
        "figures/figure2_shifted_exponential.tiff",
        "Figure 2, journal raster file",
    ),
    _artifact(
        "figure3_png",
        "figure",
        "results/final_article_simulations/holten_h4_final/figure3_holten_final.png",
        "figures/figure3_holten_h4.png",
        "Figure 3, raster preview",
    ),
    _artifact(
        "figure3_pdf",
        "figure",
        "results/final_article_simulations/holten_h4_final/figure3_holten_final.pdf",
        "figures/figure3_holten_h4.pdf",
        "Figure 3, vector insertion file",
    ),
    _artifact(
        "figure4_png",
        "figure",
        "results/final_article_simulations/ploemeur_shifted_exponential_final/figure4_ploemeur_final.png",
        "figures/figure4_ploemeur_shifted_exponential.png",
        "Figure 4, raster preview",
    ),
    _artifact(
        "figure4_pdf",
        "figure",
        "results/final_article_simulations/ploemeur_shifted_exponential_final/figure4_ploemeur_final.pdf",
        "figures/figure4_ploemeur_shifted_exponential.pdf",
        "Figure 4, vector insertion file",
    ),
    _artifact(
        "figureC1_png",
        "figure",
        "results/robustness/holten_prior_dirichlet1/figureC1_holten_prior_sensitivity.png",
        "figures/figureC1_holten_prior_sensitivity.png",
        "Figure C1, Holten prior-sensitivity raster preview",
    ),
    _artifact(
        "figureC1_pdf",
        "figure",
        "results/robustness/holten_prior_dirichlet1/figureC1_holten_prior_sensitivity.pdf",
        "figures/figureC1_holten_prior_sensitivity.pdf",
        "Figure C1, Holten prior-sensitivity vector insertion file",
    ),
    _artifact(
        "table4_csv",
        "table",
        "results/final_article_simulations/shifted_exponential/table4_final.csv",
        "tables/table4.csv",
        "Table 4, machine-readable",
    ),
    _artifact(
        "table4_markdown",
        "table",
        "results/final_article_simulations/shifted_exponential/table4_final.md",
        "tables/table4.md",
        "Table 4, formatted",
    ),
    _artifact(
        "shifted_posterior_summary",
        "table",
        "results/final_article_simulations/shifted_exponential/posterior_summaries.csv",
        "tables/shifted_exponential_posterior_summaries.csv",
        "Shifted-exponential posterior summaries",
    ),
    _artifact(
        "holten_posterior_summary",
        "table",
        "results/final_article_simulations/holten_h4_final/posterior_summaries.csv",
        "tables/holten_h4_posterior_summaries.csv",
        "Holten H4 posterior summaries",
    ),
    _artifact(
        "holten_comparison",
        "table",
        "results/final_article_simulations/holten_h4_final/visser_vs_pyages_h4.csv",
        "tables/holten_visser_vs_pyages.csv",
        "Holten fraction comparison",
    ),
    _artifact(
        "holten_prior_comparison",
        "table",
        "results/robustness/holten_prior_dirichlet1/holten_prior_robustness_fractions.csv",
        "tables/holten_prior_robustness_fractions.csv",
        "Figure C1 comparison between the two Holten priors",
    ),
    _artifact(
        "holten_prior_posterior_summary",
        "table",
        "results/robustness/holten_prior_dirichlet1/posterior_summaries_dirichlet1.csv",
        "tables/holten_prior_dirichlet1_posterior_summaries.csv",
        "Dirichlet(1,1,1,1) Holten posterior summaries",
    ),
    _artifact(
        "ploemeur_shifted_summary",
        "table",
        "results/final_article_simulations/ploemeur_shifted_exponential_final/ploemeur_shiftedexp_final_summary.csv",
        "tables/ploemeur_shifted_exponential_summary.csv",
        "Ploemeur shifted-exponential summary",
    ),
    _artifact(
        "ploemeur_ig_summary",
        "table",
        "results/ploemeur_targeted_ig_reproduction/ploemeur_ig_stabilized_results.csv",
        "tables/ploemeur_ig_stabilized.csv",
        "Ploemeur stabilized physical-IG summary",
    ),
    _artifact(
        "shifted_report",
        "report",
        "results/final_article_simulations/shifted_exponential/shifted_exponential_final.md",
        "reports/01_shifted_exponential.md",
        "Shifted-exponential article results",
    ),
    _artifact(
        "holten_report",
        "report",
        "results/final_article_simulations/holten_h4_final/holten_h4_final_multichain.md",
        "reports/02_holten_h4.md",
        "Holten H4 article results",
    ),
    _artifact(
        "ploemeur_shifted_report",
        "report",
        "results/final_article_simulations/ploemeur_shifted_exponential_final/PLOEMEUR_SHIFTED_EXPONENTIAL_FINAL.md",
        "reports/03_ploemeur_shifted_exponential.md",
        "Ploemeur shifted-exponential results",
    ),
    _artifact(
        "ploemeur_ig_report",
        "report",
        "results/ploemeur_targeted_ig_reproduction/PLOEMEUR_IG_STABILIZED.md",
        "reports/04_ploemeur_ig_stabilized.md",
        "Ploemeur stabilized physical-IG campaign",
    ),
    _artifact(
        "shifted_convergence",
        "diagnostic",
        "results/final_article_simulations/shifted_exponential/convergence_diagnostics.csv",
        "diagnostics/shifted_exponential_convergence.csv",
        "Figure 2 and Table 4 convergence",
    ),
    _artifact(
        "holten_convergence",
        "diagnostic",
        "results/final_article_simulations/holten_h4_final/convergence_diagnostics.csv",
        "diagnostics/holten_h4_convergence.csv",
        "Figure 3 convergence",
    ),
    _artifact(
        "holten_prior_convergence",
        "diagnostic",
        "results/robustness/holten_prior_dirichlet1/convergence_diagnostics.csv",
        "diagnostics/holten_prior_dirichlet1_convergence.csv",
        "Figure C1 Dirichlet-prior convergence",
    ),
    _artifact(
        "holten_prior_global_metrics",
        "diagnostic",
        "results/robustness/holten_prior_dirichlet1/global_metrics.csv",
        "diagnostics/holten_prior_global_metrics.csv",
        "Holten prior-sensitivity global diagnostics",
    ),
    _artifact(
        "ploemeur_shifted_convergence",
        "diagnostic",
        "results/final_article_simulations/ploemeur_shifted_exponential_final/convergence_diagnostics.csv",
        "diagnostics/ploemeur_shifted_exponential_convergence.csv",
        "Figure 4 convergence",
    ),
    _artifact(
        "ploemeur_tracer_fit",
        "diagnostic",
        "results/final_article_simulations/ploemeur_shifted_exponential_final/tracer_fit_diagnostics.csv",
        "diagnostics/ploemeur_tracer_fit.csv",
        "Ploemeur tracer-wise residuals",
    ),
    _artifact(
        "ploemeur_pairing",
        "diagnostic",
        "results/final_article_simulations/ploemeur_shifted_exponential_final/pairing_correction_effect.csv",
        "diagnostics/ploemeur_pairing_effect.csv",
        "Posterior row-pairing sensitivity",
    ),
    _artifact(
        "ploemeur_ig_gate",
        "diagnostic",
        "results/ploemeur_targeted_ig_reproduction/full_series_gate.json",
        "diagnostics/ploemeur_ig_full_series_gate.json",
        "Physical-IG full-series quality gate",
    ),
    _artifact(
        "ploemeur_ig_equivalence",
        "diagnostic",
        "results/ploemeur_targeted_ig_reproduction/distribution_equivalence_checks.csv",
        "diagnostics/ploemeur_ig_distribution_equivalence.csv",
        "Physical/legacy IG equivalence",
    ),
    _artifact(
        "ig_f09_full_convergence",
        "diagnostic",
        "results/ploemeur_targeted_ig_reproduction/full_series/F09/convergence_diagnostics.csv",
        "diagnostics/ig_f09_full_convergence.csv",
        "F09 full-series convergence",
    ),
    _artifact(
        "ig_f11_full_convergence",
        "diagnostic",
        "results/ploemeur_targeted_ig_reproduction/full_series/F11/convergence_diagnostics.csv",
        "diagnostics/ig_f11_full_convergence.csv",
        "F11 full-series convergence",
    ),
    _artifact(
        "ig_f09_span_convergence",
        "diagnostic",
        "results/ploemeur_targeted_ig_reproduction/span_2012_2024_conditioned_on_full/F09/convergence_diagnostics.csv",
        "diagnostics/ig_f09_span_convergence.csv",
        "F09 conditioned-span convergence",
    ),
    _artifact(
        "ig_f11_span_convergence",
        "diagnostic",
        "results/ploemeur_targeted_ig_reproduction/span_2012_2024_conditioned_on_full/F11/convergence_diagnostics.csv",
        "diagnostics/ig_f11_span_convergence.csv",
        "F11 conditioned-span convergence",
    ),
    _artifact(
        "ig_f09_window_convergence",
        "diagnostic",
        "results/ploemeur_targeted_ig_reproduction/window_2014_2015_conditioned/F09/convergence_diagnostics.csv",
        "diagnostics/ig_f09_window_convergence.csv",
        "F09 conditioned-window convergence",
    ),
    _artifact(
        "ig_f11_window_convergence",
        "diagnostic",
        "results/ploemeur_targeted_ig_reproduction/window_2014_2015_conditioned/F11/convergence_diagnostics.csv",
        "diagnostics/ig_f11_window_convergence.csv",
        "F11 conditioned-window convergence",
    ),
    _artifact(
        "figure2_grid",
        "supporting_data",
        "results/final_article_simulations/shifted_exponential/figure2_objective_grid_sqrt_J_data_over_4.csv",
        "supporting_data/figure2_objective_grid.csv",
        "Figure 2 objective surface",
    ),
    _artifact(
        "figure2_samples",
        "supporting_data",
        "results/final_article_simulations/shifted_exponential/figure2_final_chain_samples.csv",
        "supporting_data/figure2_chain_samples.csv",
        "Figure 2 plotted posterior sample",
    ),
    _artifact(
        "figure4_intervals",
        "supporting_data",
        "results/final_article_simulations/ploemeur_shifted_exponential_final/figure4_prediction_intervals.csv",
        "supporting_data/figure4_prediction_intervals.csv",
        "Figure 4 posterior intervals",
    ),
    _artifact(
        "figure4_predictions",
        "supporting_data",
        "results/final_article_simulations/ploemeur_shifted_exponential_final/figure4_rowwise_posterior_predictions.csv.gz",
        "supporting_data/figure4_rowwise_predictions.csv.gz",
        "Figure 4 row-wise predictions",
    ),
    _artifact(
        "shifted_manifest",
        "provenance",
        "results/final_article_simulations/shifted_exponential/manifest.json",
        "provenance/source_manifests/shifted_exponential.json",
        "Source manifest for Table 4 and Figure 2",
    ),
    _artifact(
        "holten_manifest",
        "provenance",
        "results/final_article_simulations/holten_h4_final/manifest.json",
        "provenance/source_manifests/holten_h4.json",
        "Source manifest for Figure 3",
    ),
    _artifact(
        "ploemeur_manifest",
        "provenance",
        "results/final_article_simulations/ploemeur_shifted_exponential_final/manifest.json",
        "provenance/source_manifests/ploemeur_shifted_exponential.json",
        "Source manifest for Figure 4",
    ),
    _artifact(
        "holten_prior_manifest",
        "provenance",
        "results/robustness/holten_prior_dirichlet1/manifest.json",
        "provenance/source_manifests/holten_prior_dirichlet1.json",
        "Source manifest for Figure C1",
    ),
    _artifact(
        "runner_shifted",
        "code",
        "scripts/article/run_final_shifted_exponential.py",
        "provenance/code/run_final_shifted_exponential.py",
        "Table 4 and Figure 2 runner",
    ),
    _artifact(
        "runner_holten",
        "code",
        "scripts/article/run_final_holten_h4.py",
        "provenance/code/run_final_holten_h4.py",
        "Figure 3 runner",
    ),
    _artifact(
        "runner_holten_prior",
        "code",
        "scripts/article/run_holten_prior_robustness.py",
        "provenance/code/run_holten_prior_robustness.py",
        "Figure C1 and Holten prior-sensitivity runner",
    ),
    _artifact(
        "runner_ploemeur_shifted",
        "code",
        "scripts/article/run_ploemeur_shifted_exponential_final.py",
        "provenance/code/run_ploemeur_shifted_exponential_final.py",
        "Figure 4 runner",
    ),
    _artifact(
        "runner_ploemeur_ig",
        "code",
        "scripts/article/run_ploemeur_targeted_ig_reproduction.py",
        "provenance/code/run_ploemeur_targeted_ig_reproduction.py",
        "Physical-IG reproduction runner",
    ),
    _artifact(
        "mcmc_diagnostics",
        "code",
        "pyages/calibration/methods/mh/diagnostics.py",
        "provenance/code/pyages/calibration/methods/mh/diagnostics.py",
        "Shared split-Rhat and ESS implementation",
    ),
    _artifact(
        "reporting_helpers",
        "code",
        "scripts/common/reporting.py",
        "provenance/code/common/reporting.py",
        "Dependency-light Markdown reporting",
    ),
    _artifact(
        "package_builder",
        "code",
        "scripts/release/build_article_package.py",
        "provenance/code/build_article_package.py",
        "This package builder",
    ),
    _artifact(
        "pyproject",
        "environment",
        "pyproject.toml",
        "provenance/environment/pyproject.toml",
        "Project metadata and dependencies",
    ),
    _artifact(
        "constraints",
        "environment",
        "install/constraints.txt",
        "provenance/environment/constraints.txt",
        "Pinned PyAges user compatibility constraints",
    ),
    _artifact(
        "article_reproduction_environment",
        "environment",
        "install/environment.yml",
        "provenance/environment/article-reproduction-environment.yml",
        "Historical article-reproduction environment baseline",
    ),
)

# Optional worktrees containing byte-exact execution sources that Git cannot
# reconstruct on its own (for example, mixed line endings from a Windows
# checkout). Every recovered file is still required to match the SHA-256
# recorded by the scientific run manifest.
EXECUTION_SOURCE_ROOTS: tuple[Path, ...] = ()


def artifacts_for_campaign(campaign_root: Path) -> tuple[Artifact, ...]:
    """Rebase generated artifacts from ``results/`` to a fresh campaign."""
    campaign_root = campaign_root.resolve()
    prefixes = {
        ROOT / "results/final_article_simulations/shifted_exponential": campaign_root
        / "shifted_exponential",
        ROOT / "results/final_article_simulations/holten_h4_final": campaign_root
        / "holten_h4",
        ROOT
        / "results/final_article_simulations/ploemeur_shifted_exponential_final": campaign_root
        / "ploemeur_shifted_exponential",
        ROOT / "results/ploemeur_targeted_ig_reproduction": campaign_root
        / "ploemeur_physical_ig",
        ROOT / "results/robustness/holten_prior_dirichlet1": campaign_root
        / "holten_prior_dirichlet1",
        ROOT
        / "validation/tracerlpm/benchmark/generated/robustness-study": campaign_root
        / "tracerlpm/benchmark/generated/robustness-study",
        ROOT
        / "validation/tracerlpm/benchmark/generated/pyages_comparison": campaign_root
        / "forward",
    }
    rebased = []
    for artifact in ARTIFACTS:
        source = artifact.source
        for source_root, current_root in prefixes.items():
            try:
                source = current_root / source.relative_to(source_root)
                break
            except ValueError:
                continue
        rebased.append(
            Artifact(
                artifact.identifier,
                artifact.category,
                source,
                artifact.destination,
                artifact.description,
            )
        )
    promotion = campaign_root / "release_promotion.json"
    if promotion.is_file():
        rebased.append(
            Artifact(
                "release_promotion",
                "provenance",
                promotion,
                Path("provenance/release_promotion.json"),
                "Maintainer functional-equivalence promotion of retained results",
            )
        )
    return tuple(rebased)


def _profile_components(profile_name: str) -> tuple[str, ...]:
    payload = yaml.safe_load(PROFILE_REGISTRY.read_text(encoding="utf-8"))
    profiles = payload.get("profiles", {}) if isinstance(payload, dict) else {}
    profile = profiles.get(profile_name) if isinstance(profiles, dict) else None
    if not isinstance(profile, dict):
        raise ValueError(f"unknown article reproduction profile: {profile_name}")
    components = profile.get("components")
    if not isinstance(components, list) or not all(
        isinstance(item, str) for item in components
    ):
        raise ValueError(f"profile {profile_name!r} has no valid component list")
    return tuple(components)


def registered_artifacts_for_campaign(
    campaign_root: Path, profile_name: str
) -> tuple[Artifact, ...]:
    """Return the curated 1.1 additions declared for one campaign profile."""
    payload = yaml.safe_load(PUBLICATION_ARTIFACTS.read_text(encoding="utf-8"))
    components = payload.get("components", {}) if isinstance(payload, dict) else {}
    if not isinstance(components, dict):
        raise ValueError("invalid publication-artifact registry")
    selected = []
    for component_name in _profile_components(profile_name):
        if component_name == "article-core":
            continue
        component = components.get(component_name)
        if not isinstance(component, dict):
            raise ValueError(
                f"publication component {component_name!r} has no artifact declaration"
            )
        raw_artifacts = component.get("artifacts")
        if not isinstance(raw_artifacts, list):
            raise ValueError(f"component {component_name!r} has no artifact list")
        for raw in raw_artifacts:
            if not isinstance(raw, dict):
                raise ValueError(f"invalid artifact in component {component_name!r}")
            campaign_source = raw.get("source")
            repository_source = raw.get("repository_source")
            if bool(campaign_source) == bool(repository_source):
                raise ValueError(
                    f"artifact {raw.get('id')!r} must declare exactly one source"
                )
            source = (
                campaign_root / str(campaign_source)
                if campaign_source
                else ROOT / str(repository_source)
            )
            selected.append(
                Artifact(
                    str(raw["id"]),
                    str(raw["category"]),
                    source,
                    Path(str(raw["destination"])),
                    str(raw["description"]),
                )
            )
    return tuple(selected)


def artifacts_for_profile(
    campaign_root: Path, profile_name: str
) -> tuple[Artifact, ...]:
    """Return the artifacts required by one reproduction profile."""
    return (
        *artifacts_for_campaign(campaign_root),
        *registered_artifacts_for_campaign(campaign_root.resolve(), profile_name),
    )


def source_manifests_for_campaign(campaign_root: Path) -> dict[str, Path]:
    """Return source manifests referenced by a campaign result tree."""
    campaign_root = campaign_root.resolve()
    return {
        "shifted_exponential": campaign_root / "shifted_exponential/manifest.json",
        "holten_h4": campaign_root / "holten_h4/manifest.json",
        "ploemeur_shifted_exponential": campaign_root
        / "ploemeur_shifted_exponential/manifest.json",
        "holten_prior_dirichlet1": campaign_root
        / "holten_prior_dirichlet1/manifest.json",
    }


def _git(*args: str) -> str:
    return git_output(ROOT, *args).strip()


def _source_label(path: Path) -> str:
    try:
        return path.relative_to(ROOT).as_posix()
    except ValueError:
        return path.as_posix()


def _recover_execution_source(
    relative: Path, expected: str, git_head: str
) -> tuple[bytes, str]:
    candidates = ((ROOT, "working_tree"),) + tuple(
        (source_root, f"source_root:{index}")
        for index, source_root in enumerate(EXECUTION_SOURCE_ROOTS)
    )
    for source_root, origin in candidates:
        candidate = source_root / relative
        if candidate.is_file():
            data = candidate.read_bytes()
            if hashlib.sha256(data).hexdigest() == expected:
                return data, origin

    revision_path = relative.as_posix()
    process = subprocess.run(
        ["git", "show", f"{git_head}:{revision_path}"],
        cwd=ROOT,
        capture_output=True,
        check=True,
    )
    git_candidates = (
        (process.stdout, f"git:{git_head}"),
        (
            process.stdout.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"),
            f"git:{git_head}:crlf",
        ),
    )
    for data, origin in git_candidates:
        if hashlib.sha256(data).hexdigest() == expected:
            return data, origin
    raise RuntimeError(f"Cannot recover execution source {relative.as_posix()}")


def _execution_source_snapshots(
    staging: Path,
) -> tuple[list[dict[str, object]], dict[str, object]]:
    entries = []
    audit = {}
    for run_name, manifest_path in SOURCE_MANIFESTS.items():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        git_head = manifest["git_head"]
        run_audit = {
            "manifest": _source_label(manifest_path),
            "total": 0,
            "working_tree_matches": 0,
            "recovered_from_source_root": 0,
            "recovered_from_git_head": 0,
        }
        for raw_relative, expected in manifest.get("source_sha256", {}).items():
            relative = Path(raw_relative)
            if relative.is_absolute() or ".." in relative.parts:
                raise ValueError(f"Unsafe source path in manifest: {raw_relative}")
            try:
                data, origin = _recover_execution_source(relative, expected, git_head)
            except RuntimeError as error:
                raise RuntimeError(
                    f"Cannot recover execution source {run_name}:{raw_relative}"
                ) from error
            actual = hashlib.sha256(data).hexdigest()
            packaged = Path("provenance") / "execution_source" / run_name / relative
            destination = staging / packaged
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(data)
            run_audit["total"] += 1
            if origin == "working_tree":
                run_audit["working_tree_matches"] += 1
            elif origin.startswith("source_root:"):
                run_audit["recovered_from_source_root"] += 1
            else:
                run_audit["recovered_from_git_head"] += 1
            entries.append(
                {
                    "identifier": f"execution_source:{run_name}:{relative.as_posix()}",
                    "category": "execution_source",
                    "source": origin,
                    "destination": packaged.as_posix(),
                    "packaged_path": packaged.as_posix(),
                    "description": f"Exact execution source for {run_name}",
                    "bytes": len(data),
                    "sha256": actual,
                }
            )
        audit[run_name] = run_audit
    return entries, audit


def _true_mask(values: pd.Series) -> pd.Series:
    """Interpret missing or non-true diagnostic values as false."""
    return values.map(
        lambda value: not pd.isna(value) and str(value).strip().lower() == "true"
    )


def _column(frame: pd.DataFrame, name: str) -> pd.Series:
    """Return one unambiguous column from an article table."""
    column = frame[name]
    if not isinstance(column, pd.Series):
        raise ValueError(f"Expected exactly one {name!r} column")
    return column


def _standard_diagnostic(
    path: Path, group: str, ess_columns: tuple[str, ...]
) -> dict[str, object]:
    frame = pd.read_csv(path)
    available_ess = [column for column in ess_columns if column in frame.columns]
    if not available_ess:
        raise ValueError(
            f"No supported ESS column in {path}: expected one of {ess_columns}"
        )
    return {
        "groups": scalar_int(frame[group].nunique()),
        "max_split_rhat": scalar_float(frame["split_rhat"].max()),
        "min_ess": scalar_float(frame[available_ess].min(axis=1).min()),
        "all_converged": bool(_true_mask(_column(frame, "converged")).all()),
    }


def _artifact_source(identifier: str) -> Path:
    for artifact in ARTIFACTS:
        if artifact.identifier == identifier:
            return artifact.source
    raise KeyError(f"Unknown article artifact: {identifier}")


def scientific_summary() -> dict[str, object]:
    """Build the compact scientific summary shipped in the article package."""
    ig_rows = []
    for artifact in ARTIFACTS:
        if artifact.identifier.startswith("ig_") and artifact.identifier.endswith(
            "convergence"
        ):
            frame = pd.read_csv(artifact.source)
            ig_rows.append(frame)
    ig = pd.concat(ig_rows, ignore_index=True)
    tracerlpm = pd.read_csv(_artifact_source("table3_cases"))
    forward = require_mapping(
        json.loads(_artifact_source("forward_summary").read_text(encoding="utf-8")),
        "forward summary",
    )
    return {
        "thresholds": {"split_rhat_lt": 1.01, "ess_gte": 300.0},
        "pyages_tracerlpm": {
            "paired_cases": int(len(tracerlpm)),
            "pyages_successful": int(
                _true_mask(_column(tracerlpm, "pyages_success")).sum()
            ),
            "tracerlpm_successful": int(
                _true_mask(_column(tracerlpm, "tracerlpm_success")).sum()
            ),
        },
        "forward_verification": {
            "case_count": integer_field(forward, "case_count"),
            "status": forward["status"],
        },
        "shifted_exponential": _standard_diagnostic(
            _artifact_source("shifted_convergence"),
            "case",
            ("bulk_ess", "tail_ess", "ess_sum_chains"),
        ),
        "holten_h4": _standard_diagnostic(
            _artifact_source("holten_convergence"),
            "well",
            ("bulk_ess", "tail_ess", "ess_sum_chains"),
        ),
        "holten_prior_dirichlet1": _standard_diagnostic(
            _artifact_source("holten_prior_convergence"),
            "well",
            ("bulk_ess", "tail_ess", "ess_sum_chains"),
        ),
        "ploemeur_shifted_exponential": _standard_diagnostic(
            _artifact_source("ploemeur_shifted_convergence"),
            "case",
            ("bulk_ess", "tail_ess", "ESS"),
        ),
        "ploemeur_physical_ig": {
            "posterior_sets": len(ig_rows),
            "max_split_rhat": scalar_float(ig["split_rhat"].max()),
            "min_bulk_ess": scalar_float(ig["bulk_ess"].min()),
            "min_tail_ess": scalar_float(ig["tail_ess"].min()),
            "all_converged": bool(
                (ig["split_rhat"] < 1.01).all()
                and (ig["bulk_ess"] >= 300.0).all()
                and (ig["tail_ess"] >= 300.0).all()
            ),
            "stabilized_campaign_converged": bool(
                (ig["split_rhat"] < 1.01).all()
                and (ig["bulk_ess"] >= 300.0).all()
                and (ig["tail_ess"] >= 300.0).all()
            ),
        },
    }


def _readme(
    summary: dict[str, object],
    *,
    profile_name: str = "core-1.0.2",
    components: tuple[str, ...] = ("article-core",),
) -> str:
    shifted = mapping_field(summary, "shifted_exponential")
    tracerlpm = mapping_field(summary, "pyages_tracerlpm")
    forward = mapping_field(summary, "forward_verification")
    holten = mapping_field(summary, "holten_h4")
    holten_prior = mapping_field(summary, "holten_prior_dirichlet1")
    ploemeur = mapping_field(summary, "ploemeur_shifted_exponential")
    ig = mapping_field(summary, "ploemeur_physical_ig")
    ig_campaign_converged = ig["stabilized_campaign_converged"]
    profile_note = (
        "\n## Extensions du profil 1.1\n\n"
        "Le paquet inclut aussi les analyses reviewer L1/L2, géométrie et "
        "discrétisation, la sensibilité Ploemeur, les quatre contrats "
        "sémantiques de la campagne USGS portable et la validation par "
        "taille/SHA-256 de la preuve DREAM conservée hors de Git. Les chaînes "
        "USGS retenues restent dans l'archive scientifique complète.\n"
        if profile_name == "publication-1.1"
        else ""
    )
    return f"""# PyAges — paquet de résultats pour l'article

Ce dossier est le point d'entrée des résultats et sensibilités de l'article.
Il contient les fichiers prêts à insérer, les tableaux sources, les diagnostics
qui soutiennent les affirmations et la provenance exacte de chaque fichier. La
sensibilité Holten au prior Dirichlet est incluse comme analyse distincte et ne
remplace pas la campagne Holten canonique.

Profil : `{profile_name}`. Composants : `{", ".join(components)}`.
{profile_note}

## Carte d'insertion

| Élément | Fichier principal | Source quantitative |
| --- | --- | --- |
| Figure 1 | `figures/figure1_pyages_architecture.pdf` | conceptual workflow, no simulation |
| Table 3 | `tables/table3_pyages_tracerlpm_cases.csv` | `tables/table3_pyages_tracerlpm_summary.json` |
| Table 4 | `tables/table4.md` | `tables/table4.csv` |
| Figure 2 | `figures/figure2_shifted_exponential.pdf` | `supporting_data/figure2_objective_grid.csv` |
| Figure 3 | `figures/figure3_holten_h4.pdf` | `tables/holten_visser_vs_pyages.csv` |
| Figure 4 | `figures/figure4_ploemeur_shifted_exponential.pdf` | `supporting_data/figure4_prediction_intervals.csv` |
| Figure C1 | `figures/figureC1_holten_prior_sensitivity.pdf` | `tables/holten_prior_robustness_fractions.csv` |

La Figure 1 est conceptuelle et ne dépend pas des simulations finales; son SVG
versionné est néanmoins inclus pour que le jeu des figures soit complet.

## Statut scientifique encapsulé

- Forward indépendant : {forward["case_count"]} cas, statut `{forward["status"]}`.
- PyAges–TracerLPM : {tracerlpm["paired_cases"]} cas appariés,
  {tracerlpm["pyages_successful"]} succès PyAges et
  {tracerlpm["tracerlpm_successful"]} succès TracerLPM.
- Shifted exponential : {shifted["groups"]}/19 cas, split-Rhat maximal
  `{shifted["max_split_rhat"]:.5f}`, ESS minimal `{shifted["min_ess"]:.1f}`.
- Holten H4 : {holten["groups"]}/7 puits, split-Rhat maximal
  `{holten["max_split_rhat"]:.5f}`, ESS minimal `{holten["min_ess"]:.1f}`.
- Sensibilité Holten Dirichlet(1,1,1,1) : {holten_prior["groups"]}/7 puits,
  split-Rhat maximal `{holten_prior["max_split_rhat"]:.5f}`, ESS minimal
  `{holten_prior["min_ess"]:.1f}`; analyse distincte des résultats canoniques.
- Ploemeur shifted exponential : {ploemeur["groups"]}/4 calibrations,
  split-Rhat maximal `{ploemeur["max_split_rhat"]:.5f}`, ESS minimal
  `{ploemeur["min_ess"]:.1f}`.
- Ploemeur IG physique : {ig["posterior_sets"]}/6 ensembles, split-Rhat maximal
  `{ig["max_split_rhat"]:.5f}`, ESS bulk/tail minimaux
  `{ig["min_bulk_ess"]:.1f}/{ig["min_tail_ess"]:.1f}`; campagne stabilisée
  convergée : `{ig_campaign_converged}`.

## Organisation

- `figures/` : formats d'insertion et aperçus ;
- `tables/` : valeurs finales citées dans le texte ;
- `reports/` : interprétation scientifique détaillée ;
- `diagnostics/` : convergence, résidus, pairing et équivalence IG ;
- `supporting_data/` : données effectivement tracées dans les figures ;
- `provenance/` : manifests sources, code de génération et environnement.

Les chaînes MCMC brutes ne sont pas dupliquées dans ce paquet éditorial. Elles
restent dans les dossiers de la campagne et sont incluses dans l'archive GMD du
noyau stabilisé construite par `scripts.release.build_reproduction_archive`. Les résumés,
diagnostics et données tracées nécessaires à l'audit sont inclus ici.

Les sources exactes enregistrées par chaque manifest d'exécution sont copiées
dans `provenance/execution_source/`. Si le fichier de travail a évolué après un
calcul, sa version exacte est récupérée depuis le commit consigné puis vérifiée
contre le SHA-256 historique; aucune provenance n'est réécrite rétroactivement.

## Vérification

`provenance/article_package_manifest.json` décrit chaque artefact et son SHA-256.
`CHECKSUMS.sha256` permet une vérification indépendante. Pour contrôler ce
paquet depuis la racine du dépôt :

```powershell
python -m scripts.release.build_article_package --validate-only <article-package>
```
"""


def _validated_artifacts(artifacts: Iterable[Artifact]) -> tuple[Artifact, ...]:
    result = tuple(artifacts)
    identifiers = [item.identifier for item in result]
    destinations = [item.destination.as_posix() for item in result]
    if len(identifiers) != len(set(identifiers)):
        raise ValueError("Artifact identifiers must be unique")
    if len(destinations) != len(set(destinations)):
        raise ValueError("Artifact destinations must be unique")
    for artifact in result:
        if not artifact.source.is_file():
            raise FileNotFoundError(artifact.source)
        if artifact.destination.is_absolute() or ".." in artifact.destination.parts:
            raise ValueError(f"Unsafe package destination: {artifact.destination}")
    return result


def validate_package(output: Path) -> dict[str, object]:
    """Validate a built article package and return its manifest."""
    output = output.resolve()
    manifest_path = output / "provenance" / "article_package_manifest.json"
    payload = require_mapping(
        json.loads(manifest_path.read_text(encoding="utf-8")),
        "article package manifest",
    )
    failures = []
    for raw_artifact in list_field(payload, "artifacts"):
        artifact = require_mapping(raw_artifact, "article package artifact")
        packaged_path = string_field(artifact, "packaged_path")
        path = output / packaged_path
        if not path.is_file():
            failures.append(f"missing: {packaged_path}")
        elif sha256(path) != artifact["sha256"]:
            failures.append(f"hash: {packaged_path}")
        elif path.stat().st_size != artifact["bytes"]:
            failures.append(f"size: {packaged_path}")
    if failures:
        raise RuntimeError("Invalid article package: " + ", ".join(failures))
    return payload


def build_package(
    output: Path = DEFAULT_OUTPUT,
    artifacts: Iterable[Artifact] = ARTIFACTS,
    *,
    profile_name: str = "core-1.0.2",
    identity: str = "release-candidate",
) -> Path:
    """Build a validated article package from qualified campaign evidence."""
    if identity not in IDENTITIES:
        raise ValueError(f"unsupported candidate identity: {identity}")
    output = output.resolve()
    if output.exists():
        raise FileExistsError(f"Refusing to replace existing package: {output}")
    output.parent.mkdir(parents=True, exist_ok=True)
    inventory = _validated_artifacts(artifacts)
    staging = Path(
        tempfile.mkdtemp(prefix=f".{output.name}.staging-", dir=output.parent)
    )
    try:
        entries = []
        for artifact in inventory:
            destination = staging / artifact.destination
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(artifact.source, destination)
            entries.append(
                {
                    **asdict(artifact),
                    "source": _source_label(artifact.source),
                    "destination": artifact.destination.as_posix(),
                    "packaged_path": artifact.destination.as_posix(),
                    "bytes": destination.stat().st_size,
                    "sha256": sha256(destination),
                }
            )
        execution_entries, source_audit = _execution_source_snapshots(staging)
        entries.extend(execution_entries)
        summary = scientific_summary()
        readme = staging / "README.md"
        components = _profile_components(profile_name)
        readme.write_text(
            _readme(summary, profile_name=profile_name, components=components),
            encoding="utf-8",
            newline="\n",
        )
        manifest = {
            "schema_version": 1,
            "created_at": datetime.now(ZoneInfo("Europe/Paris")).isoformat(),
            "git_head": _git("rev-parse", "HEAD"),
            "git_tags_at_head": [
                tag for tag in _git("tag", "--points-at", "HEAD").splitlines() if tag
            ],
            "git_dirty": bool(_git("status", "--short")),
            "release_tag": None if identity == "pretag-candidate" else __version__,
            "pyages_version": __version__,
            "profile": profile_name,
            "identity": identity,
            "target_release": str(
                yaml.safe_load(PROFILE_REGISTRY.read_text(encoding="utf-8"))[
                    "profiles"
                ][profile_name]["target_release"]
            ),
            "publishable": identity == "final-release",
            "components": list(components),
            "scope": (
                "Complete publication-1.1 article and reviewer evidence, including "
                "portable USGS contracts and the external DREAM validation record"
                if profile_name == "publication-1.1"
                else "Publication-facing Tables 3–4, Figures 1–4 and Figure C1 "
                "prior-sensitivity evidence with audit support"
            ),
            "raw_mcmc_chains_included": False,
            "scientific_summary": summary,
            "execution_source_audit": source_audit,
            "artifacts": entries,
        }
        manifest_path = staging / "provenance" / "article_package_manifest.json"
        manifest_path.parent.mkdir(parents=True, exist_ok=True)
        manifest_path.write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
            newline="\n",
        )
        checksum_paths = [readme, manifest_path]
        checksum_paths.extend(staging / item["packaged_path"] for item in entries)
        checksums = "\n".join(
            f"{sha256(path)}  {path.relative_to(staging).as_posix()}"
            for path in sorted(checksum_paths)
        )
        (staging / "CHECKSUMS.sha256").write_text(
            checksums + "\n", encoding="ascii", newline="\n"
        )
        validate_package(staging)
        staging.rename(output)
    except Exception:
        shutil.rmtree(staging, ignore_errors=True)
        raise
    return output


def replace_package(
    output: Path = DEFAULT_OUTPUT,
    artifacts: Iterable[Artifact] = ARTIFACTS,
    *,
    profile_name: str = "core-1.0.2",
    identity: str = "release-candidate",
) -> Path:
    """Transactionally replace a package that already passes validation."""
    output = output.resolve()
    if not output.exists():
        return build_package(
            output,
            artifacts,
            profile_name=profile_name,
            identity=identity,
        )
    validate_package(output)
    backup = output.with_name(f".{output.name}.backup-{os.getpid()}")
    if backup.exists():
        raise FileExistsError(f"Refusing to replace existing backup: {backup}")
    output.rename(backup)
    try:
        rebuilt = build_package(
            output,
            artifacts,
            profile_name=profile_name,
            identity=identity,
        )
    except Exception:
        if output.exists():
            shutil.rmtree(output, ignore_errors=True)
        backup.rename(output)
        raise
    shutil.rmtree(backup)
    return rebuilt


def main() -> int:
    """Build, replace, or validate an article package from CLI options."""
    global ARTIFACTS, EXECUTION_SOURCE_ROOTS, SOURCE_MANIFESTS
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument(
        "--campaign-root",
        type=Path,
        help="fresh campaign root containing all newly generated results",
    )
    parser.add_argument("--profile", default="core-1.0.2")
    parser.add_argument("--identity", choices=IDENTITIES, default="release-candidate")
    parser.add_argument(
        "--execution-source-root",
        type=Path,
        action="append",
        default=[],
        help=(
            "worktree searched for byte-exact sources recorded by run manifests; "
            "may be repeated"
        ),
    )
    parser.add_argument("--validate-only", type=Path)
    parser.add_argument("--replace", action="store_true")
    parser.add_argument(
        "--reuse-valid",
        action="store_true",
        help="accept an existing package only after full hash validation",
    )
    args = parser.parse_args()
    EXECUTION_SOURCE_ROOTS = tuple(
        path.resolve() for path in args.execution_source_root
    )
    if args.campaign_root is not None:
        ARTIFACTS = artifacts_for_profile(args.campaign_root, args.profile)
        SOURCE_MANIFESTS = source_manifests_for_campaign(args.campaign_root)
    if args.validate_only is not None:
        payload = validate_package(args.validate_only)
        print(f"Validated {len(list_field(payload, 'artifacts'))} packaged artifacts")
        return 0
    if args.reuse_valid and args.output.exists():
        payload = validate_package(args.output)
        print(
            f"Reused valid package with {len(list_field(payload, 'artifacts'))} artifacts"
        )
        return 0
    if args.profile == "core-1.0.2" and args.identity == "release-candidate":
        output = (
            replace_package(args.output, ARTIFACTS)
            if args.replace
            else build_package(args.output, ARTIFACTS)
        )
    else:
        output = (
            replace_package(
                args.output,
                ARTIFACTS,
                profile_name=args.profile,
                identity=args.identity,
            )
            if args.replace
            else build_package(
                args.output,
                ARTIFACTS,
                profile_name=args.profile,
                identity=args.identity,
            )
        )
    payload = validate_package(output)
    print(
        f"Built {output} with {len(list_field(payload, 'artifacts'))} verified artifacts"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
