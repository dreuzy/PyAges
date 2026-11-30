# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Read the fixed component identities of a binary LPM mixture.

The ordinary parameter schema describes numeric calibration parameters.  A
mixture additionally needs two fixed model names, which are scientific state
but are not numbers to calibrate.  Keeping that small piece of parsing here
lets construction and provenance use exactly the same interpretation.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from pyages.data_io import lpm_params


@dataclass(frozen=True, slots=True)
class BinaryMixtureSpec:
    """Identify the first and second component of one binary mixture."""

    first: str
    second: str

    @property
    def component_names(self) -> tuple[str, str]:
        """Return component names in the order associated with ``weight``."""
        return self.first, self.second


def parse_binary_mixture_spec(document: Mapping[str, Any]) -> BinaryMixtureSpec:
    """Validate and return the non-numeric ``mixture`` YAML section.

    The expected representation is ``mixture.components: [first, second]``.
    Nested mixtures are deliberately excluded from the first implementation;
    every component must be an ordinary registered LPM.
    """
    section = document.get("mixture")
    if not isinstance(section, Mapping):
        raise lpm_params.LPMParamsError(
            "mixture: params.yaml must define a 'mixture' mapping"
        )
    components = section.get("components")
    if not isinstance(components, (list, tuple)) or len(components) != 2:
        raise lpm_params.LPMParamsError(
            "mixture: mixture.components must contain exactly two model names"
        )
    normalized: list[str] = []
    for index, value in enumerate(components, start=1):
        if not isinstance(value, str) or not value.strip():
            raise lpm_params.LPMParamsError(
                f"mixture: component #{index} must be a non-empty model name"
            )
        name = value.strip()
        if name == "mixture":
            raise lpm_params.LPMParamsError(
                "mixture: nested mixtures are not supported"
            )
        normalized.append(name)
    return BinaryMixtureSpec(normalized[0], normalized[1])


def component_directory_override(root: Path, component_name: str) -> Path | None:
    """Use ``root`` for a component only when its parameter sheet is present.

    A study directory may contain both the mixture sheet and component sheets.
    If a component is absent there, its supplying package retains responsibility
    for its own default parameters (important for external LPM extensions).
    """
    if (root / component_name / "params.yaml").is_file():
        return root
    return None


__all__ = [
    "BinaryMixtureSpec",
    "component_directory_override",
    "parse_binary_mixture_spec",
]
