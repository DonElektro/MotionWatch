#!/usr/bin/env python3
"""Druckplatte zusammenstellen (real-spezialteile, Besitzer 13.12.2026): Teile (STL, schon in Druck-Lage) auf das Bett des Bambu X2D
verteilen und als 3MF schreiben. EINE Quelle für MoveEye und das Werkzeug: werkzeuge/werkstatt_unterlagen.py legt diesen Text als
Literal WP_PACKEN_PY in quelle/639ve_daten_unterlagen.py, MoveEye (Teil 639we) führt ihn mit zd_exec aus. Nur numpy + Standardbibliothek.

Besitzer: «Ich möchte ausserdem noch eine Funktion haben, bei der ich verschiedene Teile auswählen kann und mir dann diese auf eine
Druckplatte zu verteilen»; Drucker «x2D» (256 × 256 × 260, beide Düsen 235,5 × 256 × 256).
  * Bett: X 235,5 mm (passt für beide Düsen) × Y 256 mm, Rand 5 mm, Abstand zwischen Teilen 4 mm, Höhe höchstens 256 mm.
  * Verteilen: Reihen (Regale) nach Tiefe sortiert; ein Teil wird um 90° gedreht, wenn es so besser passt; passt es nicht mehr,
    kommt eine weitere Platte. Ein Teil, das allein nicht aufs Bett passt, steht in «zu_gross».
  * Ganzes Bett einer Düse (real-v7-beta2, 15.12.2026: Regenhaube 42 ist 249 × 232 mm): ein Teil, das nicht in die Fläche beider Düsen
    passt, wohl aber auf das ganze Bett 256 × 256 (Rand 2 mm, Höhe bis 260 mm), kommt allein auf eine eigene Platte (Mitte des Betts)
    und steht in «eine_duese».
  * die belegte Fläche jeder Platte steht in der Mitte des Betts.
  * 3MF: pro Teil ein Objekt (Netz einmal), pro Kopie ein Eintrag mit Verschiebung / Drehung; Einheit mm.

    python3 werkzeuge/platte_packen.py AUS.3mf TEIL.stl[:MENGE] …     # von Hand (eine Platte; mehrere: AUS_1.3mf, AUS_2.3mf …)
"""
import io
import struct
import zipfile

WP_BETT = (235.5, 256.0)     # X × Y, mm (X2D, beide Düsen)
WP_HOEHE = 256.0
WP_RAND = 5.0
WP_ABSTAND = 4.0
WP_BETT_EINS = (256.0, 256.0)    # X2D mit einer Düse: das ganze Bett (nur für Teile, die sonst nicht passen)
WP_RAND_EINS = 2.0
WP_HOEHE_EINS = 260.0


def wp_stl_lesen(b):
    """STL (binär oder Text) -> numpy-Array (N, 3, 3) float64"""
    import numpy as np
    if len(b) >= 84:
        n = struct.unpack("<I", b[80:84])[0]
        if 84 + 50 * n == len(b):
            a = np.frombuffer(b, dtype=np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("c", "<u2")]), count=n, offset=84)
            return a["v"].astype(np.float64)
    vs = []
    for ln in b.decode("ascii", "replace").splitlines():
        p = ln.split()
        if len(p) == 4 and p[0] == "vertex":
            vs.append([float(x) for x in p[1:]])
    if not vs or len(vs) % 3:
        raise ValueError("keine STL")
    return np.array(vs, dtype=np.float64).reshape(-1, 3, 3)


def wp_verteilen(teile, bett=WP_BETT, rand=WP_RAND, abstand=WP_ABSTAND, hoehe=WP_HOEHE):
    """teile: [{"name", "tri" (N,3,3), "menge"}] -> {"platten": [[{name, i, x, y, dreh, w, h}]], "zu_gross": [name]}
    x / y = untere linke Ecke des Umrisses auf dem Bett (mm), dreh = 0 | 90"""
    nx, ny = bett[0] - 2 * rand, bett[1] - 2 * rand
    stueck, zu_gross, einzeln, eine_duese = [], [], [], []
    ex, ey = WP_BETT_EINS[0] - 2 * WP_RAND_EINS, WP_BETT_EINS[1] - 2 * WP_RAND_EINS
    for i, t in enumerate(teile):
        lo, hi = t["tri"].reshape(-1, 3).min(0), t["tri"].reshape(-1, 3).max(0)
        w, h, z = hi - lo
        ok0, ok90 = w <= nx and h <= ny, h <= nx and w <= ny
        if z > hoehe or not (ok0 or ok90):
            e0, e90 = w <= ex and h <= ey, h <= ex and w <= ey
            if tuple(bett) == tuple(WP_BETT) and z <= WP_HOEHE_EINS and (e0 or e90):   # allein aufs ganze Bett einer Düse
                dreh = 0 if e0 else 90
                ww, hh = (h, w) if dreh else (w, h)
                for _k in range(max(1, int(t.get("menge", 1)))):
                    einzeln.append([{"name": t["name"], "i": i, "dreh": dreh, "w": float(ww), "h": float(hh),
                                     "x": round(float(WP_BETT_EINS[0] - ww) / 2, 3), "y": round(float(WP_BETT_EINS[1] - hh) / 2, 3)}])
                eine_duese.append(t["name"])
                continue
            zu_gross.append(t["name"])
            continue
        dreh = 90 if (not ok0 or (ok90 and h > w and h <= nx)) else 0      # long side along X (rows)
        ww, hh = (h, w) if dreh else (w, h)
        for _k in range(max(1, int(t.get("menge", 1)))):
            stueck.append({"name": t["name"], "i": i, "dreh": dreh, "w": float(ww), "h": float(hh)})
    stueck.sort(key=lambda s: (-s["h"], -s["w"]))
    platten = []
    for s in stueck:
        gesetzt = False
        for pl in platten:                                 # first fit: a row with room, else a new row on this plate
            for r in pl["reihen"]:
                if s["h"] <= r["h"] + 1e-9 and r["x"] + s["w"] <= nx + 1e-9:
                    s.update(x=rand + r["x"], y=rand + r["y"]); r["x"] += s["w"] + abstand; pl["teile"].append(s); gesetzt = True
                    break
            if gesetzt:
                break
            y = (pl["reihen"][-1]["y"] + pl["reihen"][-1]["h"] + abstand) if pl["reihen"] else 0.0
            if y + s["h"] <= ny + 1e-9:
                pl["reihen"].append({"y": y, "h": s["h"], "x": s["w"] + abstand})
                s.update(x=rand, y=rand + y); pl["teile"].append(s); gesetzt = True
                break
        if not gesetzt:
            platten.append({"reihen": [{"y": 0.0, "h": s["h"], "x": s["w"] + abstand}], "teile": [dict(s, x=rand, y=rand)]})
            continue
    for p in platten:                                      # the group in the middle of the bed (better for the first layer)
        dx = (nx - (max(s["x"] + s["w"] for s in p["teile"]) - rand)) / 2
        dy = (ny - (max(s["y"] + s["h"] for s in p["teile"]) - rand)) / 2
        for s in p["teile"]:
            s["x"] = round(s["x"] + dx, 3)
            s["y"] = round(s["y"] + dy, 3)
    return {"platten": [p["teile"] for p in platten] + einzeln, "zu_gross": zu_gross, "eine_duese": eine_duese}


def wp_3mf(teile, platte):
    """eine Platte (Liste aus wp_verteilen) -> 3MF (bytes)"""
    import numpy as np
    objs, items = [], []
    benutzt = sorted({s["i"] for s in platte})
    oid = {}
    for k, i in enumerate(benutzt, 1):
        tri = teile[i]["tri"]
        lo = tri.reshape(-1, 3).min(0)
        v = np.round((tri.reshape(-1, 3) - lo) * 1000).astype(np.int64)        # at 0 / 0 / 0, µm grid for merging the corners
        uv, inv = np.unique(v, axis=0, return_inverse=True)
        f = inv.reshape(-1, 3)
        f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]
        vx = "".join('<vertex x="%.3f" y="%.3f" z="%.3f"/>' % (a / 1000, b_ / 1000, c / 1000) for a, b_, c in uv)
        tx = "".join('<triangle v1="%d" v2="%d" v3="%d"/>' % tuple(r) for r in f)
        nm = str(teile[i]["name"]).replace("&", "&amp;").replace("<", "&lt;").replace('"', "&quot;")
        objs.append('<object id="%d" type="model" name="%s"><mesh><vertices>%s</vertices><triangles>%s</triangles></mesh></object>' % (k, nm, vx, tx))
        oid[i] = k
    for s in platte:
        if s["dreh"]:                                      # 90° about Z: x' = -y, y' = x; then the outline back to x / y
            m = "0 1 0 -1 0 0 0 0 1 %.3f %.3f 0" % (s["x"] + s["w"], s["y"])
        else:
            m = "1 0 0 0 1 0 0 0 1 %.3f %.3f 0" % (s["x"], s["y"])
        items.append('<item objectid="%d" transform="%s"/>' % (oid[s["i"]], m))
    model = ('<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="de-CH" '
             'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02"><metadata name="Application">MoveEye Werkstatt</metadata>'
             '<resources>%s</resources><build>%s</build></model>' % ("".join(objs), "".join(items)))
    out = io.BytesIO()

    def w(z, n, s):                                        # fixed date: the same parts give the same bytes (checksum in the data)
        zi = zipfile.ZipInfo(n, (2026, 1, 1, 0, 0, 0))
        zi.compress_type = zipfile.ZIP_DEFLATED
        z.writestr(zi, s)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        w(z, "[Content_Types].xml", '<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
                   '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
                   '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
        w(z, "_rels/.rels", '<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                   '<Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
        w(z, "3D/3dmodel.model", model)
    return out.getvalue()


def wp_paket(teile, name="MoveEye_Platte"):
    """teile -> (bytes, Dateiname, Bericht): eine Platte = .3mf, mehrere = .zip mit Platte_1.3mf …"""
    r = wp_verteilen(teile)
    pl = r["platten"]
    info = {"platten": len(pl), "teile": sum(len(p) for p in pl), "zu_gross": r["zu_gross"], "eine_duese": r.get("eine_duese") or []}
    if not pl:
        return None, "", info
    if len(pl) == 1:
        return wp_3mf(teile, pl[0]), name + "_X2D.3mf", info
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_STORED) as z:
        for k, p in enumerate(pl, 1):
            z.writestr(zipfile.ZipInfo("%s_X2D_Platte_%d.3mf" % (name, k), (2026, 1, 1, 0, 0, 0)), wp_3mf(teile, p))
    return out.getvalue(), name + "_X2D_%d_Platten.zip" % len(pl), info


if __name__ == "__main__":
    import os
    import sys
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    tt = []
    for a in sys.argv[2:]:
        p, _, m = a.partition(":")
        tt.append({"name": os.path.splitext(os.path.basename(p))[0], "tri": wp_stl_lesen(open(p, "rb").read()), "menge": int(m or 1)})
    b, fn, info = wp_paket(tt, os.path.splitext(os.path.basename(sys.argv[1]))[0])
    open(sys.argv[1] if fn.endswith(".3mf") else os.path.splitext(sys.argv[1])[0] + ".zip", "wb").write(b)
    print(info)
