# Results draft based on the final 1.0.2 campaign

This is an insertion-oriented working draft. Numerical statements are linked
to the immutable package at `C:\pyages-runs\article-1.0.2\article_package` and,
for the posterior-geometry additions, to the non-destructive read-only
post-processing directory at
`C:\pyages-runs\reviewer-rc1-m4-postprocessing-1.0.2-20261129-171624` and,
for the controlled objective-function analysis, to
`C:\pyages-runs\reviewer-rc1-m3-1.0.2-20261129-125428`.
Section numbers can be adapted to the manuscript. The authors must approve the
interpretation, especially for the cross-software comparison, the exploratory
mode-screen thresholds, and the Ploemeur F11 results.

## 3. Numerical qualification and synthetic experiments

### 3.1 Independent qualification of the forward calculations

The forward calculations were assessed against an independent reference over
270 cases covering PFM (45 cases), EMM (45 cases), EPM (90 cases), and DM
(90 cases). All 270 cases satisfied the versioned two-regime qualification
contract. The contract evaluates symmetric relative differences when the
reference concentration is at least 0.1 % of the maximum absolute input-history
concentration and absolute differences below that concentration level. Of the
270 cases, 237 were evaluated in the significant-concentration regime and 33
in the near-zero regime; no invalid or failed case was recorded. The largest
observed fraction of the applicable tolerance budget was 0.546. These results
qualify the numerical forward operator over the tested models and parameter
ranges (Supplement S1).

Evidence: `diagnostics/supplement_s1_forward_summary.json` and
`supporting_data/supplement_s1_forward_results.csv`.

### 3.2 Paired comparison with TracerLPM

The paired comparison comprised 480 EPM and DM inversions using CFC-11,
CFC-12, CFC-113, and SF6, divided into 48 groups spanning the prescribed true
ages, shape parameters, and relative noise levels. PyAges and TracerLPM both
completed all 480 inversions successfully (Table 3). Across the complete
design, the median absolute difference between the inferred ages was 0.513 yr,
whereas the root-mean-square difference was 13.786 yr. This contrast indicates
that the pooled root-mean-square difference was controlled by a comparatively
small set of large discrepancies rather than by the typical paired case.

Solutions reached at least one parameter bound in 128 PyAges inversions and
77 TracerLPM inversions. Boundary contacts were retained in the analysis
because they provide information about weakly constrained or difficult parts
of the design; they were not counted as execution failures. Consequently, the
pooled statistics do not support a global ranking of the two tools. The
grouped results in Table 3 are used instead to distinguish model, noise, age,
and boundary effects.

To isolate the effect of the loss function, all 480 PyAges cases were
re-optimized with either relative L1 or relative L2 while retaining identical
observations, parameter bounds, starting points, the Powell optimizer, and
numerical settings. Both branches completed all 480 cases. Relative L2
produced a smaller absolute mean-age error in 288 cases, compared with 187 for
L1 and five ties; the median errors were 1.79 and 2.13 yr, respectively
(Holm-adjusted paired Wilcoxon `p = 2.7e-6`). Recovery of the second parameter
did not differ clearly between the objectives (223 cases favouring L2, 215
favouring L1, and 42 ties; `p = 0.181`). Aligning PyAges with the relative-L1
criterion used by TracerLPM reduced the median absolute between-software age
difference from 0.514 to 0.322 yr, but did not improve recovery of the
generating parameters. Objective choice therefore contributes to the typical
differences between the tools, without supporting a general ranking of either
loss function or software. Full paired results, boundary counts, and six
retained local-minimization exceptions are reported in Appendix B.

Evidence: `tables/table3_pyages_tracerlpm_cases.csv`,
`tables/table3_pyages_tracerlpm_summary.json`, and
`reports/00_pyages_tracerlpm.md`; controlled objective-function evidence:
`C:\pyages-runs\reviewer-rc1-m3-1.0.2-20261129-125428\analysis\full\results-paired.csv`
and `analysis/final/scientific-summary.json`.

### 3.3 Posterior geometry of the shifted-exponential benchmark

All 19 synthetic shifted-exponential experiments met the convergence criteria.
Eighteen cases used five final chains of 10 000 iterations, whereas case 10
used only the five final chains extended to 20 000 iterations. The superseded
10 000-iteration chains for case 10 were not pooled with the final chains.
After the campaign burn-in and retained-sample convention were applied, the
pooled posteriors contained 39 995 samples for each ordinary case and 79 995
samples for case 10. The canonical split-R-hat and ESS values are retained
without changing their definitions.

For each of `mu`, `t0`, and MTT, the generating value lay within the
2.5–97.5 % posterior interval in all 19 cases and within the 10–90 % interval
in 18 cases (Table 4). Case 5, generated with `mu = 1 yr` and `t0 = 40 yr`,
was the only case for which the three generating quantities fell just outside
their respective 10–90 % intervals. Across the 19 experiments, the median
absolute differences between the posterior median and the generating value
were 1.672 yr for `mu`, 0.570 yr for `t0`, and 0.469 yr for MTT.

The posterior geometry shows strong equifinality between `mu` and `t0`.
Across the 19 configurations, the median Pearson and Spearman correlations are
-0.951 and -0.949, respectively. The median posterior standard deviations
relative to the generating values are 32.1 % for `mu`, 26.6 % for `t0`, and
8.6 % for MTT. The corresponding median relative half-widths of the central
10–90 % intervals are 40.8 %, 34.2 %, and 11.0 %. Thus, the two model
parameters can compensate along a negatively correlated ridge while the
row-wise quantity `MTT = mu + t0` remains substantially better constrained.

Figure 2 illustrates this geometry for case 9 (`mu = 10 yr`, `t0 = 30 yr`).
The pooled posterior contains 39 995 retained samples, with Pearson
correlation -0.9711. The generating MTT of 40 yr is close to the posterior
median of 40.27 yr and lies within its central 10–90 % interval of
37.90–43.74 yr. The revised figure shows the joint ridge, the marginal
distributions of `mu` and `t0`, and the narrower marginal distribution of MTT.

Apparent secondary peaks were examined across several smoothing levels and in
the individual chains, together with the joint posterior geometry. No stable
separated marginal modes or joint posterior groups were identified in the 19
cases. The `mu` marginals of cases 2, 5, and 8 contain smoothing-sensitive
shoulders. These findings distinguish equifinality and marginal asymmetry from
multimodality, but the exploratory check is not a formal test of unimodality.
The synthetic concentrations were not randomly
perturbed; the posterior widths therefore reflect the assumed 8 %
observation-error model and parameter non-uniqueness rather than repeated noisy
realisations.

Evidence: `tables/table4.csv`,
`tables/shifted_exponential_posterior_summaries.csv`,
`diagnostics/shifted_exponential_convergence.csv`, and
`supporting_data/figure2_chain_samples.csv`, supplemented by
`C:\pyages-runs\reviewer-rc1-m4-postprocessing-1.0.2-20261129-171624\case_metrics.csv`,
`modality_screen.csv`, `joint_geometry.csv`, and `summary.json`.

## 4. Applications and sensitivity analyses

### 4.1 Reproduction of the Holten H4 fractions

The H4 analysis converged for all seven wells. The maximum split-Rhat was
1.00768 and the minimum effective sample size was 406.39. Four wells required
20 000 steps per chain; the remaining three used 10 000 steps per chain. The
final results include the documented symmetric fallback proposals used for
73-29 and 85-34 after the initial proposals did not satisfy the convergence
criteria.

The PyAges posterior medians closely reproduced the 28 age fractions reported
by Visser et al. (2013) (Figure 3). The mean absolute error was 0.00545, the
root-mean-square error was 0.00705, and the maximum absolute error was 0.01799.
All 28 absolute differences were below 0.02. The comparison therefore shows
agreement with the published H4 fractions for the seven wells and four age
classes examined here.

Evidence: `tables/holten_visser_vs_pyages.csv`,
`tables/holten_h4_posterior_summaries.csv`, and
`diagnostics/holten_h4_convergence.csv`.

### 4.2 Sensitivity of the Holten fractions to the prior

The independent analysis with a Dirichlet(1,1,1,1) prior also converged for all
seven wells, with a maximum split-Rhat of 1.00555 and a minimum effective
sample size of 730.57. Across the 28 fractions, the median absolute difference
between the canonical and Dirichlet posterior medians was 0.00571 and the
maximum difference was 0.02141 (Figure C1). The mean absolute difference from
the Visser fractions was 0.00545 under the canonical latent-uniform prior and
0.00745 under the Dirichlet prior. Thus, the main pattern of age fractions was
retained in this sensitivity experiment, while non-negligible prior effects
remained for individual fractions. The result is interpreted as a quantified
prior sensitivity rather than as prior independence.

Evidence: `tables/holten_prior_robustness_fractions.csv`,
`diagnostics/holten_prior_global_metrics.csv`, and
`diagnostics/holten_prior_dirichlet1_convergence.csv`.

### 4.3 Ploemeur shifted-exponential calibrations

All four shifted-exponential calibrations for wells F09 and F11 met the MCMC
convergence criteria. The maximum split-Rhat was 1.00214 and the minimum bulk
and tail effective sample sizes were 1740.59 and 1839.16, respectively. The
posterior-predictive calculations preserved the pairing of `mu` and `t0` by
using complete posterior rows rather than recombining marginal samples.

For F09, the full-record calibration yielded a median `t50` of 4.18 yr with a
10–90 % credible interval of 1.53–8.08 yr, compared with 13.29 yr
(6.21–20.28 yr) for the independently calibrated 2014–2015 window. The
corresponding normalized data-misfit values, `sqrt(J/m)`, were 0.802 and 0.344.
The time-series predictions in Figure 4 show that the full record constrains a
younger solution, whereas the short independent window permits older ages.
Because the two calibrations use different numbers of observations, the age
difference cannot be attributed solely to record length.

For F11, the full-record posterior converged to a median `t50` of 85.38 yr
(84.70–85.99 yr), but the normalized data misfit was 4.256. The posterior
median normalized RMSE values were 4.073 for CFC-11, 4.402 for CFC-12, and
4.294 for CFC-113. The mismatch among tracers is visible in Figure 4 and was
retained without removing a tracer or altering its error term. F11 therefore
provides a case in which numerical convergence of the posterior coexists with
poor model–data agreement.

Evidence: `tables/ploemeur_shifted_exponential_summary.csv`,
`diagnostics/ploemeur_shifted_exponential_convergence.csv`,
`diagnostics/ploemeur_tracer_fit.csv`, and
`supporting_data/figure4_prediction_intervals.csv`.

### 4.4 Sensitivity to the physical inverse-Gaussian model

All six posterior ensembles in the physical inverse-Gaussian workflow met the
convergence criteria. The maximum split-Rhat was 1.00475, and the minimum bulk
and tail effective sample sizes were 863.17 and 364.67. The F09 full-series
posterior required all six automatic extensions and retained 82 000 states per
chain; the other five ensembles retained 10 000 states per chain. The
independent distribution-equivalence test produced a maximum CFC concentration
difference of `9.805e-13 pptv`, with zero reported differences for the PDF,
CDF, and `t50` test quantities.

For the full F09 record, the median `t50` was 5.82 yr under the physical
inverse-Gaussian model, compared with 4.18 yr under the shifted-exponential
model, and the 10–90 % intervals overlapped. For the full F11 record, the
corresponding medians were 97.45 and 85.38 yr, with non-overlapping 10–90 %
intervals; the shifted-exponential result was also associated with the poor
tracer fit described above. For the 2014–2015 analyses, the median F11 `t50`
was 98.67 yr in the conditioned inverse-Gaussian workflow and 57.40 yr in the
independently calibrated shifted-exponential workflow. These latter values
quantify structural and conditioning sensitivity but are not a like-for-like
model comparison because the two workflows impose different conditioning.

Evidence: `tables/ploemeur_ig_stabilized.csv`,
`diagnostics/ig_*_convergence.csv`,
`diagnostics/ploemeur_ig_distribution_equivalence.csv`, and
`reports/04_ploemeur_ig_stabilized.md`.

## Author decisions before integration

1. Decide whether the TracerLPM comparison is discussed primarily as a
   software cross-check or as an identifiability experiment. The present draft
   avoids a global ranking.
2. Confirm the proposed central interpretation: negative `mu`-`t0`
   equifinality with substantially tighter MTT uncertainty.
3. Confirm the wording “quantified prior sensitivity” for Holten rather than
   the stronger term “prior robustness”.
4. Present F11 as a model-adequacy limitation and structural-sensitivity case,
   not as a successful age determination based on convergence alone.
5. Decide whether the inverse-Gaussian comparison belongs in the main Results
   or at the start of the Discussion with its detailed diagnostics in the
   supplement.
6. The author approved a proportionate presentation of the exploratory
   posterior-shape check: report whether apparent peaks persist across
   smoothing levels and individual chains, keep the detailed KDE settings in
   the reproducibility archive, and do not present the result as a proof of
   unimodality.
