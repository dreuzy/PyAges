# Article diagnostic migration — 2026-11-28

**Status:** code-qualified; numerical reproduction pending

**Scope:** article MCMC stages whose convergence gates or published summaries
depend on chain diagnostics

## Decision

The active diagnostic contract is
`pyages.calibration.methods.mh.diagnostics:rank_normalized_folded_rhat_bulk_tail_ess:v1`.
It applies one chain split and uses folded rank-normalized split R-hat, bulk ESS,
tail ESS, and mean MCSE from the shared implementation in
`pyages.calibration.methods.mh.diagnostics`.

This replaces two kinds of historical article logic:

- the shifted-exponential and Holten runners used a local classical split
  R-hat and summed ESS estimates computed independently for each chain;
- the Ploemeur runners assembled rank normalization, ESS, and tail indicators
  locally instead of calling the shared bulk- and tail-ESS entry points.

Historical reports, manifests, and checksums retain their original diagnostic
definitions. They are evidence for an earlier campaign and must not be silently
rewritten under the new contract.

## Affected stages

| Campaign stage | Runner | Historical article case or evidence |
| --- | --- | --- |
| `shifted_exponential` | `scripts.article.run_final_shifted_exponential` | `s3_2_shifted_exponential` |
| `holten_h4` | `scripts.article.run_final_holten_h4` | `s4_1_holten` |
| `holten_prior` | `scripts.article.run_holten_prior_robustness` | `holten_prior_dirichlet1` |
| `ploemeur_shifted` | `scripts.article.run_ploemeur_shifted_exponential_final` | `s4_2_ploemeur` |
| `ploemeur_ig` | `scripts.article.run_ploemeur_targeted_ig_reproduction` | targeted inverse-Gaussian evidence |

The new values can change convergence decisions, targeted chain extension,
whether chains are pooled, and the diagnostic columns exported to tables and
reports. Recomputing only final CSV files is therefore insufficient: the five
stages must be run again from their sampling entry points.

## Reproduction procedure

Run from a clean checkout at the intended release tag, with user-site packages
disabled and a fresh output directory outside the repository. The selected
order preserves the `holten_h4` → `holten_prior` and `ploemeur_shifted` →
`ploemeur_ig` dependencies.

```powershell
$env:PYTHONNOUSERSITE = "1"
$stages = "shifted_exponential,holten_h4,holten_prior,ploemeur_shifted,ploemeur_ig"
$output = "C:\pyages-runs\article-1.0.2-diagnostics-v1"

python -m scripts.article.reproduce_article preflight --output $output --stages $stages --workers 6
python -m scripts.article.reproduce_article run --output $output --stages $stages --workers 6
python -m scripts.article.reproduce_article validate --output $output --stages $stages --workers 6
```

Do not use `resume` with an older campaign directory. The campaign manifest
records `diagnostic_contract`, and the orchestrator refuses to resume a
campaign created under another or unspecified contract. Keep the historical
directory intact for byte-for-byte checks such as
`python -m scripts.article.run_case check s3_2_shifted_exponential`.

## Qualification and acceptance

The migration is covered by the central diagnostic tests and the article
orchestration tests:

```powershell
python -m pytest -q tests/calibration/test_mh_diagnostics.py tests/scripts/article/test_article_campaign.py tests/scripts/article/test_article_support.py
```

The code qualification verifies that all five runners use the shared
diagnostics, that required manifest sources exist, and that an older diagnostic
contract cannot be resumed. It does not qualify new numerical results.

The migration becomes publication-qualified only after the fresh campaign:

1. passes `validate` under the recorded v1 contract;
2. passes every R-hat, bulk-ESS, and tail-ESS convergence gate;
3. records all targeted extensions and pooling decisions;
4. compares posterior summaries, residuals, figures, and scientific conclusions
   with the historical article evidence; and
5. archives the new manifests and checksums without replacing the historical
   evidence.

No new chains were generated as part of this code migration. Article numbers,
tables, figures, and claims must therefore remain attached to the historical
campaign until the procedure above is completed and reviewed.

## Comparaison historique–candidate

Après la nouvelle campagne, construire le rapport comparatif hors des deux
dossiers de preuves :

```powershell
python -m scripts.article.reproduce_article compare `
  --baseline C:\pyages-runs\article-historical `
  --candidate C:\pyages-runs\article-1.0.2-diagnostics-v1 `
  --output C:\pyages-runs\article-1.0-to-1.0.2-comparison
```

Le dossier de rapport contient `comparison.json`, `comparison.md` et des CSV
séparés pour les résumés postérieurs, diagnostics, décisions, ajustements,
artefacts et affirmations potentiellement affectées. Le comparateur ne lit que
les manifests et produits finaux; il n'écrit jamais dans les campagnes et
refuse un dossier de rapport situé sous l'une d'elles. Une différence
scientifique n'est acceptée automatiquement que si les deux manifests
enregistrent le même seuil de comparaison applicable. En l'absence de seuil,
le statut est `human_review_required`; un contrat de diagnostics différent est
signalé séparément comme incompatible.
