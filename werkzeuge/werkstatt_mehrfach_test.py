#!/usr/bin/env python3
"""Test «mehrere Teile auswählen» in der Werkstatt «Bauen» (Gehäuse v6, Teil 639wd; real-werkstatt-mehrfach, Besitzer 10.12.2026).

Besitzer: «In der Werkstatt kann ich momentan nur ein Teil anwählen und mir dieses Einzel anzeigen lassen. Ich möchte aber auch
mehrere Teile anwählen können um mir nur die Teile anzeigen lassen…» – Antippen = dazu / weg, im 3D-Bild, mit Häkchen in der
Teileliste und mit Gruppen-Knöpfen; ausgewählte Teile blau; «Nur Auswahl» und «Auswahl leeren»; im Simulator gleich.

  python3 werkzeuge/werkstatt_mehrfach_test.py [--datei X.py] [--bilder ORDNER] [--ohne-browser]

A) ohne Browser: die Gruppen (geh6_gruppen) kommen aus den Modell-Daten (Klebehalter K1–K4 = kleb_*, Sockel / Drehteil / Kopf =
   «gruppe», Druck- / Zukaufteile = «druck»; Haube, Stopfen und Halter mit eigenem Knopf nicht in den grossen Gruppen); dieselben
   Regeln stehen in werkstatt_v6.gd gruppen(); Texte in de / fr / it / rm; Anleitung in 5 Sprachen; Selbsttest 639wd.
B) Browser (Playwright, Handy 390 × 844 hoch und PC 1280 × 800): zwei Teile per Antippen (api) = beide blau und in der Auswahl,
   nochmals antippen = weg; Doppeltipp-Weg (zweites Tippen behält das Teil) + «Nur dieses Teil zeigen» geht weiter; Häkchen in der
   Teileliste beim 3D und im Reiter «Teile»; Gruppe «Klebehalter» = K1–K4 (Knopf blau), nochmals = weg; «Nur Auswahl» = nur die
   Auswahl sichtbar, Kamera rahmt sie, Knopf blau; Explosion wirkt weiter; «Ansicht zurücksetzen» rahmt wieder die Auswahl;
   «Auswahl leeren» = alles wieder, «Nur Auswahl» aus; ein echtes Tippen ins Bild nimmt ein Teil dazu und wieder heraus;
   Französisch; keine JS-Fehler. Bilder (Handy) nach --bilder.
Simulator: werkzeuge/werkstatt_mehrfach_test.gd (Job «Simulator · …»).
"""
import argparse
import base64
import glob
import json
import os
import re
import shutil
import sys
import tempfile
import threading

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
GEH = os.path.join(REPO, "simulator3d", "inhalte", "gehaeuse")
PW = "Werkstatt-" + base64.b16encode(os.urandom(4)).decode().lower()
KLEB = ["kleb_mic", "kleb_usb", "kleb_pca", "kleb_pam"]
TEXTE = {"Selection": "Auswahl", "Only the selection": "Nur Auswahl", "Clear the selection": "Auswahl leeren", "Adhesive holders": "Klebehalter",
         "Base parts": "Sockel", "Pan parts": "Drehteil", "Head parts": "Kopfteile", "Printed parts": "Druckteile", "Bought parts": "Zukaufteile",
         "%d parts selected": "%d Teile ausgewählt", "Tick parts": "Teile ankreuzen"}


def neueste_datei():
    c = sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")), key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])
    return c[-1]


def gruppen_erwartet(M):
    """the same rules as geh6_gruppen (639wd) and gruppen() in werkstatt_v6.gd - written again here"""
    um = {"haube", "stopfen", "halter_hinten", "halter"}
    T = M["teile"]
    g = {"kleb": [e["id"] for e in T if e["id"].startswith("kleb_")]}
    for k in ("base", "pan", "tilt"):
        g[k] = [e["id"] for e in T if e.get("gruppe") == k and e["id"] not in um]
    g["druck"] = [e["id"] for e in T if e.get("druck") and e["id"] not in um]
    g["kauf"] = [e["id"] for e in T if not e.get("druck") and e["id"] not in um]
    return g


def daten(ns, ok):
    M = json.load(open(os.path.join(GEH, "gehaeuse_v6_beta_modell.json"), encoding="utf-8"))
    G = {g["id"]: g["teile"] for g in ns["geh6_gruppen"](M)}
    ok(G == gruppen_erwartet(M), "Gruppen aus den Modell-Daten: " + ", ".join("%s %d" % (k, len(v)) for k, v in G.items()))
    ok(G.get("kleb") == KLEB, "Gruppe Klebehalter = K1–K4 (Teile 38–41)")
    ok(list(G) == ["kleb", "base", "pan", "tilt", "druck", "kauf"], "Reihenfolge der Gruppen-Knöpfe")
    gd = open(os.path.join(REPO, "simulator3d", "scripts", "werkstatt_v6.gd"), encoding="utf-8").read()
    m = re.search(r'^const UMSCHALT := \[([^\]]*)\]', gd, re.M)
    sim_um = re.findall(r'"([a-z_]+)"', m.group(1)) if m else []
    mw_um = list(ns["GEH6_UMSCHALT"])
    # real-v7-beta2: die Regenhaube (nur im v7-Modell) darf im Simulator schon stehen, wenn die MoveEye noch die ältere ist (Übergang)
    ok(set(mw_um) <= set(sim_um) and set(sim_um) - set(mw_um) <= {"regenhaube", "u_teil", "gummiband"} and "func gruppen()" in gd
       and all('"%s"' % k in gd for k in G), "Simulator: dieselben Gruppen-Regeln (werkstatt_v6.gd gruppen(), UMSCHALT %s)" % ", ".join(sim_um))
    for k, de in TEXTE.items():
        ok(ns["DE"].get(k) == de and all(ns["TRX"][L].get(k) for L in ("fr", "it", "rm")), "Text in de/fr/it/rm: %s = %s" % (k, de))
    sim = json.load(open(os.path.join(REPO, "simulator3d", "i18n", "texte.json"), encoding="utf-8"))
    for de in TEXTE.values():
        ok(all(str((sim.get(de) or {}).get(L, "")).strip() for L in ("en", "fr", "it", "rm")), "Simulator-Text en/fr/it/rm: %s" % de)
    ok("Mehrere Teile" in ns["HELP_PAGE"] and "Several parts" in ns["HELP_PAGE"]
       and all(w in ns["HELP_X"].get(L, "") for L, w in (("fr", "Plusieurs pièces"), ("it", "Più pezzi"), ("rm", "Pliras parts"))),
       "Anleitung (Bauen) in 5 Sprachen")
    ok(not str(ns["geh6_selftest"]()).startswith("WARNING"), "Selbsttest 639wd")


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
    print("Werkstatt: mehrere Teile auswählen · " + os.path.basename(datei), flush=True)
    home = tempfile.mkdtemp(prefix="mw_mehrfach_")
    os.environ["MOTIONWATCH_HOME"] = home
    try:
        ns = {"__name__": "mw_mehrfach_test", "__file__": datei}
        exec(compile(open(datei, encoding="utf-8").read(), datei, "exec"), ns)
        ns["DATA_DIR"] = home
        ns["log_event"] = lambda *x, **k: None
        daten(ns, ok)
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
    print("Werkstatt mehrere Teile: " + ("OK" if not fehler else "FEHLGESCHLAGEN (%d)" % len(fehler)))
    return 1 if fehler else 0


def bild(pg, a, n):
    if a.bilder:
        pg.locator("#v3d").scroll_into_view_if_needed()
        pg.wait_for_timeout(300)
        bx = pg.locator("#v3d").bounding_box()
        cb = pg.locator("#v3d-info").bounding_box()
        if bx:
            h = (cb["y"] + cb["height"] - bx["y"]) if cb else bx["height"]
            sy = pg.evaluate("() => window.scrollY")
            pg.screenshot(path=os.path.join(a.bilder, n + ".png"), clip={"x": 0, "y": max(0, bx["y"] + sy - 4), "width": pg.viewport_size["width"], "height": min(h + 12, 1400)},
                          full_page=True)


INFO = "() => BV.api.v6info()"


def warte_v6(pg):
    pg.wait_for_function("() => window.BV_V6 > 10 && BV.api.v6info().visible.length > 5", timeout=90000)


def acc_farbe(pg):
    return pg.evaluate("() => { const d = document.createElement('i'); d.style.color = 'var(--acc)'; document.body.appendChild(d); const c = getComputedStyle(d).color; d.remove(); return c; }")


def ist_blau(pg, sel, acc):
    loc = pg.locator(sel)
    return "on" in (loc.get_attribute("class") or "") and loc.evaluate("b => getComputedStyle(b).backgroundColor") == acc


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
                pg.evaluate("() => { const d = document.getElementById('wk-v6-ms'); if (d) d.open = true; }")   # 639wl (4.96.0): «Auswahl» is a fold, closed at first
                acc = acc_farbe(pg)
                i0 = pg.evaluate(INFO)
                n0 = len(i0["visible"])
                ok(pg.locator("#v3d-ctl #v6-ms").is_visible() and i0["ms"] == [] and not i0["only"], name + ": Leiste «Auswahl» bei den Ansicht-Knöpfen, leer")
                ok(pg.locator("#v6-only").is_disabled() and pg.locator("#v6-clear").is_disabled(), name + ": leer – «Nur Auswahl» / «Auswahl leeren» ruhen")
                ok(pg.locator("#v6-only").inner_text().strip() == "Nur Auswahl" and pg.locator("#v6-clear").inner_text().strip() == "Auswahl leeren",
                   name + ": «Nur Auswahl» · «Auswahl leeren»")
                ok(pg.locator("#v6-gr button").count() == 6 and pg.locator("#v6-gr-kleb").inner_text().strip() == "Klebehalter · 4",
                   name + ": 6 Gruppen-Knöpfe, «Klebehalter · 4»")
                ok(pg.locator("#v6-tg button").count() == 2, name + ": «Haube» · «Halterung» bleiben (2 Knöpfe)")
                # tap = add / remove
                pg.evaluate("() => BV.api.toggle6('head')")
                pg.evaluate("() => BV.api.toggle6('tub')")
                pg.wait_for_timeout(200)
                i1 = pg.evaluate(INFO)
                ok(i1["ms"] == ["head", "tub"] and i1["sel"] == "tub", name + ": zwei Teile angetippt – beide in der Auswahl (%s)" % i1["ms"])
                ok({"head", "tub"} <= set(i1["blue"]) and len(i1["blue"]) == 2, name + ": beide blau markiert (%s)" % i1["blue"])
                ok("2 Teile ausgewählt" in pg.inner_text("#v6-ms") and "Auswahl" in pg.inner_text("#v3d-info"), name + ": «2 Teile ausgewählt»")
                ok(pg.locator("#g6-solo").is_visible(), name + ": «Nur dieses Teil zeigen» für das zuletzt angetippte Teil")
                pg.evaluate("() => BV.api.toggle6('head')")
                pg.wait_for_timeout(150)
                i2 = pg.evaluate(INFO)
                ok(i2["ms"] == ["tub"] and "head" not in i2["blue"], name + ": nochmals antippen – weg")
                # double-tap path: the 2nd tap keeps the part, then only this part
                pg.evaluate("() => { BV.onTap6('head'); BV.onTap6('head', true); BV.onSolo6('head'); }")
                pg.wait_for_timeout(300)
                i3 = pg.evaluate(INFO)
                ok(i3["solo"] == "head" and i3["visible"] == ["head"] and "head" in i3["ms"], name + ": Doppeltipp – nur dieses Teil, bleibt in der Auswahl")
                ok(pg.locator("#v6-only").is_disabled() and pg.locator("#v6-gr-kleb").is_disabled(), name + ": beim Einzelteil ruht die Auswahl-Leiste")
                pg.click("#g6-all")
                pg.wait_for_timeout(300)
                i4 = pg.evaluate(INFO)
                ok(i4["solo"] == "" and i4["ms"] == ["tub", "head"], name + ": «Alle Teile» – Auswahl bleibt (%s)" % i4["ms"])
                # ticks: the list next to the 3D view
                if not pg.evaluate("() => document.getElementById('v6-ml').open"):   # «Mein Bau» remembers open lists (also on the Pi)
                    pg.locator("#v6-ml summary").click()
                    pg.wait_for_timeout(150)
                ck = pg.locator('#v6-ml input.ck6[data-id="lid"]')
                ok(ck.is_visible() and not ck.is_checked() and pg.locator('#v6-ml input.ck6[data-id="head"]').is_checked(), name + ": Teileliste mit Häkchen (Kopf angehakt)")
                ck.check()
                pg.wait_for_timeout(150)
                ok("lid" in pg.evaluate(INFO)["ms"] and pg.locator("#v6-ml").evaluate("d => d.open"), name + ": Häkchen setzen = dazu (Liste bleibt offen)")
                pg.locator('#v6-ml input.ck6[data-id="lid"]').uncheck()
                pg.wait_for_timeout(150)
                ok("lid" not in pg.evaluate(INFO)["ms"], name + ": Häkchen weg = weg")
                ok(pg.locator('#v6-ml input.ck6[data-id="x1206"]').count() == 1, name + ": Zukaufteile auch in der Liste (X1206)")
                # group
                pg.click("#v6-gr-kleb")
                pg.wait_for_timeout(200)
                i5 = pg.evaluate(INFO)
                ok(set(KLEB) <= set(i5["ms"]) and set(KLEB) <= set(i5["blue"]) and set(KLEB) <= set(i5["visible"]), name + ": Gruppe «Klebehalter» – K1–K4 ausgewählt, blau, sichtbar")
                ok(ist_blau(pg, "#v6-gr-kleb", acc), name + ": Gruppen-Knopf blau wie die anderen aktiven Knöpfe")
                pg.click("#v6-gr-kleb")
                pg.wait_for_timeout(150)
                i6 = pg.evaluate(INFO)
                ok(not set(KLEB) & set(i6["ms"]) and "on" not in (pg.locator("#v6-gr-kleb").get_attribute("class") or ""), name + ": nochmals – K1–K4 wieder weg")
                pg.click("#v6-gr-kleb")
                pg.evaluate("() => { g6Toggle('tub'); g6Toggle('head'); }")   # K1–K4 only: small, inside the lower part
                pg.wait_for_timeout(150)
                # only the selection
                d0 = pg.evaluate(INFO)["dist"]
                pg.click("#v6-only")
                pg.wait_for_timeout(400)
                i7 = pg.evaluate(INFO)
                want = set(i7["ms"])
                ok(set(i7["visible"]) == want and want == set(KLEB) and i7["only"] and i7["framed"] == 1,
                   name + ": «Nur Auswahl» – nur die %d ausgewählten Teile sichtbar" % len(want))
                ok(i7["dist"] < d0, name + ": Kamera rahmt die Auswahl (%.3f statt %.3f m)" % (i7["dist"], d0))
                ok(ist_blau(pg, "#v6-only", acc) and pg.locator("#v6-only").get_attribute("aria-pressed") == "true", name + ": «Nur Auswahl» blau")
                bild(pg, a, name + "_mehrfach_nur_auswahl")
                pg.evaluate("() => { BV.explode = 1; document.getElementById('v-exp').value = 1; bv('paint'); }")
                pg.wait_for_timeout(200)
                i8 = pg.evaluate(INFO)
                ok(set(i8["visible"]) == want, name + ": Explosion mit «Nur Auswahl» – weiter nur die Auswahl")
                pg.evaluate("() => { BV.explode = 0; document.getElementById('v-exp').value = 0; bv('paint'); }")
                pg.evaluate("() => bv('reset')")
                pg.wait_for_timeout(200)
                ok(abs(pg.evaluate(INFO)["dist"] - i7["dist"]) < 0.05, name + ": «Ansicht zurücksetzen» rahmt wieder die Auswahl")
                pg.evaluate("() => g6Select('servo1')")       # «Show the part in 3D» from a list: added
                pg.wait_for_timeout(150)
                ok("servo1" in pg.evaluate(INFO)["visible"], name + ": aus der Liste dazu gewählt – sichtbar mit «Nur Auswahl»")
                pg.click("#v6-clear")
                pg.wait_for_timeout(400)
                i9 = pg.evaluate(INFO)
                ok(i9["ms"] == [] and not i9["only"] and i9["blue"] == [] and len(i9["visible"]) == n0 and i9["dist"] > 0.4,
                   name + ": «Auswahl leeren» – nichts mehr blau, alle %d Teile, Kamera weit, «Nur Auswahl» aus" % len(i9["visible"]))
                # the parts tab: ticks too
                pg.evaluate("() => gTab('teile')")
                pg.wait_for_timeout(200)
                c2 = pg.locator('#g6-teile input.ck6[data-id="kleb_pca"]')
                ok(c2.is_visible(), name + ": Häkchen im Reiter «Teile»")
                c2.check()
                pg.wait_for_timeout(100)
                ok(pg.evaluate(INFO)["ms"] == ["kleb_pca"], name + ": Häkchen im Reiter «Teile» – K3 ausgewählt")
                pg.evaluate("() => gTab('uebersicht')")
                pg.wait_for_timeout(200)
                ok(pg.locator('#v6-ml input.ck6[data-id="kleb_pca"]').is_checked(), name + ": dieselbe Auswahl in der Liste beim 3D")
                pg.click("#v6-clear")
                # a real tap in the picture: add, a second (slow) tap: remove
                pg.locator("#v3d").scroll_into_view_if_needed()
                bx = pg.locator("#v3d canvas").bounding_box()
                hit = None
                for fx, fy in ((0.5, 0.55), (0.5, 0.65), (0.45, 0.75), (0.55, 0.45), (0.5, 0.35), (0.4, 0.6), (0.6, 0.6)):
                    x, y = bx["x"] + bx["width"] * fx, bx["y"] + bx["height"] * fy
                    (pg.touchscreen.tap if name == "handy" else pg.mouse.click)(x, y)
                    pg.wait_for_timeout(600)
                    if pg.evaluate(INFO)["ms"]:
                        hit = (x, y)
                        break
                ok(hit is not None, name + ": Tippen ins Bild nimmt ein Teil dazu (%s)" % pg.evaluate(INFO)["ms"])
                if hit:
                    (pg.touchscreen.tap if name == "handy" else pg.mouse.click)(*hit)
                    pg.wait_for_timeout(600)
                    ok(pg.evaluate(INFO)["ms"] == [], name + ": nochmals tippen – wieder heraus")
                if name == "handy":
                    pg.evaluate("() => { g6Group('kleb'); BV.api.toggle6('pca'); }")
                    pg.wait_for_timeout(200)
                    bild(pg, a, name + "_mehrfach_auswahl")
                    pg.click("#v6-clear")
                if name == "pc":
                    with pg.expect_navigation(wait_until="domcontentloaded", timeout=30000):
                        pg.evaluate("k => { langSet(k); }", "fr")
                    pg.wait_for_function("() => window.BV_READY > 0 && BV.api && BV.api.v6info && LANG === 'fr'", timeout=90000)
                    warte_v6(pg)
                    pg.evaluate("() => { const d = document.getElementById('wk-v6-ms'); if (d) d.open = true; }")   # 639wl (4.96.0): «Auswahl» is a fold, closed at first
                    ok(pg.locator("#v6-only").inner_text().strip() == "Seulement la sélection" and pg.locator("#v6-clear").inner_text().strip() == "Vider la sélection"
                       and pg.locator("#v6-gr-kleb").inner_text().strip().startswith("Supports collés"), name + ": Französisch")
                    with pg.expect_navigation(wait_until="domcontentloaded", timeout=30000):
                        pg.evaluate("k => { langSet(k); }", "de")
                ok(not fe, name + ": keine JS-Fehler" + ("" if not fe else " – " + " | ".join(fe[:3])))
                ctx.close()
            br.close()
    finally:
        httpd.shutdown()


if __name__ == "__main__":
    sys.exit(main())
