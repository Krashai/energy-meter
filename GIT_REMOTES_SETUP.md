# Konfiguracja Git Remote (PC -> Raspberry Pi)

Ta instrukcja pozwala na szybkie przesyłanie kodu z Twojego PC bezpośrednio na Raspberry Pi przez sieć lokalną, omijając konieczność dostępu do Internetu.

### 1. Dodanie repozytorium zdalnego (Internet)
Jeśli jeszcze go nie masz, dodaj główny serwer (np. GitHub):
```bash
git remote add origin https://github.com/uzytkownik/energy-meter.git
```

### 2. Dodanie Raspberry Pi jako celu lokalnego
Zastąp `<IP_RASPBERRY>` adresem IP swojego urządzenia:
```bash
git remote add raspberry pi@<IP_RASPBERRY>:/home/pi/Work/Projekty/energy-meter
```

### 3. Konfiguracja na Raspberry Pi (Wymagane!)
Aby móc wysyłać kod bezpośrednio do aktywnego brancha bez błędów, wykonaj tę komendę **na Raspberry Pi** (w folderze projektu):
```bash
git config receive.denyCurrentBranch updateInstead
```

### 4. Szybkie przesyłanie zmian
Teraz możesz decydować, gdzie trafia Twój kod:

*   **Wysyłka do chmury (Internet):**
    ```bash
    git push origin master
    ```
*   **Wysyłka na urządzenie (Lokalnie):**
    ```bash
    git push raspberry master
    ```

### 5. Finalizacja na Raspberry Pi
Po wykonaniu `push` na Raspberry, zaloguj się na urządzenie i uruchom skrypt aktualizacyjny, aby przeładować kontenery Docker:
```bash
./update_system.sh
```
