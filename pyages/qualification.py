# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1
# This file tests a complete calibration chain using observations generated from
# parameter values that are known in advance.

"""Check whether a full calibration can recover known LPM parameters.

Why this file is at the package root
------------------------------------
This experiment crosses several parts of PyAges: it constructs an LPM, combines
it with tracer histories, creates concentration observations, runs calibration,
and writes reports. It therefore belongs to no single scientific subpackage.

The central idea
----------------
With field observations, the true LPM parameters are unknown. That makes it
difficult to tell whether a calibration result is correct. A *synthetic
recovery experiment* creates an artificial case whose answer is known:

1. choose a target LPM and retain its parameter values as the known answer;
2. use that LPM and the tracer histories to generate artificial observations;
3. attach a stated observation uncertainty;
4. calibrate the same LPM family from those observations;
5. compare the estimated parameters with the known target values.

For example, PyAges may generate exponential-model observations with
``mu=20 years``, hide that value from the calibration, and then check how close
the estimated ``mu`` comes to 20 years.

What this experiment establishes
--------------------------------
Successful recovery is useful evidence that the construction, convolution,
observation, calibration, and reporting steps work together. It can reveal a
software regression, meaning that a later code change degraded previously
working behavior.

It does **not** prove that an LPM family represents a real aquifer, that field
uncertainties are correctly described, or that every parameter combination can
be uniquely recovered. The automated pass/fail expectations using this
experiment live in ``tests/``.
"""

from __future__ import annotations

import copy
import math
from collections.abc import Iterable
from numbers import Real
from pathlib import Path

import numpy as np
import pandas as pd

from pyages.calibration.methods.protocols import CalibrationAlgorithm
from pyages.calibration.outputs import (
    display_calibrated_models,
    write_calibrated_result,
    write_calibration_metadata,
)
from pyages.calibration.problem import CalibrationProblem
from pyages.concentrations import Concentrations
from pyages.config.paths import result_subdirectory
from pyages.config.runtime import DisplayOptions
from pyages.convolution import ConvolutionTracers
from pyages.data_io.concentrations import save_concentrations_table
from pyages.data_io.lpm_results import write_lpm
from pyages.lpm.core.lpm_base import LpmBase
from pyages.lpm.factory import build_random_lpm
from pyages.lpm.samples.table import LpmSampleTable
from pyages.reporting.chronicles import export_calibrated_chronicles


class SyntheticRecoveryExperiment:
    """Run one or more calibration cases whose correct answer is known.

    Each case either generates a target LPM or accepts one supplied by the
    caller. It produces artificial tracer concentrations from that target,
    calibrates the same model family, and records the target-versus-estimate
    comparison.

    Repeating the experiment with several targets checks more than one point in
    the allowed parameter ranges. A fixed random seed makes the generated
    sequence reproducible: the same configuration produces the same targets.
    """

    def __init__(
        self,
        calib_strategy: CalibrationAlgorithm | None = None,
        ncase: int = 10,
        error: float = 1.0,
        lpm_type: str = "exp",
        tracer_names: Iterable[str] | None = None,
        date: float | Iterable[float] = 2010,
        sample_count: int = 10000,
        display_options: DisplayOptions | None = None,
    ) -> None:
        """Choose the artificial cases, calibration method, and result directory.

        Parameters
        ----------
        calib_strategy
            Prepared algorithm used to estimate the parameters. It is reused
            across cases, with a new calibration problem for each case.
        ncase : int
            Number of different target LPMs to generate and recover.
        error : float
            Relative uncertainty assigned to every artificial concentration.
            For example, ``0.05`` means an uncertainty equal to 5% of the
            concentration. The central values themselves are not randomly
            perturbed.
        lpm_type : str
            Public name of the LPM family used both to generate and recover the
            observations.
        tracer_names : iterable of str or None
            Tracers used to create the artificial observations. The defaults
            are CFC-11 and krypton-85.
        date : float or iterable of float
            Sampling date or dates at which concentrations are calculated.
        sample_count : int
            Number of candidate parameter sets used when the selected
            calibration method requests a systematic exploration.
        display_options : DisplayOptions or None
            Choices controlling text, figures, and the parent result directory.
            The object is copied before case-specific directories are assigned,
            so the caller's choices are not modified.

        Notes
        -----
        Target LPMs use a fixed random sequence beginning with seed 1234.
        Calibration algorithms retain their own separately documented random
        settings.
        """
        if calib_strategy is None:
            raise ValueError("calib_strategy must provide a non-empty method name")
        method_name = getattr(calib_strategy, "method", None)
        if not isinstance(method_name, str) or not method_name.strip():
            raise ValueError("calib_strategy must provide a non-empty method name")
        if isinstance(ncase, bool) or not isinstance(ncase, int) or ncase < 1:
            raise ValueError("ncase must be a positive integer")
        if (
            isinstance(sample_count, bool)
            or not isinstance(sample_count, int)
            or sample_count < 1
        ):
            raise ValueError("sample_count must be a positive integer")
        if (
            isinstance(error, bool)
            or not isinstance(error, Real)
            or not math.isfinite(error)
            or error < 0.0
        ):
            raise ValueError("error must be finite and non-negative")
        if not isinstance(lpm_type, str) or not lpm_type.strip():
            raise ValueError("lpm_type must be a non-empty string")
        resolved_tracers = (
            list(tracer_names) if tracer_names is not None else ["cfc11", "kr85"]
        )
        if not resolved_tracers or any(
            not isinstance(tracer, str) or not tracer.strip()
            for tracer in resolved_tracers
        ):
            raise ValueError("tracer_names must contain non-empty strings")
        if display_options is None or display_options.directory is None:
            raise ValueError("display_options.directory must be configured")
        display_directory = display_options.directory

        # Values below define the scientific experiment and remain identical
        # across cases except for the randomly generated target parameters.
        self.__lpm_type = lpm_type.strip()
        self.__tracer_names = [tracer.strip() for tracer in resolved_tracers]
        self.__ncase = ncase
        self.__error = error
        self.__date = date
        self.__seed_rng = 1234
        self.__calib_strategy = calib_strategy
        self._sample_count = sample_count

        # Copy display options so this experiment can derive subdirectories
        # without mutating configuration owned by its caller.
        self.__display_options = copy.deepcopy(display_options)
        self.__directory = result_subdirectory(
            display_directory,
            method_name + "_" + self.__lpm_type,
        )
        self.__display_options.directory = self.__directory
        # One generator makes the sequence of synthetic targets reproducible.
        self.rng = np.random.default_rng(self.__seed_rng)
        # Tracer histories are shared because tracer identities and dates do
        # not change between synthetic cases.
        self.tracers = ConvolutionTracers(names=self.__tracer_names, date=self.__date)

        # Aggregate recovery metrics are accumulated in a stable tabular schema.
        self.store = pd.DataFrame(
            columns=pd.Index(
                [
                    "case",
                    "error_concentration_%",
                    "objective_mean",
                    "objective_std",
                    "parameter_name",
                    "target",
                    "estim_mean",
                    "estim_std",
                    "estim_min",
                    "estim_max",
                ]
            )
        )

    def __storage_one_case(
        self,
        lpm_target: LpmBase,
        lpm_calib: LpmSampleTable,
        i: int,
    ) -> None:
        """Add one case's target and estimated statistics to the result table."""
        data = {"case": i}
        lpm_calib.append_target_statistics(lpm_target, data)
        # The first case establishes dtypes; later cases preserve that schema.
        if i == 0:
            self.store = pd.DataFrame(data)
        else:
            self.store = pd.concat([self.store, pd.DataFrame(data)])

    def get_directory(self) -> Path:
        """Return the parent directory containing this experiment's outputs."""
        return self.__directory

    def write_results(self) -> None:
        """Write detailed recovery results and an overall numerical summary.

        ``results.txt`` contains the target and estimated statistics for each
        case and parameter. ``results_stats.txt`` contains pandas descriptive
        statistics such as count, mean, spread, minimum, and maximum.
        """
        self.store.to_csv(self.__directory / "results.txt", sep="\t")
        self.store.describe().to_csv(
            self.__directory / "results_stats.txt",
            sep="\t",
        )

    def write_parameters_test(self) -> None:
        """Write the experiment settings to the tab-separated ``parameters.txt``.

        This small file records enough context to understand the result
        directory: uncertainty, dates, calibration method, LPM family, and
        tracer names. Example::

            error	       0.01
            date	       [1990, 2010]
            calibration_method	Simplex
            lpm_type	   ig
            tracer_0	   cfc11
            tracer_1	   kr85
        """
        data: dict[str, object] = {}
        data["error"] = self.__error
        data["date"] = self.__date
        data["calibration_method"] = self.__calib_strategy.method
        data["lpm_type"] = self.__lpm_type
        comp = 0
        for t in self.__tracer_names:
            data["tracer_" + str(comp)] = t
            comp = comp + 1
        path = self.__directory / "parameters.txt"
        with open(path, "w", encoding="utf-8") as file:
            for key, val in data.items():
                file.write(key + "\t" + str(val) + "\n")

    def perform_one_case(
        self,
        i: int,
        lpm_random: bool = True,
        lpm_target: LpmBase | None = None,
    ) -> tuple[
        LpmBase,
        CalibrationAlgorithm,
        Concentrations,
        LpmSampleTable,
        float,
    ]:
        """Generate observations, calibrate them, and compare with one target.

        The complete case follows the five numbered stages shown in the code:

        1. obtain the target LPM;
        2. generate artificial concentrations and attach their uncertainty;
        3. prepare a calibration of the same LPM family;
        4. run and analyse that calibration;
        5. write the target, estimates, concentrations, and tracer histories.

        Parameters
        ----------
        i : int
            Integer label used for this case's result subdirectory.
        lpm_random : bool
            When true, generate reproducible random target parameters inside
            the calibration ranges. When false, use ``lpm_target``.
        lpm_target : LpmBase or None
            Model containing the known target parameters. It is required when
            ``lpm_random`` is false and must belong to the configured family.

        Returns
        -------
        tuple
            Five detailed results: target LPM, calibration algorithm,
            artificial concentrations, table of calibrated parameter samples,
            and distance between target parameters and estimated means. That
            distance is the square root of the summed squared parameter
            differences.
        """
        # Isolate each case's output directory without mutating shared options.
        display_options_case = copy.deepcopy(self.__display_options)
        case_directory = result_subdirectory(self.__directory, str(i))
        display_options_case.directory = case_directory

        # 1. Generate or validate the target LPM.
        if lpm_random:
            lpm_target = build_random_lpm(self.__lpm_type, rng=self.rng)
        else:
            if lpm_target is None:
                raise ValueError("lpm_target is required when lpm_random is false")
            target_name = getattr(lpm_target, "name", None)
            if target_name != self.__lpm_type:
                raise ValueError(
                    "lpm_target model does not match the configured lpm_type: "
                    f"{target_name!r} != {self.__lpm_type!r}"
                )

        # 2. Convolve the tracers at the configured date to obtain synthetic data.
        observations = self.tracers.convolve(
            lpm_target,
            return_type="concentrations",
        )
        # Assign uncertainty magnitudes; this step does not perturb the central
        # synthetic concentration values.
        observations.set_relative_errors(self.__error)

        # 3. Prepare a same-family LPM calibration from the synthetic data.
        problem = CalibrationProblem(
            observations,
            self.__lpm_type,
            display_options=display_options_case,
            sample_count=self._sample_count,
        ).prepare()
        # 4. Calibrate and analyse the reachable concentrations and objective.
        lpm_results = self.__calib_strategy.run(problem)
        problem.analyze(lpm_results)

        # 5. Display and persist the target and calibrated LPMs.
        display_calibrated_models(
            self.__calib_strategy,
            problem,
            lpm_results,
            display_options_case,
            reference=lpm_target,
        )
        write_lpm(
            lpm_target,
            case_directory / "lpm_target.txt",
        )
        write_calibrated_result(self.__calib_strategy, problem, lpm_results)
        save_concentrations_table(
            observations.frame,
            case_directory / "concentrations.txt",
        )
        # Export the tracer histories and calibrated predictions for inspection.
        export_calibrated_chronicles(
            observations,
            lpm_results,
            str(i),
            self.__display_options,
            posterior_draw_count=10,
        )
        # Store per-case recovery summaries before returning detailed objects.
        self.__storage_one_case(lpm_target, lpm_results, i)
        # Compare target parameters with the calibrated distribution mean.
        stats = lpm_results.statistics()
        keys = list(lpm_target.p.keys())
        target_vals = np.array([lpm_target.p[k] for k in keys], dtype=float)
        estim_vals = np.array([stats.loc["mean"][k] for k in keys], dtype=float)
        distance = float(np.linalg.norm(estim_vals - target_vals))
        return lpm_target, self.__calib_strategy, observations, lpm_results, distance

    def perform_ncase(self) -> float:
        """Run all configured cases, write summaries, and return mean distance.

        The returned number compactly summarizes how far the estimated
        parameter means are from their targets. It must be interpreted with
        care because parameters with different physical units contribute to the
        same distance. The per-parameter estimates and uncertainties written by
        :meth:`write_results` remain the clearer scientific outputs.
        """
        distances = []
        for i in range(self.__ncase):
            [_, _, _, _, distance] = self.perform_one_case(i)
            distances.append(distance)
        # Write the calibration parameters and aggregate synthetic results.
        write_calibration_metadata(self.__calib_strategy, self.__directory)
        self.write_parameters_test()
        self.write_results()
        if distances:
            return float(np.nanmean(distances))
        return float("nan")


__all__ = ["SyntheticRecoveryExperiment"]
