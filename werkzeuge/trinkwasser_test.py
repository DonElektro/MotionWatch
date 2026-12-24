#!/usr/bin/env python3
"""MoveEye: Test der OSM-Pakete «💧 Trinkwasser» und «🏕 Draussen» (Teil 639zzzzzwt, werkzeuge/osm_pakete/paket.py).

  python3 werkzeuge/trinkwasser_test.py [--roh ROH] [--web karte-web-2.zip] [--bilder ORDNER] [--ohne-browser] [--datei X.py]

Ohne --roh: ein kleiner Test-Auszug (OSM-XML, erfunden, im Gebiet der Testkacheln von karten_test) - kein Netz zu OSM.
Mit --roh: die Ausgabe von `paket.py --holen` (echte Daten, strenge Prüfung mit Mindestzahlen; nur Teil A).

0) Bau: Klassen (Trinkwasser j / n / u nach den Regeln des Besitzers, Draussen fünf Gruppen mit Bank nur mit Aussicht,
   Restaurant nur mit Bergbezug, Laden nur im Dorf, Bus-Haltestelle einmal je Name), Flächen als Mittelpunkt, ausserhalb
   des Gebiets weg, --pruefen, gleiche Eingabe = gleiche Bytes, Pins, Lizenztext (ODbL, «abkochen»).
A) im Prozess: Laden nur Admin, veränderte Datei abgelehnt, installiert, Dateien nur über die Liste, «Nächstes
   Trinkwasser» / «Nächste Übernachtung» = Nachrechnung über alle Punkte (Distanz, Richtung), 5 Sprachen, falsche Eingaben.
B) im Browser (MoveEye als eigener Prozess, 390 px DPR 2 und PC): Karte (Testdateien), beide Pakete über den Knopf laden,
   Ebenen mit Symbolen und Clustern, Gruppe aus, Antippen = Info, «Nächstes Trinkwasser» vom Standort von MoveEye und vom
   angetippten Punkt mit Linie, «Nächste Übernachtung», Datenstand, Hinweis, keine JS-Fehler, keine Anfrage nach aussen,
   nichts ragt seitlich hinaus. Bildschirmfotos in --bilder.
"""
import argparse
import base64
import glob
import hashlib
import json
import math
import os
import re
import shutil
import socket
import sys
import tempfile
import time
import urllib.request
import zipfile

HIER = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HIER)
sys.path.insert(0, HIER)
sys.path.insert(0, os.path.join(HIER, "osm_pakete"))
import paket as OPK                                     # noqa: E402  (werkzeuge/osm_pakete/paket.py)
sys.path.remove(os.path.join(HIER, "osm_pakete"))
del sys.modules["paket"]
FEHLER = []
ORT = (47.3655, 8.2100)                                 # the location of MoveEye in the test (inside the test tiles)
DATUM = "2026-11-28"


def ok(c, what):
    print(("  ✓ " if c else "  ✗ ") + what, flush=True)
    if not c:
        FEHLER.append(what)
    return c


def neueste_datei():
    c = sorted(glob.glob(os.path.join(ROOT, "webcam_bewegung_*.py")), key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])
    return c[-1]


# ---- the test extract (made up) -------------------------------------------------------------------------------------------------
# id, lat, lon, tags, expected (package, group, kind) or None
PUNKTE = [
    (1, 47.3600, 8.2000, {"amenity": "drinking_water", "name": "Dorfbrunnen Test", "seasonal": "summer", "access": "yes", "note": "Hahn links"}, ("trinkwasser", "j", "dw")),
    (2, 47.3620, 8.2050, {"amenity": "fountain", "drinking_water": "yes", "name": "Schulhausbrunnen"}, ("trinkwasser", "j", "fountain")),
    (3, 47.3580, 8.1960, {"amenity": "fountain", "drinking_water": "no", "name": "Zierbrunnen"}, ("trinkwasser", "n", "fountain")),
    (4, 47.3640, 8.1990, {"amenity": "fountain"}, ("trinkwasser", "u", "fountain")),
    (5, 47.3700, 8.2200, {"natural": "spring", "name": "Waldquelle"}, ("trinkwasser", "u", "spring")),
    (6, 47.3710, 8.2250, {"natural": "spring", "drinking_water": "treated"}, ("trinkwasser", "j", "spring")),
    (7, 47.3560, 8.2150, {"man_made": "water_tap"}, ("trinkwasser", "u", "tap")),
    (8, 47.3570, 8.2160, {"man_made": "water_tap", "not:drinking_water": "yes"}, ("trinkwasser", "n", "tap")),
    (9, 47.3500, 8.1900, {"man_made": "water_well", "drinking_water": "yes"}, ("trinkwasser", "j", "well")),
    (10, 47.3520, 8.1920, {"natural": "spring", "drinking_water": "conditional"}, ("trinkwasser", "u", "spring")),
    (11, 47.3610, 8.2010, {"tourism": "information"}, None),
    (12, 48.5000, 8.2000, {"amenity": "drinking_water", "name": "Ausserhalb"}, None),
    (13, 47.3530, 8.2300, {"man_made": "drinking_fountain", "drinking_water": "no"}, ("trinkwasser", "n", "df")),
    (20, 47.3800, 8.2300, {"tourism": "alpine_hut", "name": "Testhütte SAC", "ele": "2450", "operator": "SAC", "staffed": "yes", "winter_room": "yes"}, ("draussen", "schlafen", "hut")),
    (21, 47.3820, 8.2400, {"tourism": "wilderness_hut", "name": "Biwak Testgrat"}, ("draussen", "schlafen", "biwak")),
    (22, 47.3590, 8.2200, {"amenity": "shelter", "shelter_type": "basic_hut", "name": "Unterstand Wald"}, ("draussen", "schlafen", "shelter")),
    (23, 47.3600, 8.2105, {"amenity": "shelter", "shelter_type": "public_transport"}, None),
    (24, 47.3450, 8.1800, {"tourism": "camp_site", "name": "Camping Test"}, ("draussen", "schlafen", "camp")),
    (25, 47.3630, 8.2080, {"leisure": "firepit"}, ("draussen", "rast", "fire")),
    (26, 47.3660, 8.2020, {"amenity": "bench"}, None),
    (27, 47.3681, 8.2121, {"amenity": "bench"}, ("draussen", "rast", "bench")),
    (28, 47.3683, 8.2123, {"tourism": "viewpoint", "name": "Aussicht Test"}, ("draussen", "unterwegs", "view")),
    (29, 47.3505, 8.1905, {"amenity": "restaurant", "name": "Gasthof Dorf"}, None),
    (30, 47.3750, 8.2350, {"amenity": "restaurant", "name": "Bergrestaurant Testalp", "ele": "1500"}, ("draussen", "versorgung", "rest")),
    (31, 47.3510, 8.1910, {"shop": "supermarket", "name": "Dorfladen"}, ("draussen", "versorgung", "shop")),
    (32, 47.4010, 8.2510, {"shop": "supermarket", "name": "Stadtmarkt"}, None),
    (33, 47.3540, 8.1950, {"highway": "bus_stop", "name": "Testdorf Post"}, ("draussen", "versorgung", "bus")),
    (34, 47.3542, 8.1953, {"highway": "bus_stop", "name": "Testdorf Post"}, None),
    (35, 47.3548, 8.1960, {"highway": "bus_stop"}, None),
    (36, 47.3515, 8.1930, {"emergency": "defibrillator"}, ("draussen", "sicherheit", "aed")),
    (37, 47.3900, 8.2000, {"aeroway": "helipad", "emergency": "yes"}, ("draussen", "sicherheit", "heli")),
    (38, 47.3910, 8.2010, {"aeroway": "helipad"}, None),
    (39, 47.3850, 8.2450, {"natural": "peak", "name": "Testhorn", "ele": "2100"}, ("draussen", "unterwegs", "peak")),
    (42, 47.3860, 8.2460, {"natural": "peak", "ele": "2000"}, None),
    (43, 47.3870, 8.2200, {"mountain_pass": "yes", "name": "Testpass", "highway": "unclassified"}, ("draussen", "unterwegs", "pass")),
    (44, 47.3720, 8.1950, {"natural": "cave_entrance"}, ("draussen", "unterwegs", "cave")),
    (45, 47.3525, 8.1940, {"amenity": "vending_machine", "vending": "milk;eggs"}, ("draussen", "versorgung", "vend")),
    (46, 47.3480, 8.1850, {"shop": "farm", "name": "Hof Test"}, ("draussen", "versorgung", "farm")),
    (40, 47.3500, 8.1900, {"place": "village", "name": "Testdorf"}, None),
    (41, 47.4000, 8.2500, {"place": "town", "name": "Teststadt"}, None),
]
# ways: a drinking water place as an area (-> j at its middle) and a shooting range (-> sicherheit / range)
WEGE = [(101, [(47.3640, 8.2105), (47.3640, 8.2115), (47.3650, 8.2115), (47.3650, 8.2105)], {"amenity": "drinking_water", "name": "Brunnenplatz"},
         ("trinkwasser", "j", "dw")),
        (102, [(47.3400, 8.2400), (47.3400, 8.2500), (47.3450, 8.2500), (47.3450, 8.2400)], {"landuse": "military", "military": "range", "name": "Schiessplatz Test"},
         ("draussen", "sicherheit", "range"))]


def auszug(roh):
    os.makedirs(roh, exist_ok=True)
    from xml.sax.saxutils import quoteattr as q
    L = ['<?xml version="1.0" encoding="UTF-8"?>', '<osm version="0.6" generator="trinkwasser_test">']
    for i, la, lo, t, _e in PUNKTE:
        L.append('<node id="%d" lat="%.7f" lon="%.7f">' % (i, la, lo) + "".join("<tag k=%s v=%s/>" % (q(k), q(v)) for k, v in t.items()) + "</node>")
    nid = 1000
    for wid, pts, t, _e in WEGE:
        refs = []
        for la, lo in pts:
            nid += 1
            L.append('<node id="%d" lat="%.7f" lon="%.7f"/>' % (nid, la, lo)); refs.append(nid)
        L.append('<way id="%d">' % wid + "".join('<nd ref="%d"/>' % r for r in refs + [refs[0]]) + "".join("<tag k=%s v=%s/>" % (q(k), q(v)) for k, v in t.items()) + "</way>")
    L.append("</osm>")
    open(os.path.join(roh, "test.osm"), "w", encoding="utf-8").write("\n".join(L))
    json.dump({"datum": DATUM, "quelle": "Test-Auszug (erfunden)", "dateien": ["test.osm"]}, open(os.path.join(roh, "holen.json"), "w", encoding="utf-8"))
    return roh


def erwartet():
    E = {}
    for i, la, lo, t, e in PUNKTE:
        if e:
            E["n%d" % i] = e
    for wid, pts, t, e in WEGE:
        E["w%d" % wid] = e
    return E


def paket_bauen(roh, aus, echt):
    print("0) Bau", flush=True)
    zps = OPK.bauen(roh, aus)
    OPK.pins(aus)
    err = OPK.pruefen(aus, strikt=echt)
    ok(not err, "paket.py --pruefen%s: %s" % (" (streng)" if echt else " (locker)", "OK" if not err else "; ".join(err[:4])))
    out = {}
    for pk, zp in zps.items():
        data = open(zp, "rb").read()
        zp2 = OPK.bauen(roh, aus + "_2", pk)[pk]
        ok(open(zp2, "rb").read() == data, "%s: gleiche Eingabe = gleiche Bytes" % pk)
        with zipfile.ZipFile(zp) as z:
            unp = sum(i.file_size for i in z.infolist())
            G = {g: json.loads(z.read("punkte/%s.json" % g))["features"] for g in OPK.PAKETE[pk]["gruppen"]}
            lic = z.read("LIZENZEN.txt").decode()
            head = json.loads(z.read(pk + ".json"))
        out[pk] = (data, unp, G)
        ok(len(data) < OPK.MAX_ZIP and "© OpenStreetMap-Mitwirkende" in lic and "ODbL" in lic and head["datum"] == (head["datum"] if echt else DATUM),
           "%s: %d Bytes (entpackt %d), Lizenz ODbL + Quellenangabe, Datenstand %s" % (pk, len(data), unp, head["datum"]))
        pin = open(os.path.join(aus, "pins_osm.txt")).read()
        ok("PIN %s tag=%s name=%s size=%d sha256=%s unpacked=%d" % (pk, OPK.PAKETE[pk]["tag"], OPK.zip_name(pk), len(data), hashlib.sha256(data).hexdigest(), unp) in pin,
           "%s: Pins (Grösse + sha256)" % pk)
    if not echt:
        E = erwartet()
        got = {}
        for pk, (_d, _u, G) in out.items():
            for g, F in G.items():
                for f in F:
                    p = f["properties"]
                    got[p["i"]] = (pk, g, p["t"] if pk == "trinkwasser" else p["k"])
        falsch = sorted(set(E.items()) ^ set(got.items()))
        ok(not falsch, "Klassen und Arten wie erwartet (%d Punkte)%s" % (len(got), "" if not falsch else ": " + str(falsch[:6])))
        tw = {f["properties"]["i"]: f["properties"] for g in out["trinkwasser"][2].values() for f in g}
        ok(tw["n1"].get("s") == "summer" and tw["n1"].get("a") == "yes" and tw["n1"].get("b") == "Hahn links" and tw["n1"].get("n") == "Dorfbrunnen Test",
           "Felder: Name, Saisonal, Zugang, Bemerkung")
        ok(sorted(len(out["trinkwasser"][2][g]) for g in "jnu") == sorted([5, 3, 4]) and len(out["trinkwasser"][2]["j"]) == 5, "Trinkwasser: j 5 · n 3 · u 4")
        w = next(f for f in out["trinkwasser"][2]["j"] if f["properties"]["i"] == "w101")
        ok(w["geometry"]["coordinates"] == [8.211, 47.3645], "Fläche als Mittelpunkt (w101 -> 47.3645, 8.2110)")
        dr = {f["properties"]["i"]: f["properties"] for g in out["draussen"][2].values() for f in g}
        ok(dr["n20"].get("e") == 2450 and dr["n20"].get("o") == "SAC" and dr["n20"].get("w") == "yes" and dr["n20"].get("wr") == "yes", "Hütte: Höhe, Betreiber SAC, bewartet, Winterraum")
        ok("n26" not in dr and "n27" in dr and "n29" not in dr and "n30" in dr and "n32" not in dr and "n31" in dr and "n34" not in dr,
           "sparsam: Bank nur mit Aussicht, Restaurant nur mit Bergbezug, Laden nur im Dorf, Haltestelle einmal je Name")
    return out


def lade(datei, home):
    os.environ["MOTIONWATCH_HOME"] = home
    ns = {"__name__": "mw_osm_test", "__file__": os.path.abspath(datei)}
    exec(compile(open(datei, encoding="utf-8").read(), datei, "exec"), ns)
    ns["DATA_DIR"] = home
    return ns


def brute(G, groups, lat, lon):
    """reference: the nearest point over all points, plain haversine (not the code of MoveEye)"""
    best = None
    for g in groups:
        for f in G[g]:
            lo, la = f["geometry"]["coordinates"]
            p1, p2 = math.radians(lat), math.radians(la)
            h = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(math.radians(lo - lon) / 2) ** 2
            d = 2 * 6371000.0 * math.asin(math.sqrt(h))
            if best is None or d < best[0]:
                best = (d, f)
    return best


def kompass(lat, lon, la, lo):
    y = math.sin(math.radians(lo - lon)) * math.cos(math.radians(la))
    x = math.cos(math.radians(lat)) * math.sin(math.radians(la)) - math.sin(math.radians(lat)) * math.cos(math.radians(la)) * math.cos(math.radians(lo - lon))
    return (math.degrees(math.atan2(y, x)) + 360) % 360


# ---- A) in the process ------------------------------------------------------------------------------------------------------------
def teil_a(datei, pk_data, echt):
    from piper_test import Srv
    print("A) im Prozess", flush=True)
    home = tempfile.mkdtemp(prefix="mw_op_a_")
    ns = lade(datei, home)
    ns["log_event"] = lambda *x, **k: None
    CFG = ns["CFG"]
    ok("osm_pakete_selftest" in ns and bool(ns["osm_pakete_selftest"]()), "Selbsttest 639zzzzzwt")
    ok(not ns["op_installed"]("trinkwasser") and not ns["op_installed"]("draussen"), "ohne Paket: nicht installiert")
    srv = Srv()
    for pk, (data, unp, _G) in pk_data.items():
        srv.files["/" + ns["OP_TAGS"][pk] + "/" + ns["OP_FILES"][pk]["name"]] = data
        ns["OP_FILES"][pk].update(size=len(data), sha256=hashlib.sha256(data).hexdigest(), unpacked=unp, datum=DATUM)
        ns["OP_RT"]["ok_t"][pk] = 0
    ns["OP_BASE"]["url"] = srv.url
    CFG.update(https_extra=False, lang="de", tausch_free_gb=0.02, tausch_on=True, sim_on=False)
    ns["kq_free"] = lambda: 10 ** 12
    PW = "Admin-Wasser-123"
    assert ns["web_pw_set"](PW)[0]
    for nm, pw, role in (("Anna", "anna-pass-1", "family"), ("Kim", "kim-pass-12", "kid")):
        okk, err = ns["users_action"]({"action": "add", "name": nm, "password": pw, "role": role}); assert okk, err
    ws = ns["WebStream"](None); ws._serve = lambda app, ctx: None; ws.start()
    c = ws.app.test_client(use_cookies=False)
    hd = lambda u, p: {"Authorization": "Basic " + base64.b64encode(f"{u}:{p}".encode()).decode()}
    H, HA, HK = hd("admin", PW), hd("Anna", "anna-pass-1"), hd("Kim", "kim-pass-12")
    jget = lambda u, h=H: (lambda r: (r.status_code, r.get_json(silent=True) or {}))(c.get(u, headers=h))
    jpost = lambda u, d, h=H: (lambda r: (r.status_code, r.get_json(silent=True) or {}))(c.post(u, json=d, headers=h))
    ok(jpost("/api/karte/osm", {"pk": "trinkwasser", "action": "install"}, HA)[0] == 403 and jpost("/api/karte/osm", {"pk": "draussen", "action": "install"}, HK)[0] == 403,
       "laden: nur der Admin (Familie / Kind 403)")
    ok(jpost("/api/karte/osm", {"pk": "x", "action": "install"})[0] == 400, "unbekanntes Paket: 400")
    tw = "/" + ns["OP_TAGS"]["trinkwasser"] + "/" + ns["OP_FILES"]["trinkwasser"]["name"]
    srv.tamper.add(tw)
    okk, err = ns["op_download"]("trinkwasser", wait=True)
    ok(not okk and "checksum" in err.lower() and not os.path.isdir(ns["op_dir"]("trinkwasser")), f"veränderte Datei abgelehnt, kein halber Ordner ({err[:60]})")
    srv.tamper.clear()
    for pk in pk_data:
        code, st = jpost("/api/karte/osm", {"pk": pk, "action": "install"})
        for _i in range(200):
            if not ns["OP_DL"][pk]["running"]:
                break
            time.sleep(0.1)
        ns["OP_RT"]["ok_t"][pk] = 0
        ok(code == 200 and ns["op_installed"](pk) and not os.path.exists(os.path.join(ns["op_dl_dir"](), ns["OP_FILES"][pk]["name"])),
           "%s über /api/karte/osm geladen, geprüft, ausgepackt (%s %s)" % (pk, code, ns["OP_DL"][pk]["msg"]))
    code, st = jget("/api/karte/osm", HK)
    ok(code == 200 and st["pakete"]["trinkwasser"]["on"] and not st["admin"] and st["pakete"]["trinkwasser"]["meta"]["datum"] == (st["pakete"]["trinkwasser"]["meta"]["datum"] if echt else DATUM),
       "Zustand für alle Angemeldeten, Datenstand im Paket")
    key = ns["op_key"]("trinkwasser")
    f = lambda p, h=HK, gz=False: c.get("/karte/osm/trinkwasser/" + key + "/" + p, headers=dict(h, **({"Accept-Encoding": "gzip"} if gz else {})))
    r = f("punkte/j.json", gz=True)
    ok(r.status_code == 200 and r.headers.get("Content-Encoding") == "gzip" and f("punkte/u.json").status_code == 200 and f("LIZENZEN.txt").status_code == 200,
       "Punkte-Dateien über die Liste (gepackt)")
    ok(all(f(p).status_code == 404 for p in ("trinkwasser.ok", "trinkwasser.json", "../trinkwasser.ok", "punkte/../trinkwasser.ok", "punkte/schlafen.json", "punkte/x.json"))
       and c.get("/karte/osm/trinkwasser/000000000000/punkte/j.json", headers=HK).status_code == 404, "Marke, Kopf, ../, fremde Gruppe, falscher Schlüssel: 404")
    # ---- nearest = the reference over all points
    import random
    rnd = random.Random(7)
    G_tw, G_dr = pk_data["trinkwasser"][2], pk_data["draussen"][2]
    probe = [ORT, (47.3500, 8.1900), (47.3900, 8.2500)] + [(46.0 + rnd.random() * 1.7, 6.2 + rnd.random() * 4.0) for _ in range(6 if not echt else 12)]
    fehl = []
    for la, lo in probe:
        for pk, nid, G, gs in (("trinkwasser", "water", G_tw, ["j"]), ("draussen", "sleep", G_dr, ["schlafen"])):
            code, j = jget("/api/karte/osm/%s/naechstes?f=%s&lat=%s&lon=%s&lang=de" % (pk, nid, la, lo), HK)
            d, fb = brute(G, gs, la, lo)
            deg = kompass(la, lo, fb["geometry"]["coordinates"][1], fb["geometry"]["coordinates"][0])
            if not (code == 200 and j.get("found") and abs(j["m"] - d) < 0.5 + d * 1e-6 and j["p"]["i"] == fb["properties"]["i"] and abs(((j["deg"] - deg + 180) % 360) - 180) <= 0.6):
                fehl.append((pk, la, lo, j.get("m"), round(d, 1), j.get("p", {}).get("i"), fb["properties"]["i"], j.get("deg"), round(deg)))
    ok(not fehl, "Nächstes Trinkwasser / Nächste Übernachtung = Nachrechnung über alle Punkte (%d Orte)%s" % (len(probe), "" if not fehl else ": " + str(fehl[:3])))
    if not echt:
        j = jget("/api/karte/osm/trinkwasser/naechstes?f=water&lat=%s&lon=%s&lang=de" % ORT, HK)[1]
        ok(j["p"]["i"] == "w101" and 125 < j["m"] < 145 and j["dir"] == "SO" and j["kind"] == "Trinkwasserstelle",
           "vom Standort aus: «Brunnenplatz» %.0f m Richtung %s (%s°), %s" % (j.get("m", 0), j.get("dir"), j.get("deg"), j.get("kind")))
        j = jget("/api/karte/osm/draussen/naechstes?f=sleep&lat=%s&lon=%s&lang=de" % ORT, HK)[1]
        ok(j["p"]["i"] == "n22" and j["p"]["k"] == "shelter" and j["kind"] == "Unterstand", "Nächste Übernachtung: «Unterstand Wald» %.0f m %s" % (j.get("m", 0), j.get("dir")))
        dirs = {L_: jget("/api/karte/osm/trinkwasser/naechstes?f=water&lat=%s&lon=%s&lang=%s" % (ORT[0], ORT[1], L_), HK)[1] for L_ in ("fr", "it", "rm", "en")}
        ok(dirs["fr"]["dir"] == "SE" and dirs["it"]["dir"] == "SE" and dirs["rm"]["dir"] == "SO" and dirs["en"]["dir"] == "SE" and dirs["fr"]["kind"] == "Point d’eau potable"
           and dirs["en"]["kind"] == "Drinking water point", "Richtung und Art in fr / it / rm / en")
    ok(jget("/api/karte/osm/trinkwasser/naechstes?f=water&lat=x&lon=1", HK)[0] == 400 and jget("/api/karte/osm/trinkwasser/naechstes?f=zzz&lat=47&lon=8", HK)[0] == 400
       and jget("/api/karte/osm/nix/naechstes?f=water&lat=47&lon=8", HK)[0] == 404, "falsche Eingaben: 400 / 404, kein Fehler 500")
    pg = c.get("/karte", headers=HA).get_data(as_text=True)
    ok(pg.count("window.OP = ") == 1 and pg.count('id="op-boxes"') == 1 and "OP.hit(e)" in pg, "/karte: Skript, Felder, Haken bei Wildcamp")
    code, st = jpost("/api/karte/osm", {"pk": "draussen", "action": "delete"})
    ns["OP_RT"]["ok_t"]["draussen"] = 0
    ok(code == 200 and not ns["op_installed"]("draussen") and not os.path.isdir(ns["op_dir"]("draussen")) and ns["op_installed"]("trinkwasser"), "entfernen: nur dieses Paket weg")
    srv.httpd.shutdown()
    shutil.rmtree(home, ignore_errors=True)


# ---- B) in the browser --------------------------------------------------------------------------------------------------------------
def gepatcht(datei, tmp, pk_data, kqpins, url):
    import karten_test as KA
    d1 = KA.gepatcht(datei, tmp, kqpins, url)
    src = open(d1, encoding="utf-8").read()
    for pk, (data, unp, _G) in pk_data.items():
        neu = '"%s": {"name": "%s", "size": %d, "sha256": "%s", "unpacked": %d, "datum": "%s"},' % (pk, OPK.zip_name(pk), len(data), hashlib.sha256(data).hexdigest(), unp, DATUM)
        src, n = re.subn(r'"%s": \{"name": "%s", "size": \d+, "sha256": "[0-9a-f]*", "unpacked": \d+, "datum": "[^"]*"\},' % (pk, re.escape(OPK.zip_name(pk))), neu, src, count=1)
        assert n == 1, pk
    alt = 'OP_BASE = {"url": "https://github.com/DonElektro/MotionWatch/releases/download/"}'
    assert src.count(alt) == 1
    src = src.replace(alt, "OP_BASE = {\"url\": %s}" % json.dumps(url), 1)
    open(d1, "w", encoding="utf-8").write(src)
    return d1


def teil_b(datei, pk_data, web, bilder):
    from playwright.sync_api import sync_playwright
    from piper_test import Srv
    import karten_test as KA
    print("B) im Browser (390 px DPR 2 und PC)", flush=True)
    tmp = tempfile.mkdtemp(prefix="mw_op_b_")
    P, rel, pins, _tiles = KA.dateien_bauen(tmp, web)
    srv = Srv()
    for r_, f in pins.items():
        srv.files["/" + f["tag"] + "/" + f["name"]] = open(os.path.join(rel, f["name"]), "rb").read()
    for pk, (data, _u, _G) in pk_data.items():
        srv.files["/" + OPK.PAKETE[pk]["tag"] + "/" + OPK.zip_name(pk)] = data
    d2 = gepatcht(datei, tmp, pk_data, pins, srv.url)
    with socket.socket() as sk:
        sk.bind(("127.0.0.1", 0)); port = sk.getsockname()[1]
    PW = "Wasser-" + os.urandom(4).hex()
    p, cfg = KA.starte(d2, tmp, port, PW, {"latitude": ORT[0], "longitude": ORT[1], "tausch_on": True})
    base = f"http://127.0.0.1:{port}"
    op = urllib.request.build_opener(urllib.request.ProxyHandler({}))

    def req(path, data=None, user=("admin", PW)):
        hd = {"Authorization": "Basic " + base64.b64encode(f"{user[0]}:{user[1]}".encode()).decode(), "Content-Type": "application/json", "Origin": base}
        r = urllib.request.Request(base + path, data=json.dumps(data).encode() if data is not None else None, headers=hd)
        try:
            with op.open(r, timeout=60) as x:
                return x.status, json.loads(x.read() or b"{}")
        except urllib.error.HTTPError as e:
            return e.code, {}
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
        req("/api/users", {"action": "add", "name": "Anna", "password": "anna-pass-1", "role": "family"})
        req("/api/karte", {"action": "install"})
        for _i in range(240):
            if req("/api/karte")[1].get("on"):
                break
            time.sleep(0.5)
        ok(req("/api/karte")[1].get("on"), "Offline-Karte (Testdateien) installiert")
        os.makedirs(bilder, exist_ok=True)
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=KA.ARGS)
            aussen = []

            def kontext(mob, user=("admin", PW)):
                vp = {"width": 390, "height": 844} if mob else {"width": 1366, "height": 900}
                ctx = br.new_context(viewport=vp, is_mobile=mob, has_touch=mob, device_scale_factor=2 if mob else 1,
                                     http_credentials={"username": user[0], "password": user[1]}, locale="de-CH")
                ctx.add_init_script("try{localStorage.setItem('mw-lang','de');localStorage.setItem('mw-theme','light');localStorage.setItem('mw-kq-welt','ch');"
                                    "localStorage.setItem('mw-tours-seen','[\"live\",\"more\",\"guest\",\"settings\",\"rec\",\"history\",\"sim\",\"protect\",\"zones\",\"cams\",\"place\",\"tools\"]')}catch(e){}")
                ctx.route("**/*", lambda r: r.continue_() if r.request.url.startswith(base) or r.request.url.startswith(("data:", "blob:"))
                          else (aussen.append(r.request.url[:120]), r.abort()))
                return ctx
            breit = "() => document.documentElement.scrollWidth <= window.innerWidth + 1"
            # the install buttons (administrator, phone)
            ctx = kontext(True); pg = ctx.new_page(); errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)[:200]))
            pg.goto(base + "/karte?welt=ch")
            pg.wait_for_selector("#op-install-trinkwasser", timeout=60000)
            t = pg.inner_text("#op-trinkwasser")
            ok("Trinkwasser" in t and "Herunterladen" in t and "MB" in t and pg.locator("#op-install-draussen").count() == 1, "/karte: Knöpfe «Herunterladen (… MB)» für beide Pakete")
            pg.locator("#op-trinkwasser").scroll_into_view_if_needed(); pg.screenshot(path=os.path.join(bilder, "osm_laden_390.png"))
            def ruhig(sel, ms=10000):
                """warten, bis der Knopf 0,6 s still steht (nach dem Neuladen bauen Karte und Kästen die Seite noch um)"""
                pg.locator(sel).scroll_into_view_if_needed()
                t_, b0, seit = time.time() + ms / 1000.0, None, time.time()
                while time.time() < t_:
                    bb = pg.locator(sel).bounding_box()
                    if bb != b0:
                        b0, seit = bb, time.time()
                    elif bb and time.time() - seit >= 0.6:
                        return
                    pg.wait_for_timeout(100)

            def rueckfrage(sel):
                try:
                    pg.wait_for_function("s => { const b = document.querySelector(s); return !!(b && b.dataset.sure); }", arg=sel, timeout=5000)
                except Exception:
                    pass
                t = pg.inner_text(sel) if pg.locator(sel).count() else ""
                return "jetzt laden" in t and "feste Prüfsumme" in t

            def post_install(r, pk):
                return r.method == "POST" and "/api/karte/osm" in r.url and ('"%s"' % pk) in (r.post_data or "") and '"install"' in (r.post_data or "")
            for pk in ("trinkwasser", "draussen"):
                sel = "#op-install-" + pk
                ruhig(sel); pg.tap(sel)
                ok(rueckfrage(sel), f"{pk}: erster Tipp = Rückfrage")
                # der zweite Tipp muss als Anfrage «install» ankommen: unter Last ging er im CI verloren (Kasten blieb bei der
                # Rückfrage, keine Anfrage am Server; 2× rot, z. B. Lauf 49180686503). Erst warten, bis der Knopf still steht; kommt
                # trotzdem keine Anfrage und steht die Rückfrage noch, nochmals tippen (wie ein Mensch) - gemeldet als Hinweis
                gesendet = False
                for versuch in range(2):
                    ruhig(sel)
                    try:
                        with pg.expect_request(lambda r, pk=pk: post_install(r, pk), timeout=10000):
                            pg.tap(sel, timeout=10000)
                        gesendet = True
                        break
                    except Exception as e:
                        if versuch == 0 and pg.locator(sel).count() and rueckfrage(sel):
                            print(f"  Hinweis: {pk}: zweiter Tipp kam nicht an ({str(e).splitlines()[0][:80]}) - nochmals getippt", flush=True)
                            continue
                        break
                # pg.wait_for_timeout statt time.sleep: ctx.route gibt jede Anfrage erst frei, wenn Playwright an die Reihe kommt. Mit
                # time.sleep blieb das «install» manchmal 60 s im Test selbst hängen (Nachtlauf 51539656938: Server nie gefragt)
                st_, ende = {}, time.time() + 90
                while time.time() < ende:
                    st_ = req("/api/karte/osm")[1].get("pakete", {}).get(pk, {})
                    if st_.get("on") or (st_.get("dl") or {}).get("msg"):      # fertig oder mit Meldung gescheitert
                        break
                    pg.wait_for_timeout(500)
                kasten = "#op-" + pk + " .op-inst"
                ok(st_.get("on"), f"{pk}: über den Knopf geladen (Grösse + sha256 geprüft)"
                   + ("" if st_.get("on") else " - Anfrage %s, Zustand %s, Kasten «%s»" % ("gesendet" if gesendet else "NICHT gesendet", json.dumps(st_.get("dl")),
                                                                                         (pg.inner_text(kasten) if pg.locator(kasten).count() else "-")[:200])))
                # the box reloads the page once it sees the package «on» (poll every 1.2 s): wait for THAT state, not a fixed
                # time - under load the reload came only after the next tap and swallowed it (CI 09.12.2026, daten-2)
                try:
                    pg.wait_for_selector("#op-on-%s, #op-del-%s" % (pk, pk), timeout=60000)   # 🗑: schon fertig in der Antwort, ohne Neuladen
                    pg.wait_for_load_state("load")
                except Exception:
                    ok(False, f"{pk}: Seite zeigt das geladene Paket (Knopf «Anzeigen»)")
            ok(not errs, "Laden: keine JS-Fehler" + (": " + " | ".join(errs[:3]) if errs else ""))
            ctx.close()
            for mob, name in ((True, "390"), (False, "pc")):
                ctx = kontext(mob); pg = ctx.new_page(); errs = []
                pg.on("pageerror", lambda e: errs.append(str(e)[:200]))
                tap = (lambda sel: pg.tap(sel)) if mob else (lambda sel: pg.click(sel))
                pg.goto(base + "/karte?welt=ch&lat=%s&lon=%s&z=14" % ORT)
                try:
                    pg.wait_for_function("() => window.KQMAP && KQMAP.loaded() && window.OP && OP.ready && KQMAP.getLayer('op-trinkwasser-j-p') && KQMAP.getLayer('op-draussen-schlafen-p')", timeout=90000)
                except Exception:
                    print("  Zustand:", pg.evaluate("() => JSON.stringify({map: !!window.KQMAP, loaded: window.KQMAP && KQMAP.loaded(), op: !!window.OP, ready: window.OP && OP.ready, stage: window.OP && OP.stage, err: window.OP && OP.err, "
                                                    "pk: window.OP && OP.pk, layers: window.KQMAP ? KQMAP.getStyle().layers.filter(l => l.id.startsWith('op-')).map(l => l.id) : []})"), errs)
                    raise
                pg.wait_for_function("() => KQMAP.querySourceFeatures('op-trinkwasser-j-s').length > 0 && KQMAP.querySourceFeatures('op-draussen-rast-s').length > 0", timeout=30000)
                ok(pg.locator("#op-g-trinkwasser .op-chip").count() == 3 and pg.locator("#op-g-draussen .op-chip").count() == 5, f"[{name}] Schalter: 3 Klassen Trinkwasser, 5 Gruppen Draussen")
                t = pg.inner_text("#op-trinkwasser")
                ok("Angaben aus OpenStreetMap, ohne Gewähr – im Zweifel abkochen." in t and "Datenstand " + DATUM in t and "© OpenStreetMap-Mitwirkende" in t,
                   f"[{name}] Hinweis «… im Zweifel abkochen», Datenstand {DATUM}, © OpenStreetMap-Mitwirkende")
                ok(pg.evaluate("() => ['j','n','u'].every(k => KQMAP.hasImage('op-k-trinkwasser-' + k + '-' + k))"), f"[{name}] drei Symbole 💧 ⚠ ❔")
                pg.evaluate("() => document.getElementById('kq-map').scrollIntoView({block: 'start'})"); pg.wait_for_timeout(800)
                pg.screenshot(path=os.path.join(bilder, f"osm_karte_{name}.png"))
                # clusters at a small zoom
                pg.evaluate("() => KQMAP.jumpTo({zoom: 10})"); pg.wait_for_timeout(1200)
                for _i in range(60):                       # langsamer Rechner: warten, bis die Karte die Cluster gemalt hat
                    da = pg.evaluate("() => KQMAP.queryRenderedFeatures({layers: OP.layers()}).some(f => f.properties.cluster)")
                    if da:
                        break
                    pg.wait_for_timeout(500)
                ok(da, f"[{name}] Zoom 10: Cluster")
                pg.screenshot(path=os.path.join(bilder, f"osm_cluster_{name}.png"))
                pg.evaluate("([la, lo]) => KQMAP.jumpTo({center: [lo, la], zoom: 15})", list(ORT)); pg.wait_for_timeout(1000)
                # a group switched off
                pg.locator("#op-k-trinkwasser-u").scroll_into_view_if_needed(); tap("#op-k-trinkwasser-u"); pg.wait_for_timeout(300)
                ok(pg.evaluate("() => KQMAP.getLayoutProperty('op-trinkwasser-u-p', 'visibility') === 'none' && KQMAP.getLayoutProperty('op-trinkwasser-j-p', 'visibility') === 'visible'"),
                   f"[{name}] Schalter «Unklar» aus: nur diese Ebene weg")
                tap("#op-k-trinkwasser-u")
                # nearest from the location of MoveEye
                pg.locator("#op-near-trinkwasser-water").scroll_into_view_if_needed(); tap("#op-near-trinkwasser-water")
                pg.wait_for_selector("#op-dist-trinkwasser", timeout=15000); pg.wait_for_timeout(300)
                t = pg.inner_text("#op-res-trinkwasser")
                ok("Nächstes Trinkwasser: «Brunnenplatz»" in t and re.search(r"1[234]\d m · Richtung SO \(1\d\d°\)", t) is not None and "ab dem Standort von MoveEye" in t,
                   f"[{name}] «Nächstes Trinkwasser» vom Standort: " + t.replace("\n", " · ")[:120])
                ok(pg.evaluate("() => KQMAP.querySourceFeatures('op-line').length >= 1"), f"[{name}] Linie auf der Karte")
                pg.screenshot(path=os.path.join(bilder, f"osm_naechstes_{name}.png"))
                pg.evaluate("() => document.getElementById('kq-map').scrollIntoView({block: 'start'})"); pg.wait_for_timeout(500)
                pg.screenshot(path=os.path.join(bilder, f"osm_naechstes_karte_{name}.png"))
                # tap on a water point -> info
                pg.evaluate("() => KQMAP.jumpTo({center: [8.2000, 47.3600], zoom: 16})"); pg.wait_for_timeout(1200)
                xy = pg.evaluate("([lo, la]) => { const p = KQMAP.project([lo, la]), r = document.getElementById('kq-c').getBoundingClientRect(); return [r.left + p.x, r.top + p.y]; }", [8.2000, 47.3600])
                (pg.touchscreen.tap if mob else pg.mouse.click)(xy[0], xy[1])
                pg.wait_for_selector("#op-card", timeout=15000); pg.wait_for_timeout(300)
                t = pg.inner_text("#op-card")
                ok("Dorfbrunnen Test" in t and "Trinkwasserstelle" in t and "Saisonal: summer" in t and "Zugang: ja" in t and "Bemerkung: Hahn links" in t and "abkochen" in t,
                   f"[{name}] Antippen: Info mit Name, Art, Saisonal, Zugang, Bemerkung")
                ok(pg.locator(".wc-popup").count() == 0, f"[{name}] keine Wildcamp-Karte daneben")
                pg.screenshot(path=os.path.join(bilder, f"osm_antippen_{name}.png"))
                pg.evaluate("() => document.querySelectorAll('.maplibregl-popup').forEach(p => p.remove())")
                # tap on an empty spot (left below the middle: the buttons on the right are 46 px since 5.26.0), then «nearest» from there
                xy = pg.evaluate("([lo, la]) => { const p = KQMAP.project([lo, la]), r = document.getElementById('kq-c').getBoundingClientRect(); return [r.left + p.x, r.top + p.y]; }", [8.1985, 47.3592])
                (pg.touchscreen.tap if mob else pg.mouse.click)(xy[0], xy[1]); pg.wait_for_timeout(300)
                pg.locator("#op-near-trinkwasser-water").scroll_into_view_if_needed(); tap("#op-near-trinkwasser-water"); pg.wait_for_timeout(1200)
                t = pg.inner_text("#op-res-trinkwasser")
                ok("«Dorfbrunnen Test»" in t and "ab dem angetippten Punkt" in t, f"[{name}] vom angetippten Punkt: " + t.replace("\n", " · ")[:110])
                # nearest place to sleep (Draussen)
                pg.locator("#op-near-draussen-sleep").scroll_into_view_if_needed(); tap("#op-near-draussen-sleep")
                pg.wait_for_selector("#op-dist-draussen", timeout=15000); pg.wait_for_timeout(500)
                t = pg.inner_text("#op-res-draussen")
                ok("Nächste Übernachtung: «Unterstand Wald»" in t and "Unterstand" in t, f"[{name}] «Nächste Übernachtung»: " + t.replace("\n", " · ")[:110])
                pg.locator("#op-draussen").scroll_into_view_if_needed(); pg.wait_for_timeout(300)
                pg.screenshot(path=os.path.join(bilder, f"osm_draussen_{name}.png"))
                # a hut: tap -> altitude, operator, staffed
                pg.evaluate("() => KQMAP.jumpTo({center: [8.2300, 47.3800], zoom: 16})"); pg.wait_for_timeout(1200)
                pg.evaluate("() => document.getElementById('kq-map').scrollIntoView({block: 'start'})"); pg.wait_for_timeout(300)
                xy = pg.evaluate("([lo, la]) => { const p = KQMAP.project([lo, la]), r = document.getElementById('kq-c').getBoundingClientRect(); return [r.left + p.x, r.top + p.y]; }", [8.2300, 47.3800])
                (pg.touchscreen.tap if mob else pg.mouse.click)(xy[0], xy[1])
                pg.wait_for_selector("#op-card", timeout=15000); pg.wait_for_timeout(300)
                t = pg.inner_text("#op-card")
                ok("Testhütte SAC" in t and "Höhe: 2450 m" in t and "Betreiber: SAC" in t and "Bewartet: ja" in t and "Winterraum: ja" in t, f"[{name}] Hütte: Höhe, Betreiber, bewartet, Winterraum")
                pg.screenshot(path=os.path.join(bilder, f"osm_huette_{name}.png"))
                ok(pg.evaluate(breit), f"[{name}] nichts ragt seitlich hinaus")
                ok(not errs, f"[{name}] keine JS-Fehler" + (": " + " | ".join(errs[:3]) if errs else ""))
                ctx.close()
            # a family member: sees the layers, no install / remove
            ctx = kontext(True, ("Anna", "anna-pass-1")); pg = ctx.new_page()
            pg.goto(base + "/karte?welt=ch")
            pg.wait_for_function("() => window.OP && OP.ready && KQMAP.getLayer('op-trinkwasser-j-p')", timeout=90000)
            ok(pg.locator("#op-del-trinkwasser").count() == 0 and pg.locator("#op-install-trinkwasser").count() == 0 and pg.locator("#op-near-trinkwasser-water").count() == 1,
               "Familie: Ebene und «Nächstes» ja, Laden / Entfernen nein")
            ctx.close()
            ok(not aussen, "keine Anfrage nach aussen" + (": " + ", ".join(aussen[:3]) if aussen else ""))
            br.close()
    finally:
        p.terminate()
        try:
            p.wait(20)
        except Exception:
            p.kill()
        srv.httpd.shutdown()
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei", default="")
    ap.add_argument("--roh", default="", help="echte Rohdaten (paket.py --holen)")
    ap.add_argument("--web", default="", help="karte-web-2.zip (sonst vom Release karten-2, Prüfsumme aus Teil 639zzq)")
    ap.add_argument("--bilder", default="")
    ap.add_argument("--ohne-browser", action="store_true")
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or neueste_datei())
    bilder = a.bilder or tempfile.mkdtemp(prefix="osm_bilder_")
    print(f"OSM-Pakete · {os.path.basename(datei)}", flush=True)
    tmp = tempfile.mkdtemp(prefix="mw_op_")
    try:
        roh = a.roh or auszug(os.path.join(tmp, "roh"))
        pk_data = paket_bauen(roh, os.path.join(tmp, "aus"), bool(a.roh))
        teil_a(datei, pk_data, bool(a.roh))
        if not a.ohne_browser and not a.roh:
            import bergkarte_test as BT
            web = BT.web_zip(a.web, tmp)
            teil_b(datei, pk_data, web, bilder)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("Bilder:", bilder)
    for f in FEHLER:
        print("FEHLER:", f)
    print("OSM-Test:", "OK" if not FEHLER else f"{len(FEHLER)} Fehler")
    sys.exit(1 if FEHLER else 0)


if __name__ == "__main__":
    main()
