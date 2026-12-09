# Mini Cloudflare (Phase 1)

Group 23: Ali Zafar Awan, Zainab Tariq, Zoha Sohail
A FastAPI backend with PostgreSQL, plus a small socket program that says if a client is LOCAL or REMOTE.

## Prereqs
Python 3.12+, PostgreSQL 16+, Git, curl, and bash (Git Bash on Windows).

## 1. Database

In psql:

```sql
CREATE USER minicf WITH PASSWORD 'your-password';
CREATE DATABASE minicf OWNER minicf;
```

Postgres should only listen on localhost (`SHOW listen_addresses;` should say `localhost`).

## 2. Setup

```bash
cd mini-cloudflare/backend
python -m venv venv
source venv/bin/activate # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
```

Fill in `.env` (instructions are inside the file). Don't commit it.

## 3. Run the backend
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
python ../scripts/seed_admin.py   # creates the admin once
```

Open http://127.0.0.1:8000/docs

## 4. Smoke test

From `mini-cloudflare/`, with the backend running:


```bash
bash scripts/smoke.sh
```

## 5. Sockets

```bash
python sockets/server.py 0.0.0.0 # or 127.0.0.1
python sockets/client.py <server IP> --msg hi
```

If another device can't connect, allow ports 9000 and 8000 in the firewall.
