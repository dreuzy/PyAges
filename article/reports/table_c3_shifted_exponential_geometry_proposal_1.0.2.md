# Table C3 proposal — shifted-exponential posterior geometry

**Table C3.** Dependence and exploratory mode screening for the 19
shifted-exponential configurations. Pearson `r` and Spearman `rho` describe
the pooled posterior dependence between `mu` and `t0`. The marginal screen
uses Scott-rule KDE bandwidth multipliers 0.75, 1.0, and 1.5 as the reasonable
sensitivity range; the 0.5 and 2.0 multipliers are retained as extreme
diagnostics. "Shoulder" denotes a smoothing-sensitive feature rather than a
robust separated mode. No joint separated group was detected. This screen is
exploratory and is not a formal test of unimodality.

| Case | Target (`mu`, `t0`) (yr) | Pearson `r` | Spearman `rho` | Marginal screen | Joint screen |
| ---: | ---: | ---: | ---: | --- | --- |
| 1 | (1, 1) | -0.341 | -0.372 | Single continuous marginals | Continuous region |
| 2 | (1, 10) | -0.834 | -0.832 | Shoulder in `mu` | Continuous region |
| 3 | (1, 20) | -0.955 | -0.956 | Narrow-bandwidth artifact | Continuous region |
| 4 | (1, 30) | -0.969 | -0.973 | Narrow-bandwidth artifact | Continuous region |
| 5 | (1, 40) | -0.975 | -0.995 | Shoulder in `mu` | Continuous region |
| 6 | (10, 1) | -0.798 | -0.764 | Narrow-bandwidth artifact | Continuous region |
| 7 | (10, 10) | -0.930 | -0.924 | Narrow-bandwidth artifact | Continuous region |
| 8 | (10, 20) | -0.976 | -0.981 | Shoulder in `mu` | Continuous region |
| 9 | (10, 30) | -0.971 | -0.981 | Narrow-bandwidth artifact | Continuous region |
| 10 | (10, 40) | -0.964 | -0.997 | Narrow-bandwidth artifact | Continuous region |
| 11 | (20, 1) | -0.783 | -0.757 | Narrow-bandwidth artifact | Continuous region |
| 12 | (20, 10) | -0.945 | -0.942 | Narrow-bandwidth artifact | Continuous region |
| 13 | (20, 20) | -0.972 | -0.973 | Narrow-bandwidth artifact | Continuous region |
| 14 | (20, 30) | -0.969 | -0.986 | Narrow-bandwidth artifact | Continuous region |
| 15 | (30, 1) | -0.816 | -0.796 | Narrow-bandwidth artifact | Continuous region |
| 16 | (30, 10) | -0.949 | -0.947 | Single continuous marginals | Continuous region |
| 17 | (30, 20) | -0.971 | -0.972 | Narrow-bandwidth artifact | Continuous region |
| 18 | (40, 1) | -0.825 | -0.802 | Single continuous marginals | Continuous region |
| 19 | (40, 10) | -0.951 | -0.949 | Narrow-bandwidth artifact | Continuous region |

Source: `C:\pyages-runs\reviewer-rc1-m4-postprocessing-1.0.2-20261129-171624\appendix_table.csv`.

Editorial note: if the phrase "narrow-bandwidth artifact" is judged too
technical for the table, replace it with "No robust separated mode" and keep
the bandwidth-specific classification in the archive. The latter is likely
the more readable manuscript option.
