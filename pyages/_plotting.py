# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1
# This file contains the basic drawing operations reused by several parts of
# PyAges. Scientific modules prepare the data; these helpers draw or save it.

"""Provide a common foundation for PyAges figures.

Why this file is at the package root
------------------------------------
LPM plots, calibration plots, and result reports all need the same elementary
operations: create a consistently styled figure, save it, build a readable
color scale, or compare two series of points. Keeping those operations here
avoids slightly different figure rules in every scientific subpackage.

Matplotlib uses two related objects:

* a *figure* is the complete page or image;
* an *axis* is the plotting area with its coordinates, labels, and data.

For example::

    figure, axis = create_figure(
        x_label="Mean age (year)",
        y_label="Shift (year)",
        title="Calibration samples",
    )
    axis.scatter(mean_ages, shifts)
    finalize_figure(figure, "results/samples.png")

The underscore in the filename indicates that this is an internal shared
module, not the preferred scientific plotting API. It receives already prepared
numbers and paths. It does not interpret an LPM, perform a calibration, or
decide which scientific figure should be produced.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import numpy.typing as npt
from matplotlib.axes import Axes
from matplotlib.colors import Colormap, ListedColormap
from matplotlib.figure import Figure
from matplotlib.patches import Patch


def create_figure(
    x_label: str | None = None,
    y_label: str | None = None,
    title: str | None = None,
    figsize: tuple[float, float] = (6.0, 4.0),
) -> tuple[Figure, Axes]:
    """Create an empty figure with PyAges's standard labels and grid.

    Each label and the title are optional. ``figsize`` gives width and height in
    inches, following Matplotlib's convention. The returned axis is where the
    caller draws curves, points, or histograms; the returned figure represents
    the complete image.
    """
    figure, axis = plt.subplots(figsize=figsize)
    if x_label is not None:
        axis.set_xlabel(x_label, fontsize=16, fontweight="bold")
    if y_label is not None:
        axis.set_ylabel(y_label, fontsize=14, fontweight="bold")
    if title is not None:
        axis.set_title(title, fontsize=22, fontweight="bold")
    axis.tick_params(axis="both", labelsize=14)
    axis.grid(True)
    return figure, axis


def finalize_figure(
    figure: Figure,
    filename: str | Path | None = None,
    *,
    close: bool = True,
    dpi: int = 300,
) -> Path | None:
    """Save a completed figure and release its display resources when requested.

    When ``filename`` is omitted, nothing is written. When it is supplied, any
    missing parent directories are created. If the requested suffix is not a
    format supported by Matplotlib, PyAges appends the configured default image
    suffix rather than silently writing a different format under that name.

    ``dpi`` controls saved resolution in dots per inch. When ``close`` is true,
    this exact figure is closed after the save attempt, even if saving fails.
    Closing prevents a long calculation from accumulating invisible figures in
    memory.

    The return value is the path actually selected for writing, or ``None`` when
    no filename was requested.
    """
    output = None if filename is None else Path(filename)
    if output is not None:
        requested_format = output.suffix.removeprefix(".").lower()
        supported_formats = figure.canvas.get_supported_filetypes()
        if requested_format not in supported_formats:
            output = Path(f"{output}.{mpl.rcParams['savefig.format']}")

    try:
        if output is not None:
            output.parent.mkdir(parents=True, exist_ok=True)
            figure.savefig(output, dpi=dpi)
    finally:
        if close:
            plt.close(figure)
    return output


def white_low_colormap(
    base: str | Colormap = "cividis",
    *,
    fade_samples: int = 64,
    color_samples: int = 256,
) -> ListedColormap:
    """Create a color scale in which the smallest values fade in from white.

    A color scale, called a *colormap* by Matplotlib, turns numerical values into
    colors. Starting at white makes sparse regions of a two-dimensional
    histogram easy to distinguish from dense regions.

    ``cividis`` is the default because equal numerical changes produce roughly
    equal visible color changes and it remains readable with common color-vision
    deficiencies. Reproduction scripts may explicitly request ``base="jet"``
    when they must match an older qualified figure.

    ``fade_samples`` controls the white-to-first-color transition and
    ``color_samples`` controls the remainder of the scale. Both must be
    positive.
    """
    if fade_samples <= 0 or color_samples <= 0:
        raise ValueError("fade_samples and color_samples must be positive")

    try:
        base_colormap = mpl.colormaps[base] if isinstance(base, str) else base
    except KeyError as error:
        raise ValueError(f"Unknown Matplotlib colormap: {base!r}") from error

    colors = base_colormap(np.linspace(0.0, 1.0, color_samples))
    fade = np.ones((fade_samples, 4))
    fade[:, :3] = np.linspace(np.ones(3), colors[0, :3], fade_samples)
    name = f"pyages_white_{base_colormap.name}"
    return ListedColormap(np.vstack((fade, colors)), name=name)


def _finite_pairs(
    x: npt.ArrayLike | None,
    y: npt.ArrayLike | None,
    *,
    layer: str,
) -> tuple[npt.NDArray[np.float64], npt.NDArray[np.float64]] | None:
    """Prepare paired X/Y values and remove rows that cannot be plotted.

    Both coordinates must be supplied together and contain the same number of
    values. A pair is kept only when both numbers are finite; infinities and
    ``NaN`` values are removed together so X and Y remain aligned. Supplying
    neither coordinate returns ``None``, meaning that this drawing layer is
    absent.
    """
    if x is None and y is None:
        return None
    if x is None or y is None:
        raise ValueError(f"{layer}_x and {layer}_y must be provided together")

    x_values = np.asarray(x, dtype=float).reshape(-1)
    y_values = np.asarray(y, dtype=float).reshape(-1)
    if x_values.size != y_values.size:
        raise ValueError(f"{layer}_x and {layer}_y must have the same length")
    finite = np.isfinite(x_values) & np.isfinite(y_values)
    return x_values[finite], y_values[finite]


def plot_histogram_scatter(
    *,
    histogram_x: npt.ArrayLike | None = None,
    histogram_y: npt.ArrayLike | None = None,
    histogram_label: str = "",
    scatter_x: npt.ArrayLike | None = None,
    scatter_y: npt.ArrayLike | None = None,
    scatter_label: str = "",
    reference_x: float | None = None,
    reference_y: float | None = None,
    reference_label: str = "",
    x_label: str | None = None,
    y_label: str | None = None,
    title: str | None = None,
    filename: str | Path | None = None,
) -> tuple[Figure, Axes]:
    """Draw up to three complementary views on the same X/Y coordinates.

    The optional layers are:

    * ``histogram_*``: a two-dimensional count map showing where many points
      accumulate;
    * ``scatter_*``: individual red crosses, useful for a smaller selected set;
    * ``reference_*``: one larger point, such as a known target value.

    Every layer uses an X/Y pair. Providing only X or only Y raises an error.
    Pairs containing infinity or ``NaN`` are removed before drawing.

    Labels are added to the legend only for layers that are both present and
    named. A new figure and axis are always returned. When ``filename`` is
    supplied, the image is saved and the figure is closed before those objects
    are returned.
    """
    histogram = _finite_pairs(histogram_x, histogram_y, layer="histogram")
    scatter = _finite_pairs(scatter_x, scatter_y, layer="scatter")
    if (reference_x is None) != (reference_y is None):
        raise ValueError("reference_x and reference_y must be provided together")

    figure, axis = create_figure(x_label=x_label, y_label=y_label, title=title)
    legend_handles = []

    if histogram is not None and histogram[0].size:
        colormap = white_low_colormap()
        image = axis.hist2d(*histogram, bins=50, cmap=colormap)[3]
        figure.colorbar(image, ax=axis)
        if histogram_label:
            legend_handles.append(Patch(facecolor=colormap(0.7), label=histogram_label))

    if scatter is not None and scatter[0].size:
        points = axis.scatter(
            *scatter,
            marker="+",
            c="red",
            s=40,
            label=scatter_label or None,
        )
        if scatter_label:
            legend_handles.append(points)

    if (
        reference_x is not None
        and reference_y is not None
        and np.isfinite(reference_x)
        and np.isfinite(reference_y)
    ):
        reference = axis.scatter(
            reference_x,
            reference_y,
            marker="o",
            c="red",
            s=150,
            label=reference_label or None,
        )
        if reference_label:
            legend_handles.append(reference)

    if legend_handles:
        axis.legend(handles=legend_handles)

    if filename is not None:
        finalize_figure(figure, filename)
    return figure, axis


__all__ = [
    "create_figure",
    "finalize_figure",
    "plot_histogram_scatter",
    "white_low_colormap",
]
