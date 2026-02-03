# Energy Monitor - Power Guard System

System monitoringu energii elektrycznej i ochrony przed przekroczeniem mocy umownej dla zakładu przemysłowego.

## 📋 Opis

Energy Monitor to asynchroniczny system backend napisany w Pythonie, który:

1. **Power Guard (Strażnik Mocy)** - monitoruje moc chwilową w czasie rzeczywistym (co 15-30s) i ostrzega przed przekroczeniem mocy umownej
2. **Archiwizacja** - zapisuje odczyty liczników energii co 15 minut dla celów rozliczeniowych

### Główne funkcje

- 🔌 Komunikacja Modbus TCP z licznikami Siemens PAC3200
- ⚡ Algorytm predykcji przekroczenia mocy
- 📊 Baza danych TimescaleDB do przechowywania szeregów czasowych
- 📧 Powiadomienia Email i Telegram
- 📈 Widoki SQL dla Grafana

## 🛠️ Stos Technologiczny

- **Python 3.10+** z asyncio
- **pymodbus** - komunikacja Modbus TCP
- **PostgreSQL + TimescaleDB** - baza danych
- **asyncpg** - asynchroniczny driver PostgreSQL
- **pydantic** - walidacja konfiguracji
- **structlog** - structured logging
- **Docker Compose** - konteneryzacja

## 🚀 Szybki Start

### Wymagania

- Docker i Docker Compose
- Python 3.10+ (do developmentu lokalnego)

### Instalacja

1. **Sklonuj repozytorium:**
```bash
git clone <repository-url>
cd EnergyMeter
```

2. **Skopiuj i skonfiguruj zmienne środowiskowe:**
```bash
cp .env.example .env
# Edytuj .env z własnymi ustawieniami
```

3. **Uruchom z Docker Compose:**
```bash
docker compose up -d
```

4. **Dodaj liczniki do bazy danych:**
```sql
INSERT INTO meters_config (ip_address, name, location, contracted_power_kw) VALUES
    ('192.168.1.101', 'PAC3200-01', 'Hala Produkcyjna A', 150.00),
    ('192.168.1.102', 'PAC3200-02', 'Hala Produkcyjna B', 200.00),
    ('192.168.1.103', 'PAC3200-03', 'Magazyn', 75.00);
```

5. **Zrestartuj aplikację:**
```bash
docker compose restart energy_monitor
```

## ⚙️ Konfiguracja

### Zmienne środowiskowe

| Zmienna | Opis | Domyślna |
|---------|------|----------|
| `DATABASE_HOST` | Host bazy danych | localhost |
| `DATABASE_PORT` | Port bazy danych | 5432 |
| `DATABASE_NAME` | Nazwa bazy | energy_monitor |
| `DATABASE_USER` | Użytkownik | energy |
| `DATABASE_PASSWORD` | Hasło | - |
| `POWER_GUARD_INTERVAL_SECONDS` | Interwał Power Guard | 20 |
| `POWER_GUARD_WARNING_THRESHOLD` | Próg ostrzeżenia (0-1) | 0.90 |
| `POWER_GUARD_CRITICAL_THRESHOLD` | Próg krytyczny (0-1) | 0.95 |
| `TELEGRAM_BOT_TOKEN` | Token bota Telegram | - |
| `TELEGRAM_CHAT_ID` | ID czatu Telegram | - |
| `SMTP_HOST` | Serwer SMTP | - |
| `SMTP_PORT` | Port SMTP | 587 |
| `SMTP_USER` | Użytkownik SMTP | - |
| `SMTP_PASSWORD` | Hasło SMTP | - |

## 📊 Algorytm Power Guard

```
1. Pobierz aktualną moc P_chwilowa
2. Oblicz czas do końca 15-minutowego okna: t_left
3. Oblicz energię już zużytą w oknie: E_used
4. Prognoza: E_forecast = E_used + (P_chwilowa × t_left)
5. Jeśli E_forecast > P_zamówiona × 0.25h → ALARM
```

## 📁 Struktura Projektu

```
EnergyMeter/
├── docker-compose.yml      # Orkiestracja kontenerów
├── Dockerfile              # Obraz aplikacji
├── requirements.txt        # Zależności Python
├── .env.example            # Przykładowa konfiguracja
├── db/
│   └── init.sql            # Schemat bazy danych
└── src/
    ├── main.py             # Punkt wejścia
    ├── config.py           # Konfiguracja
    ├── models.py           # Modele danych
    ├── logging_config.py   # Konfiguracja logowania
    ├── modbus/
    │   ├── pac3200_registers.py  # Mapa rejestrów PAC3200
    │   └── client.py             # Klient Modbus TCP
    ├── database/
    │   ├── connection.py   # Pool połączeń
    │   └── repository.py   # Repozytoria danych
    ├── loops/
    │   ├── power_guard.py  # Pętla Strażnika Mocy
    │   └── archiver.py     # Pętla Archiwizacji
    └── notifications/
        ├── email.py        # Powiadomienia email
        ├── telegram.py     # Powiadomienia Telegram
        └── dispatcher.py   # Dyspozycja alertów
```

## 📈 Integracja z Grafana

System udostępnia widoki SQL dla Grafany:

### v_live_status
Aktualny status wszystkich liczników:
```sql
SELECT * FROM v_live_status;
```

### v_daily_energy_cost
Dzienny koszt energii:
```sql
SELECT * FROM v_daily_energy_cost WHERE day >= NOW() - INTERVAL '7 days';
```

### v_15min_power_profile
Profil mocy 15-minutowy:
```sql
SELECT * FROM v_15min_power_profile WHERE time >= NOW() - INTERVAL '24 hours';
```

## 🔧 Rozwój

### Uruchomienie lokalne

```bash
# Utwórz środowisko wirtualne
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac

# Zainstaluj zależności
pip install -r requirements.txt

# Uruchom bazę danych
docker compose up -d timescaledb

# Uruchom aplikację
python -m src.main
```

### Testy

```bash
pip install -e ".[dev]"
pytest tests/
```

## 📝 Licencja

MIT License
