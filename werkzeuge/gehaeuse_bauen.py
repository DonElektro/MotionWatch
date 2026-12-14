#!/usr/bin/env python3
"""Gehäuse v5.1 – eine Quelle (hardware/gehaeuse/) für Druckdateien, Simulator-Modelle, Vorschaubilder und Texte.

Quelle: hardware/gehaeuse/Quellcode/*.py (Besitzers parametrisches Modell: v5.py, pantilt.py, csg.py, decimate.py …) und
hardware/gehaeuse/bau.json (Teile, Materialliste, Montageschritte, Texte in de/en/fr/it/rm). Daraus:

    python3 werkzeuge/gehaeuse_bauen.py --sim      # Simulator: simulator3d/inhalte/gehaeuse/gehaeuse.glb (alle Teile, Werkstatt)
                                                   #   + gehaeuse_lite.glb (nur die äusseren Teile, gröber, für Lite) + modelle.json,
                                                   #   dazu --texte (ca. 3–5 min auf 2 Kernen)
    python3 werkzeuge/gehaeuse_bauen.py --texte    # nur die Texte: simulator3d/scripts/werkstatt_daten.gd, Übersetzungen in
                                                   #   simulator3d/i18n/texte.json, quelle/639v_daten_gehaeuse.py (Sekunden)
    python3 werkzeuge/gehaeuse_bauen.py --druck    # STL + 3MF neu (export5.py + plates5.py in einem Arbeitsordner): 3MF nach
                                                   #   hardware/gehaeuse/Druckdateien/, STL als ZIP nach --ziel (Standard
                                                   #   /tmp/gehaeuse_dist) – dauert lange (Unterteil allein ca. 20–25 min)
    python3 werkzeuge/gehaeuse_bauen.py --druck52  # Variante v5.2: export52.py + plates52.py -> 3MF nach
                                                   #   hardware/gehaeuse/Druckdateien/v5-2/ (Unterteil allein ca. 30 min)
    python3 werkzeuge/gehaeuse_bauen.py --druck53  # Variante v5.3 (real-gehaeuse-v53): export53.py + plates53.py -> 3MF nach
                                                   #   hardware/gehaeuse/Druckdateien/v5-3/ (alle Teile, unveränderte als Kopie von v5.2)
    python3 werkzeuge/gehaeuse_bauen.py --3mf ORDNER  # die STL eines Ordners als einzelne, komprimierte 3MF nach
                                                   #   hardware/gehaeuse/Druckdateien/MoveEye_v5-1_<Teil>.3mf (nur numpy;
                                                   #   _2x / _4x: so viele Stück auf der Platte, Masse werden geprüft)
    python3 werkzeuge/gehaeuse_bauen.py --bilder   # Vorschaubilder mit prev51.py -> hardware/gehaeuse/Bilder/Vorschau_v5-1_*.png
    python3 werkzeuge/gehaeuse_bauen.py --pruefen  # passen Simulator-Modelle und Daten zur Quelle? (Exit 1 sonst; auch im
                                                   #   Selbsttest von MoveEye, Teil 639w)

Vereinfachen: das SDF-Modell wird grob abgetastet (export.mesh, Marching Cubes) und mit decimate.cluster_qem (Besitzers
Vertex-Clustering) vereinfacht. Koordinaten im Simulator: Meter, Ursprung = Kippachse auf der Pan-Achse (main.head /
main.head_pitch), Godot X = Modell y − AY, Y = Modell z − Kippachse, Z = Modell x − AX (vorne = PIR-Seite = −Z wie der Blick
des Kopfes in Grundstellung, v5.placed(0, 180)). Gruppen: base (Unterteil, dreht nicht), pan (dreht mit main.head),
tilt (kippt mit main.head_pitch). Prüfsumme: SHA-256 über Quellcode/*.py, bau.json und diese Datei (QUELLE_SHA).
Variante v5.2 (v52.py): Teile mit «art» v52 in bau.json; «ersetzt» nennt das Teil von v5.1, das sie ersetzen (Unterteil,
MOSFET-Platz, Kamerakabel) – Werkstatt («Variante v5.2 zeigen»), Szene (Weitwinkel «Im Gehäuse» / «Unterteil vorne») und
der Bau-Bereich lesen das aus modelle.json («variante», «ersetzt») bzw. bau.json («gehaeuse_v52», «wenn»: v52).
Benötigt: numpy, scipy, scikit-image (wie das Modell selbst).
"""
import argparse
import glob
import hashlib
import json
import math
import os
import shutil
import struct
import subprocess
import sys
import tempfile
import zipfile

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
GEH = os.path.join(REPO, "hardware", "gehaeuse")
QUELL = os.path.join(GEH, "Quellcode")
BAU = os.path.join(GEH, "bau.json")
SIMDIR = os.path.join(REPO, "simulator3d", "inhalte", "gehaeuse")
GD_OUT = os.path.join(REPO, "simulator3d", "scripts", "werkstatt_daten.gd")
TEXTE = os.path.join(REPO, "simulator3d", "i18n", "texte.json")
MW_OUT = os.path.join(REPO, "quelle", "639v_daten_gehaeuse.py")
LANGS = ("de", "en", "fr", "it", "rm")
MW3D_OUT = os.path.join(REPO, "quelle", "639vb_daten_bau3d.py")
# mw-bauen-transport: die Transportsicherung (bau.json «transport», Teile 29–33) als eigenes Modell – nicht in gehaeuse.glb (der
# Simulator und BAU3D_GLB bleiben gleich, git speichert so pro MoveEye-Version nur den kleinen Unterschied), in MoveEye als
# BAU3D_GLB_TRANSPORT, geladen erst mit dem Schalter «Transportsicherung zeigen»
TR_DIR = os.path.join(GEH, "Modelle")
TR_GLB = os.path.join(TR_DIR, "gehaeuse_transport.glb")
TR_JSON = os.path.join(TR_DIR, "gehaeuse_transport.json")
THREE = os.path.join(HIER, "three")
WEB3D_FILES = ("three.module.min.js", "loaders/GLTFLoader.js", "controls/OrbitControls.js", "utils/BufferGeometryUtils.js")
BAU_KEYS = ("varianten", "variante_standard", "haendler", "druck", "werkzeug", "schrauben", "sicherheit", "verkabelung", "software",
            "inbetriebnahme", "fehlersuche", "wartung", "extra_schritte", "druckdateien_einzeln", "farben",
            "version_v5", "gehaeuse_standard", "pakete", "bom_gruppen", "nachruesten")   # pakete: 08.12.2026 v6-Einkauf je Paket (639wd, werkstatt_v6.gd); nachruesten: 13.12.2026 «Nachrüsten (provisorisch)» in Drucken (639we, werkstatt_unterlagen.gd)       # mw-v6standard (07.12.2026): v6 ist der Standard, 5.x die ältere Version
import re as _re
ID_RE = _re.compile(r"^[a-z0-9_.\-:/#+%]*$")

# ---- Geometrie der Simulator-Teile -----------------------------------------------------------------------------------------
# id: (Gruppe, Abtastung h mm, Zellgrösse c mm, Farbe, aussen (am Gerät in der Szene), Explosion: Höhe mm, Streuung)
GEO = {
    "tub": ("base", 1.0, 4.0, "#3a73bf", True, 0, 0.0), "feet": ("base", 0.6, 2.0, "#333333", True, -35, 0.3),
    "tripod": ("base", 0.5, 1.0, "#b8b8bc", False, -18, 0.0), "speaker": ("base", 0.8, 1.6, "#e6d933", False, 95, 0.6),
    "pca": ("base", 0.5, 0.7, "#1a4db3", False, 120, 0.8), "elko": ("base", 0.5, 1.0, "#222a55", False, 120, 1.0),
    "pir": ("base", 0.5, 1.0, "#f7f7e6", False, 115, 1.0), "mic": ("base", 0.5, 1.0, "#1accc9", False, 120, 1.0),
    "ups": ("base", 0.8, 1.6, "#8cbf40", False, 100, 0.3), "pi": ("base", 0.5, 0.8, "#268c40", False, 150, 0.3),
    "cooler": ("base", 0.6, 1.2, "#1f1f1f", False, 180, 0.3), "shelf": ("base", 0.6, 1.6, "#4d80cc", False, 125, 0.9),
    "charger": ("base", 0.5, 0.8, "#1a8c4d", False, 150, 0.9), "pam": ("base", 0.5, 0.8, "#d94d99", False, 150, 0.9),
    "ina": ("base", 0.5, 0.8, "#1a4dcc", False, 150, 0.9), "mosfet": ("base", 0.5, 0.7, "#8c5933", False, 135, 1.2),
    "buck": ("base", 0.5, 0.7, "#d93333", False, 135, 1.2), "relay": ("base", 0.5, 0.7, "#3359d9", False, 140, 1.1),
    "hub": ("base", 0.6, 1.2, "#66666f", False, 130, 0.9), "soundcard": ("base", 0.5, 1.0, "#f2f2f2", False, 145, 0.9),
    "mpu": ("base", 0.5, 0.7, "#8033cc", False, 90, 1.0), "bme": ("base", 0.5, 0.7, "#991a99", False, 135, 1.2),
    "cable_usb": ("base", 0.7, 1.4, "#202020", False, 165, 0.5), "cable_power": ("base", 0.7, 1.4, "#c0392b", False, 110, 0.5),
    "jacks": ("base", 0.6, 1.2, "#4d4d4d", True, 30, 1.6), "fuse": ("base", 0.5, 1.0, "#e74c3c", False, 150, 1.0),
    "ledlight": ("base", 0.4, 0.8, "#2ecc71", True, 30, 1.6), "relayjack": ("base", 0.6, 1.2, "#4d4d4d", True, 20, 1.6),
    "probe": ("base", 0.6, 1.2, "#bfbfc7", True, -60, 0.0), "plug": ("base", 0.5, 1.6, "#262626", True, 0, 1.5),
    "lid": ("base", 0.8, 3.5, "#5999e6", True, 230, 0.0), "servo1": ("base", 0.6, 1.2, "#264099", False, 205, 0.0),
    "balls": ("base", 0.6, 1.4, "#ccccd1", False, 258, 0.0), "cable_servo": ("base", 0.7, 1.4, "#e67e22", False, 200, 0.5),
    "horn1": ("pan", 0.4, 0.8, "#e6e6e6", False, 272, 0.0), "turntable": ("pan", 0.7, 2.5, "#f28c26", True, 290, 0.0),
    "yoke": ("pan", 0.6, 2.2, "#f28c26", True, 330, 0.0), "horn2": ("pan", 0.4, 0.8, "#e6e6e6", False, 330, 1.4),
    "arm2": ("pan", 0.6, 2.2, "#f28c26", True, 335, 1.2), "lamp1": ("pan", 0.5, 1.8, "#f28c26", True, 335, 1.4),
    "lamp2": ("pan", 0.5, 1.8, "#f28c26", True, 335, 1.4), "alu": ("pan", 0.4, 0.8, "#bfbfc7", False, 335, 1.8),
    "lens_w": ("pan", 0.5, 1.0, "#fff299", True, 335, 2.1), "lens_ir": ("pan", 0.5, 1.0, "#bf1a1a", True, 335, 2.1),
    "cable_cam": ("base", 0.7, 1.4, "#d9c27a", False, 280, 0.0),
    "head": ("tilt", 0.6, 2.2, "#38383f", True, 400, 0.0), "side": ("tilt", 0.6, 2.2, "#595961", True, 400, 2.5),
    "servo2": ("tilt", 0.6, 1.2, "#264099", False, 400, 1.5), "cam3": ("tilt", 0.4, 0.8, "#991a1a", True, 400, 3.0),
    "therm": ("tilt", 0.4, 0.8, "#8c268c", True, 400, 3.0),
    "wide": ("base", 0.4, 0.8, "#b33333", False, 115, 1.5), "irled": ("base", 0.4, 0.8, "#7f1a1a", False, 115, 1.5),
    "buttons": ("base", 0.5, 1.0, "#e6b800", False, 40, 1.5), "sled": ("tilt", 0.4, 0.8, "#f2f2f2", False, 450, 0.0),
    # Variante v5.2 (echtes Unterteil aus v52.py, 01.11.2026)
    "tub52": ("base", 0.8, 3.0, "#3a73bf", True, 0, 0.0), "mosfet52": ("base", 0.5, 0.7, "#8c5933", False, 135, 1.2),
    "cable_cam1": ("base", 0.7, 1.4, "#d9c27a", False, 165, 0.5), "cable_cam0_52": ("base", 0.7, 1.4, "#d9c27a", False, 280, 0.0),
    "plug52": ("base", 0.5, 1.6, "#262626", True, 0, 1.5), "sdplug": ("base", 0.3, 0.6, "#262626", True, 0, 1.5),
    "head52": ("tilt", 0.6, 2.2, "#38383f", True, 400, 0.0), "diff52": ("tilt", 0.3, 0.6, "#f2f2f2", True, 450, 0.0),
    "resplug": ("base", 0.3, 0.6, "#262626", True, 20, 1.6), "lampdrv": ("base", 0.5, 0.7, "#c8a2c8", False, 130, 1.2),
    "fuseh": ("base", 0.5, 0.8, "#e74c3c", False, 120, 0.8), "sockel": ("base", 0.6, 1.4, "#4d80cc", False, 90, 0.3),
    "wplug": ("base", 0.3, 0.6, "#9a9ea3", True, 0, 1.5),     # 12 Blindstopfen im Weitwinkel-Fenster (Szene ohne Weitwinkel im Gehäuse)
    "irplug": ("base", 0.3, 0.6, "#9a9ea3", True, 0, 1.5),    # 19 Stopfen im IR-Modul-Loch (Szene ohne IR-Modul / Weitwinkel)
    # real-einzelteil-2 (01.11.2026): die 4 Füsse einzeln (wie auf der Druckplatte) und die übrigen Stopfen aus v52.py
    # (eingesetzt, nur Werkstatt / Druckplatten: «ohne» = nur ohne dieses Teil, darum nicht «aussen» – die Szene bleibt gleich)
    "feet2": ("base", 0.6, 2.0, "#333333", True, -35, 0.3), "feet3": ("base", 0.6, 2.0, "#333333", True, -35, 0.3),
    "feet4": ("base", 0.6, 2.0, "#333333", True, -35, 0.3),
    "thplug": ("tilt", 0.2, 0.4, "#9a9ea3", False, 400, 3.0), "dsplug": ("base", 0.15, 0.3, "#9a9ea3", False, -60, 0.0),
    "rlplug": ("base", 0.2, 0.4, "#9a9ea3", False, 20, 1.6), "micplug": ("base", 0.12, 0.25, "#9a9ea3", False, 120, 1.0),
    "llplug": ("base", 0.12, 0.25, "#9a9ea3", False, 30, 1.6),
    # real-gehaeuse-v53 (02.11.2026): Variante v5.3 aus v53.py – Unterteil mit Einsätzen, Akkuklappe, Einlass und Ösen; Deckel
    # mit Öse im Kabelkamin; Füsse in den Ecken; Luftkanal auf dem Active Cooler; Halter Wand / Baum; Kamerakabel über dem Kanal
    "tub53": ("base", 0.8, 3.5, "#3a73bf", True, 0, 0.0), "lid53": ("base", 0.8, 3.5, "#5999e6", True, 230, 0.0),
    "hatch": ("base", 0.5, 2.5, "#9a9ea3", True, -45, 0.0), "duct": ("base", 0.4, 1.6, "#9a9ea3", False, 190, 0.3),
    "holder": ("base", 0.8, 4.0, "#9a9ea3", False, -90, 0.0),
    "feet53": ("base", 0.6, 2.0, "#333333", True, -35, 0.3), "feet53_2": ("base", 0.6, 2.0, "#333333", True, -35, 0.3),
    "feet53_3": ("base", 0.6, 2.0, "#333333", True, -35, 0.3), "feet53_4": ("base", 0.6, 2.0, "#333333", True, -35, 0.3),
    "cable_cam1_53": ("base", 0.7, 1.4, "#d9c27a", False, 165, 0.5), "cable_cam0_53": ("base", 0.7, 1.4, "#d9c27a", False, 280, 0.0),
    # Gehäuse 5.4.0 (geh-transportkappe, 14.11.2026): 29 Transportsicherung aus kappe540.py, aufgesetzt; nicht in der Szene
    # («aussen» aus); in der Werkstatt nur mit dem Schalter «Transportsicherung zeigen» (bau.json «transport»: haube / schale)
    "kappe": ("base", 0.6, 2.5, "#9a9ea3", False, 470, 0.0),
    # 30 Drehsperre-Klammer aus klammer540.py (flach auf dem Deckel, sperrt Pan beim Transport) – ebenso «transport»
    "drehsperre": ("base", 0.3, 1.6, "#9a9ea3", False, 260, 0.0),
    # Gehäuse 5.5.0 (geh-schutzschale, 14.11.2026): 31 / 32 Schutzschale und 33 Stopfen aus schale550.py, aufgesetzt; ebenso
    # «transport» (nur im Rucksack auf dem Gerät)
    "schale_vorne": ("base", 0.6, 3.5, "#9a9ea3", False, 520, 0.0),
    "schale_hinten": ("base", 0.6, 3.5, "#9a9ea3", False, 520, 0.0),
    "schale_stopfen": ("base", 0.4, 2.5, "#9a9ea3", False, 520, 0.0),
}
AUSSEN_V52 = ("wide", "irled")      # in der Szene sichtbar, wenn v5.2 gewählt ist (Linse / IR-Modul im Fenster)
LITE_K = 2.3                         # Lite: Zellen so viel grösser


def quelle_dateien():
    fs = sorted(glob.glob(os.path.join(QUELL, "*.py"))) + [BAU, os.path.abspath(__file__)]
    return fs


def quelle_sha():
    """SHA-256 über die Quelle: Name + Inhalt jeder Datei (Quellcode/*.py, bau.json, dieses Werkzeug)"""
    h = hashlib.sha256()
    for p in quelle_dateien():
        h.update(os.path.relpath(p, REPO).replace(os.sep, "/").encode() + b"\0")
        with open(p, "rb") as f:
            h.update(f.read())
        h.update(b"\0")
    return h.hexdigest()


def sha_datei(p):
    with open(p, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def lade_bau():
    with open(BAU, encoding="utf-8") as f:
        return json.load(f)


def tx(v, lang):
    """ein Text aus bau.json in einer Sprache (einzelner Text = überall gleich)"""
    if isinstance(v, str):
        return v
    return v.get(lang) or (v.get("de") if lang == "rm" else v.get("en")) or v.get("de", "")


# ---- Modell: Teile in Grundstellung ---------------------------------------------------------------------------------------
def modell():
    """{id: SDF-Knoten in Modell-Koordinaten (mm)} – v5.placed(0, 180) + Kleinteile, Kabel und Variante v5.2 (nur Simulator)"""
    sys.path.insert(0, QUELL)
    import numpy as np
    import v5
    import pantilt as pt
    from csg import T, R, RM, U, D, box, cyl_x, cyl_y, cyl_z, Cyl
    P = v5.placed(0.0, 180.0)
    ZF, LX, LY, AX, AY, WALL = v5.ZF, v5.LX, v5.LY, v5.AX, v5.AY, v5.WALL

    def seg(p0, p1, d):
        p0, p1 = np.array(p0, float), np.array(p1, float)
        a = p1 - p0
        L = float(np.linalg.norm(a))
        e3 = a / L
        e1 = np.cross(e3, [0, 0, 1.0] if abs(e3[2]) < 0.9 else [1.0, 0, 0])
        e1 /= np.linalg.norm(e1)
        e2 = np.cross(e3, e1)
        return T(p0, RM(np.column_stack([e1, e2, e3]), Cyl(L, d=d, fn=16)))

    def kabel(pts, d):
        return U(*[seg(pts[i], pts[i + 1], d) for i in range(len(pts) - 1)])

    # real-einzelteil-2: die 4 Füsse einzeln (v5.placed: d["feet"] = alle 4) – gleiche Lage wie v5.py
    fp = ((10, 8), (LX - 10, 8), (10, LY - 8), (LX - 10, LY - 8))
    for k, (fx, fy) in zip(("feet", "feet2", "feet3", "feet4"), fp):
        P[k] = T([fx, fy, -6.0], v5.part_feet())
    tx_, ty_ = v5.TRIPOD_XY
    P["tripod"] = D(cyl_z(tx_, ty_, ZF + 0.3, ZF + 5.8, 11.0, fn=6), cyl_z(tx_, ty_, ZF, ZF + 7, 6.4))
    P["elko"] = cyl_z(60.0, 10.0, ZF + 8.0, ZF + 20.0, 8.0)
    P["mpu"] = box(52.0, 69.0, 50.0, 66.0, ZF + 0.5, ZF + 3.0)                      # flach auf dem Boden neben dem Stativdom
    P["bme"] = box(LX - 1.6, LX - 0.2, 30.0, 52.0, ZF + 30.0, ZF + 50.0)            # Lage geschätzt (Rückwand innen)
    P["fuse"] = U(box(158.0, 172.0, 83.5, 90.0, v5.SHELF_Z, v5.SHELF_Z + 7.0), cyl_x(86.7, v5.SHELF_Z + 3.5, 172.0, 176.0, 3.0))
    P["ledlight"] = U(cyl_x(v5.LED_Y, v5.LED_Z, LX - 6.0, LX + WALL + 0.5, 3.0), cyl_x(v5.LED_Y, v5.LED_Z, LX - 10.0, LX - 6.0, 3.6))
    px = v5.BAT_X0 + 1
    PI_Z = v5.PI_Z
    P["cable_cam"] = kabel([(v5.CHIM_X, AY, v5.TOPZ + 1.0), (v5.CHIM_X, AY, v5.TOPZ - 8.0), (px + 46.0, 30.0, PI_Z + 6.0), (px + 46.0, 22.0, PI_Z + 2.5)], 4.0)
    P["cable_servo"] = kabel([(AX - 14.0, AY - 7.0, v5.TOPZ - 22.0), (AX - 5.0, 20.0, ZF + 50.0), (55.0, 9.0, ZF + 49.0)], 3.0)
    P["cable_usb"] = kabel([(px + 86.0, 22.0, PI_Z + 9.0), (LX - 4.0, 30.0, PI_Z + 20.0), (100.0, 62.0, PI_Z + 22.0), (v5.HUB_X1 - 2.0, 76.0, ZF + v5.HUB_TRAY_Z + 6.0)], 4.0)
    P["cable_power"] = kabel([(v5.BAT_X0 + 2.0, 70.0, ZF + 14.0), (55.0, 70.0, ZF + 14.0), (8.0, 40.0, ZF + 22.0), (2.5, 22.0, ZF + 24.0)], 3.0)
    # Variante v5.2: echtes Unterteil und Kleinteile aus v52.py (Quellcode/), gleiche Koordinaten wie v5.py
    import v52
    P2 = v52.placed(0.0, 180.0, blinds=True)
    P["tub52"] = P2["tub"]
    P["mosfet52"] = P2["mosfet"]
    P["wide"] = P2["wcam"]
    P["irled"] = P2["irled"]
    P["cable_cam1"] = P2["cam1"]
    P["cable_cam0_52"] = P2["cam0"]
    P["plug52"] = P2["plug"]
    P["sdplug"] = P2["sdplug"]
    P["head52"] = P2["head"]
    P["diff52"] = P2["diff"]
    for k in ("resplug", "lampdrv", "fuseh", "sockel"):
        P[k] = P2[k]
    P["wplug"] = P2["blind_w"]                            # 12 Blindstopfen Weitwinkel (eingesetzt)
    # 19 Stopfen IR-Modul (v52.stopfen_ir_modul eingesetzt): Körper in der Hülse (x 0 … Hülse), Zapfen bündig im Wandloch
    P["irplug"] = U(cyl_x(v52.IRW_Y, v52.IRW_Z, 0.0, v52.IRW_SLEEVE_L, v52.IRW_MOD_D),
                    cyl_x(v52.IRW_Y, v52.IRW_Z, -WALL, 0.01, v52.IRW_LENS_D - 0.3))
    SP = v52.stopfen_placed(0.0, 180.0)                   # real-einzelteil-2: 18, 20, 21, 23, 24 eingesetzt
    for k, n in (("thplug", "st_therm"), ("dsplug", "st_ds18"), ("rlplug", "st_relay"), ("micplug", "st_mic"), ("llplug", "st_ll")):
        P[k] = SP[n]
    info52 = {"lens_mm": [round(float(x), 2) for x in v52.WL], "tilt_deg": v52.WC_TILT, "ir_typ": v52.IR_TYP,
              "ir_mm": [0.0, v52.IRW_Y, v52.IRW_Z] if v52.IR_TYP != "5mm" else [0.0, v52.IR_Y, v52.IR_Z]}
    P["buttons"] = U(*[cyl_x(y, 33.0, LX - 12.0, LX + WALL + 3.0, 12.0) for y in (10.5, 50.5)])
    # Variante v5.3 (v53.py): gleiche Koordinaten, ersetzt Unterteil v5.2, Deckel, Füsse und die Kamerakabel v5.2
    import v53
    P["tub53"] = v53.part_tub()
    P["lid53"] = v53.part_lid()
    P["hatch"] = v53.part_hatch()
    P["duct"] = v53.part_duct()
    P["holder"] = v53.part_holder()
    for k, (fx, fy) in zip(("feet53", "feet53_2", "feet53_3", "feet53_4"), v53.FEET53):
        P[k] = T([fx, fy, -6.0], v5.part_feet())
    P["cable_cam1_53"] = v52.kabel(v53.cable_cam1_pts())
    P["cable_cam0_53"] = v52.kabel(v53.cable_cam0_pts())
    # Gehäuse 5.4.0 (kappe540.py): 29 Transportsicherung, aufgesetzt auf das Gerät in Grundstellung (gleiche Koordinaten)
    import kappe540
    import klammer540
    P["kappe"] = kappe540.part_kappe()
    P["drehsperre"] = klammer540.part_klammer()
    # Gehäuse 5.5.0 (schale550.py): 31 / 32 Schutzschale mit 33 Stopfen, aufgesetzt (gleiche Koordinaten)
    import schale550
    P["schale_vorne"] = schale550.part_vorne()
    P["schale_hinten"] = schale550.part_hinten()
    P["schale_stopfen"] = schale550.part_stopfen()

    def tilt_frame(n):
        return T([AX, AY, v5.PAN_Z0], R([0, 0, 180.0], T([0, 0, pt.AXZ], n)))
    P["sled"] = tilt_frame(U(cyl_z(3.0, 8.0, pt.HH / 2 - 1.0, pt.HH / 2 + 7.5, 14.0, fn=32), cyl_z(3.0, 8.0, pt.HH / 2 + 7.5, pt.HH / 2 + 8.3, 9.0, fn=32)))
    org = np.array([AX, AY, v5.PAN_Z0 + pt.AXZ])
    return P, org, {"tilt_axis_mm": round(float(v5.PAN_Z0 + pt.AXZ), 2), "feet_mm": 6.0, "v52": info52}


def prim_mesh(node, seg=20):
    """Teile aus einfachen Körpern (Vereinigung von Quadern, Zylindern, Ringen – Platinen, Module, Kabel) direkt als Netz,
    ohne Abtasten: wenige Dreiecke, scharfe Kanten. None, wenn der Knoten Differenzen / Schnitte enthält (dann Marching
    Cubes + cluster_qem wie bei den Druckteilen)."""
    import numpy as np
    import csg
    if isinstance(node, csg.Cube):
        lo, hi = node.lo, node.hi
        v = np.array([[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])], float)
        f = np.array([[0, 1, 3], [0, 3, 2], [4, 6, 7], [4, 7, 5], [0, 4, 5], [0, 5, 1], [2, 3, 7], [2, 7, 6],
                      [0, 2, 6], [0, 6, 4], [1, 5, 7], [1, 7, 3]])
        return v, f
    if isinstance(node, csg.RBox):
        return prim_mesh(csg.Cube(node.lo, node.hi))
    if isinstance(node, csg.Cyl):
        n = 6 if node.fn == 6 else seg
        a = np.arange(n) * 2 * math.pi / n
        b = np.column_stack([np.cos(a) * node.r1, np.sin(a) * node.r1, np.zeros(n)])
        t = np.column_stack([np.cos(a) * node.r2, np.sin(a) * node.r2, np.full(n, node.h)])
        v = np.vstack([b, t, [[0, 0, 0], [0, 0, node.h]]])
        f = []
        for i in range(n):
            j = (i + 1) % n
            f += [[i, j, n + j], [i, n + j, n + i], [2 * n, j, i], [2 * n + 1, n + i, n + j]]
        return v, np.array(f)
    if isinstance(node, csg.Torus):
        nu, nv = 32, 8
        u, w = np.meshgrid(np.arange(nu) * 2 * math.pi / nu, np.arange(nv) * 2 * math.pi / nv, indexing="ij")
        R_, r_ = node.R, node.r
        v = np.column_stack([((R_ + r_ * np.cos(w)) * np.cos(u)).ravel(), ((R_ + r_ * np.cos(w)) * np.sin(u)).ravel(), (r_ * np.sin(w)).ravel()])
        f = []
        for i in range(nu):
            for k in range(nv):
                a0, a1 = i * nv + k, ((i + 1) % nu) * nv + k
                b0, b1 = i * nv + (k + 1) % nv, ((i + 1) % nu) * nv + (k + 1) % nv
                f += [[a0, a1, b1], [a0, b1, b0]]
        return v, np.array(f)
    if isinstance(node, csg.T):
        m = prim_mesh(node.c, seg)
        return None if m is None else (m[0] + node.v, m[1])
    if isinstance(node, csg.R):                           # also RM: world = local @ M^T
        m = prim_mesh(node.c, seg)
        return None if m is None else (m[0] @ node.M.T, m[1])
    if isinstance(node, csg.U):
        vs, fs, k = [], [], 0
        for c in node.c:
            m = prim_mesh(c, seg)
            if m is None:
                return None
            vs.append(m[0])
            fs.append(m[1] + k)
            k += len(m[0])
        return np.vstack(vs), np.vstack(fs)
    return None


def zu_godot(v, org):
    """Modell mm -> Godot m relativ zur Kippachse: X = y, Y = z, Z = x"""
    import numpy as np
    w = (v - org) / 1000.0
    return np.column_stack([w[:, 1], w[:, 2], w[:, 0]]).astype(np.float32)


def normalen(v, f, winkel=40.0):
    """Ecken-Normalen mit Kanten ab «winkel» Grad (scharfe Kanten bleiben scharf); gibt neue v, n, f zurück"""
    import numpy as np
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
    fn = np.cross(b - a, c - a)
    ar = np.linalg.norm(fn, axis=1, keepdims=True)
    fn = fn / np.maximum(ar, 1e-20)
    cw = math.cos(math.radians(winkel))
    nv = len(v)
    corner_v = f.ravel()                                  # Ecke k -> Vertex
    corner_f = np.repeat(np.arange(len(f)), 3)
    order = np.argsort(corner_v, kind="stable")
    cv, cf = corner_v[order], corner_f[order]
    start = np.searchsorted(cv, np.arange(nv + 1))
    cn = np.zeros((len(corner_v), 3))
    deg = np.diff(start)
    for d in np.unique(deg):                              # alle Vertices mit gleich vielen Ecken auf einmal
        if d == 0:
            continue
        vs = np.nonzero(deg == d)[0]
        idx = start[vs][:, None] + np.arange(d)[None, :]   # (V, d) -> Ecken-Positionen in order
        F = fn[cf[idx]]                                     # (V, d, 3)
        W = ar[cf[idx], 0][..., None]                       # Flächengewicht
        dots = np.einsum("vik,vjk->vij", F, F)              # (V, d, d)
        m = (dots >= cw).astype(float)
        s = np.einsum("vij,vjk->vik", m, F * W)
        s /= np.maximum(np.linalg.norm(s, axis=2, keepdims=True), 1e-20)
        cn[order[idx.ravel()]] = s.reshape(-1, 3)
    q = np.round(cn * 64).astype(np.int32)
    key = np.column_stack([corner_v, q])
    uk, inv = np.unique(key, axis=0, return_inverse=True)
    inv = inv.ravel()
    nv2 = np.zeros((len(uk), 3))
    np.add.at(nv2, inv, cn)
    nv2 /= np.maximum(np.linalg.norm(nv2, axis=1, keepdims=True), 1e-20)
    return v[uk[:, 0]], nv2.astype(np.float32), inv.reshape(-1, 3)


def schreibe_glb(pfad, teile):
    """teile: [(name, v float32 (N,3), n float32 (N,3), f int (M,3), farbe '#rrggbb')] -> GLB (glTF 2.0, ein Puffer)"""
    import numpy as np
    blobs, views, accs, meshes, nodes, mats = [], [], [], [], [], []
    off = 0

    def add(arr, target, comp, typ, mn=None, mx=None):
        nonlocal off
        b = arr.tobytes()
        pad = (-len(b)) % 4
        blobs.append(b + b"\0" * pad)
        views.append({"buffer": 0, "byteOffset": off, "byteLength": len(b), "target": target})
        off += len(b) + pad
        a = {"bufferView": len(views) - 1, "componentType": comp, "count": int(arr.shape[0] if arr.ndim > 1 else arr.size), "type": typ}
        if mn is not None:
            a["min"], a["max"] = mn, mx
        accs.append(a)
        return len(accs) - 1
    for name, v, n, f, col in teile:
        ia = add(v, 34962, 5126, "VEC3", [float(x) for x in v.min(0)], [float(x) for x in v.max(0)])
        ib = add(n, 34962, 5126, "VEC3")
        big = len(v) > 65535
        idx = f.astype(np.uint32 if big else np.uint16).ravel()
        ic = add(idx, 34963, 5125 if big else 5123, "SCALAR")
        r, g, b_ = (int(col[i:i + 2], 16) / 255.0 for i in (1, 3, 5))
        mats.append({"name": name, "pbrMetallicRoughness": {"baseColorFactor": [r, g, b_, 1.0], "metallicFactor": 0.0,
                     "roughnessFactor": 0.7}, "doubleSided": True})
        meshes.append({"name": name, "primitives": [{"attributes": {"POSITION": ia, "NORMAL": ib}, "indices": ic, "material": len(mats) - 1}]})
        nodes.append({"name": name, "mesh": len(meshes) - 1})
    binb = b"".join(blobs)
    gl = {"asset": {"version": "2.0", "generator": "MoveEye werkzeuge/gehaeuse_bauen.py"}, "scene": 0,
          "scenes": [{"nodes": list(range(len(nodes)))}], "nodes": nodes, "meshes": meshes, "materials": mats,
          "accessors": accs, "bufferViews": views, "buffers": [{"byteLength": len(binb)}]}
    js = json.dumps(gl, separators=(",", ":")).encode()
    js += b" " * ((-len(js)) % 4)
    with open(pfad, "wb") as fh:
        fh.write(struct.pack("<III", 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(binb)))
        fh.write(struct.pack("<II", len(js), 0x4E4F534A) + js)
        fh.write(struct.pack("<II", len(binb), 0x004E4942) + binb)


def baue_sim(nur=None):
    import numpy as np
    import time
    bau = lade_bau()
    ids = [t["id"] for t in bau["teile"]]
    rowd = {t["id"]: t for t in bau["teile"]}
    fehlt = [i for i in ids if i not in GEO] + [i for i in GEO if i not in ids]
    if fehlt:
        sys.exit("bau.json und GEO passen nicht zusammen: " + ", ".join(fehlt))
    sys.path.insert(0, QUELL)
    from export import mesh
    from decimate import cluster_qem
    P, org, info = modell()
    farben = bau.get("farben") or {}
    kopf = {k: farben["kopf"] for k in farben.get("kopf_teile", [])} if farben.get("kopf") else {}
    if farben.get("grau"):                                # ein Grau für alle «grau_teile» (ein Eintrag in bau.json)
        kopf.update({k: farben["grau"] for k in farben.get("grau_teile", [])})
    kopf.update({k: v for k, v in farben.items() if k in GEO and isinstance(v, str) and v.startswith("#")})
    os.makedirs(SIMDIR, exist_ok=True)
    normal, lite, meta = [], [], []
    trp, trp_meta = [], []                                # Transportsicherung: eigenes Modell (TR_GLB)
    t_all = time.time()
    tub_c = None
    for i in ids:
        grp, h, c, col, aussen, lvl, spread = GEO[i]
        col = kopf.get(i, col)                            # Kopfteil in MoveEye-Orange (bau.json «farben»)
        aussen = aussen or i in AUSSEN_V52
        t0 = time.time()
        pm = prim_mesh(P[i])
        if pm is not None:                                # simple bodies: directly (Lite: fewer segments)
            v, f = v1, f1 = pm
        else:
            v, f = mesh(P[i], h)
            v1, f1 = cluster_qem(v, f, c)
        g = zu_godot(v1, org)
        gv, gn, gf = normalen(g, f1)
        if rowd[i].get("transport"):                      # nicht in gehaeuse.glb / modelle.json (Simulator)
            trp.append((i, gv, gn, gf, col))
            trp_meta.append({"id": i, "gruppe": grp, "farbe": col, "aussen": False, "dreiecke": int(len(gf)), "transport": rowd[i]["transport"],
                             "mitte": [round(float(x), 4) for x in (g.min(0) + g.max(0)) / 2], "groesse": [round(float(x), 4) for x in g.max(0) - g.min(0)]})
            print(f"  {i:12s} {len(f):7d} -> {len(gf):6d} Dreiecke (Transportsicherung)  {time.time() - t0:5.1f}s", flush=True)
            continue
        normal.append((i, gv, gn, gf, col))
        e = {"id": i, "gruppe": grp, "farbe": col, "aussen": aussen, "dreiecke": int(len(gf)),
             "mitte": [round(float(x), 4) for x in (g.min(0) + g.max(0)) / 2], "groesse": [round(float(x), 4) for x in g.max(0) - g.min(0)]}
        if rowd[i].get("art") == "v52":
            e["variante"] = "5.2"
        elif rowd[i].get("art") == "v53":
            e["variante"] = "5.3"
        if rowd[i].get("ersetzt"):
            e["ersetzt"] = rowd[i]["ersetzt"]
        if rowd[i].get("ohne"):                          # nur sichtbar ohne dieses Teil (12 Blindstopfen: ohne Weitwinkel)
            e["ohne"] = rowd[i]["ohne"]
        if aussen:
            v2, f2 = prim_mesh(P[i], 10) if pm is not None else cluster_qem(v, f, c * LITE_K)
            lv, ln, lf = normalen(zu_godot(v2, org), f2)
            lite.append((i, lv, ln, lf, col))
            e["dreiecke_lite"] = int(len(lf))
        if i == "tub":
            tub_c = e["mitte"]
        meta.append(e)
        print(f"  {i:12s} {len(f):7d} -> {len(gf):6d} Dreiecke{'  Lite ' + str(e.get('dreiecke_lite')) if aussen else ''}  {time.time() - t0:5.1f}s", flush=True)
    for e in meta + trp_meta:                            # Explosion (Werkstatt): Höhe + Streuung vom Mittelpunkt der Gruppe weg
        grp, _h, _c, _col, _a, lvl, spread = GEO[e["id"]]
        if e.get("ersetzt") and e["id"] not in ("tub52", "head52", "plug52", "tub53", "lid53"):                     # v5.2: wie das ersetzte Teil auseinanderfliegen
            grp, _h, _c, _col, _a, lvl, spread = GEO[e["ersetzt"]]
        ax_ = [0.0, 0.0, tub_c[2]] if grp == "base" else [0.0, 0.0, 0.0]
        e["explosion"] = [round((e["mitte"][0] - ax_[0]) * spread, 4), round(lvl / 1000.0, 4), round((e["mitte"][2] - ax_[2]) * spread, 4)]
    schreibe_glb(os.path.join(SIMDIR, "gehaeuse.glb"), normal)
    if trp:
        os.makedirs(TR_DIR, exist_ok=True)
        schreibe_glb(TR_GLB, trp)
        with open(TR_JSON, "w", encoding="utf-8") as fh:
            fh.write(json.dumps({"_hinweis": "Erzeugt von werkzeuge/gehaeuse_bauen.py --sim – nicht von Hand ändern. Transportsicherung "
                                             "(bau.json «transport»): eigenes Modell, Koordinaten wie gehaeuse.glb; MoveEye BAU3D_GLB_TRANSPORT.",
                                 "quelle_sha256": quelle_sha(), "glb_sha256": sha_datei(TR_GLB), "teile": trp_meta},
                                ensure_ascii=False, indent=1) + "\n")
    schreibe_glb(os.path.join(SIMDIR, "gehaeuse_lite.glb"), lite)
    for fn in ("gehaeuse.glb", "gehaeuse_lite.glb"):
        with open(os.path.join(SIMDIR, fn + ".import"), "w") as fh:
            fh.write('[remap]\n\nimporter="keep"\n')
    man = {"_hinweis": "Erzeugt von werkzeuge/gehaeuse_bauen.py aus hardware/gehaeuse/ – nicht von Hand ändern. "
                       "Koordinaten: Meter, Ursprung Kippachse (main.head_pitch), Godot X = Modell y, Y = z, Z = x (vorne = −Z).",
           "version": bau.get("version_v5") or bau["version"], "quelle_sha256": quelle_sha(),   # mw-v6standard: this is the 5.x model
           "dateien": {fn: sha_datei(os.path.join(SIMDIR, fn)) for fn in ("gehaeuse.glb", "gehaeuse_lite.glb")},
           "dreiecke": sum(e["dreiecke"] for e in meta), "dreiecke_aussen": sum(e["dreiecke"] for e in meta if e["aussen"]),
           "dreiecke_lite": sum(e.get("dreiecke_lite", 0) for e in meta),
           "kippachse_ueber_boden_m": round(info["tilt_axis_mm"] / 1000.0, 4), "fuesse_m": info["feet_mm"] / 1000.0,
           "v52": {"_hinweis": "Weitwinkel-Kamera und IR-LED im Unterteil v5.2 (v52.py): Linse / IR in Modell-mm "
                               "(x 0 = Stirnwand innen, z 0 = Bodenunterseite), relativ zur Kippachse in m (Godot X, Y, Z)",
                   "linse_mm": info["v52"]["lens_mm"], "neigung_grad": info["v52"]["tilt_deg"], "ir_typ": info["v52"]["ir_typ"],
                   "linse_m": [round(float(x), 4) for x in zu_godot(np.array([info["v52"]["lens_mm"]]), org)[0]],
                   "ir_m": [round(float(x), 4) for x in zu_godot(np.array([info["v52"]["ir_mm"]]), org)[0]],
                   "teile": [e["id"] for e in meta if e.get("variante") == "5.2"],
                   "ersetzt": {e["id"]: e["ersetzt"] for e in meta if e.get("ersetzt") and e.get("variante") != "5.3"}},
           "v53": {"_hinweis": "Variante v5.3 (v53.py, baut auf v5.2 auf): Teile mit «variante» 5.3, «ersetzt» nennt das Teil von v5.2 / v5.1",
                   "teile": [e["id"] for e in meta if e.get("variante") == "5.3"],
                   "ersetzt": {e["id"]: e["ersetzt"] for e in meta if e.get("ersetzt") and e.get("variante") == "5.3"}},
           "farben": {"kopf": farben.get("kopf", ""), "kopf_teile": farben.get("kopf_teile", []),
                      "grau": farben.get("grau", ""), "grau_teile": farben.get("grau_teile", [])},
           "teile": meta}
    with open(os.path.join(SIMDIR, "modelle.json"), "w", encoding="utf-8") as fh:
        fh.write(json.dumps(man, ensure_ascii=False, indent=1) + "\n")
    print(f"Simulator-Modelle: {man['dreiecke']} Dreiecke (aussen {man['dreiecke_aussen']}, Lite {man['dreiecke_lite']}), "
          f"{os.path.getsize(os.path.join(SIMDIR, 'gehaeuse.glb')) // 1024} KB + {os.path.getsize(os.path.join(SIMDIR, 'gehaeuse_lite.glb')) // 1024} KB, "
          f"{time.time() - t_all:.0f}s")


# ---- Texte: Simulator (werkstatt_daten.gd + texte.json) und MoveEye (639v) -------------------------------------------------
def gd_str(s):
    return json.dumps(s, ensure_ascii=False)


def baue_texte():
    bau = lade_bau()
    bom = {b["id"]: b for b in bau["bom"]}
    sha = quelle_sha()
    for t in bau["teile"]:
        if t.get("bom") and t["bom"] not in bom:
            sys.exit(f"Teil {t['id']}: Materialliste-Eintrag {t['bom']} fehlt")
        if t.get("schritt") and not 1 <= t["schritt"] <= len(bau["schritte"]):
            sys.exit(f"Teil {t['id']}: Schritt {t['schritt']} fehlt")
    pairs = {}                                            # German -> {en, fr, it, rm}
    keep_old = set()                                      # keys where an existing translation in texte.json stays

    def de(v):
        d = tx(v, "de")
        if any(ch.isalpha() for ch in d):
            pairs[d] = {L: tx(v, L) for L in LANGS[1:]}
        return d
    L = ["extends RefCounted", "## Gehäuse v5.1 für die Werkstatt (werkstatt.gd) – erzeugt von werkzeuge/gehaeuse_bauen.py aus",
         "## hardware/gehaeuse/bau.json. NICHT VON HAND ÄNDERN (Texte dort ändern, dann «gehaeuse_bauen.py --texte»).",
         "## Texte deutsch (T.t übersetzt sie, Übersetzungen kommen aus bau.json in i18n/texte.json).", "",
         f"const QUELLE_SHA := {gd_str(sha)}", f"const VERSION := {gd_str(bau['version'])}",
         f"const KOPF_FARBE := {gd_str((bau.get('farben') or {}).get('kopf', ''))}   # Kopfteil (dreht / neigt) in MoveEye-Orange",
         f"const KOPF_TEILE := {gd_str((bau.get('farben') or {}).get('kopf_teile', []))}",
         f"const GRAU := {gd_str((bau.get('farben') or {}).get('grau', ''))}   # Unterteil, Deckel, Zwischenboden, Füsse, Stopfen",
         f"const GRAU_TEILE := {gd_str((bau.get('farben') or {}).get('grau_teile', []))}", f"const MASSE := {gd_str(de(bau['masse']))}",
         "# Materialliste: id -> [Menge, Bezeichnung, Teilenummer, Gruppe]", "const BOM := {"]
    for b in bau["bom"]:
        for k in (b["nr"], b["menge"]):                   # part numbers and quantities: the same in every language
            if any(ch.isalpha() for ch in k):
                pairs[k] = {Lg: k for Lg in LANGS[1:]}
        L.append(f"\t{gd_str(b['id'])}: [{gd_str(b['menge'])}, {gd_str(de(b['name']))}, {gd_str(b['nr'])}, {gd_str(de(bau['bom_gruppen'][b['gruppe']]))}],")
    L += ["}", "# Teile: [id, Art (druck | teil | kabel | v52), Name, Materialliste-id, Montageschritt (0 = keiner), Druckdatei,",
          "#         ersetzt (v5.2: dieses Teil von v5.1, sonst \"\")]", "const TEILE := ["]
    for t in bau["teile"]:
        if t.get("transport"):                            # Transportsicherung: nur MoveEye (eigener Abschnitt, eigenes Modell)
            continue
        if t.get("datei"):
            pairs[t["datei"]] = {Lg: t["datei"] for Lg in LANGS[1:]}
        nm = de(t["name"]) if t.get("name") else tx(bom[t["bom"]]["name"], "de")
        L.append(f"\t[{gd_str(t['id'])}, {gd_str(t['art'])}, {gd_str(nm)}, {gd_str(t.get('bom') or '')}, {int(t.get('schritt') or 0)}, {gd_str(t.get('datei', ''))}, {gd_str(t.get('ersetzt', ''))}],")
    L += ["]", "# Montage: [Titel v5.2, Text v5.2, Titel v5.1, Text v5.1, Titel v5.3, Text v5.3] (v5.2 = Standard; v5.1 / v5.3 für",
          "#          die Auswahl v5.1 / v5.3 – bau.json «v51» / «v53»)", "const SCHRITTE := ["]
    for s in bau["schritte"]:
        v1 = s.get("v51") or {"titel": s["titel"], "text": s["text"]}
        v3 = s.get("v53") or {"titel": s["titel"], "text": s["text"]}
        L.append(f"\t[{gd_str(de(s['titel']))}, {gd_str(de(s['text']))}, {gd_str(de(v1['titel']))}, {gd_str(de(v1['text']))}, "
                 f"{gd_str(de(v3['titel']))}, {gd_str(de(v3['text']))}],")
    L.append("]")
    # real-bauen: alles für «Bauen» (Varianten, Einkauf, Drucken, Werkzeug, Sicherheit, Verkabeln, Software, Inbetriebnahme,
    # Fehlersuche, Wartung) als ein Wörterbuch, Texte deutsch (T.t übersetzt), Kennungen bleiben
    def gd_tief(v):
        if isinstance(v, dict) and set(v) == set(LANGS):
            r = de(v)
            keep_old.add(r)                              # a text the simulator already has keeps its translation
            return r
        if isinstance(v, dict):
            return {k: gd_tief(x) for k, x in v.items() if not k.startswith("_")}
        if isinstance(v, list):
            return [gd_tief(x) for x in v]
        if isinstance(v, str) and any(ch.isalpha() for ch in v) and not ID_RE.match(v) and not v.startswith("http"):
            if v not in pairs:
                pairs[v] = {Lg: v for Lg in LANGS[1:]}
                keep_old.add(v)                          # names / part numbers: an existing translation stays
        return v
    bau_sim = {k: gd_tief(bau[k]) for k in BAU_KEYS if k in bau}
    bau_sim["bom_extra"] = {b["id"]: gd_tief({k: b[k] for k in ("preis", "haendler", "suche", "alt", "wenn", "optional", "gruppe") if k in b}) for b in bau["bom"]}
    L += ["# Bauen (real-bauen): Varianten, Einkauf, Drucken, Werkzeug, Sicherheit, Verkabeln, Software, Inbetriebnahme, Fehlersuche, Wartung",
          "const BAU := " + json.dumps(bau_sim, ensure_ascii=False, indent="\t")]
    for u in bau.get("ui_bauen") or []:                   # texts of the window «Bauen» (German key)
        pairs.setdefault(u["de"], {Lg: u[Lg] for Lg in LANGS[1:]})
        keep_old.add(u["de"])
    # Variante Gehäuse v5.2 (bau.json «gehaeuse_v52»): Name, Teile, ersetzte Teile, Druckdateien, NACHMESSEN – Werkstatt / «Bauen»
    L.append("# Gehäuse-Varianten: id -> {name, teile, ersetzt, druckdateien, anleitung, hinweis, nachmessen (deutsch, T.t übersetzt)}")
    L.append("const GEHAEUSE_VARIANTEN := {")
    for vid, v in [(k[9:], bau[k]) for k in ("gehaeuse_v52", "gehaeuse_v53") if bau.get(k)]:
        d = {"name": de(v["name"]), "teile": v.get("teile", []), "ersetzt": v.get("ersetzt", {}),
             "druckdateien": v.get("druckdateien", []), "anleitung": v.get("anleitung", ""),
             "hinweis": de(v["hinweis"]) if v.get("hinweis") else "", "nachmessen": [de(x) for x in v.get("nachmessen", [])]}
        L.append(f"\t{gd_str(vid)}: {gd_str(d)},")
    L.append("}")
    for k, v in (bau.get("ui_sim") or {}).items():        # texts of werkstatt.gd / mehr.gd (an existing translation stays)
        pairs[k] = {Lg: v.get(Lg, k) for Lg in LANGS[1:]}
        keep_old.add(k)
    with open(GD_OUT, "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")
    # texte.json: Übersetzungen eintragen (das Format schreibt werkzeuge/sim_texte.py; hier nur Werte setzen)
    with open(TEXTE, encoding="utf-8") as fh:
        T = json.load(fh)
    n = 0
    sys.path.insert(0, HIER)
    import sim_texte                                      # nur Texte eintragen, die der Simulator wirklich zeigt (sammelt)
    gefunden = set(sim_texte.collect()[0])
    for k, row in pairs.items():
        if k not in T and k not in gefunden:
            continue
        old = T.get(k) or {}
        new = {Lg: (old.get(Lg) if k in keep_old and old.get(Lg) else row.get(Lg)) or old.get(Lg, "") for Lg in LANGS[1:]}
        if old.get("?"):
            new["?"] = old["?"]
        if old != new:
            T[k] = new
            n += 1
    with open(TEXTE, "w", encoding="utf-8") as fh:
        fh.write(json.dumps(T, ensure_ascii=False, indent=1) + "\n")
    subprocess.run([sys.executable, os.path.join(HIER, "sim_texte.py")], check=True, stdout=subprocess.DEVNULL)   # sortiert, Bericht
    # MoveEye: die Daten (alle Sprachen) und die Texte der Seite /case (englischer Schlüssel -> de / fr / it / rm)
    mw = {"version": bau["version"], "stand": bau["stand"], "masse": bau["masse"], "bom_gruppen": bau["bom_gruppen"],
          "bom": bau["bom"], "teile": [{k: t[k] for k in ("id", "art", "bom", "schritt", "name", "datei", "farbe", "ersetzt", "wenn", "ohne", "transport") if k in t} for t in bau["teile"]],
          "schritte": bau["schritte"], "druckdateien": bau.get("druckdateien", []), "github": bau.get("github", ""),
          "gehaeuse_v52": bau.get("gehaeuse_v52", {}), "gehaeuse_v53": bau.get("gehaeuse_v53", {}), "farben": bau.get("farben", {})}
    for k in BAU_KEYS:                                   # real-bauen: dazu alles für die Seite «Bauen»
        if k in bau:
            mw[k] = bau[k]
    if bau.get("transport"):                             # mw-bauen-transport: eigener Abschnitt in Bauen → Drucken (nur MoveEye)
        mw["transport"] = {k: v for k, v in bau["transport"].items() if not k.startswith("_")}
    ui = bau.get("ui_mw") or {}
    ui2 = {u["en"]: {Lg: u[Lg] for Lg in ("de", "fr", "it", "rm")} for u in bau.get("ui_bauen") or []}
    js = json.dumps(mw, ensure_ascii=False, separators=(",", ":"))
    assert '"""' not in js and not js.endswith("\\")
    body = ['#@ MoveEye – Teil 639v: Daten Gehäuse v5.1 (Teile, Materialliste, Montage in 5 Sprachen) für die Seite «Gehäuse & Bau» (639w). '
            'Erzeugt von werkzeuge/gehaeuse_bauen.py aus hardware/gehaeuse/bau.json – NICHT VON HAND ÄNDERN. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.',
            "# ----------------------------------------------------------------------------",
            "# GEH_QUELLE_SHA: Prüfsumme der Quelle (hardware/gehaeuse/Quellcode/*.py, bau.json, werkzeuge/gehaeuse_bauen.py) – der",
            "# Selbsttest (639w) vergleicht sie im Repository mit der Quelle und mit simulator3d/inhalte/gehaeuse/modelle.json.",
            "# ----------------------------------------------------------------------------",
            f"GEH_QUELLE_SHA = {sha!r}",
            f'GEH_BAU = json.loads(r"""{js}""")',
            "GEH_UI_DE = " + json.dumps({k: v["de"] for k, v in ui.items()}, ensure_ascii=False),
            "GEH_UI_TRX = " + json.dumps({Lg: {k: v[Lg] for k, v in ui.items()} for Lg in ("fr", "it", "rm")}, ensure_ascii=False),
            "# real-bauen: Texte der Seite «Bauen» (englischer Schlüssel; vorhandene Übersetzungen von MoveEye gehen vor, 639w)",
            "GEH_UI2_DE = " + json.dumps({k: v["de"] for k, v in ui2.items()}, ensure_ascii=False),
            "GEH_UI2_TRX = " + json.dumps({Lg: {k: v[Lg] for k, v in ui2.items()} for Lg in ("fr", "it", "rm")}, ensure_ascii=False), ""]
    with open(MW_OUT, "w", encoding="utf-8") as fh:
        fh.write("\n".join(body))
    baue_web3d(sha)
    print(f"Texte: {len(pairs)} (davon {n} in texte.json neu/geändert) -> werkstatt_daten.gd, texte.json, quelle/639v_daten_gehaeuse.py")


def baue_web3d(sha):
    """real-bauen: three.js (werkzeuge/three/) und gehaeuse.glb gepackt (gzip + base64) für MoveEye (/bau3d/…, /build/gehaeuse.glb):
    der Pi liefert die 3D-Werkstatt selbst aus – ohne Internet und ohne Simulator. bauen.py lagert die grossen Texte ins Zusatz-ZIP aus."""
    import base64
    import gzip
    files = {}
    for rel in WEB3D_FILES:
        with open(os.path.join(THREE, rel), "rb") as fh:
            files[rel] = fh.read()
    with open(os.path.join(SIMDIR, "gehaeuse.glb"), "rb") as fh:
        glb = fh.read()
    pk = lambda b: base64.b64encode(gzip.compress(b, 9, mtime=0)).decode()
    out = ['#@ MoveEye – Teil 639vb: 3D-Werkstatt im Browser – three.js r160 (MIT, werkzeuge/three/) und das Gehäuse-Modell gehaeuse.glb '
           '(simulator3d/inhalte/gehaeuse/), gzip + base64. Erzeugt von werkzeuge/gehaeuse_bauen.py --texte – NICHT VON HAND ÄNDERN. '
           'Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt (die grossen Texte kommen ins Zusatz-ZIP).',
           "# ----------------------------------------------------------------------------",
           "# BAU3D: Pfad -> [sha256 der Datei, gzip+base64]; BAU3D_GLB: [sha256, Grösse, gzip+base64]. Ausgeliefert von 639w (/bau3d/<pfad>,",
           "# /build/gehaeuse.glb) mit Content-Encoding gzip. Der Selbsttest vergleicht die Prüfsummen im Repository mit den Quellen.",
           "# ----------------------------------------------------------------------------",
           f"BAU3D_QUELLE_SHA = {sha!r}",
           "BAU3D = {"]
    for rel, b in files.items():
        out.append(f"    {rel!r}: [{hashlib.sha256(b).hexdigest()!r}, {pk(b)!r}],")
    with open(os.path.join(SIMDIR, "modelle.json"), encoding="utf-8") as fh:
        man = json.load(fh)
    mod = {"kippachse_ueber_boden_m": man.get("kippachse_ueber_boden_m"), "fuesse_m": man.get("fuesse_m"),
           "teile": [{k: e[k] for k in ("id", "gruppe", "aussen", "mitte", "explosion", "farbe", "ohne", "transport") if k in e} for e in man.get("teile", [])]}
    trg, trm = b"", []
    if os.path.exists(TR_GLB) and os.path.exists(TR_JSON):
        with open(TR_GLB, "rb") as fh:
            trg = fh.read()
        with open(TR_JSON, encoding="utf-8") as fh:
            trm = [{k: e[k] for k in ("id", "gruppe", "aussen", "mitte", "explosion", "farbe", "transport") if k in e} for e in json.load(fh).get("teile", [])]
    out += ["}", f"BAU3D_GLB = [{hashlib.sha256(glb).hexdigest()!r}, {len(glb)}, {pk(glb)!r}]",
            "# aus simulator3d/inhalte/gehaeuse/modelle.json: Gruppe, aussen, Mitte und Explosion pro Teil (wie die Werkstatt im Simulator)",
            "BAU3D_MODELLE = json.loads(" + repr(json.dumps(mod, ensure_ascii=False, separators=(",", ":"))) + ")",
            "# Transportsicherung (hardware/gehaeuse/Modelle/gehaeuse_transport.glb): eigenes Modell, erst mit dem Schalter geladen",
            f"BAU3D_GLB_TRANSPORT = [{hashlib.sha256(trg).hexdigest()!r}, {len(trg)}, {pk(trg)!r}]" if trg else "BAU3D_GLB_TRANSPORT = []",
            "BAU3D_MODELLE_TRANSPORT = json.loads(" + repr(json.dumps(trm, ensure_ascii=False, separators=(",", ":"))) + ")", ""]
    with open(MW3D_OUT, "w", encoding="utf-8") as fh:
        fh.write("\n".join(out))
    print(f"3D im Browser: {os.path.getsize(MW3D_OUT) // 1024} KB -> {os.path.relpath(MW3D_OUT, REPO)}")


# ---- Prüfen --------------------------------------------------------------------------------------------------------------
def pruefen():
    probs = []
    sha = quelle_sha()
    mp = os.path.join(SIMDIR, "modelle.json")
    if not os.path.exists(mp):
        probs.append("simulator3d/inhalte/gehaeuse/modelle.json fehlt – gehaeuse_bauen.py --sim")
    else:
        with open(mp, encoding="utf-8") as fh:
            man = json.load(fh)
        if man.get("quelle_sha256") != sha:
            probs.append("Simulator-Modelle passen nicht zur Quelle (Prüfsumme) – gehaeuse_bauen.py --sim")
        for fn, h in (man.get("dateien") or {}).items():
            p = os.path.join(SIMDIR, fn)
            if not os.path.exists(p) or sha_datei(p) != h:
                probs.append(f"{fn}: fehlt oder verändert")
            if not os.path.exists(p + ".import"):
                probs.append(f"{fn}.import fehlt (importer keep)")
    if any(t.get("transport") for t in lade_bau()["teile"]):
        try:
            with open(TR_JSON, encoding="utf-8") as fh:
                tj = json.load(fh)
            if tj.get("quelle_sha256") != sha or tj.get("glb_sha256") != sha_datei(TR_GLB):
                probs.append("Modell der Transportsicherung passt nicht zur Quelle – gehaeuse_bauen.py --sim")
        except (OSError, ValueError):
            probs.append("hardware/gehaeuse/Modelle/gehaeuse_transport.glb / .json fehlt – gehaeuse_bauen.py --sim")
    for p, needle in ((GD_OUT, f'const QUELLE_SHA := "{sha}"'), (MW_OUT, f"GEH_QUELLE_SHA = {sha!r}")):
        if not os.path.exists(p) or needle not in open(p, encoding="utf-8").read():
            probs.append(os.path.relpath(p, REPO) + " ist nicht aktuell – gehaeuse_bauen.py --texte")
    for p in glob.glob(os.path.join(GEH, "Druckdateien", "**", "*.3mf"), recursive=True):
        try:
            with zipfile.ZipFile(p) as z:
                assert "3D/3dmodel.model" in z.namelist()
        except Exception:
            probs.append(os.path.basename(p) + ": kein gültiges 3MF")
    for p in probs:
        print("FEHLER:", p)
    if not probs:
        print("Gehäuse: Simulator-Modelle und Daten passen zur Quelle (" + sha[:12] + ")")
    return not probs


# ---- einzelne 3MF aus STL (real-bauen) ------------------------------------------------------------------------------------
DRUCK_PREFIX = "MoveEye_v5-1_"


def lies_stl(p):
    """binäre STL -> Dreiecks-Ecken (N*3, 3) float64"""
    import numpy as np
    with open(p, "rb") as fh:
        b = fh.read()
    n = struct.unpack("<I", b[80:84])[0]
    if 84 + 50 * n != len(b):
        sys.exit(p + ": keine binäre STL")
    a = np.frombuffer(b, dtype=np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")]), count=n, offset=84)
    return a["v"].reshape(-1, 3).astype(np.float64)


def _zahl(x):
    s = ("%.3f" % x).rstrip("0").rstrip(".")
    s = s.replace("-0.", "-.") if s.startswith("-0.") else (s[1:] if s.startswith("0.") else s)
    return "0" if s in ("", "-0", "-") else s


def schreibe_3mf_teil(pfad, name, tri, stueck=1):
    """ein Teil als 3MF (Ecken gemeinsam, 0,001 mm, Deflate 9); stueck > 1: so viele Exemplare nebeneinander auf der Platte
    (ein Objekt, mehrere Einträge im «build» – die Datei wird dadurch nicht grösser). -> (Dreiecke, Masse mm)"""
    import numpy as np
    uv, inv = np.unique(np.round(tri, 3), axis=0, return_inverse=True)
    f = inv.reshape(-1, 3)
    f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]
    first = np.full(len(uv), 1 << 60)
    u_, i_ = np.unique(f.ravel(), return_index=True)
    first[u_] = i_
    perm = np.argsort(first, kind="stable")              # Ecken in der Reihenfolge der ersten Verwendung (packt besser)
    remap = np.empty_like(perm)
    remap[perm] = np.arange(len(perm))
    uv, f = uv[perm][:len(u_)], remap[f]
    lo, hi = uv.min(0), uv.max(0)
    ext = hi - lo
    vs = "".join('<vertex x="%s" y="%s" z="%s"/>' % (_zahl(x), _zahl(y), _zahl(z)) for x, y, z in uv)
    ts = "".join('<triangle v1="%d" v2="%d" v3="%d"/>' % (a, b, c) for a, b, c in f)
    cols = min(stueck, 2 if stueck <= 2 else 2)
    items = []
    for k in range(stueck):
        cx = 128 - (lo[0] + hi[0]) / 2 + (k % cols - (cols - 1) / 2) * (ext[0] + 6)
        cy = 128 - (lo[1] + hi[1]) / 2 + (k // cols - ((stueck + cols - 1) // cols - 1) / 2) * (ext[1] + 6)
        items.append('<item objectid="1" transform="1 0 0 0 1 0 0 0 1 %.2f %.2f %.2f"/>' % (cx, cy, -lo[2]))
    model = ('<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" '
             'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02"><metadata name="Title">MoveEye v5.1 %s</metadata>'
             '<metadata name="Designer">Elektro</metadata><resources><object id="1" name="%s" type="model"><mesh>'
             '<vertices>%s</vertices><triangles>%s</triangles></mesh></object></resources><build>%s</build></model>') % (
        name, name, vs, ts, "".join(items))
    zi = lambda n: zipfile.ZipInfo(n, (2026, 1, 1, 0, 0, 0))
    with zipfile.ZipFile(pfad, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for n, d in (("[Content_Types].xml", '<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>'),
                     ("_rels/.rels", '<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>'),
                     ("3D/3dmodel.model", model)):
            info = zi(n)
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, d, compresslevel=9)
    return len(f), ext


def baue_3mf(src):
    """alle STL in src -> hardware/gehaeuse/Druckdateien/MoveEye_v5-1_<Teil>.3mf, Masse gegen die STL geprüft"""
    import numpy as np
    dd = os.path.join(GEH, "Druckdateien")
    tot = 0
    for fn in sorted(os.listdir(src)):
        if not fn.lower().endswith(".stl"):
            continue
        name = fn[:-4]
        tri = lies_stl(os.path.join(src, fn))
        stueck = 4 if name.endswith("_4x") else 2 if name.endswith("_2x") else 1
        out = os.path.join(dd, DRUCK_PREFIX + name + ".3mf")
        nf, ext = schreibe_3mf_teil(out, name, tri, stueck)
        e0 = tri.max(0) - tri.min(0)
        d = float(np.abs(e0 - ext).max())
        if d > 0.01 or nf < 0.999 * len(tri) / 3:
            sys.exit(f"{name}: Masse / Dreiecke weichen ab ({d:.4f} mm, {nf} von {len(tri) // 3})")
        tot += os.path.getsize(out)
        print(f"  {name:24s} {nf:7d} Dreiecke  {' × '.join('%.2f' % x for x in ext)} mm  ×{stueck}  {os.path.getsize(out) // 1024} KB")
    print(f"3MF: {tot / 1e6:.2f} MB -> {dd}")


# ---- Druckdateien und Bilder (langsam: ruft Besitzers Skripte in einem Arbeitsordner auf) ------------------------------------
def arbeitsordner():
    w = tempfile.mkdtemp(prefix="gehaeuse_")
    for p in glob.glob(os.path.join(QUELL, "*.py")):
        shutil.copy(p, w)
    os.makedirs(os.path.join(w, "out51"), exist_ok=True)
    os.makedirs(os.path.join(w, "out52"), exist_ok=True)
    os.makedirs(os.path.join(w, "Druckdateien"), exist_ok=True)       # plates52.py liest die Platten v5.1 aus ../Druckdateien
    return w


def baue_druck(ziel, teile_sel):
    w = arbeitsordner()
    print("Arbeitsordner:", w, flush=True)
    subprocess.run([sys.executable, "export5.py"] + teile_sel, cwd=w, check=True)
    if teile_sel:
        print("nur einzelne Teile gebaut – keine Platten (3MF); STL in", os.path.join(w, "out51"))
        return
    subprocess.run([sys.executable, "plates5.py"], cwd=w, check=True)
    dd = os.path.join(GEH, "Druckdateien")
    for p in glob.glob(os.path.join(w, "out51", "*.3mf")):
        shutil.copy(p, dd)
    os.makedirs(ziel, exist_ok=True)
    zp = os.path.join(ziel, "MoveEye_Gehaeuse_v5-1_STL.zip")
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(glob.glob(os.path.join(w, "out51", "*.stl"))):
            z.write(p, "Druckdateien_v5-1/" + os.path.basename(p))
    print("3MF ->", dd, "  STL ->", zp)


def baue_druck52(teile_sel):
    """Variante v5.2: geänderte / neue Teile (export52.py) und Platte A (plates52.py) -> Druckdateien/v5-2/"""
    w = arbeitsordner()
    q = os.path.join(w, "q")
    os.makedirs(q)
    for p in glob.glob(os.path.join(w, "*.py")):
        shutil.move(p, q)
    shutil.move(os.path.join(w, "out52"), os.path.join(q, "out52"))
    for p in glob.glob(os.path.join(GEH, "Druckdateien", "*.3mf")):
        shutil.copy(p, os.path.join(w, "Druckdateien"))
    print("Arbeitsordner:", q, flush=True)
    subprocess.run([sys.executable, "export52.py"] + (teile_sel or ["01", "12"]), cwd=q, check=True)
    subprocess.run([sys.executable, "plates52.py", "A"], cwd=q, check=True)
    dd = os.path.join(GEH, "Druckdateien", "v5-2")
    os.makedirs(dd, exist_ok=True)
    for p in glob.glob(os.path.join(q, "out52", "*.3mf")):
        shutil.copy(p, dd)
    shutil.rmtree(w, ignore_errors=True)                  # STL / npz sind gross (Platte knapp): Arbeitsordner weg
    print("3MF ->", dd)


def baue_druck53(teile_sel, fertig=None):
    """Variante v5.3 (real-gehaeuse-v53): geänderte / neue Teile (export53.py) als einzelne 3MF, die Platten A / B / C (plates53.py)
    und die unveränderten Teile von v5.2 unter neuem Namen (gleicher Inhalt) -> Druckdateien/v5-3/. fertig: ein Ordner, in dem
    export53.py schon gelaufen ist (out53/*.stl, *.npz) – dann wird nicht neu gerechnet."""
    import numpy as np
    dd = os.path.join(GEH, "Druckdateien", "v5-3")
    os.makedirs(dd, exist_ok=True)
    w = None
    if fertig:
        q = fertig
    else:
        w = arbeitsordner()
        q = os.path.join(w, "q")
        os.makedirs(q)
        for p in glob.glob(os.path.join(w, "*.py")):
            shutil.move(p, q)
        print("Arbeitsordner:", q, flush=True)
        subprocess.run([sys.executable, "export53.py"] + list(teile_sel or []), cwd=q, check=True)
    neu = set()
    for p in sorted(glob.glob(os.path.join(q, "out53", "*.stl"))):
        name = os.path.basename(p)[:-4]
        tri = lies_stl(p)
        out = os.path.join(dd, "MoveEye_v5-3_" + name + ".3mf")
        nf, ext = schreibe_3mf_teil(out, name, tri, 4 if name.endswith("_4x") else 2 if name.endswith("_2x") else 1)
        neu.add(name)
        print(f"  {name:28s} {nf:7d} Dreiecke  {' × '.join('%.2f' % x for x in ext)} mm  {os.path.getsize(out) // 1024} KB")
    sys.path.insert(0, QUELL)
    ersetzt53 = {"01_Unterteil_v52", "02_Deckel_mit_Laufring"}          # in v5.3 durch 01_Unterteil_v53 / 02_Deckel_v53 ersetzt
    for p in sorted(glob.glob(os.path.join(GEH, "Druckdateien", "v5-2", "MoveEye_v5-2_*.3mf"))):
        name = os.path.basename(p)[len("MoveEye_v5-2_"):-4]
        if name in ersetzt53:
            continue
        shutil.copyfile(p, os.path.join(dd, "MoveEye_v5-3_" + name + ".3mf"))   # gleicher Inhalt (Git speichert ihn nur einmal)
    subprocess.run([sys.executable, "plates53.py"], cwd=q, check=True, env=dict(os.environ, GEH_DRUCKDATEIEN=os.path.join(GEH, "Druckdateien")))
    for p in glob.glob(os.path.join(q, "out53", "*.3mf")):
        shutil.copy(p, dd)
    if w:
        shutil.rmtree(w, ignore_errors=True)
    print("3MF ->", dd)


def baue_bilder():
    w = arbeitsordner()
    subprocess.run([sys.executable, "prev51.py"], cwd=w, check=True)
    for k in ("a", "b", "c"):
        shutil.copy(os.path.join(w, f"v51_{k}.png"), os.path.join(GEH, "Bilder", f"Vorschau_v5-1_{k}.png"))
    print("Bilder ->", os.path.join(GEH, "Bilder"))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--sim", action="store_true", help="Simulator-Modelle + Texte")
    ap.add_argument("--texte", action="store_true", help="nur Texte und Daten")
    ap.add_argument("--druck", nargs="*", metavar="NR", help="STL + 3MF neu (optional nur Teile, z. B. 06 07)")
    ap.add_argument("--druck52", nargs="*", metavar="NR", help="Variante v5.2: STL + 3MF (Standard 01 12) -> Druckdateien/v5-2/")
    ap.add_argument("--druck53", nargs="*", metavar="NR", help="Variante v5.3: STL + 3MF (alle neuen Teile) -> Druckdateien/v5-3/")
    ap.add_argument("--fertig", metavar="ORDNER", help="mit --druck53: Ordner, in dem export53.py schon gelaufen ist")
    ap.add_argument("--ziel", default="/tmp/gehaeuse_dist", help="Ordner für das STL-ZIP")
    ap.add_argument("--bilder", action="store_true", help="Vorschaubilder neu")
    ap.add_argument("--3mf", dest="dreimf", metavar="ORDNER", help="STL eines Ordners als einzelne 3MF")
    ap.add_argument("--pruefen", action="store_true", help="passt alles zur Quelle?")
    a = ap.parse_args()
    if a.sim:
        baue_sim()
    if a.sim or a.texte:
        baue_texte()
        if a.sim:                                        # die Prüfsumme der Modelle zeigt auf dieselbe Quelle wie die Texte
            pass
    if a.druck is not None:
        baue_druck(a.ziel, a.druck)
    if a.druck52 is not None:
        baue_druck52(a.druck52)
    if a.druck53 is not None:
        baue_druck53(a.druck53, a.fertig)
    if a.bilder:
        baue_bilder()
    if a.dreimf:
        baue_3mf(a.dreimf)
    if a.pruefen or not (a.sim or a.texte or a.druck is not None or a.druck52 is not None or a.druck53 is not None or a.bilder or a.dreimf):
        return 0 if pruefen() else 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
