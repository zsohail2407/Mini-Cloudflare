"""Settings read from backend/.env (SRS §7.3). Owner: Ali (A2).

The app stops with a clear message if a secret is missing (FR-SEC-01).
Secret values are never printed.
"""
import os
from pathlib import Path

from cryptography.fernet import Fernet
from dotenv import load_dotenv

# backend/.env, found from this file's location, so it works from any folder
# (uvicorn in backend/, seed_admin.py in scripts/).
ENV_FILE = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(ENV_FILE)


def _stop(message: str) -> None:
    raise SystemExit(f"Config error: {message}\n  File: {ENV_FILE}\n  See backend/.env.example and SRS §7.3.")


def _required(name: str) -> str:
    value = os.getenv(name, "").strip()
    if not value:
        _stop(f"{name} is missing or empty in .env")
    return value


DATABASE_URL = _required("DATABASE_URL")
if "<" in DATABASE_URL:
    _stop("DATABASE_URL still has a <placeholder>; put in your real minicf password")

JWT_SECRET = _required("JWT_SECRET")
if len(JWT_SECRET) < 32:
    _stop("JWT_SECRET is too short; generate one with secrets.token_urlsafe(48)")

FERNET_KEY = _required("FERNET_KEY")
try:
    Fernet(FERNET_KEY)
except ValueError:
    _stop("FERNET_KEY is not a valid Fernet key; generate one with Fernet.generate_key()")

try:
    JWT_EXPIRE_MIN = int(os.getenv("JWT_EXPIRE_MIN", "30"))
except ValueError:
    _stop("JWT_EXPIRE_MIN must be a whole number of minutes")

COOKIE_SECURE = os.getenv("COOKIE_SECURE", "false").strip().lower() == "true"

# Not secret. Used by /health and /whoami; falls back to loopback if unset.
SERVER_IP = os.getenv("SERVER_IP", "").strip() or "127.0.0.1"

# Only scripts/seed_admin.py needs these, so they are checked there, not here.
ADMIN_EMAIL = os.getenv("ADMIN_EMAIL", "").strip().lower()
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "")
