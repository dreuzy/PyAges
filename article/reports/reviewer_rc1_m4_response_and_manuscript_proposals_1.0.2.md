# Reviewer RC1-M4 response and manuscript integration proposal

Date: 29 November 2026

Status: integrated as tracked changes in manuscript revision r020 and in the
working response-letter source on 29 November 2026. The numerical content is
based exclusively on read-only post-processing of the canonical PyAges 1.0.2
shifted-exponential chains; no MCMC chain was rerun.

Formatting convention for submission-facing reuse: the reviewer comment is
shown in blue, while the author response and evidence remain in the normal text
colour.

## Reviewer comment

<div style="color: #0000FF;">

The manuscript repeatedly discusses non-uniqueness, commonly referred to as
equifinality in hydrology. However, the posterior characteristics associated
with this phenomenon are not sufficiently explored. Equifinality may manifest
as strong parameter correlations, broad posterior regions, or multimodal
distributions. I suggest presenting additional figures demonstrating marginal
and bivariate posterior distributions to better illustrate parameter
equifinality and potential multimodality.

See DOI: 10.1002/2017WR020906.

</div>

## Recommended editorial scope

The current r019 manuscript already contains the central uncertainty result:
relative posterior spreads of 32.1 % for `mu`, 26.6 % for `t0`, and 8.6 % for
MTT, together with a median correlation of about -0.95. The revision should
therefore remain focused:

1. correct the sampling description for case 10;
2. qualify the current statement about separated modes with the documented
   exploratory KDE sensitivity analysis;
3. replace the single-panel Figure 2 with the validated three-panel proposal;
4. add a compact correlation/modality table and, if useful, one overview
   figure to Appendix C;
5. retain the 19 full diagnostic figures in the archive only.

## Exact manuscript changes proposed

### Section 3.2, sampling paragraph (r019 lines 340-347)

Replace the generic statement that every case used five 10 000-iteration
chains with:

> Following the calibration procedure described in Sect. 2.2.5, each case
> uses a 4,000-iteration pilot chain to estimate a fixed correlated proposal
> covariance. Eighteen cases then use five independent 10,000-iteration
> sampling chains with 20 % burn-in. For case 10, only the five final chains
> extended to 20,000 iterations are used; the superseded 10,000-iteration
> chains are not included a second time. This yields 39,995 retained samples
> for each ordinary case and 79,995 for case 10. All 19 cases satisfy the
> campaign split-R-hat < 1.01 convergence criterion. The reported ESS retains
> the canonical campaign definition as the sum of autocorrelation-based
> single-chain ESS values.

### Section 3.2, interpretation paragraph (r019 lines 352-361)

Replace the current paragraph by:

> The 8 % observational uncertainty is amplified substantially in the
> individual shifted-exponential parameters. Across the 19 configurations,
> the median posterior standard deviations relative to their target values
> are 32.1 % for μ, 26.6 % for t0, and 8.6 % for MTT. The corresponding median
> relative half-widths of the central 10-90 % intervals are 40.8 %, 34.2 %,
> and 11.0 %. This contrast reflects the strong negative posterior dependence
> between μ and t0: the median Pearson and Spearman correlations across the 19
> configurations are -0.951 and -0.949, respectively. Their individual
> contributions can therefore compensate along an equifinal ridge while their
> row-wise sum remains much better constrained. Figure 2 illustrates this
> trade-off for the target μ = 10 yr and t0 = 30 yr. For this case, Pearson
> r = -0.9711, while the MTT posterior has a median of 40.27 yr and a central
> 10-90 % interval of 37.90-43.74 yr. Exploratory marginal KDE screening over
> reasonable bandwidth multipliers (0.75, 1.0, and 1.5 times Scott's rule),
> together with joint-density and chain-specific checks, detected no robust
> separated modes in this case or across the 19 configurations. Three μ
> marginals (cases 2, 5, and 8) show smoothing-sensitive shoulders. These
> results support an interpretation in terms of equifinality rather than
> robust multimodality, but do not constitute a formal proof of unimodality.

### Figure 2 replacement (r019 lines 367-372)

Use `figure2_revised.pdf` for the manuscript and retain PNG/TIFF for editorial
workflow and submission requirements.

Proposed caption:

> **Figure 2.** Posterior geometry for shifted-exponential case 9, generated
> with an exponential timescale μ = 10 yr, a shift t0 = 30 yr, and MTT = 40
> yr. (A) Normalized root-mean-square data misfit, sqrt(J/4), calculated from
> CFC-11, CFC-12, CFC-113, and SF6 with an 8 % relative observational standard
> deviation, together with the 39,995 posterior samples retained from the five
> final chains; the star marks the generating parameter pair. (B) Marginal
> KDEs of μ and t0. Dotted lines mark the generating values; points and
> horizontal bars show posterior medians and central 10-90 % intervals.
> (C) Marginal posterior of the row-wise quantity MTT = μ + t0, with the same
> target, median, and interval conventions. The posterior follows a continuous
> negatively correlated ridge (Pearson r = -0.9711), whereas MTT is more
> tightly constrained, with median 40.27 yr and central 10-90 % interval
> 37.90-43.74 yr. The KDE curves are descriptive; the bandwidth-sensitivity
> analysis and mode-screen criteria are reported in Appendix C.

### Appendix C addition (after r019 line 755)

Add the following methods paragraph:

> Posterior-mode screening was exploratory and explicitly tested sensitivity
> to smoothing. The reference univariate KDE bandwidth followed Scott's rule;
> multipliers 0.75, 1.0, and 1.5 defined the reasonable sensitivity range,
> while 0.5 and 2.0 were retained as extreme diagnostics. Candidate peaks were
> required to satisfy a 5 % relative-prominence threshold and a minimum
> separation of 0.75 reference bandwidth. A robust multimodality candidate
> additionally had to persist across the three reasonable bandwidths, exhibit
> a reference-KDE valley ratio no greater than 0.80, and appear as multiple
> peaks in at least three of the five chain-specific reference KDEs. These
> criteria provide a reproducible screen, not a formal test of unimodality.

Then add a compact Table C3 containing, for each case, target `(mu, t0)`,
Pearson `r`, Spearman `rho`, marginal screen, and joint-geometry screen. The
wide uncertainty columns already summarized in Tables C1-C2 and the appendix
text need not be repeated. The complete machine-readable table remains in
`appendix_table.csv`; a ready-to-insert compact draft is provided in
`article/reports/table_c3_shifted_exponential_geometry_proposal_1.0.2.md`.

Suggested final Appendix C sentence:

> No robust separated marginal modes or joint posterior groups were detected.
> The μ marginals of cases 2, 5, and 8 contained smoothing-sensitive shoulders;
> peaks appearing only at the extreme 0.5 bandwidth multiplier were treated as
> smoothing artifacts rather than evidence of multimodality.

The compact cross-case graphic `appendix_geometry_overview.pdf` may be added
as Figure C1 if the authors consider that it adds value beyond Table C3.
Otherwise it should remain in the archive.

## Draft response to Reviewer 1, major comment 4

The response below follows the official reviewer wording reproduced above.

> **Response.** We characterized the posterior geometry of the
> shifted-exponential benchmark by post-processing the retained samples from
> the canonical PyAges 1.0.2 campaign; no MCMC chain was rerun. For each of the
> 18 ordinary configurations, the analysis uses the five final
> 10,000-iteration chains and 39,995 retained samples. Case 10 uses only the
> five final chains extended to 20,000 iterations, yielding 79,995 retained
> samples; the superseded 10,000-iteration chains are not counted twice. We
> calculated MTT = μ + t0 for each paired posterior draw and retained the
> canonical split-R-hat and ESS diagnostics.
>
> The new analysis shows a strong negative dependence between μ and t0. Across
> the 19 configurations, the median Pearson correlation is -0.951 and the
> median Spearman correlation is -0.949. The median posterior standard
> deviations relative to the generating values are 32.1% for μ, 26.6% for
> t0, and 8.6% for MTT; the corresponding median relative half-widths of the
> central 10–90% intervals are 40.8%, 34.2%, and 11.0%. Thus, μ and t0 can
> compensate along an equifinal ridge, while their row-wise sum is much better
> constrained. For the representative case shown in revised Figure 2
> (μ = 10 yr, t0 = 30 yr), Pearson r = -0.9711 and the MTT posterior median is
> 40.27 yr with a central 10–90% interval of 37.90–43.74 yr.
>
> We also screened the pooled and chain-specific marginal distributions for
> separated modes using KDEs with explicit bandwidth sensitivity, and examined
> the joint posterior geometry. No robust separated marginal modes or joint
> posterior groups were detected in the 19 cases. Three μ marginals (cases 2,
> 5, and 8) show shoulders that are sensitive to smoothing; peaks visible only
> at the narrowest diagnostic bandwidth were classified as smoothing
> artifacts. We have deliberately described this as an exploratory screen and
> not as a formal demonstration of unimodality.
>
> We revised Sect. 3.2 to quantify these correlations and uncertainty ratios,
> replaced Figure 2 with a three-panel figure showing the joint ridge, the μ
> and t0 marginals, and the better-constrained MTT posterior, and expanded
> Appendix C with the bandwidth-sensitivity method and a 19-case correlation
> and mode-screen summary. Full per-case and per-chain diagnostics are supplied
> in the reproducibility archive.

## Artifact map

- post-processing root:
  `C:\pyages-runs\reviewer-rc1-m4-postprocessing-1.0.2-20261129-171624`;
- main quantitative source: `case_metrics.csv`;
- complete exploratory screen: `modality_screen.csv` and
  `joint_geometry.csv`;
- compact Appendix C proposal: `appendix_table.csv` and `appendix_table.md`;
- ready-to-insert compact Table C3 draft:
  `article/reports/table_c3_shifted_exponential_geometry_proposal_1.0.2.md`;
- revised Figure 2: `figure2_revised.pdf`, `.png`, and `.tiff`;
- optional Appendix C overview: `appendix_geometry_overview.pdf` and `.png`;
- provenance and integrity: `manifest.json` and `checksums.sha256`.

## Decisions requiring author validation

1. Approve the KDE prominence, separation, valley, persistence, and
   chain-consistency thresholds before publication.
2. Approve the phrase "no robust separated modes were detected" and retain the
   explicit statement that this is not a proof of unimodality.
3. Decide whether cases 2, 5, and 8 should be named in the main text or only in
   Appendix C.
4. Decide whether the compact overview becomes Figure C1 or remains archive
   material.
