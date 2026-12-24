"""Was die Stimme sagt, wenn es vom Untertitel abweicht (Besitzer 23.12.2026: eigene Sprechfassung bei «=», «/», «(C)»; Sätze mit
wechselndem Inhalt ohne den wechselnden Teil). Der Untertitel bleibt immer wie im Spiel."""
import re

# Text im Spiel -> gesprochen
SPRICH = {
    "Massstab 1:25 000. Eine Linie mit Bleistift. Und am Rand: «G+T».": "Massstab eins zu fünfundzwanzigtausend. Eine Linie mit Bleistift. Und am Rand: Ge plus Te.",
    "Ein Karabiner. Da ist etwas eingeritzt: «G+T 74».": "Ein Karabiner. Da ist etwas eingeritzt: Ge plus Te, vierundsiebzig.",
    "Ein Karabiner. Da ist etwas eingeritzt: «G+T 00».": "Ein Karabiner. Da ist etwas eingeritzt: Ge plus Te, null null.",
    "Luftfeuchtigkeit 94 Prozent. Rutschgefahr: hoch. Stimmung: abenteuerlich.": "Luftfeuchtigkeit vierundneunzig Prozent. Rutschgefahr: hoch. Stimmung: abenteuerlich.",
    "Zuerst I, dann II, dann III.": "Zuerst eins, dann zwei, dann drei.",
    "Die Zeichen am Fels haben Nummern: I, II, III. In dieser Reihenfolge.": "Die Zeichen am Fels haben Nummern: eins, zwei, drei. In dieser Reihenfolge.",
    "Lauf auf den ersten Stein zu und spring (Leertaste / Springen) – der nächste Stein ist nah.": "Lauf auf den ersten Stein zu und spring. Der nächste Stein ist nah.",
    "Am Haken: Aktion = einhängen. Danach an der Kante: Aktion = hochklettern.": "Am Haken: Aktion zum Einhängen. Danach an der Kante: Aktion zum Hochklettern.",
    "Die Böe hat dich erwischt! Zieh dich hoch (Springen tippen)!": "Die Böe hat dich erwischt! Zieh dich hoch! Springen tippen!",
    "Tippen! Immer wieder Springen / Greifen – nicht loslassen!": "Tippen! Immer wieder Springen oder Greifen. Nicht loslassen!",
    "Vor der Stufe: Aktion = hochklettern.": "Vor der Stufe: Aktion zum Hochklettern.",
    "Ducken: C oder ✚ ↓. Festhalten: Aktion. Fliegen: nicht empfohlen.": "Ducken: Taste Zeh, oder Steuerkreuz nach unten. Festhalten: Aktion. Fliegen: nicht empfohlen.",
    "Kommt die Warnung, duck dich (C) oder halt dich fest (Aktion), bis die Böe vorbei ist.": "Kommt die Warnung, duck dich oder halt dich fest, bis die Böe vorbei ist.",
    "Am Anfang der Schneide: Aktion. Dann vorwärts und mit links / rechts das Gleichgewicht halten.": "Am Anfang der Schneide: Aktion. Dann vorwärts, und mit links und rechts das Gleichgewicht halten.",
    "Ziel gespeichert. Gipfel: 55 Höhenmeter. Licht: in einer Stunde.": "Ziel gespeichert. Gipfel: fünfundfünfzig Höhenmeter. Licht: in einer Stunde.",
    "Da ist noch ein Umschlag. «Für G.» – andere Schrift.": "Da ist noch ein Umschlag. Für Ge. Andere Schrift.",
    "Zu niedrig. Kriechen! (C – zweimal; Handy: Ducken)": "Zu niedrig. Kriechen! Zweimal ducken.",
    "Zu eng. Seitwärts durchzwängen (Aktion).": "Zu eng. Seitwärts durchzwängen: Aktion.",
    "Eine Lücke! Nur mit einem Sprung (Leertaste).": "Eine Lücke! Nur mit einem Sprung.",
    "Hier ist der Vorhang dünn. Ducken (C) – dann an der Wand entlang.": "Hier ist der Vorhang dünn. Ducken, dann an der Wand entlang.",
    "Luftzug, 3 Grad kälter. Hinter dieser Wand ist kein Berg. Da ist … draussen.": "Luftzug, drei Grad kälter. Hinter dieser Wand ist kein Berg. Da ist, draussen.",
    "Am Riss: Aktion = «Maggie, such!». Oder Taste H (Handy: Pfote) – dann steuerst du Maggie selbst.":
        "Am Riss: Aktion, und Maggie sucht. Oder du steuerst Maggie selbst: Taste Ha, am Handy die Pfote.",
    "Stirnlampe an. Und wo es niedrig wird: kriechen (C, Handy: Ducken).": "Stirnlampe an. Und wo es niedrig wird: kriechen.",
    "Zu niedrig zum Gehen: zweimal C (Handy: Ducken, dann Kriechen).": "Zu niedrig zum Gehen: zuerst ducken, dann kriechen.",
    "Am Ende: Aktion = seitwärts durchzwängen.": "Am Ende: Aktion, und seitwärts durchzwängen.",
    "Tagebuchseite 1: drei Steine, und oben ein kleiner Zeiger.": "Tagebuchseite eins: drei Steine, und oben ein kleiner Zeiger.",
    "Ganz vorne an der Kante: Aktion = «Maggie hinunterheben».": "Ganz vorne an der Kante: Aktion, um Maggie hinunterzuheben.",
    "Nah am Bruch: Aktion = «Maggie, such die Spur!».": "Nah am Bruch: Aktion, dann sucht Maggie die Spur.",
    "Am Stamm: Aktion = balancieren. Gegensteuern mit A / D.": "Am Stamm: Aktion zum Balancieren. Gegensteuern mit links und rechts.",
    "Am Brett: Aktion = balancieren. Gegensteuern mit A / D.": "Am Brett: Aktion zum Balancieren. Gegensteuern mit links und rechts.",
    "Seite 2, Rückseite: in der dicksten Arve. Umarme jede – zähl die Armlängen.": "Seite zwei, Rückseite: in der dicksten Arve. Umarme jede, zähl die Armlängen.",
    "Am Spalt: Aktion = «Maggie, hol das Seil!». Als Maggie: Leertaste über den Spalt, dann am Seil Aktion.":
        "Am Spalt: Aktion, dann holt Maggie das Seil. Oder als Maggie: über den Spalt springen, dann am Seil Aktion.",
    "Seite 3, am Rand: nur auf die hellen Steine. Die dunklen sind grün und glatt.": "Seite drei, am Rand: nur auf die hellen Steine. Die dunklen sind grün und glatt.",
    "Ich schlage eine Pause vor. Und dann die Skizze von Seite 4.": "Ich schlage eine Pause vor. Und dann die Skizze von Seite vier.",
    "Die Steinbank am Feuerring: Aktion = sitzen. Maggie legt sich hin.": "Die Steinbank am Feuerring: Aktion zum Sitzen. Maggie legt sich hin.",
    "Aktion = warten. Die Zeit läuft schneller.": "Aktion zum Warten. Die Zeit läuft schneller.",
    "Vor jedem Sprung kurz stehen bleiben. Dann Leertaste (Handy: Springen).": "Vor jedem Sprung kurz stehen bleiben. Dann springen.",
    "Brrr! Da ist der Vorhang dick. Klatschnass – zurück.": "Da ist der Vorhang dick. Klatschnass, zurück.",
    "Halt durch … halt durch!": "Halte durch! Halte durch!",
    "Toni … T wie Toni.": "Toni. Te, wie Toni.",
    "Eins …": "Eins!", "Zwei …": "Zwei!", "Drei …": "Drei!",
    "Eingehängt! Ich sichere.": "Eingehängt! Ich sichere.",
    # mit wechselndem Inhalt ({…} bleibt hier stehen): ohne den wechselnden Teil
    "Kompass: Kurs {kurs}°. Halte die gelbe Marke in der Mitte – das Couloir hinauf.": "Halte die gelbe Marke in der Mitte. Das Couloir hinauf.",
    "Neben Lia, mit Blick nach Osten. Hinsetzen: {sitz_taste}.": "Neben Lia, mit Blick nach Osten. Hinsetzen: Aktion.",
    "G plus T. Und darunter: L plus {name}.": "Ge plus Te.",
    "«Wer das hier liest, hat meine Karte, meine Steinmannli und meine Dose gefunden. Dann bist es du, {name}.»":
        "Wer das hier liest, hat meine Karte, meine Steinmannli und meine Dose gefunden. Dann bist es du.",
}
for _nr, _z, _a, _b in (("I", "G", "eine Eins", "ein Ge"), ("II", "+", "eine Zwei", "ein Plus"), ("III", "T", "eine Drei", "ein Te")):
    SPRICH["Unter dem Moos: «%s» – und daneben «%s»." % (_nr, _z)] = "Unter dem Moos: %s, und daneben %s." % (_a, _b)
# Wörter, die Piper sonst falsch liest
WORT = [(r"\bMoveEye\b", "Muhv Ai"), (r"\bIR-Licht\b", "Infrarotlicht"), (r"\bCouloir\b", "Kulwahr"), (r"\bTeam\b", "Tihm"), (r"\bEfeu\b", "Ehfoi"), (r"Arvennüsschen", "Arven-Nüsschen"), (r"Riedspitz", "Ried-Spitz"),
        # «ss» nach langem Vokal: das deutsche Modell braucht «ß» (sonst «Füsse» wie «Küsse»)
        (r"\b(Fu|fu|Fü|fü|Grö|grö|Gro|gro)ss(?!piel)", r"\1ß"), (r"([Dd]rau|[Aa]u|bei|[Gg]ei|flie|Flo)ss(?=en|t|\b)", r"\1ß"), (r"([Ww]ei)ss", r"\1ß"),
        (r"\bMassstab", "Maßstab"),
        (r"\bG wie\b", "Ge wie"), (r"\bT wie\b", "Te wie")]


def sprich(text):
    s = SPRICH.get(text, text)
    s = re.sub(r"[«»]", "", s)
    s = re.sub(r"\s*…\s*(?=[.!?]|$)", ".", s).replace(" … ", ", ").replace("…", ",")
    s = s.replace(" – ", ", ").replace(" –", ",")
    s = re.sub(r",\s*,", ",", s)
    s = re.sub(r"([.!?:]),", r"\1", s).strip(" ,")
    for a, b in WORT:
        s = re.sub(a, b, s)
    if s and s[-1] not in ".!?":
        s += "."
    return s


def muster(text):
    """[Anfang, Ende] um den wechselnden Teil, None = fester Text"""
    m = re.search(r"\{\w+\}", text)
    return [text[:m.start()], text[m.end():]] if m else None
