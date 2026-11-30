# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Run a provenance-qualified PyAges objective benchmark with safe resume."""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import traceback
from collections.abc import Callable
from concurrent.futures import ProcessPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path
from typing import Any

import yaml

from pyages import __version__

from .generate_inputs import BENCHMARK_ROOT
from .generate_inversion_pilot import expanded_cases
from .invert_pyages_pilot import (
    OBJECTIVE_NAMES,
    OPTIMIZER_NAMES,
    _optimizer_settings,
    case_fingerprint,
    invert,
)

DEFAULT_CONFIGS = (
    BENCHMARK_ROOT / "configs" / "robustness-width-noise.yaml",
    BENCHMARK_ROOT / "configs" / "robustness-age-noise.yaml",
)
MANIFEST_NAME = "campaign-manifest.json"
REPOSITORY_ROOT = BENCHMARK_ROOT.parents[2]
PROVENANCE_SOURCES = (
    Path(__file__).resolve(),
    (BENCHMARK_ROOT / "scripts" / "generate_inversion_pilot.py").resolve(),
    (BENCHMARK_ROOT / "scripts" / "invert_pyages_pilot.py").resolve(),
    (REPOSITORY_ROOT / "pyages" / "calibration" / "inversion.py").resolve(),
    (REPOSITORY_ROOT / "pyages" / "calibration" / "objective.py").resolve(),
    (REPOSITORY_ROOT / "pyages" / "calibration" / "problem.py").resolve(),
)


def _now() -> str:
    return datetime.now().astimezone().isoformat()


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _git(*args: str) -> str:
    completed = subprocess.run(
        ["git", *args],
        cwd=BENCHMARK_ROOT.parents[2],
        check=True,
        capture_output=True,
        text=True,
    )
    return completed.stdout.strip()


def _source_fingerprints() -> dict[str, str]:
    """Fingerprint the exact runner and calibration sources used by a campaign."""
    return {
        path.relative_to(REPOSITORY_ROOT).as_posix(): _sha256(path)
        for path in PROVENANCE_SOURCES
    }


def _write_json(path: Path, payload: object) -> None:
    """Atomically replace one JSON record after a complete serialization."""
    temporary = path.with_name(f".{path.name}.tmp")
    temporary.write_text(
        json.dumps(payload, indent=2, allow_nan=False) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    temporary.replace(path)


def _selected_case_ids(path: Path | None) -> set[str] | None:
    if path is None:
        return None
    if path.suffix.lower() == ".json":
        payload = json.loads(path.read_text(encoding="utf-8"))
        values = payload.get("case_ids") if isinstance(payload, dict) else payload
        if not isinstance(values, list):
            raise ValueError("Le fichier JSON de sélection doit contenir case_ids")
        return {str(value) for value in values}
    return {
        line.strip()
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    }


def _tasks(
    config_paths: tuple[Path, ...],
    selected: set[str] | None,
) -> list[dict[str, Any]]:
    tasks = []
    seen: set[str] = set()
    for config_path in config_paths:
        config = yaml.safe_load(config_path.read_text(encoding="utf-8"))
        for case in expanded_cases(config):
            case_id = str(case["case_id"])
            if selected is not None and case_id not in selected:
                continue
            if case_id in seen:
                raise ValueError(
                    f"Identifiant dupliqué entre configurations: {case_id}"
                )
            seen.add(case_id)
            tasks.append(
                {
                    "case_id": case_id,
                    "model": str(case["model"]),
                    "config_path": str(config_path.resolve()),
                }
            )
    if selected is not None:
        missing = sorted(selected - seen)
        if missing:
            raise ValueError(f"Cas sélectionnés absents des configurations: {missing}")
    return tasks


def _result_compatibility(
    result: dict,
    *,
    case_id: str,
    objective_name: str,
    optimizer_name: str,
    expected: dict[str, str],
) -> list[str]:
    provenance = result.get("provenance", {})
    checks = {
        "case_id": (result.get("case_id"), case_id),
        "objective": (result.get("objective_name"), objective_name),
        "objective_metadata": (
            result.get("objective", {}).get("name"),
            objective_name,
        ),
        "optimizer": (result.get("optimizer"), optimizer_name),
        "pyages_version": (provenance.get("pyages_version"), __version__),
        **{name: (provenance.get(name), digest) for name, digest in expected.items()},
    }
    return [name for name, (actual, wanted) in checks.items() if actual != wanted]


def _run_one(payload: dict[str, Any]) -> dict[str, Any]:
    """Execute or qualify one case using only explicitly serialized inputs."""
    case_id = str(payload["case_id"])
    config_path = Path(payload["config_path"])
    observation_dir = Path(payload["observation_dir"])
    result_dir = Path(payload["result_dir"])
    objective_name = str(payload["objective_name"])
    requested_optimizer = str(payload["optimizer_name"])
    resolved_optimizer = _optimizer_settings(
        str(payload["model"]), requested_optimizer
    )[0]
    target = result_dir / case_id / "pyages-result.json"
    try:
        expected = case_fingerprint(config_path, observation_dir, case_id)
        if target.is_file():
            if not bool(payload["resume"]):
                return {
                    "case_id": case_id,
                    "state": "incompatible",
                    "reason": "existing_result_resume_disabled",
                }
            try:
                existing = json.loads(target.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError) as exc:
                return {
                    "case_id": case_id,
                    "state": "invalid",
                    "reason": f"unreadable_result:{type(exc).__name__}",
                }
            mismatches = _result_compatibility(
                existing,
                case_id=case_id,
                objective_name=objective_name,
                optimizer_name=resolved_optimizer,
                expected=expected,
            )
            if mismatches:
                return {
                    "case_id": case_id,
                    "state": "incompatible",
                    "reason": "provenance_mismatch",
                    "mismatches": mismatches,
                }
            return {"case_id": case_id, "state": "reused"}
        case_directory = target.parent
        if case_directory.exists() and any(case_directory.iterdir()):
            return {
                "case_id": case_id,
                "state": "partial",
                "reason": "nonempty_case_directory_without_result",
            }
        result = invert(
            config_path=config_path,
            observation_dir=observation_dir,
            result_dir=result_dir,
            case_ids={case_id},
            objective_name=objective_name,
            optimizer_name=requested_optimizer,
        )["cases"][0]
        mismatches = _result_compatibility(
            result,
            case_id=case_id,
            objective_name=objective_name,
            optimizer_name=resolved_optimizer,
            expected=expected,
        )
        if mismatches:
            return {
                "case_id": case_id,
                "state": "invalid",
                "reason": "new_result_provenance_mismatch",
                "mismatches": mismatches,
            }
        return {"case_id": case_id, "state": "completed"}
    except Exception as exc:  # pragma: no cover - exercised across processes
        return {
            "case_id": case_id,
            "state": "failed",
            "reason": f"{type(exc).__name__}: {exc}",
            "traceback": traceback.format_exc(),
        }


def _validate_existing_manifest(
    manifest: dict,
    *,
    objective_name: str,
    optimizer_name: str,
    observation_dir: Path,
    configs: list[dict[str, str]],
    case_ids: list[str],
    source_files: dict[str, str],
) -> None:
    expected = {
        "objective": objective_name,
        "optimizer": optimizer_name,
        "observations": str(observation_dir.resolve()),
        "configs": configs,
        "case_ids": case_ids,
        "source_files": source_files,
        "pyages_version": __version__,
    }
    mismatches = [
        name for name, value in expected.items() if manifest.get(name) != value
    ]
    if mismatches:
        raise ValueError(
            "Le manifeste existant appartient à une autre campagne: "
            + ", ".join(mismatches)
        )


def _execute_payloads(
    payloads: list[dict[str, Any]],
    workers: int,
    record: Callable[[dict[str, Any]], None],
) -> None:
    if workers == 1:
        for payload in payloads:
            record(_run_one(payload))
        return
    with ProcessPoolExecutor(max_workers=workers) as executor:
        futures = {executor.submit(_run_one, payload): payload for payload in payloads}
        for future in as_completed(futures):
            record(future.result())


def run(
    *,
    config_paths: tuple[Path, ...] = DEFAULT_CONFIGS,
    objective_name: str,
    optimizer_name: str,
    observation_dir: Path,
    result_dir: Path,
    workers: int = 1,
    case_file: Path | None = None,
    resume: bool = True,
    command: list[str] | None = None,
) -> dict[str, Any]:
    """Run one objective/optimizer branch and persist progress after every case."""
    if objective_name not in OBJECTIVE_NAMES:
        raise ValueError(f"Objectif inconnu: {objective_name}")
    if optimizer_name not in OPTIMIZER_NAMES:
        raise ValueError(f"Optimiseur inconnu: {optimizer_name}")
    if workers < 1:
        raise ValueError("workers doit être strictement positif")
    config_paths = tuple(path.resolve() for path in config_paths)
    observation_dir = observation_dir.resolve()
    result_dir = result_dir.resolve()
    selected = _selected_case_ids(case_file)
    tasks = _tasks(config_paths, selected)
    if not tasks:
        raise ValueError("Aucun cas sélectionné")
    configs = [{"path": str(path), "sha256": _sha256(path)} for path in config_paths]
    source_files = _source_fingerprints()
    case_ids = [str(task["case_id"]) for task in tasks]
    result_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = result_dir / MANIFEST_NAME
    if manifest_path.is_file():
        existing_manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        _validate_existing_manifest(
            existing_manifest,
            objective_name=objective_name,
            optimizer_name=optimizer_name,
            observation_dir=observation_dir,
            configs=configs,
            case_ids=case_ids,
            source_files=source_files,
        )
        started_at = str(existing_manifest.get("started_at", _now()))
    else:
        started_at = _now()
    manifest: dict[str, Any] = {
        "schema_version": 1,
        "status": "running",
        "started_at": started_at,
        "updated_at": _now(),
        "command": command or [],
        "git_head": _git("rev-parse", "HEAD"),
        "git_tags_at_head": _git("tag", "--points-at", "HEAD").splitlines(),
        "git_status_short": _git("status", "--short").splitlines(),
        "pyages_version": __version__,
        "source_files": source_files,
        "objective": objective_name,
        "optimizer": optimizer_name,
        "observations": str(observation_dir),
        "configs": configs,
        "workers": workers,
        "resume": resume,
        "case_ids": case_ids,
        "case_count": len(case_ids),
        "cases": {},
    }
    _write_json(manifest_path, manifest)
    payloads = [
        {
            **task,
            "observation_dir": str(observation_dir),
            "result_dir": str(result_dir),
            "objective_name": objective_name,
            "optimizer_name": optimizer_name,
            "resume": resume,
        }
        for task in tasks
    ]

    def record(outcome: dict[str, Any]) -> None:
        manifest["cases"][str(outcome["case_id"])] = outcome
        manifest["updated_at"] = _now()
        _write_json(manifest_path, manifest)
        print(
            f"{len(manifest['cases'])}/{len(payloads)} "
            f"{outcome['case_id']} {outcome['state']}",
            flush=True,
        )

    _execute_payloads(payloads, workers, record)

    counts: dict[str, int] = {}
    for outcome in manifest["cases"].values():
        state = str(outcome["state"])
        counts[state] = counts.get(state, 0) + 1
    issues = sum(
        count for state, count in counts.items() if state not in {"completed", "reused"}
    )
    manifest["counts"] = counts
    manifest["status"] = "success" if issues == 0 else "completed_with_issues"
    manifest["finished_at"] = _now()
    manifest["updated_at"] = manifest["finished_at"]
    _write_json(manifest_path, manifest)
    return {
        "status": manifest["status"],
        "case_count": len(case_ids),
        "counts": counts,
        "manifest": str(manifest_path),
    }


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", action="append", type=Path, dest="configs")
    parser.add_argument("--objective", choices=OBJECTIVE_NAMES, required=True)
    parser.add_argument("--optimizer", choices=OPTIMIZER_NAMES, default="auto")
    parser.add_argument("--observations", type=Path, required=True)
    parser.add_argument("--results", type=Path, required=True)
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--case-file", type=Path)
    parser.add_argument(
        "--resume",
        action=argparse.BooleanOptionalAction,
        default=True,
    )
    args = parser.parse_args()
    summary = run(
        config_paths=tuple(args.configs or DEFAULT_CONFIGS),
        objective_name=args.objective,
        optimizer_name=args.optimizer,
        observation_dir=args.observations,
        result_dir=args.results,
        workers=args.workers,
        case_file=args.case_file,
        resume=args.resume,
        command=[sys.executable, "-m", __spec__.name, *sys.argv[1:]],
    )
    print(json.dumps(summary, indent=2))
    if summary["status"] != "success":
        raise SystemExit(2)


if __name__ == "__main__":
    main()
