# Examples

This directory contains runnable PyAges examples and extension templates. It is
part of the source repository, but it is not included in the installed PyAges
package.

## Layout

- `natural/` contains worked examples based on field datasets. Each example
  keeps its configuration, small input datasets, notebook, and command-line
  runner together.
- `synthetic/` contains controlled recovery cases used to demonstrate and test
  scientific behavior.
- `templates/` contains minimal external LPM and tracer plugins that can be
  copied into another project.

Example modules are imported by some repository scripts and tests, so their
Python package files are intentional. Generated files must not be committed;
write runs to the configured PyAges results directory or to an example's
ignored `generated/` directory.

Start with the [examples documentation](../docs/examples/index.md) for the
maintained commands and interpretation guidance.

To see a calibration with only a subset of the LPM parameters free, run:

```bash
pyages run examples/natural/ploemeur/exemple_ploemeur_fixed_shift.yaml
```

That example fits `mu` while fixing `shift` for `exp_shifted`. The same
`calibration.fixed_parameters` section applies to deterministic inversion,
Simplex/FUQ, and Metropolis--Hastings.

For a known-truth binary-mixture example with a complete local parameter sheet,
run:

```bash
pyages run examples/synthetic/mixture_recovery_single_date/mixture_recovery_single_date.yaml
```

It fixes the two component shapes and recovers only their mixing weight, which
keeps the teaching inverse problem identifiable.

To inspect the bounded beta, generalized gamma, truncated Lomax, and smooth
shape-free families without running a calibration:

```bash
python examples/synthetic/extended_lpm_families.py
```
