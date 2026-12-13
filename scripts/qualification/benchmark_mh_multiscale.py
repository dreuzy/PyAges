# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Benchmark opt-in transformed and multi-scale MH production proposals.

This development qualification is deliberately separate from the historical
``qualify_mh_proposals.py`` archive.  It writes only below its selected output
directory and never updates manuscript tables or the historical qualification
report.  A protocol file makes accidental reuse with different controls fail
before any candidate is run.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import platform
import subprocess
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from pyages.calibration.methods.mh import (  # noqa: E402
    MetropolisHastingsRunner,
    MHConfig,
    MHDiagnosticsConfig,
    MHInitializationConfig,
    MHPilotConfig,
    MHProposalConfig,
    MHRunConfig,
)
from pyages.calibration.problem import CalibrationProblem  # noqa: E402
from pyages.config.runtime import DisplayOptions  # noqa: E402
from pyages.convolution import ConvolutionTracers  # noqa: E402
from pyages.data_io.mh_results import write_mh_run_result  # noqa: E402
from pyages.lpm import build_lpm  # noqa: E402

DEFAULT_OUTPUT = ROOT / "results" / "mh_multiscale_qualification_dev"
TRACERS = ("cfc11", "cfc12", "cfc113", "sf6")
DATE = 2010.0
CASES = (
    ("very_sharp", 1.0, 1.0),
    ("young_intermediate", 10.0, 10.0),
    ("figure2", 10.0, 30.0),
    ("long", 40.0, 10.0),
)


@dataclass(frozen=True)
class Candidate:
    """One fixed production proposal resolved from the common pilot."""

    name: str
    strategy: str
    coordinates: str
    step_size_multipliers: tuple[float, ...] | None = None
    step_size_probabilities: tuple[float, ...] | None = None


CANDIDATES = (
    Candidate("physical_single", "single_step_size", "physical"),
    Candidate("physical_multiple", "multiple_step_sizes", "physical"),
    Candidate(
        "physical_multiple_compact",
        "multiple_step_sizes",
        "physical",
        step_size_multipliers=(0.5, 1.0, 2.0),
        step_size_probabilities=(0.15, 0.75, 0.1),
    ),
    Candidate("bounded_logit_single", "single_step_size", "bounded_logit"),
    Candidate(
        "bounded_logit_multiple",
        "multiple_step_sizes",
        "bounded_logit",
    ),
    Candidate(
        "bounded_logit_multiple_compact",
        "multiple_step_sizes",
        "bounded_logit",
        step_size_multipliers=(0.5, 1.0, 2.0),
        step_size_probabilities=(0.15, 0.75, 0.1),
    ),
)


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _git_output(*arguments: str) -> str:
    return subprocess.run(
        ("git", *arguments),
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()


def _protocol(
    *,
    steps: int,
    pilot_steps: int,
    chains: int,
    seed: int,
    cases: tuple[tuple[str, float, float], ...],
    candidates: tuple[Candidate, ...] = CANDIDATES,
) -> dict[str, Any]:
    mh_sources = tuple(
        sorted((ROOT / "pyages" / "calibration" / "methods" / "mh").glob("*.py"))
    )
    files = (
        Path(__file__).resolve(),
        *mh_sources,
        ROOT / "pyages" / "calibration" / "problem.py",
        ROOT / "pyages" / "data_io" / "mh_results.py",
    )
    return {
        "format_version": 3,
        "python": platform.python_version(),
        "numpy": np.__version__,
        "head": _git_output("rev-parse", "HEAD"),
        "git_status": _git_output("status", "--porcelain=v1").splitlines(),
        "steps": steps,
        "pilot_steps": pilot_steps,
        "burn_in": 0.2,
        "pilot_burn_in": 0.5,
        "thinning": 1,
        "chains": chains,
        "seed": seed,
        "cases": cases,
        "tracers": TRACERS,
        "date": DATE,
        "relative_error": 0.08,
        "candidates": tuple(asdict(candidate) for candidate in candidates),
        "source_sha256": {
            path.relative_to(ROOT).as_posix(): _sha256(path) for path in files
        },
    }


def _write_or_validate_protocol(output: Path, protocol: dict[str, Any]) -> None:
    """Permit an exact resume and reject a different protocol in-place."""
    output.mkdir(parents=True, exist_ok=True)
    path = output / "protocol.json"
    if path.exists():
        existing = json.loads(path.read_text(encoding="utf-8"))
        if existing != json.loads(json.dumps(protocol)):
            raise ValueError(f"output already contains a different protocol: {path}")
        return
    path.write_text(
        json.dumps(protocol, indent=2, sort_keys=True),
        encoding="utf-8",
        newline="\n",
    )


def _observations(mu: float, shift: float):
    model = build_lpm("exp_shifted")
    model.p.update({"mu": mu, "shift": shift})
    tracers = ConvolutionTracers(names=list(TRACERS), date=DATE)
    observations = tracers.convolve(model, return_type="concentrations")
    observations.set_relative_errors(0.08)
    return observations


def _display(directory: Path) -> DisplayOptions:
    display = DisplayOptions()
    display.figure = False
    display.text = False
    display.figure_save = False
    display.figure_close = True
    display.directory = directory
    return display


def _run_candidate(
    *,
    case: tuple[str, float, float],
    candidate: Candidate,
    output: Path,
    steps: int,
    pilot_steps: int,
    chains: int,
    seed: int,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    case_name, mu, shift = case
    destination = output / "runs" / case_name / candidate.name
    complete_marker = destination / "benchmark_complete.json"
    if complete_marker.exists():
        payload = json.loads(complete_marker.read_text(encoding="utf-8"))
        return payload["runs"], payload["diagnostics"], payload["components"]

    observations = _observations(mu, shift)

    def problem_factory(stage: str, chain_id: int) -> CalibrationProblem:
        return CalibrationProblem(
            observations,
            "exp_shifted",
            display_options=_display(destination / stage / f"chain_{chain_id:03d}"),
            sample_count=10_000,
            explore_objective=False,
            explore_reachable=False,
        ).prepare()

    chain_config = MHConfig(
        nsteps=steps,
        burn_in=0.2,
        thinning=1,
        prior_option=False,
        likelihood=True,
        componentwise_source="model",
    )
    run_config = MHRunConfig(
        chains=chains,
        seed=seed,
        initialization=MHInitializationConfig(strategy="bounds_stratified"),
        pilot=MHPilotConfig(
            enabled=True,
            nsteps=pilot_steps,
            burn_in=0.5,
            relative_ridge=1.0e-6,
            proposal_multiplier=None,
            save_samples=False,
        ),
        proposal=MHProposalConfig(
            strategy=candidate.strategy,
            coordinates=candidate.coordinates,
            step_size_multipliers=candidate.step_size_multipliers,
            step_size_probabilities=candidate.step_size_probabilities,
        ),
        diagnostics=MHDiagnosticsConfig(
            max_rhat=1.01,
            min_bulk_ess=300.0,
            min_tail_ess=300.0,
            require_convergence=False,
        ),
    )
    record = MetropolisHastingsRunner(chain_config, run_config).run(problem_factory)
    write_mh_run_result(record, destination)

    runtimes = [chain.runtime_seconds for chain in record.chains]
    acceptance = [chain.acceptance_rate for chain in record.chains]
    production_evaluations = sum(
        chain.target_evaluations or 0 for chain in record.chains
    )
    pilot_evaluations = (
        sum(record.pilot.target_evaluations)
        if record.pilot is not None and record.pilot.target_evaluations is not None
        else 0
    )
    total_evaluations = production_evaluations + pilot_evaluations
    if total_evaluations <= 0:  # defensive: managed runs always record this count.
        raise RuntimeError("benchmark run recorded no posterior-target evaluations")
    minimum_bulk_ess = min(item.bulk_ess for item in record.diagnostics)
    minimum_tail_ess = min(item.tail_ess for item in record.diagnostics)
    run_rows = [
        {
            "case": case_name,
            "target_mu": mu,
            "target_shift": shift,
            "candidate": candidate.name,
            "proposal_strategy": candidate.strategy,
            "proposal_coordinates": candidate.coordinates,
            "qualification_status": record.qualification_status,
            "chains": chains,
            "steps": steps,
            "pilot_steps": pilot_steps,
            "mean_acceptance_rate": float(np.mean(acceptance)),
            "minimum_acceptance_rate": float(np.min(acceptance)),
            "maximum_acceptance_rate": float(np.max(acceptance)),
            "production_runtime_sum_seconds": float(np.sum(runtimes)),
            "production_target_evaluations": production_evaluations,
            "pilot_target_evaluations": pilot_evaluations,
            "total_target_evaluations": total_evaluations,
            "minimum_bulk_ess": minimum_bulk_ess,
            "minimum_tail_ess": minimum_tail_ess,
            "minimum_bulk_ess_per_target_evaluation": (
                minimum_bulk_ess / total_evaluations
            ),
            "minimum_tail_ess_per_target_evaluation": (
                minimum_tail_ess / total_evaluations
            ),
            "maximum_rhat": max(item.rhat for item in record.diagnostics),
        }
    ]
    diagnostic_rows = [
        {
            "case": case_name,
            "candidate": candidate.name,
            "parameter": item.parameter,
            "rhat": item.rhat,
            "bulk_ess": item.bulk_ess,
            "tail_ess": item.tail_ess,
            "mcse_mean": item.mcse_mean,
            "posterior_sd": item.posterior_sd,
            "included_in_qualification": item.included_in_qualification,
            "qualified": item.qualified,
        }
        for item in record.diagnostics
    ]
    component_rows = [
        {
            "case": case_name,
            "candidate": candidate.name,
            "chain_id": chain.chain_id,
            "metric": name,
            "value": value,
        }
        for chain in record.chains
        for name, value in chain.proposal_statistics.items()
    ]
    complete_marker.parent.mkdir(parents=True, exist_ok=True)
    complete_marker.write_text(
        json.dumps(
            {
                "runs": run_rows,
                "diagnostics": diagnostic_rows,
                "components": component_rows,
            },
            indent=2,
            sort_keys=True,
        ),
        encoding="utf-8",
        newline="\n",
    )
    return run_rows, diagnostic_rows, component_rows


def run_benchmark(
    output: Path,
    *,
    steps: int,
    pilot_steps: int,
    chains: int,
    seed: int,
    cases: tuple[tuple[str, float, float], ...] = CASES,
    candidates: tuple[Candidate, ...] = CANDIDATES,
) -> None:
    """Run or exactly resume every case/candidate combination."""
    if steps < 20:
        raise ValueError("steps must be at least 20 for split diagnostics")
    if pilot_steps < 4:
        raise ValueError("pilot_steps must be at least 4")
    if chains < 2:
        raise ValueError("chains must be at least 2 for comparison diagnostics")
    if not candidates:
        raise ValueError("candidates must not be empty")
    candidate_names = tuple(candidate.name for candidate in candidates)
    if len(set(candidate_names)) != len(candidate_names):
        raise ValueError("candidate names must be unique")
    protocol = _protocol(
        steps=steps,
        pilot_steps=pilot_steps,
        chains=chains,
        seed=seed,
        cases=cases,
        candidates=candidates,
    )
    _write_or_validate_protocol(output, protocol)

    run_rows: list[dict[str, Any]] = []
    diagnostic_rows: list[dict[str, Any]] = []
    component_rows: list[dict[str, Any]] = []
    for case in cases:
        for candidate in candidates:
            runs, diagnostics, components = _run_candidate(
                case=case,
                candidate=candidate,
                output=output,
                steps=steps,
                pilot_steps=pilot_steps,
                chains=chains,
                seed=seed,
            )
            run_rows.extend(runs)
            diagnostic_rows.extend(diagnostics)
            component_rows.extend(components)

    pd.DataFrame(run_rows).to_csv(output / "run_summary.csv", index=False)
    pd.DataFrame(diagnostic_rows).to_csv(output / "diagnostic_summary.csv", index=False)
    pd.DataFrame(component_rows).to_csv(
        output / "proposal_component_summary.csv", index=False
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--steps", type=int, default=10_000)
    parser.add_argument("--pilot-steps", type=int, default=4_000)
    parser.add_argument("--chains", type=int, default=5)
    parser.add_argument("--seed", type=int, default=20261206)
    parser.add_argument(
        "--case",
        choices=tuple(case[0] for case in CASES),
        action="append",
        help="Restrict to one or more named cases; default is all four.",
    )
    parser.add_argument(
        "--candidate",
        choices=tuple(candidate.name for candidate in CANDIDATES),
        action="append",
        help="Restrict to one or more proposal candidates; default is all.",
    )
    args = parser.parse_args(argv)
    selected = (
        CASES
        if not args.case
        else tuple(case for case in CASES if case[0] in set(args.case))
    )
    selected_candidates = (
        CANDIDATES
        if not args.candidate
        else tuple(
            candidate
            for candidate in CANDIDATES
            if candidate.name in set(args.candidate)
        )
    )
    run_benchmark(
        args.output.resolve(),
        steps=args.steps,
        pilot_steps=args.pilot_steps,
        chains=args.chains,
        seed=args.seed,
        cases=selected,
        candidates=selected_candidates,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
