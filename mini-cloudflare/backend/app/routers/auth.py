"""Auth routes: /auth/register, /auth/login, /auth/logout, /auth/change-password, /auth/me.

Owner: Ali (task A5, A6). Only the owner edits this file (SRS §9.3).
Write paths WITHOUT /api/v1: main.py adds that prefix when it includes this router.

The login token lives only in the httpOnly cookie "token", never in a response body (FR-AUTH-03).
"""
from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ..config import COOKIE_SECURE, JWT_EXPIRE_MIN
from ..db import get_db
from ..deps import COOKIE_NAME, current_user
from ..models import User
from ..schemas_auth import ChangePasswordIn, LoginIn, RegisterIn, UserOut
from ..security import create_token, hash_password, verify_password

router = APIRouter(prefix="/auth", tags=["auth"])

# Same flags when setting and deleting, or the browser keeps the old cookie.
COOKIE_FLAGS = {"httponly": True, "secure": COOKIE_SECURE, "samesite": "strict", "path": "/"}

# bcrypt hash of a throwaway string: checked when the email is unknown, so an unknown
# email takes as long as a wrong password and timing does not reveal which emails exist.
_DUMMY_HASH = hash_password("not-a-real-password-just-for-timing")


def _user_data(user: User) -> dict:
    return UserOut.model_validate(user).model_dump()


@router.post("/register", status_code=status.HTTP_201_CREATED)
def register(body: RegisterIn, db: Session = Depends(get_db)) -> dict:
    """Create a user. The role is always "user"; admins come only from seed_admin.py (FR-AUTH-01)."""
    if db.scalar(select(User.id).where(User.email == body.email)) is not None:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail="Email already registered")

    user = User(email=body.email, password_hash=hash_password(body.password), role="user")
    db.add(user)
    try:
        db.commit()
    except IntegrityError:  # two registers with the same email at the same moment
        db.rollback()
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail="Email already registered")
    db.refresh(user)
    return {"ok": True, "data": _user_data(user)}


@router.post("/login")
def login(body: LoginIn, response: Response, db: Session = Depends(get_db)) -> dict:
    """Check the password and set the JWT cookie (FR-AUTH-02, FR-AUTH-03).

    Unknown email and wrong password get the same 401 message.
    """
    user = db.scalar(select(User).where(User.email == body.email))
    if user is None:
        verify_password(body.password, _DUMMY_HASH)
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, detail="Wrong email or password")
    if not verify_password(body.password, user.password_hash):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, detail="Wrong email or password")

    token = create_token(user.id, user.role)
    response.set_cookie(COOKIE_NAME, token, max_age=JWT_EXPIRE_MIN * 60, **COOKIE_FLAGS)
    return {"ok": True, "data": _user_data(user)}


@router.post("/logout")
def logout(response: Response, _user: User = Depends(current_user)) -> dict:
    """Needs a login; tells the browser to delete the cookie (FR-AUTH-05)."""
    response.delete_cookie(COOKIE_NAME, **COOKIE_FLAGS)
    return {"ok": True, "data": {"message": "Logged out"}}


@router.post("/change-password")
def change_password(
    body: ChangePasswordIn,
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
) -> dict:
    """Needs a login and the right old password (400 if wrong); saves a new bcrypt hash (FR-AUTH-06)."""
    if not verify_password(body.old_password, user.password_hash):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail="Wrong old password")
    user.password_hash = hash_password(body.new_password)
    db.commit()
    return {"ok": True, "data": {"message": "Password changed"}}


@router.get("/me")
def me(user: User = Depends(current_user)) -> dict:
    """The logged-in user's id, email and role; 401 without a valid cookie (FR-AUTH-07)."""
    return {"ok": True, "data": _user_data(user)}
