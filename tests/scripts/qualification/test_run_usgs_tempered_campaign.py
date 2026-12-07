# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Small deterministic contracts for the full tempering campaign."""

from __future__ import annotations

import pandas as pd
import pytest

from scripts.qualification import run_usgs_tempered_ess_extension as extension
from scripts.qualification.run_usgs_tempered_campaign import (
    _analysis_markdown,
    build_campaign_order,
)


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
