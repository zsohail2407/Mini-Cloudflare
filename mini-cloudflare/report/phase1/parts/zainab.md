# Zainab: database, encryption, sites and status codes

all the evidence paths below are inside `report/phase1/evidence/`.

## 1. How the backend talks to the database
Postgres on my laptop only listens on `127.0.0.1:5432`, so nothing outside this machine can connect to it. `config.py` grabs `DATABASE_URL` from `.env` using `python-dotenv`, which keeps the DB password out of the code and Git history.

in `db.py` I set up one SQLAlchemy engine with `pool_pre_ping=True` and `connect_timeout=3`. Pre-ping tests a connection before reusing it (handy if Postgres restarts while the app is running), and the 3-second timeout stops requests from hanging if the DB goes down.

`GET /api/v1/health` runs `SELECT 1` inside a try/except. It always returns 200 and just sets `"database"` to `true` or `false`. Doing it that way keeps the health check from crashing with a 500 when Postgres is stopped, and with the 3-second timeout it replies fast.

What I tested:
- **T-08:** Postgres running -> `/health` gave `"database": true` (`04-database-link/T08-health-true.txt`).
- **T-09:** Stopped the Postgres service, hit `/health` again and got `"database": false` (still 200), then started it back up and it went back to `true` (`04-database-link/T09-health-false-after-stop.txt`).
- **T-10:** `netstat -ano | findstr :5432` showed Postgres listening on `127.0.0.1:5432` and the backend connected on `127.0.0.1` at both ends (`02-connections/T10-backend-db-connection.txt`).
- **T-11:** Ran `nc -vz 192.168.1.23 5432` from my phone on the same Wi-Fi and it failed (`04-database-link/T11-5432-from-phone.png`).

on T-11, my phone printed "connection timed out" and one "software caused connection abort" instead of a clear "refused". That happened cus Postgres is bound to localhost and Windows Firewall also drops packets on 5432, so the phone just gets silence instead of a refusal packet.

## 2. Hashing and encryption
Passwords get hashed with bcrypt and saved in `users.password_hash`. Every hash starts with `$2b$` and is 60 characters long. Since it's salted and one-way, the backend can verify passwords on login without ever storing or recovering the original text.

For sites, the origin URL and origin secret are encrypted with Fernet using `FERNET_KEY` from `.env`, then stored in `sites.origin_url_enc` and `sites.origin_secret_enc`. Fernet adds a random IV every time, so encrypting the exact same text twice produces completely different ciphertext.

Encryption runs when a site is created, and decryption only happens right before building the API response. If `FERNET_KEY` is wrong, Fernet raises `InvalidToken`. I catch that and return `(cannot decrypt)` so the API doesn't crash with a 500. The full secret also never gets sent back; `mask_secret` replaces everything except the last 4 characters with `****`.

Evidence:
- **T-20** (`07-encryption/T20-encrypted-row-vs-api.txt`): checking the row in `psql` shows raw `gAAAA...` text, while `GET /api/v1/sites` shows the real URL (`http://127.0.0.1:5001`) and masked secret (`****1234`).
- **T-28** (`07-encryption/T28-password-hashes.txt`): all three test users in the table have `$2b$12$...` hashes, no plain passwords stored.

## 3. Sites CRUD
everything here is under `/api/v1`:

- `POST /sites`: creates a site for whoever is logged in (201).
- `GET /sites`: lists my sites (200). `GET /records` does the exact same thing since it uses the same handler. Admins can pass `?all=true` to see everyone's sites, while normal users get 403.
- `GET /sites/{id}`: gets one site.
- `PATCH /sites/{id}`: only updates `name` and `settings`. I blocked changes to `slug` and `secret`.
- `DELETE /sites/{id}`: deletes a site.

if a site doesn't exist, or if it belongs to someone else, the endpoint returns the exact same `404 Site not found`. Giving a 403 for another user's site would let someone tell which site IDs exist. Admins can view and edit any site.

trying to create a duplicate slug returns 400. I also catch `IntegrityError` and roll back the session so two requests sending the same slug at the exact same moment don't break anything.

## 4. Status codes
each file in `05-status-codes/` has the `curl -v` command I ran along with the full request and response:

| Code | What I did | File |
| --- | --- | --- |
| 200 | user lists own sites | `200-get-sites.txt` |
| 201 | user creates a site | `201-create-site.txt` |
| 400 | slug `AB` is invalid | `400-bad-slug.txt` |
| 401 | request with no login cookie | `401-no-cookie.txt` |
| 403 | normal user calls `/admin/users` | `403-admin-as-user.txt` |
| 404 | site id `999999` | `404-site-not-found.txt` |

`backend-log.png` is a screenshot of the uvicorn log showing all six requests.

so basicallly, 401 means you aren't logged in (i.e. no valid session cookie), and 403 means you are logged in but aren't allowed to hit that route.

## 5. Q5: Why should the database accept connections only from 127.0.0.1?
Only the backend talks to Postgres, and both run on the same machine, so no other computer has any reason to connect to port 5432. If Postgres listened on the local network, anyone on the same Wi-Fi could try guessing the password or exploiting a Postgres bug. Binding it to `127.0.0.1` stops other devices from even starting a connection. Firewall rules help too, sure, but not listening on external interfaces at all is way safer.

keeping port 5432 local also forces everything to go through the API, where login, roles, ownership, and input checks actually run. A direct DB connection skips all of that. Since the tables hold user password hashes and encrypted site secrets, keeping the database off the network protects them even if a password ever leaked. T-10 shows Postgres bound to `127.0.0.1`, and T-11 shows my phone couldn't reach 5432 over Wi-Fi.