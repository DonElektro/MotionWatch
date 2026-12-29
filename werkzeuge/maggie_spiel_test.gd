extends SceneTree
## Test «Maggie und der Bergkristall wie das erste Spiel» (Besitzer 29.11.2026, 13:24; maggie_spiel.gd), echte Welt, ohne Bild:
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/maggie_spiel_test.gd" -- --no-update --no-tour
## Geprüft: das Modul ist dabei; schlanker Bildschirm (Bedienfeld und andere Ebenen weg, die Ebenen der Geschichte und Maggies
## Knöpfe bleiben); was der Spieler selbst öffnet, bleibt offen (auch nach einer neuen Etappe und nach Sekunden); «Fenster
## zeigen» holt alles zurück; Figur ⇄ Maggie mit der echten Taste H (Belegung von «Frei erkunden»), Maggie läuft, die Figur
## folgt, die Kamera folgt Maggie, H zurück; in der Pause gesperrt (Hinweis); Hilfe in Stufen: im Kindermodus nach 20 s ohne
## Fortschritt sagt MoveEye etwas (echte Wartezeit), dann Pfotenspur und «Zum nächsten Ziel springen» im Pausenmenü (führt
## zum Ziel); beim Beenden ist jede versteckte Ebene wieder da.
## Ende: «Maggie-Spiel-Test OK» oder «SCRIPT ERROR: Maggie-Spiel-Test: …».

var errs: Array = []
var m = null
var st = null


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


func _fremde_ebenen() -> Array:
	var o := []
	for n in root.find_children("*", "CanvasLayer", true, false):
		if n != st and not st.is_ancestor_of(n):
			o.append(n)
	return o


func _finde_knopf(n: Node, text: String) -> Button:
	if n is Button and (n as Button).text == text:
		return n
	for c in n.get_children():
		var b := _finde_knopf(c, text)
		if b != null:
			return b
	return null


func _lauf() -> void:
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://erkunden_tasten.json"))
	m = load("res://main.tscn").instantiate()
	root.add_child(m)
	for i in range(120):
		await process_frame
	await _warte(2.0)
	if m.news != null and m.news.visible:
		m.news.close(false)
	st = m.maggie
	var sichtbar_vorher := {}
	for n in root.find_children("*", "CanvasLayer", true, false):
		if (n as CanvasLayer).visible:
			sichtbar_vorher[n] = true
	var panel_vorher: bool = m.ui_root.visible
	st.control({"do": "reset"})
	st.control({"do": "region", "id": "herbst"})
	var ok: bool = await _bis(func(): return str(st.phase) == "region" and st.spieler() != null, 120.0)
	pruef(ok, "Region Herbst läuft (phase %s)" % st.phase)
	if not ok:
		_ende()
		return
	await _warte(1.5)
	for i in range(3):                                     # die Karte zur Etappe: «Los!» (wie der Spieler)
		var los := _finde_knopf(st._card, T().t("Los!")) if st._card != null and is_instance_valid(st._card) else null
		if los == null:
			break
		los.pressed.emit()
		await _bis(func(): return str(st.phase) == "region" and st._hud.visible, 30.0)
		await _warte(1.0)
	var sp = st.get_node_or_null("maggie_spiel")
	pruef(sp != null, "Modul maggie_spiel ist dabei")
	if sp == null:
		_ende()
		return
	# ---- 2. schlanker Bildschirm --------------------------------------------------------------------------------------
	pruef(not m.ui_root.visible, "Bedienfeld weg")
	var noch := []
	for n in _fremde_ebenen():
		if (n as CanvasLayer).visible and sichtbar_vorher.has(n):
			if n.is_in_group("spiel_bleibt") and m.spacemouse.is_ancestor_of(n):   # Nr. sim-66: nur das Bild und die Hinweise der SpaceMouse bleiben
				continue
			noch.append(str(n.get_path()))
	pruef(noch.is_empty(), "alle Fenster / Leisten von vorher ausgeblendet %s" % [noch])
	pruef(sp.versteckt() > 0, "es wurde etwas ausgeblendet (%d)" % sp.versteckt())
	pruef(st._layer.visible and st._hud.visible, "Spiel-HUD der Geschichte bleibt (layer %s, hud %s)" % [st._layer.visible, st._hud.visible])
	var h = sp.hund()
	pruef(h != null and h._layer != null and h._layer.visible, "Maggies Knöpfe bleiben")
	# the player opens a window himself: it stays open (seconds later, after a new stage)
	var offen: CanvasLayer = null
	for n in sp._weg:
		if is_instance_valid(n):
			offen = n
			break
	if offen != null:
		offen.visible = true                               # (wie wenn der Spieler die Karte öffnet)
		await _warte(2.5)
		sp._on_szene("herbst")
		await _warte(0.5)
		pruef(offen.visible, "selbst geöffnetes Fenster bleibt offen (kein Wieder-Verstecken)")
		offen.visible = false
	sp.fenster(true)
	await _warte(0.3)
	pruef(m.ui_root.visible and sp.versteckt() == 0, "«Fenster zeigen»: alle Ebenen und das Bedienfeld zurück")
	sp.fenster(false)
	await _warte(0.3)
	pruef(sp.versteckt() > 0 and not m.ui_root.visible, "«Fenster ausblenden»: wieder schlank")
	# ---- 1. Figur ⇄ Maggie ----------------------------------------------------------------------------------------------
	pruef(sp.wechsel_taste() == KEY_H, "Taste der Belegung: H")
	await _taste(KEY_H)
	pruef(sp.gesteuert and bool(h.gesteuert), "H: man steuert Maggie %s" % [sp.log_.slice(-3)])
	var hp0: Vector3 = h.hund.global_position
	var fp0: Vector3 = st.spieler_pos()
	for i in range(50):
		sp.test_mv = Vector2(1, 0)
		await _warte(0.05)
	sp.test_mv = Vector2.ZERO
	await _warte(1.5)
	var hp1: Vector3 = h.hund.global_position
	var fp1: Vector3 = st.spieler_pos()
	print("     Maggie %.1f m, Figur %.1f m, Abstand %.1f m" % [hp0.distance_to(hp1), fp0.distance_to(fp1), hp1.distance_to(fp1)])
	pruef(Vector2(hp1.x - hp0.x, hp1.z - hp0.z).length() > 2.0, "Maggie läuft mit dem Stick")
	pruef(Vector2(hp1.x - fp1.x, hp1.z - fp1.z).length() < 6.0, "die Figur folgt Maggie")
	var cam: Camera3D = m.view_cam
	var hin := Vector2(hp1.x - cam.global_position.x, hp1.z - cam.global_position.z).length()
	pruef(hin < 14.0, "die Kamera folgt Maggie (%.1f m)" % hin)
	# the figure must not hide Maggie: off the line camera -> Maggie (sideways) or behind her
	var c2 := Vector2(cam.global_position.x, cam.global_position.z)
	var u := (Vector2(hp1.x, hp1.z) - c2).normalized()
	var f2 := Vector2(fp1.x, fp1.z) - c2
	var quer := absf(u.cross(f2))
	var entlang := u.dot(f2)
	print("     Figur %.1f m seitlich der Sichtlinie, %.1f m entlang (Maggie bei %.1f m)" % [quer, entlang, hin])
	pruef(quer > 0.9 or entlang > hin, "die Figur verdeckt Maggie nicht (seitlich versetzt)")
	await _taste(KEY_H)
	pruef(not sp.gesteuert and not bool(h.gesteuert), "H: wieder die Figur")
	st.control({"do": "pause"})
	await _warte(0.3)
	pruef(not sp.wechsel(true) and sp.sperre() == "Gerade nicht", "Pause: Wechsel gesperrt")
	pruef(_finde_knopf(st._card.seiten["anzeigen"], T().t("Fenster zeigen")) != null, "Pausenmenü: «Fenster zeigen» unter Optionen › Anzeigen (Nr. sim-62)")
	st.control({"do": "weiter"})
	await _warte(0.3)
	# ---- 3. Hilfe in Stufen ------------------------------------------------------------------------------------------------
	m.kids_on = true
	sp._fortschritt()
	st._me_box.visible = false
	ok = await _bis(func(): return int(sp.hilfe_stufe) >= 1, 40.0)
	pruef(ok, "Kindermodus: Hilfe nach 20 s ohne Fortschritt (%.1f s)" % float(sp.info()["ohne_fortschritt"]))
	pruef(st._me_box.visible, "MoveEye sagt den Hinweis")
	sp._t0 -= 40.0
	ok = await _bis(func(): return bool(sp.angebot), 5.0)
	pruef(ok and int(sp.hilfe_stufe) == 3, "Stufe 2 / 3: Pfotenspur und Angebot")
	st.control({"do": "pause"})
	await _warte(0.3)
	var b := _finde_knopf(st._card, T().t("Zum nächsten Ziel springen"))
	pruef(b != null, "Pausenmenü: «Zum nächsten Ziel springen»")
	if b != null:
		var g: Array = st._next_goal()
		b.pressed.emit()
		await _warte(0.5)
		var d := 999.0
		if not g.is_empty():
			var gp: Vector3 = g[0]
			d = Vector2(gp.x - st.spieler_pos().x, gp.z - st.spieler_pos().z).length()
		pruef(str(st.phase) == "region" and d < 6.0, "gesprungen: %.1f m vor dem Ziel" % d)
	m.kids_on = false
	# ---- Ende: alles zurück ------------------------------------------------------------------------------------------------
	st.control({"do": "stop"})
	await _warte(1.5)
	var fehlt := []
	for n in sichtbar_vorher:
		if is_instance_valid(n) and not (n as CanvasLayer).visible:
			fehlt.append(str(n.get_path()))
	pruef(fehlt.is_empty(), "nach dem Ende: jede Ebene wieder sichtbar %s" % [fehlt])
	pruef(m.ui_root.visible == panel_vorher, "nach dem Ende: Bedienfeld wie vorher")
	_ende()


func T():
	return load("res://scripts/i18n.gd")


func _ende() -> void:
	if errs.is_empty():
		print("Maggie-Spiel-Test OK")
		quit(0)
	else:
		printerr("SCRIPT ERROR: Maggie-Spiel-Test: " + "; ".join(errs))
		quit(1)
