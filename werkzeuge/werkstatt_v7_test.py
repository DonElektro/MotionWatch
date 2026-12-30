#!/usr/bin/env python3
"""Test Gehäuse v7 Beta in der Werkstatt «Bauen» (MoveEye, Teile 639vg / 639wg und die Linien in 639wd / 639wf; real-v7-beta1, Beta-2:
real-v7-beta2 mit Regenhaube 42 + U-Teil 45 und Knopf «Regenhaube», Besitzer 15.12.2026 08:45 / 09:16).

Besitzer 14.12.2026 19:16: «… dass alles in der Werkstatt von MoveEye landet als Beta Version d.h. das jetzige Modell bleibt nach wie vor
auf der Homepage»; Fragebogen 21:44: dritte Wahl, Spezialteile bleiben, 3D-Modell «Alle wie v6», Platte zusammenstellen mit v7;
21:48: Beta-1 ohne Regenhaube 42, Bau-Infos 5 Sprachen mit «Beta – ungetestet» und Nachmessen.

  python3 werkzeuge/werkstatt_v7_test.py [--datei X.py] [--bilder ORDNER] [--ohne-browser]

A) ohne Browser: werkzeuge/gehaeuse_v7_beta.py --pruefen (Daten, Modell, ZIP, Pin, 639vg); v6 Byte für Byte wie main (v6_beta.json,
   Modell, Beta-ZIP, erwartet.json, 639vd, Quellcode/v6); ZIP mit Teil 42 / 45 und allen angebotenen Dateien; Selbsttest 639wg + 639wd;
   Texte de/fr/it/rm; Routen: Modell aus dem Repository und (Pi ohne Repository) vom Release mit Grösse + SHA-256 (verändert = abgelehnt),
   ZIP-Download mit Pin (verändert / zu gross abgelehnt), einzelne Dateien, Pfad-Tricks 404, «Platte zusammenstellen» mit v7-Teilen (3MF).
B) Browser (Playwright, Handy 390 × 844 DPR 2 und PC 1280 × 800): Wahl «v6 (Standard) · v7 Beta (ungetestet)» (5.4 nur wenn angeboten),
   v7 wählen = Hinweis «ungetestet» + Nachmessen, eigenes Modell (keine K1–K4 einzeln), Teile / Einkauf / Drucken / Montage v7, ZIP-Link
   v7, Haube-Knopf, Auswahl, Kopf-Schieber, Platte zusammenstellen zeigt «Gehäuse v7 Beta», nach dem Neuladen gemerkt, zurück auf v6 =
   v6-Modell, Französisch, keine JS-Fehler. Bilder nach --bilder. Simulator: werkzeuge/werkstatt_v7_test.gd.
   Beta-2: Knopf «Regenhaube» (42, 45, Gummiband) nur bei v7, höchstens eine Haube aufs Mal, Farbe anders als die Transporthaube 34.
Übergang (Besitzer: Sim / Gehäuse zuerst veröffentlichen, MoveEye danach): hat die gebaute MoveEye noch einen älteren Release
(GEH7_PIN tag ≠ v7_beta.json), prüft der Test nur A) Daten / Modell / ZIP – die MoveEye selbst ist dann die schon veröffentlichte und
wird mit dem nächsten MoveEye-Release (639vg --daten, volles CI) ganz geprüft.
"""
import argparse
import base64
import glob
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import zipfile

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
GEH = os.path.join(REPO, "simulator3d", "inhalte", "gehaeuse")
PW = "Werkstatt-" + base64.b16encode(os.urandom(4)).decode().lower()
V6_GLEICH = ["simulator3d/inhalte/gehaeuse/v6_beta.json", "simulator3d/inhalte/gehaeuse/gehaeuse_v6_beta.glb",
             "simulator3d/inhalte/gehaeuse/gehaeuse_v6_beta_modell.json", "hardware/gehaeuse_v6_beta/MoveEye_Gehaeuse_v6_Beta.zip",
             "hardware/gehaeuse_v6_beta/erwartet.json", "quelle/639vd_daten_v6_beta.py", "hardware/gehaeuse/Quellcode/v6", "hardware/gehaeuse/bau.json"]


def neueste_datei():
    c = sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")), key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])
    return c[-1]


def fake_zip(beta):
    top = beta["zip_ordner"] + "/"
    names = [t["datei"] for t in beta["teile"]] + [p["datei"] for p in beta["platten"]] + list(beta["dokumente"])
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w", zipfile.ZIP_STORED) as z:
        for n in names:
            z.writestr(top + n, ("solid " + n + "\n").encode() if n.endswith(".stl") else ("# " + n + "\n").encode())
    return b.getvalue()


def daten(ok):
    r = subprocess.run([sys.executable, os.path.join(HIER, "gehaeuse_v7_beta.py"), "--pruefen"], capture_output=True, text=True)
    ok(r.returncode == 0, "gehaeuse_v7_beta.py --pruefen: " + (r.stdout + r.stderr).strip()[-300:])
    D = json.load(open(os.path.join(GEH, "v7_beta.json"), encoding="utf-8"))
    ok("ungetestet" in D["hinweis"]["de"].lower() and all(D["hinweis"][L] for L in ("de", "en", "fr", "it", "rm")), "Hinweis «Beta – ungetestet» in 5 Sprachen")
    nrs = [t["nr"] for t in D["teile"]]
    ok({"01", "02", "06", "07", "15", "16", "34", "42", "43", "44", "45"} <= set(nrs) and not {"38", "39", "40", "41"} & set(nrs),
       "Teile: Beta-2 mit Regenhaube 42 + U-Teil 45, K1–K4 fest im Unterteil (%d Teile)" % len(nrs))
    nm = " ".join(n["de"] for n in D["nachmessen"])
    ok(all(w in nm for w in ("Bandzug", "Schraubhalt", "U-Teil", "8°", "Lampe weiss", "3,6°", "Lichtkegel")), "Nachmessen Beta-2: Bandzug, Schraubhalt, U-Teil 8°, Lampe 3,6°, Lichtkegel")
    ek = " ".join(b["name"]["de"] for b in D["einkauf"])
    ok("Kunststoffschraube 3 × 10" in ek and "Gummiband" in ek and "ANNAHME" in ek, "Einkauf Beta-2: 4 Kunststoffschrauben 3 × 10, Gummiband (Länge als Annahme)")
    M = json.load(open(os.path.join(GEH, "gehaeuse_v7_beta_modell.json"), encoding="utf-8"))
    F = {m["id"]: m for m in M["teile"]}
    ok({"regenhaube", "u_teil", "gummiband"} <= set(F) and F["regenhaube"]["farbe"] != F["haube"]["farbe"], "Modell: Regenhaube 42, U-Teil 45, Gummiband (Farbe ≠ Transporthaube 34)")
    z = os.path.join(REPO, "hardware", "gehaeuse_v7_beta", "MoveEye_Gehaeuse_v7_Beta.zip")
    ns = set(zipfile.ZipFile(z).namelist())
    ok(any("_42_Regenhaube" in n for n in ns) and any("_45_" in n for n in ns) and not any("vergleich" in n.lower() for n in ns)
       and all(D["zip_ordner"] + "/" + n in ns for n in [t["datei"] for t in D["teile"]] + [p["datei"] for p in D["platten"]] + D["dokumente"]),
       "Beta-ZIP: alle angebotenen Dateien, mit Teil 42 / 45, ohne Skizzen-Vergleich (%d Dateien)" % len(ns))
    E = json.load(open(os.path.join(REPO, "hardware", "gehaeuse_v7_beta", "erwartet.json"), encoding="utf-8"))
    ok(re.fullmatch(r"geh7-beta-\d+", E["tag"]) and E["tag"] == D["download"]["tag"], "eigener Tag %s (erwartet.json = Pin)" % E["tag"])
    # v6 bleibt Byte für Byte (gegenüber main), wenn git und origin/main da sind
    g = subprocess.run(["git", "-C", REPO, "diff", "--stat", "origin/main", "--"] + V6_GLEICH, capture_output=True, text=True)
    if g.returncode == 0:
        ok(not g.stdout.strip(), "v6 unverändert gegenüber main (%s)" % (g.stdout.strip().splitlines()[-1] if g.stdout.strip() else "keine Änderung"))
    return D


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
    print("Gehäuse v7 Beta · " + os.path.basename(datei), flush=True)
    D = daten(ok)
    sys.path.insert(0, HIER)
    from piper_test import Srv
    home = tempfile.mkdtemp(prefix="mw_v7beta_")
    os.environ["MOTIONWATCH_HOME"] = home
    try:
        ns = {"__name__": "mw_v7beta_test", "__file__": datei}
        exec(compile(open(datei, encoding="utf-8").read(), datei, "exec"), ns)
        ns["DATA_DIR"] = home
        ns["log_event"] = lambda *x, **k: None
        if ns["GEH7_PIN"]["tag"] != D["download"]["tag"]:
            print("  (Übergang: %s hat noch %s, die Daten %s – MoveEye-Teil kommt mit dem nächsten MoveEye-Release)"
                  % (os.path.basename(datei), ns["GEH7_PIN"]["tag"], D["download"]["tag"]), flush=True)
            st = ns["geh7_selftest"]()
            ok(isinstance(st, str) and (not st.startswith("WARNING") or "comes with the next MoveEye release" in st), "Selbsttest 639wg (Übergang): " + str(st)[:120])
            print("Werkstatt v7 Beta (Übergang): " + ("OK" if not fehler else "FEHLGESCHLAGEN (%d)" % len(fehler)))
            return 1 if fehler else 0
        st = ns["geh7_selftest"]()
        ok(isinstance(st, str) and not st.startswith("WARNING"), "Selbsttest 639wg: " + str(st))
        st6 = ns["geh6_selftest"]()
        ok(isinstance(st6, str) and not st6.startswith("WARNING"), "Selbsttest 639wd (v6 unverändert): " + str(st6)[:80])
        beta = ns["GEH7_BETA"]
        ok(beta == {k: v for k, v in D.items() if not k.startswith("_")}, "MoveEye und Simulator haben dieselben v7-Daten")
        for k, de, fr in (("v7 beta (untested)", "v7 Beta (ungetestet)", "v7 bêta (non testé)"), ("Case v7 beta", "Gehäuse v7 Beta", "Boîtier v7 bêta")):
            ok(ns["DE"].get(k) == de and ns["TRX"]["fr"].get(k) == fr and all(ns["TRX"][L].get(k) for L in ("it", "rm")), "Text de/fr/it/rm: " + de)
        ok("GEH7_GLB = {" in open(datei, encoding="utf-8").read() and "GEH7_PIN = {" in open(datei, encoding="utf-8").read(), "Pins in der signierten Hauptdatei")
        CFG = ns["CFG"]
        CFG.update(https_extra=False, lang="de", tausch_free_gb=0.05, setup_done=True)
        assert ns["web_pw_set"](PW)[0]
        ws = ns["WebStream"](None)
        ws._serve = lambda app, ctx: None
        ws.start()
        c = ws.app.test_client(use_cookies=False)
        H = {"Authorization": "Basic " + base64.b64encode(("admin:" + PW).encode()).decode()}
        t = c.get("/build", headers=H).get_data(as_text=True)
        ok('"k":"v7"' in t and '"zip":"/build/v7beta.zip"' in t and "/*GEH6" not in t, "/build enthält die Linie v7 (Daten, Adressen)")
        GP = ns["GEH7_GLB"]
        r = c.get("/build/gehaeuse_v7_beta.glb?v=" + GP["sha256"][:16], headers=H)
        g = r.get_data()
        ok(r.status_code == 200 and g[:4] == b"glTF" and hashlib.sha256(g).hexdigest() == GP["sha256"], "/build/gehaeuse_v7_beta.glb = Modell (%d KB)" % (len(g) // 1024))
        srv = Srv()
        gp = "/" + ns["GEH7_PIN"]["tag"] + "/" + GP["datei"]
        srv.files[gp] = g
        ns["GEH7_GLB_SRC"].update(url=srv.url + gp.lstrip("/"), repo=False)
        ns["_BAU3D_CACHE"].pop("glb7", None)
        srv.tamper.add(gp)
        r = c.get("/build/gehaeuse_v7_beta.glb", headers=H)
        ok(r.status_code == 503, "Pi ohne Repository: verändertes Modell abgelehnt (%d)" % r.status_code)
        srv.tamper.discard(gp)
        r = c.get("/build/gehaeuse_v7_beta.glb", headers=H)
        ok(r.status_code == 200 and r.get_data() == g, "Pi ohne Repository: Modell vom Release geholt und geprüft")
        ns["GEH7_GLB_SRC"]["repo"] = True
        # ZIP: Ersatz-ZIP mit eigenem Pin
        pin0 = dict(ns["GEH7_PIN"])
        fz = fake_zip(beta)
        pfad = "/" + pin0["tag"] + "/" + pin0["datei"]
        srv.files[pfad] = fz
        ns["GEH7_PIN"].update(groesse=len(fz), sha256=hashlib.sha256(fz).hexdigest())
        ns["GEH7_SRC"]["url"] = srv.url + pin0["tag"] + "/" + pin0["datei"]
        j = c.get("/api/v7beta", headers=H).get_json() or {}
        ok(j.get("ok") and not j.get("have") and j.get("tag") == pin0["tag"], "/api/v7beta: noch nicht da")
        r = c.get("/build/platte?t=v7:16:1", headers=H)
        ok(r.status_code == 503 and "v7" in r.get_data(as_text=True), "Platte mit v7-Teil ohne ZIP: Hinweis «zuerst laden» (%d)" % r.status_code)
        srv.tamper.add(pfad)
        okk, err = ns["geh7_download"](wait=True)
        ok(not okk and not os.path.exists(ns["geh7_path"]()) and not os.path.exists(ns["geh7_path"]() + ".part"), "veränderte Datei abgelehnt (%s)" % err)
        srv.tamper.discard(pfad)
        srv.extra = b"x" * 5
        okk, err = ns["geh7_download"](wait=True)
        ok(not okk and not os.path.exists(ns["geh7_path"]()), "zu grosse Datei abgelehnt")
        srv.extra = b""
        r = c.get("/build/v7beta.zip", headers=H)
        ok(r.status_code in (202, 503) and "‹ " in r.get_data(as_text=True) and "/build#drucken" in r.get_data(as_text=True), "/build/v7beta.zip ohne Datei: Warteseite mit «‹ Zurück» (%d)" % r.status_code)
        for _i in range(100):
            if not ns["GEH7_DL"]["running"]:
                break
            time.sleep(0.05)
        ns["GEH7_DL"]["msg"] = ""
        okk, err = ns["geh7_download"](wait=True)
        ok(okk and ns["geh7_have"](), "richtige Datei geladen und geprüft")
        r = c.get("/build/v7beta.zip", headers=H)
        ok(r.status_code == 200 and r.get_data() == fz, "/build/v7beta.zip liefert genau die geprüfte Datei")
        n0 = [t_["datei"] for t_ in beta["teile"] if t_["nr"] == "01"][0]
        r = c.get("/build/v7beta/datei/" + n0, headers=H)
        ok(r.status_code == 200 and r.get_data().startswith(b"solid STL/MoveEye_v7-Beta_01"), "eine STL aus dem ZIP (%s)" % n0)
        r = c.get("/build/v7beta/datei/Nachmessen_v7_Beta.md", headers=H)
        ok(r.status_code == 200 and r.mimetype == "text/plain", "Nachmessen als Text lesbar")
        for bad in ("Bilder/x.png", "../settings.json", "STL/../../x", "%2e%2e/LIESMICH.md", n0.replace("v7-Beta", "v6-Test")):
            ok(c.get("/build/v7beta/datei/" + bad, headers=H).status_code == 404, "nicht angebotene Datei 404: " + bad)
        ns["GEH7_PIN"].update(pin0)
        real = open(os.path.join(REPO, "hardware", "gehaeuse_v7_beta", "MoveEye_Gehaeuse_v7_Beta.zip"), "rb").read()
        srv.files[pfad] = real
        shutil.rmtree(os.path.dirname(ns["geh7_path"]()), ignore_errors=True)
        ns["_GEH7_OK"].clear()
        okk, err = ns["geh7_download"](wait=True)
        ok(okk and ns["geh7_have"](), "echtes Beta-ZIP über den Download-Weg = Pin")
        ok(all(ns["geh7_datei"](n)[0] for n in ns["geh7_namen"]()), "alle %d angebotenen Dateien im echten ZIP" % len(ns["geh7_namen"]()))
        r = c.get("/build/platte?t=v7:16:1,v7:15:2,v7:44:1", headers=H)
        b = r.get_data()
        ok(r.status_code == 200 and r.headers.get("Content-Disposition", "").endswith('.3mf"') and r.headers.get("X-Platten") == "1",
           "Platte zusammenstellen mit v7-Teilen: eine 3MF (%d KB)" % (len(b) // 1024))
        if r.status_code == 200:
            m = zipfile.ZipFile(io.BytesIO(b)).read("3D/3dmodel.model").decode()
            ok(m.count("<item ") == 4 and m.count("<object ") == 3, "3MF: 4 Stück, 3 Teile")
        r = c.get("/build/platte?t=v7:42:1,v7:45:1", headers=H)       # real-v7-beta2: Regenhaube 42 (249 × 232) allein aufs ganze Bett
        ok(r.status_code == 200 and r.headers.get("X-Platten") == "2" and not r.headers.get("X-Zu-Gross"),
           "Platte zusammenstellen mit 42 + 45: 2 Platten, 42 nicht «zu gross» (%s, %s)" % (r.status_code, r.headers.get("X-Platten")))
        T = ns["wp_teile"]()
        ok(len([t_ for t_ in T if t_["quelle"] == "v7"]) == len(beta["teile"]) and len([t_ for t_ in T if t_["quelle"] == "v6"]) == len(ns["GEH6_BETA"]["teile"]),
           "Liste: alle v6- und alle v7-Teile (je eine Gruppe)")
        if not a.ohne_browser:
            browser(ns, ws, a, ok, beta)
    finally:
        shutil.rmtree(home, ignore_errors=True)
    print("Werkstatt v7 Beta: " + ("OK" if not fehler else "FEHLGESCHLAGEN (%d)" % len(fehler)))
    return 1 if fehler else 0


def bild(pg, a, n):
    if a.bilder:
        pg.screenshot(path=os.path.join(a.bilder, n + ".png"))


def browser(ns, ws, a, ok, beta):
    from werkzeug.serving import make_server
    httpd = make_server("127.0.0.1", 0, ws.app, threaded=True)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    base = "http://127.0.0.1:%d" % httpd.server_port
    nur = bool(ns["geh6_nur"]())
    if a.bilder:
        os.makedirs(a.bilder, exist_ok=True)
    from playwright.sync_api import sync_playwright
    warte = "() => window.BV_V6 > 10 && BV.api.v6info().loaded === 2 && BV.api.v6info().visible.length > 5"
    try:
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=["--no-proxy-server", "--use-gl=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
            for name, kw in (("handy", dict(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True, device_scale_factor=2)),
                             ("pc", dict(viewport={"width": 1280, "height": 800}))):
                ctx = br.new_context(http_credentials={"username": "admin", "password": PW}, **kw)
                pg = ctx.new_page()
                fe = []
                pg.on("pageerror", lambda e: fe.append(str(e)[:300]))
                pg.on("console", lambda m: fe.append("console: " + m.text[:200]) if m.type == "error" and "favicon" not in m.text and "ERR_CONNECTION_REFUSED" not in m.text else None)   # the DruckStudio probe (localhost:5180, 639wf) after «Alle Gehäuseteile»
                pg.goto(base + "/build#uebersicht", wait_until="domcontentloaded")
                pg.wait_for_function("() => window.BV_READY > 0 && BV.api && BV.api.v6info", timeout=90000)
                if pg.evaluate("() => LANG") != "de":
                    with pg.expect_navigation(wait_until="domcontentloaded", timeout=30000):
                        pg.evaluate("k => { langSet(k); }", "de")
                    pg.wait_for_function("() => window.BV_READY > 0 && BV.api && BV.api.v6info && LANG === 'de'", timeout=90000)
                if not pg.evaluate("() => document.body.classList.contains('v6') && window.G6L && G6L.k === 'v6'"):
                    pg.click("#g-case-v6")
                pg.wait_for_function(warte, timeout=90000)
                v6vis = pg.evaluate("() => BV.api.v6info().visible")
                ok("kleb_mic" in v6vis, name + ": v6-Modell wie bisher (Klebehalter sichtbar)")
                ok(pg.locator("#g-case-v6").is_visible() and pg.locator("#g-case-v7").is_visible(), name + ": Wahl «v6 (Standard) · v7 Beta»")
                ok("ungetestet" in pg.inner_text("#g-case-v7") and "Standard" in pg.inner_text("#g-case-v6"), name + ": Beschriftung «v7 Beta (ungetestet)»")
                ok((pg.locator("#g-case-v5").count() == 0) == nur, name + ": 5.4 nur, wenn angeboten (%s)" % ("nicht angeboten" if nur else "angeboten"))
                ok(pg.evaluate("() => { const a = document.getElementById('g-case-v6'), b = document.getElementById('g-case-v7'); return !!(a.compareDocumentPosition(b) & 4); }"),
                   name + ": v7 steht hinter v6")
                pg.click("#g-case-v7")
                pg.wait_for_function("() => window.G6L && G6L.k === 'v7' && window.BV_V6 > 10 && BV.api.v6info().loaded === 2 && !BV.api.v6info().visible.includes('kleb_mic') && BV.api.v6info().visible.includes('tub')", timeout=90000)
                pg.evaluate("() => document.querySelectorAll('details.wk').forEach(d => { d.open = true; })")   # real-werkstatt-klappen: Bereiche aufklappen
                i7 = pg.evaluate("() => BV.api.v6info()")
                ok(i7["v5visible"] == 0 and "head" in i7["visible"] and "lid" in i7["visible"], name + ": v7-Modell (%d Teile sichtbar)" % len(i7["visible"]))
                ok(pg.locator("#g-case-v7.on").count() == 1 and pg.locator("#g-case-v6.on").count() == 0, name + ": Knopf v7 aktiv")
                w = pg.inner_text("#g6-warn")
                ok("ungetestet" in w and "Taster" in w and "Gummiband" in w, name + ": Hinweis «Beta – ungetestet» mit Nachmessen")
                ok("7" in pg.inner_text("#g-ver") and "BETA" in pg.inner_text("#g-ver"), name + ": Kopf «7 Beta-N BETA» (%s)" % pg.inner_text("#g-ver").strip()[:30])
                bild(pg, a, "mw_%s_1_v7" % name)
                pg.click("#v6-tg-haube")
                pg.wait_for_timeout(250)
                ok("haube" in pg.evaluate("() => BV.api.v6info().visible"), name + ": «Haube» zeigt die Transporthaube 34 Beta")
                # real-v7-beta2: Knopf «Regenhaube» (42, 45, Gummiband) – nur eine Haube aufs Mal
                ok(pg.locator("#v6-tg-regen").is_visible() and pg.inner_text("#v6-tg-regen").strip() == "Regenhaube", name + ": Knopf «Regenhaube» bei v7")
                pg.click("#v6-tg-regen")
                pg.wait_for_timeout(250)
                vis = pg.evaluate("() => BV.api.v6info().visible")
                ok({"regenhaube", "u_teil", "gummiband"} <= set(vis) and "haube" not in vis, name + ": «Regenhaube» zeigt 42, U-Teil 45, Gummiband – Transporthaube aus")
                ok(pg.locator("#v6-tg-haube.on").count() == 0 and pg.locator("#v6-tg-regen.on").count() == 1, name + ": nur eine Haube aufs Mal (Knöpfe)")
                bild(pg, a, "mw_%s_1b_regenhaube" % name)
                pg.click("#v6-tg-regen")
                pg.wait_for_timeout(150)
                ok("regenhaube" not in pg.evaluate("() => BV.api.v6info().visible"), name + ": «Regenhaube» aus")
                # gehaeuse-5: Kabel am Kopf biegen sich mit, Knöpfe Kabel / Geplante Teile / Kleinteile (ab Werk an, gemerkt)
                pg.wait_for_function("() => BV.kab7 && BV.kab7.info().st === 2", timeout=30000)
                pg.evaluate("() => { BV.inner = true; BV.api.paint(); }")
                I = lambda: pg.evaluate("() => BV.api.v6info()")
                k = I()["kabel"]
                ok("schrauben_regen" not in I()["visible"], name + ": Schrauben der Regenhaube nur mit der Regenhaube")
                ok(k["an"] and k["variante"] == "lang" and not k["zu_kurz"] and k["spitze"] > 20 and "kabel_schlaufe" not in I()["visible"] and "kabel_i2c" in I()["visible"],
                   name + ": Kabel am Kopf ab Werk sichtbar, die starre Schlaufe weg (Zeichnen %s ms)" % k["ms"])
                ok([pg.inner_text("#v6-art-" + x_).strip() for x_ in ("kabel", "geplant", "kleinteil")] == ["Kabel zeigen", "Geplante Teile", "Kleinteile"]
                   and pg.locator("#v6-art button.on").count() == 3, name + ": Knöpfe «Kabel zeigen» · «Geplante Teile» · «Kleinteile», alle an")
                pg.evaluate("() => { BV.k6.pan = 140; BV.k6.tilt = 40; BV.api.kopf6(true); }")
                ok(I()["kabel"]["an"] and not I()["kabel"]["zu_kurz"], name + ": Schwenken 140° / Neigen 40° – Kabel reicht")
                if a.bilder:
                    for n_, pan_, tilt_, yaw_ in (("a", 0, 0, 25), ("b", 140, 40, 25), ("c", -140, -40, -25)):
                        pg.evaluate("p => { BV.k6.pan = p[0]; BV.k6.tilt = p[1]; BV.api.kopf6(true); BV.api.ansicht(p[2], 28, 0.42); }", [pan_, tilt_, yaw_])
                        pg.locator("canvas").first.scroll_into_view_if_needed()
                        pg.evaluate("() => window.scrollBy(0, -160)")
                        bild(pg, a, "mw_%s_1c_kabel_%s" % (name, n_))
                pg.evaluate("() => { BV.tg6.regen = true; BV.api.kopf6(true); }")
                ok(I()["kabel"]["variante"] == "kurz" and I()["kabel"]["zu_kurz"], name + ": mit Regenhaube kurze Schlaufe, bei 140° zu kurz (rot)")
                pg.evaluate("() => { BV.tg6.regen = false; BV.k6.pan = 0; BV.k6.tilt = 0; BV.api.kopf6(true); }")
                pg.click("#v6-art-kabel")
                pg.wait_for_timeout(150)
                ok(not I()["kabel"]["an"] and not {"kabel_i2c", "kabel_i2c_2"} & set(I()["visible"]) and pg.locator("#v6-art-kabel.on").count() == 0, name + ": «Kabel zeigen» aus = alle Kabel weg")
                ok(pg.evaluate("() => JSON.parse(localStorage.getItem('mwbau-zeigen')).kabel === false"), name + ": Wahl gemerkt")
                pg.click("#v6-art-kabel")
                pg.click("#v6-art-geplant")
                pg.wait_for_timeout(150)
                ok(not {"relais", "relais_2"} & set(I()["visible"]) and "mikrofon" in I()["visible"], name + ": «Geplante Teile» aus")
                pg.click("#v6-art-geplant")
                pg.evaluate("() => { BV.explode = 1; BV.api.paint(); }")
                ok(not I()["kabel"]["an"], name + ": zerlegt ohne biegsame Kabel")
                pg.evaluate("() => { BV.explode = 0; BV.inner = false; BV.api.paint(); }")
                ok(not pg.evaluate("() => [...document.querySelectorAll('input.ck6')].some(c => /_\\d$/.test(c.dataset.id) && (G6L.m3.teile.find(e => e.id === c.dataset.id) || {}).teil_von)"),
                   name + ": weitere Farben stehen nicht in der Teileliste")
                pg.evaluate("() => g6Select('tub')")
                pg.wait_for_timeout(200)
                ok("tub" in pg.evaluate("() => BV.api.v6info().blue") and "01" in pg.inner_text("#v3d-info"), name + ": Teil 01 ausgewählt (blau, Karte)")
                pg.evaluate("() => g6Clear()")
                ok(pg.locator("#v6-k-pan").count() == 1 and pg.locator("#v6-k-tilt").count() == 1, name + ": Kopf-Schieber da")
                for tab, want in (("teile", "Druckteile v7 Beta"), ("einkauf", "Einkauf v7 Beta"), ("drucken", "Druckdateien v7 Beta"), ("montage", "Montage v7 Beta")):
                    pg.evaluate("t => gTab(t)", tab)
                    pg.wait_for_timeout(150)
                    ok(want in pg.inner_text("#p-" + tab), name + ": Reiter %s «%s»" % (tab, want))
                pg.evaluate("() => gTab('drucken')")
                pg.evaluate("() => document.querySelectorAll('details.wk').forEach(d => { d.open = true; })")   # real-werkstatt-klappen: Bereiche aufklappen
                ok(pg.get_attribute("#g6-zip", "href") == "/build/v7beta.zip" and "STL/MoveEye_v7-Beta_01" in pg.inner_html("#g6-druck"),
                   name + ": Druckdaten v7 (ZIP-Link, einzelne STL)")
                ok(pg.locator("#wp-liste .wpq[data-q=v7]").is_visible() and not pg.locator("#wp-liste .wpq[data-q=v6]").is_visible(),
                   name + ": Platte zusammenstellen zeigt «Gehäuse v7 Beta», nicht v6")
                pg.click("#wp-alle")
                sel = pg.evaluate("() => WP_API.sel().map(x => x[0])")
                ok(sel and all(x.startswith("v7:") for x in sel) and len(sel) == len(beta["teile"]), name + ": «Alle Gehäuseteile» = alle v7-Teile (%d)" % len(sel))
                pg.click("#wp-keine")
                bild(pg, a, "mw_%s_2_drucken" % name)
                pg.evaluate("() => gTab('uebersicht')")
                pg.reload(wait_until="domcontentloaded")
                pg.wait_for_function("() => window.BV_READY > 0 && BV.api && BV.api.v6info && window.G6L", timeout=90000)
                ok(pg.evaluate("() => G6L.k") == "v7" and pg.locator("#g-case-v7.on").count() == 1, name + ": nach dem Neuladen v7 gemerkt")
                pg.wait_for_function("() => BV.api.v6info().loaded === 2 && !BV.api.v6info().visible.includes('kleb_mic') && BV.api.v6info().visible.includes('tub')", timeout=90000)
                pg.click("#g-case-v6")
                pg.wait_for_function("() => G6L.k === 'v6' && BV.api.v6info().loaded === 2 && BV.api.v6info().visible.includes('kleb_mic')", timeout=90000)
                ok("ungetestet" not in pg.inner_text("#g6-warn") or "v6" in pg.inner_text("#g6-warn"), name + ": zurück auf v6 – v6-Modell und -Hinweis")
                ok(not pg.locator("#v6-tg-regen").is_visible(), name + ": v6 ohne Knopf «Regenhaube»")
                ok(not pg.locator("#v6-art").is_visible() and not pg.evaluate("() => BV.api.v6info().kabel.an"), name + ": v6 ohne Kabel am Kopf und ohne diese Knöpfe")
                pg.evaluate("() => gTab('drucken')")
                pg.evaluate("() => document.querySelectorAll('details.wk').forEach(d => { d.open = true; })")   # real-werkstatt-klappen: Bereiche aufklappen
                ok(pg.get_attribute("#g6-zip", "href") == "/build/v6beta.zip" and pg.locator("#wp-liste .wpq[data-q=v6]").is_visible(), name + ": v6-Druckdaten und v6-Teile wieder da")
                pg.evaluate("() => gTab('uebersicht')")
                if name == "pc":
                    with pg.expect_navigation(wait_until="domcontentloaded", timeout=30000):
                        pg.evaluate("k => { langSet(k); }", "fr")
                    pg.wait_for_function("() => window.BV_READY > 0 && BV.api && BV.api.v6info && LANG === 'fr'", timeout=90000)
                    ok("v7 bêta (non testé)" in pg.inner_text("#g-case-v7"), name + ": Französisch «v7 bêta (non testé)»")
                    with pg.expect_navigation(wait_until="domcontentloaded", timeout=30000):
                        pg.evaluate("k => { langSet(k); }", "de")
                ok(not fe, name + ": keine JS-Fehler" + ("" if not fe else " – " + " | ".join(fe[:3])))
                ctx.close()
            br.close()
    finally:
        httpd.shutdown()


if __name__ == "__main__":
    sys.exit(main())
