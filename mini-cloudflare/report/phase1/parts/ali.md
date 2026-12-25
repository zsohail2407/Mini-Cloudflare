## Part 1: Backend core and authentication (Ali Zafar Awan, BSCS25042)

This part covers the backend setup, the REST format every route uses, the login flow, the JWT and the cookie that carries it, the final integration check on `main`, and the weaknesses we know about. Evidence paths are relative to `report/phase1/`.

### 1.1 Backend setup

| Layer | What we used (versions on the test laptop) |
|---|---|
| Language | Python 3.14.4 |
| Web framework | FastAPI 0.166.0 on uvicorn 0.56.0, port 8000 |
| Database access | SQLAlchemy 2.1.10 (ORM) + psycopg2-binary 2.9.13 → PostgreSQL 18.7 on `127.0.0.1:5432` |
| Validation | Pydantic 2.14.4 (+ `email-validator`) |
| Security | PyJWT 2.15.1 (HS256), bcrypt 5.1.0, cryptography 51.0.1 (Fernet), python-dotenv |

The backend lives in `backend/app/`. I wrote the core files and the auth routes. Zainab and Zoha plugged their routers into this core.

| File | Job |
|---|---|
| `config.py` | Reads `backend/.env` with python-dotenv. If `DATABASE_URL`, `JWT_SECRET` or `FERNET_KEY` is missing, too short or invalid, it **stops the app with a clear message** and never prints the value. |
| `db.py` | `create_engine(..., pool_pre_ping=True, connect_timeout=3)` and `get_db()`, which gives each request one session and always closes it. The 3-second timeout lets `/health` say `database: false` quickly. |
| `models.py` | Tables `users` (email, bcrypt `password_hash`, `role`) and `sites` (URL and secret stored as Fernet ciphertext in `*_enc` columns). |
| `security.py` | The six shared helpers: `hash_password`, `verify_password`, `create_token`, `decode_token`, `encrypt_text`, `decrypt_text`. |
| `deps.py` | `current_user` (cookie → JWT → user, else **401**) and `require_admin` (role check, else **403**). |
| `main.py` | Creates the app, creates missing tables at startup, adds the error handlers, and mounts every router under `/api/v1`. |
| `schemas_auth.py`, `routers/auth.py` | Register, login, logout, change password, `/auth/me`. |
| `scripts/seed_admin.py` | Creates the first admin from `ADMIN_EMAIL`/`ADMIN_PASSWORD`. Safe to run again. |

The server runs with `uvicorn app.main:app --host 0.0.0.0 --port 8000`. `0.0.0.0` means "accept connections on every network interface", so the phone on the same Wi-Fi can reach the API (needed for `/whoami` remote). The database is different: Postgres listens only on `127.0.0.1`, so only the backend on the same laptop can reach it.

**Secrets.** Every secret is in `backend/.env`, which is git-ignored from the first commit. Only `backend/.env.example` is committed, with empty values. Each member generated their own `JWT_SECRET` and `FERNET_KEY`.

### 1.2 REST format

All routes start with `/api/v1`. Every reply has one of two JSON shapes, so a client only ever checks `ok`:

```json
{ "ok": true,  "data": { "id": 7, "email": "user1@test.com", "role": "user" } }
{ "ok": false, "error": { "code": 401, "message": "Not logged in" } }
```

Three exception handlers in `main.py` make sure **every** error has the second shape:

| Handler | Catches | Result |
|---|---|---|
| `RequestValidationError` | A body that fails its Pydantic model (bad email, short password, missing field, broken JSON) | **400** `"Invalid input: <field>"`. FastAPI's default would be 422; we use only 200, 201, 400, 401, 403, 404, 500. |
| `HTTPException` | Anything a route raises on purpose (`"Email already registered"`, `"Admin only"`, ...) and unknown paths | Same code, our shape |
| `Exception` | Any crash | **500** `"Internal server error"`. The stack trace goes to the server log, never to the client. |

The methods follow REST meaning: `POST` creates something or performs an action (register, login), `GET` reads, `PATCH` changes part of a record and `DELETE` removes it. A successful create returns **201**.

**Auth endpoints (mine):**

| Method | Path | Needs login | Codes |
|---|---|---|---|
| POST | `/auth/register` | no | 201, 400 |
| POST | `/auth/login` | no | 200, 400, 401 |
| POST | `/auth/logout` | yes | 200, 401 |
| POST | `/auth/change-password` | yes | 200, 400, 401 |
| GET | `/auth/me` | yes | 200, 401 |

### 1.3 Authentication flow

The order of messages for a login, then an admin request:

1. Client → API: `POST /auth/login {email, password}`.
2. API → PostgreSQL: `SELECT` the user by email. The database returns the row with the bcrypt hash.
3. API: `bcrypt.checkpw` succeeds, so it signs a JWT with HS256.
4. API → Client: `200` + `Set-Cookie: token=<JWT>; HttpOnly; SameSite=strict`.
5. Client → API: `GET /admin/users`. The browser (or `curl -b`) sends the cookie automatically.
6. API, `current_user`: checks the signature and expiry, then loads the user. On any failure it returns **401**.
7. API, `require_admin`: if the role is not `admin`, it returns **403**.
8. API → Client: `200` with the user list.

Each step in detail:

1. **Register.** Pydantic checks the email format and that the password is 8–72 characters (bcrypt only uses the first 72 bytes). The email is lower-cased. The password is stored only as a **bcrypt hash** (salted, one-way, starts with `$2b$`). The role is **always** `user`. A user cannot make themselves admin, because only `seed_admin.py` creates admins. A duplicate email returns 400.
2. **Login.** We look up the email and check the password with `bcrypt.checkpw`. An unknown email and a wrong password both return the **same** 401 `"Wrong email or password"`, so an attacker cannot learn which emails exist. For an unknown email we also check the password against a dummy hash, so both cases take the same time. On success we sign a JWT and send it **only** in a cookie, never in the JSON body.
3. **Every protected request.** `current_user` reads cookie `token`, checks the signature and expiry, and loads the user from the database. Any failure (no cookie, bad signature, expired, user deleted) gives **401 "Not logged in"**. `require_admin` runs **after** `current_user` and returns **403 "Admin only"** if the role is not `admin`. It reads the role from the database, not from the token, so a demoted admin loses access at once.
4. **Change password.** Needs a login and the correct old password (wrong one returns 400). It saves a new bcrypt hash.
5. **Logout.** Needs a login. It tells the browser to delete the cookie (`Max-Age=0`).

**401 vs 403.** 401 means "we don't know who you are" (log in). 403 means "we know who you are, and you are not allowed". Because `require_admin` depends on `current_user`, a request with no login always gets 401, never 403.

**Evidence:**

- `evidence/06-jwt/T16-login-set-cookie.txt`: `curl -v` login, showing the `Set-Cookie` header and that the body holds only id, email and role.
- `evidence/06-jwt/T17-auth-me.txt`: `/auth/me` with the cookie (200), then without it (401).
- `evidence/06-jwt/T19-logout.txt`: logout returns 200 and `Max-Age=0`; `/auth/me` afterwards returns 401.
- `evidence/07-encryption/T28-password-hashes.txt` (captured by Zainab): every stored password is a `$2b$` bcrypt hash.

### 1.4 JWT: signed, not encrypted

A JWT has three base64url parts: `header.claims.signature`. Our token from T-16, decoded **without** the secret:

```
header: {"alg": "HS256", "typ": "JWT"}
claims: {"sub": "7", "role": "user", "iat": 1796794141, "exp": 1796795941}
exp - iat = 1800 seconds (30 minutes)
```

- **Anyone can read it.** The header and claims are only base64, not encrypted. That is why we put no secrets in it, only the user id (`sub`), the `role`, the issue time (`iat`) and the expiry (`exp`).
- **Only the server can make it.** The signature is HMAC-SHA256 over `header.claims`, keyed with `JWT_SECRET`. Changing a single character of the claims makes the signature wrong.
- `decode_token` accepts only `HS256` and requires all four claims. That blocks the `"alg": "none"` trick and tokens with missing fields.

**Tamper test.** We logged in as a normal user, changed `"role": "user"` to `"role": "admin"` in the claims, and kept the old signature. The real token gets **403** on `/admin/users`. The forged one gets **401**, because the signature check fails before the role is ever read.

| Token | `/admin/users` |
|---|---|
| Real, role `user` | 403 Admin only |
| Forged, role changed to `admin` | 401 Not logged in |
| Checked offline with a wrong secret | `InvalidSignatureError` |

**Evidence:**

- `evidence/06-jwt/T29-jwt-decoded.txt`: the header and claims decoded, a 30-minute lifetime, and a wrong secret rejected.
- `evidence/06-jwt/T29-jwt-tampered.txt`: the forged admin token rejected with 401.

### 1.5 Cookie flags

The `Set-Cookie` header captured in T-16:

```
set-cookie: token=eyJhbGciOi...; HttpOnly; Max-Age=1800; Path=/; SameSite=strict
```

| Flag | What it does | Why we set it |
|---|---|---|
| `HttpOnly` | JavaScript on the page cannot read the cookie | If an attacker injects a script (XSS), the script still cannot steal the token. This is why we do **not** use `localStorage`. |
| `SameSite=strict` | The browser sends the cookie only on requests that start from our own site | Stops other websites from making requests with the user's login (CSRF). Our API also accepts only JSON bodies, which plain HTML forms cannot send. |
| `Max-Age=1800` | The browser deletes the cookie after 30 minutes | Same lifetime as the JWT `exp`. |
| `Path=/` | The cookie is sent to every path | Logout deletes it with the same flags; otherwise the browser would keep the old one. |
| `Secure` (off) | The cookie is sent only over HTTPS | Phase 1 runs on plain HTTP, so `COOKIE_SECURE=false`. It turns on with HTTPS in Phase 3. |

### 1.6 Integration check on `main` (A7)

When all three branches were merged, I ran the final checks on `main` (commit `2ec62ab`):

| Test | What we did | Result |
|---|---|---|
| T-26 Admin route | `GET /admin/users` as admin, as a normal user, with no cookie | **200** (list has id, email, role, created_at, and no hash), **403**, **401**. `/admin/sites` gives the same 200/403/401. |
| T-30 Secrets and seed | `git ls-files \| grep "\.env$"`; `git grep "JWT_SECRET=\|FERNET_KEY="`; `git log --all -- "*.env"`; seed run twice | No `.env` tracked or ever committed on any branch. The secret names appear only with empty values in `.env.example` and the SRS. Running the seed twice leaves exactly **one** admin. |
| T-32 Commits from all | `git shortlog -sn main` | All three members have commits (Ali 15, Zainab 10, Zoha 7 under her GitHub name `zsohail2407`). Every change reached `main` by merging the author's own branch. |

**Evidence:**

- `evidence/06-jwt/T26-admin-200-403-401.txt`
- `evidence/06-jwt/T30-secrets-and-seed.txt`
- `evidence/06-jwt/T32-git-shortlog.txt`

### 1.7 Known weaknesses

We know about these weaknesses and accepted them for Phase 1:

1. **No token revocation.** Logout only deletes the cookie in the browser. If someone copied the token before that, it keeps working until `exp` (at most 30 minutes). A fix is a server-side block-list of token ids, or short tokens plus refresh tokens.
2. **Plain HTTP.** `Secure` is off, so on a shared Wi-Fi someone sniffing traffic could read the cookie and the password at login. Phase 3 adds HTTPS and turns `Secure` on.
3. **No login rate limit.** Nothing stops an attacker from trying many passwords. bcrypt slows each guess, but a limiter (Nginx 429, Phase 3) or a lockout is still needed.
4. **One shared secret (HS256).** The same `JWT_SECRET` signs and checks tokens. That is fine for one backend, but if several services had to check tokens, each would hold a secret that can also *create* tokens. RS256 (private key signs, public key checks) would fix that.
5. **The role inside the token can be out of date.** `require_admin` reads the role from the database, so access is correct. But the `role` claim a client sees can be stale for up to 30 minutes after a change.
6. **Each laptop has its own keys and database.** Data encrypted on one member's laptop cannot be read on another's. That is expected, but there is no shared deployment yet.
