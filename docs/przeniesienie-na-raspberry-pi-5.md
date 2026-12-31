# Przeniesienie EnergyMeter na Raspberry Pi 5

Cała historia i ustawienia przechodzą z Raspberry Pi 3B+ na Raspberry Pi 5, na którym działają już ProductionMonitor i ProductionDashboard. Wszystkie polecenia, poza krokami oznaczonymi **[3B+]**, wykonuje się na Pi 5.

Na Pi 3B+ skrypt tylko odczytuje bazę oraz zatrzymuje i uruchamia aplikację. Dane dopisuje tam wyłącznie `cofnij`. Nie ma znaczenia, czy działa tam wersja po `update.sh`, czy starsza: brakujące zmiany w bazie wykonają się na Pi 5. Od teraz do końca okresu rezerwy niczego tam nie aktualizuj, żeby mieć niezmieniony układ do powrotu.

## 1. Przygotowanie

**Pi 3B+ musi być włączone i połączone z Pi 5 siecią.** Jeśli było odłączone:

- Podłącz je z powrotem i sprawdź poniższym poleceniem, że zegar jest zsynchronizowany. Pi 3B+ nie ma własnego zegara, więc po dłuższym czasie bez sieci może zapisywać dane ze złą godziną.
- Do próby i przełączenia wystarczy, że Pi 5 widzi Pi 3B+ przez SSH. Liczniki muszą być dostępne z Pi 5, a z Pi 3B+ dopiero przy powrocie.
- Przerwa w danych nie przeszkadza w przenoszeniu. Zużycie z tego czasu policzy się z pierwszego odczytu na Pi 5, ale bez podziału na kwadranse i bez szczytu mocy.

Sprawdź oba urządzenia (polecenia tylko czytają):

```bash
uname -m; free -h; df -h /; docker info 2>&1 | grep -i "memory limit"; timedatectl | grep synchronized
```

Na Pi 5 potrzebny jest 64-bitowy system (`aarch64`), zsynchronizowany zegar i wolne miejsce: ok. 6 GB na obrazy i budowanie oraz ok. 4 razy tyle, ile zajmuje baza. Rozmiar bazy **[3B+]**:

```bash
docker exec energy_timescaledb psql -U energy -d energy_monitor -c "SELECT pg_size_pretty(pg_database_size('energy_monitor')), (SELECT count(*) FROM meters_config) AS liczniki"
```

Pi 5 musi łączyć się z Pi 3B+ przez SSH bez pytania o hasło (`UŻYTKOWNIK@PI3` zamień na swoje):

```bash
[ -f ~/.ssh/id_ed25519 ] || ssh-keygen -t ed25519 -N "" -f ~/.ssh/id_ed25519
ssh-copy-id UŻYTKOWNIK@PI3
ssh UŻYTKOWNIK@PI3 docker ps
```

## 2. Instalacja na Pi 5

```bash
git clone https://github.com/Krashai/energy-meter.git && cd energy-meter
scp UŻYTKOWNIK@PI3:energy-meter/.env .env
```

W skopiowanym `.env`:

1. Wyłącz powiadomienia na czas próby: zostaw puste `SMTP_HOST=` i `TELEGRAM_BOT_TOKEN=`. Prawdziwe wartości zostają w `.env` na Pi 3B+.
2. Dopisz na końcu:

```env
DATABASE_LOCAL_PORT=5433
API_LOCAL_PORT=8002
GRAFANA_PORT=3003
DATABASE_MEMORY=1GB
DATABASE_MEMORY_LIMIT=1536m
```

`DATABASE_MEMORY` musi być wpisane **przed** pierwszym uruchomieniem, bo baza czyta je tylko raz. Potem:

```bash
./update.sh
```

Instalacja i każde `./update.sh` potrzebują internetu. Próba, przełączenie i powrót już nie, więc w sieci produkcyjnej może go nie być.

Jeśli w skopiowanym `.env` czegoś brakuje, skrypt o to zapyta. Przy haśle bazy wystarczy wtedy Enter, stare nie jest potrzebne.

| Usługa | Port na Pi 5 |
|---|---|
| Interfejs | 5173 (bez zmian) |
| API | 8002, tylko lokalnie |
| Baza | 5433, tylko lokalnie |
| Grafana | 3003 |

`DATABASE_MEMORY_LIMIT` działa tylko wtedy, gdy system obsługuje limity pamięci. Jeśli `docker info` pokazuje „No memory limit support”, dopisz `cgroup_enable=memory` na końcu jedynej linii w `/boot/firmware/cmdline.txt` i uruchom Pi 5 ponownie (zatrzyma to na chwilę wszystkie aplikacje). Bez tego i tak działa `DATABASE_MEMORY`, które ustawia bufor bazy na 256 MB.

## 3. Czy liczniki przyjmą odczyt z dwóch urządzeń

```bash
./przenies.sh liczniki UŻYTKOWNIK@PI3
```

Skrypt otwiera po dwa połączenia do każdego aktywnego licznika i niczego do niego nie zapisuje. Przez kilka sekund może to zakłócić odczyt na Pi 3B+, więc nie uruchamiaj go tuż przed pełnym kwadransem.

- **„Wszystkie liczniki przyjmują…”**: oba urządzenia mogą zbierać dane równolegle.
- **„Nie wszystkie…”**: po próbie zatrzymaj aplikację na Pi 5 (`docker stop energy_monitor_app`), a po przełączeniu nie włączaj jej na Pi 3B+.

## 4. Próba

```bash
./przenies.sh proba UŻYTKOWNIK@PI3
```

Pi 3B+ cały czas zbiera dane. Skrypt kopiuje bazę, porównuje liczbę wierszy i sumę kontrolną każdej tabeli, a dopiero gdy wszystko się zgadza, włącza kopię na Pi 5. Na końcu podaje czas. Jeśli jest dłuższy niż 15–30 minut, nie przełączaj i najpierw wyjaśnij przyczynę.

Sprawdź w `http://ADRES-PI5:5173`: listę liczników, cenę energii, grupy, rozliczenie zamkniętego miesiąca (te same liczby co na Pi 3B+) i to, czy ProductionMonitor i ProductionDashboard działają normalnie. Próbę można powtarzać.

Okres przechowywania danych przechodzi ze starej bazy bez zmian. Jeśli Pi 3B+ trzyma szczegółowe odczyty mocy (`power_readings`) tylko 24 godziny, tak samo będzie na Pi 5. Zmienić może to dopiero nowa migracja, wykonywana przy próbie, przełączeniu i `./update.sh`. Gdy przez ostatnią dobę nie zbierało danych, tabela ma 0 wierszy i to nie jest błąd.

Poprzednia baza Pi 5 zostaje pod nazwą `energy_monitor_before_…`.

Własne dashboardy Grafany nie są w tej bazie. Jeśli takie masz, wyeksportuj je do JSON na Pi 3B+ i zaimportuj na Pi 5.

## 5. Przełączenie

Tuż przed przełączeniem sprawdź w sieci produkcyjnej `date` oraz `timedatectl | grep synchronized`. Bez internetu zegar nie ma skąd wziąć czasu: potrzebny jest wtedy lokalny serwer NTP (`NTP=` w `/etc/systemd/timesyncd.conf`), a na Pi 5 także bateria zegara, żeby godzina przetrwała zanik zasilania.

1. W `.env` na Pi 5 wpisz prawdziwe `SMTP_HOST` i `TELEGRAM_BOT_TOKEN`.
2. Zaraz po pełnym kwadransie uruchom:

   ```bash
   ./przenies.sh przelacz UŻYTKOWNIK@PI3
   ```

   Aplikacja na Pi 3B+ zostaje zatrzymana, kopiowana jest pełna historia i startuje Pi 5. Na pytanie o zastąpienie bazy z próby odpowiedz `t`. Gdy coś się nie uda, skrypt sam uruchamia Pi 3B+ z powrotem.
3. Zmień adres EnergyMeter w reverse proxy (`upstream energy_meter`) i podaj użytkownikom nowy adres.
4. Po najbliższym kwadransie sprawdź, że w raportach pojawił się nowy pomiar.

Zużycie z czasu przerwy nie ginie, bo liczniki liczą dalej i pierwszy odczyt po przerwie je obejmuje. Brakuje tylko podziału na kwadranse i szczytu mocy z tej przerwy.

Aplikacja na Pi 3B+ zostaje zatrzymana, także po restarcie urządzenia. Jej baza leży tam nienaruszona.

### Opcjonalnie: oba urządzenia zbierają dane

Tylko gdy krok 3 wypadł dobrze dla wszystkich liczników. **[3B+]** w katalogu aplikacji zostaw w `.env` puste `SMTP_HOST=` i `TELEGRAM_BOT_TOKEN=` (oryginał zachowaj w bezpiecznym miejscu), a potem:

```bash
docker compose up -d --no-build energy_monitor
```

Bez wyczyszczenia tych pól każde ostrzeżenie przyjdzie dwa razy, bo urządzenia nie wiedzą o sobie nawzajem. Zmiany ustawień i nowe liczniki trzeba wtedy wpisywać na obu.

## 6. Powrót na Pi 3B+

```bash
./przenies.sh cofnij UŻYTKOWNIK@PI3
```

Aplikacja na Pi 5 zostaje zatrzymana, a na Pi 3B+ od razu startuje. Potem skrypt dopisuje tam to, co od przełączenia zebrało Pi 5.

| Dane zebrane na Pi 5 | Po powrocie na Pi 3B+ |
|---|---|
| Zużycie 15-minutowe, odczyty mocy, alarmy, dziennik | dopisane, bez powtórzeń zużycia |
| Pomiary liczników dodanych lub zmienionych na Pi 5 | zostają tylko na Pi 5, skrypt wypisze ich nazwy |
| Zmiany ustawień: cena, grupy, przyłącze, hasła | trzeba wpisać ponownie |

Baza na Pi 5 zostaje bez zmian. Polecenie można powtórzyć, niczego nie zdubluje. Na koniec przywróć adres w reverse proxy oraz, jeśli były wyczyszczone, powiadomienia w `.env` na Pi 3B+ (i `docker compose up -d --no-build energy_monitor`).

Gdy Pi 5 w ogóle nie działa, wystarczy **[3B+]** `docker start energy_monitor_app`. Danych z Pi 5 wtedy nie ma, ale zużycie z całego okresu nadal się zgadza.

## 7. Po 2–4 tygodniach

Zrób kopię bazy z Pi 5 na inny komputer (README, „Kopie zapasowe”). Potem usuń z Pi 5 bazy z prób i pliki kopii. Listę baz pokazuje pierwsze polecenie, drugie powtórz dla każdej `energy_monitor_before_…`:

```bash
docker exec energy_timescaledb psql -U energy -l
docker exec energy_timescaledb psql -U energy -d postgres -c 'DROP DATABASE "energy_monitor_before_DATA"'
rm backups/move_*.sql
```

Pliki `backups/` zawierają zaszyfrowane hasła użytkowników, więc nie wysyłaj ich nikomu.
