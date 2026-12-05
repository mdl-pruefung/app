# Bewertung mündlicher Kommunikationsprüfungen (moderne Fremdsprachen)

Web-App zur Bewertung mündlicher Kommunikationsprüfungen (Sek I, EF, Q-Phase).
Alle Namen und Bewertungen bleiben auf dem jeweiligen Gerät – hier liegt nur das Programm.

## Zwei Fassungen aus einer Quelle

| | Kollegium | persönlich (Christoph) |
|---|---|---|
| Web-App | [mdl-pruefung.github.io/app/](https://mdl-pruefung.github.io/app/) → `kollegium/sek1/`, `kollegium/ef/`, `kollegium/q/` | `…/app/sek1/`, `ef/`, `q/` |
| HTML-Dateien | `docs/dateien/` (auch auf der Startseite zum Herunterladen) | `docs/persoenlich/dateien/` |
| Inhalt | alle gemeinsamen Funktionen | zusätzlich alles zwischen den PRIVAT-Markierungen |

- Beide Fassungen entstehen aus `src/app.src.html`. Was alle betrifft, steht dort normal; was nur Christoph betrifft, steht zwischen
  `<!--PRIVAT--> … <!--/PRIVAT-->` (HTML) bzw. `/*PRIVAT*/ … /*/PRIVAT*/` (JavaScript) und fehlt in der Kollegiumsfassung.
- `python3 src/assemble.py` baut `docs/` komplett neu – Web-Apps und HTML-Dateien beider Fassungen haben damit immer denselben Stand.
- `python3 src/assemble.py <ordner>` schreibt nur die sechs HTML-Dateien in einen Ordner.

## Speicher und Abwärtskompatibilität

- Daten liegen im Browser (localStorage), getrennt je Stufe. HTML-Dateien und Kollegiums-Web-App nutzen dieselben Schlüssel wie die Teams-Datei 1.x; die persönliche Web-App die der früheren Beta.
- **Firefox** trennt den Speicher je HTML-Datei (je Pfad: Ordner + Dateiname). Wird eine neue Version unter anderem Namen oder an anderer Stelle gespeichert, sieht sie die bisherigen Prüfungen nicht. Neue Version deshalb unter demselben Namen an dieselbe Stelle legen (alte ersetzen) oder über Daten-Backup / Sicherung wiederherstellen umziehen. Chrome und Edge teilen den Speicher aller lokal geöffneten HTML-Dateien.
- Sicherungen (`Gesamtsicherung_…json`, `Klassensicherung_…`/`Kurssicherung_…json`), Prüfungspläne (`Pruefungsplan_…json`) und Zeitraster (`Zeitraster_…json`) werden **am Inhalt** erkannt, nicht am Dateinamen. Dateinamen dürfen sich ändern; das Format im Inneren nur erweitern (`BACKUP_FORMAT` nur erhöhen, wenn ältere Versionen eine Sicherung nicht mehr richtig lesen könnten). Alte und neue Fassungen lesen die Dateien der jeweils anderen (getestet mit Q-Phase-Daten der Fassung vom 30.11.2026).

## Ordner

- `docs/` – veröffentlicht über GitHub Pages
- `src/` – Quelltext, Bauskripte, Bibliotheken, Bogenvorlagen (`tpl/`)
- `src/tests/` – Playwright-Tests (`generalprobe.js` + `generalprobe_pruefen.py` je Stufe)
