# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

import ast
import json
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
ARTICLE = ROOT / "article"
REQUIRED_FIELDS = {
    "case_id",
    "manuscript_section",
    "description",
    "entrypoint",
    "config",
    "canonical_results",
    "figures",
    "tables",
    "manifest",
    "expected_runtime",
    "status",
}


def test_article_registry_has_complete_case_records():
    registry = yaml.safe_load((ARTICLE / "cases.yaml").read_text(encoding="utf-8"))

    assert set(registry) == {
        "s3_forward_verification",
        "s3_1_tracerlpm",
        "s3_2_shifted_exponential",
        "s4_1_holten",
        "s4_2_ploemeur",
        "holten_prior_dirichlet1",
    }
    for case_id, case in registry.items():
        assert REQUIRED_FIELDS <= set(case)
        assert case["case_id"] == case_id
        assert (ROOT / case["manifest"]).is_file()


def test_article_manifests_record_reproducibility_contract():
    registry = yaml.safe_load((ARTICLE / "cases.yaml").read_text(encoding="utf-8"))
    required = {
        "git_commit",
        "calculated_at",
        "environment",
        "seeds",
        "inputs",
        "scripts",
        "parameters",
        "canonical_outputs",
        "large_outputs",
    }

    for case in registry.values():
        manifest = json.loads((ROOT / case["manifest"]).read_text(encoding="utf-8"))
        assert required <= set(manifest)


def test_article_manifests_do_not_claim_legacy_commit_as_calculation_release():
    registry = yaml.safe_load((ARTICLE / "cases.yaml").read_text(encoding="utf-8"))

    for case in registry.values():
        manifest = json.loads((ROOT / case["manifest"]).read_text(encoding="utf-8"))
        assert manifest["release_tag"] is None
        assert manifest["requested_stable_tag"] is None
        assert "repository_release_tag_at_inventory" not in manifest
        assert manifest.get("legacy_pre_refactor_commit") == (
            "5af69268da4ed1e22cc5307eac8d6f46522f8ade"
        )


def test_postprocess_wrapper_never_calls_sampling_or_extension_entrypoints():
    source = (ROOT / "scripts/article/postprocess_existing.py").read_text(
        encoding="utf-8"
    )
    tree = ast.parse(source)
    forbidden = {"run_campaign", "run_pilots", "run_production", "analyze_and_extend"}
    calls = {
        node.func.attr
        for node in ast.walk(tree)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
    }

    assert calls.isdisjoint(forbidden)


def test_article_runs_are_routed_to_common_guard():
    registry = yaml.safe_load((ARTICLE / "cases.yaml").read_text(encoding="utf-8"))

    for case_id in (
        "s3_1_tracerlpm",
        "s3_2_shifted_exponential",
        "s4_1_holten",
        "s4_2_ploemeur",
        "holten_prior_dirichlet1",
    ):
        command = registry[case_id]["commands"]["run"]
        assert command[1:3] == ["-m", "scripts.article.run_full"]
        assert command[3] == case_id


def test_nonportable_tracerlpm_full_run_is_refused():
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "scripts.article.run_full",
            "s3_1_tracerlpm",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode != 0
    assert "not yet portable" in result.stderr


def test_article_tracerlpm_config_template_matches_versioned_mapping():
    config = yaml.safe_load(
        (
            ROOT / "validation/tracerlpm/config/runner-config.article.example.yaml"
        ).read_text(encoding="utf-8")
    )
    mapping = yaml.safe_load(
        (ROOT / "validation/tracerlpm/config/workbook-map.four-tracer.yaml").read_text(
            encoding="utf-8"
        )
    )

    assert config["workbook_sha256"] == mapping["workbook_sha256"]
    assert config["xll_sha256"] == (
        "17C37328D606864754A2F115FEC1CA56A70A06FC05BC5123DEB1A462FC91F9A7"
    )
    assert "dreuzy" not in str(config).lower()
    for key in ("workbook_path", "xll_path", "work_root", "output_root"):
        assert not Path(config[key]).is_absolute()


def test_windows_article_wrapper_defaults_to_current_candidate():
    wrapper = (ROOT / "scripts/windows/reproduce_article.ps1").read_text(
        encoding="utf-8"
    )

    assert "$Profile = 'publication-1.1'" in wrapper
    assert "$Identity = 'pretag-candidate'" in wrapper
    assert "'--tracerlpm-config'" in wrapper
    assert "'--dream-archive'" in wrapper
    assert "[string] $ExpectedTag = '1.0.2'" not in wrapper


def test_windows_transfer_scripts_are_hash_locked_and_stop_before_long_runs():
    prepare = (ROOT / "scripts/windows/prepare_article_transfer.ps1").read_text(
        encoding="utf-8"
    )
    bootstrap = (ROOT / "scripts/windows/bootstrap_article_machine.ps1").read_text(
        encoding="utf-8"
    )

    assert "scripts.release.build_article_transfer_kit" in prepare
    assert "Get-FileHash" in bootstrap
    assert "install/environment.yml" in bootstrap
    assert "scripts.article.smoke_tracerlpm_runtime" in bootstrap
    assert "scripts.article.reproduce_article', 'preflight'" in bootstrap
    assert "scripts.article.reproduce_article', 'run'" not in bootstrap
    assert "manifest.source_commit" in bootstrap
    assert "System.IO.Compression.ZipFile" in bootstrap
