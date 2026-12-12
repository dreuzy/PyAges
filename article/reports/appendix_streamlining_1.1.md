# Appendix streamlining for manuscript revision r066

## Decision

Revision r066 replaces the six appendices A--F in r065 with five compact
appendices A--E. The accepted-text extraction decreases from 15,025 to 13,471
words, a reduction of 1,554 words (10.3%) for the complete manuscript. The r066
final view contains 55 pages and 333 tracked revisions after revision-author
normalization.

The editorial rule is to retain in the manuscript the question, minimum method,
principal evidence, limitation, and conclusion needed to interpret each
appendix. Full configurations, case-level results, and version-specific detail
move to the public documentation or immutable publication archive.

## New structure

| Appendix | Retained manuscript content | Explicit conclusion |
|---|---|---|
| A. Numerical implementation, verification, and discretization | Adaptive interval rule, 270-case independent qualification, shifted-exponential shift sweep, and 41-case/12-family regime test | The production grid has an explicit criterion, the forward values pass the independent contract, and CDF--partial-first-moment integration avoids severe fixed-grid requirements in identifiable but non-universal regimes. |
| B. Common metrics and objective-function sensitivity | Common L1/L2 measures and mappings, compact paired results, boundary counts, exceptions, and Figure B1; main-text Table 3 is not repeated | Objective alignment explains part of the cross-software difference, but no objective is uniformly better and the second parameter remains sensitive. |
| C. Posterior dependence and shape assessment | One 19-case correlation/shape table; main-text Table 4 and its marginal summaries are not repeated | The posteriors support a mostly continuous equifinality ridge; smoothing-sensitive shoulders are retained as warnings, not declared modes. |
| D. Robustness of field applications | D1 Holten prior sensitivity and D2 Ploemeur observation-error sensitivity | The principal field interpretations survive the controlled tests, while prior, error-model, and tracer--LPM adequacy limitations remain explicit. |
| E. Related software | Five-row compact comparison for PyAges 1.1, PyTracerLab 0.2.9, and TracerLPM 1.1.0 | The tools overlap but differ in interface, extensibility, inference, and reproducibility; the evidence does not establish a general ranking. |

## Detail retained outside the manuscript

- [Scientific validation](../../docs/science/validation.md) holds the
  qualification summary and historical 133-case baseline.
- [Reproducibility](../../docs/science/reproducibility.md) maps Appendices
  A2--A4, B, C, D1, and D2 to analysis identifiers and archived outputs.
- [Inference](../../docs/science/inference.md) gives the complete exploratory
  posterior-shape screening protocol.
- [Field case studies](../../docs/science/case-studies.md) gives the Holten and
  Ploemeur sensitivity designs, diagnostics, numerical results, and
  interpretation.
- [Related software](../../docs/reference/related-software.md) retains the
  extended eight-row version-specific feature and evidence matrix.
- [Extended discretization source](shifted_discretization_manuscript_integrated.md)
  retains the detailed work counts, parameter regimes, limitations, and output
  inventory supporting Appendix A3--A4.

## Cross-reference changes

- Holten prior sensitivity: Appendix D becomes Appendix D1.
- Ploemeur uncertainty sensitivity: Appendix E and Figure E1 become Appendix D2
  and Figure D1.
- Software comparison: Appendix F and Table F1 become Appendix E and Table E1.
- The objective-sensitivity table becomes Table B1; the posterior-shape table
  becomes Table C1.

The tracked manuscript is stored at
`.artifacts/manuscript-review/reviewer-response-2026-11-28/10_working/PyAges_GMD_revision_1.1_tracked_r066.docx`.
