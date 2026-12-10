#!/usr/bin/env python3
"""Test Klebehalter K1–K4 (Teile 38–41) in der Werkstatt «Bauen» (Gehäuse 6.3.0, Teil 639wd / 639vd; Besitzer 10.12.2026).

Besitzer: «Ich möchte das Gehäuse wenn es geht nicht mehr neu drucken müssen. Kannst du mir die entsprechenden Halterungen so
machen, dass ich sie einfach reinlegen kann oder vielleicht rein kleben kann.» – vier Klebehalter, das Unterteil bleibt.

  python3 werkzeuge/werkstatt_klebehalter_test.py [--datei X.py] [--bilder ORDNER] [--ohne-browser]

A) ohne Browser: das v6-Modell (glb + Modell-Daten) hat die vier Halter als eigene Teile (38–41, Gruppe des Unterteils, innen,
   Druckteil) innerhalb des Unterteils; v6_beta.json die Teile 38–41 (PETG, 5 Sprachen), Platte K, den Montage-Schritt
   «Klebehalter einkleben» (VHB / Sekundenkleber, vorher anhalten), Einkauf VHB, Schaumstoff 2 mm, M2.5 × 6 selbstschneidend,
   Kabelbinder 2,5 mm (Preise geschätzt), Hinweis «nicht nachgemessen»; das Beta-ZIP enthält die neuen Dateien, die Einträge
   von geh6-beta-6 sind unverändert (Unterteil 01 Byte für Byte), neuer Tag gleich in erwartet.json; Gehäuse-Nummer 6.3.0;
   Selbsttest 639wd; MoveEye bettet die Halter ein (GEH6_M3).
B) Browser (Playwright, Handy 390 × 844 und PC): v6 wählen – die vier Halter sind ohne Knopf sichtbar, ihr Montage-Schritt (ab Gehäuse 6.3.1 Schritt 3) zeigt sie,
   keine JS-Fehler. Bilder (Handy) nach --bilder.
Simulator: werkzeuge/werkstatt_klebehalter_test.gd (Job «Simulator · …»).
"""
import argparse
import base64
import glob
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import threading
import zipfile

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
GEH = os.path.join(REPO, "simulator3d", "inhalte", "gehaeuse")
PW = "Werkstatt-" + base64.b16encode(os.urandom(4)).decode().lower()
KLEB = {"kleb_mic": "38", "kleb_usb": "39", "kleb_pca": "40", "kleb_pam": "41"}
LANGS = ("de", "en", "fr", "it", "rm")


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
    ok(all(i in names for i in KLEB), "Modell (glb) mit den vier Klebehaltern als eigene Teile")
    T = {m["id"]: m for m in M["teile"]}
    ok(all(T.get(i, {}).get("nr") == n and T[i]["gruppe"] == "base" and T[i]["druck"] and not T[i]["aussen"] for i, n in KLEB.items()),
       "Modell-Daten: 38–41, Gruppe des Unterteils, Druckteil, innen")
    tub = T["tub"]
    for i in KLEB:
        m, g = T[i]["mitte"], T[i]["groesse"]
        inside = all(tub["mitte"][k] - tub["groesse"][k] / 2 - 1e-4 <= m[k] - g[k] / 2 and m[k] + g[k] / 2 <= tub["mitte"][k] + tub["groesse"][k] / 2 + 1e-4
                     for k in range(3))
        ok(inside and 0.01 < max(g) < 0.08, "%s liegt im Unterteil (Grösse %s mm)" % (i, " × ".join("%.0f" % (x * 1000) for x in g)))
    pca = T.get("pca")
    if pca:
        k3 = T["kleb_pca"]
        ok(abs((k3["mitte"][1] + k3["groesse"][1] / 2) - (pca["mitte"][1] - pca["groesse"][1] / 2)) < 0.004,
           "Tablar K3 trägt die PCA9685 (Zapfen-Oberkante = Unterseite der Platine)")
    nrs = {t["nr"]: t for t in D["teile"]}
    ok(all(n in nrs and nrs[n]["modell"] == i and nrs[n]["material"] == "PETG" and not nrs[n]["stuetzen"]
           and all(nrs[n]["name"].get(L) and nrs[n]["liegt"].get(L) for L in LANGS) for i, n in KLEB.items()),
       "Daten: Teile 38–41 (PETG, ohne Stützen, 5 Sprachen)")
    pk = [p for p in D["platten"] if p["id"] == "K"]
    ok(pk and pk[0]["teile"] == ["38", "39", "40", "41"] and pk[0]["material"] == "PETG", "Platte K mit 38–41")
    st = [s for s in D["schritte"] if set(KLEB) <= set(s["teile"])]
    ok(len(st) == 1 and all(st[0]["titel"].get(L) and st[0]["text"].get(L) for L in LANGS), "Montage-Schritt «Klebehalter einkleben» (5 Sprachen)")
    if st:
        tx = st[0]["text"]["de"]
        ok(st[0]["titel"]["de"] == "Klebehalter einkleben" and "VHB" in tx and "Sekundenkleber" in tx and "anprobieren" in tx and "nicht nachgemessen" in tx,
           "Schritt: VHB lösbar / Sekundenkleber fest, vorher anprobieren, nicht nachgemessen")
    E = {b["id"]: b for b in D["einkauf"]}
    ok(all(i in E and E[i].get("schaetzung") and E[i].get("preis") for i in ("vhb", "schaum2", "m25x6", "kabelbinder25"))
       and "VHB" in E["vhb"]["name"]["de"] and "M2.5 × 6 selbstschneidend" in E["m25x6"]["name"]["de"] and E["m25x6"]["menge"] == "4",
       "Einkauf: VHB, Schaumstoff 2 mm, 4 × M2.5 × 6 selbstschneidend, Kabelbinder 2,5 mm (Preise geschätzt)")
    ok(all("38–41" in D["hinweis"][L] for L in LANGS) and any("38–41" in n["de"] for n in D["nachmessen"]), "Hinweis + Nachmessen: Lage aus dem Modell")
    bau = json.load(open(os.path.join(REPO, "hardware", "gehaeuse", "bau.json"), encoding="utf-8"))
    ok(tuple(int(x) for x in bau["version"].split(".")) >= (6, 3, 0), "Gehäuse-Nummer ab 6.3.0 (%s)" % bau["version"])
    Ew = json.load(open(os.path.join(REPO, "hardware", "gehaeuse_v6_beta", "erwartet.json"), encoding="utf-8"))
    ok(Ew["tag"] == D["download"]["tag"] and re.fullmatch(r"geh6-beta-\d+", Ew["tag"]) and int(Ew["tag"].rsplit("-", 1)[1]) >= 7,
       "neuer Tag für ZIP + Modell mit den Klebehaltern (%s)" % Ew["tag"])
    z = os.path.join(REPO, "hardware", "gehaeuse_v6_beta", "MoveEye_Gehaeuse_v6_Beta.zip")
    if os.path.isfile(z):
        zf = zipfile.ZipFile(z)
        ns = set(zf.namelist())
        top = D["zip_ordner"] + "/"
        want = [nrs[n]["datei"] for n in KLEB.values()] + [pk[0]["datei"] if pk else "-", "LIESMICH_Klebehalter.md", "Pruefung_Klebehalter.json"]
        ok(all(top + w in ns for w in want), "Beta-ZIP enthält 38–41, Platte K, Anleitung, Prüfung")
        # the entries of geh6-beta-6 unchanged (lower part 01 byte for byte): compare with the version of commit df594791 if git has it
        try:
            alt = subprocess.run(["git", "-C", REPO, "show", "df594791:hardware/gehaeuse_v6_beta/MoveEye_Gehaeuse_v6_Beta.zip"],
                                 capture_output=True, timeout=120).stdout
        except Exception:
            alt = b""
        if alt[:2] == b"PK":
            za = zipfile.ZipFile(__import__("io").BytesIO(alt))
            ok(all(n in ns and zf.getinfo(n).CRC == za.getinfo(n).CRC for n in za.namelist()),
               "Beta-ZIP: alle %d Einträge von geh6-beta-6 unverändert (Unterteil 01 bleibt)" % len(za.namelist()))
        else:
            print("  · geh6-beta-6 nicht in git (flache Kopie) – Vergleich übersprungen")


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
    print("Werkstatt: Klebehalter K1–K4 · " + os.path.basename(datei), flush=True)
    daten(ok)
    home = tempfile.mkdtemp(prefix="mw_kleb_")
    os.environ["MOTIONWATCH_HOME"] = home
    try:
        ns = {"__name__": "mw_kleb_test", "__file__": datei}
        exec(compile(open(datei, encoding="utf-8").read(), datei, "exec"), ns)
        ns["DATA_DIR"] = home
        ns["log_event"] = lambda *x, **k: None
        ok(not str(ns["geh6_selftest"]()).startswith("WARNING"), "Selbsttest 639wd")
        ids = {e["id"] for e in ns["GEH6_M3"]["teile"]}
        ok(set(KLEB) <= ids and {t["nr"] for t in ns["GEH6_BETA"]["teile"]} >= set(KLEB.values()), "MoveEye bettet die Klebehalter ein (639vd)")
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
    print("Werkstatt Klebehalter: " + ("OK" if not fehler else "FEHLGESCHLAGEN (%d)" % len(fehler)))
    return 1 if fehler else 0


VIS = "() => BV.api.v6info().visible"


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
                if not pg.evaluate("() => document.body.classList.contains('v6')"):
                    pg.click("#g-case-v6")
                pg.wait_for_function("() => window.BV_V6 > 10 && BV.api.v6info().visible.length > 5", timeout=90000)
                v = pg.evaluate(VIS)
                ok(set(KLEB) <= set(v), name + ": die vier Klebehalter sind ohne Knopf sichtbar")
                ok(pg.locator("#v6-tg button").count() == 2, name + ": keine neuen Knöpfe (nur «Haube» · «Halterung»)")
                sn = pg.evaluate("() => (G6.beta.schritte.find(s => s.teile.includes('kleb_pam')) || {}).nr || 0")
                pg.evaluate("n => { BV.step6 = n; bv('paint'); }", sn)
                pg.wait_for_function("() => ['kleb_mic', 'kleb_usb', 'kleb_pca', 'kleb_pam'].every(i => BV.api.v6info().visible.includes(i))", timeout=10000)
                ok(sn > 0, name + ": Montage-Schritt %d zeigt die Klebehalter" % sn)
                if a.bilder and name == "handy":
                    pg.locator("#v3d").scroll_into_view_if_needed()
                    pg.screenshot(path=os.path.join(a.bilder, "handy_schritt_klebehalter.png"))
                pg.evaluate("() => { BV.step6 = 0; bv('paint'); }")
                ok(not fe, name + ": keine JS-Fehler" + ("" if not fe else " – " + " | ".join(fe[:3])))
                ctx.close()
            br.close()
    finally:
        httpd.shutdown()


if __name__ == "__main__":
    sys.exit(main())
