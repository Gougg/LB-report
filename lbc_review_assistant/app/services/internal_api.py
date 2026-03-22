from __future__ import annotations

import logging
from typing import Any

import httpx

from app.config import settings
from app.schemas import InternalReportPayload

logger = logging.getLogger(__name__)


class InternalAPIClient:
    def __init__(self, dry_run: bool | None = None):
        self.base_url = settings.internal_report_api_base_url
        self.token = settings.internal_report_api_token
        self.timeout = settings.internal_api_timeout_seconds
        self.retries = settings.internal_api_retries
        self.dry_run = settings.internal_api_dry_run_default if dry_run is None else dry_run

    def enabled(self) -> bool:
        return settings.internal_api_enabled

    def send_report(self, payload: dict[str, Any]) -> dict[str, Any]:
        validated = InternalReportPayload.model_validate(payload)
        if not self.enabled():
            return {"status": "disabled", "message": "Mode review only"}
        if self.dry_run:
            logger.info("[DRY-RUN] payload accepted for internal endpoint")
            return {"status": "dry_run", "payload": validated.model_dump()}

        headers = {"Authorization": f"Bearer {self.token}", "Content-Type": "application/json"}
        last_error = None
        for _ in range(self.retries + 1):
            try:
                with httpx.Client(timeout=self.timeout) as client:
                    r = client.post(f"{self.base_url.rstrip('/')}/reports", json=validated.model_dump(), headers=headers)
                    r.raise_for_status()
                    return {"status": "sent", "response": r.json() if r.text else {}}
            except Exception as exc:
                last_error = str(exc)
        return {"status": "error", "error": last_error}
