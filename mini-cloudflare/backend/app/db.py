"""Database connection (SRS §7.5, FR-DB-02). Owner: Ali (A2).

Routers get a session with:  db: Session = Depends(get_db)
"""
from collections.abc import Iterator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from .config import DATABASE_URL

# pool_pre_ping: test a pooled connection before using it (survives a Postgres restart).
# connect_timeout=3: give up after 3 s, so /health can answer "database: false" quickly.
engine = create_engine(DATABASE_URL, pool_pre_ping=True, connect_args={"connect_timeout": 3})

SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


class Base(DeclarativeBase):
    """Parent class of every table in models.py."""


def get_db() -> Iterator[Session]:
    """FastAPI dependency: one session per request, always closed afterwards."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    """Create missing tables (FR-DB-03). main.py calls this at startup.

    create_all() never changes a table that already exists.
    """
    from . import models  # noqa: F401  (registers User and Site on Base)

    Base.metadata.create_all(bind=engine)
