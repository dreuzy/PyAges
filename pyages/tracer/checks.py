# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Perform a quick practical health check on one data-backed tracer.

The check answers concrete questions:

* Can the tracer be constructed through the normal catalogue and factory?
* Was an identity card attached?
* If it uses ``recharge.csv``, are the two columns correctly named and are the
  dates finite, unique, and increasing?
* Does a constant or production-only tracer declare a usable source term?
* Can the tracer return finite concentrations for one or several inputs?

Running the check twice uses the same input values and therefore gives the same
answer for unchanged files. Passing means the tracer is technically usable. It
does not prove that its recharge history is scientifically correct for a site
or that it is informative for a particular groundwater-age study.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Literal

import numpy as np

from pyages.tracer._recharge_history import load_recharge_history
from pyages.tracer.errors import TracerDataError
from pyages.tracer.factory import build_tracer
from pyages.tracer.tracer_from_data import Tracer

CheckLevel = Literal["OK", "WARNING", "ERROR"]


@dataclass(frozen=True, slots=True)
class TracerCheckFinding:
    """Record the answer to one health-check question.

    ``level`` is ``OK``, ``WARNING``, or ``ERROR``. A warning draws attention to
    a non-blocking situation; an error makes the complete report fail.
    """

    check: str
    level: CheckLevel
    message: str


@dataclass(frozen=True, slots=True)
class TracerCheckReport:
    """Collect all quick-check answers for one named tracer."""

    name: str
    findings: tuple[TracerCheckFinding, ...]

    @property
    def failed(self) -> bool:
        """Return whether at least one diagnostic is an error."""
        return any(finding.level == "ERROR" for finding in self.findings)

    @property
    def warnings(self) -> int:
        """Return the number of non-blocking advisory diagnostics."""
        return sum(finding.level == "WARNING" for finding in self.findings)


def _finding(check: str, level: CheckLevel, message: str) -> TracerCheckFinding:
    """Create one compact result row used throughout this module."""
    return TracerCheckFinding(check, level, message)


def _check_chronicle(path: Path) -> list[TracerCheckFinding]:
    """Check the basic structure and numerical order of ``recharge.csv``.

    Exactly two columns are expected: ``date`` and ``concentration``. At least
    two finite rows are needed for interpolation, and dates must be strictly
    increasing so each date has one unambiguous concentration.
    """
    findings: list[TracerCheckFinding] = []
    try:
        frame = load_recharge_history(path)
    except TracerDataError as exc:
        return [_finding("recharge.csv", "ERROR", str(exc))]
    findings.append(
        _finding(
            "recharge.csv",
            "OK",
            f"{len(frame)} finite rows with strictly increasing dates",
        )
    )
    return findings


def _check_status(tracer: Tracer) -> list[TracerCheckFinding]:
    """Report the effects derived from the single qualification field."""
    if tracer.qualification == "incomplete":
        return [
            _finding(
                "qualification",
                "ERROR",
                "definition is explicitly marked incomplete",
            )
        ]
    if tracer.qualification is None:
        return [
            _finding(
                "qualification",
                "OK",
                "not declared; technical checks only (legacy-compatible behavior)",
            )
        ]
    if tracer.is_recommended_for_age_inference:
        qualification = _finding(
            "qualification",
            "OK",
            f"{tracer.qualification}; recommended for age inference",
        )
    else:
        qualification = _finding(
            "qualification",
            "WARNING",
            f"{tracer.qualification}; not recommended for age inference",
        )
    return [qualification]


def _check_source(tracer: Tracer, name: str) -> list[TracerCheckFinding]:
    """Check whether recharge or underground production can drive a response."""
    signature = tracer.scientific_signature()
    if signature.recharge_mode == "chronicle":
        return _check_chronicle(tracer.tracer_data_directory / name / "recharge.csv")
    if signature.recharge_mode == "constant":
        return [_finding("recharge", "OK", "finite constant recharge")]
    if signature.production_rate_hex is not None:
        return [_finding("recharge", "OK", "production-only tracer")]
    return [
        _finding(
            "recharge",
            "ERROR",
            "no recharge or production term; response is identically zero",
        )
    ]


def _check_response(tracer: Tracer) -> TracerCheckFinding:
    """Exercise scalar-compatible vector response behavior."""
    try:
        times = np.asarray([0.0, 1.0, 10.0], dtype=float)
        dates = np.full_like(times, (tracer.datemin + tracer.datemax) / 2.0)
        response = np.asarray(tracer.get_concentration(dates, times), dtype=float)
        if response.shape != times.shape or not np.all(np.isfinite(response)):
            raise ValueError("response is not a finite vector of the expected shape")
    except Exception as exc:
        return _finding("response", "ERROR", str(exc))
    return _finding("response", "OK", "finite scalar/vector response")


def _check_age_sensitivity(tracer: Tracer) -> TracerCheckFinding:
    """Detect a response that cannot distinguish ages anywhere in its domain."""
    try:
        ages = np.linspace(0.0, tracer.datemax - tracer.datemin, 65)
        recharge_dates = tracer.datemax - ages
        age_response = np.asarray(
            tracer.get_concentration(recharge_dates, ages),
            dtype=float,
        )
        scale = max(1.0, float(np.max(np.abs(age_response))))
        informative = not np.allclose(
            age_response,
            age_response[0],
            atol=scale * 1e-12,
        )
    except Exception as exc:
        return _finding("age sensitivity", "ERROR", str(exc))
    if informative:
        return _finding(
            "age sensitivity",
            "OK",
            "response varies over the configured recharge-date/age range",
        )
    level: CheckLevel = (
        "ERROR" if tracer.is_recommended_for_age_inference else "WARNING"
    )
    return _finding(
        "age sensitivity",
        level,
        "response is constant over the configured recharge-date/age range and "
        "cannot distinguish age distributions by itself",
    )


def check_tracer(
    name: str,
    directory: str | Path | None = None,
) -> TracerCheckReport:
    """Construct one tracer and run all quick technical checks.

    ``directory`` may select a study-specific parent directory. When omitted,
    normal catalogue rules choose built-in or externally installed data.
    Expected construction and data problems are returned as report findings
    rather than raised, so a command-line diagnostic can display one coherent
    result.
    """
    findings: list[TracerCheckFinding] = []
    try:
        tracer = build_tracer(
            name,
            directory=directory,
            acknowledge_nonqualified=True,
        )
    except Exception as exc:
        check_name = (
            "recharge.csv" if "Recharge chronicle" in str(exc) else "construction"
        )
        return TracerCheckReport(
            name,
            (_finding(check_name, "ERROR", str(exc)),),
        )

    provenance = tracer.provenance
    if provenance is None:  # pragma: no cover - factory invariant
        findings.append(
            _finding("provenance", "ERROR", "factory did not attach provenance")
        )
        return TracerCheckReport(name, tuple(findings))
    findings.append(
        _finding(
            "construction",
            "OK",
            f"loaded from {provenance.origin}",
        )
    )

    findings.extend(_check_status(tracer))
    findings.append(
        _finding(
            "provenance",
            "OK",
            f"scientific SHA-256 {provenance.scientific_sha256}",
        )
    )

    findings.extend(_check_source(tracer, name))
    findings.append(_check_response(tracer))
    findings.append(_check_age_sensitivity(tracer))
    return TracerCheckReport(name, tuple(findings))


__all__ = [
    "TracerCheckFinding",
    "TracerCheckReport",
    "check_tracer",
]
