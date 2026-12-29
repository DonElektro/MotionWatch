extends SceneTree
## Test «Das Hospiz» wie das erste Spiel (horror_spiel.gd, Besitzer 29.11.2026): echte Welt (Bergtal), ohne Bild.
##   cd simulator3d && HOME=/tmp/<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/hospiz_spiel_test.gd" -- --no-update --no-tour
## Nur mit einem Test-HOME unter /tmp (legt dort ein Test-Passwort an, nie im user:// des Besitzers).
## Geprüft: 1. schlanker Bildschirm (Bedienfeld und Fenster weg, Hospiz-HUD da; selbst Geöffnetes bleibt offen – kein
## Nachverstecken; «☰ Fenster» zurück / wieder schlank). 2. zu Fuss mit Maggie (Frei erkunden vor dem Zelt), Wechsel
## Person ⇄ Maggie mit der echten Taste H der Belegung, das Hospiz-HUD bleibt beim ruhigen Bildschirm von «Frei erkunden»,
## Esc = zurück zum Lager, main.ex_maggie danach wie vorher. 3. Blinki: gestaffelte Hilfe im Rätsel 1 (Karte, Suche),
## Abzeichen (Schlüssel, nicht «ohne Hinweis» nach einem Hinweis). 4. Kinder-Modus beendet das Hospiz; alles wieder wie vorher.
## Ende: «Hospiz-Spiel-Test OK» oder «SCRIPT ERROR: Hospiz-Spiel-Test: …».

const PW := "test-hospiz-spiel-1234"     # nur im Test-HOME

var errs: Array = []
var m = null
var h = null
var sp = null


func _init() -> void:
	_lauf.call_deferred()


func _warte(s: float) -> void:
	await create_timer(s, true, false, true).timeout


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
	var data := OS.get_user_data_dir()
	if not (data.begins_with("/tmp/") or OS.get_environment("HOME").begins_with("/tmp/")):
		push_error("Hospiz-Spiel-Test: nur mit einem Test-HOME unter /tmp (jetzt: %s)" % data)
		quit(1)
		return
	DirAccess.remove_absolute(data.path_join("bergtal_horror.json"))
	DirAccess.remove_absolute(data.path_join("erkunden_tasten.json"))
	m = load("res://main.tscn").instantiate()
	root.add_child(m)
	for i in range(120):
		await process_frame
	await _warte(2.0)
	h = m.horror
	sp = h.spiel
	pruef(sp != null, "horror_spiel.gd hängt am Hospiz")
	pruef(bool(h.set_password(PW)["ok"]) and h.may_play(), "Test-Passwort, entsperrt")
	m.kids_on = false
	m.show_panel(true)
	var maggie0 := bool(m.ex_maggie)
	await _warte(0.3)
	pruef(m.ui_root.visible, "vorher: Bedienfeld sichtbar")

	# ---- 1. schlanker Bildschirm ----
	var r: Dictionary = h.command({"do": "start", "chapter": 1, "strength": 0.0})
	pruef(bool(r.get("ok", false)), "Start Nacht 1")
	var ok: bool = await _bis(func(): return h.running and str(h.phase) == "intro", 60.0)
	pruef(ok, "Intro der ersten Nacht")
	if not ok:
		_ende()
		return
	pruef(h.filme.laeuft(), "zuerst die Filmszene «Ankunft» (hospiz_filme.gd)")
	h.filme.ueberspringen()
	await _warte(0.5)
	pruef(sp.schlank and not m.ui_root.visible, "schlank: Bedienfeld weg")
	pruef(int(sp.info()["versteckt"]) > 0, "schlank: %d Dinge ausgeblendet" % int(sp.info()["versteckt"]))
	pruef(h._layer.visible and h._card != null and h._card.is_visible_in_tree(), "Hospiz-Karte sichtbar")
	pruef(sp._bar.is_visible_in_tree(), "Leiste (Erkunden, Pause, Fenster) sichtbar")
	pruef(not m.ui_layer.visible, "schlank wie im ersten Spiel: die Ebene des Bedienfelds ist aus")
	# selbst geöffnet bleibt offen (die Falle von erkunden_ruhe.gd vor dem Fix)
	m.show_panel(true)
	await _warte(1.2)
	pruef(m.ui_root.visible, "selbst geöffnetes Bedienfeld bleibt offen (kein Nachverstecken)")
	m.show_panel(false)
	sp.fenster(true)
	await _warte(0.2)
	pruef(sp.fenster_zeigen and m.ui_root.visible, "«☰ Fenster»: alles zurück")
	sp.fenster(false)
	await _warte(0.2)
	pruef(not sp.fenster_zeigen and not m.ui_root.visible and sp.schlank, "«☰ Fenster» nochmals: wieder schlank")

	# ---- 2. zu Fuss mit Maggie ----
	h.command({"do": "go"})
	await _warte(0.5)
	pruef(str(h.phase) == "night" and h._hud.visible, "Nacht läuft, HUD mit den Bildern von MoveEye")
	pruef(sp.maggie_mit, "«Maggie kommt mit» ab Werk an")
	pruef(sp.zu_fuss(true), "«🥾 Erkunden»: zu Fuss")
	ok = await _bis(func(): return m.explore.person_on(), 5.0)
	pruef(ok, "als Person unterwegs")
	var bp: Vector3 = h._bed_pos()
	var pp: Vector3 = m.walker_pos()
	pruef(Vector2(pp.x - bp.x, pp.z - bp.z).length() < 8.0, "vor dem Zelt (%.1f m)" % Vector2(pp.x - bp.x, pp.z - bp.z).length())
	pruef(m.ui_layer.visible and m.explore.is_visible_in_tree(), "zu Fuss: «Erkunden» sichtbar (die Ebene ist wieder an)")
	ok = await _bis(func(): return m.explore.person.hund != null and m.explore.person.hund.hund() != null, 8.0)
	pruef(ok, "Maggie ist dabei")
	await _warte(1.5)                                              # erkunden_ruhe.gd scans every 0.25 s
	pruef(sp.maggie_fuer_mw_unsichtbar(), "Maggie: für Kamera und Wärmebild von MoveEye unsichtbar (nur das Fenster)")
	pruef(bool(m.explore.person.hund.fuer_mw_still), "Maggie: MoveEye hört ihr Bellen nicht")
	pruef(h._hud.is_visible_in_tree(), "Hospiz-HUD bleibt beim ruhigen Bildschirm von «Frei erkunden»")
	pruef(not m.explore.person.ruhe._weg.has(h._ui.get_instance_id()) and not m.explore.person.ruhe._weg.has(h._hud.get_instance_id()),
			"erkunden_ruhe versteckt das Hospiz nicht")
	if ok:
		await _taste(KEY_H)
		ok = await _bis(func(): return sp.maggie_gesteuert(), 3.0)
		pruef(ok, "Taste H: Maggie steuern")
		await _warte(0.4)
		pruef("maggie" in (sp.info()["abzeichen"] as Array), "Abzeichen «Maggie gesteuert»")
		await _taste(KEY_H)
		ok = await _bis(func(): return not sp.maggie_gesteuert(), 3.0)
		pruef(ok, "Taste H nochmals: wieder die Person")
		# weiter als 25 m: zuerst rufen («Maggie kommt …»), umschalten sobald sie nah ist (allgemein, erkunden_hund.gd)
		var eh = m.explore.person.hund
		var hn: Node3D = eh.hund()
		var pa: Vector3 = m.explore.person.actor.global_position
		var fern := Vector2(pa.x + 30.0, pa.z)
		eh.gang.setzen(Vector3(fern.x, 0, fern.y), 0.0)
		hn.global_position = Vector3(fern.x, m.ground_y(fern.x, fern.y), fern.y)
		eh.umschalten(true)
		pruef(not eh.steuert and eh.ruf_wechsel and str(eh.modus) == "komm", "weit weg (%.1f m): zuerst gerufen" % eh.abstand())
		ok = await _bis(func(): return eh.steuert, 25.0)
		pruef(ok and eh.abstand() <= 25.5, "sobald sie nah ist: umgeschaltet (%.1f m)" % eh.abstand())
		eh.umschalten(false)
		await _warte(0.3)
	pruef(bool(m.ex_maggie), "zu Fuss: Maggie an (nur solange)")
	h._set_pause(true)
	await _warte(0.2)
	pruef(h.paused and _hat_knopf(h._card, "Zurück zum Lager") and _hat_knopf(h._card.seiten["anzeigen"], "Fenster zeigen"), "Pause: «Zurück zum Lager», unter Optionen › Anzeigen «Fenster zeigen»")
	h._set_pause(false)
	await _taste(KEY_ESCAPE)
	ok = await _bis(func(): return not m.explore.on, 3.0)
	pruef(ok and not h.paused, "Esc: zurück zum Lager (keine Pause)")
	await _warte(0.3)
	pruef(bool(m.ex_maggie) == maggie0, "main.ex_maggie wie vorher")
	pruef(not bool(m.explore.person.hund.fuer_mw_still), "nach dem Gehen: das Bellen hört MoveEye wieder")
	pruef(h.running and not m.ui_root.visible and not m.ui_layer.visible, "Hospiz läuft weiter, wieder schlank")

	# ---- 3. Blinki: gestaffelte Hilfe im Rätsel 1 ----
	h._morning()
	ok = await _bis(func(): return str(h.raetsel.active) == "k1", 3.0)
	pruef(ok, "Morgen: Rätsel «Der Hüttenschlüssel»")
	await _warte(0.2)
	var n0: int = (sp.hilfe_log as Array).size()
	h.command({"do": "spiel", "hilfe_t": 36.0})
	await _warte(0.2)
	pruef((sp.hilfe_log as Array).size() == n0 + 1 and str(sp.hilfe_log[-1]).find("Suchen gehen") >= 0, "Hilfe Stufe 1 auf der Karte")
	pruef(str(sp.info()["blinki"]).begins_with("Blinki"), "Blinki spricht (Untertitel)")
	h.raetsel._search()
	await _warte(0.2)
	h.command({"do": "spiel", "hilfe_t": 41.0})
	await _warte(0.2)
	pruef(str(sp.hilfe_log[-1]).find("warme Fleck") >= 0, "Suche: Hilfe Stufe 1")
	h.command({"do": "spiel", "hilfe_t": 45.0})
	await _warte(0.2)
	pruef(str(sp.hilfe_log[-1]).find("Hinweis") >= 0, "Suche: Hilfe Stufe 2 (auf «Hinweis»)")
	h.raetsel._hint()
	h.raetsel._found()
	await _warte(0.2)
	var abz: Array = sp.info()["abzeichen"]
	pruef("schluessel" in abz and not "ohne_hilfe" in abz, "Abzeichen: Schlüssel ja, «ohne Hinweis» nein (Hinweis benutzt)")

	# ---- 4. Kinder-Modus beendet das Hospiz, alles zurück ----
	m.kids_on = true
	ok = await _bis(func(): return not h.running, 3.0)
	pruef(ok, "Kinder-Modus: Hospiz beendet")
	m.kids_on = false
	await _warte(0.3)
	pruef(m.ui_root.visible and not sp.schlank and int(sp.info()["versteckt"]) == 0, "danach: Bedienfeld und Fenster wie vorher")
	pruef(not sp._bar.visible, "Leiste weg")
	_ende()


func _versteckt_von_sp(n: Node) -> bool:
	return (sp._weg as Dictionary).has(n.get_instance_id())


func _hat_knopf(n: Node, t: String) -> bool:
	if n == null:
		return false
	if n is Button and (n as Button).text == t:
		return true
	for c in n.get_children():
		if _hat_knopf(c, t):
			return true
	return false


func _ende() -> void:
	if h != null and h.running:
		h.stop()
	DirAccess.remove_absolute(OS.get_user_data_dir().path_join("bergtal_horror.json"))
	if errs.is_empty():
		print("Hospiz-Spiel-Test OK")
		quit(0)
	else:
		push_error("Hospiz-Spiel-Test: " + " · ".join(errs))
		quit(1)
