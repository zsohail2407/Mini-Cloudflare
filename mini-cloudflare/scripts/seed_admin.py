"""Create the first admin from ADMIN_EMAIL / ADMIN_PASSWORD in backend/.env (FR-ROLE-03). Owner: Ali (A4).

Run from backend/ with the venv active:
    python ../scripts/seed_admin.py

Safe to run again: it never makes a second admin and never crashes on an existing one.
    - no user with that email   -> creates it with role "admin"
    - user exists as "user"      -> promotes it to "admin" (password unchanged)
    - user exists as "admin"     -> does nothing
The password is never printed.
"""
import sys
from pathlib import Path

# Make "import app" work from any folder: add backend/ to the import path.
BACKEND = Path(__file__).resolve().parent.parent / "backend"
sys.path.insert(0, str(BACKEND))

from sqlalchemy import select  # noqa: E402

from app.config import ADMIN_EMAIL, ADMIN_PASSWORD  # noqa: E402
from app.db import SessionLocal, init_db  # noqa: E402
from app.models import User  # noqa: E402
from app.security import hash_password  # noqa: E402


def main() -> int:
    if not ADMIN_EMAIL or "@" not in ADMIN_EMAIL:
        print("Seed error: ADMIN_EMAIL is missing or not an email in backend/.env")
        return 1
    if not 8 <= len(ADMIN_PASSWORD) <= 72:
        print("Seed error: ADMIN_PASSWORD must be 8-72 characters (FR-AUTH-01)")
        return 1

    init_db()  # tables may not exist yet if the server never ran
    with SessionLocal() as db:
        user = db.scalar(select(User).where(User.email == ADMIN_EMAIL))
        if user is None:
            db.add(User(email=ADMIN_EMAIL, password_hash=hash_password(ADMIN_PASSWORD), role="admin"))
            db.commit()
            print(f"Created admin {ADMIN_EMAIL}")
        elif user.role != "admin":
            user.role = "admin"
            db.commit()
            print(f"Promoted existing user {ADMIN_EMAIL} to admin (password unchanged)")
        else:
            print(f"Admin {ADMIN_EMAIL} already exists, nothing to do")
    return 0


if __name__ == "__main__":
    sys.exit(main())
