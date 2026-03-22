from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import Case
from app.services.dossier import build_case_summary
from app.services.internal_api import InternalAPIClient
from app.services.scoring import score_case

router = APIRouter(prefix="/api", tags=["api"])


@router.get("/cases")
def list_cases(db: Session = Depends(get_db)):
    return db.query(Case).order_by(Case.created_at.desc()).all()


@router.post("/cases/{case_id}/rescore")
def rescore_case(case_id: int, db: Session = Depends(get_db)):
    case = db.query(Case).filter(Case.id == case_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    result = score_case(case, case.seller.stats if case.seller else None, case.evidence_items)
    case.suspicion_score = result.total_score
    case.suspicion_level = result.level
    dossier = build_case_summary(case, result.breakdown)
    case.prepared_comment = dossier["prepared_comment"]
    db.commit()
    return {"id": case.id, "score": result.model_dump(), "dossier": dossier}


@router.post("/cases/{case_id}/send-internal")
def send_internal(case_id: int, dry_run: bool = True, db: Session = Depends(get_db)):
    case = db.query(Case).filter(Case.id == case_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    payload = {
        "external_case_id": str(case.id),
        "listing_url": case.listing_url,
        "ad_id": case.ad_id,
        "seller": {
            "seller_id": case.seller.seller_id if case.seller else None,
            "seller_name": case.seller.seller_name if case.seller else None,
            "seller_phone": case.seller.seller_phone_normalized if case.seller else None,
        },
        "score": case.suspicion_score or 0,
        "level": case.suspicion_level or "low",
        "prepared_comment": case.prepared_comment or "",
        "evidence": [
            {"type": e.evidence_type, "value": e.evidence_value, "confidence": e.confidence}
            for e in case.evidence_items
        ],
        "reviewer_notes": case.reviewer_notes,
        "source": "local_review_assistant",
    }
    client = InternalAPIClient(dry_run=dry_run)
    result = client.send_report(payload)
    if result.get("status") == "sent":
        case.status = "sent_internal"
        db.commit()
    return result
