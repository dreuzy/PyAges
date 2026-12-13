# Figure B1 numerical provenance

The portable paired-results snapshot in this directory was copied without
numerical modification from:

`C:\pyages-runs\article-publication-1.1-1.1.0rc2-20261209\reviewer\objective\paired\results-paired.csv`

- PyAges campaign version: `1.1.0rc2`
- campaign Git commit: `588d675a4db192e2aa5422c4f672412e9c799911`
- rows: 480 (240 EPM and 240 DM)
- source SHA-256:
  `66e211165abd2c758d2a5c520d1946fcfbaab742224914ad3cad1c7caf732f55`
- registered tie rule: absolute tolerance `1e-12`, relative tolerance `1e-9`
- MTT comparison: L1 lower error 196, L2 lower error 281, ties 3
- optimizer reports: L1 success 479/480, L2 success 480/480

The retained finite L1 non-success is
`robust-width-dm-tau20-dp0p2-noise01-seed402`, status 2,
`ABNORMAL_TERMINATION_IN_LNSRCH`. It remains in the paired figure; no post-hoc
restart or numerical substitution was performed.
