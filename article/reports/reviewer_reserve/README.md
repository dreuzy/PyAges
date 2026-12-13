# Reviewer evidence reserve

This directory contains evidence notes for reviewer comments that cannot be
handled safely by a short entry in the response letter. A separate note is
useful only when at least one of the following applies:

- the answer depends on a software or data version boundary;
- several source files or external references must be reconciled;
- a numerical campaign or archived post-processing result must be preserved;
- the wording depends on a scientific decision that remains with the authors.

Simple terminology, formatting, and citation corrections stay in the global
response letter. Each evidence note records the relevant reviewer comment,
claim-to-evidence links, manuscript wording, exclusions, and decisions still
requiring author approval. The response letter remains the submission-facing
document; these notes are supporting material retained in reserve.
The current submission-facing file is `../reviewer_response_draft_1.1.md`;
`../reviewer_response_draft_1.0.2.md` is retained as the earlier working draft.

Formatting convention: whenever reviewer wording or a provisional summary of
it is reproduced in these notes, it is shown in blue. Author responses,
analysis, evidence, and decision records remain in the normal text colour.
For a final Word response letter, map these blocks to a dedicated `Reviewer
Comment` paragraph style with font colour `#0000FF`; do not rely on a direct
Markdown-to-DOCX conversion to preserve inline HTML colour.

Current RC2-M1 notes:

- `rc2_m1_tracer_boundary_1.0.2.md`: separates frozen 1.0.2 tracer evidence
  from Unreleased developments;
- `rc2_m1_software_comparison_draft_1.0.2.md`: detailed source-based comparison
  retained as an evidence note after consolidation of the compact Table G1 in
  tracked revision r039;
- `rc2_m1_response_and_manuscript_proposals_1.0.2.md`: submission-facing
  response, main-text additions, and integrated Appendix G with Table G1.
- `../../../docs/reports/external_comparison_bridge_boundary_2026-12-01.md`:
  separates the in-repository TracerLPM validation, the external DREAM-family
  study, and the author-reported PyTracerLab bridge; it defines the evidence
  gate required before changing the current no-direct-test statement.

Current RC2-M2 note:

- `rc2_m2_numerical_value_1.0.2.md`: separates numerical verification from
  demonstrated practical value and records the boundary on cost claims.
- `r077_discretization_clarification_audit_1.1.md`: records the preceding
  consolidation of the main-text explanation, Appendix A3, and Figure A1.
- `r078_discretization_clarity_performance_audit_1.1.md`: records the current
  wording, which retains “saw-tooth pattern”, clarifies the analytical and
  numerical references, and shortens Appendix A4 around numerical performance.
- `r080_structure_discussion_audit_1.1.md`: records the current Sect. 3.1
  placement of the discretization result, the resulting Sect. 3.2–3.3 reference
  updates, and the integrated USGS Discussion flow.
- `r081_section31_consolidation_audit_1.1.md`: records the consolidation of the
  moving-support experiment and its figure in Sect. 3.1, removal of Appendix
  A3, figure renumbering, and the retained complementary roles of Appendices A2
  and A4.

Current RC2-M4 feasibility material:

- `rc2_m4_usgs_feasibility_prompt_1.0.2.md`: defines a staged audit of the USGS
  dataset, isolated tests, human decision gates, and the evidence required
  before any broader campaign can be proposed. The audit and staged
  deterministic study have been completed in an external versioned workspace;
  interpretation and representativeness still require author validation.
- `rc2_m4_section_4_3_structure_1.1.md`: preserves the original structure and
  evidence gates used to design Sect. 4.3.
- `r079_usgs_discretization_consolidation_audit_1.1.md`: records the tracked
  integration of the USGS study with the current discretization and numerical-
  performance wording, together with the remaining author decision on the
  705/195 analysis-cutoff boundary.

Current RC1-M2 note:

- `rc1_m2_sampler_options_1.0.2.md`: records the completed external matched
  comparison and the decision to retain Metropolis–Hastings for the current
  low-dimensional PyAges problems.
- `rc1_m2_dream_feasibility_1.0.2.md`: preserves the earlier architecture audit
  and the conditional DREAM(ZS) integration route, together with the later
  evidence that the route should not be activated on the present results.

Current RC2-M3 note:

- `rc2_m3_hydrogeological_interpretation_1.0.2.md`: maps the Holten and
  Ploemeur assumptions to the reviewer's request and records the decision that
  they provide a sufficient field demonstration without implying a broader
  conceptual-model sensitivity campaign.

## Current decision status

| Comment | Status | Author check needed before closure |
| --- | --- | --- |
| RC1-M2 | Closed | External matched comparison completed; retain MH and do not add DREAM on the present low-dimensional evidence. |
| RC1 minor 7 | Closed | Current Figure 1 plus Sect. 2.2 approved; no architecture expansion is required. |
| RC2-M1 | Closed | Compact version-specific Table G1 retained in r039; feature availability is separated from qualification, the PyTracerLab preprint status is stated, and the documented PyAges evidence base is made explicit without ranking future maintenance. |
| RC2-M2 | Closed | The response claims numerical robustness and controlled reuse, not a general speed, cost, or superiority result. |
| RC2-M3 | Closed | Holten is the primary hydrogeological demonstration, complemented by the Ploemeur observation-period contrast, within the stated limits. |
| RC2-M4 | Addressed — author review | Sect. 4.3 and the corresponding response are present in r080; approve the 705-case completed MCMC subset, the explicit exclusion of the 195-case historical-compatibility campaign at the analysis cutoff, and whether a synthesis figure or dedicated appendix is still required. |

All substantive comments now have manuscript text and a response. RC2-M4 still
requires explicit author approval of the submission-facing interpretation;
the remaining global work is final wording, page/line references, and a
cross-check against the stabilized manuscript. PyAges 1.1 is the intended
publication release. No release or tag is created before the response has been
submitted.

The submission-facing Markdown letter keeps internal decision notes inside
HTML comments. They remain available to the authors but are not displayed with
the reviewer comments and responses.

Pending manuscript wording approved after r050 is stored in
`r050_pending_text_decisions_1.1.md`. This reserve note does not modify the
current tracked manuscript or authorize a new DOCX revision on its own.
