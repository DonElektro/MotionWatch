#@ MoveEye – Teil 639zzzzzzzzzzzzzd: Menü-Durchsicht V1 / V2 (Besitzer 19.12.2026, Codewort) – Texte der neuen eindeutigen Namen
#@   (Wärmebild: Alarm / Bild / Ausrichtung, Anheben & Strom weg, Akku & Strom, Sabotage & Sicherung …). Wird von werkzeuge/bauen.py
#@   mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: web
#@ Einstieg: _HX_MD (Texte), md_selftest
#@ Überschreibt: –
#@ Startet: –
#@ Tests: md_selftest, werkzeuge/menue_gruppen_test.py
#@ Entscheide: Menü-Durchsicht V1 Namen + V2 Doppeltes als Links (Besitzer 19.12.2026, Codewort); nichts entfernt
# ----------------------------------------------------------------------------
_HX_MD = {
    "Thermal: alarm": ("Wärmebild: Alarm", "Image thermique : alarme", "Immagine termica: allarme", "Maletg termic: alarm"),
    "Thermal: picture": ("Wärmebild: Bild", "Image thermique : image", "Immagine termica: immagine", "Maletg termic: maletg"),
    "Thermal: alignment": ("Wärmebild: Ausrichtung", "Image thermique : alignement", "Immagine termica: allineamento",
                           "Maletg termic: orientaziun"),
    "Lifting & power cut": ("Anheben & Strom weg", "Soulèvement et coupure de courant", "Sollevamento e mancanza di corrente",
                            "Auzar e current davent"),
}
hx_register(_HX_MD)


def md_selftest():
    assert all(k in DE for k in _HX_MD) and all(TRX[x].get(k) for x in ("fr", "it", "rm") for k in _HX_MD), "texts in 5 languages"
    assert 't("Thermal: alarm")' in WEB_PAGE, "thermal parts named «Wärmebild: …»"
    return "names of the menu review"


SELFTEST_EXTRA.append(("Menu review: clear names (639zzzzzzzzzzzzzd)", md_selftest))
