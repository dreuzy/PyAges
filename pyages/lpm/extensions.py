# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Define the small information sheet required from an external LPM package.

An installed package can add a model to PyAges without modifying PyAges itself.
It advertises a public model name and supplies three facts: the Python class
implementing the LPM, the root containing its ``params.yaml``, and the version
of the extension agreement it follows.

Such an optional external package is often called a *plugin* in Python. Here it
simply means an add-on installed separately from PyAges. An *entry point* is the
small installation marker through which that package tells PyAges which Python
object describes its model.

Discovery, conflict handling, construction, and scientific checks remain
PyAges responsibilities. The external package therefore declares what it
provides without deciding how PyAges should trust or run it.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Final

LPM_ENTRY_POINT_GROUP: Final = "pyages.lpms"
LPM_PLUGIN_API_VERSION: Final = 1


@dataclass(frozen=True, slots=True)
class LpmDefinition:
    """Identify the class and parameter sheets supplied by an external model.

    An external package creates one instance and advertises it under its model's
    public name. This record contains facts only; PyAges remains responsible for
    checking the model and recording its origin.

    Parameters
    ----------
    model_class : type
        Concrete ``LpmBase`` subclass. Its constructor must be callable with
        only the keyword argument ``directory_lpm``; all scientific parameters
        therefore need defaults.
    parameter_directory : str or pathlib.Path
        Root directory containing ``<entry-point-name>/params.yaml``.
    api_version : int, default=1
        Version of the PyAges extension rules followed by the package.

    Notes
    -----
    ``parameter_directory`` names the root, not the model-specific directory.
    For an entry point named ``my_model``, PyAges expects the file
    ``parameter_directory / "my_model" / "params.yaml"``.

    The path is immediately converted to one stable absolute location, but its
    meaning is checked only when the advertised object is loaded. As a result,
    merely listing installed models never runs external model code.
    A relative path is resolved against the current working directory at
    definition construction time. Packages should therefore anchor data paths
    to ``Path(__file__).parent`` rather than rely on the caller's directory.
    """

    model_class: type[Any]
    parameter_directory: Path
    api_version: int = LPM_PLUGIN_API_VERSION

    def __post_init__(self) -> None:
        """Turn the supplied parameter root into one stable absolute location.

        The model catalogue performs the substantive checks when a user selects the
        model. Resolving the path now prevents a later change of working folder
        from making the same add-on point to different parameter sheets.
        """
        parameter_directory = Path(self.parameter_directory).expanduser().resolve()
        object.__setattr__(self, "parameter_directory", parameter_directory)


@dataclass(frozen=True, slots=True)
class LpmProvenance:
    """Record the identity card of the code and settings used for one LPM.

    A results manifest can retain this record so a later reader knows which
    package version implemented the model and which exact parameter sheet
    accompanied it.

    Parameters
    ----------
    model_name : str
        Single accepted name passed to :func:`pyages.lpm.build_lpm`.
    provider_distribution : str
        Name of the installed package supplying the code, or ``"pyages"`` for
        a built-in model.
    provider_version : str
        Version reported by the supplying package.
    entry_point_target : str or None
        ``module:object`` address advertised by an external package through its
        installation marker. Built-in models use ``None``.
    plugin_api_version : int
        Version of the external-LPM extension rules used for construction.
    parameters_sha256 : str
        Serial-number-like SHA-256 identifier of the exact ``params.yaml`` file.
    components : tuple of LpmProvenance, default=()
        Ordered child identity cards for a composite LPM. Ordinary models keep
        this empty and retain the historical flat dictionary representation.

    Notes
    -----
    This record cannot be changed after creation. The construction function
    attaches it after all checks pass. Result summaries can write it out so a
    user-selected parameter file remains distinguishable from the default one.
    An exact copy intentionally receives the same identifier.
    """

    model_name: str
    provider_distribution: str
    provider_version: str
    entry_point_target: str | None
    plugin_api_version: int
    parameters_sha256: str
    components: tuple[LpmProvenance, ...] = ()

    def as_dict(self) -> dict[str, Any]:
        """Return a plain copy suitable for writing into a results manifest.

        Returns
        -------
        dict
            Plain values suitable for writing into a result summary. Changing
            the returned dictionary cannot modify the original record.
        """
        payload: dict[str, Any] = {
            "model_name": self.model_name,
            "provider_distribution": self.provider_distribution,
            "provider_version": self.provider_version,
            "entry_point_target": self.entry_point_target,
            "plugin_api_version": self.plugin_api_version,
            "parameters_sha256": self.parameters_sha256,
        }
        if self.components:
            payload["components"] = [item.as_dict() for item in self.components]
        return payload


__all__ = [
    "LPM_ENTRY_POINT_GROUP",
    "LPM_PLUGIN_API_VERSION",
    "LpmDefinition",
    "LpmProvenance",
]
