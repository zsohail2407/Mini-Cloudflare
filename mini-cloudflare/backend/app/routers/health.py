"""GET /health: hostname, SERVER_IP and database true/false.

Owner: Zainab (task G5). Only the owner edits this file (SRS §9.3).
Write paths WITHOUT /api/v1: main.py adds that prefix when it includes this router.

Public, and always 200 (FR-HEALTH-02): if Postgres is stopped, SELECT 1 fails inside
try/except and we answer "database": false instead of crashing with a 500.
db.py sets connect_timeout=3, so a stopped database answers within about 3 seconds.
"""
import logging
import socket

from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from ..config import SERVER_IP
from ..db import get_db

router = APIRouter(tags=["health"])

log = logging.getLogger("uvicorn.error")


def database_ok(db: Session) -> bool:
    """True if Postgres answers SELECT 1. The only fixed SQL string in the app (FR-DB-04)."""
    try:
        db.execute(text("SELECT 1"))
        return True
    except SQLAlchemyError as exc:
        log.warning("Health check: database is down (%s)", type(exc).__name__)
        return False


@router.get("/health")
def health(db: Session = Depends(get_db)) -> dict:
    return {
        "ok": True,
        "data": {
            "hostname": socket.gethostname(),
            "ip": SERVER_IP,  # from .env, not gethostbyname() (that gives 127.0.1.1 on Ubuntu)
            "database": database_ok(db),
        },
    }
