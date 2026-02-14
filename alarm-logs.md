# System Logowania Zdarzeń i Alarmów Ciągłości Danych

## 1. Cel Funkcjonalności
System ma na celu informowanie użytkownika o przerwach w pracy systemu, utracie komunikacji z licznikami oraz innych zdarzeniach krytycznych, które mają wpływ na spójność i interpretację danych historycznych.

## 2. Architektura Danych

### Tabela: `system_events`
Tabela w bazie TimescaleDB przechowująca historię zdarzeń.

| Kolumna | Typ | Opis |
| :--- | :--- | :--- |
| `id` | SERIAL | Klucz główny |
| `time` | TIMESTAMPTZ | Czas wystąpienia zdarzenia |
| `source_type` | VARCHAR(20) | `METER` lub `SYSTEM` |
| `source_id` | INT | ID licznika (opcjonalnie) |
| `event_type` | VARCHAR(50) | Kod zdarzenia (np. `COMM_LOST`, `COMM_RESTORED`) |
| `severity` | VARCHAR(10) | `INFO`, `WARNING`, `CRITICAL` |
| `message` | TEXT | Czytelny opis zdarzenia dla użytkownika |
| `duration_sec` | INT | Czas trwania incydentu (wypełniany przy zdarzeniu powrotnym) |

## 3. Logika Wykrywania Zdarzeń

### A. Utrata Komunikacji (Pętla Archiver)
Jeśli pętla archiwizacji (wykonywana co 15 min) napotka błąd odczytu:
1. Sprawdź, czy dla tego licznika istnieje już otwarty alarm `COMM_LOST`.
2. Jeśli nie – utwórz nowy wpis w `system_events` z poziomem `CRITICAL`.
3. Podczas pierwszego udanego odczytu po awarii:
   - Utwórz wpis `COMM_RESTORED`.
   - Oblicz czas trwania przerwy na podstawie różnicy między obecnym `timestamp` a ostatnim poprawnym wpisem w `measurements`.

### B. Restart Systemu (Pętla Main)
Przy każdym starcie aplikacji:
1. Dodaj wpis `SYSTEM_STARTUP` z poziomem `INFO`.
2. Pozwala to odróżnić przerwę wynikającą z awarii sieci od celowego wyłączenia serwera.

## 4. Interfejs Użytkownika (Propozycja)

### Nowa zakładka: "Dziennik Zdarzeń"
- **Tabela zdarzeń:** Sortowana chronologicznie (najnowsze u góry).
- **Filtrowanie:** Po typie zdarzenia, źródle i dacie.
- **Kontekst danych:** Możliwość przejścia z wpisu o błędzie bezpośrednio do wykresu z tego okresu.

## 5. Powiadomienia (Rozszerzenie)
Zintegrowanie z istniejącym `NotificationDispatcher`:
- Wysyłanie e-mail/Telegram tylko dla zdarzeń `CRITICAL` (np. brak komunikacji > 15 min).

## 6. Plan Implementacji (Kolejna Sesja)
1. **SQL:** Utworzenie tabeli `system_events` i ewentualnych widoków pomocniczych.
2. **Backend:** Stworzenie `EventRepository` i integracja z pętlami `power_guard` oraz `archiver`.
3. **Frontend:** Stworzenie nowej strony w React do przeglądania logów.
4. **Cleanup:** Mechanizm retencji (usuwanie logów starszych niż np. 90 dni).
