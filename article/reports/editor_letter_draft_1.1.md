# Draft letter to the editor — PyAges 1.1

Status: working draft retained for the final revised submission.

> Dear Editor,
>
> We are submitting a revised version of our manuscript, “PyAges v1.0: an
> extensible Python toolkit for inferring groundwater transit-time
> distributions from environmental tracers.”
>
> The revision includes several additions. We clarified the role and practical
> value of the existing CDF–partial-first-moment convolution formulation and
> evaluated it more extensively, especially for narrow and shifted transit-time
> distributions.
>
> We also consolidated the extension framework so that new tracers and
> lumped-parameter models can be added, tested, and documented without
> modifying the core package.
>
> The inference framework was expanded with deterministic multi-objective
> inversion, improved multi-chain Metropolis–Hastings diagnostics and proposal
> strategies, and an optional parallel-tempering fallback for difficult
> posteriors.
>
> Finally, we added a comparison with 900 USGS–TracerLPM calculations. This
> analysis distinguishes agreement of the forward calculations from parameter
> recovery, MCMC convergence, and parameter identifiability. Poorly constrained
> and unsuccessful cases are reported explicitly.
>
> The revised manuscript also gives a clearer comparison with related software
> and a more careful discussion of the field applications and their
> limitations.
>
> All methods, configuration options, extension procedures, and examples are
> documented in the public [Read the Docs
> documentation](https://pyage-gw.readthedocs.io/en/latest/). The complete
> results, retained chains, diagnostics, manifests, and reproduction records
> will be deposited in the final Zenodo archive associated with the revised
> manuscript.
>
> We thank the referees and the editorial team for their comments, which helped
> us improve and extend the manuscript.
>
> Sincerely,
> On behalf of all authors

Before final submission, replace “will be deposited” with “are available” and
add the final DOI once the revised Zenodo archive has been published.
