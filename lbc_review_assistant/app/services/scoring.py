from __future__ import annotations

from app.config import settings
from app.schemas import ScoreResult


def map_score_to_level(score: int) -> str:
    if score >= 70:
        return "critical"
    if score >= 45:
        return "high"
    if score >= 25:
        return "medium"
    return "low"


def score_case(case, seller_stats, evidence, custom_weights: dict[str, int] | None = None) -> ScoreResult:
    w = custom_weights or settings.default_weights
    breakdown = {k: 0 for k in w.keys()}

    if seller_stats and getattr(seller_stats, "active_listings_count", 0) >= 10:
        breakdown["active_listings"] = w["active_listings"]
    if seller_stats and getattr(seller_stats, "homogeneous_products_flag", False):
        breakdown["homogeneous_products"] = w["homogeneous_products"]
    if seller_stats and getattr(seller_stats, "repeated_description_patterns_flag", False):
        breakdown["repeated_description"] = w["repeated_description"]
    if seller_stats and getattr(seller_stats, "repeated_price_patterns_flag", False):
        breakdown["repeated_price_patterns"] = w["repeated_price_patterns"]
    if seller_stats and getattr(seller_stats, "repeated_photos_flag", False):
        breakdown["repeated_images"] = w["repeated_images"]
    if seller_stats and getattr(seller_stats, "professional_wording_flag", False):
        breakdown["professional_wording"] = w["professional_wording"]
    if seller_stats and getattr(seller_stats, "cross_case_count", 0) > 1:
        breakdown["seller_name_repeated"] = w["seller_name_repeated"]

    ev_values = [getattr(ev, "evidence_type", "") for ev in (evidence or [])]
    if "phone" in ev_values:
        breakdown["repeated_phone"] = w["repeated_phone"]
    if "location_inconsistency" in ev_values:
        breakdown["inconsistent_location"] = w["inconsistent_location"]
    if "title_similarity" in ev_values:
        breakdown["similar_title"] = w["similar_title"]

    if not case.title or not case.description:
        breakdown["insufficient_data"] = w["insufficient_data"]

    total = sum(breakdown.values())
    return ScoreResult(total_score=total, level=map_score_to_level(total), breakdown=breakdown)
