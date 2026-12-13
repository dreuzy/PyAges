# r079 USGS and discretization consolidation audit

## Scope and status

Revision r079 integrates the USGS--TracerLPM reproduction and identifiability
study into the latest r078 manuscript, which already contains the revised
discretization and numerical-performance wording. The consolidation therefore
preserves the current response to RC2-M2 while adding the evidence needed for
RC2-M4. It does not replace the field examples in Sect. 4.1--4.2 or present the
published TracerLPM interpretations as independent age measurements.

The submission-facing response letter has been updated in parallel. RC2-M4 is
now answered from the completed deterministic comparison and the MCMC results
available at the analysis cutoff. Author approval is still required for the
705/195 cutoff wording and for the decision on whether to add a synthesis
figure or a dedicated appendix.

## Text now present in the manuscript

Section 4.3 reports a comparison against 1,138 published reference
calculations, of which 900 met the eligibility criteria. All 900 retained
forward calculations were reproduced below the stated 0.25 RMS error-unit
criterion. Standard replay was sufficient for 705 cases; 195 required the
documented historical-compatibility path.

The deterministic multi-start comparison reports recovery within 5% for 831
of 900 cases. The posterior-identifiability analysis is explicitly restricted
to the completed 705-case standard-replay subset. It separates the strong
one-parameter results from the weaker two- and three-parameter results and
states that forward agreement is not evidence of parameter identifiability.

The Abstract, Discussion, Conclusion, Appendix E, and bibliography have been
updated consistently with Sect. 4.3. The discretization explanation, Appendix
A3, and the shortened numerical-performance discussion from r078 are retained.

## Tracking and equivalence

- The tracked r079 file preserves all revision history from tracked r078 and
  adds 19 revision nodes authored by `Authors` (13 insertions and 6 deletions).
- The new revisions cover the Abstract, Sect. 4, Sect. 4.3, the Discussion,
  Conclusion, Appendix E, and the two USGS references.
- The tracked final-view text is identical to the clean r079 text.
- Rejecting only the 19 r079 revisions restores the accepted text of the
  tracked r078 base.
- The inherited nested-revision inventory is unchanged, and the clean r079
  file contains no revision nodes.

Final SHA-256 values:

- tracked r079:
  `2B15FE7BBFCFBD2474E2FA34A4191C2F1451B3F95F5794CA589D5C608C539568`;
- clean r079:
  `59794D9BDDF5E1E09D8DFD44AAD7AD19CAD7F29A23B615197B0C0F4285A0BAD4`;
- response-to-reviewers DOCX:
  `0C5489B168120CF1CED2E2E8AB2479D8899D1D9B0234DDB4C7E3EF877362A220`.

## Verification

The OOXML audit confirms the revision counts, the final-view equivalence, and
the r078 rollback boundary. The focused shifted-discretization and integration-
regime tests passed: 13 passed and 1 skipped. ZIP integrity also passed for the
tracked manuscript, clean manuscript, and response letter. The response letter
contains 37 blue reviewer-comment paragraphs, no revision nodes, and no leaked
internal decision notes.

Word rendering could not be completed in this run: background Word automation
stalled before document opening, the Windows control helper was unavailable,
and the independent fallback renderer also timed out. The structural and text-
equivalence checks are complete, but final Word pagination and page-by-page
visual inspection remain to be repeated when Word is responsive.

## Remaining author decisions

Before submission, the authors should approve the description of the 705-case
completed standard-replay MCMC subset and the exclusion of the 195-case
historical-compatibility campaign at the analysis cutoff. They should also
decide whether the quantitative synthesis in Sect. 4.3 is sufficient without a
new figure or dedicated appendix. Final page and line references belong in the
response letter only after the manuscript pagination is frozen.
