# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Technical validation reports for built-in and explicit tracer data."""

from pathlib import Path

from pyages.tracer.checks import check_tracer


def test_distributed_chronicle_passes_technical_checks() -> None:
    report = check_tracer("cfc11")

    assert not report.failed
    assert any(
        finding.check == "recharge.csv" and finding.level == "OK"
        for finding in report.findings
    )


def test_incomplete_zero_response_fails_for_builtin() -> None:
    report = check_tracer("NO3")

    assert report.failed
    assert any(
        finding.check == "recharge" and finding.level == "ERROR"
        for finding in report.findings
    )
    assert any(
        finding.check == "implementation status" and finding.level == "ERROR"
        for finding in report.findings
    )


def test_constant_so4_is_nonqualified_and_age_insensitive() -> None:
    report = check_tracer("SO4")

    assert not report.failed
    assert any(
        finding.check == "scientific status" and finding.level == "WARNING"
        for finding in report.findings
    )
    assert any(
        finding.check == "age sensitivity" and finding.level == "WARNING"
        for finding in report.findings
    )


def test_explicit_chronicle_requires_canonical_columns(tmp_path: Path) -> None:
    name = "invalid_chronicle"
    tracer_dir = tmp_path / name
    tracer_dir.mkdir()
    (tracer_dir / f"{name}.yaml").write_text(
        "unit: pptv\nrecharge: true\n",
        encoding="utf-8",
    )
    (tracer_dir / "recharge.csv").write_text(
        "1950,0\n1960,1\n1970,2\n",
        encoding="utf-8",
    )

    report = check_tracer(name, directory=tmp_path)

    assert report.failed
    assert any(
        finding.check == "recharge.csv" and finding.level == "ERROR"
        for finding in report.findings
    )


def test_explicit_chronicle_requires_unique_increasing_dates(tmp_path: Path) -> None:
    name = "unordered_chronicle"
    tracer_dir = tmp_path / name
    tracer_dir.mkdir()
    (tracer_dir / f"{name}.yaml").write_text(
        "unit: pptv\nrecharge: true\n",
        encoding="utf-8",
    )
    (tracer_dir / "recharge.csv").write_text(
        "date,concentration\n2000,1\n1990,2\n1990,3\n",
        encoding="utf-8",
    )

    report = check_tracer(name, directory=tmp_path)

    assert report.failed
    assert any(
        finding.check == "recharge.csv"
        and finding.level == "ERROR"
        and "strictly increasing" in finding.message
        for finding in report.findings
    )
