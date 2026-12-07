# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1
# Pyright's pandas stubs cannot represent the heterogeneous campaign tables.
# pyright: reportArgumentType=false, reportAttributeAccessIssue=false, reportCallIssue=false, reportGeneralTypeIssues=false

"""Build the reader-facing USGS--TracerLPM case catalogue.

The generated documentation is deliberately self-contained.  It materializes
the compact case summaries and selected figures needed by Read the Docs, while
the raw chains remain in the versioned reproduction archive.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import re
import shutil
from datetime import date
from pathlib import Path
from typing import Any, Iterable, Mapping

import pandas as pd

EXPECTED_DIRECT_CASES = 900
EXPECTED_STANDARD_MCMC_CASES = 705
EXPECTED_QUALIFIED_CASES = 663
EXPECTED_NON_QUALIFIED_CASES = 42

DERIVED_COLUMNS = ("mean", "std", "p10", "p25", "p50", "p75", "p90")
_PRIVATE_UNAVAILABLE_COLUMNS = ("case_json",)
_ABSOLUTE_LOCAL_PATH = re.compile(r"(?:^|[\s\"'])(?:[A-Za-z]:[\\/]|/(?:home|Users)/)")


def _arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Build the 900-case USGS--TracerLPM Read the Docs catalogue."
    )
    parser.add_argument("--direct-csv", type=Path, required=True)
    parser.add_argument("--mcmc-audit-csv", type=Path, required=True)
    parser.add_argument("--tempered-root", type=Path, required=True)
    parser.add_argument("--ess-root", type=Path, required=True)
    parser.add_argument("--priority-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument(
        "--generated-on",
        default=date.today().isoformat(),
        help="ISO date recorded in the catalogue metadata.",
    )
    return parser.parse_args()


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest().upper()


def _bool(value: Any) -> bool:
    if isinstance(value, bool):
        return value
    if value is None or (isinstance(value, float) and math.isnan(value)):
        return False
    return str(value).strip().lower() in {"true", "1", "yes"}


def _number(value: Any) -> float | None:
    if value is None or value == "":
        return None
    try:
        result = float(value)
    except (TypeError, ValueError):
        return None
    return result if math.isfinite(result) else None


def _integer(value: Any) -> int | None:
    number = _number(value)
    return None if number is None else int(number)


def _public_unavailable_ledger(unavailable: pd.DataFrame) -> pd.DataFrame:
    """Remove machine-local provenance from the reader-facing ledger."""
    missing = [
        column for column in _PRIVATE_UNAVAILABLE_COLUMNS if column not in unavailable
    ]
    if missing:
        raise ValueError(
            "The unavailable-case ledger is missing private provenance columns: "
            + ", ".join(missing)
        )
    public = unavailable.drop(columns=list(_PRIVATE_UNAVAILABLE_COLUMNS)).copy()
    for column in public.select_dtypes(include="object").columns:
        for value in public[column].dropna():
            if _ABSOLUTE_LOCAL_PATH.search(str(value)):
                raise ValueError(
                    "The public unavailable-case ledger contains an absolute local "
                    f"path in column {column!r}"
                )
    return public


def _text(value: Any) -> str | None:
    if value is None or (isinstance(value, float) and math.isnan(value)):
        return None
    result = str(value).strip()
    return result or None


def _json_mapping(value: Any) -> dict[str, Any]:
    if isinstance(value, Mapping):
        return dict(value)
    text = _text(value)
    if text is None:
        return {}
    payload = json.loads(text)
    if not isinstance(payload, dict):
        raise TypeError(f"Expected a JSON object, found {type(payload).__name__}")
    return payload


def _json_list(value: Any) -> list[Any]:
    if isinstance(value, list):
        return value
    text = _text(value)
    if text is None:
        return []
    payload = json.loads(text)
    if not isinstance(payload, list):
        raise TypeError(f"Expected a JSON list, found {type(payload).__name__}")
    return payload


def _read_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise TypeError(f"Expected a JSON object in {path}")
    return payload


def _glob_initial_chains(case_dir: Path) -> list[Path]:
    return sorted((case_dir / "production" / "chains").glob("chain_*.csv.gz"))


def _glob_tempered_chains(run_root: Path, key: str) -> list[Path]:
    return sorted((run_root / key).glob("ensemble_*/cold_chain.csv.gz"))


def _extension_directory(root: Path, key: str, entry: Mapping[str, Any]) -> Path:
    stage = int(entry["stage"])
    samples = int(entry["samples"])
    return root / "attempts" / key / f"stage_{stage:02d}_{samples}"


def _source(
    *,
    stage: str,
    algorithm: str,
    qualified: bool,
    diagnostics: Mapping[str, Any],
    chain_files: Iterable[Path],
    samples_per_ensemble: int | None = None,
) -> dict[str, Any]:
    return {
        "stage": stage,
        "algorithm": algorithm,
        "qualified": qualified,
        "max_rhat": _number(diagnostics.get("max_rhat")),
        "min_bulk_ess": _number(diagnostics.get("min_bulk_ess")),
        "min_tail_ess": _number(diagnostics.get("min_tail_ess")),
        "acceptance_mean": _number(
            diagnostics.get("acceptance_mean", diagnostics.get("acceptance_rate_mean"))
        ),
        "boundary_contact": _bool(diagnostics.get("boundary_contact")),
        "samples_per_ensemble": samples_per_ensemble,
        "minimum_relative_l1_percent": _number(
            diagnostics.get(
                "minimum_relative_l1_percent",
                diagnostics.get("minimum_l1_percent"),
            )
        ),
        "chain_files": [Path(path) for path in chain_files],
    }


def _build_mcmc_sources(  # noqa: C901
    audit: pd.DataFrame,
    tempered_root: Path,
    ess_root: Path,
    priority_root: Path,
) -> tuple[dict[str, dict[str, Any]], set[str]]:
    eligible = audit.loc[
        audit["direct_equivalent"].map(_bool)
        & audit["n_free_parameters"].astype(int).isin((1, 2, 3))
    ].copy()
    if len(eligible) != EXPECTED_STANDARD_MCMC_CASES:
        raise ValueError(
            f"Expected {EXPECTED_STANDARD_MCMC_CASES} standard MCMC cases, "
            f"found {len(eligible)}"
        )
    if eligible["candidate_key"].nunique() != len(eligible):
        raise ValueError("The standard MCMC audit contains duplicate case keys")

    sources: dict[str, dict[str, Any]] = {}
    for row in eligible.to_dict(orient="records"):
        key = str(row["candidate_key"])
        case_dir = Path(str(row["case_dir"]))
        sources[key] = _source(
            stage="ordinary multi-chain Metropolis–Hastings",
            algorithm="adaptive multi-chain Metropolis–Hastings",
            qualified=str(row.get("mcmc_status")) == "qualified",
            diagnostics=row,
            chain_files=_glob_initial_chains(case_dir),
            samples_per_ensemble=_integer(row.get("production_retained_draws")),
        )

    science_keys = {
        str(row["candidate_key"])
        for row in csv.DictReader(
            (tempered_root / "selection.csv").open(encoding="utf-8-sig", newline="")
        )
    }
    if len(science_keys) != 233:
        raise ValueError(
            f"Expected 233 tempered science cases, found {len(science_keys)}"
        )
    controls = pd.read_csv(tempered_root / "controls.csv")
    positive_controls = set(
        controls.loc[
            controls["control_role"].eq("positive_control"), "candidate_key"
        ].astype(str)
    )
    if len(positive_controls) != 2:
        raise ValueError("Expected two recovered positive controls")

    for key in sorted(science_keys | positive_controls):
        result_path = tempered_root / "cases" / key / "result.json"
        result = _read_json(result_path)
        sources[key] = _source(
            stage="adaptive parallel-tempering rescue",
            algorithm=str(result.get("algorithm", "adaptive parallel tempering")),
            qualified=_bool(result.get("qualified_usgs")),
            diagnostics=result,
            chain_files=_glob_tempered_chains(tempered_root / "tempered" / "runs", key),
            samples_per_ensemble=_integer(result.get("production_retained_draws")),
        )

    for root, stage_name in (
        (ess_root, "targeted ESS extension"),
        (priority_root, "targeted priority extension"),
    ):
        progress = _read_json(root / "progress.json")
        cases = progress.get("cases")
        if not isinstance(cases, dict):
            raise TypeError(f"Missing case map in {root / 'progress.json'}")
        for key, raw_entry in cases.items():
            if not isinstance(raw_entry, dict):
                raise TypeError(f"Invalid progress entry for {key}")
            directory = _extension_directory(root, str(key), raw_entry)
            summary_path = directory / "case_summary.json"
            diagnostics = dict(raw_entry)
            if summary_path.is_file():
                diagnostics.update(_read_json(summary_path))
            sources[str(key)] = _source(
                stage=stage_name,
                algorithm=str(
                    diagnostics.get("algorithm", "adaptive parallel tempering")
                ),
                qualified=_bool(raw_entry.get("qualified_usgs")),
                diagnostics=diagnostics,
                chain_files=_glob_tempered_chains(directory / "runs", str(key)),
                samples_per_ensemble=_integer(raw_entry.get("samples")),
            )

    qualified = {key for key, value in sources.items() if value["qualified"]}
    non_qualified = set(sources) - qualified
    if len(sources) != EXPECTED_STANDARD_MCMC_CASES:
        raise ValueError(f"Final source registry has {len(sources)} cases, not 705")
    if len(qualified) != EXPECTED_QUALIFIED_CASES:
        raise ValueError(
            f"Expected {EXPECTED_QUALIFIED_CASES} qualified cases, "
            f"found {len(qualified)}"
        )
    if len(non_qualified) != EXPECTED_NON_QUALIFIED_CASES:
        raise ValueError(
            f"Expected {EXPECTED_NON_QUALIFIED_CASES} non-qualified cases, "
            f"found {len(non_qualified)}"
        )
    return sources, set(eligible["candidate_key"].astype(str))


def _distribution_summary(series: pd.Series) -> dict[str, float | None]:
    values = pd.to_numeric(series, errors="coerce").dropna()
    if values.empty:
        return {
            "lower_12_5": None,
            "median": None,
            "upper_87_5": None,
            "half_width": None,
            "relative_half_width": None,
        }
    lower, median, upper = [
        float(value) for value in values.quantile((0.125, 0.5, 0.875)).tolist()
    ]
    half_width = 0.5 * (upper - lower)
    relative = None if abs(median) <= 1e-15 else half_width / abs(median)
    return {
        "lower_12_5": lower,
        "median": median,
        "upper_87_5": upper,
        "half_width": half_width,
        "relative_half_width": relative,
    }


def _posterior_summary(  # noqa: C901
    chain_files: list[Path], parameters: list[str]
) -> dict[str, Any]:
    wanted = set(parameters) | set(DERIVED_COLUMNS) | {"relative_l1_percent"}
    frames: list[pd.DataFrame] = []
    for path in chain_files:
        if not path.is_file():
            continue
        frame = pd.read_csv(path, usecols=lambda column: column in wanted)
        if not frame.empty:
            frames.append(frame)
    if not frames:
        return {
            "retained_draws": 0,
            "parameters": {},
            "derived": {},
            "best_parameters": {},
            "minimum_relative_l1_percent": None,
            "max_abs_parameter_correlation": None,
            "missing_chains": True,
        }
    draws = pd.concat(frames, ignore_index=True, sort=False)
    parameter_stats = {
        name: _distribution_summary(draws[name])
        for name in parameters
        if name in draws.columns
    }
    derived_stats = {
        name: _distribution_summary(draws[name])
        for name in DERIVED_COLUMNS
        if name in draws.columns
    }
    best_parameters: dict[str, float] = {}
    minimum_l1 = None
    if "relative_l1_percent" in draws.columns:
        objective = pd.to_numeric(draws["relative_l1_percent"], errors="coerce")
        if objective.notna().any():
            best_index = objective.idxmin()
            minimum_l1 = float(objective.loc[best_index])
            for name in parameters:
                if name in draws.columns:
                    value = _number(draws.loc[best_index, name])
                    if value is not None:
                        best_parameters[name] = value

    max_correlation = None
    available = [name for name in parameters if name in draws.columns]
    if len(available) >= 2:
        correlation = draws[available].apply(pd.to_numeric, errors="coerce").corr()
        values = [
            abs(float(correlation.loc[left, right]))
            for index, left in enumerate(available)
            for right in available[index + 1 :]
            if pd.notna(correlation.loc[left, right])
        ]
        if values:
            max_correlation = max(values)
    return {
        "retained_draws": int(len(draws)),
        "parameters": parameter_stats,
        "derived": derived_stats,
        "best_parameters": best_parameters,
        "minimum_relative_l1_percent": minimum_l1,
        "max_abs_parameter_correlation": max_correlation,
        "missing_chains": False,
    }


def _fmt(value: Any, digits: int = 5) -> str:
    number = _number(value)
    if number is None:
        return "—"
    if number == 0.0:
        return "0"
    if abs(number) >= 10000 or abs(number) < 0.001:
        return f"{number:.{digits}g}"
    return f"{number:.{digits}f}".rstrip("0").rstrip(".")


def _cell(value: Any) -> str:
    text = "—" if value is None or value == "" else str(value)
    return text.replace("|", "\\|").replace("\n", " ")


def _markdown_table(headers: list[str], rows: list[list[Any]]) -> list[str]:
    lines = [
        "| " + " | ".join(_cell(header) for header in headers) + " |",
        "|" + "|".join("---" for _ in headers) + "|",
    ]
    lines.extend(
        "| " + " | ".join(_cell(value) for value in row) + " |" for row in rows
    )
    return lines


def _status(source: dict[str, Any] | None) -> str:
    if source is None:
        return "not sampled in the standard posterior campaign"
    if source["qualified"]:
        return "qualified"
    return "not qualified at the largest tested budget"


def _study_area_from_key(key: str) -> str:
    sample_id = key.split("__", 1)[0]
    return sample_id.rsplit("-", 1)[0]


def _case_record(
    direct_row: Mapping[str, Any],
    source: dict[str, Any] | None,
    parameter_evidence: list[Mapping[str, Any]],
    tracer_evidence: list[Mapping[str, Any]],
) -> dict[str, Any]:
    if parameter_evidence:
        parameters = [str(row["parameter"]) for row in parameter_evidence]
    else:
        parameters = [
            str(value) for value in _json_list(direct_row["free_parameters_json"])
        ]
    ranges = _json_mapping(direct_row["parameter_ranges_json"])
    published = _json_mapping(direct_row["published_parameters_json"])
    l1 = _json_mapping(direct_row["l1_parameters_json"])
    chi = _json_mapping(direct_row["chi_parameters_json"])
    posterior = (
        _posterior_summary(source["chain_files"], parameters)
        if source is not None
        else {
            "retained_draws": 0,
            "parameters": {},
            "derived": {},
            "best_parameters": {},
            "minimum_relative_l1_percent": None,
            "max_abs_parameter_correlation": None,
            "missing_chains": False,
        }
    )
    parameter_rows = []
    evidence_by_parameter = {str(row["parameter"]): row for row in parameter_evidence}
    for name in parameters:
        evidence = evidence_by_parameter.get(name, {})
        bounds = ranges.get(
            name,
            [evidence.get("lower"), evidence.get("upper")],
        )
        parameter_rows.append(
            {
                "name": name,
                "lower": _number(bounds[0]) if len(bounds) > 0 else None,
                "upper": _number(bounds[1]) if len(bounds) > 1 else None,
                "published": _number(published.get(name, evidence.get("published"))),
                "l1_optimum": _number(l1.get(name, evidence.get("l1_optimum"))),
                "chi_square_optimum": _number(
                    chi.get(name, evidence.get("chi_optimum"))
                ),
                "posterior": posterior["parameters"].get(name),
                "best_mcmc": _number(posterior["best_parameters"].get(name)),
            }
        )
    final_minimum = posterior["minimum_relative_l1_percent"]
    if final_minimum is None and source is not None:
        final_minimum = source["minimum_relative_l1_percent"]
    return {
        "candidate_key": str(direct_row["candidate_key"]),
        "identity": {
            "study_area": _text(direct_row.get("study_area"))
            or _study_area_from_key(str(direct_row["candidate_key"])),
            "lpm_name": _text(direct_row.get("lpm_name")),
            "fit_type": _text(direct_row.get("fit_type")),
            "input_variant": _text(direct_row.get("input_variant")),
            "tracers": _text(direct_row.get("tracers")),
            "n_observations": _integer(direct_row.get("n_observations")),
            "n_free_parameters": _integer(direct_row.get("n_free_parameters")),
            "cohort": _text(direct_row.get("cohort")),
            "causal_class": _text(direct_row.get("causal_class")),
            "causal_label": _text(direct_row.get("causal_label")),
        },
        "parameters": parameter_rows,
        "tracer_fit": [
            {
                "tracer": _text(row.get("tracer")),
                "observed": _number(row.get("observed")),
                "sigma": _number(row.get("sigma")),
                "archived_modeled": _number(row.get("archived_modeled")),
                "published_modeled": _number(row.get("published_modeled")),
                "l1_optimum_modeled": _number(row.get("l1_optimum_modeled")),
                "chi_optimum_modeled": _number(row.get("chi_optimum_modeled")),
                "published_residual_sigma": _number(
                    row.get("published_residual_sigma")
                ),
                "l1_residual_sigma": _number(row.get("l1_residual_sigma")),
                "chi_residual_sigma": _number(row.get("chi_residual_sigma")),
            }
            for row in tracer_evidence
        ],
        "deterministic": {
            "status": _text(direct_row.get("status")),
            "published_l1_percent": _number(direct_row.get("published_l1_percent")),
            "l1_at_l1_optimum_percent": _number(
                direct_row.get("l1_at_l1_optimum_percent")
            ),
            "l1_at_chi_optimum_percent": _number(
                direct_row.get("l1_at_chi_optimum_percent")
            ),
            "published_chi_square": _number(direct_row.get("published_chi_square")),
            "chi_at_l1_optimum": _number(direct_row.get("chi_at_l1_optimum")),
            "chi_at_chi_optimum": _number(direct_row.get("chi_at_chi_optimum")),
            "l1_distance_to_published": _number(
                direct_row.get("l1_distance_to_published")
            ),
            "chi_distance_to_published": _number(
                direct_row.get("chi_distance_to_published")
            ),
            "l1_distance_to_chi": _number(direct_row.get("l1_distance_to_chi")),
            "classification": _text(direct_row.get("deterministic_class_label")),
            "parameter_band": _text(direct_row.get("parameter_band")),
            "boundary_contact": _bool(direct_row.get("any_boundary_contact")),
        },
        "mcmc": {
            "status": _status(source),
            "qualified": None if source is None else bool(source["qualified"]),
            "stage": None if source is None else source["stage"],
            "algorithm": None if source is None else source["algorithm"],
            "max_rhat": None if source is None else source["max_rhat"],
            "min_bulk_ess": None if source is None else source["min_bulk_ess"],
            "min_tail_ess": None if source is None else source["min_tail_ess"],
            "acceptance_mean": None if source is None else source["acceptance_mean"],
            "boundary_contact": (
                None if source is None else source["boundary_contact"]
            ),
            "samples_per_ensemble": (
                None if source is None else source["samples_per_ensemble"]
            ),
            "retained_draws": posterior["retained_draws"],
            "minimum_relative_l1_percent": final_minimum,
            "max_abs_parameter_correlation": posterior["max_abs_parameter_correlation"],
            "missing_chains": posterior["missing_chains"],
            "derived": posterior["derived"],
        },
    }


def _case_markdown(record: Mapping[str, Any], figures: list[str]) -> str:
    key = str(record["candidate_key"])
    identity = record["identity"]
    deterministic = record["deterministic"]
    mcmc = record["mcmc"]
    lines = [
        ":orphan:",
        "",
        f"# {key}",
        "",
        "[Back to the 900-case catalogue](../cases.md)",
        "",
        f"**Final posterior status:** {mcmc['status']}.",
        "",
    ]
    if mcmc["qualified"] is False:
        lines.extend(
            [
                "> This status means that the retained chains did not meet the",
                "> numerical qualification gates at the largest tested budget. It is",
                "> not, by itself, evidence that the deterministic inversion failed.",
                "",
            ]
        )
    if mcmc["qualified"] is None:
        lines.extend(
            [
                "> This historical-compatibility case was evaluated deterministically",
                "> but was outside the 705-case standard posterior campaign.",
                "",
            ]
        )

    lines.extend(
        [
            "## Identity",
            "",
            *_markdown_table(
                ["Field", "Value"],
                [
                    ["Study area", identity["study_area"]],
                    ["LPM", identity["lpm_name"]],
                    ["Fit type", identity["fit_type"]],
                    ["Input variant", identity["input_variant"]],
                    ["Tracers", identity["tracers"]],
                    ["Observations", identity["n_observations"]],
                    ["Free parameters", identity["n_free_parameters"]],
                    ["Deterministic cohort", identity["cohort"]],
                    ["Compatibility class", identity["causal_label"]],
                ],
            ),
            "",
            "## Parameter solutions and posterior intervals",
            "",
        ]
    )
    parameter_rows = []
    for parameter in record["parameters"]:
        posterior = parameter["posterior"] or {}
        interval = (
            f"[{_fmt(posterior.get('lower_12_5'))}, "
            f"{_fmt(posterior.get('upper_87_5'))}]"
            if posterior
            else "—"
        )
        parameter_rows.append(
            [
                parameter["name"],
                f"[{_fmt(parameter['lower'])}, {_fmt(parameter['upper'])}]",
                _fmt(parameter["published"]),
                _fmt(parameter["l1_optimum"]),
                _fmt(parameter["chi_square_optimum"]),
                _fmt(posterior.get("median")),
                interval,
                _fmt(posterior.get("relative_half_width")),
            ]
        )
    lines.extend(
        [
            *_markdown_table(
                [
                    "Parameter",
                    "Allowed range",
                    "Published",
                    "L1 optimum",
                    "Chi-square optimum",
                    "Posterior median",
                    "Central 75% interval",
                    "Relative half-width",
                ],
                parameter_rows,
            ),
            "",
            "The relative half-width is "
            "$\\Delta\\theta_j^{75}/|\\widetilde{\\theta}_j|$, where "
            "$\\Delta\\theta_j^{75}$ is half the width of the central 75% "
            "posterior interval.",
            "",
            "## Tracer-level fit",
            "",
            *_markdown_table(
                [
                    "Tracer",
                    "Observed",
                    "Sigma",
                    "Archived modeled",
                    "Published reconstructed",
                    "L1 optimum",
                    "Chi-square optimum",
                    "L1 residual (sigma)",
                ],
                [
                    [
                        row["tracer"],
                        _fmt(row["observed"]),
                        _fmt(row["sigma"]),
                        _fmt(row["archived_modeled"]),
                        _fmt(row["published_modeled"]),
                        _fmt(row["l1_optimum_modeled"]),
                        _fmt(row["chi_optimum_modeled"]),
                        _fmt(row["l1_residual_sigma"]),
                    ]
                    for row in record["tracer_fit"]
                ],
            ),
            "",
            "## Deterministic objectives",
            "",
            *_markdown_table(
                ["Quantity", "Value"],
                [
                    [
                        "Published relative L1 (%)",
                        _fmt(deterministic["published_l1_percent"]),
                    ],
                    [
                        "Relative L1 at L1 optimum (%)",
                        _fmt(deterministic["l1_at_l1_optimum_percent"]),
                    ],
                    [
                        "Relative L1 at chi-square optimum (%)",
                        _fmt(deterministic["l1_at_chi_optimum_percent"]),
                    ],
                    [
                        "Published chi-square",
                        _fmt(deterministic["published_chi_square"]),
                    ],
                    [
                        "Chi-square at L1 optimum",
                        _fmt(deterministic["chi_at_l1_optimum"]),
                    ],
                    [
                        "Chi-square at chi-square optimum",
                        _fmt(deterministic["chi_at_chi_optimum"]),
                    ],
                    [
                        "L1 optimum distance from published point",
                        _fmt(deterministic["l1_distance_to_published"]),
                    ],
                    [
                        "Chi-square optimum distance from published point",
                        _fmt(deterministic["chi_distance_to_published"]),
                    ],
                    [
                        "Distance between deterministic optima",
                        _fmt(deterministic["l1_distance_to_chi"]),
                    ],
                    ["Classification", deterministic["classification"]],
                ],
            ),
            "",
            "## Posterior diagnostics",
            "",
            *_markdown_table(
                ["Quantity", "Value"],
                [
                    ["Final sampling stage", mcmc["stage"]],
                    ["Algorithm", mcmc["algorithm"]],
                    ["Samples per ensemble", mcmc["samples_per_ensemble"]],
                    ["Retained draws represented here", mcmc["retained_draws"]],
                    ["Maximum R-hat", _fmt(mcmc["max_rhat"])],
                    ["Minimum bulk ESS", _fmt(mcmc["min_bulk_ess"])],
                    ["Minimum tail ESS", _fmt(mcmc["min_tail_ess"])],
                    ["Mean acceptance rate", _fmt(mcmc["acceptance_mean"])],
                    [
                        "Minimum sampled relative L1 (%)",
                        _fmt(mcmc["minimum_relative_l1_percent"]),
                    ],
                    [
                        "Maximum absolute parameter correlation",
                        _fmt(mcmc["max_abs_parameter_correlation"]),
                    ],
                    ["Boundary contact", mcmc["boundary_contact"]],
                ],
            ),
            "",
        ]
    )
    derived_rows = []
    for name, summary in mcmc["derived"].items():
        derived_rows.append(
            [
                name,
                _fmt(summary.get("median")),
                f"[{_fmt(summary.get('lower_12_5'))}, {_fmt(summary.get('upper_87_5'))}]",
                _fmt(summary.get("relative_half_width")),
            ]
        )
    if derived_rows:
        lines.extend(
            [
                "## Derived travel-time quantities",
                "",
                *_markdown_table(
                    [
                        "Quantity",
                        "Median",
                        "Central 75% interval",
                        "Relative half-width",
                    ],
                    derived_rows,
                ),
                "",
            ]
        )
    if figures:
        lines.extend(["## Available objective-surface figures", ""])
        for figure in figures:
            label = Path(figure).stem.replace("_", " ").capitalize()
            lines.extend([f"![{key}: {label}](../figures/{key}/{figure})", ""])
    lines.extend(
        [
            "## Interpretation boundary",
            "",
            "The published parameters are conditional reference interpretations, not",
            "independent measurements of groundwater age. Numerical qualification",
            "concerns the retained Monte Carlo sample; it does not demonstrate unique",
            "physical identification of every parameter.",
            "",
        ]
    )
    return "\n".join(lines)


def _copy_figures(surface_root: Path, output: Path) -> dict[str, list[str]]:
    copied: dict[str, list[str]] = {}
    if not surface_root.is_dir():
        return copied
    for source in sorted(surface_root.glob("*/*.png")):
        key = source.parent.name
        destination = output / "figures" / key / source.name
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, destination)
        copied.setdefault(key, []).append(source.name)
    return copied


def _flat_row(record: Mapping[str, Any]) -> dict[str, Any]:
    identity = record["identity"]
    deterministic = record["deterministic"]
    mcmc = record["mcmc"]
    relative_widths = [
        parameter["posterior"].get("relative_half_width")
        for parameter in record["parameters"]
        if parameter["posterior"]
        and parameter["posterior"].get("relative_half_width") is not None
    ]
    return {
        "candidate_key": record["candidate_key"],
        "study_area": identity["study_area"],
        "lpm_name": identity["lpm_name"],
        "tracers": identity["tracers"],
        "n_observations": identity["n_observations"],
        "n_free_parameters": identity["n_free_parameters"],
        "cohort": identity["cohort"],
        "compatibility_class": identity["causal_class"],
        "deterministic_classification": deterministic["classification"],
        "l1_at_l1_optimum_percent": deterministic["l1_at_l1_optimum_percent"],
        "chi_at_chi_optimum": deterministic["chi_at_chi_optimum"],
        "mcmc_status": mcmc["status"],
        "mcmc_stage": mcmc["stage"],
        "max_rhat": mcmc["max_rhat"],
        "min_bulk_ess": mcmc["min_bulk_ess"],
        "min_tail_ess": mcmc["min_tail_ess"],
        "minimum_relative_l1_percent": mcmc["minimum_relative_l1_percent"],
        "max_abs_parameter_correlation": mcmc["max_abs_parameter_correlation"],
        "max_parameter_relative_half_width_75": (
            max(relative_widths) if relative_widths else None
        ),
        "case_page": f"cases/{record['candidate_key']}.html",
    }


def _index_markdown(
    records: list[dict[str, Any]],
    generated_on: str,
    figure_cases: int,
    unavailable_cases: int,
) -> str:
    dimensions: dict[int, int] = {}
    for record in records:
        dimension = int(record["identity"]["n_free_parameters"])
        dimensions[dimension] = dimensions.get(dimension, 0) + 1
    case_documents = [f"cases/{record['candidate_key']}" for record in records]
    return "\n".join(
        [
            "# USGS–TracerLPM case catalogue",
            "",
            f"**Data freeze:** {generated_on}",
            "",
            "**Catalogue scope:** 900 individually evaluable inversions",
            "",
            "This catalogue provides one identity card for every USGS–TracerLPM",
            "inversion included in the deterministic comparison. The cards combine",
            "source identity, parameter ranges, published values, deterministic L1 and",
            "chi-square solutions, final MCMC diagnostics, central 75% posterior",
            "intervals, relative half-widths, posterior correlations, and derived",
            "travel-time quantities whenever those posterior samples are available.",
            f"A separate row-by-row ledger documents the {unavailable_cases} reference",
            "calculations that could not be included as individual inversion targets.",
            "",
            "The catalogue is a reader-facing view of the versioned evidence. Raw",
            "chains, complete logs, numerical configurations, and checksums belong in",
            "the corresponding Zenodo reproduction archive rather than in Read the",
            "Docs.",
            "",
            "## Scope and final status",
            "",
            *_markdown_table(
                ["Population", "Cases", "Meaning"],
                [
                    [
                        "Individually evaluable deterministic cases",
                        900,
                        "Complete L1 and chi-square comparison",
                    ],
                    [
                        "Standard posterior campaign",
                        705,
                        "Cases sampled by the staged MCMC protocol",
                    ],
                    [
                        "Numerically qualified posteriors",
                        663,
                        "Met the adopted R-hat and ESS gates",
                    ],
                    [
                        "Non-qualified at the largest tested budget",
                        42,
                        "All multidimensional; not classified as failed inversions",
                    ],
                    [
                        "Historical-compatibility deterministic cases",
                        195,
                        "Outside the 705-case standard posterior campaign",
                    ],
                    [
                        "Unavailable individual targets",
                        unavailable_cases,
                        "Documented separately with the exclusion reason",
                    ],
                ],
            ),
            "",
            "The deterministic population contains "
            + ", ".join(
                f"{count} case{'s' if count != 1 else ''} with {dimension} free "
                f"parameter{'s' if dimension != 1 else ''}"
                for dimension, count in sorted(dimensions.items())
            )
            + ".",
            "",
            "Numerical qualification and scientific identifiability are deliberately",
            "reported separately. A qualified chain may follow a broad correlated",
            "valley, whereas a non-qualified chain may already occupy the correct",
            "low-objective region but contain too few effectively independent draws.",
            "",
            "## Browse and download",
            "",
            "- {doc}`Browse all 900 case cards <cases>`.",
            "- {doc}`Review the 238-case eligibility ledger <excluded>`.",
            "- {download}`Download the compact CSV table <data/case_catalog.csv>`.",
            "- {download}`Download the complete JSON Lines catalogue <data/case_catalog.jsonl>`.",
            "- {download}`Download the exclusion ledger <data/unavailable_cases_238.csv>`.",
            "- {download}`Download catalogue provenance and source hashes <data/catalog_metadata.json>`.",
            f"- Objective-surface figures are currently embedded for {figure_cases} selected two-parameter cases.",
            "",
            "## Interpretation boundary",
            "",
            "The TracerLPM values are conditional reference interpretations. They are",
            "not independent measurements of groundwater age, and agreement with them",
            "does not establish uniqueness of the inferred parameterization.",
            "",
            "```{toctree}",
            ":hidden:",
            ":maxdepth: 1",
            "",
            "cases",
            "excluded",
            *case_documents,
            "```",
            "",
        ]
    )


def _excluded_markdown(unavailable: pd.DataFrame) -> str:
    rows = []
    for row in unavailable.sort_values("candidate_key").to_dict(orient="records"):
        rows.append(
            [
                row.get("candidate_key"),
                row.get("lpm_name"),
                row.get("fit_type"),
                row.get("causal_label"),
                row.get("causal_interpretation"),
            ]
        )
    return "\n".join(
        [
            "# Eligibility ledger for 238 unavailable targets",
            "",
            "These reference calculations belong to the 1,138-case source population",
            "but could not be treated as individually evaluable inversion targets.",
            "The decision was made before optimization and is retained here case by",
            "case rather than being inferred from PyAges performance.",
            "",
            "Of the 238 entries, 202 are composite published references whose",
            "component calculations or weights were not reported, and 36 have an",
            "internally unreconciled archived target. They are excluded from the",
            "900-case deterministic denominator and the 705-case posterior denominator.",
            "",
            *_markdown_table(
                ["Case", "LPM", "Fit type", "Reason", "Interpretation"], rows
            ),
            "",
        ]
    )


def _cases_markdown(records: list[dict[str, Any]]) -> str:
    rows = []
    for record in records:
        identity = record["identity"]
        mcmc = record["mcmc"]
        rows.append(
            [
                f"[{record['candidate_key']}](cases/{record['candidate_key']}.md)",
                identity["study_area"],
                identity["lpm_name"],
                identity["tracers"],
                identity["n_free_parameters"],
                mcmc["status"],
            ]
        )
    return "\n".join(
        [
            "# All 900 evaluated cases",
            "",
            "Use the documentation search or the browser's page search to locate a",
            "case identifier, study area, tracer combination, LPM, or final status.",
            "",
            *_markdown_table(
                [
                    "Case",
                    "Study area",
                    "LPM",
                    "Tracers",
                    "Parameters",
                    "Posterior status",
                ],
                rows,
            ),
            "",
        ]
    )


def build_catalog(  # noqa: C901
    *,
    direct_csv: Path,
    mcmc_audit_csv: Path,
    tempered_root: Path,
    ess_root: Path,
    priority_root: Path,
    output: Path,
    generated_on: str,
) -> dict[str, Any]:
    """Build and validate the self-contained public USGS case catalogue."""
    direct = pd.read_csv(direct_csv)
    if len(direct) != EXPECTED_DIRECT_CASES:
        raise ValueError(f"Expected 900 deterministic cases, found {len(direct)}")
    if direct["candidate_key"].nunique() != len(direct):
        raise ValueError("The deterministic table contains duplicate case keys")
    audit = pd.read_csv(mcmc_audit_csv)
    evidence_root = direct_csv.parent
    parameter_path = evidence_root / "parameter_analysis_900.csv"
    tracer_path = evidence_root / "tracer_fit_900.csv"
    unavailable_path = evidence_root / "unavailable_cases_238.csv"
    for path in (parameter_path, tracer_path, unavailable_path):
        if not path.is_file():
            raise FileNotFoundError(path)
    parameter_evidence = pd.read_csv(parameter_path)
    tracer_evidence = pd.read_csv(tracer_path)
    unavailable = pd.read_csv(unavailable_path)
    if parameter_evidence["candidate_key"].nunique() != EXPECTED_DIRECT_CASES:
        raise ValueError("Parameter evidence does not cover all 900 cases")
    if tracer_evidence["candidate_key"].nunique() != EXPECTED_DIRECT_CASES:
        raise ValueError("Tracer-fit evidence does not cover all 900 cases")
    if len(unavailable) != 238 or unavailable["candidate_key"].nunique() != 238:
        raise ValueError("The unavailable-case ledger must contain 238 unique cases")
    public_unavailable = _public_unavailable_ledger(unavailable)
    parameter_groups = {
        str(key): group.to_dict(orient="records")
        for key, group in parameter_evidence.groupby("candidate_key", sort=False)
    }
    tracer_groups = {
        str(key): group.to_dict(orient="records")
        for key, group in tracer_evidence.groupby("candidate_key", sort=False)
    }
    sources, eligible_keys = _build_mcmc_sources(
        audit, tempered_root, ess_root, priority_root
    )
    direct_keys = set(direct["candidate_key"].astype(str))
    if not eligible_keys.issubset(direct_keys):
        raise ValueError("The 705-case MCMC cohort is not contained in the 900 cases")

    output.mkdir(parents=True, exist_ok=True)
    (output / "cases").mkdir(parents=True, exist_ok=True)
    (output / "data").mkdir(parents=True, exist_ok=True)
    figures = _copy_figures(tempered_root / "objective_surfaces_full_2d", output)

    records: list[dict[str, Any]] = []
    missing_chain_cases: list[str] = []
    for row in direct.sort_values("candidate_key").to_dict(orient="records"):
        key = str(row["candidate_key"])
        record = _case_record(
            row,
            sources.get(key),
            parameter_groups.get(key, []),
            tracer_groups.get(key, []),
        )
        records.append(record)
        if record["mcmc"]["missing_chains"]:
            missing_chain_cases.append(key)
        path = output / "cases" / f"{key}.md"
        path.write_text(_case_markdown(record, figures.get(key, [])), encoding="utf-8")

    flat = [_flat_row(record) for record in records]
    pd.DataFrame(flat).to_csv(output / "data" / "case_catalog.csv", index=False)
    public_unavailable.to_csv(
        output / "data" / "unavailable_cases_238.csv", index=False
    )
    with (output / "data" / "case_catalog.jsonl").open("w", encoding="utf-8") as stream:
        for record in records:
            stream.write(json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n")

    metadata = {
        "schema_version": 1,
        "generated_on": generated_on,
        "counts": {
            "deterministic_cases": len(records),
            "standard_mcmc_cases": len(sources),
            "qualified": sum(source["qualified"] for source in sources.values()),
            "not_qualified": sum(
                not source["qualified"] for source in sources.values()
            ),
            "historical_compatibility_without_standard_mcmc": len(records)
            - len(sources),
            "case_cards_with_figures": len(figures),
            "missing_final_chain_sets": len(missing_chain_cases),
            "unavailable_individual_targets": len(unavailable),
        },
        "missing_final_chain_cases": missing_chain_cases,
        "sources": {
            "direct_csv_sha256": _sha256(direct_csv),
            "mcmc_audit_csv_sha256": _sha256(mcmc_audit_csv),
            "parameter_analysis_csv_sha256": _sha256(parameter_path),
            "tracer_fit_csv_sha256": _sha256(tracer_path),
            "unavailable_cases_csv_sha256": _sha256(unavailable_path),
            "tempered_protocol_sha256": _sha256(
                tempered_root / "campaign_protocol.json"
            ),
            "ess_protocol_sha256": _sha256(ess_root / "protocol.json"),
            "priority_protocol_sha256": _sha256(priority_root / "protocol.json"),
        },
    }
    (output / "data" / "catalog_metadata.json").write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    (output / "index.md").write_text(
        _index_markdown(records, generated_on, len(figures), len(unavailable)),
        encoding="utf-8",
    )
    (output / "cases.md").write_text(_cases_markdown(records), encoding="utf-8")
    (output / "excluded.md").write_text(
        _excluded_markdown(public_unavailable), encoding="utf-8"
    )
    return metadata


def main() -> None:
    """Build the catalogue from completed deterministic and MCMC evidence."""
    arguments = _arguments()
    metadata = build_catalog(
        direct_csv=arguments.direct_csv.resolve(),
        mcmc_audit_csv=arguments.mcmc_audit_csv.resolve(),
        tempered_root=arguments.tempered_root.resolve(),
        ess_root=arguments.ess_root.resolve(),
        priority_root=arguments.priority_root.resolve(),
        output=arguments.output.resolve(),
        generated_on=arguments.generated_on,
    )
    print(json.dumps(metadata["counts"], ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
