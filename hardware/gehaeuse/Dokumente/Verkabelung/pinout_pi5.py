import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle
import os; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"pinout_daten.py")).read().split("def col")[0])  # P
def col(n,t):
    if n=="GND": return "#333"
    if n=="3V3": return "#e8a317"
    if n=="5V": return "#d62828"
    if n.startswith("ID"): return "#999"
    if "gehört der Platine" in t: return "#7b2cbf"
    if "Zusatztaste" in t: return "#2a9d8f"
    if t=="frei": return "#bbb"
    if "I2C" in t: return "#1f77b4"
    if "SPI" in t or "Wärmebild" in t: return "#e76f51"
    if "Taste" in t or "LED" in t: return "#2d6a4f"
    return "#6c757d"
B = {1:"A B",3:"A B C",5:"A B C",7:"G",8:"G",10:"G",11:"G",13:"G",15:"G",16:"B",18:"B",19:"B",21:"B",23:"B",26:"B",
     29:"G",35:"F",22:"F",38:"F",40:"F",31:"C",36:"C",32:"D",37:"D",33:"E",2:"C",4:"C"}
CC = {"A":"#1f77b4","B":"#e76f51","C":"#7b2cbf","D":"#2d6a4f","E":"#2d6a4f","F":"#2a9d8f","G":"#6c757d","H":"#495057"}
fig, ax = plt.subplots(figsize=(10, 20), dpi=100); ax.set_xlim(0,100); ax.set_ylim(-3,200); ax.axis("off")
ax.text(50,197,"MoveEye · Raspberry Pi 5 · Anschlüsse",ha="center",fontsize=17,weight="bold")
ax.text(50,193.8,"Standardbelegung MoveEye 4.86.0 · Gehäuse 6.3.6 (BCM-Nummern) · Stecker von oben, Pin 1 oben links · Buchstabe = Bauteil unten",ha="center",fontsize=8.5,color="#555")
ax.add_patch(FancyBboxPatch((44,84),12,106,boxstyle="round,pad=0.5",fc="#1b4332",ec="#081c15"))
def badge(x,y,s,right):
    for k,ch in enumerate(s.split()):
        xx = x + (k*3.2 if right else -k*3.2)
        ax.add_patch(FancyBboxPatch((xx-1.2,y-1.1),2.4,2.2,boxstyle="round,pad=0.15",fc=CC[ch],ec="none"))
        ax.text(xx,y,ch,ha="center",va="center",fontsize=7,color="white",weight="bold")
for i in range(20):
    y = 186 - i*5.2
    for side,pin in ((0,2*i+1),(1,2*i+2)):
        n,t = P[pin]; c = col(n,t); x = 47.5 if side==0 else 52.5
        ax.add_patch(Circle((x,y),1.6,fc=c,ec="white",lw=1))
        ax.text(x,y,str(pin),ha="center",va="center",fontsize=6.5,color="white",weight="bold")
        nb = len(B.get(pin,"").split()); off = max(nb,1)*3.2-1
        if side==0:
            ax.text(41.5-off,y+0.7,n,ha="right",va="center",fontsize=8.5,weight="bold",color=c)
            if t: ax.text(41.5-off,y-1.3,t,ha="right",va="center",fontsize=6.6,color="#333")
            if pin in B: badge(42.3,y,B[pin],False)
        else:
            ax.text(58.5+off,y+0.7,n,ha="left",va="center",fontsize=8.5,weight="bold",color=c)
            if t: ax.text(58.5+off,y-1.3,t,ha="left",va="center",fontsize=6.6,color="#333")
            if pin in B: badge(57.7,y,B[pin],True)
cards = [
 ("A","Servo-Platine PCA9685 · I2C 0x41",["Pin 1 (3,3 V) · Pin 3 SDA · Pin 5 SCL · GND","V+ 5,1 V vom X1206 über Sicherung 5 A (Elko 470 µF)","K0 Servo Pan · K1 Servo Tilt (2 × MG90S)","K2 / K3 Licht weiss / IR (MOSFET, R 2 W: Wert OFFEN)","K4 IR breit · K5–7 Status-LED · K8–10 Lade-LED RGB"]),
 ("B","Wärmebild Waveshare Thermal-90",["I2C 0x40 (Lötbrücke, nie 0x41) an Pin 3 / 5 · 3,3 V + GND","SPI: Pin 19 MOSI · 21 MISO · 23 SCLK","Pin 26 Chip-Select (GPIO 7)","Pin 16 Reset (GPIO 23) · Pin 18 Daten bereit (GPIO 24)","10-pol. ab RESET: RESET READY SDA SCL SS CLK MISO MOSI GND VCC"]),
 ("C","Akku Geekworm X1206 (unter dem Pi)",["Strom 5 V + GND · I2C 0x36 Füllstand","GPIO 6 Stromausfall · GPIO 16 Laden","beide gehören der Platine – MoveEye liest nur","nichts anderes an Pin 31 / 36 anschliessen"]),
 ("D","Tasten",["Pin 32 (GPIO 12) Taste «Schutz»","Pin 37 (GPIO 26) Taste «Alarm quittieren»","andere Seite der Taste an GND"]),
 ("E","Lade-LED",["Pin 33 (GPIO 13) → 330 Ω → LED grün → GND (Pin 34)","oder RGB-LED an Servo-Platine K8–10 (Karte A)"]),
 ("F","Zusatztasten (ab MoveEye 4.79.0)",["Taste 1–4: Pin 22 / 38 / 40 / 35 (GPIO 25 / 20 / 21 / 19)","je Taste → GND (z. B. Pin 39) · frei belegbar: kurz / lang / doppelt"]),
 ("G","Optional",["Pin 29 PIR (GPIO 5) · Pin 15 Relais (GPIO 22) · Pin 7 DS18B20","Pin 8 / 10 GPS · I2C: INA219 0x44, BME280 0x76, MPU-6050 0x68","Pin 11 / 13 Servos direkt – nur Notlösung ohne PCA9685"]),
 ("H","Ohne Stecker-Pins",["Kamera Module 3 NoIR → Kamera-Anschluss (Flachband)","USB: Mikrofon · Soundkarte → PAM8403 → Lautsprecher","oder Lautsprecher über Bluetooth"]),
]
for k,(ch,title,lines) in enumerate(cards):
    colx = 2 + (k%2)*49; row = k//2; top = 79 - row*19.5
    ax.add_patch(FancyBboxPatch((colx,top-17.5),47,17.5,boxstyle="round,pad=0.4",fc="#f6f6f6",ec=CC[ch],lw=1.6))
    ax.add_patch(FancyBboxPatch((colx+1,top-4),3.6,3.2,boxstyle="round,pad=0.2",fc=CC[ch],ec="none"))
    ax.text(colx+2.8,top-2.4,ch,ha="center",va="center",fontsize=9,color="white",weight="bold")
    ax.text(colx+6,top-2.4,title,va="center",fontsize=8.6,weight="bold")
    for j,l in enumerate(lines): ax.text(colx+1.5,top-6.3-j*2.6,"· "+l,va="center",fontsize=7.2,color="#b00020" if "OFFEN" in l else "#222",weight="bold" if "OFFEN" in l else "normal")
ax.text(50,-1.2,"I2C-Bus (Pin 3 / 5): Wärmebild 0x40 · Servo-Platine 0x41 · X1206 0x36 · Solar 0x44 (optional) · Prüfen mit «i2cdetect -y 1»",ha="center",fontsize=7.6,color="#1f77b4")
plt.savefig(os.path.join(os.path.dirname(os.path.abspath(__file__)),"MoveEye_Pinout_Pi5.jpg"),dpi=100,bbox_inches="tight",pil_kwargs={"quality":90})
