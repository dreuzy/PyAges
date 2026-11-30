# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1
# This file presents an already constructed LPM to a human reader. It prints
# current parameters and characteristic ages, and can ask the plotting code to
# draw the model's age distribution.

"""Present the main information from an LPM as text or simple figures.

Place in the LPM reading path
-----------------------------
The preceding files found and constructed the model. This file presents it::

    "exp_shifted" -> registry.py -> factory.py -> constructed LPM
                                              -> reporting.py
                                              -> text and optional figures

For example::

    lpm = build_lpm("exp_shifted")
    print_model_summary(lpm, display_options)
    print_moment_summary(lpm)

The first function prints the current parameters, such as ``mu`` and ``shift``,
with their units. The second prints characteristic ages: mean, standard
deviation, and selected percentiles. The 10th percentile, written ``p10``,
is the age below which 10% of the modeled water lies.

Two different uses
------------------
Most functions receive an LPM that already exists:

* :func:`print_model_summary` shows its current parameter values;
* :func:`print_parameter_comparison` compares them with a reference model;
* :func:`print_moment_summary` shows characteristic ages.

:func:`run_model_diagnostic` is different: it receives only a model name,
constructs an LPM, chooses random values inside its calibration intervals, and
then requests text and/or figures. These random values are useful for a quick
visual check; they are **not** parameters estimated from observations.

What this file does not do
--------------------------
It does not calibrate a model, assess its scientific relevance, or save a
complete report document. Text is printed directly to the terminal. Figures
are delegated to :mod:`pyages.lpm.plotting.model_curves`. In those figures,
PDF means probability density, while CDF means the fraction of water whose age
is below the horizontal-axis value.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pyages.config.runtime import DisplayOptions
    from pyages.lpm.core.lpm_base import LpmBase


def print_model_summary(lpm: "LpmBase", display_options: "DisplayOptions") -> None:
    """Print the model name, current parameter values, and physical units.

    Nothing is printed when ``display_options.text`` is false. This allows one
    set of display choices to control both command-line text and figures.

    For a shifted exponential model, the output has the following meaning::

        LPM type: exp_shifted
        Parameters:
            mu    = 10.0 year
            shift = 30.0 year

    These are the values currently used by the equations. They are not
    necessarily the YAML ``init`` values or the result of a calibration.
    """
    if not display_options.text:
        return
    print("LPM type:", lpm.name)
    print("Parameters:")
    for name, value in lpm.p.items():
        print("\t", name, "\t=", value, lpm.parameter_units[name])


def print_parameter_comparison(
    lpm: "LpmBase", reference: "LpmBase | None" = None
) -> None:
    """Print current parameters alone or compare them with reference values.

    When ``reference`` is omitted, each parameter is simply printed with two
    decimal places.

    When a reference LPM is supplied, ``target`` is the reference value and
    ``calibrated`` is the current value in ``lpm``. The displayed
    ``difference rate`` is their relative difference::

        current value / reference value - 1

    Thus ``0`` means equality, ``0.1`` means that the current value is 10%
    larger, and ``-0.1`` means that it is 10% smaller. Both models are expected
    to have the same parameter names.

    Notes
    -----
    A zero reference value cannot be used in this ratio because division by
    zero has no finite relative interpretation.
    """
    for name, value in lpm.p.items():
        if reference is None:
            print(name, "\t", f"{value:.2f}")
            continue
        reference_value = reference.p[name]
        print(
            name,
            "\t",
            "target ",
            f"{reference_value:.2f}",
            "\t calibrated",
            f"{value:.2f}",
            "\t",
            "difference rate",
            f"{value / reference_value - 1:.1e}",
        )


def print_moment_summary(lpm: "LpmBase") -> None:
    """Print the model's mean, spread, and selected percentile ages.

    The method name contains ``moment`` for historical reasons, but the output
    is broader than mathematical moments. With the standard
    :class:`~pyages.lpm.core.lpm_base.LpmBase` implementation it prints, in
    years:

    * ``mean``: probability-weighted average age;
    * ``std``: standard deviation, which describes the spread around the mean;
    * ``p10`` through ``p90``: ages below which 10% through 90% of the modeled
      water lies.

    Names and values are obtained from the same LPM and paired in their declared
    order.
    """
    print("\nmoments")
    for name, value in zip(lpm.moments_name(), lpm.moments(), strict=False):
        print(name, "", value)
    print("\n")


def run_model_diagnostic(lpm_type: str, display_options: "DisplayOptions") -> None:
    """Create one random valid example and show the requested quick checks.

    This convenience function is intended for a rapid visual inspection of a
    model implementation:

    1. construct the model named by ``lpm_type``;
    2. choose one random value inside each calibration interval;
    3. calculate its characteristic ages;
    4. draw its probability density and cumulative fraction when
       ``display_options.figure`` is true;
    5. print parameters and characteristic ages when
       ``display_options.text`` is true.

    This is a *diagnostic* only in the sense of a quick operational check. It
    does not fit observations, compare models, or prove that the chosen random
    parameter set is appropriate for a real aquifer.
    """
    from pyages.lpm.factory import build_random_lpm
    from pyages.lpm.plotting.model_curves import plot_pdf_cdf

    lpm = build_random_lpm(lpm_type)
    lpm.moments()
    if display_options.figure:
        plot_pdf_cdf(lpm, display_options)
    if display_options.text:
        print_model_summary(lpm, display_options)
        print_moment_summary(lpm)


__all__ = [
    "print_model_summary",
    "print_moment_summary",
    "print_parameter_comparison",
    "run_model_diagnostic",
]
