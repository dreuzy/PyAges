# Results from the ad hoc shifted-exponential grid study

## Main numerical result

The benchmark contains 3007 combinations of shift and scale.
Both high-accuracy calculations satisfy the declared absolute-error target of
`1e-10`:

| Calculation | Maximum absolute error | RMSE | Median time per case |
| --- | ---: | ---: | ---: |
| CDF--partial first moment, case-wise | 2.220e-16 | 7.763e-17 | 1.856e-04 s |
| CDF--partial first moment, vectorized batch | 2.220e-16 | 7.763e-17 | 2.822e-05 s |
| Adaptive quadrature | 5.318e-14 | 7.594e-15 | 1.281e-04 s |
| Fixed midpoint, 1 yr | 5.184e+00 | 5.682e-01 | 4.411e-06 s |
| Fixed midpoint, 0.05 yr | 2.820e-01 | 4.186e-02 | 1.592e-04 s |

On this synthetic affine-response problem, adaptive quadrature is 1.4 times faster than the case-wise CDF--partial-first-moment calculation. In contrast,
vectorizing all independent CDF/moment cases gives a throughput ratio of
4.5 in its favor over the scalar adaptive-quadrature loop.
The difference shows why batching must not be presented as a gain intrinsic to
the integration formula. These ratios are specific to the machine, case array,
and standalone implementations used here; neither is a workflow speedup.

For the continuous shift scan at scale `0.35 yr`, the residual
total variation is `1.361e+02`
on the under-resolved one-year mesh, compared with
`1.252e-13` for the
CDF--partial-first-moment formulation.

## Proposed caption

**Ad hoc illustration of shifted-exponential integration and mesh aliasing.** (A) Two shifted-exponential densities with the same scale (0.35 yr) but nearby shifts are sampled very differently by a fixed 1-yr midpoint mesh. (B--C) As the shift varies continuously, the under-resolved fixed mesh produces a mesh-periodic oscillation in predicted concentration and signed error; refinement reduces but does not define the error a priori. The CDF--partial-first-moment formulation and adaptive quadrature remain superposed on the analytical reference at the plotted scale. (D) Accuracy and median calculation time are compared over the same position--width cases. The fixed coarse calculation is included only to expose under-resolution and is not the production PyAges algorithm.

## Interpretation boundary

The experiment isolates the numerical integration mechanism by using an affine
tracer response and a known analytical reference. It demonstrates a mechanism
for non-physical oscillation when a shifted, narrow density is sampled on a
mesh that does not follow its support. It does not measure end-to-end PyAges
runtime, realistic tracer-history preparation, calibration cost, or field-data
uncertainty.
