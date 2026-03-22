from __future__ import annotations

import json
from typing import Any

from sqlalchemy.orm import Session

from app.models import AuditLog


def write_audit(db: Session, actor: str, action: str, target_type: str, target_id: str, details: dict[str, Any] | None = None) -> None:
    db.add(
        AuditLog(
            actor=actor,
            action=action,
            target_type=target_type,
            target_id=str(target_id),
            details_json=json.dumps(details or {}, ensure_ascii=False),
        )
    )
