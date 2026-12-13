import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon
fig,(a,b)=plt.subplots(1,2,figsize=(11,5.2),gridspec_kw={'width_ratios':[2.3,1]})
# Seitenschnitt (mm), x: aussen links -> innen rechts
W=3.0  # Wand
a.add_patch(Rectangle((-W,-2),W,40,color="#555")); a.text(-W-0.5,8,"Wand",ha="right",fontsize=8)
a.add_patch(Rectangle((-W-0.01,26.5),W+0.02,3,color="white"))  # Bohrung 3
# Trichter aussen (Stopfen sitzt drin) – Ansenkung
a.add_patch(Polygon([(-W,24.5),(-W+1.2,26.5),(-W+1.2,29.5),(-W,31.5)],color="white"))
# Flansch innen
a.add_patch(Rectangle((0,20),2,18,color="#2b8cbe")); a.add_patch(Rectangle((-0.01,26.4),2.02,3.2,color="white"))
# Röhrchen
L=22
a.add_patch(Rectangle((2,24.5),L-2,1.99,color="#2b8cbe"));a.add_patch(Rectangle((2,29.51),L-2,1.99,color="#2b8cbe"))
# Taster + Platine
a.add_patch(Rectangle((24,26.2),1.8,3.6,color="k")); a.add_patch(Rectangle((25.8,25),4,6,color="#333"))
a.add_patch(Rectangle((25.8,23.4),20,1.6,color="#1a1a1a")); a.text(36,21.5,"X1206",fontsize=8,ha="center")
a.text(27.8,32.2,"Taster\nPSW",fontsize=8,ha="center")
# Zahnstocher
a.plot([-14,22.5],[28,28],color="#d9a441",lw=4,solid_capstyle="round"); a.text(-13,29.3,"Zahnstocher",fontsize=8)
# Boden + Moosgummi
a.add_patch(Rectangle((-W,-2),50,2,color="#555")); a.add_patch(Rectangle((8,0),38,3,color="#9ad0a0")); a.text(27,1,"Moosgummi",fontsize=7,ha="center")
def mass(x1,x2,y,t):
    a.annotate("",(x1,y),(x2,y),arrowprops=dict(arrowstyle="<->",lw=.8)); a.text((x1+x2)/2,y+.6,t,ha="center",fontsize=8)
mass(0,24,12,"ca. 24 (nachmessen)"); mass(0,22,16,"Röhrchen 22")
a.annotate("",(44,0),(44,28),arrowprops=dict(arrowstyle="<->",lw=.8)); a.text(44.5,14,"Höhe\nnach Montage\nmessen",fontsize=7)
a.annotate("Bohrung Ø 3,\naussen leicht angesenkt",(-W,30),(-17,36),fontsize=8,arrowprops=dict(arrowstyle="->",lw=.7))
a.annotate("Klebeflansch 18×18×2\n(von innen auf Loch kleben)",(1,21),(3,6),fontsize=8,arrowprops=dict(arrowstyle="->",lw=.7))
a.annotate("Röhrchen innen Ø 3,2\naussen Ø 7",(12,31.5),(8,40),fontsize=8,arrowprops=dict(arrowstyle="->",lw=.7))
a.annotate("2 mm Luft",(23,27),(14,19),fontsize=8,arrowprops=dict(arrowstyle="->",lw=.7))
a.set_xlim(-18,52);a.set_ylim(-3,43);a.set_aspect("equal");a.axis("off");a.set_title("Schnitt von der Seite (mm)",fontsize=11)
# Stopfen (liegend, Schnitt)
b.add_patch(Rectangle((0,5),2,6,color="#e6550d"))      # Kopf Ø6
b.add_patch(Rectangle((2,6.5),3,3,color="#e6550d"))     # Zapfen Ø3
b.add_patch(Rectangle((-8,7.3),8,1.4,color="#e6550d")); b.add_patch(Rectangle((-11,6),3,4,color="#e6550d"))
b.text(1,12,"Kopf Ø 6",ha="center",fontsize=8); b.text(6,10.2,"Zapfen Ø 3\n3 lang",fontsize=8)
b.text(-6,4.2,"Lasche",ha="center",fontsize=8)
b.add_patch(Rectangle((18,4),10,8,fill=False,lw=1)); b.add_patch(Rectangle((21.5,6.5),3,3,color="k"))
b.text(23,0.6,"Bohrschablone 10×8\nLoch Ø 3",ha="center",fontsize=8)
b.set_xlim(-12,30);b.set_ylim(-1.5,16);b.set_aspect("equal");b.axis("off");b.set_title("Stopfen (TPU/PETG) · Schablone",fontsize=11)
fig.suptitle("MoveEye · Führung für Taster PSW (Geekworm X1206) – Skizze, Masse vorläufig",fontsize=12)
plt.tight_layout(); plt.savefig("Taster_Fuehrung_Skizze.jpg",dpi=150,pil_kwargs={"quality":90})
