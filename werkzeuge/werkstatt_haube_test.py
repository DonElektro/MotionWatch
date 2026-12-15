#!/usr/bin/env python3
"""Test «Haube» / «Halterung» in der Werkstatt «Bauen» (Gehäuse v6, Teil 639wd; real-haube-v6, Besitzer 09.12.2026).

Besitzer: «In der Werkstatt von MoveEye möchte ich die Haube und auch die Halterung separat ein und ausblenden lassen können in der
Übersicht» – zwei Umschalt-Knöpfe «Haube» und «Halterung» neben den bestehenden Ansicht-Knöpfen, beim Öffnen beide aus.

  python3 werkzeuge/werkstatt_haube_test.py [--datei X.py] [--bilder ORDNER] [--ohne-browser]

A) ohne Browser: das v6-Modell hat Haube (34), Stopfen (35) und Halter (18); v6_beta.json die Teile 34–36, die Platten H / I,
   einen Montage-Schritt mit Haube + Stopfen; das Beta-ZIP enthält die neuen Dateien und passt zum Pin (Tag geh6-beta-N, gleich
   in erwartet.json); Selbsttest 639wd; die Texte der Knöpfe in de / fr / it / rm.
B) Browser (Playwright, Handy 390 × 844 hoch und PC 1280 × 800), MoveEye im Prozess mit temporärem Datenordner: beim Öffnen
   beide Knöpfe aus (nicht blau), Haube, Stopfen und Halter unsichtbar; «Haube» = Haube + Stopfen sichtbar und der Knopf blau
   (Halter weiter aus); «Halterung» = Halter sichtbar; wieder aus = weg; Montage-Schritt mit der Haube zeigt sie ohne Knopf; neu
   laden = beide aus; Französisch «Capot» / «Support»; keine JS-Fehler. Bilder (Handy) nach --bilder.
Simulator: werkzeuge/werkstatt_haube_test.gd (Job «Simulator · …»).
"""
import argparse
import base64
import glob
import json
import os
import re
import shutil
import struct
import sys
import tempfile
import threading
import zipfile

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
GEH = os.path.join(REPO, "simulator3d", "inhalte", "gehaeuse")
PW = "Werkstatt-" + base64.b16encode(os.urandom(4)).decode().lower()
UMSCHALT = {"haube": ["haube", "stopfen"], "halterung": ["halter_hinten"], "seitlich": ["halter"]}   # seitlich: ohne Knopf


def neueste_datei():
    c = sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")), key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])
    return c[-1]


def glb_namen(p):
    b = open(p, "rb").read()
    n = struct.unpack("<I", b[12:16])[0]
    return [x.get("name") for x in json.loads(b[20:20 + n])["nodes"]]


def daten(ok):
    D = json.load(open(os.path.join(GEH, "v6_beta.json"), encoding="utf-8"))
    M = json.load(open(os.path.join(GEH, "gehaeuse_v6_beta_modell.json"), encoding="utf-8"))
    names = glb_namen(os.path.join(GEH, "gehaeuse_v6_beta.glb"))
    ok(all(i in names for l in UMSCHALT.values() for i in l), "Modell (glb) mit Haube, Stopfen, Halter hinten und seitlich")
    T = {m["id"]: m for m in M["teile"]}
    ok(T.get("haube", {}).get("nr") == "34" and T.get("stopfen", {}).get("nr") == "35" and T.get("halter", {}).get("nr") == "18"
       and T.get("halter_hinten", {}).get("nr") == "37", "Modell-Daten: Haube 34, Stopfen 35, Halter seitlich 18, Halter hinten 37")
    h = T.get("haube", {}).get("groesse") or [0, 0, 0]
    ok(0.15 < h[0] < 0.165 and 0.14 < h[1] < 0.15 and 0.165 < h[2] < 0.18, "Haube ca. 158 × 145 × 173 mm mit Laschen (%s)" % h)
    m3 = T.get("haube", {}).get("mitte") or [0, 0, 0]
    ok(abs((m3[1] - h[1] / 2) + 0.090) < 0.002, "Laschen fürs Band reichen bis z -90 mm (2. Runde)")
    nrs = {t["nr"]: t for t in D["teile"]}
    ok(all(n in nrs for n in ("34", "35", "36", "37")), "Daten: Teile 34, 35, 36, 37")
    hv = D.get("halter_varianten") or {}
    ok(hv.get("standard") == "hinten" and [w["teil"] for w in hv.get("werte", [])] == ["37", "18"], "Halter: «hinten» (37) Standard, «seitlich» (18) wählbar")
    ok(any("halter_hinten" in s["teile"] for s in D["schritte"]) and any(e["id"] == "spannset35" for e in D["einkauf"]), "Halter hinten: Montage-Schritt, Einkauf Spannset 35 mm")
    ok(nrs.get("34", {}).get("material") == "PETG" and "TPU" in nrs.get("36", {}).get("material", ""), "Material: Haube PETG, Streifen TPU")
    ok(any(set(s["teile"]) >= {"haube", "stopfen"} for s in D["schritte"]), "Montage-Schritt mit Haube und Stopfen")
    ok({p["id"] for p in D["platten"]} >= {"H", "I", "J"}, "Platten H (PETG), I (TPU), J (Halter hinten, ASA)")
    E = json.load(open(os.path.join(REPO, "hardware", "gehaeuse_v6_beta", "erwartet.json"), encoding="utf-8"))
    ok(E["tag"] == D["download"]["tag"] and re.fullmatch(r"geh6-beta-\d+", E["tag"]) and E["tag"] != "geh6-beta-5",
       "neuer Tag für ZIP + Modell mit der Haube (%s)" % E["tag"])
    z = os.path.join(REPO, "hardware", "gehaeuse_v6_beta", "MoveEye_Gehaeuse_v6_Beta.zip")
    if os.path.isfile(z):
        ns = set(zipfile.ZipFile(z).namelist())
        top = D["zip_ordner"] + "/"
        want = [t["datei"] for t in D["teile"] if t["nr"] in ("34", "35", "36", "37")] + [p["datei"] for p in D["platten"] if p["id"] in ("H", "I", "J")] + ["LIESMICH_Haube_v6.md", "LIESMICH_Halter_hinten.md"]
        ok(all(top + w in ns for w in want), "Beta-ZIP enthält Haube, Stopfen, Streifen, Halter hinten, Platten H / I / J, Anleitungen")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei", default="")
    ap.add_argument("--bilder", default="")
    ap.add_argument("--ohne-browser", action="store_true")
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or neueste_datei())
    fehler = []

    def ok(c, what):
        print(("  ✓ " if c else "  ✗ ") + what, flush=True)
        if not c:
            fehler.append(what)
        return c
    print("Werkstatt: Knöpfe «Haube» / «Halterung» · " + os.path.basename(datei), flush=True)
    daten(ok)
    home = tempfile.mkdtemp(prefix="mw_haube_")
    os.environ["MOTIONWATCH_HOME"] = home
    try:
        ns = {"__name__": "mw_haube_test", "__file__": datei}
        exec(compile(open(datei, encoding="utf-8").read(), datei, "exec"), ns)
        ns["DATA_DIR"] = home
        ns["log_event"] = lambda *x, **k: None
        ok(not str(ns["geh6_selftest"]()).startswith("WARNING"), "Selbsttest 639wd")
        for k, de in (("Hood", "Haube"), ("Mounting bracket", "Halterung")):
            ok(ns["DE"].get(k) == de and all(ns["TRX"][L].get(k) for L in ("fr", "it", "rm")), "Text in de/fr/it/rm: %s = %s" % (k, de))
        CFG = ns["CFG"]
        CFG.update(https_extra=False, lang="de", tausch_free_gb=0.05, setup_done=True)
        assert ns["web_pw_set"](PW)[0]
        ws = ns["WebStream"](None)
        ws._serve = lambda app, ctx: None
        ws.start()
        if not a.ohne_browser:
            browser(ws, a, ok)
    finally:
        shutil.rmtree(home, ignore_errors=True)
    print("Werkstatt Haube / Halterung: " + ("OK" if not fehler else "FEHLGESCHLAGEN (%d)" % len(fehler)))
    return 1 if fehler else 0


def bild(pg, a, n):
    if a.bilder:
        pg.locator("#v3d").scroll_into_view_if_needed()
        pg.wait_for_timeout(300)
        bx = pg.locator("#v3d").bounding_box()
        cb = pg.locator("#v3d-ctl").bounding_box()
        if bx:
            h = (cb["y"] + cb["height"] - bx["y"]) if cb else bx["height"]
            pg.screenshot(path=os.path.join(a.bilder, n + ".png"), clip={"x": 0, "y": max(0, bx["y"] - 4), "width": pg.viewport_size["width"], "height": min(h + 12, 900)})


VIS = "() => BV.api.v6info().visible"


def warte_v6(pg):
    pg.wait_for_function("() => window.BV_V6 > 10 && BV.api.v6info().visible.length > 5", timeout=90000)


def browser(ws, a, ok):
    from werkzeug.serving import make_server
    httpd = make_server("127.0.0.1", 0, ws.app, threaded=True)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    base = "http://127.0.0.1:%d" % httpd.server_port
    if a.bilder:
        os.makedirs(a.bilder, exist_ok=True)
    from playwright.sync_api import sync_playwright
    try:
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=["--no-proxy-server", "--use-gl=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
            for name, kw in (("handy", dict(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True, device_scale_factor=2)),
                             ("pc", dict(viewport={"width": 1280, "height": 800}))):
                ctx = br.new_context(http_credentials={"username": "admin", "password": PW}, **kw)
                pg = ctx.new_page()
                fe = []
                pg.on("pageerror", lambda e: fe.append(str(e)[:300]))
                pg.on("console", lambda m: fe.append("console: " + m.text[:200]) if m.type == "error" and "favicon" not in m.text else None)
                pg.goto(base + "/build#uebersicht", wait_until="domcontentloaded")
                pg.wait_for_function("() => window.BV_READY > 0 && BV.api && BV.api.v6info", timeout=90000)
                if pg.evaluate("() => LANG") != "de":
                    with pg.expect_navigation(wait_until="domcontentloaded", timeout=30000):
                        pg.evaluate("k => { langSet(k); }", "de")
                    pg.wait_for_function("() => window.BV_READY > 0 && BV.api && BV.api.v6info && LANG === 'de'", timeout=90000)
                if not pg.evaluate("() => document.body.classList.contains('v6')"):
                    pg.click("#g-case-v6")
                warte_v6(pg)
                tg = pg.locator("#v6-tg")
                ok(tg.is_visible() and pg.locator("#v3d-ctl #v6-tg").count() == 1, name + ": Knöpfe bei den Ansicht-Knöpfen (#v3d-ctl)")
                bh, bk = pg.locator("#v6-tg-haube"), pg.locator("#v6-tg-halterung")
                ok(pg.locator("#v6-tg-regen").count() == 0, name + ": v6 ohne Knopf «Regenhaube» (nur v7 Beta-2)")
                ok(bh.inner_text().strip() == "Haube" and bk.inner_text().strip() == "Halterung", name + ": «Haube» · «Halterung»")
                off_bg = bh.evaluate("b => getComputedStyle(b).backgroundColor")
                ok("on" not in (bh.get_attribute("class") or "") and "on" not in (bk.get_attribute("class") or "")
                   and bh.get_attribute("aria-pressed") == "false", name + ": beim Öffnen beide aus")
                v = pg.evaluate(VIS)
                ok(not set(v) & {"haube", "stopfen", "halter", "halter_hinten"} and "tub" in v and "head" in v, name + ": beim Öffnen Haube, Stopfen, Halter ausgeblendet (%d Teile)" % len(v))
                ok(pg.evaluate("() => BV.api.v6info().tg") == {"haube": False, "regen": False, "halterung": False}, name + ": Zustand beide aus")
                bild(pg, a, name + "_1_beide_aus")
                bh.click()
                pg.wait_for_timeout(250)
                v = pg.evaluate(VIS)
                on_bg = bh.evaluate("b => getComputedStyle(b).backgroundColor")
                acc = pg.evaluate("() => { const d = document.createElement('i'); d.style.color = 'var(--acc)'; document.body.appendChild(d); const c = getComputedStyle(d).color; d.remove(); return c; }")
                ok("on" in (bh.get_attribute("class") or "") and bh.get_attribute("aria-pressed") == "true" and on_bg == acc and on_bg != off_bg,
                   name + ": «Haube» ein = blau wie die anderen aktiven Knöpfe (%s)" % on_bg)
                ok({"haube", "stopfen"} <= set(v) and not {"halter", "halter_hinten"} & set(v), name + ": Haube + Stopfen sichtbar, Halter weiter aus")
                bk.click()
                pg.wait_for_timeout(250)
                v = pg.evaluate(VIS)
                ok({"haube", "stopfen", "halter_hinten"} <= set(v) and "halter" not in v, name + ": «Halterung» ein – Halter hinten (Standard) sichtbar, seitlich nicht")
                bild(pg, a, name + "_2_beide_ein")
                bh.click()
                pg.wait_for_timeout(200)
                v = pg.evaluate(VIS)
                ok(not set(v) & {"haube", "stopfen"} and "halter_hinten" in v, name + ": «Haube» aus – weg, Halter bleibt")
                bk.click()
                pg.wait_for_timeout(200)
                ok("halter_hinten" not in pg.evaluate(VIS), name + ": «Halterung» aus – weg")
                pg.evaluate("() => G6 && window.g6Select && g6Select('halter')")
                pg.wait_for_timeout(200)
                ok("halter" in pg.evaluate(VIS), name + ": Halter seitlich (18) aus der Teileliste gewählt – sichtbar")
                pg.evaluate("() => window.g6Select && g6Select('')")
                sn = pg.evaluate("() => (G6.beta.schritte.find(s => s.teile.includes('haube')) || {}).nr || 0")
                pg.evaluate("n => { BV.step6 = n; bv('paint'); }", sn)
                pg.wait_for_timeout(200)
                ok("haube" in pg.evaluate(VIS) and "on" not in (bh.get_attribute("class") or ""), name + ": Montage-Schritt %d zeigt die Haube ohne Knopf" % sn)
                pg.evaluate("() => { BV.step6 = 0; bv('paint'); }")
                bh.click()
                pg.reload(wait_until="domcontentloaded")
                pg.wait_for_function("() => window.BV_READY > 0 && BV.api && BV.api.v6info", timeout=90000)
                warte_v6(pg)
                ok(pg.evaluate("() => BV.api.v6info().tg") == {"haube": False, "regen": False, "halterung": False} and "haube" not in pg.evaluate(VIS)
                   and "on" not in (pg.locator("#v6-tg-haube").get_attribute("class") or ""), name + ": neu geöffnet – wieder beide aus")
                if name == "pc":
                    with pg.expect_navigation(wait_until="domcontentloaded", timeout=30000):
                        pg.evaluate("k => { langSet(k); }", "fr")
                    pg.wait_for_function("() => window.BV_READY > 0 && BV.api && BV.api.v6info && LANG === 'fr'", timeout=90000)
                    warte_v6(pg)
                    ok(pg.locator("#v6-tg-haube").inner_text().strip() == "Capot" and pg.locator("#v6-tg-halterung").inner_text().strip() == "Support",
                       name + ": Französisch «Capot» · «Support»")
                    with pg.expect_navigation(wait_until="domcontentloaded", timeout=30000):
                        pg.evaluate("k => { langSet(k); }", "de")
                ok(not fe, name + ": keine JS-Fehler" + ("" if not fe else " – " + " | ".join(fe[:3])))
                ctx.close()
            br.close()
    finally:
        httpd.shutdown()


if __name__ == "__main__":
    sys.exit(main())
