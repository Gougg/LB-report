from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

from bs4 import BeautifulSoup
from sqlalchemy.orm import Session

from app.models import Case, Evidence, Seller, SellerStats
from app.schemas import IngestedListing
from app.services import dedup, normalizer
from app.services.audit import write_audit


def _to_listing(raw: dict[str, Any]) -> IngestedListing:
    data = dict(raw)
    data["listing_url"] = normalizer.normalize_url(data.get("listing_url"))
    data["title"] = normalizer.normalize_text(data.get("title"))
    data["description"] = normalizer.normalize_text(data.get("description"))
    data["price"] = normalizer.normalize_price(data.get("price"))
    data["seller_phone"] = normalizer.normalize_phone(data.get("seller_phone"))
    if isinstance(data.get("image_urls"), str):
        data["image_urls"] = [u.strip() for u in data["image_urls"].split(",") if u.strip()]
    return IngestedListing.model_validate(data)


def _upsert_seller(db: Session, listing: IngestedListing) -> Seller | None:
    if not any([listing.seller_id, listing.seller_name, listing.seller_phone]):
        return None
    seller = None
    if listing.seller_id:
        seller = db.query(Seller).filter(Seller.seller_id == listing.seller_id).first()
    if seller is None and listing.seller_phone:
        seller = db.query(Seller).filter(Seller.seller_phone_normalized == listing.seller_phone).first()
    if seller is None:
        seller = Seller()
        db.add(seller)
    seller.seller_id = listing.seller_id or seller.seller_id
    seller.seller_name = listing.seller_name or seller.seller_name
    seller.seller_profile_url = normalizer.normalize_url(listing.seller_profile_url) if listing.seller_profile_url else seller.seller_profile_url
    seller.seller_phone_normalized = listing.seller_phone or seller.seller_phone_normalized
    seller.seller_email = listing.seller_email or seller.seller_email
    if not seller.stats:
        seller.stats = SellerStats(active_listings_count=0)
    return seller


def ingest_listing(db: Session, raw: dict[str, Any], actor: str = "system") -> Case:
    listing = _to_listing(raw)
    dedup_key = dedup.compute_dedup_key(listing.listing_url, listing.ad_id, listing.title)
    existing = db.query(Case).filter(Case.dedup_key == dedup_key).first()
    if existing:
        return existing

    seller = _upsert_seller(db, listing)
    case = Case(
        listing_url=listing.listing_url,
        ad_id=listing.ad_id,
        title=listing.title,
        description=listing.description,
        price=listing.price,
        currency=listing.currency,
        category=listing.category,
        location=listing.location,
        publish_date=listing.publish_date,
        raw_payload_json=json.dumps(raw, ensure_ascii=False),
        dedup_key=dedup_key,
        seller=seller,
    )
    db.add(case)
    db.flush()
    if listing.seller_phone:
        db.add(Evidence(case_fk=case.id, evidence_type="phone", evidence_value=listing.seller_phone, confidence=0.8))
    write_audit(db, actor, "ingest_case", "case", str(case.id), {"dedup_key": dedup_key})
    return case


def ingest_csv(db: Session, file_path: str, actor: str = "system") -> list[Case]:
    created = []
    with open(file_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            created.append(ingest_listing(db, row, actor=actor))
    return created


def ingest_json(db: Session, file_path: str, actor: str = "system") -> list[Case]:
    payload = json.loads(Path(file_path).read_text(encoding="utf-8"))
    if isinstance(payload, dict):
        payload = [payload]
    return [ingest_listing(db, item, actor=actor) for item in payload]


def ingest_html_dir(db: Session, dir_path: str, actor: str = "system") -> list[Case]:
    created = []
    for html_path in Path(dir_path).glob("*.html"):
        soup = BeautifulSoup(html_path.read_text(encoding="utf-8", errors="ignore"), "html.parser")
        title = soup.title.text if soup.title else html_path.stem
        description = soup.get_text(" ", strip=True)[:2000]
        created.append(ingest_listing(db, {"title": title, "description": description, "notes": str(html_path)}, actor=actor))
    return created
