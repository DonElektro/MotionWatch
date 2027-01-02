#@ MoveEye – Teil 639zzzzzzzzzzzzzg: «Ruhige Anzeige» (Besitzer 20.12.2026) – Schnellschalter behalten ihren Platz (grau statt weg,
#@   Antippen sagt warum), Status-Chips oben verschwinden erst nach 10 s, kürzere Texte behalten 10 s ihre Breite. Die Logik steht dort,
#@   wo sie hingehört (530 qsPaint / QS_GONE / QS_WHY / qsSteady / Chip-Halten, 570 App._sb / App._flow / App._qs_click / App._qs_why);
#@   hier nur die Übersetzungen fr / it / rm und der Selbsttest. Wird von werkzeuge/bauen.py mit den anderen Teilen zusammengesetzt.
#@ Thema: web, fenster
#@ Einstieg: _HX_RUHIG (hx_register), ruhig_selftest()
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/ruhige_anzeige_test.py, ruhig_selftest
#@ Entscheide: Ruhige Anzeige (Besitzer 20.12.2026, Codewort) – siehe unten wörtlich
# ----------------------------------------------------------------------------
# Entscheide des Besitzers (20.12.2026, wörtlich, Codewort bestätigt):
#   Knopf:    «Grau bleiben, Platz behalten (Empfohlen)» – antippen zeigt kurz, warum nicht verfügbar
#   Anzeigen: «Erst nach ca. 10 s weg verschwinden (Empfohlen)» – kurzes Flackern löst nichts aus
#   Ursache:  «Ja, mitsuchen (Empfohlen)» – echter Fehler → zuerst melden (nicht selbst beheben)
#   Wer:      «Du hier (mit Helfern) (Empfohlen)», in MoveEye 5.12.0 gebündelt; Webseite (Handy und iPad) und Desktop-Fenster.
# Dazu am 02.01.2027 (Codewort, Nr. moveeye-19): «Graue Tasten bleiben stehen, Reihenfolge einstellbar.» – gilt jetzt auch für Schalter, deren
#   Gerät fehlt (Lampe, IR-Licht, Wärmebild, Sprechen, Ansicht, Panorama, Demo, Mithören); vorher verschwanden sie nach 10 s.

_HX_RUHIG = {
    "the detection is off": ("die Erkennung ist aus", "la détection est coupée", "il rilevamento è spento", "la renconuschientscha è ora"),
    "the microphone delivers no sound just now": ("das Mikrofon liefert gerade keinen Ton", "le microphone ne fournit aucun son en ce moment",
                                                  "il microfono non fornisce alcun suono in questo momento", "il microfon na furnescha gist nagin tun"),
    "only while the simulator is connected": ("nur wenn der Simulator verbunden ist", "seulement quand le simulateur est connecté",
                                              "solo quando il simulatore è collegato", "mo cura ch'il simulatur è collià"),
}
hx_register(_HX_RUHIG)


def ruhig_selftest():
    """the pieces of the calm display are there (web: 530, window: 570) and every new text has fr / it / rm"""
    for k in _HX_RUHIG:
        for lang in ("fr", "it", "rm"):
            assert TRX[lang].get(k), f"ruhig: {lang} missing: {k}"
        assert DE.get(k), f"ruhig: de missing: {k}"
    for k in ("function qsSteady(", "const QS_GONE = [", "CHIP_HOLD_MS", 'classList.toggle("qsdis", dis)', "function qsWhy("):
        assert k in WEB_PAGE, f"ruhig: web page without {k}"
    assert CHIP_HOLD_S >= 10, "ruhig: badges must stay at least 10 s"
    # window (570 App._sb): the first call counts at once, then a badge goes only after CHIP_HOLD_S without its reason
    class _L:
        def config(self, **k):
            self.k = k
    fake = type("_RuhigApp", (), {})(); lb = _L(); fake.badges = {"b_x": lb}
    App._sb(fake, "b_x", "a", show=False); assert lb._show is False, "ruhig: first call at once"
    App._sb(fake, "b_x", "a", show=True); assert lb._show is True, "ruhig: appears at once"
    App._sb(fake, "b_x", "a", show=False); assert lb._show is True, "ruhig: 0 s away -> stays"
    lb._off_t -= CHIP_HOLD_S - 2; App._sb(fake, "b_x", "a", show=False); assert lb._show is True, "ruhig: 8 s away -> stays"
    App._sb(fake, "b_x", "a", show=True); App._sb(fake, "b_x", "a", show=False); assert lb._show is True, "ruhig: back -> counts anew"
    lb._off_t -= CHIP_HOLD_S + 2; App._sb(fake, "b_x", "a", show=False); assert lb._show is False, "ruhig: 12 s away -> gone"
    assert all(v in _HX_RUHIG for v in QS_WHY.values()), "ruhig: a reason without translation"
    return "quick switches grey in their place, badges 10 s, texts fr / it / rm"


SELFTEST_EXTRA.append(("Calm display: quick switches keep their place, badges 10 s (639zzzzzzzzzzzzzg)", ruhig_selftest))
