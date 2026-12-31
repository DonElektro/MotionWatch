#@ MoveEye – Teil 639zzzzzzzzzzzzzu: «Unterwegs» selbst ordnen (Besitzer 20.12.2026) – unter Mehr › «Unterwegs» der Knopf «✎ Reihenfolge» (nur Administrator): bei jedem Eintrag ↑ ↓, «Fertig» speichert, «Zurücksetzen» stellt ab Werk her, × bricht ab; gespeichert pro Gerät (CFG more_travel_order, für alle gleich). Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: web, programm
#@ Einstieg: unterwegs_merge(), unterwegs_set() (POST /api/more/order, ROUTE_HOOKS), _ra_639zzzzzzzzzzzzzu (ROLE_HOOKS: nur Administrator),
#@   _pf_mo() (PAGE_FILTERS: Reiter «more», nur Administrator), MO_JS / MO_CSS; zweite Einträge CC2_MORE_ROW / GEH2_MORE_ROW (5.18.0); die Reihenfolge selbst: 639zzzb (UNTERWEGS_ORDER, unterwegs_order(), more_travel_sorted())
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/unterwegs_reihenfolge_test.py, mo_selftest
#@ Entscheide: (Besitzer 20.12.2026, Codewort) «Unterwegs» ab Werk: 1 Digitaler Rucksack, 2 Karte, 3 Wetter, 4 Chatten mit Claude, 5 Radio,
#@   6 Bauen, 7 Almanach, 8 Morse-Modus, 9 Tour-Video. Neu selbst verschiebbar: Knopf «✎ Reihenfolge» → bei jedem Eintrag ↑ ↓ (kein Ziehen),
#@   «Fertig» speichert, «Zurücksetzen» stellt ab Werk her. Gespeichert pro Gerät in CFG (für alle gleich), ändern nur Administrator.
#@   Einträge, die nicht sichtbar sind (Rechte / abgeschaltet), bleiben in der Reihenfolge erhalten; neue künftige Einträge kommen ans Ende.
#@   (Besitzer 21.12.2026, 18:08) «Chatten mit Claude» und «Bauen» bleiben in «Unterwegs»; je ein zweiter Eintrag (Link) in «Fragen & Hilfe»
#@   bzw. «Bauen & Teilen» (eigene id, Adresse mit «?von=…», nicht in «✎ Reihenfolge»).
# ----------------------------------------------------------------------------
# Wie es geht:
#   * Die Seite «Mehr» ordnet «Unterwegs» schon auf dem Server (639zzzb more_grouped → more_travel_sorted): ab Werk UNTERWEGS_ORDER,
#     sonst CFG «more_travel_order» (Schlüssel = Adresse des Eintrags, z. B. «/karte»; unbekannte kommen ans Ende).
#   * Nur für den Administrator (ohne App-Schlüssel, nicht im Bedienermodus) hängt _pf_mo das Skript an: «✎ Reihenfolge» rechts neben dem
#     Titel. Im Bearbeiten öffnet ein Tipp auf einen Eintrag nichts; ↑ ↓ springen über ausgeblendete Einträge hinweg (die bleiben an
#     ihrem Platz). «Fertig» schickt die ganze Reihenfolge der Seite (auch ausgeblendete); der Server setzt sie in die Plätze dieser
#     Einträge (unterwegs_merge) – was die Seite nicht kennt (z. B. ein abgeschalteter Eintrag), bleibt, wo es ist.
#   * Pi-Fenster: es hat keine «Unterwegs»-Liste (nur die Knopfleiste unter «Mehr», 572 _tk_more_bar) – darum dort keine ↑ ↓.
# ----------------------------------------------------------------------------
_HX_MO = {
    "Reorder": ("Reihenfolge", "Ordre", "Ordine", "Urden"),
    "Move up": ("Nach oben", "Monter", "Sposta su", "Spustar ensi"),
    "Move down": ("Nach unten", "Descendre", "Sposta giù", "Spustar engiu"),
    "Order saved": ("Reihenfolge gespeichert", "Ordre enregistré", "Ordine salvato", "Urden memorisà"),
    "Order not saved": ("Reihenfolge nicht gespeichert", "Ordre non enregistré", "Ordine non salvato", "Urden betg memorisà"),
}
hx_register(_HX_MO)
MO_PATHS = ("/api/more/order",)
APPKEY_DENY_PATHS.update(MO_PATHS)
LOCK_DENY_PATHS.update(MO_PATHS)
USER_SETTINGS_DENY.add("more_travel_order"); APPKEY_DENY_KEYS.add("more_travel_order"); LOCK_DENY_KEYS.add("more_travel_order")


def unterwegs_merge(posted, cur=None):
    """the order the page sends (the entries it shows, in their new order) into the places of these entries in the order that
    counts now; entries the page does not have keep their place. -> the new full order (list of keys)"""
    full = list(unterwegs_order() if cur is None else cur)
    p = []
    for k in (posted if isinstance(posted, (list, tuple)) else ()):
        if isinstance(k, str) and _MO_KEY_RE.match(k) and k not in p and len(p) < 60:
            p.append(k)
    full += [k for k in p if k not in full]
    slots = [i for i, k in enumerate(full) if k in p]
    for i, k in zip(slots, p):
        full[i] = k
    return full


def unterwegs_set(d):
    """POST /api/more/order: {order: [keys]} saves, {reset: true} = ab Werk -> (ok, error)"""
    d = d if isinstance(d, dict) else {}
    if d.get("reset"):
        CFG["more_travel_order"] = []
    else:
        o = d.get("order")
        if not isinstance(o, list) or not o or len(o) > 60:
            return False, "no order"
        new = unterwegs_merge(o)
        CFG["more_travel_order"] = [] if new == list(UNTERWEGS_ORDER) else new
    save_settings()
    return True, ""


# ROLE_HOOKS (P8e): only the administrator changes the order (outside of any ZIP literal: must hold without the extra file)
def _ra_639zzzzzzzzzzzzzu(role, path, method, d, perms=None):
    if role != "admin" and path in MO_PATHS:
        return False
    return ROLE_NEXT


ROLE_HOOKS.append(_ra_639zzzzzzzzzzzzzu)


def _639zzzzzzzzzzzzzu_routes(app, reply, body):                # + 639zzzzzzzzzzzzzu: /api/more/order (GET the order, POST {order} / {reset})
    from flask import request, g

    @app.route("/api/more/order", methods=["GET", "POST"])
    def api_more_order():
        d = body() if request.method == "POST" else {}
        L = norm_lang(request.args.get("lang") or d.get("lang") or CFG.get("lang"))
        if getattr(g, "role", "admin") != "admin" or getattr(g, "appkey", None) or CFG.get("lock_on"):
            return reply({"ok": False, "error": tr("Only for the administrator", L)}, 403)
        ok, err = (unterwegs_set(d) if request.method == "POST" else (True, ""))
        return reply({"ok": ok, "error": tr("Order not saved", L) if err else None, "order": unterwegs_order(),
                      "factory": not CFG.get("more_travel_order")}, 200 if ok else 400)


ROUTE_HOOKS.append(_639zzzzzzzzzzzzzu_routes)             # Phase 2 (P8a): the web routes of this part, in part order (550)

MO_CSS = r"""
main>section.mg-travel{position:relative}
.mo-ed{position:absolute;right:2px;top:-6px;min-height:36px;padding:4px 12px;font-size:14px;border-radius:18px}
.mo-bar{display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin:0 0 10px}
.mo-bar[hidden]{display:none}.mo-bar .mo-sp{flex:1}
.mo-x{width:40px;height:40px;border-radius:50%;padding:0;font-size:20px;line-height:1}
.mg-travel.mo-edit .mi .ar{display:none}
.mg-travel.mo-edit .mi{cursor:default}
.mo-ar{display:flex;gap:6px;margin-left:auto;flex:none}
.mo-ar span{display:inline-flex;align-items:center;justify-content:center;width:44px;height:40px;border:1px solid var(--line);border-radius:10px;
  background:var(--field);color:var(--txt);font-size:20px;cursor:pointer;user-select:none;-webkit-user-select:none}
.mo-ar span.off{opacity:.3;pointer-events:none}
@media(min-width:700px){.mg-travel.mo-edit .mgl>.mi .mo-ar{margin-left:0}}
"""

MO_JS = r"""
(function () {                                            // 639zzzzzzzzzzzzzu: «Unterwegs» ordnen (only the administrator gets this script)
  if (window.MWUnterwegs) return; window.MWUnterwegs = 1;
  const T = k => (typeof t === "function" ? t(k) : k);
  const E = (tag, cls, tx) => { const e = document.createElement(tag); if (cls) e.className = cls; if (tx != null) e.textContent = tx; return e; };
  const key = a => { const h = a.getAttribute("href"); return h ? h.split(/[?#]/)[0] : (a.id || ""); };
  function init() {
    const sec = document.querySelector("main section.mg-travel"); if (!sec || sec.querySelector(".mo-ed")) return;
    const L = sec.querySelector(":scope > .mgl"); if (!L) return;
    const items = () => [...L.children].filter(x => x.classList.contains("mi") && !x.classList.contains("sg-mehr"));   // («Mehr Unterwegs» is no entry)
    const shown = () => items().filter(x => !x.hidden);
    const ed = E("button", "sec mo-ed", "✎ " + T("Reorder")); ed.type = "button"; ed.id = "mo-ed";
    const bar = E("div", "mo-bar"); bar.id = "mo-bar"; bar.hidden = true;
    const done = E("button", "", T("Done")); done.type = "button"; done.id = "mo-done";
    const reset = E("button", "sec", T("Reset")); reset.type = "button"; reset.id = "mo-reset";
    const x = E("button", "sec mo-x", "×"); x.type = "button"; x.id = "mo-x"; x.title = T("Cancel"); x.setAttribute("aria-label", T("Cancel"));
    bar.append(done, reset, E("span", "mo-sp"), x);
    sec.insertBefore(ed, L); sec.insertBefore(bar, L);
    let snap = null;
    function paint() {
      const s = shown();
      items().forEach(a => { const ar = a.querySelector(":scope > .mo-ar"); if (!ar) return;
        ar.children[0].classList.toggle("off", a === s[0]); ar.children[1].classList.toggle("off", a === s[s.length - 1]); });
    }
    function arrows(a) {
      const ar = E("span", "mo-ar");
      [["mo-u", "↑", "Move up"], ["mo-d", "↓", "Move down"]].forEach(([c, s, l]) => { const b = E("span", c, s);
        b.setAttribute("role", "button"); b.setAttribute("aria-label", T(l)); b.title = T(l); ar.appendChild(b); });
      a.appendChild(ar);
    }
    function edit(on) {
      sec.classList.toggle("mo-edit", on); bar.hidden = !on; ed.hidden = on;
      if (on) { snap = items(); items().forEach(arrows); paint(); }
      else { L.querySelectorAll(".mo-ar").forEach(n => n.remove()); }
    }
    function order(keys) {                                 // the entries in this order (unknown ones stay at the end)
      const pos = {}; keys.forEach((k, i) => { pos[k] = i; });
      items().map((a, i) => [a, pos[key(a)] != null ? pos[key(a)] : 1000 + i]).sort((p, q) => p[1] - q[1]).forEach(p => L.appendChild(p[0]));
    }
    function move(a, dir) {
      const s = shown(), i = s.indexOf(a), nb = s[i + dir]; if (i < 0 || !nb) return;
      if (dir < 0) L.insertBefore(a, nb); else nb.after(a);
      paint(); try { a.scrollIntoView({block: "nearest"}); } catch (e) {}
    }
    function flash(tx) { ed.textContent = tx; setTimeout(() => { ed.textContent = "✎ " + T("Reorder"); }, 1800); }
    async function send(d) {
      try { const r = await fetch("/api/more/order", {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(d)});
        const j = await r.json(); return j && j.ok ? j : null; } catch (e) { return null; }
    }
    ed.onclick = () => edit(true);
    x.onclick = () => { if (snap) snap.forEach(a => L.appendChild(a)); edit(false); };
    done.onclick = async () => { done.disabled = reset.disabled = true;
      const j = await send({order: items().map(key)}); done.disabled = reset.disabled = false;
      if (!j) { flash("⚠ " + T("Order not saved")); return; }
      edit(false); order(j.order || []); flash("✓ " + T("Order saved")); };
    reset.onclick = async () => { done.disabled = reset.disabled = true;
      const j = await send({reset: true}); done.disabled = reset.disabled = false;
      if (!j) { flash("⚠ " + T("Order not saved")); return; }
      edit(false); order(j.order || []); flash("✓ " + T("Order saved")); };
    // while ordering a tap on an entry opens nothing (capture: before the windows of 639zzzzx and the links)
    document.addEventListener("click", e => {
      if (!sec.classList.contains("mo-edit")) return;
      const a = e.target.closest && e.target.closest("main section.mg-travel .mgl > .mi"); if (!a) return;
      e.preventDefault(); e.stopPropagation();
      const b = e.target.closest(".mo-u, .mo-d"); if (b) move(a, b.classList.contains("mo-u") ? -1 : 1);
    }, true);
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init); else init();
})();
"""


# ---- 5.18.0 (Besitzer 21.12.2026, 18:08): «Chatten mit Claude» und «Bauen» BLEIBEN in «Unterwegs»; dazu je ein zweiter Eintrag (Link):
# «Chatten mit Claude» in «Fragen & Hilfe», «Bauen» in «Bauen & Teilen» (Marken id m-claude-ask / m-build-share in MORE_GROUPS, 639zzzb).
# Eigene id (keine id doppelt) und eine Adresse mit «?von=…»: die Marken von «Unterwegs» (href="/claude" / href="/build") greifen so nur
# den ersten Eintrag; «✎ Reihenfolge» ordnet nur die Einträge in section.mg-travel - die zweiten Einträge stören sie nicht.
# Ohne Zusatz-ZIP gibt es «Bauen» nicht (GEH_PY) - dann auch keinen zweiten Eintrag.
def _mo_second(row, href, href2, id_, id2):
    """the second entry of a row of «Unterwegs»: same symbol and texts, own id, own address"""
    if not isinstance(row, str) or ('href="%s"' % href) not in row or ('id="%s"' % id_) not in row:
        return ""
    return row.replace('href="%s"' % href, 'href="%s"' % href2, 1).replace('id="%s"' % id_, 'id="%s"' % id2, 1)


CC2_MORE_ROW = _mo_second(globals().get("CC_MORE_ROW"), "/claude", "/claude?von=hilfe", "m-claude", "m-claude-ask")
GEH2_MORE_ROW = _mo_second(globals().get("GEH_MORE_ROW"), "/build", "/build?von=teilen", "m-build", "m-build-share")
_MO_CC_SHOW = 'const e = document.getElementById("m-claude"); if (e) e.hidden = false;'
for _r2, _base in ((CC2_MORE_ROW, 'id="m-claude"'), (GEH2_MORE_ROW, 'id="m-build"')):
    if _r2 and _base in MORE_PAGE and _r2.split(">", 1)[0] not in MORE_PAGE and MORE_PAGE.count("</main>") == 1:
        MORE_PAGE = MORE_PAGE.replace("</main>", _r2 + "</main>", 1)
if 'id="m-claude-ask"' in MORE_PAGE and MORE_PAGE.count(_MO_CC_SHOW) == 1:   # only the administrator sees it - like the row in «Unterwegs»
    MORE_PAGE = MORE_PAGE.replace(_MO_CC_SHOW, '["m-claude", "m-claude-ask"].forEach(i_ => { const e = document.getElementById(i_); if (e) e.hidden = false; });', 1)

# PAGE_FILTERS (P8b): the button and its script on «Mehr» - only for the administrator (no app key, not in operator mode)
def _pf_mo(out, active, page):
    if active != "more" or "MWUnterwegs" in out or "</body>" not in out:
        return out
    try:
        from flask import g as _g
        if not qrk_admin_ok(_g) or CFG.get("lock_on"):
            return out
    except Exception:
        return out
    de_ = json.dumps({k: v[0] for k, v in _HX_MO.items()}, ensure_ascii=False)
    add = ("<style>" + MO_CSS + "</style>\n<script>try{Object.assign(I18N.de, " + de_ + ");}catch(e){}\n" + MO_JS + "</script>\n")
    i = out.rfind("</body>")
    return out[:i] + add + out[i:]


PAGE_FILTERS.append(_pf_mo)

# the manual (HELP_PAGE 540 + HELP_X): one paragraph in the chapter «Schnellstart» (start)
HELP_MO = {
    "de": "<b>Unterwegs ordnen:</b> Unter Mehr steht «Unterwegs» ab Werk so: 🎒 Digitaler Rucksack, Karte, Wetter, Chatten mit Claude, Radio, "
          "Bauen, Almanach, Morse-Modus, Tour-Video. Der Administrator tippt auf «✎ Reihenfolge», verschiebt die Einträge mit ↑ ↓ und tippt "
          "«Fertig» – die Reihenfolge gilt auf diesem Gerät für alle. «Zurücksetzen» stellt sie ab Werk her, × bricht ab. Ausgeblendete Einträge "
          "behalten ihren Platz, neue kommen ans Ende.",
    "en": "<b>Arrange «On the go»:</b> under More, «On the go» comes by default as: 🎒 Digital backpack, Map, Weather, Chat with Claude, Radio, "
          "Build yourself, Almanac, Morse mode, Tour video. The administrator taps «✎ Reorder», moves the entries with ↑ ↓ and taps «Done» – the "
          "order counts on this device for everyone. «Reset» brings back the factory order, × cancels. Hidden entries keep their place, new ones "
          "come at the end.",
    "fr": "<b>Ordonner « En route » :</b> sous Plus, « En route » est d’usine dans cet ordre : 🎒 Sac à dos numérique, Carte, Météo, Discuter "
          "avec Claude, Radio, Construire, Almanach, Mode morse, Vidéo de randonnée. L’administrateur touche « ✎ Ordre », déplace les entrées avec "
          "↑ ↓ et touche « Terminé » – l’ordre vaut sur cet appareil pour tous. « Réinitialiser » rétablit l’ordre d’usine, × annule. Les entrées "
          "masquées gardent leur place, les nouvelles viennent à la fin.",
    "it": "<b>Ordinare «In viaggio»:</b> in Altro, «In viaggio» di fabbrica è così: 🎒 Zaino digitale, Mappa, Meteo, Chattare con Claude, "
          "Radio, Costruire, Almanacco, Modalità Morse, Video del giro. L’amministratore tocca «✎ Ordine», sposta le voci con ↑ ↓ e tocca «Fatto» – "
          "l’ordine vale su questo apparecchio per tutti. «Ripristina» riporta l’ordine di fabbrica, × annulla. Le voci nascoste mantengono il loro "
          "posto, quelle nuove vanno alla fine.",
    "rm": "<b>Ordinar «Sin viadi»:</b> sut Dapli è «Sin viadi» da fabrica uschia: 🎒 Satgados digital, Charta, Aura, Chattar cun Claude, "
          "Radio, Construir, Almanac, Modus morse, Video da la tura. L’administratur tutga «✎ Urden», spustar las endataziuns cun ↑ ↓ e tutga "
          "«Finì» – l’urden vala sin quest apparat per tuts. «Reinizialisar» restabilescha l’urden da fabrica, × interrumpa. Endataziuns zuppadas "
          "tegnan lur plazza, novas vegnan a la fin.",
}


def _help_mo(doc, lang):
    i = doc.find('<section id="start"')
    if i < 0 or 'id="start-mo"' in doc[i:]:
        return doc
    j = doc.find("</section>", i)
    return doc[:j] + '<p id="start-mo">' + HELP_MO[lang] + "</p>" + doc[j:] if j > 0 else doc


_hp_en_mo = HELP_PAGE.find('<div lang="en">')
if _hp_en_mo > 0:
    HELP_PAGE = _help_mo(HELP_PAGE[:_hp_en_mo], "de") + _help_mo(HELP_PAGE[_hp_en_mo:], "en")
for _L in ("fr", "it", "rm"):
    if HELP_X.get(_L):
        HELP_X[_L] = _help_mo(HELP_X[_L], _L)


def mo_selftest():
    # 1. merge: the shown entries into their own places, the rest stays; unknown keys at the end; bad keys away
    cur = ["/tausch", "/karte", "/wetter", "/claude", "/radio", "/build", "/almanach", "/morse", "/wandern/video"]
    assert unterwegs_merge(["/karte", "/tausch"], cur)[:2] == ["/karte", "/tausch"]
    assert unterwegs_merge(["/almanach", "/tausch", "/karte", "/radio"], cur) == ["/almanach", "/tausch", "/wetter", "/claude", "/karte", "/build",
                                                                              "/radio", "/morse", "/wandern/video"], "639zzzzzzzzzzzzzu: merge"
    assert unterwegs_merge(["/neu", "/karte", "x y", "/karte"], cur)[-1] == "/karte" and unterwegs_merge(["/neu", "/karte"], cur)[1] == "/neu"
    # 2. saved order: ab Werk = [], unknown later entries come at the end
    keep = CFG.get("more_travel_order")
    _ss = globals()["save_settings"]
    try:
        globals()["save_settings"] = lambda: None
        assert unterwegs_set({"order": list(UNTERWEGS_ORDER)}) == (True, "") and CFG["more_travel_order"] == []
        assert unterwegs_set({"order": ["/radio", "/tausch"]})[0] and unterwegs_order()[:2] == ["/radio", "/karte"], unterwegs_order()
        assert unterwegs_order(["/radio"])[-1] == UNTERWEGS_ORDER[-1] and unterwegs_order(["/radio", "/neu"])[1] == "/neu"
        assert unterwegs_set({"order": "x"})[0] is False and unterwegs_set({"reset": True}) == (True, "") and CFG["more_travel_order"] == []
    finally:
        globals()["save_settings"] = _ss
        CFG["more_travel_order"] = keep
    # 3. rights: only the administrator, never an app key / the operator mode / «settings»
    for r in ("view", "family", "kid", "friend", "custom"):
        assert not role_allows(r, "/api/more/order", "POST", {"reset": True}, ["settings"]), r
    assert role_allows("admin", "/api/more/order", "POST", {}) and "/api/more/order" in APPKEY_DENY_PATHS and "/api/more/order" in LOCK_DENY_PATHS
    assert "more_travel_order" in USER_SETTINGS_DENY and "more_travel_order" in FACTORY_CFG
    # 4. texts, manual, script
    assert all(DE.get(k) and all(TRX[L_].get(k) for L_ in ("fr", "it", "rm")) for k in _HX_MO), "639zzzzzzzzzzzzzu: texts"
    assert 'id="start-mo"' in HELP_PAGE and all('id="start-mo"' in (HELP_X.get(L_) or 'id="start-mo"') for L_ in ("fr", "it", "rm"))
    if MO_JS:                                               # (without the extra file the big literals are empty)
        for s_ in ('"mo-ed"', '"mo-done"', '"mo-reset"', '"mo-x"', "/api/more/order", "}, true);"):
            assert s_ in MO_JS, s_
    # 5. 5.18.0 (owner 21.12.2026): «Chatten mit Claude» / «Bauen» stay in «Unterwegs», a second entry in «Fragen & Hilfe» / «Bauen & Teilen»
    if 'id="m-claude"' in MORE_PAGE and 'id="m-build"' in MORE_PAGE:
        g_ = more_grouped(MORE_PAGE)
        sec_ = lambda gid: g_[g_.find('class="mg mg-%s"' % gid):g_.find("</section>", g_.find('class="mg mg-%s"' % gid))]
        tr_, ask_, bs_ = sec_("travel"), sec_("ask"), sec_("help")
        assert 'id="m-claude"' in tr_ and 'id="m-build"' in tr_ and 'm-claude-ask' not in tr_ and 'm-build-share' not in tr_, "639zzzzzzzzzzzzzu: «Unterwegs»"
        assert 'id="m-claude-ask"' in ask_ and 'href="/claude?von=hilfe"' in ask_ and 'id="m-build-share"' in bs_ and 'href="/build?von=teilen"' in bs_, "second entries"
        assert all(MORE_PAGE.count('id="%s"' % i_) == 1 for i_ in ("m-claude", "m-claude-ask", "m-build", "m-build-share")), "an id twice"
        assert 'id="m-claude-ask" hidden' in MORE_PAGE and '"m-claude-ask"].forEach' in MORE_PAGE, "Claude: only the administrator"
        assert [more_item_key(h_) for h_ in re.findall(r'<a class="mi"[^>]*>', tr_)].count("/claude") == 1, "«Unterwegs»: /claude once"
    assert 'id="m-walk"' not in MORE_PAGE, "5.18.0: the shortcut «Gehtest» is gone from «Mehr» (the walk test: Einstellungen › Erkennung)"
    return "«Unterwegs»: order ab Werk / set, merge keeps hidden entries, only the administrator, 5 languages, manual, second entries Claude / Bauen"


SELFTEST_EXTRA.append(("«Unterwegs» order (639zzzzzzzzzzzzzu)", mo_selftest))
