# r082 Figure 2 and reviewer-only tracking audit

## Scope

Revision r082 retains only the CFC-11 prediction panel in Figure 2 and applies
the established reviewer-only Track Changes policy to the current manuscript.
The scientific values and the surrounding Sect. 3.1 text are unchanged.

## Figure 2

- The former residual-regularity and accuracy-envelope panels are absent.
- The retained CFC-11 panel is regenerated from
  `results/shifted_exponential_discretization/cfc11_sweep.csv` for
  \(\mu = 0.1\) yr.
- Adaptive quadrature is shown as a thick black curve and PyAges as a blue
  dashed curve with open markers. The two fixed-grid Simpson curves are placed
  in the background with lighter strokes.
- The caption now describes the single retained panel and states explicitly
  that Adaptive and PyAges overlap at the plotted scale.

## Track Changes policy

The final tracked manuscript preserves the pre-existing reviewer-facing
revision history through r079. The author-directed r080 reorganization and the
structural parts of r081 are accepted: paragraph merging, subsection creation,
figure movement, caption and figure-number changes, and removal of the former
Appendix A3 no longer appear as revisions.

The final substantive Sect. 3.1 additions remain tracked: the numerical-test
motivation, the shifted-exponential discretization analysis, and the
complementary 270-case verification. The Figure 2 image and caption are
untracked. Four late revision IDs remain for those three reviewer-facing
paragraphs (`1290`, `1292`, `1309`, and `1310`); all other post-r079 revision
IDs were accepted.

## Validation

- DOCX ZIP integrity passed for the tracked and clean files.
- The accepted text of the tracked manuscript is identical to the clean
  manuscript.
- The clean manuscript contains no revision nodes.
- The tracked manuscript retains 405 revision nodes, all authored by
  `Authors`; its only post-r079 revision IDs are the four listed above.
- Figure 2 is embedded as a 2405 x 1573 PNG, and both manuscripts contain the
  same seven drawings.
- The figure and caption contain no revision wrappers.
- Both manuscripts render to 31 pages in the Pandoc/Edge fallback. Every page
  was inspected, with page 10 checked at full resolution; no clipping,
  overlap, detached caption, or layout defect was found.
- LibreOffice was unavailable, and Pandoc does not reproduce all Word equation
  objects exactly; the fallback therefore verifies page flow and figure
  placement rather than exact desktop-Word pagination.

## Deliverables and hashes

- Tracked manuscript:
  `PyAges_GMD_revision_1.1_tracked_r082_figure2_reviewer_only.docx`
  — SHA-256
  `825E2646886AA85A71910127FDA30140A6CA9FB944CE3B77CB753DE21137877E`.
- Clean manuscript:
  `PyAges_GMD_revision_1.1_clean_r082_figure2.docx`
  — SHA-256
  `50F04B420992FEDC27CD7AE2BF0053F316D7C52864D1A8C0E29ADA26828B11D5`.

The r081 response letter remains synchronized: it refers to Figure 2 without
describing the removed panels, so no response-letter wording change was
required.
