#!/usr/bin/env python3
"""MoveEye: Test der «swisstopo-Karte» (Idee 32, Teil 639zzq, werkzeuge/karten/swisstopo.py).

  python3 -W ignore werkzeuge/swisstopo_karte_test.py [--bilder ORDNER] [--ohne-browser] [--datei X.py]
  python3 -W ignore werkzeuge/swisstopo_karte_test.py --echt ORDNER [--bilder ORDNER]   # die echten Dateien (Ausgabe von swisstopo.py)

Ohne --echt: ein Stil wie der von swisstopo (Quellen base / relief / terrain, Frutiger-Schriften, Symbole), daraus mit
swisstopo.py das Paket (Quellen umbenannt, terrain + seine Ebene weg, Schriften Noto Sans, Symbole relativ, karte.json,
LIZENZEN.txt) und zwei kleine PMTiles um Seon. A) im Prozess: Selbsttest, ohne Pins «kommt mit einem Update», ohne
Offline-Karte «zuerst die Offline-Karte», falsche Datei abgelehnt, Laden mit Prüfsumme, Kacheln / Stil / Symbole über den
Server, nur der Admin lädt / entfernt, Vorgabe «map_swisstopo», veröffentlicht (projekt_veroeffentlicht) = bleibt sichtbar, Entfernen
der Offline-Karte nimmt die swisstopo-Karte mit. B) im Browser (eigener Prozess, Laden über HTTP): /karte in iPhone- und
iPad-Breite mit Schalter «Standard | Topo | swisstopo», Quellenangabe «© swisstopo», Kacheln von /karte/s/, Wechsel hin
und zurück, Vorgabe aus den Einstellungen ohne gemerkte Wahl, Kasten in Einstellungen → Standort, keine Anfrage nach aussen.
"""
import argparse
import base64
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request
import zipfile

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
sys.path.insert(0, os.path.join(HIER, "karten"))
import karten_test as KT                                    # noqa: E402  (test map, PMTiles writer, web package from the cache)
import swisstopo as SW                                       # noqa: E402

ok, FEHLER, SEON = KT.ok, KT.FEHLER, KT.SEON


def stil_wie_swisstopo():
    """the structure of ch.swisstopo.basemap.vt (sources by tiles.json, a DEM for 3D, Frutiger fonts, one sprite)"""
    return {"version": 8, "name": "basemap", "glyphs": "https://vectortiles.geo.admin.ch/fonts/{fontstack}/{range}.pbf",
            "sprite": "https://vectortiles.geo.admin.ch/styles/ch.swisstopo.basemap.vt/sprite/sprite",
            "sources": {"base_v1.0.0": {"type": "vector", "url": "https://vectortiles.geo.admin.ch/tiles/ch.swisstopo.base.vt/v1.0.0/tiles.json",
                                        "attribution": "© swisstopo"},
                        "relief_v1.0.0": {"type": "vector", "url": "https://vectortiles.geo.admin.ch/tiles/ch.swisstopo.relief.vt/v1.0.0/tiles.json"},
                        "terrain_v1.0.0": {"type": "raster-dem", "url": "https://3d.geo.admin.ch/ch.swisstopo.terrain.3d/v1/tiles.json"}},
            "terrain": {"source": "terrain_v1.0.0"},
            "layers": [{"id": "background", "type": "background", "paint": {"background-color": "#f7f6f2"}},
                       {"id": "relief", "type": "fill", "source": "relief_v1.0.0", "source-layer": "relief", "paint": {"fill-color": "#9a9a9a", "fill-opacity": 0.35}},
                       {"id": "hillshade", "type": "hillshade", "source": "terrain_v1.0.0"},
                       {"id": "water", "type": "fill", "source": "base_v1.0.0", "source-layer": "water", "paint": {"fill-color": "#7fc4f0"}},
                       {"id": "wald", "type": "fill", "source": "base_v1.0.0", "source-layer": "landcover", "paint": {"fill-color": "#c5e2b0"}},
                       {"id": "strasse", "type": "line", "source": "base_v1.0.0", "source-layer": "transportation",
                        "paint": {"line-color": "#e9c46a", "line-width": 4}},
                       {"id": "ort", "type": "symbol", "source": "base_v1.0.0", "source-layer": "place",
                        "layout": {"text-field": ["get", "name"], "text-font": ["Frutiger Neue Condensed Bold"], "text-size": 16,
                                   "icon-image": "punkt"}, "paint": {"text-color": "#222", "text-halo-color": "#fff", "text-halo-width": 2}},
                       {"id": "see", "type": "symbol", "source": "base_v1.0.0", "source-layer": "water_name",
                        "layout": {"text-field": ["get", "name"], "text-font": ["literal", ["Frutiger Neue Italic", "Frutiger Neue Regular"]]},
                        "paint": {"text-color": "#1b5fa8"}}]}


def kacheln_swisstopo(path_base, path_relief):
    tiles_b, tiles_r = {}, {}
    for z in range(6, 15):
        _, x0, y0 = KT._tile_of(SEON[0], SEON[1], z)
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                tx, ty = x0 + dx, y0 + dy
                P = lambda la, lo: KT._px(la, lo, z, tx, ty)
                sq = lambda a, b, c, d: [P(a, b), P(a, d), P(c, d), P(c, b), P(a, b)]
                tiles_b[(z, tx, ty)] = KT.mvt({
                    "water": [(3, [sq(47.305, 8.195, 47.275, 8.225)], {"class": "lake"})],
                    "landcover": [(3, [sq(47.36, 8.13, 47.35, 8.15)], {"class": "wood"})],
                    "transportation": [(2, [[P(47.40, 8.10), P(47.30, 8.22)]], {"class": "primary"})],
                    "place": [(1, [[P(SEON[0], SEON[1])]], {"name": "Seon", "class": "village"})],
                    "water_name": [(1, [[P(47.29, 8.21)]], {"name": "Hallwilersee"})]})
                tiles_r[(z, tx, ty)] = KT.mvt({"relief": [(3, [sq(47.352, 8.15, 47.343, 8.175)], {"class": "shade"})]})
    KT.pmtiles_schreiben(path_base, tiles_b)
    KT.pmtiles_schreiben(path_relief, tiles_r)
    return tiles_b


def symbole(d):
    import numpy as np
    import cv2
    os.makedirs(d, exist_ok=True)
    for suf, n in (("", 12), ("@2x", 24)):
        im = np.zeros((n, n, 4), np.uint8); cv2.circle(im, (n // 2, n // 2), n // 3, (40, 40, 200, 255), -1)
        cv2.imwrite(os.path.join(d, "sprite%s.png" % suf), im)
        json.dump({"punkt": {"x": 0, "y": 0, "width": n, "height": n, "pixelRatio": 1 if not suf else 2}}, open(os.path.join(d, "sprite%s.json" % suf), "w"))


def paket_bauen(tmp):
    """the three swisstopo files through swisstopo.py (web, pins) + their pins"""
    aus = os.path.join(tmp, "sw"); roh = os.path.join(aus, "roh")
    os.makedirs(roh)
    json.dump(stil_wie_swisstopo(), open(os.path.join(roh, "style_swisstopo.json"), "w"))
    symbole(os.path.join(roh, "sprites"))
    kacheln_swisstopo(os.path.join(aus, SW.NAMEN["swbase"]), os.path.join(aus, SW.NAMEN["swrelief"]))
    SW.schritt_web(aus)
    SW.pins(aus)
    return aus, lesen_pins(os.path.join(aus, "pins.txt"))


def lesen_pins(p):
    out = {}
    for m in re.finditer(r"^PIN (\w+) name=(\S+) size=(\d+) sha256=([0-9a-f]{64}) unpacked=(\d+) tag=(\S+)", open(p).read(), re.M):
        r, n, s, h, u, t = m.groups()
        out[r] = {"name": n, "size": int(s), "sha256": h, "unpacked": int(u), "tag": t}
    return out


def teil_stil():
    print("Stil (swisstopo.py)", flush=True)
    neu, info, sp = SW.stil_umbauen(stil_wie_swisstopo())
    ok(set(neu["sources"]) == {"swisstopo", "swissrelief"} and all(q["tiles"] == [] and "url" not in q for q in neu["sources"].values()),
       "Quellen umbenannt (swisstopo / swissrelief), ohne Adresse von swisstopo")
    ok(info["entfernt"] == ["terrain_v1.0.0"] and info["ebenen_weg"] == ["hillshade"] and "terrain" not in neu, "Quelle terrain und ihre Ebene weggelassen, 3D-Gelände aus")
    fonts = {json.dumps(l["layout"]["text-font"]) for l in neu["layers"] if "text-font" in (l.get("layout") or {})}
    ok(fonts == {'["Noto Sans Medium"]', '["literal", ["Noto Sans Italic", "Noto Sans Regular"]]'} and "Frutiger" not in json.dumps(neu),
       "Schriften auf Noto Sans der Offline-Karte: " + ", ".join(sorted(fonts)))
    ok(neu["sprite"] == "sprites/sprite" and sp == [("sprite", stil_wie_swisstopo()["sprite"])] and neu["glyphs"].startswith("fonts/"), "Symbole und Schriften relativ")
    ok("geo.admin.ch" not in json.dumps(neu), "keine Adresse von swisstopo im Stil")
    try:
        SW.stil_umbauen({"version": 8, "sources": {"x": {"type": "vector", "url": "https://example.org/tiles.json"}}, "layers": []})
        ok(False, "Stil ohne ch.swisstopo.base.vt wird abgelehnt")
    except ValueError:
        ok(True, "Stil ohne ch.swisstopo.base.vt wird abgelehnt")


def laden(datei):
    home = tempfile.mkdtemp(prefix="mw_sw_home_")
    os.environ["MOTIONWATCH_HOME"] = home
    ns = {"__name__": "mw_sw_test", "__file__": os.path.abspath(datei)}
    exec(compile(open(datei, encoding="utf-8").read(), datei, "exec"), ns)
    ns["DATA_DIR"] = home
    ns["log_event"] = lambda *x, **k: None
    return ns, home


def teil_a(datei, kq_rel, kq_pins, sw_aus, sw_pins):
    from piper_test import Srv
    print("A) MoveEye-Teil 639zzq: swisstopo-Karte (im Prozess)", flush=True)
    ns, home = laden(datei)
    ok(ns["kq_selftest"](), "Selbsttest 639zzq (mit swisstopo-Teil)")
    KS, KF, CFG = ns["KS_FILES"], ns["KQ_FILES"], ns["CFG"]
    echt = {r: dict(f) for r, f in KS.items()}
    ok(ns["ks_pinned"]() == all(f["size"] for f in echt.values()), "Pins in der Datei: " + ("echt" if ns["ks_pinned"]() else "noch keine («kommt mit einem Update»)"))
    for f in KS.values():
        f.update(size=0, sha256="", unpacked=0)
    ns["KS_RT"]["ok_t"] = 0
    ok(ns["ks_download"]() == (False, "comes with an update") and not ns["kq_state"]()["sw"], "ohne Pins: kein Laden, aus")
    srv = Srv()
    for f in list(kq_pins.values()):
        srv.files["/" + f["tag"] + "/" + f["name"]] = open(os.path.join(kq_rel, f["name"]), "rb").read()
    for f in sw_pins.values():
        srv.files["/" + f["tag"] + "/" + f["name"]] = open(os.path.join(sw_aus, f["name"]), "rb").read()
    ns["KQ_BASE"]["url"] = srv.url
    for r, f in sw_pins.items():
        KS[r].update({k: v for k, v in f.items() if k != "tag"})
    ns["KS_RT"]["ok_t"] = 0
    CFG.update(https_extra=False, lang="de", tausch_free_gb=0.02)
    ok(ns["ks_pinned"]() and ns["ks_download"]() == (False, "first load the offline map of Switzerland"), "ohne Offline-Karte: «zuerst die Offline-Karte Schweiz laden»")
    for r, f in kq_pins.items():
        KF[r].update({k: v for k, v in f.items() if k != "tag"})
    ns["KQ_RT"]["ok_t"] = 0
    ok(ns["kq_download"](wait=True)[0] and ns["kq_on"](), "Offline-Karte (Testdateien) geladen")
    p_ = "/" + sw_pins["swbase"]["tag"] + "/" + sw_pins["swbase"]["name"]
    srv.tamper.add(p_)
    r_ = ns["ks_download"](wait=True)
    ok(not r_[0] and not ns["ks_on"]() and not os.path.isdir(ns["ks_dir"]()), f"veränderte Datei abgelehnt ({r_[1][:60]}), kein halber Ordner")
    srv.tamper.discard(p_)
    shutil.rmtree(ns["ks_dl_dir"](), ignore_errors=True)
    r_ = ns["ks_download"](wait=True)
    ns["KS_RT"]["ok_t"] = 0
    ok(r_[0] and ns["ks_on"](), "swisstopo-Karte geladen und geprüft (%s)" % r_[1])
    st = ns["kq_state"]()
    ok(st["sw"] and set(st["sw_layers"]) == {"swt", "swr"} and st["sw_layers"]["swt"]["ext"] == "mvt" and st["def"] == "topo",
       "Zustand: sw an, Schichten swt / swr, Vorgabe noch Topo")
    CFG["map_swisstopo"] = True
    ok(ns["kq_state"]()["def"] == "swt" and '"sw": true' in ns["kq_head"](), "Einstellung «map_swisstopo» = Vorgabe swisstopo für alle Karten")
    CFG["map_swisstopo"] = False
    PW = "Admin-Swiss-123"
    assert ns["web_pw_set"](PW)[0]
    assert ns["users_action"]({"action": "add", "name": "Anna", "password": "anna-pass-1", "role": "family"})[0]
    ws = ns["WebStream"](None); ws._serve = lambda app, ctx: None; ws.start()
    c = ws.app.test_client(use_cookies=False)
    H = {"Authorization": "Basic " + base64.b64encode(f"admin:{PW}".encode()).decode()}
    HA = {"Authorization": "Basic " + base64.b64encode(b"Anna:anna-pass-1").decode()}
    lay = st["sw_layers"]["swt"]
    z, x, y = KT._tile_of(SEON[0], SEON[1], 14)
    r = c.get(f"/karte/s/{lay['key']}/swt/{z}/{x}/{y}.mvt", headers=HA)
    ok(r.status_code == 200 and r.headers.get("Content-Encoding") == "gzip" and len(r.data) > 50, f"Kachel Seon z14 über /karte/s/ ({r.status_code}, {len(r.data)} Bytes, auch für Benutzer)")
    ok(c.get(f"/karte/s/000000000000/swt/{z}/{x}/{y}.mvt", headers=H).status_code == 404, "falscher Schlüssel: 404")
    r = c.get("/karte/sw/style.json", headers=HA)
    sty = r.get_json(silent=True) or {}
    ok(r.status_code == 200 and "swisstopo" in sty.get("sources", {}), "Stil über /karte/sw/style.json")
    ok(c.get("/karte/sw/sprites/sprite.png", headers=H).status_code == 200 and c.get("/karte/sw/LIZENZEN.txt", headers=H).status_code == 200
       and c.get("/karte/sw/karte.json", headers=H).status_code == 404 and c.get("/karte/sw/../karte.ok", headers=H).status_code == 404,
       "Symbole und Lizenz ja, karte.json / ausserhalb nein")
    ok("swisstopo" in c.get("/karte/sw/LIZENZEN.txt", headers=H).data.decode() and "Noto Sans" in c.get("/karte/sw/LIZENZEN.txt", headers=H).data.decode(), "LIZENZEN.txt nennt swisstopo und Noto Sans")
    ok(c.post("/api/karte", json={"action": "sw_delete"}, headers=HA).status_code == 403, "Benutzer darf die swisstopo-Karte nicht entfernen")
    # published (owner 21.12.2026: published, but free of charge): everything stays visible
    U = ns["UI_GEMEINSAM"]; keep = U.get("projekt_veroeffentlicht")
    U["projekt_veroeffentlicht"] = True; ns["KS_RT"]["ok_t"] = 0
    st2 = ns["kq_state"]()
    ok(st2["sw"] and set(st2["sw_layers"]) == {"swt", "swr"} and c.get(f"/karte/s/{lay['key']}/swt/{z}/{x}/{y}.mvt", headers=H).status_code == 200
       and ns["ks_download"]()[0] is True and '"sw": true' in ns["kq_head"]() and ("Setup", "map_swisstopo", ns["_KQ_SW_LABEL"]) in ns["TOGGLES"],
       "veröffentlicht (projekt_veroeffentlicht): Wahl, Einstellung, Kacheln, Laden bleiben sichtbar")
    U["projekt_veroeffentlicht"] = keep
    ns["KS_RT"]["ok_t"] = 0
    j = c.post("/api/karte", json={"action": "sw_delete"}, headers=H).get_json()
    ok(j.get("ok") and not j.get("sw") and not os.path.isdir(ns["ks_dir"]()) and j.get("on"), "swisstopo-Karte entfernt, Offline-Karte bleibt")
    ok(ns["ks_download"](wait=True)[0] and ns["ks_on"](), "nochmals geladen")
    ok(c.post("/api/karte", json={"action": "delete"}, headers=H).get_json().get("ok") and not os.path.isdir(ns["ks_dir"]()) and not ns["ks_on"](),
       "Offline-Karte entfernen nimmt die swisstopo-Karte mit")
    shutil.rmtree(home, ignore_errors=True)


def gepatcht(datei, tmp, kq_pins, sw_pins, url):
    d2 = KT.gepatcht(datei, tmp, kq_pins, url)
    src = open(d2, encoding="utf-8").read()
    for r, f in sw_pins.items():
        neu = '"%s": {"name": "%s", "size": %d, "sha256": "%s", "unpacked": %d}' % (r, f["name"], f["size"], f["sha256"], f["unpacked"])
        src, n = re.subn(r'"%s": \{"name": "[^"]*", "size": \d+, "sha256": "[0-9a-f]*", "unpacked": \d+\}' % r, neu, src)
        assert n == 1, r
    open(d2, "w", encoding="utf-8").write(src)
    return d2


def teil_b(datei, kq_rel, kq_pins, sw_aus, sw_pins, bilder, echt=False):
    from playwright.sync_api import sync_playwright
    from piper_test import Srv
    print("B) im Browser" + (" (echte swisstopo-Dateien)" if echt else ""), flush=True)
    tmp = tempfile.mkdtemp(prefix="mw_sw_b_")
    srv = Srv()
    for f in kq_pins.values():
        srv.files["/" + f["tag"] + "/" + f["name"]] = open(os.path.join(kq_rel, f["name"]), "rb").read()
    if not echt:
        for f in sw_pins.values():
            srv.files["/" + f["tag"] + "/" + f["name"]] = open(os.path.join(sw_aus, f["name"]), "rb").read()
    d2 = gepatcht(datei, tmp, kq_pins, sw_pins, srv.url)
    with socket.socket() as sk:
        sk.bind(("127.0.0.1", 0)); port = sk.getsockname()[1]
    PW = "Swiss-" + os.urandom(4).hex()
    p, cfg = KT.starte(d2, tmp, port, PW)
    base = f"http://127.0.0.1:{port}"
    op = urllib.request.build_opener(urllib.request.ProxyHandler({}))

    def req(path, data=None):
        hd = {"Authorization": "Basic " + base64.b64encode(f"admin:{PW}".encode()).decode(), "Content-Type": "application/json", "Origin": base}
        rq = urllib.request.Request(base + path, data=json.dumps(data).encode() if data is not None else None, headers=hd)
        try:
            with op.open(rq, timeout=60) as x:
                return x.status, json.loads(x.read() or b"{}")
        except urllib.error.HTTPError as e:
            return e.code, {}

    def warte(key, limit=240):
        for _i in range(limit * 2):
            s_ = req("/api/karte")[1]
            if s_.get(key):
                return s_
            time.sleep(0.5)
        return req("/api/karte")[1]
    try:
        for _i in range(240):
            if p.poll() is not None:
                sys.exit("MoveEye beendet:\n" + open(os.path.join(tmp, "log.txt")).read()[-3000:])
            try:
                if req("/api/karte")[0] == 200:
                    break
            except Exception:
                pass
            time.sleep(1)
        req("/api/karte", {"action": "install"})
        ok(warte("on").get("on"), "Offline-Karte (Testdateien) über HTTP geladen")
        if echt:                                             # the real swisstopo files: put in place like after a download
            kd = os.path.join(cfg, "karte_swisstopo"); os.makedirs(os.path.join(kd, "web"))
            with zipfile.ZipFile(os.path.join(sw_aus, sw_pins["swweb"]["name"])) as zz:
                zz.extractall(os.path.join(kd, "web"))
            for r, n in (("swbase", "base.pmtiles"), ("swrelief", "relief.pmtiles")):
                os.symlink(os.path.abspath(os.path.join(sw_aus, sw_pins[r]["name"])), os.path.join(kd, n))
            json.dump({"tag": SW.TAG, "sha256": {r: f["sha256"] for r, f in sw_pins.items()}}, open(os.path.join(kd, "swisstopo.ok"), "w"))
            time.sleep(2.5)
        os.makedirs(bilder, exist_ok=True)
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=KT.ARGS)
            aussen = []

            def kontext(mob, wahl=None, vp=None):
                vp = vp or ({"width": 390, "height": 844} if mob else {"width": 1366, "height": 900})
                ctx = br.new_context(viewport=vp, is_mobile=mob, has_touch=mob, device_scale_factor=2 if mob else 1,
                                     http_credentials={"username": "admin", "password": PW}, locale="de-CH")
                ctx.add_init_script("try{localStorage.setItem('mw-lang','de');localStorage.setItem('mw-theme','dark');"
                                    + ("localStorage.setItem('mw-kq-style','%s');" % wahl if wahl else "")
                                    + "localStorage.setItem('mw-tours-seen','[\"live\",\"more\",\"guest\",\"settings\",\"rec\",\"history\",\"sim\",\"protect\",\"zones\",\"cams\",\"place\",\"tools\"]')}catch(e){}")
                ctx.route("**/*", lambda r: r.continue_() if r.request.url.startswith(base) or r.request.url.startswith(("data:", "blob:"))
                          else (aussen.append(r.request.url[:120]), r.abort()))
                return ctx
            if not echt:                                    # Settings -> location: the box, loading through the page
                ctx = kontext(True); pg = ctx.new_page(); errs = []
                pg.on("pageerror", lambda e: errs.append(str(e)[:200]))
                pg.goto(base + "/settings"); pg.wait_for_function("() => typeof ksInstallBox === 'function'", timeout=30000)
                pg.evaluate("() => { const h = document.createElement('div'); h.id = 'ks-test'; h.style.cssText = 'padding:10px'; h.appendChild(ksInstallBox()); document.body.prepend(h); h.scrollIntoView(); }")
                pg.wait_for_selector("#ks-test .ks-install", timeout=20000)
                t = pg.inner_text("#ks-test .ks-install")
                ok("swisstopo-Karte laden" in t and "MB" in t, f"Einstellungen → Standort: Kasten «{t}»")
                pg.locator("#ks-test").screenshot(path=os.path.join(bilder, "swisstopo_kasten_laden.png"))
                pg.once("dialog", lambda d: d.accept())
                pg.tap("#ks-test .ks-install")
                ok(warte("sw").get("sw"), "über die Seite geladen und eingeschaltet")
                ok(not errs, "keine JS-Fehler (Kasten)" + (": " + " | ".join(errs[:3]) if errs else ""))
                ctx.close()
            else:
                ok(req("/api/karte")[1].get("sw"), "echte swisstopo-Dateien eingeschaltet")
            n0 = len(aussen)
            ort = (SEON[0], SEON[1], 14) if not echt else (46.9480, 7.4474, 14)     # echt: Bern
            for name, mob, vp in (("iphone", True, None), ("ipad", True, {"width": 820, "height": 1180})):
                ctx = kontext(mob, "swt", vp); pg = ctx.new_page(); errs = []; kach = []
                pg.on("pageerror", lambda e: errs.append(str(e)[:200]))
                pg.on("response", lambda r: kach.append(r.status) if "/karte/s/" in r.url else None)
                pg.goto(base + f"/karte?lat={ort[0]}&lon={ort[1]}&z={ort[2]}")
                pg.wait_for_function("() => window.KQMAP && KQMAP.loaded() && KQMAP.areTilesLoaded()", timeout=60000)
                pg.wait_for_timeout(1200)
                ok(pg.evaluate("() => KQ.isSwt() && KQMAP.getStyle().sources.swisstopo && KQMAP.getStyle().sources.swisstopo.tiles[0].includes('/karte/s/')"),
                   f"{name}: /karte zeigt die swisstopo-Karte")
                ok(kach and all(s in (200, 204) for s in kach), f"{name}: {len(kach)} swisstopo-Kacheln ({sorted(set(kach))})")
                pg.locator("#kbm-b").tap(); sw = pg.locator("#kbm-maps button").all_inner_texts()
                ok(sw == ["Standard", "Topo", "Höhe", "swisstopo"], f"{name}: Kacheln im Ebenen-Knopf {sw}")
                ok(pg.locator("#kbm-maps [aria-pressed=true]").inner_text() == "swisstopo", f"{name}: «swisstopo» gewählt")
                at = pg.inner_text("#kq-at")
                ok("© swisstopo" in at and pg.locator("#kq-at").is_visible(), f"{name}: Quellenangabe «{at}»")
                ok(pg.locator("#ks-lic").is_visible(), f"{name}: Link zu den Lizenzen der swisstopo-Karte")
                ok(pg.locator(".kq-back").is_visible(), f"{name}: «‹ Mehr» sichtbar (Schliessen)")
                pg.screenshot(path=os.path.join(bilder, f"swisstopo_karte_{name}.png"))
                pg.locator("#kbm-maps [data-v=std]").tap(); pg.wait_for_timeout(1500)
                ok(not pg.evaluate("() => KQ.isSwt()") and "OpenStreetMap" in pg.inner_text("#kq-at") and "protomaps" in pg.evaluate("() => Object.keys(KQMAP.getStyle().sources).join(',')"),
                   f"{name}: zurück auf Standard (Quellenangabe OpenStreetMap)")
                pg.locator("#kbm-maps [data-v=swt]").tap(); pg.wait_for_timeout(1500)
                ok(pg.evaluate("() => KQ.isSwt() && !!KQMAP.getStyle().sources.swisstopo"), f"{name}: wieder swisstopo")
                ok(not errs, f"{name}: keine JS-Fehler" + (": " + " | ".join(errs[:3]) if errs else ""))
                ctx.close()
            # the setting «map_swisstopo» = default for a browser without its own choice
            req("/api/set", {"key": "map_swisstopo", "value": True})
            ctx = kontext(True); pg = ctx.new_page()
            pg.goto(base + f"/karte?lat={ort[0]}&lon={ort[1]}&z=13")
            pg.wait_for_function("() => window.KQMAP && KQMAP.loaded()", timeout=60000)
            ok(pg.evaluate("() => KQ.def === 'swt' && KQ.isSwt()"), "Einstellung «swisstopo-Karte»: Vorgabe ohne eigene Wahl")
            ctx.close()
            req("/api/set", {"key": "map_swisstopo", "value": False})
            ok(len(aussen) == n0 == 0, "keine Anfrage nach aussen" + (": " + ", ".join(sorted(set(aussen))[:5]) if aussen else ""))
            br.close()
    finally:
        p.terminate()
        try:
            p.wait(20)
        except Exception:
            p.kill()
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei", default="")
    ap.add_argument("--web", default="", help="karte-web-N.zip (sonst aus dem Cache / gebaut)")
    ap.add_argument("--echt", default="", help="Ausgabe von swisstopo.py (die drei Dateien + pins.txt)")
    ap.add_argument("--bilder", default="")
    ap.add_argument("--ohne-browser", action="store_true")
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or KT.neueste_datei())
    bilder = a.bilder or tempfile.mkdtemp(prefix="swisstopo_bilder_")
    print(f"swisstopo-Karte · {os.path.basename(datei)}", flush=True)
    tmp = tempfile.mkdtemp(prefix="mw_sw_")
    try:
        teil_stil()
        _P, kq_rel, kq_pins, _t = KT.dateien_bauen(tmp, a.web)
        if a.echt:
            sw_aus, sw_pins = a.echt, lesen_pins(os.path.join(a.echt, "pins.txt"))
            with zipfile.ZipFile(os.path.join(sw_aus, sw_pins["swweb"]["name"])) as z:
                sty = json.loads(z.read("style.json")); man = json.loads(z.read("karte.json"))
            ok(man.get("tag") == SW.TAG and "swisstopo" in sty["sources"] and "Frutiger" not in json.dumps(sty), f"echtes Paket: {len(sty['layers'])} Ebenen, Schriften {man.get('schriften')}")
        else:
            sw_aus, sw_pins = paket_bauen(tmp)
            teil_a(datei, kq_rel, kq_pins, sw_aus, sw_pins)
        print("  swisstopo-Dateien: " + ", ".join(f"{f['name']} {f['size'] / 1e6:.1f} MB" for f in sw_pins.values()), flush=True)
        if not a.ohne_browser:
            teil_b(datei, kq_rel, kq_pins, sw_aus, sw_pins, bilder, echt=bool(a.echt))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("Bilder:", bilder)
    for f in FEHLER:
        print("FEHLER:", f)
    print("swisstopo-Karte-Test:", "OK" if not FEHLER else f"{len(FEHLER)} Fehler")
    sys.exit(1 if FEHLER else 0)


if __name__ == "__main__":
    main()
