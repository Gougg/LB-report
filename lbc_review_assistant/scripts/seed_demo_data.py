from __future__ import annotations

from app.db import Base, engine, session_scope
from app.services.ingestion import ingest_listing


def run() -> None:
    Base.metadata.create_all(bind=engine)
    demo = [
        {
            "listing_url": "https://www.leboncoin.fr/ad/123",
            "ad_id": "123",
            "title": "Lot de smartphones reconditionnés",
            "description": "Stock pro, facture possible, livraison rapide",
            "price": "199,99 €",
            "seller_name": "Pro Deals",
            "seller_id": "seller-1",
            "seller_phone": "+33 6 12 34 56 78",
            "category": "telephonie",
            "location": "Paris",
        },
        {
            "listing_url": "https://www.leboncoin.fr/ad/124",
            "ad_id": "124",
            "title": "smartphones reconditionnes en lot",
            "description": "Stock pro, facture possible",
            "price": "199.99",
            "seller_name": "Pro Deals",
            "seller_id": "seller-1",
            "seller_phone": "06 12 34 56 78",
            "category": "telephonie",
            "location": "Lyon",
        },
    ]
    with session_scope() as db:
        for d in demo:
            ingest_listing(db, d, actor="seed")
    print("Seed done")


if __name__ == "__main__":
    run()
