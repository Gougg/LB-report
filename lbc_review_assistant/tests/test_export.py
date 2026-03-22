import json

from app.services.exporter import export_cases_csv, export_cases_json
from app.services.ingestion import ingest_listing


def test_export_files(db_session, tmp_path):
    ingest_listing(db_session, {"ad_id": "1", "title": "A", "description": "B"})
    db_session.commit()
    csv_path = tmp_path / "cases.csv"
    json_path = tmp_path / "cases.json"
    export_cases_csv(db_session, str(csv_path))
    export_cases_json(db_session, str(json_path))
    assert csv_path.exists()
    payload = json.loads(json_path.read_text())
    assert len(payload) == 1
