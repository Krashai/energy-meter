---
name: verify
description: Sprawdza zmianę w EnergyMeter przez zbudowanie i uruchomienie całej aplikacji na danych testowych, a potem próbę jej zepsucia. Użyj po każdej zmianie w kodzie, schemacie bazy, konfiguracji lub skryptach, przed commitem albo zgłoszeniem, że coś działa.
user-invocable: true
---

# Weryfikacja zmiany

Dowodem jest wynik uruchomienia, nie przeczytany kod.

## Zasady

- Tylko środowisko `energy-verify`. Nie łącz się z prawdziwymi licznikami, bazą, SMTP ani Telegramem i nie uruchamiaj `docker compose up` ani `update.sh` w katalogu działającej instalacji.
- Nie uruchamiaj `scripts/diagnose_pac3200.py` ani `scripts/verify_meter_data.py`: mają wpisane adresy prawdziwych urządzeń.
- Nie wypisuj zawartości `.env` ani `backups/`.
- Nie usuwaj, nie pomijaj i nie osłabiaj testów, żeby przeszły.

## 1. Zbuduj i uruchom

Obejrzyj zmianę (`git status`, `git diff master...HEAD`, `git diff`) i zapisz, co ma działać inaczej. Potem:

```bash
KEEP=1 tests/e2e/verify.sh
```

Trwa ok. 3 minuty: buduje obrazy, startuje pusty stos z trzema symulowanymi licznikami (sprawny, przeciążony, zawieszony), po czym uruchamia pytest, vitest i `tests/e2e/smoke.py`. Ostatnia linia to `RESULT: PASS` lub `RESULT: FAIL`. `KEEP=1` zostawia stos do dalszych prób:

| Co | Gdzie |
|----|-------|
| Interfejs i API przez nginx | http://127.0.0.1:15173/energy/ (`admin` / `admin123`) |
| Grafana | http://127.0.0.1:13000 (`admin` / `admin`) |
| Baza | `docker exec energy_verify_timescaledb psql -U energy -d energy_monitor` |
| Logi | `docker logs energy_verify_app` |

Jeśli build nie ma dostępu do sieci, bo stoi za proxy, podaj dodatkowy plik compose w `VERIFY_COMPOSE_EXTRA`.

Zmiany w interfejsie obejrzyj dodatkowo w przeglądarce, bo smoke test ich nie klika.

## 2. Spróbuj zepsuć zmianę

Użyj zmienionej funkcji tak jak użytkownik, a potem sprawdź to, co jej dotyczy:

- **Puste:** brak liczników, brak danych w okresie, pusta nazwa, pusta grupa.
- **Błędne:** zły typ, zły adres IP, daty odwrócone lub bez strefy, nieistniejące id, brak tokenu.
- **Bardzo duże:** rok danych co 15 minut, id powyżej 2^31, nazwa powyżej 50 znaków.
- **Powtórzone:** ta sama akcja drugi raz, podwójne kliknięcie.
- **Przerwane:** `docker kill energy_verify_app`, `docker restart energy_verify_timescaledb`, zatrzymanie symulatora `energy_verify_meter_ok` w trakcie.
- **Czas:** granica kwadransa i doby, czas polski a UTC.

Po każdej próbie sprawdź trzy rzeczy: odpowiedź (błąd użytkownika to 4xx, nie 500), stan bazy oraz to, czy pętle nadal działają (`power_guard_cycle_complete` w logach, brak `*_loop_error`).

## 3. Gdy coś nie działa

1. Znajdź przyczynę, zanim zmienisz kod.
2. Dodaj test w `tests/regression/` (jeden plik na błąd) i zobacz, że nie przechodzi.
3. Napraw i uruchom go ponownie. Podczas poprawek wystarczy sam ten test, na stosie z `KEEP=1`:

   ```bash
   DATABASE_HOST=127.0.0.1 DATABASE_PORT=15432 DATABASE_PASSWORD=verify_only \
     .venv-verify/bin/python -m pytest tests/regression/test_nazwa.py
   ```

4. Osobny commit na każdy błąd, razem z testem.
5. Jeśli naprawa wymaga zmiany API, schematu bazy lub architektury, opisz ją i zapytaj.

Na koniec uruchom całe `tests/e2e/verify.sh` bez `KEEP`. Buduje wszystko od nowa i sprząta. Po przerwaniu sprząta `tests/e2e/verify.sh down`.

## 4. Zaraportuj

- Najpierw wynik: działa albo nie działa.
- Tabela **co sprawdzone / komenda / wynik**, tylko z tym, co naprawdę uruchomiono.
- Znalezione błędy: objaw, przyczyna, commit i test.
- **Czego nie udało się zweryfikować i dlaczego.** Zawsze należą tu fizyczne liczniki, prawdziwy SMTP i Telegram oraz Raspberry Pi, bo to środowisko ich nie ma.
