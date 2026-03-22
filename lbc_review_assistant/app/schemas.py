from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class IngestedListing(BaseModel):
    listing_url: str | None = None
    ad_id: str | None = None
    title: str | None = None
    description: str | None = None
    price: float | None = None
    currency: str | None = "EUR"
    seller_name: str | None = None
    seller_id: str | None = None
    seller_profile_url: str | None = None
    seller_phone: str | None = None
    seller_email: str | None = None
    image_urls: list[str] = Field(default_factory=list)
    category: str | None = None
    location: str | None = None
    publish_date: str | None = None
    scraped_at: datetime | None = None
    notes: str | None = None
    raw_payload: dict[str, Any] = Field(default_factory=dict)


class ScoreResult(BaseModel):
    total_score: int
    level: str
    breakdown: dict[str, int]


class InternalReportPayload(BaseModel):
    external_case_id: str
    listing_url: str | None = None
    ad_id: str | None = None
    seller: dict[str, Any] = Field(default_factory=dict)
    score: int
    level: str
    prepared_comment: str
    evidence: list[dict[str, Any]] = Field(default_factory=list)
    reviewer_notes: str | None = None
    source: str = "local_review_assistant"
