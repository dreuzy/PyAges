# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Contracts for the reader-facing USGS--TracerLPM evidence summary."""

from __future__ import annotations

import hashlib
import json

import pandas as pd
import pytest

from scripts.article.usgs.build_case_catalog import (
    _case_studies_index_markdown,
    _case_studies_markdown,
    _copy_figures,
    _excluded_markdown,
    _extension_sources,
    _index_markdown,
    _interactive_3d_markup,
    _load_interactive_payloads,
    _methodology_markdown,
    _public_unavailable_ledger,
)
from scripts.article.usgs.validate_article_evidence import DEFAULT_CATALOG
from scripts.article.usgs.validate_article_evidence import (
    validate as validate_article_evidence,
)


def test_warm_extension_replaces_one_case_with_combined_qualified_chains(
    tmp_path,
) -> None:
    root = tmp_path / "warm"
    root.mkdir()
    progress = {
        "status": "qualified",
        "candidate_key": "HPAQPAS1-71__L1163",
        "qualified_usgs": True,
    }
    final = {
        **progress,
        "max_rhat": 1.030948,
        "min_bulk_ess": 202.725,
        "min_tail_ess": 973.405,
        "retained_draws_per_chain": 80_003,
    }
    (root / "progress.json").write_text(json.dumps(progress), encoding="utf-8")
    (root / "final_summary.json").write_text(json.dumps(final), encoding="utf-8")
    (root / "protocol.json").write_text(
        json.dumps({"candidate_key": "HPAQPAS1-71__L1163", "ensembles": 6}),
        encoding="utf-8",
    )
    (root / "COMPLETE.marker").write_text("status=qualified\n", encoding="utf-8")
    for ensemble in range(1, 7):
        chain = (
            root
            / "combined"
            / "runs"
            / "HPAQPAS1-71__L1163"
            / f"ensemble_{ensemble:03d}"
            / "cold_chain.csv.gz"
        )
        chain.parent.mkdir(parents=True)
        chain.write_bytes(b"chain")

    sources = _extension_sources(root, "targeted recovery campaign")

    source = sources["HPAQPAS1-71__L1163"]
    assert source["stage"] == "warm-restart tempered extension"
    assert source["algorithm"] == "adaptive parallel tempering warm restart"
    assert source["qualified"] is True
    assert source["samples_per_ensemble"] == 80_003
    assert len(source["chain_files"]) == 6


def test_warm_extension_rejects_non_terminal_progress(tmp_path) -> None:
    root = tmp_path / "warm"
    root.mkdir()
    (root / "progress.json").write_text(
        json.dumps(
            {
                "status": "running",
                "candidate_key": "HPAQPAS1-71__L1163",
            }
        ),
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="not complete and qualified"):
        _extension_sources(root, "targeted recovery campaign")


def test_checked_in_article_catalog_is_the_final_705_of_705_contract() -> None:
    report = validate_article_evidence(DEFAULT_CATALOG)

    assert report["status"] == "valid", report["errors"]
    assert report["counts"] == {
        "deterministic_cases": 900,
        "standard_mcmc_cases": 705,
        "qualified": 705,
        "not_qualified": 0,
        "historical_compatibility_without_standard_mcmc": 195,
        "missing_final_chain_sets": 0,
        "warm_restart_cases": ["HPAQPAS1-71__L1163"],
    }


def test_public_unavailable_ledger_drops_machine_local_case_paths() -> None:
    source = pd.DataFrame(
        {
            "candidate_key": ["CASE-1"],
            "causal_label": ["Documented exclusion"],
            "case_json": [r"C:\pyages-runs\campaign\cases\CASE-1\case.json"],
        }
    )

    public = _public_unavailable_ledger(source)

    assert list(public.columns) == ["candidate_key", "causal_label"]
    assert public.to_dict(orient="records") == [
        {"candidate_key": "CASE-1", "causal_label": "Documented exclusion"}
    ]


@pytest.mark.parametrize(
    "path",
    [
        r"C:\private\unexpected.json",
        "/home/researcher/private/unexpected.json",
        "/Users/researcher/private/unexpected.json",
    ],
)
def test_public_unavailable_ledger_rejects_other_absolute_paths(path: str) -> None:
    source = pd.DataFrame(
        {
            "candidate_key": ["CASE-1"],
            "case_json": [r"C:\private\expected-to-be-removed.json"],
            "unexpected_provenance": [path],
        }
    )

    with pytest.raises(ValueError, match="absolute local path"):
        _public_unavailable_ledger(source)


def test_catalog_index_registers_only_summary_pages_in_the_toctree() -> None:
    records = [
        {
            "candidate_key": "CASE-1",
            "identity": {"n_free_parameters": 1},
            "mcmc": {"qualified": True},
        },
        {
            "candidate_key": "CASE-2",
            "identity": {"n_free_parameters": 2},
            "mcmc": {"qualified": None},
        },
    ]

    index = _index_markdown(records, "2026-12-07", 0, 238)

    assert "\nmethodology\n" in index
    assert "\ndeterministic-results\n" in index
    assert "\nposterior-results\n" in index
    assert "\ncase-studies\n" in index
    assert "\nexcluded\n" in index
    assert "cases/CASE-1" not in index
    assert "cases/CASE-2" not in index


def test_catalog_pages_identify_the_three_jurgens_sources_and_case_flow() -> None:
    records = [
        {
            "candidate_key": "CASE-1",
            "identity": {"n_free_parameters": 1},
            "mcmc": {"qualified": True},
        }
    ]

    index = _index_markdown(records, "2026-12-07", 0, 238)
    methodology = _methodology_markdown()

    for doi in (
        "10.5066/P9W7T0DN",
        "10.1038/s43247-022-00473-y",
        "10.3133/tm4F3",
    ):
        assert doi in index
        assert doi in methodology
    assert "1,282 rows in Table 4" in methodology
    assert "1,279 candidate cases" in methodology
    assert "1,138 prepared reference calculations" in methodology
    assert "705 enter the standard posterior campaign" in methodology
    assert "195" in methodology


def test_case_study_landing_registers_one_page_per_dimension() -> None:
    page = _case_studies_index_markdown(
        {
            1: {"ONE": ["objective_profile_1d.png"]},
            2: {"TWO": ["objective_surface_full.png"]},
            3: {"THREE": ["objective_slices_3d.png", "objective_views_3d.png"]},
        }
    )

    assert "\ncase-studies-1d\n" in page
    assert "\ncase-studies-2d\n" in page
    assert "\ncase-studies-3d\n" in page
    assert "1D profiles" in page
    assert "3D cuts and views" in page


def test_exclusion_page_summarizes_reasons_without_case_rows() -> None:
    unavailable = pd.DataFrame(
        {
            "candidate_key": ["CASE-1", "CASE-2", "CASE-3"],
            "causal_label": ["Composite", "Composite", "Inconsistent"],
            "causal_interpretation": [
                "No individual forward target.",
                "No individual forward target.",
                "Archived values do not reconcile.",
            ],
            "fit_type": ["median_range", "median_range", "standard_fit"],
        }
    )

    page = _excluded_markdown(unavailable)

    assert "| Composite | 2 | No individual forward target. |" in page
    assert "| Inconsistent | 1 | Archived values do not reconcile. |" in page
    assert "CASE-1" not in page


def test_copy_figures_keeps_only_reader_facing_surface(tmp_path) -> None:
    source_1 = tmp_path / "source-1" / "CASE-1"
    source_1.mkdir(parents=True)
    (source_1 / "objective_surface_full.png").write_bytes(b"full-1")
    (source_1 / "objective_surface_by_chain.png").write_bytes(b"chains")
    source_2 = tmp_path / "source-2" / "CASE-2"
    source_2.mkdir(parents=True)
    (source_2 / "objective_surface_full.png").write_bytes(b"full-2")
    ignored = tmp_path / "source-2" / "NOT-SELECTED"
    ignored.mkdir(parents=True)
    (ignored / "objective_surface_full.png").write_bytes(b"ignored")
    output = tmp_path / "output"
    stale = output / "figures" / "OLD" / "stale.png"
    stale.parent.mkdir(parents=True)
    stale.write_bytes(b"stale")

    copied = _copy_figures(
        [tmp_path / "source-1", tmp_path / "source-2"],
        output,
        ["CASE-1", "CASE-2"],
    )

    assert copied == {
        "CASE-1": ["objective_surface_full.png"],
        "CASE-2": ["objective_surface_full.png"],
    }
    assert (output / "figures" / "CASE-1" / "objective_surface_full.png").is_file()
    assert (output / "figures" / "CASE-2" / "objective_surface_full.png").is_file()
    assert not (
        output / "figures" / "CASE-1" / "objective_surface_by_chain.png"
    ).exists()
    assert not (output / "figures" / "NOT-SELECTED").exists()
    assert not stale.exists()


def test_interactive_3d_payload_is_validated_and_lazy_loaded(tmp_path) -> None:
    output = tmp_path / "output"
    path = output / "figures" / "CASE-3D" / "objective_views_3d.json"
    path.parent.mkdir(parents=True)
    payload = {
        "format_version": 1,
        "case_key": "CASE-3D",
        "color": {"minimum": -2.0, "maximum": 1.0},
        "scenes": [{"kind": "points"}] * 4,
    }
    path.write_text(json.dumps(payload), encoding="utf-8")

    loaded = _load_interactive_payloads(
        output, {"CASE-3D": ["objective_views_3d.json"]}
    )
    assert loaded["CASE-3D"] == payload
    markup = "\n".join(
        _interactive_3d_markup("CASE-3D", "figures/CASE-3D/objective_views_3d.json")
    )

    assert 'class="pyages-usgs-3d"' in markup
    assert 'data-payload-url="figures/CASE-3D/objective_views_3d.json"' in markup
    assert 'aria-busy="true"' in markup
    assert 'type="application/json"' not in markup
    assert '"case_key":"CASE-3D"' not in markup


def test_checked_in_visualization_contract_is_complete_and_english() -> None:
    manifest_path = DEFAULT_CATALOG / "data" / "visualization_manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    assert manifest["schema_version"] == 1
    assert len(manifest["figures"]) == 9
    assert len(manifest["generators"]) == 4
    assert len(manifest["representative_assets"]) == 27
    for artifact in manifest["figures"]:
        figure_path = DEFAULT_CATALOG / artifact["path"]
        assert figure_path.is_file()
        assert (
            hashlib.sha256(figure_path.read_bytes()).hexdigest().upper()
            == artifact["sha256"]
        )
        assert artifact["source_tables"]
        for source in artifact["source_tables"]:
            source_path = DEFAULT_CATALOG / source["path"]
            assert source_path.is_file()
            assert (
                hashlib.sha256(source_path.read_bytes()).hexdigest().upper()
                == source["sha256"]
            )
    for artifact in manifest["representative_assets"]:
        asset_path = DEFAULT_CATALOG / artifact["path"]
        assert asset_path.is_file()
        assert (
            hashlib.sha256(asset_path.read_bytes()).hexdigest().upper()
            == artifact["sha256"]
        )
    repository_root = DEFAULT_CATALOG.parents[2]
    for artifact in manifest["generators"]:
        generator_path = repository_root / artifact["path"]
        assert generator_path.is_file()
        assert (
            hashlib.sha256(generator_path.read_bytes()).hexdigest().upper()
            == artifact["sha256"]
        )
    for name, expected in manifest["catalogue_inputs"].items():
        input_path = DEFAULT_CATALOG / "data" / name
        assert input_path.is_file()
        assert hashlib.sha256(input_path.read_bytes()).hexdigest().upper() == expected

    pages = "\n".join(
        path.read_text(encoding="utf-8")
        for path in sorted(DEFAULT_CATALOG.glob("*.md"))
    )
    for french_label in (
        "point publié proche du minimum commun",
        "déplacement surtout porté",
        "Référence composite non rejouable",
        "Cible d'archive non auto-cohérente",
    ):
        assert french_label not in pages
    assert 'type="application/json"' not in pages
    assert "data-payload-url=" in pages


def test_case_study_combines_context_solutions_draws_and_conclusion() -> None:
    record = {
        "candidate_key": "BISCPAS1-01__L2",
        "identity": {
            "study_area": "BISCPAS1",
            "lpm_name": "DM",
            "tracers": "3H+3He(trit)+14C",
            "n_observations": 3,
            "fit_type": "standard_fit",
            "input_variant": "frozen_source",
        },
        "deterministic": {
            "classification": "common minimum",
            "published_l1_percent": 2.0,
            "l1_at_l1_optimum_percent": 1.0,
            "l1_at_chi_optimum_percent": 1.1,
            "chi_at_chi_optimum": 0.05,
            "chi_at_l1_optimum": 0.06,
            "boundary_contact": False,
        },
        "mcmc": {
            "stage": "targeted ESS extension",
            "minimum_relative_l1_percent": 1.05,
            "retained_draws": 12000,
            "max_rhat": 1.01,
            "min_bulk_ess": 500.0,
            "min_tail_ess": 450.0,
            "max_abs_parameter_correlation": 0.4,
        },
        "parameters": [
            {
                "name": "mean_age",
                "lower": 0.01,
                "upper": 100.0,
                "published": 20.0,
                "l1_optimum": 21.0,
                "chi_square_optimum": 20.5,
                "best_mcmc": 20.9,
                "posterior": {
                    "median": 20.8,
                    "lower_12_5": 19.0,
                    "upper_87_5": 22.0,
                    "relative_half_width": 0.07,
                },
            }
        ],
    }

    page = _case_studies_markdown(
        [record], {"BISCPAS1-01__L2": ["objective_surface_full.png"]}
    )

    assert "Study area BISCPAS1" in page
    assert "figures/BISCPAS1-01__L2/objective_surface_full.png" in page
    assert "Posterior median [12.5%, 87.5%]" in page
    assert "20.8 [19, 22]" in page
    assert "**Conclusion.**" in page
