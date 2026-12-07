# Copyright (c) 2021-2026 Centre national de la recherche scientifique (CNRS)
# Contributor: Jean-Raynald de Dreuzy
# SPDX-License-Identifier: CECILL-2.1

"""Prioritize unresolved USGS tempered cases before launching another campaign."""

from __future__ import annotations

import argparse
import csv
import json
import math
from collections import Counter
from pathlib import Path
from typing import Any

INITIAL_SAMPLES = 2_150


def _round_up(value: float, quantum: int = 1_000) -> int:
    return int(math.ceil(value / quantum) * quantum)


def _format_integer(value: int) -> str:
    return f"{value:,}".replace(",", " ")


def _estimated_stages(record: dict[str, Any]) -> tuple[int, int, float]:
    factor = max(
        1.0,
        100.0 / float(record["min_bulk_ess"]),
        100.0 / float(record["min_tail_ess"]),
    )
    raw = INITIAL_SAMPLES * factor
    stage_1 = _round_up(max(3_000.0, 1.25 * raw))
    stage_2 = _round_up(max(stage_1 + 2_000.0, 1.75 * raw))
    return stage_1, stage_2, factor


def _load_scientific_results(campaign: Path) -> list[dict[str, Any]]:
    with (campaign / "tables" / "case_inventory.csv").open(
        encoding="utf-8", newline=""
    ) as stream:
        keys = [str(row["candidate_key"]) for row in csv.DictReader(stream)]
    return [
        json.loads(
            (campaign / "cases" / key / "result.json").read_text(encoding="utf-8")
        )
        for key in keys
    ]


def _extension_state(extension: Path) -> dict[str, dict[str, Any]]:
    payload = json.loads((extension / "progress.json").read_text(encoding="utf-8"))
    return {str(key): dict(value) for key, value in payload.get("cases", {}).items()}


def _category(
    record: dict[str, Any], extension: dict[str, dict[str, Any]]
) -> tuple[str, str, int | None, int | None, float]:
    key = str(record["candidate_key"])
    stage_1, stage_2, factor = _estimated_stages(record)
    if key in extension:
        current = extension[key]
        if bool(current.get("qualified_usgs")):
            return (
                "R_resolved",
                "déjà qualifié par la campagne complémentaire",
                int(current["samples"]),
                None,
                factor,
            )
        return (
            "A0_near_extension",
            "extension courte de CVAL avec réglage valley_aligned inchangé",
            20_000,
            22_000,
            factor,
        )

    dimensions = int(record["n_free_parameters"])
    rhat = float(record["max_rhat"])
    bulk = float(record["min_bulk_ess"])
    tail = float(record["min_tail_ess"])
    if rhat <= 1.10 and stage_2 <= 30_000:
        return (
            "A_length_only",
            "même tempering et même proposition ; augmenter la longueur",
            stage_1,
            stage_2,
            factor,
        )
    if dimensions <= 2 and rhat <= 1.30 and bulk >= 10.0 and tail >= 10.0:
        return (
            "B_tuned_longer",
            "covariance alignée sur la vallée, température maximale adaptée et deux paliers",
            max(12_000, min(stage_1, 20_000)),
            max(20_000, min(stage_2, 35_000)),
            factor,
        )
    if dimensions == 3:
        return (
            "C_three_parameters",
            "pilote spécifique 3D avant production longue ; ne pas relancer à l'aveugle",
            None,
            None,
            factor,
        )
    return (
        "D_severe_mixing",
        "séparation forte : cartographie/pilote et test d'échanges avant production",
        None,
        None,
        factor,
    )


def _display_key_list(rows: list[dict[str, Any]]) -> list[str]:
    return [
        f"- `{row['candidate_key']}` — R̂={row['max_rhat']:.3f}, "
        f"bulk={row['min_bulk_ess']:.1f}, tail={row['min_tail_ess']:.1f}"
        + (
            f", paliers {_format_integer(int(row['stage_1']))}/"
            f"{_format_integer(int(row['stage_2']))}"
            if row["stage_1"] is not None and row["stage_2"] is not None
            else ""
        )
        for row in rows
    ]


def create_analysis(
    campaign: Path, extension: Path
) -> tuple[str, list[dict[str, Any]]]:
    results = _load_scientific_results(campaign)
    extension_cases = _extension_state(extension)
    initial_failures = [record for record in results if not record["qualified_usgs"]]
    rows: list[dict[str, Any]] = []
    for record in initial_failures:
        key = str(record["candidate_key"])
        category, recommendation, stage_1, stage_2, factor = _category(
            record, extension_cases
        )
        current = extension_cases.get(key, {})
        rows.append(
            {
                "candidate_key": key,
                "category": category,
                "recommendation": recommendation,
                "n_free_parameters": int(record["n_free_parameters"]),
                "lpm_name": str(record["lpm_name"]),
                "study_area": str(record["study_area"]),
                "final_class": str(record["final_class"]),
                "max_rhat": float(current.get("max_rhat", record["max_rhat"])),
                "min_bulk_ess": float(
                    current.get("min_bulk_ess", record["min_bulk_ess"])
                ),
                "min_tail_ess": float(
                    current.get("min_tail_ess", record["min_tail_ess"])
                ),
                "initial_max_rhat": float(record["max_rhat"]),
                "initial_min_bulk_ess": float(record["min_bulk_ess"]),
                "initial_min_tail_ess": float(record["min_tail_ess"]),
                "ess_length_factor": factor,
                "stage_1": stage_1,
                "stage_2": stage_2,
                "boundary_contact": bool(record.get("boundary_contact")),
                "chain_separation": float(
                    record.get("chain_median_separation_normalized") or math.nan
                ),
                "round_trips_total": int(record.get("round_trips_total") or 0),
                "swap_acceptance_min": float(
                    record.get("swap_acceptance_rate_min") or math.nan
                ),
            }
        )
    order = {
        "R_resolved": 0,
        "A0_near_extension": 1,
        "A_length_only": 2,
        "B_tuned_longer": 3,
        "C_three_parameters": 4,
        "D_severe_mixing": 5,
    }
    rows.sort(key=lambda row: (order[row["category"]], row["max_rhat"]))
    counts = Counter(row["category"] for row in rows)
    resolved = counts["R_resolved"]
    unresolved = len(initial_failures) - resolved

    titles = {
        "A0_near_extension": "Priorité immédiate — extension presque qualifiée",
        "A_length_only": "Priorité A — longueur seule probablement suffisante",
        "B_tuned_longer": "Priorité B — plus long avec mélange adapté",
        "C_three_parameters": "Priorité C — cas à trois paramètres",
        "D_severe_mixing": "Priorité D — séparation sévère, pas de relance aveugle",
    }
    descriptions = {
        "A0_near_extension": "Le cas a déjà été porté à 18 000 pas avec la proposition adaptée. Il ne manque que 2,082 points d'ESS bulk pour le seuil de 100.",
        "A_length_only": "R̂ respecte déjà 1,10. L'échec vient des ESS et l'extrapolation, calibrée sur les quatre extensions standard, reste sous 30 000 pas. Trois cas 3D déjà proches sont inclus prudemment dans ce groupe.",
        "B_tuned_longer": "Les chaînes ne représentent pas encore exactement les mêmes portions, mais les diagnostics restent dans la zone où CVAL et OZRK se sont fortement améliorés avec une proposition alignée.",
        "C_three_parameters": "La campagne initiale ne qualifie que 8 cas 3D sur 18. Le coût et les directions de corrélation rendent une simple multiplication uniforme des pas peu défendable.",
        "D_severe_mixing": "R̂, ESS ou séparation des chaînes signalent un piégeage important. BISCPAS1-07 montre que ces cas peuvent parfois être réparés, mais seulement après adaptation du mélange.",
    }

    lines = [
        "# Analyse préalable — cas USGS à reprendre",
        "",
        "## Situation après la campagne complémentaire",
        "",
        f"La campagne initiale comptait **63 échecs USGS sur 233 cas**. Les extensions en ont résolu **{resolved}** ; il reste donc **{unresolved} cas non qualifiés**. Il ne faut pas relancer les 63 cas : les six résultats corrigés doivent remplacer leurs anciens résultats.",
        "",
        "La campagne complémentaire n'est pas un échantillon aléatoire : son taux de réussite 6/7 ne peut pas être extrapolé mécaniquement aux 57 cas restants. Il sert ici à calibrer les paliers, pas à promettre un taux de réussite.",
        "",
        "## Répartition proposée",
        "",
        "| Groupe | Nombre initial | Action |",
        "|---|---:|---|",
        f"| Déjà résolus | {counts['R_resolved']} | ne pas recalculer |",
        f"| Extension presque qualifiée | {counts['A0_near_extension']} | extension courte ciblée |",
        f"| Longueur seule probablement suffisante | {counts['A_length_only']} | deux paliers, réglages inchangés |",
        f"| Plus long avec mélange adapté | {counts['B_tuned_longer']} | valley-aligned et température adaptée |",
        f"| Trois paramètres | {counts['C_three_parameters']} | pilote 3D préalable |",
        f"| Séparation sévère | {counts['D_severe_mixing']} | diagnostic/pilote, pas de production aveugle |",
        "",
        "## Cas déjà résolus à conserver",
        "",
    ]
    lines.extend(
        _display_key_list([row for row in rows if row["category"] == "R_resolved"])
    )
    for category in (
        "A0_near_extension",
        "A_length_only",
        "B_tuned_longer",
        "C_three_parameters",
        "D_severe_mixing",
    ):
        selected = [row for row in rows if row["category"] == category]
        lines.extend(["", f"## {titles[category]}", "", descriptions[category], ""])
        lines.extend(_display_key_list(selected) or ["Aucun cas."])

    lines.extend(
        [
            "",
            "## Campagne recommandée",
            "",
            "1. Exécuter d'abord CVAL17 puis les cas de priorité A, avec arrêt dès passage des seuils USGS.",
            "2. Analyser ce premier lot avant d'engager la priorité B. Si le taux de passage est faible, revoir la covariance plutôt que d'augmenter tous les plafonds.",
            "3. Pour chaque cas B, conserver un contrôle à même longueur avec les anciens réglages afin de séparer l'effet du nombre de pas de celui du mélange.",
            "4. Ne lancer les cas C et D qu'après un pilote court produisant taux d'échange, allers-retours entre températures, occupation des branches et covariance locale.",
            "5. Conserver un plafond explicite. Un cas qui échoue au second palier doit être classé « non résolu par ce protocole », pas prolongé indéfiniment.",
            "",
            "## Limites de la classification",
            "",
            "Les paliers ESS supposent approximativement que l'ESS croît avec la longueur. La campagne complémentaire montre que cette approximation donne un ordre de grandeur utile, mais pas une garantie. Les catégories C et D ne signifient pas « impossible à résoudre » ; elles signifient « peu susceptible d'être résolu par des pas supplémentaires sans modifier ou diagnostiquer le mélange ».",
            "",
        ]
    )
    return "\n".join(lines), rows


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--campaign", type=Path, required=True)
    parser.add_argument("--extension", type=Path, required=True)
    args = parser.parse_args()
    campaign = args.campaign.resolve()
    extension = args.extension.resolve()
    report, rows = create_analysis(campaign, extension)
    report_path = extension / "ANALYSE_CAS_A_REPRENDRE.md"
    table_path = extension / "CAS_A_REPRENDRE.csv"
    report_path.write_text(report, encoding="utf-8")
    with table_path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(report_path)
    print(table_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
