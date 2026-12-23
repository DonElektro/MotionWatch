#!/usr/bin/env python3
"""Kopfbedeckungen der Spielfigur (Teil von koepfe_paket.py), nach der Form des Kopfes gerechnet, damit sie wirklich sitzen.
Eigene Formen, keine Marken. Längen in Metern; UV in Metern (Stoffbilder kacheln im Shader), UV2 = (Umfang 0..1, Höhe in m).
Rahmen: Ebene des Randes von der Stirn zum Hinterkopf, u = nach oben (hoehe), th = 0 vorn, pi/2 links."""
import math

import numpy as np
from PIL import Image
from scipy import ndimage


def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def norm(v):
    return v / np.maximum(1e-9, np.linalg.norm(v, axis=-1, keepdims=True))


# ---------------------------------------------------------------------------------------------------- Bilder (kacheln)
def bilder():
    n = 128
    y, x = (np.mgrid[0:n, 0:n] + .5) / n
    rng = np.random.default_rng(2)
    r1 = ndimage.gaussian_filter(rng.standard_normal((n, n)), .8, mode="wrap")
    r1 /= r1.std()

    def g(a):
        return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8), "L").convert("RGB")

    def masche(x, y):
        """glatt rechts: ein «V» je Kachel, y nach unten"""
        h = np.zeros_like(x)
        for dy in (-1, 0, 1):
            yy = y + dy
            for s in (-1, 1):
                c = .5 + s * (.13 + .22 * (1 - yy))
                q = ((x - c) * .94 + s * (yy - .5) * .16) / .215
                l = (yy - .5) / .80
                h = np.maximum(h, np.sqrt(np.clip(1 - q ** 2 - l ** 2 * .9, 0, 1)) + dy * .0)
        return h
    fas = np.sin((x * 9 + y * 7) * 2 * np.pi) * .05
    strick = masche(x, y)
    rippe = np.where(x < .62, masche(np.clip(x / .62, 0, 1), y) * np.sin(np.clip(x / .62, 0, 1) * np.pi) ** .5, .12 + .10 * np.sin(y * 2 * np.pi))
    f = 16
    w = np.where((np.floor(x * f) + np.floor(y * f)) % 2 == 0, np.abs(np.sin(x * f * np.pi)), np.abs(np.sin(y * f * np.pi)))
    filz = sum(ndimage.gaussian_filter(rng.standard_normal((n, n)), s, mode="wrap") * s for s in (1, 2, 5))
    led = ndimage.gaussian_filter(rng.standard_normal((n, n)), 2.2, mode="wrap")
    # Muster der Mütze: eine Zelle je Masche (24 breit, 32 hoch, unten = Umschlag)
    m = np.zeros((32, 24))
    X = np.arange(24)
    for r in (2, 3, 21, 22):
        m[r] = 1
    m[5, X % 2 == 0] = 1
    m[19, X % 2 == 0] = 1
    for i in X:
        d = abs((i % 12) - 6)
        for r in range(8, 17):
            e = abs(r - 12)
            if d + e == 5 or d + e == 4 or d + e <= 1 or (d == 6 and e <= 1):
                m[r, i] = 1
    # Knitter: grosse, weiche Falten (kachelt)
    N = 256
    q = np.random.default_rng(8)
    kn = np.zeros((N, N))
    for sx, sy, g_ in ((22, 9, 1.0), (10, 20, .8), (7, 5, .35)):
        z = ndimage.gaussian_filter(q.standard_normal((N, N)), (sy, sx), mode="wrap")
        z /= z.std()
        kn += g_ * (1 - np.abs(np.tanh(z * 1.1)))              # Grate
    kn = ndimage.gaussian_filter(kn, 1.6, mode="wrap")
    kn = (kn - kn.min()) / np.ptp(kn)
    f2 = 12
    rip = np.where((np.floor(x * f2) + np.floor(y * f2)) % 2 == 0, .50, .55) + np.maximum(ss(.10, .02, np.abs(x - .5)), ss(.10, .02, np.abs(y - .5))) * .22
    ne = np.maximum(ss(.16, .06, np.abs((x * 2) % 1 - .5)), ss(.16, .06, np.abs((y * 2) % 1 - .5)))
    return {"knitter": Image.fromarray((np.clip(kn, 0, 1) * 255).astype(np.uint8), "L").convert("RGB"), "ripstop": g(rip + r1 * .02), "netz": g(ne),
            "strick": g(strick * .9 + fas + r1 * .03), "rippe": g(rippe * .9 + r1 * .03), "canvas": g(.25 + .6 * w + r1 * .06),
            "filz": g(.5 + .13 * filz / filz.std()), "leder": g(.55 + .16 * led / led.std() + r1 * .02),
            "muster": Image.fromarray((m[::-1] * 255).astype(np.uint8), "L").convert("RGB")}


# ---------------------------------------------------------------------------------------------------- Grundlage
class Hut:
    vorn, hinten, tief = .045, -.02, .006
    band = 1.0                                               # so weit über dem Rand wird das Haar gedrückt (Stirnband: nur dort)

    def __init__(self, K):
        self.K = K
        k = self.k = K.k
        E = (K.eye["l"] + K.eye["r"]) / 2
        self.E = E
        P = K.P
        mi = np.abs(P[:, 0]) < .006

        def rand(y, vz):
            q = P[mi & (np.abs(P[:, 1] - y) < .006)]
            return q[np.argmax(q[:, 2] * vz)][2]
        yv, yh = E[1] + self.vorn * k, E[1] + self.hinten * k
        F, B = np.array([0, yv, rand(yv, 1)]), np.array([0, yh, rand(yh, -1)])
        self.O = (F + B) / 2
        self.W = norm(F - B)
        self.X = np.array([1., 0, 0])
        self.U = norm(np.cross(self.W, self.X))
        if self.U[1] < 0:
            self.U = -self.U
        self.kopf_h = ((P - self.O) @ self.U).max()
        self.teile = {}
        self.bau()

    def hoehe(self, p):
        return (p - self.O) @ self.U

    def ebene(self):
        return [round(float(x), 5) for x in (*self.U, float(self.O @ self.U))]

    def welt(self, r, th, h):
        r, th, h = np.broadcast_arrays(r, th, h)
        return self.O + (r * np.sin(th))[..., None] * self.X + (r * np.cos(th))[..., None] * self.W + h[..., None] * self.U

    def kopf(self, th, h):
        """Kopfradius (ohne Ohren) in Richtung th auf der Höhe h; glatt"""
        from koepfe_paket import strahlen
        t = np.linspace(0, 2 * np.pi, 97)[:-1]
        o = self.O + self.U * h
        d = np.sin(t)[:, None] * self.X + np.cos(t)[:, None] * self.W
        # von aussen nach innen: die äussere Haut
        r = .3 - strahlen(self.K.t9, o + d * .3, -d, .3)
        A = np.stack([np.ones_like(t)] + [f(i * t) for i in range(1, 7) for f in (np.cos, np.sin)], 1)
        w = np.ones_like(t)
        for _ in range(6):
            c = np.linalg.lstsq(A * w[:, None], r * w, rcond=None)[0]
            e = r - A @ c
            w = np.where(e > .0025, .02, 1.)
        e = np.where((r - A @ c) > .006, 0, r - A @ c)
        c[0] += max(0, np.percentile(e, 97))
        th = np.asarray(th, float)
        return c[0] + sum(c[2 * i - 1] * np.cos(i * th) + c[2 * i] * np.sin(i * th) for i in range(1, 7))

    def gitter(self, R, UV, UV2=None, zu=True, C=None, mat="stoff", aussen=None, dreh=False):
        """Fläche aus Reihen (nr, nc, 3); zu = letzte Spalte liegt auf der ersten"""
        nr, nc = R.shape[:2]
        P = R.reshape(-1, 3)
        i = np.arange(nr * nc).reshape(nr, nc)
        a, b, c, d = i[:-1, :-1].ravel(), i[:-1, 1:].ravel(), i[1:, 1:].ravel(), i[1:, :-1].ravel()
        T = np.vstack([np.stack([a, b, c], 1), np.stack([a, c, d], 1)])
        fn = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
        N = np.zeros_like(P)
        for j in range(3):
            np.add.at(N, T[:, j], fn)
        if zu:
            s = N[i[:, 0]] + N[i[:, -1]]
            N[i[:, 0]] = s
            N[i[:, -1]] = s
        for r in (0, -1):                                    # Pol: alle Punkte am selben Ort
            if np.ptp(R[r], axis=0).max() < 1e-5:
                N[i[r]] = N[i[r]].sum(0)
        N = norm(N)
        mit = self.O + self.U * .03 if aussen is None else np.asarray(aussen)
        if (((N * (P - mit)).sum(1)).mean() < 0) != dreh:
            N, T = -N, T[:, ::-1]
        c4 = np.ones((len(P), 4)) if C is None else C.reshape(-1, 4)
        return self.K.starr(P, N, T, uv=UV.reshape(-1, 2), uv2=None if UV2 is None else UV2.reshape(-1, 2), C=c4, mat=mat)

    def zusammen(self, l):
        o, T = 0, []
        for d in l:
            T.append(d["T"] + o)
            o += len(d["P"])
        r = dict(l[0])
        for f in ("P", "N", "UV", "C", "J", "W"):
            r[f] = np.vstack([d[f] for d in l])
        u2 = [np.zeros((len(d["P"]), 2)) if d.get("UV2") is None else d["UV2"] for d in l]
        r["UV2"] = np.vstack(u2)
        r["T"] = np.vstack(T)
        return r

    def ring(self, prof, nc=97, mat="stoff", uvr=None, dreh=False, uv2=None):
        """prof: Liste (r(th), h(th)) je Reihe -> Fläche rundum. UV = (Bogen in m, Weg in m)"""
        th = np.linspace(0, 2 * np.pi, nc)
        R = np.stack([self.welt(np.broadcast_to(r(th) if callable(r) else r, th.shape), th, np.broadcast_to(h(th) if callable(h) else h, th.shape)) for r, h in prof])
        weg = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(R, axis=0), axis=2).mean(1))])
        um = uvr if uvr else np.linalg.norm(np.diff(R[0], axis=0), axis=1).sum()
        UV = np.stack(np.broadcast_arrays((th / (2 * np.pi) * um)[None], weg[:, None]), -1)
        U2 = np.stack(np.broadcast_arrays((th / (2 * np.pi))[None], weg[:, None]), -1)
        return self.gitter(R, UV, U2, mat=mat, dreh=dreh), R

    def kuppel(self, H, luft, n=2.4, m=2.2, h0=0.0, reihen=26, nc=97, form=None, mat="stoff"):
        """Wölbung vom Rand bis zur Spitze; nie im Kopf (luft = Abstand zur Haut)"""
        th = np.linspace(0, 2 * np.pi, nc)
        r0 = self.kopf(th, max(h0, 0.004)) + luft
        q = np.linspace(0, 1, reihen) ** .85
        hs, rs = [], []
        w = q * np.pi / 2
        # bei 60 % der Kopfhöhe breitester Punkt etwas über dem Rand
        for a in w:
            h = h0 + (H - h0) * math.sin(a) ** (2 / n)
            f = max(0., math.cos(a)) ** (2 / m)
            r = r0 * f
            if h < self.kopf_h - .012:
                hk = self.kopf(th, h) + luft * .8
                e = np.maximum(r, hk)
                r = np.where(f > .25, e, np.maximum(r, hk))
            hs.append(h); rs.append(r)
        hs, rs = np.array(hs), np.array(rs)
        rs[:-1] = ndimage.gaussian_filter1d(rs, 1.1, axis=0, mode="nearest")[:-1]
        rs[-1] = 0
        rs = np.maximum.accumulate(rs[::-1], 0)[::-1] if n < 3 else rs
        hs = np.repeat(hs[:, None], nc, 1)
        if form is not None:
            rs, hs = form(rs, hs, th)
        R = self.welt(rs, th[None], hs)
        weg = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(R, axis=0), axis=2).mean(1))])
        um = 2 * np.pi * rs[0].mean()
        UV = np.stack(np.broadcast_arrays((th / (2 * np.pi) * um)[None], weg[:, None]), -1)
        U2 = np.stack(np.broadcast_arrays((th / (2 * np.pi))[None], hs - h0), -1)
        self.R, self.hs, self.rs = R, hs, rs
        return self.gitter(R, UV, U2, mat=mat)

    def an_schale(self, th, h):
        """Punkt auf der Kuppel in Richtung th auf Höhe h"""
        nc = self.rs.shape[1]
        j = np.asarray(th) % (2 * np.pi) / (2 * np.pi) * (nc - 1)
        out = []
        for jj, hh in zip(np.atleast_1d(j), np.broadcast_to(h, np.atleast_1d(j).shape)):
            a = int(jj) % (nc - 1)
            f = jj - int(jj)
            rs = self.rs[:, a] * (1 - f) + self.rs[:, a + 1] * f
            hs = self.hs[:, a] * (1 - f) + self.hs[:, a + 1] * f
            out.append(np.interp(hh, hs, rs))
        return np.array(out)

    def schlauch(self, pts, r, ns=8, mat="stoff", r2=None, oben=None):
        """Schnur (rund) oder Gurt (r breit, r2 dick) entlang von Punkten"""
        pts = np.asarray(pts, float)
        t = norm(np.gradient(pts, axis=0))
        if oben is None:
            n = norm(np.cross(t, [.31, .22, .92]))
            for i in range(1, len(n)):
                n[i] = norm(n[i - 1] - t[i] * (n[i - 1] @ t[i]))
        else:
            n = norm(oben - t * (oben * t).sum(1)[:, None])
        b = np.cross(t, n)
        a = np.linspace(0, 2 * np.pi, ns + 1)
        ca, sa = np.cos(a), np.sin(a)
        if r2 is not None:
            ca, sa = np.sign(ca) * np.abs(ca) ** .35, np.sign(sa) * np.abs(sa) ** .8
        R = pts[:, None] + b[:, None] * (ca * r)[None, :, None] + n[:, None] * (sa * (r2 or r))[None, :, None]
        weg = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))])
        UV = np.stack(np.broadcast_arrays((a / (2 * np.pi) * 2 * np.pi * r)[None], weg[:, None]), -1)
        g = self.gitter(R, UV, mat=mat, aussen=pts.mean(0))
        # Aussenseite je Reihe prüfen
        q = (g["N"] * (g["P"] - np.repeat(pts, ns + 1, 0))).sum(1).mean()
        if q < 0:
            g["N"], g["T"] = -g["N"], g["T"][:, ::-1]
        return g

    def klotz(self, mitte, ax, masse, e=.3, mat="plastik", nu=20, nv=12):
        """gerundeter Quader; ax = 3 Achsen (Zeilen), masse = halbe Längen"""
        u = np.linspace(0, 2 * np.pi, nu + 1)
        v = np.linspace(-np.pi / 2, np.pi / 2, nv + 1)

        def p(x):
            return np.sign(x) * np.abs(x) ** e
        cv, sv = np.cos(v)[:, None], np.sin(v)[:, None]
        L = np.stack(np.broadcast_arrays(p(cv) * p(np.cos(u))[None], p(cv) * p(np.sin(u))[None], p(sv) * np.ones_like(u)[None]), -1) * np.asarray(masse)
        R = np.asarray(mitte) + L @ np.asarray(ax)
        UV = np.stack(np.broadcast_arrays((u / 6.28 * .1)[None], (v * .03)[:, None]), -1)
        return self.gitter(R, UV, mat=mat, aussen=mitte)

    def haut_weg(self, wp, n, ab):
        """glatter Weg durch Punkte, der auf der Haut aufliegt (Kinnriemen)"""
        from koepfe_haare import Flaeche
        F = getattr(self, "_F", None) or Flaeche(self.K)
        self._F = F
        wp = np.asarray(wp, float)
        q = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(wp, axis=0), axis=1))])
        s = np.linspace(0, q[-1], n)
        P = np.stack([np.interp(s, q, wp[:, i]) for i in range(3)], 1)
        for _ in range(30):
            nn, a, _h = F(P)
            P = P + nn * np.clip(ab - a, 0, None)[:, None]
            P[1:-1] = P[1:-1] * .5 + (P[:-2] + P[2:]) * .25
        nn, a, _h = F(P)
        P = P + nn * np.clip(ab - a, 0, None)[:, None]
        nn = np.stack([ndimage.gaussian_filter1d(nn[:, i], 2, mode="nearest") for i in range(3)], 1)
        return P, norm(nn)

    def kinn(self):
        """tiefster Punkt vorn am Kinn"""
        P, E, k = self.K.P, self.E, self.k
        q = P[(np.abs(P[:, 0]) < .005) & (P[:, 1] < E[1] - .088 * k) & (P[:, 1] > E[1] - .15 * k) & (P[:, 2] > E[2] - .05)]
        q = q[q[:, 2] > q[:, 2].max() - .016]
        return q[np.argmin(q[:, 1])]

    def dunkel(self, d, mx=.03, staerke=1.0, mit=()):
        """Umgebungsverdeckung in die Eckfarbe"""
        from koepfe_paket import ao, tri9
        t = np.vstack([tri9(d["P"], d["T"])] + [tri9(e["P"], e["T"]) for e in mit])
        a = np.clip(ao(t, d["P"] + d["N"] * .0004, d["N"], 40, mx) * 1.1, 0, 1)
        d["C"][:, :3] *= (1 - staerke * (1 - a))[:, None]


class Muetze(Hut):
    """Strickmütze: gerippter Umschlag, gestrickte Wölbung mit Muster, fällt hinten leicht"""
    vorn, hinten, tief = .043, -.034, .010

    def bau(self):
        hu = .054
        th = np.linspace(0, 2 * np.pi, 97)
        falt = .0016 * np.sin(5 * th + 1) + .0012 * np.sin(8 * th)
        r0 = lambda t, d: self.kopf(t, .018) + d + np.interp(t, th, falt)
        prof = []
        for r, h in ((.0035, .003), (.0042, -.002), (.0075, -.0045), (.0112, -.002), (.0126, .006), (.0131, .020), (.0131, .036), (.0126, hu - .008), (.0108, hu - .001), (.0076, hu), (.0050, hu - .008)):
            prof.append((lambda t, d=r: r0(t, d), lambda t, x=h: x + .0014 * np.sin(3 * t)))
        um, _ = self.ring(prof, mat="rippe")

        def form(rs, hs, t):
            f = ss(.03, .12, hs)
            hint = np.clip(-np.cos(t), 0, 1)[None]
            rs = rs * (1 + .035 * f * hint + .010 * f * np.sin(4 * t + .6)[None] * ss(.0, .05, rs))
            hs = hs - .008 * ss(.06, .13, hs) * hint + .0022 * np.sin(3 * t + 2)[None] * f * ss(0, .04, rs)
            return rs, hs
        ku = self.kuppel(self.kopf_h + .021, .0088, 2.05, 2.25, h0=hu - .012, reihen=30, form=form, mat="strick")
        self.dunkel(um, mit=(ku,))
        self.dunkel(ku, mit=(um,))
        self.teile = {"Rand": um, "Kuppel": ku}


class Wanderhut(Hut):
    """Wanderhut aus festem Stoff: Krone mit Kniff, genähte Krempe (Seiten leicht hoch), Lederband, Ösen, Kinnschnur"""
    vorn, hinten, tief = .050, -.014, .004
    krone, rand_breit, stoff, schnur, kniff, delle = .020, .060, "canvas", True, .017, .11

    def bau(self):
        H = self.kopf_h + self.krone

        def form(rs, hs, t):
            f = ss(.35, .95, hs / H)
            for w in (.55, -.55):                             # zwei Dellen vorn
                d = np.arctan2(np.sin(t - w), np.cos(t - w))
                rs = rs * (1 - self.delle * np.exp(-(d / .34) ** 2)[None] * np.exp(-((hs / H - .84) / .20) ** 2))
            inn = ss(.062, .0, rs)                           # Kniff längs oben
            quer = np.abs(rs * np.sin(t)[None])
            hs = hs - self.kniff * inn * np.exp(-(quer / .026) ** 2) * (1 - .25 * np.cos(t)[None])
            return rs, hs
        kr = self.kuppel(H, .0050, 5.2, 4.2, h0=-.001, reihen=30, form=form, mat=self.stoff)
        th = np.linspace(0, 2 * np.pi, 97)
        r0 = lambda t: np.interp(t, th, self.rs[0]) - .0008
        wd = lambda t: self.rand_breit + .006 * np.cos(t) ** 2

        def hoch(t, q):
            s2, c2 = np.sin(t) ** 2, np.cos(t) ** 2
            if not self.schnur:                                   # Filzhut: vorn tief, hinten hoch
                return q ** 1.6 * (.0125 * s2 - .013 * np.clip(np.cos(t), 0, 1) ** 2 + .019 * np.clip(-np.cos(t), 0, 1) ** 2) - q * .004
            return q ** 1.7 * (.0165 * s2 - .013 * c2) - q * .007 + q ** 2 * (.0028 * np.sin(3 * t + .7) + .0016 * np.sin(5 * t))
        q = np.linspace(0, 1, 12)
        ob = [(lambda t, a=a: r0(t) + wd(t) * a, lambda t, a=a: hoch(t, a) + .0013) for a in q]
        ka = [(lambda t: r0(t) + wd(t) + .0009, lambda t: hoch(t, 1.0) + .0009), (lambda t: r0(t) + wd(t) + .0012, lambda t: hoch(t, 1.0)),
              (lambda t: r0(t) + wd(t) + .0009, lambda t: hoch(t, 1.0) - .0009)]
        un = [(lambda t, a=a: r0(t) + wd(t) * a - .002 * (1 - a), lambda t, a=a: hoch(t, a) - .0013) for a in q[::-1]]
        kp, _ = self.ring(ob + ka + un, mat="krempe" if self.schnur else "filzkrempe")
        # Seite nach oben / unten: Normale der Oberseite zeigt nach oben
        o = kp["N"][:97 * 10]
        if (o @ self.U).mean() < 0:
            kp["N"], kp["T"] = -kp["N"], kp["T"][:, ::-1]
        hb = lambda t: .002 + .0 * t
        ra = lambda t, h, d: self.an_schale(t, h) + d
        band, _ = self.ring([(lambda t: ra(t, .001, .0002), lambda t: hb(t) - .001), (lambda t: ra(t, .002, .0019), lambda t: hb(t)), (lambda t: ra(t, .008, .0023), lambda t: hb(t) + .006),
                             (lambda t: ra(t, .015, .0023), lambda t: hb(t) + .013), (lambda t: ra(t, .020, .0018), lambda t: hb(t) + .0185), (lambda t: ra(t, .021, .0), lambda t: hb(t) + .0195)], mat="leder" if self.schnur else "kordel")
        if not self.schnur:
            self.dunkel(kr, mit=(kp, band))
            self.dunkel(kp, mx=.04, mit=(kr, band))
            self.teile = {"Krone": kr, "Krempe": kp, "Band": band, "Feder": self.feder()}
            return
        met = []
        for w in (1.35, 1.62, -1.35, -1.62):                  # Ösen für Luft
            h = .058
            r = self.an_schale(w, h)[0]
            p = self.welt(r + .0006, np.array(w), np.array(h))
            d = self.welt(1., np.array(w), np.array(h)) - self.welt(0., np.array(w), np.array(h))
            a1 = np.linspace(0, 2 * np.pi, 15)
            t1 = norm(np.cross(self.U, d))
            met.append(self.schlauch(p + (np.cos(a1)[:, None] * t1 + np.sin(a1)[:, None] * self.U) * .0038, .0011, 6, mat="metall"))
        # Schnalle am Band (links)
        w = np.array(1.15)
        r = self.an_schale(w, .010)[0]
        d = norm(self.welt(1., w, np.array(0.)) - self.welt(0., w, np.array(0.)))
        t1 = norm(np.cross(self.U, d))
        p = self.welt(r + .0034, w, np.array(.0115))
        s = np.array([[-1, -1], [1, -1], [1, 1], [-1, 1], [-1, -1]]) * [.0085, .0105]
        eck = np.vstack([np.linspace(s[i], s[i + 1], 8)[:-1] for i in range(4)] + [s[-1:]])
        met.append(self.schlauch(p + eck[:, :1] * t1 + eck[:, 1:] * self.U, .0011, 6, mat="metall"))
        # Kinnschnur
        E = self.E
        ky = self.kinn()
        an = self.welt(self.an_schale(np.array([1.30]), .0)[0] + .001, np.array(1.30), np.array(-.002))
        halb = [an, [.0800, E[1] - .030, .062], [.0660, E[1] - .085, .078], [.032, ky[1] + .004, ky[2] - .030], [0., ky[1] - .010, ky[2] - .022]]
        sp = np.array(halb + [[-x[0], x[1], x[2]] for x in halb[-2::-1]])
        q = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(sp, axis=0), axis=1))])
        from scipy.interpolate import PchipInterpolator
        pts = PchipInterpolator(q, sp)(np.linspace(0, q[-1], 60))
        pts, _n = self.haut_weg(pts, 60, .0045)
        sn = self.schlauch(pts, .0014, 6, mat="schnur")
        m = pts[30]
        perle = self.klotz(m - self.U * .004, np.eye(3), (.0052, .0048, .0075), .75, mat="leder")
        self.dunkel(kr, mit=(kp, band))
        self.dunkel(kp, mx=.04, mit=(kr, band))
        self.teile = {"Krone": kr, "Krempe": kp, "Band": self.zusammen([band, perle]), "Metall": self.zusammen(met), "Schnur": sn}


class Filzhut(Wanderhut):
    """Filzhut wie in den Bergen: niedrigere Krone, schmale Krempe (hinten hoch), Kordel und Feder"""
    vorn, hinten, tief = .050, -.010, .004
    krone, rand_breit, stoff, schnur, kniff, delle = .014, .043, "filz", False, .036, .24

    def feder(self):
        l = []
        for w, h1, br, ne in ((1.45, .078, .0080, -.004), (1.60, .060, .0062, .002)):
            r = self.an_schale(np.array([w]), .012)[0]
            p0 = self.welt(r + .003, np.array(w), np.array(.004))
            d = norm(self.welt(1., np.array(w), np.array(0.)) - self.welt(0., np.array(w), np.array(0.)))
            t1 = norm(np.cross(self.U, d))
            s = np.linspace(0, 1, 15)
            m = p0 + self.U * (s * h1)[:, None] - t1 * (s ** 1.6 * .030)[:, None] + d * (ne * s ** 1.5)[:, None]
            b = br * np.sin(np.pi * np.clip(s * .92 + .06, 0, 1)) ** .7
            q = np.linspace(-1, 1, 7)
            R = m[:, None] + t1 * (q[None] * b[:, None])[..., None] + d * ((np.abs(q[None]) * b[:, None]) * -.35)[..., None] - self.U * (np.abs(q)[None] * b[:, None] * .5)[..., None]
            g = self.gitter(R, np.stack(np.broadcast_arrays(q[None] * .01, (s * h1)[:, None]), -1), zu=False, mat="feder", aussen=m.mean(0) - d)
            g["C"][:, :3] = (.55 + .45 * np.abs(np.tile(q, 15)))[:, None]
            l += [g, self.schlauch(m, .0007, 5, mat="feder")]
        return self.zusammen(l)


class Stirnband(Hut):
    """gestricktes Stirnband: über Stirn und Ohrenansatz, oben offen, das Haar darüber bleibt frei"""
    vorn, hinten, tief, band = .040, -.036, .010, .050

    def bau(self):
        th = np.linspace(0, 2 * np.pi, 97)
        prof = []
        for h, d in ((.004, .0030), (-.001, .0036), (-.0028, .0058), (.0, .0078), (.010, .0086), (.024, .0088), (.038, .0084), (.047, .0074), (.0495, .0055), (.047, .0036), (.040, .0030)):
            prof.append((lambda t, h=h, d=d: self.kopf(t, max(h, .004)) + d + .0012 * np.sin(6 * t), lambda t, h=h: h + .0012 * np.sin(3 * t + 1)))
        b, _ = self.ring(prof, mat="stirnband")
        self.dunkel(b)
        self.teile = {"Band": b}


class Kapuze(Hut):
    """Kapuze der Jacke, aufgesetzt: rund ums Gesicht offen, weich, geht unten in den Kragen über"""
    vorn, hinten, tief = .052, -.060, .012

    def bau(self):
        from koepfe_paket import strahlen
        E = self.E
        c = np.array([0, E[1] + .010, .052])
        vor = norm(np.array([0, .16, 1.]))
        ob = norm(np.cross(vor, [1., 0, 0]))
        ob = ob if ob[1] > 0 else -ob
        ph = np.linspace(0, 2 * np.pi, 73)                         # 0 oben
        ti = np.linspace(0, 1, 22)
        rand = 1.02 + .16 * np.clip(-np.cos(ph), 0, 1) ** 2 - .05 * np.sin(ph) ** 2
        D = np.zeros((22, 73, 3))
        for i, t in enumerate(ti):
            w = rand + (np.pi - rand) * t ** .92
            D[i] = np.cos(w)[:, None] * vor + np.sin(w)[:, None] * (np.cos(ph)[:, None] * ob + np.sin(ph)[:, None] * np.array([1., 0, 0]))
        q = D.reshape(-1, 3)
        r = .30 - strahlen(self.K.t9, c + q * .30, -q, .30)
        r = np.where(r <= .001, .10, r).reshape(22, 73)
        y = D[..., 1]
        r = np.minimum(r, .150)
        for _ in range(3):                                          # über Ohren und Kinn hinweg gespannt
            r = np.maximum(r, ndimage.gaussian_filter(r, (2.2, 3.5), mode=("nearest", "wrap")))
        r = ndimage.gaussian_filter(r, (1.6, 2.2), mode=("nearest", "wrap"))
        luft = .019 + .012 * np.clip(-D[..., 2], 0, 1) * np.clip(y + .5, 0, 1) + .004 * np.clip(y, 0, 1)
        r = r + luft + .0022 * np.sin(ph * 5 + 1)[None] * ss(.1, .5, ti)[:, None] + .0018 * np.sin(ti * 17)[:, None] * np.clip(-y, 0, 1)
        pol = ss(.70, 1., ti)[:, None]                              # hinten am Pol glatt
        r = r * (1 - pol) + r[-1].mean() * pol
        r[:, -1] = r[:, 0]
        R = c + D * r[..., None]
        R[..., 1] = np.maximum(R[..., 1], E[1] - .150)             # endet am Kragen
        k0 = R[0]
        inn = norm(c - k0)
        saum = [k0 + inn * .020 - D[0] * .001, k0 + inn * .008 + D[0] * .0002, k0 + D[0] * .0030 - inn * .0010 + vor * .0022]
        R = np.concatenate([np.array(saum), R + 0])
        U = np.stack([R[..., 0], R[..., 1]], -1)
        g = self.gitter(R, U, np.stack([R[..., 2], np.full(R.shape[:2], 5.)], -1), mat="kapuze", aussen=c)
        g["C"][:, :3] = np.repeat(np.r_[.35, .6, .95, np.ones(22)], 73)[:, None]
        a = R[2][:, :]                                              # Kordel im Saum
        ko = self.schlauch(a + D[0] * .0012, .0013, 6, mat="schnur")
        self.dunkel(g, mx=.03)
        for d in (g, ko):                                           # unten geht sie mit Hals und Schultern
            y_ = d["P"][:, 1]
            h = ss(E[1] - .125, E[1] - .060, y_)
            d["J"] = np.tile([self.K.jh, self.K.jn, self.K.js, 0], (len(y_), 1))
            d["W"] = np.stack([h, (1 - h) * .55, (1 - h) * .45, h * 0], 1)
        self.teile = {"Stoff": g, "Kordel": ko}


class Cap(Hut):
    """Schirmmütze: sechs Bahnen mit Nähten, Knopf, Luftlöcher, gewölbter Schirm mit Steppnähten"""
    vorn, hinten, tief = .046, -.030, .006

    def bau(self):
        def form(rs, hs, t):
            vo = np.clip(np.cos(t), 0, 1)[None] ** 1.5
            rs = rs + .0035 * vo * np.exp(-((hs - .055) / .03) ** 2)        # Front steht etwas auf
            rs = rs - .0011 * np.exp(-(np.abs((t[None] * 3 / np.pi + .0) % 1 - .5) - .5) ** 2 / .0016) * ss(0, .02, rs)
            return rs, hs
        ku = self.kuppel(self.kopf_h + .015, .0052, 2.3, 2.35, h0=-.002, reihen=32, nc=121, form=form, mat="cap")
        nc = 41
        w = np.radians(61)
        ph = np.linspace(-w, w, nc)
        rb = self.an_schale(ph, .002) - .0010
        base = self.welt(rb, ph, np.zeros(nc))
        x = rb * np.sin(ph)
        lang = .073 * np.clip(1 - np.abs(ph / w) ** 2.6, 0, 1) ** .62
        q = np.linspace(0, 1, 12)

        def pkt(a, dh):
            ab = (4.6 * x ** 2 * a ** .8 + .010 * a ** 1.6) * (lang / lang.max())
            return base + self.W * (lang * a)[:, None] + self.X * (x * .05 * a)[:, None] - self.U * (ab - dh)[:, None]
        ob = [pkt(a, .0016 * np.ones(nc)) for a in q]
        ka = [pkt(1., d * np.ones(nc)) + self.W * v for d, v in ((.0012, .0012), (0., .0018), (-.0012, .0012))]
        un = [pkt(a, -.0016 * np.ones(nc)) for a in q[::-1]]
        R = np.stack(ob + ka + un)
        v = np.concatenate([q, [1.01, 1.02, 1.03], 1.05 + q])
        UV = np.stack([np.broadcast_to(x[None], R.shape[:2]), np.stack([lang * min(a, 1.) if a <= 1.03 else lang * (2.05 - a) for a in v])], -1)
        U2 = np.stack([np.broadcast_to((ph / w)[None], R.shape[:2]), np.broadcast_to((lang[None] * (1 - np.minimum(v, 1))[:, None]) if False else np.stack([lang * (1 - min(a, 1.)) if a <= 1.03 else lang * (a - 1.05) * 0 + .5 for a in v]), R.shape[:2])], -1)
        sch = self.gitter(R, UV, U2, zu=False, mat="schirm")
        if (sch["N"][:nc * 8] @ self.U).mean() < 0:
            sch["N"], sch["T"] = -sch["N"], sch["T"][:, ::-1]
        top = self.R[-1, 0]
        kn = self.klotz(top + self.U * .0012, np.stack([self.X, self.W, self.U]), (.0075, .0075, .0034), .85, mat="cap")
        kn["UV2"] = np.full((len(kn["P"]), 2), .083)
        oes = []
        for j in range(6):
            t = (j + .5) * np.pi / 3
            h = .070
            r = self.an_schale(t, h)[0]
            p = self.welt(r + .0002, np.array(t), np.array(h))
            i = np.argmin(np.linalg.norm(ku["P"] - p, axis=1))
            nn = ku["N"][i]
            t1 = norm(np.cross(self.U, nn))
            t2 = np.cross(nn, t1)
            a1 = np.linspace(0, 2 * np.pi, 13)
            oes.append(self.schlauch(ku["P"][i] * 0 + p + (np.cos(a1)[:, None] * t1 + np.sin(a1)[:, None] * t2) * .0026, .0009, 6, mat="naht"))
            lo = self.klotz(p, np.stack([t1, t2, nn]), (.0021, .0021, .0004), .9, mat="naht", nu=10, nv=4)
            lo["C"][:, :3] = .08
            oes.append(lo)
        self.dunkel(ku, mit=(sch,))
        self.dunkel(sch, mx=.05, mit=(ku, dict(P=self.K.P, T=self.K.T)))
        self.teile = {"Kuppel": self.zusammen([ku, kn]), "Schirm": sch, "Oesen": self.zusammen(oes)}


class Helm(Hut):
    """Kletterhelm: Schale mit Rippen und Lüftung, Gummirand, Riemen mit Schloss, Stirnlampe mit Band"""
    vorn, hinten, tief = .046, -.018, .000

    def bau(self):
        H = self.kopf_h + .031
        nc = 145
        th = np.linspace(0, 2 * np.pi, nc)
        rand = lambda t: .010 * np.clip(np.abs(np.sin(t)), 0, 1) ** 4 - .010 * np.clip(-np.cos(t), 0, 1) ** 2 - .002
        tiefe = np.zeros((44, nc))

        def form(rs, hs, t):
            hs = hs + (rand(t)[None]) * ss(.07, 0., hs)
            hint = np.clip(-np.cos(t), 0, 1)[None] ** 2
            rs = rs * (1 + .030 * hint * np.exp(-((hs - .045) / .05) ** 2))
            rs = rs + .0035 * np.clip(np.cos(t), 0, 1)[None] ** 3 * ss(.03, .0, hs)     # kleiner Schild vorn
            x = rs * np.sin(t)[None]
            z = rs * np.cos(t)[None]
            grat = np.exp(-((np.abs(x) - .0) / .017) ** 2) * .0030 + np.exp(-((np.abs(x) - .047) / .010) ** 2) * .0026
            a = ss(.05, .085, hs)
            hs2 = hs + grat * a
            d = np.zeros_like(rs)
            for xm, zm, lx, lz in ((.0245, .042, .0065, .024), (.0245, -.020, .0065, .026), (.0245, -.066, .006, .013)):
                e = (np.abs(np.abs(x) - xm) / lx) ** 3 + (np.abs(z - zm) / lz) ** 3
                d = np.maximum(d, ss(1.25, .65, e) * a)
            for tm, hm in ((1.25, .062), (1.95, .058), (2.55, .052)):   # seitliche Schlitze
                e = (np.abs(np.abs(np.arctan2(np.sin(t), np.cos(t)))[None] - tm) / .17) ** 3 + (np.abs(hs - hm) / .0075) ** 3
                d = np.maximum(d, ss(1.25, .65, e))
            tiefe[:] = d
            return rs - d * .006 * ss(.0, .06, hs), hs2 - d * .006 * a
        ku = self.kuppel(H, .0155, 2.15, 2.25, h0=0., reihen=44, nc=nc, form=form, mat="helm")
        ku["C"][:, :3] = np.clip(1 - tiefe.reshape(-1) * .93, 0, 1)[:, None]
        r0 = lambda t: np.interp(t, th, self.rs[0])
        h0 = lambda t: np.interp(t, th, self.hs[0])
        gu, _ = self.ring([(lambda t, a=a: r0(t) + .0004 + .0021 * math.cos(a), lambda t, a=a: h0(t) + .0026 * math.sin(a)) for a in np.linspace(np.pi, -np.pi, 9)], nc=nc, mat="gummi")
        q = (gu["N"] * (gu["P"] - np.tile(self.welt(r0(th), th, h0(th)), (9, 1)))).sum(1).mean()
        if q < 0:
            gu["N"], gu["T"] = -gu["N"], gu["T"][:, ::-1]
        inn, _ = self.ring([(lambda t: r0(t) - .0010, lambda t: h0(t) + .0005), (lambda t: r0(t) - .0075, lambda t: h0(t) + .0020), (lambda t: self.kopf(t, .012) + .0022, lambda t: h0(t) + .010),
                            (lambda t: self.kopf(t, .03) + .001, lambda t: h0(t) + .03)], nc=nc, mat="gummi", dreh=True)
        inn["C"][:, :3] = .55
        # Riemen
        E = self.E
        ky = self.kinn()
        gur, pla = [], []
        for sx in (1, -1):
            jo = np.array([sx * .0735, E[1] - .058, .058])
            for w in (.92, 2.35):
                t = np.array(sx * w)
                an = self.welt(self.kopf(t % (2 * np.pi), .006) + .004, t, np.array(.004))
                mi = (an + jo) / 2 + np.array([sx * .006, 0, 0])
                p, nn = self.haut_weg([an, mi, jo], 26, .0030)
                gur.append(self.schlauch(p, .0072, 8, mat="gurt", r2=.0010, oben=nn))
            p, nn = self.haut_weg([jo, [sx * .056, E[1] - .088, .072], [sx * .030, ky[1] + .004, ky[2] - .026], [sx * -.004, ky[1] - .003, ky[2] - .020]], 34, .0028)
            gur.append(self.schlauch(p, .0072, 8, mat="gurt", r2=.0010, oben=nn))
            n0 = nn[0]
            t0 = norm(p[1] - p[0])
            pla.append(self.klotz(p[0] + n0 * .0012, np.stack([np.cross(n0, t0), t0, n0]), (.0105, .0085, .0028), .35, mat="plastik"))
            if sx > 0:
                i = 17
                t0 = norm(p[i + 1] - p[i])
                pla.append(self.klotz(p[i] + nn[i] * .0016, np.stack([np.cross(nn[i], t0), t0, nn[i]]), (.0105, .0165, .0036), .35, mat="plastik"))
        # Stirnlampe
        hb = lambda t: .040 - .006 * np.cos(t + np.pi) * 0 + .004 * np.cos(t)
        band, _ = self.ring([(lambda t, d=d, x=x: self.an_schale(t, hb(t) + x) + d, lambda t, x=x: hb(t) + x) for d, x in ((0., -.0115), (.0016, -.0110), (.0019, -.005), (.0019, .005), (.0016, .0110), (0., .0115))], nc=nc, mat="gurtband")
        r = self.an_schale(np.array([0.]), .044)[0]
        fr = self.welt(r, np.array(0.), np.array(.044))
        i = np.argmin(np.linalg.norm(ku["P"] - fr, axis=1))
        vor = norm(self.W * .97 - np.array([0, .16, 0]))
        auf = norm(np.cross(vor, self.X))
        auf = auf if auf[1] > 0 else -auf
        ax = np.stack([self.X, auf, vor])
        m = fr + vor * .0135
        geh = self.klotz(m, ax, (.0300, .0180, .0130), .42, nu=36, nv=20)
        pl = self.klotz(fr + vor * .0015, ax, (.0265, .0145, .0050), .35)
        tast = self.klotz(m + auf * .0178 + self.X * .012, ax, (.0065, .0016, .0045), .5)
        linsen, ringe = [], []
        for x, ra in ((-.0085, .0118), (.0165, .0062)):
            mm = m + self.X * x + vor * .0128
            a1 = np.linspace(0, 2 * np.pi, 29)
            ringe.append(self.schlauch(mm + (np.cos(a1)[:, None] * self.X + np.sin(a1)[:, None] * auf) * ra, .0014, 8, mat="metall"))
            linsen.append(self.klotz(mm - vor * .0004, ax, (ra, ra, .0022), .98, mat="linse", nu=28, nv=10))
            d = linsen[-1]
            q = (d["P"] - mm)
            d["UV"] = np.stack([q @ self.X, q @ auf], 1) / ra * .5 + .5
        self.lampe = m + vor * .02
        self.dunkel(ku, mx=.02, mit=(geh, band))
        self.dunkel(band, mx=.02, mit=(ku, geh))
        self.teile = {"Schale": ku, "Rand": self.zusammen([gu, inn]), "Riemen": self.zusammen(gur), "Plastik": self.zusammen(pla + [pl, tast]),
                      "Lampe": geh, "Lampenband": band, "Ringe": self.zusammen(ringe), "Linse": self.zusammen(linsen)}


HUETE = {"muetze": Muetze, "hut": Wanderhut, "filzhut": Filzhut, "stirnband": Stirnband, "cap": Cap, "kapuze": Kapuze, "helm": Helm}


def brillen(K):
    """Brillen: rund (Metall), eckig (Kunststoff), Sonnenbrille; sitzen auf der Nase, Bügel bis hinter die Ohren"""
    w = Hut.__new__(Hut)
    w.K, w.k = K, 1.0
    E = (K.eye["l"] + K.eye["r"]) / 2
    w.O, w.U = E, np.array([0, 1., 0])
    ex = abs(K.eye["l"][0]) + .0015
    P = K.P
    m = (np.abs(np.abs(P[:, 0]) - ex) < .02) & (np.abs(P[:, 1] - E[1]) < .024)
    zl = P[m, 2].max() + .0045
    nr = P[(np.abs(P[:, 0]) < .003) & (np.abs(P[:, 1] - E[1] + .006) < .003)][:, 2].max() + .0025
    out = {}
    for name, a, b, e, dick, bieg, rahmen, glas in (("rund", .0215, .0205, 1.0, .0011, .10, "brille_metall", "glas"), ("eckig", .0245, .0175, .52, .0019, .12, "brille", "glas"),
                                                     ("sonne", .0275, .0215, .72, .0022, .20, "brille", "sonnenglas")):
        ra, gl = [], []
        y0 = E[1] - .0045
        t = np.linspace(0, 2 * np.pi, 49)
        ca, sa = np.cos(t), np.sin(t)
        f = lambda v: np.sign(v) * np.abs(v) ** e
        for sx in (1, -1):
            def ort(u, v):
                x = sx * (ex + u * a)
                return np.stack([x, y0 + v * b - .0015 * u, zl - bieg * (np.abs(x) - ex * .6).clip(0) ** 1.35 * 2.2 - .06 * (v * b + b)], -1)
            ra.append(w.schlauch(ort(f(ca), f(sa)), dick, 8, mat=rahmen))
            q = np.linspace(0, 1, 6)
            G = np.stack([ort(f(ca) * k_, f(sa) * k_) + [0, 0, .0012 * (1 - k_ ** 2)] for k_ in q])
            gl.append(w.gitter(G, np.zeros(G.shape[:2] + (2,)), mat=glas, aussen=[0, E[1], 0]))
            # Bügel: vom Scharnier zum Ohr, dann nach unten
            h = ort(np.array([1.02]), np.array([.35]))[0]
            wp = np.array([h, h + [sx * .0045, .0005, -.006], [sx * .0785, E[1] + .004, .072], [sx * .0785, E[1] + .002, .040], [sx * .0745, E[1] - .010, .024], [sx * .0725, E[1] - .024, .020]])
            s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(wp, axis=0), axis=1))])
            from scipy.interpolate import PchipInterpolator
            p = PchipInterpolator(s, wp)(np.linspace(0, s[-1], 34))
            ra.append(w.schlauch(p, dick * (1.0 if rahmen == "brille_metall" else 1.5), 8, mat=rahmen, r2=dick * .8, oben=np.tile([sx, 0, 0.], (34, 1))))
        x0 = ex - a * (.96 if e < 1 else .92)
        br = np.array([[x0, y0 + b * .25, zl - .001], [x0 * .5, y0 + b * .42, max(nr, zl)], [0, y0 + b * .46, max(nr, zl) + .0008], [-x0 * .5, y0 + b * .42, max(nr, zl)], [-x0, y0 + b * .25, zl - .001]])
        ra.append(w.schlauch(br, dick, 8, mat=rahmen))
        for sx in (1, -1):                                          # Nasenpads
            ra.append(w.klotz([sx * (x0 - .0015), y0 - b * .15, zl - .006], np.eye(3), (.0018, .0045, .0030), .8, mat=rahmen, nu=10, nv=6))
        out[name + "_Gestell"] = w.zusammen(ra)
        out[name + "_Glas"] = w.zusammen(gl)
    return out
