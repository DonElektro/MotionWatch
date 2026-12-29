extends PanelContainer
## Nr. sim-62: überall dieselbe Pause: Weiter · (Extras) · Karte · Spielstand · Optionen · Beenden.
## angaben: {"spiel": id, "zeile": Text, "weiter": Callable, "ende": Callable, "text": Callable (Steuerung),
##           "extras": [[Text, Symbol, Callable, blau]], "karte": Callable oder null, "spielstand": bool,
##           "optionen": {"spiel": [Control], "anzeigen": [Control]}}
## Feste Knotennamen: weiter, karte, spielstand, optionen, beenden, steuerung, y_umkehren, pflanzen_spiel, kindermodus, fundbuch_auf.
## Gerüst, der Inhalt kommt mit Paket 2.

var main
var angaben := {}


static func bauen(m, a: Dictionary) -> Control:
	var p = load("res://scripts/spiel_pause.gd").new()
	p.main = m
	p.angaben = a
	return p


func zurueck() -> bool:
	"""B / Esc: eine Unterseite zu; false = schon im Hauptmenü"""
	return false


func auffrischen() -> void:
	"""die Schalter zeigen, was gilt"""
	pass
