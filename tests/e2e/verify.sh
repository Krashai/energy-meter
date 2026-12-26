#!/bin/bash
# Build from scratch, run and check the whole application on test data.
#   tests/e2e/verify.sh          everything, then remove the stack
#   KEEP=1 tests/e2e/verify.sh   leave the stack running for manual checks
#   tests/e2e/verify.sh down     remove a stack left by KEEP=1
# VERIFY_COMPOSE_EXTRA may name one more compose file (e.g. proxy settings for the build).
set -uo pipefail
cd "$(dirname "$0")/../.."

compose=(docker compose -p energy-verify --env-file tests/e2e/verify.env
         -f docker-compose.yml -f tests/e2e/docker-compose.verify.yml)
[ -n "${VERIFY_COMPOSE_EXTRA:-}" ] && compose+=(-f "$VERIFY_COMPOSE_EXTRA")
down() { "${compose[@]}" down -v --remove-orphans >/dev/null 2>&1; }
[ "${1:-}" = down ] && { down; exit; }

failed=0
step() {  # step "name" command...
    local name=$1; shift
    echo "── $name"
    if "$@"; then echo "PASS  $name"; else echo "FAIL  $name"; failed=1; fi
}

backend_tests() {
    [ -d .venv-verify ] || python3 -m venv .venv-verify || return 1
    .venv-verify/bin/pip install -q --disable-pip-version-check \
        -r requirements.txt pytest pytest-asyncio httpx || return 1
    DATABASE_HOST=127.0.0.1 DATABASE_PORT=15432 DATABASE_USER=energy \
        DATABASE_PASSWORD=verify_only .venv-verify/bin/python -m pytest -q -p no:cacheprovider
}
frontend_tests() { (cd frontend && npm ci --no-audit --no-fund --silent && npm test); }

down  # always start from an empty database
trap '[ -n "${KEEP:-}" ] || down' EXIT
echo "── build and start"
"${compose[@]}" up -d --build --wait --wait-timeout 180 || {
    echo "FAIL  build and start"; "${compose[@]}" ps -a; "${compose[@]}" logs --tail 30; exit 1; }
echo "PASS  build and start"
step "backend tests" backend_tests
step "frontend tests" frontend_tests
step "end-to-end" python3 tests/e2e/smoke.py
[ $failed = 0 ] && echo "RESULT: PASS" || echo "RESULT: FAIL"
exit $failed
