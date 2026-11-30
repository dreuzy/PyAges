# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1
# This file reads the practical parameter sheet that accompanies each LPM.

"""Read the practical parameter sheet that accompanies an LPM.

Take the shifted exponential model as an example. Its Python class contains the
equations, while ``data_core/data_lpm/exp_shifted/params.yaml`` answers the
questions needed to use those equations in a study:

* Which parameters exist (``mu`` and ``shift``)?
* In which units are they expressed?
* Which values make scientific sense?
* Over which finite interval may calibration search?
* From which values should calibration start?
* Which proposal steps and prior information should MH use?

This module reads that sheet and offers three useful views of it:

``document``
    The YAML as it was written, useful when producing a report.
``schema``
    The same information after all required values and relationships have been
    checked, useful for calculations.
``snapshot``
    The document and schema kept together with a unique identifier for the
    exact file revision used to construct a model.

PyAges remembers a previously checked file to avoid repeating the work, but it
first verifies that the file has not changed. Consequently, correcting
``params.yaml`` is taken into account by the next model that is constructed,
while a model already running keeps the rules with which it started.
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
class LpmParameterSnapshot:
    """Keep the complete parameter sheet used to construct one model.

    Think of this object as the copy filed with an experiment. It contains:

    * ``schema``: the checked rules actually used by the calculations;
    * ``parameters_sha256``: a long identifier acting like a serial number for
      this exact revision of the file;
    * the parsed YAML document, retained for reports and provenance.

    The document is returned only through :meth:`document_copy`. A report may
    therefore rearrange or annotate its copy without changing the model's
    calibration rules.
    """

    schema: LPMParameterSchema
    parameters_sha256: str
    _document: dict[str, Any]

    def document_copy(self) -> dict[str, Any]:
        """Return a copy of the YAML suitable for a report or exported record.

        Changes made to this dictionary remain local to the caller; they cannot
        modify the parameter sheet held by the model.
        """
        return copy.deepcopy(self._document)


@dataclass(frozen=True, slots=True)
class _CacheEntry:
    """Remember the last checked version of one parameter file.

    ``fingerprint`` is simply the file content exactly as read from disk. PyAges
    compares it with the current content: equality means that the already
    checked ``snapshot`` can be reused; a difference means that the new file
    must be read and checked again.
    """

    fingerprint: bytes
    snapshot: LpmParameterSnapshot


_PARAMS_CACHE: dict[Path, _CacheEntry] = {}
_PARAMS_CACHE_LOCK = threading.RLock()


def _params_path(model_name: str, data_dir: str | Path) -> Path:
    """Locate the parameter sheet belonging to a named model.

    For example, the root ``data_core/data_lpm`` and model ``exp_shifted`` lead
    to ``data_core/data_lpm/exp_shifted/params.yaml``.
    """
    return (Path(data_dir) / model_name / "params.yaml").resolve()


def _read_parameter_bytes(path: Path) -> bytes:
    """Read the parameter sheet exactly as it exists on disk.

    Reading the unmodified file content lets PyAges recognize the precise
    revision used by a run, including its comments and formatting. The content
    is translated into YAML in the next step. Errors mention the complete path
    so the user knows which model directory needs attention.
    """
    try:
        return path.read_bytes()
    except FileNotFoundError as exc:
        raise LPMParamsError(f"Missing params.yaml: {path}") from exc
    except OSError as exc:
        raise LPMParamsError(f"Cannot read params.yaml: {path}") from exc


def _read_cache_entry(model_name: str, data_dir: str | Path) -> _CacheEntry:
    """Read, understand, and check the current parameter sheet.

    This internal function follows the complete journey of ``params.yaml``:

    1. find the file for the requested model;
    2. read its current content;
    3. reuse the previous result if that content is unchanged;
    4. otherwise translate the YAML into a Python dictionary;
    5. check the scientific and calibration rules;
    6. keep the checked result for the next request.

    Several calibrations may request the same model at nearly the same time.
    The short protected sections below ensure that they share one consistent
    result without changing the meaning of the parameter sheet.
    """
    path = _params_path(model_name, data_dir)
    content = _read_parameter_bytes(path)
    # Reuse the previous reading only when the complete file is still identical.
    with _PARAMS_CACHE_LOCK:
        cached = _PARAMS_CACHE.get(path)
        if cached is not None and cached.fingerprint == content:
            return cached

    # Translate the file first into text, then into the dictionaries and lists
    # represented by YAML. Errors here usually indicate encoding or indentation
    # problems in params.yaml rather than an invalid scientific value.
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

    # This is the scientific check: names, units, domains, calibration ranges,
    # starting values, proposal steps, and priors must agree with one another.
    schema = parse_parameter_schema(document, expected_model=model_name)

    # Keep the rules, report copy, and file identifier in one snapshot so they
    # always describe the same revision of params.yaml.
    entry = _CacheEntry(
        fingerprint=content,
        snapshot=LpmParameterSnapshot(
            schema=schema,
            parameters_sha256=hashlib.sha256(content).hexdigest(),
            _document=document,
        ),
    )
    # Another request may have completed the same reading while this one was
    # checking the YAML. In that case, reuse its equivalent result.
    with _PARAMS_CACHE_LOCK:
        current = _PARAMS_CACHE.get(path)
        if current is not None and current.fingerprint == content:
            return current
        _PARAMS_CACHE[path] = entry
    return entry


def clear_params_cache() -> None:
    """Make PyAges forget parameter sheets it has already checked.

    This does not delete or modify any ``params.yaml`` file. Ordinary users do
    not need to call it: PyAges notices file changes automatically. The function
    is mainly useful in tests or when explicitly releasing stored information.
    """
    with _PARAMS_CACHE_LOCK:
        _PARAMS_CACHE.clear()


def load_parameter_document(
    model_name: str,
    data_dir: str | Path,
) -> dict[str, Any]:
    """Return a report-friendly copy of the checked parameter sheet.

    Choose this function when the original YAML organization or descriptive
    fields must be displayed, exported, or added to a report. The returned
    dictionary is independent: editing it cannot change a constructed LPM.

    Numerical code should normally use :func:`load_parameter_schema`, whose
    values have already been organized into explicit parameter definitions.
    """
    return _read_cache_entry(model_name, data_dir).snapshot.document_copy()


def load_parameter_schema(
    model_name: str,
    data_dir: str | Path,
) -> LPMParameterSchema:
    """Return the checked parameter rules used by calibration code.

    The result provides one clear definition per parameter: name, unit,
    mathematical domain, calibration interval, starting value, proposal step,
    and optional prior. It is read-only so that one part of a run cannot change
    the rules seen by another part.

    A missing file, malformed YAML, impossible interval, or inconsistent field
    raises :class:`LPMParamsError` with the model and field concerned.
    """
    return _read_cache_entry(model_name, data_dir).snapshot.schema


def load_parameter_snapshot(
    model_name: str,
    data_dir: str | Path,
) -> LpmParameterSnapshot:
    """Take the parameter-sheet photograph attached to a newly created LPM.

    Suppose a calibration starts with ``mu`` allowed between 1 and 100 years.
    If the YAML is later changed to 1--200 years, the running calibration must
    continue with 1--100: changing its rules halfway through would make the
    result impossible to interpret or reproduce. A model created afterwards,
    however, should use 1--200.

    The snapshot makes that behavior explicit. It keeps together the checked
    rules used by the model, a copy suitable for reports, and the identifier of
    the exact file revision from which both came.
    """
    return _read_cache_entry(model_name, data_dir).snapshot


def get_steps(
    schema: LPMParameterSchema,
) -> dict[str, float]:
    """Return the proposed movement scale for each MH parameter.

    For example, ``{"mu": 2.0}`` means that the sampler tries changes of about
    two years when exploring ``mu``. It does *not* mean that ``mu`` is limited
    to two years or has an uncertainty of two years. Parameters without a
    ``step`` are omitted.

    The returned dictionary is a copy and may be adjusted for one calibration
    without rewriting the model's parameter sheet.
    """
    return {
        parameter.name: parameter.step
        for parameter in schema.parameters
        if parameter.step is not None
    }


def get_priors(
    schema: LPMParameterSchema,
) -> dict[str, dict[str, Any]]:
    """Return the assumptions made before tracer observations are considered.

    A prior says which values were regarded as more or less plausible before
    fitting the observations. It is distinct from:

    * the mathematical domain, where the model equations are valid;
    * the calibration range, where this particular calculation may search.

    Parameters without a prior are omitted. The returned dictionaries are
    independent copies, so using them cannot change the parameter sheet kept by
    an existing model.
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
    "LpmParameterSnapshot",
    "LPMParamsError",
    "clear_params_cache",
    "get_priors",
    "get_steps",
    "load_parameter_document",
    "load_parameter_schema",
    "load_parameter_snapshot",
    "parse_parameter_schema",
]
