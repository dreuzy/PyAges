# Pending text decisions after r050

This note stores approved wording for the next manuscript iteration. It does
not modify r050 and does not authorize creation of a new tracked DOCX by
itself.

## Abstract — final approved text

Status: approved for the next manuscript revision. This complete abstract
supersedes the earlier decisions for the opening and evaluation passages.

Replace the abstract body between `Abstract` and `Keywords` with this single
paragraph when preparing the next batch of manuscript corrections:

> Lumped-parameter models (LPMs) infer groundwater transit-time distributions by combining environmental-tracer input histories with parameterized age distributions. We present PyAges v1.1, an open-source Python toolkit that links tracer simulation to Bayesian inference. Its modular design separates tracer definitions and LPMs from the convolution step, which uses a robust CDF–partial-first-moment formulation for continuous distributions. We test the forward operator against independent synthetic calculations in 270 cases. We assess parameter recovery and sensitivity to the choice of objective function in 480 paired inversions with TracerLPM and examine posterior correlations and identifiability in a 19-case Bayesian benchmark. In several synthetic inversions, mean transit time appears better constrained than the parameters governing mixing, dispersion, or shift. In the first of two field applications to natural groundwater systems, the posterior median estimates for all 28 age fractions at Holten differ from the corresponding published values by less than 0.02. At Ploemeur, comparing a restricted sampling window with the full record shows how additional observations can narrow the range of plausible ages or reveal a persistent model–data mismatch. These tests and field applications show how PyAges supports an iterative, reproducible approach to testing hypotheses and refining what we infer about groundwater transit times from tracer observations.

Tracking decision for the next revision: retain the selective redline convention
used in r050. Track substantive revisions at sentence or phrase level and
integrate minor editorial changes consistently with that convention.
