# Wo der Browser die Daten speichert – und was beim Umbenennen oder Verschieben passiert

Die App speichert alle Prüfungen im **localStorage** des Browsers. Zusätzlich gibt es die von Hand angelegte JSON-Sicherung („Daten-Backup anlegen“). Diese Seite hält fest, wie die Browser den localStorage einer Seite zuordnen. Davon hängt ab, ob die Daten nach dem Umbenennen, Verschieben oder Ersetzen der HTML-Datei noch da sind.

Stand: 1. Dezember 2026.

## Kurzfassung

| Browser | Lokal geöffnete Datei (`file://…`) | Name/Ordner der Datei egal? | Belegt durch |
|---|---|---|---|
| **Chrome** | speichert | **ja** – alle lokalen Dateien teilen sich einen Speicher | eigener Test (Chrome 153) |
| **Edge** | speichert (erwartet) | **ja** (erwartet, gleiche Engine wie Chrome) | nicht selbst getestet |
| **Firefox** | speichert | **nein** – Speicher hängt am genauen Dateipfad | Mozilla-Bugtracker, nicht selbst getestet |
| **Safari** | **möglicherweise gar nicht** | – | WebKit-Änderung von 2016, nicht selbst getestet |
| alle, als **Web-App** (`https://mdl-pruefung.github.io/…`) | speichert | Datei spielt keine Rolle, es zählt die Web-Adresse | – |

**Empfehlung:** Die HTML-Datei nach einem Update unter **gleichem Namen am selben Ort** ersetzen und **vorher ein Daten-Backup anlegen**. Das ist in jedem Browser sicher.

## Einzelheiten

### Chrome (und Edge) – getestet

Test mit Chrome 153 und dauerhaftem Profil:

1. `a/app.html` schreibt einen Wert.
2. `a/app-kopie.html` (anderer Name, gleicher Ordner) sieht den Wert.
3. `b/app.html` (anderer Ordner) sieht den Wert.
4. Nach einem Neustart des Browsers ist der Wert noch da.

`location.origin` ist bei allen lokalen Dateien `file://`. Chrome legt also **einen gemeinsamen Speicher für alle lokal geöffneten HTML-Dateien** an.

Folgen:
- Umbenennen oder Verschieben der Datei schadet nicht.
- **Jede andere lokal geöffnete HTML-Datei kann diese Daten lesen**, auch eine fremde, z. B. ein heruntergeladener Anhang. Für Namen und Noten ist das ein Datenschutzpunkt. Die Web-App ist besser getrennt.
- Mehrere eigene lokale Werkzeuge kommen sich nur nicht in die Quere, solange sie unterschiedliche Schlüssel verwenden. Die App nutzt eigene Präfixe (`muendlichePruefungEnglisch…`).

Edge baut auf derselben Engine (Chromium) auf. Gleiches Verhalten ist zu erwarten, ist aber nicht eigens getestet.

### Firefox – laut Mozilla

Seit **Firefox 92** gilt in Firefox jede einzelne lokale Datei als eigener Ursprung. Zwei Dateien teilen sich den localStorage nicht mehr, auch nicht im selben Ordner. Mozilla hat das als gewolltes Verhalten bestätigt. Gesteuert wird es über die Einstellung `security.fileuri.strict_origin_policy`, die standardmäßig eingeschaltet ist ([Bug 1730419](https://bugzilla.mozilla.org/show_bug.cgi?id=1730419)). Dateien, die schon vor Version 92 geöffnet wurden, behalten ihren alten, ordnerweiten Speicher ([Bug 1746193](https://bugzilla.mozilla.org/show_bug.cgi?id=1746193)).

Folgen:
- **Umbenennen oder Verschieben lässt die App leer erscheinen.** Die Daten sind nicht gelöscht, sie hängen am alten Pfad. Abhilfe: die Datei zurückbenennen bzw. zurücklegen, oder das Daten-Backup einlesen.
- Eine neue Version muss **exakt** denselben Namen und Ort bekommen. Ein vom Browser angehängtes „(1)“ im Dateinamen reicht schon, damit die App leer erscheint.

Hier nicht selbst getestet, weil sich Firefox in der Testumgebung nicht installieren ließ.

### Safari – unklar, wahrscheinlich gesperrt

WebKit hat 2016 eingeführt, dass lokal geöffnete HTML-Dateien **keinen Zugriff auf localStorage** bekommen. Ausnahme: Im Entwickler-Menü ist „Lokale Dateibeschränkungen deaktivieren“ eingeschaltet ([WebKit-Änderung r197858](https://trac.webkit.org/r197858)). Seit Safari 11 berichten Entwickler bei lokal geöffneten Dateien entsprechend von einem `SecurityError` ([Apple Developer Forums](https://developer.apple.com/forums/thread/87778)).

Ein Test mit der WebKit-Engine (WebKitGTK 2.52 unter Linux) zeigte dieses Verbot **nicht**: Gespeichert wurde, gemeinsam für alle lokalen Dateien wie bei Chrome. Die Sperre ist offenbar eine Safari-Einstellung und keine Eigenschaft der Engine. Wie sich das **aktuelle Safari** verhält, ist daher offen. Prüfen lässt es sich mit `src/tests/speichertest_file_url.html`.

Unabhängig davon löscht Safari Website-Daten nach **7 Tagen ohne Nutzung**, wenn die Seite nicht als App installiert ist. Die App warnt darauf bereits.

### Web-App (GitHub Pages)

Wird die App über `https://mdl-pruefung.github.io/englisch/…` genutzt, gehören die Daten zu dieser Web-Adresse. Wo eine heruntergeladene Datei liegt, spielt dann keine Rolle. Web-App und lokal geöffnete Datei haben **getrennte** Speicher und sehen die Daten der jeweils anderen nicht. Übertragen lässt sich nur über das Daten-Backup.

## Selbst prüfen

`src/tests/speichertest_file_url.html` lokal öffnen und den Schritten auf der Seite folgen. Die Seite legt nur einen eigenen Testeintrag an (`speichertest-file-url`) und zeigt:
- ob der Browser bei lokalen Dateien überhaupt speichert,
- ob eine umbenannte oder verschobene Kopie den Eintrag noch sieht,
- ob der Eintrag einen Neustart des Browsers übersteht.

Ergebnisse aus weiteren Browsern bitte in die Tabelle oben eintragen.

## Grundsätzlich

Für Dateien, die direkt von der Festplatte geöffnet werden, schreibt kein Standard vor, wie localStorage sich verhalten muss. Die Browser haben ihr Verhalten in der Vergangenheit schon geändert (siehe MDN zu [`localStorage`](https://developer.mozilla.org/en-US/docs/Web/API/Window/localStorage)). **Das Daten-Backup bleibt deshalb die einzige verlässliche Sicherung.**
