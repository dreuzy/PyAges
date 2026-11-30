# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Provide the catalogue machinery shared by LPMs and tracers.

Why this file is at the package root
------------------------------------
Both :mod:`pyages.lpm.core.registry` and :mod:`pyages.tracer.registry` must
answer the same practical questions:

* Which names are built into PyAges?
* Which names are advertised by separately installed packages?
* Do two packages claim the same name?
* Has an external definition already been loaded and checked?

This root-level file implements those common catalogue operations once. The LPM
and tracer catalogues still decide their own accepted spellings, scientific
checks, error messages, and construction rules.

Concrete example
----------------
Suppose PyAges contains a built-in LPM named ``exp`` and an installed package
advertises ``my_lpm``. The catalogue keeps them in two different collections:

* ``builtins["exp"]`` contains the object already supplied by PyAges;
* ``external["my_lpm"]`` contains only the package's advertisement.

Listing names can use this information without running ``my_lpm`` code. Only
when a user selects that model does its registry load the advertised Python
object, check it, and place the result in ``loaded["my_lpm"]``.

Terms used below
----------------
An *entry point* is an installation marker through which another package
advertises a Python object. *Package information*—called *metadata* by Python—
includes its name, version, and advertised address. A *provider* in variable
names simply means the package supplying an implementation.

This file organizes advertisements and detects conflicts. It does not decide
whether an LPM or tracer is scientifically valid and does not construct one.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable
from dataclasses import dataclass
from importlib import metadata
from typing import Generic, TypeVar

BuiltinT = TypeVar("BuiltinT")
ResolvedT = TypeVar("ResolvedT")


@dataclass(frozen=True, slots=True)
class ExternalProvider:
    """Remember one external advertisement without running the external code.

    ``entry_point`` is the installed marker, ``distribution`` is the supplying
    package name, and ``version`` is that package's version. The record can be
    displayed in a catalogue or conflict message before its Python object is
    loaded.
    """

    entry_point: metadata.EntryPoint
    distribution: str
    version: str

    @property
    def target(self) -> str:
        """Return the advertised ``module:object`` Python address.

        Reading this text does not import the module or run external code.
        """
        return self.entry_point.value


def distribution_identity(entry_point: metadata.EntryPoint) -> tuple[str, str]:
    """Read the supplying package name and version from an installed marker.

    Some artificial or incomplete markers—particularly in tests—have no
    associated package information. In that case the function returns
    ``("unknown", "unknown")`` so the catalogue remains usable and honest about
    the missing details.
    """
    distribution = getattr(entry_point, "dist", None)
    if distribution is None:
        return "unknown", "unknown"
    name = distribution.metadata.get("Name") or getattr(distribution, "name", None)
    version = getattr(distribution, "version", None)
    return str(name or "unknown"), str(version or "unknown")


class ExtensionCatalog(Generic[BuiltinT, ResolvedT]):
    """Keep built-in objects, external advertisements, and checked results.

    One instance serves one family, such as LPMs or tracers. It deliberately
    separates three stages:

    * :attr:`builtins` contains objects already supplied by PyAges;
    * :attr:`external` contains advertisements whose code has not been loaded;
    * :attr:`loaded` contains external definitions already loaded and checked
      by the family-specific registry.

    ``equivalence_key`` defines when two spellings count as the same name. LPM
    names use exact spelling. Tracer names ignore letter case, so for example
    ``CFC11`` and ``cfc11`` cannot silently select different packages.
    """

    def __init__(
        self,
        *,
        equivalence_key: Callable[[str], str] = lambda name: name,
        builtin_provider: Callable[[str, BuiltinT], str],
        builtin_target: Callable[[str, BuiltinT], str],
        external_provider: Callable[[str, ExternalProvider], str] = (
            lambda _name, candidate: f"{candidate.distribution} {candidate.version}"
        ),
    ) -> None:
        """Create an empty catalogue and define how it compares and displays names.

        Parameters
        ----------
        equivalence_key
            Function that turns a name into the form used for comparisons. The
            default keeps the exact spelling.
        builtin_provider
            Function that creates a readable package label for a built-in item.
        builtin_target
            Function that creates a readable Python address for a built-in item.
        external_provider
            Function that creates a readable package label for an external
            advertisement. By default it combines package name and version.
        """
        self.builtins: dict[str, BuiltinT] = {}
        self.external: dict[str, list[ExternalProvider]] = {}
        self.loaded: dict[str, ResolvedT] = {}
        self.entry_points_discovered = False
        self._equivalence_key = equivalence_key
        self._builtin_provider = builtin_provider
        self._builtin_target = builtin_target
        self._external_provider = external_provider

    def discover_entry_points(
        self,
        entry_points: Iterable[metadata.EntryPoint],
    ) -> None:
        """Read installed advertisements once, without loading their Python code.

        Advertisements are grouped by public name. Keeping several entries
        under the same name is intentional: the family-specific registry can
        then report a conflict rather than selecting a package by installation
        order. Later calls do nothing until :meth:`reset_external` is used.
        """
        if self.entry_points_discovered:
            return
        candidates: dict[str, list[ExternalProvider]] = {}
        for entry_point in entry_points:
            provider, version = distribution_identity(entry_point)
            candidates.setdefault(entry_point.name, []).append(
                ExternalProvider(entry_point, provider, version)
            )
        self.external.clear()
        self.external.update(candidates)
        self.entry_points_discovered = True

    def spellings_for(self, name: str) -> tuple[str, ...]:
        """Return all spellings that the comparison rule treats like ``name``.

        With case-insensitive tracer names, asking about ``"cfc11"`` could
        return both ``("CFC11", "cfc11")``. With exact LPM names, normally only
        the requested spelling is returned.
        """
        key = self._equivalence_key(name)
        return tuple(
            candidate
            for candidate in set(self.builtins) | set(self.external)
            if self._equivalence_key(candidate) == key
        )

    def providers_for(self, name: str) -> tuple[str, ...]:
        """Return readable labels for every package supplying this name."""
        providers: list[str] = []
        for spelling in sorted(self.spellings_for(name)):
            if spelling in self.builtins:
                providers.append(
                    self._builtin_provider(spelling, self.builtins[spelling])
                )
            providers.extend(
                self._external_provider(spelling, candidate)
                for candidate in self.external.get(spelling, ())
            )
        return tuple(providers)

    def targets_for(self, name: str) -> tuple[str, ...]:
        """Return Python addresses in the same order as :meth:`providers_for`."""
        targets: list[str] = []
        for spelling in sorted(self.spellings_for(name)):
            if spelling in self.builtins:
                targets.append(self._builtin_target(spelling, self.builtins[spelling]))
            targets.extend(
                candidate.target for candidate in self.external.get(spelling, ())
            )
        return tuple(targets)

    def has_conflict(self, name: str) -> bool:
        """Return whether more than one package supplies this effective name."""
        count = sum(
            int(spelling in self.builtins) + len(self.external.get(spelling, ()))
            for spelling in self.spellings_for(name)
        )
        return count > 1

    def names(self) -> tuple[str, ...]:
        """Return every distinct spelling in one stable, reproducible order."""
        return tuple(
            sorted(
                set(self.builtins) | set(self.external),
                key=lambda item: (self._equivalence_key(item), item),
            )
        )

    def reset_external(self) -> None:
        """Forget external advertisements and checks, but keep built-in objects.

        This operation mainly supports isolated tests. Normal applications
        should restart after installing or removing an extension package.
        """
        self.external.clear()
        self.loaded.clear()
        self.entry_points_discovered = False


__all__ = ["ExtensionCatalog", "ExternalProvider", "distribution_identity"]
