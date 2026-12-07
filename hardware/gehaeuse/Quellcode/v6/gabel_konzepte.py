"""MoveEye Gehäuse v6 – Konzept-Varianten für Gabel + Stütze als EIN Bügel (Besitzer 01.12.2026).

Nur Konzept: Bilder und grobe Zahlen, keine Druckdateien. Liest v6_entwurf (Runde 7, Kopf 66 × 64) und ändert dort nichts.

  python3 gabel_konzepte.py zahlen          Kollisionen, Sichtfelder, Gewicht, Steifigkeit, Kasten-Länge (Text)
  python3 gabel_konzepte.py bilder <ordner> Bilder je Variante + Vergleich

Varianten (Pan-Koordinaten wie v6_entwurf: z = 0 Oberseite Drehteller, Kippachse auf y bei z = AXZ, Kopf schaut +x):
  R7  heute: Gabel v5 + Arm 2 (61800) + Stütze von hinten (685 + Stift Ø5)
  A   U-Gabel aus einem Stück: Arm 1 (Servo) und ein gleich geformter Aussenarm mit 61800 aussen am Halter; Arm 2,
      Stütze, 685 und Stift entfallen, das Rohr 10 × 1 geht vom Seitendeckel durch die Nabe bis ins Aussenlager.
  B   O-Bügel: wie A, oben über dem Kopf geschlossen (Querholm über dem Kippkreis).
  C   Doppelwand: Arm 2 (61800) + schlanke Aussenwand (685) als ein Teil, unten mit einem Steg unter dem Halter verbunden
      und aussen mit einer Rippe verstrebt (zwei Lager wie heute, ohne Balken hinten).
"""
import math
import os
import sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import v6_entwurf as e
from csg import U, D, I, T, R, box, cyl_x, cyl_y, cyl_z, rib_yz, RBox

pt = e.pt
_YOKE, _ARM2, _SUP = e.part_yoke_r2, e.part_arm2_r2, e.part_support_r7     # Originale (pruef_klemme ersetzt sie kurz)
AXZ = pt.AXZ
Y_OUT = e._sup_y()[1]                        # Innenseite Aussenwand heute (-76,4): 1,5 mm Luft zum Halter + Kühlkörper
ARM_O_T = 6.0                                # Aussenarm A/B: 6 dick (Lager 61800 ist 5 breit)
BASE_X = 14.0                                # halbe Breite des verlängerten Bodens (in x)
BASE_T = pt.BASE_T                           # 4 – darüber dreht der Halter (tiefster Punkt z 6,2 bei ±70°)
TOP_Z0 = AXZ + 48.0 + 2.0                    # O-Bügel: Kopf dreht bis r 47,9 um die Kippachse
TOP_T, TOP_W = 6.0, 16.0
LAMP_HALF = {"Lampe weiss": 17.5, "Lampe IR": 25.0}   # halber Kegel: weiss mit Carclo 10196 (35°), IR ILS 50° ohne Linse
CAM_FOV = (66.0, 41.0)                       # Camera Module 3 (Normal) h × v
TH_FOV = (90.0, 67.0)                        # ANNAHME Thermal-90 h × v (Datenblatt: 90° h)
E_PETG = 2000.0                              # N/mm², gedruckt (ANNAHME)


def _yoke_ohne_arm2_nut():
    """Gabel v5 (Boden + Arm 1 + Kabelclip) ohne die Löcher / Nut für Arm 2 (A, B: Arm 2 entfällt)."""
    y = _YOKE()
    fill = box(-pt.ARM_W / 2 - 0.3, pt.ARM_W / 2 + 0.3, -pt.A1 - pt.ARM_T - 0.3, -pt.A1 + 0.3, 0.0, BASE_T)
    return U(y, I(fill, T([0, (pt.BASE_Y0 + pt.BASE_Y1) / 2, 0], RBox(30.0, pt.BASE_Y1 - pt.BASE_Y0, BASE_T, 5))))

RIPPE = [(-36.0, -46.0, -6.0)]   # Rippe unter dem Boden (ausserhalb des Drehtellers r 34, innerhalb r 47): y von, bis, z unten
#                                  darüber dreht der Halter (tiefster Punkt z 7), aussen liegt die Schlaufe (ab r 58 auf dem Deckel)
BASE_XF = 0.0                                          # Boden unter dem Halter endet vorne bei x 0 (IR-Kegel beim Blick nach unten)


def _boden_aussen(y_end):
    """Boden vom Gabelboden bis unter die Aussenwand (z 0 … 4) mit Rippe nach unten (10 breit), vorne bei x 0 gekappt."""
    y0 = pt.BASE_Y0 + 6.0
    plate = I(T([0, (y0 + y_end) / 2, 0], RBox(2 * BASE_X, abs(y_end - y0), BASE_T, 6)), box(-BASE_X - 1, BASE_XF, -200, 200, -1, 10))
    ribs = [box(-BASE_X + 2, -BASE_X + 12, max(b, y_end), a, z0, 0.5) for a, b, z0 in RIPPE if a > y_end]
    return U(plate, *ribs)


def gabel_a():
    yo1 = Y_OUT; yo0 = yo1 - ARM_O_T
    arm = U(box(-pt.ARM_W / 2, pt.ARM_W / 2, yo0, yo1, 0.0, AXZ), cyl_y(0, AXZ, yo0, yo1, e.ARM2_BOSS_D))
    ribs = [rib_yz(x0, 3.0, yo0, -1, 0.0, 4.0, BASE_T + 16.0) for x0 in (pt.ARM_W / 2 - 3, -pt.ARM_W / 2)]
    body = U(_yoke_ohne_arm2_nut(), _boden_aussen(yo0), arm, *ribs)
    return D(body, cyl_y(0, AXZ, yo0 - 1, yo1 + 1, e.BRG_OD), cyl_y(0, AXZ, yo0 - 5, yo1 + 5, e.BRG_ID + 2.0))


def gabel_b():
    yo1 = Y_OUT; yo0 = yo1 - ARM_O_T
    y1a = pt.A1 + pt.ARM_T
    top_z1 = TOP_Z0 + TOP_T
    up_o = box(-TOP_W / 2, TOP_W / 2, yo0, yo1, AXZ, top_z1)
    up_1 = box(-TOP_W / 2, TOP_W / 2, pt.A1, y1a, AXZ, top_z1)
    bar = T([0, (yo0 + y1a) / 2, (TOP_Z0 + top_z1) / 2], RBox(TOP_W, y1a - yo0, TOP_T, 4))
    return U(gabel_a(), D(U(up_o, up_1, bar), cyl_y(0, AXZ, yo0 - 1, yo1 + 1, e.BRG_OD), cyl_y(0, AXZ, pt.A1 - 1, y1a + 1, 5.5)))


def gabel_c():
    """Variante C wie in Runde 8 gebaut (v6_entwurf.part_arm2_r8 + part_yoke_r8)."""
    if hasattr(e, "part_arm2_r8") and e.V6_RUNDE >= 8:
        return U(e.part_yoke_r8(), e.part_arm2_r8())
    return gabel_c_konzept()


def gabel_c_konzept():
    """Konzept-Stand C: Arm 2 + Aussenwand (685) + Steg unten als ein Teil (wird wie Arm 2 heute an den Gabelboden geschraubt)."""
    y0w, y1w = e._sup_y()
    a2 = _ARM2()
    wall = U(box(-10.0, 10.0, y0w, y1w, 0.0, AXZ), cyl_y(0, AXZ, y0w, y1w, e.BRG2[1] + 8.0),
             T([0, 0, 0], RM_tri(y0w, y1w)))
    steg = _boden_aussen(y0w)
    rib = rib_yz(-1.5, 3.0, y0w, -1, 0.0, 6.0, 20.0)
    body = U(_YOKE(), a2, wall, steg, rib)
    return D(body, cyl_y(0, AXZ, y0w - 1, y1w + 1, e.BRG2[1]))


def RM_tri(y0, y1):
    """Aussenwand C: Dreieck in der x-z-Ebene (unten 36 breit, oben in das Lagerauge), Dicke y0 … y1."""
    from csg import Prism, RM
    pts = [(-18.0, 0.0), (18.0, 0.0), (6.0, AXZ), (-6.0, AXZ)]
    return T([0, y0, 0], RM([[1, 0, 0], [0, 0, 1], [0, 1, 0]], Prism(pts, y1 - y0)))


def r7_teile():
    return U(_YOKE(), _ARM2(), _SUP())


VARIANTEN = {
    "R7": dict(name="heute (Runde 7): Gabel + Arm 2 + Stütze von hinten", teile=r7_teile, lager="61800 + 685, Stift Ø5",
               rohr=(-30.5 + 5.0, e.LH_PL_Y1 - e.LH_PL_T)),
    "A": dict(name="A · U-Gabel aus einem Stück", teile=gabel_a, lager="61800 aussen (685, Stift, Arm 2, Stütze entfallen)",
              rohr=(-30.5 + 5.0, Y_OUT - 1.0)),
    "B": dict(name="B · O-Bügel (oben geschlossen)", teile=gabel_b, lager="61800 aussen (wie A)",
              rohr=(-30.5 + 5.0, Y_OUT - 1.0)),
    "C": dict(name="C · Doppelwand mit Steg und Rippe", teile=gabel_c, lager="61800 + 685, Stift Ø5 (wie heute)",
              rohr=(-30.5 + 5.0, e.LH_PL_Y1 - e.LH_PL_T)),
}


def kipp_teile(v):
    """Teile, die mit kippen (Kippkoordinaten), passend zur Variante (Rohr lang bei A / B)."""
    d = e.lamp_holder_dummies()
    y_a, y_b = VARIANTEN[v]["rohr"]
    d["tube"] = D(cyl_y(0, 0, y_b, y_a, e.TUBE_OD), cyl_y(0, 0, -200, 200, e.TUBE_ID))
    if v in ("A", "B"):
        d.pop("bearing", None)
        d["bearing"] = D(cyl_y(0, 0, Y_OUT - ARM_O_T, Y_OUT, e.BRG_OD - 0.2), cyl_y(0, 0, -200, 200, e.BRG_ID + 0.1))
    else:
        sd = e.support_dummies(); d["pin"] = sd["pin"]
    return d


def platziert(v, tilt=0.0, pan=180.0):
    P = e.placed_r3(tilt, pan, intern=False)
    for k in ("yoke", "arm2", "support", "pin", "bearing2", "tube", "bearing"):
        P.pop(k, None)

    def pan_frame(n):
        return T([e.R3_AX, e.R3_AY, e.R3_PAN_Z0], R([0, 0, pan], n))

    def tilt_frame(n):
        return pan_frame(T([0, 0, AXZ], R([0, tilt, 0], n)))
    P["yoke"] = pan_frame(VARIANTEN[v]["teile"]())
    for k, n in kipp_teile(v).items():
        P[k] = tilt_frame(n)
    if v in ("R7", "C"):
        P["bearing2"] = pan_frame(T([0, 0, AXZ], e.support_dummies()["bearing2"]))
    return P


# ---------------------------------------------------------------- Zahlen
def _tilt_pts(v):
    nodes = {"Kopf": U(e.part_head_r3(), e.part_sidecover_r2()),
             "Halter": U(e.part_lamp_holder(), *[n for k, n in kipp_teile(v).items() if k not in ("bearing",)])}
    return {k: e._surf(n, 1.0) for k, n in nodes.items()}


def kollision_kipp(v, step=2.5, lim=70.0):
    """Kleinster Abstand Bügel ↔ Kopf / Halter über Neigung ±lim (Gelenke Lager / Rohr ausgenommen)."""
    from scipy.spatial import cKDTree
    g = VARIANTEN[v]["teile"]()
    # Lagerbohrungen und ihre Umgebung (r < 12 um die Kippachse) sind Gelenke, nicht Kollisionen
    G = e._surf(g, 1.0)
    G = G[np.hypot(G[:, 0], G[:, 2] - AXZ) > 12.0]
    tr = cKDTree(G)
    TP = _tilt_pts(v)
    worst = {}
    for t in np.arange(-lim, lim + 0.01, step):
        Ry = csg_rot(t)
        for k, Pk in TP.items():
            Q = (Ry @ Pk.T).T + [0, 0, AXZ]
            Q = Q[np.hypot(Q[:, 0], Q[:, 2] - AXZ) > 12.0]
            d = float(tr.query(Q, k=1)[0].min())
            if d < worst.get(k, (99,))[0]:
                worst[k] = (round(d, 1), round(float(t), 1))
    return worst


def csg_rot(t):
    import csg
    return csg.rotm([0, t, 0])


def pan_radius(v):
    G = e._surf(VARIANTEN[v]["teile"](), 1.0)
    r = np.hypot(G[:, 0], G[:, 1])
    hoch = G[:, 2] > -1.0
    return float(r[hoch].max())


def masse(v):
    g = VARIANTEN[v]["teile"]()
    vol, c, _ = e.vol_props(g, 0.6)
    lo, hi = g.bbox()
    # Trägheit um die Pan-Achse (z), grob über Punkte
    xs = [np.arange(lo[i] + 0.6, hi[i], 1.2) for i in range(3)]
    Gm = np.stack(np.meshgrid(*xs, indexing="ij"), -1).reshape(-1, 3)
    Gm = Gm[g.sdf(Gm) < 0]
    gram = vol * e.RHO_PETG
    J = gram * float((Gm[:, 0] ** 2 + Gm[:, 1] ** 2).mean()) if len(Gm) else 0.0
    extra = {"R7": 2.0 + 1.9 + 3.0, "C": 2.0 + 1.9 + 3.0, "A": 3.0, "B": 3.0}[v]   # 685 + Stift + Schrauben / nur Schrauben
    return gram, J, extra


def sicht(v, tilts=(-70, -60, -45, -30, -15, 0, 15, 30, 45, 60, 70)):
    """Schneidet ein Strahl aus Kamera, Wärmebild oder Lampenkegel den Bügel (bis 300 mm)? Rückgabe: Neigungen mit Treffer."""
    g = VARIANTEN[v]["teile"]()
    res = {"Kamera": [], "Wärmebild": [], "Lampe weiss": [], "Lampe IR": []}
    cam = np.array(e.CAM_AXIS_R3, float)
    th = cam - np.array([0.0, 0.0, 2 * cam[2]])          # Thermal-90 unter der Kamera (gespiegelt an der Kippachse, grob)
    quellen = [("Kamera", cam, np.array([1.0, 0, 0]), CAM_FOV), ("Wärmebild", th, np.array([1.0, 0, 0]), TH_FOV)]
    for nm, s in (("Lampe weiss", 1), ("Lampe IR", -1)):
        c, d, pitch, yaw = e.lamp_dir_r2(s)
        quellen.append((nm, np.asarray(c) + np.asarray(d) * e.CUP_LEN / 2, np.asarray(d, float), (2 * LAMP_HALF[nm], 2 * LAMP_HALF[nm])))
    for t in tilts:
        Ry = csg_rot(t)
        for nm, o, d, (fh, fv) in quellen:
            dirs = []
            for a in np.linspace(-fh / 2, fh / 2, 9):
                for b in np.linspace(-fv / 2, fv / 2, 7):
                    if nm.startswith("Lampe") and (a / (fh / 2)) ** 2 + (b / (fv / 2)) ** 2 > 1.01:
                        continue
                    yaw = math.atan2(d[1], d[0]) + math.radians(a)
                    el = math.asin(max(-1, min(1, d[2]))) + math.radians(b)
                    dirs.append([math.cos(el) * math.cos(yaw), math.cos(el) * math.sin(yaw), math.sin(el)])
            dirs = (Ry @ np.array(dirs).T).T
            O = Ry @ o + [0, 0, AXZ]
            s_ = np.linspace(3.0, 300.0, 200)
            Pts = O[None, None, :] + s_[None, :, None] * dirs[:, None, :]
            if (g.sdf(Pts.reshape(-1, 3)) < 0).any():
                res[nm].append(t)
    return res


def _frame2d(nodes, elems, fixed, loads):
    """Ebenes Rahmenmodell (y-z), 3 Freiheitsgrade je Knoten. elems: (i, j, A, I, gelenkig). Rückgabe: Verschiebungen."""
    n = len(nodes); K = np.zeros((3 * n, 3 * n))
    for i, j, A, Ii, hinge in elems:
        (y1, z1), (y2, z2) = nodes[i], nodes[j]
        L = math.hypot(y2 - y1, z2 - z1); c, s = (y2 - y1) / L, (z2 - z1) / L
        EA, EI = E_PETG * A, (0.0 if hinge else E_PETG * Ii)
        k = np.zeros((6, 6))
        k[0, 0] = k[3, 3] = EA / L; k[0, 3] = k[3, 0] = -EA / L
        k[1, 1] = k[4, 4] = 12 * EI / L ** 3; k[1, 4] = k[4, 1] = -12 * EI / L ** 3
        k[1, 2] = k[2, 1] = k[1, 5] = k[5, 1] = 6 * EI / L ** 2
        k[4, 2] = k[2, 4] = k[4, 5] = k[5, 4] = -6 * EI / L ** 2
        k[2, 2] = k[5, 5] = 4 * EI / L; k[2, 5] = k[5, 2] = 2 * EI / L
        Tm = np.zeros((6, 6))
        for o in (0, 3):
            Tm[o:o + 3, o:o + 3] = [[c, s, 0], [-s, c, 0], [0, 0, 1]]
        kg = Tm.T @ k @ Tm
        idx = [3 * i, 3 * i + 1, 3 * i + 2, 3 * j, 3 * j + 1, 3 * j + 2]
        K[np.ix_(idx, idx)] += kg
    F = np.zeros(3 * n)
    for i, fy, fz in loads:
        F[3 * i] += fy; F[3 * i + 1] += fz
    free = [d for d in range(3 * n) if d // 3 not in fixed]
    K[np.ix_(free, free)] += np.eye(len(free)) * 1e-9
    u = np.zeros(3 * n)
    u[free] = np.linalg.solve(K[np.ix_(free, free)], F[free])
    return u


def steifigkeit(v, F=10.0):
    """Verschiebung (mm) des äusseren Lagers unter 10 N seitlich (y) und 10 N nach unten, grob (Rahmen y-z, PETG)."""
    b_base = 2 * BASE_X
    sec = lambda b, h: (b * h, b * h ** 3 / 12.0)   # noqa: E731  Biegung in der y-z-Ebene: h = Dicke senkrecht zur Stabachse
    yb = -30.0                                       # Rand des Drehtellers: Boden dort eingespannt (Schrauben + Teller)
    if v in ("A", "B"):
        yo = Y_OUT - ARM_O_T / 2
        nodes = [(yb, 2.0), (-46.0, 2.0), (yo, 2.0), (yo, AXZ), (pt.A1 + 2.5, 2.0), (pt.A1 + 2.5, AXZ), (yo, TOP_Z0 + 3), (pt.A1 + 2.5, TOP_Z0 + 3)]
        el = [(0, 1, *_sec_rippe(-6.0), False), (1, 2, *_sec_rippe(0.0), False), (2, 3, *sec(pt.ARM_W, ARM_O_T), False)]
        # Kopf + Rohr verbinden die Lager von Arm 1 und Aussenarm (gelenkig, wie der Halter bei R7 / C)
        el += [(0, 4, *sec(30.0, BASE_T * 4), False), (4, 5, *sec(pt.ARM_W, pt.ARM_T), False), (3, 5, *sec(30.0, 30.0), True)]
        if v == "B":
            el += [(3, 6, *sec(TOP_W, ARM_O_T), False), (5, 7, *sec(TOP_W, pt.ARM_T), False), (6, 7, *sec(TOP_W, TOP_T), False)]
        fixed = {0}
        load_n = 3
    else:
        y2 = -pt.A1 - pt.ARM_T / 2
        y0w, y1w = e._sup_y(); yo = (y0w + y1w) / 2
        nodes = [(yb, 2.0), (y2, 2.0), (y2, AXZ), (yo, 2.0), (yo, AXZ)]
        el = [(0, 1, *sec(pt.ARM_W, BASE_T + 5), False), (1, 2, *sec(pt.ARM_W, pt.ARM_T), False),
              (2, 4, *sec(30.0, 30.0), True)]        # Halter starr zwischen den Lagern, gelenkig (Lager)
        if v == "C":
            if e.V6_RUNDE >= 8:     # Runde 8: Steg hinten (zwei Blöcke), Wand-Dreieck im Mittel ca. 22 breit
                el += [(1, 3, *_sec_l(), False), (3, 4, *sec(22.0, e.SUP_T), False)]
            else:
                el += [(1, 3, *_sec_rippe(0.0), False), (3, 4, *sec(36.0 * 0.6, SUP_T_C), False)]
        else:                                        # R7: Wange 4 × 16 schräg über Balken 12 × 12 hinten (grob: senkrechter Ersatzstab)
            el += [(1, 3, *sec(12.0, 12.0), False), (3, 4, *sec(e.SUP_BAR_W, e.SUP_T), False)]
        fixed = {0}
        load_n = 4
    out = {}
    for nm, fy, fz in (("seitlich", F, 0.0), ("unten", 0.0, -F)):
        u = _frame2d(nodes, el, fixed, [(load_n, fy, fz)])
        out[nm] = round(float(math.hypot(u[3 * load_n], u[3 * load_n + 1])), 3)
    return out


SUP_T_C = 4.0


def _sec_l():
    """Runde 8: Steg aus drei Blöcken (x -30 … -16, Oberkante 13 / 10,5 / 8,5, unten z 2,7): Fläche, Flächenmoment um x."""
    parts = [(abs(b - a), top - e.C_Z0, (top + e.C_Z0) / 2) for a, b, top in e.C_STEG]
    A = sum(b * h for b, h, _ in parts); zc = sum(b * h * c for b, h, c in parts) / A
    return A, sum(b * h ** 3 / 12 + b * h * (c - zc) ** 2 for b, h, c in parts)


def _sec_rippe(z0):
    """Querschnitt Boden (2 × BASE_X breit, z 0 … 4) + Rippe 10 breit bis z0: Fläche, Flächenmoment um die x-Achse."""
    parts = [(BASE_X + BASE_XF, BASE_T, BASE_T / 2), (10.0, -z0, z0 / 2)]
    A = sum(b * h for b, h, _ in parts); zc = sum(b * h * c for b, h, c in parts) / A
    Ii = sum(b * h ** 3 / 12 + b * h * (c - zc) ** 2 for b, h, c in parts)
    return A, Ii


def zahlen(out=print):
    r7 = pan_radius("R7")
    rows = {}
    for v in VARIANTEN:
        r = pan_radius(v)
        g, J, extra = masse(v)
        k = kollision_kipp(v)
        s = sicht(v)
        st = steifigkeit(v)
        lx = e.R3_LX - (r7 - r)
        rows[v] = dict(r=r, g=g, J=J, extra=extra, k=k, s=s, st=st, lx=lx)
        out(f"== {VARIANTEN[v]['name']}")
        out(f"  Lager: {VARIANTEN[v]['lager']}")
        out(f"  Schwenkradius um die Pan-Achse r {r:.1f} mm -> Kasten innen ca. {lx:.0f} mm (heute {e.R3_LX:.0f}), aussen ca. {lx + e.R3_OUT_W - e.R3_LX:.1f}")
        out(f"  Gewicht Bügel {g:.0f} g gedruckt + {extra:.1f} g Lager / Stift / Schrauben; Trägheit um die Pan-Achse {J / 1000:.0f} g·cm²")
        out(f"  Kleinster Abstand über Neigung ±70° (2,5°-Schritt): " + ", ".join(f"{a} {d[0]} mm bei {d[1]:+.0f}°" for a, d in k.items()))
        out(f"  Sichtfelder / Lichtkegel getroffen bei Neigung: " + "; ".join(f"{a}: {('frei' if not t else ', '.join('%+d°' % x for x in t))}" for a, t in s.items()))
        out(f"  Steifigkeit (grob, 10 N am äusseren Lager): seitlich {st['seitlich']:.2f} mm, unten {st['unten']:.2f} mm")
    return rows


def pruef_klemme(v):
    """Abstand Bügel ↔ Klemme / stehende Kabel / Schlaufe über Pan ±90 (Kasten wie Runde 7, LX 186)."""
    keep = (e.part_yoke_r2, e.part_arm2_r2, e.part_support_r7, e.lamp_holder_dummies)
    try:
        teile = VARIANTEN[v]["teile"]()
        e.part_yoke_r2 = lambda: teile
        e.part_arm2_r2 = lambda: box(-1, 1, -1, 1, 1, 2)      # liegt im Boden, zählt nicht
        e.part_support_r7 = lambda: box(-1, 1, 1, 2, 1, 2)
        kt = kipp_teile(v)
        e.lamp_holder_dummies = lambda: kt
        return e.kabel_pruefung_r4(step_pan=10, step_tilt=20)
    finally:
        e.part_yoke_r2, e.part_arm2_r2, e.part_support_r7, e.lamp_holder_dummies = keep


# ---------------------------------------------------------------- Bilder
def bilder(ziel, rows=None):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import concept_render as cr
    os.makedirs(ziel, exist_ok=True)
    cr.COL.update({"holder": (0.95, 0.55, 0.15), "yoke": (0.2, 0.55, 0.3), "servo2": (0.15, 0.25, 0.6), "diff": (0.97, 0.97, 0.92),
                   "tube": (0.7, 0.72, 0.78), "bearing": (0.35, 0.35, 0.4), "bearing2": (0.35, 0.35, 0.4), "pin": (0.7, 0.72, 0.78),
                   "hs_w": (0.12, 0.12, 0.14), "hs_ir": (0.12, 0.12, 0.14),
                   "half_a": (0.3, 0.3, 0.33), "half_b": (0.3, 0.3, 0.33), "cables": (0.1, 0.1, 0.1)})
    keys = ("turntable", "yoke", "head", "side", "holder", "diff", "lens_w", "lens_ir", "tube", "bearing", "bearing2", "pin",
            "hs_w", "hs_ir", "cam3", "therm")
    MW = "KONZEPT v6 Gabel – grob, keine Druckdatei"
    txt = {
        "R7": ["Heute: Gabel v5 mit Arm 1 + Arm 2 (61800), dazu die Stütze von hinten (Balken 12 × 12 hinter dem Kippbereich,",
               "schräge Wange, 685 + Stift Ø5). Funktioniert, wirkt aber zusammengesetzt; der Balken hinten bestimmt den Schwenkradius."],
        "A": ["Ein Teil: Boden, Arm 1 (Servo) und ein gleich geformter Aussenarm. Das Rohr 10 × 1 geht vom Seitendeckel durch die",
              "Nabe des Halters bis ins Lager 61800 im Aussenarm. Arm 2, Stütze, 685 und Stift entfallen. Ruhig, symmetrisch, wenige Teile."],
        "B": ["Wie A, oben mit einem Querholm über dem Kopf geschlossen (Kippkreis r 48). Sehr steif und robust (Sturz, Anstossen),",
              "aber höher, schwerer, und der Holm ist beim Blick steil nach oben im Bild / im Lichtkegel."],
        "C": (["Runde 8 (gewählt): Arm 2 + dreieckige Aussenwand als ein Teil (05), Steg hinten unter dem Halter (bis z 13), Klotz hinter",
               "Arm 2 mit 2 × M3 auf der Lasche der Gabel; ausserhalb r 82 abgeschnitten, unten frei über der Schlaufe. 61800 + 685 fluchten."]
              if e.V6_RUNDE >= 8 else
              ["Arm 2 und eine schlanke dreieckige Aussenwand als ein Teil, unten mit einem Steg unter dem Halter verbunden, aussen",
               "eine Rippe. Zwei Lager wie heute (61800 + 685, Stift), aber ohne Balken hinten – kompakter, technischer Look."]),
    }
    nur = [x for x in os.environ.get("GABEL_NUR", "").split(",") if x]
    for v in VARIANTEN:
        if nur and v not in nur:
            continue
        fig = plt.figure(figsize=(15, 8.0), dpi=100)
        views = [((-20.0, 160.0), [-1.2, -0.9, 0.55], "schräg vorne, Kopf 20° nach oben"),
                 ((30.0, 210.0), [0.9, 1.1, 0.5], "schräg hinten, Kopf 30° nach unten, gedreht")]
        for i, ((tilt, pan), vw, ttl) in enumerate(views):
            P = platziert(v, tilt, pan)
            parts = {k: P[k] for k in keys if k in P}
            img, proj = cr.render(parts, vw, W=740, H=600, zoom=1.0)
            ax = fig.add_axes([i * 0.5, 0.2, 0.5, 0.71]); ax.imshow(img); ax.set_axis_off()
            ax.set_title(ttl, fontsize=10)
        r8 = v == "C" and e.V6_RUNDE >= 8
        fig.text(0.01, 0.985, "Gabel C · Doppelwand (Runde 8, gewählt)" if r8 else f"Gabel-Konzept {VARIANTEN[v]['name']}", fontsize=12, weight="bold", va="top")
        fig.text(0.99, 0.985, "v6 Beta – Werte grob gerechnet" if r8 else MW, fontsize=8, color="#b00", ha="right", va="top")
        lines = list(txt[v])
        if rows:
            r = rows[v]
            lines.append("Schwenkradius r %.0f mm -> Kasten innen ca. %.0f mm (heute 186) · Bügel ca. %.0f g + %.0f g Teile · Lager: %s"
                         % (r["r"], r["lx"], r["g"], r["extra"], VARIANTEN[v]["lager"]))
            lines.append("Abstand ±70°: " + ", ".join(f"{a} {d[0]} mm" for a, d in r["k"].items()) +
                         " · Steifigkeit (10 N am äusseren Lager, grob): seitlich %.2f mm, unten %.2f mm" % (r["st"]["seitlich"], r["st"]["unten"]))
            hits = [f"{a} ab {min(t, key=abs):+d}°" for a, t in r["s"].items() if t]
            lines.append("Sichtfelder / Lichtkegel: " + ("alle frei über ±70°" if not hits else "getroffen: " + ", ".join(hits)))
        for j, t in enumerate(lines):
            fig.text(0.01, 0.17 - j * 0.032, t, fontsize=9.5, va="top")
        fig.savefig(os.path.join(ziel, f"gabel_{v}{'_Runde8' if (v == 'C' and e.V6_RUNDE >= 8) else ''}.png")); plt.close(fig); print(v, flush=True)
    if nur:
        return
    # Vergleich: Blick von vorne auf alle vier
    fig = plt.figure(figsize=(16, 5.6), dpi=100)
    for i, v in enumerate(VARIANTEN):
        P = platziert(v, 0.0, 180.0)
        parts = {k: P[k] for k in ("turntable", "yoke", "head", "side", "holder", "diff", "lens_w", "lens_ir", "tube", "bearing",
                                   "bearing2", "pin", "hs_w", "hs_ir") if k in P}
        img, proj = cr.render(parts, [-1.0, 0.0, 0.08], W=420, H=380, zoom=0.95)
        ax = fig.add_axes([i * 0.25, 0.08, 0.25, 0.8]); ax.imshow(img); ax.set_axis_off()
        ax.set_title(VARIANTEN[v]["name"], fontsize=9)
    fig.text(0.01, 0.985, "Gabel-Konzepte von vorne (Kopf waagrecht)", fontsize=12, weight="bold", va="top")
    fig.text(0.99, 0.985, MW, fontsize=8, color="#b00", ha="right", va="top")
    fig.savefig(os.path.join(ziel, "gabel_0_Vergleich_vorne.png")); plt.close(fig); print("Vergleich", flush=True)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "zahlen"
    if cmd == "zahlen":
        zahlen()
    elif cmd == "klemme":
        for v in (sys.argv[2:] or list(VARIANTEN)):
            r = pruef_klemme(v)
            print(v, {f"{a}/{b}": w for (a, b), w in r["worst"].items()})
    elif cmd == "bilder":
        import json
        jf = os.path.join(sys.argv[2] if len(sys.argv) > 2 else "out_gabel", "zahlen.json")
        if os.path.exists(jf):
            rows = json.load(open(jf))
        else:
            rows = zahlen()
            os.makedirs(os.path.dirname(jf), exist_ok=True)
            json.dump(rows, open(jf, "w"), indent=1, default=float)
        bilder(sys.argv[2] if len(sys.argv) > 2 else "out_gabel", rows)
