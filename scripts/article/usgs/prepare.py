# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Prepare every defensible USGS/TracerLPM campaign case from Git sources.

No optimization is performed here.  Source files are read without mutation;
all observations, histories, model coordinates, fixed parameters, bounds, and
hashes are written below one new campaign directory.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import re
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Mapping

import pandas as pd
import yaml
from openpyxl import load_workbook
from openpyxl.utils import get_column_letter

from .common import (
    REPOSITORY_ROOT,
    execution_metadata,
    semantic_tree_manifest,
    sha256_file,
    write_json,
)
from .sources import extract_and_audit, read_age_categories

DEFAULT_ARCHIVE = (
    REPOSITORY_ROOT
    / "data_core/sources/usgs/national_groundwater_age_v1_1"
    / "DataForNationalGroundwaterAge_1_1.zip"
)
DEFAULT_WORKBOOK = (
    REPOSITORY_ROOT / "data_core/sources/usgs/tracerlpm_v1_1" / "TracerLPM_V_1_1.xlsm"
)
TABLE4 = Path()
TABLE2 = Path()
WORKBOOK = Path()

MISSING = {"", "na", "nan", "none", "null", "-999", "-9999", "init. val."}
UNIT_BY_TRACER = {
    "3H": "TU",
    "3He(trit)": "TU",
    "SF6": "pptv",
    "CFC-11": "pptv",
    "CFC-12": "pptv",
    "CFC-113": "pptv",
    "14C": "pmC",
    "4He": "ccSTP/g",
}


def _workbook_float(value: object, *, location: str) -> float:
    """Return a numeric stored workbook value with an explicit type guard."""
    if isinstance(value, (int, float, str)):
        return float(value)
    raise TypeError(f"expected a numeric workbook value at {location}, got {value!r}")


HALF_LIFE_YEARS = {"3H": 12.32, "14C": 5730.0}


def as_float(value: object) -> float | None:
    """Return a finite float or ``None`` for missing and invalid values."""
    text = str(value).strip()
    if text.lower() in MISSING:
        return None
    try:
        number = float(text)
    except (TypeError, ValueError):
        return None
    return number if math.isfinite(number) else None


def effective(
    row: list[str], index: Mapping[str, int], result: str, initial: str
) -> float:
    """Select a fitted value, falling back to its published initial value."""
    value = as_float(row[index[result]])
    if value is None:
        value = as_float(row[index[initial]])
    if value is None:
        raise ValueError(f"missing effective value for {result}/{initial}")
    return value


def slug(value: str) -> str:
    """Convert a source label to a filesystem-safe identifier."""
    return re.sub(r"[^a-zA-Z0-9._-]+", "_", value).strip("_")


def decimal_year(raw: str) -> float:
    """Convert a supported date or spreadsheet serial to decimal year."""
    raw = raw.strip()
    parsed: datetime | None = None
    for pattern in ("%m/%d/%Y", "%Y-%m-%d"):
        try:
            parsed = datetime.strptime(raw, pattern)
            break
        except ValueError:
            pass
    if parsed is None:
        serial = as_float(raw)
        if serial is None:
            raise ValueError(f"unsupported sample date {raw!r}")
        parsed = datetime(1899, 12, 30) + timedelta(days=serial)
    start = datetime(parsed.year, 1, 1)
    end = datetime(parsed.year + 1, 1, 1)
    return (
        parsed.year + (parsed - start).total_seconds() / (end - start).total_seconds()
    )


def read_table() -> tuple[list[str], list[list[str]], list[bytes]]:
    """Read and structurally validate the authoritative USGS Table 4."""
    raw_lines = TABLE4.read_bytes().splitlines(keepends=True)
    decoded = [line.decode("cp1252").rstrip("\r\n") for line in raw_lines]
    table = list(csv.reader(decoded, delimiter="\t"))
    if not table or any(len(row) != len(table[0]) for row in table[1:]):
        raise RuntimeError("Table 4 is empty or structurally inconsistent")
    return table[0], table[1:], raw_lines


def group_rows(rows: list[list[str]], index: Mapping[str, int]):
    """Group single-row and multi-date Table 4 calibration cases."""
    groups: dict[tuple[str, str | int], list[tuple[int, list[str]]]] = defaultdict(list)
    for source_line, row in enumerate(rows, start=2):
        if row[index["LPM_TypeOfOpt"]] == "Multiple dates and tracers":
            key: tuple[str, str | int] = ("multi", row[index["SampleID"]])
        else:
            key = ("row", source_line)
        groups[key].append((source_line, row))
    return list(groups.values())


def component_parameter_names(family: str, prefix: str = "") -> list[str]:
    """Return normalized parameter names for one TracerLPM component."""
    names = [f"{prefix}mean_age"]
    if family in {"DM", "EPM", "PEM"}:
        names.append(f"{prefix}model_parameter_1")
    if family == "PEM":
        names.append(f"{prefix}model_parameter_2_delta")
    return names


def component_values(
    family: str,
    *,
    age: float,
    model1: float,
    model2: float,
    prefix: str = "",
) -> dict[str, float]:
    """Translate one TracerLPM component to validated PyAges coordinates."""
    if age <= 0.0:
        raise ValueError("mean age must be positive")
    result = {f"{prefix}mean_age": age}
    if family == "DM":
        if model1 <= 0.0:
            raise ValueError("DM dispersion parameter must be positive")
        result[f"{prefix}model_parameter_1"] = model1
    elif family == "EPM":
        if model1 < 0.0:
            raise ValueError("EPM ratio must be non-negative")
        result[f"{prefix}model_parameter_1"] = model1
    elif family == "PEM":
        # TracerLPM uses lower=0 as the documented screen-to-aquifer-base
        # limiting case.  Encode that limit as delta=0; finite screens retain
        # the positive difference lower-upper.
        delta = 0.0 if model2 == 0.0 else model2 - model1
        if model1 < 0.0 or delta < 0.0:
            raise ValueError("finite PEM requires lower ratio greater than upper ratio")
        result[f"{prefix}model_parameter_1"] = model1
        result[f"{prefix}model_parameter_2_delta"] = delta
    elif family != "EMM":
        raise ValueError(f"unsupported family {family!r}")
    return result


def parameter_contract(name: str, value: float) -> dict[str, Any]:
    """Build bounds, units, initialization, and prior for one parameter."""
    if name == "fraction_component_1":
        lower, upper, unit = 0.0, 1.0, "-"
    elif name.endswith("mean_age"):
        lower, upper, unit = 0.01, max(100.0, value * 3.0, value + 50.0), "year"
    elif name.endswith("model_parameter_2_delta"):
        lower = 0.0 if value == 0.0 else 1.0e-6
        upper, unit = max(10.0, value * 5.0 + 1.0), "dimensionless"
    elif name.endswith("model_parameter_1"):
        lower = 1.0e-6 if value > 0.0 else 0.0
        upper = max(10.0, value * 5.0 + 1.0)
        unit = "dimensionless"
    else:
        raise ValueError(name)
    if not lower <= value <= upper:
        raise ValueError(
            f"published {name}={value} outside generated bounds {lower, upper}"
        )
    width = upper - lower
    return {
        "name": name,
        "label": name,
        "unit": unit,
        "description": "Campaign coordinate translated from USGS Table 4.",
        "domain": {
            "min": lower if lower == 0.0 else 0.0,
            "min_inclusive": lower == 0.0,
            "max": 1.0 if name == "fraction_component_1" else None,
        },
        "calibration_range": [lower, upper],
        "init": value,
        "step": max(width * 0.02, 1.0e-6),
        "prior": {"type": "uniform", "min": lower, "max": upper, "unit": unit},
    }


def free_parameter_names(lpm_name: str, free_text: str) -> set[str]:
    """Translate the published free-parameter list to PyAges names."""
    tokens = {item.strip() for item in free_text.split(",") if item.strip()}
    if not lpm_name.startswith("BMM-"):
        family = lpm_name
        names: set[str] = set()
        if "Mean Age" in tokens:
            names.add("mean_age")
        if "Model Parm 1" in tokens and family in {"DM", "EPM", "PEM"}:
            names.add("model_parameter_1")
        if "Model Parm 2" in tokens and family == "PEM":
            names.add("model_parameter_2_delta")
        return names
    parts = lpm_name.split("-")
    first, second = parts[1], parts[2]
    names = set()
    if "Mean Age" in tokens:
        names.add("c1__mean_age")
    if "Model Parm 1" in tokens and first in {"DM", "EPM", "PEM"}:
        names.add("c1__model_parameter_1")
    if "Model Parm 2" in tokens and first == "PEM":
        names.add("c1__model_parameter_2_delta")
    if "Fraction" in tokens:
        names.add("fraction_component_1")
    if "2nd Mean Age" in tokens:
        names.add("c2__mean_age")
    # No released row advertises component-2 shape parameters as free.
    _ = second
    return names


def model_payload(row: list[str], index: Mapping[str, int]) -> dict[str, Any]:
    """Build the normalized single or mixture LPM payload for one source row."""
    lpm_name = row[index["LPM_Name"]]
    age1 = effective(row, index, "LPM_Age_C1_yrs", "LPM_I_Age_C1")
    model1_c1 = effective(row, index, "LPM_ModParm1_C1", "LPM_I_ModParm1_C1")
    model2_c1 = effective(row, index, "LPM_ModParm2_C1", "LPM_I_ModParm2_C1")
    if not lpm_name.startswith("BMM-"):
        parameters = component_values(
            lpm_name, age=age1, model1=model1_c1, model2=model2_c1
        )
        model = "tlpm_single"
        metadata: dict[str, Any] = {"family": lpm_name}
    else:
        _, family1, family2 = lpm_name.split("-")
        age2 = effective(row, index, "LPM_Age_C2", "LPM_I_Age_C2")
        model1_c2 = effective(row, index, "LPM_ModParm1_C2", "LPM_I_ModParm1_C2")
        model2_c2 = effective(row, index, "LPM_ModParm2_C2", "LPM_I_ModParm2_C2")
        fraction = effective(row, index, "LPM_Fraction_C1", "LPM_I_Fraction_C1")
        if not 0.0 <= fraction <= 1.0:
            raise ValueError("binary mixture fraction outside [0,1]")
        parameters = {"fraction_component_1": fraction}
        parameters.update(
            component_values(
                family1,
                age=age1,
                model1=model1_c1,
                model2=model2_c1,
                prefix="c1__",
            )
        )
        parameters.update(
            component_values(
                family2,
                age=age2,
                model1=model1_c2,
                model2=model2_c2,
                prefix="c2__",
            )
        )
        dic1 = as_float(row[index["LPM_DIC_C1"]]) or 1.0
        dic2 = as_float(row[index["LPM_DIC_C2"]]) or 1.0
        if dic1 <= 0.0 or dic2 <= 0.0:
            raise ValueError("binary 14C mixture requires positive DIC values")
        model = "tlpm_mixture"
        metadata = {
            "family": "BMM",
            "components": [family1, family2],
            "dic_component_1": dic1,
            "dic_component_2": dic2,
        }
    free = free_parameter_names(lpm_name, row[index["LPM_Parms"]])
    if not free:
        raise ValueError("no free parameter could be mapped")
    missing = sorted(free - set(parameters))
    if missing:
        raise ValueError(f"mapped free parameters absent from model: {missing}")
    fixed = {name: value for name, value in parameters.items() if name not in free}
    return {
        "tracerlpm_name": lpm_name,
        "pyages_model": model,
        "parameters": parameters,
        "free_parameters": [name for name in parameters if name in free],
        "fixed_parameters": fixed,
        "metadata": metadata,
    }


def helium_rate(row: list[str], index: Mapping[str, int]) -> tuple[float, str]:
    """Return the explicit or reconstructed terrigenic helium solution rate."""
    explicit = as_float(row[index["LPM_He_SolnRate_ccpgpyr"]])
    if explicit is not None and explicit >= 0.0:
        return explicit, "Table4 explicit LPM_He_SolnRate_ccpgpyr"
    uranium = as_float(row[index["LPM_U_ppm"]])
    thorium = as_float(row[index["LPM_Th_ppm"]])
    porosity = as_float(row[index["LPM_Porosity"]])
    density = as_float(row[index["LPM_BulkDensity"]])
    if (
        None in {uranium, thorium, porosity, density}
        or porosity is None
        or porosity <= 0.0
    ):
        raise ValueError("missing 4He solution-rate inputs")
    assert uranium is not None and thorium is not None and density is not None
    rate = density / porosity * (1.19e-13 * uranium + 2.88e-14 * thorium)
    return rate, "TracerLPM equation 21 from Table4 U/Th/porosity/density"


def prepare_campaign(  # noqa: C901
    campaign: Path,
    *,
    source_archive: Path = DEFAULT_ARCHIVE,
    workbook_path: Path = DEFAULT_WORKBOOK,
) -> dict[str, Any]:
    """Translate audited source rows into explicit, hashable calibration cases.

    Each case separates observations, tracer histories, unsaturated-zone travel
    times, saturated-flow model coordinates, fixed parameters and free bounds.
    No parameter estimation occurs during this preparation step.
    """
    global TABLE2, TABLE4, WORKBOOK
    campaign = campaign.resolve()
    if campaign.exists():
        raise RuntimeError(f"refusing to overwrite {campaign}")
    campaign.mkdir(parents=True)
    source_tables = campaign / "sources" / "tables"
    extract_and_audit(source_archive.resolve(), workbook_path.resolve(), source_tables)
    TABLE2 = source_tables / "Table_2_Ages.txt"
    TABLE4 = source_tables / "Table_4_LPM_ModOut.txt"
    WORKBOOK = workbook_path.resolve()
    inputs_root = campaign / "inputs"
    cases_root = inputs_root / "cases"
    histories_root = inputs_root / "histories"
    cases_root.mkdir(parents=True)
    histories_root.mkdir()

    headers, rows, raw_lines = read_table()
    index = {name: position for position, name in enumerate(headers)}
    required = {
        "StudyUnit",
        "StudyArea",
        "SampleID",
        "SampleDate",
        "LPM_I_UZtt",
        "LPM_Name",
        "LPM_Parms",
        "LPM_ChiSqr",
        "LPM_TypeOfOpt",
        "LPM_Age_C1_yrs",
        "LPM_ModParm1_C1",
        "LPM_ModParm2_C1",
        "LPM_Fraction_C1",
        "LPM_Age_C2",
        "LPM_ModParm1_C2",
        "LPM_ModParm2_C2",
        "LPM_TracersMod",
        "LPM_TimeStepOfInput",
        "LPM_DIC_C1",
        "LPM_DIC_C2",
        "LPM_U_ppm",
        "LPM_Th_ppm",
        "LPM_Porosity",
        "LPM_BulkDensity",
        "LPM_He_SolnRate_ccpgpyr",
    }
    absent = sorted(required - set(index))
    if absent:
        raise RuntimeError(f"Table4 missing required columns: {absent}")

    age_categories = read_age_categories(TABLE2)
    workbook = load_workbook(WORKBOOK, read_only=True, data_only=False, keep_vba=True)
    sheet = workbook["StoredTracerData"]
    stored_rows = list(sheet.iter_rows(values_only=True))
    meta_tracer = stored_rows[3]
    meta_units = stored_rows[4]
    meta_location = stored_rows[5]
    workbook_hash = sha256_file(WORKBOOK)

    registry_rows: list[dict[str, Any]] = []
    prepared_cases: list[dict[str, Any]] = []
    history_specs: dict[str, dict[str, Any]] = {}
    blocker_counts: Counter[str] = Counter()

    for group in group_rows(rows, index):
        first_line, first = group[0]
        sample_id = first[index["SampleID"]]
        lpm_name = first[index["LPM_Name"]]
        multi = len(group) > 1
        key = (
            f"{slug(sample_id)}__MULTI"
            if multi
            else f"{slug(sample_id)}__L{first_line}"
        )
        declared = {
            name.strip()
            for _, row in group
            for name in row[index["LPM_TracersMod"]].split(",")
            if name.strip()
        }
        blockers: list[str] = []
        if lpm_name.startswith("BMM-") and "4He" in declared:
            blockers.append("published_bmm_4he_output_semantics_unresolved")
        try:
            model = model_payload(first, index)
        except Exception as exc:
            model = None
            blockers.append(f"model_mapping:{type(exc).__name__}:{exc}")

        observations: list[dict[str, Any]] = []
        for source_line, row in group:
            sample_date = decimal_year(row[index["SampleDate"]])
            uz_years = as_float(row[index["LPM_UZtt_yrs"]])
            if uz_years is None:
                uz_years = as_float(row[index["LPM_I_UZtt"]])
            if uz_years is None or uz_years < 0.0:
                blockers.append(f"line_{source_line}:invalid_UZ_time")
                continue
            step = as_float(row[index["LPM_TimeStepOfInput"]])
            if step is None or not (
                math.isclose(step, 0.5, rel_tol=0.0, abs_tol=1.0e-8)
                or math.isclose(step, 1.0 / 12.0, rel_tol=0.0, abs_tol=1.0e-8)
            ):
                blockers.append(f"line_{source_line}:unsupported_input_step:{step}")
                continue
            for slot in range(10):
                tracer = row[108 + slot].strip()
                if not tracer or tracer not in declared:
                    continue
                measured = as_float(row[50 + 2 * slot])
                error = as_float(row[51 + 2 * slot])
                published = as_float(row[40 + slot])
                if measured is None:
                    continue
                if error is None or error <= 0.0 or published is None:
                    blockers.append(
                        f"line_{source_line}_slot_{slot + 1}:incomplete_objective_value"
                    )
                    continue
                history_identifier = row[118 + slot].strip()
                scale = as_float(row[128 + slot])
                uz_treatment = row[138 + slot].strip()
                element = f"obs_L{source_line}_S{slot + 1}_{slug(tracer)}"
                record: dict[str, Any] = {
                    "element": element,
                    "source_line": source_line,
                    "source_slot": slot + 1,
                    "tracer": tracer,
                    "unit": UNIT_BY_TRACER[tracer],
                    "date": sample_date,
                    "observed": measured,
                    "sigma": error,
                    "published_modeled": published,
                    "uz_years": uz_years,
                    "uz_years_physical": uz_years,
                    "uz_years_effective": uz_years,
                    "uz_rounding_rule": "none",
                    "uz_treatment": uz_treatment,
                    "apply_uz": uz_treatment == "by UZ parm",
                    "input_step_years": step,
                }
                if tracer == "4He":
                    try:
                        rate, origin = helium_rate(row, index)
                        record.update(
                            production_rate=rate, production_rate_origin=origin
                        )
                    except Exception as exc:
                        blockers.append(f"line_{source_line}_slot_{slot + 1}:4He:{exc}")
                else:
                    source_tracer = "3H" if tracer == "3He(trit)" else tracer
                    if not history_identifier or scale is None:
                        blockers.append(
                            f"line_{source_line}_slot_{slot + 1}:missing_history_contract"
                        )
                    else:
                        payload = (
                            f"{source_tracer}\0{history_identifier}\0{scale:.17g}\0{step:.17g}"
                        ).encode("utf-8")
                        history_name = (
                            f"history_{hashlib.sha256(payload).hexdigest()[:16]}"
                        )
                        record.update(
                            history_name=history_name,
                            history_source_tracer=source_tracer,
                            history_identifier=history_identifier,
                            history_scale_factor=scale,
                        )
                        history_specs.setdefault(
                            history_name,
                            {
                                "source_tracer": source_tracer,
                                "identifier": history_identifier,
                                "scale": scale,
                                "step": step,
                            },
                        )
                observations.append(record)

        if not observations:
            blockers.append("no_complete_observation")
        if multi and len(observations) < 2:
            blockers.append("multi_date_group_not_reconstructed")

        status = "included_full_campaign" if not blockers else "blocked"
        for blocker in dict.fromkeys(blockers):
            blocker_counts[blocker.split(":", 1)[0]] += 1
        age_category = ""
        age_category = age_categories.get((sample_id, first[index["SampleDate"]]), "")
        registry_rows.append(
            {
                "candidate_key": key,
                "sample_id": sample_id,
                "source_lines": ";".join(str(line) for line, _ in group),
                "row_count": len(group),
                "reference_composite_non_replayable": len(group) > 1,
                "study_unit": first[index["StudyUnit"]],
                "study_area": first[index["StudyArea"]],
                "age_category": age_category,
                "lpm_name": lpm_name,
                "free_parameters_declared": first[index["LPM_Parms"]],
                "modeled_tracers": "+".join(sorted(declared)),
                "observation_count": len(observations),
                "campaign_status": status,
                "blockers": ";".join(dict.fromkeys(blockers)),
                "historical_tracerlpm_reoptimization": (
                    "not_exactly_reproducible: row-specific Solver bounds/options/tolerances absent"
                ),
            }
        )
        if blockers:
            continue
        assert model is not None
        case_dir = cases_root / key
        lpm_root = case_dir / "lpm"
        model_dir = lpm_root / model["pyages_model"]
        model_dir.mkdir(parents=True)
        parameters = [
            parameter_contract(name, float(value))
            for name, value in model["parameters"].items()
        ]
        yaml_document = {
            "model": model["pyages_model"],
            "version": 1,
            "tracerlpm": model["metadata"],
            "parameters": parameters,
            "notes": (
                "Isolated campaign bounds; not historical TracerLPM Solver bounds. "
                "Published values are exact initial coordinates."
            ),
        }
        (model_dir / "params.yaml").write_text(
            yaml.safe_dump(yaml_document, sort_keys=False, allow_unicode=True),
            encoding="utf-8",
        )
        observation_path = case_dir / "observations.tsv"
        with observation_path.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
            writer.writerow(["element", "concentration", "error", "unit", "date"])
            for item in observations:
                writer.writerow(
                    [
                        item["element"],
                        format(item["observed"], ".17g"),
                        format(item["sigma"], ".17g"),
                        item["unit"],
                        format(item["date"], ".17g"),
                    ]
                )
        case = {
            "schema_version": 1,
            "candidate_key": key,
            "sample_id": sample_id,
            "source_lines": [line for line, _ in group],
            "reference_composite_non_replayable": len(group) > 1,
            "source_row_sha256": [
                hashlib.sha256(raw_lines[line - 1]).hexdigest().upper()
                for line, _ in group
            ],
            "study_unit": first[index["StudyUnit"]],
            "study_area": first[index["StudyArea"]],
            "age_category": age_category,
            "fit_type": (
                "median_range"
                if "Median of a range" in first[index["Comments"]]
                else "standard_fit"
            ),
            "published_chi_square": as_float(first[index["LPM_ChiSqr"]]),
            "model": model,
            "observations": observations,
            "observation_file": observation_path.relative_to(campaign).as_posix(),
            "lpm_directory": lpm_root.relative_to(campaign).as_posix(),
            "parameter_yaml": (model_dir / "params.yaml")
            .relative_to(campaign)
            .as_posix(),
            "parameter_yaml_sha256": sha256_file(model_dir / "params.yaml"),
            "comparison_scope": (
                "published TracerLPM conditional interpretation versus an equivalent "
                "reconstructed forward target; not independent groundwater-age truth"
            ),
        }
        write_json(case_dir / "case.json", case)
        prepared_cases.append(case)

    # Materialize every unique atmospheric history exactly once.
    history_manifest: list[dict[str, Any]] = []
    for history_name, spec in sorted(history_specs.items()):
        matching = [
            column
            for column in range(5, sheet.max_column + 1)
            if meta_tracer[column - 1] == spec["source_tracer"]
            and meta_location[column - 1] == spec["identifier"]
        ]
        if len(matching) != 1:
            raise RuntimeError(f"history match {spec} returned columns {matching}")
        column = matching[0]
        step = float(spec["step"])
        count = (
            0 if math.isclose(step, 1.0 / 12.0, abs_tol=1.0e-8) else int(step * 12) - 1
        )
        stride = count + 1
        derived: list[tuple[float, float, str]] = []
        for excel_row in range(2168, 8, -stride):
            year = _workbook_float(
                stored_rows[excel_row - 1][3], location=f"D{excel_row}"
            )
            values = [
                _workbook_float(
                    stored_rows[source_row - 1][column - 1],
                    location=f"{get_column_letter(column)}{source_row}",
                )
                for source_row in range(excel_row - count, excel_row + 1)
            ]
            derived.append(
                (
                    year,
                    sum(values) / len(values) * float(spec["scale"]),
                    f"mean_{len(values)}_stored_months",
                )
            )
        derived.append(
            (
                _workbook_float(stored_rows[7][3], location="D8"),
                _workbook_float(
                    stored_rows[7][column - 1],
                    location=f"{get_column_letter(column)}8",
                )
                * float(spec["scale"]),
                "terminal_2030_value",
            )
        )
        if spec["source_tracer"] == "14C":
            derived.extend(
                (
                    float(source_row[0]),
                    float(source_row[1]) * float(spec["scale"]),
                    "NH_IntCal13_append",
                )
                for source_row in stored_rows[7:]
                if isinstance(source_row[0], (int, float))
                and float(source_row[0]) < 1850.0
                and isinstance(source_row[1], (int, float))
            )
        derived.sort(key=lambda item: item[0])
        if len({item[0] for item in derived}) != len(derived):
            raise RuntimeError(f"duplicate history dates for {history_name}")
        target = histories_root / history_name
        target.mkdir()
        recharge = target / "recharge.csv"
        with recharge.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream, lineterminator="\n")
            writer.writerow(["date", "concentration"])
            writer.writerows(
                (format(year, ".17g"), format(value, ".17g"))
                for year, value, _ in derived
            )
        definition = {
            "unit": UNIT_BY_TRACER[spec["source_tracer"]],
            "recharge": True,
            "scientific_scope": {
                "source": "USGS TracerLPM 1.1.0 StoredTracerData",
                "tracer": spec["source_tracer"],
                "history_identifier": spec["identifier"],
                "scale_factor": spec["scale"],
                "input_step_years": step,
                "status": "conditional reconstruction from statically audited VBA rule",
            },
        }
        if spec["source_tracer"] in HALF_LIFE_YEARS:
            definition["half_life"] = HALF_LIFE_YEARS[spec["source_tracer"]]
        definition_path = target / f"{history_name}.yaml"
        definition_path.write_text(
            yaml.safe_dump(definition, sort_keys=False, allow_unicode=True),
            encoding="utf-8",
        )
        lineage = target / "lineage.csv"
        with lineage.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream, lineterminator="\n")
            writer.writerow(
                [
                    "history_name",
                    "source_tracer",
                    "source_units",
                    "identifier",
                    "scale_factor",
                    "input_step_years",
                    "decimal_year",
                    "value",
                    "transformation",
                    "source_workbook_sha256",
                    "source_sheet",
                    "source_column",
                ]
            )
            for year, value, transformation in derived:
                writer.writerow(
                    [
                        history_name,
                        spec["source_tracer"],
                        meta_units[column - 1],
                        spec["identifier"],
                        format(float(spec["scale"]), ".17g"),
                        format(step, ".17g"),
                        format(year, ".17g"),
                        format(value, ".17g"),
                        transformation,
                        workbook_hash,
                        "StoredTracerData",
                        get_column_letter(column),
                    ]
                )
        history_manifest.append(
            {
                "history_name": history_name,
                **spec,
                "source_column": get_column_letter(column),
                "source_units": meta_units[column - 1],
                "row_count": len(derived),
                "recharge_file": recharge.relative_to(campaign).as_posix(),
                "recharge_sha256": sha256_file(recharge),
                "definition_file": definition_path.relative_to(campaign).as_posix(),
                "definition_sha256": sha256_file(definition_path),
                "lineage_file": lineage.relative_to(campaign).as_posix(),
                "lineage_sha256": sha256_file(lineage),
            }
        )

    registry = pd.DataFrame(registry_rows)
    registry.to_csv(campaign / "case_registry.csv", index=False)
    pd.DataFrame(history_manifest).to_csv(
        campaign / "history_manifest.csv", index=False
    )
    counts = {
        "source_rows": len(rows),
        "distinct_cases_after_multi_date_grouping": len(registry),
        "included_cases": len(prepared_cases),
        "blocked_cases": int((registry["campaign_status"] == "blocked").sum()),
        "unique_histories": len(history_manifest),
    }
    expected_counts = {
        "source_rows": 1282,
        "distinct_cases_after_multi_date_grouping": 1279,
        "included_cases": 1138,
        "blocked_cases": 141,
        "unique_histories": 164,
    }
    if counts != expected_counts:
        raise RuntimeError(
            f"unexpected prepared population: {counts} != {expected_counts}"
        )
    if dict(blocker_counts) != {"published_bmm_4he_output_semantics_unresolved": 141}:
        raise RuntimeError(f"unexpected blocked reasons: {dict(blocker_counts)}")
    plan = {
        "schema_version": 1,
        "campaign_kind": "pyages-article-usgs-relative-l1",
        "counts": counts,
        "blocked_reason_counts": dict(blocker_counts),
        "case_files": [
            (cases_root / case["candidate_key"] / "case.json")
            .relative_to(campaign)
            .as_posix()
            for case in prepared_cases
        ],
        "source_hashes": {
            "sources/tables/Table_4_LPM_ModOut.txt": sha256_file(TABLE4),
            "data_core/sources/usgs/tracerlpm_v1_1/TracerLPM_V_1_1.xlsm": workbook_hash,
            "scripts/article/usgs/prepare.py": sha256_file(Path(__file__).resolve()),
        },
        "scientific_limits": [
            "Published TracerLPM outputs are conditional benchmark interpretations, not truth.",
            "Historical row-specific Solver bounds, options and stopping tolerances are unavailable.",
            "BMM rows using 4He remain excluded because archived output semantics conflict with the documented mixture.",
            "Table4 LPM_Meas values are used as archived calibration values; their upstream corrections are not re-derived.",
            "Campaign bounds are explicit sensitivity bounds, not claimed historical TracerLPM bounds.",
        ],
    }
    write_json(campaign / "campaign_plan.json", plan)
    write_json(
        campaign / "execution_metadata.json", execution_metadata(), canonical=False
    )
    write_json(
        campaign / "progress.json",
        {
            "status": "prepared",
            "percent": 0.0,
            "included_cases": len(prepared_cases),
            "completed_direct": 0,
            "completed_deterministic": 0,
            "completed_mcmc_screen": 0,
            "completed_analysis": 0,
        },
    )
    input_manifest = semantic_tree_manifest(inputs_root)
    plan["base_inputs_manifest"] = {
        "semantic_sha256": input_manifest["semantic_sha256"],
        "file_count": len(input_manifest["files"]),
        "size_bytes": sum(item["size_bytes"] for item in input_manifest["files"]),
    }
    write_json(campaign / "campaign_plan.json", plan)
    write_json(
        campaign / "prepared_inputs_manifest.json", input_manifest, canonical=True
    )
    print(json.dumps(plan["counts"], ensure_ascii=False), flush=True)
    return plan


def main() -> None:
    """Prepare a portable USGS campaign root from command-line inputs."""
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--output", "--campaign", dest="campaign", type=Path, required=True
    )
    parser.add_argument("--source-archive", type=Path, default=DEFAULT_ARCHIVE)
    parser.add_argument("--workbook", type=Path, default=DEFAULT_WORKBOOK)
    args = parser.parse_args()
    prepare_campaign(
        args.campaign,
        source_archive=args.source_archive,
        workbook_path=args.workbook,
    )


if __name__ == "__main__":
    main()
