"""MoveEye v6 – Transport-Haube aus einem Stück (Entwurf 1, Testdruck 1, 09.12.2026; Teile 34 Haube, 35 Stopfen, 36 TPU-Streifen).

Entscheide des Besitzers (09.12.2026): oben R 10 mm abgerundet, keine scharfen Kanten; ein Stück statt zwei Hälften; Rand greift
unten übers Gehäuse (Verdrehsicherung im Rucksack); PETG + TPU-Streifen; Gummiband ca. 10 mm quer darüber – ab der 2. Runde
(09.12.2026) in der Mitte der Haube (y -40), mit Laschen als Brücke über das Regendach des Lüfters (beidseits gleich); vorne
bleiben Kamera und Öffnungen frei; hinten mehr Luft fürs Kabel (geht hinten beim Kopf rein);
Stopfen fürs Sichtfenster mit Griffmulde; Wand 2,0 mm. NOCH NICHT GEDRUCKT UND NICHT ERPROBT.

Koordinaten wie gehaeuse_v6_beta.glb, umgerechnet in mm: x quer (links -, rechts +), y vorne +, z oben (glb: x, -z, y).
Pan-Achse x = y = 0, Kippachse parallel x bei y = 0, z = 5. Deckel-Oberfläche z = -57,3, Fuge Unterteil/Deckel z = -63,3.

Aufbau: Haube senkrecht von oben aufsetzen. Rand greift 6,7 mm übers Unterteil (TPU-Streifen innen), Auflage-Pads auf
dem Deckel, Rippen von oben mit dem «Schatten» von Kopf / Lampenschacht / Bügel (1,2 mm Luft) sperren Neigen und
Schwenken. Hinten Schräge 50° über Kammklemme und Kabelbogen. Gummiband 10 mm quer bei y -40: auf dem Dach in einer Rille
(12 × 2 mm), an den Seiten zwischen zwei runden Leisten, unter dem Rand über je eine Lasche (bis z -90, 2 mm vom Regendach). Fenster vorne für Kamera + Wärmebild mit Stopfen (Griffmulde).
Druck: Dach unten, ohne Stützen.

Die bewegten Teile kommen aus dem 3D-Modell der Werkstatt (simulator3d/inhalte/gehaeuse/gehaeuse_v6_beta.glb, ohne die Haube
selbst; anderer Ort: Umgebungsvariable HAUBE6_GLB). Braucht numpy, trimesh, manifold3d, shapely.

    python3 haube6.py              # haube.stl + stopfen.stl (Modell-Koordinaten) nach GEH_STL (Standard <tmp>/haube6_out)
    python3 haube6_check.py        # Kollision mit dem v6-Modell + Sperre (Neigen / Schwenken nach wenigen Grad)
    python3 haube6_druck.py        # Druckrichtung + Fläche > 45° überhängend; haube_druck.stl, stopfen_druck.stl
In die Werkstatt (glb + Modell-Daten): python3 werkzeuge/gehaeuse_v6_beta.py --haube
"""
import os
import sys
import tempfile
import numpy as np
import trimesh
import manifold3d as mf
from shapely.geometry import Polygon, box as sbox

HIER = os.path.dirname(os.path.abspath(__file__))
GLB = os.environ.get("HAUBE6_GLB") or os.path.normpath(os.path.join(HIER, "..", "..", "..", "..", "simulator3d", "inhalte",
                                                                       "gehaeuse", "gehaeuse_v6_beta.glb"))
OUT = os.environ.get("GEH_STL") or os.path.join(tempfile.gettempdir(), "haube6_out")

# ---------------- das v6-Modell (früher geo.py) ----------------
MOVING = ['turntable', 'yoke', 'arm2', 'head', 'side', 'holder', 'klotz', 'lhdeckel', 'diff', 'star_w', 'star_ir', 'lens_w',
          'lens_ir', 'tube', 'pin', 'bearing', 'bearing2', 'servo2', 'horn2', 'cam3', 'therm']
FIXED = ['tub', 'lid', 'half_a', 'half_b', 'tpu', 'gasket', 'feet']
_SZENE = None


def M(n):
    """ein Teil des v6-Modells in mm, x quer, y vorne, z oben"""
    global _SZENE
    if _SZENE is None:
        _SZENE = trimesh.load(GLB)
    g = _SZENE.geometry[n].copy()
    v = g.vertices * 1000
    g.vertices = np.c_[v[:, 0], -v[:, 2], v[:, 1]]
    return g


# ---------------- Parameter ----------------
R = 10.0                 # Rundung aussen oben / Ecken
WALL = 2.0
TUB_X, TUB_YF, TUB_YB = 68.6, 42.5, -123.0     # Unterteil oben (Modell)
GAP = 0.6                # Luft zum Unterteil
TPU_T = 1.2              # TPU-Streifen innen am Rand
XI = TUB_X + GAP + TPU_T                        # innen 70,4
YFI, YBI = TUB_YF + GAP + TPU_T, TUB_YB - GAP - TPU_T
XO, YFO, YBO = XI + WALL, YFI + WALL, YBI - WALL
Z_BOT = -70.0            # Rand unten (Öffnungen vorne ab -77, Lüfterdach rechts ab -73)
Z_TOP = 55.0             # Dach aussen
SL_Y0, SL_ANG, Z_BACK = -64.0, 50.0, -20.0     # Schräge: beginnt oben bei y -64, 50°, endet hinten bei z -20
LID_TOP = -57.3
RIB_T, RIB_GAP = 2.0, 0.8
WIN = (-46.0, 11.0, -26.0, 33.0, 4.0)          # Fenster x0, x1, z0, z1, Eckradius
BAND_W = 10.0                                  # Gummiband ca. 10 mm breit
# Besitzer 09.12.2026 (2. Runde): «hätte ich das Gummiband lieber in der Mitte der Haube» -> Bandebene quer bei y = -40
# (Ebene normal zu y), die frühere Stufe auf der Schräge entfällt. Je Seite 1 mm Luft neben dem Band.
BAND_Y, BAND_LUFT = -40.0, 1.0
RILLE_T = 2.0            # Dach: Rille 12 mm breit, 2 mm tief (statt aufgesetzter Leisten: mit Dach unten ohne Stützen druckbar),
#                          darunter das Dach innen um 2 mm verstärkt; Kanten R 1
LEISTE_R = 1.25          # Seiten: runde Leisten (Ø 2,5, stehen 2 mm vor), Band dazwischen
# «B ja Brücke…»: das Band läuft unter dem Rand weiter übers Unterteil; rechts liegt das Regendach des Lüfter-Einlasses
# (gemessen im v6-Modell: bis x 73,0 bei z -71,7 … -73,7, x 69,9 bei z ≈ -77, y -81,5 … -34), links bei z -91 … -98 ein
# Vorsprung bis x -73,4 (y -56 … -6). Laschen beidseits («möglichst symmetrisch»): Innenfläche |x| = 75,0 (≥ 2 mm vom
# Regendach, ≥ 6 mm vom Unterteil), 2 mm Wand, bis z -90, Breite Band + 2 × 4,5 mm, alle Kanten gerundet.
LASCHE_X, LASCHE_T, LASCHE_Z, LASCHE_RAND = 75.0, 2.0, -90.0, 4.5


def rounded(poly, r):
    return poly.buffer(-r, join_style=1).buffer(r, join_style=1, resolution=16)


def cs(poly):
    from shapely.geometry.polygon import orient
    poly = orient(poly, 1.0)
    return mf.CrossSection([list(map(tuple, np.array(poly.exterior.coords)[:-1]))])


def ext_x(poly_yz, x0, x1):      # Polygon (y, z) entlang x extrudieren
    m = cs(poly_yz).extrude(x1 - x0)                  # Polygon in (X=y, Y=z), Höhe in Z
    m = m.transform([[0, 0, 1, x0], [1, 0, 0, 0], [0, 1, 0, 0]])   # (y,z,h) -> x=h+x0, y, z
    return m


def ext_y(poly_xz, y0, y1):
    m = cs(poly_xz).extrude(y1 - y0)
    return m.transform([[1, 0, 0, 0], [0, 0, 1, y0], [0, 1, 0, 0]])


def ext_z(poly_xy, z0, z1):
    return cs(poly_xy).extrude(z1 - z0).translate([0, 0, z0])


def slope_pts(off):
    """Profil (y, z) aussen bzw. um off nach innen versetzt (ohne Rundung)."""
    t = np.tan(np.radians(SL_ANG))
    yb = SL_Y0 - (Z_TOP - Z_BACK) / t
    return yb


def outer_solid(off=0.0, zb=Z_BOT, r=R):
    yb = slope_pts(0)
    yz = Polygon([(YFO, zb - 50), (YFO, Z_TOP), (SL_Y0, Z_TOP), (yb, Z_BACK), (YBO, Z_BACK), (YBO, zb - 50)])
    rille_aus = off == 0.0
    xz = Polygon([(-XO, zb - 50), (XO, zb - 50), (XO, Z_TOP), (-XO, Z_TOP)])
    xy = sbox(-XO, YBO, XO, YFO)
    if off:
        yz, xz, xy = yz.buffer(-off, join_style=2), xz.buffer(-off, join_style=2), xy.buffer(-off, join_style=2)
        r = max(r - off, 0.6)
    yz, xz, xy = rounded(yz, r), rounded(xz, r), rounded(xy, r)
    if rille_aus:                                              # Rille fürs Band quer übers Dach, Kanten R 1 (öffnen + schliessen)
        yz = yz.difference(rille()[0])
        yz = yz.buffer(-1.0, join_style=1, resolution=8).buffer(1.0, join_style=1, resolution=8)
        yz = yz.buffer(1.0, join_style=1, resolution=8).buffer(-1.0, join_style=1, resolution=8)
    big = 400
    s = ext_x(yz, -big, big) ^ ext_y(xz, -big, big) ^ ext_z(xy, zb - 60, Z_TOP + 20)
    return s


def box3(x0, x1, y0, y1, z0, z1):
    return mf.Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])


def slope_z(y):
    t = np.tan(np.radians(SL_ANG))
    return Z_TOP - (SL_Y0 - y) * t


# ---------------- Bewegte Teile: Höhenkarte («Schatten» von oben) ----------------
def moving_cloud():
    pts = []
    for n in MOVING:
        g = M(n)
        pts.append(g.vertices)
        pts.append(trimesh.sample.sample_surface(g, 4000, seed=1)[0])
    return np.vstack(pts)


def heightmap(P, step=1.0, dil=RIB_GAP + 0.3):
    xs = np.arange(-XI, XI + step, step); ys = np.arange(YBI, YFI + step, step)
    H = np.full((len(xs), len(ys)), -np.inf)
    ix = np.clip(((P[:, 0] + XI) / step).astype(int), 0, len(xs) - 1)
    iy = np.clip(((P[:, 1] - YBI) / step).astype(int), 0, len(ys) - 1)
    np.maximum.at(H, (ix, iy), P[:, 2])
    k = int(np.ceil(dil / step)); Hd = H.copy()
    for dx in range(-k, k + 1):
        for dy in range(-k, k + 1):
            if dx * dx + dy * dy <= k * k:
                Hd = np.maximum(Hd, np.roll(np.roll(H, dx, 0), dy, 1))
    return xs, ys, Hd


def rib_floor(x, y):
    """Tiefste Rippen-Unterkante: hinter dem Kopf (Kabel vom Kopf zum Haken) höher, vor dem Fenster nicht unter 35."""
    if y < -9:
        return None          # hinter dem Kopf keine Rippen: dort läuft das Kabel von der Kammklemme in den Kopf
    if y > 30 and WIN[0] - 3 < x < WIN[1] + 3:
        return WIN[3] + 2.0
    return -15.0


def ribs(xs, ys, Hd):
    out = []
    near = Hd.copy()
    # nur dort, wo Teile in der Nähe sind (6 mm um den Umriss), sonst keine Rippe
    k = 5; foot = Hd > -15.0          # nur Kopf, Schacht, Bügel-Laschen (nicht der Drehteller)
    fd = foot.copy()
    for dx in range(-k, k + 1):
        for dy in range(-k, k + 1):
            fd |= np.roll(np.roll(foot, dx, 0), dy, 1)
    # Rippen quer (Ebene normal x) und längs (normal y)
    for xr in [-52, -34, -16, 2, 20, 38, 54]:
        i = int(round((xr + XI))); sl = slice(max(i - 1, 0), i + 2)
        prof = []
        for j, y in enumerate(ys):
            if not fd[sl, j].any():
                prof.append(None); continue
            h = Hd[sl, j].max(); fl = rib_floor(xr, y)
            if fl is None:
                prof.append(None); continue
            zb = max(h + RIB_GAP if np.isfinite(h) else -99, fl)
            prof.append(zb)
        out += _profile_to_solid(ys, prof, xr, 'x')
    for yr in [30, 12, -5]:
        j = int(round(yr - YBI)); sl = slice(max(j - 1, 0), j + 2)
        prof = []
        for i, x in enumerate(xs):
            if not fd[i, sl].any():
                prof.append(None); continue
            h = Hd[i, sl].max(); fl = rib_floor(x, yr)
            if fl is None:
                prof.append(None); continue
            zb = max(h + RIB_GAP if np.isfinite(h) else -99, fl)
            prof.append(zb)
        out += _profile_to_solid(xs, prof, yr, 'y')
    return out


def _profile_to_solid(us, prof, c, axis):
    sol = []; run = []
    for u, z in list(zip(us, prof)) + [(None, None)]:
        if z is not None:
            run.append((u, z)); continue
        if len(run) >= 3:
            pts = [(u_, z_) for u_, z_ in run]
            # Stufenprofil: je Stützpunkt Breite 1 mm
            poly = [(run[0][0] - 0.5, 200)]
            for u_, z_ in run:
                poly += [(u_ - 0.5, z_), (u_ + 0.5, z_)]
            poly += [(run[-1][0] + 0.5, 200)]
            P = Polygon(poly).buffer(0)
            if axis == 'x':
                sol.append(ext_x(P, c - RIB_T / 2, c + RIB_T / 2))
            else:
                sol.append(ext_y(Polygon([(p[0], p[1]) for p in P.exterior.coords]), c - RIB_T / 2, c + RIB_T / 2))
        run = []
    return sol


def _kapsel(a, b, r):
    """runde Leiste: Hülle zweier Kugeln (keine scharfen Kanten, Enden halbrund)"""
    return mf.Manifold.batch_hull([mf.Manifold.sphere(r, 24).translate(list(a)), mf.Manifold.sphere(r, 24).translate(list(b))])


def rille():
    """-> (Schnitt, Verstärkung): Rille quer übers Dach bei BAND_Y (12 × 2 mm, Kanten R 1) und darunter innen 2 mm mehr Dach
    (Flanken 45°, mit Dach unten druckbar)"""
    w = BAND_W / 2 + BAND_LUFT
    cut = Polygon([(BAND_Y - w, Z_TOP - RILLE_T), (BAND_Y + w, Z_TOP - RILLE_T), (BAND_Y + w, Z_TOP + 20), (BAND_Y - w, Z_TOP + 20)])
    zi = Z_TOP - WALL                                          # Dach innen
    plus = Polygon([(BAND_Y - w - 2 - RILLE_T, zi + 0.5), (BAND_Y + w + 2 + RILLE_T, zi + 0.5),
                    (BAND_Y + w + 2, zi - RILLE_T), (BAND_Y - w - 2, zi - RILLE_T)])
    return cut, ext_x(plus, -200, 200)


def leisten():
    """Seiten: je zwei runde, senkrechte Leisten bei BAND_Y ± (5 + 1 + R) von der Dachrundung bis zum Rand, schräg über den
    Übergang auf die Lasche und auf ihr bis unten. -> (Liste Manifold, Bandmitte (y, z))"""
    sols = []
    lx = LASCHE_X + LASCHE_T                                   # Aussenfläche der Lasche
    for sgn in (-1, 1):
        y0 = BAND_Y + sgn * (BAND_W / 2 + BAND_LUFT + LEISTE_R)
        for side in (-1, 1):
            xw = side * (XO + 0.75)
            xl = side * (lx + 0.75)
            pts = [(xw, y0, Z_TOP - R - 2.0), (xw, y0, Z_BOT + 9.0), (xl, y0, Z_BOT + 2.0), (xl, y0, LASCHE_Z + 2.0)]
            for a_, b_ in zip(pts[:-1], pts[1:]):
                sols.append(_kapsel(a_, b_, LEISTE_R))
    return sols, (BAND_Y, Z_TOP - RILLE_T)


def laschen():
    """Brücke fürs Band unter dem Rand (beide Seiten gleich): Platte 2 mm bei |x| 75 … 77, z bis -90, Breite Band + 2 × 4,5;
    oben mit 45° an die Wand der Haube (Hülle aus Kugeln R 1: alle Kanten rund, ohne Stützen druckbar)"""
    out = []
    r = 1.0
    w = BAND_W / 2 + LASCHE_RAND
    xm = LASCHE_X + LASCHE_T / 2
    for side in (-1, 1):
        platte, joch = [], []                                  # zwei Hüllen: sonst schneidet die Hülle die Ecke zum Regendach ab
        for y in (BAND_Y - w + 3.0, BAND_Y + w - 3.0):        # untere Ecken R 3: Kugeln auf einem Viertelkreis
            c = -1 if y < BAND_Y else 1
            for k in range(6):
                a = np.radians(90 * k / 5)
                platte.append((side * xm, y + c * 2.0 * np.sin(a), LASCHE_Z + r + 2.0 - 2.0 * np.cos(a)))
        zj = Z_BOT + 3.0 + (xm - XI - r) + 1.0                 # dort beginnt die 45°-Verbindung an der Wand
        for y in (BAND_Y - w + r, BAND_Y + w - r):
            platte.append((side * xm, y, Z_BOT + 3.0))                    # oben auf der Lasche
            joch += [(side * xm, y, Z_BOT + 3.0), (side * xm, y, Z_BOT + 1.0), (side * (XI + r), y, zj), (side * (XO - r), y, zj)]
        for P_ in (platte, joch):
            out.append(mf.Manifold.batch_hull([mf.Manifold.sphere(r, 16).translate(list(p_)) for p_ in P_]))
    return out


def pads():
    """Auflage auf dem Deckel (z -57,3): Klötze an den Innenwänden, oben 45° (druckbar mit Dach unten)."""
    sols = []
    spots = [(-1, -100), (-1, -40), (-1, 20), (1, -100), (1, -40), (1, 20)]
    for side, y in spots:
        x_in = side * (XI - 10.0)
        prof = Polygon([(x_in, LID_TOP + 0.1), (side * XI, LID_TOP + 0.1), (side * XI, LID_TOP + 10.2)])
        sols.append(ext_y(prof, y - 4, y + 4))
    for y0, d, xs in [(YFI, -1, (-60, 60)), (YBI, 1, (-45, 45))]:
        # vorne bei x ±60 statt ±45 (2. Runde, haube6_check «Aufsetzen»): bei ±45 streifte der Klotz links beim senkrechten
        # Aufsetzen die vordere Ecke des Kopfs (Kopf bis y 37, x -54 … 9)
        for x in xs:
            prof = Polygon([(y0, LID_TOP + 0.1), (y0 + d * 10.0, LID_TOP + 0.1), (y0, LID_TOP + 10.2)])
            sols.append(ext_x(prof, x - 4, x + 4))
    return sols


def window_cut():
    x0, x1, z0, z1, r = WIN
    p = rounded(sbox(x0, z0, x1, z1), r)
    return ext_y(p, YFI - 1, YFO + 1)


def build():
    outer = outer_solid()
    inner = outer_solid(WALL)
    shell = outer - inner
    P = moving_cloud(); xs, ys, Hd = heightmap(P)
    rb = mf.Manifold.batch_boolean(ribs(xs, ys, Hd), mf.OpType.Add) ^ inner
    ls, band = leisten()
    lst = mf.Manifold.batch_boolean(ls, mf.OpType.Add) - inner
    pd = mf.Manifold.batch_boolean(pads(), mf.OpType.Add) ^ inner
    plus = rille()[1] ^ outer                                  # Dach unter der Rille 2 mm dicker (innen)
    h = shell + plus + rb + pd
    h = h - window_cut()
    h = h ^ box3(-200, 200, -200, 200, Z_BOT, 200)
    h = h + mf.Manifold.batch_boolean(laschen(), mf.OpType.Add) + lst   # Laschen und Leisten reichen unter den Rand
    return h, band


def plug():
    x0, x1, z0, z1, r = WIN
    body = ext_y(rounded(sbox(x0 + 0.2, z0 + 0.2, x1 - 0.2, z1 - 0.2), r - 0.2), YFI + 0.2, YFO)
    fl = ext_y(rounded(sbox(x0 - 3, z0 - 3, x1 + 3, z1 + 3), r + 3), YFO, YFO + 3.0)
    p = body + fl
    # Rastnasen 0,4 mm oben und unten, knapp hinter der Innenkante der Wand
    for z, s in ((z1 - 0.2, 1), (z0 + 0.2, -1)):
        tri = Polygon([(YFI + 0.2, z), (YFI + 1.6, z), (YFI + 1.6, z + s * 0.45)])
        p = p + ext_x(tri, (x0 + x1) / 2 - 12, (x0 + x1) / 2 + 12)
    # Griffmulde: 45°-Fase unten an der Aussenkante, 26 breit, 2,5 tief
    gm = Polygon([(YFO + 3.0 + 1, z0 - 3 - 1), (YFO + 3.0 - 2.5, z0 - 3 - 1), (YFO + 3.0 + 1, z0 - 3 + 3.5)])
    p = p - ext_x(gm, (x0 + x1) / 2 - 13, (x0 + x1) / 2 + 13)
    return p


def tpu_strips():
    """TPU-Streifen innen am Rand (4 Stück, 1,2 × 6 mm), zum Einkleben."""
    hgt = -63.3 + 0.5 - Z_BOT
    return {"links_rechts": (YFI - YBI - 2 * R, hgt), "vorne_hinten": (2 * XI - 2 * R, hgt)}


def to_trimesh(m):
    me = m.to_mesh()
    return trimesh.Trimesh(np.array(me.vert_properties)[:, :3], np.array(me.tri_verts), process=False)


def teile():
    """-> {"haube": Manifold, "stopfen": Manifold} in Modell-Koordinaten (mm) und die Mitte des Bandes (y, z)"""
    h, band = build()
    return {"haube": h, "stopfen": plug()}, band


if __name__ == "__main__":
    import json
    os.makedirs(OUT, exist_ok=True)
    T, band = teile()
    h = T["haube"]
    th = to_trimesh(h); tp = to_trimesh(T["stopfen"])
    th.export(os.path.join(OUT, 'haube.stl')); tp.export(os.path.join(OUT, 'stopfen.stl'))
    info = {"haube_vol_cm3": h.volume() / 1000, "stopfen_vol_cm3": T["stopfen"].volume() / 1000,
            "bounds": [list(map(float, th.bounds[0])), list(map(float, th.bounds[1]))], "band_mitte_yz": band,
            "watertight": bool(th.is_watertight), "tpu": tpu_strips(), "aus": OUT}
    print(json.dumps(info, indent=1, default=float))
