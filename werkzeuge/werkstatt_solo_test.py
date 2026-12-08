#!/usr/bin/env python3
"""Test «Teil allein zeigen» in der Werkstatt «Bauen» (Wunsch des Besitzers 02.12.2026, mw-werkstatt-solo) und Pan-Servo im v6-Modell.

  python3 werkzeuge/werkstatt_solo_test.py [--datei X.py] [--bilder ORDNER] [--ohne-browser]

A) ohne Browser: das v6-Modell (gehaeuse_v6_beta.glb + gehaeuse_v6_beta_modell.json) hat den Pan-Servo MG90S (Grösse wie ein
   MG90S, Welle auf der Pan-Achse, oben am Horn unter dem Drehteller), beide Servohörner, die Kugeln des Drehlagers, Lager 61800
   und Stift Ø5 - mit Namen in 5 Sprachen und in einem Montage-Schritt; Gehäuse 5.4 (gehaeuse.glb) hat beide Servos und Hörner;
   Pin, erwartet.json und Teil 639vd passen zum neuen Modell (Tag geh6-beta-N, nicht mehr -2).
B) Browser (Playwright, Handy 390 × 844 und PC 1280 × 800), MoveEye im Prozess mit temporärem Datenordner:
   5.4: Teil antippen → «Nur dieses Teil zeigen» → nur 1 Teil sichtbar, Knopf «Alle Teile» → alle wieder; Doppeltipp ins Bild →
   nur dieses Teil. v6 Beta: dasselbe mit dem v6-Modell (Pan-Servo allein, Kamera nah, drehen geht, «Alle Teile» unter dem Bild
   und neben «Ansicht zurücksetzen»), Doppeltipp; Texte in fr / it / rm / en; keine JS-Fehler. Bilder (klein) nach --bilder.
Simulator: werkzeuge/werkstatt_solo_test.gd (Job «Simulator · Testliste»).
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

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
GEH = os.path.join(REPO, "simulator3d", "inhalte", "gehaeuse")
PW = "Werkstatt-" + base64.b16encode(os.urandom(4)).decode().lower()
NEU = ("servo1", "horn1", "horn2", "balls", "bearing", "pin")


def neueste_datei():
    c = sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")), key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])
    return c[-1]


def glb_namen(p):
    b = open(p, "rb").read()
    n = struct.unpack("<I", b[12:16])[0]
    return [x.get("name") for x in json.loads(b[20:20 + n])["nodes"]]


def modell(ok):
    M = json.load(open(os.path.join(GEH, "gehaeuse_v6_beta_modell.json"), encoding="utf-8"))
    D = json.load(open(os.path.join(GEH, "v6_beta.json"), encoding="utf-8"))
    T = {m["id"]: m for m in M["teile"]}
    names = glb_namen(os.path.join(GEH, "gehaeuse_v6_beta.glb"))
    ok(all(i in names and i in T for i in NEU), "v6-Modell: Pan-Servo, Hörner, Kugeln, Lager 61800, Stift drin (%s)" % ", ".join(i for i in NEU if i not in names))
    s, h, tt = T.get("servo1"), T.get("horn1"), T.get("turntable")
    if s and h and tt:
        g = sorted(round(x * 1000, 1) for x in s["groesse"])
        ok(abs(g[0] - 12.4) < 1.0 and abs(g[2] - 32.5) < 1.5 and 26 < g[1] < 36, "Pan-Servo massstäblich wie MG90S (12,4 × Höhe mit Welle × 32,5 Laschen): %s mm" % g)
        ok(abs(s["mitte"][0]) < 0.001, "Pan-Servo: Welle auf der Pan-Achse (x %.1f mm)" % (s["mitte"][0] * 1000))
        top = s["mitte"][1] + s["groesse"][1] / 2
        hb = h["mitte"][1] - h["groesse"][1] / 2
        ok(abs(top - hb) < 0.003 and abs(h["mitte"][0]) < 0.001 and abs(h["mitte"][2]) < 0.001,
           "Pan-Servo: Welle reicht ins Horn unter dem Drehteller (Welle oben %.1f, Horn unten %.1f mm)" % (top * 1000, hb * 1000))
        ok(h["mitte"][1] < tt["mitte"][1] and s["mitte"][1] < tt["mitte"][1] - tt["groesse"][1] / 2, "Pan-Servo und Horn unter dem Drehteller")
        ok(s["gruppe"] == "base" and h["gruppe"] == "pan", "Explosion: Servo bleibt beim Unterteil, Horn dreht mit dem Teller")
    mn = D.get("modell_namen") or {}
    ok(all(all(str((mn.get(i) or {}).get(L, "")).strip() for L in ("de", "en", "fr", "it", "rm")) for i in NEU), "Namen der neuen Teile in 5 Sprachen")
    in_step = {i for s_ in D["schritte"] for i in s_["teile"]}
    ok(all(i in in_step for i in NEU), "neue Teile in einem Montage-Schritt (%s)" % ", ".join(i for i in NEU if i not in in_step))
    E = json.load(open(os.path.join(REPO, "hardware", "gehaeuse_v6_beta", "erwartet.json"), encoding="utf-8"))
    ok(E["tag"] == D["download"]["tag"] and E["tag"] != "geh6-beta-2" and re.fullmatch(r"geh6-beta-\d+", E["tag"]),
       "neuer Tag für das neue Modell (%s; geh6-beta-2 bleibt für ältere MoveEye)" % E["tag"])
    n5 = glb_namen(os.path.join(GEH, "gehaeuse.glb"))
    ok(all(i in n5 for i in ("servo1", "servo2", "horn1", "horn2", "balls")), "Gehäuse 5.4: Pan- und Tilt-Servo, Hörner, Kugeln im Modell")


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
    print("Werkstatt: Teil allein zeigen · " + os.path.basename(datei), flush=True)
    modell(ok)
    home = tempfile.mkdtemp(prefix="mw_solo_")
    os.environ["MOTIONWATCH_HOME"] = home
    try:
        ns = {"__name__": "mw_solo_test", "__file__": datei}
        exec(compile(open(datei, encoding="utf-8").read(), datei, "exec"), ns)
        ns["DATA_DIR"] = home
        ns["log_event"] = lambda *x, **k: None
        ok(not str(ns["geh_einzel_selftest"]()).startswith("WARNING"), "Selbsttest 639wc")
        ok(not str(ns["geh6_selftest"]()).startswith("WARNING"), "Selbsttest 639wd")
        for k in ("All parts", "or double-tap the part", "Show only this part"):
            ok(ns["DE"].get(k) and all(ns["TRX"][L].get(k) for L in ("fr", "it", "rm")), "Text in de/fr/it/rm: " + k)
        ok(ns["GEH6_GLB"]["groesse"] == os.path.getsize(os.path.join(GEH, "gehaeuse_v6_beta.glb")) and "/geh6-beta-2/" not in ns["GEH6_GLB"]["url"],
           "MoveEye kennt das neue Modell (Grösse, Adresse %s)" % ns["GEH6_GLB"]["url"].split("/download/")[-1])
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
    print("Werkstatt Teil allein: " + ("OK" if not fehler else "FEHLGESCHLAGEN (%d)" % len(fehler)))
    return 1 if fehler else 0


def dtap(pg, name, x, y):
    if name == "handy":
        pg.touchscreen.tap(x, y)
        pg.wait_for_timeout(120)
        pg.touchscreen.tap(x, y)
    else:
        pg.mouse.dblclick(x, y)
    pg.wait_for_timeout(400)


def treffer(pg, name, sel_js):
    """a point of the 3D picture that hits a part (a single tap there selects it) -> (x, y) or None"""
    pg.locator("#v3d").scroll_into_view_if_needed()
    bx = pg.locator("#v3d canvas").bounding_box()
    if not bx:
        return None
    for fx, fy in ((0.5, 0.55), (0.5, 0.65), (0.45, 0.75), (0.55, 0.45), (0.5, 0.35), (0.4, 0.6), (0.6, 0.6)):
        x, y = bx["x"] + bx["width"] * fx, bx["y"] + bx["height"] * fy
        if name == "handy":
            pg.touchscreen.tap(x, y)
        else:
            pg.mouse.click(x, y)
        pg.wait_for_timeout(600)                       # longer than a double-tap
        if pg.evaluate(sel_js):
            return x, y
    return None


def bild(pg, a, n):
    if a.bilder:
        pg.locator("#v3d").scroll_into_view_if_needed()
        pg.wait_for_timeout(200)
        bx = pg.locator("#v3d").bounding_box()
        ib = pg.locator("#v3d-info").bounding_box()
        if bx:
            h = (ib["y"] + ib["height"] - bx["y"]) if ib else bx["height"]
            pg.screenshot(path=os.path.join(a.bilder, n + ".png"), clip={"x": 0, "y": bx["y"], "width": pg.viewport_size["width"], "height": min(h + 8, 900)})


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
            for name, kw in (("handy", dict(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True, device_scale_factor=1)),
                             ("pc", dict(viewport={"width": 1280, "height": 800}))):
                ctx = br.new_context(http_credentials={"username": "admin", "password": PW}, **kw)
                pg = ctx.new_page()
                fe = []
                pg.on("pageerror", lambda e: fe.append(str(e)[:300]))
                pg.on("console", lambda m: fe.append("console: " + m.text[:200]) if m.type == "error" and "favicon" not in m.text else None)
                pg.goto(base + "/build#uebersicht", wait_until="domcontentloaded")
                pg.wait_for_function("() => window.BV_READY > 0 && BV.api && BV.api.v6info && BV.api.einzel", timeout=90000)
                if pg.evaluate("() => LANG") != "de":
                    with pg.expect_navigation(wait_until="domcontentloaded", timeout=30000):
                        pg.evaluate("k => { langSet(k); }", "de")
                    pg.wait_for_function("() => window.BV_READY > 0 && BV.api && BV.api.v6info && LANG === 'de'", timeout=90000)
                nur = pg.evaluate("() => !!(window.G6 && G6.nur)")   # 08.12.2026: nur v6 – 5.4 wird nicht mehr angeboten (kein 5.4-Teil)
                if not nur:
                    if pg.evaluate("() => document.body.classList.contains('v6')"):
                        pg.click("#g-case-v5")
                        pg.wait_for_timeout(300)
                    # ---- 5.4
                    n0 = pg.evaluate("() => BV.api.v6info().v5visible")
                    pg.evaluate("() => BV.api.select('servo1')")
                    pg.wait_for_timeout(200)
                    ok(pg.locator("#v-solo").is_visible() and "Doppeltipp" in pg.inner_text("#v3d-info"), name + ": 5.4 Pan-Servo angetippt – Knopf «Nur dieses Teil zeigen» + Hinweis Doppeltipp")
                    pg.click("#v-solo")
                    pg.wait_for_timeout(400)
                    e = pg.evaluate("() => BV.api.einzel()")
                    ok(e["mode"] == "teil" and e["visible"] == ["servo1"], name + ": 5.4 nur dieses Teil sichtbar (%s)" % e["visible"])
                    ok(pg.locator("#v-whole").is_visible() and "Alle Teile" in pg.inner_text("#v-whole") and "Alle Teile" in pg.inner_text("#v3d-info"),
                       name + ": 5.4 Knopf «Alle Teile» bei der Ansicht und unter dem Bild")
                    bild(pg, a, "mw_%s_1_5-4_nur_pan-servo" % name)
                    pg.click("#v-whole")
                    pg.wait_for_timeout(400)
                    e = pg.evaluate("() => BV.api.einzel()")
                    n1 = pg.evaluate("() => BV.api.v6info().v5visible")
                    ok(e["mode"] == "" and n1 == n0 and n1 > 20, name + ": 5.4 «Alle Teile» – wieder alle %d Teile" % n1)
                    pt = treffer(pg, name, "() => !!BV.sel")
                    ok(pt is not None, name + ": 5.4 Tippen ins Bild trifft ein Teil")
                    if pt:
                        s5 = pg.evaluate("() => BV.sel")
                        dtap(pg, name, *pt)
                        e = pg.evaluate("() => BV.api.einzel()")
                        ok(e["mode"] == "teil" and len(e["visible"]) == 1, name + ": 5.4 Doppeltipp – nur dieses Teil (%s, angetippt %s)" % (e["visible"], s5))
                        pg.click("#v-whole")
                        pg.wait_for_timeout(300)
                # ---- v6 beta
                if not nur:
                    pg.click("#g-case-v6")
                pg.wait_for_function("() => window.BV_V6 > 10 && BV.api.v6info().visible.length > 5", timeout=90000)
                pg.evaluate("() => { BV.inner = true; document.getElementById('v-inner').checked = true; BV.explode = 1; document.getElementById('v-exp').value = 1; bv('paint'); }")
                pg.wait_for_timeout(300)
                i0 = pg.evaluate("() => BV.api.v6info()")
                ok("servo1" in i0["visible"] and "horn1" in i0["visible"], name + ": v6 Explosion mit Innenleben zeigt den Pan-Servo und sein Horn")
                bild(pg, a, "mw_%s_2_v6_explosion" % name)
                pg.evaluate("() => g6Select('servo1')")
                pg.wait_for_timeout(200)
                ok(pg.locator("#g6-solo").is_visible() and "Servo MG90S (Drehen)" in pg.inner_text("#v3d-info"), name + ": v6 Pan-Servo angetippt – Name und Knopf «Nur dieses Teil zeigen»")
                pg.click("#g6-solo")
                pg.wait_for_timeout(400)
                i1 = pg.evaluate("() => BV.api.v6info()")
                ok(i1["visible"] == ["servo1"] and i1["solo"] == "servo1", name + ": v6 nur dieses Teil sichtbar (%s)" % i1["visible"])
                ok(i1["dist"] < 0.2, name + ": v6 Kamera rahmt das Teil ein (Abstand %.3f m statt 0,56)" % i1["dist"])
                info = pg.inner_text("#v3d-info")
                ok("Einzelteil" in info and "Grösse" in info and pg.locator("#g6-all").is_visible() and pg.locator("#v-whole").is_visible(),
                   name + ": v6 Einzelteil mit Grösse, «Alle Teile» unter dem Bild und bei der Ansicht")
                ok(pg.evaluate("() => document.getElementById('v-exp').disabled && document.getElementById('v-inner').disabled"), name + ": v6 Explosion / Innenleben ruhen")
                bx = pg.locator("#v3d canvas").bounding_box()
                d0 = pg.evaluate("() => BV.api.v6info().dist")
                if bx:                                         # turn it (drag): still only this part, the distance stays
                    pg.mouse.move(bx["x"] + bx["width"] * 0.4, bx["y"] + bx["height"] * 0.5)
                    pg.mouse.down()
                    pg.mouse.move(bx["x"] + bx["width"] * 0.7, bx["y"] + bx["height"] * 0.45, steps=6)
                    pg.mouse.up()
                    pg.wait_for_timeout(300)
                    i2 = pg.evaluate("() => BV.api.v6info()")
                    ok(i2["visible"] == ["servo1"] and abs(i2["dist"] - d0) < 0.01, name + ": v6 Teil allein lässt sich drehen")
                bild(pg, a, "mw_%s_3_v6_nur_pan-servo" % name)
                pg.click("#g6-all")
                pg.wait_for_timeout(400)
                i3 = pg.evaluate("() => BV.api.v6info()")
                ok(i3["solo"] == "" and len(i3["visible"]) == len(i0["visible"]) and i3["dist"] > 0.4 and pg.locator("#v-whole").is_hidden(),
                   name + ": v6 «Alle Teile» – wieder %d Teile, Kamera zurück" % len(i3["visible"]))
                pt = treffer(pg, name, "() => !!BV.sel6")
                ok(pt is not None, name + ": v6 Tippen ins Bild trifft ein Teil")
                if pt:
                    dtap(pg, name, *pt)
                    i4 = pg.evaluate("() => BV.api.v6info()")
                    ok(len(i4["visible"]) == 1 and i4["solo"] == i4["visible"][0], name + ": v6 Doppeltipp – nur dieses Teil (%s)" % i4["visible"])
                    pg.click("#v-whole")
                    pg.wait_for_timeout(300)
                    ok(pg.evaluate("() => BV.api.v6info().solo") == "", name + ": v6 Knopf bei der Ansicht bringt alle Teile zurück")
                if name == "handy":
                    for L, want in (("fr", "Toutes les pièces"), ("it", "Tutti i pezzi"), ("rm", "Tut las parts"), ("en", "All parts"), ("de", "Alle Teile")):
                        with pg.expect_navigation(wait_until="domcontentloaded", timeout=30000):
                            pg.evaluate("k => { langSet(k); }", L)
                        pg.wait_for_function("k => window.BV_V6 > 10 && LANG === k", arg=L, timeout=90000)
                        pg.evaluate("() => g6Solo('servo1')")
                        pg.wait_for_timeout(300)
                        ok(want in pg.inner_text("#g6-all") and want in pg.inner_text("#v-whole"), "%s: «%s»" % (L, want))
                        if L == "rm":
                            bild(pg, a, "mw_handy_4_v6_rm")
                        pg.evaluate("() => g6Solo('')")
                if not nur:
                    pg.click("#g-case-v5")
                    pg.wait_for_timeout(300)
                ok(not fe, name + ": keine JS-Fehler" + (" – " + " | ".join(fe[:3]) if fe else ""))
                ctx.close()
            br.close()
    finally:
        httpd.shutdown()


if __name__ == "__main__":
    sys.exit(main())
