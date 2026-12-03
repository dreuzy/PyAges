# Préparer la prochaine révision suivie de PyAges 1.1

Applique les corrections issues de la relecture de Sarah Leray et produis le
nouveau manuscrit Word avec suivi des modifications.

## Fichiers de travail

- Lis en entier
  `article/reports/reviewer_reserve/r054_sarah_leray_integration_1.1.md`.
  Cette note donne les passages à remplacer, les formulations anglaises et
  les décisions pour les tableaux.
- Ouvre la r054 dans
  `.artifacts/manuscript-review/reviewer-response-2026-11-28/10_working/PyAges_GMD_revision_1.1_tracked_r054.docx`.
  Vérifie son empreinte avec celle indiquée dans la note.
- Enregistre le résultat dans le même dossier sous
  `PyAges_GMD_revision_1.1_tracked_r055.docx` si ce nom est disponible.
  S’il est déjà utilisé, examine son état et choisis le prochain numéro libre
  pour les corrections qui restent à intégrer. Préserve les versions existantes.

## Corrections à appliquer

1. **Résumé.** Conserve le passage de la r054 sur la vérification numérique et
   ajoute le traitement direct des masses de Dirac selon la note.
2. **Introduction.** Garde le titre. Précise la définition des LPM, détache
   l’historique des logiciels dans son propre paragraphe, déplace l’exemple de
   la silice vers la section 2.2.2 et rétablis le renvoi à l’annexe G. Utilise
   le paragraphe final proposé dans la note pour présenter l’intégration à une
   chaîne de travail existante comme un usage supplémentaire de PyAges.
3. **Méthodes.** Corrige la structure de l’équation Word (1) pour que son
   intégrande soit complet. Insère la section 2.3 avec la convolution en 2.3.1
   et la calibration en 2.3.2. Mets à jour l’annonce du plan et les renvois.
   Intègre le texte proposé sur le maillage de la réponse du traceur, la CDF,
   le moment partiel et l’exemple de la décroissance.
4. **Discussion.** Précise la première phrase de la section 5.2 sur les
   propriétés de la distribution des temps de transit que les observations
   permettent de contraindre. Conserve l’exemple de l’exponentielle décalée.
5. **Annexes.** Conserve les libellés, données et conclusions des tableaux B3
   et G1. Si tu harmonises la langue de vérification, utilise celle du
   manuscrit, y compris pour l’en-tête « Median absolute error L1 / L2 ».

## Suivi et vérification

Utilise l’identité `Authors` et la convention de suivi sélectif des révisions
récentes. Préserve les révisions existantes hors des passages ciblés, ainsi
que les styles, les citations, les figures, les résultats et le code du dépôt.
Pour l’intégration à un workflow et les méthodes numériques, utilise les
formulations de la note sur les usages, l’exactitude locale et la
réutilisation du calcul.

Vérifie la nouvelle révision dans Word et compare sa vue acceptée avec la
r054. Contrôle en particulier la structure native de l’équation (1), la
numérotation des sous-sections et les renvois vers 2.3.1 après l’équation (1)
et au début de l’annexe A. À la fin, donne le chemin du nouveau fichier et
résume les modifications et les vérifications effectuées.
