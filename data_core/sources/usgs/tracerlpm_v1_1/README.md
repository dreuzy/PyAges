# USGS TracerLPM 1.1 workbook

`TracerLPM_V_1_1.xlsm` is the byte-exact workbook extracted administratively
from the official USGS x64 TracerLPM release. It is retained as immutable source
material for provenance and scientific audit. PyAges preparation code reads
workbook content without executing its VBA macros.

## Origin and integrity

- Official release: <https://www.usgs.gov/software/tracerlpm>
- Official x64 archive:
  <https://ca.water.usgs.gov/modeling-software/TracerLPM/TracerLPM_x64.zip>
- Workbook size: `4,363,317` bytes
- Workbook SHA-256:
  `3853611F7D20709F536EC27A58E50FC7F459EEC2E5A40AE6CCEBD07E3D0DB1E1`

The acquisition-chain hashes for the downloaded ZIP and enclosed MSI are in
the parent directory's `SOURCES.yaml`.

## Rights and attribution

The official USGS release page identifies TracerLPM as public-domain software.
This workbook is not relicensed under PyAges' CeCILL 2.1 license. Redistributed
copies should retain this notice, identify the USGS and the TracerLPM authors,
and cite:

> Jurgens, B. C., Böhlke, J. K., and Eberts, S. M. (2012), *TracerLPM
> (Version 1): An Excel workbook for interpreting groundwater age distributions
> from environmental tracer data*, USGS Techniques and Methods 4-F3.
> <https://doi.org/10.3133/tm4F3>

Do not imply that the USGS endorses PyAges. A modified workbook must be clearly
identified as modified and must describe the author, date, and extent of its
changes; it must not be presented as the official USGS workbook.

## Execution boundary

The workbook contains VBA and should be treated as active content if opened in
Excel. Repository and data-preparation workflows do not execute it. The article
comparison instead uses a separately qualified working copy and the hash-locked
USGS XLL on an isolated Windows/Excel host. See
`docs/reports/tracerlpm_xll_rights_security_audit_2026-12-04.md`.
