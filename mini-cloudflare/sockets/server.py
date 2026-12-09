"""TCP server on port 9000 that tells each client LOCAL or REMOTE. Owner: Zoha (Z2).

Usage (run from mini-cloudflare/):
    python sockets/server.py 127.0.0.1      # tests 1 and 2: loopback only
    python sockets/server.py 0.0.0.0        # tests 3 and 4: every interface
    python sockets/server.py [bind_address] [--port 9000]

Reply format (SRS §5.4):  LOCAL (server saw you as 127.0.0.1:53122)\\n
LOCAL rule (SRS §5.6): client IP starts with 127. OR is one of this machine's own addresses.
"""
import argparse
import socket
import threading

PORT = 9000


def is_local(ip: str) -> bool:
    """True for loopback, or for any address that belongs to this machine.

    The UDP trick: you can only bind() a socket to an address that one of YOUR
    network interfaces owns. If bind works, the IP is ours; otherwise it is another machine.
    """
    if ip.startswith("127."):
        return True
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.bind((ip, 0))
        return True
    except OSError:
        return False


def handle_client(conn: socket.socket, addr: tuple) -> None:
    """One thread per client (FR-SOCK-04). Stays open until the client closes."""
    ip, port = addr[0], addr[1]
    verdict = "LOCAL" if is_local(ip) else "REMOTE"
    try:
        with conn:
            while True:
                data = conn.recv(1024)
                if not data:  # client closed (FIN)
                    break
                text = data.decode("utf-8", errors="replace").strip()
                print(f"  {ip}:{port} sent: {text!r}  -> {verdict}", flush=True)
                conn.sendall(f"{verdict} (server saw you as {ip}:{port})\n".encode())
    except OSError as err:  # reset by peer etc: never crash the server (NFR-REL-02)
        print(f"  {ip}:{port} error: {err}", flush=True)
    print(f"closed {ip}:{port}", flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="LOCAL/REMOTE socket server")
    parser.add_argument("host", nargs="?", default="0.0.0.0", help="bind address (default 0.0.0.0)")
    parser.add_argument("--port", type=int, default=PORT)
    args = parser.parse_args()

    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((args.host, args.port))
    server.listen()
    # Wake up every second so Ctrl+C works on Windows (a blocking accept() ignores it there).
    server.settimeout(1.0)
    print(f"Listening on {args.host}:{args.port} (Ctrl+C to stop)", flush=True)

    try:
        while True:
            try:
                conn, addr = server.accept()  # returns a NEW connected socket
            except socket.timeout:
                continue
            conn.settimeout(None)  # the connected socket waits as long as the client needs
            print(f"connection from {addr[0]}:{addr[1]}", flush=True)
            threading.Thread(target=handle_client, args=(conn, addr), daemon=True).start()
    except KeyboardInterrupt:
        print("\nstopped")
    finally:
        server.close()


if __name__ == "__main__":
    main()
