# r081 Sect. 3.1 consolidation audit

## Scope

Revision r081 consolidates the moving-support discretization experiment in
Sect. 3.1. It removes the former Appendix A3, moves its figure into the main
text as Figure 2, and renumbers the subsequent main-text figures as Figures
3–5. Appendix A4 retains the broader 41-case, 12-family qualification, while
Appendix A2 retains the detailed independent 270-case verification.

## Main-text result

Sect. 3.1 now opens by explaining why calibration and Bayesian sampling require
an accurate and smooth forward response as parameters change. The second
paragraph contains the shifted-exponential test design, the grid-alignment
mechanism, the 380% and 55% fixed-grid errors, the accuracy-dependent cost
ratios of approximately 6, 70, and 570, and the principal conclusions of the
broader LPM qualification. Absolute wall-clock timings and the illustrative
MCMC time projections were removed. The section then introduces the independent
270-case verification as a complementary test and reports its two limiting
discrepancies.

## Tracking and structural checks

The tracked r081 file adds 34 revision nodes authored by `Authors`: 14
insertions and 20 deletions. Its accepted view is textually identical to the
clean r081 file, and rejecting the r081 revisions restores the accepted r080
text. The accepted document retains seven drawings, the former Figure A1 is
present as Figure 2, and the subsequent figure captions and references are
numbered consistently through Figure 5. The former Appendix A3 heading and all
references to Appendix A3 or Figure A1 are absent. ZIP integrity passed for
both manuscript files.

Final SHA-256 values:

- tracked r081:
  `0E56B4B565DF6BBE3412D8F90406D2D3FEB610C6F1C3C2BE215DFC76ECB774E4`;
- clean r081:
  `A8CABB78AF836EB2F6B78D9712D76DDF65DDE38BA0CB5D1FCA9454ADE8B4251E`;
- response-to-reviewers r081:
  `8D659300F524D70ECCCEC945A0C988FF55076233DB5549A934FD572913800837`.

## Response-letter synchronization

The response letter now identifies the discretization figure as Figure 2 and
the shifted-exponential posterior figure as Figure 3. The obsolete Appendix A3
references were removed. Its 37 reviewer-comment paragraphs remain blue, no
tracked revisions are present, and internal decision notes remain excluded.

## Visual verification boundary

The packaged LibreOffice renderer was unavailable. As a fallback, the clean
manuscript and response letter were rendered through Pandoc and a headless
browser to 31-page and 11-page PDFs. Every page was inspected, and the modified
Sect. 3.1, Figure 2, Appendix A2–A4 transition, and synchronized response page
were also checked at full size. No clipping, overlap, detached caption, or flow
defect was found in the changed material. Pandoc does not reproduce every Word
equation and style identically, so exact Word pagination and equation layout
should still be checked in responsive desktop Word before submission.
