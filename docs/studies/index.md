# Field-site applications

This section is for applications tied to a real observation site. A field-site
application keeps the measurements, their provenance, the local preparation
choices, and the hydrogeological questions together. It is different from a
general example: an example teaches how to run PyAges, whereas a field-site
application explains why particular data and assumptions were used at one
location.

Ploemeur has a narrative field-study page. The USGS--TracerLPM application has
an additional case catalogue because its article evaluation covers hundreds
of heterogeneous inversions. Most readers looking for a runnable calculation
should start with {doc}`../user-guide/running-examples` instead. The material
here is useful when reviewing field data, auditing case-level results,
reproducing article figures, or extending an application analysis.

The study files are part of the source repository and are not installed in the PyAges
package. Clone or download the repository before running a command whose path
starts with `sites/`.

```{toctree}
:maxdepth: 1

ploemeur
usgs-tracerlpm/index
```
