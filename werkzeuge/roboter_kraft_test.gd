extends SceneTree
## CI: --fixed-fps 120
## Test «Roboter-Labor: Grösse, Power-Mode, Springen» (Nr. sim-67, 29.12.2026), im echten Labor, ohne Bild. Geprüft:
##   · jede Variante bei 1× und 4× (drei auch bei 2×): Gewicht × 8 / × 64, steht, fährt; bei 2× / 4× mehr Weg als bei 1×; Power-Mode: noch mehr, die
##     Gelenke leuchten, aus = alles wie vorher; 1× ohne Power-Mode: die Steuerung rechnet direkt mit dem Modell
##   · 8-Segmenter: volle Kurve im Ring ohne Umfallen, steht vom Rücken auf (1× und 4×), der Raupengang kommt vorwärts
##   · Vierbeiner Pro: springt nur im Power-Mode, hoch und nach vorne, landet auf den Füssen (auch 4×)
##   · Bedienfeld: Knöpfe 1 × / 2 × / 4 ×, Power-Mode, Spezialkönnen; Grösse gespeichert, Power-Mode beim Öffnen aus
##   cd simulator3d && <godot> --headless --fixed-fps 120 --path . -s "$PWD/../werkzeuge/roboter_kraft_test.gd" [-- --nur 8,kp]
## Ende: «RoboterKraft-Test OK» oder «SCRIPT ERROR: RoboterKraft-Test: …» (Exit-Code 0 / 1).

const RL = preload("res://scripts/roboter_labor.gd")
const LAEUFER := ["8", "6", "4", "3", "2", "k4", "k6", "kp"]
const FAHRZEUGE := ["q4", "mover", "wagen"]

var main
var lab
var errs := []
var nur := []


func _initialize() -> void:
	var p := ProjectSettings.globalize_path("user://roboter_labor.json")
	if FileAccess.file_exists(p):
		DirAccess.remove_absolute(p)
	var a := OS.get_cmdline_user_args()
	var i := a.find("--nur")
	if i >= 0 and i + 1 < a.size():
		nur = Array(a[i + 1].split(","))
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main
	_lauf()


func ok(name: String, gut: bool, detail := "") -> void:
	print(("  ok   " if gut else "  FEHLER ") + name + ("" if detail == "" else "  (" + detail + ")"))
	if not gut:
		errs.append(name + ("" if detail == "" else " (" + detail + ")"))


func warte(s: float) -> void:
	for i in int(s * 120.0):
		await physics_frame


func hoch() -> float:
	return (lab.model.segment_xf(0).basis.y as Vector3).y


func dran(v: String) -> bool:
	return nur.is_empty() or v in nur


func _weg(v: String, g: float, power: bool, sek: float) -> float:
	"""so weit kommt er in sek Sekunden geradeaus"""
	lab.set_groesse(g)
	lab.set_power(power)
	await warte(0.8)
	var c: Vector3 = lab.model.com()
	if v in FAHRZEUGE:
		lab.manual = Vector3(0, 1, 0)
	else:
		lab.start_gang("auto")
	await warte(sek)
	var d: Vector3 = lab.model.com() - c
	lab.stop_all()
	return d.x


func _lauf() -> void:
	for i in 30:
		await process_frame
	lab = main.roboter
	lab.open()
	await warte(0.5)
	for v in LAEUFER + FAHRZEUGE:
		if not dran(v):
			continue
		print("== ", v)
		lab.set_variante(v)
		await warte(0.5)
		var fz: bool = v in FAHRZEUGE
		var sek := 2.5 if fz else 3.2
		var m1: float = lab.model.masse_echt()
		if not fz:
			ok(v + " 1×: die Steuerung hat das Modell selbst", lab.bew.m == lab.model)
		var w1: float = await _weg(v, 1.0, false, sek)
		var aus: Array = lab.model._leucht.filter(func(q): return q is StandardMaterial3D and q.emission_enabled)
		var wp: float = await _weg(v, 1.0, true, sek)
		var an: Array = lab.model._leucht
		ok(v + ": fährt, mit Power-Mode weiter", w1 > 0.05 and wp > w1 * 1.2, "%.2f / %.2f m" % [w1, wp])
		ok(v + ": die Gelenke leuchten nur im Power-Mode", aus.is_empty() and an.size() >= 4 and an.all(func(q): return q.visible if q is Node3D else q.emission_enabled), "%d" % an.size())
		for g in ([2.0, 4.0] if v in ["8", "kp", "q4"] else [4.0]):          # (kurz halten: läuft auf GitHub langsam)
			var wg: float = await _weg(v, g, false, sek if fz else sek * sqrt(g))
			ok(v + " %d×: Gewicht × %d" % [int(g), int(g * g * g)], is_equal_approx(snappedf(lab.model.masse_echt() / m1, 0.01), g * g * g), "%.1f kg" % lab.model.masse_echt())
			ok(v + " %d×: steht auf den Füssen, kommt weiter als 1×" % int(g), hoch() > 0.35 and wg > w1 * 1.1, "%.2f m, oben %.2f" % [wg, hoch()])
		lab.set_groesse(1.0)
		lab.set_power(false)
	if dran("8"):
		await _acht()
	if dran("kp"):
		await _pro()
	if nur.is_empty() or "feld" in nur:
		await _feld()
	_ende()


func _auf_ruecken() -> void:
	lab.stop_all()
	lab.bew.mode = ""
	lab.apply_pose("eingeklappt", true)
	var c: Vector3 = lab.model.com()
	var R := Basis(Vector3.RIGHT, PI)
	for b in lab.model.bodies:
		var rb: RigidBody3D = b["rb"]
		var x := rb.global_transform
		x = Transform3D(R * x.basis, c + R * (x.origin - c) + Vector3(0, 0.12 * lab.model.g, 0))
		rb.global_transform = x
		PhysicsServer3D.body_set_state(rb.get_rid(), PhysicsServer3D.BODY_STATE_TRANSFORM, x)
	await warte(1.5 * sqrt(lab.model.g))


func _acht() -> void:
	print("== 8-Segmenter")
	lab.set_variante("8")
	await warte(0.5)
	for g in [1.0, 4.0]:
		lab.set_groesse(g)
		await _auf_ruecken()
		var u0: float = lab.bew._oben()
		lab.start_ablauf("aufstehen")
		await warte(12.0 * sqrt(g))
		ok("8 %d×: steht vom Rücken auf" % int(g), u0 < -0.8 and lab.bew._oben() > 0.9 and lab.model.com().y / g > 0.07, "%.2f → %.2f" % [u0, lab.bew._oben()])
	lab.set_groesse(1.0)
	lab.reset()
	await warte(1.0)
	lab.bew.tempo = 0.12
	var c: Vector3 = lab.model.com()
	lab.start_gang("raupe")
	await warte(6.0)
	ok("8: der Raupengang kommt vorwärts", lab.model.com().x - c.x > 0.36, "%.1f cm/s bei Tempo 12" % ((lab.model.com().x - c.x) / 6.0 * 100.0))
	lab.bew.tempo = 0.06
	lab.stop_all()
	lab.apply_pose("ring", true)
	await warte(1.5)
	lab.bew.start_ring()
	lab.manual = Vector3(0, 1, 1)
	var am := 0.0
	for i in 960:
		await physics_frame
		am = maxf(am, absf(lab.bew.ring_lean))
	ok("8: volle Kurve im Ring, ohne umzufallen", am < 40.0 and lab.model.latch["state"] == "locked", "Neigung höchstens %.0f°" % am)
	lab.stop_all()


func _pro() -> void:
	print("== Vierbeiner Pro")
	lab.set_variante("kp")
	await warte(1.0)
	lab.spezial()
	ok("Pro ohne Power-Mode: springt nicht, sagt es", lab.bew.mode != "sprung")
	for g in [1.0, 4.0]:
		lab.set_groesse(g)
		lab.set_power(true)
		for vor in [0.0, 1.0]:
			lab.reset()
			await warte(1.5 * sqrt(g))
			lab.manual = Vector3(0, vor, 0)
			lab.bew.cmd = lab.manual
			var u0: int = lab.bew.umgefallen
			lab.spezial()
			ok("Pro %d×: springt" % int(g), lab.bew.mode == "sprung")
			for i in int(700 * sqrt(g)):
				await physics_frame
				if lab.bew.mode != "sprung":
					break
			lab.manual = Vector3.ZERO
			await warte(0.5)
			var s = lab.bew.sprung
			ok("Pro %d×: %s, landet auf den Füssen" % [int(g), "nach vorne" if vor > 0.0 else "hoch"], (s.weit > 0.6 if vor > 0.0 else s.hoch > 0.4) and lab.bew.umgefallen == u0 and hoch() > 0.9,
					"hoch %.2f m, weit %.2f m" % [s.hoch * g, s.weit * g])
	lab.set_groesse(1.0)
	lab.set_power(false)


func _feld() -> void:
	print("== Bedienfeld")
	lab.set_variante("8")
	await warte(0.5)
	(lab._w["groesse_2"] as Button).pressed.emit()
	(lab._w["power_btn"] as Button).pressed.emit()
	await warte(0.5)
	ok("Knöpfe: 2 × und Power-Mode", lab.groesse == 2.0 and lab.model.g == 2.0 and lab.power and lab.model.power)
	lab._save_store()
	lab.close()
	await process_frame
	lab.open()
	await warte(0.5)
	ok("neu geöffnet: Grösse bleibt, Power-Mode aus", lab.groesse == 2.0 and lab.model.g == 2.0 and not lab.power)
	var d: Dictionary = lab.control({"do": "groesse", "value": 1.0})
	ok("Steuerbefehl: Grösse 1", lab.model.g == 1.0 and d.get("groesse") == 1.0)
	lab.set_variante("q4")
	await warte(0.3)
	ok("Fahrzeug: gleiche Knöpfe, Quad mit Springen und Turbo", lab._w.has("groesse_4") and lab._w.has("power_btn") and lab._w.has("spezial_btn") and lab._w.has("turbo_btn"))
	lab.set_variante("wagen")
	await warte(0.3)
	ok("Wanderwagen: ohne Spezialkönnen", lab._w.has("power_btn") and not lab._w.has("spezial_btn") and not lab._w.has("turbo_btn"))


func _ende() -> void:
	if errs.is_empty():
		print("RoboterKraft-Test OK")
	else:
		printerr("SCRIPT ERROR: RoboterKraft-Test: " + "; ".join(errs))
	quit(0 if errs.is_empty() else 1)
