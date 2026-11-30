# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Targeted tests for read-only shifted-exponential geometry post-processing."""

from __future__ import annotations

import math
from pathlib import Path

import matplotlib.figure
import numpy as np
import pandas as pd
import pytest

from scripts.article import postprocess_shifted_exponential_geometry as geometry

CANONICAL = Path(r"C:\pyages-runs\article-1.0.2\shifted_exponential")
requires_canonical = pytest.mark.skipif(
    not (CANONICAL / "manifest.json").is_file(),
    reason="canonical PyAges 1.0.2 shifted-exponential campaign is unavailable",
)


@pytest.fixture(scope="module")
def audit() -> geometry.CampaignAudit:
    return geometry.audit_campaign(CANONICAL)


@pytest.fixture(scope="module")
def cases(audit: geometry.CampaignAudit) -> list[geometry.CaseSamples]:
    return [
        geometry.load_case_samples(audit, case)
        for case, _, _ in geometry.EXPECTED_CASES
    ]


@pytest.fixture(scope="module")
def metrics(
    audit: geometry.CampaignAudit, cases: list[geometry.CaseSamples]
) -> pd.DataFrame:
    return geometry.calculate_case_metrics(audit, cases)


@requires_canonical
def test_selects_only_five_manifest_final_chains_per_case(
    audit: geometry.CampaignAudit,
) -> None:
    assert len(audit.final_chains) == 95
    for case, _, _ in geometry.EXPECTED_CASES:
        selected = [chain for chain in audit.final_chains if chain.case == case]
        assert [chain.chain for chain in selected] == [1, 2, 3, 4, 5]
        expected_steps = 20_000 if case == 10 else 10_000
        assert {chain.steps for chain in selected} == {expected_steps}


@requires_canonical
def test_extended_case_is_not_double_counted(audit: geometry.CampaignAudit) -> None:
    selected_case10 = [
        chain.path.name for chain in audit.final_chains if chain.case == 10
    ]
    assert len(selected_case10) == 5
    assert all(name.endswith("_n20000.npz") for name in selected_case10)
    assert len(audit.superseded_chains) == 5
    assert all(name.endswith("_n10000.npz") for name in audit.superseded_chains)
    assert not set(selected_case10) & {
        Path(name).name for name in audit.superseded_chains
    }


@requires_canonical
def test_expected_retained_sample_counts(cases: list[geometry.CaseSamples]) -> None:
    for samples in cases:
        expected = 79_995 if samples.case == 10 else 39_995
        assert len(samples.mu) == expected
        assert len(samples.t0) == expected
        assert len(samples.mtt) == expected
        per_chain = 15_999 if samples.case == 10 else 7_999
        assert {len(values) for values in samples.mu_by_chain} == {per_chain}


@requires_canonical
def test_mtt_is_exact_drawwise_sum(cases: list[geometry.CaseSamples]) -> None:
    for samples in cases:
        assert np.array_equal(samples.mtt, samples.mu + samples.t0)
        for mu, t0 in zip(samples.mu_by_chain, samples.t0_by_chain, strict=True):
            assert np.array_equal(mu + t0, np.asarray(mu) + np.asarray(t0))


@requires_canonical
def test_quantiles_match_canonical_summaries(
    audit: geometry.CampaignAudit,
    metrics: pd.DataFrame,
) -> None:
    canonical = pd.read_csv(audit.root / "posterior_summaries.csv")
    for row in canonical.itertuples(index=False):
        derived = metrics.loc[metrics["case"] == row.case].iloc[0]
        for statistic in (
            "mean",
            "median",
            "sd",
            "q025",
            "q10",
            "q25",
            "q75",
            "q90",
            "q975",
        ):
            assert math.isclose(
                float(derived[f"{row.parameter}_{statistic}"]),
                float(getattr(row, statistic)),
                rel_tol=1e-12,
                abs_tol=1e-12,
            )


@requires_canonical
def test_case9_reference_values(metrics: pd.DataFrame) -> None:
    row = metrics.loc[metrics["case"] == 9].iloc[0]
    assert int(row["pooled_samples"]) == 39_995
    assert float(row["pearson_mu_t0"]) == pytest.approx(-0.9711, abs=5e-4)
    assert float(row["mtt_median"]) == pytest.approx(40.275, abs=0.01)
    assert float(row["mtt_q10"]) == pytest.approx(37.90, abs=0.02)
    assert float(row["mtt_q90"]) == pytest.approx(43.74, abs=0.02)


@requires_canonical
def test_median_pearson_correlation(metrics: pd.DataFrame) -> None:
    assert float(metrics["pearson_mu_t0"].median()) == pytest.approx(-0.951, abs=0.002)


def test_kde_screen_is_deterministic() -> None:
    values = np.concatenate(
        (
            np.linspace(0.2, 2.0, 401),
            np.linspace(4.0, 6.0, 401),
        )
    )
    first_grid, first_density, first_bandwidth = geometry.binned_gaussian_kde(
        values, 1.0
    )
    second_grid, second_density, second_bandwidth = geometry.binned_gaussian_kde(
        values, 1.0
    )
    assert np.array_equal(first_grid, second_grid)
    assert np.array_equal(first_density, second_density)
    assert first_bandwidth == second_bandwidth
    assert geometry.detect_kde_peaks(
        first_grid, first_density, first_bandwidth
    ) == geometry.detect_kde_peaks(second_grid, second_density, second_bandwidth)


@requires_canonical
def test_figure_uses_only_canonical_surface_and_final_chains(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    audit: geometry.CampaignAudit,
    cases: list[geometry.CaseSamples],
    metrics: pd.DataFrame,
) -> None:
    reads: list[Path] = []
    original_read_csv = geometry.pd.read_csv

    def recording_read_csv(path, *args, **kwargs):
        reads.append(Path(path).resolve())
        return original_read_csv(path, *args, **kwargs)

    saves: list[Path] = []

    def recording_savefig(self, path, *args, **kwargs):
        saves.append(Path(path).resolve())

    monkeypatch.setattr(geometry.pd, "read_csv", recording_read_csv)
    monkeypatch.setattr(matplotlib.figure.Figure, "savefig", recording_savefig)
    case9 = cases[8]
    curves = {}
    for parameter, values in {
        "mu": case9.mu,
        "t0": case9.t0,
        "mtt": case9.mtt,
    }.items():
        grid, density, _ = geometry.binned_gaussian_kde(values, 1.0)
        curves[(9, parameter)] = (grid, density)
    geometry.render_figure2(audit, case9, metrics, curves, tmp_path)
    assert reads == [
        (audit.root / "figure2_objective_grid_sqrt_J_data_over_4.csv").resolve()
    ]
    assert {chain.steps for chain in audit.final_chains if chain.case == 9} == {10_000}
    assert len(case9.mu) == 39_995
    assert all(path.parent == tmp_path.resolve() for path in saves)


@requires_canonical
def test_analysis_never_writes_to_canonical_campaign(
    audit: geometry.CampaignAudit,
) -> None:
    before = {
        relative: (sha256, (audit.root / relative).stat().st_mtime_ns)
        for relative, sha256 in audit.artifact_hashes.items()
    }
    loaded = [
        geometry.load_case_samples(audit, case)
        for case, _, _ in geometry.EXPECTED_CASES
    ]
    geometry.calculate_case_metrics(audit, loaded)
    geometry.screen_modality(loaded)
    geometry.screen_joint_geometry(loaded)
    after = {
        relative: (
            geometry.sha256_file(audit.root / relative),
            (audit.root / relative).stat().st_mtime_ns,
        )
        for relative in audit.artifact_hashes
    }
    assert after == before
