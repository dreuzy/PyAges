# Related Tracer LPM Software

This page preserves the extended, version-specific comparison that supports
the compact matrix in manuscript Appendix E. It compares documented scope and
reported evidence, not overall software quality or future maintenance. The
boundary is PyAges 1.1, PyTracerLab 0.2.9, and TracerLPM 1.1.0.

| Dimension | PyAges 1.1 | PyTracerLab 0.2.9 | TracerLPM 1.1.0 |
|---|---|---|---|
| Primary workflow | Python API, command line, and validated YAML for scripted runs, batches, and controlled variants. | Python package and graphical interface for model construction, calibration, visualization, and report export. | Excel workbook with worksheets, plots, built-in examples, and Solver-based calibration. |
| Tracer representation | Versioned YAML/CSV tracer definitions and installable data packages; source and data digests are retained in run records. | User-supplied input histories with documented decay and production properties, including multi-tracer analyses. | Built-in histories and treatments for common atmospheric and radioactive tracers. |
| LPM and TTD families | 19 registered continuous, discrete, shifted, and shape-free definitions, plus configurable binary mixtures; external LPMs use the same interface and checks. | PM, EM, EPM, and DM units, with parallel combinations and source-level extension. | PFM, EMM, EPM, PEM, and DM, with binary mixtures and user-defined age distributions. |
| Forward calculation | CDF--partial-first-moment integration for continuous LPMs; discrete masses are evaluated directly. | Discrete numerical convolution with internal TTD normalization and documented classical unit formulations. | Time-stepped convolution with analytical formulations for classical LPMs where available. |
| Calibration and uncertainty | Bounded L1/L2 calibration and single- or multi-chain Metropolis--Hastings sampling. | Non-linear least squares, differential evolution, Metropolis--Hastings, and DREAM. | Deterministic error-weighted calibration through Excel Solver. |
| Extension and controlled variants | Installable tracer and LPM packages use validated schemas and source records; configurations can change one assumption while retaining the other settings. | Model units and solvers can be extended in Python; scripts and the graphical interface support alternative models, mixing ratios, and solver settings. | User-defined age distributions and workbook scenarios support alternative models and parameter settings. |
| Software design and reproducibility | SciPy supplies generic numerical methods. Versioned schemas, explicit random controls, component and parameter digests, and result manifests record each analysis. | Versioned Python package with documented model and solver components, examples and notebooks, random-state controls, and report and data export. | Versioned Excel workbook with documented calculation and Solver workflows, built-in data, and preservable worksheet states. |
| Verification and demonstration | 270 independent forward cases across four classical LPM families; 480 paired TracerLPM inversions; L1/L2 and posterior analyses; Holten and Ploemeur applications. | Twelve forward comparisons with TracerLPM (four LPMs at three settings), plus synthetic-recovery, mixing-scenario, and three-tracer examples reported in a non-peer-reviewed preprint. | Official USGS workbook and technical manual; comparator for the 480 PyAges cases and the twelve PyTracerLab forward checks. |

## Evidence boundary

The PyAges evidence is assembled for the manuscript and is traceable through
{doc}`../science/validation` and {doc}`../science/reproducibility`. The
PyTracerLab entries are based on its 0.2.9 package documentation and associated
preprint; the preprint is not peer reviewed and does not by itself establish a
release-wide qualification. The TracerLPM entries refer to the official 1.1.0
workbook and manual used by the comparison workflows.

The 270 PyAges cases cover four classical LPM families, not the complete PyAges
catalogue. The 480-case PyAges--TracerLPM campaign compares mapped inverse
problems, while the twelve PyTracerLab examples are forward checks reported by
that project. No direct PyAges--PyTracerLab performance campaign was performed,
so these designs must not be pooled into a speed, accuracy, or feature score.

## Source entry points

- [PyAges repository](https://github.com/dreuzy/PyAges) and this versioned
  documentation;
- [PyTracerLab package](https://pypi.org/project/PyTracerLab/) and
  [user guide](https://igw-tu-dresden.github.io/PyTracerLab/userguide/usage.html);
- TracerLPM 1.1.0 workbook and technical manual recorded by the manuscript
  reproduction workflow in {doc}`../science/reproducibility`.

In conclusion, the three tools overlap in classical tracer--LPM calculations
but differ in interface, extensibility, inference options, and reproducibility
records. The comparison documents those differences and the evidence available
for each named version; it does not establish a general ranking.
