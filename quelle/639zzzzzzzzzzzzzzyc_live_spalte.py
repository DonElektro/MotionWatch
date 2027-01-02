#@ MoveEye – Teil 639zzzzzzzzzzzzzzyc: «Livebild als Spalte» (Besitzer 30.12.2026, Freigabe moveeye-9, Teil B, nur Webseite) – neben Favoriten, Schutz, Verlauf, Einstellungen und Mehr läuft ein kleines Livebild mit: links, mit ⇄ rechts, mit ✕ weg (Knopf «Livebild» unten holt es zurück), pro Gerät gemerkt; Tippen öffnet «Live»; roter Rahmen bei einer Person; schmales Fenster = kleines Bild in der Ecke, Handy = keines.
#@ Thema: web, programm
#@ Einstieg: _pf_ls() (PAGE_FILTERS), ls_da() (auf welcher Seite, für wen), LS_JS (window.MWLS: stand, setz, pruef), LS_CSS, ls_bild() / _ls_routes() (ROUTE_HOOKS: GET /cam_snap/spalte)
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/live_spalte_test.py, ls_selftest
#@ Entscheide: Plan moveeye-9, Teil B (Besitzer 30.12.2026): «Links, mit ⇄ nach rechts, mit ✕ weg. Jedes Gerät merkt es sich. Tippen öffnet Live.» Dabei: Favoriten, Schutz, Verlauf,
#@   Einstellungen, Mehr; ohne: Live, Simulator, Zonen, Platz einrichten, Kameras, Spielecke; Gäste nur mit dem Recht «live»; klein, 2 Bilder pro Sekunde, nur solange sichtbar;
#@   das Pi-Fenster bleibt, wie es ist
# ----------------------------------------------------------------------------
# Wie es geht:
#   * Eigene kleine Karte #ls statt #pip (530): #pip verschiebt das grosse <img id=video> (voller MJPEG-Strom) und gibt es nur auf Seiten mit diesem Bild. Weiterverwendet
#     wird keepStream (510: Einzelbilder, Pause bei document.hidden, neu verbinden) mit der neuen Option onresp (liest den Kopf X-Persons der Antwort – keine zweite Abfrage).
#   * /cam_snap/spalte: LS_W Punkte breit, höchstens alle LS_EVERY s neu gerechnet, EIN Bild für alle Zuschauer; der volle Strom läuft dafür nicht (web_viewers bleibt).
#     Das Recht kommt über «/cam_snap/» (PERM_GET["live"], 040); wer es nicht hat, bekommt die Karte gar nicht erst in die Seite.
#   * Spalte ab 1000 Punkten Fensterbreite (html.ls-l / .ls-r: body rückt ein, die Kopfzeile bleibt ganz breit, 639zzzzx rechnet seinen Rand ab dem Fenster .fx-seite),
#     darunter Ecke; Handy = kürzere Bildschirmseite unter 600.
#   * Verdeckt etwas das Bild (Fenster, Dialog, Video), holt es keine Bilder und heisst nicht «LIVE» (jede Sekunde mit elementFromPoint geprüft).
#   * Gemerkt: localStorage «mw-livespalte» = l | r | l0 | r0 (Seite, 0 = weg), WEB_UI_LOCAL = nicht auf andere Geräte kopiert.
# ----------------------------------------------------------------------------
LS_PY = r'''
_HX_LS = {   # English (key): Deutsch, Français, Italiano, Rumantsch
    "Live picture beside": ("Livebild", "Image en direct", "Immagine live", "Maletg live"),
    "Open Live": ("Live öffnen", "Ouvrir Live", "Apri Live", "Avrir Live"),
    "Live picture to the other side": ("Livebild auf die andere Seite", "Image en direct de l’autre côté", "Immagine live sull’altro lato", "Maletg live sin l’autra vart"),
    "Hide the live picture": ("Livebild ausblenden", "Masquer l’image en direct", "Nascondi l’immagine live", "Zuppentar il maletg live"),
    "Show the live picture": ("Livebild einblenden", "Afficher l’image en direct", "Mostra l’immagine live", "Mussar il maletg live"),
    "No live picture right now": ("Gerade kein Livebild", "Pas d’image en direct", "Nessuna immagine live", "Actualmain nagin maletg live"),
    "Person in the picture": ("Person im Bild", "Personne à l’image", "Persona nell’immagine", "Persuna en il maletg"),
}
hx_register(_HX_LS)
WEB_UI_LOCAL.add("mw-livespalte")                             # per device: the tablet may want another side than the PC
LS_W, LS_Q, LS_EVERY = 480, 55, 0.5                            # px width, JPEG quality, s between two pictures
LS_NOW = {"t": 0.0, "jpg": None, "n": 0}
LS_LOCK = threading.Lock()


def ls_bild():
    """the small live picture as JPEG or None - at most one new one per LS_EVERY, the same for every viewer"""
    w = WATCH_REF.get("w")
    f = getattr(w, "frame_out", None) if w is not None else None
    if f is None:
        return None
    with LS_LOCK:
        now = time.monotonic()
        if LS_NOW["jpg"] is None or now - LS_NOW["t"] >= LS_EVERY * 0.9:
            ok, buf = cv2.imencode(".jpg", kw_small(f, min(LS_W, f.shape[1])), [cv2.IMWRITE_JPEG_QUALITY, LS_Q])
            if not ok:
                return None
            LS_NOW.update(t=now, jpg=buf.tobytes(), n=LS_NOW["n"] + 1)
        return LS_NOW["jpg"]


def _ls_routes(app, reply, body):
    from flask import Response

    @app.route("/cam_snap/spalte")                             # (the right: PERM_GET["live"] has «/cam_snap/»)
    def cam_snap_spalte():
        jpg = ls_bild()
        if not jpg:
            return Response(status=204, headers={"Cache-Control": "no-store"})      # no picture yet: nothing wrong, so no error in the console (503 did that)
        return Response(jpg, mimetype="image/jpeg", headers={"Cache-Control": "no-store", "X-Persons": str(int(STATE.get("persons") or 0))})


ROUTE_HOOKS.append(_ls_routes)

LS_CSS = r"""<style id="ls-css">
/* 639zzzzzzzzzzzzzzyc: the small live picture beside the menus */
:root{--ls-w:clamp(264px,25vw,380px)}
#ls,#ls-auf{position:fixed;z-index:31;box-sizing:border-box;-webkit-tap-highlight-color:transparent}#ls[hidden],#ls-auf[hidden]{display:none!important}
#ls[data-m=spalte]{top:calc(var(--ls-top,64px) + 12px);width:calc(var(--ls-w) - 14px)}
#ls[data-m=ecke]{bottom:calc(env(safe-area-inset-bottom,0px) + 12px);width:min(40vw,280px);box-shadow:0 8px 26px rgba(0,0,0,.5);border-radius:14px}
#ls[data-s=l]{left:calc(env(safe-area-inset-left,0px) + 12px)}#ls[data-s=r]{right:calc(env(safe-area-inset-right,0px) + 12px)}
#ls .ls-k{border:1px solid var(--line);border-radius:14px;overflow:hidden;background:var(--panel);color:var(--txt)}
#ls .ls-b{display:flex;align-items:center;padding:0 2px 0 12px;height:44px}
#ls .ls-l{flex:1;font:700 13px/1 system-ui,sans-serif;letter-spacing:.04em;white-space:nowrap}#ls .ls-l i{font-style:normal;color:var(--grn)}
#ls button:not(#_){flex:none;width:44px;height:44px;min-width:0;min-height:44px;margin:0;padding:0;border:0;border-radius:10px;background:none;box-shadow:none;color:var(--txt)!important;font:400 20px/44px system-ui,sans-serif;cursor:pointer}
#ls a{display:flex;align-items:center;justify-content:center;position:relative;min-height:120px;background:#000;color:#aab4c0;text-decoration:none;cursor:pointer}
#ls img{display:block;width:100%;height:auto;max-height:calc(100vh - var(--ls-top,64px) - 90px);object-fit:contain;pointer-events:none}#ls[data-m=ecke] img{max-height:42vh}
#ls a::after{content:none;padding:12px;font-size:14px;text-align:center}
#ls.ls-weg img,#ls.ls-neu img{visibility:hidden;position:absolute}#ls.ls-weg a::after{content:attr(data-weg)}
#ls:is(.ls-weg,.ls-neu,.ls-halt) .ls-l i{color:var(--mut)}#ls.ls-halt img{opacity:.35}#ls.ls-halt .ls-l{visibility:hidden}
#ls.ls-rot .ls-k{border-color:var(--red);box-shadow:0 0 0 3px var(--red)}#ls.ls-rot .ls-l i{color:var(--red)}
#ls :is(a,button):focus-visible{outline:3px solid var(--acc);outline-offset:-3px}
#ls-auf:not(#_){bottom:calc(env(safe-area-inset-bottom,0px) + 12px);width:auto;min-height:44px;margin:0;padding:0 16px;border:1px solid var(--line);border-radius:22px;background:var(--panel);color:var(--txt);font:600 15px/1 system-ui,sans-serif;box-shadow:0 4px 16px rgba(0,0,0,.35);cursor:pointer}
#ls-auf[data-s=l]{left:calc(env(safe-area-inset-left,0px) + 12px)}#ls-auf[data-s=r]{right:calc(env(safe-area-inset-right,0px) + 12px)}
@media screen{
html.ls-l body{padding-left:var(--ls-w)}html.ls-r body{padding-right:var(--ls-w)}
html.ls-l body>header{margin-left:calc(-1*var(--ls-w))}html.ls-r body>header{margin-right:calc(-1*var(--ls-w))}
html.ls-l .fx-win.fx-seite{left:var(--ls-w)}html.ls-r .fx-win.fx-seite{right:var(--ls-w)}
/* corner picture / the button to bring it back: the end of the page can be scrolled above it */
html.ls-u body>main{padding-bottom:calc(var(--ls-h,44px) + 28px)}html.ls-u .fx-win.fx-seite:not(.fx-fr){padding-bottom:calc(var(--ls-h,44px) + 28px)}
}
@media print{#ls,#ls-auf{display:none!important}}
</style>"""

LS_JS = r"""<script id="ls-js">
(function () {                                             // 639zzzzzzzzzzzzzzyc: the live picture beside the menus
  if (window.MWLS) return;
  const TX = /*LSTX*/{}, EVERY = /*LSE*/500, D = document, R = D.documentElement, KEY = "mw-livespalte";
  const OHNE = /^\/(sim|zones|place|cams|party|play)(\/|$)/;   // pages of «Mehr» that open in a frame here but have (or need) no live picture beside them
  const L = () => { try { return (typeof LANG !== "undefined" && LANG) || R.lang || "de"; } catch (e) { return "de"; } };
  const tr = k => (TX[L()] || {})[k] || (TX.en || {})[k] || k;
  const E = (tag, cls, tx) => { const e = D.createElement(tag); if (cls) e.className = cls; if (tx != null) e.textContent = tx; return e; };
  let S = {s: "l", an: true}, m0 = null, K = null, rot = 0, spr = "";
  const lies = () => { let v = ""; try { v = localStorage.getItem(KEY) || ""; } catch (e) {} const m = /^([lr])(0?)$/.exec(v); S = {s: m ? m[1] : "l", an: !(m && m[2])}; };
  const setz = o => { Object.assign(S, o); try { localStorage.setItem(KEY, S.s + (S.an ? "" : "0")); } catch (e) {} malen(); };
  const art = () => (Math.min(screen.width, screen.height) < 600 ? "" : innerWidth >= 1000 ? "spalte" : "ecke");    // "" = a phone
  const ohne = () => { const f = D.querySelector("#fx-frame iframe"); if (!f) return false; let p = ""; try { p = f.contentWindow.location.pathname; } catch (e) {}
    if (!/^\//.test(p)) try { p = new URL(f.src, location.href).pathname; } catch (e) {} return OHNE.test(p); };
  const box = E("aside"), karte = E("div", "ls-k"), bar = E("div", "ls-b"), lab = E("span", "ls-l"), seite = E("button", "", "⇄"), zu = E("button", "", "✕"), a = E("a"), img = E("img"), auf = E("button");
  box.id = "ls"; box.hidden = true; box.className = "ls-neu"; lab.append(E("i", "", "●"), " LIVE"); seite.type = zu.type = auf.type = "button"; seite.id = "ls-seite"; zu.id = "ls-zu"; a.id = "ls-bild"; a.href = "/";
  img.alt = ""; img.draggable = false; img.dataset.hold = "1"; auf.id = "ls-auf"; auf.hidden = true; a.append(img); bar.append(lab, seite, zu); karte.append(bar, a); box.append(karte);
  function texte() { spr = L(); const n = tr("Live picture beside"); box.setAttribute("aria-label", n); auf.textContent = "📷 " + n; a.dataset.weg = tr("No live picture right now");
    [[seite, "Live picture to the other side"], [zu, "Hide the live picture"], [auf, "Show the live picture"]].forEach(x => { x[0].title = tr(x[1]); x[0].setAttribute("aria-label", x[0].title); }); person(); }
  function person() { const on = rot > 0; box.classList.toggle("ls-rot", on); a.title = tr("Open Live"); a.setAttribute("aria-label", tr("Open Live") + (on ? " – " + tr("Person in the picture") : "")); }
  function kopf() { const h = D.querySelector("body>header"), v = Math.max(0, Math.round(h ? h.getBoundingClientRect().bottom : 0)) + "px"; if (R.style.getPropertyValue("--ls-top") !== v) R.style.setProperty("--ls-top", v); }
  function malen() {
    const m = ohne() ? "" : art(), da = !!m && S.an, k = [m, S.s, S.an].join();
    if (k !== m0) { m0 = k; box.dataset.m = m; box.dataset.s = auf.dataset.s = S.s; box.hidden = !da; auf.hidden = !m || S.an;
      const sp = da && m === "spalte"; R.classList.toggle("ls-l", sp && S.s === "l"); R.classList.toggle("ls-r", sp && S.s === "r"); R.classList.toggle("ls-u", !!m && !sp);
      hoch(); kopf(); dispatchEvent(new Event("resize")); }     // (the open page measures its edge anew, 639zzzzx)
    pruef(); }
  function hoch() { const e = box.hidden ? auf : box; if (e.offsetHeight) R.style.setProperty("--ls-h", e.offsetHeight + "px"); }
  // pictures only while they can be seen: not hidden, not below a window / dialog / video
  function pruef() { let zeigt = !box.hidden && !D.hidden; if (zeigt) { const r = a.getBoundingClientRect(), e = D.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); zeigt = !!e && a.contains(e); }
    const alt = img.dataset.hold !== "1"; box.classList.toggle("ls-halt", !zeigt); if (alt === zeigt) return; if (zeigt) delete img.dataset.hold; else { img.dataset.hold = "1"; rot = 0; person(); }
    if (K) K.restart(); else if (zeigt && typeof keepStream === "function") K = keepStream(img, {snap: "/cam_snap/spalte", every: EVERY, onlost: weg, onresp: antwort}); }
  function weg(on) { box.classList.toggle("ls-weg", on); if (on && rot) { rot = 0; person(); } }
  function antwort(r) { if (r.status === 204) return; box.classList.remove("ls-neu"); const n = +(r.headers.get("X-Persons") || 0), t0 = Date.now(), war = rot > 0; if (n > 0) rot = t0; else if (rot && t0 - rot > 1500) rot = 0; if (war !== rot > 0) person(); }
  seite.onclick = () => setz({s: S.s === "l" ? "r" : "l"}); zu.onclick = () => { setz({an: false}); auf.focus({preventScroll: true}); }; auf.onclick = () => { setz({an: true}); zu.focus({preventScroll: true}); };
  function start() { lies(); D.body.append(box, auf); texte(); malen();
    const h = D.querySelector("body>header"); if (window.ResizeObserver) { const o = new ResizeObserver(() => { kopf(); hoch(); }); if (h) o.observe(h, {box: "border-box"}); o.observe(box); }
    addEventListener("scroll", kopf, {passive: true}); addEventListener("resize", () => { kopf(); malen(); }); addEventListener("storage", e => { if (e.key === KEY) { lies(); malen(); } });
    D.addEventListener("visibilitychange", pruef); new MutationObserver(malen).observe(D.body, {attributes: true, attributeFilter: ["class"], childList: true});
    setInterval(() => { if (D.hidden) return; if (L() !== spr) texte(); malen(); }, 1000); }
  window.MWLS = {setz, pruef: malen, stand: () => ({art: box.dataset.m, seite: S.s, an: S.an, zeigt: !box.hidden, holt: img.dataset.hold !== "1", bilder: K ? K.frames : 0, person: rot > 0})};
  if (D.readyState === "loading") D.addEventListener("DOMContentLoaded", start); else start();
})();
</script>"""


def ls_inject(out):
    if 'id="ls-js"' in out:
        return out
    tx = {L: {k: (k if L == "en" else DE[k] if L == "de" else TRX[L][k]) for k in _HX_LS} for L in ("de", "en", "fr", "it", "rm")}
    tx["en"]["Live picture beside"] = "Live picture"
    js = LS_JS.replace("/*LSTX*/{}", json.dumps(tx, ensure_ascii=False), 1).replace("/*LSE*/500", str(int(LS_EVERY * 1000)), 1)
    return out.replace("</head>", LS_CSS + js + "</head>", 1)


# the manual (HELP_PAGE 540 + HELP_X): one paragraph in the chapter «Schnellstart» (start), all 5 languages
_HELP_LS = {
    "de": "<b>Livebild daneben:</b> Auf iPad und PC läuft neben Favoriten, Schutz, Verlauf, Einstellungen und Mehr ein kleines Livebild mit. Antippen öffnet «Live», ⇄ schiebt es auf "
          "die andere Seite, ✕ blendet es aus; der Knopf «📷 Livebild» unten holt es zurück. Jedes Gerät merkt sich seine Wahl. Ein roter Rahmen heisst: Person im Bild. In "
          "einem schmalen Fenster steht es klein in der Ecke, auf dem Handy gar nicht.",
    "en": "<b>Live picture beside the menus:</b> on a tablet and a PC a small live picture runs beside Favourites, Protection, History, Settings and More. A tap opens «Live», ⇄ moves it to "
          "the other side, ✕ hides it; the button «📷 Live picture» at the bottom brings it back. Every device keeps its choice. A red frame means: person in the picture. In a "
          "narrow window it is small in the corner, on a phone it is not shown.",
    "fr": "<b>Image en direct à côté :</b> sur tablette et PC, une petite image en direct accompagne Favoris, Protection, Historique, Réglages et Plus. La toucher ouvre « Live », ⇄ la met "
          "de l’autre côté, ✕ la masque ; le bouton « 📷 Image en direct » en bas la ramène. Chaque appareil garde son choix. Un cadre rouge signifie : personne à l’image. "
          "Dans une fenêtre étroite, elle est petite dans le coin ; sur le téléphone, elle n’apparaît pas.",
    "it": "<b>Immagine live accanto:</b> su tablet e PC una piccola immagine live accompagna Preferiti, Protezione, Cronologia, Impostazioni e Altro. Toccandola si apre «Live», ⇄ la sposta "
          "sull’altro lato, ✕ la nasconde; il pulsante «📷 Immagine live» in basso la riporta. Ogni dispositivo ricorda la sua scelta. Una cornice rossa significa: persona "
          "nell’immagine. In una finestra stretta è piccola nell’angolo, sul telefono non appare.",
    "rm": "<b>Maletg live dasperas:</b> sin tablet e PC curra in pitschen maletg live dasper Favurits, Protecziun, Cronologia, Parameters e Dapli. Tutgar avra «Live», ⇄ al spusta sin "
          "l’autra vart, ✕ al zuppenta; il buttun «📷 Maletg live» giudim al porta enavos. Mintga apparat memorisescha sia tscherna. In rom cotschen vul dir: persuna en il "
          "maletg. En ina fanestra stretga è el pitschen en il chantun, sin il telefonin na cumpara el betg.",
}


def _help_ls(doc, lang):
    i = doc.find('<section id="start"')
    if i < 0 or 'id="start-ls"' in doc[i:]:
        return doc
    j = doc.find("</section>", i)
    return doc[:j] + '<p id="start-ls">' + _HELP_LS[lang] + "</p>" + doc[j:] if j > 0 else doc


_hp_en_ls = HELP_PAGE.find('<div lang="en">')
if _hp_en_ls > 0:
    HELP_PAGE = _help_ls(HELP_PAGE[:_hp_en_ls], "de") + _help_ls(HELP_PAGE[_hp_en_ls:], "en")
for _L in ("fr", "it", "rm"):
    if HELP_X.get(_L):
        HELP_X[_L] = _help_ls(HELP_X[_L], _L)


def ls_selftest():
    assert all(DE.get(k) and all(TRX[L].get(k) for L in ("fr", "it", "rm")) for k in _HX_LS), "639zzzzzzzzzzzzzzyc: a text is missing"
    assert role_allows("custom", "/cam_snap/spalte", "GET", {}, {"live"}) and not role_allows("custom", "/cam_snap/spalte", "GET", {}, {"rec", "arm", "settings"}), "639zzzzzzzzzzzzzzyc: the right «live»"
    for a, pg in (("settings", WEB_PAGE), ("protect", WEB_PAGE), ("more", MORE_PAGE), ("rec", REC_PAGE)):
        assert render_page(pg, a).count('id="ls-js"') == 1, "639zzzzzzzzzzzzzzyc: %s has the live picture" % a
    for a, pg in (("live", WEB_PAGE), ("zones", ZONES_PAGE), ("cams", CAMS_PAGE), ("sim", SIM_PAGE)):
        assert 'id="ls-js"' not in render_page(pg, a), "639zzzzzzzzzzzzzzyc: %s has none" % a
    assert "mw-livespalte" in WEB_UI_LOCAL and "opt.onresp" in KEEP_JS
    return "small live picture beside the menus: %d px, one every %.1f s for all viewers, right «live»" % (LS_W, LS_EVERY)


SELFTEST_EXTRA.append(("Live picture beside the menus (639zzzzzzzzzzzzzzyc)", ls_selftest))
'''
zd_exec(LS_PY and "\n" * 20 + LS_PY, "639zzzzzzzzzzzzzzyc_live_spalte.py")   # LS_PY starts on line 21: the line numbers are those of this file

LS_TABS = {"fav", "protect", "ln", "rec", "tl", "diary", "msgs", "log", "settings", "more", "help", "tools"}
LS_PFAD = re.compile(r"^/(fav|protect|lastnight|recordings|timeline|diary|messages|log|settings|more|help|tools)/?$")


def ls_da(active):
    """does this page get the live picture for this user? (outside a request, e.g. the self-test: only by the tab)"""
    if active not in LS_TABS:
        return False
    from flask import g, has_request_context, request
    if not has_request_context():
        return True
    if not LS_PFAD.match(request.path) or request.args.get("fenster"):      # a page of its own (/karte …) or the frame of a window
        return False
    perms = user_req_perms(g)                                 # None = the administrator
    return perms is None or "live" in perms


# PAGE_FILTERS (P8b), outside the ZIP literal; without the ZIP ls_inject is missing - the pages are as before
def _pf_ls(out, active, page):
    fn = globals().get("ls_inject")
    return fn(out) if fn is not None and "</head>" in out and ls_da(active) else out


PAGE_FILTERS.append(_pf_ls)
