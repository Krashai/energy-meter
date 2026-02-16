# Przemysłowy Monitor Energii

Nowoczesne, skonteneryzowane (Docker) rozwiązanie do monitorowania zużycia energii elektrycznej w przemyśle poprzez protokół **Modbus TCP**. System oparty na **FastAPI**, **React** oraz bazie **TimescaleDB**.

Aplikacja umożliwia podgląd w czasie rzeczywistym, archiwizację danych historycznych, kalkulację kosztów oraz generowanie raportów zbiorczych dla grup liczników (np. całych linii produkcyjnych).

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.11+-blue.svg)
![React](https://img.shields.io/badge/react-18-blue.svg)
![Docker](https://img.shields.io/badge/docker-compose-green.svg)

## 🚀 Kluczowe Funkcje

*   **Monitorowanie w Czasie Rzeczywistym:** Ciągłe odpytywanie liczników o moc czynną (kW) w celu wykrywania szczytów i anomalii.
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

## 🛠️ Stos Technologiczny

*   **Frontend:** React (Vite), Bootstrap 5, Recharts.
*   **Backend:** Python 3.11, FastAPI, Asyncio (pętle asynchroniczne).
*   **Baza Danych:** TimescaleDB (rozszerzenie PostgreSQL dla danych szeregowych).
*   **Komunikacja:** Modbus TCP (zoptymalizowany pod liczniki Siemens PAC3200 i kompatybilne).
*   **Infrastruktura:** Docker & Docker Compose.

## 📦 Szybki Start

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

## 🍓 Wdrożenie na Raspberry Pi (Industrial)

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
    W razie problemów z routingiem w sieciach przemysłowych, odkomentuj `network_mode: host` w pliku `docker-compose.yml` dla usługi `energy_monitor`.

## 🧪 Dane Demonstracyjne (Seeding)

Jeśli nie masz podłączonych fizycznych liczników, możesz wypełnić bazę realistycznymi danymi testowymi.

Uruchom skrypt generujący dane wewnątrz kontenera backendu:

```bash
# Tworzy 5 wirtualnych liczników i generuje dla nich historię z ostatnich 7 dni.
docker exec -it energy_monitor_app python scripts/seed_full_demo.py
```

Po wykonaniu tej komendy odśwież stronę. Zobaczysz gotowe liczniki i dane na wykresach.

## 📐 Architektura Systemu

Backend działa w modelu asynchronicznym:

1.  **API Server (FastAPI):** Obsługuje żądania z frontendu (raporty, CRUD).
2.  **Power Guard Loop:** Działa co 2 sekundy. Odczytuje moc chwilową (kW) do szybkich alertów.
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

## 📊 Interpretacja Wyników (KPI)

Zrozumienie poniższych trzech wskaźników jest kluczowe dla poprawnego zarządzania energią i unikania kar umownych.

*   **Energia (kWh)**: Skumulowana ilość zużytej energii elektrycznej w danym czasie. Jest to podstawa do wszystkich rozliczeń kosztowych i fakturowania.
*   **Moc Średnia (kW)**: Średnie obciążenie sieci wyliczone dla wybranego interwału czasowego (np. 15 minut). Jest to kluczowy wskaźnik do monitorowania **mocy umownej**. Przekroczenie limitu mocy średniej w oknach 15-minutowych skutkuje wysokimi karami od dostawcy energii.
*   **Moc Maksymalna (kW)**: Najwyższa odnotowana wartość mocy w wybranym okresie. Pozwala ocenić obciążenie szczytowe infrastruktury technicznej (transformatory, kable) i zapobiegać awariom sieci lub zadziałaniu zabezpieczeń.

## 🗺️ Plan Rozwoju (Roadmap)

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

## 🔐 Uwierzytelnianie (Security)

Aplikacja wykorzystuje w pełni lokalny system uwierzytelniania, zoptymalizowany pod kątem pracy w izolowanych sieciach przemysłowych (offline).

*   **Mechanizm:** JSON Web Tokens (JWT) z algorytmem HS256.
*   **Haszowanie haseł:** Bcrypt (lokalne).
*   **Domyślne poświadczenia:**
    *   Login: `admin`
    *   Hasło: `admin123`
*   **Sesja:** Token jest przechowywany w `LocalStorage` i wygasa po 7 dniach.

### 🔑 Jak zmienić hasło?
Ze względów bezpieczeństwa należy zmienić domyślne hasło administratora. Możesz to zrobić za pomocą przygotowanego skryptu narzędziowego wewnątrz kontenera:

1.  Upewnij się, że kontenery działają (`docker-compose up -d`).
2.  Uruchom poniższą komendę (zamień `nowe_haslo` na swoje hasło):
    ```bash
    docker exec -it energy_monitor_app python scripts/change_password.py admin nowe_haslo
    ```
3.  Po wykonaniu komendy wyloguj się i zaloguj ponownie w przeglądarce.

## 💾 Kopie Zapasowe (Backup)

Bezpieczeństwo danych historycznych jest priorytetem. System oferuje dwa sposoby wykonywania kopii zapasowych bazy danych TimescaleDB.

### 1. Automatyczny Backup Lokalny (na Raspberry Pi)
W folderze `scripts/` znajduje się skrypt `backup_db.py`, który wykonuje pełny zrzut bazy danych do folderu `backups/` na hoście. 

**Funkcje skryptu:**
*   Tworzy plik `.sql` z timestampem.
*   **Rotacja kopii:** Automatycznie przechowuje tylko **5 najnowszych plików**, usuwając starsze, aby oszczędzać miejsce na karcie SD.

**Ręczne uruchomienie:**
```bash
python scripts/backup_db.py
```

**Automatyzacja (Cron):**
Aby Raspberry Pi robiło kopię automatycznie codziennie o 03:00 w nocy:
1.  Otwórz edytor cron: `crontab -e`
2.  Dodaj linię (dostosuj ścieżkę do projektu):
    ```bash
    0 3 * * * cd /home/pi/energy-meter && /usr/bin/python3 scripts/backup_db.py >> /home/pi/energy-meter/backups/backup.log 2>&1
    ```

### 2. Eksport przez SSH prosto na Twój PC
Jeśli chcesz pobrać kopię bazy danych bezpośrednio na swój komputer (omijając zapis na karcie SD Raspberry), wykonaj poniższą komendę w terminalu swojego komputera:

```powershell
# PowerShell / CMD / Bash na Twoim PC
ssh [użytkownik]@[adres-ip-raspberry] "docker exec -T energy_timescaledb pg_dump -U energy energy_monitor" > backup_produkcyjny.sql
```
*Pamiętaj o zastąpieniu danych logowania oraz adresu IP.*

## 📜 Changelog

### [1.4.1] - 2026-02-16
#### Dodano
- **Lokalizacja interfejsu logów**: Pełne tłumaczenie poziomów ważności (Krytyczny, Ostrzeżenie, Informacja) oraz nowych typów zdarzeń (Alarmy, Zmiana konfiguracji) na język polski w Dzienniku Zdarzeń.
- **Precyzja czasu trwania**: Poprawiono formatowanie czasu trwania zdarzeń, uwzględniając sekundy dla lepszej diagnostyki krótkich przerw (np. "5 min 30s").
- **Polonizacja komunikatów systemowych**: Przetłumaczono na język polski błędy połączenia Modbus widoczne w statusach oraz powiadomienia o starcie systemu wysyłane przez komunikatory (Telegram/Email).

### [1.4.0] - 2026-02-14
#### ⭐ Kamień Milowy: System Dziennika Zdarzeń i Diagnostyki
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
- **Visual Status Indicators**: Kolorowe wskaźniki (Online/Stale/Offline) w tabeli ustawień oraz na głównym Dashboardzie (ikony emoji).
- **Auto-Refresh UI**: Frontend automatycznie odświeża dane o statusach i konfiguracji co 30 sekund (polling).
- **Error Transparency**: Szczegółowe komunikaty błędów Modbus są teraz widoczne po najechaniu na status Offline.
#### Naprawiono
- **Database Schema Integrity**: Zaktualizowano `init.sql` o pola statusu, zapewniając poprawność nowych instalacji.

### [1.3.6] - 2026-02-09
#### Dodano
- **Meter Edit Functionality**: Pełna obsługa edycji parametrów liczników (Nazwa, IP, Lokalizacja, Parametry Modbus) bezpośrednio z poziomu UI.
- **Hierarchical Sorting**: Wprowadzono inteligentne sortowanie liczników (Lokalizacja > Nazwa) w całej aplikacji, co ułatwia pracę przy dużej liczbie urządzeń.
- **Nginx Proxy Optimization**: Poprawiono konfigurację serwera proxy, aby umożliwić przesyłanie metod HTTP PUT i DELETE (naprawa błędu 405).
#### Naprawiono
- **API Routing Consistency**: Zsynchronizowano backendowy model `MeterUpdate` z frontendowym formularzem zarządzania.

### [1.3.5] - 2026-02-09
#### Dodano
- **Automated Backup System**: Dodano skrypt `scripts/backup_db.py` do cyklicznego wykonywania kopii zapasowych bazy danych.
- **Backup Rotation**: Implementacja inteligentnego czyszczenia starych kopii (przechowywanie 5 ostatnich plików).
- **Maintenance Docs**: Rozszerzono README o instrukcje dotyczące bezpieczeństwa danych i eksportu przez SSH.

### [1.3.4] - 2026-02-06
#### Naprawiono
- **Database Schema Consistency**: Naprawiono błąd `column "max_power_15min_kw" does not exist` poprzez aktualizację schematu w `db/init.sql`. Poprawka umożliwia poprawne działanie systemu "Peak Power Persistence" wprowadzonego w wersji 1.3.2.
- **Docker Utility Access**: Folder `scripts/` jest teraz kopiowany do obrazu Docker, co umożliwia uruchamianie narzędzi diagnostycznych (np. zmiana hasła, wymuszenie archiwizacji) bezpośrednio w kontenerze.

### [1.3.3] - 2026-02-05
#### Dodano
- **Self-Healing DB Initialization**: Backend teraz automatycznie wykrywa brak tabel i inicjuje schemat bazy danych przy starcie. Gwarantuje to poprawne wdrożenie na Raspberry Pi niezależnie od zachowania silnika Docker.
#### Naprawiono
- **Build Context Optimization**: Usunięto przesyłanie niepotrzebnych plików (node_modules) do kontenera podczas budowania, co skraca czas instalacji na RPI o 90%.

### [1.3.2] - 2026-02-05
#### Dodano
- **Peak Power Persistence**: System teraz na stałe zapisuje najwyższą odnotowaną moc chwilową (Peak) dla każdego interwału 15-minutowego w archiwum.
- **KPI Documentation**: Dodano sekcję wyjaśniającą różnice między Energią, Mocą Średnią a Mocą Maksymalną.
- **Export Granularity**: Możliwość wyboru kroku czasowego (15m, 1h, 1d) bezpośrednio w oknie eksportu CSV.
#### Naprawiono
- **CSV Professional Formatting**: Raport CSV zawiera teraz biznesowy nagłówek, podsumowanie okresu oraz poprawne polskie znaki (UTF-8 BOM).
- **Multi-meter Aggregation**: Naprawiono błąd SQL, który powodował nierealne wartości mocy przy wyborze wielu liczników jednocześnie (zastosowano PARTITION BY).
- **Data Consistency**: Ujednolicono logikę obliczeń między Dashboardem a raportami CSV.

### [1.3.1] - 2026-02-05
#### Naprawiono
- **SQL Reporting**: Naprawiono błąd operatora daty poprzez jawne rzutowanie typów (`::timestamptz`).
- **Energy Calculation**: Przepisano algorytm agregacji na funkcję `LAG()`, co umożliwia poprawne wyliczanie zużycia (delta) przy małej ilości danych.
- **Timezone Consistency**: Przejście na "Aware Datetimes" (UTC) w całym backendzie, eliminując błędy przesunięcia czasu.
- **Stability**: Uodporniono pętlę archiwizacji na błędy odczytu pojedynczych rejestrów (opcjonalne pola w modelu Measurement).
- **Frontend UX**: Poprawiono wyświetlanie czasu na wykresach – teraz automatycznie uwzględnia strefę czasową użytkownika.

### [1.3.0] - 2026-02-05
#### Dodano
- Możliwość konfiguracji **Unit ID** oraz **Portu Modbus** bezpośrednio z interfejsu użytkownika (formularz dodawania licznika).
- Skrypt diagnostyczny `scripts/diagnose_pac3200.py` do automatycznego wykrywania parametrów komunikacji z urządzeniami fizycznymi.
#### Naprawiono
- Krytyczny błąd komunikacji Modbus `IllegalAddress (0x03)` poprzez dostosowanie adresacji rejestrów do urządzeń fizycznych (przesunięcie +1 względem standardowej mapy).
- Poprawiono adresy rejestrów energii w `pac3200_registers.py` dla lepszej kompatybilności z rzeczywistymi licznikami Siemens PAC3200.

### [1.2.0] - 2026-02-04
#### Dodano
- Nowa strona **Reports & Export** z funkcją wielokrotnego wyboru liczników.
- **Szybki wybór liczników poprzez zdefiniowane grupy (One-click selection).**
- System eksportu danych do formatu CSV (zoptymalizowany pod polski Excel).
- Szybkie zakresy dat (Presets) dla łatwiejszego generowania raportów okresowych.
- Nawigacja (Navbar) umożliwiająca łatwe przełączanie między Dashboardem a Raportami.
- Pełna weryfikacja typów TypeScript we frontendzie.
#### Naprawiono
- Krytyczne błędy wcięć w warstwie bazy danych (`repository.py`).
- Błędy w zapytaniach SQL agregujących dane dla grup.
- Brakujące pliki konfiguracyjne TypeScript (`tsconfig.json`).

### [1.1.0] - 2026-02-04
#### Dodano
- Implementacja systemu uwierzytelniania JWT (Backend).
- Ekran logowania (Frontend) z obsługą sesji.
- Nowe tabele w bazie danych: `users`, `app_settings`, `meter_groups`.
- Walidacja tokenów w zapytaniach API (Authorization Header).
- Automatyczne testy integracyjne dla modułu Auth.
#### Naprawiono
- Naprawiono błędy kompatybilności `passlib` z nowymi wersjami `bcrypt` (wymuszono wersję 3.1.7).
- Poprawiono konfigurację proxy Vite dla środowiska Docker.

## 🖥️ Instrukcja Obsługi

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

## 📜 Licencja

Rozpowszechniane na licencji MIT.