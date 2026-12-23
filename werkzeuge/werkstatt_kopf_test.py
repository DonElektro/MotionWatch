#!/usr/bin/env python3
"""Test «Kopf bewegen» in «Bauen» (Gehäuse v6, Teil 639wd; real-build-kopf, Besitzer 13.12.2026: «Möchte, dass das alles nachgezogen
wird» – wie Sim 3.100.0, simulator3d/scripts/werkstatt_kopf.gd).

  python3 werkzeuge/werkstatt_kopf_test.py [--datei X.py] [--bilder ORDNER] [--ohne-browser]

A) ohne Browser: Selbsttest 639wd, Texte in de/fr/it/rm (Schieber, Grundstellung, Meldungen), Bereich aus den Servo-Einstellungen
   (geh6_kopf: 180° = ±90°, 280° = ±140°, Neigen ±70°), Anleitung in 5 Sprachen.
B) Browser (Playwright, Handy 390 × 844 DPR 2 hoch und iPad 820 × 1180, beide in der Hülle von «Mehr» geöffnet, und PC 1280 × 800 direkt):
   Block «Kopf bewegen» bei den Ansicht-Knöpfen, Schieber ±90° / ±70°, Grundstellung ohne Anstossen; Schieber ziehen = Kopf, Kamera,
   Lampe drehen (Pan × Tilt), Bügel nur Pan, Unterteil bleibt; ±90° / ±70° ohne Haube frei; mit «Haube» stösst der Kopf nach wenigen
   Grad an (rot, Meldung «Stösst an»); «⟲ Grundstellung» = 0° / 0°, kein Rot; Einzelteil = Schieber ruhen; Französisch; keine JS-Fehler.
Simulator: werkzeuge/werkstatt_kopf_test.gd (Job «Simulator · …»).
"""
import argparse
import base64
import glob
import math
import os
import re
import shutil
import sys
import tempfile
import threading

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
PW = "Werkstatt-" + base64.b16encode(os.urandom(4)).decode().lower()
KEYS = ("Move the head", "Pan (head)", "Tilt (head)", "Pan servo: + = to the right", "Tilt servo: + = up", "Head home position",
        "Head back to the transport position (0° / 0°)", "servo from the settings", "Pan ±%d° (%s) · Tilt ±%d° (as built)",
        "Nothing collides", "Collides (red)")


def neueste_datei():
    c = sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")), key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])
    return c[-1]


def qrot(q, v):
    """rotate v by the quaternion q = [x, y, z, w]"""
    x, y, z, w = q
    ix, iy, iz, iw = w * v[0] + y * v[2] - z * v[1], w * v[1] + z * v[0] - x * v[2], w * v[2] + x * v[1] - y * v[0], -x * v[0] - y * v[1] - z * v[2]
    return [ix * w + iw * -x + iy * -z - iz * -y, iy * w + iw * -y + iz * -x - ix * -z, iz * w + iw * -z + ix * -y - iy * -x]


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
    print("Werkstatt: Kopf bewegen · " + os.path.basename(datei), flush=True)
    home = tempfile.mkdtemp(prefix="mw_kopf_")
    os.environ["MOTIONWATCH_HOME"] = home
    try:
        ns = {"__name__": "mw_kopf_test", "__file__": datei}
        exec(compile(open(datei, encoding="utf-8").read(), datei, "exec"), ns)
        ns["DATA_DIR"] = home
        ns["log_event"] = lambda *x, **k: None
        ok(not str(ns["geh6_selftest"]()).startswith("WARNING"), "Selbsttest 639wd")
        for k in KEYS:
            ok(ns["DE"].get(k) and all(ns["TRX"][L].get(k) for L in ("fr", "it", "rm")), "Text in de/fr/it/rm: %s" % k)
        ok(ns["DE"].get("Pan (head)") == "Schwenken" and ns["DE"].get("Tilt (head)") == "Neigen" and ns["DE"].get("Head home position") == "Grundstellung",
           "Deutsch wie im Simulator: Schwenken / Neigen / Grundstellung")
        CFG = ns["CFG"]
        old = (CFG.get("servo_range"), CFG.get("pan_servo_range"))
        CFG["servo_range"], CFG["pan_servo_range"] = 180, 280
        ok(ns["geh6_kopf"]() == {"pan": 140.0, "tilt": 70}, "FT90M 280° in den Einstellungen = Schwenken ±140°, Neigen ±70°")
        CFG["servo_range"], CFG["pan_servo_range"] = old
        ok(ns["geh6_kopf"]()["pan"] == ns["servo_half"]("pan"), "Bereich = servo_half(pan) (%s°)" % ns["geh6_kopf"]()["pan"])
        ok("id=\"case-v6\"" in ns["HELP_PAGE"] and "Kopf bewegen" in ns["HELP_PAGE"] and all("<b>" in ns["HELP_X"].get(L, "") and
           {"fr": "Bouger la tête", "it": "Muovere la testa", "rm": "Mover il chau"}[L] in ns["HELP_X"].get(L, "") for L in ("fr", "it", "rm")),
           "Anleitung «Kopf bewegen» in 5 Sprachen")
        CFG.update(https_extra=False, lang="de", tausch_free_gb=0.05, setup_done=True, servo_range=180, pan_servo_range=0)
        assert ns["web_pw_set"](PW)[0]
        ws = ns["WebStream"](None)
        ws._serve = lambda app, ctx: None
        ws.start()
        if not a.ohne_browser:
            browser(ws, a, ok)
    finally:
        shutil.rmtree(home, ignore_errors=True)
    print("Werkstatt Kopf bewegen: " + ("OK" if not fehler else "FEHLGESCHLAGEN (%d)" % len(fehler)))
    return 1 if fehler else 0


KI = "() => BV.api.v6info().kopf"
WEG = "() => { const g = document.getElementById('gd-card'); if (g) g.style.display = 'none'; ['g2-ov', 'g2-spot', 'g2-bub'].forEach(i => { const e = document.getElementById(i); if (e) e.remove(); }); }"


def warte(pg):
    pg.wait_for_function("() => window.BV_V6 > 10 && BV.api.v6info().visible.length > 5", timeout=90000)


def setze(pg, frame, achse, wert):
    """like a finger on the slider: value + input event, then wait until the check ran"""
    frame.evaluate("([a, v]) => { const r = document.getElementById('v6-k-' + a); r.value = String(v); r.dispatchEvent(new Event('input', {bubbles: true})); }", [achse, wert])
    frame.wait_for_function("() => !BV.api.v6info().kopf.busy", timeout=30000)
    pg.wait_for_timeout(60)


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
            nur = os.environ.get("KOPF_NUR", "")
            for name, kw, huelle in (("handy", dict(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True, device_scale_factor=2), True),
                                     ("ipad", dict(viewport={"width": 820, "height": 1180}, is_mobile=True, has_touch=True, device_scale_factor=2), True),
                                     ("pc", dict(viewport={"width": 1280, "height": 800}), False)):
                if nur and name != nur:
                    continue
                ctx = br.new_context(http_credentials={"username": "admin", "password": PW}, **kw)
                pg = ctx.new_page()
                fe = []
                pg.on("pageerror", lambda e: fe.append(str(e)[:300]))
                pg.on("console", lambda m: fe.append("console: " + m.text[:200]) if m.type == "error" and "favicon" not in m.text else None)
                if huelle:                                    # aus «Mehr»: «Bauen» im Fenster der Hülle (wie auf dem Handy / iPad)
                    pg.goto(base + "/more", wait_until="domcontentloaded")
                    pg.wait_for_function("() => window.MWFX && document.getElementById('m-build')", timeout=30000)
                    pg.wait_for_timeout(800)
                    pg.evaluate(WEG)
                    pg.click("#m-build")
                    pg.wait_for_function("() => { const f = document.querySelector('.fx-win iframe'); try { return f && f.contentWindow.BV && f.contentWindow.BV.api && f.contentWindow.BV.api.v6info; } catch (e) { return false; } }", timeout=90000)
                    fr = [f for f in pg.frames if "/build" in f.url][0]
                    ok(pg.locator(".fx-win").is_visible(), name + ": «Bauen» in der Hülle (Fenster mit ×)")
                    pg.evaluate(WEG)
                else:
                    pg.goto(base + "/build#uebersicht", wait_until="domcontentloaded")
                    fr = pg.main_frame
                fr.wait_for_function("() => window.BV_READY > 0 && BV.api && BV.api.v6info", timeout=90000)
                if not fr.evaluate("() => document.body.classList.contains('v6')"):
                    fr.click("#g-case-v6")
                warte(fr)
                fr.evaluate("() => { const d = document.getElementById('wk-v6-kopf'); if (d) d.open = true; }")   # 639wl (4.96.0): «Kopf bewegen» is a fold, closed at first
                kb = fr.locator("#v6-kopf")
                ok(kb.is_visible() and fr.locator("#v3d-ctl #v6-kopf").count() == 1, name + ": Block «Kopf bewegen» bei den Ansicht-Knöpfen")
                # the block may be drawn anew while the page is still loading (slow computer): open it until its text stands there
                da = False
                for _i in range(40):
                    tx = fr.evaluate("() => { const d = document.getElementById('wk-v6-kopf'); if (d && !d.open) d.open = true; const b = document.querySelector('#v6-kopf summary > b'); "
                                     "return [b ? b.innerText.trim() : '', (document.getElementById('v6-kopf') || {}).innerText || '']; }")
                    da = tx[0] == "Kopf bewegen" and "Schwenken" in tx[1] and "Neigen" in tx[1]
                    if da:
                        break
                    pg.wait_for_timeout(250)
                ok(da, name + ": «Kopf bewegen» · «Schwenken» · «Neigen»" + ("" if da else " (%s)" % str(tx)[:200]))
                rng = fr.evaluate("() => ['pan', 'tilt'].map(a => { const r = document.getElementById('v6-k-' + a); return [+r.min, +r.max]; })")
                ok(rng == [[-90, 90], [-70, 70]], name + ": Schieber ±90° / ±70° (%s)" % rng)
                sw = fr.evaluate("() => document.documentElement.scrollWidth <= innerWidth + 1")
                ok(sw, name + ": kein seitliches Scrollen")
                k = fr.evaluate(KI)
                ok(k["pan"] == 0 and k["tilt"] == 0 and not k["pairs"] and not k["red"], name + ": Grundstellung, nichts stösst an")
                ok(fr.locator("#v6-k-st").inner_text().startswith("✓") and fr.locator("#v6-k-grund").is_disabled(), name + ": «✓ Nichts stösst an», Grundstellung ruht")
                setze(pg, fr, "pan", 40)
                setze(pg, fr, "tilt", 30)
                k = fr.evaluate(KI)
                q = k["q"]
                fw = qrot(q["head"], [0, 0, -1])
                ok(abs(fw[1] - 0.5) < 0.03 and fw[0] > 0.5, name + ": Kopf geschwenkt (+40° rechts) und geneigt (+30° oben) %s" % [round(v, 2) for v in fw])
                ok(q["cam3"] == q["head"] and q["lens_w"] == q["head"], name + ": Kamera und Lampe drehen mit dem Kopf")
                yf = qrot(q["yoke"], [0, 0, -1])
                ok(abs(yf[1]) < 0.01 and abs(math.degrees(math.atan2(yf[0], -yf[2])) - 40) < 1 and q["turntable"] == q["yoke"], name + ": Bügel und Drehteller nur geschwenkt")
                ok(q["tub"] == [0, 0, 0, 1], name + ": Unterteil bleibt")
                ok(fr.locator("#v6-k-pan-v").inner_text() == "+40°" and fr.locator("#v6-k-tilt-v").inner_text() == "+30°", name + ": Anzeige +40° / +30°")
                if a.bilder and name == "handy":
                    pg.screenshot(path=os.path.join(a.bilder, name + "_1_geschwenkt.png"))
                    fr.locator("#v6-kopf").scroll_into_view_if_needed()
                    pg.screenshot(path=os.path.join(a.bilder, name + "_1b_schieber.png"))
                for p, t in ((90, 70), (-90, -70)):
                    setze(pg, fr, "pan", p)
                    setze(pg, fr, "tilt", t)
                    ok(not fr.evaluate(KI)["pairs"], name + ": ohne Haube %+d° / %+d°: nichts stösst an" % (p, t))
                fr.click("#v6-k-grund")
                fr.wait_for_function("() => !BV.api.v6info().kopf.busy", timeout=30000)
                fr.click("#v6-tg-haube")
                pg.wait_for_timeout(200)
                fr.wait_for_function("() => !BV.api.v6info().kopf.busy", timeout=30000)
                ok(not fr.evaluate(KI)["pairs"], name + ": mit Haube in Grundstellung frei")
                setze(pg, fr, "pan", 12)
                k = fr.evaluate(KI)
                ok(["head", "haube"] in k["pairs"] and "head" in k["red"] and "haube" in k["red"], name + ": mit Haube +12°: Kopf stösst an, Kopf + Haube rot (%s)" % k["pairs"])
                st = fr.locator("#v6-k-st")
                ok(st.inner_text().startswith("⚠ Stösst an (rot)") and "Transport-Haube" in st.inner_text() and "hit" in (st.get_attribute("class") or ""),
                   name + ": Meldung «⚠ Stösst an (rot): … Transport-Haube» rot")
                if a.bilder and name == "handy":
                    pg.screenshot(path=os.path.join(a.bilder, name + "_2_haube_rot.png"))
                    fr.evaluate("() => { BV.xray = true; const x = document.getElementById('v-xray'); if (x) x.checked = true; bv('paint'); }")
                    pg.wait_for_timeout(400)
                    fr.locator("#v3d").screenshot(path=os.path.join(a.bilder, name + "_3_rot_3d.png"))
                    fr.evaluate("() => { BV.xray = false; const x = document.getElementById('v-xray'); if (x) x.checked = false; bv('paint'); }")
                fr.click("#v6-k-grund")
                fr.wait_for_function("() => !BV.api.v6info().kopf.busy", timeout=30000)
                k = fr.evaluate(KI)
                ok(k["pan"] == 0 and k["tilt"] == 0 and not k["pairs"] and not k["red"], name + ": «⟲ Grundstellung» = 0° / 0°, kein Rot")
                fr.click("#v6-tg-haube")
                fr.evaluate("() => g6Solo('head')")
                pg.wait_for_timeout(150)
                ok(fr.locator("#v6-k-pan").is_disabled() and fr.locator("#v6-k-tilt").is_disabled(), name + ": Einzelteil – Schieber ruhen")
                fr.evaluate("() => g6Solo('')")
                # slow computer: the block was built before the language came (English) - applyI18n() afterwards sets its words
                r = fr.evaluate("() => { document.querySelectorAll('#v6-kopf [data-k6t]').forEach(e => { e.textContent = 'x'; }); applyI18n(); "
                                "return [...document.querySelectorAll('#v6-kopf [data-k6t]')].map(e => e.textContent); }")
                ok(r == ["Kopf bewegen", "Schwenken", "Neigen", "⟲ Grundstellung"], name + ": Sprache kommt erst nach dem Aufbau: Wörter werden nachgesetzt (%s)" % r)
                if name == "pc":
                    with pg.expect_navigation(wait_until="domcontentloaded", timeout=30000):
                        pg.evaluate("k => { langSet(k); }", "fr")
                    pg.wait_for_function("() => window.BV_READY > 0 && BV.api && BV.api.v6info && LANG === 'fr'", timeout=90000)
                    warte(pg)
                    pg.evaluate("() => { const d = document.getElementById('wk-v6-kopf'); if (d) d.open = true; }")   # 639wl (4.96.0): «Kopf bewegen» is a fold, closed at first
                    ok(pg.locator("#v6-kopf summary > b").inner_text().strip() == "Bouger la tête" and "Pivoter" in pg.locator("#v6-kopf").inner_text(),
                       name + ": Französisch «Bouger la tête» · «Pivoter»")
                    with pg.expect_navigation(wait_until="domcontentloaded", timeout=30000):
                        pg.evaluate("k => { langSet(k); }", "de")
                ok(not fe, name + ": keine JS-Fehler" + ("" if not fe else " – " + " | ".join(fe[:3])))
                ctx.close()
            br.close()
    finally:
        httpd.shutdown()


if __name__ == "__main__":
    sys.exit(main())
