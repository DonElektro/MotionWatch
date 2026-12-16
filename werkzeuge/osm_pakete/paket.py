#!/usr/bin/env python3
"""MoveEye: Offline-Pakete aus OpenStreetMap für die Karte (Teil 639zzzzzwt) - «💧 Trinkwasser» und «🏕 Draussen».

Ein Werkzeug für alle OSM-Pakete (Besitzer 29.11.2026). Quelle NUR OpenStreetMap (ODbL, «© OpenStreetMap-Mitwirkende»),
Gebiet Schweiz (ab 16.12.2026 ohne Liechtenstein: der Spiegel openstreetmap.fr hat keinen Auszug dafür, Besitzer).

Stufe 1  --holen ROH      lädt die Auszüge vom Spiegel download.openstreetmap.fr (switzerland.osm.pbf, Prüfsumme .md5) und
                          filtert sie mit «osmium tags-filter» auf die Merkmale, die ein Paket braucht -> ROH/auszug.osm
                          (+ ROH/holen.json mit dem Datenstand). Braucht osmium-tool (apt install osmium-tool).
                          Ein eigener Auszug geht auch: --auszug DATEI.osm (OSM-XML, z. B. aus Overpass «out meta;» oder
                          «osmium cat x.pbf -o x.osm»), oder Overpass-JSON («[out:json]; … out center tags;»).
Stufe 2  --bauen ROH      klassiert die Objekte und schreibt je Paket eine ZIP «<paket>-ch-N.zip»:

  <paket>.json        Kopf: Paket, Tag, Format, Datenstand, Zahlen je Gruppe und Art, Quelle, Lizenz
  punkte/<g>.json     GeoJSON (Punkte) je Gruppe - Eigenschaften kurz:
                        i OSM-Kennung (n123 / w45 / r6) · k Art (Symbol) · n Name · weitere je Paket (unten)
  LIZENZEN.txt        Quelle und Lizenz (ODbL)

  Trinkwasser: Gruppen j «Trinkwasser» / n «kein Trinkwasser» / u «unklar»; t Herkunft (dw, df, tap, fountain, well, spring),
               s saisonal (seasonal), a Zugang (access), b Bemerkung (description / note), d drinking_water wie in OSM.
  Draussen:    Gruppen schlafen / rast / versorgung / sicherheit / unterwegs; e Höhe, o Betreiber, w bewartet (staffed),
               wr Winterraum, st shelter_type, v was der Automat hat, b Bemerkung.

  python3 -I werkzeuge/osm_pakete/paket.py --holen ROH                              # Netz: download.openstreetmap.fr
  python3 -I werkzeuge/osm_pakete/paket.py --bauen ROH --aus OUT --pins              # alle Pakete (--paket X: nur eines)
  python3 -I werkzeuge/osm_pakete/paket.py --pruefen OUT [--locker]                  # Zahlen, Lage, Lizenz, Pins
  python3 -I werkzeuge/osm_pakete/paket.py --eintragen OUT/pins_osm.txt              # OP_FILES in quelle/639zzzzzwt
Gleiche Eingabe = gleiche Bytes (sortiert, feste Zeitstempel). OSM ändert sich laufend: ein neuer Bau hat eine andere
Prüfsumme; dann braucht es ein neues <paket>-N (ein Release wird nie überschrieben). Release in zwei Stufen wie Wildcamp
(Workflow «OSM-Pakete», CLAUDE.md «Release in zwei Stufen»).
"""
import argparse
import hashlib
import json
import math
import os
import re
import subprocess
import sys
import time
import urllib.request
import xml.etree.ElementTree as ET
import zipfile

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HIER))
QUELLE_TEIL = os.path.join(REPO, "quelle", "639zzzzzwt_osm_pakete.py")
FORMAT = 1
FIX_TIME = (1980, 1, 1, 0, 0, 0)
MAX_ZIP = 15 * 1000 * 1000                      # owner: aim below 15 MB (MoveEye: OP_MAX is the hard limit)
# Auszüge vom Spiegel openstreetmap.fr (16.12.2026, Besitzer): Geofabrik sperrt die GitHub-Runner - dort nicht mehr anfragen,
# auch nicht als Rückfall (sonst verlängert sich die Sperre). Gleiche Dateinamen wie früher (Cache «osm-ch-…» im Workflow).
# Liechtenstein gibt es dort nicht (404, auch nicht im Schweiz-Auszug): vorerst nur die Schweiz (Besitzer 16.12.2026).
SPIEGEL = ["https://download.openstreetmap.fr/extracts/europe/switzerland.osm.pbf"]
QUELLE = "download.openstreetmap.fr (OpenStreetMap)"
BOX = (5.9, 45.8, 10.6, 47.9)                   # west, south, east, north: Switzerland (check box, wide enough)
ODBL = "https://opendatacommons.org/licenses/odbl/1-0/"
OSM_COPY = "https://www.openstreetmap.org/copyright"

# the packages: tag (release), groups (one file each) and the minimum numbers of the strict check (real data)
PAKETE = {
    "trinkwasser": {"tag": "trinkwasser-1", "gruppen": ("j", "n", "u"), "min": {"j": 2000, "n": 50, "u": 1000},
                    "titel": "Trinkwasser – Brunnen, Trinkwasserstellen und Quellen"},
    "draussen": {"tag": "draussen-1", "gruppen": ("schlafen", "rast", "versorgung", "sicherheit", "unterwegs"),
                 "min": {"schlafen": 1500, "rast": 3000, "versorgung": 3000, "sicherheit": 200, "unterwegs": 3000},
                 "titel": "Draussen – Übernachten, Rast, Versorgung, Sicherheit, Unterwegs"},
}

# osmium tags-filter: everything any package needs (+ place nodes for the «village» rules)
FILTER = ["nwr/amenity=drinking_water,fountain,shelter,bbq,toilets,bench,vending_machine,restaurant,pharmacy",
          "nwr/man_made=water_tap,drinking_fountain,water_well", "nwr/natural=spring,peak,cave_entrance",
          "nwr/tourism=alpine_hut,wilderness_hut,camp_site,caravan_site,picnic_site,viewpoint", "nwr/leisure=firepit,picnic_table",
          "nwr/shop=farm,convenience,supermarket", "nwr/public_transport=station", "nwr/railway=station", "n/highway=bus_stop",
          "nwr/emergency=defibrillator", "nwr/aeroway=helipad", "nwr/military=range", "n/mountain_pass=yes",
          "n/place=city,town,village,hamlet"]


def log(*a):
    print(*a, flush=True)


def _tag(name):
    return PAKETE[name]["tag"]


def zip_name(name):
    return "%s-ch-%s.zip" % (name, _tag(name).split("-")[1])


# ---- stage 1: fetch -------------------------------------------------------------------------------------------------------------------
def holen(roh):
    os.makedirs(roh, exist_ok=True)
    outs = []
    datum = ""
    for url in SPIEGEL:
        pbf = os.path.join(roh, url.rsplit("/", 1)[1])
        log("HOLEN", url)
        req = urllib.request.Request(url, headers={"User-Agent": "MoveEye-osm-pakete"})
        with urllib.request.urlopen(req, timeout=600) as r, open(pbf, "wb") as fh:
            while True:
                b = r.read(1 << 20)
                if not b:
                    break
                fh.write(b)
            stamp = r.headers.get("Last-Modified") or ""
        log("HOLEN %s %d Bytes" % (os.path.basename(pbf), os.path.getsize(pbf)))
        ts = ""
        for opt in ("osmosis_replication_timestamp", "timestamp"):    # the mirror may not write the replication stamp
            try:
                ts = subprocess.run(["osmium", "fileinfo", "-g", "header.option." + opt, pbf],
                                    capture_output=True, text=True, timeout=120).stdout.strip()
            except (OSError, subprocess.SubprocessError):
                ts = ""
            if re.match(r"\d{4}-\d{2}-\d{2}", ts):
                break
        if not re.match(r"\d{4}-\d{2}-\d{2}", ts):                    # else: file time (file:// = cache, curl -R) / Last-Modified
            try:
                if url.startswith("file://"):
                    ts = time.strftime("%Y-%m-%d", time.gmtime(os.path.getmtime(url[7:])))
                elif stamp:
                    ts = time.strftime("%Y-%m-%d", time.strptime(stamp[5:16], "%d %b %Y"))
            except (OSError, ValueError):
                ts = ""
        log("DATENSTAND %s %s" % (os.path.basename(pbf), ts or "unbekannt"))
        if re.match(r"\d{4}-\d{2}-\d{2}", ts) and (not datum or ts[:10] < datum):
            datum = ts[:10]                                  # the older of the two extracts is the data date
        osm = pbf.replace(".osm.pbf", ".osm")
        subprocess.run(["osmium", "tags-filter", pbf] + FILTER + ["-o", osm, "-O", "-f", "osm"], check=True, timeout=1800)
        outs.append(osm)
        os.remove(pbf)
    json.dump({"datum": datum or time.strftime("%Y-%m-%d"), "quelle": QUELLE, "dateien": [os.path.basename(o) for o in outs]},
              open(os.path.join(roh, "holen.json"), "w", encoding="utf-8"), indent=1)
    log("HOLEN fertig, Datenstand", datum)


# ---- reading: OSM XML or Overpass JSON -> [{"i", "lat", "lon", "tags"}] ------------------------------------------------------------------
def lesen_xml(path, out):
    nodes, ways = {}, {}
    rels = []
    for ev, el in ET.iterparse(path, events=("end",)):
        if el.tag not in ("node", "way", "relation"):
            continue
        tags = {t.get("k"): t.get("v") for t in el.findall("tag")}
        if el.tag == "node":
            ll = (float(el.get("lat")), float(el.get("lon")))
            nodes[el.get("id")] = ll
            if tags:
                out["n" + el.get("id")] = {"i": "n" + el.get("id"), "lat": ll[0], "lon": ll[1], "tags": tags}
        elif el.tag == "way":
            refs = [nd.get("ref") for nd in el.findall("nd")]
            ways[el.get("id")] = refs
            if tags:
                out["w" + el.get("id")] = {"i": "w" + el.get("id"), "refs": refs, "tags": tags}
        else:
            mem = [(m.get("type"), m.get("ref")) for m in el.findall("member")]
            if tags:
                rels.append({"i": "r" + el.get("id"), "mem": mem, "tags": tags})
        el.clear()
    for k, o in list(out.items()):
        if "refs" in o:
            pts = [nodes[r] for r in o.pop("refs") if r in nodes]
            if not pts:
                del out[k]
                continue
            o["lat"], o["lon"] = _mitte(pts)
    for r in rels:
        pts = []
        for t, ref in r.pop("mem"):
            if t == "node" and ref in nodes:
                pts.append(nodes[ref])
            elif t == "way":
                pts += [nodes[x] for x in ways.get(ref, []) if x in nodes]
        if pts:
            r["lat"], r["lon"] = _mitte(pts)
            out[r["i"]] = r


def _mitte(pts):
    if len(pts) > 1 and pts[0] == pts[-1]:
        pts = pts[:-1]
    return sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)


def lesen_json(path, out):
    d = json.load(open(path, encoding="utf-8"))
    for e in d.get("elements", []):
        tags = e.get("tags") or {}
        if not tags:
            continue
        c = e if "lat" in e else (e.get("center") or {})
        if "lat" not in c:
            continue
        i = {"node": "n", "way": "w", "relation": "r"}.get(e.get("type"), "x") + str(e.get("id"))
        out[i] = {"i": i, "lat": float(c["lat"]), "lon": float(c["lon"]), "tags": tags}


def lesen(roh):
    hm = json.load(open(os.path.join(roh, "holen.json"), encoding="utf-8"))
    out = {}
    for f in hm.get("dateien") or sorted(x for x in os.listdir(roh) if x.endswith((".osm", ".json")) and x != "holen.json"):
        p = os.path.join(roh, f)
        (lesen_json if f.endswith(".json") else lesen_xml)(p, out)
    els = [o for o in out.values() if BOX[1] <= o["lat"] <= BOX[3] and BOX[0] <= o["lon"] <= BOX[2]]
    els.sort(key=lambda o: (o["i"][0], int(o["i"][1:]) if o["i"][1:].isdigit() else 0))
    return hm, els


# ---- helpers -------------------------------------------------------------------------------------------------------------------------
def dist_m(a, b, c, d):
    """haversine, metres (lat, lon, lat, lon) - the same formula as MoveEye (op_dist)"""
    p1, p2 = math.radians(a), math.radians(c)
    h = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(math.radians(d - b) / 2) ** 2
    return 2 * 6371000.0 * math.asin(min(1.0, math.sqrt(h)))


class Gitter:
    """points in cells of ~1 km: near(lat, lon, r) without looking at all of them"""
    Z = 0.01

    def __init__(self, pts):
        self.g = {}
        for p in pts:
            self.g.setdefault((int(p[0] // self.Z), int(p[1] // self.Z)), []).append(p)

    def near(self, lat, lon, r):
        n = int(r / 700.0) + 1
        i, j = int(lat // self.Z), int(lon // self.Z)
        best = None
        for a in range(i - n, i + n + 1):
            for b in range(j - n, j + n + 1):
                for p in self.g.get((a, b), ()):
                    d = dist_m(lat, lon, p[0], p[1])
                    if d <= r and (best is None or d < best[0]):
                        best = (d, p)
        return best


def _t(v, n=120):
    return re.sub(r"\s+", " ", str(v or "")).strip()[:n]


def _ele(t):
    m = re.match(r"^\s*(-?\d{1,4})(?:[.,]\d+)?\s*(m)?\s*$", str(t.get("ele") or ""))
    return int(m.group(1)) if m else None


def _bem(t):
    return _t(t.get("description") or t.get("note") or t.get("description:de"), 160)


# ---- Trinkwasser ---------------------------------------------------------------------------------------------------------------------
def tw_art(t):
    if t.get("amenity") == "drinking_water":
        return "dw"
    if t.get("man_made") == "drinking_fountain":
        return "df"
    if t.get("man_made") == "water_tap":
        return "tap"
    if t.get("amenity") == "fountain":
        return "fountain"
    if t.get("man_made") == "water_well":
        return "well"
    if t.get("natural") == "spring":
        return "spring"
    return None


def tw_klasse(t):
    """j Trinkwasser · n kein Trinkwasser · u unklar · None = gehört nicht ins Paket"""
    art = tw_art(t)
    if not art:
        return None, None
    dw = str(t.get("drinking_water") or "").strip().lower()
    if dw == "no" or str(t.get("not:drinking_water") or "").strip().lower() == "yes":
        return "n", art
    if art in ("dw", "df") or dw in ("yes", "treated"):
        return "j", art
    return "u", art


def trinkwasser(els, ctx):
    G = {g: [] for g in PAKETE["trinkwasser"]["gruppen"]}
    arten = {}
    for o in els:
        k, art = tw_klasse(o["tags"])
        if not k:
            continue
        t = o["tags"]
        pr = {"i": o["i"], "k": k, "t": art, "n": _t(t.get("name"), 80), "s": _t(t.get("seasonal"), 40), "a": _t(t.get("access"), 30),
              "b": _bem(t), "d": _t(t.get("drinking_water") or ("no" if t.get("not:drinking_water") == "yes" else ""), 20)}
        G[k].append(_feat(o, pr))
        arten[art] = arten.get(art, 0) + 1
    return G, arten


# ---- Draussen ------------------------------------------------------------------------------------------------------------------------
BIWAK = re.compile(r"biwak|bivacco|bivouac|bivac", re.I)
BERG = re.compile(r"hütte|huette|alp|berggasthaus|bergrestaurant|bergbeizli|berghaus|cabane|capanna|rifugio|chamanna|refuge|buvette|hospiz", re.I)
VEND = re.compile(r"milk|eggs|cheese", re.I)
SHELTER_NEIN = {"public_transport", "field_shelter", "changing_rooms", "sun_shelter", "parking"}


def dr_art(t, ctx, o):
    """(group, kind, extra) or None"""
    to, am, le, sh = t.get("tourism"), t.get("amenity"), t.get("leisure"), t.get("shop")
    # 🛏 Übernachten
    if to == "alpine_hut":
        return "schlafen", "hut"
    if to == "wilderness_hut":
        return "schlafen", "biwak" if BIWAK.search(t.get("name") or "") else "whut"
    if am == "shelter":
        st = t.get("shelter_type") or ""
        if st in SHELTER_NEIN:
            return None
        return "schlafen", "biwak" if BIWAK.search(t.get("name") or "") else "shelter"
    if to == "camp_site":
        return "schlafen", "camp"
    if to == "caravan_site":
        return "schlafen", "caravan"
    # 🔥 Rast
    if le == "firepit" or am == "bbq":
        return "rast", "fire"
    if le == "picnic_table" or to == "picnic_site":
        return "rast", "picnic"
    if am == "toilets":
        return "rast", "wc"
    if am == "bench":                                   # only benches with a view: «view» tag or a viewpoint within 50 m
        if t.get("view") or t.get("viewpoint") == "yes" or ctx["view"].near(o["lat"], o["lon"], 50):
            return "rast", "bench"
        return None
    # 🛒 Versorgung
    if sh == "farm":
        return "versorgung", "farm"
    if am == "vending_machine" and VEND.search(t.get("vending") or ""):
        return "versorgung", "vend"
    if am == "restaurant":                              # mountain context: ele >= 1000, a mountain name or far from villages
        e = _ele(t)
        if (e is not None and e >= 1000) or BERG.search(t.get("name") or "") or not ctx["ort"].near(o["lat"], o["lon"], 1500):
            return "versorgung", "rest"
        return None
    if sh in ("convenience", "supermarket"):            # in villages: a village / hamlet near, no town / city near
        if ctx["dorf"].near(o["lat"], o["lon"], 2000) and not ctx["stadt"].near(o["lat"], o["lon"], 3000):
            return "versorgung", "shop"
        return None
    if am == "pharmacy":
        return "versorgung", "pharm"
    if t.get("public_transport") == "station" or t.get("railway") == "station":
        return ("versorgung", "station") if t.get("name") else None
    if t.get("highway") == "bus_stop":
        return ("versorgung", "bus") if t.get("name") else None
    # 🆘 Sicherheit
    if t.get("emergency") == "defibrillator":
        return "sicherheit", "aed"
    if t.get("aeroway") == "helipad":
        return ("sicherheit", "heli") if t.get("emergency") in ("yes", "designated") else None
    if t.get("military") == "range":
        return "sicherheit", "range"
    # 🏔 Unterwegs
    if to == "viewpoint":
        return "unterwegs", "view"
    if t.get("mountain_pass") == "yes":
        return "unterwegs", "pass"
    if t.get("natural") == "peak":
        return ("unterwegs", "peak") if t.get("name") and _ele(t) is not None else None
    if t.get("natural") == "cave_entrance":
        return "unterwegs", "cave"
    return None


def draussen(els, ctx):
    G = {g: [] for g in PAKETE["draussen"]["gruppen"]}
    arten = {}
    bus = {}                                            # name -> [(lat, lon)]: one stop per name within 200 m
    for o in els:
        t = o["tags"]
        r = dr_art(t, ctx, o)
        if not r:
            continue
        g, k = r
        n = _t(t.get("name"), 80)
        if k == "bus":
            seen = bus.setdefault(n, [])
            if any(dist_m(o["lat"], o["lon"], a, b) < 200 for a, b in seen):
                continue
            seen.append((o["lat"], o["lon"]))
            pr = {"i": o["i"], "k": k, "n": n}
        elif k == "station":
            pr = {"i": o["i"], "k": k, "n": n}
        else:
            pr = {"i": o["i"], "k": k, "n": n, "e": _ele(t), "o": _t(t.get("operator"), 60) if k in ("hut", "whut", "biwak", "camp", "caravan", "rest") else "",
                  "w": _t(t.get("staffed"), 10) if k in ("hut", "whut", "biwak") else "", "wr": _t(t.get("winter_room"), 10) if k == "hut" else "",
                  "st": _t(t.get("shelter_type"), 30) if k in ("shelter", "biwak") else "", "v": _t(t.get("vending"), 60) if k in ("vend", "farm") else "",
                  "b": _bem(t)}
        G[g].append(_feat(o, pr))
        arten[k] = arten.get(k, 0) + 1
    return G, arten


def _feat(o, pr):
    pr = {k: v for k, v in pr.items() if v not in ("", None)}
    return {"type": "Feature", "properties": pr, "geometry": {"type": "Point", "coordinates": [round(o["lon"], 5), round(o["lat"], 5)]}}


def kontext(els):
    view = [(o["lat"], o["lon"]) for o in els if o["tags"].get("tourism") == "viewpoint"]
    pl = lambda S: [(o["lat"], o["lon"]) for o in els if o["tags"].get("place") in S and o["i"][0] == "n"]
    return {"view": Gitter(view), "dorf": Gitter(pl({"village", "hamlet"})), "stadt": Gitter(pl({"town", "city"})),
            "ort": Gitter(pl({"village", "town", "city", "hamlet"}))}


BAUER = {"trinkwasser": trinkwasser, "draussen": draussen}


# ---- stage 2: build -------------------------------------------------------------------------------------------------------------------
def bauen(roh, aus, nur=None):
    os.makedirs(aus, exist_ok=True)
    hm, els = lesen(roh)
    log("LESEN %d Objekte mit Merkmalen" % len(els))
    ctx = kontext(els)
    out = {}
    for name, P in PAKETE.items():
        if nur and name != nur:
            continue
        G, arten = BAUER[name](els, ctx)
        files = {}
        for g in P["gruppen"]:
            F = sorted(G[g], key=lambda f: f["properties"]["i"])
            files["punkte/%s.json" % g] = json.dumps({"type": "FeatureCollection", "features": F}, ensure_ascii=False,
                                                    separators=(",", ":"), sort_keys=True).encode("utf-8")
        counts = {g: len(G[g]) for g in P["gruppen"]}
        head = {"paket": name, "tag": P["tag"], "format": FORMAT, "datum": hm.get("datum"), "counts": counts,
                "arten": dict(sorted(arten.items())), "quelle": hm.get("quelle") or "OpenStreetMap",
                "lizenz": "ODbL 1.0 – © OpenStreetMap-Mitwirkende", "lizenz_url": ODBL, "copyright": OSM_COPY, "titel": P["titel"]}
        files[name + ".json"] = json.dumps(head, ensure_ascii=False, indent=1, sort_keys=True).encode("utf-8")
        files["LIZENZEN.txt"] = lizenzen(head).encode("utf-8")
        zp = os.path.join(aus, zip_name(name))
        with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
            for fn in sorted(files):
                zi = zipfile.ZipInfo(fn, FIX_TIME)
                zi.compress_type = zipfile.ZIP_DEFLATED
                zi.external_attr = 0o644 << 16
                z.writestr(zi, files[fn])
        unp = sum(len(v) for v in files.values())
        log("PAKET %s %d Bytes (entpackt %d) %s · Arten %s" % (zip_name(name), os.path.getsize(zp), unp,
                                                             " ".join("%s=%d" % kv for kv in counts.items()),
                                                             " ".join("%s=%d" % kv for kv in sorted(arten.items()))))
        out[name] = zp
    return out


def lizenzen(head):
    L = ["%s – Offline-Paket für MoveEye (Paket %s, Daten vom %s)" % (head["titel"], head["tag"], head["datum"]), "",
         "Quelle und Lizenz", "=================", "",
         "Alle Punkte stammen aus OpenStreetMap: © OpenStreetMap-Mitwirkende, " + OSM_COPY,
         "Lizenz: Open Data Commons Open Database License (ODbL) 1.0: " + ODBL,
         "Auszug: %s; Gebiet Schweiz." % head["quelle"],
         "Die Daten dürfen unter der ODbL weitergegeben werden; Änderungen und abgeleitete Datenbanken stehen wieder unter der ODbL.", "",
         "Bearbeitung: nur ausgewählte Merkmale, Flächen als Mittelpunkt, Koordinaten auf 5 Stellen gerundet (etwa 1 m).",
         "Angaben aus OpenStreetMap, ohne Gewähr." + (" Im Zweifel Wasser abkochen." if head["paket"] == "trinkwasser" else ""), ""]
    return "\n".join(L)


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def pins(aus):
    lines = []
    for name in PAKETE:
        zp = os.path.join(aus, zip_name(name))
        if not os.path.isfile(zp):
            continue
        with zipfile.ZipFile(zp) as z:
            unp = sum(i.file_size for i in z.infolist())
            head = json.loads(z.read(name + ".json"))
        lines.append("PIN %s tag=%s name=%s size=%d sha256=%s unpacked=%d datum=%s" % (name, _tag(name), zip_name(name), os.path.getsize(zp),
                                                                                     sha256(zp), unp, head.get("datum")))
    with open(os.path.join(aus, "pins_osm.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    for ln in lines:
        log(ln)
    return lines


def eintragen(pins_txt, teil=QUELLE_TEIL):
    txt = open(pins_txt, encoding="utf-8").read()
    src = open(teil, encoding="utf-8").read()
    n_all = 0
    for name in PAKETE:
        m = re.search(r"^PIN %s tag=(\S+) name=(\S+) size=(\d+) sha256=([0-9a-f]{64}) unpacked=(\d+) datum=(\S+)" % name, txt, re.M)
        if not m:
            continue
        if m.group(1) != _tag(name):
            raise SystemExit("pins: %s hat tag %s statt %s" % (name, m.group(1), _tag(name)))
        neu = '    "%s": {"name": "%s", "size": %s, "sha256": "%s", "unpacked": %s, "datum": "%s"},' % (name, m.group(2), m.group(3), m.group(4), m.group(5), m.group(6))
        src, n = re.subn(r'^    "%s": \{"name": [^\n]*\},$' % name, neu, src, count=1, flags=re.M)
        if n != 1:
            raise SystemExit("OP_FILES[%s] nicht gefunden in %s" % (name, teil))
        n_all += 1
        log("EINGETRAGEN " + neu.strip())
    if not n_all:
        raise SystemExit("pins: keine Zeile «PIN …»")
    open(teil, "w", encoding="utf-8").write(src)


def pruefen(aus, strikt=True):
    """every package in aus: files, head, groups with enough points, positions in the box, licence, pins - PRUEFUNG lines"""
    err = []
    pin = os.path.join(aus, "pins_osm.txt")
    ptxt = open(pin, encoding="utf-8").read() if os.path.isfile(pin) else ""
    seen = 0
    for name, P in PAKETE.items():
        zp = os.path.join(aus, zip_name(name))
        if not os.path.isfile(zp):
            continue
        seen += 1
        size = os.path.getsize(zp)
        if size > MAX_ZIP:
            err.append("%s zu gross: %d > %d" % (name, size, MAX_ZIP))
        with zipfile.ZipFile(zp) as z:
            names = sorted(z.namelist())
            want = sorted([name + ".json", "LIZENZEN.txt"] + ["punkte/%s.json" % g for g in P["gruppen"]])
            if names != want:
                err.append("%s Dateien: %s" % (name, names))
                continue
            head = json.loads(z.read(name + ".json"))
            unp = sum(i.file_size for i in z.infolist())
            G = {g: json.loads(z.read("punkte/%s.json" % g))["features"] for g in P["gruppen"]}
            lic = z.read("LIZENZEN.txt").decode("utf-8")
        if head.get("tag") != P["tag"] or head.get("format") != FORMAT or head.get("paket") != name:
            err.append("%s Kopf: tag/format/paket" % name)
        for g, F in G.items():
            if strikt and len(F) < P["min"][g]:
                err.append("%s/%s: nur %d Punkte (mindestens %d)" % (name, g, len(F), P["min"][g]))
            if head["counts"].get(g) != len(F):
                err.append("%s/%s: Zahl im Kopf" % (name, g))
            for f in F:
                x, y = f["geometry"]["coordinates"]
                if not (BOX[0] <= x <= BOX[2] and BOX[1] <= y <= BOX[3]) or not f["properties"].get("k") or not f["properties"].get("i"):
                    err.append("%s/%s %s: Lage / Art" % (name, g, f["properties"].get("i")))
                    break
        for w in ("© OpenStreetMap-Mitwirkende", "ODbL", "ohne Gewähr"):
            if w not in lic:
                err.append("%s LIZENZEN.txt ohne «%s»" % (name, w))
        if name == "trinkwasser" and "abkochen" not in lic:
            err.append("trinkwasser LIZENZEN.txt ohne «abkochen»")
        if ptxt and ("PIN %s " % name) in ptxt:
            ln = [x for x in ptxt.splitlines() if x.startswith("PIN %s " % name)][0]
            if "size=%d " % size not in ln or "sha256=%s " % sha256(zp) not in ln or "unpacked=%d " % unp not in ln:
                err.append("pins_osm.txt passt nicht zu %s" % name)
        log("PRUEFUNG %s %d Bytes, entpackt %d, %s" % (zip_name(name), size, unp, " ".join("%s=%d" % (g, len(F)) for g, F in G.items())))
    if not seen:
        err.append("kein Paket in " + aus)
    log("PRUEFUNG " + ("OK" if not err else "FEHLER: " + "; ".join(err[:8])))
    return err


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--holen", metavar="ROH")
    ap.add_argument("--auszug", metavar="DATEI", help="statt --holen: eigener Auszug (OSM-XML oder Overpass-JSON) -> ROH (mit --roh)")
    ap.add_argument("--roh", default="osm_roh")
    ap.add_argument("--datum", default="", help="Datenstand für --auszug (JJJJ-MM-TT)")
    ap.add_argument("--bauen", metavar="ROH")
    ap.add_argument("--paket", choices=sorted(PAKETE), default=None)
    ap.add_argument("--aus", default="osm_aus")
    ap.add_argument("--pins", action="store_true")
    ap.add_argument("--pruefen", metavar="AUS")
    ap.add_argument("--locker", action="store_true", help="--pruefen ohne Mindestzahlen (Test mit kleinen Daten)")
    ap.add_argument("--eintragen", metavar="PINS")
    a = ap.parse_args()
    if a.holen:
        holen(a.holen)
    if a.auszug:
        os.makedirs(a.roh, exist_ok=True)
        import shutil
        nm = os.path.basename(a.auszug)
        shutil.copyfile(a.auszug, os.path.join(a.roh, nm))
        json.dump({"datum": a.datum or time.strftime("%Y-%m-%d"), "quelle": "eigener Auszug (OpenStreetMap)", "dateien": [nm]},
                  open(os.path.join(a.roh, "holen.json"), "w", encoding="utf-8"))
    if a.bauen:
        bauen(a.bauen, a.aus, a.paket)
    if a.pins:
        pins(a.aus)
    if a.pruefen:
        if pruefen(a.pruefen, strikt=not a.locker):
            sys.exit(1)
    if a.eintragen:
        eintragen(a.eintragen)


if __name__ == "__main__":
    main()
