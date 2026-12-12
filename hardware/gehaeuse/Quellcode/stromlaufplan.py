import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
fig, ax = plt.subplots(figsize=(10, 15), dpi=100); ax.set_xlim(0,100); ax.set_ylim(-4,150); ax.axis("off")
R12="#e07a00"; R5="#d62828"; R33="#e8a317"; SIG="#1f77b4"; AUD="#6a4c93"; GND="#333"
def box(x,y,w,h,title,sub="",c="#444",fc="#f6f6f6"):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle="round,pad=0.3",fc=fc,ec=c,lw=1.6))
    ax.text(x+w/2,y+h-1.8,title,ha="center",va="center",fontsize=8.3,weight="bold")
    for i,l in enumerate(sub.split("\n") if sub else []): ax.text(x+w/2,y+h-4.4-i*2.2,l,ha="center",va="center",fontsize=6.6,color="#333")
def wire(pts,c,lw=2.2,lab=None,lp=None,ls="-"):
    xs,ys=zip(*pts); ax.plot(xs,ys,color=c,lw=lw,ls=ls,solid_capstyle="round")
    if lab: 
        x,y=lp; ax.text(x,y,lab,fontsize=6.5,color=c,ha="center",va="center",bbox=dict(fc="white",ec="none",pad=0.5))
def dot(x,y,c): ax.plot([x],[y],"o",color=c,ms=4.5)
ax.text(50,147.5,"MoveEye · Stromlaufplan (Übersicht)",ha="center",fontsize=16,weight="bold")
ax.text(50,144.3,"Gehäuse 6.3.2 mit Akku Geekworm X1206 · Werte aus den Bau-Infos · alle GND miteinander verbunden",ha="center",fontsize=8.3,color="#555")
# Einspeisung
box(2,124,20,13,"Ladebuchse","DC 5,5 × 2,1\n9–18 V (12 V empfohlen)\nmind. 3 A",R12)
box(30,126,14,9,"F1","Sicherung 5 A",R12)
box(52,118,26,19,"Geekworm X1206 V2.0","4 × 21700 parallel\nAkku-Chip MAX17043 · I2C 0x36\nGPIO 6 Strom da · GPIO 16 Laden\nUSB-C bleibt frei",R5,"#fff4f4")
box(84,126,14,9,"S1 PSW","Taster Ein/Aus",GND)
wire([(22,130.5),(30,130.5)],R12,lab="+12 V",lp=(26,132.5)); wire([(44,130.5),(52,130.5)],R12)
wire([(78,130.5),(84,130.5)],GND,1.4)
# Pi
box(52,92,26,18,"Raspberry Pi 5","5,1 V / 6 A über Federstifte\nvom X1206 (unter dem Pi)\nLüfter am FAN-Anschluss",SIG,"#f0f6fc")
wire([(65,118),(65,110)],R5,3,lab="5,1 V Pogo",lp=(65,114))
# XH Ausgang -> F2 -> 5V Schiene
box(84,104,14,9,"F2","Sicherung 5 A",R5)
wire([(78,122),(91,122),(91,113)],R5,lab="XH 5,1 V",lp=(86,123.8))
wire([(91,104),(91,86),(4,86)],R5,3); ax.text(48,87.6,"5-V-Schiene Peripherie (nach F2)",fontsize=7.5,color=R5,ha="center",weight="bold")
# Verbraucher an 5V
box(2,62,24,16,"PCA9685 · 0x41","V+ 5 V · Elko 470 µF\nVCC 3,3 V vom Pi\nI2C an Pin 3 / 5",SIG)
box(30,62,22,16,"MOSFET-Module","K2 → Lampe weiss\nK3 → Lampe IR 850 nm\nK4 → IR breit (opt.)",R5)
box(56,62,20,16,"PAM8403","Verstärker 5 V\nEingang L / GND\nvon USB-Soundkarte",AUD)
box(80,62,18,16,"Relais (opt.)","VCC 5 V · GND\nIN = GPIO 22\n(Pin 15)",GND)
for x in (14,41,66,89): dot(x,86,R5); wire([(x,86),(x,78)],R5)
# Lasten
box(2,40,11,12,"M1","Servo Pan\nMG90S · K0",SIG); box(15,40,11,12,"M2","Servo Tilt\nMG90S · K1",SIG)
wire([(7.5,62),(7.5,52)],SIG,1.4); wire([(20.5,62),(20.5,52)],SIG,1.4)
box(30,40,10,12,"L1","weiss · R 2 W\nWert OFFEN",R5); box(42,40,10,12,"L2","IR 850 · R 2 W\nWert OFFEN",R5)
wire([(35,62),(35,52)],R5,1.4); wire([(47,62),(47,52)],R5,1.4)
wire([(26,66),(30,66)],SIG,1.4); ax.text(28,64.3,"K2–4",fontsize=6,color=SIG,ha="center")
box(56,40,20,12,"Lautsprecher","4 Ω · an L+ / L−",AUD); wire([(66,62),(66,52)],AUD,1.6)
box(80,40,18,12,"Last","nach Wunsch\n(z. B. Lampe)",GND); wire([(89,62),(89,52)],GND,1.4)
# 3,3 V + Signale vom Pi
wire([(52,98),(27.2,98),(27.2,24),(2,24)],R33,2.2); wire([(27.2,24),(40,24)],R33,2.2); ax.text(14,25.8,"3,3 V vom Pi (Pin 1 / 17)",fontsize=7.3,color=R33,ha="center",weight="bold")
wire([(52,102),(28.8,102),(28.8,74),(26,74)],SIG,1.4,ls="--"); ax.text(29.6,95,"I2C",fontsize=6.5,color=SIG,rotation=90)
boxes=[(2,"Wärmebild","I2C 0x40 · SPI0\nGPIO 7 / 23 / 24\nKabel 10-pol. OFFEN"),(17,"PIR AS312","Ausgang\nGPIO 5 (Pin 29)"),(32,"DS18B20","Daten GPIO 4\n4,7 kΩ nach 3,3 V")]
for x,t,s in boxes:
    box(x,8,13,13,t,s,"#d62828" if "OFFEN" in s else R33); wire([(x+6.5,24),(x+6.5,21)],R33,1.4); dot(x+6.5,24,R33)
box(50,8,15,13,"S2 / S3 Tasten","«Schutz» GPIO 12\n«Quittieren» GPIO 26\nje gegen GND",GND)
box(67,8,15,13,"D1 Lade-LED","GPIO 13 → 330 Ω\n→ LED grün → GND\n(oder RGB K8–10)",GND)
box(84,8,14,13,"USB","Mikrofon\nSoundkarte\n(über Hub)",AUD)
wire([(53.5,92),(53.5,30),(57.5,30),(57.5,21)],SIG,1.3); wire([(54.8,92),(54.8,27),(74.5,27),(74.5,21)],SIG,1.3)
wire([(78,96),(78.2,96),(78.2,32),(91,32),(91,21)],AUD,1.4); dot(78.2,68,AUD); wire([(78.2,68),(76,68)],AUD,1.4); ax.text(78.2,34,"USB",fontsize=6,color=AUD,ha="center")
ax.text(50,3.5,"Legende:  orange = 12 V Ladestrom · rot = 5 V · gelb = 3,3 V · blau = Signale / I2C · lila = Ton/USB · schwarz = Schalten / GND",ha="center",fontsize=7.2,color="#444")
ax.text(50,-2,"OFFEN (noch zu klären): Wert der Lampen-Vorwiderstände (je nach LED) · Belegung des 10-poligen Wärmebild-Kabels (nur Waveshare-Wiki, nicht am Modul geprüft)",ha="center",fontsize=7.2,color="#b00020",weight="bold")
ax.text(50,0.8,"Jeden 5-V-Ausgang zuerst ohne Last messen (5,0–5,2 V). Nie unter Strom verkabeln. GPIO 6 / 16 gehören dem X1206.",ha="center",fontsize=7.2,color=R5)
import os; plt.savefig(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","Bilder","MoveEye_Stromlaufplan.jpg"),dpi=100,bbox_inches="tight",pil_kwargs={"quality":90})
