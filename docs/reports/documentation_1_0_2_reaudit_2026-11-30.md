# Réaudit de la documentation PyAges 1.0.2 — 30 novembre 2026

## Conclusion

La documentation active décrit désormais une seule version courante :
**PyAges 1.0.2**. Cette identité couvre toutes les fonctionnalités présentes
dans la source, y compris celles qui avaient reçu des numéros intermédiaires
pendant le développement. Ces anciens numéros ne désignent ni une version à
installer, ni une version à citer, ni une ligne de documentation prise en
charge.

La documentation est cohérente et constructible en l'état. Deux opérations de
publication restent distinctes de cette correction éditoriale : sélectionner
le commit final exact de 1.0.2 et publier ce même artefact sur Git, Read the
Docs et PyPI.

## Périmètre vérifié

Le réaudit couvre les documents normatifs et les points d'entrée lus par les
utilisateurs et contributeurs :

- l'accueil du dépôt et l'accueil Sphinx ;
- le statut du projet, l'installation, le tutoriel et la citation ;
- le guide de compatibilité des configurations et le contrat d'API publique ;
- le changelog inclus dans Read the Docs ;
- les README des exemples directement concernés par la qualification
  multi-chaîne ;
- la version du paquet, `CITATION.cff`, les métadonnées de paquet et la
  configuration Read the Docs.

Les rapports historiques datés et les archives restent des traces de l'état
observé au moment de leur rédaction. Ils ne sont pas des instructions
normatives et ne sont pas réécrits rétroactivement. Leur index rappelle cette
distinction.

## Corrections appliquées

| Surface | Correction |
| --- | --- |
| Identité courante | Remplacement du statut « release candidate » par l'identité unique PyAges 1.0.2. |
| Anciennes étiquettes | Suppression des références actives aux numéros intermédiaires de développement et à une « prochaine version majeure ». |
| Changelog | Intégration des travaux auparavant classés « Unreleased » ou sous un jalon intermédiaire dans l'unique section 1.0.2. |
| Installation | Installation de 1.0.2 depuis le checkout courant ; le retard de disponibilité sur PyPI est décrit comme un état de publication, pas comme une autre version courante. |
| Citation | Citation du tag annoté 1.0.2 lorsqu'il correspond exactement à la source ; ajout obligatoire du commit pour un checkout 1.0.2 plus récent que ce tag. |
| Compatibilité YAML | Présentation de `schema_version: 2` comme schéma intermédiaire, sans l'associer à une version logicielle distincte. |
| API publique | Attribution directe des suppressions d'anciens alias à 1.0.2, sans référence à une future version majeure. |
| Exemples | Remplacement des mentions « development branch » et « Unreleased profile » par PyAges 1.0.2. |
| Vue d'ensemble scientifique | Remplacement de l'intégrale conceptuelle sur $[0,\infty)$ par l'opérateur réellement implémenté sur la fenêtre finie, écrit contre la mesure de probabilité du LPM. |
| Unités des objectifs | Correction de l'affirmation trop générale « tous les objectifs sont sans dimension » : L1 absolu garde l'unité de concentration et L2 absolu son carré. |
| Schéma de flux | Remplacement du schéma limité à Metropolis--Hastings par les trois voies 1.0.2 : inversion déterministe, Simplex/FUQ et MH mono- ou multi-chaîne. |
| Figures d'exemple | Ajout de trois figures scientifiques qualifiées avec légendes interprétatives, limites et SHA-256 de provenance. |
| Formulations résiduelles | Suppression de « development branch » dans Ploemeur et de « next-major development source » dans la référence des sorties. |
| Guide des exemples | Présentation par question hydrologique, données, résultat et limite ; explication physique ou pratique des paramètres Ploemeur et temporels. |
| Références externes | Ajout d'une bibliographie scientifique commentée et de citations contextuelles dans les pages LPM, modèle direct, inférence et études de cas. |
| Navigation publique | Renommage de « Site Studies » en « Field-site applications » ; retrait des rapports datés et notes exploratoires de la navigation Read the Docs ordinaire. |

Le champ `cff-version: 1.2.0` de `CITATION.cff` n'est pas une version de
PyAges : il identifie la version du format Citation File Format. La version du
logiciel reste portée par le champ séparé `version: "1.0.2"`.

## Vérifications exécutées

Les contrôles suivants réussissent sur le checkout audité :

```text
Tests documentaires/API/figures   : 65 réussis
Tests scientifiques ciblés        : 818 réussis
Construction Sphinx stricte       : 149 pages, 0 avertissement
Contrôle des liens Sphinx          : réussi
Recherche des anciennes versions  : aucune occurrence normative restante
Contrôle des espaces Git           : réussi
```

Commandes de référence :

```powershell
python -m pytest -q tests/test_documentation_contracts.py tests/test_public_api.py tests/test_project_metadata.py tests/scripts/article/test_publication_figures.py
python -m sphinx -E -a -W --keep-going -b html docs docs/_build/html
python -m sphinx -E -a --keep-going -b linkcheck docs docs/_build/linkcheck
git diff --check
```

Les URL explicitement ignorées par le contrôle de liens sont la liste ciblée
et commentée de `docs/conf.py` pour des éditeurs, DOI ou services qui bloquent
les robots. Aucun nouvel ignore global n'a été ajouté pendant ce réaudit.

## État des contenus

La couverture documentaire active est suffisante pour l'audit de 1.0.2 :

- le parcours d'installation et le premier calcul sont explicités ;
- les champs YAML, options CLI, sorties et manifestes sont référencés ;
- les conventions scientifiques, limites d'interprétation et validations sont
  séparées des simples exemples ;
- l'API et les contrats d'extension sont générés depuis la source ;
- les procédures de test, qualification, publication et citation sont
  présentes ;
- les rapports historiques sont séparés des pages normatives.

Aucun nouveau chantier de rédaction bloquant n'a été trouvé. Les opérations
restantes concernent l'identité de l'artefact publié, pas une lacune de contenu
Read the Docs.

## Évaluation de la structure et de la longueur

La structure est classique et adaptée à un code scientifique : tutoriels et
tâches d'abord, explications scientifiques ensuite, références détaillées,
API générée, guides de contribution, puis rapports datés séparés. La longueur
totale est supérieure à celle d'une bibliothèque Python ordinaire, mais elle
est justifiée par les contrats scientifiques qui doivent rester explicites :
équations, unités, préparation des données, conventions numériques, domaines,
priors, diagnostics, provenance et limites d'interprétation.

Le défaut observé n'était pas l'existence des pages détaillées, mais le coût
d'orientation. L'accueil propose désormais six parcours courts par objectif
(premier calcul, application, audit scientifique, extension/API, contribution,
preuves datées) et renvoie vers un schéma global. Les rapports historiques et
archives restent hors des parcours normatifs. Il n'est donc pas recommandé de
raccourcir les références scientifiques en supprimant des contrats ; il faut
maintenir cette lecture progressive.

## Audit mathématique approfondi

Les équations actives ont été confrontées à l'implémentation, aux fichiers
`params.yaml` et aux tests analytiques. La revue couvre :

| Domaine | Vérification |
| --- | --- |
| Modèle direct | Intégrale sur $[0,T_{max}]$ contre $dF_\theta$, absence de renormalisation de la masse ancienne, traitement exact des masses de Dirac et des mélanges. |
| Réponse des traceurs | Loi par morceaux production--décroissance, cas conservatif, demi-vie ou durée de vie moyenne mutuellement exclusives. |
| Convolution continue | Identités $w_i=F(b_i)-F(a_i)$, $q_i=M(b_i)-M(a_i)-a_iw_i$ et contribution affine $K(a_i)w_i+s_iq_i$ ; critère de raffinement et repli au milieu. |
| LPM exponentiels | Normalisation et moments de `exp`, `exp_shifted`, PEM fini, ainsi que la limite PEM vers l'exponentielle décalée. |
| LPM continus étendus | Bêta bornée, gamma, gamma généralisée, Weibull, uniforme, lognormale à moments physiques et Lomax explicitement tronquée. |
| Inverse gaussienne | $\lambda=M^3/S^2$, conversion SciPy `shape=(S/M)^2`, `scale=M^3/S^2`, décalage et moment partiel. |
| Modèles discrets et mélanges | Moyennes et variances des doubles Dirac, `mix_exp_shifted`, mélange binaire générique et identité de linéarité de la convolution. |
| Modèles shape-free | Transformation stick-breaking, densités uniformes par morceaux, mélange de Bernstein, normalisation et moyennes. |
| Objectifs | $\chi^2$, $\sqrt{\chi^2/n}$, L1, L2 carré, échelles absolue/relative/incertitude et unités associées. |
| MH et multi-chaîne | Cible logarithmique, rapport de Hastings de la proposition IG corrélée, règle exacte de rétention, covariance pilote intra-chaîne et facteur $2.38/\sqrt d$. |
| Diagnostics | R-hat scindé normalisé par rang, version repliée, ESS bulk/tail et MCSE, avec leurs limites d'interprétation. |

Deux contradictions documentaires ont été corrigées : la vue d'ensemble
écrivait une intégrale infinie de densité alors que le logiciel opère sur une
fenêtre finie et accepte des mesures discrètes ; la page normative déclarait à
tort tous les objectifs sans dimension. Aucune divergence supplémentaire n'a
été trouvée entre les formules détaillées et les implémentations testées.

## Politique des figures

Quatre visuels sont retenus parce qu'ils expliquent une relation difficile à
transmettre par le seul texte :

1. le flux scientifique complet, des entrées aux preuves et manifestes ;
2. la corrélation $\mu$--$t_0$ et l'identifiabilité supérieure du MTT dans un
   cas synthétique décalé-exponentiel ;
3. la comparaison des quatre fractions d'âge Holten avec Visser et al. (2013) ;
4. l'effet de l'étendue temporelle des observations à Ploemeur et le désaccord
   persistant entre traceurs à F11.

Les trois figures numériques sont des exports de campagnes qualifiées, pas des
reconstitutions depuis des valeurs arrondies. Le fichier
`docs/figures/example_figures_provenance.json` consigne campagne, générateur et
SHA-256 ; `scripts/maintenance/sync_documentation_figures.py` refuse une source
ou une copie dont l'empreinte diffère. Chaque légende sépare observation,
réponse latente, intervalle crédible, convergence, identifiabilité et adéquation
du modèle afin d'éviter une interprétation plus forte que l'expérience.

## Opérations restantes avant publication publique

1. **Choisir le commit final 1.0.2.** Au moment du réaudit, le tag annoté
   `1.0.2` précède de six commits la branche auditée, à quoi s'ajoutent les
   corrections documentaires de ce réaudit. Le tag public et les artefacts
   doivent identifier le même contenu final. Cette opération relève de la
   procédure de release et ne doit pas être improvisée pendant un audit de
   texte.
2. **Publier exactement cette révision sur Read the Docs.** La construction
   locale prouve que les sources sont valides, mais ne modifie pas le site
   public. Les alias publics `latest` et `stable` devront être vérifiés après
   la construction distante.
3. **Publier la distribution 1.0.2 sur PyPI.** Tant que cette étape n'est pas
   faite, `pip install pyages` peut encore sélectionner 1.0.1. La documentation
   distingue désormais clairement ce retard d'index de l'identité de la source.
4. **Vérifier l'identité après publication.** Le paquet installé, la CLI, le
   manifeste de résultat, `CITATION.cff`, le tag Git et l'en-tête Read the Docs
   doivent tous afficher 1.0.2 pour les mêmes octets publiés.

## Critère de clôture

Le chantier documentaire 1.0.2 peut être considéré clos lorsque le commit
final est propre, que la construction distante sans avertissement correspond à
ce commit, que les alias Read the Docs ouvrent cette documentation, et que la
roue PyPI issue du même tag affiche `pyages --version` égal à `1.0.2`.
