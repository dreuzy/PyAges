# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""TracerLPM-compatible runtime for the portable USGS article campaign.

This module deliberately lives outside the PyAges package.  It exposes the
published TracerLPM coordinates to PyAges calibration methods without changing
production code.  The scientific mappings are those audited in
``tracerlpm_extension_adapter.py``.  Historical Solver bounds and stopping
rules are not reconstructed here; every campaign bound is written explicitly
in the per-case YAML file.
"""

from __future__ import annotations

import hashlib
import json
import math
from copy import deepcopy
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Mapping, Protocol, cast

import numpy as np
import numpy.typing as npt
import pandas as pd

from pyages.calibration.problem import CalibrationProblem, resolve_observation_errors
from pyages.concentrations import Concentrations
from pyages.config.runtime import DisplayOptions
from pyages.convolution.settings import ConvolutionBackend, ConvolutionSettings
from pyages.data_io import lpm_params
from pyages.lpm.core.convolution_strategy import ConvolutionStrategy
from pyages.lpm.core.lpm_base import LpmBase
from pyages.lpm.models._mixture_analytics import BinaryMixtureAnalytics
from pyages.lpm.models.exponential import ExponentialLpm
from pyages.lpm.models.exponential_shifted import ExponentialShiftedLpm
from pyages.lpm.models.inverse_gaussian import InverseGaussianLpm
from pyages.lpm.models.partial_exponential import PartialExponentialLpm
from pyages.tracer.factory import build_tracer

from .common import REPOSITORY_ROOT

REPO_LPM_DATA = REPOSITORY_ROOT / "data_core" / "data_lpm"
SIGNATURE_VERSION = 2


def _parameter_document(name: str, root: str | Path) -> dict[str, Any]:
    document = lpm_params.load_parameter_document(name, Path(root))
    if not isinstance(document.get("tracerlpm"), Mapping):
        raise ValueError(f"{name}: params.yaml must define tracerlpm metadata")
    return document


def _initial_contract(
    document: Mapping[str, Any],
) -> tuple[dict[str, float], dict[str, str]]:
    values: dict[str, float] = {}
    units: dict[str, str] = {}
    for item in document.get("parameters", []):
        name = str(item["name"])
        values[name] = float(item["init"])
        units[name] = str(item["unit"])
    if not values:
        raise ValueError("params.yaml has no parameters")
    return values, units


def _pem_mapping(
    mean_age: float, upper_ratio: float, lower_delta: float
) -> tuple[str, dict[str, float]]:
    if mean_age <= 0.0 or upper_ratio < 0.0 or lower_delta < 0.0:
        raise ValueError("invalid PEM coordinates")
    if lower_delta == 0.0:
        if upper_ratio == 0.0:
            return "exp", {"mu": mean_age}
        n1 = upper_ratio + 1.0
        tau_aq = mean_age / (1.0 + math.log(n1))
        return "exp_shifted", {"mu": tau_aq, "shift": tau_aq * math.log(n1)}
    lower_ratio = upper_ratio + lower_delta
    n1 = upper_ratio + 1.0
    n2 = lower_ratio + 1.0
    numerator = (math.log(n1) + 1.0) / n1 - (math.log(n2) + 1.0) / n2
    denominator = 1.0 / n1 - 1.0 / n2
    coefficient = numerator / denominator
    tau_aq = mean_age / coefficient
    return "pem", {"tau_aq": tau_aq, "n1": n1, "n_delta": n2 - n1}


def _delegate_spec(
    family: str,
    values: Mapping[str, float],
) -> tuple[type[LpmBase], dict[str, float]]:
    """Map published coordinates to one reusable PyAgeS component state."""
    age = float(values["mean_age"])
    if family == "DM":
        dp = float(values["model_parameter_1"])
        return InverseGaussianLpm, {
            "mu": age,
            "sigma": age * math.sqrt(2.0 * dp),
        }
    if family == "EPM":
        ratio = float(values["model_parameter_1"])
        eta = 1.0 + ratio
        return ExponentialShiftedLpm, {
            "mu": age / eta,
            "shift": age * (1.0 - 1.0 / eta),
        }
    if family == "EMM":
        return ExponentialLpm, {"mu": age}
    if family == "PEM":
        mapped_family, mapped = _pem_mapping(
            age,
            float(values["model_parameter_1"]),
            float(values["model_parameter_2_delta"]),
        )
        if mapped_family == "exp":
            return ExponentialLpm, mapped
        if mapped_family == "exp_shifted":
            return ExponentialShiftedLpm, mapped
        return PartialExponentialLpm, mapped
    raise ValueError(f"unsupported TracerLPM family {family!r}")


def _delegate(family: str, values: Mapping[str, float]) -> LpmBase:
    component_type, parameters = _delegate_spec(family, values)
    return _construct_component(component_type, parameters)


def _construct_component(
    component_type: type[LpmBase], parameters: Mapping[str, float]
) -> LpmBase:
    """Construct one known delegate without an untyped union ``**kwargs`` call."""
    if component_type is InverseGaussianLpm:
        return InverseGaussianLpm(
            mu=cast(Any, float(parameters["mu"])),
            sigma=cast(Any, float(parameters["sigma"])),
            directory_lpm=REPO_LPM_DATA,
        )
    if component_type is ExponentialShiftedLpm:
        return ExponentialShiftedLpm(
            mu=float(parameters["mu"]),
            shift=float(parameters["shift"]),
            directory_lpm=REPO_LPM_DATA,
        )
    if component_type is ExponentialLpm:
        return ExponentialLpm(
            mu=cast(Any, float(parameters["mu"])), directory_lpm=REPO_LPM_DATA
        )
    if component_type is PartialExponentialLpm:
        return PartialExponentialLpm(
            tau_aq=float(parameters["tau_aq"]),
            n1=float(parameters["n1"]),
            n_delta=float(parameters["n_delta"]),
            directory_lpm=REPO_LPM_DATA,
        )
    raise TypeError(f"unsupported delegate type {component_type.__name__}")


class TracerLpmSingle(LpmBase):
    """One simple TracerLPM family parameterized in published coordinates."""

    def __init__(self, directory_lpm: str | Path | None = None) -> None:
        if directory_lpm is None:
            raise ValueError("directory_lpm is required")
        document = _parameter_document("tlpm_single", directory_lpm)
        values, units = _initial_contract(document)
        self._family = str(document["tracerlpm"]["family"])
        super().__init__("tlpm_single", values, units, directory_lpm)
        self._component: LpmBase | None = None

    def _delegate(self) -> LpmBase:
        """Synchronize and reuse the mapped PyAges component.

        Mapping coordinates is cheap, while constructing a component reloads
        and validates its parameter sheet. The concrete type may change at a
        PEM boundary, so only a same-type component is updated in place.
        """
        component_type, parameters = _delegate_spec(self._family, self.p)
        component = self._component
        if component is None or type(component) is not component_type:
            component = _construct_component(component_type, parameters)
            self._component = component
        else:
            component.set_param_from_array(
                [parameters[name] for name in component.get_param_names()]
            )
        return component

    def pdf(self, t: npt.ArrayLike) -> npt.ArrayLike:
        """Evaluate the mapped component probability density."""
        return self._delegate().pdf(t)

    def cdf(self, t: npt.ArrayLike) -> npt.ArrayLike:
        """Evaluate the mapped component cumulative distribution."""
        return self._delegate().cdf(t)

    def cdf_and_partial_first_moment(self, t: npt.ArrayLike):
        """Evaluate cumulative mass and partial first moment together."""
        return self._delegate().cdf_and_partial_first_moment(t)

    def mean(self) -> float:
        """Return the mapped component mean age."""
        return float(self._delegate().mean())

    def std(self) -> float:
        """Return the mapped component age standard deviation."""
        return float(self._delegate().std())

    def cdf_inv(self, p: npt.ArrayLike) -> npt.ArrayLike:
        """Evaluate the mapped component inverse CDF."""
        return self._delegate().cdf_inv(p)

    def fixed_scientific_state(self) -> Mapping[str, Any]:
        """Describe the fixed source family and coordinate mapping."""
        return {
            "source_family": self._family,
            "coordinate_mapping": "audited TracerLPM-to-PyAges mapping v1",
        }


class TracerLpmMixture(LpmBase):
    """Binary TracerLPM mixture with component coordinates kept explicit."""

    convolution_strategy = ConvolutionStrategy.MIXTURE

    def __init__(self, directory_lpm: str | Path | None = None) -> None:
        if directory_lpm is None:
            raise ValueError("directory_lpm is required")
        document = _parameter_document("tlpm_mixture", directory_lpm)
        values, units = _initial_contract(document)
        metadata = document["tracerlpm"]
        components = metadata.get("components")
        if not isinstance(components, list) or len(components) != 2:
            raise ValueError("tlpm_mixture requires two component families")
        self._families = (str(components[0]), str(components[1]))
        self._dic = (
            float(metadata.get("dic_component_1", 1.0)),
            float(metadata.get("dic_component_2", 1.0)),
        )
        super().__init__("tlpm_mixture", values, units, directory_lpm)
        self._components: list[LpmBase | None] = [None, None]

    @staticmethod
    def _component_values(values: Mapping[str, float], prefix: str) -> dict[str, float]:
        return {
            name.removeprefix(prefix): float(value)
            for name, value in values.items()
            if name.startswith(prefix)
        }

    def weighted_components(self) -> tuple[tuple[float, LpmBase], ...]:
        """Return synchronized components with their water-fraction weights."""
        weight = float(self.p["fraction_component_1"])
        if not 0.0 <= weight <= 1.0:
            raise ValueError("mixture fraction must lie in [0, 1]")
        components: list[LpmBase] = []
        for index, (family, prefix) in enumerate(
            zip(self._families, ("c1__", "c2__"), strict=True)
        ):
            component_type, parameters = _delegate_spec(
                family,
                self._component_values(self.p, prefix),
            )
            component = self._components[index]
            if component is None or type(component) is not component_type:
                component = _construct_component(component_type, parameters)
                self._components[index] = component
            else:
                component.set_param_from_array(
                    [parameters[name] for name in component.get_param_names()]
                )
            components.append(component)
        first, second = components
        return ((weight, first), (1.0 - weight, second))

    def carbon14_weights(self) -> tuple[float, float]:
        """Return DIC-adjusted component weights for carbon-14."""
        water_weight = float(self.p["fraction_component_1"])
        denominator = water_weight * self._dic[0] + (1.0 - water_weight) * self._dic[1]
        if denominator <= 0.0:
            raise ValueError("DIC-weighted mixture denominator must be positive")
        first = water_weight * self._dic[0] / denominator
        return first, 1.0 - first

    def pdf(self, t: npt.ArrayLike) -> npt.ArrayLike:
        """Evaluate the water-weighted mixture probability density."""
        values = np.zeros_like(np.asarray(t, dtype=float), dtype=float)
        for weight, component in self.weighted_components():
            values += weight * np.asarray(component.pdf(t), dtype=float)
        return float(values) if values.ndim == 0 else values

    def cdf(self, t: npt.ArrayLike) -> npt.ArrayLike:
        """Evaluate the water-weighted mixture cumulative distribution."""
        values = np.zeros_like(np.asarray(t, dtype=float), dtype=float)
        for weight, component in self.weighted_components():
            values += weight * np.asarray(component.cdf(t), dtype=float)
        return float(values) if values.ndim == 0 else values

    def mean(self) -> float:
        """Return the analytical mixture mean age."""
        return BinaryMixtureAnalytics(self.weighted_components()).mean()

    def std(self) -> float:
        """Return the analytical mixture age standard deviation."""
        return BinaryMixtureAnalytics(self.weighted_components()).std()

    def cdf_inv(self, p: npt.ArrayLike) -> npt.ArrayLike:
        """Evaluate the analytical mixture inverse CDF."""
        return BinaryMixtureAnalytics(self.weighted_components()).cdf_inv(p)

    def moments(self) -> list[float]:
        """Return the standard analytical age moments."""
        return BinaryMixtureAnalytics(self.weighted_components()).moments()

    def fixed_scientific_state(self) -> Mapping[str, Any]:
        """Describe component families and mixture weighting semantics."""
        return {
            "source_family": "BMM",
            "component_families": list(self._families),
            "dic_component_1": self._dic[0],
            "dic_component_2": self._dic[1],
            "carbon14_mixture": "TracerLPM equation 20 DIC weighting",
            "other_tracer_mixture": "TracerLPM equation 15 water-fraction weighting",
        }


@dataclass(frozen=True)
class CampaignTracerSignature:
    """Versioned scientific signature for one reconstructed campaign tracer."""

    version: int
    payload: Mapping[str, Any]

    @property
    def sha256(self) -> str:
        """Return the deterministic digest of the signature payload."""
        encoded = json.dumps(
            self.payload,
            ensure_ascii=True,
            sort_keys=True,
            separators=(",", ":"),
        ).encode("utf-8")
        return hashlib.sha256(encoded).hexdigest()


class TracerSource(Protocol):
    """Runtime surface required from a prepared PyAges tracer history."""

    datemin: float
    datemax: float
    convolution_dates: npt.ArrayLike | None
    convolution_initial_bins: int

    def get_concentration(
        self, date: npt.ArrayLike, time: npt.ArrayLike
    ) -> npt.ArrayLike: ...


class CampaignTracer:
    """Tracer history plus decay, production and unsaturated-zone semantics."""

    """Traceable ordinary, UZ-delayed, daughter, or radiogenic response."""

    def __init__(
        self,
        *,
        name: str,
        unit: str,
        kind: str,
        source: TracerSource | None = None,
        source_sha256: str | None = None,
        uz_years: float = 0.0,
        uz_years_physical: float | None = None,
        uz_years_effective: float | None = None,
        uz_rounding_rule: str = "none",
        apply_uz: bool = False,
        half_life_years: float | None = None,
        production_rate: float | None = None,
    ) -> None:
        self._name = str(name)
        self._unit = str(unit)
        self.kind = str(kind)
        self.source = source
        effective = uz_years if uz_years_effective is None else uz_years_effective
        physical = uz_years if uz_years_physical is None else uz_years_physical
        self.uz_years_physical = float(physical)
        self.uz_years_effective = float(effective)
        # Retain the historical attribute for campaign scripts while making its
        # meaning explicit in new signatures and exports.
        self.uz_years = self.uz_years_effective
        self.uz_rounding_rule = str(uz_rounding_rule)
        self.apply_uz = bool(apply_uz)
        self.half_life_years = (
            None if half_life_years is None else float(half_life_years)
        )
        self.production_rate = (
            None if production_rate is None else float(production_rate)
        )
        if self.uz_years_physical < 0.0 or self.uz_years_effective < 0.0:
            raise ValueError("physical and effective UZ times must be non-negative")
        if not self.uz_rounding_rule:
            raise ValueError("UZ rounding rule must be a non-empty label")
        if self.kind in {"ordinary", "carbon14", "daughter"} and source is None:
            raise ValueError(f"{self.kind} tracer requires a source")
        if self.kind == "daughter" and (
            self.half_life_years is None or self.half_life_years <= 0.0
        ):
            raise ValueError("daughter tracer requires a positive half-life")
        if self.kind == "helium4" and (
            self.production_rate is None or self.production_rate < 0.0
        ):
            raise ValueError("helium4 tracer requires a non-negative production rate")
        self._source_sha256 = source_sha256

    def _required_source(self) -> TracerSource:
        if self.source is None:
            raise RuntimeError(f"{self.kind} tracer has no source")
        return self.source

    @property
    def name(self) -> str:
        """Return the observation-facing tracer name."""
        return self._name

    @property
    def unit(self) -> str:
        """Return the observation-facing tracer unit."""
        return self._unit

    @property
    def datemin(self) -> float:
        """Return the earliest effective source date."""
        if self.kind == "helium4":
            return -1.0e9
        return float(self._required_source().datemin) + (
            self.uz_years if self.apply_uz else 0.0
        )

    @property
    def datemax(self) -> float:
        """Return the latest effective source date."""
        if self.kind == "helium4":
            return 1.0e9
        return float(self._required_source().datemax) + (
            self.uz_years if self.apply_uz else 0.0
        )

    @property
    def convolution_dates(self):
        """Return source breakpoints adjusted for unsaturated-zone delay."""
        if self.kind == "helium4":
            return None
        dates = self._required_source().convolution_dates
        if dates is None:
            return None
        result = np.asarray(dates, dtype=float)
        if self.apply_uz:
            result = result + self.uz_years
        return result

    @property
    def convolution_initial_bins(self) -> int:
        """Return the recommended initial convolution bin count."""
        if self.kind == "helium4":
            return 8
        return int(self._required_source().convolution_initial_bins)

    @property
    def extends_oldest(self) -> bool:
        """Whether the wrapped source explicitly continues its oldest value."""
        if self.kind == "helium4":
            return False
        return bool(getattr(self._required_source(), "extends_oldest", False))

    def get_concentration(self, date, time):
        """Evaluate ordinary, daughter, carbon-14, or helium response values."""
        date_array = np.asarray(date, dtype=float)
        time_array = np.asarray(time, dtype=float)
        if self.kind == "helium4":
            if self.production_rate is None:
                raise RuntimeError("helium4 tracer has no production rate")
            result = self.production_rate * time_array
        elif self.kind in {"ordinary", "carbon14"}:
            source = self._required_source()
            if self.apply_uz:
                result = source.get_concentration(
                    date_array - self.uz_years,
                    time_array + self.uz_years,
                )
            else:
                result = source.get_concentration(date_array, time_array)
        elif self.kind == "daughter":
            source = self._required_source()
            if self.half_life_years is None:
                raise RuntimeError("daughter tracer has no half-life")
            source_date = date_array - (self.uz_years if self.apply_uz else 0.0)
            initial = np.asarray(
                source.get_concentration(source_date, np.asarray(0.0)), dtype=float
            )
            decay_rate = math.log(2.0) / self.half_life_years
            entering = (
                initial * math.exp(-decay_rate * self.uz_years)
                if self.apply_uz
                else initial
            )
            result = entering * (1.0 - np.exp(-decay_rate * time_array))
        else:
            raise ValueError(f"unknown campaign tracer kind {self.kind!r}")
        array = np.asarray(result, dtype=float)
        return float(array) if array.ndim == 0 else array

    def scientific_signature(self) -> CampaignTracerSignature:
        """Return the versioned scientific definition of this tracer wrapper."""
        return CampaignTracerSignature(
            version=SIGNATURE_VERSION,
            payload={
                "name": self.name,
                "unit": self.unit,
                "kind": self.kind,
                "source_sha256": self._source_sha256,
                "uz_years": self.uz_years,
                "uz_years_physical": self.uz_years_physical,
                "uz_years_effective": self.uz_years_effective,
                "uz_rounding_rule": self.uz_rounding_rule,
                "apply_uz": self.apply_uz,
                "half_life_years": self.half_life_years,
                "production_rate": self.production_rate,
                "semantics": (
                    "UZ piston delay; daughter retained only in saturated zone; "
                    "4He linear saturated-zone accumulation"
                ),
            },
        )


class TracerLpmCalibrationProblem(CalibrationProblem):
    """PyAges problem preserving the published TracerLPM coordinate contract."""

    """Calibration problem applying TracerLPM's DIC weighting to binary 14C."""

    def initialize(self) -> None:
        """Prepare campaign-local LPMs without mutating PyAges's registry."""
        self._prepared = False
        self.lpm = None
        self.tracers = None
        self._prepared_observations_frame = None
        self._sampling = None

        if self.lpm_type == "tlpm_single":
            lpm: LpmBase = TracerLpmSingle(directory_lpm=self.lpm_directory)
        elif self.lpm_type == "tlpm_mixture":
            lpm = TracerLpmMixture(directory_lpm=self.lpm_directory)
        else:
            raise ValueError(f"unsupported campaign-local LPM {self.lpm_type!r}")
        lpm.configure_fixed_parameters(self.fixed_parameters)
        tracers = resolve_observation_errors(
            self.observations,
            tracer_data_directory=self.tracer_data_directory,
            tracer_objects=self.tracer_objects,
            missing_error_relative_fraction=self.missing_error_relative_fraction,
            convolution_settings=self.convolution_settings,
        )
        tracers.prepare(lpm)

        self.lpm = lpm
        self.tracers = tracers
        self._prepared_observations_frame = self.observations.frame.copy(deep=True)
        self._prepared = True

    def clone_prepared(self, *, display_options=None):
        """Clone the prepared target while retaining the DIC-aware subclass."""
        self.ensure_prepared()
        assert self.lpm is not None
        assert self.tracers is not None
        assert self._prepared_observations_frame is not None
        clone = TracerLpmCalibrationProblem(
            self.observations,
            self.lpm_type,
            display_options=deepcopy(
                self.display_options if display_options is None else display_options
            ),
            lpm_directory=self.lpm_directory,
            tracer_objects=self.tracer_objects,
            missing_error_relative_fraction=self.missing_error_relative_fraction,
            sample_count=self.sample_count,
            explore_objective=self.explore_objective,
            explore_reachable=self.explore_reachable,
            fixed_parameters=self.fixed_parameters,
            convolution_settings=self.convolution_settings,
        )
        clone.lpm = deepcopy(self.lpm)
        clone.tracers = self.tracers.clone_prepared()
        clone._prepared_observations_frame = self._prepared_observations_frame.copy(
            deep=True
        )
        clone._prepared = True
        return clone

    def _predict_for_lpm_prepared(
        self,
        lpm: LpmBase,
        parameters: npt.ArrayLike,
    ) -> list[float]:
        """Evaluate the DIC-aware model after problem preparation is checked."""
        assert self.tracers is not None
        lpm.set_param_from_array(parameters)
        if not isinstance(lpm, TracerLpmMixture):
            return self.tracers.convolve(lpm)
        weighted = lpm.weighted_components()
        results: list[float] = []
        for convolution in self.tracers.convolutions:
            tracer_kind = getattr(convolution.tracer, "kind", "ordinary")
            if tracer_kind == "carbon14":
                weights = lpm.carbon14_weights()
                results.append(
                    float(
                        sum(
                            weight * convolution.convolve(component)
                            for weight, (_, component) in zip(
                                weights, weighted, strict=True
                            )
                        )
                    )
                )
            else:
                results.append(float(convolution.convolve(lpm)))
        return results


def load_case(campaign: Path, key: str) -> tuple[dict[str, Any], Path]:
    """Load one prepared case using only campaign-relative paths."""
    case_path = campaign / "inputs" / "cases" / key / "case.json"
    if not case_path.is_file():
        raise FileNotFoundError(case_path)
    return json.loads(case_path.read_text(encoding="utf-8")), case_path


def history_hashes(campaign: Path) -> dict[str, str]:
    """Return combined definition and recharge hashes for every history."""
    frame = pd.read_csv(campaign / "history_manifest.csv")
    return {
        str(row["history_name"]): hashlib.sha256(
            (str(row["definition_sha256"]) + str(row["recharge_sha256"])).encode(
                "ascii"
            )
        ).hexdigest()
        for row in cast(list[dict[str, object]], frame.to_dict(orient="records"))
    }


def build_problem(
    campaign: Path,
    case: Mapping[str, Any],
    runtime: Path,
) -> TracerLpmCalibrationProblem:
    """Reconstruct one case from explicit observations and LPM metadata.

    Compatibility options affect numerical replay semantics such as history
    sampling and the effective UZ delay; they do not rewrite the physical values
    retained in the prepared case.
    """
    observations = Concentrations.from_file(campaign / str(case["observation_file"]))
    hashes = history_hashes(campaign)
    tracer_objects = []
    histories_root = campaign / "inputs" / "histories"
    compatibility = dict(case.get("tracerlpm_compatibility", {}))
    compatibility_enabled = bool(compatibility.get("enabled", False))
    sampling = str(compatibility.get("sampling", "left_cell"))
    outside_oldest = str(compatibility.get("outside_oldest", "extend_oldest"))
    backend_value = str(compatibility.get("integration_backend", "legacy_tracerlpm_dm"))
    if backend_value not in {"continuous", "legacy_tracerlpm_dm"}:
        raise ValueError(
            "tracerlpm_compatibility.integration_backend must be "
            "'continuous' or 'legacy_tracerlpm_dm'"
        )
    backend = cast(ConvolutionBackend, backend_value)
    uz_value = str(compatibility.get("uz_value", "physical"))
    if uz_value not in {"physical", "effective"}:
        raise ValueError(
            "tracerlpm_compatibility.uz_value must be 'physical' or 'effective'"
        )
    convolution_settings = (
        ConvolutionSettings(integration_backend=backend)
        if compatibility_enabled
        else None
    )
    for item in case["observations"]:
        tracer = str(item["tracer"])
        if tracer == "4He":
            tracer_objects.append(
                CampaignTracer(
                    name=str(item["element"]),
                    unit=str(item["unit"]),
                    kind="helium4",
                    production_rate=float(item["production_rate"]),
                )
            )
            continue
        history_name = str(item["history_name"])
        source = cast(
            TracerSource,
            build_tracer(
                history_name,
                directory=histories_root,
                sampling=cast(Any, sampling) if compatibility_enabled else None,
                outside_oldest=(
                    cast(Any, outside_oldest) if compatibility_enabled else None
                ),
            ),
        )
        kind = (
            "daughter"
            if tracer == "3He(trit)"
            else "carbon14"
            if tracer == "14C"
            else "ordinary"
        )
        physical_uz = float(item.get("uz_years_physical", item["uz_years"]))
        archived_effective_uz = float(item.get("uz_years_effective", item["uz_years"]))
        selected_effective_uz = (
            physical_uz
            if compatibility_enabled and uz_value == "physical"
            else archived_effective_uz
        )
        selected_rounding_rule = (
            "physical_value"
            if compatibility_enabled and uz_value == "physical"
            else str(item.get("uz_rounding_rule", "none"))
        )
        tracer_objects.append(
            CampaignTracer(
                name=str(item["element"]),
                unit=str(item["unit"]),
                kind=kind,
                source=source,
                source_sha256=hashes[history_name],
                uz_years=selected_effective_uz,
                uz_years_physical=physical_uz,
                uz_years_effective=selected_effective_uz,
                uz_rounding_rule=selected_rounding_rule,
                apply_uz=bool(item["apply_uz"]),
                half_life_years=12.32 if kind == "daughter" else None,
            )
        )
    display = DisplayOptions()
    display.figure = False
    display.text = False
    display.directory = runtime
    problem = TracerLpmCalibrationProblem(
        observations,
        str(case["model"]["pyages_model"]),
        display_options=display,
        lpm_directory=campaign / str(case["lpm_directory"]),
        tracer_objects=tracer_objects,
        fixed_parameters={
            str(name): float(value)
            for name, value in case["model"]["fixed_parameters"].items()
        },
        convolution_settings=convolution_settings,
        explore_objective=False,
        explore_reachable=False,
    )
    prepared = problem.prepare()
    if not isinstance(prepared, TracerLpmCalibrationProblem):
        raise TypeError("unexpected calibration problem type after preparation")
    return prepared


def published_free(case: Mapping[str, Any]) -> dict[str, float]:
    """Return the published values of the case's free parameters."""
    return {
        str(name): float(case["model"]["parameters"][name])
        for name in case["model"]["free_parameters"]
    }


__all__ = [
    "CampaignTracer",
    "CampaignTracerSignature",
    "TracerLpmCalibrationProblem",
    "TracerLpmMixture",
    "TracerLpmSingle",
    "build_problem",
    "history_hashes",
    "load_case",
    "published_free",
]
