#!/usr/bin/env python3
"""Gehäuse v6 BETA in der Werkstatt «Bauen» (MoveEye /build und Simulator Mehr → Bauen), Auftrag des Besitzers 01.12.2026:
v6 daneben als «Gehäuse v6 (Beta – ungetestet)», 5.4 bleibt der Standard und unverändert.
mw-v6standard (Besitzer 07.12.2026, VORBEREITET): v6 wird der Standard (bau.json «version» 6.0.0, «gehaeuse_standard» zeigt auf
v6_beta.json), 5.4 bleibt als ältere Version wählbar. Interne Namen (Datei, Tag geh6-beta-N, 639vd / 639wd) bleiben vorerst.

Eine Quelle für beide: simulator3d/inhalte/gehaeuse/v6_beta.json (von Hand, 5 Sprachen: Hinweis, Nachmessen, Teile, Platten,
Einkauf, Montage, Download-Pin) + das vereinfachte 3D-Modell gehaeuse_v6_beta.glb / gehaeuse_v6_beta_modell.json (aus der
Quelle hardware/gehaeuse/Quellcode/v6/, Zweig geh-v6-entwurf). Daraus macht dieses Werkzeug quelle/639vd_daten_v6_beta.py
(MoveEye). bau.json, gehaeuse_bauen.py, 639v / 639vb und die Gehäuse-Spur 5.4.0 bleiben unberührt (keine neue Gehäuse-Nummer).

Druckdaten: EIN Beta-ZIP (und das 3D-Modell, damit die Zusatz-ZIP von MoveEye klein bleibt) als Release-Asset (Vorschlag Tag «geh6-beta-1», Vorabversion, nie «latest» – der Bausatz-Link
releases/latest/download/MoveEye_Bausatz.zip bleibt beim Gehäuse 5.x). Grösse + SHA-256 stehen in v6_beta.json «download» und
damit in der signierten MoveEye-Hauptdatei (639vd): MoveEye und der Simulator nehmen nur genau diese Datei.

    python3 werkzeuge/gehaeuse_v6_beta.py --modell [--quelle DIR]   # 3D-Modell neu (DIR = Quellcode mit v6/, ca. 3–6 min)
    python3 werkzeuge/gehaeuse_v6_beta.py --haube                   # nur die Transport-Haube (34 + 35, Quellcode/v6/haube6.py) im
                                                                    #   Modell neu, alle anderen Teile bleiben Byte für Byte (Sekunden)
    python3 werkzeuge/gehaeuse_v6_beta.py --klebehalter             # nur die Klebehalter K1–K4 (38–41, Quellcode/v6/klebehalter6.py)
                                                                    #   im Modell neu, alle anderen Teile bleiben Byte für Byte
    python3 werkzeuge/gehaeuse_v6_beta.py --daten                   # quelle/639vd_daten_v6_beta.py neu (schnell)
    python3 werkzeuge/gehaeuse_v6_beta.py --pruefen                 # passt 639vd zu den Quellen? Pin + Daten stimmig? (Exit 1)
    python3 werkzeuge/gehaeuse_v6_beta.py --zip DATEI               # das Beta-ZIP gegen den Pin und die Dateiliste prüfen
    python3 werkzeuge/gehaeuse_v6_beta.py --release-befehl DATEI    # zeigt den gh-Befehl für den Release (führt nichts aus)
"""
import argparse
import hashlib
import json
import os
import re
import sys
import zipfile

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
SIMDIR = os.path.join(REPO, "simulator3d", "inhalte", "gehaeuse")
DATEN = os.path.join(SIMDIR, "v6_beta.json")
GLB = os.path.join(SIMDIR, "gehaeuse_v6_beta.glb")
MODELL = os.path.join(SIMDIR, "gehaeuse_v6_beta_modell.json")
MW_OUT = os.path.join(REPO, "quelle", "639vd_daten_v6_beta.py")
LANGS = ("de", "en", "fr", "it", "rm")
TAG_RE = re.compile(r"^geh6-beta-\d{1,3}$")

# Teil-id im Modell -> (Nummer der Druckdatei oder "", Gruppe base | pan | tilt, Auflösung mm, Farbe, aussen, Höhe Explosion mm)
FARBE_GRAU, FARBE_KOPF, FARBE_TPU, FARBE_ASA = "#9a9ea3", "#e8892a", "#3a3f45", "#5d6670"
TEILE_3D = {
    "tub": ("01", "base", 1.3, FARBE_GRAU, True, 0),
    "lid": ("02", "base", 1.1, FARBE_GRAU, True, 45),
    "turntable": ("03", "pan", 0.8, FARBE_GRAU, True, 75),
    "yoke": ("04", "pan", 0.8, FARBE_GRAU, True, 95),
    "arm2": ("05", "pan", 0.8, FARBE_GRAU, True, 105),
    "head": ("06", "tilt", 0.8, FARBE_KOPF, True, 135),
    "side": ("07", "tilt", 0.7, FARBE_KOPF, True, 135),
    "holder": ("08", "tilt", 0.8, FARBE_ASA, True, 140),
    "half_a": ("10", "base", 0.7, FARBE_GRAU, True, 70),
    "half_b": ("11", "base", 0.7, FARBE_GRAU, True, 70),
    "tpu": ("12", "base", 0.6, FARBE_TPU, True, 62),
    "gasket": ("13", "base", 0.6, FARBE_TPU, True, 55),
    "diff": ("14", "tilt", 0.5, "#f2f2ea", True, 150),
    "cage": ("15", "base", 0.6, FARBE_GRAU, True, -25),
    "innen": ("16", "base", 0.9, FARBE_GRAU, False, 25),
    "feet": ("17", "base", 0.7, FARBE_TPU, True, -15),
    "halter": ("18", "base", 1.3, "#7d8288", True, -45),
    # zugekaufte Teile (Innenleben): nur zum Ansehen, kein Druck
    "x1206": ("", "base", 1.0, "#2f6b3a", False, 10),
    "cells": ("", "base", 1.2, "#4a74b8", False, 5),
    "pi": ("", "base", 1.0, "#2f8a4a", False, 20),
    "cooler": ("", "base", 1.0, "#30343a", False, 22),
    "speaker": ("", "base", 1.0, "#30343a", False, 8),
    "pca": ("", "base", 1.0, "#3b5bb8", False, 30),
    "wcam": ("", "base", 0.7, "#c8c8c8", False, 0),
    "cam3": ("", "tilt", 0.6, "#2f8a4a", False, 140),
    "therm": ("", "tilt", 0.6, "#2f6b3a", False, 140),
    "servo2": ("", "tilt", 0.8, "#2b5fb3", False, 130),
    # 02.12.2026 (Wunsch des Besitzers «fehlt der Pan-Servo?»): die Quelle hat sie, das Modell hatte sie nicht - Pan-Servo MG90S
    # im Deckel (Welle unter dem Drehteller), beide Servohörner, Kugeln des Drehlagers, Lager 61800 und Stift Ø5
    "servo1": ("", "base", 0.6, "#2b5fb3", False, 58),
    "horn1": ("", "pan", 0.4, "#e6e6e6", False, 68),
    "horn2": ("", "pan", 0.4, "#e6e6e6", False, 95),
    "balls": ("", "base", 0.6, "#ccccd1", False, 62),
    "bearing": ("", "pan", 0.5, "#b0b4b8", False, 105),
    "pin": ("", "tilt", 0.5, "#c0c4c8", False, 140),
    "lens_w": ("", "tilt", 0.6, "#e8e8e8", False, 145),
    "lens_ir": ("", "tilt", 0.6, "#5a2a2a", False, 145),
    # 06.12.2026 Runde 11 (geh6-beta-4): Alu-Klotz 24 × 15 × 64 mit beiden geschraubten ILS-Sternen statt Becher + Fischer ICK,
    # Deckel 19 des Schachts (Status-LED)
    "klotz": ("", "tilt", 0.6, "#b0b4b8", False, 145),
    "star_w": ("", "tilt", 0.5, "#f0f0f0", False, 147),
    "star_ir": ("", "tilt", 0.5, "#f0f0f0", False, 147),
    "lhdeckel": ("19", "tilt", 0.5, FARBE_ASA, True, 152),
    "tube": ("", "tilt", 0.5, "#c0c4c8", False, 135),
    "bearing2": ("", "pan", 0.5, "#b0b4b8", False, 105),
    # 07.12.2026 Runde 12 (geh6-beta-5): Lüfter 30 × 30 × 7,5 des Besitzers statt Active Cooler («cooler» zeigt jetzt den
    # Lüfter), Lüfterhalter 20 mit Klipsfüssen in den Kühler-Löchern des Pi 5, Luftkanal 21 zum Einlass rechts, Stecker an FAN
    "fanholder": ("20", "base", 0.4, FARBE_ASA, False, 26),
    "duct": ("21", "base", 0.6, FARBE_ASA, False, 34),
    "fanplug": ("", "base", 0.5, "#e6e6e6", False, 22),
}
# 09.12.2026 (Besitzer, «real-haube-v6»): Transport-Haube aus einem Stück (34) + Stopfen fürs Sichtfenster (35) aus
# Quellcode/v6/haube6.py (manifold3d, kein SDF: darum eigene Liste, gleiche Felder). In der Werkstatt ab Werk ausgeblendet
# (Knopf «Haube»), ebenso der Halter Wand / Baum (18, Knopf «Halterung»): UMSCHALT_TEILE.
TEILE_HAUBE = {
    "haube": ("34", "base", 0.0, "#5b7fa6", True, 190),
    "stopfen": ("35", "base", 0.0, "#5b7fa6", True, 200),
    # 09.12.2026 (Besitzer «Beide anbieten»): Halter «hinten» (37, Standard, Quellcode/v6/halter_hinten.py, Zweig real-halter-v6);
    # der seitliche Halter 18 bleibt als wählbare Variante. Feinheit fürs Vereinfachen 1,3 mm wie Teil 18.
    "halter_hinten": ("37", "base", 1.3, "#7d8288", True, -45),
}
# Knopf «Halterung» zeigt den Standard-Halter «hinten»; «seitlich» (18) nur gewählt oder im Montage-Schritt (keine eigene Taste)
UMSCHALT_TEILE = {"haube": ["haube", "stopfen"], "halterung": ["halter_hinten"]}
VARIANTE_TEILE = {"seitlich": ["halter"]}
# 10.12.2026 (Besitzer: «das Gehäuse nicht mehr neu drucken … Halterungen, die ich reinlegen oder reinkleben kann»): Klebehalter
# K1–K4 (38–41) aus Quellcode/v6/klebehalter6.py, Koordinaten = Unterteil v6 (wie v6_druck / internals_r3) -> wie baue_modell mit
# gb.zu_godot(v, org). Innen (aussen False), Druckteile (immer sichtbar wie 20 / 21), kein Knopf. Grenze fürs Vereinfachen 0 = genau.
TEILE_KLEBE = {
    "kleb_mic": ("38", "base", 0.0, FARBE_ASA, False, 28),
    "kleb_usb": ("39", "base", 0.0, FARBE_ASA, False, 30),
    "kleb_pca": ("40", "base", 0.0, FARBE_ASA, False, 32),
    "kleb_pam": ("41", "base", 0.0, FARBE_ASA, False, 12),
}
KLEBE_QUELLE = {"kleb_mic": "K1", "kleb_usb": "K2", "kleb_pca": "K3", "kleb_pam": "K4"}   # Teil-id -> Schlüssel in klebehalter6.TEILE


def lade(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def sha_datei(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


# ---------------------------------------------------------------------------------------------------------------- 3D-Modell
def baue_modell(quelle):
    """das vereinfachte Modell aus der v6-Quelle (Runde 12 = Runde 11 [Bügel nach Skizze + Alu-Klotz mit geschraubten Sternen] + Lüfterhalter
    und Luftkanal, 07.12.2026; Kopf in Grundstellung, Pan 180 wie die Bilder)"""
    import time
    import numpy as np
    sys.path.insert(0, HIER)
    import gehaeuse_bauen as gb                                  # nur lesend: zu_godot, normalen, schreibe_glb
    v6 = os.path.join(os.path.abspath(quelle), "v6")
    if not os.path.isfile(os.path.join(v6, "v6_druck.py")):
        sys.exit("v6-Quelle fehlt: %s/v6_druck.py (Zweig geh-v6-entwurf; z. B. git archive <commit> hardware/gehaeuse/Quellcode)" % v6)
    os.environ["V6_RUNDE"] = "12"                                 # Runde 9: 04 Bügel rechts (yoke), 05 Bügel links + Mitte (arm2);
    #                                                               Runde 10 / 11: Schacht 08 + Deckel 19 + Alu-Klotz (geh6-beta-4);
    #                                                               Runde 12: Lüfterhalter 20 + Luftkanal 21 (geh6-beta-5)
    sys.path.insert(0, v6)
    import v6_druck as d                                         # noqa: E402
    e = d.e
    from csg import T, R                                         # noqa: E402
    from export import mesh                                      # noqa: E402
    from decimate import cluster_qem                             # noqa: E402
    import pantilt as pt                                         # noqa: E402
    P = e.placed_r3(0.0, 180.0, intern=True)

    def pan_frame(n):
        return T([e.R3_AX, e.R3_AY, e.R3_PAN_Z0], R([0, 0, 180.0], n))
    P["turntable"] = pan_frame(d.teil_drehteller())              # Druckfassung: Mulde, Schienen, Kabelhaken
    P["yoke"] = pan_frame(d.teil_gabel())                       # Runde 9: Bügel rechts (Servo-Lasche)
    P["arm2"] = pan_frame(d.teil_arm2())                        # Runde 9: Bügel links + Mitte
    P["innen"] = d.teil_innenhalter()                            # Koordinaten = Unterteil
    P["halter"] = d.teil_halter()
    # Pan-Servo: die Quelle zeichnet nur Körper + Laschen; dazu die Welle bis ins Horn unter dem Drehteller (MG90S: Ø4,8, Mitte
    # 6 mm vom Körperende = R3_AX) - nur fürs Ansehen, keine Druckdatei
    from csg import U, cyl_z                                     # noqa: E402
    sv_top = e.R3_TOPZ - pt.TAB_TOP_TO_BOTTOM + pt.SV_BODY_H
    P["servo1"] = U(P["servo1"], cyl_z(e.R3_AX, e.R3_AY, sv_top - 0.5, e.R3_PAN_Z0 - pt.TT_T + 1.0, 4.8))
    org = np.array([e.R3_AX, e.R3_AY, e.R3_PAN_Z0 + pt.AXZ], float)   # Kippachse auf der Pan-Achse (wie gehaeuse.glb)
    teile, meta, t_all = [], [], time.time()
    for i, (nr, grp, h, col, aussen, lvl) in TEILE_3D.items():
        if i not in P:
            sys.exit("Teil fehlt in der v6-Quelle: " + i)
        t0 = time.time()
        v, f = mesh(P[i], h)
        v1, f1 = cluster_qem(v, f, h * 3.0)
        g = gb.zu_godot(v1, org)
        gv, gn, gf = gb.normalen(g, f1)
        teile.append((i, gv, gn, gf, col))
        meta.append({"id": i, "nr": nr, "gruppe": grp, "farbe": col, "aussen": aussen, "druck": bool(nr), "dreiecke": int(len(gf)),
                     "mitte": [round(float(x), 4) for x in (g.min(0) + g.max(0)) / 2],
                     "groesse": [round(float(x), 4) for x in g.max(0) - g.min(0)], "_lvl": lvl})
        print(f"  {i:10s} {len(f):7d} -> {len(gf):6d} Dreiecke  {time.time() - t0:5.1f}s", flush=True)
    for t_, m_ in haube_teile() + klebe_teile():                   # 34 Haube + 35 Stopfen (haube6.py), 37, Klebehalter 38–41
        teile.append(t_)
        meta.append(m_)
    tub = next(m for m in meta if m["id"] == "tub")["mitte"]
    for m in meta:                                               # Explosion: Höhe + etwas vom Mittelpunkt weg (wie 5.x)
        ax = [0.0, 0.0, tub[2]] if m["gruppe"] == "base" else [0.0, 0.0, 0.0]
        sp = 0.35 if m["gruppe"] == "base" else 0.6
        lvl = m.pop("_lvl")
        m["explosion"] = [round((m["mitte"][0] - ax[0]) * sp, 4), round(lvl / 1000.0, 4), round((m["mitte"][2] - ax[2]) * sp, 4)]
    gb.schreibe_glb(GLB, teile)
    with open(GLB + ".import", "w") as fh:
        fh.write('[remap]\n\nimporter="keep"\n')
    unten = min(m["mitte"][1] - m["groesse"][1] / 2 for m in meta)   # tiefster Punkt (Halter Wand / Baum unter den Füssen)
    man = {"_hinweis": "Erzeugt von werkzeuge/gehaeuse_v6_beta.py --modell aus hardware/gehaeuse/Quellcode/v6/ (Runde 12, Zweig "
                       "geh-v6-entwurf) – nicht von Hand ändern. BETA, ungetestet. Koordinaten wie gehaeuse.glb: Meter, Ursprung "
                       "Kippachse, Godot X = Modell y, Y = z, Z = x (vorne = −Z).",
           "glb_sha256": sha_datei(GLB), "dreiecke": sum(m["dreiecke"] for m in meta),
           "kippachse_ueber_boden_m": round(-unten, 4), "fuesse_m": 0.0, "teile": meta}
    with open(MODELL, "w", encoding="utf-8") as fh:
        fh.write(json.dumps(man, ensure_ascii=False, indent=1) + "\n")
    print(f"v6 Beta: {man['dreiecke']} Dreiecke, {os.path.getsize(GLB) // 1024} KB, {time.time() - t_all:.0f}s")


def haube_teile():
    """34 Haube + 35 Stopfen aus Quellcode/v6/haube6.py, 37 Halter hinten aus Quellcode/v6/halter_hinten.py ->
    [((id, v, n, f, farbe), meta mit «_lvl»)] in Godot-Koordinaten (mm, x quer, y vorne, z oben -> glb x = x, y = z, z = -y,
    Meter; wie das Modell, Ursprung Kippachse)"""
    import numpy as np
    sys.path.insert(0, HIER)
    import gehaeuse_bauen as gb                                  # nur lesend: normalen
    q = os.path.join(REPO, "hardware", "gehaeuse", "Quellcode")
    sys.path.insert(0, os.path.join(q, "v6"))
    sys.path.insert(0, q)
    os.environ.setdefault("HAUBE6_GLB", GLB)
    import haube6                                                # noqa: E402
    import halter_hinten                                         # noqa: E402
    from decimate import cluster_qem                             # noqa: E402
    T, _band = haube6.teile()
    T["halter_hinten"] = halter_hinten.halter()
    out = []
    for i, (nr, grp, h, col, aussen, lvl) in TEILE_HAUBE.items():
        me = T[i].to_mesh()
        v = np.array(me.vert_properties, dtype=np.float64)[:, :3]
        f = np.array(me.tri_verts, dtype=np.int64)
        if h:                                                    # gross (Halter): vereinfachen wie die Teile aus der v6-Quelle
            v, f = cluster_qem(v, f, h * 3.0)
        g = (np.column_stack([v[:, 0], v[:, 2], -v[:, 1]]) / 1000.0).astype(np.float32)
        gv, gn, gf = gb.normalen(g, f)
        out.append(((i, gv, gn, gf, col),
                    {"id": i, "nr": nr, "gruppe": grp, "farbe": col, "aussen": aussen, "druck": bool(nr), "dreiecke": int(len(gf)),
                     "mitte": [round(float(x), 4) for x in (g.min(0) + g.max(0)) / 2],
                     "groesse": [round(float(x), 4) for x in g.max(0) - g.min(0)], "_lvl": lvl}))
    return out


def klebe_teile():
    """Klebehalter K1–K4 (38–41) aus Quellcode/v6/klebehalter6.py -> [((id, v, n, f, farbe), meta mit «_lvl»)] in Godot-Koordinaten.
    klebehalter6 rechnet im Unterteil v6 (x ab Stirnwand innen nach hinten, y ab linker Wand innen, z ab Boden aussen) wie
    v6_druck.teil_unterteil / teil_innenhalter -> gb.zu_godot mit demselben Ursprung wie baue_modell (Kippachse, Runde 12)."""
    import numpy as np
    sys.path.insert(0, HIER)
    import gehaeuse_bauen as gb                                  # nur lesend: zu_godot, normalen
    q = os.path.join(REPO, "hardware", "gehaeuse", "Quellcode")
    os.environ.setdefault("V6_RUNDE", "12")
    if os.environ["V6_RUNDE"] != "12":
        sys.exit("klebe_teile: V6_RUNDE muss 12 sein (Unterteil des Modells)")
    sys.path.insert(0, q)
    sys.path.insert(0, os.path.join(q, "v6"))
    import v6_entwurf as e                                       # noqa: E402
    import pantilt as pt                                         # noqa: E402
    import klebehalter6 as kh                                    # noqa: E402
    org = np.array([e.R3_AX, e.R3_AY, e.R3_PAN_Z0 + pt.AXZ], float)   # Kippachse auf der Pan-Achse (wie baue_modell)
    out = []
    for i, (nr, grp, _h, col, aussen, lvl) in TEILE_KLEBE.items():
        me = kh.TEILE[KLEBE_QUELLE[i]][1]().to_mesh()
        v = np.array(me.vert_properties, dtype=np.float64)[:, :3]
        f = np.array(me.tri_verts, dtype=np.int64)
        g = gb.zu_godot(v, org)
        gv, gn, gf = gb.normalen(g, f)
        out.append(((i, gv, gn, gf, col),
                    {"id": i, "nr": nr, "gruppe": grp, "farbe": col, "aussen": aussen, "druck": bool(nr), "dreiecke": int(len(gf)),
                     "mitte": [round(float(x), 4) for x in (g.min(0) + g.max(0)) / 2],
                     "groesse": [round(float(x), 4) for x in g.max(0) - g.min(0)], "_lvl": lvl}))
    return out


def lies_glb(pfad):
    """ein GLB von gehaeuse_bauen.schreibe_glb zurück in [(name, v, n, f, farbe)] (gleiche Reihenfolge, Bytes unverändert)"""
    import struct
    import numpy as np
    b = open(pfad, "rb").read()
    jl = struct.unpack_from("<I", b, 12)[0]
    gl = json.loads(b[20:20 + jl])
    bl = struct.unpack_from("<I", b, 20 + jl)[0]
    binb = b[28 + jl:28 + jl + bl]
    typ = {5126: np.float32, 5123: np.uint16, 5125: np.uint32}

    def acc(i):
        a = gl["accessors"][i]
        vw = gl["bufferViews"][a["bufferView"]]
        x = np.frombuffer(binb, dtype=typ[a["componentType"]], count=a["count"] * (3 if a["type"] == "VEC3" else 1), offset=vw["byteOffset"])
        return x.reshape(-1, 3) if a["type"] == "VEC3" else x
    out = []
    for nd in gl["nodes"]:
        me = gl["meshes"][nd["mesh"]]
        pr = me["primitives"][0]
        c = gl["materials"][pr["material"]]["pbrMetallicRoughness"]["baseColorFactor"]
        col = "#%02x%02x%02x" % tuple(int(round(x * 255)) for x in c[:3])
        out.append((nd["name"], acc(pr["attributes"]["POSITION"]), acc(pr["attributes"]["NORMAL"]),
                    acc(pr["indices"]).reshape(-1, 3).astype(np.int64), col))
    return out


def baue_haube(nur_klebe=False):
    """nur 34 Haube + 35 Stopfen + 37 Halter hinten (und die Klebehalter 38–41) im Modell neu – mit nur_klebe nur die
    Klebehalter (die anderen Teile Byte für Byte aus dem bestehenden GLB, gleiche Explosion; neue Teile hinten angehängt)"""
    sys.path.insert(0, HIER)
    import gehaeuse_bauen as gb                                  # nur lesend: schreibe_glb
    M = lade(MODELL)
    weg = set(TEILE_KLEBE) if nur_klebe else set(TEILE_HAUBE) | set(TEILE_KLEBE)
    alt = [t for t in lies_glb(GLB) if t[0] not in weg]
    meta = [m for m in M["teile"] if m["id"] not in weg]
    if [t[0] for t in alt] != [m["id"] for m in meta]:
        sys.exit("gehaeuse_v6_beta.glb und gehaeuse_v6_beta_modell.json passen nicht zusammen (zuerst --modell)")
    neu = klebe_teile() if nur_klebe else haube_teile() + klebe_teile()
    tub = next(m for m in meta if m["id"] == "tub")["mitte"]
    for t_, m_ in neu:                                           # Explosion wie in baue_modell (Gruppe base)
        lvl = m_.pop("_lvl")
        m_["explosion"] = [round((m_["mitte"][0]) * 0.35, 4), round(lvl / 1000.0, 4), round((m_["mitte"][2] - tub[2]) * 0.35, 4)]
        alt.append(t_)
        meta.append(m_)
        print(f"  {t_[0]:10s} {m_['dreiecke']:6d} Dreiecke, Grösse {' × '.join('%.1f' % (x * 1000) for x in m_['groesse'])} mm")
    gb.schreibe_glb(GLB, alt)
    M["teile"] = meta
    M["dreiecke"] = sum(m["dreiecke"] for m in meta)
    M["glb_sha256"] = sha_datei(GLB)
    with open(MODELL, "w", encoding="utf-8") as fh:
        fh.write(json.dumps(M, ensure_ascii=False, indent=1) + "\n")
    print(f"v6 + Haube: {M['dreiecke']} Dreiecke, {os.path.getsize(GLB) // 1024} KB, SHA-256 {M['glb_sha256'][:12]}…")


# ---------------------------------------------------------------------------------------------------------------- Prüfungen
def pruefe_daten(D, M=None):
    """-> Liste der Probleme (leer = gut)"""
    p = []
    dl = D.get("download") or {}
    if not TAG_RE.match(str(dl.get("tag", ""))):
        p.append("download.tag muss geh6-beta-N sein (kein geh-X.Y.Z: das ist der Release des Bausatzes)")
    if dl.get("url") != "https://github.com/DonElektro/MotionWatch/releases/download/%s/%s" % (dl.get("tag"), dl.get("datei")):
        p.append("download.url muss genau …/releases/download/<tag>/<datei> sein")
    if not (isinstance(dl.get("groesse"), int) and 0 < dl["groesse"] <= 64 * 1024 * 1024):
        p.append("download.groesse fehlt oder > 64 MiB")
    if not re.fullmatch(r"[0-9a-f]{64}", str(dl.get("sha256", ""))):
        p.append("download.sha256 fehlt")
    if not re.fullmatch(r"[A-Za-z0-9_.\-]+\.zip", str(dl.get("datei", ""))):
        p.append("download.datei")
    for k in ("titel", "hinweis", "masse", "ersetzt_nicht"):
        if not all(str((D.get(k) or {}).get(L, "")).strip() for L in LANGS):
            p.append(k + ": nicht in allen 5 Sprachen")
    for i, n in enumerate(D.get("nachmessen") or []):
        if not all(str(n.get(L, "")).strip() for L in LANGS):
            p.append("nachmessen %d: Sprache fehlt" % i)
    nrs = set()
    for t in D.get("teile") or []:
        nrs.add(t["nr"])
        if not all(str(t["name"].get(L, "")).strip() for L in LANGS):
            p.append("teil %s: Name nicht in allen Sprachen" % t["nr"])
        if not re.fullmatch(r"STL/MoveEye_v6-Test_%s_[A-Za-z0-9_]+\.stl" % t["nr"], t.get("datei", "")):
            p.append("teil %s: datei" % t["nr"])
        if not all(str((t.get("liegt") or {}).get(L, "")).strip() for L in LANGS):
            p.append("teil %s: liegt" % t["nr"])
    for pl in D.get("platten") or []:
        if not re.fullmatch(r"Platten/MoveEye_v6-Test_Platte_[A-Z]_[A-Za-z_]+\.3mf", pl.get("datei", "")):
            p.append("platte " + str(pl.get("id")))
        if not set(pl.get("teile") or []) <= nrs:
            p.append("platte %s: unbekannte Teile" % pl.get("id"))
    for s in D.get("schritte") or []:
        if not all(str(s["titel"].get(L, "")).strip() and str(s["text"].get(L, "")).strip() for L in LANGS):
            p.append("schritt %s: Sprache fehlt" % s.get("nr"))
    for b in D.get("einkauf") or []:
        if not all(str((b.get("name") or {}).get(L, "")).strip() for L in LANGS):
            p.append("einkauf %s: Sprache fehlt" % b.get("id"))
    eids = [b.get("id") for b in D.get("einkauf") or []]
    if len(eids) != len(set(eids)):
        p.append("einkauf: doppelte id")
    # F8 (Besitzer 08.12.2026): «einkauf_ohne» = Einträge der Grundliste (bau.json bom), die bei v6 nicht bestellt werden
    try:
        bom = {b["id"] for b in json.load(open(os.path.join(REPO, "hardware", "gehaeuse", "bau.json"), encoding="utf-8")).get("bom") or []}
    except (OSError, ValueError):
        bom = set()
    for i in D.get("einkauf_ohne") or []:
        if bom and i not in bom:
            p.append("einkauf_ohne: %s steht nicht in bau.json «bom»" % i)
    for b in D.get("einkauf") or []:
        if b.get("ersetzt") and (b["ersetzt"] not in (D.get("einkauf_ohne") or []) or (bom and b["ersetzt"] not in bom)):
            p.append("einkauf %s: «ersetzt» %s muss in bau.json «bom» und in «einkauf_ohne» stehen" % (b.get("id"), b["ersetzt"]))
    for k, t in (D.get("pakete_text") or {}).items():
        if not all(str(t.get(L, "")).strip() for L in LANGS):
            p.append("pakete_text %s: nicht in allen 5 Sprachen" % k)
    if not all(str((D.get("einkauf_hinweis") or {}).get(L, "")).strip() for L in LANGS):
        p.append("einkauf_hinweis: nicht in allen 5 Sprachen")
    if [s["nr"] for s in D.get("schritte") or []] != list(range(1, len(D.get("schritte") or []) + 1)):
        p.append("schritte: Nummern 1..N")
    if M is not None:
        ids = {m["id"] for m in M.get("teile") or []}
        for t in D.get("teile") or []:
            if t.get("modell") and t["modell"] not in ids:
                p.append("teil %s: Modell-Teil %s fehlt im 3D-Modell" % (t["nr"], t["modell"]))
        for s in D.get("schritte") or []:
            for i in s.get("teile") or []:
                if i not in ids:
                    p.append("schritt %s: Modell-Teil %s fehlt" % (s["nr"], i))
        named = {t.get("modell") for t in D.get("teile") or []} | set(D.get("modell_namen") or {})
        for i in sorted(ids - named):
            p.append("Modell-Teil %s ohne Namen (teile.modell oder modell_namen)" % i)
        for i, n in (D.get("modell_namen") or {}).items():
            if not all(str(n.get(L, "")).strip() for L in LANGS):
                p.append("modell_namen %s: Sprache fehlt" % i)
        for k, l in list(UMSCHALT_TEILE.items()) + list(VARIANTE_TEILE.items()):                       # Knöpfe «Haube» / «Halterung» der Werkstatt (639wd, werkstatt_v6.gd)
            for i in l:
                if i not in ids:
                    p.append("Knopf %s: Modell-Teil %s fehlt" % (k, i))
        if os.path.isfile(GLB) and sha_datei(GLB) != M.get("glb_sha256"):
            p.append("gehaeuse_v6_beta.glb passt nicht zu gehaeuse_v6_beta_modell.json (--modell)")
    # 02.12.2026: Workflow «Gehäuse Beta» (geh_beta.yml) lädt genau die Dateien aus erwartet.json hoch - gleiche Werte wie der Pin
    erw = os.path.join(REPO, "hardware", "gehaeuse_v6_beta", "erwartet.json")
    if os.path.isfile(erw):
        E = json.load(open(erw, encoding="utf-8"))
        F = {f["name"]: f for f in E.get("dateien") or []}
        z = F.get(dl.get("datei")) or {}
        if E.get("tag") != dl.get("tag") or z.get("groesse") != dl.get("groesse") or z.get("sha256") != dl.get("sha256"):
            p.append("hardware/gehaeuse_v6_beta/erwartet.json: tag / Beta-ZIP passt nicht zum Pin in v6_beta.json")
        g = F.get(os.path.basename(GLB)) or {}
        if M is not None and os.path.isfile(GLB) and (g.get("sha256") != M.get("glb_sha256") or g.get("groesse") != os.path.getsize(GLB)):
            p.append("hardware/gehaeuse_v6_beta/erwartet.json: glb passt nicht zum Modell (--modell)")
        for f in F.values():
            q = os.path.join(REPO, f.get("pfad", ""))
            if os.path.isfile(q) and (os.path.getsize(q) != f.get("groesse") or sha_datei(q) != f.get("sha256")):
                p.append("hardware/gehaeuse_v6_beta/erwartet.json: %s hat andere Grösse / SHA-256" % f.get("pfad"))
    return p


def zip_namen(D):
    """die Dateien, die die Werkstatt einzeln aus dem Beta-ZIP anbietet (Pfade im ZIP ohne den obersten Ordner)"""
    return [t["datei"] for t in D.get("teile") or []] + [p["datei"] for p in D.get("platten") or []] + list(D.get("dokumente") or [])


def pruefe_zip(D, pfad):
    p = []
    dl = D["download"]
    if os.path.getsize(pfad) != dl["groesse"]:
        p.append("Grösse %d statt %d" % (os.path.getsize(pfad), dl["groesse"]))
    if sha_datei(pfad) != dl["sha256"]:
        p.append("SHA-256 passt nicht zum Pin in v6_beta.json")
    with zipfile.ZipFile(pfad) as z:
        ns = set(z.namelist())
    top = D.get("zip_ordner", "") + "/"
    for n in zip_namen(D):
        if top + n not in ns:
            p.append("fehlt im ZIP: " + top + n)
    return p


# ---------------------------------------------------------------------------------------------------------------- MoveEye-Teil
def mw_text():
    D = lade(DATEN)
    M = lade(MODELL)
    mt = {"kippachse_ueber_boden_m": M["kippachse_ueber_boden_m"], "fuesse_m": M.get("fuesse_m", 0.0),
          "teile": [{k: m[k] for k in ("id", "nr", "gruppe", "aussen", "druck", "mitte", "groesse", "explosion", "farbe")} for m in M["teile"]]}
    J = lambda o: json.dumps(o, ensure_ascii=False, separators=(",", ":"))
    dl = D["download"]
    glb_url = dl["url"].rsplit("/", 1)[0] + "/" + os.path.basename(GLB)
    return ("#@ MoveEye – Teil 639vd: Daten Gehäuse v6 (Standard ab Gehäuse 6.0.0) für «Bauen» (639wd): Texte in 5 Sprachen, Teile, Platten, "
            "Einkauf, Montage, Download-Pins des Beta-ZIP und des 3D-Modells (Release-Assets, Grösse + SHA-256). Erzeugt von "
            "werkzeuge/gehaeuse_v6_beta.py --daten aus simulator3d/inhalte/gehaeuse/v6_beta.json und gehaeuse_v6_beta.glb – NICHT VON "
            "HAND ÄNDERN. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.\n"
            "# ----------------------------------------------------------------------------\n"
            "# GEH6_PIN / GEH6_GLB stehen AUSSERHALB der Zusatz-ZIP in der signierten Hauptdatei (Grösse + SHA-256 + Adresse): MoveEye\n"
            "# nimmt nur genau diese Dateien. Das Modell (2,4 MB) liegt NICHT in der Zusatz-ZIP (Ablage: das Repository soll pro Version\n"
            "# kaum wachsen) – MoveEye holt es beim ersten Mal vom selben Release wie das ZIP (im Repository: die Datei daneben).\n"
            "# GEH6_BETA: v6_beta.json ohne Kommentare. v6 ist der Standard (bau.json «gehaeuse_standard»), 5.4 (bau.json, 639v, 639vb) die ältere Version.\n"
            "# ----------------------------------------------------------------------------\n"
            "GEH6_PIN = " + repr({k: dl[k] for k in ("tag", "datei", "groesse", "sha256", "url")}) + "\n"
            "GEH6_GLB = " + repr({"datei": os.path.basename(GLB), "groesse": os.path.getsize(GLB), "sha256": M["glb_sha256"], "url": glb_url}) + "\n"
            "GEH6_BETA = json.loads(r\"\"\"" + J({k: v for k, v in D.items() if not k.startswith("_")}) + "\"\"\")\n"
            "GEH6_M3 = json.loads(r\"\"\"" + J(mt) + "\"\"\")\n")


def schreibe_mw():
    t = mw_text()
    with open(MW_OUT, "w", encoding="utf-8") as f:
        f.write(t)
    print("geschrieben:", os.path.relpath(MW_OUT, REPO), "(%d KB)" % (len(t) // 1024))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--modell", action="store_true")
    ap.add_argument("--quelle", default=os.path.join(REPO, "hardware", "gehaeuse", "Quellcode"))
    ap.add_argument("--haube", action="store_true")
    ap.add_argument("--klebehalter", action="store_true")
    ap.add_argument("--daten", action="store_true")
    ap.add_argument("--pruefen", action="store_true")
    ap.add_argument("--zip")
    ap.add_argument("--release-befehl")
    a = ap.parse_args()
    if a.modell:
        baue_modell(a.quelle)
    if a.haube:
        baue_haube()
    elif a.klebehalter:
        baue_haube(nur_klebe=True)
    if a.daten:
        schreibe_mw()
    if a.zip:
        D = lade(DATEN)
        p = pruefe_zip(D, a.zip)
        print("\n".join(p) if p else "Beta-ZIP OK: %s (%d Bytes, SHA-256 wie der Pin, %d Dateien gefunden)" % (a.zip, D["download"]["groesse"], len(zip_namen(D))))
        if p:
            sys.exit(1)
    if a.release_befehl:
        D = lade(DATEN)
        p = pruefe_zip(D, a.release_befehl)
        if p:
            sys.exit("\n".join(p))
        dl = D["download"]
        print("# Vorabversion, nie «latest» (der Bausatz-Link releases/latest gehört dem Release geh-X.Y.Z des Bausatzes); dazu das 3D-Modell:")
        print("gh release create %s %s %s -R DonElektro/MotionWatch --prerelease --latest=false --title %s --notes %s" % (
            dl["tag"], a.release_befehl, os.path.relpath(GLB, REPO), json.dumps("MoveEye Gehäuse v6 – Druckdaten (noch nicht gedruckt)"),
            json.dumps("Nur zum Ansehen und für einen Probedruck. Vor dem Druck nachmessen: X1206-Höhe mit Akkus, Thermal-90-Platine, "
                       "Lampen. SHA-256 " + dl["sha256"])))
    if a.pruefen:
        D = lade(DATEN)
        M = lade(MODELL) if os.path.isfile(MODELL) else None
        p = pruefe_daten(D, M)
        if M is None:
            p.append("gehaeuse_v6_beta_modell.json fehlt (--modell)")
        elif not os.path.isfile(MW_OUT):
            p.append("quelle/639vd_daten_v6_beta.py fehlt (--daten)")
        else:
            with open(MW_OUT, encoding="utf-8") as f:
                if f.read() != mw_text():
                    p.append("quelle/639vd_daten_v6_beta.py passt nicht zu v6_beta.json / dem Modell – werkzeuge/gehaeuse_v6_beta.py --daten")
        print("\n".join(p) if p else "v6 Beta: Daten, Modell und 639vd passen zusammen")
        if p:
            sys.exit(1)
    if not (a.modell or a.haube or a.klebehalter or a.daten or a.zip or a.pruefen or a.release_befehl):
        ap.print_help()


if __name__ == "__main__":
    main()
