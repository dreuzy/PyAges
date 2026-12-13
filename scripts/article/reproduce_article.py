# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Orchestrate a traceable reproduction of the manuscript calculations.

The profile registry defines which hydrological experiments belong to a
campaign.  This module checks the source tree, Python environment and external
evidence, then runs each experiment in its own output subtree.  It coordinates
the calculations but contains no groundwater-age model itself.
"""

from __future__ import annotations

import argparse
import importlib.metadata
import json
import os
import platform
import shutil
import site
import subprocess
import sys
import time
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import yaml
from packaging.version import Version

from pyages import __version__
from scripts.common.io import write_json_atomic
from scripts.common.provenance import git_output
from scripts.common.provenance import sha256_file as _sha256
from scripts.common.structured_data import mapping_field

ROOT = Path(__file__).resolve().parents[2]
RELEASE_VERSION = __version__
RELEASE_TAG = RELEASE_VERSION
TARGET_RELEASE = "1.1.0"
CAMPAIGN_SCHEMA_VERSION = 2
DIAGNOSTIC_CONTRACT = (
    "pyages.calibration.methods.mh.diagnostics:"
    "rank_normalized_folded_rhat_bulk_tail_ess:v1"
)
PLOEMEUR_IG_OVERRIDE_VARIABLES = (
    "PYAGES_PLOEMEUR_IG_PILOT_STEPS",
    "PYAGES_PLOEMEUR_IG_PRODUCTION_STEPS",
    "PYAGES_PLOEMEUR_IG_WARMUP_STEPS",
    "PYAGES_PLOEMEUR_IG_AUTO_EXTENSION_STEPS",
    "PYAGES_PLOEMEUR_IG_MAX_AUTO_EXTENSIONS",
)
REPRODUCTION_ENVIRONMENT = ROOT / "install/environment.yml"
PROFILE_REGISTRY = ROOT / "article/reproduction_profiles.yaml"
PUBLICATION_ARTIFACTS = ROOT / "article/publication_artifacts.yaml"
EXTERNAL_EVIDENCE = ROOT / "article/external_evidence.yaml"
IDENTITIES = ("pretag-candidate", "release-candidate", "final-release")


@dataclass(frozen=True)
class Stage:
    """One restartable campaign step and the files that prove its completion."""

    name: str
    command: tuple[str, ...]
    expected: tuple[Path, ...]
    component: str = "article-core"
    forbidden_environment: tuple[str, ...] = ()


def _profile_registry() -> dict[str, object]:
    payload = yaml.safe_load(PROFILE_REGISTRY.read_text(encoding="utf-8"))
    if not isinstance(payload, dict) or payload.get("schema_version") != 1:
        raise ValueError("unsupported article reproduction-profile registry")
    return payload


def _profile(name: str) -> dict[str, object]:
    payload = _profile_registry()
    profiles = mapping_field(payload, "profiles")
    if name not in profiles:
        raise ValueError(f"unknown article reproduction profile: {name}")
    profile = profiles[name]
    if not isinstance(profile, dict):
        raise ValueError(f"invalid article reproduction profile: {name}")
    return profile


def _profile_names() -> tuple[str, ...]:
    return tuple(mapping_field(_profile_registry(), "profiles"))


def _profile_stages(name: str) -> tuple[str, ...]:
    stages = _profile(name).get("stages")
    if not isinstance(stages, list) or not all(
        isinstance(item, str) for item in stages
    ):
        raise ValueError(f"profile {name!r} has no valid stage list")
    return tuple(stages)


def _now() -> str:
    return datetime.now(ZoneInfo("Europe/Paris")).isoformat()


def _git(*args: str) -> str:
    return git_output(ROOT, *args).strip()


def _outside_repository(path: Path) -> bool:
    try:
        path.resolve().relative_to(ROOT.resolve())
    except ValueError:
        return True
    return False


def _stage_map(
    output: Path,
    workers: int,
    tracer_config: Path,
    allow_dirty: bool,
    expected_tag: str | None = None,
    allow_untagged: bool = False,
    profile: str = "core-1.0.2",
    identity: str = "release-candidate",
    dream_archive: Path | None = None,
):
    """Bind profile stages to commands and their minimum evidence files.

    The returned graph separates numerical experiments (forward calculations
    and posterior sampling) from post-processing, packaging, and validation.
    """
    selected_profile = _profile(profile)
    if expected_tag is None:
        expected_tag = str(selected_profile.get("source_version", RELEASE_TAG))
    target_release = str(selected_profile.get("target_release", TARGET_RELEASE))
    python = sys.executable
    archive = output.with_name(f"{output.name}-gmd-archive")
    shifted_summary = (
        output / "ploemeur_shifted_exponential/ploemeur_shiftedexp_final_summary.csv"
    )
    dirty_flag = ("--allow-dirty",) if allow_dirty else ()
    untagged_flag = ("--allow-untagged",) if allow_untagged else ()
    dream_archive_flag = (
        ("--archive", str(dream_archive)) if dream_archive is not None else ()
    )
    return {
        "forward": Stage(
            "forward",
            (
                python,
                "-m",
                "validation.tracerlpm.benchmark.scripts.compare_pyages",
                "--output",
                str(output / "forward"),
                "--config",
                str(ROOT / "validation/tracerlpm/benchmark/configs/campaign.yaml"),
            ),
            (output / "forward/summary.json", output / "forward/case_results.csv"),
        ),
        "tracerlpm_smoke": Stage(
            "tracerlpm_smoke",
            (
                python,
                "-m",
                "scripts.article.smoke_tracerlpm_runtime",
                "--output",
                str(output / "tracerlpm_smoke"),
                "--config",
                str(tracer_config),
            ),
            (output / "tracerlpm_smoke/smoke_contract.json",),
            "tracerlpm-runtime",
        ),
        "tracerlpm": Stage(
            "tracerlpm",
            (
                python,
                "-m",
                "scripts.article.run_tracerlpm_article_campaign",
                "--output",
                str(output / "tracerlpm"),
                "--config",
                str(tracer_config),
                "--workers",
                str(workers),
            ),
            (
                output / "tracerlpm/benchmark/generated/robustness-study/summary.json",
                output / "tracerlpm/manifest.json",
            ),
        ),
        "objective_l1": Stage(
            "objective_l1",
            (
                python,
                "-m",
                "validation.tracerlpm.benchmark.scripts.run_objective_benchmark",
                "--objective",
                "relative_l1",
                "--observations",
                str(output / "tracerlpm/benchmark/observations"),
                "--results",
                str(output / "reviewer/objective/relative_l1"),
                "--workers",
                str(workers),
            ),
            (output / "reviewer/objective/relative_l1/campaign-manifest.json",),
            "objective-l1-l2",
        ),
        "objective_l2": Stage(
            "objective_l2",
            (
                python,
                "-m",
                "validation.tracerlpm.benchmark.scripts.run_objective_benchmark",
                "--objective",
                "relative_l2",
                "--observations",
                str(output / "tracerlpm/benchmark/observations"),
                "--results",
                str(output / "reviewer/objective/relative_l2"),
                "--workers",
                str(workers),
            ),
            (output / "reviewer/objective/relative_l2/campaign-manifest.json",),
            "objective-l1-l2",
        ),
        "objective_pairing": Stage(
            "objective_pairing",
            (
                python,
                "-m",
                "validation.tracerlpm.benchmark.scripts.summarize_paired_objectives",
                "--relative-l1",
                str(output / "reviewer/objective/relative_l1"),
                "--relative-l2",
                str(output / "reviewer/objective/relative_l2"),
                "--output",
                str(output / "reviewer/objective/paired"),
            ),
            (
                output / "reviewer/objective/paired/results-paired.csv",
                output / "reviewer/objective/paired/campaign-manifest.json",
            ),
            "objective-l1-l2",
        ),
        "objective_analysis": Stage(
            "objective_analysis",
            (
                python,
                "-m",
                "validation.tracerlpm.benchmark.scripts.analyze_objective_campaign",
                "--paired",
                str(output / "reviewer/objective/paired/results-paired.csv"),
                "--historical",
                str(
                    output
                    / "tracerlpm/benchmark/generated/robustness-study/results.csv"
                ),
                "--output",
                str(output / "reviewer/objective/analysis/tables"),
                "--figures",
                str(output / "reviewer/objective/analysis/figures"),
            ),
            (
                output / "reviewer/objective/analysis/tables/scientific-summary.json",
                output / "reviewer/objective/analysis/tables/analysis-report.md",
            ),
            "objective-l1-l2",
        ),
        "shifted_exponential": Stage(
            "shifted_exponential",
            (
                python,
                "-m",
                "scripts.article.run_final_shifted_exponential",
                "all",
                "--output",
                str(output / "shifted_exponential"),
                "--workers",
                str(workers),
            ),
            (output / "shifted_exponential/manifest.json",),
        ),
        "shifted_geometry": Stage(
            "shifted_geometry",
            (
                python,
                "-m",
                "scripts.article.postprocess_shifted_exponential_geometry",
                "--canonical",
                str(output / "shifted_exponential"),
                "--output",
                str(output / "reviewer/shifted_geometry"),
            ),
            (
                output / "reviewer/shifted_geometry/manifest.json",
                output / "reviewer/shifted_geometry/summary.json",
            ),
            "shifted-geometry",
        ),
        "shifted_discretization": Stage(
            "shifted_discretization",
            (
                python,
                "-m",
                "scripts.qualification.benchmark_shifted_exponential_discretization",
                "--output",
                str(output / "reviewer/shifted_discretization"),
            ),
            (
                output / "reviewer/shifted_discretization/manifest.json",
                output / "reviewer/shifted_discretization/summary.json",
                output / "reviewer/shifted_discretization/REPORT.md",
            ),
            "shifted-discretization",
        ),
        "holten_h4": Stage(
            "holten_h4",
            (
                python,
                "-m",
                "scripts.article.run_final_holten_h4",
                "all",
                "--output",
                str(output / "holten_h4"),
            ),
            (output / "holten_h4/manifest.json",),
        ),
        "holten_prior": Stage(
            "holten_prior",
            (
                python,
                "-m",
                "scripts.article.run_holten_prior_robustness",
                "--output",
                str(output / "holten_prior_dirichlet1"),
                "--canonical-holten",
                str(output / "holten_h4"),
            ),
            (
                output / "holten_prior_dirichlet1/manifest.json",
                output
                / "holten_prior_dirichlet1/figureC1_holten_prior_sensitivity.pdf",
                output
                / "holten_prior_dirichlet1/figureC1_holten_prior_sensitivity.png",
            ),
        ),
        "ploemeur_shifted": Stage(
            "ploemeur_shifted",
            (
                python,
                "-m",
                "scripts.article.run_ploemeur_shifted_exponential_final",
                "all",
                "--output",
                str(output / "ploemeur_shifted_exponential"),
                "--workers",
                str(workers),
            ),
            (output / "ploemeur_shifted_exponential/manifest.json", shifted_summary),
        ),
        "ploemeur_ig": Stage(
            "ploemeur_ig",
            (
                python,
                "-m",
                "scripts.article.run_ploemeur_targeted_ig_reproduction",
                "--stage",
                "resume",
                "--output",
                str(output / "ploemeur_physical_ig"),
                "--shifted-summary",
                str(shifted_summary),
            ),
            (output / "ploemeur_physical_ig/manifest.json",),
            forbidden_environment=PLOEMEUR_IG_OVERRIDE_VARIABLES,
        ),
        "ploemeur_uncertainty": Stage(
            "ploemeur_uncertainty",
            (
                python,
                "-m",
                "scripts.article.run_ploemeur_uncertainty_sensitivity",
                "all",
                "--output",
                str(output / "reviewer/ploemeur_uncertainty"),
                "--canonical-20",
                str(output / "ploemeur_shifted_exponential"),
                "--workers",
                str(workers),
            ),
            (
                output
                / "reviewer/ploemeur_uncertainty/manifests/campaign_manifest.json",
                output
                / "reviewer/ploemeur_uncertainty/tables/rc1_m6_all_ensembles.csv",
            ),
            "ploemeur-uncertainty",
        ),
        "usgs_prepare": Stage(
            "usgs_prepare",
            (
                python,
                "-m",
                "scripts.article.usgs",
                "prepare",
                "--campaign",
                str(output / "usgs"),
            ),
            (output / "usgs/prepared_inputs_manifest.json",),
            "usgs-selected",
        ),
        "usgs_run": Stage(
            "usgs_run",
            (
                python,
                "-m",
                "scripts.article.usgs",
                "run",
                "--campaign",
                str(output / "usgs"),
                "--workers",
                str(workers),
            ),
            (output / "usgs/run_contract.json",),
            "usgs-selected",
        ),
        "usgs_assemble": Stage(
            "usgs_assemble",
            (
                python,
                "-m",
                "scripts.article.usgs",
                "assemble",
                "--campaign",
                str(output / "usgs"),
            ),
            (output / "usgs/assembled/assembly_contract.json",),
            "usgs-selected",
        ),
        "usgs_validate": Stage(
            "usgs_validate",
            (
                python,
                "-m",
                "scripts.article.usgs",
                "validate",
                "--campaign",
                str(output / "usgs"),
                "--level",
                "publication",
            ),
            (output / "usgs/validation/validation_contract.json",),
            "usgs-selected",
        ),
        "usgs_article_validate": Stage(
            "usgs_article_validate",
            (
                python,
                "-m",
                "scripts.article.usgs.validate_article_evidence",
                "--catalog-root",
                str(ROOT / "docs/studies/usgs-tracerlpm"),
                "--output",
                str(output / "usgs/article_evidence/article_evidence_contract.json"),
            ),
            (output / "usgs/article_evidence/article_evidence_contract.json",),
            "usgs-article-evidence",
        ),
        "dream_validate": Stage(
            "dream_validate",
            (
                python,
                "-m",
                "scripts.release.validate_external_evidence",
                "--registry",
                str(EXTERNAL_EVIDENCE),
                "--evidence-id",
                "dreamzs-mh-rc1-m2",
                *dream_archive_flag,
                "--identity",
                identity,
                "--output",
                str(output / "external_evidence/dream-validation.json"),
            ),
            (output / "external_evidence/dream-validation.json",),
            "dream-external",
        ),
        "package": Stage(
            "package",
            (
                python,
                "-m",
                "scripts.release.build_article_package",
                "--campaign-root",
                str(output),
                "--profile",
                profile,
                "--identity",
                identity,
                "--output",
                str(output / "article_package"),
                "--replace",
            ),
            (output / "article_package/provenance/article_package_manifest.json",),
        ),
        "archive": Stage(
            "archive",
            (
                python,
                "-m",
                "scripts.release.build_reproduction_archive",
                "--campaign",
                str(output),
                "--output",
                str(archive),
                "--reuse-valid",
                "--expected-tag",
                expected_tag,
                "--profile",
                profile,
                "--identity",
                identity,
                "--target-release",
                target_release,
                *dirty_flag,
                *untagged_flag,
            ),
            (archive / "ARCHIVE_MANIFEST.json", archive / "CHECKSUMS.sha256"),
        ),
    }


def _required_inputs() -> tuple[Path, ...]:
    return (
        ROOT / "pyproject.toml",
        ROOT / "article/cases.yaml",
        PROFILE_REGISTRY,
        PUBLICATION_ARTIFACTS,
        EXTERNAL_EVIDENCE,
        ROOT / "validation/tracerlpm/benchmark/references/forward_reference.csv",
        ROOT / "validation/tracerlpm/benchmark/configs/robustness-width-noise.yaml",
        ROOT / "validation/tracerlpm/benchmark/configs/robustness-age-noise.yaml",
        ROOT / "sites/ploemeur/data/brut/chronique CFC pptv_080125.xlsx",
        ROOT / "sites/ploemeur/data/ori/ori_ploemeur_F09_2005_2024.txt",
        ROOT / "sites/ploemeur/data/ori/ori_ploemeur_F11_2004_2024.txt",
        ROOT / "examples/natural/holten/holten.yaml",
    )


def _check_tracer_config(path: Path) -> list[str]:
    errors = []
    if not path.is_file():
        return [f"missing TracerLPM local config: {path}"]
    payload = yaml.safe_load(path.read_text(encoding="utf-8"))
    for key, hash_key in (
        ("workbook_path", "workbook_sha256"),
        ("xll_path", "xll_sha256"),
    ):
        target = Path(payload[key])
        if not target.is_file():
            errors.append(f"missing {key}: {target}")
        elif _sha256(target).upper() != str(payload[hash_key]).upper():
            errors.append(f"SHA-256 mismatch for {key}: {target}")
    mapping = Path(payload["workbook_map_path"])
    if not mapping.is_file():
        errors.append(f"missing workbook_map_path: {mapping}")
    runner = (
        ROOT
        / "validation/tracerlpm/src/TracerLpmRunner/bin/x64/Release/net8.0-windows/TracerLpmRunner.exe"
    )
    if not runner.is_file() and shutil.which("dotnet") is None:
        errors.append("neither a built TracerLPM runner nor dotnet is available")
    return errors


def _check_external_evidence(
    archive: Path | None, *, identity: str
) -> tuple[dict[str, object], list[str]]:
    """Validate required external evidence before a long campaign starts."""
    from scripts.release.validate_external_evidence import validate

    report = validate(
        EXTERNAL_EVIDENCE,
        "dreamzs-mh-rc1-m2",
        archive,
        identity=identity,
    )
    raw_errors = report.get("errors")
    if not isinstance(raw_errors, list):
        raise ValueError("external-evidence validator returned invalid errors")
    errors = [
        f"DREAM external evidence: {message}"
        for message in raw_errors
        if isinstance(message, str)
    ]
    return report, errors


def _check_release_identity(  # noqa: C901
    expected_tag: str,
    allow_untagged: bool,
    *,
    profile_name: str = "core-1.0.2",
    identity: str = "release-candidate",
) -> list[str]:
    errors = []
    profile = _profile(profile_name)
    target_release = str(profile.get("target_release", TARGET_RELEASE))
    current = Version(__version__)
    if profile_name == "core-1.0.2":
        expected_source = Version(str(profile["source_version"]))
        if current != expected_source:
            errors.append(
                f"profile {profile_name} requires PyAges {expected_source}, "
                f"source reports {__version__}"
            )
    elif identity in {"pretag-candidate", "release-candidate"}:
        if current.base_version != target_release or not current.is_prerelease:
            errors.append(
                f"{identity} requires a {target_release} prerelease version, "
                f"source reports {__version__}"
            )
    elif identity == "final-release":
        if current != Version(target_release):
            errors.append(
                f"final-release requires PyAges {target_release}, source reports "
                f"{__version__}"
            )
    else:
        errors.append(f"unknown candidate identity: {identity}")
    try:
        installed = importlib.metadata.version("pyages")
    except importlib.metadata.PackageNotFoundError:
        errors.append(
            "PyAges is not installed; run `python -m pip install --no-deps -e .`"
        )
    else:
        if Version(installed) != Version(__version__):
            errors.append(
                "installed PyAges version does not match the source tree: "
                f"installed={installed}, source={__version__}; reinstall with "
                "`python -m pip install --no-deps -e .`"
            )

    tags = {tag for tag in _git("tag", "--points-at", "HEAD").splitlines() if tag}
    tag_required = identity != "pretag-candidate" and not allow_untagged
    if expected_tag not in tags and tag_required:
        errors.append(
            f"release tag {expected_tag!r} does not point at HEAD; tag the exact "
            "reviewed commit or use --allow-untagged for development checks only"
        )
    elif (
        expected_tag in tags
        and _git("cat-file", "-t", f"refs/tags/{expected_tag}") != "tag"
    ):
        errors.append(
            f"release tag {expected_tag!r} must be annotated, not lightweight"
        )
    return errors


def _check_reproduction_environment() -> tuple[dict[str, str], list[str]]:
    """Check the direct versions recorded for the article campaign."""
    payload = yaml.safe_load(REPRODUCTION_ENVIRONMENT.read_text(encoding="utf-8"))
    observed = {
        "python": platform.python_version(),
        "executable": sys.executable,
    }
    errors = []
    observed["user_site_enabled"] = str(bool(site.ENABLE_USER_SITE)).lower()
    if site.ENABLE_USER_SITE:
        errors.append(
            "Python user-site packages are enabled; set PYTHONNOUSERSITE=1 "
            "before launching the article campaign"
        )
    for raw in payload["dependencies"]:
        if not isinstance(raw, str) or "=" not in raw:
            continue
        name, expected = raw.split("=", 1)
        normalized = name.strip().lower()
        expected = expected.strip()
        if normalized == "python":
            actual = platform.python_version()
            observed[normalized] = actual
            if not actual.startswith(f"{expected}.") and actual != expected:
                errors.append(
                    f"article environment requires Python {expected}.x, found {actual}"
                )
            continue
        try:
            actual = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            errors.append(f"missing article-environment dependency: {name}=={expected}")
            continue
        observed[normalized] = actual
        if Version(actual) != Version(expected):
            errors.append(
                f"article environment mismatch for {name}: expected {expected}, "
                f"found {actual}"
            )
    return observed, errors


def _check_parameter_overrides(
    stages: dict[str, Stage], selected: tuple[str, ...]
) -> list[str]:
    """Reject ambient variables that would alter a registered article protocol."""
    errors: list[str] = []
    for stage_name in selected:
        for variable in stages[stage_name].forbidden_environment:
            if variable in os.environ:
                errors.append(
                    f"stage {stage_name} forbids ambient parameter override "
                    f"{variable}; remove it before running the article campaign"
                )
    return errors


def _check_stage_entrypoints(
    stages: dict[str, Stage], selected: tuple[str, ...]
) -> tuple[dict[str, str], list[str]]:
    """Import selected Python entry points in one isolated subprocess."""
    modules: dict[str, str] = {}
    errors: list[str] = []
    for name in selected:
        command = stages[name].command
        try:
            module_index = command.index("-m") + 1
            module = command[module_index]
        except (IndexError, ValueError):
            continue
        modules[name] = module

    if not modules:
        return modules, errors

    probe = """
import importlib
import json
import sys

modules = json.loads(sys.argv[1])
failures = {}
for stage, module in modules.items():
    try:
        importlib.import_module(module)
    except Exception as error:
        failures[stage] = f"{type(error).__name__}: {error}"
print(json.dumps(failures))
"""
    environment = os.environ.copy()
    environment["PYTHONNOUSERSITE"] = "1"
    completed = subprocess.run(
        [sys.executable, "-c", probe, json.dumps(modules)],
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=environment,
        check=False,
    )
    if completed.returncode != 0:
        detail = completed.stderr.strip() or completed.stdout.strip()
        return modules, [
            "stage entry-point import probe failed" + (f": {detail}" if detail else "")
        ]
    lines = [line for line in completed.stdout.splitlines() if line.strip()]
    try:
        failures = json.loads(lines[-1])
    except (IndexError, json.JSONDecodeError):
        return modules, ["stage entry-point import probe returned invalid output"]
    errors.extend(
        f"stage {name} entry point {modules[name]!r} is not importable: {message}"
        for name, message in failures.items()
    )
    return modules, errors


def _check_existing_campaign_contract(output: Path) -> list[str]:
    """Refuse to append current results to an older campaign identity."""
    manifest = output / "campaign_manifest.json"
    if not manifest.is_file():
        return []
    try:
        payload = json.loads(manifest.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError) as error:
        return [f"existing campaign manifest is unreadable: {error}"]
    recorded = payload.get("diagnostic_contract")
    if recorded == DIAGNOSTIC_CONTRACT:
        return []
    return [
        "existing campaign uses a different diagnostic contract; choose a new "
        "--output directory and leave its manifest/checksums unchanged "
        f"(recorded={recorded!r}, current={DIAGNOSTIC_CONTRACT!r})"
    ]


def preflight(
    output: Path,
    stages: dict[str, Stage],
    selected: tuple[str, ...],
    tracer_config: Path,
    allow_dirty: bool,
    expected_tag: str = RELEASE_TAG,
    allow_untagged: bool = False,
    profile_name: str = "core-1.0.2",
    identity: str = "release-candidate",
    dream_archive: Path | None = None,
) -> dict[str, object]:
    """Check that a campaign can be interpreted and reproduced before it runs.

    In particular, this prevents a long hydrological calculation from starting
    with missing observations, a mismatched environment, or an ambiguous source
    revision.
    """
    errors = []
    if not _outside_repository(output):
        errors.append(f"campaign output must be outside the Git repository: {output}")
    if sys.version_info < (3, 12):
        errors.append(f"Python 3.12+ required, found {platform.python_version()}")
    errors.extend(
        f"missing input: {path}" for path in _required_inputs() if not path.is_file()
    )
    errors.extend(_check_existing_campaign_contract(output))
    dirty = _git("status", "--short")
    if dirty and not allow_dirty:
        errors.append(
            "Git worktree is dirty; commit/stash changes or pass --allow-dirty"
        )
    if "tracerlpm" in selected:
        errors.extend(_check_tracer_config(tracer_config))
    external_evidence = None
    if "dream_validate" in selected:
        external_evidence, evidence_errors = _check_external_evidence(
            dream_archive, identity=identity
        )
        errors.extend(evidence_errors)
    environment, environment_errors = _check_reproduction_environment()
    errors.extend(environment_errors)
    errors.extend(_check_parameter_overrides(stages, selected))
    entrypoints, entrypoint_errors = _check_stage_entrypoints(stages, selected)
    errors.extend(entrypoint_errors)
    errors.extend(
        _check_release_identity(
            expected_tag,
            allow_untagged,
            profile_name=profile_name,
            identity=identity,
        )
    )
    tags = [tag for tag in _git("tag", "--points-at", "HEAD").splitlines() if tag]
    report = {
        "checked_at": _now(),
        "git_head": _git("rev-parse", "HEAD"),
        "git_dirty": bool(dirty),
        "git_tags_at_head": tags,
        "expected_release_tag": expected_tag,
        "profile": profile_name,
        "identity": identity,
        "target_release": str(_profile(profile_name).get("target_release")),
        "publishable": identity == "final-release",
        "pyages_version": __version__,
        "evidence_layer": "new_campaign_current_code",
        "diagnostic_contract": DIAGNOSTIC_CONTRACT,
        "environment": environment,
        "stage_entrypoints": entrypoints,
        "external_evidence": external_evidence,
        "output": str(output),
        "selected_stages": list(selected),
        "errors": errors,
        "passed": not errors,
    }
    return report


def _load_manifest(
    path: Path,
    output: Path,
    *,
    profile_name: str = "core-1.0.2",
    identity: str = "release-candidate",
) -> dict[str, object]:
    current_head = _git("rev-parse", "HEAD")
    current_tags = [
        tag for tag in _git("tag", "--points-at", "HEAD").splitlines() if tag
    ]
    if path.is_file():
        payload = json.loads(path.read_text(encoding="utf-8"))
        recorded_profile = payload.get("profile", profile_name)
        recorded_identity = payload.get("identity", identity)
        if recorded_profile != profile_name or recorded_identity != identity:
            raise ValueError(
                "refusing to mix campaign identities; choose a new --output "
                f"directory (recorded={recorded_profile}/{recorded_identity}, "
                f"requested={profile_name}/{identity})"
            )
        recorded_contract = payload.get("diagnostic_contract")
        if recorded_contract != DIAGNOSTIC_CONTRACT:
            raise ValueError(
                "refusing to resume or rewrite a campaign created under a "
                "different diagnostic contract; use a new --output directory "
                "and keep the existing manifest/checksums unchanged "
                f"(recorded={recorded_contract!r}, current={DIAGNOSTIC_CONTRACT!r})"
            )
        previous_head = str(payload.get("git_head", current_head))
        payload.setdefault("initial_git_head", previous_head)
        records = payload.get("stages", {})
        if isinstance(records, dict):
            for record in records.values():
                if isinstance(record, dict):
                    record.setdefault("git_head", previous_head)
        payload["git_head"] = current_head
        payload["git_tags_at_head"] = current_tags
        payload["release_tag"] = None if identity == "pretag-candidate" else RELEASE_TAG
        payload["pyages_version"] = __version__
        payload["profile"] = profile_name
        payload["identity"] = identity
        payload["target_release"] = str(
            _profile(profile_name).get("target_release", TARGET_RELEASE)
        )
        payload["publishable"] = identity == "final-release"
        return payload
    return {
        "schema_version": CAMPAIGN_SCHEMA_VERSION,
        "created_at": _now(),
        "evidence_layer": "new_campaign_current_code",
        "diagnostic_contract": DIAGNOSTIC_CONTRACT,
        "git_head": current_head,
        "git_tags_at_head": current_tags,
        "release_tag": None if identity == "pretag-candidate" else RELEASE_TAG,
        "pyages_version": __version__,
        "profile": profile_name,
        "identity": identity,
        "target_release": str(
            _profile(profile_name).get("target_release", TARGET_RELEASE)
        ),
        "publishable": identity == "final-release",
        "initial_git_head": current_head,
        "campaign_root": str(output),
        "stages": {},
    }


def _stage_complete(stage: Stage) -> bool:
    return all(path.is_file() for path in stage.expected)


def _invalid_campaign_report(output: Path, error: str) -> dict[str, object]:
    return {
        "schema_version": 1,
        "status": "invalid",
        "scope": "fresh campaign structure and checksums",
        "campaign_root": str(output),
        "errors": [error],
        "stages": {},
    }


def _validate_stage_records(
    stages: dict[str, Stage],
    selected: tuple[str, ...],
    records: dict[str, object],
) -> tuple[dict[str, dict[str, object]], list[str]]:
    stage_results: dict[str, dict[str, object]] = {}
    errors: list[str] = []
    for name in selected:
        stage = stages[name]
        record = records.get(name)
        missing = [str(path) for path in stage.expected if not path.is_file()]
        stage_errors = []
        if not isinstance(record, dict):
            stage_errors.append("missing stage record")
            record = {}
        if record.get("status") != "success":
            stage_errors.append(f"recorded status is {record.get('status')!r}")
        if record.get("returncode") != 0:
            stage_errors.append(f"recorded return code is {record.get('returncode')!r}")
        if missing:
            stage_errors.append(f"missing expected files: {', '.join(missing)}")
        errors.extend(f"{name}: {message}" for message in stage_errors)
        stage_results[name] = {
            "status": "valid" if not stage_errors else "invalid",
            "recorded_git_head": record.get("git_head"),
            "expected_file_count": len(stage.expected),
            "missing_expected": missing,
        }
    return stage_results, errors


def _validate_hash_deliverable(
    name: str,
    root: Path,
    collection: str,
    selected: tuple[str, ...],
    stage_results: dict[str, dict[str, object]],
    validator,
) -> tuple[int | None, str | None]:
    if name not in selected or stage_results[name]["missing_expected"]:
        return None, None
    try:
        payload = validator(root)
        items = payload[collection]
        if not isinstance(items, list):
            raise ValueError(f"manifest field {collection!r} is not a list")
        stage_results[name]["checksum_status"] = "valid"
        return len(items), None
    except (KeyError, OSError, RuntimeError, ValueError) as error:
        stage_results[name]["status"] = "invalid"
        stage_results[name]["checksum_status"] = "invalid"
        return None, f"{name} checksum validation: {error}"


def validate_campaign(  # noqa: C901
    output: Path,
    stages: dict[str, Stage],
    selected: tuple[str, ...],
    *,
    profile_name: str = "core-1.0.2",
    identity: str = "release-candidate",
) -> dict[str, object]:
    """Validate recorded stage completion and hash-protected deliverables.

    This is the canonical gate for a fresh campaign. It does not inspect the
    optional historical result tree used by ``scripts.article.run_case check`` and
    it does not turn measured numerical results into scientific qualification
    decisions.
    """
    from scripts.release import build_article_package, build_reproduction_archive

    output = output.resolve()
    manifest_path = output / "campaign_manifest.json"
    if not manifest_path.is_file():
        return _invalid_campaign_report(
            output, f"missing campaign manifest: {manifest_path}"
        )

    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError) as error:
        return _invalid_campaign_report(output, f"invalid campaign manifest: {error}")

    records = manifest.get("stages", {})
    if not isinstance(records, dict):
        return _invalid_campaign_report(
            output, "campaign manifest field 'stages' is not an object"
        )

    stage_results, errors = _validate_stage_records(stages, selected, records)
    package_artifacts, package_error = _validate_hash_deliverable(
        "package",
        output / "article_package",
        "artifacts",
        selected,
        stage_results,
        build_article_package.validate_package,
    )
    if package_error:
        errors.append(package_error)
    archive = output.with_name(f"{output.name}-gmd-archive")
    archive_files, archive_error = _validate_hash_deliverable(
        "archive",
        archive,
        "files",
        selected,
        stage_results,
        build_reproduction_archive.validate_archive,
    )
    if archive_error:
        errors.append(archive_error)

    complete_profile = selected == _profile_stages(profile_name)
    if complete_profile and not manifest.get("completed_at"):
        errors.append("campaign manifest has no completion timestamp")
    if complete_profile:
        if manifest.get("pyages_version") != __version__:
            errors.append(
                "campaign manifest version does not match the current release: "
                f"{manifest.get('pyages_version')!r} != {__version__!r}"
            )
        expected_manifest_tag = None if identity == "pretag-candidate" else RELEASE_TAG
        if manifest.get("release_tag") != expected_manifest_tag:
            errors.append(
                "campaign manifest release tag does not match the intended tag: "
                f"{manifest.get('release_tag')!r} != {expected_manifest_tag!r}"
            )
        if manifest.get("profile") != profile_name:
            errors.append(
                "campaign manifest profile does not match the requested profile"
            )
        if manifest.get("identity") != identity:
            errors.append(
                "campaign manifest identity does not match the requested identity"
            )

    return {
        "schema_version": 1,
        "status": "valid" if not errors else "invalid",
        "scope": (
            "fresh campaign structure and checksums; scientific qualification "
            "remains defined by each stage output"
        ),
        "campaign_root": str(output),
        "manifest_git_head": manifest.get("git_head"),
        "evidence_layer": manifest.get("evidence_layer", "historical_or_unspecified"),
        "diagnostic_contract": manifest.get("diagnostic_contract"),
        "profile": manifest.get("profile"),
        "identity": manifest.get("identity"),
        "target_release": manifest.get("target_release"),
        "publishable": manifest.get("publishable", False),
        "completed_at": manifest.get("completed_at"),
        "stages": stage_results,
        "package_artifacts": package_artifacts,
        "archive_files": archive_files,
        "errors": errors,
    }


def _run_stage(stage: Stage, log: Path) -> int:
    log.parent.mkdir(parents=True, exist_ok=True)
    with log.open("a", encoding="utf-8", newline="\n") as stream:
        stream.write(f"[{_now()}] {subprocess.list2cmdline(stage.command)}\n")
        forbidden = [name for name in stage.forbidden_environment if name in os.environ]
        if forbidden:
            stream.write(
                f"[{_now()}] refused ambient parameter overrides: "
                + ", ".join(forbidden)
                + "\n"
            )
            return 2
        environment = os.environ.copy()
        environment["PYTHONNOUSERSITE"] = "1"
        process = subprocess.Popen(
            stage.command,
            cwd=ROOT,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
            env=environment,
        )
        assert process.stdout is not None
        for line in process.stdout:
            print(line, end="", flush=True)
            stream.write(line)
            stream.flush()
        return process.wait()


def run_campaign(
    output: Path,
    stages: dict[str, Stage],
    selected: tuple[str, ...],
    *,
    resume: bool,
    dry_run: bool,
    profile_name: str = "core-1.0.2",
    identity: str = "release-candidate",
) -> int:
    """Run selected stages in order and persist a restart record after each one.

    Resume mode reuses a stage only when its prior status is successful and all
    declared evidence files still exist.
    """
    output.mkdir(parents=True, exist_ok=True)
    manifest_path = output / "campaign_manifest.json"
    manifest = _load_manifest(
        manifest_path,
        output,
        profile_name=profile_name,
        identity=identity,
    )
    records = manifest.setdefault("stages", {})
    assert isinstance(records, dict)
    for name in selected:
        stage = stages[name]
        existing = records.get(name, {})
        if resume and existing.get("status") == "success" and _stage_complete(stage):
            print(f"SKIP {name}: validated successful stage")
            continue
        print(
            f"{'DRY  ' if dry_run else 'RUN  '} {name}: {subprocess.list2cmdline(stage.command)}"
        )
        if dry_run:
            continue
        started = time.perf_counter()
        records[name] = {
            "status": "running",
            "started_at": _now(),
            "git_head": _git("rev-parse", "HEAD"),
            "git_tags_at_head": [
                tag for tag in _git("tag", "--points-at", "HEAD").splitlines() if tag
            ],
            "pyages_version": __version__,
            "profile": profile_name,
            "component": stage.component,
            "command": list(stage.command),
            "expected": [str(path) for path in stage.expected],
        }
        write_json_atomic(manifest_path, manifest)
        code = _run_stage(stage, output / "logs" / f"{name}.log")
        complete = code == 0 and _stage_complete(stage)
        records[name].update(
            {
                "status": "success" if complete else "failed",
                "finished_at": _now(),
                "elapsed_seconds": time.perf_counter() - started,
                "returncode": code,
            }
        )
        write_json_atomic(manifest_path, manifest)
        if not complete:
            print(
                f"FAILED {name}; see {output / 'logs' / f'{name}.log'}", file=sys.stderr
            )
            return code or 1
    if not dry_run:
        manifest["last_run_at"] = _now()
        profile_stages = _profile_stages(profile_name)
        if all(
            name in stages
            and records.get(name, {}).get("status") == "success"
            and _stage_complete(stages[name])
            for name in profile_stages
        ):
            manifest["completed_at"] = _now()
        else:
            manifest.pop("completed_at", None)
        write_json_atomic(manifest_path, manifest)
    return 0


def _selected_stages(
    raw: str | None, profile_name: str = "core-1.0.2"
) -> tuple[str, ...]:
    profile_stages = _profile_stages(profile_name)
    if raw is None:
        return profile_stages
    selected = tuple(item.strip() for item in raw.split(",") if item.strip())
    unknown = set(selected) - set(profile_stages)
    if unknown:
        raise ValueError(f"unknown stages: {sorted(unknown)}")
    return selected


def main(argv: list[str] | None = None) -> int:
    """Expose preflight, execution, validation, status, and comparison actions."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "action",
        choices=("preflight", "run", "resume", "status", "validate", "compare"),
    )
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument(
        "--profile",
        choices=_profile_names(),
        default="publication-1.1",
        help="machine-readable campaign profile from article/reproduction_profiles.yaml",
    )
    parser.add_argument(
        "--identity",
        choices=IDENTITIES,
        default="pretag-candidate",
        help="pre-tag candidate, tagged release candidate, or final release",
    )
    parser.add_argument(
        "--baseline",
        type=Path,
        help="historical campaign root (compare only)",
    )
    parser.add_argument(
        "--candidate",
        type=Path,
        help="candidate campaign root (compare only)",
    )
    parser.add_argument(
        "--workers", type=int, default=max(1, min(6, os.cpu_count() or 1))
    )
    parser.add_argument("--stages", help="comma-separated subset in execution order")
    parser.add_argument(
        "--tracerlpm-config",
        type=Path,
        default=ROOT
        / "validation/tracerlpm/config/runner-config.robustness.local.yaml",
    )
    parser.add_argument("--allow-dirty", action="store_true")
    parser.add_argument(
        "--expected-tag",
        help="release tag expected at HEAD (defaults to the profile source version)",
    )
    parser.add_argument(
        "--dream-archive",
        type=Path,
        help="separate DREAM evidence archive; validated by size and SHA only",
    )
    parser.add_argument(
        "--allow-untagged",
        action="store_true",
        help="development only: do not require the release tag to point at HEAD",
    )
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    output = args.output.resolve()
    if args.action == "compare":
        if args.baseline is None or args.candidate is None:
            parser.error("compare requires --baseline and --candidate")
        from scripts.article.campaign_comparison import compare_campaigns

        try:
            comparison = compare_campaigns(
                args.baseline.resolve(), args.candidate.resolve(), output
            )
        except ValueError as error:
            parser.error(str(error))
        print(json.dumps(comparison, ensure_ascii=False, indent=2))
        return 0
    try:
        selected = _selected_stages(args.stages, args.profile)
    except ValueError as error:
        parser.error(str(error))
    expected_tag = args.expected_tag or str(_profile(args.profile)["source_version"])
    stages = _stage_map(
        output,
        args.workers,
        args.tracerlpm_config.resolve(),
        args.allow_dirty,
        expected_tag,
        args.allow_untagged,
        args.profile,
        args.identity,
        args.dream_archive.resolve() if args.dream_archive else None,
    )
    if args.action == "status":
        path = output / "campaign_manifest.json"
        if not path.is_file():
            print("No campaign manifest found")
            return 1
        print(path.read_text(encoding="utf-8"), end="")
        return 0
    if args.action == "validate":
        report = validate_campaign(
            output,
            stages,
            selected,
            profile_name=args.profile,
            identity=args.identity,
        )
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 0 if report["status"] == "valid" else 1
    report = preflight(
        output,
        stages,
        selected,
        args.tracerlpm_config.resolve(),
        args.allow_dirty,
        expected_tag,
        args.allow_untagged,
        args.profile,
        args.identity,
        args.dream_archive.resolve() if args.dream_archive else None,
    )
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if args.action == "preflight":
        return 0 if report["passed"] else 1
    if not report["passed"]:
        return 1
    return run_campaign(
        output,
        stages,
        selected,
        resume=args.action == "resume",
        dry_run=args.dry_run,
        profile_name=args.profile,
        identity=args.identity,
    )


if __name__ == "__main__":
    raise SystemExit(main())
