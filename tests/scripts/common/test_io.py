# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Tests for strict atomic file-writing helpers."""

import json

import pytest

from scripts.common.io import write_json_atomic


def test_write_json_atomic_creates_parent_and_writes_strict_json(tmp_path) -> None:
    destination = tmp_path / "nested" / "payload.json"

    write_json_atomic(destination, {"label": "échantillon", "value": 2.5})

    assert json.loads(destination.read_text(encoding="utf-8")) == {
        "label": "échantillon",
        "value": 2.5,
    }
    assert b"\r\n" not in destination.read_bytes()
    assert destination.read_bytes().endswith(b"\n")


def test_write_json_atomic_preserves_destination_when_serialization_fails(
    tmp_path,
) -> None:
    destination = tmp_path / "payload.json"
    destination.write_text("historical\n", encoding="utf-8")

    with pytest.raises(ValueError, match="Out of range float values"):
        write_json_atomic(destination, {"invalid": float("nan")})

    assert destination.read_text(encoding="utf-8") == "historical\n"
    assert list(tmp_path.glob("*.tmp")) == []
