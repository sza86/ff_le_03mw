# F&F LE-03MW (Modbus TCP)

Integracja Home Assistant do lokalnego odczytu danych z licznika **F&F LE-03MW** przez **Modbus TCP**.

Integracja została przygotowana z myślą o konfiguracji z poziomu interfejsu Home Assistant, bez potrzeby używania YAML. Pozwala wybrać odczytywane parametry, ustawić interwał odpytywania oraz w każdej chwili zmienić ustawienia połączenia przez opcję **Skonfiguruj ponownie**.

## Najważniejsze funkcje

- konfiguracja przez UI (`config_flow`),
- test połączenia podczas dodawania urządzenia,
- wybór odczytywanych sensorów podczas instalacji i później w opcjach,
- zmiana parametrów połączenia bez ręcznej edycji plików,
- odczyt blokowy Modbus dla mniejszego obciążenia połączenia,
- automatyczny fallback `input` / `holding` dla kompatybilności z różnymi bramkami,
- usuwanie odznaczonych encji z rejestru encji po zmianie konfiguracji.

## Obsługiwane dane

Integracja obsługuje m.in.:

- napięcia L1 / L2 / L3,
- częstotliwość,
- prądy L1 / L2 / L3,
- moc czynną, bierną i pozorną,
- współczynnik mocy,
- energię czynną i bierną,
- wartości całkowite oraz per-faza.

Dokładny zakres encji zależy od listy sensorów wybranych podczas konfiguracji.

## Wymagania

Do działania integracji potrzebne są:

- licznik **F&F LE-03MW**,
- bramka **TCP ↔ RS485** lub inne połączenie udostępniające licznik po Modbus TCP,
- poprawnie ustawiony adres Modbus (`unit_id`) urządzenia,
- działający dostęp sieciowy z Home Assistant do bramki.

## Instalacja

### HACS

1. Dodaj repozytorium jako własne repozytorium integracji w HACS.
2. Zainstaluj integrację **F&F LE-03MW (Modbus TCP)**.
3. Uruchom ponownie Home Assistant.
4. Przejdź do **Ustawienia → Urządzenia i usługi → Dodaj integrację**.
5. Wyszukaj **F&F LE-03MW (Modbus TCP)**.

### Instalacja ręczna

1. Pobierz zawartość repozytorium.
2. Skopiuj folder:

   `custom_components/ff_le_03mw`

   do katalogu:

   `config/custom_components/`

3. Uruchom ponownie Home Assistant.
4. Dodaj integrację z poziomu **Ustawienia → Urządzenia i usługi**.

## Konfiguracja

Podczas pierwszego uruchomienia podajesz:

- **adres IP** bramki,
- **port TCP**,
- **Unit ID / adres Modbus**,
- **nazwę urządzenia**,
- listę odczytywanych sensorów,
- **interwał odczytu**,
- **timeout połączenia**.

Po zapisaniu integracja utworzy encje dla wybranych parametrów.

## Zmiana ustawień po instalacji

Integracja wspiera dwa tryby późniejszej zmiany konfiguracji:

- **Opcje** — zmiana listy sensorów, interwału i timeoutu,
- **Skonfiguruj ponownie** — zmiana adresu IP, portu, `unit_id` i nazwy urządzenia.

## Uwagi eksploatacyjne

- Im więcej sensorów wybierzesz, tym większe obciążenie łącza i dłuższy czas pełnego cyklu odczytu.
- W przypadku problemów z odpowiedzią Modbus sprawdź najpierw adres IP, port, `unit_id` oraz ustawienia samej bramki TCP ↔ RS485.
- Integracja działa lokalnie i nie wymaga zewnętrznej chmury.

## Struktura repozytorium

```text
custom_components/ff_le_03mw/
├── __init__.py
├── manifest.json
├── config_flow.py
├── coordinator.py
├── modbus_client.py
├── sensor.py
├── strings.json
├── translations/
│   ├── en.json
│   └── pl.json
└── brand/
    ├── icon.png
    └── logo.png
```

## Licencja

Projekt jest udostępniany na podstawie **licencji niestandardowej** dołączonej do repozytorium.

Najważniejsze założenia:

- dozwolone jest użycie prywatne, edukacyjne i testowe,
- zabroniona jest sprzedaż,
- zabronione jest wykorzystanie komercyjne bez zgody autora,
- zabroniona jest redystrybucja komercyjna bez zgody autora.

Pełna treść znajduje się w pliku `LICENSE`.
