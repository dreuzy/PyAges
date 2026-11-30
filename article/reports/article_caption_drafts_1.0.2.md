# Draft captions for the final article figures — campaign 1.0.2

These captions are factual working drafts based on the immutable editorial
package in `C:\pyages-runs\article-1.0.2\article_package` and, for revised
Figure 2, the non-destructive read-only post-processing directory
`C:\pyages-runs\reviewer-rc1-m4-postprocessing-1.0.2-20261129-171624`.
Scientific wording and journal style remain to be approved by the authors.

The controlled objective-function captions additionally use
`C:\pyages-runs\reviewer-rc1-m3-1.0.2-20261129-125428`.

## Figure 2 — synthetic shifted-exponential experiment

**Figure 2.** Posterior geometry for shifted-exponential case 9, generated
with an exponential timescale `mu = 10 yr`, a shift `t0 = 30 yr`, and
`MTT = 40 yr`. (A) Normalized root-mean-square data misfit,
`sqrt(J_data/4)`, calculated from CFC-11, CFC-12, CFC-113, and SF6 with an
8 % relative observational standard deviation, together with the 39 995
posterior samples retained from the five final chains; the star marks the
generating parameter pair. (B) Marginal KDEs of `mu` and `t0`. Dotted lines
mark the generating values; points and horizontal bars show posterior medians
and central 10–90 % intervals. (C) Marginal posterior of the row-wise quantity
`MTT = mu + t0`, with the same target, median, and interval conventions. The
posterior follows a continuous negatively correlated ridge (Pearson
`r = -0.9711`), whereas MTT is more tightly constrained, with median 40.27 yr
and central 10–90 % interval 37.90–43.74 yr. The KDE curves are descriptive;
the bandwidth-sensitivity analysis and mode-screen criteria are reported in
Appendix C.

Sources: `C:\pyages-runs\reviewer-rc1-m4-postprocessing-1.0.2-20261129-171624\figure2_revised.pdf`,
`case_metrics.csv`, `modality_screen.csv`, and the canonical
`supporting_data/figure2_objective_grid.csv` and
`supporting_data/figure2_chain_samples.csv`.

## Figure 3 — Holten H4 reproduction

**Figure 3.** Comparison of four H4 age fractions inferred with PyAges for
seven Holten wells and the fractions reported by Visser et al. (2013).
Panels show the fractions for (a) 0–20 yr, (b) 20–40 yr, (c) 40–60 yr, and
(d) more than 60 yr. Blue symbols and horizontal bars are posterior medians
and 10–90 % credible intervals from PyAges; orange diamonds are the published
Visser fractions. Across the 28 fractions, the mean absolute error is 0.00545,
the root-mean-square error is 0.00705, and the maximum absolute error is
0.01799.

Sources: `figures/figure3_holten_h4.pdf`,
`tables/holten_visser_vs_pyages.csv`, and
`tables/holten_h4_posterior_summaries.csv`.

## Figure 4 — Ploemeur shifted-exponential calibrations

**Figure 4.** Observed and posterior-predicted atmospheric-equivalent mixing
ratios of CFC-11, CFC-12, and CFC-113 for wells F11 (a–c) and F09 (d–f).
Black symbols and error bars show observations with the 20 % relative error
used in the likelihood; orange circles identify observations used in the
independent 2014–2015-only calibrations. Blue and red curves show posterior
median predictions from the full-record and 2014–2015-only calibrations,
respectively, and shaded bands show their 10–90 % posterior predictive
intervals. For F09, the full record constrains a younger solution than the
independent short window. For F11, the disagreement among the three tracers is
retained: convergence of the posterior does not imply an adequate fit to the
observations.

Sources: `figures/figure4_ploemeur_shifted_exponential.pdf`,
`supporting_data/figure4_prediction_intervals.csv`,
`supporting_data/figure4_rowwise_predictions.csv.gz`, and
`diagnostics/ploemeur_tracer_fit.csv`.

## Figure C1 — Holten prior sensitivity

**Figure C1.** Sensitivity of the Holten H4 posterior age fractions to the
prior. Panels show the fractions for (a) 0–20 yr, (b) 20–40 yr,
(c) 40–60 yr, and (d) more than 60 yr for seven wells. Blue circles and
horizontal bars show posterior medians and 10–90 % credible intervals under
the canonical latent-uniform prior; orange diamonds and bars show the same
quantities under a Dirichlet(1,1,1,1) prior on the four fractions. The median
absolute change in the posterior fraction medians is 0.00571 and the maximum
change is 0.02141. The comparison quantifies the prior sensitivity of this
experiment and should not be described as complete prior independence.

Sources: `figures/figureC1_holten_prior_sensitivity.pdf`,
`tables/holten_prior_robustness_fractions.csv`, and
`diagnostics/holten_prior_global_metrics.csv`.

## Table 3 — PyAges–TracerLPM comparison

**Table 3.** Paired PyAges and TracerLPM inversion results for 480 synthetic
EPM and DM cases spanning true ages, model-shape parameters, and relative
noise levels from 1 % to 20 %. Results are summarized by groups of ten random
realisations. Both tools completed all 480 inversions. Boundary contacts are
reported separately from execution success because they identify difficult
or weakly constrained cases.

Sources: `tables/table3_pyages_tracerlpm_cases.csv` and
`tables/table3_pyages_tracerlpm_summary.json`.

## Table B3 — controlled L1 and L2 sensitivity

**Table B3.** Paired parameter-recovery results for the 480 synthetic PyAges
cases optimized with relative L1 and relative L2. The two branches retain the
same observations, bounds, starting points, Powell optimizer, and numerical
settings. Counts identify the objective yielding the smaller absolute recovery
error within each case. Reported `p` values are paired Wilcoxon signed-rank
tests with Holm adjustment across the six overall and model-stratified
comparisons. Boundary solutions and six documented local-minimization
exceptions are retained.

## Figure B1 — paired recovery errors for L1 and L2

**Figure B1.** Paired absolute parameter-recovery errors for 480 synthetic
PyAges inversions optimized with relative L1 (horizontal axes) and relative L2
(vertical axes). Panels show mean-age and second-parameter errors for EPM and
DM. Points below the 1:1 line favour L2; colours indicate whether either
solution reaches a parameter bound. All cases, including boundary solutions
and six documented local-minimization exceptions, are retained.

## Table 4 — shifted-exponential posterior summaries

**Table 4.** Generating parameters, synthetic tracer concentrations, and
posterior summaries for 19 shifted-exponential experiments. Concentrations
were generated without added random perturbations and analysed with an 8 %
relative error model. Each result pools five independently validated chains;
case 10 was extended to 20 000 steps per chain and all other cases used
10 000 steps per chain. Targets fall within the 2.5–97.5 % posterior interval
for `mu`, `t0`, and MTT in all 19 cases.

Sources: `tables/table4.md`, `tables/table4.csv`, and
`diagnostics/shifted_exponential_convergence.csv`.
