"""Baut docs/ für GitHub Pages:
  docs/index.html                 Startseite für das Kollegium (Web-App und Dateien zum Herunterladen)
  docs/kollegium/<stufe>/         Web-App Kollegium (alles eingebettet, läuft offline)
  docs/<stufe>/                   Web-App persönlich (Christoph) – bisherige Adressen, damit die Apps auf dem iPad weiterlaufen
  docs/persoenlich/index.html     Startseite persönlich
Jede Stufe ist eine eigene Home-Bildschirm-App mit eigenem Speicher.
"""
import hashlib, json, os, subprocess

DIRS = {"sek1": "sek1", "ef": "ef", "q": "q"}
LABEL = {"sek1": "Sek I", "ef": "EF", "q": "Q"}
SHORT = {"sek1": "mdl. KP Sek1", "ef": "mdl. KP EF", "q": "mdl. KP Q"}
# App-Symbol: Glas-Sprechblase mit den Flaggen der drei Sprachen (E, F, S), darunter die Stufe.
# Gezeichnet als SVG, umgerechnet mit rsvg-convert (librsvg). iOS rundet die Ecken selbst ab.
FLAG = {
    "en": '<rect width="60" height="30" fill="#012169"/><path d="M0,0 L60,30 M60,0 L0,30" stroke="#fff" stroke-width="6"/>'
          '<path d="M0,0 L60,30 M60,0 L0,30" stroke="#C8102E" stroke-width="2.4"/><path d="M30,0 V30 M0,15 H60" stroke="#fff" stroke-width="10"/>'
          '<path d="M30,0 V30 M0,15 H60" stroke="#C8102E" stroke-width="6"/>',
    "fr": '<rect width="20" height="30" fill="#002654"/><rect x="20" width="20" height="30" fill="#fff"/><rect x="40" width="20" height="30" fill="#CE1126"/>',
    "es": '<rect width="60" height="30" fill="#AA151B"/><rect y="7.5" width="60" height="15" fill="#F1BF00"/>',
}
BUBBLE = "M96,60 H416 a40,40 0 0 1 40,40 V276 a40,40 0 0 1 -40,40 H196 L120,382 L136,316 H96 a40,40 0 0 1 -40,-40 V100 a40,40 0 0 1 40,-40 Z"

def icon_svg(label):
    flags = ""
    w, h, gap, y = 118, 80, 12, 148
    x0 = 256 - (3 * w + 2 * gap) / 2
    for i, k in enumerate(("en", "fr", "es")):
        x = x0 + i * (w + gap)
        flags += (f'<clipPath id="f{i}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="9"/></clipPath>'
                  f'<g clip-path="url(#f{i})"><svg x="{x}" y="{y}" width="{w}" height="{h}" viewBox="0 0 60 30" preserveAspectRatio="xMidYMid slice">{FLAG[k]}</svg></g>'
                  f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="9" fill="none" stroke="#fff" stroke-opacity=".9" stroke-width="3"/>')
    fs = 112 if len(label) <= 2 else 92
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512"><defs>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#4f7cf0"/><stop offset=".55" stop-color="#2148b5"/><stop offset="1" stop-color="#132c7a"/></linearGradient>
<radialGradient id="hl" cx=".22" cy=".12" r=".7"><stop offset="0" stop-color="#fff" stop-opacity=".45"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>
<linearGradient id="gloss" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".35"/><stop offset=".4" stop-color="#fff" stop-opacity=".04"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<linearGradient id="rim" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".95"/><stop offset=".5" stop-color="#fff" stop-opacity=".45"/><stop offset="1" stop-color="#fff" stop-opacity=".85"/></linearGradient>
<filter id="sh" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur in="SourceAlpha" stdDeviation="10"/><feOffset dy="10"/><feComponentTransfer><feFuncA type="linear" slope=".35"/></feComponentTransfer><feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge></filter>
</defs>
<rect width="512" height="512" fill="url(#bg)"/><rect width="512" height="512" fill="url(#hl)"/>
<g filter="url(#sh)"><path d="{BUBBLE}" fill="#fff" fill-opacity=".22"/></g>{flags}
<path d="{BUBBLE}" fill="url(#gloss)"/><path d="{BUBBLE}" fill="none" stroke="url(#rim)" stroke-width="10" stroke-linejoin="round"/>
<text x="300" y="462" text-anchor="middle" font-family="DejaVu Sans" font-weight="bold" font-size="{fs}" fill="#fff" fill-opacity=".96">{label}</text></svg>'''

def icon(path, size, label):
    subprocess.run(["rsvg-convert", "-w", str(size), "-h", str(size), "-o", path], input=icon_svg(label).encode("utf-8"), check=True)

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
<p class="note">Bewertung nach den Rastern für die modernen Fremdsprachen – Sek I, EF und Q-Phase.</p>
<h2>App wählen</h2>
<p class="note">Die App bitte installieren (Laptop) bzw. zum Home-Bildschirm hinzufügen (iPad) und nur darüber öffnen – nicht einfach im Browser-Tab verwenden. Wie das geht, steht in der Anleitung unten.</p>
<div class="apps">__APPS__</div>
<h2>Anleitung</h2>
<p><a class="file" href="__PDF__" target="_blank" rel="noopener">Anleitung und Hinweise (PDF)</a></p>
<p class="note">Einrichtung auf Laptop und iPad, Datensicherung und Hinweise zur Nutzung.</p>
</main></body></html>
"""


def landing(apps, tag, pdf):
    a = "".join(f'<a class="app" href="{href}">{label} <span>öffnen →</span></a>' for href, label in apps)
    return (PAGE.replace("__TITLE__", "Mündliche Kommunikationsprüfung – Bewertung" + (" (persönlich)" if tag else ""))
                .replace("__TAG__", f' <span class="tag">{tag}</span>' if tag else "").replace("__APPS__", a).replace("__PDF__", pdf))


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f: f.write(text)


def build_site(out, build, variants, editions, offline_name):
    os.makedirs(out, exist_ok=True)
    # docs/anleitung.pdf wird nicht gebaut, sondern direkt gepflegt (Vorlage: anleitung/Anleitung.docx)
    assert os.path.exists(os.path.join(out, "anleitung.pdf")), "docs/anleitung.pdf fehlt"
    open(os.path.join(out, ".nojekyll"), "w").close()
    # Adressen: Kollegium unter kollegium/<stufe>/, persönlich unter <stufe>/ (wie bisher)
    app_dir = {"kollegium": lambda v: os.path.join("kollegium", DIRS[v]), "persoenlich": lambda v: DIRS[v]}
    for ed in editions:
        for v, info in variants.items():
            d = os.path.join(out, app_dir[ed](v)); os.makedirs(d, exist_ok=True)
            title = f'{info["stufe"]} – Bewertung mdl. Prüfung'
            page = build(v, ed, pwa=True, skeleton=head(v, title))
            ver = hashlib.sha256((page + icon_svg(LABEL[v])).encode("utf-8")).hexdigest()[:10]   # neues Symbol = neue Version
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
            print(ed, v, f"Web-App {len(page)//1024} KB ({ver})")
    names = {"sek1": "Sek I", "ef": "EF", "q": "Q-Phase"}
    write(os.path.join(out, "index.html"), landing(
        [(f"kollegium/{DIRS[v]}/", names[v]) for v in variants], "", "anleitung.pdf"))
    write(os.path.join(out, "persoenlich", "index.html"), landing(
        [(f"../{DIRS[v]}/", names[v]) for v in variants], "persönlich", "../anleitung.pdf"))
