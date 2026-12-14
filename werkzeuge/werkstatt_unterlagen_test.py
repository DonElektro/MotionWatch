#!/usr/bin/env python3
"""Test «Unterlagen» in der Werkstatt «Bauen» (Teil 639we / 639ve; real-werkstatt-unterlagen, Besitzer 13.12.2026).

Entscheide des Besitzers (wörtlich): «Zwei Knöpfe oben im Reiter «Verkabeln»», «MoveEye und Simulator», «Helfer, bei grünem CI
selbst»; dazu verknüpft: «Pin-Belegung + Stromlaufplan (Verkabeln)», «Offene Punkte Verkabelung (Hinweis)», «Einrichtung Raspberry
Pi (Software)», «SSD statt Speicherkarte (Wartung)». Zusatz (13.12.2026 12:59–13:04): «Ich will dieses Teil auch in der Werkstatt
verfügbar haben», «Drucken: als «Nachrüsten (provisorisch)»», «MoveEye und Simulator».

  python3 werkzeuge/werkstatt_unterlagen_test.py [--datei X.py] [--bilder ORDNER] [--ohne-browser]

A) ohne Browser: 639ve passt zur Quelle (werkzeuge/werkstatt_unterlagen.py --pruefen, auch die Dateien des Simulators); Selbsttest
   639we; Texte de / fr / it / rm; /build/unterlagen/pinout.jpg und strom.jpg = genau die Bytes der Quelle (JPG), unbekannt = 404;
   die Seite hat die Knöpfe in Verkabeln (vor dem Kasten «Offen» und dem Plan), Software und Wartung; Offline-Datei ohne Fehler.
B) Browser (Playwright, Handy 390 × 844 DPR 2, iPad 820 × 1180 und PC 1280 × 800): Verkabeln – zwei Knöpfe oben, Kasten «Offen» mit den zwei
   Punkten; Knopf = Bild in der Hülle (Titel, rundes ×), Bild geladen (795 × 1560 bzw. 823 × 1177), zoomen (Knöpfe, Rad am PC),
   verschieben (ziehen), × schliesst; Stromlaufplan ebenso; Software → «Einrichtung Raspberry Pi», Wartung → «SSD statt
   Speicherkarte» (Text da, × schliesst); Handy: auch aus Mehr im Fenster (eine Ebene, × = zurück zu «Bauen»); PC: fr / it / rm / en
   (Knöpfe, «Offen», Anleitungen übersetzt); keine JS-Fehler. Bilder (JPG) nach --bilder.
D) «🧩 Platte zusammenstellen» (639wf): Liste (v6 + Spezialteile), «Alle Zusatzteile» → 3MF mit 9 Teilen, «Alle Gehäuseteile» → ZIP mit
   mehreren Platten, nichts angehakt = Meldung, «An DruckStudio senden» mit einem Ersatz-DruckStudio auf 5180 (CORS, X-DruckStudio).
C) Drucken «🔧 Spezialteile (provisorisch)» (Gehäuse 6.3.6; bis 6.3.5 «Nachrüsten»): /build/nachruesten/Taster_Fuehrung.stl / Taster_Stopfen.stl = Bytes der
   Quelle (Download), Abschnitt sichtbar (Titel, Hinweis «später fest ins Gehäuse», 2 × «⬇ STL laden», Einbau 7 Schritte), Vorschau /
   Skizze in der Ansicht, Französisch.
Simulator: werkzeuge/werkstatt_unterlagen_test.gd (Job «Simulator · …»).
"""
import argparse
import base64
import glob
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
VERK = os.path.join(REPO, "hardware", "gehaeuse", "Dokumente", "Verkabelung")
PW = "Unterlagen-" + base64.b16encode(os.urandom(4)).decode().lower()
BILDER = {"pinout": ("MoveEye_Pinout_Pi5.jpg", 795, 1560), "strom": ("MoveEye_Stromlaufplan.jpg", 795, 1177)}
TITEL = {"pinout": {"de": "Pin-Belegung (Pi 5)", "fr": "Brochage (Pi 5)", "it": "Piedinatura (Pi 5)", "rm": "Occupaziun dals pins (Pi 5)",
                    "en": "Pin assignment (Pi 5)"},
         "strom": {"de": "Stromlaufplan", "fr": "Schéma électrique", "it": "Schema elettrico", "rm": "Schema electric", "en": "Circuit diagram"},
         "einrichtung": {"de": "Einrichtung Raspberry Pi", "fr": "Installation du Raspberry Pi", "it": "Configurazione del Raspberry Pi",
                         "rm": "Installaziun dal Raspberry Pi", "en": "Setting up the Raspberry Pi"},
         "ssd": {"de": "SSD statt Speicherkarte", "fr": "SSD au lieu de la carte mémoire", "it": "SSD invece della scheda di memoria",
                 "rm": "SSD empè da la carta da memoria", "en": "SSD instead of memory card"}}
NR = os.path.join(REPO, "hardware", "gehaeuse", "Dokumente", "Nachruesten")
DOK_H = {"einrichtung": {"de": "Einrichtung auf dem Raspberry Pi 5", "en": "Setting up the Raspberry Pi 5", "fr": "Installation sur le Raspberry Pi 5",
                         "it": "Configurazione sul Raspberry Pi 5", "rm": "Installaziun sin il Raspberry Pi 5"},
         "ssd": {"de": "MoveEye – SSD statt Speicherkarte", "en": "MoveEye – SSD instead of memory card", "fr": "MoveEye – SSD au lieu de la carte mémoire",
                 "it": "MoveEye – SSD invece della scheda di memoria", "rm": "MoveEye – SSD empè da la carta da memoria"}}
OFFEN = {"de": "Offen", "fr": "En suspens", "it": "In sospeso", "rm": "Anc avert", "en": "Still open"}


def neueste_datei():
    c = sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")), key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])
    return c[-1]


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
    print("Werkstatt: Unterlagen (Pin-Belegung, Stromlaufplan, Offen, Einrichtung, SSD) · " + os.path.basename(datei), flush=True)
    sys.path.insert(0, HIER)
    import werkstatt_unterlagen as wu                    # the MoveEye part strictly; the simulator copies belong to the Sim track
    zz = wu.ziele(wu.daten())                             # (its own release, may run ahead of MoveEye) – there only: present
    rel = lambda p: os.path.relpath(p, REPO).replace(os.sep, "/")
    falsch = [rel(p) for p, b in zz.items() if not rel(p).startswith("simulator3d/") and (not os.path.isfile(p) or open(p, "rb").read() != b)]
    ok(not falsch, "639ve (und die Platte «Zusatzteile») passen zur Quelle" + ("" if not falsch else " – " + ", ".join(falsch)))
    ok(all(os.path.isfile(p) for p in zz if rel(p).startswith("simulator3d/")), "Simulator: Dateien der Unterlagen vorhanden (Inhalt prüft werkstatt_unterlagen_test.gd)")
    home = tempfile.mkdtemp(prefix="mw_unterlagen_")
    os.environ["MOTIONWATCH_HOME"] = home
    try:
        ns = {"__name__": "mw_unterlagen_test", "__file__": datei}
        exec(compile(open(datei, encoding="utf-8").read(), datei, "exec"), ns)
        ns["DATA_DIR"] = home
        ns["log_event"] = lambda *x, **k: None
        st = str(ns["wu_selftest"]())
        ok(not st.startswith("WARNING") or (st.startswith("WARNING – Build documents") and not falsch),   # only the simulator copies ahead: ok
           "Selbsttest 639we: " + st[:120])
        for k, de in (("Pin assignment (Pi 5)", "Pin-Belegung (Pi 5)"), ("Circuit diagram", "Stromlaufplan"), ("Still open", "Offen"),
                      ("Setting up the Raspberry Pi", "Einrichtung Raspberry Pi"), ("SSD instead of memory card", "SSD statt Speicherkarte")):
            ok(ns["DE"].get(k) == de and all(ns["TRX"][L].get(k) for L in ("fr", "it", "rm")), "Text in de/fr/it/rm: %s = %s" % (k, de))
        html = ns["geh_page"]()
        i_p, i_s, i_o, i_plan = (html.index(x) for x in ('id="wu-b-pinout"', 'id="wu-b-strom"', 'id="wu-offen"', 'id="plan"'))
        ok(html.index('id="p-verkabeln"') < i_p < i_s < i_o < i_plan, "Verkabeln: Knöpfe oben (Pin-Belegung, Stromlaufplan), darunter «Offen», dann der Plan")
        ok(html.index('id="p-software"') < html.index('id="wu-b-einrichtung"') < html.index('id="p-inbetrieb"')
           and html.index('id="p-wartung"') < html.index('id="wu-b-ssd"'), "Software: Einrichtung · Wartung: SSD")
        off = ns["geh_offline_html"]() if "geh_offline_html" in ns else ""
        ok(not off or ('id="wu-offen"' in off and "wu-off" in off), "Offline-Datei: Kasten «Offen» da, Knöpfe ausgeblendet (wu-off)")
        CFG = ns["CFG"]
        CFG.update(https_extra=False, lang="de", tausch_free_gb=0.05, setup_done=True)
        assert ns["web_pw_set"](PW)[0]
        zp = os.path.join(REPO, "hardware", "gehaeuse_v6_beta", "MoveEye_Gehaeuse_v6_Beta.zip")
        if os.path.isfile(zp):                           # the checked v6 ZIP where MoveEye keeps it (for v6 parts on the plate)
            os.makedirs(os.path.dirname(ns["geh6_path"]()), exist_ok=True)
            shutil.copy(zp, ns["geh6_path"]())
        ws = ns["WebStream"](None)
        ws._serve = lambda app, ctx: None
        ws.start()
        c = ws.app.test_client()
        hd = {"Authorization": "Basic " + base64.b64encode(("admin:" + PW).encode()).decode()}
        for bid, (src, _w, _h) in BILDER.items():
            rr = c.get("/build/unterlagen/%s.jpg" % bid, headers=hd)
            ok(rr.status_code == 200 and rr.mimetype == "image/jpeg" and hashlib.sha256(rr.data).hexdigest() == hashlib.sha256(open(os.path.join(VERK, src), "rb").read()).hexdigest(),
               "/build/unterlagen/%s.jpg = Bytes der Quelle (JPG)" % bid)
        for fn in ("Taster_Fuehrung.stl", "Taster_Stopfen.stl"):
            rr = c.get("/build/nachruesten/" + fn, headers=hd)
            ok(rr.status_code == 200 and rr.data == open(os.path.join(NR, fn), "rb").read() and "attachment" in rr.headers.get("Content-Disposition", ""),
               "/build/nachruesten/%s = Bytes der Quelle (Download)" % fn)
        ok(c.get("/build/nachruesten/nix.stl", headers=hd).status_code == 404 and c.get("/build/nachruesten/..%2Fbau.json", headers=hd).status_code == 404,
           "Spezialteile: unbekannte Datei / Pfad-Trick = 404")
        ok(html.index('id="p-drucken"') < html.index('id="wu-nr"') < html.index('id="p-montage"'), "Drucken: Abschnitt «Spezialteile» (#wu-nr)")
        ok(c.get("/build/unterlagen/nix.jpg", headers=hd).status_code == 404 and c.get("/build/unterlagen/..%2Fx.jpg", headers=hd).status_code == 404,
           "unbekanntes Bild / Pfad-Trick = 404")
        if not a.ohne_browser:
            browser(ws, a, ok)
    finally:
        shutil.rmtree(home, ignore_errors=True)
    print("Werkstatt Unterlagen: " + ("OK" if not fehler else "FEHLGESCHLAGEN (%d)" % len(fehler)))
    return 1 if fehler else 0


WEG = "() => { const g = document.getElementById('gd-card'); if (g) g.style.display = 'none'; ['g2-ov', 'g2-spot', 'g2-bub'].forEach(i => { const e = document.getElementById(i); if (e) e.remove(); }); }"


def shot(pg, a, n, sel=None):
    if a.bilder:
        pg.wait_for_timeout(400)                           # the window fades in (0.15–0.26 s)
        p = os.path.join(a.bilder, n + ".jpg")
        if sel:
            pg.locator(sel).first.screenshot(path=p, type="jpeg", quality=85)
        else:
            pg.screenshot(path=p, type="jpeg", quality=85)


def tab(pg, name):
    pg.evaluate("n => gTab(n)", name)
    pg.wait_for_function("n => { const p = document.getElementById('p-' + n); return p && p.classList.contains('on'); }", arg=name, timeout=15000)
    pg.evaluate("() => document.querySelectorAll('details.wk').forEach(d => { d.open = true; })")   # real-werkstatt-klappen: Bereiche einklappbar (639wa) – hier alles offen


def bar_title(pg):
    return pg.evaluate("() => { const w = document.querySelector('.fx-win'); const b = w && w.querySelector(':scope > .fx-bar > b'); return b ? b.textContent.trim() : ''; }")


def bild_pruefen(pg, ok, name, bid, a, pc):
    pg.click("#wu-b-" + bid)
    pg.wait_for_function("() => WU_API.state().loaded && WU_API.state().cur", timeout=15000)
    st = pg.evaluate("() => WU_API.state()")
    w, h = BILDER[bid][1:]
    ok(st["cur"] == bid and st["shell"] and st["nat"] == [w, h], name + ": %s geladen (%d × %d) in der Hülle" % (bid, w, h))
    ok(bar_title(pg) == TITEL[bid]["de"] and pg.locator(".fx-win .fx-x").is_visible(), name + ": Titel «%s», rundes × sichtbar" % TITEL[bid]["de"])
    x = pg.locator(".fx-win .fx-x").bounding_box()
    ok(x and x["width"] >= 40 and x["height"] >= 40, name + ": × gross genug zum Antippen (%dx%d)" % ((x or {}).get("width", 0), (x or {}).get("height", 0)))
    zb = pg.locator("#wu-zoom").bounding_box()
    ok(zb and zb["height"] > 250 and zb["width"] > 300, name + ": Bild gross (%d × %d)" % ((zb or {}).get("width", 0), (zb or {}).get("height", 0)))
    shot(pg, a, "%s_%s_1_offen" % (name, bid))
    s0 = st["s"]
    pg.click("#wu-zi")
    pg.click("#wu-zi")
    st = pg.evaluate("() => WU_API.state()")
    ok(st["s"] > s0 * 1.5, name + ": «+» vergrössert (%.2f → %.2f)" % (s0, st["s"]))
    x0, y0 = st["x"], st["y"]
    cx, cy = zb["x"] + zb["width"] / 2, zb["y"] + zb["height"] / 2
    pg.mouse.move(cx, cy)
    pg.mouse.down()
    pg.mouse.move(cx - 80, cy - 90, steps=6)
    pg.mouse.up()
    st = pg.evaluate("() => WU_API.state()")
    ok(st["x"] < x0 - 40 and st["y"] < y0 - 40, name + ": ziehen verschiebt (%d,%d → %d,%d)" % (x0, y0, st["x"], st["y"]))
    shot(pg, a, "%s_%s_2_gezoomt" % (name, bid))
    if pc:
        s1 = st["s"]
        pg.mouse.move(cx, cy)
        pg.mouse.wheel(0, -300)
        pg.wait_for_timeout(150)
        ok(pg.evaluate("() => WU_API.state().s") > s1, name + ": Rad zoomt")
    pg.click("#wu-fit")
    st = pg.evaluate("() => WU_API.state()")
    ok(abs(st["s"] - st["min"]) < 1e-6 and st["s"] <= 1, name + ": «Einpassen» zeigt das ganze Bild")
    pg.click(".fx-win .fx-x")
    pg.wait_for_function("() => !document.querySelector('.fx-win') && document.getElementById('wu-view').hidden", timeout=5000)
    ok(pg.locator("#p-verkabeln").is_visible() and not pg.evaluate("() => WU_API.state().cur"), name + ": × schliesst – zurück in Verkabeln")


def dok_pruefen(pg, ok, name, did, reiter, a, lang="de"):
    tab(pg, reiter)
    b = pg.locator("#wu-b-" + did)
    ok(b.is_visible() and b.inner_text().strip().endswith(TITEL[did][lang]), name + ": Knopf «%s» in %s" % (TITEL[did][lang], reiter))
    b.click()
    pg.wait_for_function("() => WU_API.state().doc > 500", timeout=10000)
    ok(bar_title(pg) == TITEL[did][lang] and pg.locator("#wu-doc").is_visible() and pg.locator("#wu-doc h2").count() == 1,
       name + ": Dokument lesbar in der Hülle (%d Zeichen)" % pg.evaluate("() => WU_API.state().doc"))
    ok(not pg.locator("#wu-note").is_visible(), name + ": %s – Dokument in der Sprache (kein Hinweis «nur auf Deutsch»)" % lang)
    ok(pg.locator("#wu-doc h2").inner_text().strip().startswith(DOK_H[did][lang]), name + ": Überschrift %s «%s»" % (lang, pg.locator("#wu-doc h2").inner_text().strip()[:40]))
    shot(pg, a, "%s_%s_%s" % (name, did, lang))
    pg.click(".fx-win .fx-x")
    pg.wait_for_function("() => !document.querySelector('.fx-win') && document.getElementById('wu-view').hidden", timeout=5000)
    ok(pg.locator("#p-" + reiter).is_visible(), name + ": × schliesst – zurück in " + reiter)


def nr_pruefen(pg, ok, name, a, base):
    tab(pg, "drucken")
    box = pg.locator("#wu-nr")
    ok(box.is_visible() and box.locator("h2").inner_text().strip() == "🔧 Spezialteile (provisorisch)", name + ": Drucken – Abschnitt «🔧 Spezialteile (provisorisch)» sichtbar")
    ok("später fest ins Gehäuse" in box.locator(".nrh").inner_text() and "Gehäuse-Beta" in box.locator(".nrh").inner_text(), name + ": Hinweis «später fest ins Gehäuse … Gehäuse-Beta»")
    li = box.locator("a.big[data-datei]")
    ok(li.count() == 9 and all(li.nth(i).inner_text().strip() == "⬇ STL laden" for i in range(9)), name + ": 9 Knöpfe «⬇ STL laden» (Taster 2, SG90 2, Adapter, K1–K4)")
    ok(box.locator(".nre").count() == 9 and "entfällt mit der Gehäuse-Beta" in box.locator(".nre").first.inner_text(), name + ": jedes Teil mit «entfällt mit der Gehäuse-Beta»")
    ok(box.locator("ol li").count() == 7 and "Zahnstocher" in box.locator("ol").inner_text(), name + ": Einbau Taster in 7 Schritten")
    ok(pg.locator("#wu-nr-platte").is_visible(), name + ": Knopf «3MF laden» der Platte «Zusatzteile»")
    with pg.expect_download(timeout=30000) as dl:
        pg.click("#wu-nr-platte")
    d = dl.value
    ok(open(d.path(), "rb").read() == open(os.path.join(NR, "MoveEye_Platte_Zusatzteile_X2D.3mf"), "rb").read(), name + ": Platte «Zusatzteile» = 3MF der Quelle")
    with pg.expect_download(timeout=30000) as dl:
        box.locator('a.big[data-datei="MoveEye_06_Kopf_SG90_provisorisch.stl"]').click()
    d = dl.value
    ok(open(d.path(), "rb").read() == open(os.path.join(NR, "MoveEye_06_Kopf_SG90_provisorisch.stl"), "rb").read(), name + ": Kopf SG90 (gross, sonst von GitHub) = STL der Quelle")
    with pg.expect_download(timeout=15000) as dl:
        li.first.click()
    d = dl.value
    ok(d.suggested_filename.endswith("Taster_Fuehrung.stl") and open(d.path(), "rb").read() == open(os.path.join(NR, "Taster_Fuehrung.stl"), "rb").read(),
       name + ": Download Führung = STL der Quelle (%s)" % d.suggested_filename)
    pg.evaluate("() => window.scrollTo(0, document.getElementById('wu-nr').getBoundingClientRect().top + scrollY - 70)")
    shot(pg, a, name + "_drucken_nachruesten")
    if name == "handy":
        shot(pg, a, name + "_spezialteile_ganz", "#wu-nr")
    pg.click("#wu-nr-img-taster_vorschau")
    pg.wait_for_function("() => WU_API.state().loaded && WU_API.state().cur === 'taster_vorschau'", timeout=15000)
    ok(bar_title(pg) == "Vorschau der Teile", name + ": Vorschau in der Ansicht")
    pg.click(".fx-win .fx-x")
    pg.wait_for_function("() => !document.querySelector('.fx-win')", timeout=5000)
    pg.click("#wu-b-taster_skizze")
    pg.wait_for_function("() => WU_API.state().loaded && WU_API.state().cur === 'taster_skizze'", timeout=15000)
    ok(bar_title(pg) == "Skizze (Schnitt, Masse vorläufig)", name + ": Skizze in der Ansicht")
    shot(pg, a, name + "_skizze")
    pg.click(".fx-win .fx-x")
    pg.wait_for_function("() => !document.querySelector('.fx-win') && document.getElementById('p-drucken').classList.contains('on')", timeout=5000)


DS_GOT = []


def fake_druckstudio():
    """a stand-in for DruckStudio 0.2.2 on 127.0.0.1:5180 (CORS for the MoveEye address, X-DruckStudio required) – None if the port is busy"""
    import http.server
    import json as _j

    class H(http.server.BaseHTTPRequestHandler):
        def log_message(self, *x):
            pass

        def _cors(self):
            self.send_header("Access-Control-Allow-Origin", self.headers.get("Origin") or "*")
            self.send_header("Access-Control-Allow-Headers", "Content-Type, X-DruckStudio")
            self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
            self.send_header("Access-Control-Allow-Private-Network", "true")

        def do_OPTIONS(self):
            self.send_response(204); self._cors(); self.end_headers()

        def _ans(self, code, o):
            b = _j.dumps(o).encode()
            self.send_response(code); self._cors(); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(b)))
            self.end_headers(); self.wfile.write(b)

        def do_GET(self):
            self._ans(200, {"ok": True, "version": "0.2.2-test"}) if self.path == "/api/info" else self._ans(404, {"ok": False})

        def do_POST(self):
            n = int(self.headers.get("Content-Length") or 0)
            body = self.rfile.read(n)
            if self.headers.get("X-DruckStudio") != "1":
                return self._ans(403, {"ok": False, "fehler": "Kopfzeile"})
            DS_GOT.append(_j.loads(body))
            self._ans(200, {"ok": True, "id": "test"})
    try:
        s = http.server.ThreadingHTTPServer(("127.0.0.1", 5180), H)
    except OSError:
        return None
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s


def wp_pruefen(pg, ok, name, a):
    """«🧩 Platte zusammenstellen» (639wf): Liste, «Alle Zusatzteile», «Auf Platte verteilen» = 3MF, DruckStudio-Knopf"""
    import io
    import zipfile
    box = pg.locator("#wp-box")
    box.scroll_into_view_if_needed()
    n6 = pg.evaluate("() => WP_API.teile().filter(i => i.startsWith('v6:')).length")
    nsp = pg.evaluate("() => WP_API.teile().filter(i => i.startsWith('sp:')).length")
    ok(box.is_visible() and n6 >= 28 and nsp == 5, name + ": Platte – Liste mit %d Gehäuse-Druckteilen + %d Spezialteilen" % (n6, nsp))
    pg.click("#wp-zusatz")
    sel = pg.evaluate("() => WP_API.sel()")
    ok(len(sel) == 9, name + ": «Alle Zusatzteile» hakt 9 Teile an (5 Spezialteile + K1–K4)")
    with pg.expect_download(timeout=90000) as dl:
        pg.click("#wp-bauen")
    d = dl.value
    m = zipfile.ZipFile(io.BytesIO(open(d.path(), "rb").read())).read("3D/3dmodel.model").decode()
    ok(d.suggested_filename.endswith("_X2D.3mf") and m.count("<item ") == 9, name + ": «Auf Platte verteilen» = eine 3MF mit 9 Teilen (%s)" % d.suggested_filename)
    ok("Bereit" in pg.locator("#wp-msg").inner_text(), name + ": Meldung «Bereit: …»")
    shot(pg, a, name + "_platte")
    pg.click("#wp-keine")
    pg.click("#wp-bauen")
    pg.wait_for_function("() => /Nichts ausgewählt/.test(document.getElementById('wp-msg').textContent)", timeout=5000)
    ok(True, name + ": nichts angehakt – Meldung «Nichts ausgewählt.»")
    if name == "pc":                                       # all case parts: several plates as ZIP
        pg.click("#wp-alle")
        with pg.expect_download(timeout=120000) as dl:
            pg.click("#wp-bauen")
        d = dl.value
        z = zipfile.ZipFile(d.path())
        ok(d.suggested_filename.endswith(".zip") and len(z.namelist()) >= 2, name + ": «Alle Gehäuseteile» = %d Platten im ZIP" % len(z.namelist()))
        pg.click("#wp-keine")
    # 4.90.0 «💾 DruckStudio herunterladen»: always visible (also without DruckStudio), starts on the filtered release page, then
    # straight to the .exe of the newest release «druckstudio-*» (GitHub API replaced here – no internet in the test)
    dl_ = pg.locator("#wp-dl")
    h0 = dl_.get_attribute("href") or ""
    ok(dl_.is_visible() and "releases?q=druckstudio" in h0 and dl_.get_attribute("target") == "_blank"
       and "SmartScreen" in pg.locator("#wp-box .wp-dl").inner_text(), name + ": «DruckStudio herunterladen» sichtbar, Hinweis Windows (%s)" % h0)
    rel = [{"tag_name": "sim-9.9.9", "draft": False, "assets": [{"name": "sim-web.zip", "browser_download_url": "https://github.com/x/sim-web.zip"}]},
           {"tag_name": "druckstudio-0.9.1", "draft": False, "assets": [{"name": "DruckStudio.exe",
            "browser_download_url": "https://github.com/DonElektro/MotionWatch/releases/download/druckstudio-0.9.1/DruckStudio.exe"}]},
           {"tag_name": "druckstudio-0.9.0", "draft": False, "assets": [{"name": "DruckStudio.exe", "browser_download_url": "https://github.com/old.exe"}]}]
    pg.route("https://api.github.com/**", lambda r: r.fulfill(status=200, content_type="application/json", body=json.dumps(rel),
                                                              headers={"Access-Control-Allow-Origin": "*"}))
    dl_.hover()
    try:
        pg.wait_for_function("() => /druckstudio-0\\.9\\.1\\/DruckStudio\\.exe$/.test(document.getElementById('wp-dl').href)", timeout=8000)
    except Exception:
        pass
    h1 = dl_.get_attribute("href") or ""
    ok(h1.endswith("/druckstudio-0.9.1/DruckStudio.exe") and dl_.get_attribute("target") is None,
       name + ": «DruckStudio herunterladen» zeigt direkt auf die neueste DruckStudio.exe (%s)" % h1)
    pg.unroute("https://api.github.com/**")
    pg.wait_for_timeout(1700)                              # the DruckStudio question runs after the first tick (1.5 s at most)
    vis = pg.locator("#wp-ds").is_visible()
    if DS_GOT is not None and pg.evaluate("() => window.__ds") is None and vis:
        pg.evaluate("() => { const c = document.querySelector('#wp-liste input[data-id=\"sp:taster_stopfen\"]'); c.checked = true; }")
        pg.click("#wp-ds")
        pg.wait_for_function("() => /DruckStudio/.test(document.getElementById('wp-msg').textContent)", timeout=30000)
        got = DS_GOT[-1] if DS_GOT else {}
        ok(len(got.get("teile", [])) == 1 and got.get("herkunft") == "werkstatt" and len(got["teile"][0].get("stl", "")) > 1000,
           name + ": «An DruckStudio senden» – Auftrag mit Teileliste (STL base64) angekommen, %s" % pg.locator("#wp-msg").inner_text())
    else:
        ok(vis == bool(FAKE_DS), name + ": DruckStudio-Knopf nur sichtbar, wenn DruckStudio antwortet (%s)" % vis)


FAKE_DS = None


def browser(ws, a, ok):
    from werkzeug.serving import make_server
    httpd = make_server("127.0.0.1", 0, ws.app, threaded=True)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    base = "http://127.0.0.1:%d" % httpd.server_port
    if a.bilder:
        os.makedirs(a.bilder, exist_ok=True)
    global FAKE_DS
    FAKE_DS = fake_druckstudio()
    from playwright.sync_api import sync_playwright
    try:
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=["--no-proxy-server", "--use-gl=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
            for name, kw in (("handy", dict(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True, device_scale_factor=2)),
                             ("ipad", dict(viewport={"width": 820, "height": 1180}, is_mobile=True, has_touch=True, device_scale_factor=2)),
                             ("pc", dict(viewport={"width": 1280, "height": 800}))):
                ctx = br.new_context(http_credentials={"username": "admin", "password": PW}, accept_downloads=True, **kw)
                ctx.add_init_script("try { localStorage.setItem('mw-lang', 'de'); localStorage.setItem('mw-sheet', 'full'); } catch (e) {}")
                pg = ctx.new_page()
                fe = []
                pg.on("pageerror", lambda e: fe.append(str(e)[:300]))
                pg.on("console", lambda m: fe.append("console: " + m.text[:200]) if m.type == "error" and "favicon" not in m.text and "WebGL" not in m.text else None)
                pg.goto(base + "/build#verkabeln", wait_until="domcontentloaded")
                pg.wait_for_function("() => typeof wuOpen === 'function' && window.MWFX && MWFX.level && typeof LANG !== 'undefined' && LANG === 'de'", timeout=60000)
                tab(pg, "verkabeln")
                bp, bs = pg.locator("#wu-b-pinout"), pg.locator("#wu-b-strom")
                ok(bp.is_visible() and bs.is_visible(), name + ": Verkabeln – zwei Knöpfe sichtbar")
                ok(bp.inner_text().strip() == "📌 Pin-Belegung (Pi 5)" and bs.inner_text().strip() == "⚡ Stromlaufplan",
                   name + ": «📌 Pin-Belegung (Pi 5)» · «⚡ Stromlaufplan» (%s · %s)" % (bp.inner_text().strip(), bs.inner_text().strip()))
                yb = bp.bounding_box()["y"]
                yo = pg.locator("#wu-offen").bounding_box()["y"]
                yp = pg.locator("#plan").bounding_box()["y"]
                ok(yb < yo < yp, name + ": Knöpfe oben, darunter «Offen», dann der Plan")
                li = pg.locator("#wu-offen-l li")
                tx = " | ".join(li.all_inner_texts())
                ok(li.count() == 1 and "Vorwiderstände" in tx and "10-poligen" not in tx and pg.locator("#wu-offen > b").inner_text().strip() == "⚠ Offen",
                   name + ": Kasten «Offen» mit einem Punkt (Vorwiderstände; Wärmebild-Kabel geklärt)")
                pg.evaluate("() => window.scrollTo(0, 0)")
                shot(pg, a, name + "_verkabeln")
                for bid in ("pinout", "strom"):
                    bild_pruefen(pg, ok, name, bid, a, name == "pc")
                dok_pruefen(pg, ok, name, "einrichtung", "software", a)
                dok_pruefen(pg, ok, name, "ssd", "wartung", a)
                nr_pruefen(pg, ok, name, a, base)
                wp_pruefen(pg, ok, name, a)
                if name in ("handy", "ipad"):            # aus Mehr: «Bauen» im Fenster, das Bild = eine Ebene
                    pg.goto(base + "/more", wait_until="domcontentloaded")
                    pg.wait_for_function("() => window.MWFX && document.getElementById('m-build')", timeout=30000)
                    pg.wait_for_timeout(800)
                    pg.evaluate(WEG)
                    pg.click("#m-build")
                    pg.wait_for_function("() => { const f = document.querySelector('.fx-win iframe'); try { return f && f.contentWindow.wuOpen && f.contentWindow.WU_API; } catch (e) { return false; } }", timeout=60000)
                    fr = pg.frame_locator(".fx-win iframe")
                    fw = [f for f in pg.frames if "/build" in f.url][0]
                    fw.evaluate("() => gTab('verkabeln')")
                    fw.wait_for_function("() => document.getElementById('p-verkabeln').classList.contains('on')", timeout=10000)
                    pg.evaluate(WEG)                      # the coach-mark tour (516, #g2-ov over everything): end it like other tests
                    t0 = bar_title(pg)
                    fr.locator("#wu-b-pinout").click()
                    fw.wait_for_function("() => WU_API.state().loaded && WU_API.state().shell", timeout=15000)
                    ok(bar_title(pg) == TITEL["pinout"]["de"] and fr.locator("#wu-zoom").is_visible() and not fr.locator("#p-verkabeln").is_visible(),
                       name + ": aus Mehr – Bild als Ebene im Fenster (Titel «%s» statt «%s»)" % (bar_title(pg), t0))
                    shot(pg, a, name + "_mehr_ebene")
                    pg.click(".fx-win .fx-x")
                    fw.wait_for_function("() => !WU_API.state().cur && document.getElementById('wu-view').hidden", timeout=5000)
                    ok(bar_title(pg) == t0 and pg.locator(".fx-win").count() == 1 and fr.locator("#p-verkabeln").is_visible(),
                       name + ": × = eine Ebene zurück (wieder «%s», Verkabeln sichtbar)" % t0)
                    pg.click(".fx-win .fx-x")
                if name == "pc":
                    for L in ("fr", "it", "rm", "en"):
                        with pg.expect_navigation(wait_until="domcontentloaded", timeout=30000):
                            pg.evaluate("k => { langSet(k); }", L)
                        pg.wait_for_function("k => typeof wuOpen === 'function' && LANG === k", arg=L, timeout=60000)
                        tab(pg, "verkabeln")
                        ok(pg.locator("#wu-b-pinout").inner_text().strip().endswith(TITEL["pinout"][L])
                           and pg.locator("#wu-b-strom").inner_text().strip().endswith(TITEL["strom"][L])
                           and pg.locator("#wu-offen > b").inner_text().strip() == "⚠ " + OFFEN[L], name + ": %s – Knöpfe und «%s»" % (L, OFFEN[L]))
                        if L == "fr":
                            ok("résistances" in " ".join(pg.locator("#wu-offen-l li").all_inner_texts()), name + ": fr – offene Punkte französisch")
                            pg.evaluate("() => window.scrollTo(0, 0)")
                            shot(pg, a, name + "_verkabeln_fr")
                        dok_pruefen(pg, ok, name, "ssd", "wartung", a, L)
                        if L == "fr":
                            tab(pg, "drucken")
                            ok(pg.locator("#wu-nr > h2").inner_text().strip() == "🔧 Pièces spéciales (provisoires)"
                               and "Télécharger le STL" in pg.locator("#wu-nr a.big[data-datei]").first.inner_text()
                               and pg.locator("#wp-bauen").inner_text().strip().endswith("Répartir sur le plateau"), name + ": fr – «Spezialteile» und «Platte» französisch")
                    with pg.expect_navigation(wait_until="domcontentloaded", timeout=30000):
                        pg.evaluate("k => { langSet(k); }", "de")
                ok(not fe, name + ": keine JS-Fehler" + ("" if not fe else " – " + " | ".join(fe[:3])))
                ctx.close()
            br.close()
    finally:
        httpd.shutdown()


if __name__ == "__main__":
    sys.exit(main())
