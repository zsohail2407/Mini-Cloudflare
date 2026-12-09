"""Request and response bodies for /sites, /records and /admin/sites (FR-SITE-01, FR-SITE-05, FR-SITE-07).

Owner: Zainab (task G2). Only the owner edits this file (SRS §9.3).

A body that fails these checks never reaches the route: main.py turns
Pydantic's 422 into 400 "Invalid input: <field>".

    SiteCreate  POST /sites body         name, slug, origin_url, origin_secret
    SiteUpdate  PATCH /sites/{id} body   name and settings only (all optional)
    SiteOut     every site in "data"     decrypted URL, masked secret
"""
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator

SLUG_PATTERN = r"^[a-z0-9-]{3,40}$"


def mask_secret(secret: str) -> str:
    """"s3cret-value-1234" -> "****1234". The full secret never leaves the API (FR-SITE-07)."""
    return "****" + secret[-4:]


class SiteCreate(BaseModel):
    # extra="forbid": a field we do not know (for example "owner_id") is a 400, not silently ignored.
    model_config = ConfigDict(extra="forbid")

    name: str = Field(min_length=1, max_length=80)
    slug: str = Field(pattern=SLUG_PATTERN)
    origin_url: str = Field(min_length=8, max_length=2048)
    origin_secret: str = Field(min_length=8, max_length=128)

    @field_validator("name")
    @classmethod
    def name_not_blank(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("must not be blank")
        return value

    @field_validator("origin_url")
    @classmethod
    def http_or_https(cls, value: str) -> str:
        """Only http:// or https:// with a host after it. ftp://x, javascript:... are rejected."""
        lower = value.lower()
        for scheme in ("http://", "https://"):
            if lower.startswith(scheme) and len(value) > len(scheme):
                return value
        raise ValueError("must start with http:// or https://")


class SiteUpdate(BaseModel):
    """PATCH changes only the name and the settings (FR-SITE-05).

    slug, origin_url and origin_secret are not here, so sending them is a 400 (extra="forbid").
    Every field is optional; only the fields that were sent are changed.
    """

    model_config = ConfigDict(extra="forbid")

    name: str | None = Field(default=None, min_length=1, max_length=80)
    cache_enabled: bool | None = None
    cache_ttl_s: int | None = Field(default=None, ge=0, le=86400)
    rate_limit_per_min: int | None = Field(default=None, ge=1, le=10000)

    @field_validator("name")
    @classmethod
    def name_not_blank(cls, value: str | None) -> str | None:
        if value is None:
            raise ValueError("must not be null")
        value = value.strip()
        if not value:
            raise ValueError("must not be blank")
        return value

    @field_validator("cache_enabled", "cache_ttl_s", "rate_limit_per_min", mode="before")
    @classmethod
    def no_null(cls, value):
        # The columns are NOT NULL, so {"cache_ttl_s": null} is bad input, not "leave it alone".
        if value is None:
            raise ValueError("must not be null")
        return value


class SiteOut(BaseModel):
    """One site as the API shows it (SRS §5.4). Built by sites.site_out(), never straight from the row."""

    id: int
    name: str
    slug: str
    origin_url: str  # decrypted
    origin_secret: str  # masked: "****" + last 4
    cache_enabled: bool
    cache_ttl_s: int
    rate_limit_per_min: int
    status: str
    created_at: datetime
