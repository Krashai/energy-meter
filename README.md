# EnergyGuard

Przemysłowy system monitorowania energii elektrycznej oparty na protokole **Modbus TCP**. Zbiera dane w czasie rzeczywistym z liczników energii, archiwizuje je w bazie TimescaleDB i prezentuje przez nowoczesny interfejs webowy.

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.11+-blue.svg)
![React](https://img.shields.io/badge/react-18-blue.svg)
![Docker](https://img.shields.io/badge/docker-compose-green.svg)

---

## Spis treści

1. [Funkcje](#funkcje)
2. [Stos technologiczny](#stos-technologiczny)
3. [Instalacja](#instalacja)
4. [Konfiguracja](#konfiguracja)
5. [Wdrożenie na Raspberry Pi](#wdrożenie-na-raspberry-pi)
6. [Aktualizacja systemu](#aktualizacja-systemu)
7. [Kopie zapasowe i przywracanie](#kopie-zapasowe-i-przywracanie)
8. [Uwierzytelnianie](#uwierzytelnianie)
9. [Dane demonstracyjne](#dane-demonstracyjne)
10. [Instrukcja obsługi](#instrukcja-obsługi)
11. [Architektura](#architektura)

---

## Funkcje

- **Monitoring w czasie rzeczywistym** — pełny profil elektryczny co 20 sekund: napięcia, prądy, moce (P/Q/S), PF, THD, częstotliwość, asymetria faz
- **Archiwizacja liczników energii** — zbieranie kWh/kvarh co 15 minut dla dokładnych rozliczeń
- **Dashboard** — podgląd live wszystkich urządzeń z kolorowym wskaźnikiem stanu (Online / Stale / Offline)
- **Strażnik mocy** — prognoza bieżącego kwadransa na tle mocy umownej, ile kW trzeba zrzucić, odbiory z rosnącym poborem i przekroczenia w miesiącu
- **Rozliczenia** — zestawienie miesiąca do porównania z fakturą: zużycie, koszt, szczyt mocy, energia bierna, postoje
- **Raporty i eksport CSV** — wykresy zużycia, kalkulacja kosztów, eksport z wyborem granulacji (15 min / 1h / 1 dzień)
- **Raport z postojów** — zużycie i koszt weekendów bez produkcji, liczniki pobierające więcej niż zwykle
- **Rozruch po postoju** — czy włączanie maszyn po weekendzie robi szczyt mocy miesiąca, które liczniki się na niego składają i co uruchomić później
- **Grupowanie liczników** — wirtualne grupy (np. "Hala A") do raportowania zbiorczego
- **Dziennik zdarzeń** — automatyczne logowanie awarii komunikacji, restartów systemu i czasu trwania przerw
- **Analiza harmonicznych** — monitoring THD, wykrywanie źródeł zakłóceń (EnergyGuard)
- **Zarządzanie urządzeniami z UI** — CRUD liczników, test połączenia Modbus przed zapisem
- **Grafana** — zaawansowany dashboard inżynierski z analizą trendów i wizualizacją fazową

---

## Stos technologiczny

| Warstwa | Technologia |
|---------|------------|
| Frontend | React 18, Vite, Tailwind CSS, Recharts |
| Backend | Python 3.11, FastAPI, asyncio |
| Baza danych | TimescaleDB (PostgreSQL + rozszerzenie time-series) |
| Wizualizacja | Grafana |
| Komunikacja | Modbus TCP |
| Infrastruktura | Docker, Docker Compose, Nginx |

---

## Instalacja

### Wymagania

- Docker i Docker Compose (v2)
- Git

### Kroki

```bash
# 1. Sklonuj repozytorium
git clone https://github.com/Krashai/energy-meter.git
cd energy-meter

# 2. Utwórz plik konfiguracyjny
cp .env.example .env
# Edytuj .env i uzupełnij wartości (szczegóły w sekcji Konfiguracja)

# 3. Uruchom kontenery
docker compose up -d --build
```

### Dostęp do aplikacji

| Serwis | Adres |
|--------|-------|
| Interfejs EnergyGuard | http://localhost:5173 |
| Dokumentacja API | http://localhost:8000/docs |
| Grafana | http://localhost:3000 |

Domyślne dane logowania do EnergyGuard: `admin` / `admin123`  
Dane logowania do Grafany: `admin` i hasło z `GRAFANA_PASSWORD`. Grafana jest domyślnie dostępna tylko lokalnie (patrz `GRAFANA_BIND`).

---

## Konfiguracja

Cała konfiguracja odbywa się przez plik `.env` w katalogu głównym projektu. Poniżej opis wszystkich dostępnych parametrów:

### Baza danych

```env
DATABASE_HOST=localhost        # Adres hosta bazy danych (w Dockerze: timescaledb)
DATABASE_PORT=5432             # Port PostgreSQL
DATABASE_NAME=energy_monitor   # Nazwa bazy danych
DATABASE_USER=energy           # Użytkownik bazy danych
DATABASE_PASSWORD=             # Hasło do bazy — wymagane, ustaw silne hasło!
```

`DATABASE_PASSWORD` ustawia hasło tylko przy zakładaniu bazy. W działającej instalacji wpisz hasło, które baza ma teraz (jeśli nie było go w `.env`, jest to `energy_secret`). Żeby je zmienić, najpierw wykonaj poniższe polecenie, potem wpisz nowe hasło do `.env` i uruchom `docker compose up -d`:

```bash
docker exec -it energy_timescaledb psql -U energy -d energy_monitor -c "\password energy"
```

Baza i API są dostępne tylko na maszynie, na której działają. Interfejs (port 5173) jest dostępny w sieci.

### Logowanie

```env
AUTH_SECRET_KEY=   # Klucz podpisujący sesje. Wygeneruj własny: openssl rand -hex 32
```

Bez tego klucza aplikacja działa, ale losuje go przy każdym starcie, więc po restarcie wszyscy muszą zalogować się ponownie.

### Parametry pętli zbierania danych

```env
POWER_GUARD_INTERVAL_SECONDS=20    # Co ile sekund odczytywać dane energetyczne
POWER_GUARD_WARNING_THRESHOLD=0.90 # Próg ostrzeżenia mocy (90% mocy umownej)
POWER_GUARD_CRITICAL_THRESHOLD=0.95 # Próg krytyczny mocy (95% mocy umownej)
ARCHIVER_INTERVAL_MINUTES=15        # Co ile minut archiwizować liczniki energii
```

### Komunikacja Modbus

```env
MODBUS_TIMEOUT_SECONDS=3  # Timeout połączenia z licznikiem
MODBUS_RETRIES=3           # Liczba prób ponownego połączenia przy błędzie
```

### Powiadomienia e-mail (opcjonalne)

```env
SMTP_HOST=smtp.example.com
SMTP_PORT=587
SMTP_USER=alerts@example.com
SMTP_PASSWORD=
SMTP_FROM=EnergyGuard <alerts@example.com>
ALERT_EMAIL_RECIPIENTS=admin@example.com,operator@example.com
```

### Powiadomienia Telegram (opcjonalne)

```env
TELEGRAM_BOT_TOKEN=   # Token bota z BotFather
TELEGRAM_CHAT_ID=     # ID czatu do wysyłania alertów
```

### Grafana

```env
GRAFANA_PASSWORD=       # Hasło administratora Grafany (użytkownik admin) — wymagane
GRAFANA_BIND=127.0.0.1  # Gdzie słucha Grafana; 0.0.0.0 udostępnia ją w sieci
GRAFANA_DB_PASSWORD=    # Hasło konta, którym Grafana czyta bazę — wymyśl własne
```

`GRAFANA_PASSWORD` działa tylko przy pierwszym uruchomieniu Grafany. Później hasło zmienia się w jej interfejsie albo poleceniem `docker exec energy_grafana grafana cli admin reset-admin-password nowe_haslo`.

Grafana łączy się z bazą kontem `grafana_reader`. Aplikacja zakłada je sama przy starcie. Konto może tylko czytać dane i nie widzi tabeli użytkowników.

---

## Wdrożenie na Raspberry Pi

Aplikacja jest zoptymalizowana pod Raspberry Pi 4/5 (64-bit OS, min. 4 GB RAM).

### Nośnik danych

Baza danych wykonuje częste zapisy. Standardowe karty SD ulegają awarii po kilku miesiącach intensywnej pracy. **Zalecany jest dysk SSD podłączony przez USB 3.0.**

### Synchronizacja czasu (krytyczne)

Raspberry Pi nie posiada zegara RTC. Bez synchronizacji NTP dane w bazie będą miały błędne znaczniki czasu.

```bash
sudo apt install chrony
timedatectl status  # Sprawdź "System clock synchronized: yes"
```

### Zasilanie

Używaj wyłącznie oryginalnych zasilaczy: 5V/3A dla RPi 4, 5V/5A dla RPi 5. Niestabilne zasilanie powoduje błędy komunikacji Modbus.

### Sieć przemysłowa

Jeśli sieć Modbus jest izolowana lub masz problemy z routingiem, odkomentuj w `docker-compose.yml`:

```yaml
energy_monitor:
  network_mode: host  # Odkomentuj w razie problemów z siecią
```

### Kilka aplikacji na jednym urządzeniu

Zajęte porty zmienia się w `.env`. Interfejs zostaje na 5173.

```env
DATABASE_LOCAL_PORT=5433    # Baza, domyślnie 5432
API_LOCAL_PORT=8002         # API, domyślnie 8000
GRAFANA_PORT=3003           # Grafana, domyślnie 3000
DATABASE_MEMORY=1GB         # Pamięć, z którą liczy się baza (czwarta część to jej bufor)
DATABASE_MEMORY_LIMIT=1536m # Najwyższa pamięć kontenera bazy, domyślnie bez limitu
```

`DATABASE_MEMORY` działa tylko przy zakładaniu nowej bazy. Bez niego baza liczy się z pamięcią całego urządzenia. Logi każdego kontenera zajmują najwyżej 100 MB.

### Przeniesienie na inne urządzenie

Skrypt `przenies.sh` przenosi całą historię, sprawdza jej kompletność i umożliwia powrót. Kroki opisuje [docs/przeniesienie-na-raspberry-pi-5.md](docs/przeniesienie-na-raspberry-pi-5.md).

---

## Aktualizacja systemu

### Jak zaktualizować

Cały proces aktualizacji obsługuje jeden skrypt:

```bash
./update.sh
```

Uruchamiaj go w terminalu, zawsze w tym samym katalogu aplikacji. Skrypt po kolei:

1. **Robi kopię bazy** w `backups/` (przechowuje 5 ostatnich) i sprawdza, że jest pełna. Zatrzymaną bazę najpierw uruchamia. Bez udanej kopii nie rusza dalej.
2. **Pobiera nową wersję** (`git pull`) i od tego miejsca działa już jako nowa wersja skryptu.
3. **Pyta o brakujące ustawienia** i zapisuje je w `.env`. Obecne hasło bazy znajduje sam, a hasła, których nikt nie wpisuje ręcznie, losuje. Sprawdza też, czy hasło z `.env` pasuje do bazy.
4. **Przebudowuje i uruchamia aplikację** (`docker compose up -d --build`), a potem stosuje nowe pliki z `db/migrations/`.
5. **Porównuje liczbę liczników i pomiarów** sprzed aktualizacji i po niej. Jeśli jest ich mniej, zgłasza błąd i podaje, która kopia zawiera komplet.

Jeśli którykolwiek krok się nie powiedzie, skrypt zatrzymuje się i pisze, co zrobić. Uruchomiony bez terminala (np. z crona) o nic nie pyta, tylko wypisuje brakujące ustawienia i kończy pracę.

Jeśli masz wersję sprzed tych zmian, pierwszy raz uruchom aktualizację tak, żeby od razu zadziałał nowy skrypt:

```bash
git pull && ./update.sh
```

### Bezpieczeństwo danych przy aktualizacji

- Baza leży w woluminie Dockera (`timescale_data`), którego przebudowa kontenerów nie rusza. Usuwa go `docker compose down -v`, więc nie używaj opcji `-v`.
- Każda migracja uruchamia się raz i w całości: nieudana jest wycofywana.
- Kopie leżą na tym samym nośniku co baza. Co jakiś czas skopiuj najnowszą na inny komputer.
- Niezależnie od aktualizacji baza sama usuwa zużycie 15-minutowe starsze niż 5 lat i odczyty mocy starsze niż 30 dni.

### Dodawanie migracji schematu (dla deweloperów)

Każda zmiana struktury bazy danych musi być opisana jako plik migracji:

```
db/migrations/003_opis_zmiany.sql
```

Konwencja nazewnictwa: `NNN_opis.sql` gdzie `NNN` to kolejny numer (001, 002, 003...). Skrypt `update.sh` automatycznie wykryje i zastosuje nowe pliki przy następnej aktualizacji.

---

## Kopie zapasowe i przywracanie

### Ręczne wykonanie backupu

```bash
mkdir -p backups
docker exec energy_timescaledb pg_dump -U energy energy_monitor > backups/manual_backup.sql
```

### Pobranie backupu przez SSH na lokalny komputer

```bash
ssh użytkownik@adres-ip "docker exec energy_timescaledb pg_dump -U energy energy_monitor" > backup_lokalny.sql
```

### Przywracanie danych z backupu

Backup wczytuje się do pustej bazy. Wczytanie go do istniejącej nie przywraca danych (tabele już istnieją), a część wpisów dubluje.

> **Uwaga:** Drugie polecenie nieodwracalnie usuwa aktualną bazę. Najpierw wykonaj jej backup i sprawdź, że plik nie jest pusty.

```bash
docker compose stop energy_monitor
docker exec energy_timescaledb psql -v ON_ERROR_STOP=1 -U energy -d postgres \
  -c "DROP DATABASE energy_monitor WITH (FORCE)" -c "CREATE DATABASE energy_monitor"
docker exec energy_timescaledb psql -v ON_ERROR_STOP=1 -U energy -d energy_monitor \
  -c "CREATE EXTENSION IF NOT EXISTS timescaledb" -c "SELECT timescaledb_pre_restore()"
cat backups/nazwa_pliku.sql | docker exec -i energy_timescaledb psql -q -v ON_ERROR_STOP=1 -U energy -d energy_monitor
docker exec energy_timescaledb psql -v ON_ERROR_STOP=1 -U energy -d energy_monitor \
  -c "SELECT timescaledb_post_restore()"
docker compose start energy_monitor
```

---

## Uwierzytelnianie

System używa lokalnego uwierzytelniania JWT, zoptymalizowanego pod pracę offline.

- **Mechanizm:** JSON Web Tokens (HS256)
- **Hasła:** hashowane bcrypt
- **Sesja:** token w `localStorage`, ważny 7 dni

### Zmiana hasła administratora

```bash
docker exec -it energy_monitor_app python scripts/change_password.py admin nowe_haslo
```

Zmiana hasła unieważnia wszystkie dotychczasowe sesje tego użytkownika, więc trzeba zalogować się ponownie.

---

## Dane demonstracyjne

Jeśli nie masz podłączonych fizycznych liczników, możesz wypełnić bazę realistycznymi danymi testowymi (5 liczników, historia z ostatnich 7 dni):

```bash
docker exec -it energy_monitor_app python scripts/seed_full_demo.py
```

---

## Instrukcja obsługi

### Zarządzanie licznikami

1. Wejdź w **Settings** → zakładka **Meters**
2. **Dodawanie:** Wypełnij formularz i kliknij **Add Meter**
3. **Edycja:** Kliknij ikonę ołówka przy liczniku — zmiana nazwy/IP nie usuwa danych historycznych
4. **Test połączenia:** Przycisk **📡 Test Connection** weryfikuje Modbus przed zapisem

Znaczenie wskaźnika stanu:
- 🟢 **Online** — komunikacja w ciągu ostatnich 2 minut
- 🟡 **Stale** — brak danych przez ponad 2 minuty
- 🔴 **Offline** — błąd połączenia (najedź kursorem, aby zobaczyć szczegóły)

### Grupy liczników

1. **Settings** → **Groups** → wpisz nazwę → zaznacz liczniki → **Create Group**
2. Grupy służą do raportowania zbiorczego (np. suma zużycia całej hali)

### Menu

W górnym menu są **Panel Główny**, **Raporty** i **Ustawienia**. Strażnik, Rozliczenia, Postoje, Rozruch, Dziennik i Topografia są pod przyciskiem **Więcej**.

### Strażnik mocy

Zakładka **Strażnik** pokazuje, jaką średnią mocą zamknie się trwający kwadrans, i porównuje ją z mocą umowną. Prognoza to energia zużyta od początku kwadransa i ta, która dojdzie do jego końca przy obecnym poborze. Strażnik tylko ostrzega, niczego nie wyłącza.

- **Pilnuj** wybiera całe przyłącze (**Ustawienia → Ogólne**) albo jeden licznik z jego własnym limitem.
- Powiadomienia e-mail i Telegram działają osobno: każdy licznik jest w nich porównywany ze swoim limitem, a nie z mocą umowną przyłącza.
- Odbiory z rosnącym poborem widać, gdy liczniki mają przypisany licznik nadrzędny.
- Przekroczenia w miesiącu liczone są z liczników energii i porównywane z obecnie ustawionym limitem.

Dokładność prognozy na odczytach z ostatnich 30 dni sprawdza skrypt, który tylko czyta z bazy:

```bash
docker exec energy_monitor_app python scripts/forecast_accuracy.py
```

Domyślnie sprawdza liczniki bez licznika nadrzędnego. Inne można wskazać, dopisując ich id na końcu polecenia.

### Rozliczenia

Zestawienie miesiąca do porównania z fakturą, dla całego przyłącza:

- zużycie i koszt przy obecnej stawce, bez opłat stałych i kar,
- szczyt miesiąca (średnia z 15 minut) względem mocy umownej, liczba przekroczeń i suma 10 największych, po jednym z każdej godziny,
- energia bierna i tg φ; bez opłat do 0,4, pojemnościowa płatna w całości,
- udział postojów, bez weekendów z produkcją.

Moc umowną i liczniki, które razem mierzą cały zakład, wpisz w **Ustawienia → Ogólne**. Miesiąc liczy się według czasu polskiego.

### Raporty i eksport CSV

1. Zakładka **Raporty** w górnym menu
2. Wybierz liczniki lub grupę → zakres dat → granulację (15 min / 1h / 1 dzień)
3. Kliknij **Download Report** — plik CSV z separatorem `;` (kompatybilny z polskim Excel)

### Raport z postojów

Zakładka **Postoje** pokazuje ostatni zakończony postój (domyślnie od piątku 22:00 do poniedziałku 6:00 czasu polskiego):
- zużycie, koszt i średnią moc zakładu, czyli sumę liczników bez licznika nadrzędnego;
- liczniki, które pobierały więcej niż zwykle: o co najmniej 1 kW i 20% ponad medianę do 8 poprzednich postojów.

Weekend z produkcją jest rozpoznawany po poborze mocy (co najmniej 4 godziny wyraźnie ponad poziom postoju) i nie wchodzi do porównań. Pomyłkę poprawia przycisk **Była produkcja** / **To był postój**, a godziny zmienia się pod **Godziny postoju**.

### Rozruch po postoju

Zakładka **Rozruch** porównuje najwyższą średnią moc 15-minutową z rozruchów (od godziny przed końcem postoju do 3 godzin po nim) z najwyższą w pozostałej części miesiąca. Moc zakładu liczona jest z tych samych liczników co w zestawieniu miesięcznym. Gdy szczyt robi rozruch, aplikacja przesuwa zapisane przebiegi liczników o 15–60 minut i wskazuje, które (najwyżej 4) warto uruchomić później. Po weekendzie z produkcją poniedziałek liczy się jako rozruch tylko wtedy, gdy zakład przed nim stanął.

### Dziennik zdarzeń

Zakładka **Dziennik Zdarzeń** zawiera:
- Rejestr startów i restartów systemu
- Awarie komunikacji z licznikami (czas trwania obliczany automatycznie)
- Filtry według ważności: Krytyczny / Ostrzeżenie / Informacja

---

## Architektura

Backend działa w modelu w pełni asynchronicznym (asyncio):

```
┌─────────────────────────────────────────┐
│              FastAPI Server             │  ← REST API dla frontendu
├─────────────────────────────────────────┤
│           Power Guard Loop (20s)        │  ← Odczyt pełnego profilu elektrycznego
│           Archiver Loop (15 min)        │  ← Odczyt liczników energii (kWh)
├─────────────────────────────────────────┤
│              TimescaleDB                │  ← Składowanie danych time-series
└─────────────────────────────────────────┘
```

### Schemat bazy danych

| Tabela | Opis |
|--------|------|
| `power_readings` | Hypertable — dane energetyczne co 20s (V, I, P, Q, S, PF, THD) |
| `measurements` | Hypertable — liczniki energii co 15 min (kWh, kvarh) |
| `meters_config` | Konfiguracja urządzeń (IP, port, Modbus Unit ID) |
| `meter_groups` | Logiczne grupy liczników |
| `system_events` | Dziennik zdarzeń systemowych |
| `app_settings` | Globalne ustawienia (cena energii, progi alarmowe, przyłącze zakładu) |
| `schema_migrations` | Tracking zastosowanych migracji schematu |

---

## Weryfikacja zmian

Wymaga Dockera, Pythona 3.11+ z modułem `venv` i Node.js 22:

```bash
tests/e2e/verify.sh
```

Skrypt buduje aplikację od zera i sprawdza ją na danych testowych i symulowanych licznikach PAC3200: testy backendu, testy frontendu i test całego stosu. Używa osobnych kontenerów (`energy_verify_*`), portów (15173, 15432, 13000) i bazy, nie czyta `.env`, a aplikacja nie ma dostępu do sieci zewnętrznej. Na końcu usuwa po sobie środowisko.

---

## Licencja

Rozpowszechniane na licencji MIT.
