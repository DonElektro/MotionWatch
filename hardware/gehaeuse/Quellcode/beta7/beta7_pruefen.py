"""MoveEye Gehäuse v7 BETA – Prüfung: geschlossen (wasserdicht), Druckbett X2D, Überhang in Druckrichtung, Kollisionen.

    python3 beta7_pruefen.py [--schnell]      # Bericht als Text + JSON nach $BETA7_OUT/../Pruefung_Beta7.(txt|json)

Kollisionen (Netze grob, Auflösung 0,5–0,7 mm -> Ergebnis ±0,5 mm):
  A ohne Regenhaube: Kopf FT90M ±140° schwenken, ±70° neigen gegen Unterteil, Deckel, Innenhalter (wie v6 check6.py)
  B mit Regenhaube: ±45° / ±20° gegen die Haube (kleinster Abstand)
  C fest: neue Teile im Unterteil gegen Innenleben (X1206, Pi, Lüfter, Luftkanal, Platinen), Innenhalter gegen RJ45,
    Haube gegen Unterteil / Deckel / Kammklemme
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import beta7_teile as bt                                   # noqa: E402
import beta7_haube as bh                                   # noqa: E402

BETT = (256.0, 256.0, 260.0)                               # Bambu Lab X2D (eine Düse); beide Düsen 235,5 × 256
BETT2 = (235.5, 256.0, 256.0)
INNEN = ["cells", "x1206", "usba", "pwrin", "xh", "x12parts", "pi", "pi_ports", "gpio", "cooler", "fanplug", "fanholder", "duct",
         "csi", "speaker", "hub", "pam", "pca", "wcam", "irled", "pir", "mic", "probe", "servo1"]


def rot(m, r):
    return m.rotate(list(map(float, r))) if any(r) else m


def druck_lage(m, r):
    m = rot(m, r)
    lo = m.bounding_box()
    return m.translate([-(lo[0] + lo[3]) / 2, -(lo[1] + lo[4]) / 2, -lo[2]])


def ueberhang(m, grenze=45.0, bett=0.4):
    """Fläche (mm²) der Dreiecke, die in Druckrichtung steiler als «grenze» nach unten zeigen (nicht auf dem Bett)."""
    v, f = bt.netz(m)
    tri = v[f]
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    a = np.linalg.norm(n, axis=1) / 2
    n = n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-12)
    zmin = tri[:, :, 2].min(1)
    unten = n[:, 2] < -math.cos(math.radians(90 - grenze)) - 1e-6
    sel = unten & (zmin > bett)
    return float(a[sel].sum()), (float(tri[sel][:, :, 2].max()) if sel.any() else 0.0)


def bewegt(kippen, schwenk, sg90=True):
    """Pan-Gruppe + Kipp-Gruppe (v6, Kopf + Seitendeckel durch SG90 ersetzt) in einer Stellung -> Manifold"""
    t = _cache.setdefault("tilt", bt.v6_manifold("g_tilt"))
    p = _cache.setdefault("pan", bt.v6_manifold("g_pan"))
    if sg90 and "sg" not in _cache:
        hv, hf = bt.sg90_netz("kopf"); sv, sf = bt.sg90_netz("sd")
        _cache["sg"] = (hv, hf, sv, sf)
    tt = t.translate([-bt.AX, -bt.AY, -(bt.PAN_Z0 + bt.TILT_O[2])]).rotate([0, kippen, 0]) \
        .translate([bt.AX, bt.AY, bt.PAN_Z0 + bt.TILT_O[2]])
    teile = [tt]
    if sg90:
        hv, hf, sv, sf = _cache["sg"]
        teile += [bt.aus_netz(bt.kipp_nach_welt(hv, -kippen), hf), bt.aus_netz(bt.kipp_nach_welt(sv, -kippen), sf)]
    g = bt.U(p, *teile)
    return g.translate([-bt.AX, -bt.AY, 0]).rotate([0, 0, schwenk]).translate([bt.AX, bt.AY, 0])


_cache = {}


def schnitt(a, b):
    return (a ^ b).volume()


def main(schnell=False):
    erg = {"teile": {}, "kollision": {}}
    txt = ["MoveEye Gehäuse v7 BETA – Prüfung (Entwurf, nicht gedruckt)", ""]
    teile = {}
    for nr, (name, fn, r, cnt, mat, stuetzen, bem) in bt.TEILE.items():
        m = bh.teil_regenhaube() if nr == "42" else fn()
        if nr == "42":
            assert list(map(float, r)) == list(map(float, bh.DRUCK_DREHUNG)), "Druckdrehung 42 ≠ beta7_haube.DRUCK_DREHUNG"
        teile[nr] = m
        d = druck_lage(m, r)
        lo = d.bounding_box()
        g = [lo[3] - lo[0], lo[4] - lo[1], lo[5] - lo[2]]
        gs = sorted(g[:2])
        passt = gs[0] <= BETT[0] and gs[1] <= BETT[1] and g[2] <= BETT[2]
        passt2 = gs[0] <= BETT2[0] and gs[1] <= BETT2[1] and g[2] <= BETT2[2]
        ua, uz = ueberhang(d)
        e = dict(name=name, ok=m.status().name == "NoError" and not m.is_empty(), geschlossen=True, genus=m.genus(),
                 volumen_cm3=round(m.volume() / 1000, 1), druck_mm=[round(x, 1) for x in g], bett_256=passt, bett_235=passt2,
                 ueberhang_mm2=round(ua, 0), ueberhang_bis_z=round(uz, 1), stuetzen=stuetzen)
        erg["teile"][nr] = e
        txt.append(f"{nr} {name:30s} {e['volumen_cm3']:7.1f} cm³  Druck {g[0]:6.1f} × {g[1]:6.1f} × {g[2]:6.1f}  "
                   f"Bett 256: {'ja' if passt else 'NEIN'} / 235,5: {'ja' if passt2 else 'nein'}  Überhang >45°: {ua:6.0f} mm²")
    # --- C fest ---
    txt += ["", "C – feste Teile"]
    tub, lid, inn, haube = teiled = teile["01"], teile["02"], teile["16"], teile["42"]
    tub_v6 = bt.v6_manifold("01_tub")
    inn_v6 = bt.v6_manifold("16_innen")
    lk = bt.aus_netz(*np.load(os.path.join(bt.CACHE, "21_lk.npz")).values()) if os.path.isfile(os.path.join(bt.CACHE, "21_lk.npz")) else None
    for k in INNEN + ["luftkanal", "innenhalter"]:
        if k == "luftkanal":
            if lk is None:
                continue
            o = lk
        elif k == "innenhalter":
            o = inn
        else:
            o = bt.v6_manifold("i_" + k)
        vb, v6 = schnitt(tub, o), schnitt(tub_v6, o if k != "innenhalter" else inn_v6)
        neu = vb - v6
        erg["kollision"]["unterteil_" + k] = dict(beta_mm3=round(vb, 1), v6_mm3=round(v6, 1))
        if neu > 1.0:
            txt.append(f"  Unterteil Beta ∩ {k}: {vb:.1f} mm³ (v6: {v6:.1f}) -> NEU {neu:.1f} mm³")
    for k in ("pi_ports", "x1206", "cells", "pi", "usba", "xh"):
        o = bt.v6_manifold("i_" + k)
        vb, v6 = schnitt(inn, o), schnitt(inn_v6, o)
        erg["kollision"]["innenhalter_" + k] = dict(beta_mm3=round(vb, 1), v6_mm3=round(v6, 1))
        txt.append(f"  Innenhalter ∩ {k}: Beta {vb:.1f} mm³, v6 {v6:.1f} mm³")
    rj = bt.v6_manifold("i_pi_ports")
    gap = inn.min_gap(rj, 10.0)
    erg["kollision"]["innenhalter_rj45_abstand"] = round(gap, 2)
    txt.append(f"  Innenhalter ↔ Pi-Buchsen (Modell): kleinster Abstand {gap:.1f} mm")
    gb = bt.v6_manifold("g_base")
    for nm, o in (("Unterteil", tub), ("Deckel", lid), ("Kammklemme/Kabel/Füsse", gb)):
        vb = schnitt(haube, o)
        g = haube.min_gap(o, 10.0)
        erg["kollision"]["haube_" + nm] = dict(mm3=round(vb, 1), abstand=round(g, 2))
        txt.append(f"  Regenhaube ∩ {nm}: {vb:.1f} mm³, kleinster Abstand {g:.1f} mm")
    # --- B mit Haube ---
    txt += ["", "B – mit Regenhaube: Schwenken ±45°, Neigen −20° … +5° (kleinster Abstand Haube ↔ Kopf/Bügel/Lampen)"]
    worst = (99.0, None)
    sch = range(-45, 46, 15 if schnell else 5)
    kip = (-20, 0, 5) if schnell else (-20, -10, 0, 5)       # Besitzer 14.12. 21:21: Neigen −20 … +5
    for s in sch:
        for k in kip:
            g = haube.min_gap(bewegt(k, s), 40.0)
            if g < worst[0]:
                worst = (g, (s, k))
    erg["kollision"]["haube_bewegt_min_abstand"] = dict(mm=round(worst[0], 2), stellung=worst[1])
    txt.append(f"  kleinster Abstand {worst[0]:.1f} mm bei Schwenken {worst[1][0]}°, Neigen {worst[1][1]}°"
               + ("" if worst[0] < 40.0 else " (oder mehr: Suche bis 40 mm)") + ("  OK" if worst[0] >= 2.0 else "  FEHLER"))
    # Grenze: wie weit geht es mit Haube?
    for s in (60, 75, 90):
        g = min(haube.min_gap(bewegt(0, sg), 40.0) for sg in (s, -s))
        txt.append(f"  (Info) Schwenken ±{s}°, Neigen 0: Abstand {g:.1f} mm")
    # --- D Sichtkegel ---
    txt += ["", "D – Sichtkegel mit Regenhaube: Schwenken ±45°, Neigen −20° … +5° (Kamera 66° × 41°, Wärmebild 90° × 66°, Lampen "
                "ANNAHME 66° × 41°; ohne Blick auf das eigene Gehäuse)"]
    sk = bh.sicht_pruefen(haube)
    erg["sicht"] = sk
    for nm, e in sk.items():
        ok = e["ueberschneidung_mm3"] < 1e-3
        txt.append(f"  {nm:12s} verdeckt {e['ueberschneidung_mm3']:.1f} mm³, kleinster Abstand {e['abstand_mm']:.1f} mm "
                   f"(bei {e['stellung']}), Reserve {e['reserve_grad']:.1f}° ringsum  "
                   + ("OK" if ok else f"ANGESCHNITTEN (frei, wenn der Kegel {-e['reserve_grad']:.1f}° kleiner wäre)"))
    # --- Kurzfassung Regenhaube ---
    e42 = erg["teile"]["42"]
    txt += ["", "Regenhaube 42 – Kurzfassung",
            f"  1 Druckbett 256 × 256 × 260: {'OK' if e42['bett_256'] else 'FEHLER'} ({' × '.join(f'{x:.1f}' for x in e42['druck_mm'])})",
            f"  2 Kopf ±45° / −20 … +5° frei: {'OK' if worst[0] >= 2.0 else 'FEHLER'} (kleinster Abstand {worst[0]:.1f} mm)",
            f"  3 Überhang > 45° (ohne Bettfläche): {e42['ueberhang_mm2']:.0f} mm² (Rundung R 3 an der Dachfläche, Bandhaken, Schraubenlöcher)",
            "  Sicht: " + ", ".join(f"{nm} " + ("OK" if e["ueberschneidung_mm3"] < 1e-3 else f"angeschnitten {-e['reserve_grad']:.1f}°")
                                    for nm, e in sk.items())]
    # --- E U-Teil vorne (45) ---
    u = teile["45"]
    schr = bh.schrauben_modell()
    txt += ["", "E – U-Teil vorne 45 (an Haube 42 verschraubt): Kollision, Sicht, Stirnwand"]
    for nm, o in (("Unterteil", tub), ("Deckel", lid), ("Regenhaube 42", haube)):
        txt.append(f"  U-Teil ∩ {nm}: {schnitt(u, o):.1f} mm³, kleinster Abstand {u.min_gap(o, 10.0):.2f} mm")
    gu = min(u.min_gap(bewegt(k, s), 40.0) for s in range(-45, 46, 15) for k in (-20, -10, 0, 5, 10, 20))
    erg["kollision"]["u_teil_kopf_min_abstand"] = round(gu, 2)
    txt.append(f"  U-Teil ↔ Kopf/Bügel/Lampen (Schwenken ±45°, Neigen −20 … +20°): kleinster Abstand {gu:.1f} mm  "
               + ("OK" if gu >= 2.0 else "FEHLER"))
    for nm in bh.SENSOREN:
        v = max(schnitt(bh.sicht(nm, s, k), schr) for s in bh.SICHT_SCHWENK for k in bh.SICHT_NEIGEN)
        w = max((bh.u_sicht_verlust(nm, s, k) + ((s, k),) for s in bh.SICHT_SCHWENK for k in bh.SICHT_NEIGEN), key=lambda t: t[0])
        txt.append(f"  {nm:12s}: Schrauben im Sichtkegel {v:.1f} mm³; U-Teil (bis z {bh.U_OBEN:.0f}) deckt Blick knapp vors Gerät ab: "
                   f"höchstens {w[0]:.1f}° je Bildspalte, {w[1]:.1f} % der Bildfläche (bei {w[2]})")
    # Gummiband A
    band, _ = bh.band_modell()
    gb = min(band.min_gap(bewegt(k, s), 40.0) for s in range(-45, 46, 15) for k in (-20, -10, 0, 5, 10, 20))
    vb = max(schnitt(bh.sicht(nm, s, k), band) for nm in bh.SENSOREN for s in bh.SICHT_SCHWENK for k in bh.SICHT_NEIGEN)
    txt.append(f"  Gummiband in den Bandhaken (x {bh.BAND_X[0]:.0f}–{bh.BAND_X[1]:.0f}, Mulde z {bh.MULDE_Z:.0f}): Kopf/Bügel kleinster Abstand {gb:.1f} mm, im Sichtkegel {vb:.1f} mm³, "
               f"Kammklemme {band.min_gap(gb_ := bt.v6_manifold('g_base'), 30.0):.1f} mm  " + ("OK" if gb >= 2.0 and vb < 1e-3 else "FEHLER"))
    ww = bh.sicht_weitwinkel()
    v = schnitt(ww, bt.U(u, haube, schr, band))
    txt.append(f"  Weitwinkel (102° × 67°, 12° nach oben): Haube + U-Teil im Bild {v:.1f} mm³, Abstand {u.min_gap(ww, 30.0):.1f} mm  "
               + ("OK" if v < 1e-3 else "FEHLER"))
    for k in ("pir", "mic", "irled", "wcam"):
        o = bt.v6_manifold("i_" + k)
        txt.append(f"  Stirnwand {k}: U-Teil {schnitt(u, o):.1f} mm³, Abstand {u.min_gap(o, 30.0):.1f} mm")
    txt += ["", "Einkauf Beta v7 (zusätzlich zu v6):"] + [f"  {n} × {t} – {z}" for n, t, z in bt.EINKAUF_BETA7]
    # --- A ohne Haube ---
    txt += ["", "A – ohne Regenhaube: Schwenken ±140° (FT90M 280°), Neigen ±70°"]
    stat = {"Unterteil": tub, "Deckel": lid}
    stat_v6 = {"Unterteil": tub_v6, "Deckel": bt.v6_manifold("02_lid")}
    neu_max = {k: (0.0, None) for k in stat}
    sch = range(-140, 141, 35 if schnell else 20)
    kip = (-70, 0, 70) if schnell else range(-70, 71, 35)
    for s in sch:
        for k in kip:
            b = bewegt(k, s)
            for nm in stat:
                d_ = schnitt(stat[nm], b) - schnitt(stat_v6[nm], b)
                if d_ > neu_max[nm][0]:
                    neu_max[nm] = (d_, (s, k))
    for nm, (d_, st) in neu_max.items():
        erg["kollision"]["ohne_haube_neu_" + nm] = dict(mm3=round(d_, 1), stellung=st)
        txt.append(f"  {nm}: neue Überschneidung gegenüber v6 höchstens {d_:.1f} mm³" + (f" (bei {st})" if st else ""))
    ziel = os.path.normpath(os.path.join(bt.OUT, ".."))
    os.makedirs(ziel, exist_ok=True)
    with open(os.path.join(ziel, "Pruefung_Beta7.json"), "w", encoding="utf-8") as fh:
        json.dump(erg, fh, ensure_ascii=False, indent=1)
    with open(os.path.join(ziel, "Pruefung_Beta7.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(txt) + "\n")
    print("\n".join(txt))
    return erg


if __name__ == "__main__":
    main("--schnell" in sys.argv)
