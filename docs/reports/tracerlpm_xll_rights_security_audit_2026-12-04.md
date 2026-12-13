# Audit des droits et de la sécurité statique du XLL TracerLPM

Date : 4 décembre 2026

## Verdict

Le classeur officiel `TracerLPM_V_1_1.xlsm` peut rester dans le dépôt Git
public avec l'attribution USGS et sans être replacé sous CeCILL. Le XLL exact
`TracerLPMfunctions_64_v_1.xll` peut être inclus dans l'archive de preuve de
l'article avec la même attribution, son empreinte et une notice de sécurité.

Il ne faut pas redistribuer l'installateur MSI complet dans l'archive PyAges.
Celui-ci contient des bibliothèques Microsoft Visual C++ auxquelles
s'appliquent les conditions Microsoft. Les utilisateurs doivent obtenir le
runtime x64 approprié directement auprès de Microsoft.

Ce verdict documente une analyse technique et documentaire ; il ne remplace
pas un avis juridique. Une confirmation écrite de l'USGS serait la seule façon
d'éliminer totalement la réserve liée aux juridictions hors des États-Unis.

## Chaîne d'acquisition

La distribution a été retéléchargée depuis le lien x64 de la page officielle
USGS, puis extraite administrativement sans exécuter le MSI.

| Objet | Octets | SHA-256 |
| --- | ---: | --- |
| `TracerLPM_x64.zip` | 13 306 955 | `252D0D5C5AFF906A0827FBF755BB8016D221270613FB4DC6740186987F447E4D` |
| `TracerLPM_x64.msi` | 14 021 632 | `8DA86F9787472DCF9A5E476530F2AA66DB21BEB89AAB638DC2D42D8634F8567D` |
| `TracerLPM_V_1_1.xlsm` | 4 363 317 | `3853611F7D20709F536EC27A58E50FC7F459EEC2E5A40AE6CCEBD07E3D0DB1E1` |
| `TracerLPMfunctions_64_v_1.xll` | 132 608 | `17C37328D606864754A2F115FEC1CA56A70A06FC05BC5123DEB1A462FC91F9A7` |

Le classeur extrait est identique octet par octet au fichier versionné dans
`data_core/sources/usgs/tracerlpm_v1_1/`. Le XLL extrait est identique octet par
octet au XLL qualifié installé localement.

Sources officielles :

- page et téléchargement TracerLPM : <https://www.usgs.gov/software/tracerlpm> ;
- archive x64 :
  <https://ca.water.usgs.gov/modeling-software/TracerLPM/TracerLPM_x64.zip> ;
- manuel : <https://doi.org/10.3133/tm4F3>.

## Analyse des droits

La page officielle qualifie deux fois TracerLPM de `Public Domain`. Le manuel
USGS, annexe B, nomme explicitement les add-ins 32 et 64 bits et indique qu'ils
sont distribués avec le classeur. Le MSI identifie `U.S. Geological Survey`
comme fabricant et Bryant Jurgens comme contact.

La politique USGS précise que les travaux originaux du gouvernement fédéral
sont dans le domaine public aux États-Unis. Elle rappelle aussi que le
gouvernement peut conserver des droits dans certaines juridictions étrangères
et recommande CC0 pour une renonciation mondiale explicite. La distribution
TracerLPM 2012/2020 ne contient ni fichier `LICENSE` ni texte CC0 autonome.

Le MSI affiche par ailleurs un avertissement générique de copyright produit par
le modèle d'installation Visual Studio. Il ne présente aucun contrat à accepter
et contredit la qualification spécifique `Public Domain` de la page USGS. Il est
donc traité comme un texte générique du générateur MSI, mais cette contradiction
est conservée dans l'audit plutôt que masquée.

Conclusion proportionnée :

- la redistribution du classeur et du XLL USGS est explicitement soutenue par
  la page officielle et le manuel ;
- les fichiers doivent conserver l'attribution, la source, la version, les
  empreintes et la clause de non-approbation ;
- un classeur modifié doit être annoncé comme tel, avec auteur, date et nature
  des modifications ;
- PyAges ne prétend pas replacer ces fichiers sous CeCILL ou CC0 ;
- le MSI et les DLL Microsoft ne sont pas redistribués.

## Analyse PE du XLL

Le XLL est une DLL PE32+ x64 construite le 13 juillet 2012 avec le linker 10.0.
Il n'a ni signature Authenticode, ni métadonnées de version de fichier, ni
certificat incorporé. Son chemin PDB résiduel pointe vers le projet
`C:\Users\bjurgens\...\TracerLPMfunctions_no_C14`, cohérent avec le contact et
l'auteur USGS de la distribution.

Propriétés de durcissement observées :

- architecture x64 et image relogeable ;
- ASLR (`Dynamic base`) activé ;
- DEP/NX (`NX compatible`) activé ;
- pas de table `Load Configuration` et pas de Control Flow Guard, ce qui est
  cohérent avec l'âge de la compilation mais inférieur aux pratiques actuelles ;
- aucune signature permettant une authentification par l'éditeur : l'empreinte
  SHA-256 et la chaîne d'acquisition officielle sont donc obligatoires.

Le XLL exporte 48 fonctions. Elles couvrent l'enregistrement Excel, les modèles
PFM, EMM, EPM, PEM et DM, leurs mélanges binaires, l'hélium-4, les distributions
d'âge utilisateur et la résolution d'âge. Les exports attendus incluent
`xlAutoOpen`, `xlAutoClose`, `xlAutoRegister12`, `PFM`, `EMM`, `EPM`, `PEM`,
`DM`, `SolveForAge` et les variantes `gt_*`.

## Dépendances et capacités importées

Les quatre bibliothèques importées sont :

- `KERNEL32.dll` ;
- `MSVCP100.dll` ;
- `MSVCR100.dll` ;
- `XLCall32.dll`.

Les imports Windows visibles concernent principalement les conversions de
chaînes, compteurs, gestion d'exceptions et résolution des points d'entrée Excel.
L'analyse n'a trouvé aucun import direct de bibliothèque réseau, HTTP, registre,
shell, service, processus enfant ou accès aux fichiers. `GetProcAddress` et
`GetModuleHandleA` sont présents, comme attendu pour résoudre les rappels Excel ;
ils interdisent toutefois de déduire l'ensemble du comportement à partir de la
seule table d'importation.

Le manifeste incorporé référence de façon incohérente `Microsoft.VC90.CRT`
9.0, tandis que la table d'importation et le MSI utilisent bien les runtimes
Visual C++ 2010 `MSVCP100` et `MSVCR100`, version 10.0.40219.325. La reproduction
doit suivre les imports effectifs et installer le redistribuable Visual C++
2010 SP1 x64 publié par Microsoft :
<https://www.microsoft.com/download/details.aspx?id=26999>.

## Analyse antivirus

Une analyse ciblée Microsoft Defender, sans remédiation, n'a détecté aucune
menace. Elle utilisait les signatures `1.463.595.0`, mises à jour le
3 décembre 2026. Ce résultat est un indice supplémentaire, pas une preuve de
sûreté ni un remplacement de la vérification d'empreinte.

## Politique de redistribution et d'exécution retenue

Le dépôt Git conserve le classeur officiel pour la provenance, sans exécuter
ses macros. L'archive de preuve de l'article contient :

- le classeur quatre-traceurs qualifié, clairement identifié comme dérivé ;
- le XLL USGS exact et non modifié ;
- une configuration relative, les tailles et SHA-256 ;
- la présente notice et l'attribution USGS.

Elle exclut :

- le MSI USGS complet ;
- `MSVCP100.dll`, `MSVCR100.dll` et leurs variantes de débogage ;
- Microsoft Excel, Windows et tout environnement installé.

Avant exécution, le runner vérifie le SHA-256 du classeur et du XLL, travaille
sur une copie du classeur, limite les macros à l'instance Excel qu'il crée et
ne modifie pas les réglages globaux de sécurité Office. La qualification doit
rester sur un poste Windows/Excel interactif et dédié ; le XLL ne doit pas être
chargé automatiquement par la CI générale.

## Références de politique

- USGS, *Acknowledging or Crediting USGS* :
  <https://www.usgs.gov/information-policies-and-instructions/acknowledging-or-crediting-usgs> ;
- USGS, *Copyrights and Credits* :
  <https://www.usgs.gov/information-policies-and-instructions/copyrights-and-credits> ;
- USGS, *How must USGS scientific software information products be licensed?* :
  <https://www.usgs.gov/office-of-science-quality-and-integrity/fundamental-science-practices/faq/137-software-and-license> ;
- Microsoft, *Latest supported Visual C++ Redistributable downloads* :
  <https://learn.microsoft.com/cpp/windows/latest-supported-vc-redist/> ;
- Microsoft, *Redistribute Visual C++ files* :
  <https://learn.microsoft.com/cpp/windows/redistributing-visual-cpp-files>.
