# Manuscript length, appendix, and literature audit — PyAges 1.1 through r054

Date: 2 December 2026

## Overall conclusion

The manuscript is now substantially shorter and remains centered on a software
and numerical-method contribution. The field cases support that contribution:
Holten tests reproduction of an external interpretation, and Ploemeur tests
what additional temporal information and an uncertainty sensitivity reveal.
The text no longer attempts to turn either application into a complete site
study.

The current 555-line main text is a reasonable stopping point. Forcing it to
approximately 550 lines would mostly require removing reproducibility details
from the numerical methods or code-and-data section, which would be poorly
aligned with GMD's expectations for model and software papers. GMD does not
state a fixed manuscript line or word limit in its submission guidance.

Revision r054 supersedes r053 as the current manuscript base. It integrates
the recovered abstract wording that positions PyAges around systematic
comparison of tracer, model, forward, and inverse choices, and presents the
numerical assessment in three stages. The accepted view remains 62 pages; the
last main-text line is 555 and Appendix A starts at line 556. No result or
scientific conclusion changed. Revision r053 retained the approved abstract,
Introduction closing, and MCMC diagnostic wording and combined the architecture
and configuration descriptions. The last main-text line was then 552. Revision
r052 joined the
identifiability conclusion to the preceding paragraph and clarified the
Ploemeur sensitivity wording. Revision r053 removed the premature field-case
summary from the opening of Sect. 3 and clarifies the paired L1/L2 comparison,
including an earlier reference to Appendix B. These updates do not change the
appendix or literature recommendations below.

## Length and structure

| Measure | r046 | r049 | r054 |
|---|---:|---:|---:|
| Main-text words before Appendix A, using the same XML word-count rule | 9,010 | 7,945 | not recalculated |
| Last main-text line | about 628 | 574 | 555 |
| Accepted-view pages | 66 | 63 | 62 |
| Main text, including code/data availability | — | 30 pages | 29 pages |
| Appendices A–G | — | 21 pages | 21 pages |
| References | — | 12 pages | 12 pages |

The line target of fewer than 600 is met. The remaining distance to 550 lines
is not, by itself, a scientific or journal requirement.

## Ploemeur revision

The revised section now:

- cites the data source and the H+ architecture in one sentence:
  `The observations come from the H+ Ploemeur dataset (INSU CNRS, 2005;
  de Dreuzy et al., 2006).`;
- retains the reason for the 20% observational uncertainty without treating it
  as analytical precision or a universal optimum;
- removes the repeated statement about the common forward operator and the
  repeated Ploemeur chain-design description;
- combines the definition of the reported median transit time, the convergence
  result, and the introduction to Fig. 4;
- states the F09 result once: the longer declining record resolves an age
  ambiguity left by the restricted window;
- states the F11 result once: the longer record exposes tracer inconsistency and
  therefore a failed assumption rather than simply narrowing the posterior;
- closes with the sensitivity result: the full-record/window ordering remains
  through 30% under the tested proportional-error model, although absolute F09
  estimates and the F11 mismatch are not insensitive to the error model.

This is the appropriate level for the PyAges article. The fuller site-specific
hydrogeological interpretation remains in the companion study.

## Appendices versus supplementary material

GMD's submission guidance allows appendices for technical or theoretical
developments, figures, and tables that belong to the scientific argument.
Supplementary material is intended for material that cannot reasonably be
included in the paper or its appendices; it should not carry additional
scientific interpretation beyond the manuscript. See:

- https://www.geoscientific-model-development.net/submission.html
- https://www.geoscientific-model-development.net/about/manuscript_types.html

| Appendix | Role | Recommendation |
|---|---|---|
| A | Numerical implementation and independent forward qualification | Keep. It supports the central numerical claim. |
| B | Common metrics, parameter mappings, and paired L1/L2 results | Keep. It is necessary to interpret the cross-software comparison fairly. |
| C | Posterior summaries and exploratory posterior-shape checks | Keep. It supports the equifinality and identifiability conclusions. |
| D | Holten prior sensitivity | Keep. It qualifies the field benchmark. |
| E | Reproducibility-case mapping and command interface | Keep for the revision; Table E2 could later move to project documentation if page pressure becomes material. |
| F | Ploemeur uncertainty sensitivity | Keep. It contains scientific results and interpretation and is therefore not a good supplement-only candidate. |
| G | Version-specific software comparison | Keep. It directly answers a major reviewer concern. |

The machine-readable case-level tables, scripts, environments, manifests, and
full outputs belong in the DOI-backed reproducibility archive rather than in a
supplementary PDF. They are already treated that way. A future USGS analysis,
if approved for inclusion, should place its principal scientific result in the
main text and its large case-level outputs in the archive; an additional
appendix is justified only for tables or diagnostics needed to follow the
argument.

## Literature coverage

The bibliography now contains 85 entries. It already covers the principal
areas required by the manuscript:

- foundational LPM and environmental-tracer formulations;
- groundwater-age terminology and residence-time theory;
- classical tracer workbooks and software;
- Bayesian groundwater-age inference and identifiability;
- multi-tracer and time-series applications;
- transient and StorAge Selection formulations;
- MCMC convergence diagnostics;
- software reproducibility and the software packages compared in Appendix G.

Two high-value synthesis references were missing and have been added:

1. Turnadge and Smerdon (2014), a broad review of environmental-tracer modeling
   in groundwater, DOI `10.1016/j.jhydrol.2014.10.056`;
2. de Dreuzy and Ginn (2016), a synthesis framing residence times in subsurface
   hydrological systems, DOI `10.1016/j.jhydrol.2016.11.046`.

No additional citation is presently necessary merely to increase bibliography
size. The following references are conditional rather than currently missing:

- a DREAM-method reference would be needed in the manuscript only if DREAM were
  discussed there; the external feasibility result currently belongs in the
  response to Reviewer 1;
- Jurgens et al. (2022) and the associated USGS data release should be cited if
  RC2-M4 results enter the paper;
- a terminology-focused reference such as Suckow (2014) would be useful only if
  the manuscript expands its discussion of groundwater-age terminology.

## Coverage of de Dreuzy and H+ work

The relevant author and H+ corpus is represented without adding unrelated
self-citations:

- de Dreuzy et al. (2006) is cited with the H+ Ploemeur data record, which is
  the precise place where the database architecture matters;
- the H+ dataset itself is cited as INSU CNRS (2005);
- Le Borgne et al. (2004) and Ruelleu et al. (2010) establish the Ploemeur site
  context;
- de Dreuzy and Ginn (2016) now supports the broader residence-time framing;
- Leray et al. (2012, 2019), Marçais et al. (2015, 2018), Massoudieh et al.
  (2014a), and Gauvain et al. (2021) support the hydrogeological interpretation,
  TTD, and time-series arguments where they are used;
- the companion long-term CFC study is cited as de Dreuzy et al. (in review).

The current self-citation level is scientifically justified. Adding more of
the author's publications without a direct claim to support would weaken the
bibliographic balance rather than strengthen it.

## Reference and policy point requiring action

GMD permits an in-review work to be cited during peer review when it is made
available to the reviewers. It cannot normally remain as an inaccessible
`in review` citation in the final accepted article. The companion Ploemeur
manuscript should therefore be supplied confidentially with the revision and,
before final acceptance, replaced by an accepted reference or a stable public
preprint DOI.

## Recommended next actions

1. Keep r054 as the stable manuscript base while RC2-M4 is assessed.
2. Do not shorten the main text further solely to reach 550 lines.
3. Supply the companion Ploemeur manuscript to the editor/reviewers and prepare
   its final citable record.
4. If the USGS analysis is accepted scientifically, add only the minimum main
   result and archive the complete case-level evidence.
5. Add final page and line references to the response letter after that last
   structural decision.
