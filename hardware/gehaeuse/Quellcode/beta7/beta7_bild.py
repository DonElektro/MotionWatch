"""Einfacher Renderer für die Beta-Vorschaubilder (nur numpy + matplotlib): Dreiecke werden dicht mit Punkten belegt, mit
Tiefenpuffer projiziert und nach Lambert schattiert. Keine Grafikkarte nötig."""
import math

import numpy as np


def _punkte(v, f, dichte):
    tri = v[f]
    a, b, c = tri[:, 0], tri[:, 1], tri[:, 2]
    n = np.cross(b - a, c - a)
    area = np.linalg.norm(n, axis=1) / 2
    n = n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-12)
    k = np.maximum(1, np.round(area * dichte).astype(int))
    idx = np.repeat(np.arange(len(f)), k)
    r1, r2 = np.random.default_rng(1).random((2, len(idx)))
    s = np.sqrt(r1)
    p = (1 - s)[:, None] * a[idx] + (s * (1 - r2))[:, None] * b[idx] + (s * r2)[:, None] * c[idx]
    return p, n[idx]


def kamera(azim, elev):
    az, el = math.radians(azim), math.radians(elev)
    d = np.array([math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)])   # zum Betrachter
    right = np.cross([0, 0, 1], d); right /= np.linalg.norm(right)
    up = np.cross(d, right)
    return d, right, up


def render(teile, azim=-135, elev=25, W=900, H=700, rand=0.06, dichte=1.2, bbox=None, licht=None):
    """teile: Liste (v, f, farbe_rgb 0..1[, alpha]) -> Bild (H, W, 3) float"""
    d, right, up = kamera(azim, elev)
    L = np.array(licht if licht is not None else d + up * 0.6 + right * 0.3); L = L / np.linalg.norm(L)
    if bbox is None:
        V = np.vstack([np.asarray(t[0], float) for t in teile])
        lo, hi = V.min(0), V.max(0)
    else:
        lo, hi = np.array(bbox[0]), np.array(bbox[1])
    ecken = np.array([[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])])
    u, w = ecken @ right, ecken @ up
    su = (W * (1 - 2 * rand)) / max(np.ptp(u), 1e-6)
    sw = (H * (1 - 2 * rand)) / max(np.ptp(w), 1e-6)
    s = min(su, sw)
    cu, cw = (u.max() + u.min()) / 2, (w.max() + w.min()) / 2
    dichte = dichte * 2.2 * s * s
    alle = []
    for t in teile:
        v, f, col = np.asarray(t[0], float), np.asarray(t[1]), t[2]
        if bbox is not None:                                 # nur Dreiecke im Ausschnitt (sonst zu viele Punkte)
            tv = v[f]
            ok = np.all((tv.max(1) >= lo - 2) & (tv.min(1) <= hi + 2), axis=1)
            f = f[ok]
            if len(f) == 0:
                continue
        p, n = _punkte(v, f, dichte)
        alle.append((p, n, np.array(col, float)))
    zbuf = np.full(H * W, -np.inf)
    img = np.ones((H * W, 3))
    for p, n, col in alle:
        px = ((p @ right - cu) * s + W / 2).astype(int)
        py = (H / 2 - (p @ up - cw) * s).astype(int)
        dep = p @ d
        ok = (px >= 0) & (px < W) & (py >= 0) & (py < H)
        px, py, dep, nn = px[ok], py[ok], dep[ok], n[ok]
        nn = np.where((nn @ d)[:, None] < 0, -nn, nn)
        sh = 0.35 + 0.65 * np.clip(nn @ L, 0, 1)
        lin = py * W + px
        o = np.lexsort((dep, lin))
        lin, dep, sh = lin[o], dep[o], sh[o]
        last = np.ones(len(lin), bool); last[:-1] = lin[1:] != lin[:-1]
        lin, dep, sh = lin[last], dep[last], sh[last]
        better = dep > zbuf[lin]
        zbuf[lin[better]] = dep[better]
        img[lin[better]] = np.clip(col[None, :] * sh[better, None], 0, 1)
    img = img.reshape(H, W, 3)
    # Lücken (einzelne weisse Pixel) mit Nachbarn füllen
    z = zbuf.reshape(H, W)
    leer = ~np.isfinite(z)
    for _ in range(2):
        nb = np.zeros_like(img); cnt = np.zeros((H, W, 1))
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            sl = np.roll(np.roll(img, dy, 0), dx, 1); ok = np.roll(np.roll(~leer, dy, 0), dx, 1)
            nb += sl * ok[..., None]; cnt += ok[..., None]
        fill = leer & (cnt[..., 0] >= 3)
        img[fill] = nb[fill] / cnt[fill]
        leer = leer & ~fill
    return img
