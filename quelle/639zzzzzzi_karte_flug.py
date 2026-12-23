#@ MoveEye – Teil 639zzzzzzi: «Tour abspielen» auf der 3D-Karte (/karte) – die Kamera fliegt schräg von hinten der Tour nach, die Linie zeigt das Tempo in fünf Farben, Höhenprofil zum Spulen, auch im Vollbild. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: karte, programm
#@ Einstieg: FLUG_JS (window.KF: knopf(tour, zeile), start(tour), ende()), kf_tour(tour) (GET /api/touren?id=…&flug=1 in 639zzx)
#@ Überschreibt: –
#@ Startet: –
#@ Tests: flug_selftest
#@ Entscheide: Kamera schräg von hinten, 1–3 Min. je nach Länge, fünf Tempofarben, Knöpfe verschwinden nach 3 s, auch im Vollbild (Besitzer 23.12.2026, 14:15)
# ----------------------------------------------------------------------------
#   * Server (kf_tour): Pausen und GPS-Ausreisser heraus, die Tour in gleich lange Schritte geteilt, Tempo über ein Stück Weg
#     gemittelt. Tempo nur, wenn die Datei Uhrzeiten hatte (639zzx behält die Sekunden seit dem Start, nicht das Datum).
#   * Browser: Höhen aus dem Relief (639zzzzzzh K.hoeheFeld), die ganze Kamerafahrt wird vor dem Start gerechnet und geglättet
#     (kein Zittern, nie im Berg); Linie und Punkt zeichnet eine eigene WebGL-Ebene (das Gelände muss dafür nicht neu gemalt werden).
#   * Schliessen stellt Ausschnitt, 2D / 3D, Ebenen, Bedienung und Vollbild wieder her.
_HX_FLUG = {
    "Play the tour": ("Tour abspielen", "Lire la randonnée", "Riproduci l’escursione", "Far ir la tura"),
    "Loading the route …": ("Strecke wird geladen …", "Chargement du parcours …", "Caricamento del percorso …", "Chargiar il traject …"),
    "No 3D heights for this area.": ("Für diese Gegend gibt es keine 3D-Höhendaten.", "Pas de données d’altitude 3D pour cette région.",
                                     "Nessun dato di quota 3D per questa zona.", "Naginas datas d’autezza 3D per questa regiun."),
    "Close": ("Schliessen", "Fermer", "Chiudi", "Serrar"),
    "slow": ("langsam", "lent", "lento", "plaun"),
    "fast": ("schnell", "rapide", "veloce", "spert"),
    "of": ("von", "sur", "di", "da"),
    "Play": ("Abspielen", "Lire", "Riproduci", "Far ir"),
    "Pause": ("Pause", "Pause", "Pausa", "Pausa"),
    "Flight speed": ("Tempo des Flugs", "Vitesse du vol", "Velocità del volo", "Sveltezza dal sgol"),
    "Height profile: tap to jump": ("Höhenprofil: antippen zum Spulen", "Profil d’altitude : toucher pour avancer", "Profilo altimetrico: toccare per spostarsi",
                                    "Profil d’autezza: tutgar per siglir"),
}
hx_register(_HX_FLUG)

FLUG_PY = r'''
KF_N = 1500                                                # steps of one tour at most
KF_PAUSE_M = 18.0                                          # m: staying within this for KF_PAUSE_S seconds or longer = a rest
KF_PAUSE_S = 60.0
KF_VMAX = 70.0                                             # m/s: a faster jump between two points is a GPS error


def _kf_clean(P):
    """[(lat, lon, seconds | None)] without double points and without single points far off the way (GPS errors)"""
    out = []
    for i, p in enumerate(P):
        if out and kt_dist(out[-1], p) < 0.3 and p[2] is None:
            continue
        if out and i + 1 < len(P):
            a, b, c = kt_dist(out[-1], p), kt_dist(p, P[i + 1]), kt_dist(out[-1], P[i + 1])
            if a > 60 and b > 60 and a + b > 4 * c + 60:    # there and back in one point
                continue
            if p[2] is not None and out[-1][2] is not None and P[i + 1][2] is not None and a > 60 and a / max(0.5, p[2] - out[-1][2]) > KF_VMAX and c < a:
                continue
        out.append(p)
    return out


def _kf_unpause(P):
    """standing still (a rest) out of a recorded way: the points of a rest become one, its seconds do not count"""
    n = len(P)
    off, i, res = 0.0, 0, []
    while i < n:
        res.append((P[i][0], P[i][1], P[i][2] - off))
        j = i + 1                                          # how long does the way stay within the small circle around this point?
        while j < n and kt_dist(P[i], P[j]) < KF_PAUSE_M:
            j += 1
        if j - 1 > i and P[j - 1][2] - P[i][2] >= KF_PAUSE_S:
            off += P[j - 1][2] - P[i][2]
            i = j
        else:
            i += 1
    return res


def _kf_glatt(P, win):
    """the trembling of the GPS out of a recorded way: every point = mean of the points within «win» metres of way around it (its time
    too, so that a point keeps the tempo of its surroundings); a way with few points stays as it is"""
    n, D = len(P), [0.0]
    for i in range(1, n):
        D.append(D[-1] + kt_dist(P[i - 1], P[i]))
    S = [(0.0, 0.0, 0.0)]
    for p in P:
        S.append((S[-1][0] + p[0], S[-1][1] + p[1], S[-1][2] + p[2]))
    out, a, b = [], 0, 0
    for i in range(n):
        w = min(win, D[i], D[-1] - D[i])                   # the same on both sides: start and end stay where they are
        while D[a] < D[i] - w - 1e-6:
            a += 1
        while b < n and D[b] <= D[i] + w + 1e-6:
            b += 1
        k = min(i - a, b - 1 - i)
        c = 2 * k + 1
        out.append(tuple((S[i + k + 1][j] - S[i - k][j]) / c for j in range(3)))
    return out


def _kf_at(D, V, x, k):
    """value at the way x (D rising), k = where to start looking -> (value, k)"""
    while k < len(D) - 2 and D[k + 1] < x:
        k += 1
    d = D[k + 1] - D[k]
    return V[k] + (V[k + 1] - V[k]) * (min(1.0, max(0.0, (x - D[k]) / d)) if d > 0 else 0.0), k


def _kf_skala(v):
    """smooth ends of the colour scale in km/h (five equal steps)"""
    q = sorted(v)
    a, b = q[int(len(q) * 0.03)], q[min(len(q) - 1, int(len(q) * 0.97))]
    r = 1 if b < 20 else 5
    lo, hi = int(a // r) * r, -int(-b // r) * r
    if hi - lo < 4 * r:
        hi = lo + 4 * r
    return [lo, hi]


KF_ART = {"city": ("o", 900), "town": ("o", 850), "village": ("o", 800), "suburb": ("o", 500), "quarter": ("o", 450), "neighbourhood": ("o", 350),
          "hamlet": ("o", 600), "isolated_dwelling": ("o", 250), "peak": ("g", 1500), "volcano": ("g", 1500), "saddle": ("p", 700), "pass": ("p", 900),
          "lake": ("s", 700), "reservoir": ("s", 600)}      # kind in the place search -> what it is on the screen, how far from the way (m)
KF_HUETTE = re.compile(r"h(ü|ue)tt|hitt|caban|capann|camona|refuge|rifugio|berghaus|berggasth|bergrestaurant|gasthaus", re.I)
KF_KACHELN = 400                                           # map tiles that are looked through for huts at most


def _kf_mvt(b):
    """fields of a protobuf message: (number, value) - only what a vector tile has"""
    i, n = 0, len(b)

    def vi():
        nonlocal i
        x = k = 0
        while True:
            c = b[i]; i += 1
            x |= (c & 127) << k; k += 7
            if c < 128:
                return x
    while i < n:
        t = vi()
        w = t & 7
        if w == 0:
            yield t >> 3, vi()
        elif w == 2:
            m = vi(); yield t >> 3, b[i:i + m]; i += m
        elif w in (1, 5):
            m = 8 if w == 1 else 4
            yield t >> 3, b[i:i + m]; i += m
        else:
            return


def _kf_pois(b, z, x, y):
    """[(name, kind, lat, lon)] of the layer «pois» of one vector tile"""
    out = []
    for f, L_ in _kf_mvt(b):
        if f != 3:
            continue
        F = list(_kf_mvt(L_))
        if next((v for k, v in F if k == 1), b"") != b"pois":
            continue
        K = [v.decode("utf-8", "replace") for k, v in F if k == 3]
        V = [next((v.decode("utf-8", "replace") for k, v in _kf_mvt(v_) if k == 1), None) for k_, v_ in F if k_ == 4]
        ext = next((v for k, v in F if k == 5), 4096)
        for k, v in F:
            if k != 2:
                continue
            g = dict(_kf_mvt(v))
            tg = [q for q in _kf_vi(g.get(2, b""))]
            P = {K[tg[i]]: V[tg[i + 1]] for i in range(0, len(tg) - 1, 2) if tg[i] < len(K) and tg[i + 1] < len(V)}
            G = _kf_vi(g.get(4, b""))
            if g.get(3) != 1 or len(G) < 3 or not P.get("name"):
                continue
            px, py = ((q >> 1) ^ -(q & 1) for q in G[1:3])
            n = 1 << z
            out.append((P.get("name"), P.get("kind"), math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * (y + py / ext) / n)))), (x + px / ext) / n * 360 - 180))
    return out


def _kf_vi(b):
    out, x, k = [], 0, 0
    for c in b:
        x |= (c & 127) << k; k += 7
        if c < 128:
            out.append(x); x = k = 0
    return out


def _kf_huetten(P):
    """huts and mountain inns near the way, out of the map tiles (zoom 15; fewer details further out are not in there)"""
    import gzip
    try:
        pm = kq_pm("tiles")
        z = 15
        if pm.maxz < z:
            return []
        n, T = 1 << z, {}
        for la, lo in P:
            x, y = (lo + 180) / 360 * n, (1 - math.asinh(math.tan(math.radians(la))) / math.pi) / 2 * n
            for dx in (-0.4, 0.4):
                for dy in (-0.4, 0.4):
                    T[(int(x + dx), int(y + dy))] = 1
        out = []
        for x, y in list(T)[:KF_KACHELN]:
            b = pm.tile(z, x, y)
            if b:
                out += [(nm, "h", la, lo) for nm, k, la, lo in _kf_pois(gzip.decompress(b) if b[:2] == b"\x1f\x8b" else b, z, x, y)
                        if k in ("alpine_hut", "wilderness_hut") or (k in ("restaurant", "hotel", "shelter", "guest_house", "hostel") and KF_HUETTE.search(nm))]
        return out
    except Exception as e:                                 # without huts the flight is still a flight
        log_quiet("maps.tour_huts", e)
        return []


def kf_orte(P):
    """names along the way: [[name, kind o | g | p | s | h, lat, lon, height | None, weight], …] (places, peaks, passes, lakes, huts), at most 80"""
    if not kq_on() or len(P) < 2:
        return []
    W = np.array(P[::max(1, len(P) // 400)] + [P[-1]], dtype=float)
    kx, ky = 111195.0 * math.cos(math.radians(float(W[:, 0].mean()))), 111195.0
    a, b = W.min(0) - (1500 / ky, 1500 / kx), W.max(0) + (1500 / ky, 1500 / kx)
    db = kq_db()
    with KQ_RT["lock"]:
        rows = db.execute("SELECT name, kind, lat, lon, ele, rank FROM ort WHERE lat BETWEEN ? AND ? AND lon BETWEEN ? AND ? AND kind IN (%s)"
                          % ",".join("?" * len(KF_ART)), (float(a[0]), float(b[0]), float(a[1]), float(b[1]), *KF_ART)).fetchall()
    out, da = [], set()

    def weit(la, lo):
        return float(np.sqrt(((W[:, 0] - la) * ky) ** 2 + ((W[:, 1] - lo) * kx) ** 2).min())
    for nm, _k, la, lo in _kf_huetten([tuple(p) for p in W]):
        d = weit(la, lo)
        if d < 450 and nm not in da:
            da.add(nm); out.append([nm, "h", round(la, 5), round(lo, 5), None, 800 - d / 3])
    for nm, k, la, lo, ele, rank in rows:
        art, m = KF_ART[k]
        d = weit(la, lo)
        if art == "g" and not ele:
            m = 500                                        # a hill without a height: only close by
        if d < m and nm not in da:
            da.add(nm); out.append([nm, art, la, lo, ele, rank - d / 5])
    out.sort(key=lambda o: -o[5])
    return [o[:5] + [round(o[5])] for o in out[:80]]


def kf_tour(t):
    """the way of a tour for the flight: {"m": metres, "p": [[lat, lon], …] in equal steps, "v": [km/h, …] | None, "sk": [lo, hi] | None}"""
    zt = t.get("zt")
    P = [(p[0], p[1], zt[i] if zt else None) for i, p in enumerate(t["pts"])]
    if zt:
        P = [p for p in P if p[2] is not None]
    P = _kf_clean(P)
    if zt and len(P) > 2:
        P = _kf_glatt(_kf_glatt(_kf_unpause(P), 25.0), 15.0)
    D = [0.0]
    for i in range(1, len(P)):
        D.append(D[-1] + kt_dist(P[i - 1], P[i]))
    m = D[-1]
    if len(P) < 2 or m < 50:
        return {"m": round(m), "p": [], "v": None, "sk": None, "o": []}
    n = int(max(60, min(KF_N, m / 8.0)))
    out, k, LA, LO = [], 0, [p[0] for p in P], [p[1] for p in P]
    for i in range(n + 1):
        x = m * i / n
        la, k = _kf_at(D, LA, x, k)
        lo, k = _kf_at(D, LO, x, k)
        out.append([round(la, 6), round(lo, 6)])
    v = sk = None
    if zt:
        T, w, v, ka, kb = [p[2] for p in P], max(60.0, m / 100.0), [], 0, 0
        for i in range(n + 1):
            x = m * i / n
            a, b = max(0.0, x - w), min(m, x + w)
            ta, ka = _kf_at(D, T, a, ka)
            tb, kb = _kf_at(D, T, b, kb)
            v.append((b - a) / max(0.5, tb - ta) * 3.6)
        v = [sorted(v[max(0, i - 2):i + 3])[len(v[max(0, i - 2):i + 3]) // 2] for i in range(len(v))]      # a last single jump out
        sk = _kf_skala(v)
        v = [round(min(x, KF_VMAX * 3.6), 1) for x in v]
    return {"m": round(m), "p": out, "v": v, "sk": sk, "o": kf_orte(out)}
'''
zd_exec(FLUG_PY, "639zzzzzzi_karte_flug.py")

FLUG_CSS = """
#kf{position:absolute;inset:0;z-index:6;color:#fff;font:400 15px/1.3 -apple-system,BlinkMacSystemFont,system-ui,sans-serif;touch-action:none;-webkit-user-select:none;user-select:none;--t:env(safe-area-inset-top,0px);--b:env(safe-area-inset-bottom,0px);--l:env(safe-area-inset-left,0px);--r:env(safe-area-inset-right,0px)}
#kq-map:not(.kq-fs) #kf{--t:0px;--b:0px;--l:0px;--r:0px}
#kf[hidden]{display:none}
#kf .k,#kf button{position:absolute;background:rgba(28,28,30,.86);color:#fff;border:0;border-radius:12px;box-sizing:border-box}
#kf button{height:44px;min-width:44px;padding:0 12px;border-radius:22px;font:500 16px/1 -apple-system,BlinkMacSystemFont,system-ui,sans-serif;transition:opacity .3s;cursor:pointer;display:flex;align-items:center;justify-content:center}
#kf button svg{width:20px;height:20px;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
#kf button:focus-visible{outline:3px solid #64a8ff;outline-offset:2px}
#kf.leer button{opacity:0;pointer-events:none}
#kf-x{left:calc(12px + var(--l));top:calc(12px + var(--t))}
#kf-f{left:calc(64px + var(--l));top:calc(12px + var(--t))}
#kf-i{right:calc(12px + var(--r));top:calc(12px + var(--t));padding:7px 12px;text-align:right;font-variant-numeric:tabular-nums}
#kf-i b{display:block;font-weight:500;font-size:23px;line-height:1.2}
#kf-p{left:calc(50% - 56px);bottom:calc(134px + var(--b));width:52px}
#kf-s{left:calc(50% + 4px);bottom:calc(134px + var(--b));width:52px}
#kf-k{left:calc(12px + var(--l));right:calc(12px + var(--r));bottom:calc(94px + var(--b));padding:6px 12px;display:flex;gap:4px;align-items:center;font-size:13px;white-space:nowrap}
#kf-k i{flex:1;height:8px;border-radius:4px}
#kf-k span:first-child{margin-right:4px}#kf-k span:last-child{margin-left:4px}
#kf-h{left:calc(12px + var(--l));right:calc(12px + var(--r));bottom:calc(22px + var(--b));height:66px;overflow:hidden;cursor:pointer;touch-action:none}
#kf-h canvas{position:absolute;inset:0;width:100%;height:100%}
#kf-w{left:50%;top:50%;transform:translate(-50%,-50%);padding:14px 18px;text-align:center;min-width:210px}
#kf-w progress{display:block;width:100%;margin-top:10px}
#kf-o{position:absolute;left:0;top:0;pointer-events:none;opacity:0;transition:opacity .35s;will-change:transform}
#kf-o.an{opacity:1}
#kf-o span{position:absolute;bottom:26px;left:0;transform:translateX(-50%);display:flex;gap:6px;align-items:center;background:rgba(28,28,30,.86);border-radius:9px;padding:5px 10px;font-size:15px;white-space:nowrap}
#kf-o svg{width:15px;height:15px;flex:none;fill:none;stroke:currentColor;stroke-width:2.4;stroke-linecap:round;stroke-linejoin:round}
#kf-o i{position:absolute;left:-1px;bottom:0;width:2px;height:26px;background:#fff;box-shadow:0 0 0 1px rgba(28,28,30,.5)}
#kf-o.tief span{bottom:auto;top:26px}#kf-o.tief i{bottom:auto;top:0}
@media (prefers-reduced-motion:reduce){#kf-o,#kf button{transition:none}}
#kf[data-ohne] #kf-k{display:none}#kf[data-ohne] #kf-p,#kf[data-ohne] #kf-s{bottom:calc(100px + var(--b))}
#kf.laden .f{display:none!important}#kf:not(.laden) #kf-w{display:none}
#kq-map.kf-an .maplibregl-control-container,#kq-map.kf-an .maplibregl-marker,#kq-map.kf-an .maplibregl-popup,#kq-map.kf-an>:not(#kq-c):not(#kf):not(.kq-attr){display:none!important}
#kq-map.kf-an .kq-attr{z-index:7;bottom:0;right:0}
@media (max-height:460px) and (orientation:landscape){#kf-k{right:auto;width:46%;bottom:calc(22px + var(--b))}#kf:not([data-ohne]) #kf-h{left:calc(48% + 12px)}#kf-p,#kf-s,#kf[data-ohne] #kf-p,#kf[data-ohne] #kf-s{bottom:calc(98px + var(--b))}}
"""

FLUG_JS = r"""
// 639zzzzzzi: «Tour abspielen» - a flight along a tour on the 3D map, from behind and above
(function () {
  if (window.KF) return;
  const TX = /*KFTX*/{}, L = () => { try { return LANG || "de"; } catch (e) { return "de"; } }, T = k => (TX[L()] || {})[k] || k;
  const C = ["#2f7de1", "#19b5c4", "#3fbf4f", "#ffc21a", "#e0281e"], ROT = "#e0281e", TEMPO = [0.5, 1, 2, 4], RAD = Math.PI / 180, MU = 40075016.686;
  let EX = 1.3;
  const KF = window.KF = {an: false, st: null}, el = (t, c, x) => { const e = document.createElement(t); if (c) e.className = c; if (x != null) e.textContent = x; return e; };
  const zahl = (v, n) => { const s = v.toFixed(n); return L() === "en" ? s : s.replace(".", ","); }, klemm = (v, a, b) => Math.max(a, Math.min(b, v));
  const ICON = {x: "M6 6l12 12M18 6L6 18", voll: "M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5", aus: "M9 4v5H4M15 4v5h5M9 20v-5H4M15 20v-5h5", pause: "M9 6v12M15 6v12", los: "M8 5l11 7-11 7z", neu: "M4 12a8 8 0 1 0 3-6.2M4 4v5h5", o: "M12 21s7-6 7-11a7 7 0 0 0-14 0c0 5 7 11 7 11z", g: "M3 19l6-11 4 6 2-3 6 8z", p: "M3 7c4 0 5 9 9 9s5-9 9-9", s: "M3 10q3-3 6 0t6 0 6 0M3 16q3-3 6 0t6 0 6 0", h: "M4 11l8-6 8 6M6 10v9h12v-9M10 19v-5h4v5"};
  const svg = n => { const s = document.createElementNS("http://www.w3.org/2000/svg", "svg"), p = document.createElementNS("http://www.w3.org/2000/svg", "path"); s.setAttribute("viewBox", "0 0 24 24"); s.setAttribute("aria-hidden", "true"); p.setAttribute("d", ICON[n]); s.appendChild(p); return s; };
  const bild = (b, n, t) => { b.textContent = ""; b.appendChild(svg(n)); b.title = t; b.setAttribute("aria-label", t); b.dataset.n = n; };
  // ---- small arithmetic: a bell curve over an array (ends are held), the value between two steps ----
  const glocke = (A, sig) => { if (sig < 0.3) return A.slice(); const r = Math.ceil(sig * 2.6), G = []; let s = 0; for (let i = -r; i <= r; i++) { const g = Math.exp(-i * i / 2 / sig / sig); G.push(g); s += g; }
    const n = A.length, o = new Array(n); for (let i = 0; i < n; i++) { let v = 0; for (let k = -r; k <= r; k++) v += G[k + r] * A[klemm(i + k, 0, n - 1)]; o[i] = v / s; } return o; };
  const cr = (A, x) => { const n = A.length - 1, i = Math.min(n - 1, Math.floor(x)), t = x - i, a = A[Math.max(0, i - 1)], b = A[i], c = A[i + 1], d = A[Math.min(n, i + 2)];
    return b + 0.5 * t * (c - a + t * (2 * a - 5 * b + 4 * c - d + t * (3 * (b - c) + d - a))); };
  const lin = (A, x) => { const i = Math.min(A.length - 2, Math.floor(x)); return A[i] + (A[i + 1] - A[i]) * (x - i); };
  // ---- the way of the camera: everything is known before the start ----
  // P = [[lat, lon], …] in equal steps, m = length, sek = seconds of the flight, H(lat, lon) = height | null -> the steps of the flight
  KF.dauer = m => Math.round(klemm(60 + (m / 1000 - 4) * 3.5, 60, 180));
  KF.bahn = (P, m, sek, H) => {
    const n = P.length - 1, la0 = P[n >> 1][0], kx = MU / 360 * Math.cos(la0 * RAD), ky = MU / 360, lo0 = P[0][1], X = P.map(p => (p[1] - lo0) * kx), Y = P.map(p => (p[0] - la0) * ky);
    const lat = y => la0 + y / ky, lon = x => lo0 + x / kx; let letzte = 0; const Z = P.map(p => { const h = H(p[0], p[1]); if (h != null) letzte = h; return h; });
    let erste = Z.find(h => h != null); if (erste == null) erste = 0; let hh = erste; const Zg = Z.map(h => (hh = h == null ? hh : h));
    const R = klemm(m / sek * 9, 950, 5200), ds = m / n, bx = glocke(X, R * 0.2 / ds), by = glocke(Y, R * 0.2 / ds), wx = glocke(X, R * 0.42 / ds), wy = glocke(Y, R * 0.42 / ds), bz = glocke(Zg, R * 0.3 / ds);
    const K = Math.round(sek * 4), dt = sek / K, tx = [], ty = [], hx = [], hy = [], tz = [], w = Math.max(1, R * 0.35 / ds);
    for (let i = 0; i <= K; i++) { const s = i / K * n, a = klemm(s - w, 0, n), b = klemm(s + w, 0, n); tx.push(lin(bx, s)); ty.push(lin(by, s)); tz.push(lin(bz, s) * EX); hx.push(lin(wx, b) - lin(wx, a)); hy.push(lin(wy, b) - lin(wy, a)); }
    // the direction: as vectors (a hairpin gives a short one and so hardly counts), then as an angle without jumps, turned gently
    const sx = glocke(hx, 1.6 / dt), sy = glocke(hy, 1.6 / dt); let W = []; for (let i = 0; i <= K; i++) { let a = Math.atan2(sx[i], sy[i]); if (i) { while (a - W[i - 1] > Math.PI) a -= 2 * Math.PI; while (a - W[i - 1] < -Math.PI) a += 2 * Math.PI; } W.push(a); }
    W = glocke(W, 1.8 / dt);
    // how steep the camera looks down: 27 degrees above the horizon, more where a mountain would be in the way
    const E = W.map((a, i) => { for (let e = 27; e < 74; e += 4) { const c = Math.cos(e * RAD) * R, u = Math.sin(e * RAD) * R; let frei = true;
        for (let k = 2; k <= 10 && frei; k++) { const f = k / 10, x = tx[i] - Math.sin(a) * c * f, y = ty[i] - Math.cos(a) * c * f, g = H(lat(y), lon(x)); if (g != null && g * EX + (k === 10 ? 130 : 25 + 60 * f) > tz[i] + u * f) frei = false; }
        if (frei) return e; } return 74; });
    const br = Math.round(1.6 / dt), Em = E.map((e, i) => { let v = e; for (let k = -br; k <= br; k++) v = Math.max(v, E[klemm(i + k, 0, K)]); return v; }), Es = glocke(Em, 0.8 / dt);
    const B = {n: K, R, lat: [], lon: [], alt: [], cla: [], clo: [], cal: [], W, E: Es, Z: Zg};
    for (let i = 0; i <= K; i++) { const c = Math.cos(Es[i] * RAD) * R; B.lat.push(lat(ty[i])); B.lon.push(lon(tx[i])); B.alt.push(tz[i]);
      B.cla.push(lat(ty[i] - Math.cos(W[i]) * c)); B.clo.push(lon(tx[i] - Math.sin(W[i]) * c)); B.cal.push(tz[i] + Math.sin(Es[i] * RAD) * R); }
    return B; };
  KF.kamera = (m, B, u) => { const x = klemm(u, 0, 1) * B.n, f = k => cr(B[k], x), o = m.calculateCameraOptionsFromTo([f("clo"), f("cla")], f("cal"), [f("lon"), f("lat")], f("alt")); o.pitch = Math.min(o.pitch, 79); return o; };
  // ---- names along the way: which one is shown when ----
  // O = [[name, kind, lat, lon, height, weight], …], sek = seconds of the flight, form = width / height of the picture, dau = seconds one name stays
  // -> [{u0, u1, o}] one after the other: only when it is in the picture, not behind a mountain, the weightier ones first
  KF.plan = (O, B, sek, H, form, dau) => { const ky = MU / 360, kx = ky * Math.cos(B.lat[0] * RAD), tv = Math.tan(18.43 * RAD), n = B.n, st = sek / n, out = [], frei = new Array(n + 1).fill(true);
    const sicht = (o, i) => { const e = B.E[i] * RAD, w = B.W[i], dx = (o[3] - B.clo[i]) * kx, dy = (o[2] - B.cla[i]) * ky, dz = o[6] - B.cal[i], h = dx * Math.sin(w) + dy * Math.cos(w), q = dx * Math.cos(w) - dy * Math.sin(w), t = h * Math.cos(e) - dz * Math.sin(e);
      if (t < B.R * 0.45 || t > B.R * 3.2) return false; const X = q / t / tv / form, Y = (h * Math.sin(e) + dz * Math.cos(e)) / t / tv; if (Math.abs(X) > 0.86 || Y < -0.36 || Y > 0.66) return false;
      for (let k = 1; k < 12; k++) { const f = k / 12, g = H(B.cla[i] + (o[2] - B.cla[i]) * f, B.clo[i] + (o[3] - B.clo[i]) * f); if (g != null && g * EX > B.cal[i] + dz * f + 4) return false; } return true; };
    O.slice().sort((a, b) => b[5] - a[5]).forEach(o0 => { const h0 = H(o0[2], o0[3]), h = h0 == null ? o0[4] : h0; if (h == null) return; const o = o0.concat([]); o[6] = h * EX + 8; const da = []; for (let i = 0; i <= n; i++) da.push(frei[i] && sicht(o, i));
      let best = -1, lang = 0; for (const d of [dau, dau * 0.75, dau * 0.55]) { let lz = 0; lang = Math.max(1, Math.round(d / st)); for (let i = n; i >= 0; i--) { lz = da[i] ? lz + 1 : 0; if (lz >= lang) { best = i; break; } } if (best >= 0) break; }   // the last stretch in the picture = the closest
      if (best < 0) return; const e = best + lang; out.push({u0: best / n, u1: Math.min(n, e) / n, o}); const luft = Math.ceil(0.7 / st); for (let i = Math.max(0, best - luft); i <= Math.min(n, e + luft); i++) frei[i] = false; });
    return out.sort((a, b) => a.u0 - b.u0); };
  function plane(S) { const c = S.map.getCanvas(); S.plan = S.O && S.O.length ? KF.plan(S.O, S.B, S.sek, S.H, c.clientWidth / Math.max(1, c.clientHeight), 3.4 * Math.max(1, TEMPO[S.ti])) : []; ort(S); }
  function ort(S) { const p = (S.plan || []).find(q => S.u >= q.u0 && S.u < q.u1), e = S.ort; if (p && p !== S.jetzt) { const o = p.o, h = o[4] || ("gph".includes(o[1]) ? Math.round(o[6] / EX) : 0), sp = el("span"); sp.append(svg(o[1]), o[0] + (h && o[1] !== "o" && o[1] !== "s" ? " " + h + " m" : "")); e.replaceChildren(sp, el("i")); e.dataset.art = o[1]; }
    if (p) { const q = S.map.project([p.o[3], p.o[2]]), W = S.map.getCanvas().clientWidth; e.style.transform = "translate(" + q.x.toFixed(1) + "px," + q.y.toFixed(1) + "px)"; if (p !== S.jetzt) { const b = e.firstChild.offsetWidth / 2 + 8; e.firstChild.style.left = "0"; S.halb = b; } const x = klemm(q.x, S.halb, Math.max(S.halb, W - S.halb)) - q.x; e.firstChild.style.left = x.toFixed(1) + "px";
      const n = S.P.length - 1, k = Math.min(n, Math.round(S.u * n)), d = S.map.project([S.P[k][1], S.P[k][0]]); e.classList.toggle("tief", Math.abs(d.x - q.x - x) < S.halb + 8 && d.y < q.y && d.y > q.y - 76); }   // never over the dot: then the name hangs below its place
    S.jetzt = p || null; e.classList.toggle("an", !!p); }
  KF.zu = u => { const S = KF.st; if (!S || !S.B) return; if (S.laeuft) lauf(S, false); S.u = klemm(u, 0, 1); stelle(S); };
  KF.klasse = (v, sk) => klemm(Math.floor((v - sk[0]) / (sk[1] - sk[0]) * 5), 0, 4);
  // ---- line and dot: an own layer of the map, so a moving dot does not repaint the terrain ----
  const VS = `#version 300 es
precision highp float; uniform mat4 u_m; uniform vec2 u_v; uniform float u_s,u_r,u_rand,u_px; uniform vec2 u_ab; in vec2 q; in vec4 a; in vec4 b; in vec3 c; out vec2 p; out float l; out float w; out vec3 f;
void main(){ vec4 A=u_m*vec4(a.xyz,1.), B=u_m*vec4(b.xyz,1.); float e=u_r*.03; if(A.w<e&&B.w<e){gl_Position=vec4(2.,2.,2.,1.);return;}
 if(A.w<e)A=mix(A,B,(e-A.w)/(B.w-A.w)); if(B.w<e)B=mix(B,A,(e-B.w)/(A.w-B.w));
 vec2 sa=A.xy/A.w*u_v, sb=B.xy/B.w*u_v, d=sb-sa; float n=length(d); d=n>1e-4?d/n:vec2(1.,0.); vec4 P=mix(A,B,q.x);
 w=(a.w<=u_s?3.6:2.1)*clamp(u_r/P.w,.45,1.7)*u_px+u_rand*u_px; float o=w+u_px; vec2 off=d*(q.x*2.-1.)*o+vec2(-d.y,d.x)*q.y*o;
 p=vec2(q.x*n+(q.x*2.-1.)*o,q.y*o); l=n; f=c; P.xy+=off/u_v*P.w; P.z=(u_ab.x+u_ab.y/(P.w*.95))*P.w; gl_Position=P; }`;
  const FS = `#version 300 es
precision highp float; uniform float u_px; uniform vec4 u_c; in vec2 p; in float l; in float w; in vec3 f; out vec4 o;
void main(){ float d=length(vec2(p.x-clamp(p.x,0.,l),p.y)); float a=clamp((w-d)/u_px+.5,0.,1.); if(a<=.01)discard; vec3 c=mix(f,u_c.rgb,u_c.a); o=vec4(c*a,a); }`;
  const VP = `#version 300 es
precision highp float; uniform mat4 u_m; uniform vec2 u_v; uniform vec3 u_p; uniform float u_g; in vec2 q; out vec2 p; void main(){ vec4 P=u_m*vec4(u_p,1.); p=vec2(q.x*2.-1.,q.y)*u_g; P.xy+=p/u_v*P.w; gl_Position=P.w>0.?P:vec4(2.,2.,2.,1.); }`;
  const FP = `#version 300 es
precision highp float; uniform float u_px; uniform vec3 u_c; in vec2 p; out vec4 o; void main(){ float d=length(p)/u_px; float a=clamp(11.5-d,0.,1.), s=clamp(14.-d,0.,1.)*.28; vec3 c=mix(u_c,vec3(1.),clamp(d-7.5,0.,1.)); o=vec4(c*a,a+s*(1.-a)); }`;
  const rgb = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16) / 255);
  const merk = (la, lo, h) => { const k = 1 / (MU * Math.cos(la * RAD)); return [(lo + 180) / 360, (1 - Math.asinh(Math.tan(la * RAD)) / Math.PI) / 2, h * k]; };
  function ebene(S) {
    const bau = (g, v, f) => { const p = g.createProgram(); [[g.VERTEX_SHADER, v], [g.FRAGMENT_SHADER, f]].forEach(([t, s]) => { const x = g.createShader(t); g.shaderSource(x, s); g.compileShader(x); if (!g.getShaderParameter(x, g.COMPILE_STATUS)) throw new Error(g.getShaderInfoLog(x)); g.attachShader(p, x); }); g.linkProgram(p); return p; };
    const n = S.P.length - 1, o = merk(S.P[n >> 1][0], S.P[n >> 1][1], 0), G = {}; S.o = o;
    return {id: "kf-linie", type: "custom", renderingMode: "3d",
      onAdd(m, g) { const D = []; const pt = i => { const q = merk(S.P[i][0], S.P[i][1], S.B.Z[i] * EX + 5); return [q[0] - o[0], q[1] - o[1], q[2], i / n]; };
        for (let i = 0; i < n; i++) { const c = rgb(S.v ? C[KF.klasse((S.v[i] + S.v[i + 1]) / 2, S.sk)] : ROT); D.push(...pt(i), ...pt(i + 1), ...c); }
        G.l = bau(g, VS, FS); G.p = bau(g, VP, FP); G.q = g.createBuffer(); g.bindBuffer(g.ARRAY_BUFFER, G.q); g.bufferData(g.ARRAY_BUFFER, new Float32Array([0, -1, 1, -1, 0, 1, 1, 1]), g.STATIC_DRAW);
        G.d = g.createBuffer(); g.bindBuffer(g.ARRAY_BUFFER, G.d); g.bufferData(g.ARRAY_BUFFER, new Float32Array(D), g.STATIC_DRAW); G.va = g.createVertexArray(); G.vp = g.createVertexArray();
        g.bindVertexArray(G.va); const at = (p, nm, buf, sz, st, of, div) => { const i = g.getAttribLocation(p, nm); g.bindBuffer(g.ARRAY_BUFFER, buf); g.enableVertexAttribArray(i); g.vertexAttribPointer(i, sz, g.FLOAT, false, st, of); g.vertexAttribDivisor(i, div); };
        at(G.l, "q", G.q, 2, 0, 0, 0); at(G.l, "a", G.d, 4, 44, 0, 1); at(G.l, "b", G.d, 4, 44, 16, 1); at(G.l, "c", G.d, 3, 44, 32, 1);
        g.bindVertexArray(G.vp); g.bindBuffer(g.ARRAY_BUFFER, G.q); const i = g.getAttribLocation(G.p, "q"); g.enableVertexAttribArray(i); g.vertexAttribPointer(i, 2, g.FLOAT, false, 0, 0); g.bindVertexArray(null); },
      render(g, a) { const M = Array.from(a.defaultProjectionData.mainMatrix), N = M.slice(); for (let i = 0; i < 4; i++) N[12 + i] = M[i] * o[0] + M[4 + i] * o[1] + M[12 + i];     // moved to the tour: exact also close by
        const cv = g.canvas, px = cv.width / Math.max(1, cv.clientWidth), U = (p, k) => g.getUniformLocation(p, k), x = S.u * n, i = Math.min(n - 1, Math.floor(x)), t = x - i, w = MU * Math.cos(S.P[i][0] * RAD);
        const z = (S.B.Z[i] + (S.B.Z[i + 1] - S.B.Z[i]) * t) * EX + 6, q = merk(S.P[i][0] + (S.P[i + 1][0] - S.P[i][0]) * t, S.P[i][1] + (S.P[i + 1][1] - S.P[i][1]) * t, z), v = [q[0] - o[0], q[1] - o[1], q[2]];
        const rw = N[3] * v[0] + N[7] * v[1] + N[11] * v[2] + N[15];
        g.useProgram(G.l); g.uniformMatrix4fv(U(G.l, "u_m"), false, new Float32Array(N)); g.uniform2f(U(G.l, "u_v"), cv.width / 2, cv.height / 2); g.uniform1f(U(G.l, "u_s"), S.u); g.uniform1f(U(G.l, "u_r"), Math.max(1e-6, rw)); g.uniform1f(U(G.l, "u_px"), px);
        // depth = a + b / distance: the line counts as 5 % nearer than it is, so the coarser surface of the terrain does not swallow it - a mountain in front still hides it
        const da = N[2] / N[3]; g.uniform2f(U(G.l, "u_ab"), da, N[14] - da * N[15]); g.enable(g.DEPTH_TEST); g.depthMask(false); g.enable(g.BLEND); g.blendFunc(g.ONE, g.ONE_MINUS_SRC_ALPHA); g.disable(g.CULL_FACE); g.bindVertexArray(G.va);
        g.uniform1f(U(G.l, "u_rand"), 1.7); g.uniform4f(U(G.l, "u_c"), 1, 1, 1, 1); g.drawArraysInstanced(g.TRIANGLE_STRIP, 0, 4, n);
        g.uniform1f(U(G.l, "u_rand"), 0); g.uniform4f(U(G.l, "u_c"), 0, 0, 0, 0); g.drawArraysInstanced(g.TRIANGLE_STRIP, 0, 4, n);
        g.disable(g.DEPTH_TEST); g.useProgram(G.p); g.uniformMatrix4fv(U(G.p, "u_m"), false, new Float32Array(N)); g.uniform2f(U(G.p, "u_v"), cv.width / 2, cv.height / 2); g.uniform3f(U(G.p, "u_p"), v[0], v[1], v[2]); g.uniform1f(U(G.p, "u_g"), 15 * px); g.uniform1f(U(G.p, "u_px"), px);
        g.uniform3f(U(G.p, "u_c"), ...rgb(S.v ? C[KF.klasse(lin(S.v, x), S.sk)] : ROT)); g.bindVertexArray(G.vp); g.drawArrays(g.TRIANGLE_STRIP, 0, 4); g.bindVertexArray(null); g.enable(g.DEPTH_TEST); g.depthMask(true); },
      onRemove(m, g) { [G.q, G.d].forEach(b => g.deleteBuffer(b)); [G.va, G.vp].forEach(b => g.deleteVertexArray(b)); [G.l, G.p].forEach(b => g.deleteProgram(b)); }}; }
  // ---- the height profile in the same colours ----
  function profil(S) { const cv = S.cv, r = cv.getBoundingClientRect(), d = Math.min(3, window.devicePixelRatio || 1); if (r.width < 10) return; const w = cv.width = Math.round(r.width * d), h = cv.height = Math.round(r.height * d), g = cv.getContext("2d");
    const Z = S.B.Z, n = Z.length - 1; let lo = Infinity, hi = -Infinity; Z.forEach(z => { lo = Math.min(lo, z); hi = Math.max(hi, z); }); if (hi - lo < 40) hi = lo + 40; const X = i => (10 + i / n * (w / d - 20)) * d, Y = z => h - (8 + (z - lo) / (hi - lo) * (h / d - 24)) * d; S.X = X; S.Y = Y;
    const male = (al, bis) => { g.globalAlpha = al; for (let i = 0; i < n * bis;) { let j = i; const k = S.v ? KF.klasse(S.v[i], S.sk) : 4; while (j < n * bis && (S.v ? KF.klasse(S.v[Math.min(j, n)], S.sk) : 4) === k) j++; j = Math.min(n, Math.max(j, i + 1)); g.fillStyle = C[k]; g.beginPath(); g.moveTo(X(i), h); for (let q = i; q <= j; q++) g.lineTo(X(q), Y(Z[q])); g.lineTo(X(j) + 0.5, h); g.fill(); i = j; } };
    g.clearRect(0, 0, w, h); male(0.42, 1); const merke = () => { const c = document.createElement("canvas"); c.width = w; c.height = h; c.getContext("2d").drawImage(cv, 0, 0); return c; };
    S.grund = merke(); g.globalAlpha = 1; g.clearRect(0, 0, w, h); male(1, 1); S.voll = merke(); punkt(S); }
  function punkt(S) { if (!S.grund) return; const g = S.cv.getContext("2d"), n = S.B.Z.length - 1, x = S.u * n, d = Math.min(3, window.devicePixelRatio || 1), px = S.X(x), py = S.Y(lin(S.B.Z, x)); g.globalAlpha = 1; g.clearRect(0, 0, S.cv.width, S.cv.height); g.drawImage(S.grund, 0, 0);
    const b = Math.max(1, Math.round(px)); g.drawImage(S.voll, 0, 0, b, S.cv.height, 0, 0, b, S.cv.height); g.fillStyle = "#fff"; g.beginPath(); g.arc(px, py, 7 * d, 0, 7); g.fill(); g.fillStyle = S.v ? C[KF.klasse(lin(S.v, x), S.sk)] : ROT; g.beginPath(); g.arc(px, py, 4.8 * d, 0, 7); g.fill(); }
  function werte(S) { const n = S.P.length - 1, x = S.u * n, a = S.box.querySelector("#kf-i"); if (S.v) a.children[0].textContent = zahl(lin(S.v, x), lin(S.v, x) < 20 ? 1 : 0) + " km/h";
    a.children[1].textContent = Math.round(lin(S.B.Z, x)) + " m"; a.children[2].textContent = zahl(S.u * S.m / 1000, 1) + " " + T("of") + " " + zahl(S.m / 1000, 1) + " km"; }
  // ---- buttons ----
  function zeigen(S) { S.box.classList.remove("leer"); clearTimeout(S.tm); if (S.laeuft) S.tm = setTimeout(() => { if (S.laeuft) S.box.classList.add("leer"); }, 3000); }
  function lauf(S, v) { S.laeuft = v; S.t = 0; bild(S.box.querySelector("#kf-p"), v ? "pause" : (S.u >= 1 ? "neu" : "los"), T(v ? "Pause" : "Play")); zeigen(S); wach(S, v); if (v && !S.raf) S.raf = requestAnimationFrame(t => schritt(S, t)); }
  function wach(S, v) { try { if (v && !S.wl && navigator.wakeLock) navigator.wakeLock.request("screen").then(w => { if (KF.st !== S || !S.laeuft) { w.release(); return; } S.wl = w; w.addEventListener("release", () => { S.wl = null; }); }).catch(() => {}); if (!v && S.wl) { S.wl.release(); S.wl = null; } } catch (e) {} }
  function stelle(S) { S.map.jumpTo(KF.kamera(S.map, S.B, S.u)); if (S.map.triggerRepaint) S.map.triggerRepaint(); werte(S); punkt(S); ort(S); }
  function schritt(S, t) { S.raf = 0; if (KF.st !== S || !S.laeuft) return; const d = S.t ? t - S.t : 16; S.t = t;
    // a slow device: draw with fewer pixels instead of jerking (the average of 40 frames)
    S.ms = S.ms ? S.ms * 0.96 + d * 0.04 : d; S.nb = (S.nb || 0) + 1; if (S.nb > 60 && S.ms > 36 && S.pr > 1) { S.pr = Math.max(1, S.pr - 0.5); S.nb = 0; S.ms = 0; try { S.map.setPixelRatio(S.pr); } catch (e) {} }
    S.u = Math.min(1, S.u + Math.min(d, 120) / 1000 / S.sek * TEMPO[S.ti]); stelle(S); if (S.u >= 1) { lauf(S, false); return; } S.raf = requestAnimationFrame(q => schritt(S, q)); }
  // ---- start ----
  KF.knopf = (t, row) => { const b = el("button", "", "▶ " + T("Play the tour")); b.type = "button"; b.id = "kf-los"; b.onclick = () => KF.start(t); row.prepend(b); };
  const BEDIEN = ["dragPan", "scrollZoom", "boxZoom", "dragRotate", "keyboard", "doubleClickZoom", "touchZoomRotate", "touchPitch"];
  // the terrain of the map that is there: Switzerland (639zzzzzz) or the Bergtal (639zzzzzt)
  const berg = () => !!(window.BK && BK.mode === "berg" && BK.on), hoehen = () => !!(window.KQ && KQ.hoeheFeld && (berg() ? KQ.hoeheDa() : window.K3 && !K3.host && K3.src && K3.src()));
  const boden = (m, v) => { if (!berg()) return K3.gelaende(v); m.setTerrain(v ? {source: "dem", exaggeration: 1.2} : null); return !!m.getTerrain(); };
  KF.start = t => { const map = window.KQMAP, host = document.getElementById("kq-map"); if (KF.an || !map || !host) return Promise.resolve(false); KF.an = true;
    const S = KF.st = {map, host, u: 0, ti: 1, laeuft: false}, box = S.box = el("div", "laden"); box.id = "kf";
    const kn = (id, i, t_, fn) => { const b = el("button"); b.type = "button"; b.id = id; if (ICON[i]) bild(b, i, t_); else { b.textContent = i; b.title = t_; b.setAttribute("aria-label", t_); } b.onclick = e => { e.stopPropagation(); fn(b); if (KF.st === S && !box.classList.contains("laden")) zeigen(S); }; box.appendChild(b); return b; };
    const w = el("div", "k", T("Loading the route …")), pr = el("progress"); w.id = "kf-w"; pr.max = 1; pr.value = 0; w.appendChild(pr); box.appendChild(w); S.w = w; S.prog = pr;
    const FT = k => window.kqFullT ? kqFullT(k) : k; kn("kf-x", "x", T("Close"), () => KF.ende());
    const fb = kn("kf-f", "voll", FT("Full screen"), () => { const b = document.getElementById("kq-full"); if (b) b.click(); });
    S.ort = el("div", "f"); S.ort.id = "kf-o"; box.appendChild(S.ort); const inf = el("div", "k f"); inf.id = "kf-i"; inf.append(el("b"), el("div"), el("div")); box.appendChild(inf);
    kn("kf-p", "los", T("Play"), () => { if (S.u >= 1) S.u = 0; lauf(S, !S.laeuft); }).classList.add("f");
    kn("kf-s", "1×", T("Flight speed"), b => { S.ti = (S.ti + 1) % 4; b.textContent = TEMPO[S.ti] === 0.5 ? "½×" : TEMPO[S.ti] + "×"; plane(S); }).classList.add("f");
    const sk = el("div", "k f"); sk.id = "kf-k"; box.appendChild(sk); const pf = el("div", "k f"); pf.id = "kf-h"; pf.setAttribute("role", "slider"); pf.tabIndex = 0; pf.setAttribute("aria-label", T("Height profile: tap to jump")); S.cv = el("canvas"); pf.appendChild(S.cv); box.appendChild(pf);
    const spul = e => { const r = pf.getBoundingClientRect(); S.u = klemm((e.clientX - r.left - 10) / (r.width - 20), 0, 1); if (S.u < 1 && !S.laeuft) bild(box.querySelector("#kf-p"), "los", T("Play")); stelle(S); };
    pf.onpointerdown = e => { e.stopPropagation(); S.zieh = S.laeuft; S.laeuft = false; try { pf.setPointerCapture(e.pointerId); } catch (x) {} pf.onpointermove = spul; spul(e); };
    pf.onpointerup = pf.onpointercancel = e => { if (!pf.onpointermove) return; pf.onpointermove = null; lauf(S, !!S.zieh && S.u < 1); };
    pf.onclick = e => e.stopPropagation(); box.onclick = () => { if (!box.classList.contains("laden")) zeigen(S); };
    S.key = e => { if (e.key === "Escape" && !document.fullscreenElement && !host.classList.contains("kq-fsp")) KF.ende(); else if (e.key === " " && !/^(BUTTON|INPUT)$/.test((e.target || {}).tagName)) { e.preventDefault(); if (S.B) { if (S.u >= 1) S.u = 0; lauf(S, !S.laeuft); } }
      else if (S.B && (e.key === "ArrowRight" || e.key === "ArrowLeft")) { e.preventDefault(); S.u = klemm(S.u + (e.key === "ArrowRight" ? 0.02 : -0.02), 0, 1); stelle(S); } };
    document.addEventListener("keydown", S.key); S.gross = () => { const v = host.classList.contains("kq-fs"); bild(fb, v ? "aus" : "voll", FT(v ? "Exit full screen" : "Full screen")); if (S.B) { profil(S); if (S.H) plane(S); if (!S.laeuft) stelle(S); } }; map.on("resize", S.gross); S.gross();
    // what comes back afterwards
    S.alt = {c: map.getCenter(), z: map.getZoom(), b: map.getBearing(), p: map.getPitch(), mp: map.getMaxPitch(), pr: map.getPixelRatio(), d3: !!map.getTerrain(), fs: host.classList.contains("kq-fs"), bed: BEDIEN.filter(k => map[k] && map[k].isEnabled()), li: map.getStyle().layers.filter(l => /^(kt-[cl]$|wc-)/.test(l.id) && map.getLayoutProperty(l.id, "visibility") !== "none").map(l => l.id), kl: map.getCenterClampedToGround()};
    map.stop(); S.alt.bed.forEach(k => map[k].disable()); S.alt.li.forEach(k => map.setLayoutProperty(k, "visibility", "none")); host.classList.add("kf-an"); host.appendChild(box); if (window.KT) { S.alt.busy = KT.busy; KT.busy = true; }
    const da = () => KF.st === S, warte = ms => new Promise(r => setTimeout(r, ms)), nein = x => { if (!da()) return false; S.w.textContent = "⚠ " + x; return false; };
    host.scrollIntoView({block: "center"});
    return fetch("/api/touren?id=" + t.id + "&flug=1&lang=" + L(), {cache: "no-store"}).then(r => r.json()).then(async j => { const F = j.flug; if (!da()) return false; if (!j.ok || !F || !F.p.length) return nein(j.error || T("No 3D heights for this area."));
      S.P = F.p; S.m = F.m; S.v = F.v; S.sk = F.sk; S.O = F.o || []; S.sek = KF.dauer(S.m); if (!S.v) { box.dataset.ohne = "1"; inf.firstChild.remove(); inf.prepend(el("b")); inf.firstChild.hidden = true; inf.children[1].style.cssText = "font-size:20px;font-weight:500"; }
      else { sk.append(el("span", "", T("slow") + " " + S.sk[0]), ...C.map(c => { const i = el("i"); i.style.background = c; return i; }), el("span", "", S.sk[1] + " km/h " + T("fast"))); }
      EX = berg() ? 1.2 : 1.3; if (!hoehen()) return nein(T("No 3D heights for this area."));
      // the heights: the way and a wide band around it (there the camera flies)
      const R = klemm(S.m / S.sek * 9, 950, 5200), Q = [], ky = 360 / MU; S.P.forEach((p, i) => { if (i % 6 && i < S.P.length - 1) return; const kx = ky / Math.cos(p[0] * RAD); for (let a = -1; a <= 1; a += 0.5) for (let b = -1; b <= 1; b += 0.5) Q.push([p[0] + a * R * ky, p[1] + b * R * kx]); });
      const H = await KQ.hoeheFeld(Q, 40); if (!da()) return false; const ohne = S.P.filter(p => H(p[0], p[1]) == null || !KQ.hoeheDrin(p[0], p[1])).length; if (ohne > S.P.length * 0.05) return nein(T("No 3D heights for this area."));
      S.H = H; S.B = KF.bahn(S.P, S.m, S.sek, H); pr.value = 0.15;
      // the tiles of the whole way come through the browser before the start (at most 500), then the terrain and the first view
      map.setMaxPitch(80); map.setCenterClampedToGround(false); S.pr = Math.min(2, S.alt.pr); if (S.pr !== S.alt.pr) map.setPixelRatio(S.pr);
      // a missing relief tile (edge of the data) comes as 0 m: an empty answer would leave the terrain beside it unfinished (as in 639zzzzzzh; it stays so until the next style)
      const rq = map.getSource("relief"); if (!berg() && rq && rq.setTiles && !/f=1/.test(rq.tiles[0])) rq.setTiles(rq.tiles.map(u => u + "?f=1"));
      await vorladen(S, da); if (!da()) return false;
      for (let i = 0; i < 40 && !boden(map, true); i++) { await warte(150); if (!da()) return false; }
      S.lin = ebene(S); map.addLayer(S.lin); S.neu = () => { if (KF.st === S && !map.getLayer("kf-linie") && map.isStyleLoaded()) { map.addLayer(ebene(S)); boden(map, true); } }; map.on("styledata", S.neu); stelle(S);
      for (let i = 0; i < 40 && !(map.areTilesLoaded() && map.isStyleLoaded()); i++) { await warte(150); if (!da()) return false; }
      box.classList.remove("laden"); profil(S); plane(S); stelle(S); lauf(S, !(window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches)); return true; })
      .catch(e => { if (window.console) console.warn("Flug", e); return nein(T("No connection to MoveEye.")); }); };
  // the map tiles of the flight, once through the browser: later MapLibre finds them in its cache
  KF.vorrat = S => { const st = S.map.getStyle(), O = new Set(), n = 24, z0 = KF.kamera(S.map, S.B, 0).zoom; Object.keys(st.sources).forEach(k => { const q = st.sources[k]; if (!q.tiles || !/^(vector|raster|raster-dem)$/.test(q.type) || /weit|rand/.test(k)) return;
      const r = q.type === "vector" ? 0 : 1, zs = [klemm(Math.floor(z0) + r, q.minzoom || 0, q.maxzoom || 22), klemm(Math.floor(z0) - 1 + r, q.minzoom || 0, q.maxzoom || 22)]; new Set(zs).forEach(z => { for (let i = 0; i <= n; i++) { const u = i / n * S.B.n, la = cr(S.B.lat, u), lo = cr(S.B.lon, u), N = 1 << z, x = (lo + 180) / 360 * N, y = (1 - Math.asinh(Math.tan(la * RAD)) / Math.PI) / 2 * N, a = S.B.W[Math.round(u)];
          for (let f = -0.5; f <= 2; f += 0.5) for (let g = -1; g <= 1; g++) { const dx = (Math.sin(a) * f + Math.cos(a) * g * 0.8) * S.B.R / (MU * Math.cos(la * RAD)) * N, dy = -(Math.cos(a) * f - Math.sin(a) * g * 0.8) * S.B.R / (MU * Math.cos(la * RAD)) * N; O.add(q.tiles[0].replace("{z}", z).replace("{x}", Math.floor(x + dx)).replace("{y}", Math.floor(y + dy))); } } }); }); return [...O].slice(0, 500); };
  async function vorladen(S, da) { const U = KF.vorrat(S); let i = 0, f = 0; const eins = async () => { while (i < U.length && da()) { const u = U[i++]; if (/^https?:/.test(u)) { try { const r = await fetch(u); await r.arrayBuffer(); } catch (e) {} } S.prog.value = 0.15 + 0.85 * ++f / U.length; } }; await Promise.all([1, 2, 3, 4, 5, 6].map(eins)); }
  // ---- the end: everything as before ----
  KF.ende = () => { const S = KF.st; if (!S) return; const m = S.map, A = S.alt; KF.st = null; KF.an = false; S.laeuft = false; cancelAnimationFrame(S.raf); clearTimeout(S.tm); wach(S, false); document.removeEventListener("keydown", S.key); m.off("resize", S.gross); if (S.neu) m.off("styledata", S.neu);
    if (m.getLayer("kf-linie")) m.removeLayer("kf-linie"); S.box.remove(); S.host.classList.remove("kf-an"); if (S.host.classList.contains("kq-fs") !== A.fs) { const b = document.getElementById("kq-full"); if (b) b.click(); }
    if (S.pr && S.pr !== A.pr) m.setPixelRatio(A.pr); m.setCenterClampedToGround(A.kl); if (!A.d3) boden(m, false); m.jumpTo({center: A.c, zoom: A.z, bearing: A.b, pitch: A.p}); m.setMaxPitch(A.mp);
    A.bed.forEach(k => m[k].enable()); A.li.forEach(k => { if (m.getLayer(k)) m.setLayoutProperty(k, "visibility", "visible"); }); if (window.KT) KT.busy = A.busy; };
})();
"""


_HELP_FLUG = {
    "de": ("▶ Tour abspielen", "(Mehr → 🗺 Karte → Touren, eine Tour antippen): Die Kamera fliegt auf der 3D-Karte schräg von hinten der Tour nach, je nach Länge 1 bis 3 Minuten. Die Farben der Linie zeigen das Tempo, blau = langsam, rot = schnell; oben rechts stehen Tempo, Höhe und Kilometer, unten das Höhenprofil: antippen oder ziehen zum Spulen. Die Knöpfe verschwinden nach 3 Sekunden, Antippen holt sie zurück: Pause, Tempo des Flugs (½× bis 4×), Vollbild, × schliesst. Orte, Gipfel, Seen und Hütten erscheinen beim Vorbeifliegen; Schutzgebiete sind so lange ausgeblendet. Das Tempo gibt es nur, wenn die GPX- oder KML-Datei Uhrzeiten enthält; früher importierte Touren dafür neu importieren, sonst ist die Linie rot. Pausen werden übersprungen. Braucht 3D-Höhendaten der Gegend."),
    "en": ("▶ Play the tour", "(More → 🗺 Map → Tours, tap a tour): the camera follows the tour on the 3D map from behind and above, 1 to 3 minutes depending on its length. The colours of the line show the speed, blue = slow, red = fast; speed, height and kilometres are at the top right, the height profile at the bottom: tap or drag to jump. The buttons disappear after 3 seconds, a tap brings them back: pause, flight speed (½× to 4×), full screen, × closes. Places, peaks, lakes and huts appear while flying past; protected areas are hidden during the flight. The speed is only there if the GPX or KML file has times; import older tours again for it, otherwise the line is red. Rests are skipped. Needs 3D heights of the area."),
    "fr": ("▶ Lire la randonnée", "(Plus → 🗺 Carte → Randonnées, toucher une randonnée) : la caméra suit le parcours sur la carte 3D, de derrière et d’en haut, 1 à 3 minutes selon la longueur. Les couleurs de la ligne montrent la vitesse, bleu = lent, rouge = rapide ; en haut à droite vitesse, altitude et kilomètres, en bas le profil d’altitude : toucher ou glisser pour avancer. Les boutons disparaissent après 3 secondes, un toucher les ramène : pause, vitesse du vol (½× à 4×), plein écran, × ferme. Lieux, sommets, lacs et cabanes apparaissent au passage ; les zones protégées sont masquées pendant le vol. La vitesse n’existe que si le fichier GPX ou KML contient des heures ; réimporter les anciennes randonnées, sinon la ligne est rouge. Les pauses sont sautées. Nécessite les altitudes 3D de la région."),
    "it": ("▶ Riproduci l’escursione", "(Altro → 🗺 Mappa → Escursioni, toccare un’escursione): la telecamera segue il percorso sulla mappa 3D, da dietro e dall’alto, da 1 a 3 minuti secondo la lunghezza. I colori della linea mostrano la velocità, blu = lento, rosso = veloce; in alto a destra velocità, quota e chilometri, in basso il profilo altimetrico: toccare o trascinare per spostarsi. I pulsanti spariscono dopo 3 secondi, un tocco li riporta: pausa, velocità del volo (da ½× a 4×), schermo intero, × chiude. Località, cime, laghi e capanne appaiono al passaggio; le zone protette sono nascoste durante il volo. La velocità c’è solo se il file GPX o KML contiene gli orari; reimportare le escursioni più vecchie, altrimenti la linea è rossa. Le pause vengono saltate. Servono le quote 3D della zona."),
    "rm": ("▶ Far ir la tura", "(Dapli → 🗺 Charta → Turas, tutgar ina tura): la camera suonda la tura sin la charta 3D, da davos e da surengiu, 1 fin 3 minutas tenor la lunghezza. Las colurs da la lingia mussan la sveltezza, blau = plaun, cotschen = spert; sura a dretga sveltezza, autezza e kilometers, giudim il profil d’autezza: tutgar u trair per siglir. Ils buttuns svaneschan suenter 3 secundas, tutgar als porta enavos: pausa, sveltezza dal sgol (½× fin 4×), maletg entir, × serra. Lieus, pizs, lais e chamonas cumparan en il passar; las zonas protegidas èn zuppadas durant il sgol. La sveltezza datti mo, sche la datoteca GPX u KML cuntegna uras; importar danovamain las turas pli veglias, uschiglio è la lingia cotschna. Las pausas vegnan sigliadas. Basegna las autezzas 3D da la regiun."),
}


def _help_flug(doc, lang):
    h_, x_ = _HELP_FLUG[lang]
    anchor = _HELP_KT[lang][0]
    if h_ in doc or anchor not in doc:
        return doc
    from html import escape as _e
    i = doc.find("</li>", doc.find(anchor))
    return doc if i < 0 else doc[:i + 5] + f"<li><b>{h_}</b> {_e(x_, quote=False)}</li>" + doc[i + 5:]


_hp_en_kf = HELP_PAGE.find('<div lang="en">')
if _hp_en_kf > 0:
    HELP_PAGE = _help_flug(HELP_PAGE[:_hp_en_kf], "de") + _help_flug(HELP_PAGE[_hp_en_kf:], "en")
for _L in ("fr", "it", "rm"):
    if HELP_X.get(_L):
        HELP_X[_L] = _help_flug(HELP_X[_L], _L)


def _pf_639zzzzzzi(html, active, page):                          # PAGE_FILTERS: only the big map /karte
    if "/*KQPAGE*/" in page and "window.KQ =" in html and "window.KF =" not in html:
        tx = {L_: {k: v[i_] for k, v in _HX_FLUG.items()} for i_, L_ in enumerate(("de", "fr", "it", "rm"))}
        js = FLUG_JS.replace("/*KFTX*/{}", json.dumps(tx, ensure_ascii=False).replace("</", "<\\/"), 1)
        html = html.replace("</head>", "<style>" + FLUG_CSS + "</style><script>" + js + "</script></head>", 1)
    return html


PAGE_FILTERS.append(_pf_639zzzzzzi)


def flug_selftest():
    assert all(len(v) == 4 and all(v) and "ß" not in v[0] for v in _HX_FLUG.values())
    pg = kq_page()
    assert pg.count("window.KF =") == 1 and "/*KFTX*/" not in pg and "KF.knopf(t, row)" in pg
    gpx = '<gpx><trk><trkseg>%s</trkseg></trk></gpx>'
    pt = '<trkpt lat="%.6f" lon="8.000000"><ele>500</ele><time>2026-07-01T%02d:%02d:%02dZ</time></trkpt>'
    pos, sec, out = 46.5, 8 * 3600, []
    for i in range(900):                                         # 300 × 1 m/s, a rest of 10 min, 300 × 2 m/s
        out.append(pt % (pos, sec // 3600, sec // 60 % 60, sec % 60))
        pos += (1.0 if i < 300 else 0.0 if i < 600 else 2.0) / 111195.0
        sec += 1 if i < 300 or i >= 600 else 2
    p = kt_parse((gpx % "".join(out)).encode())
    assert p["zt"] and p["zt"][0] == 0 and p["zt"][-1] == 1199 and len(p["pts"][0]) == 3
    t = kt_clean(dict(p, kind="import"), "0" * 12)
    f = kf_tour(t)
    assert 880 < f["m"] < 920 and abs(f["v"][15] - 3.6) < 0.3 and abs(f["v"][-15] - 7.2) < 0.5 and min(f["v"]) > 3.0, f["v"][::8]
    assert f["sk"][0] <= 3 and f["sk"][1] >= 7 and len(f["v"]) == len(f["p"])
    ohne = kf_tour(kt_clean({"pts": [[46.5, 8.0], [46.51, 8.0], [46.52, 8.01]]}, "0" * 12))
    assert ohne["v"] is None and ohne["sk"] is None and len(ohne["p"]) > 60
    assert f["o"] == [] or kq_on()
    fl = lambda n, w, d: bytes([n << 3 | w]) + (bytes([len(d)]) + d if w == 2 else bytes([d]))
    ft = fl(2, 2, bytes([0, 0, 1, 1])) + fl(3, 0, 1) + fl(4, 2, bytes([9, 64, 64]))
    ly = fl(1, 2, b"pois") + fl(2, 2, ft) + fl(3, 2, b"name") + fl(3, 2, b"kind") + fl(4, 2, fl(1, 2, b"H")) + fl(4, 2, fl(1, 2, b"alpine_hut")) + fl(5, 0, 64)
    po = _kf_pois(fl(3, 2, ly), 1, 1, 0)
    assert len(po) == 1 and po[0][:2] == ("H", "alpine_hut") and abs(po[0][3] - 90) < 1e-6 and 60 < po[0][2] < 70, po
    assert _HELP_FLUG["de"][0] in HELP_PAGE and _HELP_FLUG["en"][0] in HELP_PAGE and all(_HELP_FLUG[L_][0] in HELP_X[L_] for L_ in ("fr", "it", "rm") if HELP_X.get(L_))
    return "way, times, rest, scale, huts, texts, manual"


SELFTEST_EXTRA.append(("Map: play a tour (639zzzzzzi)", flug_selftest))
