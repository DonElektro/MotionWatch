extends SceneTree
## Test «Kapitel: jederzeit Maggie steuern» (Besitzer 29.11.2026, 11:51), Kapitel 2, echte Welt, ohne Bild:
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/kit_maggie_frei_test.gd" -- --no-update --no-tour
## Geprüft: in einer Filmszene gesperrt (Hinweis); im Spiel Figur ⇄ Maggie (Steuerbefehl und die echte Taste H der Belegung
## von «Frei erkunden»), die Kamera folgt Maggie, Maggie läuft mit dem Stick, die Figur geht hinterher; eine eigene Taste in
## der Belegung (Y) gilt auch hier; gesperrt bei Karte / Schritt «maggie_sperre»; eine Steuerstelle des Kapitels geht vor
## und bleibt, wie sie war; beginnt ein Film, ist man von selbst wieder bei der Figur.
## Ende: «Kit-Maggie-Test OK» oder «SCRIPT ERROR: Kit-Maggie-Test: …».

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


func _taste(code: int) -> void:
	for p in [true, false]:
		var ev := InputEventKey.new()
		ev.keycode = code
		ev.physical_keycode = code
		ev.pressed = p
		Input.parse_input_event(ev)
		await _warte(0.15)


func _lauf() -> void:
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://erkunden_tasten.json"))
	m = load("res://main.tscn").instantiate()
	root.add_child(m)
	for i in range(120):
		await process_frame
	await _warte(2.0)
	c({"do": "start", "kapitel": 2, "rolle": "enkelin", "name": "Test", "touch": false, "kette": false})
	var ok: bool = await _bis(func(): return m.kit.running and m.kit.phase in ["film", "spiel"], 60.0)
	pruef(ok, "Start Kapitel 2")
	if not ok:
		_ende()
		return
	k = m.kit
	pruef(k.hund != null, "Maggie ist dabei")
	if k.phase == "film":
		pruef(not k.maggie_wechsel(true) and k.maggie_sperre() == "Filmszene", "Filmszene: Wechsel gesperrt (Hinweis)")
	for i in range(8):
		if k.phase == "film":
			c({"do": "skip"})
		await _warte(0.5)
	ok = await _bis(func(): return k.phase == "spiel", 10.0)
	pruef(ok, "im Spiel")
	await _warte(0.5)
	print("     Figur: ", k.figur.zustand, " Sperre: ", k.maggie_sperre())
	if str(k.figur.zustand) != "boden":
		pruef(not k.maggie_wechsel(true), "Figur nicht am Boden (%s): gesperrt" % k.figur.zustand)
	var cp: Array = k.daten.CHECKPOINTS["start"]
	c({"do": "setzen", "s": float(cp[0]) + 2.0, "q": float(cp[1])})
	await _warte(0.8)
	var r: Dictionary = c({"do": "maggie", "on": true})
	pruef(bool(r.get("ok", false)) and k.maggie_gesteuert and k.steuer_maggie, "Wechsel zu Maggie (%s)" % k.maggie_sperre())
	await _warte(0.3)
	pruef(str(k.regie.art) == "maggie", "die Kamera folgt Maggie (%s)" % k.regie.art)
	var h0: Vector3 = k.hund.welt()
	var f0: Vector3 = k.figur.pos()
	var fw: Vector3 = -m.view_cam.global_transform.basis.z
	fw.y = 0.0
	fw = fw.normalized()
	c({"do": "eingabe", "mv": [1, 0], "s": 3.0})
	await _warte(3.6)
	var hw: float = Vector2(k.hund.welt().x - h0.x, k.hund.welt().z - h0.z).length()
	var fwg: float = Vector2(k.figur.pos().x - f0.x, k.figur.pos().z - f0.z).length()
	var ab: float = Vector2(k.hund.welt().x - k.figur.pos().x, k.hund.welt().z - k.figur.pos().z).length()
	print("     Maggie %.2f m, Figur %.2f m, Abstand %.2f m" % [hw, fwg, ab])
	pruef(hw > 1.5, "Maggie läuft mit dem Stick (%.2f m)" % hw)
	pruef(fwg > 0.5 and ab < 4.5, "die Figur geht hinterher (%.2f m, Abstand %.2f m)" % [fwg, ab])
	await _taste(KEY_H)
	pruef(not k.maggie_gesteuert and not k.steuer_maggie and str(k.hund.modus) == "folgen", "Taste H: zurück zur Figur")
	await _warte(0.3)
	await _taste(KEY_H)
	pruef(k.maggie_gesteuert, "Taste H: wieder Maggie")
	await _taste(KEY_H)
	# eigene Belegung (Frei erkunden) gilt auch im Kapitel
	var st = load("res://scripts/erkunden_tasten.gd").steu_neu()
	st.belege("wechsel", "taste", KEY_Y)
	k._belegung = null
	await _taste(KEY_H)
	pruef(not k.maggie_gesteuert, "eigene Belegung: H ist frei")
	await _taste(KEY_Y)
	pruef(k.maggie_gesteuert, "eigene Belegung: Y = Maggie")
	k.maggie_wechsel(false)
	st.loeschen()
	k._belegung = null
	# gesperrt
	k.karte_an = true
	pruef(not k.maggie_wechsel(true) and k.maggie_sperre() == "Erst die Karte fertig lesen", "Karte offen: gesperrt")
	k.karte_an = false
	k.schritt["maggie_sperre"] = true
	pruef(not k.maggie_wechsel(true), "Schritt «maggie_sperre»: gesperrt (%s)" % k.maggie_sperre())
	k.schritt.erase("maggie_sperre")
	# eine Steuerstelle des Kapitels geht vor
	k.maggie_wechsel(true)
	k._maggie_steuern(true)
	pruef(k.steuer_maggie and not k.maggie_gesteuert, "Steuerstelle: übernimmt (wie bisher)")
	pruef(not k.maggie_wechsel(true), "Steuerstelle: freier Wechsel gesperrt (%s)" % k.maggie_sperre())
	k._maggie_steuern(false)
	await _warte(0.3)
	# ein Film beginnt: von selbst zurück
	pruef(k.maggie_wechsel(true), "wieder Maggie")
	k.phase = "film"
	await _warte(0.3)
	pruef(not k.maggie_gesteuert, "Film beginnt: zurück zur Figur")
	k.phase = "spiel"
	# weiter als 25 m: zuerst rufen, umschalten sobald sie nah ist (Besitzer 29.11.2026, 17:39)
	await _warte(0.5)
	var fp: Vector3 = k.figur.pos()
	k.hund.setzen_welt(fp + Vector3(fw.x, 0, fw.z) * 32.0)
	var ab2: float = k.maggie_abstand()
	pruef(ab2 > 25.0, "Maggie weit weg (%.1f m)" % ab2)
	pruef(not k.maggie_wechsel(true) and not k.maggie_gesteuert and k._ruf_bis > 0.0, "weit weg: zuerst gerufen, noch nicht umgeschaltet")
	var ok2: bool = await _bis(func(): return k.maggie_gesteuert, 25.0)
	pruef(ok2 and k.maggie_abstand() <= 25.5, "sobald sie nah ist: umgeschaltet (%.1f m)" % k.maggie_abstand())
	k.maggie_wechsel(false)
	# «Steuerung» im Pausenmenü (29.11.2026): eigenes Feld, ganz im Bild, verschiebbar, ✕ = zu
	const Leg = preload("res://scripts/legende.gd")
	k.pause(true)
	await _warte(0.3)
	k.hud.hilfe_zeigen(true)
	await _warte(0.3)
	var hp: PanelContainer = k.hud.hilfe_panel
	var vr := Rect2(Vector2.ZERO, hp.get_viewport_rect().size)
	pruef(hp.visible and not k.hud._menu.is_ancestor_of(hp) and hp.position.y >= 4.0,
			"Steuerung: eigenes Feld (nicht mehr unten im Menü), oben nicht abgeschnitten (%s)" % hp.get_global_rect())
	var p0: Vector2 = hp.position
	Leg.setzen(m, "kit_hilfe", {"x": -60.0, "y": 30.0})
	await _warte(0.3)
	pruef(hp.position.distance_to(p0 + Vector2(-60, 30)) < 2.0 or not vr.encloses(Rect2(p0 + Vector2(-60, 30), hp.size)), "Steuerung: verschoben (%s → %s)" % [p0, hp.position])
	k.hud.hilfe_griff._x.pressed.emit()
	await _warte(0.3)
	pruef(not hp.visible, "Steuerung: ✕ = zu")
	k.hud.hilfe_zeigen(true)
	pruef(hp.visible, "Steuerung: Knopf «Steuerung» = wieder da")
	k.pause(false)
	_ende()


func _ende() -> void:
	c({"do": "stop"})
	await _warte(0.5)
	if errs.is_empty():
		print("Kit-Maggie-Test OK")
		quit(0)
	else:
		printerr("SCRIPT ERROR: Kit-Maggie-Test: ", "; ".join(PackedStringArray(errs)))
		quit(1)
