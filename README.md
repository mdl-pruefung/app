# Bewertung mündliche Prüfung Englisch

Web-App zur Bewertung mündlicher Kommunikationsprüfungen (Sek I, EF, Q-Phase).
Alle Namen und Bewertungen bleiben auf dem jeweiligen Gerät – hier liegt nur das Programm.

## Zwei Fassungen aus einer Quelle

| | Kollegium | persönlich (Christoph) |
|---|---|---|
| Web-App | `…/englisch/` → `kollegium/sek1/`, `kollegium/ef/`, `kollegium/q/` | `…/englisch/sek1/`, `ef/`, `q/` (bisherige Adressen) |
| HTML-Dateien | `docs/dateien/` (auch auf der Startseite zum Herunterladen) | `docs/persoenlich/dateien/` |
| Inhalt | alle gemeinsamen Funktionen | zusätzlich alles zwischen den PRIVAT-Markierungen |

- Beide Fassungen entstehen aus `src/app.src.html`. Was alle betrifft, steht dort normal; was nur Christoph betrifft, steht zwischen
  `<!--PRIVAT--> … <!--/PRIVAT-->` (HTML) bzw. `/*PRIVAT*/ … /*/PRIVAT*/` (JavaScript) und fehlt in der Kollegiumsfassung.
- `python3 src/assemble.py` baut `docs/` komplett neu – Web-Apps und HTML-Dateien beider Fassungen haben damit immer denselben Stand.
- `python3 src/assemble.py <ordner>` schreibt nur die sechs HTML-Dateien in einen Ordner.

## Ordner

- `docs/` – veröffentlicht über GitHub Pages
- `src/` – Quelltext, Bauskripte, Bibliotheken, Bogenvorlagen (`tpl/`)
- `src/tests/` – Playwright-Tests (`generalprobe.js` + `generalprobe_pruefen.py` je Stufe)
