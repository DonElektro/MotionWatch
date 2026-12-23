#@ MoveEye – Teil 639zzzzzzzzzzzzzx: Seite «Spielen» aufgeräumt (Besitzer 21.12.2026, Variante A) – auf /play stehen nur noch zwei
#@   Kacheln: oben «🎲 Spielecke» (wie bisher, → /party), darunter «🖥 Simulator-Spiele» im gleichen Stil (→ /play/sim). /play/sim
#@   zeigt den bisherigen Inhalt unverändert (Stufe, Weiterspielen, Geschichten, Entdecken). Nur Webseite (Pi-Fenster / Sim bleiben).
#@   Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: web, spiele
#@ Einstieg: _639zzzzzzzzzzzzzx_routes() (ROUTE_HOOKS, /play/sim), PLAY_PAGE (Kachel + Ansicht), sps_selftest; Programmtext in der ZIP (SPS_PY, zd_exec)
#@ Überschreibt: –
#@ Startet: –
#@ Tests: sps_selftest, werkzeuge/spiele_ordnen_test.py (Kachel Spielecke auf /play)
#@ Entscheide: Variante A, Link im gleichen Stil wie die Spielecke, nur Webseite (Besitzer 21.12.2026, Codewort 17:43) – unten wörtlich
# ----------------------------------------------------------------------------
# Entscheide des Besitzers (21.12.2026, wörtlich):
#   17:35 «zuerst der Spiele und ganz am Schluss nur einen Link in den Simulator wo dann die ganzen Simulator links aufgelistet sind,
#          wie sie jetzt auch schon sind»
#   17:42 «O. k. setze Variante A um» (A: Kachel «Spielecke» bleibt oben, darunter nur der Link zu den Simulator-Spielen)
#   17:42 «Ich will das Link im gleichen Stil ist wie der Link zur Spielecke»
#   Fragebogen: «Nur Webseite» · «Claude hier» – Codewort 17:43
# Umsetzung:
#   * EINE Seite (PLAY_PAGE, 639i), zwei Ansichten: /play zeigt nur die Kacheln (CSS über <html data-plv>), /play/sim nur den
#     bisherigen Inhalt. Nichts entfernt, nichts verschoben – dieselben Daten (/api/play), dieselben Rechte wie /play.
#   * Auf /play/sim leuchtet der Unterreiter «Spielen» (render_page(…, "play")); die Simulator-Ansicht der Live-Seite («📖 Geschichten
#     und Orte», 639zt) führt direkt nach /play/sim. Die Anleitung nennt den Weg «Mehr → Spielen → Simulator-Spiele».
# ----------------------------------------------------------------------------

# Programmtext in der ZIP (Muster 639zzo): PLAY_PAGE (639i) steht selbst in der ZIP - ohne ZIP fehlt dieser Teil einfach.
SPS_PY = r'''
SPS_TITLE = "Simulator games"
SPS_SUB = "Level, continue playing, stories, discover"
_HX_SPS = {SPS_TITLE: ("Simulator-Spiele", "Jeux du simulateur", "Giochi del simulatore", "Gieus dal simulatur"),
           SPS_SUB: ("Stufe, Weiterspielen, Geschichten, Entdecken", "Niveau, continuer, histoires, découvrir",
                     "Livello, continua, storie, scoprire", "Nivel, cuntinuar, istorgias, scuvrir")}
hx_register(_HX_SPS)

# the tile in the same style as the tile «Spielecke» (class pl-party, 639zzo), right after it
_SPS_AFTER = '</small></b></a>\n  <div class="u-bl u-pad" id="pl-lv" hidden></div>'
_SPS_TILE = ('</small></b></a>\n'
             '  <a class="u-pic u-wide pl-party" id="pl-simt" href="/play/sim"><span class="u-p" style="background:#2f5a48;color:#fff" aria-hidden="true">🖥</span>'
             '<b><span data-i18n="' + SPS_TITLE + '">' + SPS_TITLE + '</span>\n<small data-i18n="' + SPS_SUB + '">' + SPS_SUB + '</small></b></a>\n'
             '  <div class="u-bl u-pad" id="pl-lv" hidden></div>')
# two views of one page: /play = only the tiles, /play/sim = only the content of before (unchanged)
_SPS_CSS = ("html:not([data-plv=sim]) main>:not(.pl-party){display:none!important}"
            "html[data-plv=sim] main>.pl-party{display:none!important}\n")
SPS_OK = (PLAY_PAGE.count(_SPS_AFTER) == 1 and PLAY_PAGE.count("</style></head><body>") == 1 and 'id="pl-simt"' not in PLAY_PAGE
          and PLAY_PAGE.count('<html lang="en">') == 1 and PLAY_PAGE.count("\nconst ST = ") == 1)
if SPS_OK:
    PLAY_PAGE = (PLAY_PAGE.replace(_SPS_AFTER, _SPS_TILE, 1).replace("</style></head><body>", _SPS_CSS + "</style></head><body>", 1)
                 .replace("\nconst ST = ", "\nObject.assign(I18N.de, " + json.dumps({k: v[0] for k, v in _HX_SPS.items()}, ensure_ascii=False)
                          + ");\nconst ST = ", 1))

# the simulator view of the live page (639zt): «Stories and places» goes straight to the simulator games
_SPS_SIMV_A = '() => { location.href = "/play"; });'
if WEB_PAGE.count(_SPS_SIMV_A) == 1:
    WEB_PAGE = WEB_PAGE.replace(_SPS_SIMV_A, '() => { location.href = "/play/sim"; });', 1)


def sps_page(sim):
    """/play (tiles) or /play/sim (the content): the same page, only the view differs"""
    h_ = play_page()
    if sim:
        h_ = h_.replace('<html lang="', '<html data-plv="sim" lang="', 1)
    return h_


def _639zzzzzzzzzzzzzx_routes(app, reply, body):          # + 639zzzzzzzzzzzzzx: /play/sim (550 calls ROUTE_HOOKS once)
    from flask import Response

    @app.route("/play/sim")
    def play_sim_page_():
        return Response(sps_page(True), mimetype="text/html")


ROUTE_HOOKS.append(_639zzzzzzzzzzzzzx_routes)


# ---- the manual: «Mehr → Spielen → Simulator-Spiele» in the chapter «Geschichten» (639i), five languages --------------------------
def _sps_help(doc, lang):
    if not doc:
        return doc
    old = {"de": "Mehr → Spielen → bei", "en": "More → Play area → at", "fr": "Plus → Jouer → pour", "it": "Altro → Giocare → per",
           "rm": "Dapli → Giugar → tar"}.get(lang)
    new_ = old.replace(" → bei", " → " + _HX_SPS[SPS_TITLE][0] + " → bei") if lang == "de" else None
    if lang != "de" and old:
        L_ = {"fr": 1, "it": 2, "rm": 3}.get(lang)
        t_ = _HX_SPS[SPS_TITLE][L_] if L_ else SPS_TITLE
        a_, b_ = old.rsplit(" → ", 1)
        new_ = a_ + " → " + t_ + " → " + b_
    return doc.replace(old, new_, 1) if old and old in doc else doc


_hp_en_sps = HELP_PAGE.find('<div lang="en">')
if _hp_en_sps > 0:
    HELP_PAGE = _sps_help(HELP_PAGE[:_hp_en_sps], "de") + _sps_help(HELP_PAGE[_hp_en_sps:], "en")
for _L in ("fr", "it", "rm"):
    if HELP_X.get(_L):
        HELP_X[_L] = _sps_help(HELP_X[_L], _L)


def sps_selftest():
    assert SPS_OK, "PLAY_PAGE looks different - adjust part 639zzzzzzzzzzzzzx"
    assert PLAY_PAGE.index('id="pl-party"') < PLAY_PAGE.index('id="pl-simt"') < PLAY_PAGE.index('id="pl-lv"')
    assert PLAY_PAGE.count('u-wide pl-party"') == 2 and 'href="/play/sim"' in PLAY_PAGE
    assert 'data-plv="sim"' in sps_page(True) and 'data-plv="sim"' not in sps_page(False)
    assert "Simulator-Spiele" in sps_page(True) and "Stufe, Weiterspielen" in sps_page(False)
    assert 'location.href = "/play/sim"' in WEB_PAGE and 'location.href = "/play";' not in WEB_PAGE
    assert "Mehr → Spielen → Simulator-Spiele → bei" in HELP_PAGE and "More → Play area → Simulator games → at" in HELP_PAGE
    assert "ß" not in "".join(v[0] for v in _HX_SPS.values()) and all(TRX[L].get(SPS_TITLE) for L in ("fr", "it", "rm"))
    assert role_allows("kid", "/play/sim", "GET", {}) == role_allows("kid", "/play", "GET", {})
    return True


SELFTEST_EXTRA.append(("Play area: tiles «Spielecke» + «Simulator-Spiele», /play/sim (639zzzzzzzzzzzzzx)", sps_selftest))
'''
zd_exec(SPS_PY and "\n" * 25 + SPS_PY, "639zzzzzzzzzzzzzx_spielen_sim.py")   # same line numbers as this file
