# R078 audit of the discretization wording and Appendix A4

## Scope

R078 revises only the presentation of the discretization evidence. It does not
add or rerun numerical experiments. The benchmark values, Figure A1, and the
underlying qualification evidence are unchanged from r077.

The requested editorial choices are:

- retain the expression *saw-tooth pattern*;
- make Appendix A3 more explicit about what is varied and what constitutes a
  reference calculation;
- shorten Appendix A4;
- emphasize numerical performance and controlled accuracy rather than an
  optimum computation time.

## Changes made

### Main text

The separate discretization paragraph in Sect. 3 has been removed. Its useful
content is now folded into the preceding results overview. The compact bridge
states that fixed-grid Simpson integration can develop artificial saw-tooth
oscillations as a narrow or shifted distribution crosses grid nodes, whereas
the CDF--partial-first-moment formulation remains smooth. It also states that
the latter avoids irregular grid refinement in difficult regimes, while
smooth distributions can be evaluated efficiently on a prepared grid. The
claim is explicitly framed as robust numerical performance across contrasting
LPM shapes, not as a universal speed advantage.

### Appendix A3

The title is now **Effects of grid resolution and distribution position**.
The text distinguishes the two references used in the test:

- the synthetic linear response has a closed-form analytical result;
- the interpolated 2010 CFC-11 response is evaluated with independent,
  high-accuracy adaptive Gauss--Kronrod quadrature.

Gauss--Kronrod quadrature is therefore not presented as an exact analytical
solution. It is the independent high-accuracy numerical reference for the
tracer-history test. The result paragraph and the Figure A1 caption retain
the expression *saw-tooth pattern* and connect it concretely to changes in the
set of fixed grid nodes that sample the non-zero density.

### Appendix A4

The title is now **Numerical performance across continuous LPM families**.
The section has been reduced to two paragraphs. It reports the resolution
needed to meet the 0.1% accuracy target, identifies the difficult boundary-peak
regimes, and contrasts them with smooth inverse-Gaussian and lognormal cases.
Detailed timing ratios and language suggesting a generally optimal computation
time have been removed. The conclusion is deliberately regime-specific: the
CDF--partial-first-moment formulation maintains controlled accuracy without
distribution-specific grid refinement in the difficult cases, while prepared
fixed grids remain efficient for smooth distributions.

## Tracking and integrity audit

- Tracked DOCX SHA-256:
  `88C432F0C2B6B29FEC777C71D6D25B20DA5D08184116FB4FFA6F5B72CEE8D452`.
- Clean DOCX SHA-256:
  `9AD5EB13DEED87E2810212644BF0DDD240D1080A8CB6D8223C318F9E4047F137`.
- The tracked deliverable is byte-identical to the audited working copy.
- Only `word/document.xml` differs from the r077 bases.
- R078 adds nine insertions and nine deletions, all attributed to `Authors`.
- The clean version contains no revision nodes.
- The reconstructed final view of the tracked version matches the clean
  version exactly.
- The document setting for tracked changes remains enabled.

The structural audit passes (`AUDIT_R078_PASS`). Microsoft Word rendering could
not be automated in the current session because both COM export and Windows UI
control were unresponsive. R077 had previously passed complete visual QA; r078
changes text only and introduces no style, section, relationship, media, or
numbering changes.

## Scientific regression test

`tests/scripts/qualification/test_benchmark_shifted_exponential_discretization.py`
passes with **9 passed, 1 skipped**. The skip is the existing optional case and
is not introduced by r078.
