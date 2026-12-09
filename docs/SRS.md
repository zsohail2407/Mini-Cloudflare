# Mini Cloudflare — Software Requirements Specification (Phase 1)

| Item | Value |
|---|---|
| **Project** | Mini Cloudflare — CN Project 01 "Secure Full-Stack Web Application", **Phase 1: Backend, Database & Sockets** |
| **Course** | Computer Networks, BSCS Semester III, ITU Lahore |
| **Instructor / TAs** | Dr. Anam Zahid / Kiren Saleem, Syed Zain ali Kazmi |
| **Group** | 23 |
| **Members** | Member 1: Ali Zafar Awan (BSCS25042) · Member 2: Zainab Tariq (BSCS25086) · Member 3: Zoha Sohail (BSCS25020) |
| **Group Leader** | None. Decisions are taken by all three together. |
| **Document version** | 1.0 |
| **Status** | Draft, for team review |
| **Date** | 2026-12-09 |
| **Timeline** | 1 day, split into 4 work sessions of about 2 hours each |

**One-line pitch:** a FastAPI backend where website owners register their sites (stored encrypted in PostgreSQL), plus a Python socket program that shows whether a client is connecting from the same PC (LOCAL) or from another PC on the network (REMOTE).

Task order, dependencies and progress ticks are in [TASK_ORDER.md](TASK_ORDER.md).

## Table of Contents

1. [Introduction](#1-introduction)
2. [Project Overview](#2-project-overview)
3. [Users & Scenarios](#3-users--scenarios)
4. [Scope & Priorities](#4-scope--priorities)
5. [Design](#5-design)
6. [Functional Requirements](#6-functional-requirements)
7. [Configuration / Implementation Details](#7-configuration--implementation-details)
8. [Non-Functional Requirements](#8-non-functional-requirements)
9. [Technical Design](#9-technical-design)
10. [Learning Map](#10-learning-map)
11. [Team Roles & Work Split](#11-team-roles--work-split)
12. [Milestones](#12-milestones)
13. [Testing Plan](#13-testing-plan)
14. [Risks & Limitations](#14-risks--limitations)
15. [Open Decisions](#15-open-decisions)
16. [Glossary](#16-glossary)

---

## 1. Introduction

### 1.1 Purpose

This document says **what** we build in Phase 1, **how** the parts talk to each other, and **who** builds each part. All three members use it as the single reference. Task order and progress live in [TASK_ORDER.md](TASK_ORDER.md).

### 1.2 Problem

- The course wants us to show that we understand sockets, ports, IP addresses, local vs remote connections, and a secure client/server API.
- Our final product (Mini Cloudflare) is a reverse proxy that sits in front of websites. Before the proxy can exist, we need user accounts, site records, a database and a secure API.
- We have **one day** and we are beginners, so the plan must be small, clear and split fairly.

### 1.3 Solution

In Phase 1 we build:

1. **Socket programs** (`server.py`, `client.py`) that report LOCAL or REMOTE, tested in 4 ways with two laptops.
2. **A FastAPI backend** on port 8000 with register/login (JWT in a cookie), user and admin roles, and `/health` and `/whoami` endpoints.
3. **A PostgreSQL 16+ database** that only listens on `127.0.0.1`, holding users and **sites**. Each site's origin URL and secret are encrypted with Fernet. Sites are our "form records".
4. **Evidence and a report** that prove each requirement from the Phase 1 PDF.

### 1.4 Real-life example

Sara runs a small online shop at `http://127.0.0.1:5001`. She registers on Mini Cloudflare, logs in and adds her site `booknook` with its origin URL and a secret. The database stores the URL and secret as unreadable ciphertext. When Sara asks for her site, the API decrypts the URL and shows the secret as `****abcd`. Another user who asks for Sara's site gets `404`. A friend calls `/whoami` from another laptop and sees `remote` with the friend's own IP. When the friend tries to reach the database port 5432 directly, the connection is refused.

### 1.5 Definitions

| Term | Meaning in this document |
|---|---|
| API | The FastAPI backend, all routes under `/api/v1` |
| DB | PostgreSQL 16+ database named `minicf` |
| Site / record | One row in the `sites` table. The PDF calls these "form records". |
| Server laptop | The laptop running the program under test |
| Partner device | A second device on the same Wi-Fi as the server laptop, used to connect "from outside". For us it is the member's own phone (Termux on Android, a-Shell on iPhone), because we work from three different homes |
| Session | One work block of about 2 hours. The project has 4 sessions in one day. |

More terms are in the [Glossary](#16-glossary).

---

## 2. Project Overview

### 2.1 Vision

A small, working, well-tested Phase 1 that every member can explain in the viva, and that later phases can build on without rewriting anything.

### 2.2 Goals

| ID | Goal |
|---|---|
| G-01 | Pass all 4 socket tests and explain each result |
| G-02 | Show `/whoami` as `local` from our PC and `remote` from a partner device (a phone on the same Wi-Fi) |
| G-03 | Register, login, logout and change password work through the API |
| G-04 | Site records are saved and returned, with sensitive fields encrypted in the DB |
| G-05 | Admin-only route returns 403 for a normal user and 401 when logged out |
| G-06 | `/health` shows `database: true`, turns `false` when Postgres stops, and port 5432 is refused from outside |
| G-07 | No secrets in the repo, and commits from all three members |
| G-08 | A complete evidence folder and report. Every member can explain their own part and the basics of the others. |

### 2.3 Non-Goals (we will NOT do these in Phase 1)

- The reverse proxy itself (forwarding, cache, rate limit, IP blocking, request logs, stats)
- The dummy apps (BookNook, TaskPad) and the demo script
- The Vue 3 frontend, Nginx, VM deployment, systemd (Phase 2)
- HTTPS, UFW firewall rules, Nginx 429 rate limit, Docker Compose (Phase 3)
- Token revocation, login brute-force protection, multiple backend servers
- Anything not in the Phase 1 PDF

The `sites` table already has the columns later phases need, so nothing gets rebuilt.

### 2.4 Tools / Platform

| Layer | Choice (fixed by the course) |
|---|---|
| Socket programs | Python 3.12+ `socket` module (standard library) |
| Backend | FastAPI + uvicorn, port 8000 |
| Database | PostgreSQL 16+, SQLAlchemy ORM, psycopg2-binary |
| Security | PyJWT (HS256), bcrypt, cryptography (Fernet), python-dotenv |
| Testing | curl, FastAPI `/docs` page, `ss`/`netstat`, `nc`/`Test-NetConnection`, bash script |
| Code sharing | One GitHub repo: `zsohail2407/Mini-Cloudflare` |
| Network | Each member's home Wi-Fi: one laptop plus the member's own phone as the partner device (we work from three different homes) |

We do **not** use Cisco Packet Tracer or GNS3. All project files are text, so Git can merge them.

---

## 3. Users & Scenarios

| Who | What they need |
|---|---|
| **Site owner** (normal user) | Create an account, log in, and manage their own sites privately |
| **Admin** | See all users and all sites |
| **Outside client** (partner device) | Reach the API and the socket server, but never the database |
| **TA / examiner** | See proof for every requirement, and ask any member to explain their part |
| **Team member** (developer) | Clone the repo, fill `.env`, and run everything by following the README |

### User stories

| ID | Story |
|---|---|
| US-01 | As a site owner, I want to register and log in, so that my sites are private to me. |
| US-02 | As a site owner, I want to add a site with an origin URL and a secret, so that the secret is stored encrypted. |
| US-03 | As a site owner, I want to see, edit and delete only my own sites. |
| US-04 | As a site owner, I want to change my password and log out. |
| US-05 | As an admin, I want to list all users and all sites, and a normal user must not be able to. |
| US-06 | As a student on a partner device, I want to connect to `server.py` and to `/whoami` and see `REMOTE` with my own IP. |
| US-07 | As a student on the server laptop, I want to see `LOCAL`, and understand why the IP is `127.0.0.1` in one test and the LAN IP in another. |
| US-08 | As a TA, I want to run one script (`smoke.sh`) and see PASS/FAIL for the main API checks. |
| US-09 | As a new team member, I want to set up the project in under 15 minutes using the README. |

---

## 4. Scope & Priorities

**Must** = graded in the PDF, do first. **Should** = makes the project clearly better, do if on time. **Could** = only if everything else is green.

| Priority | Item | Owner |
|---|---|---|
| Must | `server.py` + `client.py`, all 4 socket tests, `ss`/`netstat` capture | Zoha |
| Must | `/whoami` local and remote | Zoha |
| Must | FastAPI skeleton, one JSON format, 422 changed to 400, `/api/v1` prefix | Ali |
| Must | Register, login, logout, change password, `/auth/me`, JWT cookie, bcrypt | Ali |
| Must | Roles: `current_user` (401) and `require_admin` (403), admin seed script | Ali |
| Must | Sites CRUD with Fernet-encrypted origin URL and secret, ownership rule | Zainab |
| Must | `GET /admin/users` (admin-only route) | Zainab |
| Must | `/health` with `database: true/false` | Zainab |
| Must | Postgres on `127.0.0.1` only; 5432 refused from a partner device | Zainab |
| Must | `.env` never committed, `.env.example` committed | Ali |
| Must | Evidence folder, report, answers to Q1–Q5 | All (Zoha assembles) |
| Should | `GET /records` alias, `GET /admin/sites`, masked secret `****abcd` | Zainab |
| Should | `scripts/smoke.sh` automated check | Zoha |
| Should | `README.md` setup guide | Zoha |
| Could | Wireshark capture of the TCP 3-way handshake on port 9000 | Zoha |
| Could | Extra backend log lines for each request | Ali |
| Won't (Phase 1) | Proxy, cache, rate limit, dummy apps, frontend, Nginx, Docker, HTTPS | — |

**If we fall behind at the halfway mark:** drop the Could items first, then the Should items. Never drop a Must.

---

## 5. Design

This is a **client/server programming project**, so this section covers architecture, ports, message formats, message order and error handling.

### 5.1 Architecture

```mermaid
flowchart LR
  subgraph S["Server laptop"]
    C1["client.py / curl / browser"]
    API["FastAPI backend<br/>0.0.0.0:8000"]
    DB[("PostgreSQL 16+<br/>127.0.0.1:5432")]
    SOCK["server.py<br/>127.0.0.1 or 0.0.0.0 : 9000"]
  end
  subgraph P["Partner device: own phone (same home Wi-Fi)"]
    C2["client.py / curl"]
  end
  C1 -->|HTTP| API
  C1 -->|TCP| SOCK
  API -->|"SQLAlchemy over TCP<br/>to 127.0.0.1"| DB
  C2 -->|"HTTP: allowed"| API
  C2 -->|"TCP: allowed only when bound to 0.0.0.0"| SOCK
  C2 -.->|"TCP 5432: refused"| DB
```

### 5.2 Components and ports

| Component | Program | Bind address | Port | Reachable from |
|---|---|---|---|---|
| Backend API | uvicorn + FastAPI | `0.0.0.0` | 8000 | Any laptop on the same network |
| Database | PostgreSQL 16+ | `127.0.0.1` | 5432 | The backend on the same laptop only |
| Socket server | `sockets/server.py` | `127.0.0.1` or `0.0.0.0` (command-line argument) | 9000 | Depends on the test (see 5.6) |
| Socket client | `sockets/client.py` | (OS picks a random source port) | — | — |

### 5.3 Network setup and IP record

Phase 1 has no routers or VLANs. **We work from three different homes**, so our laptops are never on one network. Instead, each member who runs a two-device test uses **their own phone on their own home Wi-Fi** as the partner device (OD-06). For the tests this is the same thing as a partner laptop: a second machine with its own LAN IP connects to the server laptop "from outside".

Fill this table on the day (interface I-07) and copy the real values into the report. Fill in the IPs on the day, not earlier, because home routers can hand out new addresses.

| Member | Laptop OS | Network | Laptop LAN IP | Partner device | Partner IP | Two-device tests |
|---|---|---|---|---|---|---|
| Zoha | Windows 11 | Zoha's home Wi-Fi | 192.168.100.230 | Own phone (Android, Termux) | 192.168.100.229 | Socket tests 2 and 4 (T-02, T-04), `/whoami` remote (T-07) |
| Zainab | Linux | Zainab's home Wi-Fi | | Own phone | | 5432 refused (T-11) |
| Ali | Linux | Ali's home Wi-Fi | | — | — | None (all of Ali's tests run on one laptop) |

Nobody borrows a teammate's laptop, so no time slots need booking (R-09).

**Find the IPs.** Laptop: `ip a` (Linux), `ipconfig` (Windows) or `ipconfig getifaddr en0` (Mac). Phone: Settings → Wi-Fi → your network → IP address. Both usually look like `192.168.x.x` or `10.x.x.x` and should share the first three numbers.

**Set up the phone (before the day, about 10 minutes):**

1. Connect the phone to the **same home Wi-Fi** as the laptop, and turn off mobile data so it cannot take another route.
2. **Android:** install **Termux** from F-Droid (the Play Store version is out of date), then run `pkg install python curl netcat-openbsd`. **iPhone:** install **a-Shell** from the App Store (it has `python3` and `curl`).
3. Copy `sockets/client.py` to the phone (USB cable, or email/Drive it to yourself). In Termux run `termux-setup-storage` once, then `cp ~/storage/downloads/client.py ~`. On iPhone, save it into a-Shell's folder from the Files app.
4. From the laptop, run `ping <phone IP>`. If it answers, the network is ready.

**Phone commands for the tests:**

| Test | Run on the phone |
|---|---|
| T-02, T-04 | `python client.py <laptop LAN IP> --msg hi` |
| T-07 | `curl http://<laptop LAN IP>:8000/api/v1/whoami` |
| T-11 | `nc -vz <laptop LAN IP> 5432` (if `nc` is missing: `curl -v telnet://<laptop LAN IP>:5432`) |

**If the home Wi-Fi blocks phone ↔ laptop traffic (AP isolation, R-03):**

1. **Fallback 1:** turn on the phone's own hotspot and connect the laptop to it. The phone and laptop are then on one network. Use the laptop's new IP from `ip a`.
2. **Fallback 2:** install **Tailscale** (free) on the laptop and the phone, logged into the same account, and use the `100.x.y.z` addresses it shows. Open the ports on that interface with `sudo ufw allow in on tailscale0 to any port 9000,8000 proto tcp`. Say in the report why the IPs start with `100.`: Tailscale makes a virtual private network on top of the internet.

### 5.4 Message formats

**API success (every route):**

```json
{ "ok": true, "data": { "...": "..." } }
```

**API error (every error, including validation errors and 500):**

```json
{ "ok": false, "error": { "code": 400, "message": "Invalid input: slug" } }
```

**Example: create a site** — `POST /api/v1/sites` with the login cookie:

```json
{ "name": "Book Nook", "slug": "booknook", "origin_url": "http://127.0.0.1:5001", "origin_secret": "s3cret-value-1234" }
```

Response `201`:

```json
{ "ok": true, "data": { "id": 1, "name": "Book Nook", "slug": "booknook",
  "origin_url": "http://127.0.0.1:5001", "origin_secret": "****1234",
  "cache_enabled": true, "cache_ttl_s": 60, "rate_limit_per_min": 60,
  "status": "active", "created_at": "2026-12-09T10:00:00Z" } }
```

**`/health` response:** `{"ok": true, "data": {"hostname": "zoha-laptop", "ip": "192.168.1.5", "database": true}}`

**`/whoami` response:** `{"ok": true, "data": {"client_ip": "192.168.1.7", "server_ip": "192.168.1.5", "verdict": "remote"}}`

**What `data` holds for each route (I-02):**

| Route | `data` |
|---|---|
| `POST /auth/register`, `POST /auth/login`, `GET /auth/me` | `{"id", "email", "role"}`. Login **never** puts the token in the body, only in the cookie. |
| `POST /auth/logout` | `{"message": "Logged out"}` |
| `POST /auth/change-password` | `{"message": "Password changed"}` |
| `POST /sites`, `GET /sites/{id}`, `PATCH /sites/{id}` | One site object, shaped like the example above (`SiteOut`) |
| `GET /sites`, `GET /records`, `GET /admin/sites` | A JSON list of site objects: `"data": [ {...}, {...} ]` (empty list `[]` if none) |
| `DELETE /sites/{id}` | `{"id": 1}` (the id that was deleted) |
| `GET /admin/users` | A list of `{"id", "email", "role", "created_at"}` (never the hash) |

**Error `message` format:** short, and names the field when there is one: `"Invalid input: slug"`, `"Email already registered"`, `"Slug already taken"`, `"Wrong email or password"`, `"Not logged in"`, `"Admin only"`, `"Site not found"`, `"Internal server error"`.

**Socket messages (plain UTF-8 text over TCP, at most 1024 bytes per message):**

| Direction | Content | Example |
|---|---|---|
| client → server | Any short text (`--msg`) | `hi` |
| server → client | Verdict, then the address the server saw, then a newline | `LOCAL (server saw you as 127.0.0.1:53122)\n` |

### 5.5 Order of messages

**Login, then reading protected records:**

```mermaid
sequenceDiagram
  participant C as Client (curl or /docs)
  participant A as FastAPI
  participant D as PostgreSQL
  C->>A: POST /api/v1/auth/login {email, password}
  A->>D: SELECT user WHERE email = ... (ORM)
  D-->>A: user row + bcrypt hash
  A->>A: bcrypt check OK, sign JWT (HS256)
  A-->>C: 200 + Set-Cookie: token=JWT; HttpOnly; SameSite=Strict
  C->>A: GET /api/v1/sites (cookie sent automatically)
  A->>A: check JWT signature, expiry, role (no cookie: 401, wrong role: 403)
  A->>D: SELECT sites WHERE owner_id = ... (ORM)
  D-->>A: rows (URL and secret still encrypted)
  A->>A: Fernet decrypt URL, mask secret
  A-->>C: 200 JSON list of sites
```

**Socket client and server:**

```mermaid
sequenceDiagram
  participant SV as server.py
  participant CL as client.py
  SV->>SV: socket(), bind(host, 9000), listen()
  SV->>SV: accept() waits
  CL->>SV: connect(ip, 9000): SYN
  SV-->>CL: SYN-ACK
  CL->>SV: ACK (connection ESTABLISHED)
  SV->>SV: accept() returns a NEW connected socket; print client IP:port
  CL->>SV: send("hi")
  SV-->>CL: send("LOCAL (server saw you as ip:port)")
  CL->>CL: optional --hold N seconds (for ss/netstat)
  CL->>SV: close() (FIN)
  SV->>SV: print "closed"; listening socket keeps waiting
```

### 5.6 The four socket tests

| Test | Server binds to | Client runs on | Client connects to | Expected result |
|---|---|---|---|---|
| 1 | `127.0.0.1` | Same laptop | `127.0.0.1` | Connected, LOCAL, client IP `127.0.0.1` |
| 2 | `127.0.0.1` | Partner phone | Server's LAN IP | Connection refused |
| 3 | `0.0.0.0` | Same laptop | Server's LAN IP | Connected, LOCAL, client IP = server's own LAN IP |
| 4 | `0.0.0.0` | Partner phone | Server's LAN IP | Connected, REMOTE, client IP = partner's IP |

**LOCAL rule:** the client IP starts with `127.` **or** is one of the server laptop's own addresses. Everything else is REMOTE. `/whoami` uses the same rule.

### 5.7 Database tables

| Table | Columns | Notes |
|---|---|---|
| `users` | `id`, `email` (unique), `password_hash`, `role` (`user`/`admin`, default `user`), `created_at` | bcrypt hash only. The first admin comes from `scripts/seed_admin.py`, never from public register. |
| `sites` | `id`, `owner_id` (FK users), `name`, `slug` (unique), `origin_url_enc`, `origin_secret_enc`, `cache_enabled` (default true), `cache_ttl_s` (default 60), `rate_limit_per_min` (default 60), `status` (`active`/`suspended`, default `active`), `created_at` | `*_enc` columns hold Fernet ciphertext. Cache, rate-limit and status columns are unused in Phase 1, but we add them now because `create_all()` never changes an existing table. |

**Column types (I-05), as written in `models.py`:**

| Column | SQLAlchemy type | Rules |
|---|---|---|
| `users.id`, `sites.id` | `Integer` | primary key |
| `users.email` | `String(254)` | unique, not null, stored lower-case |
| `users.password_hash` | `String(60)` | not null (a bcrypt hash is exactly 60 characters) |
| `users.role` | `String(10)` | not null, default `"user"` |
| `sites.owner_id` | `Integer`, `ForeignKey("users.id", ondelete="CASCADE")` | not null, indexed |
| `sites.name` | `String(80)` | not null |
| `sites.slug` | `String(40)` | unique, not null |
| `sites.origin_url_enc`, `sites.origin_secret_enc` | `Text` | not null (Fernet ciphertext is longer than the input) |
| `sites.cache_enabled` | `Boolean` | not null, default `True` |
| `sites.cache_ttl_s`, `sites.rate_limit_per_min` | `Integer` | not null, default `60` |
| `sites.status` | `String(10)` | not null, default `"active"` |
| `created_at` (both tables) | `DateTime(timezone=True)` | not null, `server_default=func.now()` |

### 5.8 API endpoints

All paths start with `/api/v1`.

| Method | Path | Auth | Purpose | Status codes | Owner |
|---|---|---|---|---|---|
| GET | `/health` | public | hostname, IP (from `SERVER_IP`), database true/false | 200 | Zainab |
| GET | `/whoami` | public | client IP, server IP, local/remote | 200 | Zoha |
| POST | `/auth/register` | public | create a user (role always `user`) | 201, 400 | Ali |
| POST | `/auth/login` | public | check password, set JWT cookie | 200, 400, 401 | Ali |
| POST | `/auth/logout` | user | delete the cookie | 200, 401 | Ali |
| POST | `/auth/change-password` | user | old + new password | 200, 400, 401 | Ali |
| GET | `/auth/me` | user | current user and role | 200, 401 | Ali |
| POST | `/sites` | user | add a site (URL and secret encrypted) | 201, 400, 401 | Zainab |
| GET | `/sites`, `/records` | user | own sites (`?all=true` for admin only) | 200, 401, 403 | Zainab |
| GET | `/sites/{id}` | user | one site | 200, 401, 404 | Zainab |
| PATCH | `/sites/{id}` | user | change name and settings | 200, 400, 401, 404 | Zainab |
| DELETE | `/sites/{id}` | user | delete a site | 200, 401, 404 | Zainab |
| GET | `/admin/users` | admin | list users (never the hash) | 200, 401, 403 | Zainab |
| GET | `/admin/sites` | admin | all sites, read only | 200, 401, 403 | Zainab |

We use only these status codes: **200, 201, 400, 401, 403, 404, 500**. For example, a duplicate email returns 400, not 409.

### 5.9 Error handling

| Situation | What happens | Code |
|---|---|---|
| Body fails Pydantic validation (bad email, bad slug, `ftp://` URL, missing field) | Custom handler changes FastAPI's 422 into our error shape | 400 |
| Duplicate email on register / duplicate slug on create | Clear message | 400 |
| Wrong old password on change-password | Clear message | 400 |
| No cookie, bad signature, expired token, user deleted | `current_user` stops the request | 401 |
| Unknown email **or** wrong password on login | Same message for both, so attackers cannot tell which | 401 |
| Logged in but not admin on an admin route or `?all=true` | `require_admin` stops the request | 403 |
| Site does not exist **or** belongs to someone else | Hide that it exists | 404 |
| Postgres stopped | `/health` still answers, with `database: false` (3-second connect timeout) | 200 |
| Any other crash | Generic handler, same error shape, no stack trace to the client | 500 |
| Socket: nothing listening on that address/port | `client.py` prints `CONNECTION REFUSED by ip:9000` | — |
| Socket: timeout or network unreachable | `client.py` prints `FAILED: <reason>` after 5 s | — |
| Socket: client disconnects | Server prints `closed ip:port` and keeps listening | — |

---

## 6. Functional Requirements

Priority: M = Must, S = Should. Test IDs refer to [Section 13](#13-testing-plan).

### 6.1 Sockets (FR-SOCK)

| ID | Requirement | Pri | Owner | Test |
|---|---|---|---|---|
| FR-SOCK-01 | `server.py` listens on TCP port 9000. The bind address comes from the first command-line argument (default `0.0.0.0`). | M | Zoha | T-01–T-04 |
| FR-SOCK-02 | The server prints each new client's IP and port. | M | Zoha | T-01 |
| FR-SOCK-03 | The server replies `LOCAL` if the client IP is loopback or one of the server's own addresses, otherwise `REMOTE`. | M | Zoha | T-01, T-03, T-04 |
| FR-SOCK-04 | The server handles each client in its own thread and keeps the connection open until the client closes it. | S | Zoha | T-05 |
| FR-SOCK-05 | `client.py <ip>` connects to port 9000, sends `--msg` text, and prints the reply. | M | Zoha | T-01 |
| FR-SOCK-06 | `client.py` prints `CONNECTION REFUSED` or `FAILED: <reason>` instead of crashing. | M | Zoha | T-02 |
| FR-SOCK-07 | `client.py --hold N` keeps the connection open for N seconds so `ss`/`netstat` can show it. | M | Zoha | T-05 |

### 6.2 API basics (FR-API)

| ID | Requirement | Pri | Owner | Test |
|---|---|---|---|---|
| FR-API-01 | All routes are under `/api/v1`. | M | Ali | T-31 |
| FR-API-02 | Every success uses `{"ok": true, "data": ...}`. | M | All (Ali defines) | T-31 |
| FR-API-03 | Every error (HTTPException, validation, unhandled) uses `{"ok": false, "error": {"code", "message"}}`. | M | Ali | T-13 |
| FR-API-04 | Validation errors return **400**, not 422. | M | Ali | T-13, T-21 |
| FR-API-05 | Only status codes 200, 201, 400, 401, 403, 404, 500 are used. | M | All | T-24 |
| FR-API-06 | The backend runs with `uvicorn --host 0.0.0.0 --port 8000`. | M | Ali | T-07 |
| FR-API-07 | Every request body is validated by a Pydantic model. | M | Ali, Zainab | T-13, T-21 |

### 6.3 Health and whoami (FR-HEALTH, FR-WHO)

| ID | Requirement | Pri | Owner | Test |
|---|---|---|---|---|
| FR-HEALTH-01 | `GET /health` (public) returns `hostname` (`socket.gethostname()`), `ip` (from `SERVER_IP` in `.env`), and `database` true/false. | M | Zainab | T-08 |
| FR-HEALTH-02 | `/health` always answers 200. It runs `SELECT 1` inside try/except, so a stopped Postgres gives `database: false`, not a 500. | M | Zainab | T-09 |
| FR-WHO-01 | `GET /whoami` (public) returns `client_ip` (`request.client.host`), `server_ip` (`SERVER_IP`), and `verdict` `local`/`remote`. | M | Zoha | T-06, T-07 |
| FR-WHO-02 | `/whoami` uses the same LOCAL rule as `server.py`. | M | Zoha | T-06, T-07 |

### 6.4 Authentication (FR-AUTH)

| ID | Requirement | Pri | Owner | Test |
|---|---|---|---|---|
| FR-AUTH-01 | `POST /auth/register`: email is lower-cased, password is 8–72 characters, password is hashed with bcrypt, role is always `user`, returns 201. A duplicate email returns 400. | M | Ali | T-12, T-14 |
| FR-AUTH-02 | `POST /auth/login`: a correct password returns 200 and sets cookie `token`. An unknown email or a wrong password returns 401 with the same message. | M | Ali | T-15, T-16 |
| FR-AUTH-03 | The cookie is set with `httponly=True`, `secure=COOKIE_SECURE` (false in Phase 1), `samesite="strict"`, `max_age=JWT_EXPIRE_MIN*60`. The token is never put in localStorage or the response body. | M | Ali | T-16 |
| FR-AUTH-04 | The JWT uses HS256 with claims `sub` (user id as a string), `role`, `iat`, `exp`. The expiry is 30 minutes. | M | Ali | T-29 |
| FR-AUTH-05 | `POST /auth/logout` needs a login, deletes the cookie, and returns 200. | M | Ali | T-19 |
| FR-AUTH-06 | `POST /auth/change-password` needs a login. A wrong old password returns 400. On success it saves the new bcrypt hash and returns 200. | M | Ali | T-18 |
| FR-AUTH-07 | `GET /auth/me` returns `id`, `email`, `role`. Without a valid cookie it returns 401. | M | Ali | T-17 |

### 6.5 Roles (FR-ROLE)

| ID | Requirement | Pri | Owner | Test |
|---|---|---|---|---|
| FR-ROLE-01 | `current_user` (in `deps.py`) reads the cookie, checks signature and expiry, loads the user, and raises 401 on any failure. | M | Ali | T-17, T-26 |
| FR-ROLE-02 | `require_admin` raises 403 for any role other than `admin`. It runs after `current_user`, so 401 always comes before 403. | M | Ali | T-26 |
| FR-ROLE-03 | `scripts/seed_admin.py` creates the admin from `ADMIN_EMAIL`/`ADMIN_PASSWORD`. Running it twice does not create a second admin or crash. | M | Ali | T-30 |

### 6.6 Sites / records (FR-SITE)

| ID | Requirement | Pri | Owner | Test |
|---|---|---|---|---|
| FR-SITE-01 | `POST /sites` checks: name 1–80 characters, slug matching `^[a-z0-9-]{3,40}$`, origin URL starting with `http://` or `https://`, secret 8–128 characters. The URL and secret are encrypted with `encrypt_text`, the owner is the current user, and it returns 201. A duplicate slug returns 400. | M | Zainab | T-20, T-21 |
| FR-SITE-02 | `GET /sites` returns only the caller's sites. `?all=true` is for admins only, and a normal user who sends it gets 403. | M | Zainab | T-22, T-27 |
| FR-SITE-03 | `GET /records` is an alias of `GET /sites` (same handler). | S | Zainab | T-23 |
| FR-SITE-04 | `GET /sites/{id}`: the owner or an admin gets 200. Anyone else, or a missing id, gets 404. | M | Zainab | T-22 |
| FR-SITE-05 | `PATCH /sites/{id}` changes only name and settings: `cache_enabled`, `cache_ttl_s` 0–86400, `rate_limit_per_min` 1–10000. An out-of-range value returns 400. Same ownership rule. | M | Zainab | T-24 |
| FR-SITE-06 | `DELETE /sites/{id}` uses the same ownership rule and returns 200. | M | Zainab | T-25 |
| FR-SITE-07 | Responses show the decrypted origin URL and a masked secret (`****` + last 4 characters). They never show the full secret. | M | Zainab | T-20 |

### 6.7 Admin (FR-ADMIN)

| ID | Requirement | Pri | Owner | Test |
|---|---|---|---|---|
| FR-ADMIN-01 | `GET /admin/users` (admin only) returns id, email, role, created_at, and never the password hash. | M | Zainab | T-26 |
| FR-ADMIN-02 | `GET /admin/sites` (admin only) returns all sites, read only. | S | Zainab | T-26 |

### 6.8 Database (FR-DB)

| ID | Requirement | Pri | Owner | Test |
|---|---|---|---|---|
| FR-DB-01 | PostgreSQL 16+ listens on `127.0.0.1:5432` only (`listen_addresses = 'localhost'`). | M | Zainab (each member on own laptop) | T-11 |
| FR-DB-02 | The backend connects through `DATABASE_URL` from `.env`, using SQLAlchemy + psycopg2-binary, with `connect_timeout=3`. | M | Ali | T-10 |
| FR-DB-03 | Tables `users` and `sites` are created by `Base.metadata.create_all()` at startup. | M | Ali | T-31 |
| FR-DB-04 | No SQL is built by joining strings. ORM only (the fixed `SELECT 1` in `/health` is allowed). | M | All | Code review |

### 6.9 Secrets and encryption (FR-SEC)

| ID | Requirement | Pri | Owner | Test |
|---|---|---|---|---|
| FR-SEC-01 | `JWT_SECRET`, `FERNET_KEY` and the DB password are read only from `.env` with python-dotenv. The app stops with a clear message if one is missing. | M | Ali | T-30 |
| FR-SEC-02 | `.env` is in `.gitignore` from the first commit, and `backend/.env.example` is committed with empty values. | M | Ali | T-30 |
| FR-SEC-03 | The origin URL and secret are Fernet-encrypted before insert and decrypted only in the API layer. | M | Zainab | T-20 |
| FR-SEC-04 | Passwords are stored only as bcrypt hashes (start with `$2b$`). | M | Ali | T-28 |

### 6.10 Evidence, report and Git (FR-EVID, FR-GIT)

| ID | Requirement | Pri | Owner | Test |
|---|---|---|---|---|
| FR-EVID-01 | `report/evidence/` has 7 subfolders (see 9.4), with at least one file for every evidence row in the PDF. | M | Zoha (collects), all capture | T-33 |
| FR-EVID-02 | `scripts/smoke.sh` runs 14 API checks, prints PASS/FAIL per check, and exits non-zero if any fail. | S | Zoha | T-31 |
| FR-EVID-03 | `README.md` explains prerequisites, DB setup, venv, `.env`, running the backend, seed, smoke test and sockets. | S | Zoha | T-34 |
| FR-EVID-04 | The report includes setup, socket test table, whoami, DB link, status codes, JWT, encryption, Q1–Q5 and Git history. | M | All (Zoha assembles) | T-33 |
| FR-GIT-01 | `main` has commits from all three members, and every change reaches `main` by its author merging their personal branch (nobody commits directly on `main`). | M | All | T-32 |

---

## 7. Configuration / Implementation Details

This is a reference, not every line. Placeholders are in `<angle brackets>`. **Never paste real secrets into the repo, the report or the group chat.**

### 7.1 PostgreSQL setup (every member, on their own laptop)

```sql
-- Linux: sudo -u postgres psql    Windows: open "SQL Shell (psql)"
CREATE USER minicf WITH PASSWORD '<pick-a-password>';
CREATE DATABASE minicf OWNER minicf;
SHOW listen_addresses;   -- must be 'localhost'
SHOW config_file;        -- where postgresql.conf is, if you need to fix it
```

If `listen_addresses` is `'*'`, set it to `'localhost'` in `postgresql.conf` and restart Postgres (`sudo systemctl restart postgresql` on Linux, or restart the service from the Windows Services app). If you run Postgres in Docker, publish it as `-p 127.0.0.1:5432:5432`. A plain `5432:5432` opens it to the whole network.

### 7.2 Python environment

```bash
cd mini-cloudflare/backend
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

`requirements.txt` contains: `fastapi`, `uvicorn`, `sqlalchemy`, `psycopg2-binary`, `pydantic`, `email-validator`, `pyjwt`, `bcrypt`, `cryptography`, `python-dotenv`.

### 7.3 Secrets and `.env`

```bash
python -c "import secrets; print(secrets.token_urlsafe(48))"                               # JWT_SECRET
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"  # FERNET_KEY
```

`backend/.env.example` (committed, empty values) and `backend/.env` (never committed) have the same keys:

```ini
DATABASE_URL=postgresql+psycopg2://minicf:<password>@127.0.0.1:5432/minicf
JWT_SECRET=
JWT_EXPIRE_MIN=30
FERNET_KEY=
COOKIE_SECURE=false
SERVER_IP=<your LAN IP>
ADMIN_EMAIL=
ADMIN_PASSWORD=
```

Each member makes their **own** secrets. Ciphertext made with one member's `FERNET_KEY` cannot be read with another member's key. That is expected.

In your own `.env`, set `ADMIN_EMAIL=admin1@test.com` so the seeded admin is the agreed test account (I-10). `.env.example` keeps it empty, like every other value.

### 7.4 Running the backend

```bash
cd mini-cloudflare/backend
uvicorn app.main:app --host 0.0.0.0 --port 8000     # then open http://127.0.0.1:8000/docs
python ../scripts/seed_admin.py                      # creates the admin once (script adds backend/ to sys.path)
```

### 7.5 Key code settings

| File | Setting |
|---|---|
| `db.py` | `create_engine(DATABASE_URL, pool_pre_ping=True, connect_args={"connect_timeout": 3})`; `get_db()` yields a session and closes it |
| `security.py` | `hash_password(plain) -> str`, `verify_password(plain, hashed) -> bool`, `create_token(user_id, role) -> str`, `decode_token(token) -> dict`, `encrypt_text(plain) -> str`, `decrypt_text(cipher) -> str` |
| `security.py` (errors) | `decode_token` lets PyJWT's `jwt.InvalidTokenError` through (this also covers an expired token); `decrypt_text` lets `cryptography.fernet.InvalidToken` through. Callers catch them. |
| `deps.py` | `current_user(request: Request, db: Session = Depends(get_db)) -> User`: reads cookie `token`, 401 on any failure. `require_admin(user: User = Depends(current_user)) -> User`: 403 if `user.role != "admin"`. Routers use `Depends(current_user)` or `Depends(require_admin)`. |
| `security.py` (JWT) | `jwt.encode({"sub": str(user_id), "role": role, "iat": now, "exp": now + timedelta(minutes=JWT_EXPIRE_MIN)}, JWT_SECRET, algorithm="HS256")` |
| `routers/auth.py` | `response.set_cookie("token", jwt, httponly=True, secure=COOKIE_SECURE, samesite="strict", max_age=JWT_EXPIRE_MIN * 60)` |
| `main.py` | `@app.exception_handler(RequestValidationError)` returns `JSONResponse(status_code=400, content={"ok": False, "error": {"code": 400, "message": ...}})`; same shape for `HTTPException` and `Exception` (500) |
| `routers/health.py` | `db.execute(text("SELECT 1"))` inside `try/except` → `database: true/false` |
| `routers/whoami.py` | `request.client.host` for the client IP; `SERVER_IP` from config; same `is_local()` rule as `server.py` |
| `sockets/server.py` | `is_local(ip)`: `True` if `ip` starts with `127.` or a UDP socket can `bind((ip, 0))` (only works for this machine's own addresses) |

Do **not** use `socket.gethostbyname()` for the server IP. On Ubuntu it returns `127.0.1.1`.

### 7.6 Socket programs

```bash
cd mini-cloudflare
python sockets/server.py 127.0.0.1           # tests 1 and 2
python sockets/server.py 0.0.0.0             # tests 3 and 4
python sockets/client.py <ip> --msg hi       # connect and print the reply
python sockets/client.py <ip> --hold 30      # keep the connection open for 30 s
```

### 7.7 Network commands

| Purpose | Linux | Windows |
|---|---|---|
| Find LAN IP | `ip a` | `ipconfig` |
| Show socket connection | `ss -tnp \| grep 9000` | `netstat -an \| findstr 9000` |
| Show backend→DB connection | `ss -tnp \| grep 5432` | `netstat -an \| findstr 5432` |
| Check DB port from partner | `nc -vz <ip> 5432` | `Test-NetConnection <ip> -Port 5432` |
| Open a port in the firewall | `sudo ufw allow 9000/tcp` (and `8000/tcp`) | Admin PowerShell: `New-NetFirewallRule -DisplayName "CN 9000" -Direction Inbound -Protocol TCP -LocalPort 9000 -Action Allow` |

### 7.8 curl cheat sheet

```bash
B=http://127.0.0.1:8000/api/v1
curl -i -X POST $B/auth/register -H "Content-Type: application/json" -d '{"email":"a@b.com","password":"secret123"}'
curl -i -c jar.txt -X POST $B/auth/login -H "Content-Type: application/json" -d '{"email":"a@b.com","password":"secret123"}'
curl -i -b jar.txt $B/auth/me
curl -i -b jar.txt -X POST $B/sites -H "Content-Type: application/json" -d '{"name":"Book Nook","slug":"booknook","origin_url":"http://127.0.0.1:5001","origin_secret":"s3cret-value-1234"}'
curl -v -b "token=<paste token>" $B/sites      # test with a hand-made token (Zainab, before login exists)
```

---

## 8. Non-Functional Requirements

| ID | Area | Requirement |
|---|---|---|
| NFR-REL-01 | Reliability | `/health` answers within about 3 seconds even when Postgres is stopped. |
| NFR-REL-02 | Reliability | `server.py` keeps running when a client disconnects or sends bad bytes, and serves several clients at once. |
| NFR-REL-03 | Reliability | `client.py` gives up after 5 seconds with a clear message. |
| NFR-REL-04 | Reliability | `smoke.sh` can run twice in a row (it uses a random email each run). |
| NFR-SEC-01 | Security | `.env` is never committed. `git ls-files \| grep "\.env$"` prints nothing. |
| NFR-SEC-02 | Security | The database is reachable from `127.0.0.1` only. |
| NFR-SEC-03 | Security | Password hashes and full secrets never appear in any API response or log line. |
| NFR-SEC-04 | Security | Login gives the same 401 message for an unknown email and for a wrong password. |
| NFR-SEC-05 | Security | CSRF is reduced by `SameSite=Strict` cookies plus JSON-only bodies. This is noted in the report. |
| NFR-PERF-01 | Performance | Normal API calls answer in under 1 second on a laptop. |
| NFR-PERF-02 | Performance | `smoke.sh` finishes in under 30 seconds. |
| NFR-USE-01 | Usability | Error messages are short and readable, and say which field is wrong. |
| NFR-PORT-01 | Portability | Socket programs and backend run on Windows and Linux. `smoke.sh` needs bash (Git Bash or WSL on Windows). |
| NFR-MAINT-01 | Maintainability | Every file has exactly one owner (see 9.3). Only the owner edits it. |
| NFR-NAME-01 | Naming | Python files and functions use `snake_case`. Classes use `PascalCase`. Env keys use `UPPER_SNAKE_CASE`. |
| NFR-NAME-02 | Naming | URL paths are lowercase. Multi-word paths use hyphens (`/change-password`). |
| NFR-NAME-03 | Naming | Commit messages start with the task ID: `G4: add GET /sites/{id}`. |
| NFR-NAME-04 | Naming | Evidence files start with the test ID from §13, then say what they show, in lowercase with hyphens: `T04-server-console.png`, `T09-health-false-after-stop.txt`, `T07-whoami-remote.txt`. If one test needs several files, add a short word to tell them apart (`T04-client-console.png`). |

---

## 9. Technical Design

### 9.1 Tools and versions

| Tool | Version | Used for |
|---|---|---|
| Python | 3.12 or newer (3.14 works) | Everything |
| FastAPI + uvicorn | latest | Backend |
| SQLAlchemy | 2.x | ORM |
| psycopg2-binary | latest | Postgres driver |
| Pydantic | 2.x (comes with FastAPI) | Validation |
| PyJWT, bcrypt, cryptography, python-dotenv, email-validator | latest | Security and config |
| PostgreSQL | 16 or newer (18 works) | Database |
| Git + GitHub | any recent | Code sharing |
| VS Code | any recent | Editor |
| curl | any | API tests |
| bash | Linux bash, or Git Bash / WSL on Windows | `smoke.sh` |
| Wireshark | optional (Could) | Handshake capture |

**Install before the day:** Python 3.12+, Git, VS Code, PostgreSQL 16+, curl (and Git Bash on Windows). Zoha (repo owner) adds Ali and Zainab as collaborators; they accept the invite. Follow the one-time setup in [GIT_GUIDE.md](../GIT_GUIDE.md).

### 9.2 Folder and file structure

```
Mini-Cloudflare/                    # the Git repo
├── .gitignore                      # Ali  (.env, jar.txt, venv/, __pycache__/, *.pyc, .vscode/, .idea/)
├── GIT_GUIDE.md                    # All  (team only, not submitted)
├── Project_Phase1.pdf              # the assignment (not submitted)
├── docs/                           # planning, team only (not submitted)
│   ├── SRS.md                      # All
│   └── TASK_ORDER.md               # All (each ticks their own tasks)
└── mini-cloudflare/                # ← EVERYTHING WE SUBMIT lives here
    ├── README.md                   # Zoha
    ├── backend/
    │   ├── requirements.txt        # Ali
    │   ├── .env.example            # Ali
    │   ├── .env                    # each member's own, NEVER committed
    │   ├── venv/                   # each member's own, NEVER committed
    │   └── app/
    │       ├── __init__.py         # Ali
    │       ├── main.py             # Ali  (app, error handlers, includes all routers)
    │       ├── config.py           # Ali  (reads .env)
    │       ├── db.py               # Ali  (engine, SessionLocal, Base, get_db)
    │       ├── models.py           # Ali  (User, Site)
    │       ├── security.py         # Ali  (bcrypt, JWT, Fernet helpers)
    │       ├── deps.py             # Ali  (current_user, require_admin)
    │       ├── schemas_auth.py     # Ali
    │       ├── schemas_sites.py    # Zainab
    │       └── routers/
    │           ├── __init__.py     # Ali
    │           ├── auth.py         # Ali
    │           ├── sites.py        # Zainab
    │           ├── admin.py        # Zainab
    │           ├── health.py       # Zainab
    │           └── whoami.py       # Zoha
    ├── sockets/
    │   ├── server.py               # Zoha
    │   └── client.py               # Zoha
    ├── scripts/
    │   ├── seed_admin.py           # Ali
    │   └── smoke.sh                # Zoha
    └── report/
        ├── parts/
        │   ├── ali.md              # Ali
        │   ├── zainab.md           # Zainab
        │   └── zoha.md             # Zoha
        ├── report.md               # Zoha (joins the three parts)
        └── evidence/               # Zoha creates; everyone adds their own files
```

**Path rule:** every code and report path in this SRS and in TASK_ORDER (`backend/…`, `sockets/…`, `scripts/…`, `report/…`, `README.md`) is inside **`mini-cloudflare/`**. So `sockets/server.py` means `mini-cloudflare/sockets/server.py`. Run commands from `mini-cloudflare/` unless a command says `cd backend`.

**Submitting:** zip the `mini-cloudflare/` folder from an up-to-date `main` (after Z8). It never contains secrets or the venv, because `.env` and `venv/` are git-ignored, but check before zipping with `git status --ignored mini-cloudflare`, or make a clean copy with `git archive main mini-cloudflare | tar -x -C <somewhere>`.

The master doc puts `/health` and `/whoami` together in `routers/system.py`. We split them into `health.py` and `whoami.py` so each file has one owner. Ali creates **empty stub files** for every router in A1 and includes them in `main.py` in A4, so nobody else ever edits `main.py`.

### 9.3 File ownership rule

- Only the owner edits a file. If you need a change in someone else's file, ask the owner.
- Each member writes their report part in their own file under `report/parts/`, so there are no merge conflicts. Zoha joins them into `report.md` in Z8.
- Need a new package? Ask Ali to add it to `requirements.txt`.
- **Integration point:** `main.py` is the only place where all parts meet. Ali owns it, so Ali is the one person who "combines" everything.

### 9.4 Evidence folder

| Folder | What goes in it | Captured by |
|---|---|---|
| `01-socket-tests/` | server + client console for tests 1–4, filled test table | Zoha |
| `02-connections/` | `ss`/`netstat` for port 9000 and for backend→DB port 5432 | Zoha, Zainab |
| `03-whoami/` | whoami local and remote | Zoha |
| `04-database-link/` | health true/false, 5432 refused from partner | Zainab |
| `05-status-codes/` | `curl -v` for 200, 201, 400, 401, 403, 404 + backend log lines, `smoke.sh` output | Zainab, Zoha |
| `06-jwt/` | `Set-Cookie` flags from `curl -v`, decoded JWT header and claims, admin 200/403/401 outputs | Ali |
| `07-encryption/` | psql rows (hash, ciphertext) next to the same record from the API | Zainab |

### 9.5 Git workflow

| Rule | Detail |
|---|---|
| Branches | One long-lived personal branch each: `ali`, `zainab`, `zoha`. Nobody commits directly on `main`. |
| Start of every session | `git switch main` → `git pull` → `git switch <your-branch>` → `git merge main` |
| Merging into `main` | No pull requests: when a task works, merge `main` into your branch and test it, then `git switch main` → `git pull` → `git merge <your-branch>` → `git push`. Each member merges only their own work. |
| One merge at a time | Say "merging" in the group chat before merging, and "merged" after. Everyone then merges `main` into their branch. |
| Secrets | Never commit `.env`. Share nothing secret in the chat. Each member makes their own keys. |
| Commits | Small and often, message starts with the task ID. The PDF checks that every member has commits. |

Step-by-step commands for all of this (setup, daily loop, merging into `main`, fixing conflicts, a leaked secret) are in [GIT_GUIDE.md](../GIT_GUIDE.md).

---

## 10. Learning Map

| Concept | What it is (one line) | Most needed by | Where to learn |
|---|---|---|---|
| IP address, LAN IP, private ranges | The address of a device on a network; `192.168.x.x` / `10.x.x.x` are private LAN addresses | All | Kurose & Ross, *Computer Networking: A Top-Down Approach*, ch. 4.3 |
| Port | A number (0–65535) that picks one program on a device | All | Kurose & Ross ch. 3.2 |
| TCP and the 3-way handshake | Reliable connection set up with SYN, SYN-ACK, ACK | Zoha | Kurose & Ross ch. 3.5 |
| Socket and the 4-tuple | One end of a connection; a TCP connection = client IP, client port, server IP, server port | Zoha | [Python Socket HOWTO](https://docs.python.org/3/howto/sockets.html), Kurose & Ross ch. 2.7 |
| Listening vs connected socket | `listen()` waits for clients; `accept()` returns a new socket for each client | Zoha | [Python `socket` docs](https://docs.python.org/3/library/socket.html) |
| Loopback `127.0.0.1` vs `0.0.0.0` | Loopback never leaves the PC; `0.0.0.0` means "listen on every interface" | All | Python Socket HOWTO; Phase 1 PDF §3.3 |
| Firewall | Blocks or allows incoming connections per port | Zoha | [Ubuntu UFW guide](https://help.ubuntu.com/community/UFW); Windows Defender Firewall help |
| `ss` / `netstat` | Show open sockets and their state (LISTEN, ESTABLISHED) | All | `man ss`; [Microsoft netstat docs](https://learn.microsoft.com/windows-server/administration/windows-commands/netstat) |
| HTTP methods and status codes | GET/POST/PATCH/DELETE; 200, 201, 400, 401, 403, 404, 500 | All | [MDN HTTP status codes](https://developer.mozilla.org/en-US/docs/Web/HTTP/Status) |
| REST API and JSON | Resources at URLs, data sent as JSON | All | [FastAPI tutorial](https://fastapi.tiangolo.com/tutorial/) |
| FastAPI routers, dependencies, error handlers | How routes, `Depends()` and exception handlers work | Ali, Zainab | [FastAPI: Dependencies](https://fastapi.tiangolo.com/tutorial/dependencies/), [Handling errors](https://fastapi.tiangolo.com/tutorial/handling-errors/) |
| Pydantic validation | Classes that check request bodies | Ali, Zainab | [Pydantic models](https://docs.pydantic.dev/latest/concepts/models/) |
| PostgreSQL and `listen_addresses` | The database server and which addresses it accepts connections on | Zainab | [PostgreSQL 16 tutorial](https://www.postgresql.org/docs/16/tutorial.html), [connection settings](https://www.postgresql.org/docs/16/runtime-config-connection.html) |
| SQLAlchemy ORM | Python classes instead of hand-written SQL | Ali, Zainab | [SQLAlchemy ORM quick start](https://docs.sqlalchemy.org/en/20/orm/quickstart.html) |
| bcrypt hashing | One-way, salted password hashing | Ali | [bcrypt on PyPI](https://pypi.org/project/bcrypt/) |
| JWT (signed, not encrypted) | Base64 JSON + signature; anyone can read it, only the server can sign it | Ali | [jwt.io introduction](https://jwt.io/introduction), [PyJWT docs](https://pyjwt.readthedocs.io/) |
| Cookies: HttpOnly, Secure, SameSite | Flags that stop JavaScript reading the cookie and stop cross-site sending | Ali | [MDN cookies](https://developer.mozilla.org/en-US/docs/Web/HTTP/Cookies) |
| Fernet symmetric encryption | Encrypt/decrypt with one secret key | Zainab | [cryptography Fernet docs](https://cryptography.io/en/latest/fernet/) |
| `.env` and python-dotenv | Keep secrets out of code | All | [python-dotenv on PyPI](https://pypi.org/project/python-dotenv/) |
| curl | Command-line HTTP client | All | [Everything curl](https://everything.curl.dev/) |
| bash scripting basics | Variables, functions, `if`, exit codes | Zoha | [GNU Bash manual](https://www.gnu.org/software/bash/manual/bash.html) |
| Git branches and merging | Personal branches, merging a branch into `main` | All | [Pro Git: Basic branching and merging](https://git-scm.com/book/en/v2/Git-Branching-Basic-Branching-and-Merging), `GIT_GUIDE.md` |
| Wireshark (optional) | Shows the packets of a connection | Zoha | [Wireshark User's Guide](https://www.wireshark.org/docs/wsug_html_chunked/) |

---

## 11. Team Roles & Work Split

Each person owns one area from start to finish, does hands-on coding **and** testing, and writes the report part for their own area.

| Member | ID prefix | Area | What they own |
|---|---|---|---|
| **Member 1: Ali Zafar Awan** (BSCS25042) | `A` | Backend core and auth | Repo skeleton, `.gitignore`, `requirements.txt`, `.env.example`, `config.py`, `db.py`, `models.py`, `security.py`, `deps.py`, `main.py` (JSON format, 422→400), `seed_admin.py`, auth routes, JWT and cookie evidence, final integration check |
| **Member 2: Zainab Tariq** (BSCS25086) | `G` | Records and database | Postgres setup on `127.0.0.1`, `schemas_sites.py`, sites CRUD + `/records` with Fernet, admin routes, `/health`, all database evidence, status-code evidence |
| **Member 3: Zoha Sohail** (BSCS25020) | `Z` | Sockets and network tests | `server.py`, `client.py`, the 4 socket tests, `/whoami`, `smoke.sh`, evidence folder, README, joining the report |

### Interfaces to agree on in the kickoff (first 15 minutes of Session 1)

All three agree on these before anyone writes code. After that, each person can work alone.

| ID | Interface | Where it is written |
|---|---|---|
| I-01 | API table: paths, methods, auth, status codes, owners | §5.8 |
| I-02 | JSON success and error shape | §5.4 |
| I-03 | `security.py` function names and arguments, plus `get_db`, `current_user`, `require_admin` and the errors they raise | §7.5 |
| I-04 | `.env` keys | §7.3 |
| I-05 | `users` and `sites` columns and defaults | §5.7 |
| I-06 | File ownership | §9.2, §9.3 |
| I-07 | Test network (each member's home Wi-Fi), laptop and phone LAN IPs, who uses a phone as partner device | §5.3 |
| I-08 | Evidence folder names and file naming | §9.4, NFR-NAME-04 |
| I-09 | Branch names and how we merge into `main` | §9.5 |
| I-10 | Test accounts: `user1@test.com`, `user2@test.com`, `admin1@test.com` (passwords shared only in person) | §7.8 |

### 11.1 Task list per member

Each task takes 20–90 minutes. "Est." is a rough guess. Progress ticks are kept in [TASK_ORDER.md](TASK_ORDER.md).

#### Ali Zafar Awan — `A`

| ID | Task | Session | Est. | Done when |
|---|---|---|---|---|
| A1 | Repo skeleton: `.gitignore` (first), folders with `.gitkeep`, `requirements.txt`, `backend/.env.example`, empty router stubs (`auth`, `sites`, `admin`, `health`, `whoami`), merged to `main` | 1 | 30 min | Teammates can pull `main` and see the folders |
| A2 | Create own local DB (§7.1), own `.env`; write `config.py` (stop on missing secret), `db.py` (`get_db`, 3 s timeout), `models.py` (`User`, `Site`) | 1 | 45 min | Tables appear in psql with `\dt` |
| A3 | `security.py` (the 6 helpers) and `deps.py` (`current_user` 401, `require_admin` 403) | 1 | 45 min | `create_token` and `encrypt_text` work from a Python shell |
| A4 | `main.py` (JSON shape, 422→400, 404/500 handlers, include all routers under `/api/v1`) and `scripts/seed_admin.py`; merged to `main` | 2 | 45 min | `/docs` loads on `main`; seed run twice makes one admin |
| A5 | `schemas_auth.py`; `POST /auth/register`, `/auth/login` (cookie), `/auth/logout` | 2 | 45 min | Register 201, login sets cookie, wrong password 401 |
| A6 | `POST /auth/change-password`, `GET /auth/me`; full cookie-jar test; save `curl -v` cookie flags and decoded JWT to `06-jwt/`; merge to `main` | 2 | 45 min | T-12 to T-19 and T-29 pass |
| A7 | Integration check on merged `main`: admin route 200/403/401 outputs, secrets check, `git shortlog -sn` | 3 | 45 min | T-26, T-30, T-32 pass; outputs saved |
| A8 | Write `report/parts/ali.md` (backend setup, REST format, auth flow, JWT signed vs encrypted, cookie flags, known weaknesses); viva prep | 4 | 60 min | Part done; can explain 401 vs 403, cookie, JWT |

#### Zainab Tariq — `G`

| ID | Task | Session | Est. | Done when |
|---|---|---|---|---|
| G1 | Create the `minicf` DB user and database (§7.1), confirm `listen_addresses = 'localhost'`, help Ali and Zoha if their Postgres setup fails | 1 | 30 min | `psql -h 127.0.0.1 -U minicf minicf` opens |
| G2 | `schemas_sites.py`: `SiteCreate`, `SiteUpdate`, `SiteOut` (masked secret) | 1 | 30 min | Bad slug / `ftp://` URL rejected in a Python shell |
| G3 | Pull foundation, own `.env`, run the server; insert test users in psql and make tokens with `create_token` | 2 | 30 min | `curl -b "token=..." .../sites` reaches the sites route |
| G4 | `routers/sites.py`: POST, GET list (+ `?all=true`), GET one, PATCH, DELETE, `/records` alias, Fernet encrypt/decrypt, 404 ownership rule; merge to `main` | 2 | 90 min | T-20 to T-25 and T-27 pass |
| G5 | `routers/admin.py` (`/admin/users`, `/admin/sites`) and `routers/health.py`; merge to `main` | 3 | 45 min | `/health` shows `database: true`; admin route works with admin token |
| G6 | Status-code evidence: save one `curl -v` + backend log line for 200, 201, 400, 401, 403, 404 to `05-status-codes/` | 3 | 30 min | Six files saved |
| G7 | Database evidence: encrypted row vs API, `$2b$` hashes, health true then false, `ss` for 5432, 5432 refused from own phone (§5.3) | 3 | 45 min | T-08–T-11, T-20, T-28 pass; files in `04-`, `07-`, `02-` |
| G8 | Write `report/parts/zainab.md` (DB link, encryption, sites CRUD, status codes, Q5); viva prep | 4 | 60 min | Part done; can explain 404 ownership, masked secret, Q5 |

#### Zoha Sohail — `Z`

| ID | Task | Session | Est. | Done when |
|---|---|---|---|---|
| Z1 | Own venv and local DB (§7.1–7.2); laptop and phone LAN IPs on home Wi-Fi; laptop can `ping` own phone; open TCP 9000 and 8000 in the firewall | 1 | 30 min | Zoha's row in the §5.3 table filled; ping to the phone works |
| Z2 | `sockets/server.py` and `sockets/client.py` (with `--msg`, `--hold`); quick test 1 on own laptop | 1 | 30 min | Test 1 prints `LOCAL` |
| Z3 | Socket tests 1–4 with own phone as partner device (§5.3); `ss`/`netstat` capture with `--hold 30`; fill the real test table; merge to `main` | 1 | 60 min | T-01 to T-05 pass; screenshots in `01-` and `02-` |
| Z4 | `routers/whoami.py` with the same LOCAL rule; test local from own laptop and remote from own phone; merge to `main` | 2 | 45 min | T-06, T-07 pass; outputs in `03-whoami/` |
| Z5 | `scripts/smoke.sh`: 14 checks (see T-31), PASS/FAIL per line, random email, non-zero exit on failure; merge to `main` | 2 | 60 min | Script runs; the checks for routes already merged pass |
| Z6 | Create `report/evidence/` with the 7 subfolders; write `README.md` and test it by following it in a fresh clone | 3 | 45 min | T-34 passes |
| Z7 | Run `smoke.sh` on merged `main` (with Ali); save output; check the evidence table row by row and chase missing files | 3 | 30 min | T-31, T-33 pass |
| Z8 | Write `report/parts/zoha.md` (socket tests, connections, whoami, Q1–Q4, Git history); join all three parts into `report/report.md`; run the final rehearsal | 4 | 75 min | Report complete; can explain all 4 tests and `0.0.0.0` |

**Workload check:** Ali about 6 h, Zainab about 6 h, Zoha about 6 h 15 min. Everyone codes, tests, captures evidence, merges their own work and writes a report part.

### 11.2 Task dependencies

"Nothing" means the task can start right away (after the kickoff).

| Task | Waits for | Why |
|---|---|---|
| A1 | Nothing | First task of the project |
| G1 | Nothing | Local install only |
| Z1 | Nothing | Local setup only |
| A2 | A1 | Needs the folders and `requirements.txt` |
| G2 | A1 | Needs the repo folders |
| Z2 | Z1 | Needs Python env and the IPs |
| A3 | A2 | Needs config and models |
| Z3 | Z2 | Needs the socket programs (+ own phone set up as partner device) |
| A4 | A3 | `main.py` imports deps and security |
| Z5 | A1 | Needs the repo; written against the API table (§5.8) |
| A5 | A4 | Needs the running app |
| G3 | A4, G1 | Needs the running app, tables and `create_token`, and the local DB |
| Z4 | A4, Z3 | Needs the running app and the tested LOCAL rule |
| A6 | A5 | Builds on login |
| G4 | G2, G3 | Needs schemas and test tokens |
| G5 | G4 | Admin sites list reuses `SiteOut`; same merge flow |
| Z6 | A4, Z5 | README needs the real run steps and the smoke script |
| G6 | G5 | Needs every route that produces each code |
| G7 | G5, A5 | Needs `/health`, and real users made by register (bcrypt hashes) |
| A7 | A6, G5, Z4, Z5 | All features merged on `main` |
| Z7 | A7 | Smoke test must run on the complete `main` |
| A8 | A7 | Report needs the final integration outputs |
| G8 | G7 | Report needs the database evidence |
| Z8 | Z7 to start; A8 and G8 before the final join | Writes own part first, then joins all three parts |

**Critical chain:** `A1 → A2 → A3 → A4 → G3 → G4 → G5 → A7 → Z7 → Z8`

### 11.3 Halfway mark (end of Session 2)

By the end of Session 2, all of these must be true:

- [ ] The foundation (A1 to A4) is merged on `main`, and `/docs` loads for all three.
- [ ] Register, login, logout, change password and `/auth/me` work (A5, A6).
- [ ] Sites CRUD works on Zainab's branch with hand-made tokens (G4).
- [ ] Socket tests 1–4 are done, with screenshots and the real test table (Z3).
- [ ] `/whoami` shows `local` and `remote` (Z4).
- [ ] `smoke.sh` is written (Z5).

**If something is not done:** the owner says so at once. Zoha (whose afternoon is lighter) helps test it, and we drop Should/Could items (§4) before any Must.

---

## 12. Milestones

Example times for one day. Shift them to your real start time.

| Milestone | When | What is true |
|---|---|---|
| M0 Prepared | Before the day | Python 3.12+, Git, VS Code, PostgreSQL 16+ installed; Ali and Zainab added as repo collaborators; personal branches created; Zoha and Zainab have their phones set up as partner devices (§5.3) |
| M1 Kickoff done | Session 1, first 45 min (09:00–09:45) | Interfaces I-01 to I-10 agreed; skeleton on `main`; DB created on every laptop; Zoha's and Zainab's laptops can reach their own phones |
| M2 Sockets proven | End of Session 1 (11:15) | Socket tests 1–4 pass; security helpers written |
| M3 Foundation merged | Early Session 2 (12:00) | `main` runs, `/docs` loads, seed works |
| **M4 HALFWAY** | **End of Session 2 (13:45)** | See §11.3 |
| M5 Feature complete | Mid Session 3 (15:30) | All features merged on `main` |
| M6 Evidence complete | End of Session 3 (16:45) | `smoke.sh` passes on `main`; every evidence row has a file |
| M7 Ready to submit | End of Session 4 (19:00) | Report joined, Q1–Q5 answered, demo rehearsed, every member can explain their part |

| Session | Example time | Ali | Zainab | Zoha |
|---|---|---|---|---|
| 1 | 09:00–11:15 | A1, A2, A3 | G1, G2 (then read PDF §3.2, 3.5, 3.6 and draft `sites.py`) | Z1, Z2, Z3 |
| 2 | 11:30–13:45 | A4, A5, A6 | G3, G4 | Z4, Z5 |
| — | 13:45–14:30 | Break | Break | Break |
| 3 | 14:30–16:45 | A7 | G5, G6, G7 | Z6, Z7 |
| 4 | 17:00–19:00 | A8 | G8 | Z8; all three rehearse in the last 30 min |

---

## 13. Testing Plan

Fill the **Pass/Fail** column with ✅ or ❌ while testing. Save the output of every test in the evidence folder.

| ID | Test | Steps | Expected result | Owner | Req | Pass/Fail |
|---|---|---|---|---|---|---|
| T-01 | Socket test 1 | `server.py 127.0.0.1`; on same laptop `client.py 127.0.0.1` | Connected, `LOCAL`, client IP `127.0.0.1` | Zoha | FR-SOCK-01–05 | |
| T-02 | Socket test 2 | `server.py 127.0.0.1`; on partner phone `client.py <server LAN IP>` | `CONNECTION REFUSED` | Zoha | FR-SOCK-06 | |
| T-03 | Socket test 3 | `server.py 0.0.0.0`; on same laptop `client.py <own LAN IP>` | Connected, `LOCAL`, client IP = own LAN IP | Zoha | FR-SOCK-03 | |
| T-04 | Socket test 4 | `server.py 0.0.0.0`; on partner phone `client.py <server LAN IP>` | Connected, `REMOTE`, client IP = partner's IP | Zoha | FR-SOCK-03 | |
| T-05 | Live socket connection | `client.py <ip> --hold 30`; within 30 s run `ss -tnp \| grep 9000` | One `ESTABLISHED` line; 4-tuple labelled in the screenshot | Zoha | FR-SOCK-04, 07 | |
| T-06 | whoami local | On API laptop: `curl http://127.0.0.1:8000/api/v1/whoami` | `verdict: local`, client IP `127.0.0.1` | Zoha | FR-WHO-01, 02 | |
| T-07 | whoami remote | On partner phone: `curl http://<API LAN IP>:8000/api/v1/whoami` | `verdict: remote`, client IP = partner's IP | Zoha | FR-WHO-01, FR-API-06 | |
| T-08 | Health true | `curl .../api/v1/health` | 200, hostname, IP = `SERVER_IP`, `database: true` | Zainab | FR-HEALTH-01 | |
| T-09 | Health false | Stop Postgres; call `/health`; start Postgres; call again | 200 with `database: false`, then `true` | Zainab | FR-HEALTH-02 | |
| T-10 | Backend→DB connection | With API running: `ss -tnp \| grep 5432` | Both ends `127.0.0.1` | Zainab | FR-DB-02 | |
| T-11 | DB refused from outside | Partner phone: `nc -vz <LAN IP> 5432` (or `curl -v telnet://<LAN IP>:5432`) | Refused / failed | Zainab | FR-DB-01 | |
| T-12 | Register | POST `/auth/register` with a new email | 201, role `user`, no hash in response | Ali | FR-AUTH-01 | |
| T-13 | Bad input is 400 | Register with `"email":"not-an-email"` | 400 in the standard error shape (not 422) | Ali | FR-API-03, 04 | |
| T-14 | Duplicate email | Register the same email twice | Second call 400 | Ali | FR-AUTH-01 | |
| T-15 | Wrong login | Login with wrong password, then with unknown email | Both 401, same message | Ali | FR-AUTH-02 | |
| T-16 | Login and cookie | `curl -v -c jar.txt` login | 200; `Set-Cookie: token=...; HttpOnly; SameSite=Strict` | Ali | FR-AUTH-02, 03 | |
| T-17 | /auth/me | With cookie jar, then without | 200 with id/email/role, then 401 | Ali | FR-AUTH-07, FR-ROLE-01 | |
| T-18 | Change password | Wrong old password; then correct; then login with new | 400; 200; login 200 | Ali | FR-AUTH-06 | |
| T-19 | Logout | Logout, then `/auth/me` | 200, then 401 | Ali | FR-AUTH-05 | |
| T-20 | Create site, encryption | POST `/sites`; psql `SELECT id, name, origin_url_enc, origin_secret_enc FROM sites;` | 201; API shows URL and `****1234`; DB shows ciphertext | Zainab | FR-SITE-01, 07, FR-SEC-03 | |
| T-21 | Site validation | Bad slug `AB`; URL `ftp://x`; missing name; duplicate slug | All 400 in standard shape | Zainab | FR-SITE-01 | |
| T-22 | Ownership | User 1 creates a site; user 2 GETs it; admin GETs it; GET `/sites/999999` | 404; 200; 404 | Zainab | FR-SITE-02, 04 | |
| T-23 | /records alias | GET `/records` with user 1's cookie | Same list as `/sites` | Zainab | FR-SITE-03 | |
| T-24 | PATCH | Set `cache_ttl_s` to 99999; then to 120 | 400; then 200 with new value | Zainab | FR-SITE-05 | |
| T-25 | DELETE | Delete the site; GET it again | 200; then 404 | Zainab | FR-SITE-06 | |
| T-26 | Admin route | GET `/admin/users` as admin, as normal user, with no cookie | 200 (no hashes); 403; 401 | Ali | FR-ADMIN-01, FR-ROLE-02 | |
| T-27 | ?all=true | GET `/sites?all=true` as normal user, then as admin | 403; 200 with all sites | Zainab | FR-SITE-02 | |
| T-28 | Password hashes | psql `SELECT id, email, password_hash FROM users;` | Hashes start with `$2b$` | Zainab | FR-SEC-04 | |
| T-29 | JWT contents | Decode the token from the cookie (jwt.io or Python) | Header `HS256`; claims `sub`, `role`, `iat`, `exp`; `exp − iat` = 1800 s | Ali | FR-AUTH-04 | |
| T-30 | Secrets and seed | `git ls-files \| grep "\.env$"`; `git grep -n "JWT_SECRET=\|FERNET_KEY="`; run seed twice | Nothing; only empty values in `.env.example`; one admin | Ali | FR-SEC-01, 02, FR-ROLE-03 | |
| T-31 | Smoke test | On merged `main`, from `mini-cloudflare/`: `bash scripts/smoke.sh` (health 200; register 201; bad email 400; me no cookie 401; login 200; me 200; POST site 201; GET sites 200; GET site 200; GET 999999 404; admin as user 403; admin no cookie 401; logout 200; me after logout 401) | 14 × PASS, exit code 0 | Zoha | FR-EVID-02 | |
| T-32 | Commits from all | `git shortlog -sn` on `main` | Three names | Ali | FR-GIT-01 | |
| T-33 | Evidence complete | Walk the 7 evidence folders against §9.4 | Every row has a file; report has a caption for each | Zoha | FR-EVID-01, 04 | |
| T-34 | README works | Fresh clone in a new folder; follow README only | Backend starts, `/docs` loads, sockets run | Zoha | FR-EVID-03 | |
| T-35 | (Could) Wireshark handshake | Capture on loopback/Wi-Fi with filter `tcp.port == 9000` during test 4 | SYN, SYN-ACK, ACK visible | Zoha | Could | |

---

## 14. Risks & Limitations

### 14.1 Risks

| ID | Risk | Chance | Impact | What we do |
|---|---|---|---|---|
| R-01 | One day is very tight | High | High | Small tasks, clear order, halfway check; drop Could, then Should, never Must |
| R-02 | Ali's foundation is late, so Zainab and Zoha wait | Medium | High | A1 first thing; Zainab drafts `sites.py` from the agreed interfaces while waiting; Zoha's sockets need no backend |
| R-03 | Home Wi-Fi blocks phone ↔ laptop traffic (AP isolation, guest network) | Medium | High | Check with `ping` before the day; fallback 1: laptop joins the phone's own hotspot; fallback 2: Tailscale (§5.3) |
| R-04 | Firewall blocks tests 4 / whoami remote | High | Medium | Open TCP 9000 and 8000 in Z1 (§7.7) |
| R-05 | Postgres install or `listen_addresses` problems (especially Windows) | Medium | High | Install before the day; Zainab helps in G1 |
| R-06 | A secret gets committed | Low | High | `.gitignore` is the first commit; check in A7; if it happens, make new keys |
| R-07 | Merge conflicts | Low | Medium | One owner per file; report parts in separate files; one merge at a time |
| R-08 | A broken change reaches `main` (there is no review step) | Medium | Medium | Merge `main` into your branch and test before merging; one merge at a time; run `smoke.sh` after merges (Z5) |
| R-09 | Zoha or Zainab has no second device at home | Low | Medium | Borrow a family member's phone or laptop on the same Wi-Fi; else Tailscale (§5.3) |
| R-10 | TA does not accept Mini Cloudflare or a 3-person group | Low | High | Ask early (OD-01, OD-02); sites already act as form records |
| R-11 | A member cannot explain their part in the viva | Medium | High | Everyone writes their own report part; rehearsal in Session 4 |

### 14.2 Limitations (state these honestly in the report)

- HS256 uses one shared secret. Fine for one backend, wrong for many services.
- No token revocation. Logout only clears the cookie; a stolen token works until `exp`.
- No login brute-force limiter in Phase 1.
- Plain HTTP only, so `COOKIE_SECURE=false` until HTTPS in Phase 3.
- Runs on laptops only. No VM, Nginx or Docker yet.
- Each member has their own DB and keys, so data made on one laptop cannot be read on another.

---

## 15. Open Decisions

| ID | Question | Who decides | Default until decided |
|---|---|---|---|
| OD-01 | The PDF says group size 2; we are 3. Is the scope the same? | TA | Same scope, bigger split (this plan) |
| OD-02 | Is Mini Cloudflare approved, with sites as the "form records"? | TA | Yes, proceed |
| OD-03 | What is the exact deadline (date and time)? | Course / TA | End of the planned day |
| OD-04 | Report format: Markdown → PDF, or Word? | All three | `report/report.md`, exported to PDF |
| OD-05 | ~~Update `GIT_GUIDE.md` to match this plan~~ **Done** (2026-12-09): personal branches, each member merges their own branch into `main` (no pull requests), task IDs, file ownership | All three | — |
| OD-06 | ~~Which network for the tests (home Wi-Fi, university Wi-Fi, phone hotspot)?~~ **Decided** (2026-12-09): we work from three homes, so each member's home Wi-Fi with their own phone as the partner device; all laptops on Linux (§5.3) | All three, in kickoff | — |
| OD-09 | Does the TA accept a phone (or Tailscale `100.x` IPs) as the partner machine for tests 2, 4, whoami remote and 5432 refused? | TA | Yes: a phone on the same Wi-Fi behaves exactly like a partner laptop |
| OD-07 | Format of the viva / demo (live, recorded, per member)? | TA | Live, each member explains their own part |
| OD-08 | Split `system.py` into `health.py` and `whoami.py` (differs from the master doc)? | All three | Yes, split (one owner per file) |

---

## 16. Glossary

| Term | Meaning |
|---|---|
| `0.0.0.0` (bind) | Listen on every network interface of the machine |
| 4-tuple | Client IP, client port, server IP, server port: the four values that identify one TCP connection |
| Admin | A user with role `admin`; can use `/admin/...` routes |
| AP isolation | A Wi-Fi setting that stops devices on the same Wi-Fi from talking to each other |
| bcrypt | A slow, salted, one-way password hash; hashes start with `$2b$` |
| Ciphertext | Encrypted, unreadable data |
| Connected socket | The new socket `accept()` returns for one client; it carries the data |
| Cookie | Small data the server asks the browser/curl to send back on every request |
| CRUD | Create, Read, Update, Delete |
| CSRF | An attack where another site makes your browser send a request; reduced by `SameSite=Strict` |
| curl | Command-line tool to send HTTP requests |
| ESTABLISHED | Socket state after the 3-way handshake succeeds |
| Fernet | Symmetric encryption from the `cryptography` library (same key encrypts and decrypts) |
| Hash | One-way fingerprint of data; cannot be turned back into the password |
| HS256 | HMAC with SHA-256; the JWT signing method that uses one shared secret |
| HttpOnly | Cookie flag: JavaScript cannot read the cookie |
| JWT | JSON Web Token: base64 header + claims + signature; signed, **not** encrypted |
| LAN IP | The laptop's address on the local network, e.g. `192.168.1.5` |
| Listening socket | The socket that `bind()` + `listen()` create; it only waits for new clients |
| LOCAL / REMOTE | Our verdict: client is on the same machine / on another machine |
| Loopback (`127.0.0.1`) | Address that always means "this same machine"; traffic never leaves the PC |
| Origin | The real website behind Mini Cloudflare (its URL is stored encrypted) |
| ORM | Object-Relational Mapper: work with Python classes instead of writing SQL text |
| Port | Number that picks one program on a machine (8000 API, 5432 DB, 9000 sockets) |
| Pydantic | Library that checks request data against a class |
| REST | Style of API where URLs are resources and HTTP methods are actions |
| SameSite=Strict | Cookie flag: the browser sends the cookie only to the same site |
| Slug | Short lowercase name used in URLs, e.g. `booknook` |
| Smoke test | A quick script that checks the main features still work |
| Socket | One end of a network connection: IP address + port |
| Status code | Number in the HTTP reply that says what happened (200 OK, 404 Not Found, ...) |
| uvicorn | The server program that runs the FastAPI app |
