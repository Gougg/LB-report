from __future__ import annotations

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from app.config import settings
from app.db import get_db
from app.models import Case
from app.services.dossier import build_case_summary
from app.services.ingestion import ingest_listing
from app.services.scoring import score_case

router = APIRouter(tags=["ui"])
templates = Jinja2Templates(directory="app/templates")


@router.get("/", response_class=HTMLResponse)
def dashboard(request: Request, db: Session = Depends(get_db)):
    total = db.query(func.count(Case.id)).scalar() or 0
    to_review = db.query(func.count(Case.id)).filter(Case.status.in_(["new", "reviewed"])).scalar() or 0
    approved = db.query(func.count(Case.id)).filter(Case.status == "approved").scalar() or 0
    exported = db.query(func.count(Case.id)).filter(Case.status == "sent_internal").scalar() or 0
    by_level = dict(db.query(Case.suspicion_level, func.count(Case.id)).group_by(Case.suspicion_level).all())
    cases = db.query(Case).order_by(Case.created_at.desc()).limit(25).all()
    return templates.TemplateResponse("dashboard.html", {"request": request, "total": total, "to_review": to_review, "approved": approved, "exported": exported, "by_level": by_level, "cases": cases})


@router.get("/cases/{case_id}", response_class=HTMLResponse)
def case_detail(case_id: int, request: Request, db: Session = Depends(get_db)):
    case = db.query(Case).filter(Case.id == case_id).first()
    return templates.TemplateResponse("case_detail.html", {"request": request, "case": case, "internal_enabled": settings.internal_api_enabled})


@router.post("/cases/{case_id}/status")
def update_status(case_id: int, status: str = Form(...), db: Session = Depends(get_db)):
    case = db.query(Case).filter(Case.id == case_id).first()
    if case:
        case.status = status
        db.commit()
    return RedirectResponse(f"/cases/{case_id}", status_code=303)


@router.post("/cases/{case_id}/comment")
def update_comment(case_id: int, prepared_comment: str = Form(...), db: Session = Depends(get_db)):
    case = db.query(Case).filter(Case.id == case_id).first()
    if case:
        case.prepared_comment = prepared_comment
        case.comment_version += 1
        db.commit()
    return RedirectResponse(f"/cases/{case_id}", status_code=303)


@router.get("/import", response_class=HTMLResponse)
def import_page(request: Request):
    return templates.TemplateResponse("import.html", {"request": request})


@router.post("/import/manual")
def import_manual(
    title: str = Form(""), description: str = Form(""), listing_url: str = Form(""), seller_name: str = Form(""), seller_phone: str = Form(""),
    db: Session = Depends(get_db),
):
    case = ingest_listing(db, {"title": title, "description": description, "listing_url": listing_url, "seller_name": seller_name, "seller_phone": seller_phone}, actor="ui")
    result = score_case(case, case.seller.stats if case.seller else None, case.evidence_items)
    case.suspicion_score = result.total_score
    case.suspicion_level = result.level
    case.prepared_comment = build_case_summary(case, result.breakdown)["prepared_comment"]
    db.commit()
    return RedirectResponse(f"/cases/{case.id}", status_code=303)


@router.get("/settings", response_class=HTMLResponse)
def settings_page(request: Request):
    return templates.TemplateResponse("settings.html", {"request": request, "weights": settings.default_weights, "internal_enabled": settings.internal_api_enabled})


@router.get("/cases", response_class=HTMLResponse)
def list_cases(request: Request, q: str = "", status: str = "", db: Session = Depends(get_db)):
    query = db.query(Case)
    if status:
        query = query.filter(Case.status == status)
    if q:
        like = f"%{q}%"
        query = query.filter(or_(Case.title.ilike(like), Case.listing_url.ilike(like), Case.ad_id.ilike(like)))
    cases = query.order_by(Case.created_at.desc()).all()
    return templates.TemplateResponse("dashboard.html", {"request": request, "total": len(cases), "to_review": 0, "approved": 0, "exported": 0, "by_level": {}, "cases": cases})
