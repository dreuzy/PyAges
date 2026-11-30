# RC2 M2 numerical verification and demonstrated value

Date: 30 November 2026

Status: response integrated in the global reviewer-response draft. The
manuscript wording was consolidated in tracked revision r031 and is retained
in the current tracked revision r035; no additional numerical campaign was
made for this response.

## Scope of the comment

<div style="color: #0000FF;">

RC2-M2 asks for a clear distinction between two questions:

1. whether the PyAges implementation solves the selected equations reliably;
2. what practical scientific work is enabled by the numerical formulation and
   modular architecture.

The broader comparison with other tools belongs to RC2-M1. RC2-M2 therefore
refers to that response and does not repeat the software comparison.

</div>

## Argument allocation

- **Numerical verification:** the independent 270-case campaign qualifies the
  forward operator across the tested LPM families, parameter ranges, grid
  refinements, and significant or near-zero concentration regimes.
- **Reason for a shared operator:** tracer responses and LPMs can differ in
  temporal resolution, shape, shift, and continuity. A common qualified
  convolution pathway reduces the risk that a new component introduces an
  unrelated numerical treatment.
- **Demonstrated practical value:** the controlled L1/L2 comparison and the
  10/20/30% observational-uncertainty analysis vary one assumption while
  retaining the rest of the scientific workflow.
- **Interpretive benefit:** differences between controlled analyses can be
  related more directly to the scientific choice being tested.

## Response text

The 270-case campaign verifies the forward calculation across four classical
LPM families and several grid refinements, including cases with concentrations
close to zero. It does not test computational speed. The
CDF–partial-first-moment formulation computes continuous interval
contributions from probability mass and first moment, while discrete masses
are evaluated directly. This provides one calculation path for LPMs with
contrasting shapes instead of requiring a separate numerical treatment for
each case.

The practical evidence is narrower than a general performance claim. The
L1/L2 and observational-uncertainty analyses retain the same forward
calculation while changing one modeling choice. Differences between those
analyses can therefore be attributed more directly to that choice. We revised
the manuscript to distinguish this demonstrated use from untested claims about
computational cost or general software superiority.

## Evidence consolidated in r031 and retained in r035

- Sect. 3 distinguishes verification from evaluation.
- Appendix A documents the independent 270-case qualification.
- Sect. 5.3 connects numerical qualification to the exercised workflow.
- Appendix G distinguishes feature comparison from qualification evidence.
- The L1/L2 and observational-uncertainty analyses provide controlled examples
  in which one assumption changes while the remaining workflow is retained.

## Boundary of the claim

The revision establishes numerical consistency and controlled reuse. It does
not establish a universal runtime advantage. A quantitative computational-cost
claim would require a dedicated benchmark at matched accuracy or matched cost
and is not needed for the present response.

## Remaining author checks

- insert the official reviewer wording verbatim from the authors' copy;
- add final page and line references after manuscript stabilization;
- approve the final interpretation that controlled reuse is the practical
  benefit emphasized in this response.
