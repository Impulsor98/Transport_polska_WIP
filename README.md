# Transport Polska

Interaktywna mapa pasażerskich linii kolejowych, metra, tramwajów, autobusów i FlixBusa w Polsce, z prawdziwym przebiegiem tras.

## Co potrafi

- wyszukiwanie stacji, przystanków, linii i lotnisk
- trasy z rozkładu: najszybsza, najtańsza, bez IC, z najmniejszą liczbą przesiadek
- orientacyjne ceny biletów
- „Dokąd dojadę”: zasięg podróży w wybranym czasie
- pociągi na żywo według rozkładu (bez opóźnień)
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

## Pliki

| Plik | Zawartość |
|---|---|
| `index.html`, `app.js` | strona i cały kod mapy |
| `data.js`, `trains.js`, `prices.js` | sieć kolejowa, rozkład, cenniki |
| `trams.js`, `tramrj.js` | tramwaje i metro |
| `flix.js`, `flixrj.js` | FlixBus |
| `packs.js`, `bus/` | autobusy, doczytywane po zbliżeniu |
| `woda/`, `las/`, `szczegoly.js`, `woj.js` | wody, lasy i parki, lotniska, województwa |
| `narzedzia/` | skrypty robocze, które przygotowały dane |
| `testy/` | testy w przeglądarce (Playwright) |

Skrypty w `narzedzia/` i `testy/` zawierają ścieżki z komputera, na którym powstały, i nie zawierają pobranych danych źródłowych. Przed użyciem trzeba je dostosować.

## Dane

Pełna lista źródeł i licencji: [DANE.md](DANE.md). Położenia i mapa: © autorzy [OpenStreetMap](https://www.openstreetmap.org/copyright).

To projekt prywatny, niepowiązany z żadnym przewoźnikiem. Przed podróżą sprawdź rozkład i cenę u przewoźnika.
