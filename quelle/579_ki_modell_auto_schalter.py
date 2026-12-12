#@ MoveEye – Teil 579: Schalter «Eigenes Modell von selbst aktualisieren» (Teil 196) für Web und Fenster. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: erkennung, programm, web
#@ Einstieg: Eintrag ai_own_auto in TOGGLES (Teil 196)
#@ Überschreibt: –
#@ Startet: –
#@ Tests: –
#@ Entscheide: –
TOGGLES.extend([
    ("AI detection", "ai_own_auto", "Own model: update by itself (checks daily, installs a new model only if its evaluation is not worse)"),
])
