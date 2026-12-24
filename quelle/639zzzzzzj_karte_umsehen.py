#@ MoveEye – Teil 639zzzzzzj: «Umsehen» auf der 3D-Karte (/karte) – das Handy drehen und neigen steuert den Blick vom eigenen Standort aus, mit Höhen-Regler, Kompass, Gipfeln mit Höhe und Entfernung. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: karte, programm
#@ Einstieg: UM_JS (window.KU: start(), ende()), ku_namen() (GET /karte/namen/<key>.json)
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/karte_umsehen_test.py, umsehen_selftest
#@ Entscheide: drehen = Richtung, neigen = Blick, Höhe 2–1000 m (Start 120 m), Finger korrigiert den Kompass, Standort bleibt im Browser (Besitzer 23.12.2026, 17:02)
# ----------------------------------------------------------------------------
#   * Der Standort bleibt im Browser: die Namen kommen als eine Liste für die ganze Schweiz, nicht als Anfrage mit einem Ort.
#   * Hier gilt die Überhöhung 1.0 (sonst 1.3): Nur so stimmen die Winkel mit dem überein, was man draussen wirklich sieht.
#   * Welche Gipfel sichtbar sind, wird aus den Höhen gerechnet (Sichtlinie), nicht aus dem Bild.
_HX_UM = {
    "Look around": ("Umsehen", "Regarder autour", "Guardarsi intorno", "Guardar enturn"),
    "Loading the view …": ("Aussicht wird geladen …", "Chargement de la vue …", "Caricamento della vista …", "Chargiar la vista …"),
    "Moving the phone": ("Handy bewegen", "Bouger le téléphone", "Muovere il telefono", "Mover il telefonin"),
    "on": ("an", "activé", "attivo", "activà"),
    "off": ("aus", "désactivé", "spento", "deactivà"),
    "m a.s.l.": ("m ü. M.", "m d’altitude", "m s.l.m.", "m s.m."),
    "m above ground": ("m über Boden", "m au-dessus du sol", "m dal suolo", "m sur il terren"),
    "Height above ground": ("Höhe über Boden", "Hauteur au-dessus du sol", "Altezza dal suolo", "Autezza sur il terren"),
    "Push sideways until the direction is right": ("Seitlich schieben, bis die Richtung stimmt", "Glisser de côté jusqu’à ce que la direction soit juste",
                                                   "Trascinare di lato finché la direzione è giusta", "Stumplar da la vart fin che la direcziun constat"),
    "Moving the phone only works over the encrypted access (Tailscale / https) - open MoveEye there": (
        "Handy bewegen geht nur über den verschlüsselten Zugang (Tailscale / https) – MoveEye dort öffnen",
        "Bouger le téléphone ne fonctionne que par l’accès chiffré (Tailscale / https) – ouvrir MoveEye par là",
        "Muovere il telefono funziona solo tramite l’accesso cifrato (Tailscale / https) – aprire MoveEye da lì",
        "Mover il telefonin funcziuna mo sur l’access criptà (Tailscale / https) – avrir MoveEye là"),
    "No motion sensor found": ("Kein Bewegungssensor gefunden", "Aucun capteur de mouvement trouvé", "Nessun sensore di movimento trovato", "Nagin sensor da moviment chattà"),
    "Motion sensor not allowed: close MoveEye completely, open it again, tap “Look around” and choose “Allow”": (
        "Bewegungssensor nicht erlaubt: MoveEye ganz schliessen, neu öffnen, «Umsehen» tippen und «Erlauben» wählen",
        "Capteur de mouvement non autorisé : fermer complètement MoveEye, le rouvrir, toucher « Regarder autour » et choisir « Autoriser »",
        "Sensore di movimento non consentito: chiudere del tutto MoveEye, riaprirlo, toccare «Guardarsi intorno» e scegliere «Consenti»",
        "Sensor da moviment betg lubì: serrar cumplettamain MoveEye, avrir danovamain, tutgar «Guardar enturn» e tscherner «Permetter»"),
    "Looking for your place …": ("Standort wird gesucht …", "Recherche de la position …", "Ricerca della posizione …", "Tschertgar la posiziun …"),
    "Without your place: you stand in the middle of the map": ("Ohne Standort: Du stehst in der Mitte der Karte", "Sans position : tu es au milieu de la carte",
                                                               "Senza posizione: sei al centro della mappa", "Senza posiziun: ti stas entamez la charta"),
    "Sun": ("Sonne", "Soleil", "Sole", "Sulegl"),
    "Moon": ("Mond", "Lune", "Luna", "Glina"),
    "Align": ("Ausrichten", "Aligner", "Allineare", "Drizzar"),
    "That is right": ("Stimmt", "C’est juste", "È giusto", "Constat"),
    "Cancel": ("Abbrechen", "Annuler", "Annulla", "Interrumper"),
    "Point the phone at the sun: its shadow is smallest then. Push sideways until the drawn sun is in the ring. Do not look straight into the sun.": (
        "Handy auf die Sonne richten: Dann ist sein Schatten am kleinsten. Seitlich schieben, bis die gezeichnete Sonne im Ring steht. Nicht direkt in die Sonne schauen.",
        "Diriger le téléphone vers le soleil : son ombre est alors la plus petite. Glisser de côté jusqu’à ce que le soleil dessiné soit dans l’anneau. Ne pas regarder le soleil en face.",
        "Puntare il telefono verso il sole: la sua ombra è allora la più piccola. Trascinare di lato finché il sole disegnato è nell’anello. Non guardare direttamente il sole.",
        "Drizzar il telefonin vers il sulegl: lura è sia sumbriva la pli pitschna. Stumplar da la vart fin ch’il sulegl dissegnà è en l’anè. Betg guardar directamain en il sulegl."),
    "Point the phone at the moon. Push sideways until the drawn moon is in the ring.": (
        "Handy auf den Mond richten. Seitlich schieben, bis der gezeichnete Mond im Ring steht.",
        "Diriger le téléphone vers la lune. Glisser de côté jusqu’à ce que la lune dessinée soit dans l’anneau.",
        "Puntare il telefono verso la luna. Trascinare di lato finché la luna disegnata è nell’anello.",
        "Drizzar il telefonin vers la glina. Stumplar da la vart fin che la glina dissegnada è en l’anè."),
    "Sun and moon are below the horizon right now.": ("Sonne und Mond sind gerade unter dem Horizont.", "Le soleil et la lune sont en ce moment sous l’horizon.",
                                                      "Il sole e la luna sono ora sotto l’orizzonte.", "Il sulegl e la glina èn ussa sut l’orizont."),
    "high": ("hoch", "de haut", "di altezza", "aut"),
    "Direction saved": ("Richtung gespeichert", "Direction enregistrée", "Direzione salvata", "Direcziun memorisada"),
    "Close": ("Schliessen", "Fermer", "Chiudi", "Serrar"),
}
hx_register(_HX_UM)

UM_PY = r'''
KU_ART = {"city": "s", "town": "s", "village": "d", "hamlet": "w", "peak": "g", "volcano": "g", "saddle": "p", "pass": "p"}
KU_RT = {"key": None, "gz": None, "lock": threading.Lock()}


def ku_key():
    return (KQ_FILES["orte"].get("sha256") or "0" * 12)[:12] + "u1"


def ku_namen():
    """gzip JSON [[name, kind g | p | s | d | w, lat, lon, height | 0, weight], …] of the whole map (peaks only with a height) - made once"""
    import gzip
    with KU_RT["lock"]:
        if KU_RT["key"] != ku_key():
            db = kq_db()
            with KQ_RT["lock"]:
                rows = db.execute("SELECT name, kind, lat, lon, ele, rank FROM ort WHERE kind IN (%s)" % ",".join("?" * len(KU_ART)), tuple(KU_ART)).fetchall()
            out = [[n, KU_ART[k], round(la, 5), round(lo, 5), int(e or 0), r] for n, k, la, lo, e, r in rows if e or KU_ART[k] in "sdw"]
            KU_RT["gz"] = gzip.compress(json.dumps(out, ensure_ascii=False, separators=(",", ":")).encode(), 6)
            KU_RT["key"] = ku_key()
        return KU_RT["gz"]


def _639zzzzzzj_routes(app, reply, body):                 # + 639zzzzzzj: /karte/namen/<key>.json
    from flask import Response

    @app.route("/karte/namen/<key>.json")
    def ku_namen_(key):
        if key != ku_key() or not kq_on():
            return Response(b"[]", status=404, mimetype="application/json")
        return Response(ku_namen(), mimetype="application/json", headers={"Content-Encoding": "gzip", "Cache-Control": "public, max-age=2592000, immutable"})


ROUTE_HOOKS.append(_639zzzzzzj_routes)
'''
zd_exec(UM_PY, "639zzzzzzj_karte_umsehen.py")

UM_CSS = """
#ku{position:absolute;inset:0;z-index:6;color:#fff;font:400 15px/1.3 -apple-system,BlinkMacSystemFont,system-ui,sans-serif;touch-action:none;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none;overflow:hidden;--t:env(safe-area-inset-top,0px);--b:env(safe-area-inset-bottom,0px);--l:env(safe-area-inset-left,0px);--r:env(safe-area-inset-right,0px)}
#kq-map:not(.kq-fs) #ku{--t:0px;--b:0px;--l:0px;--r:0px}
#ku .k,#ku button{position:absolute;background:rgba(28,28,30,.86);color:#fff;border:0;border-radius:12px;box-sizing:border-box}
#ku button{height:44px;min-width:44px;border-radius:22px;padding:0 14px;font:500 15px/1 -apple-system,BlinkMacSystemFont,system-ui,sans-serif;display:flex;align-items:center;justify-content:center;cursor:pointer}
#ku button:focus-visible,#ku-r:focus-visible{outline:3px solid #64a8ff;outline-offset:2px}
#ku button svg{width:20px;height:20px;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round}
.ui #ku-b{width:auto;padding:0 14px 0 11px;gap:7px;font-size:15px;font-weight:500;top:calc(66px + var(--kt,0px))}.ui #kq-map.kq-fs #ku-b{top:calc(122px + var(--kt,0px))}#ku-b svg{width:22px;height:22px;fill:none;stroke:currentColor;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}
#ku-x{right:calc(12px + var(--r));top:calc(12px + var(--t));padding:0!important}
#ku-k{left:calc(12px + var(--l));right:calc(68px + var(--r));top:calc(12px + var(--t));height:44px;overflow:hidden}
#ku-k canvas{position:absolute;inset:0;width:100%;height:100%}
#ku-i{left:calc(12px + var(--l));bottom:calc(26px + var(--b));padding:7px 12px;font-variant-numeric:tabular-nums}
#ku.eng:not(.flach) #ku-i{bottom:calc(78px + var(--b))}#ku-i b{display:block;font-weight:500;font-size:19px;line-height:1.25}
#ku-g{right:calc(12px + var(--r));bottom:calc(26px + var(--b))}
#ku-g.an{background:#0a5fd0!important}
#ku-r{right:calc(6px + var(--r));top:calc(100px + var(--t));bottom:calc(136px + var(--b));width:56px;max-height:420px;margin:auto 0;cursor:ns-resize;touch-action:none;background:none!important}
#ku-r .s{position:absolute;right:22px;top:26px;bottom:26px;width:8px;border-radius:4px;background:rgba(28,28,30,.72);box-shadow:0 0 0 1px rgba(255,255,255,.55)}
#ku-r .n{position:absolute;right:0;width:52px;text-align:center;font-size:13px;color:#fff;text-shadow:0 0 3px #000,0 0 3px #000}
#ku-r .kn{position:absolute;right:11px;width:30px;height:30px;margin-top:-15px;border-radius:50%;background:#fff;box-shadow:0 1px 5px rgba(0,0,0,.5)}
#ku-r .w{position:absolute;right:50px;margin-top:-16px;background:rgba(28,28,30,.86);border-radius:9px;padding:6px 10px;white-space:nowrap;font-size:15px;font-variant-numeric:tabular-nums}
#ku-n{position:absolute;inset:0;pointer-events:none}
#ku-n div{position:absolute;left:0;top:0;will-change:transform;transition:opacity .25s;opacity:0}#ku-n div.an{opacity:1}
#ku-n .g i{position:absolute;left:-.5px;width:1.5px;background:#fff;box-shadow:0 0 0 .75px rgba(28,28,30,.6);bottom:0}
#ku-n .g span{position:absolute;transform:translateX(-50%);white-space:nowrap;text-align:center;background:rgba(28,28,30,.82);border-radius:8px;padding:3px 8px;font-size:14px;line-height:1.25}
#ku-n .g small{display:block;font-size:12px;opacity:.9}
#ku-n .o span{position:absolute;transform:translate(-50%,-50%);white-space:nowrap;font-size:14px;font-weight:500;color:#1c1c1e;text-shadow:0 0 3px #fff,0 0 3px #fff,0 0 4px #fff}
#ku-h{position:absolute;inset:0;width:100%;height:100%;pointer-events:none}
#ku-p{left:calc(12px + var(--l));top:calc(64px + var(--t));padding:6px 11px;font-size:14px;pointer-events:none;white-space:nowrap}#ku-p.re{left:auto;right:calc(12px + var(--r))}#ku-p[hidden]{display:none!important}
#ku-a{right:calc(12px + var(--r));bottom:calc(78px + var(--b))}
#ku-z{left:calc(12px + var(--l));right:calc(12px + var(--r));bottom:calc(26px + var(--b));padding:12px;display:none;font-size:15px}
#ku-z button{position:static;display:inline-flex;margin:10px 8px 0 0;background:#0a5fd0}#ku-z button+button{background:rgba(120,120,128,.6)}
#ku.ziel #ku-z{display:block}#ku.ziel #ku-i,#ku.ziel #ku-g,#ku.ziel #ku-a,#ku.ziel #ku-r{display:none}
#ku-w{left:50%;top:50%;transform:translate(-50%,-50%);padding:14px 18px;text-align:center;max-width:80%}
#ku:not(.laden) #ku-w{top:auto;bottom:calc(140px + var(--b));transform:translateX(-50%);z-index:2;width:max-content;max-width:calc(100% - 140px)}#ku-w:empty{display:none}#ku.laden .f{display:none!important}
#kq-map.ku-an .maplibregl-control-container,#kq-map.ku-an .maplibregl-marker,#kq-map.ku-an .maplibregl-popup,#kq-map.ku-an>:not(#kq-c):not(#ku):not(.kq-attr){display:none!important}
#kq-map.ku-an .kq-attr{z-index:7;bottom:0;right:0}
/* 5.29.0: low map (phone sideways without full screen): both buttons in one row, the slider gets the height; sideways: the text of «Align» beside the ring */
#ku.flach #ku-r{top:calc(62px + var(--t));bottom:calc(76px + var(--b))}#ku.flach #ku-a{right:calc(20px + var(--r) + var(--gw,190px));bottom:calc(26px + var(--b))}#ku.flach #ku-p.re{right:calc(72px + var(--r))}
#ku.quer #ku-z{right:auto;width:calc(50% - 44px - var(--l));max-width:340px;padding:10px 12px;font-size:14px}
@media (prefers-reduced-motion:reduce){#ku-n div{transition:none}}
"""

UM_JS = r"""
// 639zzzzzzj: «Umsehen» - look around on the 3D map from where you are: the phone's orientation turns the view
(function () {
  if (window.KU) return;
  const TX = /*KUTX*/{}, L = () => { try { return LANG || "de"; } catch (e) { return "de"; } }, T = k => (TX[L()] || {})[k] || k, KU = window.KU = {an: false, st: null, key: /*KUKEY*/""};
  const RAD = Math.PI / 180, MU = 40075016.686, HMIN = 2, HMAX = 1000, MISS = 3.3;                          // MISS: magnetic declination of Switzerland in degrees (east), the sensors point to magnetic north
  const el = (t, c, x) => { const e = document.createElement(t); if (c) e.className = c; if (x != null) e.textContent = x; return e; }, klemm = (v, a, b) => Math.max(a, Math.min(b, v)), wrap = a => Math.atan2(Math.sin(a), Math.cos(a));
  const lies = (k, d) => { try { const v = localStorage.getItem(k); return v == null ? d : v; } catch (e) { return d; } }, schreib = (k, v) => { try { localStorage.setItem(k, v); } catch (e) {} };
  const kreuz = () => { const N = "http://www.w3.org/2000/svg", s = document.createElementNS(N, "svg"), p = document.createElementNS(N, "path"); s.setAttribute("viewBox", "0 0 24 24"); s.setAttribute("aria-hidden", "true"); p.setAttribute("d", "M6 6l12 12M18 6L6 18"); s.append(p); return s; };
  const my = la => (1 - Math.asinh(Math.tan(la * RAD)) / Math.PI) / 2;
  // ---- the direction the back of the phone looks: [turn from the sensor's zero, tilt above the horizon] in radians, upright, flat and sideways ----
  KU.blick = (al, be, ga, scr) => { const a = al * RAD, b = be * RAD, g = ga * RAD, s = (scr || 0) * RAD, ca = Math.cos(a), sa = Math.sin(a), cb = Math.cos(b), sb = Math.sin(b), cg = Math.cos(g), sg = Math.sin(g);
    const f = [-(ca * sg + cg * sa * sb), -(sa * sg - ca * cg * sb), -cb * cg], x = [ca * cg - sa * sb * sg, cg * sa + ca * sb * sg], y = [-cb * sa, ca * cb];
    const o = [x[0] * Math.sin(s) + y[0] * Math.cos(s), x[1] * Math.sin(s) + y[1] * Math.cos(s)];           // looking steeply down or up: the upper edge of the screen gives the direction
    return [Math.atan2(f[0] - f[2] * o[0], f[1] - f[2] * o[1]), Math.asin(klemm(f[2], -1, 1))]; };
  KU.hoehe = t => HMIN * Math.pow(HMAX / HMIN, klemm(t, 0, 1)); KU.regler = h => Math.log(klemm(h, HMIN, HMAX) / HMIN) / Math.log(HMAX / HMIN);
  const rund = h => h < 20 ? Math.round(h) : h < 200 ? Math.round(h / 5) * 5 : Math.round(h / 10) * 10;
  // ---- where a point is in the picture: metres east / north / up from the eye -> [x, y, depth] in pixels ----
  KU.bild = (S, e, n, u) => { const sw = Math.sin(S.yaw), cw = Math.cos(S.yaw), sp = Math.sin(S.pit), cp = Math.cos(S.pit), h = e * sw + n * cw, q = e * cw - n * sw, t = h * cp + u * sp, k = S.H / 2 / Math.tan(S.fov * RAD / 2) / t; return [S.W / 2 + q * k, S.H / 2 - (u * cp - h * sp) * k, t]; };
  // ---- the names around the place: which are to be seen (line of sight over the heights) ----
  function umkreis(S) { const kx = MU * Math.cos(S.la * RAD), m0 = my(S.la), x0 = S.lo / 360, W = {s: 40000, d: 15000, w: 5000, g: 60000, p: 9000}, A = [];
    (S.gk ? S.namen || [] : []).forEach(o => { const n = (m0 - my(o[2])) * kx, e = (o[3] / 360 - x0) * kx, d = Math.hypot(e, n); if (d > W[o[1]] || d < 60) return; if (o[1] === "g" && d > 12000 && o[5] < 560) return; const g = S.hf(o[2], o[3]); A.push({o, e, n, d, z: o[1] === "g" && o[4] ? o[4] : g == null ? o[4] : g, s: false, w: (o[1] === "g" || o[1] === "p" ? o[5] : o[5] * 0.8) - d / 1000 * (o[1] === "g" ? 7 : 25)}); });
    S.nah = A.filter(a => a.z); S.von = [S.la, S.lo]; sicht(S); }
  function sicht(S) { const auge = S.g + S.h; S.nah.forEach(a => { const n = Math.round(klemm(a.d / 200, 24, 80)), f0 = Math.log(12 / a.d); let frei = true;
      for (let i = 0; i < n && frei; i++) { const f = Math.exp(f0 * (1 - i / n)), z = S.hf(S.la + (a.o[2] - S.la) * f, S.lo + (a.o[3] - S.lo) * f); if (z != null && z > auge + (a.z + 12 + a.d * 0.0035 - auge) * f + 3 && a.d * (1 - f) > 220) frei = false; }
      a.s = frei; }); S.neu = true; himmel(S); }
  // ---- choosing the names: the weightier first, no two over each other, what is there stays while it can ----
  function waehle(S) { S.neu = false; S.tw = performance.now(); const A = []; S.nah.forEach(a => { if (!a.s) return; const p = KU.bild(S, a.e, a.n, a.z - S.g - S.h); if (p[2] < 40 || p[0] < 4 || p[0] > S.W - 4 || p[1] < 60 || p[1] > S.H - 60) return; a.p = p; A.push(a); });
    A.sort((a, b) => b.w + (b.el ? 90 : 0) - a.w - (a.el ? 90 : 0)); const K = [], um = (x0, y0, x1, y1) => K.every(k => x1 < k[0] || x0 > k[2] || y1 < k[1] || y0 > k[3]); let ng = 0, no = 0; const da = new Set(), X = [], ky = S.kn.offsetTop + S.r.offsetTop; K.push([S.W - 130, ky - 24, S.W, ky + 24]);
    A.forEach(a => { const g = a.o[1] === "g" || a.o[1] === "p"; if (g ? ng >= 8 : no >= 7) return; const br = (a.br || (a.br = 18 + 7.6 * Math.max(a.o[0].length, g ? 15 : 0))) / 2, [x, y] = a.p; if (x - br < 2 || x + br > S.W - 64) return;
      if (!g) { if (!um(x - br, y - 11, x + br, y + 11)) return; K.push([x - br, y - 11, x + br, y + 11]); no++; da.add(a); a.l = 0; return; }
      if (X.some(q => Math.abs(q - x) < 26)) return;
      for (const l of (a.el ? [a.l] : [0]).concat([0, 1, 2])) { const u = y - 22 - l * 46; if (u - 42 < 62 || !um(x - br, u - 42, x + br, u) || !um(x - 3, u, x + 3, y - 4)) continue; K.push([x - br, u - 42, x + br, u], [x - 3, u, x + 3, y - 4]); a.l = l; ng++; X.push(x); da.add(a); return; } });
    S.nah.forEach(a => { if (da.has(a)) { if (!a.el) { const g = a.o[1] === "g" || a.o[1] === "p", d = a.el = el("div", g ? "g" : "o"), s = el("span", "", a.o[0]); if (g) { s.append(el("small", "", a.o[4] + " m · " + (a.d < 10000 ? (a.d / 1000).toFixed(1).replace(".", L() === "en" ? "." : ",") : Math.round(a.d / 1000)) + " km")); d.append(el("i")); } d.append(s); S.nbox.append(d); void d.offsetWidth; }
        if (a.el.className[0] === "g") { a.el.firstChild.style.height = 18 + a.l * 46 + "px"; a.el.lastChild.style.bottom = 18 + a.l * 46 + "px"; } a.el.classList.add("an"); }
      else if (a.el) { const e = a.el; a.el = null; e.classList.remove("an"); setTimeout(() => e.remove(), 300); } }); }
  function namen(S) { S.nah.forEach(a => { if (!a.el) return; const p = KU.bild(S, a.e, a.n, a.z - S.g - S.h); a.el.style.transform = p[2] > 0 ? "translate(" + p[0].toFixed(1) + "px," + p[1].toFixed(1) + "px)" : "translate(-999px,0)"; }); }
  // ---- sun and moon: direction and height above the horizon in degrees, for a time and a place (Meeus, shortened; about 0.02 degrees for the sun, 0.2 for the moon) ----
  const SN = x => Math.sin(x * RAD), CS = x => Math.cos(x * RAD);
  function gestirn(L_, B_, T_, d, la, lo, par) { const ep = 23.4393 - 0.01300 * T_, x = CS(L_) * CS(B_), y = SN(L_) * CS(B_) * CS(ep) - SN(B_) * SN(ep), z = SN(L_) * CS(B_) * SN(ep) + SN(B_) * CS(ep), ra = Math.atan2(y, x) / RAD, de = Math.asin(z) / RAD;
    const H = 280.46061837 + 360.98564736629 * d + lo - ra, al = Math.asin(SN(la) * SN(de) + CS(la) * CS(de) * CS(H)) / RAD, az = Math.atan2(-CS(de) * SN(H), SN(de) * CS(la) - CS(de) * CS(H) * SN(la)) / RAD, a = al - par * CS(al);
    return {az: ((az % 360) + 360) % 360, al: a > -1 ? a + 0.0170 / Math.tan((a + 10.3 / (a + 5.11)) * RAD) : a}; }                                                                     // the air lifts what is close to the horizon
  KU.sonne = (t, la, lo) => { const d = t / 86400000 - 10957.5, T_ = d / 36525, M = 357.52911 + 35999.05029 * T_, L0 = 280.46646 + 36000.76983 * T_, C = (1.914602 - 0.004817 * T_) * SN(M) + 0.019993 * SN(2 * M) + 0.000289 * SN(3 * M); return gestirn(L0 + C - 0.00569 - 0.00478 * SN(125.04 - 1934.136 * T_), 0, T_, d, la, lo, 0.0024); };
  KU.mond = (t, la, lo) => { const d = t / 86400000 - 10957.5 + 0.0008, T_ = d / 36525, l = 218.3164 + 481267.8812 * T_, D = 297.8502 + 445267.1114 * T_, M = 357.5291 + 35999.0503 * T_, m = 134.9634 + 477198.8675 * T_, F = 93.2721 + 483202.0175 * T_;
    const L_ = l + 6.2888 * SN(m) + 1.2740 * SN(2 * D - m) + 0.6583 * SN(2 * D) + 0.2136 * SN(2 * m) - 0.1851 * SN(M) - 0.1143 * SN(2 * F) + 0.0588 * SN(2 * D - 2 * m) + 0.0572 * SN(2 * D - M - m) + 0.0533 * SN(2 * D + m) + 0.0458 * SN(2 * D - M) - 0.0409 * SN(M - m) - 0.0347 * SN(D) - 0.0304 * SN(M + m) + 0.0153 * SN(2 * D - 2 * F);
    const B_ = 5.1281 * SN(F) + 0.2806 * SN(m + F) + 0.2777 * SN(m - F) + 0.1732 * SN(2 * D - F) + 0.0554 * SN(2 * D - m + F) + 0.0463 * SN(2 * D - m - F) + 0.0326 * SN(2 * D + F) + 0.0172 * SN(2 * m + F), R = 385001 - 20905 * CS(m) - 3699 * CS(2 * D - m) - 2956 * CS(2 * D) - 570 * CS(2 * m);
    const g = gestirn(L_, B_, T_, d - 0.0008, la, lo, Math.asin(6378.14 / R) / RAD); g.hell = (1 - CS(D + 6.29 * SN(m) - 2.1 * SN(M))) / 2; g.zu = ((D % 360) + 360) % 360 < 180; return g; };
  KU.jetzt = () => Date.now();
  const zeit = t => new Date(t).toLocaleTimeString(L() === "en" ? "en-GB" : "de-CH", {hour: "2-digit", minute: "2-digit"});
  // the height of the mountains in one direction, in degrees above the horizon
  function rand(S, az) { let m = -90; const s = SN(az), c = CS(az), kx = 111195 * CS(S.la), o = S.g + S.h; for (let d = 40; d < 44000; d *= 1.13) { const z = S.hf(S.la + c * d / 111195, S.lo + s * d / kx); if (z != null) m = Math.max(m, Math.atan2(z - o, d) / RAD); } return m; }
  function himmel(S) { const t = KU.jetzt(); S.thi = performance.now(); S.so = KU.sonne(t, S.la, S.lo); S.mo = KU.mond(t, S.la, S.lo); [S.so, S.mo].forEach(g => { g.weg = g.al < rand(S, g.az); });
    const h0 = new Date(t); h0.setHours(0, 0, 0, 0); S.bahn = []; let vor = null; for (let q = 0; q <= 144; q++) { const z = +h0 + q * 600000, g = KU.sonne(z, S.la, S.lo); if (vor && (vor.al < 0) !== (g.al < 0)) { let a = z - 600000, b = z; for (let i = 0; i < 12; i++) { const m = (a + b) / 2; if ((KU.sonne(m, S.la, S.lo).al < 0) === (vor.al < 0)) a = m; else b = m; } const k = KU.sonne(a, S.la, S.lo); k.al = 0; k.rand = zeit(a); k.weg = rand(S, k.az) > 0; S.bahn.push(k); }
      if (g.al >= 0) { g.std = q % 6 ? null : q / 6; g.weg = g.al < rand(S, g.az); S.bahn.push(g); } vor = g; } S.dirty = true; }
  const fern = (S, g) => KU.bild(S, SN(g.az) * CS(g.al) * 1e6, CS(g.az) * CS(g.al) * 1e6, SN(g.al) * 1e6);
  function malHimmel(S) { const cv = S.hi, d = Math.min(2, window.devicePixelRatio || 1); if (cv.width !== Math.round(S.W * d) || cv.height !== Math.round(S.H * d)) { cv.width = Math.round(S.W * d); cv.height = Math.round(S.H * d); } const g = cv.getContext("2d"); g.setTransform(d, 0, 0, d, 0, 0); g.clearRect(0, 0, S.W, S.H); if (!S.bahn) return; const F = "-apple-system,BlinkMacSystemFont,system-ui,sans-serif";
    const drin = p => p[2] > 0 && p[0] > -200 && p[0] < S.W + 200 && p[1] > -200 && p[1] < S.H + 200, P = S.bahn.map(b => fern(S, b)); g.lineCap = "round"; g.textAlign = "center"; g.textBaseline = "middle"; const wort = (t, x, y, f, c) => { g.font = f + F; g.lineWidth = 3.5; g.strokeStyle = "rgba(20,24,30,.8)"; g.lineJoin = "round"; g.strokeText(t, x, y); g.fillStyle = c || "#fff"; g.fillText(t, x, y); };
    [["rgba(20,24,30,.55)", 4], ["#ffc21a", 2]].forEach(([c, w]) => { g.strokeStyle = c; g.lineWidth = w; for (let i = 1; i < P.length; i++) if (drin(P[i]) && drin(P[i - 1])) { g.globalAlpha = S.bahn[i].weg ? 0.3 : 1; g.beginPath(); g.moveTo(P[i - 1][0], P[i - 1][1]); g.lineTo(P[i][0], P[i][1]); g.stroke(); } });
    S.bahn.forEach((b, i) => { const p = P[i]; if (!drin(p) || b.std == null && !b.rand) return; g.globalAlpha = b.weg ? 0.45 : 1; g.fillStyle = "#ffc21a"; g.strokeStyle = "rgba(20,24,30,.8)"; g.lineWidth = 1; g.beginPath(); g.arc(p[0], p[1], b.rand ? 5 : 3.5, 0, 7); g.fill(); g.stroke(); if (b.rand) wort(b.rand, p[0], p[1] - 16, "600 14px "); else wort(String(b.std), p[0], p[1] - 14, "500 13px "); });
    [["Sun", S.so], ["Moon", S.mo]].forEach(([n, b]) => { if (b.al < -0.6) return; const p = fern(S, b); if (!drin(p)) return; const [x, y] = p, r = n === "Sun" ? 15 : 13; g.globalAlpha = b.weg ? 0.45 : 1;
      if (n === "Sun") { const q = g.createRadialGradient(x, y, r * 0.8, x, y, r * 2.6); q.addColorStop(0, "rgba(255,214,90,.75)"); q.addColorStop(1, "rgba(255,214,90,0)"); g.fillStyle = q; g.beginPath(); g.arc(x, y, r * 2.6, 0, 7); g.fill(); g.fillStyle = "#ffd23c"; g.strokeStyle = "#8a5a00"; g.lineWidth = 1.5; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); g.stroke(); }
      else { g.fillStyle = "#3a414d"; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); g.fillStyle = "#f4f1e4"; const h = b.hell, s = b.zu ? 1 : -1; g.beginPath(); g.arc(x, y, r, -Math.PI / 2, Math.PI / 2, s < 0); g.ellipse(x, y, Math.abs(1 - 2 * h) * r, r, 0, Math.PI / 2, -Math.PI / 2, (h > 0.5) === (s < 0)); g.fill(); g.strokeStyle = "#1c222c"; g.lineWidth = 1.5; g.beginPath(); g.arc(x, y, r, 0, 7); g.stroke(); }
      if (!S.box.classList.contains("ziel")) wort(T(n) + " " + Math.round(b.az) % 360 + "° · " + (b.al < 0 ? 0 : Math.round(b.al)) + "° " + T("high"), klemm(x, 74, S.W - 74), y + r + 15, "500 14px "); });
    g.globalAlpha = 1; if (S.box.classList.contains("ziel")) { const x = S.W / 2, y = S.H / 2; [["rgba(20,24,30,.8)", 5], ["#fff", 2.5]].forEach(([c, w]) => { g.strokeStyle = c; g.lineWidth = w; g.beginPath(); g.arc(x, y, 24, 0, 7); g.moveTo(x, y - 74); g.lineTo(x, y - 30); g.moveTo(x, y + 30); g.lineTo(x, y + 74); g.stroke(); }); }
    const b = haupt(S), e = S.pf; if (!b) { e.hidden = true; return; } const p = fern(S, b[1]), da = p[2] > 0 && p[0] > 0 && p[0] < S.W && p[1] > 0 && p[1] < S.H; e.hidden = da; if (!da) { const w = wrap(b[1].az * RAD - S.yaw) / RAD, u = b[1].al - S.pit / RAD, re = w > 0, seit = Math.abs(w) > S.fov * S.W / S.H * 0.45; e.classList.toggle("re", re && seit); e.textContent = seit ? (re ? T(b[0]) + " " + Math.round(Math.abs(w)) + "° ›" : "‹ " + Math.round(Math.abs(w)) + "° " + T(b[0])) : T(b[0]) + (u > 0 ? " ↑" : " ↓"); } }
  const haupt = S => S.so && S.so.al > 0 ? ["Sun", S.so] : S.mo && S.mo.al > 0 ? ["Moon", S.mo] : null;
  function richten(S, v) { const b = haupt(S); if (v && !b) { hinweis(S, T("Sun and moon are below the horizon right now.")); return; } if (v && !(S.gyro && S.roh)) { S.rw = true; if (!S.gyro) gyro(S, true); return; }      // without the sensor there is nothing to align: opens when it delivers, else only the message
    if (v) { S.rw = false; S.finv = S.fin; S.zt.textContent = T(b[0] === "Sun" ? "Point the phone at the sun: its shadow is smallest then. Push sideways until the drawn sun is in the ring. Do not look straight into the sun." : "Point the phone at the moon. Push sideways until the drawn moon is in the ring."); } S.box.classList.toggle("ziel", !!v); S.dirty = true; if (!v) requestAnimationFrame(() => knopf(S)); }
  // ---- the compass band: the same angle per pixel as the picture ----
  const RI = {de: "N NO O SO S SW W NW", en: "N NE E SE S SW W NW", fr: "N NE E SE S SO O NO", it: "N NE E SE S SO O NO", rm: "N NE E SE S SV V NV"};
  function kompass(S) { const cv = S.cv, d = Math.min(3, window.devicePixelRatio || 1), w = cv.clientWidth, h = cv.clientHeight; if (!w) return; if (cv.width !== Math.round(w * d)) { cv.width = Math.round(w * d); cv.height = Math.round(h * d); } const g = cv.getContext("2d"), R = (RI[L()] || RI.de).split(" "), y = S.yaw / RAD, m = w / 2;
    g.setTransform(d, 0, 0, d, 0, 0); g.clearRect(0, 0, w, h); g.textAlign = "center"; g.textBaseline = "middle"; const pp = w / 112;
    for (let a = Math.ceil((y - m / pp) / 5) * 5; a < y + m / pp; a += 5) { const x = m + (a - y) * pp, n = ((a % 360) + 360) % 360, nah = Math.abs(x - m) < 58; g.fillStyle = "rgba(255,255,255," + (n % 45 ? 0.55 : 1) + ")"; g.fillRect(x - 0.5, h - (n % 45 ? (n % 15 ? 5 : 8) : 10), n % 45 ? 1 : 2, 10); if (!(n % 45) && !nah && x > 15 && x < w - 15) { g.fillStyle = "#fff"; g.font = "500 15px -apple-system,BlinkMacSystemFont,system-ui,sans-serif"; g.fillText(R[n / 45], x, 17); } }
    [[S.so, "#ffc21a"], [S.mo, "#e8e6da"]].forEach(([b, c]) => { if (!b || b.al < 0) return; const x = m + wrap((b.az - y) * RAD) / RAD * pp; if (x > 0 && x < w) { g.fillStyle = c; g.beginPath(); g.arc(x, h - 5, 4, 0, 7); g.fill(); } });
    const gr = Math.round(((y % 360) + 360) % 360) % 360; g.fillStyle = "#fff"; g.beginPath(); g.moveTo(m - 6, h); g.lineTo(m + 6, h); g.lineTo(m, h - 9); g.fill(); g.font = "600 17px -apple-system,BlinkMacSystemFont,system-ui,sans-serif"; g.fillText(R[Math.round(gr / 45) % 8] + " " + gr + "°", m, 17); }
  function werte(S) { S.i.children[0].textContent = (S.gk ? Math.round(S.g + S.h) : "–") + " " + T("m a.s.l."); S.i.children[1].textContent = rund(S.h) + " " + T("m above ground"); const n = S.i.textContent.length; if (n !== S.il) { S.il = n; breit(S); } }
  function knopf(S) { const t = 1 - KU.regler(S.ht), r = S.r, y = 26 + t * (r.clientHeight - 52); S.kn.style.top = S.wt.style.top = y + "px"; S.wt.textContent = rund(S.ht) + " m"; r.setAttribute("aria-valuenow", rund(S.ht)); r.setAttribute("aria-valuetext", rund(S.ht) + " m"); }
  function kamera(S) { const m = S.map; let z = S.g + S.h; if (S.h < 80) { const b = m.queryTerrainElevation([S.lo, S.la]); if (b != null) z = Math.max(z, b + Math.max(S.h, 4)); }     // the drawn terrain is coarser than the heights: never below it
    // MapLibre cuts off what is nearer than a fiftieth of the way to its centre: so the centre lies close by when the eye is close to the ground
    const D = KU.D || klemm(S.h * 30, 250, 6000), sp = Math.sin(S.pit), cp = Math.cos(S.pit), kx = MU * Math.cos(S.la * RAD), y = my(S.la) - Math.cos(S.yaw) * cp * D / kx, la = Math.atan(Math.sinh(Math.PI * (1 - 2 * y))) / RAD, c = S.H / 2 / Math.tan(S.fov * RAD / 2);
    m.jumpTo({center: [S.lo + Math.sin(S.yaw) * cp * D / kx * 360, la], elevation: z + sp * D, zoom: Math.log2(MU * Math.cos(la * RAD) * c / D / 512), bearing: S.yaw / RAD, pitch: 90 + S.pit / RAD, roll: 0}); }
  // ---- one picture: gently towards where the phone points (still hand: calm, quick turn: at once); by the clock, also with 1-2 pictures
  // per second (dt up to 1 s - cut off at 0.12 s, the view ran seconds behind a slow device) ----
  function bild(S, t) { if (KU.st !== S) return; S.raf = requestAnimationFrame(q => bild(S, q)); const dt = S.t ? Math.min(1, (t - S.t) / 1000) : 0.016, d1 = Math.min(0.12, dt); S.t = t; if (t - (S.thi || 0) > 30000) himmel(S); let neu = S.dirty;
    if (S.gyro && S.roh) { const zy = S.roh[0] + S.nord + S.fin, zp = klemm(S.roh[1], -89 * RAD, (S.max - 90) * RAD), dy = wrap(zy - S.yaw), dp = zp - S.pit, v = Math.hypot(dy, dp) / RAD, k = 1 - Math.exp(-dt / klemm(0.17 - v * 0.035, 0.035, 0.17)); if (v > 0.03) { S.yaw = wrap(S.yaw + dy * k); S.pit += dp * k; neu = true; } }
    if (Math.abs(S.ht - S.h) > 0.05) { S.h += (S.ht - S.h) * (1 - Math.exp(-dt / 0.09)); if (Math.abs(S.ht - S.h) < 0.3) S.h = S.ht; neu = true; S.sn = true; }
    if (S.ziel) { const [la, lo, g] = S.ziel, k = 1 - Math.exp(-dt / 0.5); S.la += (la - S.la) * k; S.lo += (lo - S.lo) * k; S.g += (g - S.g) * k; if (Math.abs(la - S.la) < 1e-7 && Math.abs(lo - S.lo) < 1e-7) S.ziel = null; neu = true; S.sn = true; }
    if (!neu) { S.ms = 0; return; } S.dirty = false; S.ms = S.ms ? S.ms * 0.96 + d1 * 40 : d1 * 1000; S.nb = (S.nb || 0) + 1; if (S.nb > 60 && S.ms > 36 && S.pr > 1) { S.pr = Math.max(1, S.pr - 0.5); S.nb = 0; S.ms = 0; S.map.setPixelRatio(S.pr); }
    kamera(S); kompass(S); werte(S); malHimmel(S); if (S.sn && t - (S.ts || 0) > 300) { S.sn = false; S.ts = t; umkreis2(S); } if (t - (S.tw || 0) > 220) waehle(S); namen(S); }
  function umkreis2(S) { if (!S.von || Math.abs(S.von[0] - S.la) * 111000 > 25 || Math.abs(S.von[1] - S.lo) * 76000 > 25) { S.nah.forEach(a => { if (a.el) a.el.remove(); }); umkreis(S); } else sicht(S); }
  // ---- the sensors ----
  function ori(S, e) { if (!S.gyro || e.alpha == null || e.beta == null) return; const scr = (screen.orientation && screen.orientation.angle) || window.orientation || 0, b = KU.blick(+e.alpha, +e.beta, +(e.gamma || 0), scr); clearTimeout(S.wart);
    const wh = e.webkitCompassHeading; if (typeof wh === "number" && !isNaN(wh) && wh >= 0) { const o = wrap((wh + e.alpha + MISS) * RAD), gut = e.beta > 15 && e.beta < 78 && Math.abs(e.gamma || 0) < 45; if (!S.nn) { S.nord = o; S.nn = 1; } else if (gut) { S.nn++; S.nord = wrap(S.nord + wrap(o - S.nord) * Math.max(0.004, 1 / S.nn)); } S.echt = true; }
    else if (e.type === "deviceorientationabsolute" || e.absolute === true) { S.nord = MISS * RAD; S.echt = true; }
    else if (!S.nn) { S.nn = 1; S.nord = wrap(S.yaw - b[0] - S.fin); S.echt = false; }                     // no north: starts where the view is, the finger puts it right
    S.roh = b; if (S.rw) richten(S, true); }
  function sensor(S, v) { const EV = ["deviceorientationabsolute", "deviceorientation"], nord = "ondeviceorientationabsolute" in window; if (S.hoer) { EV.forEach(k => removeEventListener(k, S.hoer)); S.hoer = null; } clearTimeout(S.wart); if (!v) return;
    S.roh = null; S.nn = 0; const t0 = performance.now(); let ab = false; S.hoer = e => { if (e.type === EV[0]) { if (e.alpha == null) return; ab = true; } else if (ab || (nord && performance.now() - t0 < 700)) return; ori(S, e); };      // Android: the one with north; if it stays silent, the other
    EV.forEach(k => addEventListener(k, S.hoer)); S.wart = setTimeout(() => { if (S.gyro && !S.roh) { S.gyro = S.rw = false; sensor(S, false); if (S.box.classList.contains("ziel")) { S.fin = S.finv; schreib("mw-um-nord", S.fin.toFixed(4)); richten(S, false); } gy(S); hinweis(S, T("No motion sensor found")); } }, 2500); }
  function breit(S) { const w = S.gb.offsetWidth; if (w) S.box.style.setProperty("--gw", w + "px"); if (w && S.i.offsetWidth) S.box.classList.toggle("eng", S.i.offsetWidth + w > S.box.clientWidth - 26); }      // no room side by side (long words, wide font): the height one line higher
  function gy(S) { S.gb.textContent = T("Moving the phone") + ": " + T(S.gyro ? "on" : "off"); S.gb.classList.toggle("an", S.gyro); S.gb.setAttribute("aria-pressed", S.gyro); breit(S); }
  function hinweis(S, t) { S.w.textContent = t; clearTimeout(S.hw); S.hw = setTimeout(() => { S.w.textContent = ""; }, 5000); }
  function erlaubnis() { if (!window.isSecureContext) return Promise.reject(T("Moving the phone only works over the encrypted access (Tailscale / https) - open MoveEye there")); if (typeof DeviceOrientationEvent === "undefined") return Promise.reject(T("No motion sensor found"));
    const nein = T("Motion sensor not allowed: close MoveEye completely, open it again, tap “Look around” and choose “Allow”"), q = [DeviceOrientationEvent, window.DeviceMotionEvent].filter(x => x && typeof x.requestPermission === "function").slice(0, 1); return q.length ? Promise.all(q.map(x => x.requestPermission())).then(r => { if (r.some(x => x !== "granted")) throw nein; }, () => { throw nein; }) : Promise.resolve(); }   // iOS: only from the tap itself
  function gyro(S, v, frage) { if (!v) { S.gyro = S.rw = false; sensor(S, false); gy(S); return; } (frage || erlaubnis()).then(() => { if (KU.st !== S) return; S.gyro = true; sensor(S, true); gy(S); if (!lies("mw-um-tipp")) { schreib("mw-um-tipp", "1"); hinweis(S, T("Push sideways until the direction is right")); } }).catch(e => { if (KU.st === S) { S.gyro = S.rw = false; gy(S); hinweis(S, String(e && e.message || e)); } }); }
  function ort(S, v) { if (v && navigator.geolocation && window.isSecureContext && !S.fest) S.wid = navigator.geolocation.watchPosition(p => { if (KU.st === S) stehe(S, p.coords.latitude, p.coords.longitude, p.coords.accuracy); }, () => {}, {enableHighAccuracy: true, maximumAge: 5000, timeout: 20000}); else if (!v && S.wid != null) { navigator.geolocation.clearWatch(S.wid); S.wid = null; } }
  // the own place, once before the start (at most 6 s); null = not allowed, not known or outside the map
  const wo = () => new Promise(r => { if (!navigator.geolocation || !window.isSecureContext) { r(null); return; } const z = setTimeout(() => r(null), 6000); navigator.geolocation.getCurrentPosition(p => { clearTimeout(z); const a = [p.coords.latitude, p.coords.longitude]; r(KQ.hoeheDrin(...a) ? a : null); }, () => { clearTimeout(z); r(null); }, {enableHighAccuracy: true, maximumAge: 60000, timeout: 5500}); });
  function wach(S, v) { try { if (v && !S.wl && navigator.wakeLock) navigator.wakeLock.request("screen").then(w => { if (KU.st !== S) { w.release(); return; } S.wl = w; w.addEventListener("release", () => { S.wl = null; }); }).catch(() => {}); if (!v && S.wl) { S.wl.release(); S.wl = null; } } catch (e) {} }
  function stehe(S, la, lo, gen) { if (!KQ.hoeheDrin(la, lo)) return; const d = Math.hypot((la - S.la) * 111195, (lo - S.lo) * 111195 * Math.cos(la * RAD)); if (S.da && d < Math.max(4, Math.min(25, (gen || 0) * 0.5))) return; KQ.hoeheAt(la, lo).then(g => { if (KU.st !== S || g == null) return; const neu = !S.gk; S.gk = true; if (!neu && S.da && d < 500) S.ziel = [la, lo, g]; else { S.la = la; S.lo = lo; S.g = g; S.ziel = null; feld(S).then(() => { if (KU.st === S) { umkreis(S); S.dirty = true; } }); } S.da = true; S.dirty = true; }); }
  function feld(S) { const P = [], r = 45000; for (let a = -1; a <= 1.01; a += 0.125) for (let b = -1; b <= 1.01; b += 0.125) P.push([S.la + a * r / 111195, S.lo + b * r / 111195 / Math.cos(S.la * RAD)]); const N = [], q = 1500; for (let a = -1; a <= 1; a += 0.5) for (let b = -1; b <= 1; b += 0.5) N.push([S.la + a * q / 111195, S.lo + b * q / 111195 / Math.cos(S.la * RAD)]);
    return Promise.all([KQ.hoeheFeld(P, 36), KQ.hoeheFeld(N, 9)]).then(([h, n]) => { const la = S.la, lo = S.lo, x = q / 111195 / Math.cos(la * RAD), y = q / 111195; S.hf = (a, b) => { if (Math.abs(a - la) < y && Math.abs(b - lo) < x) { const z = n(a, b); if (z != null) return z; } return h(a, b); }; }); }                // close by the fine heights, the coarse ones for the mountains far away
  // ---- start: opt = {lat, lon} for a fixed place (tests), else the own place, until it is known the middle of the map ----
  const BEDIEN = ["dragPan", "scrollZoom", "boxZoom", "dragRotate", "keyboard", "doubleClickZoom", "touchZoomRotate", "touchPitch"];
  KU.start = opt => { const map = window.KQMAP, host = document.getElementById("kq-map"); if (KU.an || !map || !host || window.KF && KF.an) return Promise.resolve(false); const frage = erlaubnis(); frage.catch(() => {}); KU.an = true; opt = opt || {}; const c = map.getCenter();
    const S = KU.st = {map, host, la: opt.lat || c.lat, lo: opt.lon || c.lng, fest: !!opt.lat, g: 0, h: 120, ht: 120, yaw: map.getBearing() * RAD, pit: -10 * RAD, fov: 55, max: opt.max || 175, fin: +lies("mw-um-nord", 0) || 0, nord: 0, gyro: false, nah: [], hf: () => null}, box = S.box = el("div", "laden"); box.id = "ku";
    S.nbox = el("div", "f"); S.nbox.id = "ku-n"; S.hi = el("canvas", "f"); S.hi.id = "ku-h"; S.pf = el("div", "k f"); S.pf.id = "ku-p"; S.pf.hidden = true; const ab_ = el("button", "f", T("Align")); ab_.type = "button"; ab_.id = "ku-a"; ab_.onclick = () => richten(S, true); const zb = el("div", "k f"); zb.id = "ku-z"; S.zt = el("div"); const zj = el("button", "", T("That is right")), zn = el("button", "", T("Cancel")); zj.type = zn.type = "button"; zj.id = "ku-j"; zj.onclick = () => { schreib("mw-um-nord", S.fin.toFixed(4)); richten(S, false); hinweis(S, T("Direction saved")); }; zn.onclick = () => { S.yaw = wrap(S.yaw - S.fin + S.finv); S.fin = S.finv; schreib("mw-um-nord", S.fin.toFixed(4)); richten(S, false); }; zb.append(S.zt, zj, zn); const k = el("div", "k f"); k.id = "ku-k"; S.cv = el("canvas"); k.append(S.cv); const x = el("button"); x.type = "button"; x.id = "ku-x"; x.title = T("Close"); x.setAttribute("aria-label", T("Close")); x.append(kreuz()); x.onclick = () => KU.ende();
    S.i = el("div", "k f"); S.i.id = "ku-i"; S.i.append(el("b"), el("div")); S.gb = el("button", "f"); S.gb.type = "button"; S.gb.id = "ku-g"; S.gb.onclick = () => gyro(S, !S.gyro);
    const r = S.r = el("div", "k f"); r.id = "ku-r"; r.tabIndex = 0; r.setAttribute("role", "slider"); r.setAttribute("aria-label", T("Height above ground")); r.setAttribute("aria-orientation", "vertical"); r.setAttribute("aria-valuemin", HMIN); r.setAttribute("aria-valuemax", HMAX); S.kn = el("div", "kn"); S.wt = el("div", "w"); const o = el("div", "n", HMAX + " m"), u = el("div", "n", HMIN + " m"); o.style.top = 0; u.style.bottom = 0; r.append(el("div", "s"), o, u, S.kn, S.wt);
    const zieh = e => { const b = r.getBoundingClientRect(); const t = 1 - (e.clientY - b.top - 26) / (b.height - 52); S.ht = t > 0.98 ? HMAX : t < 0.02 ? HMIN : rund(KU.hoehe(t)); knopf(S); S.dirty = true; }; r.onpointerdown = e => { e.stopPropagation(); try { r.setPointerCapture(e.pointerId); } catch (q) {} r.onpointermove = zieh; zieh(e); }; r.onpointerup = r.onpointercancel = () => { r.onpointermove = null; };
    r.onkeydown = e => { const d = {ArrowUp: 0.03, ArrowRight: 0.03, ArrowDown: -0.03, ArrowLeft: -0.03, PageUp: 0.15, PageDown: -0.15}[e.key]; if (!d) return; e.preventDefault(); e.stopPropagation(); S.ht = klemm(rund(KU.hoehe(KU.regler(S.ht) + d)) + (d > 0 && S.ht < 20 ? 1 : 0), HMIN, HMAX); knopf(S); S.dirty = true; };
    S.w = el("div", "k", T("Loading the view …")); S.w.id = "ku-w"; box.append(S.hi, S.nbox, k, S.pf, ab_, zb, S.i, S.gb, r, x, S.w); gy(S);
    // fingers: one = the direction (corrects the compass while the phone steers), two = zoom
    const Z = new Map(); let ab = 0; const weit = () => { const [p, q] = [...Z.values()]; return Math.hypot(p[0] - q[0], p[1] - q[1]); };
    box.onpointerdown = e => { if (e.target.closest("button")) return; try { box.setPointerCapture(e.pointerId); } catch (q) {} Z.set(e.pointerId, [e.clientX, e.clientY]); if (Z.size === 2) ab = weit(); };
    box.onpointermove = e => { const p = Z.get(e.pointerId); if (!p) return; const dx = e.clientX - p[0], dy = e.clientY - p[1]; Z.set(e.pointerId, [e.clientX, e.clientY]); if (Z.size === 2) { const d = weit(); if (ab > 0 && d > 0) { S.fov = klemm(S.fov * ab / d, 12, 75); map.setVerticalFieldOfView(S.fov); } ab = d; S.dirty = true; return; } if (Z.size > 1) return;
      const w = 2 * Math.tan(S.fov * RAD / 2) / S.H, y = dx * w; if (S.gyro && S.roh) { S.fin = wrap(S.fin - y); S.yaw = wrap(S.yaw - y); } else { S.yaw = wrap(S.yaw - y); S.pit = klemm(S.pit + dy * w, -89 * RAD, (S.max - 90) * RAD); } S.dirty = true; };
    box.onpointerup = box.onpointercancel = e => { if (Z.delete(e.pointerId) && S.gyro) schreib("mw-um-nord", S.fin.toFixed(4)); ab = 0; };
    box.onwheel = e => { e.preventDefault(); S.fov = klemm(S.fov * (e.deltaY > 0 ? 1.1 : 1 / 1.1), 12, 75); map.setVerticalFieldOfView(S.fov); S.dirty = true; };
    S.key = e => { if (e.key === "Escape") KU.ende(); }; document.addEventListener("keydown", S.key);
    S.gross = () => { const v = map.getCanvas(); S.W = v.clientWidth; S.H = v.clientHeight; box.classList.toggle("flach", S.H < 340); box.classList.toggle("quer", S.W > S.H && S.H < 420); breit(S); knopf(S); S.dirty = true; S.tw = 0; }; map.on("resize", S.gross);
    S.weg = () => { if (document.hidden) { sensor(S, false); ort(S, false); wach(S, false); } else { wach(S, true);  if (S.gyro) sensor(S, true); ort(S, true); } }; document.addEventListener("visibilitychange", S.weg);
    // what comes back afterwards
    const sym = map.getStyle().layers.filter(l => (l.type === "symbol" || /^wc-/.test(l.id)) && map.getLayoutProperty(l.id, "visibility") !== "none").map(l => l.id), t = map.getTerrain();
    S.alt = {c, z: map.getZoom(), b: map.getBearing(), p: map.getPitch(), mp: map.getMaxPitch(), pr: map.getPixelRatio(), fov: map.getVerticalFieldOfView(), t: t && {source: t.source, exaggeration: t.exaggeration}, d3: !!t, bed: BEDIEN.filter(q => map[q] && map[q].isEnabled()), sym, kl: map.getCenterClampedToGround()};
    S.stil = () => { if (KU.st !== S || !map.isStyleLoaded() || !S.oben) return; const t = map.getTerrain(); if (t && t.exaggeration === 1) return; K3.gelaende(true); const q = map.getTerrain(); if (q) map.setTerrain({source: q.source, exaggeration: 1}); map.getStyle().layers.forEach(l => { if (l.type === "symbol" || /^wc-/.test(l.id)) map.setLayoutProperty(l.id, "visibility", "none"); }); S.dirty = true; }; map.on("styledata", S.stil);     // light / dark while looking around: a new style
    map.stop(); S.alt.bed.forEach(q => map[q].disable()); sym.forEach(q => map.setLayoutProperty(q, "visibility", "none")); host.classList.add("ku-an"); host.scrollIntoView({block: "center"}); host.appendChild(box); if (window.KT) { S.alt.busy = KT.busy; KT.busy = true; } S.gross();
    const da = () => KU.st === S, warte = ms => new Promise(q => setTimeout(q, ms));
    return (async () => { map.setMaxPitch(180); map.setCenterClampedToGround(false); map.setVerticalFieldOfView(S.fov); S.pr = Math.min(2, S.alt.pr); if (S.pr !== S.alt.pr) map.setPixelRatio(S.pr);
      // a missing relief tile (edge of the data) comes as 0 m, as in 639zzzzzzi
      const rq = map.getSource("relief"); if (rq && rq.setTiles && /\/karte\/t\//.test(rq.tiles[0]) && !/f=1/.test(rq.tiles[0])) rq.setTiles(rq.tiles.map(u => u + "?f=1"));
      for (let i = 0; i < 40 && !map.getTerrain(); i++) { K3.gelaende(true); await warte(100); if (!da()) return false; } const q = map.getTerrain(); if (q) map.setTerrain({source: q.source, exaggeration: 1});
      if (!S.fest) { S.w.textContent = T("Looking for your place …"); const p = await wo(); if (!da()) return false; if (p) { S.la = p[0]; S.lo = p[1]; S.da = true; } else S.ohne = true; S.w.textContent = T("Loading the view …"); }
      const [g, N] = await Promise.all([KQ.hoeheAt(S.la, S.lo), KU.liste(), feld(S)]); if (!da()) return false; S.namen = N; const z0 = g || S.hf(S.la, S.lo); S.gk = !!z0; S.g = z0 || 0; umkreis(S); kamera(S); for (let i = 0; i < 60 && !map.areTilesLoaded(); i++) { await warte(150); if (!da()) return false; }
      box.classList.remove("laden"); S.oben = true; S.w.textContent = ""; S.gross(); S.raf = requestAnimationFrame(z => bild(S, z)); gyro(S, true, frage); ort(S, true); wach(S, true); if (S.ohne) hinweis(S, T("Without your place: you stand in the middle of the map")); return true; })().catch(e => { if (window.console) console.warn("Umsehen", e); if (da()) S.w.textContent = "⚠ " + (e && e.message || e); return false; }); };
  let LI = null; KU.liste = () => LI || (LI = fetch("/karte/namen/" + KU.key + ".json").then(r => r.ok ? r.json() : []).catch(() => { LI = null; return []; }));
  KU.ende = () => { const S = KU.st; if (!S) return; const m = S.map, A = S.alt; KU.st = null; KU.an = false; cancelAnimationFrame(S.raf); S.gyro = false; sensor(S, false); ort(S, false); wach(S, false); clearTimeout(S.hw); m.off("styledata", S.stil); document.removeEventListener("keydown", S.key); document.removeEventListener("visibilitychange", S.weg); m.off("resize", S.gross); S.box.remove(); S.host.classList.remove("ku-an");
    if (S.pr && S.pr !== A.pr) m.setPixelRatio(A.pr); m.setVerticalFieldOfView(A.fov); m.setCenterClampedToGround(A.kl); if (A.d3) m.setTerrain(A.t); else if (window.K3) K3.gelaende(false); m.jumpTo({center: A.c, zoom: A.z, bearing: A.b, pitch: A.p, roll: 0}); m.setMaxPitch(A.mp);
    A.bed.forEach(k => m[k].enable()); A.sym.forEach(k => { if (m.getLayer(k)) m.setLayoutProperty(k, "visibility", "visible"); }); if (window.KT) KT.busy = A.busy; };
  // ---- the button on the map: only in 3D, only on the map of Switzerland (the Bergtal is made up, nobody stands there) ----
  const auge = () => { const N = "http://www.w3.org/2000/svg", s = document.createElementNS(N, "svg"); s.setAttribute("viewBox", "0 0 24 24"); s.setAttribute("aria-hidden", "true"); ["M2 12s3.6-6.5 10-6.5S22 12 22 12s-3.6 6.5-10 6.5S2 12 2 12z", "M12 9a3 3 0 1 0 0 6 3 3 0 0 0 0-6z"].forEach(d => { const p = document.createElementNS(N, "path"); p.setAttribute("d", d); s.append(p); }); return s; };
  function knopfda() { const host = document.getElementById("kq-map"), m = window.KQMAP; if (!host || !m || !m.on) { setTimeout(knopfda, 400); return; } const b = el("button", "kbm-b"); b.type = "button"; b.id = "ku-b"; b.append(auge(), el("span", "", T("Look around"))); b.hidden = true; b.onclick = e => { e.stopPropagation(); KU.start(); }; host.append(b);
    const neu = () => { b.hidden = !(m.getTerrain && m.getTerrain()) || !!(window.BK && BK.mode === "berg") || !(window.KQ && KQ.hoeheFeld && window.K3 && !K3.host); b.lastChild.textContent = T("Look around"); }; KU.neu = neu; m.on("terrain", neu); m.on("styledata", neu); document.addEventListener("kq-ansicht", neu); neu();
    if (new URLSearchParams(location.search).get("umsehen")) { host.scrollIntoView({block: "center"}); if (b.hidden && window.K3 && K3.set && !(window.BK && BK.mode === "berg")) { let da = false; const an = () => { if (!da) { da = true; K3.set(true); } }; if (m.loaded()) an(); else ["load", "idle"].forEach(q => m.once(q, an)); }       // («load» comes once and may be over already while tiles still load: then «idle»)
      } }                       // /karte?welt=ch&umsehen=1: 3D on, the button is there (the sensor needs the tap)
  if (document.addEventListener) document.addEventListener("DOMContentLoaded", knopfda);
  KU.schau = (yaw, pit, h) => { const S = KU.st; if (!S) return; S.gyro = false; sensor(S, false); S.yaw = yaw * RAD; S.pit = pit * RAD; if (h) S.h = S.ht = h; knopf(S); sicht(S); kamera(S); kompass(S); werte(S); malHimmel(S); waehle(S); namen(S); };
})();
"""


def _pf_639zzzzzzj(html, active, page):                          # PAGE_FILTERS: only the big map /karte
    if "/*KQPAGE*/" in page and "window.KQ =" in html and "window.KU =" not in html:
        tx = {L_: {k: v[i_] for k, v in _HX_UM.items()} for i_, L_ in enumerate(("de", "fr", "it", "rm"))}
        js = UM_JS.replace("/*KUTX*/{}", json.dumps(tx, ensure_ascii=False).replace("</", "<\\/"), 1).replace('/*KUKEY*/""', json.dumps(ku_key()), 1)
        html = html.replace("</head>", "<style>" + UM_CSS + "</style><script>" + js + "</script></head>", 1)
    return html


PAGE_FILTERS.append(_pf_639zzzzzzj)

_HELP_UM = {
    "de": ("👁 Umsehen mit dem Handy", "(Mehr → 🗺 Karte, Ebenen-Knopf, «3D», dann «Umsehen»; auch im Vollbild): Du stehst auf der 3D-Karte an deinem Standort. Handy drehen = Richtung, neigen = Blick hoch oder runter. Rechts der Regler für die Höhe über Boden (2 bis 1000 m), zwei Finger zoomen. Gipfel zeigen Name, Höhe und Entfernung, oben läuft der Kompass mit. Am Himmel stehen Sonne und Mond, die gelbe Linie ist die Bahn der Sonne von heute mit den Uhrzeiten. Stimmt die Richtung nicht: «Ausrichten», Handy auf Sonne oder Mond richten, seitlich schieben, bis sie im Ring stehen, «Stimmt». Nicht direkt in die Sonne schauen. Bewegungssensor und Standort gehen nur über den verschlüsselten Zugang (Tailscale / https). Der Standort bleibt im Browser. Ohne Standort stehst du in der Mitte der Karte. Die Berge sind hier in echter Höhe gezeichnet, nicht überhöht. Nur auf der Schweizer Karte."),
    "en": ("👁 Look around with the phone", "(More → 🗺 Map, layers button, “3D”, then “Look around”; also in full screen): you stand on the 3D map where you are. Turn the phone = direction, tilt it = look up or down. On the right the slider for the height above ground (2 to 1000 m), two fingers zoom. Peaks show name, height and distance, the compass runs along at the top. Sun and moon are in the sky, the yellow line is today’s path of the sun with the hours. If the direction is wrong: “Align”, point the phone at the sun or the moon, push sideways until they are in the ring, “That is right”. Do not look straight into the sun. Motion sensor and place only work over the encrypted access (Tailscale / https). The place stays in the browser. Without it you stand in the middle of the map. The mountains are drawn in their real height here. Only on the map of Switzerland."),
    "fr": ("👁 Regarder autour avec le téléphone", "(Plus → 🗺 Carte, bouton des couches, « 3D », puis « Regarder autour » ; aussi en plein écran) : tu te trouves sur la carte 3D à ta position. Tourner le téléphone = direction, l’incliner = regarder en haut ou en bas. À droite le curseur de la hauteur au-dessus du sol (2 à 1000 m), deux doigts pour zoomer. Les sommets montrent nom, altitude et distance, la boussole suit en haut. Le soleil et la lune sont dans le ciel, la ligne jaune est la course du soleil d’aujourd’hui avec les heures. Si la direction n’est pas juste : « Aligner », diriger le téléphone vers le soleil ou la lune, glisser de côté jusqu’à ce qu’ils soient dans l’anneau, « C’est juste ». Ne pas regarder le soleil en face. Le capteur de mouvement et la position ne fonctionnent que par l’accès chiffré (Tailscale / https). La position reste dans le navigateur. Sans position, tu es au milieu de la carte. Les montagnes ont ici leur vraie hauteur. Seulement sur la carte de la Suisse."),
    "it": ("👁 Guardarsi intorno con il telefono", "(Altro → 🗺 Mappa, pulsante dei livelli, «3D», poi «Guardarsi intorno»; anche a schermo intero): sei sulla mappa 3D nella tua posizione. Girare il telefono = direzione, inclinarlo = guardare in alto o in basso. A destra il cursore dell’altezza dal suolo (da 2 a 1000 m), due dita per lo zoom. Le cime mostrano nome, quota e distanza, in alto scorre la bussola. In cielo ci sono sole e luna, la linea gialla è il percorso del sole di oggi con le ore. Se la direzione non è giusta: «Allineare», puntare il telefono verso il sole o la luna, trascinare di lato finché sono nell’anello, «È giusto». Non guardare direttamente il sole. Il sensore di movimento e la posizione funzionano solo tramite l’accesso cifrato (Tailscale / https). La posizione resta nel browser. Senza posizione sei al centro della mappa. Qui le montagne hanno la loro vera altezza. Solo sulla mappa della Svizzera."),
    "rm": ("👁 Guardar enturn cun il telefonin", "(Dapli → 🗺 Charta, buttun dals nivels, «3D», lura «Guardar enturn»; er en il maletg entir): ti stas sin la charta 3D a tia posiziun. Volver il telefonin = direcziun, inclinar = guardar ensi u engiu. A dretga il regulatur per l’autezza sur il terren (2 fin 1000 m), dus dets per zoomar. Ils pizs mussan num, autezza e distanza, sura curra la busla. Al tschiel stattan il sulegl e la glina, la lingia melna è il viadi dal sulegl d’oz cun las uras. Sche la direcziun na constat betg: «Drizzar», drizzar il telefonin vers il sulegl u la glina, stumplar da la vart fin ch’els èn en l’anè, «Constat». Betg guardar directamain en il sulegl. Il sensor da moviment e la posiziun funcziunan mo sur l’access criptà (Tailscale / https). La posiziun resta en il navigatur. Senza posiziun stas ti entamez la charta. Las muntognas han qua lur vaira autezza. Mo sin la charta da la Svizra."),
}


def _help_um(doc, lang):
    h_, x_ = _HELP_UM[lang]
    anchor = _HELP_K3[lang][0]
    if h_ in doc or anchor not in doc:
        return doc
    from html import escape as _e
    i = doc.find("</li>", doc.find(anchor))
    return doc if i < 0 else doc[:i + 5] + f"<li><b>{h_}</b> {_e(x_, quote=False)}</li>" + doc[i + 5:]


_hp_en_um = HELP_PAGE.find('<div lang="en">')
if _hp_en_um > 0:
    HELP_PAGE = _help_um(HELP_PAGE[:_hp_en_um], "de") + _help_um(HELP_PAGE[_hp_en_um:], "en")
for _L in ("fr", "it", "rm"):
    if HELP_X.get(_L):
        HELP_X[_L] = _help_um(HELP_X[_L], _L)
WEB_UI_LOCAL.update({"mw-um-nord", "mw-um-tipp"})                # the compass of this phone: per device


def umsehen_selftest():
    assert all(len(v) == 4 and all(v) and "ß" not in v[0] for v in _HX_UM.values())
    pg = kq_page()
    assert pg.count("window.KU =") == 1 and "/*KUTX*/" not in pg and "/*KUKEY*/" not in pg and ku_key() in pg
    assert "innerHTML" not in UM_JS and "/api/" not in UM_JS and UM_JS.count("fetch(") == 1, "the place never leaves the browser"
    assert role_allows("view", "/karte/namen/" + ku_key() + ".json", "GET", {}, []), "every logged-in user"
    assert _HELP_UM["de"][0] in HELP_PAGE and _HELP_UM["en"][0] in HELP_PAGE and all(_HELP_UM[L_][0] in HELP_X[L_] for L_ in ("fr", "it", "rm") if HELP_X.get(L_))
    return "texts, page, rights, manual, the place stays in the browser"


SELFTEST_EXTRA.append(("Map: look around with the phone (639zzzzzzj)", umsehen_selftest))
