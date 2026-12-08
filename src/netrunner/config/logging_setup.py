"""Logging da aplicacao e trilha de auditoria (JSON Lines)"""

from __future__ import annotations

import json
import logging
import logging.handlers
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

APP_LOGGER = "netrunner"
AUDIT_LOGGER = "netrunner.audit"

class JsonLinesFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, Any] = {
            "ts": datetime.fromtimestamp(record.created, tz=timezone.utc).isoformat(),
            "level": record.levelname,
            "event": record.getMessage(),
        }
        payload.update(getattr(record, "fields", {}))
        return json.dumps(payload, ensure_ascii=False, default=str)

def setup_logging(log_dir: Path, *, console: bool = True) -> None:
    """Configura os loggers. Seguro para chamar mais de uma vez."""
    app = logging.getLogger(APP_LOGGER)
    if getattr(app, "_netrunner_configured", False):
        return
    app.setLevel(logging.INFO)

    file_handler = logging.handlers.RotatingFileHandler(
        log_dir / "netrunner.log", maxBytes=1_000_000, backupCount=3, encoding="utf-8"
    )
    file_handler.setFormatter(
        logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s")
    )
    app.addHandler(file_handler)
    if console:
        app.addHandler(logging.StreamHandler())

    audit = logging.getLogger(AUDIT_LOGGER)
    audit.setLevel(logging.INFO)
    audit_handler = logging.handlers.RotatingFileHandler(
        log_dir / "audit.jsonl", maxBytes=5_000_000, backupCount=5, encoding="utf-8"
    )
    audit_handler.setFormatter(JsonLinesFormatter())
    audit.addHandler(audit_handler)

    app._netrunner_configured = True # type: ignore[attr-defined]

def audit_event(event: str, **fields: Any) -> None:
    """Registra um evento na trilha de auditoria interna."""
    logging.getLogger(AUDIT_LOGGER).info(event, extra={"fields": fields})