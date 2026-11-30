# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1
# This file continues the work of registry.py. The catalogue finds the Python
# class and parameter directory; this file uses them to create the actual LPM.

"""Construct the actual LPM after :mod:`pyages.lpm.core.registry` found its recipe.

The word *factory* is used in programming for a function whose job is to create
an object. Here the main construction function is :func:`build_lpm`. A user can
give it the public model name without knowing the corresponding Python class or
the location of its parameter sheet.

Continuation of the ``registry.py`` example
-------------------------------------------
The previous file stopped after finding the class and parameter directory::

    "exp_shifted" -> registry.py
                  -> ExponentialShiftedLpm + data_core/data_lpm

This file continues from those two pieces::

    class + parameter directory -> factory.py
                                -> constructed and checked LPM

More concretely, ``build_lpm("exp_shifted")`` performs these steps:

1. ask the catalogue for the class associated with ``"exp_shifted"``;
2. obtain ``ExponentialShiftedLpm`` and the parent directory that contains
   ``exp_shifted/params.yaml``;
3. use that directory to create an ``ExponentialShiftedLpm`` object;
4. during creation, check that the class and ``params.yaml`` describe the same
   parameters, units, and valid value ranges;
5. attach an identity card recording the supplying package, its version, and
   the exact revision of ``params.yaml``;
6. return the ready-to-use model.

The model initially uses the parameter values written as defaults in its Python
class. The YAML ``init`` values are only suggestions for starting calibration;
they replace the current values only when
``lpm.load_initial_parameters()`` is called explicitly.

What this file does not do
--------------------------
It does not choose which LPM is scientifically appropriate, estimate its
parameters from observations, or combine it with a tracer history. It only
coordinates construction so every built-in or separately installed model is
created and documented in the same way.

Typical use::

    from pyages.lpm import build_lpm

    lpm = build_lpm("exp_shifted")
    print(lpm.p)  # Current values used by the model.
    print(lpm.lpm_data_directory)  # Parent directory of exp_shifted/params.yaml.
"""

from __future__ import annotations

import hashlib
from pathlib import Path
from typing import TYPE_CHECKING, Any, Protocol, cast

from pyages.data_io import lpm_params
from pyages.lpm.core.mixture_spec import (
    component_directory_override,
    parse_binary_mixture_spec,
)
from pyages.lpm.core.registry import (
    UnknownLPMType,
    get_lpm_definition,
    is_registered,
    list_available_lpms,
)
from pyages.lpm.extensions import LpmProvenance

if TYPE_CHECKING:
    from pyages.lpm.core.lpm_base import LpmBase
    from pyages.lpm.core.registry import ResolvedLpmDefinition


class _LpmConstructor(Protocol):
    """Describe the minimum information needed to create any LPM.

    Every model may have different scientific parameters, but all of them must
    be constructible when given the root containing their ``params.yaml``. The
    remaining arguments therefore need meaningful defaults in the model class.
    """

    def __call__(self, *, directory_lpm: str | Path) -> LpmBase:
        """Create a model using the already selected parameter-sheet root."""
        ...


def _resolve_directory(
    directory_lpm: str | Path | None,
    default_directory: Path,
) -> Path:
    """Choose where this construction will look for model parameter folders.

    If ``directory_lpm`` is ``C:/study/lpms`` and the model is ``exp``, the
    constructor will later read ``C:/study/lpms/exp/params.yaml``. Supplying an
    chosen directory replaces the one supplied with the model package; the two
    locations are not combined.

    Parameters
    ----------
    directory_lpm : str or Path or None
        Optional override for LPM data directory.

    default_directory : Path
        Parameter root supplied with the selected model code.

    Returns
    -------
    Path
        Effective root expected to contain ``<model-name>/params.yaml``.

    Notes
    -----
    This function only chooses between the two possible directories. File
    existence and all parameter rules are checked during model construction.
    """
    selected = Path(directory_lpm) if directory_lpm is not None else default_directory
    return selected.expanduser().resolve()


def _parameters_sha256(directory: Path, model_name: str) -> str:
    """Return a serial-number-like identifier for the exact parameter sheet.

    Even comments and formatting contribute to this identifier. Two runs with
    the same identifier therefore used byte-for-byte identical files.
    """
    path = directory / model_name / "params.yaml"
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _provenance_for(
    resolved_definition: ResolvedLpmDefinition,
    parameters_sha256: str,
    components: tuple[LpmProvenance, ...] = (),
) -> LpmProvenance:
    """Prepare the identity card attached to a successfully created LPM.

    It records the model name, the package that supplied its code, the package
    version, and the exact parameter-sheet identifier. These details let a
    later reader determine what implementation and settings produced a result.
    """
    return LpmProvenance(
        model_name=resolved_definition.name,
        provider_distribution=resolved_definition.provider_distribution,
        provider_version=resolved_definition.provider_version,
        entry_point_target=resolved_definition.entry_point_target,
        plugin_api_version=resolved_definition.definition.api_version,
        parameters_sha256=parameters_sha256,
        components=components,
    )


def resolve_lpm_parameter_directory(
    lpm_type: str,
    directory_lpm: str | Path | None = None,
) -> Path:
    """Return the root directory that normal model construction would use.

    The result is the parent of the model folder. For ``lpm_type="exp"``, the
    eventual file is ``result / "exp" / "params.yaml"``. This function selects
    the package supplying the model but deliberately does not construct the
    model or prove that the YAML contents agree with its class.

    Parameters
    ----------
    lpm_type : str
        Single accepted built-in or external model name.
    directory_lpm : str, pathlib.Path, or None
        Optional directory chosen by the caller. When omitted, use the
        parameter root supplied with the selected model package.

    Returns
    -------
    pathlib.Path
        Root expected to contain ``<lpm_type>/params.yaml``.

    Notes
    -----
    For an external model, this step loads and checks the installed object that
    the package advertised to PyAges. It does not yet create the model or read
    the contents of the YAML file.
    """
    resolved_definition = get_lpm_definition(lpm_type)
    return _resolve_directory(
        directory_lpm,
        resolved_definition.definition.parameter_directory,
    )


def describe_lpm_provenance(
    lpm_type: str,
    directory_lpm: str | Path | None = None,
) -> LpmProvenance:
    """Describe which code and parameter sheet would be used, without building.

    This answers an origin question such as "which installed package supplies
    ``my_model``, and which ``params.yaml`` would it read?". It does not yet
    prove that the Python class and the contents of that sheet agree; actual
    construction in :func:`build_lpm` performs that final check.

    Parameters
    ----------
    lpm_type : str
        Single accepted built-in or external model name.
    directory_lpm : str, pathlib.Path, or None
        Optional parameter root chosen by the caller.

    Returns
    -------
    LpmProvenance
        Identity card containing the supplying package, the Python object it
        advertised, the extension-format version, and the serial-number-like
        SHA-256 identifier of the selected ``params.yaml``.

    Raises
    ------
    LpmRegistryError
        If model discovery, conflict resolution, loading, or add-on checks fail.
    OSError
        If the effective parameter file cannot be read for hashing.

    Notes
    -----
    This function does not prove that the checked YAML rules agree with the
    model constructor; :func:`build_lpm` performs that final comparison.
    """
    resolved_definition = get_lpm_definition(lpm_type)
    resolved_dir = _resolve_directory(
        directory_lpm,
        resolved_definition.definition.parameter_directory,
    )
    provenance = _provenance_for(
        resolved_definition,
        _parameters_sha256(resolved_dir, resolved_definition.name),
    )
    if lpm_type != "mixture":
        return provenance

    document = lpm_params.load_parameter_document("mixture", resolved_dir)
    spec = parse_binary_mixture_spec(document)
    components = tuple(
        describe_lpm_provenance(
            name,
            component_directory_override(resolved_dir, name),
        )
        for name in spec.component_names
    )
    return _provenance_for(
        resolved_definition,
        provenance.parameters_sha256,
        components,
    )


def build_lpm(
    lpm_type: str,
    directory_lpm: str | Path | None = None,
) -> LpmBase:
    """Create a ready-to-use LPM from its public name.

    This is the normal construction function for both built-in and add-on
    models. It finds exactly one supplying package, chooses the parameter
    directory, constructs the model so names, units, domains, and YAML fields
    are checked, then attaches an identity card for reproducibility.

    The returned model initially contains the defaults written in its Python
    constructor. YAML ``init`` values are calibration starting suggestions; use
    :meth:`LpmBase.load_initial_parameters` when those should replace the
    current values.

    Parameters
    ----------
    lpm_type : str
        Name of LPM to generate (e.g., "ig", "exp", "dirac").
        Use list_available_lpms() to see all available types.
    directory_lpm : str or Path or None
        Optional LPM data directory override.
        Defaults to the directory supplied with the model: PyAges data for a
        built-in model or the external package's data for an add-on.

    Returns
    -------
    LpmBase
        Model in its constructor-default state, bound to and validated against
        the effective ``<lpm_type>/params.yaml`` file. YAML calibration starts
        are available through :meth:`LpmBase.param_init` and can be applied
        explicitly with :meth:`LpmBase.load_initial_parameters`.

    Raises
    ------
    UnknownLPMType
        If the requested LPM type is not registered.
    LpmRegistryError
        If several packages claim the same name or an external add-on cannot
        be loaded or checked.
    FileNotFoundError
        If an explicit parameter-directory override has no model file.
    LPMParamsError
        If the effective parameter document is unreadable or malformed.
    ValueError
        If the document's names or units disagree with the constructor, or a
        supplying package advertised ``lpm_type`` but constructs a differently
        named
        model.

    Notes
    -----
    External code runs only after its model is selected. PyAges then remembers
    the checked definition until the program ends, but every call still returns
    a new model object.

    Examples
    --------
        >>> lpm = build_lpm("ig")
        >>> print(lpm.name)
        ig
        >>> print(lpm.convolution_strategy)
        ConvolutionStrategy.CONTINUOUS
    """
    resolved_definition = get_lpm_definition(lpm_type)
    lpm_class = cast(
        _LpmConstructor,
        resolved_definition.definition.model_class,
    )
    resolved_dir = _resolve_directory(
        directory_lpm,
        resolved_definition.definition.parameter_directory,
    )
    model = lpm_class(directory_lpm=resolved_dir)
    if model.name != lpm_type:
        raise ValueError(
            f"LPM plugin name mismatch: entry point '{lpm_type}' constructed "
            f"a model named '{model.name}'"
        )
    component_provenance_provider = getattr(model, "component_provenance", None)
    components: tuple[LpmProvenance, ...] = ()
    if callable(component_provenance_provider):
        raw_components = tuple(cast(Any, component_provenance_provider)())
        if any(not isinstance(item, LpmProvenance) for item in raw_components):
            raise ValueError(
                f"LPM '{lpm_type}' returned incomplete component provenance"
            )
        components = cast(tuple[LpmProvenance, ...], raw_components)
    provenance = _provenance_for(
        resolved_definition,
        model._parameter_document_sha256,
        components,
    )
    model._attach_provenance(provenance)
    return model


def build_random_lpm(
    lpm_type: str,
    rng: Any | None = None,
    directory_lpm: str | Path | None = None,
) -> LpmBase:
    """Create an LPM, then choose random values inside its search ranges.

    This is useful for tests or exploratory starting points. It first performs
    normal model construction and validation, then independently selects one
    value inside each calibration interval.

    Parameters
    ----------
    lpm_type : str
        Name of LPM to generate.
    rng : numpy.random.Generator, optional
        Random number generator used for sampling.
    directory_lpm : str or Path or None
        Optional LPM data directory override.

    Returns
    -------
    LpmBase
        New model with random parameters and an attached construction identity
        card.

    Notes
    -----
    The draw is operational initialization, not a draw from the optional
    scientific prior stored in ``params.yaml``. Pass a seeded NumPy generator
    when reproducibility is required.
    """
    # Validate the ordinary model first; only then replace its current values.
    lpm = build_lpm(lpm_type, directory_lpm)
    lpm.random_uniform(rng)
    return lpm


__all__ = [
    "build_lpm",
    "build_random_lpm",
    "describe_lpm_provenance",
    "resolve_lpm_parameter_directory",
    "UnknownLPMType",
    "list_available_lpms",
    "is_registered",
]
