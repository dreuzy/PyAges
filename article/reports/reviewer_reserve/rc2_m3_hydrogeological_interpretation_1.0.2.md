# RC2-M3 — hydrogeological interpretation evidence note

Date: 30 November 2026

Status: manuscript clarification integrated; Holten, complemented by the
controlled Ploemeur observation-period contrast, is retained as a sufficient
field demonstration for this comment.

## Reviewer request

<div style="color: #0000FF;">

Reviewer 2 asks the authors to demonstrate how recharge, aquifer structure,
flow conditions, abstraction, and other independent hydrogeological knowledge
inform model structure and parameter constraints. The purpose is to move from
a close fit toward a defensible conditional interpretation without simply
adding mathematical flexibility.

</div>

## Claim-to-evidence map

| Interpretation point | Evidence introduced in r031 and retained in current revision r035 | Boundary |
|---|---|---|
| Site knowledge enters before inversion. | Sect. 2.1 separates the likelihood from physically justified bounds and informative priors. | PyAges does not infer the conceptual model automatically. |
| Holten represents mixtures in long-screened production wells. | Sect. 4.1 states that the wells mix a broad age range and uses the four published age classes. | The four-bin structure is a benchmark choice, not proof that it is uniquely correct. |
| Recharge and tracer transformations are explicit. | Site-specific tritium and krypton-85 inputs, modern argon-39, coupled tritium/tritiogenic-helium calculation, and gas-correction conventions are stated. | Published corrections and input conventions remain conditional scientific assumptions. |
| Vadose transit is independent information. | A fixed two-year unsaturated-zone delay shifts the tritium input before saturated recharge and includes decay and daughter production. | The delay is not estimated or revalidated in this article. |
| The old-age component has a physical interpretation. | The unbounded class uses the published old-water end member; the text warns that it is not a point mass at 310 years. | Alternative old-water signatures were not tested. |
| Prior influence is testable. | Appendix D compares the baseline stick-breaking prior with a symmetric Dirichlet prior while retaining observations and scientific components. | Limited sensitivity to this prior change does not remove LPM or tracer-process uncertainty. |
| More data can expose failure rather than guarantee a fit. | At Ploemeur, the same stationary shifted-exponential workflow is used for the restricted window and full record; F11 retains systematic tracer discrepancies. | The comparison does not identify which unmodeled mechanism causes the discrepancy. |

## Response logic

The Holten case is the principal answer because it shows several independent
choices entering a field inversion before parameter sampling. The Ploemeur
case complements it by holding the model fixed and showing that a longer
record can reveal incompatibility. Together they demonstrate controlled
interpretation without claiming automatic selection of the correct TTD.

## Remaining limitation

The current article does not perform a quantitative conceptual-model
sensitivity spanning recharge, aquifer structure, flow, and abstraction in one
site. Such a complete demonstration would require a separate field study or a
declared sensitivity campaign and is not required for the present response. It
must not be simulated through stronger prose or by adding an increasingly
flexible LPM to the existing campaign.

## Decision recorded

The Holten example, together with the controlled Ploemeur diagnostic, is
sufficient for the reviewer response. Holten demonstrates how independent
site knowledge enters the model structure and parameterization before
inversion; Ploemeur demonstrates sensitivity to the observation period and
retains an unsuccessful interpretation. The response must nevertheless state
that pumping, recharge regime, aquifer geometry, and hydroclimatic change were
not varied quantitatively. This decision does not authorize a new calculation.

