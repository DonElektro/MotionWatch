#!/usr/bin/env python3
"""Kuh, Pferd, Schaf, Ziege, Steinbock, Gämse und Luchs für den Simulator (haeuser-3, Punkt 5), feiner als tier_modelle.py.

Quelle: dieselbe freie Sammlung (CC0) und dieselbe öffentliche Kopie wie tier_modelle.py; Prüfsummen dort in QUELLE.
Was hier dazukommt (alles im Code, keine Handarbeit):
  1. Netz verschweissen, lange Kanten teilen und runden (statt der groben Flächen des Originals).
  2. Füsse: die freien IK-Knochen hängen am Unterlauf (FrontFoot / FrontToe …). Nach dem Umformen werden die Beine je Bild der
     Bewegung so gebeugt, dass jeder Huf dort steht, wo er im Original steht (gleiche Stellung, mit der Beinlänge skaliert):
     kein Huf im Boden, kein Rutschen im Stand.
  3. Selbst gebaut: Hörner, Bart, Mähne, Euter, Wolle, Pinselohren, Backenbart.
  4. Kleine Datei: weniger Zwischenbilder, Drehungen und Gewichte in kleinen Zahlen, das GLB mit gzip gepackt
     (in Godot: PackedByteArray.decompress_dynamic(-1, FileAccess.COMPRESSION_GZIP)).
  5. Kennzahlen dazu: walk_v / gallop_v (Tempo ohne Rutschen), «umriss» (äusserste Punkte der Haut je Knochen, für den
     Rahmen der Trainingsbilder) und «grob» (Dreiecke der groben Fassung für die Ferne, aus denselben Punkten).
Vertex-Alpha: bei der Kuh Maske «Fleck (1) / weiss (0)» für den Schalter «kante» von maggie_fell.gdshader, sonst Fell (1) / fest (0).

Aufruf: python3 werkzeuge/tier_hof.py ORDNER_MIT_DEN_GLTF [ART …] [--nach ORDNER]   (ohne ART: alle)
"""
import gzip
import json
import math
import struct
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tier_modelle as tm  # noqa: E402
from tier_modelle import noise3, sst  # noqa: E402

ANIM = {"Walk": 20, "Gallop": 24, "Idle": 8, "Idle_2": 8, "Idle_2_HeadLow": 8, "Eating": 15}     # Name -> Bilder pro Sekunde
FUSS = {"IKFrontLeg": "FrontFoot", "FF": "FrontToe", "IKBackLeg": "BackFoot", "FFB": "BackToe"}
TORSO = ["Torso", "Torso2", "Torso3", "Back"]
SEITEN = ("L", "R")


# ---- Drehungen -------------------------------------------------------------------------------------------------------
def q_mul(a, b):
    ax, ay, az, aw = np.moveaxis(a, -1, 0)
    bx, by, bz, bw = np.moveaxis(b, -1, 0)
    return np.stack([aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx,
                     aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz], -1)


def q_inv(a):
    return a * np.array([-1.0, -1.0, -1.0, 1.0])


def q_rot(q, v):
    u = q[..., :3]
    t = 2.0 * np.cross(u, v)
    return v + q[..., 3:4] * t + np.cross(u, t)


def q_von_zu(a, b):
    """kürzeste Drehung von Richtung a nach b"""
    a = a / np.linalg.norm(a, axis=-1, keepdims=True)
    b = b / np.linalg.norm(b, axis=-1, keepdims=True)
    q = np.concatenate([np.cross(a, b), 1.0 + np.sum(a * b, -1, keepdims=True)], -1)
    return q / np.linalg.norm(q, axis=-1, keepdims=True)


def q_achse(ax, w):
    ax = ax / np.linalg.norm(ax, axis=-1, keepdims=True)
    return np.concatenate([ax * np.sin(w / 2)[..., None], np.cos(w / 2)[..., None]], -1)


class Skelett:
    """Skelett und Bewegungen als Tabellen: je Bewegung Zeiten, je Knochen Verschiebung (n, 3) und Drehung (n, 4)"""

    def __init__(self, t):
        self.t = t
        nd = t.d["nodes"]
        self.namen = {ni: nd[ni]["name"] for ni in t.joints}
        self.nr = {v: k for k, v in self.namen.items()}
        self.ordnung = []

        def dazu(ni):
            if ni in self.ordnung or ni not in t.joints:
                return
            dazu(t.parent.get(ni))
            self.ordnung.append(ni)
        for ni in t.joints:
            dazu(ni)
        self.vater = {ni: t.parent.get(ni) if t.parent.get(ni) in t.joints else None for ni in t.joints}
        self.T0 = {ni: np.array(nd[ni].get("translation", [0, 0, 0]), float) for ni in t.joints}
        self.R0 = {ni: np.array(nd[ni].get("rotation", [0, 0, 0, 1]), float) for ni in t.joints}
        oben = {t.parent.get(ni) for ni in t.joints} - set(t.joints)
        for o in oben:
            m = tm.trs(nd[o])
            assert np.abs(m - np.eye(4)).max() < 1e-4, "Wurzel nicht neutral"
        self.anim = {}
        for a in t.d["animations"]:
            n = tm.ANIM_ALIAS.get(a["name"], a["name"])
            if n in ANIM:
                self.anim[n] = self._lesen(a, ANIM[n])

    def _lesen(self, a, fps):
        acc = self.t.acc
        ende = max(float(acc(s["input"]).max()) for s in a["samplers"])
        n = max(2, int(round(ende * fps)) + 1)
        z = np.linspace(0.0, ende, n)
        tab = {ni: [np.repeat(self.T0[ni][None], n, 0), np.repeat(self.R0[ni][None], n, 0)] for ni in self.T0}
        for c in a["channels"]:
            ni, path = c["target"]["node"], c["target"]["path"]
            if ni not in tab or path == "scale":
                continue
            s = a["samplers"][c["sampler"]]
            x = acc(s["input"]).astype(float).reshape(-1)
            y = acc(s["output"]).astype(float)
            if path == "rotation":
                y = y.copy()
                for i in range(1, len(y)):
                    if np.dot(y[i], y[i - 1]) < 0:
                        y[i] = -y[i]
            v = np.stack([np.interp(z, x, y[:, k]) for k in range(y.shape[1])], 1)
            if path == "rotation":
                v /= np.linalg.norm(v, axis=1, keepdims=True)
                tab[ni][1] = v
            else:
                tab[ni][0] = v
        return z, tab

    def global_(self, tab):
        """Lage aller Knochen: {Knoten: (Ort, Drehung)}"""
        g = {}
        for ni in self.ordnung:
            T, R = tab[ni]
            p = self.vater[ni]
            if p is None:
                g[ni] = (T, R)
            else:
                g[ni] = (g[p][0] + q_rot(g[p][1], T), q_mul(g[p][1], R))
        return g

    def ruhe(self):
        return self.global_({ni: [self.T0[ni][None], self.R0[ni][None]] for ni in self.T0})

    def fuesse_umhaengen(self):
        """IK-Knochen der Füsse an den Unterlauf hängen und umbenennen; die Bewegungen werden umgerechnet"""
        t, nd = self.t, self.t.d["nodes"]
        r = self.ruhe()
        alle = {n: self.global_(tab) for n, (_z, tab) in self.anim.items()}
        for ik, neu in FUSS.items():
            for s in SEITEN:
                ni = self.nr[ik + "." + s]
                if ik.startswith("IK"):
                    v = self.nr[("Front" if "Front" in ik else "Back") + "LowerLeg." + s]
                    alt = t.parent[ni]
                    nd[alt]["children"] = [c for c in nd[alt]["children"] if c != ni]
                    nd[v].setdefault("children", []).append(ni)
                    t.parent[ni] = v
                    self.vater[ni] = v
                    inv = q_inv(r[v][1])
                    self.T0[ni] = q_rot(inv, r[ni][0] - r[v][0])[0]
                    self.R0[ni] = q_mul(inv, r[ni][1])[0]
                    for n, (_z, tab) in self.anim.items():
                        g = alle[n]
                        iv = q_inv(g[v][1])
                        tab[ni][0] = q_rot(iv, g[ni][0] - g[v][0])
                        tab[ni][1] = q_mul(iv, g[ni][1])
                    nd[ni]["translation"] = self.T0[ni].tolist()
                    nd[ni]["rotation"] = self.R0[ni].tolist()
                nd[ni]["name"] = neu + "." + s
                self.namen[ni] = neu + "." + s
                t.jn[t.joints.index(ni)] = neu + "." + s
        self.nr = {v: k for k, v in self.namen.items()}
        self.ordnung = [ni for ni in self.ordnung if "Foot" not in self.namen[ni] and "Toe" not in self.namen[ni]] + \
            [ni for ni in self.ordnung if "Foot" in self.namen[ni]] + [ni for ni in self.ordnung if "Toe" in self.namen[ni]]
        self.alt_ruhe = {k: (v[0].copy(), v[1].copy()) for k, v in self.ruhe().items()}
        self.alt = {n: self.global_(tab) for n, (_z, tab) in self.anim.items()}

    def nach_umformen(self, fac, mass):
        """neue Knochenlängen in die Bewegungen; danach jedes Bein so beugen, dass der Fuss am richtigen Ort steht"""
        nd = self.t.d["nodes"]
        body = self.nr["Body"]
        b_alt = self.T0[body].copy()
        for ni in self.T0:
            self.T0[ni] = np.array(nd[ni].get("translation", [0, 0, 0]), float)
        r = self.ruhe()
        for n, (_z, tab) in self.anim.items():
            for ni in tab:
                if ni == body:
                    tab[ni][0] = self.T0[body] + (tab[ni][0] - b_alt) * mass
                elif "Foot" in self.namen[ni]:
                    tab[ni][0] = np.repeat(self.T0[ni][None], len(tab[ni][0]), 0)
                else:
                    tab[ni][0] = tab[ni][0] * fac.get(ni, 1.0)
            for vh in ("Front", "Back"):
                for s in SEITEN:
                    o, u, f = (self.nr[vh + b + "." + s] for b in ("UpperLeg", "LowerLeg", "Foot"))
                    g = self.global_(tab)
                    ziel = r[f][0] + (self.alt[n][f][0] - self.alt_ruhe[f][0]) * mass
                    H, K, F = g[o][0], g[u][0], g[f][0]
                    a = np.linalg.norm(K - H, axis=1)
                    b = np.linalg.norm(F - K, axis=1)
                    c = np.clip(np.linalg.norm(ziel - H, axis=1), np.abs(a - b) * 1.02, (a + b) * 0.9995)
                    w_neu = np.arccos(np.clip((a * a + b * b - c * c) / (2 * a * b), -1, 1))
                    e1, e2 = H - K, F - K
                    achse = np.cross(e1, e2)
                    quer = np.repeat(np.array([[1.0, 0, 0]]), len(a), 0)
                    vorz = np.sign(r[u][0][0, 2] - 0.5 * (r[o][0][0, 2] + r[f][0][0, 2]))
                    ln = np.linalg.norm(achse, axis=1, keepdims=True)
                    achse = np.where(ln > 0.05 * (a * b)[:, None], achse / np.maximum(ln, 1e-9), quer * vorz)
                    w_alt = np.arctan2(np.sum(np.cross(e1, e2) * achse, 1), np.sum(e1 * e2, 1))
                    d1 = q_achse(achse, w_neu - w_alt)
                    Ru = q_mul(d1, g[u][1])
                    F2 = K + q_rot(d1, F - K)
                    d2 = q_von_zu(F2 - H, ziel - H)
                    Ro = q_mul(d2, g[o][1])
                    Ru = q_mul(d2, Ru)
                    vo = self.vater[o]
                    tab[o][1] = q_mul(q_inv(g[vo][1]), Ro)
                    tab[u][1] = q_mul(q_inv(Ro), Ru)
                    tab[f][1] = q_mul(q_inv(Ru), self.alt[n][f][1])

    def haut(self, tab, maske=None):
        """Punkte der Haut je Bild (n_bilder, n_punkte, 3)"""
        t = self.t
        m = np.arange(len(t.P)) if maske is None else np.where(maske)[0]
        g = self.global_(tab)
        nb = len(next(iter(g.values()))[0])
        ph = np.concatenate([t.P[m], np.ones((len(m), 1))], 1)
        out = np.zeros((nb, len(m), 3))
        W = t.W[m] / np.maximum(t.W[m].sum(1, keepdims=True), 1e-9)
        for k in range(4):
            for j in np.unique(t.J[m, k]):
                x = (t.J[m, k] == j) & (W[:, k] > 0)
                if not x.any():
                    continue
                lp = (ph[x] @ t.ibm[j].T)[:, :3]
                ort, dr = g[t.joints[j]]
                out[:, x] += W[x, k][None, :, None] * (ort[:, None] + q_rot(dr[:, None], lp[None]))
        return out


# ---- Netz ------------------------------------------------------------------------------------------------------------
def verschweissen(t):
    key = np.concatenate([np.round(t.P / 1e-4).astype(np.int64), np.unique(t.mat, return_inverse=True)[1].reshape(-1, 1)], 1)
    _, erst, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
    inv = inv.reshape(-1)
    t.P, t.J, t.W, t.mat = t.P[erst], t.J[erst], t.W[erst], t.mat[erst]
    t.I = inv[t.I]
    ok = (t.I[:, 0] != t.I[:, 1]) & (t.I[:, 1] != t.I[:, 2]) & (t.I[:, 0] != t.I[:, 2])
    t.I = t.I[ok]


def _gewichte(t, teile):
    """mehrere (Punkt, Anteil) mischen -> die vier stärksten Knochen"""
    n = len(teile[0][0])
    D = np.zeros((n, len(t.joints)))
    z = np.arange(n)
    for idx, a in teile:
        for k in range(4):
            np.add.at(D, (z, t.J[idx, k]), t.W[idx, k] * a)
    J = np.argsort(-D, 1)[:, :4]
    W = np.take_along_axis(D, J, 1)
    return np.where(W > 0, J, 0), W / np.maximum(W.sum(1, keepdims=True), 1e-9)


def verfeinern(t, h, mal=3, rund=0.6):
    """Kanten über h (Zahl oder Funktion der Kantenmitten) teilen; die neuen Punkte liegen auf der gerundeten Fläche"""
    for _ in range(mal):
        N = tm.normalen(t.P, t.I)
        E = np.sort(np.concatenate([t.I[:, [0, 1]], t.I[:, [1, 2]], t.I[:, [2, 0]]]), 1)
        ek, inv = np.unique(E, axis=0, return_inverse=True)
        inv = inv.reshape(-1)
        a, b = ek[:, 0], ek[:, 1]
        mi = 0.5 * (t.P[a] + t.P[b])
        grenze = h(mi) if callable(h) else h
        teil = np.linalg.norm(t.P[a] - t.P[b], axis=1) > grenze
        if not teil.any():
            break
        pa = mi - np.sum((mi - t.P[a]) * N[a], 1, keepdims=True) * N[a]
        pb = mi - np.sum((mi - t.P[b]) * N[b], 1, keepdims=True) * N[b]
        neuP = (mi * (1 - rund) + 0.5 * (pa + pb) * rund)[teil]
        J, W = _gewichte(t, [(a[teil], 0.5), (b[teil], 0.5)])
        nr = np.full(len(ek), -1)
        nr[teil] = len(t.P) + np.arange(teil.sum())
        mat = t.mat[a[teil]]
        m3 = nr[inv].reshape(3, -1).T
        aus = []
        for (x, y, z), (p, q, r) in zip(t.I.tolist(), m3.tolist()):
            k = int(p >= 0) + int(q >= 0) + int(r >= 0)
            if k == 0:
                aus.append((x, y, z))
            elif k == 3:
                aus += [(x, p, r), (p, y, q), (r, q, z), (p, q, r)]
            else:
                while not (p >= 0 and (k == 1 or q >= 0)):
                    x, y, z, p, q, r = y, z, x, q, r, p
                if k == 1:
                    aus += [(x, p, z), (p, y, z)]
                else:
                    aus += [(p, y, q), (x, p, q), (x, q, z)]
        t.P = np.concatenate([t.P, neuP])
        t.J = np.concatenate([t.J, J])
        t.W = np.concatenate([t.W, W])
        t.mat = np.concatenate([t.mat, mat])
        t.I = np.array(aus)


def glaetten(t, maske, mal=6, staerke=0.5, rueck=1.04):
    """Kanten des groben Originals weich machen (Taubin, ohne zu schrumpfen); maske 0..1 je Punkt"""
    key = np.round(t.P / 1e-4).astype(np.int64)
    _, erst, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
    inv = inv.reshape(-1)
    P = t.P[erst].copy()
    m = np.ones(len(erst))
    np.minimum.at(m, inv, maske)
    I = inv[t.I]
    E = np.unique(np.sort(np.concatenate([I[:, [0, 1]], I[:, [1, 2]], I[:, [2, 0]]]), 1), axis=0)
    gr = np.bincount(E.reshape(-1), minlength=len(P)).astype(float)
    for k in range(mal * 2):
        s = np.zeros_like(P)
        np.add.at(s, E[:, 0], P[E[:, 1]])
        np.add.at(s, E[:, 1], P[E[:, 0]])
        d = s / np.maximum(gr, 1)[:, None] - P
        P += d * (staerke if k % 2 == 0 else -staerke * rueck) * m[:, None]
    t.P = P[inv]


def nachbar_mittel(t, P, F, mal):
    """ein Feld F (je Punkt ein Vektor) über die Nachbarn mitteln; Ergebnis mit Länge 1"""
    _, erst, inv = np.unique(np.round(P / 1e-4).astype(np.int64), axis=0, return_index=True, return_inverse=True)
    inv = inv.reshape(-1)
    I = inv[t.I]
    E = np.unique(np.sort(np.concatenate([I[:, [0, 1]], I[:, [1, 2]], I[:, [2, 0]]]), 1), axis=0)
    D = F[erst]
    for _ in range(mal):
        s = D.copy()
        np.add.at(s, E[:, 0], D[E[:, 1]])
        np.add.at(s, E[:, 1], D[E[:, 0]])
        D = s / np.maximum(np.linalg.norm(s, axis=1, keepdims=True), 1e-9)
    return D[inv]


def gewichte_glaetten(t, maske, mal=8):
    """Knochen-Gewichte über die Nachbarn mitteln: dicke Wolle knickt sonst an jedem Gelenk in Falten"""
    _, erst, inv = np.unique(np.round(t.P / 1e-4).astype(np.int64), axis=0, return_index=True, return_inverse=True)
    inv = inv.reshape(-1)
    D = np.zeros((len(t.P), len(t.joints)))
    for k in range(4):
        np.add.at(D, (np.arange(len(t.P)), t.J[:, k]), t.W[:, k])
    D, m = D[erst], maske[erst][:, None]
    I = inv[t.I]
    E = np.unique(np.sort(np.concatenate([I[:, [0, 1]], I[:, [1, 2]], I[:, [2, 0]]]), 1), axis=0)
    gr = np.bincount(E.reshape(-1), minlength=len(D)).astype(float)[:, None]
    for _ in range(mal):
        s = np.zeros_like(D)
        np.add.at(s, E[:, 0], D[E[:, 1]])
        np.add.at(s, E[:, 1], D[E[:, 0]])
        D = D + (s / np.maximum(gr, 1) - D) * 0.7 * m
    D = D[inv]
    J = np.argsort(-D, 1)[:, :4]
    W = np.take_along_axis(D, J, 1)
    t.J, t.W = np.where(W > 0, J, 0), W / np.maximum(W.sum(1, keepdims=True), 1e-9)


def anhaengen(t, P, I, mat, quelle=None, knochen=None):
    """neue Punkte; Gewichte vom Hautpunkt `quelle` (Nummern) oder fest an einem Knochen"""
    n0 = len(t.P)
    P = np.asarray(P, float)
    if knochen is not None:
        J = np.zeros((len(P), 4), np.int64)
        J[:, 0] = t.jn.index(knochen)
        W = np.zeros((len(P), 4))
        W[:, 0] = 1
    else:
        J, W = t.J[quelle], t.W[quelle]
    t.P = np.concatenate([t.P, P])
    t.J = np.concatenate([t.J, J])
    t.W = np.concatenate([t.W, W])
    t.mat = np.concatenate([t.mat, np.full(len(P), mat)])
    t.I = np.concatenate([t.I, np.asarray(I, np.int64) + n0])


def rohr(linie, radien, seiten=8, flach=1.0, quer=None):
    """Schlauch um eine Linie, an beiden Enden zu; flach < 1: in Richtung der Flächennormalen flacher (Strähnen)"""
    L = np.asarray(linie, float)
    T = np.gradient(L, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    q = np.array([1.0, 0, 0]) if quer is None else np.asarray(quer, float)
    P, I = [], []
    for i, p in enumerate(L):
        a = q - np.dot(q, T[i]) * T[i]
        a /= max(np.linalg.norm(a), 1e-9)
        b = np.cross(T[i], a)
        for k in range(seiten):
            w = 2 * math.pi * k / seiten
            P.append(p + radien[i] * (a * math.cos(w) + b * math.sin(w) * flach))
        q = a
    for i in range(len(L) - 1):
        for k in range(seiten):
            a0, a1 = i * seiten + k, i * seiten + (k + 1) % seiten
            I += [(a0, a1, a1 + seiten), (a0, a1 + seiten, a0 + seiten)]
    P += [L[0], L[-1]]
    e0, e1 = len(P) - 2, len(P) - 1
    n = (len(L) - 1) * seiten
    for k in range(seiten):
        I += [(e0, (k + 1) % seiten, k), (e1, n + k, n + (k + 1) % seiten)]
    return np.array(P), np.array(I)


def naechster(t, p, maske):
    m = np.where(maske)[0]                                                   # (maske darf kürzer sein: nur die alte Haut)
    return m[np.argmin(np.sum((t.P[m] - p) ** 2, 1))]


def straehne(t, fuss, richt, laenge, breite, mat, fall=1.0, quer=(0, 0, 1), maske=None, flach=0.35, seiten=5, stufen=5):
    """eine Haarsträhne: beginnt in `richt`, hängt dann nach unten; folgt dem nächsten Hautpunkt"""
    d = np.asarray(richt, float)
    d /= np.linalg.norm(d)
    L = [np.asarray(fuss, float)]
    for i in range(stufen):
        L.append(L[-1] + d * laenge / stufen)
        d = d + np.array([0, -fall / stufen * 1.6, 0])
        d /= np.linalg.norm(d)
    u = np.linspace(0, 1, stufen + 1)
    R = breite * (0.55 + 0.9 * u) * (1 - u ** 2.5) + breite * 0.04
    P, I = rohr(L, R, seiten, flach, quer)
    if maske is None:
        maske = np.ones(len(t.P), bool)
    anhaengen(t, P, I, mat, quelle=np.full(len(P), naechster(t, fuss, maske)))


def augen(t, mat, r):
    """runde Augäpfel statt der eckigen Flächen des Originals"""
    K, I = kugel(10, 7)
    for s in (-1, 1):
        m = (t.mat == mat) & (t.P[:, 0] * s > 0)
        c = 0.5 * (t.P[m].min(0) + t.P[m].max(0))
        anhaengen(t, c + K * [r * 0.6, r, r], I, mat, knochen="Head")


def auf_boden(t, sk):
    """Hufe auf y = 0"""
    fuss = t.wsum([n for n in t.jn if "Foot" in n or "Toe" in n]) > 0.5
    lo = float(t.P[fuss, 1].min())
    t.P[:, 1] -= lo
    b = t.d["nodes"][sk.nr["Body"]]
    tr = b.get("translation", [0, 0, 0])
    b["translation"] = [tr[0], tr[1] - lo, tr[2]]
    T = np.eye(4)
    T[1, 3] = lo
    t.ibm = np.array([m @ T for m in t.ibm])


def beine(l, d, vorn, hinten, dicke=1.0, unten=None):
    """Beinlängen (Faktor) und -dicken; `unten` = eigene Dicke unter dem Gelenk"""
    unten = dicke if unten is None else unten
    for s in SEITEN:
        for vh, f in (("Front", vorn), ("Back", hinten)):
            l[vh + "LowerLeg." + s] = f
            l[vh + "Foot." + s] = f
            l[vh + "Toe." + s] = min(1.0, 0.5 + f / 2)
            d[vh + "UpperLeg." + s] = (dicke, f, dicke)
            d[vh + "LowerLeg." + s] = (unten, f, unten)
            d[vh + "Foot." + s] = (unten, min(1.0, 0.5 + f / 2), unten)
            d[vh + "Toe." + s] = (unten, min(1.0, 0.5 + f / 2), unten)
        l["BackUpperLeg." + s] = hinten
    return l, d


def kopf_maske(t, ohr=0.0):
    return np.clip(t.wsum(["Head"]) * 1.2, 0, 1) * (1 - np.clip(t.wpre("Ear") * 2, 0, 1) * (1 - ohr))


def ohr_hirsch(P, t):
    """Maske der Ohren (das Hirschmodell hat keine Ohrknochen), in der alten Ruhelage"""
    return np.clip(t.wsum(["Head"]) * 1.2, 0, 1) * sst(0.33, 0.42, np.abs(P[:, 0])) * sst(2.42, 2.32, P[:, 2])


def mische(a, b, k):
    return a * (1 - k[:, None]) + np.asarray(b) * k[:, None]


# ---- Kuh -------------------------------------------------------------------------------------------------------------
def kuh_zusatz(t):
    """runderes Maul, Wamme, Euter mit Zitzen, kurze geschwungene Hörner"""
    P = t.P
    hals = np.clip(t.wsum(["Neck1", "Neck2", "Neck3", "Torso3"]), 0, 1)
    x = np.abs(P[:, 0])
    N = tm.normalen(P, t.I)
    unten = sst(0.1, 0.8, -N[:, 1]) * sst(0.45, 0.0, x) * hals * sst(0.6, 1.2, P[:, 2]) * sst(4.0, 3.4, P[:, 2])
    P[:, 1] -= 0.28 * unten                                                     # Wamme
    kug, I = kugel(12, 9)
    eu = kug * [0.40, 0.30, 0.50] + [0, 1.90, -1.25]
    haut = np.array([naechster(t, p, t.wsum(["Torso", "Back"]) > 0.3) for p in eu])
    anhaengen(t, eu, I, "Euter", quelle=haut)
    for sx in (-1, 1):
        for z in (-1.42, -0.98):
            fuss = np.array([0.2 * sx, 1.58, z])
            p, i = rohr([fuss, fuss + [0.01 * sx, -0.09, 0], fuss + [0.015 * sx, -0.2, 0]], [0.075, 0.06, 0.05], 6)
            anhaengen(t, p, i, "Euter", quelle=np.full(len(p), naechster(t, fuss, t.wsum(["Torso", "Back"]) > 0.3)))


def kugel(laengs, hoch):
    P, I = [], []
    for i in range(hoch + 1):
        a = math.pi * i / hoch
        for k in range(laengs):
            b = 2 * math.pi * k / laengs
            P.append([math.sin(a) * math.cos(b), math.cos(a), math.sin(a) * math.sin(b)])
    for i in range(hoch):
        for k in range(laengs):
            a, b = i * laengs + k, i * laengs + (k + 1) % laengs
            I += [(a, b, b + laengs), (a, b + laengs, a + laengs)]
    return np.array(P), np.array(I)


def kuh_farbe(t, g, P):
    """Maske im Alpha: 1 = Fleck (Farbe in RGB), 0 = weiss. Schecke mit Blesse, weisser Bauch, weisse Beine, rosa Maul"""
    FLECK = np.array([0.27, 0.085, 0.028])
    y, z, x = P[:, 1], P[:, 2], P[:, 0]
    nz = noise3(P, 2.5)
    col = np.tile(FLECK, (len(P), 1)) * (0.9 + 0.2 * nz[:, None])
    f = noise3(P * [0.8, 0.85, 0.95], 1.0, 12.4) + 0.16 * (noise3(P, 2.4, 1.3) - 0.5)
    a = sst(0.40, 0.50, f)
    a = a * sst(1.95, 2.45, y + 0.25 * nz)                                      # Bauch und Beine weiss
    kopf = np.clip(t.wsum(["Head"]) * 1.3, 0, 1)
    blesse = sst(0.13, 0.27, np.abs(x) + 0.04 * (nz - 0.5) - 0.06 * sst(4.4, 4.9, z))
    a = a * (1 - kopf) + blesse * sst(5.0, 4.7, z) * kopf
    sch = g["schwanz"]
    a = np.where(sch > 0.5, sst(2.6, 2.9, y), a)
    maul = (t.mat == "Muzzle") & (z > 4)
    rosa = np.array([0.50, 0.30, 0.25])
    for m in (maul, t.mat == "Euter"):
        col[m] = rosa * (0.9 + 0.2 * nz[m, None])
        a[m] = 1
    horn = t.mat == "Horns"
    k = sst(0.75, 1.1, np.abs(x))
    col[horn] = mische(np.tile([0.55, 0.47, 0.33], (len(P), 1)), [0.06, 0.05, 0.045], k)[horn]
    huf = t.mat == "Hooves"
    col[huf] = [0.05, 0.04, 0.032]
    auge = np.isin(t.mat, ["Eye_Black", "Eye_White"])
    col[auge] = [0.015, 0.01, 0.008]
    a[horn | huf | auge] = 1
    kl = np.zeros(len(P))
    kl[auge] = 1
    kl[maul] = 2
    kl[horn | huf] = 3
    return col, a, kl


# ---- Pferd -----------------------------------------------------------------------------------------------------------
def pferd_zusatz(t):
    """Mähne fällt auf die rechte Seite, Schopf über die Stirn, voller Schweif"""
    rng = np.random.default_rng(5)
    haar = (t.mat == "Hair") & (t.wpre("Tail") < 0.3)
    hals = (t.wsum(["Neck1", "Neck2", "Neck3", "Head", "Torso3"]) > 0.5)
    kamm = []
    for z in np.linspace(1.15, 2.72, 30):
        m = haar & (np.abs(t.P[:, 2] - z) < 0.16)
        if m.any():
            kamm.append([0.0, float(t.P[m, 1].max()) - 0.03, z])
    kamm = np.array(kamm)
    kamm[:, 1] = np.convolve(np.pad(kamm[:, 1], 2, mode="edge"), np.ones(5) / 5, "valid")
    for i, p in enumerate(kamm):
        for lage in range(3):
            f = p + [0.05 * (lage - 0.5), -0.02 * lage, rng.uniform(-0.03, 0.03)]
            L = (0.62 + 0.22 * math.sin(math.pi * i / len(kamm))) * rng.uniform(0.8, 1.12)
            straehne(t, f, [0.95 + 0.25 * lage, 0.25 - 0.2 * lage, rng.uniform(-0.2, 0.05)], L, rng.uniform(0.07, 0.10), "Hair", 2.2, maske=hals)
    st = kamm[-1]
    for k in range(7):
        straehne(t, st + [0.03 * (k - 3), 0.0, 0.04], [0.05 * (k - 3), 0.15, 1.0], rng.uniform(0.42, 0.6), 0.055, "Hair", 1.5, quer=(1, 0, 0), maske=hals)
    sm = (t.mat == "Hair") & (t.wpre("Tail") > 0.3)
    for k in range(26):                                                       # Schweif: Strähnen entlang der Rübe
        q = rng.choice(np.where(sm & (t.P[:len(sm), 1] > 1.9))[0])
        straehne(t, t.P[q], [rng.uniform(-0.25, 0.25), -1.0, rng.uniform(-0.35, 0.0)], rng.uniform(0.7, 1.15), 0.07, "Hair", 0.8, quer=(1, 0, 0), maske=sm)


def pferd_farbe(t, g, P):
    """Brauner: Fell rotbraun, Beine unten, Mähne und Schweif schwarz, Stern; die anderen Farben macht der Shader"""
    y, z, x = P[:, 1], P[:, 2], P[:, 0]
    nz = noise3(P, 2.5)
    col = np.tile([0.235, 0.100, 0.040], (len(P), 1))
    col = mische(col, [0.18, 0.072, 0.028], sst(2.9, 3.9, y) * (1 - np.clip(g["hals"] + g["kopf"], 0, 1)))
    col = mische(col, [0.29, 0.14, 0.065], sst(2.9, 2.2, y) * np.clip(g["rumpf"], 0, 1))
    unten = sst(1.25, 0.85, y) * np.clip(g["bein"] + t.wsum([n for n in t.jn if "Foot" in n or "Toe" in n]), 0, 1)
    col = mische(col, [0.014, 0.011, 0.010], unten)
    maul = sst(3.02, 3.25, z) * sst(3.95, 3.7, y)
    col = mische(col, [0.035, 0.026, 0.022], maul)
    haar = t.mat == "Hair"
    col[haar] = np.array([0.013, 0.011, 0.010]) * (0.8 + 0.6 * nz[haar, None])
    huf = t.mat == "Hooves"
    col[huf] = [0.06, 0.05, 0.04]
    auge = np.isin(t.mat, ["Eye_Black", "Eye_White"])
    col[auge] = [0.012, 0.008, 0.006]
    col *= (0.94 + 0.12 * nz)[:, None]
    fell = np.ones(len(P))
    fell[huf | auge] = 0
    kl = np.zeros(len(P))
    kl[auge] = 1
    kl[(t.mat == "Muzzle") & (z > z[t.mat == "Muzzle"].max() - 0.14)] = 2
    kl[huf] = 3
    return col, fell, kl


# ---- Schaf, Ziege, Steinbock -----------------------------------------------------------------------------------------
def horn(t, ansatz, richt, laenge, r0, biegung, aussen, knoten=0, seiten=9, stufen=26, spitze=0.12, hoch=0.0, flach=1.15, haken=0.0):
    """zwei Hörner am Kopf: beginnen in `richt`, biegen sich um `biegung` (Grad) nach hinten / unten, gehen um `aussen` auseinander;
    knoten = Wülste vorne (Steinbock); haken = Anteil des Horns am Anfang, der gerade bleibt (Gämse)"""
    for s in (-1, 1):
        d = np.array([richt[0] * s, richt[1], richt[2]], float)
        d /= np.linalg.norm(d)
        L = [np.array([ansatz[0] * s, ansatz[1], ansatz[2]], float)]
        w = math.radians(biegung) / stufen
        for i in range(stufen):
            L.append(L[-1] + d * laenge / stufen)
            wi = w if haken <= 0 else (w / (1 - haken) if i >= haken * stufen else 0.0)
            c, si = math.cos(wi), math.sin(wi)
            d = np.array([d[0] + aussen * s / stufen, d[1] * c + d[2] * si, d[2] * c - d[1] * si])
            d /= np.linalg.norm(d)
        u = np.linspace(0, 1, stufen + 1)
        R = r0 * (1 - u * (1 - spitze)) * np.where(u > 0.97, 0.6, 1.0)
        P, I = rohr(L, R, seiten, flach)
        if knoten:
            T = np.gradient(np.array(L), axis=0)
            T /= np.linalg.norm(T, axis=1, keepdims=True)
            vorn = np.cross(T, [1.0, 0, 0])                                 # Richtung «vorne / oben» des Horns
            vorn *= np.sign(vorn[0, 2]) or 1.0
            for i in range(stufen + 1):
                wu = max(0.0, math.cos(2 * math.pi * knoten * u[i])) ** 2 * (1 - u[i] ** 3)
                for k in range(seiten):
                    q = P[i * seiten + k]
                    v = float(np.dot(q - L[i], vorn[i])) / max(R[i], 1e-6)
                    P[i * seiten + k] = q + vorn[i] * max(0.0, v) * wu * R[i] * 0.5
        anhaengen(t, P, I, "Horn", knochen="Head")


def zellen(P, f, seed=0.0):
    """Abstand zum nächsten von vielen festen Punkten (Locken der Wolle), 0..1"""
    q = P * f
    i0 = np.floor(q)
    best = np.full(len(P), 9.0)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                z = i0 + [dx, dy, dz]
                h = z @ np.array([[127.1, 269.5, 113.5], [311.7, 183.3, 271.9], [74.7, 246.1, 124.6]]) + seed
                p = z + np.modf(np.abs(np.sin(h) * 43758.5453))[0]
                best = np.minimum(best, np.sum((q - p) ** 2, 1))
    return np.clip(np.sqrt(best), 0, 1)


def schaf_form(P, t):
    """Hirsch -> Schaf: gewölbte Nase, breiter Kopf, kleinere waagrechte Ohren"""
    t.ohren = np.clip(t.wsum(["Head", "Neck3"]) * 1.1, 0, 1) * sst(0.355, 0.42, np.abs(P[:, 0])) * sst(2.30, 2.20, P[:, 2]) * sst(3.75, 3.85, P[:, 1])
    k = np.clip(t.wsum(["Head"]) * 1.2, 0, 1) * (1 - t.ohren)
    dz = P[:, 2] - 2.45
    P[:, 0] *= 1 + 0.10 * k
    P[:, 1] += k * 0.07 * np.exp(-((dz - 0.1) / 0.22) ** 2) * sst(3.6, 3.85, P[:, 1])
    for s in (-1, 1):                                                       # Ohren seitlich, leicht hängend
        m = (t.ohren > 0.0) & (P[:, 0] * s > 0)
        o = t.ohren[m][:, None]
        q = P[m]
        b = np.array([0.40 * s, 3.97, 2.08])                                # Ansatz des Ohrs beim Hirsch
        dr = q_von_zu(np.array([0.34 * s, 0.20, -0.04]), np.array([1.0 * s, -0.28, -0.12]))
        P[m] = q * (1 - o) + (b + [0, -0.06, 0] + q_rot(dr, (q - b) * 0.95)) * o
    return P


def ziege_form(P, t):
    t.ohren = ohr_hirsch(P, t)
    hals = np.clip(t.wsum(["Neck1", "Neck2", "Neck3"]), 0, 1)
    P[:, 0] *= 1 - 0.14 * hals                                              # schlanker Hals
    return P


def schaf_zusatz(t):
    """Wolle: dicke, lockige Schicht über Rumpf, Hals, Oberschenkeln, Schopf; Gesicht und Unterbeine kurz behaart"""
    P = t.P
    g = t.gruppen()
    r = np.clip(g["rumpf"] + g["hals"] + t.wsum(["FrontShoulder.L", "FrontShoulder.R", "BackShoulder.L", "BackShoulder.R", "BackLeg.L", "BackLeg.R"]), 0, 1)
    ob = np.clip(t.wsum(["FrontUpperLeg.L", "FrontUpperLeg.R", "BackUpperLeg.L", "BackUpperLeg.R"]), 0, 1)
    by = np.percentile(P[r > 0.9, 1], 4)
    ob = ob * sst(by - 0.55, by - 0.1, P[:, 1])
    kopf = kopf_maske(t)
    a = P[t.mat == "Material.011"]
    ay, az = float(a[:, 1].mean()), float(a[:, 2].mean())
    hint = sst(az - 0.34, az - 0.50, P[:, 2])                                # die Halswolle beginnt hinter den Ohren
    schopf = kopf * np.maximum(hint, sst(az + 0.10, az - 0.04, P[:, 2]) * sst(ay + 0.13, ay + 0.24, P[:, 1]))
    w = np.clip(r + ob + schopf + g["schwanz"], 0, 1)
    w = np.where(kopf > 0.5, schopf, w) * (1 - np.pad(t.ohren, (0, len(P) - len(t.ohren))))
    t.wolle = sst(0.35, 0.75, w) * (t.mat != "Material.011")
    glatt = t.wolle * (1 - 0.75 * np.clip(kopf + ob * 0.5, 0, 1))
    glaetten(t, glatt, 26, 0.6, 0.0)                                         # runder Körper, keine Kanten des Originals
    P = t.P
    N = nachbar_mittel(t, P, tm.normalen(P, t.I), 12)
    hals = sst(0.3, 0.9, t.wsum(["Neck3", "Head"]))
    unten = sst(0.2, 0.9, -N[:, 1]) * np.clip(g["rumpf"], 0, 1)
    dick = 0.30 - 0.17 * hals - 0.12 * unten - 0.12 * ob
    dick = dick + 0.018 * (noise3(P, 2.2, 1.1) - 0.5) - 0.06 * schopf * (1 - hint)
    kuppe = np.exp(-(P[:, 0] / 0.19) ** 2 - ((P[:, 2] - az + 0.16) / 0.20) ** 2) * schopf * (1 - hint)
    dick = dick + 0.20 * kuppe                                               # runder Wollschopf
    t.P = P + N * (t.wolle * dick)[:, None]
    gewichte_glaetten(t, t.wolle * (1 - kopf), 16)
    glaetten(t, t.wolle * (1 - kopf), 3, 0.5, 0.0)


def schaf_farbe(t, g, P):
    """weisses Alpenschaf: Wolle cremeweiss, in den Furchen dunkler; Gesicht und Beine hell, Nase rosa-grau"""
    nz = noise3(P, 2.0)
    col = np.tile([0.70, 0.64, 0.54], (len(P), 1))
    w = t.wolle
    wolle = np.array([0.70, 0.655, 0.57]) * (0.94 + 0.12 * nz[:, None])
    wolle *= (0.80 + 0.20 * sst(1.2, 1.9, P[:, 1]))[:, None]
    col = col * (1 - w[:, None]) + wolle * w[:, None]
    col, fell, kl = _huftier_rest(t, g, P, col, nase=[0.16, 0.10, 0.09], huf=[0.07, 0.055, 0.045], ohr=[0.60, 0.42, 0.36])
    return col, fell, np.where(kl == 0, 0.4 * w, kl)                         # Wolle für tier_fell.gdshader (unter 0.5: Wärmebild «Fell»)


def _huftier_rest(t, g, P, col, nase, huf, ohr, hornf=(0.20, 0.165, 0.12)):
    z = P[:, 2]
    kopf = np.clip(t.wsum(["Head"]), 0, 1) > 0.5
    haut = ~np.isin(t.mat, ["Horn", "Bart", "Pinsel"])
    zmax = z[kopf & haut].max()
    nm = kopf & haut & (z > zmax - 0.13)
    col = mische(col, nase, np.where(kopf & haut, sst(zmax - 0.26, zmax - 0.08, z), 0.0))
    if hasattr(t, "ohren"):
        o = np.zeros(len(P))
        o[:len(t.ohren)] = t.ohren
        N = tm.normalen(P, t.I)
        col = mische(col, ohr, o * sst(0.1, 0.5, N[:, 2]) * 0.8)
    h = np.isin(t.mat, ["Hooves", "Material.001"]) & (P[:, 1] < 0.5)
    col[h] = huf
    auge = np.isin(t.mat, ["Eye_Black", "Material.011"])
    lid = (t.mat == "Material.010") & (z < 2.9)
    col[lid] *= 0.8
    col[auge] = [0.02, 0.014, 0.008]
    hr = t.mat == "Horn"
    nz = noise3(P, 9.0)
    col[hr] = np.array(hornf) * (0.75 + 0.5 * nz[hr, None])
    fell = np.ones(len(P))
    fell[h | auge | hr | nm] = 0
    kl = np.zeros(len(P))
    kl[auge] = 1
    kl[nm] = 2
    kl[h | hr] = 3
    return col, fell, kl


def _kopf_punkte(t):
    """Scheitel (zwischen den Ohren) und Kinn des umgeformten Kopfs"""
    m = (kopf_maske(t) > 0.9) & (np.abs(t.P[:, 0]) < 0.2)
    p = t.P[m]
    auge = np.isin(t.mat, ["Eye_Black", "Material.011"]) & (t.P[:, 0] > 0)
    a = t.P[auge].mean(0)
    oben = p[(p[:, 2] < a[2] + 0.12) & (p[:, 2] > a[2] - 0.5)]
    sch = oben[np.argmax(oben[:, 1])]
    vorn = p[p[:, 2] > a[2] + 0.15]
    kinn = vorn[np.argmin(vorn[:, 1] + 0.3 * np.abs(vorn[:, 2] - a[2] - 0.35))]
    return a, sch, kinn


def bart(t, kinn, laenge, n, breite, seed=3):
    rng = np.random.default_rng(seed)
    kopf = t.wsum(["Head"]) > 0.9
    for _ in range(n):
        f = kinn + [rng.uniform(-0.05, 0.05), 0.05, rng.uniform(-0.12, 0.08)]
        straehne(t, f, [rng.uniform(-0.1, 0.1), -1, rng.uniform(-0.25, 0.05)], laenge * rng.uniform(0.7, 1.1), breite, "Bart", 0.4, quer=(1, 0, 0), maske=kopf, flach=0.6)


def ziege_zusatz(t):
    a, sch, kinn = _kopf_punkte(t)
    horn(t, [0.10, sch[1] - 0.08, sch[2] - 0.02], [0.10, 1.0, -0.30], 1.15, 0.085, 70, 0.35, flach=1.35)
    bart(t, kinn, 0.42, 9, 0.05)


def ziege_farbe(t, g, P):
    """Gemsfarbige Gebirgsziege: rehbraun, schwarzer Aalstrich, schwarze Beine und Gesichtsstreifen"""
    y, z, x = P[:, 1], P[:, 2], np.abs(P[:, 0])
    nz = noise3(P, 2.5)
    col = np.tile([0.25, 0.115, 0.045], (len(P), 1))
    S = np.array([0.02, 0.016, 0.014])
    ry = float(P[t.wsum(TORSO) > 0.5, 1].max())
    hk = np.clip(g["hals"], 0, 1)
    col = mische(col, S, sst(0.17, 0.07, x + 0.05 * (nz - 0.5)) * np.clip(sst(ry - 0.55, ry - 0.35, y), 0, 1) * (1 - np.clip(g["kopf"], 0, 1)))
    del hk
    by = float(np.percentile(P[t.wsum(TORSO) > 0.5, 1], 6))
    bein = np.clip(g["bein"] + t.wsum([n for n in t.jn if "Foot" in n or "Toe" in n]), 0, 1)
    col = mische(col, S, sst(by - 0.25, by - 0.55, y + 0.15 * (nz - 0.5)) * bein)
    col = mische(col, S * 1.3, sst(by + 0.12, by - 0.02, y) * np.clip(g["rumpf"], 0, 1))
    kopf = np.clip(t.wsum(["Head"]), 0, 1) * (1 - np.clip(g["ohr"], 0, 1))
    a, sch, _k = _kopf_punkte(t)
    col = mische(col, S, kopf * sst(0.07, 0.03, np.abs(x - 0.19 + 0.10 * sst(a[2], a[2] + 0.6, z))) * sst(a[1] - 0.35, a[1] - 0.15, y))
    col[t.mat == "Bart"] = S * 1.6
    sw = g["schwanz"] > 0.5
    col[sw] = S
    col *= (0.9 + 0.2 * nz)[:, None]
    return _huftier_rest(t, g, P, col, nase=[0.03, 0.022, 0.02], huf=[0.03, 0.026, 0.022], ohr=[0.33, 0.2, 0.13])


def steinbock_zusatz(t):
    a, sch, kinn = _kopf_punkte(t)
    horn(t, [0.115, sch[1] - 0.08, sch[2] + 0.02], [0.14, 1.0, -0.42], 2.35, 0.125, 105, 0.35, knoten=11, seiten=10, stufen=88, spitze=0.22, flach=1.25)
    bart(t, kinn, 0.2, 6, 0.05)


def steinbock_farbe(t, g, P):
    """Alpensteinbock im Sommer: graubraun bis fahlbraun, Beine dunkelbraun, Bauch und Spiegel hell, dunkler Flankenstreif"""
    y, z, x = P[:, 1], P[:, 2], np.abs(P[:, 0])
    nz = noise3(P, 2.5)
    nf = noise3(P, 9.0, 2.0)
    col = np.tile([0.215, 0.145, 0.085], (len(P), 1))
    D = np.array([0.055, 0.035, 0.022])
    ru = t.wsum(TORSO) > 0.5
    ry, by = float(P[ru, 1].max()), float(np.percentile(P[ru, 1], 6))
    rumpf = np.clip(g["rumpf"], 0, 1)
    col = mische(col, [0.15, 0.095, 0.055], sst(0.2, 0.05, x) * sst(ry - 0.5, ry - 0.2, y) * rumpf)
    f = (y - by) / (ry - by)
    col = mische(col, D * 1.5, np.exp(-((f - 0.16 + 0.05 * (nz - 0.5)) / 0.07) ** 2) * rumpf * 0.75)
    col = mische(col, [0.46, 0.38, 0.28], sst(0.08, 0.0, f) * rumpf * sst(0.42, 0.25, x))
    bein = np.clip(g["bein"] + t.wsum([n for n in t.jn if "Foot" in n or "Toe" in n]), 0, 1)
    col = mische(col, D, sst(by + 0.05, by - 0.35, y + 0.2 * (nz - 0.5)) * bein)
    hinten = float(P[ru, 2].min())
    col = mische(col, [0.50, 0.42, 0.32], sst(0.35, 0.12, x) * sst(hinten + 0.28, hinten + 0.1, z) * sst(by + 0.1, by + 0.4, y))
    col[g["schwanz"] > 0.5] = D
    col[t.mat == "Bart"] = D
    col *= (0.86 + 0.16 * nz + 0.12 * nf)[:, None]
    return _huftier_rest(t, g, P, col, nase=[0.07, 0.05, 0.04], huf=[0.03, 0.026, 0.022], ohr=[0.38, 0.29, 0.2], hornf=(0.15, 0.115, 0.08))


def gaemse_zusatz(t):
    """Krucken: dünn, fast senkrecht, oben hakenförmig nach hinten; kurze Rückenmähne"""
    a, sch, _kinn = _kopf_punkte(t)
    horn(t, [0.085, sch[1] - 0.07, sch[2] + 0.02], [0.10, 1.0, 0.10], 0.92, 0.052, 205, 0.15, seiten=8, stufen=26, spitze=0.25, haken=0.62)


def gaemse_farbe(t, g, P):
    """Gämse im Sommer: rötlich gelbbraun, schwarzer Aalstrich, Läufe dunkel; helles Gesicht mit dunklem Streif vom Ohr über
    das Auge zum Maul, helle Kehle, heller Spiegel"""
    y, z, x = P[:, 1], P[:, 2], np.abs(P[:, 0])
    nz = noise3(P, 2.5)
    nf = noise3(P, 9.0, 2.0)
    HELL = np.array([0.60, 0.50, 0.36])
    S = np.array([0.028, 0.020, 0.016])
    ru = t.wsum(TORSO) > 0.5
    ry, by = float(P[ru, 1].max()), float(np.percentile(P[ru, 1], 6))
    rumpf = np.clip(g["rumpf"], 0, 1)
    kopf = np.clip(t.wsum(["Head"]) * 1.2, 0, 1)
    col = np.tile([0.30, 0.175, 0.085], (len(P), 1))
    col = mische(col, S, sst(0.13, 0.05, x + 0.04 * (nz - 0.5)) * sst(ry - 0.6, ry - 0.4, y) * (1 - kopf))
    f = (y - by) / (ry - by)
    col = mische(col, S * 2, np.exp(-((f - 0.14 + 0.05 * (nz - 0.5)) / 0.08) ** 2) * rumpf * 0.6)
    col = mische(col, HELL, sst(0.07, 0.0, f) * rumpf * sst(0.42, 0.25, x))
    bein = np.clip(g["bein"] + t.wsum([n for n in t.jn if "Foot" in n or "Toe" in n]), 0, 1)
    col = mische(col, S * 1.4, sst(by + 0.05, by - 0.35, y + 0.2 * (nz - 0.5)) * bein)
    hinten = float(P[ru, 2].min())
    col = mische(col, HELL, sst(0.34, 0.14, x) * sst(hinten + 0.28, hinten + 0.1, z) * sst(by + 0.1, by + 0.4, y))
    a, sch, kinn = _kopf_punkte(t)
    ohr = np.zeros(len(P))
    ohr[:len(t.ohren)] = t.ohren
    col = mische(col, HELL, kopf * (1 - ohr))
    kehle = np.clip(t.wsum(["Neck3", "Neck2"]), 0, 1) * sst(a[1] - 0.25, a[1] - 0.45, y) * sst(0.24, 0.10, x) * sst(a[2] - 0.75, a[2] - 0.45, z)
    col = mische(col, HELL, kehle * (1 - kopf))
    zmax = float(P[(kopf > 0.9) & (t.mat != "Horn"), 2].max())
    u = np.clip((z - (a[2] - 0.35)) / (zmax - 0.12 - (a[2] - 0.35)), 0, 1)       # 0 = Ohr, 1 = Mundwinkel
    linie = np.interp(u, [0.0, 0.40, 1.0], [a[1] + 0.10, a[1], a[1] - 0.36])
    streif = np.exp(-((y - linie) / 0.085) ** 4) * sst(0.07, 0.13, x) * sst(a[2] - 0.45, a[2] - 0.3, z) * sst(zmax - 0.04, zmax - 0.14, z)
    col = mische(col, S, np.clip(streif * 1.15, 0, 1) * kopf * (1 - ohr))
    col[g["schwanz"] > 0.5] = S
    col *= (0.90 + 0.12 * nz + 0.10 * nf)[:, None]
    return _huftier_rest(t, g, P, col, nase=[0.03, 0.022, 0.02], huf=[0.025, 0.022, 0.02], ohr=[0.45, 0.36, 0.26], hornf=(0.022, 0.018, 0.016))


# ---- Luchs -----------------------------------------------------------------------------------------------------------
def luchs_form(P, t):
    P0 = P.copy()
    P = tm.katze_vorform(P, t)
    P = P * 0.8 + P0 * 0.2
    o = np.clip(t.wpre("Ear") * 1.5, 0, 1)
    P[:, 0] *= 1 - 0.22 * o                                                 # Ohren näher beisammen
    m = t.mat == "Black"                                                    # kleiner Nasenspiegel
    c = P[m].mean(0)
    k = np.clip(t.wsum(["Head"]) * 1.2, 0, 1) * sst(0.26, 0.10, np.linalg.norm(P - c, axis=1))
    P = P + (P - c) * [-0.38, -0.38, 0.0] * k[:, None]
    vorn = np.clip(t.wsum(["Head"]) * 1.2, 0, 1) * sst(2.15, 2.3, P0[:, 2])
    P[:, 0] *= 1 + 0.22 * vorn                                              # breite, runde Schnauze
    return P


def luchs_zusatz(t):
    """Backenbart und Pinselohren"""
    rng = np.random.default_rng(11)
    auge = (t.mat == "Eyes") & (t.P[:, 0] > 0)
    a = t.P[auge].mean(0)
    t.mat = t.mat.astype("<U12")
    t.mat[t.mat == "Eyes"] = "Main"                                         # Augen nach vorne gerichtet statt seitlich
    K, I = kugel(12, 9)
    c = t.P[naechster(t, [0.205, a[1] + 0.01, a[2] + 0.2], t.wsum(["Head"]) > 0.9)] + [0.0, 0.0, -0.026]
    for s in (-1, 1):
        anhaengen(t, c * [s, 1, 1] + K * [0.062, 0.058, 0.05], I, "Eyes", knochen="Head")
    # Backenbart: die Backen selbst werden breit und hängen nach hinten unten, am Rand kurze Strähnen - beide Seiten gleich
    P = t.P
    k = np.clip(t.wsum(["Head", "Neck3"]) * 1.2, 0, 1) * (1 - np.clip(t.wpre("Ear") * 2, 0, 1)) * (t.mat != "Eyes")
    k = k * np.exp(-((P[:, 1] - a[1] + 0.20) / 0.17) ** 2 - ((P[:, 2] - a[2] + 0.33) / 0.20) ** 2) * sst(0.10, 0.24, np.abs(P[:, 0]))
    t.P = P + k[:, None] * np.stack([np.sign(P[:, 0]) * 0.09, np.full(len(P), -0.05), np.full(len(P), -0.02)], 1)
    zufall = rng.uniform(size=(54, 4))
    for s in (-1, 1):
        ohr_w = t.wpre("Ear")
        haut = (t.wsum(["Head", "Neck3"]) > 0.6) & (t.P[:, 0] * s > 0) & (ohr_w < 0.1) & ~np.isin(t.mat, ["Bart", "BartD", "Eyes", "Pinsel"])
        for i in range(54):
            w = (i % 18) / 17.0
            z1, z2, z3, z4 = zufall[i]
            lage = i // 18
            f = np.array([0.55 * s, a[1] - 0.04 - 0.27 * w, a[2] - 0.38 + 0.07 * lage + 0.20 * w])
            f = f + [0, 0.04 * (z1 - 0.5), 0.04 * (z2 - 0.5)]
            nr = np.where(haut & (np.abs(t.P[:len(haut), 0]) > 0.16))[0]             # Ort auf der Backe: seitlich (x) aus den Nachbarn gemittelt
            ab = np.sum((t.P[nr][:, 1:] - f[1:]) ** 2, 1)
            o = np.argsort(ab)[:5]
            f[0] = np.average(t.P[nr[o], 0], weights=1 / (ab[o] + 1e-4))
            straehne(t, f - [0.02 * s, 0, 0], [s * 0.42, -0.75 - 0.3 * w, -0.5 + 0.1 * w],
                     0.12 + 0.05 * z3 + 0.07 * w, 0.040 + 0.008 * z4, "BartD" if lage == 0 else "Bart", 0.45, quer=(0, 0.3, 1), maske=haut, flach=0.35)
        ohr = (t.wsum(["Ear2." + ("L" if s > 0 else "R"), "Ear3." + ("L" if s > 0 else "R"), "Ear4." + ("L" if s > 0 else "R")]) > 0.0) | ((t.P[:, 0] * s > 0.1) & (t.P[:, 1] > a[1] + 0.25))
        sp = np.where(ohr & (t.P[:, 0] * s > 0) & ~np.isin(t.mat, ["Bart", "BartD"]))[0]
        sp = sp[np.argmax(t.P[sp, 1])]
        for i in range(4):
            straehne(t, t.P[sp] - [0, 0.03, 0], [s * 0.12 + 0.05 * (i - 1.5), 1.0, -0.12 + 0.05 * (i % 2)], rng.uniform(0.17, 0.22), 0.018, "Pinsel", 0.05,
                     quer=(1, 0, 0), maske=ohr, flach=0.8, stufen=3)


def luchs_farbe(t, g, P):
    """Eurasischer Luchs: gelb- bis rötlichgrau mit dunklen Flecken, Bauch, Kehle und Kinn weiss, Schwanzspitze schwarz"""
    y, z, x = P[:, 1], P[:, 2], np.abs(P[:, 0])
    nz = noise3(P, 2.5)
    nf = noise3(P, 13.0, 2.0)
    HELL = np.array([0.60, 0.53, 0.43])
    S = np.array([0.018, 0.014, 0.012])
    ru = t.wsum(TORSO) > 0.5
    ry, by = float(P[ru, 1].max()), float(np.percentile(P[ru, 1], 5))
    col = np.tile([0.40, 0.30, 0.20], (len(P), 1))
    col = mische(col, [0.32, 0.235, 0.155], sst(ry - 0.45, ry - 0.1, y) * (1 - np.clip(g["kopf"], 0, 1)))
    N = tm.normalen(P, t.I)
    bauch = np.clip(sst(0.25, 0.75, -N[:, 1]) * np.clip(g["rumpf"] + g["hals"], 0, 1), 0, 1)
    col = mische(col, HELL, bauch)
    bein = np.clip(g["bein"] + t.wsum([n for n in t.jn if "Foot" in n or "Toe" in n]), 0, 1)
    col = mische(col, [0.47, 0.37, 0.26], sst(by, by - 0.5, y) * bein * 0.7)
    fl = (1 - bauch) * (1 - np.clip(t.wsum(["Head"]) * 1.3, 0, 1)) * (1 - 0.45 * np.clip(g["hals"], 0, 1))
    fl = fl * (0.85 + 0.35 * bein) * (1 - 0.5 * np.clip(t.wsum(["FrontToe.L", "FrontToe.R", "BackToe.L", "BackToe.R"]), 0, 1))
    kopf = np.clip(t.wsum(["Head"]) * 1.2, 0, 1)
    auge = (t.mat == "Eyes")
    a = P[auge & (P[:, 0] > 0)].mean(0)
    unten = kopf * sst(a[1] - 0.12, a[1] - 0.26, y)
    col = mische(col, HELL * 1.05, unten)
    col = mische(col, HELL * 1.1, kopf * np.exp(-(((x - a[0]) / 0.10) ** 2 + ((y - a[1] - 0.03) / 0.09) ** 2 + ((z - a[2]) / 0.16) ** 2)) * 0.8)
    for dy in (0.16, 0.26):
        col = mische(col, S * 2, kopf * np.exp(-(((x - 0.09 - 0.1 * dy) / 0.022) ** 2)) * sst(a[1] + 0.06, a[1] + 0.14, y) * (1 - np.clip(g["ohr"] * 2, 0, 1)) * 0.5)
    ohr = np.clip(g["ohr"] * 1.5, 0, 1) * sst(a[1] + 0.10, a[1] + 0.22, y)
    oy = float(np.percentile(y[ohr > 0.8], 60)) if (ohr > 0.8).any() else 9.0
    hint = (N[:, 2] < 0.1) | (y > oy + 0.12)
    col = mische(col, S, ohr * hint)
    col = mische(col, HELL * 0.9, ohr * (~hint))
    b = np.isin(t.mat, ["Bart", "BartD"])
    col[b] = (mische(np.tile([0.40, 0.30, 0.20], (len(P), 1)), HELL, sst(a[1] - 0.10, a[1] - 0.24, y)) * (0.88 + 0.24 * nf[:, None]))[b]
    col[t.mat == "BartD"] *= 0.5                                           # dunkler Streif hinter dem hellen Bart
    col[t.mat == "Pinsel"] = S
    sw = g["schwanz"] > 0.5
    if sw.any():
        col[sw & (z < np.percentile(z[sw], 55))] = S
    col *= (0.88 + 0.12 * nz + 0.14 * nf)[:, None]
    col[auge] = [0.30, 0.19, 0.045]
    for s in (-1, 1):                                                       # dunkler Lidrand
        c = a * [s, 1, 1]
        col = mische(col, S * 2, sst(0.095, 0.07, np.linalg.norm(P - c, axis=1)) * (~auge))
    nase = t.mat == "Black"
    col[nase] = [0.16, 0.07, 0.055]
    nm = P[nase].mean(0)
    mund = kopf * sst(0.022, 0.008, x) * sst(nm[1] - 0.02, nm[1] - 0.05, y) * sst(nm[1] - 0.17, nm[1] - 0.14, y) * sst(nm[2] - 0.2, nm[2] - 0.1, z)
    col = mische(col, S * 3, mund * (~nase))
    fell = np.where(auge | nase | b | (t.mat == "Pinsel") | (g["schwanz"] > 0.5), 0.0, np.clip(fl, 0, 1))      # Dichte der Flecken
    kl = np.zeros(len(P))
    kl[auge] = 1
    kl[nase] = 2
    return col, fell, kl


# ---- Masse -----------------------------------------------------------------------------------------------------------
def mitziehen(l, d, b):
    """Falten vermeiden: Schultern und Hüften werden mit dem Rumpf breiter (b), die Haut des Halses so kurz wie seine Knochen"""
    for s in SEITEN:
        for k in ("FrontShoulder", "FrontUpperLeg", "BackShoulder", "BackLeg"):
            l[k + "." + s] = l.get(k + "." + s, 1.0) * b
        for k in ("FrontShoulder", "BackShoulder", "BackLeg"):
            d[k + "." + s] = (b, 1.0, 1 + (b - 1) * 0.6)
        x, y, z = d["FrontUpperLeg." + s]
        d["FrontUpperLeg." + s] = (x * (1 + (b - 1) * 0.5), y, z)
    for k, kind in (("Neck1", "Neck2"), ("Neck2", "Neck3"), ("Neck3", "Head")):
        x, _y, z = d.get(k, (1.0, 1.0, 1.0))
        d[k] = (x, l.get(kind, 1.0), z)
    return l, d


def _kuh():
    return beine({}, {}, 1.0, 1.0, 1.0)


def _pferd():
    l, d = beine({"Torso": 0.93, "Torso2": 0.93, "Torso3": 0.95}, {}, 1.05, 1.05, 1.05)
    d.update({"Head": (1.05, 1.0, 1.05), "Torso2": (1.06, 1.0, 1.04), "Torso": (1.06, 1.0, 1.04)})
    return mitziehen(l, d, 1.03)


def _schaf():
    l, d = beine({"Neck1": 0.75, "Neck2": 0.72, "Neck3": 0.78, "Head": 0.95, "Torso": 1.0, "Torso2": 1.05}, {}, 0.72, 0.72, 1.05)
    d.update({"Torso": (1.2, 1.0, 1.15), "Torso2": (1.2, 1.0, 1.15), "Torso3": (1.1, 1.0, 1.1), "Back": (1.15, 1.0, 1.1), "Head": (1.15, 1.0, 1.12),
              "Neck1": (1.2, 1.0, 1.2), "Neck2": (1.2, 1.0, 1.15), "Neck3": (1.0, 1.0, 0.95)})
    return mitziehen(l, d, 1.16)


def _ziege():
    l, d = beine({"Neck1": 0.85, "Neck2": 0.78, "Neck3": 0.75, "Head": 0.85}, {}, 0.80, 0.80, 1.08)
    d.update({"Torso": (1.15, 1.0, 1.15), "Torso2": (1.12, 1.0, 1.12), "Torso3": (1.0, 1.0, 1.05), "Head": (1.05, 1.0, 1.08)})
    return mitziehen(l, d, 1.1)


def _steinbock():
    l, d = beine({"Neck1": 0.8, "Neck2": 0.66, "Neck3": 0.62, "Head": 0.75}, {}, 0.74, 0.74, 1.18)
    d.update({"Torso": (1.12, 1.0, 1.1), "Torso2": (1.14, 1.0, 1.12), "Torso3": (1.1, 1.0, 1.08), "Neck1": (1.1, 1.0, 1.1), "Head": (0.98, 1.0, 1.0)})
    return mitziehen(l, d, 1.12)


def _gaemse():
    l, d = beine({"Neck1": 0.85, "Neck2": 0.76, "Neck3": 0.74, "Head": 0.82}, {}, 0.84, 0.84, 1.02)
    d.update({"Torso": (1.06, 1.0, 1.06), "Torso2": (1.06, 1.0, 1.06), "Torso3": (1.02, 1.0, 1.04), "Head": (0.94, 1.0, 0.96)})
    return mitziehen(l, d, 1.05)


def _luchs():
    l, d = beine({"Neck1": 0.75, "Neck2": 0.7, "Neck3": 0.8, "Torso": 0.95, "Torso2": 0.95}, {}, 0.82, 0.93, 1.3, 1.4)
    for s in SEITEN:
        for e in ("Ear2", "Ear3", "Ear4"):
            l[e + "." + s] = 0.62
        for e, f in (("Ear1", 0.72), ("Ear2", 0.74), ("Ear3", 0.72), ("Ear4", 0.6)):
            d[e + "." + s] = (f, f, f)
        d["FrontToe." + s] = d["BackToe." + s] = (1.75, 1.15, 1.4)
    for k in range(2, 9):
        l["Tail%d" % k] = 0.42 if k < 5 else 0.12
    for k in range(1, 9):
        d["Tail%d" % k] = (0.36, 0.42 if k < 5 else 0.15, 0.36)
    d.update({"Back": (1.2, 1.05, 1.12), "Torso": (1.26, 1.0, 1.14), "Torso2": (1.28, 1.0, 1.16), "Torso3": (1.15, 1.0, 1.08), "Neck1": (1.15, 1.0, 1.1), "Neck2": (1.12, 1.0, 1.08), "Head": (1.14, 1.2, 1.2)})
    return mitziehen(l, d, 1.2)


ARTEN = {
    "kuh": {"auge": ("Eye_Black", 0.10), "src": "Cow.gltf", "masse": _kuh, "fein": 0.27, "zusatz": kuh_zusatz, "farbe": kuh_farbe, "fest": ["Hooves", "Eye_Black", "Eye_White", "Horns"]},
    "pferd": {"auge": ("Eye_Black", 0.065), "src": "Horse.gltf", "masse": _pferd, "fein": 0.27, "zusatz": pferd_zusatz, "farbe": pferd_farbe, "fest": ["Hooves", "Eye_Black", "Eye_White"]},
    "schaf": {"auge": ("Material.011", 0.075), "src": "Stag.gltf", "masse": _schaf, "fein": 0.13, "mal": 3, "form": schaf_form, "zusatz": schaf_zusatz, "farbe": schaf_farbe,
              "fest": ["Material.001", "Material.011"]},
    "ziege": {"auge": ("Material.011", 0.075), "src": "Stag.gltf", "masse": _ziege, "fein": 0.2, "form": ziege_form, "zusatz": ziege_zusatz, "farbe": ziege_farbe,
              "fest": ["Material.001", "Material.011"]},
    "steinbock": {"auge": ("Material.011", 0.07), "src": "Stag.gltf", "masse": _steinbock, "fein": 0.2, "zusatz": steinbock_zusatz, "farbe": steinbock_farbe,
                  "fest": ["Material.001", "Material.011"]},
    "gaemse": {"auge": ("Material.011", 0.07), "src": "Stag.gltf", "masse": _gaemse, "fein": 0.2, "form": ziege_form, "zusatz": gaemse_zusatz,
               "farbe": gaemse_farbe, "fest": ["Material.001", "Material.011"]},
    "luchs": {"auge": None, "augen_vor": 0.02, "src": "Fox.gltf", "masse": _luchs, "fein": 0.13, "mal": 2, "form": luchs_form, "zusatz": luchs_zusatz, "farbe": luchs_farbe,
              "fest": ["Eyes", "Black"]},
}


# ---- schreiben -------------------------------------------------------------------------------------------------------
def kennzahlen(art, t, g, klasse, zusatz):
    """wie tier_modelle.py bauen(): tier_modell.gd liest sie"""
    P = t.P
    haut = ~np.isin(t.mat, ["Horn", "Horns", "Bart", "BartD", "Pinsel", "Hair", "Euter"])
    rk = (t.wsum(TORSO) > 0.5) & haut
    hk = (t.wsum(["Head"]) > 0.5) & haut
    tk = g["schwanz"] > 0.5
    eye = (klasse == 1) & (P[:, 0] > 0)
    nase = klasse == 2
    mitte = hk & (np.abs(P[:, 0]) < 0.12)

    def r(v):
        return [round(float(x), 4) for x in v] if np.ndim(v) else round(float(v), 4)
    m = {"art": art, "ruecken": r(P[rk, 1].max()), "augen": r(P[eye].mean(0)), "augen_r": r(np.ptp(P[eye, 1]) * 0.5),
         "nase": r(P[nase].mean(0)), "hoehe": r(P[:, 1].max()), "laenge": r(np.ptp(P[:, 2])), "vorne": r(P[:, 2].max()), "hinten": r(P[:, 2].min()),
         "breite": r(np.ptp(P[:, 0])), "kopf_z": r(P[hk, 2].min()), "kopf_y": r(P[hk, 1].min()), "bein_y": r(np.percentile(P[rk, 1], 3)),
         "schwanz_z": r(P[tk, 2].max()) if tk.any() else -99.0, "kopf_oben": [0.0, r(P[mitte, 1].max()), r(P[mitte][np.argmax(P[mitte, 1]), 2])]}
    m.update(zusatz)
    return m


def tempo(sk, name):
    """Geschwindigkeit (Modell-Einheiten pro s), bei der die Hufe am Boden nicht rutschen"""
    z, tab = sk.anim[name]
    g = sk.global_(tab)
    v = []
    for vh in ("Front", "Back"):
        for s in SEITEN:
            p = g[sk.nr[vh + "Toe." + s]][0]
            tief = p[:, 1] < p[:, 1].min() + 0.12 * np.ptp(p[:, 1]) + 0.01
            dz = -np.diff(p[:, 2]) / np.diff(z)
            v += list(dz[tief[1:] & tief[:-1]])
    return float(np.median(v)) if v else 0.0


def pruefen(t, sk):
    """Hufe am Boden? je Bewegung: tiefster Punkt (kleinster / grösster Wert über die Bilder), Rutschen im Stand"""
    fuss = t.wsum([n for n in t.jn if "Foot" in n or "Toe" in n]) > 0.6
    aus = {}
    for n, (_z, tab) in sk.anim.items():
        h = sk.haut(tab, fuss)
        lo = h[:, :, 1].min(1)
        je = [float(np.ptp(h[:, t.P[fuss][:, 0] * s > 0][:, :, 2].mean(1))) for s in (-1, 1)]
        aus[n] = (round(float(lo.min()), 3), round(float(lo.max()), 3), round(max(je), 3))
    return aus


def knochen_punkte(t):
    """je Knochen die äussersten Punkte seiner Haut (26 Richtungen) in seinem eigenen Raum: [[Knochen, x, y, z, x, y, z, …], …]"""
    st = t.J[np.arange(len(t.P)), np.argmax(t.W, 1)]
    ph = np.concatenate([t.P, np.ones((len(t.P), 1))], 1)
    ri = np.array([(x, y, z) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) if (x, y, z) != (0, 0, 0)], float)
    aus = []
    for j in np.unique(st):
        m = np.where(st == j)[0]
        nr = np.unique(np.argmax(t.P[m] @ ri.T, 0))
        q = (ph[m[nr]] @ t.ibm[j].T)[:, :3]
        aus.append([t.jn[j]] + [round(float(v), 3) for v in q.reshape(-1)])
    return aus


def vergroebern(t, col, ziel):
    """grobe Fassung für die Ferne: Kanten zusammenziehen (kleinster Fehler zuerst), nur vorhandene Punkte bleiben -> Dreiecke"""
    import heapq
    _, erst, inv = np.unique(np.round(t.P / 1e-4).astype(np.int64), axis=0, return_index=True, return_inverse=True)
    inv = inv.reshape(-1)
    P, C = t.P[erst], col[erst]
    F = inv[t.I]
    F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]
    n = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]])
    ar = np.linalg.norm(n, axis=1, keepdims=True)
    n = n / np.maximum(ar, 1e-12)
    eb = np.concatenate([n, -np.sum(n * P[F[:, 0]], 1, keepdims=True)], 1)
    K = np.einsum("ni,nj->nij", eb, eb) * ar[:, :, None]
    Q = np.zeros((len(P), 4, 4))
    for k in range(3):
        np.add.at(Q, F[:, k], K)
    fl = [tuple(f) for f in F.tolist()]
    an = [set() for _ in P]
    for i, f in enumerate(fl):
        for v in f:
            an[v].add(i)
    lebt = [True] * len(fl)
    stand = [0] * len(P)
    weg = [False] * len(P)
    PH = np.concatenate([P, np.ones((len(P), 1))], 1)
    heap = []

    def nachbarn(v):
        return {w for i in an[v] for w in fl[i]} - {v}

    def rein(a, b):                                                         # a verschwindet in b
        q = Q[a] + Q[b]
        d2 = float(np.sum((P[a] - P[b]) ** 2))
        heapq.heappush(heap, (float(PH[b] @ q @ PH[b]) + d2 * (1e-4 + 0.06 * float(np.sum((C[a] - C[b]) ** 2))), a, b, stand[a], stand[b]))
    for a in range(len(P)):
        for b in nachbarn(a):
            rein(a, b)
    zahl = len(fl)
    while zahl > ziel and heap:
        _c, a, b, sa, sb = heapq.heappop(heap)
        if weg[a] or weg[b] or stand[a] != sa or stand[b] != sb:
            continue
        gem = an[a] & an[b]
        if not gem or len(nachbarn(a) & nachbarn(b)) > 2:
            continue
        gut = True
        for i in an[a] - gem:
            x, y, z = fl[i]
            alt_n = np.cross(P[y] - P[x], P[z] - P[x])
            x, y, z = (b if v == a else v for v in (x, y, z))
            neu_n = np.cross(P[y] - P[x], P[z] - P[x])
            if alt_n @ neu_n < 0.25 * np.linalg.norm(alt_n) * np.linalg.norm(neu_n) + 1e-14:
                gut = False
                break
        if not gut:
            continue
        for i in gem:
            lebt[i] = False
            zahl -= 1
            for v in fl[i]:
                an[v].discard(i)
        for i in list(an[a]):
            fl[i] = tuple(b if v == a else v for v in fl[i])
            an[b].add(i)
        an[a] = set()
        weg[a] = True
        Q[b] = Q[a] + Q[b]
        stand[b] += 1
        for w in nachbarn(b):
            rein(b, w)
            rein(w, b)
    return erst[np.array([f for i, f in enumerate(fl) if lebt[i]])]


def bauen(art, ordner, nach):
    cfg = ARTEN[art]
    t = tm.Tier(Path(ordner) / cfg["src"])
    verschweissen(t)
    sk = Skelett(t)
    sk.fuesse_umhaengen()
    fest = np.isin(t.mat, cfg["fest"])
    ohr = np.clip(t.wpre("Ear") * 2, 0, 1)
    verfeinern(t, cfg["fein"], cfg.get("mal", 2))
    fest = np.isin(t.mat, cfg["fest"])
    ohr = np.clip(t.wpre("Ear") * 2, 0, 1)
    fussw = np.clip(t.wsum([n for n in t.jn if "Foot" in n or "Toe" in n]) * 1.5, 0, 1)
    glaetten(t, np.where(fest, 0.0, 1.0) * (1 - 0.8 * ohr) * (1 - 0.7 * fussw), 5)
    l, d = cfg["masse"]()
    fac = tm.umformen(t, l, d, cfg.get("form"))
    fest = np.isin(t.mat, cfg["fest"])
    glaetten(t, np.where(fest, 0.0, 1.0) * (1 - 0.8 * ohr) * (1 - 0.7 * fussw), 3)
    auf_boden(t, sk)
    mass = 0.5 * (l["FrontLowerLeg.L"] + l["BackLowerLeg.L"])
    sk.nach_umformen(fac, mass)
    t.stachel_spitze = np.zeros(0)
    if cfg["auge"]:
        augen(t, *cfg["auge"])
    cfg["zusatz"](t)
    g = t.gruppen()
    P = t.P
    N = tm.normalen(P, t.I)
    col, alpha, klasse = cfg["farbe"](t, g, P)
    col = np.clip(col, 0, 1)
    meta = kennzahlen(art, t, g, klasse, {"walk_v": round(tempo(sk, "Walk"), 3), "gallop_v": round(tempo(sk, "Gallop"), 3)})
    meta["augen"][2] = round(meta["augen"][2] + cfg.get("augen_vor", 0.0), 4)
    print("%s: %d Punkte, %d Dreiecke; %s" % (art, len(P), len(t.I), json.dumps(meta)))
    grob = vergroebern(t, np.concatenate([col, 0.5 * alpha[:, None]], 1), 2000)
    meta["umriss"] = knochen_punkte(t)
    meta["grob"] = grob.reshape(-1).tolist()
    print("   grob: %d Dreiecke, %d Punkte" % (len(grob), len(np.unique(grob))))
    print("   Hufe (tiefster Punkt von / bis, Rutschen; Einheiten): %s" % pruefen(t, sk))

    blob, views, accs = bytearray(), [], []

    def add(arr, ctype, typ, target=None, norm=False, minmax=False):
        a = np.ascontiguousarray(arr)
        while len(blob) % 4:
            blob.append(0)
        v = {"buffer": 0, "byteOffset": len(blob), "byteLength": a.nbytes}
        blob.extend(a.tobytes())
        if target:
            v["target"] = target
        views.append(v)
        ac = {"bufferView": len(views) - 1, "componentType": ctype, "count": int(a.shape[0]), "type": typ}
        if norm:
            ac["normalized"] = True
        if minmax:
            a2 = a.reshape(a.shape[0], -1)
            ac["min"], ac["max"] = [float(x) for x in a2.min(0)], [float(x) for x in a2.max(0)]
        accs.append(ac)
        return len(accs) - 1

    def rund(a, s):
        return (np.round(np.asarray(a) * s) / s).astype(np.float32)

    # benachbarte Dreiecke und Punkte hintereinander: gzip findet dann mehr
    P3 = rund(P, 1024)
    W = t.W / np.maximum(t.W.sum(1, keepdims=True), 1e-9)
    W8 = np.floor(W * 255).astype(int)
    W8[np.arange(len(W8)), np.argmax(W8, 1)] += 255 - W8.sum(1)
    J8 = np.where(W8 > 0, t.J, 0).astype(np.uint8)
    prim = {"attributes": {
        "POSITION": add(P3, 5126, "VEC3", 34962, minmax=True),
        "NORMAL": add(rund(N, 128), 5126, "VEC3", 34962),
        "COLOR_0": add((np.concatenate([col, alpha[:, None]], 1) * 255 + 0.5).astype(np.uint8), 5121, "VEC4", 34962, norm=True),
        "TEXCOORD_0": add(P3[:, [0, 1]], 5126, "VEC2", 34962),
        "TEXCOORD_1": add(np.stack([P3[:, 2], klasse.astype(np.float32)], 1), 5126, "VEC2", 34962),
        "JOINTS_0": add(J8, 5121, "VEC4", 34962),
        "WEIGHTS_0": add(W8.astype(np.uint8), 5121, "VEC4", 34962, norm=True)},
        "indices": add(t.I.reshape(-1).astype(np.uint16), 5123, "SCALAR", 34963), "material": 0}
    assert len(P) < 65535
    skin = {"name": art, "joints": t.joints, "inverseBindMatrices": add(np.array([m.T.reshape(-1) for m in t.ibm], np.float32), 5126, "MAT4")}
    nodes = [dict(n) for n in t.d["nodes"]]
    anims = []
    # bewegt EINE Bewegung einen Knochen, braucht er in allen eine Spur: sonst behält er beim Wechsel die letzte Haltung
    bewegt_t = {ni for _z, tab in sk.anim.values() for ni in tab if np.abs(tab[ni][0] - sk.T0[ni]).max() > 2e-3}
    bewegt_r = {ni for _z, tab in sk.anim.values() for ni in tab if np.abs(np.abs(tab[ni][1] @ sk.R0[ni]) - 1).max() > 1e-6}
    for name in ANIM:
        z, tab = sk.anim[name]
        samplers, chans = [], []
        zeit = add(z.astype(np.float32), 5126, "SCALAR", minmax=True)
        null = add(z[:1].astype(np.float32), 5126, "SCALAR", minmax=True)
        for ni in sk.ordnung:
            if sk.namen[ni].startswith("Pole"):
                continue
            T, R = tab[ni]
            if ni in bewegt_t:
                fix = np.ptp(T, 0).max() < 2e-3
                samplers.append({"input": null if fix else zeit, "output": add(rund(T[:1] if fix else T, 4096), 5126, "VEC3"), "interpolation": "LINEAR"})
                chans.append({"sampler": len(samplers) - 1, "target": {"node": ni, "path": "translation"}})
            R = R.copy()
            for i in range(1, len(R)):
                if np.dot(R[i], R[i - 1]) < 0:
                    R[i] = -R[i]
            fix = np.ptp(R, 0).max() < 1.5e-3
            if ni not in bewegt_r:
                continue
            q = np.round((R[:1] if fix else R) * 4095) * 8                     # 13 Bit genügen (0.02 Grad)
            samplers.append({"input": null if fix else zeit, "output": add(q.astype(np.int16), 5122, "VEC4", norm=True), "interpolation": "LINEAR"})
            chans.append({"sampler": len(samplers) - 1, "target": {"node": ni, "path": "rotation"}})
        anims.append({"name": name, "samplers": samplers, "channels": chans})
    mesh_node = [i for i, n in enumerate(nodes) if n.get("mesh") == 0][0]
    nodes[mesh_node]["name"] = art
    for i, n in enumerate(nodes):                                          # weitere Netze des Originals (Geweih) weglassen
        if n.get("mesh") not in (None, 0):
            n.pop("mesh")
            n.pop("skin", None)
    gl = {"asset": {"version": "2.0", "generator": "MoveEye werkzeuge/tier_hof.py",
                    "copyright": "Modell: Quaternius «Ultimate Animated Animals» %s, CC0 1.0 (angepasst für MoveEye)" % cfg["src"]},
          "scene": 0, "scenes": [dict(t.d["scenes"][0], extras={"moveeye": meta})], "nodes": nodes,
          "meshes": [{"name": art, "primitives": [prim]}],
          "materials": [{"name": "Fell", "pbrMetallicRoughness": {"baseColorFactor": [1, 1, 1, 1], "metallicFactor": 0, "roughnessFactor": 0.85}}],
          "skins": [skin], "animations": anims, "accessors": accs, "bufferViews": views, "buffers": [{"byteLength": 0}]}
    while len(blob) % 4:
        blob.append(0)
    gl["buffers"][0]["byteLength"] = len(blob)
    js = json.dumps(gl, separators=(",", ":"), ensure_ascii=False).encode()
    js += b" " * (-len(js) % 4)
    glb = b"glTF" + struct.pack("<II", 2, 20 + len(js) + 8 + len(blob)) + struct.pack("<I", len(js)) + b"JSON" + js + \
        struct.pack("<I", len(blob)) + b"BIN\x00" + bytes(blob)
    zu = gzip.compress(glb, 9, mtime=0)
    aus = Path(nach) / (art + "_glb.bin")
    aus.write_bytes(zu)
    print("   geschrieben: %s (%d Bytes, entpackt %d)" % (aus, len(zu), len(glb)))
    return len(zu)


def main():
    arg = sys.argv[1:]
    nach = tm.MODELLE
    if "--nach" in arg:
        i = arg.index("--nach")
        nach = Path(arg[i + 1])
        del arg[i:i + 2]
    summe = sum(bauen(a, arg[0], nach) for a in (arg[1:] or list(ARTEN)))
    print("zusammen %.3f MB" % (summe / 1e6))


if __name__ == "__main__":
    main()
