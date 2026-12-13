# r077 discretization clarification audit

## Scope and status

Revision r077 closes the missing bridge to the discretization tests identified
in the r074 manuscript audit. It consolidates the approved r075 Discussion and
Conclusion wording with the r076 discretization clarification. No new numerical
experiment was run for this edit; Figure A1 was regenerated from the existing
qualification tables after correction of its displayed terminology.

The parallel `clean_r076_usgs_tracerlpm_section` file is not part of this
revision. It concerns RC2-M4, which remains open pending author validation, and
must not be merged implicitly with the RC2-M2 discretization correction.

## Text now present in the manuscript

Before Sect. 3.1, the manuscript now explains that moving the minimum transit
time across successive fixed-grid nodes changes the sampled density
discontinuously and produces artificial oscillations. It reports the largest
tested error for an exponential scale of 0.1 yr: about 380% with 200 Simpson
intervals and 55% with 1,000 intervals.

Appendix A3 identifies the saw-tooth pattern as a grid-phase artifact. It states
that the fixed-grid rule changes abruptly as successive nodes enter the
non-zero support, whereas the adaptive and CDF–partial-first-moment curves
remain smooth.

Figure A1 now uses “Minimum transit time t0 (yr)” and “Maximum absolute relative
error (%)”. The response to Reviewer 2, Major Comment 2, uses the same mechanism,
values, limitations, and terminology.

## Tracking and equivalence

- The tracked r077 file retains the preceding tracked history and adds three
  tracked paragraph replacements to incorporate the approved Discussion text.
- The two discretization paragraphs remain true tracked insertions authored by
  `Authors`.
- The tracked final-view text is identical to the clean r077 text.
- Only `word/document.xml` differs between tracked r076 and tracked r077.
- The clean r077 file contains no revision nodes.

Final SHA-256 values:

- tracked r077:
  `3A59F4F8587394DF0C4C61EC5DB6F7C2BB23E713298856F88B1F56A6A45B4736`;
- clean r077:
  `8DCE52DF6E526335740F02BFE1086EA146CF0212FA6A6FAC28DBD6CAEC959C56`;
- corrected Figure A1 source:
  `0E72273BBA86BF1913BC303EAA98C0BBD566E24B56933CF1548BF1F863EA2F6B`.

## Verification

The OOXML audit passed with six new revision nodes for the consolidated
Discussion replacements and no revisions in the clean file. Word rendered both
documents to 48 pages, and the normalized text of their final-view PDFs is
identical. The clean document is byte-for-byte identical to the previously
inspected clean r076 file; the changed Discussion pages in the tracked final
view were inspected again. No clipping, overlap, broken table, displaced
caption, or pagination difference was found.

The focused shifted-discretization qualification tests also passed: 9 passed
and 1 skipped.
