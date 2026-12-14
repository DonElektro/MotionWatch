"""Modelle und 3MF-Dateien: STL lesen, Modell in die X2D-Vorlage setzen, Ergebnis des Slicers lesen und G-Code prüfen.

Aufbau einer Bambu-3MF (öffentlich, z. B. in jeder von Bambu Studio gespeicherten Datei sichtbar):
  3D/3dmodel.model                 Modelle (3MF-Kern, Namensraum .../3dmanufacturing/core/2015/02)
  Metadata/project_settings.config alle Einstellungen (Drucker, Prozess, Filamente) als JSON
  Metadata/model_settings.config   Objekte -> Extruder, Platten
nach dem Slicen zusätzlich:
  Metadata/plate_N.gcode           G-Code der Platte N
  Metadata/slice_info.config       Druckzeit («prediction», s), Gewicht, Filamente, Warnungen
  Metadata/plate_N.png             Vorschaubild der Platte
"""
import io
import json
import re
import struct
import xml.etree.ElementTree as ET
import zipfile

NS_3MF = "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"


class ModellFehler(Exception):
    pass


# ---------------------------------------------------------------------------------------------------------------- Netze
def stl_lesen(daten):
    """STL (binär oder ASCII) -> (punkte [(x,y,z)], dreiecke [(a,b,c)]) mit zusammengelegten gleichen Punkten"""
    dreiecke_roh = []
    if len(daten) >= 84:
        n = struct.unpack("<I", daten[80:84])[0]
        if 84 + 50 * n == len(daten):
            for i in range(n):
                o = 84 + 50 * i + 12
                v = struct.unpack("<9f", daten[o:o + 36])
                dreiecke_roh.append((v[0:3], v[3:6], v[6:9]))
    if not dreiecke_roh:
        text = daten.decode("utf-8", "ignore")
        if "facet" not in text:
            raise ModellFehler("keine gültige STL-Datei")
        pk = [tuple(float(x) for x in m.groups()) for m in
              re.finditer(r"vertex\s+(\S+)\s+(\S+)\s+(\S+)", text)]
        dreiecke_roh = [tuple(pk[i:i + 3]) for i in range(0, len(pk) - 2, 3)]
    if not dreiecke_roh:
        raise ModellFehler("STL ohne Dreiecke")
    index, punkte, dreiecke = {}, [], []
    for tri in dreiecke_roh:
        ids = []
        for p in tri:
            k = (round(p[0], 5), round(p[1], 5), round(p[2], 5))
            if k not in index:
                index[k] = len(punkte)
                punkte.append(k)
            ids.append(index[k])
        if len(set(ids)) == 3:
            dreiecke.append(tuple(ids))
    return punkte, dreiecke


NS_PROD = "http://schemas.microsoft.com/3dmanufacturing/production/2015/06"
EINHEIT = {"micron": 0.001, "millimeter": 1.0, "centimeter": 10.0, "meter": 1000.0, "inch": 25.4, "foot": 304.8}


def _matrix(text):
    """3MF-Transform «m00 m01 m02 m10 m11 m12 m20 m21 m22 m30 m31 m32» -> 12 Zahlen (fehlt = Einheitsmatrix)"""
    if not text:
        return (1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0)
    w = [float(x) for x in text.split()]
    return tuple(w) if len(w) == 12 else (1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0)


def _mal(a, b):
    """erst a, dann b (Zeilenvektor-Schreibweise des 3MF: p' = p · a · b)"""
    A = [list(a[0:3]) + [0], list(a[3:6]) + [0], list(a[6:9]) + [0], list(a[9:12]) + [1]]
    B = [list(b[0:3]) + [0], list(b[3:6]) + [0], list(b[6:9]) + [0], list(b[9:12]) + [1]]
    C = [[sum(A[i][k] * B[k][j] for k in range(4)) for j in range(4)] for i in range(4)]
    return tuple(C[0][:3] + C[1][:3] + C[2][:3] + C[3][:3])


def _anwenden(m, punkte):
    return [(x * m[0] + y * m[3] + z * m[6] + m[9], x * m[1] + y * m[4] + z * m[7] + m[10],
             x * m[2] + y * m[5] + z * m[8] + m[11]) for x, y, z in punkte]


def netze_aus_3mf(daten):
    """3MF -> Liste von Netzen, je Teil auf der Platte (Build-Item) eines, MIT Drehung/Lage aus dem 3MF (Bauteile und
    Dateien der Production-Erweiterung, z. B. 3D/Objects/object_1.model bei Bambu-Projekten) - die Druckausrichtung bleibt."""
    with zipfile.ZipFile(io.BytesIO(daten)) as z:
        namen = set(z.namelist())
        dateien = {}

        def datei(pfad):
            pfad = pfad.lstrip("/")
            if pfad not in dateien:
                if pfad not in namen:
                    raise ModellFehler("3MF: %s fehlt" % pfad)
                root = ET.fromstring(z.read(pfad))
                faktor = EINHEIT.get(root.get("unit") or "millimeter", 1.0)
                objekte = {}
                for o in root.iter("{%s}object" % NS_3MF):
                    objekte[o.get("id")] = o
                dateien[pfad] = (root, objekte, faktor)
            return dateien[pfad]

        def objekt_netz(pfad, oid, m, tiefe=0):
            if tiefe > 8:
                raise ModellFehler("3MF: Bauteile zu tief verschachtelt")
            root, objekte, faktor = datei(pfad)
            o = objekte.get(oid)
            if o is None:
                raise ModellFehler("3MF: Objekt %s fehlt in %s" % (oid, pfad))
            pk, tr = [], []
            mesh = o.find("{%s}mesh" % NS_3MF)
            if mesh is not None:
                p0 = [(float(v.get("x")) * faktor, float(v.get("y")) * faktor, float(v.get("z")) * faktor)
                      for v in mesh.iter("{%s}vertex" % NS_3MF)]
                pk = _anwenden(m, p0)
                tr = [(int(t.get("v1")), int(t.get("v2")), int(t.get("v3"))) for t in mesh.iter("{%s}triangle" % NS_3MF)]
            comps = o.find("{%s}components" % NS_3MF)
            if comps is not None:
                for c in comps.findall("{%s}component" % NS_3MF):
                    ziel = c.get("{%s}path" % NS_PROD) or pfad
                    cpk, ctr = objekt_netz(ziel, c.get("objectid"), _mal(_matrix(c.get("transform")), m), tiefe + 1)
                    tr += [(a + len(pk), b + len(pk), c_ + len(pk)) for a, b, c_ in ctr]
                    pk += cpk
            return pk, tr

        haupt = "3D/3dmodel.model"
        if haupt not in namen:
            kand = [n for n in namen if n.lower().endswith(".model")]
            if not kand:
                raise ModellFehler("3MF ohne Modell")
            haupt = sorted(kand)[0]
        root, _o, _f = datei(haupt)
        netze = []
        build = root.find("{%s}build" % NS_3MF)
        for it in (build.findall("{%s}item" % NS_3MF) if build is not None else []):
            if it.get("printable") == "0":
                continue
            pk, tr = objekt_netz(it.get("{%s}path" % NS_PROD) or haupt, it.get("objectid"), _matrix(it.get("transform")))
            if pk and tr:
                netze.append((pk, tr))
    if not netze:
        raise ModellFehler("3MF ohne Netz (keine Teile mit Dreiecken)")
    return netze


def netz_masse(punkte):
    """Grundfläche (Breite x, Tiefe y) und Höhe in mm"""
    xs, ys, zs = [p[0] for p in punkte], [p[1] for p in punkte], [p[2] for p in punkte]
    return max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs)


def ist_bambu_projekt(daten):
    try:
        with zipfile.ZipFile(io.BytesIO(daten)) as z:
            return "Metadata/project_settings.config" in z.namelist()
    except zipfile.BadZipFile:
        return False


def _auf_boden(punkte):
    """verschiebt so, dass die Mitte bei x/y = 0 und der tiefste Punkt bei z = 0 liegt; -> (punkte, (dx, dy, dz) Grösse)"""
    xs, ys, zs = [p[0] for p in punkte], [p[1] for p in punkte], [p[2] for p in punkte]
    cx, cy, mz = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, min(zs)
    return [(x - cx, y - cy, z - mz) for x, y, z in punkte], (max(xs) - min(xs), max(ys) - min(ys), max(zs) - mz)


def _netz_xml(punkte, dreiecke):
    v = "".join('<vertex x="%.5g" y="%.5g" z="%.5g"/>' % p for p in punkte)
    t = "".join('<triangle v1="%d" v2="%d" v3="%d"/>' % d for d in dreiecke)
    return "<mesh><vertices>%s</vertices><triangles>%s</triangles></mesh>" % (v, t)


# ---------------------------------------------------------------------------------------------------- Vorlage + Modell
def vorlage_lesen(pfad):
    with open(pfad, "rb") as f:
        daten = f.read()
    try:
        z = zipfile.ZipFile(io.BytesIO(daten))
    except zipfile.BadZipFile:
        raise ModellFehler("Vorlage ist keine 3MF-Datei")
    if "3D/3dmodel.model" not in z.namelist():
        raise ModellFehler("Vorlage: 3D/3dmodel.model fehlt")
    return daten


# Bambu Lab X2D (Datenblatt, Besitzer 13.12.2026: solidprint3d-PDF / engineering.com): Hauptdüse 256 x 256 x 260 mm,
# Hilfsdüse und beide Düsen 235,5 x 256 x 256 mm. Nur Fallback ohne Vorlage - mit Vorlage gelten deren printable_area /
# extruder_printable_area / printable_height. Die LAGE des schmaleren Bereichs (links oder rechts) ist für den X2D NICHT
# geprüft: hier ab x = 0 angenommen.
X2D_GANZ = (0.0, 0.0, 256.0, 256.0)
X2D_BEIDE = (0.0, 0.0, 235.5, 256.0)
X2D_HOEHE_GANZ = 260.0
X2D_HOEHE_BEIDE = 256.0


def _rechteck(poly):
    """«0x0,350x0,…» oder ["0x0", …] -> (x0, y0, x1, y1)"""
    if isinstance(poly, str):
        poly = poly.split(",")
    pts = [tuple(float(x) for x in str(s).strip().split("x")) for s in poly if str(s).strip()]
    return (min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts)) if pts else None


def vorlage_info(daten):
    """Drucker, Düsen, Druckbereich und Filamente aus der Vorlage.
    bereich = Druckbereich für BEIDE Düsen (Schnitt von «extruder_printable_area», beim X2D 235,5 x 256 mm),
    ganz = ganzer «printable_area», sperren = «bed_exclude_area» (als Rechtecke), hoehe = «printable_height»."""
    info = {"drucker": "", "duesen": 0, "filamente": [], "bett": (X2D_GANZ[2], X2D_GANZ[3]), "objekte": 0,
            "bereich": X2D_BEIDE, "ganz": X2D_GANZ, "sperren": [], "hoehe": X2D_HOEHE_BEIDE, "hoehe_ganz": X2D_HOEHE_GANZ,
            "bett_quelle": "Standard X2D"}
    with zipfile.ZipFile(io.BytesIO(daten)) as z:
        if "Metadata/project_settings.config" in z.namelist():
            try:
                ps = json.loads(z.read("Metadata/project_settings.config").decode("utf-8"))
            except ValueError:
                ps = {}
            info["drucker"] = str(ps.get("printer_model") or ps.get("printer_settings_id") or "")
            d = ps.get("nozzle_diameter") or []
            info["duesen"] = len(d) if isinstance(d, list) else 1
            fil = ps.get("filament_settings_id") or []
            info["filamente"] = fil if isinstance(fil, list) else [fil]
            try:
                r = _rechteck(ps.get("printable_area") or [])
                if r:
                    info["ganz"] = info["bereich"] = r
                    info["hoehe"] = info["hoehe_ganz"]
                    info["bett"] = (r[2], r[3])
                    info["bett_quelle"] = "Vorlage"
                ex = ps.get("extruder_printable_area")
                if isinstance(ex, list) and ex and r:
                    for e in ex:
                        er = _rechteck(e)
                        if er:
                            b = info["bereich"]
                            info["bereich"] = (max(b[0], er[0]), max(b[1], er[1]), min(b[2], er[2]), min(b[3], er[3]))
                sp = ps.get("bed_exclude_area")
                if sp:
                    polys = sp if isinstance(sp, list) and sp and "," in str(sp[0]) else [sp]
                    info["sperren"] = [x for x in (_rechteck(p) for p in polys) if x and x[2] > x[0] and x[3] > x[1]]
                h = ps.get("printable_height")
                if h not in (None, ""):
                    info["hoehe"] = info["hoehe_ganz"] = float(h[0] if isinstance(h, list) else h)
                eh = ps.get("extruder_printable_height")
                if isinstance(eh, list) and eh:
                    info["hoehe"] = min(float(x) for x in eh)       # beide Düsen: die kleinere Höhe
                elif "X2D" in info["drucker"].upper():
                    info["hoehe"] = min(info["hoehe"], X2D_HOEHE_BEIDE)   # Datenblatt X2D: beide Düsen 256 mm
            except (ValueError, TypeError, IndexError):
                pass
        modell = z.read("3D/3dmodel.model").decode("utf-8")
        info["objekte"] = len(re.findall(r"<item\b", modell))
    return info


def platte_einsetzen(vorlage, netze, platzierungen):
    """setzt Netze an feste Orte in die Vorlage -> neue 3MF (bytes).
    netze: [(punkte, dreiecke, name)]; platzierungen: [{"netz": i, "x": Mitte x, "y": Mitte y, "gedreht": bool}]
    (gedreht = 90° um die Hochachse: die Druckausrichtung bleibt)."""
    zin = zipfile.ZipFile(io.BytesIO(vorlage))
    modell = zin.read("3D/3dmodel.model").decode("utf-8")
    ids = [int(x) for x in re.findall(r'<object\b[^>]*\bid="(\d+)"', modell)]
    for n in zin.namelist():
        if n.startswith("3D/Objects/") and n.endswith(".model"):
            ids += [int(x) for x in re.findall(r'<object\b[^>]*\bid="(\d+)"', zin.read(n).decode("utf-8", "ignore"))]
    nid = max(ids + [0]) + 1
    gebraucht = sorted({p["netz"] for p in platzierungen})
    oid = {}
    objekte, settings, items = [], [], []
    for k, i in enumerate(gebraucht):
        pk, tr, name = netze[i]
        pk, _g = _auf_boden(pk)
        oid[i] = nid + k
        objekte.append('<object id="%d" type="model">%s</object>' % (oid[i], _netz_xml(pk, tr)))
        settings.append('<object id="%d"><metadata key="name" value="%s"/><metadata key="extruder" value="1"/>'
                        '<part id="1" subtype="normal_part"><metadata key="name" value="%s"/></part></object>'
                        % (oid[i], _xml_text(name), _xml_text(name)))
    for p in platzierungen:
        rot = "0 1 0 -1 0 0 0 0 1" if p.get("gedreht") else "1 0 0 0 1 0 0 0 1"
        items.append('<item objectid="%d" transform="%s %.3f %.3f 0" printable="1"/>' % (oid[p["netz"]], rot, p["x"], p["y"]))
    modell = _einfuegen(modell, "resources", "".join(objekte))
    modell = _einfuegen(modell, "build", "".join(items))
    aus = io.BytesIO()
    with zipfile.ZipFile(aus, "w", zipfile.ZIP_DEFLATED) as zout:
        for it in zin.infolist():
            d = zin.read(it.filename)
            if it.filename == "3D/3dmodel.model":
                d = modell.encode("utf-8")
            elif it.filename == "Metadata/model_settings.config":
                d = _settings_einfuegen(d.decode("utf-8"), "".join(settings)).encode("utf-8")
            elif re.fullmatch(r"Metadata/(plate_\d+\.(gcode|png|json)|slice_info\.config|.*\.md5)", it.filename):
                continue
            zout.writestr(it, d)
        if "Metadata/model_settings.config" not in zin.namelist():
            zout.writestr("Metadata/model_settings.config",
                          '<?xml version="1.0" encoding="UTF-8"?>\n<config>%s</config>\n' % "".join(settings))
    return aus.getvalue()


def modell_einsetzen(vorlage, netze, menge=1, name="Modell"):
    """setzt die Netze (je «menge» Mal) in die Vorlage -> neue 3MF (bytes). Die Platte ordnet danach «--arrange 1» an."""
    menge = max(1, min(int(menge or 1), 50))
    info = vorlage_info(vorlage)
    mx, my = info["bett"][0] / 2, info["bett"][1] / 2
    zin = zipfile.ZipFile(io.BytesIO(vorlage))
    modell = zin.read("3D/3dmodel.model").decode("utf-8")
    ids = [int(x) for x in re.findall(r'<object\b[^>]*\bid="(\d+)"', modell)]
    for n in zin.namelist():                                   # Objekte in 3D/Objects/*.model haben eigene Nummern
        if n.startswith("3D/Objects/") and n.endswith(".model"):
            ids += [int(x) for x in re.findall(r'<object\b[^>]*\bid="(\d+)"', zin.read(n).decode("utf-8", "ignore"))]
    nid = max(ids + [0]) + 1
    objekte, items, settings = [], [], []
    inst = 0
    for i, (pk, tr) in enumerate(netze):
        pk, groesse = _auf_boden(pk)
        oid = nid + i
        objekte.append('<object id="%d" type="model">%s</object>' % (oid, _netz_xml(pk, tr)))
        oname = name if len(netze) == 1 else "%s_%d" % (name, i + 1)
        settings.append('<object id="%d"><metadata key="name" value="%s"/><metadata key="extruder" value="1"/>'
                        '<part id="1" subtype="normal_part"><metadata key="name" value="%s"/></part></object>'
                        % (oid, _xml_text(oname), _xml_text(oname)))
        spalten = min(menge, 5)
        reihen = (menge - 1) // 5 + 1
        for k in range(menge):                             # Raster als Ausgangslage (falls «--arrange» nicht wirkt)
            x = mx + ((k % 5) - (spalten - 1) / 2) * (groesse[0] + 5)
            y = my + ((k // 5) - (reihen - 1) / 2) * (groesse[1] + 5)
            items.append('<item objectid="%d" transform="1 0 0 0 1 0 0 0 1 %.3f %.3f 0" printable="1"/>' % (oid, x, y))
            inst += 1
    modell = _einfuegen(modell, "resources", "".join(objekte))
    modell = _einfuegen(modell, "build", "".join(items))
    aus = io.BytesIO()
    with zipfile.ZipFile(aus, "w", zipfile.ZIP_DEFLATED) as zout:
        for it in zin.infolist():
            d = zin.read(it.filename)
            if it.filename == "3D/3dmodel.model":
                d = modell.encode("utf-8")
            elif it.filename == "Metadata/model_settings.config":
                d = _settings_einfuegen(d.decode("utf-8"), "".join(settings)).encode("utf-8")
            elif re.fullmatch(r"Metadata/(plate_\d+\.(gcode|png|json)|slice_info\.config|.*\.md5)", it.filename):
                continue                                   # alte Slice-Ergebnisse der Vorlage nicht mitnehmen
            zout.writestr(it, d)
        if "Metadata/model_settings.config" not in zin.namelist():
            zout.writestr("Metadata/model_settings.config",
                          '<?xml version="1.0" encoding="UTF-8"?>\n<config>%s</config>\n' % "".join(settings))
    return aus.getvalue()


def _xml_text(s):
    return (str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;"))


def _einfuegen(xml, tag, inhalt):
    m = re.search(r"<(\w+:)?%s\s*/>" % tag, xml)
    if m:
        p = m.group(1) or ""
        return xml[:m.start()] + "<%s%s>%s</%s%s>" % (p, tag, inhalt, p, tag) + xml[m.end():]
    m = re.search(r"</(\w+:)?%s>" % tag, xml)
    if not m:
        raise ModellFehler("Vorlage: <%s> fehlt in 3D/3dmodel.model" % tag)
    return xml[:m.start()] + inhalt + xml[m.start():]


def _settings_einfuegen(xml, inhalt):
    m = re.search(r"<plate>", xml)
    if m:
        return xml[:m.start()] + inhalt + xml[m.start():]
    m = re.search(r"</config>", xml)
    if not m:
        return xml
    return xml[:m.start()] + inhalt + xml[m.start():]


# ------------------------------------------------------------------------------------------------------ Ergebnis lesen
def ergebnis_lesen(daten):
    """gesliceste .gcode.3mf -> {platten: [{nr, gcode, zeit_s, gewicht_g, filamente, warnungen}], bild: «Metadata/plate_1.png»|None}"""
    try:
        z = zipfile.ZipFile(io.BytesIO(daten))
    except zipfile.BadZipFile:
        raise ModellFehler("Ergebnis ist keine 3MF-Datei")
    namen = z.namelist()
    gcodes = sorted((n for n in namen if re.fullmatch(r"Metadata/plate_\d+\.gcode", n)),
                    key=lambda n: int(re.search(r"(\d+)", n).group(1)))
    if not gcodes:
        raise ModellFehler("Ergebnis enthält keinen G-Code (Metadata/plate_N.gcode)")
    infos = {}
    if "Metadata/slice_info.config" in namen:
        try:
            root = ET.fromstring(z.read("Metadata/slice_info.config"))
            for pl in root.iter("plate"):
                md = {m.get("key"): m.get("value") for m in pl.findall("metadata")}
                nr = int(md.get("index") or 0)
                infos[nr] = {
                    "zeit_s": _zahl(md.get("prediction")),
                    "gewicht_g": _zahl(md.get("weight")),
                    "filamente": [{"id": f.get("id"), "typ": f.get("type"), "farbe": f.get("color"),
                                   "meter": _zahl(f.get("used_m")), "gramm": _zahl(f.get("used_g"))}
                                  for f in pl.findall("filament")],
                    "warnungen": [w.get("msg") or "" for w in pl.findall("warning")],
                }
        except ET.ParseError:
            pass
    platten = []
    for g in gcodes:
        nr = int(re.search(r"plate_(\d+)", g).group(1))
        p = {"nr": nr, "gcode": g, "zeit_s": None, "gewicht_g": None, "filamente": [], "warnungen": []}
        p.update(infos.get(nr, {}))
        if p["zeit_s"] is None:                             # Ersatz: Kopf des G-Codes
            kopf = z.read(g)[:20000].decode("utf-8", "ignore")
            m = re.search(r"total estimated time:\s*([^\n;]+)", kopf) or re.search(r"model printing time:\s*([^\n;]+)", kopf)
            if m:
                p["zeit_s"] = _dauer(m.group(1))
        platten.append(p)
    bild = None
    for n in ("Metadata/plate_%d.png" % platten[0]["nr"], "Metadata/top_%d.png" % platten[0]["nr"]):
        if n in namen:
            bild = n
            break
    return {"platten": platten, "bild": bild}


def _zahl(s):
    try:
        return float(s) if s not in (None, "") else None
    except ValueError:
        return None


def _dauer(s):
    sek = 0
    for wert, einheit in re.findall(r"(\d+)\s*([dhms])", s):
        sek += int(wert) * {"d": 86400, "h": 3600, "m": 60, "s": 1}[einheit]
    return sek or None


# ------------------------------------------------------------------------------------------------------ G-Code prüfen
# bekannte Sonder-Nummern der Bambu-Start-G-Codes (z. B. T255, T1000) - aus Bambu-G-Codes anderer Drucker übernommen,
# für den X2D (zwei Düsen, mechanisch umgeschaltet: Hauptdüse Direktantrieb, Hilfsdüse Bowden) NICHT geprüft. Unbekannte
# Nummern sperren lieber den Druck (Ausnahmen: Einstellung «t_erlaubt_extra»).
T_SONDER = {255} | set(range(1000, 1200))


def gcode_pruefen(daten, gcode_name, filamente=0, extra_erlaubt=()):
    """-> Liste der Fehler (leer = in Ordnung). Ungültige T-Befehle (z. B. T65535 = «kein Filament zugeordnet») führen zum
    Abbruch: so ein Druck darf nie an den Drucker gehen."""
    z = zipfile.ZipFile(io.BytesIO(daten))
    erlaubt = set(range(0, max(16, int(filamente or 0)))) | T_SONDER | {int(x) for x in extra_erlaubt}
    falsch = {}
    zeilen = 0
    with z.open(gcode_name) as f:
        for nr, roh in enumerate(io.TextIOWrapper(f, encoding="utf-8", errors="replace"), 1):
            zeilen = nr
            z_ = roh.split(";", 1)[0].strip()
            if not z_:
                continue
            wort = z_.split()[0]
            if wort[0] in "Tt" and (len(wort) == 1 or not wort[1].isalpha()):
                w = wort[1:]
                ok = re.fullmatch(r"\d{1,6}", w) is not None and int(w) in erlaubt
                if not ok:
                    falsch.setdefault("T" + w, nr)
            elif re.match(r"M62[01]\b", z_) and re.search(r"\bS(?:65535|-1)(?![0-9])", z_):
                falsch.setdefault(z_[:20], nr)
    fehler = ["ungültiger Befehl «%s» (Zeile %d)" % (k, v) for k, v in sorted(falsch.items(), key=lambda x: x[1])]
    if zeilen < 3:
        fehler.append("G-Code ist leer")
    return fehler
