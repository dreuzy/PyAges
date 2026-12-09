# Couche de reproductibilité du manuscrit PyAges

> **Identité courante.** Le profil complet est désormais `publication-1.1`.
> Avec le paquet `1.1.0rc2` non encore tagué, il doit être exécuté sous
> l'identité `pretag-candidate`. Le profil `core-1.0.2` reste enregistré comme
> contrat historique et ses manifestes ne doivent pas être réécrits.
> Le tag annoté `1.1.0rc1` identifie le candidat précédent et reste immuable.

Ce répertoire est une couche d'accès aux calculs du manuscrit. Il ne contient
ni copie du code scientifique de `pyages`, ni copie des données distribuées de
`data_core`, ni lien symbolique. Les résultats historiques restent à leur
emplacement canonique sous `results/` et sont décrits par les manifestes de cas.

Les preuves éditoriales sont regroupées sous `article/audit/`. Les instantanés
qui ne décrivent plus l'état courant sont datés sous `article/archive/` ; ils
restent versionnés pour la provenance mais ne constituent pas des instructions
actives.

Le processus éditorial actif après clôture de la discussion EGUsphere est
décrit dans
[`reports/final_response_submission_process_1.1.md`](reports/final_response_submission_process_1.1.md).
Il sépare la publication et la finalisation des author comments, attendues au
plus tard le 5 janvier 2027, de la soumission révisée qui ne sera ouverte que
par une invitation ultérieure de Copernicus.

Pour préparer ou reprendre le candidat 1.1 sur plusieurs ordinateurs, utiliser
le lanceur global et un dossier extérieur au dépôt :

```powershell
$env:PYTHONNOUSERSITE = "1"
python -m scripts.article.reproduce_article preflight --output <campaign-dir> --profile publication-1.1 --identity pretag-candidate --tracerlpm-config <tracerlpm-config> --dream-archive <dream-archive>
python -m scripts.article.reproduce_article run --output <campaign-dir> --profile publication-1.1 --identity pretag-candidate --tracerlpm-config <tracerlpm-config> --dream-archive <dream-archive> --workers 6
python -m scripts.article.reproduce_article validate --output <campaign-dir> --profile publication-1.1 --identity pretag-candidate
```

Le profil complet est conditionnellement portable, pas autonome : l'ordinateur
de reprise doit être sous Windows avec Excel desktop 64 bits, Solver et .NET 8,
et recevoir séparément le classeur quatre-traceurs qualifié, le XLL TracerLPM
et l'archive DREAM. Depuis la racine du dépôt, le classeur et le XLL sont placés
sous `external/tracerlpm/`, répertoire ignoré par Git ; aucune installation
manuelle du XLL dans Excel n'est nécessaire, car le runner le charge depuis
`xll_path`. Copier
`validation/tracerlpm/config/runner-config.article.example.yaml` vers un fichier
`*.local.yaml`, conserver les chemins relatifs proposés, puis fournir ce fichier
avec `--tracerlpm-config`. Le préflight contrôle les empreintes du classeur, du
XLL et de l'archive DREAM avant tout calcul long. Tant que
`article/external_evidence.yaml` reste à `pending-final-archive`, le profil
`publication-1.1` complet doit échouer au préflight ; les sous-ensembles qui ne
sélectionnent pas `dream_validate` restent exécutables.

Ce parcours est la référence pour une nouvelle archive GMD. Il ne dépend pas
des anciens dossiers `results/HYP-26-0172`; ceux-ci ne servent, le cas échéant,
qu'à une comparaison historique distincte.

`pretag-candidate` permet les transferts et essais avant tag, mais reste marqué
non publiable. Après création du tag annoté exact `1.1.0rc2`, reconstruire avec
`release-candidate`. L'identité `final-release` est réservée à la version
`1.1.0`, à son tag annoté et au bundle Zenodo doté d'un DOI réservé.
`--allow-dirty` et `--allow-untagged` restent réservés aux contrôles de
développement et ne doivent jamais être utilisés pour le dépôt final.
Le préflight exige également `PYTHONNOUSERSITE=1` afin qu'aucun paquet Python
installé au niveau utilisateur ne puisse masquer l'environnement qualifié.

Le protocole détaillé 1.1, les quatre contrats USGS, la preuve DREAM externe et
la structure modulaire des archives sont décrits dans
[`REPRODUCTION_1_1.md`](REPRODUCTION_1_1.md).

| Manuscript section | Case | Main output | Reproduce |
| --- | --- | --- | --- |
| Section 3 / Supplement S1 | `s3_forward_verification` | Supplement S1 | `python -m scripts.article.run_case run s3_forward_verification` |
| Section 3.1 / Supplement S2 | `s3_1_tracerlpm` | Table 3, Supplement S2 | `python -m scripts.article.run_case run s3_1_tracerlpm` |
| Section 3.2 | `s3_2_shifted_exponential` | Figure 2, Table 4 | `python -m scripts.article.run_case run s3_2_shifted_exponential` |
| Section 4.1 | `s4_1_holten` | Figure 3 | `python -m scripts.article.run_case run s4_1_holten` |
| Section 4.2 | `s4_2_ploemeur` | Figure 4 | `python -m scripts.article.run_case run s4_2_ploemeur` |
| Robustness | `holten_prior_dirichlet1` | Prior-sensitivity figure and tables | `python -m scripts.article.run_case run holten_prior_dirichlet1` |

## Interface commune

Depuis la racine du dépôt :

```powershell
python -m scripts.article.run_case list
python -m scripts.article.run_case check s3_2_shifted_exponential
python -m scripts.article.run_case postprocess s3_2_shifted_exponential
python -m scripts.article.run_case run s3_2_shifted_exponential
```

Pour redessiner uniquement les figures après une campagne externe terminée,
sans appeler ni prolonger un sampler :

```powershell
python -m scripts.article.postprocess_existing s3_2_shifted_exponential --campaign-root C:\pyages-runs\article-1.0.2
python -m scripts.article.postprocess_existing s4_1_holten --campaign-root C:\pyages-runs\article-1.0.2
python -m scripts.article.postprocess_existing s4_2_ploemeur --campaign-root C:\pyages-runs\article-1.0.2
```

L'option `--output` accepte aussi directement le dossier existant d'un cas.
Pour la sensibilité au prior, fournir en plus `--canonical-holten` si la
campagne Holten canonique se trouve hors de l'arborescence historique.

`check` ne lance aucun code scientifique. `postprocess` exige que les chaînes
ou sorties brutes existent déjà et refuse de les créer ou de les prolonger.
`run` est la seule action autorisée à lancer un calcul complet et affiche un
avertissement de durée avant exécution. Les campagnes individuelles sont
écrites par défaut sous le dossier externe `pyages-article-results` voisin du
dépôt (modifiable par `PYAGES_ARTICLE_RESULTS_DIR`) afin de ne pas réutiliser ni
écraser les résultats canoniques.

Les garde-fous de reproduction sont regroupés sous `scripts/article/` :

- `postprocess_existing.py` exige toutes les chaînes historiques et n'appelle
  aucun pilote, sampler ou prolongement ;
- `verify_forward.py` résume les lignes forward existantes sans recalculer
  l'opérateur ;
- `run_full.py` impose un nouveau dossier horodaté et refuse explicitement la
  relance non portable du cas TracerLPM/Excel.

Le registre machine-readable est `article/cases.yaml`. Les divergences de
checksum signalées par `check` sont attendues si le code de travail a évolué
depuis le commit du calcul ; elles ne doivent jamais être « corrigées » en
réécrivant rétroactivement un manifeste historique.

Le bilan consolidé de la campagne finale est conservé dans
[`reports/final_article_simulations_status.md`](reports/final_article_simulations_status.md).

La matrice de rédaction fondée sur la campagne fraîche `1.0.2`, avec chaque
affirmation reliée à sa preuve quantitative et un squelette de la section
Résultats, est conservée dans
[`reports/article_claim_evidence_matrix_1.0.2.md`](reports/article_claim_evidence_matrix_1.0.2.md).
Les légendes de travail associées sont dans
[`reports/article_caption_drafts_1.0.2.md`](reports/article_caption_drafts_1.0.2.md).
Un premier texte anglais de la section Résultats est disponible dans
[`reports/article_results_draft_1.0.2.md`](reports/article_results_draft_1.0.2.md).
La proposition de méthodes concernant les développements de traceurs
postérieurs à `1.0.2` est isolée dans
[`reports/tracer_methods_proposal_unreleased.md`](reports/tracer_methods_proposal_unreleased.md),
afin de ne pas les attribuer rétroactivement à la campagne figée.

## Code Git et archive scientifique

Les résultats volumineux ne doivent pas être ajoutés au dépôt Git. En revanche,
tout résultat nécessaire pour recalculer une figure, une table, un résidu, un
intervalle ou un diagnostic publié doit être présent dans une archive
scientifique immuable et identifiée par une version ou un DOI. Cela inclut les
états retenus de chaque chaîne MCMC, avec les répétitions dues aux rejets, ainsi
que les identifiants de chaîne, seeds, états initiaux, proposals et diagnostics.

Git conserve le code, les configurations, les manifestes de cas et le pointeur
exact vers cette archive. Le manifeste éditorial doit enregistrer, pour chaque
partie externe, son URL pérenne, sa taille et son SHA-256. Les caches, essais
abandonnés et rendus dupliqués qui ne soutiennent aucune affirmation publiée ne
font pas partie des preuves obligatoires.
