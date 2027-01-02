"""MoveEye Gehäuse v7 BETA – Bauteile fürs 3D-Modell, Teil a: verbaute Bauteile und geplante Zusatzteile (gehaeuse-2, 29.12.2026).

Nur zum Ansehen und für die Platzprüfung: KEIN Druckteil, ändert nichts am Gehäuse. Einfache, gut erkennbare Formen mit echten
Massen, ohne jeden kleinen Chip. Koordinaten = Unterteil (wie beta7_teile.py): x ab Stirnwand innen nach hinten, y ab linker Wand
innen, z ab Boden aussen, mm.

Schnittstelle (gleich wie beta7_komp_b.py):  teile() -> {id: dict(name, stuecke=[(Manifold, "#rrggbb"), …], bezug, art, masse, lage, notiz)}
  masse  «projekt» = aus den Quellen des Projekts (v5 / v6), selbst nicht nachgemessen · «datenblatt» = Angabe im Repository
         «angenommen» = üblich, aber nirgends belegt
  lage   «projekt» = der Sitz ist im Druckteil vorhanden · «angenommen» = kein Sitz im Gehäuse, Vorschlag

Beta-4: SSD-Karte mit zwei Lüftern über dem Pi statt Lüfter 30 × 30 mit Halter 20 und Luftkanal 21; Folientastatur an der Rückwand.

    python3 beta7_komp_a.py            # Liste mit Massen und Dreiecken
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import manifold3d as mf                                         # noqa: E402
import beta7_teile as bt                                        # noqa: E402

B, CX, CY, CZ, U, D = bt.B, bt.CX, bt.CY, bt.CZ, bt.U, bt.D

SCHWARZ, DUNKEL, GRAU, METALL, GOLD = "#1f2226", "#3a3f45", "#8a8f95", "#c4c8cc", "#d6b04a"
GRUEN, BLAU, ROT, WEISS, ORANGE = "#2f8a4a", "#2f5fb0", "#c0392b", "#f0f0ea", "#e8892a"
LILA = "#8e6bbf"                                                # Platinen der geplanten Teile: einheitlich, anders als verbaut
LILA_H = "#c9b6e4"

HINTEN = bt.LX                                                  # Innenseite Rückwand
AUSSEN = bt.LX + bt.WALL_REAR
# Sitze aus den Druckteilen
MIC = (1.0, 11.0, 12.5, 27.5, 66.0, 78.0)                       # Rahmen K1 (klebehalter6.MIC)
K2_OBEN = 50.6                                                  # Oberkante Tablar K2
K4 = (8.0, 28.0, 30.0, 48.0, 34.0)                              # Platine auf dem Bock K4
IR_YZ, PIR_YZ = (40.0, 64.0), (100.0, 70.0)                     # v6 R3_IRW, R3_PIR
BUCHSE_YZ, LED_YZ = bt.BUCHSE_YZ, bt.LED_YZ                      # Beta-4: Öffnungen sind im Unterteil
# Löcher für die Taster bohrt der Besitzer selbst, Aufteilung hier = Vorschlag (Beta-4: über der Lade-LED, neben der Haube 43)
TASTER_YZ = ((40.0, 72.0), (57.0, 72.0), (74.0, 76.0))


def _e(name, stuecke, art, masse, lage, notiz, bezug="base"):
    return dict(name=name, stuecke=stuecke, bezug=bezug, art=art, masse=masse, lage=lage, notiz=notiz)


def _pins(n, x0, y, z0, z1, rm=2.54, d=0.7):
    return U(*[B(x0 + i * rm - d / 2, x0 + i * rm + d / 2, y - d / 2, y + d / 2, z0, z1) for i in range(n)])


# ---------------------------------------------------------------- verbaut
def mikrofon():
    x0, x1, y0, y1, z0, z1 = MIC
    ym, zm = (y0 + y1) / 2, (z0 + z1) / 2
    koerper = bt.hull(*[CX(y, z, x0 + 1.0, x1, 4.0, 20) for y in (y0 + 2, y1 - 2) for z in (z0 + 2, z1 - 2)])
    gitter = CX(ym, zm, x0, x0 + 1.0, 8.0, 32)
    schaum = B(x1 + 0.4, x1 + 2.4, y0, y1, z0, z0 + 7.0)
    return _e("USB-Mikrofon (Mini)", [(koerper, SCHWARZ), (gitter, METALL), (schaum, DUNKEL)], "verbaut", "projekt", "projekt",
              "15 × 12 × 10 mm aus dem Modell v6, Typ und Masse nicht nachgemessen; sitzt im Rahmen K1, dahinter Schaumstoff 2 mm. "
              "USB-Stecker und Kabel nicht gezeichnet")


def soundkarte():
    z0, z1 = K2_OBEN, K2_OBEN + 7.0
    xm, w = 12.0 + bt.K2_NACH_HINTEN, 12.0
    y0, y1 = 80.0, 112.0                                        # Gehäuse 32, dazu USB-Stecker 12 -> 44 lang
    k = bt.hull(*[CZ(x, y, z0, z1, 4.0, 20) for x in (xm - w / 2 + 2, xm + w / 2 - 2) for y in (y0 + 2, y1 - 2)])
    buchsen = [CY(xm + dx, z0 + 3.5, y0 - 0.4, y0 + 6.0, 4.4, 24) for dx in (-3.0, 3.0)]
    k = D(k, *[CY(xm + dx, z0 + 3.5, y0 - 1, y0 + 8, 3.5, 24) for dx in (-3.0, 3.0)])
    r = [D(b, CY(xm + dx, z0 + 3.5, y0 - 1, y0 + 8, 3.5, 24)) for b, dx in zip(buchsen, (-3.0, 3.0))]
    st = D(B(xm - 6.0, xm + 6.0, y1, y1 + 12.0, z0 + 1.2, z0 + 5.7), B(xm - 5.4, xm + 5.4, y1 + 1, y1 + 13, z0 + 3.4, z0 + 5.1))
    # USB-Stecker nach links (y klein): Gehäuse deckt sich so mit dem Tablar K2 (y 84 … 116), rechts sind es nur 16 mm bis zur Wand
    def um(m):
        return m.rotate([0, 0, 180]).translate([2 * xm, 196.0, 0])
    k, r, st = um(k), [um(m) for m in r], um(st)
    return _e("USB-Soundkarte (C-Media CM108)", [(k, WEISS), (r[0], "#5fbf6a"), (r[1], "#e58aa8"), (st, METALL)], "verbaut", "projekt",
              "projekt", "44 × 12 × 7 mm mit Stecker aus dem Modell v5, nicht nachgemessen; liegt auf dem Tablar K2 (2 Kabelbinder). "
              "USB-Stecker nach links ist angenommen: rechts bleiben bis zur Wand 16 mm, das reicht nur für einen 3,5-mm-Winkelstecker")


def verstaerker():
    x0, x1, y0, y1, z0 = K4
    zt = z0 + 1.6
    pcb = B(x0, x1, y0, y1, z0, zt)
    chip = B(x0 + 7, x0 + 13, y0 + 6.0, y0 + 12.0, zt, zt + 1.6)
    elko = CZ(x0 + 4.0, y0 + 9.0, zt, zt + 4.4, 5.0, 28)
    pads = U(*[CZ(x1 - 1.6, y0 + 2.7 + i * 2.54, zt - 0.05, zt + 0.25, 1.7, 14) for i in range(6)])
    return _e("Verstärker PAM8403", [(pcb, BLAU), (chip, SCHWARZ), (elko, METALL), (pads, GOLD)], "verbaut", "projekt", "projekt",
              "Platine 20 × 18 × 1,6 mm wie die Nut im Bock K4, Höhe über alles 6 mm wie Modell v6; Bestückung angenommen. "
              "Am Rand darf nichts höher als 1,8 mm sein (Lippen der Nut)")


def pir():
    y, z = PIR_YZ
    huelse = CX(y, z, -1.0, 8.0, 10.6, 40)
    linse = bt.hull(CX(y, z, -1.0, 0.5, 12.2, 40), CX(y, z, -3.0, -2.9, 9.0, 40), CX(y, z, -4.0, -3.9, 4.0, 32))
    pcb = B(8.0, 24.0, y - 5, y + 5, z - 0.8, z + 0.8)
    sensor = CX(y, z, 6.5, 10.0, 9.2, 32)
    pins = _pins(3, 0, 0, 0, 6.0).rotate([0, 90, 0]).rotate([90, 0, 0]).translate([20.0, y - 2.54, z + 1.4])
    return _e("Bewegungsmelder PIR (AS312)", [(huelse, WEISS), (linse, WEISS), (sensor, METALL), (pcb, GRUEN), (pins, GOLD)], "verbaut",
              "datenblatt", "projekt", "Linse Ø 12,2 mm laut Materialliste, Bohrung im Gehäuse 12,4; Länge der Platine (bis x 26) aus dem "
              "Modell v6, Linse steht 4 mm vor (angenommen)")


def temperaturfuehler():
    y, z = bt.DS_Y, bt.DS_TIEF / 2 + 0.5
    x0, x1 = bt.DS_X0 + 3.0, bt.DS_X1 - 6.0
    h = U(CX(y, z, x0 + 1.0, x1, 6.0, 40), bt.hull(CX(y, z, x0 + 0.9, x0 + 1.1, 6.0, 40), CX(y, z, x0, x0 + 0.1, 4.0, 40)))
    kerbe = [D(CX(y, z, x - 0.5, x + 0.5, 6.3, 40), CX(y, z, x - 1, x + 1, 5.4, 40)) for x in (x1 - 2.0, x1 - 4.0)]
    kabel = U(CX(y, z, x1 - 0.5, x1 + 2.0, 4.0, 28), mf.Manifold.sphere(2.0, 24).translate([x1 + 2.0, y, z]),
              CZ(x1 + 2.0, y, z, bt.DS_TIEF + 9.0, 4.0, 28))
    return _e("Temperaturfühler DS18B20 (angenommen)", [(U(h, *kerbe), METALL), (kabel, SCHWARZ)], "verbaut", "angenommen", "projekt",
              "Hülse Ø 6 mm laut Teileliste; Typ unbekannt, Länge 18 mm nur so gezeichnet, wie sie mit Kabelbogen in die Bodentasche (27 mm) "
              "passt. Handelsübliche Hülsen sind oft 30 bis 50 mm lang und passen dann NICHT hinein: nachmessen. Kabelbogen vereinfacht")


def _mutter(y, z, sw, dick, d_loch):
    return D(CX(y, z, HINTEN - dick, HINTEN, sw * 1.1547, 6), CX(y, z, HINTEN - dick - 1, HINTEN + 1, d_loch, 32))


def ladebuchse():
    y, z = BUCHSE_YZ
    kern = D(CX(y, z, HINTEN - 13.0, AUSSEN + 0.5, 11.8, 40), CX(y, z, AUSSEN - 8.0, AUSSEN + 2.5, 8.0, 32))
    bund = D(CX(y, z, AUSSEN, AUSSEN + 1.5, 15.0, 48), CX(y, z, AUSSEN - 1, AUSSEN + 3, 8.0, 32))
    stift = CX(y, z, AUSSEN - 9.0, AUSSEN - 0.5, 2.1, 20)
    fahnen = U(B(HINTEN - 18.0, HINTEN - 12.5, y - 2.0, y + 2.0, z + 3.0, z + 3.6), B(HINTEN - 18.0, HINTEN - 12.5, y - 2.0, y + 2.0, z - 3.6, z - 3.0))
    return _e("Ladebuchse Hohlstecker 5,5 / 2,1", [(U(kern, bund), SCHWARZ), (_mutter(y, z, 14.7, 3.0, 11.8), METALL), (stift, METALL),
                                                    (fahnen, METALL)], "verbaut", "angenommen", "projekt",
              "Bund Ø 15, Gewinde rund 12 mm, 18 mm tief innen ANGENOMMEN (Entwurf v6): an der gekauften Buchse nachmessen. Loch Ø 12 ist ab "
              "Beta-4 im Unterteil, darüber die kleine Regenhaube 43; Gummikappe nicht gezeichnet")


def sicherung():
    x0, y0, z0 = 141.0, 8.0, bt.ZF                              # liegt am Boden hinter dem Innenhalter
    b, l, h = 13.0, 30.0, 10.0
    halter = bt.hull(B(x0 + 1, x0 + b - 1, y0, y0 + l, z0, z0 + h - 2), B(x0, x0 + b, y0 + 1, y0 + l - 1, z0 + 1, z0 + h - 3))
    deckel = bt.hull(B(x0 + 1, x0 + b - 1, y0 + 9, y0 + l - 9, z0 + h - 2.2, z0 + h), B(x0 + 2, x0 + b - 2, y0 + 8, y0 + l - 8, z0 + h - 2.2, z0 + h - 2))
    fahne = B(x0 + 4.7, x0 + 8.3, y0 + 10.5, y0 + 19.5, z0 + h - 1, z0 + h + 0.6)
    litzen = U(CY(x0 + 3.5, z0 + 4.0, y0 - 5.0, y0 + 0.5, 2.6, 20), CY(x0 + 9.5, z0 + 4.0, y0 + l - 0.5, y0 + l + 5.0, 2.6, 20))
    return _e("Sicherung 5 A mit Halter", [(halter, SCHWARZ), (deckel, DUNKEL), (fahne, "#d8a05a"), (litzen, ROT)], "verbaut", "projekt",
              "angenommen", "30 × 13 × 10 mm (Mini-Kfz, fliegend) aus v5.3 / v6; in v7 kein Halter dafür, liegt als Vorschlag am Boden hinten links. "
              "Laut Materialliste gibt es eine zweite 5-A-Sicherung in der 5,1-V-Leitung, sie ist nicht gezeichnet")


def taster_hinten():
    st = []
    koerper, kappen, muttern, fahnen = [], [], [], []
    for y, z in TASTER_YZ:
        koerper += [CX(y, z, HINTEN - 12.0, AUSSEN + 0.3, 11.8, 28), D(CX(y, z, AUSSEN, AUSSEN + 1.8, 14.0, 28), CX(y, z, AUSSEN - 1, AUSSEN + 3, 9.6, 24))]
        kappen.append(CX(y, z, AUSSEN + 0.3, AUSSEN + 3.0, 9.0, 32))
        muttern.append(_mutter(y, z, 14.0, 3.0, 11.8))
        fahnen += [B(HINTEN - 16.0, HINTEN - 11.5, y + s * 2.5 - 1.2, y + s * 2.5 + 1.2, z - 0.4, z + 0.4) for s in (-1, 1)]
    st = [(U(*koerper), SCHWARZ), (U(*kappen), GRAU), (U(*muttern), METALL), (U(*fahnen), GOLD)]
    return _e("3 Taster hinten (Ein/Aus, Schutz, Reserve)", st, "verbaut", "projekt", "angenommen",
              "Ø 12, Mutter Ø 16, 12 mm tief innen, Kappe 3 mm vor aus v5.2; Anzahl 3 laut Einkauf v7. Platz in der Bohrfläche ist ein Vorschlag, "
              "Löcher werden von Hand gebohrt")


def lade_led():
    y, z = LED_YZ
    x0 = bt.LED_BUND_X                                          # Auflage des Bundes im Halter
    led = U(CX(y, z, x0 - 0.1, x0 + 5.1, 5.0, 32), mf.Manifold.sphere(2.5, 28).translate([x0 + 5.1, y, z]))
    bund = CX(y, z, x0 - 1.0, x0, 5.8, 32)
    beine = U(*[B(x0 - 13.0, x0 - 0.9, y - 1.905 + i * 1.27 - 0.25, y - 1.905 + i * 1.27 + 0.25, z - 0.25, z + 0.25) for i in range(4)])
    return _e("RGB-Lade-LED 5 mm", [(U(led, bund), "#e9f3ff"), (beine, METALL)], "verbaut", "datenblatt", "projekt",
              "LED Ø 5 laut Einkauf, Bund Ø 5,8 laut LIESMICH, Länge 7,6 mm ab Bund üblich (angenommen). Ab Beta-4 mit Halter im Unterteil: von "
              "innen einstecken, bis der Bund aufliegt, aussen in der Fase mit klarem Silikon abdichten. Vorwiderstände nicht gezeichnet")


def mosfet():
    st = {k: [] for k in ("pcb", "fet", "klemme", "pads", "schaum")}
    x1 = HINTEN - 1.0                                           # Schaumklebeband 1 mm an der Rückwand
    for y0 in (62.0, 84.0, 106.0):
        z0 = 10.0
        st["schaum"].append(B(x1, HINTEN, y0 + 3, y0 + 17, z0 + 4, z0 + 24))
        st["pcb"].append(D(B(x1 - 1.6, x1, y0, y0 + 20, z0, z0 + 28), *[CX(y0 + a, z0 + b, x1 - 3, x1 + 1, 3.0, 12) for a, b in ((3, 14), (17, 14))]))
        st["fet"] += [B(x1 - 4.0, x1 - 1.6, y0 + a, y0 + a + 6.5, z0 + 11, z0 + 17.5) for a in (3.0 + 0.6, 10.4)]
        st["pads"] += [CX(y0 + a, z0 + b, x1 - 1.9, x1 + 0.1, 2.6, 10) for a in (3.5, 8.0, 12.0, 16.5) for b in (3.0, 25.0)]
    return _e("3 MOSFET-Module (AOD4184)", [(U(*st["pcb"]), "#b0332b"), (U(*st["fet"]), SCHWARZ), (U(*st["pads"]), GOLD), (U(*st["schaum"]), WEISS)],
              "verbaut", "projekt", "angenommen",
              "Platine 28 × 20 × 1,6 mm aus dem Modell v5, Bestückung angenommen. Drei Stück: weiss, IR und IR breit. In v7 kein Halter dafür: "
              "als Vorschlag mit Schaumklebeband an der Rückwand rechts")


def ir_modul():
    y, z = IR_YZ
    k = CX(y, z, 1.5, 14.0, 18.8, 48)
    rillen = [D(CX(y, z, x, x + 1.0, 20.0, 48), CX(y, z, x - 1, x + 2, 17.4, 48)) for x in (8.5, 10.5, 12.5)]
    k = D(k, *rillen)
    linse = bt.hull(CX(y, z, 1.0, 1.6, 17.0, 48), CX(y, z, -0.5, -0.4, 13.0, 40))
    litzen = U(CX(y - 2, z, 13.5, 20.0, 1.6, 16), CX(y + 2, z, 13.5, 20.0, 1.6, 16))
    return _e("IR-Modul 850 nm / 120° vorne", [(k, METALL), (linse, "#5a2a2a"), (litzen, ROT)], "verbaut", "projekt", "projekt",
              "Ø 18,8 × 14 mm, im Projekt als «nachmessen» vermerkt; sitzt in der Hülse der Stirnwand (Ø 19,2, Madenschraube)")


def folientastatur():
    y0, y1, z0, z1 = bt.FOLIE
    xa = AUSSEN - bt.FOLIE_TIEF
    s0, s1, s2, s3 = bt.FOLIE_SCHLITZ
    folie = B(xa, xa + 0.8, y0, y1, z0, z1)
    b = (y1 - y0) / 4
    tasten = U(*[bt.hull(*[CX(y0 + b * i + b / 2 + a, (z0 + z1) / 2 + c, xa + 0.7, xa + 1.0, 4.0, 16) for a in (-5.0, 5.0) for c in (-5.0, 5.0)])
                 for i in range(4)])
    m = (s0 + s1) / 2
    import beta7_komp_b as kb
    fahne = kb.flachkabel([((x, m - 6.7, z), (x, m + 5.3, z)) for x, z in
                           ((xa - 0.3, 27.6), (HINTEN - 1.0, 27.0), (154.0, 27.4), (147.0, 31.0), (143.0, 37.0), (141.0, 45.0), (141.0, 53.0))], 0.3)
    stecker = B(139.6, 142.4, m - 6.5, m + 6.5, 52.5, 61.0)
    return _e("Folientastatur 1 × 4 (Zusatztasten)", [(folie, "#2b2f36"), (tasten, "#d9dde2"), (fahne, ORANGE), (stecker, SCHWARZ)], "verbaut",
              "angenommen", "projekt", "70 × 20 mm, Kabel rund 75 mm mit 5-poligem Stecker (13 mm breit) grob aus einem Foto: vor dem Druck nachmessen. "
              "Klebt in der 1 mm tiefen Mulde der Rückwand, das Kabel geht direkt hinter der oberen Kante durch den Schlitz 15 × 4 mm")


# ---------------------------------------------------------------- geplant, noch nicht verbaut
def lagesensor():
    x0, y0, z0 = 140.0, 78.0, bt.ZF + 0.5
    b, l = 16.0, 21.0                                           # GY-521
    pcb = D(B(x0, x0 + b, y0, y0 + l, z0, z0 + 1.6), *[CZ(x0 + b - 2.6, y0 + a, z0 - 1, z0 + 3, 3.0, 20) for a in (2.8, l - 2.8)])
    chip = B(x0 + 7.0, x0 + 11.0, y0 + 8.5, y0 + 12.5, z0 + 1.6, z0 + 2.5)
    pads = U(*[CZ(x0 + 1.6, y0 + 1.6 + i * 2.54, z0 - 0.05, z0 + 1.7, 1.6, 14) for i in range(8)])
    return _e("Lagesensor MPU-6050 (geplant)", [(pcb, LILA), (chip, LILA_H), (pads, GOLD)], "geplant", "angenommen", "angenommen",
              "GY-521, 21 × 16 mm wie üblich (Modell v5: 17 × 16). Flach auf den Boden kleben laut Übergabe v5; Platz hinten rechts ist ein Vorschlag")


def luftdrucksensor():
    x0, z0 = 134.0, 44.0
    y1 = bt.LY - 1.0
    pcb = D(B(x0, x0 + 22, y1 - 1.6, y1, z0, z0 + 20), *[CY(x0 + a, z0 + 17.0, y1 - 3, y1 + 1, 3.0, 20) for a in (3.0, 19.0)])
    chip = B(x0 + 9.5, x0 + 12.5, y1 - 2.6, y1 - 1.6, z0 + 9, z0 + 12)
    st = B(x0 + 6.0, x0 + 16.0, y1 - 6.0, y1 - 1.6, z0 + 0.5, z0 + 5.5)
    schaum = B(x0 + 4, x0 + 18, y1, bt.LY, z0 + 4, z0 + 14)
    return _e("Luftdrucksensor BME280 (geplant)", [(pcb, LILA), (chip, METALL), (st, LILA_H), (schaum, WEISS)], "geplant", "projekt",
              "angenommen", "22 × 20 mm aus dem Modell v5, Stecker angenommen; in v7 kein Platz vorgesehen, Vorschlag rechte Wand hinten")


def relais():
    y0, z0 = 70.0, 44.0                                         # an der Rückwand, 50 breit (y), 23 hoch (z)
    x1 = HINTEN - 1.0
    pcb = D(B(x1 - 1.6, x1, y0, y0 + 50, z0, z0 + 23), *[CX(y0 + a, z0 + b, x1 - 3, x1 + 1, 3.0, 18) for a in (3, 47) for b in (3, 20)])
    r = B(x1 - 17.0, x1 - 1.6, y0 + 16, y0 + 35, z0 + 4, z0 + 19.5)
    kl = B(x1 - 11.6, x1 - 1.6, y0 + 38, y0 + 45.6, z0 + 4, z0 + 19.2)
    schr = U(*[CX(y0 + 41.8, z0 + 6.6 + i * 5.08, x1 - 11.9, x1 - 11.0, 3.6, 18) for i in range(3)])
    p = _pins(3, 0, 0, 0, 8.0).rotate([0, 90, 0]).rotate([0, 0, 180]).translate([x1 - 1.6, y0 + 3.5, z0 + 14.0])
    schaum = B(x1, HINTEN, y0 + 8, y0 + 42, z0 + 6, z0 + 18)
    return _e("Relaismodul 1-Kanal (geplant)", [(pcb, LILA), (r, LILA_H), (kl, "#6fae8a"), (schr, METALL), (p, GOLD), (schaum, WEISS)], "geplant",
              "projekt", "angenommen", "Platine 50 × 23 mm aus dem Modell v5, Höhe 17 mm und Klemme angenommen; in v7 keine Relais-Buchse und kein "
              "Halter, Vorschlag Rückwand rechts")


def usb_hub():
    x0, y0, z0 = 107.0, 8.0, 42.5
    b, l, h = 22.0, 56.0, 14.0
    k = bt.hull(*[CZ(x, y, z0, z0 + h, 5.0, 20) for x in (x0 + 2.5, x0 + b - 2.5) for y in (y0 + 2.5, y0 + l - 2.5)])
    # 4 Buchsen auf der Längsseite nach hinten
    oeff = [(y0 + 1.6 + i * 13.4, y0 + 1.6 + i * 13.4 + 13.0) for i in range(4)]
    k = D(k, *[B(x0 + b - 13.0, x0 + b + 1, a + 0.2, c - 0.2, z0 + 4.2, z0 + 9.9) for a, c in oeff])
    zungen = U(*[B(x0 + b - 13.5, x0 + b - 1.0, a + 1.2, c - 1.2, z0 + 7.0, z0 + 8.8) for a, c in oeff])
    return _e("USB-Hub 4-fach (geplant)", [(k, LILA), (zungen, LILA_H)], "geplant", "datenblatt", "angenommen",
              "Höchstmass 56 × 22 × 14 mm laut Materialliste; in v7 keine Ablage dafür, Vorschlag hinten links über dem X1206 (muss gehalten werden)")


# ---------------- SSD-Karte mit zwei Lüftern (Beta-4) ----------------
SSD_PI = bt.PI_Z + 1.6                                          # Oberseite Pi
SSD_Z = SSD_PI + 17.5                                           # Unterseite der Karte: knapp über den USB-Buchsen des Pi (16,4)
SSD_LUEFTER = ((94.0, 95.0, 25.0), (72.0, 92.0, 20.0))          # CPU-Lüfter (bläst nach unten), SSD-Lüfter (nach oben durch die Karte): Mitte x, y, Mass
SSD_L_H = 7.0


def ssd_raum():
    """Platz, der über dem Pi frei bleiben muss (Freigabe: mindestens 28 mm)"""
    return B(bt.PI_X0, bt.PI_X0 + 85, bt.PI_Y0, bt.PI_Y0 + 56, SSD_PI, SSD_PI + bt.SSD_HOCH)


def _luefter(x, y, a, z1):
    z0 = z1 - SSD_L_H
    h = a / 2
    rahmen = D(B(x - h, x + h, y - h, y + h, z0, z1), CZ(x, y, z0 - 1, z1 + 1, a - 2.0, 40))
    nabe = CZ(x, y, z0 + 0.6, z1 - 0.2, a * 0.44, 30)
    blatt = B(a * 0.2, h - 1.6, -0.5, 0.5, -2.2, 2.2).rotate([38, 0, 0])
    steg = U(B(x - h + 0.5, x + h - 0.5, y - 0.8, y + 0.8, z1 - 1.0, z1), B(x - 0.8, x + 0.8, y - h + 0.5, y + h - 0.5, z1 - 1.0, z1))
    return rahmen, U(nabe, steg, *[blatt.rotate([0, 0, i * 360.0 / 7]).translate([x, y, z0 + 3.2]) for i in range(7)])


def ssd_karte():
    x0, y0 = bt.PI_X0, bt.PI_Y0
    z0, z1 = SSD_Z, SSD_Z + 1.6
    (cx, cy, ca), (sx, sy, sa) = SSD_LUEFTER
    loecher = [CZ(x0 + 85 - xp, y0 + 56 - yp, z0 - 1, z1 + 1, 2.7, 14) for xp in (3.5, 61.5) for yp in (3.5, 52.5)]
    pcb = D(bt.hull(*[CZ(x, y, z0, z1, 6.0, 16) for x in (x0 + 3, x0 + 82) for y in (y0 + 3, y0 + 53)]), *loecher,
            CZ(sx, sy, z0 - 1, z1 + 1, sa - 2.0, 40))
    ra, fa = _luefter(cx, cy, ca, z0)
    rb, fb = _luefter(sx, sy, sa, z0)
    yk = sy - 11.0                                              # SSD 2280 (22 breit) mitten über ihrem Lüfter
    zs = z1 + 2.0
    sockel = B(118.0, 125.5, yk - 0.5, yk + 22.5, z1, z1 + 4.2)
    ssd = B(44.5, 120.0, yk, yk + 22.0, zs, zs + 0.9)
    chips = U(*[B(a, b, yk + 3, yk + 19, zs + 0.9, zs + 2.3) for a, b in ((49.0, 63.0), (66.0, 80.0), (86.0, 96.0), (100.0, 112.0))])
    halter = CZ(45.8, yk + 11.0, z1, zs + 1.6, 5.0, 20)
    usbc = D(B(43.0, 50.4, y0 + 1.0, y0 + 10.0, z1, z1 + 3.3), B(42.0, 48.0, y0 + 1.8, y0 + 9.2, z1 + 0.7, z1 + 2.6))
    bolzen = U(*[CZ(x0 + 85 - xp, y0 + 56 - yp, SSD_PI, z0, 5.0, 6) for xp in (3.5, 61.5) for yp in (3.5, 52.5)])
    import beta7_komp_b as kb
    fpc = kb.flachkabel([((x, 88.0, z), (x, 96.0, z)) for x, z in ((123.5, SSD_PI + 4.1), (124.0, 50.5), (126.5, 53.0), (129.2, 55.0), (130.2, 58.0), (130.2, 62.0),
                                                                     (129.0, 64.6), (127.0, 65.2), (124.0, z1 + 2.2))], 0.3)
    return _e("SSD-Karte M.2 2280 mit zwei Lüftern (geplant)",
              [(pcb, LILA), (U(ra, rb), "#30343a"), (U(fa, fb), DUNKEL), (U(ssd, chips), LILA_H), (U(sockel, usbc, halter), METALL), (bolzen, GOLD), (fpc, ORANGE)],
              "geplant", "angenommen", "angenommen",
              "Karte noch nicht gekauft, der Hersteller nennt keine Masse: ALLE Masse angenommen (Platine 85 × 56 wie der Pi, 17,5 mm darüber, Lüfter "
              "25 und 20 mm). Beide Lüfter sitzen unter der Karte: einer bläst auf den Prozessor, einer durch die Karte zur SSD. Frei sind über dem "
              "Pi 29 mm bis zum Dreh-Servo, sonst 47 mm bis zum Deckel. Vor dem Druck an der Karte nachmessen")


BAUTEILE = {
    "mikrofon": mikrofon, "soundkarte": soundkarte, "verstaerker": verstaerker, "pir_melder": pir, "temperaturfuehler": temperaturfuehler,
    "ladebuchse": ladebuchse, "sicherung": sicherung, "taster_hinten": taster_hinten, "lade_led": lade_led, "mosfet_module": mosfet,
    "ir_modul": ir_modul, "folientastatur": folientastatur,
    "ssd_karte": ssd_karte,
    "lagesensor": lagesensor, "luftdrucksensor": luftdrucksensor, "relais": relais, "usb_hub": usb_hub,
}


def teile():
    return {k: f() for k, f in BAUTEILE.items()}


if __name__ == "__main__":
    for k, t in teile().items():
        n = sum(m.num_tri() for m, _ in t["stuecke"])
        bb = U(*[m for m, _ in t["stuecke"]]).bounding_box()
        assert all(m.status() == mf.Error.NoError and not m.is_empty() for m, _ in t["stuecke"]), k
        print(f"{k:18s} {t['art']:8s} {t['masse']:11s} {t['lage']:11s} {n:5d}  x {bb[0]:6.1f}…{bb[3]:6.1f}  y {bb[1]:6.1f}…{bb[4]:6.1f}  z {bb[2]:5.1f}…{bb[5]:5.1f}")
