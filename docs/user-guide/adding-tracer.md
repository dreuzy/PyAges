# Adding a New Tracer

This guide explains how to add a new environmental tracer to PyAges. Tracers are chemical species with known atmospheric histories used for groundwater age dating.

The default paths below are relative to the current working directory. Run the
commands from the root of a PyAges source checkout when contributing a tracer
to the packaged catalogue. For a project-specific tracer, use `--output` to
select a separate tracer root, then set `tracers.data_directory` to that same
root in the workflow YAML. A separately installed data package is described in
{doc}`external-tracers`.

## Choose how the tracer is supplied

PyAges accepts tracer definitions through three file-based routes:

- packaged definitions under `data_core/data_tracer/`;
- a project-specific root selected with `tracers.data_directory` in a workflow
  or with the corresponding `directory` argument in the Python API;
- a separately installed data package advertised through the
  `pyages.tracers` entry-point group.

The three routes use the same layout. A tracer named `<name>` is defined by
`<name>/<name>.yaml` below the selected root. If that file contains
`recharge: true`, PyAges also loads `<name>/recharge.csv`. A directory added to
a selected file root does not require editing a central list. Use
`pyages list tracers` to inspect the conflict-free names visible in the current
environment. For installed data packages, PyAges records the supplying package
and source-file hashes, and reports duplicate names instead of choosing one
package by installation order. See {doc}`external-tracers` for the packaging,
conflict, and provenance rules.

For synthetic tests, a tracer response can instead be supplied directly as a
Python function:

```python
import numpy as np

from pyages.tracer.simple_tracers import SyntheticTracer

tracer = SyntheticTracer(
    name="synthetic_decay",
    unit="arbitrary",
    concentration_fn=lambda recharge_date, age: 100.0 * np.exp(-age / 20.0),
)
```

`SyntheticTracer` satisfies the `ConvolutionTracerProtocol` used by the same
forward calculation as file-based tracers. It is a contributor interface for
programmatic and qualification studies rather than part of the stable tracer
facade. In every route, the declared tracer unit must exactly match the
observation unit before calibration. PyAges checks these labels but does not
perform physical-unit conversion; see {doc}`concentrations`.

## Quick Method: Use the Template Generator

The easiest way to create a new tracer is with the template generator:

```bash
pyages new tracer <name> [--layout source|plugin] [--with-decay] [--no-chronicle] [-o <output_dir>]
```

**Options:**
- `--with-decay`: Include radioactive decay configuration
- `--no-chronicle`: Use constant recharge instead of a chronicle template
- `--layout plugin`: Create a complete separately installable package
- `--output`, `-o`: Select the tracer root for `--layout source`, or the complete
  standalone project destination for `--layout plugin`

**Examples:**

```bash
# Standard atmospheric tracer
pyages new tracer krypton85

# Radioactive tracer
pyages new tracer argon39 --with-decay

# Constant-recharge tracer
pyages new tracer synthetic --no-chronicle

# Project-specific tracer root
pyages new tracer krypton85 --output project-data/tracers

# Separately installed data-only plugin
pyages new tracer krypton85 --layout plugin

# Plugin project at an explicit destination (the name is not appended)
pyages new tracer krypton85 --layout plugin --output ../krypton85-provider
```

With the default output, this creates:
- `data_core/data_tracer/<name>/<name>.yaml` - Configuration file
- `data_core/data_tracer/<name>/recharge.csv` - Sample data (replace with real data)

For a custom output such as `project-data/tracers`, configure the same root in
the workflow:

```yaml
tracers:
  data_directory: project-data/tracers
```

For plugin layout, `--output` instead names the complete project directory.
The generated README then covers installation, testing, data provenance, and
the single-date smoke workflow.

---

## Manual Method: Step by Step

### Step 1: Create the Tracer Directory

```bash
mkdir data_core/data_tracer/mytracer
```

### Step 2: Create the Configuration File

Create `data_core/data_tracer/mytracer/mytracer.yaml`:

```yaml
# MyTracer Configuration

# Unit of concentration measurement
unit: pptv

# Optional, but recommended for a new contribution. A generated definition is
# illustrative until its scientific evidence has been reviewed.
qualification: illustrative

scientific_scope:
  model: generated_placeholder
  role: replace with the intended scientific use
  included: []
  excluded: [site-specific validation]
  source: replace with a persistent scientific citation

# Recharge chronicle from CSV file
recharge: true

# Optional: Radioactive decay (uncomment if needed)
# half_life: 12.32  # Published half-life in years

# Optional: In-situ production (uncomment if needed)
# production_rate: 0.0
```

### Step 3: Create the Recharge Chronicle

Create `data_core/data_tracer/mytracer/recharge.csv`:

```csv
date,concentration
1940.0,0.0
1950.0,10.5
1960.0,45.2
1970.0,120.8
1980.0,250.3
1990.0,350.0
2000.0,380.5
2010.0,395.2
2020.0,400.0
```

**Format requirements:**
- First column: decimal year (e.g., 2020.5 = July 1, 2020)
- Second column: atmospheric concentration
- Header must be exactly `date,concentration`
- At least two finite rows
- Dates must be unique and strictly increasing
- Comments allowed with `#` prefix

### Step 4: Test the Tracer

```python
from pyages.tracer import build_tracer

tracer = build_tracer("mytracer")
# For a project-specific root:
# tracer = build_tracer("mytracer", directory="project-data/tracers")
print(f"Name: {tracer.name}")
print(f"Unit: {tracer.unit}")
print(f"Date range: {tracer.datemin} - {tracer.datemax}")

# Test concentration lookup
# Water recharged in 1990 and sampled 20 years later, in 2010.
conc = tracer.get_concentration(date=1990.0, time=20.0)
print(f"Concentration after 20 years of travel: {conc}")
```

## Validate and test the tracer

Confirm discovery and run the common integration contract:

```bash
pyages list tracers
pyages check tracer mytracer

# For a project-specific tracer root:
pyages check tracer mytracer --directory project-data/tracers
```

The checker constructs the tracer, records its provenance, validates canonical
`recharge.csv` columns and finite rows, requires unique increasing dates,
checks that a recharge or production source exists, and exercises finite
scalar and vector responses at representative travel times. It also reports
the declared qualification and checks whether the response
varies over the configured recharge-date/age range.

Passing this check proves technical usability, not scientific correctness or
site-specific informativeness. The provider must still justify the source
chronicle, units, transformations, decay or production assumptions, and
expected values against cited independent references.

Do not promote a generated definition from `illustrative` to `idealized` or
`qualified` merely because this checker passes. Follow
{doc}`../dev/tracer-qualification` and make the intended interpretation visible
in {doc}`tracer-catalog`.

For a tracer contributed to PyAges, run the focused repository tests:

```bash
python -m pytest -q tests/tracer tests/convolution
```

The most relevant modules are:

| Module | Evidence supplied |
| --- | --- |
| `tests/tracer/test_tracer_config.py` | Configuration schema and invalid combinations |
| `tests/tracer/test_tracer_from_data.py` | Chronicle loading, interpolation, response shapes, and boundary behavior |
| `tests/tracer/test_distributed_tracer_contracts.py` | Packaged tracer metadata, reference values, decay, and production contracts |
| `tests/tracer/test_decay_contract.py` | Analytical half-life and mean-lifetime identities |
| `tests/tracer/test_tracer_checks.py` | The common checker against valid and deliberately invalid providers |
| `tests/tracer/test_external_tracer_plugin.py` | Installed plugin discovery, checks, and single-date and temporal workflows |
| `tests/convolution/` | Coupling of tracer responses to all supported LPM strategies |

Separately installed packages should run their generated provider tests as
well as `pyages check tracer`. See {doc}`external-tracers` for that complete
workflow, {doc}`../dev/testing` for test scopes, and
{doc}`../dev/test-inventory` for the generated case list.

---

## Configuration Reference

### Basic Configuration

The `qualification` field below is optional for project-specific or legacy
files. Its omission makes no qualification claim and retains historical
availability. Declare it explicitly for a contribution to the built-in PyAges
catalogue, where repository policy requires a reviewed classification.

```yaml
# Required: concentration unit
unit: pptv      # or TU, pmC, Bq/L, fraction_modern, mol, etc.

# Optional for external and project-specific tracer files
qualification: qualified

# Required: recharge source (choose one)
recharge: true                 # Load from recharge.csv
# OR
recharge_constant: 100.0       # Use constant value
```

### Radioactive Decay

For tracers that decay radioactively (3H, 14C, 39Ar, 85Kr, etc.):

```yaml
# Choose exactly one decay convention:
half_life: 12.32               # published half-life in years
# decay_mean_lifetime: 17.77   # equivalent mean lifetime in years
```

**Common decay constants:**

| Tracer | `half_life` (years) | Equivalent `decay_mean_lifetime` (years) |
|--------|---------------------|------------------------------------------|
| Tritium (3H) | 12.32 | 17.77 |
| Carbon-14 | 5,730 | 8,267 |
| Krypton-85 | 10.76 | 15.52 |
| Argon-39 | 267 | 385.20 |
| Krypton-81 | 229,000 | 330,377 |
| Chlorine-36 | 301,000 | 434,251 |

**Formula:** `decay_mean_lifetime = half_life / ln(2)`. Configure one, and
only one, of the two keys above.

The packaged `81Kr` definition is a normalized ideal decay tracer. The
packaged `36Cl_ideal` definition is intentionally more explicit: real 36Cl
dating also requires a justified initial 36Cl/Cl ratio and may require
corrections for total chloride and underground production.

For practical conversions, the coupled tritium/tritiogenic-helium model, and
the scientific limits of these ideal definitions, see
{doc}`radioactive-tracer-pairs`.

### Geoproduction

For tracers produced in situ in the aquifer:

```yaml
# Production rate in concentration units per year
production_rate: 0.5
```

This is used for tracers like 14C (produced by cosmic rays in the subsurface) or 4He (produced by radioactive decay of U/Th).

### Manual Date Range

If not using a recharge chronicle:

```yaml
recharge: false
recharge_constant: 100.0
datemin: 1940.0
datemax: 2025.0
```

---

## Recharge Chronicle Format

### Standard CSV Format

```csv
date,concentration
1940.0,0.01
1940.5,0.01
1941.0,0.02
...
2025.0,213.0
```

### With Comments and Metadata

```csv
# ============================================================================
# CFC-11 Atmospheric Recharge Chronicle
# ============================================================================
#
# Tracer: CFC-11 (Trichlorofluoromethane)
# Unit: pptv (parts per trillion by volume)
#
# Data Source: NOAA Global Monitoring Laboratory
# Reference: https://gml.noaa.gov/hats/combined/CFC11.html
#
# Temporal Coverage: 1940.0 - 2025.0
# Temporal Resolution: 0.5 years (semi-annual)
#
# ============================================================================
date,concentration
1940.0,0.01
1940.5,0.01
1941.0,0.02
```

### Tips for Data Quality

1. **Temporal resolution**: Use at least annual data; semi-annual is better
2. **Coverage**: Ensure data covers the expected age range of your groundwater
3. **Extrapolation**: Don't extrapolate beyond the data range
4. **Units**: Be consistent with the unit specified in the YAML file

---

## Complete Examples

### Example 1: Sulfur Hexafluoride (SF6)

A stable atmospheric tracer that is still increasing.

**sf6/sf6.yaml:**
```yaml
# SF6 Tracer Configuration
unit: pptv
recharge: true
```

**sf6/recharge.csv:**
```csv
date,concentration
1970.0,0.1
1980.0,1.0
1990.0,3.0
2000.0,5.5
2010.0,7.5
2020.0,10.5
```

### Example 2: Tritium (3H)

A radioactive tracer with the famous "bomb peak" from nuclear testing.

**3H/3H.yaml:**
```yaml
# Tritium Tracer Configuration
unit: TU
recharge: true
half_life: 12.32
```

**3H/recharge.csv:**
```csv
date,concentration
1957.5,24.0
1963.0,1001.0
1963.5,945.0
2000.0,3.70
2009.5,2.60
2010.0,2.55
```

### Example 3: Carbon-14 (14C)

Long-lived radioactive tracer with geoproduction.

**14C/14C.yaml:**
```yaml
# Carbon-14 Tracer Configuration
unit: pmC
recharge: true
half_life: 5730
production_rate: 0.5  # In-situ production
```

### Example 4: Constant Tracer (Synthetic)

For testing or simplified models.

**synthetic/synthetic.yaml:**
```yaml
# Synthetic constant tracer
unit: arbitrary
recharge: false
recharge_constant: 100.0
datemin: 1900.0
datemax: 2100.0
```

---

## Using Custom Data Sources

### From Excel Files

Convert your Excel data to CSV:

```python
import pandas as pd

# Read Excel
df = pd.read_excel("my_data.xlsx", sheet_name="Sheet1")

# Select and rename columns
df = df[["Year", "Concentration"]].copy()
df.columns = ["date", "concentration"]

# Save as CSV
df.to_csv("data_core/data_tracer/mytracer/recharge.csv", index=False)
```

### From NOAA or Other Databases

```python
import pandas as pd

# Download NOAA CFC data
url = "https://gml.noaa.gov/webdata/hats/combined/CFC11.csv"
df = pd.read_csv(url, comment="#")

# Process to required format
df_out = pd.DataFrame(
    {
        "date": df["year"] + df["month"] / 12,
        "concentration": df["NH_monthly"],  # Northern Hemisphere
    }
)

df_out.to_csv("data_core/data_tracer/cfc11_updated/recharge.csv", index=False)
```

---

## Physics of Tracers

### The Convolution Equation

For a tracer history beginning at `t_min`, the concentration calculated by
PyAges at time `t` is:

```
C(t) = ∫₀^(t - t_min) [C_in(t - τ) × exp(-βτ) + C_prod(τ)] dF(τ)
```

Where:

- `C_in(t - τ)` = Input concentration at recharge time
- `F(τ)` = Transit-time probability measure supplied by the LPM
- `exp(-βτ)` = Radioactive decay factor
- `C_prod` = Geoproduction contribution

Probability mass older than the available tracer history contributes zero and
is not renormalized. Inspect `Convolution.window_mass()` when the old tail may
extend before `t_min`. The normative equation and all boundary conventions are
defined in {doc}`../scientific-methods`.

### Decay Correction

For radioactive tracers, the decay factor is:

```
decay_factor = exp(-βτ)
```

Where `β = ln(2) / half_life`, or equivalently
`β = 1 / decay_mean_lifetime`.

### Geoproduction

For tracers with in-situ production, the contribution accumulates over transit time:

```
C_prod = production_rate × τ  (no decay)
C_prod = (production_rate / β) × (1 - exp(-βτ))  (with decay)
```

---

## Troubleshooting

### "Tracer not found"

- Check directory name matches tracer name
- Verify YAML file is named `<tracer>/<tracer>.yaml`
- For a packaged tracer, run `pyages check tracer <name>` and
  `pyages list tracers`.
- For a project-specific tracer, verify that `tracers.data_directory` points to
  the root containing the tracer directory.

### "FileNotFoundError: recharge.csv"

- Ensure `recharge.csv` exists in the tracer directory
- Or set `recharge: false` and use `recharge_constant`

### "Date out of range"

- Extend your recharge chronicle data
- Or adjust the sampling date in your input file

### Unexpected Concentrations

- Verify units match between YAML and input data
- Check that exactly one of `half_life` or `decay_mean_lifetime` is configured
- Ensure recharge data covers the required time range

---

## Data Sources

Common atmospheric tracer data sources:

| Tracer | Source |
|--------|--------|
| CFCs, SF6 | [NOAA HATS](https://gml.noaa.gov/hats/) |
| Tritium | [IAEA GNIP](https://nucleus.iaea.org/Pages/GNIPR.aspx) |
| Carbon-14 | [IntCal](https://www.intcal.org/) |
| Noble gases | [USGS](https://water.usgs.gov/lab/) |
