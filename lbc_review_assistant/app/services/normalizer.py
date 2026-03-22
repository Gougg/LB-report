from __future__ import annotations

import re
import unicodedata
from urllib.parse import urlparse, urlunparse


def normalize_text(value: str | None) -> str | None:
    if value is None:
        return None
    value = unicodedata.normalize("NFKC", value)
    value = " ".join(value.strip().split())
    return value.lower()


def normalize_price(raw: str | float | int | None) -> float | None:
    if raw in (None, ""):
        return None
    if isinstance(raw, (float, int)):
        return float(raw)
    cleaned = re.sub(r"[^\d,\.]", "", str(raw)).replace(",", ".")
    try:
        return float(cleaned)
    except ValueError:
        return None


def normalize_phone(phone: str | None) -> str | None:
    if not phone:
        return None
    digits = re.sub(r"\D", "", phone)
    if digits.startswith("33") and len(digits) == 11:
        digits = "0" + digits[2:]
    if len(digits) == 9:
        digits = "0" + digits
    return digits if len(digits) >= 10 else None


def normalize_url(url: str | None) -> str | None:
    if not url:
        return None
    parsed = urlparse(url.strip())
    scheme = parsed.scheme or "https"
    netloc = parsed.netloc.lower()
    path = re.sub(r"/+", "/", parsed.path)
    return urlunparse((scheme, netloc, path.rstrip("/"), "", "", ""))
