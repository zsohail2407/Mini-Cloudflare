# Mini Cloudflare — Task Order & Dependencies

Group 23 · CN Project 01, Phase 1 · No Group Leader

**Phase 2 (two VMs) is below Phase 1:** [jump to Phase 2](#phase-2--frontend-integration--vm-deployment). **Phase 3 (security, Docker, submission) is at the end:** [jump to Phase 3](#phase-3--network-security-docker--submission).

| Member | Area | Task IDs |
|---|---|---|
| Member 1: Ali Zafar Awan (BSCS25042) | Backend core and auth | A1 … A8 |
| Member 2: Zainab Tariq (BSCS25086) | Records and database | G1 … G8 |
| Member 3: Zoha Sohail (BSCS25020) | Sockets and network tests | Z1 … Z8 |

Full task details (what, "done when") are in [SRS §11.1 Task list per member](SRS.md#111-task-list-per-member). Dependencies with reasons are in [SRS §11.2](SRS.md#112-task-dependencies).

**Where files go:** everything we submit (code, scripts, report, README) lives in the **`mini-cloudflare/`** folder. Paths below like `sockets/server.py` or `report/phase1/parts/ali.md` are inside it. Planning docs (`docs/`, `GIT_GUIDE.md`) stay at the top and are not submitted. See [SRS §9.2](SRS.md#92-folder-and-file-structure).

## How to read this file

Go through the steps from top to bottom. Tasks in the same step can be done at the same time by different people. A task may start only when everything in its "Waits for" column is done. "Nothing" means it can start right away. When you finish a task, put ✅ in its **Status** cell, commit, and merge it to `main` with the task. Update only your own rows, so the file does not conflict.

**Legend:** ✅ = done · 🔄 = must be redone or re-tested · empty = not done yet

**Before starting (everyone):** install Python 3.12+, Git, VS Code, PostgreSQL 16+ and curl (plus Git Bash on Windows), get repo access (Zoha adds Ali and Zainab as collaborators), and create your personal branch (`ali`, `zainab` or `zoha`). **Zoha and Zainab:** also set up your phone as the partner device (Termux or a-Shell, `client.py` copied, laptop can `ping` it): [SRS §5.3](SRS.md#53-network-setup-and-ip-record). Steps: [GIT_GUIDE.md](GIT_GUIDE.md) → One-time setup.

**Git in one line:** work on your own branch → when a task works, merge `main` into your branch and test → merge your branch into `main` and push (say "merging" / "merged" in the chat, one person at a time) → everyone merges `main` into their branch. Steps: [GIT_GUIDE.md](GIT_GUIDE.md). Never commit `.env`. All project files are text (no Packet Tracer `.pkt` files), so each file has one owner. Ali owns `main.py`, the one file where all parts are combined.

**We work from three homes.** Code is shared through GitHub. Do the kickoff, the halfway check, Z7 and the rehearsal together on a call (Meet or Discord, with screen sharing). Two-device tests use your **own phone** on your home Wi-Fi as the partner device, so nobody waits for a teammate's laptop.

---

## 1. Step-by-Step Order

### Step 1 — Kickoff & setup · **DO IT FIRST**

This step unblocks everyone.

| Task | Who | What | Waits for | Status |
|---|---|---|---|---|
| Kickoff | All | Agree interfaces I-01 to I-10 ([SRS §11](SRS.md#11-team-roles--work-split)); on a call; confirm Zoha's and Zainab's phones are ready as partner devices (SRS §5.3) | Nothing | ✅ |
| A1 | Ali | Repo skeleton: `.gitignore` first, folders, `requirements.txt`, `.env.example`, router stubs; merge to `main` at once | Nothing | ✅ |
| G1 | Zainab | Create `minicf` DB user + database, confirm `127.0.0.1` only; help others with Postgres | Nothing |✅|
| Z1 | Zoha | Own venv + DB; laptop and phone IPs in SRS §5.3; laptop pings own phone; open TCP 9000 and 8000 in the firewall | Nothing | ✅ |

### Step 2 — First code

| Task | Who | What | Waits for | Status |
|---|---|---|---|---|
| A2 | Ali | `config.py`, `db.py`, `models.py` (User, Site) | A1 | ✅ |
| G2 | Zainab | `schemas_sites.py` (SiteCreate, SiteUpdate, SiteOut) | A1 |✅|
| Z2 | Zoha | `sockets/server.py` + `sockets/client.py`; quick test 1 | Z1 | ✅ |

### Step 3 — Security helpers & socket tests

| Task | Who | What | Waits for | Status |
|---|---|---|---|---|
| A3 | Ali | `security.py` (6 helpers) + `deps.py` (401 / 403) | A2 | ✅ |
| Z3 | Zoha | Socket tests 1–4 with own phone as partner, `ss`/`netstat` capture, real test table; merge to `main` | Z2 | ✅ |

While waiting, Zainab reads PDF §3.2, 3.5 and 3.6, and drafts `routers/sites.py` against the agreed function names (I-03).

### Step 4 — Foundation lands

| Task | Who | What | Waits for | Status |
|---|---|---|---|---|
| A4 | Ali | `main.py` (JSON shape, 422→400, error handlers, all routers) + `seed_admin.py`; merge to `main`. Tell the group: "foundation is in" | A3 | ✅ |
| Z5 | Zoha | `scripts/smoke.sh` (14 checks, PASS/FAIL, exit code); merge to `main` | A1 | ✅ |

### Step 5 — Features

| Task | Who | What | Waits for | Status |
|---|---|---|---|---|
| A5 | Ali | Register, login (cookie), logout | A4 | ✅ |
| G3 | Zainab | Pull foundation, own `.env`, run server, test users + hand-made tokens | A4, G1 |✅|
| Z4 | Zoha | `routers/whoami.py`; local test + remote test from own phone; merge to `main` | A4, Z3 | ✅ |

### Step 6 — More features

| Task | Who | What | Waits for | Status |
|---|---|---|---|---|
| A6 | Ali | Change password, `/auth/me`, cookie-flag + decoded-JWT evidence; merge to `main` | A5 | ✅ |
| G4 | Zainab | Sites CRUD + `/records`, Fernet, 404 ownership rule; merge to `main` | G2, G3 |✅|

> ### ⏸ **HALFWAY MARK**
> All of these must be true. Check them together:
> - Foundation (A1 to A4) merged on `main`; `/docs` loads for all three
> - Register, login, logout, change password, `/auth/me` work (A5, A6)
> - Sites CRUD works with hand-made tokens (G4)
> - Socket tests 1–4 done with screenshots (Z3)
> - `/whoami` shows local and remote (Z4)
> - `smoke.sh` written (Z5)
>
> **If anything is missing:** the owner says so now, Zoha helps test it, and we drop Could, then Should items ([SRS §4](SRS.md#4-scope--priorities)). We never drop a Must.

### Step 7 — Admin, health & README

| Task | Who | What | Waits for | Status |
|---|---|---|---|---|
| G5 | Zainab | `routers/admin.py` + `routers/health.py`; merge to `main` | G4 |✅|
| Z6 | Zoha | `report/phase1/evidence/` with 7 subfolders; `README.md`, tested in a fresh clone | A4, Z5 | ✅ |

### Step 8 — Integrate & collect evidence

| Task | Who | What | Waits for | Status |
|---|---|---|---|---|
| G6 | Zainab | `curl -v` evidence for 200, 201, 400, 401, 403, 404 | G5 |✅|
| G7 | Zainab | DB evidence: encrypted row vs API, `$2b$` hashes, health true/false, `ss` 5432, 5432 refused | G5, A5 |✅|
| A7 | Ali | Integration check on merged `main`: admin 200/403/401, secrets check, `git shortlog -sn` | A6, G5, Z4, Z5 | ✅ |

### Step 9 — Final check on `main`

| Task | Who | What | Waits for | Status |
|---|---|---|---|---|
| Z7 | Zoha | Run `smoke.sh` on merged `main` with Ali; save output; check evidence table row by row | A7 | ✅ |

### Step 10 — Report, demo & viva prep

| Task | Who | What | Waits for | Status |
|---|---|---|---|---|
| A8 | Ali | `report/phase1/parts/ali.md` (auth, JWT, cookie, weaknesses); viva prep | A7 | ✅ |
| G8 | Zainab | `report/phase1/parts/zainab.md` (DB link, encryption, status codes, Q5); viva prep | G7 | ✅ |
| Z8 | Zoha | `report/phase1/parts/zoha.md` (sockets, whoami, Q1–Q4, Git history); then join all parts into `report/phase1/report.md` | Z7 to start; A8 and G8 before the join | ✅ |

### Step 11 — Final rehearsal

| Task | Who | What | Waits for | Status |
|---|---|---|---|---|
| Rehearsal | All | Run the demo once from a clean start; each member explains their own part, then one question about a teammate's part | Z8 |✅|

---

## 2. Each Person's Own Order

### Ali Zafar Awan — Backend core and auth

| # | Task | Needs from a teammate |
|---|---|---|
| 1 | A1 Repo skeleton | Kickoff agreement; merge to `main` quickly |
| 2 | A2 Config, DB, models | — |
| 3 | A3 Security helpers + deps | — |
| 4 | A4 `main.py` + seed script | Merge to `main` quickly: Zainab and Zoha wait for it |
| 5 | A5 Register, login, logout | — |
| 6 | A6 Change password, `/me`, JWT evidence | — |
| 7 | A7 Integration check on `main` | **G5**, **Z4**, **Z5** merged |
| 8 | A8 Report part + viva prep | — |

**You also help:** run **Z7** together with Zoha.

### Zainab Tariq — Records and database

| # | Task | Needs from a teammate |
|---|---|---|
| 1 | G1 DB user + database | — |
| 2 | G2 Site schemas | **A1** |
| 3 | G3 Run foundation, test users + tokens | **A4** |
| 4 | G4 Sites CRUD + `/records` | — |
| 5 | G5 Admin routes + `/health` | — |
| 6 | G6 Status-code evidence | — |
| 7 | G7 Database evidence | **A5** (real registered users); own phone for the 5432 test |
| 8 | G8 Report part + viva prep | — |

**You also help:** Postgres setup help for Ali and Zoha.

### Zoha Sohail — Sockets and network tests

| # | Task | Needs from a teammate |
|---|---|---|
| 1 | Z1 Venv, DB, LAN IPs, firewall | — |
| 2 | Z2 `server.py` + `client.py` | — |
| 3 | Z3 Socket tests 1–4 | Own phone (no teammate needed) |
| 4 | Z4 `/whoami` | **A4**; own phone |
| 5 | Z5 `smoke.sh` | **A1** (passes fully only after **A6**, **G4**, **G5** are merged) |
| 6 | Z6 Evidence folders + README | **A4** |
| 7 | Z7 Smoke test on `main` + evidence check | **A7** |
| 8 | Z8 Report part, join report, rehearsal | **A8**, **G8** (for the join) |

**You also help:** file teammates' evidence in `report/phase1/evidence/`; help whoever is behind at the halfway mark.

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

Check the critical chain together often. If any task on it is late, everything after it is late, so help its owner first.


---
---

# Phase 2 — Frontend, Integration & VM Deployment

Group 23 · CN Project 01, Phase 2 · No Group Leader · Phase 1 above stays as it is

| Member | Phase 2 area | Task IDs | Remote client for tests |
|---|---|---|---|
| Member 1: Ali Zafar Awan (BSCS25042) | Lab network + VM1 (Nginx) | A9 … A14 | Another laptop (a teammate's over Tailscale, or one on the same Wi-Fi) |
| Member 2: Zainab Tariq (BSCS25086) | Frontend core + backend on VM2 | G9 … G14 | Own phone on the same Wi-Fi |
| Member 3: Zoha Sohail (BSCS25020) | Records pages + PostgreSQL on VM2 | Z9 … Z14 | Own phone on the same Wi-Fi |

Full task details are in [SRS §11.5 Phase 2 task list](SRS.md#115-phase-2-task-list-per-member-phase-2), dependencies with reasons in [SRS §11.6](SRS.md#116-phase-2-task-dependencies-phase-2), the VM setup guides in [SRS §7.10–7.14](SRS.md#710-virtualbox-and-the-two-vms-phase-2-everyone).

**Two VMs are compulsory (TA, 2026-12-11).** VM1 `bscs25020-web` (`192.168.20.10`, Nginx + frontend) and VM2 `bscs25020-api` (`192.168.20.20`, backend + PostgreSQL) on a VirtualBox host-only network `192.168.20.0/24`. The TA allows both VMs on one laptop (**Option A**) or VM2 on a partner's laptop (**Option B**). We work from three homes, so **every member builds both VMs on their own laptop (Option A)**. Option B is a Could for when two of you meet: [SRS §5.17](SRS.md#517-option-b-the-two-vms-on-two-laptops-phase-2).

**Two ways to test from outside.** A phone cannot reach the lab network, so VirtualBox forwards the laptop's **port 8080 to VM1's port 80**. Every remote test can use a **phone** or **another laptop**, opening `http://<laptop LAN IP>:8080` (or the Tailscale `100.x.y.z:8080`): [SRS §5.16](SRS.md#516-remote-test-clients-phone-or-another-laptop-phase-2). Say in the evidence caption which one you used.

## How to read Phase 2

Same rules as Phase 1: go from top to bottom, start a task only when its "Waits for" column is done, put ✅ in your own Status cells, and merge to `main` with the task. Commit messages start with the task ID (`A9: ...`).

**Before starting Phase 2 (everyone):**
- Install VirtualBox 7 and download the Ubuntu Server 24.04 ISO.
- Create and install **both VMs**: `bscs25020-web` (1 GB RAM) and `bscs25020-api` (1.5 GB RAM), user `lab`, with "Install OpenSSH server" ticked.
- Linux hosts only: create `/etc/vbox/networks.conf`.
- Install Node.js 22 LTS.
- Have your remote client ready: your phone from Phase 1, or another laptop on the same Wi-Fi.
- Check that Phase 1 still runs from `main`.

Steps: [SRS §7.10](SRS.md#710-virtualbox-and-the-two-vms-phase-2-everyone).

**VM2's `.env`** is made on VM2 itself, with your **own** secrets ([SRS §7.13](SRS.md#713-vm2-backend-under-systemd-phase-2-zainab)). Code reaches VM2 through `git archive`, so your laptop's `.env` and `venv/` are never copied. Never commit `.env`.

## 0. Moving Phase 1 onto the VMs (which Phase 1 task moves where)

Phase 1 code is **not rewritten**. Each finished Phase 1 task is copied onto the VMs by one Phase 2 task, then tested again there. Details: [SRS §5.18](SRS.md#518-moving-phase-1-onto-the-vms-task-by-task-phase-2).

| Phase 1 task (done ✅) | Runs on the VMs as | Moved by | Who |
|---|---|---|---|
| A1 skeleton, A2 config/DB, A3 security, A4 `main.py` + seed | Backend on VM2: gunicorn on `192.168.20.20:8000` under systemd, own `.env`, seed on VM2 | **G10** | Zainab |
| A5, A6 auth routes + cookie | Same routes, now behind the Vue login/register/change-password pages | **G11, G12** | Zainab |
| A7 integration check | Repeated on the VMs + reboot test | **G13** | Zainab |
| G1 Postgres user + DB | PostgreSQL on VM2, `localhost` only, `pg_hba.conf` only `127.0.0.1/32` | **Z9** | Zoha |
| G2–G5 sites, admin, health | Unchanged code on VM2; used by the records pages; tested through VM1 | **Z10–Z13** | Zoha |
| G6, G7 status codes + DB evidence | Redone on VM2: psql, `systemctl stop postgresql`, 5432 refused from VM1 and from a phone | **Z13** | Zoha |
| Z1 IPs + firewall | Host-only network, static IPs with netplan, port forward 8080 (allowed in the host firewall) | **A9** | Ali |
| Z2, Z3 socket programs + tests 1–4 | Stay on the host; Phase 1 evidence stands | — | Zoha |
| Z4 `/whoami` | + `x_real_ip`, `x_forwarded_for`; through Nginx the client is `192.168.20.10` | **A11** | Ali |
| Z5, Z7 `smoke.sh` + final check | `BASE=http://192.168.20.10/api/v1`, and from another laptop with `http://<LAN IP>:8080/api/v1` | **A13** | Ali |
| Z6 README | + "Deploy on two VMs", "Test from a phone or another laptop" | **A12** | Ali |
| A8, G8, Z8 report parts + join | New parts in `report/phase2/parts/`, joined in `report/phase2/report.md` | **A14, G14, Z14** | Each |

---

## Phase 2 · 1. Step-by-Step Order

### P2 Step 1 — Kickoff & first merges · **DO IT FIRST**

This step unblocks everyone. A9, G9 and Z9 are merged to `main` as soon as they work.

| Task | Who | What | Waits for | Status |
|---|---|---|---|---|
| P2 Kickoff | All | On a call: agree interfaces I-11 to I-18 ([SRS §11.4](SRS.md#114-phase-2-roles-and-interfaces-phase-2)); confirm both VMs are installed on every laptop, the deployment host (OD-11) and each member's remote client (OD-17) | Nothing | ✅ |
| A9 | Ali | Lab network guide: host-only network (DHCP off), adapters, `deploy/netplan/*.yaml`, VM1 `/etc/hosts`, SSH, port forward 8080 → VM1:80; merge at once | Nothing | ✅ |
| G9 | Zainab | Vite + Vue skeleton, `vite.config.js` proxy, `api.js`, `router.js` with stub views for every owner; `gunicorn` in `requirements.txt`; merge at once | Nothing | ✅ |
| Z9 | Zoha | PostgreSQL on VM2: user + DB, `listen_addresses = 'localhost'`, `deploy/postgres/pg_hba.conf`; merge | Nothing | ✅ |

### P2 Step 2 — Services on the VMs

| Task | Who | What | Waits for | Status |
|---|---|---|---|---|
| G10 | Zainab | Backend on VM2: `deploy/systemd/minicf-api.service`, `git archive` copy, venv, VM2 `.env`, seed, service enabled; merge | A9, Z9, G9 | ✅ |
| A10 | Ali | Nginx on VM1: `deploy/nginx/lab.conf` (the PDF's config), first build in `/var/www/app`; merge | A9, G9 | ✅ |
| Z10 | Zoha | `SitesView.vue` (records table, delete, edit link, "show all" for admins) | G9 | ✅ |

### P2 Step 3 — Everyone's own VMs + auth pages

| Task | Who | What | Waits for | Status |
|---|---|---|---|---|
| VMs ready on every laptop | All | `git pull`; follow SRS §7.11–7.14 on your own VMs (network, PostgreSQL, backend, Nginx); open `http://192.168.20.10`; say "VMs ready" in the chat | A9, Z9, G10, A10 | |
| G11 | Zainab | `auth.js`, route guard, `App.vue` nav bar, `LoginView.vue`, `RegisterView.vue` | G9 |✅|

### P2 Step 4 — Features through the proxy

| Task | Who | What | Waits for | Status |
|---|---|---|---|---|
| G12 | Zainab | `ChangePasswordView.vue`; dev evidence (relative requests, HttpOnly cookie, empty `localStorage`, `grep` of `dist/`); merge | G11 |✅|
| Z11 | Zoha | `SiteFormView.vue` (create: name, slug, origin URL, secret; edit: name + settings); merge | Z10 | ✅ |
| A11 | Ali | `/whoami` + `x_real_ip`, `x_forwarded_for`, log line; `StatusView.vue`; evidence from the host + **another laptop** through port 8080; merge | A10, G10 |✅|

### P2 Step 5 — Admin page

| Task | Who | What | Waits for | Status |
|---|---|---|---|---|
| Z12 | Zoha | `AdminView.vue` (all users, all sites); merge | G11, Z11 |✅|

> ### ⏸ **PHASE 2 HALFWAY MARK**
> All of these must be true. Check them together on a call:
> - Both VMs run on **all three laptops**, with network, PostgreSQL, backend and Nginx set up (A9, Z9, G10, A10)
> - Login, register, change password and logout work (G9, G11, G12)
> - The records list and form work (Z10, Z11)
> - `http://192.168.20.10` shows the app through Nginx, and a phone **or** another laptop opens `http://<LAN IP>:8080` on at least one laptop
>
> **If anything is missing:** the owner says so now, a teammate helps, and we drop Could, then Should items ([SRS §4.2](SRS.md#42-phase-2-phase-2)). We never drop a Must.

| Task | Who | What | Waits for | Status |
|---|---|---|---|---|
| P2 Halfway check | All | The four points above, on a call | Z12 |✅|

### P2 Step 6 — Evidence on your own VMs

| Task | Who | What | Waits for | Status |
|---|---|---|---|---|
| Z13 | Zoha | DB evidence on VM2 (psql ciphertext vs browser, `$2b$`, health true/false with PostgreSQL stopped, `ss`, `pg_hba.conf`, 5432 refused from VM1); browser test through VM1; **own phone**: app works, 8000 + 5432 refused | G10, A10, Z11 | ✅ |
| A12 | Ali | Network evidence (addressing table + MACs, `ip addr/route/neigh` on both VMs and the host, pings, `/etc/hosts`, `nsswitch.conf`, `ss` on VM1); `report/phase2/evidence/` with 10 folders; README "Deploy on two VMs" + "Test from a phone or another laptop" | A10 | ✅ |

### P2 Step 7 — Final run on the deployment host (on a call)

| Task | Who | What | Waits for | Status |
|---|---|---|---|---|
| G13 | Zainab | On Ali's laptop (the deployment host), Zainab leading on the call while Ali shares the screen: latest `main` on both VMs; browser on `http://192.168.20.10`; crash test + reboot of both VMs; **another laptop** (Zainab's own over Tailscale, or one on Ali's Wi-Fi); secrets check; admin 200/403/401 through VM1 | G12, Z12, A11, A12 | ✅ |
| A13 | Ali | With Zainab: `smoke.sh` through VM1 from the host and from another laptop; PDF §6 "Done when" + evidence table row by row; hostname in every screenshot. (Could: Option B if two members meet) | G13 | ✅ |

### P2 Step 8 — Report & viva prep

| Task | Who | What | Waits for | Status |
|---|---|---|---|---|
| A14 | Ali | `report/phase2/parts/ali.md` (lab network, addressing, routing, names, NAT + port forwarding, Nginx, two TCP connections, remote clients, Q1, Q2, Q4); join all three into `report/phase2/report.md` | A13; G14 and Z14 before the join |✅|
| G14 | Zainab | `report/phase2/parts/zainab.md` (frontend, `api.js`, cookie + `/auth/me`, Vite proxy vs Nginx, gunicorn, the systemd unit, Q5) | G13 | ✅ |
| Z14 | Zoha | `report/phase2/parts/zoha.md` (records pages, PostgreSQL on VM2, `listen_addresses` vs `pg_hba.conf`, scram-sha-256, Q3) | Z13 |✅|

### P2 Step 9 — Final rehearsal

| Task | Who | What | Waits for | Status |
|---|---|---|---|---|
| P2 Rehearsal | All | On a call: start both VMs on Ali's laptop, the demo from the host, from a phone **and** from another laptop, a VM reboot, the Q1–Q5 answers | A14 |✅|

---

## Phase 2 · 2. Each Person's Own Order

### Ali Zafar Awan — Lab network + VM1

1. **A9** Lab network guide + netplan files + port forward → merge at once (everyone needs it).
2. **A10** Nginx on VM1 with Zainab's first build → merge.
3. Build your own VMs: Zoha's PostgreSQL steps (Z9) and Zainab's backend steps (G10) on your VM2.
4. **A11** `/whoami` through the proxy + Status page; another laptop as the remote client → merge.
5. *(Halfway check)*
6. **A12** Network evidence, evidence folders, README.
7. **A13** Final check with Zainab (smoke test from the host and from another laptop).
8. **A14** Report part, join the report, run the rehearsal.

### Zainab Tariq — Frontend core + backend on VM2

1. **G9** Frontend skeleton → merge at once (Zoha and Ali need it).
2. **G10** Backend on VM2 → merge → say "backend guide is in".
3. Build your own VMs: Ali's network steps (A9), Zoha's PostgreSQL steps (Z9), Ali's Nginx steps (A10).
4. **G11** Auth pages, guard, nav bar.
5. **G12** Change password + dev evidence → merge.
6. *(Halfway check)*
7. **G13** Final run on Ali's laptop (the deployment host): you lead on the call while Ali shares the screen; reboot test; your own laptop over Tailscale as the remote client.
8. **G14** Report part + viva prep.

### Zoha Sohail — Records pages + PostgreSQL on VM2

1. **Z9** PostgreSQL on VM2 → merge → say "database guide is in".
2. **Z10** Records list (from G9's stub).
3. Build your own VMs: Ali's network steps (A9), Zainab's backend steps (G10), Ali's Nginx steps (A10). On Windows, the host-only adapter is "VirtualBox Host-Only Ethernet Adapter".
4. **Z11** Record form → merge.
5. **Z12** Admin page → merge.
6. *(Halfway check)*
7. **Z13** DB + integration evidence on your VMs; own phone as the remote client.
8. **Z14** Report part + viva prep.

---

## Phase 2 · 3. Who Is Waiting for Whom

| If this is late… | …these people are blocked |
|---|---|
| P2 Kickoff (I-11 to I-18) | Everyone |
| VMs not installed before starting | That member: nothing runs on the VMs. Install them first; meanwhile work in dev (`npm run dev`) against the Phase 1 backend |
| A9 Network guide | Zainab (G10), Ali (A10), and everyone's own VMs |
| G9 Frontend skeleton | Zainab (G10: gunicorn, G11), Zoha (Z10), Ali (A10: needs a build) |
| Z9 PostgreSQL guide | Zainab (G10: the backend needs the database) |
| G10 Backend on VM2 | Ali (A11), Zoha (Z13), everyone's own VMs |
| A10 Nginx on VM1 | Ali (A11, A12), Zoha (Z13), the halfway check |
| G11 Auth pages | Zainab (G12), Zoha (Z12: needs the admin role) |
| A11 / A12 | Zainab (G13) |
| G13 Final run | Ali (A13), Zainab (G14) |
| G14 / Z14 Report parts | Ali (the join in A14) and the rehearsal |
| A remote client not working (AP isolation, firewall) | That member's T-56. Allow TCP 8080 in the host firewall; use the phone's hotspot, another laptop, or Tailscale ([SRS §5.16](SRS.md#516-remote-test-clients-phone-or-another-laptop-phase-2)) |
| A finished task not merged to `main` | Everyone whose task needs it. Merge as soon as it works, then say "merged" in the chat. |

**Critical chain:** `A9 + Z9 → G10 → A11 → G13 → A13 → A14` (the frontend chain `G9 → G11 → G12` runs beside it and joins at G13).

Check the critical chain together often. If any task on it is late, help its owner first.


---
---

# Phase 3 — Network Security, Docker & Submission

Group 23 · CN Project 01, Phase 3 · No Group Leader · Phase 1 and Phase 2 above stay as they are

| Member | Phase 3 area | Task IDs |
|---|---|---|
| Member 1: Ali Zafar Awan (BSCS25042) | VM1 security (HTTPS, rate limit, firewall), Docker VM + `web` container, final PDF and ZIP | A15 … A21 (A22 bonus) |
| Member 2: Zainab Tariq (BSCS25086) | VM2 security (cookie, firewall), `api` container, security tests on Docker | G15 … G20 (G21 bonus) |
| Member 3: Zoha Sohail (BSCS25020) | `docker-compose.yml`, `db` container, Docker networking, comparison table, README | Z15 … Z20 |

Full task details are in [SRS §11.9 Phase 3 task list](SRS.md#119-phase-3-task-list-per-member-phase-3), dependencies with reasons in [SRS §11.10](SRS.md#1110-phase-3-task-dependencies-phase-3), and the setup guides in [SRS §7.17–7.25](SRS.md#717-vm1-https-phase-3-ali).

**Three parts:** (1) lock down the two VMs, (2) run the same app in Docker on a third VM `bscs25020-docker` (`192.168.20.30`), (3) break and fix, then submit.

**Where the work happens:** all graded VM work and screenshots are on the **deployment host** (Ali's laptop). Zainab and Zoha take part on a call with screen sharing, or in person. Files are still written and merged by their owner. The Docker files can be written and tried on any laptop with Docker.

## How to read Phase 3

Same rules as before: go from top to bottom, start a task only when its "Waits for" column is done, put ✅ in your own Status cells, and merge to `main` with the task. Commit messages start with the task ID (`A15: ...`).

**Before starting Phase 3:**
- Phase 2 works from `main` on the deployment host.
- The deployment host has about 20 GB of free disk for the third VM, and `nmap` is installed (`sudo apt install -y nmap`).
- Ask the TA about the open questions: 6 or 9 faults for three members (OD-20), the file name with three roll numbers (OD-21), one PDF for all phases (OD-22), deadline and viva date (OD-23). See [SRS §15](SRS.md#15-open-decisions).

**Three orders that must not be changed:**
1. HTTPS (A15) **before** `COOKIE_SECURE=true` (G15). Otherwise nobody can log in.
2. `nmap` "before" scans of both VMs (A17) **before** any firewall rule.
3. All security evidence saved **before** the first fault is injected.

## 0. What Phase 3 changes from Phase 2

Phase 2 evidence stays valid. Details: [SRS §5.21](SRS.md#521-what-phase-3-changes-from-phase-2-phase-3).

| Phase 2 | Phase 3 | Changed by | Who |
|---|---|---|---|
| A9 port forward 8080 → VM1:80 | 8443 → VM1:443 | **A15** | Ali |
| A10 Nginx on port 80 | HTTPS on 443, port 80 only redirects, login rate limit | **A15, A16** | Ali |
| G10 systemd unit and `.env` | + `--forwarded-allow-ips=192.168.20.10`, `COOKIE_SECURE=true` | **G15** | Zainab |
| A11 `/whoami` shows VM1 as the client | Shows the real client | **G15** | Zainab |
| Z9 PostgreSQL on `127.0.0.1` | Unchanged; now also behind a firewall with no rule for 5432 | **G16** | Zainab |
| Host can open `192.168.20.20:8000` | Blocked | **G16** | Zainab |
| A13 `smoke.sh` over HTTP | Same script over HTTPS, on both deployments | **A20** | Ali |
| Two VMs | + the same app in Docker on a third VM | **A18, G17, Z15, Z16** | All |

---

## Phase 3 · 1. Step-by-Step Order

### P3 Step 1 — Kickoff & first merges · **DO IT FIRST**

A15, G17 and Z15 can be done at the same time. Merge each one as soon as it works.

| Task | Who | What | Waits for | Status |
|---|---|---|---|---|
| P3 Kickoff | All | On a call: agree interfaces I-19 to I-26 ([SRS §11.8](SRS.md#118-phase-3-roles-and-interfaces-phase-3)); decide how to do break and fix (in person or remote control); check disk space on the deployment host | Nothing | |
| A15 | Ali | HTTPS on VM1: self-signed certificate, TLS 1.2/1.3 only, port 80 → 301, port forward 8443, `certs/`, `*.key` and `*.crt` in `.gitignore`; merge at once. Tell the group: "HTTPS is on" | Nothing | |
| G17 | Zainab | `api` container: `backend/Dockerfile`, `.dockerignore`; runs from the image alone; merge | Nothing | |
| Z15 | Zoha | `report/phase3/evidence/` with 9 folders; `docker-compose.yml` (`db`, `db-data`, `lab-net`, `depends_on`, only `443:443`), `.env.example`; merge | Nothing | |

### P3 Step 2 — Finish HTTPS and the login limit

| Task | Who | What | Waits for | Status |
|---|---|---|---|---|
| A16 | Ali | Login rate limit: `limit_req` with status 429, loop of 20 logins, matching Nginx log lines; merge | A15 | |
| G15 | Zainab | VM2: `COOKIE_SECURE=true`, `--forwarded-allow-ips=192.168.20.10`; cookie flags in `curl -v` and dev tools; `/whoami` shows the real client; merge | A15 | |

### P3 Step 3 — Firewall on VM1 & Docker VM

| Task | Who | What | Waits for | Status |
|---|---|---|---|---|
| A17 | Ali | `nmap` of **both** VMs first, then UFW on VM1 (443, 80, 22 from the admin IP), `nmap` again; merge. Tell the group: "before-scans are done" | A15 | |
| A18 | Ali | Docker VM `bscs25020-docker` with Docker Engine, UFW off; `web` container (`deploy/web/Dockerfile`, `deploy/web/lab.conf`); merge | A16 | |

### P3 Step 4 — Firewall on VM2 & Docker up

| Task | Who | What | Waits for | Status |
|---|---|---|---|---|
| G16 | Zainab | UFW on VM2 (8000 from `192.168.20.10` only, 22 from the admin IP, no rule for 5432); 7-row firewall test table; 401 vs timeout for the same target; merge | A17, G15 | |
| Z16 | Zoha | On a call with Ali: `docker compose up` on the Docker VM; inspect networks, names, bridge, iptables, closed ports; one line on what each output shows | A18, G17, Z15 | |

> ### ⏸ **PHASE 3 HALFWAY MARK**
> All of these must be true. Check them together on a call:
> - `https://bscs25020-web` shows the app, and `curl --cacert web.crt` works without `-k` (A15, G15)
> - The login loop gives 429 (A16)
> - UFW is on for both VMs, "before" and "after" scans are saved, the firewall table is filled (A17, G16)
> - The app runs in Docker at `https://192.168.20.30` with only 443 published (A18, G17, Z15, Z16)
>
> **If anything is missing:** the owner says so now, a teammate helps, and we drop Could, then Should items ([SRS §4.3](SRS.md#43-phase-3-phase-3)). We never drop a Must.

| Task | Who | What | Waits for | Status |
|---|---|---|---|---|
| P3 Halfway check | All | The four points above, on a call; then export the VMs as a backup | G16, Z16 | |

### P3 Step 5 — Test Docker, compare, document

| Task | Who | What | Waits for | Status |
|---|---|---|---|---|
| G18 | Zainab | Login and cookie, 429, and 401/403 tests against the Docker deployment | G15, Z16 | |
| Z17 | Zoha | Data survives `down` and `up`; start-up time and resources; VMs vs Docker comparison table | Z16 | |
| Z18 | Zoha | README parts "HTTPS and firewall" and "Docker"; Zainab follows them as a test; merge | G16, Z16 | |

### P3 Step 6 — Break and fix (together)

Rules and fault pool: [SRS §5.26](SRS.md#526-break-and-fix-rules-and-fault-pool-phase-3). How to inject and undo: [SRS §7.24](SRS.md#724-break-and-fix-how-to-inject-and-undo-phase-3). Take a snapshot of VM1 and VM2 first. **Keep your 3 faults secret; do not write them here or in the chat.**

| Task | Who | What | Waits for | Status |
|---|---|---|---|---|
| A19 | Ali | Inject 3 faults for Zainab (one at a time, from the VM console); fix Zoha's 3; fill your rows | A16, G16 | |
| G19 | Zainab | Inject 3 faults for Zoha; fix Ali's 3; fill your rows | A16, G16 | |
| Z19 | Zoha | Inject 3 faults for Ali; fix Zainab's 3; fill your rows | A16, G16 | |

### P3 Step 7 — Final check

| Task | Who | What | Waits for | Status |
|---|---|---|---|---|
| A20 | Ali | All faults gone, rules back to normal; reboot test; `smoke.sh` over HTTPS on both deployments; remote client on 8443; PDF §9 "Done when" and the evidence table row by row; no secrets or keys in Git | G18, Z17, Z18, A19, G19, Z19 | |

### P3 Step 8 — Report, PDF and ZIP

| Task | Who | What | Waits for | Status |
|---|---|---|---|---|
| G20 | Zainab | `report/phase3/parts/zainab.md` (cookie, trusted proxy, UFW on VM2, firewall table, app vs firewall, `api` image, Q3, Q5, Q6, Q7, own contribution statement) | G18, G19 | |
| Z20 | Zoha | `report/phase3/parts/zoha.md` (compose, network, volume, inspect output, comparison table, Q8, Q9, own contribution statement) | Z17, Z19 | |
| A21 | Ali | `report/phase3/parts/ali.md` (TLS, rate limit, UFW on VM1, Docker VM, `web`, Q1, Q2, Q4, own contribution statement); join all three; make the final PDF and ZIP ([SRS §7.25](SRS.md#725-final-pdf-and-zip-phase-3-ali)) | A20; G20 and Z20 before the join | |

### P3 Step 9 — Rehearsal and submission

| Task | Who | What | Waits for | Status |
|---|---|---|---|---|
| P3 Rehearsal | All | Demo of both deployments; each member answers alone on **any** part, not only their own; each makes one live change (for example, open a port for one IP only, then close it) | A21 | |
| P3 Submission | Ali | All three check the PDF and ZIP (names, contents, no secrets), then **one** upload | P3 Rehearsal | |

### P3 Bonus (Could, only when A20 is ✅)

| Task | Who | What | Waits for | Status |
|---|---|---|---|---|
| A22 | Ali | ModSecurity + OWASP Core Rule Set on VM1, blocking `' OR 1=1 --` | A20 | |
| G21 | Zainab | TLS between VM1 and VM2 with a checked certificate, shown with `tcpdump` on VM2 | A20 | |

---

## Phase 3 · 2. Each Person's Own Order

### Ali Zafar Awan — VM1 security, Docker VM, submission

1. **A15** HTTPS on VM1 → merge at once → say "HTTPS is on" (G15 waits for it).
2. **A16** Login rate limit → merge.
3. **A17** `nmap` of both VMs, then UFW on VM1 → merge → say "before-scans are done" (G16 waits for it).
4. **A18** Docker VM and the `web` container → merge.
5. Help Zoha with **Z16** (the Docker VM is on your laptop).
6. *(Halfway check)*
7. **A19** Break and fix: inject for Zainab, fix Zoha's.
8. **A20** Final check.
9. **A21** Report part, join, PDF and ZIP → rehearsal → upload.

### Zainab Tariq — VM2 security, `api` container, Docker security tests

1. **G17** `api` container → merge → say "api image is in".
2. **G15** Cookie and trusted proxy on VM2 (after A15) → merge.
3. **G16** UFW on VM2 and the firewall table (after A17) → merge.
4. *(Halfway check)*
5. **G18** Security tests on Docker.
6. Follow Zoha's README parts as a test (Z18).
7. **G19** Break and fix: inject for Zoha, fix Ali's.
8. **G20** Report part + viva prep.

### Zoha Sohail — Compose, database container, Docker networking

1. **Z15** Evidence folders and `docker-compose.yml` → merge.
2. **Z16** Bring Docker up on the Docker VM and inspect it, on a call with Ali.
3. *(Halfway check)*
4. **Z17** Data survives, comparison table.
5. **Z18** README parts → merge.
6. **Z19** Break and fix: inject for Ali, fix Zainab's.
7. **Z20** Report part + viva prep.

---

## Phase 3 · 3. Who Is Waiting for Whom

| If this is late… | …these people are blocked |
|---|---|
| P3 Kickoff (I-19 to I-26) | Everyone |
| A15 HTTPS on VM1 | Ali (A16, A17), Zainab (G15) |
| A16 Rate limit | Ali (A18, same Nginx config), everyone's break and fix |
| A17 "Before" scans | Zainab (G16 must not enable UFW before them) |
| G17 `api` image | Zoha (Z16) |
| Z15 Compose file | Zoha (Z16) |
| A18 Docker VM + `web` | Zoha (Z16), then Zainab (G18) |
| G16 Firewall on VM2 | Zoha (Z18), and everyone's break and fix |
| Z16 Docker running | Zainab (G18), Zoha (Z17, Z18) |
| A19 / G19 / Z19 Break and fix | Ali (A20), Zainab (G20), Zoha (Z20) |
| A20 Final check | Ali (A21) and the bonus tasks |
| G20 / Z20 Report parts | Ali (the join in A21), then the rehearsal and the upload |
| The deployment host is off or full | Everyone. Keep the exported VMs on another disk |
| A finished task not merged to `main` | Everyone whose task needs it. Merge as soon as it works, then say "merged" in the chat. |

**Critical chain:** `A15 → A16 → A18 → Z16 → G18 → A20 → A21` (the firewall chain `A15 → A17 → G16 → A19/G19/Z19` runs beside it and joins at A20).

Check the critical chain together often. Most of it is on Ali's side, so if one of those tasks is late, help there first.
