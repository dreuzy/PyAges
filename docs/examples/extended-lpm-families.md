# Extended continuous LPM families

Four built-in distributions cover shapes that are difficult to express with
the classical exponential, gamma, inverse-Gaussian, uniform, and Weibull
families:

| Registry key | Use it when | Main caution |
|---|---|---|
| `beta_bounded` | Both a youngest and an oldest possible age are physically justified, but the density need not be uniform. | `delta` is the support width, so the oldest age is `tmin + delta`. |
| `generalized_gamma` | Gamma and Weibull are too restrictive and the data can support a third shape coordinate. | Gamma (`power=1`) and Weibull (`alpha=1`) subfamilies can make all three parameters weakly identifiable. |
| `lomax_truncated` | A heavy old-water tail is expected but a finite maximum age is part of the scientific model. | `max_age` changes and renormalizes the distribution; it is not merely a numerical integration limit. |
| `shapefree_smooth` | A positive smooth curve is preferred to fixed piecewise-uniform bins. | Its support and number of Bernstein components are fixed in `params.yaml`; calibration estimates only their weights. |

Run the maintained inspection example from the repository root:

```bash
python examples/synthetic/extended_lpm_families.py
```

Each model is selected in a workflow like every other LPM:

```yaml
lpm:
  models: [generalized_gamma]
```

Before calibration, its complete built-in scientific contract can be checked
from the command line:

```bash
pyages check lpm generalized_gamma
```

The four implementations provide analytical cumulative first moments. They
therefore use the ordinary continuous-convolution path without adding a
distribution-specific numerical quadrature to each likelihood evaluation.
See {doc}`../science/lpm-reference` for formulas, parameter ranges, nested
special cases, and the exact smooth shape-free basis.
