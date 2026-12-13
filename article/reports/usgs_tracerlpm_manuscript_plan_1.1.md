# Plan resserré d’intégration de l’évaluation USGS–TracerLPM

## Statut

- Plan éditorial accompagné d’un brouillon actualisé dans
  `article/reports/usgs_section_4_3_draft_1.1.md`.
- Résultats stabilisés : analyse déterministe consolidée de 900 cas et analyse
  MCMC consolidée des 705 cas standard-replay.
- Résultat MCMC principal : 470/705 qualifiés par MH ordinaire, puis 642/705
  après rescue tempered au budget commun. Premier résultat secondaire :
  663/705 après prolongations ciblées de 22 cas non résolus. La récupération
  diagnostique ultérieure qualifie 27 des 42 cas restants et porte le bilan
  consolidé à 690/705.
- Objectif éditorial : concentrer l’ajout dans la section 4.3, avec une seule figure principale et une documentation exhaustive hors du corps de l’article.

## 1. Décision éditoriale révisée

### Tout regrouper dans la section 4.3

Créer une section autonome :

**4.3 — Large-scale validation against published USGS–TracerLPM interpretations**

Cette section contiendra successivement :

1. le corpus retenu et la raison scientifique de ne pas inclure les autres cas ;
2. le contrat numérique et les métriques ;
3. un premier mouvement de validation déterministe ;
4. un second mouvement sur les contraintes et l’identifiabilité révélées par le MCMC ;
5. un renvoi des cas difficiles et des détails exhaustifs à l’Appendix H.

Il n’est donc plus proposé d’ajouter une sous-section séparée dans les Methods. La section 4.3 commencera par un court bloc méthodologique autoportant, puis donnera immédiatement les résultats.

Cette solution est défendable parce que :

- l’étude USGS constitue un ajout de validation spécifique demandé par le reviewer ;
- son protocole dépend directement de la structure particulière de l’archive TracerLPM ;
- la méthode peut être résumée en quelques phrases dans 4.3 ;
- les détails reproductibles seront déplacés dans une annexe et dans Read the Docs.

### Ne pas modifier immédiatement l’Abstract et la Conclusion

Pour garder l’article compact, ne pas prévoir d’ajout autonome dans l’Abstract
ou la Conclusion à ce stade. Une mention très courte pourra être décidée après
l’arbitrage final sur l’importance de cette validation et sur le statut des
prolongations ciblées.

## 2. Présenter un corpus unique de 900 cas

Le résultat principal est :

> 900 cas individuels évaluables ont été rejoués et optimisés sous un contrat numérique cohérent avec leur référence publiée.

Les autres cas ne sont pas retenus à ce stade parce qu’ils ne définissent pas une cible individuelle suffisamment reconstruisible : certaines références agrègent plusieurs réalisations sans publier leurs poids ou leurs valeurs internes, tandis que d’autres champs d’archive ne permettent pas de reconstituer une fonction objectif auto-cohérente. Cette exclusion intervient avant l’optimisation et ne dépend donc pas de la qualité des résultats PyAges. Le détail des catégories et des cas est donné dans l’Appendix H.

Aucune partition issue de l’ordre de réalisation de l’audit ne doit apparaître dans l’article, la figure ou l’annexe scientifique. Les conventions numériques effectivement utilisées restent enregistrées cas par cas dans les artefacts de reproductibilité, sans définir de sous-populations de résultats.

## 3. Structure compacte de la section 4.3

La section peut être organisée en cinq paragraphes courts articulés en deux mouvements, sans sous-sous-sections.

### Paragraphe 1 — corpus qualifiable, exclusions et statut de la référence

Éléments à couvrir :

- après un contrôle d’éligibilité documenté dans l’Appendix H, 900 cas individuels disposent d’une cible rejouable ;
- interprétations TracerLPM utilisées comme références publiées et non comme mesures indépendantes de l’âge ;
- cas non retenus faute de cible individuelle unique ou de fonction objectif d’archive auto-cohérente ;
- exclusion définie avant l’optimisation, sans sélection sur la performance de PyAges ;
- inventaire et motifs détaillés renvoyés intégralement à l’annexe.

### Paragraphe 2 — protocole et contrat numérique

Éléments à couvrir :

- calcul aux paramètres publiés ;
- optimisation multi-départ avec objectifs L1 et χ² ;
- distance paramétrique normalisée par l’étendue des bornes ;
- comparaison des concentrations en σ et avec des écarts relatifs ;
- emploi d’un mode de compatibilité explicite lorsque les conventions historiques TracerLPM sont nécessaires.

Le détail `left_cell`, `extend_oldest`, UZ physique et grille `DM_VB` n’a pas à être développé dans le corps du texte. Il suffit d’indiquer que ces conventions ont été identifiées, rendues explicites et appliquées sans modifier les paramètres publiés.

### Mouvement 1 — validation déterministe

### Paragraphe 3 — forward, paramètres et concentrations

Présenter les résultats de la qualification la plus large à la plus stricte :

- **qualification du forward** : 900/900 cas sous 0,25 σ RMS au point publié ;
- **concordance paramétrique large** : 831/900 avec les deux minima à moins de 5 % des plages du point publié ;
- **concordance paramétrique stricte** : 741/900 avec les deux minima à moins de 1 %.

Le contrôle multicritère plus strict, satisfait sans avertissement dans 896/900 cas, est renvoyé à l’Appendix H pour ne pas multiplier les seuils dans le texte principal.

La stabilité vis-à-vis de l’objectif constitue un axe transversal, et non un quatrième niveau emboîté :

- 782/900 ont des minima L1 et χ² mutuellement distants de moins de 1 % ;
- 118/900 présentent une dépendance à l’objectif supérieure à 1 %.

Compléter avec la stabilité des concentrations :

- 827/900 cas proches au minimum L1 ;
- 863/900 cas proches au minimum χ² ;
- quadrants paramètres–concentrations : 803 en accord global, 24 en non-unicité probable, 45 en sensibilité élevée et 28 en divergence substantielle.

Les 69 cas qui ne satisfont pas la concordance paramétrique large sont retirés de la narration générale et analysés comme un ensemble difficile dans l’Appendix H : déplacements par paramètre, LPM, traceurs, dépendance à l’objectif et stabilité des concentrations.

Employer **concordance avec les paramètres publiés**, et non **récupération des paramètres**, car la vérité physique n’est pas connue pour ces données de terrain.

### Mouvement 2 — apport du MCMC à la compréhension des contraintes

### Paragraphe 4 — qualification numérique et apport du tempering

Présenter les trois étapes sans les confondre :

- MH ordinaire : 470/705 qualifiés (66,7 %) ;
- rescue par tempering au budget commun : 170/233 cas scientifiques et les deux
  contrôles positifs récupérés parmi les 235 échecs MH, soit 642/705 qualifiés
  (91,1 %) ;
- prolongations ciblées, sélectionnées après diagnostic : 21/22 récupérés,
  soit un premier bilan étendu de 663/705 (94,0 %) ;
- récupération diagnostique des 42 cas restants : 27 qualifications
  supplémentaires, soit un bilan consolidé de 690/705 (97,9 %).

Le bilan dimensionnel final est 464/464 en dimension 1, 211/223 en dimension 2
et 15/18 en dimension 3. Les 15 cas encore non qualifiés sont tous
multidimensionnels.

Expliquer ensuite que l’optimisation localise des minima mais ne mesure pas à
elle seule ce que les données contraignent. Le MCMC permet d’examiner :

- la largeur des intervalles postérieurs relativement aux bornes ou au domaine a priori ;
- la contraction entre domaine a priori et domaine postérieur ;
- les corrélations entre paramètres et les directions d’équifinalité ;
- les contacts avec les bornes ;
- la présence éventuelle de plusieurs régions postérieures ;
- la contrainte sur les quantités dérivées, notamment les âges moyens ou temps de transit, comparée à celle sur les paramètres élémentaires.

Seuls les postérieurs satisfaisant les critères diagnostiques prédéfinis peuvent
être interprétés quantitativement. Les cas non qualifiés doivent rester
comptabilisés. Le texte doit préciser que les protocoles MH et tempered n’ont
pas le même coût, et que les 22 prolongations ont été sélectionnées après
inspection : ni 642/705, ni 663/705, ni 690/705 ne constitue une comparaison
d’efficacité à coût égal.

### Paragraphe 5 — séparer optimum, géométrie et précision Monte-Carlo

Organiser le résultat autour de trois verdicts distincts :

1. **optimisation** : une bonne vallée et un bon minimum ont-ils été trouvés ?
2. **géométrie / identifiabilité** : le posterior est-il étroit, large, corrélé,
   au contact d’une borne ou réparti entre plusieurs branches ?
3. **précision Monte-Carlo** : les chaînes fournissent-elles assez de tirages
   effectivement indépendants pour décrire le centre et les queues ?

Sur les neuf surfaces objectives 2D reconstruites, le meilleur des deux minima
directs a un objectif relatif L1 exact inférieur au meilleur tirage tempered
dans 9/9 cas. Le MCMC ne doit donc pas être présenté comme un optimiseur
supplémentaire, mais comme une analyse de l’incertitude et de la géométrie après
localisation du minimum. Les longues vallées expliquent qu’un cas puisse avoir
trouvé la bonne solution tout en restant insuffisant en ESS.

Message final de la section : le premier mouvement qualifie la reproductibilité
et la concordance des solutions ; le second sépare la contrainte scientifique
de la capacité numérique à échantillonner une région compatible.

## 4. Une seule figure dans la section 4.3

### Figure proposée — synthèse de la validation USGS–TracerLPM

Une figure en deux panneaux suffit.

#### Panneau A — validation déterministe

Nuage ou matrice montrant simultanément :

- proximité paramétrique ;
- proximité des concentrations ;
- limites à 5 % pour les paramètres et au seuil multicritère pour les concentrations ;
- effectifs des quatre quadrants 803/24/45/28.

Si un nuage de points reste lisible, distinguer les 69 cas hors concordance large et colorer les cas selon l’accord ou le désaccord L1–χ². Sinon, conserver la matrice des quatre quadrants et renvoyer les 69 cas à l’annexe.

#### Panneau B — qualification MCMC et complexité

Représenter par dimension la transition :

- qualifié par MH ordinaire ;
- récupéré au budget tempered commun ;
- récupéré par prolongation ciblée ;
- encore non qualifié.

Les effectifs finaux sont 464/464, 211/223 et 15/18 pour les dimensions 1, 2
et 3. Les informations de contrainte doivent rester complémentaires :

- la largeur postérieure normalisée par l’étendue a priori ou les bornes ;
- la contraction postérieure par paramètre ou quantité dérivée ;
- les contacts avec les bornes et les corrélations fortes ;
- la couverture des cas qualifiés et non qualifiés.

Le panneau ne doit pas réduire l’identifiabilité à la seule convergence des
chaînes : une chaîne convergée peut décrire un posterior large ou fortement
corrélé. Une carte d’identifiabilité détaillée peut rester en annexe ; le corps
de l’article doit rendre immédiatement visible le gain numérique et les 15 cas
multidimensionnels encore non qualifiés.

### Pas de tableau principal supplémentaire

Les chiffres exacts peuvent être donnés dans les cinq paragraphes. Un tableau supplémentaire risquerait de répéter la figure et d’alourdir la section.

## 5. Rôle réduit de la Discussion

### Ce qui reste dans 4.3

La portée immédiate des résultats directs reste dans la section 4.3 :

- accord du forward ;
- concordance paramétrique ;
- équifinalité déterministe ;
- dépendance à l’objectif ;
- contraintes et identifiabilité révélées par le MCMC ;
- caractère historique du mode de compatibilité.

Il n’est pas nécessaire de reprendre tous ces éléments dans une longue nouvelle partie de Discussion.

### Ce que la Discussion doit apporter

Le MCMC étant maintenant un résultat propre de 4.3, la Discussion ne doit pas
le redécrire. Elle peut se limiter à un bref paragraphe transversal : l’accord
déterministe entre logiciels ne garantit ni l’identification séparée de tous
les paramètres ni l’efficacité d’un protocole MCMC donné. Le tempering réduit
fortement les échecs numériques, mais les comparaisons de protocoles à budgets
différents ne démontrent pas un gain causal à coût égal.

## 6. Annexe supplémentaire proposée

Créer une annexe dédiée, par exemple :

**Appendix H — USGS–TracerLPM validation protocol and case-level results**

### H1 — source, sélection et exclusions

- provenance des données ;
- regroupement 1 282 lignes → 1 279 cas ;
- 141 exclusions et motifs ;
- constitution de l’inventaire intermédiaire de 1 138 cas ;
- contrôle d’éligibilité préalable : exclusion de 202 références composites et de 36 cibles non auto-cohérentes ;
- constitution du corpus analytique final de 900 cas.

### H2 — contrat numérique et compatibilité historique

- convention standard PyAges ;
- chroniques par cellules et bord ancien ;
- valeur physique d’UZ ;
- conventions numériques `DM_VB` ;
- protection contre les propositions numériques invalides ;
- justification du maintien du backend continu comme défaut.

### H3 — objectifs, optimisations et métriques

- définitions exactes de L1 et χ² ;
- multi-départ et algorithmes ;
- bornes et distances paramétriques ;
- critères concentrations/σ/écarts relatifs ;
- définition des quadrants et des classes A–G.

### H4 — résultats détaillés

- statistiques par LPM et présence de traceur ;
- contrôle multicritère strict du forward et détail des quatre avertissements ;
- classes A–G ;
- cas emblématiques ;
- liste des 69 déplacements supérieurs à 5 % ;
- liste des 118 cas dépendants de l’objectif.

### H5 — temps de calcul

- temps par simulation et par algorithme ;
- temps mur et temps CPU ;
- coût du forward, des optimisations et du post-traitement ;
- réutilisation des résultats existants.

### H6 — MCMC

- protocole ;
- diagnostics ;
- cas qualifiés et non qualifiés ;
- comparaison des minima directs aux régions postérieures ;
- temps par chaîne et par phase.

## 7. Ajout Read the Docs proposé

### Page nouvelle

Créer :

`docs/reference/usgs-tracerlpm-field-validation.md`

La page serait reliée depuis :

- `docs/reference/index.md` ;
- `docs/reference/article-simulations.md` ;
- `docs/science/validation.md`.

### Fonction de cette page

La documentation ne doit pas recopier le texte de l’article. Elle doit fournir le contrat reproductible complet :

1. provenance et sélection ;
2. distinction entre benchmark synthétique et campagne de terrain USGS ;
3. paramètres, traceurs, LPM et conventions UZ ;
4. modes de convolution standard et historique ;
5. objectifs et métriques ;
6. protocole direct et MCMC ;
7. limites d’interprétation ;
8. liens vers les rapports, manifestes, figures et fichiers de résultats.

### Documentation complète des cas

Ne pas générer 900 longues pages HTML. Préférer :

- une page méthodologique stable dans Read the Docs ;
- un inventaire téléchargeable par cas (`CSV` ou `Parquet`) ;
- une table de recherche légère avec identifiant, LPM, traceurs, classe et priorité ;
- des fiches détaillées uniquement pour les cas emblématiques ;
- les sorties complètes et leurs checksums dans l’archive scientifique versionnée.

Cette organisation sépare clairement :

- l’argument scientifique synthétique de l’article ;
- les détails méthodologiques de la documentation ;
- les données exhaustives de l’archive reproductible.

## 8. Matrice des affirmations

| affirmation | traitement dans l’article | réserve |
|---|---|---|
| Les 900 forwards individuels évaluables sont reproduits | résultat central de 4.3 | préciser qu’un contrat historique explicite a été nécessaire pour certains cas |
| Les paramètres publiés sont généralement proches des minima directs | résultat central de 4.3 | paramètres publiés = référence, pas vérité |
| Le corpus doit être découpé selon l’ordre de réalisation de l’audit | ne pas utiliser | la provenance numérique est enregistrée cas par cas |
| Les paramètres sont uniques | ne pas affirmer | Q2 et MCMC nécessaires pour l’équifinalité |
| L1 ou χ² est globalement supérieur | ne pas affirmer | objectifs différents et 118 cas sensibles |
| Les cas exclus par le contrôle d’éligibilité sont des échecs de PyAges | ne pas mentionner dans 4.3 ; documenter dans H1 | cible individuelle absente ou incohérente |
| L’étude valide les âges USGS | ne pas affirmer | aucune vérité indépendante |
| Le mode legacy doit devenir le défaut | ne pas affirmer | outil explicite de reproductibilité historique |
| Le MCMC montre ce que les données contraignent réellement | second mouvement de 4.3 | interpréter quantitativement seulement les postérieurs qualifiés et conserver les non-qualifications |

## 9. Ordre de travail avant rédaction

1. conserver l’analyse déterministe des 900 cas comme référence unique ;
2. préparer la structure et les tableaux de l’Appendix H ;
3. conserver 642/705 comme endpoint tempered commun, 663/705 comme premier
   bilan après prolongations ciblées et 690/705 comme bilan consolidé après la
   récupération diagnostique des 42 cas restants ;
4. finaliser la métrique de contraction et la classification d’identifiabilité ;
5. concevoir la figure déterministe/MCMC à deux panneaux ;
6. créer la page Read the Docs et les liens vers l’inventaire machine-readable ;
7. intégrer le brouillon actualisé de la section 4.3 ;
8. synchroniser en dernier l’Abstract, la Discussion, la Conclusion et la
   réponse au reviewer.

## 10. Volume éditorial cible

- section 4.3 complète, méthode et MCMC inclus : 500–650 mots ;
- une figure principale à deux panneaux ;
- aucun tableau principal supplémentaire, sauf exigence éditoriale ;
- implication en Discussion : 80–120 mots ;
- Appendix H : protocole et résultats détaillés ;
- Read the Docs et archive : documentation exhaustive et inventaire par cas.
