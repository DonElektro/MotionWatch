"""MoveEye Gehäuse v7 BETA – Prüfung: geschlossen (wasserdicht), Druckbett X2D, Überhang in Druckrichtung, Kollisionen.

    python3 beta7_pruefen.py [--schnell]      # Bericht als Text + JSON nach $BETA7_OUT/../Pruefung_Beta7.(txt|json)

Kollisionen (Netze grob, Auflösung 0,5–0,7 mm -> Ergebnis ±0,5 mm):
  A ohne Regenhaube: Kopf FT90M ±140° schwenken, ±70° neigen gegen Unterteil, Deckel, Innenhalter (wie v6 check6.py)
  B mit Regenhaube: ±45° / ±20° gegen die Haube (kleinster Abstand)
  C fest: neue Teile im Unterteil gegen Innenleben (X1206, Pi, Lüfter, Luftkanal, Platinen), Innenhalter gegen RJ45,
    Haube gegen Unterteil / Deckel / Kammklemme
  G Beta-4: 28 mm Platz über dem Pi, Ladebuchse, Lade-LED, Folientastatur, Haube 43, Halter 18 / 37
  F Spiel der Deckelfuge und Blickrichtung der Weitwinkel-Kamera

Beta-3 (Punkt 10): gemeldet wird alles, klar getrennt nach «NEU» (nur in der Beta) und «SCHON IN V6» (geerbt, bisher verschwiegen), dazu
«BEHOBEN». Zusammenfassung oben im Bericht, im JSON unter «befunde». Eine Überschneidung kann gewollt sein (Klemmung) oder vom
vereinfachten Modell des Bauteils kommen: ansehen, nicht blind glauben.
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
# Beta-4: ohne cooler, fanholder, duct (Lüfter 30 × 30, Halter 20, Luftkanal 21 entfallen)
INNEN = ["cells", "x1206", "usba", "pwrin", "xh", "x12parts", "pi", "pi_ports", "gpio", "fanplug",
         "csi", "speaker", "hub", "pam", "pca", "wcam", "irled", "pir", "mic", "probe", "servo1"]
PI_Z_V6 = 49.0                                             # Unterseite des Pi im v6-Modell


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
    zmax = tri[:, :, 2].max(1)                              # auch Flächen, die das Bett nur berühren (Beta-3; vorher ausgelassen)
    unten = n[:, 2] < -math.cos(math.radians(90 - grenze)) - 1e-6
    sel = unten & (zmax > bett)
    return float(a[sel].sum()), (float(tri[sel][:, :, 2].max()) if sel.any() else 0.0)


def basis():
    """feste Teile aussen: TPU, Kabel, Füsse, Servo aus v6, dazu Kammklemme 10 / 11 und Dichtung 13 der Beta-3"""
    if "basis" not in _cache:
        import beta7_klemme as bk
        _cache["basis"] = bt.U(bt.v6_manifold("g_base_rest"), bk.teil_klemme(-1), bk.teil_klemme(+1), bk.teil_dichtung())
    return _cache["basis"]


def schraubenkoepfe():
    """Köpfe der 6 Deckelschrauben M3 (Ø 5,5, 3 hoch, ANGENOMMEN) auf dem Sitz des Deckels z 92,2"""
    return bt.U(*[bt.CZ(x, y, 92.2, 95.2, 5.5) for x, y in bt.LID_SCREWS])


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
MELDEN_AB = 1.0                                            # mm³: darunter gilt eine Überschneidung als Netz-Ungenauigkeit
FUGE_SOLL = 0.25                                           # mm: so weit muss sich der Deckel in jede Richtung schieben lassen


def schnitt(a, b):
    return (a ^ b).volume()


def einordnen(beta, v6):
    """Überschneidung in mm³ (Beta, v6) -> {neu, schon_in_v6, behoben}, nur was MELDEN_AB übersteigt"""
    geerbt = min(beta, v6)
    e = dict(neu=beta - geerbt, schon_in_v6=geerbt, behoben=v6 - geerbt)
    return {k: round(x, 1) for k, x in e.items() if x > MELDEN_AB}


def melden(erg, txt, wo, beta, v6=0.0, zusatz=""):
    """Befund in erg["befunde"] und als Zeile (nichts, wenn weder Beta noch v6 etwas zeigt)"""
    e = einordnen(beta, v6)
    if not e:
        return
    erg["befunde"].append(dict(wo=wo, beta_mm3=round(beta, 1), v6_mm3=round(v6, 1), **e))
    teile = [f"{n} {e[k]:.1f} mm³" for k, n in (("neu", "NEU"), ("schon_in_v6", "SCHON IN V6"), ("behoben", "BEHOBEN")) if k in e]
    txt.append(f"  {wo}: {beta:.1f} mm³ (v6: {v6:.1f}) -> " + ", ".join(teile) + zusatz)


def zusammenfassung(erg):
    """Zeilen für den Kopf des Berichts, NEU und SCHON IN V6 getrennt"""
    out = []
    for k, n in (("neu", "NEU in der Beta"), ("schon_in_v6", "SCHON IN V6 (geerbt)"), ("behoben", "BEHOBEN gegenüber v6")):
        l = [b for b in erg["befunde"] if k in b]
        out.append(f"{n}: {len(l)}")
        out += [f"  - {b['wo']}: " + (f"{b[k]:.1f} mm³" if isinstance(b[k], (int, float)) and not isinstance(b[k], bool) else str(b[k])) for b in l]
    return out


def innen(k):
    """Bauteil im Unterteil, wie es in der Beta sitzt (Beta-3: Weitwinkel-Kamera und Soundkarte verschoben), sonst wie v6"""
    if k == "wcam":                                        # Masse wie der v6-Platzhalter: Platine 1 mm, Objektiv Ø 8 × 5
        return bt.wc_lage(bt.U(bt.B(0, 1.0, -12.5, 12.5, -14.5, 9.5), bt.CX(0, 0, -5.0, 0.01, 8.0)))
    m = bt.v6_manifold("i_" + k)
    if k in ("pi", "pi_ports", "gpio", "csi", "fanplug"):  # Beta-4: Pi tiefer
        return m.translate([0, 0, bt.PI_Z - PI_Z_V6])
    return m.translate([bt.K2_NACH_HINTEN, 0, 0]) if k == "hub" else m


def fuge_pruefen(tub, lid, d=FUGE_SOLL):
    """Deckel um d nach vorne / hinten / links / rechts: zusätzliche Überschneidung mit dem Unterteil in mm³ (0 = Spiel ist da)"""
    ruhe = schnitt(tub, lid)
    return {n: round(max(0.0, schnitt(tub, lid.translate(v)) - ruhe), 1)
            for n, v in (("vorne", [-d, 0, 0]), ("hinten", [d, 0, 0]), ("links", [0, -d, 0]), ("rechts", [0, d, 0]))}


def blick_weitwinkel():
    """Neigung der Weitwinkel-Kamera in Grad aus der Lage in beta7_teile (minus = nach unten)"""
    v = np.array(bt.wc_lage(bt.B(-100.0, -99.0, -0.5, 0.5, -0.5, 0.5)).bounding_box())
    m = (v[:3] + v[3:]) / 2 - np.array(bt.WC_LAGE)
    return math.degrees(math.atan2(m[2], -m[0]))


def halter_v6(nr):
    """Halter 18 (seitlich) / 37 (hinten) aus dem v6-ZIP an ihrem Platz: Lage wie im 3D-Modell v6"""
    import zipfile
    import re
    with zipfile.ZipFile(os.path.join(bt.REPO, "hardware", "gehaeuse_v6_beta", "MoveEye_Gehaeuse_v6_Beta.zip")) as z:
        b = z.read(next(n for n in z.namelist() if re.search(r"_%s_[^/]*\.stl$" % nr, n)))
    d = np.frombuffer(b, np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("c", "<u2")]), offset=84)
    v, f = np.unique(d["v"].reshape(-1, 3), axis=0, return_inverse=True)
    v = v.astype(float)
    if nr == "37":
        v = np.c_[-v[:, 1], v[:, 0], v[:, 2]]                 # gedruckt 90° gedreht
    mj = json.load(open(os.path.join(bt.REPO, "simulator3d", "inhalte", "gehaeuse", "gehaeuse_v6_beta_modell.json"), encoding="utf-8"))
    t = next(t for t in mj["teile"] if t["nr"] == nr and t["id"].startswith("halter"))
    m = np.array(t["mitte"]) * 1000.0                         # Godot (y, z, x) ab Kippachse -> Unterteil
    ziel = np.array([m[2] + bt.AX, m[0] + bt.AY, m[1] + 151.3])
    return bt.aus_netz(v - (v.max(0) + v.min(0)) / 2 + ziel, f.reshape(-1, 3))


def beta4_pruefen(erg, txt, tub, lid, inn, h43):
    """Beta-4: Platz für die SSD-Karte, Ladebuchse, Lade-LED, Folientastatur, Haube 43, Halter 18 / 37 gegen die tiefere Einlass-Haube"""
    import beta7_komp_a as ka
    txt += ["", "G – Beta-4: Platz über dem Pi und neue Öffnungen der Rückwand"]
    raum, servo = ka.ssd_raum(), bt.v6_manifold("i_servo1")
    for nm, o in (("Unterteil", tub), ("Deckel", lid), ("Innenhalter", inn), ("Dreh-Servo", servo)):
        melden(erg, txt, f"Platz der SSD-Karte (85 × 56 × {bt.SSD_HOCH:g}) ∩ {nm}", schnitt(raum, o))
    frei = servo.bounding_box()[2] - (bt.PI_Z + 1.6)
    erg["platz_ueber_pi_mm"] = round(frei, 1)
    txt.append(f"  Platz über dem Pi bis zum Dreh-Servo {frei:.1f} mm (mindestens {bt.SSD_HOCH:g})  " + ("OK" if frei >= bt.SSD_HOCH else "FEHLER"))
    if frei < bt.SSD_HOCH:
        erg["befunde"].append(dict(wo="Platz über dem Pi", neu=f"nur {frei:.1f} mm"))
    k = ka.teile()
    for id_ in ("ladebuchse", "lade_led", "folientastatur", "ssd_karte"):
        m = bt.U(*[a for a, _ in k[id_]["stuecke"]])
        for nm, o in (("Unterteil", tub), ("Deckel", lid), ("Innenhalter", inn), ("Dreh-Servo", servo)):
            melden(erg, txt, f"{k[id_]['name']} ∩ {nm}", schnitt(m, o))
    am = h43.rotate([0, 0, 180]).translate([bt.LX + bt.WALL_REAR, bt.BUCHSE_YZ[0], bt.H43_Z0])
    melden(erg, txt, "Haube 43 ∩ Unterteil", schnitt(am, tub))
    for nr in ("18", "37"):
        h = halter_v6(nr)
        v, g = schnitt(tub, h), tub.min_gap(h, 10.0)
        erg["kollision"]["halter_" + nr] = dict(mm3=round(v, 1), abstand=round(g, 2))
        txt.append(f"  Halter {nr} ∩ Unterteil: {v:.1f} mm³, kleinster Abstand {g:.1f} mm; Haube 43: {am.min_gap(h, 30.0):.1f} mm")
        melden(erg, txt, f"Halter {nr} ∩ Unterteil", v)
        melden(erg, txt, f"Halter {nr} ∩ Haube 43", schnitt(am, h))


def main(schnell=False):
    erg = {"teile": {}, "kollision": {}, "befunde": []}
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
    for k in INNEN + ["innenhalter"]:
        if k == "innenhalter":
            o, o6 = inn, inn_v6
        else:
            o, o6 = innen(k), bt.v6_manifold("i_" + k)
        vb, v6 = schnitt(tub, o), schnitt(tub_v6, o6)
        erg["kollision"]["unterteil_" + k] = dict(beta_mm3=round(vb, 1), v6_mm3=round(v6, 1))
        melden(erg, txt, f"Unterteil ∩ {k}", vb, v6)
    for k in ("pi_ports", "x1206", "cells", "pi", "usba", "xh"):
        o = innen(k)
        vb, v6 = schnitt(inn, o), schnitt(inn_v6, bt.v6_manifold("i_" + k))
        erg["kollision"]["innenhalter_" + k] = dict(beta_mm3=round(vb, 1), v6_mm3=round(v6, 1))
        if einordnen(vb, v6):
            melden(erg, txt, f"Innenhalter ∩ {k}", vb, v6)
        else:
            txt.append(f"  Innenhalter ∩ {k}: Beta {vb:.1f} mm³, v6 {v6:.1f} mm³")
    v = schnitt(innen("wcam"), innen("hub"))
    v6 = schnitt(bt.v6_manifold("i_wcam"), bt.v6_manifold("i_hub"))
    erg["kollision"]["wcam_soundkarte"] = dict(beta_mm3=round(v, 1), v6_mm3=round(v6, 1), abstand=round(innen("wcam").min_gap(innen("hub"), 20.0), 2))
    melden(erg, txt, "Weitwinkel-Kamera ∩ Soundkarte", v, v6)
    txt.append(f"  Weitwinkel-Kamera ↔ Soundkarte (ohne Stecker): kleinster Abstand {erg['kollision']['wcam_soundkarte']['abstand']:.1f} mm")
    rj = bt.v6_manifold("i_pi_ports")
    gap = inn.min_gap(rj, 10.0)
    erg["kollision"]["innenhalter_rj45_abstand"] = round(gap, 2)
    txt.append(f"  Innenhalter ↔ Pi-Buchsen (Modell): kleinster Abstand {gap:.1f} mm")
    gb = basis()
    for nm, o in (("Unterteil", tub), ("Deckel", lid), ("Kammklemme/Kabel/Füsse", gb)):
        vb = schnitt(haube, o)
        g = haube.min_gap(o, 10.0)
        erg["kollision"]["haube_" + nm] = dict(mm3=round(vb, 1), abstand=round(g, 2))
        txt.append(f"  Regenhaube ∩ {nm}: {vb:.1f} mm³, kleinster Abstand {g:.1f} mm")
        melden(erg, txt, f"Regenhaube ∩ {nm}", vb)
    kp = schraubenkoepfe()
    for nr, nm in (("34", "Transporthaube 34"), ("42", "Regenhaube 42"), ("45", "U-Teil 45")):
        v = schnitt(teile[nr], kp)
        txt.append(f"  {nm} ∩ Köpfe der Deckelschrauben: {v:.1f} mm³, kleinster Abstand {teile[nr].min_gap(kp, 10.0):.2f} mm")
        melden(erg, txt, f"{nm} ∩ Köpfe der Deckelschrauben", v)
    for nm, o in (("Unterteil", tub), ("Kammklemme/Kabel/Füsse", gb)):
        v = schnitt(teile["34"], o)
        txt.append(f"  Transporthaube 34 ∩ {nm}: {v:.1f} mm³")
        melden(erg, txt, f"Transporthaube 34 ∩ {nm}", v)
    beta4_pruefen(erg, txt, tub, lid, inn, teile["43"])
    # --- F Deckelfuge, Blickrichtung ---
    txt += ["", f"F – Deckelfuge (Deckel in jede Richtung {FUGE_SOLL} mm schieben) und Blickrichtung der Weitwinkel-Kamera"]
    f7, f6 = fuge_pruefen(tub, lid), fuge_pruefen(tub_v6, bt.v6_manifold("02_lid"))
    erg["deckelfuge"] = dict(beta=f7, v6=f6)
    for n in f7:
        melden(erg, txt, f"Deckelfuge {n}: zu wenig Spiel", f7[n], f6[n])
    if max(f7.values()) <= MELDEN_AB:
        txt.append(f"  Deckelfuge: mindestens {FUGE_SOLL} mm Spiel rundum  OK")
    w = blick_weitwinkel()
    erg["weitwinkel_neigung_grad"] = round(w, 1)
    txt.append(f"  Weitwinkel-Kamera schaut {abs(w):.0f}° nach {'unten  OK' if w < 0 else 'OBEN  FEHLER (abgemacht: nach unten)'}; v6: 12° nach oben")
    erg["befunde"].append({"wo": "Weitwinkel-Kamera, Blickrichtung", **({"behoben": "v6 schaut 12° nach oben statt nach unten"} if w < 0 else
                                                                        {"schon_in_v6": "schaut nach oben statt nach unten"})})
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
        v = schnitt(u, o)
        txt.append(f"  U-Teil ∩ {nm}: {v:.1f} mm³, kleinster Abstand {u.min_gap(o, 10.0):.2f} mm")
        melden(erg, txt, f"U-Teil ∩ {nm}", v)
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
               f"Kammklemme {band.min_gap(gb_ := basis(), 30.0):.1f} mm  " + ("OK" if gb >= 2.0 and vb < 1e-3 else "FEHLER"))
    ww = bh.sicht_weitwinkel()
    v = schnitt(ww, bt.U(u, haube, schr, band))
    b = ww.bounding_box()                                    # Bildfeld aus beta7_haube: Mitte über oder unter der Linse?
    hoch = (b[2] + b[5]) / 2 > bt.WC_LAGE[2]
    if hoch != (blick_weitwinkel() > 0):
        txt.append("  FEHLER: beta7_haube.sicht_weitwinkel und beta7_teile.WC_KIPP schauen in verschiedene Richtungen")
    txt.append(f"  Weitwinkel (102° × 67°, 12° nach {'oben' if hoch else 'unten'}): Haube + U-Teil im Bild {v:.1f} mm³, Abstand {u.min_gap(ww, 30.0):.1f} mm  "
               + ("OK" if v < 1e-3 else "FEHLER"))
    for k in ("pir", "mic", "irled", "wcam"):
        o = innen(k)
        txt.append(f"  Stirnwand {k}: U-Teil {schnitt(u, o):.1f} mm³, Abstand {u.min_gap(o, 30.0):.1f} mm")
    txt += ["", "Einkauf Beta v7 (zusätzlich zu v6):"] + [f"  {n} × {t} – {z}" for n, t, z in bt.EINKAUF_BETA7]
    # --- A ohne Haube ---
    txt += ["", "A – ohne Regenhaube: Schwenken ±140° (FT90M 280°), Neigen ±70°"]
    stat = {"Unterteil": tub, "Deckel": lid}
    stat_v6 = {"Unterteil": tub_v6, "Deckel": bt.v6_manifold("02_lid")}
    neu_max = {k: (0.0, None) for k in stat}
    alt_max = {k: (0.0, None) for k in stat}                 # geerbt: das kleinere von Beta und v6 in derselben Stellung
    sch = range(-140, 141, 35 if schnell else 20)
    kip = (-70, 0, 70) if schnell else range(-70, 71, 35)
    for s in sch:
        for k in kip:
            b = bewegt(k, s)
            for nm in stat:
                vb, v6 = schnitt(stat[nm], b), schnitt(stat_v6[nm], b)
                d_, g_ = vb - v6, min(vb, v6)
                if d_ > neu_max[nm][0]:
                    neu_max[nm] = (d_, (s, k))
                if g_ > alt_max[nm][0]:
                    alt_max[nm] = (g_, (s, k))
    for nm, (d_, st) in neu_max.items():
        erg["kollision"]["ohne_haube_neu_" + nm] = dict(mm3=round(d_, 1), stellung=st)
        txt.append(f"  {nm}: neue Überschneidung gegenüber v6 höchstens {d_:.1f} mm³" + (f" (bei {st})" if st else ""))
        g_, sg = alt_max[nm]
        erg["kollision"]["ohne_haube_schon_in_v6_" + nm] = dict(mm3=round(g_, 1), stellung=sg)
        txt.append(f"  {nm}: schon in v6 höchstens {g_:.1f} mm³" + (f" (bei {sg})" if sg else ""))
        e = {k_: round(x, 1) for k_, x in (("neu", d_), ("schon_in_v6", g_)) if x > MELDEN_AB}
        if e:
            erg["befunde"].append(dict(wo=f"Kopf / Bügel ∩ {nm} (Schwenken ±140°, Neigen ±70°)", **e))
    txt[1:1] = ["", "Zusammenfassung (Überschneidungen über 1 mm³; Kontakt kann gewollt sein oder vom vereinfachten Modell kommen)"] + zusammenfassung(erg)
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
