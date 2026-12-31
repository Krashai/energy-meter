#!/bin/bash
# Moves EnergyMeter with its whole history to this machine from another one, over SSH.
# Always run on the NEW machine. Steps and explanations: docs/przeniesienie-na-raspberry-pi-5.md
set -euo pipefail
cd "$(dirname "$0")"

RED='\033[0;31m'; GREEN='\033[0;32m'; YELLOW='\033[1;33m'; BLUE='\033[0;34m'; NC='\033[0m'
info()    { echo -e "${BLUE}[INFO]${NC}  $*"; }
success() { echo -e "${GREEN}[OK]${NC}    $*"; }
warn()    { echo -e "${YELLOW}[UWAGA]${NC} $*"; }
die()     { echo -e "${RED}[BŁĄD]${NC}  $*" >&2; exit 1; }

usage() {
    cat <<'EOF'
Użycie (na NOWYM urządzeniu): ./przenies.sh POLECENIE użytkownik@stare-urządzenie

  liczniki   sprawdza, czy liczniki przyjmują dwa połączenia naraz
  proba      kopiuje bazę ze starego urządzenia, które cały czas zbiera dane
  przelacz   zatrzymuje aplikację na starym urządzeniu, kopiuje bazę i uruchamia ją tutaj
  cofnij     zatrzymuje aplikację tutaj, uruchamia ją na starym urządzeniu
             i dopisuje tam pomiary zebrane tutaj
EOF
    exit 1
}

[ $# -eq 2 ] || usage
COMMAND=$1
OLD=$2
DB=energy_timescaledb
APP=energy_monitor_app
SINCE_FILE=backups/moved_at

setting() { { grep "^$1=" .env 2>/dev/null || true; } | tail -n 1 | cut -d= -f2- | tr -d "\"'"; }
DB_USER=$(setting DATABASE_USER); DB_USER=${DB_USER:-energy}
DB_NAME=$(setting DATABASE_NAME); DB_NAME=${DB_NAME:-energy_monitor}
[[ "$DB_USER$DB_NAME" =~ ^[A-Za-z0-9_]+$ ]] || die "Nieobsługiwana nazwa bazy lub użytkownika bazy w .env."

PSQL="psql -XAtq -v ON_ERROR_STOP=1 -U $DB_USER"
old()     { ssh -n -o ServerAliveInterval=15 "$OLD" "$@"; }
old_sql() { ssh -o ServerAliveInterval=15 "$OLD" "docker exec -i $DB $PSQL -d $DB_NAME"; }              # SQL on stdin
new_sql() { docker exec -i "$DB" $PSQL -d "${1:-$DB_NAME}"; }          # SQL on stdin

# One line per table: name, number of rows, checksum of their content
CHECKSUMS="SET TimeZone = 'UTC';
SELECT format('SELECT ''-- MOVE table %1\$s '' || count(*) || '' '' || coalesce(sum(hashtextextended(t::text, 0)), 0) FROM public.%1\$I t', tablename)
FROM pg_tables WHERE schemaname = 'public' ORDER BY tablename \\gexec"

check_machines() {
    docker ps --format '{{.Names}}' | grep -x "$DB" >/dev/null \
        || die "Na tym urządzeniu nie działa baza EnergyMeter. Najpierw uruchom ./update.sh."
    local here there
    there=$(old "cat /etc/machine-id && docker inspect -f ok $DB") \
        || die "Nie mogę połączyć się z $OLD przez SSH albo nie ma tam kontenera $DB. Nic nie zostało zmienione."
    here=$(cat /etc/machine-id)
    [ "${there%%$'\n'*}" != "$here" ] || die "$OLD to to samo urządzenie. Uruchom skrypt na nowym."
}

# ─── Copy ─────────────────────────────────────────────────────────────────────
# The dump and the checksums come from one snapshot, so they agree while data keeps arriving
fetch() {
    mkdir -p backups
    FILE="backups/move_$(date +%Y%m%d_%H%M%S).sql"
    info "Kopiuję bazę z $OLD do $FILE..."
    # pg_dump always warns about TimescaleDB's own tables; a full dump is not affected
    old_sql > "$FILE.partial" 2> >(grep -vE '^pg_dump: (warning: there are circular|detail: |hint: )' >&2) <<EOF || die "Kopiowanie się nie udało."
BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY;
SELECT '-- MOVE timescaledb ' || extversion FROM pg_extension WHERE extname = 'timescaledb';
SELECT '-- MOVE taken ' || to_char(now() AT TIME ZONE 'UTC', 'YYYY-MM-DD"T"HH24:MI:SS"Z"');
SELECT pg_export_snapshot() AS snapshot \\gset
\\setenv SNAPSHOT :snapshot
\\! pg_dump --snapshot="\$SNAPSHOT" -U $DB_USER $DB_NAME
$CHECKSUMS
SELECT '-- MOVE complete';
EOF
    [ "$(tail -n 1 "$FILE.partial")" = "-- MOVE complete" ] \
        && tail -n 60 "$FILE.partial" | grep "PostgreSQL database dump complete" >/dev/null \
        || die "Kopia jest niepełna."
    mv "$FILE.partial" "$FILE"
    success "Kopia gotowa: $(du -h "$FILE" | cut -f1)"
}

# Restores next to the current database and swaps them only when every checksum agrees
restore() {
    local new="${DB_NAME}_new" old_name="${DB_NAME}_before_$(date +%Y%m%d_%H%M%S)" version free needed
    version=$(sed -n '1,5s/^-- MOVE timescaledb //p' "$FILE")
    needed=$(($(du -k "$FILE" | cut -f1) * 3 / 2))
    free=$(docker exec "$DB" df -Pk /var/lib/postgresql/data | awk 'NR == 2 { print $4 }')
    [ "$free" -gt "$needed" ] || die "Za mało miejsca: wolne $((free / 1024)) MB, potrzeba ok. $((needed / 1024)) MB."

    info "Wczytuję kopię (TimescaleDB $version)..."
    new_sql postgres <<EOF || die "Nie udało się założyć bazy."
DROP DATABASE IF EXISTS $new WITH (FORCE);
CREATE DATABASE $new TEMPLATE template0;  -- template1 already has the newest TimescaleDB
-- The dump gives this account rights; the application sets its password at start
SELECT 'CREATE ROLE grafana_reader' WHERE NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'grafana_reader') \\gexec
EOF
    echo "CREATE EXTENSION timescaledb VERSION '$version'" | new_sql "$new" 2>/dev/null \
        || die "Baza na tym urządzeniu nie zna wersji TimescaleDB $version ze starego."
    echo "SELECT timescaledb_pre_restore()" | new_sql "$new" >/dev/null
    new_sql "$new" < "$FILE" >/dev/null || die "Wczytywanie kopii się nie udało."

    info "Porównuję każdą tabelę ze starym urządzeniem..."
    local expected actual
    expected=$(grep '^-- MOVE table ' <(tail -n 60 "$FILE"))
    actual=$(new_sql "$new" <<< "$CHECKSUMS")
    if [ "$expected" != "$actual" ]; then
        diff <(echo "$expected") <(echo "$actual") >&2 || true
        die "Dane po wczytaniu różnią się od starego urządzenia."
    fi
    sed 's/^-- MOVE table \([^ ]*\) \([0-9]*\) .*/          \1: \2/' <<< "$actual"
    success "Wszystkie tabele zgodne co do wiersza i zawartości."

    echo "SELECT timescaledb_post_restore()" | new_sql "$new" >/dev/null
    echo "ALTER EXTENSION timescaledb UPDATE" | new_sql "$new" 2>/dev/null

    docker stop "$APP" energy_grafana >/dev/null 2>&1 || true
    new_sql postgres >/dev/null <<EOF || die "Nie udało się podmienić bazy. Dotychczasowa baza tego urządzenia może mieć nazwę $old_name."
ALTER DATABASE $DB_NAME ALLOW_CONNECTIONS false;
ALTER DATABASE $new ALLOW_CONNECTIONS false;
SELECT pg_terminate_backend(pid, 10000) FROM pg_stat_activity WHERE datname IN ('$DB_NAME', '$new');
ALTER DATABASE $DB_NAME RENAME TO $old_name;
ALTER DATABASE $new RENAME TO $DB_NAME;
ALTER DATABASE $DB_NAME ALLOW_CONNECTIONS true;
EOF
    info "Poprzednia baza tego urządzenia została pod nazwą $old_name."
    sed -n '1,5s/^-- MOVE taken //p' "$FILE" > "$SINCE_FILE"

    info "Uruchamiam aplikację i uzupełniam strukturę bazy..."
    env -u UPDATE_MEASUREMENTS UPDATE_UP_OPTION=--no-build bash ./update.sh --after-pull
}

confirm_replace() {
    local rows
    rows=$(echo "SELECT count(*) FROM measurements" | new_sql)
    [ "$rows" -gt 0 ] || return 0
    warn "Baza na tym urządzeniu ma już $rows pomiarów. Zastąpi ją kopia ze starego, a obecna zostanie pod inną nazwą."
    read -rp "  Kontynuować? [t/N]: " REPLY || REPLY=n
    [[ "$REPLY" == [tTyY]* ]] || die "Przerwano. Nic nie zostało zmienione."
}

restart_old() {
    warn "Coś się nie udało. Uruchamiam z powrotem aplikację na $OLD..."
    old "docker start $APP" >/dev/null && success "Stare urządzenie znów zbiera dane." \
        || warn "Nie udało się. Uruchom na nim ręcznie: docker start $APP"
    docker stop "$APP" >/dev/null 2>&1 || true
}

# ─── Commands ─────────────────────────────────────────────────────────────────
trial() {
    confirm_replace
    fetch
    restore
    success "Próba gotowa po $((SECONDS / 60)) min $((SECONDS % 60)) s. Stare urządzenie działało bez przerwy."
}

switch() {
    confirm_replace
    docker inspect "$APP" >/dev/null 2>&1 || die "Najpierw uruchom ./update.sh."
    trap '[ $? -eq 0 ] || restart_old' EXIT
    SECONDS=0
    info "Zatrzymuję aplikację na $OLD (baza zostaje nienaruszona)..."
    old "docker stop $APP" >/dev/null || die "Nie udało się zatrzymać aplikacji na $OLD."
    fetch
    restore
    trap - EXIT
    success "Przełączone. Przerwa w zbieraniu danych: $((SECONDS / 60)) min $((SECONDS % 60)) s."
}

back() {
    [ -s "$SINCE_FILE" ] || die "To urządzenie nie przejęło jeszcze danych (brak $SINCE_FILE)."
    local since table columns known skipped
    since=$(cat "$SINCE_FILE")
    info "Zatrzymuję aplikację tutaj i uruchamiam na $OLD..."
    docker stop "$APP" >/dev/null
    old "docker start $APP" >/dev/null \
        || { docker start "$APP" >/dev/null; die "Aplikacja na $OLD nie wystartowała, więc ta na tym urządzeniu działa dalej."; }
    success "Stare urządzenie znów zbiera dane."

    # Only meters that are the same on both machines
    known=$(echo "SELECT coalesce(string_agg(format('(%s,%L)', id, host(ip_address)), ','), '(0,''0.0.0.0'')') FROM meters_config" | old_sql)
    skipped=$(echo "SELECT string_agg(name, ', ') FROM meters_config WHERE (id, host(ip_address)) NOT IN ($known)" | new_sql)
    [ -z "$skipped" ] || warn "Pomijam liczniki dodane lub zmienione na tym urządzeniu: $skipped"

    info "Dopisuję na $OLD pomiary zebrane tutaj od $since..."
    {
        echo "BEGIN;"
        for table in measurements power_readings power_guard_alerts system_events; do
            columns=$(echo "SELECT string_agg(quote_ident(column_name), ',' ORDER BY ordinal_position)
                FROM information_schema.columns
                WHERE table_schema = 'public' AND table_name = '$table' AND column_name <> 'id'" | old_sql)
            local meter=meter_id same new
            [ "$table" != system_events ] || meter="CASE WHEN source_type = 'METER' THEN source_id END"
            case "$table" in
                measurements)   same="t.meter_id = s.meter_id AND t.time = s.time" ;;
                # Both machines may have been reading: skip minutes the old one has already
                power_readings) same="t.meter_id = s.meter_id AND t.time BETWEEN s.time - interval '1 min' AND s.time + interval '1 min'" ;;
                *)              same="t.time = s.time AND to_jsonb(t) - 'id' = to_jsonb(s)" ;;
            esac
            echo "CREATE TEMP TABLE moved_$table AS SELECT $columns FROM $table WHERE false;"
            echo "COPY moved_$table ($columns) FROM STDIN;"
            echo "COPY (SELECT $columns FROM $table WHERE time >= '$since' AND ($meter IS NULL OR $meter IN
                (SELECT id FROM meters_config WHERE (id, host(ip_address)) IN ($known)))) TO STDOUT" | new_sql
            echo "\\."
            echo "WITH added AS (INSERT INTO $table ($columns) SELECT $columns FROM moved_$table s
                WHERE NOT EXISTS (SELECT 1 FROM $table t WHERE $same) ON CONFLICT DO NOTHING RETURNING 1)
                SELECT '          $table: dopisano ' || count(*) FROM added;"
        done
        echo "COMMIT;"
        echo "SELECT 'DONE';"
    } | old_sql | tee /dev/stderr 2> >(grep -v '^DONE$' >&2) | grep -x DONE >/dev/null \
        || die "Dopisywanie się nie udało i zostało wycofane. Stare urządzenie zbiera dane; polecenie można powtórzyć."
    success "Powrót zakończony. Baza na tym urządzeniu zostaje bez zmian."
}

meters() {
    info "Otwieram po dwa połączenia naraz do każdego aktywnego licznika..."
    echo "SELECT host(ip_address), modbus_port, modbus_unit_id, name FROM meters_config WHERE is_active ORDER BY name" \
        | old_sql | docker exec -i "$APP" python -c "$(cat scripts/check_meter_connections.py)"
}

case "$COMMAND" in
    liczniki) check_machines; meters ;;
    proba)    check_machines; trial ;;
    przelacz) check_machines; switch ;;
    cofnij)   check_machines; back ;;
    *)        usage ;;
esac
