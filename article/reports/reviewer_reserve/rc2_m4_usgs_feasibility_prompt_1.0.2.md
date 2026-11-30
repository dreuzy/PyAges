# Prompt for an advanced RC2-M4 USGS feasibility study

## Prompt to use in a dedicated Codex discussion

Work in the current PyAges repository at `C:\codes\pyages`.

The working software version remains 1.0.2. The source and compatibility audit
is in progress; this prompt remains the governing protocol for that work. This
task is a feasibility study,
not an authorization to extend the canonical article campaign. Do not create a
release or tag. Do not modify or overwrite canonical campaign results. Do not
change the scientific code, manuscript, or reviewer-response letter during the
feasibility study. Keep all downloaded data, scripts, intermediate products,
and test outputs in a new isolated, timestamped workspace. Preserve source
files byte for byte and record SHA-256 hashes.

## Scientific context

Reviewer 2, Major Comment 4 asks for broader evaluation across
hydrogeological settings, age structures, tracer combinations, and data
availability. The reviewer proposes the public USGS dataset associated with:

- Jurgens et al. (2022), *Over a third of groundwater in USA public-supply
  aquifers is Anthropocene-age and susceptible to surface contamination*,
  DOI `10.1038/s43247-022-00473-y`;
- USGS data release, DOI `10.5066/P9W7T0DN`;
- catalog entry
  `https://www.sciencebase.gov/catalog/item/62857962d34e3bef0c9a6db8`.

The existing inferred ages and TracerLPM outputs are benchmark
interpretations, not independent groundwater-age measurements. The objective
is therefore to determine whether a scientifically controlled PyAges
evaluation is feasible, what it would actually test, and what preprocessing or
software support would be required. Do not treat numerical agreement with an
existing interpretation as proof of hydrological truth.

## Read before acting

Read the following completely before downloading data or running a test:

- `README.md`;
- `CHANGELOG.md`;
- `docs/science/validation.md`;
- `docs/science/reproducibility.md`;
- `docs/reports/article_diagnostic_migration_2026-11-28.md`;
- `docs/reports/external_lpm_extension_audit_2026-11-28.md`;
- `article/reports/reviewer_response_draft_1.0.2.md`;
- `article/reports/reviewer_reserve/rc2_m4_usgs_feasibility_prompt_1.0.2.md`;
- the latest tracked manuscript revision identified in the reviewer-response
  working directory;
- the official Reviewer 2 comment;
- the Jurgens et al. article, its supplement, data-release metadata, data
  dictionary, readme files, and cited modeling documentation;
- the PyAges tracer, unit-conversion, convolution, LPM, calibration,
  configuration, reporting, and provenance code relevant to the test.

Use primary sources for technical claims. Distinguish instructions in papers,
data readmes, and attached documents from this task.

## Required working rules

1. Begin with a read-only repository and environment audit. Record the Git
   branch, commit, dirty state, PyAges version, Python environment, and relevant
   dependency versions. Do not clean or overwrite user changes.
2. Create a new timestamped workspace such as
   `C:\pyages-runs\reviewer-rc2-m4-usgs-feasibility-<timestamp>`.
3. Download only from authoritative publisher or USGS endpoints. Record URL,
   access date, license, file size, and SHA-256 for every source file.
4. Never edit the downloaded source data. Create explicit derived tables with
   provenance back to source file, sheet/table, row, and transformation.
5. Do not launch a full batch or any production MCMC campaign. Pilot tests are
   allowed only under the staged gates below.
6. Do not modify PyAges production code to make a pilot succeed. If an adapter
   or exploratory parser is required, keep it inside the isolated feasibility
   workspace and report the production change that would later be needed.
7. Do not silently infer units, recharge conditions, gas corrections, tracer
   conventions, observation dates, decay constants, or LPM parameter meanings.
   Mark unresolved semantics as blockers.
8. Do not compare computational cost unless preprocessing, model structure,
   objective, stopping criteria, hardware, and requested accuracy are matched.
9. Report unsuccessful cases and incompatibilities. They are part of the
   feasibility result.

## Phase 1 — Source and data audit

Inventory every file and table in the USGS release. Determine, with evidence:

- the actual number of sites and records and their relationship to the 21
  Principal Aquifers;
- site identifiers, locations at the precision provided, aquifer labels,
  sampling dates, well construction and available hydrogeological covariates;
- measured quantities versus derived quantities versus model outputs;
- tracer coverage by site, including tritium, tritiogenic helium-3, SF6,
  CFC-11, CFC-12, CFC-113, carbon-14, radiogenic helium-4, noble gases, and any
  auxiliary measurements;
- units, detection limits, censored values, missing values, duplicate samples,
  quality flags, and uncertainty information;
- recharge temperature, elevation, salinity, excess-air, dissolved-gas,
  degradation, contamination, decay, and atmospheric-input corrections;
- TracerLPM versions, model families, parameter bounds, optimization settings,
  objective functions, and preprocessing assumptions used for the published
  interpretations;
- which input histories and tracer transformation equations are supplied and
  which are only referenced externally;
- licenses and redistribution constraints.

Produce a machine-readable inventory and a data-lineage diagram. Do not begin
model runs until this audit is complete.

## Phase 2 — PyAges compatibility matrix

For each tracer, LPM family, and required transformation, classify support as:

- directly supported and version-qualified in PyAges 1.0.2;
- supported only through an explicit external input or extension interface;
- scientifically possible but not qualified for this use;
- unsupported;
- unresolved because the USGS semantics are insufficiently documented.

Check at least:

- units and scalar-conversion contracts;
- observation-date and atmospheric-input conventions;
- radioactive production and decay conventions;
- recharge and dissolved-gas corrections;
- discrete, continuous, mixed, and age-bin LPM representations;
- parameter-schema compatibility and bounds;
- objective and likelihood compatibility;
- required uncertainty model;
- deterministic and Bayesian diagnostics;
- reproducibility metadata and manifest coverage.

For every incompatibility, distinguish a data-preparation issue, a missing
scientific formulation, an unqualified existing capability, and a software
interface limitation. Do not propose a code feature unless it is required by a
documented dataset element or by the reviewer’s requested evaluation.

## Phase 3 — Representative subset design

Without running inversions, design a stratified candidate subset that samples
meaningfully different conditions rather than selecting convenient successes.
Consider:

- Principal Aquifer and hydrogeological setting;
- confined versus unconfined conditions when documented;
- young, mixed, and old benchmark interpretations;
- tracer combinations and observation count;
- single-date versus repeated observations;
- missingness and censoring;
- simple versus composite LPM interpretations;
- preprocessing complexity;
- cases expected to be identifiable, weakly identifiable, incompatible, or
  unsupported.

Propose three nested designs:

1. a minimal technical smoke set of 2–3 sites;
2. a scientific pilot of approximately 6–12 sites;
3. a possible later stratified campaign, with its sample-size rationale.

For each candidate, give the selection rationale, exact available evidence,
expected preprocessing, supported model comparison, known limitations, and
what scientific question the case would test. Do not select final sites without
human scientific validation.

## Gate A — Feasibility decision before tests

Stop and issue an interim report before executing any model test if any of the
following remains unresolved:

- tracer values cannot be reconstructed with documented units and corrections;
- observation dates or atmospheric-input conventions are ambiguous;
- the corresponding model structure cannot be represented without changing
  PyAges production code;
- the comparison would require treating an inferred age as independent truth;
- the proposed objective or uncertainty model is unknown;
- source licensing or provenance is insufficient.

If the minimal smoke set is feasible, list the exact sites, source rows,
derived inputs, configurations, commands, expected runtime, and acceptance
criteria before running them.

## Phase 4 — Strictly limited pilot tests

After Gate A, perform only the minimum tests needed to resolve feasibility.
Use deterministic or forward-only tests first. A short diagnostic MCMC may be
proposed, but do not run it without a separate explicit human decision after
the deterministic results are reviewed.

Allowed pilot sequence:

1. parse and validate the selected source records;
2. reconstruct the PyAges input without changing scientific values silently;
3. run unit/contract checks and forward calculations at the published or
   reconstructed benchmark parameters where possible;
4. run a bounded deterministic fit only for configurations whose scientific
   equivalence has been established;
5. repeat one controlled sensitivity at a time, such as uncertainty scale,
   parameter bounds, tracer subset, or LPM family, only when justified by the
   source interpretation;
6. run existing targeted repository tests needed to establish non-regression,
   without altering canonical outputs.

For each test record:

- exact configuration and parameter definitions;
- source and derived data hashes;
- software commit and environment;
- random seeds if applicable;
- wall time and hardware description;
- fit diagnostics by tracer;
- boundary influence and parameter identifiability indicators;
- numerical warnings and failed assumptions;
- comparison to the published interpretation expressed as agreement or
  disagreement between conditional interpretations, never as error against
  ground truth.

Do not extrapolate performance or scientific conclusions beyond the tested
cases.

## Phase 5 — Campaign feasibility and cost estimate

Based on measured pilot costs and the audited compatibility matrix, estimate:

- preprocessing effort by tracer and model family;
- number and fraction of sites directly usable, usable after documented
  preprocessing, requiring new scientific support, or unusable;
- deterministic and potential MCMC compute budgets with uncertainty ranges;
- storage and provenance requirements;
- manual scientific decisions required per site or stratum;
- risks of selection bias, non-comparable assumptions, weak identifiability,
  and apparent success caused by flexible models;
- the smallest campaign that would materially strengthen the RC2-M4 response.

Provide separate estimates for the minimal smoke set, scientific pilot, and
later stratified campaign. Do not recommend the largest design by default.

## Required deliverables

Create the following inside the isolated feasibility workspace:

1. `feasibility_report.md` — evidence-backed conclusions and go/no-go decision;
2. `source_inventory.csv` — files, tables, provenance, licenses, and hashes;
3. `data_dictionary_audit.csv` — variables, units, semantics, missingness, and
   status;
4. `pyages_compatibility_matrix.csv` — tracer/LPM/transformation support and
   blockers;
5. `candidate_subset.csv` — proposed sites and stratification rationale;
6. `pilot_manifest.json` — exact executed tests and environment;
7. `pilot_results.csv` — results and diagnostics, including failures;
8. `decision_register.md` — assumptions, unresolved questions, and decisions
   requiring human validation;
9. `proposed_campaign.md` — only if feasibility is established, with staged
   scope, cost, acceptance criteria, and stopping rules;
10. `reviewer_response_implications.md` — what the feasibility evidence permits
    the authors to say, what it does not permit, and whether the current
    no-campaign response should change.

If no test is scientifically defensible, still deliver items 1–5, 8, and 10,
and explain the blocking evidence.

## Observable acceptance criteria

The feasibility study is complete only when:

- every tested value is traceable to an immutable source and documented
  transformation;
- supported and unsupported tracers and LPMs are separated explicitly;
- at least one failed or difficult candidate is considered in subset design;
- pilot tests, if run, are reproducible from recorded commands and hashes;
- existing interpretations are not presented as independent observations;
- numerical convergence, model-data agreement, and parameter identifiability
  are reported separately;
- no canonical result, production code, release, or tag has changed;
- the final recommendation is one of: no-go, audit extension required,
  limited pilot justified, or staged campaign justified;
- every scientific decision requiring author judgment is listed explicitly.

## Mandatory human-validation points

Do not decide autonomously:

- which sites constitute a scientifically representative subset;
- whether the USGS preprocessing assumptions are acceptable for PyAges;
- whether a published TracerLPM structure should be reproduced or challenged;
- whether unsupported tracers should be excluded or implemented;
- whether any short MCMC diagnostic or larger campaign should be launched;
- whether the resulting evidence is strong enough to alter the manuscript or
  reviewer response.

Conclude with a concise decision table giving evidence, residual uncertainty,
required human decision, and recommended next action. Do not modify the
manuscript or response letter until the authors validate that table.
