# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# SPDX-License-Identifier: CECILL-2.1

"""Data-only definition advertised through the ``pyages.tracers`` group."""

from importlib.resources import files
from pathlib import Path

from pyages.tracer import TracerDefinition

DATA_DIRECTORY = Path(str(files(__package__) / "data_tracer"))
definition = TracerDefinition(data_directory=DATA_DIRECTORY, api_version=1)

__all__ = ["definition"]
