"""MoveEye v6 – Transport-Haube (Teil 34): Kollision mit dem v6-Modell und Sperre (früher check6.py im Arbeitsordner;
nicht verwechseln mit check6.py für das ganze Gehäuse v6).

    python3 haube6.py && python3 haube6_check.py      # liest haube.stl aus GEH_STL (Standard <tmp>/haube6_out)

Grundstellung: keine Punkte der Teile in der Haube (soll 0), kleinster Abstand je Teil. Sperre: Punkte der bewegten Teile in der
Haube nach Drehung um ±1 / 2 / 3 / 5° (Schwenken um z, Neigen um x bei z = 5) – soll nach wenigen Grad > 0 sein.
Ergebnis 09.12.2026: keine Kollision, kleinste Luft ca. 0,8 mm, Sperre greift nach ca. 2–3°. Gerechnet, nicht gedruckt.
2. Runde (Band in der Mitte, Laschen): dazu «Aufsetzen» (Haube senkrecht von oben, alle 2 mm von 160 mm Höhe bis unten: kein
Teil darf in der Haube stecken, sonst bleibt sie hängen) und «Laschen» (Abstand der Laschen zum Unterteil mit Regendach, ≥ 2 mm).
Ergebnis 2. Runde: Laschen rechts 2,04 mm vom Regendach, links 2,56 mm; Aufsetzen frei (vordere Klötze dafür bei x ±60 – bei ±45
streifte der linke die vordere Ecke des Kopfs); Grundstellung und Sperre wie oben.
"""
import os
import sys
import numpy as np
import trimesh

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from haube6 import M, MOVING, OUT     # noqa: E402

hm = trimesh.load(os.path.join(OUT, 'haube.stl'))
TILT = ['head', 'side', 'holder', 'klotz', 'lhdeckel', 'diff', 'star_w', 'star_ir', 'lens_w', 'lens_ir', 'tube', 'pin', 'cam3',
        'therm', 'servo2']
FIX = ['tub', 'lid', 'half_a', 'half_b', 'tpu', 'gasket']


def cloud(names, n=1500):
    out = {}
    for k in names:
        g = M(k)
        out[k] = np.vstack([g.vertices, trimesh.sample.sample_surface(g, n, seed=2)[0]])
    return out


C = cloud(MOVING + FIX)


def inside(P):
    out = np.zeros(len(P), bool)
    lo, hi = hm.bounds
    m = np.all((P > lo - 0.1) & (P < hi + 0.1), axis=1)
    idx = np.where(m)[0]
    for i in range(0, len(idx), 3000):
        j = idx[i:i + 3000]
        out[j] = hm.contains(P[j])
    return out


def rot(P, axis, ang, c):
    a = np.radians(ang)
    ca, sa = np.cos(a), np.sin(a)
    Q = P - c
    if axis == 'z':
        R = np.array([[ca, -sa, 0], [sa, ca, 0], [0, 0, 1]])
    else:
        R = np.array([[1, 0, 0], [0, ca, -sa], [0, sa, ca]])
    return Q @ R.T + c


def aufsetzen():
    """Haube senkrecht von oben: ein Punkt eines Teils bleibt hängen, wenn senkrecht unter ihm Material der Haube liegt
    (Strahl nach unten trifft die Haube in Grundstellung). -> {Teil: Anzahl Punkte}"""
    ri = trimesh.ray.ray_triangle.RayMeshIntersector(hm)
    lo, hi = hm.bounds
    out = {}
    for k, P in C.items():
        m = np.all((P[:, :2] > lo[:2] - 0.1) & (P[:, :2] < hi[:2] + 0.1), axis=1) & (P[:, 2] > lo[2])
        q = P[m]
        if not len(q):
            continue
        hit = ri.intersects_any(q - np.array([0, 0, 0.05]), np.tile([0.0, 0.0, -1.0], (len(q), 1)))
        if hit.any():
            out[k] = int(hit.sum())
    return out


def laschen_abstand():
    """kleinster Abstand der Laschen (nur sie, haube6.laschen()) zum Unterteil mit Regendach"""
    import manifold3d as mf
    import haube6 as H
    la = H.to_trimesh(mf.Manifold.batch_boolean(H.laschen(), mf.OpType.Add))
    t = M('tub')
    P = np.vstack([t.vertices, trimesh.sample.sample_surface(t, 300000, seed=4)[0]])
    m = (np.abs(P[:, 0]) > 60) & (P[:, 2] < -55) & (P[:, 1] > -60) & (P[:, 1] < -20)
    pq = trimesh.proximity.ProximityQuery(la)
    out = {}
    for side, nm in ((1, 'rechts (Regendach)'), (-1, 'links')):
        q = P[m & (np.sign(P[:, 0]) == side)]
        out[nm] = float((-pq.signed_distance(q)).min())
    return out


if __name__ == "__main__":
    print('--- Laschen: kleinster Abstand zum Unterteil (soll >= 2 mm)')
    for k, v in laschen_abstand().items():
        print(f'  {k:20s} {v:6.2f} mm')
    print('--- Aufsetzen senkrecht von oben (soll: nirgends hängen)')
    a = aufsetzen()
    print('  ' + ('hängt an ' + ', '.join('%s (%d Punkte)' % x for x in a.items()) if a else 'frei bis ganz unten'))
    print('--- Grundstellung: Punkte in der Haube (soll 0)')
    for k, P in C.items():
        c = inside(P).sum()
        if c:
            print('  KOLLISION', k, c)
    pq = trimesh.proximity.ProximityQuery(hm)
    for k in ['head', 'holder', 'yoke', 'arm2', 'lhdeckel', 'diff', 'half_b', 'lid', 'tub']:
        d = pq.signed_distance(C[k][::5])
        print(f'  min Abstand {k:10s} {(-d).min():6.2f} mm')
    print('--- Sperre: Anzahl Punkte in der Haube nach Drehung (soll > 0)')
    for ang in [1, 2, 3, 5]:
        for sg in (1, -1):
            pz = sum(inside(rot(C[k], 'z', sg * ang, np.array([0, 0, 0]))).sum() for k in MOVING)
            px = sum(inside(rot(C[k], 'x', sg * ang, np.array([0, 0, 5]))).sum() for k in TILT)
            print(f'  {sg * ang:+d}°  Schwenken {pz:5d}   Neigen {px:5d}')
