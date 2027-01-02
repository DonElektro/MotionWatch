extends SceneTree
## Nr. sim-83, Schalter «Tablet»: im Spiel stehen Finger-Tasten (UI.finger() in ui_style.gd, finger_tasten.gd, tablet.gd, kit_hud.gd,
## rover_pad.gd, explore.gd). Der Finger kommt wie unter Linux als linke Maustaste, dazu einmal als echter zweiter Finger.
##   cd simulator3d && HOME=<test-home> <godot> --headless --fixed-fps 60 --path . -s "$PWD/../werkzeuge/finger_tasten_test.gd" -- --no-update --no-tour
## Aus = nichts davon zu sehen; Ein = Stick und Knöpfe, gehen, umsehen, springen; Controller = weg, Tipp = wieder da.
## Nur ein Teil: FINGER_NUR=erkunden|kit|maggie|hospiz|pc|labor. Bilder (xvfb-run, --rendering-driver opengl3): FINGER_BILD=<ordner>.
## Nr. sim-84: beim Grossvater auch mit einem echten Touchscreen ohne «Tablet» (iPad, Handy), zwei Finger zugleich.
## Ende: «Finger-Tasten-Test OK» oder «SCRIPT ERROR: Finger-Tasten-Test: …».
## CI: --fixed-fps 60

const UI := preload("res://scripts/ui_style.gd")

var main
var errs := []
var n_ok := 0
var bild := ""


func ok(was: String, gut: bool) -> void:
	if gut:
		n_ok += 1
		print("  ok ", was)
	else:
		errs.append(was)
		print("  FEHLER ", was)


func wait(s: float) -> void:
	"""Sekunden im Spiel (Summe der Bildzeiten)"""
	var t := 0.0
	while t < s:
		await process_frame
		t += root.get_process_delta_time()


func bis(f: Callable, s: float) -> bool:
	var t := 0.0
	while t < s:
		if f.call():
			return true
		await process_frame
		t += root.get_process_delta_time()
	return bool(f.call())


func bis_echt(f: Callable, s: float) -> bool:
	"""nach der Uhr (der Countdown einer Runde zählt so)"""
	var t := Time.get_ticks_msec()
	while not f.call() and Time.get_ticks_msec() - t < s * 1000.0:
		await process_frame
	return bool(f.call())


func _initialize() -> void:
	bild = OS.get_environment("FINGER_BILD")
	var f := FileAccess.open("user://simulator_settings.json", FileAccess.WRITE)
	f.store_string(JSON.stringify({"mine_mig": true, "last_scene": "bergtal", "news_popup": false, "start_wahl": "gamen", "ui_stil": "apple"}))
	f.close()
	root.size = Vector2i(1366, 768)
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main
	_run.call_deferred()


func foto(name: String) -> void:
	if bild == "" or DisplayServer.get_name() == "headless":
		return
	DirAccess.make_dir_recursive_absolute(bild)
	RenderingServer.render_loop_enabled = true                # (sonst aus: ohne Grafikkarte viel schneller, braucht --fixed-fps)
	for i in 6:
		await process_frame
	root.get_texture().get_image().save_jpg(bild.path_join(name + ".jpg"), 0.85)
	RenderingServer.render_loop_enabled = false


# ---- der Finger -----------------------------------------------------------------------------------------------------------
func _px(p: Vector2) -> Vector2:
	return p * root.content_scale_factor


func maus(p: Vector2, art: String, vorher := Vector2.ZERO) -> void:
	"""wie ihn Linux schickt: linke Maustaste, vom Gerät 0"""
	var e: InputEventMouse
	if art == "zieh":
		e = InputEventMouseMotion.new()
		e.relative = _px(p - vorher)
		e.button_mask = MOUSE_BUTTON_MASK_LEFT
	else:
		e = InputEventMouseButton.new()
		e.button_index = MOUSE_BUTTON_LEFT
		e.pressed = art == "ab"
		e.button_mask = MOUSE_BUTTON_MASK_LEFT if art == "ab" else 0
	e.position = _px(p)
	e.global_position = _px(p)
	Input.parse_input_event(e)
	await process_frame
	await process_frame


func tippen(p: Vector2) -> void:
	await maus(p, "ab")
	await maus(p, "auf")


func wischen(von: Vector2, weg: Vector2) -> void:
	await maus(von, "ab")
	for i in 5:
		await maus(von + weg * (i + 1) / 5.0, "zieh", von + weg * i / 5.0)
	await maus(von + weg, "auf")


func finger(i: int, p: Vector2, an: bool) -> void:
	"""ein echter Finger (ein Tablet, das Finger meldet); aus dem ersten macht Godot selbst auch noch die Maus"""
	var t := InputEventScreenTouch.new()
	t.index = i
	t.position = _px(p)
	t.pressed = an
	Input.parse_input_event(t)
	await process_frame
	await process_frame


func zieh2(i: int, p: Vector2, vorher: Vector2) -> void:
	var t := InputEventScreenDrag.new()
	t.index = i
	t.position = _px(p)
	t.relative = _px(p - vorher)
	Input.parse_input_event(t)
	await process_frame
	await process_frame


func blick_erk() -> float:
	return main.view_cam.global_rotation.y


func mitte(c: Control) -> Vector2:
	return c.get_global_rect().get_center()


func im_bild(liste: Array) -> bool:
	var vs := Rect2(Vector2.ZERO, root.get_visible_rect().size)
	for c in liste:
		if not vs.encloses((c as Control).get_global_rect()):
			print("    ausserhalb: ", c, " ", c.get_global_rect(), " in ", vs)
			return false
	for a in liste:
		for b in liste:
			if a != b and (a as Control).get_global_rect().grow(-1.0).intersects((b as Control).get_global_rect()):
				print("    übereinander: ", a, " ", a.get_global_rect(), " ", b, " ", b.get_global_rect())
				return false
	return true


func pad_weg(was: String, da: Callable) -> void:
	"""ein Controller, danach die SpaceMouse: die Tasten verschwinden; ein Tipp ins leere Bild bringt sie zurück"""
	var leer := root.get_visible_rect().size * Vector2(0.5, 0.45)
	main.padmap.last_use = main.now() + 0.01
	ok(was + ": Controller benutzt, die Tasten verschwinden", await bis(func(): return not da.call(), 1.0))
	main.padmap.last_use = -100.0
	await tippen(leer)
	ok(was + ": ein Tipp bringt sie zurück", await bis(da, 1.0))
	if main.spacemouse != null:
		main.spacemouse._bewegt_t = main.spacemouse.uhr() + 100.0
		ok(was + ": SpaceMouse bewegt, sie verschwinden", await bis(func(): return not da.call(), 1.0))
		await tippen(leer)
		ok(was + ": ein Tipp bringt sie zurück (2)", await bis(da, 1.0))
		main.spacemouse._bewegt_t = -100.0
		main.tablet._sm_t = -100.0


# ---- die Spiele -----------------------------------------------------------------------------------------------------------
func erkunden() -> void:
	main._control({"action": "spielbereich", "do": "frei"})
	await wait(1.5)
	var p = main.explore.person
	var pad = main.rover_pad
	var da := func() -> bool: return p.touch.visible and pad.is_visible_in_tree() and pad.modulate.a > 0.5
	ok("Erkunden, Aus: keine Finger-Tasten", not p.touch.visible and not UI.finger())
	main.tablet.setzen(true)
	ok("Erkunden, Ein: Knöpfe und Stick zu sehen", await bis(da, 2.0))
	await wait(0.5)
	ok("Erkunden: alles im Bild, nichts übereinander", im_bild(p.touch.knoepfe.values() + [pad]))
	await foto("erkunden")
	var c: Vector2 = pad.get_global_rect().position + pad.center()
	var a: Vector3 = p.figur.pos()
	await maus(c, "ab")
	await maus(c + Vector2(0, -50), "zieh", c)
	await wait(1.2)
	ok("Erkunden: Stick nach oben, die Figur geht %.1f m" % p.figur.pos().distance_to(a), p.figur.pos().distance_to(a) > 0.5)
	await maus(c + Vector2(0, -50), "auf")
	await wait(0.3)
	var sp := mitte(p.touch.knoepfe["sprung"])
	await finger(7, c, true)                               # zwei echte Finger (unter X11 sind die Nummern irgendwelche)
	await zieh2(7, c + Vector2(0, -50), c)
	await wait(0.4)
	await finger(8, sp, true)
	ok("Erkunden: der zweite Finger springt beim Gehen", await bis(func(): return str(p.figur.zustand) == "luft", 1.0) and pad.dragging)
	await finger(8, sp, false)
	await finger(7, c + Vector2(0, -50), false)
	ok("Erkunden: beide Finger weg, der Stick ist los", not pad.dragging)
	await bis(func(): return str(p.figur.zustand) != "luft", 3.0)
	await wait(0.4)
	for pause in [0.0, 0.3]:                               # Nr. sim-85: auch wenn der Finger erst zum Knopf muss (die Figur steht dann schon)
		await maus(c, "ab")
		await maus(c + Vector2(0, -50), "zieh", c)
		await wait(0.6)
		await maus(c + Vector2(0, -50), "auf")
		if pause > 0.0:
			await wait(pause)
		await tippen(sp)
		ok("Erkunden, nur ein Finger, %.1f s Pause: die Figur springt" % pause, await bis(func(): return str(p.figur.zustand) == "luft", 1.0))
		a = p.figur.pos()
		await bis(func(): return str(p.figur.zustand) != "luft", 2.0)
		var weit := Vector2(p.figur.pos().x - a.x, p.figur.pos().z - a.z).length()
		ok("Erkunden, nur ein Finger, %.1f s Pause: der Sprung geht nach vorn (%.1f m)" % [pause, weit], weit > 0.4)
		await wait(1.0)
	await wait(1.2)
	a = p.figur.pos()
	await wait(0.5)
	ok("Erkunden: danach steht sie", p.figur.pos().distance_to(a) < 0.1)
	var o0: float = blick_erk()
	await wischen(root.get_visible_rect().size * Vector2(0.4, 0.5), Vector2(120, 0))
	await wait(0.5)
	ok("Erkunden: Wischen dreht die Ansicht", absf(wrapf(blick_erk() - o0, -PI, PI)) > 0.3)
	await pad_weg("Erkunden", da)
	main.tablet.setzen(false)
	await wait(0.4)
	ok("Erkunden, wieder Aus: weg", not p.touch.visible)
	main.explore.set_on(false)
	await wait(0.5)


func kit() -> void:
	main.control({"action": "kit", "do": "start", "rolle": "sohn", "name": "Test", "figur_test": true, "kette": false})
	var lauf: bool = await bis(func(): return main.kit != null and str(main.kit.phase) == "spiel", 90.0)
	ok("Grossvater: Spiel läuft", lauf)
	if not lauf:
		return
	var k = main.kit
	var h = k.hud
	await wait(1.0)
	ok("Grossvater, Aus: keine Finger-Tasten", not h.touch and not h.stick.visible)
	main.tablet.setzen(true)
	var da := func() -> bool: return h.stick.visible and h._btn_akt.visible and h._btn_sprung.visible
	ok("Grossvater, Ein: Stick, Aktion, Springen", await bis(da, 2.0))
	await wait(0.5)
	ok("Grossvater: alles im Bild, nichts übereinander", im_bild([h.stick, h._btn_akt, h._btn_sprung] + ([h._btn_haltung] if h._btn_haltung.visible else [])))
	await foto("grossvater")
	var c := mitte(h.stick)
	var a: Vector3 = k.figur.a.global_position
	await maus(c, "ab")
	await maus(c + Vector2(0, -60), "zieh", c)
	await wait(1.0)
	ok("Grossvater: Stick, die Figur geht %.1f m" % k.figur.a.global_position.distance_to(a), k.figur.a.global_position.distance_to(a) > 0.4)
	await maus(c + Vector2(0, -60), "auf")
	var ds := mitte(h._btn_sprung)
	await finger(7, c, true)
	await zieh2(7, c + Vector2(0, -60), c)
	await finger(8, ds, true)
	ok("Grossvater: der zweite Finger drückt Springen, der erste geht weiter", h.halt_sprung and h.stick_v.y < -0.5)
	await finger(8, ds, false)
	ok("Grossvater: und lässt es los", not h.halt_sprung)
	var um := root.get_visible_rect().size * Vector2(0.6, 0.35)
	k.set_process(false)
	h.look_d = Vector2.ZERO
	await finger(8, um, true)
	await zieh2(8, um + Vector2(50, 0), um)
	ok("Grossvater: der zweite Finger sieht sich um (%s)" % h.look_d, absf(h.look_d.x - 50.0) < 2.0)
	await finger(8, um, false)
	k.set_process(true)
	await finger(7, c + Vector2(0, -60), false)
	await wait(0.8)
	await maus(c, "ab")
	await maus(c + Vector2(0, -60), "zieh", c)
	await wait(0.3)
	await maus(c + Vector2(0, -60), "auf")
	ok("Grossvater: Stick losgelassen", h.stick_v == Vector2.ZERO)
	await tippen(ds)
	ok("Grossvater, nur ein Finger: der Sprung geht nach vorn", h._nach_bis > float(k.uhr))
	await wait(1.5)
	h.look_d = Vector2.ZERO
	k.set_process(false)
	await wischen(root.get_visible_rect().size * Vector2(0.62, 0.4), Vector2(100, 0))
	ok("Grossvater: Wischen sieht sich um (%s)" % h.look_d, absf(h.look_d.x - 100.0) < 2.0)
	k.set_process(true)
	await wait(0.3)
	await pad_weg("Grossvater", da)
	await maus(c, "ab")
	await maus(c + Vector2(0, -60), "zieh", c)
	k.pause(true)
	await wait(0.3)
	ok("Grossvater: Pause beim Gehen lässt den Stick los", h.stick_v == Vector2.ZERO)
	await maus(c, "auf")
	k.pause(false)
	main.tablet.setzen(false)
	await wait(0.4)
	ok("Grossvater, wieder Aus: weg", not h.stick.visible)
	await _touchscreen(h, da)
	main.control({"action": "kit", "do": "stop"})
	await wait(1.5)


func _touchscreen(h, da: Callable) -> void:
	"""Nr. sim-84: iPad und Handy. Godot kennt den Touchscreen selbst (hier nachgestellt), der Schalter «Tablet» ist aus, die Finger kommen echt"""
	Input.emulate_touch_from_mouse = true
	ok("Touchscreen ohne «Tablet»: Stick, Aktion, Springen", not UI.tablet and DisplayServer.is_touchscreen_available() and await bis(da, 2.0))
	await wait(0.3)
	var n := {"ab": 0, "auf": 0, "akt": 0}
	h._btn_sprung.button_down.connect(func(): n["ab"] += 1)
	h._btn_sprung.button_up.connect(func(): n["auf"] += 1)
	h._btn_akt.button_down.connect(func(): n["akt"] += 1)
	var c := mitte(h.stick)
	var vor := c + Vector2(0, -60)
	var ds := mitte(h._btn_sprung)
	await finger(0, ds, true)
	await finger(0, ds, false)
	ok("Touchscreen: ein Finger allein drückt Springen genau einmal %s" % n, n["ab"] == 1 and n["auf"] == 1 and not h.halt_sprung)
	await finger(0, c, true)
	await zieh2(0, vor, c)
	await finger(1, ds, true)
	ok("Touchscreen: der zweite Finger drückt Springen, der erste geht weiter", n["ab"] == 2 and h.halt_sprung and h.stick_v.y < -0.5)
	await finger(1, ds, false)
	ok("Touchscreen: und lässt es los", n["auf"] == 2 and not h.halt_sprung and h.stick_v.y < -0.5)
	await finger(1, mitte(h._btn_akt), true)
	await finger(1, mitte(h._btn_akt), false)
	ok("Touchscreen: der zweite Finger drückt Aktion", n["akt"] == 1)
	finger(1, ds, true)                                       # ab und auf im gleichen Bild (langsames Gerät)
	await finger(1, ds, false)
	await wait(0.1)
	ok("Touchscreen: ganz kurz getippt, gedrückt und wieder los %s" % n, n["ab"] == 3 and n["auf"] == 3 and not h.halt_sprung)
	await finger(0, vor, false)
	await finger(5, c, true)                                  # umgekehrt: der Finger am Stick ist nicht der, den Godot auch als Maus schickt
	await finger(0, ds, true)
	await finger(0, ds, false)
	finger(0, ds, true)
	await finger(0, ds, false)
	await wait(0.1)
	ok("Touchscreen: kein Tipp zählt doppelt %s" % n, n["ab"] == 5 and n["auf"] == 5 and not h.halt_sprung)
	await finger(5, c, false)
	ok("Touchscreen: Stick los", h.stick_v == Vector2.ZERO)
	Input.emulate_touch_from_mouse = false
	await wait(0.4)
	ok("ohne Touchscreen und «Tablet»: wieder weg", not h.stick.visible)


func maggie() -> void:
	var st = main.maggie
	st.control({"do": "reset"})
	st.control({"do": "region", "id": "herbst"})
	var lauf: bool = await bis(func(): return str(st.phase) == "region" and st.spieler() != null, 120.0)
	ok("Maggie: Herbst läuft", lauf)
	if not lauf:
		return
	await wait(1.5)
	for i in 4:                                              # die Karte zur Etappe: «Los!»
		if not st._card_open():
			break
		for b in st._card.find_children("*", "Button", true, false):
			if (b as Button).text == preload("res://scripts/i18n.gd").t("Los!"):
				b.pressed.emit()
				break
		await wait(1.0)
	if str(st.phase) == "film":
		st._film_skip()
	await bis(func(): return str(st.phase) == "region" and st._hud.visible, 30.0)
	await wait(0.5)
	var f = st._finger
	ok("Maggie, Aus: keine Finger-Tasten", not f.visible)
	main.tablet.setzen(true)
	var da := func() -> bool: return f.visible and f.stick.visible
	ok("Maggie, Ein: Stick zu sehen", await bis(da, 2.0))
	await wait(0.5)
	var teile: Array = [f.stick] + f.knoepfe
	for b in [st._pause_btn, st._kbtn, st.get_node("maggie_spiel").knopf, st._hud_box] + st._modules.filter(func(m): return is_instance_valid(m) and m.get("_box") is Control).map(func(m): return m._box):
		if b.is_visible_in_tree():
			teile.append(b)
	ok("Maggie: alles im Bild, nichts übereinander", im_bild(teile))
	await foto("maggie")
	var c := mitte(f.stick)
	var a: Vector3 = st.spieler_pos()
	await maus(c, "ab")
	await maus(c + Vector2(0, -60), "zieh", c)
	await wait(1.2)
	ok("Maggie: Stick, die Figur geht %.1f m" % st.spieler_pos().distance_to(a), st.spieler_pos().distance_to(a) > 0.5)
	var leer := root.get_visible_rect().size * Vector2(0.55, 0.5)
	var y0: float = st.cam_yaw
	await maus(c + Vector2(0, -60), "auf")
	await finger(7, c, true)
	await zieh2(7, c + Vector2(0, -60), c)
	y0 = st.cam_yaw
	await finger(8, leer, true)
	await zieh2(8, leer + Vector2(100, 0), leer)
	ok("Maggie: der zweite Finger sieht sich um", absf(wrapf(st.cam_yaw - y0, -PI, PI)) > 0.3)
	await finger(8, leer, false)
	await finger(7, c + Vector2(0, -60), false)
	ok("Maggie: Stick losgelassen", f.mv == Vector2.ZERO)
	await wait(0.4)
	y0 = st.cam_yaw
	await wischen(leer, Vector2(100, 0))
	ok("Maggie: Wischen dreht die Ansicht", absf(wrapf(st.cam_yaw - y0, -PI, PI)) > 0.3)
	await pad_weg("Maggie", da)
	main.tablet.setzen(false)
	await wait(0.4)
	ok("Maggie, wieder Aus: weg", not f.visible)
	st.control({"do": "stop"})
	await wait(1.0)


func pc() -> void:
	var lp = main.localplay
	main.gamewiz.apply_preset("kids_pc")
	main.game.set_bots(1)
	lp.start("runner")
	await wait(0.5)
	main.game.start_round()
	ok("PC: Runde läuft", await bis_echt(func(): return main.game.round_state == "play", 45.0))
	var f = lp._finger
	ok("PC, Aus: keine Finger-Tasten", not f.visible)
	main.tablet.setzen(true)
	var da := func() -> bool: return f.visible and f.stick.visible
	ok("PC, Ein: Stick und Knöpfe", await bis(da, 2.0) and f.knoepfe.size() >= 4)
	await wait(0.3)
	ok("PC, Schleicher: alles im Bild, nichts übereinander", im_bild([f.stick] + f.knoepfe + ([lp.pause_btn] if lp.pause_btn.visible else [])))
	await foto("schleicher")
	var c := mitte(f.stick)
	var w0: float = lp.p["yaw"]
	await maus(c, "ab")
	await maus(c + Vector2(0, -60), "zieh", c)
	await wait(0.2)
	ok("PC: der Stick geht vorwärts (%.2f) und dreht die Ansicht nicht" % float(lp.p["my"]), float(lp.p["my"]) < -0.5 and is_equal_approx(w0, float(lp.p["yaw"])))
	await maus(c + Vector2(0, -60), "auf")
	var h0: int = lp.p["actor"].ctl_posture
	await tippen(mitte(f.knoepfe[0]))
	ok("PC: «Ducken» wirkt einmal", h0 == 0 and int(lp.p["actor"].ctl_posture) == 1)
	await wischen(root.get_visible_rect().size * Vector2(0.45, 0.4), Vector2(100, 0))
	ok("PC: Wischen sieht sich um", absf(wrapf(float(lp.p["yaw"]) - w0, -PI, PI)) > 0.3)
	await pad_weg("PC", da)
	lp.stop()
	main.game.end_round()
	await wait(0.5)
	main.game_mode = "guard"
	lp.start("guard")
	await wait(0.4)
	main.game.start_round()
	await bis_echt(func(): return main.game.round_state == "play", 30.0)
	await wait(0.5)
	if lp.role == "guard":
		ok("PC, Wächter: Knöpfe ohne Stick", f.visible and not f.stick.visible)
		var teile: Array = f.knoepfe.duplicate()
		for o in main.game.shut._ui:
			if o != null and o.visible and o.btn != null and o.btn.is_visible_in_tree():
				teile.append(o.btn)
		ok("PC, Wächter: nichts übereinander (%d)" % teile.size(), im_bild(teile))
		await foto("waechter")
	else:
		ok("PC, Wächter: gestartet", false)
	main.tablet.setzen(false)
	await wait(0.3)
	ok("PC, wieder Aus: weg", not f.visible)
	lp.stop()
	await wait(0.5)


func hospiz() -> void:
	var h = main.horror
	h.set_password("%d" % (1000 + randi() % 9000))         # irgendeines, nur im Test-HOME
	main.kids_on = false
	h.command({"do": "start", "chapter": 1, "strength": 0.0, "end": "offen"})
	var lauf: bool = await bis_echt(func(): return h.running and str(h.phase) == "intro", 90.0)
	ok("Hospiz: Nacht 1 bereit", lauf)
	if not lauf:
		return
	h._night_go()
	h._morning()
	await wait(0.3)
	h.raetsel._found()
	h.raetsel._done()
	h._choose("d1", "follow")
	await wait(1.0)
	var p = main.explore.person
	var pad = main.rover_pad
	ok("Hospiz: man geht selbst", main.explore.person_on() and str(h.wege.modus) == "spur")
	ok("Hospiz, Aus: keine Finger-Tasten", not p.touch.visible)
	main.tablet.setzen(true)
	var da := func() -> bool: return p.touch.visible and pad.is_visible_in_tree() and pad.modulate.a > 0.5
	ok("Hospiz, Ein: Knöpfe und Stick zu sehen", await bis(da, 2.0))
	await wait(1.0)
	ok("Hospiz: alles im Bild, nichts übereinander", im_bild(p.touch.knoepfe.values() + [pad]))
	await foto("hospiz")
	var c: Vector2 = pad.get_global_rect().position + pad.center()
	var a: Vector3 = p.figur.pos()
	await maus(c, "ab")
	await maus(c + Vector2(0, -50), "zieh", c)
	await wait(1.2)
	ok("Hospiz: Stick, die Figur geht %.1f m" % p.figur.pos().distance_to(a), p.figur.pos().distance_to(a) > 0.5)
	await maus(c + Vector2(0, -50), "auf")
	await pad_weg("Hospiz", da)
	main.tablet.setzen(false)
	await wait(0.4)
	ok("Hospiz, wieder Aus: weg", not p.touch.visible)
	h.command({"do": "stop"})
	await wait(1.0)


func labor() -> void:
	main.tablet.setzen(true)
	main.control({"action": "roboter", "do": "open"})
	await wait(3.0)
	if main.get("roboter") == null:
		ok("Labor: offen", false)
		return
	ok("Roboter-Labor, Ein: weiss vom Finger", main.roboter.touch)
	var L = main.roboter
	var f = L._finger
	ok("Roboter-Labor, Ein: Stick zu sehen", await bis(func(): return f.visible and f.stick.visible, 2.0))
	var teile: Array = [f.stick] + f.knoepfe
	for b in [L.pip_box, L._w["viewbar"], L._w["info_box"]]:
		if b.is_visible_in_tree():
			teile.append(b)
	ok("Roboter-Labor: alles im Bild, nichts übereinander", im_bild(teile))
	await foto("labor")
	var c := mitte(f.stick)
	await maus(c, "ab")
	await maus(c + Vector2(0, -60), "zieh", c)
	await wait(0.5)
	ok("Roboter-Labor: der Stick fährt vorwärts (%s)" % L.steu.out, L.steu.maus.y > 0.5 and L.steu.out.y > 0.0)
	await maus(c + Vector2(0, -60), "auf")
	await wait(1.0)
	ok("Roboter-Labor: losgelassen, Stopp", L.steu.maus == Vector2.ZERO and absf(L.steu.out.y) < 0.05)
	await maus(mitte(f.knoepfe[1]), "ab")
	await wait(0.4)
	ok("Roboter-Labor: «Drehen» halten dreht (%s)" % L.steu.out, L.steu.maus_dreh > 0.5)
	await maus(mitte(f.knoepfe[1]), "auf")
	ok("Roboter-Labor: «Drehen» los, Stopp", L.steu.maus_dreh == 0.0)
	await pad_weg("Roboter-Labor", func(): return f.visible)
	main.tablet.setzen(false)
	await wait(0.3)
	ok("Roboter-Labor, wieder Aus: weg", not f.visible)
	main.control({"action": "roboter", "do": "close"})


func _run() -> void:
	RenderingServer.render_loop_enabled = false
	for i in 300:
		await wait(0.1)
		if main.kids != null and main.tablet != null and main.quick != null and main.gamen != null and not (main.laden != null and main.laden.an):
			break
	await wait(2.0)
	main.eco_idle = false
	main.weather = "clear"
	main.bt_season = "sommer"
	main.set_hour(11.0)
	main.handy.set_mode("tablet")
	if main.mini_box != null:
		main.mini_box.set_process(false)
		if main.mini_box.mini:
			main.mini_box.leave()
	if main.news != null and main.news.visible:
		main.news.close(false)
	var nur := OS.get_environment("FINGER_NUR")
	for t in ["erkunden", "kit", "maggie", "hospiz", "pc", "labor"]:
		if nur == "" or nur == t:
			await call(t)
	if errs.is_empty():
		print("Finger-Tasten-Test OK (%d Prüfungen)" % n_ok)
	else:
		for e in errs:
			print("SCRIPT ERROR: Finger-Tasten-Test: ", e)
	quit(0 if errs.is_empty() else 1)
