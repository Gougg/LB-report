from __future__ import annotations

import csv
import json
from pathlib import Path

from sqlalchemy.orm import Session

from app.models import AuditLog, Case


CASE_FIELDS = [
    "id", "status", "listing_url", "ad_id", "title", "price", "currency", "category", "location", "suspicion_score", "suspicion_level"
]


def export_cases_csv(db: Session, path: str, approved_only: bool = False) -> Path:
    q = db.query(Case)
    if approved_only:
        q = q.filter(Case.status == "approved")
    items = q.all()
    out = Path(path)
    with out.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=CASE_FIELDS)
        w.writeheader()
        for c in items:
            w.writerow({k: getattr(c, k) for k in CASE_FIELDS})
    return out


def export_cases_json(db: Session, path: str, approved_only: bool = False) -> Path:
    q = db.query(Case)
    if approved_only:
        q = q.filter(Case.status == "approved")
    items = q.all()
    payload = [{k: getattr(c, k) for k in CASE_FIELDS + ["description", "prepared_comment", "reviewer_notes"]} for c in items]
    out = Path(path)
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return out


def export_case_dossier_json(case, path: str) -> Path:
    payload = {k: getattr(case, k) for k in CASE_FIELDS + ["description", "prepared_comment", "reviewer_notes"]}
    out = Path(path)
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return out


def export_audit_logs_json(db: Session, path: str) -> Path:
    items = db.query(AuditLog).order_by(AuditLog.created_at.desc()).all()
    payload = [
        {
            "id": it.id,
            "created_at": it.created_at.isoformat(),
            "actor": it.actor,
            "action": it.action,
            "target_type": it.target_type,
            "target_id": it.target_id,
            "details_json": it.details_json,
        }
        for it in items
    ]
    out = Path(path)
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return out
