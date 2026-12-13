"""Provisorischer Kopf + Seitendeckel für SG90 (Masse Besitzer 13.12.2026): A 32,4 B 23,4 C 20,0 D 6,0 E 31,3 G 12,0 H 27,5."""
import os, sys
V6 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Quellcode", "v6")   # Quelle v6 im Repository
sys.path.insert(0, V6); os.chdir(V6)
import v6_druck as d
e, pt = d.e, d.pt
from csg import *
LUFT = 0.5
A, B, C, D_, E, G, H = 32.4, 23.4, 20.0, 6.0, 31.3, 12.0, 27.5
alt_horn = pt.HORN_TOP
# Servo-Masse setzen und abgeleitete Grössen neu rechnen
pt.SV_L, pt.SV_W, pt.SV_SHAFT_OFF = B, G, D_
pt.SV_TAB_Z = C - pt.SV_TAB_T
pt.TAB_TOP_TO_BOTTOM = C
mg_shaft_above_tab = 31.0 - 18.4          # ANNAHME MG90S
pt.HORN_TOP = alt_horn - (mg_shaft_above_tab - (E - C))   # Horn-Aussenfläche näher an der Lasche
pt.TAB_TOP = pt.A1 + pt.ARM_HORN_RECESS - pt.HORN_TOP
pt.TAB_Y0 = pt.TAB_TOP - pt.SV_TAB_T
pt.SV_TOP_END, pt.SV_BOT_END = D_, -(B - D_)
pt.TBC = -(B / 2 - D_)
TABX = (A - B) / 2

def part_head_sg90():
    P = pt
    keep = box(P.HX0 - 1, P.HX1 + P.VIS_L + 1, P.OPEN_Y, P.HW / 2 + 1, -P.HH, P.HH)
    cav = P.rx_box(P.HX0 + P.SHELL_T, P.FB, P.HW, P.HH - 2 * P.SHELL_T, P.H_R - P.SHELL_T, y=-P.SHELL_T)
    shell = D(P._profile(P.HX0, P.HX1), cav)
    add = [P._visor()] + P._side_columns()
    add += [cyl_x(y, z, P.FB - P.CAM3_STAND, P.FB + 0.5, 4.5) for y, z in P.cam3_holes()]
    ts = P.FB - P.THERM_STAND
    add += [cyl_x(*P.therm_pos(u, v), ts, P.FB + 0.5, 4.0) for u, v in P.THERM_HOLES]
    add += [cyl_x(*P.therm_pos(38.5, v), ts, P.FB + 0.5, 3.0) for v in (-0.6, P.THERM_H + 0.6)]
    yb1 = P.HW / 2 - P.SHELL_T + 0.2
    zt0, zt1 = P.SV_TOP_END + LUFT, P.SV_TOP_END + TABX + 2.3
    zb0, zb1 = P.SV_BOT_END - TABX - 2.3, P.SV_BOT_END - LUFT
    for z0, z1 in ((zt0, zt1), (zb0, zb1)):
        add.append(box(-G / 2 - 2, G / 2 + 2.3, P.TAB_TOP, yb1, z0, z1))
    rim_y0 = P.TAB_TOP - 1.5
    for s in (-1, 1):
        for z0, z1 in ((P.SV_TOP_END - 0.5, zt1), (zb0, P.SV_BOT_END + 0.5)):
            x0, x1 = sorted([s * (G / 2 + LUFT), s * (G / 2 + 1.7)])
            add.append(box(x0, x1, rim_y0, P.TAB_TOP + 0.1, z0, z1))
    add.append(box(-G / 2 - 1.7, G / 2 + 1.7, rim_y0, P.TAB_TOP + 0.1, P.SV_TOP_END + TABX + LUFT, zt1))
    add.append(box(-G / 2 - 1.7, G / 2 + 1.7, rim_y0, P.TAB_TOP + 0.1, zb0, P.SV_BOT_END - TABX - LUFT))
    body = I(U(shell, *add), keep)
    cut = [cyl_x(P.CAM3_LENS_Y, P.CAM3_LENS_Z, P.FB - 1, P.HX1 + 1, P.CAM3_WIN_D)]
    my, mz = P.therm_pos(P.THERM_MOD[0], P.THERM_MOD[1]); m = P.THERM_MOD[2] + 1.0
    cut.append(T([P.FB - 1, my, mz], R([0, 90, 0], RBox(m, m, P.FRONT_T + 2, 1.2))))
    cut += [cyl_x(y, z, P.FB - P.CAM3_STAND - 1, P.HX1 - 1.0, 1.8) for y, z in P.cam3_holes()]
    cut += [cyl_x(*P.therm_pos(u, v), ts - 1, P.HX1 - 1.0, 1.7) for u, v in P.THERM_HOLES]
    for x, z, full in P.SIDE_SCREWS:
        cut.append(cyl_y(x, z, P.OPEN_Y - 1, P.OPEN_Y + 10, 2.6))
    # Schlüsselloch: Welle Ø13 + 2. Buckel Richtung Körper (-z), Breite 8, bis 7 mm
    y0w, y1w = P.HW / 2 - P.SHELL_T - 1, P.HW / 2 + 1
    cut += [cyl_y(0, 0, y0w, y1w, 13.0), cyl_y(0, -7.0, y0w, y1w, 8.0), box(-4.0, 4.0, y0w, y1w, -7.0, 0)]
    # Einführschrägen an den Laschen-Führungen (45°, 0,6 mm)
    for s in (-1, 1):
        cut.append(T([s * (G / 2 + LUFT), rim_y0, 0], R([0, 0, 45 * s], box(-0.42, 0.42, -0.42, 0.42, -40, 40))))
    # Kernlöcher Ø1,6 für die Servoschrauben (Lochabstand H)
    for zc in (P.TBC + H / 2, P.TBC - H / 2):
        cut.append(cyl_y(0, zc, P.TAB_TOP - 3, P.TAB_TOP + 6.0, 1.6))
    # Rückwand wie Original
    cut.append(T([P.HX0 - 1, -3, -P.HH / 2 + 8.5], R([0, 90, 0], RBox(6, 24, P.SHELL_T + 2, 2.9))))
    for i in range(4):
        cut.append(T([P.HX0 - 1, -12, 4 + i * 5], R([0, 90, 0], RBox(2.2, 20, P.SHELL_T + 2, 1.05))))
    return D(body, *cut)

def teil_kopf():
    with e._pt_r3():
        return part_head_sg90()

def teil_sd():
    # Stempel 1 mm kürzer als bisher (Servo ist verschraubt, Stempel nur Anschlag)
    old = pt.TAB_TOP
    with e._pt_r3():
        pt.TAB_TOP = old - 0.7
        try:
            return e.part_sidecover_r2()
        finally:
            pt.TAB_TOP = old

if __name__ == "__main__":
    from export import mesh, orient, write_stl
    from decimate import cluster_qem_manifold
    print("TAB_TOP", round(pt.TAB_TOP, 2), "Block-Dicke", round(pt.HW / 2 - pt.SHELL_T + 0.2 - pt.TAB_TOP, 2), "HORN_TOP", round(pt.HORN_TOP, 2))
    for nm, fn, rot in (("06_Kopf_SG90_provisorisch", teil_kopf, [-90, 0, 0]), ("07_Seitendeckel_SG90_provisorisch", teil_sd, [90, 0, 0])):
        v, f = mesh(fn(), 0.2); v, f, nb = cluster_qem_manifold(v, f, 0.8); v, f = orient(v, f, rot)
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "MoveEye_" + nm + ".stl"); write_stl(p, v, f); print(p, len(f), nb, (v.max(0) - v.min(0)).round(1))
