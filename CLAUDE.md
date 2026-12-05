# Hinweise für Claude

- Repo `mdl-pruefung/app` (bis 5.12.2026 `englisch`), veröffentlicht unter https://mdl-pruefung.github.io/app/ – für alle modernen Fremdsprachen, nicht nur Englisch. Interne Speichernamen enthalten weiter „Englisch“ und bleiben so.

- **Eine Quelle, zwei Fassungen.** Änderungen nur in `src/app.src.html`, danach `python3 src/assemble.py` (baut `docs/` neu, beide Fassungen). `docs/` nie von Hand ändern.
  - Funktion für alle: normal einbauen.
  - Funktion nur für Christoph (z. B. Notenexport in seinen OneDrive-Ordner `Schule/Eingang` für das Notenlisten-Add-in): zwischen `<!--PRIVAT-->…<!--/PRIVAT-->` bzw. `/*PRIVAT*/…/*/PRIVAT*/`; im Code steht zusätzlich die Konstante `PRIVAT`.
- **Adressen nicht ändern:** persönliche Web-App unter `docs/sek1|ef|q/` (dort liegen Christophs Daten auf dem iPad), Kollegium unter `docs/kollegium/…`, Startseite `docs/index.html` ist die des Kollegiums.
- **Speicher (localStorage) nicht ändern:** persönliche Web-App `…beta.`-Schlüssel (frühere Beta), alle anderen Ausgaben die Schlüssel der Teams-Datei 1.x. Service-Worker-Caches je Fassung getrennt (`mdl-<stufe>-…` bzw. `mdl-k-<stufe>-…`).
- **Abwärtskompatibel bleiben:** Mit älteren HTML-Dateien wurden schon echte Prüfungen gemacht (u. a. Q-Phase). Sicherungen, Prüfungspläne und Zeitraster (JSON) werden am Inhalt erkannt, nicht am Dateinamen – Format nur erweitern, nie umbauen; nach Änderungen alt ↔ neu gegenseitig einlesen testen.
- **Firefox** trennt den Speicher je HTML-Datei (Pfad); neue Version also unter demselben Namen an dieselbe Stelle (siehe README).
- Nie „Beta“ nennen. Die App sendet nie Daten (an niemanden); Export nur als Datei.
- Vor dem Veröffentlichen: `python3 src/assemble.py /tmp/test`, dann `node src/tests/generalprobe.js <html aus /tmp/test> <sek1|ef|q> <ordner>` und `python3 src/tests/generalprobe_pruefen.py <ordner> <stufe>` für alle drei Stufen; bei Web-App-Änderungen `node src/tests/pw_pwa.js docs 8790`; außerdem `node src/tests/hilfe.js docs 8793` und `node src/tests/fenster.js docs 8791` (absoluter oder relativer Pfad auf `docs`).
- Verteilt wird nur noch die Web-App. HTML-Dateien (`python3 src/assemble.py <ordner>`) nur noch für Tests und auf ausdrücklichen Wunsch.
- **Anleitung:** `docs/anleitung.pdf` (veröffentlicht, auf den Startseiten verlinkt) und `anleitung/Anleitung.docx` (Vorlage) – Christoph pflegt sie auch selbst; vor Änderungen die aktuelle docx aus dem Repo nehmen, nach Änderungen beide ersetzen. Die Startseiten enthalten bewusst nur einen Satz (App installieren statt im Browser-Tab nutzen) und den Link zur Anleitung.
- Gesamtsystem (Notenlisten, Add-in, Schnittstellen): Repo `CT89324/toolsForSchool`, v. a. `SCHNITTSTELLEN.md` §3 und `IDEEN.md` Abschnitt F.
- **In-App-Hilfe** (Knopf „Hilfe“, Seitenleiste): Inhalt in `HELP` in `src/app.src.html`. Knopfnamen stehen dort wörtlich – wer Beschriftungen ändert, passt die Hilfe mit an. Kein F1, keine Englisch-Fachbegriffe.
- **Mehrere Fenster:** Das zuletzt geöffnete Fenster übernimmt (Web Locks + BroadcastChannel), das vorige speichert und zeigt „In einem anderen Fenster geöffnet“.
- **Absehbar:** Zweitprüfer:innen entfallen möglicherweise ersatzlos. Dann wären „Prüfungsplan teilen“ überflüssig und die Nachbesprechung eher ein „Finalisieren der Bewertung“ – erst umbauen, wenn Christoph es bestätigt.
- **App-Symbol:** `icon_svg()` in `src/pwa.py` (Glas-Sprechblase mit Flaggen E/F/S, darunter die Stufe), umgerechnet mit `rsvg-convert`. Name unter dem Symbol: `SHORT` („mdl. KP Sek1“ usw.). Französisch und Spanisch nutzen dieselben Apps und Notengrenzen wie Englisch.
