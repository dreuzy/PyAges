# Sect. 4.3 — updated USGS–TracerLPM manuscript draft

## Status and reporting boundary

This draft reflects the completed ordinary-MH, adaptive-tempering, and
diagnostic-guided extension stages available on 9 December 2026. The
common-protocol endpoint and the later targeted extensions are reported
separately because the latter do not constitute an equal-cost sampler
comparison.

## Proposed manuscript text

### 4.3 Large-scale evaluation against published USGS–TracerLPM interpretations

We evaluated PyAges against the public USGS–TracerLPM release proposed by the
reviewer. The reported TracerLPM solutions were treated as conditional
reference interpretations rather than independent measurements of groundwater
age. Of 1,138 available reference calculations, 900 defined an individual
target that could be reconstructed under a documented numerical contract. We
excluded 202 composite references because their component calculations or
weights were not reported and 36 references because the information required
for reconstruction was incomplete. These eligibility decisions were made
before optimization and were therefore independent of PyAges performance.

At the published parameter values, all 900 eligible forward calculations were
reproduced below the prespecified threshold of 0.25 RMS observation-error
units. Standard PyAges calculations reproduced 705 cases; the other 195
required explicit historical-compatibility settings for input histories,
oldest-value extension, unsaturated-zone delay, or the historical TracerLPM
dispersion-model implementation. Bounded multi-start optimizations were then
performed with both the historical relative-L1 objective and an
uncertainty-weighted chi-square objective. For 831 of 900 cases (92.3%), both
objective-specific optima remained within 5% of the allowed parameter ranges
from the published point, and 741 (82.3%) remained within 1%. The increasing
frequency of larger offsets with model dimension, despite complete forward
agreement, indicates flat or alternative minima and parameter compensation
rather than disagreement between the forward implementations.

Posterior sampling was performed for the 705 standard-replay cases. Ordinary
multi-chain MH met the numerical qualification criteria in 470 cases. Under
the common tempering protocol, adaptive parallel tempering increased this total
to 642 cases; longer runs, valley-aligned proposals, and diagnostic-guided
extensions raised the final qualification rate to all 705 cases. All 464
one-parameter, all 223 two-parameter, and all 18 three-parameter inversions met
the common criteria. These changes improved exploration
of strongly correlated posterior valleys without altering the forward model or
posterior target.

Numerical qualification did not imply that every parameter was separately
identifiable. Strong posterior compensation remained common, whereas derived
travel-time moments or quantiles could be more stable than the individual
parameters. The enhanced sampling workflow therefore provided interpretable
posterior summaries for all cases while retaining explicit diagnostics for
residual non-identifiability.

Case-level inputs, deterministic solutions, posterior summaries, convergence
diagnostics, identifiability metrics, and final qualification status are
provided in the online case catalogue, with the complete machine-readable
record and retained computational artefacts archived in the versioned Zenodo
reproduction record (Data availability).

## Editorial consequences

- Use **705/705 (100%)** as the current final posterior-diagnostic coverage.
- Retain **470/705** as the ordinary-MH endpoint and **642/705** as the common
  tempering-protocol endpoint.
- Describe the later improvements only as yields of diagnostic-guided
  extensions, not as an equal-cost sampler comparison.
- Report the current dimensional endpoint as **464/464**, **223/223**, and
  **18/18** for one-, two-, and three-parameter inversions.
- Keep 900 as the deterministic denominator and 705 as the posterior-analysis
  denominator.
- Do not infer national representativeness, physical truth, or narrow
  identifiability from numerical qualification against published conditional
  interpretations.
