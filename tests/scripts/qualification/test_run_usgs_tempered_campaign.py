# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Small deterministic contracts for the full tempering campaign."""

from __future__ import annotations

import json
import subprocess
import sys

import pandas as pd
import pytest

from scripts.qualification import run_usgs_qualified_campaign as orchestrator
from scripts.qualification import run_usgs_tempered_ess_extension as extension
from scripts.qualification.run_usgs_tempered_campaign import (
    RECOVERED_CONTROL_KEYS,
    _analysis_markdown,
    build_campaign_order,
)


def test_orchestrator_import_does_not_require_optional_pypesto() -> None:
    script = """
import sys

class BlockPypesto:
    def find_spec(self, fullname, path=None, target=None):
        if fullname == "pypesto" or fullname.startswith("pypesto."):
            raise ModuleNotFoundError("blocked optional pypesto import")
        return None

sys.meta_path.insert(0, BlockPypesto())
from scripts.qualification import run_usgs_qualified_campaign
assert run_usgs_qualified_campaign.EXPECTED_TARGET_CASES == 705
"""
    completed = subprocess.run(
        [sys.executable, "-c", script],
        check=False,
        capture_output=True,
        text=True,
    )

    assert completed.returncode == 0, completed.stderr


def _row(index: int, dimension: int) -> dict[str, object]:
    return {
        "candidate_key": f"CASE-{index:03d}",
        "n_free_parameters": dimension,
        "mcmc_priority": index,
        "mechanistic_class": ("F", "G", "I")[index % 3],
        "lpm_name": ("DM", "EPM")[index % 2],
        "input_variant": "frozen_source",
    }


def test_campaign_order_is_complete_unique_and_dimension_balanced() -> None:
    rows = []
    cursor = 0
    for dimension, count in ((1, 23), (2, 192), (3, 18)):
        rows.extend(_row(cursor + offset, dimension) for offset in range(count))
        cursor += count
    ordered = build_campaign_order(pd.DataFrame(rows))
    assert len(ordered) == 233
    assert ordered["candidate_key"].is_unique
    assert ordered["campaign_order"].tolist() == list(range(1, 234))
    assert ordered["batch"].max() == 24
    for batch in range(1, 19):
        counts = ordered.loc[
            ordered["batch"].eq(batch), "n_free_parameters"
        ].value_counts()
        assert counts.to_dict() == {2: 8, 1: 1, 3: 1}
    for batch in range(19, 24):
        counts = ordered.loc[
            ordered["batch"].eq(batch), "n_free_parameters"
        ].value_counts()
        assert counts.to_dict() == {2: 9, 1: 1}
    assert ordered.tail(3)["n_free_parameters"].tolist() == [2, 2, 2]


def _analysis_inventory(statuses: tuple[str, ...]) -> pd.DataFrame:
    """Return the minimum inventory needed by the cumulative report."""
    return pd.DataFrame(
        {
            "status": statuses,
            "qualified_usgs": [True] * len(statuses),
            "qualified_strict": [False] * len(statuses),
            "final_class": ["Q-U"] * len(statuses),
            "n_free_parameters": [2] * len(statuses),
            "initial_class": ["I"] * len(statuses),
        }
    )


def test_analysis_report_marks_a_complete_campaign_as_final() -> None:
    report = _analysis_markdown(
        _analysis_inventory(("complete", "complete")),
        "# Analyse",
    )

    assert "Campagne complète : les 2 cas scientifiques sont terminés" in report
    assert "conclusions restent provisoires" not in report


def test_analysis_report_keeps_an_incomplete_campaign_provisional() -> None:
    report = _analysis_markdown(
        _analysis_inventory(("complete", "pending")),
        "# Analyse",
    )

    assert "conclusions restent provisoires tant que les 2 cas" in report
    assert "Campagne complète" not in report


@pytest.mark.parametrize(
    ("arguments", "expected"),
    [
        ([], extension.ESS_EXTENSION_PLANS),
        (["--plan-set", "priority_a"], extension.PRIORITY_A_PLANS),
        (
            ["--plan-set", "recovery_likely"],
            extension.RECOVERY_LIKELY_PLANS,
        ),
        (
            ["--plan-set", "recovery_pilot"],
            extension.RECOVERY_PILOT_PLANS,
        ),
        (
            ["--plan-set", "recovery_accessible"],
            extension.RECOVERY_ACCESSIBLE_PLANS,
        ),
        (
            ["--plan-set", "recovery_promoted"],
            extension.RECOVERY_PROMOTED_PLANS,
        ),
        (
            ["--plan-set", "recovery_hard"],
            extension.RECOVERY_HARD_PLANS,
        ),
    ],
)
def test_ess_extension_cli_passes_the_explicit_plan_without_global_state(
    tmp_path, monkeypatch, arguments, expected
) -> None:
    calls = []

    def fake_run(**kwargs):
        calls.append(kwargs)
        return 0

    monkeypatch.setattr(extension, "run", fake_run)
    common = [
        "--campaign",
        str(tmp_path / "campaign"),
        "--source",
        str(tmp_path / "source"),
        "--output",
        str(tmp_path / "output"),
    ]

    assert extension.main([*common, *arguments]) == 0
    assert calls[0]["plans"] == expected


def test_ess_extension_rejects_empty_or_duplicate_plans(tmp_path) -> None:
    arguments = {
        "campaign": tmp_path / "campaign",
        "source": tmp_path / "source",
        "output": tmp_path / "output",
        "workers": 8,
        "prepare_only": True,
    }
    with pytest.raises(ValueError, match="at least one"):
        extension.run(**arguments, plans=())

    plan = extension.CasePlan("duplicate", (10,))
    with pytest.raises(ValueError, match="unique"):
        extension.run(**arguments, plans=(plan, plan))


def test_remaining_recovery_plans_cover_all_42_cases_once() -> None:
    plans = (
        *extension.RECOVERY_LIKELY_PLANS,
        *extension.RECOVERY_PILOT_PLANS,
    )
    keys = [plan.key for plan in plans]

    assert len(keys) == 42
    assert len(set(keys)) == 42
    assert len(extension.RECOVERY_LIKELY_PLANS) == 19
    assert len(extension.RECOVERY_PILOT_PLANS) == 23
    assert all(plan.strategy == "valley_aligned" for plan in plans)
    assert all(plan.qualification_required for plan in extension.RECOVERY_LIKELY_PLANS)
    assert not any(
        plan.qualification_required for plan in extension.RECOVERY_PILOT_PLANS
    )
    assert all(plan.temperatures == 8 for plan in extension.RECOVERY_PILOT_PLANS)
    assert all(
        plan.max_temperature == 1_000.0 for plan in extension.RECOVERY_PILOT_PLANS
    )


def test_promoted_recovery_plans_match_the_registered_pilot_rule() -> None:
    plans = extension.RECOVERY_PROMOTED_PLANS

    assert len(plans) == 7
    assert len({plan.key for plan in plans}) == 7
    assert [plan.stages for plan in plans] == [
        (27_000,),
        (30_000,),
        (30_000,),
        (35_000,),
        (35_000,),
        (35_000,),
        (35_000,),
    ]
    assert all(plan.strategy == "valley_aligned" for plan in plans)
    assert all(plan.temperatures == 8 for plan in plans)
    assert all(plan.max_temperature == 1_000.0 for plan in plans)
    assert not any(plan.qualification_required for plan in plans)
    assert all(
        plan.non_qualified_final_status == "production_complete_unqualified"
        for plan in plans
    )


def test_hard_recovery_is_bounded_and_contains_conditional_fallbacks() -> None:
    plans = extension.RECOVERY_HARD_PLANS

    assert len(plans) == 15
    assert len({plan.key for plan in plans}) == 15
    assert [plan.stages for plan in plans[:8]] == [
        (55_000,),
        (60_000,),
        (55_000,),
        (60_000,),
        (60_000,),
        (45_000,),
        (60_000,),
        (60_000,),
    ]
    assert all(plan.stages == (60_000,) for plan in plans[8:])
    assert all(plan.strategy == "valley_aligned" for plan in plans)
    assert all(plan.temperatures == 8 for plan in plans)
    assert all(plan.max_temperature == 1_000.0 for plan in plans)
    assert not any(plan.qualification_required for plan in plans)
    assert all(
        plan.non_qualified_final_status == "hard_recovery_complete_unqualified"
        for plan in plans
    )


def test_hard_recovery_skips_qualified_predecessor_cases(tmp_path, monkeypatch) -> None:
    qualified_root = tmp_path / "promoted"
    qualified_root.mkdir()
    qualified_key = extension.RECOVERY_HARD_PLANS[8].key
    (qualified_root / "progress.json").write_text(
        json.dumps(
            {
                "phase": "complete",
                "cases": {
                    qualified_key: {"qualified_usgs": True},
                    extension.RECOVERY_HARD_PLANS[9].key: {"qualified_usgs": False},
                },
            }
        ),
        encoding="utf-8",
    )
    calls = []

    def fake_run(**kwargs):
        calls.append(kwargs)
        return 0

    monkeypatch.setattr(extension, "run", fake_run)
    output = tmp_path / "output"
    assert (
        extension.main(
            [
                "--campaign",
                str(tmp_path / "campaign"),
                "--source",
                str(tmp_path / "source"),
                "--output",
                str(output),
                "--plan-set",
                "recovery_hard",
                "--skip-qualified-from",
                str(qualified_root),
            ]
        )
        == 0
    )

    selected_keys = {plan.key for plan in calls[0]["plans"]}
    assert qualified_key not in selected_keys
    assert len(selected_keys) == 14
    selection = json.loads((output / "selection.json").read_text(encoding="utf-8"))
    assert selection["skipped_qualified_keys"] == [qualified_key]


def _write_orchestrator_inputs(tmp_path):
    source = tmp_path / "source"
    source.mkdir()
    audit = tmp_path / "audit.csv"
    rows = []
    for index in range(orchestrator.EXPECTED_TARGET_CASES):
        qualified = index < orchestrator.EXPECTED_BASELINE_QUALIFIED
        rows.append(
            {
                "candidate_key": f"CASE-{index:03d}",
                "direct_equivalent": True,
                "n_free_parameters": 1 + index % 3,
                "mcmc_status": "qualified" if qualified else "not_qualified",
                "max_rhat": 1.01 if qualified else 2.0,
                "min_bulk_ess": 200.0 if qualified else 1.0,
                "min_tail_ess": 200.0 if qualified else 1.0,
            }
        )
    # Registered escalation keys replace arbitrary initially-unqualified keys.
    registered = sorted(
        {
            plan.key
            for plan_set in orchestrator.EXTENSION_SEQUENCE
            for plan in extension.PLAN_SETS[plan_set]
        }
    )
    for row, key in zip(
        rows[orchestrator.EXPECTED_BASELINE_QUALIFIED :], registered, strict=False
    ):
        row["candidate_key"] = key
    recovery_offset = orchestrator.EXPECTED_BASELINE_QUALIFIED + len(registered)
    for row, key in zip(
        rows[recovery_offset:],
        RECOVERED_CONTROL_KEYS,
        strict=False,
    ):
        row["candidate_key"] = key
    pd.DataFrame(rows).to_csv(audit, index=False)
    recent = tmp_path / "recent.csv"
    pd.DataFrame(
        [
            {
                "candidate_key": key,
                "qualified_usgs": True,
                "max_rhat": 1.01,
                "min_bulk_ess": 200.0,
                "min_tail_ess": 200.0,
            }
            for key in RECOVERED_CONTROL_KEYS
        ]
    ).to_csv(recent, index=False)
    return source, audit, recent


def test_global_orchestrator_plan_only_registers_every_failed_case(tmp_path) -> None:
    source, audit, recent = _write_orchestrator_inputs(tmp_path)
    output = tmp_path / "output"

    assert (
        orchestrator.main(
            [
                "--source",
                str(source),
                "--audit",
                str(audit),
                "--recent-mh",
                str(recent),
                "--output",
                str(output),
                "--plan-only",
            ]
        )
        == 0
    )

    routes = json.loads(
        (output / "registered_case_routes.json").read_text(encoding="utf-8")
    )
    assert routes["case_count"] == orchestrator.EXPECTED_INITIAL_UNQUALIFIED
    assert routes["targeted_plan_case_count"] == 63
    assert len(routes["routes"]) == orchestrator.EXPECTED_INITIAL_UNQUALIFIED
    assert all(
        route[0]["stage"] == "common_tempering" for route in routes["routes"].values()
    )
    warm_route = routes["routes"][orchestrator.WARM_KEY][-1]
    assert warm_route == {
        "stage": "warm_hpaqp71",
        "strategy": "terminal_tempered_state_warm_restart",
        "temperatures": 8,
        "max_temperature": 1000.0,
        "samples_per_stage": 20_000,
        "maximum_stages": 3,
        "stage_burn_in": 0.2,
    }


def test_global_orchestrator_rejects_a_drifted_posterior_cohort(tmp_path) -> None:
    source, audit, recent = _write_orchestrator_inputs(tmp_path)
    frame = pd.read_csv(audit).iloc[:-1]
    frame.to_csv(audit, index=False)

    with pytest.raises(ValueError, match="cohort drift"):
        orchestrator.main(
            [
                "--source",
                str(source),
                "--audit",
                str(audit),
                "--recent-mh",
                str(recent),
                "--output",
                str(tmp_path / "output"),
                "--plan-only",
            ]
        )


def test_global_orchestrator_builds_audit_from_standard_campaign(
    tmp_path, monkeypatch
) -> None:
    source = tmp_path / "source"
    source.mkdir()
    keys = ("QUALIFIED", "SENTINEL")
    pd.DataFrame(
        [
            {
                "candidate_key": key,
                "campaign_status": "included_full_campaign",
                "lpm_name": "DM",
                "study_area": "TEST",
            }
            for key in keys
        ]
    ).to_csv(source / "case_registry.csv", index=False)
    (source / "run_execution.json").write_text(
        json.dumps(
            {
                "status": "complete",
                "stage": "all",
                "selected_cases": len(keys),
            }
        ),
        encoding="utf-8",
    )
    for key in keys:
        result = source / "results" / key
        (result / "direct").mkdir(parents=True)
        (result / "direct" / "result.json").write_text(
            json.dumps(
                {
                    "input_variant": "frozen_source",
                    "forward_equivalence_0p25_sigma": key == "QUALIFIED",
                    "pyages_minus_archived_rms_sigma": 0.1,
                    "published_pyages_scores": {"relative_l1_percent": 1.0},
                }
            ),
            encoding="utf-8",
        )
        (result / "protocol.json").write_text(
            json.dumps(
                {
                    "free_parameters": ["mean_age"],
                    "parameter_ranges": {"mean_age": [0.01, 100.0]},
                }
            ),
            encoding="utf-8",
        )
    analysis = source / "results" / "QUALIFIED" / "analysis"
    analysis.mkdir()
    (analysis / "result.json").write_text(
        json.dumps(
            {
                "mcmc_qualification_status": "qualified",
                "comparison_scope": "cross_software_eligible",
                "max_rhat": 1.01,
                "min_bulk_ess": 200.0,
                "min_tail_ess": 180.0,
                "acceptance_rate_mean": 0.25,
                "minimum_relative_l1_percent": 0.9,
                "boundary_contact": False,
                "maximum_absolute_posterior_correlation": 0.1,
            }
        ),
        encoding="utf-8",
    )
    failures = source / "failures"
    failures.mkdir()
    (failures / "SENTINEL__mcmc.json").write_text(
        json.dumps({"error_type": "RuntimeError", "error": "registered"}),
        encoding="utf-8",
    )
    monkeypatch.setattr(orchestrator, "EXPECTED_STANDARD_CASES", len(keys))
    monkeypatch.setattr(orchestrator, "EXPECTED_STANDARD_MCMC_FAILURES", {"SENTINEL"})

    audit = tmp_path / "audit.csv"
    orchestrator._build_standard_audit(source, audit)

    frame = pd.read_csv(audit).set_index("candidate_key")
    assert frame.loc["QUALIFIED", "mcmc_status"] == "qualified"
    assert bool(frame.loc["QUALIFIED", "qualified_usgs"])
    assert frame.loc["QUALIFIED", "n_free_parameters"] == 1
    assert frame.loc["SENTINEL", "mcmc_status"] == "failed"
    assert frame.loc["SENTINEL", "mechanistic_class"] == "H_mcmc_failure"


def test_global_orchestrator_requires_one_baseline_mode(tmp_path) -> None:
    with pytest.raises(SystemExit):
        orchestrator.main(
            [
                "--source",
                str(tmp_path),
                "--recent-mh",
                str(tmp_path / "recent.csv"),
                "--output",
                str(tmp_path / "output"),
                "--plan-only",
            ]
        )


def test_global_orchestrator_materializes_common_qualification_skip(tmp_path) -> None:
    common = tmp_path / "common"
    for key, qualified, rhat in (
        ("PASS", True, 1.01),
        ("BAD_GATE", True, 1.20),
        ("NOT_QUALIFIED", False, 1.01),
    ):
        case = common / "cases" / key
        case.mkdir(parents=True)
        (case / "result.json").write_text(
            json.dumps(
                {
                    "candidate_key": key,
                    "qualified_usgs": qualified,
                    "max_rhat": rhat,
                    "min_bulk_ess": 200.0,
                    "min_tail_ess": 200.0,
                }
            ),
            encoding="utf-8",
        )

    skip_root = tmp_path / "skip"
    orchestrator._materialize_common_qualified_root(common, skip_root)

    assert orchestrator._extension_complete(skip_root)
    assert orchestrator._qualified_from_extension(skip_root) == {"PASS"}


def test_global_orchestrator_accepts_a_complete_intermediate_gate_failure(
    tmp_path, monkeypatch
) -> None:
    stage_root = tmp_path / "stage"

    def fake_run(command, **kwargs):
        stage_root.mkdir()
        (stage_root / "COMPLETE.marker").write_text("complete\n", encoding="utf-8")
        (stage_root / "progress.json").write_text(
            json.dumps(
                {
                    "phase": "complete",
                    "cases": {
                        "CASE": {
                            "qualified_usgs": False,
                            "status": "stage_failed_gates",
                        }
                    },
                }
            ),
            encoding="utf-8",
        )
        return orchestrator.subprocess.CompletedProcess(command, 1)

    monkeypatch.setattr(orchestrator.subprocess, "run", fake_run)
    state = {"stages": {}}
    orchestrator._run_command(
        stage="intermediate",
        command=["python", "runner.py"],
        output=tmp_path / "output",
        state=state,
        complete=lambda: orchestrator._extension_complete(stage_root),
        retries=1,
    )

    assert state["stages"]["intermediate"]["status"] == "complete"
    assert state["stages"]["intermediate"]["exit_code"] == 1
