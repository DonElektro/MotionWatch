import trimesh as T, numpy as np
cyl=lambda r,h,z0=0,s=64: T.creation.cylinder(radius=r,height=h,sections=s).apply_translation([0,0,z0+h/2])
# Führung: Flansch 18x18x2 liegt auf Druckbett (z=0..2) -> wird an die Wand geklebt; Röhrchen nach oben 20 (gesamt 22)
fl=T.creation.box([18,18,2]).apply_translation([0,0,1])
fl=fl.union(cyl(3.5,20,2)).union(cyl(5,2,1.9))           # Röhrchen + kleine Verstärkung am Fuss
fuehrung=fl.difference(cyl(1.6,30,-1))
# Trichter oben (am Tasterende) nicht nötig; am Flansch-Ende leicht angesenkt
fuehrung=fuehrung.difference(T.creation.cone(radius=2.4,height=2.4,sections=64).apply_translation([0,0,-0.4]))
fuehrung.export("Taster_Fuehrung.stl")
# Stopfen: Kopf Ø6x2 auf Bett, Zapfen Ø2,9x3, Lasche 10x3x1,2 mit Griff
st=cyl(3,2).union(cyl(1.45,3,2)).union(T.creation.box([10,3,1.2]).apply_translation([-7,0,0.6])).union(cyl(2,2,0).apply_translation([-12,0,0]))
st.export("Taster_Stopfen.stl")
for n,m in (("Führung",fuehrung),("Stopfen",st)): print(n,m.is_watertight,np.round(m.extents,1))
