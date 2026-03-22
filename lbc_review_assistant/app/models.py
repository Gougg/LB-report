from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .db import Base


class Case(Base):
    __tablename__ = "cases"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    status: Mapped[str] = mapped_column(String(32), default="new")
    listing_url: Mapped[str | None] = mapped_column(String(1024), nullable=True)
    ad_id: Mapped[str | None] = mapped_column(String(255), nullable=True)
    title: Mapped[str | None] = mapped_column(String(512), nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    price: Mapped[float | None] = mapped_column(Float, nullable=True)
    currency: Mapped[str | None] = mapped_column(String(8), default="EUR")
    category: Mapped[str | None] = mapped_column(String(128), nullable=True)
    location: Mapped[str | None] = mapped_column(String(255), nullable=True)
    publish_date: Mapped[str | None] = mapped_column(String(64), nullable=True)
    raw_payload_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    suspicion_score: Mapped[int | None] = mapped_column(Integer, nullable=True)
    suspicion_level: Mapped[str | None] = mapped_column(String(16), nullable=True)
    prepared_comment: Mapped[str | None] = mapped_column(Text, nullable=True)
    reviewer_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    dedup_key: Mapped[str | None] = mapped_column(String(255), nullable=True)
    comment_version: Mapped[int] = mapped_column(Integer, default=1)

    seller_fk: Mapped[int | None] = mapped_column(ForeignKey("sellers.id"), nullable=True)
    seller = relationship("Seller", back_populates="cases")
    evidence_items = relationship("Evidence", back_populates="case", cascade="all, delete-orphan")


class Seller(Base):
    __tablename__ = "sellers"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    seller_id: Mapped[str | None] = mapped_column(String(255), nullable=True, index=True)
    seller_name: Mapped[str | None] = mapped_column(String(255), nullable=True, index=True)
    seller_profile_url: Mapped[str | None] = mapped_column(String(1024), nullable=True)
    seller_phone_normalized: Mapped[str | None] = mapped_column(String(64), nullable=True, index=True)
    seller_email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    metadata_json: Mapped[str | None] = mapped_column(Text, nullable=True)

    cases = relationship("Case", back_populates="seller")
    stats = relationship("SellerStats", back_populates="seller", uselist=False, cascade="all, delete-orphan")


class SellerStats(Base):
    __tablename__ = "seller_stats"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    seller_fk: Mapped[int] = mapped_column(ForeignKey("sellers.id"), unique=True)
    active_listings_count: Mapped[int] = mapped_column(Integer, default=0)
    homogeneous_products_flag: Mapped[bool] = mapped_column(default=False)
    repeated_photos_flag: Mapped[bool] = mapped_column(default=False)
    repeated_price_patterns_flag: Mapped[bool] = mapped_column(default=False)
    repeated_description_patterns_flag: Mapped[bool] = mapped_column(default=False)
    professional_wording_flag: Mapped[bool] = mapped_column(default=False)
    cross_case_count: Mapped[int] = mapped_column(Integer, default=0)

    seller = relationship("Seller", back_populates="stats")


class Evidence(Base):
    __tablename__ = "evidence"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    case_fk: Mapped[int] = mapped_column(ForeignKey("cases.id"), index=True)
    evidence_type: Mapped[str] = mapped_column(String(64))
    evidence_value: Mapped[str] = mapped_column(Text)
    confidence: Mapped[float] = mapped_column(Float, default=0.5)
    details_json: Mapped[str | None] = mapped_column(Text, nullable=True)

    case = relationship("Case", back_populates="evidence_items")


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    actor: Mapped[str] = mapped_column(String(128), default="system")
    action: Mapped[str] = mapped_column(String(128))
    target_type: Mapped[str] = mapped_column(String(64))
    target_id: Mapped[str] = mapped_column(String(64))
    details_json: Mapped[str | None] = mapped_column(Text, nullable=True)
