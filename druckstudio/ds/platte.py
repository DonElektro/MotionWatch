"""Teile auf die Druckplatte verteilen (2D-Packung nach Grundfläche, nur Standardbibliothek).

Verfahren «MaxRects» (Jukka Jylänki, «A Thousand Ways to Pack the Bin», 2010) mit der Regel «Best Short Side Fit»:
für jedes Teil (grösste zuerst) wird unter allen freien Rechtecken der Platz gewählt, bei dem die kürzere Restseite am
kleinsten ist; 90° Drehung um die Hochachse ist erlaubt (die Druckausrichtung bleibt, das Teil liegt nur quer).
Passt ein Teil auf keine angefangene Platte, kommt eine neue Platte dazu; passt es nicht einmal auf eine leere
Platte (zu breit / zu hoch), steht es unter «zu_gross».
Rand: so viel bleibt zum Plattenrand frei; Abstand: so viel liegt mindestens zwischen zwei Teilen.
"""


def _schneidet(a, b):
    return a[0] < b[0] + b[2] and b[0] < a[0] + a[2] and a[1] < b[1] + b[3] and b[1] < a[1] + a[3]


def _enthalten(a, b):
    """a liegt ganz in b"""
    return a[0] >= b[0] and a[1] >= b[1] and a[0] + a[2] <= b[0] + b[2] and a[1] + a[3] <= b[1] + b[3]


class Fach:
    """eine Platte: freie Rechtecke (x, y, b, t) in Platten-Koordinaten"""

    def __init__(self, breite, tiefe, sperren=()):
        self.frei = [(0.0, 0.0, breite, tiefe)]
        self.teile = []
        for s in sperren:
            self._belegen(s)

    def finden(self, b, t, drehen=True):
        """-> (x, y, gedreht, wertung) oder None"""
        best = None
        for fx, fy, fb, ft in self.frei:
            for gedreht, (w, h) in ((False, (b, t)), (True, (t, b))):
                if gedreht and (not drehen or b == t):
                    continue
                if w <= fb + 1e-9 and h <= ft + 1e-9:
                    wert = (min(fb - w, ft - h), max(fb - w, ft - h))
                    if best is None or wert < best[3]:
                        best = (fx, fy, gedreht, wert)
        return best

    def _belegen(self, r):
        neu = []
        for f in self.frei:
            if not _schneidet(r, f):
                neu.append(f)
                continue
            fx, fy, fb, ft = f
            if r[0] > fx:
                neu.append((fx, fy, r[0] - fx, ft))
            if r[0] + r[2] < fx + fb:
                neu.append((r[0] + r[2], fy, fx + fb - r[0] - r[2], ft))
            if r[1] > fy:
                neu.append((fx, fy, fb, r[1] - fy))
            if r[1] + r[3] < fy + ft:
                neu.append((fx, r[1] + r[3], fb, fy + ft - r[1] - r[3]))
        neu = [f for f in neu if f[2] > 1e-6 and f[3] > 1e-6]
        self.frei = [f for i, f in enumerate(neu)
                     if not any(j != i and _enthalten(f, g) and (f != g or j < i) for j, g in enumerate(neu))]

    def setzen(self, x, y, w, h):
        self._belegen((x, y, w, h))


def verteilen(stuecke, bereich, rand=5.0, abstand=5.0, sperren=(), drehen=True, max_platten=20, hoehe_max=None):
    """stuecke: [{"id", "name", "b" (x, mm), "t" (y, mm), "h" (Höhe, mm)}] - je Exemplar ein Eintrag.
    bereich: (x0, y0, x1, y1) des Druckbereichs in Drucker-Koordinaten; sperren: Rechtecke (x0, y0, x1, y1), die frei
    bleiben müssen. -> {"platten": [[{id, name, x, y (Mitte), b, t (wie gelegt), gedreht}]], "zu_gross": [...], "bereich": ...}"""
    x0, y0, x1, y1 = bereich
    breite = (x1 - x0) - 2 * rand + abstand                 # jedes Teil wird um «abstand» grösser gerechnet
    tiefe = (y1 - y0) - 2 * rand + abstand
    sp = []
    for s in sperren:                                       # Sperrflächen in Fach-Koordinaten, mit Abstand
        sp.append((s[0] - x0 - rand - abstand / 2, s[1] - y0 - rand - abstand / 2,
                   s[2] - s[0] + abstand, s[3] - s[1] + abstand))
    reihe = sorted(stuecke, key=lambda s: (-max(s["b"], s["t"]), -(s["b"] * s["t"]), str(s.get("name")), str(s["id"])))
    faecher, zu_gross = [], []
    for s in reihe:
        w, h = s["b"] + abstand, s["t"] + abstand
        if breite <= 0 or tiefe <= 0 or (hoehe_max and s.get("h", 0) > hoehe_max + 1e-6) or \
                Fach(breite, tiefe, sp).finden(w, h, drehen) is None:
            zu_gross.append({"id": s["id"], "name": s.get("name", ""), "b": s["b"], "t": s["t"], "h": s.get("h", 0)})
            continue
        for f in faecher:
            pos = f.finden(w, h, drehen)
            if pos:
                break
        else:
            if len(faecher) >= max_platten:
                zu_gross.append({"id": s["id"], "name": s.get("name", ""), "b": s["b"], "t": s["t"], "h": s.get("h", 0),
                                 "grund": "zu viele Platten"})
                continue
            f = Fach(breite, tiefe, sp)
            faecher.append(f)
            pos = f.finden(w, h, drehen)
        fx, fy, gedreht, _w = pos
        gw, gh = (h, w) if gedreht else (w, h)
        f.setzen(fx, fy, gw, gh)
        b, t = (s["t"], s["b"]) if gedreht else (s["b"], s["t"])
        f.teile.append({"id": s["id"], "name": s.get("name", ""), "gedreht": gedreht, "b": b, "t": t,
                        "x": round(x0 + rand + fx + b / 2, 3), "y": round(y0 + rand + fy + t / 2, 3)})
    return {"platten": [f.teile for f in faecher], "zu_gross": zu_gross, "bereich": [x0, y0, x1, y1],
            "rand": rand, "abstand": abstand, "sperren": [list(s) for s in sperren]}


def pruefen(ergebnis):
    """Selbstkontrolle: jedes Teil im Bereich (mit Rand), keine Überlappung (mit Abstand), keine Sperrfläche -> Fehlerliste"""
    x0, y0, x1, y1 = ergebnis["bereich"]
    r, a = ergebnis["rand"], ergebnis["abstand"]
    fehler = []
    for n, pl in enumerate(ergebnis["platten"], 1):
        rects = [(t["x"] - t["b"] / 2, t["y"] - t["t"] / 2, t["b"], t["t"], t["name"]) for t in pl]
        for q in rects:
            if q[0] < x0 + r - 1e-3 or q[1] < y0 + r - 1e-3 or q[0] + q[2] > x1 - r + 1e-3 or q[1] + q[3] > y1 - r + 1e-3:
                fehler.append("Platte %d: %s ragt über den Rand" % (n, q[4]))
            for s in ergebnis["sperren"]:
                if _schneidet(q[:4], (s[0], s[1], s[2] - s[0], s[3] - s[1])):
                    fehler.append("Platte %d: %s liegt in einer Sperrfläche" % (n, q[4]))
        for i in range(len(rects)):
            for j in range(i + 1, len(rects)):
                p, q = rects[i], rects[j]
                if _schneidet((p[0] - a / 2 + 1e-3, p[1] - a / 2 + 1e-3, p[2] + a - 2e-3, p[3] + a - 2e-3),
                              (q[0] - a / 2, q[1] - a / 2, q[2] + a, q[3] + a)):
                    fehler.append("Platte %d: %s und %s zu nah" % (n, p[4], q[4]))
    return fehler
