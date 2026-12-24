# Mini Cloudflare: Phase 1 Report

Computer Networks Project 01, Phase 1: Backend, Database & Sockets
Group 23

- Ali Zafar Awan (BSCS25042): backend core and authentication
- Zainab Tariq (BSCS25086): database, encryption, sites and status codes
- Zoha Sohail (BSCS25020): sockets, whoami and testing

## Introduction

Mini Cloudflare will eventually be a reverse proxy that sits in front of websites. In Phase 1 we built what it needs underneath: a FastAPI backend on port 8000 with register/login (JWT in a cookie), user and admin roles, and "sites" whose origin URL and secret are stored encrypted in PostgreSQL. We also wrote a small socket program on port 9000 that tells whether a client is connecting from the same PC (LOCAL) or from another device (REMOTE).

We worked from three different homes, so each of us ran everything on our own laptop with our own database and keys. For the tests that need a second device, we used our own phones on the same home Wi-Fi as the partner device.

The report has three parts, one per member. All evidence paths are inside report/phase1/evidence/. Lines starting with "Screenshot:" say which picture from report/phase1/evidence/ goes there.

Contents:

- Part 1: Backend core and authentication (Ali)
- Part 2: Database, encryption, sites and status codes (Zainab)
- Part 3: Sockets, whoami and testing (Zoha)

---

## Part 1: Backend core and authentication

Ali Zafar Awan (BSCS25042)

This part covers the backend setup, the REST format every route uses, the login flow, the JWT and the cookie that carries it, the final integration check on main, and the weaknesses we know about.

### 1.1 Backend setup

What we used (versions on my test laptop):

- **Language:** Python 3.14.4
- **Web framework:** FastAPI 0.166.0 on uvicorn 0.56.0, port 8000
- **Database access:** SQLAlchemy 2.1.10 (ORM) and psycopg2-binary 2.9.13, talking to PostgreSQL 18.7 on 127.0.0.1:5432
- **Validation:** Pydantic 2.14.4 (with email-validator)
- **Security:** PyJWT 2.15.1 (HS256), bcrypt 5.1.0, cryptography 51.0.1 (Fernet), python-dotenv

The backend lives in backend/app/. I wrote the core files and the auth routes, and Zainab and Zoha plugged their routers into this core.

- **config.py** reads backend/.env with python-dotenv. If DATABASE_URL, JWT_SECRET or FERNET_KEY is missing, too short or invalid, it stops the app with a clear message, and it never prints the value.
- **db.py** creates the engine with pool_pre_ping=True and a 3 second connect timeout, and get_db() gives each request one session and always closes it. The short timeout is what lets /health say database: false quickly.
- **models.py** has the two tables: users (email, bcrypt password_hash, role) and sites (origin URL and secret stored as Fernet ciphertext).
- **security.py** has the six shared helpers: hash_password, verify_password, create_token, decode_token, encrypt_text and decrypt_text.
- **deps.py** has current_user (cookie, then JWT, then user, otherwise 401) and require_admin (role check, otherwise 403).
- **main.py** creates the app, creates missing tables at startup, adds the error handlers and mounts every router under /api/v1.
- **schemas_auth.py and routers/auth.py** are register, login, logout, change password and /auth/me.
- **scripts/seed_admin.py** creates the first admin from ADMIN_EMAIL and ADMIN_PASSWORD. It's safe to run again.

The server runs with uvicorn app.main:app --host 0.0.0.0 --port 8000. 0.0.0.0 means "accept connections on every network interface", so a phone on the same Wi-Fi can reach the API (we need that for /whoami remote). The database is the opposite: Postgres only listens on 127.0.0.1, so only the backend on the same laptop can reach it.

Secrets: every secret is in backend/.env, which has been git-ignored since the first commit. Only backend/.env.example is committed, with empty values. Each of us generated our own JWT_SECRET and FERNET_KEY.

### 1.2 REST format

All routes start with /api/v1, and every reply has one of two JSON shapes, so a client only has to check ok:

```json
{ "ok": true,  "data": { "id": 7, "email": "user1@test.com", "role": "user" } }
{ "ok": false, "error": { "code": 401, "message": "Not logged in" } }
```

Three exception handlers in main.py make sure every error comes back in the second shape:

- **RequestValidationError:** a body that fails its Pydantic model (bad email, short password, missing field, broken JSON) gives 400 "Invalid input" plus the field name. FastAPI would normally give 422, but we only use 200, 201, 400, 401, 403, 404 and 500.
- **HTTPException:** anything a route raises on purpose ("Email already registered", "Admin only" and so on) and unknown paths keep their code but use our shape.
- **Exception:** any crash gives 500 "Internal server error". The stack trace goes to the server log, never to the client.

The methods follow their REST meaning: POST creates something or does an action (register, login), GET reads, PATCH changes part of a record and DELETE removes it. A successful create returns 201.

My auth endpoints:

- POST /auth/register: no login needed, returns 201 or 400
- POST /auth/login: no login needed, returns 200, 400 or 401
- POST /auth/logout: needs login, returns 200 or 401
- POST /auth/change-password: needs login, returns 200, 400 or 401
- GET /auth/me: needs login, returns 200 or 401

### 1.3 Authentication flow

This is the order of messages for a login followed by an admin request:

1. The client sends POST /auth/login with the email and password.
2. The API looks the user up by email in PostgreSQL and gets back the row with the bcrypt hash.
3. bcrypt.checkpw succeeds, so the API signs a JWT with HS256.
4. The API replies 200 with Set-Cookie: token=(the JWT); HttpOnly; SameSite=strict.
5. The client sends GET /admin/users, and the browser (or curl -b) sends the cookie along automatically.
6. current_user checks the signature and expiry and loads the user. Any failure gives 401.
7. require_admin checks the role. If it isn't admin, it gives 403.
8. Otherwise the API replies 200 with the user list.

Some details:

- **Register.** Pydantic checks the email format and that the password is 8 to 72 characters (bcrypt only uses the first 72 bytes). The email is lower-cased, and the password is only ever stored as a bcrypt hash (salted, one-way, starts with $2b$). The role is always user. Nobody can make themselves admin through register; only seed_admin.py creates admins. A duplicate email returns 400.
- **Login.** An unknown email and a wrong password both return the same 401 "Wrong email or password", so an attacker can't find out which emails exist. For an unknown email we still check the password against a dummy hash, so both cases take about the same time. On success the JWT goes only in the cookie, never in the JSON body.
- **Every protected request.** current_user reads the token cookie, checks the signature and expiry and loads the user from the database. No cookie, a bad signature, an expired token or a deleted user all give 401 "Not logged in". require_admin runs after that and gives 403 "Admin only" if the role isn't admin. It reads the role from the database, not from the token, so a demoted admin loses access straight away.
- **Change password** needs a login and the correct old password (a wrong one gives 400), then saves a new bcrypt hash.
- **Logout** needs a login and tells the browser to delete the cookie (Max-Age=0).

401 vs 403: 401 means "we don't know who you are, log in". 403 means "we know who you are, and you aren't allowed". Because require_admin depends on current_user, a request with no login always gets 401, never 403.

Evidence:

- evidence/06-jwt/T16-login-set-cookie.txt: curl -v login, showing the Set-Cookie header and that the body only has id, email and role
- evidence/06-jwt/T17-auth-me.txt: /auth/me with the cookie (200), then without it (401)
- evidence/06-jwt/T19-logout.txt: logout returns 200 and Max-Age=0, and /auth/me afterwards returns 401
- evidence/07-encryption/T28-password-hashes.txt (captured by Zainab): every stored password is a $2b$ bcrypt hash

### 1.4 JWT: signed, not encrypted

A JWT has three base64url parts: header, claims and signature. This is our token from T-16, decoded without the secret:

```
header: {"alg": "HS256", "typ": "JWT"}
claims: {"sub": "7", "role": "user", "iat": 1796794141, "exp": 1796795941}
exp - iat = 1800 seconds (30 minutes)
```

Anyone can read it, because the header and claims are just base64, not encrypted. That's why we don't put anything secret in it, only the user id (sub), the role, the issue time (iat) and the expiry (exp).

Only the server can make one, though. The signature is HMAC-SHA256 over the header and claims, keyed with JWT_SECRET, so changing even one character of the claims makes the signature wrong. decode_token also only accepts HS256 and needs all four claims, which blocks the "alg": "none" trick and tokens with missing fields.

Tamper test: I logged in as a normal user, changed "role": "user" to "role": "admin" in the claims and kept the old signature.

- The real token (role user) on /admin/users got 403 Admin only.
- The forged token (role changed to admin) got 401 Not logged in, because the signature check fails before the role is even read.
- Checking the token offline with a wrong secret gave InvalidSignatureError.

Evidence:

- evidence/06-jwt/T29-jwt-decoded.txt: header and claims decoded, the 30 minute lifetime, and a wrong secret rejected
- evidence/06-jwt/T29-jwt-tampered.txt: the forged admin token rejected with 401

### 1.5 Cookie flags

The Set-Cookie header captured in T-16:

```
set-cookie: token=eyJhbGciOi...; HttpOnly; Max-Age=1800; Path=/; SameSite=strict
```

- **HttpOnly:** JavaScript on the page can't read the cookie. If an attacker manages to inject a script (XSS), it still can't steal the token. This is also why we don't use localStorage.
- **SameSite=strict:** the browser only sends the cookie on requests that start from our own site, which stops other websites from making requests with the user's login (CSRF). Our API also only accepts JSON bodies, which plain HTML forms can't send.
- **Max-Age=1800:** the browser deletes the cookie after 30 minutes, the same lifetime as the JWT.
- **Path=/:** the cookie is sent to every path. Logout deletes it with the same flags, otherwise the browser would keep the old one.
- **Secure (off):** this would make the cookie HTTPS-only. Phase 1 runs on plain HTTP, so COOKIE_SECURE=false for now. It gets turned on with HTTPS in Phase 3.

### 1.6 Integration check on main (A7)

Once all three branches were merged, I ran the final checks on main (commit 2ec62ab):

- **T-26, admin route:** GET /admin/users as admin, as a normal user and with no cookie gave 200 (the list has id, email, role and created_at, no hash), 403 and 401. /admin/sites gave the same 200, 403 and 401.
- **T-30, secrets and seed:** no .env file is tracked or was ever committed on any branch. The secret names only appear with empty values in .env.example and the SRS. Running the seed script twice still leaves exactly one admin.
- **T-32, commits from everyone:** git shortlog -sn main showed commits from all three of us at the time of the check (Ali 15, Zainab 10, Zoha 7 under her GitHub name zsohail2407). Every change reached main by its author merging their own branch.

Evidence:

- evidence/06-jwt/T26-admin-200-403-401.txt
- evidence/06-jwt/T30-secrets-and-seed.txt
- evidence/06-jwt/T32-git-shortlog.txt

### 1.7 Known weaknesses

We know about these and accepted them for Phase 1:

1. **No token revocation.** Logout only deletes the cookie in the browser. If someone copied the token before that, it keeps working until it expires (at most 30 minutes). A server-side block-list of tokens, or short tokens with refresh tokens, would fix this.
2. **Plain HTTP.** Secure is off, so on shared Wi-Fi someone sniffing traffic could read the cookie, and the password at login. Phase 3 adds HTTPS and turns Secure on.
3. **No login rate limit.** Nothing stops someone trying lots of passwords. bcrypt makes each guess slow, but we still need a limiter (Nginx 429 in Phase 3) or a lockout.
4. **One shared secret (HS256).** The same JWT_SECRET signs and checks tokens. That's fine for one backend, but if several services had to check tokens, each one would hold a secret that can also create tokens. RS256 (private key signs, public key checks) would fix that.
5. **The role in the token can be out of date.** require_admin reads the role from the database, so access is always correct, but the role a client sees in the token can be stale for up to 30 minutes after a change.
6. **Each laptop has its own keys and database.** Data encrypted on one of our laptops can't be read on another. That's expected, but there's no shared deployment yet.

---

## Part 2: Database, encryption, sites and status codes

Zainab Tariq (BSCS25086)

### 2.1 How the backend talks to the database

Postgres on my laptop only listens on 127.0.0.1:5432, so nothing outside this machine can connect to it. config.py gets DATABASE_URL from .env using python-dotenv, which keeps the database password out of the code and the Git history.

In db.py there is one SQLAlchemy engine with pool_pre_ping=True and connect_timeout=3. Pre-ping tests a connection before reusing it (handy if Postgres restarts while the app is running), and the 3 second timeout stops requests from hanging if the database goes down.

GET /api/v1/health runs SELECT 1 inside a try/except. It always returns 200 and just sets "database" to true or false. That way the health check doesn't crash with a 500 when Postgres is stopped, and with the 3 second timeout it still replies fast.

What I tested:

- **T-08:** with Postgres running, /health gave "database": true (04-database-link/T08-health-true.txt).
- **T-09:** I stopped the Postgres service, called /health again and got "database": false (still 200), then started it back up and it went back to true (04-database-link/T09-health-false-after-stop.txt).
- **T-10:** netstat -ano | findstr :5432 showed Postgres listening on 127.0.0.1:5432 and the backend connected with 127.0.0.1 at both ends (02-connections/T10-backend-db-connection.txt).
- **T-11:** I ran nc -vz 192.168.1.23 5432 from my phone on the same Wi-Fi and it failed (04-database-link/T11-5432-from-phone.png).

Screenshot: T-11: trying port 5432 from my phone over Wi-Fi, the connection fails (evidence/04-database-link/T11-5432-from-phone.png)

On T-11 my phone printed "connection timed out" and one "software caused connection abort" instead of a clear "refused". That's because Postgres is bound to localhost and Windows Firewall also drops packets on 5432, so the phone just gets silence instead of a refusal.

### 2.2 Hashing and encryption

Passwords are hashed with bcrypt and saved in users.password_hash. Every hash starts with $2b$ and is 60 characters long. Since it's salted and one-way, the backend can check a password at login without ever storing or getting back the original text.

For sites, the origin URL and origin secret are encrypted with Fernet using FERNET_KEY from .env, then stored in sites.origin_url_enc and sites.origin_secret_enc. Fernet adds a random IV every time, so encrypting the same text twice gives completely different ciphertext.

Encryption happens when a site is created, and decryption only happens right before the API builds its response. If FERNET_KEY is wrong, Fernet raises InvalidToken; I catch that and return "(cannot decrypt)" so the API doesn't crash with a 500. The full secret is never sent back either: mask_secret replaces everything except the last 4 characters with ****.

Evidence:

- **T-20** (07-encryption/T20-encrypted-row-vs-api.txt): the row in psql shows raw gAAAA... ciphertext, while GET /api/v1/sites shows the real URL (http://127.0.0.1:5001) and the masked secret (****1234).
- **T-28** (07-encryption/T28-password-hashes.txt): all three test users have $2b$12$... hashes, no plain passwords stored.

### 2.3 Sites CRUD

Everything here is under /api/v1:

- POST /sites creates a site for whoever is logged in (201).
- GET /sites lists my own sites (200). GET /records does exactly the same thing because it uses the same handler. Admins can add ?all=true to see everyone's sites; normal users who try that get 403.
- GET /sites/{id} gets one site.
- PATCH /sites/{id} only updates the name and settings. I blocked changes to the slug and the secret.
- DELETE /sites/{id} deletes a site.

If a site doesn't exist, or it belongs to someone else, the endpoint returns the same 404 Site not found. Giving a 403 for someone else's site would let people work out which site IDs exist. Admins can view and edit any site.

Creating a site with a slug that's already taken returns 400. I also catch IntegrityError and roll back the session, so two requests sending the same slug at the exact same moment don't break anything.

### 2.4 Status codes

Each file in 05-status-codes/ has the curl -v command I ran, with the full request and response:

- **200:** a user lists their own sites (200-get-sites.txt)
- **201:** a user creates a site (201-create-site.txt)
- **400:** the slug AB is invalid (400-bad-slug.txt)
- **401:** a request with no login cookie (401-no-cookie.txt)
- **403:** a normal user calls /admin/users (403-admin-as-user.txt)
- **404:** site id 999999 (404-site-not-found.txt)

backend-log.png is a screenshot of the uvicorn log showing all six requests.

Screenshot: The uvicorn log showing the status code for each of the six requests (evidence/05-status-codes/backend-log.png)

So basically, 401 means you aren't logged in (no valid session cookie), and 403 means you are logged in but aren't allowed to use that route.

### 2.5 Q5: Why should the database accept connections only from 127.0.0.1?

Only the backend talks to Postgres, and both run on the same machine, so no other computer has any reason to connect to port 5432. If Postgres listened on the local network, anyone on the same Wi-Fi could try guessing the password or exploiting a Postgres bug. Binding it to 127.0.0.1 stops other devices from even starting a connection. Firewall rules help too, but not listening on outside interfaces at all is much safer.

Keeping port 5432 local also forces everything to go through the API, where login, roles, ownership and input checks actually happen. A direct database connection would skip all of that. Since the tables hold password hashes and encrypted site secrets, keeping the database off the network protects them even if a password ever leaked. T-10 shows Postgres bound to 127.0.0.1, and T-11 shows my phone couldn't reach 5432 over Wi-Fi.

---

## Part 3: Sockets, whoami and testing

Zoha Sohail (BSCS25020)

This part covers the socket programs, the four socket tests, the live connection seen in netstat, the /whoami endpoint, the smoke test, the answers to Q1–Q4, and how the three of us worked together using Git.

### 3.1 Testing setup

- **Laptop (server):** Windows 11, LAN IP 192.168.100.230
- **Partner device:** Android phone with Termux (Python 3.13), LAN IP 192.168.100.229
- **Network:** same home Wi-Fi, mobile data off on the phone
- **Ports:** 9000 (sockets) and 8000 (API), both allowed in Windows Defender Firewall

We are working on the same project from 3 different homes, so we're all connected to different networks. Instead of using my partner's laptop, I tested the system with my phone on the same Wi-Fi network as my laptop. The phone has its own IP and connects from outside, so it does the same job as a second laptop.

Screenshot: Pinging my phone (192.168.100.229) from the laptop to check they can reach each other (evidence/02-connections/Z1-ping-laptop-to-phone.png)

### 3.2 The socket programs

I wrote two small programs using Python's socket module: server.py and client.py. Both are in the sockets/ folder.

**server.py** is a TCP server that listens on port 9000. You give it the address to bind to when you run it, either 127.0.0.1 or 0.0.0.0. It creates a socket, binds it, starts listening and then waits in accept(). When a client connects, accept() gives back a new socket just for that client. The server prints the client's IP and port, reads the message, and replies with LOCAL or REMOTE. Each client gets its own thread, so more than one can connect at the same time, and the server keeps running after a client leaves.

To decide LOCAL or REMOTE, the server checks the client's IP. If it starts with 127. or it is one of the laptop's own addresses, it is LOCAL. Anything else is REMOTE. To check if an IP belongs to the laptop, the server tries to bind a small UDP socket to it. The OS only allows that for addresses the laptop actually owns, so if it works, the IP is ours.

**client.py** connects to the server's IP on port 9000, sends a message (--msg) and prints the reply. With --hold 30 it keeps the connection open for 30 seconds so I could see it in netstat. If the connection doesn't work, it prints CONNECTION REFUSED, or FAILED with the reason, after 5 seconds instead of crashing. It only uses the standard library, so I could copy it straight onto my phone and run it in Termux.

### 3.3 The four socket tests

Screenshots and console output for every test are in evidence/01-socket-tests/.

**Test 1**

- Server bound to: 127.0.0.1
- Client ran on: the laptop
- Client connected to: 127.0.0.1
- Result: connected, and the server replied LOCAL. It saw the client as 127.0.0.1:60740.

This passed.

Screenshot: Test 1, server side: bound to 127.0.0.1, it sees the client as 127.0.0.1 (evidence/01-socket-tests/T01-server-console.png)
Screenshot: Test 1, client side: the laptop connects to 127.0.0.1 and gets LOCAL (evidence/01-socket-tests/T01-client-console.png)

**Test 2**

- Server bound to: 127.0.0.1
- Client ran on: my phone
- Client connected to: 192.168.100.230 (the laptop's LAN IP)
- Result: the phone could not connect. It printed FAILED: timed out.

This passed, because the connection was supposed to fail. It didn't say "connection refused" like the PDF says, the phone just timed out after 5 seconds. At first I thought something was wrong, but it's because of Windows. When nothing is listening on a port, Windows Defender Firewall drops the packet without replying (this is called stealth mode), so the phone never gets an answer. On Linux the laptop would send back a reset and the client would say refused straight away. Either way it means the same thing: nothing was listening on the LAN IP, because the server was only bound to 127.0.0.1. To show this, I also ran the client on the laptop itself against its own LAN IP, and that one did say CONNECTION REFUSED.

Screenshot: Test 2, on the phone: the connection times out because nothing listens on the LAN IP (evidence/01-socket-tests/T02-phone.jpg)
Screenshot: Test 2, from the laptop itself: connecting to its own LAN IP is refused (evidence/01-socket-tests/T02-laptop-lan-refused.png)

**Test 3**

- Server bound to: 0.0.0.0
- Client ran on: the laptop
- Client connected to: 192.168.100.230 (the laptop's own LAN IP)
- Result: connected, and the server replied LOCAL. It saw the client as 192.168.100.230:57789, not 127.0.0.1.

This passed.

Screenshot: Test 3, server side: bound to 0.0.0.0, it sees the laptop's own LAN IP (evidence/01-socket-tests/T03-server-console.png)
Screenshot: Test 3, client side: the laptop connects to its LAN IP and gets LOCAL (evidence/01-socket-tests/T03-client-console.png)

**Test 4**

- Server bound to: 0.0.0.0
- Client ran on: my phone
- Client connected to: 192.168.100.230
- Result: connected, and the server replied REMOTE. It saw the client as 192.168.100.229:51302, which is my phone's IP.

This passed.

Screenshot: Test 4, on the phone: it connects and gets REMOTE (evidence/01-socket-tests/T04-phone.jpg)
Screenshot: Test 4, server side: the phone (192.168.100.229) shows up as REMOTE (evidence/01-socket-tests/T04-server-console.png)

### 3.4 Live connection in netstat

For this I ran the server on 0.0.0.0, and on the phone I ran client.py 192.168.100.230 --hold 30 to keep the connection open. While it was open I ran netstat -an | grep 9000 on the laptop, and it showed two lines for port 9000.

**First line (LISTENING)**

- Local address: 0.0.0.0:9000
- Remote address: 0.0.0.0:0 (no one yet)
- State: LISTENING

This is the listening socket. It is just waiting for new clients.

**Second line (ESTABLISHED)**

- Local address: 192.168.100.230:9000 (the laptop)
- Remote address: 192.168.100.229:46446 (my phone)
- State: ESTABLISHED

This is the connected socket for my phone. It shows the four values that identify this TCP connection:

- server IP: 192.168.100.230
- server port: 9000
- client IP: 192.168.100.229 (my phone)
- client port: 46446 (picked by the phone's OS)

Screenshot: netstat while the phone held the connection open: one LISTENING and one ESTABLISHED line (evidence/02-connections/T05-netstat-9000.png)

### 3.5 /whoami

This is the same idea as the socket tests, but inside the backend. GET /api/v1/whoami returns the client's IP, the server's IP and whether the client is local or remote. It uses the same LOCAL rule as server.py.

**From the laptop**

- Called: http://127.0.0.1:8000/api/v1/whoami
- client_ip: 127.0.0.1
- verdict: local

**From my phone**

- Called: http://192.168.100.230:8000/api/v1/whoami
- client_ip: 192.168.100.229
- verdict: remote

The phone could reach the API because the backend runs with --host 0.0.0.0, the same as test 4. The backend log also shows the request coming in from 192.168.100.229 with 200 OK.

Screenshot: /whoami called from the laptop: client_ip is 127.0.0.1 and the verdict is local (evidence/03-whoami/T06-whoami-local.png)
Screenshot: /whoami called from the phone: client_ip is the phone's IP (evidence/03-whoami/T07-whoami-remote-phone.jpg)
Screenshot: The backend log, with the /whoami request from 192.168.100.229 answered with 200 OK (evidence/03-whoami/T07-backend-log.png)

### 3.6 Smoke test

scripts/smoke.sh runs 14 quick checks on the API: health, register, bad input giving 400, login, /auth/me, creating and reading sites, 404 for a missing site, admin routes giving 403 and 401, and logout. It prints PASS or FAIL for each one and uses a new random email every time, so it can be run again and again. On the final main, all 14 passed.

Screenshot: smoke.sh on the final main: all 14 checks passed (evidence/05-status-codes/T31-smoke-main.png)

### 3.7 Answers to Q1–Q4

**Q1. What is a socket? Which 4 values identify one TCP connection?**

A socket is one end of a network connection, an IP address plus a port. A TCP connection is identified by the client IP, client port, server IP and server port. In my netstat test these were 192.168.100.229, 46446, 192.168.100.230 and 9000.

**Q2. What is the difference between a listening socket and a connected socket?**

The listening socket is made with bind() and listen(), and it only waits for new clients. It never sends or receives data. When a client connects, accept() makes a new connected socket just for that client, and the data goes through that one. That is why netstat showed one LISTENING line and a separate ESTABLISHED line for my phone.

**Q3. Tests 1 and 3 both run on the same PC. Why does the server see 127.0.0.1 in one and the LAN IP in the other?**

The server sees the address the client used to send from. In test 1 the client connected to 127.0.0.1, so the traffic went through loopback and came from 127.0.0.1. In test 3 the client connected to the LAN IP, so the laptop sent it through the Wi-Fi interface, and it came from 192.168.100.230. It is the same laptop both times, which is why both are LOCAL.

**Q4. Why was test 2 refused? What does binding to 127.0.0.1 vs 0.0.0.0 mean?**

Binding to 127.0.0.1 means the server only listens on loopback, which only the same laptop can reach. My phone's connection arrived on the Wi-Fi address, where nothing was listening on port 9000, so it failed (a timeout on Windows, refused on Linux). Binding to 0.0.0.0 means listening on every interface, so the server can be reached on 127.0.0.1 and on the LAN IP, which is why test 4 worked.

The answer to Q5 is in Part 2 (section 2.5).

### 3.8 Git history

We used one GitHub repo, and each of us had our own branch: ali, zainab and zoha. Nobody worked directly on main. When a task was working, we merged main into our own branch, tested it, then merged our branch into main and pushed, one person at a time. Each file had one owner, so we almost never had conflicts. Every commit message starts with the task ID, for example "Z3: socket tests 1-4 and netstat evidence".

At the time of writing, git shortlog -sn main shows commits from all three of us:

- Ali Zafar Awan: 21
- zsohail2407 (Zoha): 15
- Zainab Tariq: 12
