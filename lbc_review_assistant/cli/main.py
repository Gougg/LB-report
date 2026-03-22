from __future__ import annotations

from pathlib import Path

import typer
import uvicorn

from app.db import Base, engine, session_scope
from app.models import Case
from app.services.dossier import build_case_summary
from app.services.exporter import export_cases_csv, export_cases_json
from app.services.ingestion import ingest_csv, ingest_html_dir, ingest_json
from app.services.internal_api import InternalAPIClient
from app.services.scoring import score_case

app = typer.Typer(no_args_is_help=True)


def _ensure_db() -> None:
    Base.metadata.create_all(bind=engine)


@app.command("import-csv")
def import_csv(path: str):
    _ensure_db()
    with session_scope() as db:
        items = ingest_csv(db, path, actor="cli")
        typer.echo(f"Imported {len(items)} cases from CSV")


@app.command("import-json")
def import_json_cmd(path: str):
    _ensure_db()
    with session_scope() as db:
        items = ingest_json(db, path, actor="cli")
        typer.echo(f"Imported {len(items)} cases from JSON")


@app.command("import-html-dir")
def import_html_dir(path: str):
    _ensure_db()
    with session_scope() as db:
        items = ingest_html_dir(db, path, actor="cli")
        typer.echo(f"Imported {len(items)} cases from HTML dir")


@app.command("recompute-scores")
def recompute_scores():
    _ensure_db()
    with session_scope() as db:
        for c in db.query(Case).all():
            result = score_case(c, c.seller.stats if c.seller else None, c.evidence_items)
            c.suspicion_score = result.total_score
            c.suspicion_level = result.level
            c.prepared_comment = build_case_summary(c, result.breakdown)["prepared_comment"]
        typer.echo("Scores recomputed")


@app.command("export-csv")
def export_csv(path: str = "exports/cases.csv", approved_only: bool = False):
    _ensure_db()
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with session_scope() as db:
        out = export_cases_csv(db, path, approved_only=approved_only)
        typer.echo(str(out))


@app.command("export-json")
def export_json(path: str = "exports/cases.json", approved_only: bool = False):
    _ensure_db()
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with session_scope() as db:
        out = export_cases_json(db, path, approved_only=approved_only)
        typer.echo(str(out))


@app.command("runserver")
def runserver(host: str = "127.0.0.1", port: int = 8000):
    _ensure_db()
    uvicorn.run("app.main:app", host=host, port=port, reload=True)


@app.command("seed-demo")
def seed_demo():
    from scripts.seed_demo_data import run

    run()


@app.command("send-approved-internal")
def send_approved_internal(dry_run: bool = True):
    _ensure_db()
    with session_scope() as db:
        client = InternalAPIClient(dry_run=dry_run)
        for c in db.query(Case).filter(Case.status == "approved").all():
            payload = {
                "external_case_id": str(c.id),
                "listing_url": c.listing_url,
                "ad_id": c.ad_id,
                "seller": {"seller_id": c.seller.seller_id if c.seller else None, "seller_name": c.seller.seller_name if c.seller else None},
                "score": c.suspicion_score or 0,
                "level": c.suspicion_level or "low",
                "prepared_comment": c.prepared_comment or "",
                "evidence": [{"type": e.evidence_type, "value": e.evidence_value, "confidence": e.confidence} for e in c.evidence_items],
                "reviewer_notes": c.reviewer_notes,
                "source": "local_review_assistant",
            }
            result = client.send_report(payload)
            typer.echo(f"case={c.id} status={result.get('status')}")


if __name__ == "__main__":
    app()
