# Ad hoc shifted-exponential grid study

This directory contains the retained outputs of a deliberately isolated
numerical illustration for the reviewer discussion about method-specific cost
and numerical regularity. Its executable source lives with the other
qualification tools in
`scripts/qualification/independent_shifted_exponential_grid.py`. It is not
imported by PyAges, does not import `pyages`, and writes only to this study's
`outputs/` directory by default.

## Question addressed

For a shifted-exponential transit-time density,

\[
g(\tau;s,\mu)=\frac{1}{\mu}
\exp\!\left[-\frac{\tau-s}{\mu}\right]1_{\tau\ge s},
\]

does a calculation remain accurate and regular as the shift `s` crosses mesh
nodes and the scale `mu` becomes narrow? How does the cost of the
CDF--partial-first-moment formulation compare with an adaptive quadrature on
the same finite-window cases and at comparable accuracy?

The synthetic tracer response is affine in water age. This choice is
intentional: the CDF--partial-first-moment formula is then exact on every
tracer-response bin, so the experiment isolates sampling of the moving,
possibly narrow age density rather than introducing a second approximation.

## Compared calculations

- **Analytical reference:** closed-form finite-window integral.
- **CDF--partial first moment:** independent, standalone transcription of the
  formulation documented for PyAges. It uses exact bin masses and exact
  age-weighted bin masses on a one-year tracer grid.
- **Adaptive quadrature:** SciPy `quad`, with the known support boundary `s`
  supplied as the lower integration bound and strict tolerances.
- **Under-resolved fixed mesh:** composite midpoint quadrature that samples the
  density on a one-year mesh. It is deliberately inadequate for the narrowest
  densities and illustrates oscillations when the shift moves relative to the
  nodes.
- **Refined fixed mesh:** the same midpoint rule with a 0.05-year step, showing
  how the oscillations decrease with resolution.

The under-resolved curve is **not** the production PyAges algorithm. Production
PyAges prepares a tracer-response grid and integrates continuous LPMs through
their CDF and partial first moment; it does not sample the LPM PDF on this fixed
mesh.

## Run

From the repository root:

```console
python -m scripts.qualification.independent_shifted_exponential_grid
```

Use `--output <directory>` for a disposable or independently retained run.

The script creates, and only creates, these files below `outputs/`:

- `shifted_exponential_mesh_effects.png` and `.pdf`;
- `benchmark_cases.csv`;
- `oscillation_scan.csv`;
- `summary.json`;
- `RESULTS.md`.

Run times are machine-dependent. The script records the Python, NumPy, SciPy,
and platform versions alongside both case-wise and vectorized CDF/moment
timings. Keeping both prevents a batching advantage from being misattributed
to the integration formula itself. The calculation is an ad hoc method
illustration, not a production-code benchmark or evidence about the duration
of a complete PyAges workflow.

## Reading the figure

Panel A shows why two nearby shifts can be sampled very differently on the same
coarse grid. Panel B shows the resulting non-physical waviness in predicted
concentration. Panel C plots the signed error, making its mesh-periodic
structure explicit. Panel D separates the accuracy--time trade-off over the
full position--width benchmark.

A manuscript-style caption is generated in `outputs/RESULTS.md` with the
measured values from the current run.
