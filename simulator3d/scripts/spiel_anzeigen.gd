extends RefCounted
## Nr. sim-62: welche Anzeige beim Gamen gerade nötig ist («Anzeigen»: Automatisch, Immer, Aus; Einstellung spiel_anzeigen).
## was:  ziel | kompass | uhr | aufgaben | auge | blinki | hund | schutz | titel | bilder | tasten
## lage: {"wert": Text, "steht": bool, "wichtig": bool}
## Ausserhalb von «Gamen» immer true: Anzeige wie bisher. Gerüst, die Regel «Automatisch» kommt mit Paket 2.

const STUFEN := ["auto", "immer", "aus"]


static func stufe(main) -> String:
	return main.spiel_anzeigen if main.spiel_anzeigen in STUFEN else "auto"


static func an(main, _was: String, lage := {}) -> bool:
	if main.gamen == null or not main.gamen.an() or bool(lage.get("wichtig", false)):
		return true
	return stufe(main) != "aus"
