# RC2-M4 — proposed structure for a future Sect. 4.3

## Status

This is a reserve note, not manuscript text. The ongoing USGS campaign must
finish and its scientific interpretation must be approved before any of the
material below is inserted in the manuscript or the reviewer-response letter.

## Purpose of Sect. 4.3

The section should test whether the numerical and software choices documented
in the preceding sections remain usable across a broader set of field cases.
It should not present the published TracerLPM interpretations as independent
ground truth, nor turn the software paper into a general reassessment of USGS
groundwater ages.

## Proposed main-text structure

### 4.3.1 Dataset and comparison boundary

- identify the USGS release, the hydrogeological strata retained, and the
  tracer/model combinations that can be represented comparably;
- separate measured data, preprocessing assumptions, and existing modeled
  interpretations;
- state which cases were excluded and why.

### 4.3.2 Matched comparison design

- describe the common observations, parameter bounds, tracer inputs, and
  objective used for the matched comparison;
- distinguish direct calculations, deterministic calibration, and any
  selected posterior analysis;
- report software versions and reproducibility records without repeating the
  full manifest in the main text.

### 4.3.3 Results across hydrogeological and numerical behaviours

Organize results by the behaviours tested, rather than as a site-by-site
catalogue:

- agreement of forward calculations when the formulations are equivalent;
- recovery or discrepancy of fitted parameters and derived ages;
- boundary solutions, local optima, and weakly identifiable cases;
- sensitivity to tracer availability and documented preprocessing choices;
- convergence and posterior dependence for the scientifically selected MCMC
  subset, if that subset is approved.

The main text should report a small set of aggregate measures and a few
representative cases. Complete case-level results should remain in a table or
machine-readable supplement.

### 4.3.4 Scope of the evidence

Conclude on what the campaign demonstrates about reuse, diagnostics, and
robustness of the workflow. State explicitly that agreement between two
conditional interpretations is not validation against an independently known
groundwater age. Computational-cost comparisons should be reported only when
preprocessing, model structure, stopping criteria, hardware, and requested
accuracy are genuinely matched.

## Suggested distribution of material

- **Main Sect. 4.3:** study boundary, comparison design, aggregate results,
  representative difficult cases, and one concise conclusion;
- **Discussion:** what the broader campaign adds to the controlled synthetic
  and Holten/Ploemeur demonstrations;
- **appendix or supplement:** selection table, preprocessing audit, full
  parameter mappings, convergence diagnostics, exceptions, and case-level
  results;
- **reproducibility archive:** immutable inputs, commands, manifests, software
  environment, seeds, and complete machine-readable outputs.

## Evidence gates before insertion

1. The campaign is complete and its archive is immutable.
2. The retained strata and representative examples have been approved by the
   authors.
3. Tracer inputs, units, preprocessing, bounds, and parameter mappings are
   traceable for every reported case.
4. Numerical convergence, model-data agreement, parameter identifiability,
   and agreement with TracerLPM are reported as separate quantities.
5. Failed, boundary, and incompatible cases remain in the denominator or are
   excluded through a prespecified and documented rule.
6. The wording has been checked against the final PyAges 1.1 release and the
   final campaign manifest.

## Decisions requiring author validation

- which hydrogeological strata and examples are scientifically representative;
- whether preprocessing assumptions are sufficiently comparable;
- whether the completed campaign materially strengthens RC2-M4;
- whether a concise Sect. 4.3 is preferable to reporting the study only as
  supporting material;
- which claims can be carried into the abstract, Discussion, and response
  letter without overgeneralization.
