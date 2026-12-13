import trimesh as T, numpy as np
from shapely.geometry import Point, box as sbox
from shapely.ops import unary_union
L, W, HUB = 35.0, 6.4, 7.8          # Horn wie im Drehteller (pantilt: HORN_ARM_L/W/HUB_D)
def horn(off):                       # Umriss Doppel-Arm (gerundete Enden) + Nabe, off = Toleranz (+ grösser)
    w = W + 2*off; l = L + 2*off
    bar = sbox(-l/2 + w/2, -w/2, l/2 - w/2, w/2).union(Point(-l/2 + w/2, 0).buffer(w/2, 64)).union(Point(l/2 - w/2, 0).buffer(w/2, 64))
    return bar.union(Point(0, 0).buffer(HUB/2 + off, 64))
ex = lambda p, z0, h: T.creation.extrude_polygon(p, h).apply_translation([0, 0, z0])
GAP, HORN_T, KEY = 2.5, 2.0, 2.0
base_h = HORN_T + GAP - 0.2
base = ex(horn(0).buffer(3.0, 64), 0, base_h)              # Platte 3 mm breiter als das Horn
key = ex(horn(-0.25), base_h, KEY)                           # Zapfen in die Tasche des Drehtellers
pocket = ex(horn(+0.25), -1, HORN_T + 0.2 + 1)              # Tasche fürs Horn (von unten)
hole = T.creation.cylinder(radius=1.4, height=30, sections=48)   # Hornschraube (länger, siehe Text)
a = base.union(key).difference(pocket).difference(hole)

# Druckausrichtung: Platte unten (Tasche als kurze Brücke), Zapfen oben
a.export("Drehservo_Adapter_2_5mm.stl"); print(a.is_watertight, a.extents.round(2))
