#!/usr/bin/env python3
"""Maggie echter (Sim 3.113.0, Besitzer 20.12.2026): verfeinert das fertige Modell aus werkzeuge/maggie_modell.py.

Arbeitet auf simulator3d/modelle/maggie_hund_glb.bin (die Quelle ShibaInu.gltf braucht es dafür nicht) und schreibt es
neu. Ein zweiter Lauf auf demselben Modell wird abgewiesen (Marke asset.extras.maggie_fein).

Was das Werkzeug macht (Fotos des Besitzers als Vorlage, Verhalten unverändert – nur das Aussehen):
  1. Flecken mit scharfen Rändern: das Muster steht neu als Maske im Alpha der Vertex-Farbe (1 = braun, 0 = weiss),
     die Farbe (RGB) ist der Braunton der Stelle. shaders/maggie_fell.gdshader zieht den Rand im Shader scharf
     (Uniform «kante»), mit leicht unruhigem Verlauf statt verwaschenem Übergang.
  2. Schwanz wie auf den Fotos: der Ringelschwanz des Shiba-Modells wird ersetzt durch einen aufrechten, leicht nach
     vorne gebogenen Schwanz (braun, weisse Spitze), die Knochen Tail1–3 liegen neu entlang des Schwanzes.
  3. Pfoten schmaler und runder, Kanten weicher: eine weitere Unterteilung (jedes Dreieck in vier), sanft geglättet
     (Taubin), an den Pfoten etwas stärker und schmaler.
  4. Augen und Nase runder (eine Unterteilung, leicht geglättet). Glanz und Lichtpunkt macht maggie_modell.gd.

Aufruf: python3 werkzeuge/maggie_fein.py [EINGABE [AUSGABE]]   (ohne Angaben: das Modell im Simulator)
"""
import json
import math
import struct
import sys
from pathlib import Path

import numpy as np

MODELL = Path(__file__).resolve().parent.parent / "simulator3d" / "modelle" / "maggie_hund_glb.bin"
MARKE = 1

CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}

# Farben wie werkzeuge/maggie_modell.py
WEISS = np.array([0.9, 0.885, 0.85])
BRAUN = np.array([0.6, 0.4, 0.24])
KOPF = np.array([0.68, 0.48, 0.3])
OHRB = np.array([0.56, 0.36, 0.22])

# Schwanz (Modell-Einheiten, 1 Einheit ≈ 13 cm; vorne = +z, oben = +y)
SCHWANZ_LAENGE = 0.95          # ab dem Ansatz (Rand des Stummels), ≈ 12 cm
SCHWANZ_START = -22.0          # Grad gegen die Senkrechte, - = nach hinten
SCHWANZ_ENDE = 38.0            # Grad an der Spitze, + = nach vorne gebogen (Sichelschwanz)
SCHWANZ_SPITZE = 0.42          # Radius an der Spitze / am Ansatz
SCHWANZ_WEISS = 0.78           # ab diesem Anteil der Länge weiss
RINGE = 14
SCHWANZ_DICK = 0.22            # am Ansatz etwas dicker als der Stummel (Anteil), dann schlanker zur Spitze

# Pfoten (Modell-Einheiten): rundes, halbes Ellipsoid
PFOTE_YC = 0.16                # Höhe der «Mitte» der Pfote
PFOTE_B = 0.17                 # halbe Höhe (unten rund, Sohle leicht flach)
PFOTE_B_OBEN = 0.14            # Rücken der Pfote
PFOTE_UEBERGANG = 0.12         # darüber weich in den Lauf
PFOTE_SCHMAL = 0.8             # Breite / Länge gegenüber heute
PFOTE_VOR = 0.12               # Mitte etwas nach vorne (Zehen)


# ---- GLB lesen / schreiben -------------------------------------------------------------------------------------------
def lesen(path):
    b = Path(path).read_bytes()
    jl = struct.unpack("<I", b[12:16])[0]
    d = json.loads(b[20:20 + jl])
    o = 20 + jl
    bl = struct.unpack("<I", b[o:o + 4])[0]
    binb = b[o + 8:o + 8 + bl]

    def acc(i):
        a = d["accessors"][i]
        bv = d["bufferViews"][a["bufferView"]]
        n = NC[a["type"]]
        dt = CT[a["componentType"]]
        off = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
        arr = np.frombuffer(binb, dtype=dt, count=a["count"] * n, offset=off)
        arr = arr.reshape(a["count"], n) if n > 1 else arr
        if a.get("normalized"):
            arr = arr.astype(np.float64) / np.iinfo(dt).max
        return arr.copy()
    return d, acc


def trs(n):
    M = np.eye(4)
    if "matrix" in n:
        return np.array(n["matrix"], dtype=np.float64).reshape(4, 4).T
    x, y, z, w = n.get("rotation", [0, 0, 0, 1])
    R = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                  [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                  [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
    M[:3, :3] = R @ np.diag(n.get("scale", [1, 1, 1]))
    M[:3, 3] = n.get("translation", [0, 0, 0])
    return M


def mat_quat(m):
    t = np.trace(m)
    if t > 0:
        s = math.sqrt(t + 1.0) * 2
        return [(m[2, 1] - m[1, 2]) / s, (m[0, 2] - m[2, 0]) / s, (m[1, 0] - m[0, 1]) / s, 0.25 * s]
    i = int(np.argmax(np.diag(m)))
    if i == 0:
        s = math.sqrt(1.0 + m[0, 0] - m[1, 1] - m[2, 2]) * 2
        return [0.25 * s, (m[0, 1] + m[1, 0]) / s, (m[0, 2] + m[2, 0]) / s, (m[2, 1] - m[1, 2]) / s]
    if i == 1:
        s = math.sqrt(1.0 + m[1, 1] - m[0, 0] - m[2, 2]) * 2
        return [(m[0, 1] + m[1, 0]) / s, 0.25 * s, (m[1, 2] + m[2, 1]) / s, (m[0, 2] - m[2, 0]) / s]
    s = math.sqrt(1.0 + m[2, 2] - m[0, 0] - m[1, 1]) * 2
    return [(m[0, 2] + m[2, 0]) / s, (m[1, 2] + m[2, 1]) / s, 0.25 * s, (m[1, 0] - m[0, 1]) / s]


# ---- Netz-Hilfen -----------------------------------------------------------------------------------------------------
def unterteilen(m):
    """jedes Dreieck in vier; alle Merkmale (Lage, Ruhelage, Farbe, Gewichte) in der Kantenmitte gemittelt"""
    idx = m["idx"]
    e = np.sort(np.concatenate([idx[:, [0, 1]], idx[:, [1, 2]], idx[:, [2, 0]]]), axis=1)
    uk, inv = np.unique(e, axis=0, return_inverse=True)
    inv = inv.reshape(-1)
    n0 = len(m["pos"])
    out = {}
    for k in ("pos", "rest", "col", "W"):
        v = m[k]
        out[k] = np.concatenate([v, (v[uk[:, 0]] + v[uk[:, 1]]) * 0.5])
    nt = len(idx)
    ab, bc, ca = inv[:nt] + n0, inv[nt:2 * nt] + n0, inv[2 * nt:] + n0
    a, b, c = idx[:, 0], idx[:, 1], idx[:, 2]
    out["idx"] = np.concatenate([np.stack([a, ab, ca], 1), np.stack([ab, b, bc], 1),
                                 np.stack([ca, bc, c], 1), np.stack([ab, bc, ca], 1)])
    return out


def nachbarn(n, idx):
    e = np.concatenate([idx[:, [0, 1]], idx[:, [1, 2]], idx[:, [2, 0]]])
    e = np.unique(np.sort(e, axis=1), axis=0)
    deg = np.bincount(e.ravel(), minlength=n).astype(np.float64)
    return e, np.maximum(deg, 1.0)


def glaetten(pos, idx, gewicht, it=2):
    """Taubin (schrumpft kaum); gewicht 0..1 je Punkt (0 = fest)"""
    e, deg = nachbarn(len(pos), idx)
    p = pos.copy()
    g = gewicht[:, None]
    for _ in range(it):
        for lam in (0.5, -0.53):
            s = np.zeros_like(p)
            np.add.at(s, e[:, 0], p[e[:, 1]])
            np.add.at(s, e[:, 1], p[e[:, 0]])
            p = p + (s / deg[:, None] - p) * lam * g
    return p


def normalen(pos, idx):
    fn = np.cross(pos[idx[:, 1]] - pos[idx[:, 0]], pos[idx[:, 2]] - pos[idx[:, 0]])
    nr = np.zeros_like(pos)
    for k in range(3):
        np.add.at(nr, idx[:, k], fn)
    return nr / np.maximum(np.linalg.norm(nr, axis=1, keepdims=True), 1e-12)


def sst(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


# ---- Hauptteil -------------------------------------------------------------------------------------------------------
def main():
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else MODELL
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else src
    d, acc = lesen(src)
    if (d.get("asset", {}).get("extras") or {}).get("maggie_fein"):
        sys.exit("Schon verfeinert (asset.extras.maggie_fein) – zuerst werkzeuge/maggie_modell.py neu laufen lassen.")
    nodes = d["nodes"]
    skin = d["skins"][0]
    joints = skin["joints"]
    nj = len(joints)
    jname = [nodes[n]["name"] for n in joints]
    par = {}
    for i, n in enumerate(nodes):
        for c in n.get("children", []):
            par[c] = i

    def glob(i):
        M = trs(nodes[i])
        while i in par:
            i = par[i]
            M = trs(nodes[i]) @ M
        return M
    G = {j: glob(j) for j in joints}

    teile = []
    for p in d["meshes"][0]["primitives"]:
        at = p["attributes"]
        pos = acc(at["POSITION"]).astype(np.float64)
        jo = acc(at["JOINTS_0"]).astype(np.int64)
        w = acc(at["WEIGHTS_0"]).astype(np.float64)
        W = np.zeros((len(pos), nj))
        for k in range(4):
            np.add.at(W, (np.arange(len(pos)), jo[:, k]), w[:, k])
        uv0 = acc(at["TEXCOORD_0"]).astype(np.float64)
        uv1 = acc(at["TEXCOORD_1"]).astype(np.float64)
        teile.append({"pos": pos, "W": W, "col": acc(at["COLOR_0"]).astype(np.float64),
                      "rest": np.concatenate([uv0, uv1[:, :1]], axis=1), "k": float(uv1[0, 1]),
                      "idx": acc(p["indices"]).astype(np.int64).reshape(-1, 3), "mat": p.get("material", 0)})
    fell, nase, augen = teile

    def ws(m, ns):
        return m["W"][:, [jname.index(n) for n in ns]].sum(axis=1)

    # ---- 1) Maske aus den alten Farben: col = s * (weiss + b * (braun - weiss)) --------------------------------------
    ohr = ws(fell, [n for n in jname if n.startswith("Ear")])
    kopf = ws(fell, ["Head", "Neck3", "Neck1", "Neck2"]) + ohr
    braun = np.where(ohr[:, None] > 0.5, OHRB, np.where(kopf[:, None] > 0.4, KOPF, BRAUN))
    c = fell["col"][:, :3]
    A0 = np.broadcast_to(WEISS, c.shape)
    A1 = braun - WEISS
    # kleinste Quadrate je Punkt für (s, s*b)
    a00 = (A0 * A0).sum(1)
    a01 = (A0 * A1).sum(1)
    a11 = (A1 * A1).sum(1)
    b0 = (A0 * c).sum(1)
    b1 = (A1 * c).sum(1)
    det = a00 * a11 - a01 * a01
    s = (b0 * a11 - b1 * a01) / det
    t = (a00 * b1 - a01 * b0) / det
    maske = np.clip(t / np.maximum(s, 1e-6), 0.0, 1.0)
    fell["col"] = np.concatenate([braun, maske[:, None]], axis=1)

    # ---- 2) Schwanz ersetzen -----------------------------------------------------------------------------------------
    t23 = ws(fell, ["Tail2", "Tail3"])
    weg = (t23[fell["idx"]] > 0.5).any(axis=1)
    idx = fell["idx"][~weg]
    # offener Rand am Stummel (hinten am Rumpf)
    e = np.sort(np.concatenate([idx[:, [0, 1]], idx[:, [1, 2]], idx[:, [2, 0]]]), axis=1)
    uk, cnt = np.unique(e, axis=0, return_counts=True)
    rand = uk[cnt == 1]
    rand = rand[(fell["pos"][rand[:, 0], 2] < -0.5)]
    # Randkanten in Dreiecks-Richtung (für die Reihenfolge der Schlaufe)
    ger = {}
    for a, b, cc in idx:
        for u, v in ((a, b), (b, cc), (cc, a)):
            k = (min(u, v), max(u, v))
            if any((rand == k).all(axis=1)):
                ger[u] = v
    start = next(iter(ger))
    loop = [start]
    while ger[loop[-1]] != start:
        loop.append(ger[loop[-1]])
    loop = np.array(loop)
    lp = fell["pos"][loop]
    c0 = lp.mean(axis=0)
    r0 = np.linalg.norm(lp - c0, axis=1).mean()
    # Richtung der Schlaufe: senkrecht zur Ebene, vom Rumpf weg (nach oben)
    _, _, vt = np.linalg.svd(lp - c0)
    nrm = vt[2] if vt[2][1] > 0 else -vt[2]
    # Mittellinie in der y-z-Ebene: Winkel gegen die Senkrechte von START nach ENDE
    L = SCHWANZ_LAENGE
    ss = np.linspace(0.0, 1.0, RINGE + 1)
    ang = np.radians(SCHWANZ_START + (SCHWANZ_ENDE - SCHWANZ_START) * ss ** 1.6)
    tang = np.stack([np.zeros_like(ang), np.cos(ang), np.sin(ang)], axis=1)
    tang[0] = nrm                                       # am Ansatz wie der Rand
    for i in range(1, 3):
        tang[i] = tang[i] * (i / 3.0) + nrm * (1 - i / 3.0)
    tang /= np.linalg.norm(tang, axis=1, keepdims=True)
    mitte = [c0]
    for i in range(1, len(ss)):
        mitte.append(mitte[-1] + (tang[i - 1] + tang[i]) * 0.5 * L / RINGE)
    mitte = np.array(mitte)
    radius = r0 * (1.0 + SCHWANZ_DICK * np.sin(np.clip(ss / 0.25, 0, 1) * math.pi / 2)) * \
        (1.0 - (1.0 - SCHWANZ_SPITZE) * ss ** 1.4)
    # Knochen neu: Tail1 bleibt am Platz (Richtung zum Ansatz), Tail2 bei 18 %, Tail3 bei 55 % der Länge
    j1, j2, j3 = (joints[jname.index(n)] for n in ("Tail1", "Tail2", "Tail3"))
    p1 = G[j1][:3, 3]
    i2, i3 = int(round(0.18 * RINGE)), int(round(0.55 * RINGE))
    kpos = {j1: p1, j2: mitte[i2], j3: mitte[i3]}
    kdir = {j1: (mitte[i2] - p1), j2: (mitte[i3] - mitte[i2]), j3: (mitte[-1] - mitte[i3])}
    neuG = {}
    for j in (j1, j2, j3):
        y = kdir[j] / np.linalg.norm(kdir[j])
        x = np.array([1.0, 0.0, 0.0])
        x = x - y * (x @ y)
        x /= np.linalg.norm(x)
        z = np.cross(x, y)
        M = np.eye(4)
        M[:3, :3] = np.stack([x, y, z], axis=1)
        M[:3, 3] = kpos[j]
        neuG[j] = M
    # Ringe: der erste Ring ist die Schlaufe selbst; die anderen gleich viele Punkte, ausgerichtet an der Schlaufe
    nl = len(loop)
    u0 = lp[0] - c0
    u0 = u0 - nrm * (u0 @ nrm)
    u0 /= np.linalg.norm(u0)
    winkel = []
    for q in lp:
        v = q - c0
        v = v - nrm * (v @ nrm)
        winkel.append(math.atan2(np.cross(u0, v) @ nrm, u0 @ v))
    winkel = np.array(winkel)
    neu_p, neu_t = [], []
    vorher_u = u0
    for i in range(1, len(ss)):
        tg = tang[i]
        u = vorher_u - tg * (vorher_u @ tg)
        u /= np.linalg.norm(u)
        vorher_u = u
        v = np.cross(tg, u)
        for w_ in winkel:
            neu_p.append(mitte[i] + radius[i] * (math.cos(w_) * u + math.sin(w_) * v))
            neu_t.append(ss[i])
    spitze = mitte[-1] + tang[-1] * radius[-1] * 0.9
    neu_p.append(spitze)
    neu_t.append(1.0)
    neu_p = np.array(neu_p)
    neu_t = np.array(neu_t)
    n0 = len(fell["pos"])
    ring = lambda i: (loop if i == 0 else n0 + (i - 1) * nl + np.arange(nl))   # noqa: E731
    tris = []
    for i in range(RINGE):
        a, b = ring(i), ring(i + 1)
        for k in range(nl):
            k2 = (k + 1) % nl
            tris.append((a[k], a[k2], b[k2]))
            tris.append((a[k], b[k2], b[k]))
    last = ring(RINGE)
    sp = n0 + len(neu_p) - 1
    for k in range(nl):
        tris.append((last[k], last[(k + 1) % nl], sp))
    tris = np.array(tris)
    # Ausrichtung wie die Dreiecke des Rumpfs (Schlaufe läuft in der Dreiecks-Richtung: dann umdrehen, falls nötig)
    fn = np.cross(np.concatenate([fell["pos"], neu_p])[tris[:, 1]] - np.concatenate([fell["pos"], neu_p])[tris[:, 0]],
                  np.concatenate([fell["pos"], neu_p])[tris[:, 2]] - np.concatenate([fell["pos"], neu_p])[tris[:, 0]])
    mitte_t = np.concatenate([fell["pos"], neu_p])[tris].mean(axis=1)
    achse_n = np.repeat(mitte, 1, axis=0)
    _ = achse_n
    nahe = np.array([mitte[np.argmin(np.linalg.norm(mitte - q, axis=1))] for q in mitte_t])
    if ((fn * (mitte_t - nahe)).sum(axis=1) < 0).mean() > 0.5:
        tris = tris[:, [0, 2, 1]]
    # Gewichte entlang der Länge: Tail1 -> Tail2 -> Tail3
    Wn = np.zeros((len(neu_p), nj))
    k1, k2, k3 = (jname.index(n) for n in ("Tail1", "Tail2", "Tail3"))
    f2, f3 = i2 / RINGE, i3 / RINGE
    a12 = sst(0.0, f2, neu_t)
    a23 = sst(f2, f3, neu_t)
    Wn[:, k1] = 1 - a12
    Wn[:, k2] = a12 * (1 - a23)
    Wn[:, k3] = a23
    # Rand der Schlaufe gleich gewichten wie der erste Ring (kein Riss beim Wedeln)
    Cn = np.concatenate([np.broadcast_to(BRAUN, (len(neu_p), 3)),
                         (1 - sst(SCHWANZ_WEISS - 0.05, SCHWANZ_WEISS + 0.05, neu_t))[:, None]], axis=1)
    # ohne die Punkte des alten Schwanzes
    alle_p = np.concatenate([fell["pos"], neu_p])
    alle = {"pos": alle_p, "rest": np.concatenate([fell["rest"], neu_p]),
            "col": np.concatenate([fell["col"], Cn]), "W": np.concatenate([fell["W"], Wn]),
            "idx": np.concatenate([idx, tris])}
    benutzt = np.zeros(len(alle_p), bool)
    benutzt[alle["idx"].ravel()] = True
    neu_nr = np.cumsum(benutzt) - 1
    for k in ("pos", "rest", "col", "W"):
        alle[k] = alle[k][benutzt]
    alle["idx"] = neu_nr[alle["idx"]]
    fell = alle

    # ---- 3) feiner und runder: Unterteilen, Glätten, Pfoten schmaler -------------------------------------------------
    fell = unterteilen(fell)
    ohr = ws(fell, [n for n in jname if n.startswith("Ear")])
    pfote = ws(fell, [n for n in jname if n.startswith(("FF", "IKFront", "IKBack"))])
    y = fell["pos"][:, 1]
    gw = np.where(ohr > 0.3, 0.0, 1.0)
    p = glaetten(fell["pos"], fell["idx"], gw, it=2)
    # Pfoten: statt Keil mit Kante eine runde, kompakte «Katzenpfote» (halbes Ellipsoid, etwas schmaler), nach oben
    # weich in den Lauf übergehend
    for sd in ("L", "R"):
        for vb in ("Front", "Back"):
            ns = ["FF." + sd, "IKFrontLeg." + sd] if vb == "Front" else ["FFB." + sd, "IKBackLeg." + sd]
            m = (ws(fell, ns) > 0.25) & (y < PFOTE_YC + PFOTE_UEBERGANG + 0.05)
            boden = m & (y < 0.06)
            if not boden.any():
                continue
            cx, cz = p[boden, 0].mean(), p[boden, 2].mean()
            ha = PFOTE_SCHMAL * (p[boden, 0].max() - p[boden, 0].min()) / 2
            hc = PFOTE_SCHMAL * (p[boden, 2].max() - p[boden, 2].min()) / 2
            cz += hc * PFOTE_VOR                            # die Zehen schauen nach vorne
            q = p[m]
            dx = (q[:, 0] - cx) / ha
            dz = (q[:, 2] - cz) / hc
            dv = (q[:, 1] - PFOTE_YC) / PFOTE_B
            nn = np.maximum(np.sqrt(dx * dx + dz * dz + dv * dv), 1e-6)
            ziel = np.stack([cx + dx / nn * ha, PFOTE_YC + dv / nn * PFOTE_B, cz + dz / nn * hc], axis=1)
            # oberhalb: nur was über die Pfote hinausragt, waagrecht einziehen (keine Kuppel, keine Mulde)
            oben = q[:, 1] >= PFOTE_YC
            nh = np.maximum(np.sqrt(dx * dx + dz * dz), 1e-6)
            k = np.minimum(1.0, 1.0 / nh)[oben]
            ziel[oben] = np.stack([cx + (q[oben, 0] - cx) * k, q[oben, 1], cz + (q[oben, 2] - cz) * k], axis=1)
            # vorne über den Zehen: Rücken der Pfote fällt rund zu den Zehen ab (keine flache Stufe)
            dvt = (q[:, 1] - PFOTE_YC) / PFOTE_B_OBEN
            nt = np.maximum(np.sqrt(dx * dx + dz * dz + dvt * dvt), 1e-6)
            vorn = oben & (dz > 0.25) & (q[:, 1] < PFOTE_YC + PFOTE_B_OBEN)
            ziel[vorn] = np.stack([cx + dx[vorn] / nt[vorn] * ha, PFOTE_YC + dvt[vorn] / nt[vorn] * PFOTE_B_OBEN,
                                   cz + dz[vorn] / nt[vorn] * hc], axis=1)
            ziel[:, 1] = np.maximum(ziel[:, 1], 0.0)
            f = sst(PFOTE_YC + PFOTE_UEBERGANG, PFOTE_YC + 0.02, q[:, 1])[:, None]
            p[m] = q * (1 - f) + ziel * f
    pg = np.clip(pfote * 1.5, 0.0, 1.0) * gw
    unten = p[:, 1] < 0.02                              # Sohle bleibt am Boden
    p2 = glaetten(p, fell["idx"], pg * np.where(unten, 0.3, 1.0), it=3)
    p2[:, 1] = np.maximum(p2[:, 1], 0.0)
    fell["pos"] = p2

    def rund(m):
        m = unterteilen(m)
        m["pos"] = glaetten(m["pos"], m["idx"], np.ones(len(m["pos"])), it=2)
        return m
    nase = rund(nase)
    augen = rund(augen)

    lo = min(fell["pos"][:, 1].min(), nase["pos"][:, 1].min())
    T2 = fell["W"][:, jname.index("Torso2")] > 0.5
    print("Rücken (höchster Punkt am Torso2, für maggie_modell.gd RUECKEN): %.4f" % (fell["pos"][T2, 1].max() - lo))
    print("Fell: %d Punkte, %d Dreiecke; Boden %.4f" % (len(fell["pos"]), len(fell["idx"]), lo))

    # ---- 4) schreiben ------------------------------------------------------------------------------------------------
    blob = bytearray()
    views, accs = [], []

    def add(arr, ctype, typ, target=None, norm=False, minmax=False):
        arr = np.ascontiguousarray(arr)
        while len(blob) % 4:
            blob.append(0)
        off = len(blob)
        blob.extend(arr.tobytes())
        bv = {"buffer": 0, "byteOffset": off, "byteLength": arr.nbytes}
        if target:
            bv["target"] = target
        views.append(bv)
        a = {"bufferView": len(views) - 1, "componentType": ctype, "count": len(arr), "type": typ}
        if norm:
            a["normalized"] = True
        if minmax:
            a["min"] = arr.min(axis=0).tolist()
            a["max"] = arr.max(axis=0).tolist()
        accs.append(a)
        return len(accs) - 1

    prims = []
    for m, mat in ((fell, 0), (nase, 1), (augen, 2)):
        pos = m["pos"].copy()
        pos[:, 1] -= lo
        Wm = m["W"] / np.maximum(m["W"].sum(axis=1, keepdims=True), 1e-9)
        top = np.argsort(-Wm, axis=1)[:, :4]
        tw = np.take_along_axis(Wm, top, axis=1)
        tw = tw / np.maximum(tw.sum(axis=1, keepdims=True), 1e-9)
        r = m["rest"]
        k = float(m.get("k", 0.0)) if "k" in m else float(mat)
        prims.append({"attributes": {
            "POSITION": add(pos.astype(np.float32), 5126, "VEC3", 34962, minmax=True),
            "NORMAL": add(normalen(pos, m["idx"]).astype(np.float32), 5126, "VEC3", 34962),
            "COLOR_0": add(np.round(np.clip(m["col"], 0, 1) * 255).astype(np.uint8), 5121, "VEC4", 34962, norm=True),
            "TEXCOORD_0": add(r[:, [0, 1]].astype(np.float32), 5126, "VEC2", 34962),
            "TEXCOORD_1": add(np.stack([r[:, 2], np.full(len(r), k)], axis=1).astype(np.float32), 5126, "VEC2", 34962),
            "JOINTS_0": add(top.astype(np.uint8), 5121, "VEC4", 34962),
            "WEIGHTS_0": add(tw.astype(np.float32), 5126, "VEC4", 34962)},
            "indices": add(m["idx"].astype(np.uint16 if m["idx"].max() < 65535 else np.uint32).ravel(),
                           5123 if m["idx"].max() < 65535 else 5125, "SCALAR", 34963),
            "material": mat})
    # Knochen: Tail1–3 neu, alle um den Boden verschoben wie bisher (lo)
    Gn = dict(G)
    Gn.update(neuG)
    sh = np.eye(4)
    sh[1, 3] = -lo
    for j in joints:
        Gn[j] = sh @ Gn[j]
    ibm = np.stack([np.linalg.inv(Gn[j]).T for j in joints]).astype(np.float32).reshape(-1, 16)
    ibm_i = add(ibm, 5126, "MAT4")
    root = [i for i in range(len(nodes)) if i not in par]
    for j in joints:
        pj = par.get(j)
        Pg = Gn[pj] if pj in Gn else (glob(pj) if pj is not None else np.eye(4))
        if pj is not None and pj not in Gn:
            Pg = sh @ Pg
        Lm = np.linalg.inv(Pg) @ Gn[j]
        n = nodes[j]
        for k in ("matrix", "scale"):
            n.pop(k, None)
        R = Lm[:3, :3]
        n["translation"] = Lm[:3, 3].tolist()
        n["rotation"] = mat_quat(R / np.linalg.norm(R, axis=0))
    _ = root
    d["meshes"][0]["primitives"] = prims
    skin["inverseBindMatrices"] = ibm_i
    d["accessors"] = accs
    d["bufferViews"] = views
    while len(blob) % 4:
        blob.append(0)
    d["buffers"] = [{"byteLength": len(blob)}]
    d["asset"].setdefault("extras", {})["maggie_fein"] = MARKE
    d["asset"]["generator"] = "MoveEye werkzeuge/maggie_modell.py + maggie_fein.py"
    js = json.dumps(d, separators=(",", ":")).encode()
    while len(js) % 4:
        js += b" "
    total = 12 + 8 + len(js) + 8 + len(blob)
    data = struct.pack("<III", 0x46546C67, 2, total) + struct.pack("<II", len(js), 0x4E4F534A) + js + \
        struct.pack("<II", len(blob), 0x004E4942) + bytes(blob)
    out.write_bytes(data)
    print("geschrieben:", out, len(data), "Bytes")


if __name__ == "__main__":
    main()
