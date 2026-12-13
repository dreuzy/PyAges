# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Build a hash-locked, code-free transfer kit for article dependencies."""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path
from typing import Any

import yaml

from pyages import __version__
from scripts.common.io import write_json_atomic
from scripts.common.provenance import sha256_file
from scripts.release.validate_external_evidence import validate

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CONFIG = ROOT / "validation/tracerlpm/config/runner-config.article.example.yaml"
DEFAULT_REGISTRY = ROOT / "article/external_evidence.yaml"
DEFAULT_ENVIRONMENT = ROOT / "install/environment.yml"
DREAM_EVIDENCE_ID = "dreamzs-mh-rc1-m2"
LOCAL_CONFIG = Path("validation/tracerlpm/config/runner-config.article.local.yaml")
MANIFEST_NAME = "ARTICLE_TRANSFER_MANIFEST.json"


def _mapping(path: Path) -> dict[str, Any]:
    payload = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise TypeError(f"Expected a YAML mapping in {path}")
    return payload


def _git_head() -> str:
    completed = subprocess.run(
        ["git", "rev-parse", "HEAD"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    return completed.stdout.strip() if completed.returncode == 0 else "unavailable"


def _git_dirty() -> bool:
    completed = subprocess.run(
        ["git", "status", "--porcelain"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    return completed.returncode == 0 and bool(completed.stdout.strip())


def _file_entry(role: str, relative: Path, path: Path) -> dict[str, object]:
    return {
        "role": role,
        "path": relative.as_posix(),
        "bytes": path.stat().st_size,
        "sha256": sha256_file(path),
    }


def _copy_verified(
    source: Path,
    destination: Path,
    expected_sha256: str,
) -> None:
    source = source.resolve()
    if not source.is_file():
        raise FileNotFoundError(source)
    observed = sha256_file(source)
    if observed.lower() != expected_sha256.lower():
        raise RuntimeError(
            f"SHA-256 mismatch for {source}: {observed} != {expected_sha256}"
        )
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, destination)


def _write_deterministic_zip(source: Path, destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(
        destination,
        "w",
        compression=zipfile.ZIP_DEFLATED,
        compresslevel=9,
    ) as archive:
        for path in sorted(item for item in source.rglob("*") if item.is_file()):
            relative = path.relative_to(source).as_posix()
            info = zipfile.ZipInfo(relative, date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            archive.writestr(info, path.read_bytes(), compresslevel=9)


def build(  # noqa: C901
    workbook: Path,
    xll: Path,
    dream_archive: Path,
    output: Path,
    *,
    zip_output: Path | None = None,
    config_path: Path = DEFAULT_CONFIG,
    registry_path: Path = DEFAULT_REGISTRY,
    environment_path: Path = DEFAULT_ENVIRONMENT,
    allow_dirty: bool = False,
) -> dict[str, object]:
    """Validate and copy the external article dependencies into a fresh kit."""
    output = output.resolve()
    if output.exists():
        raise FileExistsError(f"Transfer-kit output already exists: {output}")
    if output.is_relative_to(ROOT.resolve()):
        raise ValueError("Transfer-kit output must be outside the Git repository")
    if zip_output is not None:
        zip_output = zip_output.resolve()
        if zip_output.exists():
            raise FileExistsError(f"Transfer-kit ZIP already exists: {zip_output}")
        if zip_output.is_relative_to(output):
            raise ValueError("Transfer-kit ZIP must be outside the output directory")
        if zip_output.is_relative_to(ROOT.resolve()):
            raise ValueError("Transfer-kit ZIP must be outside the Git repository")

    config_path = config_path.resolve()
    registry_path = registry_path.resolve()
    environment_path = environment_path.resolve()
    source_dirty = _git_dirty()
    if source_dirty and not allow_dirty:
        raise RuntimeError(
            "Refusing to build a transfer kit from a dirty source tree; "
            "commit the reviewed changes or pass --allow-dirty for development"
        )
    config = _mapping(config_path)
    workbook_relative = Path(str(config["workbook_path"]))
    xll_relative = Path(str(config["xll_path"]))
    for relative in (workbook_relative, xll_relative, LOCAL_CONFIG):
        if relative.is_absolute() or ".." in relative.parts:
            raise ValueError(f"Unsafe transfer-kit path: {relative}")

    dream_report = validate(
        registry_path,
        DREAM_EVIDENCE_ID,
        dream_archive,
        identity="pretag-candidate",
    )
    if dream_report["status"] != "valid":
        raw_errors = dream_report["errors"]
        errors = raw_errors if isinstance(raw_errors, list) else [raw_errors]
        raise RuntimeError(
            "DREAM evidence is not valid: " + "; ".join(str(error) for error in errors)
        )
    declared = dream_report["declared_archive"]
    if not isinstance(declared, dict):
        raise TypeError("DREAM validation did not return an archive declaration")
    dream_relative = Path("external/dream") / str(declared["filename"])

    output.parent.mkdir(parents=True, exist_ok=True)
    staging = Path(
        tempfile.mkdtemp(prefix=f".{output.name}-", dir=output.parent)
    ).resolve()
    try:
        _copy_verified(
            workbook,
            staging / workbook_relative,
            str(config["workbook_sha256"]),
        )
        _copy_verified(xll, staging / xll_relative, str(config["xll_sha256"]))
        _copy_verified(
            dream_archive,
            staging / dream_relative,
            str(declared["sha256"]),
        )
        local_config = staging / LOCAL_CONFIG
        local_config.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(config_path, local_config)

        copied = (
            ("tracerlpm-workbook", workbook_relative),
            ("tracerlpm-xll", xll_relative),
            ("dream-archive", dream_relative),
            ("tracerlpm-local-config", LOCAL_CONFIG),
        )
        file_entries = [
            _file_entry(role, relative, staging / relative) for role, relative in copied
        ]
        manifest: dict[str, object] = {
            "schema_version": 1,
            "kit_kind": "pyages-article-external-dependencies",
            "source_version": __version__,
            "source_commit": _git_head(),
            "source_dirty": source_dirty,
            "files": file_entries,
            "repository_requirements": [
                {
                    "path": path.resolve().relative_to(ROOT).as_posix(),
                    "sha256": sha256_file(path),
                }
                for path in (config_path, registry_path, environment_path)
            ],
            "dream_evidence": {
                "evidence_id": DREAM_EVIDENCE_ID,
                "execution": "forbidden",
                "declared_archive": declared,
            },
            "next_step": (
                "Run scripts/windows/bootstrap_article_machine.ps1 from the "
                "matching repository checkout."
            ),
        }
        write_json_atomic(staging / MANIFEST_NAME, manifest)
        staging.replace(output)
    except BaseException:
        shutil.rmtree(staging, ignore_errors=True)
        raise

    if zip_output is not None:
        _write_deterministic_zip(output, zip_output)
    report: dict[str, object] = {
        "status": "valid",
        "output": str(output),
        "manifest": str(output / MANIFEST_NAME),
        "files": len(file_entries),
    }
    if zip_output is not None:
        report["zip"] = {
            "path": str(zip_output),
            "bytes": zip_output.stat().st_size,
            "sha256": sha256_file(zip_output),
        }
    return report


def main(argv: list[str] | None = None) -> int:
    """Build a validated article dependency transfer kit from the command line."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workbook", type=Path, required=True)
    parser.add_argument("--xll", type=Path, required=True)
    parser.add_argument("--dream-archive", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--zip-output", type=Path)
    parser.add_argument("--allow-dirty", action="store_true")
    args = parser.parse_args(argv)
    report = build(
        args.workbook,
        args.xll,
        args.dream_archive,
        args.output,
        zip_output=args.zip_output,
        allow_dirty=args.allow_dirty,
    )
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
