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
warn()    { echo -e "${YELLOW}[UWAGA]${NC} $*"; }
die()     { echo -e "${RED}[BŁĄD]${NC}  $*" >&2; exit 1; }

# ─── .env ─────────────────────────────────────────────────────────────────────
# Uses a line-by-line parser instead of `source` to safely handle values
# containing shell special characters (e.g. < > & in email addresses).
load_env() {
    [ -f .env ] || return 0
    local line key value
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
}

# Replace or add one variable. Single quotes keep $ and # literal for docker compose.
save_env() {
    local key=$1 value=$2 others
    if [ ! -f .env ]; then (umask 077; : > .env); fi
    others=$(grep -v "^${key}=" .env || true)
    printf '%s\n' "${others:+$others$'\n'}${key}='${value}'" > .env
    export "$key=$value"
}

load_env

# ─── Config (resolved after .env is loaded) ───────────────────────────────────
CONTAINER_DB="energy_timescaledb"
DB_USER="${DATABASE_USER:-energy}"
DB_NAME="${DATABASE_NAME:-energy_monitor}"
BACKUP_DIR="backups"
BACKUP_KEEP=5
MIGRATIONS_DIR="db/migrations"

# ─── Helpers ──────────────────────────────────────────────────────────────────
interactive() { [ -t 0 ]; }

db_running() { docker ps --format '{{.Names}}' | grep -x "$CONTAINER_DB" >/dev/null; }

db_volumes() { docker volume ls -q --filter label=com.docker.compose.volume=timescale_data "$@"; }

db_query() { docker exec "$CONTAINER_DB" psql -U "$DB_USER" -d "$DB_NAME" -tAq -v ON_ERROR_STOP=1 -c "$1"; }

wait_for_db() {
    local retries=30
    # Over TCP: while an empty database is being created, only the socket answers
    until docker exec "$CONTAINER_DB" pg_isready -h 127.0.0.1 -U "$DB_USER" -d "$DB_NAME" -q 2>/dev/null; do
        retries=$((retries - 1))
        [ "$retries" -gt 0 ] || return 1
        sleep 2
    done
}

random_password() { head -c 24 /dev/urandom | od -An -tx1 | tr -d ' \n'; }

# Ask for a value without showing it; the answer is in $REPLY, empty after a bare Enter.
ask_secret() {
    while true; do
        read -rsp "  $1: " REPLY || die "Przerwano. Dane są bezpieczne."
        echo ""
        [[ "$REPLY" == *"'"* ]] || return 0
        warn "Hasło nie może zawierać apostrofu ('). Podaj inne."
    done
}

# The database checks no password on its own loopback address, so connect through the other one.
db_password_works() {
    PGPASSWORD="$1" docker exec -e PGPASSWORD "$CONTAINER_DB" sh -c \
        'psql -w -h "$(hostname -i | cut -d" " -f1)" -U "$1" -d "$2" -tAc "SELECT 1"' _ "$DB_USER" "$DB_NAME" \
        >/dev/null 2>&1
}

# Print the password the database has now: the one its container was created with, or the
# default used before passwords became required.
find_db_password() {
    local candidate
    for candidate in "$(docker inspect -f '{{range .Config.Env}}{{println .}}{{end}}' "$CONTAINER_DB" 2>/dev/null \
                        | sed -n 's/^POSTGRES_PASSWORD=//p')" energy_secret; do
        [[ -n "$candidate" && "$candidate" != *"'"* ]] && db_password_works "$candidate" || continue
        echo "$candidate"
        return 0
    done
    return 1
}

# ─── Missing settings ─────────────────────────────────────────────────────────
# Required variables are the ones docker-compose.yml marks as ${NAME:?...}
missing_settings() {
    local key
    [ -f docker-compose.yml ] || return 0
    for key in $(grep -oE '\$\{[A-Z_]+:\?' docker-compose.yml | tr -d '${:?' | sort -u); do
        [ -n "${!key:-}" ] || echo "$key"
    done
}

check_settings() {
    local missing key current
    missing=$(missing_settings)

    # An existing installation already knows its database password
    if grep -qx DATABASE_PASSWORD <<< "$missing" && db_running; then
        if current=$(find_db_password); then
            save_env DATABASE_PASSWORD "$current"
            success "Obecne hasło bazy zapisane w .env (DATABASE_PASSWORD)."
            missing=$(missing_settings)
        fi
    fi

    if [ -n "$missing" ] && ! interactive; then
        die "W pliku .env brakuje: $(echo $missing). Uzupełnij je (opis w README) albo uruchom ./update.sh w terminalu, a skrypt o nie zapyta. Dane są bezpieczne."
    fi

    if [ -n "$missing" ]; then
        info "W pliku .env brakuje kilku ustawień. Wpisywanego hasła nie widać na ekranie."
        for key in $missing; do
            case "$key" in
                DATABASE_PASSWORD)
                    if [ -n "$(db_volumes)" ]; then
                        ask_secret "Obecne hasło bazy danych"
                        [ -n "$REPLY" ] || die "Bez obecnego hasła bazy nie można kontynuować. Dane są bezpieczne."
                    else
                        ask_secret "Hasło bazy danych (Enter = wylosuj, tylko dla nowej instalacji)"
                    fi ;;
                GRAFANA_PASSWORD)
                    ask_secret "Hasło administratora Grafany; jeśli Grafana już działała, jej hasło się nie zmieni (Enter = wylosuj)" ;;
                GRAFANA_DB_PASSWORD)
                    REPLY="" ;;  # used only between Grafana and the database, nobody types it
                *)
                    ask_secret "$key (opis w README)"
                    [ -n "$REPLY" ] || die "Brak wartości ${key}. Dane są bezpieczne." ;;
            esac
            save_env "$key" "${REPLY:-$(random_password)}"
            success "Zapisano ${key} w .env."
        done
    fi

    interactive || return 0

    if [ -z "${AUTH_SECRET_KEY:-}" ]; then
        save_env AUTH_SECRET_KEY "$(random_password)"
        success "Zapisano AUTH_SECRET_KEY w .env. Po aktualizacji zaloguj się ponownie; kolejne restarty już nie wylogują."
    fi

    if [ -z "${GRAFANA_BIND:-}" ]; then
        read -rp "  Czy otwierasz Grafanę z innego komputera niż ten? [t/N]: " REPLY || REPLY=""
        case "$REPLY" in
            [tTyY]*) save_env GRAFANA_BIND 0.0.0.0 ;;
            *)       save_env GRAFANA_BIND 127.0.0.1 ;;
        esac
        success "Zapisano GRAFANA_BIND w .env."
    fi
}

# With a wrong password the application would start and record nothing
check_db_password() {
    db_running || return 0
    local current
    until db_password_works "$DATABASE_PASSWORD"; do
        warn "Hasło bazy w .env (DATABASE_PASSWORD) nie pasuje do bazy."
        interactive || die "Wpisz w .env jako DATABASE_PASSWORD hasło, które baza ma teraz, i uruchom ./update.sh ponownie. Dane są bezpieczne."
        if current=$(find_db_password); then
            read -rp "  Znam działające hasło z obecnej instalacji. Wpisać je do .env? [T/n]: " REPLY || REPLY=n
            [[ "$REPLY" == [nN]* ]] || { save_env DATABASE_PASSWORD "$current"; continue; }
        fi
        ask_secret "Obecne hasło bazy danych (Enter = przerwij)"
        [ -n "$REPLY" ] || die "Przerwano. Dane są bezpieczne."
        save_env DATABASE_PASSWORD "$REPLY"
    done
}

# ─── Step 1: Backup ───────────────────────────────────────────────────────────
# Succeeds with a running database, or returns 1 when there is no database yet.
ensure_db() {
    if ! db_running && [ -n "$(docker ps -aq --filter "name=^${CONTAINER_DB}$")" ]; then
        info "Baza jest zatrzymana. Uruchamiam ją, żeby zrobić kopię..."
        docker start "$CONTAINER_DB" >/dev/null \
            || die "Nie udało się uruchomić bazy, więc nie ma jak zrobić kopii. Nic nie zostało zmienione."
    elif ! db_running; then
        local volumes project
        volumes=$(db_volumes)
        [ -n "$volumes" ] || return 1

        check_settings  # compose does not start without them
        project=$(docker compose config | sed -n 's/^name: //p')
        [ -n "$(db_volumes --filter "label=com.docker.compose.project=${project}")" ] \
            || die "Na tym komputerze jest baza EnergyMeter założona z innego katalogu ($(echo $volumes)). Tutaj powstałaby nowa, pusta. Uruchom ./update.sh w dotychczasowym katalogu aplikacji."

        info "Baza jest zatrzymana. Uruchamiam ją, żeby zrobić kopię..."
        docker compose up -d timescaledb \
            || die "Nie udało się uruchomić bazy, więc nie ma jak zrobić kopii. Nic nie zostało zmienione."
    fi
    wait_for_db || die "Baza nie odpowiada, więc nie ma jak zrobić kopii. Nic nie zostało zmienione."
}

step_backup() {
    info "Krok 1/5: kopia zapasowa bazy..."

    if ! ensure_db; then
        warn "Nie ma jeszcze bazy danych (nowa instalacja), więc nie ma czego kopiować."
        return 0
    fi

    mkdir -p "$BACKUP_DIR"
    local needed free filepath partial
    needed=$(db_query "SELECT pg_database_size(current_database()) / 1024") \
        || die "Nie udało się odczytać bazy. Nic nie zostało zmienione."
    free=$(df -Pk "$BACKUP_DIR" | awk 'NR == 2 { print $4 }')
    [ "$free" -gt "$needed" ] \
        || die "Za mało miejsca na kopię: wolne $((free / 1024)) MB, potrzeba do $((needed / 1024)) MB. Zwolnij miejsce i spróbuj ponownie. Nic nie zostało zmienione."

    # Counted before the dump, so the backup holds at least this much
    export UPDATE_METERS UPDATE_MEASUREMENTS UPDATE_BACKUP
    UPDATE_METERS=$(db_query "SELECT count(*) FROM meters_config") \
        && UPDATE_MEASUREMENTS=$(db_query "SELECT count(*) FROM measurements") \
        || die "Nie udało się policzyć pomiarów. Nic nie zostało zmienione."

    filepath="${BACKUP_DIR}/backup_$(date +"%Y%m%d_%H%M%S").sql"
    partial="${filepath}.partial"
    # pg_dump writes the "complete" line only after everything else
    if ! docker exec "$CONTAINER_DB" pg_dump -U "$DB_USER" "$DB_NAME" > "$partial" \
        || ! tail -n 10 "$partial" | grep "PostgreSQL database dump complete" >/dev/null; then
        rm -f "$partial"
        die "Kopia zapasowa się nie udała. Przerywam, nic nie zostało zmienione."
    fi
    mv "$partial" "$filepath"
    UPDATE_BACKUP="$filepath"
    success "Kopia zapisana: ${filepath} ($(du -h "$filepath" | cut -f1)), pomiarów: ${UPDATE_MEASUREMENTS}"

    # Rotation — keep only the last N backups
    local to_delete
    to_delete=$(find "$BACKUP_DIR" -name "backup_*.sql" -type f | sort -r | tail -n +"$((BACKUP_KEEP + 1))")
    if [ -n "$to_delete" ]; then
        echo "$to_delete" | xargs rm -f
        success "Starsze kopie usunięte (zostaje ${BACKUP_KEEP} ostatnich)"
    fi
}

# ─── Step 2: Pull ─────────────────────────────────────────────────────────────
step_pull() {
    info "Krok 2/5: pobieranie nowej wersji z GitHuba..."
    git pull || die "git pull się nie udał. Sprawdź połączenie z internetem i spróbuj ponownie. Dane są bezpieczne."
    success "Kod zaktualizowany."
}

# ─── Step 3: Rebuild ──────────────────────────────────────────────────────────
step_rebuild() {
    info "Krok 3/5: budowanie i uruchamianie aplikacji (może potrwać kilka minut)..."
    # przenies.sh runs right after an update, and possibly where there is no internet to build with
    docker compose up -d "${UPDATE_UP_OPTION:---build}" || die "Budowanie się nie udało. Dane są bezpieczne, kopia: ${UPDATE_BACKUP:-brak (nowa instalacja)}"
    success "Aplikacja zbudowana i uruchomiona."
}

# ─── Step 4: Migrations ───────────────────────────────────────────────────────
step_migrations() {
    info "Krok 4/5: zmiany w strukturze bazy..."
    wait_for_db || die "Baza nie odpowiada od 60 sekund. Kopia: ${UPDATE_BACKUP:-brak (nowa instalacja)}"

    # Ensure migration tracking table exists
    docker exec "$CONTAINER_DB" psql -U "$DB_USER" -d "$DB_NAME" -q -c "
        CREATE TABLE IF NOT EXISTS schema_migrations (
            id          SERIAL      PRIMARY KEY,
            filename    TEXT        UNIQUE NOT NULL,
            applied_at  TIMESTAMPTZ DEFAULT NOW()
        );
    " || die "Nie udało się utworzyć tabeli schema_migrations. Kopia: ${UPDATE_BACKUP:-brak (nowa instalacja)}"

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
                info "Stosuję: ${filename}"
                docker exec -i "$CONTAINER_DB" psql -U "$DB_USER" -d "$DB_NAME" -q \
                    -v ON_ERROR_STOP=1 --single-transaction \
                    < "$migration_file" \
                    || die "Zmiana ${filename} się nie udała i została wycofana. Kopia: ${UPDATE_BACKUP:-brak (nowa instalacja)}"

                docker exec "$CONTAINER_DB" psql -U "$DB_USER" -d "$DB_NAME" -q -c \
                    "INSERT INTO schema_migrations (filename) VALUES ('${filename}');"

                success "Gotowe: ${filename}"
                applied=$((applied + 1))
            fi
        done < <(find "$MIGRATIONS_DIR" -name "*.sql" -type f 2>/dev/null | sort)
    fi

    if [ "$applied" -eq 0 ]; then
        success "Struktura bazy jest aktualna."
    else
        success "Zastosowane zmiany: ${applied}."
    fi
}

# ─── Step 5: Compare with the state before the update ─────────────────────────
step_compare() {
    [ -n "${UPDATE_MEASUREMENTS:-}" ] || return 0
    info "Krok 5/5: sprawdzanie, czy dane są kompletne..."
    local meters measurements
    meters=$(db_query "SELECT count(*) FROM meters_config") \
        && measurements=$(db_query "SELECT count(*) FROM measurements") \
        || die "Nie udało się policzyć pomiarów po aktualizacji. Zachowaj kopię: ${UPDATE_BACKUP}"

    if [ "$meters" -lt "$UPDATE_METERS" ] || [ "$measurements" -lt "$UPDATE_MEASUREMENTS" ]; then
        die "Po aktualizacji jest mniej danych niż przed. Liczniki: ${UPDATE_METERS} -> ${meters}, pomiary: ${UPDATE_MEASUREMENTS} -> ${measurements}. Skopiuj ${UPDATE_BACKUP} w bezpieczne miejsce; przywracanie opisuje README. Mniej danych może też oznaczać, że w trakcie ktoś usunął licznik albo baza usunęła pomiary starsze niż 5 lat."
    fi
    success "Dane kompletne. Liczniki: ${UPDATE_METERS} -> ${meters}, pomiary: ${UPDATE_MEASUREMENTS} -> ${measurements}."
}

# ─── Main ─────────────────────────────────────────────────────────────────────
main() {
    # After the pull the script starts again, so the rest runs in its new version
    if [ "${1:-}" != "--after-pull" ]; then
        echo ""
        echo -e "${BLUE}═══ EnergyMeter: aktualizacja ═══${NC}"
        echo ""
        unset UPDATE_METERS UPDATE_MEASUREMENTS UPDATE_BACKUP
        step_backup
        step_pull
        exec bash ./update.sh --after-pull
    fi

    check_settings
    check_db_password
    step_rebuild
    step_migrations
    step_compare

    echo ""
    echo -e "${GREEN}═══ Aktualizacja zakończona. Aplikacja: http://localhost:5173 ═══${NC}"
    echo ""
}

main "$@"
