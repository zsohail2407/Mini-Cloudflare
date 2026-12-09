"""Tables users and sites (SRS §5.7, interface I-05). Owner: Ali (A2).

Every column is NOT NULL. Defaults are set both in Python and in the database,
so rows inserted by hand in psql (Zainab's G3) get them too.
"""
from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, Text, func, true
from sqlalchemy.orm import Mapped, mapped_column

from .db import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    email: Mapped[str] = mapped_column(String(254), unique=True)  # stored lower-case
    password_hash: Mapped[str] = mapped_column(String(60))  # bcrypt, starts with $2b$
    role: Mapped[str] = mapped_column(String(10), default="user", server_default="user")  # "user" or "admin"
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class Site(Base):
    __tablename__ = "sites"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    name: Mapped[str] = mapped_column(String(80))
    slug: Mapped[str] = mapped_column(String(40), unique=True)
    origin_url_enc: Mapped[str] = mapped_column(Text)  # Fernet ciphertext
    origin_secret_enc: Mapped[str] = mapped_column(Text)  # Fernet ciphertext
    # Unused in Phase 1, added now because create_all() never alters a table later.
    cache_enabled: Mapped[bool] = mapped_column(Boolean, default=True, server_default=true())
    cache_ttl_s: Mapped[int] = mapped_column(Integer, default=60, server_default="60")
    rate_limit_per_min: Mapped[int] = mapped_column(Integer, default=60, server_default="60")
    status: Mapped[str] = mapped_column(String(10), default="active", server_default="active")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
