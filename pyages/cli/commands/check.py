# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1
# This file implements the command that checks whether PyAges can run correctly.

"""Diagnose the Python environment and scientific resources with ``pyages check``.

The command verifies the interpreter version, installed runtime dependencies,
registered LPMs, tracer definitions, and required data paths. Optional manual
integration selections are validated through the same typed configuration used
by the command-line interface.

Every check produces an explicit success or failure record for display. A failed
requirement yields a non-zero process status so installation checks can be used
reliably in automated environments as well as interactively.
"""

from __future__ import annotations

import sys
from dataclasses import dataclass
from importlib import metadata

import click
from packaging.requirements import InvalidRequirement, Requirement
from pydantic import ValidationError

from pyages.config.models import CliCheckParams


@dataclass(frozen=True)
class CheckResult:
    """Count successful and failed diagnostics produced by one check group.

    The immutable counters are combined by the top-level command to determine
    its summary and non-zero exit status; warnings are displayed but do not
    belong to either count.
    """

    passed: int = 0
    failed: int = 0


def _ok(message: str) -> None:
    click.echo(click.style("[OK]", fg="green") + f" {message}")


def _fail(message: str) -> None:
    click.echo(click.style("[FAIL]", fg="red") + f" {message}")


def _warning(message: str) -> None:
    click.echo(click.style("[WARNING]", fg="yellow") + f" {message}")


def _python_version_supported(version_info: tuple[int, int, int]) -> bool:
    return (3, 12) <= version_info < (3, 15)


def _check_python() -> CheckResult:
    version_info = sys.version_info[:3]
    version = ".".join(str(part) for part in version_info)
    if _python_version_supported(version_info):
        _ok(f"Python version: {version}")
        return CheckResult(passed=1)
    _fail(f"Python version: {version} (requires >= 3.12,<3.15)")
    return CheckResult(failed=1)


def _active_runtime_requirements() -> list[Requirement]:
    """Return the installed distribution's active non-extra requirements."""

    try:
        declared = metadata.requires("pyages")
    except metadata.PackageNotFoundError:
        return []

    requirements = []
    for raw_requirement in declared or []:
        try:
            requirement = Requirement(raw_requirement)
        except InvalidRequirement:
            continue
        if requirement.marker is None or requirement.marker.evaluate({"extra": ""}):
            requirements.append(requirement)
    return requirements


def _check_dependencies(verbose: bool) -> CheckResult:
    dependencies = _active_runtime_requirements()
    if not dependencies:
        _fail("Distribution metadata unavailable; install PyAges with pip")
        return CheckResult(failed=1)

    passed = 0
    failed = 0
    for requirement in dependencies:
        try:
            installed_version = metadata.version(requirement.name)
        except metadata.PackageNotFoundError:
            _fail(
                f"{requirement.name} not installed (requires {requirement.specifier})"
            )
            failed += 1
            continue

        if installed_version not in requirement.specifier:
            _fail(
                f"{requirement.name}: {installed_version} does not satisfy "
                f"{requirement.specifier}"
            )
            failed += 1
            continue

        passed += 1
        if verbose:
            _ok(f"{requirement.name}: {installed_version}")
    if not verbose and failed == 0:
        _ok(f"Dependencies: {passed} version constraints satisfied")
    return CheckResult(passed=passed, failed=failed)


def _check_lpm_registry(verbose: bool) -> CheckResult:
    """Verify that every advertised LPM name is canonical and unambiguous.

    External entry-point metadata is catalogued without loading plugin targets.
    Invalid names and duplicate providers fail the installation check; verbose
    output lists every conflict-free model visible in the environment.
    """
    try:
        from pyages.lpm.core.registry import list_lpm_catalog
        from pyages.lpm.factory import list_available_lpms

        models = list_available_lpms()
        problems = [item for item in list_lpm_catalog() if item.status != "available"]
    except Exception as exc:
        _fail(f"LPM registry: {exc}")
        return CheckResult(failed=1)
    if problems:
        for item in problems:
            providers = ", ".join(item.providers)
            _fail(f"LPM registry {item.status}: {item.name} ({providers})")
        return CheckResult(failed=len(problems))
    _ok(f"LPM registry: {len(models)} models")
    if verbose:
        for model in models:
            click.echo(f"       - {model}")
    return CheckResult(passed=1)


def _check_tracers(verbose: bool) -> CheckResult:
    try:
        from pyages.config.paths import DIRECTORY_TRACER_DATA
        from pyages.tracer.registry import list_available_tracers, list_tracer_catalog

        names = list_available_tracers()
        problems = [
            item for item in list_tracer_catalog() if item.status != "available"
        ]
    except Exception as exc:
        _fail(f"Tracer registry: {exc}")
        return CheckResult(failed=1)
    if problems:
        for item in problems:
            providers = ", ".join(item.providers)
            _fail(f"Tracer registry {item.status}: {item.name} ({providers})")
        return CheckResult(failed=len(problems))
    _ok(f"Tracers: {len(names)} found")
    if verbose:
        click.echo(f"       Location: {DIRECTORY_TRACER_DATA}")
        for name in names:
            click.echo(f"       - {name}")
    return CheckResult(passed=1)


def _check_paths(verbose: bool) -> CheckResult:
    try:
        from pyages.config.paths import (
            DIRECTORY_LPM_DATA,
            DIRECTORY_TRACER_DATA,
            ROOT_DIRECTORY_RESULTS,
        )
    except Exception as exc:
        _fail(f"Path config: {exc}")
        return CheckResult(failed=1)
    if verbose:
        _ok(f"Results dir: {ROOT_DIRECTORY_RESULTS}")
        _ok(f"LPM data: {DIRECTORY_LPM_DATA}")
        _ok(f"Tracer data: {DIRECTORY_TRACER_DATA}")
    else:
        _ok("Data directories configured")
    return CheckResult(passed=1)


def _run_checks(verbose: bool) -> CheckResult:
    results = [
        _check_python(),
        _check_dependencies(verbose),
        _check_lpm_registry(verbose),
        _check_tracers(verbose),
        _check_paths(verbose),
    ]
    return CheckResult(
        passed=sum(result.passed for result in results),
        failed=sum(result.failed for result in results),
    )


@click.group(invoke_without_command=True)
@click.option("--verbose", "-v", is_flag=True, help="Show detailed check results")
@click.pass_context
def check(context: click.Context, verbose: bool) -> None:
    """Check PyAges installation and system health.

    \b
    Verifies:
      - Python version >= 3.12,<3.15
      - Required dependency versions satisfy package metadata
      - LPM models can be loaded
      - Tracers can be discovered
    """
    if context.invoked_subcommand is not None:
        return
    try:
        params = CliCheckParams.model_validate({"verbose": verbose})
    except ValidationError as exc:
        raise click.ClickException(f"Invalid CLI arguments:\n{exc}") from exc

    click.echo("PyAges Installation Check")
    click.echo("=" * 40)
    result = _run_checks(params.verbose)

    click.echo()
    click.echo("=" * 40)
    total = result.passed + result.failed
    if result.failed == 0:
        message = click.style(f"All {total} checks passed.", fg="green", bold=True)
        click.echo(f"{message} PyAges is ready!")
        return
    click.echo(
        click.style(
            f"{result.failed}/{total} checks failed.",
            fg="red",
            bold=True,
        )
    )
    raise click.exceptions.Exit(1)


@check.command(name="lpm")
@click.argument("name")
@click.option(
    "--directory",
    type=click.Path(file_okay=False, path_type=str),
    default=None,
    help="Override the parameter root containing NAME/params.yaml.",
)
def check_lpm_command(name: str, directory: str | None) -> None:
    """Check one built-in or installed external LPM before using it.

    NAME is resolved through the same lazy registry and factory used by normal
    workflows. The command checks construction and provenance, parameter
    domains, required strategy methods, vectorized probability invariants, and,
    for continuous models, constant and affine production convolutions. Use
    ``--directory`` to check a study-specific parameter root instead of the
    provider's packaged defaults.

    This deterministic integration check samples only initial and midpoint
    parameter vectors. It is not a scientific validation of the model's
    equations or relevance; run and extend the provider's pytest suite too.
    """
    from pyages.lpm.checks import check_lpm

    click.echo(f"PyAges LPM Check: {name}")
    click.echo("=" * 40)
    report = check_lpm(name, directory_lpm=directory)
    for finding in report.findings:
        message = f"{finding.check}: {finding.message}"
        if finding.level == "OK":
            _ok(message)
        elif finding.level == "WARNING":
            _warning(message)
        else:
            _fail(message)
    click.echo()
    if report.failed:
        _fail("The model does not satisfy the PyAges integration contract.")
        raise click.exceptions.Exit(1)
    if report.warnings:
        _warning(
            f"The model passed with {report.warnings} non-applicable or advisory check(s)."
        )
    else:
        _ok("The model satisfies the PyAges integration contract.")


@check.command(name="tracer")
@click.argument("name")
@click.option(
    "--directory",
    type=click.Path(file_okay=False, path_type=str),
    default=None,
    help="Use only this tracer root containing NAME/NAME.yaml.",
)
def check_tracer_command(name: str, directory: str | None) -> None:
    """Check one built-in, external, or explicitly sourced tracer."""
    from pyages.tracer.checks import check_tracer

    click.echo(f"PyAges Tracer Check: {name}")
    click.echo("=" * 40)
    report = check_tracer(name, directory=directory)
    for finding in report.findings:
        message = f"{finding.check}: {finding.message}"
        if finding.level == "OK":
            _ok(message)
        elif finding.level == "WARNING":
            _warning(message)
        else:
            _fail(message)
    click.echo()
    if report.failed:
        _fail("The tracer does not satisfy the PyAges integration contract.")
        raise click.exceptions.Exit(1)
    if report.warnings:
        _warning(f"The tracer passed with {report.warnings} advisory check(s).")
    else:
        _ok("The tracer satisfies the PyAges integration contract.")
