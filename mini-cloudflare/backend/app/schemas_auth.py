"""Request and response bodies for /auth (FR-API-07, I-02). Owner: Ali (A5, A6).

A body that fails these checks never reaches the route: main.py turns it into
400 "Invalid input: <field>".
"""
from pydantic import BaseModel, EmailStr, field_validator

from .security import BCRYPT_MAX_BYTES

PASSWORD_MIN = 8


def check_new_password(value: str) -> str:
    """8-72 characters, and at most 72 bytes so bcrypt never cuts it (FR-AUTH-01)."""
    if len(value) < PASSWORD_MIN or len(value.encode("utf-8")) > BCRYPT_MAX_BYTES:
        raise ValueError(f"must be {PASSWORD_MIN}-{BCRYPT_MAX_BYTES} characters")
    return value


class RegisterIn(BaseModel):
    email: EmailStr
    password: str

    @field_validator("email")
    @classmethod
    def lower_email(cls, value: str) -> str:
        return value.lower()

    @field_validator("password")
    @classmethod
    def password_length(cls, value: str) -> str:
        return check_new_password(value)


class LoginIn(BaseModel):
    email: EmailStr
    password: str  # no length rule here: a wrong length is just a wrong password (401)

    @field_validator("email")
    @classmethod
    def lower_email(cls, value: str) -> str:
        return value.lower()


class ChangePasswordIn(BaseModel):
    old_password: str  # no length rule: a wrong old password is a 400 from the route
    new_password: str

    @field_validator("new_password")
    @classmethod
    def password_length(cls, value: str) -> str:
        return check_new_password(value)


class UserOut(BaseModel):
    """What register, login and /auth/me put in "data". Never the hash."""

    id: int
    email: str
    role: str

    model_config = {"from_attributes": True}
