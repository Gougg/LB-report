from __future__ import annotations

from difflib import SequenceMatcher


def compute_dedup_key(listing_url: str | None, ad_id: str | None, title: str | None) -> str:
    if ad_id:
        return f"ad:{ad_id}"
    if listing_url:
        return f"url:{listing_url}"
    return f"title:{(title or '').strip().lower()[:80]}"


def is_similar(a: str | None, b: str | None, threshold: float = 0.85) -> bool:
    if not a or not b:
        return False
    return SequenceMatcher(None, a.lower(), b.lower()).ratio() >= threshold
