#!/bin/bash
set -euo pipefail

# Always run from the project root (directory where this script lives)
cd "$(dirname "$0")"

# ─── Colors ───────────────────────────────────────────────────────────────────
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

info()    { echo -e "${BLUE}[INFO]${NC}  $*"; }
success() { echo -e "${GREEN}[OK]${NC}    $*"; }
warn()    { echo -e "${YELLOW}[WARN]${NC}  $*"; }
die()     { echo -e "${RED}[ERROR]${NC} $*" >&2; exit 1; }

# ─── Load .env first so config below picks up overrides ───────────────────────
# Uses a line-by-line parser instead of `source` to safely handle values
# containing shell special characters (e.g. < > & in email addresses).
if [ -f .env ]; then
    while IFS= read -r line || [[ -n "$line" ]]; do
        [[ "$line" =~ ^[[:space:]]*(#|$) ]] && continue
        if [[ "$line" =~ ^([A-Za-z_][A-Za-z0-9_]*)=(.*)$ ]]; then
            key="${BASH_REMATCH[1]}"
            value="${BASH_REMATCH[2]}"
            value="${value#\"}" ; value="${value%\"}"
            value="${value#\'}" ; value="${value%\'}"
            export "$key=$value"
        fi
    done < .env
fi

# ─── Config (resolved after .env is loaded) ───────────────────────────────────
CONTAINER_DB="energy_timescaledb"
DB_USER="${DATABASE_USER:-energy}"
DB_NAME="${DATABASE_NAME:-energy_monitor}"
BACKUP_DIR="backups"
BACKUP_KEEP=5
MIGRATIONS_DIR="db/migrations"

# ─── Step 1: Backup ───────────────────────────────────────────────────────────
step_backup() {
    info "Step 1/4 — Creating database backup..."

    if ! docker ps --format '{{.Names}}' | grep -q "^${CONTAINER_DB}$"; then
        warn "Database container not running — skipping backup (fresh install assumed)."
        return 0
    fi

    mkdir -p "$BACKUP_DIR"
    local timestamp
    timestamp=$(date +"%Y%m%d_%H%M%S")
    local filepath="${BACKUP_DIR}/backup_${timestamp}.sql"

    docker exec "$CONTAINER_DB" pg_dump -U "$DB_USER" "$DB_NAME" > "$filepath" \
        || { rm -f "$filepath"; die "Backup failed. Aborting — your data is safe, nothing was changed."; }

    local size
    size=$(du -sh "$filepath" | cut -f1)
    success "Backup saved: ${filepath} (${size})"

    # Rotation — keep only the last N backups
    local to_delete
    to_delete=$(find "$BACKUP_DIR" -name "backup_*.sql" -type f | sort -r | tail -n +"$((BACKUP_KEEP + 1))")
    if [ -n "$to_delete" ]; then
        echo "$to_delete" | xargs rm -f
        success "Old backups removed (keeping last ${BACKUP_KEEP})"
    fi
}

# ─── Step 2: Pull ─────────────────────────────────────────────────────────────
step_pull() {
    info "Step 2/4 — Pulling latest changes from GitHub..."
    git pull || die "git pull failed. Check your connection and try again."
    success "Code updated."
}

# ─── Step 3: Rebuild ──────────────────────────────────────────────────────────
step_rebuild() {
    info "Step 3/4 — Rebuilding containers (this may take a few minutes)..."
    docker compose up -d --build || die "Docker build failed. Your data is safe — backup was already created."
    success "Containers rebuilt and running."
}

# ─── Step 4: Migrations ───────────────────────────────────────────────────────
step_migrations() {
    info "Step 4/4 — Applying database migrations..."

    # Wait for DB to accept connections (max 60s)
    info "Waiting for database to be ready..."
    local retries=30
    until docker exec "$CONTAINER_DB" pg_isready -U "$DB_USER" -d "$DB_NAME" -q 2>/dev/null; do
        retries=$((retries - 1))
        [ "$retries" -eq 0 ] && die "Database did not become ready within 60 seconds."
        sleep 2
    done

    # Ensure migration tracking table exists
    docker exec "$CONTAINER_DB" psql -U "$DB_USER" -d "$DB_NAME" -q -c "
        CREATE TABLE IF NOT EXISTS schema_migrations (
            id          SERIAL      PRIMARY KEY,
            filename    TEXT        UNIQUE NOT NULL,
            applied_at  TIMESTAMPTZ DEFAULT NOW()
        );
    " || die "Could not create schema_migrations table."

    # Apply pending migrations in numeric order
    local applied=0

    if [ -d "$MIGRATIONS_DIR" ]; then
        while IFS= read -r migration_file; do
            [ -z "$migration_file" ] && continue
            local filename
            filename=$(basename "$migration_file")

            local already_applied
            already_applied=$(docker exec "$CONTAINER_DB" psql -U "$DB_USER" -d "$DB_NAME" -tAq -c \
                "SELECT COUNT(*) FROM schema_migrations WHERE filename = '${filename}';")

            if [ "$already_applied" -eq 0 ]; then
                info "Applying: ${filename}"
                docker exec -i "$CONTAINER_DB" psql -U "$DB_USER" -d "$DB_NAME" -q \
                    -v ON_ERROR_STOP=1 --single-transaction \
                    < "$migration_file" \
                    || die "Migration failed: ${filename} — check SQL syntax and try again."

                docker exec "$CONTAINER_DB" psql -U "$DB_USER" -d "$DB_NAME" -q -c \
                    "INSERT INTO schema_migrations (filename) VALUES ('${filename}');"

                success "Applied: ${filename}"
                applied=$((applied + 1))
            fi
        done < <(find "$MIGRATIONS_DIR" -name "*.sql" -type f 2>/dev/null | sort)
    fi

    if [ "$applied" -eq 0 ]; then
        success "No new migrations — database schema is up to date."
    else
        success "${applied} migration(s) applied."
    fi
}

# ─── Main ─────────────────────────────────────────────────────────────────────
echo ""
echo -e "${BLUE}╔═══════════════════════════════════════╗${NC}"
echo -e "${BLUE}║     EnergyGuard — System Update       ║${NC}"
echo -e "${BLUE}╚═══════════════════════════════════════╝${NC}"
echo ""

step_backup
step_pull
step_rebuild
step_migrations

echo ""
echo -e "${GREEN}╔═══════════════════════════════════════╗${NC}"
echo -e "${GREEN}║   Update complete!                    ║${NC}"
echo -e "${GREEN}║   Dashboard: http://localhost:5173    ║${NC}"
echo -e "${GREEN}╚═══════════════════════════════════════╝${NC}"
echo ""
