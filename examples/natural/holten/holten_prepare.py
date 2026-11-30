# -*- coding: utf-8 -*-
# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Prepare the source data consumed by the Holten benchmark calculations.

The raw study table uses publication-specific columns and units. This module
selects the configured wells, validates local tracer metadata, converts the
three calibration tracers to PyAges tables, records helium-only diagnostics,
and writes both aggregated and per-well inputs. It performs preparation only;
model fitting and comparison with the article live in neighboring modules.
"""

from __future__ import annotations

from collections.abc import Hashable
from pathlib import Path
from typing import Any, cast

import numpy as np
import pandas as pd

from examples.natural.holten.holten_case import (
    HoltenContext,
    PreparedHoltenCase,
    build_context,
    decimal_year_from_sampling_date,
    dump_yaml,
    load_yaml,
    tracer_yaml_path,
)
from pyages._scalar_conversion import scalar_bool, scalar_float
from pyages.tracer.decay import rate_from_config

VALID_TRACERS = ("3H", "kr85", "39Ar")
TRACER_REQUIRED_SECTIONS = {
    "3H": ("premodern_input",),
    "kr85": ("old_endmember",),
    "39Ar": ("old_endmember",),
}
TRACER_OUTPUT_UNITS = {"3H": "TU", "kr85": "dpm/ccKr", "39Ar": "fraction_modern"}


def read_sampling_table(context: HoltenContext) -> pd.DataFrame:
    """Read the raw sampling table and add exact and rounded decimal dates."""
    frame = pd.read_csv(context.paths.sampling_raw_path, sep="\t")
    frame["Date_decimal_exact"] = frame["Date"].apply(decimal_year_from_sampling_date)
    frame["Date_decimal"] = frame["Date_decimal_exact"].round(
        context.date_round_decimals
    )
    return frame


def select_v1_wells(frame: pd.DataFrame, selected_wells: list[str]) -> pd.DataFrame:
    """Select configured wells and fail when any requested well is absent."""
    filtered = frame.loc[frame["ID"].isin(selected_wells)].copy()
    missing = sorted(set(selected_wells).difference(set(filtered["ID"])))
    if missing:
        raise ValueError(f"Missing selected wells in sampling_data.txt: {missing}")
    return filtered


def _is_missing(value: Any) -> bool:
    if pd.isna(value):
        return True
    if isinstance(value, str) and value.strip().upper() == "NA":
        return True
    return False


def _resolve_repo_relative(path_text: str, context: HoltenContext) -> Path:
    path = Path(path_text)
    if path.is_absolute():
        return path
    return context.paths.repo_root / path


def _load_local_tracer_yaml(
    tracer_name: str, context: HoltenContext
) -> tuple[Path, dict[str, Any]]:
    yaml_path = tracer_yaml_path(context, tracer_name)
    if not yaml_path.exists():
        raise FileNotFoundError(f"Missing Holten tracer YAML: {yaml_path}")
    return yaml_path, load_yaml(yaml_path)


def _validate_tracer_payload_shape(payload: dict[str, Any], yaml_path: Path) -> None:
    for key in ("unit", "half_life"):
        if key not in payload:
            raise ValueError(f"{yaml_path}: missing top-level key '{key}'")

    has_recharge = "recharge" in payload
    has_constant = "recharge_constant" in payload
    if has_recharge == has_constant:
        raise ValueError(
            f"{yaml_path}: exactly one of 'recharge' or 'recharge_constant' must be defined"
        )

    try:
        rate_from_config(payload)
    except ValueError as exc:
        raise ValueError(f"{yaml_path}: {exc}") from exc

    if has_constant:
        for key in ("datemin", "datemax"):
            if key not in payload:
                raise ValueError(f"{yaml_path}: missing '{key}' for constant recharge")
        if float(payload["datemin"]) >= float(payload["datemax"]):
            raise ValueError(f"{yaml_path}: datemin must be < datemax")


def _validate_holten_sections(
    payload: dict[str, Any], yaml_path: Path, context: HoltenContext
) -> tuple[dict[str, Any], dict[str, Any]]:
    holten = _required_mapping(payload, "holten", yaml_path)
    source = _required_mapping(holten, "source", yaml_path, prefix="holten")
    preparation = _required_mapping(holten, "preparation", yaml_path, prefix="holten")
    _require_keys(holten, ("reference",), yaml_path, "holten")
    _require_keys(
        source,
        ("observation_table", "observation_field", "observation_unit"),
        yaml_path,
        "holten.source",
    )
    _require_keys(
        preparation,
        ("input_normalization", "output_unit"),
        yaml_path,
        "holten.preparation",
    )

    if str(preparation["output_unit"]) != str(payload["unit"]):
        raise ValueError(f"{yaml_path}: holten.preparation.output_unit must match unit")

    _require_existing_source(
        source, "observation_table", yaml_path, context, "observation table"
    )

    if bool(payload.get("recharge", False)):
        _require_keys(
            source,
            ("recharge_file", "recharge_unit"),
            yaml_path,
            "holten.source",
        )
        _require_existing_source(
            source, "recharge_file", yaml_path, context, "recharge file"
        )
    return holten, preparation


def _required_mapping(
    parent: dict[str, Any], key: str, path: Path, prefix: str = ""
) -> dict[str, Any]:
    value = parent.get(key)
    qualified = f"{prefix}.{key}" if prefix else key
    if not isinstance(value, dict):
        raise ValueError(f"{path}: missing '{qualified}' section")
    return value


def _require_keys(
    section: dict[str, Any], keys: tuple[str, ...], path: Path, prefix: str
) -> None:
    for key in keys:
        if key not in section:
            raise ValueError(f"{path}: missing '{prefix}.{key}'")


def _require_existing_source(
    source: dict[str, Any],
    key: str,
    yaml_path: Path,
    context: HoltenContext,
    label: str,
) -> Path:
    path = _resolve_repo_relative(str(source[key]), context)
    if not path.exists():
        raise FileNotFoundError(f"{yaml_path}: {label} not found: {path}")
    return path


def _validate_tracer_specific_rules(
    tracer_name: str,
    holten: dict[str, Any],
    preparation: dict[str, Any],
    yaml_path: Path,
) -> None:
    for section_name in TRACER_REQUIRED_SECTIONS.get(tracer_name, ()):
        if section_name not in holten:
            raise ValueError(f"{yaml_path}: missing 'holten.{section_name}'")

    if tracer_name == "kr85":
        if (
            "krypton_air_fraction" not in preparation
            or "conversion_factor" not in preparation
        ):
            raise ValueError(
                f"{yaml_path}: kr85 requires krypton_air_fraction and conversion_factor"
            )
        if (
            float(preparation["krypton_air_fraction"]) <= 0
            or float(preparation["conversion_factor"]) <= 0
        ):
            raise ValueError(f"{yaml_path}: kr85 conversion constants must be > 0")
    if tracer_name == "39Ar":
        if str(preparation.get("value_scale")) != "fraction_of_modern":
            raise ValueError(
                f"{yaml_path}: 39Ar requires value_scale=fraction_of_modern"
            )


def validate_local_tracer_yaml(
    tracer_name: str, context: HoltenContext
) -> dict[str, Any]:
    """Validate one Holten tracer file and return its parsed configuration."""
    yaml_path, payload = _load_local_tracer_yaml(tracer_name, context)
    _validate_tracer_payload_shape(payload, yaml_path)
    holten, preparation = _validate_holten_sections(payload, yaml_path, context)
    _validate_tracer_specific_rules(tracer_name, holten, preparation, yaml_path)
    return payload


def _parse_history_file(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, sep="\t")


def _column_series(frame: pd.DataFrame, column: Hashable) -> pd.Series:
    """Return one unambiguous column and reject duplicate column labels."""
    selected = frame[column]
    if not isinstance(selected, pd.Series):
        raise ValueError(f"Expected one column named {column!r}, found duplicates")
    return selected


def _coerce_numeric_series(series: pd.Series, label: str) -> pd.Series:
    cleaned = series.astype(str).str.replace("..", ".", regex=False).str.strip()
    values = pd.Series(
        pd.to_numeric(cleaned, errors="coerce"), index=series.index, dtype=float
    )
    missing = values.isna()
    if missing.to_numpy().any():
        bad = cleaned.loc[missing].head(5).tolist()
        raise ValueError(f"Could not parse numeric values in {label}: {bad}")
    return values


def _prepare_3h_history(
    tracer_cfg: dict[str, Any], context: HoltenContext
) -> pd.DataFrame:
    source = tracer_cfg["holten"]["source"]
    path = _resolve_repo_relative(str(source["recharge_file"]), context)
    raw = _parse_history_file(path)
    value_col = next(col for col in raw.columns if col != "Date")
    history = pd.DataFrame(
        {
            "date": raw["Date"].astype(str).map(decimal_year_from_sampling_date),
            "concentration": raw[value_col].astype(float),
            "unit": tracer_cfg["unit"],
        }
    )
    return history.sort_values("date").reset_index(drop=True)


def _prepare_kr85_history(
    tracer_cfg: dict[str, Any], context: HoltenContext
) -> pd.DataFrame:
    source = tracer_cfg["holten"]["source"]
    prep = tracer_cfg["holten"]["preparation"]
    path = _resolve_repo_relative(str(source["recharge_file"]), context)
    raw = _parse_history_file(path)
    value_col = next(col for col in raw.columns if "[Bq/cbm air]" in col)
    factor = float(prep["conversion_factor"])
    values = _coerce_numeric_series(
        _column_series(raw, value_col), f"{path}:{value_col}"
    )
    history = pd.DataFrame(
        {
            "date": raw["Date"].astype(str).map(decimal_year_from_sampling_date),
            "concentration": values * factor,
            "unit": tracer_cfg["unit"],
        }
    )
    if "Kr85_error [Bq/cbm air]" in raw.columns:
        errors = _coerce_numeric_series(
            _column_series(raw, "Kr85_error [Bq/cbm air]"),
            f"{path}:Kr85_error [Bq/cbm air]",
        )
        history["error"] = errors * factor
    return history.sort_values("date").reset_index(drop=True)


def _prepare_39ar_history(
    tracer_cfg: dict[str, Any], reference_year: float
) -> pd.DataFrame:
    decay_rate = rate_from_config(tracer_cfg)
    assert decay_rate is not None
    mean_lifetime = 1.0 / decay_rate
    recharge_constant = float(tracer_cfg["recharge_constant"])
    old_endmember = float(tracer_cfg["holten"]["old_endmember"]["value"])
    min_age_to_show = max(
        350.0, -1.25 * mean_lifetime * np.log(max(old_endmember, 1e-6))
    )
    start_year = max(float(tracer_cfg["datemin"]), reference_year - min_age_to_show)
    dates = np.linspace(start_year, reference_year, 360)
    concentrations = recharge_constant * np.exp(-decay_rate * (reference_year - dates))
    history = pd.DataFrame(
        {
            "date": dates,
            "concentration": concentrations,
            "unit": [tracer_cfg["unit"]] * len(dates),
        }
    )
    history.attrs["display_kind"] = "reference_decay"
    history.attrs["reference_year"] = reference_year
    return history


def _prepare_tracer_history(
    tracer_name: str,
    tracer_cfg: dict[str, Any],
    context: HoltenContext,
    reference_year: float | None,
) -> pd.DataFrame:
    if tracer_name == "3H":
        return _prepare_3h_history(tracer_cfg, context)
    if tracer_name == "kr85":
        return _prepare_kr85_history(tracer_cfg, context)
    if tracer_name == "39Ar":
        if reference_year is None:
            raise ValueError("39Ar preparation requires a sampling reference year")
        return _prepare_39ar_history(tracer_cfg, reference_year)
    raise ValueError(f"Unsupported Holten tracer: {tracer_name}")


def build_prepared_tracer_directory(
    context: HoltenContext, reference_year: float | None = None
) -> dict[str, pd.DataFrame]:
    """Convert and write all configured recharge histories for model use."""
    histories: dict[str, pd.DataFrame] = {}
    context.paths.prepared_tracer_dir.mkdir(parents=True, exist_ok=True)
    for tracer_name in context.calibration_tracers:
        tracer_cfg = validate_local_tracer_yaml(tracer_name, context)
        out_dir = context.paths.prepared_tracer_dir / tracer_name
        out_dir.mkdir(parents=True, exist_ok=True)
        history = _prepare_tracer_history(
            tracer_name, tracer_cfg, context, reference_year
        )
        dump_yaml(out_dir / f"{tracer_name}.yaml", tracer_cfg)
        if bool(tracer_cfg.get("recharge", False)):
            history[["date", "concentration"]].to_csv(
                out_dir / "recharge.csv", index=False
            )
        histories[tracer_name] = history
    return histories


def convert_3h_record(row: pd.Series) -> dict[str, Any]:
    """Convert one non-missing tritium observation to the PyAges schema."""
    return {
        "element": "3H",
        "concentration": scalar_float(row["3H_TU"]),
        "error": scalar_float(row["3H_err"]),
        "unit": "TU",
        "date": scalar_float(row["Date_decimal"]),
    }


def convert_kr85_record(row: pd.Series) -> dict[str, Any]:
    """Convert one non-missing krypton-85 observation without changing units."""
    return {
        "element": "kr85",
        "concentration": scalar_float(row["Kr85_dpm_ccKr"]),
        "error": scalar_float(row["Kr85_err"]),
        "unit": "dpm/ccKr",
        "date": scalar_float(row["Date_decimal"]),
    }


def convert_39ar_record(row: pd.Series) -> dict[str, Any]:
    """Convert one argon-39 observation from percent modern to a fraction."""
    return {
        "element": "39Ar",
        "concentration": scalar_float(row["Ar39_pMC"]) / 100.0,
        "error": scalar_float(row["Ar39_err"]) / 100.0,
        "unit": "fraction_modern",
        "date": scalar_float(row["Date_decimal"]),
    }


OBSERVATION_CONVERSION_SPECS = (
    ("3H", "3H_TU", "TU", "3H_err", convert_3h_record, "none"),
    ("kr85", "Kr85_dpm_ccKr", "dpm/ccKr", "Kr85_err", convert_kr85_record, "none"),
    ("39Ar", "Ar39_pMC", "pMC", "Ar39_err", convert_39ar_record, "pMC / 100"),
)


def _optional_float(row: pd.Series, field: str) -> float:
    value: Any = row.get(field, np.nan)
    if _is_missing(value):
        return np.nan
    return float(value)


def _delta_ne_screening(delta_ne_pct: float) -> str:
    if np.isnan(delta_ne_pct):
        return "not_available"
    abs_delta = abs(delta_ne_pct)
    if abs_delta <= 10.0:
        return "limited_air_effects"
    if abs_delta <= 20.0:
        return "moderate_air_effects"
    return "strong_air_effects"


def _infer_default_3he_error(frame: pd.DataFrame) -> float:
    if "3He_err" not in frame.columns:
        return np.nan
    source = _column_series(frame, "3He_err")
    values = pd.Series(
        pd.to_numeric(source, errors="coerce"), index=source.index, dtype=float
    )
    values = values.loc[np.isfinite(values.to_numpy()) & (values.to_numpy() > 0.0)]
    if values.empty:
        return np.nan
    return float(values.median())


def build_helium_diagnostics(
    frame: pd.DataFrame,
    *,
    tritium_half_life_years: float,
) -> pd.DataFrame:
    """Derive audited helium quantities that diagnose the fourth observable.

    These columns support the Holten reproduction but are deliberately kept
    outside the three-tracer calibration table prepared by this module.
    """
    decay_rate = rate_from_config({"half_life": tritium_half_life_years})
    if decay_rate is None:  # pragma: no cover - explicit half-life invariant
        raise RuntimeError("tritium half-life did not produce a decay rate")
    tritium_mean_lifetime_years = 1.0 / decay_rate
    default_3he_err = _infer_default_3he_error(frame)
    records: list[dict[str, Any]] = []
    for _, row in frame.iterrows():
        well_id = str(row["ID"])
        tritium = _optional_float(row, "3H_TU")
        tritium_err = _optional_float(row, "3H_err")
        helium_trit = _optional_float(row, "3He_trit_TU")
        helium_trit_err_raw = _optional_float(row, "3He_err")
        helium_trit_err = helium_trit_err_raw
        helium_trit_err_source = "reported"
        if np.isnan(helium_trit_err_raw):
            if not np.isnan(helium_trit) and not np.isnan(default_3he_err):
                helium_trit_err = default_3he_err
                helium_trit_err_source = "median_fallback_selected_wells"
            elif np.isnan(helium_trit):
                helium_trit_err_source = "not_available"
            else:
                helium_trit_err_source = "missing"
        he4_terr = _optional_float(row, "He4_terr")
        he4_total = _optional_float(row, "He4")
        delta_ne_pct = _optional_float(row, "DeltaNe_pct")
        reported_age = _optional_float(row, "H3_He_age")
        reported_age_err = _optional_float(row, "H3_He_age_err")

        tritium_initial = np.nan
        if not np.isnan(tritium) and not np.isnan(helium_trit):
            tritium_initial = tritium + helium_trit

        tritium_initial_err = np.nan
        if not np.isnan(tritium_err) and not np.isnan(helium_trit_err):
            tritium_initial_err = float(np.hypot(tritium_err, helium_trit_err))

        ratio_age = np.nan
        if tritium > 0.0 and helium_trit >= 0.0:
            ratio_age = float(
                tritium_mean_lifetime_years * np.log1p(helium_trit / tritium)
            )

        records.append(
            {
                "well_id": well_id,
                "date": scalar_float(row["Date_decimal"]),
                "3H_TU": tritium,
                "3H_err": tritium_err,
                "3He_trit_TU": helium_trit,
                "3He_err_raw": helium_trit_err_raw,
                "3He_err": helium_trit_err,
                "3He_err_source": helium_trit_err_source,
                "tritium_initial_TU": tritium_initial,
                "tritium_initial_err": tritium_initial_err,
                "H3_He_age_yr": reported_age,
                "H3_He_age_err": reported_age_err,
                "H3_He_age_ratio_yr": ratio_age,
                "H3_He_age_ratio_delta_yr": ratio_age - reported_age
                if not np.isnan(ratio_age) and not np.isnan(reported_age)
                else np.nan,
                "He4_terr": he4_terr,
                "He4_total": he4_total,
                "DeltaNe_pct": delta_ne_pct,
                "DeltaNe_screening": _delta_ne_screening(delta_ne_pct),
            }
        )

    diagnostics = pd.DataFrame.from_records(records)
    if diagnostics.empty:
        return diagnostics

    diagnostics = diagnostics.sort_values(["well_id", "date"]).reset_index(drop=True)
    diagnostics.attrs["scope"] = "diagnostic_only"
    diagnostics.attrs["note"] = (
        "3H/3He and He4_terr are prepared for interpretation only; not part of the calibration dataset. "
        "When 3He_err is missing in the source table, the local Holten workflow uses the median reported "
        "3He_err from the selected wells as a fallback."
    )
    return diagnostics


def _convert_sampling_row(
    row: pd.Series,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    well_id = str(row["ID"])
    records: list[dict[str, Any]] = []
    prep_log: list[dict[str, Any]] = []
    for (
        element,
        source_field,
        raw_unit,
        err_field,
        converter,
        rule,
    ) in OBSERVATION_CONVERSION_SPECS:
        raw_value = row[source_field]
        raw_error = row[err_field]
        if _is_missing(raw_value) or _is_missing(raw_error):
            raise ValueError(
                f"Missing required value for well {well_id}, tracer {element}"
            )
        converted = converter(row)
        records.append({"well_id": well_id, **converted})
        prep_log.append(
            {
                "well_id": well_id,
                "element": element,
                "raw_value": scalar_float(raw_value),
                "raw_unit": raw_unit,
                "converted_value": float(converted["concentration"]),
                "converted_unit": converted["unit"],
                "conversion_rule": rule,
                "source_field": source_field,
            }
        )
    return records, prep_log


def convert_sampling_observations(
    frame: pd.DataFrame, context: HoltenContext
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Convert selected raw rows and return observations plus a preparation log."""
    records: list[dict[str, Any]] = []
    prep_log: list[dict[str, Any]] = []
    for _, row in frame.iterrows():
        row_records, row_prep_log = _convert_sampling_row(row)
        records.extend(row_records)
        prep_log.extend(row_prep_log)
    aggregated = pd.DataFrame.from_records(records)
    preparation_log = pd.DataFrame.from_records(prep_log)
    validate_converted_dataset(aggregated, context.selected_wells, aggregated_file=True)
    return aggregated, preparation_log


def validate_converted_dataset(
    frame: pd.DataFrame, selected_wells: list[str], aggregated_file: bool
) -> None:
    """Reject incomplete, non-finite, or scientifically inconsistent tables."""
    required = ["element", "concentration", "error", "unit", "date"]
    if aggregated_file:
        required = ["well_id", *required]
    missing = [column for column in required if column not in frame.columns]
    if missing:
        raise ValueError(f"Converted dataset missing columns: {missing}")

    _validate_converted_values(frame)
    _validate_converted_units_and_dates(frame)
    if aggregated_file:
        _validate_aggregated_rows(frame, selected_wells)
    else:
        _validate_per_well_rows(frame)


def _validate_converted_values(frame: pd.DataFrame) -> None:
    if set(frame["element"]) != set(VALID_TRACERS):
        raise ValueError(f"Unexpected tracer set: {sorted(set(frame['element']))}")
    if (
        frame["concentration"].isna().to_numpy().any()
        or frame["error"].isna().to_numpy().any()
    ):
        raise ValueError("Converted dataset contains missing numeric values")
    if (frame["error"].astype(float) <= 0).to_numpy().any():
        raise ValueError("Converted dataset contains non-positive errors")
    if (frame["concentration"].astype(float) < 0).to_numpy().any():
        raise ValueError("Converted dataset contains negative concentrations")
    if (
        float(
            frame.loc[frame["element"] == "39Ar", "concentration"].astype(float).max()
        )
        > 10
    ):
        raise ValueError(
            "39Ar values appear to still be in pMC, not fraction of modern"
        )


def _validate_converted_units_and_dates(frame: pd.DataFrame) -> None:
    for element, expected_unit in TRACER_OUTPUT_UNITS.items():
        got = frame.loc[frame["element"] == element, "unit"].iloc[0]
        if got != expected_unit:
            raise ValueError(f"Unexpected unit for {element}: {got} != {expected_unit}")

    dates = frame["date"].astype(float)
    if not scalar_bool(((dates >= 2010.0) & (dates < 2011.0)).all()):
        raise ValueError("Converted dataset contains dates outside the 2010 campaign")


def _validate_aggregated_rows(frame: pd.DataFrame, selected_wells: list[str]) -> None:
    unexpected_wells = sorted(set(frame["well_id"]).difference(selected_wells))
    if unexpected_wells:
        raise ValueError(f"Unexpected wells in aggregated dataset: {unexpected_wells}")
    if frame.duplicated(["well_id", "element", "date"]).any():
        raise ValueError("Duplicate well_id/element/date rows in aggregated dataset")
    expected_count = len(selected_wells) * len(VALID_TRACERS)
    if len(frame) != expected_count:
        raise ValueError(
            "Aggregated dataset does not contain the expected number of rows "
            f"({len(selected_wells)} wells x {len(VALID_TRACERS)} tracers)"
        )


def _validate_per_well_rows(frame: pd.DataFrame) -> None:
    if frame.duplicated(["element", "date"]).any():
        raise ValueError("Duplicate element/date rows in per-well dataset")
    if len(frame) != len(VALID_TRACERS):
        raise ValueError("Per-well dataset must contain exactly 3 V1 rows")


def write_aggregated_dataset(frame: pd.DataFrame, context: HoltenContext) -> Path:
    """Write one deterministic, tracer-ordered table for all selected wells."""
    context.paths.data_dir.mkdir(parents=True, exist_ok=True)
    ordered = cast(
        pd.DataFrame,
        frame.loc[:, ["well_id", "element", "concentration", "error", "unit", "date"]],
    ).copy()
    order_map = {"3H": 0, "kr85": 1, "39Ar": 2}
    ordered["_element_order"] = ordered["element"].map(
        lambda value: order_map.get(str(value))
    )
    ordered = ordered.sort_values(["well_id", "date", "_element_order"]).reset_index(
        drop=True
    )
    ordered = ordered.drop(columns="_element_order")
    ordered.to_csv(context.paths.aggregated_dataset_path, sep="\t", index=False)
    return context.paths.aggregated_dataset_path


def write_per_well_files(
    frame: pd.DataFrame, context: HoltenContext
) -> dict[str, Path]:
    """Write the validated five-column PyAges input table for each well."""
    paths: dict[str, Path] = {}
    for raw_well_id, group in frame.groupby("well_id"):
        well_id = str(raw_well_id)
        payload = cast(
            pd.DataFrame,
            group.loc[:, ["element", "concentration", "error", "unit", "date"]],
        ).copy()
        validate_converted_dataset(payload, [well_id], aggregated_file=False)
        out_path = context.paths.data_dir / f"holten_2010_{well_id}.txt"
        payload.to_csv(out_path, sep="\t", index=False)
        paths[well_id] = out_path
    return paths


def build_observed_by_well(frame: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """Return in-memory calibration observations keyed by well identifier."""
    observed_by_well: dict[str, pd.DataFrame] = {}
    for raw_well_id, group in frame.groupby("well_id"):
        well_id = str(raw_well_id)
        observed_by_well[well_id] = (
            cast(
                pd.DataFrame,
                group.loc[:, ["element", "concentration", "error", "unit", "date"]],
            )
            .copy()
            .reset_index(drop=True)
        )
    return observed_by_well


def _prepare_runtime_directories(context: HoltenContext) -> None:
    context.paths.data_dir.mkdir(parents=True, exist_ok=True)
    context.paths.generated_dir.mkdir(parents=True, exist_ok=True)


def prepare_holten_inputs(config_path: Path | None = None) -> PreparedHoltenCase:
    """Run the full deterministic preparation and return its shared case record."""
    context = build_context(config_path)
    _prepare_runtime_directories(context)

    sampling_raw = read_sampling_table(context)
    selected = select_v1_wells(sampling_raw, context.selected_wells)
    reference_year = scalar_float(selected["Date_decimal_exact"].median())
    tracer_histories = build_prepared_tracer_directory(
        context, reference_year=reference_year
    )
    observed_aggregated, preparation_log = convert_sampling_observations(
        selected, context
    )
    _, tritium_config = _load_local_tracer_yaml("3H", context)
    helium_diagnostics = build_helium_diagnostics(
        selected,
        tritium_half_life_years=float(tritium_config["half_life"]),
    )
    write_aggregated_dataset(observed_aggregated, context)
    if context.generate_per_well_files:
        write_per_well_files(observed_aggregated, context)

    return PreparedHoltenCase(
        context=context,
        sampling_raw=sampling_raw,
        observed_aggregated=observed_aggregated,
        observed_by_well=build_observed_by_well(observed_aggregated),
        tracer_histories=tracer_histories,
        preparation_log=preparation_log,
        helium_diagnostics=helium_diagnostics,
    )
