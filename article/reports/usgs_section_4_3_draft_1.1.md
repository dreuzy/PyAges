# Sect. 4.3 — updated USGS–TracerLPM manuscript draft

## Status and reporting boundary

This draft updates the prose prepared for Sect. 4.3 after completion of the
adaptive parallel-tempering campaign and its targeted ESS extensions. The
primary MCMC result is the common-budget tempered rescue of the ordinary-MH
failures. The later, outcome-selected extensions are reported separately and
must not be presented as a uniform-cost comparison.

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
from the published point, and 741 (82.3%) remained within 1%. The L1 and
chi-square optima were mutually separated by less than 1% of the parameter
ranges in 782 cases (86.9%). The increasing frequency of larger offsets with
model dimension, despite forward agreement, indicates flat or alternative
minima and parameter compensation rather than disagreement between the forward
implementations.

Posterior sampling was performed for the 705 standard-replay cases. After
adapting chain length and, when required, proposal scaling, valley-aligned
proposals, or parallel tempering to posterior difficulty, 663 of the 705
sampled cases (94.0%) met the adopted \(\widehat R\) and effective-sample-size
criteria. The remaining 42 cases did not satisfy these numerical criteria
within the largest computational budget explored. Thus, nearly all sampled
inversions were numerically qualified, although the required computational
effort and sampling strategy varied among cases.

The MCMC and deterministic results were also globally coherent. Across the 705
cases evaluated by both approaches, the best MCMC sample was within 5% of the
allowed parameter-range scale of at least one deterministic optimum in 685
cases (97.2%), and within 1% in 665 cases (94.3%), based on the normalized RMS
parameter distance. The two approaches therefore located essentially the same
low-objective regions: deterministic optimization identified the minima,
whereas MCMC characterized the extent and geometry of the surrounding
compatible valleys, including parameter compensation.

For each qualified posterior, parameter identifiability was summarized using
the half-width of the central 75% posterior interval relative to the posterior
median:

\[
\frac{\Delta\theta_j^{75}}{|\widetilde{\theta}_j|}
=
\frac{\theta_{j,87.5}-\theta_{j,12.5}}
{2|\widetilde{\theta}_j|},
\]

where \(\theta_{j,12.5}\) and \(\theta_{j,87.5}\) are the endpoints of the
central 75% interval and \(\widetilde{\theta}_j\) is the posterior median.
Across the qualified posteriors, the median largest parameter-wise relative
half-width was 0.03 (interquartile range: 0.02–0.19), and 79 of 663 inversions
(11.9%) contained at least one parameter with a relative half-width above 0.5. Among
multi-parameter inversions, the median maximum absolute posterior Pearson
correlation was 0.72; this correlation reached at least 0.75 in 98 of 199
cases (49.2%) and at least 0.90 in 65 cases (32.7%). Nevertheless, 52 of the 79
inversions containing a weakly constrained individual parameter (65.8%)
retained at least one derived travel-time moment or quantile with a relative
half-width below 0.2. Parameter combinations or emergent quantities can
therefore remain well determined even when individual parameters are broad or
strongly correlated.

Case-level inputs, deterministic solutions, posterior summaries, convergence
diagnostics, identifiability metrics, and final qualification status for all
900 inversions are provided in the online case catalogue, with the complete
machine-readable record and retained computational artefacts archived in the
versioned Zenodo reproduction record (Data availability).

## Editorial consequences

- Use **663/705 (94.0%)** as the consolidated posterior-diagnostic coverage,
  while retaining **642/705 (91.1%)** as the common-budget tempered endpoint.
- Describe **21/22** only as the yield of targeted longer runs, not as an
  unbiased tempering success rate.
- Replace the old dimensional endpoint (441/464, 29/223, 0/18) by the final
  one (464/464, 188/223, 11/18), while preserving the old values as the
  ordinary-MH baseline.
- Keep 900 as the deterministic denominator and 705 as the posterior-analysis
  denominator; the 233-case campaign was a rescue subset, not a new field
  corpus.
- Do not infer equal-cost superiority, national representativeness, or physical
  truth from convergence against published conditional interpretations.
