# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Contracts for the optional adaptive parallel-tempering fallback."""

from __future__ import annotations

import json
import math
from collections.abc import Callable
from pathlib import Path
from types import SimpleNamespace
from typing import Any, cast
from unittest.mock import Mock

import numpy as np
import pytest

from pyages.calibration.methods.mh import tempered
from pyages.calibration.methods.mh.config import MHConfig
from pyages.calibration.methods.mh.errors import (
    MHProposalEvaluationError,
    TemperedFallbackUnavailableError,
)
from pyages.calibration.methods.mh.results import QUALIFIED
from pyages.calibration.methods.mh.run_config import (
    MHDiagnosticsConfig,
    MHInitializationConfig,
    MHRunConfig,
    MHTemperedFallbackConfig,
)
from pyages.calibration.methods.mh.runner import MetropolisHastingsRunner
from pyages.calibration.problem import CalibrationProblem
from pyages.config.runtime import DisplayOptions
from pyages.convolution import ConvolutionTracers
from pyages.convolution.errors import ConvolutionError
from pyages.data_io.mh_results import write_mh_run_result
from pyages.lpm import build_lpm


def _exp_problem_factory(
    tmp_path: Path,
) -> Callable[[str, int], CalibrationProblem]:
    target = build_lpm("exp")
    tracers = ConvolutionTracers(names=["cfc11"], date=2010.0)
    observations = tracers.convolve(target, return_type="concentrations")
    observations.set_relative_errors(0.20)

    def factory(stage: str, chain_id: int) -> CalibrationProblem:
        display = DisplayOptions()
        display.figure = False
        display.text = False
        display.directory = tmp_path / stage / f"chain_{chain_id:03d}"
        return CalibrationProblem(
            observations,
            "exp",
            display_options=display,
            explore_objective=False,
            explore_reachable=False,
        ).prepare()

    return factory


def _assert_numpy_random_state_equal(left, right) -> None:
    """Assert equality of two legacy NumPy global RNG snapshots."""
    assert left[0] == right[0]
    np.testing.assert_array_equal(left[1], right[1])
    assert left[2:] == right[2:]


def test_pypesto_is_loaded_only_when_requested(monkeypatch) -> None:
    def unavailable(_name: str):
        raise ImportError("not installed")

    monkeypatch.setattr(tempered.importlib, "import_module", unavailable)

    with pytest.raises(TemperedFallbackUnavailableError, match=r"pyages\[tempering\]"):
        tempered._load_pypesto()


def test_pypesto_loader_rejects_an_unqualified_version(monkeypatch) -> None:
    modules = {
        "pypesto": SimpleNamespace(__version__="0.9.0"),
        "pypesto.sample": SimpleNamespace(),
    }
    monkeypatch.setattr(tempered.importlib, "import_module", modules.__getitem__)

    with pytest.raises(TemperedFallbackUnavailableError, match=r">=0\.8,<0\.9"):
        tempered._load_pypesto()


def test_pypesto_loader_rejects_an_incompatible_private_api(monkeypatch) -> None:
    modules = {
        "pypesto": SimpleNamespace(
            __version__="0.8.0",
            Objective=lambda **_kwargs: None,
            Problem=lambda **_kwargs: None,
        ),
        "pypesto.sample": SimpleNamespace(),
    }
    monkeypatch.setattr(tempered.importlib, "import_module", modules.__getitem__)

    with pytest.raises(TemperedFallbackUnavailableError, match="incompatible"):
        tempered._load_pypesto()


def test_failure_budget_matches_native_convolution_error_policy() -> None:
    error = ConvolutionError("invalid convolution")
    with pytest.raises(ConvolutionError, match="invalid convolution"):
        tempered._FailureBudget(0).reject(error, np.asarray([1.0]))

    budget = tempered._FailureBudget(1)
    assert math.isinf(budget.reject(error, np.asarray([1.0])))
    with pytest.raises(MHProposalEvaluationError, match="budget exceeded"):
        budget.reject(error, np.asarray([2.0]))
    assert budget.count == 2


def test_negative_log_posterior_counts_and_normalizes_evaluations() -> None:
    target = cast(
        Any,
        SimpleNamespace(
            evaluate_sampler_prepared=Mock(
                side_effect=(
                    SimpleNamespace(log_posterior=2.5),
                    SimpleNamespace(log_posterior=-math.inf),
                    ConvolutionError("invalid convolution"),
                )
            )
        ),
    )
    budget = tempered._FailureBudget(2)
    objective = tempered._NegativeLogPosterior(target, budget)

    assert objective(np.asarray([1.0])) == -2.5
    assert math.isinf(objective(np.asarray([2.0])))
    assert math.isinf(objective(np.asarray([3.0])))
    assert objective.evaluations == 3
    assert budget.count == 1


def test_round_trip_counts_follow_replica_identity() -> None:
    positions = np.asarray(
        [
            [0, 1, 2],
            [1, 0, 2],
            [2, 0, 1],
            [1, 0, 2],
            [0, 1, 2],
        ]
    )

    assert tempered._round_trip_counts(positions) == (1, 0, 0)


def test_round_trip_counts_reject_non_permutation_history() -> None:
    with pytest.raises(RuntimeError, match="not a permutation"):
        tempered._round_trip_counts(np.asarray([[0, 1], [0, 0]]))


@pytest.mark.parametrize(
    "values, message",
    [
        (np.asarray([[1.0]]), "one-dimensional"),
        (np.asarray(["1.0"]), "numeric"),
        (np.asarray([math.inf]), "finite"),
    ],
)
def test_json_vector_rejects_invalid_metadata(values, message: str) -> None:
    with pytest.raises(RuntimeError, match=message):
        tempered._json_vector(values)


def _instrumented_sampler() -> SimpleNamespace:
    return SimpleNamespace(
        beta_history=(np.asarray([1.0, 0.1]),) * 3,
        swap_history=([True], [False]),
        replica_position_history=(
            np.asarray([0, 1]),
            np.asarray([1, 0]),
            np.asarray([1, 0]),
        ),
        samplers=(
            SimpleNamespace(proposal_attempts=2, proposal_acceptances=1),
            SimpleNamespace(proposal_attempts=2, proposal_acceptances=0),
        ),
    )


def test_tempering_statistics_validate_and_summarize_histories() -> None:
    statistics = tempered._tempering_statistics(_instrumented_sampler())

    assert statistics["swap_attempts_per_edge"] == 2
    assert statistics["minimum_swap_acceptance_rate"] == 0.5
    attempts_json = statistics["proposal_attempts_by_temperature_json"]
    assert isinstance(attempts_json, str)
    assert json.loads(attempts_json) == [2, 2]


def test_tempering_statistics_reject_invalid_proposal_counters() -> None:
    sampler = _instrumented_sampler()
    sampler.samplers[0].proposal_acceptances = -1

    with pytest.raises(RuntimeError, match="invalid proposal counters"):
        tempered._tempering_statistics(sampler)


def test_retained_cold_trace_rejects_non_tensor_backend_output() -> None:
    config = MHConfig(nsteps=2, burn_in=0.0, thinning=1)

    with pytest.raises(RuntimeError, match="unexpected tempered trace shape"):
        tempered._retained_cold_trace(np.asarray(1.0), config)


def test_tempered_fallback_runs_cold_chains_with_optional_backend(tmp_path) -> None:
    pytest.importorskip("pypesto", minversion="0.8")
    factory = _exp_problem_factory(tmp_path)
    fallback = MHTemperedFallbackConfig(
        enabled=True,
        temperatures=2,
        samples=20,
        burn_in=0.0,
        thinning=1,
        max_temperature=10.0,
    )
    run_config = MHRunConfig(
        chains=2,
        seed=20261207,
        initialization=MHInitializationConfig(
            strategy="explicit",
            explicit_starts=({"mu": 8.0}, {"mu": 12.0}),
        ),
        diagnostics=MHDiagnosticsConfig(
            max_rhat=1.000000000001,
            min_bulk_ess=1.0e-6,
            min_tail_ess=1.0e-6,
        ),
        tempered_fallback=fallback,
    )
    chain_config = MHConfig(
        nsteps=20,
        burn_in=0.0,
        thinning=1,
        componentwise_source="model",
    )
    primary = MetropolisHastingsRunner(chain_config, run_config).run(factory)
    assert primary.qualification_status != QUALIFIED

    np.random.seed(937421)
    random_state = np.random.get_state()
    result = tempered.run_tempered_fallback(primary, factory)
    _assert_numpy_random_state_equal(random_state, np.random.get_state())
    replay = tempered.run_tempered_fallback(primary, factory)
    _assert_numpy_random_state_equal(random_state, np.random.get_state())

    assert result.method == "Adaptive_Parallel_Tempering"
    assert len(result.chains) == 2
    for chain, replay_chain in zip(result.chains, replay.chains, strict=True):
        assert chain.seed == replay_chain.seed
        assert chain.samples.frame.equals(replay_chain.samples.frame)
        assert chain.proposal_statistics == replay_chain.proposal_statistics
    assert all(len(chain.samples.frame) == 19 for chain in result.chains)
    assert all(
        chain.proposal_statistics["temperature_count"] == 2 for chain in result.chains
    )
    for chain in result.chains:
        statistics = chain.proposal_statistics
        assert statistics["tempering_diagnostics_format_version"] == 1
        assert statistics["swap_attempts_per_edge"] == fallback.samples
        assert len(json.loads(statistics["initial_temperatures_json"])) == 2
        assert len(json.loads(statistics["final_temperatures_json"])) == 2
        assert len(json.loads(statistics["swap_acceptance_rate_by_edge_json"])) == 1
        assert len(json.loads(statistics["round_trips_by_replica_json"])) == 2
        assert (
            len(json.loads(statistics["proposal_acceptance_rate_by_temperature_json"]))
            == 2
        )
        assert statistics["round_trips_total"] >= 0
        assert 0.0 <= statistics["minimum_swap_acceptance_rate"] <= 1.0
    assert result.resolved_metadata["fallback_trigger"] == (
        primary.qualification_status
    )
    write_mh_run_result(result, tmp_path / "serialized")
    assert (tmp_path / "serialized" / "run_provenance.txt").is_file()
    assert (
        tmp_path / "serialized" / "chains" / "chain_001" / "lpm_dist_calibrated.txt"
    ).is_file()
    chain_metadata = (
        tmp_path / "serialized" / "chains" / "chain_001" / "chain_metadata.txt"
    ).read_text(encoding="utf-8")
    assert "swap_acceptance_rate_by_edge_json" in chain_metadata
    assert "round_trips_by_replica_json" in chain_metadata
    results_metadata = (tmp_path / "serialized" / "results_calibration.txt").read_text(
        encoding="utf-8"
    )
    assert "tempering_minimum_swap_acceptance_rate" in results_metadata
    assert "tempering_round_trips_total" in results_metadata


def test_tempered_fallback_rejects_a_changed_empirical_prior(
    tmp_path, monkeypatch
) -> None:
    prior_prefix = tmp_path / "empirical_prior"
    prior_path = tmp_path / "empirical_prior_mu.txt"
    prior_path.write_text(
        "val\thist\n1.0\t0.1\n10.0\t0.8\n20.0\t0.1\n",
        encoding="utf-8",
    )
    factory = _exp_problem_factory(tmp_path)
    fallback = MHTemperedFallbackConfig(
        enabled=True,
        temperatures=2,
        samples=20,
        burn_in=0.0,
        thinning=1,
        max_temperature=10.0,
    )
    run_config = MHRunConfig(
        chains=2,
        seed=20261207,
        initialization=MHInitializationConfig(
            strategy="explicit",
            explicit_starts=({"mu": 8.0}, {"mu": 12.0}),
        ),
        diagnostics=MHDiagnosticsConfig(
            max_rhat=1.000000000001,
            min_bulk_ess=1.0e-6,
            min_tail_ess=1.0e-6,
        ),
        tempered_fallback=fallback,
    )
    chain_config = MHConfig(
        nsteps=20,
        burn_in=0.0,
        thinning=1,
        prior_option=True,
        prior_type="empirical",
        prior_file=str(prior_prefix),
        componentwise_source="model",
    )
    primary = MetropolisHastingsRunner(chain_config, run_config).run(factory)
    assert primary.qualification_status != QUALIFIED
    original_sha256 = primary.resolved_metadata["prior_sha256_mu"]
    prior_path.write_text(
        "val\thist\n1.0\t0.2\n10.0\t0.6\n20.0\t0.2\n",
        encoding="utf-8",
    )

    monkeypatch.setattr(
        tempered,
        "_load_pypesto",
        Mock(return_value=(SimpleNamespace(__version__="0.8.0"), SimpleNamespace())),
    )
    ensemble_runner = Mock()
    monkeypatch.setattr(tempered, "_run_ensemble", ensemble_runner)

    with pytest.raises(ValueError, match="likelihood or prior metadata changed"):
        tempered.run_tempered_fallback(primary, factory)

    assert primary.resolved_metadata["prior_sha256_mu"] == original_sha256
    ensemble_runner.assert_not_called()
