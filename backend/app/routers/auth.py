"""Auth routes: /auth/register, /auth/login, /auth/logout, /auth/change-password, /auth/me.

Owner: Ali (task A5, A6). Only the owner edits this file (SRS §9.3).
Write paths WITHOUT /api/v1: main.py adds that prefix when it includes this router.
"""
from fastapi import APIRouter

router = APIRouter(tags=["auth"])
