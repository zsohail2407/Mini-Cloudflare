"""Security helpers: bcrypt, JWT and Fernet (SRS §7.5, interface I-03). Owner: Ali (A3).

The six agreed functions:
    hash_password(plain) -> str          verify_password(plain, hashed) -> bool
    create_token(user_id, role) -> str   decode_token(token) -> dict
    encrypt_text(plain) -> str           decrypt_text(cipher) -> str

Errors (agreed in I-03, callers catch them):
    decode_token  -> jwt.InvalidTokenError (also covers an expired token)
    decrypt_text  -> cryptography.fernet.InvalidToken (wrong key or damaged text)
    hash_password -> ValueError if the password is over 72 bytes (bcrypt's limit)
"""
from datetime import datetime, timedelta, timezone

import bcrypt
import jwt
from cryptography.fernet import Fernet

from .config import FERNET_KEY, JWT_EXPIRE_MIN, JWT_SECRET

JWT_ALGORITHM = "HS256"
BCRYPT_MAX_BYTES = 72  # bcrypt ignores or rejects anything past 72 bytes

_fernet = Fernet(FERNET_KEY)


# ---- Passwords (bcrypt) -------------------------------------------------------

def hash_password(plain: str) -> str:
    """Salted one-way hash. The result starts with $2b$ and is 60 characters (FR-SEC-04)."""
    data = plain.encode("utf-8")
    if len(data) > BCRYPT_MAX_BYTES:
        raise ValueError(f"Password is longer than {BCRYPT_MAX_BYTES} bytes")
    return bcrypt.hashpw(data, bcrypt.gensalt()).decode("ascii")


def verify_password(plain: str, hashed: str) -> bool:
    """True only if plain matches the stored hash. Never raises."""
    try:
        return bcrypt.checkpw(plain.encode("utf-8"), hashed.encode("ascii"))
    except ValueError:  # password over 72 bytes, or a damaged hash
        return False


# ---- Login tokens (JWT, HS256) -----------------------------------------------

def create_token(user_id: int, role: str) -> str:
    """Signed (not encrypted) token: anyone can read the claims, only we can sign them."""
    now = datetime.now(timezone.utc)
    claims = {
        "sub": str(user_id),
        "role": role,
        "iat": now,
        "exp": now + timedelta(minutes=JWT_EXPIRE_MIN),
    }
    return jwt.encode(claims, JWT_SECRET, algorithm=JWT_ALGORITHM)


def decode_token(token: str) -> dict:
    """Check signature and expiry, return the claims. Raises jwt.InvalidTokenError."""
    return jwt.decode(
        token,
        JWT_SECRET,
        algorithms=[JWT_ALGORITHM],  # fixed list: refuses "alg": "none" and other tricks
        options={"require": ["sub", "role", "iat", "exp"]},
    )


# ---- Site URL and secret (Fernet) --------------------------------------------

def encrypt_text(plain: str) -> str:
    """Encrypt for the *_enc columns. Same input gives different output each time."""
    return _fernet.encrypt(plain.encode("utf-8")).decode("ascii")


def decrypt_text(cipher: str) -> str:
    """Decrypt a *_enc value. Raises cryptography.fernet.InvalidToken on a wrong key."""
    return _fernet.decrypt(cipher.encode("ascii")).decode("utf-8")
