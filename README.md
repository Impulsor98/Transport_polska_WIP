# Transport Polska

Interaktywna mapa pasażerskich linii kolejowych, metra, tramwajów, autobusów, FlixBusa, PKS Polonus i Neobusa w Polsce, z prawdziwym przebiegiem tras.

## Co potrafi

- wyszukiwanie stacji, przystanków, linii i lotnisk
- trasy z rozkładu: najszybsza, najtańsza, bez IC, z najmniejszą liczbą przesiadek
- orientacyjne ceny biletów
- „Dokąd dojadę”: zasięg podróży w wybranym czasie
- pociągi na żywo według rozkładu
- opóźnienia i odwołania pociągów oraz FlixBusa przy odjazdach i na trasie (patrz niżej)
- ulubione trasy, przebyte trasy, kilometry i odznaki
- jasne i ciemne tło oraz prosta mapa bez krajobrazu

Rozkład kolejowy obejmuje okres **29.12.2026 – 28.01.2027**. Później godziny mogą być nieaktualne.

## Uruchomienie

To zwykła strona bez instalacji i bez serwera aplikacji. Wystarczy otworzyć `index.html` w przeglądarce albo uruchomić prosty serwer:

```bash
python3 -m http.server 8000
```

Na GitHub Pages: **Settings → Pages → Deploy from a branch → main, / (root)**.

Ulubione i przebyte trasy zapisują się w przeglądarce.

## Opóźnienia

`narzedzia/opoznienia/pobierz.js` pobiera dane PKP PLK (Otwarte Dane Kolejowe, opracowanie [Mikołaj Kuranowski](https://mkuran.pl/gtfs/), CC BY 4.0), dopasowuje je do `trains.js` i zapisuje mały plik. Mapa odświeża go co 2 minuty, a danych starszych niż 90 minut nie używa. Główne źródło miewa przerwy, nawet godzinne; po 6 minutach bez nowych danych program bierze zapasowe (gtfs.kasznia.net). Gdy stoją oba, mapa podaje, z której godziny są dane.

FlixBus ma osobne źródło (GTFS-Realtime, ODbL). Kursy rozpoznaje tabela `narzedzia/opoznienia/flixkursy.json`; po każdej zmianie `flixrj.js` trzeba ją zbudować od nowa skryptem `narzedzia/flix/kursy.py`.

Komunikacja miejska: `narzedzia/opoznienia/miasta.js` łączy dane na żywo przewoźników z rozkładem mapy po linii, położeniu przystanków i godzinie. Każde miasto to osobny plik `m/klucz.json`; mapa pobiera go dopiero, gdy pokazuje kurs z tego miasta. Próba jednego miasta: `node narzedzia/opoznienia/miasta.js . krakow`.

- **Lokalnie:** `mkdir -p live && node narzedzia/opoznienia/pobierz.js trains.js live/opoznienia.json` (z miastami: przed `node` dopisz `MAPA=. MINUTY=1`), potem otwórz mapę przez `http://localhost:8000`.
- **GitHub Pages:** plik przygotowuje `.github/workflows/opoznienia.yml` i zapisuje w gałęzi `live`. Jedno uruchomienie pracuje prawie 3 godziny i co 3 minuty sprawdza, czy są nowe dane; następne czeka w kolejce. Wymaga publicznego repozytorium. Zatrzymanie: **Actions → Opóźnienia pociągów → Disable workflow**.
- **Mapa w Claude:** nie może pobierać danych z zewnątrz, więc opóźnień nie pokazuje.

## Pliki

| Plik | Zawartość |
|---|---|
| `index.html`, `app.js` | strona i cały kod mapy |
| `data.js`, `trains.js`, `prices.js` | sieć kolejowa, rozkład, cenniki |
| `trams.js`, `tramrj.js` | tramwaje i metro |
| `flix.js`, `flixrj.js` | FlixBus, PKS Polonus (`pol`; dokłada go `narzedzia/pol/polonus.py`) i Neobus (`neo`; `narzedzia/neo/neo.py`, uruchamiane po nim) |
| `packs.js`, `bus/` | autobusy, doczytywane po zbliżeniu |
| `woda/`, `las/`, `szczegoly.js`, `woj.js` | wody, lasy i parki, lotniska, województwa |
| `narzedzia/` | skrypty robocze, które przygotowały dane |
| `testy/` | testy w przeglądarce (Playwright) |

Po każdej zmianie plików `.js` trzeba uruchomić `python3 narzedzia/wersje.py index.html_bez_wersji`: dopisuje numery wersji, dzięki którym przeglądarka nie miesza starych plików z nowymi.

Skrypty w `narzedzia/` i `testy/` zawierają ścieżki z komputera, na którym powstały, i nie zawierają pobranych danych źródłowych. Przed użyciem trzeba je dostosować.

## Dane

Pełna lista źródeł i licencji: [DANE.md](DANE.md). Położenia i mapa: © autorzy [OpenStreetMap](https://www.openstreetmap.org/copyright).

To projekt prywatny, niepowiązany z żadnym przewoźnikiem. Przed podróżą sprawdź rozkład i cenę u przewoźnika.
