from types import SimpleNamespace

from app.services.scoring import map_score_to_level, score_case


def test_score_case_high():
    case = SimpleNamespace(title="a", description="b")
    stats = SimpleNamespace(
        active_listings_count=12,
        homogeneous_products_flag=True,
        repeated_description_patterns_flag=True,
        repeated_price_patterns_flag=True,
        repeated_photos_flag=True,
        professional_wording_flag=True,
        cross_case_count=3,
    )
    ev = [SimpleNamespace(evidence_type="phone"), SimpleNamespace(evidence_type="title_similarity")]
    result = score_case(case, stats, ev)
    assert result.total_score >= 80
    assert result.level == "critical"


def test_map_score_level():
    assert map_score_to_level(10) == "low"
    assert map_score_to_level(30) == "medium"
    assert map_score_to_level(50) == "high"
