import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle
P = {1:("3V3",""),2:("5V",""),3:("GPIO 2","I2C SDA · Servo-Platine, Wärmebild, X1206"),4:("5V",""),5:("GPIO 3","I2C SCL"),6:("GND",""),
7:("GPIO 4","1-Wire Temperatur (optional)"),8:("GPIO 14","GPS TX (optional)"),9:("GND",""),10:("GPIO 15","GPS RX (optional)"),
11:("GPIO 17","Servo Pan – nur Notlösung"),12:("GPIO 18","frei"),13:("GPIO 27","Servo Tilt – nur Notlösung"),14:("GND",""),
15:("GPIO 22","Relais 1 (ab Werk aus)"),16:("GPIO 23","Wärmebild Reset"),17:("3V3",""),18:("GPIO 24","Wärmebild Daten bereit"),
19:("GPIO 10","SPI MOSI · Wärmebild"),20:("GND",""),21:("GPIO 9","SPI MISO · Wärmebild"),22:("GPIO 25","Zusatztaste 2 (Vorschlag)"),
23:("GPIO 11","SPI SCLK · Wärmebild"),24:("GPIO 8","frei"),25:("GND",""),26:("GPIO 7","Wärmebild Chip-Select"),
27:("ID_SD","nicht benutzen"),28:("ID_SC","nicht benutzen"),29:("GPIO 5","PIR-Bewegungsmelder"),30:("GND",""),
31:("GPIO 6","X1206 Stromausfall – gehört der Platine"),32:("GPIO 12","Taste «Schutz»"),33:("GPIO 13","Lade-LED"),34:("GND",""),
35:("GPIO 19","Zusatztaste 1 (Vorschlag)"),36:("GPIO 16","X1206 Laden – gehört der Platine"),37:("GPIO 26","Taste «Alarm quittieren»"),38:("GPIO 20","Zusatztaste 3 (Vorschlag)"),
39:("GND",""),40:("GPIO 21","Zusatztaste 4 (Vorschlag)")}
def col(n,t):
    if n in ("GND",): return "#333"
    if n in ("3V3",): return "#e8a317"
    if n in ("5V",): return "#d62828"
    if n.startswith("ID"): return "#999"
    if "gehört der Platine" in t: return "#7b2cbf"
    if "Zusatztaste" in t: return "#2a9d8f"
    if t=="frei": return "#bbb"
    if "I2C" in t: return "#1f77b4"
    if "SPI" in t or "Wärmebild" in t: return "#e76f51"
    if "Taste" in t or "LED" in t: return "#2d6a4f"
    return "#6c757d"
fig, ax = plt.subplots(figsize=(10, 12.5), dpi=110); ax.set_xlim(0, 100); ax.set_ylim(0, 125); ax.axis("off")
ax.text(50, 122, "MoveEye · Raspberry Pi 5 · 40-Pin-Stecker", ha="center", fontsize=16, weight="bold")
ax.text(50, 118.5, "Standardbelegung MoveEye 4.78.1 (BCM-Nummern) · Ansicht von oben, Pin 1 oben links", ha="center", fontsize=9, color="#555")
ax.add_patch(FancyBboxPatch((44, 6), 12, 106, boxstyle="round,pad=0.5", fc="#1b4332", ec="#081c15"))
for i in range(20):
    y = 108 - i * 5.2
    for side, pin in ((0, 2*i+1), (1, 2*i+2)):
        n, t = P[pin]; c = col(n, t); x = 47.5 if side == 0 else 52.5
        ax.add_patch(Circle((x, y), 1.6, fc=c, ec="white", lw=1))
        ax.text(x, y, str(pin), ha="center", va="center", fontsize=6.5, color="white", weight="bold")
        if side == 0:
            ax.text(42.5, y + 0.7, n, ha="right", va="center", fontsize=8.5, weight="bold", color=c)
            if t: ax.text(42.5, y - 1.3, t, ha="right", va="center", fontsize=6.8, color="#333")
        else:
            ax.text(57.5, y + 0.7, n, ha="left", va="center", fontsize=8.5, weight="bold", color=c)
            if t: ax.text(57.5, y - 1.3, t, ha="left", va="center", fontsize=6.8, color="#333")
leg = [("#d62828","5 V"),("#e8a317","3,3 V"),("#333","GND"),("#1f77b4","I2C"),("#e76f51","Wärmebild / SPI"),("#2d6a4f","Tasten / LED"),("#7b2cbf","X1206 (nicht belegen)"),("#2a9d8f","Zusatztasten (Vorschlag)"),("#bbb","frei"),("#6c757d","optional")]
for k,(c,l) in enumerate(leg):
    x = 4 + (k % 5) * 19; y = 2.5 if k >= 5 else 0.0
    ax.add_patch(Circle((x, y+0.8), 0.9, fc=c)); ax.text(x+1.6, y+0.8, l, va="center", fontsize=7.5)

