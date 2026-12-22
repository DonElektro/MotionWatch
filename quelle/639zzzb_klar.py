#@ MoveEye – Teil 639zzzb: Design «Klar», Etappe 1 (Besitzer 13.11.2026) – Texte der Etappe in fünf Sprachen, «Mehr» in Gruppen (Unterwegs · Spielen · Fragen & Assistenten · Hilfe & Drucken · Werkzeuge & Gerät), Statuszeile im Live-Bild übersetzt. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: programm, web
#@ Einstieg: _HX_KLAR, more_grouped(), MORE_GROUPS, hud_tr(); «Unterwegs»-Reihenfolge: UNTERWEGS_ORDER, unterwegs_order(), more_travel_sorted() (CFG more_travel_order)
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/menue_gruppen_test.py, werkzeuge/unterwegs_reihenfolge_test.py, klar_selftest
#@ Entscheide: Design «Klar», Etappe 1 (Besitzer 13.11.2026); Menü-Umbau Web: Gruppe «Fragen & Assistenten» in «Mehr» (Besitzer 06.12.2026);
#@    «Unterwegs» ab Werk 1 Rucksack, 2 Karte, 3 Wetter, 4 Claude, 5 Radio, 6 Bauen, 7 Almanach, 8 Morse, 9 Tour-Video, vom Administrator verschiebbar (Besitzer 20.12.2026)
# ----------------------------------------------------------------------------
# Besitzer (13.11.2026): «Das Design wirkt auf einigen Seiten sehr unübersichtlich» -> Richtung A «Klar», in Etappen. Etappe 1 =
# die Schnellgewinne aus dem Vorschlag (scratchpad design/): die Bausteine selbst sind in ihren Teilen geändert (639o Leiste und
# Statuszeile, 144 Schriftzug, 639t Kopf 44 px, 450 / 530 Überschriften und Zustand als Wort, 536 Live-Knöpfe mit Namen, 515 / 516
# Karten in der Seite, 540 Verlauf «Filter», 520 / 639zzc / 639zzw / 639zzx eine Leiste für die Gäste-Seiten, 572 / 570 Fenster).
# Hier: was mehrere Teile brauchen und was neu ist:
#   * _HX_KLAR: die neuen Texte (Englisch = Schlüssel; Deutsch, Französisch, Italienisch, Rätoromanisch).
#   * more_grouped(): die Seite «Mehr» (525) in Gruppen; die Einträge, die andere Teile einfügen (Karte, Morse,
#     Karten-Werkstatt, QR-Codes, Rucksack, Bauen, Spielecke, Homepage …), finden ihren Platz über die Adresse. Unbekanntes kommt
#     unter «Weitere» (06.12.2026, vorher ans Ende von «Gerät») - der Selbsttest und werkzeuge/menue_gruppen_test.py sind dann rot.
#     «Einrichtung» und «Werkseinstellungen» stehen unter Einstellungen → System & Updates (530 / 639zzzg, Besitzer: verschieben ok).
#   * hud_tr(): die Zeile oben im Kamerabild (410: «No rain | Wind … | Persons …») in der Sprache des Geräts - nur ASCII, weil
#     OpenCV keine Umlaute zeichnen kann (ä -> ae, é -> e).
# ----------------------------------------------------------------------------
import unicodedata as _ud

# key = English text: (Deutsch, Français, Italiano, Rumantsch)
_HX_KLAR = {
    "On the go": ("Unterwegs", "En route", "In viaggio", "Sin viadi"),
    "Help & print": ("Hilfe & Drucken", "Aide et impression", "Aiuto e stampa", "Agid e stampar"),
    "Device": ("Gerät", "Appareil", "Apparecchio", "Apparat"),
    "Play area": ("Spielen", "Jouer", "Giocare", "Giugar"),
    "Games": ("Spiele", "Jeux", "Giochi", "Gieus"),
    "Digital backpack": ("Digitaler Rucksack", "Sac à dos numérique", "Zaino digitale", "Satgados digital"),   # the guest page (639zzc, g_ by English)
    "Setup, tours and factory settings: Settings › System": (
        "Einrichtung, Rundgänge und Werkseinstellungen: Einstellungen › System", "Configuration, visites et réglages d’usine : Réglages › Système",
        "Configurazione, giri e impostazioni di fabbrica: Impostazioni › Sistema", "Configuraziun, visitas e parameters da fabrica: Parameters › Sistem"),
    # 06.12.2026 (owner, menu rebuild web): Einstellungen › «System & Updates»; «Mehr» › «Fragen & Assistenten», «Werkzeuge & Gerät»
    "Setup, tours and factory settings: Settings › System & updates": (
        "Einrichtung, Rundgänge und Werkseinstellungen: Einstellungen › System & Updates",
        "Configuration, visites et réglages d’usine : Réglages › Système et mises à jour",
        "Configurazione, giri e impostazioni di fabbrica: Impostazioni › Sistema e aggiornamenti",
        "Configuraziun, visitas e parameters da fabrica: Parameters › Sistem ed actualisaziuns"),
    "Questions & assistants": ("Fragen & Assistenten", "Questions et assistants", "Domande e assistenti", "Dumondas ed assistents"),
    "Tools & device": ("Werkzeuge & Gerät", "Outils et appareil", "Strumenti e apparecchio", "Utensils ed apparat"),
    "Questions & help": ("Fragen & Hilfe", "Questions et aide", "Domande e aiuto", "Dumondas ed agid"),                       # 5.8.0 (V3)
    "Build & share": ("Bauen & Teilen", "Construire et partager", "Costruire e condividere", "Construir e parter"),
    "Tools & info": ("Werkzeuge & Info", "Outils et infos", "Strumenti e info", "Utensils ed infos"),
    "More topics": ("Weitere", "Autres sujets", "Altri argomenti", "Ulteriurs temas"),
    "→ Settings › Detection": ("→ Einstellungen › Erkennung", "→ Réglages › Détection", "→ Impostazioni › Rilevamento", "→ Parameters › Identificaziun"),
    "Setup & factory settings": ("Einrichtung & Werkseinstellungen", "Configuration et réglages d’usine", "Configurazione e impostazioni di fabbrica",
                                 "Configuraziun e parameters da fabrica"),
    "Only to look at (no download)": ("Nur ansehen (kein Download)", "Seulement à regarder (pas de téléchargement)", "Solo da guardare (nessun download)",
                                      "Mo per guardar (nagin download)"),
    "Filter": ("Filter", "Filtre", "Filtro", "Filter"),
    "No recordings yet. MoveEye records as soon as it detects something.": (
        "Noch keine Aufnahmen. MoveEye nimmt auf, sobald es etwas erkennt.", "Pas encore d’enregistrements. MoveEye enregistre dès qu’il détecte quelque chose.",
        "Ancora nessuna registrazione. MoveEye registra appena rileva qualcosa.", "Anc naginas registraziuns. MoveEye registrescha uschespert ch’el identifitgescha insatge."),
    "MANUAL": ("MANUELL", "MANUEL", "MANUALE", "MANUAL"),
    "TIMELAPSE": ("ZEITRAFFER", "ACCÉLÉRÉ", "TIMELAPSE", "ACCELERÀ"),
    "Pan": ("Schwenk", "Pan", "Pan", "Pan"),
    "Tilt": ("Neigung", "Tilt", "Tilt", "Tilt"),
}
hx_register(_HX_KLAR)
# the German of the page «Mehr» (its own list, 525 more_page)
MORE_GROUPS_DE = {k: DE.get(k, _HX_KLAR[k][0]) for k in ("On the go", "Help & print", "Device", "Play area", "Games",
                                                        "Setup, tours and factory settings: Settings › System",
                                                        "Setup, tours and factory settings: Settings › System & updates", "Questions & assistants",
                                                        "Tools & device", "More topics", "→ Settings › Detection",
                                                        "Questions & help", "Build & share", "Tools & info")}

# ---- «Mehr» in groups ---------------------------------------------------------------------------------------------------------------
# (id, English title, the marks of the entries in this group in their order)
# 06.12.2026 (owner, menu rebuild web, decisions 3-4): new group «Fragen & Assistenten» (Blinki fragen, Anleitung, Tipps); «Gerät» ->
# «Werkzeuge & Gerät» with the homepage rows by name; «Chatten mit Claude» stays in «Unterwegs» (639zzzzk_claude_chat adds its mark
# there). The ids stay (travel / play / help / device) - favourites, links and other parts use them; «ask» is new. EVERY entry needs
# a mark here: an entry without one lands under «Weitere» (MORE_REST) - klar_selftest and werkzeuge/menue_gruppen_test.py are red then.
MORE_GROUPS = (
    # 15.12.2026 (owner): «Bauen» as a tile in «Unterwegs», left of «Almanach» (before: a row in «Werkzeuge & Gerät»)
    # 5.8.0 (Besitzer 19.12.2026, Menü-Durchsicht V3, Codewort): «Unterwegs» mit Tour-Video und Rucksack am Schluss («Bauen» und «Chatten
    # mit Claude» bleiben hier - Besitzer); «Fragen & Hilfe» mit Kurzanleitung und QR-Codes; «Bauen & Teilen»; unten «Werkzeuge & Info».
    # Die Kennungen bleiben (travel / play / ask / help / device) - Favoriten und Links nutzen sie.
    # 5.15 (Besitzer 20.12.2026, Codewort): «Unterwegs» ab Werk Rucksack, Karte, Wetter, Claude, Radio, Bauen, Almanach, Morse, Tour-Video -
    # die Reihenfolge macht more_travel_sorted() (UNTERWEGS_ORDER / CFG more_travel_order, der Administrator kann sie ändern, 639zzzzzzzzzzzzzu);
    # die Marken hier ordnen die Einträge nur der Gruppe zu (Claude / Wetter hängen ihre Marke selbst an, 639zzzzk / 639zzzzzzzzzzw).
    ("travel", "On the go", ('href="/tausch"', 'href="/karte"', 'href="/radio"', 'href="/build"', 'href="/almanach"', 'href="/morse"',
                             'href="/wandern/video"', 'href="/folge"')),   # /folge: «🎒 Folge mir» (639zzzzzzzzzzzzzzf, at the end of «Unterwegs»)
    ("ask", "Questions & help", ('href="/blinki"', 'id="m-claude-ask"', 'href="/help"', 'id="m-tips"', 'href="/quick"', 'href="/qr"')),
    ("play", "Play area", ('href="/play"', 'href="/party"')),
    ("help", "Build & share", ('id="m-build-share"', 'href="/karten"', 'href="/info"', 'href="/hp-selbst"')),
    # 5.18.0 (Besitzer 21.12.2026): der Verweis «Gehtest» (id m-walk) ist weg; «Chatten mit Claude» und «Bauen» bleiben in «Unterwegs» und
    # haben je einen zweiten Eintrag in «Fragen & Hilfe» / «Bauen & Teilen» (639zzzzzzzzzzzzzu: id m-claude-ask / m-build-share)
    ("device", "Tools & info", ('href="/tools"', 'id="m-fb"', 'id="m-about"')),
)
MORE_REST = ("other", "More topics")                       # the place of entries without a mark (before 06.12.2026: the end of «Gerät»)

# ---- «Unterwegs»: the order (Besitzer 20.12.2026) -------------------------------------------------------------------------------------
# ab Werk; a key = the address of the entry (href without # / ?) or else its id. CFG «more_travel_order» = the order the administrator
# set (one per device, the same for everyone; [] = ab Werk). Keys it does not know (entries that are new later) come at the end.
UNTERWEGS_ORDER = ("/tausch", "/karte", "/wetter", "/claude", "/radio", "/build", "/almanach", "/morse", "/wandern/video",
                   "/folge")                            # 22.12.2026: «🎒 Folge mir», new = at the end
CFG.setdefault("more_travel_order", [])
if "FACTORY_CFG" in globals():
    FACTORY_CFG.setdefault("more_travel_order", [])        # 636 took its copy before this part
_MO_KEY_RE = re.compile(r"^[\w/.#\-]{1,80}$")


def more_item_key(head):
    """the key of an entry of «Mehr» (its opening tag): the address without # / ?, else its id"""
    m = re.search(r'\bhref="([^"#?]+)', head) or re.search(r'\bid="([^"]+)"', head)
    return m.group(1) if m else ""


def unterwegs_order(saved=None):
    """the order of «Unterwegs» that counts: the saved keys first (in their order), then the keys ab Werk that are not saved"""
    s = CFG.get("more_travel_order") if saved is None else saved
    out = []
    for k in (s if isinstance(s, (list, tuple)) else ()):
        if isinstance(k, str) and _MO_KEY_RE.match(k) and k not in out and len(out) < 60:
            out.append(k)
    return out + [k for k in UNTERWEGS_ORDER if k not in out]


def more_travel_sorted(items):
    """the entries of «Unterwegs» (html of a.mi / button.mi) in the order of unterwegs_order(); unknown ones at the end (stable)"""
    pos = {k: i for i, k in enumerate(unterwegs_order())}
    return sorted(items, key=lambda it: pos.get(more_item_key(it[:it.find(">") + 1]), len(pos)))


def more_unplaced(html):
    """the entries (a.mi / button.mi) of a page «Mehr» that no mark of MORE_GROUPS places - they would land under «Weitere»"""
    marks = [mk for _g, _t, ms in MORE_GROUPS for mk in ms]
    out = []
    for m in _MG_ITEM_RE.finditer(html):
        head = m.group(0)[:m.group(0).find(">") + 1]
        if not any(mk in head for mk in marks):
            out.append(head.strip())
    return out


def more_all_items():
    """the template of «Mehr» and every entry other parts may put into it (…_MORE_ITEM / …_MORE_ROW, also the ones that show only
    with a switch, e.g. the homepage rows)"""
    return MORE_PAGE + "\n".join(v for k, v in globals().items() if isinstance(v, str) and (k.endswith("_MORE_ITEM") or k.endswith("_MORE_ROW")))


_MG_ITEM_RE = re.compile(r'[ \t]*<(a|button)\b[^>]*\bclass="mi"[^>]*>.*?</\1>[ \t]*\n?', re.S)
_MG_SCRIPT_RE = re.compile(r'[ \t]*<script\b[^>]*>.*?</script>[ \t]*\n?', re.S)
MORE_GROUP_CSS = r"""<style id="mg-css">
/* 3.88 (Klar stage 1): «Mehr» in four groups - a heading, then one card with rows; «Unterwegs» as tiles */
.mg{margin:20px 0 0}.mg:first-of-type{margin-top:8px}
.mgh{font-size:17px;font-weight:700;margin:0 4px 8px;letter-spacing:0;text-transform:none;color:var(--txt)}
.mgl{border:1px solid var(--line);border-radius:14px;background:var(--panel);overflow:hidden}
.mgl>.mi{margin:0!important;border:0!important;border-radius:0!important;background:transparent!important;min-height:58px;box-shadow:none}
.mgl>.mi:not([hidden])~.mi{border-top:1px solid var(--line)!important}
/* wide screens: «Unterwegs» as four tiles; phones: rows like the other groups (long names - fr «Sac à dos numérique» - stay on one line) */
@media(min-width:700px){.mg-travel .mgl{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;border:0;background:none;overflow:visible}
  .mg-travel .mgl>.mi{flex-direction:column;align-items:flex-start;gap:8px;min-height:112px;padding:14px!important;border:1px solid var(--line)!important;
    border-radius:14px!important;background:var(--panel)!important}
  .mg-travel .mgl>.mi .ar{display:none}.mg-travel .mgl>.mi b{font-size:15px;overflow-wrap:anywhere;hyphens:auto}}
.mg-hint{margin:18px 4px 6px;font-size:13px;color:var(--mut)}.mg-hint a{color:var(--acc2);text-decoration:none;font-weight:600}
</style>"""
MORE_GROUP_JS = """<script>(function () {                    // a group whose entries are all hidden (rights, switched off) is hidden too
  // 5.8.0 (Besitzer 19.12.2026, Menü-Durchsicht V2): «Anleitung» is a sub tab of «Mehr» - the same row in the overview only without it
  const sub = document.querySelector('.subnav a[href="/help"]'), hr = document.querySelector('main a.mi[href="/help"]');
  if (sub && hr && sub.getClientRects().length) hr.hidden = true;
  const go = () => document.querySelectorAll("main .mg").forEach(g => { const h = ![...g.querySelectorAll(".mi")].some(x => !x.hidden);
    if (g.hidden !== h) g.hidden = h; });                 // only on a change: setting «hidden» again is a mutation too (endless loop)
  go(); [600, 2000, 5000].forEach(ms => setTimeout(go, ms));
  new MutationObserver(go).observe(document.querySelector("main") || document.body, {subtree: true, attributes: true, attributeFilter: ["hidden"]});
})();</script>"""


def more_grouped(html):
    """the page «Mehr»: the entries (a.mi / button.mi) of <main> in the four groups of MORE_GROUPS; the rest of <main> (Tipps &
    Tricks) stays on top, the scripts that were between the entries go to the end of <main>"""
    i = html.find("<main>")
    j = html.find("</main>", i)
    if i < 0 or j < 0:
        return html
    body = html[i + 6:j]
    # (no entry of its own for «Spielen»: the owner's rule «genau ein Einstieg zu den Spielen» = the sub tab; the group holds
    # «Spielecke» (639zzo), which shows only for users who cannot open «Spielen» - else the group is hidden)
    items = [m.group(0) for m in _MG_ITEM_RE.finditer(body)]
    if not items:
        return html
    scripts = [m.group(0) for m in _MG_SCRIPT_RE.finditer(body)]
    rest = _MG_SCRIPT_RE.sub("", _MG_ITEM_RE.sub("", body))
    used, parts = set(), []
    for gid, title, marks in MORE_GROUPS + ((MORE_REST[0], MORE_REST[1], ()),):
        mine = []
        for mk in marks:
            for n, it in enumerate(items):
                head = it[:it.find(">") + 1]
                if n not in used and mk in head:
                    used.add(n); mine.append(it)
        if gid == "travel":                                # 20.12.2026: the order of «Unterwegs» (ab Werk or set by the administrator)
            mine = more_travel_sorted(mine)
        if gid == MORE_REST[0]:                            # nothing gets lost: an entry without a mark - under «Weitere» (a test is red then)
            mine += [it for n, it in enumerate(items) if n not in used]
            used.update(range(len(items)))
        if mine:
            parts.append('<section class="mg mg-%s"><h2 class="mgh" data-i18n="%s">%s</h2><div class="mgl">\n%s</div></section>\n'
                         % (gid, title, title, "".join(mine)))
    hint = ('<p class="mg-hint"><a href="/settings?open=g2:setup" data-i18n="Setup, tours and factory settings: Settings › System & updates">'
            'Setup, tours and factory settings: Settings › System &amp; updates</a></p>\n')
    out = html[:i + 6] + rest.rstrip() + "\n" + "".join(parts) + hint + "".join(scripts) + MORE_GROUP_JS + html[j:]
    return out.replace("</head>", MORE_GROUP_CSS + "</head>", 1)


# ---- the line on top of the camera picture (410) in the language of the device -----------------------------------------------------
_HUD_TR = {}


def hud_tr(s):
    """a word of the picture line, translated, as ASCII (OpenCV draws no umlauts)"""
    L = CFG.get("lang") or "de"
    k = (L, s)
    v = _HUD_TR.get(k)
    if v is None:
        try:
            v = tr(s, L) if L != "en" else s
        except Exception:
            v = s
        v = str(v)
        for a, b in (("ä", "ae"), ("ö", "oe"), ("ü", "ue"), ("Ä", "Ae"), ("Ö", "Oe"), ("Ü", "Ue"), ("ß", "ss"), ("’", "'"), ("–", "-"), ("·", "|")):
            v = v.replace(a, b)
        v = _ud.normalize("NFKD", v).encode("ascii", "ignore").decode("ascii")
        if len(_HUD_TR) > 600:
            _HUD_TR.clear()
        _HUD_TR[k] = v
    return v


def klar_selftest():
    for k, v in _HX_KLAR.items():
        assert DE.get(k) and all(TRX[L].get(k) for L in ("fr", "it", "rm")), "639zzzb: text " + k
    page = ('<html><head></head><body><main><details id="g2-tt"></details>\n'
            '  <a class="mi" href="/help"><i>📖</i><span><b>A</b></span></a>\n  <a class="mi" href="/qr" id="m-qr"><b>Q</b></a>\n'
            '<script>x()</script>\n  <a class="mi" href="/tausch" id="m-tausch"><b>R</b></a>\n'
            '  <button type="button" class="mi" id="m-fb"><b>F</b></button>\n  <a class="mi" href="/neu"><b>N</b></a>\n</main></body></html>')
    out = more_grouped(page)
    assert out.find('href="/tausch"') < out.find('href="/help"') < out.find('href="/qr"') < out.find('id="m-fb"') < out.find('href="/neu"'), out
    assert 'href="/play"' not in out and out.count('class="mi"') == 5 and out.index("<script>x()</script>") > out.index('href="/neu"') and 'id="g2-tt"' in out and "mg-css" in out
    assert out.find('class="mg mg-other"') < out.find('href="/neu"') and more_unplaced(page) == ['<a class="mi" href="/neu">'], more_unplaced(page)
    # 06.12.2026: every entry of «Mehr» (also the ones other parts add) has its group - none under «Weitere»
    assert not more_unplaced(more_all_items()), "639zzzb: «Mehr» entries without a group: %s" % more_unplaced(more_all_items())
    _g = dict((g_, ms_) for g_, _t, ms_ in MORE_GROUPS)
    assert {'href="/blinki"', 'href="/help"', 'id="m-tips"'} <= set(_g["ask"]) and 'href="/claude"' not in _g["ask"], "639zzzb: «Fragen & Assistenten»"
    assert 'href="/hp-selbst"' in _g["help"], "639zzzb: the row «Homepage (host)» in «Bauen & Teilen» (5.8.0)"
    assert not any('href="/homepage"' in ms_ for ms_ in _g.values()), "19.12.2026: «🌐 Homepage» is in Einstellungen › Entwickler, not in «Mehr»"
    assert MORE_PAGE.count('class="mi"') >= 8 and 'id="g2-more"' not in MORE_PAGE, "639zzb: «Mehr» template"
    assert all('"sec:%s"' % s in WEB_PAGE.split("const MN_NO_FINE = [", 1)[1].split("]", 1)[0] for s in MENU_NO_FINE), "639zzzb: MN_NO_FINE (530) = MENU_NO_FINE (639c)"
    # 20.12.2026 (owner): «Unterwegs» ab Werk, as the administrator set it, unknown / not shown entries keep their place
    tp = ('<html><head></head><body><main>\n' + "".join('  <a class="mi" href="%s"><b>x</b></a>\n' % h for h in (
        "/karte", "/build", "/almanach", "/radio", "/wandern/video", "/tausch")) + '</main></body></html>')
    tk_ = lambda h_: re.findall(r'href="(/[^"]*)"', h_[h_.find("mg-travel"):h_.find("</section>", h_.find("mg-travel"))])
    keep_o = CFG.get("more_travel_order")
    try:
        CFG["more_travel_order"] = []
        assert tk_(more_grouped(tp)) == ["/tausch", "/karte", "/radio", "/build", "/almanach", "/wandern/video"], tk_(more_grouped(tp))
        CFG["more_travel_order"] = ["/almanach", "/karte", "bad key!", "/karte"]
        assert unterwegs_order()[:3] == ["/almanach", "/karte", "/tausch"] and len(unterwegs_order()) == len(UNTERWEGS_ORDER), unterwegs_order()
        assert tk_(more_grouped(tp))[:3] == ["/almanach", "/karte", "/tausch"], tk_(more_grouped(tp))
    finally:
        CFG["more_travel_order"] = keep_o
    assert more_item_key('<a class="mi" href="/wandern/video?x=1" id="m-tv">') == "/wandern/video" and more_item_key('<button class="mi" id="m-fb">') == "m-fb"
    keep = CFG.get("lang")
    try:
        CFG["lang"] = "de"; _HUD_TR.clear()
        assert hud_tr("No rain") == "Kein Regen" and hud_tr("Persons") == "Personen" and hud_tr("breezy") == "boeig", hud_tr("breezy")
        CFG["lang"] = "fr"; _HUD_TR.clear()
        assert hud_tr("storm") == "tempete" and all(ord(c) < 128 for c in hud_tr("RAIN MODE"))
    finally:
        CFG["lang"] = keep; _HUD_TR.clear()
    return "texts in 5 languages, «Mehr» in its groups (none under «Weitere»), «Unterwegs» in its order, picture line translated (ASCII)"


SELFTEST_EXTRA.append(("Design «Klar» stage 1 (639zzzb)", klar_selftest))
