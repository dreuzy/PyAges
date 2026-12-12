# R069 body--appendix--documentation complementarity review

## Scope

This is a read-only coherence review of the accepted text in
`PyAges_GMD_revision_1.1_tracked_r068_appendix_prose.docx`. It complements the
earlier streamlining assessment. It does not modify the manuscript and is
intended to guide the next consolidated Word revision while the body text is
being shortened.

The governing editorial rule is:

1. the main text states the scientific question, the principal result, its
   limitation, and the route to supporting evidence;
2. an appendix retains the minimum design and quantitative evidence needed to
   assess that result, followed by a local conclusion;
3. the public documentation and immutable archive retain complete settings,
   case-level outputs, commands, and version-specific detail.

Removing text is safe only when the next layer actually carries the omitted
information and the preceding layer contains an explicit signpost to it.

## Overall decision

The current five-appendix structure is complementary to the shortened body and
should be retained. The appendices no longer read as a second article: each
answers a distinct question and each has a conclusion. Figure A2 and Table A2
remain correctly removed; the relative timings and MCMC projection are more
effective in prose.

Four coherence corrections should precede any further shortening:

1. restore in the Abstract the exact Holten result promised to Reviewer 1:
   28 dimensionless fractions, maximum absolute difference 0.018, equivalent
   to 1.8 percentage points;
2. retain a direct bridge in Sect. 3 to Appendices A2--A4, including the
   distinction between forward verification and the regime-dependent practical
   benefit of the numerical formulation;
3. add explicit calls to the appendix exhibits that currently appear without
   an in-text call: Table A1, Table B1, Fig. B1, Table C1, and Fig. D1;
4. align the response letter with the compact appendix now present: Appendix A3
   reports relative timings and an illustrative repeated-evaluation projection,
   not a standalone table of method-level work counts.

## Complementarity matrix

| Main-text role | Appendix role | Public-documentation role | Assessment and action |
|---|---|---|---|
| Introduction and Sect. 2.2 state the modular scientific contribution and extension contract. | Appendix E compares the documented scope and evidence boundary of three tools. | The tracer/LPM guides give file layouts, schemas, packaging steps, and full extension instructions. | Safe to remove exact directory-layout details from the article. Keep the three loading routes, provenance and duplicate-name checks, unit contract, CDF/partial-first-moment requirement, and tests in the main text. |
| Sect. 2.3.1 explains why the age grid follows tracer-response chronology and is independent of LPM parameters. | Appendix A1 records the actual refinement criterion, tolerances, fallback, and preparation/reuse rule. | Numerical-method documentation should retain the full implementation conventions and diagnostics. | High-confidence body reduction. Keep one clear cross-reference to Appendix A1. Do not repeat the refinement algorithm in both layers. |
| Sect. 3 introduces the sequence from forward accuracy to complete inference. | Appendix A2 gives the 270-case independent contract; A3 gives the difficult shifted case and projected repeated-evaluation cost; A4 identifies the LPM regimes where the benefit is large or absent. | Reproducibility maps the analysis IDs and outputs; the shifted-discretization page documents protocol, schemas, and rerun commands. | Current main text omits A3--A4. Add one interpretive bridge before the inverse benchmark. This is necessary even if Sect. 3 is shortened. |
| Sect. 3.1 retains headline recovery results, the direction of the L1/L2 comparison, and the objective-function qualification. | Appendix B supplies common metrics, parameter mappings, paired counts, bounds, local-minimization exceptions, Table B1, and Fig. B1. | The archive retains all 480 cases and optimizer outputs. | Remove repeated consistency phrases from the body, but explicitly call Table B1 and Fig. B1 when referring to objective sensitivity and exceptions. |
| Sect. 3.2 retains the full chain accounting, aggregate posterior dependence, the MTT interpretation, and the distinction between fit and identifiability. | Appendix C documents the exploratory shape screen and Table C1, including the smoothing-sensitive shoulders. | The inference page retains bandwidth settings, per-chain flags, diagnostic figures, and the limits of the screen. | Keep aggregate 19-case evidence in the body and case-9 values only in the Fig. 2 caption. Remove the duplicate Appendix C inventory from the Table 4 caption. Add an explicit Table C1 call in Appendix C. |
| Sect. 4.1 defines the Holten hydrogeological and tracer assumptions and gives the 28-comparison result. | Appendix D1 gives the controlled prior-sensitivity design, numerical result, and limitation. | The case-study page retains per-well changes, diagnostics, and campaign distinction. | Do not move the two-year delay, long-screen context, old-water end member, or four-bin meaning out of the main text. Sampler-proposal detail may move to the archive. Restore the exact dimensionless 0.018 result in the Abstract. |
| Sect. 4.2 gives the F09/F11 medians, the different information added by the longer record, and the model-mismatch interpretation. | Appendix D2 gives the 10/20/30% design, Fig. D1, and the qualified robustness conclusion. | The case-study page retains all settings, trajectories, intervals, and executable qualification. | Shorten repeated explanation, but retain the statement that 20% is not a generally validated error level and that the results do not prove a time-varying TTD. Call Fig. D1 explicitly. |
| Sect. 5 synthesizes the cross-cutting lessons about numerical stability, fit, identifiability, robustness, and hydrogeological scope. | Each appendix already gives its own local conclusion. | Documentation provides operational depth, not the article's synthesis. | The Discussion should not repeat each appendix conclusion. It should retain only conclusions that connect several experiments. The roadmap paragraph at the start of Sect. 5 can be deleted without loss. |
| The Conclusions retain the contribution, evidence hierarchy, field lessons, stationary-LPM scope, and extension outlook. | Appendix conclusions retain qualifications specific to their tests. | Documentation records how to rerun or extend the work. | Further shortening is possible, but only after the body/appendix bridges are fixed. Avoid copying Appendix A--E conclusions into the article conclusion. |
| Code and data availability identifies the release, immutable archives, data access, and reproduction entry point. | No appendix should duplicate release logistics. | Reproducibility provides the complete case map, commands, manifests, and output inventory. | Safe to state GitHub/Zenodo roles once and retain the tag, DOI, data authorization, and documentation link. |

## Corrections to the earlier streamlining proposals

### Sect. 3 overview: shorten, but preserve the Appendix A bridge

The previous proposal was too compact because it removed all reference to the
new practical-value analysis requested by Reviewer 2. A suitable replacement
is:

> The assessment moves from the forward calculation to complete inference.
> Appendix A2 verifies forward accuracy, while Appendices A3--A4 test numerical
> regularity and repeated-evaluation cost in both difficult and benign LPM
> regimes. Paired PyAges--TracerLPM inversions and an L1/L2 analysis test
> parameter recovery and objective sensitivity; a separate Bayesian benchmark
> examines posterior correlation and identifiability.

This remains shorter than the current paragraph while distinguishing
verification from demonstrated, regime-dependent practical value.

### Appendix E introduction: compress rather than delete

Deleting the Appendix E introductory paragraph would leave Table E1 without an
explicit local call. Replace it with:

> Table E1 provides the version-specific comparison; the extended matrix and
> source links are maintained in the public documentation.

The Introduction can retain its one-sentence pointer to Appendix E. These two
sentences have different functions: article navigation in the Introduction and
exhibit navigation in the appendix.

### Abstract: do not adopt the earlier compact Holten wording as written

The earlier optional Abstract reduction preserved “less than 0.02” but lost the
clarification promised in the response letter. Use the more precise and no
longer wording:

> At Holten, the maximum absolute difference across 28 dimensionless age
> fractions is 0.018, equivalent to 1.8 percentage points.

### Holten and Ploemeur bridge

The current field-section opening correctly distinguishes the roles of the two
applications, but the response letter says the manuscript now uses “the Holten
case” and “the Ploemeur case”. To make the letter exact, use:

> The Holten case is an external benchmark against a published multi-tracer
> interpretation, whereas the Ploemeur case tests what a longer CFC record adds
> when the shifted-exponential model is held fixed.

## Explicit exhibit calls to add

These are navigational corrections, not new scientific claims:

- Appendix A2: “Table A1 summarises the discrepancies by LPM family.”
- Appendix B: replace the generic final pointer with “Table B1 and Fig. B1
  report the paired objective results, bound contacts, and local-minimization
  exceptions.”
- Appendix C: “Table C1 records the pooled dependence and marginal-shape
  screen.”
- Sect. 4.2 or Appendix D2: cite “Appendix D2; Fig. D1” when introducing the
  10/20/30% sensitivity result.

Table E1 already has both a main-text appendix pointer and a local appendix
introduction once the compact sentence above is retained.

## Appendix A wording to standardize

The compact prose is scientifically interpretable, but four terms should be
made more precise:

- replace “forward-problem evaluations” with “forward-model evaluations”;
- replace “conventional MCMC budget” with “illustrative conventional
  Metropolis--Hastings budget”;
- identify the direction of every ratio, for example
  “fixed-grid/CDF computation-time ratio”;
- replace “identifiable regimes” in the Appendix A conclusion with “specified
  difficult distribution regimes”. Here “identifiable” could be mistaken for
  statistical parameter identifiability, which is treated separately in
  Sect. 3.2 and Appendix C.

The MCMC paragraph should remain in Appendix A3. It translates sub-millisecond
per-convolution differences into the scale of a realistic repeated-evaluation
workload and directly answers the reviewer's request for demonstrated practical
value. Its exclusions must remain explicit.

## Public-documentation coverage and remaining gap

The current documentation is complementary in four areas:

- `docs/science/inference.md` carries the complete exploratory posterior-shape
  protocol and limitations supporting Appendix C;
- `docs/science/case-studies.md` carries the Holten and Ploemeur sensitivity
  designs and detailed diagnostics supporting Appendix D;
- `docs/reference/related-software.md` carries the extended version-specific
  matrix and evidence boundary supporting Appendix E;
- `docs/science/reproducibility.md` maps each manuscript section and appendix to
  its analysis identifier and archived outputs.

The remaining gap is the public shifted-discretization page. Through its
included README, it documents the protocol, conventions, table schemas,
artifacts, and commands, but it does not yet provide a compact publication
result summary. Before Appendix A is shortened further, add a documentation
section containing:

1. the difficult shifted-case relative costs (approximately 6, 70, and 570 at
   the 1%, 0.1%, and 0.01% targets);
2. the illustrative four-chain, one-million-forward-evaluation projection,
   including 22 min, 46 min, 26 h, and 8.6 d;
3. the four accuracy-matched A4 gains and the three lower-bound cases;
4. the inverse-Gaussian and lognormal counterexamples where the prepared grid
   is cheaper;
5. the hardware-, implementation-, and workload-dependence caveats.

This addition belongs in the documentation, not as a new manuscript table.

## Response-letter alignment

The response to Reviewer 2, Major Comment 2 currently says that Sect. 3 reports
the targeted shifted-exponential comparison and that Appendix A3 gives
method-level work counts. In the compact manuscript, Sect. 3 does not yet point
to A3--A4 and Appendix A3 reports relative timings and a workload projection.
After adding the Sect. 3 bridge, revise the letter to say:

> Sect. 3 now distinguishes independent forward verification from the targeted
> numerical-regularity and repeated-evaluation analyses. Appendix A3 reports
> the shifted-exponential design, relative timings, an illustrative MCMC cost
> projection, and limitations; Appendix A4 identifies the continuous-LPM
> regimes in which the gain is large or absent.

Do not claim a tabulated work-count comparison unless that table is restored in
the manuscript or made directly accessible in the cited public documentation.

## Tracking rule for the consolidated DOCX

Only changes that answer reviewer requests should remain tracked:

- the precise Holten Abstract statement;
- the Sect. 3 bridge to A2--A4 and its practical-value qualification;
- substantive reviewer-requested benchmark, sensitivity, equifinality,
  hydrogeological-assumption, definition, and software-comparison material;
- the Appendix A MCMC workload interpretation.

Integrate the following without tracking:

- deletion of duplicated sentences and roadmaps;
- compact exhibit calls and corrected cross-references;
- terminology, spelling, caption, and table-layout corrections;
- shortening of file-layout, release-logistics, and repeated-result detail;
- acceptance of the already removed Figure A2 and Table A2.

When shortening a reviewer-requested passage, replace the wording inside its
existing tracked insertion rather than creating a second layer of tracked
editorial deletions.

## Recommended next revision

Create one consolidated r069 from the current appendix-prose version and the
latest shortened body, then regenerate the QA report from that exact file. The
order should be:

1. restore the Abstract and Sect. 3/body--appendix bridges;
2. add the five exhibit calls and standardize terminology;
3. apply the high-confidence body reductions;
4. align the response letter;
5. add the public numerical-result summary;
6. audit reviewer-only tracking and render the complete DOCX.
