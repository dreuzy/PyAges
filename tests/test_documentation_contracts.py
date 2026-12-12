# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Cross-check prose contracts that are not exercised by Sphinx."""

import ast
import hashlib
import json
import re
import tomllib
from pathlib import Path

import yaml

from pyages.config.models import MetropolisHastingsCfg

ROOT = Path(__file__).resolve().parents[1]


def _first_python_block(section: str) -> str:
    return section.split("```python", 1)[1].split("```", 1)[0].strip()


def _sha256(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


def test_legacy_compatibility_policy_matches_the_installed_package() -> None:
    """Keep the published warning policy synchronized with package code."""
    policy = (ROOT / "docs/dev/legacy-compatibility.md").read_text(encoding="utf-8")
    dev_index = (ROOT / "docs/dev/index.md").read_text(encoding="utf-8")
    warning_names = {"DeprecationWarning", "FutureWarning"}
    active_warning_references: list[str] = []

    for path in sorted((ROOT / "pyages").rglob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        if any(
            isinstance(node, ast.Name) and node.id in warning_names
            for node in ast.walk(tree)
        ):
            active_warning_references.append(path.relative_to(ROOT).as_posix())

    assert "legacy-compatibility" in dev_index
    assert "no active `DeprecationWarning` or" in policy
    assert not active_warning_references


def test_scientific_documentation_figures_are_current_and_traceable() -> None:
    """Keep explanatory figures tied to reviewed numerical evidence."""
    figure_source = (ROOT / "docs/figures/figure1_overview.md").read_text(
        encoding="utf-8"
    )
    provenance = json.loads(
        (ROOT / "docs/figures/example_figures_provenance.json").read_text(
            encoding="utf-8"
        )
    )

    for label in (
        "Deterministic inversion",
        "Simplex / FUQ",
        "Metropolis-Hastings",
        "target fingerprint",
        "checksums, manifest",
    ):
        assert label in figure_source
    assert "Calibration (Metropolis-Hastings)" not in figure_source

    assert provenance["schema_version"] == 1
    assert len(provenance["figures"]) == 3
    for record in provenance["figures"]:
        figure = ROOT / "docs/figures" / record["documentation_file"]
        generator = ROOT / record["source_generator"]
        assert figure.is_file()
        assert generator.is_file()
        assert _sha256(figure) == record["sha256"]


def test_scientific_overview_matches_finite_measure_and_objective_units() -> None:
    """Prevent compact overview prose from contradicting normative equations."""
    overview = (ROOT / "docs/scientific-overview.md").read_text(encoding="utf-8")
    methods = (ROOT / "docs/scientific-methods.md").read_text(encoding="utf-8")

    assert "\\int_0^{T_{max}}K(t,\\tau)\\,dF_\\theta(\\tau)" in overview
    assert "older probability mass" in overview
    assert "is not renormalized" in overview
    assert "\\int_0^\\infty C_{in}" not in overview
    assert "`invert_lpm()`" in overview
    assert "Simplex/FUQ" in overview
    assert "absolute L1 objective retains the" in methods
    assert "absolute squared-L2 objective retains its square" in methods
    assert "$F$ and all objective values are dimensionless" not in methods


def test_lpm_reference_covers_every_packaged_model_in_both_tables() -> None:
    """Keep the scientific summary and packaged-range table complete."""
    reference = (ROOT / "docs/science/lpm-reference.md").read_text(encoding="utf-8")
    summary, remainder = reference.split("## Mathematical definitions", 1)
    _, ranges = remainder.split("## Packaged calibration ranges", 1)
    ranges, _ = ranges.split("## Parameter conventions that require care", 1)
    pattern = re.compile(r"^\| `([^`]+)` \|", flags=re.MULTILINE)
    packaged = {
        path.name
        for path in (ROOT / "data_core/data_lpm").iterdir()
        if path.is_dir() and (path / "params.yaml").is_file()
    }

    assert set(pattern.findall(summary)) == packaged
    assert set(pattern.findall(ranges)) == packaged


def test_radioactive_tracer_pages_are_in_the_published_documentation_tree() -> None:
    guide = (ROOT / "docs/user-guide/radioactive-tracer-pairs.md").read_text(
        encoding="utf-8"
    )
    user_index = (ROOT / "docs/user-guide/index.md").read_text(encoding="utf-8")
    api_index = (ROOT / "docs/api/index.md").read_text(encoding="utf-8")
    public_api = (ROOT / "docs/reference/public-api.md").read_text(encoding="utf-8")
    release = (ROOT / "docs/dev/releasing.md").read_text(encoding="utf-8")

    assert "radioactive-tracer-pairs" in user_index
    assert "   pyages.tracer\n" in api_index
    assert "pyages.tracer.tracer_from_data" not in api_index
    assert "pyages.tracer.parent_daughter" not in api_index
    assert "pyages.tracer.response_scale" not in api_index
    assert "build_tritium_helium_tracers" in public_api
    assert "uniform_response_scale" in public_api
    assert "currently a Python interface" in guide
    assert "krypton81.scientific_scope" in guide
    assert "/en/latest/user-guide/radioactive-tracer-pairs.html" in release
    assert "/api/generated/pyages.tracer.html" in release
    assert "pyages.tracer.tracer_root" not in release


def test_tracer_status_pages_are_published_and_actionable() -> None:
    catalogue = (ROOT / "docs/user-guide/tracer-catalog.md").read_text(encoding="utf-8")
    procedure = (ROOT / "docs/dev/tracer-qualification.md").read_text(encoding="utf-8")
    user_index = (ROOT / "docs/user-guide/index.md").read_text(encoding="utf-8")
    dev_index = (ROOT / "docs/dev/index.md").read_text(encoding="utf-8")
    data_readme = (ROOT / "data_core/README.md").read_text(encoding="utf-8")

    assert "tracer-catalog" in user_index
    assert "tracer-qualification" in dev_index
    assert "pyages list tracers --all --verbose" in catalogue
    assert "acknowledge_nonqualified=True" in catalogue
    for name in ("SO4", "NO3", "Li"):
        assert f"`{name}`" in catalogue
        assert f"`{name}`" in procedure
        assert f"`{name}`" in data_readme
    assert "qualification" in catalogue
    assert "qualification" in procedure
    assert "qualification" in data_readme
    for superseded_field in (
        "implementation_status",
        "scientific_status",
        "recommended_for_age_inference",
    ):
        assert superseded_field not in catalogue
        assert superseded_field not in procedure
        assert superseded_field not in data_readme
    assert "pyages check tracer NAME" in procedure
    assert "python -m sphinx -W --keep-going" in procedure


def test_radioactive_tracer_guide_runs_its_complete_public_examples() -> None:
    guide = (ROOT / "docs/user-guide/radioactive-tracer-pairs.md").read_text(
        encoding="utf-8"
    )
    blocks = [
        fragment.split("```", 1)[0].strip() for fragment in guide.split("```python")[1:]
    ]
    namespace: dict[str, object] = {}

    # Blocks 1 and 3 construct and convolve the coupled pair. Blocks 5 and 6
    # construct ideal krypton-81 and inspect its interpretation record. Other
    # blocks deliberately continue from caller-owned objects or observations.
    for index in (1, 3, 5, 6):
        exec(blocks[index], namespace)  # noqa: S102 - maintained local examples

    assert namespace["remaining"] == 0.5
    assert len(namespace["modeled"]) == 2
    assert namespace["scope"]["model"] == ("ideal_constant_recharge_radioactive_decay")


def test_article_evidence_roots_are_consolidated() -> None:
    assert not (ROOT / "audit").exists()
    assert not (ROOT / "submission_candidate").exists()
    assert (ROOT / "article/audit/README.md").is_file()
    assert (
        ROOT / "article/archive/submission-candidate-2026-08-26/README.md"
    ).is_file()

    repository_readme = (ROOT / "README.md").read_text(encoding="utf-8")
    article_readme = (ROOT / "article/README.md").read_text(encoding="utf-8")
    assert "editorial audits, and dated archives" in repository_readme
    assert "article/audit/" in article_readme
    assert "article/archive/" in article_readme


def test_lpm_extension_examples_include_the_continuous_convolution_contract() -> None:
    document = (ROOT / "docs/user-guide/adding-lpm.md").read_text(encoding="utf-8")
    manual_example = document.split("### Step 1: Create the Python Class", 1)[1].split(
        "### Step 2: Create the Parameter File", 1
    )[0]
    lognormal_example = document.split("### Python Class", 1)[1].split(
        "### Parameter File", 1
    )[0]

    assert "pyages/lpm/models/<name>.py" in document
    assert "def cdf_and_partial_first_moment" in manual_example
    assert "def cdf_and_partial_first_moment" in lognormal_example
    assert "np.trapezoid" in document
    assert "np.trapz" not in document
    compile(_first_python_block(manual_example), "adding-lpm:manual", "exec")
    compile(_first_python_block(lognormal_example), "adding-lpm:lognormal", "exec")


def test_extension_and_testing_guides_are_published_and_actionable() -> None:
    """Keep LPM, tracer, test, and Read the Docs guidance connected."""
    user_index = (ROOT / "docs/user-guide/index.md").read_text(encoding="utf-8")
    extension = (ROOT / "docs/user-guide/extending.md").read_text(encoding="utf-8")
    lpm = (ROOT / "docs/user-guide/adding-lpm.md").read_text(encoding="utf-8")
    tracer = (ROOT / "docs/user-guide/adding-tracer.md").read_text(encoding="utf-8")
    testing = (ROOT / "docs/dev/testing.md").read_text(encoding="utf-8")
    read_the_docs = (ROOT / ".readthedocs.yaml").read_text(encoding="utf-8")
    docs_home = (ROOT / "docs/index.md").read_text(encoding="utf-8")

    assert user_index.index("extending") < user_index.index("adding-lpm")
    assert "pyages new lpm my_model --base scipy" in extension
    assert "pyages new tracer my_tracer --layout plugin" in extension
    assert "pyages check lpm my_model" in extension
    assert "pyages check tracer my_tracer" in extension
    assert "not proof" in extension
    assert "pyages check lpm weibull" in lpm
    assert "tests/lpm/test_extended_distribution_families.py" in lpm
    assert "pyages check tracer mytracer" in tracer
    assert "tests/tracer/test_tracer_checks.py" in tracer
    assert "## Extension test recipes" in testing
    assert "tests/examples/test_extended_lpm_families.py" in testing
    assert "fail_on_warning: true" in read_the_docs
    assert "## Capabilities included in PyAges 1.1.0rc3" in docs_home
    assert "examples/extended-lpm-families" in docs_home
    assert "examples/mixture-recovery" in docs_home
    assert "user-guide/radioactive-tracer-pairs" in docs_home
    assert "user-guide/extending" in docs_home


def test_tracer_user_guides_use_the_single_public_facade() -> None:
    """Prevent implementation-module imports from becoming user guidance."""
    guide_paths = (
        ROOT / "docs/user-guide/adding-lpm.md",
        ROOT / "docs/user-guide/adding-tracer.md",
        ROOT / "docs/user-guide/convolution.md",
        ROOT / "docs/user-guide/external-tracers.md",
        ROOT / "docs/user-guide/radioactive-tracer-pairs.md",
    )
    guides = "\n".join(path.read_text(encoding="utf-8") for path in guide_paths)

    assert "from pyages.tracer import" in guides
    assert "pyages.tracer.tracer_from_data" not in guides
    assert "pyages.tracer.parent_daughter" not in guides
    assert "pyages.tracer.response_scale" not in guides
    assert "pyages.tracer.tracer_root" not in guides


def test_external_lpm_guides_are_navigable_and_task_oriented() -> None:
    """Keep the quickstart, reference, example, and user-guide index connected."""
    index = (ROOT / "docs/user-guide/index.md").read_text(encoding="utf-8")
    quickstart = (ROOT / "docs/user-guide/external-lpm-quickstart.md").read_text(
        encoding="utf-8"
    )
    reference = (ROOT / "docs/user-guide/external-lpm-models.md").read_text(
        encoding="utf-8"
    )
    parameter_reference = (ROOT / "docs/user-guide/adding-lpm.md").read_text(
        encoding="utf-8"
    )
    example_readmes = tuple(
        (ROOT / relative_path).read_text(encoding="utf-8")
        for relative_path in (
            "examples/templates/external_lpm_plugin/README.md",
            "examples/templates/external_lpm_plugin_scipy/README.md",
        )
    )

    assert index.index("external-lpm-quickstart") < index.index("external-lpm-models")
    assert "pyages new lpm my_model --layout plugin" in quickstart
    assert "pyages check lpm my_model" in quickstart
    assert "scientifically appropriate" in quickstart
    assert "Mental model: an installed catalogue entry" in reference
    assert "Parameter-directory precedence" in reference
    assert "actual temporary installations" in reference
    assert "Compare the two maintained examples" in quickstart
    assert "external_lpm_plugin_scipy" in quickstart
    assert "`min_inclusive: false` means `value > min`" in quickstart
    assert "external-lpm-integration-checking" in quickstart
    assert "(lpm-parameter-file-reference)=" in parameter_reference
    assert "Mathematical domain and calibration range" in parameter_reference
    for example in example_readmes:
        assert "## Read the files in this order" in example
        assert "Ce répertoire" not in example
    scipy_example = example_readmes[1]
    assert "## Understand the model step by step" in scipy_example
    assert "## Read `params.yaml`" in scipy_example
    assert "## Understand the tests" in scipy_example


def test_external_lpm_examples_publish_complete_compatible_metadata() -> None:
    """Keep both maintained plugin packages installable with the public LPM API."""
    for relative_path in (
        "examples/templates/external_lpm_plugin/pyproject.toml",
        "examples/templates/external_lpm_plugin_scipy/pyproject.toml",
    ):
        pyproject_path = ROOT / relative_path
        pyproject = tomllib.loads(pyproject_path.read_text(encoding="utf-8"))
        project = pyproject["project"]

        assert "pyages>=1.0.2,<2" in project["dependencies"]
        assert project["readme"] == "README.md"
        assert project["license"] == "CECILL-2.1"
        assert project["authors"]
        assert set(project["urls"]) == {"Documentation", "Source"}
        assert pyproject["project"]["entry-points"]["pyages.lpms"]


def test_readmes_describe_configurable_temporal_result_layout() -> None:
    for relative_path in ("README.md", "scripts/README.md"):
        document = (ROOT / relative_path).read_text(encoding="utf-8")
        assert "<study_name>" in document
        assert "Metropolis_Hastings/" in document
        assert "<results_root>/ploemeur_temporal" not in document

    scripts_readme = (ROOT / "scripts/README.md").read_text(encoding="utf-8")
    assert scripts_readme.count("schema_version: 3") >= 2
    assert "\ndataset:" not in scripts_readme
    assert "\nlpm_models:" not in scripts_readme
    assert "model_name:" not in scripts_readme


def test_site_studies_are_discoverable_without_becoming_packaged_api() -> None:
    """Keep the online index, local guides, and wheel boundary aligned."""
    index = (ROOT / "docs/index.md").read_text(encoding="utf-8")
    running = (ROOT / "docs/user-guide/running-examples.md").read_text(encoding="utf-8")
    studies = (ROOT / "docs/studies/index.md").read_text(encoding="utf-8")
    ploemeur = (ROOT / "docs/studies/ploemeur.md").read_text(encoding="utf-8")
    cfc_campaign = (ROOT / "docs/studies/ploemeur-hyp-26-0172.md").read_text(
        encoding="utf-8"
    )
    local = (ROOT / "sites/ploemeur/README.md").read_text(encoding="utf-8")

    assert "studies/index" in index
    assert "not copied into the installed" in running
    assert "not installed in the PyAges" in studies
    assert "ploemeur-hyp-26-0172" in studies
    assert "sites/ploemeur/studies/HYP-26-0172/README.md" in ploemeur
    assert "run_article_compat" in cfc_campaign
    assert "results/HYP-26-0172/article_compat" in cfc_campaign
    assert "2/S" in cfc_campaign
    assert "not installed with the `pyages` wheel" in local


def test_hydrologist_routes_explain_examples_and_cite_external_sources() -> None:
    """Keep the public guide interpretive, referenced, and free of audit clutter."""
    home = (ROOT / "docs/index.md").read_text(encoding="utf-8")
    running = (ROOT / "docs/user-guide/running-examples.md").read_text(encoding="utf-8")
    literature = (ROOT / "docs/reference/scientific-literature.md").read_text(
        encoding="utf-8"
    )
    reference_index = (ROOT / "docs/reference/index.md").read_text(encoding="utf-8")
    reports = (ROOT / "docs/reports/index.md").read_text(encoding="utf-8")
    archive = (ROOT / "docs/archive/index.md").read_text(encoding="utf-8")
    contextual_pages = "\n".join(
        (ROOT / relative_path).read_text(encoding="utf-8")
        for relative_path in (
            "docs/scientific-overview.md",
            "docs/science/forward-model.md",
            "docs/science/lpm-reference.md",
            "docs/science/case-studies.md",
        )
    )

    for heading in (
        "## Which example should I use?",
        "### Meaning of the configuration parameters",
        "### Meaning of the temporal parameters",
        "## Example 4: Albuquerque (a useful negative result)",
    ):
        assert heading in running
    for field in (
        "`data.missing_error_rel`",
        "`lpm.models`",
        "`workflow.mode`",
        "`posterior_draw_count`",
        "`burn_in`",
        "`thinning`",
        "`prior_option`",
    ):
        assert field in running

    for doi in (
        "10.1007/978-1-4615-4557-6",
        "10.1016/0022-1694(82)90147-0",
        "10.3133/tm4F3",
        "10.1007/s10040-011-0810-6",
        "10.1002/2013WR014012",
        "10.1214/20-BA1221",
    ):
        assert doi in literature
    assert "scientific-literature" in reference_index
    assert contextual_pages.count("reference/scientific-literature") >= 3

    assert "reports/index" not in home
    assert "archive/index" not in home
    assert reports.startswith(":orphan:")
    assert archive.startswith(":orphan:")
    assert ":hidden:" in reports
    assert ":hidden:" in archive


def test_reproduction_docs_distinguish_historical_and_fresh_evidence() -> None:
    guide = (ROOT / "docs/science/reproducibility.md").read_text(encoding="utf-8")
    report = (
        ROOT / "docs/reports/reproduction_campaign_status_2026-08-27.md"
    ).read_text(encoding="utf-8")

    assert "## Two evidence layers" in guide
    assert "scripts.article.reproduce_article validate" in guide
    assert "optional historical" in guide
    assert "**0/6**" in report
    assert "**9/9**" in report
    assert "270/270" in report
    assert "holten_prior_dirichlet1" in report

    forward = (ROOT / "docs/reports/forward_qualification_2026-08-27.md").read_text(
        encoding="utf-8"
    )
    assert "0,05 %" in forward
    assert "2\\times10^{-5}" in forward
    assert "270/270 cas passent" in forward


def test_active_forward_docs_state_the_historical_metric_without_a_floor() -> None:
    document = (ROOT / "article/s3_forward_verification/README.md").read_text(
        encoding="utf-8"
    )

    assert "abs(PyAges - reference) / abs(reference)" in document
    assert "stored `NaN` when it was zero" in document
    assert "did not apply a `1e-14` denominator floor" in document
    assert "checksum-protected historical report" in document


def test_workflow_output_reference_covers_stable_artifacts_and_manifest() -> None:
    document = (ROOT / "docs/reference/outputs.md").read_text(encoding="utf-8")

    required_artifacts = {
        "concentrations.txt",
        "parameters_calibration.txt",
        "results_calibration.txt",
        "lpm_dist_calibrated.txt",
        "lpm_histo_calibrated_<parameter>.txt",
        "lpm_stats_calibrated.txt",
        "objective_function_grid.txt",
        "concentrations_all_models.txt",
        "distributions.txt",
        "distributions_stats.txt",
        "result_manifest.json",
    }
    assert all(name in document for name in required_artifacts)
    assert "schema 2" in document
    assert "artifacts_sha256" in document
    assert "`complete` after success" in document
    assert "`failed` after rejection" in document


def test_configuration_reference_states_exact_common_mh_constraints() -> None:
    document = (ROOT / "docs/user-guide/configuration.md").read_text(encoding="utf-8")

    assert "complete schedule required to retain at least one draw" in document
    assert "Fraction in `[0, 1)`" in document
    assert "Relative error in `(0, 1)`" in document
    assert "iteration > burn_in * nsteps" in document
    assert "unknown section or field" in document
    assert "exact bounded quantile" in document
    assert "perform rejection sampling or consume `max_attempts`" in document
    assert "must say `prior_option: true`" in document
    assert "no longer injected silently" in document


def test_2_0_quickstart_and_strict_configuration_are_self_contained() -> None:
    tutorial = (ROOT / "docs/user-guide/tutorial.md").read_text(encoding="utf-8")
    configuration = (ROOT / "docs/user-guide/configuration.md").read_text(
        encoding="utf-8"
    )
    cli = (ROOT / "docs/user-guide/cli-flags.md").read_text(encoding="utf-8")

    assert "pyages new config quickstart" in tutorial
    assert "examples/templates" not in tutorial
    assert "schema_version: 3" in configuration
    assert "there is no implicit conversion" in configuration
    assert "Older layouts and unknown fields are rejected" in " ".join(cli.split())
    assert "not scientific" in cli
    assert "qualification evidence" in cli


def test_2_0_reference_exposes_only_canonical_apis() -> None:
    public_api = (ROOT / "docs/reference/public-api.md").read_text(encoding="utf-8")
    reference_index = (ROOT / "docs/reference/index.md").read_text(encoding="utf-8")

    assert "migration-2-0" not in reference_index
    assert "Older field spellings are rejected" in public_api
    assert "SingleDateConfig" in public_api
    assert "TemporalConfig" in public_api
    assert "calibration_range" in public_api


def test_natural_notebooks_use_only_canonical_public_apis() -> None:
    notebook_paths = (
        ROOT / "examples/natural/albuquerque/exemple_albuquerque.ipynb",
        ROOT / "examples/natural/ploemeur/exemple_ploemeur.ipynb",
        ROOT / "examples/natural/ploemeur_temporal/exemple_ploemeur_temporal.ipynb",
    )
    removed_api_markers = (
        "pyages.concentrations.concentrations",
        "pyages.concentrations.chronicles",
        "pyages.concentrations.utils",
        "pyages.calibration.utils",
        "pyages.calibration.methods.metropolis_hastings",
        "pyages.calibration.methods.prior",
        "pyages.calibration.methods.trajectory",
        "pyages.calibration.mh_proposals",
        "pyages.calibration.ig_parameterization",
        "concentrations_time",
        "pyages.observations.loader",
        "dataframe_load=",
        "file_load=",
        ".cv",
        ".names(",
        ".names_dates(",
        ".tracer_names(",
        "error_affect_from_",
        "cdata=",
        "nmodels=resolution",
        "nmodels=objective_nmodels",
        "objfunc=",
        "reachconc=",
        "display_concentration_times",
        ".proposal_step",
        "params.dataset",
        "params.lpm.model_name",
        "params.lpm.data_directory",
        '["calibration_metropolis_hastings"]',
        '["calibration_simplex"]',
        "run.calibration_metropolis_hastings",
        "run.calibration_simplex",
    )

    for notebook_path in notebook_paths:
        notebook = notebook_path.read_text(encoding="utf-8")
        payload = json.loads(notebook)
        notebook_source = "\n".join(
            "".join(cell.get("source", ())) for cell in payload.get("cells", ())
        )
        assert "from pyages.concentrations import Concentrations" in notebook
        assert all(marker not in notebook_source for marker in removed_api_markers)


def test_contributor_extension_contract_is_navigable_and_compilable() -> None:
    document = (ROOT / "docs/dev/extending-calibration-workflows.md").read_text(
        encoding="utf-8"
    )
    dev_index = (ROOT / "docs/dev/index.md").read_text(encoding="utf-8")

    assert "extending-calibration-workflows" in dev_index
    assert "code-tour" in dev_index
    assert (ROOT / "docs/dev/code-tour.md").is_file()
    assert "write_result_manifest" in document
    assert "**last**" in document
    compile(_first_python_block(document), "extending-calibration-workflows", "exec")


def test_developer_architecture_is_visual_and_preserves_detailed_routes() -> None:
    """Keep code orientation visual without hiding the retained technical record."""
    dev_index = (ROOT / "docs/dev/index.md").read_text(encoding="utf-8")
    code_tour = (ROOT / "docs/dev/code-tour.md").read_text(encoding="utf-8")
    architecture = (ROOT / "docs/architecture.md").read_text(encoding="utf-8")
    versioning = (ROOT / "docs/dev/versioning-citation.md").read_text(encoding="utf-8")

    for route in (
        "{doc}`../architecture`",
        "{doc}`../reference/public-api`",
        "{doc}`../api/index`",
        "{doc}`../reports/index`",
        "{doc}`../archive/index`",
    ):
        assert route in dev_index
    assert "(developer-run-sequence)=" in code_tour
    assert "sequenceDiagram" in code_tour
    assert "run_calibration_methods(request)" in code_tour
    assert "write manifest last" in code_tour
    assert "Package dependency diagram" in architecture
    assert "Runtime diagram" in architecture
    assert "Exhaustive UML class diagrams are intentionally omitted" in architecture
    assert "current, not-yet-tagged release-candidate identity" in versioning
    assert "``1.1.0rc3``" in versioning
    assert "``1.1.0rc2`` tag is already published" in versioning
    assert "former ``2.0.0`` development label was an error" in versioning
    assert "fresh ``1.0.2`` campaign" in versioning


def test_developer_onboarding_is_navigable_and_environment_safe() -> None:
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    contributing = (ROOT / "CONTRIBUTING.md").read_text(encoding="utf-8")
    dev_index = (ROOT / "docs/dev/index.md").read_text(encoding="utf-8")
    quickstart = (ROOT / "docs/dev/getting-started.md").read_text(encoding="utf-8")
    dependencies = (ROOT / "docs/dev/dependencies.md").read_text(encoding="utf-8")
    ide = (ROOT / "docs/dev/ide.md").read_text(encoding="utf-8")

    assert "docs/dev/getting-started.md" in readme
    assert "CONTRIBUTING.md" in readme
    assert "git clone https://github.com/dreuzy/PyAges.git pyages" in contributing
    assert ".[dev]" in contributing
    assert "check_dev quick" in contributing
    assert "check_dev full" in contributing
    assert "install/bootstrap-constraints.txt" in contributing
    assert dev_index.index("getting-started") < dev_index.index("code-tour")
    assert dev_index.index("getting-started") < dev_index.index("dependencies")
    assert dev_index.index("dependencies") < dev_index.index("code-tour")
    assert "Activate.ps1" in quickstart
    assert "source .venv/bin/activate" in quickstart
    assert "successful `import pyages`" in quickstart
    assert "install/bootstrap-constraints.txt" in quickstart
    assert "Compatible is not the same as qualified" in dependencies
    assert "A constraints file is not a complete lock file" in dependencies
    assert "--require-qualified-versions" in dependencies
    assert ".venv/Scripts/python.exe" in ide
    assert "source roots that do not exist" in ide


def test_maintainership_exposes_the_solo_continuity_gate() -> None:
    guide = (ROOT / "docs/dev/maintainership.md").read_text(encoding="utf-8")
    dev_index = (ROOT / "docs/dev/index.md").read_text(encoding="utf-8")
    release = (ROOT / "docs/dev/releasing.md").read_text(encoding="utf-8")

    assert "maintainership" in dev_index
    assert "single-maintainer continuity review" in guide
    assert "fresh clone" in guide
    assert "A solo maintainer may perform this review" in release
    assert "not a release prerequisite" in release


def test_pretag_candidate_and_second_computer_gate_are_explicit() -> None:
    release = (ROOT / "docs/dev/releasing.md").read_text(encoding="utf-8")
    dependencies = (ROOT / "docs/dev/dependencies.md").read_text(encoding="utf-8")
    ci = (ROOT / "docs/dev/ci.md").read_text(encoding="utf-8")

    for token in (
        "pretag-candidate",
        "candidate_id",
        "target_release",
        "check_dev portability",
        "second computer",
    ):
        assert token in release
    assert "pip freeze --all" in dependencies
    assert "pip list --format=json" in dependencies
    assert "release/**" in ci
    assert "both `CI gate` and `Release candidate gate`" in ci


def test_multichain_contributor_example_uses_the_canonical_dataclass_api() -> None:
    document = (ROOT / "docs/user-guide/multichain-mh.md").read_text(encoding="utf-8")
    section = document.split("(multichain-mh-python-contributor-interface)=", 1)[
        1
    ].split("## Interpret qualification and failure", 1)[0]
    example = _first_python_block(section)

    assert "from pyages.calibration.methods.mh import" in example
    assert "proposal_multiplier=None" in example
    assert 'proposal_multiplier="auto"' not in example
    assert ").prepare()" in example
    assert "record: MHRunRecord" in example
    assert "record.pooled_samples()" in example
    tree = ast.parse(example, filename="multichain-mh:contributor-interface")
    guards = [node for node in tree.body if isinstance(node, ast.If)]
    assert len(guards) == 1
    guard = guards[0]
    assert ast.unparse(guard.test) == "record.qualification_status == 'qualified'"
    assert any(
        isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and node.func.attr == "pooled_samples"
        for statement in guard.body
        for node in ast.walk(statement)
    )
    assert not any(
        isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and node.func.attr == "pooled_samples"
        for statement in guard.orelse
        for node in ast.walk(statement)
    )
    assert any(
        isinstance(node, ast.Attribute) and node.attr == "diagnostics"
        for statement in guard.orelse
        for node in ast.walk(statement)
    )


def test_multichain_failure_recovery_drill_preserves_the_evidence_contract() -> None:
    document = (ROOT / "docs/user-guide/multichain-mh.md").read_text(encoding="utf-8")
    section = document.split("(multichain-mh-failure-recovery-drill)=", 1)[1].split(
        "## Inspect chains and traces", 1
    )[0]
    python_blocks = [
        fragment.split("```", 1)[0].strip()
        for fragment in section.split("```python")[1:]
    ]

    assert len(python_blocks) == 3
    for index, block in enumerate(python_blocks, start=1):
        compile(block, f"multichain-mh:failure-recovery:{index}", "exec")

    assert "lpm_recovery_single_date_multichain.yaml" in python_blocks[0]
    assert "1.0000000000000002" in python_blocks[0]
    assert 'reviewed_gate["require_convergence"] is True' in python_blocks[0]
    assert 'manifest["status"] == "failed"' in python_blocks[1]
    assert 'manifest["failure"]["type"] == "MHConvergenceError"' in python_blocks[1]
    assert "copytree(evidence, archive)" in python_blocks[1]
    assert 'manifest["status"] == "complete"' in python_blocks[2]
    assert 'assert "failure" not in manifest' in python_blocks[2]
    assert "require_convergence: false" in section
    assert "would not repair the failed qualification" in section


def test_mcmc_strategy_guide_keeps_the_fallback_example_executable() -> None:
    """Keep the documented decision, installation, and test route synchronized."""
    guide = (ROOT / "docs/user-guide/mcmc-strategies.md").read_text(encoding="utf-8")
    user_index = (ROOT / "docs/user-guide/index.md").read_text(encoding="utf-8")
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    constraints = (ROOT / "install/constraints.txt").read_text(encoding="utf-8")
    yaml_block = guide.split("(mcmc-tempered-fallback-example)=", 1)[1]
    yaml_block = yaml_block.split("```yaml", 1)[1].split("```", 1)[0]
    payload = yaml.safe_load(yaml_block)
    config = MetropolisHastingsCfg.model_validate(
        payload["calibration"]["metropolis_hastings"]
    )

    assert "mcmc-strategies" in user_index
    assert config.proposal_tuning.enabled is True
    assert config.diagnostics.require_convergence is True
    assert config.tempered_fallback.enabled is True
    assert config.tempered_fallback.max_temperature == 100.0
    assert project["project"]["optional-dependencies"]["tempering"] == [
        "pypesto>=0.8,<0.9"
    ]
    assert "pypesto==0.8.0" in constraints
    for relative_path in (
        "tests/workflows/test_runtime_mh.py",
        "tests/calibration/test_mh_tempered.py",
    ):
        assert (ROOT / relative_path).is_file()
        assert relative_path in guide
    assert "ordinary_mh_failed/" in guide
    assert "swap_acceptance_rate_by_edge_json" in guide
    assert "round_trips_by_replica_json" in guide
    assert "not additional automatic qualification gates" in guide
    assert "PyAges currently performs at most one automatic fallback attempt" in guide


def test_calibration_guide_covers_operational_and_scientific_gates() -> None:
    document = (ROOT / "docs/user-guide/calibration.md").read_text(encoding="utf-8")
    user_index = (ROOT / "docs/user-guide/index.md").read_text(encoding="utf-8")

    assert "calibration" in user_index
    assert "retained_sample_count" in document
    assert "result_manifest.json" in document
    assert "split-$\\hat R$" in document
    assert "`CalibrationProblem`, `ObjectiveSpec`, `invert_lpm()`" in document
    assert "only residual scoring changes" in document


def test_fixed_parameter_calibration_is_visible_from_entry_points() -> None:
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    examples = (ROOT / "examples/README.md").read_text(encoding="utf-8")
    calibration = (ROOT / "docs/user-guide/calibration.md").read_text(encoding="utf-8")
    configuration = (ROOT / "docs/user-guide/configuration.md").read_text(
        encoding="utf-8"
    )
    outputs = (ROOT / "docs/reference/outputs.md").read_text(encoding="utf-8")
    code_tour = (ROOT / "docs/dev/code-tour.md").read_text(encoding="utf-8")
    command = "pyages run examples/natural/ploemeur/exemple_ploemeur_fixed_shift.yaml"

    assert "## Fixed-parameter calibration" in readme
    assert command in readme
    assert "calibration.fixed_parameters" in examples
    assert "## Fit only selected parameters" in calibration
    assert command in configuration
    assert "fixed_parameter_<name>" in configuration
    assert "free model parameters" in outputs
    assert "LpmBase.configure_fixed_parameters()" in code_tour


def test_temporal_documentation_describes_shared_calibration_execution() -> None:
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    cli = (ROOT / "docs/user-guide/cli-flags.md").read_text(encoding="utf-8")
    configuration = (ROOT / "docs/user-guide/configuration.md").read_text(
        encoding="utf-8"
    )
    outputs = (ROOT / "docs/reference/outputs.md").read_text(encoding="utf-8")
    code_tour = (ROOT / "docs/dev/code-tour.md").read_text(encoding="utf-8")
    extending = (ROOT / "docs/dev/extending-calibration-workflows.md").read_text(
        encoding="utf-8"
    )

    combined = "\n".join((readme, cli, configuration, outputs, code_tour, extending))
    assert "Temporal calibration launcher" in readme
    assert "deterministic inversion" in combined
    assert "Simplex/FUQ" in combined
    assert "ResultLayout" in combined
    assert "run_calibration_methods()" in combined
    assert "Workflow execution vocabulary" in code_tour
    assert "common method dispatcher" not in combined
    assert "temporal/reporting.py" in code_tour
    assert "historical MH calibration tables remain" in readme
    assert "directly in `<case>/<lpm>/`" in outputs
    assert "temporal inference remains MH" not in combined
    assert "canonical multi-date MH workflow" not in combined
    assert "Temporal MH launcher" not in combined


def test_architecture_explains_remaining_inheritance_and_workflow_roles() -> None:
    architecture = (ROOT / "docs/architecture.md").read_text(encoding="utf-8")
    code_tour = (ROOT / "docs/dev/code-tour.md").read_text(encoding="utf-8")

    assert "### Inheritance policy" in architecture
    for contract in ("BaseConfigModel", "LpmBase", "Protocol", "FrozenMapping"):
        assert contract in architecture
    for role in (
        "**runner**",
        "**workflow calibration adapter**",
        "**`run_calibration_methods()`**",
        "**`ResultLayout`**",
        "**reporting**",
    ):
        assert role in code_tour


def test_deterministic_inversion_is_navigable_for_contributors() -> None:
    code_tour = (ROOT / "docs/dev/code-tour.md").read_text(encoding="utf-8")
    architecture = (ROOT / "docs/architecture.md").read_text(encoding="utf-8")
    inventory = (ROOT / "docs/dev/test-inventory.md").read_text(encoding="utf-8")

    for document in (code_tour, architecture):
        assert "ObjectiveSpec" in document
        assert "invert_lpm" in document
        assert "deterministic" in document.lower()
    assert "`tests/calibration/test_inversion.py`" in inventory
    assert "`tests/calibration/test_objective_metrics.py`" in inventory


def test_generic_multichain_archive_is_documented_outside_article_tooling() -> None:
    release = (ROOT / "docs/dev/releasing.md").read_text(encoding="utf-8")
    scripts = (ROOT / "scripts/README.md").read_text(encoding="utf-8")

    for document in (release, scripts):
        assert "scripts.qualification.build_multichain_archive" in document
        assert "scripts.qualification.build_ci_multichain_archive" in document
        assert "--mode draft" in document
        assert "--mode publishable" in document
        assert "--expected-tag" in document
        assert "CHECKSUMS.sha256" in document
    assert "independently of the historical article/tag-1.0" in release
    assert "output path must be outside the source repository" in release
    assert "not an origin signature" in release
    assert "exactly one wheel plus one sdist" in scripts
