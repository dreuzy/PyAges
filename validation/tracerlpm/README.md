# TracerLPM Runner — preuve de concept Visual Studio

Ce projet Windows pilote TracerLPM dans Excel depuis une application .NET 8 x64. Toutes les entrées sont en YAML, conformément aux configurations de PyAges. Le runner configure le classeur par ses contrôles ActiveX, exécute les macros nécessaires, lit les séries calculées et produit des rapports JSON, CSV et Markdown.

Le runner est autonome par rapport à PyAges : il ne dépend d'aucun code Python et n'en modifie aucun fichier.

Le protocole de comparaison scientifique est décrit dans
[`docs/pyages-tracerlpm-targeted-comparison.md`](../../docs/pyages-tracerlpm-targeted-comparison.md).
Le runner reste un adaptateur externe : les conversions PyAges et la logique de
comparaison ne doivent pas être ajoutées au code COM.

## État de la preuve de concept

Le parcours suivant est qualifié sur cette machine avec Excel Microsoft 365 64 bits :

- ouverture automatisée d'une copie du classeur TracerLPM ;
- chargement de Solver et du XLL TracerLPM 64 bits ;
- choix de l'échantillon, de deux modèles et des axes par leur libellé ;
- exécution des événements VBA attendus ;
- lecture de 61 couples pour chacun des deux modèles ;
- poursuite du lot et résultat JSON structuré lorsqu'un cas échoue ;
- qualification numérique par références et tolérances explicites ;
- comparaison facultative avec des empreintes numériques SHA-256 ;
- configuration, cartographie et scénarios entièrement pilotés en YAML.

Cela démontre la faisabilité technique du pilotage de TracerLPM depuis une application Visual Studio. Ce n'est pas encore une qualification exhaustive de tous les modèles, classeurs et parcours Solver.

## Classeur quatre traceurs pour la validation

Le mode `--target` fabrique une copie isolée contenant les quatre traceurs naturels
retenus pour la comparaison : `CFC-11`, `CFC-12`, `CFC-113` et `SF6`. Il ne modifie
jamais le classeur qualifié indiqué dans la configuration source.

```powershell
.\src\TracerLpmRunner\bin\Release\net8.0-windows\TracerLpmRunner.exe `
  --config .\config\runner-config.local.yaml `
  --target C:\TracerLPM-Test\working\TracerLPM_V_1_0_FourTracers.xlsm
```

La préparation choisit explicitement les historiques `Northern Hemisphere` du
classeur TracerLPM. Elle appelle la routine VBA native `RetrieveTracerData` pour
l'interpolation. La grille est bornée à l'année 1800 : les concentrations des CFC
et du SF6 sont nulles avant cette date, de sorte que cette borne accélère la
préparation sans tronquer une entrée atmosphérique non nulle.

Après création, calculer le SHA-256 du nouveau classeur et le reporter dans une
configuration locale distincte, sur le modèle de
`config/runner-config.four-tracer.local.yaml`. Le hash verrouille exactement le
classeur utilisé pour les campagnes d'inversion.

## Arborescence

```text
config/
  runner-config.example.yaml modèle de configuration locale
  runner-config.local.yaml configuration locale non versionnée
  workbook-map.yaml        mapping versionné du classeur Excel
samples/
  cases.yaml               exemple qualifié, commenté
  cases-usgs-example1.yaml matrice PFM/EMM, EPM/PEM, DM/BMM
src/TracerLpmRunner/       application console C#
work/                      copies de travail, une par exécution
output/                    rapports par cas et consolidés
```

## Prérequis

- Windows avec Excel desktop 64 bits ;
- SDK .NET 8 pour compiler, ou l'exécutable déjà compilé ;
- Solver disponible dans Excel ;
- fichier XLL TracerLPM 64 bits présent au chemin configuré ; aucune copie dans
  le dossier des compléments Excel ni installation manuelle dans Excel n'est
  requise, car le runner le charge dans son instance Excel avec `RegisterXLL` ;
- bibliothèques Microsoft Visual C++ 2010 SP1 x64 (`MSVCP100.dll` et
  `MSVCR100.dll`) obtenues auprès de Microsoft si elles ne sont pas déjà
  installées ;
- macros et ActiveX autorisés pour le classeur selon la politique Office locale.

La copie qualifiée du classeur contient le contournement local pour Excel français : dix références VBA à `Solver Add-In` ont été remplacées par `Complément Solveur`.

## Provenance et limites du XLL

Le XLL qualifié est l'exemplaire exact distribué dans l'archive x64 officielle
USGS : `TracerLPMfunctions_64_v_1.xll`, 132 608 octets, SHA-256
`17C37328D606864754A2F115FEC1CA56A70A06FC05BC5123DEB1A462FC91F9A7`.
L'exemplaire installé localement et celui extrait de la distribution officielle
ont la même empreinte.

Le binaire est un XLL x64 non signé, compilé en 2012 avec Visual Studio 2010.
Il importe les bibliothèques Excel, Windows et Visual C++ attendues, mais aucun
module réseau, shell ou registre. Il conserve les protections ASLR et DEP de
l'époque, sans les protections plus récentes telles que Control Flow Guard.
Ces observations ne constituent pas une preuve formelle d'innocuité : le hash
doit être vérifié avant chaque qualification, et l'exécution doit rester sur
un poste Windows/Excel dédié.

La publication peut redistribuer ce XLL exact avec l'attribution USGS et sa
notice de domaine public. Elle ne redistribue ni le MSI complet ni les DLL
Microsoft qu'il contient. Le rapport détaillé, y compris la chaîne d'acquisition,
les exports, les imports, la signature et l'analyse antivirus, est
`docs/reports/tracerlpm_xll_rights_security_audit_2026-12-04.md`.

## Compiler

Depuis `C:\codes\pyages\validation\tracerlpm` :

```powershell
dotnet build .\TracerLpmRunner.sln -c Release -p:Platform=x64
```

L'exécutable est créé ici :

```text
src\TracerLpmRunner\bin\x64\Release\net8.0-windows\TracerLpmRunner.exe
```

## Appeler le runner

Le runner accepte exclusivement YAML en entrée :

```powershell
.\src\TracerLpmRunner\bin\x64\Release\net8.0-windows\TracerLpmRunner.exe `
  --config .\config\runner-config.local.yaml `
  --cases .\samples\cases.yaml
```

Depuis Visual Studio, ouvrir `TracerLpmRunner.sln`, choisir la cible `x64`, puis définir les arguments de débogage :

```text
--config C:\codes\pyages\validation\tracerlpm\config\runner-config.local.yaml --cases C:\codes\pyages\validation\tracerlpm\samples\cases.yaml
```

Le code de sortie vaut `0` si chaque cas a produit un résultat exploitable, y
compris lorsqu'il reste `not_qualified` faute de seuils déclarés. Il vaut `1`
si au moins un cas est en `technical_failure` ou `invalid_output`. Les résultats
sont également écrits sur la sortie standard.

## Format des cas YAML

```yaml
- case_id: modesto-pfm-emm
  sample: PSW-1-17/08/2004
  model1: PFM
  model2: EMM
  x_axis: 3H/3Ho
  y_axis: SF6
  expected_model1_sha256: 2E14DA49ACB873C833A0FDFEBD23C26D6483498A7643C7B3DB3A90AB93946FB8
  expected_model2_sha256: 2834E84BFD505DEA2E0CC04EBC7A72FF1C756D50AC5ED14B2D10A7E8E71EECC3
```

Cet exemple conserve la baseline technique historique. À lui seul, sans séries
de référence numériques et tolérances approuvées, il reste `not_qualified`.

YAML accepte les commentaires et suit la convention `snake_case` déjà utilisée
par PyAges. Les extensions `.yaml` et `.yml` sont acceptées. L'identifiant,
l'échantillon, les deux modèles et les deux axes sont obligatoires. Les champs
`expected_model1_points` et `expected_model2_points`, lorsqu'ils sont présents,
doivent tous les deux fournir la série de référence sous forme d'objets `{x, y}`.
Ils sont comparés point par point aux sorties. Les deux hashes attendus restent
facultatifs : leur présence active en plus le contrôle exact correspondant.
Sans hash attendu, l'empreinte calculée reste enregistrée. Les libellés doivent
correspondre aux valeurs proposées par le classeur, sans tenir compte des
majuscules/minuscules.

## Configuration principale

Pour la campagne qualifiée de l'article, lancer le parcours depuis la racine du
dépôt, placer les deux fichiers fournis séparément sous
`external/tracerlpm/` — répertoire ignoré par Git —, puis copier
`config/runner-config.article.example.yaml` vers un fichier `*.local.yaml`
ignoré par Git. Dans l'archive scientifique extraite, les mêmes fichiers sont
déjà rangés sous `external/tracerlpm/` et la configuration adjacente emploie des
chemins relatifs au répertoire racine de l'archive.

Il ne faut pas installer manuellement le XLL dans Excel : après validation de
son SHA-256, le runner charge exactement le fichier indiqué par `xll_path` avec
`RegisterXLL`. Les dossiers `work_root` et `output_root` doivent rester hors de
la copie de travail Git ; le modèle les place sous `../pyages-runs/`.

Pour les autres campagnes, copier `config/runner-config.example.yaml` vers
`config/runner-config.local.yaml`, puis renseigner les chemins locaux. Le
fichier local contient :

- `workbook_path` et `xll_path` : fichiers réellement utilisés ;
- `workbook_sha256` et `xll_sha256` : empreintes impératives avant exécution ;
- `workbook_map_path` : cartographie adaptée à cette version précise du classeur ;
- `comparison_config_path` : YAML versionné portant les tolérances numériques ;
- `work_root` : répertoire des copies temporaires de travail ;
- `output_root` : répertoire des rapports ;
- `excel_visible` : affiche ou masque Excel ;
- `timeout_seconds` : délai maximal du recalcul Excel.

Les chemins relatifs fournis sur la ligne de commande sont résolus depuis le répertoire courant. Les chemins contenus dans la configuration actuelle sont absolus.

Le runner lit dans ce YAML `comparison.tracerlpm_absolute` et
`comparison.tracerlpm_relative`. La règle appliquée à chaque coordonnée est :

```text
abs(actual - expected) <= absolute + relative * abs(expected)
```

Les deux tolérances doivent être finies, positives ou nulles et explicitement
renseignées. Si le chemin, une tolérance ou les séries de référence sont absents,
le calcul peut réussir mais `qualification.status` vaut `not_qualified`. Le
runner n'insère aucune valeur par défaut. Le fichier versionné
`benchmark/configs/tolerances.yaml` conserve volontairement des valeurs
TracerLPM nulles tant qu'elles n'ont pas été approuvées.

## Cartographie du classeur

`config/workbook-map.yaml` sépare le code C# de la structure interne d'Excel. Il décrit les feuilles, les noms des contrôles ActiveX, les macros d'événement et les plages à lire. Son `workbook_sha256` doit être identique à celui de la configuration : une autre version du classeur est refusée tant qu'une cartographie explicite n'a pas été créée et qualifiée.

Les plages `outputRanges.model1` et `outputRanges.model2` représentent les deux emplacements de modèles sur la feuille de sortie, pas des modèles PFM/EMM codés en dur. La cartographie actuelle n'est valide que pour le classeur dont elle porte le hash.

## Rapport produit

Chaque fichier `output/<runId>.json` contient notamment :

- `status` : `success`, `technical_failure` ou `invalid_output` ;
- `qualification.status` : `qualified` ou `not_qualified`, avec un motif stable ;
- pour une erreur, `error` avec code, type d'exception, message et `HResult` ;
- le détail des tolérances, écarts maximaux et première valeur hors tolérance ;
- les paramètres réellement demandés ;
- le nombre de points de chaque série ;
- les hashes des valeurs numériques calculées ;
- le résultat de la comparaison avec les hashes attendus ;
- les coordonnées de l'échantillon ;
- le hash du classeur et du XLL ;
- le chemin de la copie de travail et le PID Excel détenu ;
- les valeurs `x` et `y` de tous les points des deux séries.

Chaque cas, y compris un échec technique, produit aussi
`<runId>-series.csv` ; le fichier ne contient que son en-tête si aucune série
n'a pu être lue. Un échec n'interrompt pas les cas suivants. À la fin du lot,
le runner crée `simulation-report-<date>-<id>.json`, `.csv` et `.md`, ainsi que
`simulation-manifest-<date>-<id>.json`. Le manifeste donne séparément les
comptes `success`, `technical_failure`, `invalid_output`, `qualified` et
`not_qualified`, et référence le JSON de chaque cas.

L'empreinte d'une série est calculée sur les nombres au format invariant et en double précision, séparés par `|`. Elle sert à détecter une variation exacte du résultat ; elle ne remplace pas une comparaison scientifique avec tolérance.

## Sécurité et isolation

- Le classeur source et le XLL sont validés par SHA-256 avant le lancement.
- Une nouvelle copie du classeur est créée pour chaque cas.
- Le classeur source n'est ni enregistré ni modifié.
- Les macros sont autorisées uniquement dans l'instance Excel créée par le runner.
- Le runner ne modifie pas le Centre de gestion de la confidentialité, le registre, Windows ou les réglages globaux d'Excel.
- La copie de travail est fermée sans sauvegarde.
- Si Excel ne quitte pas après la libération COM, seul le PID créé et détenu par le runner est terminé. Les autres instances Excel ne sont pas ciblées.

Les répertoires `work/` et `output/` ne sont pas purgés automatiquement afin de conserver les éléments d'audit.

## Limites connues et prochaine étape

- L'automatisation dépend d'Excel desktop et n'est ni multiplateforme ni utilisable côté serveur sans Excel.
- Les tolérances TracerLPM versionnées sont encore nulles : aucune qualification
  numérique ne doit être revendiquée avant leur approbation scientifique.
- Le hash demeure une baseline technique exacte facultative ; il ne remplace pas
  une référence numérique indépendante et ses tolérances.
- Le mapping actuel couvre le parcours graphique à deux modèles et les plages de sortie qualifiées.
- Les optimisations Solver, les autres configurations du classeur et un jeu de non-régression plus large restent à automatiser.

Les valeurs, l'export CSV et le mécanisme de comparaison sont disponibles. La
prochaine étape scientifique reste d'ajouter des valeurs de référence
indépendantes et de renseigner les tolérances avec un référent métier ;
l'automatisation de Solver reste hors de cette phase.

## Provenance des exemples

Le cas actuellement automatisé provient du classeur officiel `TracerLPM_V_1_0_Example1`. Les empreintes enregistrées sont des baselines techniques obtenues par répétition sur cette installation, et non des valeurs certifiées dans la publication.

`samples/cases-usgs-example1.yaml` ajoute deux cas de couverture fondés sur les modèles et les données du même classeur : EPM/PEM et DM/BMM-PFM-EMM. Ils ont été exécutés avec succès, avec 61 couples par modèle. Leurs hashes ne sont volontairement pas encore déclarés comme résultats attendus, car une observation locale unique ne suffit pas pour en faire une référence qualifiée.

Les sources USGS décrivent cinq modèles primaires — PFM, EMM, EPM, PEM et DM — ainsi que les mélanges binaires et les parcours tracer–tracer et tracer–temps. Elles fournissent donc la matrice des prochains scénarios, mais pas systématiquement des tables numériques directement exploitables comme résultats de test. Voir le rapport USGS `https://doi.org/10.3133/tm4F3` et la page du laboratoire `https://water.usgs.gov/lab/`.

## Dépannage rapide

- `Hash SHA-256 inattendu` : le classeur ou le XLL n'est pas la version qualifiée ; ne pas mettre à jour le hash sans requalification.
- `Valeur Excel introuvable` : vérifier le libellé dans les listes du classeur ; le message affiche les valeurs disponibles.
- `Complément Excel introuvable` : vérifier Solver et `xll_path`.
- `Recalcul Excel non terminé` : augmenter `timeout_seconds` seulement après avoir contrôlé qu'Excel n'affiche pas une boîte de dialogue.
- `technical_failure` : consulter l'objet JSON `error`; les autres cas du lot ont continué.
- `invalid_output` : l'exécution s'est terminée, mais une sortie est vide/non finie, hors tolérance ou en désaccord avec un hash exact configuré.
- `not_qualified` : l'exécution est exploitable, mais les références ou les deux tolérances explicites manquent.

## Tests hors Excel

Les tests du traitement de lot, des erreurs structurées, du manifeste et des
tolérances n'ouvrent ni Excel ni le XLL :

```powershell
dotnet test .\tests\TracerLpmRunner.Tests\TracerLpmRunner.Tests.csproj `
  -c Release -p:Platform=x64
```
