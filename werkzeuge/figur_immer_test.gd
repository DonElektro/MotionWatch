extends SceneTree
## Test «Spielfigur immer schön» (Besitzer 29.11.2026), ohne Bild, mit der echten Welt (main.tscn):
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/figur_immer_test.gd" -- --no-update --no-tour
## Prüft (figur_pflicht.gd, actor.gd, figur_mensch.gd):
##   1. In JEDER Grafikstufe (Lite + einfach, einfach, mittel, schön, ultra) ist die Spielfigur (controlled) die MakeHuman-Figur
##      (figur_mensch.gd), in voller Auflösung (lod_bias, Bewegung jedes Bild), mit Kontaktschatten - auch mit der Einstellung
##      «eigene (aus Ringen)». Ein Besucher bleibt in Lite / «einfach» einfach (keine MakeHuman-Figur).
##   2. Story-Figur (npc_look «schoen», kit_abenteuer.gd _person): auch in Lite MakeHuman. Vorschau-Figuren nie Pflicht.
##   3. Tests mit «alten Figuren» (figur.gd mode «alt») bleiben alt.
##   4. Paket fehlt: einfache Figur, das Laden startet genau einmal (Probe ohne Netz), Hinweis «Schöne Figur wird geladen …»
##      mit Prozent; ist es da: Rückruf schoen_neu -> Frei erkunden baut die Figur neu als MakeHuman, Hinweis «geladen».
##   5. Leistung: Grenze 20 Bilder/s (eigene Grenze 20 im Fenster: 18); kein Zurückschalten.
## Ende: «Figur-immer-Test OK» oder «SCRIPT ERROR: Figur-immer-Test: …» (Exit-Code 0 / 1).

const FM = preload("res://scripts/figur_mensch.gd")
const FP = preload("res://scripts/figur_paket.gd")
const FPf = preload("res://scripts/figur_pflicht.gd")
const Figur = preload("res://scripts/figur.gd")
const Quality = preload("res://scripts/quality.gd")
const EF = preload("res://scripts/erkunden_figur.gd")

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


func _stufe(lite: bool, q: String) -> void:
	Quality.set_lite(lite)
	main.quality = q


func _figur(controlled: bool, look := {}) -> Node3D:
	var a = main.Actor.new()
	a.controlled = controlled
	main.Actor.npc_look = look
	main.add_child(a)
	a.setup(main, "person", Vector3(2, 0, -5), Vector3(4, 0, -5), 1.2)
	main.Actor.npc_look = {}
	return a


func _ist_mensch(a) -> bool:
	return a != null and a.fig != null and (a.fig as Object).get_script() == FM


func _run() -> void:
	await wait(2.0)
	main.eco_idle = false
	main.control({"action": "set", "id": "auto", "value": false})
	FPf.laden_mode = "aus"
	ok("Menschen-Paket im Repository da", FM.mpack_path() != "")
	var setting0: String = FP.setting
	# ---- 1. every graphics level ----
	for st in [[true, "simple"], [false, "simple"], [false, "medium"], [false, "nice"], [false, "ultra"]]:
		_stufe(st[0], st[1])
		var name_ := ("Lite + " if st[0] else "") + str(st[1])
		var a = _figur(true)
		ok("%s: Spielfigur = MakeHuman (figur_mensch.gd)" % name_, _ist_mensch(a) and a._schoen_ok and a.is_in_group("figur_schoen"))
		if _ist_mensch(a):
			ok("%s: volle Auflösung (lod_bias), Bewegung jedes Bild" % name_, a.fig.mi.lod_bias >= 100.0 and a.fig._rate() == 1)
			ok("%s: Haut mit Poren-Struktur (wie im Video)" % name_, (a.fig._mats.get("skin", [null])[0] as StandardMaterial3D).normal_enabled)
		ok("%s: Kontaktschatten unter den Füssen" % name_, a.kontakt != null)
		var v = _figur(false)
		if st[0] or st[1] == "simple":
			ok("%s: Besucher bleibt einfach" % name_, not _ist_mensch(v) and not v._schoen_ok)
		else:
			ok("%s: Besucher wie bisher (MakeHuman, nicht Pflicht)" % name_, _ist_mensch(v) and not v._schoen_ok and not v.is_in_group("figur_schoen"))
		a.queue_free()
		v.queue_free()
		await process_frame
	_stufe(true, "simple")
	FP.setting = "eigen"
	var a2 = _figur(true)
	ok("Einstellung «eigene (aus Ringen)»: Spielfigur trotzdem MakeHuman", _ist_mensch(a2))
	a2.queue_free()
	FP.setting = setting0
	# ---- 2. story figure, preview ----
	var s = _figur(false, {"schoen": true})
	ok("Story-Figur (npc_look schoen) in Lite: MakeHuman", _ist_mensch(s) and s.schoen)
	s.queue_free()
	var pv = main.Actor.new()
	pv.controlled = true
	pv.preview = true
	ok("Vorschau-Figur ist nie Pflicht", not FPf.pflicht(pv))
	pv.free()
	# ---- 3. tests that want the old figures ----
	Figur.mode = "alt"
	var o = _figur(true)
	ok("figur.gd «alt» (Tests): Spielfigur alt", not _ist_mensch(o))
	o.queue_free()
	Figur.mode = ""
	await process_frame
	# ---- 4. pack missing: load, hint, rebuild ----
	main.set_scene("camping")
	await wait(2.0)
	main.clear_obstacles()
	main.home_pos = Vector3.ZERO
	main.mover_home()
	FM.test_ohne = true
	FM.mreset()
	FPf.reset_tests()
	FPf.laden_mode = "probe"
	main.ex_figur = EF.DEFAULT.duplicate()
	main._control({"action": "spielbereich", "do": "frei"})
	await wait(0.8)
	var ex = main.explore
	var p = ex.person
	ok("Frei erkunden läuft", ex.person_on() and p.ok())
	if p.ok():
		ok("Paket fehlt: einfache Figur", not _ist_mensch(p.actor))
		ok("Paket fehlt: Laden genau einmal gestartet", FPf.laden_start == 1 and FPf.status == "laedt")
		ok("Paket fehlt: Figur wartet auf das Paket", p.actor.is_in_group("figur_schoen_wartet") and p.actor.schoen_neu.is_valid())
		var k = FPf._knoten
		await process_frame
		ok("Hinweis-Knoten da", k != null and is_instance_valid(k) and k.is_inside_tree())
		if k != null and is_instance_valid(k):
			FPf.prozent = 42
			await process_frame
			ok("Hinweis «Schöne Figur wird geladen … 42 %»", k._lbl.visible and k._lbl.text.begins_with("Schöne Figur wird geladen") and k._lbl.text.contains("42 %"))
			# 23.12.2026: «42 %» wurde manchmal rot, weil der ruhige Bildschirm den Hinweis alle 0,25 s kurz ausblendete
			var luecken := 0
			var bis_t := Time.get_ticks_msec() + 1000
			while Time.get_ticks_msec() < bis_t:
				await process_frame
				if not k._lbl.visible:
					luecken += 1
			ok("Hinweis blinkt nicht (%d Bilder ohne)" % luecken, luecken == 0)
			var b = _figur(true)
			ok("zweite Figur startet kein zweites Laden", FPf.laden_start == 1)
			b.queue_free()
			var alt = p.actor
			FM.test_ohne = false
			k._fertig()
			await wait(0.5)
			ok("geladen: Status fertig, Hinweis «Schöne Figur geladen.»", FPf.status == "fertig" and k._lbl.visible and k._lbl.text == "Schöne Figur geladen.")
			ok("geladen: die Spielfigur ist neu gebaut und MakeHuman", p.ok() and p.actor != alt and _ist_mensch(p.actor))
			ok("geladen: niemand wartet mehr", get_nodes_in_group("figur_schoen_wartet").is_empty())
			# ---- 5. performance limit ----
			var wf0 = main.win_fps
			main.win_fps = 0
			ok("Grenze ohne eigene Bildrate: 20 Bilder/s", is_equal_approx(k.grenze(), 20.0))
			main.win_fps = 20
			ok("eigene Grenze 20 im Fenster: Hinweis erst unter 18", is_equal_approx(k.grenze(), 18.0))
			main.win_fps = wf0
	FM.test_ohne = false
	FPf.laden_mode = ""
	main._control({"action": "spielbereich", "do": "aus"})
	await wait(0.3)
	print("Figur-immer-Test: %d ok, %d Fehler" % [n_ok, errs.size()])
	if errs.is_empty():
		print("Figur-immer-Test OK")
		quit(0)
	else:
		push_error("Figur-immer-Test: " + ", ".join(errs))
		print("SCRIPT ERROR: Figur-immer-Test: " + ", ".join(errs))
		quit(1)
