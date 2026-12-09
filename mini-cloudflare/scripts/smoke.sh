#!/usr/bin/env bash
# Smoke test: 14 API checks, PASS/FAIL per line, non-zero exit if any fail. Owner: Zoha (Z5).
#
# Run from mini-cloudflare/ with the backend already running:
#     bash scripts/smoke.sh
#     BASE=http://192.168.1.5:8000/api/v1 bash scripts/smoke.sh     # another address
#
# A random email and slug are used each run, so it can run twice in a row (NFR-REL-04).
# Needs: bash and curl (Git Bash or WSL on Windows).

BASE="${BASE:-http://127.0.0.1:8000/api/v1}"
JAR="$(mktemp)"
trap 'rm -f "$JAR"' EXIT

EMAIL="smoke${RANDOM}${RANDOM}@test.com"
PASSWORD="smoke-pass-123"
SLUG="smoke-${RANDOM}${RANDOM}"

PASS=0
FAIL=0
N=0

# status METHOD PATH [json body] [extra curl args...] -> prints the HTTP status code
# The response body is saved in $BODY.
BODY=""
call() {
  local method="$1" path="$2" data="${3:-}"
  shift 3 2>/dev/null || shift $#
  local args=(-s -m 10 -X "$method" -w $'\n%{http_code}' "$BASE$path")
  [ -n "$data" ] && args+=(-H "Content-Type: application/json" -d "$data")
  local out
  out="$(curl "${args[@]}" "$@" 2>/dev/null)"
  STATUS="${out##*$'\n'}"
  BODY="${out%$'\n'*}"
}

# check "description" EXPECTED_STATUS
check() {
  N=$((N + 1))
  if [ "$STATUS" = "$2" ]; then
    PASS=$((PASS + 1)); printf 'PASS  %2d  %-46s (got %s)\n' "$N" "$1" "$STATUS"
  else
    FAIL=$((FAIL + 1)); printf 'FAIL  %2d  %-46s (expected %s, got %s)\n' "$N" "$1" "$2" "${STATUS:-no reply}"
  fi
}

echo "Smoke test against $BASE"
echo "----------------------------------------------------------------"

call GET /health "";                                                                  check "GET /health"                      200
call POST /auth/register "{\"email\":\"$EMAIL\",\"password\":\"$PASSWORD\"}";         check "register new user"                201
call POST /auth/register '{"email":"not-an-email","password":"secret123"}';           check "register bad email -> 400 (not 422)" 400
call GET /auth/me "";                                                                 check "/auth/me without cookie"          401
call POST /auth/login "{\"email\":\"$EMAIL\",\"password\":\"$PASSWORD\"}" -c "$JAR";  check "login (sets cookie)"               200
call GET /auth/me "" -b "$JAR";                                                       check "/auth/me with cookie"             200
call POST /sites "{\"name\":\"Smoke Site\",\"slug\":\"$SLUG\",\"origin_url\":\"http://127.0.0.1:5001\",\"origin_secret\":\"s3cret-value-1234\"}" -b "$JAR"
check "POST /sites" 201
SITE_ID="$(printf '%s' "$BODY" | sed -n 's/.*"id": *\([0-9][0-9]*\).*/\1/p' | head -n 1)"
call GET /sites "" -b "$JAR";                                                         check "GET /sites (own list)"            200
call GET "/sites/${SITE_ID:-0}" "" -b "$JAR";                                         check "GET /sites/{id}"                  200
call GET /sites/999999 "" -b "$JAR";                                                  check "GET /sites/999999 -> 404"         404
call GET /admin/users "" -b "$JAR";                                                   check "/admin/users as normal user"      403
call GET /admin/users "";                                                             check "/admin/users without cookie"      401
call POST /auth/logout "" -b "$JAR" -c "$JAR";                                        check "logout"                           200
call GET /auth/me "" -b "$JAR";                                                       check "/auth/me after logout"            401

echo "----------------------------------------------------------------"
echo "Result: $PASS passed, $FAIL failed (of $N)"
[ "$FAIL" -eq 0 ] && [ "$N" -eq 14 ]
