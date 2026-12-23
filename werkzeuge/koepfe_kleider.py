#!/usr/bin/env python3
"""Kleider und Rucksack der Spielfigur (Teil von koepfe_paket.py), Besitzer 22.12.2026, PROBESTÜCK Frau und Mann schlank.
Jacke (lang) und Shirt (Sommer, kurze Ärmel), Wanderhose, Wanderschuhe, Rucksack mit Trägern, Brust- und Hüftgurt: aus der
Körperform gerechnet, jedes Kleidungsstück ist EIN Netz über die Gelenke hinweg (keine Lücken an Knie und Ellbogen).
UV / UV2.x = Ort in Ruhe (m) für den Stoff-Shader (dreiseitig), UV2.y = Teil (1 Jacke, 2 Hose, 3 Shirt), COLOR.rgb = Verdeckung."""
import math

import numpy as np
from scipy import ndimage, sparse
from scipy.interpolate import PchipInterpolator
from scipy.spatial import cKDTree

import menschen_paket as M
from koepfe_paket import ao, strahlen, tri9, verfeinern, quads_tris


def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def norm(v):
    return v / np.maximum(1e-9, np.linalg.norm(v, axis=-1, keepdims=True))


def schneiden(P, T, s, extra):
    """Dreiecke, wo s > 0; am Rand genau geschnitten. extra: Liste von Feldern je Ecke"""
    pos = s > 0
    n = pos[T].sum(1)
    neu, li, lj, lt = {}, [], [], []
    m = len(P)

    def kante(a, b):
        k = (a, b) if a < b else (b, a)
        if k not in neu:
            neu[k] = m + len(li)
            t = s[k[0]] / (s[k[0]] - s[k[1]])
            li.append(k[0]); lj.append(k[1]); lt.append(t)
        return neu[k]
    out = [T[n == 3]]
    rest = []
    for tri in T[(n == 1) | (n == 2)]:
        a, b, c = tri
        while not (pos[a] != pos[b] and pos[a] != pos[c]):
            a, b, c = b, c, a
        x, y = kante(a, b), kante(a, c)
        if pos[a]:
            rest.append((a, x, y))
        else:
            rest += [(x, b, c), (x, c, y)]
    if rest:
        out.append(np.array(rest))
    T = np.vstack(out)
    li, lj, lt = np.array(li, int), np.array(lj, int), np.array(lt)

    def mix(A):
        if len(li) == 0:
            return A
        t = lt.reshape((-1,) + (1,) * (A.ndim - 1))
        return np.concatenate([A, A[li] * (1 - t) + A[lj] * t])
    P2, ex = mix(P), [mix(e) for e in extra]
    use, inv = np.unique(T, return_inverse=True)
    return P2[use], inv.reshape(-1, 3), [e[use] for e in ex]


def raender(T):
    """geschlossene Randlinien (Listen von Ecken)"""
    e = np.vstack([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]])
    k = np.sort(e, 1)
    _, i, c = np.unique(k, axis=0, return_index=True, return_counts=True)
    nx = {int(a): int(b) for a, b in e[i[c == 1]]}
    out = []
    while nx:
        a, b = nx.popitem()
        l = [a, b]
        while l[-1] in nx:
            l.append(nx.pop(l[-1]))
        if len(l) > 12:
            out.append(l[:-1] if l[0] == l[-1] else l)
    return out


def treffer(r, mx):
    """Strahlen ins Leere: Abstand der Nachbarn nehmen"""
    gut = r < mx
    if gut.all() or not gut.any():
        return r
    i = np.arange(len(r))
    return np.interp(i, i[gut], r[gut])


class Kleider:
    def __init__(self, K):
        self.K = K
        self.c = c = K.c
        self.k = K.k
        self.b = {n: b["head"] for n, b in c["bones"].items()}
        self.V, self.W = c["V"], c["W"]
        self.J = c["jidx"]
        self.werk = __import__("koepfe_huete").Hut.__new__(__import__("koepfe_huete").Hut)       # nur die Bau-Helfer (schlauch, klotz)
        self.werk.K = K
        self.werk.O, self.werk.U = np.array([0, 1.2, 0]), np.array([0, 1., 0])
        self.teile = {}
        self.netz = {}
        faces = [f for f in c["body_f"] if len(f) == 4]
        self.F = np.array([[v for v, _ in f] for f in faces])

    def w(self, *namen):
        """Gewichtssumme je Körper-Ecke"""
        return sum(self.W[:, self.J[n + s]] for n in namen for s in (("",) if n + "" in self.J else ("_l", "_r")))

    def feines(self, maske):
        """verfeinertes Netz des Körpers im Bereich der Maske"""
        F = self.F[maske[self.F].any(1)]
        vs, loc = np.unique(F, return_inverse=True)
        loc = loc.reshape(F.shape)
        Mx, Q, _ = verfeinern(loc, np.zeros(F.shape + (2,)))
        P = Mx @ self.V[vs]
        T = quads_tris(Q)
        N = M.normals(P, T)
        n = len(P)
        e = np.vstack([Q[:, [0, 1]], Q[:, [1, 2]], Q[:, [2, 3]], Q[:, [3, 0]]])
        A = sparse.csr_matrix((np.ones(len(e) * 2), (np.concatenate([e[:, 0], e[:, 1]]), np.concatenate([e[:, 1], e[:, 0]]))), (n, n))
        A.data[:] = 1
        L = sparse.diags(1 / np.asarray(A.sum(1)).ravel()) @ A
        return P, N, T, Mx @ self.W[vs], L, lambda x: Mx @ x[vs]

    def falten(self, P, a, b, seed, n, ab, sig, hoehe, vorn=None):
        """Stauchfalten rund um ein Glied von a nach b (Orte in m entlang a->b): schräge, nicht umlaufende Wülste"""
        ax = norm(b - a)
        h = np.cross(ax, [0, 0, 1.])
        h = norm(h)
        g = np.cross(ax, h)
        q = P - a
        t = q @ ax
        ph = np.arctan2(q @ g, q @ h)
        rng = np.random.default_rng(seed)
        f = np.zeros(len(P))
        for i in range(n):
            ti = ab[0] + (ab[1] - ab[0]) * (i + rng.uniform(.2, .8)) / n
            p0 = rng.uniform(-np.pi, np.pi) if vorn is None else vorn + rng.normal(0, .6)
            br = rng.uniform(.9, 1.9)
            d = np.arctan2(np.sin(ph - p0), np.cos(ph - p0))
            sch = rng.uniform(-.014, .014)
            f += rng.uniform(.6, 1.0) * np.exp(-((t - ti - sch * d) / sig) ** 2) * np.exp(-(d / br) ** 2)
        return hoehe * (f - .35)

    def fertig(self, name, P, T, Wt, art, mx=.045):
        """Netz ablegen: Normalen, Gewichte, Verdeckung"""
        N = M.normals(P, T)
        t9 = tri9(P, T)
        self.netz[name] = dict(P=P, N=N, T=T, W=Wt, t9=t9, baum=cKDTree(P))
        o = np.clip(ao(t9, P, N, 32, mx) * 1.1, 0, 1)
        self.teile[name] = self._teil(P, N, T, Wt, art, o)

    def _teil(self, P, N, T, Wt, art, o):
        top = np.argsort(-Wt, 1)[:, :4]
        tw = np.take_along_axis(Wt, top, 1)
        tw = tw / np.maximum(1e-9, tw.sum(1))[:, None]
        C = np.ones((len(P), 4))
        C[:, :3] = o[:, None]
        return self.K.starr(P, N, T, uv=P[:, :2], uv2=np.stack([P[:, 2], np.full(len(P), art)], 1), C=C, mat="kleid", J=top, W=tw)

    def mit(self, d, name, hart=None):
        """Anbauteil: Gewichte vom Kleidungsstück darunter (oder ganz an einem Knochen)"""
        n = len(d["P"])
        if hart:
            # überall dieselbe Mischung: bleibt starr, geht aber mit, wenn sich der Rücken krümmt
            d["J"] = np.tile([self.J[b] for b in hart] + [0] * (4 - len(hart)), (n, 1))
            d["W"] = np.tile([1. / len(hart)] * len(hart) + [0.] * (4 - len(hart)), (n, 1))
            return d
        g = self.netz[name]
        ds, i = g["baum"].query(d["P"], 4)
        w = 1 / (ds + .004) ** 2
        w /= w.sum(1)[:, None]
        Wt = (g["W"][i] * w[..., None]).sum(1)
        top = np.argsort(-Wt, 1)[:, :4]
        tw = np.take_along_axis(Wt, top, 1)
        d["J"], d["W"] = top, tw / tw.sum(1)[:, None]
        return d

    def auf(self, name, o, d):
        """Strahlen auf ein Kleidungsstück -> Punkte und Normalen"""
        g = self.netz[name]
        d = norm(np.broadcast_to(np.asarray(d, float), np.shape(o)).copy())
        r = treffer(strahlen(g["t9"], np.asarray(o, float), d, 1.), .99)
        p = o + d * r[:, None]
        _, i = g["baum"].query(p, 5)
        n = norm(g["N"][i].mean(1))
        return p, n

    def an(self, name, wp, n, ab):
        """glatter Weg durch Punkte, der im Abstand ab (m, Zahl oder Feld) auf dem Kleidungsstück liegt"""
        g = self.netz[name]
        wp = np.asarray(wp, float)
        q = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(wp, axis=0), axis=1))])
        P = PchipInterpolator(q / q[-1], wp)(np.linspace(0, 1, n))
        ab = np.broadcast_to(ab, (n,))
        for r_ in range(40):
            ds, i = g["baum"].query(P, 6)
            w = 1 / (ds + .003) ** 2
            w /= w.sum(1)[:, None]
            nn = norm((g["N"][i] * w[..., None]).sum(1))
            a = ((P - (g["P"][i] * w[..., None]).sum(1)) * nn).sum(1)
            zu = ab - a
            P = P + nn * np.where(zu > 0, zu, np.clip(zu, -.004, 0))[:, None]
            if r_ < 39:
                P[1:-1] = P[1:-1] * .4 + (P[:-2] + P[2:]) * .3
        nn = np.stack([ndimage.gaussian_filter1d(nn[:, i], 2.5, mode="nearest") for i in range(3)], 1)
        return P, norm(nn)

    def gurt(self, P, N, breit, dick, mat, ns=10):
        """Band mit veränderlicher Breite / Dicke entlang von Punkten"""
        n = len(P)
        breit, dick = np.broadcast_to(breit, (n,)), np.broadcast_to(dick, (n,))
        t = norm(np.gradient(P, axis=0))
        N = norm(N - t * (N * t).sum(1)[:, None])
        B = np.cross(t, N)
        a = np.linspace(0, 2 * np.pi, ns * 2 + 1)
        ca, sa = np.cos(a), np.sin(a)
        ca, sa = np.sign(ca) * np.abs(ca) ** .45, np.sign(sa) * np.abs(sa) ** .8
        R = P[:, None] + B[:, None] * (ca[None] * breit[:, None])[..., None] + N[:, None] * (sa[None] * dick[:, None])[..., None]
        weg = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
        UV = np.stack([ca[None] * breit[:, None], np.repeat(weg[:, None], len(a), 1)], -1)
        # Enden schliessen
        R = np.concatenate([np.repeat(P[:1, None], len(a), 1), R, np.repeat(P[-1:, None], len(a), 1)])
        UV = np.concatenate([UV[:1], UV, UV[-1:]])
        g = self.werk.gitter(R, UV, mat=mat, aussen=P.mean(0))
        if (g["N"] * (g["P"] - np.repeat(np.concatenate([P[:1], P, P[-1:]]), len(a), 0))).sum(1).mean() < 0:
            g["N"], g["T"] = -g["N"], g["T"][:, ::-1]
        return g

    def flicken(self, name, mitte, ex, ey, ri, bx, by, hoch, mat, nx=17, ny=17, rund=.25, form=None):
        """aufgesetzte Tasche: Rechteck (bx x by) in Richtung ri auf den Stoff gelegt, hoch = Dicke"""
        u, v = np.meshgrid(np.linspace(-1, 1, nx), np.linspace(-1, 1, ny))
        if form is not None:
            u, v = form(u, v)
        # Ecken runden
        l = np.maximum(np.abs(u), np.abs(v))
        ex, ey, ri = np.asarray(ex), np.asarray(ey), np.asarray(ri)
        w_ = (u * bx / .088)[..., None]                            # rund ums Glied gelegt
        d_ = ri * np.cos(w_) - ex * np.sin(w_)
        o = np.asarray(mitte) + ey * (v * by)[..., None] - d_ * .16
        p, n = self.auf(name, o.reshape(-1, 3), d_.reshape(-1, 3))
        p, n = p.reshape(ny, nx, 3), n.reshape(ny, nx, 3)
        for i in range(3):
            p[..., i] = ndimage.gaussian_filter(p[..., i], .8, mode="nearest")
        h = hoch * ss(1.0, .86, l) + .0006
        h = np.where(l > .999, -.003, h)
        R = p + n * h[..., None]
        UV = np.stack([u * bx, v * by], -1)
        d = self.werk.gitter(R, UV, zu=False, mat=mat, aussen=np.asarray(mitte) + np.asarray(ri) * .3)
        return self.mit(d, name)

    def saum(self, name, linie, r=.0028, mat="kleid2", innen=.014):
        """umgenähter Rand: Wulst entlang der Randlinie, dazu ein Streifen nach innen (kein Blick auf die offene Kante)"""
        g = self.netz[name]
        P = g["P"][linie]
        for _ in range(4):
            P = (P * 2 + np.roll(P, 1, 0) + np.roll(P, -1, 0)) / 4
        N = norm(g["N"][linie])
        P = np.vstack([P, P[:1]])
        N = np.vstack([N, N[:1]])
        a = np.linspace(0, 2 * np.pi, 7)
        t = norm(np.roll(P[:-1], -1, 0) - np.roll(P[:-1], 1, 0))
        t = np.vstack([t, t[:1]])
        B = np.cross(t, N)
        R = np.stack([P + N * (r * math.cos(x)) + B * (r * 1.7 * math.sin(x)) for x in a])
        m = P[:-1].mean(0)
        d1 = self.werk.gitter(R, np.zeros(R.shape[:2] + (2,)), mat=mat, aussen=m)
        q = (d1["N"] * (d1["P"] - np.tile(P, (7, 1)))).sum(1).mean()
        if q < 0:
            d1["N"], d1["T"] = -d1["N"], d1["T"][:, ::-1]
        R2 = np.stack([P, P + (m - P) * (innen / np.linalg.norm(P - m, axis=1).mean())])
        d2 = self.werk.gitter(R2, np.zeros(R2.shape[:2] + (2,)), mat=mat, aussen=m)
        d2["C"][:, :3] = .25
        return [self.mit(d1, name), self.mit(d2, name)]

    # ------------------------------------------------------------------------------------------------ Oberteil
    def oberteil(self, name, kurz, lang=False, regen=False, ohne=False):
        """kurz: dünner Stoff (Shirt; lang = mit langen Ärmeln), sonst Jacke; regen: Regenjacke; ohne: Weste ohne Ärmel"""
        b, k = self.b, self.k
        art = 3 if kurz else 5 if regen else 6 if ohne else 1
        dom = {n: self.w(n) for n in ("upperarm", "lowerarm", "clavicle")}
        hand = self.w("hand") + sum(self.W[:, i] for n, i in self.J.items() if n.startswith(("thumb_", "index_", "middle_", "ring_", "pinky_")) and not "leaf" in n)
        rumpf = self.w("pelvis") + self.w("spine_01") + self.w("spine_02") + self.w("spine_03") + self.w("neck_01") + self.w("thigh")
        arm = dom["upperarm"] + dom["lowerarm"] + dom["clavicle"] + hand
        y = self.V[:, 1]
        ysaum = b["pelvis"][1] - (.040 if kurz else .080 if regen else .045 if ohne else .062) * k
        maske = ((rumpf + arm) > .5) & ((y > ysaum - .05) | (arm > .5)) & (y < b["neck_01"][1] + .09 * k)
        # Finger weg: nur bis kurz nach dem Handgelenk
        for s in "lr":
            e, h = b["lowerarm_" + s], b["hand_" + s]
            ax = norm(h - e)
            maske &= ~(((self.V - h) @ ax > .035) & (np.sign(self.V[:, 0]) == np.sign(h[0])) & (arm > .5))
        P, N, T, W, L, hol = self.feines(maske)
        P0 = P.copy()
        brust = ss(.03, .055, P[:, 2]) * ss(b["spine_02"][1] - .03, b["spine_02"][1] + .03, P[:, 1]) * ss(b["neck_01"][1] - .03, b["neck_01"][1] - .09, P[:, 1]) * ss(.30, .10, hol(arm))
        for i in range(170):                                      # der Stoff liegt über der Brust glatt, nichts drückt durch
            P = P + (L @ P - P) * (.6 * brust)[:, None]
        N = M.normals(P, T)
        armv = np.clip(hol(arm), 0, 1)
        unt = np.clip(hol(dom["lowerarm"] + hand), 0, 1)
        n0, ax_n = b["neck_01"], norm(b["Head"] - b["neck_01"])
        luft = (.0085 if not kurz else .0055) + (.004 if not kurz else .002) * (1 - armv)
        if kurz:                                                  # über dem Hosenbund genug Platz für die Hose darunter
            luft = luft + .0125 * ss(b["pelvis"][1] + .135 * k, b["pelvis"][1] + .075 * k, P[:, 1]) * (1 - armv)
        if regen:
            luft = luft + .0035 + .004 * ss(b["spine_02"][1], ysaum, P[:, 1]) * (1 - armv)
        if ohne:                                                  # über dem Pulli
            luft = luft + .0085 + .0170 * ss(b["pelvis"][1] + .150 * k, b["pelvis"][1] + .080 * k, P[:, 1]) * (1 - armv)
        Q = P + N * luft[:, None]
        for i in range(46 if not kurz else 26):
            Q = L @ Q
            f = luft - ((Q - P) * N).sum(1)
            Q = Q + N * np.clip(f, 0, None)[:, None]
        # Rumpf hängt von der Brust gerade hinunter (nicht hauteng in der Taille)
        ys = np.linspace(ysaum - .03, b["spine_03"][1] + .055 * k, 34)
        th = np.linspace(-np.pi, np.pi, 49)
        body9 = tri9(self.V, quads_tris(self.F[(rumpf[self.F] > .5).all(1)]))
        H = np.zeros((len(ys), len(th)))
        cz = .012
        for i, yy in enumerate(ys):
            d = np.stack([np.sin(th), np.zeros_like(th), np.cos(th)], 1)
            H[i] = np.clip(.40 - strahlen(body9, np.array([0, yy, cz]) + d * .40, -d, .40), 0, .23)
        vorn = ss(1.35, .95, np.abs(th))[None]                      # Stoff spannt vorn über die Brust hinweg
        H = H * (1 - vorn) + ndimage.grey_closing(H, (1, 13), mode=("nearest", "wrap")) * vorn
        H = ndimage.gaussian_filter(H, (1, 1.2), mode=("nearest", "wrap"))
        G = H.copy()
        for i in range(len(ys) - 2, -1, -1):
            G[i] = np.maximum(H[i], G[i + 1] - (ys[i + 1] - ys[i]) * (.24 if not kurz else .30) * (.45 if regen else 1))
        G = ndimage.gaussian_filter(G, (1.5, 1.5), mode=("nearest", "wrap"))
        r = np.hypot(Q[:, 0], Q[:, 2] - cz)
        ph = np.arctan2(Q[:, 0], Q[:, 2] - cz)
        soll = ndimage.map_coordinates(G, [(Q[:, 1] - ys[0]) / (ys[1] - ys[0]), (ph + np.pi) / (2 * np.pi) * 48], order=1, mode="nearest") + luft * .9
        zu = np.clip(soll - r, 0, .06) * ss(.30, .05, armv) * ss(ys[-1] + .01, ys[-1] - .05, Q[:, 1])
        Q[:, 0] += np.sin(ph) * zu
        Q[:, 2] += np.cos(ph) * zu
        for i in range(6):
            Q = Q * .5 + (L @ Q) * .5
        # Ärmel: weiter am Unterarm, am Bündchen enger
        F_ = np.zeros(len(Q))
        for s in "lr":
            sh, e, h = b["upperarm_" + s], b["lowerarm_" + s], b["hand_" + s]
            sd = np.sign(P[:, 0]) == np.sign(h[0])
            for a, z, r0, r1 in ((e, h, .0475, .0385), (sh, e, .054, .0480)):
                ax = z - a
                ln = np.linalg.norm(ax)
                ax = ax / ln
                t = (Q - a) @ ax / ln
                foot = a + np.clip(t, 0, 1)[:, None] * ax * ln
                dv = Q - foot
                rr = np.linalg.norm(dv, axis=1)
                g = (r0 + (r1 - r0) * np.clip(t, 0, 1)) * k * (1 if not kurz else .98 if not lang else .84) * (1.09 if regen else 1)
                m = sd * ss(.55, .9, unt if a is e else armv) * ss(-.12, .12, t) * ss(1.15, .98, t)
                if a is sh:
                    m = m * ss(.25, .55, t)
                Q = Q + dv / np.maximum(rr, 1e-6)[:, None] * (np.clip(g - rr, 0, .03) * m)[:, None]
            if not kurz or lang:
                F_ += sd * armv * self.falten(Q, sh, e, 3, 7, (.13, .26), .0105, .0050, None)
                F_ += sd * ss(.4, .8, unt) * self.falten(Q, e, h, 5, 8, (.0, .20), .0100, .0042, None)
            else:
                F_ += sd * armv * self.falten(Q, sh, e, 3, 4, (.03, .16), .011, .0025, None)
        ru = ss(.35, .05, armv)
        yq = Q[:, 1]
        F_ += ru * ss(b["spine_02"][1], ysaum, yq) * (.0028 * np.sin(ph * 7 + 1.3 * np.sin(yq * 21)) + .0016 * np.sin(ph * 13 + 2 + yq * 9))
        for i, (x0, y0, w0) in enumerate(((.13, 1.30, .9), (-.13, 1.29, -.9), (.12, 1.16, .5), (-.11, 1.14, -.5), (.09, 1.05, .25), (-.10, 1.04, -.3))):   # Zugfalten
            for zz in (1, -1):
                q = (yq - y0 * k) - w0 * (Q[:, 0] - x0) * zz * .6
                F_ += ru * (np.sign(Q[:, 2] - cz) == zz) * .0032 * np.exp(-(q / .009) ** 2) * np.exp(-((Q[:, 0] - x0) / .055) ** 2)
        if ohne:                                                  # gesteppte Querkammern
            F_ = F_ * .35 + ru * .0065 * (np.abs(np.sin((yq - ysaum) * np.pi / .052)) ** .6 - .55)
        F_ = np.clip(F_, -.0035, .008)
        N2 = M.normals(Q, T)
        Q = Q + N2 * F_[:, None]
        Q = Q + N * np.clip(.0045 - ((Q - P) * N).sum(1), 0, None)[:, None]
        # Schnitt: Saum, Hals, Ärmel
        s = np.where(armv > .6, 1., P0[:, 1] - ysaum - .006 * np.cos(np.arctan2(P0[:, 0], P0[:, 2])) * (1 if not kurz else 0))
        hals = (.030 if not kurz else .004) * k
        s = np.minimum(s, hals - (P0 - n0) @ ax_n + (0 if not kurz else -.30 * np.clip(P0[:, 2] - n0[2], 0, .1)))
        for sx in "lr":
            sh, e, h = b["upperarm_" + sx], b["lowerarm_" + sx], b["hand_" + sx]
            sd = (np.sign(P0[:, 0]) == np.sign(h[0])) & (armv > .5)
            if ohne:
                s = np.where(np.sign(P0[:, 0]) == np.sign(h[0]), np.minimum(s, np.where(P0[:, 1] > sh[1] - .22 * k, (.62 - armv) * .055, np.where(armv > .3, -1., 1.))), s)
            elif not kurz or lang:
                s = np.where(sd & (unt > .3), np.minimum(s, .006 - (P0 - h) @ norm(h - e)), s)
            else:
                s = np.where(sd, np.minimum(s, .155 * k - (P0 - sh) @ norm(e - sh)), s)
        Q, T, (W, P0) = schneiden(Q, T, s, [W, P0])
        self.fertig(name, Q, T, W, art)
        rl = raender(T)
        sau = []
        self.hals = None
        for l in rl:
            m = Q[l].mean(0)
            if abs(m[0]) < .03 and m[1] > b["spine_03"][1]:
                if not kurz:
                    self.hals = l
                else:
                    sau += self.saum(name, l, .0042, "kleid2", .010)
                continue
            sau += self.saum(name, l, .0034 if not kurz else .0022, "kleid2" if not kurz else "kleid", .020)
        self.teile[name + "_Saum"] = self.werk.zusammen(sau)
        if kurz:
            return
        # Bündchen mit Lasche
        zub = []
        for sx in ("lr" if not ohne else ""):
            e, h = b["lowerarm_" + sx], b["hand_" + sx]
            ax = norm(h - e)
            q1 = norm(np.cross(ax, [0, 0, 1.]))
            q2 = np.cross(ax, q1)
            a = np.linspace(0, 2 * np.pi, 33)
            for t, br in ((-.020, .011),):
                o = h + ax * t + (np.cos(a)[:, None] * q1 + np.sin(a)[:, None] * q2) * .12
                p, n = self.auf(name, o, -(np.cos(a)[:, None] * q1 + np.sin(a)[:, None] * q2))
                p = np.stack([ndimage.gaussian_filter1d(p[:-1, i], 1.5, mode="wrap") for i in range(3)], 1)
                p = np.vstack([p, p[:1]])
                zub.append(self.mit(self.gurt(p + n * .0008, n, br, .0016, "kleid2", 6), name))
        # Reissverschluss vorn, Blende, Schieber; Taschen
        yo = Q[self.hals][np.argmax(Q[self.hals][:, 2])][1]
        yy = np.linspace(ysaum + .012, yo - .002, 60)
        p, n = self.auf(name, np.stack([np.zeros(60), yy, np.full(60, .4)], 1), [0, 0, -1.])
        p[:, 0] = 0
        for sx in (-.012, -.006, .006, .012):                      # nirgends im Stoff versunken (Tal zwischen Falten / Brust)
            p[:, 2] = np.maximum(p[:, 2], self.auf(name, np.stack([np.full(60, sx), yy, np.full(60, .4)], 1), [0, 0, -1.])[0][:, 2])
        p[:, 2] = np.maximum(ndimage.gaussian_filter1d(p[:, 2], 2.5, mode="nearest"), ndimage.gaussian_filter1d(p[:, 2], .8, mode="nearest"))
        n[:, 0] = 0
        self.zip_oben = p[-1]
        zub.append(self.mit(self.gurt(p - n * .0004, n, .0115, .0018, "kleid2", 6), name))
        zp = [self.mit(self.gurt(p + n * .0014, n, .0030, .0012, "reiss", 5), name)]
        for sx in (1, -1):                                      # Taschen schräg
            wp = [[sx * .120, b["spine_01"][1] + .055 * k, .4], [sx * .098, b["spine_01"][1] - .075 * k, .4]]
            o = np.linspace(wp[0], wp[1], 26)
            p2, n2 = self.auf(name, o, [0, 0, -1.])
            p2 = np.stack([ndimage.gaussian_filter1d(p2[:, i], 1.5, mode="nearest") for i in range(3)], 1)
            zub.append(self.mit(self.gurt(p2 - n2 * .0004, n2, .0085, .0016, "kleid2", 6), name))
            zp.append(self.mit(self.gurt(p2 + n2 * .0010, n2, .0024, .0010, "reiss", 5), name))
        o = np.linspace([.050, b["spine_03"][1] + .022 * k, .4], [.118, b["spine_03"][1] + .030 * k, .4], 22)      # Brusttasche
        p2, n2 = self.auf(name, o, [0, 0, -1.])
        zub.append(self.mit(self.gurt(p2 - n2 * .0004, n2, .0075, .0015, "kleid2", 6), name))
        zp.append(self.mit(self.gurt(p2 + n2 * .0009, n2, .0022, .0010, "reiss", 5), name))
        self.teile[name + "_Blende"] = self.werk.zusammen(zub)
        self.teile[name + "_Zip"] = self.werk.zusammen(zp)
        self.kragen(name, ax_n, n0, art)
        if regen:
            self.kapuze_hinten(name)

    def kragen(self, name, ax, n0, art=1):
        """Stehkragen, wächst aus dem Halsrand der Jacke"""
        g = self.netz[name]
        k = self.k
        P = g["P"][self.hals]
        v = P - n0
        X = np.array([1., 0, 0])
        Z = np.cross(X, ax)
        Z = Z if Z[2] > 0 else -Z
        w = np.arctan2(v @ X, v @ Z)
        o = np.argsort(w)
        t = np.linspace(-np.pi, np.pi, 81)
        nn = v - (v @ ax)[:, None] * ax
        r0 = np.interp(t, w[o], np.linalg.norm(nn, axis=1)[o], period=2 * np.pi)
        h0 = np.interp(t, w[o], (v @ ax)[o], period=2 * np.pi)
        r0, h0 = [ndimage.gaussian_filter1d(q[:-1], 1.5, mode="wrap")[list(range(80)) + [0]] for q in (r0, h0)]
        d = np.sin(t)[:, None] * X + np.cos(t)[:, None] * Z

        def hals(h):
            q = np.clip(.25 - strahlen(self.K.t9, n0 + ax * h + d * .25, -d, .25), .035, .085)
            A = np.stack([np.ones_like(t)] + [f(i * t) for i in (1, 2, 3) for f in (np.cos, np.sin)], 1)
            return A @ np.linalg.lstsq(A, q, rcond=None)[0]
        ro = hals(.045 * k) + .0125
        ho = (.058 - .020 * np.clip(np.cos(t), 0, 1) ** 2) * k
        R = []
        for a, dr in ((-.38, -.0030), (.0, .0014), (.25, 0), (.5, 0), (.75, 0), (.94, 0), (1.03, -.0018), (1.03, -.0045), (.92, -.0062), (.6, -.0065), (.2, -.0065)):
            q = np.clip(a, 0, 1)
            r = r0 * (1 - ss(0, .75, q)) + ro * ss(0, .75, q) + dr
            h = h0 + (ho - h0) * a
            R.append(n0 + ax * h[:, None] + d * r[:, None])
        R = np.array(R)
        U = np.stack([R[..., 0], R[..., 1]], -1)
        G = self.werk.gitter(R, U, np.stack([R[..., 2], np.full(R.shape[:2], float(art))], -1), mat="kleid", aussen=n0)
        if (G["N"][81 * 3:81 * 5] * np.tile(d, (2, 1))).sum(1).mean() < 0:
            G["N"], G["T"] = -G["N"], G["T"][:, ::-1]
        i = np.arange(11).repeat(81)
        G["C"][:, :3] = np.array([.8, .85, .95, 1, 1, 1, .9, .7, .5, .35, .25])[i][:, None]
        wk = np.array([.0, .12, .25, .4, .5, .55, .55, .55, .5, .4, .2])[i]
        G["J"] = np.tile([self.J["neck_01"], self.J["spine_03"], 0, 0], (len(G["P"]), 1))
        G["W"] = np.stack([wk, 1 - wk, wk * 0, wk * 0], 1)
        vo = R[1:7, 40]                                            # Reissverschluss am Kragen weiter
        P2 = np.stack([np.interp(np.linspace(0, 5, 18), np.arange(6), vo[:, i]) for i in range(3)], 1)
        nz = np.tile(d[40], (18, 1))
        z1 = self.gurt(P2 + nz * .0004, nz, .0105, .0016, "kleid2", 6)
        z2 = self.gurt(P2 + nz * .0020, nz, .0030, .0012, "reiss", 5)
        sch = self.werk.klotz(P2[-2] + nz[0] * .005, np.stack([X, ax, d[40]]), (.0034, .0085, .0016), .5, mat="metall", nu=12, nv=6)
        for q in (z1, z2, sch):
            h = np.clip((q["P"] - n0) @ ax / (.05 * k), 0, 1) * .5
            q["J"] = np.tile([self.J["neck_01"], self.J["spine_03"], 0, 0], (len(q["P"]), 1))
            q["W"] = np.stack([h, 1 - h, h * 0, h * 0], 1)
        self.teile[name + "_Kragen"] = G
        self.teile[name + "_Blende"] = self.werk.zusammen([self.teile[name + "_Blende"], z1])
        self.teile[name + "_Zip"] = self.werk.zusammen([self.teile[name + "_Zip"], z2, sch])

    def kapuze_hinten(self, name):
        """die Kapuze der Regenjacke liegt hinten im Nacken"""
        n0 = self.b["neck_01"]
        k = self.k
        o = np.array([0, n0[1] + .012 * k, n0[2] - .30])
        p, n = self.auf(name, np.array([o] * 3) - [0, .05 * k, 0], [0, 0, 1.])
        c = p[0] + np.array([0, .035 * k, -.006])
        a = np.linspace(0, 2 * np.pi, 57)
        R = []
        for t in np.linspace(0, 1, 20):
            w = np.pi * t
            y = .058 * np.cos(w) - .020 * np.sin(w)
            r = np.sin(w) ** .7
            x = np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .85 * .104 * r * (1 - .22 * t)
            z = np.sin(a) * .036 * r * (1.05 - .3 * t) + .012 * np.cos(w)
            f = .0035 * np.sin(5 * a + 7 * t) * r + .003 * np.sin(t * 16) * r
            z = z - np.abs(x) * .10 + f + (np.abs(x) / .104) ** 2 * .050
            R.append(c + np.stack([x, np.full(57, y) + .012 * (np.abs(x) / .104) ** 2, z], 1) * k)
        R = np.array(R)
        g = self.werk.gitter(R, np.stack([R[..., 0], R[..., 1]], -1), np.stack([R[..., 2], np.full(R.shape[:2], 7.)], -1), mat="kleid", aussen=c)
        self.werk.dunkel(g, mx=.03, mit=(dict(P=self.netz[name]["P"], T=self.netz[name]["T"]),))
        self.teile[name + "_Haube"] = self.mit(g, None, ("spine_03", "neck_01"))

    def arme(self):
        """nackte Arme fürs Shirt (Haut)"""
        a = self.w("upperarm") + self.w("lowerarm") + self.w("clavicle") + self.w("hand")
        P, N, T, W, L, hol = self.feines(a > .35)
        s = np.ones(len(P))
        for x in "lr":
            sh, e, h = self.b["upperarm_" + x], self.b["lowerarm_" + x], self.b["hand_" + x]
            sd = np.sign(P[:, 0]) == np.sign(h[0])
            s = np.where(sd, np.minimum((P - sh) @ norm(e - sh) - .09 * self.k, .022 - (P - h) @ norm(h - e)), s)
        s = np.minimum(s, hol(a) - .5)
        P, T, (N, W) = schneiden(P, T, s, [N, W])
        d = self._teil(P, norm(N), T, W, 0, np.clip(ao(tri9(P, T), P, norm(N), 24, .04) * 1.1, 0, 1))
        d["mat"] = "kopf_haut"
        d["C"][:, 3] = .5
        self.teile["Shirt_Arme"] = d

    # ------------------------------------------------------------------------------------------------ Hose
    def hose(self, name="Hose", kurz=False):
        b, k = self.b, self.k
        bein = self.w("thigh") + self.w("calf") + self.w("foot")
        m = bein + self.w("pelvis") + self.w("spine_01")
        yb = b["pelvis"][1] + .085 * k
        yh = .096 * k if not kurz else b["calf_l"][1] + .045 * k
        maske = (m > .5) & (self.V[:, 1] < yb + .05) & (self.V[:, 1] > yh - .05) & (self.w("ball") < .5)
        P, N, T, W, L, hol = self.feines(maske)
        be = np.clip(hol(bein), 0, 1)
        ca = np.clip(hol(self.w("calf") + self.w("foot")), 0, 1)
        P0 = P.copy()
        luft = np.full(len(P), .0085)
        # an der Innenseite der Beine wenig Platz
        inn = ss(.035, .008, np.abs(P[:, 0]))
        luft *= 1 - .75 * inn
        Q = P + N * luft[:, None]
        for i in range(34):
            Q = L @ Q
            Q = Q + N * np.clip(luft - ((Q - P) * N).sum(1), 0, None)[:, None]
        F_ = np.zeros(len(Q))
        for s in "lr":
            hu, kn, fu = b["thigh_" + s], b["calf_" + s], b["foot_" + s]
            sg = np.sign(fu[0])
            sd = np.sign(P[:, 0]) == sg
            for a, z, r0, r1 in ((kn, fu, .0725, .0810), (hu, kn, .0, .0735)):
                ax = z - a
                ln = np.linalg.norm(ax)
                ax = ax / ln
                t = (Q - a) @ ax / ln
                foot = a + np.clip(t, 0, 1.2)[:, None] * ax * ln
                if a is kn:
                    foot = foot + np.array([0, 0, 1.]) * (-.016 * np.sin(np.clip(t, 0, 1) * np.pi) + .012 * ss(.6, 1., t))[:, None]
                dv = Q - foot
                rr = np.linalg.norm(dv, axis=1)
                if a is hu:
                    g = (.045 + (r1 - .045) * ss(.35, 1.0, t)) * k if not kurz else (.050 + .052 * ss(.25, .95, t)) * k
                    g = np.where(t > .45, g, 0)
                else:
                    g = (r0 + (r1 - r0) * np.clip(t, 0, 1)) * k
                mm = sd * ss(.4, .8, be) * ss(-.06, .10, t)
                Q = Q + dv / np.maximum(rr, 1e-6)[:, None] * (np.clip(g - rr, 0, .04) * mm)[:, None]
            F_ += sd * be * self.falten(Q, hu, kn, 11, 7, (.30, .47), .013, .0058, None)
            F_ += sd * ss(.3, .7, ca) * self.falten(Q, kn, fu, 13, 4, (.02, .12), .012, .0040, None)
            F_ += sd * ss(.5, .9, ca) * self.falten(Q, kn, fu, 17, 8, (.24, .42), .0115, .0062, None)     # staucht über dem Schuh
            F_ += sd * be * self.falten(Q, hu, kn, 19, 4, (.04, .16), .013, .0035, np.pi / 2)
        for i in range(5):
            Q = Q * .55 + (L @ Q) * .45
        N2 = M.normals(Q, T)
        Q = Q + N2 * np.clip(F_, -.004, .0095)[:, None]
        Q = Q + N * np.clip(.004 * (1 - .5 * inn) - ((Q - P) * N).sum(1), 0, None)[:, None]
        Q[:, 0] = np.where((P[:, 1] < b["pelvis"][1] - .115 * k), np.sign(P[:, 0]) * np.maximum(np.abs(Q[:, 0]), .003), Q[:, 0])
        s = np.minimum(yb - P0[:, 1], P0[:, 1] - yh - (.34 if not kurz else 0) * np.clip(P0[:, 2] - .03, 0, .06))
        Q, T, (W, P0) = schneiden(Q, T, s, [W, P0])
        for x in "lr":                                         # der Saum folgt mehr dem Bein als dem Fuss
            i, j = self.J["foot_" + x], self.J["calf_" + x]
            W[:, j] += W[:, i] * .65
            W[:, i] *= .35
        self.fertig(name, Q, T, W, 2 if not kurz else 4)
        sau = []
        for l in raender(T):
            if Q[l].mean(0)[1] < (.4 if not kurz else b["pelvis"][1] - .15):
                sau += self.saum(name, l, .0030, "kleid", .016)
        self.teile[name + "_Saum"] = self.werk.zusammen(sau)
        # Beintaschen mit Klappe, Eingriffe vorn
        ta = []
        for s, sg in (("l", 1), ("r", -1)):
            hu, kn = b["thigh_" + s], b["calf_" + s]
            m = hu + (kn - hu) * (.60 if not kurz else .52)
            ax = norm(kn - hu)
            ri = norm(np.array([-sg, 0, -.30]))
            ex = norm(np.cross(ax, ri))
            ta.append(self.flicken(name, m, ex, -ax, ri, .062, .072, .0075, "tasche"))
            ta.append(self.flicken(name, m - ax * .062, ex, -ax, ri, .065, .020, .0115, "tasche", 17, 9))
            p, n = self.auf(name, m - ax * .053 - ri * .15 + ex * np.array([[-.03], [.03]]), ri)
            for q in range(2):
                ta.append(self.mit(self.werk.klotz(p[q] + n[q] * .0125, np.stack([norm(np.cross(n[q], ax)), ax, n[q]]), (.0048, .0048, .0014), .9, mat="metall", nu=12, nv=6), name))
        z = [t for t in ta if t["mat"] == "metall"]
        self.teile[name + "_Taschen"] = self.werk.zusammen([t for t in ta if t["mat"] != "metall"])
        self.teile[name + "_Knoepfe"] = self.werk.zusammen(z)
        if kurz:
            self.beine(name)

    def beine(self, name):
        """nackte Beine und Wandersocken zur kurzen Hose"""
        a = self.w("thigh") + self.w("calf") + self.w("foot")
        k = self.k
        P, N, T, W, L, hol = self.feines((a > .5) & (self.V[:, 1] < self.b["calf_l"][1] + .20 * k) & (self.w("ball") < .5))
        hoch = self.b["calf_l"][1] + .13 * k
        P1, T1, (N1, W1) = schneiden(P, T, np.minimum(hoch - P[:, 1], P[:, 1] - .19 * k), [N, W])
        d = self._teil(P1, norm(N1), T1, W1, 0, np.clip(ao(tri9(P1, T1), P1, norm(N1), 24, .04) * 1.1, 0, 1))
        d["mat"] = "kopf_haut"
        d["C"][:, 3] = .5
        self.teile[name + "_Beine"] = d
        P2 = P + N * (.0028 + .0022 * ss(.225 * k, .235 * k, P[:, 1]))[:, None]
        P2, T2, (N2, W2) = schneiden(P2, T, np.minimum(.250 * k - P[:, 1], P[:, 1] - .105 * k), [N, W])
        d = self._teil(P2, norm(N2), T2, W2, 0, np.ones(len(P2)))
        d["mat"] = "socke"
        d["UV"] = np.stack([np.arctan2(P2[:, 2] - .025, np.abs(P2[:, 0]) - .175) * .05, P2[:, 1]], 1)
        d["UV2"] = None
        self.teile[name + "_Socken"] = d

    # ------------------------------------------------------------------------------------------------ Wanderschuhe
    def schuhe(self):
        b, k = self.b, self.k
        teile = {"Leder": [], "Rand": [], "Sohle": [], "Futter": [], "Schnur": [], "Haken": [], "Socken": []}
        fu = self.c["FOOT"]
        for s, sg in (("l", 1.), ("r", -1.)):
            fk, bl, sp = b["foot_" + s], b["ball_" + s], self.c["bones"]["ball_" + s]["tail"]
            ev = sp - fk
            ev[1] = 0
            ev = norm(ev)
            es = np.array([ev[2], 0, -ev[0]]) * 1.0                       # nach links der Figur
            up = np.array([0, 1., 0])
            o = np.array([fk[0], 0, fk[2]])
            vv = self.V[fu & (np.sign(self.V[:, 0]) == sg) & (self.V[:, 1] < .075)]
            l, q = (vv - o) @ ev, (vv - o) @ es
            l0, l1 = l.min() - .009, l.max() + .014
            gl = np.linspace(0, 1, 13)
            mi, wi = [], []
            for g in gl:
                m = np.abs(l - (l0 + (l1 - l0) * g)) < .016
                if m.sum() < 3:
                    mi.append(np.nan); wi.append(np.nan)
                else:
                    mi.append((q[m].max() + q[m].min()) / 2); wi.append((q[m].max() - q[m].min()) / 2 + .0065)
            mi, wi = np.array(mi), np.array(wi)
            ok = ~np.isnan(mi)
            mi, wi = [ndimage.gaussian_filter1d(np.interp(gl, gl[ok], z[ok]), .9, mode="nearest") for z in (mi, wi)]
            wi = np.maximum(wi, np.interp(gl, [0, .12, .4, .7, .9, 1], [.026, .034, .036, .046, .040, .030]) * k)
            nc = 97
            a = np.linspace(0, 2 * np.pi, nc)

            def ring(h, vo, hi, br, dr=0.0, rund=3.2, mitte=1.0):
                """geschlossene Linie auf Höhe h zwischen hi und vo (m entlang des Fusses), br = Anteil der Breite"""
                ca, sa = np.cos(a), np.sin(a)
                g = .5 + .5 * np.sign(ca) * np.abs(ca) ** (2 / 2.4)
                ll = hi + (vo - hi) * g
                rel = np.clip((ll - l0) / (l1 - l0), 0, 1)
                w = np.interp(rel, gl, wi) * br
                v = np.sign(sa) * np.abs(sa) ** (2 / rund) * w
                m = np.interp(rel, gl, mi) * mitte
                n_l, n_s = ca, sa
                return o + up * h + ev * (ll + n_l * dr)[:, None] + es * (m + v + n_s * dr)[:, None]
            # Schaft-Form: Höhe -> vorn, hinten, Breite
            hh = np.array([.022, .034, .048, .060, .072, .084, .098, .114, .132, .150, .166]) * k
            vo = l1 - np.array([.004, .003, .008, .022, .050, .088, .122, .146, .1585, .1650, .1660]) * k
            hi = l0 + np.array([.003, .000, .000, .002, .005, .009, .012, .014, .014, .013, .011]) * k
            br = np.array([.97, 1.0, .985, .95, .90, .86, .84, .83, .84, .86, .89])
            hf = np.concatenate([np.linspace(hh[0], hh[-1], 34)])
            fv, fh, fb = [PchipInterpolator(hh, z)(hf) for z in (vo, hi, br)]
            # Schaft oben schmaler: Breite aus dem Knöchel
            R = []
            for h, v_, h_, b_ in zip(hf, fv, fh, fb):
                R.append(ring(h, v_, h_, b_, rund=2.4 + 1.2 * ss(.09, .03, h)))
            R = np.array(R)
            top = R[-1]
            c0 = top[:-1].mean(0)
            aus = norm(top - c0)
            pol = [top + aus * .0008 + up * .004, top + aus * .0006 + up * .010, top - aus * .001 + up * .0135, top - aus * .0055 + up * .011, top - aus * .0075 + up * .002, top - aus * .0080 - up * .02]
            U = lambda R: np.stack([np.broadcast_to((a * .1)[None], R.shape[:2]), np.broadcast_to(np.linspace(0, .17, len(R))[:, None], R.shape[:2])], -1)
            # Knitterfalten am Rist
            rng = np.random.default_rng(3)
            zen = np.array([ring(h, v_, h_, 0.001)[:-1].mean(0) for h, v_, h_ in zip(hf, fv, fh)])
            for h_, am in ((.092, .0022), (.106, -.0020), (.122, .0018), (.078, -.0015)):
                w = np.exp(-((hf - h_ * k) / .0055) ** 2)[:, None] * am * (.4 + .6 * np.clip(np.cos(a), 0, 1))[None]
                R = R + norm(R - zen[:, None] * [1, 0, 1] - R * [0, 1, 0]) * w[..., None]
            m_au = c0 * [1, 0, 1] + up * .06 + ev * .03
            wg = np.concatenate([np.zeros((1, nc)), np.cumsum(np.linalg.norm(np.diff(R, axis=0), axis=2), 0)])
            led = self.werk.gitter(R, np.stack([np.broadcast_to((a * .1)[None], wg.shape), wg], -1), mat="schuhleder", aussen=m_au)
            pg = self.werk.gitter(np.array([top] + pol), U(np.array([top] + pol)), mat="futter", aussen=c0)
            if (pg["N"][nc:nc * 3] * np.tile(aus, (2, 1))).sum(1).mean() < 0:
                pg["N"], pg["T"] = -pg["N"], pg["T"][:, ::-1]
            # Gummirand vorn und hinten
            i1 = int(np.searchsorted(hf, .050 * k))
            Rr = []
            for j in range(0, i1 + 6):
                g_ = np.cos(a)
                oben = (.036 + .016 * ss(.35, .9, g_) + .012 * ss(-.55, -.95, g_)) * k
                f_ = np.clip((oben - hf[0]) / (hf[i1 + 5] - hf[0]), 0, 1) * j / (i1 + 5)
                idx = f_ * (i1 + 5)
                lo = np.floor(idx).astype(int)
                fr = idx - lo
                p = R[lo, np.arange(nc)] * (1 - fr)[:, None] + R[np.minimum(lo + 1, 33), np.arange(nc)] * fr[:, None]
                au = norm((p - zen[lo]) * [1, 0, 1])
                Rr.append(p + au * (.0026 if 0 < j < i1 + 5 else (.0026 if j == 0 else -.0005)))
            Rr = np.array(Rr)
            gr = self.werk.gitter(Rr, U(Rr), mat="gummi", aussen=m_au)
            # Sohle mit Stollen
            bo = (np.floor(np.arange(nc) / 3) % 2) * 1.0
            bo[-1] = bo[0]
            so = []
            for h, dr, st in ((.0245, .0015, 0), (.0225, .0050, 0), (.0170, .0060, 0), (.0135, .0052, 0), (.0125, .0052, 1), (.0040, .0046, 1), (.0005, .0020, 1)):
                so.append(ring(h * k, l1 - .002, l0 + .002, 1.0, dr - st * .0042 * (1 - bo), 3.2))
            so.append(np.repeat(so[-1][:-1].mean(0)[None], nc, 0))
            so = np.array(so)
            so[:, :, 1] += .012 * k * ss(.82, 1.0, ((so - o) @ ev - l0) / (l1 - l0)) * np.array([.2, .3, .5, .6, .7, .9, 1, .0])[:, None]       # Spitze hebt sich
            sg_ = self.werk.gitter(so, U(so), mat="sohle", aussen=m_au + up * -.045)
            sg_["C"][:, :3] = np.repeat([.9, 1, .8, .55, .6, .8, .8, .7], nc)[:, None] * (.45 + .55 * np.where(np.repeat([0, 0, 0, 0, 1, 1, 1, 0], nc) > 0, np.tile(bo, 8), 1))[:, None]
            # Zunge, Schnürung: Punkte auf dem Rist
            t9 = tri9(led["P"], led["T"])

            def rist(li, si, ab=0.):
                """Punkt auf dem Schuh von schräg oben vorn"""
                li, si = np.broadcast_arrays(np.asarray(li, float), np.asarray(si, float))
                mm = np.interp(np.clip((li - l0) / (l1 - l0), 0, 1), gl, mi)
                zi = o + ev * li[:, None] + es * (mm + si)[:, None] + up * .05
                d = norm(up * 1. + ev * .75)
                r = strahlen(t9, zi + d * .30, np.tile(-d, (len(li), 1)), .30)
                p = zi + d * (.30 - r)[:, None]
                _, i = cKDTree(led["P"]).query(p, 6)
                n = norm(led["N"][i].mean(1))
                return p + n * ab, n
            # entlang des Rists von der Zehe bis zum Schaft
            hz = np.linspace(.064, .112, 7) * k
            lv = PchipInterpolator(hh, vo)(hz)

            def vorn(h, si, ab):
                """Punkt vorn am Schuh auf Höhe h, si seitlich"""
                h, si = np.broadcast_arrays(np.asarray(h, float), np.asarray(si, float))
                v_ = PchipInterpolator(hh, vo)(h)
                mm = np.interp(np.clip((v_ - l0) / (l1 - l0), 0, 1), gl, mi)
                d = norm(ev * .85 + up * .52)
                q0 = o + ev * (v_ - .012)[:, None] + es * (mm + si)[:, None] + up * h[:, None]
                r = strahlen(t9, q0 + d * .12, np.tile(-d, (len(h), 1)), .16)
                p = q0 + d * (.12 - r)[:, None]
                _, i = cKDTree(led["P"]).query(p, 6)
                n = norm(led["N"][i].mean(1))
                return p + n * ab, n
            zh = np.linspace(.058, .166, 24) * k
            zp, zn = vorn(zh, 0., .0010)
            zu = self.gurt(np.stack([ndimage.gaussian_filter1d(zp[:, i], 1.2, mode="nearest") for i in range(3)], 1), zn, .0190 * k, .0028, "futter", 7)
            haken = []
            br_ = np.linspace(.0185, .0225, 7) * k
            punkte = {}
            for sx in (-1, 1):
                p, n = vorn(hz, br_ * sx, .0040)
                punkte[sx] = (p, n)
                for j in range(7):
                    t1 = norm(np.cross(n[j], up))
                    a1 = np.linspace(0, 2 * np.pi, 11)
                    haken.append(self.werk.schlauch(p[j] - n[j] * .0022 + (np.cos(a1)[:, None] * t1 + np.sin(a1)[:, None] * np.cross(n[j], t1)) * .0030, .0010, 5, mat="metall"))
            sn = []
            m_, mn = vorn(hz, 0., .0062)
            for j in range(7):
                if j == 0:
                    w_ = [punkte[-1][0][0], m_[0], punkte[1][0][0]]
                    sn.append(self._schnur(w_, 9))
                if j < 6:
                    for sx in (-1, 1):
                        mp = (m_[j] + m_[j + 1]) / 2 + mn[j] * (.0012 * sx)
                        sn.append(self._schnur([punkte[sx][0][j], mp, punkte[-sx][0][j + 1]], 11))
            kp = m_[-1] + mn[-1] * .003                                     # Masche
            sei = norm(np.cross(up, mn[-1]))
            sn.append(self._schnur([punkte[-1][0][6], kp, punkte[1][0][6]], 11))
            for sx in (-1, 1):
                sn.append(self._schnur([kp, kp + sei * sx * .017 + up * .001 + mn[-1] * .005, kp + sei * sx * .029 - up * .009 + mn[-1] * .004, kp + sei * sx * .017 - up * .014 + mn[-1] * .005, kp], 21))
                sn.append(self._schnur([kp, kp + sei * sx * .012 - up * .016 + mn[-1] * .008, kp + sei * sx * .019 - up * .036 + mn[-1] * .009], 13))
            sn.append(self.werk.klotz(kp + mn[-1] * .002, np.stack([sei, up, mn[-1]]), (.0042, .0036, .0034), .8, mat="schnuer", nu=10, nv=6))
            soc = np.array([c0 + (top - c0) * q_ + up * h_ for h_, q_ in ((-.015, .74), (.006, .76), (.012, .78), (.018, .76), (.030, .74), (.055, .72), (.08, .72))])
            sk = self.werk.gitter(soc, U(soc) * [6.2, 1.], mat="socke", aussen=c0)
            grp = {"Leder": [led], "Futter": [pg, zu], "Rand": [gr], "Sohle": [sg_], "Haken": haken, "Schnur": sn, "Socken": [sk]}
            lb = (bl - o) @ ev
            for nm, ls in grp.items():
                for d in ls:
                    P = d["P"]
                    lz = (P - o) @ ev
                    ba = ss(lb - .018, lb + .022, lz) * ss(.09, .05, P[:, 1])
                    wa = ss(.095 * k, .150 * k, P[:, 1]) * .75
                    if nm == "Socken":
                        wa = np.full(len(P), 1.)
                    d["J"] = np.tile([self.J["foot_" + s], self.J["ball_" + s], self.J["calf_" + s], 0], (len(P), 1))
                    d["W"] = np.stack([(1 - ba) * (1 - wa), ba * (1 - wa), wa, wa * 0], 1)
                    teile[nm].append(d)
        al = {}
        for nm, ls in teile.items():
            al[nm] = self.werk.zusammen(ls)
        self.werk.dunkel(al["Leder"], mx=.02, mit=(al["Schnur"], al["Futter"], al["Rand"]))
        for nm, d in al.items():
            self.teile["Schuh_" + nm] = d

    def _schnur(self, wp, n, r=.00165):
        wp = np.asarray(wp, float)
        q = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(wp, axis=0), axis=1))])
        return self.werk.schlauch(PchipInterpolator(q, wp)(np.linspace(0, q[-1], n)), r, 6, mat="schnuer")

    # ------------------------------------------------------------------------------------------------ Rucksack
    def rucksack(self):
        b, k = self.b, self.k
        w = self.werk
        n = "Jacke"
        yu, yo = b["spine_01"][1] - .075 * k, b["neck_01"][1] - .012 * k
        ys = np.linspace(yu, yo, 30)
        o = np.stack([np.zeros(30), ys, np.full(30, -.45)], 1)
        ru, _ = self.auf(n, o, [0, 0, 1.])
        zr = ndimage.gaussian_filter1d(np.minimum(ru[:, 2], np.interp(ys, ys, ru[:, 2])), 5, mode="nearest") - .010
        zr = np.minimum(zr, np.poly1d(np.polyfit(ys, zr, 1))(ys) + .004)
        a = np.linspace(0, 2 * np.pi, 73)
        ca, sa = np.cos(a), np.sin(a)
        ec = lambda v, e: np.sign(v) * np.abs(v) ** e

        def sack(y0, y1, br, ti, z_vorn, nr, e=.42, falte=0., seed=1, bauch=.10, unten=.55, oben=.55):
            """weicher Kasten von y0 bis y1; z_vorn(y) = Seite am Rücken; ti = Tiefe"""
            t = np.linspace(0, 1, nr)
            p = np.sin(t * np.pi / 2 * 2 - np.pi / 2) * .5 + .5
            kn = np.minimum(1, np.minimum((p / .10) ** unten if unten else 1, ((1 - p) / .10) ** oben if oben else 1))
            kn[0] = kn[-1] = 0
            R = []
            rng = np.random.default_rng(seed)
            for i in range(nr):
                y = y0 + (y1 - y0) * p[i]
                f = 1 + bauch * math.sin(p[i] * math.pi)
                B, D = br(p[i]) * kn[i], ti(p[i]) * kn[i] * f
                x = ec(ca, e) * B
                z = z_vorn(y) - ti(p[i]) * f * .5 + ec(sa, e) * D * .5
                R.append(np.stack([x, np.full(73, y), z], 1))
            R = np.array(R)
            if falte:
                c = R.mean(1, keepdims=True)
                f = sum(np.sin(p[:, None] * rng.uniform(9, 26) + a[None] * rng.integers(1, 5) + rng.uniform(0, 6)) for _ in range(5)) / 5
                R = R + norm((R - c) * [1, 0, 1]) * (f * falte * kn[:, None])[..., None]
            um = a * .15
            UV = np.stack(np.broadcast_arrays(um[None], (y0 + (y1 - y0) * p)[:, None]), -1)
            return w.gitter(R, UV, mat="sack", aussen=R.reshape(-1, 3).mean(0))
        zv = lambda y: np.interp(y, ys, zr)
        T = {m: [] for m in ("Sack", "Dunkel", "Gurte", "Schnallen", "Zip", "Netz", "Flasche")}
        breite, tiefe = .142 * k, .140 * k
        T["Sack"].append(sack(yu, yo + .002, lambda p: breite * (.93 + .07 * p), lambda p: tiefe * (.98 + .08 * math.sin(p * 2.6)), zv, 34, falte=.0032, seed=2))
        # Deckel, Fronttasche
        lid = sack(yo - .028 * k, yo + .062 * k, lambda p: breite * 1.05, lambda p: tiefe * 1.13, lambda y: zv(yo) + .004, 20, .45, .0025, 5, .06, .45, .8)
        lid["P"][:, 1] += (lid["P"][:, 2] - zv(yo)) * .20
        T["Dunkel"].append(lid)
        zf = zv((yu + yo) / 2) - tiefe * 1.06
        ft = sack(yu + .030 * k, yu + .250 * k, lambda p: breite * .76, lambda p: .052 * k, lambda y: zv(y) - tiefe * (.97 + .08 * math.sin(np.clip((y - yu) / (yo - yu), 0, 1) * math.pi)) + .006, 22, .45, .0025, 7, .12, .5, .5)
        T["Sack"].append(ft)
        alle = lambda: tri9(np.vstack([d["P"] for d in T["Sack"] + T["Dunkel"]]), np.vstack([d["T"] + q for d, q in zip(T["Sack"] + T["Dunkel"], np.cumsum([0] + [len(d["P"]) for d in T["Sack"] + T["Dunkel"]])[:-1])]))
        t9 = alle()
        Pa = np.vstack([d["P"] for d in T["Sack"] + T["Dunkel"]])
        Na = np.vstack([d["N"] for d in T["Sack"] + T["Dunkel"]])
        ba = cKDTree(Pa)

        def drauf(o, d, ab):
            o = np.asarray(o, float)
            d = norm(np.broadcast_to(np.asarray(d, float), o.shape).copy())
            r = treffer(strahlen(t9, o, d, .8), .79)
            p = o + d * r[:, None]
            _, i = ba.query(p, 4)
            nn = norm(Na[i].mean(1))
            p = np.stack([ndimage.gaussian_filter1d(p[:, i], 1.2, mode="nearest") for i in range(3)], 1)
            return p + nn * ab, nn

        def linie(p0, p1, m):
            return np.linspace(p0, p1, m)
        # Reissverschluss an der Fronttasche (Bogen) und am Deckel
        xw = np.linspace(-1, 1, 30)
        p, nn = drauf(np.stack([xw * breite * .62, yu + .205 * k - .018 * xw ** 2, np.full(30, -.8)], 1), [0, 0, 1.], .0006)
        T["Dunkel"].append(self.gurt(p, nn, .0065, .0014, "sack2", 5)); T["Zip"].append(self.gurt(p + nn * .0012, nn, .0024, .0010, "reiss", 5))
        p, nn = drauf(np.stack([xw * breite * .80, np.full(30, yo + .010 * k), np.full(30, -.8)], 1), [0, 0, 1.], .0006)
        T["Zip"].append(self.gurt(p, nn, .0026, .0012, "reiss", 5))
        # zwei Riemen vom Deckel über die Front, mit Schnallen
        for sx in (-1, 1):
            p, nn = drauf(linie([sx * .085 * k, yo + .020 * k, -.8], [sx * .085 * k, yu + .080 * k, -.8], 40), [0, 0, 1.], .0016)
            T["Gurte"].append(self.gurt(p, nn, .0095, .0012, "gurtr", 5))
            for j in (13,):
                t1 = norm(p[j + 1] - p[j])
                T["Schnallen"].append(w.klotz(p[j] + nn[j] * .004, np.stack([norm(np.cross(nn[j], t1)), t1, nn[j]]), (.0145, .0185, .0042), .35))
            for yy in (.36, .74):                                          # Kompressionsriemen seitlich
                y = yu + (yo - yu) * yy
                p, nn = drauf(linie([sx * .6, y, zv(y) - .012], [sx * .6, y - .012, zv(y) - tiefe * .93], 22), [-sx, 0, 0], .0016)
                T["Gurte"].append(self.gurt(p, nn, .0085, .0011, "gurtr", 5))
                T["Schnallen"].append(w.klotz(p[11] + nn[11] * .003, np.stack([norm(np.cross(nn[11], [0, 0, 1.])), [0, 0, 1.], nn[11]]), (.0115, .0110, .0032), .35))
            # Netztasche mit Gummizug
            q = np.linspace(-1, 1, 15)
            G = []
            for h, dr in zip(np.linspace(0, 1, 9), (.004, .030, .040, .044, .045, .045, .044, .042, .039)):
                y = yu + .022 * k + h * .125 * k
                p, nn = drauf(np.stack([np.full(15, sx * .6), np.full(15, y), zv(y) - tiefe * (.50 + .42 * q)], 1), [-sx, 0, 0], 0.)
                G.append(p + nn * (dr * (1 - np.abs(q) ** 3.5))[:, None] + np.array([0, .012, 0]) * h * 0)
            G = np.array(G)
            T["Netz"].append(w.gitter(G, np.stack([np.broadcast_to(q * .06, G.shape[:2]), np.broadcast_to(np.linspace(0, .135, 9)[:, None], G.shape[:2])], -1), zu=False, mat="netz", aussen=G.reshape(-1, 3).mean(0) - np.array([sx, 0, 0])))
            T["Gurte"].append(w.schlauch(G[-1], .0028, 6, mat="gurtr"))
        # Trinkflasche rechts
        y = yu + .025 * k
        pf, _ = drauf(np.array([[-.6, y + .06, zv(y) - tiefe * .5]] * 3), [1., 0, 0], 0.)
        m = np.array([pf[0][0] - .010, y - .002, zv(y) - tiefe * .5])
        prof = ((0, .0), (.0, .029), (.006, .0325), (.10, .0325), (.150, .0325), (.166, .0265), (.176, .0185), (.182, .0185))
        fl = np.array([[m + np.array([r_ * math.cos(x), h, r_ * math.sin(x)]) for x in np.linspace(0, 2 * np.pi, 25)] for h, r_ in prof])
        T["Flasche"].append(w.gitter(fl, np.zeros(fl.shape[:2] + (2,)), mat="flasche", aussen=m + [0, .09, 0]))
        dk = np.array([[m + np.array([r_ * math.cos(x), h, r_ * math.sin(x)]) for x in np.linspace(0, 2 * np.pi, 21)] for h, r_ in ((.180, .021), (.199, .021), (.202, .019), (.202, .0))])
        T["Schnallen"].append(w.gitter(dk, np.zeros(dk.shape[:2] + (2,)), mat="plastik", aussen=m + [0, .19, 0]))
        # Tragschlaufe
        an = np.linspace(0, np.pi, 15)
        sl = np.stack([np.cos(an) * .035, yo + .012 + np.sin(an) * .035, np.full(15, zv(yo) + .012)], 1)
        T["Gurte"].append(self.gurt(sl, np.tile([0, 0, 1.], (15, 1)), .0085, .0022, "gurtr", 5))
        sack_t = {m: [self.mit(d, None, ("spine_03", "spine_02", "spine_01")) for d in ls] for m, ls in T.items() if ls}
        # Schulterträger: vom Rucksack über die Schulter, die Brust hinunter, unter dem Arm zurück
        pol, dun, sna = [], [], []
        self.brust = {}
        for s, sx in (("l", 1), ("r", -1)):
            sh = b["upperarm_" + s]
            xs = abs(sh[0]) * .56
            ysch = sh[1] + .075 * k
            wp = [[sx * .058 * k, yo - .055 * k, zv(yo - .055 * k) - .004], [sx * .066 * k, yo - .010 * k, zv(yo) + .012], [sx * xs * .93, ysch, -.035], [sx * xs, ysch + .002, .022], [sx * xs * 1.03, ysch - .040 * k, .085],
                  [sx * xs * 1.10, b["spine_03"][1] - .002 * k, .13], [sx * xs * 1.22, b["spine_03"][1] - .075 * k, .13], [sx * xs * 1.42, b["spine_02"][1] + .012 * k, .105]]
            n_ = 60
            p, nn = self.an(n, wp, n_, .0085)
            t = np.linspace(0, 1, n_)
            br = np.interp(t, [0, .12, .3, .75, .95, 1], [.022, .026, .031, .030, .022, .014]) * k
            di = np.interp(t, [0, .08, .9, 1], [.004, .0075, .0070, .0035])
            pol.append(self.mit(self.gurt(p, nn, br, di, "polster", 8), n))
            dun.append(self.mit(self.gurt(p + nn * (di * .80)[:, None], nn, .0105, .0022, "gurtr", 5), n))
            self.brust[sx] = (p, nn, di)
            # unteres Gurtband unter dem Arm zurück
            e = p[-1]
            wp2 = [p[-3], e, [sx * abs(e[0]) * 1.14, b["spine_02"][1] - .040 * k, .045], [sx * abs(e[0]) * 1.10, b["spine_01"][1] + .045 * k, -.045], [sx * breite * .93, yu + .060 * k, zv(yu + .06) - .012]]
            p2, n2 = self.an(n, wp2, 34, .0030)
            dun.append(self.mit(self.gurt(p2, n2, .0095, .0013, "gurtr", 5), n))
            t1 = norm(p2[4] - p2[2])
            sna.append(self.mit(w.klotz(p2[3] + n2[3] * .004, np.stack([norm(np.cross(n2[3], t1)), t1, n2[3]]), (.0150, .0120, .0038), .35), n))
            # Lastkontrollriemen
        # Brustgurt
        j = 37
        l_, r_ = self.brust[1], self.brust[-1]
        pa, pb = l_[0][j] + l_[1][j] * l_[2][j], r_[0][j] + r_[1][j] * r_[2][j]
        mz, _ = self.auf(n, np.array([[0, pa[1], .5]] * 3), [0, 0, -1.])
        wp = [pa, [pa[0] * .5, pa[1], (pa[2] + mz[0][2]) / 2 + .010], [0, pa[1] - .003, max(mz[0][2] + .008, (pa[2] + pb[2]) / 2 - .012)], [pb[0] * .5, pb[1], (pb[2] + mz[0][2]) / 2 + .010], pb]
        q = np.linspace(0, 1, 5)
        bp = PchipInterpolator(q, np.array(wp))(np.linspace(0, 1, 30))
        # straff: gerade Linie, ausser wo die Jacke vorsteht
        ger = np.linspace(pa, pb, 30)
        js, _ = self.auf(n, np.stack([ger[:, 0], ger[:, 1], np.full(30, .5)], 1), [0, 0, -1.])
        bp = ger.copy()
        bp[:, 2] = np.maximum(ger[:, 2], js[:, 2] + .004)
        bp[:, 2] = ndimage.gaussian_filter1d(bp[:, 2], 2, mode="nearest")
        bn = np.tile([0, 0, 1.], (30, 1))
        dun.append(self.mit(self.gurt(bp, bn, .0085, .0012, "gurtr", 5), n))
        sna.append(self.mit(w.klotz(bp[15] + [0, 0, .003], np.eye(3), (.0190, .0125, .0040), .35), n))
        # Hüftgurt
        yg = b["pelvis"][1] + .085 * k
        th = np.linspace(-np.pi * .90, np.pi * .90, 90)
        d = np.stack([np.sin(th), np.zeros(90), np.cos(th)], 1)
        cz = np.array([0, yg, .012])
        hp, hn = self.auf(n, cz + d * .45 - np.array([0, 1., 0]) * (.018 * np.clip(np.cos(th), 0, 1))[:, None], -d)
        hp = np.stack([ndimage.gaussian_filter1d(hp[:, i], 3, mode="nearest") for i in range(3)], 1)
        hn = norm(np.stack([ndimage.gaussian_filter1d(hn[:, i], 4, mode="nearest") for i in range(3)], 1))
        ab_ = np.abs(th)
        for sel in (th < -.62, th > .62):
            i = np.nonzero(sel)[0]
            u = np.linspace(0, 1, len(i)) if th[i[0]] > 0 else np.linspace(1, 0, len(i))
            pol.append(self.mit(self.gurt(hp[i] + hn[i] * .0085, hn[i], np.interp(u, [0, .25, 1], [.016, .034, .040]) * k, np.interp(u, [0, .2, 1], [.004, .0080, .0080]), "polster", 8), n))
        i = np.nonzero(np.abs(th) < 1.25)[0]
        dun.append(self.mit(self.gurt(hp[i] + hn[i] * np.interp(np.abs(th[i]), [0, .55, .75, 1.25], [.0035, .0045, .0155, .0180])[:, None], hn[i], .0125, .0014, "gurtr", 5), n))
        i0 = 45
        sna.append(self.mit(w.klotz(hp[i0] + hn[i0] * .0075, np.stack([[1., 0, 0], [0, 1., 0], [0, 0, 1.]]), (.0300, .0185, .0055), .35), n))
        for m, ls in sack_t.items():
            self.teile["Sack_" + m] = w.zusammen(ls)
        self.teile["Sack_Polster"] = w.zusammen(pol)
        self.teile["Sack_Gurte"] = w.zusammen([self.teile["Sack_Gurte"]] + dun)
        self.teile["Sack_Schnallen"] = w.zusammen([self.teile["Sack_Schnallen"]] + sna)
        # Verdeckung
        g = self.netz[n]
        kl = dict(P=g["P"], T=g["T"])
        w.dunkel(self.teile["Sack_Sack"], mx=.05, mit=(self.teile["Sack_Dunkel"], self.teile["Sack_Gurte"]))
        w.dunkel(self.teile["Sack_Dunkel"], mx=.04, mit=(self.teile["Sack_Sack"], self.teile["Sack_Gurte"]))
        w.dunkel(self.teile["Sack_Polster"], mx=.02, mit=(self.teile["Sack_Gurte"], kl))
        # Schatten der Träger und des Rucksacks auf der Jacke (nur wenn der Rucksack getragen wird): eigenes Feld in COLOR.a
        P = g["P"]
        t = np.vstack([tri9(self.teile[m]["P"], self.teile[m]["T"]) for m in ("Sack_Polster", "Sack_Sack")])
        self.teile["Jacke"]["C"][:, 3] = np.clip(ao(t, P, g["N"], 24, .05) * 1.1, 0, 1)

    def bauen(self):
        self.oberteil("Jacke", False)
        self.oberteil("Shirt", True)
        self.oberteil("Pulli", True, lang=True)
        self.oberteil("Regen", False, regen=True)
        self.oberteil("Weste", False, ohne=True)
        self.arme()
        self.hose()
        self.hose("Kurz", True)
        self.schuhe()
        self.rucksack()
        return self.teile
