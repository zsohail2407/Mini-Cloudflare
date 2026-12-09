# Viva prep: Ali (backend core and auth)

Not submitted. Short answers to say out loud, then the file/evidence to point at.

## Must-know (from A8 "done when")

**Q: 401 vs 403?**
401 = not authenticated: no cookie, bad signature, expired, or user deleted. "Log in first."
403 = authenticated but not allowed: a normal user on an admin route.
In code, `require_admin` depends on `current_user`, so no login always gives 401 before any role check.
Show: `06-jwt/T26-admin-200-403-401.txt` (200/403/401), `deps.py`.

**Q: Why a cookie and not localStorage / the response body?**
An `HttpOnly` cookie can't be read by JavaScript, so an XSS script can't steal the token. The browser sends it automatically.
Show: `T16-login-set-cookie.txt`. The body has only id/email/role, and the token is only in `set-cookie`.

**Q: Explain each cookie flag.**
- HttpOnly: no JS access.
- SameSite=strict: not sent on cross-site requests, which blocks CSRF.
- Max-Age=1800: 30 min, same as JWT `exp`.
- Path=/: sent to all routes. Logout deletes it with the same flags.
- Secure: off, because Phase 1 is plain HTTP. With it on, the cookie would never be sent over HTTP.

**Q: Is the JWT encrypted?**
No, it's **signed**. Header and claims are base64url, so anyone can decode them (`T29-jwt-decoded.txt`).
The signature is HMAC-SHA256(header.claims, JWT_SECRET). Change one claim and the signature no longer matches.
Show: `T29-jwt-tampered.txt`. Forged `role: admin` → 401, the real user token → 403.

**Q: What claims are in it and why?**
`sub` (user id as a string, the spec requires a string), `role`, `iat` (issued at), `exp` (expiry, +30 min). No email, no password, nothing secret.

**Q: What does HS256 mean? What's the downside?**
HMAC with SHA-256 and one shared secret signs and verifies. Every verifier could also mint tokens. RS256 uses a private key to sign and a public key to verify.

## Likely follow-ups

**Q: Why bcrypt and not SHA-256 for passwords?**
bcrypt is slow on purpose (cost factor) and salted (random salt inside the hash, so the same password gives a different hash each time). SHA-256 is fast, which makes brute force cheap. Stored hashes start with `$2b$` (`07-encryption/T28-password-hashes.txt`).

**Q: Why the 72-character password limit?**
bcrypt only uses the first 72 bytes. We reject longer ones so two passwords with the same first 72 bytes can't both work.

**Q: Hashing vs encryption?**
Hashing (bcrypt) is one-way and used for passwords: we only need to *check* them.
Encryption (Fernet) is reversible with the key and used for the site URL and secret: the API must *read* them back (Zainab's part).

**Q: Why the same message for "unknown email" and "wrong password"?**
So an attacker can't find out which emails are registered. We also run bcrypt on a dummy hash for unknown emails, so the response time is the same.

**Q: Logout: is the token really dead?**
No, it isn't. Logout only deletes the cookie in the browser. A copied token works until `exp` (≤30 min). This is a known weakness. The fix is a server-side deny-list or short tokens plus refresh.

**Q: Why 400 and not 422 for bad input?**
The course uses only 200/201/400/401/403/404/500. `main.py` catches FastAPI's `RequestValidationError` and returns 400 with `"Invalid input: <field>"`.

**Q: What if Postgres is down?**
`connect_timeout=3` in `db.py`. `/health` catches the error and says `database: false` with 200. Other routes hit the generic handler and return 500 "Internal server error", with no stack trace sent to the client.

**Q: How are secrets kept out of Git?**
`.env` is in `.gitignore` from the first commit, and `.env.example` has empty values. `config.py` stops the app if one is missing. T-30 proved that no `.env` was ever committed on any branch (`T30-secrets-and-seed.txt`).

**Q: Why `--host 0.0.0.0` for uvicorn but Postgres on `127.0.0.1`?**
`0.0.0.0` listens on all interfaces, so the phone on the Wi-Fi can reach the API. Postgres on loopback can only be reached from the same laptop, so 5432 is refused from outside (Zainab's T-11).

**Q: How is the admin created? Can a user make themselves admin?**
Only `scripts/seed_admin.py` creates one, from `.env`. Register always sets `role="user"`, and the role isn't in the request body. The seed is idempotent: run twice, still one admin.

**Q: The role is in the token. Can a demoted admin still get in?**
No. `require_admin` reads `user.role` from the database on every request, not the claim.

**Q: What is a FastAPI dependency?**
A function in `Depends(...)` that FastAPI runs before the route. `get_db` gives a session and closes it. `current_user` turns the cookie into a User or raises 401.

**Q: CSRF: how are you protected?**
`SameSite=strict` plus JSON-only bodies. FastAPI rejects a non-JSON content type, so a plain HTML form on another site can't send a valid request.

## Teammates' basics (one question will be on their part)

- **Zainab:** a site you don't own returns **404**, not 403, so nobody can learn that it exists. `origin_url`/`origin_secret` are Fernet ciphertext in the DB and decrypted in the API. The secret is shown masked (`****1234`). `/health` runs `SELECT 1` in try/except.
- **Zoha:** `server.py` bound to `127.0.0.1` can't be reached from the phone (refused). With `0.0.0.0` it can. `accept()` returns a new socket per client, and the listening socket keeps listening. LOCAL means the client IP is one of this machine's own addresses. `/whoami` uses the same rule. A TCP connection is the 4-tuple (client IP, client port, server IP, server port).
