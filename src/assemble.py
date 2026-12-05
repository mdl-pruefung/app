#!/usr/bin/env python3
"""Baut aus app.src.html alle Ausgaben – je drei Stufen (Sek I, EF, Q-Phase) in zwei Fassungen:

  kollegium    für alle Kolleginnen und Kollegen
  persoenlich  für Christoph: zusätzlich alles zwischen den PRIVAT-Markierungen (siehe unten)

Aufruf:
  python3 src/assemble.py             baut docs/ komplett neu (Web-App für GitHub Pages)
  python3 src/assemble.py <ordner>    schreibt die sechs HTML-Dateien (ohne Internet lauffähig) in <ordner> –
                                      werden nicht mehr verteilt, nur noch für Tests und Notfälle

PRIVAT-Markierungen in app.src.html (nur in der persönlichen Fassung enthalten, in der Kollegiumsfassung entfernt):
  HTML:        <!--PRIVAT--> … <!--/PRIVAT-->
  JavaScript:  /*PRIVAT*/ … /*/PRIVAT*/
Zusätzlich gibt es im Programm die Konstante PRIVAT (true/false).
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

VARIANTS = {
    "sek1": dict(stufe="Sek I", datei="Sek1_Bewertung_mdl_Pruefung"),
    "ef":   dict(stufe="EF", datei="EF_Bewertung_mdl_Pruefung"),
    "q":    dict(stufe="Q-Phase", datei="Q-Phase_Bewertung_mdl_Pruefung"),
}
EDITIONS = ("kollegium", "persoenlich")
CDN = [
    ('<script src="https://cdnjs.cloudflare.com/ajax/libs/pdf-lib/1.17.1/pdf-lib.min.js"></script>', "pdf-lib.min.js"),
    ('<script src="https://cdn.jsdelivr.net/npm/@pdf-lib/fontkit@1.1.1/dist/fontkit.umd.min.js"></script>', "fontkit.umd.min.js"),
    ('<script src="https://cdnjs.cloudflare.com/ajax/libs/jszip/3.10.1/jszip.min.js"></script>', "jszip.min.js"),
    ('<script src="https://cdnjs.cloudflare.com/ajax/libs/xlsx/0.18.5/xlsx.full.min.js"></script>', "xlsx.full.min.js"),
]
FONT_LINES = re.compile(r'<link rel="preconnect" href="https://fonts\.googleapis\.com">\n'
                        r'<link rel="preconnect" href="https://fonts\.gstatic\.com" crossorigin>\n'
                        r'<link rel="stylesheet" href="https://fonts\.googleapis\.com/css2[^"]*">\n')
SKELETON = ('<!doctype html><html lang="de"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1"></head><body>')
PRIVAT_BLOCKS = [re.compile(r"<!--PRIVAT-->.*?<!--/PRIVAT-->", re.S), re.compile(r"/\*PRIVAT\*/.*?/\*/PRIVAT\*/", re.S)]


def read(p):
    with open(os.path.join(HERE, p), encoding="utf-8") as f:
        return f.read()


def offline_name(variant, edition):
    return VARIANTS[variant]["datei"] + ("_persoenlich" if edition == "persoenlich" else "") + ".html"


def build(variant, edition, pwa=False, skeleton=None):
    """Eine fertige, eigenständige HTML-Seite (alle Bibliotheken eingebettet)."""
    assert edition in EDITIONS
    v = VARIANTS[variant]
    privat = edition == "persoenlich"
    s = read("app.src.html")
    if privat:
        s = s.replace("<!--PRIVAT-->", "").replace("<!--/PRIVAT-->", "").replace("/*PRIVAT*/", "").replace("/*/PRIVAT*/", "")
    else:
        for rx in PRIVAT_BLOCKS:
            s = rx.sub("", s)
    # Speicher im Browser: die persönliche Web-App behält den Speicher der bisherigen Beta (dort liegen Christophs Daten),
    # alle anderen Ausgaben nutzen den Speicher der Teams-Datei 1.x – vorhandene Daten bleiben so überall erhalten.
    speicher = "beta." if (privat and pwa) else ""
    title = f'{v["stufe"]} – Bewertung mdl. Prüfung' + (" (persönlich)" if privat else "")
    s = (s.replace("__TITLE__", title).replace("__STUFE__", v["stufe"]).replace("__VARIANT__", variant)
          .replace("__PRIVAT__", "true" if privat else "false").replace("__SPEICHER__", speicher)
          .replace("__PWA__", "true" if pwa else "false")
          .replace("__TEMPLATE_B64__", read(f"tpl/{variant}.b64")))
    for marker in ("__TITLE__", "__PRIVAT__", "__SPEICHER__", "__PWA__", "PRIVAT*/", "<!--PRIVAT", "<!--/PRIVAT"):
        assert marker not in s, marker
    s = FONT_LINES.sub("", s, count=1)
    for tag, lib in CDN:
        assert s.count(tag) == 1, tag
        s = s.replace(tag, "<script>" + read("lib/" + lib) + "</script>")
    return (skeleton or SKELETON) + s + "\n</body></html>"


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if args:
        out = args[0]
        os.makedirs(out, exist_ok=True)
        for ed in EDITIONS:
            for k in VARIANTS:
                page = build(k, ed)
                with open(os.path.join(out, offline_name(k, ed)), "w", encoding="utf-8") as f:
                    f.write(page)
                print(ed, k, f"{len(page)//1024} KB")
        sys.exit(0)
    import pwa
    pwa.build_site(os.path.join(ROOT, "docs"), build, VARIANTS, EDITIONS, offline_name)
