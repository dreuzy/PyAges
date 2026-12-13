# Data provenance and redistribution notice

This notice covers scientific data and data-derived files distributed in the
PyAges source repository and Python package. It does not replace the citations
embedded in individual CSV, YAML, text, or spreadsheet files.

The PyAges software is licensed under CeCILL 2.1. That software license does not
automatically relicense third-party data. Each source below retains its own
terms, attribution requirements, and scientific limitations.

On 19 August 2026, the project maintainer confirmed that the project-owned data
and Excel files listed below may remain in, and be redistributed with, the
source repository. Source-specific attribution and restrictions still apply.

## Atmospheric tracer histories

| Repository material | Source and transformations | Redistribution and attribution |
| --- | --- | --- |
| `data_core/sources/tracer/CFC-SF6 chronicles, December 2025.xlsx` | Working compilation of Northern Hemisphere CFC-11, CFC-12, CFC-113, and SF6 atmospheric histories. The workbook metadata identifies Barbara Yvard as creator. Its cells and comments refer to USGS age-dating air curves and NOAA Global Monitoring Laboratory HATS data. | Project redistribution confirmed. Cite USGS and NOAA and identify PyAges/local updates when redistributing a modified copy. |
| `data_core/sources/tracer/CFC-SF6 chronicles, Octobre 2024.xlsx` | Earlier working compilation of CFC and SF6 atmospheric histories; workbook metadata identifies Barbara Yvard as creator. | Project redistribution confirmed. Cite USGS and NOAA and identify local modifications. |
| `data_core/sources/tracer/CFCs-SF6 chronicles 1940-2020.xlsx` | Historical working compilation used to prepare tracer recharge series. Workbook metadata identifies Barbara Yvard as creator and Jean-Raynald de Dreuzy as a later editor. | Project redistribution confirmed. Cite the upstream atmospheric-data providers and identify local modifications. |
| `data_core/data_tracer/cfc11/recharge.csv` | NOAA Global Monitoring Laboratory CFC-11 combined record, supplemented before the observational period by a legacy reconstruction and sampled on a semi-annual grid. Citation: Dutton et al. (2025), <https://doi.org/10.15138/BVQ6-2S69>. | NOAA material is generally public domain in the United States. Cite NOAA GML and the dataset DOI. Do not imply NOAA endorsement. |
| `data_core/data_tracer/cfc12/recharge.csv` | NOAA Global Monitoring Laboratory CFC-12 combined record, supplemented before the observational period by a legacy reconstruction and sampled on a semi-annual grid. Citation: Dutton et al. (2025), <https://doi.org/10.15138/PJ63-H440>. | Same conditions as the CFC-11 record. |
| `data_core/data_tracer/cfc113/recharge.csv` | NOAA Global Monitoring Laboratory CFC-113 combined record, with a retained legacy reconstruction before 1992 and semi-annual sampling. Citation: Dutton et al. (2025), <https://doi.org/10.15138/4N0D-4M07>. | Same conditions as the CFC-11 record. |
| `data_core/data_tracer/sf6/recharge.csv` | NOAA Global Monitoring Laboratory SF6 values from 1995 onward, sampled on a semi-annual grid, with the legacy PyAges/TracerLPM reconstruction retained before 1995. The current file provenance does not identify direct AGAGE-derived values. Citation: Dutton et al. (2023), <https://doi.org/10.15138/TQ02-ZX42>. | Cite NOAA GML and the dataset DOI for the observational portion and retain the PyAges/TracerLPM provenance note for the pre-1995 reconstruction. |
| `data_core/data_tracer/3H/recharge.csv` | Tritium precipitation history attributed in the file header to the IAEA/WMO Global Network of Isotopes in Precipitation (GNIP/WISER), <https://nucleus.iaea.org/Pages/GNIPR.aspx>. | Cite the IAEA GNIP database. Users reusing the data outside PyAges must check the current IAEA data-use terms. |
| `data_core/data_tracer/14C_NH/recharge.csv` and `14C_SH/recharge.csv` | Curves derived from the `StoredTracerData` sheet of the USGS TracerLPM workbook. The file headers identify IntCal09 for the pre-bomb period and Hua et al. (2021), as distributed through CALIBomb/IntCal, for the post-bomb period. Monthly workbook data were aggregated to annual means where documented. | TracerLPM is published by USGS as public-domain software. Retain the USGS attribution, the calibration-curve citations, and the transformation notes. Check the cited calibration datasets' terms for independent redistribution. |
| `data_core/data_tracer/kr85/recharge.csv` | Simplified annual PyAges input function based on published Northern Hemisphere atmospheric 85Kr measurements, with Ahlswede et al. (2013) and Bollhöfer et al. (2019) retained as primary literature references. An openly licensed reference compilation is Kersting et al. (2020), *Atmospheric krypton-85 activity concentrations*, Mendeley Data v1, <https://doi.org/10.17632/p32bmw6rgs.1>. The PyAges annual curve is not asserted to reproduce that compilation record-for-record. | Project redistribution of the PyAges input curve is confirmed. The Kersting et al. reference dataset is CC BY 4.0 and should be cited when reused directly. |
| `data_core/data_tracer/81Kr/81Kr.yaml` | Ideal normalized decay definition using the 229,000-year half-life and approximate application range documented in IAEA TECDOC 2061, <https://www-pub.iaea.org/MTCD/Publications/PDF/TE-2061web.pdf>. It contains no third-party measurement series. | Scientific constants and project-authored metadata; cite the IAEA source when using the definition. |
| `data_core/data_tracer/36Cl_ideal/36Cl_ideal.yaml` | Ideal normalized decay definition using the central 301,000-year half-life from Chapter 6 of the IAEA guide *Isotope Methods for Dating Old Groundwater*, <https://www-pub.iaea.org/MTCD/Publications/PDF/Pub1587_web.pdf>. It deliberately excludes site-specific initial-ratio, chloride, and underground-production corrections. | Scientific constants and project-authored metadata; cite the IAEA source and retain the `_ideal` qualification. |
| `data_core/data_tracer/39Ar/39Ar.yaml` | Ideal normalized constant-initial-activity response using the documented argon-39 half-life. | Project-authored scientific metadata; retain the idealized qualification and cite the source recorded in the YAML. |
| `data_core/data_tracer/Li/` | Project-authored ideal linear-accumulation response with an arbitrary rate of 1 mol/L/year. It is not an observational lithium dataset or a universal water--rock interaction model. | Redistribution confirmed. Retain `qualification: illustrative`; do not present it as a qualified Li age tracer. |
| `data_core/data_tracer/NO3/` | Inactive legacy placeholder plus unselected chronicle, linear, and sigmoidal candidates. Their spatial provenance and mg/L chemical basis are unresolved. | Redistribution confirmed for preservation. The active definition is incomplete and must not be used or redistributed as an authoritative nitrate input history. |
| `data_core/data_tracer/SO4/` | Project-authored constant 10 mg/L stable-solute example. A normalized convolution is 10 mg/L for every age distribution. | Redistribution confirmed. Retain the illustrative, non-age-informative qualification; it is not an authoritative sulfate dataset. |

Official source information:

- USGS TracerLPM: <https://www.usgs.gov/software/tracerlpm>
- USGS copyright and credits policy: <https://www.usgs.gov/information-policies-and-instructions/copyrights-and-credits>
- USGS attribution guidance: <https://www.usgs.gov/information-policies-and-instructions/acknowledging-or-crediting-usgs>
- NOAA digital-media conditions: <https://sos.noaa.gov/copyright/>
- NOAA GML combined SF6 record: <https://gml.noaa.gov/hats/combined/SF6.html>
- Kersting et al. (2020) atmospheric 85Kr compilation: <https://doi.org/10.17632/p32bmw6rgs.1>

The three working spreadsheets are grouped under `data_core/sources/tracer/`
and retained in the source repository for provenance and auditability. They are
not runtime resources and are excluded from built Python distributions; the
normalized CSV and YAML resources are the packaged inputs used by PyAges.

## USGS national groundwater-age campaign

| Repository material | Source and transformations | Redistribution and attribution |
| --- | --- | --- |
| `data_core/sources/usgs/national_groundwater_age_v1_1/DataForNationalGroundwaterAge_1_1.zip` | Immutable USGS ScienceBase attachment *Data for Distribution of Groundwater Age in Aquifers Used for Public Supply in the Continental United States, 2004–2017 (Version 1.1: June 2022)*, DOI <https://doi.org/10.5066/P9W7T0DN>. It contains Tables 1 through 10 used by the portable article campaign. | USGS-authored data are public domain in the United States and the ScienceBase item identifies CC0 1.0. Cite Jurgens, Musgrove, McAdoo, McMahon, and Faulkner (2022), retain the data-release DOI, and do not imply USGS endorsement. |
| `data_core/sources/usgs/tracerlpm_v1_1/TracerLPM_V_1_1.xlsm` | Byte-exact official TracerLPM 1.1 workbook extracted from the USGS x64 installer for the campaign's archived tracer histories and definitions. Macros are never executed by the preparation procedure. | The official release page labels TracerLPM public domain. This file is not relicensed under CeCILL 2.1. Retain the TracerLPM and USGS attribution, cite Jurgens, Böhlke, and Eberts (2012), <https://doi.org/10.3133/tm4F3>, and do not imply USGS endorsement. |

The three Jurgens references have distinct roles in the campaign provenance:

- **Source data:** Jurgens, B. C., Musgrove, M., McAdoo, M. A., McMahon,
  P. B., and Faulkner, K. E. (2022), *Data for Distribution of Groundwater Age
  in Aquifers Used for Public Supply in the Continental United States,
  2004–2017 (Version 1.1: June 2022)*, U.S. Geological Survey data release,
  <https://doi.org/10.5066/P9W7T0DN>.
- **Associated scientific interpretation:** Jurgens, B. C., Faulkner, K. E.,
  McMahon, P. B., Hunt, A. G., Casile, G. C., Young, M. B., and Belitz, K.
  (2022), *Over a third of groundwater in USA public-supply aquifers is
  Anthropocene-age and susceptible to surface contamination*, *Communications
  Earth & Environment*, 3, 153,
  <https://doi.org/10.1038/s43247-022-00473-y>.
- **Software and method:** Jurgens, B. C., Böhlke, J. K., and Eberts, S. M.
  (2012), *TracerLPM (Version 1): An Excel workbook for interpreting groundwater
  age distributions from environmental tracer data*, USGS Techniques and
  Methods 4-F3, <https://doi.org/10.3133/tm4F3>.

The exact SHA-256 values and byte sizes are recorded in
`data_core/sources/usgs/SOURCES.yaml`. The generated 1,138-case campaign,
MCMC chains, reports, and machine-specific execution metadata remain external
artifacts; only the authoritative inputs, portable procedures, compact
protocols, and tests are versioned in Git.

The article evidence archive may also contain the exact unmodified USGS add-in
`TracerLPMfunctions_64_v_1.xll` (132,608 bytes; SHA-256
`17C37328D606864754A2F115FEC1CA56A70A06FC05BC5123DEB1A462FC91F9A7`).
The USGS manual identifies this add-in as distributed with TracerLPM, and the
official release page labels the product public domain. The x64 MSI also
contains Microsoft Visual C++ runtime DLLs; those Microsoft binaries are not
part of the PyAges repository or publication archive and retain their own
terms. The XLL rights and static-security review is recorded in
`docs/reports/tracerlpm_xll_rights_security_audit_2026-12-04.md`.

## Ploemeur observations

The source spreadsheets under `sites/ploemeur/data/brut/`, including the CFC
chronicles and well measurements, are project-authorized observation data. The
text files in the same directory are manually maintained exports. Files under
`sites/ploemeur/data/ori/` are normalized derivatives produced by
`python -m sites.ploemeur.scripts.prepare_observations`.

Redistribution of these source and normalized files with the PyAges repository
was confirmed by the project maintainer on 19 August 2026. Reusers should cite
the PyAges project and the **Ploemeur-Guidel observatory, SNO H+ / OZCAR**, whose
site description and data-access catalogue are available at
<https://hplus.ore.fr/en/ploemeur/>. Questions about the institutional dataset
and attribution can be addressed to `hplus-contact@univ-rennes1.fr`. A useful
site-context reference is Le Borgne et al. (2004), *Water Resources Research*,
<https://doi.org/10.1029/2003WR002436>. These references identify the
observatory; they do not imply that every local working-table value was
downloaded from that publication.

## Holten example data

The Holten workbook and derived tables under `examples/natural/holten/doc/`,
the prepared well files under `examples/natural/holten/data/`, and the local
tracer histories reproduce data and reported model fractions from:

> Visser, A., Broers, H. P., Purtschert, R., Sültenfuß, J., and de Jonge, M.
> (2013). Groundwater age distributions at a public drinking water supply well
> field derived from multiple age tracers (85Kr, 3H/3He, and 39Ar). *Water
> Resources Research*, 49, 7778–7796.
> <https://doi.org/10.1002/2013WR014012>

The project maintainer confirmed redistribution of the extracted and prepared
data. The publisher PDF and locally prepared presentation are not part of the
versioned source distribution; obtain the article through its DOI.

## Other examples, tests, and validation data

- Data under `examples/natural/albuquerque/` are local example inputs prepared
  from the Albuquerque public-supply-well case described by Jurgens, Böhlke,
  and Eberts (2012), *TracerLPM: An Excel Workbook for Interpreting Groundwater
  Age Distributions from Environmental Tracer Data*, USGS Techniques and
  Methods 4-F3, <https://doi.org/10.3133/tm4F3>. Redistribution of the prepared
  tables was confirmed by the project maintainer; retain both the USGS and
  PyAges transformation attribution.
- Files under `tests/data/` and `tests/golden/` are compact fixtures or
  regression values created for PyAges. They may be redistributed with the
  software and are not independent reference datasets.
- Files under `validation/tracerlpm/benchmark/inputs/` and `references/` are
  deterministic synthetic inputs and compact reference values produced by the
  documented validation scripts. Large generated observations, raw Excel
  exports, campaign outputs, and reports are deliberately excluded from Git.

## Scientific-use disclaimer

The data are provided for reproducibility and software validation. Presence in
the repository does not certify fitness for a particular hydrogeological
interpretation. Check units, temporal coverage, spatial applicability,
transformations, uncertainty assumptions, and the cited primary sources before
using a dataset in scientific or operational work.
