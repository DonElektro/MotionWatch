"""MoveEye v6 – Transport-Haube (Teile 34, 35): Druckrichtung und Überhänge (früher druck6.py im Arbeitsordner).

    python3 haube6.py && python3 haube6_druck.py      # liest / schreibt in GEH_STL (Standard <tmp>/haube6_out)

Haube: Dach unten (z gespiegelt), Stopfen: Flansch auf dem Bett. Meldet Kollisionen mit dem v6-Modell (soll «keine») und die
Fläche, die mehr als 45° überhängt und nicht auf dem Bett liegt; schreibt haube_druck.stl und stopfen_druck.stl.
Ergebnis 09.12.2026: überhängend nur die Rundung am Bett (erste ~3 mm) und die Fensterkante (55 mm Brücke). Nicht gedruckt.
Dazu die Druckdateien fürs Beta-ZIP (wie Testdruck 1 verteilt: Haube bei x / y 5 mm, Stopfen 8 mm daneben):
MoveEye_v6-Test_34_Haube.stl, MoveEye_v6-Test_35_Stopfen.stl, MoveEye_v6-Test_Platte_H_Haube_PETG.3mf.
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
    # Platte H (X2D, 256 × 256): Haube links vorne, Stopfen daneben
    h = trimesh.load(os.path.join(OUT, 'haube_druck.stl'))
    st = trimesh.load(os.path.join(OUT, 'stopfen_druck.stl'))
    h.apply_translation([5 - h.bounds[0][0], 5 - h.bounds[0][1], 0])
    st.apply_translation([h.bounds[1][0] + 8 - st.bounds[0][0], 5 - st.bounds[0][1], 0])
    assert max(h.bounds[1][:2].max(), st.bounds[1][:2].max()) < 251, "Platte H: passt nicht auf 256 × 256"
    h.export(os.path.join(OUT, 'MoveEye_v6-Test_34_Haube.stl'))
    st.export(os.path.join(OUT, 'MoveEye_v6-Test_35_Stopfen.stl'))
    sc = trimesh.Scene()
    sc.add_geometry(h, node_name='Haube', geom_name='haube_druck.stl')
    sc.add_geometry(st, node_name='Stopfen', geom_name='stopfen_druck.stl')
    sc.export(os.path.join(OUT, 'MoveEye_v6-Test_Platte_H_Haube_PETG.3mf'))
    print('Platte H: Haube %s, Stopfen %s mm' % (np.round(h.bounds, 1).tolist(), np.round(st.bounds, 1).tolist()))
