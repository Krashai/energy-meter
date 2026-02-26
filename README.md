# Przemysłowy Monitor Energii

Nowoczesne, skonteneryzowane (Docker) rozwiązanie do monitorowania zużycia energii elektrycznej w przemyśle poprzez protokół **Modbus TCP**. System oparty na **FastAPI**, **React** oraz bazie **TimescaleDB**.

Aplikacja umożliwia podgląd w czasie rzeczywistym, archiwizację danych historycznych, kalkulację kosztów oraz generowanie raportów zbiorczych dla grup liczników (np. całych linii produkcyjnych).

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.11+-blue.svg)
![React](https://img.shields.io/badge/react-18-blue.svg)
![Docker](https://img.shields.io/badge/docker-compose-green.svg)

## Kluczowe Funkcje

*   **Monitorowanie w Czasie Rzeczywistym:** Ciągłe odpytywanie liczników co 20 sekund o pełny profil elektryczny (39 parametrów), w tym napięcia, prądy, moce oraz jakość energii (THD).
*   **Analiza Inżynierska (Grafana):** Dedykowany dashboard techniczny z zaawansowaną wizualizacją:
    *   **Radial Phase Balance:** Kołowy podgląd obciążenia faz prądem dla błyskawicznej oceny asymetrii.
    *   **Drill-down Navigation:** Szybkie linki do sekcji: Bilans Mocy (P,Q,S), Napięcia/Prądy, Jakość Energii.
    *   **Baza Wiedzy w Tooltipach:** Sformatowane opisy (Markdown) wyjaśniające normy (np. EN 50160) i ryzyka techniczne bezpośrednio w interfejsie.
*   **Analiza Jakości Energii:** Rejestrowanie współczynnika harmonicznych (THD) dla napięć i prądów oraz asymetrii obciążenia faz.
*   **Status Połączenia Live:** Wizualna sygnalizacja stanu komunikacji z każdym urządzeniem (Online/Stale/Offline) z automatycznym odświeżaniem w interfejsie.
*   **Dziennik Zdarzeń (Audit Log):** Automatyczne rejestrowanie przerw w komunikacji, restartów systemu oraz powrotów połączenia z wyliczeniem czasu trwania awarii.
*   **Precyzyjna Archiwizacja:** Zbieranie skumulowanych liczników energii (kWh, kvarh) dla dokładnych rozliczeń.
*   **Interaktywne Raportowanie:**
    *   Wykresy słupkowe i liniowe profili mocy i energii.
    *   Automatyczna kalkulacja kosztów na podstawie globalnej stawki (PLN/kWh).
    *   Wybór granulacji danych (15 min, 1 godzina, 1 dzień).
*   **Grupowanie Liczników:** Możliwość tworzenia logicznych grup (np. "Hala A", "System HVAC") i generowanie raportów dla wielu urządzeń jednocześnie.
*   **Zarządzanie Licznikami z UI:** 
    *   Dodawanie i usuwanie liczników bezpośrednio z przeglądarki.
    *   **Test Połączenia:** Przycisk weryfikujący dostępność urządzenia przez Modbus przed jego zapisaniem.
*   **Ustawienia Globalne:** Łatwa konfiguracja ceny energii i parametrów systemu.

## Stos Technologiczny

*   **Frontend:** React (Vite), Bootstrap 5, Recharts.
*   **Backend:** Python 3.11, FastAPI, Asyncio (pętle asynchroniczne).
*   **Baza Danych:** TimescaleDB (rozszerzenie PostgreSQL dla danych szeregowych).
*   **Komunikacja:** Modbus TCP (zoptymalizowany pod liczniki Siemens PAC3200 i kompatybilne).
*   **Infrastruktura:** Docker & Docker Compose.

## Szybki Start

### Wymagania
*   Zainstalowany Docker oraz Docker Compose.
*   Git.

### Instalacja

1.  **Sklonuj repozytorium:**
    ```bash
    git clone https://github.com/Krashai/energy-meter.git
    cd energy-meter
    ```

2.  **Konfiguracja środowiska:**
    Projekt zawiera domyślny plik `.env.example`. Zmień jego nazwę na `.env`.
    ```bash
    cp .env.example .env
    ```

3.  **Uruchomienie przez Docker:**
    Zbuduj i uruchom wszystkie kontenery (Frontend, Backend, Baza).
    ```bash
    docker compose up -d --build
    ```

4.  **Dostęp do aplikacji:**
    *   **Interfejs WWW:** [http://localhost:5173](http://localhost:5173)
    *   **Dokumentacja API:** [http://localhost:8000/docs](http://localhost:8000/docs)
    *   **Grafana:** [http://localhost:3000](http://localhost:3000) (domyślne dane: admin/admin)

## Wdrożenie na Raspberry Pi (Industrial)

Aplikacja jest zoptymalizowana pod Raspberry Pi 4/5 (64-bit OS). Przy wdrożeniu przemysłowym (24/7) należy zadbać o:

1.  **Synchronizacja Czasu (Krytyczne):**
    RPI nie posiada zegara RTC. Przed uruchomieniem Dockerów upewnij się, że system synchronizuje czas przez NTP. W przeciwnym razie dane w TimescaleDB będą miały błędne sygnatury czasowe.
    ```bash
    sudo apt install chrony
    timedatectl status # Sprawdź czy "System clock synchronized: yes"
    ```

2.  **Trwałość Nośnika (SD vs SSD):**
    Baza danych wykonuje częste zapisy. Standardowe karty SD mogą ulec awarii po kilku miesiącach. **Rekomendujemy użycie dysku SSD podłączonego przez USB 3.0.**

3.  **Zasilanie:**
    Używaj wyłącznie oryginalnych zasilaczy 5V 3A (dla RPI 4) lub 5A (dla RPI 5). Spadki napięcia przy odczytach Modbus mogą powodować błędy komunikacji.

4.  **Stabilność Modbus:**
    W razie problemów z routingiem w sieciach przemysłowych, odkomentuj `network_mode: host` in pliku `docker-compose.yml` dla usługi `energy_monitor`.

## Dane Demonstracyjne (Seeding)

Jeśli nie masz podłączonych fizycznych liczników, możesz wypełnić bazę realistycznymi danymi testowymi.

Uruchom skrypt generujący dane wewnątrz kontenera backendu:

```bash
# Tworzy 5 wirtualnych liczników i generuje dla nich historię z ostatnich 7 dni.
docker exec -it energy_monitor_app python scripts/seed_full_demo.py
```

Po wykonaniu tej komendy odśwież stronę. Zobaczysz gotowe liczniki i dane na wykresach.

## Architektura Systemu

Backend działa w modelu asynchronicznym:

1.  **API Server (FastAPI):** Obsługuje żądania z frontendu (raporty, CRUD).
2.  **Power Guard Loop:** Działa co 20 sekund. Odczytuje pełny profil elektryczny (V, I, P, Q, S, PF, THD, F) stosując optymalizację **Bulk Read** (minimalizacja opóźnień sieciowych).
3.  **Archiver Loop:** Działa co 15 minut. Odczytuje liczniki energii (kWh).

### Porządek i Sortowanie
Wszystkie listy liczników w systemie są **sortowane hierarchicznie**:
*   Pierwszy priorytet: **Lokalizacja** (alfabetycznie).
*   Drugi priorytet: **Nazwa** (alfabetycznie).
*   Urządzenia bez przypisanej lokalizacji są automatycznie przenoszone na koniec listy. Ułatwia to zarządzanie dużymi obiektami przemysłowymi (np. wszystkie liczniki z "Hala 1" są zawsze obok siebie).

### Schemat Bazy Danych
*   `energy_readings`: Tabela typu hypertable dla liczników energii.
*   `power_readings`: Tabela typu hypertable dla mocy chwilowej.
*   `meter_config`: Konfiguracja urządzeń (IP, Port, Nazwa).
*   `meter_groups`: Logika grupowania urządzeń.
*   `app_settings`: Globalne ustawienia (cena energii).

## Interpretacja Wyników (KPI)

Zrozumienie poniższych trzech wskaźników jest kluczowe dla poprawnego zarządzania energią i unikania kar umownych.

*   **Energia (kWh)**: Skumulowana ilość zużytej energii elektrycznej w danym czasie. Jest to podstawa do wszystkich rozliczeń kosztowych i fakturowania.
*   **Moc Średnia (kW)**: Średnie obciążenie sieci wyliczone dla wybranego interwału czasowego (np. 15 minut). Jest to kluczowy wskaźnik do monitorowania **mocy umownej**. Przekroczenie limitu mocy średniej w oknach 15-minutowych skutkuje wysokimi karami od dostawcy energii.
*   **Moc Maksymalna (kW)**: Najwyższa odnotowana wartość mocy w wybranym okresie. Pozwala ocenić obciążenie szczytowe infrastruktury technicznej (transformatory, kable) i zapobiegać awariom sieci lub zadziałaniu zabezpieczeń.

## Plan Rozwoju (Roadmap)

### ✅ Zrealizowane
- [x] Pełna konteneryzacja (Docker + Docker Compose).
- [x] Backend asynchroniczny z obsługą Modbus TCP.
- [x] Baza danych TimescaleDB.
- [x] Frontend w React z interaktywnymi raportami.
- [x] Obliczanie kosztów i zużycia w zadanym okresie.
- [x] Logiczne grupowanie liczników (Wirtualne Liczniki).
- [x] Zarządzanie urządzeniami z poziomu UI (CRUD).
- [x] Testowanie połączenia przed dodaniem urządzenia.
- [x] Globalne ustawienia stawki za energię.
- [x] Lokalny system uwierzytelniania (JWT).
- [x] **Eksport raportów do formatu CSV.**

### 🔮 Planowane
- [ ] **System Uwierzytelniania:** Podział ról (Admin/Obserwator) - w trakcie.
- [ ] **System Powiadomień:** Alerty (Email/Telegram) przy przekroczeniu mocy umownej lub awarii licznika.
- [ ] **Eksport Danych:** Pobieranie raportów do formatu PDF.
- [ ] **Zaawansowana Analityka:** Porównywanie okresów (np. tydzień do tygodnia), Heatmapy zużycia.
- [ ] **Responsywność Mobile:** Lepsze dostosowanie UI do urządzeń mobilnych.

## Uwierzytelnianie (Security)

Aplikacja wykorzystuje w pełni lokalny system uwierzytelniania, zoptymalizowany pod kątem pracy w izolowanych sieciach przemysłowych (offline).

*   **Mechanizm:** JSON Web Tokens (JWT) z algorytmem HS256.
*   **Haszowanie haseł:** Bcrypt (lokalne).
*   **Domyślne poświadczenia:**
    *   Login: `admin`
    *   Hasło: `admin123`
*   **Sesja:** Token jest przechowywany w `LocalStorage` i wygasa po 7 dniach.

### Jak zmienić hasło?
Ze względów bezpieczeństwa należy zmienić domyślne hasło administratora. Możesz to zrobić za pomocą przygotowanego skryptu narzędziowego wewnątrz kontenera:

1.  Upewnij się, że kontenery działają (`docker-compose up -d`).
2.  Uruchom poniższą komendę (zamień `nowe_haslo` na swoje hasło):
    ```bash
    docker exec -it energy_monitor_app python scripts/change_password.py admin nowe_haslo
    ```
3.  Po wykonaniu komendy wyloguj się i zaloguj ponownie w przeglądarce.

## Konserwacja i Aktualizacja Systemu

Zalecaną metodą utrzymania systemu w aktualności oraz bezpiecznego wykonywania kopii zapasowych jest użycie zautomatyzowanego skryptu.

### Szybka Aktualizacja (Zalecane)
Skrypt `update_system.sh` automatyzuje cały proces: tworzy kopię zapasową, pobiera najnowszy kod z repozytorium, przebudowuje kontenery oraz aplikuje ewentualne migracje bazy danych.

```bash
chmod +x update_system.sh
./update_system.sh
```

### Kopie Zapasowe (Backup)
System automatycznie dba o bezpieczeństwo danych historycznych.

1.  **Automatyczny Backup:** Skrypt `scripts/backup_db.py` wykonuje zrzut bazy do folderu `backups/` i przechowuje tylko **5 najnowszych plików** (rotacja). Jest on wywoływany automatycznie przez skrypt aktualizacji.
2.  **Ręczne wywołanie:**
    ```bash
    python3 scripts/backup_db.py
    ```
3.  **Eksport przez SSH (na Twój PC):**
    Jeśli chcesz pobrać kopię bezpośrednio na swój komputer:
    ```bash
    ssh [użytkownik]@[adres-ip] "docker exec -T energy_timescaledb pg_dump -U energy energy_monitor" > backup_pc.sql
    ```

### Przywracanie danych
W razie awarii możesz przywrócić bazę z dowolnego pliku `.sql`:
```bash
cat backups/nazwa_pliku.sql | docker exec -i energy_timescaledb psql -U energy -d energy_monitor
```

## Instrukcja Obsługi

### 1. Zarządzanie Licznikami
1.  Wejdź w **Settings** (ikona zębatki w prawym górnym rogu).
2.  Wybierz zakładkę **Meters**.
3.  **Dodawanie:** Wypełnij formularz pod tabelą i kliknij **Add Meter**.
4.  **Status Połączenia:** W tabeli liczników widoczna jest kolorowa kropka informująca o stanie komunikacji:
    *   🟢 **Online:** Poprawna komunikacja w ciągu ostatnich 2 minut.
    *   🟡 **Stale:** Brak nowych danych przez ponad 2 minuty.
    *   🔴 **Offline:** Błąd połączenia lub timeout (najedź kursorem, aby zobaczyć szczegóły błędu).
5.  **Edycja:** Kliknij ikonę ołówka (✎) przy wybranym liczniku.
 Formularz zostanie wypełniony danymi. Po wprowadzeniu zmian kliknij **Save Changes**. Edycja adresu IP lub nazwy nie powoduje utraty danych historycznych.
5.  **Test Połączenia:** Przed zapisem użyj przycisku **📡 Test Connection**, aby zweryfikować parametry Modbus.

### 2. Tworzenie Grupy
1.  Wejdź w **Settings** -> **Groups**.
2.  Podaj nazwę grupy (np. "Cała Fabryka").
3.  Zaznacz liczniki, które mają wchodzić w jej skład.
4.  Kliknij **Create Group**.

### 3. Generowanie Raportu
1.  Na głównym ekranie wybierz **Source** (pojedynczy licznik lub grupa).
2.  Wybierz zakres dat.
3.  Wybierz krok (np. 1 godzina).
4.  Kliknij **Go**.

### 4. Eksport danych do CSV
1.  Przejdź do zakładki **Reports & Export** w górnym menu.
2.  Zaznacz liczniki, które mają zostać uwzględnione w raporcie.
3.  Wybierz zakres dat ręcznie lub skorzystaj z szybkich przycisków (**Today**, **Yesterday**, **Last Month**).
4.  Kliknij **Download Report**. Plik zostanie pobrany w formacie CSV z separatorami dostosowanymi do polskiego programu Excel (średnik).

### 5. Dziennik Zdarzeń i Diagnostyka
System automatycznie monitoruje własną pracę oraz stabilność połączeń. W zakładce **Dziennik Zdarzeń** znajdziesz:
*   **Informacje o startach systemu:** Pozwala zweryfikować, czy przerwa w danych nie wynikała z celowego wyłączenia serwera.
*   **Rejestr awarii komunikacji:** Każdy przypadek utraty połączenia z licznikiem jest logowany jako zdarzenie krytyczne.
*   **Automatyczne podsumowanie przerw:** Przy powrocie komunikacji system oblicza i wyświetla czas trwania awarii, co ułatwia interpretację luk na wykresach mocy.
*   **Przejrzystość danych:** Dzięki logom użytkownik ma pewność, skąd biorą się ewentualne skoki energii (sumowanie z czasu awarii).

## Changelog

### [1.8.0] - 2026-02-26
#### Fixed
- **PAC3200 Modbus Mapping**: Corrected all register addresses for instantaneous measurements and energy counters to match official Siemens documentation (fixing critical offsets for Power, THD, and Asymmetry).
- **Power Quality Data**: Fixed mapping for THD (Total Harmonic Distortion) and Asymmetry values which were previously reading from incorrect memory areas.
- **Circular Imports**: Fixed `ImportError` on Linux/ARM systems by removing problematic imports from `__init__.py` files in `modbus` and `loops` packages.
#### Changed
- **Modbus Polling Optimization**: Refactored communication to perform a single bulk read of 74 registers (range 1-74) instead of multiple fragmented requests, significantly reducing network overhead and improving cycle stability.
#### Added
- **Verification Tool**: Added `scripts/verify_meter_data.py` for automated on-site validation of PAC3200 readings.
- **Unit Testing**: Updated test suites to verify the new single-block decoding logic.

### [1.7.0] - 2026-02-23
#### Dodano
- **Asymetryczny Layout Diagnostyczny**: Całkowita reorganizacja dashboardu Grafana na układ "Asymmetric Engine", grupujący powiązane korelacje (Moc/Balans, U/I, P/Q/S) dla lepszej czytelności inżynierskiej.
- **Sekcja Diagnostyki Zaawansowanej**: Nowe panele do analizy historycznej asymetrii napięć/prądów oraz korelacji THD względem obciążenia (Mocy).
- **Industrial High-Tech Styling**: Wdrożono nowy, przezroczysty design paneli ("Glassmorphism") oraz profesjonalny nagłówek "Engineering Terminal" z animowaną sygnalizacją stanu Live.
- **Pasy Tolerancji (Threshold Areas)**: Wszystkie wykresy trendów zyskały dynamiczne tła kolorystyczne (Zielony/Żółty/Czerwony) zgodne z normami energetycznymi i limitami mocy.
- **Ujednolicona Kolorystyka Faz**: Wprowadzono stałe standardy kolorystyczne (L1-Żółty, L2-Zielony, L3-Fioletowy) we wszystkich wizualizacjach systemu.
- **Generator Danych Diagnostycznych**: Zaktualizowano procedury generowania danych testowych o zaawansowane parametry (P, Q, S, THD, Asymetria) oraz scenariusze awaryjne (np. błędy inwertera).

### [1.6.0] - 2026-02-20
#### Dodano
- **Zaawansowany Dashboard Inżynierski**: Nowy ekran analityczny w Grafanie zoptymalizowany pod kątem diagnostyki technicznej (V, I, P, Q, S, PF, THD, F).
- **Wizualizacja Radialna**: Wprowadzono wskaźniki kołowe (Radial Bar Gauges) dla błyskawicznej oceny balansu obciążenia faz.
- **System Nawigacji Drill-down**: Dodano interaktywny panel nawigacyjny z przyciskami "Jump-to-row", umożliwiający szybkie przeskakiwanie między sekcjami analitycznymi.
- **Zintegrowana Baza Wiedzy**: Wszystkie panele posiadają teraz sformatowane (Markdown) opisy pomocy, wyjaśniające normy techniczne i wpływ parametrów na instalację.
- **Spójność Kolorystyczna Faz**: Wdrożono stałe mapowanie kolorów dla faz (L1-Żółty, L2-Zielony, L3-Fioletowy) w całym systemie wizualizacji.
#### Naprawiono
- **Nawigacja Kotwicowa**: Rozwiązano problem z niedziałającymi linkami wewnętrznymi poprzez wdrożenie nawigacji opartej na JavaScript `scrollIntoView` i wyłączenie sanityzacji HTML w Grafanie.

### [1.5.0] - 2026-02-20
#### Dodano
- **Pełny Profil Energetyczny**: Rozszerzono zbieranie danych w pętli krótkiej (20s) o 39 parametrów, w tym: Napięcia (fazowe i międzyfazowe), Prądy, Moce na fazach (P, Q, S), Współczynniki mocy (PF), Częstotliwość oraz Asymetrię.
- **Analiza Jakości Energii**: Dodano odczyt i archiwizację współczynnika THD (Total Harmonic Distortion) dla napięć i prądów na wszystkich fazach.
- **Optymalizacja Modbus (Bulk Read)**: Zaimplementowano odczyt grupowy rejestrów, redukując liczbę zapytań Modbus z ponad 40 do zaledwie 2 na każdy cykl licznika, znacząco odciążając sieć i CPU.
- **Nowy Model Danych**: Zaktualizowano tabelę `power_readings` (TimescaleDB) oraz modele Pydantic, zachowując pełną kompatybilność wsteczną dla danych historycznych.
- **Dane Demo**: Zaktualizowano skrypt `seed_demo_data.py`, aby generował bogate dane wysokiej rozdzielczości dla nowych parametrów analitycznych.

### [1.4.3] - 2026-02-18
#### Dodano
- **Nowy Dashboard Inżynierski**: Zaawansowany ekran analityczny dla pojedynczego urządzenia z dynamicznym wyborem (Variables) i analizą trendów wysokiej rozdzielczości.
- **Provisioning V12**: Zastosowano poprawkę kompatybilności dla Grafany v12 (przeniesienie `database` do `jsonData`), rozwiązując problem z komunikatem "No default database configured".
#### Naprawiono
- **Autentykacja Grafany**: Dodano wczytywanie pliku `.env` do usługi Grafana w Docker Compose, co umożliwiło automatyczne logowanie do bazy TimescaleDB z niestandardowym hasłem.
- **UID DataSource**: Wprowadzono stałe identyfikatory UID dla źródeł danych, zapewniając stabilność powiązań w dashboardach po restartach kontenerów.

### [1.4.2] - 2026-02-17
#### Dodano
- **Optymalizacja buildów:** Dodano plik `.dockerignore` dla frontendu, znacząco redukując rozmiar kontekstu budowania.
- **Strona błędu 502:** Wprowadzono czytelną stronę błędu w Nginx informującą o uruchamianiu się backendu.
#### Naprawiono
- **Auto-restart:** Rozwiązano problem z brakiem automatycznego startu frontendu po restarcie hosta (`restart: unless-stopped`).
- **Stabilność Nginx Proxy:** Usprawniono konfigurację proxy (timeouty, regex), eliminując błędy 502 przy wolniejszym starcie backendu.
- **Wersjonowanie bazy:** Przypięto stabilną wersję TimescaleDB (`2.25.0-pg16`) zamiast taga `latest`, zapewniając przewidywalność po aktualizacji.

### [1.4.1] - 2026-02-16
#### Dodano
- **Automatyzacja:** Wprowadzono skrypt `update_system.sh` do bezpiecznych aktualizacji.
- **Konserwacja:** Zunifikowano procedury backupu i aktualizacji w dokumentacji i skryptach.
- **Poprawki:** Naprawiono błędy składni w skrypcie `backup_db.py`.
- **Lokalizacja interfejsu logów**: Pełne tłumaczenie poziomów ważności (Krytyczny, Ostrzeżenie, Informacja) oraz nowych typów zdarzeń (Alarmy, Zmiana konfiguracji) na język polski w Dzienniku Zdarzeń.
- **Precyzja czasu trwania**: Poprawiono formatowanie czasu trwania zdarzeń, uwzględniając sekundy dla lepszej diagnostyki krótkich przerw (np. "5 min 30s").
- **Polonizacja komunikatów systemowych**: Przetłumaczono na język polski błędy połączenia Modbus widoczne w statusach oraz powiadomienia o starcie systemu wysyłane przez komunikatory (Telegram/Email).

### [1.4.0] - 2026-02-14
#### Kamień Milowy: System Dziennika Zdarzeń i Diagnostyki
- **System Events Engine**: Wdrożono silnik rejestrowania zdarzeń systemowych w oparciu o TimescaleDB.
- **Automatyczna Detekcja Awarii**: System wykrywa i loguje przerwy w komunikacji z licznikami (COMM_LOST) oraz ich przywrócenie (COMM_RESTORED).
- **Analityka Przerw**: Funkcja automatycznego obliczania czasu trwania awarii sieciowej i prezentacja w interfejsie.
- **Nowy Moduł UI**: Dedykowana strona "Dziennik Zdarzeń" z listą logów, filtrowaniem ważności (Krytyczny/Informacja) i auto-odświeżaniem.
- **Lokalizacja**: Pełne wsparcie dla języka polskiego w komunikatach diagnostycznych i dzienniku.
- **Polityka Retencji**: Automatyczne czyszczenie logów starszych niż 90 dni dla optymalizacji bazy danych.
#### Naprawiono
- **Nginx API Proxy**: Poprawiono routing dla nowych endpointów diagnostycznych.
- **Database Schema**: Naprawiono błąd ograniczeń klucza głównego w tabelach typu hypertable.

### [1.3.7] - 2026-02-14
#### Dodano
- **Live Connection Status**: System monitoruje stan połączenia z każdym licznikiem w pętli Power Guard (co 20s) i zapisuje go w bazie danych.
- **Visual Status Indicators**: Kolorowe wskaźniki (Online/Stale/Offline) w tabeli ustawień oraz na głównym Dashboardzie.
- **Auto-Refresh UI**: Frontend automatycznie odświeża dane o statusach i konfiguracji co 30 sekund (polling).
- **Error Transparency**: Szczegółowe komunikaty błędów Modbus są teraz widoczne po najechaniu na status Offline.
#### Naprawiono
- **Database Schema Integrity**: Zaktualizowano `init.sql` o pola statusu, zapewniając poprawność nowych instalacji.

### [1.3.6] - 2026-02-09
#### Dodano
- **Meter Edit Functionality**: Pełna obsługa edycji parametrów liczników (Nazwa, IP, Lokalizacja, Parametry Modbus) bezpośrednio z poziomu UI.
- **Hierarchical Sorting**: Wprowadzono inteligentne sortowanie liczników (Lokalizacja > Nazwa) w całej aplikacji.
- **Nginx Proxy Optimization**: Poprawiono konfigurację serwera proxy, aby umożliwić przesyłanie metod HTTP PUT i DELETE.
#### Naprawiono
- **API Routing Consistency**: Zsynchronizowano backendowy model `MeterUpdate` z frontendowym formularzem zarządzania.

### [1.3.5] - 2026-02-09
#### Dodano
- **Automated Backup System**: Dodano skrypt `scripts/backup_db.py` do cyklicznego wykonywania kopii zapasowych bazy danych.
- **Backup Rotation**: Implementacja inteligentnego czyszczenia starych kopii (przechowywanie 5 ostatnich plików).
- **Maintenance Docs**: Rozszerzono README o instrukcje dotyczące bezpieczeństwa danych i eksportu przez SSH.

### [1.3.4] - 2026-02-06
#### Naprawiono
- **Database Schema Consistency**: Naprawiono błąd `column "max_power_15min_kw" does not exist` poprzez aktualizację schematu w `db/init.sql`.
- **Docker Utility Access**: Folder `scripts/` jest teraz kopiowany do obrazu Docker.

### [1.3.3] - 2026-02-05
#### Dodano
- **Self-Healing DB Initialization**: Backend teraz automatycznie wykrywa brak tabel i inicjuje schemat bazy danych przy starcie.
#### Naprawiono
- **Build Context Optimization**: Usunięto przesyłanie niepotrzebnych plików (node_modules) do kontenera podczas budowania.

### [1.3.2] - 2026-02-05
#### Dodano
- **Peak Power Persistence**: System na stałe zapisuje najwyższą odnotowaną moc chwilową (Peak) dla każdego interwału 15-minutowego.
- **KPI Documentation**: Dodano sekcję wyjaśniającą różnice między Energią, Mocą Średnią a Mocą Maksymalną.
- **Export Granularity**: Możliwość wyboru kroku czasowego (15m, 1h, 1d) bezpośrednio w oknie eksportu CSV.
#### Naprawiono
- **CSV Professional Formatting**: Raport CSV zawiera teraz biznesowy nagłówek i podsumowanie okresu.
- **Multi-meter Aggregation**: Naprawiono błąd SQL przy wyborze wielu liczników jednocześnie.

### [1.3.1] - 2026-02-05
#### Naprawiono
- **SQL Reporting**: Naprawiono błąd operatora daty poprzez jawne rzutowanie typów.
- **Energy Calculation**: Przepisano algorytm agregacji na funkcję `LAG()`.
- **Timezone Consistency**: Przejście na "Aware Datetimes" (UTC) w całym backendzie.
- **Stability**: Uodporniono pętlę archiwizacji na błędy odczytu pojedynczych rejestrów.
- **Frontend UX**: Poprawiono wyświetlanie czasu na wykresach.

### [1.3.0] - 2026-02-05
#### Dodano
- Możliwość konfiguracji **Unit ID** oraz **Portu Modbus** bezpośrednio z interfejsu użytkownika.
- Skrypt diagnostyczny `scripts/diagnose_pac3200.py`.
#### Naprawiono
- Krytyczny błąd komunikacji Modbus `IllegalAddress (0x03)` (przesunięcie adresacji o +1).

### [1.2.0] - 2026-02-04
#### Dodano
- Nowa strona **Reports & Export** z funkcją wielokrotnego wyboru liczników.
- **Szybki wybór liczników poprzez zdefiniowane grupy.**
- System eksportu danych do formatu CSV.
- Nawigacja (Navbar) umożliwiająca przełączanie między Dashboardem a Raportami.
#### Naprawiono
- Krytyczne błędy wcięć w warstwie bazy danych.
- Błędy w zapytaniach SQL agregujących dane dla grup.

### [1.1.0] - 2026-02-04
#### Dodano
- Implementacja systemu uwierzytelniania JWT (Backend).
- Ekran logowania (Frontend) z obsługą sesji.
- Nowe tabele w bazie danych: `users`, `app_settings`, `meter_groups`.
#### Naprawiono
- Naprawiono błędy kompatybilności `passlib` z nowymi wersjami `bcrypt`.

## Licencja

Rozpowszechniane na licencji MIT.