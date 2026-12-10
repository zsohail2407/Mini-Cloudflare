# Mini Cloudflare — Task Order & Dependencies

Group 23 · CN Project 01, Phase 1 · Timeline: **1 day, 4 sessions** · No Group Leader

**Phase 2 (all on Docker) is below Phase 1:** [jump to Phase 2](#phase-2--frontend-integration--deployment-on-docker).

| Member | Area | Task IDs |
|---|---|---|
| Member 1: Ali Zafar Awan (BSCS25042) | Backend core and auth | A1 … A8 |
| Member 2: Zainab Tariq (BSCS25086) | Records and database | G1 … G8 |
| Member 3: Zoha Sohail (BSCS25020) | Sockets and network tests | Z1 … Z8 |

Full task details (what, estimate, "done when") are in [SRS §11.1 Task list per member](SRS.md#111-task-list-per-member). Dependencies with reasons are in [SRS §11.2](SRS.md#112-task-dependencies).

**Where files go:** everything we submit (code, scripts, report, README) lives in the **`mini-cloudflare/`** folder. Paths below like `sockets/server.py` or `report/parts/ali.md` are inside it. Planning docs (`docs/`, `GIT_GUIDE.md`) stay at the top and are not submitted. See [SRS §9.2](SRS.md#92-folder-and-file-structure).

## How to read this file

Go through the steps from top to bottom. Tasks in the same step can be done at the same time by different people. A task may start only when everything in its "Waits for" column is done. "Nothing" means it can start right away. When you finish a task, put ✅ in its **Status** cell, commit, and merge it to `main` with the task. Update only your own rows, so the file does not conflict.

**Legend:** ✅ = done · 🔄 = must be redone or re-tested · empty = not done yet

**Before the day (everyone):** install Python 3.12+, Git, VS Code, PostgreSQL 16+ and curl (plus Git Bash on Windows), get repo access (Zoha adds Ali and Zainab as collaborators), and create your personal branch (`ali`, `zainab` or `zoha`). **Zoha and Zainab:** also set up your phone as the partner device (Termux or a-Shell, `client.py` copied, laptop can `ping` it): [SRS §5.3](SRS.md#53-network-setup-and-ip-record). Steps: [GIT_GUIDE.md](../GIT_GUIDE.md) → One-time setup.

**Git in one line:** work on your own branch → when a task works, merge `main` into your branch and test → merge your branch into `main` and push (say "merging" / "merged" in the chat, one person at a time) → everyone merges `main` into their branch. Steps: [GIT_GUIDE.md](../GIT_GUIDE.md). Never commit `.env`. All project files are text (no Packet Tracer `.pkt` files), so each file has one owner. Ali owns `main.py`, the one file where all parts are combined.

**We work from three homes.** Code is shared through GitHub. Do the kickoff, the halfway check, Z7 and the rehearsal together on a call (Meet or Discord, with screen sharing). Two-device tests use your **own phone** on your home Wi-Fi as the partner device, so nobody waits for a teammate's laptop.

---

## 1. Step-by-Step Order

### Step 1 — Kickoff & setup (Session 1) · **DO IT FIRST, IN THE FIRST 45 MINUTES OF THE DAY**

This step unblocks everyone.

| Task | Who | What | Waits for | Status |
|---|---|---|---|---|
| Kickoff | All | 15 min: agree interfaces I-01 to I-10 ([SRS §11](SRS.md#11-team-roles--work-split)); on a call; confirm Zoha's and Zainab's phones are ready as partner devices (SRS §5.3) | Nothing | ✅ |
| A1 | Ali | Repo skeleton: `.gitignore` first, folders, `requirements.txt`, `.env.example`, router stubs; merge to `main` at once | Nothing | ✅ |
| G1 | Zainab | Create `minicf` DB user + database, confirm `127.0.0.1` only; help others with Postgres | Nothing |✅|
| Z1 | Zoha | Own venv + DB; laptop and phone IPs in SRS §5.3; laptop pings own phone; open TCP 9000 and 8000 in the firewall | Nothing | ✅ |

### Step 2 — First code (Session 1)

| Task | Who | What | Waits for | Status |
|---|---|---|---|---|
| A2 | Ali | `config.py`, `db.py`, `models.py` (User, Site) | A1 | ✅ |
| G2 | Zainab | `schemas_sites.py` (SiteCreate, SiteUpdate, SiteOut) | A1 |✅|
| Z2 | Zoha | `sockets/server.py` + `sockets/client.py`; quick test 1 | Z1 | ✅ |

### Step 3 — Security helpers & socket tests (Session 1)

| Task | Who | What | Waits for | Status |
|---|---|---|---|---|
| A3 | Ali | `security.py` (6 helpers) + `deps.py` (401 / 403) | A2 | ✅ |
| Z3 | Zoha | Socket tests 1–4 with own phone as partner, `ss`/`netstat` capture, real test table; merge to `main` | Z2 | ✅ |

While waiting, Zainab reads PDF §3.2, 3.5 and 3.6, and drafts `routers/sites.py` against the agreed function names (I-03).

### Step 4 — Foundation lands (Session 2)

| Task | Who | What | Waits for | Status |
|---|---|---|---|---|
| A4 | Ali | `main.py` (JSON shape, 422→400, error handlers, all routers) + `seed_admin.py`; merge to `main`. Tell the group: "foundation is in" | A3 | ✅ |
| Z5 | Zoha | `scripts/smoke.sh` (14 checks, PASS/FAIL, exit code); merge to `main` | A1 | ✅ |

### Step 5 — Features (Session 2)

| Task | Who | What | Waits for | Status |
|---|---|---|---|---|
| A5 | Ali | Register, login (cookie), logout | A4 | ✅ |
| G3 | Zainab | Pull foundation, own `.env`, run server, test users + hand-made tokens | A4, G1 |✅|
| Z4 | Zoha | `routers/whoami.py`; local test + remote test from own phone; merge to `main` | A4, Z3 | ✅ |

### Step 6 — More features (Session 2)

| Task | Who | What | Waits for | Status |
|---|---|---|---|---|
| A6 | Ali | Change password, `/auth/me`, cookie-flag + decoded-JWT evidence; merge to `main` | A5 | ✅ |
| G4 | Zainab | Sites CRUD + `/records`, Fernet, 404 ownership rule; merge to `main` | G2, G3 |✅|

> ### ⏸ **HALFWAY MARK — end of Session 2**
> All of these must be true. Check them together before the break:
> - Foundation (A1 to A4) merged on `main`; `/docs` loads for all three
> - Register, login, logout, change password, `/auth/me` work (A5, A6)
> - Sites CRUD works with hand-made tokens (G4)
> - Socket tests 1–4 done with screenshots (Z3)
> - `/whoami` shows local and remote (Z4)
> - `smoke.sh` written (Z5)
>
> **If anything is missing:** the owner says so now, Zoha helps test it, and we drop Could, then Should items ([SRS §4](SRS.md#4-scope--priorities)). We never drop a Must.

### Step 7 — Admin, health & README (Session 3)

| Task | Who | What | Waits for | Status |
|---|---|---|---|---|
| G5 | Zainab | `routers/admin.py` + `routers/health.py`; merge to `main` | G4 |✅|
| Z6 | Zoha | `report/evidence/` with 7 subfolders; `README.md`, tested in a fresh clone | A4, Z5 | ✅ |

### Step 8 — Integrate & collect evidence (Session 3)

| Task | Who | What | Waits for | Status |
|---|---|---|---|---|
| G6 | Zainab | `curl -v` evidence for 200, 201, 400, 401, 403, 404 | G5 |✅|
| G7 | Zainab | DB evidence: encrypted row vs API, `$2b$` hashes, health true/false, `ss` 5432, 5432 refused | G5, A5 |✅|
| A7 | Ali | Integration check on merged `main`: admin 200/403/401, secrets check, `git shortlog -sn` | A6, G5, Z4, Z5 | ✅ |

### Step 9 — Final check on `main` (Session 3)

| Task | Who | What | Waits for | Status |
|---|---|---|---|---|
| Z7 | Zoha | Run `smoke.sh` on merged `main` with Ali; save output; check evidence table row by row | A7 | ✅ |

### Step 10 — Report, demo & viva prep (Session 4)

| Task | Who | What | Waits for | Status |
|---|---|---|---|---|
| A8 | Ali | `report/parts/ali.md` (auth, JWT, cookie, weaknesses); viva prep | A7 | ✅ |
| G8 | Zainab | `report/parts/zainab.md` (DB link, encryption, status codes, Q5); viva prep | G7 | |
| Z8 | Zoha | `report/parts/zoha.md` (sockets, whoami, Q1–Q4, Git history); then join all parts into `report/report.md` | Z7 to start; A8 and G8 before the join | ✅ |

### Step 11 — Final rehearsal (Session 4, last 30 minutes)

| Task | Who | What | Waits for | Status |
|---|---|---|---|---|
| Rehearsal | All | Run the demo once from a clean start; each member explains their own part, then one question about a teammate's part | Z8 | |

---

## 2. Each Person's Own Order

### Ali Zafar Awan — Backend core and auth

| # | Task | Session | Needs from a teammate |
|---|---|---|---|
| 1 | A1 Repo skeleton | 1 | Kickoff agreement; merge to `main` quickly |
| 2 | A2 Config, DB, models | 1 | — |
| 3 | A3 Security helpers + deps | 1 | — |
| 4 | A4 `main.py` + seed script | 2 | Merge to `main` quickly: Zainab and Zoha wait for it |
| 5 | A5 Register, login, logout | 2 | — |
| 6 | A6 Change password, `/me`, JWT evidence | 2 | — |
| 7 | A7 Integration check on `main` | 3 | **G5**, **Z4**, **Z5** merged |
| 8 | A8 Report part + viva prep | 4 | — |

**You also help:** run **Z7** together with Zoha.

### Zainab Tariq — Records and database

| # | Task | Session | Needs from a teammate |
|---|---|---|---|
| 1 | G1 DB user + database | 1 | — |
| 2 | G2 Site schemas | 1 | **A1** |
| 3 | G3 Run foundation, test users + tokens | 2 | **A4** |
| 4 | G4 Sites CRUD + `/records` | 2 | — |
| 5 | G5 Admin routes + `/health` | 3 | — |
| 6 | G6 Status-code evidence | 3 | — |
| 7 | G7 Database evidence | 3 | **A5** (real registered users); own phone for the 5432 test |
| 8 | G8 Report part + viva prep | 4 | — |

**You also help:** Postgres setup help for Ali and Zoha.

### Zoha Sohail — Sockets and network tests

| # | Task | Session | Needs from a teammate |
|---|---|---|---|
| 1 | Z1 Venv, DB, LAN IPs, firewall | 1 | — |
| 2 | Z2 `server.py` + `client.py` | 1 | — |
| 3 | Z3 Socket tests 1–4 | 1 | Own phone (no teammate needed) |
| 4 | Z4 `/whoami` | 2 | **A4**; own phone |
| 5 | Z5 `smoke.sh` | 2 | **A1** (passes fully only after **A6**, **G4**, **G5** are merged) |
| 6 | Z6 Evidence folders + README | 3 | **A4** |
| 7 | Z7 Smoke test on `main` + evidence check | 3 | **A7** |
| 8 | Z8 Report part, join report, rehearsal | 4 | **A8**, **G8** (for the join) |

**You also help:** file teammates' evidence in `report/evidence/`; help whoever is behind at the halfway mark.

---

## 3. Who Is Waiting for Whom

| If this is late… | …these people are blocked |
|---|---|
| Kickoff (interfaces I-01 to I-10) | Everyone. Nobody should write code before the interfaces are agreed. |
| A1 Repo skeleton | Ali (A2), Zainab (G2), Zoha (Z5) |
| A2 / A3 | Ali (A4), and through it Zainab and Zoha |
| A4 Foundation merged | Ali (A5), Zainab (G3 → G4), Zoha (Z4, Z6) |
| G1 Postgres help | Ali and Zoha, only if their own Postgres setup fails |
| Z1 Zoha's phone not set up | Zoha (Z3 socket tests 2 and 4, Z4 whoami remote) |
| Zainab's phone not set up | Zainab (G7, 5432 refused) |
| A5 Login | Ali (A6), Zainab (G7: needs real `$2b$` hashes) |
| G4 Sites CRUD | Zainab (G5), then Ali (A7) and Zoha (Z7) |
| G5 Admin + health | Zainab (G6, G7), Ali (A7) |
| Z4 / Z5 | Ali (A7) |
| A7 Integration check | Zoha (Z7), Ali (A8) |
| A8 / G8 Report parts | Zoha (the join in Z8) and the final rehearsal |
| A finished task not merged to `main` | Everyone whose task needs it. Merge as soon as it works, then say "merged" in the chat. |

**Critical chain:** `A1 → A2 → A3 → A4 → G3 → G4 → G5 → A7 → Z7 → Z8`

Check the critical chain together at the start of every session. If any task on it is late, the whole day is late, so help its owner first.


---
---

# Phase 2 — Frontend, Integration & Deployment on Docker

Group 23 · CN Project 01, Phase 2 · Timeline: **1 day, 4 sessions** (OD-10) · No Group Leader · Phase 1 above stays as it is

| Member | Phase 2 area | Task IDs | Remote client for tests |
|---|---|---|---|
| Member 1: Ali Zafar Awan (BSCS25042) | Lab network + `web` container | A9 … A14 | Another laptop (a teammate's over Tailscale, or one on the same Wi-Fi) |
| Member 2: Zainab Tariq (BSCS25086) | Frontend core + `api` container | G9 … G14 | Own phone on the same Wi-Fi |
| Member 3: Zoha Sohail (BSCS25020) | Records pages + `db` container | Z9 … Z14 | Own phone on the same Wi-Fi |

Full task details are in [SRS §11.5 Phase 2 task list](SRS.md#115-phase-2-task-list-per-member-phase-2), dependencies with reasons in [SRS §11.6](SRS.md#116-phase-2-task-dependencies-phase-2), the Docker files in [SRS §7.10–7.14](SRS.md#710-install-docker-phase-2-before-the-day).

**Everything runs on Docker, on every laptop.** The PDF asks for two VMs. We run the same idea as three containers (`web`, `api`, `db`) that every member starts with `docker compose up -d --build` (OD-16). What the PDF asks for and what we do instead: [SRS §5.17](SRS.md#517-phase-2-pdf-items-and-our-docker-equivalents-phase-2). If the TA says real VMs are required, use [SRS Appendix A](SRS.md#appendix-a-fallback-the-two-vm-deployment-of-the-pdf-phase-2).

**Two ways to test from outside.** Every remote test can use a **phone** or **another laptop** ([SRS §5.16](SRS.md#516-remote-test-clients-phone-or-another-laptop-phase-2)). Both open `http://<laptop LAN IP>` (or the Tailscale `100.x.y.z` address). Say in the evidence caption which one you used.

## How to read Phase 2

Same rules as Phase 1: go from top to bottom, start a task only when its "Waits for" column is done, put ✅ in your own Status cells, and merge to `main` with the task. Commit messages start with the task ID (`G9: ...`).

**Before the day (everyone):**
- Install Docker: Docker Engine + Compose on Linux (Ali, Zainab), or Docker Desktop with WSL 2 on Windows (Zoha). Make it start at boot.
- Pull the four images: `postgres:16`, `python:3.12-slim`, `nginx:stable`, `node:22-alpine`.
- Install Node.js 22 LTS. Check that `docker run --rm hello-world` works.
- Check that `docker network ls` shows nothing on `192.168.20.0/24` or `10.20.0.0/24`.
- Have your remote client ready: your phone from Phase 1, or another laptop on the same Wi-Fi.

Steps: [SRS §7.10](SRS.md#710-install-docker-phase-2-before-the-day).

**Your own `.env`:** after A9 + G10 are merged, everyone runs `cp mini-cloudflare/.env.example mini-cloudflare/.env` and fills in their **own** values ([SRS §7.13](SRS.md#713-the-api-image-secrets-and-the-dev-override-phase-2-zainab)). Never commit `.env`.

## 0. Moving Phase 1 into Docker (which Phase 1 task moves where)

Phase 1 code is **not rewritten**. Each finished Phase 1 task is packaged into a container by one Phase 2 task, then tested again on the Docker stack. Details: [SRS §5.18](SRS.md#518-moving-phase-1-into-docker-task-by-task-phase-2).

| Phase 1 task (done ✅) | Runs in Docker as | Moved by | Who |
|---|---|---|---|
| A1 skeleton, A2 config/DB, A3 security, A4 `main.py` + seed | `api` container (`backend/Dockerfile`, gunicorn on `192.168.20.20:8000`), settings from `.env`, seed with `docker compose exec api` | **G10** | Zainab |
| A5, A6 auth routes + cookie | Same routes, now behind the Vue login/register/change-password pages | **G11, G12** | Zainab |
| A7 integration check | Repeated on the full Docker stack + restart test + "no secrets in images" | **G13** | Zainab |
| G1 Postgres user + DB | `db` container (`postgres:16`, `dbnet` only, `pg_hba.conf` for `api` only, volume `dbdata`) | **Z9** | Zoha |
| G2–G5 sites, admin, health | Unchanged code inside `api`; used by the records pages; tested through `web` | **Z10–Z13** | Zoha |
| G6, G7 status codes + DB evidence | Redone with `docker compose exec db psql`, `docker compose stop db`, 5432 refused from a phone or another laptop | **Z13** | Zoha |
| Z1 IPs + firewall | Networks `lab` + `dbnet` with static IPs in `docker-compose.yml`; only port 80 published | **A9** | Ali |
| Z2, Z3 socket programs + tests 1–4 | Stay on the host; Phase 1 evidence stands (Could: `server.py` in a container) | — | Ali |
| Z4 `/whoami` | + `x_real_ip`, `x_forwarded_for`; through Nginx the client is `192.168.20.10` | **A11** | Ali |
| Z5, Z7 `smoke.sh` + final check | `BASE=http://localhost/api/v1 bash scripts/smoke.sh`, and from another laptop with the LAN IP | **A13** | Ali |
| Z6 README | + "Run with Docker", "Test from a phone or another laptop" | **A12** | Ali |
| A8, G8, Z8 report parts + join | New parts in `report/phase2/parts/`, joined in `report/phase2/report.md` | **G14, Z14, A14** | Each |

---

## Phase 2 · 1. Step-by-Step Order

### P2 Step 1 — Kickoff & first merges (Session 1) · **DO IT FIRST, IN THE FIRST 45 MINUTES**

This step unblocks everyone. G9 and A9 are merged to `main` as soon as they work.

| Task | Who | What | Waits for | Status |
|---|---|---|---|---|
| P2 Kickoff | All | 15 min on a call: agree interfaces I-11 to I-18 ([SRS §11.4](SRS.md#114-phase-2-roles-and-interfaces-phase-2)); confirm the deployment host (OD-11) and each member's remote client (OD-17); note what to ask the TA about Docker instead of VMs (OD-16) | Nothing | |
| G9 | Zainab | Vite + Vue skeleton, `vite.config.js` proxy, `api.js`, `router.js` with stub views for every owner, `package-lock.json`; `gunicorn` in `requirements.txt`; merge at once | Nothing | |
| A9 | Ali | `docker-compose.yml` (networks `lab` + `dbnet`, IPs, hostnames, `extra_hosts`, only port 80, restart, volume) + one-line stub Dockerfiles; merge at once | Nothing | |
| Z9 | Zoha | `db` image: `deploy/db/Dockerfile` + `pg_hba.conf`; test inside Ali's compose; merge | Nothing (test needs A9) | |

### P2 Step 2 — Containers up (Session 1)

| Task | Who | What | Waits for | Status |
|---|---|---|---|---|
| G10 | Zainab | `api` image (`backend/Dockerfile`), `.dockerignore`, root `.env.example`, `docker-compose.dev.yml`; stack runs; seed admin; merge | A9, Z9, G9 | |
| A10 | Ali | `web` image: multi-stage `deploy/web/Dockerfile` + `deploy/web/lab.conf` (the PDF's Nginx config); merge | A9, G9 | |
| Z10 | Zoha | `SitesView.vue` (records table, delete, edit link, "show all" for admins) | G9 | |
| Stack on every laptop | All | `git pull`, make your own `.env`, `docker compose up -d --build`, seed, open `http://localhost`; say "stack runs" in the chat | G10, A10 | |

### P2 Step 3 — Auth pages (Sessions 1–2)

| Task | Who | What | Waits for | Status |
|---|---|---|---|---|
| G11 | Zainab | `auth.js`, route guard, `App.vue` nav bar, `LoginView.vue`, `RegisterView.vue` | G9 | |

### P2 Step 4 — Features through the proxy (Session 2)

| Task | Who | What | Waits for | Status |
|---|---|---|---|---|
| G12 | Zainab | `ChangePasswordView.vue`; dev evidence (relative requests, HttpOnly cookie, empty `localStorage`, `grep` of `dist/`); merge | G11 | |
| Z11 | Zoha | `SiteFormView.vue` (create: name, slug, origin URL, secret; edit: name + settings); merge | Z10 | |
| A11 | Ali | `/whoami` + `x_real_ip`, `x_forwarded_for`, log line; `StatusView.vue`; evidence from laptop + **another laptop**; merge | A10, G10 | |

### P2 Step 5 — Admin page (Session 2)

| Task | Who | What | Waits for | Status |
|---|---|---|---|---|
| Z12 | Zoha | `AdminView.vue` (all users, all sites); merge | G11, Z11 | |

> ### ⏸ **PHASE 2 HALFWAY MARK — end of Session 2**
> All of these must be true. Check them together on a call before the break:
> - `docker compose up -d --build` starts `web`, `api` and `db` on **all three laptops** (A9, Z9, G10, A10)
> - Login, register, change password and logout work (G9, G11, G12)
> - The records list and form work (Z10, Z11)
> - `http://localhost` shows the app through Nginx, and a phone **or** another laptop opens `http://<LAN IP>` on at least one laptop
>
> **If anything is missing:** the owner says so now, a teammate helps, and we drop Could, then Should items ([SRS §4.2](SRS.md#42-phase-2-phase-2)). We never drop a Must.

| Task | Who | What | Waits for | Status |
|---|---|---|---|---|
| P2 Halfway check | All | The four points above, on a call | Z12 or the end of Session 2 | |

### P2 Step 6 — Evidence on your own laptop (Session 3)

| Task | Who | What | Waits for | Status |
|---|---|---|---|---|
| Z13 | Zoha | DB evidence in Docker (psql ciphertext vs browser, `$2b$`, health true/false with `db` stopped, `ss` in `db`, hba rejection); browser test through `web`; **own phone**: app works, 8000 + 5432 refused | G10, A10, Z11 | |
| A12 | Ali | Network evidence (addressing table + MACs, `ip addr/route/neigh`, pings, `/etc/hosts`, `ss` in `web`); `report/phase2/evidence/` with 10 folders; README "Run with Docker" + "Test from a phone or another laptop", checked from a fresh clone on Windows | A10 | |

### P2 Step 7 — Final run on the deployment host (Session 3, on a call)

| Task | Who | What | Waits for | Status |
|---|---|---|---|---|
| G13 | Zainab | On Ali's laptop (the deployment host), Zainab leading on the call while Ali shares the screen: fresh clone of `main`; `.env`, `up --build`, seed; browser on `http://localhost` + `http://192.168.20.10`; crash test + Docker restart / reboot; **another laptop** (Zainab's own over Tailscale, or one on Ali's Wi-Fi); secrets check; admin 200/403/401 through `web` | G12, Z12, A11, A12 | |
| A13 | Ali | With Zainab: `smoke.sh` through `web` from the laptop and from another laptop; PDF §6 "Done when" + evidence table row by row; hostname in every screenshot | G13 | |

### P2 Step 8 — Report & viva prep (Session 4)

| Task | Who | What | Waits for | Status |
|---|---|---|---|---|
| G14 | Zainab | `report/phase2/parts/zainab.md` (frontend, `api.js`, cookie + `/auth/me`, Vite proxy vs Nginx, `api` image, gunicorn, restart policy, Q5) | G13 | |
| Z14 | Zoha | `report/phase2/parts/zoha.md` (records pages, `db` image, `listen_addresses` vs `pg_hba.conf`, scram-sha-256, internal network, Q3) | Z13 | |
| A14 | Ali | `report/phase2/parts/ali.md` (Docker networks, addressing, routing, names, Nginx, two TCP connections, remote clients, Q1, Q2, Q4); join all three into `report/phase2/report.md` | A13; G14 and Z14 before the join | |

### P2 Step 9 — Final rehearsal (Session 4, last 30 minutes)

| Task | Who | What | Waits for | Status |
|---|---|---|---|---|
| P2 Rehearsal | All | On a call: `docker compose up` from scratch, the demo from a phone **and** from another laptop, the Q1–Q5 answers, "why Docker instead of VMs" (SRS §5.17) | A14 | |

---

## Phase 2 · 2. Each Person's Own Order

### Ali Zafar Awan — Lab network + `web` container

1. **A9** `docker-compose.yml` + stub Dockerfiles → merge at once (everyone needs it).
2. **A10** `web` image (frontend build + Nginx) → merge.
3. **A11** `/whoami` through the proxy + Status page; another laptop as the remote client → merge.
4. *(Halfway check)*
5. **A12** Network evidence, evidence folders, README (fresh-clone test on your laptop; Zoha repeats it on Windows).
6. **A13** Final check with Zainab (smoke test from the laptop and from another laptop).
7. **A14** Report part, join the report, run the rehearsal.

### Zainab Tariq — Frontend core + `api` container

1. **G9** Frontend skeleton → merge at once (Zoha and Ali need it).
2. **G10** `api` image → stack runs on your laptop → merge → say "api container is in".
3. **G11** Auth pages, guard, nav bar.
4. **G12** Change password + dev evidence → merge.
5. *(Halfway check)*
6. **G13** Final run on Ali's laptop (the deployment host): you lead on the call while Ali shares the screen; restart tests; your own laptop over Tailscale as the remote client.
7. **G14** Report part + viva prep.

### Zoha Sohail — Records pages + `db` container

1. **Z9** `db` image → test inside Ali's compose → merge → say "db container is in".
2. **Z10** Records list (from G9's stub).
3. **Z11** Record form → merge.
4. **Z12** Admin page → merge.
5. *(Halfway check)*
6. **Z13** DB + integration evidence in Docker; own phone as the remote client.
7. **Z14** Report part + viva prep.

---

## Phase 2 · 3. Who Is Waiting for Whom

| If this is late… | …these people are blocked |
|---|---|
| P2 Kickoff (I-11 to I-18) | Everyone |
| Docker not installed before the day | That member: nothing runs. Install it first; meanwhile work in dev (`npm run dev`) against the Phase 1 backend |
| G9 Frontend skeleton | Zainab (G11), Zoha (Z10), Ali (A10: needs `package-lock.json`), and G10 (gunicorn) |
| A9 Compose file | Zainab (G10), Zoha (Z9 test), Ali (A10) |
| Z9 `db` image | Zainab (G10: `api` waits for a healthy `db`) |
| G10 `api` image | Ali (A11), Zoha (Z13), every member's "stack on every laptop" |
| A10 `web` image | Ali (A11, A12), Zoha (Z13), the halfway check |
| G11 Auth pages | Zainab (G12), Zoha (Z12: needs the admin role) |
| A11 / A12 | Zainab (G13) |
| G13 Final run | Ali (A13), Zainab (G14) |
| G14 / Z14 Report parts | Ali (the join in A14) and the rehearsal |
| A remote client not working (AP isolation) | That member's T-56. Use the phone's hotspot, another laptop, or Tailscale ([SRS §5.16](SRS.md#516-remote-test-clients-phone-or-another-laptop-phase-2)) |
| A finished task not merged to `main` | Everyone whose task needs it. Merge as soon as it works, then say "merged" in the chat. |

**Critical chain:** `A9 + Z9 → G10 → A11 → G13 → A13 → A14` (the frontend chain `G9 → G11 → G12` runs beside it and joins at G13).

Check the critical chain together at the start of every session. If any task on it is late, help its owner first.
