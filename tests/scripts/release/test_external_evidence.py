# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

from __future__ import annotations

import hashlib
from pathlib import Path

import yaml

from scripts.release import validate_external_evidence


def _registry(path: Path, archive: Path, *, persistent_url: str | None) -> Path:
    payload = {
        "schema_version": 1,
        "evidence": {
            "dream": {
                "storage": "external",
                "execution": "forbidden",
                "inclusion_policy": "referenced",
                "archive": {
                    "filename": archive.name,
                    "bytes": archive.stat().st_size,
                    "sha256": hashlib.sha256(archive.read_bytes()).hexdigest(),
                    "persistent_url": persistent_url,
                },
            }
        },
    }
    path.write_text(yaml.safe_dump(payload), encoding="utf-8")
    return path


def test_external_evidence_is_validated_by_identity_size_and_sha_without_execution(
    tmp_path: Path,
):
    archive = tmp_path / "dream-evidence.zip"
    archive.write_bytes(b"frozen DREAM comparison")
    registry = _registry(
        tmp_path / "external-evidence.yaml",
        archive,
        persistent_url="https://doi.org/10.5281/zenodo.123",
    )

    report = validate_external_evidence.validate(
        registry,
        "dream",
        archive,
        identity="final-release",
    )

    assert report["status"] == "valid"
    assert report["execution_performed"] is False
    assert (
        report["observed_archive"]["sha256"]
        == hashlib.sha256(archive.read_bytes()).hexdigest()
    )


def test_external_evidence_rejects_changed_archive_and_missing_final_url(
    tmp_path: Path,
):
    archive = tmp_path / "dream-evidence.zip"
    archive.write_bytes(b"original")
    registry = _registry(
        tmp_path / "external-evidence.yaml", archive, persistent_url=None
    )
    archive.write_bytes(b"changed")

    report = validate_external_evidence.validate(
        registry,
        "dream",
        archive,
        identity="final-release",
    )

    assert report["status"] == "invalid"
    assert "final-release evidence requires a persistent URL or DOI" in report["errors"]
    assert "external archive byte-size mismatch: 7 != 8" in report["errors"]
    assert "external archive SHA-256 mismatch" in report["errors"]


def test_repository_dream_registry_remains_explicitly_pending():
    report = validate_external_evidence.validate(
        validate_external_evidence.Path(validate_external_evidence.__file__)
        .resolve()
        .parents[2]
        / "article/external_evidence.yaml",
        "dreamzs-mh-rc1-m2",
        None,
        identity="pretag-candidate",
    )

    assert report["status"] == "invalid"
    assert "external archive filename has not been frozen" in report["errors"]
    assert report["execution_performed"] is False
