# Synthetic binary-mixture recovery

This compact example demonstrates the complete user-facing path for the
generic `mixture` LPM:

1. declare two component families in a local `mixture/params.yaml`;
2. convolve their weighted age distribution with four tracer histories;
3. hold known component parameters fixed during calibration;
4. recover the remaining mixture weight by deterministic inversion.

The versioned observations were generated without noise from `exp + ig` with
`weight=0.35`, `first__mu=18`, `second__mu=24`, and
`second__sigma=6` years. Their non-zero errors are 5% of the modeled
concentrations and define the uncertainty-scaled calibration objective.

## Run

From the repository root:

```bash
pyages run examples/synthetic/mixture_recovery_single_date/mixture_recovery_single_date.yaml
```

The deterministic result is written below the configured PyAges result root in
`synthetic_mixture_recovery/synthetic_mixture_2010.txt/`. Inspect
`Deterministic_Inversion/inversion_result.json`; the expected solution is
`weight` equal to `0.35` up to optimizer precision, with the three component
parameters recorded under `fixed_parameters`.

## Files

- `data_lpm/mixture/params.yaml` is a complete, copyable parameter sheet. The
  first component is `exp`, the second is `ig`, and `weight` always applies to
  the first component.
- `data/synthetic_mixture_2010.txt` contains the four observations used by the
  calibration.
- `data/ground_truth.yaml` records the known generating state independently of
  the calibration configuration.
- `mixture_recovery_single_date.yaml` selects deterministic inversion and uses
  `calibration.fixed_parameters` to leave only `weight` free.

## Why fix the component parameters?

This example isolates one identifiable question: how much of each known age
distribution is present? Fitting the weight, both means, and the
inverse-Gaussian spread simultaneously is a different inverse problem. It may
be weakly identifiable or multimodal, and same-family components additionally
permit label switching. Free those coordinates only when the tracer set,
sampling dates, ranges, and diagnostics justify it.

See the [calibration guide](../../../docs/user-guide/calibration.md), the
[complete configuration reference](../../../docs/user-guide/configuration.md),
and the [mixture equations](../../../docs/science/lpm-reference.md#generic-binary-mixture).
