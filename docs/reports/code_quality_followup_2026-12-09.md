:orphan:

# Suivi de l'audit de qualité logicielle — 9 décembre 2026

## Portée et règle de publication

Ce rapport distingue le paquet installable `pyages` des scripts de recherche,
des exemples, des études de site et des outils de validation. Ces surfaces
n'ont ni la même fréquence d'exécution ni le même niveau de stabilité. Un
pourcentage unique sur l'ensemble du dépôt masquerait cette différence.

Les mesures initiales ont été réalisées sur l'arbre de travail dérivé du commit
`408aa747`. L'arbre contenait déjà des travaux de campagne non commités. Les
valeurs destinées à un article doivent donc être recalculées sur le tag ou
l'archive DOI effectivement publiée.

## État quantitatif audité avant corrections

| Indicateur | Résultat | Interprétation |
|---|---:|---|
| Instructions du paquet couvertes | 13 163 / 14 612, soit **90,08 %** | Couverture de lignes exécutables du paquet public |
| Branches du paquet couvertes | 3 315 / 4 396, soit **75,41 %** | Sensibilité aux chemins conditionnels, plus exigeante que la couverture de lignes |
| Couverture combinée | 16 478 / 19 008, soit **86,69 %** | Indicateur appliqué par `coverage.py` au seuil CI de 85 % |
| Exécution intégrale observée | 2 338 succès, 33 exclusions, 0 échec | Les exclusions correspondaient aux cas scientifiques extensifs, aux archives canoniques absentes et aux liens symboliques indisponibles sous Windows |
| Validation croisée TracerLPM | 74 / 74 succès | Vérification Python de la couche de comparaison interlogicielle |
| Analyse statique | Ruff, Pyright, architecture et docstrings : succès | Style, erreurs typées, dépendances architecturales et documentation d'API |
| Dépendances Python | `pip check` et `pip-audit` : succès | Cohérence de l'environnement et aucune vulnérabilité connue à la date de l'audit |

La couverture ne constitue pas à elle seule une validation scientifique. Elle
est complétée par des identités analytiques, des tests golden revus, des cas
synthétiques à vérité connue, des qualifications multi-chaînes et la
comparaison TracerLPM.

## Corrections appliquées

1. Le seuil local de `python run_tests.py coverage` est passé de 75 % à
   **85 %**, identique au seuil CI et à la documentation.
2. L'inventaire généré recense maintenant **2 414 cas standard**, **18 cas
   extensifs**, **2 432 cas cœur**, **74 cas TracerLPM** et **2 506 cas pytest
   documentés** au total.
3. Le nouveau mode `python run_tests.py repository-coverage` mesure séparément
   `pyages`, `scripts`, `sites`, `examples` et `validation`, sans seuil bloquant,
   et produit `repository-coverage.xml`.
4. Le rapport de campagne USGS du 8 décembre a été rattaché au `toctree`, ce
   qui supprime l'avertissement de documentation stricte identifié par l'audit.
5. Le répertoire local `.codex-work/` est ignoré par Git et par les contrôles
   globaux, afin que les outils portables et artefacts locaux ne contaminent
   pas Ruff ou l'audit de licences.
6. La validation de covariance, auparavant répétée dans trois propositions MH,
   est centralisée dans une fonction unique. Le module passe de 216 à 202
   instructions mesurées sans modifier les équations ou le protocole de tirage.
7. Des tests de branches couvrent désormais les covariances invalides, les
   dimensions, les coordonnées transformées, les mélanges multi-échelles, les
   pas composante par composante, les dépendances CLI et les diagnostics LPM et
   traceurs.

Les mesures ciblées fraîches atteignent **97 %** pour
`calibration/methods/mh/proposals.py` et **87 %** pour
`cli/commands/check.py`. Elles servent à vérifier les corrections locales ; la
valeur globale finale doit venir d'une nouvelle exécution complète du mode
`coverage`.

## Indicateurs classiques à publier

Pour un article, le tableau minimal recommandé contient :

| Famille | Indicateur publiable | Précaution |
|---|---|---|
| Tests | Nombre de cas, succès, exclusions et catégories de tests | Le nombre de tests ne mesure pas leur pertinence scientifique |
| Couverture | Instructions, branches et seuil bloquant | Toujours préciser la surface mesurée et la version du code |
| Analyse statique | Ruff et Pyright, avec nombre d'erreurs | Un succès statique ne prouve pas la justesse numérique |
| Complexité | Complexité cyclomatique maximale autorisée (10) et dette suivie dans les scripts | Ne pas transformer la moyenne de complexité en score scientifique |
| Documentation | Construction Sphinx stricte et contrôle des docstrings publiques | Distinguer documentation utilisateur et rapports d'audit |
| Reproductibilité | Graines, manifests, checksums, environnements contraints et commandes de reproduction | Publier l'identifiant immuable de l'archive |
| Sécurité et dépendances | `pip check`, `pip-audit` et date du scan | Les bases de vulnérabilités évoluent après publication |
| Validation scientifique | Identités analytiques, goldens, vérité connue et comparaison interlogicielle | Présenter ces preuves séparément de la couverture logicielle |

Il est déconseillé de publier un « score de qualité » composite : son poids est
arbitraire et il rend moins visibles les limites de chaque preuve.

## Paragraphe proposé pour l'article

À actualiser avec les résultats du tag publié :

> Software quality was assessed through complementary automated and scientific
> qualification layers. The installable Python package was checked with 2,414
> standard pytest cases, 18 opt-in extensive cases, and 74 cross-software
> TracerLPM validation cases. Statement and branch coverage were measured
> separately, with an enforced combined threshold of 85%. Ruff linting, Pyright
> static type analysis, strict Sphinx documentation builds, dependency
> consistency checks, and vulnerability scanning completed the software
> quality gates. Numerical correctness was evaluated independently through
> analytical identities, reviewed golden results, known-truth synthetic
> recovery experiments, multi-chain diagnostics, and cross-software
> comparisons. All reported metrics refer to the archived release identified
> by its version and persistent identifier.

Le pourcentage final de couverture de la version publiée doit être inséré dans
ce paragraphe après exécution de :

```bash
python run_tests.py coverage
python run_tests.py repository-coverage
python -m scripts.maintenance.check_dev full
```
