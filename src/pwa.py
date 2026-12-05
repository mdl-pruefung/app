"""Baut docs/ für GitHub Pages:
  docs/index.html                 Startseite für das Kollegium (Web-App und Dateien zum Herunterladen)
  docs/kollegium/<stufe>/         Web-App Kollegium (alles eingebettet, läuft offline)
  docs/dateien/*.html             HTML-Dateien Kollegium (ohne Internet, z. B. für Teams)
  docs/<stufe>/                   Web-App persönlich (Christoph) – bisherige Adressen, damit die Apps auf dem iPad weiterlaufen
  docs/persoenlich/index.html     Startseite persönlich
  docs/persoenlich/dateien/*.html HTML-Dateien persönlich
Jede Stufe ist eine eigene Home-Bildschirm-App mit eigenem Speicher.
"""
import hashlib, json, os
from PIL import Image, ImageDraw, ImageFont

DIRS = {"sek1": "sek1", "ef": "ef", "q": "q"}
LABEL = {"sek1": "Sek I", "ef": "EF", "q": "Q"}
SHORT = {"sek1": "Sek I mdl.", "ef": "EF mdl.", "q": "Q mdl."}
BLUE = (31, 70, 168)
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

def icon(path, size, label):
    img = Image.new("RGB", (size, size), BLUE)      # iOS rundet die Ecken selbst ab
    d = ImageDraw.Draw(img)
    f = ImageFont.truetype(FONT, int(size * (0.30 if len(label) > 2 else 0.40)))
    w = d.textlength(label, font=f)
    d.text(((size - w) / 2, size * 0.24), label, font=f, fill="white")
    f2 = ImageFont.truetype(FONT, int(size * 0.11))
    sub = "mdl. Prüfung"
    w2 = d.textlength(sub, font=f2)
    d.text(((size - w2) / 2, size * 0.68), sub, font=f2, fill=(220, 228, 250))
    img.save(path)

def head(variant, title):
    return ('<!doctype html><html lang="de"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
            '<link rel="manifest" href="manifest.webmanifest">'
            '<link rel="apple-touch-icon" href="icon-180.png">'
            '<meta name="apple-mobile-web-app-capable" content="yes">'
            '<meta name="mobile-web-app-capable" content="yes">'
            f'<meta name="apple-mobile-web-app-title" content="{SHORT[variant]}">'
            '<meta name="theme-color" content="#1f46a8">'
            '</head><body>')

SW = """// Service Worker: App sofort aus dem Speicher des Geräts starten (offline), im Hintergrund nach einer neuen Version sehen
const BASE = "mdl-__B__-", CACHE = BASE + "__V__";   // je Fassung und Stufe eigene Zwischenspeicher – alle liegen unter derselben Adresse
const FILES = ["./", "./index.html", "./manifest.webmanifest", "./icon-180.png", "./icon-192.png", "./icon-512.png"];
self.addEventListener("install", e => { e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES)).then(() => self.skipWaiting())); });
self.addEventListener("activate", e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith(BASE) && k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim())); });
async function refresh(req, cached) {
  try {
    const res = await fetch(req.url, { cache: "no-store", credentials: "same-origin" });   // Navigationsanfragen lassen sich nicht direkt wiederverwenden
    if (!res || !res.ok) return;
    const c = await caches.open(CACHE);
    const isPage = req.mode === "navigate" || /\\/(index\\.html)?$/.test(new URL(req.url).pathname);
    if (isPage && cached) {
      const [a, b] = await Promise.all([res.clone().text(), cached.clone().text()]);
      if (a === b) return;
      await c.put(req.url, res);
      const all = await self.clients.matchAll();
      all.forEach(cl => cl.postMessage({ type: "updated" }));
    } else await c.put(req.url, res);
  } catch (e) { /* offline – kein Problem */ }
}
// Seite meldet beim Start ihre Version; liegt im Speicher schon eine neuere, Bescheid geben
self.addEventListener("message", e => {
  if (!e.data || e.data.type !== "hello") return;
  e.waitUntil((async () => {
    const r = (await caches.match("./")) || (await caches.match("./index.html")); if (!r) return;
    const m = /const BUILD = "([^"]+)"/.exec(await r.text());
    if (m && m[1] !== e.data.build && e.source) e.source.postMessage({ type: "updated" });
  })());
});
self.addEventListener("fetch", e => {
  const req = e.request;
  if (req.method !== "GET" || new URL(req.url).origin !== location.origin) return;
  e.respondWith((async () => {
    const cached = await caches.match(req, { ignoreSearch: true });
    if (cached) { e.waitUntil(refresh(req, cached.clone())); return cached; }   // Kopie vor der Auslieferung – der Inhalt lässt sich nur einmal lesen
    try { const res = await fetch(req); if (res && res.ok) { const c = await caches.open(CACHE); c.put(req, res.clone()); } return res; }
    catch (err) { return (await caches.match("./index.html")) || Response.error(); }
  })());
});
"""

PAGE = """<!doctype html><html lang="de"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>__TITLE__</title>
<style>
:root { --paper:#f5f6f8; --sheet:#fff; --ink:#1c2233; --muted:#5d6478; --line:#d6dae4; --blue:#1f46a8; }
@media (prefers-color-scheme: dark) { :root { --paper:#12151d; --sheet:#1a1f2b; --ink:#e6e9f2; --muted:#a0a7ba; --line:#2e3546; --blue:#7d9cf0; } }
* { box-sizing: border-box; }
body { margin:0; background:var(--paper); color:var(--ink); font:16px/1.5 -apple-system, "Segoe UI", system-ui, sans-serif; }
main { max-width: 42rem; margin: 0 auto; padding: 2rem 16px 3rem; display: grid; gap: 1.1rem; }
h1 { font-size: 1.5rem; margin: 0; }
h2 { font-size: 1.1rem; margin: .8rem 0 0; }
.apps { display: grid; gap: .75rem; }
a.app { display: flex; justify-content: space-between; align-items: center; gap: 1rem; padding: 1rem 1.1rem; border: 1px solid var(--line); border-radius: 12px; background: var(--sheet); color: var(--ink); text-decoration: none; font-weight: 700; font-size: 1.15rem; }
a.app:hover { border-color: var(--blue); }
a.app span { color: var(--blue); }
.files { display: flex; flex-wrap: wrap; gap: .5rem; }
a.file { padding: .5rem .8rem; border: 1px solid var(--blue); border-radius: 8px; color: var(--blue); text-decoration: none; font-weight: 600; }
.note { color: var(--muted); font-size: .92rem; margin: 0; }
.tag { display:inline-block; font-size:.75rem; font-weight:700; color:var(--blue); border:1px solid var(--blue); border-radius:999px; padding:.05rem .5rem; vertical-align:middle; }
ol, ul { margin: 0; padding-left: 1.2rem; color: var(--muted); font-size: .92rem; }
</style></head><body><main>
<h1>Mündliche Kommunikationsprüfung__TAG__</h1>
<p class="note">Bewertung nach den Rastern des Landes NRW für die modernen Fremdsprachen – Sek I, EF und Q-Phase.</p>
<h2>Als Web-App (iPad und Laptop)</h2>
<div class="apps">__APPS__</div>
<p class="note"><b>iPad:</b> einmal mit Internet öffnen, dann in Safari „Teilen“ → „Zum Home-Bildschirm“. Ab dann nur noch über das Symbol öffnen – die App läuft auch ohne Internet und holt sich neue Versionen von selbst.</p>
<p class="note"><b>Laptop:</b> am besten in Chrome oder Edge öffnen und über das Symbol „App installieren“ in der Adresszeile als App ablegen (Mac mit Safari: „Ablage“ → „Zum Dock hinzufügen“). Nach dem ersten Öffnen geht es auch ohne Internet.</p>
<h2>Als Datei (ohne Internet)</h2>
<div class="files">__FILES__</div>
<p class="note">Die Datei speichern und per Doppelklick im Browser öffnen. Sie wird nicht von selbst aktualisiert – neue Versionen gibt es immer hier.</p>
<h2>Gut zu wissen</h2>
<ul>
<li>Alle Namen und Bewertungen bleiben auf dem jeweiligen Gerät, im jeweiligen Browser. Hier liegt nur das Programm.</li>
<li>Web-App und Datei haben getrennte Speicher. Zum Umziehen in der alten Fassung „Daten-Backup anlegen“ und in der neuen „Sicherung wiederherstellen“.</li>
<li>Nicht im privaten Fenster bzw. Inkognito-Modus verwenden – dort sind alle Eingaben nach dem Schließen weg.</li>
<li><b>Firefox</b> speichert für jede HTML-Datei getrennt (je Ordner und Dateiname). Eine neue Version deshalb unter demselben Namen an dieselbe Stelle speichern und die alte damit ersetzen – sonst erscheinen die bisherigen Prüfungen scheinbar leer. Im Zweifel vorher „Daten-Backup anlegen“.</li>
</ul>
</main></body></html>
"""


def landing(apps, files, tag):
    a = "".join(f'<a class="app" href="{href}">{label} <span>öffnen →</span></a>' for href, label in apps)
    f = "".join(f'<a class="file" href="{href}" download>{label}</a>' for href, label in files)
    return (PAGE.replace("__TITLE__", "Mündliche Kommunikationsprüfung – Bewertung" + (" (persönlich)" if tag else ""))
                .replace("__TAG__", f' <span class="tag">{tag}</span>' if tag else "").replace("__APPS__", a).replace("__FILES__", f))


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f: f.write(text)


def build_site(out, build, variants, editions, offline_name):
    os.makedirs(out, exist_ok=True)
    open(os.path.join(out, ".nojekyll"), "w").close()
    # Adressen: Kollegium unter kollegium/<stufe>/, persönlich unter <stufe>/ (wie bisher)
    app_dir = {"kollegium": lambda v: os.path.join("kollegium", DIRS[v]), "persoenlich": lambda v: DIRS[v]}
    file_dir = {"kollegium": "dateien", "persoenlich": os.path.join("persoenlich", "dateien")}
    for ed in editions:
        for v, info in variants.items():
            d = os.path.join(out, app_dir[ed](v)); os.makedirs(d, exist_ok=True)
            title = f'{info["stufe"]} – Bewertung mdl. Prüfung'
            page = build(v, ed, pwa=True, skeleton=head(v, title))
            ver = hashlib.sha256(page.encode("utf-8")).hexdigest()[:10]
            assert page.count('const BUILD = "__BUILD__"') == 1
            page = page.replace('const BUILD = "__BUILD__"', f'const BUILD = "{ver}"')
            write(os.path.join(d, "index.html"), page)
            base = ("k-" if ed == "kollegium" else "") + v     # persönlich: Name wie bisher, damit nichts doppelt liegt
            write(os.path.join(d, "sw.js"), SW.replace("__B__", base).replace("__V__", ver))
            man = {"name": title, "short_name": SHORT[v], "id": f"./?app={v}", "start_url": "./", "scope": "./",
                   "display": "standalone", "orientation": "landscape", "background_color": "#f5f6f8", "theme_color": "#1f46a8", "lang": "de",
                   "icons": [{"src": "icon-192.png", "sizes": "192x192", "type": "image/png"}, {"src": "icon-512.png", "sizes": "512x512", "type": "image/png"}]}
            write(os.path.join(d, "manifest.webmanifest"), json.dumps(man, ensure_ascii=False, indent=1))
            for s in (180, 192, 512): icon(os.path.join(d, f"icon-{s}.png"), s, LABEL[v])
            off = build(v, ed)
            write(os.path.join(out, file_dir[ed], offline_name(v, ed)), off)
            print(ed, v, f"Web-App {len(page)//1024} KB ({ver}), Datei {len(off)//1024} KB")
    names = {"sek1": "Sek I", "ef": "EF", "q": "Q-Phase"}
    write(os.path.join(out, "index.html"), landing(
        [(f"kollegium/{DIRS[v]}/", names[v]) for v in variants],
        [(f"dateien/{offline_name(v, 'kollegium')}", f"{names[v]} (Datei)") for v in variants], ""))
    write(os.path.join(out, "persoenlich", "index.html"), landing(
        [(f"../{DIRS[v]}/", names[v]) for v in variants],
        [(f"dateien/{offline_name(v, 'persoenlich')}", f"{names[v]} (Datei)") for v in variants], "persönlich"))
