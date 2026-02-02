from __future__ import annotations
import json
import logging
from datetime import datetime, timezone
from rich.logging import RichHandler

def setup_logging(name: str) -> logging.Logger:
    logging.basicConfig(
        level=logging.INFO,
        format="%(message)s",
        datefmt="[%X]",
        handlers=[RichHandler(rich_tracebacks=True)]
    )
    return logging.getLogger(name)

def utcnow() -> datetime:
    return datetime.now(timezone.utc)

def band(score: float) -> str:
    if score < 25: return "low"
    if score < 50: return "medium"
    if score < 75: return "high"
    return "critical"

def dumps(obj) -> str:
    return json.dumps(obj, default=str)
