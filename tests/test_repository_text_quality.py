# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Repository-wide text quality contracts."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEXT_SUFFIXES = {".md", ".py", ".rst", ".toml", ".yaml", ".yml"}
TEXT_ROOTS = ("docs", "examples", "pyages", "scripts", "sites", "tests", "validation")
MOJIBAKE_MARKERS = (
    "\N{REPLACEMENT CHARACTER}",
    "\u00c3\u00a9",  # UTF-8 'é' decoded as Windows-1252.
    "\u00c3\u00a8",  # UTF-8 'è' decoded as Windows-1252.
    "\u00c3\u00aa",  # UTF-8 'ê' decoded as Windows-1252.
    "\u00e2\u20ac\u0153",  # UTF-8 left double quote decoded as Windows-1252.
    "\u00e2\u20ac\u009d",  # UTF-8 right double quote decoded as Windows-1252.
    "\u00e2\u20ac\u2122",  # UTF-8 apostrophe decoded as Windows-1252.
)


def test_maintained_text_has_no_common_encoding_corruption() -> None:
    """Reject common UTF-8/Windows-1252 decoding artifacts."""
    offenders: list[str] = []
    for root_name in TEXT_ROOTS:
        for path in (ROOT / root_name).rglob("*"):
            if not path.is_file() or path.suffix.lower() not in TEXT_SUFFIXES:
                continue
            if "_build" in path.parts or "__pycache__" in path.parts:
                continue
            text = path.read_text(encoding="utf-8")
            if any(marker in text for marker in MOJIBAKE_MARKERS):
                offenders.append(path.relative_to(ROOT).as_posix())
    assert offenders == []
