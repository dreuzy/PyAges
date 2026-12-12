# Third-party dependency notices

PyAges source code is distributed under CeCILL 2.1. The Python and .NET packages
below are dependencies, installed separately by package managers; their code is
not copied into the PyAges source tree or its Python wheel. Each dependency
retains its own copyright and licence terms. Binary distributions of these
projects can also contain separately licensed components; consult the notices
shipped with the exact package artifact being redistributed.

This audit records the direct dependency versions qualified in
`install/constraints.txt`, the packaging tools qualified in
`install/bootstrap-constraints.txt`, and the NuGet versions declared in project
files on 7 December 2026. The dependency declarations in `pyproject.toml`,
.NET project files, and the upstream package artifacts remain authoritative.

| Dependency | Qualified version | Upstream licence metadata |
| --- | --- | --- |
| `numpy` | `2.5.5` | BSD-3-Clause AND 0BSD AND MIT AND Zlib AND CC0-1.0 |
| `scipy` | `1.18.1` | BSD licence; additional bundled-component notices apply to binary artifacts |
| `pandas` | `3.1.1` | BSD licence |
| `matplotlib` | `3.11.2` | Python Software Foundation licence |
| `PyYAML` | `6.0.4` | MIT |
| `click` | `8.5.1` | BSD-3-Clause |
| `pydantic` | `2.14.4` | MIT |
| `packaging` | `26.3` | Apache-2.0 OR BSD-2-Clause |
| `build` | `1.6.1` | MIT |
| `psutil` | `7.2.2` | BSD-3-Clause |
| `pip-audit` | `2.10.1` | Apache-2.0 |
| `pytest` | `9.2.0` | MIT |
| `pytest-cov` | `7.1.0` | MIT |
| `pyright` | `1.1.411` | MIT |
| `ruff` | `0.17.6` | MIT |
| `twine` | `7.0.0` | Apache-2.0 |
| `sphinx` | `9.1.1` | BSD-2-Clause |
| `myst-parser` | `5.2.0` | MIT |
| `sphinxcontrib-mermaid` | `2.1.1` | BSD-2-Clause |
| `sphinx-rtd-theme` | `3.1.0` | MIT |
| `openpyxl` | `3.1.5` | MIT |
| `ipython` | `9.17.1` | BSD-3-Clause |
| `jupyterlab` | `4.6.6` | BSD licence |
| `pypesto` | `0.8.0` | BSD-3-Clause |
| `pip` | `26.2.1` | MIT |
| `setuptools` | `84.1.0` | MIT |
| `wheel` | `0.48.0` | MIT |
| `YamlDotNet` | `16.3.0` | MIT |
| `Microsoft.NET.Test.Sdk` | `17.11.1` | MIT |
| `xunit` | `2.9.2` | Apache-2.0 |
| `xunit.runner.visualstudio` | `2.8.2` | Apache-2.0 |

The direct dependencies use permissive terms and are consumed as external
modules. No incompatible copied or vendored source was identified in the PyAges
source tree during this audit. This inventory should be reviewed whenever a
dependency or its qualified version changes.
