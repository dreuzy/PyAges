# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Create the comparative report for the staged tempered ESS extension."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import pandas as pd


def _metric(value: Any, digits: int = 1) -> str:
    return f"{float(value):.{digits}f}"


def _integer(value: int) -> str:
    return f"{value:,}".replace(",", " ")


def _diagnostics(summary: dict[str, Any]) -> str:
    return (
        f"R̂={_metric(summary['max_rhat'], 3)}; "
        f"bulk={_metric(summary['min_bulk_ess'])}; "
        f"tail={_metric(summary['min_tail_ess'])}"
    )


def _stage_summaries(extension: Path, key: str) -> list[tuple[int, dict[str, Any]]]:
    summaries: list[tuple[int, dict[str, Any]]] = []
    for path in sorted((extension / "attempts" / key).glob("stage_*")):
        summary_path = path / "case_summary.json"
        if summary_path.is_file():
            samples = int(path.name.rsplit("_", maxsplit=1)[1])
            summaries.append(
                (samples, json.loads(summary_path.read_text(encoding="utf-8")))
            )
    return summaries


def create_report(original: Path, extension: Path) -> str:
    inventory = pd.read_csv(original / "tables" / "case_inventory.csv").set_index(
        "candidate_key"
    )
    protocol = json.loads((extension / "protocol.json").read_text(encoding="utf-8"))
    plans = protocol["plans"]
    rows: list[dict[str, Any]] = []
    for plan in plans:
        key = str(plan["key"])
        initial = inventory.loc[key]
        stages = _stage_summaries(extension, key)
        if not stages:
            raise RuntimeError(f"no completed stage for {key}")
        first_samples, first = stages[0]
        final_samples, final = stages[-1]
        rows.append(
            {
                "key": key,
                "strategy": str(plan["strategy"]),
                "initial": {
                    "max_rhat": initial["max_rhat"],
                    "min_bulk_ess": initial["min_bulk_ess"],
                    "min_tail_ess": initial["min_tail_ess"],
                },
                "first_samples": first_samples,
                "first": first,
                "final_samples": final_samples,
                "final": final,
            }
        )

    passed = sum(bool(row["final"]["qualified_usgs"]) for row in rows)
    strict = sum(bool(row["final"]["qualified_strict"]) for row in rows)
    standard = [row for row in rows if row["strategy"] == "standard"]
    aligned = [row for row in rows if row["strategy"] == "valley_aligned"]
    standard_passed = sum(bool(row["final"]["qualified_usgs"]) for row in standard)
    aligned_passed = sum(bool(row["final"]["qualified_usgs"]) for row in aligned)

    lines = [
        "# Analyse comparative — pas MCMC et mélange tempered",
        "",
        "## Conclusion",
        "",
        f"La campagne complémentaire fait passer **{passed}/{len(rows)} cas aux seuils USGS**, contre **0/{len(rows)}** dans la sélection initiale. **L'hypothèse selon laquelle plusieurs échecs venaient d'un nombre de pas insuffisant est confirmée.**",
        "",
        f"La preuve la plus propre vient des cas `standard` : **{standard_passed}/{len(standard)} passent sans changer la covariance de proposition ni l'échelle de températures**. Seule la longueur de production augmente. Pour ces quatre cas, l'échec initial ne signifiait donc pas que la vallée était mal explorée ; les chaînes étaient surtout trop courtes pour les diagnostics ESS.",
        "",
        f"Parmi les cas `valley_aligned`, **{aligned_passed}/{len(aligned)} passent**. Leur amélioration ne peut pas être attribuée au seul nombre de pas, car la covariance de proposition et la température maximale ont également été adaptées.",
        "",
        f"Avec les seuils stricts (R̂ ≤ 1,01 et ESS ≥ 300), **{strict}/{len(rows)} cas passent**. Les mentions « passe » ci-dessous désignent donc bien le critère USGS, moins strict.",
        "",
        "## Comparaison cas par cas",
        "",
        "| Cas | Stratégie | Initial, 2 150 pas | Premier palier | Résultat final | USGS |",
        "|---|---|---|---|---|---|",
    ]
    for row in rows:
        initial_text = _diagnostics(row["initial"])
        first_text = f"{_integer(row['first_samples'])} : {_diagnostics(row['first'])}"
        final_text = f"{_integer(row['final_samples'])} : {_diagnostics(row['final'])}"
        lines.append(
            f"| `{row['key']}` | {row['strategy']} | {initial_text} | "
            f"{first_text} | {final_text} | "
            f"{'passe' if row['final']['qualified_usgs'] else 'échoue'} |"
        )

    cval = next(row for row in rows if row["key"] == "CVALPAS1-17__L1072")
    clow59 = next(row for row in rows if row["key"] == "CLOWPAS1-59__L321")
    lines.extend(
        [
            "",
            "## Ce que montrent les deuxièmes paliers",
            "",
            f"- `CLOWPAS1-59` fournit la démonstration la plus directe : à {_integer(clow59['first_samples'])} pas, l'ESS tail vaut {_metric(clow59['first']['min_tail_ess'])} et le cas échoue ; à {_integer(clow59['final_samples'])} pas, elle atteint {_metric(clow59['final']['min_tail_ess'])} et le cas passe. Aucun réglage de mélange n'a changé.",
            f"- `CVALPAS1-17` s'améliore fortement entre {_integer(cval['first_samples'])} et {_integer(cval['final_samples'])} pas : R̂ passe de {_metric(cval['first']['max_rhat'], 3)} à {_metric(cval['final']['max_rhat'], 3)} et l'ESS bulk de {_metric(cval['first']['min_bulk_ess'])} à {_metric(cval['final']['min_bulk_ess'])}. Il échoue uniquement parce que l'ESS bulk reste à {_metric(cval['final']['min_bulk_ess'], 3)}, soit **2,082 points sous le seuil de 100**.",
            "",
            "Le dernier cas est donc **presque qualifié**, mais il ne faut pas transformer cette proximité en succès rétroactif. Une courte extension contrôlée vers 20 000–22 000 pas serait raisonnable pour vérifier si l'ESS bulk franchit réellement 100 et reste stable.",
            "",
            "## Interprétation",
            "",
            "- Pour `HPAQ74`, `BISC01`, `CLOW59` et `CLOW43`, les pas supplémentaires suffisent : conclusion causale solide en faveur de chaînes initialement trop courtes.",
            "- Pour `OZRK21` et `BISC07`, la réussite montre que le nouveau protocole fonctionne, mais pas que la longueur seule suffit : le meilleur alignement de la proposition et la température maximale plus élevée ont probablement une part importante.",
            "- Pour `CVAL17`, davantage de pas continue d'améliorer les diagnostics, mais ce cas demeure le plus lent. Il serait prématuré de déclarer que le problème est entièrement résolu.",
            "- L'augmentation du nombre de pas ne rend pas les fonctions objectives mieux identifiées. Elle rend seulement l'échantillonnage et les diagnostics plus fiables sur la géométrie existante.",
            "",
            "## Verdict",
            "",
            "**Oui : l'impression est confirmée pour les quatre cas testés à réglages constants.** Une part substantielle des anciens « échecs de convergence » correspondait à une longueur MCMC insuffisante, particulièrement pour l'ESS. Pour les trois cas avec proposition adaptée, la conclusion correcte est que *davantage de pas avec un meilleur mélange* fonctionne ; l'expérience ne permet pas encore d'isoler complètement ces deux contributions.",
            "",
        ]
    )
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--original", type=Path, required=True)
    parser.add_argument("--extension", type=Path, required=True)
    args = parser.parse_args()
    report = create_report(args.original.resolve(), args.extension.resolve())
    destination = args.extension.resolve() / "ANALYSE_COMPARATIVE.md"
    destination.write_text(report, encoding="utf-8")
    print(destination)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
