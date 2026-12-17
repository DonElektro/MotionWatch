#!/usr/bin/env python3
"""Test der Längen-Grenze im Rundgang (werkzeuge/durchklicken.py, Prüfung (g); Besitzer 15.12.2026 09:49 / 09:51).

Entscheid (wörtlich): «Wenn das in Zukunft wieder passiert (irgendwo) > Meldung an mich». Plan (Codewort 09:51): durchklicken.py
bekommt eine Prüfung «Seite/Menü auf dem Handy (390 px) länger als 3 Bildschirmhöhen» → Fund (Grenzwert in durchklicken_grenzen.json,
Standard 3,0), im Bericht klar «ZU LANG: /pfad … x,y Bildschirme». Nicht automatisch etwas einklappen.

  python3 werkzeuge/durchklicken_laenge_test.py

Drei Vorlagen (--html, ohne MoveEye): lange Seite (5 Bildschirme) → «ZU LANG: /lang.html 5,… Bildschirme», Exit 0 (blockiert nicht);
kurze Seite (2 Bildschirme) → kein Fund; ein offenes Fenster (fixed, scrollt) mit 4 Bildschirmen über einer kurzen Seite → «ZU LANG
… (Fenster …)». Grenzwert steht in durchklicken_grenzen.json (laenge_max_bildschirme = 3.0); eine eigene Grenze (6) lässt die
lange Seite durch. Eine Seite, die zuerst 6 Bildschirme lang ist und sich nach 1,5 s auf 1 Bildschirm zusammenbaut (wie /settings mit
dem Mehr-Stil, 17.12.2026), ergibt keinen Fund: zu lang gemessen = nochmals messen, bis die Länge ruhig ist.
"""
import json
import os
import re
import subprocess
import sys
import tempfile

HIER = os.path.dirname(os.path.abspath(__file__))
FEHLER = []


def ok(c, was):
    print(("  ✓ " if c else "  ✗ ") + was, flush=True)
    if not c:
        FEHLER.append(was)


KOPF = ('<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        '<style>body{margin:0;font:16px sans-serif}.x{position:fixed;top:8px;right:8px;width:40px;height:40px;z-index:9}</style></head><body>'
        '<button class="x" aria-label="Schliessen">×</button>')


def seite(hoehe_px, fenster_px=0, spaeter_px=0):
    f = ""
    if spaeter_px:                                            # builds itself late (like /settings: old cards first, then the rows)
        f += ('<script>setTimeout(() => document.getElementById("inh").style.height = "%dpx", 1500)</script>' % spaeter_px)
    if fenster_px:
        f = ('<div style="position:fixed;inset:0;overflow-y:auto;background:#fff"><div style="height:%dpx">Fenster-Inhalt</div></div>' % fenster_px)
    return KOPF + '<h1>Test</h1><div id="inh" style="height:%dpx">Inhalt</div>%s</body></html>' % (hoehe_px, f)


def lauf(datei, grenzen=None):
    cmd = [sys.executable, os.path.join(HIER, "durchklicken.py"), "--html", datei, "--geraete", "handy", "--ohne-karten", "--bilder", ""]
    if grenzen:
        cmd += ["--grenzen", grenzen]
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
    return p.returncode, p.stdout + p.stderr


def main():
    print("Rundgang: Längen-Grenze (g)", flush=True)
    G = json.load(open(os.path.join(HIER, "durchklicken_grenzen.json"), encoding="utf-8"))
    ok(G.get("laenge_max_bildschirme") == 3.0, "Grenzwert in durchklicken_grenzen.json = 3.0")
    d = tempfile.mkdtemp(prefix="mw_laenge_")
    for name, html in (("lang.html", seite(844 * 5)), ("kurz.html", seite(844 * 2 - 200)), ("fenster.html", seite(300, 844 * 4)),
                       ("spaet.html", seite(844 * 6, spaeter_px=844))):
        open(os.path.join(d, name), "w", encoding="utf-8").write(html)
    rc, out = lauf(os.path.join(d, "lang.html"))
    m = re.search(r"ZU LANG: /lang\.html (\d+),(\d) Bildschirme", out)
    ok(m is not None and 4.8 <= float(m.group(1) + "." + m.group(2)) <= 5.3, "lange Seite: «ZU LANG: /lang.html x,y Bildschirme» (%s)" % (m.group(0) if m else out[-300:]))
    ok("vor dem Release dem Besitzer melden" in out, "eigener Block am Schluss (dem Besitzer melden)")
    ok(rc == 0, "blockiert nicht (Exit %d)" % rc)
    ok(re.search(r"1 zu lang", out) is not None, "Zusammenfassung zählt «1 zu lang»")
    rc, out = lauf(os.path.join(d, "kurz.html"))
    ok("ZU LANG" not in out and rc == 0, "kurze Seite: kein Fund")
    rc, out = lauf(os.path.join(d, "fenster.html"))
    ok(re.search(r"ZU LANG: /fenster\.html 4,\d Bildschirme \(Fenster", out) is not None, "offenes Fenster zählt statt der Seite dahinter")
    rc, out = lauf(os.path.join(d, "spaet.html"))
    ok("ZU LANG" not in out and rc == 0, "Seite, die erst nach 1,5 s kurz wird (wie /settings): kein Fund (nochmals gemessen, bis ruhig)")
    g2 = dict(G, laenge_max_bildschirme=6.0)
    gp = os.path.join(d, "grenzen.json")
    json.dump(g2, open(gp, "w", encoding="utf-8"))
    rc, out = lauf(os.path.join(d, "lang.html"), gp)
    ok("ZU LANG" not in out, "eigene Grenze (6) aus der Datei gilt")
    print("\n%s" % ("OK" if not FEHLER else "FEHLER: %d\n  - %s" % (len(FEHLER), "\n  - ".join(FEHLER))))
    return 1 if FEHLER else 0


if __name__ == "__main__":
    sys.exit(main())
