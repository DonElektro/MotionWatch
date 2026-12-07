"""Prüfungen Gehäuse v6 (Test-Fassung, wie check52.py für v5.2):

    python3 check6.py [kollision] [wand] [ueberhang] [passung] [bauraum]      (ohne Argument: alles)

kollision  – bewegte Teile (Kopf, Halter, Bügel links / rechts, Drehteller) gegen feste (Unterteil, Deckel, Kammklemme mit
             stehenden Kabeln) und gegeneinander, Pan 180 ± 90° und Neigung ± 70° in 5°-Schritten, dazu die Kabelschlaufe.
             Abstände über Oberflächenpunkte (KD-Baum, Raster 1,0 mm, Genauigkeit ca. ± 0,7 mm).
wand       – kleinste Wandstärke je Teil (Methode druckcheck52.thickness, grob: Raster 0,25 / 0,5 mm), Grenze 1,6 mm.
wand_fein  – dieselben Stellen mit echten Sehnen (Schritt 0,1 mm, höchstens 8000 Stellen je Teil) nachgemessen, dünne Wände von Kanten getrennt.
ueberhang  – je Teil in Druckrichtung: Inseln (Teile, die in der Luft beginnen) und Flächen ohne Auflage (> 4 mm²).
luefter    – Runde 12: Lüfterhalter, Luftkanal und Lüfter gegen Unterteil, Deckel, Pi-5-Bauteile (Zeichnung) und Innenleben.
passung    – Lager, Rohr, Stift, Einsätze, Schrauben: Bohrung im Modell gemessen gegen das Sollmass.
bauraum    – Grösse jedes Teils in Druckrichtung gegen 220 × 220 mm (Ziel des Besitzers) und 256 × 256 (X2D).
Ergebnis zusätzlich in ../../Druckdateien_v6_Test/Pruefung_v6.txt
"""
import os
import sys
import time
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import v6_druck as d                       # noqa: E402
import v6_entwurf as e                     # noqa: E402
import csg                                 # noqa: E402
from csg import I, R, T, U, box            # noqa: E402
import pantilt as pt                       # noqa: E402

LOG = []


def out(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    LOG.append(s)


def surf(node, step=1.0):
    return e._surf(node, step)


# ------------------------------------------------------------------ Kollision
def kollision(step=5):
    t0 = time.time()
    tilt_nodes = {"Kopf": U(d.teil_kopf(), d.teil_seitendeckel()),
                  "Halter": U(d.teil_lampenhalter(), *[v for k, v in e.lamp_holder_dummies().items() if k != "bearing"],
                              e.support_dummies()["pin"])}
    pan_nodes = {"Bügel rechts": d.teil_gabel(), "Bügel links": d.teil_arm2(), "Drehteller": d.teil_drehteller()}
    fixed = {"Unterteil": d.teil_unterteil(), "Deckel": d.teil_deckel(),
             "Kammklemme": U(e.r3_port(T([0, 0, e.PORT_H], e.part_closure_b(-1))), e.r3_port(T([0, 0, e.PORT_H], e.part_closure_b(1)))),
             "stehende Kabel": e.r3_port(T([0, 0, e.PORT_H], e.closure_b_cables()))}
    TP = {k: surf(n, 1.0) for k, n in tilt_nodes.items()}
    PP = {k: surf(n, 1.0) for k, n in pan_nodes.items()}
    FT = {k: cKDTree(surf(n, 1.2 if k in ("Unterteil", "Deckel") else 0.8)) for k, n in fixed.items()}
    PT = {k: cKDTree(v) for k, v in PP.items()}
    need = {"Kammklemme": 10.0, "stehende Kabel": 10.0, "Schlaufe": 9.5}
    worst = {}

    def note(key, dist, p, t):
        if dist < worst.get(key, (1e9,))[0]:
            worst[key] = (round(float(dist), 1), int(p - 180), int(t))
    off = np.array([e.R3_AX, e.R3_AY, e.R3_PAN_Z0])
    L = e.loop_length_r4()[0]
    for t in np.arange(-70, 70.1, step):                     # bewegt gegeneinander (nur die Neigung zählt)
        Ry = csg.rotm([0, t, 0])
        tp = {k: (Ry @ v.T).T + e.tilt_o() for k, v in TP.items()}
        for a, va in tp.items():
            for b, tr in PT.items():
                dd = tr.query(va)[0].min()
                note((a, b), dd, 180, t)
    for p in np.arange(90, 270.1, step):
        Rz = csg.rotm([0, 0, p])
        pp = {k: (Rz @ v.T).T + off for k, v in PP.items()}
        Q, amp = e.loop_points_r4(p, L)
        seg = np.vstack([np.linspace(Q[i], Q[i + 1], max(2, int(np.linalg.norm(Q[i + 1] - Q[i])))) for i in range(len(Q) - 1)])
        seg = seg[np.linalg.norm(seg - Q[0], axis=1) > 12.0]
        st = cKDTree(seg)
        for k, v in pp.items():
            for fk, tr in FT.items():
                note((k, fk), tr.query(v)[0].min(), p, 0)
            if k != "Drehteller":
                note((k, "Schlaufe"), st.query(v)[0].min() - e.LOOP_D / 2, p, 0)
        for t in np.arange(-70, 70.1, step):
            Ry = csg.rotm([0, t, 0])
            for k, v in TP.items():
                w = (Rz @ ((Ry @ v.T).T + e.tilt_o()).T).T + off
                for fk, tr in FT.items():
                    note((k, fk), tr.query(w)[0].min(), p, t)
                note((k, "Schlaufe"), st.query(w)[0].min() - e.LOOP_D / 2, p, t)
    out("== Kollision (Pan 180 ± 90°, Neigung ± 70°, Schritt %d°; Abstand mm, bei Pan / Neigung)  %.0fs" % (step, time.time() - t0))
    for k, v in sorted(worst.items(), key=lambda r: r[1][0]):
        g = need.get(k[1], 0.3)                               # Gelenke (Lager, Bund) haben gewollt 0,4–1,5 mm Spalt
        flag = "OK" if v[0] >= g else ("knapp" if v[0] >= g - 1.0 else "ZU NAH")
        out(f"  {v[0]:6.1f}  {k[0]:10s} ↔ {k[1]:15s} Pan {v[1]:+4d} Neigung {v[2]:+4d}   (Soll ≥ {g:.1f}) {flag}")
    return worst


# ------------------------------------------------------------------ Wand / Überhang / Bauraum
GROB = {"01", "02", "18", "16"}


def wand(sel=None):
    from druckcheck52 import thickness
    out("== Wandstärke (Grenze 1,6 mm; einzelne Punkte an Kanten / Fasen sind normal)")
    for k, (n, fn, h, rot, cnt, *_r) in d.TEILE.items():
        if sel and k not in sel:
            continue
        hh = 0.5 if k in GROB else 0.25
        w, p = thickness(fn(), hh)
        thin = (w < 1.6).sum()
        out(f"  {k} {n:28s} min {w[0]:.2f} mm, 1 %-Wert {np.percentile(w, 1):.2f}, Punkte < 1,6: {int(thin)} von {len(w)}"
            f"  bei {[np.round(x, 0).tolist() for x in p[:2]]}")


def _sehne(node, P, lmax=2.4, step=0.1):
    """Kürzeste Sehne durch jeden Punkt P (13 Richtungen, je ± bis zum Austritt): echte Wandstärke an der Stelle."""
    dirs = np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1], [1, 1, 0], [1, -1, 0], [1, 0, 1], [1, 0, -1], [0, 1, 1], [0, 1, -1],
                     [1, 1, 1], [1, 1, -1], [1, -1, 1], [-1, 1, 1]], float)
    dirs /= np.linalg.norm(dirs, axis=1, keepdims=True)
    ts = np.arange(step, lmax + step, step)
    best = np.full(len(P), 2 * lmax)
    for dv in dirs:
        L = np.zeros(len(P))
        for sgn in (1, -1):
            Q = P[:, None, :] + sgn * ts[None, :, None] * dv[None, None, :]
            ins = (node.sdf(Q.reshape(-1, 3)) < 0).reshape(len(P), len(ts))
            out_ = np.argmax(~ins, axis=1)                       # erster Schritt ausserhalb
            out_[ins.all(axis=1)] = len(ts)
            L += np.where(out_ < len(ts), ts[np.minimum(out_, len(ts) - 1)] - step / 2, lmax)
        best = np.minimum(best, L)
    return best


def wand_fein(sel=None, grenze=1.6):
    """Feiner als wand(): Kandidaten aus der Mittelfläche (Raster 0,25 / 0,4 mm), dann echte Sehnen (Schritt 0,1 mm).
    Dünne Stellen werden zu Gruppen (Abstand ≤ 1,5 mm) zusammengefasst: eine dünne WAND ergibt eine grosse Gruppe,
    Kanten / Spitzen (Fasen, Keile, Rippen-Enden) nur einzelne Punkte."""
    from druckcheck52 import thickness
    out("== Wandstärke fein (Sehnen durch die Mittelfläche; Grenze %.1f mm; Gruppen ≥ 4 mm² gelten als dünne Wand)" % grenze)
    for k, (n, fn, h, rot, cnt, *_r) in d.TEILE.items():
        if sel and k not in sel:
            continue
        node = fn()
        hh = 0.4 if k in GROB else 0.25
        w, p = thickness(node, hh)
        cand = p[w < grenze + 0.4]
        if len(cand) > 8000:
            cand = cand[np.random.default_rng(0).choice(len(cand), 8000, replace=False)]
        if not len(cand):
            out(f"  {k} {n:28s} keine Stelle unter {grenze + 0.4:.1f} mm"); continue
        ch = np.concatenate([_sehne(node, cand[i:i + 2000]) for i in range(0, len(cand), 2000)])
        thin = cand[ch < grenze]; tch = ch[ch < grenze]
        groups = []
        if len(thin):
            tr = cKDTree(thin); lab = -np.ones(len(thin), int); g = 0
            for i in range(len(thin)):
                if lab[i] >= 0:
                    continue
                stack = [i]; lab[i] = g
                while stack:
                    j = stack.pop()
                    for m in tr.query_ball_point(thin[j], 1.5):
                        if lab[m] < 0:
                            lab[m] = g; stack.append(m)
                g += 1
            for gi in range(g):
                m = lab == gi
                ext = thin[m].max(0) - thin[m].min(0)
                area = float(m.sum()) * hh * hh * max(1.0, len(p[w < grenze + 0.4]) / len(cand))
                groups.append((area, float(tch[m].min()), np.round(thin[m].mean(0), 0).tolist(), np.round(ext, 1).tolist()))
            groups.sort(reverse=True)
        big = [g_ for g_ in groups if g_[0] >= 4.0]
        out(f"  {k} {n:28s} min Sehne {ch.min():.2f} mm; dünne Wände: " +
            ("keine" if not big else "; ".join(f"{a:.0f} mm² ab {t:.2f} mm bei {c} (Ausdehnung {x})" for a, t, c, x in big[:4])) +
            f"; Kanten / Spitzen < {grenze}: {sum(1 for g_ in groups if g_[0] < 4.0)}")


def _unterkante(node):
    """Echte Unterkante (x, y, z min) eines Teils: Oberflächenpunkte (1 mm), dann nach unten bis zum Austritt (0,05 mm)."""
    P = surf(node, 1.0)
    out_lo = P.min(0) - 1.0
    Q = P[P[:, 2] < P[:, 2].min() + 1.5][:3000].copy()
    for _ in range(60):
        ins = node.sdf(Q - [0, 0, 0.05]) < 0
        if not ins.any():
            break
        Q[ins, 2] -= 0.05
    out_lo[2] = Q[:, 2].min() - 0.05
    return out_lo


def ueberhang(sel=None):
    out("== Überhänge / Inseln in Druckrichtung (Fläche ohne Auflage je Schicht > 4 mm²)")
    for k, (n, fn, h, rot, cnt, *_r) in d.TEILE.items():
        if sel and k not in sel:
            continue
        hh, lh = (0.6, 0.4) if k in GROB else (0.3, 0.2)
        node = R(rot, fn()); lo, hi = node.bbox()
        lo = np.maximum(lo, _unterkante(node))                          # echte Unterkante (die bbox der CSG ist grosszügig)
        node = T(-np.asarray(lo), node); lo, hi = node.bbox()
        xs = np.arange(0, hi[0] + hh, hh); ys = np.arange(0, hi[1] + hh, hh); zs = np.arange(lh / 2, hi[2], lh)
        X, Y = np.meshgrid(xs, ys, indexing="ij"); XY = np.column_stack([X.ravel(), Y.ravel()])
        prev, islands, worst, first = None, [], [], 0.0
        for i, z in enumerate(zs):
            lay = (node.sdf(np.column_stack([XY, np.full(len(XY), z)])) < 0).reshape(X.shape)
            if i == 0:
                first = lay.sum() * hh * hh
            else:
                sup = ndimage.binary_dilation(prev, iterations=max(1, int(round(lh / hh))))   # 45°
                lab, nl = ndimage.label(lay)
                for j in range(1, nl + 1):
                    comp = lab == j
                    if not (comp & prev).any() and comp.sum() * hh * hh > 0.5:
                        islands.append((round(float(z), 1), round(float(comp.sum() * hh * hh), 1)))
                un = lay & ~sup
                a = un.sum() * hh * hh
                if a > 4:
                    worst.append((round(float(a)), round(float(z), 1)))
            prev = lay
        worst.sort(reverse=True)
        out(f"  {k} {n:28s} Auflage {first:6.0f} mm², Inseln {islands[:4] or 'keine'}, grösste Überhänge {worst[:4] or 'keine'}"
            f"  -> Stützen laut Tabelle: {d.TEILE[k][7]}")


def bauraum():
    out("== Bauraum in Druckrichtung (Ziel 220 × 220, X2D 256 × 256)")
    for k, (n, fn, h, rot, cnt, *_r) in d.TEILE.items():
        node = R(rot, fn()); lo, hi = node.bbox(); ext = np.asarray(hi) - np.asarray(lo)
        ok = ext[0] <= 220 and ext[1] <= 220
        out(f"  {k} {n:28s} {ext[0]:6.1f} × {ext[1]:6.1f} × {ext[2]:5.1f} mm  {'OK' if ok else 'GRÖSSER ALS 220'}")


# ------------------------------------------------------------------ Passungen
def _bohrung(node, c, axis, d_soll, tiefe):
    """misst den Lochdurchmesser an der Stelle c (Achse 'x'/'y'/'z') auf halber Tiefe: Material-Grenze entlang 8 Richtungen."""
    c = np.asarray(c, float)
    ax = {"x": 0, "y": 1, "z": 2}[axis]
    o = [i for i in range(3) if i != ax]
    rs = []
    for a in np.radians(np.arange(0, 360, 45)):
        dvec = np.zeros(3); dvec[o[0]] = np.cos(a); dvec[o[1]] = np.sin(a)
        r = np.linspace(0, d_soll, 400)
        P = c[None, :] + r[:, None] * dvec[None, :]
        inside = node.sdf(P) < 0
        rs.append(r[np.argmax(inside)] if inside.any() else np.nan)
    return 2 * np.nanmean(rs)


def passung():
    out("== Passungen (Bohrung im Modell, Mittel über 8 Richtungen; gedruckte Löcher werden meist 0,1–0,2 mm kleiner;")
    out("   Lagersitze in Teil 05 mit Tropfen-Dach oben -> Mittel etwas grösser als der Kreis Ø19,1 / Ø11,1)")
    ys0, ys1 = e._sup_y()
    yb = -(pt.A1 + pt.ARM_T / 2)
    o = e.tilt_o()
    sx, sy, sz = e.bg_shift() if e.V6_RUNDE >= 9 else (0.0, 0.0, 0.0)
    rows = [("Lager 61800 (Ø19) in der mittleren Lasche", d.teil_arm2(), (0, yb + sy, o[2]), "y", 19.0, "Pressitz Ø19,1"),
            ("Lager 685 (Ø11) in der linken Lasche", d.teil_arm2(), (0, (ys0 + ys1) / 2 + sy, o[2]), "y", 11.0, "Pressitz Ø11,1"),
            ("Servo-Horn: Mittelloch rechte Lasche", d.teil_gabel(), (0, pt.A1 + 2.5 + sy, o[2]), "y", 5.5, "Ø5,5 (Hornschraube)"),
            ("Rohr 10 × 1 im Seitendeckel", d.teil_seitendeckel(), (0, -pt.HW / 2 + 2.0, 0), "y", 10.0, "Klebespalt Ø10,1"),
            ("Rohr 10 × 1 in der Nabe des Halters", d.teil_lampenhalter(), (0, e.LH_Y0 - 3.0, 0), "y", 10.0, "Ø10,1 + Klemmschraube"),
            ("Stift Ø5 in der Aussenplatte", d.teil_lampenhalter(), (0, e._holder_outer_y() - 1.5, 0), "y", 5.0, "Ø5,1: Stift von aussen durch das 685 einschieben, kleben"),
            ("Becher (ILS-Stern Ø20)", d.teil_lampenhalter(), tuple(e.lamp_center_r2(1) - [e.CUP_LEN / 2 - 3.0, 0, 0]), "x", 20.0, "Ø20,4 (Spiel)"),
            ("Einsatz M3 Deckelschraube (Unterteil)", d.teil_unterteil(), (e.R3_LID_SCREWS[0][0], e.R3_LID_SCREWS[0][1], e.R3_SPLIT - 3.0), "z", 4.0, "Ø4,0 (ruthex)"),
            ("Einsatz M3 Kammklemme (Deckel)", d.teil_deckel(), (e.R3_PORT_C[0] + e.PORT_INS[0][0], e.R3_PORT_C[1] + e.PORT_INS[0][1], e.R3_LIDTOP + e.PORT_H - 3.0), "z", 4.0, "Ø4,0"),
            ("Einsatz M3 Innenhalter (Unterteil-Dom)", d.teil_unterteil(), (d.x12_frame_corners()[0][0], d.x12_frame_corners()[0][1], e.ZF + 4.0), "z", 4.0, "Ø4,0"),
            ("Deckelschraube M3 (Deckel)", d.teil_deckel(), (e.R3_LID_SCREWS[0][0], e.R3_LID_SCREWS[0][1], e.R3_SPLIT + 3.0), "z", 3.4, "Ø3,4")]
    if e.V6_RUNDE >= 10:                                 # Runde 10: Schacht für den Alu-Klotz statt Becher / Aussenplatte
        g = e.kl_geo()
        x_l = g["xl0"] + e.LINSE_H / 2
        rows = [r_ for r_ in rows if not r_[0].startswith(("Stift Ø5 in der Aussenplatte", "Becher"))]
        rows += [("Stift Ø5 in der Aussenwand des Schachts", d.teil_lampenhalter(), (0, g["y_out"] + 2.0, 0), "y", 5.0, "Ø5,1: Stift von aussen durch das 685, kleben"),
                 ("Linsenfassung weiss (Carclo Ø20)", d.teil_lampenhalter(), (x_l, g["ky"], g["zs_w"]), "x", 20.0, "Ø20,3"),
                 ("Linsenfassung IR (Carclo Ø20, Runde 11)", d.teil_lampenhalter(), (x_l, g["ky"], g["zs_ir"]), "x", 20.0, "Ø20,3"),
                 ("Lichtöffnung vorne", d.teil_lampenhalter(), (g["xf"] - 0.6, g["ky"], g["zs_ir"]), "x", 18.0, "Ø18 (Schulter 1,2)"),
                 ("M3 Rückwand -> Klotz", d.teil_lampenhalter(), (g["xr"] + 1.5, g["py0"] + e.SH_SPIEL + e.KL_M3[0][0], g["kz0"] + e.KL_M3[0][1]), "x", 3.4, "Ø3,4"),
                 ("Deckelschraube M2 (Kernloch, Schacht)", d.teil_lampenhalter(), ((g["xl0"] + g["xf"]) / 2 + 1.0, g["ky"] + 10.6, g["zw"] - 4.0), "z", 1.6, "Ø1,6 (M2 selbstschneidend)"),
                 ("Status-LED im Deckel", d.teil_lampendeckel(), (g["led"][0], g["led"][1], g["zw"] + 1.6), "z", 5.0, "Ø5,2"),
                 ("Diffusor-Vertiefung im Deckel", d.teil_lampendeckel(), (g["led"][0], g["led"][1], g["zt"] + 2.5), "z", 14.4, "Ø14,4 × 1,2 (wie v5.2)")]
    if e.V6_RUNDE >= 9:
        x0, y0 = e.BG_SCHRAUBEN[0]
        rows += [("Einsatz M3 im Bügelboden (von unten)", d.teil_arm2(), (x0, y0, e.BG_BOT + e.BG_Z + 3.0), "z", 4.0, "Ø4,0 (Tropfen-Dach)"),
                 ("Drehteller: Durchgang M3", d.teil_drehteller(), (x0, y0, -2.0), "z", 3.4, "Ø3,4"),
                 ("Drehteller: Senkung Kopf M3", d.teil_drehteller(), (x0, y0, -pt.TT_T + 1.5), "z", 6.5, "Ø6,5 × 3")]
    for name, node, c, ax, dn, soll in rows:
        dm = _bohrung(node, c, ax, dn * 1.6, 0)
        out(f"  {name:42s} gemessen Ø{dm:5.2f}  (Normteil Ø{dn:g}; Soll {soll})")
    out("  Kabel-Durchlass Rohr 10 × 1: Ø8 (Lampen 2 × 2 Litzen + LED 2–4 Litzen AWG 24–26: ca. 9 mm² von 50 mm²)")


# ------------------------------------------------------------------ Runde 12: Lüfterhalter + Luftkanal
def luefter(drucken=True, step=0.4):
    """Runde 12: Abstände von Lüfterhalter (20), Luftkanal (21) und Lüfter zu allem Festen in der Nähe (Unterteil, Deckel,
    Bauteile des Pi 5 nach der Zeichnung, Innenleben-Dummies). Punkte im Material (Raster step), KD-Baum; negativ = Überschneidung.
    Gewollte Berührungen (Lüfter liegt an der Platte, Stifte in den Löchern, Klipsfüsse in der Platine, Schürze an der Platte)
    werden nicht geprüft. -> {Paar: Abstand mm}"""
    if e.V6_RUNDE < 12:
        return {}
    g = e.l12_geo()
    ii = e.internals_r3()
    hu = e.pi_huellen_r12()
    reg = box(55, 140, 65, 140, 44, 95)                      # Bereich um Pi, Lüfter und Einlass
    neu = {"20 Halter": d.teil_luefterhalter() if hasattr(d, "teil_luefterhalter") else e.part_luefterhalter_r12(),
           "21 Kanal": e.part_luftkanal_r12(), "Lüfter": ii["cooler"]}
    fest = {"Unterteil": I(d.teil_unterteil(), reg), "Deckel": I(d.teil_deckel(), reg)}
    fest.update({"Pi " + k: v for k, v in hu.items()})
    for k in ("gpio", "csi", "pi_ports", "hub", "pca", "fanplug"):
        fest["Dummy " + k] = I(ii[k], reg)
    # Platine selbst: nur ausserhalb der Klipsfüsse (die stecken gewollt darin)
    pcb = e.box(e.R3_PI_X0, e.R3_PI_X0 + e.PI_L, e.R3_PI_Y0, e.R3_PI_Y0 + e.PI_W, e.R3_PI_Z, e.R3_PI_Z + e.PI5_PCB_T)
    fest["Pi Platine"] = e.D(pcb, *[e.cyl_z(x, y, e.R3_PI_Z - 1, e.R3_PI_Z + 3, 5.0) for x, y in g["posts"]])
    ohne = {("Lüfter", "Pi Platine")}
    pts = {k: surf(v, step) for k, v in neu.items()}
    res = {}
    for a, Pa in pts.items():
        for b, nb in fest.items():
            if (a, b) in ohne or not len(Pa):
                continue
            Pb = surf(nb, step if not b.startswith(("Unterteil", "Deckel")) else 0.6)
            if not len(Pb):
                continue
            dd = float(cKDTree(Pb).query(Pa)[0].min())
            depth = float(-nb.sdf(Pa).min())
            res[f"{a} ↔ {b}"] = round(-depth if depth > 0.15 else dd, 1)
    # Kanal ↔ Lüfter (Schürze reicht über den Lüfterrand), Halter-Stifte ↔ Lüfter sind gewollt
    res["21 Kanal ↔ Lüfter"] = round(float(cKDTree(pts["Lüfter"]).query(pts["21 Kanal"])[0].min()), 1)
    res["Lüfter unten ↔ SoC oben"] = round(g["fb"] - (g["pz"] + e.PI5_SOC_H), 1)
    res["Kanal oben ↔ Deckel innen"] = round(e.R3_TOPZ - g["zt"], 1)
    if drucken:
        out("== Runde 12: Lüfterhalter / Luftkanal / Lüfter gegen Gehäuse, Pi 5 (Zeichnung) und Innenleben (Raster %.1f mm,"
            " negativ = Überschneidung; Soll ≥ 0,5, Mündung ↔ Unterteil gewollt 0,5)" % step)
        for k, v in sorted(res.items(), key=lambda r: r[1]):
            flag = "OK" if v >= 0.5 else ("knapp" if v >= 0.0 else "ÜBERSCHNEIDUNG")
            out(f"  {v:6.1f}  {k:42s} {flag}")
    return res


if __name__ == "__main__":
    sel = sys.argv[1:] or ["passung", "bauraum", "kollision", "luefter", "wand_fein", "ueberhang"]
    t0 = time.time()
    for s in sel:
        {"kollision": kollision, "luefter": luefter, "wand": wand, "wand_fein": wand_fein, "ueberhang": ueberhang, "passung": passung, "bauraum": bauraum}[s]()
    out("fertig in %.0f s" % (time.time() - t0))
    os.makedirs(d.OUT, exist_ok=True)
    with open(os.path.join(d.OUT, "Pruefung_v6.txt"), "a", encoding="utf-8") as fh:
        fh.write("\n".join(LOG) + "\n")
