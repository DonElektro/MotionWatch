#@ MoveEye – Teil 639zzzzzzzzxs: gemeinsame Belegung «Kanex steuert MoveEye»: Tasten, Rad, Menü-Tasten und Haltezeiten, einmal für die Webseite (iPhone) und das Pi (Fenster). Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: hardware, programm, web, fenster
#@ Einstieg: KNX_KEYS, KNX_WHEEL, KNX_MENU, KNX_T, knx_json(L)
#@ Überschreibt: –
#@ Startet: –
#@ Tests: knx_selftest
#@ Entscheide: eine Belegung für Kanex und andere Controller auf beiden Wegen; der Controller schaltet den Schutz nie, auch nicht im Menü;
#@    am PS5-Controller bleibt seine Belegung (Besitzer 31.12.2026, freigegeben, Nr. moveeye-14); Not-Aus mit Menu + B (Nr. moveeye-15)
# ----------------------------------------------------------------------------
# Nur Daten, damit Webseite und Pi nie auseinanderlaufen. Tasten-Namen wie überall (MWPad 542, PADPI_BUTTONS): a b x y l1 r1 l2 r2 start ls rs.
# Der Kanex GoPlay Sidekick hat kein verlässliches Kreuz, kein Select und kein Stick-Drücken: darum kommt hier nichts davon vor.
# ----------------------------------------------------------------------------
KNX_PY = r'''
KNX_KEYS = (("ls", "head", "Turn the head"), ("rs", "head_fine", "Turn the head finely"), ("a", "photo", "Photo"), ("b", "center", "Head to the centre"),
            ("x", "follow", "Follow on / off"), ("y", "video", "Video start / stop"), ("r1", "view", "Camera view"), ("l2", "zoom_out", "Zoom out"),
            ("r2", "zoom_in", "Zoom in"), ("l1", "wheel", "Hold: wheel"), ("start", "menu", "Menu (hold: show the buttons)"))
# the wheel: 8 fields, the first on top, then clockwise. The protection is never in here
KNX_WHEEL = (("light", "💡", "White light"), ("ir", "🔴", "Infrared"), ("nv", "🌙", "Night vision"), ("thermal", "🌡", "Thermal image"),
             ("marks", "🏷", "Marks"), ("patrol", "⇄", "Patrol"), ("listen", "🎧", "Listen in"), ("radio", "📻", "Radio"))
KNX_MENU = (("ls", "choose", "Choose"), ("a", "open", "Open"), ("b", "back", "Back"), ("l2", "tab_prev", "Tab to the left"), ("r2", "tab_next", "Tab to the right"),
            ("rs", "scroll", "Scroll"))
# emergency stop of the servos (Nr. moveeye-15): Menu held, B in addition, together «estop» seconds. While Menu is held B does nothing else.
# Release only on the screen, with the question. Works on both ways, also with an open menu
KNX_ESTOP = ("start", "b", "Hold Menu + B: emergency stop")
KNX_T = {"estop": 1.0, "long": 0.8, "wheel_dead": 0.45, "dead": 0.15, "fine": 0.25, "rep0": 0.4, "rep": 0.16}     # seconds / parts of the way of the stick
_HX_KNX = {
    "Turn the head finely": ("Kopf fein drehen", "Tourner la tête finement", "Girare la testa con precisione", "Volver il chau fin"),
    "Zoom out": ("Zoom weg", "Zoom arrière", "Zoom indietro", "Zoom enavos"),
    "Zoom in": ("Zoom heran", "Zoom avant", "Zoom avanti", "Zoom enavant"),
    "Hold: wheel": ("Halten: Rad", "Maintenir : roue", "Tenere premuto: ruota", "Tegnair: roda"),
    "Menu (hold: show the buttons)": ("Menü (halten: Belegung)", "Menu (maintenir : touches)", "Menu (tenere premuto: tasti)", "Menu (tegnair: tastas)"),
    "Hold Menu + B: emergency stop": ("Menu + B halten: Not-Aus", "Maintenir Menu + B : arrêt d'urgence", "Tenere premuti Menu + B: arresto d'emergenza", "Tegnair Menu + B: stop d'urgenza"),
    "Infrared": ("Infrarot", "Infrarouge", "Infrarosso", "Infracotschen"),
    "Night vision": ("Nachtsicht", "Vision nocturne", "Visione notturna", "Visiun da notg"),
    "Marks": ("Markierungen", "Marquages", "Marcature", "Marcaziuns"),
    "Listen in": ("Mithören", "Écouter", "Ascoltare", "Tadlar"),
    "Choose": ("Wählen", "Choisir", "Scegliere", "Tscherner"),
    "Tab to the left": ("Reiter nach links", "Onglet à gauche", "Scheda a sinistra", "Register a sanestra"),
    "Tab to the right": ("Reiter nach rechts", "Onglet à droite", "Scheda a destra", "Register a dretga"),
    "Scroll": ("Rollen", "Défiler", "Scorrere", "Rullar"),
}
hx_register(_HX_KNX)


def knx_json(L=None):
    """the same tables for the web page, texts in the language"""
    f = lambda T: [[r[0], r[1]] + [tr(x, L) for x in r[2:]] for r in T]
    return {"keys": f(KNX_KEYS), "wheel": [[k, i, tr(n, L)] for k, i, n in KNX_WHEEL], "menu": f(KNX_MENU), "estop": f((("start", "b") + KNX_ESTOP[2:],))[0], "t": dict(KNX_T)}


def knx_selftest():
    alle = [r[1] for r in KNX_KEYS] + [r[0] for r in KNX_WHEEL] + [r[1] for r in KNX_MENU]
    assert len(KNX_WHEEL) == 8 and len({r[0] for r in KNX_KEYS}) == len(KNX_KEYS), "8 fields, every button once"
    assert not any(w in a for a in alle for w in ("arm", "protect", "siren", "alarm")), "never the protection"
    assert not {"select", "l3", "r3", "up", "down", "left", "right"} & {r[0] for r in KNX_KEYS + KNX_MENU}, "only buttons the Kanex has"
    for L in ("de", "fr", "it", "rm"):
        for r in KNX_KEYS + KNX_MENU + (KNX_ESTOP,) + tuple((a, b, c) for a, b, c in KNX_WHEEL):
            assert tr(r[2], L) and (L != "de" or tr(r[2], L) != r[2] or r[2] in ("Radio",)), "text %s %s" % (L, r[2])
    return "%d buttons, 8 fields, menu, 5 languages, never the protection" % len(KNX_KEYS)


SELFTEST_EXTRA.append(("Controller «Kanex»: one table for the page and the Pi (639zzzzzzzzxs)", knx_selftest))
'''
zd_exec(KNX_PY and "\n" * 13 + KNX_PY, "639zzzzzzzzxs_kanex_belegung.py")   # same line numbers as this file
