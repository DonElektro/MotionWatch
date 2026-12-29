extends Node
## Nr. sim-62 (Besitzer 29.12.2026): «Gamen» oder «MoveEye testen». EINE Stelle entscheidet, ob der Rahmen des Simulators
## (Bedienfeld, Leiste, Fenster, Handy-Leisten) versteckt ist: versteckt(). Die Teile fragen hier, sie verstecken nie selbst.
## Gerüst: bis Paket 1 fertig ist, gilt überall «testen», also genau wie bisher.

var main
var _offen := false                # fenster_zeigen(true): alles kurz zurück


func an() -> bool:
	"""«Gamen» gewählt, und der TV-Modus ist aus"""
	return main != null and main.start_wahl == "gamen" and not (main.tv != null and main.tv.on)


func versteckt() -> bool:
	"""den Rahmen des Simulators jetzt verstecken?"""
	return an() and not _offen


func waehlen(was: String) -> void:
	"""«gamen» oder «testen»; wird gemerkt"""
	if not was in ["gamen", "testen"]:
		return
	main.start_wahl = was
	_offen = false
	main._settings_dirty = true


func startbild() -> void:
	"""die zwei Knöpfe; auch das Ziel von «Beenden» beim Gamen (Paket 1)"""
	pass


func fenster_zeigen(v: bool) -> void:
	_offen = v
