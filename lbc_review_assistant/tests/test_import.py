from app.models import Case
from app.services.ingestion import ingest_listing
from app.services.normalizer import normalize_phone


def test_ingest_and_dedup(db_session):
    raw = {"listing_url": "https://example.com/a", "ad_id": "x1", "title": "Test", "description": "Desc"}
    c1 = ingest_listing(db_session, raw)
    c2 = ingest_listing(db_session, raw)
    db_session.commit()
    assert c1.id == c2.id
    assert db_session.query(Case).count() == 1


def test_phone_normalization():
    assert normalize_phone("+33 6 12 34 56 78") == "0612345678"
