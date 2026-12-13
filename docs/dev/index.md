# Developer Documentation

This section is the maintained entry point for contributors. It complements the
hydrologist-oriented guides; it does not replace the technical reference,
source docstrings, tests, or preserved audit evidence.

Begin with {doc}`getting-started`, confirm the role of each installed group in
{doc}`dependencies`, then use the views below to locate the smallest source and
test surface for the change.

## Understand the code before changing it

Use these views together rather than trying to read the repository from top to
bottom:

| Question | Start here | What it provides |
| --- | --- | --- |
| How do the scientific and application domains depend on one another? | {doc}`../architecture` | Responsibilities, allowed dependency directions, a package/component diagram, and the runtime data flow. |
| What is called when a user runs a calculation? | {doc}`code-tour` | A UML-style execution sequence, the single-date and temporal routes, and the main source files at each step. |
| Which imports and signatures are supported? | {doc}`../reference/public-api` and {doc}`../api/index` | The compatibility boundary and generated object-level reference. |
| Where should a particular change begin? | {ref}`developer-common-changes` | A task-to-source-and-test table for common modifications. |

The maintained diagrams deliberately stay above individual private classes.
An exhaustive UML class diagram would duplicate the generated API, expose
implementation details, and become stale whenever a private helper moves. A
focused class diagram is appropriate only when several classes form a stable
public or contributor contract; otherwise the API page and the tests are more
precise.

## Choose the documentation for the task

| Task | Primary pages |
| --- | --- |
| Prepare a development environment | {doc}`getting-started`, then {doc}`dependencies` and {doc}`ide` |
| Change scientific or workflow code | {doc}`code-tour`, {doc}`../architecture`, and {doc}`testing` |
| Add or reclassify tracer data | {doc}`tracer-qualification`, {doc}`../user-guide/adding-tracer`, and {doc}`testing` |
| Add a calibration method or workflow | {doc}`extending-calibration-workflows` |
| Add an LPM or tracer through a supported extension | {doc}`../user-guide/extending` and its linked procedures |
| Change tests, automation, or documentation policy | {doc}`testing`, {doc}`ci`, and {doc}`documentation-scope` |
| Change a compatibility alias or historical calculation | {doc}`legacy-compatibility`, {doc}`../reference/public-api`, and the relevant migration guide |
| Maintain or release the project | {doc}`maintainership`, {doc}`releasing`, and {doc}`versioning-citation` |

## Detailed technical record is retained

Current behavior is normative in the thematic pages above. Dated verification
records remain available in {doc}`../reports/index`; superseded diagnostics and
exploratory design notes remain in {doc}`../archive/index`. They are kept for
developers, reproducibility work, and historical audits, but are intentionally
outside the main user navigation so an older report cannot be mistaken for the
current contract.

```{toctree}
:maxdepth: 1

getting-started
dependencies
code-tour
ide
testing
tracer-qualification
extending-calibration-workflows
contributing
ci
test-inventory
documentation-scope
legacy-compatibility
maintainership
github-migration
releasing
versioning-citation
```
