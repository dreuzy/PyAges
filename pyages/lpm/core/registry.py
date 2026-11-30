# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Connect each public LPM name to the Python class that implements it.

A user asks for a model with a short name such as ``exp_shifted`` or ``ig``.
The object called a *registry* in the code acts like a catalogue: it knows which
Python class provides that name and where the accompanying parameter sheet
lives. A class is the Python recipe used to construct a model.

The complete hand-off can be read as::

    "exp_shifted" -> registry.py -> class + parameter directory
                  -> factory.py  -> constructed LPM

Concrete example
----------------
When another part of PyAges calls ``build_lpm("exp_shifted")``:

1. the file ``models/exponential_shifted.py`` has already associated the name
   ``"exp_shifted"`` with the class ``ExponentialShiftedLpm``;
2. :func:`get_lpm_definition` returns that class, the parent directory of
   ``exp_shifted/params.yaml``, and the PyAges version;
3. ``factory.py`` creates the model from those pieces;
4. only then does the model read and check its parameter sheet.

This file therefore performs the catalogue work. It does **not** calculate the
probability density or the fraction of water below an age, read the contents of
``params.yaml``, calibrate a model, or combine the model with a tracer history.

Built-in and external models
----------------------------
Models shipped with PyAges associate their class with a name by placing
``@register_lpm("model_name")`` immediately above the class definition. This
``@...`` line is called a *decorator*: Python runs it when the model file is
loaded.

A separately installed package can advertise another model through an
installation marker named ``pyages.lpms``. Python calls such a marker an
*entry point*. The external package is often called a *plugin*; here that
simply means an add-on installed separately from PyAges. PyAges can list its
advertised name without running its model code. It loads the add-on only when a
user actually chooses that model.

One name must have one clear owner. If two installed packages both claim
``my_model``, PyAges reports the conflict instead of choosing one according to
installation order, which would make scientific results unpredictable.
"""

from __future__ import annotations

import importlib
import inspect
import pkgutil
import re
from dataclasses import dataclass
from importlib import metadata
from pathlib import Path
from typing import TYPE_CHECKING, Callable, Literal, TypeVar, cast

from pyages import __version__
from pyages._extension_catalog import (
    ExtensionCatalog,
    ExternalProvider,
)
from pyages.config.paths import DIRECTORY_LPM_DATA
from pyages.lpm.extensions import (
    LPM_ENTRY_POINT_GROUP,
    LPM_PLUGIN_API_VERSION,
    LpmDefinition,
)

if TYPE_CHECKING:
    from pyages.lpm.core.lpm_base import LpmBase


RegisteredLpm = TypeVar("RegisteredLpm")
# The variable name uses the usual programming term "canonical". In the prose
# below, this simply means the single spelling that PyAges accepts.
_CANONICAL_NAME = re.compile(r"^[a-z][a-z0-9_]*$")


@dataclass(frozen=True, slots=True)
class LpmCatalogItem:
    """Describe one model name visible in the current PyAges installation.

    This is a catalogue row, not a constructed LPM. It can say that a name is
    available, invalid, or claimed by several packages before any external
    model code is executed.

    For example, the built-in model might produce a row equivalent to::

        LpmCatalogItem(
            name="exp_shifted",
            status="available",
            providers=("pyages 1.2.3 (built-in)",),
            targets=("pyages.lpm.models.exponential_shifted:ExponentialShiftedLpm",),
            built_in=True,
        )

    This row answers "where would the model come from?". It is not the model
    itself and contains no parameter values.

    Parameters
    ----------
    name : str
        Entry-point or built-in registration name.
    status : {"available", "conflict", "invalid"}
        Whether the name has one unambiguous advertisement, several competing
        packages, or an invalid spelling. The required spelling starts with a
        lowercase letter and then uses only lowercase letters, digits, and
        underscores, as in ``exp_shifted``. External code is not loaded yet.
    providers : tuple of str
        Human-readable package names and versions claiming the name.
    targets : tuple of str
        Corresponding Python addresses, written ``module:object``, or built-in
        class addresses.
    built_in : bool
        Whether PyAges itself is one of the supplying packages.

    Notes
    -----
    Catalogue rows intentionally contain only names, versions, and addresses.
    They are safe for ``pyages list lpms`` even when an installed add-on cannot
    be loaded.
    """

    name: str
    status: Literal["available", "conflict", "invalid"]
    providers: tuple[str, ...]
    targets: tuple[str, ...]
    built_in: bool


@dataclass(frozen=True, slots=True)
class ResolvedLpmDefinition:
    """Give the factory everything needed after one model name is selected.

    The record identifies the class to construct, its parameter-sheet root, and
    the package and version supplying it. The construction function uses these
    facts to build the LPM and record a reproducible identity card.

    Compared with :class:`LpmCatalogItem`, this is the usable result: an
    external class has now been loaded and checked, or a built-in class has
    been found. The LPM itself has still not been constructed.
    """

    name: str
    definition: LpmDefinition
    provider_distribution: str
    provider_version: str
    entry_point_target: str | None


# The catalogue keeps three different stages separate:
#
# * builtins: actual classes shipped inside PyAges;
# * external: installed advertisements whose model code has not yet run;
# * loaded: definitions already loaded and checked after a model was selected.
#
# Keeping external advertisements separate lets "pyages list lpms" remain
# useful even if one optional package is broken.
_catalog = ExtensionCatalog[type, ResolvedLpmDefinition](
    builtin_provider=lambda _name, _model: f"pyages {__version__} (built-in)",
    builtin_target=lambda _name, model: f"{model.__module__}:{model.__qualname__}",
)
_LPM_REGISTRY = cast("dict[str, type[LpmBase]]", _catalog.builtins)
_EXTERNAL_CANDIDATES = _catalog.external
_LOADED_DEFINITIONS = _catalog.loaded
_builtins_discovered = False


class LpmRegistryError(ValueError):
    """Common error type for failures while finding an LPM implementation.

    Calling code may catch this class when it wants to handle unknown names,
    packages claiming the same name, loading failures, and invalid definitions
    in the same place.
    """


class UnknownLPMType(LpmRegistryError):
    """Report that no built-in model or installed package advertises a name.

    The message includes the conflict-free names visible in the current
    installation so a command-line or Python user can correct the requested
    name.
    """


class LpmNameConflict(LpmRegistryError):
    """Report several installed packages claiming the same model name.

    PyAges does not select a winner implicitly because installation order is
    not a reliable or scientifically meaningful precedence rule.
    """


class LpmPluginLoadError(LpmRegistryError):
    """Report a problem while loading the Python object for one selected add-on.

    Listing the advertised names does not load their code. This error is raised
    only when a caller selects this particular model.
    """


class InvalidLpmPlugin(LpmRegistryError):
    """Report an add-on that does not satisfy the published extension rules.

    Typical causes are a mismatched model name, a class that is not based on
    ``LpmBase``, or a missing parameter directory.
    """


def _validate_canonical_name(name: str) -> None:
    """Require one unambiguous spelling wherever an LPM name appears.

    The single accepted spelling starts with a lowercase letter and then
    contains only lowercase letters, digits, or underscores. Python commonly
    calls this style ``snake_case``. Using one spelling for catalogue keys,
    YAML directories, configuration, and installed-package information
    prevents ``Exp-Shifted``, ``exp shifted``, and ``exp_shifted`` from being
    mistaken for different or equivalent models in different places.

    Raises
    ------
    ValueError
        If ``name`` does not follow the lowercase-and-underscores rule above.
    """
    if not isinstance(name, str) or _CANONICAL_NAME.fullmatch(name) is None:
        raise ValueError(
            "LPM names must use snake_case: a lowercase letter followed by "
            "lowercase letters, digits, or underscores"
        )


def register_lpm(
    name: str,
) -> Callable[[type[RegisteredLpm]], type[RegisteredLpm]]:
    """Associate a built-in model class with its public configuration name.

    The relevant part of the shifted-exponential file looks like::

        @register_lpm("exp_shifted")
        class ExponentialShiftedLpm(LpmScipy):
            ...

    When Python loads that file, the ``@register_lpm(...)`` line stores the
    association ``"exp_shifted" -> ExponentialShiftedLpm`` in this catalogue.
    A later call to ``build_lpm("exp_shifted")`` can then find the class without
    knowing its file or class name.

    Parameters
    ----------
    name : str
        Single accepted public model name. The same name must be used by the model
        constructor and its ``data_core/data_lpm/<name>/params.yaml`` path.

    Returns
    -------
    callable
        A function used by the ``@...`` line. It stores the class in the
        catalogue, then returns the same class unchanged.

    Raises
    ------
    ValueError
        If the name is invalid or another class already owns it.

    Notes
    -----
    External packages do not call this class marker. They advertise an
    :class:`~pyages.lpm.extensions.LpmDefinition` through the installed
    ``pyages.lpms`` marker, so PyAges can list names without loading external
    code and can report conflicts explicitly.
    """
    _validate_canonical_name(name)

    def decorator(cls: type[RegisteredLpm]) -> type[RegisteredLpm]:
        """Place the model class in the built-in catalogue under ``name``.

        Loading the same class twice is harmless. A different class using the
        same name raises immediately: the model selected by a user must not
        depend on which file happened to load first.
        """
        existing = _LPM_REGISTRY.get(name)
        if existing is not None and existing is not cls:
            raise ValueError(
                f"LPM name '{name}' is already registered to {existing.__name__}. "
                f"Cannot register {cls.__name__} with the same name."
            )
        _LPM_REGISTRY[name] = cast("type[LpmBase]", cls)
        return cls

    return decorator


def _discover_builtins() -> None:
    """Load every built-in model file once so its ``@register_lpm`` line runs.

    Merely having a Python file on disk does not execute the class marker shown
    above. This function visits the files in ``pyages/lpm/models`` so names such
    as ``exp``, ``exp_shifted``, and ``dirac`` enter the catalogue.
    """
    global _builtins_discovered
    if _builtins_discovered:
        return
    import pyages.lpm.models as models_package

    for _, module_name, _ in pkgutil.iter_modules(models_package.__path__):
        importlib.import_module(f"pyages.lpm.models.{module_name}")
    _builtins_discovered = True


def _installed_entry_points() -> tuple[metadata.EntryPoint, ...]:
    """Return installed markers advertising external LPM packages."""
    return tuple(metadata.entry_points(group=LPM_ENTRY_POINT_GROUP))


def _discover_entry_points() -> None:
    """Remember external advertisements without yet running their model code.

    Grouping them by name reveals competing packages before either package is
    trusted to construct a scientific model. At this stage PyAges stores only
    facts provided during installation: model name, package, version, and the
    Python address to load later.
    """
    _catalog.discover_entry_points(_installed_entry_points())


def discover_lpms() -> None:
    """Collect the built-in and externally advertised LPM names.

    This function performs two deliberately different actions:

    1. it loads PyAges's own model files so their ``@register_lpm`` lines run;
    2. it reads the installed advertisements for external models but does not
       load those models.

    External code is loaded later by :func:`get_lpm_definition`, and only for
    the particular model selected by the user.
    """
    _discover_builtins()
    _discover_entry_points()


def _providers_for(name: str) -> tuple[str, ...]:
    """Return display labels for every package supplying a model name."""
    return _catalog.providers_for(name)


def _targets_for(name: str) -> tuple[str, ...]:
    """Return the Python addresses matching the supplying-package labels."""
    return _catalog.targets_for(name)


def _has_conflict(name: str) -> bool:
    """Return whether more than one installed package claims ``name``."""
    return _catalog.has_conflict(name)


def list_lpm_catalog() -> list[LpmCatalogItem]:
    """Return every advertised name, including conflicts and invalid spellings.

    Each name receives one of three plain statuses:

    * ``available``: exactly one package supplies a correctly spelled name;
    * ``conflict``: several packages claim the same correctly spelled name;
    * ``invalid``: the name does not follow the lowercase spelling rule.

    Returns
    -------
    list of LpmCatalogItem
        One row per distinct advertised name. External targets remain unloaded.

    Notes
    -----
    Unlike :func:`list_available_lpms`, this diagnostic view preserves invalid
    names and conflicts so the CLI can explain why they are unavailable.
    """
    discover_lpms()
    names = _catalog.names()
    items: list[LpmCatalogItem] = []
    for name in names:
        # A catalogue entry can fail for its spelling or because two packages
        # claim it. Only a correctly spelled, uniquely supplied name is usable.
        valid_name = _CANONICAL_NAME.fullmatch(name) is not None
        status: Literal["available", "conflict", "invalid"]
        if not valid_name:
            status = "invalid"
        elif _has_conflict(name):
            status = "conflict"
        else:
            status = "available"
        items.append(
            LpmCatalogItem(
                name=name,
                status=status,
                providers=_providers_for(name),
                targets=_targets_for(name),
                built_in=name in _LPM_REGISTRY,
            )
        )
    return items


def list_available_lpms() -> list[str]:
    """Return the sorted model names that a user can safely select.

    Reading this list imports built-in modules but does not load external
    model code. Invalid and disputed names are omitted; the more detailed
    :func:`list_lpm_catalog` still shows them and explains their status.
    """
    return [item.name for item in list_lpm_catalog() if item.status == "available"]


def _unknown_lpm(name: str) -> UnknownLPMType:
    """Explain that a requested name is unknown and show valid alternatives."""
    available = ", ".join(list_available_lpms())
    return UnknownLPMType(
        f"Unknown LPM type: '{name}'. Available types: {available or '(none)'}"
    )


def _validate_external_definition(
    name: str,
    candidate: ExternalProvider,
    loaded: object,
) -> ResolvedLpmDefinition:
    """Check that an external package supplies a constructible LPM and its data.

    After loading the selected external object, PyAges checks four concrete
    requirements:

    1. the object is an :class:`LpmDefinition` information sheet;
    2. it follows the extension-rules version understood by this PyAges;
    3. its model class is based on :class:`LpmBase` and can be constructed with
       the parameter parent directory;
    4. that directory contains ``<name>/params.yaml``.

    The contents of the YAML file are checked later, when the model is actually
    constructed, exactly as for a built-in model.

    Raises
    ------
    InvalidLpmPlugin
        If the external package misses any required element.
    """
    from pyages.lpm.core.lpm_base import LpmBase

    # The installed address must lead to the small LpmDefinition information
    # sheet, not directly to a class, function, or already constructed model.
    if not isinstance(loaded, LpmDefinition):
        raise InvalidLpmPlugin(
            f"LPM plugin '{name}' from {candidate.distribution} must expose "
            "an instance of pyages.lpm.extensions.LpmDefinition"
        )
    if (
        type(loaded.api_version) is not int
        or loaded.api_version != LPM_PLUGIN_API_VERSION
    ):
        raise InvalidLpmPlugin(
            f"LPM plugin '{name}' uses api_version={loaded.api_version}; "
            f"PyAges supports api_version={LPM_PLUGIN_API_VERSION}"
        )
    # The supplied class must answer the common scientific questions defined by
    # LpmBase, and it must be complete rather than only a partial base class.
    if not isinstance(loaded.model_class, type) or not issubclass(
        loaded.model_class, LpmBase
    ):
        raise InvalidLpmPlugin(
            f"LPM plugin '{name}' model_class must inherit from LpmBase"
        )
    if inspect.isabstract(loaded.model_class):
        raise InvalidLpmPlugin(f"LPM plugin '{name}' model_class must be concrete")

    # PyAges must be able to create the model after choosing only its parameter
    # parent directory; all scientific parameters therefore need defaults.
    parameter_directory = Path(loaded.parameter_directory)
    try:
        inspect.signature(loaded.model_class).bind(directory_lpm=parameter_directory)
    except (TypeError, ValueError) as exc:
        raise InvalidLpmPlugin(
            f"LPM plugin '{name}' model_class must be constructible with only "
            "the keyword argument directory_lpm"
        ) from exc
    # Check that the advertised directory has the expected file layout. The
    # scientific contents of the file are checked during model construction.
    parameter_file = parameter_directory / name / "params.yaml"
    if not parameter_file.is_file():
        raise InvalidLpmPlugin(
            f"LPM plugin '{name}' parameter file is missing: {parameter_file}"
        )
    return ResolvedLpmDefinition(
        name=name,
        definition=loaded,
        provider_distribution=candidate.distribution,
        provider_version=candidate.version,
        entry_point_target=candidate.target,
    )


def get_lpm_definition(name: str) -> ResolvedLpmDefinition:
    """Find the single class and parameter root belonging to a model name.

    This is the main lookup used by ``factory.py``. It proceeds in this order:

    1. collect all built-in names and installed external advertisements;
    2. reject an invalid spelling, an unknown name, or a name claimed twice;
    3. reuse an already checked definition when the same model was requested
       earlier in this program;
    4. for a built-in name, return the registered class and PyAges data root;
    5. for an external name, load only that add-on and apply the four checks in
       :func:`_validate_external_definition`.

    The result tells the construction function what to build. No LPM object has
    yet been created, and no YAML contents have yet been read.

    Parameters
    ----------
    name : str
        Single accepted model name used in configuration and ``build_lpm``.

    Returns
    -------
    ResolvedLpmDefinition
        Checked definition plus supplying package, version, and Python address.

    Raises
    ------
    UnknownLPMType
        If no single package advertises ``name`` or its spelling is invalid.
    LpmNameConflict
        If several installed packages claim the same name.
    LpmPluginLoadError
        If loading the selected external Python object raises an exception.
    InvalidLpmPlugin
        If the loaded object does not satisfy the published extension rules.
    """
    # Fill the catalogue before trying to answer the lookup.
    discover_lpms()

    # Reject spelling mistakes and ambiguous ownership before loading any
    # external model code.
    if _CANONICAL_NAME.fullmatch(name) is None:
        raise _unknown_lpm(name)
    if _has_conflict(name):
        providers = ", ".join(_providers_for(name))
        raise LpmNameConflict(
            f"LPM name '{name}' is provided more than once: {providers}. "
            "Uninstall or rename one provider; PyAges will not choose silently."
        )
    # If this model was already selected earlier in the same program, its
    # checked definition can be reused.
    cached = _LOADED_DEFINITIONS.get(name)
    if cached is not None:
        return cached

    # Built-in names already point to real classes; wrap the class and PyAges's
    # parameter root in the same result format used for external models.
    built_in = _LPM_REGISTRY.get(name)
    if built_in is not None:
        resolved = ResolvedLpmDefinition(
            name=name,
            definition=LpmDefinition(
                model_class=built_in,
                parameter_directory=DIRECTORY_LPM_DATA,
                api_version=LPM_PLUGIN_API_VERSION,
            ),
            provider_distribution="pyages",
            provider_version=__version__,
            entry_point_target=None,
        )
        _LOADED_DEFINITIONS[name] = resolved
        return resolved

    # No built-in class matched. Load the one external advertisement that
    # survived the unknown-name and conflict checks above.
    candidates = _EXTERNAL_CANDIDATES.get(name, ())
    if not candidates:
        raise _unknown_lpm(name)
    candidate = candidates[0]
    try:
        loaded = candidate.entry_point.load()
    except Exception as exc:
        raise LpmPluginLoadError(
            f"Could not load LPM plugin '{name}' from "
            f"{candidate.distribution} ({candidate.target}): {exc}"
        ) from exc
    resolved = _validate_external_definition(name, candidate, loaded)
    _LOADED_DEFINITIONS[name] = resolved
    return resolved


def is_registered(name: str) -> bool:
    """Return whether a user can select ``name`` without ambiguity.

    A duplicate or malformed advertisement returns ``False`` even though it is
    visible in the diagnostic catalogue. External target code is not loaded.
    """
    return name in list_available_lpms()


def _reset_registry_state_for_tests() -> None:
    """Forget external-package information and loaded definitions during tests.

    Built-in registrations remain because their modules stay imported and
    decorators will not run again. This private hook must not be used as a
    way to refresh add-ons in a running program; restart the program after
    changing installed-package markers.
    """
    _catalog.reset_external()


__all__ = [
    "InvalidLpmPlugin",
    "LpmCatalogItem",
    "LpmNameConflict",
    "LpmPluginLoadError",
    "LpmRegistryError",
    "ResolvedLpmDefinition",
    "UnknownLPMType",
    "discover_lpms",
    "get_lpm_definition",
    "is_registered",
    "list_available_lpms",
    "list_lpm_catalog",
    "register_lpm",
]
