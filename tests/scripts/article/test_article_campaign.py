# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

import importlib.util
import json

import pytest

from scripts.article import (
    reproduce_article,
    run_final_holten_h4,
    run_final_shifted_exponential,
    run_holten_prior_robustness,
)
from scripts.article import run_ploemeur_shifted_exponential_final as ploemeur_shifted
from scripts.article import run_ploemeur_targeted_ig_reproduction as ploemeur_ig
from scripts.release import build_article_package, build_reproduction_archive
from validation.tracerlpm.benchmark.scripts import generate_inputs


def test_fresh_campaign_rebases_every_generated_article_artifact(tmp_path):
    rebased = build_article_package.artifacts_for_campaign(tmp_path)
    by_id = {artifact.identifier: artifact.source for artifact in rebased}

    assert by_id["forward_results"] == tmp_path / "forward/case_results.csv"
    assert by_id["table3_cases"] == (
        tmp_path / "tracerlpm/benchmark/generated/robustness-study/results.csv"
    )
    assert by_id["figure2_pdf"] == (
        tmp_path / "shifted_exponential/figure2_shifted_exponential_final.pdf"
    )
    assert by_id["figure3_pdf"] == tmp_path / "holten_h4/figure3_holten_final.pdf"
    assert by_id["figure4_pdf"] == (
        tmp_path / "ploemeur_shifted_exponential/figure4_ploemeur_final.pdf"
    )
    assert by_id["ploemeur_ig_summary"] == (
        tmp_path / "ploemeur_physical_ig/ploemeur_ig_stabilized_results.csv"
    )


def test_forward_stage_uses_the_versioned_qualification_config(tmp_path):
    stages = reproduce_article._stage_map(
        tmp_path,
        workers=1,
        tracer_config=tmp_path / "tracerlpm.yaml",
        allow_dirty=False,
    )
    command = stages["forward"].command

    assert command[command.index("--config") + 1] == str(
        reproduce_article.ROOT / "validation/tracerlpm/benchmark/configs/campaign.yaml"
    )


def test_publication_profile_runs_tracerlpm_functional_smoke_before_campaign(
    tmp_path,
):
    tracer_config = tmp_path / "tracerlpm.yaml"
    stages = reproduce_article._stage_map(
        tmp_path,
        workers=1,
        tracer_config=tracer_config,
        allow_dirty=False,
        profile="publication-1.1",
        identity="pretag-candidate",
    )

    selected = reproduce_article._profile_stages("publication-1.1")
    assert selected.index("tracerlpm_smoke") < selected.index("tracerlpm")
    smoke = stages["tracerlpm_smoke"]
    assert smoke.component == "tracerlpm-runtime"
    assert smoke.command[:3] == (
        reproduce_article.sys.executable,
        "-m",
        "scripts.article.smoke_tracerlpm_runtime",
    )
    assert smoke.command[smoke.command.index("--config") + 1] == str(tracer_config)
    assert smoke.expected == (tmp_path / "tracerlpm_smoke/smoke_contract.json",)

    smoke_cases = reproduce_article.ROOT / (
        "validation/tracerlpm/samples/cases-four-tracer.yaml"
    )
    payload = reproduce_article.yaml.safe_load(smoke_cases.read_text(encoding="utf-8"))
    assert payload[0]["x_axis"] == "CFC-11"
    assert payload[0]["y_axis"] == "SF6"
    assert len(payload[0]["expected_model1_sha256"]) == 64
    assert len(payload[0]["expected_model2_sha256"]) == 64


def test_archive_stage_requires_the_exact_release_tag(tmp_path):
    stages = reproduce_article._stage_map(
        tmp_path,
        workers=1,
        tracer_config=tmp_path / "tracerlpm.yaml",
        allow_dirty=False,
    )

    command = stages["archive"].command

    assert command[command.index("--expected-tag") + 1] == "1.0.2"
    assert "--allow-untagged" not in command


def test_current_profiles_use_stable_version_without_relabelling_historical_profile():
    assert reproduce_article.__version__ == "1.1.0"
    assert reproduce_article._profile("publication-1.1")["source_version"] == (
        reproduce_article.__version__
    )
    assert reproduce_article._profile("postprocess-1.1")["source_version"] == (
        reproduce_article.__version__
    )
    assert reproduce_article._profile("core-1.0.2")["source_version"] == "1.0.2"


def test_publication_profile_consumes_the_four_stable_usgs_contracts(tmp_path):
    stages = reproduce_article._stage_map(
        tmp_path,
        workers=3,
        tracer_config=tmp_path / "tracerlpm.yaml",
        allow_dirty=False,
        profile="publication-1.1",
        identity="pretag-candidate",
    )

    expected = {
        "usgs_prepare": tmp_path / "usgs/prepared_inputs_manifest.json",
        "usgs_run": tmp_path / "usgs/run_contract.json",
        "usgs_assemble": tmp_path / "usgs/assembled/assembly_contract.json",
        "usgs_validate": tmp_path / "usgs/validation/validation_contract.json",
    }
    for stage_name, contract in expected.items():
        stage = stages[stage_name]
        assert stage.expected == (contract,)
        assert stage.command[:4] == (
            reproduce_article.sys.executable,
            "-m",
            "scripts.article.usgs",
            stage_name.removeprefix("usgs_"),
        )
        assert stage.command[stage.command.index("--campaign") + 1] == str(
            tmp_path / "usgs"
        )
    assert stages["usgs_validate"].command[-2:] == ("--level", "publication")


def test_publication_profile_validates_the_article_specific_usgs_catalog(tmp_path):
    stages = reproduce_article._stage_map(
        tmp_path,
        workers=3,
        tracer_config=tmp_path / "tracerlpm.yaml",
        allow_dirty=False,
        profile="publication-1.1",
        identity="pretag-candidate",
    )

    stage = stages["usgs_article_validate"]
    assert stage.component == "usgs-article-evidence"
    assert stage.command[:3] == (
        reproduce_article.sys.executable,
        "-m",
        "scripts.article.usgs.validate_article_evidence",
    )
    assert stage.command[stage.command.index("--catalog-root") + 1] == str(
        reproduce_article.ROOT / "docs/studies/usgs-tracerlpm"
    )
    assert stage.expected == (
        tmp_path / "usgs/article_evidence/article_evidence_contract.json",
    )
    assert "usgs_article_validate" in reproduce_article._profile_stages(
        "publication-1.1"
    )


def test_historical_pretag_candidate_does_not_require_a_git_tag(monkeypatch):
    monkeypatch.setattr(reproduce_article, "__version__", "1.1.0rc3")
    monkeypatch.setattr(
        reproduce_article.importlib.metadata,
        "version",
        lambda unused: reproduce_article.__version__,
    )
    monkeypatch.setattr(reproduce_article, "_git", lambda *unused: "")

    assert (
        reproduce_article._check_release_identity(
            reproduce_article.RELEASE_TAG,
            False,
            profile_name="publication-1.1",
            identity="pretag-candidate",
        )
        == []
    )


def test_final_release_requires_matching_installed_version_and_annotated_tag(
    monkeypatch,
):
    monkeypatch.setattr(
        reproduce_article, "__version__", reproduce_article.RELEASE_VERSION
    )
    monkeypatch.setattr(
        reproduce_article.importlib.metadata,
        "version",
        lambda unused: reproduce_article.RELEASE_VERSION,
    )

    def tagged_git(*args):
        if args[:2] == ("tag", "--points-at"):
            return reproduce_article.RELEASE_TAG
        if args[:2] == ("cat-file", "-t"):
            return "tag"
        raise AssertionError(args)

    monkeypatch.setattr(reproduce_article, "_git", tagged_git)

    assert (
        reproduce_article._check_release_identity(
            reproduce_article.RELEASE_TAG,
            False,
            profile_name="publication-1.1",
            identity="final-release",
        )
        == []
    )


def test_release_identity_rejects_lightweight_tag(monkeypatch):
    monkeypatch.setattr(
        reproduce_article, "__version__", reproduce_article.RELEASE_VERSION
    )
    monkeypatch.setattr(
        reproduce_article.importlib.metadata,
        "version",
        lambda unused: reproduce_article.RELEASE_VERSION,
    )
    monkeypatch.setattr(
        reproduce_article,
        "_git",
        lambda *args: (
            reproduce_article.RELEASE_TAG
            if args[:2] == ("tag", "--points-at")
            else "commit"
        ),
    )

    assert reproduce_article._check_release_identity(
        reproduce_article.RELEASE_TAG,
        False,
        profile_name="publication-1.1",
        identity="final-release",
    ) == [
        f"release tag {reproduce_article.RELEASE_TAG!r} must be annotated, "
        "not lightweight"
    ]


def test_reproduction_environment_rejects_enabled_user_site(monkeypatch):
    monkeypatch.setattr(reproduce_article.site, "ENABLE_USER_SITE", True)

    observed, errors = reproduce_article._check_reproduction_environment()

    assert observed["user_site_enabled"] == "true"
    assert (
        "Python user-site packages are enabled; set PYTHONNOUSERSITE=1 before "
        "launching the article campaign"
    ) in errors


def test_ploemeur_ig_stage_rejects_ambient_protocol_overrides(monkeypatch, tmp_path):
    stages = reproduce_article._stage_map(
        tmp_path,
        workers=1,
        tracer_config=tmp_path / "tracerlpm.yaml",
        allow_dirty=False,
        profile="publication-1.1",
        identity="pretag-candidate",
    )
    variable = "PYAGES_PLOEMEUR_IG_PRODUCTION_STEPS"
    monkeypatch.setenv(variable, "20")

    errors = reproduce_article._check_parameter_overrides(stages, ("ploemeur_ig",))

    assert errors == [
        "stage ploemeur_ig forbids ambient parameter override "
        f"{variable}; remove it before running the article campaign"
    ]
    assert reproduce_article._check_parameter_overrides(stages, ("forward",)) == []


def test_dream_evidence_is_rejected_by_preflight_before_long_stages():
    report, errors = reproduce_article._check_external_evidence(
        None, identity="pretag-candidate"
    )

    assert report["status"] == "invalid"
    assert "DREAM external evidence: external archive path was not supplied" in errors


def test_cli_expected_tag_defaults_to_selected_profile(monkeypatch, tmp_path):
    observed = {}

    def fake_preflight(*args, **unused_kwargs):
        observed["expected_tag"] = args[5]
        return {"passed": True}

    monkeypatch.setattr(reproduce_article, "preflight", fake_preflight)

    assert (
        reproduce_article.main(
            [
                "preflight",
                "--output",
                str(tmp_path),
                "--profile",
                "core-1.0.2",
                "--stages",
                "forward",
            ]
        )
        == 0
    )
    assert observed["expected_tag"] == "1.0.2"


def test_stage_entrypoint_probe_reports_transitive_import_failures():
    stages = {
        "valid": reproduce_article.Stage(
            "valid", (reproduce_article.sys.executable, "-m", "json"), ()
        ),
        "missing": reproduce_article.Stage(
            "missing",
            (
                reproduce_article.sys.executable,
                "-m",
                "pyages.module_that_does_not_exist",
            ),
            (),
        ),
    }

    modules, errors = reproduce_article._check_stage_entrypoints(
        stages, ("valid", "missing")
    )

    assert modules == {
        "valid": "json",
        "missing": "pyages.module_that_does_not_exist",
    }
    assert len(errors) == 1
    assert errors[0].startswith(
        "stage missing entry point 'pyages.module_that_does_not_exist' "
        "is not importable: ModuleNotFoundError:"
    )


def test_current_article_stage_entrypoints_are_resolvable_without_running_campaign(
    tmp_path,
):
    stages = reproduce_article._stage_map(
        tmp_path,
        workers=1,
        tracer_config=tmp_path / "tracerlpm.yaml",
        allow_dirty=False,
    )

    for name in reproduce_article._profile_stages("publication-1.1"):
        command = stages[name].command
        module = command[command.index("-m") + 1]
        assert importlib.util.find_spec(module) is not None, (
            f"{name} entry point cannot be resolved: {module}"
        )


@pytest.mark.parametrize(
    "runner",
    (
        run_final_shifted_exponential,
        run_final_holten_h4,
        run_holten_prior_robustness,
        ploemeur_shifted,
        ploemeur_ig,
    ),
)
def test_article_manifest_sources_exist_and_use_central_diagnostics(runner):
    sources = tuple(path.resolve() for path in runner._manifest_sources())
    central = (
        reproduce_article.ROOT / "pyages/calibration/methods/mh/diagnostics.py"
    ).resolve()
    removed_facade = (
        reproduce_article.ROOT / "scripts/common/mcmc_diagnostics.py"
    ).resolve()

    assert sources
    assert len(sources) == len(set(sources))
    assert all(path.is_file() for path in sources)
    assert central in sources
    assert removed_facade not in sources


@pytest.mark.parametrize(
    ("runner", "expected_helpers"),
    (
        (
            run_final_shifted_exponential,
            {
                "io.py",
                "mcmc_descriptive.py",
                "provenance.py",
                "publication_plotting.py",
                "reporting.py",
            },
        ),
        (
            run_final_holten_h4,
            {
                "mcmc_descriptive.py",
                "provenance.py",
                "publication_plotting.py",
                "reporting.py",
            },
        ),
        (
            run_holten_prior_robustness,
            {
                "mcmc_descriptive.py",
                "provenance.py",
                "publication_plotting.py",
            },
        ),
        (
            ploemeur_shifted,
            {"provenance.py", "publication_plotting.py", "reporting.py"},
        ),
        (ploemeur_ig, {"provenance.py", "reporting.py"}),
    ),
)
def test_article_manifest_sources_hash_imported_common_helpers(
    runner, expected_helpers
):
    common = (reproduce_article.ROOT / "scripts/common").resolve()
    sources = {path.resolve() for path in runner._manifest_sources()}

    assert {common / name for name in expected_helpers}.issubset(sources)


def test_campaign_resume_requires_status_and_expected_artifacts(monkeypatch, tmp_path):
    expected = tmp_path / "result.json"
    stage = reproduce_article.Stage("short", ("python", "short.py"), (expected,))
    manifest = {
        "schema_version": 1,
        "created_at": "test",
        "git_head": "test",
        "diagnostic_contract": reproduce_article.DIAGNOSTIC_CONTRACT,
        "campaign_root": str(tmp_path),
        "stages": {"short": {"status": "success"}},
    }
    (tmp_path / "campaign_manifest.json").write_text(
        json.dumps(manifest), encoding="utf-8"
    )
    calls = []

    def fake_run(unused_stage, unused_log):
        calls.append(True)
        expected.write_text("{}", encoding="utf-8")
        return 0

    monkeypatch.setattr(reproduce_article, "_run_stage", fake_run)

    assert (
        reproduce_article.run_campaign(
            tmp_path, {"short": stage}, ("short",), resume=True, dry_run=False
        )
        == 0
    )
    assert calls == [True]


def test_campaign_manifest_tracks_revision_used_by_each_stage(monkeypatch, tmp_path):
    manifest = {
        "schema_version": 1,
        "git_head": "initial-revision",
        "diagnostic_contract": reproduce_article.DIAGNOSTIC_CONTRACT,
        "stages": {"forward": {"status": "success"}},
    }
    path = tmp_path / "campaign_manifest.json"
    path.write_text(json.dumps(manifest), encoding="utf-8")
    monkeypatch.setattr(reproduce_article, "_git", lambda *unused: "current-revision")

    loaded = reproduce_article._load_manifest(path, tmp_path)

    assert loaded["initial_git_head"] == "initial-revision"
    assert loaded["git_head"] == "current-revision"
    assert loaded["stages"]["forward"]["git_head"] == "initial-revision"


def test_campaign_dry_run_never_launches_a_stage(monkeypatch, tmp_path, capsys):
    expected = tmp_path / "result.json"
    stage = reproduce_article.Stage("short", ("python", "short.py"), (expected,))
    monkeypatch.setattr(reproduce_article, "_git", lambda *unused: "test-revision")
    monkeypatch.setattr(
        reproduce_article,
        "_run_stage",
        lambda *unused: pytest.fail("dry-run must not launch a stage"),
    )

    result = reproduce_article.run_campaign(
        tmp_path, {"short": stage}, ("short",), resume=False, dry_run=True
    )

    assert result == 0
    assert "DRY   short:" in capsys.readouterr().out
    assert not expected.exists()
    assert not (tmp_path / "campaign_manifest.json").exists()


def test_reproduce_entrypoint_routes_dry_run_without_scientific_execution(
    monkeypatch, tmp_path
):
    observed = {}
    monkeypatch.setattr(
        reproduce_article,
        "preflight",
        lambda *unused, **unused_kwargs: {"passed": True},
    )

    def fake_run(
        output,
        stages,
        selected,
        *,
        resume,
        dry_run,
        profile_name,
        identity,
    ):
        observed.update(
            output=output,
            selected=selected,
            resume=resume,
            dry_run=dry_run,
            profile_name=profile_name,
            identity=identity,
        )
        return 0

    monkeypatch.setattr(reproduce_article, "run_campaign", fake_run)

    assert (
        reproduce_article.main(
            [
                "run",
                "--output",
                str(tmp_path),
                "--stages",
                "shifted_exponential",
                "--dry-run",
            ]
        )
        == 0
    )
    assert observed == {
        "output": tmp_path.resolve(),
        "selected": ("shifted_exponential",),
        "resume": False,
        "dry_run": True,
        "profile_name": "publication-1.1",
        "identity": "pretag-candidate",
    }


def test_resume_refuses_to_rewrite_an_older_diagnostic_contract(monkeypatch, tmp_path):
    manifest = tmp_path / "campaign_manifest.json"
    manifest.write_text(
        json.dumps({"schema_version": 1, "stages": {}}), encoding="utf-8"
    )
    monkeypatch.setattr(reproduce_article, "_git", lambda *unused: "test-revision")

    with pytest.raises(ValueError, match="different diagnostic contract"):
        reproduce_article.run_campaign(tmp_path, {}, (), resume=True, dry_run=True)

    assert json.loads(manifest.read_text(encoding="utf-8")) == {
        "schema_version": 1,
        "stages": {},
    }


def test_validate_campaign_accepts_successful_fresh_stage(tmp_path):
    expected = tmp_path / "forward" / "summary.json"
    expected.parent.mkdir()
    expected.write_text("{}", encoding="utf-8")
    manifest = {
        "schema_version": 1,
        "git_head": "campaign-revision",
        "stages": {
            "forward": {
                "status": "success",
                "returncode": 0,
                "git_head": "execution-revision",
            }
        },
    }
    (tmp_path / "campaign_manifest.json").write_text(
        json.dumps(manifest), encoding="utf-8"
    )
    stage = reproduce_article.Stage("forward", ("python", "forward.py"), (expected,))

    report = reproduce_article.validate_campaign(
        tmp_path, {"forward": stage}, ("forward",)
    )

    assert report["status"] == "valid"
    assert report["stages"]["forward"] == {
        "status": "valid",
        "recorded_git_head": "execution-revision",
        "expected_file_count": 1,
        "missing_expected": [],
    }
    assert report["errors"] == []


def test_validate_campaign_rejects_missing_expected_file(tmp_path):
    expected = tmp_path / "forward" / "summary.json"
    manifest = {
        "schema_version": 1,
        "stages": {"forward": {"status": "success", "returncode": 0}},
    }
    (tmp_path / "campaign_manifest.json").write_text(
        json.dumps(manifest), encoding="utf-8"
    )
    stage = reproduce_article.Stage("forward", ("python", "forward.py"), (expected,))

    report = reproduce_article.validate_campaign(
        tmp_path, {"forward": stage}, ("forward",)
    )

    assert report["status"] == "invalid"
    assert report["stages"]["forward"]["status"] == "invalid"
    assert any("missing expected files" in error for error in report["errors"])


def test_validate_campaign_hash_checks_package_and_archive(monkeypatch, tmp_path):
    package_manifest = (
        tmp_path / "article_package" / "provenance" / "article_package_manifest.json"
    )
    archive_root = tmp_path.with_name(f"{tmp_path.name}-gmd-archive")
    archive_manifest = archive_root / "ARCHIVE_MANIFEST.json"
    archive_checksums = archive_root / "CHECKSUMS.sha256"
    for path in (package_manifest, archive_manifest, archive_checksums):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("{}", encoding="utf-8")
    manifest = {
        "schema_version": 1,
        "stages": {
            "package": {"status": "success", "returncode": 0},
            "archive": {"status": "success", "returncode": 0},
        },
    }
    (tmp_path / "campaign_manifest.json").write_text(
        json.dumps(manifest), encoding="utf-8"
    )
    stages = {
        "package": reproduce_article.Stage("package", (), (package_manifest,)),
        "archive": reproduce_article.Stage(
            "archive", (), (archive_manifest, archive_checksums)
        ),
    }
    monkeypatch.setattr(
        build_article_package,
        "validate_package",
        lambda unused: {"artifacts": [{}, {}]},
    )
    monkeypatch.setattr(
        build_reproduction_archive,
        "validate_archive",
        lambda unused: {"files": [{}, {}, {}]},
    )

    report = reproduce_article.validate_campaign(
        tmp_path, stages, ("package", "archive")
    )

    assert report["status"] == "valid"
    assert report["package_artifacts"] == 2
    assert report["archive_files"] == 3
    assert report["stages"]["package"]["checksum_status"] == "valid"
    assert report["stages"]["archive"]["checksum_status"] == "valid"


def test_validate_campaign_reports_checksum_failure(monkeypatch, tmp_path):
    package_manifest = (
        tmp_path / "article_package" / "provenance" / "article_package_manifest.json"
    )
    package_manifest.parent.mkdir(parents=True)
    package_manifest.write_text("{}", encoding="utf-8")
    manifest = {
        "schema_version": 1,
        "stages": {"package": {"status": "success", "returncode": 0}},
    }
    (tmp_path / "campaign_manifest.json").write_text(
        json.dumps(manifest), encoding="utf-8"
    )
    stage = reproduce_article.Stage("package", (), (package_manifest,))

    def fail_validation(unused):
        raise RuntimeError("hash: results.csv")

    monkeypatch.setattr(build_article_package, "validate_package", fail_validation)

    report = reproduce_article.validate_campaign(
        tmp_path, {"package": stage}, ("package",)
    )

    assert report["status"] == "invalid"
    assert report["stages"]["package"]["status"] == "invalid"
    assert report["stages"]["package"]["checksum_status"] == "invalid"
    assert report["errors"] == ["package checksum validation: hash: results.csv"]


def test_archive_validate_only_does_not_require_build_arguments(
    monkeypatch, tmp_path, capsys
):
    monkeypatch.setattr(
        build_reproduction_archive,
        "validate_archive",
        lambda path: {"files": [{"path": str(path)}]},
    )

    assert build_reproduction_archive.main(["--validate-only", str(tmp_path)]) == 0
    assert "Validated 1 archived files" in capsys.readouterr().out


def test_ploemeur_stabilized_cases_have_no_required_historical_outputs():
    assert all(not hasattr(case, "historical") for case in ploemeur_shifted.CASES)


def test_tracerlpm_source_inputs_are_independent_from_campaign_output(monkeypatch):
    monkeypatch.setenv("PYAGES_TRACERLPM_BENCHMARK_ROOT", r"C:\external\campaign")

    assert generate_inputs.SOURCE_REPOSITORY_ROOT == reproduce_article.ROOT
