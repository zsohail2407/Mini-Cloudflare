"""Sites CRUD and the /records alias (Fernet-encrypted origin URL and secret).

Owner: Zainab (task G4). Only the owner edits this file (SRS §9.3).
Write paths WITHOUT /api/v1: main.py adds that prefix when it includes this router.

    POST   /sites            create (201)                  FR-SITE-01
    GET    /sites, /records  my sites; ?all=true admin only FR-SITE-02, FR-SITE-03
    GET    /sites/{id}       one site                      FR-SITE-04
    PATCH  /sites/{id}       name and settings only        FR-SITE-05
    DELETE /sites/{id}       delete                        FR-SITE-06

Ownership rule (404, not 403): a site that does not exist and a site that belongs to
someone else get the same "Site not found", so a user cannot find out which ids exist.
Admins may see and change any site.

Encryption (FR-SEC-03): origin_url and origin_secret are encrypted with encrypt_text()
before they reach the database, and decrypted only here, in site_out().
The secret is never sent back in full, only "****" + its last 4 characters.
"""
import logging

from cryptography.fernet import InvalidToken
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ..db import get_db
from ..deps import current_user
from ..models import Site, User
from ..schemas_sites import SiteCreate, SiteOut, SiteUpdate, mask_secret
from ..security import decrypt_text, encrypt_text

router = APIRouter(tags=["sites"])

log = logging.getLogger("uvicorn.error")

CANNOT_DECRYPT = "(cannot decrypt)"


# ---- Helpers (admin.py reuses site_out) --------------------------------------

def _decrypt_or_mark(cipher: str, site_id: int) -> str | None:
    """Decrypt one *_enc value. A row made with another FERNET_KEY gives None instead of a 500."""
    try:
        return decrypt_text(cipher)
    except (InvalidToken, ValueError):
        log.warning("Site %s: could not decrypt (was FERNET_KEY changed?)", site_id)
        return None


def site_out(site: Site) -> dict:
    """Turn a database row into the JSON the API sends (SiteOut): URL decrypted, secret masked."""
    url = _decrypt_or_mark(site.origin_url_enc, site.id)
    secret = _decrypt_or_mark(site.origin_secret_enc, site.id)
    return SiteOut(
        id=site.id,
        name=site.name,
        slug=site.slug,
        origin_url=url if url is not None else CANNOT_DECRYPT,
        origin_secret=mask_secret(secret) if secret is not None else CANNOT_DECRYPT,
        cache_enabled=site.cache_enabled,
        cache_ttl_s=site.cache_ttl_s,
        rate_limit_per_min=site.rate_limit_per_min,
        status=site.status,
        created_at=site.created_at,
    ).model_dump(mode="json")


def _site_not_found() -> HTTPException:
    return HTTPException(status.HTTP_404_NOT_FOUND, detail="Site not found")


def get_site_for(site_id: int, user: User, db: Session) -> Site:
    """The site if it exists AND the user owns it (or is admin). Otherwise 404 (FR-SITE-04)."""
    site = db.get(Site, site_id)
    if site is None or (site.owner_id != user.id and user.role != "admin"):
        raise _site_not_found()
    return site


# ---- Routes -------------------------------------------------------------------

@router.post("/sites", status_code=status.HTTP_201_CREATED)
def create_site(body: SiteCreate, user: User = Depends(current_user), db: Session = Depends(get_db)) -> dict:
    """Add a site owned by the caller. A duplicate slug is 400 (FR-SITE-01)."""
    if db.scalar(select(Site.id).where(Site.slug == body.slug)) is not None:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail="Slug already taken")

    site = Site(
        owner_id=user.id,
        name=body.name,
        slug=body.slug,
        origin_url_enc=encrypt_text(body.origin_url),
        origin_secret_enc=encrypt_text(body.origin_secret),
    )
    db.add(site)
    try:
        db.commit()
    except IntegrityError:  # two creates with the same slug at the same moment
        db.rollback()
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail="Slug already taken")
    db.refresh(site)  # loads created_at and the database defaults
    return {"ok": True, "data": site_out(site)}


@router.get("/sites")
@router.get("/records")  # FR-SITE-03: same handler, so /records always matches /sites
def list_sites(
    all: bool = Query(False, description="Admins only: every user's sites"),
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
) -> dict:
    """The caller's own sites. ?all=true lists every site, admins only (403 otherwise)."""
    query = select(Site).order_by(Site.id)
    if all:
        if user.role != "admin":
            raise HTTPException(status.HTTP_403_FORBIDDEN, detail="Admin only")
    else:
        query = query.where(Site.owner_id == user.id)
    return {"ok": True, "data": [site_out(s) for s in db.scalars(query)]}


@router.get("/sites/{site_id}")
def get_site(site_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)) -> dict:
    return {"ok": True, "data": site_out(get_site_for(site_id, user, db))}


@router.patch("/sites/{site_id}")
def update_site(
    site_id: int, body: SiteUpdate, user: User = Depends(current_user), db: Session = Depends(get_db)
) -> dict:
    """Change only the fields that were sent (name, cache_enabled, cache_ttl_s, rate_limit_per_min)."""
    site = get_site_for(site_id, user, db)
    for field, value in body.model_dump(exclude_unset=True).items():
        setattr(site, field, value)
    db.commit()
    db.refresh(site)
    return {"ok": True, "data": site_out(site)}


@router.delete("/sites/{site_id}")
def delete_site(site_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)) -> dict:
    site = get_site_for(site_id, user, db)
    db.delete(site)
    db.commit()
    return {"ok": True, "data": {"id": site_id}}
