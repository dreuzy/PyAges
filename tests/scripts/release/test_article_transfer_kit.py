# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

from __future__ import annotations

import json
from pathlib import Path

import pytest
import yaml

from scripts.common.provenance import sha256_file
from scripts.release import build_article_transfer_kit


def _inputs(root: Path) -> tuple[Path, Path, Path, Path, Path, Path]:
    workbook = root / "sources/qualified.xlsm"
    xll = root / "sources/qualified.xll"
    dream = root / "sources/dream.zip"
    workbook.parent.mkdir(parents=True)
    workbook.write_bytes(b"qualified workbook")
    xll.write_bytes(b"qualified xll")
    dream.write_bytes(b"frozen dream evidence")

    config = root / "validation/tracerlpm/config/runner-config.yaml"
    config.parent.mkdir(parents=True)
    config.write_text(
        yaml.safe_dump(
            {
                "workbook_path": "external/tracerlpm/qualified.xlsm",
                "workbook_sha256": sha256_file(workbook),
                "xll_path": "external/tracerlpm/qualified.xll",
                "xll_sha256": sha256_file(xll),
            }
        ),
        encoding="utf-8",
    )
    registry = root / "article/external_evidence.yaml"
    registry.parent.mkdir(parents=True)
    registry.write_text(
        yaml.safe_dump(
            {
                "schema_version": 1,
                "evidence": {
                    "dreamzs-mh-rc1-m2": {
                        "storage": "external",
                        "execution": "forbidden",
                        "inclusion_policy": "referenced",
                        "archive": {
                            "filename": dream.name,
                            "bytes": dream.stat().st_size,
                            "sha256": sha256_file(dream),
                            "persistent_url": None,
                        },
                    }
                },
            }
        ),
        encoding="utf-8",
    )
    environment = root / "install/environment.yml"
    environment.parent.mkdir(parents=True)
    environment.write_text("name: pyages-article-reproduction\n", encoding="utf-8")
    return workbook, xll, dream, config, registry, environment


def test_transfer_kit_is_hash_locked_and_deterministic(tmp_path, monkeypatch):
    root = tmp_path / "repository"
    workbook, xll, dream, config, registry, environment = _inputs(root)
    monkeypatch.setattr(build_article_transfer_kit, "ROOT", root)
    first = tmp_path / "first"
    second = tmp_path / "second"
    first_zip = tmp_path / "first.zip"
    second_zip = tmp_path / "second.zip"

    report = build_article_transfer_kit.build(
        workbook,
        xll,
        dream,
        first,
        zip_output=first_zip,
        config_path=config,
        registry_path=registry,
        environment_path=environment,
    )
    build_article_transfer_kit.build(
        workbook,
        xll,
        dream,
        second,
        zip_output=second_zip,
        config_path=config,
        registry_path=registry,
        environment_path=environment,
    )

    manifest = json.loads(
        (first / build_article_transfer_kit.MANIFEST_NAME).read_text(encoding="utf-8")
    )
    assert report["status"] == "valid"
    assert {entry["role"] for entry in manifest["files"]} == {
        "tracerlpm-workbook",
        "tracerlpm-xll",
        "dream-archive",
        "tracerlpm-local-config",
    }
    assert first_zip.read_bytes() == second_zip.read_bytes()


def test_transfer_kit_refuses_a_changed_workbook(tmp_path, monkeypatch):
    root = tmp_path / "repository"
    workbook, xll, dream, config, registry, environment = _inputs(root)
    monkeypatch.setattr(build_article_transfer_kit, "ROOT", root)
    workbook.write_bytes(b"changed")

    with pytest.raises(RuntimeError, match="SHA-256 mismatch"):
        build_article_transfer_kit.build(
            workbook,
            xll,
            dream,
            tmp_path / "kit",
            config_path=config,
            registry_path=registry,
            environment_path=environment,
        )


def test_transfer_kit_refuses_a_dirty_checkout_by_default(tmp_path, monkeypatch):
    root = tmp_path / "repository"
    workbook, xll, dream, config, registry, environment = _inputs(root)
    monkeypatch.setattr(build_article_transfer_kit, "ROOT", root)
    monkeypatch.setattr(build_article_transfer_kit, "_git_dirty", lambda: True)

    with pytest.raises(RuntimeError, match="dirty source tree"):
        build_article_transfer_kit.build(
            workbook,
            xll,
            dream,
            tmp_path / "kit",
            config_path=config,
            registry_path=registry,
            environment_path=environment,
        )
