extends SceneTree
## Test «Story-Figuren behalten ihr Aussehen» (Integrator 30.11.2026), ohne Bild, mit der echten Welt (main.tscn):
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/story_figuren_test.gd" -- --no-update --no-tour
## Fehler seit «Spielfigur immer schön» (Sim 3.86.0): Lia war grauhaarig mit grüner Jacke. Die Story-Figuren der Grossvater-
## Kapitel (kit_abenteuer.gd _person, npc_look «schoen») bekamen den Zufalls-Stil eines Passanten (menschen_stil.gd) und bei
## der MakeHuman-Figur zufällig Geschlecht, Frisur und Haarfarbe. Geprüft wird, wie _person sie baut (npc_look + Jacke als
## player_color), in Lite und in «schön», jeweils mehrmals (Zufall):
##   1. Lia: Jacke genau die des Kapitels, Frau, lange Haare (die MakeHuman-Figur hat keinen Zopf), Haare in ihrer Farbe (nie grau)
##   2. Grossvater und Toni: Jacke des Kapitels, Mann
##   3. STORY_LOOK in kit_abenteuer.gd kennt Lia / Grossvater / Toni; ein Passant bekommt weiter den Zufalls-Stil
## Ende: «Story-Figuren-Test OK» oder «SCRIPT ERROR: Story-Figuren-Test: …» (Exit-Code 0 / 1).

const FM = preload("res://scripts/figur_mensch.gd")
const FPf = preload("res://scripts/figur_pflicht.gd")
const Quality = preload("res://scripts/quality.gd")
const KA = preload("res://scripts/kit_abenteuer.gd")

var main
var errs := []
var n_ok := 0


func ok(what: String, cond: bool) -> void:
	if cond:
		n_ok += 1
		print("  ok ", what)
	else:
		errs.append(what)
		print("  FEHLER ", what)


func _initialize() -> void:
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main
	_run.call_deferred()


func wait(s: float) -> void:
	await create_timer(s, true, false, true).timeout


func _look(id: String, kopf: String) -> Dictionary:
	"""npc_look as kit_abenteuer.gd _person builds it (look of the chapter + STORY_LOOK + hair style from «kopf»)"""
	var lk := {"kopf": kopf, "pack": true, "trousers": Color(0.18, 0.2, 0.24), "umbrella": false, "lamp": "", "schoen": true}
	for k in (KA.STORY_LOOK.get(id, {}) as Dictionary):
		lk[k] = KA.STORY_LOOK[id][k]
	var h: String = {"zopf": "lang", "lang": "lang", "kurz": "kurz"}.get(kopf, "")
	if h != "":
		lk["haar"] = h
	return lk


func _person(id: String, kopf: String, jacke: Color) -> Node3D:
	var a = main.Actor.new()
	a.player_color = jacke                                  # as kit_parcours / erlebniswelt actor(): the jacket of the chapter
	main.Actor.npc_look = _look(id, kopf)
	main.add_child(a)
	a.setup(main, "person", Vector3(2, 0, -5), Vector3(4, 0, -5), 1.2)
	main.Actor.npc_look = {}
	return a


func _grau(c: Color) -> bool:
	return absf(c.r - c.g) < 0.06 and absf(c.g - c.b) < 0.06 and c.v > 0.45


func _run() -> void:
	await wait(2.0)
	main.eco_idle = false
	main.control({"action": "set", "id": "auto", "value": false})
	FPf.laden_mode = "aus"
	ok("Menschen-Paket im Repository da", FM.mpack_path() != "")
	ok("STORY_LOOK: Lia Frau mit eigener Haarfarbe, Grossvater und Toni Männer",
		str(KA.STORY_LOOK["lia"]["sex"]) == "f" and (KA.STORY_LOOK["lia"]["haarfarbe"] as Array).size() == 3
		and str(KA.STORY_LOOK["gv"]["sex"]) == "m" and str(KA.STORY_LOOK["toni"]["sex"]) == "m")
	var rot := Color(0.86, 0.35, 0.3)                       # Lia's jacket in kit_k2 / k3 / k6 data
	var hf: Array = KA.STORY_LOOK["lia"]["haarfarbe"]
	var lia_haar := Color(float(hf[0]), float(hf[1]), float(hf[2]))
	for st in [[true, "simple"], [false, "nice"]]:
		Quality.set_lite(st[0])
		main.quality = st[1]
		var name_ := ("Lite + " if st[0] else "") + str(st[1])
		var bad_j := 0
		var bad_s := 0
		var bad_h := 0
		var bad_hk := 0
		var mensch := 0
		for i in range(6):                                  # several times: the old way was chance
			var a = _person("lia", "zopf", rot)
			if not (a._jacket_c as Color).is_equal_approx(rot):
				bad_j += 1
			if a.sex != "f":
				bad_s += 1
			if a.fig != null and (a.fig as Object).get_script() == FM:
				mensch += 1
				if str(a.fig.hair_key) != "lang":
					bad_hk += 1
				var hc: Color = a.fig._p.get("hair", Color.BLACK)
				if not hc.is_equal_approx(lia_haar) or _grau(hc):
					bad_h += 1
			a.queue_free()
			await process_frame
		ok("%s: Lia ist die MakeHuman-Figur (6 von 6)" % name_, mensch == 6)
		ok("%s: Lia hat ihre rote Jacke (nie den Stil eines Passanten) – %d falsch" % [name_, bad_j], bad_j == 0)
		ok("%s: Lia ist eine Frau – %d falsch" % [name_, bad_s], bad_s == 0)
		ok("%s: Lia hat lange Haare (kein Zopf im Paket) – %d falsch" % [name_, bad_hk], bad_hk == 0)
		ok("%s: Lias Haarfarbe, nie grau – %d falsch" % [name_, bad_h], bad_h == 0)
		var gv = _person("gv", "hut", Color(0.55, 0.32, 0.18))
		ok("%s: Grossvater: Jacke des Kapitels, Mann" % name_, (gv._jacket_c as Color).is_equal_approx(Color(0.55, 0.32, 0.18)) and gv.sex == "m")
		var to = _person("toni", "muetze", Color(0.25, 0.4, 0.62))
		ok("%s: Toni: Jacke des Kapitels, Mann" % name_, (to._jacket_c as Color).is_equal_approx(Color(0.25, 0.4, 0.62)) and to.sex == "m")
		gv.queue_free()
		to.queue_free()
		await process_frame
	# a passer-by keeps the random style (menschen_stil.gd)
	Quality.set_lite(false)
	main.quality = "nice"
	var andere := 0
	for i in range(8):
		var v = main.Actor.new()
		v.player_color = rot
		main.add_child(v)
		v.setup(main, "person", Vector3(2, 0, -5), Vector3(4, 0, -5), 1.2)
		if not (v._jacket_c as Color).is_equal_approx(rot):
			andere += 1
		v.queue_free()
		await process_frame
	ok("Passant (ohne «schoen»): Kleider weiter aus dem Zufalls-Stil (%d von 8 anders)" % andere, andere > 0)
	FPf.laden_mode = ""
	await wait(0.3)
	print("Story-Figuren-Test: %d ok, %d Fehler" % [n_ok, errs.size()])
	if errs.is_empty():
		print("Story-Figuren-Test OK")
		quit(0)
	else:
		push_error("Story-Figuren-Test: " + ", ".join(errs))
		print("SCRIPT ERROR: Story-Figuren-Test: " + ", ".join(errs))
		quit(1)
