# Mini Cloudflare — Task Order & Dependencies

Group 23 · CN Project 01, Phase 1 · Timeline: **1 day, 4 sessions** · No Group Leader

| Member | Area | Task IDs |
|---|---|---|
| Member 1: Ali Zafar Awan (BSCS25042) | Backend core and auth | A1 … A8 |
| Member 2: Zainab Tariq (BSCS25086) | Records and database | G1 … G8 |
| Member 3: Zoha Sohail (BSCS25020) | Sockets and network tests | Z1 … Z8 |

Full task details (what, estimate, "done when") are in [SRS §11.1 Task list per member](SRS.md#111-task-list-per-member). Dependencies with reasons are in [SRS §11.2](SRS.md#112-task-dependencies).

**Where files go:** everything we submit (code, scripts, report, README) lives in the **`mini-cloudflare/`** folder. Paths below like `sockets/server.py` or `report/parts/ali.md` are inside it. Planning docs (`docs/`, `GIT_GUIDE.md`) stay at the top and are not submitted. See [SRS §9.2](SRS.md#92-folder-and-file-structure).

## How to read this file

Go through the steps from top to bottom. Tasks in the same step can be done at the same time by different people. A task may start only when everything in its "Waits for" column is done. "Nothing" means it can start right away. When you finish a task, put ✅ in its **Status** cell, commit, and include the change in your next PR. Update only your own rows, so the file does not conflict.

**Legend:** ✅ = done · 🔄 = must be redone or re-tested · empty = not done yet

**Before the day (everyone):** install Python 3.12+, Git, VS Code, PostgreSQL 16+ and curl (plus Git Bash on Windows), get repo access (Zoha adds Ali and Zainab as collaborators), and create your personal branch (`ali`, `zainab` or `zoha`). **Zoha and Zainab:** also set up your phone as the partner device (Termux or a-Shell, `client.py` copied, laptop can `ping` it): [SRS §5.3](SRS.md#53-network-setup-and-ip-record). Steps: [GIT_GUIDE.md](../GIT_GUIDE.md) → One-time setup.

**Git in one line:** work on your own branch → PR to `main` → the next person in the review ring reviews and merges (**Ali's PRs → Zoha, Zoha's PRs → Zainab, Zainab's PRs → Ali**) → everyone merges `main` into their branch. Never commit `.env`. All project files are text (no Packet Tracer `.pkt` files), so each file has one owner. Ali owns `main.py`, the one file where all parts are combined.

**We work from three homes.** Code, reviews and merges go through GitHub. Do the kickoff, the halfway check, Z7 and the rehearsal together on a call (Meet or Discord, with screen sharing). Two-device tests use your **own phone** on your home Wi-Fi as the partner device, so nobody waits for a teammate's laptop.

---

## 1. Step-by-Step Order

### Step 1 — Kickoff & setup (Session 1) · **DO IT FIRST, IN THE FIRST 45 MINUTES OF THE DAY**

This step unblocks everyone.

| Task | Who | What | Waits for | Status |
|---|---|---|---|---|
| Kickoff | All | 15 min: agree interfaces I-01 to I-10 ([SRS §11](SRS.md#11-team-roles--work-split)); on a call; confirm Zoha's and Zainab's phones are ready as partner devices (SRS §5.3) | Nothing | ✅ |
| A1 | Ali | Repo skeleton: `.gitignore` first, folders, `requirements.txt`, `.env.example`, router stubs; PR (Zoha merges at once) | Nothing | ✅ |
| G1 | Zainab | Create `minicf` DB user + database, confirm `127.0.0.1` only; help others with Postgres | Nothing | |
| Z1 | Zoha | Own venv + DB; laptop and phone IPs in SRS §5.3; laptop pings own phone; open TCP 9000 and 8000 in the firewall | Nothing | |

### Step 2 — First code (Session 1)

| Task | Who | What | Waits for | Status |
|---|---|---|---|---|
| A2 | Ali | `config.py`, `db.py`, `models.py` (User, Site) | A1 | ✅ |
| G2 | Zainab | `schemas_sites.py` (SiteCreate, SiteUpdate, SiteOut) | A1 | |
| Z2 | Zoha | `sockets/server.py` + `sockets/client.py`; quick test 1 | Z1 | |

### Step 3 — Security helpers & socket tests (Session 1)

| Task | Who | What | Waits for | Status |
|---|---|---|---|---|
| A3 | Ali | `security.py` (6 helpers) + `deps.py` (401 / 403) | A2 | ✅ |
| Z3 | Zoha | Socket tests 1–4 with own phone as partner, `ss`/`netstat` capture, real test table; PR | Z2 | |

While waiting, Zainab reads PDF §3.2, 3.5 and 3.6, and drafts `routers/sites.py` against the agreed function names (I-03).

### Step 4 — Foundation lands (Session 2)

| Task | Who | What | Waits for | Status |
|---|---|---|---|---|
| A4 | Ali | `main.py` (JSON shape, 422→400, error handlers, all routers) + `seed_admin.py`; PR. Tell the group: "foundation is in" | A3 | |
| Z5 | Zoha | `scripts/smoke.sh` (14 checks, PASS/FAIL, exit code); PR | A1 | |

### Step 5 — Features (Session 2)

| Task | Who | What | Waits for | Status |
|---|---|---|---|---|
| A5 | Ali | Register, login (cookie), logout | A4 | |
| G3 | Zainab | Pull foundation, own `.env`, run server, test users + hand-made tokens | A4, G1 | |
| Z4 | Zoha | `routers/whoami.py`; local test + remote test from own phone; PR | A4, Z3 | |

### Step 6 — More features (Session 2)

| Task | Who | What | Waits for | Status |
|---|---|---|---|---|
| A6 | Ali | Change password, `/auth/me`, cookie-flag + decoded-JWT evidence; PR | A5 | |
| G4 | Zainab | Sites CRUD + `/records`, Fernet, 404 ownership rule; PR | G2, G3 | |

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
| G5 | Zainab | `routers/admin.py` + `routers/health.py`; PR | G4 | |
| Z6 | Zoha | `report/evidence/` with 7 subfolders; `README.md`, tested in a fresh clone | A4, Z5 | |

### Step 8 — Integrate & collect evidence (Session 3)

| Task | Who | What | Waits for | Status |
|---|---|---|---|---|
| G6 | Zainab | `curl -v` evidence for 200, 201, 400, 401, 403, 404 | G5 | |
| G7 | Zainab | DB evidence: encrypted row vs API, `$2b$` hashes, health true/false, `ss` 5432, 5432 refused | G5, A5 | |
| A7 | Ali | Integration check on merged `main`: admin 200/403/401, secrets check, `git shortlog -sn` | A6, G5, Z4, Z5 | |

### Step 9 — Final check on `main` (Session 3)

| Task | Who | What | Waits for | Status |
|---|---|---|---|---|
| Z7 | Zoha | Run `smoke.sh` on merged `main` with Ali; save output; check evidence table row by row | A7 | |

### Step 10 — Report, demo & viva prep (Session 4)

| Task | Who | What | Waits for | Status |
|---|---|---|---|---|
| A8 | Ali | `report/parts/ali.md` (auth, JWT, cookie, weaknesses); viva prep | A7 | |
| G8 | Zainab | `report/parts/zainab.md` (DB link, encryption, status codes, Q5); viva prep | G7 | |
| Z8 | Zoha | `report/parts/zoha.md` (sockets, whoami, Q1–Q4, Git history); then join all parts into `report/report.md` | Z7 to start; A8 and G8 before the join | |

### Step 11 — Final rehearsal (Session 4, last 30 minutes)

| Task | Who | What | Waits for | Status |
|---|---|---|---|---|
| Rehearsal | All | Run the demo once from a clean start; each member explains their own part, then one question about a teammate's part | Z8 | |

---

## 2. Each Person's Own Order

### Ali Zafar Awan — Backend core and auth

| # | Task | Session | Needs from a teammate |
|---|---|---|---|
| 1 | A1 Repo skeleton | 1 | Kickoff agreement; Zoha merges the PR quickly |
| 2 | A2 Config, DB, models | 1 | — |
| 3 | A3 Security helpers + deps | 1 | — |
| 4 | A4 `main.py` + seed script | 2 | Zoha reviews and merges the PR |
| 5 | A5 Register, login, logout | 2 | — |
| 6 | A6 Change password, `/me`, JWT evidence | 2 | — |
| 7 | A7 Integration check on `main` | 3 | **G5**, **Z4**, **Z5** merged |
| 8 | A8 Report part + viva prep | 4 | — |

**You also help:** review and merge Zainab's PRs; run **Z7** together with Zoha.

### Zainab Tariq — Records and database

| # | Task | Session | Needs from a teammate |
|---|---|---|---|
| 1 | G1 DB user + database | 1 | — |
| 2 | G2 Site schemas | 1 | **A1** |
| 3 | G3 Run foundation, test users + tokens | 2 | **A4** |
| 4 | G4 Sites CRUD + `/records` | 2 | Ali reviews and merges the PR |
| 5 | G5 Admin routes + `/health` | 3 | Ali reviews and merges the PR |
| 6 | G6 Status-code evidence | 3 | — |
| 7 | G7 Database evidence | 3 | **A5** (real registered users); own phone for the 5432 test |
| 8 | G8 Report part + viva prep | 4 | — |

**You also help:** Postgres setup help for Ali and Zoha; review and merge Zoha's PRs.

### Zoha Sohail — Sockets and network tests

| # | Task | Session | Needs from a teammate |
|---|---|---|---|
| 1 | Z1 Venv, DB, LAN IPs, firewall | 1 | — |
| 2 | Z2 `server.py` + `client.py` | 1 | — |
| 3 | Z3 Socket tests 1–4 | 1 | Own phone (no teammate needed); Zainab reviews the PR |
| 4 | Z4 `/whoami` | 2 | **A4**; own phone |
| 5 | Z5 `smoke.sh` | 2 | **A1** (passes fully only after **A6**, **G4**, **G5** are merged) |
| 6 | Z6 Evidence folders + README | 3 | **A4** |
| 7 | Z7 Smoke test on `main` + evidence check | 3 | **A7** |
| 8 | Z8 Report part, join report, rehearsal | 4 | **A8**, **G8** (for the join) |

**You also help:** review and merge Ali's PRs (be quick with **A1** and **A4**, they unblock everyone); file teammates' evidence in `report/evidence/`; help whoever is behind at the halfway mark.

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
| Any PR waiting for review | The PR's author, because their next task needs it on `main`. Reviewers answer within 15 minutes. |

**Critical chain:** `A1 → A2 → A3 → A4 → G3 → G4 → G5 → A7 → Z7 → Z8`

Check the critical chain together at the start of every session. If any task on it is late, the whole day is late, so help its owner first.
