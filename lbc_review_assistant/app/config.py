from __future__ import annotations

from pathlib import Path
from typing import Any

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "lbc_review_assistant"
    app_env: str = "dev"
    debug: bool = False
    database_url: str = "sqlite:///./lbc_review_assistant.db"
    secret_key: str = "change-me"

    review_only_mode: bool = True
    internal_report_api_base_url: str | None = None
    internal_report_api_token: str | None = None
    internal_api_timeout_seconds: int = 8
    internal_api_retries: int = 2
    internal_api_dry_run_default: bool = True

    score_weights_json: str = ""

    @property
    def internal_api_enabled(self) -> bool:
        return bool(self.internal_report_api_base_url and self.internal_report_api_token)

    @property
    def default_weights(self) -> dict[str, int]:
        return {
            "active_listings": 20,
            "homogeneous_products": 15,
            "repeated_description": 10,
            "repeated_price_patterns": 10,
            "repeated_phone": 10,
            "repeated_images": 10,
            "professional_wording": 10,
            "inconsistent_location": 5,
            "seller_name_repeated": 5,
            "similar_title": 5,
            "insufficient_data": -15,
        }


def ensure_instance_path() -> Path:
    base = Path(".")
    base.mkdir(parents=True, exist_ok=True)
    return base


settings = Settings()
ensure_instance_path()
