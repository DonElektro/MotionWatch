"""MoveEye v6 – Transport-Haube (Teile 34, 35): Druckrichtung und Überhänge (früher druck6.py im Arbeitsordner).

    python3 haube6.py && python3 haube6_druck.py      # liest / schreibt in GEH_STL (Standard <tmp>/haube6_out)

Haube: Dach unten (z gespiegelt), Stopfen: Flansch auf dem Bett. Meldet Kollisionen mit dem v6-Modell (soll «keine») und die
Fläche, die mehr als 45° überhängt und nicht auf dem Bett liegt; schreibt haube_druck.stl und stopfen_druck.stl.
Ergebnis 09.12.2026: überhängend nur die Rundung am Bett (erste ~3 mm) und die Fensterkante (55 mm Brücke). Nicht gedruckt.
"""
import os
import sys
import numpy as np
import trimesh

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from haube6 import M, MOVING, OUT     # noqa: E402

if __name__ == "__main__":
    hm = trimesh.load(os.path.join(OUT, 'haube.stl'))
    bad = []
    for k in MOVING + ['tub', 'lid', 'half_a', 'half_b', 'tpu', 'gasket']:
        g = M(k)
        P = np.vstack([g.vertices, trimesh.sample.sample_surface(g, 1500, seed=3)[0]])
        lo, hi = hm.bounds
        m = np.all((P > lo) & (P < hi), axis=1)
        c = hm.contains(P[m]).sum() if m.any() else 0
        if c:
            bad.append((k, int(c)))
    print('Kollisionen:', bad or 'keine')
    for name in ['haube', 'stopfen']:
        m = trimesh.load(os.path.join(OUT, f'{name}.stl'))
        if name == 'haube':
            m.apply_transform(np.diag([1, -1, -1, 1]))                                             # Dach unten
        else:
            m.apply_transform(trimesh.transformations.rotation_matrix(np.radians(-90), [1, 0, 0]))  # Flansch auf dem Bett
        m.apply_translation([0, 0, -m.bounds[0][2]])
        n = m.face_normals
        a = m.area_faces
        zc = m.triangles_center[:, 2]
        down = (n[:, 2] < -np.cos(np.radians(45))) & (zc > 0.6)   # mehr als 45° überhängend, nicht auf dem Bett
        print(name, 'Grösse', np.round(m.extents, 1), 'Fläche >45° überhängend: %.0f mm² (von %.0f)' % (a[down].sum(), a.sum()))
        m.export(os.path.join(OUT, f'{name}_druck.stl'))
