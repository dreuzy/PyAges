# Templates (quickstart)

These YAML files are minimal starting points. They are designed to run fast
and avoid interactive plotting.

Standalone extension examples are also available in
`external_lpm_plugin`, `external_lpm_plugin_scipy`, and
`external_tracer_plugin`.

The tracer example includes its own installed-boundary smoke workflow:

```console
cd examples/templates/external_tracer_plugin
python -m pip install -e .
pyages check tracer example_tracer
pyages run examples/smoke.yaml
```

Single-date (fast):
```
pyages run examples/templates/quickstart_single.yaml
```

Multi-chain installation smoke (fast, exploratory rather than qualifying):
```
pyages run examples/templates/smoke_multichain.yaml
```

This template also shows the optional `proposal` block with bounded-logit
coordinates and several fixed step sizes. Its short chains only test that the
complete YAML path runs; they are not scientific evidence that these options
improve a particular dataset.

Multi-date / temporal (fast):
```
pyages run examples/templates/quickstart_temporal.yaml
```

Tip: you can override key fields from the CLI:
```
pyages run --lpm exp_shifted --mh-nsteps 5000 --data-name mydata.txt --data-dir examples/my_site/data examples/templates/quickstart_single.yaml
pyages run --lpm ig --mh-nsteps 500 --data-file examples/my_site/data/ori_my_site_2005_2024.txt examples/templates/quickstart_temporal.yaml
```
