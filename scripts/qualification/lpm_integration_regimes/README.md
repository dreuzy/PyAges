# Multi-distribution integration-regime qualification

This package is deliberately separate from both production code and the
shifted-exponential benchmark. It asks a broader question: for which continuous
LPM families and parameter regimes does CDF–partial-first-moment integration
materially reduce repeated evaluation cost?

The study covers all built-in continuous families that expose cumulative mass
and cumulative first moment. It compares the prepared production path with:

- independent adaptive PDF quadrature, with tracer and distribution
  breakpoints;
- a prepared uniform midpoint grid, whose resolution is selected against a
  common accuracy target.

The fixed-grid accuracy envelope is the maximum error over constant, affine,
and CFC-11 responses and, where a location parameter exists, over several
positions within one grid cell. This prevents a favorable alignment or a
single tracer response from defining the result.

`ExperimentConfig.quick()` is only a contract profile. The default profile is
the scientific campaign and writes an atomic, self-contained evidence set.
