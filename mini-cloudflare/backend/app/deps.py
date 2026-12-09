"""Login and role checks for routes (FR-ROLE-01, FR-ROLE-02, I-03). Owner: Ali (A3).

Use in a router:
    def my_route(user: User = Depends(current_user)): ...     # any logged-in user, else 401
    def admin_route(user: User = Depends(require_admin)): ... # admins only, else 401 / 403

require_admin runs current_user first, so a missing login is always 401 before 403.
"""
import jwt
from fastapi import Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from .db import get_db
from .models import User
from .security import decode_token

COOKIE_NAME = "token"


def _not_logged_in() -> HTTPException:
    # One message for every 401 reason, so the client learns nothing extra.
    return HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not logged in")


def current_user(request: Request, db: Session = Depends(get_db)) -> User:
    """Read the cookie, check signature and expiry, load the user. Any failure is 401."""
    token = request.cookies.get(COOKIE_NAME)
    if not token:
        raise _not_logged_in()
    try:
        claims = decode_token(token)
        user_id = int(claims["sub"])
    except (jwt.InvalidTokenError, KeyError, ValueError):
        raise _not_logged_in()

    user = db.get(User, user_id)
    if user is None:  # token is valid but the user was deleted
        raise _not_logged_in()
    return user


def require_admin(user: User = Depends(current_user)) -> User:
    """403 for anyone who is not an admin.

    The role comes from the database, not from the token, so a demoted admin
    loses access at once instead of when their token expires.
    """
    if user.role != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin only")
    return user
