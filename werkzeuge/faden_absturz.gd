extends SceneTree
## Nachweis (kein CI-Test, darf abstürzen): zwei Fäden bauen gleichzeitig mit denselben festen Listen. In Godot 4.3 schreibt «for e in LISTE»
## auf einer const-Liste einen gemeinsamen Zwischenwert; lesen zwei Fäden zugleich, stimmt die Zählung nicht mehr, und das Programm stürzt ab.
##   cd simulator3d && timeout 60 <godot> --headless --path . -s "$PWD/../werkzeuge/faden_absturz.gd" -- liste|haus|haus_sperre [Sekunden] [Stufe]
## liste = nur die nackte Schleife, haus = Häuser wie in haeuser_einbau.gd ohne Sperre, haus_sperre = dasselbe mit scripts/faden_sperre.gd
## Ausgabe: «Condition "!success"» oder Absturz = Problem da, «UEBERLEBT» ohne ERROR = gut.

const LISTE := [[1, [2, 3]], [4, [5, 6]], [7, [8, 9]]]
const MODULE := ["haeuser_aussen", "haeuser_dorf", "haeuser_berg", "haeuser_gast"]
var sperre: GDScript = null
var gebaut := [0, 0]
var stufe := 0


func _liste(_i: int) -> void:
	for e in LISTE:
		gebaut[0] += e[1][0]


func _haus(i: int) -> void:
	var m = load("res://scripts/%s.gd" % MODULE[i % MODULE.size()])
	var art: String = m.ARTEN[(i / MODULE.size()) % m.ARTEN.size()]
	m.baue(art, {"saat": 0.1}, stufe)


func _lauf(f: Callable, ms: int, wer: int) -> void:
	var t0 := Time.get_ticks_msec()
	var i := 0
	while Time.get_ticks_msec() - t0 < ms:
		f.call(i)
		i += 1
		gebaut[wer] += 1


func _initialize() -> void:
	var a := OS.get_cmdline_user_args()
	var art := a[0] if a.size() > 0 else "haus"
	var ms := int(float(a[1]) * 1000.0) if a.size() > 1 else 15000
	stufe = int(a[2]) if a.size() > 2 else 0
	for n in MODULE:
		load("res://scripts/%s.gd" % n)
	if art == "haus_sperre":                                  # viele kurze Aufträge, wie im Spiel
		sperre = load("res://scripts/faden_sperre.gd")
		var t0 := Time.get_ticks_msec()
		var i := 0
		while Time.get_ticks_msec() - t0 < ms:
			if sperre.los("haus", _haus.bind(i)) >= 0:
				gebaut[1] += 1
			sperre.haupt("haus")
			_haus(i + 1)
			gebaut[0] += 1
			i += 1
		sperre.haupt("haus")
	else:
		var f := _liste if art == "liste" else _haus
		var id := WorkerThreadPool.add_task(_lauf.bind(f, ms, 1))
		_lauf(f, ms, 0)
		WorkerThreadPool.wait_for_task_completion(id)
	print("UEBERLEBT ", gebaut)
	quit()
