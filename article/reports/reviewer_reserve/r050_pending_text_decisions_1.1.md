# Text decisions applied in r051

This note preserves the wording approved after r050. All decisions below were
applied in tracked revision r051
(`PyAges_GMD_revision_1.1_tracked_r051.docx`; SHA-256
`FD8245E83D778E84E37C242D99B8B6648931C2DE2320FB767B25F8FB3030B4F6`).
Revision r050 remains unchanged.

## Abstract — final approved text

Status: applied in r051. This complete abstract supersedes the earlier
decisions for the opening and evaluation passages.

The abstract body between `Abstract` and `Keywords` now reads:

> Lumped-parameter models (LPMs) infer groundwater transit-time distributions by combining environmental-tracer input histories with parameterized age distributions. We present PyAges v1.1, an open-source Python toolkit that links tracer simulation to Bayesian inference. Its modular design separates tracer definitions and LPMs from the convolution step, which uses a robust CDF–partial-first-moment formulation for continuous distributions. We test the forward operator against independent synthetic calculations in 270 cases. We assess parameter recovery and sensitivity to the choice of objective function in 480 paired inversions with TracerLPM and examine posterior correlations and identifiability in a 19-case Bayesian benchmark. In several synthetic inversions, mean transit time appears better constrained than the parameters governing mixing, dispersion, or shift. In the first of two field applications to natural groundwater systems, the posterior median estimates for all 28 age fractions at Holten differ from the corresponding published values by less than 0.02. At Ploemeur, comparing a restricted sampling window with the full record shows how additional observations can narrow the range of plausible ages or reveal a persistent model–data mismatch. These tests and field applications show how PyAges supports an iterative, reproducible approach to testing hypotheses and refining what we infer about groundwater transit times from tracer observations.

Tracking decision applied in r051: the selective redline convention used in
r050 was retained. Substantive revisions are tracked at sentence or phrase
level, while minor editorial changes are integrated consistently with that
convention.

## Introduction — final approved closing paragraph

Status: applied in r051.

The last paragraph of the Introduction, immediately preceding `Models and
methods`, now reads:

> To provide the flexibility required throughout tracer inference, PyAges proposes a modular architecture in which tracer inputs, transit-time models, and inversion settings can be changed independently. This flexibility requires mobilizing robust numerical methods for both the forward and inverse problems. In the following sections, we describe the architecture and numerical methods and assess the robustness of the workflow across a wide range of synthetic cases and applications to natural groundwater systems.

The selective redline convention established in r050 was retained.

## MCMC diagnostics — final approved ESS wording

Status: applied in r051.

The MCMC methods paragraph now defines effective sample size as follows:

> The effective sample size (ESS), expressed as an equivalent number of independent draws, indicates how much information the chains provide for estimating posterior summaries.

The temporal qualifier `used in the newer analyses` was also removed from the
explanation of split R-hat. The distinct roles of split R-hat and ESS and the
documentation of campaign-specific variants were retained.
