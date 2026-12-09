# Audit des marqueurs stylistiques — révision PyAges r093

## Portée

Cet audit est stylistique. Il ne prétend pas attribuer un texte à un auteur
humain ou à une IA : les détecteurs automatiques ne sont pas suffisamment
fiables pour cela. L’objectif est de rendre la voix scientifique plus directe,
plus spécifique et moins répétitive, tout en conservant les résultats, les
nuances et la convention de suivi des modifications demandée par les
reviewers.

## Marqueurs repérés

1. **Ouvertures métadiscursives répétées.** Des formules comme “Together, these
   results show”, “The revised manuscript now”, “Overall”, ou “Thus” annoncent
   parfois une conclusion que la phrase suivante suffit déjà à établir.
2. **Structures trop symétriques.** Les séries de trois ou quatre termes
   abstraits (“reproducibility, identifiability, uncertainty, and…”), répétées
   dans plusieurs sections, donnent une cadence uniforme.
3. **Contrastes formulaires.** L’enchaînement fréquent de “whereas”,
   “nevertheless” et “therefore” peut paraître mécanique lorsqu’il remplace un
   lien causal précis.
4. **Caveats dupliqués.** Les mêmes réserves sur la qualification numérique,
   l’identifiabilité et la portée des comparaisons apparaissaient dans le
   résumé, les résultats, la discussion, la conclusion et la réponse aux
   reviewers.
5. **Accumulation de chiffres.** Plusieurs paragraphes combinaient taux,
   décomptes, quantiles, corrélations et seuils ; l’idée scientifique devenait
   moins visible que l’inventaire numérique.
6. **Nominalisations.** Des expressions telles que “diagnostic-guided
   recovery”, “numerical qualification” ou “posterior characterization” sont
   utiles comme termes techniques, mais deviennent opaques lorsqu’elles se
   multiplient dans une même phrase.
7. **Cadence trop régulière.** Beaucoup de paragraphes suivaient le même schéma
   : résultat détaillé, contraste, réserve, phrase générale de synthèse.

## Corrections déjà intégrées

- La section 3.3 a été raccourcie et recentrée sur le compromis entre
  paramètres et sur les quantités dérivées réellement contraintes.
- Les mentions du test de Holm et des valeurs de *p* ont été supprimées au
  profit des décomptes et médianes directement interprétables.
- Le résultat USGS est résumé par la progression 470, 642, puis 705/705, avec
  le détail dimensionnel seulement à l’endroit où il est utile.
- L’Appendix A3 emploie une description concrète des densités proches d’une
  frontière du support, au lieu de “non-zero moving boundaries”.
- La figure 3 combine les distributions marginales dans un seul panneau et la
  figure 2 rend la superposition Adaptive–PyAges visible.
- Les conclusions répétées sur l’unimodalité et plusieurs listes de chiffres
  ont été retirées ou condensées.

## Recommandations pour la dernière lecture humaine

1. Donner une seule fonction à chaque paragraphe : résultat, interprétation ou
   limite, plutôt que les trois à la fois.
2. Préférer un sujet concret et un verbe actif. Par exemple, remplacer “The
   numerical qualification demonstrates…” par “All but one inversion met…”.
3. Conserver chaque réserve à l’endroit où elle est démontrée, puis y renvoyer
   brièvement ailleurs au lieu de la reformuler.
4. Limiter le corps du texte à deux ou trois valeurs importantes par
   paragraphe ; laisser les valeurs par cas aux tableaux et à l’archive.
5. Varier la longueur des phrases et accepter une phrase courte après un
   passage technique dense.
6. Remplacer les transitions génériques par le mécanisme précis : “because the
   grid did not follow the moving boundary” est plus informatif que “therefore
   performance decreased”.
7. Garder les détails propres au terrain, au traceur ou à la distribution : ils
   donnent au texte une voix scientifique spécifique.
8. Faire une dernière lecture à voix haute par un auteur, en supprimant toute
   phrase qui reformule seulement la précédente.

## Exemples de resserrement

**Avant :** “Together, these results demonstrate that the proposed numerical
framework provides a robust and flexible approach for a wide range of
applications.”

**Après :** “The prepared grid remained accurate for all tested smooth cases
and avoided parameter-dependent refinement in the shifted cases.”

**Avant :** “The progressive recovery strategy substantially improved the
overall numerical qualification rate.”

**Après :** “Ordinary MH qualified 470 cases; common tempering qualified 642,
and targeted extensions raised the total to all 705 cases.”

**Avant :** “These exploratory contrasts suggest that temporal complementarity
among tracers is more important than their number alone.”

**Après :** “Tracer combinations with complementary input histories produced
narrower posteriors than some larger but temporally redundant combinations.”

## Priorité finale

Le principal gain restant viendra d’une lecture d’auteur qui retire les
phrases de synthèse génériques et conserve les formulations liées à un résultat
précis. Il ne faut pas uniformiser davantage le texte : une légère variation de
ton entre méthodes, résultats et discussion rendra la voix plus naturelle et
plus facile à suivre.
