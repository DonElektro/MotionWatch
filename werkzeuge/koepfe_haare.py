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
    else:
        ps = .034 * k
        for lage, (abst, dick) in enumerate(((.0050, 0.), (.0052, .0025), (.0066, .0055))):
            p, n, rng = wurzeln(K, abst * k, 41 + lage, lambda p, n: K.ansatz(p) > .0005 + .003 * lage)
            m = len(p)
            top = ss(E[1] + .050 * k, E[1] + .078 * k, p[:, 1]) * ss(.25, .55, n[:, 1] + .25 * ss(.09, .12, p[:, 2]))
            vorn = ss(.085, .135, p[:, 2]) * top
            an = K.ansatz(p)
            si = np.where(p[:, 0] < ps, -1., .55)
            wir = np.sin(p[:, 0] * 90 + 2) * .16 + np.sin(p[:, 2] * 110) * .16 + rng.normal(0, .16, m)
            Lk = (.011 + .012 * ss(.004, .05, an)) * k
            L = (Lk * (1 - top) + top * (.046 + .012 * vorn) * k) * rng.uniform(.8, 1.2, m)
            hm = (.0014 + .0035 * ss(.0, .045, an) + top * (.0065 + .0055 * vorn) + dick * (.35 + .65 * top)) * rng.uniform(.7, 1.25, m) * k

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


def netz(K, pakete, hut):
    Ps, Ns, UV, TG, C, T, J, W, o = [], [], [], [], [], [], [], [], 0
    F = Flaeche(K)
    neck = K.c["bones"]["neck_01"]["head"][1]
    for st in pakete:
        P, N, ao = st["P"].copy(), st["N"], st["ao"].copy()
        n, m = P.shape[:2]
        br, sp, zu = st["br"], st["sp"], st["zuf"]
        if hut is not None:
            hh = hut.hoehe(P.reshape(-1, 3)).reshape(n, m)
            nn, ab, _ = F(P.reshape(-1, 3))
            frei = .0022 + np.clip(-hh.reshape(-1) - .002, 0, 1) * .30
            P = (P.reshape(-1, 3) - nn * np.clip(ab - frei, 0, None)[:, None]).reshape(n, m, 3)
            ao *= .45 + .55 * ss(-.002, -.032, hh)
            b = hh.min(1) < hut.tief
            P, N, ao, br, sp, zu = P[b], N[b], ao[b], br[b], sp[b], zu[b]
            n = len(P)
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
        TG.append(np.repeat(np.concatenate([tan, np.ones((n, m, 1))], 2), 2, 1).reshape(-1, 4))
        Ps.append(V); Ns.append(nr); UV.append(uv.reshape(-1, 2)); C.append(col.reshape(-1, 4))
        y = V[:, 1]
        kopf = ss(neck + .005, neck + .085, y)
        W.append(np.stack([kopf, (1 - kopf) * .45, (1 - kopf) * .55, np.zeros(len(y))], 1))
        J.append(np.tile([K.jh, K.jn, K.js, 0], (len(y), 1)))
    d = K.starr(np.vstack(Ps), np.vstack(Ns), np.vstack(T), uv=np.vstack(UV), C=np.vstack(C), mat="kopf_haar", J=np.vstack(J), W=np.vstack(W))
    d["TG"] = np.vstack(TG)
    return d
