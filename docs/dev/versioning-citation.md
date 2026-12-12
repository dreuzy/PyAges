# Version, manuscript, citation, and DOI identity

## Current pretag release-candidate identity

PyAges has one current, not-yet-tagged release-candidate identity:
``1.1.0rc3``. The following values must agree:

- `pyages/_version.py`, the installed package, and `pyages --version`;
- `CITATION.cff` and the current changelog heading;
- the README and Sphinx release metadata;
- the candidate version recorded by every new article reproduction profile.

For the current pretag candidate these all use ``1.1.0rc3``. Every calculation
also records the exact Git commit and environment used. No ``1.1.0rc3`` tag
exists yet; until its release gate passes, the commit is required to identify
the source exactly and artifacts remain non-publishable. The annotated
``1.1.0rc2`` tag is already published at
``52e47944bd9d62d2cfe3ed8ed423cbaf7b062f2d`` and remains immutable. The
historical article campaign launcher remains pinned to ``1.0.2`` and is
deliberately not synchronized with a new software candidate.

A former ``2.0.0`` development label was an error, not a separate supported
release line. It must not be used for citation, compatibility policy, article
reproduction, or new artifacts. The functionality developed under that label
is included in ``1.0.2``.

The project uses one canonical identity: the display name is ``PyAges`` and
the distribution, import package, and command are all ``pyages``. Therefore
``pip install pyages``, ``import pyages``, and the ``pyages`` command all refer
to this project. Former ``PyAge`` names are historical only and are not public
compatibility aliases.

## Historical release identities

Earlier releases remain immutable provenance records, not active development
lines:

- ``1.0`` identifies the published historical article archive and its reviewed
  source tag;
- ``1.0.1`` identifies its subsequent maintenance release;
- ``1.0.2`` identifies the later stable maintenance release;
- ``1.1.0rc1`` identifies the first release candidate, published as an
  annotated tag at commit ``af0c839c4441662b1e6ffb36be2d3b93a2faeeab``;
- ``1.1.0rc2`` identifies the second release candidate, published as an
  annotated tag at commit ``52e47944bd9d62d2cfe3ed8ed423cbaf7b062f2d``;
- no release or candidate tag is moved or rewritten.

The historical ``1.0`` campaign became citable only after its clean, reviewed
commit was tagged and its release/archive gates passed. Its manifests keep the
version and commit that actually generated or accepted each retained result;
they are not relabelled as ``1.1.0rc3``.

### Historical reuse of the `1.0` tag name

An earlier misleading ``1.0`` tag was deleted on 27 August 2026. Its former
target remains identifiable as commit
``5af69268da4ed1e22cc5307eac8d6f46522f8ade`` and is retained in the historical
article manifests as ``legacy_pre_refactor_commit``. This history explains the
extra tag/commit checks for the archived ``1.0`` campaign; it is not a reason to
use ``1.0`` for current work.

Because some clones may have cached the deleted tag, the historical commit hash
is always recorded alongside ``1.0``. When reconstructing that archive, verify
locally and remotely that the tag resolves to the reviewed clean commit. Never
force-move any published release tag.

Historical case manifests keep ``release_tag: null`` and
``requested_stable_tag: null`` because they describe older calculations. They
must not be rewritten. A fresh ``1.0.2`` campaign writes a new manifest and
records the ``1.0.2`` tag, version, and per-stage commits.

## DOI rule

The published article archive has version-specific DOI
[`10.5281/zenodo.22150863`](https://doi.org/10.5281/zenodo.22150863) and
concept DOI
[`10.5281/zenodo.22150862`](https://doi.org/10.5281/zenodo.22150862). Cite the
version DOI for the immutable `1.0` campaign. These identifiers do not describe
the later `1.0.1` or `1.0.2` releases, the tagged `1.1.0rc1` and `1.1.0rc2`
candidates, or the current untagged `1.1.0rc3` candidate.

The current ``CITATION.cff`` therefore identifies ``1.1.0rc3`` without reusing
the ``1.0`` version DOI. No placeholder or anticipated DOI belongs in that
file. Add a DOI only when it identifies the same immutable source release and
its landing metadata has been checked. If the manuscript has a separate DOI,
pass it as ``--article-doi`` and record it as an article relationship rather
than as the software identifier.

For a new ``1.0.2`` archive:

1. qualify the exact source commit and use the annotated tag ``1.0.2``;
2. verify that local and remote ``1.0.2`` resolve to that commit;
3. run the complete campaign from the tagged, clean commit in the qualified
   article environment;
4. validate the campaign, editorial package, and core scientific archive;
5. reserve the Zenodo DOI and build the final bundle with ``--doi``;
6. review creators, affiliations, related identifiers, licences, version,
   commit, tag, file inventory, sizes, and SHA-256 digests;
7. upload the already validated ZIP without rebuilding or modifying it.

The historical ``1.0`` archive is not rebuilt by this procedure. Its DOI,
source tag, manifests, and checksums remain unchanged.

## Promotion of retained calculations by functional equivalence

The project maintainer may approve retained calculations for the release
without numerical replay when changes made during execution have been reviewed
and found non-functional for the published calculations. This is an explicit
provenance decision, not a claim that every calculation ran at the release
commit.

Such a promotion is acceptable only when all of the following hold:

1. historical stage commits, tags, commands, and manifests remain unchanged;
2. every retained numerical tree is frozen by a deterministic SHA-256 digest;
3. all recorded artifact hashes validate and every recorded execution source
   is preserved byte-for-byte in Git, the campaign, or the editorial snapshot;
4. gaps without per-source hashes are disclosed and covered by an explicit
   maintainer functional-equivalence attestation;
5. ``release_promotion.json`` is created and validated from the clean reviewed
   release tree with ``scripts.release.promote_article_campaign``;
6. the editorial package includes the promotion document, and the final archive
   records ``numerical_provenance_mode: maintainer-functional-equivalence``;
7. the release commit itself carries the annotated tag for the release being
   promoted (``1.1.0rc3`` only after the current candidate gate passes), and
   all package, archive, and Zenodo validation gates pass without development
   flags.

This route preserves the distinction between the version that generated each
stage and the version under which the maintainer accepts the unchanged
scientific results. It must never be implemented by rewriting historical
manifests or adding a release tag retroactively to their recorded tag lists.

Calculations must always be cited by their recorded commit, version, and
environment. A maintenance source release does not retroactively change the
version attached to an archived calculation.
