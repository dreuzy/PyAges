# r080 section structure and discussion-flow audit

## Scope

Revision r080 responds to the author review of r079. It changes the placement
and flow of existing material without changing the numerical evidence. The
discretization results are brought into a dedicated Sect. 3.1, the USGS
interpretation is integrated into the following Discussion paragraph, and the
Introduction no longer starts a new paragraph immediately before the PyAges
architecture statement.

## Manuscript changes

- The PyAges architecture statement now follows the related-software paragraph
  without an intervening paragraph break.
- A new Sect. 3.1, “Forward-operator accuracy and discretization behavior,”
  contains the 270-case qualification, the fixed-grid alignment mechanism, the
  approximately 380% and 55% maximum errors, and the limitation that the result
  is not a universal speed advantage.
- The previous inverse benchmark and Bayesian subsections consequently become
  Sects. 3.2 and 3.3. All explicit internal section references were updated.
- Appendix A3 retains the experimental design, Figure A1, and detailed timing
  evidence, but points to Sect. 3.1 for the principal interpretation instead of
  repeating it in full.
- The standalone USGS Discussion paragraph was removed. Its essential contrast
  between forward reproducibility and parameter identifiability now opens the
  following synthesis paragraph and leads directly into the shifted-
  exponential, Holten, and Ploemeur examples.

## Tracking and equivalence

The tracked r080 file preserves the r079 accepted view as its rollback boundary
and adds 20 revision nodes authored by `Authors`: 9 insertions and 11 deletions,
including the paragraph-mark deletions needed for the two paragraph merges.
The tracked final-view text is identical to the clean r080 text, and rejecting
the r080 revisions restores the accepted r079 text. ZIP integrity passed for
both manuscript files.

Final SHA-256 values:

- tracked r080:
  `1A52B545AD7F80CE4F342FAD6732E57D5CC3B74EA4797B4AD1F9B0AB6E4920D9`;
- clean r080:
  `E5B89204075BCEA821C9361ADE2DAE757E96ABAF29EF4C1EB43540F6FD66135E`;
- response-to-reviewers r080:
  `546F087F8B09AA8FAB2C00B1A737804EADD0736933D1760503316E6DF736A18F`.

## Response-letter synchronization

The response letter now refers to Sect. 3.1 for the discretization result,
Sect. 3.2 for the direct PyAges–TracerLPM benchmark, and Sect. 3.3 for Bayesian
uncertainty and identifiability. Its 37 reviewer-comment paragraphs remain blue,
internal decision notes remain excluded, and the DOCX contains no revision
nodes.

## Visual verification boundary

The structural, textual, revision, rollback, and archive-integrity checks are
complete. The packaged LibreOffice renderer was not available in the local
runtime and the local Word session was not responsive. As a fallback, the
manuscript and response letter were rendered to 32-page and 11-page PDFs,
respectively, through Pandoc and a headless browser. Every fallback page was
inspected, with the modified manuscript pages and the final response-letter
pages also checked at full size; no clipping, overlap, or flow defect was found
in the changed prose. This fallback does not certify exact Word pagination or
equation layout because Pandoc does not reproduce every Word equation and style
identically. A final check in responsive desktop Word remains advisable before
submission.
