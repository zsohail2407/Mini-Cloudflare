"""Sites CRUD and the /records alias (Fernet-encrypted origin URL and secret).

Owner: Zainab (task G4). Only the owner edits this file (SRS §9.3).
Write paths WITHOUT /api/v1: main.py adds that prefix when it includes this router.
"""
from fastapi import APIRouter

router = APIRouter(tags=["sites"])
