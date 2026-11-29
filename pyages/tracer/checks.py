# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Deterministic technical checks for one data-backed tracer definition."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Literal

import numpy as np
import pandas as pd

from pyages.tracer.factory import build_tracer

CheckLevel = Literal["OK", "WARNING", "ERROR"]


@dataclass(frozen=True, slots=True)
class TracerCheckFinding:
    """One named diagnostic emitted by :func:`check_tracer`."""

    check: str
    level: CheckLevel
    message: str


@dataclass(frozen=True, slots=True)
class TracerCheckReport:
    """Complete deterministic validation report for one tracer."""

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
    return TracerCheckFinding(check, level, message)


def _check_chronicle(path: Path) -> list[TracerCheckFinding]:
    findings: list[TracerCheckFinding] = []
    try:
        frame = pd.read_csv(path, comment="#")
    except Exception as exc:
        return [_finding("recharge.csv", "ERROR", str(exc))]
    if list(frame.columns) != ["date", "concentration"]:
        return [
            _finding(
                "recharge.csv",
                "ERROR",
                "columns must be exactly 'date,concentration'",
            )
        ]
    if len(frame) < 2:
        findings.append(
            _finding("recharge.csv", "ERROR", "at least two rows are required")
        )
        return findings
    try:
        dates = frame["date"].to_numpy(dtype=float)
        values = frame["concentration"].to_numpy(dtype=float)
    except (TypeError, ValueError) as exc:
        return [_finding("recharge.csv", "ERROR", f"non-numeric values: {exc}")]
    if not np.all(np.isfinite(dates)) or not np.all(np.isfinite(values)):
        findings.append(_finding("recharge.csv", "ERROR", "all values must be finite"))
    if not np.all(np.diff(dates) > 0.0):
        findings.append(
            _finding(
                "recharge.csv",
                "ERROR",
                "dates must be unique and strictly increasing",
            )
        )
    if not findings:
        findings.append(
            _finding(
                "recharge.csv",
                "OK",
                f"{len(frame)} finite rows with strictly increasing dates",
            )
        )
    return findings


def check_tracer(
    name: str,
    directory: str | Path | None = None,
) -> TracerCheckReport:
    """Build and technically validate one tracer through normal resolution."""
    findings: list[TracerCheckFinding] = []
    try:
        tracer = build_tracer(name, directory=directory)
    except Exception as exc:
        return TracerCheckReport(
            name,
            (_finding("construction", "ERROR", str(exc)),),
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
    findings.append(
        _finding(
            "provenance",
            "OK",
            f"scientific SHA-256 {provenance.scientific_sha256}",
        )
    )

    signature = tracer.scientific_signature()
    if signature.recharge_mode == "chronicle":
        findings.extend(
            _check_chronicle(tracer.tracer_data_directory / name / "recharge.csv")
        )
    elif signature.recharge_mode == "constant":
        findings.append(_finding("recharge", "OK", "finite constant recharge"))
    elif signature.production_rate_hex is not None:
        findings.append(_finding("recharge", "OK", "production-only tracer"))
    else:
        level: CheckLevel = "WARNING" if provenance.origin == "built-in" else "ERROR"
        findings.append(
            _finding(
                "recharge",
                level,
                "no recharge or production term; response is identically zero",
            )
        )

    try:
        times = np.asarray([0.0, 1.0, 10.0], dtype=float)
        dates = np.full_like(times, (tracer.datemin + tracer.datemax) / 2.0)
        response = np.asarray(tracer.get_concentration(dates, times), dtype=float)
        if response.shape != times.shape or not np.all(np.isfinite(response)):
            raise ValueError("response is not a finite vector of the expected shape")
    except Exception as exc:
        findings.append(_finding("response", "ERROR", str(exc)))
    else:
        findings.append(_finding("response", "OK", "finite scalar/vector response"))
    return TracerCheckReport(name, tuple(findings))


__all__ = [
    "TracerCheckFinding",
    "TracerCheckReport",
    "check_tracer",
]
