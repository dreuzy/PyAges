# Reviewer RC1-M3 response and manuscript integration

Date: 29 November 2026

Status: scientific analysis complete; integrated into the tracked manuscript
revision r021 and the working response-letter source. The final supplementary
numbering still requires author confirmation.

Formatting convention for submission-facing reuse: the reviewer comment is
shown in blue, while the author response and evidence remain in the normal text
colour.

## Reviewer comment

<div style="color: #0000FF;">

Table 3 indicates that PyAges and TracerLPM exhibit different advantages under
different experimental conditions. The authors should further explain the
reasons for these differences, particularly why one toolkit achieves better
parameter recovery in certain cases but performs worse in others. The
influence of the optimization methods and objective functions should also be
discussed.

</div>

## Scientific conclusion

The controlled paired analysis provides no evidence that relative L1 improves
parameter recovery over relative L2. Relative L2 has a modest but
statistically consistent advantage for mean-age recovery. The difference for
the second parameter is inconclusive. Aligning PyAges with the relative-L1
criterion used by TracerLPM reduces the typical difference between the two
tools, but does not improve recovery of the generating parameters. The
historical comparison therefore does not support a general ranking of either
the loss functions or the software.

## Controlled design

All 480 EPM and DM cases were optimized twice in PyAges with the same
observations, parameter bounds, starting points, Powell optimizer, and
numerical settings. Only the loss changed between the sum of absolute relative
residuals and the sum of squared relative residuals. Boundary solutions and
all numerical exceptions were retained. TracerLPM was not rerun.

## Results retained for the response

- Mean age: L2 lower error in 288 cases, L1 in 187, with five ties. Median
  absolute errors are 1.792 and 2.131 yr; Holm-adjusted paired Wilcoxon
  `p = 2.73e-6`.
- Second parameter: L2 lower error in 223 cases, L1 in 215, with 42 ties;
  `p = 0.181`.
- Median absolute PyAges–TracerLPM difference for mean age: 0.514 yr for the
  L2 branch and 0.322 yr for the L1 branch.
- Boundary solutions: 113 in L1, 125 in L2, and 135 in either branch.
- Six cross-objective local-minimization exceptions were retained without
  post-hoc restarts: five in L1 and one in L2.

## Manuscript integration

- Methods: controlled design, common optimizer, paired test, and Holm
  adjustment.
- Results: concise recovery results and qualified historical join.
- Appendix B: Table B3, Figure B1, boundary counts, and local-minimization
  exceptions.
- Supporting data: complete 480-pair dataset and exception table.

## Draft response

We added a controlled paired sensitivity analysis of relative L1 and relative
L2 losses over all 480 synthetic cases. The analysis provided no evidence that
L1 improved parameter recovery. L2 showed a modest advantage for mean-age
recovery, whereas differences for the second parameter were inconclusive.
Aligning the PyAges objective with the L1 criterion used by TracerLPM reduced
typical between-tool differences but did not improve recovery of the
generating parameters. We therefore revised the text to avoid ranking either
loss function or software globally.

## Evidence

- `C:\pyages-runs\reviewer-rc1-m3-1.0.2-20261129-125428\analysis\final\analysis-report.md`
- `C:\pyages-runs\reviewer-rc1-m3-1.0.2-20261129-125428\analysis\final\scientific-summary.json`
- `C:\pyages-runs\reviewer-rc1-m3-1.0.2-20261129-125428\analysis\full\results-paired.csv`
- `C:\pyages-runs\reviewer-rc1-m3-1.0.2-20261129-125428\analysis\final\objective-minimization-exceptions.csv`

## Author validation still required

Approve the final numbering and placement of Table B3 and Figure B1. No
additional simulation is required for this comment.
