"""The FastAPI app: one JSON shape, 422 -> 400, error handlers, all routers. Owner: Ali (A4).

Run from backend/:
    uvicorn app.main:app --host 0.0.0.0 --port 8000      # docs at http://127.0.0.1:8000/docs

Every reply uses one of two shapes (SRS §5.4, I-02):
    success: {"ok": true,  "data": ...}                    (routers build this themselves)
    error:   {"ok": false, "error": {"code": 400, "message": "Invalid input: slug"}}
The handlers below turn every error into the second shape, so routers just raise
HTTPException(status_code, detail="Short message").

This is the only file that includes the routers, so nobody else edits it (SRS §9.3).
"""
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from .db import init_db
from .routers import admin, auth, health, sites, whoami

API_PREFIX = "/api/v1"

log = logging.getLogger("uvicorn.error")


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()  # create missing tables (FR-DB-03)
    yield


app = FastAPI(title="Mini Cloudflare API", version="1.0", lifespan=lifespan)


# ---- Error shape (FR-API-03, FR-API-04) ---------------------------------------

def error_response(code: int, message: str, headers: dict | None = None) -> JSONResponse:
    return JSONResponse(
        status_code=code,
        content={"ok": False, "error": {"code": code, "message": message}},
        headers=headers,
    )


def _field_name(loc: tuple) -> str:
    """("body", "email") -> "email"; ("body", 1) or ("body",) -> "body" (missing or broken JSON)."""
    parts = [p for p in loc if isinstance(p, str) and p not in ("body", "query", "path", "header", "cookie")]
    if parts:
        return ".".join(parts)
    return str(loc[0]) if loc else "body"


@app.exception_handler(RequestValidationError)
async def validation_error(_request: Request, exc: RequestValidationError) -> JSONResponse:
    """FastAPI's 422 becomes 400 with "Invalid input: <field>" (first bad field)."""
    errors = exc.errors()
    field = _field_name(tuple(errors[0].get("loc", ()))) if errors else "body"
    return error_response(400, f"Invalid input: {field}")


@app.exception_handler(StarletteHTTPException)
async def http_error(_request: Request, exc: StarletteHTTPException) -> JSONResponse:
    """Every HTTPException a router raises, plus 404 for an unknown path or method."""
    if exc.status_code == 405:
        # Wrong method on a real path: we use only 200/201/400/401/403/404/500 (FR-API-05).
        return error_response(404, "Not found")
    message = exc.detail if isinstance(exc.detail, str) else str(exc.detail)
    if exc.status_code == 404 and message == "Not Found":
        message = "Not found"
    return error_response(exc.status_code, message, getattr(exc, "headers", None))


@app.exception_handler(Exception)
async def server_error(request: Request, exc: Exception) -> JSONResponse:
    """Any crash: the trace goes to the server log, never to the client."""
    log.error("Unhandled error on %s %s", request.method, request.url.path, exc_info=exc)
    return error_response(500, "Internal server error")


# ---- Routers (FR-API-01) ------------------------------------------------------
# Routers write paths without /api/v1; it is added here once.

for module in (auth, sites, admin, health, whoami):
    app.include_router(module.router, prefix=API_PREFIX)
