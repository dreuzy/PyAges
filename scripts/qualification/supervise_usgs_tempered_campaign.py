# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Restart the complete USGS tempered campaign until it is complete."""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _atomic_json(path: Path, payload: Mapping[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(
        json.dumps(payload, indent=2, sort_keys=True, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    temporary.replace(path)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--python", type=Path, required=True)
    parser.add_argument("--runner", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args, runner_args = parser.parse_known_args(argv)
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    log_path = output / "logs" / "campaign.log"
    log_path.parent.mkdir(parents=True, exist_ok=True)
    restart_count = 0
    while True:
        if (output / "STOP").is_file():
            _atomic_json(
                output / "supervisor_status.json",
                {
                    "updated_at_utc": _utc_now(),
                    "status": "stopped_by_marker",
                    "restart_count": restart_count,
                    "pid": os.getpid(),
                },
            )
            return 2
        if (output / "COMPLETE.marker").is_file():
            _atomic_json(
                output / "supervisor_status.json",
                {
                    "updated_at_utc": _utc_now(),
                    "status": "complete",
                    "restart_count": restart_count,
                    "pid": os.getpid(),
                },
            )
            return 0
        command = [
            str(args.python.resolve()),
            str(args.runner.resolve()),
            "--output",
            str(output),
            *runner_args,
        ]
        environment = os.environ.copy()
        for name in (
            "OMP_NUM_THREADS",
            "OPENBLAS_NUM_THREADS",
            "MKL_NUM_THREADS",
            "NUMEXPR_NUM_THREADS",
        ):
            environment[name] = "1"
        _atomic_json(
            output / "supervisor_status.json",
            {
                "updated_at_utc": _utc_now(),
                "status": "running",
                "restart_count": restart_count,
                "pid": os.getpid(),
                "command": command,
            },
        )
        with log_path.open("a", encoding="utf-8") as log:
            log.write(
                f"\n[{_utc_now()}] supervisor launch #{restart_count + 1}: "
                + subprocess.list2cmdline(command)
                + "\n"
            )
            log.flush()
            completed = subprocess.run(
                command,
                cwd=args.runner.resolve().parents[2],
                env=environment,
                stdout=log,
                stderr=subprocess.STDOUT,
                check=False,
            )
            log.write(f"[{_utc_now()}] runner exit code {completed.returncode}\n")
            log.flush()
        if completed.returncode == 0 and (output / "COMPLETE.marker").is_file():
            continue
        restart_count += 1
        _atomic_json(
            output / "supervisor_status.json",
            {
                "updated_at_utc": _utc_now(),
                "status": "waiting_to_restart",
                "restart_count": restart_count,
                "last_exit_code": completed.returncode,
                "pid": os.getpid(),
            },
        )
        time.sleep(min(60, 5 * restart_count))


if __name__ == "__main__":
    raise SystemExit(main())
