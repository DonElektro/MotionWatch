#@ MoveEye – Teil 639zzzzzzzzzzzzzc: Zusatzkamera pausieren und umbenennen (Besitzer 19.12.2026, Auftrag «Kamera pausieren + umbenennen», Codewort) – auf jeder Karte einer Zusatzkamera in Einstellungen › Kameras (/cams) «⏸ Pause» / «▶ Weiter» neben «Drehen» und «Spiegeln» und «✎ Name»; pausiert = kein Stream, kein Datenverkehr, keine Bewegungserkennung, kein Alarm (die Kamera wird nicht geöffnet, 440 cams_on), das Bild grau mit «pausiert», die Kamera bleibt in der Liste; gespeichert pro Kamera (CFG cam_paused, cam_names), bleibt nach einem Neustart. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: programm, web
#@ Einstieg: cam_pause_set(), cam_name_set(), cam_pause_state(), _639zzzzzzzzzzzzzc_routes() (ROUTE_HOOKS: /api/campause GET / POST), CP_CAMS_JS (auf CAMS_PAGE)
#@ Überschreibt: –
#@ Startet: –
#@ Tests: cp_selftest
#@ Entscheide: Pause und Name pro Zusatzkamera, Pause bleibt nach Neustart, Hauptkamera nicht pausierbar (Schutz nie versehentlich blind) (Besitzer 19.12.2026, Codewort)
# ----------------------------------------------------------------------------
# Auftrag (Datei MoveEye_Auftrag_Kamera-Pause.md, Besitzer 19.12.2026, «Hier ins zweite Bündel so sei es»):
#   1 Pause-Knopf pro Kamera neben «Drehen» und «Spiegeln»: ⏸ Pause / ▶ Weiter
#   2 Bei Pause ist alles aus: kein Stream und kein Datenverkehr, keine Bewegungserkennung, kein Alarm für diese Kamera
#   3 Anzeige bei Pause: das Bild wird grau mit dem Hinweis «pausiert», die Kamera bleibt in der Liste
#   4 Die Pause bleibt auch nach einem Neustart (gespeichert pro Kamera)
#   5 Feld zum Umbenennen pro Kamera, damit statt «???» ein eigener Name steht
#   Plan (Codewort): nur Zusatzkameras pausierbar - die Hauptkamera nicht (der Schutz wäre sonst blind).
# ----------------------------------------------------------------------------
for _k, _v in (("cam_paused", []), ("cam_names", {})):
    CFG.setdefault(_k, type(_v)(_v)); DEFAULTS.setdefault(_k, type(_v)(_v))
APPKEY_DENY_KEYS.update({"cam_paused", "cam_names"}); LOCK_DENY_KEYS.update({"cam_paused", "cam_names"})
CP_NAME_MAX = 40

_HX_CP = {
    "Pause": ("Pause", "Pause", "Pausa", "Pausa"),
    "Continue": ("Weiter", "Reprendre", "Riprendi", "Cuntinuar"),
    "paused": ("pausiert", "en pause", "in pausa", "en pausa"),
    "Name": ("Name", "Nom", "Nome", "Num"),
    "Own name of this camera": ("Eigener Name dieser Kamera", "Nom propre de cette caméra", "Nome proprio di questa telecamera",
                                "Agen num da questa camera"),
    "Pause this camera: no picture, no detection, no alarm": ("Diese Kamera pausieren: kein Bild, keine Erkennung, kein Alarm",
                                                              "Mettre cette caméra en pause : pas d’image, pas de détection, pas d’alarme",
                                                              "Mettere in pausa questa telecamera: nessuna immagine, nessun rilevamento, nessun allarme",
                                                              "Metter questa camera en pausa: nagin maletg, nagina identificaziun, nagin alarm"),
    "Camera paused": ("Kamera pausiert", "Caméra en pause", "Telecamera in pausa", "Camera en pausa"),
    "Camera on again": ("Kamera wieder an", "Caméra de nouveau active", "Telecamera di nuovo attiva", "Camera puspè activa"),
    "Name saved": ("Name gespeichert", "Nom enregistré", "Nome salvato", "Num memorisà"),
    "the main camera cannot be paused": ("die Hauptkamera lässt sich nicht pausieren", "la caméra principale ne peut pas être mise en pause",
                                         "la telecamera principale non si può mettere in pausa", "la camera principala na po betg vegnir messa en pausa"),
    "name too long": ("Name zu lang", "nom trop long", "nome troppo lungo", "num memia lung"),
}
hx_register(_HX_CP)


def cam_pause_state():
    """the extra cameras with pause and own name (for /cams)"""
    paused = set(CFG.get("cam_paused") or [])
    names = CFG.get("cam_names") or {}
    return {"cams": [{"spec": s, "paused": s in paused, "name": str(names.get(s) or "")} for s in dict.fromkeys(CFG.get("extra_cams") or [])]}


def cam_pause_set(spec, on):
    """pause (True) / continue (False) one extra camera -> (ok, error); saved, takes effect at once (cams_apply)"""
    spec = str(spec or "")
    if spec in (str(CFG.get("source") or ""), str(STATE.get("source_id") or "")):
        return False, "the main camera cannot be paused"
    if spec not in (CFG.get("extra_cams") or []):
        return False, "unknown source"
    cur = [x for x in CFG.get("cam_paused") or [] if x != spec and x in (CFG.get("extra_cams") or [])]
    CFG["cam_paused"] = cur + ([spec] if on else [])
    save_settings()
    cams_apply()
    log_event("sys", f"Extra camera {'paused' if on else 'on again'}: {cam_name(spec)}")
    return True, ""


def cam_name_set(spec, name):
    """own name of a camera (empty = the name it brings) -> (ok, error)"""
    spec = str(spec or "")
    if spec not in (CFG.get("extra_cams") or []):
        return False, "unknown source"
    name = " ".join(str(name or "").split())
    if len(name) > CP_NAME_MAX:
        return False, "name too long"
    names = {k: v for k, v in (CFG.get("cam_names") or {}).items() if k in (CFG.get("extra_cams") or []) and k != spec}
    if name:
        names[spec] = name
    CFG["cam_names"] = names
    save_settings()
    log_event("sys", f"Extra camera renamed: {name or source_label(spec)}")
    return True, ""


def _639zzzzzzzzzzzzzc_routes(app, reply, body):              # + /api/campause (GET state, POST {spec, pause} / {spec, name}; administrator)
    from flask import request, g

    @app.route("/api/campause", methods=["GET", "POST"])
    def api_campause():
        d = body() if request.method == "POST" else {}
        L = norm_lang(request.args.get("lang") or d.get("lang") or CFG.get("lang"))
        if request.method == "POST":
            if getattr(g, "role", "admin") != "admin" or getattr(g, "appkey", None) or CFG.get("lock_on"):
                return reply({"ok": False, "error": tr("Only for the administrator", L)}, 403)
            if "pause" in d:
                ok, err = cam_pause_set(d.get("spec"), bool(d.get("pause")))
            elif "name" in d:
                ok, err = cam_name_set(d.get("spec"), d.get("name"))
            else:
                ok, err = False, "unknown action"
            if not ok:
                return reply({"ok": False, "error": tr(err, L)}, 400)
        return reply(dict(cam_pause_state(), ok=True))


ROUTE_HOOKS.append(_639zzzzzzzzzzzzzc_routes)

# ---- web: Einstellungen › Kameras (/cams) - «⏸ Pause» / «▶ Weiter» and «✎» on the card of every extra camera -------------------
CP_CAMS_JS = r"""
<style>
.cp-row{display:flex;flex-wrap:wrap;align-items:center;gap:6px;padding:0 12px 9px}
.cp-row button{padding:5px 10px;font-size:14px}
.cp-row input{flex:1;min-width:120px;font-size:16px}
.tile.cp-paused .vw img{filter:grayscale(1) brightness(.45)}
.tile.cp-paused .vw .ov{display:flex!important;align-items:center;justify-content:center;font-weight:700;color:#fff}
</style>
<script>
(function () {
  try { const D = /*CPDE*/{}; for (const k in D) if (!(k in I18N.de)) I18N.de[k] = D[k]; } catch (e) {}
  const T = x => (typeof t === "function" ? t(x) : x);
  const E = (tag, cls, text) => { const x = document.createElement(tag); if (cls) x.className = cls; if (text != null) x.textContent = text; return x; };
  const L = () => (typeof LANG !== "undefined" ? LANG : "en");
  let F = null, busy = false, at = 0;
  async function load(force) {
    if (busy || (!force && F && Date.now() - at < 5000)) return;
    busy = true;
    try { const j = await (await fetch("/api/campause?lang=" + L(), {cache: "no-store"})).json(); if (j && j.ok) { F = j; at = Date.now(); } } catch (e) {}
    busy = false;
  }
  const info = tile => F && (F.cams || []).find(c => c.spec === tile.dataset.id) || null;
  function paint(tile, row, c) {
    row._p.textContent = c.paused ? "▶ " + T("Continue") : "⏸ " + T("Pause");
    row._p.setAttribute("aria-pressed", c.paused ? "true" : "false");
    tile.classList.toggle("cp-paused", !!c.paused);
    const ov = tile.querySelector(".vw .ov"); if (ov && c.paused) ov.textContent = "⏸ " + T("paused");
    if (document.activeElement !== row._n) row._n.value = c.name || "";
  }
  async function send(tile, row, q) {
    row.querySelectorAll("button,input").forEach(b => b.disabled = true);
    const j = await post("/api/campause", Object.assign({lang: L()}, q));
    row.querySelectorAll("button,input").forEach(b => b.disabled = false);
    if (j && j.ok) { F = j; at = Date.now(); const c = info(tile); if (c) paint(tile, row, c);
      toast("✓ " + T("pause" in q ? (q.pause ? "Camera paused" : "Camera on again") : "Name saved"));
      if (typeof poll === "function") { try { SIG = ""; } catch (e) {} poll(); } }
    else toast("⚠ " + ((j && j.error) || "error"));
  }
  function decorate() {
    if (!F) return;
    document.querySelectorAll("#grid .tile").forEach(tile => {
      const c = info(tile); let row = tile.querySelector(".cp-row");
      if (!c) { if (row) row.remove(); tile.classList.remove("cp-paused"); return; }
      if (!row) {
        row = E("div", "cp-row");
        const p = E("button", "sec"); p.type = "button"; p.title = T("Pause this camera: no picture, no detection, no alarm");
        const n = E("input"); n.type = "text"; n.maxLength = 40; n.placeholder = "✎ " + T("Name"); n.setAttribute("aria-label", T("Own name of this camera"));
        p.onclick = () => { const x = info(tile); if (x) send(tile, row, {spec: x.spec, pause: !x.paused}); };
        n.onchange = () => { const x = info(tile); if (x) send(tile, row, {spec: x.spec, name: n.value}); };
        n.onkeydown = e => { if (e.key === "Enter") { e.preventDefault(); n.blur(); } };
        row._p = p; row._n = n; row.append(p, n);
        const after = tile.querySelector(".ct-row") || tile.querySelector(".th2"); if (after) after.after(row); else tile.appendChild(row);
      }
      paint(tile, row, c);
    });
  }
  async function tick() { if (document.hidden || !document.getElementById("grid")) return; await load(false); decorate(); }
  const g = document.getElementById("grid");
  if (g) new MutationObserver(() => { clearTimeout(tick._d); tick._d = setTimeout(() => { load(true).then(decorate); }, 150); }).observe(g, {childList: true});
  setInterval(tick, 1500); setTimeout(tick, 400);
})();
</script>
"""
CAMS_PAGE = CAMS_PAGE.replace("</body>", CP_CAMS_JS.replace("/*CPDE*/{}", json.dumps({k: v[0] for k, v in _HX_CP.items()}, ensure_ascii=False), 1)
                              + "</body>", 1)


# ---- manual (HELP_PAGE de / en, HELP_X fr / it / rm): section «Kamera & Servos», after «Bild drehen» -------------------------------
HELP_CP = {
    "de": '<p id="cp-help"><b>⏸ Zusatzkamera pausieren und umbenennen:</b> <i>Einstellungen → Kameras</i>, auf der Karte einer Zusatzkamera '
          '«⏸ Pause» / «▶ Weiter». Pausiert ist die Kamera ganz aus: kein Bild, kein Datenverkehr, keine Bewegungserkennung, kein Alarm. '
          'Sie bleibt grau mit «pausiert» in der Liste, auch nach einem Neustart. Im Feld «✎ Name» bekommt sie einen eigenen Namen '
          '(leer = der Name, den sie mitbringt; ohne Namen steht ihre Adresse). Die Hauptkamera lässt sich nicht pausieren.</p>',
    "en": '<p id="cp-help"><b>⏸ Pause and rename an extra camera:</b> <i>Settings → Cameras</i>, on the card of an extra camera '
          '«⏸ Pause» / «▶ Continue». A paused camera is fully off: no picture, no traffic, no motion detection, no alarm. It stays grey '
          'with «paused» in the list, also after a restart. «✎ Name» gives it an own name (empty = the name it brings; without a name its '
          'address is shown). The main camera cannot be paused.</p>',
    "fr": '<p id="cp-help"><b>⏸ Mettre en pause et renommer une caméra supplémentaire :</b> <i>Réglages → Caméras</i>, sur la carte d’une '
          'caméra supplémentaire «⏸ Pause» / «▶ Reprendre». En pause, la caméra est entièrement arrêtée : pas d’image, pas de trafic, pas de '
          'détection, pas d’alarme. Elle reste grise avec «en pause» dans la liste, même après un redémarrage. «✎ Nom» lui donne un nom propre '
          '(vide = son nom d’origine ; sans nom, son adresse). La caméra principale ne peut pas être mise en pause.</p>',
    "it": '<p id="cp-help"><b>⏸ Mettere in pausa e rinominare una telecamera aggiuntiva:</b> <i>Impostazioni → Telecamere</i>, sulla scheda '
          'di una telecamera aggiuntiva «⏸ Pausa» / «▶ Riprendi». In pausa la telecamera è del tutto spenta: nessuna immagine, nessun traffico, '
          'nessun rilevamento, nessun allarme. Resta grigia con «in pausa» nell’elenco, anche dopo un riavvio. «✎ Nome» le dà un nome proprio '
          '(vuoto = il nome che porta; senza nome il suo indirizzo). La telecamera principale non si può mettere in pausa.</p>',
    "rm": '<p id="cp-help"><b>⏸ Metter en pausa e renumnar ina camera supplementara:</b> <i>Parameters → Cameras</i>, sin la carta d’ina '
          'camera supplementara «⏸ Pausa» / «▶ Cuntinuar». En pausa è la camera dal tut deactivada: nagin maletg, nagin traffic, nagina '
          'identificaziun, nagin alarm. Ella resta grischa cun «en pausa» en la glista, er suenter ina reaviada. «✎ Num» la dat in agen num '
          '(vid = il num ch’ella porta; senza num sia adressa). La camera principala na po betg vegnir messa en pausa.</p>',
}


def _help_cp(doc, lang):
    i = doc.find('id="ct-help"')
    if i < 0 or 'id="cp-help"' in doc:
        return doc
    j = doc.find("</p>", i)
    return doc[:j + 4] + HELP_CP[lang] + doc[j + 4:] if j >= 0 else doc


_hp_en_cp = HELP_PAGE.find('<div lang="en">')
if _hp_en_cp > 0:
    HELP_PAGE = _help_cp(HELP_PAGE[:_hp_en_cp], "de") + _help_cp(HELP_PAGE[_hp_en_cp:], "en")
for _L in ("fr", "it", "rm"):
    if HELP_X.get(_L):
        HELP_X[_L] = _help_cp(HELP_X[_L], _L)


def cp_selftest():
    import copy
    old = {k: copy.deepcopy(CFG.get(k)) for k in ("extra_cams", "cam_paused", "cam_names", "source")}
    _apply, _save = globals()["cams_apply"], globals()["save_settings"]
    try:
        globals()["cams_apply"] = lambda *a, **k: None
        globals()["save_settings"] = lambda *a, **k: None
        CFG.update(extra_cams=["url:http://x.invalid/cam.mjpg", "usb:1"], cam_paused=[], cam_names={}, source="pi:0")
        ok, _e = cam_pause_set("url:http://x.invalid/cam.mjpg", True)
        assert ok and CFG["cam_paused"] == ["url:http://x.invalid/cam.mjpg"], "pause saved"
        assert "url:http://x.invalid/cam.mjpg" not in cams_on() and "usb:1" in cams_on(), "a paused camera is not opened"
        st = [c for c in cams_status() if c.get("paused")]
        assert len(st) == 1 and st[0]["status"] == CAMS_PAUSED_STATUS, "paused camera stays in the list"
        assert cam_pause_set("pi:0", True) == (False, "the main camera cannot be paused"), "main camera not pausable"
        assert cam_name_set("url:http://x.invalid/cam.mjpg", "  Skigebiet   Lift ")[0] and cam_name("url:http://x.invalid/cam.mjpg") == "Skigebiet Lift", "own name"
        assert cam_name_set("usb:1", "x" * 41) == (False, "name too long")
        assert cam_pause_set("url:http://x.invalid/cam.mjpg", False)[0] and "url:http://x.invalid/cam.mjpg" in cams_on(), "continue"
        assert cam_name_set("url:http://x.invalid/cam.mjpg", "")[0] and cam_name("url:http://x.invalid/cam.mjpg", "x") == "x", "empty name = the name it brings"
        assert "cp-row" in CAMS_PAGE and "/api/campause" in CAMS_PAGE and all(k in DE for k in _HX_CP), "page + texts"
        assert 'id="cp-help"' in HELP_PAGE and all('id="cp-help"' in (HELP_X.get(x) or 'id="cp-help"') for x in ("fr", "it", "rm")), "manual"
    finally:
        globals()["cams_apply"], globals()["save_settings"] = _apply, _save
        CFG.update(old)
    return "pause / continue, main camera not, own name, list, texts"


SELFTEST_EXTRA.append(("Extra camera: pause and own name (639zzzzzzzzzzzzzc)", cp_selftest))
