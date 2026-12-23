#!/usr/bin/env python3
"""Haare der Spielfigur aus Strähnen (Teil von koepfe_paket.py): Wurzeln auf der Kopfhaut, gekämmt entlang der Kopfform, unten
frei fallend (an Hals, Schultern und Jacke vorbei), als schmale Bänder mit einem gerechneten Strähnen-Bild. Unter einer
Kopfbedeckung wird das Haar flach gedrückt, was ganz darunter liegt fällt weg."""
import math

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from scipy.spatial import cKDTree


def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def norm(v):
    return v / np.maximum(1e-9, np.linalg.norm(v, axis=-1, keepdims=True))


def bild(n=1024):
    """4 Spalten Strähnen (dicht, dicht, mittel, einzelne Haare): RGB = Helligkeit, Alpha = Haar"""
    z = 2
    w = n * z // 4
    rng = np.random.default_rng(12)
    A = np.zeros((n, n), np.float32)
    B = np.full((n, n), .5, np.float32)
    for c, (cnt, dick) in enumerate(((96, 3.0), (84, 3.2), (50, 2.8), (15, 2.4))):
        a = Image.new("L", (w, n * z), 0)
        b = Image.new("L", (w, n * z), 128)
        da, db = ImageDraw.Draw(a), ImageDraw.Draw(b)
        for i in range(cnt):
            x0 = rng.uniform(.09, .91)
            ende = rng.uniform(.70, 1.0) if rng.random() < .55 else rng.uniform(.38, .75)
            zug = rng.uniform(.10, .42)
            ph, am, fr = rng.uniform(0, 6.3), rng.uniform(.004, .022), rng.uniform(.7, 2.2)
            v = np.linspace(rng.uniform(0, .07), ende, 60)              # Wurzeln nicht auf einer Linie
            x = x0 + (.5 + (x0 - .5) * .45 - x0) * zug * v ** 1.5 * 1.6 + am * np.sin(v * fr * 6.28 + ph) * (v * 2).clip(0, 1)
            h = int(np.clip(rng.normal(140 + 60 * i / cnt, 34), 30, 255))
            px = np.stack([x.clip(.02, .98) * w, v * n * z], 1)
            for j in range(59):
                d = max(1, int(round(dick * z / 2 * (1 - (v[j] / ende) ** 3 * .75))))
                da.line([tuple(px[j]), tuple(px[j + 1])], fill=255, width=d)
                db.line([tuple(px[j]), tuple(px[j + 1])], fill=h, width=d + 1)
        q = n // 4
        A[:, c * q:(c + 1) * q] = np.array(a.resize((q, n), Image.BOX), np.float32) / 255
        B[:, c * q:(c + 1) * q] = np.array(b.resize((q, n), Image.BOX), np.float32) / 255
    A[:10] *= np.linspace(0, 1, 10)[:, None]
    im = np.dstack([B, B, B, A])
    return Image.fromarray((im * 255).astype(np.uint8), "RGBA")


ARTEN = ["kurz", "kurz2", "lang", "dutt", "zopf", "kranz"]


class Flaeche:
    """Kopfhaut / Hals / Jacke: nächster Punkt, Normale, Abstand"""

    def __init__(self, K):
        c = K.c
        V, N = c["V"], c["N"]
        o = np.nonzero(c["member"]["Jacke"])[0]
        o = o[V[o, 1] > K.eye["l"][1] - .55]
        self.P = np.vstack([K.P, V[o] + N[o] * .024])
        self.N = np.vstack([K.N, N[o]])
        self.nk = len(K.P)
        self.t = cKDTree(self.P)

    def __call__(self, p):
        d, i = self.t.query(p, 5)
        w = 1 / (d + 2e-3) ** 2
        w /= w.sum(1)[:, None]
        n = norm((self.N[i] * w[..., None]).sum(1))
        q = (self.P[i] * w[..., None]).sum(1)
        return n, ((p - q) * n).sum(1), i[:, 0] < self.nk


def wurzeln(K, abst, seed, wo):
    """gleichmässig verteilte Punkte auf der Kopfhaut"""
    P, T = K.P, K.T
    rng = np.random.default_rng(seed)
    a, b, c = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]
    ok = K.ansatz((a + b + c) / 3) > -.002
    T = T[ok]
    a, b, c = a[ok], b[ok], c[ok]
    fl = np.linalg.norm(np.cross(b - a, c - a), axis=1)
    i = rng.choice(len(T), 14000, p=fl / fl.sum())
    u, v = rng.random((2, 14000))
    m = u + v > 1
    u[m], v[m] = 1 - u[m], 1 - v[m]
    p = a[i] + (b - a)[i] * u[:, None] + (c - a)[i] * v[:, None]
    n = norm(K.N[T[i, 0]] + K.N[T[i, 1]] + K.N[T[i, 2]])
    # keine Haare auf den Ohren: nur Punkte, deren Normale vom Kopf weg zeigt und die nah an der Kopf-Ellipse liegen
    gut = wo(p, n) & (np.abs(p[:, 0]) < .0755 * K.k + .004)
    p, n = p[gut], n[gut]
    t = cKDTree(p)
    weg = np.zeros(len(p), bool)
    nimm = []
    for j in range(len(p)):
        if weg[j]:
            continue
        nimm.append(j)
        weg[t.query_ball_point(p[j], abst)] = True
    return p[nimm], n[nimm], rng


def fuehren(F, p, n, feld, hoehe, L, schritte, extra=None):
    """Strähnen entlang der Fläche: feld(p, n, s) Richtung, hoehe(s) Abstand zur Haut, L Länge je Strähne"""
    pts = [p.copy()]
    nn = [n.copy()]
    d = None
    for i in range(schritte):
        s = (i + 1) / schritte
        v = feld(p, n, s)
        v = v - n * (v * n).sum(1)[:, None] * .85
        v = norm(v)
        d = v if d is None else norm(d * .45 + v * .55)
        p = p + d * (L / schritte)[:, None]
        n, ab, haut = F(p)
        h = hoehe(s)
        fehl = h - ab
        # auf der Kopfhaut der Höhe folgen, frei hängend nur nicht eindringen
        an = np.where(fehl > 0, 1.0, np.where(ab < .035, .55, 0.0))
        p = p + n * (fehl * an)[:, None]
        if extra is not None:
            p = extra(p, s)
        pts.append(p.copy())
        nn.append(n.copy())
    return np.stack(pts, 1), np.stack(nn, 1)


def neu_teilen(P, N, L, seg):
    """gleich lange Stücke, L = Anteil der Länge je Strähne"""
    q = np.concatenate([np.zeros((len(P), 1)), np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2), 1)], 1)
    s = np.linspace(0, 1, seg + 1)
    oP, oN = np.zeros((len(P), seg + 1, 3)), np.zeros((len(P), seg + 1, 3))
    for i in range(len(P)):
        z = s * q[i, -1] * L[i]
        for k in range(3):
            oP[i, :, k] = np.interp(z, q[i], P[i, :, k])
            oN[i, :, k] = np.interp(z, q[i], N[i, :, k])
    return oP, norm(oN)


def straehnen(K, art):
    F = Flaeche(K)
    E = (K.eye["l"] + K.eye["r"]) / 2
    k = K.k
    oben = K.P[:, 1].max()
    out = []

    def paket(P, N, br, spalte, tief, rng):
        out.append(dict(P=P, N=N, br=br, sp=spalte, ao=tief, zuf=rng.random(len(P)), wz=.55 if art == "lang" else .82))
    if art == "lang":
        ps = .016 * k                                     # Scheitel (links)
        for lage, (abst, dick) in enumerate(((.0082, 0.0), (.0080, .0035), (.0098, .0075))):
            p, n, rng = wurzeln(K, abst * k, 31 + lage, (lambda p, n: K.ansatz(p) > .001) if lage == 0 else (lambda p, n: K.ansatz(p) > .006 * lage))
            m = len(p)
            front = ss(.03, .125, p[:, 2])
            hoch = ss(E[1] - .02, oben - .01, p[:, 1])
            hm = (.0025 + .0075 * hoch + dick * (.6 + .4 * hoch)) * rng.uniform(.75, 1.2, m)
            si = np.tanh((p[:, 0] - ps) / .004)
            wk = rng.normal(0, .07, m)

            def feld(q, nq, s):
                fr = ss(.0, .11, q[:, 2])
                stirn = ss(.05, .45, nq[:, 2]) * ss(.86, .55, np.abs(nq[:, 0]))              # vorn über der Stirn: nach hinten statt nach unten
                fall = np.clip(ss(.80, .28, nq[:, 1]) + ss(E[1] + .055, E[1] + .02, q[:, 1]), 0, 1) * (1 - stirn)
                v0 = np.stack([si * (.62 + .10 * (1 - fr)) + wk, np.full(m, -.05) + .55 * fr, -.95 * fr - .22 * (1 - fr)], 1)
                v1 = np.stack([wk * .5, np.full(m, -1.), -1.25 * ss(.045, .085, q[:, 2]) * ss(E[1] - .05, E[1] + .02, q[:, 1])], 1)
                return v0 * (1 - fall)[:, None] + v1 * fall[:, None]

            def hoehe(s):
                return hm * ss(-.02, .10, np.full(m, s)) + .0012

            def gesicht(q, s):
                """das Gesicht bleibt frei"""
                im = (q[:, 1] < E[1] + .045) & (q[:, 1] > E[1] - .115)
                zu = np.clip(q[:, 2] - (.070 + .030 * ss(E[1] - .02, E[1] + .05, q[:, 1])), 0, .03) * im
                q[:, 2] -= zu * .7
                q[:, 0] += np.sign(q[:, 0]) * zu * .5
                return q
            L = np.full(m, .44 * k)
            P, N = fuehren(F, p, n, feld, hoehe, L, 44, gesicht)
            u = P[:, 24]                                       # wo die Strähne auf Ohrhöhe hängt: hinten länger, seitlich bis knapp über die Schulter
            yend = E[1] - .124 * k + rng.normal(0, .007, m) - .080 * k * ss(.03, -.02, u[:, 2]) * ss(.085, .055, np.abs(u[:, 0])) + (.0 if lage else -.004)
            weg = np.concatenate([np.zeros((m, 1)), np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2), 1)], 1)
            weg /= weg[:, -1:]
            ab = P[:, :, 1] < yend[:, None]
            Le = np.where(ab.any(1), weg[np.arange(m), ab.argmax(1)], 1.)
            P, N = neu_teilen(P, N, np.clip(Le, .25, 1), 15)
            for _ in range(5):                                # Knicke an Schulter und Kragen glätten (Wurzel bleibt)
                g = P.copy()
                g[:, 1:-1] = P[:, 1:-1] * .4 + (P[:, :-2] + P[:, 2:]) * .3
                g[:, -1] = P[:, -1] * .5 + (2 * g[:, -2] - g[:, -3]) * .5
                f_ = ss(.35, .65, np.linspace(0, 1, 16))[None, :, None]
                P = P * (1 - f_) + g * f_
            # Wellen: benachbarte Strähnen ähnlich
            s = np.linspace(0, 1, 16)[None]
            tan = norm(np.gradient(P, axis=1))
            sd = norm(np.cross(tan, N))
            ph = (np.sin(p[:, 0] * 55 + 1) * 1.4 + np.sin(p[:, 2] * 48) * 1.4 + rng.normal(0, .5, m))[:, None]
            am = (.0055 * k * ss(.25, .8, s)) * rng.uniform(.6, 1.3, m)[:, None]
            P = P + sd * (np.sin(s * 15 + ph) * am)[..., None] + N * (np.cos(s * 15 + ph) * am * .35 + am * .3)[..., None]
            rand = K.ansatz(p) < .010
            br = np.where(rand, .0075, .0125) * k * rng.uniform(.8, 1.2, m)
            sp = np.where(rand, 2, rng.integers(0, 3 if lage else 2, m))
            tief = np.clip((.48, .74, .94)[lage] + .12 * hoch, 0, 1)
            paket(P, N, br, sp, np.repeat(tief[:, None], 16, 1), rng)
            # ein paar einzelne Haare obenauf
            if lage == 2:
                w = rng.choice(m, m // 3, replace=False)
                paket(P[w] + N[w] * .0025 + sd[w] * .004, N[w], br[w] * 1.3, np.full(len(w), 3), np.ones((len(w), 16)), rng)
    elif art in ("dutt", "zopf"):
        Q = np.array([0, E[1] + (.074 if art == "dutt" else .052), K.P[np.abs(K.P[:, 1] - E[1] - .06) < .01, 2].min() - .004])
        for lage, (abst, dick) in enumerate(((.0066, 0.), (.0072, .0022), (.0092, .0045))):
            p, n, rng = wurzeln(K, abst * k, 61 + lage, lambda p, n: K.ansatz(p) > .001 + .004 * lage)
            m = len(p)
            wk = rng.normal(0, .06, (m, 3))
            hm = (.0022 + dick + .003 * ss(E[1] + .05, oben, p[:, 1])) * rng.uniform(.8, 1.2, m)

            def feld(q, nq, s):
                d = Q - q
                v = norm(d) + wk + np.array([0, .55, 0]) * ss(.16, .10, np.linalg.norm(d, axis=1))[:, None] * (q[:, 1] < Q[1])[:, None]
                return v
            L = np.linalg.norm(Q - p, axis=1) * 1.75
            P, N = fuehren(F, p, n, feld, lambda s: hm * ss(-.02, .15, np.full(m, s)) + .0010, L, 30)
            ds = np.linalg.norm(P - Q, axis=2)
            i0 = np.where((ds < .021).any(1), (ds < .021).argmax(1), ds.argmin(1))
            weg = np.concatenate([np.zeros((m, 1)), np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2), 1)], 1)
            P, N = neu_teilen(P, N, np.clip(weg[np.arange(m), i0] / weg[:, -1], .08, 1), 9)
            rand = K.ansatz(p) < .010
            paket(P, N, np.where(rand, .0062, .0100) * rng.uniform(.8, 1.2, m), np.where(rand, 2, rng.integers(0, 3, m)), np.repeat(np.full((m, 1), (.52, .76, .95)[lage]), 10, 1), rng)
        rng = np.random.default_rng(5)
        if art == "dutt":                                        # gewickelter Knoten
            C = Q + np.array([0, .006, -.016])
            ax = norm(np.array([0, .45, -1.]))
            u = norm(np.cross(ax, [1., 0, 0]))
            w = np.cross(ax, u)
            for r_, m, t_ in ((.029, 60, .60), (.0325, 110, .85), (.0345, 90, 1.)):
                a0 = rng.uniform(0, 2 * np.pi, m)
                b0 = rng.uniform(-1.05, 1.35, m)
                t = np.linspace(0, 1, 11)
                a = a0[:, None] + t[None] * rng.uniform(1.2, 2.2, m)[:, None]
                b = b0[:, None] + t[None] * rng.uniform(-.35, .5, m)[:, None]
                nn = (np.cos(b) * np.cos(a))[..., None] * u + (np.cos(b) * np.sin(a))[..., None] * w + np.sin(b)[..., None] * ax
                rr = r_ * (1 + .08 * np.sin(3 * a + 2 * b + 1))
                P = C + nn * [1.12, 1.0, .86] * rr[..., None]
                paket(P, norm(nn), rng.uniform(.008, .012, m), rng.integers(0, 3, m), np.full((m, 11), t_), rng)
        else:                                                    # Pferdeschwanz, mit Haarband
            C = Q + np.array([0, .000, -.012])
            t = np.linspace(0, 1, 15)
            mitte = C + np.stack([t * 0, .012 * np.sin(np.clip(t * 5, 0, np.pi)) - .235 * t ** 1.15, -.030 * np.sin(np.clip(t * 2.2, 0, 1.57)) - .012 * np.sin(t * 3.)], 1)
            for r_, m, t_ in ((.5, 60, .55), (.8, 100, .8), (1., 120, 1.)):
                a = rng.uniform(0, 2 * np.pi, m)
                d = np.stack([np.cos(a), np.zeros(m), np.sin(a)], 1)
                rad = .0105 + .0135 * ss(0, .35, t) - .010 * ss(.55, 1., t)
                P = mitte[None] + d[:, None] * (rad[None] * r_ * rng.uniform(.85, 1.1, m)[:, None])[..., None]
                P += np.array([1., 0, .4]) * (np.sin(t * 9 + a[:, None] * .7) * .004 * t)[..., None]
                P[:, :, 1] += (rng.uniform(-.02, .02, m)[:, None] * t ** 3)
                paket(P, np.repeat(d[:, None], 15, 1), rng.uniform(.008, .012, m), rng.integers(0, 3, m), np.full((m, 15), t_), rng)
            band = [C + np.array([math.cos(x) * .0125, .004, math.sin(x) * .0125]) for x in np.linspace(0, 2 * np.pi, 13)]
            K.haarband = np.array(band)
    else:
        ps = .034 * k
        wild = art == "kurz2"
        for lage, (abst, dick) in enumerate(((.0050, 0.), (.0052, .0025), (.0066, .0055))):
            p, n, rng = wurzeln(K, abst * k, 41 + lage, (lambda p, n: K.ansatz(p) > .0005 + .003 * lage) if art != "kranz" else (lambda p, n: (K.ansatz(p) > .001 + .003 * lage) & (p[:, 1] < E[1] + .046 - .012 * lage) & (p[:, 2] < .098)))
            m = len(p)
            top = ss(E[1] + .050 * k, E[1] + .078 * k, p[:, 1]) * ss(.25, .55, n[:, 1] + .25 * ss(.09, .12, p[:, 2]))
            vorn = ss(.085, .135, p[:, 2]) * top
            an = K.ansatz(p)
            si = np.where(p[:, 0] < ps, -1., .55)
            wir = np.sin(p[:, 0] * 90 + 2) * .16 + np.sin(p[:, 2] * 110) * .16 + rng.normal(0, .16, m)
            if wild:
                wir = wir * 2.3
            Lk = (.011 + .012 * ss(.004, .05, an)) * k * (1.55 if wild else .0 + 1.15 if art == "kranz" else 1)
            if art == "kranz":
                top = top * 0
                vorn = vorn * 0
            L = (Lk * (1 - top) + top * (.046 + .012 * vorn) * k) * rng.uniform(.8, 1.2, m)
            hm = (.0014 + .0035 * ss(.0, .045, an) + top * (.0065 + .0055 * vorn) * (1.5 if wild else 1) + dick * (.35 + .65 * top) * (1.35 if wild else 1)) * rng.uniform(.7, 1.25, m) * k

            def feld(q, nq, s):
                fr = ss(.02, .10, q[:, 2])
                v1 = np.stack([wir * .7, np.full(m, -1.), -.75 * fr - .05], 1)
                v0 = np.stack([si * .85 + wir * .5, np.full(m, .15), -.55 + wir * .8 + .15 * vorn], 1)
                return v1 * (1 - top)[:, None] + v0 * top[:, None]

            def hoehe(s):
                return hm * math.sin(min(1., s * 1.7) * math.pi / 2) * (1 - .25 * s ** 3) + .0006
            P, N = fuehren(F, p, n, feld, hoehe, L, 8)
            seg = 5
            P, N = neu_teilen(P, N, np.ones(m), seg)
            br = (.0050 + .0024 * top) * k * rng.uniform(.8, 1.2, m) * np.where(an < .006, .75, 1)
            sp = np.where(an < .006, 2, rng.integers(0, 3, m))
            tief = np.clip((.50, .74, .92)[lage] + .10 * top, 0, 1)
            paket(P, N, br, sp, np.repeat(tief[:, None], seg + 1, 1), rng)
            if lage == 2:
                w = np.nonzero(top > .5)[0][::3]
                paket(P[w] + N[w] * .0022, N[w], br[w] * 1.4, np.full(len(w), 3), np.ones((len(w), seg + 1)), rng)
    return out


def netz(K, pakete):
    Ps, Ns, UV, TG, C, T, J, W, U2, o = [], [], [], [], [], [], [], [], [], 0
    F = Flaeche(K)
    neck = K.c["bones"]["neck_01"]["head"][1]
    for st in pakete:
        P, N, ao = st["P"].copy(), st["N"], st["ao"].copy()
        n, m = P.shape[:2]
        br, sp, zu = st["br"], st["sp"], st["zuf"]
        nn, ab, _ = F(P.reshape(-1, 3))
        ab = ab.reshape(n, m)
        s = np.linspace(0, 1, m)
        tan = norm(np.gradient(P, axis=1))
        sd = norm(np.cross(tan, N))
        dr = (zu - .5) * .35
        sd = norm(sd + N * dr[:, None, None])
        w = br[:, None] * np.interp(s, [0, .15, .6, 1], [.75, 1, 1, .45])[None] * .5
        L, R = P - sd * w[..., None], P + sd * w[..., None]
        V = np.stack([L, R], 2).reshape(-1, 3)
        nr = np.stack([norm(N - sd * .22), norm(N + sd * .22)], 2).reshape(-1, 3)
        u0 = sp / 4 + .006
        uv = np.stack([np.stack([np.repeat(u0[:, None], m, 1), np.tile(s, (n, 1))], -1), np.stack([np.repeat(u0[:, None] + .238, m, 1), np.tile(s, (n, 1))], -1)], 2)
        t = []
        for i in range(m - 1):
            a = 2 * i
            t += [(a, a + 1, a + 2), (a + 1, a + 3, a + 2)]
        T.append((np.array(t)[None] + (np.arange(n) * 2 * m)[:, None, None]).reshape(-1, 3) + o)
        o += len(V)
        col = np.ones((n, m, 2, 4))
        col[..., 0] = (ao * (st.get('wz', .55) + (1 - st.get('wz', .55)) * ss(0, .22, s))[None])[..., None]
        col[..., 1] = zu[:, None, None]
        col[..., 2] = s[None, :, None]
        col[..., 3] = np.clip(ab / .04, 0, 1)[..., None]
        U2.append(V[:, 1:3])
        TG.append(np.repeat(np.concatenate([tan, np.ones((n, m, 1))], 2), 2, 1).reshape(-1, 4))
        Ps.append(V); Ns.append(nr); UV.append(uv.reshape(-1, 2)); C.append(col.reshape(-1, 4))
        y = V[:, 1]
        kopf = ss(neck + .005, neck + .085, y)
        W.append(np.stack([kopf, (1 - kopf) * .45, (1 - kopf) * .55, np.zeros(len(y))], 1))
        J.append(np.tile([K.jh, K.jn, K.js, 0], (len(y), 1)))
    d = K.starr(np.vstack(Ps), np.vstack(Ns), np.vstack(T), uv=np.vstack(UV), C=np.vstack(C), mat="kopf_haar", J=np.vstack(J), W=np.vstack(W), uv2=np.vstack(U2))
    d["TG"] = np.vstack(TG)
    return d


def baerte(K):
    """Bartformen aus einzelnen Haaren: Schnauz, Kinnbart, Vollbart kurz und lang (folgen der Mimik und den Reglern)"""
    E = (K.eye["l"] + K.eye["r"]) / 2
    P, T = K.P, K.T
    lm = K.V[np.array(K.c["gverts"]("helper-lower-teeth"))].mean(0)
    # Mundmitte: weitester Punkt vorn zwischen Nase und Kinn mit Lippen
    q = P[(np.abs(P[:, 0]) < .004) & (P[:, 1] < E[1] - .058) & (P[:, 1] > E[1] - .085) & (P[:, 2] > E[2])]
    my = q[np.argmax(q[:, 2]), 1] - .004
    a, b, c = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]
    m = (a + b + c) / 3
    ax = np.abs(m[:, 0])
    y = m[:, 1] - my
    vorn = m[:, 2] > .045
    lippe = (np.abs(y) < .0085 * np.sqrt(np.clip(1 - (ax / .0265) ** 2, 0, 1)) + .0006) & (ax < .0265) & (m[:, 2] > E[2] - .02)
    schnauz = (y > .006) & (y < .0165 - .20 * ax) & (ax < .031) & (m[:, 2] > E[2] - .01)
    kinn = (y < -.0085) & (ax < .021 + .1 * np.clip(-y - .02, 0, .02)) & (m[:, 2] > E[2] - .045) & (y > -.052)
    seit = (y < .006 + np.clip((ax - .03) * 1.15, 0, .06)) & (y > -.060) & (ax > .017) & (m[:, 1] < E[1] - .012) & (m[:, 2] > .050)
    seit |= (ax > .062) & (m[:, 1] < E[1] - .004) & (m[:, 1] > my - .03) & (m[:, 2] > .058) & (m[:, 2] < .086)
    unten = (y <= -.040) & (y > -.075) & (m[:, 2] > .062)
    out = {}
    for name, reg, n, l, br, seg in (("schnauz", schnauz, 1300, .0105, .00085, 3), ("kinn", schnauz | kinn, 3000, .0115, .00095, 3),
                                     ("voll", schnauz | kinn | seit | unten, 6200, .0110, .00115, 2), ("lang", schnauz | kinn | seit | unten, 4300, .030, .00170, 4)):
        w = reg & vorn & ~lippe
        fl = np.linalg.norm(np.cross(b - a, c - a), axis=1) * w
        rng = np.random.default_rng(9)
        i = rng.choice(len(T), n, p=fl / fl.sum())
        u, v = rng.random((2, n))
        z = u + v > 1
        u[z], v[z] = 1 - u[z], 1 - v[z]
        p = a[i] + (b - a)[i] * u[:, None] + (c - a)[i] * v[:, None]
        nn = norm(K.N[T[i]].mean(1))
        sx = np.sign(p[:, 0])
        yy = p[:, 1] - my
        ist_s = (yy > .004) & (np.abs(p[:, 0]) < .032)
        d = np.stack([np.where(ist_s, sx * (.35 + 18 * np.abs(p[:, 0])), sx * -.05), np.full(n, -1.), np.where(ist_s, 0, .12)], 1) + rng.normal(0, .16, (n, 3))
        d = d - nn * (d * nn).sum(1)[:, None]
        d0 = norm(norm(d) + nn * (.55 if name != "lang" else .75))
        d1 = norm(norm(d) + nn * .10 + np.array([0, -.5 if name == "lang" else -.1, 0]))
        L = l * rng.uniform(.65, 1.15, n)
        L = np.where(ist_s, np.minimum(L, .0105), L)
        if name == "lang":
            L = L * np.interp(yy, [-.05, -.02, .01, .04], [1.15, 1.0, .6, .35])
        else:
            L = L * np.interp(p[:, 1] - E[1], [-.05, -.02, 0], [1, .8, .45])
        Pt, Nt, Tt, s_ = K.haerchen(p, d0, d1, nn, L, br * rng.uniform(.8, 1.25, n), seg)
        C = np.ones((len(Pt), 4))
        C[:, :3] = (np.repeat(rng.uniform(.70, 1.12, n), (seg + 1) * 2) * (.55 + .45 * ss(0, .5, s_)))[:, None].clip(0, 1)
        dd = K.starr(Pt, Nt, Tt, C=C, mat="kopf_haerchen")
        dd["formen"], dd["regler"] = K.delta(np.repeat(p, (seg + 1) * 2, 0))
        out[name] = dd
    return out
