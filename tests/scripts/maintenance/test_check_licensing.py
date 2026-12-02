# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Tests for dependency notice synchronization."""

from __future__ import annotations

from datetime import date

import pytest

from scripts.maintenance.check_licensing import (
    _refresh_constraint_date,
    _synchronize_dependency_notice_text,
)


def test_synchronize_dependency_notice_text_updates_existing_rows_and_date() -> None:
    notices = """This audit records dependencies in files on 27 November 2026.

| Dependency | Qualified version | Upstream licence metadata |
| --- | --- | --- |
| `pip` | `26.2.1` | MIT |
| `wheel` | `0.48.0` | MIT |
"""

    updated, changed = _synchronize_dependency_notice_text(
        notices,
        {
            "pip": ("pip", "26.3"),
            "wheel": ("wheel", "0.48.0"),
        },
        audit_date=date(2026, 12, 2),
    )

    assert changed == ("pip",)
    assert "files on 2 December 2026." in updated
    assert "| `pip` | `26.3` | MIT |" in updated
    assert "| `wheel` | `0.48.0` | MIT |" in updated


def test_synchronize_dependency_notice_text_refuses_unaudited_dependency() -> None:
    notices = """This audit records dependencies in files on 27 November 2026.

| Dependency | Qualified version | Upstream licence metadata |
| --- | --- | --- |
| `pip` | `26.2.1` | MIT |
"""

    with pytest.raises(ValueError, match="manual licence review.*setuptools"):
        _synchronize_dependency_notice_text(
            notices,
            {
                "pip": ("pip", "26.3"),
                "setuptools": ("setuptools", "84.2.1"),
            },
            audit_date=date(2026, 12, 2),
        )


def test_synchronize_dependency_notice_text_is_stable_when_current() -> None:
    notices = """This audit records dependencies in files on 27 November 2026.

| Dependency | Qualified version | Upstream licence metadata |
| --- | --- | --- |
| `pip` | `26.3` | MIT |
"""

    updated, changed = _synchronize_dependency_notice_text(
        notices,
        {"pip": ("pip", "26.3")},
        audit_date=date(2026, 12, 2),
    )

    assert changed == ()
    assert updated == notices


def test_refresh_constraint_date_updates_unique_header(tmp_path) -> None:
    path = tmp_path / "constraints.txt"
    path.write_text(
        "# Qualification refreshed: 2026-09-06.\n\npip==26.3\n",
        encoding="utf-8",
    )

    _refresh_constraint_date(path, audit_date=date(2026, 12, 2))

    assert path.read_text(encoding="utf-8") == (
        "# Qualification refreshed: 2026-12-02.\n\npip==26.3\n"
    )
