#!/usr/bin/env python3
"""Test «Maggie echter» (Sim 3.113.0): das Modell simulator3d/modelle/maggie_hund_glb.bin ist mit werkzeuge/maggie_fein.py
verfeinert (Marke, Maske im Vertex-Alpha mit braun und weiss, Schwanz aufrecht mit weisser Spitze, Knochen Tail1–3 entlang,
Sohle auf dem Boden, 16-Bit-Indizes), der Fell-Shader färbt andere Tiere wie bisher (kante ab Werk 0) und maggie_modell.gd
nutzt die neuen Teile. Ohne Godot.  Aufruf: python3 werkzeuge/maggie_fein_test.py   Ende: «Maggie-fein-Test OK»"""
import sys
from pathlib import Path

import numpy as np

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER))
import maggie_fein as mf  # noqa: E402

SIM = HIER.parent / "simulator3d"
fehler = []


def pruef(ok, was):
    print(("ok   " if ok else "FEHL ") + was)
    if not ok:
        fehler.append(was)


d, acc = mf.lesen(mf.MODELL)
pruef((d["asset"].get("extras") or {}).get("maggie_fein") == mf.MARKE, "Modell verfeinert (Marke)")
pr = d["meshes"][0]["primitives"]
pruef(len(pr) == 3, "drei Teile: Fell, Nase, Augen")
at = pr[0]["attributes"]
P = acc(at["POSITION"])
C = acc(at["COLOR_0"])
J = acc(at["JOINTS_0"])
W = acc(at["WEIGHTS_0"])
pruef(10000 < len(P) < 30000, "Fell feiner unterteilt (%d Punkte)" % len(P))
pruef(abs(P[:, 1].min()) < 1e-3, "Sohle auf dem Boden")
a = C[:, 3]
pruef((a > 0.9).mean() > 0.2 and (a < 0.1).mean() > 0.3, "Maske: braune und weisse Stellen")
pruef(d["accessors"][pr[0]["indices"]]["componentType"] == 5123, "16-Bit-Indizes (Web)")
nodes = d["nodes"]
joints = d["skins"][0]["joints"]
names = [nodes[n]["name"] for n in joints]
k3 = names.index("Tail3")
schw = ((J == k3) * W).sum(axis=1) > 0.5
pruef(schw.sum() > 50, "Schwanz an Tail3 gebunden")
if schw.any():
    Q = P[schw]
    spitze = Q[np.argmax(Q[:, 1])]
    pruef(spitze[1] > 2.7, "Schwanz steht aufrecht (Spitze %.2f hoch)" % spitze[1])
    oben = Q[:, 1] > Q[:, 1].max() - 0.12
    pruef(C[schw][oben, 3].mean() < 0.3, "Schwanzspitze weiss")
ibm = acc(d["skins"][0]["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1)
G3 = np.linalg.inv(ibm[k3])
G2 = np.linalg.inv(ibm[names.index("Tail2")])
pruef(G3[1, 3] > G2[1, 3] + 0.1, "Knochen Tail3 über Tail2 (entlang des Schwanzes)")
sh = (SIM / "shaders" / "maggie_fell.gdshader").read_text(encoding="utf-8")
pruef("uniform float kante = 0.0;" in sh, "Fell-Shader: kante ab Werk aus (andere Tiere wie bisher)")
for f in ("maggie_glanz", "maggie_fell_schale", "maggie_aus"):
    pruef((SIM / "shaders" / (f + ".gdshader")).exists(), "Shader %s vorhanden" % f)
gd = (SIM / "scripts" / "maggie_modell.gd").read_text(encoding="utf-8")
pruef("static func materialien(" in gd and "fell_schalen(mi, sk)" in gd, "maggie_modell.gd nutzt Glanz und Fell-Schalen")
pruef('set_shader_parameter("kante"' in gd, "maggie_modell.gd schaltet die scharfen Flecken ein")
if fehler:
    print("SCRIPT ERROR: Maggie-fein-Test: " + "; ".join(fehler))
    sys.exit(1)
print("Maggie-fein-Test OK")
