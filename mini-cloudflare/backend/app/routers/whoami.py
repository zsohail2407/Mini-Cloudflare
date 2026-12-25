"""GET /whoami: client IP, server IP and local/remote verdict.

Owner: Zoha (task Z4). Phase 2: Ali adds x_real_ip and x_forwarded_for (task A11).
Write paths WITHOUT /api/v1: main.py adds that prefix when it includes this router.
"""
import logging
import socket

from fastapi import APIRouter, Request

from ..config import SERVER_IP

router = APIRouter(tags=["whoami"])

log = logging.getLogger("uvicorn.error")


def is_local(ip: str) -> bool:
    """Same LOCAL rule as sockets/server.py (FR-WHO-02, SRS §5.6).

    LOCAL = loopback (127.x), or an address that belongs to this machine.
    You can only bind() a socket to an address one of your own interfaces owns,
    so a successful UDP bind means "this IP is ours".
    """
    if ip.startswith("127.") or ip == "::1":
        return True
    try:
        family = socket.AF_INET6 if ":" in ip else socket.AF_INET
        with socket.socket(family, socket.SOCK_DGRAM) as s:
            s.bind((ip, 0))
        return True
    except OSError:
        return False


@router.get("/whoami")
def whoami(request: Request):
    client_ip = request.client.host if request.client else "unknown"
    # The verdict uses only the TCP address. Anyone can fake these two headers,
    # so we show them but never trust them (FR-WHO-03).
    verdict = "local" if is_local(client_ip) else "remote"
    x_real_ip = request.headers.get("x-real-ip")
    x_forwarded_for = request.headers.get("x-forwarded-for")
    log.info("whoami client=%s x-real-ip=%s", client_ip, x_real_ip)
    return {
        "ok": True,
        "data": {
            "client_ip": client_ip,
            "server_ip": SERVER_IP,
            "verdict": verdict,
            "x_real_ip": x_real_ip,
            "x_forwarded_for": x_forwarded_for,
        },
    }
