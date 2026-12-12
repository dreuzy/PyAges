# Letter to the editor — PyAges 1.1

Dear Editor,

We are submitting a revised version of our manuscript, “PyAges v1.1: an
extensible Python toolkit for inferring groundwater transit-time distributions
from environmental tracers.”

The revision clarifies the role of the CDF–partial-first-moment convolution
formulation and evaluates its behavior for narrow, shifted, and boundary-peaked
transit-time distributions. It also documents how tracer definitions and
lumped-parameter models can be extended without modifying the convolution or
calibration layers.

We strengthened the Bayesian analysis by harmonizing the convergence criteria,
documenting adaptive parallel tempering as a fallback, and adding targeted
proposal and extension strategies for difficult correlated posteriors. In the
USGS–TracerLPM study, all 705 standard-replay inversions now meet the common
numerical qualification criteria after targeted extensions for the most
difficult correlated posteriors. These
results are reported separately from the deterministic reproduction of all 900
eligible forward calculations and from the assessment of parameter
identifiability.

The manuscript also gives a clearer comparison with related software, expands
the numerical verification, improves the posterior and discretization figures,
and distinguishes well-constrained derived travel-time quantities from broad
or correlated individual parameters. The response to reviewers and manuscript
use the same denominators, thresholds, and final USGS counts.

All methods, configuration options, extension procedures, and examples are
documented in the public [Read the Docs
documentation](https://pyage-gw.readthedocs.io/en/latest/). The complete
results, retained chains, diagnostics, manifests, and reproduction records will
be deposited in the final Zenodo archive associated with the revised
manuscript.

We thank the referees and the editorial team for their comments, which helped
us improve and extend the manuscript.

Sincerely,

On behalf of all authors

<!-- Before final submission, replace “will be deposited” with “are available”
and add the final DOI once the revised Zenodo archive is published. -->
