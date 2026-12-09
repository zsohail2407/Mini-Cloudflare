"""Admin-only routes: /admin/users, /admin/sites.

Owner: Zainab (task G5). Only the owner edits this file (SRS §9.3).
Write paths WITHOUT /api/v1: main.py adds that prefix when it includes this router.

Both routes use require_admin, which runs current_user first:
no or bad cookie -> 401, logged in but not admin -> 403 (FR-ROLE-02).
Both are read only.
"""
from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..db import get_db
from ..deps import require_admin
from ..models import Site, User
from .sites import site_out

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/users")
def list_users(_admin: User = Depends(require_admin), db: Session = Depends(get_db)) -> dict:
    """Every user: id, email, role, created_at. Never the password hash (FR-ADMIN-01).

    The dict is built field by field, so a new column can never leak by accident.
    """
    users = db.scalars(select(User).order_by(User.id))
    data = [
        {"id": u.id, "email": u.email, "role": u.role, "created_at": u.created_at.isoformat()}
        for u in users
    ]
    return {"ok": True, "data": data}


@router.get("/sites")
def list_all_sites(_admin: User = Depends(require_admin), db: Session = Depends(get_db)) -> dict:
    """Every site of every user, shaped like GET /sites (FR-ADMIN-02)."""
    sites = db.scalars(select(Site).order_by(Site.id))
    return {"ok": True, "data": [site_out(s) for s in sites]}
