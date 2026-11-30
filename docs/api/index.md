# Selected API reference

This reference covers supported entry points and a small number of contributor
interfaces needed to extend the scientific core. The definitive compatibility
promise is {doc}`../reference/public-api`.

User code imports tracers, including data-backed and coupled radioactive
responses, from the single `pyages.tracer` facade. The tracer implementation
modules listed below are contributor references, not alternative user import
paths.

## Core packages

```{eval-rst}
.. autosummary::
   :toctree: generated

   pyages.config
   pyages.config.loading
   pyages.calibration
   pyages.calibration.inversion
   pyages.calibration.likelihood
   pyages.calibration.objective
   pyages.calibration.posterior
   pyages.calibration.methods.protocols
   pyages.calibration.outputs
   pyages.config.sampling_schedule
   pyages.calibration.target_signature
   pyages.calibration.exploration.grid
   pyages.calibration.exploration.systematic
   pyages.convolution
   pyages.lpm
   pyages.lpm.checks
   pyages.lpm.core.parameter_manager
   pyages.lpm.core.registry
   pyages.tracer
   pyages.tracer.protocols
   pyages.tracer.simple_tracers
   pyages.tracer.config
   pyages.tracer.extensions
   pyages.tracer.factory
   pyages.tracer.registry
   pyages.tracer.checks
   pyages.concentrations
   pyages.concentrations.series
   pyages.concentrations.temporal
   pyages.calibration.methods.mh
   pyages.calibration.methods.mh.runner
   pyages.calibration.methods.mh.run_config
   pyages.calibration.methods.mh.diagnostics
   pyages.calibration.methods.mh.prior
   pyages.calibration.methods.mh.proposals
   pyages.calibration.methods.mh.trajectory
```

## I/O, CLI, and workflows

```{eval-rst}
.. autosummary::
   :toctree: generated

   pyages.data_io.lpm_params
   pyages.data_io.lpm_results
   pyages.data_io.lpm_distribution
   pyages.data_io.mh_results
   pyages.data_io.concentrations
   pyages.cli.main
   pyages.workflows
   pyages.workflows.single_date
   pyages.workflows.temporal
   pyages.workflows.runtime
   pyages.reporting
   pyages.reporting.chronicles
   pyages.reporting.plots
   pyages.qualification
```

## Administrative staged-result API

The canonical contributor lifecycle is documented through
`pyages.workflows.runtime` above. The following lower-level operations are for
explicit inspection and quarantine tools; lifecycle names re-exported by the
facade are intentionally not indexed a second time.

```{eval-rst}
.. automodule:: pyages.workflows.runtime.manifest
   :members: RESULT_SCHEMA_VERSION, StagedRunInspection, inspect_staged_result_run, inventory_staged_result_runs, quarantine_staged_result_run
   :exclude-members: ResultRun, begin_staged_result_run, promote_result_run, write_failure_manifest, write_result_manifest
   :no-undoc-members:
```
