from app.services.internal_api import InternalAPIClient


def test_internal_disabled():
    client = InternalAPIClient(dry_run=True)
    result = client.send_report(
        {
            "external_case_id": "1",
            "score": 10,
            "level": "low",
            "prepared_comment": "ok",
            "evidence": [],
        }
    )
    assert result["status"] in {"disabled", "dry_run"}
