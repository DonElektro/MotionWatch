#!/usr/bin/env python3
"""Test «Über MoveEye» (Teil 584 + 622, MoveEye 4.97.1, Besitzer 15.12.2026 18:36, Codewort).

Entscheide des Besitzers: «1. FEHLER: Kachel «Versionen in der Änderungsliste» zeigt 0 … robust reparieren, damit die echte Zahl
erscheint. 2. INFO_TIMELINE um diese 18 Meilensteine ergänzen (nach 2.98.32, chronologisch) … kurze Texte in de/fr/it/rm/en.
3. KEINE Klappe: Seite darf lang bleiben (ausnahmsweise). 4. Fenster (_about_win) zeigt dieselben Daten → mitprüfen.»

  python3 werkzeuge/ueber_moveeye_test.py [--datei X.py] [--bilder ORDNER]

  1. im Prozess (gebaute Datei mit Zusatz-ZIP): info_numbers()["versions"] = Anzahl verschiedener Versionen in quelle/000 (nicht 0),
     auch wenn ein späterer Teil __doc__ überschreibt (639we)
  2. about_info(): Zeitleiste vom 18.12. bis 30.12.2026 mit Gruss an Anthropic (Besitzer 30.12.2026); Zeitleiste mit den 18 neuen Meilensteinen nach 2.98.32, Daten chronologisch, Texte in de / fr / it / rm übersetzt
     (nicht Englisch), die Kachel «Versionen» zeigt die Zahl; das Fenster liest dieselbe about_info()
  3. Browser (Handy 390 × 844): Mehr → «Über MoveEye» (mwAbout): keine neue Klappe (nur «Für Technik-Interessierte» wie bisher), darin
     alle Meilensteine, Zahl ≠ 0; keine JS-Fehler
"""
import argparse
import glob
import json
import os
import re
import shutil
import sys
import tempfile
from datetime import datetime

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
FEHLER = []
NEU = ["3.40", "3.49", "3.56", "3.64", "3.80", "3.86", "3.92", "3.96", "4.12", "4.13", "4.20", "4.21", "4.26", "4.29", "4.35", "4.39", "4.51", "4.87"]
NEU2 = ["5.2", "5.10", "5.20", "5.24", "5.27", "5.29", "5.31", "5.32", "5.35", "5.39", "5.43", "5.45"]     # Besitzer 30.12.2026 (moveeye-10)
DANK = "Danke, Anthropic! Über die Festtage reichte die Nutzung von Claude doppelt so weit. Nur dadurch wurden die vielen Neuerungen dieser Tage möglich."


def ok(c, was):
    print(("  ✓ " if c else "  ✗ ") + was, flush=True)
    if not c:
        FEHLER.append(was)
    return c


def neueste():
    return max(glob.glob(os.path.join(REPO, "webcam_bewegung_*_*_*.py")),
               key=lambda p: [int(x) for x in re.findall(r"(\d+)_(\d+)_(\d+)\.py$", p)[0]])


def soll_versionen():
    t = open(os.path.join(REPO, "quelle", "000_kopf_aenderungen.py"), encoding="utf-8").read()
    return len(set(re.findall(r"^\s*\*\s*(\d+\.\d+\.\d+):", t, re.M)))


def innen(datei):
    print("Im Prozess · " + os.path.basename(datei), flush=True)
    os.environ["MOTIONWATCH_HOME"] = tempfile.mkdtemp(prefix="mw_ueber_")
    ns = {"__name__": "mw_ueber_test", "__file__": os.path.abspath(datei)}
    exec(compile(open(datei, encoding="utf-8").read(), datei, "exec"), ns)
    soll = soll_versionen()
    n = ns["info_numbers"]()["versions"]
    ok(n == soll and n > 500, "«Versionen in der Änderungsliste»: %d (quelle/000: %d verschiedene)" % (n, soll))
    ns["__doc__"] = "irgendein anderer Text"                   # a later zd_exec may replace the module __doc__ (639we)
    ok(ns["info_numbers"]()["versions"] == soll, "auch wenn __doc__ überschrieben ist")
    tl = ns["INFO_TIMELINE"]
    vs = [v for _d, v, _t in tl]
    i = vs.index("2.98.32") if "2.98.32" in vs else -1
    ok(i >= 0 and vs[i + 1:i + 1 + len(NEU)] == NEU, "18 Meilensteine nach 2.98.32 in dieser Reihenfolge (%s)" % vs[i + 1:i + 3])
    ds = [datetime.strptime(d, "%d.%m.%Y") for d, _v, _t in tl if d]
    ok(ds == sorted(ds), "Daten chronologisch")
    ok(all(d for d, v, _t in tl if v in NEU), "jeder neue Meilenstein mit Datum")
    i2 = vs.index("4.87")
    ok([v for v in vs[i2 + 1:] if v] == NEU2, "danach die Meilensteine vom 18.12. bis 30.12.2026 (%s)" % [v for v in vs[i2 + 1:] if v])
    dz = {L: ns["about_info"](L)["timeline"] for L in ("de", "fr", "it", "rm", "en")}
    ok([e["t"] for e in dz["de"] if e["d"] == "21.12.2026"] == [DANK], "21.12.2026: Gruss an Anthropic, Wortlaut des Besitzers")
    t2 = [e["t"] for e in dz["de"]]
    ok(any("Kapitel 8" in t and "Robi" in t for t in t2) and any("(im Simulator)" in t for t in t2), "Kapitel 8, Robi, «Folge mir» (im Simulator)")
    ok(all(a["t"] != b["t"] and a["t"] for L in ("fr", "it", "rm", "de") for a, b in list(zip(dz[L], dz["en"]))[i2 + 1:]), "18.12. bis 30.12. in fünf Sprachen")
    neu = [t for _d, v, t in tl if v in NEU]
    for L in ("de", "fr", "it", "rm"):
        j = ns["about_info"](L)
        tt = [e["t"] for e in j["timeline"] if e["v"] in NEU]
        ok(len(tt) == 18 and all(a != b for a, b in zip(tt, neu)) and "ß" not in "".join(tt), "[%s] 18 Meilensteine übersetzt («%s»)" % (L, tt[0] if tt else ""))
        zahl = dict(j["numbers"])
        ok(any(str(v).replace("'", "") == str(soll) for v in zahl.values()), "[%s] Kachel zeigt %d" % (L, soll))
    ok(ns["App"]._about_win.__name__ == "_fbx_tk_about" if ns.get("GUI_OK") else True, "Fenster: «Über MoveEye» = _fbx_tk_about (liest about_info)")
    src = open(os.path.join(REPO, "quelle", "584_info_rueckmeldung.py"), encoding="utf-8").read()
    ok("j = about_info()" in src and 'for e in j["timeline"]' in src, "Fenster zeigt dieselbe Zeitleiste (about_info)")


def browser(datei, bilder):
    import durchklicken as DK
    print("Browser · Mehr → Über MoveEye", flush=True)
    tmp = tempfile.mkdtemp(prefix="mw_ueber_web_")
    proc, base = DK.starten(datei, tmp, DK.freier_port())
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=["--no-proxy-server"])
            ctx = br.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True, locale="de-CH",
                                 http_credentials={"username": "admin", "password": DK.PASSWORT})
            ctx.add_init_script("try{localStorage.setItem('mw-lang','de');localStorage.setItem('mw-sheet','full');"
                                "localStorage.setItem('mw-tours-seen','[\"live\",\"protect\",\"history\",\"settings\",\"sim\",\"more\",\"cams\",\"tools\",\"play\"]')}catch(e){}")
            pg = ctx.new_page(); errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)[:200]))
            pg.goto(base + "/more", wait_until="domcontentloaded"); pg.wait_for_timeout(2500)
            pg.evaluate("() => window.mwAbout()"); pg.wait_for_timeout(2000)
            ok(pg.evaluate("() => document.querySelectorAll('#fbx-about details').length") == 1, "Dialog: keine neue Klappe (nur «Für Technik-Interessierte» wie bisher)")
            pg.evaluate("() => { const d = document.getElementById('fbx-tech'); if (d) d.open = true; }"); pg.wait_for_timeout(300)
            t = pg.evaluate("() => { const o = document.getElementById('fbx-about'); return o ? o.innerText : ''; }")
            ok(t and all(("v" + v) in t or v in t for v in NEU), "Dialog: alle 18 neuen Meilensteine")
            ok("Topo-Karte der Schweiz offline" in t and "Wetter: Regenradar" in t, "Dialog auf Deutsch")
            j = pg.evaluate("async () => (await (await fetch('/api/about?lang=de')).json()).numbers")
            ok(j and all(str(v) != "0" for _k, v in j), "Kacheln ohne 0 (%s)" % j)
            h = pg.evaluate("""() => { const o = document.getElementById('fbx-about'); if (!o) return 0;
              const s = [...o.querySelectorAll('*')].find(e => e.scrollHeight > e.clientHeight + 20 && /(auto|scroll)/.test(getComputedStyle(e).overflowY));
              return (s || o).scrollHeight / innerHeight; }""")
            print("    Dialog-Länge: %.1f Bildschirme (Besitzer: darf lang sein, keine Klappe)" % h, flush=True)
            if bilder:
                pg.screenshot(path=os.path.join(bilder, "ueber.png"))
            ok(not errs, "keine JS-Fehler %s" % errs[:2])
            br.close()
    finally:
        proc.terminate()
        try:
            proc.wait(10)
        except Exception:
            proc.kill()
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei", default="")
    ap.add_argument("--bilder", default="")
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or neueste())
    if a.bilder:
        os.makedirs(a.bilder, exist_ok=True)
    innen(datei)
    browser(datei, a.bilder)
    print("\n%s" % ("OK" if not FEHLER else "FEHLER: %d\n  - %s" % (len(FEHLER), "\n  - ".join(FEHLER))))
    return 1 if FEHLER else 0


if __name__ == "__main__":
    sys.exit(main())
