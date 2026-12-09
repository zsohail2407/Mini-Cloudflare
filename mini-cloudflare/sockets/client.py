"""Socket client: connect to server.py, send a message, print the reply. Owner: Zoha (Z2).

Usage:
    python sockets/client.py <server_ip> --msg hi
    python sockets/client.py <server_ip> --hold 30     # keep the connection open 30 s (for ss/netstat)
    python sockets/client.py <server_ip> [--port 9000] [--msg TEXT] [--hold SECONDS]

Works on a laptop and on a phone (Termux / a-Shell): standard library only.
"""
import argparse
import socket
import sys
import time

PORT = 9000
TIMEOUT_S = 5  # give up after 5 seconds (NFR-REL-03)


def main() -> int:
    parser = argparse.ArgumentParser(description="Socket test client")
    parser.add_argument("ip", help="server IP address")
    parser.add_argument("--port", type=int, default=PORT)
    parser.add_argument("--msg", default="hello", help="text to send")
    parser.add_argument("--hold", type=int, default=0, help="seconds to keep the connection open")
    args = parser.parse_args()

    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(TIMEOUT_S)
    try:
        sock.connect((args.ip, args.port))
        local_ip, local_port = sock.getsockname()
        print(f"CONNECTED {local_ip}:{local_port} -> {args.ip}:{args.port}")
        sock.sendall(args.msg.encode("utf-8")[:1024])
        reply = sock.recv(1024).decode("utf-8", errors="replace").strip()
        print(f"REPLY: {reply}")
        if args.hold > 0:
            print(f"Holding the connection open for {args.hold} s (run ss/netstat now)...", flush=True)
            time.sleep(args.hold)
        return 0
    except ConnectionRefusedError:
        print(f"CONNECTION REFUSED by {args.ip}:{args.port}")
        return 1
    except OSError as err:  # timeout, network unreachable, bad address ...
        print(f"FAILED: {err}")
        return 1
    finally:
        sock.close()


if __name__ == "__main__":
    sys.exit(main())
