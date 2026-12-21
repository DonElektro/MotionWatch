#!/usr/bin/env python3
"""MoveEye: builds the «swisstopo-Karte» (idea 32 of the owner, 21.12.2026: «Karte im echten swisstopo-App-Look»; part 639zzq).

Three release assets at the tag «swisstopo-N» (never in the Git repository), workflow «swisstopo-Karte»:

  swisstopo-web-N.zip       the style ch.swisstopo.basemap.vt of swisstopo, prepared for MoveEye: the two sources renamed to
                            «swisstopo» (ch.swisstopo.base.vt) and «swissrelief» (ch.swisstopo.relief.vt), every other source
                            and its layers left out (logged in karte.json «entfernt»), the fonts mapped to Noto Sans of the
                            offline map (the swisstopo fonts are not free to pass on), the sprites (symbols) of the style,
                            karte.json (tag, sources, date, osm = the data also credit OpenStreetMap) and LIZENZEN.txt
  swisstopo-ch-N.pmtiles    ch.swisstopo.base.vt (MBTiles of swisstopo -> PMTiles v3 with `pmtiles convert`)
  swissrelief-ch-N.pmtiles  ch.swisstopo.relief.vt (likewise)

A file that would be 2 GiB or larger (GitHub's limit per release file) is cut to Switzerland (`pmtiles extract --region
schweiz.geojson`) and, if still too large, to a lower zoom level (14, 13, 12) - every step is written to swisstopo.json and the
pins (INFO lines). Licence: swisstopo geodata are free to use with the source named («© swisstopo»); commercial use only with
the permission of swisstopo (MoveEye is published free of charge - owner 21.12.2026).

  python3 -I werkzeuge/karten/swisstopo.py --holen --aus OUT                       # style, sprites, the two MBTiles (internet)
  python3 -I werkzeuge/karten/swisstopo.py --umwandeln --aus OUT --pmtiles BIN [--maxzoom auto|14|13|12]
  python3 -I werkzeuge/karten/swisstopo.py --web --aus OUT                         # swisstopo-web-N.zip (from OUT/roh)
  python3 -I werkzeuge/karten/swisstopo.py --pins --aus OUT                        # OUT/pins.txt
  python3 -I werkzeuge/karten/swisstopo.py --eintragen OUT/pins.txt                # KS_FILES in quelle/639zzq_offline_karten.py
"""
import argparse
import copy
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.request
import zipfile

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HIER))
TAG = "swisstopo-1"
N = TAG.split("-")[1]
ROLLEN = ("swweb", "swbase", "swrelief")
MUSTER = {"swweb": "swisstopo-web-%s.zip", "swbase": "swisstopo-ch-%s.pmtiles", "swrelief": "swissrelief-ch-%s.pmtiles"}
NAMEN = {r: MUSTER[r] % N for r in ROLLEN}
QUELLE_TEIL = os.path.join(REPO, "quelle", "639zzq_offline_karten.py")
STIL_URL = "https://vectortiles.geo.admin.ch/styles/ch.swisstopo.basemap.vt/style.json"
MBTILES = {   # role -> (tile set in the style, download)
    "swbase": ("ch.swisstopo.base.vt", "https://vectortiles.geo.admin.ch/tiles/ch.swisstopo.base.vt/v1.0.0/ch.swisstopo.base.vt.mbtiles"),
    "swrelief": ("ch.swisstopo.relief.vt", "https://vectortiles.geo.admin.ch/tiles/ch.swisstopo.relief.vt/v1.0.0/ch.swisstopo.relief.vt.mbtiles"),
}
QUELLNAME = {"swbase": "swisstopo", "swrelief": "swissrelief"}       # the source names in the prepared style (639zzq reads them)
FONTS = ("Noto Sans Regular", "Noto Sans Medium", "Noto Sans Italic")   # what karte-web-N.zip of the offline map has (paket.FONTS)
GRENZE = 2147483648 - 16 * 1024 * 1024                            # GitHub: under 2 GiB per release file (with a margin)
FIX_TIME = (1980, 1, 1, 0, 0, 0)
UA = {"User-Agent": "MoveEye-Kartenbau"}
EXPR = {"literal", "get", "step", "match", "case", "coalesce", "zoom", "interpolate", "linear", "exponential", "concat", "to-string",
        "has", "==", "!=", "all", "any", "format", "image"}


def log(*a):
    print(*a, flush=True)


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def holen_klein(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r:
        return r.read(), dict(r.headers)


def holen_gross(url, ziel):
    """a large file with curl (resume, retries); returns the Last-Modified of the server"""
    subprocess.run(["curl", "-fSL", "-R", "-C", "-", "--retry", "8", "--retry-all-errors", "--connect-timeout", "30", "-A", UA["User-Agent"],
                    "-o", ziel, url], check=True)
    hd = subprocess.run(["curl", "-sSI", "-L", "-A", UA["User-Agent"], url], capture_output=True, text=True).stdout
    m = re.findall(r"(?im)^last-modified:\s*(.+?)\s*$", hd)
    return m[-1] if m else ""


# ---- the style ----------------------------------------------------------------------------------------------------------------------
def schrift(name):
    """a swisstopo font -> the Noto Sans of the offline map (bold / medium -> Medium, italic -> Italic, else Regular)"""
    n = str(name).lower()
    if "italic" in n or "oblique" in n:
        return FONTS[2]
    if any(w in n for w in ("bold", "medium", "heavy", "black", "semibold", "demi")):
        return FONTS[1]
    return FONTS[0]


def _schriften(v):
    """every font name in a text-font value (array of names, ["literal", [...]], or an expression with such arrays)"""
    if isinstance(v, list):
        if v and all(isinstance(x, str) for x in v) and v[0] not in EXPR:
            out = []
            for x in v:
                y = schrift(x)
                if y not in out:
                    out.append(y)
            return out
        return [_schriften(x) for x in v]
    return v


def _namen(v):
    """the font names in a (mapped) text-font value"""
    if isinstance(v, str):
        return [] if v in EXPR else [v]
    return [n for x in v for n in _namen(x)] if isinstance(v, list) else []


def rolle_der_quelle(src):
    """which tile set a source of the style uses (its url / tiles), or None"""
    t = json.dumps({k: src.get(k) for k in ("url", "tiles")})
    for r, (ts, _u) in MBTILES.items():
        if ts in t:
            return r
    return None


def stil_umbauen(stil):
    """(style for MoveEye, info): sources renamed, others left out with their layers, fonts Noto Sans, glyphs / sprite relative"""
    s = copy.deepcopy(stil)
    if not isinstance(s.get("sources"), dict) or not isinstance(s.get("layers"), list):
        raise ValueError("kein MapLibre-Stil")
    neu, umbenannt, entfernt, osm = {}, {}, [], False
    for k, src in s["sources"].items():
        r = rolle_der_quelle(src) if src.get("type") == "vector" else None
        osm = osm or "openstreetmap" in str(src.get("attribution") or "").lower()
        if r and QUELLNAME[r] not in neu:
            q = {kk: vv for kk, vv in src.items() if kk not in ("url", "tiles", "attribution")}
            q["tiles"] = []                                 # MoveEye fills in its own address (639zzq, K.styleOf)
            neu[QUELLNAME[r]] = q
            umbenannt[k] = QUELLNAME[r]
        else:
            entfernt.append(k)
    if "swisstopo" not in neu:
        raise ValueError("der Stil hat keine Quelle ch.swisstopo.base.vt")
    layers, weg = [], []
    for l in s["layers"]:
        q = l.get("source")
        if q is not None and q not in umbenannt:
            weg.append(l.get("id"))
            continue
        if q is not None:
            l["source"] = umbenannt[q]
        lay = l.get("layout") or {}
        if "text-font" in lay:
            lay["text-font"] = _schriften(lay["text-font"])
        layers.append(l)
    s["sources"], s["layers"] = neu, layers
    if isinstance(s.get("terrain"), dict) and s["terrain"].get("source") not in neu:
        s.pop("terrain")
    s["glyphs"] = "fonts/{fontstack}/{range}.pbf"
    sprites = []
    if isinstance(s.get("sprite"), list):
        sprites = [(str(x.get("id") or "default"), x.get("url")) for x in s["sprite"] if isinstance(x, dict) and x.get("url")]
        s["sprite"] = [{"id": i, "url": "sprites/" + re.sub(r"[^A-Za-z0-9_-]", "_", i)} for i, _u in sprites]
    elif s.get("sprite"):
        sprites = [("sprite", s["sprite"])]
        s["sprite"] = "sprites/sprite"
    info = {"umbenannt": umbenannt, "entfernt": entfernt, "ebenen_weg": weg, "ebenen": len(layers), "osm": osm,
            "schriften": sorted({f for l in layers for f in _namen((l.get("layout") or {}).get("text-font", [])) if f in FONTS})}
    return s, info, sprites


# ---- steps ----------------------------------------------------------------------------------------------------------------------------
def schritt_holen(aus):
    roh = os.path.join(aus, "roh")
    os.makedirs(os.path.join(roh, "sprites"), exist_ok=True)
    b, h = holen_klein(STIL_URL)
    with open(os.path.join(roh, "style_swisstopo.json"), "wb") as f:
        f.write(b)
    stil = json.loads(b)
    _neu, info, sprites = stil_umbauen(stil)
    for i, u in sprites:
        n = re.sub(r"[^A-Za-z0-9_-]", "_", i)
        for suf in (".json", ".png", "@2x.json", "@2x.png"):
            try:
                d, _h = holen_klein(u + suf)
            except Exception as e:                          # @2x is optional
                if "@2x" in suf:
                    log("  Symbol %s%s fehlt (%s)" % (u, suf, e)); continue
                raise
            with open(os.path.join(roh, "sprites", n + suf), "wb") as f:
                f.write(d)
    mess = {"stil": STIL_URL, "stil_datum": h.get("Last-Modified", ""), "info": info}
    for r, (_ts, u) in MBTILES.items():
        z = os.path.join(roh, r + ".mbtiles")
        log("hole", u)
        mess[r] = {"quelle": u, "datum": holen_gross(u, z), "mbtiles": os.path.getsize(z), "attribution": mbtiles_attr(z)}
        log("  %s: %.1f MB (Stand %s)" % (r, mess[r]["mbtiles"] / 1e6, mess[r]["datum"]))
    with open(os.path.join(aus, "swisstopo.json"), "w") as f:
        json.dump(mess, f, indent=1, sort_keys=True)
    return mess


def mbtiles_attr(p):
    """the attribution in the metadata of an MBTiles file («© swisstopo»)"""
    import sqlite3
    c = sqlite3.connect("file:" + p + "?mode=ro", uri=True)
    try:
        r = c.execute("SELECT value FROM metadata WHERE name = 'attribution'").fetchone()
        return r[0] if r else ""
    finally:
        c.close()


def header_json(tool, p):
    return json.loads(subprocess.run([tool, "show", "--header-json", p], check=True, capture_output=True).stdout.decode())


def schritt_umwandeln(aus, tool, maxzoom="auto"):
    roh = os.path.join(aus, "roh")
    mj = os.path.join(aus, "swisstopo.json")
    mess = json.load(open(mj)) if os.path.isfile(mj) else {}
    region = os.path.join(HIER, "schweiz.geojson")
    for r in ("swbase", "swrelief"):
        src = os.path.join(roh, r + ".mbtiles")
        ziel = os.path.join(aus, NAMEN[r])
        voll = os.path.join(roh, r + ".pmtiles")
        subprocess.run([tool, "convert", src, voll], check=True)
        m = mess.setdefault(r, {})
        m["pmtiles"] = os.path.getsize(voll)
        m["header"] = header_json(tool, voll)
        wahl, cur = "ganz", voll
        zs = [int(maxzoom)] if maxzoom != "auto" else []
        if zs or os.path.getsize(cur) >= GRENZE:
            ch = os.path.join(roh, r + "-ch.pmtiles")
            subprocess.run([tool, "extract", voll, ch, "--region=" + region] + (["--maxzoom=%d" % zs[0]] if zs else []), check=True)
            m["schweiz"] = os.path.getsize(ch)
            wahl, cur = "schweiz" + ("-z%d" % zs[0] if zs else ""), ch
            for z in ([] if zs else (14, 13, 12)):
                if os.path.getsize(cur) < GRENZE:
                    break
                zp = os.path.join(roh, "%s-ch-z%d.pmtiles" % (r, z))
                subprocess.run([tool, "extract", ch, zp, "--maxzoom=%d" % z], check=True)
                m["schweiz_z%d" % z] = os.path.getsize(zp)
                wahl, cur = "schweiz-z%d" % z, zp
        if os.path.getsize(cur) >= GRENZE:
            sys.exit("%s: auch zugeschnitten %.2f GB - zu gross für GitHub" % (r, os.path.getsize(cur) / 1e9))
        shutil.copyfile(cur, ziel)
        subprocess.run([tool, "verify", ziel], check=True)
        m["wahl"], m["groesse"] = wahl, os.path.getsize(ziel)
        log("%s: PMTiles %.1f MB, gewählt %s -> %.1f MB" % (r, m["pmtiles"] / 1e6, wahl, m["groesse"] / 1e6))
    with open(mj, "w") as f:
        json.dump(mess, f, indent=1, sort_keys=True)
    return mess


LIZENZ = """swisstopo-Karte für MoveEye (Teil 639zzq, Paket {tag})
=====================================================

Stil, Symbole und Kartendaten: © swisstopo (Bundesamt für Landestopografie)
  Stil:    {stil}
  Daten:   {daten}
  Stand:   {stand}
Die Geodaten von swisstopo sind frei nutzbar, die Quelle muss angegeben werden («© swisstopo»). Kommerzielle Nutzung
nur nach den Bedingungen von swisstopo (Erlaubnis); MoveEye wird kostenlos veröffentlicht.
{osm}
Für MoveEye angepasst (werkzeuge/karten/swisstopo.py): Quellen umbenannt, nicht enthaltene Quellen und ihre Ebenen
weggelassen ({entfernt}), Schriften durch Noto Sans ersetzt (SIL Open Font License 1.1, aus dem Web-Paket der
Offline-Karte; die Schriften von swisstopo werden nicht weitergegeben).
"""


def schritt_web(aus):
    roh = os.path.join(aus, "roh")
    stil = json.load(open(os.path.join(roh, "style_swisstopo.json"), encoding="utf-8"))
    neu, info, _sp = stil_umbauen(stil)
    mj = os.path.join(aus, "swisstopo.json")
    mess = json.load(open(mj)) if os.path.isfile(mj) else {}
    stand = ", ".join("%s %s" % (MBTILES[r][0], (mess.get(r) or {}).get("datum", "?")) for r in ("swbase", "swrelief"))
    osm = info["osm"] or any("openstreetmap" in str((mess.get(r) or {}).get("attribution", "")).lower() for r in MBTILES)
    info["osm"] = osm
    man = {"tag": TAG, "stil": STIL_URL, "daten": {r: MBTILES[r][1] for r in MBTILES}, "stand": stand, "osm": osm,
           "entfernt": info["entfernt"], "ebenen_weg": len(info["ebenen_weg"]), "schriften": info["schriften"]}
    dateien = {"style.json": json.dumps(neu, ensure_ascii=False, separators=(",", ":"), sort_keys=True).encode(),
               "karte.json": json.dumps(man, ensure_ascii=False, indent=1, sort_keys=True).encode(),
               "LIZENZEN.txt": LIZENZ.format(tag=TAG, stil=STIL_URL, daten=", ".join(MBTILES[r][1] for r in MBTILES), stand=stand,
                                             entfernt=", ".join(info["entfernt"]) or "keine",
                                             osm="Teile der Daten: © OpenStreetMap-Mitwirkende (ODbL).\n" if info["osm"] else "").encode()}
    sd = os.path.join(roh, "sprites")
    for n in sorted(os.listdir(sd)) if os.path.isdir(sd) else []:
        dateien["sprites/" + n] = open(os.path.join(sd, n), "rb").read()
    ziel = os.path.join(aus, NAMEN["swweb"])
    with zipfile.ZipFile(ziel, "w", zipfile.ZIP_DEFLATED) as z:
        for n in sorted(dateien):
            zi = zipfile.ZipInfo(n, FIX_TIME); zi.compress_type = zipfile.ZIP_DEFLATED; zi.external_attr = 0o644 << 16
            z.writestr(zi, dateien[n])
    log("web: %s %d Bytes, %d Dateien, Quellen %s, weggelassen %s, Schriften %s" % (ziel, os.path.getsize(ziel), len(dateien),
        info["umbenannt"], info["entfernt"], info["schriften"]))
    return ziel


def pins(aus):
    zeilen = []
    for r in ROLLEN:
        p = os.path.join(aus, NAMEN[r])
        if not os.path.isfile(p):
            sys.exit("fehlt: " + p)
        unp = 0
        if r == "swweb":
            with zipfile.ZipFile(p) as z:
                unp = sum(i.file_size for i in z.infolist())
        zeilen.append("PIN %s name=%s size=%d sha256=%s unpacked=%d tag=%s" % (r, NAMEN[r], os.path.getsize(p), sha256(p), unp, TAG))
    mj = os.path.join(aus, "swisstopo.json")
    if os.path.isfile(mj):
        m = json.load(open(mj))
        for r in ("swbase", "swrelief"):
            x = m.get(r) or {}
            zeilen.append("INFO %s mbtiles=%s pmtiles=%s wahl=%s datum=%s" % (r, x.get("mbtiles"), x.get("pmtiles"), x.get("wahl"),
                                                                               str(x.get("datum", "")).replace(" ", "_")))
    t = "\n".join(zeilen) + "\n"
    with open(os.path.join(aus, "pins.txt"), "w") as f:
        f.write(t)
    log(t)
    return t


def eintragen(pins_txt, teil=QUELLE_TEIL):
    src = open(teil, encoding="utf-8").read()
    t = open(pins_txt, encoding="utf-8").read()
    got = set()
    for m in re.finditer(r"^PIN (sw\w+) name=(\S+) size=(\d+) sha256=([0-9a-f]{64}) unpacked=(\d+) tag=(swisstopo-\d+)", t, re.M):
        r, name, size, sha, unp, tag = m.groups()
        if tag != TAG:
            sys.exit("pins.txt: Tag %s, erwartet %s" % (tag, TAG))
        neu = '"%s": {"name": "%s", "size": %s, "sha256": "%s", "unpacked": %s}' % (r, name, size, sha, unp)
        src, n = re.subn(r'"%s": \{"name": "[^"]*", "size": \d+, "sha256": "[0-9a-f]*", "unpacked": \d+\}' % r, neu, src)
        if n != 1:
            sys.exit("KS_FILES[%s] nicht genau einmal gefunden" % r)
        got.add(r)
    if got != set(ROLLEN):
        sys.exit("pins.txt: nicht alle Dateien (%s)" % ", ".join(sorted(got)))
    src, n = re.subn(r'^KS_TAG = "[^"]*"', 'KS_TAG = "%s"' % TAG, src, flags=re.M)
    if n != 1:
        sys.exit("KS_TAG nicht genau einmal gefunden")
    open(teil, "w", encoding="utf-8").write(src)
    log("eingetragen:", teil)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--aus")
    ap.add_argument("--holen", action="store_true")
    ap.add_argument("--umwandeln", action="store_true")
    ap.add_argument("--web", action="store_true")
    ap.add_argument("--pins", action="store_true")
    ap.add_argument("--eintragen")
    ap.add_argument("--pmtiles", default="pmtiles")
    ap.add_argument("--maxzoom", default="auto", choices=("auto", "14", "13", "12"))
    a = ap.parse_args()
    if a.eintragen:
        eintragen(a.eintragen); return
    if not a.aus:
        ap.error("--aus fehlt")
    os.makedirs(a.aus, exist_ok=True)
    if a.holen:
        schritt_holen(a.aus)
    if a.umwandeln:
        schritt_umwandeln(a.aus, a.pmtiles, a.maxzoom)
    if a.web:
        schritt_web(a.aus)
    if a.pins:
        pins(a.aus)


if __name__ == "__main__":
    main()
