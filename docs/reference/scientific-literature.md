# Scientific literature and external resources

This page collects the main external references used to explain and interpret
PyAges. It is an annotated reading guide, not a claim that the software
reproduces every convention in each publication. Links in the thematic pages
point here when a reference supports a general concept; site-specific pages
also cite the field study from which their observations or comparison values
come.

## Groundwater tracers and transit-time distributions

- **Cook, P. G., and Herczeg, A. L., eds. (2000). _Environmental Tracers in
  Subsurface Hydrology_. Springer.**
  [doi:10.1007/978-1-4615-4557-6](https://doi.org/10.1007/978-1-4615-4557-6).
  Broad reference for environmental tracers, groundwater-flow timescales,
  recharge, mixing, and tracer-specific interpretation.
- **Małoszewski, P., and Zuber, A. (1982). “Determining the turnover time of
  groundwater systems with the aid of environmental tracers: 1. Models and
  their applicability.” _Journal of Hydrology_, 57, 207–231.**
  [doi:10.1016/0022-1694(82)90147-0](https://doi.org/10.1016/0022-1694(82)90147-0).
  Foundational presentation of several groundwater lumped-parameter models
  and, importantly, of the need for prior hydrogeological knowledge when
  interpreting a fitted timescale.
- **Jurgens, B. C., Böhlke, J. K., and Eberts, S. M. (2012). _TracerLPM
  (Version 1): An Excel workbook for interpreting groundwater age
  distributions from environmental tracer data_. USGS Techniques and Methods
  4-F3.**
  [doi:10.3133/tm4F3](https://doi.org/10.3133/tm4F3).
  Practical reference for tracer--tracer and tracer--time applications,
  common LPM families, unsaturated-zone delay, and binary mixtures.
- **Eberts, S. M., Böhlke, J. K., Kauffman, L. J., and Jurgens, B. C. (2012).
  “Comparison of particle-tracking and lumped-parameter age-distribution
  models for evaluating vulnerability of production wells to contamination.”
  _Hydrogeology Journal_, 20, 263–282.**
  [doi:10.1007/s10040-011-0810-6](https://doi.org/10.1007/s10040-011-0810-6).
  Useful for understanding what an LPM can summarize, and why a complete age
  distribution is more informative than a single apparent or mean age.

## USGS national groundwater-age database

- **Jurgens, B. C., Musgrove, M., McAdoo, M. A., McMahon, P. B., and
  Faulkner, K. E. (2022). _Data for Distribution of Groundwater Age in
  Aquifers Used for Public Supply in the Continental United States, 2004–2017
  (Version 1.1: June 2022)_. U.S. Geological Survey data release.**
  [doi:10.5066/P9W7T0DN](https://doi.org/10.5066/P9W7T0DN).
  This is the machine-readable source of the ten USGS tables frozen for the
  article campaign. In particular, Table 4 contains the archived LPM inputs,
  fitted parameters, and modeled tracer values used to construct cases.
- **Jurgens, B. C., Faulkner, K. E., McMahon, P. B., Hunt, A. G., Casile,
  G. C., Young, M. B., and Belitz, K. (2022). “Over a third of groundwater in
  USA public-supply aquifers is Anthropocene-age and susceptible to surface
  contamination.” _Communications Earth & Environment_, 3, 153.**
  [doi:10.1038/s43247-022-00473-y](https://doi.org/10.1038/s43247-022-00473-y).
  This is the associated national scientific interpretation, not the file from
  which PyAges reads campaign rows.

The TracerLPM manual by Jurgens, Böhlke, and Eberts (2012), cited in the
preceding section, is the separate software and model-convention reference.
The data release, journal article, and software manual therefore support
different parts of the provenance chain and should all be retained when the
USGS campaign is described.

## Mathematical and statistical interpretation

- **Waugh, D. W., and Hall, T. M. (2002). “Age of stratospheric air: theory,
  observations, and models.” _Reviews of Geophysics_, 40(4).**
  [doi:10.1029/2000RG000101](https://doi.org/10.1029/2000RG000101).
  General age-spectrum reference used for the inverse-Gaussian convention.
  Its application is atmospheric, so PyAges uses the mathematical convention
  without treating the paper as a groundwater case study.
- **Vehtari, A., Gelman, A., Simpson, D., Carpenter, B., and Bürkner, P.-C.
  (2021). “Rank-normalization, folding, and localization: an improved
  $\hat R$ for assessing convergence of MCMC.” _Bayesian Analysis_, 16,
  667–718.**
  [doi:10.1214/20-BA1221](https://doi.org/10.1214/20-BA1221).
  Reference for rank-normalized split-$\hat R$ and bulk/tail effective sample
  sizes. These diagnostics assess numerical sampling, not hydrogeological
  adequacy.

- **Vousden, W. D., Farr, W. M., and Mandel, I. (2016). “Dynamic temperature
  selection for parallel tempering in Markov chain Monte Carlo simulations.”
  _Monthly Notices of the Royal Astronomical Society_, 455, 1919–1937.**
  [doi:10.1093/mnras/stv2422](https://doi.org/10.1093/mnras/stv2422).
  Algorithmic reference for adapting a temperature ladder to improve exchanges
  in parallel tempering. PyAges uses this mechanism only as an optional
  fallback and qualifies the independent cold chains separately.
- **Schälte, Y., Fröhlich, F., Jost, P. J., et al. (2023). “pyPESTO: a modular
  and scalable tool for parameter estimation for dynamic models.”
  _Bioinformatics_, 39, btad711.**
  [doi:10.1093/bioinformatics/btad711](https://doi.org/10.1093/bioinformatics/btad711).
  Software reference for the optional backend used by the adaptive
  parallel-tempering fallback. PyAges supplies its own groundwater-age target,
  persistence, and convergence policy around that backend.

## Field examples used by PyAges

- **Visser, A., Broers, H. P., Purtschert, R., Sültenfuß, J., and de Jonge, M.
  (2013). “Groundwater age distributions at a public drinking water supply
  well field derived from multiple age tracers ($^{85}$Kr, $^3$H/$^3$He, and
  $^{39}$Ar).” _Water Resources Research_, 49, 7778–7796.**
  [doi:10.1002/2013WR014012](https://doi.org/10.1002/2013WR014012).
  Source of the Holten seven-well, four-age-class comparison. PyAges reproduces
  that stated benchmark under documented conventions; it does not generalize
  the four-bin structure to every aquifer.
- **H+ Ploemeur–Guidel hydrogeological observatory.**
  [Official site description and data access](https://hplus.ore.fr/en/ploemeur/).
  Describes the fractured crystalline aquifer, monitoring network, pumping
  context, and long-term hydrochemical and hydrological observations behind
  the Ploemeur site studies.

## How to use these references

The literature supports the conceptual model and the interpretation of
diagnostics; it does not replace the study-specific evidence. For a new site,
record the observation source, analytical treatment, recharge histories,
units, uncertainty model, LPM choice, calibration ranges, and any departure
from the cited conventions. See {doc}`data-provenance` for the exact sources
and redistribution status of data shipped with PyAges.
