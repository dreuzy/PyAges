# Sect. 4.3 — updated USGS–TracerLPM manuscript draft

## Status and reporting boundary

This draft updates the prose prepared for Sect. 4.3 after completion of the
adaptive parallel-tempering campaign, its targeted ESS extensions and the
completed diagnostic-led recovery stages. The primary MCMC result is the
common-budget tempered rescue of the ordinary-MH failures. The later,
outcome-selected extensions are reported separately and must not be presented
as a uniform-cost comparison.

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

Posterior sampling was performed for the 705 standard-replay cases. Ordinary
multi-chain sampling followed by adaptive parallel tempering at a common rescue
budget qualified 642 cases. A first set of targeted extensions increased this
total to 663. A subsequent registered recovery campaign, selected from the 42
remaining cases after inspection of the diagnostics, qualified 27 additional
cases. The consolidated result is therefore 690 of 705 sampled cases (97.9%)
meeting the adopted \(\widehat R\) and effective-sample-size criteria; 15 cases
did not meet every gate at their largest completed budget. The targeted stages
are reported as diagnostic-led recovery yields, not as a uniform-cost sampler
comparison.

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
half-width was 0.03 (interquartile range: 0.02–0.21), and 98 of 690 inversions
(14.2%) contained at least one parameter with a relative half-width above 0.5.
Among multi-parameter inversions, the median maximum absolute posterior Pearson
correlation was 0.79; this correlation reached at least 0.75 in 118 of 226
cases (52.2%) and at least 0.90 in 82 cases (36.3%). Nevertheless, 69 of the 98
inversions containing a weakly constrained individual parameter (70.4%)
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

- Use **690/705 (97.9%)** as the consolidated posterior-diagnostic coverage,
  while retaining **642/705 (91.1%)** as the common-budget tempered endpoint
  and **663/705 (94.0%)** as the first targeted-extension endpoint.
- Describe **21/22** and the later **27/42** only as yields of diagnostic-led
  recovery stages, not as unbiased tempering success rates.
- Replace the old dimensional endpoint (441/464, 29/223, 0/18) by the final
  one (464/464, 211/223, 15/18), while preserving the old values as the
  ordinary-MH baseline.
- Keep 900 as the deterministic denominator and 705 as the posterior-analysis
  denominator; the 233-case campaign was a rescue subset, not a new field
  corpus.
- Do not infer equal-cost superiority, national representativeness, or physical
  truth from convergence against published conditional interpretations.
