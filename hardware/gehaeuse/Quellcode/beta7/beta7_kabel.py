"""MoveEye Gehäuse v7 BETA – Kabel am Kamerakopf, die sich mitbiegen (gehaeuse-5, Besitzer 30.12.2026).

    python3 beta7_kabel.py              # rechnet und schreibt simulator3d/inhalte/gehaeuse/kabel_v7.json (rund 2 Min.)
    python3 beta7_kabel.py --pruefen    # nur prüfen: Datei passt zum Modell, Enden, Längen, Abstände (Exit 1)

Nur gerechnet, am echten Gerät nicht gemessen. Rechnung: ein biegsamer Stab fester Länge (Punkte alle 5 mm) sucht zwischen Haken am
Drehteller und Kammklemme seine Ruhelage: kleinste Biegeenergie (ohne Eigengewicht; das Flachkabel hält den Bogen aufrecht, «ebene»), Abstand zu Gehäuse, Bügel und Kopf (Kopf über den ganzen
Neigebereich ±70°). Vorberechnet, damit Simulator und Webseite dasselbe zeigen und zur Laufzeit nur Tabellen mischen.

Rahmen wie das Modell (gehaeuse_v7_beta.glb), mm: X rechts, Y oben, Z hinten; Pan-Achse = Y durch den Ursprung, Kippachse = X in Höhe 5.
kabel_v7.json:
  lagen.<name>  winkel [Grad], n Punkte, p = je Winkel n × (x, y, z) in 0,1 mm, u = je Winkel n × Breiten-Richtung × 100
     lang    Schlaufe ohne Regenhaube (Drehung um Y, + = gegen den Uhrzeiger von oben), Rahmen base
     kurz    Schlaufe mit Regenhaube; über «grenze_grad» reicht sie nicht: gezeigt wird sie dort gedehnt, die Laufzeit färbt sie rot
     haube   Schlaufe unter der Transporthaube, nur Grundstellung
     kopf    Kopf bis Haken (Drehung um X, + = Oberkante nach hinten), Rahmen pan
  netze  je Farbe: v = (s, a, b) mit s = 0 … 10000 entlang des Kabels, a / b = Versatz in 0,01 mm (a entlang u, b entlang t × u);
     n = (na, nb) × 100; f = Dreiecke. Punkt = P(s) + a·U(s) + b·(T(s) × U(s)). stueck: schlaufe | kopf
"""
import argparse
import hashlib
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
SIMDIR = os.path.join(REPO, "simulator3d", "inhalte", "gehaeuse")
GLB, MODELL, ZIEL = (os.path.join(SIMDIR, n) for n in ("gehaeuse_v7_beta.glb", "gehaeuse_v7_beta_modell.json", "kabel_v7.json"))

L_LANG, L_KURZ, L_KOPF = 230.0, 190.0, 80.0        # mm; freigegeben 225 … 235 (lang), 190 (kurz)
GRENZE_LANG, GRENZE_KURZ = 140.0, 108.0            # Grad Schwenken
BUENDEL_R = 4.0                                    # Spiralband um alle Kabel, Ø 8
HAKEN = np.array([0.0, -46.0, 44.0])               # Kabelhaken am Drehteller (beta7_komp_b.HAKEN), Rahmen pan
KLEMME = np.array([-9.0, -45.3, 96.0])             # Kerben der Kammklemme (beta7_komp_b: x 136, y 57, z 106)
AUSGANG = np.array([-17.0, -18.3, 5.5])            # Schlitz hinten unten im Kopf, Rahmen tilt in Grundstellung
KIPP = np.array([0.0, 5.0, 0.0])
LO, HR, NG = np.array([-120.0, -60.0, -120.0]), 1.5, (161, 121, 175)      # Raster der Abstandsfelder


def ry(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def rx(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


# ------------------------------------------------------------------------------------------------ Abstandsfelder
def punkte(v, f, d=0.9):
    """Punkte auf der Oberfläche, höchstens d mm auseinander"""
    out = []
    t = v[f]
    kante = np.linalg.norm(t - np.roll(t, 1, 1), axis=2).max(1)
    k = np.maximum(1, np.ceil(kante / d)).astype(int)
    for n in np.unique(k):
        a = np.array([(i, j) for i in range(n + 1) for j in range(n + 1 - i)], float) / n
        q = t[k == n]
        out.append((q[:, None, 0] * (1 - a.sum(1))[None, :, None] + q[:, None, 1] * a[None, :, :1] + q[:, None, 2] * a[None, :, 1:]).reshape(-1, 3))
    return np.vstack(out)


def raster(p):
    g = np.zeros(NG, bool)
    i = np.round((p - LO) / HR).astype(int)
    g[tuple(i[((i >= 0) & (i < NG)).all(1)].T)] = True
    return g


class Felder:
    def __init__(self):
        from scipy import ndimage as nd
        self.nd = nd
        sys.path.insert(0, os.path.join(REPO, "werkzeuge"))
        import gehaeuse_v6_beta as g6                            # nur lesend: lies_glb
        netz = {t[0]: (np.asarray(t[1], float).reshape(-1, 3) * 1000, np.asarray(t[3]).reshape(-1, 3)) for t in g6.lies_glb(GLB)}
        M = {m["id"]: m for m in json.load(open(MODELL, encoding="utf-8"))["teile"]}
        P = lambda ids: np.vstack([punkte(*netz[i]) for i in ids])
        von = lambda gr: [i for i, m in M.items() if m["gruppe"] == gr and m.get("art") != "kabel"]
        voll = lambda p: nd.binary_fill_holes(raster(p))
        self.kopfpunkte = P(von("tilt"))
        self.f, self.g = {}, {}
        self.neu("pan", voll(P(von("pan"))))
        b = np.zeros(NG, bool)
        for t in range(-70, 71, 5):
            b |= voll((self.kopfpunkte - KIPP) @ rx(math.radians(t)).T + KIPP)
        self.neu("kopf", b)
        self.neu("base", voll(P(["tub", "lid", "half_a", "half_b", "tpu", "gasket", "feet", "schrauben_base", "servo1", "balls"])))
        self.neu("regen", raster(P(["regenhaube", "u_teil", "gummiband"])))
        self.neu("haube", raster(P(["haube", "stopfen"])))

    def neu(self, name, g):
        nd = self.nd
        d = (nd.distance_transform_edt(~g) - nd.distance_transform_edt(g)) * HR
        self.f[name], self.g[name] = d, np.gradient(d, HR)

    def kopf_bei(self, grad):
        self.neu("kopf_t", self.nd.binary_fill_holes(raster((self.kopfpunkte - KIPP) @ rx(math.radians(grad)).T + KIPP)))

    def ab(self, name, p):
        """Abstand der Mittellinie zur Oberfläche (mm, Raster 1,5) und Richtung davon weg"""
        q = ((p - LO) / HR).T
        mc = self.nd.map_coordinates
        g = np.stack([mc(c, q, order=1, mode="nearest") for c in self.g[name]], 1)
        return mc(self.f[name], q, order=1, mode="nearest"), g / np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-6)


# ------------------------------------------------------------------------------------------------ Stab
class Stab:
    """fest eingespannte Enden (je 2 Punkte); Biegung implizit, Länge über Newton, Abstände als Schub"""
    def __init__(self, F, L, enden, pan=(), fest=(), ei=200.0, gewicht=0.0, r=BUENDEL_R, boden=True, ebene=(0.0, 1)):
        self.ebene, self.po = ebene
        self.F, self.L, self.enden, self.pan, self.fest, self.gew, self.r, self.boden = F, L, enden, pan, fest, gewicht, r, boden
        self.n = int(round(L / 5)) + 1
        self.ds = L / (self.n - 1)
        K = np.zeros((self.n - 2, self.n))
        for i in range(self.n - 2):
            K[i, i:i + 3] = 1, -2, 1
        self.fr = slice(2, self.n - 2)
        A = np.eye(self.n) + ei * K.T @ K
        self.inv, self.kk = np.linalg.inv(A[self.fr, self.fr]), ei * K.T @ K
        self.x = None

    def rand(self, a):
        p0, d0, p1, d1 = self.enden(a)
        self.x[0], self.x[1], self.x[-1], self.x[-2] = p0, p0 + d0 * self.ds, p1, p1 + d1 * self.ds

    def schub(self, a):
        x, R = self.x, ry(a)
        for _ in range(2):
            for k in self.pan + self.fest:
                q = x @ R if k in self.pan else x
                d, g = self.F.ab(k, q)
                t = self.r - d
                t[:4 if k in self.pan else 2] = 0
                t[-3:] = 0
                m = t > 0
                x[m] += (t[m, None] * g[m]) @ (R.T if k in self.pan else np.eye(3))
            if self.boden:                                        # nie durch den Deckel (Oberkante -50)
                m = x[:, 1] < -50 + self.r
                m[:2] = m[-3:] = False
                x[m, 1] = -50 + self.r

    def laenge(self, k=3):
        w = np.ones(self.n)
        w[[0, 1, -2, -1]] = 0
        m = self.n - 1
        i = np.arange(m)
        for _ in range(k):
            d = np.diff(self.x, axis=0)
            le = np.linalg.norm(d, axis=1)
            u = d / le[:, None]
            J = np.zeros((m, self.n, 3))
            J[i, i], J[i, i + 1] = -u, u
            J = (J * w[None, :, None]).reshape(m, -1)
            dx = -(J.T @ np.linalg.solve(J @ J.T + 1e-3 * np.eye(m), le - self.ds)).reshape(-1, 3)
            g = np.abs(dx).max()
            self.x += dx * (3 / g if g > 3 else 1)

    def biege(self):
        """ein Schritt zur kleinsten Biegeenergie, die Längen bleiben dabei (linearisiert) erhalten – beides zusammen gelöst, sonst
        bliebe an der Spitze des Bogens ein Knick stehen"""
        d = np.diff(self.x, axis=0)
        le = np.linalg.norm(d, axis=1)
        u = d / le[:, None]
        m = self.n - 1
        i = np.arange(m)
        J = np.zeros((m, self.n, 3))
        J[i, i], J[i, i + 1] = -u, u
        J = J[:, self.fr]                                         # nur die freien Punkte
        g = (self.kk @ self.x)[self.fr] + [0, self.gew, 0]
        HJ = np.einsum("ab,mbk->mak", self.inv, J)                # H⁻¹ Jᵀ
        Hg = self.inv @ g
        S = np.einsum("mak,nak->mn", J, HJ) + 1e-6 * np.eye(m)
        lam = np.linalg.solve(S, le - self.ds - np.einsum("mak,ak->m", J, Hg))
        dx = -Hg - np.einsum("m,mak->ak", lam, HJ)
        gr = np.abs(dx).max()
        self.x[self.fr] += dx * (2.5 / gr if gr > 2.5 else 1)

    def ruhe(self, a, it=300, tol=0.003):
        self.rand(a)
        for _ in range(it):
            alt = self.x.copy()
            if self.ebene:                                        # Flachkabel: biegt sich nur über die flache Seite
                q = self.x[-1] - self.x[0]
                n = einheit([q[2], 0, -q[0]])
                k = self.ebene * max(0.0, math.cos(min(abs(a), math.pi / 2))) ** self.po
                self.x[self.fr] -= k * ((self.x[self.fr] - self.x[0]) @ n)[:, None] * n
            self.biege()
            self.schub(a)
            if np.abs(self.x - alt).max() < tol:
                break
        self.laenge(6)


def einheit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def rahmen(x, u0, u1, vorher=None):
    """Breiten-Richtung je Punkt: vom Haken (u0) mitgeführt, der Rest der Verdrehung bis zur Klemme (u1) gleichmässig verteilt.
    vorher = Restwinkel der Nachbarstellung (damit nichts um eine ganze Drehung springt)."""
    t = np.gradient(x, axis=0)
    t /= np.linalg.norm(t, axis=1)[:, None]
    u = einheit(u0 - t[0] * (u0 @ t[0]))
    U = [u]
    for i in range(1, len(x)):
        u = einheit(u - t[i] * (u @ t[i]))
        U.append(u)
    U = np.array(U)
    z = einheit(u1 - t[-1] * (u1 @ t[-1]))
    w = math.atan2(np.cross(U[-1], z) @ t[-1], U[-1] @ z)
    if vorher is not None:
        w += 2 * math.pi * round((vorher - w) / (2 * math.pi))
    s = np.linspace(0, 1, len(x)) * w
    return U * np.cos(s)[:, None] + np.cross(t, U) * np.sin(s)[:, None], w


def enden_schlaufe(a):
    R = ry(a)
    return R @ HAKEN, R @ einheit([0, 0.1, 1]), KLEMME, np.array([0, 1.0, 0])


def enden_kopf(a):
    R = rx(a)
    return R @ (AUSGANG - KIPP) + KIPP, R @ einheit([0, -0.35, 1]), HAKEN, -einheit([0, -0.5, 0.85])


def schwenken(F, L, start, grenze, fest=(), dehn=None, schritt=2.5, tab=10, **kw):
    s = Stab(F, L, enden_schlaufe, pan=("kopf", "pan"), fest=("base",) + fest, **kw)
    t = np.linspace(0, 1, s.n)[:, None]
    s.x = HAKEN * (1 - t) + KLEMME * t + np.sin(math.pi * t) * np.array(start, float)
    s.x[:, 2] -= np.sin(2 * math.pi * t[:, 0]) * 28               # bauchig: eine Haarnadel bliebe als Knick stehen
    s.ruhe(0.0, 3000)
    mitte, ds, lage = s.x.copy(), s.ds, {0: s.x.copy()}
    for sg in (1, -1):
        s.x, s.ds = mitte.copy(), ds
        for g in np.arange(schritt, grenze + 0.1, schritt):
            if dehn:                                              # zu kurz: so weit gedehnt, dass sie am Haken bleibt (Anzeige rot)
                s.ds = (L + max(0.0, g - dehn[0]) / (grenze - dehn[0]) * dehn[1]) / (s.n - 1)
            s.ruhe(math.radians(sg * g))
            if abs(g / tab - round(g / tab)) < 1e-6:
                lage[int(round(sg * g))] = s.x.copy()
    return lage


def tabelle(lage, u0, u1, dreh):
    w, U, alle = {}, {}, sorted(lage)
    for g in sorted(alle, key=abs):
        nah = min((k for k in w if k * g >= 0), key=lambda k: abs(k - g), default=None)
        U[g], w[g] = rahmen(lage[g], dreh(g) @ u0, u1, w.get(nah))
    return {"winkel": alle, "n": len(lage[alle[0]]),
            "p": [np.round(lage[g] * 10).astype(int).ravel().tolist() for g in alle],
            "u": [np.round(U[g] * 100).astype(int).ravel().tolist() for g in alle]}


# ------------------------------------------------------------------------------------------------ Netze in Kabel-Koordinaten (s, a, b)
def strang(weg, d, ecken=6):
    """Schlauch Ø d (oder (breit, dick) fürs Flachkabel): weg = [(s 0…1, a, b[, breit])] in mm; Normalen quer zum Kabel"""
    v, n, f = [], [], []
    for q in weg:
        s, a, b = q[:3]
        if isinstance(d, tuple):
            h, k = (q[3] if len(q) > 3 else d[0]) / 2, d[1] / 2
            ring = [((h, k), (0, 1)), ((-h, k), (0, 1)), ((-h, -k), (0, -1)), ((h, -k), (0, -1))]
        else:
            ring = [((d / 2 * math.cos(t), d / 2 * math.sin(t)), (math.cos(t), math.sin(t))) for t in np.arange(ecken) * 2 * math.pi / ecken]
        for (x, y), m in ring:
            v.append((s * 10000, (a + x) * 100, (b + y) * 100))
            n.append((m[0] * 100, m[1] * 100))
    e = len(ring)
    for i in range(len(weg) - 1):
        for k in range(e):
            q, r = i * e + k, i * e + (k + 1) % e
            f += [(q, r, r + e), (q, r + e, q + e)]
    return np.round(np.array(v)).astype(int), np.round(np.array(n)).astype(int), np.array(f)


def weich(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def netze():
    """Farben wie beta7_komp_b: Flachkabel weiss, Servo orange, Lampen rot / schwarz, Wärmebild (Sensor) violett, Spiralband dunkelgrau"""
    out = []

    def neu(id_, stueck, farbe, teile):
        v, n, f, o = [], [], [], 0
        for a, b, c in teile:
            v.append(a), n.append(b), f.append(c + o)
            o += len(a)
        out.append({"id": id_, "stueck": stueck, "farbe": farbe, "v": np.vstack(v).ravel().tolist(), "n": np.vstack(n).ravel().tolist(),
                    "f": np.vstack(f).ravel().tolist()})
    #        Kern (a, b) im Bündel, Versatz a an der Klemme, Ø
    ADERN = (("servo", "#e08030", (-1.9, 1.7), -8.6, 2.4), ("lampe_plus", "#c03028", (1.3, 2.2), -6.2, 1.6), ("lampe_minus", "#202020", (-0.3, 2.5), -8.0, 1.6),
             ("sensor", "#7a50a8", (0.2, -1.8), 5.0, 3.0))
    S = np.linspace(0, 1, 47)
    auf = lambda s: weich((s - 0.86) / 0.14)                      # vor der Klemme laufen die Kabel auseinander
    for id_, col, (a, b), ende, d in ADERN:
        neu("schlaufe_" + id_, "schlaufe", col, [strang([(s, a + (ende - a) * auf(s), b * (1 - auf(s))) for s in S], d)])
        neu("kopf_" + id_, "kopf", col, [strang([(s, a, b) for s in np.linspace(0, 1, 17)], d)])
    neu("schlaufe_kamera", "schlaufe", "#eeeeea", [strang([(s, 21.0 * auf(s), 0.0, 6.4 + 9.6 * auf(s)) for s in S], (6.4, 0.6))])
    neu("kopf_kamera", "kopf", "#eeeeea", [strang([(s, 0.0, 0.0, 16.0 - 9.6 * weich(s / 0.45)) for s in np.linspace(0, 1, 17)], (6.4, 0.6))])
    wendel = lambda s0, s1, laenge, je=12: [(s, 3.6 * math.cos(2 * math.pi * s * laenge / 9), 3.6 * math.sin(2 * math.pi * s * laenge / 9))
                                          for s in np.linspace(s0, s1, int((s1 - s0) * laenge / 9 * je))]
    neu("schlaufe_spiralband", "schlaufe", "#33373c", [strang(wendel(0.0, 0.86, L_LANG), 1.0, 4)])
    neu("kopf_spiralband", "kopf", "#33373c", [strang(wendel(0.5, 1.0, L_KOPF), 1.0, 4)])
    return out


# ------------------------------------------------------------------------------------------------ Bauen und prüfen
def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def flachkabel_bilanz():
    """500 mm Kamerakabel: im Gehäuse (Weg aus beta7_komp_b, Mittellinie) + Schlaufe + Kopf bis Haken + im Kopf + Stecker"""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import beta7_komp_b                                        # braucht manifold3d
    innen, im_kopf, stecker = round(beta7_komp_b.kamera_laenge(), 1), 33.0, 8.0
    return {"innen": innen, "schlaufe": L_LANG, "kopf_bis_haken": L_KOPF, "im_kopf": im_kopf, "stecker": stecker,
            "summe": innen + L_LANG + L_KOPF + im_kopf + stecker, "vorhanden": 500.0}


def baue():
    F = Felder()
    lang = schwenken(F, L_LANG, (0, 76, 0), 140, ebene=(0.1, 2))   # steht als Bogen hinter dem Kopf
    kurz = schwenken(F, L_KURZ, (0, 63, 0), 140, fest=("regen",), dehn=(105.0, 36.0), ebene=(0.2, 4))
    s = Stab(F, L_LANG, enden_schlaufe, pan=("kopf", "pan"), fest=("base", "haube"))
    t = np.linspace(0, 1, s.n)[:, None]
    s.x = HAKEN * (1 - t) + KLEMME * t + np.sin(math.pi * t) * np.array([45.0, 60.0, -25.0])      # zur Seite gelegt
    s.ruhe(0.0, 2500)
    haube = {0: s.x.copy()}
    k = Stab(F, L_KOPF, enden_kopf, pan=("pan", "kopf_t"), r=3.5)
    kopf = {}
    t = np.linspace(0, 1, k.n)[:, None]
    p0, _, p1, _ = enden_kopf(0.0)
    k.x = p0 * (1 - t) + p1 * t + np.sin(math.pi * t) * np.array([0, 0, 28.0])
    F.kopf_bei(0)
    ruhe_kopf(k, 0.0, 1500)
    kopf[0] = k.x.copy()
    for sg in (1, -1):
        k.x = kopf[0].copy()
        for g in range(5, 71, 5):
            F.kopf_bei(sg * g)
            ruhe_kopf(k, math.radians(sg * g), 400)
            if g % 10 == 0:
                kopf[sg * g] = k.x.copy()
    X = np.array([1.0, 0, 0])
    lagen = {"lang": tabelle(lang, X, X, lambda g: ry(math.radians(g))), "kurz": tabelle(kurz, X, X, lambda g: ry(math.radians(g))),
             "haube": tabelle(haube, X, X, lambda g: np.eye(3)), "kopf": tabelle(kopf, X, X, lambda g: np.eye(3))}
    lagen["lang"].update(laenge_mm=L_LANG, grenze_grad=GRENZE_LANG)
    lagen["kurz"].update(laenge_mm=L_KURZ, grenze_grad=GRENZE_KURZ)
    lagen["haube"].update(laenge_mm=L_LANG, grenze_grad=2.0)
    lagen["kopf"].update(laenge_mm=L_KOPF, grenze_grad=70.0)
    D = {"_hinweis": "Erzeugt von hardware/gehaeuse/Quellcode/beta7/beta7_kabel.py (dort steht das Format) – nicht von Hand ändern. "
                     "Nur gerechnet, am echten Gerät nicht gemessen.",
         "modell_sha256": sha(GLB), "sichtweite_m": 6.0, "rot": "#e02020", "ersetzt": ["kabel_schlaufe", "kabel_kopf_innen"],
         "lagen": lagen, "netze": netze()}
    with open(ZIEL, "w", encoding="utf-8") as fh:
        fh.write(json.dumps(D, ensure_ascii=False, separators=(",", ":")) + "\n")
    return D, F


def ruhe_kopf(k, a, it):
    """der Pan-Rahmen steht: Hindernisse Bügel und Kopf, beide ungedreht (ry(0))"""
    enden = k.enden
    k.enden = lambda _: enden(a)
    k.ruhe(0.0, it)
    k.enden = enden


def pruefe(D, F=None):
    """[(gut?, Text)]"""
    out = []
    sagt = lambda ok, t: out.append((bool(ok), t))
    sagt(D["modell_sha256"] == sha(GLB), "kabel_v7.json passt zum Modell gehaeuse_v7_beta.glb")
    for name, t in D["lagen"].items():
        P = np.array(t["p"], float).reshape(len(t["winkel"]), t["n"], 3) / 10
        U = np.array(t["u"], float).reshape(P.shape) / 100
        le = np.linalg.norm(np.diff(P, axis=1), axis=2)
        gut = [i for i, g in enumerate(t["winkel"]) if abs(g) <= t["grenze_grad"]]
        sagt(abs(le[gut].sum(1) - t["laenge_mm"]).max() < 2.5, "%s: Länge %.0f … %.0f mm (soll %.0f)" % (name, le[gut].sum(1).min(), le[gut].sum(1).max(), t["laenge_mm"]))
        sagt(le.max() < 7.5, "%s: Abstand der Punkte höchstens %.1f mm" % (name, le.max()))
        sagt(abs(np.linalg.norm(U, axis=2) - 1).max() < 0.02, "%s: Breiten-Richtungen sind Einheiten" % name)
        for i, g in enumerate(t["winkel"]):
            e = (enden_kopf if name == "kopf" else enden_schlaufe)(math.radians(g))
            if max(np.linalg.norm(P[i][0] - e[0]), np.linalg.norm(P[i][-1] - e[2])) > 0.2:
                sagt(False, "%s bei %d°: Ende sitzt nicht" % (name, g))
        ri = np.diff(P, axis=1) / le[:, :, None]
        bieg = np.arccos(np.clip(np.einsum("ijk,ijk->ij", ri[:, 1:], ri[:, :-1]), -1, 1))[gut].max()
        sagt(5 / bieg > 5, "%s: engster Bogen Radius %.0f mm" % (name, 5 / bieg))
        if len(P) > 1:                                            # kein Umspringen zwischen zwei Stellungen
            weg = np.linalg.norm(np.diff(P, axis=0), axis=2).max()
            uw = np.einsum("ijk,ijk->ij", U[1:], U[:-1]).min()
            sagt(weg < 22 or name == "kopf" and weg < 30, "%s: grösster Weg eines Punkts je Stellung %.0f mm" % (name, weg))
            sagt(uw > 0.1, "%s: Breiten-Richtung dreht je Stellung höchstens %.0f°" % (name, math.degrees(math.acos(max(-1, min(1, uw))))))
        if F and name != "kopf":
            for wo, r0 in (("pan", 4), ("kopf", 4), ("base", 3)) + ((("regen", 2),) if name == "kurz" else (("haube", 2),) if name == "haube" else ()):
                d = min((F.ab(wo, P[i] @ ry(math.radians(g)) if wo in ("pan", "kopf") else P[i])[0][r0:-4].min(), g) for i, g in enumerate(t["winkel"]) if i in gut)
                sagt(d[0] > BUENDEL_R - 3.5, "%s gegen %s: kleinster Abstand der Kabelhülle %.1f mm bei %d° (Raster ±1)" % (name, wo, d[0] - BUENDEL_R, d[1]))
    for m in D["netze"]:
        v, f = np.array(m["v"]).reshape(-1, 3), np.array(m["f"]).reshape(-1, 3)
        sagt(f.max() == len(v) - 1 and v[:, 0].min() >= 0 and v[:, 0].max() <= 10000 and len(m["n"]) * 3 == len(m["v"]) * 2, "Netz %s: %d Punkte, %d Dreiecke" % (m["id"], len(v), len(f)))
    b = flachkabel_bilanz()
    print("Flachkabel gerechnet: %.0f mm nötig (%s), %.0f mm vorhanden" % (b["summe"], ", ".join("%s %.0f" % (k, v) for k, v in b.items() if k not in ("summe", "vorhanden")), b["vorhanden"]))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pruefen", action="store_true")
    if ap.parse_args().pruefen:
        D, F = json.load(open(ZIEL, encoding="utf-8")), None
    else:
        D, F = baue()
    erg = pruefe(D, F)
    for ok, t in erg:
        print(("  ok    " if ok else "  FEHLER ") + t)
    print("%s, %d KB" % (os.path.basename(ZIEL), os.path.getsize(ZIEL) // 1024))
    return 0 if all(ok for ok, _ in erg) else 1


if __name__ == "__main__":
    sys.exit(main())
