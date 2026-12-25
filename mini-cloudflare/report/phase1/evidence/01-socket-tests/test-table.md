# Socket tests 1–4: results

Server laptop: Windows 11, LAN IP `192.168.100.230`. Partner device: Android phone (Termux), LAN IP `192.168.100.229`, same home Wi-Fi. Port 9000.

| Test | Server binds to | Client runs on | Client connects to | Expected | What we got | Pass |
|---|---|---|---|---|---|---|
| 1 | `127.0.0.1` | Same laptop | `127.0.0.1` | Connected, LOCAL, client IP `127.0.0.1` | `LOCAL (server saw you as 127.0.0.1:60740)` | ✅ |
| 2 | `127.0.0.1` | Phone | `192.168.100.230` | Connection refused | Phone: `FAILED: timed out`. Laptop to its own LAN IP: `CONNECTION REFUSED` | ✅ |
| 3 | `0.0.0.0` | Same laptop | `192.168.100.230` | Connected, LOCAL, client IP = own LAN IP | `LOCAL (server saw you as 192.168.100.230:57789)` | ✅ |
| 4 | `0.0.0.0` | Phone | `192.168.100.230` | Connected, REMOTE, client IP = phone's IP | `REMOTE (server saw you as 192.168.100.229:51302)` | ✅ |

**Test 2 note:** on Windows the phone gets a timeout instead of "refused". Windows Defender Firewall drops packets to a port nothing is listening on (stealth mode) instead of answering with a TCP reset. Nothing accepted the connection either way, because the server only listened on `127.0.0.1`. From the laptop itself (no firewall in the way) the same connection to the LAN IP is refused straight away.

## Live connection (T-05)

While the phone held a connection open (`client.py 192.168.100.230 --hold 30`), `netstat -an | grep 9000` showed:

```
TCP    0.0.0.0:9000           0.0.0.0:0              LISTENING     <- listening socket
TCP    192.168.100.230:9000   192.168.100.229:46446  ESTABLISHED   <- connected socket
```

The ESTABLISHED line is the 4-tuple of that TCP connection: server IP `192.168.100.230`, server port `9000`, client IP `192.168.100.229`, client port `46446`.

Files: `T0X-*-console.txt/.png` and `T0X-phone.jpg` in this folder; `02-connections/T05-netstat-9000.*`.
