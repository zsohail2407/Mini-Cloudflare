"""GET /health: hostname, SERVER_IP and database true/false.

Owner: Zainab (task G5). Only the owner edits this file (SRS §9.3).
Write paths WITHOUT /api/v1: main.py adds that prefix when it includes this router.
"""
from fastapi import APIRouter

router = APIRouter(tags=["health"])
