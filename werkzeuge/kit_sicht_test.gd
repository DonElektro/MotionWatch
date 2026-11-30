extends SceneTree
## Sichtmodus im Spiel «Die Karte des Grossvaters» (30.11.2026, Besitzer: «ab dem Spalt in der Kammer bleibt alles grün»):
## IR-Licht und Wärmebild von MoveEye bleiben nie über eine Szene, einen Szenen-Sprung oder den Checkpoint hinaus an; Knopf
## «Normale Sicht» und Taste N schalten jederzeit aus. Dazu der Entwickler-Sprung «Zum versteckten Tal» (Kapitel 6, Kammer,
## Welt gebaut, normale Sicht) und die Zeile unter «Wechseln» (überdeckt den Knopf nicht mehr). Ohne Bild:
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/kit_sicht_test.gd" -- --no-update --no-tour
## Ende: «Sicht-Test OK» oder «SCRIPT ERROR: Sicht-Test: …».

var errs: Array = []
var m = null
var k = null


func _init() -> void:
	_lauf.call_deferred()


func _warte(s: float) -> void:
	await create_timer(s, true, false, true).timeout


func c(d: Dictionary) -> Dictionary:
	d["action"] = "kit"
	return m.control(d)


func pruef(ok: bool, was: String) -> void:
	print(("ok   " if ok else "FEHL ") + was)
	if not ok:
		errs.append(was)


func _bis(cond: Callable, secs: float) -> bool:
	var t := 0.0
	while t < secs:
		if cond.call():
			return true
		await _warte(0.1)
		t += 0.1
	return cond.call()


func szene() -> String:
	return str(k.daten.SZENEN[k.szene_i]["id"]) if k != null and k.running and k.szene_i >= 0 else ""


func filme_weg() -> void:
	for i in range(15):
		await _warte(0.3)
		if k.phase == "film":
			c({"do": "skip"})
			await _bis(func(): return k.phase != "film", 4.0)
		elif k.phase == "spiel":
			return


func ir_shader() -> float:
	var sm := (k.hud._sepia as ColorRect).material as ShaderMaterial
	return float(sm.get_shader_parameter("ir"))


func ir_dinge_sichtbar() -> bool:
	for n in k.par._nur_ir:
		if is_instance_valid(n) and (n as Node3D).visible:
			return true
	return false


func alles_an() -> void:
	if not k.ir_an:
		k.ir_umschalten()
	k.k3.waerme_schalten(true)
	await _warte(0.3)


func normal(was: String) -> void:
	pruef(not k.ir_an and not k.k3.waerme_an and not k.sicht_an(), was + ": IR-Licht und Wärmebild aus")
	pruef(ir_shader() < 0.5 and not ir_dinge_sichtbar(), was + ": kein IR-Bild (grün) mehr, IR-Zeichen weg")
	pruef(not (k.k3._schirm as ColorRect).visible, was + ": kein Wärmebild-Schirm")


func taste_n() -> void:
	var ev := InputEventKey.new()
	ev.keycode = KEY_N
	ev.physical_keycode = KEY_N
	ev.pressed = true
	Input.parse_input_event(ev)
	await _warte(0.3)
	var ev2 := ev.duplicate()
	ev2.pressed = false
	Input.parse_input_event(ev2)
	await _warte(0.2)


func _lauf() -> void:
	m = load("res://main.tscn").instantiate()
	root.add_child(m)
	m.eco_idle = false
	for i in range(120):
		await process_frame
	await _warte(2.0)
	# data: the two scenes that keep the picture on purpose (Kapitel 4 fog: thermal picture from s01; Kapitel 2 night: IR)
	var K4 = load("res://scripts/kit_k4_daten.gd")
	var K2 = load("res://scripts/kit_k2_daten.gd")
	var b4 := false
	var b2 := false
	for s in K4.SZENEN:
		b4 = b4 or (str(s["id"]) == "s02_waerme" and bool(s.get("sicht_bleibt", false)))
	for s in K2.SZENEN:
		b2 = b2 or (str(s["id"]) == "s12_cliffhanger" and bool(s.get("sicht_bleibt", false)))
	pruef(b4 and b2, "Kapitel 4 s02_waerme und Kapitel 2 s12_cliffhanger behalten die Sicht (sicht_bleibt)")

	# ---- the developer jump «Zum versteckten Tal» --------------------------------------------------------------------
	var r: Dictionary = m.control({"action": "dev", "do": "k6_tal"})
	pruef(bool(r.get("ok", false)), "Entwickler: «Zum versteckten Tal» (%s)" % JSON.stringify(r))
	var ok: bool = await _bis(func(): return m.kit != null and m.kit.running and m.kit.phase in ["film", "spiel"], 90.0)
	if not ok and m.kit != null and m.kit.get("_start_karte_offen") == true:
		c({"do": "startwahl"})                                 # (no hero saved: the start card, like the tile)
		ok = await _bis(func(): return m.kit.running and m.kit.phase in ["film", "spiel"], 90.0)
	pruef(ok, "Kapitel 6 gestartet")
	if not ok:
		_ende()
		return
	k = m.kit
	pruef(k.kapitel == 6 and szene() == "s01_kluft", "Anfang von Kapitel 6: Szene s01_kluft (%s)" % szene())
	pruef(k.k3 != null and k.k3.welt != null, "die Welt des Tals ist gebaut")
	var gang: Vector2 = k.par.tal_von(k.figur.pos())
	pruef(gang.distance_to(Vector2(-851.0, 489.0)) < 25.0, "die Figur steht in der Kammer am Gangende (%s)" % str(gang))
	pruef(not k.sicht_an(), "normale Sicht beim Sprung")

	# ---- the cracks: IR + thermal picture on, the button «Normale Sicht» -------------------------------------------------
	await filme_weg()
	ok = await _bis(func(): return szene() == "s02_risse", 8.0)
	pruef(ok, "Szene 2: die Risse")
	await alles_an()
	pruef(k.ir_an and k.k3.waerme_an and k.sicht_an() and ir_shader() > 0.5, "IR-Licht und Wärmebild an")
	await _warte(0.3)
	var btn: Button = k.hud._sicht_btn
	pruef(btn.visible, "Knopf «Normale Sicht» ist da")
	var vs: Vector2 = root.get_viewport().get_visible_rect().size
	pruef(btn.get_global_rect().position.x >= 0.0 and btn.get_global_rect().end.x <= vs.x + 0.5, "Knopf «Normale Sicht» ganz im Bild")
	pruef(not btn.get_global_rect().intersects(k.hud._foto_btn.get_global_rect()) and not btn.get_global_rect().intersects(k.hud._pause_btn.get_global_rect()),
			"Knopf «Normale Sicht» überdeckt Foto / Pause nicht")
	btn.pressed.emit()
	await _warte(0.3)
	normal("Knopf")
	pruef(not btn.visible, "Knopf weg, wenn die Sicht normal ist")
	# the key N
	await alles_an()
	await taste_n()
	normal("Taste N")
	# and on again with the IR action of the cracks (still offered here)
	await alles_an()
	pruef(k.sicht_an(), "wieder an (ein- und ausschalten geht)")

	# ---- the owner's way: take the passage with IR on - the next scene is normal --------------------------------------------
	c({"do": "setzen", "tal": [-855.0, 489.7], "blick": PI * 0.5})
	await _warte(0.6)
	c({"do": "eingabe", "mv": [0, 0], "aktion": true, "s": 0.15})
	await _warte(0.8)
	await filme_weg()
	ok = await _bis(func(): return szene() != "s02_risse", 8.0)
	pruef(ok, "der Riss ist gewählt, die nächste Szene (%s)" % szene())
	normal("nächste Szene nach dem Riss")

	# ---- a scene jump (developer / tests) into the valley ----------------------------------------------------------------
	await alles_an()
	c({"do": "szene", "value": "s07_kanzel"})
	await _warte(0.5)
	normal("Szenen-Sprung ins Tal")
	await filme_weg()
	pruef(szene() == "s07_kanzel" and not k.sicht_an(), "im Tal (s07_kanzel): normale Sicht")

	# ---- back to the checkpoint ---------------------------------------------------------------------------------------------
	await alles_an()
	k.zurueck_zum_checkpoint()
	await _warte(1.0)
	normal("zurück zum Checkpoint")

	# ---- the line under «Wechseln»: beside / under the button, never over it ---------------------------------------------
	var pf: Button = k.k3._pfote
	var pl: Label = k.k3._pfote_lab
	await _warte(0.3)
	pruef(pf.visible and pl.visible and pl.text != "", "«Wechseln» mit Zeile darunter («%s»)" % pl.text)
	pruef(pf.tooltip_text == "", "kein Tooltip mehr über dem Knopf")
	var lr: Rect2 = pl.get_global_rect()
	pruef(not lr.intersects(pf.get_global_rect()), "die Zeile überdeckt den Knopf nicht (%s / %s)" % [str(lr), str(pf.get_global_rect())])
	var pr: Rect2 = pf.get_global_rect()
	pruef(lr.position.y >= pr.end.y and absf(lr.end.x - pr.end.x) < 1.0 and lr.position.x >= 0.0,
			"die Zeile steht unter dem Knopf, rechtsbündig (Bild %s)" % str(vs))

	# ---- the chapter change: stop clears everything ------------------------------------------------------------------------
	await alles_an()
	c({"do": "stop"})
	await _warte(0.5)
	pruef(not k.ir_an, "Spiel beendet: IR-Licht aus")
	_ende()


func _ende() -> void:
	if m != null and m.kit != null and m.kit.running:
		m.kit.stop()
	if errs.is_empty():
		print("Sicht-Test OK")
		quit(0)
	else:
		for e in errs:
			push_error("Sicht-Test: " + str(e))
		print("SCRIPT ERROR: Sicht-Test: %d Fehler" % errs.size())
		quit(1)
