# Installation environments

PyAges deliberately records two different application environments and one
small packaging-tool baseline.

`environment.yml` is the Python 3.12 baseline for reproducing the historical
article campaign. Its recorded scientific core is Python 3.12, NumPy 2.1.2,
SciPy 1.14.1, pandas 2.2.3, and Matplotlib 3.10.8. It is not the PyAges 1.0 user
environment and does not retroactively qualify the archived campaign on newer
dependencies. It records the direct environment, not the exact historical
platform-specific transitive solve. Create it from the repository root and
install PyAges without changing those dependencies with:

```bash
conda env create -f install/environment.yml
conda activate pyages-article-reproduction
$env:PYTHONNOUSERSITE = "1"  # PowerShell; use export ...=1 in POSIX shells
python -m pip install --no-deps -e .
```

Keep `PYTHONNOUSERSITE=1` set for the preflight and the complete campaign. This
prevents packages installed in the per-user Python directory from shadowing the
qualified Conda environment. The Windows reproduction wrappers set it
automatically.

The JupyterLab tooling pin may receive a security-only patch update without
changing the recorded scientific core. The 4.6.6 pin replaces 4.6.3 for that
reason; Python, NumPy, SciPy, pandas, and the other numerical campaign inputs
remain unchanged.

`bootstrap-constraints.txt` pins `pip`, `setuptools`, and `wheel`. These tools
create, install, and build the application environment, so qualifying them
avoids silently using whichever versions happened to ship with a local Python
or CI image. Install them first in a normal virtual environment:

```bash
python -m pip install --upgrade -r install/bootstrap-constraints.txt
```

`constraints.txt` is the separately qualified baseline for the PyAges 1.0
user/development environment. It pins SciPy 1.18.1 and is
exercised by CI on Python 3.12, 3.13, and 3.14. Create a normal virtual
environment, install the bootstrap tools above, then install PyAges with:

```bash
python -m pip install -c install/constraints.txt -e .
```

For development, documentation, tests, and release checks, install the declared
extras instead:

```bash
python -m pip install -c install/constraints.txt -e ".[dev,docs,examples]"
```

The adaptive parallel-tempering fallback is optional. Ordinary MH and the base
installation do not require or import pyPESTO. Install the qualified backend
only when enabling `tempered_fallback` or running its integration test:

```bash
python -m pip install -c install/constraints.txt -e ".[tempering]"

# Contributor environment including the backend and its test tools
python -m pip install -c install/constraints.txt -e ".[dev,tempering]"
```

For a complete dependency audit, request every group with
`.[dev,docs,examples,tempering]`. pyPESTO 0.8.0 is a direct optional pin in
`constraints.txt`; its own dependencies remain resolver-selected transitive
packages, consistent with the constraint-file policy below.

The optional-backend CI job installs that pin and runs the real integration
contract on Python 3.12, 3.13, and 3.14 on Linux plus Python 3.12 on Windows.
At runtime, PyAges also rejects pyPESTO versions outside the compatible 0.8
series or a backend missing the qualified sampler hooks before sampling starts.

Omit `-c install/constraints.txt` only when deliberately testing newer direct
dependencies against the compatibility ranges declared in `pyproject.toml`.
The constraints qualify direct dependencies; they are not a bit-for-bit lock
of platform-specific transitive packages.

Both qualified files record their review date. The Git commit containing a
given version is the permanent source revision. The detailed distinction among
compatible declarations, qualified pins, installed packages, and historical
reproduction is explained in `docs/dev/dependencies.md`.

The package metadata accepts SciPy 1.14.1 through the 1.18 series on Python
3.12 and 3.13. Python 3.14 requires SciPy 1.16.1 or newer because 1.14.1 has no
CPython 3.14 wheel. CI tests both these lower boundaries and the user pin. The
versions and wheel availability can be checked in the official PyPI records
for [SciPy 1.14.1](https://pypi.org/project/scipy/1.14.1/),
[SciPy 1.16.1](https://pypi.org/project/scipy/1.16.1/), and
[SciPy 1.18.1](https://pypi.org/project/scipy/1.18.1/).

The package metadata accepts pandas 2.2 through the 3.x series. The normal CI
matrix exercises the qualified pandas 3 pin from `constraints.txt`. A separate
compatibility job installs pandas 2.2.3, promotes `FutureWarning` to errors, and
repeats the suite with future string inference and Copy-on-Write diagnostics
enabled. The historical article environment remains pinned independently and
is not changed by this compatibility check.

The optional IDE and media stack is intentionally separate from the reference
environment because it is not required by the package:

```bash
conda install -c conda-forge spyder imageio ffmpeg av imageio-ffmpeg
```

The distribution, import package, and CLI share the same `pyages` name. The
current source version is `1.1.0rc2`; install that exact candidate checkout with:

```bash
python -m pip install .
pyages check
```

Package-index availability does not define the version of a source checkout.
Use the editable commands above when developing or qualifying an exact commit.
If the candidate is published on a package index, select it deliberately with
`python -m pip install --pre pyages==1.1.0rc2`; an ordinary unpinned install
continues to prefer the newest stable release. Python code continues to use
`import pyages`.
