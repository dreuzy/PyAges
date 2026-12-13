# Changelog

All notable changes to PyAges are recorded in this file.

The project follows semantic versioning for its public API from version 1.0.
Before 1.0, incompatible public changes are identified explicitly below.

## 1.1.0 - 2026-12-13

PyAges 1.1.0 is the stable release assembled from the three qualified release
candidates below. It contains the functionality and corrections documented for
`1.1.0rc1`, `1.1.0rc2`, and `1.1.0rc3`; promotion to stable changes release
metadata only and does not alter scientific methods or results.

## 1.1.0rc3 - 2026-12-12

This is the third release candidate for PyAges 1.1.0. It contains only changes
made after the immutable annotated `1.1.0rc2` tag at commit
`52e47944bd9d62d2cfe3ed8ed423cbaf7b062f2d`.

### Added

- Added one resumable USGS qualification orchestrator and portable Windows
  launcher. They can run the standard 1,138-case campaign and generate its
  audit before running the common tempering campaign, applying the registered
  case-specific recovery plans and conditional warm restart, recording the
  full escalation route for all 235 initially unqualified cases, and creating
  a terminal success marker only after all 705 posterior cases pass the
  1.10/100/100 diagnostic gates.

### Changed

- Standardized the USGS objective-surface labels in scientific English and
  regenerated the corresponding representative two-dimensional figures.

## 1.1.0rc2 - 2026-12-09

This is the second release candidate for PyAges 1.1.0. It contains only changes
made after the immutable annotated `1.1.0rc1` tag at commit
`af0c839c4441662b1e6ffb36be2d3b93a2faeeab`.

### Added

- Added a disabled-by-default adaptive parallel-tempering fallback backed by
  the optional `pyages[tempering]` / pyPESTO dependency. Ordinary multi-chain
  MH always runs first; only a required convergence failure launches
  independent tempered ensembles, diagnoses their cold chains, and preserves
  the rejected ordinary result separately. Each ensemble also records its
  adapted temperature ladder, edge-wise exchange rates, proposal acceptance,
  replica visits, complete round trips, and target-evaluation distribution.
- Added opt-in `bounded_logit` coordinates and the `multiple_step_sizes`
  Metropolis--Hastings proposal strategy under a dedicated YAML `proposal`
  block. The physical posterior is preserved by an
  exact Jacobian Hastings correction, proposal covariance can be learned during
  the dedicated `proposal_tuning` phase in the selected coordinates,
  unrepresentable transformed draws are rejected without boundary clipping,
  and per-step-size attempts, acceptances, and exact tuning versus production
  target-evaluation costs are audited.
  For tuning-enabled runs, one step size in physical coordinates remains the
  default while the new modes await representative-case qualification.
- Added a portable `publication-1.1` article profile that composes the frozen
  `core-1.0.2` campaign, reviewer analyses, USGS evidence, and external DREAM
  validation without rewriting historical manifests.
- Added a four-stage USGS campaign contract (`prepare`, `run`, `assemble`, and
  `validate`) with stable semantic manifests separated from machine-specific
  execution records.
- Added modular scientific-archive assembly so article, USGS, retained-chain,
  and external-evidence modules can be transferred and verified independently.

### Changed

- Hardened the tempered fallback release contract: every ensemble now verifies
  the resolved likelihood and prior fingerprint from ordinary MH, relaunches
  remove stale managed fallback namespaces, deterministic replay preserves the
  caller's NumPy random state through a process-local serialization lock, and
  release-candidate CI exercises the optional `tempering` extra on every
  supported Python version plus Windows. Runtime compatibility checks reject
  unsupported pyPESTO versions or missing instrumented sampler hooks before an
  ensemble starts.
- Renamed the user-facing MH YAML block from the ambiguous `pilot` to
  `proposal_tuning`. Stable contributor objects and result-file labels retain
  `pilot` as an explicitly documented technical compatibility term.
- Qualification bundles now distinguish non-publishable pretag candidates from
  tagged release candidates with explicit `candidate_id`, `target_release`,
  source commit, and normalized environment evidence.
- Extended the release branch CI coverage and documented a fresh-clone,
  second-computer portability gate before an RC tag is created.
- Split the shifted-exponential discretization benchmark into focused internal
  modules while retaining its stable command-line facade, and extended its
  provenance manifest to hash every implementation module. Documented the
  module boundaries, numerical conventions, complete configuration, table
  schemas, artifact lifecycle, and extension rules beside the implementation.

## 1.1.0rc1 - 2026-12-03

This is the first release candidate for PyAges 1.1.0. It freezes the proposed
minor-release scope for qualification; it is not the final 1.1.0 release.

### Added

- Added the production-backed shifted-exponential discretization benchmark and
  a separate equation-level implementation that is independent from PyAges.
  The two roles and their output locations are now explicit under
  `scripts.qualification`.

### Fixed

- Stabilized the partial-exponential model's analytical partial first moment
  when a convolution-grid edge lies immediately above the youngest supported
  age, preventing round-off cancellation from aborting valid MCMC proposals.
- Added an opt-in, per-chain budget for converting isolated MCMC proposal
  `ConvolutionError` failures into audited rejections. Initial states remain
  strict, rejection counts are serialized for pilot and production chains,
  and exceeding the budget aborts the chain.

## 1.0.2 - 2026-11-30

PyAges 1.0.2 is the stable maintenance release that precedes the 1.1.0 release
candidates. It includes all changes listed in this section, including work that
previously carried intermediate development version labels.

### Added

- Added bounded-beta, generalized-gamma, explicitly truncated Lomax, and
  smooth Bernstein shape-free LPMs. All four provide exact cumulative first
  moments for continuous convolution, packaged parameter sheets, scientific
  identities, and a runnable comparison example.
- Added `calibration.fixed_parameters` for fitting a selected subset of LPM
  parameters with deterministic inversion, Simplex/FUQ, or
  Metropolis--Hastings. Fixed values are validated against model domains and
  calibration ranges, preserved in target provenance, and demonstrated by a
  runnable Ploemeur example.
- Added reusable conserved radioactive-parent/stable-daughter responses,
  including a public tritium/tritiogenic-helium-3 builder now used by the
  Holten reproduction. Coupled responses can be passed directly to batch
  convolution and calibration, and their scientific signatures retain the
  common input identity, selected component, and half-life.
- Added normalized built-in `81Kr` and explicitly idealized `36Cl_ideal`
  definitions for old-groundwater decay calculations, with scientific-scope
  metadata and IAEA provenance.
- Added the general finite-screen partial exponential model (`pem`) with
  independently valid `tau_aq`, `n1`, and `n_delta` calibration coordinates,
  plus a lognormal LPM parameterized by physical mean and standard deviation.
  Both provide exact partial first moments for continuous convolution.
- Documented that `exp_shifted` is the EPM and the base-reaching PEM special
  case, while `uniform` already represents the linear/linear-piston family.
- Added the generic binary `mixture` LPM with qualified component parameters,
  recursive convolution across existing continuous or discrete strategies,
  finite-window diagnostics, and recursive component provenance. The packaged
  definition combines `exp` and `ig`; study parameter sheets can select other
  non-nested pairs. A runnable known-truth example demonstrates a local
  parameter sheet and fixed-component calibration of the mixture weight.

### Fixed

- Reject non-finite half-lives and mean lifetimes before tracer calculations.
- Validate tracer YAML values and recharge chronicles before construction:
  booleans can no longer stand in for numbers, scientific numbers must be
  finite, recharge sources cannot be ambiguous, and recharge dates must be
  finite, unique, and strictly increasing. The built-in carbon-14 chronicles
  now carry their explicit header and retain the formerly skipped 2020 value.
- Protect tracer provenance from accidental mutation by returning independent
  convolution-date arrays, and expose defensive copies of optional
  `scientific_scope` metadata.
- Use one documented, uniformly sampled response scale when missing
  observation errors are derived from tracer responses, including simple and
  coupled tracers. Historical method names remain available as aliases.
- Hardened the external-LPM boundary by validating declared YAML units against
  constructor units, rejecting boolean numeric fields, unknown domain keys,
  non-integral plugin API versions, abstract models, and constructors that
  require undisclosed scientific arguments.
- Stabilized LPM parameter roots as absolute paths and derive construction
  provenance from the exact cached bytes used to parse the parameter schema,
  avoiding working-directory drift and a parameter-file hashing race. Priors,
  proposal steps, and calibration target signatures now consume that same
  immutable construction snapshot instead of rereading a possibly changed
  file.
- Reject leading or trailing whitespace in LPM units, require any documented
  prior unit to match its parameter unit, and validate complete constructor
  unit mappings before parameter-file access.
- Clarified that YAML `init` values are calibration starts rather than implicit
  replacements for constructor defaults, and added an installable `test` extra
  to generated and maintained external-LPM projects.

### Changed

- Centralized lazy provider discovery, conflict detection, and caches for LPM
  and tracer extensions in one internal catalogue while retaining their
  domain-specific naming and validation rules.
- Made calibration algorithms expose configuration and diagnostic metadata in
  memory; the calibration output service now owns paths and serialization.
  Single-date and temporal reporting likewise consume completed sample tables
  through one exporter instead of rebuilding models or rereading results.
- Replaced the private LPM parameter tuple and duplicated manager maps with one
  named construction snapshot, and decomposed deterministic inversion and CLI
  override orchestration into focused internal operations.

### Core 1.0.2 release work

#### Added

- Added the public deterministic `pyages.calibration.invert_lpm()` interface,
  explicit absolute, relative, or uncertainty-scaled L1/L2 objectives, bounded
  multi-start optimization, immutable attempt and residual records, common
  cross-objective metrics, and prepared-target fingerprints. Existing FUQ and
  MH targets are unchanged.
- Added opt-in single-date YAML and CLI integration for deterministic inversion,
  with explicit objective fields and cross-objective chi-square diagnostics in
  both `inversion_result.json` and the terminal result manifest. Existing
  schema-3 configurations remain behaviorally unchanged.
- Extended temporal `span` and `successive` workflows with independently
  selectable deterministic inversion and Simplex/FUQ methods. A shared
  typed execution function now prepares one target and gives all methods
  isolated clones of that same fingerprinted target. A workflow-owned
  `ResultLayout` encapsulates
  historical paths and provenance sidecars, and temporal reporting consumes
  completed method results separately from calibration. Legacy MH defaults, seeded
  execution, manifests, and result paths remain unchanged for temporal YAML
  files without a `run` section.
- Added installable external LPM discovery through the `pyages.lpms` entry-point
  group, with lazy loading, strict name-conflict handling, packaged parameter
  data, API-version validation, and provider/YAML provenance.
- Added `pyages check lpm <name>` for deterministic schema, probability,
  strategy, partial-moment, and continuous-convolution integration checks.
- Extended `pyages new lpm` with `--layout plugin` and complete SciPy or direct
  `LpmBase` project templates, plus runnable SciPy-backed gamma and NumPy-only
  bounded-power plugin examples.
- Added offline end-to-end tests that copy, build, install, discover, check,
  construct, and run the scientific tests of both standalone plugin examples
  in temporary paths. The same boundary test now installs untouched SciPy and
  direct-NumPy projects freshly produced by `pyages new lpm`.
- Added installable data-only tracer discovery through the `pyages.tracers`
  entry-point group, with lazy loading, deterministic conflict handling,
  explicit-directory overrides, packaged-data hashes, and workflow-manifest
  provenance while preserving all built-in tracers.
- Added `pyages list tracers`, `pyages check tracer`, and complete
  `pyages new tracer --layout plugin` projects with numerical provider tests,
  publication and data-provenance scaffolds, and runnable single-date and
  temporal examples. Isolated boundary tests install generated and maintained
  providers and exercise both workflow kinds.

#### Changed

- Removed the internal MH target adapter and class-only LPM registry lookup.
  The sampler now consumes `PosteriorTarget` directly while preserving the
  historical numeric transition state, and the CLI reads the model class from
  the resolved registry definition. This removes two internal compatibility
  paths without changing calibration results, CLI output, or public imports.
- Simplified the temporal runtime to consume the validated `run` and `tracers`
  sections directly, removing defensive fallback objects for incomplete
  internal contexts. Focused fixtures now use the same typed configuration
  contract as production.
- Split the configuration implementation into shared calibration, single-date,
  and temporal schema modules behind the unchanged `pyages.config.models`
  facade. Single-date workflows now consume the validated LPM directory
  override directly instead of maintaining four test-oriented fallbacks.
- Reduced the single-date calibration adapter to its two current entry points,
  `reachable_concentrations()` and `run_all_calibrations()`. Removed four
  internal compatibility relays and the non-canonical `SingleDateSimplexCfg`
  and `SingleDateTracerCfg` spellings; contributor code uses the neutral
  `SimplexCfg` and `TracerSourceCfg` names. Contributor documentation now names
  concrete runner, adapter, execution, result-layout, and reporting roles
  instead of calling their shared execution function a dispatcher.
- Migrated the PyAges--TracerLPM deterministic inversion benchmark to the
  public `CalibrationProblem` / `ObjectiveSpec` / `invert_lpm()` interface.
  The benchmark-local adapter preserves TracerLPM `tau`, `eta`, and `DP`
  coordinates for EMM, EPM, and DM; supports controlled relative-L1,
  relative-L2, and uncertainty-weighted-L2 comparisons; and records common
  metrics, residuals, attempts, and provenance in the additive benchmark
  result schema 2.
- Raised the deterministic relative-residual denominator default from
  `1.0e-300` to `1.0e-12`, reject non-finite residual aggregates, normalize
  objective controls, and make inversion provenance recursively JSON-safe.
- Reorganized external-LPM documentation into an English quickstart and a
  focused reference, and expanded generated module, class, method, test, YAML,
  and packaging guidance.
- Promoted `LpmBase`, `LpmScipy`, and `ConvolutionStrategy` to the stable
  `pyages.lpm` facade used by external packages, and raised generated plugin
  requirements to the first compatible PyAges release, version 1.0.2.
- Added plugin publication metadata, negative registry and checker contracts,
  and a real single-date workflow test that records installed-provider and
  parameter-file provenance in the terminal manifest.
- Expanded external-LPM registry, factory, checker, parameter-schema, generator,
  example, and generated-code docstrings with lifecycle, precedence, return,
  error, side-effect, and scientific-scope explanations; added a dated audit
  report covering the verified extension boundary and remaining limits.

#### Changed

- Integrated the configuration, calibration, reporting, and code-quality work
  selected for the 1.0.2 release, with synchronized package,
  citation, documentation, and release-validation metadata.
- Refreshed the qualified runtime constraints for PyYAML, Click, and Pydantic
  after reviewing the corresponding Dependabot update group.
- Refreshed the qualified scientific constraints for NumPy, pandas, and
  matplotlib after reviewing the corresponding Dependabot update group.
- Refreshed the qualified developer-tooling constraints for build, pytest,
  and ruff after reviewing the corresponding Dependabot update group.
- Refreshed the qualified documentation constraints for Sphinx, MyST-Parser,
  and sphinxcontrib-mermaid after reviewing the corresponding Dependabot
  update group.
- Made pandas scalar conversions explicit across qualified examples and
  workflows so Pyright validates the pandas 3.1 environment consistently on
  Windows and Linux.

#### Security

- Raised the optional JupyterLab minimum and qualified constraint from 4.6.3
  to 4.6.6 to include upstream security fixes while remaining on the 4.x line.
- Raised the qualified Setuptools bootstrap version from 84.0.0 to 84.1.0 to
  address `GHSA-xmj3-9gf7-h52w` reported by the dependency audit.

#### Added

- Added an explicit `not_applicable` MH qualification status for a run with one
  chain, where inter-chain R-hat and ESS diagnostics have no statistical
  meaning.
- Added configuration schema 3. It uses the same `data`, `lpm`, `calibration`,
  `reporting`, and `output` section names in YAML and in Python models.
- Added a field-by-field configuration compatibility guide covering schema changes,
  paths, seeds, temporal priors, Python API replacements, and expected
  stochastic differences.

#### Changed

- Routed one-chain and multi-chain MH workflows through the same auditable
  orchestration and result writer. Every MH run now records its production
  chain under `chains/chain_001` (and following), while a one-chain run still
  writes the standard posterior files at the calibration root.
- Derived production seeds uniformly for every chain count, so the first chain
  remains stable when more chains are added. Trajectory figures are now written
  independently per chain. The low-level storage control is now the explicit
  `record_trajectory`, while workflows use `display_traj` only for figures.
- Made `bounds_stratified` the single default initialization rule for one or
  several chains. Removed the cardinality-dependent `auto` and `chain_default`
  strategies; fixed study starts now use the existing `explicit` strategy.
- Allowed the managed MH chain count to range from one upward. Diagnostic draw
  and ESS feasibility rules apply only when at least two chains make
  inter-chain diagnostics meaningful.
- Replaced the optional schema-2 `multichain` switch with direct `chains`,
  `seed`, `initialization`, `pilot`, and `diagnostics` fields in the single
  `calibration.metropolis_hastings` block. Pilot tuning is now explicitly
  opt-in.
- Renamed the managed engine to `MetropolisHastingsRunner` / `MHRunConfig` and
  the temporal top-level model to `TemporalConfig`. The one-chain and
  many-chain cases now use the same runtime entry point and result writer.
- Replaced the inherited single-date, temporal, and Ploemeur MH configuration
  variants with one composed `MetropolisHastingsCfg`. Temporal preparation and
  plotting use the explicit sibling fields `exploration_resolution` and
  `posterior_draw_count`; temporal prior use is now an explicit `prior_option`.
- Replaced the abstract `CalibrationMethod` behavior hierarchy with independent
  Simplex and MH classes using composition plus the structural
  `CalibrationAlgorithm` protocol. Inverse-Gaussian models now inherit directly
  from `LpmScipy` and share only a numerical quantile function.
- Renamed MH schedule fields to `nsteps` and `thinning` throughout the core,
  workflow, metadata, examples, and documentation. Run provenance is written
  to `run_provenance.txt` with one `seed` and an explicit `chain_count`.
- Extended the Pyright gate from the installed package to all executable
  examples, maintained site studies, the TracerLPM validation tree, and every
  shared, article, maintenance, qualification, or release script. Scientific
  table/scalar boundaries and the LPM registration decorator now retain
  precise type contracts. The calibration benchmark also verifies that FUQ
  and MH receive the same synthetic target; release manifests share explicit
  object, list, string, and integer validation boundaries.
- Prepared each distinct tracer history once per observation collection and
  reused immutable tracer grids across fresh per-stage MH problems. Every
  chain still owns its mutable LPM and convolution diagnostics, while temporal
  multi-chain workflows no longer repeat identical file loading and adaptive
  grid construction for initialization, pilot, and production.
- Made the omitted single-date `lpm.directory` default resolve to the LPM data
  packaged with PyAges. Self-contained projects created by `pyages new config`
  now run from an installed wheel instead of accidentally looking for a
  checkout-local `data_core` directory beside the generated YAML.
- Aligned posterior rendering on the single name `posterior_draw_count` from
  configuration through selection and plotting, and made reference-table
  alignment require explicit `observation_key` values instead of row order.
- Routed article MCMC diagnostics directly through the maintained core module
  and named pooled-draw MCSE calculation explicitly as `mcse_mean_from_ess`.
- Routed Ploemeur through the same `execute_mh_run` integration service as the
  generic workflows. Its dedicated `single_run` module now owns only site
  preparation and reporting, while stage paths, serialization, and convergence
  failure handling have one implementation.
- Isolated the frozen Figure 4 diagnostic formulas under the explicit
  `article_reproduction` namespace; current workflows continue to use only the
  canonical MH diagnostics.

#### Removed

- Removed the deprecated flattened `LauncherParams`, single-date
  `load_params()`/`load_params_payload()`, LPM `load_params()`, and module-level
  LPM schema accessor aliases. Use `SingleDateConfig`, `load_config()` or
  `load_config_payload()`, `load_parameter_document()`, and the immutable
  schema properties instead. These public removals are documented explicitly
  in the configuration compatibility guide.
- Removed `LauncherConfig`, `TemporalParams`, `MHEnsembleConfig`,
  `MultiChainMetropolisHastings`, temporal `lpm_models.list`, and
  `pyages run --transient`.
- Removed the configuration migrator and `pyages config migrate`. Schema 3 is
  the sole executable YAML contract; older names and mixed layouts are rejected.
- Removed `CalibrationMethod`, `_InverseGaussianLpmBase`, the single-date and
  temporal MH configuration subclasses, and forwarding methods such as
  `write_calibrated_lpm()` and `write_results_spec()`.
- Removed redundant MH output fields (`execution_mode`, `master_seed`,
  `success_rate`, `time_perform`, and the duplicate proposal-kind field).
- Removed the repository-only `scripts.common.mcmc_diagnostics` re-export
  facade, position-derived reference-table matching, archived-manifest
  `mh_nsteps`/single-chain fallbacks in the final scientific audit, and the
  HYP-26-0172 matrix launcher's `--mh-nsteps` alias.
- Removed three disabled HYP-26-0172 experiment aliases and their unreferenced
  configurations; maintained examples now select an active primary experiment.

### Earlier development work incorporated into 1.0.2

The following work was completed during intermediate development and is part of
1.0.2. It does not define a separate supported release.

#### Added

- Added explicit `observation_key` alignment for model-space reference tables,
  including replicate keys such as `#0` and `#1`, plus a deterministic
  maintenance benchmark for one-time posterior preparation.
- Added a pedagogical dependency-maintenance guide, separately qualified
  `pip`/`setuptools`/`wheel` bootstrap baseline, exact installed-environment
  metadata checks, grouped Dependabot updates, and a weekly dependency and
  vulnerability audit.
- Added a ten-minute contributor quickstart, editor guidance, quick/full local
  check profiles, cross-editor formatting defaults, and a CI-enforced package
  dependency boundary check; expanded the progressive Pyright surface across
  data loading, concentrations, reporting, and single-date workflow entry.
- Added an explicitly exploratory five-chain Albuquerque shape-free profile
  and extensive scientific characterization, while keeping provisional error
  and age-support assumptions outside the canonical release qualification
  archive.
- Added a progressive Pyright gate for selected stable internal contracts and
  direct tests for prior-bound validation, LPM parameter-manager failures, and
  stage-inspection CLI errors.
- Added opt-in multi-chain Metropolis--Hastings workflows with reproducible
  dispersed initialization, a separate pilot stage that learns one fixed
  pooled within-chain proposal covariance, independent production streams,
  rank-normalized split-R-hat, bulk/tail ESS, MCSE, convergence-gated pooling,
  and per-chain diagnostic/provenance outputs. Existing one-chain workflows
  remain the default.
- Added four fixed-protocol scientific qualification profiles: synthetic
  shifted-exponential recovery, natural Ploemeur F09 shifted-exponential
  calibration, prior-active three-parameter `ig_shifted` calibration, and
  temporal `span` calibration over 58 observations and 20 dates. Each profile
  has maintained YAML, an executable extensive test, and an interpretation
  page with an explicit scientific boundary.
- Added directly runnable, versioned multi-chain profiles with isolated result
  namespaces, plus a backward-compatible single-date `results` namespace.
- Added read-only `pyages stages inspect` diagnostics for journals, terminal
  seals, artifacts, and publication CAS state, together with explicit,
  exact-UUID `pyages stages quarantine`. Quarantine revalidates under the
  hierarchy lock, preserves the stage by sibling rename, and never purges it.
- Added deterministic, self-verifying qualification archives with explicit
  `draft` and `publishable` modes. The extensive CI assembles a four-profile
  draft and checksum sidecar; durable publication still requires a clean,
  annotated version tag and an external deposit.
- Added versioned configuration schema 2 with common workflow section names,
  a non-destructive `pyages config migrate` command, and `pyages new config`
  self-contained synthetic quickstarts that work from an installed wheel.

#### Deprecated

- Retained the deprecated module-level LPM parameter helpers
  `get_calibration_ranges()`, `get_domains()`, and `get_init()` for 1.x
  compatibility. New code should use the
  `LPMParameterSchema.calibration_ranges`, `.domains`, and `.initial_values`
  properties returned by `load_parameter_schema()`.
- Retained the 1.0.1 `LauncherParams`, single-date `load_params*()`, LPM
  `load_params()`, temporal `lpm_models.list`, and `pyages run --transient`
  interfaces as deprecated 1.x compatibility aliases. Their canonical
  replacements are documented in the configuration compatibility guide.

#### Removed
- Removed the ambiguous LPM parameter name `bounds` from parameter YAML,
  `LPMParameterDefinition`, and the module-level helpers. Use `domain` for
  mathematical validity and `calibration_range` for the finite calibration
  search interval.
- Removed the duplicate-start multi-chain policies `model_default` and
  `prior_map`, the in-place manifest journal path, and the qualification-script
  `_contained_path` compatibility alias. Staged-run journals now use the
  strict schema version 4.

#### Changed

- CLI migration and template commands now publish complete text files through
  one atomic writer with explicit create-only or overwrite semantics. New
  quickstarts stage their configuration and observation data together and
  publish the complete directory as one unit.
- Expanded the Pyright gate to the complete 155-file `pyages` package, so new
  package modules are checked automatically. The qualification clarified
  scalar/vector quantiles, tracer construction invariants, pandas column
  boundaries, workflow paths, and reporting inputs without broad ignores.
- Refreshed the qualified direct baseline for Build, Click, IPython, Pydantic,
  Ruff, and sphinxcontrib-mermaid and aligned local setup, CI, documentation,
  and release workflows on the same packaging-tool baseline.
- Added explicit runtime contracts for Dirac, double-Dirac, mixed, and
  piecewise-uniform convolution strategies. A mismatched LPM declaration now
  reports the missing method before numerical work, and the convolution modules
  are covered by the progressive Pyright gate.
- Typed the reusable single-date and temporal plotting entry points, accepted
  read-only result mappings, centralized temporal tracer preparation and
  observation-column handling, and added these plotting modules to the
  progressive Pyright gate without changing their visual semantics.
- Replaced the dynamic `pyages.config` and `pyages.calibration` export tables
  with explicit imports so IDE navigation, autocompletion, and static type
  checking can see their small public APIs directly. The dependency-free MCMC
  sample-count calculations now live under `pyages.config.sampling_schedule`,
  avoiding a configuration-to-calibration import cycle.
- Simplified LPM parameter handling by reading initial values directly from the
  immutable parameter schema and by validating each ordered parameter vector
  through one canonical conversion before range or domain checks.
- Accelerated piecewise-uniform shape-free calibration by precomputing one
  immutable tracer response per age bin and reducing every later proposal to
  a linear combination. The previous continuous integrator remains the
  numerical reference in equivalence tests, and cache invalidation follows the
  tracer observation date.
- Simplified workflow entry and calibration plumbing: `pyages run` now selects
  `single_date` or `temporal` from `workflow.kind`, both workflows share one MH
  configuration/execution adapter, and the single-date runtime consumes the
  nested `LauncherConfig` directly.
- Simplified the MH implementation by keeping one-chain state in the sampler
  and storing prior behavior directly as typed normal, uniform, and empirical
  marginals.
- Removed the trivial Ploemeur, Albuquerque, and temporal Python example
  wrappers in favor of their direct `pyages run <config.yaml>` commands, and
  added a contributor code tour.
- Parent result promotion now refuses any nested reserved stage candidate,
  including candidates whose journal is missing or corrupt, so an unreadable
  interrupted run cannot be silently removed.
- Simplified the unreleased multi-chain interface: the pilot covariance always
  uses the documented pooled-within-chain estimator, so the single-choice
  `covariance_mode` input was removed while its resolved method remains in
  result provenance. The MH package facade now exposes only high-level
  configurations, samplers, the run record, and the convergence error.
- Consolidated covariance regularization behind one implementation and folded
  two single-consumer MH storage/transition micro-modules into the sampler.
  The calibration base return contract is now included in the progressive
  Pyright gate.
- Expanded extensive-test pull-request triggers to every `pyages/**` change
  and made raw evidence discovery independent of pytest function-directory
  names. Release-candidate qualification now packages its extensive results
  with the unchanged wheel and sdist built from the exact same tag.
- Split LPM parameter-schema validation, MH result consistency checks, and
  workflow-manifest provenance/artifact/inspection logic into focused private
  modules while preserving their existing public facades.
- Clarified package dependency rules, simplified duplicated installation and
  API-navigation documentation, and corrected remaining mojibake in the
  non-Ploemeur article runner.
- Shortened test-owned output paths for the extensive temporal Ploemeur case so
  the documented extensive test command also runs with legacy Windows paths.
- Single-date and temporal workflows now leave a new public result leaf absent
  until atomic promotion, avoiding a false concurrent-mutation failure if an
  empty leaf is removed during a long run.
- Separated each LPM parameter's mathematical `domain`, operational
  `calibration_range`, and probabilistic `prior` throughout runtime code,
  shipped parameter metadata, examples, and documentation. Internal consumers
  now use the calibration-range API as the sole source of truth. `LpmScipy` is
  now explicitly abstract, preventing accidental construction without a SciPy
  parameter map.
- Staged-result verification now fails closed on symbolic links, Windows
  junctions, special files, unreadable subtrees, corrupted journals, and
  redirected public paths. The user-global hierarchy lock is stored as a
  private regular file opened without following links, and the inspection API
  exposes the single point-in-time name `promotable_now` without an alias.
- Centralized multi-chain execution, serialization, qualification, and failure
  handling across single-date and temporal workflows.
- Stratified initialization now spans effective marginal prior mass when a
  prior is enabled (including truncated normal, bounded uniform, and empirical
  priors), instead of retrying physically stratified points outside its support.
- Multi-chain runs now verify a versioned scientific-target signature across
  every pilot and production problem and carry the realized phase seed plan in
  their result provenance before any chain pooling.
- Required convergence-gate failures now write an auditable failed workflow
  manifest that fingerprints the preserved chains, diagnostics, inputs,
  environment, and source state without marking the result complete.
- Atomic result writers now use short temporary names, preserving atomic
  replacement while avoiding avoidable Windows path-length failures in deeply
  nested calibration directories.
- Multi-chain execution now returns one immutable `MHRunRecord` that binds the
  exact chain and ensemble configurations to samples, diagnostics, seeds, and
  scientific-target identity. Serialization has one source of truth and
  rejects post-diagnostic sample mutation.
- Consolidated prior marginal operations and the strict retention/ESS schedule
  behind canonical modules, and removed the unreleased `MHEnsembleResult`,
  factory, workflow-helper, and target-signature compatibility aliases.
- Public workflows now build results in run-ID staging trees and promote only a
  terminal `complete` or convergence-rejected `failed` tree. Manifest schema 2
  also distinguishes tracked-worktree provenance from installed-distribution
  metadata.
- Normalized unreleased multi-chain metadata to `burn_in`, `pilot_burn_in`, and
  `acceptance_rate`; stable root `success_rate` and `time_perform` fields remain
  available for existing result consumers.
- Centralized the ordered diagnostic-quantity and qualification-inclusion
  contract behind one internal implementation shared by live computation and
  immutable run-record validation, while shortening the ensemble orchestrator.
- Added a canonical workflow-runtime contributor facade with an opaque staged
  run handle. Staged promotion now seals the terminal manifest, rejects
  link/junction targets and active child stages in either tree, inventories
  nested control-name artifacts, and reports explicit recovery paths if
  rollback fails. Non-verbose CLI failures display preserved-evidence notes
  such as the promoted result path.
- Added a syntax-checked direct-Python ensemble example and a progressive CI
  docstring quality gate for the qualified calibration and workflow-runtime
  surface.
- Expanded installed-wheel smoke coverage outside the source checkout to run
  one-chain and two-chain workflows, inspect interrupted stages, and verify
  installed-distribution provenance and multi-chain result artifacts.
- Moved the extensive pytest base directory to the runner's external temporary
  root so qualification artifacts cannot alter checkout-root or provenance
  semantics, and made CI link checking retry transient remote timeouts once.
- Retained sequential chain execution after a bit-for-bit thread prototype
  outside runtime fields produced only small, unstable gains: `1.05x` on the
  smoke workload with two regressions in seven trials, and `1.09x` at five
  times the load with one approximately 20% regression. The measured benefit
  does not justify the added executor, shared LPM registry, log, and provenance
  surface.

## 1.0.1 - 2026-08-29

### Changed

- Completed the canonical PyAges naming pass across public metadata, tracer
  contacts, migration guidance, and automated metadata checks.
- Clarified the provenance and redistribution status of the SF6 and krypton-85
  input curves. The Mendeley Data DOI remains visible to readers while its
  bot-blocked resolver is excluded precisely from automated link checking.
- Classified the short, seeded Ploemeur F09 golden as a deterministic software
  regression fixture rather than a converged scientific posterior reference,
  following an exact Windows reproduction and an acceptance/trajectory audit.
- Reduced the extensive scientific CI sentinel from daily to weekly after the
  regression baseline was reproduced on both Linux and Windows.

## 1.0 - 2026-08-28

### Changed

- Renamed the project from **PyAge** to **PyAges** before the stable 1.0
  release. The distribution, import package, CLI, environment variables,
  result-manifest fields, validation identifiers, documentation, and citation
  metadata now consistently use `pyages`/`PYAGES`; no `pyage` compatibility
  alias is provided. This is an explicit pre-1.0 compatibility change.
- Separated packaged `data_core` runtime resources from provenance workbooks
  under an explicit `sources/` tree and removed the obsolete, unreferenced
  `MHapriori-normal.txt` definition. Supported runtime resource paths are
  unchanged. The I/O tests now mirror the `pyages.data_io` package name.
- Grouped maintained repository scripts into `scripts.article`,
  `scripts.qualification`, `scripts.release`, and `scripts.maintenance`, with
  shared helpers and Windows wrappers kept in their dedicated directories.
  Article case dispatch and guarded post-processing now live in
  `scripts.article` as well, leaving `article/` for declarative reproduction
  records; orchestration tests mirror the same responsibility families.
  The former flat module paths are intentionally removed before 1.0;
  historical reproduction manifests retain their recorded paths and hashes.
- Standardized parametric-prior YAML on the canonical `uniform` and `normal`
  names and removed the pre-1.0 `gaussian` alias.
- Moved inverse-Gaussian quantile robustness from the generic SciPy adapter to
  a private model-family implementation and removed the misleading
  `scipy_safe` template-generator choice. Exact support endpoints are now
  preserved, and numerical CDF inversion is used only if SciPy returns a
  non-finite interior quantile.
- Centralized finite-width PDF construction for the three Dirac model variants,
  made the uniform model's support parameters available in its constructor, and
  clarified distribution parameter labels, units, and descriptions.
- Raised the supported Python range to 3.12-3.14 and refreshed the qualified
  runtime, development, documentation, and notebook dependency baselines.
- Added CI gates for complete extra resolution, dependency auditing, and a
  dry-run solve of the reference Conda environment.
- Migrated repository automation and project links from GitLab to GitHub.
- Replaced calibration inheritance and attribute copying with explicit
  `CalibrationProblem` and `CalibrationMethod` composition.
- Reorganized calibration internals by responsibility: systematic exploration
  now lives under `pyages.calibration.exploration`, Metropolis--Hastings under
  `pyages.calibration.methods.mh`, and synthetic recovery in
  `pyages.qualification`. Removed the former `utils`, flat MH,
  `CalibrationSyntheticTest`, and `pyages.workflows.synthetic_recovery` paths
  before 1.0. The synthetic recovery experiment
  now accepts only `sample_count`, and repository
  qualification scripts import calibration symbols directly instead of using
  abbreviated module aliases. Empirical priors now use their documented
  piecewise-linear density, missing-error defaults respect each observation
  date, and systematic output reports both actual and requested grid sizes.
- Introduced descriptive `SingleDateContext` and `TemporalContext` runtime
  contexts. Split both workflow launchers into config/context/orchestration
  modules, temporal case/calibration modules, and plotting helpers by output
  product.
- Hardened workflow completion and provenance: reruns invalidate the preceding
  success manifest, manifests are replaced atomically and hash selected LPM and
  tracer resources, normalized outputs contain the effective uncertainties,
  temporal chains use recorded fresh seeds unless a fixed seed is enabled, and
  Matplotlib retains its environment-selected desktop or headless backend.
- Rejected path traversal in workflow-derived result components, moved shared
  configuration-root and result-component rules to `pyages.config.paths`, and
  kept dataset-specific result layout in
  `pyages.workflows.single_date.paths`. It also validates custom temporal result
  roots during YAML parsing and closes Matplotlib figures when a single-date
  run aborts.
- Separated reporting, qualification, and workflow runtime services into
  dedicated modules or packages. The former flat workflow utilities, internal
  workflow plots, and synthetic recovery paths are removed before 1.0 after
  migrating repository consumers to canonical imports.
- Renamed the internal qualification class to `SyntheticRecoveryExperiment`
  without retaining a workflow-named alias. Replaced the Holten schema's
  inheritance from the generic launcher schema with explicit Pydantic
  composition while preserving its existing flat YAML format.
- Made missing-error inference explicit through `dataset.missing_error_rel`
  in single-date and temporal workflows. Result manifests now record every
  observation-error transformation, its fraction, affected rows, and count.
- Rationalized the carbon-14 runtime definitions as three intentional
  contracts (`14C` constant recharge, `14C_NH`, and `14C_SH` chronicles),
  removed the unused duplicate YAML, and aligned every definition on the
  published 5730-year half-life.
- Replaced the flag-based `Concentrations` constructor with explicit
  `from_file()` and `from_dataframe()` constructors.
- Removed the redundant `pyages.observations` loading facade. Observation
  tables now load through `Concentrations.from_file()`, while dataset filename
  conventions remain in their site-specific packages. Concentration and
  calibration workflows now import their concrete symbols directly instead of
  retaining the historical module aliases.
- Hardened concentration-table validation, error assignment, chronicle
  copying, wide-table merges, and plotting contracts; `Concentrations` is now
  exported directly from `pyages.concentrations` and its input schema is
  documented in the user guide. Removed the pre-1.0 `cv`, `ConcentrationTime`,
  `name_date`, `error_affect_*`, `names_dates`, and deep-module aliases after
  migrating the repository to the explicit `frame`, `ConcentrationChronicle`,
  and observation-key APIs.
- Reorganized concentration handling by responsibility: series, temporal
  summaries, and plotting now live in explicit `pyages.concentrations` modules,
  serialization lives in `pyages.data_io.concentrations`, and calibrated export
  orchestration lives in `pyages.reporting.chronicles`. Removed the
  former `concentrations.chronicles` and `concentrations.utils` paths without
  pre-1.0 aliases. Replaced ambiguous `tracer_names()` with explicit
  `observation_tracer_names()` and `unique_tracer_names()` methods.
- Strengthened contributor-series validation, made chronicle-summary layouts
  reject missing axes and mismatched tracer sets, stopped concentration imports
  from initializing Matplotlib, and reused each temporal convolution across
  quantiles, figures, and wide-table exports.
- Changed concentration-error sampling to a true Gaussian distribution
  truncated at zero, preventing non-physical negative draws without creating
  an artificial point mass at zero. Centralized temporal prediction-grid
  validation and posterior quantiles so concentration and workflow plots share
  one numerical summary implementation.
- Made concentration units explicit at input boundaries, rejected placeholder
  and non-canonical labels, required one exact unit per tracer, and added a
  one-time observation/model exact-match check before calibration and
  temporal prediction plots. Physical unit conversions remain explicit
  preprocessing operations and numerical loops remain unit-check free.
- Migrated the Albuquerque and Ploemeur notebooks to the canonical
  concentration constructors, `frame`, tracer-name, and observation-key APIs;
  removed their remaining legacy imports and systematic-sampling keyword
  aliases. Internal `cv`/`cdata` names and the final plotting-time `cv`
  capability check were removed without compatibility shims.
- Renamed the sample container to `LpmSampleTable` and grouped LPM sample
  storage and analysis under `pyages.lpm.samples`; model reporting and plotting
  now live under explicit `pyages.lpm.reporting` and `pyages.lpm.plotting`
  packages, with model construction exported directly from `pyages.lpm`.
- Isolated tracer YAML parsing in an immutable `TracerConfig` model.
- Added fixed and adaptive Metropolis-Hastings proposal modes with explicit
  qualification coverage.
- Split remaining high-branching core, example, site, and validation functions;
  Ruff now enforces a maximum cyclomatic complexity of 10 repository-wide.
- Separated regular parameter grids, systematic scientific evaluation, and
  sampling plots; parameter grids now support any positive dimension count.
- Calibration problems now create their optional systematic exploration only
  when requested, avoiding duplicate tracer and LPM loading in ordinary runs.
- Simplified multi-tracer convolution construction, added an explicit error
  for mismatched tracer and sampling-date counts, and reject duplicate tracer
  names before constructing a name-keyed date-range result.
- Date-range convolution now exposes its resolution and restores the original
  convolution date, prepared grid, and diagnostics after evaluating the
  requested range.
- Hardened convolution boundaries for finite observation dates, integral date
  resolutions, finite Dirac responses and ages, valid mixture weights, bounded
  CDFs, and consistent production/window-mass providers. Prepared tracer grids
  are now validated read-only snapshots, and invalid batch return types fail
  before numerical work begins.
- Added a task-oriented direct-convolution guide covering finite histories,
  batches, diagnostics, cached grids, and numerical controls, and made the LPM
  extension contract explicit for CDFs and partial first moments.
- Separated tracer-grid construction from continuous CDF/moment integration,
  leaving `Convolution` responsible for orchestration and cache state. Renamed
  the internal multi-tracer module to `pyages.convolution.multi_tracer`; the
  supported `pyages.convolution.ConvolutionTracers` import is unchanged.
- Renamed the shared continuous-convolution controls to
  `ConvolutionSettings` and `DEFAULT_CONVOLUTION_SETTINGS`, removing the
  pre-1.0 `TracerGridSettings` and `DEFAULT_TRACER_GRID_SETTINGS` names.
- Reduced the tracer contributor contract to the numerical
  `ConvolutionTracerProtocol` and removed the unused extended `TracerProtocol`
  together with the pre-1.0 `pyages.tracer.tracer_protocol` import facade.
- Removed the pre-1.0 tracer-method forwarding facade from `Convolution`:
  tracer metadata and response methods now remain on its explicit `tracer`
  collaborator. Multi-tracer batches expose `convolutions` and
  `tracer_names()` instead of the ambiguous `elements` and `element_names()`,
  and repository consumers no longer retain module or `LPM` type aliases.
- Systematic exploration now uses the same explicit parameter names as
  `CalibrationProblem` (`observations`, `sample_count`, and data directories).
- Removed the pre-0.1 calibration, obsolete workflow launcher, plotting, and
  repository-script compatibility facades after migrating package code,
  examples, and notebooks to their canonical imports. The remaining flat
  workflow utility facades are also removed before 1.0.
- Replaced historical internal names such as `MH_step`, `MH_Trajectory`,
  `cdata`, and `random_each` with the canonical proposal, trajectory,
  observation, and row-selection interfaces.
- Replaced vague Metropolis-Hastings `legacy_*` labels with explicit
  `componentwise` and `scipy_ig` coordinate protocols. The seeded scalar-draw
  sequence is unchanged and now has a direct regression test.
- Centralized inverse-Gaussian coordinate transforms and moved the
  Ploemeur-article prior from the generic calibration package into the
  site-specific benchmark layer, retaining its exact support and Jacobian.
- Removed the unreachable young/old convolution correction, unused output and
  plotting methods, dead parameters, and other unconsumed implementation
  surfaces. Calibration objectives now always contain physical forward-model
  concentrations.
- Renamed the misleading internal `RMSE` helper to
  `normalized_residual_norm`, `arange_n` to `subdivide_interval`, and the
  systematic-map field `log-ojf` to `half_log_chi_square`.
- Corrected the unconsumed `Simplex_init_multipes` and `init_mutiples` labels
  to `Simplex_multi_start` and `initialization_count` without retaining aliases.
- Added a GMD-oriented scientific methods contract covering convolution
  equations and boundaries, grid tolerances, inverse-Gaussian coordinates,
  objective transformations, Metropolis-Hastings acceptance, and traceability
  to tests and qualification reports.
- Aligned the stable software, manuscript campaign, archive, and release-tag
  identity on `1.0`, with a clean tagged-commit gate and DOI/archive
  synchronization checks.
- Upgraded public workflow manifests to schema 2. They are now written only
  after successful completion and include input, artifact, environment, Git
  diff, and complete tracked-workspace fingerprints.
- Made componentwise MH proposal provenance immutable in `MHConfig`; removed
  the unused sampler-level `lpm_number` field and mutable step selectors.
- Defined the publication evidence split explicitly: Git tracks code,
  configurations, manifests, and archive pointers, while an immutable
  scientific archive carries the numerical results needed to audit the paper.
- Added drift tests that validate the documented YAML examples and keep the
  documented LPM inventory synchronized with the runtime registry.
- Standardized `pyages new lpm` on the existing lowercase module convention
  (`pyages/lpm/models/<name>.py`) and aligned its generated class and guidance.
- Added a resumable complete article campaign that writes outside the Git checkout,
  verifies the qualified TracerLPM workbook/XLL, rebuilds all article evidence,
  and produces both an editorial package and a hash-validated GMD archive. The
  Holten--Dirichlet sensitivity case is retained as a distinct robustness stage
  and is included in the archive without replacing the canonical Holten results.
- Removed mandatory historical-result inputs from the stabilized Ploemeur,
  shifted-exponential, and Holten campaigns; archived posteriors are no longer
  used for initialization, gates, or report generation.
- Split the optional historical evidence audit from fresh-campaign validation;
  the latter now checks stage completion and all package/archive hashes.
- Added a versioned two-regime forward-qualification contract: significant
  concentrations use a 0.05% symmetric-relative limit, near-zero values use an
  input-scale-normalized absolute limit, and every required case and grid
  resolution must pass.
- Centralized calibrated-distribution, statistics, and empirical-histogram TSV
  readers in `pyages.data_io` and migrated reusable runtime consumers to those
  format-aware entry points.

### Removed

- Removed the obsolete `open_file` argument from
  `pyages.data_io.lpm_results.write_lpm`; path-like and writable-stream targets
  are detected directly. This is an explicit pre-1.0 contributor-interface
  compatibility change.

### Fixed

- SciPy-backed LPM means are no longer forced positive with ``abs()``;
  incompatible negative or non-finite transit-time means now fail explicitly.
- Corrected finite-width Dirac PDF approximations to normalize the actual
  piecewise-linear area, including at zero age, reject invalid grids and pulse
  widths, and return zero consistently outside their sampling grid. Direct
  Dirac convolution remains unchanged.
- Corrected the double-Dirac `mu2` metadata to years while preserving its
  existing interpretation as the additional delay from `mu1` to the second
  point mass.
- Separated the archived SciPy 1.14.1 article-reproduction baseline from the
  SciPy 1.18.1 user constraints, added Python-version-aware SciPy compatibility
  bounds, included both environment records in future article packages, and
  documented the environments without claiming equivalence.
- Corrected active documentation of the historical forward relative
  discrepancy (non-zero reference denominator, otherwise `NaN`) without
  modifying checksum-protected reports, manifests, or results.
- Allowed standalone reproduction-archive validation without requiring the
  unrelated archive-construction arguments.

- `LpmSampleTable.best_model()` now builds a model from the single row with the best
  objective instead of combining independent column minima.
- Invalid observation tables and tracer configuration values now fail early
  with contextual exceptions.
- Corrected the current shifted-exponential generator and article package to
  label and name the publication output consistently as Table 4.
- Parametric and empirical priors now return exact zero density outside their
  support instead of flooring it to `1e-300` before log evaluation.
- Simplex now enforces LPM bounds, rejects unsuccessful optimizer termination,
  and recomputes parameters, objective, and concentrations at the same optimum
  before persisting a joint result row.
- MCMC monitoring now records the correctly signed negative log-posterior and
  whether each retained transition was accepted. Explicit initial parameters
  now take precedence over prior-MAP initialization.
- Generic MH output no longer writes an implicit shared `none.txt` posterior;
  posterior-to-prior export is an explicit site-workflow operation.
- Corrected temporal configuration requirements and result-layout guidance,
  made the documented Weibull and log-normal extensions satisfy the continuous
  convolution contract, and removed stale internal notes from public-facing
  docstrings.

## 0.1.0b1 - 2026-08-19

### Changed

- Separated convolution, calibration, presentation, data I/O, and temporal
  workflow responsibilities into focused modules.
- Renamed the installable distribution to `pyage-groundwater`; the import
  package and CLI remained `pyage` at that release.
- Made core LPM and tracer data explicit package resources.
- Removed filesystem creation as a side effect of importing path settings.
- Centralized the package and CLI version in `pyage/_version.py`.
- Moved the single-date workflow and its plotting/configuration helpers into
  the installable package; repository scripts now provide compatibility imports.
- Pinned a portable qualified dependency set while retaining broader runtime
  compatibility ranges in package metadata.

### Added

- GitLab checks for linting, supported Python versions, strict documentation,
  distributions, and isolated wheel smoke tests.
- Public API, compatibility, contribution, security, and release guidance.
- Data provenance and redistribution guidance for tracer histories and example
  observations.
- A reproducible PyAge–TracerLPM validation runner and compact reference cases.
- A versioned `result_manifest.json` in public workflow output directories.
- Coverage, formatting, TracerLPM benchmark, .NET compilation, and real
  installed-workflow checks in continuous integration.

### Fixed

- Restored compatibility with the declared NumPy 1.x minimum when normalizing
  empirical prior distributions.
- Prevented calibration diagnostics and concentration chronicles from opening
  Matplotlib figures when figure output is disabled.
- Restored Python 3.9 imports for annotations using PEP 604 union syntax.
- Preserved configuration-relative data paths when CLI overrides create a
  temporary YAML file and in the installed temporal workflow.
- Rejected ambiguous or missing concentration inputs and unsupported
  calibration dimensions with explicit errors.

### Removed

- Generated example outputs, notebook outputs, local runner configurations, and
  publisher PDFs from the versioned source tree.
