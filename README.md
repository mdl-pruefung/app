# Bewertung mündlicher Kommunikationsprüfungen (moderne Fremdsprachen)

Web-App zur Bewertung mündlicher Kommunikationsprüfungen (Sek I, EF, Q-Phase).
Alle Namen und Bewertungen bleiben auf dem jeweiligen Gerät – hier liegt nur das Programm.

## Web-App

- [mdl-pruefung.github.io/app/](https://mdl-pruefung.github.io/app/) → `kollegium/sek1/`, `kollegium/ef/`, `kollegium/q/` (Adressen bleiben so, damit installierte Apps weiterlaufen).
- Quelle ist `src/app.src.html`; `python3 src/assemble.py` baut `docs/` komplett neu.
- Die HTML-Dateien (ohne Internet) werden seit 5.12.2026 nicht mehr verteilt; `python3 src/assemble.py <ordner>` erzeugt sie bei Bedarf (Tests, Notfall). Der Firefox-Hinweis unten betrifft nur noch ältere Dateien, z. B. die frühere Teams-Datei.

## Speicher und Abwärtskompatibilität

- Daten liegen im Browser (localStorage), getrennt je Stufe. HTML-Dateien und Web-App nutzen dieselben Schlüssel wie die Teams-Datei 1.x.
- **Firefox** trennt den Speicher je HTML-Datei (je Pfad: Ordner + Dateiname). Wird eine neue Version unter anderem Namen oder an anderer Stelle gespeichert, sieht sie die bisherigen Prüfungen nicht. Neue Version deshalb unter demselben Namen an dieselbe Stelle legen (alte ersetzen) oder über Daten-Backup / Sicherung wiederherstellen umziehen. Chrome und Edge teilen den Speicher aller lokal geöffneten HTML-Dateien.
- Sicherungen (`Gesamtsicherung_…json`, `Klassensicherung_…`/`Kurssicherung_…json`), Prüfungspläne (`Pruefungsplan_…json`) und Zeitraster (`Zeitraster_…json`) werden **am Inhalt** erkannt, nicht am Dateinamen. Dateinamen dürfen sich ändern; das Format im Inneren nur erweitern (`BACKUP_FORMAT` nur erhöhen, wenn ältere Versionen eine Sicherung nicht mehr richtig lesen könnten). Alte und neue Fassungen lesen die Dateien der jeweils anderen (getestet mit Q-Phase-Daten der Fassung vom 30.11.2026).

## Ordner

- `docs/` – veröffentlicht über GitHub Pages
- `src/` – Quelltext, Bauskripte, Bibliotheken, Bogenvorlagen (`tpl/`)
- `src/tests/` – Playwright-Tests (`generalprobe.js` + `generalprobe_pruefen.py` je Stufe)
