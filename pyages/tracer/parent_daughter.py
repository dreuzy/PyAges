# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Model a radioactive parent and the stable product created by its decay.

The clearest groundwater example is the tritium--helium-3 pair. Water enters
the ground with an initial tritium concentration. During travel, each decayed
tritium atom creates one tritiogenic helium-3 atom. In a closed system where
that helium is retained::

    remaining tritium + produced helium-3 = initial tritium

This differs from the constant underground production implemented by the
ordinary data-backed tracer. Here, production slows as the radioactive parent
disappears and its amount depends on the recharge concentration.

``ParentStableDaughterTracer`` represents either member of the pair while
satisfying the same interface as other tracers. Both members read their initial
amount from one input tracer, so they cannot silently use different recharge
histories.  The word ``Stable`` in the class name is important: additional
daughter decay, helium loss, and non-tritiogenic helium require a more detailed
study-specific model.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass
from typing import Literal

import numpy as np
import numpy.typing as npt

from pyages.tracer.decay import rate_from_half_life
from pyages.tracer.protocols import ConvolutionTracerProtocol
from pyages.tracer.response_scale import uniform_response_scale

ParentStableDaughterComponent = Literal["parent", "daughter"]
PARENT_STABLE_DAUGHTER_SIGNATURE_VERSION = 1


@dataclass(frozen=True)
class ParentStableDaughterScientificSignature:
    """Identity card for one member of a coupled parent--daughter response.

    The fingerprint includes the complete identity of the shared recharge
    input, the selected member of the pair, and the half-life applied here.
    Changing any of these scientific choices therefore changes calibration
    provenance even when the public tracer name happens to stay the same.
    """

    version: int
    name: str
    unit: str
    component: ParentStableDaughterComponent
    half_life_hex: str
    decay_rate_hex: str
    datemin_hex: str
    datemax_hex: str
    input_signature_version: int
    input_scientific_sha256: str

    @property
    def sha256(self) -> str:
        """Return one compact fingerprint for this complete identity card."""
        serialized = json.dumps(
            asdict(self),
            ensure_ascii=True,
            separators=(",", ":"),
            sort_keys=True,
        ).encode("utf-8")
        return hashlib.sha256(serialized).hexdigest()


def _finite_float_hex(value: float, *, context: str) -> str:
    """Return an exact text form after checking one finite numeric value."""
    numeric = float(value)
    if not np.isfinite(numeric):
        raise ValueError(f"{context} must be finite")
    return numeric.hex()


def parent_stable_daughter_response(
    initial: npt.ArrayLike,
    age: npt.ArrayLike,
    half_life: float,
) -> tuple[npt.NDArray[np.float64], npt.NDArray[np.float64]]:
    """Return the remaining parent and accumulated stable daughter.

    ``initial`` and ``age`` may be numbers or broadcast-compatible arrays.
    Concentrations must be finite and non-negative, as must ages. After one
    half-life, both returned concentrations equal half the initial value.

    The daughter is calculated as ``initial - parent``. This makes conservation
    explicit and avoids two independently rounded calculations.
    """
    decay_rate = rate_from_half_life(half_life)
    initial_array, age_array = np.broadcast_arrays(
        np.asarray(initial, dtype=float),
        np.asarray(age, dtype=float),
    )
    if not np.all(np.isfinite(initial_array)):
        raise ValueError("Initial parent concentrations must be finite")
    if np.any(initial_array < 0.0):
        raise ValueError("Initial parent concentrations must be non-negative")
    if not np.all(np.isfinite(age_array)):
        raise ValueError("Travel times must be finite")
    if np.any(age_array < 0.0):
        raise ValueError("Travel times must be non-negative")

    parent = initial_array * np.exp(-decay_rate * age_array)
    daughter = initial_array - parent
    return (
        np.asarray(parent, dtype=float),
        np.asarray(daughter, dtype=float),
    )


class ParentStableDaughterTracer:
    """Expose one member of a conserved parent--stable-daughter pair.

    Parameters
    ----------
    input_tracer
        Tracer describing the radioactive parent's concentration at recharge.
        This object is always queried at travel time zero; decay is applied
        exactly once by the present class.
    half_life
        Half-life of the radioactive parent, in the same time unit as water age.
    component
        ``"parent"`` returns what remains; ``"daughter"`` returns what has
        been produced and retained.
    name
        Public name of this member. When omitted, the parent keeps the input
        name and the daughter receives ``"<input name>_daughter"``.
    unit
        Output unit. When omitted, reuse ``input_tracer.unit``. A distinct unit
        such as ``"TU_equivalent"`` can make a daughter's interpretation clear.
    """

    def __init__(
        self,
        input_tracer: ConvolutionTracerProtocol,
        half_life: float,
        component: ParentStableDaughterComponent,
        *,
        name: str | None = None,
        unit: str | None = None,
    ) -> None:
        """Select one component while retaining the common recharge input."""
        if component not in ("parent", "daughter"):
            raise ValueError("component must be 'parent' or 'daughter'")
        self._decay_rate = rate_from_half_life(half_life)
        self._half_life = float(half_life)
        self._input_tracer = input_tracer
        self._component: ParentStableDaughterComponent = component
        self._name = name or (
            input_tracer.name
            if component == "parent"
            else f"{input_tracer.name}_daughter"
        )
        input_unit = getattr(input_tracer, "unit", None)
        selected_unit = input_unit if unit is None else unit
        if not isinstance(selected_unit, str) or not selected_unit.strip():
            raise ValueError(
                "unit must be supplied when input_tracer has no explicit unit"
            )
        self._unit = selected_unit.strip()

    @property
    def name(self) -> str:
        """Return the public name of this member of the pair."""
        return self._name

    @property
    def unit(self) -> str:
        """Return the concentration unit used by this member."""
        return self._unit

    @property
    def datemin(self) -> float:
        """Return the earliest recharge date covered by the shared input."""
        return float(self._input_tracer.datemin)

    @property
    def datemax(self) -> float:
        """Return the latest recharge date covered by the shared input."""
        return float(self._input_tracer.datemax)

    @property
    def component(self) -> ParentStableDaughterComponent:
        """Return whether this object exposes the parent or stable daughter."""
        return self._component

    @property
    def input_tracer(self) -> ConvolutionTracerProtocol:
        """Return the common recharge-input tracer used by both pair members."""
        return self._input_tracer

    @property
    def half_life(self) -> float:
        """Return the radioactive parent's half-life."""
        return self._half_life

    def scientific_signature(self) -> ParentStableDaughterScientificSignature:
        """Return the scientific identity of this coupled tracer member.

        A calibration must identify the recharge input as well as this wrapper.
        Formula-based inputs without their own signature remain valid for
        exploratory convolution, but cannot be used in a traceable calibration
        until the caller gives them a reproducible scientific identity.
        """
        signature_method = getattr(self._input_tracer, "scientific_signature", None)
        if not callable(signature_method):
            raise TypeError(
                "calibrating a parent--stable-daughter tracer requires its "
                "input_tracer to expose scientific_signature()"
            )
        input_signature = signature_method()
        input_version = getattr(input_signature, "version", None)
        input_sha256 = getattr(input_signature, "sha256", None)
        if isinstance(input_version, bool) or not isinstance(input_version, int):
            raise TypeError("input tracer scientific signature has no integer version")
        if not isinstance(input_sha256, str) or len(input_sha256) != 64:
            raise TypeError("input tracer scientific signature has no SHA-256 digest")
        return ParentStableDaughterScientificSignature(
            version=PARENT_STABLE_DAUGHTER_SIGNATURE_VERSION,
            name=self.name,
            unit=self.unit,
            component=self.component,
            half_life_hex=_finite_float_hex(
                self.half_life,
                context=f"half-life for tracer {self.name}",
            ),
            decay_rate_hex=_finite_float_hex(
                self._decay_rate,
                context=f"decay rate for tracer {self.name}",
            ),
            datemin_hex=_finite_float_hex(
                self.datemin,
                context=f"minimum date for tracer {self.name}",
            ),
            datemax_hex=_finite_float_hex(
                self.datemax,
                context=f"maximum date for tracer {self.name}",
            ),
            input_signature_version=input_version,
            input_scientific_sha256=input_sha256,
        )

    @property
    def convolution_dates(self) -> npt.NDArray[np.float64] | None:
        """Reuse dates where the shared recharge input changes."""
        return self._input_tracer.convolution_dates

    @property
    def convolution_initial_bins(self) -> int:
        """Reuse the input tracer's starting number of age intervals."""
        return int(self._input_tracer.convolution_initial_bins)

    @property
    def extends_oldest(self) -> bool:
        """Reuse the input history's remote-past extension policy."""
        return bool(getattr(self._input_tracer, "extends_oldest", False))

    def get_concentration(
        self,
        date: float | npt.NDArray[np.float64],
        time: float | npt.NDArray[np.float64],
    ) -> float | npt.NDArray[np.float64]:
        """Return one member's concentration for a recharge date and age.

        The shared input is evaluated at age zero to obtain the parent's amount
        at recharge. The pair calculation then applies decay for ``time``. For
        a sample collected in 2010 with age 20, ``date`` must be 1990.
        """
        date_array, age_array = np.broadcast_arrays(
            np.asarray(date, dtype=float),
            np.asarray(time, dtype=float),
        )
        initial = np.asarray(
            self._input_tracer.get_concentration(
                date_array,
                np.zeros_like(age_array, dtype=float),
            ),
            dtype=float,
        )
        try:
            initial = np.asarray(
                np.broadcast_to(initial, age_array.shape),
                dtype=float,
            )
        except ValueError as exc:
            raise ValueError(
                "Input tracer response cannot be matched to recharge dates"
            ) from exc

        # Use the checked rate stored at construction while retaining the public
        # helper's exact conservation formula.
        if not np.all(np.isfinite(initial)) or np.any(initial < 0.0):
            raise ValueError(
                "Input tracer must return finite, non-negative concentrations"
            )
        if not np.all(np.isfinite(age_array)) or np.any(age_array < 0.0):
            raise ValueError("Travel times must be finite and non-negative")
        parent = initial * np.exp(-self._decay_rate * age_array)
        result = parent if self._component == "parent" else initial - parent
        result = np.asarray(result, dtype=float)
        return float(result) if result.ndim == 0 else result

    def mean_value(self, date: float) -> float:
        """Return the common uniform response scale for ``date``."""
        return uniform_response_scale(self, date)


def build_parent_stable_daughter_tracers(
    input_tracer: ConvolutionTracerProtocol,
    half_life: float,
    *,
    parent_name: str | None = None,
    daughter_name: str | None = None,
    parent_unit: str | None = None,
    daughter_unit: str | None = None,
) -> tuple[ParentStableDaughterTracer, ParentStableDaughterTracer]:
    """Build two tracers that share one recharge input and one half-life."""
    parent = ParentStableDaughterTracer(
        input_tracer,
        half_life,
        "parent",
        name=parent_name,
        unit=parent_unit,
    )
    daughter = ParentStableDaughterTracer(
        input_tracer,
        half_life,
        "daughter",
        name=daughter_name,
        unit=daughter_unit,
    )
    return parent, daughter


def build_tritium_helium_tracers(
    tritium_input: ConvolutionTracerProtocol,
    *,
    half_life: float | None = None,
    parent_name: str = "3H",
    daughter_name: str = "3He_trit",
) -> tuple[ParentStableDaughterTracer, ParentStableDaughterTracer]:
    """Build conserved tritium and retained tritiogenic-helium responses.

    The helium result is expressed in tritium-unit equivalents and excludes
    atmospheric, terrigenic, and radiogenic helium.  When ``tritium_input`` is
    a data-backed radioactive tracer, its checked half-life is reused.  A
    formula-based input must receive ``half_life`` explicitly.  If both the
    source and caller state a half-life, disagreement is rejected rather than
    silently choosing one.

    The caller remains responsible for supplying an input history appropriate
    to the study, including any pre-chronicle background or vadose-zone
    correction.
    """
    source_half_life = getattr(tritium_input, "decay_half_life", None)
    if source_half_life is not None:
        source_half_life = float(source_half_life)
        rate_from_half_life(source_half_life)

    if half_life is None:
        if source_half_life is None:
            raise ValueError(
                "half_life is required when tritium_input does not declare "
                "decay_half_life"
            )
        selected_half_life = source_half_life
    else:
        selected_half_life = float(half_life)
        rate_from_half_life(selected_half_life)
        if source_half_life is not None and not np.isclose(
            selected_half_life,
            source_half_life,
            rtol=1e-12,
            atol=0.0,
        ):
            raise ValueError(
                "explicit tritium half_life does not match the input tracer: "
                f"{selected_half_life} != {source_half_life}"
            )

    return build_parent_stable_daughter_tracers(
        tritium_input,
        selected_half_life,
        parent_name=parent_name,
        daughter_name=daughter_name,
        parent_unit="TU",
        daughter_unit="TU_equivalent",
    )


__all__ = [
    "PARENT_STABLE_DAUGHTER_SIGNATURE_VERSION",
    "ParentStableDaughterComponent",
    "ParentStableDaughterScientificSignature",
    "ParentStableDaughterTracer",
    "build_parent_stable_daughter_tracers",
    "build_tritium_helium_tracers",
    "parent_stable_daughter_response",
]
