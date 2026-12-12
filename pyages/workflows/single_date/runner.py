# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1
# This file orchestrates an installed single-date workflow from start to publication.

"""Execute the complete single-date workflow described by one YAML file.

The runner prepares validated inputs, samples reachable model space, executes
the requested calibrations, renders reports, and exports predicted concentration
histories in dependency order. Individual steps operate inside the private stage
created by the workflow context.

At the terminal boundary, the runner records either successful provenance or an
MH convergence failure, then atomically publishes the sealed stage. Unexpected
exceptions retain failure evidence and are propagated to the caller.
"""

from __future__ import annotations

from pathlib import Path

from pyages.calibration.methods.mh import (
    MHConvergenceError,
    MHProposalEvaluationError,
)
from pyages.calibration.schema import FORWARD_UNCERTAINTY_METHOD
from pyages.data_io.concentrations import save_concentrations_table
from pyages.lpm.factory import describe_lpm_provenance
from pyages.tracer.errors import TracerConfigError, TracerDataError
from pyages.tracer.factory import describe_tracer_provenance
from pyages.tracer.registry import TracerRegistryError
from pyages.workflows.runtime import (
    promote_result_run,
    write_result_manifest,
)
from pyages.workflows.runtime._failure_publication import preserve_failure_result
from pyages.workflows.runtime.calibration import calibration_failure_state
from pyages.workflows.single_date.calibration import (
    reachable_concentrations,
    run_all_calibrations,
)
from pyages.workflows.single_date.context import prepare_context, scientific_input_paths
from pyages.workflows.single_date.reporting import (
    render_summary,
    run_objective_analysis,
    write_concentration_outputs,
)


def _manifest_details(
    context,
    calibrations: list[str],
    deterministic_result=None,
) -> dict[str, object]:
    """Return the shared single-date terminal-state metadata."""
    model_name = context.params.lpm.models[0]
    try:
        provenance: object = describe_lpm_provenance(
            model_name,
            context.params.lpm.directory_override,
        ).as_dict()
    except OSError as exc:
        # Failure-publication tests and early infrastructure failures may not
        # have reached model construction. Preserve that absence explicitly.
        provenance = {
            "model_name": model_name,
            "unavailable_reason": str(exc),
        }
    tracer_provenance: list[object] = []
    tracer_names = list(dict.fromkeys(context.observations.observation_tracer_names()))
    for name in tracer_names:
        try:
            tracer_item: object = describe_tracer_provenance(
                name,
                context.params.tracers.data_directory,
            ).as_dict()
        except (
            OSError,
            TracerConfigError,
            TracerDataError,
            TracerRegistryError,
        ) as exc:
            tracer_item = {"tracer_name": name, "unavailable_reason": str(exc)}
        tracer_provenance.append(tracer_item)
    details: dict[str, object] = {
        "dataset": context.params.data.name,
        "dataset_year": context.params.data.year,
        "lpm": context.params.lpm.models[0],
        "lpm_provenance": provenance,
        "tracer_provenance": tracer_provenance,
        "calibrations": calibrations,
        "observation_error_policy": {
            "missing_error_rel": context.params.data.missing_error_rel,
            "transformations": context.observations.error_provenance,
        },
    }
    if deterministic_result is not None:
        details["deterministic_inversion"] = deterministic_result.summary()
    return details


def run_single_date(params_path: str | Path, force_inline: bool = False) -> Path:
    """Execute, seal, and publish every enabled single-date workflow step.

    The configuration and observations are validated before a private result
    stage is created. Inside that stage the runner saves prepared observations,
    samples reachable concentrations, executes enabled calibrations, renders
    reports, and exports modeled tracer histories. A successful terminal manifest
    is written and sealed before atomic promotion to the public result path.

    ``force_inline`` requests the notebook plotting backend during context
    preparation. The returned path is the published result directory. If MH
    convergence or the configured proposal-evaluation budget fails, available
    evidence receives a failure manifest and is published when possible; the
    original MH exception is then raised with the evidence location attached as
    a note. Other exceptions close open figures and propagate without publishing
    an unsealed stage.
    """
    if params_path is None:
        raise ValueError("params_path is required for the single-date workflow")
    context = prepare_context(params_path, force_inline=force_inline)
    deterministic_result = None
    try:
        save_concentrations_table(
            context.observations.frame,
            context.output_directory / "concentrations.txt",
        )
        reachable = reachable_concentrations(context)
        calibration_results = run_all_calibrations(context)
        deterministic_result = calibration_results.deterministic_inversion
        calibrated = dict(calibration_results.sample_tables)
        render_summary(context, reachable, calibrated)
        run_objective_analysis(context, calibrated)
        write_concentration_outputs(context, calibrated)
        context.plots.finish()
        # Seal provenance only after every enabled scientific and reporting step
        # has completed; promotion accepts no later artifact mutation.
        write_result_manifest(
            context.output_directory,
            workflow="single_date",
            config_path=context.config_path,
            input_paths=scientific_input_paths(context),
            details=_manifest_details(
                context,
                sorted(
                    [
                        *calibrated,
                        *(
                            ["Deterministic_Inversion"]
                            if deterministic_result is not None
                            else []
                        ),
                    ]
                ),
                deterministic_result,
            ),
            run_id=context.result_run.run_id,
        )
        result_directory = promote_result_run(context.result_run)
    except (MHConvergenceError, MHProposalEvaluationError) as error:
        completed_results = calibration_failure_state(error).completed.method_results
        completed = [
            "Simplex" if result.method == FORWARD_UNCERTAINTY_METHOD else result.method
            for result in completed_results
        ]
        deterministic_result = next(
            (
                result.inversion
                for result in completed_results
                if result.inversion is not None
            ),
            deterministic_result,
        )
        details = _manifest_details(context, completed, deterministic_result)
        details["calibrations_attempted"] = ["Metropolis_Hastings"]
        # A convergence failure is a terminal scientific result rather than an
        # infrastructure crash, so preserve its completed evidence when possible.
        preserve_failure_result(
            context.result_run,
            workflow="single_date",
            config_path=context.config_path,
            input_paths=scientific_input_paths(context),
            details=details,
            error=error,
        )
        context.plots.close_all()
        raise
    except BaseException:
        context.plots.close_all()
        raise
    return result_directory


__all__ = ["run_single_date"]
