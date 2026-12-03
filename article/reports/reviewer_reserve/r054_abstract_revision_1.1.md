# Abstract revision applied in r054

Date: 2 December 2026

Revision r054 applies the abstract wording recovered from the separate Codex
discussion after r053. It supersedes the abstract text recorded in
`r050_pending_text_decisions_1.1.md`; the remaining decisions in that note are
unchanged.

## Applied opening

> Lumped-parameter models (LPMs) infer groundwater transit-time distributions by combining environmental-tracer input histories with parameterized age distributions. The inferred distributions depend on how tracer inputs are specified, which model is selected, and how the forward and inverse problems are solved. We present PyAges v1.1, an open-source Python toolkit that supports systematic comparisons of these choices and numerical accuracy checks within a reproducible workflow.

## Applied evaluation structure

> We evaluate PyAges across three stages of tracer analysis. For forward modelling, we compare simulated concentrations with independent synthetic calculations in 270 cases. For inversion, we use 480 paired runs of PyAges and TracerLPM to examine parameter recovery and sensitivity to the objective function. For Bayesian inference, we use a 19-case benchmark to examine posterior correlations and parameter identifiability.

## Complete abstract in r054

> Lumped-parameter models (LPMs) infer groundwater transit-time distributions by combining environmental-tracer input histories with parameterized age distributions. The inferred distributions depend on how tracer inputs are specified, which model is selected, and how the forward and inverse problems are solved. We present PyAges v1.1, an open-source Python toolkit that supports systematic comparisons of these choices and numerical accuracy checks within a reproducible workflow. Its modular design separates tracer definitions and LPMs from the convolution step, which uses a robust CDF–partial-first-moment formulation for continuous distributions. We evaluate PyAges across three stages of tracer analysis. For forward modelling, we compare simulated concentrations with independent synthetic calculations in 270 cases. For inversion, we use 480 paired runs of PyAges and TracerLPM to examine parameter recovery and sensitivity to the objective function. For Bayesian inference, we use a 19-case benchmark to examine posterior correlations and parameter identifiability. In several synthetic inversions, mean transit time appears better constrained than the parameters governing mixing, dispersion, or shift. In the first of two field applications to natural groundwater systems, the posterior median estimates for all 28 age fractions at Holten differ from the corresponding published values by less than 0.02. At Ploemeur, comparing a restricted sampling window with the full record shows how additional observations can narrow the range of plausible ages or reveal a persistent model–data mismatch. These tests and field applications show how PyAges supports an iterative, reproducible approach to testing hypotheses and refining what we infer about groundwater transit times from tracer observations.

## Tracking and validation

The opening and three-stage evaluation are shown as substantive revisions,
while unchanged results and minor editorial joins remain integrated. Existing
tracked changes elsewhere in the manuscript are preserved. All revision marks
use the author identity `Authors`.

The tracked manuscript is
`PyAges_GMD_revision_1.1_tracked_r054.docx` (SHA-256
`FF6199A90B8B086B2360D2252C5814DC221C9F8E2C427A79A7FB6587F63CDED2`).
It opens in Word without repair. The accepted view contains 62 pages; all were
rendered and inspected after the change. The Discussion and Conclusion were
not changed in this revision.
