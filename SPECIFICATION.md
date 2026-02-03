# ENERGY-GUARD - Specyfikacja Techniczna

## 1. Cel Projektu
Budowa systemu monitorowania energii i Strażnika Mocy (Power Guard) zastępującego system Erconet.
Platforma: Linux / Docker.

## 2. Stos Technologiczny
- Język: Python 3.10+ (Asyncio)
- Protokół: Modbus TCP (biblioteka `pymodbus` v3.x)
- Baza: PostgreSQL + TimescaleDB
- Konteneryzacja: Docker Compose

## 3. Architektura (Critical Rules)
- System działa w dwóch pętlach:
  A. Pętla Szybka (15-30s): Odczyt TYLKO mocy chwilowej -> Strażnik Mocy.
  B. Pętla Wolna (15 min): Odczyt liczników energii -> Zapis do DB (Billing).
- Dane z liczników PAC3200 są w formacie Float32 Big Endian.
- Obsługa błędów: Awaria jednego licznika NIE MOŻE zatrzymać pętli.

## 4. Konwencje Kodu
- Type hinting we wszystkich funkcjach.
- Logowanie zdarzeń (moduł `logging`) zamiast `print`.
- Konfiguracja w pliku `.env` lub `config.yaml`.