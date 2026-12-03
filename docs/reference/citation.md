# Citing PyAges

For software functionality, cite the exact PyAges source used. This source tree
has the release-candidate identity `1.1.0rc1`; its machine-readable citation is
`CITATION.cff` at the repository root and is kept synchronized with the package
version and changelog by automated tests. Calculations made from the annotated
`1.1.0rc1` tag cite that candidate. Before the tag exists, or after any later
candidate correction, the exact Git commit is also required. Package-index
availability is not a separate software version.

The immutable software and reproducibility archive associated with the
article campaign is version `1.0`:

> de Dreuzy, Jean-Raynald (2026). *PyAges: Groundwater Age Dating Toolkit*,
> version 1.0. Zenodo. https://doi.org/10.5281/zenodo.22150863

The version-specific DOI is
[`10.5281/zenodo.22150863`](https://doi.org/10.5281/zenodo.22150863); the
concept DOI for all versions is
[`10.5281/zenodo.22150862`](https://doi.org/10.5281/zenodo.22150862). Prefer
the version-specific DOI when citing the archived article calculations. The
archived source is the reviewed commit identified by tag `1.0`.

The Zenodo DOI is not added to `CITATION.cff` because that file now describes
the `1.1.0rc1` candidate, while the published Zenodo record identifies the
immutable `1.0` archive. A later software archive may be added only with its
own version-specific DOI after that archive and its landing metadata exist.

## Citing the 1.1.0rc1 candidate

For results generated from `main` or from a manuscript campaign, report both:

1. the PyAges version or prepared version identity that provides the
   functionality; and
2. the exact Git commit and environment recorded in `result_manifest.json` or
   the article case manifest.

A mutable branch name such as `main` is not sufficient to identify a
scientific calculation. See {doc}`../science/reproducibility` for the evidence
archive and {doc}`../dev/versioning-citation` for the release/DOI procedure.
