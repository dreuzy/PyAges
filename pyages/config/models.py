# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Expose the stable configuration-model facade used throughout PyAges.

The concrete schemas are grouped internally by responsibility: calibration
controls shared by all workflows, single-date workflow sections, and temporal
workflow sections. Callers continue to import every supported model from this
module, so the split adds no second configuration vocabulary or import path.
"""

from pyages.config._models_calibration import (
    DeterministicInversionCfg,
    MetropolisHastingsCfg,
    MHDiagnosticsCfg,
    MHInitializationCfg,
    MHProposalCfg,
    MHProposalTuningCfg,
    MHTemperedFallbackCfg,
    SimplexCfg,
    TracerSourceCfg,
)
from pyages.config._models_cli import CliCheckParams, CliRunParams, SystemCheckConfig
from pyages.config._models_single_date import (
    SingleDateCalibrationCfg,
    SingleDateConfig,
    SingleDateDataCfg,
    SingleDateLpmCfg,
    SingleDateObjectiveCfg,
    SingleDateOutputCfg,
    SingleDateReachableCfg,
    SingleDateRunCfg,
    SingleDateWorkflowCfg,
)
from pyages.config._models_temporal import (
    TEMPORAL_VALID_MODES,
    TemporalCalibrationCfg,
    TemporalConfig,
    TemporalDataCfg,
    TemporalLpmCfg,
    TemporalOutputCfg,
    TemporalReportingCfg,
    TemporalRunCfg,
)
from pyages.config._models_temporal import (
    TemporalWorkflowCfg as TemporalWorkflowCfg,
)

CONFIGURATION_SCHEMA_VERSION = 3

__all__ = [
    "CliRunParams",
    "CliCheckParams",
    "CONFIGURATION_SCHEMA_VERSION",
    "SystemCheckConfig",
    "MHInitializationCfg",
    "MHProposalCfg",
    "MHProposalTuningCfg",
    "MHTemperedFallbackCfg",
    "MHDiagnosticsCfg",
    "MetropolisHastingsCfg",
    "DeterministicInversionCfg",
    "SingleDateConfig",
    "SingleDateCalibrationCfg",
    "SingleDateDataCfg",
    "SingleDateLpmCfg",
    "SingleDateObjectiveCfg",
    "SingleDateReachableCfg",
    "SingleDateOutputCfg",
    "SingleDateRunCfg",
    "SimplexCfg",
    "SingleDateWorkflowCfg",
    "TemporalConfig",
    "TracerSourceCfg",
    "TemporalDataCfg",
    "TemporalCalibrationCfg",
    "TemporalReportingCfg",
    "TemporalRunCfg",
    "TemporalLpmCfg",
    "TemporalOutputCfg",
    "TEMPORAL_VALID_MODES",
]
