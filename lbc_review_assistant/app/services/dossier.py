from __future__ import annotations


def build_case_summary(case, score_breakdown: dict[str, int]) -> dict[str, str]:
    facts = [f"- {k}: {v}" for k, v in score_breakdown.items() if v != 0]
    summary = f"Cas #{case.id} | score={case.suspicion_score} ({case.suspicion_level}) | titre={case.title or 'n/a'}"
    note_short = f"Annonce suspecte niveau {case.suspicion_level} (score {case.suspicion_score})."
    note_detailed = "\n".join(
        [
            "Faits observés:",
            *(facts or ["- Données insuffisantes"]),
            "Éléments de contexte:",
            f"- URL: {case.listing_url or 'N/A'}",
            f"- Catégorie: {case.category or 'N/A'}",
            f"- Localisation: {case.location or 'N/A'}",
            f"Niveau de confiance: {case.suspicion_level}",
        ]
    )
    prepared_comment = (
        "Signalement assisté (review locale): nous suspectons un comportement non conforme sur cette annonce. "
        f"Score={case.suspicion_score}, niveau={case.suspicion_level}. Merci de vérifier les éléments fournis."
    )
    return {
        "summary": summary,
        "note_short": note_short,
        "note_detailed": note_detailed,
        "prepared_comment": prepared_comment,
    }
