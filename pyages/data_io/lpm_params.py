# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1
# This file loads, validates, and caches the parameter definition of an LPM.

"""Load and cache validated LPM parameter definitions.

Schema validation is implemented by
:mod:`pyages.data_io._lpm_parameter_schema`. This module adds filesystem access
and content-keyed caching for validated documents and schemas.
"""

from __future__ import annotations

import copy
import hashlib
import threading
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

from pyages.data_io._lpm_parameter_schema import (
    LPMParameterDefinition,
    LPMParameterDomain,
    LPMParameterSchema,
    LPMParamsError,
    _thaw,
    parse_parameter_schema,
)


@dataclass(frozen=True, slots=True)
class _CacheEntry:
    """One parsed file and the exact byte content for which it is valid."""

    fingerprint: bytes
    parameters_sha256: str
    document: dict[str, Any]
    schema: LPMParameterSchema


_PARAMS_CACHE: dict[Path, _CacheEntry] = {}
_PARAMS_CACHE_LOCK = threading.RLock()


def _params_path(model_name: str, data_dir: str | Path) -> Path:
    """Return a normalized absolute path for one parameter file."""
    return (Path(data_dir) / model_name / "params.yaml").resolve()


def _read_parameter_bytes(path: Path) -> bytes:
    """Read one parameter file and normalize filesystem errors."""
    try:
        return path.read_bytes()
    except FileNotFoundError as exc:
        raise LPMParamsError(f"Missing params.yaml: {path}") from exc
    except OSError as exc:
        raise LPMParamsError(f"Cannot read params.yaml: {path}") from exc


def _read_cache_entry(model_name: str, data_dir: str | Path) -> _CacheEntry:
    """Return a cache entry matching the file's exact current content."""
    path = _params_path(model_name, data_dir)
    content = _read_parameter_bytes(path)
    with _PARAMS_CACHE_LOCK:
        cached = _PARAMS_CACHE.get(path)
        if cached is not None and cached.fingerprint == content:
            return cached

    try:
        text = content.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise LPMParamsError(f"params.yaml is not valid UTF-8: {path}") from exc
    try:
        document = yaml.safe_load(text) or {}
    except yaml.YAMLError as exc:
        raise LPMParamsError(f"Malformed params.yaml: {path}") from exc
    if not isinstance(document, dict):
        raise LPMParamsError(f"{model_name}: params.yaml root must be a mapping")
    schema = parse_parameter_schema(document, expected_model=model_name)

    entry = _CacheEntry(
        fingerprint=content,
        parameters_sha256=hashlib.sha256(content).hexdigest(),
        document=document,
        schema=schema,
    )
    with _PARAMS_CACHE_LOCK:
        current = _PARAMS_CACHE.get(path)
        if current is not None and current.fingerprint == content:
            return current
        _PARAMS_CACHE[path] = entry
    return entry


def clear_params_cache() -> None:
    """Discard all process-local parameter documents and validated schemas.

    Normal callers do not need manual invalidation because every load reads the
    file bytes and reuses a cached entry only when those bytes are unchanged.
    This hook is primarily useful for tests and explicit memory cleanup.
    """
    with _PARAMS_CACHE_LOCK:
        _PARAMS_CACHE.clear()


def load_parameter_document(
    model_name: str,
    data_dir: str | Path,
) -> dict[str, Any]:
    """Load a validated ``params.yaml`` document and return a defensive copy.

    Cache reuse requires byte-for-byte identical UTF-8 file content; file
    timestamps and sizes are not used as freshness indicators.
    """
    return copy.deepcopy(_read_cache_entry(model_name, data_dir).document)


def load_parameter_schema(
    model_name: str,
    data_dir: str | Path,
) -> LPMParameterSchema:
    """Load one validated immutable schema using content-aware cache reuse.

    The expected model name, field types, domains, calibration ranges, starts,
    steps, priors, and declared units are validated by the shared parser.
    Missing, unreadable, malformed, or inconsistent files raise
    :class:`LPMParamsError`.
    """
    return _read_cache_entry(model_name, data_dir).schema


def _load_parameter_schema_snapshot(
    model_name: str,
    data_dir: str | Path,
) -> tuple[LPMParameterSchema, str]:
    """Return one schema and the digest of the exact bytes parsed for it.

    Keeping both values in the same cache entry prevents construction
    provenance from hashing a later revision of ``params.yaml``.
    """
    entry = _read_cache_entry(model_name, data_dir)
    return entry.schema, entry.parameters_sha256


def get_steps(
    schema: LPMParameterSchema,
) -> dict[str, float]:
    """Return configured positive proposal steps in YAML declaration order.

    Parameters without a ``step`` field are omitted. The returned mapping is a
    new object and can be changed without modifying the immutable schema.
    """
    return {
        parameter.name: parameter.step
        for parameter in schema.parameters
        if parameter.step is not None
    }


def get_priors(
    schema: LPMParameterSchema,
) -> dict[str, dict[str, Any]]:
    """Return mutable copies of configured priors keyed by parameter name.

    Parameters without a prior are omitted. Nested frozen schema values are
    thawed so calibration code may consume ordinary dictionaries without being
    able to alter the cached immutable schema.
    """
    return {
        parameter.name: _thaw(parameter.prior)
        for parameter in schema.parameters
        if parameter.prior is not None
    }


__all__ = [
    "LPMParameterDefinition",
    "LPMParameterDomain",
    "LPMParameterSchema",
    "LPMParamsError",
    "clear_params_cache",
    "get_priors",
    "get_steps",
    "load_parameter_document",
    "load_parameter_schema",
    "parse_parameter_schema",
]
