#!/usr/bin/env python3
"""Köpfe-Paket für die Spielfigur bauen (Besitzer 22.12.2026, «Gesicht, Haare, Kopfbedeckung»): PROBESTÜCK.

Ergänzt menschen_v1.zip (bleibt unverändert, alle anderen Menschen im Simulator benutzen es weiter) um schönere Köpfe NUR für die
Spielfigur: gleiche Knochen und Gewichte (menschen_paket.build_body mit Haken `kopf`), der Körper bleibt der alte.
  * Haut: Kopfnetz aus MakeHuman, einmal verfeinert (Catmull-Clark), eigene Gesichtszüge (targets), Umgebungsverdeckung pro Ecke,
    gerechnete Bilder (Röte, Lippen, Lider, Bartschatten, Haaransatz; Höhe, Rauheit, Durchscheinen)
  * Mimik als Blend Shapes: blinzeln_l / _r, laecheln, mund_auf, mund_rund, brauen_hoch, brauen_zu
  * Augen (Iris-Bild, Blick im Shader), einzelne Wimpern und Brauenhaare, Zähne und Zunge
  * Haare aus Strähnen, je Kopfbedeckung angepasst (oben flach gedrückt, unten frei)
  * Kopfbedeckungen als eigene Modelle, nach der Kopfform gerechnet: Strickmütze, Wanderhut, Cap, Helm mit Stirnlampe
Daten: MakeHuman / MPFB2 (CC0), alles andere hier gerechnet. Keine echten Personen, keine Marken.

    python3 werkzeuge/koepfe_paket.py MPFB_DATA simulator3d/pakete/figuren_v1.zip simulator3d/pakete/koepfe_v1.zip
MPFB_DATA wie in menschen_paket.py, dazu die Ordner targets/{nose,chin,cheek,eyes,mouth,head,eyebrows,expression}.
Braucht gcc (kopf_strahl.c), numpy, scipy, Pillow.
"""
import ctypes
import gzip
import hashlib
import io
import json
import math
import multiprocessing
import os
import subprocess
import sys
import tempfile
import types
import zipfile

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage, sparse
from scipy.spatial import cKDTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import menschen_paket as M

VERSION = 1
S = M.SCALE
TEX = 1024
# Gesichtszüge des Probestücks (MakeHuman targets, Gewicht); «*» = l- und r-
ZUEGE = {
    "f_schlank": {"head/head-oval": 0.45, "cheek/*-cheek-bones-incr": 0.35, "chin/chin-width-decr": 0.35, "nose/nose-scale-horiz-decr": 0.25,
                  "nose/nose-point-up": 0.3, "nose/nose-hump-decr": 0.3, "mouth/mouth-lowerlip-volume-incr": 0.3, "mouth/mouth-upperlip-volume-incr": 0.2,
                  "mouth/mouth-angles-up": 0.35, "eyes/*-eye-height2-incr": 0.12, "eyes/*-eye-corner2-up": 0.2, "head/head-fat-incr": 0.12},
    "m_schlank": {"head/head-rectangular": 0.25, "chin/chin-width-incr": 0.3, "chin/chin-prominent-incr": 0.2, "chin/chin-bones-incr": 0.25,
                  "cheek/*-cheek-bones-incr": 0.25, "nose/nose-hump-incr": 0.15, "nose/nose-scale-horiz-decr": 0.3, "nose/nose-point-width-decr": 0.45, "mouth/mouth-angles-up": 0.25,
                  "head/head-fat-incr": 0.1, "nose/nose-scale-depth-decr": 0.2},
}
U = "expression/units/caucasian/"
FORMEN = {
    "blinzeln_l": {U + "eye-left-closure": 1.0}, "blinzeln_r": {U + "eye-right-closure": 1.0},
    "laecheln": {U + "mouth-corner-puller": 0.8, U + "eye-left-slit": 0.2, U + "eye-right-slit": 0.2},
    "mund_auf": {U + "mouth-open": 0.6}, "mund_rund": {U + "mouth-pursing": 0.8},
    "brauen_hoch": {U + "eyebrows-left-up": 0.8, U + "eyebrows-right-up": 0.8},
    "brauen_zu": {U + "eyebrows-left-down": 0.8, U + "eyebrows-right-down": 0.8}}
# Frisur und Kopfbedeckungen je Körper (Probestück)
PROBE = {"f_schlank": {"haar": ["lang"], "hut": ["muetze", "hut"]}, "m_schlank": {"haar": ["kurz"], "hut": ["cap", "helm"]}}

_lib = None


def lib():
    global _lib
    if _lib is None:
        so = os.path.join(tempfile.mkdtemp(prefix="kopf_"), "strahl.so")
        subprocess.check_call(["gcc", "-O3", "-march=native", "-ffast-math", "-shared", "-fPIC",
                               os.path.join(os.path.dirname(os.path.abspath(__file__)), "kopf_strahl.c"), "-o", so, "-lm"])
        _lib = ctypes.CDLL(so)
    return _lib


def fp(a):
    return a.ctypes.data_as(ctypes.POINTER(ctypes.c_float))


def tri9(P, T):
    a, b, c = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]
    return np.ascontiguousarray(np.hstack([a, b - a, c - a]).astype(np.float32))


def strahlen(t9, o, d, mx=1.0):
    o = np.ascontiguousarray(np.broadcast_to(o, d.shape).astype(np.float32))
    d = np.ascontiguousarray(d.astype(np.float32))
    r = np.zeros(len(d), np.float32)
    lib().strahlen(fp(t9), len(t9), fp(o), fp(d), len(d), ctypes.c_float(mx), fp(r))
    return r


def ao(t9, P, N, n=64, mx=0.05):
    P = np.ascontiguousarray(P.astype(np.float32))
    N = np.ascontiguousarray(N.astype(np.float32))
    t9 = np.ascontiguousarray(t9.astype(np.float32))
    merk = os.environ.get("MW_KOPF_CACHE")                       # nur beim Ausprobieren: gleiche Rechnung nicht wiederholen
    if merk:
        merk = os.path.join(merk, hashlib.md5(P.tobytes() + N.tobytes() + t9.tobytes() + b"%d %f" % (n, mx)).hexdigest() + ".npy")
        if os.path.exists(merk):
            return np.load(merk)
    r = np.zeros(len(P), np.float32)
    lib().ao(fp(t9), len(t9), fp(P), fp(N), len(P), n, ctypes.c_float(mx), fp(r))
    if merk:
        np.save(merk, r)
    return r


def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def norm(v):
    return v / np.maximum(1e-9, np.linalg.norm(v, axis=-1, keepdims=True))


def ziel(data, rel, n):
    """ein target als dichte Verschiebung (Meter); «*» = links und rechts"""
    out = np.zeros((n, 3))
    for r in ([rel.replace("*", s) for s in "lr"] if "*" in rel else [rel]):
        p = os.path.join(data, "targets", r + ".target.gz")
        for line in gzip.open(p, "rt"):
            s = line.split()
            if len(s) == 4 and not line.startswith("#"):
                out[int(s[0])] += [float(x) for x in s[1:]]
    return out * S


# ---------------------------------------------------------------------------------------------------- Netz verfeinern
def verfeinern(F, UVF):
    """Catmull-Clark einmal. F (n,4) Ecken 0..m-1, UVF (n,4,2). -> Matrix (neu x alt), Vierecke, UV je Viereck-Ecke"""
    m = int(F.max()) + 1
    nf = len(F)
    e = np.sort(np.stack([F, np.roll(F, -1, 1)], 2).reshape(-1, 2), 1)
    eu, ei, cnt = np.unique(e, axis=0, return_inverse=True, return_counts=True)
    ei = ei.reshape(nf, 4)
    ne = len(eu)
    I, J, W = [], [], []

    def add(i, j, w):
        I.append(np.asarray(i).ravel()); J.append(np.asarray(j).ravel()); W.append(np.broadcast_to(w, np.shape(i)).ravel())
    Fp = sparse.csr_matrix((np.full(nf * 4, 0.25), (np.repeat(np.arange(nf), 4), F.ravel())), (nf, m))
    inn = cnt == 2
    E = sparse.csr_matrix((np.where(np.repeat(inn, 2), 0.25, 0.5), (np.repeat(np.arange(ne), 2), eu.ravel())), (ne, m))
    EF = sparse.csr_matrix((np.where(inn[ei.ravel()], 0.25, 0.0), (ei.ravel(), np.repeat(np.arange(nf), 4))), (ne, nf))
    E = E + EF @ Fp
    val = np.bincount(F.ravel(), minlength=m).astype(float)
    bnd = np.zeros(m, bool)
    bnd[eu[~inn].ravel()] = True
    VF = sparse.csr_matrix((np.ones(nf * 4), (F.ravel(), np.repeat(np.arange(nf), 4))), (m, nf))
    n = np.maximum(val, 1)
    ein = eu[inn]
    A = sparse.csr_matrix((np.ones(len(ein) * 2), (ein.ravel(), ein[:, ::-1].ravel())), (m, m))
    Vi = sparse.diags((n - 2) / n) + sparse.diags(1 / n ** 2) @ A + sparse.diags(1 / n ** 2) @ VF @ Fp
    eb = eu[~inn]
    Ab = sparse.csr_matrix((np.ones(len(eb) * 2), (eb.ravel(), eb[:, ::-1].ravel())), (m, m))
    nb = np.maximum(np.asarray(Ab.sum(1)).ravel(), 1)
    Vb = sparse.diags(np.full(m, 0.75)) + sparse.diags(0.25 / nb) @ Ab
    Vm = sparse.diags((~bnd).astype(float)) @ Vi + sparse.diags(bnd.astype(float)) @ Vb
    Mx = sparse.vstack([Vm, E, Fp]).tocsr()
    Q, UQ = [], []
    mid = (UVF + np.roll(UVF, -1, 1)) / 2
    c = UVF.mean(1)
    for k in range(4):
        Q.append(np.stack([F[:, k], m + ei[:, k], m + ne + np.arange(nf), m + ei[:, k - 1]], 1))
        UQ.append(np.stack([UVF[:, k], mid[:, k], c, mid[:, k - 1]], 1))
    return Mx, np.vstack(Q), np.vstack(UQ)


def quads_tris(Q):
    return np.vstack([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]])


def rausch(n, sig, seed, wrap=False):
    r = np.random.default_rng(seed).standard_normal((n, n)).astype(np.float32)
    r = ndimage.gaussian_filter(r, sig, mode="wrap")
    return r / r.std()


# ---------------------------------------------------------------------------------------------------- der Kopf
class Kopf:
    def __init__(self, data, key):
        self.data, self.key = data, key
        self.bilder = {}

    def __call__(self, c):
        self.c = c
        data, key = self.data, self.key
        V = c["V"].copy()
        self.k = c["k"]
        n = len(V)
        for t, w in ZUEGE[key].items():
            V += ziel(data, t, n) * w
        V += (ziel(data, U + "eye-left-closure", n) + ziel(data, U + "eye-right-closure", n)) * .06     # Lider entspannt
        self.V = V
        self.sex = c["b"]["sex"]
        self.D = {f: sum(ziel(data, t, n) * w for t, w in d.items()) for f, d in FORMEN.items()}
        self.jh, self.jn, self.js = c["jh"], c["jn"], c["js3"]
        self.eye = {s: V[c["gverts"]("helper-%s-eye" % s)].mean(0) for s in "lr"}
        self.er = float(np.mean([np.linalg.norm(V[c["gverts"]("helper-%s-eye" % s)] - self.eye[s], axis=1).mean() for s in "lr"])) * 0.985
        self.out = {}
        self.haut()
        self.augen()
        self.wimpern()
        self.brauen()
        self.zaehne()
        self.kragen()
        self.haare_und_huete()
        for d in self.out.values():
            d.setdefault("UV2", None)
        return self.out

    # ---- Haut
    def haut(self):
        c, V = self.c, self.V
        VT, FL = c["VT"], [f for f in c["parts"]["Skin"] if len(f) == 4]
        F = np.array([[v for v, _ in f] for f in FL])
        UVF = np.array([[VT[t] for _, t in f] for f in FL])
        vs, loc = np.unique(F, return_inverse=True)
        loc = loc.reshape(F.shape)
        cu = UVF.mean(1)
        art = np.where((cu[:, 0] > 0.63) & (cu[:, 1] > 0.142), 0, np.where(cu[:, 0] > 0.7, 1, np.where(cu[:, 0] < 0.2, 2, 3)))   # 0 Gesicht 1 Mund 2 Augenhöhle 3 Rumpf
        Mx, Q, UQ = verfeinern(loc, UVF)
        art = np.tile(art, 4)
        self.Mx, self.vs = Mx, vs
        P = Mx @ V[vs]
        T = quads_tris(Q)
        N = M.normals(P, T)
        self.P, self.T, self.N = P, T, N
        # Augäpfel verdecken mit
        ey = [self._kugel(s, 10, 14)[:2] for s in "lr"]
        TT = [tri9(P, T)] + [tri9(p, t) for p, t in ey]
        self.t9 = tri9(P, T)
        occ = ao(np.vstack(TT), P, N, 72, 0.045)
        occ = np.clip(occ * 1.12, 0, 1)
        # Ecken = (Punkt, UV, Art)
        key = np.hstack([Q.reshape(-1, 1).astype(float), np.round(UQ.reshape(-1, 2), 6), np.repeat(art, 4)[:, None]])
        uq, idx, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
        vi = uq[:, 0].astype(int)
        uv = uq[:, 1:3]
        ar = uq[:, 3].astype(int)
        Tq = quads_tris(inv.reshape(-1, 4))
        lo, hi = np.array([0.641, 0.149]), np.array([0.994, 0.818])
        uv2 = (uv - lo) / (hi - lo) * 0.98 + 0.01
        W = Mx @ c["W"][vs]
        top = np.argsort(-W, 1)[:, :4]
        tw = np.take_along_axis(W, top, 1)
        tw /= np.maximum(1e-9, tw.sum(1))[:, None]
        self.top, self.tw = top, tw
        self._haut_bild(vi, uv, uv2, Tq[ar[Tq[:, 0]] == 0])
        col = np.ones((len(vi), 4))
        col[:, :3] = occ[vi, None]
        col[ar != 0, 3] = 0.0                                   # ohne Bild: Farbe steht in COLOR
        col[ar == 1, :3] = np.array([0.42, 0.14, 0.13]) * (0.35 + 0.65 * occ[vi][ar == 1, None])
        col[ar == 2, :3] = np.array([0.72, 0.42, 0.38]) * occ[vi][ar == 2, None]
        col[ar == 3, 3] = 0.5                                   # Haut ohne Bild (Halsansatz)
        fo = {}
        for f, d in self.D.items():
            dd = Mx @ d[vs]
            fo[f] = (dd[vi], M.normals(P + dd, T)[vi] - N[vi])
        self.out["Haut"] = {"P": P[vi], "N": N[vi], "UV": np.where(ar[:, None] == 0, np.stack([uv2[:, 0], 1 - uv2[:, 1]], 1), 0.5), "C": col, "J": top[vi],
                            "W": tw[vi], "T": Tq, "mat": "kopf_haut", "formen": fo, "UV2": P[vi][:, 1:3]}
        self.baum = cKDTree(P)

    def delta(self, Pt):
        """Mimik für Punkte nahe der Haut (Brauen, Bart): Mittel der nächsten Haut-Ecken"""
        d, i = self.baum.query(Pt, 6)
        w = 1 / (d + 1e-4) ** 2
        w /= w.sum(1)[:, None]
        fo = {}
        for f, D in self.D.items():
            dd = self.Mx @ D[self.vs]
            fo[f] = ((dd[i] * w[..., None]).sum(1), np.zeros((len(Pt), 3)))
        return fo

    def ansatz(self, P):
        """Haaransatz: > 0 = Kopfhaut mit Haar (Abstand in m über der Linie)"""
        E = (self.eye["l"] + self.eye["r"]) / 2
        w = np.degrees(np.abs(np.arctan2(P[..., 0], P[..., 2] - 0.05)))
        if self.sex == "f":
            t = [(0, .063), (20, .062), (38, .053), (52, .036), (62, .012), (72, -.004), (84, .004), (92, .024), (106, .022), (118, -.004), (132, -.045), (150, -.07), (180, -.074)]
        else:
            t = [(0, .061), (16, .061), (30, .066), (42, .055), (54, .034), (64, .006), (74, -.022), (84, -.022), (91, .022), (106, .022), (118, -.004), (132, -.042), (150, -.062), (180, -.066)]
        a = np.array(t)
        return P[..., 1] - (E[1] + np.interp(w, a[:, 0], a[:, 1]) * self.k)

    def _haut_bild(self, vi, uv, uv2, T):
        n = TEX
        c = self.c
        px = np.stack([uv2[:, 0] * n - .5, (1 - uv2[:, 1]) * n - .5], 1)
        at = np.hstack([self.P[vi], uv])
        A = np.zeros((n, n, 5), np.float32)
        da = np.zeros((n, n), bool)
        for a, b, d in T:
            p = px[[a, b, d]]
            x0, y0 = np.maximum(np.floor(p.min(0)).astype(int), 0)
            x1, y1 = np.minimum(np.ceil(p.max(0)).astype(int), n - 1)
            if x1 < x0 or y1 < y0:
                continue
            xx, yy = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
            den = (p[1, 0] - p[0, 0]) * (p[2, 1] - p[0, 1]) - (p[2, 0] - p[0, 0]) * (p[1, 1] - p[0, 1])
            if abs(den) < 1e-9:
                continue
            u = ((xx - p[0, 0]) * (p[2, 1] - p[0, 1]) - (p[2, 0] - p[0, 0]) * (yy - p[0, 1])) / den
            v = ((p[1, 0] - p[0, 0]) * (yy - p[0, 1]) - (xx - p[0, 0]) * (p[1, 1] - p[0, 1])) / den
            m = (u >= -.02) & (v >= -.02) & (u + v <= 1.02)
            if m.any():
                A[yy[m], xx[m]] = at[a] * (1 - u - v)[m, None] + at[b] * u[m, None] + at[d] * v[m, None]
                da[yy[m], xx[m]] = True
        ii = ndimage.distance_transform_edt(~da, return_distances=False, return_indices=True)
        A = A[ii[0], ii[1]]
        X = A[..., :3]
        k = self.k

        def maske(nm):
            im = np.array(Image.open(os.path.join(self.data, "textures", "mpfb_%s.jpg" % nm)).convert("L"), np.float32) / 255
            return ndimage.map_coordinates(im, [(1 - A[..., 4]) * (im.shape[0] - 1), A[..., 3] * (im.shape[1] - 1)], order=1)
        lip = ndimage.gaussian_filter(maske("lips"), 1.6)
        lid = ndimage.gaussian_filter(maske("eyelids"), 5)
        ohr = ndimage.gaussian_filter(maske("ears"), 4)
        E = (self.eye["l"] + self.eye["r"]) / 2
        nase = self.P[np.argmax(self.P[:, 2] - 50 * (np.abs(self.P[:, 0]) > .01))]
        lm = X[lip > .7]
        mund = lm.mean(0)

        def fleck(p, r, spiegel=True):
            q = X.copy()
            if spiegel:
                q[..., 0] = np.abs(q[..., 0])
            return np.exp(-(((q - p) / r) ** 2).sum(-1))
        ax = np.abs(X[..., 0])
        m = np.ones((n, n, 3), np.float32)

        def mal(w, f):
            m[...] *= 1 + np.clip(w, 0, 1)[..., None] * (np.array(f, np.float32) - 1)
        gross, mitt, fein = rausch(n, 40, 1), rausch(n, 11, 2), rausch(n, 2.2, 3)
        wang = fleck(np.array([.041, E[1] - .036 * k, E[2] + .012]), np.array([.021, .017, .03]))
        nasp = fleck(nase, np.array([.014, .012, .016]))
        kinn = fleck(np.array([0, mund[1] - .031 * k, mund[2] - .01]), np.array([.02, .012, .03]))
        stirn = fleck(np.array([0, E[1] + .045 * k, E[2] + .02]), np.array([.05, .025, .05]))
        f = self.sex == "f"
        mal(wang * (.50 + .16 * mitt), (1.03, .80, .78) if f else (1.0, .84, .80))
        mal(nasp * .5, (1.02, .80, .76))
        mal(kinn * .35, (1.02, .87, .84))
        mal(ohr * .55, (1.03, .78, .74))
        mal(stirn * .35, (1.03, 1.0, .93))
        # unter den Augen, Lider, Augenwinkel
        aug = fleck(np.array([.030, E[1] - .016 * k, E[2] + .012]), np.array([.017, .007, .03]))
        mal(aug * .5, (.90, .82, .86))
        mal(lid * (.55 if f else .45), (.88, .72, .68))
        wink = fleck(np.array([.0155, E[1] - .001, E[2] + .012]), np.array([.005, .005, .012]))
        mal(wink * .7, (.98, .70, .66))
        # Fleckigkeit, feine Adern, einzelne Male
        m *= (1 + gross[..., None] * np.array([.012, .02, .022]) + mitt[..., None] * np.array([.012, .022, .02]) + fein[..., None] * .012)
        rng = np.random.default_rng(11 if f else 23)
        ys, xs = np.where(da & (X[..., 2] > .06) & (lip < .1))
        for _ in range(9 if f else 14):
            i = rng.integers(len(ys))
            r = rng.uniform(1.0, 2.1)
            yy, xx = np.ogrid[:n, :n]
            mal(np.exp(-((yy - ys[i]) ** 2 + (xx - xs[i]) ** 2) / r ** 2) * rng.uniform(.25, .7), (.55, .42, .38))
        # Bartschatten (rasiert)
        if not f:
            unten = ss(E[1] - .040 * k, E[1] - .056 * k, X[..., 1] + ax * .45 - .012) * ss(.052, .075, X[..., 2] + .02)
            hals = ss(mund[1] - .085 * k, mund[1] - .055 * k, X[..., 1])
            schn = fleck(np.array([0, mund[1] + .0155 * k, mund[2]]), np.array([.026, .0065, .04]))
            bart = np.clip(unten * hals * (X[..., 1] < mund[1] + .006 + ax * .5) + schn, 0, 1)
            bart = ndimage.gaussian_filter(bart, 7) * (1 - np.clip(lip * 1.4, 0, 1))
            stop = np.clip(rausch(n, .65, 5) * .5, 0, 1.4)
            self.bart = bart
            mal(bart * .55, (.80, .84, .90))
            mal(bart * stop * .4, (.45, .42, .42))
        # Lippen: Farbe, Rand, Fältchen
        lf = np.sin(X[..., 0] * 2 * np.pi / .0016 + mitt * 1.2) * .5 + .5
        mal(np.clip(lip * 1.15, 0, 1) * (1 - .16 * lf), (.93, .60, .58) if f else (.90, .70, .66))
        # Haaransatz (Alpha): Kopfhaut unter dem Haar, weicher unregelmässiger Rand; Brauen-Grund
        h = self.ansatz(X) + (mitt * .0022 + fein * .0012 + rausch(n, 5, 8) * .0016) * k
        a = ss(-.004, .010, h)
        br = np.zeros((n, n))
        L = self.brau_linie(60)
        bt = cKDTree(L[:, :2])
        dd, ix = bt.query(np.stack([ax, X[..., 1]], -1).reshape(-1, 2))
        dd, ix = dd.reshape(n, n), ix.reshape(n, n)
        t = ix / 59.0
        w = self.brau_breite(t)
        br = ss(w * 1.15, w * .35, dd) * ss(0, .12, t) * (X[..., 2] > .08) * (.42 if f else .44)
        a = np.maximum(a, br * np.clip(.75 + fein * .25, 0, 1.2))
        # Höhe / Rauheit / Durchscheinen
        por = ndimage.gaussian_filter(np.random.default_rng(9).standard_normal((n, n)), 1.1)
        por /= por.std()
        por = -np.clip(por - .5, 0, 2)
        ph = .5 + por * (.08 + .10 * nasp + .07 * wang) * (1 - lip) + rausch(n, 3.5, 13) * .025 * (1 - lip) + lip * (lf - .5) * .28 + (fein * .03 if not f else 0)
        rau = .56 - .12 * nasp - .07 * stirn - .22 * np.clip(lip, 0, 1) - .04 * wang + .03 * mitt * .5 + .10 * lid
        dur = np.clip(.35 + ohr * .65 + nasp * .4 + lip * .2, 0, 1)
        rgb = np.clip(m * .6, 0, 1)
        im = np.dstack([rgb, np.clip(a, 0, 1)])
        self.bilder["haut_%s" % self.key] = Image.fromarray((im * 255 + .5).astype(np.uint8), "RGBA")
        self.bilder["haut_%s_h" % self.key] = Image.fromarray((np.clip(np.dstack([ph, rau, dur]), 0, 1) * 255).astype(np.uint8), "RGB")

    # ---- Brauen
    def brau_linie(self, n):
        t = np.linspace(0, 1, n)
        E = self.eye["l"]
        k = self.k
        f = self.sex == "f"
        x = E[0] + (-.0185 + .0445 * t) * k
        bog = np.sin(np.clip(t / .66, 0, 1) * np.pi / 2) * (.0058 if f else .0036) - np.clip((t - .66) / .34, 0, 1) ** 1.6 * (.0085 if f else .0065)
        y = E[1] + (.0168 if f else .0158) * k + bog * k
        return np.stack([x, y], 1)

    def brau_breite(self, t):
        f = self.sex == "f"
        return ((.0028 if f else .0034) * np.interp(t, [0, .15, .55, 1], [.8, 1.05, .95, .25])) * self.k

    def vorn(self, xy):
        """Punkt auf der Haut von vorn gesehen + Normale"""
        o = np.stack([xy[:, 0], xy[:, 1], np.full(len(xy), .3)], 1)
        d = np.tile([0., 0, -1], (len(xy), 1))
        r = strahlen(self.t9, o, d, 1.)
        p = o + d * r[:, None]
        _, i = self.baum.query(p, 4)
        return p, norm(self.N[i].mean(1))

    def haerchen(self, P0, D0, D1, N, l, b, seg=3):
        """einzelne Haare als spitze Bänder: Wurzel, Richtung am Anfang / Ende, Normale, Länge, Breite"""
        n = len(P0)
        s = np.linspace(0, 1, seg + 1)
        pts = [P0]
        for i in range(seg):
            d = norm(D0 * (1 - (i + .5) / seg) + D1 * (i + .5) / seg)
            pts.append(pts[-1] + d * (l / seg)[:, None])
        pts = np.stack(pts, 1)
        tan = norm(np.gradient(pts, axis=1))
        sd = norm(np.cross(tan, N[:, None, :]))
        w = (b[:, None] * (1 - s[None] ** 1.5))[..., None] * .5
        L, R = pts - sd * w, pts + sd * w
        P = np.stack([L, R], 2).reshape(n, -1, 3)
        nr = np.repeat(norm(N[:, None] * 1.0 + np.zeros_like(tan)), 2, 1).reshape(n, -1, 3)
        T = []
        for i in range(seg):
            a = i * 2
            T += [(a, a + 1, a + 2), (a + 1, a + 3, a + 2)]
        T = (np.array(T)[None] + (np.arange(n) * (seg + 1) * 2)[:, None, None]).reshape(-1, 3)
        return P.reshape(-1, 3), nr.reshape(-1, 3), T, np.tile(np.repeat(s, 2), n)

    def starr(self, P, N, T, uv=None, C=None, mat="", formen=None, J=None, W=None, uv2=None):
        n = len(P)
        return {"P": P, "N": N, "UV": np.zeros((n, 2)) if uv is None else uv, "C": np.ones((n, 4)) if C is None else C,
                "J": np.tile([self.jh, 0, 0, 0], (n, 1)) if J is None else J, "W": np.tile([1., 0, 0, 0], (n, 1)) if W is None else W, "T": T, "mat": mat,
                "formen": formen, "UV2": uv2}

    def brauen(self):
        rng = np.random.default_rng(4)
        f = self.sex == "f"
        n = 250 if f else 300
        Ps, Ns, Ts, Cs = [], [], [], []
        o = 0
        L = self.brau_linie(200)
        for sx in (1, -1):
            t = rng.uniform(0, 1, n) ** .92
            q = rng.uniform(-1, 1, n)
            xy = np.stack([np.interp(t, np.linspace(0, 1, 200), L[:, i]) for i in (0, 1)], 1)
            xy[:, 1] += q * self.brau_breite(t) * .85
            xy[:, 0] *= sx
            p, nn = self.vorn(xy)
            # innen nach oben, dann nach aussen gekämmt; obere Haare neigen sich nach unten
            w = np.radians(np.interp(t, [0, .12, .4, 1], [78, 50, 20, -22]) - q * 14 + rng.normal(0, 8, n))
            d0 = np.stack([np.cos(w) * sx, np.sin(w), np.zeros(n)], 1)
            d1 = np.stack([np.cos(w - .35) * sx, np.sin(w - .35), np.zeros(n)], 1)
            d0 = norm(d0 - nn * (d0 * nn).sum(1)[:, None] + nn * .16)
            d1 = norm(d1 - nn * (d1 * nn).sum(1)[:, None] - nn * .04)
            l = rng.uniform(.0055, .0085, n) * np.interp(t, [0, .2, 1], [.8, 1, .75])
            P, N, T, s = self.haerchen(p, d0, d1, nn, l, rng.uniform(.00028, .00045, n) * (1 if f else 1.1))
            Ps.append(P); Ns.append(N); Ts.append(T + o); Cs.append(np.repeat(rng.uniform(.75, 1.15, n), 8) * .8)
            o += len(P)
        P = np.vstack(Ps)
        c = np.ones((len(P), 4))
        c[:, :3] = np.clip(np.concatenate(Cs), 0, 1)[:, None]
        self.out["Brauen"] = self.starr(P, np.vstack(Ns), np.vstack(Ts), C=c, mat="kopf_haerchen", formen=self.delta(P))

    # ---- Augen
    def _kugel(self, s, nr, ns, w=1.75):
        """Augapfel (vorn, mit Hornhaut-Wölbung)"""
        ec, er = self.eye[s], self.er
        P, D = [], []
        for i in range(nr + 1):
            a = w * (i / nr) ** 1.25
            for j in range(ns):
                t = 2 * np.pi * j / ns
                D.append([math.sin(a) * math.cos(t), math.sin(a) * math.sin(t), math.cos(a)])
        D = np.array(D)
        a = np.arccos(np.clip(D[:, 2], -1, 1))
        P = ec + D * (er * (1 + .055 * ss(.52, .2, a)))[:, None]
        T = []
        for i in range(nr):
            for j in range(ns):
                q, r = i * ns + j, i * ns + (j + 1) % ns
                T += [(q, q + ns, r), (r, q + ns, r + ns)]
        return P, np.array(T), D

    def augen(self):
        Ps, Ds, Ts, Cs, o = [], [], [], [], 0
        for s in "lr":
            P, T, D = self._kugel(s, 22, 36)
            oc = ao(self.t9, P + D * .0004, D, 80, .02)
            oc = .12 + .88 * ss(.12, .72, oc)
            Ps.append(P); Ds.append(D); Ts.append(T + o); Cs.append(oc)
            o += len(P)
        P, D = np.vstack(Ps), np.vstack(Ds)
        c = np.ones((len(P), 4))
        c[:, :3] = np.concatenate(Cs)[:, None]
        c[:, 3] = np.repeat([1., 0.], len(P) // 2)              # links / rechts
        self.out["Augen"] = self.starr(P, D, np.vstack(Ts), uv=D[:, :2] * [.5, -.5] + .5, C=c, mat="kopf_auge")

    def wimpern(self):
        c, V = self.c, self.V
        rng = np.random.default_rng(6)
        Ps, Ns, Ts, Fs, o = [], [], [], [], 0
        f = self.sex == "f"
        for s in "lr":
            for nr, n, ln, br in ((2, 74 if f else 58, .0078 if f else .0056, .00026 if f else .00020), (1, 34, .0036 if f else .0028, .00016)):
                hv = np.array(c["gverts"]("helper-%s-eyelashes-%d" % (s, nr)))
                x0 = V[hv, 0]
                e = self.eye[s]
                dist = np.linalg.norm(V[hv] - e, axis=1)
                sx = np.sign(e[0])
                xs = np.linspace(np.abs(x0).min() + .0016, np.abs(x0).max() - .0035, 14)
                ba, ti = [], []
                for x in xs:
                    w = np.exp(-((np.abs(x0) - x) / .0016) ** 2) + 1e-9
                    wb = w * np.exp(-(dist - dist.min()) / .0011)
                    wt = w * np.exp((dist - dist.max()) / .0011)
                    ba.append(wb / wb.sum()); ti.append(wt / wt.sum())
                ba, ti = np.array(ba), np.array(ti)
                t = np.sort(rng.uniform(0, 1, n))
                I = np.array([np.interp(t, np.linspace(0, 1, 14), np.eye(14)[i]) for i in range(14)]).T
                ba, ti = I @ ba, I @ ti
                rnd = rng.normal(0, .12, (n, 3))
                laen = ln * rng.uniform(.75, 1.1, n) * np.interp(t, [0, .3, .8, 1], [.6, .9, 1.1, .95])

                def bau(VV):
                    B, Ti = ba @ VV[hv], ti @ VV[hv]
                    d0 = norm(Ti - B)
                    d0[:, 0] += sx * (t - .42) * .9
                    auf = .25 if nr == 2 else -.1
                    d1 = norm(d0 + np.array([0, auf * 3.2, .1]) + rnd)
                    d0 = norm(d0 + np.array([0, -.10 if nr == 2 else 0, .25]) + rnd * .5)
                    return self.haerchen(B, d0, d1, np.tile([0., .35, .94], (n, 1)), laen, np.full(n, br * 2))
                P, N, T, _ = bau(V)
                Fs.append({g: bau(V + D)[0] - P for g, D in self.D.items()})
                Ps.append(P); Ns.append(N); Ts.append(T + o)
                o += len(P)
        P = np.vstack(Ps)
        cc = np.ones((len(P), 4))
        cc[:, :3] = .1
        self.out["Wimpern"] = self.starr(P, np.vstack(Ns), np.vstack(Ts), C=cc, mat="kopf_wimper",
                                         formen={g: (np.vstack([q[g] for q in Fs]), np.zeros((len(P), 3))) for g in self.D})

    def zaehne(self):
        c, V = self.c, self.V
        Ps, Ns, Ts, Cs, vis, o = [], [], [], [], [], 0
        for h, col in (("helper-upper-teeth", (.80, .76, .68)), ("helper-lower-teeth", (.74, .70, .62)), ("helper-tongue", (.62, .26, .25))):
            fl = [c["faces"][i][1] for i in c["groups"][h]]
            vi = sorted({v for f in fl for v, _ in f})
            ix = {v: i for i, v in enumerate(vi)}
            T = np.array([[ix[a] for a in t] for f in fl for t in M.tri_of([[v for v, _ in f]])])
            P = V[vi]
            Ps.append(P); Ns.append(M.normals(P, T)); Ts.append(T + o); Cs.append(np.tile(col, (len(P), 1))); vis += vi
            o += len(P)
        P = np.vstack(Ps)
        cc = np.ones((len(P), 4))
        cc[:, :3] = np.vstack(Cs) * (.45 + .55 * ss(self.eye["l"][2] - .02, self.eye["l"][2] + .02, P[:, 2]))[:, None]
        vis = np.array(vis)
        self.out["Zaehne"] = self.starr(P, np.vstack(Ns), np.vstack(Ts), C=cc, mat="kopf_mund",
                                        formen={g: (D[vis], np.zeros((len(P), 3))) for g, D in self.D.items()})

    def kragen(self):
        """weicher Stehkragen: deckt den gezackten Rand der Jacke am Hals (Farbe der Jacke)"""
        c = self.c
        k = self.k
        n0, h0 = c["bones"]["neck_01"]["head"], c["bones"]["Head"]["head"]
        ax = norm(h0 - n0)
        X = np.array([1., 0, 0])
        Z = norm(np.cross(X, ax))
        nc = 73
        t = np.linspace(0, 2 * np.pi, nc)
        d = np.sin(t)[:, None] * X + np.cos(t)[:, None] * Z
        if Z[2] < 0:
            d = np.sin(t)[:, None] * X - np.cos(t)[:, None] * Z
        A = np.stack([np.ones_like(t)] + [f(i * t) for i in (1, 2, 3) for f in (np.cos, np.sin)], 1)

        def r(h):
            o = n0 + ax * h
            q = .25 - strahlen(self.t9, o + d * .25, -d, .25)
            q = np.clip(q, .03, .105)
            return A @ np.linalg.lstsq(A, q, rcond=None)[0]
        vo = np.cos(t)
        rm = r(.020 * k)
        hoch = (.046 - .022 * np.clip(vo, 0, 1) ** 2) * k                  # vorn etwas tiefer
        fuss = (-.020 - .022 * np.clip(vo, 0, 1)) * k
        R, U_, s = [], [], [(0., .046, 0), (.22, .026, 0), (.45, .0125, 0), (.75, .0115, 0), (.95, .0118, 0), (1.03, .0098, 0), (1.0, .0072, 0), (.8, .0060, 0), (.4, .0050, 0)]
        for a, w, _ in s:
            h = fuss + (hoch - fuss) * a
            R.append(n0 + ax * h[:, None] + d * (rm + w * k)[:, None])
        R = np.array(R)
        i = np.arange(R.shape[0] * nc).reshape(-1, nc)
        T = np.vstack([np.stack([i[:-1, :-1].ravel(), i[:-1, 1:].ravel(), i[1:, 1:].ravel()], 1), np.stack([i[:-1, :-1].ravel(), i[1:, 1:].ravel(), i[1:, :-1].ravel()], 1)])
        P = R.reshape(-1, 3)
        N = M.normals(P, T)
        q = N[i[:, 0]] + N[i[:, -1]]
        N[i[:, 0]] = N[i[:, -1]] = norm(q)
        if ((N * np.tile(d, (len(s), 1)))[:nc * 4].sum(1)).mean() < 0:
            N, T = -N, T[:, ::-1]
        weg = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(R, axis=0), axis=2).mean(1))])
        UV = np.stack(np.broadcast_arrays((t * rm.mean())[None], weg[:, None]), -1).reshape(-1, 2)
        C = np.ones((len(P), 4))
        C[:, :3] = np.repeat([.72, .9, .97, 1, 1, .95, .7, .5, .3], nc)[:, None]
        naht = np.abs(np.tile(vo, len(s))) > .9985
        C[naht & (np.tile(vo, len(s)) > 0), :3] *= .55                      # Reissverschluss vorn
        wk = np.repeat([0, .1, .3, .45, .55, .55, .55, .45, .3], nc)
        self.out["Kragen"] = self.starr(P, N, T, uv=UV, C=C, mat="kragen", J=np.tile([self.jn, self.js, 0, 0], (len(P), 1)),
                                        W=np.stack([wk, 1 - wk, wk * 0, wk * 0], 1))

    # ---- Kopfbedeckungen und Haare (koepfe_huete.py, koepfe_haare.py)
    def haare_und_huete(self):
        import koepfe_haare as HA
        import koepfe_huete as HU
        for hn in PROBE[self.key]["haar"]:
            st = HA.straehnen(self, hn)
            self.out["Haar_" + hn] = HA.netz(self, st, None)
            for h in PROBE[self.key]["hut"]:
                hut = HU.HUETE[h](self)
                for pn, d in hut.teile.items():
                    self.out["Hut_%s_%s" % (h, pn)] = d
                self.out["Haar_%s_%s" % (hn, h)] = HA.netz(self, st, hut)
                self.info = getattr(self, "info", {})
                self.info[h] = {"ebene": hut.ebene()}


def auge_bild(n=512):
    """Augapfel von vorn (Einheitsscheibe): Lederhaut mit Äderchen, Iris in Grau (Farbe setzt der Simulator), Alpha = Iris"""
    y, x = np.mgrid[0:n, 0:n]
    x = (x + .5) / n * 2 - 1
    y = (y + .5) / n * 2 - 1
    r = np.hypot(x, y)
    a = np.arctan2(y, x)
    ri = .425
    rng = np.random.default_rng(3)
    W = 1024
    st = sum(ndimage.gaussian_filter1d(rng.standard_normal(W), s, mode="wrap") * math.sqrt(s) for s in (1.2, 2.5, 6))
    st /= st.std()
    st2 = ndimage.gaussian_filter1d(rng.standard_normal(W), 3, mode="wrap")
    st2 /= st2.std()
    ai = ((a + np.pi) / (2 * np.pi) * W + 6 * np.sin(r * 30))
    fas = ndimage.map_coordinates(st, [ai % (W - 1)], order=1)
    fas2 = ndimage.map_coordinates(st2, [ai % (W - 1)], order=1)
    q = r / ri
    iris = .62 + .15 * fas * ss(.28, .5, q) + .18 * ss(.62, .40, q + fas2 * .04) - .10 * ss(.62, .8, q)
    iris *= 1 - .72 * ss(.80, 1.0, q + fas2 * .012)                 # dunkler Rand
    pup = ss(.335, .375, q)
    iris = np.clip(iris, .04, 1.2) * pup + .008
    sk = np.array([.80, .765, .73])[None, None] * (1 - .10 * ss(.45, .95, r))[..., None]
    ad = np.zeros((n, n), np.float32)
    im = Image.new("L", (n, n), 0)
    dr = ImageDraw.Draw(im)
    for _ in range(46):
        w = rng.choice([0, np.pi]) + rng.normal(0, .5)
        p = np.array([math.cos(w), math.sin(w)]) * .98
        d = -p + rng.normal(0, .3, 2)
        for _s in range(rng.integers(10, 26)):
            d = d / np.linalg.norm(d) + rng.normal(0, .42, 2)
            q2 = p + d / np.linalg.norm(d) * .018
            if np.hypot(*q2) < .52:
                break
            dr.line([tuple((p + 1) * n / 2), tuple((q2 + 1) * n / 2)], fill=int(rng.uniform(50, 150)), width=1)
            p = q2
    ad = ndimage.gaussian_filter(np.array(im, np.float32) / 255, .8)
    sk = sk * (1 - ad[..., None] * np.array([.12, .5, .5]))
    sk *= 1 - ss(.6, 1.0, np.abs(x))[..., None] * np.array([.04, .16, .17])
    m = ss(1.035, .955, q)
    rgb = sk * (1 - m[..., None]) + iris[..., None] * m[..., None]
    return Image.fromarray((np.clip(np.dstack([rgb, m]), 0, 1) * 255).astype(np.uint8), "RGBA")


def ein_kopf(data, key, base, rig, wts, masks, qr):
    K = Kopf(data, key)
    glb, _ = M.build_body(data, key, M.BODIES[key], base, rig, wts, masks, qr, K)
    return glb, types.SimpleNamespace(info=K.info, out={n: {"T": d["T"]} for n, d in K.out.items()}, bilder=K.bilder)


def main():
    data, fig_zip, out_zip = sys.argv[1:4]
    import koepfe_haare as HA
    import koepfe_huete as HU
    base = M.load_obj(os.path.join(data, "3dobjs", "base.obj"))
    rig = json.load(open(os.path.join(data, "rigs", "standard", "rig.game_engine.json")))
    wts = json.load(open(os.path.join(data, "rigs", "standard", "weights.game_engine.json")))["weights"]
    masks = {m: np.array(Image.open(os.path.join(data, "textures", "mpfb_%s.jpg" % m)).convert("L").resize((512, 512)), np.float32)
             for m in ("lips", "fingernails", "toenails", "eyelids", "ears")}
    qr = M.quaternius_rest(fig_zip)
    man = {"version": VERSION, "name": "Köpfe der Spielfigur (Probestück)", "license": "CC0 1.0 (MakeHuman / MPFB2; Rest MoveEye, CC0)", "koepfe": {}, "bilder": []}
    bilder = {"auge": auge_bild(), "straehne": HA.bild()}
    bilder.update(HU.bilder())
    fest = zipfile.ZipInfo
    zb = io.BytesIO()
    with zipfile.ZipFile(zb, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        def rein(nm, d):
            i = fest(nm, (2026, 12, 22, 0, 0, 0))
            i.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(i, d)
        with multiprocessing.get_context("fork").Pool(2) as pool:
            fertig = pool.starmap(ein_kopf, [(data, key, base, rig, wts, masks, qr) for key in PROBE])
        for key, (glb, K) in zip(PROBE, fertig):
            rein("kopf_%s.glb" % key, glb)
            man["koepfe"][key] = {"file": "kopf_%s.glb" % key, "haare": PROBE[key]["haar"], "huete": K.info, "formen": list(FORMEN),
                                  "teile": {n: len(d["T"]) for n, d in K.out.items()}}
            bilder.update(K.bilder)
            print(key, {n: len(d["T"]) for n, d in K.out.items()}, "%d KB" % (len(glb) // 1024))
        for n, im in bilder.items():
            b = io.BytesIO()
            im.save(b, "WEBP", quality=92, method=5, exact=True)
            rein(n + ".webp", b.getvalue())
            man["bilder"].append(n)
            print("  Bild %-18s %4d KB" % (n, len(b.getvalue()) // 1024))
        rein("LIZENZ.txt", "Köpfe der Spielfigur für den MoveEye-Simulator (werkzeuge/koepfe_paket.py)\n\nKopfform, Formen (targets), Gewichte, Masken: "
             "MakeHuman / MPFB2, https://github.com/makehumancommunity/mpfb2 (src/mpfb/data, CC0 1.0)\nBilder, Haare, Kopfbedeckungen: gerechnet (MoveEye), CC0 1.0\n")
        rein("koepfe.json", json.dumps(man, indent=1, ensure_ascii=False))
    open(out_zip, "wb").write(zb.getvalue())
    print("%s: %.2f MB" % (out_zip, len(zb.getvalue()) / 1048576.))


if __name__ == "__main__":
    main()
