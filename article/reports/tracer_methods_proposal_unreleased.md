# Tracer methods proposal for the post-1.0.2 manuscript revision

## Version boundary

This note concerns code currently recorded under `Unreleased`.  The numerical
article campaign `1.0.2` remains attached to commit
`54fc246d2370f7bdc7dadef94ed1a8765c957499`.  Nothing in this note changes that
campaign, its quantitative results, or its immutable evidence package.

Before inserting the text below into a submitted manuscript, the authors must
either:

1. release and cite a software version containing these tracer developments;
   or
2. state explicitly that this is a later software capability not used to
   produce the archived `1.0.2` results.

In particular, the article must not imply that `81Kr` or `36Cl_ideal` was used
in the reported synthetic, Holten, or Ploemeur calculations.

## Proposed English Methods text: coupled tritium and helium-3

> Tritium and retained tritiogenic helium-3 were represented as two coupled
> responses sharing the same tritium concentration at recharge, (C_0(r)),
> where (r) is the recharge date. For water age (t), the remaining parent
> and accumulated stable daughter were calculated as
> (C_{3H}(t,r)=C_0(r)\exp(-\lambda t)) and
> (C_{3He,trit}(t,r)=C_0(r)[1-\exp(-\lambda t)]), respectively, with
> (lambda=\ln(2)/T_{1/2}). The implementation therefore enforces
> (C_{3H}+C_{3He,trit}=C_0) before numerical convolution. The first tracer
> argument is the recharge date rather than the sampling date; for a sample
> collected at date (s), the response at age (t) is evaluated at
> (r=s-t).

> This compact parent--stable-daughter model assumes one-for-one production
> and complete retention of tritiogenic helium in a closed saturated system.
> The helium response is expressed in tritium-unit equivalents. Atmospheric,
> terrigenic, and radiogenic helium, gas loss or exchange, daughter decay, and
> study-specific unsaturated-zone corrections are not represented unless they
> are included explicitly in the supplied study input.

For the Holten section, the above wording may be used only after confirming
that the cited campaign evidence used the same scientific equations.  Moving
the equations from study-specific code into the reusable tracer module is a
software refactoring; it is not by itself a new field result.

## Proposed English software-capability text

> The current tracer catalogue also provides ideal normalized radioactive
> responses for krypton-81 and chlorine-36. The `81Kr` definition starts from
> one fraction of modern atmospheric krypton and uses a half-life of 229,000
> years. Observations reported in percent modern krypton must therefore be
> divided by 100 before comparison. The `36Cl_ideal` definition starts from one
> fraction of an independently justified initial (^{36}Cl/Cl) ratio and uses
> a central half-life of 301,000 years. It deliberately excludes determination
> of the initial ratio, changes in total chloride, subsurface production and
> secular equilibrium, and the atmospheric nuclear-test pulse. These catalogue
> entries document software capability and were not used in the numerical or
> field applications reported here.

Scientific sources:

- krypton-81: [IAEA TECDOC 2061](https://www-pub.iaea.org/MTCD/Publications/PDF/TE-2061web.pdf);
- chlorine-36: [IAEA, *Isotope Methods for Dating Old Groundwater*, Chapter 6](https://www-pub.iaea.org/MTCD/Publications/PDF/Pub1587_web.pdf).

## Provisional claim--evidence rows

These rows belong to a future-version matrix or to a separate software-change
table.  They must not be merged into the frozen `1.0.2` campaign matrix without
an explicit version transition.

| ID | Statut | Affirmation | Preuve | Destination | Garde-fou |
| --- | --- | --- | --- | --- | --- |
| TRC-01 | contrôle logiciel | Le logiciel courant fournit un modèle conservatif réutilisable pour un parent radioactif et une fille stable. | `pyages/tracer/parent_daughter.py`; `tests/tracer/test_parent_daughter.py` | Méthodes ou supplément logiciel | Ne pas généraliser aux filles radioactives, aux pertes de gaz ou aux rapports de branchement différents de un. |
| TRC-02 | contrôle logiciel | Le couple 3H/3He tritiogénique partage une histoire d'entrée et une demi-vie, et possède une identité scientifique utilisable par la calibration. | `pyages/tracer/parent_daughter.py`; `pyages/convolution/multi_tracer.py`; `pyages/calibration/problem.py`; tests associés | Méthodes et reproductibilité | Une signature et des tests ne constituent pas une validation hydrogéologique universelle. |
| TRC-03 | capacité logicielle | Le catalogue courant contient des réponses idéales normalisées pour 81Kr et 36Cl. | YAML de `81Kr` et `36Cl_ideal`; `NOTICE-DATA.md`; `tests/tracer/test_distributed_tracer_contracts.py` | Description du logiciel | Ne pas les présenter comme des applications sur données réelles ni comme des résultats de la campagne 1.0.2. |

## Evidence added by the current implementation

- the data-backed tritium half-life is reused rather than duplicated as a
  Python default;
- an explicit half-life that disagrees with the source definition is rejected;
- the calibration signature contains the common input fingerprint, component,
  half-life, unit, name, and date interval;
- already constructed coupled tracers can enter `ConvolutionTracers` and
  `CalibrationProblem` without being reloaded as unrelated catalogue names;
- end-to-end tests check conservation after convolution and exercise a
  prepared calibration target using both coupled responses.
