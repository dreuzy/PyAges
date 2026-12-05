# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Shared, path-independent helpers for the USGS article campaign."""

from __future__ import annotations

import hashlib
import json
import os
import platform
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping

import numpy as np

CAMPAIGN_SCHEMA_VERSION = 1
PROTOCOL_SCHEMA_VERSION = 1
REPOSITORY_ROOT = Path(__file__).resolve().parents[3]


def sha256_file(path: Path) -> str:
    """Return the uppercase SHA-256 digest of a file."""
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest().upper()


def json_value(value: object) -> object:
    """Convert NumPy, path, mapping, and sequence values to JSON values."""
    if isinstance(value, np.generic):
        return value.item()
    if isinstance(value, np.ndarray):
        return value.tolist()
    if isinstance(value, Mapping):
        return {str(key): json_value(item) for key, item in value.items()}
    if isinstance(value, (tuple, list)):
        return [json_value(item) for item in value]
    if isinstance(value, Path):
        return value.as_posix()
    return value


def canonical_json_bytes(payload: object) -> bytes:
    """Return stable JSON bytes used for semantic campaign hashes."""
    return (
        json.dumps(
            json_value(payload),
            ensure_ascii=False,
            sort_keys=True,
            separators=(",", ":"),
            allow_nan=False,
        )
        + "\n"
    ).encode("utf-8")


def write_json(path: Path, payload: object, *, canonical: bool = False) -> None:
    """Write JSON atomically, optionally using the canonical serialization."""
    path.parent.mkdir(parents=True, exist_ok=True)
    data = (
        canonical_json_bytes(payload)
        if canonical
        else (
            json.dumps(
                json_value(payload),
                indent=2,
                ensure_ascii=False,
                allow_nan=False,
            )
            + "\n"
        ).encode("utf-8")
    )
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_bytes(data)
    temporary.replace(path)


def utc_now() -> str:
    """Return the current UTC timestamp in ISO 8601 form."""
    return datetime.now(timezone.utc).isoformat()


def relative_path(path: Path, root: Path) -> str:
    """Return a portable relative path constrained below a campaign root."""
    try:
        return path.resolve().relative_to(root.resolve()).as_posix()
    except ValueError as exc:
        raise ValueError(f"{path} is outside campaign root {root}") from exc


def git_value(*args: str) -> str:
    """Return stripped Git output or an empty string when Git fails."""
    result = subprocess.run(
        ["git", *args],
        cwd=REPOSITORY_ROOT,
        check=False,
        capture_output=True,
        text=True,
    )
    return result.stdout.strip() if result.returncode == 0 else ""


def execution_metadata() -> dict[str, Any]:
    """Volatile metadata kept outside semantic manifests."""
    try:
        import pyages

        pyages_version = pyages.__version__
        pyages_path = str(Path(pyages.__file__).resolve())
    except Exception:
        pyages_version = "unavailable"
        pyages_path = "unavailable"
    return {
        "generated_utc": utc_now(),
        "git_commit": git_value("rev-parse", "HEAD"),
        "git_branch": git_value("branch", "--show-current"),
        "git_dirty": bool(git_value("status", "--porcelain")),
        "python": sys.version,
        "python_executable": sys.executable,
        "platform": platform.platform(),
        "pyages_version": pyages_version,
        "pyages_path": pyages_path,
        "python_no_user_site": os.environ.get("PYTHONNOUSERSITE", ""),
        "thread_environment": {
            name: os.environ.get(name, "")
            for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS")
        },
    }


def semantic_tree_manifest(
    root: Path, *, exclude_prefixes: tuple[str, ...] = ()
) -> dict[str, Any]:
    """Build a deterministic file inventory and semantic tree digest."""
    files = []
    for path in sorted(item for item in root.rglob("*") if item.is_file()):
        relative = path.relative_to(root).as_posix()
        if any(
            relative == prefix or relative.startswith(prefix.rstrip("/") + "/")
            for prefix in exclude_prefixes
        ):
            continue
        files.append(
            {
                "path": relative,
                "size_bytes": path.stat().st_size,
                "sha256": sha256_file(path),
            }
        )
    payload: dict[str, Any] = {
        "schema_version": CAMPAIGN_SCHEMA_VERSION,
        "files": files,
    }
    payload["semantic_sha256"] = (
        hashlib.sha256(canonical_json_bytes(payload)).hexdigest().upper()
    )
    return payload
