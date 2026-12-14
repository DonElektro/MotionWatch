#!/usr/bin/env python3
"""Test «Gehäuse v6 Beta» in der Werkstatt «Bauen» (Teil 639wd / 639vd, Simulator werkstatt_v6.gd).

  python3 werkzeuge/werkstatt_v6_test.py [--datei X.py] [--bilder ORDNER] [--ohne-browser] [--zip ECHTES_BETA_ZIP]

A) ohne Browser (MoveEye im Prozess, temporärer Datenordner):
   - Selbsttest 639wd (Pin = Daten, Modell, Seite, Offline-Datei ohne v6) und 639wc; werkzeuge/gehaeuse_v6_beta.py --pruefen
   - 5.4 bleibt der Standard: bau.json / GEH_BAU «version» 5.x, /api/case wie bisher, bau.json und 639v/639vb unverändert
     mw-v6standard (07.12.2026): steht in bau.json «gehaeuse_standard» id v6, gilt umgekehrt: «version» 6.x, v6 ab Werk gewählt,
     5.4 (ältere Version) bleibt wählbar; die 5.x-Geometrie bleibt gleich (nur Bau-Infos / Beschriftung geändert)
   - Download über einen lokalen Server (Ersatz-ZIP mit dem Aufbau des echten): veränderte Datei abgelehnt und nichts liegen
     gelassen, zu grosse Datei abgelehnt, richtige Datei genommen (Grösse + SHA-256), /build/v6beta.zip liefert genau sie,
     einzelne Dateien aus dem ZIP, unbekannte Namen 404, Pfad-Tricks 404, /api/v6beta, eine Datei, die danach verändert wird,
     gilt nicht mehr
   - mit --zip: das echte Beta-ZIP über denselben Weg (echter Pin)
B) Browser (Playwright, Handy 390 × 844 und PC 1280 × 800): ab Werk 5.4 (v5-Teile sichtbar), «v6 Beta» wählen: Hinweis zum
   Nachmessen, eigenes Modell geladen, 5.x-Teile weg, Teil antippen, Montage-Schritt leuchtet, Drucken mit Download-Links,
   zurück auf 5.4; Auswahl bleibt nach Neuladen; Texte in de / fr / it / rm / en; keine JS-Fehler. Bilder nach --bilder.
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
PW = "Werkstatt-" + base64.b16encode(os.urandom(4)).decode().lower()


def neueste_datei():
    c = sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")), key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])
    return c[-1]


def ohne_text(v):
    """mw-v6standard: for the geometry comparison only the structure counts, not the texts in 5 languages (names, hints: the
    variant v5.3 is called «older version» now)"""
    if isinstance(v, dict) and set(v) >= {"de", "en", "fr", "it", "rm"}:
        return "<text>"
    if isinstance(v, dict):
        return {k: ohne_text(x) for k, x in v.items()}
    if isinstance(v, list):
        return [ohne_text(x) for x in v]
    return v


def fake_zip(beta):
    """a small ZIP with the layout of the real Beta ZIP (every file the page offers)"""
    top = beta["zip_ordner"] + "/"
    names = [t["datei"] for t in beta["teile"]] + [p["datei"] for p in beta["platten"]] + list(beta["dokumente"])
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w", zipfile.ZIP_STORED) as z:
        for n in names:
            z.writestr(top + n, ("solid " + n + "\n").encode() if n.endswith(".stl") else ("# " + n + "\n").encode())
        z.writestr(top + "Bilder/x.png", b"\x89PNG")
    return b.getvalue()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei", default="")
    ap.add_argument("--bilder", default="")
    ap.add_argument("--ohne-browser", action="store_true")
    ap.add_argument("--zip", default="", help="das echte MoveEye_Gehaeuse_v6_Beta.zip (prüft Pin + Download-Weg)")
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or neueste_datei())
    fehler = []

    def ok(c, what):
        print(("  ✓ " if c else "  ✗ ") + what, flush=True)
        if not c:
            fehler.append(what)
        return c
    sys.path.insert(0, HIER)
    from piper_test import Srv
    home = tempfile.mkdtemp(prefix="mw_v6beta_")
    os.environ["MOTIONWATCH_HOME"] = home
    try:
        print("Gehäuse v6 Beta · " + os.path.basename(datei), flush=True)
        r = subprocess.run([sys.executable, os.path.join(HIER, "gehaeuse_v6_beta.py"), "--pruefen"], capture_output=True, text=True)
        ok(r.returncode == 0, "gehaeuse_v6_beta.py --pruefen: " + (r.stdout + r.stderr).strip()[-200:])
        ns = {"__name__": "mw_v6beta_test", "__file__": datei}
        exec(compile(open(datei, encoding="utf-8").read(), datei, "exec"), ns)
        ns["DATA_DIR"] = home
        ns["log_event"] = lambda *x, **k: None
        st = ns["geh6_selftest"]()
        ok(isinstance(st, str) and not st.startswith("WARNING"), "Selbsttest 639wd: " + str(st))
        ok(not str(ns["geh_einzel_selftest"]()).startswith("WARNING"), "Selbsttest 639wc (Einzelteil, Platten) unverändert")
        bau = json.load(open(os.path.join(REPO, "hardware", "gehaeuse", "bau.json"), encoding="utf-8"))
        std = (bau.get("gehaeuse_standard") or {}).get("id") == "v6"
        nur = std and ((bau.get("gehaeuse_standard") or {}).get("aeltere") or {}).get("angeboten") is False   # 08.12.2026
        if std:
            ok(str(bau["version"]).startswith("6.") and ns["GEH_BAU"]["version"] == bau["version"] and str(bau.get("version_v5", "")).startswith("5.4"),
               "v6 ist der Standard: Gehäuse-Spur %s, ältere Version %s (bau.json = 639v)" % (bau["version"], bau.get("version_v5")))
            ok(ns["geh6_std"]() is True, "639wd erkennt v6 als Standard")
        else:
            ok(str(bau["version"]).startswith("5.") and ns["GEH_BAU"]["version"] == bau["version"], "Gehäuse-Spur bleibt %s (bau.json = 639v)" % bau["version"])
        # 5.4: die Geometrie bleibt gegenüber main gleich (CAD-Quelle, Druckdateien, Modelle, 3D-Daten); die Bau-Infos (bau.json-Texte:
        # Teileliste, Schritte, Verkabeln, Inbetriebnahme …, Dokumente, LIESMICH, daraus 639v / werkstatt_daten.gd) dürfen sich ändern
        # (Integrator 02.12.2026, Gehäuse 5.4.1: RGB-Lade-LED nur in den Bau-Infos)
        gd = subprocess.run(["git", "-C", REPO, "diff", "--name-only", "origin/main", "--", "hardware/gehaeuse", "werkzeuge/gehaeuse_bauen.py",
                             "simulator3d/inhalte/gehaeuse/gehaeuse.glb", "simulator3d/inhalte/gehaeuse/modelle.json"],
                            capture_output=True, text=True)
        text_ok = ("hardware/gehaeuse/bau.json", "hardware/gehaeuse/bau_abgleich.json", "hardware/gehaeuse/LIESMICH.md")
        def nur_stempel(f):
            """Modell-Verzeichnisse (modelle.json, gehaeuse_transport.json): nach gehaeuse_bauen.py --sim ändern sich nur Nummer und
            Prüfsumme der Quelle, die Modelle selbst (glb, Prüfsummen der Dateien) bleiben gleich (Sim 3.89.0, 02.12.2026)"""
            if not f.endswith(".json"):
                return False
            try:
                a = json.load(open(os.path.join(REPO, f), encoding="utf-8"))
                b = json.loads(subprocess.run(["git", "-C", REPO, "show", "origin/main:" + f], capture_output=True, text=True, check=True).stdout)
            except (OSError, ValueError, subprocess.CalledProcessError):
                return False
            weg = ("version", "quelle_sha256")
            return {k: v for k, v in a.items() if k not in weg} == {k: v for k, v in b.items() if k not in weg}
        geo = [f for f in gd.stdout.split() if f not in text_ok and not f.startswith("hardware/gehaeuse/Dokumente/") and not nur_stempel(f)
               and not f.startswith("hardware/gehaeuse/Quellcode/v6/")          # mw-v6standard: die v6-Quelle liegt daneben (nicht 5.4)
               and not f.startswith("hardware/gehaeuse/Quellcode/beta7/")]      # real-v7-beta1: die v7-Beta-Quelle liegt daneben (nicht 5.4)
        def nur_kommentar(f):
            """08.12.2026 (Lautsprecher-Text): eine Quelle, die sich nur in Kommentaren ändert, ist keine Geometrie-Änderung"""
            if not (f.startswith("hardware/gehaeuse/Quellcode/") and f.endswith(".py")):
                return False
            try:
                import ast
                alt = subprocess.run(["git", "-C", REPO, "show", "origin/main:" + f], capture_output=True, text=True, check=True).stdout
                return ast.dump(ast.parse(alt)) == ast.dump(ast.parse(open(os.path.join(REPO, f), encoding="utf-8").read()))
            except (OSError, SyntaxError, subprocess.CalledProcessError):
                return False
        geo = [f for f in geo if not nur_kommentar(f)]
        mj = "simulator3d/inhalte/gehaeuse/modelle.json"
        if "werkzeuge/gehaeuse_bauen.py" in geo and (mj not in gd.stdout.split() or nur_stempel(mj)):
            geo.remove("werkzeuge/gehaeuse_bauen.py")    # mw-v6standard: das Werkzeug geändert, die Modelle (glb-Prüfsummen) gleich
        ok(gd.returncode != 0 or not geo, "5.4: Geometrie (Quelle, Druckdateien, Modelle) unverändert gegenüber main (%s)" % (", ".join(geo) or "keine"))
        GEO_KEYS = ("masse", "teile", "druckdateien", "druckdateien_einzeln", "druck", "varianten", "variante_standard", "schrauben",
                    "gehaeuse_v52", "gehaeuse_v53", "transport", "farben")
        try:
            bau_main = json.loads(subprocess.run(["git", "-C", REPO, "show", "origin/main:hardware/gehaeuse/bau.json"],
                                                 capture_output=True, text=True, check=True).stdout)
        except (subprocess.CalledProcessError, ValueError):
            bau_main = None
        if bau_main is not None:
            geo_b = [k for k in GEO_KEYS if ohne_text(bau.get(k)) != ohne_text(bau_main.get(k))]
            ok(not geo_b and (std or str(bau["version"]).startswith("5.4")), "5.4: bau.json nur Bau-Infos geändert, Geometrie gleich (%s)" % (", ".join(geo_b) or "keine"))
        try:
            import re
            q = subprocess.run(["git", "-C", REPO, "show", "origin/main:quelle/639v_daten_gehaeuse.py"], capture_output=True, text=True, check=True).stdout
            gb_main = json.loads(re.search(r'GEH_BAU = json\.loads\(r"""(.*?)"""\)', q, re.S).group(1))
        except (subprocess.CalledProcessError, ValueError, AttributeError):
            gb_main = None
        if gb_main is not None:
            geo_g = [k for k in GEO_KEYS if ohne_text(ns["GEH_BAU"].get(k)) != ohne_text(gb_main.get(k))]
            ok(not geo_g, "5.4: 639v (GEH_BAU) in allen Geometrie-Teilen gleich wie auf main (%s)" % (", ".join(geo_g) or "keine"))
        beta = ns["GEH6_BETA"]
        ok(beta == {k: v for k, v in json.load(open(os.path.join(REPO, "simulator3d", "inhalte", "gehaeuse", "v6_beta.json"), encoding="utf-8")).items()
                    if not k.startswith("_")}, "MoveEye und Simulator haben dieselben v6-Daten")
        if std:                                            # 08.12.2026: dieselbe vollständige v6-Liste wie der Bausatz (bausatz.py)
            import bausatz
            D6 = json.load(open(os.path.join(REPO, "simulator3d", "inhalte", "gehaeuse", "v6_beta.json"), encoding="utf-8"))
            mw = {p_["id"]: p_ for p_ in ns["geh6_pakete"]()}
            for p_ in bau["pakete"]["liste"]:
                z_, x_ = bausatz.paket_zeilen(bau, p_, D6)
                m_ = mw.get(p_["id"]) or {}
                ok([b_["id"] for b_ in z_] == [b_["id"] for b_ in m_.get("zeilen", [])] and [b_["id"] for b_ in x_] == [b_["id"] for b_ in m_.get("extras", [])]
                   and abs(sum(b_.get("preis") or 0 for b_ in z_) - m_.get("summe", -1)) < 0.01,
                   "Paket %s: MoveEye = Bausatz (%d Zeilen, CHF %.2f)" % (p_["id"], len(z_), m_.get("summe", -1)))
                ok(not {b_["id"] for b_ in z_ + x_} & set(D6.get("einkauf_ohne") or []), "Paket %s: keine für v6 gestrichenen Teile" % p_["id"])
        CFG = ns["CFG"]
        CFG.update(https_extra=False, lang="de", tausch_free_gb=0.05, setup_done=True)
        assert ns["web_pw_set"](PW)[0]
        ws = ns["WebStream"](None)
        ws._serve = lambda app, ctx: None
        ws.start()
        c = ws.app.test_client(use_cookies=False)
        H = {"Authorization": "Basic " + base64.b64encode(("admin:" + PW).encode()).decode()}
        j = c.get("/api/case", headers=H).get_json() or {}
        ok(j.get("version") == bau["version"], "/api/case meldet weiter Gehäuse %s" % j.get("version"))
        r = c.get("/build", headers=H)
        t = r.get_data(as_text=True)
        ok(r.status_code == 200 and "g6Set" in t and '"v6beta"' in t and "/*GEH6" not in t, "/build enthält v6 Beta (Daten, Auswahl)")
        r = c.get("/build/gehaeuse_v6_beta.glb", headers=H)
        g = r.get_data()
        GP = ns["GEH6_GLB"]
        ok(r.status_code == 200 and g[:4] == b"glTF" and hashlib.sha256(g).hexdigest() == GP["sha256"], "/build/gehaeuse_v6_beta.glb = Modell aus dem Repository (%d KB)" % (len(g) // 1024))
        sv = '"glb":"%s"' % GP["sha256"][:16]
        # real-v7-beta1 (14.12.2026): the address comes from the chosen line (v6: glbu "/build/gehaeuse_v6_beta.glb" + ?v=SHA-256)
        ok(sv in t and 'L.glbu + "?v=" + encodeURIComponent(L.glb' in t and 'glbu: "/build/gehaeuse_v6_beta.glb"' in t,
           "Modell-Adresse mit SHA-256 (?v=…): kein altes Modell aus dem Browser-Speicher (4.66.1)")
        r2 = c.get("/build/gehaeuse_v6_beta.glb?v=" + GP["sha256"][:16], headers=H)
        ok(r2.status_code == 200 and r2.get_data() == g, "…?v=… liefert dasselbe Modell")
        ok("GEH6_GLB = {" in open(datei, encoding="utf-8").read() and len(json.dumps(ns["GEH6_M3"])) < 20000, "Modell nicht in der Zusatz-ZIP (nur Pin + Teile-Daten)")
        # --- the model on a Pi without the repository: once from the release, exact size + SHA-256
        srv = Srv()
        gp = "/" + ns["GEH6_PIN"]["tag"] + "/" + GP["datei"]
        srv.files[gp] = g
        ns["GEH6_GLB_SRC"].update(url=srv.url + gp.lstrip("/"), repo=False)
        ns["_BAU3D_CACHE"].pop("glb6", None)
        srv.tamper.add(gp)
        r = c.get("/build/gehaeuse_v6_beta.glb", headers=H)
        ok(r.status_code == 503 and "GitHub" in r.get_data(as_text=True), "Pi ohne Repository: verändertes Modell abgelehnt (%d)" % r.status_code)
        srv.tamper.discard(gp)
        r = c.get("/build/gehaeuse_v6_beta.glb", headers=H)
        ok(r.status_code == 200 and r.get_data() == g, "Pi ohne Repository: Modell vom Release geholt und geprüft")
        ns["_BAU3D_CACHE"].pop("glb6", None)
        srv.files.pop(gp)
        r = c.get("/build/gehaeuse_v6_beta.glb", headers=H)
        ok(r.status_code == 200 and r.get_data() == g, "danach aus dem Zwischenspeicher (ohne Netz)")
        ns["GEH6_GLB_SRC"]["repo"] = True
        # --- download with a stand-in ZIP (the pin of the real one stays in the file; here a pin for the stand-in)
        pin0 = dict(ns["GEH6_PIN"])
        fz = fake_zip(beta)
        pfad = "/" + pin0["tag"] + "/" + pin0["datei"]
        srv.files[pfad] = fz
        ns["GEH6_PIN"].update(groesse=len(fz), sha256=hashlib.sha256(fz).hexdigest())
        ns["GEH6_SRC"]["url"] = srv.url + pin0["tag"] + "/" + pin0["datei"]
        j = c.get("/api/v6beta", headers=H).get_json() or {}
        ok(j.get("ok") and not j.get("have") and j.get("tag") == pin0["tag"], "/api/v6beta: noch nicht da")
        srv.tamper.add(pfad)
        okk, err = ns["geh6_download"](wait=True)
        ok(not okk and "checksum" in err and not os.path.exists(ns["geh6_path"]()) and not os.path.exists(ns["geh6_path"]() + ".part"),
           "veränderte Datei abgelehnt, nichts liegt da (%s)" % err)
        srv.tamper.discard(pfad)
        srv.extra = b"x" * 7
        okk, err = ns["geh6_download"](wait=True)
        ok(not okk and not os.path.exists(ns["geh6_path"]()), "zu grosse Datei abgelehnt (%s)" % err)
        srv.extra = b""
        r = c.get("/build/v6beta.zip", headers=H)
        ok(r.status_code in (202, 503) and "GitHub" in r.get_data(as_text=True), "/build/v6beta.zip ohne Datei: Seite statt Datei (%d)" % r.status_code)
        for _i in range(100):
            if not ns["GEH6_DL"]["running"]:
                break
            time.sleep(0.05)
        ns["GEH6_DL"]["msg"] = ""
        okk, err = ns["geh6_download"](wait=True)
        ok(okk and ns["geh6_have"](), "richtige Datei geladen und geprüft (%s)" % (err or "ok"))
        r = c.get("/build/v6beta.zip", headers=H)
        ok(r.status_code == 200 and r.get_data() == fz and pin0["datei"] in r.headers.get("Content-Disposition", ""), "/build/v6beta.zip liefert genau die geprüfte Datei")
        n0 = beta["teile"][0]["datei"]
        r = c.get("/build/v6beta/datei/" + n0, headers=H)
        ok(r.status_code == 200 and r.get_data() == ("solid " + n0 + "\n").encode() and r.headers.get("Content-Disposition", "").startswith("attachment"),
           "eine STL aus dem ZIP (%s)" % n0)
        r = c.get("/build/v6beta/datei/" + beta["platten"][0]["datei"], headers=H)
        ok(r.status_code == 200, "eine Platte (3MF) aus dem ZIP")
        r = c.get("/build/v6beta/datei/LIESMICH.md", headers=H)
        ok(r.status_code == 200 and r.mimetype == "text/plain" and "inline" in r.headers.get("Content-Disposition", ""), "Anleitung als Text lesbar")
        for bad in ("Bilder/x.png", "../settings.json", "STL/../../x", "%2e%2e/LIESMICH.md"):
            ok(c.get("/build/v6beta/datei/" + bad, headers=H).status_code == 404, "nicht angebotene Datei 404: " + bad)
        j = c.get("/api/v6beta", headers=H).get_json() or {}
        ok(j.get("have") is True and j.get("sha256") == ns["GEH6_PIN"]["sha256"], "/api/v6beta: liegt da, mit Prüfsumme")
        with open(ns["geh6_path"](), "r+b") as f:                 # changed afterwards on the card: no longer accepted
            f.seek(10); b = f.read(1); f.seek(10); f.write(bytes([b[0] ^ 1]))
        ok(not ns["geh6_have"]() and not os.path.exists(ns["geh6_path"]()), "nachträglich veränderte Datei gilt nicht mehr und wird entfernt")
        okk, err = ns["geh6_download"](wait=True)
        ok(okk and ns["geh6_have"](), "danach neu geladen")
        if a.zip:
            real = open(a.zip, "rb").read()
            ns["GEH6_PIN"].update(pin0)
            ok(len(real) == pin0["groesse"] and hashlib.sha256(real).hexdigest() == pin0["sha256"], "echtes Beta-ZIP = Pin in der Hauptdatei")
            srv.files[pfad] = real
            shutil.rmtree(os.path.dirname(ns["geh6_path"]()), ignore_errors=True)
            ns["_GEH6_OK"].clear()
            okk, err = ns["geh6_download"](wait=True)
            ok(okk and ns["geh6_have"](), "echtes Beta-ZIP über den Download-Weg geprüft")
            for n in ns["geh6_namen"]():
                b_, fn = ns["geh6_datei"](n)
                if b_ is None or not b_:
                    ok(False, "fehlt im echten ZIP: " + n)
            ok(True, "alle %d angebotenen Dateien im echten ZIP" % len(ns["geh6_namen"]()))
        if not a.ohne_browser:
            browser(ns, ws, a, ok, beta, std, nur)
    finally:
        shutil.rmtree(home, ignore_errors=True)
    print("Werkstatt v6 Beta: " + ("OK" if not fehler else "FEHLGESCHLAGEN (%d)" % len(fehler)))
    return 1 if fehler else 0


def browser(ns, ws, a, ok, beta, std=False, nur=False):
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
                if pg.evaluate("() => LANG") != "de":                  # the language is kept on the Pi: start in German
                    with pg.expect_navigation(wait_until="domcontentloaded", timeout=30000):
                        pg.evaluate("k => { langSet(k); }", "de")
                    pg.wait_for_function("() => window.BV_READY > 0 && BV.api && BV.api.v6info && LANG === 'de'", timeout=90000)
                if nur:                                            # 08.12.2026: nur v6 – keine Auswahl, eine alte Wahl 5.4 wird v6
                    pg.wait_for_function("() => window.BV_V6 > 10 && BV.api.v6info().visible.length > 5", timeout=90000)
                    i6n = pg.evaluate("() => BV.api.v6info()")
                    # real-v7-beta1 (14.12.2026): the row «Gehäuse» shows v6 · v7 Beta – 5.4 is still not offered
                    ok(pg.evaluate("document.body.classList.contains('v6')") and pg.locator("#g-case-v5").count() == 0 and i6n["v5visible"] == 0,
                       name + ": nur v6, keine Auswahl 5.4 (%d Teile)" % len(i6n["visible"]))
                    pg.evaluate("() => { localStorage.setItem('mwbau-geh', 'v5'); localStorage.setItem('mwbau-geh-v6std', '1'); }")
                    pg.reload(wait_until="domcontentloaded")
                    pg.wait_for_function("() => window.BV_V6 > 10 && BV.api.v6info().visible.length > 5", timeout=90000)
                    ok(pg.evaluate("document.body.classList.contains('v6')") and pg.evaluate("() => localStorage.getItem('mwbau-geh') === 'v6'"),
                       name + ": gemerkte Wahl 5.4 wird v6")
                    pg.evaluate("() => g6Set(false)")
                    pg.wait_for_timeout(300)
                    ok(pg.evaluate("document.body.classList.contains('v6')"), name + ": 5.4 lässt sich nicht mehr wählen")
                    if a.bilder:
                        pg.screenshot(path=os.path.join(a.bilder, "mw_%s_0_nur_v6.png" % name))
                elif std:                                          # mw-v6standard: v6 ab Werk, 5.4 als ältere Version wählbar
                    pg.wait_for_function("() => window.BV_V6 > 10 && BV.api.v6info().visible.length > 5", timeout=90000)
                    i6s = pg.evaluate("() => BV.api.v6info()")
                    ok(pg.evaluate("document.body.classList.contains('v6')") and pg.locator("#g-case-v6.on").count() == 1 and i6s["v5visible"] == 0,
                       name + ": ab Werk Gehäuse v6 (Standard), %d Teile" % len(i6s["visible"]))
                    ok("Standard" in pg.inner_text("#g-case-v6") and "ältere Version" in pg.inner_text("#g-case-v5"), name + ": Auswahl «v6 (Standard) · 5.4 (ältere Version)»")
                    ok(pg.evaluate("() => { const a = document.getElementById('g-case-v6'), b = document.getElementById('g-case-v5'); return !!(a.compareDocumentPosition(b) & 4); }"),
                       name + ": v6 steht vorne")
                    if a.bilder:
                        pg.screenshot(path=os.path.join(a.bilder, "mw_%s_0_standard_v6.png" % name))
                    pg.click("#g-case-v5")
                    pg.wait_for_timeout(500)
                i5 = pg.evaluate("() => BV.api.v6info()")
                ok(nur or not pg.evaluate("document.body.classList.contains('v6')") and pg.locator("#g-case-v5.on").count() == 1 and i5["v5visible"] > 5 and (std or i5["loaded"] == 0),
                   name + (": 5.4 (ältere Version) gewählt" if std else ": ab Werk Gehäuse 5.4") + " (%d Teile sichtbar)" % i5["v5visible"])
                ok(nur or pg.locator("#g6-warn").is_hidden(), name + ": kein v6-Hinweis bei 5.4")
                if std and not nur:
                    ok(pg.inner_text("#g-ver").strip().startswith("5."), name + ": Kopf zeigt bei 5.4 eine Nummer 5.x (%s)" % pg.inner_text("#g-ver").strip()[:20])
                    pg.reload(wait_until="domcontentloaded")
                    pg.wait_for_function("() => window.BV_READY > 0 && BV.api && BV.api.v6info", timeout=90000)
                    pg.wait_for_timeout(500)
                    ok(not pg.evaluate("document.body.classList.contains('v6')"), name + ": Wahl 5.4 bleibt nach dem Neuladen (dieser Browser)")
                    # F7 (Besitzer 08.12.2026): eine ALTE gemerkte Wahl 5.4 (vor dem Umstellen) wird einmal auf v6 umgestellt
                    pg.evaluate("() => { localStorage.removeItem('mwbau-geh-v6std'); localStorage.setItem('mwbau-geh', 'v5'); }")
                    pg.reload(wait_until="domcontentloaded")
                    pg.wait_for_function("() => window.BV_READY > 0 && BV.api && BV.api.v6info", timeout=90000)
                    ok(pg.evaluate("document.body.classList.contains('v6')") and pg.evaluate("() => localStorage.getItem('mwbau-geh') === 'v6' && localStorage.getItem('mwbau-geh-v6std') === '1'"),
                       name + ": alte Wahl 5.4 einmal auf v6 umgestellt")
                    pg.click("#g-case-v5")
                    pg.wait_for_timeout(500)
                if a.bilder and not nur:
                    pg.screenshot(path=os.path.join(a.bilder, "mw_%s_1_5-4.png" % name))
                if not nur:
                    pg.click("#g-case-v6")
                pg.wait_for_function("() => window.BV_V6 > 10 && BV.api.v6info().visible.length > 5", timeout=90000)
                pg.wait_for_timeout(400)
                i6 = pg.evaluate("() => BV.api.v6info()")
                ok(i6["v5visible"] == 0 and len(i6["visible"]) >= 17, name + ": v6 Beta – eigenes Modell (%d Teile), 5.x-Teile ausgeblendet" % len(i6["visible"]))
                w = pg.locator("#g6-warn")
                pg.evaluate("() => { const d = document.getElementById('wk-g6-warn'); if (d) d.open = true; }")   # real-werkstatt-klappen: Rest des Hinweises aufklappen
                ok(w.is_visible() and ("Standard" if std else "ungetestet") in w.inner_text() and "nachmessen" in w.inner_text() and "X1206" in w.inner_text(),
                   name + ": Hinweis mit Nachmessen sichtbar")
                if std:
                    gv = pg.inner_text("#g-ver")
                    ok(gv.startswith("6.") and "noch nicht gedruckt" in gv and "BETA" not in gv, name + ": Kopf zeigt die Nummer 6.x und «noch nicht gedruckt» (%s)" % gv.replace("\n", " ")[:40])
                else:
                    ok("6 Beta" in pg.inner_text("#g-ver"), name + ": Kopf zeigt «6 Beta»")
                if a.bilder:
                    pg.screenshot(path=os.path.join(a.bilder, "mw_%s_2_v6_beta.png" % name))
                    pg.locator("#v3d").scroll_into_view_if_needed()
                    pg.wait_for_timeout(300)
                    pg.screenshot(path=os.path.join(a.bilder, "mw_%s_2b_v6_3d.png" % name))
                pg.evaluate("() => BV.api.select6('head')")
                pg.wait_for_timeout(200)
                info = pg.inner_text("#v3d-info")
                if a.bilder:
                    pg.locator("#v3d").scroll_into_view_if_needed()
                    pg.screenshot(path=os.path.join(a.bilder, "mw_%s_2c_teil_kopf.png" % name))
                ok("Kopf 66" in info and "STL" in info, name + ": Teil antippen zeigt Druck-Infos und STL (%s)" % info.splitlines()[0][:40])
                pg.locator("#v3d").scroll_into_view_if_needed()
                pg.wait_for_timeout(200)
                bx = pg.locator("#v3d canvas").bounding_box()
                if bx:                                             # a real tap/click in the middle of the picture hits a v6 part
                    pg.evaluate("() => BV.api.select6('')")
                    if name == "handy":
                        pg.touchscreen.tap(bx["x"] + bx["width"] / 2, bx["y"] + bx["height"] * 0.55)
                    else:
                        pg.mouse.click(bx["x"] + bx["width"] / 2, bx["y"] + bx["height"] * 0.55)
                    pg.wait_for_timeout(300)
                    s6 = pg.evaluate("() => BV.sel6")
                    ok(bool(s6), name + ": Tippen ins Bild trifft ein v6-Teil (%s)" % s6)
                pg.evaluate("() => gTab('drucken')")
                pg.wait_for_timeout(300)
                ok(pg.locator("#g6-zip").is_visible() and pg.locator("#g6-druck a.fl").count() >= len(beta["teile"]) + len(beta["platten"]),
                   name + ": Drucken – ZIP und einzelne Dateien (%d Links)" % pg.locator("#g6-druck a.fl").count())
                ok(pg.locator("#g-print").is_hidden(), name + ": Drucken – Tabelle von 5.4 ausgeblendet")
                st = pg.inner_text("#g6-st")
                ok("geprüft" in st or "SHA-256" in st, name + ": Zustand des Downloads mit Prüfsumme (%s)" % st[:60])
                if a.bilder:
                    pg.screenshot(path=os.path.join(a.bilder, "mw_%s_3_drucken.png" % name), full_page=True)
                pg.evaluate("() => gTab('montage')")
                nl = next(x["nr"] for x in beta["schritte"] if "klotz" in x["teile"])   # the lamp step (7 until Beta 4, 8 since the fan step)
                pg.click("#g6-s%d .tx" % nl)
                pg.wait_for_timeout(300)
                i7 = pg.evaluate("() => BV.api.v6info()")
                ok(i7["step"] == nl and "Lampen" in pg.inner_text("#v3d-info"), name + ": Montage-Schritt %d (Lampen) gewählt, Teile leuchten" % nl)
                if a.bilder:
                    pg.screenshot(path=os.path.join(a.bilder, "mw_%s_4_montage.png" % name))
                pg.evaluate("() => gTab('einkauf')")
                ok(pg.locator("#g6-einkauf tr").count() >= len(beta["einkauf"]) and pg.locator("#g-buy").is_hidden(), name + ": Einkauf v6 statt 5.4")
                if nur:                                            # 08.12.2026: EINE vollständige Liste je Paket mit Gesamtpreis
                    pak = ns["geh6_pakete"]()
                    ok(pg.locator("#g6-pak button").count() == len(pak) == 3, name + ": Einkauf: 3 Pakete zur Wahl")
                    for p_ in pak:
                        pg.click("#g6-pak-" + p_["id"])
                        pg.wait_for_timeout(200)
                        pg.evaluate("() => document.querySelectorAll('#g6-einkauf details.wk').forEach(d => { d.open = true; })")   # real-werkstatt-klappen: Gruppen aufklappen
                        txt = pg.inner_text("#g6-einkauf")
                        want = ("%.2f" % (round(p_["summe"] * 20) / 20))   # chf() rundet auf 5 Rappen
                        ok(want in txt and "Raspberry Pi 5" in txt and "Hohlstecker" in txt and "BME280" not in txt and "GX16 4-polig" not in txt
                           and pg.locator("#g6-einkauf tr").count() > 30,
                           name + ": Paket %s – ganze Liste (%d Zeilen), Gesamt CHF %s" % (p_["id"], pg.locator("#g6-einkauf tr").count(), want))
                    if a.bilder:
                        pg.screenshot(path=os.path.join(a.bilder, "mw_%s_5_einkauf.png" % name), full_page=True)
                pg.reload(wait_until="domcontentloaded")
                pg.wait_for_function("() => window.BV_V6 > 10", timeout=90000)
                ok(pg.evaluate("document.body.classList.contains('v6')"), name + ": Wahl bleibt nach dem Neuladen (dieser Browser)")
                if not nur:
                    pg.click("#g-case-v5")
                    pg.wait_for_timeout(500)
                    i5b = pg.evaluate("() => BV.api.v6info()")
                    ok(not pg.evaluate("document.body.classList.contains('v6')") and i5b["v5visible"] > 5 and not i5b["visible"], name + ": zurück auf 5.4")
                if name == "handy":
                    sw = pg.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
                    ok(sw <= 1, name + ": Seite nicht breiter als das Handy (%d)" % sw)
                    for L in ("fr", "it", "rm", "en", "de"):
                        with pg.expect_navigation(wait_until="domcontentloaded", timeout=30000):
                            pg.evaluate("k => { langSet(k); }", L)
                        pg.wait_for_function("k => window.BV_READY > 0 && LANG === k", arg=L, timeout=90000)
                        if not nur:
                            pg.click("#g-case-v6")
                        pg.wait_for_timeout(300)
                        lab = "standard" if nur else pg.inner_text("#g-case-v6")
                        wt = pg.inner_text("#g6-warn")
                        want = "standard" if std else {"fr": "bêta", "it": "beta", "rm": "betg testada", "en": "untested", "de": "ungetestet"}[L]
                        ok(want in lab.lower() and beta["hinweis"][L][:12] in wt, "%s: Auswahl und Hinweis in der Sprache (%s)" % (L, lab))
                        if a.bilder and L in ("fr", "rm"):
                            pg.screenshot(path=os.path.join(a.bilder, "mw_handy_sprache_%s.png" % L))
                    if not nur:
                        pg.click("#g-case-v5")
                ok(not fe, name + ": keine JS-Fehler" + (" – " + " | ".join(fe[:3]) if fe else ""))
                ctx.close()
            br.close()
    finally:
        httpd.shutdown()


if __name__ == "__main__":
    sys.exit(main())
