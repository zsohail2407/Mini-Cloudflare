# Mini Cloudflare — Software Requirements Specification (Phase 1 + Phase 2)

| Item | Value |
|---|---|
| **Project** | Mini Cloudflare — CN Project 01 "Secure Full-Stack Web Application". **Phase 1: Backend, Database & Sockets** (done) · **Phase 2: Frontend, Integration & VM Deployment** (current) |
| **Course** | Computer Networks, BSCS Semester III, ITU Lahore |
| **Instructor / TAs** | Dr. Anam Zahid / Phase 1: Kiren Saleem, Syed Zain ali Kazmi · Phase 2: Fatima Abdul Raheem, Mubeen Butt |
| **Group** | 23 |
| **Members** | Member 1: Ali Zafar Awan (BSCS25042) · Member 2: Zainab Tariq (BSCS25086) · Member 3: Zoha Sohail (BSCS25020) |
| **Group Leader** | None. Decisions are taken by all three together. |
| **Document version** | 2.0 (adds Phase 2) |
| **Status** | Phase 1 delivered · Phase 2 draft, for team review |
| **Date** | 2026-12-09 |
| **Timeline** | Each phase: 1 day, split into 4 work sessions of about 2 hours each |

**One-line pitch:** a FastAPI backend where website owners register their sites (stored encrypted in PostgreSQL), plus a Python socket program that shows whether a client is connecting from the same PC (LOCAL) or from another PC on the network (REMOTE). **Phase 2** adds a Vue 3 frontend and deploys the app on **two VirtualBox VMs**: VM1 runs Nginx with the frontend and forwards `/api/` to VM2, which runs the backend and PostgreSQL. A phone or another laptop opens the app through the laptop.

**How to read this document:** the Phase 1 text and tasks (A1–A8, G1–G8, Z1–Z8) are unchanged and still true. Phase 2 adds new parts, each marked **(Phase 2)**: §1.3–1.5, §2.2–2.4, §3, §4.2, §5.10–5.18, §6.11–6.14, §7.9–7.16, §8, §9, §10, §11.4–11.7, §12, §13.2, §14, §15 and §16.

**TA decision (2026-12-11, OD-16):** VMs are compulsory in Phase 2, either both VMs on one laptop or one VM on a partner's laptop. We use **Option A (both VMs on one laptop)** on every member's laptop, because we work from three homes; **Option B (VM1 and VM2 on two laptops)** is described in §5.17 for when two members meet. Our earlier Docker design is kept in Appendix A for Phase 3.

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
- [Appendix A: Docker design kept for Phase 3](#appendix-a-docker-design-kept-for-phase-3-not-used-in-phase-2)

---

## 1. Introduction

### 1.1 Purpose

This document says **what** we build in Phase 1 and Phase 2, **how** the parts talk to each other, and **who** builds each part. All three members use it as the single reference. Task order and progress live in [TASK_ORDER.md](TASK_ORDER.md).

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

**In Phase 2 we add (Phase 2):**

5. **A Vue 3 + Vite frontend** (`frontend/`) with pages to register, log in, change the password, add a site (the "form with 3+ fields"), and list, edit and delete sites. It calls the API with relative URLs (`/api/v1/...`) through plain `fetch`, holds no secrets and does no crypto, and learns the current user from `GET /api/v1/auth/me`.
6. **Integration on the laptop:** the Vite dev server (port 5173) forwards `/api` to the Phase 1 backend on `127.0.0.1:8000`.
7. **Two VirtualBox VMs** (Ubuntu Server 24.04) on a host-only network `192.168.20.0/24`, built by every member on their own laptop:
   - **VM1 `bscs25020-web`** (`192.168.20.10`): Nginx serves the built frontend and forwards `/api/` to `http://api.lab.local:8000`.
   - **VM2 `bscs25020-api`** (`192.168.20.20`): the Phase 1 backend under gunicorn with uvicorn workers (systemd), and PostgreSQL that only listens on `127.0.0.1`.
8. **Remote testing, two options:** a phone on the same Wi-Fi, or another laptop (on the same Wi-Fi, or a teammate's laptop over Tailscale), opens `http://<laptop LAN IP>:8080`. VirtualBox forwards that port to VM1's Nginx; VM2's ports 8000 and 5432 stay unreachable for them.
9. **Phase 2 evidence and report** (`report/phase2/`) with the addressing table and answers to Phase 2 Q1–Q5.

The Phase 1 backend code is reused. The only backend changes are `gunicorn` in `requirements.txt` and two extra fields in `/whoami` (FR-WHO-03).

### 1.4 Real-life example

Sara runs a small online shop at `http://127.0.0.1:5001`. She registers on Mini Cloudflare, logs in and adds her site `booknook` with its origin URL and a secret. The database stores the URL and secret as unreadable ciphertext. When Sara asks for her site, the API decrypts the URL and shows the secret as `****abcd`. Another user who asks for Sara's site gets `404`. A friend calls `/whoami` from another laptop and sees `remote` with the friend's own IP. When the friend tries to reach the database port 5432 directly, the connection is refused.

**In Phase 2 (Phase 2):** Sara does all of this in a browser. On the laptop that runs the VMs she opens `http://192.168.20.10`; her friend opens `http://<laptop LAN IP>:8080` on a phone or on another laptop. Both only ever talk to VM1. Nginx gives them the Vue pages and passes every `/api/` request on to VM2, where the backend talks to PostgreSQL on the same VM. If the VMs reboot, every service starts again by itself.

### 1.5 Definitions

| Term | Meaning in this document |
|---|---|
| API | The FastAPI backend, all routes under `/api/v1` |
| DB | PostgreSQL 16+ database named `minicf` |
| Site / record | One row in the `sites` table. The PDF calls these "form records". |
| Server laptop | The laptop running the program under test |
| Partner device | A second device on the same Wi-Fi as the server laptop, used to connect "from outside". For us it is the member's own phone (Termux on Android, a-Shell on iPhone), because we work from three different homes |
| Session | One work block of about 2 hours. Each phase has 4 sessions in one day. |
| Host laptop (Phase 2) | The member's own laptop that runs VirtualBox. On the lab network it is `192.168.20.1`. |
| VM1 (Phase 2) | VirtualBox VM `bscs25020-web`, `192.168.20.10`: Nginx + the built frontend |
| VM2 (Phase 2) | VirtualBox VM `bscs25020-api`, `192.168.20.20`: the backend under gunicorn + PostgreSQL on `127.0.0.1` |
| Lab network (Phase 2) | The VirtualBox host-only network `192.168.20.0/24` (`vboxnet0` on Linux): host `.1`, VM1 `.10`, VM2 `.20`, DHCP off |
| NAT adapter (Phase 2) | Adapter 1 of each VM: internet access for `apt` and `pip`, through VirtualBox (`10.0.2.15`, gateway `10.0.2.2`) |
| Port forwarding (Phase 2) | A VirtualBox NAT rule: connections to the host's port 8080 go to VM1's port 80. This is how a phone or another laptop reaches VM1 |
| XX (Phase 2) | The third number of the lab subnet: the last two digits of the lowest roll number in the group (BSCS25**020** → `20`) |
| Option A / Option B (Phase 2) | A: both VMs on one laptop (our plan). B: VM1 on one laptop and VM2 on a partner's laptop (§5.17) |
| Deployment host (Phase 2) | The one laptop used for the final full run and the "Done when" evidence (Ali's Linux laptop, OD-11) |
| Remote client (Phase 2) | A phone or another laptop that opens the app over the network (§5.16) |
| Frontend (Phase 2) | The Vue 3 app in `frontend/`. In development Vite serves it on port 5173; on VM1 Nginx serves its build. |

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
| G-09 (Phase 2) | The frontend pages (register, login, change password, record form, record list) work against the backend on the laptop, using only relative `/api/v1` URLs |
| G-10 (Phase 2) | Every member runs VM1 and VM2 on their own laptop, on the host-only network, with the static IPs and hostnames of §5.11 |
| G-11 (Phase 2) | `http://192.168.20.10` loads the app; login, the form and the records list work through Nginx |
| G-12 (Phase 2) | `/health` through VM1 shows `bscs25020-api` and `database: true`; `/whoami` through VM1 shows `192.168.20.10` as the client and `X-Real-IP` = the real client |
| G-13 (Phase 2) | After both VMs reboot, Nginx, the backend and PostgreSQL start by themselves and the data is still there |
| G-14 (Phase 2) | A phone or another laptop uses the app through port 8080, and cannot reach ports 8000 or 5432 |
| G-15 (Phase 2) | Phase 2 evidence (hostname visible in every screenshot) and a report with Phase 2 Q1–Q5 |

### 2.3 Non-Goals (we will NOT do these in Phase 1)

- The reverse proxy itself (forwarding, cache, rate limit, IP blocking, request logs, stats)
- The dummy apps (BookNook, TaskPad) and the demo script
- The Vue 3 frontend, Nginx, VM deployment, systemd (Phase 2)
- HTTPS, UFW firewall rules, Nginx 429 rate limit, Docker Compose (Phase 3)
- Token revocation, login brute-force protection, multiple backend servers
- Anything not in the Phase 1 PDF

The `sites` table already has the columns later phases need, so nothing gets rebuilt.

**Not in Phase 2 either (Phase 2):**

- Docker: Phase 3 (our design is kept in Appendix A)
- HTTPS / TLS, `COOKIE_SECURE=true`, UFW firewall rules, Nginx 429 rate limit (Phase 3)
- The Mini Cloudflare proxy features themselves (cache, rate limit, IP blocking, request logs, stats)
- A DNS server of our own: VM1 finds `api.lab.local` through its `/etc/hosts`
- CORS settings: the frontend and the API share one origin, so none are needed
- UI or state libraries (axios, Pinia, Vuetify, Tailwind): plain `fetch` and plain CSS only
- Changes to the database tables or to the API routes (other than the two extra `/whoami` fields)
- Moving the Phase 1 socket programs onto the VMs (they stay on the host; the Phase 1 evidence stands)
- Starting the VMs automatically when the laptop boots (the PDF asks that the **services** survive a VM reboot)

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
| Frontend (Phase 2) | Vue 3 + Vite, vue-router, plain `fetch`; Node.js 22 LTS + npm on the laptop only |
| VMs (Phase 2) | VirtualBox 7 on every laptop (Linux: Ali, Zainab; Windows: Zoha), two Ubuntu Server 24.04 LTS VMs, user `lab` |
| Web server (Phase 2) | Nginx on VM1, port 80: serves the frontend build and forwards `/api/` to VM2 |
| App server (Phase 2) | gunicorn with uvicorn workers on VM2, `192.168.20.20:8000`, run by systemd |
| Database (Phase 2) | PostgreSQL 16 on VM2, `127.0.0.1:5432` only |
| Lab network (Phase 2) | VirtualBox host-only network `192.168.20.0/24` (host `.1`, VM1 `.10`, VM2 `.20`), plus a NAT adapter per VM for `apt` |
| Remote clients (Phase 2) | Own phone on the same Wi-Fi (Phase 1 setup), another laptop on the same Wi-Fi, or a teammate's laptop over Tailscale, through port 8080 on the host |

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
| US-10 (Phase 2) | As a site owner, I want to register, log in, change my password and log out in a browser, so that I do not need curl. |
| US-11 (Phase 2) | As a site owner, I want a form to add a site and a list of my sites with edit and delete buttons. |
| US-12 (Phase 2) | As an admin, I want an admin page with all users and all sites, which a normal user cannot open. |
| US-13 (Phase 2) | As a student, I want to build both VMs on my own laptop and have the app work although the web server and the backend run on different machines. |
| US-14 (Phase 2) | As a student, I want to see that the backend sees Nginx (`192.168.20.10`) as the client, while `X-Real-IP` carries the real client's IP. |
| US-15 (Phase 2) | As a TA, I want to reboot both VMs and see the app work again without anyone touching it. |
| US-16 (Phase 2) | As a friend with a phone or another laptop, I want to open the app through the laptop, and I must not be able to reach the backend or the database directly. |

---

## 4. Scope & Priorities

**Must** = graded in the PDF, do first. **Should** = makes the project clearly better, do if on time. **Could** = only if everything else is green.

### 4.1 Phase 1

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

### 4.2 Phase 2 (Phase 2)

| Priority | Item | Owner |
|---|---|---|
| Must | Vite + Vue project, `vite.config` proxy, `api.js` (relative URLs, plain `fetch`), router with login guard | Zainab |
| Must | Register, login, change-password pages; logout; current user and role from `/auth/me` | Zainab |
| Must | Record form (3+ fields: name, slug, origin URL, secret) and records list | Zoha |
| Must | Host-only network `192.168.20.0/24` (DHCP off), static IPs with netplan, hostnames, `api.lab.local` in VM1's `/etc/hosts` | Ali |
| Must | VM1: Nginx with the PDF's config (`try_files`, `/api/` → `http://api.lab.local:8000` with `X-Real-IP` and `X-Forwarded-For`), the build in `/var/www/app` | Ali |
| Must | VM2: gunicorn + uvicorn workers on `192.168.20.20:8000` as a systemd service | Zainab |
| Must | VM2: PostgreSQL on `localhost` only, `pg_hba.conf` only `127.0.0.1/32` with scram-sha-256 | Zoha |
| Must | `/whoami` through VM1: backend log shows `192.168.20.10`, `X-Real-IP` shows the real client | Ali |
| Must | Services come back after both VMs reboot; data survives | Zainab (check), Ali (Nginx), Zoha (PostgreSQL) |
| Must | Remote test from a phone or another laptop through port 8080; 8000 and 5432 refused | Ali (Zainab and Zoha repeat it) |
| Must | Phase 1 database evidence redone on VM2 (encrypted row, `$2b$` hashes, health true/false) | Zoha |
| Must | Evidence for every row of PDF §4, report with Q1–Q5 | All (Ali assembles) |
| Should | Edit form (PATCH name and settings) and delete button | Zoha |
| Should | Admin page (all users, all sites) | Zoha |
| Should | Status page showing `/health` and `/whoami` in the browser | Ali |
| Should | `smoke.sh` through VM1, from the host and from another laptop | Ali |
| Should | README "Deploy on two VMs" and "Test from a phone or another laptop" | Ali |
| Could | Option B: VM1 and VM2 on two laptops (§5.17), if two members meet | Ali |
| Could | A bridged third adapter on VM1, so `X-Real-IP` shows the phone's own IP (OD-18) | Ali |
| Could | `tcpdump` on VM2 showing source `192.168.20.10` for proxied requests | Ali |
| Could | Nicer CSS (still plain CSS) | Zainab |
| Won't (Phase 2) | Docker, HTTPS, UFW, 429 rate limit, the proxy features | — |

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

### 5.10 Phase 2 architecture (Phase 2)

Every member builds the same two VMs on their own laptop (Option A). Browsers only ever talk to VM1: Nginx serves the frontend files and forwards every `/api/` request to VM2. Only the backend on VM2 can reach PostgreSQL, because PostgreSQL listens on `127.0.0.1`.

```mermaid
flowchart LR
  subgraph R["Remote clients (same Wi-Fi, or Tailscale)"]
    PH["Phone"]
    OL["Another laptop"]
  end
  subgraph H["Host laptop · VirtualBox · LAN IP e.g. 192.168.1.5"]
    B["Browser / curl / ssh<br/>192.168.20.1 on vboxnet0"]
    PF["VirtualBox NAT<br/>port forward :8080 → VM1:80"]
    subgraph LAB["host-only network 192.168.20.0/24 · DHCP off"]
      W["VM1 · bscs25020-web<br/>192.168.20.10<br/>Nginx :80, /var/www/app"]
      subgraph V2["VM2 · bscs25020-api · 192.168.20.20"]
        A["gunicorn + uvicorn workers<br/>192.168.20.20:8000 (systemd)"]
        D[("PostgreSQL 16<br/>127.0.0.1:5432")]
      end
    end
  end
  PH -->|"http://LAN-IP:8080"| PF
  OL -->|"http://LAN-IP:8080 or 100.x:8080"| PF
  PF --> W
  B -->|"http://192.168.20.10"| W
  W -->|"/api/ → http://api.lab.local:8000<br/>+ X-Real-IP, X-Forwarded-For"| A
  A -->|"TCP 127.0.0.1:5432<br/>scram-sha-256"| D
  PH -.->|":8000 and :5432 refused"| H
```

Each VM also has a NAT adapter (not drawn) that gives it internet access through VirtualBox for `apt` and `pip`. The lab network has no gateway and no internet; it only connects the host and the two VMs.

**Development on the laptop** (for every frontend change), with the Phase 1 backend:

```mermaid
flowchart LR
  B["Browser<br/>localhost:5173"] --> V["Vite dev server :5173<br/>serves the Vue pages"]
  V -->|"proxy /api"| A["Phase 1 backend on the host<br/>uvicorn 127.0.0.1:8000"]
  A --> D[("Phase 1 PostgreSQL<br/>on the host")]
```

**Why relative URLs?** In development Vite forwards `/api`; on VM1 Nginx forwards it. The frontend code never changes and never needs to know the backend's address. Same origin also means no CORS setup is needed, and the `SameSite=Strict` cookie from Phase 1 keeps working, on `192.168.20.10` and through port 8080 alike.

### 5.11 Lab network and addressing plan (Phase 2)

**XX rule (PDF):** XX = the last two digits of Partner A's roll number, the lower one. Our lowest roll number is **BSCS25020** (Zoha), so **XX = 20**, the lab subnet is **`192.168.20.0/24`**, and `<rollnoA>` = **`bscs25020`** (OD-12).

| Machine | Hostname | Adapter 1: NAT | Adapter 2: lab network | Default gateway | MAC of adapter 2 (from `ip link`) | Role |
|---|---|---|---|---|---|---|
| Host laptop | (own) | — | `vboxnet0` (Windows: "VirtualBox Host-Only Ethernet Adapter"): `192.168.20.1/24` | own Wi-Fi router | `0a:00:27:00:00:00` | Browser, curl, ssh, VirtualBox |
| VM1 | `bscs25020-web` | `enp0s3`, `10.0.2.15` (DHCP) | `enp0s8`: `192.168.20.10/24` (static) | `10.0.2.2` via NAT only | `08:00:27:c7:ed:33` | Nginx + frontend |
| VM2 | `bscs25020-api` | `enp0s3`, `10.0.2.15` (DHCP) | `enp0s8`: `192.168.20.20/24` (static) | `10.0.2.2` via NAT only | `08:00:27:c3:a7:dc` | Backend + PostgreSQL |

Fill the MAC column from the **deployment host** (OD-11) and copy the table into the report.

**Rules:**

- The lab addresses are static (netplan, §7.11). The host-only network's DHCP server is **off**.
- The lab adapter has **no gateway**: the VMs and the host reach each other directly (on-link). Each VM's only default route goes out through its NAT adapter. Both VMs show `10.0.2.15` on the NAT adapter, because each VM has its own private VirtualBox NAT.
- Every member builds the **same** VMs with the **same** IPs and hostnames. A host-only network exists only inside one laptop, so the three copies never clash, and screenshots look the same.
- The VM prompt shows the hostname: `lab@bscs25020-web:~$`.
- VM1's `/etc/hosts` has `192.168.20.20  api.lab.local`. Nginx uses this name, never the IP.

**Subnet facts (for Q1):** network `192.168.20.0`, broadcast `192.168.20.255`, usable hosts `2^8 − 2 = 254` (`.1` to `.254`).

**Ports in Phase 2:**

| Component | Runs on | Listens on | Port | Reachable from |
|---|---|---|---|---|
| Nginx | VM1 | `0.0.0.0` | 80 | Host (lab network); phones and other laptops through the port forward |
| Port forward | Host (VirtualBox) | `0.0.0.0` | 8080 → VM1:80 | Phones, other laptops (LAN and Tailscale) |
| Backend (gunicorn) | VM2 | `192.168.20.20` | 8000 | VM1 and the host, over the lab network only |
| PostgreSQL | VM2 | `127.0.0.1` | 5432 | VM2 only |
| SSH | VM1, VM2 | `0.0.0.0` | 22 | The host, over the lab network |
| Vite dev server | Host | `localhost` | 5173 | The laptop's own browser |
| Phase 1 backend (dev only) | Host | `127.0.0.1` | 8000 | The Vite proxy |

**Linux and Windows hosts** work the same way. Only creating the host-only network differs: Linux needs `/etc/vbox/networks.conf` first (§7.10).

### 5.12 Frontend pages and routes (Phase 2)

vue-router in **history mode** (`createWebHistory`), so URLs look like `/sites`, not `/#/sites`. That is why Nginx needs `try_files $uri /index.html`.

| Path | View file | Who can open it | Calls | Owner |
|---|---|---|---|---|
| `/` | — | everyone | redirects to `/sites` | Zainab |
| `/login` | `LoginView.vue` | everyone | `POST /auth/login`, then `GET /auth/me` | Zainab |
| `/register` | `RegisterView.vue` | everyone | `POST /auth/register`, then go to `/login` | Zainab |
| `/change-password` | `ChangePasswordView.vue` | logged in | `POST /auth/change-password` | Zainab |
| `/sites` | `SitesView.vue` (records list) | logged in | `GET /sites` (`?all=true` for admin), `DELETE /sites/{id}` | Zoha |
| `/sites/new` | `SiteFormView.vue` (create) | logged in | `POST /sites` | Zoha |
| `/sites/:id/edit` | `SiteFormView.vue` (edit) | logged in | `GET /sites/{id}`, `PATCH /sites/{id}` | Zoha |
| `/admin` | `AdminView.vue` | admin | `GET /admin/users`, `GET /admin/sites` | Zoha |
| `/status` | `StatusView.vue` | everyone | `GET /health`, `GET /whoami` | Ali |
| anything else | — | everyone | redirects to `/sites` | Zainab |

**Nav bar (`App.vue`, Zainab):** when logged out: Login, Register, Status. When logged in: Sites, Add site, Change password, Status, Admin (only if `role == "admin"`), the user's email and role, and a Logout button.

**Route guard (`router.js`, Zainab):** routes carry `meta: { auth: true }` or `meta: { admin: true }`. Before each navigation the guard calls `loadMe()` once (if not done yet). Not logged in on an `auth` route → `/login?next=<path>`. Logged in but not admin on an `admin` route → `/sites`.

### 5.13 Message formats in Phase 2 (Phase 2)

- The JSON shape from §5.4 does not change. The frontend reads `ok`, then `data` or `error.message`.
- **`/whoami` (I-16)** gets two extra fields, the raw header values (or `null` when absent):

  ```json
  { "ok": true, "data": { "client_ip": "192.168.20.10", "server_ip": "192.168.20.20", "verdict": "remote",
    "x_real_ip": "192.168.20.1", "x_forwarded_for": "192.168.20.1" } }
  ```

  | Who calls | Address used | `client_ip` | `x_real_ip` |
  |---|---|---|---|
  | The host laptop, through Nginx | `http://192.168.20.10` | `192.168.20.10` | `192.168.20.1` |
  | A phone or another laptop, through the port forward | `http://<LAN IP>:8080` | `192.168.20.10` | the device's own IP on Ali's laptop, e.g. `192.168.100.132`; some setups show `10.0.2.2` (§5.16) |
  | The host laptop, straight to the backend | `http://192.168.20.20:8000` | `192.168.20.1` | `null` |

- **`/health`:** `{"ok": true, "data": {"hostname": "bscs25020-api", "ip": "192.168.20.20", "database": true}}`.
- **When the backend is down,** Nginx answers `502 Bad Gateway` with an HTML page, not our JSON. `api.js` turns any non-JSON reply into the error "Backend not reachable".

### 5.14 Order of messages through Nginx (Phase 2)

One browser request becomes **two TCP connections**: client → Nginx, and Nginx → backend. The backend only sees the second one.

```mermaid
sequenceDiagram
  participant B as Browser on the host (192.168.20.1)
  participant N as Nginx on VM1 (192.168.20.10)
  participant A as FastAPI on VM2 (192.168.20.20)
  participant D as PostgreSQL on VM2 (127.0.0.1)
  B->>N: GET http://192.168.20.10/sites (TCP connection 1)
  N-->>B: /index.html via try_files, then the JS and CSS files
  B->>N: GET /api/v1/auth/me (cookie sent: same origin)
  N->>N: api.lab.local → 192.168.20.20 (/etc/hosts)
  N->>A: GET /api/v1/auth/me (TCP connection 2, source 192.168.20.10)<br/>X-Real-IP: 192.168.20.1
  A->>D: SELECT user (ORM, TCP to 127.0.0.1:5432)
  D-->>A: row
  A-->>N: 200 {"ok": true, "data": {id, email, role}}
  N-->>B: 200 (same body)
```

The cookie belongs to the address in the browser bar (`192.168.20.10`, or `<LAN IP>:8080` on a phone). The browser never learns the backend's address.

### 5.15 Error handling in the frontend (Phase 2)

| Situation | What the page does |
|---|---|
| API returns `ok: false` (400, 404 …) | Shows `error.message` in red near the form; the form keeps what the user typed |
| 401 on a protected page | Clears the session, goes to `/login?next=<page>` |
| 403 (normal user on admin data) | Shows "Admin only" and offers a link back to `/sites` |
| 404 on `/sites/:id/edit` | Shows "Site not found" and a link back to the list |
| Non-JSON reply (Nginx 502/504) or network error | Shows "Backend not reachable" |
| Request still running | Submit button disabled and shows "Saving…" (no double submit) |
| Delete button | Asks `confirm("Delete <name>?")` first |

### 5.16 Remote test clients: phone or another laptop (Phase 2)

The lab network only exists inside the laptop, so a phone or another laptop cannot open `192.168.20.10`. Instead, VirtualBox **forwards port 8080 of the host to port 80 of VM1** (set up in A9, §7.11). Every remote test can use **either** kind of device. Write in the evidence caption which one you used.

| Option | Who uses it | How | Address to open |
|---|---|---|---|
| **A. Own phone, same Wi-Fi** | Zoha, Zainab (phones set up in Phase 1, §5.3) | Phone browser; Termux / a-Shell for `curl` and `nc` | `http://<laptop LAN IP>:8080` |
| **B. Another laptop, same Wi-Fi** | Anyone (e.g. a family member's laptop) | Browser; `curl`; `BASE=… bash scripts/smoke.sh` (Git Bash on Windows) | `http://<laptop LAN IP>:8080` |
| **C. A teammate's laptop from their own home** | Ali (deployment host) with Zoha or Zainab | Tailscale on both laptops, same tailnet (or the host shares its machine with the teammate's account) | `http://<host's 100.x.y.z>:8080` |

**Before testing:**

1. Find the laptop's LAN IP (`ip a` / `ipconfig`). The phone or other laptop must be on the same Wi-Fi, with mobile data off.
2. Check the forward: on the host, `sudo ss -tlnp | grep 8080` shows VirtualBox listening.
3. **Firewall:** VirtualBox's port 8080 is a normal program on the host, so the host firewall applies. Linux with ufw on: `sudo ufw allow 8080/tcp`. Windows: allow VirtualBox when Windows asks, or add an inbound rule for TCP 8080.
4. **Stop the Phase 1 backend on the host** (or run it on `127.0.0.1` only). Phase 1 opened port 8000 in the firewall, so a uvicorn on `0.0.0.0:8000` would answer the "8000 refused" test.
5. If the Wi-Fi blocks devices from each other (AP isolation), use the phone's hotspot or Tailscale (same fallbacks as Phase 1, §5.3).

**What a remote client must see:** the app works through port 8080; `curl http://<LAN IP>:8000/api/v1/health` and `nc -vz <LAN IP> 5432` are **refused**, because the host forwards neither port and VM2 is only on the lab network.

**Which IP does Nginx see?** On Ali's laptop (VirtualBox 7.2.6 on Linux) the port forward keeps the device's address, so `X-Real-IP` shows the phone's own IP (tested 2026-12-25: `192.168.100.132`). Opening `http://127.0.0.1:8080` on the laptop itself shows VirtualBox's gateway `10.0.2.2` instead. Other VirtualBox versions may show `10.0.2.2` for every device, so write down what you see. This is good material for Q4. Only if you see `10.0.2.2` and the TA wants the phone's own IP (OD-18), add a third adapter to VM1 set to **Bridged** (DHCP from the home router) and open `http://<VM1's bridged IP>` from the phone instead.

### 5.17 Option B: the two VMs on two laptops (Phase 2)

The TA also allows running VM2 on a partner's laptop. We only do this when two members are in the same place (Could, T-62); the plan and all evidence use Option A.

| Step | What to do |
|---|---|
| 1. Be on one network | Both laptops on the same Wi-Fi, or on one phone's hotspot (often more reliable for VMs) |
| 2. Split the VMs | Laptop X runs VM1, laptop Y runs VM2. Use your already-built VMs, or copy one: File → Export Appliance (`.ova`) → copy → File → Import Appliance |
| 3. Change adapter 2 | On both VMs: Settings → Network → Adapter 2 = **Bridged Adapter** → the laptop's Wi-Fi (or Ethernet) card. Nothing inside the VMs changes: same netplan, same IPs, same `/etc/hosts` |
| 4. Check | VM1: `ping -c 3 192.168.20.20` and `curl http://api.lab.local:8000/api/v1/health` |
| 5. Open the app from laptop X | Give laptop X an extra address in the lab subnet. Linux: `sudo ip addr add 192.168.20.1/24 dev <wifi>`. Windows (admin): `netsh interface ipv4 add address "Wi-Fi" 192.168.20.1 255.255.255.0`. Then browse `http://192.168.20.10`. Remove the address afterwards |

**Why it works:** both bridged adapters sit on the same Wi-Fi segment (one broadcast domain), so VM1 finds VM2 by ARP and talks to it directly, on-link, even though the router uses a different subnet. **If the ping fails,** the access point is dropping the VMs' traffic (AP isolation, or Wi-Fi bridging limits): use a phone hotspot or an Ethernet cable, or go back to Option A. On Wi-Fi, `ip neigh` on VM1 may show the partner laptop's MAC instead of VM2's, because VirtualBox rewrites MAC addresses when bridging over Wi-Fi.

### 5.18 Moving Phase 1 onto the VMs, task by task (Phase 2)

What each finished Phase 1 task becomes, and which Phase 2 task moves it. Phase 1 code is not rewritten: it is copied to VM2 and tested again.

| Phase 1 task | What it made | What changes on the VMs | Moved by | Owner |
|---|---|---|---|---|
| A1 Repo skeleton | Folders, `.gitignore`, `backend/.env.example` | + `node_modules/`, `dist/` ignored; `deploy/` folder | G9, A9 | Zainab, Ali |
| A2 Config, DB, models | Settings from `backend/.env`; DB at `127.0.0.1` | No code change. VM2 gets its own `backend/.env`; `DATABASE_URL` still uses `127.0.0.1` | G10 | Zainab |
| A3 Security helpers, deps | bcrypt, JWT, Fernet, 401/403 | No change; runs on VM2 | G10 | Zainab |
| A4 `main.py` + seed | uvicorn on the laptop | gunicorn + uvicorn workers on `192.168.20.20:8000` under systemd; seed runs on VM2 | G10 | Zainab |
| A5, A6 Auth routes, cookie/JWT evidence | Register, login, logout, change password, `/me` | Same routes, now used by the Vue pages; cookie flags checked again in the browser through Nginx | G11, G12 | Zainab |
| A7 Integration check | Admin 200/403/401, secrets, shortlog | Redone on the VMs, plus the reboot test | G13 | Zainab |
| A8 Report part | `report/phase1/parts/ali.md` | New part `report/phase2/parts/ali.md` | A14 | Ali |
| G1 Postgres user + DB | Local Postgres on `127.0.0.1` | Same steps on VM2, plus `pg_hba.conf` with only `127.0.0.1/32` | Z9 | Zoha |
| G2–G5 Schemas, sites, admin, health | Routes | No code change; tested through VM1; `/health` now reports `bscs25020-api` | Z13 | Zoha |
| G6 Status-code evidence | `curl -v` for 6 codes | Optional rerun through `http://192.168.20.10` (same codes) | Z13 (Could) | Zoha |
| G7 DB evidence | Encrypted rows, `$2b$`, health true/false, `ss` 5432, 5432 refused | Redone on VM2: psql, `systemctl stop postgresql`, `ss`, refused from VM1 and from a phone | Z13 | Zoha |
| G8 Report part | `report/phase1/parts/zainab.md` | New part `report/phase2/parts/zainab.md` | G14 | Zainab |
| Z1 IPs, firewall | Laptop and phone IPs; ports 9000/8000 opened | Lab network, static IPs, port forward 8080 (allowed in the host firewall) | A9 | Ali |
| Z2, Z3 Sockets + tests 1–4 | Host programs | Stay on the host; the Phase 1 evidence stands | — | Zoha |
| Z4 `/whoami` | local/remote verdict | + `x_real_ip`, `x_forwarded_for`; through Nginx the client is `192.168.20.10` | A11 | Ali |
| Z5 `smoke.sh` | 14 checks | Unchanged; run with `BASE=http://192.168.20.10/api/v1`, and from another laptop with `http://<LAN IP>:8080/api/v1` | A13 | Ali |
| Z6 README, evidence folders | Setup guide | + "Deploy on two VMs", "Test from a phone or another laptop", `report/phase2/evidence/` | A12 | Ali |
| Z7 Smoke test on `main` | Final check | Final check on the VMs, from the host and a remote client | A13 | Ali |
| Z8 Report part + join | `report/phase1/report.md` | New part and join in `report/phase2/` | Z14, A14 | Zoha, Ali |

The Phase 1 setup on the host (venv, local PostgreSQL) stays: it is the development backend for `npm run dev`.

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
| FR-EVID-01 | `report/phase1/evidence/` has 7 subfolders (see 9.4), with at least one file for every evidence row in the PDF. | M | Zoha (collects), all capture | T-33 |
| FR-EVID-02 | `scripts/smoke.sh` runs 14 API checks, prints PASS/FAIL per check, and exits non-zero if any fail. | S | Zoha | T-31 |
| FR-EVID-03 | `README.md` explains prerequisites, DB setup, venv, `.env`, running the backend, seed, smoke test and sockets. | S | Zoha | T-34 |
| FR-EVID-04 | The report includes setup, socket test table, whoami, DB link, status codes, JWT, encryption, Q1–Q5 and Git history. | M | All (Zoha assembles) | T-33 |
| FR-GIT-01 | `main` has commits from all three members, and every change reaches `main` by its author merging their personal branch (nobody commits directly on `main`). | M | All | T-32 |

### 6.11 Frontend (FR-FE) (Phase 2)

| ID | Requirement | Pri | Owner | Test |
|---|---|---|---|---|
| FR-FE-01 | The frontend is Vue 3 + Vite in `frontend/`, uses vue-router in history mode for the pages, and plain `fetch` for API calls. No other runtime libraries. | M | Zainab | T-36 |
| FR-FE-02 | Every API call goes through `src/api.js` and uses a relative URL (`/api/v1/...`). No absolute URL, no IP address, no port, no secret and no crypto appears in the frontend code or build. | M | Zainab (all views follow it) | T-36, T-41 |
| FR-FE-03 | The frontend learns the current user and role only from `GET /api/v1/auth/me`. It never reads, stores or sends the token itself: no `localStorage`, no `sessionStorage`, no `Authorization` header. The browser sends the HttpOnly cookie on its own. | M | Zainab | T-37 |
| FR-FE-04 | Register page: email, password, confirm password → `POST /auth/register`; on 201 go to `/login` with "Account created". Mismatched passwords are caught before sending. | M | Zainab | T-39 |
| FR-FE-05 | Login page: email, password → `POST /auth/login`; on 200 call `loadMe()` and go to `next` (default `/sites`). On 400/401 show `error.message`. | M | Zainab | T-36, T-39 |
| FR-FE-06 | Change-password page: old password, new password, confirm → `POST /auth/change-password`; shows success or `error.message`. | M | Zainab | T-40 |
| FR-FE-07 | The Logout button calls `POST /auth/logout`, clears the session and goes to `/login`. | M | Zainab | T-40 |
| FR-FE-08 | The route guard sends a logged-out user to `/login`, and a non-admin away from `/admin` (§5.12). The backend still checks everything; the guard is only for comfort. | M | Zainab | T-38 |
| FR-FE-09 | Record form (create): name, slug, origin URL, origin secret (4 fields) → `POST /sites`. On 201 go to `/sites`; on 400 show the server's message. | M | Zoha | T-42 |
| FR-FE-10 | Records list: `GET /sites`, a table with name, slug, origin URL, masked secret, cache settings, status, created date, and Edit / Delete buttons. Empty list shows "No sites yet". An admin sees a "Show all users' sites" switch (`?all=true`). | M | Zoha | T-42, T-43 |
| FR-FE-11 | Edit form: loads `GET /sites/{id}`, lets the user change name, `cache_enabled`, `cache_ttl_s`, `rate_limit_per_min`, and sends only those with `PATCH`. | S | Zoha | T-43 |
| FR-FE-12 | Admin page: tables of all users (id, email, role, created) and all sites. | S | Zoha | T-44 |
| FR-FE-13 | Status page: shows `/health` (hostname, IP, database) and `/whoami` (client IP, server IP, verdict, X-Real-IP, X-Forwarded-For). | S | Ali | T-55, T-56 |
| FR-FE-14 | `vite.config.js` proxies `/api` to `http://127.0.0.1:8000`, so the same relative URLs work in development. | M | Zainab | T-36 |
| FR-FE-15 | `npm run build` finishes with no errors and makes `frontend/dist/`. `node_modules/` and `dist/` are git-ignored. | M | Zainab | T-41 |

### 6.12 Lab network and VMs (FR-VM) (Phase 2)

| ID | Requirement | Pri | Owner | Test |
|---|---|---|---|---|
| FR-VM-01 | Every member runs two Ubuntu Server 24.04 VMs in VirtualBox 7 on their own laptop (Option A): VM1 `bscs25020-web` and VM2 `bscs25020-api`, user `lab`, OpenSSH installed. | M | Ali (guide), all | T-45 |
| FR-VM-02 | A host-only network `192.168.20.0/24` with the host at `192.168.20.1` and DHCP **off**. Each VM: adapter 1 = NAT, adapter 2 = host-only. | M | Ali | T-45, T-46 |
| FR-VM-03 | Static lab IPs with netplan: VM1 `192.168.20.10/24`, VM2 `192.168.20.20/24`, no gateway on the lab adapter. | M | Ali | T-46 |
| FR-VM-04 | Hostnames `bscs25020-web` and `bscs25020-api`; they show in every VM screenshot. | M | Ali | T-46, T-61 |
| FR-VM-05 | VM1 resolves `api.lab.local` to `192.168.20.20` through `/etc/hosts`. | M | Ali | T-48 |
| FR-VM-06 | VM1 and VM2 ping each other; the host pings both. | M | Ali | T-47 |
| FR-VM-07 | A VirtualBox NAT port forward sends the host's TCP 8080 to VM1's port 80. Nothing is forwarded to VM2. | M | Ali | T-56 |
| FR-VM-08 | Option B: VM1 and VM2 run on two laptops with bridged adapters and the same IPs (§5.17). | C | Ali | T-62 |

### 6.13 Deployment and integration (FR-DEP, FR-WHO) (Phase 2)

| ID | Requirement | Pri | Owner | Test |
|---|---|---|---|---|
| FR-DEP-01 | VM2 runs gunicorn with uvicorn workers bound to `192.168.20.20:8000` as the system user `minicf`, from the systemd unit `minicf-api` (enabled, `Restart=always`). | M | Zainab | T-51 |
| FR-DEP-02 | PostgreSQL 16 on VM2: `listen_addresses = 'localhost'`; `pg_hba.conf` lets `minicf` in to `minicf` only from `127.0.0.1/32` with `scram-sha-256` (plus `postgres` over the local socket for admin work); service enabled. | M | Zoha | T-49 |
| FR-DEP-03 | The backend reaches the database over TCP at `127.0.0.1` (`DATABASE_URL=postgresql+psycopg2://minicf:…@127.0.0.1:5432/minicf`). | M | Zainab, Zoha | T-49, T-54 |
| FR-DEP-04 | VM2 `backend/.env` holds its own `DATABASE_URL`, `JWT_SECRET`, `FERNET_KEY`, `COOKIE_SECURE=false`, `SERVER_IP=192.168.20.20`, `ADMIN_EMAIL`, `ADMIN_PASSWORD`; mode 640; never committed. The code reaches VM2 with `git archive`, so no `.env` or `venv/` is copied from the laptop. | M | Zainab | T-60 |
| FR-DEP-05 | VM1 uses the PDF's Nginx config: `root /var/www/app`, `try_files $uri /index.html`, `/api/` → `http://api.lab.local:8000` with `Host`, `X-Real-IP`, `X-Forwarded-For` (§7.14). | M | Ali | T-52, T-53 |
| FR-DEP-06 | The frontend is built on the laptop (`npm run build`) and `dist/` is copied to `/var/www/app` on VM1. | M | Ali | T-52 |
| FR-DEP-07 | `nginx`, `minicf-api` and `postgresql` are enabled, so after both VMs reboot the app works again with no manual step, and the records are still there. `minicf-api` also restarts by itself after a crash. | M | Zainab (test), Ali, Zoha | T-57 |
| FR-DEP-08 | `http://192.168.20.10` loads the app; register, login, the form, the records list and change password work; refreshing any page works. | M | Zainab (final check) | T-53 |
| FR-DEP-09 | `curl http://192.168.20.10/api/v1/health` shows `hostname: bscs25020-api`, `ip: 192.168.20.20`, `database: true`, and `database: false` while PostgreSQL is stopped. | M | Zoha | T-54 |
| FR-DEP-10 | Every member tests from at least one remote client (phone, another laptop on the same Wi-Fi, or a teammate's laptop over Tailscale, §5.16): the app works through port 8080, and 8000 and 5432 are refused. | M | Ali (all repeat) | T-56 |
| FR-DEP-11 | The admin is seeded on VM2 with `venv/bin/python ../scripts/seed_admin.py`; running it twice still gives one admin. | M | Zainab | T-51 |
| FR-WHO-03 | `/whoami` also returns `x_real_ip` and `x_forwarded_for` (raw header values or `null`) and logs one line `whoami client=<ip> x-real-ip=<ip>`. The `verdict` still uses only `request.client.host`, because anyone can fake those headers. | M | Ali | T-55, T-56 |
| FR-WHO-04 | gunicorn is **not** told to trust forwarded headers (no `--forwarded-allow-ips`), so `request.client.host` stays `192.168.20.10` through Nginx, as the PDF expects. | M | Zainab | T-55 |

### 6.14 Phase 2 evidence, report and Git (Phase 2)

| ID | Requirement | Pri | Owner | Test |
|---|---|---|---|---|
| FR-EVID-05 | `report/phase2/evidence/` has the 10 subfolders of §9.4, with at least one file for every row of Phase 2 PDF §4. Every VM screenshot shows the hostname in the prompt. | M | Ali (collects), all capture | T-61 |
| FR-EVID-06 | `report/phase2/report.md` includes the addressing table (with MACs), the evidence with captions, and answers to Phase 2 Q1–Q5. | M | All (Ali assembles) | T-61 |
| FR-EVID-07 | The README and §7.10–7.14 let a member build both VMs and deploy from `main` (Linux and Windows hosts), and test from a phone or another laptop, without other help. | S | Ali | T-59 |
| FR-GIT-02 | Same Git rules as Phase 1 (§9.5); every member has Phase 2 commits on `main`; commit messages start with the Phase 2 task ID (`A9: ...`). | M | All | T-32 |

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

### 7.9 Frontend on the laptop (Phase 2)

**Create the project (Zainab, G9):**

```bash
cd mini-cloudflare
npm create vite@latest frontend -- --template vue     # Vue 3 + Vite, JavaScript
cd frontend
npm install
npm install vue-router@4
```

**`frontend/vite.config.js`:**

```js
import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

export default defineConfig({
  plugins: [vue()],
  server: {
    proxy: { '/api': 'http://127.0.0.1:8000' },   // dev only; on VM1 Nginx does this
  },
})
```

**`src/api.js` contract (I-12, Zainab).** The only file that calls `fetch`. Every view imports these:

```js
export class ApiError extends Error {           // thrown for every failure
  constructor(code, message) { super(message); this.code = code }
}
export async function api(method, path, body)   // path WITHOUT /api/v1, e.g. "/sites/3"; returns `data`
export const apiGet    = (path)       => api('GET', path)
export const apiPost   = (path, body) => api('POST', path, body)
export const apiPatch  = (path, body) => api('PATCH', path, body)
export const apiDelete = (path)       => api('DELETE', path)
```

How `api()` behaves: it calls `fetch('/api/v1' + path, { method, credentials: 'same-origin', headers: { 'Content-Type': 'application/json' } only when there is a body, body: JSON.stringify(body) })`, reads the JSON, returns `json.data` when `json.ok` is true, and throws `new ApiError(json.error.code, json.error.message)` when it is false. A network error or a reply that is not JSON (Nginx 502) throws `new ApiError(502, 'Backend not reachable')`.

**`src/auth.js` contract (I-12, Zainab):**

```js
export const session = reactive({ user: null, checked: false })   // user = { id, email, role } or null
export async function loadMe()                  // GET /auth/me → session.user (null on 401); sets checked = true
export async function login(email, password)    // POST /auth/login, then loadMe()
export async function logout()                  // POST /auth/logout, then session.user = null
```

**Run the backend and the dev server (two terminals),** with the Phase 1 setup on the laptop:

```bash
cd mini-cloudflare/backend && source venv/bin/activate        # Windows Git Bash: source venv/Scripts/activate
uvicorn app.main:app --host 127.0.0.1 --port 8000             # 127.0.0.1 only (see §5.16, step 4)
cd mini-cloudflare/frontend && npm run dev                    # open http://localhost:5173
```

**Logging in before the Login page exists (Zoha, Ali):** open `http://localhost:5173`, press F12 → Console, and run
`await fetch('/api/v1/auth/login', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({email: 'user1@test.com', password: '<password>'})})`.
The cookie is now set for `localhost:5173`, and your page's API calls work.

**Build for VM1:** `npm run build` → `frontend/dist/` (an `index.html` plus an `assets/` folder). This folder is what goes to VM1 (§7.14).

**Through the Vite proxy the backend does not see your browser:** Vite makes the second connection, so `/whoami` shows `127.0.0.1` and says `local` in development. That is the same "two TCP connections" idea as Nginx (§5.14).

### 7.10 VirtualBox and the two VMs (Phase 2, before the day, everyone)

Every member does this on their own laptop **before the day** (about 1 hour, mostly waiting for the installer).

1. **Install** VirtualBox 7 and download the Ubuntu Server 24.04 LTS ISO. On Linux, add yourself to the `vboxusers` group and log in again. If Secure Boot blocks the VirtualBox kernel modules, follow the on-screen signing steps or turn Secure Boot off.
2. **Linux hosts only:** VirtualBox allows only `192.168.56.0/21` for host-only networks unless told otherwise:

   ```bash
   sudo mkdir -p /etc/vbox && echo "* 192.168.20.0/24" | sudo tee /etc/vbox/networks.conf
   ```

3. **Create VM1** `bscs25020-web`: Ubuntu 64-bit, 1 CPU, 1024 MB RAM, 10 GB disk. Leave the network at "NAT" for now (A9 adds adapter 2).
4. **Create VM2** `bscs25020-api` the same way, with 1536 MB RAM (it runs Python and PostgreSQL).
5. **Install Ubuntu Server** in each VM: keep the defaults, server name = the hostname above, username **`lab`**, tick **"Install OpenSSH server"**, no extra snaps.
6. After the first boot, `sudo apt update && sudo apt upgrade -y` in each VM.

**Check:** both VMs boot to `bscs25020-web login:` / `bscs25020-api login:`. You need about 25 GB of free disk and 8 GB of RAM on the laptop.

### 7.11 Lab network: host-only adapter, static IPs, names, port forwarding (Phase 2, Ali)

**1. Host-only network (VirtualBox, on the host):** File → Tools → Network Manager → Host-only Networks → Create. Choose "Configure Adapter Manually": IPv4 `192.168.20.1`, mask `255.255.255.0`. On the DHCP Server tab, **untick "Enable Server"**.

**2. Adapters (each VM, powered off):** Settings → Network: Adapter 1 = NAT; Adapter 2 = Host-only Adapter, name `vboxnet0` (Windows: "VirtualBox Host-Only Ethernet Adapter").

**3. Static IP (each VM):** find the host-only adapter (`ip -br link`: usually `enp0s3` = NAT, `enp0s8` = host-only), then copy `deploy/netplan/60-lab-web.yaml` (VM1) or `deploy/netplan/60-lab-api.yaml` (VM2) to `/etc/netplan/60-lab.yaml`:

```yaml
network:
  version: 2
  ethernets:
    enp0s8:
      dhcp4: false
      addresses: [192.168.20.10/24]     # 60-lab-api.yaml: 192.168.20.20/24
      # no routes, no gateway: the lab network is on-link only
```

```bash
sudo chmod 600 /etc/netplan/60-lab.yaml
sudo netplan apply
ip -br addr ; ip route
hostnamectl                                  # must show bscs25020-web / bscs25020-api
sudo hostnamectl set-hostname bscs25020-web  # only if the installer used another name (also fix 127.0.1.1 in /etc/hosts)
```

If `/etc/netplan/50-cloud-init.yaml` also lists `enp0s8`, delete that block from it, so only our file configures the lab adapter. If a typo cuts the network, use the VM's own console window to fix it.

**Expected `ip route` on VM1:**

```
default via 10.0.2.2 dev enp0s3 proto dhcp src 10.0.2.15 metric 100        # NAT: the only default route
10.0.2.0/24 dev enp0s3 proto kernel scope link src 10.0.2.15 metric 100
192.168.20.0/24 dev enp0s8 proto kernel scope link src 192.168.20.10        # lab: on-link, no gateway
```

**4. Name for VM2 (VM1 only):** `echo "192.168.20.20  api.lab.local" | sudo tee -a /etc/hosts`, then `getent hosts api.lab.local` and `ping -c 3 api.lab.local`.

**5. SSH from the host** (for `scp` and copy-paste): `ssh lab@192.168.20.10`, `ssh lab@192.168.20.20`. Windows 10/11 has `ssh` and `scp` built in.

**6. Port forward for remote clients (VM1):** Settings → Network → Adapter 1 (NAT) → Advanced → Port Forwarding → add: Name `web`, Protocol TCP, Host IP empty (all host addresses), Host Port `8080`, Guest IP empty, Guest Port `80`. Same with the CLI while VM1 runs: `VBoxManage controlvm bscs25020-web natpf1 "web,tcp,,8080,,80"`. Then allow TCP 8080 in the host firewall (§5.16, step 3).

**Checks:** `ping` both ways between the VMs; from the host `ping -c 3 192.168.20.10` and `ping -c 3 192.168.20.20`; on a Linux host `ip -br addr show vboxnet0` shows `192.168.20.1` while a VM runs.

### 7.12 VM2: PostgreSQL (Phase 2, Zoha)

```bash
sudo apt install -y postgresql                       # Ubuntu 24.04 → PostgreSQL 16
sudo -u postgres psql -c "CREATE USER minicf;" -c "CREATE DATABASE minicf OWNER minicf;"
sudo -u postgres psql -c "\password minicf"          # type the password twice; stored as a SCRAM hash
sudo -u postgres psql -c "SHOW listen_addresses;" -c "SHOW password_encryption;" -c "SHOW hba_file;"
#   expect 'localhost', 'scram-sha-256', /etc/postgresql/16/main/pg_hba.conf
```

**`deploy/postgres/pg_hba.conf` → `/etc/postgresql/16/main/pg_hba.conf`** (keep only these two lines):

```
# TYPE  DATABASE  USER      ADDRESS         METHOD
local   all       postgres                  peer             # admin work with: sudo -u postgres psql
host    minicf    minicf    127.0.0.1/32    scram-sha-256    # the app, over TCP, from VM2 itself only
```

```bash
sudo systemctl restart postgresql
systemctl is-enabled postgresql                      # enabled
psql -h 127.0.0.1 -U minicf minicf -c "SELECT 1;"    # asks the password, then works
sudo ss -tulnp | grep 5432                           # 127.0.0.1:5432 (and [::1]:5432) only
```

From VM1: `nc -vz 192.168.20.20 5432` → `Connection refused`. **Two locks:** `listen_addresses` decides which addresses PostgreSQL accepts connections on at all; `pg_hba.conf` decides who may log in over a connection that did reach it.

### 7.13 VM2: backend under systemd (Phase 2, Zainab)

**Once, on VM2:**

```bash
sudo apt install -y python3-venv
sudo useradd --system --no-create-home --shell /usr/sbin/nologin minicf   # the service user
sudo mkdir -p /opt/minicf && sudo chown lab:lab /opt/minicf               # lab copies the code in
```

**Copy the code from the host laptop** (repo root, `main` up to date). `git archive` only sends committed files, so `.env` and `venv/` are never copied:

```bash
git archive main mini-cloudflare/backend mini-cloudflare/scripts mini-cloudflare/deploy \
  | ssh lab@192.168.20.20 "tar -x -C /opt/minicf --strip-components=1"
```

**On VM2:**

```bash
cd /opt/minicf/backend
python3 -m venv venv && venv/bin/pip install -r requirements.txt     # includes gunicorn
venv/bin/python -c "import secrets; print(secrets.token_urlsafe(48))"                               # JWT_SECRET
venv/bin/python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"  # FERNET_KEY
nano .env                                    # values below
sudo chown lab:minicf .env && chmod 640 .env
venv/bin/python ../scripts/seed_admin.py
sudo cp ../deploy/systemd/minicf-api.service /etc/systemd/system/
sudo systemctl daemon-reload && sudo systemctl enable --now minicf-api
systemctl status minicf-api ; journalctl -u minicf-api -n 30
```

**VM2 `backend/.env` (I-15):**

```ini
DATABASE_URL=postgresql+psycopg2://minicf:<VM2 db password>@127.0.0.1:5432/minicf
JWT_SECRET=<new, made on VM2>
JWT_EXPIRE_MIN=30
FERNET_KEY=<new, made on VM2>
COOKIE_SECURE=false
SERVER_IP=192.168.20.20
ADMIN_EMAIL=admin1@test.com
ADMIN_PASSWORD=<your own>
```

**`deploy/systemd/minicf-api.service`:**

```ini
[Unit]
Description=Mini Cloudflare API (gunicorn + uvicorn workers)
Wants=network-online.target postgresql.service
After=network-online.target postgresql.service

[Service]
User=minicf
Group=minicf
WorkingDirectory=/opt/minicf/backend
ExecStart=/opt/minicf/backend/venv/bin/gunicorn app.main:app \
    --worker-class uvicorn.workers.UvicornWorker --workers 2 \
    --bind 192.168.20.20:8000 --access-logfile - --error-logfile -
Restart=always
RestartSec=3

[Install]
WantedBy=multi-user.target
```

- The code stays owned by `lab`, so the service user `minicf` can read it but not change it.
- `Restart=always` also covers a boot where `192.168.20.20` is not up yet, so the first bind fails: systemd tries again 3 s later.
- **Do not** add `--forwarded-allow-ips` (FR-WHO-04). Then `request.client.host` stays Nginx's IP, which is what the PDF evidence asks for.
- Newer uvicorn versions print a deprecation warning for `uvicorn.workers`, but it still works. If it is ever removed, add `uvicorn-worker` to `requirements.txt` and use `uvicorn_worker.UvicornWorker`.
- To log the `/whoami` line (FR-WHO-03), use `logging.getLogger("uvicorn.error").info(...)`. gunicorn sends it to the journal.

**Check from the host:** `curl http://192.168.20.20:8000/api/v1/health` → `hostname: bscs25020-api`, `database: true`.

**Redeploy after a change:** run the same `git archive … | ssh …` again, then `venv/bin/pip install -r requirements.txt` (only if it changed) and `sudo systemctl restart minicf-api`. `.env` and `venv/` are not touched.

### 7.14 VM1: Nginx and the frontend build (Phase 2, Ali)

**Once, on VM1:**

```bash
sudo apt install -y nginx
sudo mkdir -p /var/www/app && sudo chown lab:lab /var/www/app
```

**Copy the build and the config from the host laptop:**

```bash
cd mini-cloudflare/frontend && npm run build
ssh lab@192.168.20.10 "rm -rf /var/www/app/*"              # remove the old build
scp -r dist/* lab@192.168.20.10:/var/www/app/
scp ../deploy/nginx/lab.conf lab@192.168.20.10:/tmp/lab
```

**`deploy/nginx/lab.conf` → `/etc/nginx/sites-available/lab`, exactly as in the PDF:**

```nginx
server {
    listen 80 default_server;
    root /var/www/app;
    location / { try_files $uri /index.html; }

    location /api/ {
        proxy_pass http://api.lab.local:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
```

**On VM1:**

```bash
sudo cp /tmp/lab /etc/nginx/sites-available/lab
sudo ln -s /etc/nginx/sites-available/lab /etc/nginx/sites-enabled/lab
sudo rm /etc/nginx/sites-enabled/default
sudo nginx -t && sudo systemctl reload nginx
systemctl is-enabled nginx                                 # enabled
```

- `proxy_pass` has no path after the port, so Nginx passes the path unchanged: `/api/v1/health` arrives at the backend as `/api/v1/health`.
- Nginx looks up `api.lab.local` when it starts. If `/etc/hosts` does not have the name yet, `nginx -t` fails with "host not found in upstream".
- `try_files $uri /index.html`: a real file (`/assets/index-abc.js`) is sent as it is. Any other path (`/sites`) gets `index.html`, and vue-router shows the right page. Without it, refreshing `/sites` gives a 404.
- After any frontend change: build again and repeat the three copy commands (no Nginx reload is needed for new files).

**Checks:** on VM1 `sudo ss -tulnp | grep :80`; on the host `curl -I http://192.168.20.10/sites` → `200`.

### 7.15 Network commands for Phase 2 evidence (Phase 2)

Run them in the VM console or over `ssh`; the prompt shows the hostname.

| Purpose | Where | Command |
|---|---|---|
| Hostname, addresses, MACs | VM1, VM2 | `hostnamectl`, `ip -br addr`, `ip link` |
| Routes | VM1, VM2 | `ip route` |
| Host side | Host | Linux: `ip -br addr show vboxnet0`; Windows: `ipconfig` |
| Ping both ways, neighbours | VM1 / VM2 | VM1: `ping -c 3 192.168.20.20`; VM2: `ping -c 3 192.168.20.10`; then `ip neigh` on both |
| Name resolution | VM1 | `cat /etc/hosts`, `getent hosts api.lab.local`, `ping -c 3 api.lab.local`, `grep hosts /etc/nsswitch.conf`, `resolvectl status` |
| Listening sockets | VM1, VM2, host | `sudo ss -tulnp` (host: `grep 8080` for the forward) |
| Services | VM1 / VM2 | `systemctl status nginx` / `systemctl status minicf-api postgresql`; `systemctl is-enabled …` |
| Logs | VM2 / VM1 | `journalctl -u minicf-api -n 50` / `sudo tail /var/log/nginx/access.log` |
| 5432 and 8000 from VM1 | VM1 | `nc -vz 192.168.20.20 5432` (refused), `nc -vz 192.168.20.20 8000` (open) |
| Crash test | VM2 | `sudo systemctl kill minicf-api`, wait 4 s, `systemctl status minicf-api` (running again, new PID) |
| Reboot test | VM2, then VM1 | `sudo reboot`; afterwards `systemctl is-active nginx` / `minicf-api postgresql` |

### 7.16 curl from the host and from remote clients (Phase 2)

```bash
# On the host laptop
B=http://192.168.20.10/api/v1
curl -s $B/health                                       # bscs25020-api, database: true
curl -s $B/whoami                                       # client_ip 192.168.20.10, x_real_ip 192.168.20.1
curl -I http://192.168.20.10/sites                      # 200 text/html (try_files)
curl -s http://192.168.20.20:8000/api/v1/whoami         # straight to VM2: client_ip 192.168.20.1, headers null
cd mini-cloudflare && BASE=$B bash scripts/smoke.sh     # 14 × PASS through Nginx

# Phone (Termux) or another laptop on the same Wi-Fi (over Tailscale use the host's 100.x.y.z)
curl -s http://<laptop LAN IP>:8080/api/v1/whoami             # x_real_ip = the device's own IP (or 10.0.2.2, see 5.16)
curl -s -m 5 http://<laptop LAN IP>:8000/api/v1/health        # refused: nothing forwards 8000
nc -vz <laptop LAN IP> 5432                                   # refused
BASE=http://<laptop LAN IP>:8080/api/v1 bash scripts/smoke.sh # another laptop: 14 × PASS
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
| NFR-SEC-06 (Phase 2) | Security | The frontend build holds no secrets, no crypto and no backend address: a `grep` of `dist/` for `192.168.`, `127.0.0.1` and `:8000` finds nothing. |
| NFR-SEC-07 (Phase 2) | Security | JavaScript can never read the JWT: nothing in `localStorage`/`sessionStorage`, and `document.cookie` does not show `token`. |
| NFR-SEC-08 (Phase 2) | Security | The backend runs on VM2 as the system user `minicf`, which cannot log in and cannot change the code; VM2's `.env` is mode 640. |
| NFR-SEC-09 (Phase 2) | Security | `X-Real-IP` / `X-Forwarded-For` are shown, never trusted for a decision (anyone who reaches port 8000 can send them). |
| NFR-SEC-10 (Phase 2) | Security | From outside the laptop only VM1's port 80 is reachable (through the 8080 forward). Port 8000 is only on the lab network; 5432 only on VM2's `127.0.0.1`. |
| NFR-REL-05 (Phase 2) | Reliability | After both VMs reboot, Nginx, the backend and PostgreSQL start by themselves and the records are still there. |
| NFR-REL-06 (Phase 2) | Reliability | If the backend is down, the frontend shows "Backend not reachable", not a blank page. |
| NFR-REL-07 (Phase 2) | Reliability | Following §7.10–7.14 gives the same working VMs on all three laptops (Linux and Windows hosts). |
| NFR-USE-02 (Phase 2) | Usability | Every page works after a browser refresh and from a typed-in URL (Nginx `try_files`; Vite does the same in dev). |
| NFR-USE-03 (Phase 2) | Usability | Forms show the server's `error.message`, disable the submit button while waiting, and never reload the whole page. |
| NFR-PERF-03 (Phase 2) | Performance | `dist/` is under 1 MB; a page loads in under 1 second on the lab network. |
| NFR-PORT-02 (Phase 2) | Portability | The VM guides work on Linux and Windows hosts (VirtualBox on both). Only the host-only network step differs (§7.10). |
| NFR-NAME-05 (Phase 2) | Naming | Vue view files use `PascalCase` + `View.vue` (`SitesView.vue`); JS functions use `camelCase`; route paths are lowercase with hyphens. Phase 2 evidence files use the Phase 2 test IDs (`T55-whoami-through-vm1.png`). |
| NFR-EVID-01 (Phase 2) | Evidence | Every VM screenshot shows the prompt with the hostname (`lab@bscs25020-api:~$`). Browser screenshots show the address bar; phone screenshots show the URL. |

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
| Node.js + npm (Phase 2) | 22 LTS (20.19+ also works) | Vite dev server and `npm run build`, on the laptop only |
| Vue 3, vue-router 4, Vite (Phase 2) | latest from `npm create vite@latest` | Frontend |
| VirtualBox (Phase 2) | 7.x | The two VMs, host-only network, port forwarding |
| Ubuntu Server (Phase 2) | 24.04 LTS, in both VMs | VM1 and VM2 |
| Nginx (Phase 2) | from Ubuntu's `apt` on VM1 | Web server + reverse proxy |
| PostgreSQL (Phase 2) | 16, from Ubuntu's `apt` on VM2 | Database |
| gunicorn (Phase 2) | from pip on VM2 | App server with uvicorn workers |
| OpenSSH: `ssh`, `scp` (Phase 2) | built in on Linux and Windows 10/11 | Copy code and builds to the VMs |
| Tailscale (Phase 2, optional) | any | Remote test from a teammate's laptop in another home |

**Install before the day:** Python 3.12+, Git, VS Code, PostgreSQL 16+, curl (and Git Bash on Windows). Zoha (repo owner) adds Ali and Zainab as collaborators; they accept the invite. Follow the one-time setup in [GIT_GUIDE.md](GIT_GUIDE.md).

**Install before the Phase 2 day:** Node.js 22 LTS, VirtualBox 7, the Ubuntu Server 24.04 ISO, and both VMs installed (§7.10). You need about 25 GB of free disk and 8 GB of RAM.

### 9.2 Folder and file structure

```
Mini-Cloudflare/                    # the Git repo
├── .gitignore                      # Ali  (.env, jar.txt, venv/, __pycache__/, *.pyc, .vscode/, .idea/; Phase 2: node_modules/, dist/)
├── GIT_GUIDE.md                    # All  (team only, not submitted)
├── Project_Phase1.pdf              # the Phase 1 assignment (not submitted)
├── CN_Project01_Phase2_Frontend_Integration_VM_Deployment.pdf   # the Phase 2 assignment (not submitted)
├── docs/                           # planning, team only (not submitted)
│   ├── SRS.md                      # All
│   └── TASK_ORDER.md               # All (each ticks their own tasks)
└── mini-cloudflare/                # ← EVERYTHING WE SUBMIT lives here
    ├── README.md                   # Zoha (Phase 2: Ali adds "Deploy on two VMs", "Test from a phone or another laptop")
    ├── backend/
    │   ├── requirements.txt        # Ali  (Phase 2: Zainab adds gunicorn)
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
    │           └── whoami.py       # Zoha (Phase 2: Ali adds x_real_ip, x_forwarded_for)
    ├── frontend/                   # Phase 2
    │   ├── package.json            # Zainab  (+ package-lock.json, committed)
    │   ├── vite.config.js          # Zainab  (proxy /api → 127.0.0.1:8000)
    │   ├── index.html              # Zainab
    │   ├── node_modules/           # NEVER committed
    │   ├── dist/                   # build output, NEVER committed (copied to VM1)
    │   └── src/
    │       ├── main.js             # Zainab
    │       ├── App.vue             # Zainab  (nav bar, logout)
    │       ├── router.js           # Zainab  (all routes + guard: the frontend's "main.py")
    │       ├── api.js              # Zainab  (the only file that calls fetch)
    │       ├── auth.js             # Zainab  (session, loadMe, login, logout)
    │       ├── style.css           # Zainab
    │       └── views/
    │           ├── LoginView.vue           # Zainab
    │           ├── RegisterView.vue        # Zainab
    │           ├── ChangePasswordView.vue  # Zainab
    │           ├── SitesView.vue           # Zoha (records list)
    │           ├── SiteFormView.vue        # Zoha (create + edit form)
    │           ├── AdminView.vue           # Zoha
    │           └── StatusView.vue          # Ali  (health + whoami)
    ├── deploy/                     # Phase 2: config files copied to the VMs
    │   ├── netplan/
    │   │   ├── 60-lab-web.yaml     # Ali    (VM1 static IP)
    │   │   └── 60-lab-api.yaml     # Ali    (VM2 static IP)
    │   ├── nginx/
    │   │   └── lab.conf            # Ali    (the PDF's Nginx config)
    │   ├── postgres/
    │   │   └── pg_hba.conf         # Zoha   (only 127.0.0.1/32, scram-sha-256)
    │   └── systemd/
    │       └── minicf-api.service  # Zainab (gunicorn unit)
    ├── sockets/
    │   ├── server.py               # Zoha
    │   └── client.py               # Zoha
    ├── scripts/
    │   ├── seed_admin.py           # Ali
    │   └── smoke.sh                # Zoha
    └── report/
        ├── phase1/                 # Phase 1 report
        │   ├── parts/
        │   │   ├── ali.md          # Ali
        │   │   ├── zainab.md       # Zainab
        │   │   └── zoha.md         # Zoha
        │   ├── report.md           # Zoha (joins the three parts)
        │   └── evidence/           # 7 subfolders (§9.4); Zoha creates
        └── phase2/                 # Phase 2 report, same layout
            ├── parts/
            │   ├── ali.md          # Ali
            │   ├── zainab.md       # Zainab
            │   └── zoha.md         # Zoha
            ├── report.md           # Ali (joins the three parts)
            └── evidence/           # 10 subfolders (§9.4); Ali creates
```

**Path rule:** every code and report path in this SRS and in TASK_ORDER (`backend/…`, `sockets/…`, `scripts/…`, `report/…`, `README.md`) is inside **`mini-cloudflare/`**. So `sockets/server.py` means `mini-cloudflare/sockets/server.py`. Run commands from `mini-cloudflare/` unless a command says `cd backend`.

**Submitting:** zip the `mini-cloudflare/` folder from an up-to-date `main` (after Z8). It never contains secrets or the venv, because `.env` and `venv/` are git-ignored, but check before zipping with `git status --ignored mini-cloudflare`, or make a clean copy with `git archive main mini-cloudflare | tar -x -C <somewhere>`.

The master doc puts `/health` and `/whoami` together in `routers/system.py`. We split them into `health.py` and `whoami.py` so each file has one owner. Ali creates **empty stub files** for every router in A1 and includes them in `main.py` in A4, so nobody else ever edits `main.py`.

### 9.3 File ownership rule

- Only the owner edits a file. If you need a change in someone else's file, ask the owner.
- Each member writes their report part in their own file under `report/phase1/parts/`, so there are no merge conflicts. Zoha joins them into `report.md` in Z8.
- Need a new package? Ask Ali to add it to `requirements.txt`.
- **Integration point:** `main.py` is the only place where all parts meet. Ali owns it, so Ali is the one person who "combines" everything.
- **Phase 2:** `frontend/src/router.js` is the frontend's `main.py`. Zainab creates a stub view file for every page in G9 and adds all routes at once, so nobody else edits `router.js`. Each view owner only edits their own `.vue` file.
- **Phase 2:** need a new npm package? Ask Zainab, who adds it to `package.json` (we try to add none).
- **Phase 2:** each file in `deploy/` has one owner (see the tree), and so does each setup guide in §7.11–7.14. Everyone follows all of them on their own laptop; if you find a mistake in someone else's file or guide, tell the owner; do not fix it yourself.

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

**Phase 2 evidence: `report/phase2/evidence/` (I-17) (Phase 2).** The rows follow Phase 2 PDF §4. All VM screenshots come from the deployment host (OD-11).

| Folder | What goes in it | PDF §4 row | Captured by |
|---|---|---|---|
| `01-frontend-dev/` | Pages on `localhost:5173`; DevTools: relative `/api/v1/...` requests, HttpOnly `token`, empty `localStorage`; `grep` of `dist/` (T-36 to T-44) | Done when: "Frontend works against the backend on your laptop" | Zainab, Zoha |
| `02-addressing/` | Addressing table with MACs; VirtualBox adapter and host-only settings (DHCP off); `hostnamectl`, `ip link`, `ip route` on both VMs (T-45, T-46) | Addressing | Ali |
| `03-connectivity/` | `ip addr`, `ip route`, `ip neigh`, ping VM1 ↔ VM2 both ways, host → both VMs (T-47) | Connectivity | Ali |
| `04-name-resolution/` | VM1: `/etc/hosts`, `getent hosts`, `ping api.lab.local`, `nsswitch.conf`, `resolvectl status` (T-48) | Name resolution | Ali |
| `05-services/` | `ss -tulnp` on both VMs, `systemctl status` of `nginx`, `minicf-api`, `postgresql`, `pg_hba.conf`, 5432 refused from VM1 (T-49, T-51, T-52) | Services | Zoha (PostgreSQL), Zainab (backend), Ali (Nginx) |
| `06-integration/` | Browser on `http://192.168.20.10`: login, form, list; health through VM1; `smoke.sh` (T-53, T-54, T-58) | Integration | Zainab, Zoha, Ali |
| `07-client-ip/` | `/whoami` through VM1 from the host; `journalctl -u minicf-api` showing `192.168.20.10` and `X-Real-IP`; direct call to compare (T-55) | Client IP through proxy | Ali |
| `08-reboot/` | Crash test, both VMs rebooted, services active, health and records afterwards (T-57) | Done when: "come back by themselves after a reboot" | Zainab |
| `09-remote-clients/` | Phone / other laptop: browser on `http://<LAN IP>:8080`, Status page, 8000 and 5432 refused, `smoke.sh` from another laptop (T-56, T-58) | Integration + client IP, from outside | Ali, Zainab, Zoha |
| `10-database/` | Phase 1 DB evidence redone on VM2: psql ciphertext vs browser, `$2b$` hashes, health false/true with PostgreSQL stopped (T-50, T-54) | (Phase 1 DB link, on the VMs) | Zoha |

### 9.5 Git workflow

| Rule | Detail |
|---|---|
| Branches | One long-lived personal branch each: `ali`, `zainab`, `zoha`. Nobody commits directly on `main`. |
| Start of every session | `git switch main` → `git pull` → `git switch <your-branch>` → `git merge main` |
| Merging into `main` | No pull requests: when a task works, merge `main` into your branch and test it, then `git switch main` → `git pull` → `git merge <your-branch>` → `git push`. Each member merges only their own work. |
| One merge at a time | Say "merging" in the group chat before merging, and "merged" after. Everyone then merges `main` into their branch. |
| Secrets | Never commit `.env`. Share nothing secret in the chat. Each member makes their own keys. |
| Commits | Small and often, message starts with the task ID. The PDF checks that every member has commits. |

Step-by-step commands for all of this (setup, daily loop, merging into `main`, fixing conflicts, a leaked secret) are in [GIT_GUIDE.md](GIT_GUIDE.md).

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
| **Phase 2** | | | |
| Vue 3 components and reactivity | `.vue` files with template + script; `ref`, `reactive`, `v-model`, `v-for`, `v-if` | Zainab, Zoha, Ali | [Vue guide](https://vuejs.org/guide/introduction.html) |
| vue-router (history mode, guards) | Maps URLs to views; `beforeEach` guards a page | Zainab | [Vue Router guide](https://router.vuejs.org/guide/), [Navigation guards](https://router.vuejs.org/guide/advanced/navigation-guards.html) |
| `fetch`, same origin, cookies | Browser HTTP calls; same origin means the cookie is sent and no CORS is needed | Zainab, Zoha | [MDN Using Fetch](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API/Using_Fetch), [MDN Same-origin policy](https://developer.mozilla.org/en-US/docs/Web/Security/Same-origin_policy) |
| Vite dev server and proxy | Serves the pages in dev and forwards `/api` | Zainab | [Vite `server.proxy`](https://vite.dev/config/server-options.html#server-proxy) |
| Subnet, network and broadcast address | `/24` = 256 addresses, 254 usable hosts | Ali | Kurose & Ross ch. 4.3 |
| Routing table: on-link vs gateway | A host sends directly if the destination is in a connected subnet, else to the default gateway | Ali | `man ip-route`; Kurose & Ross ch. 4.3 |
| VirtualBox network modes | NAT (internet through the host), host-only (private network with the host), bridged (on the real LAN) | Ali | [VirtualBox manual: Virtual Networking](https://www.virtualbox.org/manual/topics/networkingdetails.html) |
| NAT and port forwarding | VirtualBox rewrites source addresses (`10.0.2.2`) and can forward a host port to a VM | Ali | Same chapter, "Configuring Port Forwarding with NAT" |
| netplan | Ubuntu's YAML network configuration | Ali | [netplan YAML reference](https://netplan.readthedocs.io/en/stable/netplan-yaml/) |
| `/etc/hosts`, `nsswitch.conf` | Local name table and the order of name lookups | Ali | `man hosts`, `man nsswitch.conf` |
| Reverse proxy, Nginx `proxy_pass`, `try_files` | A server that receives requests and forwards them to another server | Ali | [Nginx beginner's guide](https://nginx.org/en/docs/beginners_guide.html), [proxy module](https://nginx.org/en/docs/http/ngx_http_proxy_module.html) |
| `X-Real-IP`, `X-Forwarded-For` | Headers a proxy adds to carry the original client's IP | Ali | [MDN X-Forwarded-For](https://developer.mozilla.org/en-US/docs/Web/HTTP/Headers/X-Forwarded-For) |
| systemd services, `journalctl` | Start a program at boot, restart it on failure, read its logs | Zainab | `man systemd.service`, `man journalctl` |
| gunicorn + uvicorn workers | A process manager that runs several uvicorn workers | Zainab | [Uvicorn deployment](https://www.uvicorn.org/deployment/), [gunicorn settings](https://docs.gunicorn.org/en/stable/settings.html) |
| SSH, `scp`, `git archive` | Remote shell, file copy, and sending only committed files | Zainab | `man ssh`, `man scp`, `git help archive` |
| PostgreSQL `listen_addresses` | Which addresses the server accepts connections on | Zoha | [Connection settings](https://www.postgresql.org/docs/16/runtime-config-connection.html) |
| `pg_hba.conf`, scram-sha-256 | Who may log in to Postgres from where, and the password check method | Zoha | [pg_hba.conf](https://www.postgresql.org/docs/16/auth-pg-hba-conf.html), [Password auth](https://www.postgresql.org/docs/16/auth-password.html) |
| Tailscale (optional) | A private network over the internet, for a teammate's laptop in another home | Ali | [Tailscale: install](https://tailscale.com/kb/1017/install) |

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
| A8 | Write `report/phase1/parts/ali.md` (backend setup, REST format, auth flow, JWT signed vs encrypted, cookie flags, known weaknesses); viva prep | 4 | 60 min | Part done; can explain 401 vs 403, cookie, JWT |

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
| G8 | Write `report/phase1/parts/zainab.md` (DB link, encryption, sites CRUD, status codes, Q5); viva prep | 4 | 60 min | Part done; can explain 404 ownership, masked secret, Q5 |

#### Zoha Sohail — `Z`

| ID | Task | Session | Est. | Done when |
|---|---|---|---|---|
| Z1 | Own venv and local DB (§7.1–7.2); laptop and phone LAN IPs on home Wi-Fi; laptop can `ping` own phone; open TCP 9000 and 8000 in the firewall | 1 | 30 min | Zoha's row in the §5.3 table filled; ping to the phone works |
| Z2 | `sockets/server.py` and `sockets/client.py` (with `--msg`, `--hold`); quick test 1 on own laptop | 1 | 30 min | Test 1 prints `LOCAL` |
| Z3 | Socket tests 1–4 with own phone as partner device (§5.3); `ss`/`netstat` capture with `--hold 30`; fill the real test table; merge to `main` | 1 | 60 min | T-01 to T-05 pass; screenshots in `01-` and `02-` |
| Z4 | `routers/whoami.py` with the same LOCAL rule; test local from own laptop and remote from own phone; merge to `main` | 2 | 45 min | T-06, T-07 pass; outputs in `03-whoami/` |
| Z5 | `scripts/smoke.sh`: 14 checks (see T-31), PASS/FAIL per line, random email, non-zero exit on failure; merge to `main` | 2 | 60 min | Script runs; the checks for routes already merged pass |
| Z6 | Create `report/phase1/evidence/` with the 7 subfolders; write `README.md` and test it by following it in a fresh clone | 3 | 45 min | T-34 passes |
| Z7 | Run `smoke.sh` on merged `main` (with Ali); save output; check the evidence table row by row and chase missing files | 3 | 30 min | T-31, T-33 pass |
| Z8 | Write `report/phase1/parts/zoha.md` (socket tests, connections, whoami, Q1–Q4, Git history); join all three parts into `report/phase1/report.md`; run the final rehearsal | 4 | 75 min | Report complete; can explain all 4 tests and `0.0.0.0` |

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

### 11.4 Phase 2 roles and interfaces (Phase 2)

Same rule as Phase 1: each person owns one area from start to finish, codes **and** tests it, captures its evidence and writes its report part. **Every member builds both VMs on their own laptop** (Option A, §5.11) and follows all four setup guides (§7.10–7.14), so each of you can test your own part end to end. Task IDs continue from Phase 1 (A9, G9, Z9 …); the Phase 1 tasks A1–A8, G1–G8, Z1–Z8 above stay exactly as they are.

| Member | ID prefix | Phase 2 area | What they own |
|---|---|---|---|
| **Ali Zafar Awan** | `A` | Lab network + VM1 (web) | VirtualBox host-only network, port forwarding, `deploy/netplan/*.yaml`, VM1 `/etc/hosts`, `deploy/nginx/lab.conf`, Nginx on VM1, `/whoami` through the proxy, `StatusView.vue`, network evidence, Option B, README, joining the report, Q1, Q2, Q4 |
| **Zainab Tariq** | `G` | Frontend core + backend on VM2 | Vite project, `vite.config.js`, `router.js`, `api.js`, `auth.js`, `App.vue`, login/register/change-password pages, `gunicorn` in `requirements.txt`, `deploy/systemd/minicf-api.service`, backend on VM2, final integration + reboot test on the deployment host, Q5 |
| **Zoha Sohail** | `Z` | Records pages + PostgreSQL on VM2 | `SitesView.vue`, `SiteFormView.vue`, `AdminView.vue`, PostgreSQL on VM2, `deploy/postgres/pg_hba.conf`, database evidence on the VMs (Phase 1 G7 redone), Q3 |

**Interfaces to agree on in the Phase 2 kickoff (first 15 minutes):**

| ID | Interface | Where it is written |
|---|---|---|
| I-11 | Lab network, IPs, hostnames, adapters (1 = NAT, 2 = host-only) | §5.11 |
| I-12 | `api.js` functions and `ApiError`; `auth.js` `session`, `loadMe`, `login`, `logout` | §7.9 |
| I-13 | Frontend routes, view file names, owners, nav bar, guard rules | §5.12 |
| I-14 | VM layout: VM user `lab`, `/opt/minicf` (code on VM2), `/var/www/app` (build on VM1), service `minicf-api`, service user `minicf`, port forward `8080 → VM1:80` | §7.10–7.14 |
| I-15 | VM2 `backend/.env` keys | §7.13 |
| I-16 | `/whoami` extra fields `x_real_ip`, `x_forwarded_for` | §5.13, FR-WHO-03 |
| I-17 | Phase 2 evidence folders and file names | §9.4, NFR-NAME-05 |
| I-18 | Deployment host, Option A/B, and each member's remote client (phone / another laptop / Tailscale) | OD-11, OD-13, OD-17, §5.16 |

### 11.5 Phase 2 task list per member (Phase 2)

Progress ticks are kept in [TASK_ORDER.md](TASK_ORDER.md). Every member installs VirtualBox and **both VMs before the day** (§7.10). §5.18 shows which Phase 1 task each Phase 2 task moves onto the VMs.

#### Ali Zafar Awan — `A` (Phase 2)

| ID | Task | Session | Est. | Done when |
|---|---|---|---|---|
| A9 | Lab network (moves Z1 onto the VMs, §7.11): host-only network `192.168.20.0/24` with DHCP off, adapters on both VMs, `deploy/netplan/60-lab-web.yaml` + `60-lab-api.yaml`, VM1 `/etc/hosts`, SSH from the host, port forward `8080 → VM1:80`; merge to `main` at once. Tell the group: "network guide is in" | 1 | 60 min | T-45 to T-48 pass on Ali's laptop |
| A10 | VM1 web server (§7.14): `deploy/nginx/lab.conf` (the PDF's config), Nginx installed and enabled, Zainab's first build copied to `/var/www/app`; merge to `main` | 1 | 45 min | T-52 passes; `http://192.168.20.10` shows the app; refreshing `/sites` works |
| A11 | `/whoami` through the proxy (moves Z4 onto the VMs, FR-WHO-03): `x_real_ip`, `x_forwarded_for` and the log line in `routers/whoami.py`; `StatusView.vue`; evidence from the host and from **another laptop** through port 8080; merge to `main` | 2 | 45 min | T-55 passes; T-56 from another laptop; files in `07-` and `09-` |
| A12 | Network evidence (addressing table with MACs, `ip addr/route/neigh` on both VMs and the host, pings both ways, `/etc/hosts`, `nsswitch.conf`, `ss -tulnp` on VM1); create `report/phase2/evidence/` with 10 subfolders; README "Deploy on two VMs" and "Test from a phone or another laptop" (moves Z6) | 3 | 60 min | T-46, T-47, T-48 pass with final screenshots; T-59 passes on Ali's laptop; Zoha repeats T-59 on Windows |
| A13 | With Zainab on the deployment host (moves Z5, Z7): `smoke.sh` through VM1 from the host and from another laptop; PDF §6 "Done when" and the evidence table row by row; hostname in every screenshot; chase missing files. (Could: Option B, T-62, if two members meet) | 3 | 30 min | T-58, T-61 pass |
| A14 | Write `report/phase2/parts/ali.md` (lab network, addressing, routing, name resolution, VirtualBox NAT and port forwarding, Nginx reverse proxy, two TCP connections, remote clients, Q1, Q2, Q4); join all three parts into `report/phase2/report.md`; run the final rehearsal | 4 | 75 min | Report complete; can explain Q1, Q2, Q4 and the PDF's Figure 3 |

#### Zainab Tariq — `G` (Phase 2)

| ID | Task | Session | Est. | Done when |
|---|---|---|---|---|
| G9 | Frontend skeleton: Vite + Vue in `frontend/`, vue-router, `vite.config.js` proxy, `api.js` (I-12), `router.js` with every route of §5.12 and an empty stub view for every owner, `main.js`, `style.css`; `node_modules/`, `dist/` in `.gitignore`; `gunicorn` in `requirements.txt`; merge to `main` at once | 1 | 45 min | `npm run dev` shows every stub page; `npm run build` works (Ali's A10 copies it to VM1) |
| G10 | Backend on VM2 (moves A1–A4 onto the VMs, §7.13): `deploy/systemd/minicf-api.service`; code copied with `git archive`, venv, VM2 `.env`, seed, service enabled; merge to `main`. Tell the group: "backend guide is in" | 1 | 60 min | T-51 passes on Zainab's laptop |
| G11 | `auth.js` (session, `loadMe`, `login`, `logout`), route guard, `App.vue` nav bar, `LoginView.vue`, `RegisterView.vue` | 2 | 60 min | T-36, T-38, T-39 pass |
| G12 | `ChangePasswordView.vue`; dev evidence (DevTools: relative requests, HttpOnly cookie, empty `localStorage`); clean `npm run build` + `grep` of `dist/`; merge to `main` | 2 | 45 min | T-37, T-40, T-41 pass; files in `01-frontend-dev/` |
| G13 | Integration on the deployment host (moves A7 onto the VMs). The host is Ali's laptop (OD-11): Zainab leads on a call while Ali shares the screen and types. Latest `main` deployed on both VMs; browser test on `http://192.168.20.10`; reboot test; remote test from **another laptop** (Zainab's own over Tailscale, or one on Ali's Wi-Fi); secrets check; admin route 200/403/401 again through VM1 | 3 | 60 min | T-53, T-57, T-60 pass; T-56 from another laptop; files in `06-`, `08-`, `09-` |
| G14 | Write `report/phase2/parts/zainab.md` (frontend structure, `api.js` and relative URLs, login with an HttpOnly cookie + `/auth/me`, Vite proxy vs Nginx, gunicorn, the systemd unit, Q5); viva prep | 4 | 60 min | Part done; can explain why the frontend never sees the token and why the browser never talks to VM2 |

#### Zoha Sohail — `Z` (Phase 2)

| ID | Task | Session | Est. | Done when |
|---|---|---|---|---|
| Z9 | PostgreSQL on VM2 (moves G1 onto the VMs, §7.12): install, `minicf` user + DB with a SCRAM password, `listen_addresses = 'localhost'`, `deploy/postgres/pg_hba.conf`; merge to `main`. Tell the group: "database guide is in" | 1 | 45 min | `ss` on VM2 shows `127.0.0.1:5432` only; `psql -h 127.0.0.1 -U minicf minicf` works; T-49 fully passes once G10 is in |
| Z10 | `SitesView.vue`: records table (name, slug, origin URL, masked secret, cache settings, status, created), Delete with confirm, Edit link, "Show all" switch for admins, empty state | 1 | 60 min | Sites made with curl show in the list; delete works (T-43, delete part) |
| Z11 | `SiteFormView.vue`: create mode (name, slug, origin URL, secret) and edit mode (name, `cache_enabled`, `cache_ttl_s`, `rate_limit_per_min`); shows the server's 400 message; merge to `main` | 2 | 60 min | T-42, T-43 pass |
| Z12 | `AdminView.vue`: all users and all sites tables; merge to `main` | 2 | 45 min | T-44 passes |
| Z13 | Database and integration evidence on the VMs (moves G2–G7 onto the VMs): psql ciphertext on VM2 next to the record in the browser, `$2b$` hashes, health true → `sudo systemctl stop postgresql` → false → true, `ss` on VM2, `pg_hba.conf`, 5432 refused from VM1; browser login/form/list through VM1; remote test from **own phone** (8000 and 5432 refused) | 3 | 45 min | T-49, T-50, T-54 pass; T-56 from Zoha's phone; files in `05-`, `06-`, `09-`, `10-` |
| Z14 | Write `report/phase2/parts/zoha.md` (records pages, form validation, PostgreSQL on VM2, `listen_addresses` vs `pg_hba.conf`, scram-sha-256, Q3); viva prep | 4 | 60 min | Part done; can explain the two DB locks and Q3 |

**Building your own VMs on the day:** besides your own tasks, everyone follows the four guides on their own laptop as soon as they are merged: network (A9), PostgreSQL (Z9), backend (G10), Nginx (A10). This is the "VMs ready on every laptop" step in TASK_ORDER (about 45 minutes, mostly copy-paste).

**Workload check:** Ali about 5 h 15 min, Zainab about 5 h 30 min, Zoha about 5 h 15 min, plus about 45 min each to build the VMs on the day and about 1 hour to install VirtualBox and both VMs before the day.

**Answers to Phase 2 Q1–Q5:** Q1 (subnet, direct vs gateway), Q2 (`nsswitch.conf`, DNS) and Q4 (client IP through Nginx) → Ali; Q3 (`127.0.0.1` vs `0.0.0.0` vs a specific IP) → Zoha; Q5 (why the browser never talks to the backend) → Zainab.

### 11.6 Phase 2 task dependencies (Phase 2)

"Nothing" means the task can start right away after the kickoff (VirtualBox and both VMs were installed before the day).

| Task | Waits for | Why |
|---|---|---|
| A9 | Nothing | First network task; unblocks every VM step |
| G9 | Nothing | First frontend task; unblocks every page and the first build for VM1 |
| Z9 | Nothing | PostgreSQL only needs VM2 and its NAT adapter (for `apt`) |
| G10 | A9, Z9, G9 | gunicorn binds to `192.168.20.20` (A9), needs the database (Z9) and `gunicorn` in `requirements.txt` (G9) |
| A10 | A9, G9 | Nginx needs `api.lab.local` in `/etc/hosts` (A9) and a build to serve (G9) |
| Z10 | G9 | Needs `api.js` and the stub view (log in from the browser console until G11 lands, §7.9) |
| G11 | G9 | Needs the project, `api.js` and `router.js` |
| G12 | G11 | Builds on the auth pages |
| Z11 | Z10 | The form returns to the list |
| Z12 | G11, Z11 | Needs the admin role from the session, and reuses the site table |
| A11 | A10, G10 | Needs Nginx and the backend to show two TCP connections |
| VMs ready on every laptop | A9, Z9, G10, A10 | All four guides merged |
| Z13 | G10, A10, Z11 | Needs the whole chain on the VMs |
| A12 | A10 | Network evidence and README need the final setup |
| G13 | G12, Z12, A11, A12 | Every part merged and the README written (if Z12, a Should, is dropped, G13 does not wait for it) |
| A13 | G13 | The final check runs on the full deployment |
| G14 | G13 | The report needs the integration and reboot evidence |
| Z14 | Z13 | The report needs the database evidence |
| A14 | A13 to start; G14 and Z14 before the final join | Writes own part first, then joins all three |

**Critical chain:** `A9 + Z9 → G10 → A11 → G13 → A13 → A14` (the frontend chain `G9 → G11 → G12` runs beside it and joins at G13).

### 11.7 Phase 2 halfway mark (end of Session 2) (Phase 2)

- [ ] Both VMs run on **all three laptops** with the network, PostgreSQL, the backend and Nginx set up (A9, Z9, G10, A10).
- [ ] Login, register, change password and logout are merged and work in dev (G9, G11, G12).
- [ ] The records list and form work in dev (Z10, Z11).
- [ ] `http://192.168.20.10` shows the app through Nginx, and a phone or another laptop opens `http://<laptop LAN IP>:8080` on at least one laptop.

**If something is not done:** same rule as Phase 1. The owner says so at once, a teammate helps, and we drop Could, then Should items (§4.2) before any Must.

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

**Phase 2 milestones (Phase 2):**

| Milestone | When | What is true |
|---|---|---|
| P2-M0 Prepared | Before the day | VirtualBox 7, both VMs installed (user `lab`, OpenSSH) and Node.js 22 on every laptop; phones / another laptop ready (§5.16); Phase 1 still runs from `main` |
| P2-M1 Kickoff done | Session 1, first 45 min | Interfaces I-11 to I-18 agreed; A9 (network guide) and G9 (frontend skeleton) merged |
| P2-M2 VMs ready | Mid Session 2 | Network, PostgreSQL, backend and Nginx set up on both VMs on every laptop; login and register work in dev |
| **P2-M3 HALFWAY** | **End of Session 2** | See §11.7 |
| P2-M4 Deployed | Mid Session 3 | Latest `main` on both VMs of the deployment host; remote clients work |
| P2-M5 Evidence complete | End of Session 3 | `smoke.sh` through VM1 passes from the host and from another laptop; reboot test passed; every PDF §4 row has a file |
| P2-M6 Ready to submit | End of Session 4 | `report/phase2/report.md` joined, Q1–Q5 answered, demo rehearsed |

| Session | Ali | Zainab | Zoha |
|---|---|---|---|
| 1 | A9, A10 | G9, G10 | Z9, Z10 |
| 2 | A11; your own VMs | G11, G12; your own VMs | Z11, Z12; your own VMs |
| — | Break | Break | Break |
| 3 | A12, A13 | G13 | Z13 |
| 4 | A14; all three rehearse in the last 30 min | G14 | Z14 |

---

## 13. Testing Plan

Fill the **Pass/Fail** column with ✅ or ❌ while testing. Save the output of every test in the evidence folder.

### 13.1 Phase 1 tests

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

### 13.2 Phase 2 tests (Phase 2)

T-36 to T-44 run in development (`npm run dev` + the Phase 1 backend on `127.0.0.1:8000`). T-45 to T-62 run on the VMs. Evidence goes into `report/phase2/evidence/` (§9.4). "Remote" means a phone **or** another laptop (§5.16).

| ID | Test | Steps | Expected result | Owner | Req | Pass/Fail |
|---|---|---|---|---|---|---|
| T-36 | Frontend in dev | Phase 1 backend on `127.0.0.1:8000` + `npm run dev`; open `localhost:5173`; register, then log in; DevTools → Network | Lands on `/sites`; every request goes to `localhost:5173/api/v1/...` (relative) | Zainab | FR-FE-01, 02, 05, 14 | |
| T-37 | Token hidden from JS | DevTools → Application → Cookies; Console: `document.cookie`, `localStorage.length` | `token` is HttpOnly, SameSite Strict, not Secure; `document.cookie` has no `token`; `localStorage` is empty | Zainab | FR-FE-03, NFR-SEC-07 | |
| T-38 | Route guard | Logged out, open `/sites`; as `user1`, open `/admin` | Sent to `/login?next=/sites`; sent to `/sites` | Zainab | FR-FE-08 | |
| T-39 | Auth errors shown | Wrong password; register an existing email; mismatched confirm | "Wrong email or password"; "Email already registered"; mismatch caught before sending | Zainab | FR-FE-04, 05 | |
| T-40 | Change password + logout in UI | Wrong old password; right one; log out; log in with the new password | Error shown; success; back to `/login`; login works | Zainab | FR-FE-06, 07 | |
| T-41 | Clean build | `npm run build`; `grep -rEo "192\.168\.[0-9.]+\|127\.0\.0\.1\|:8000" dist/` | Build has no errors; `grep` prints nothing | Zainab | FR-FE-02, 15, NFR-SEC-06 | |
| T-42 | Record form | Add a site with the 4 fields; then try slug `AB` | Site appears in the list with `****` + last 4; then the server's 400 message is shown | Zoha | FR-FE-09, 10 | |
| T-43 | Edit and delete | Edit `cache_ttl_s` to 120; set it to 99999; delete the site | 120 saved; 400 message; site gone after confirm | Zoha | FR-FE-10, 11 | |
| T-44 | Admin page | Open `/admin` as `admin1` | Users (no hashes) and all sites listed | Zoha | FR-FE-12 | |
| T-45 | Lab built | VirtualBox: host-only network settings (`192.168.20.1/24`, DHCP off); each VM's adapters (1 = NAT, 2 = host-only); both VMs boot | As §5.11; screenshots of the settings | Ali | FR-VM-01, 02 | |
| T-46 | Addressing | Both VMs: `hostnamectl`, `ip -br addr`, `ip link`, `ip route`; host: `ip -br addr show vboxnet0` / `ipconfig` | IPs and hostnames as §5.11; MACs recorded; lab route on-link, default route only via NAT | Ali | FR-VM-02, 03, 04 | |
| T-47 | Connectivity | VM1 ↔ VM2 ping both ways, then `ip neigh` on both; host → both VMs | 0% loss; the other VM's MAC in `ip neigh` | Ali | FR-VM-06 | |
| T-48 | Name resolution | VM1: `cat /etc/hosts`, `getent hosts api.lab.local`, `ping -c 3 api.lab.local`, `grep hosts /etc/nsswitch.conf` | `api.lab.local` → `192.168.20.20`; `hosts: files dns` | Ali | FR-VM-05 | |
| T-49 | DB locked down | VM2: `sudo ss -tulnp \| grep 5432`, `SHOW listen_addresses`, `cat pg_hba.conf`; VM1: `nc -vz 192.168.20.20 5432`; remote: `nc -vz <LAN IP> 5432` | `127.0.0.1:5432` only; `localhost`; two hba lines; refused from VM1 and from outside; `/health` still `database: true` | Zoha | FR-DEP-02, 03, NFR-SEC-10 | |
| T-50 | DB contents on VM2 | Add a site in the browser; VM2: `sudo -u postgres psql minicf -c "SELECT id, name, origin_url_enc, origin_secret_enc FROM sites;" -c "SELECT id, email, password_hash FROM users;"` | Ciphertext in the DB, plain URL + `****` in the browser; hashes start with `$2b$` | Zoha | FR-SEC-03, 04 | |
| T-51 | Backend service | VM2: `systemctl status minicf-api`, `systemctl is-enabled minicf-api`, `sudo ss -tulnp \| grep 8000`, `journalctl -u minicf-api -n 20`; seed twice; host: `curl http://192.168.20.20:8000/api/v1/health` | Active and enabled, user `minicf`; gunicorn on `192.168.20.20:8000` only; one admin; `database: true` | Zainab | FR-DEP-01, 11 | |
| T-52 | Web service | VM1: `sudo nginx -t`, `systemctl is-enabled nginx`, `sudo ss -tulnp \| grep :80`; host: `curl -I http://192.168.20.10/`, `curl -I http://192.168.20.10/sites` | Config OK; enabled; Nginx on `0.0.0.0:80`; both `200 text/html` | Ali | FR-DEP-05, 06 | |
| T-53 | Integration in the browser | `http://192.168.20.10`: register, log in, add a record, list, refresh `/sites`, change password, log out; admin route 200/403/401 again | Everything works; the address bar never shows `192.168.20.20` | Zainab | FR-DEP-08 | |
| T-54 | Health through VM1 | `curl http://192.168.20.10/api/v1/health`; VM2: `sudo systemctl stop postgresql`; again; `sudo systemctl start postgresql`; again | `bscs25020-api`, `192.168.20.20`, `true`; then `false` (still 200); then `true` | Zoha | FR-DEP-09, FR-HEALTH-02 | |
| T-55 | Client IP through the proxy | Host: `curl http://192.168.20.10/api/v1/whoami`; VM2: `journalctl -u minicf-api -n 5`; then `curl http://192.168.20.20:8000/api/v1/whoami` | Through VM1: `client_ip 192.168.20.10`, `x_real_ip 192.168.20.1`, the log line shows both; direct: `client_ip 192.168.20.1`, headers `null` | Ali | FR-WHO-03, 04 | |
| T-56 | Remote clients | From a phone **or** another laptop: browser `http://<LAN IP>:8080` (login, form, list, Status page); `curl -m 5 http://<LAN IP>:8000/api/v1/health`; `nc -vz <LAN IP> 5432` | App works; Status shows the device's own IP as `x_real_ip` (or `10.0.2.2`, §5.16); 8000 and 5432 refused | Ali (Zainab, Zoha repeat) | FR-DEP-10, FR-VM-07 | |
| T-57 | Restarts | VM2: `sudo systemctl kill minicf-api`, wait, `systemctl status minicf-api`; then `sudo reboot` VM2 and VM1; repeat T-54 and open the list | Backend back by itself (new PID); after the reboots all three services active, `database: true`, records still there | Zainab | FR-DEP-07, NFR-REL-05 | |
| T-58 | Smoke through VM1 | Host: `BASE=http://192.168.20.10/api/v1 bash scripts/smoke.sh`; another laptop: `BASE=http://<LAN IP>:8080/api/v1 bash scripts/smoke.sh` | 14 × PASS, exit code 0, both times | Ali | FR-EVID-02 | |
| T-59 | Guides work | Follow only the README and §7.10–7.14 on another laptop (Linux and Windows) | Both VMs work, app reachable on `http://192.168.20.10` | Ali (Zoha on Windows) | FR-EVID-07, NFR-REL-07 | |
| T-60 | No secrets in the repo or on VM1 | `git ls-files \| grep "\.env$"`; VM2: `ls -l /opt/minicf/backend/.env`; VM1: `grep -r "JWT_SECRET\|FERNET_KEY" /var/www/app` | Nothing from `git ls-files`; `.env` is `-rw-r----- lab minicf`; nothing on VM1 | Zainab | FR-DEP-04, NFR-SEC-08 | |
| T-61 | Evidence complete | Walk the 10 Phase 2 evidence folders against §9.4, PDF §4 and PDF §6 | Every row has a file; every VM screenshot shows the hostname | Ali | FR-EVID-05, 06, NFR-EVID-01 | |
| T-62 | (Could) Option B | Two laptops together, bridged adapters (§5.17): VM1 → VM2 ping and `curl http://api.lab.local:8000/api/v1/health`; laptop X opens `http://192.168.20.10` | Works with the same IPs; captioned "Option B" | Ali | FR-VM-08 | |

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
| R-12 (Phase 2) | VMs not installed before the day (the Ubuntu install alone takes about 30 min per VM) | Medium | High | P2-M0 check the evening before; install both VMs in parallel |
| R-13 (Phase 2) | A laptop is too weak for two VMs (RAM, disk) | Low | High | 8 GB RAM is enough (VM1 1 GB, VM2 1.5 GB); lower VM1 to 768 MB; worst case, that member works on the deployment host over a screen-share call |
| R-14 (Phase 2) | Linux: VirtualBox refuses `192.168.20.x` for the host-only network, or Secure Boot blocks its modules | High | Medium | `/etc/vbox/networks.conf` (§7.10); sign the modules or turn Secure Boot off |
| R-15 (Phase 2) | `192.168.20.0/24` clashes with the home Wi-Fi | Low | High | Check `ip route` / `ipconfig` before the day; tell the group in the kickoff |
| R-16 (Phase 2) | A netplan mistake cuts the VM off the lab network | Medium | Low | Fix it in the VM's console window; `sudo netplan try` rolls back by itself |
| R-17 (Phase 2) | Nginx stops: "host not found in upstream api.lab.local" | Medium | Low | Add the `/etc/hosts` line first (A9), then `nginx -t` |
| R-18 (Phase 2) | Someone adds `--forwarded-allow-ips`, so the client-IP evidence shows the real client instead of `192.168.20.10` | Low | Medium | FR-WHO-04; G13 checks the unit file |
| R-19 (Phase 2) | Port 8080 blocked by the host firewall, or already in use | Medium | Low | `sudo ufw allow 8080/tcp` / Windows inbound rule; else forward 8081 and use that |
| R-20 (Phase 2) | The Wi-Fi blocks phone ↔ laptop traffic (AP isolation) | Medium | Medium | Phone hotspot, another laptop, or Tailscale (§5.16) |
| R-21 (Phase 2) | Old Node.js, so `npm create vite` or `npm run build` fails | Medium | Low | Node.js 22 LTS before the day |
| R-22 (Phase 2) | A secret is copied to a VM or committed | Low | High | `git archive` sends only committed files; `.env` made on VM2; T-60 |
| R-23 (Phase 2) | Option B: the Wi-Fi drops bridged VM traffic | Medium | Low | Phone hotspot or Ethernet; else stay on Option A (B is only a Could) |
| R-24 (Phase 2) | Conflicts in shared files (`router.js`, `requirements.txt`) | Low | Medium | One owner each; Zainab creates all stubs in G9 and adds `gunicorn` there |
| R-25 (Phase 2) | The phone's own IP does not show up (some VirtualBox versions show `10.0.2.2`; Ali's shows the real IP) | Low | Low | Explain it in Q4; if the TA wants the phone's IP, add a bridged adapter to VM1 (OD-18) |

### 14.2 Limitations (state these honestly in the report)

- HS256 uses one shared secret. Fine for one backend, wrong for many services.
- No token revocation. Logout only clears the cookie; a stolen token works until `exp`.
- No login brute-force limiter in Phase 1.
- Plain HTTP only, so `COOKIE_SECURE=false` until HTTPS in Phase 3.
- Runs on laptops only. No VM, Nginx or Docker yet.
- Each member has their own DB and keys, so data made on one laptop cannot be read on another.

**Phase 2 limitations (Phase 2):**

- Still plain HTTP: the cookie and passwords cross the network unencrypted, and `COOKIE_SECURE=false`. HTTPS comes in Phase 3.
- No firewall rules inside the VMs yet (UFW is Phase 3); the lab network is private to the laptop, and only port 8080 is opened on the host.
- The host itself can still reach the backend on `192.168.20.20:8000` over the lab network (other devices cannot).
- `X-Real-IP` / `X-Forwarded-For` can be faked by anyone who reaches port 8000, so we only show them and never trust them.
- Through the port forward, the address Nginx sees may differ between VirtualBox setups: it is the device's own IP on Ali's laptop, but it could be VirtualBox's `10.0.2.2`.
- The VMs do not start when the laptop boots; someone starts them in VirtualBox, and then every service comes up by itself.
- One VM per role: no redundancy, no database backups.
- The frontend route guard only hides pages; the real checks are in the backend (401/403).

---

## 15. Open Decisions

| ID | Question | Who decides | Default until decided |
|---|---|---|---|
| OD-01 | The PDF says group size 2; we are 3. Is the scope the same? | TA | Same scope, bigger split (this plan) |
| OD-02 | Is Mini Cloudflare approved, with sites as the "form records"? | TA | Yes, proceed |
| OD-03 | What is the exact deadline (date and time)? | Course / TA | End of the planned day |
| OD-04 | Report format: Markdown → PDF, or Word? | All three | `report/phase1/report.md`, exported to PDF |
| OD-05 | ~~Update `GIT_GUIDE.md` to match this plan~~ **Done** (2026-12-09): personal branches, each member merges their own branch into `main` (no pull requests), task IDs, file ownership | All three | — |
| OD-06 | ~~Which network for the tests (home Wi-Fi, university Wi-Fi, phone hotspot)?~~ **Decided** (2026-12-09): we work from three homes, so each member's home Wi-Fi with their own phone as the partner device; all laptops on Linux (§5.3) | All three, in kickoff | — |
| OD-09 | Does the TA accept a phone (or Tailscale `100.x` IPs) as the partner machine for tests 2, 4, whoami remote and 5432 refused? | TA | Yes: a phone on the same Wi-Fi behaves exactly like a partner laptop |
| OD-07 | Format of the viva / demo (live, recorded, per member)? | TA | Live, each member explains their own part |
| OD-08 | Split `system.py` into `health.py` and `whoami.py` (differs from the master doc)? | All three | Yes, split (one owner per file) |
| OD-10 (Phase 2) | What is the Phase 2 deadline, and is it again one day? | Course / TA | One day, 4 sessions (this plan) |
| OD-11 (Phase 2) | Whose laptop is the deployment host for the final run and evidence? | All three, in kickoff | Ali's Linux laptop: Ali owns the network evidence, and one host keeps the MACs and screenshots consistent |
| OD-12 (Phase 2) | The PDF picks XX from "Partner A" in a group of 2. With 3 members, is the lowest roll number (BSCS25020 → XX = 20, hostnames `bscs25020-…`) right? | TA | Yes, lowest roll number |
| OD-13 (Phase 2) | Option A (both VMs on one laptop) or Option B (VM2 on a partner's laptop)? | All three | **TA allows both (2026-12-11).** Option A on every laptop; Option B only if two members meet (Could, §5.17) |
| OD-14 (Phase 2) | Phase 2 report: a separate `report/phase2/report.md` → PDF, or added to the Phase 1 report? | All three | Separate, in `report/phase2/` |
| OD-15 (Phase 2) | Does the frontend need an admin page and a status page (not in the PDF)? | All three | Yes, as Should items (§4.2) |
| OD-16 (Phase 2) | Can we use Docker instead of the VMs? | TA | **Answered 2026-12-11: no, VMs are compulsory.** The Docker design is kept in Appendix A for Phase 3 |
| OD-17 (Phase 2) | Which remote client does each member use? | All three, in kickoff | Zoha and Zainab: own phone on the same Wi-Fi; Ali: a teammate's laptop over Tailscale, or a family laptop on the same Wi-Fi. Any member may use either option |
| OD-18 (Phase 2) | If Nginx sees `10.0.2.2` through the port forward and not the phone's IP, is that enough for the "from outside" evidence? (Not needed on Ali's laptop: it shows the phone's IP.) | TA | Yes, and we explain why; if not, add a bridged adapter to VM1 (§5.16) |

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

**Phase 2 terms (Phase 2):**

| Term | Meaning |
|---|---|
| `api.lab.local` | The name VM1 uses for VM2; written into VM1's `/etc/hosts` |
| Bridged adapter | A VM network card that joins the laptop's real LAN, like another computer on the Wi-Fi (Option B) |
| CORS | Browser rules for calling another origin; not needed here because the frontend and the API share one origin |
| Default gateway | The router a host sends packets to when the destination is not on a directly connected subnet |
| `dist/` | The production build of the frontend (`npm run build`): plain HTML, JS and CSS files |
| gunicorn | A Python process manager; here it runs several uvicorn workers for the FastAPI app |
| History mode | vue-router URLs without `#` (`/sites`); the server must answer every path with `index.html` |
| Host-only network | A private VirtualBox network between the laptop and its VMs; nothing else can reach it |
| `journalctl` | Shows the logs of systemd services (`journalctl -u minicf-api`) |
| NAT adapter | A VM network card that reaches the internet through the laptop, with VirtualBox rewriting addresses |
| netplan | Ubuntu's network configuration, written in YAML under `/etc/netplan/` |
| Nginx | Web server; here it serves files and acts as a reverse proxy |
| `nsswitch.conf` | Says in which order Linux looks up names (`hosts: files dns` = `/etc/hosts` first, then DNS) |
| On-link | A destination in a directly connected subnet, reached without a gateway (via ARP) |
| `pg_hba.conf` | PostgreSQL's "host-based authentication" file: who may log in, to which database, from which address, with which method |
| Port forwarding | A NAT rule that sends connections on one port of the laptop to a port of a VM |
| Reverse proxy | A server that receives client requests and forwards them to another server on the client's behalf |
| Same origin | Same scheme + host + port; the browser sends `SameSite=Strict` cookies and allows `fetch` without CORS |
| scram-sha-256 | A password check where the password itself is never sent to the server |
| SPA | Single-page application: one `index.html`; JavaScript changes the page without reloading |
| systemd unit | A file that tells Linux how to start, stop and restart a service (`minicf-api.service`) |
| Tailscale | A tool that builds a private network (`100.x.y.z` addresses) between your devices over the internet |
| `try_files` | Nginx rule: send the file if it exists, otherwise `index.html` |
| VirtualBox | The program that runs our VMs on the laptop |
| VM (virtual machine) | A complete computer simulated by VirtualBox, with its own OS, network cards, IP and hostname |
| Vite | Frontend build tool and dev server |
| Vue 3 | JavaScript framework for building pages from components |
| vue-router | Vue's library that maps URLs to views |
| `X-Real-IP` / `X-Forwarded-For` | Headers Nginx adds to tell the backend the original client's IP |

---

## Appendix A. Docker design kept for Phase 3 (not used in Phase 2)

Before the TA's answer (OD-16) we planned Phase 2 on Docker. The TA requires VMs for Phase 2, so this design is **not** part of Phase 2. It is kept because Phase 3 moves the app into Docker (`nginx:stable`, `python:3.12-slim`, `postgres:16`), and it is a ready starting point then. Owners, tests and evidence for it will be planned in Phase 3.

The idea: three containers on two Docker networks. `lab` (`192.168.20.0/24`): `web` (Nginx + the Vue build, `192.168.20.10`, the only published port) and `api` (gunicorn, `192.168.20.20`). `dbnet` (`10.20.0.0/24`, internal, no way out): `api` (`10.20.0.20`) and `db` (PostgreSQL 16, `10.20.0.30`).

### A.1 Install Docker

**Linux (Ali, Zainab):**

```bash
sudo apt install -y docker.io docker-compose-v2      # Ubuntu packages (Docker's own docker-ce + docker-compose-plugin also work)
sudo usermod -aG docker $USER                        # log out and back in after this
sudo systemctl enable --now docker                   # Docker starts at boot
docker run --rm hello-world && docker compose version
```

**Windows (Zoha):** install Docker Desktop with the WSL 2 backend. Settings → General → tick "Start Docker Desktop when you sign in". Run the commands below in Git Bash or PowerShell from `mini-cloudflare/`.

**Everyone:**

```bash
docker pull postgres:16 && docker pull python:3.12-slim && docker pull nginx:stable && docker pull node:22-alpine
docker network ls       # no other network may use 192.168.20.0/24 or 10.20.0.0/24
node -v                 # 22.x, for npm run dev
```

### A.2 The compose file

`mini-cloudflare/docker-compose.yml`:

```yaml
name: minicf

services:
  db:
    build: { context: ., dockerfile: deploy/db/Dockerfile }
    hostname: bscs25020-db
    environment:
      POSTGRES_USER: minicf
      POSTGRES_DB: minicf
      POSTGRES_PASSWORD: ${DB_PASSWORD:?set DB_PASSWORD in .env}
    volumes:
      - dbdata:/var/lib/postgresql/data
    networks:
      dbnet: { ipv4_address: 10.20.0.30 }
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U minicf -d minicf"]
      interval: 5s
      retries: 12
    restart: unless-stopped

  api:
    build: { context: ., dockerfile: backend/Dockerfile }
    hostname: bscs25020-api
    environment:
      DATABASE_URL: postgresql+psycopg2://minicf:${DB_PASSWORD}@db:5432/minicf
      JWT_SECRET: ${JWT_SECRET:?set JWT_SECRET in .env}
      JWT_EXPIRE_MIN: ${JWT_EXPIRE_MIN:-30}
      FERNET_KEY: ${FERNET_KEY:?set FERNET_KEY in .env}
      COOKIE_SECURE: ${COOKIE_SECURE:-false}
      SERVER_IP: 192.168.20.20
      ADMIN_EMAIL: ${ADMIN_EMAIL:-}
      ADMIN_PASSWORD: ${ADMIN_PASSWORD:-}
    depends_on:
      db: { condition: service_healthy }
    networks:
      lab:   { ipv4_address: 192.168.20.20 }
      dbnet: { ipv4_address: 10.20.0.20 }
    restart: unless-stopped

  web:
    build: { context: ., dockerfile: deploy/web/Dockerfile }
    hostname: bscs25020-web
    extra_hosts:
      - "api.lab.local:192.168.20.20"
    ports:
      - "${WEB_PORT:-80}:80"          # the ONLY published port
    depends_on: [api]
    networks:
      lab: { ipv4_address: 192.168.20.10 }
    restart: unless-stopped

networks:
  lab:
    ipam:
      config: [{ subnet: 192.168.20.0/24, gateway: 192.168.20.1 }]
  dbnet:
    internal: true                    # no gateway, no internet, nothing published
    ipam:
      config: [{ subnet: 10.20.0.0/24 }]

volumes:
  dbdata:
```

- The build context is `mini-cloudflare/` for all three images, so each Dockerfile can copy from `backend/`, `scripts/`, `frontend/` and `deploy/`.
- Compose reads `mini-cloudflare/.env` by itself for the `${…}` values. `:?` stops with a clear message if a secret is missing (like FR-SEC-01).

### A.3 The `db` image

`deploy/db/Dockerfile`:

```dockerfile
FROM postgres:16
RUN apt-get update && apt-get install -y --no-install-recommends iproute2 iputils-ping \
    && rm -rf /var/lib/apt/lists/*
COPY deploy/db/pg_hba.conf /etc/postgresql/pg_hba.conf
# The PDF's two locks: listen only on our dbnet address, and use our pg_hba.conf
CMD ["postgres", "-c", "listen_addresses=10.20.0.30", "-c", "hba_file=/etc/postgresql/pg_hba.conf"]
```

`deploy/db/pg_hba.conf`:

```
# TYPE  DATABASE  USER      ADDRESS         METHOD
local   all       all                       trust            # only via "docker compose exec db psql" (needs Docker access)
host    minicf    minicf    10.20.0.20/32   scram-sha-256    # the api container, and nothing else
```

- `POSTGRES_PASSWORD` is used **only the first time**, while the volume is empty. PostgreSQL 16 stores it as a SCRAM hash (`password_encryption = scram-sha-256` is the default).
- Changing `DB_PASSWORD` later does **not** change the stored password: either run `ALTER USER minicf PASSWORD '…';` in psql, or `docker compose down -v` (deletes all data) and start again.

**Checks:**

```bash
docker compose ps                         # db "healthy"
docker compose exec db bash               # prompt: root@bscs25020-db:/#
  ss -tulnp                               # 10.20.0.30:5432 only
  psql -U minicf minicf -c "SHOW listen_addresses;" -c "SHOW hba_file;" -c "SHOW password_encryption;"
  psql -h 10.20.0.30 -U minicf minicf     # REJECTED: no pg_hba.conf entry for host "10.20.0.30"
```

The rejection proves the second lock: even from inside `db`, only `api`'s address may log in over TCP.

### A.4 The `api` image, secrets and the dev override

`backend/Dockerfile`:

```dockerfile
FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends iproute2 iputils-ping \
    && rm -rf /var/lib/apt/lists/* \
    && useradd --system --no-create-home --shell /usr/sbin/nologin minicf
WORKDIR /srv/minicf/backend
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY backend/app ./app
COPY scripts/seed_admin.py /srv/minicf/scripts/seed_admin.py
USER minicf
EXPOSE 8000
# The command the PDF puts in the systemd unit. Only the dev override changes GUNICORN_BIND.
CMD ["sh", "-c", "exec gunicorn app.main:app --worker-class uvicorn.workers.UvicornWorker --workers 2 --bind ${GUNICORN_BIND:-192.168.20.20:8000} --access-logfile - --error-logfile -"]
```

- The layout `/srv/minicf/backend` + `/srv/minicf/scripts` matches the repo, so `seed_admin.py` finds `backend/` without changes.
- `config.py` still calls `load_dotenv(backend/.env)`, but the image has no such file; the values come from the environment that compose sets. No code changes.
- **Do not** add `--forwarded-allow-ips` or a `FORWARDED_ALLOW_IPS` variable (FR-WHO-04).
- Newer uvicorn versions print a deprecation warning for `uvicorn.workers`, but it still works. If it is ever removed, add `uvicorn-worker` to `requirements.txt` and use `uvicorn_worker.UvicornWorker`.
- To log the `/whoami` line (FR-WHO-03), use `logging.getLogger("uvicorn.error").info(...)`; it shows up in `docker compose logs api`.

`mini-cloudflare/.dockerignore`:

```
**/.env
**/venv/
**/__pycache__/
**/node_modules/
frontend/dist/
report/
**/jar.txt
```

`mini-cloudflare/.env.example` (committed, empty values). Copy it to `mini-cloudflare/.env`, which is never committed (the root `.gitignore` rule `.env` already covers it):

```ini
# URL-safe, because it goes inside DATABASE_URL: python -c "import secrets; print(secrets.token_urlsafe(24))"
DB_PASSWORD=
# python -c "import secrets; print(secrets.token_urlsafe(48))"
JWT_SECRET=
JWT_EXPIRE_MIN=30
# python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
FERNET_KEY=
COOKIE_SECURE=false
ADMIN_EMAIL=
ADMIN_PASSWORD=
WEB_PORT=80
```

Run the `python -c` lines with the Phase 1 venv active (the Fernet one needs `cryptography`). Each member makes their **own** values; in your own `.env` set `ADMIN_EMAIL=admin1@test.com` (I-10).

`mini-cloudflare/docker-compose.dev.yml` (frontend development only):

```yaml
services:
  api:
    environment:
      GUNICORN_BIND: 0.0.0.0:8000
    ports:
      - "127.0.0.1:8000:8000"     # this laptop only, never the LAN
```

**Start, seed, check:**

```bash
cd mini-cloudflare
cp .env.example .env && nano .env                     # first time only: your OWN values
docker compose up -d --build
docker compose ps                                     # db healthy, api and web running
docker compose exec api python ../scripts/seed_admin.py
docker compose exec api bash                          # prompt: minicf@bscs25020-api:/srv/minicf/backend$
  ss -tulnp ; ip -br addr ; ip route
docker compose logs -f api
```

### A.5 The `web` image

`deploy/web/Dockerfile`:

```dockerfile
# Stage 1: build the Vue app (replaces "npm run build" + scp in the PDF)
FROM node:22-alpine AS build
WORKDIR /src
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

# Stage 2: Nginx with the build and the PDF's config
FROM nginx:stable
RUN apt-get update && apt-get install -y --no-install-recommends iproute2 iputils-ping \
    && rm -rf /var/lib/apt/lists/*
COPY deploy/web/lab.conf /etc/nginx/conf.d/default.conf
COPY --from=build /src/dist /var/www/app
```

`deploy/web/lab.conf`, exactly the PDF's config (Phase 2, plain HTTP):

```nginx
server {
    listen 80 default_server;
    root /var/www/app;
    location / { try_files $uri /index.html; }

    location /api/ {
        proxy_pass http://api.lab.local:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
```

- `proxy_pass` has no path after the port, so Nginx passes the path unchanged: `/api/v1/health` arrives at the backend as `/api/v1/health`.
- Nginx looks up `api.lab.local` when it starts. Without the `extra_hosts` line it stops with "host not found in upstream".
- `try_files $uri /index.html`: a real file (`/assets/index-abc.js`) is sent as it is; any other path (`/sites`) gets `index.html`, and vue-router shows the right page. Without it, refreshing `/sites` gives a 404.
- After any frontend change: `docker compose up -d --build web`.

**Checks:** `docker compose exec web nginx -t`; `docker compose exec web bash` → `ss -tulnp`, `cat /etc/hosts`, `getent hosts api.lab.local`; on the host `curl -I http://localhost/sites` → `200`.
