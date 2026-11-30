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
  tracked revision r035;
- `rc2_m1_response_and_manuscript_proposals_1.0.2.md`: submission-facing
  response, main-text additions, and integrated Appendix G with Table G1.

Current RC2-M2 note:

- `rc2_m2_numerical_value_1.0.2.md`: separates numerical verification from
  demonstrated practical value and records the boundary on cost claims.

Current RC2-M4 feasibility prompt:

- `rc2_m4_usgs_feasibility_prompt_1.0.2.md`: defines a staged audit of the USGS
  dataset, which is now in progress, together with optional isolated smoke
  tests, human decision gates, and the evidence required before any broader
  campaign can be proposed.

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
| RC2-M1 | Closed | Compact version-specific Table G1 retained in r035; the 19-model current-source versus 12-model frozen-campaign distinction, the separation of availability from qualification, and the documented software-design and method-traceability choices are retained. |
| RC2-M2 | Closed | The response claims numerical robustness and controlled reuse, not a general speed, cost, or superiority result. |
| RC2-M3 | Closed | Holten is the primary hydrogeological demonstration, complemented by the Ploemeur observation-period contrast, within the stated limits. |
| RC2-M4 | Open | Review the USGS source/compatibility audit before selecting sites or authorizing any pilot or broader campaign. |

RC2-M4 is the only substantive comment that remains open. All other reviewer
comments are closed or require only final wording, page/line references, and a
cross-check against the stabilized manuscript. The working software and
evidence boundary remains PyAges 1.0.2; no release or tag is created during
reviewer-response preparation.

The submission-facing Markdown letter keeps internal decision notes inside
HTML comments. They remain available to the authors but are not displayed with
the reviewer comments and responses.
