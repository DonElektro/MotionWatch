extends SceneTree
## Test Nr. sim-62 «Gamen» in Maggie, im Hospiz und beim Spiel am PC, echte Welt, ohne Bild:
##   cd simulator3d && HOME=/tmp/<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/gamen_geschichten_test.gd" -- --no-update --no-tour
##       [--nur=maggie,hospiz,pc] [--bilder=<Ordner>] (mit Bild: xvfb-run, --rendering-driver opengl3, --fixed-fps 60)
## Geprüft, je Spiel bei 1600 × 900, 844 × 390 und 390 × 844: kein Feld liegt über einem anderen, keines ragt hinaus, die mittleren 50 × 50 %
## sind frei; «II» oben rechts öffnet die Pause, darin steht überall dieselbe Reihenfolge und jeder Punkt von früher ist erreichbar;
## «Automatisch»: Ziel und Kompass gehen beim Laufen weg und kommen beim Stehen wieder; «Aus» und «Immer»; Hospiz: die Bilder von
## MoveEye nur bei Bewegung oder im Rätsel, am Handy nur eines. Unter «MoveEye testen» steht jedes Feld genau, wo es immer stand.
## Ende: «Gamen-Geschichten-Test OK» oder «SCRIPT ERROR: Gamen-Geschichten-Test: …».

const GROESSEN := [Vector2i(1600, 900), Vector2i(844, 390), Vector2i(390, 844)]
const PW := "test-gamen-1234"             # nur im Test-HOME

var errs: Array = []
var m = null
var A = null                              # spiel_anzeigen.gd
var uhr := 1000.0
var bilder := ""


func _init() -> void:
	_lauf.call_deferred()


func _warte(s: float) -> void:
	await create_timer(s, true, false, true).timeout


func pruef(gut: bool, was: String, mehr = null) -> void:
	print(("ok   " if gut else "FEHL ") + was + ("" if gut or mehr == null else "  " + str(mehr)))
	if not gut:
		errs.append(was)


func _bis(cond: Callable, secs: float) -> bool:
	var t := Time.get_ticks_msec()
	while Time.get_ticks_msec() - t < secs * 1000.0:
		if cond.call():
			return true
		await process_frame
	return cond.call()


func _wert(name_: String) -> String:
	for a in OS.get_cmdline_user_args():
		if str(a).begins_with("--" + name_ + "="):
			return str(a).get_slice("=", 1)
	return ""


func T(t: String, a := []) -> String:
	return load("res://scripts/i18n.gd").t(t, a)


# ---- messen --------------------------------------------------------------------------------------------------------------------------
func felder(n: Node, aus: Array) -> Array:
	"""alles, was man als eigenes Feld sieht: [Rechteck, Name, Text]; ein Kasten zählt mit seinem Inhalt als eines"""
	for k in n.get_children():
		if k is CanvasLayer:
			if k.visible:
				felder(k, aus)
			continue
		if k is Window:
			continue
		if k is CanvasItem and not k.visible:
			for l in k.find_children("*", "CanvasLayer", true, false):   # (eine eigene Ebene bleibt sichtbar, auch unter einem versteckten Teil)
				if l.visible and _erste_ebene(l, k):
					felder(l, aus)
			continue
		if k is Control and k.modulate.a > 0.05:
			var r: Rect2 = k.get_global_rect()
			var s := Vector2(root.size)
			var voll: bool = r.size.x >= s.x * 0.95 and r.size.y >= s.y * 0.95
			var leer: bool = (k is Label or k is Button) and str(k.text) == ""
			var feld: bool = k is PanelContainer or k is BaseButton or k is Label or k is TextureRect or k is ProgressBar \
					or not k.draw.get_connections().is_empty() or (k.get_script() != null and k.get_child_count() == 0)
			if feld and not voll:
				if not leer and r.size.x > 2.0 and r.size.y > 2.0 and Rect2(Vector2.ZERO, s).intersects(r):
					aus.append([r, k.name + "/" + k.get_class(), str(k.get("text")).left(40) if k is Label or k is Button else ""])
				continue
		elif k is Control:
			continue
		felder(k, aus)
	return aus


func _erste_ebene(l: Node, bis: Node) -> bool:
	"""keine andere Ebene zwischen l und bis (sie zählt ihre eigenen mit)"""
	var p := l.get_parent()
	while p != null and p != bis:
		if p is CanvasLayer:
			return false
		p = p.get_parent()
	return true


func liste(F: Array) -> String:
	var o := ""
	for f in F:
		o += "\n       %s %s «%s»" % [Rect2i(f[0]), f[1], f[2]]
	return o


func frei(wo: String, mitte := true) -> void:
	"""nichts übereinander, nichts ausserhalb, die Mitte frei"""
	var F := felder(root, [])
	if F.is_empty():
		print("     leer: Maggie %s, Bild %s, Ebene %s" % [m.maggie.phase, m.maggie._hud != null and m.maggie._hud.visible, m.maggie._layer != null and m.maggie._layer.visible])
	var s := Vector2(root.size)
	var kern := Rect2(s * 0.25, s * 0.5)
	var schlecht := []
	for i in F.size():
		var a: Rect2 = F[i][0]
		if not Rect2(Vector2.ZERO, s).grow(1.0).encloses(a):
			schlecht.append("%s «%s» ragt hinaus" % [F[i][1], F[i][2]])
		if mitte and kern.intersects(a):
			schlecht.append("%s «%s» in der Mitte" % [F[i][1], F[i][2]])
		for j in i:
			var x := a.intersection(F[j][0])
			if x.size.x > 2.0 and x.size.y > 2.0:
				schlecht.append("%s «%s» über %s «%s»" % [F[i][1], F[i][2], F[j][1], F[j][2]])
	pruef(schlecht.is_empty() and not F.is_empty(), "%s bei %d × %d: Mitte frei, nichts übereinander (%d Felder)" % [wo, root.size.x, root.size.y, F.size()], str(schlecht) + liste(F))


func foto(name_: String) -> void:
	if bilder == "":
		return
	var alt := RenderingServer.render_loop_enabled
	RenderingServer.render_loop_enabled = true
	for i in 6:
		await process_frame
	root.get_texture().get_image().save_png(bilder.path_join(name_ + ("_handy" if root.size.x < 600 else "_quer" if root.size.y < 500 else "_pc") + ".png"))
	RenderingServer.render_loop_enabled = alt


func groesse(g: Vector2i) -> void:
	root.size = g
	await _warte(0.8)


# ---- «Gamen» und die Uhr der Anzeigen ----------------------------------------------------------------------------------------------------
func gamen(an: bool) -> void:
	m.gamen.waehlen("gamen" if an else "testen")
	m.spiel_anzeigen = "auto"


func vor(s: float, je := Callable()) -> void:
	"""die Uhr von spiel_anzeigen.gd um s Sekunden weiter, in kleinen Schritten"""
	var n := int(ceil(s / 0.5))
	for i in n:
		uhr += s / n
		A.zeit_test = uhr
		if je.is_valid():
			je.call()
		await process_frame
		await process_frame


# ---- die Pause ----------------------------------------------------------------------------------------------------------------------------
func klick(b: Control) -> void:
	"""mit der Maus, wie der Spieler (Knöpfe unter einem anderen Feld bekämen nichts)"""
	var p := b.get_global_rect().get_center()
	for an in [true, false]:
		var ev := InputEventMouseButton.new()
		ev.button_index = MOUSE_BUTTON_LEFT
		ev.pressed = an
		ev.position = p
		ev.global_position = p
		root.push_input(ev)
		await process_frame
		await process_frame


func taste(k: int) -> void:
	for an in [true, false]:
		var ev := InputEventKey.new()
		ev.keycode = k
		ev.physical_keycode = k
		ev.pressed = an
		Input.parse_input_event(ev)
		await process_frame
		await process_frame


func pause(wo: String, karte: Callable, knopf: Button, punkte: Array) -> void:
	"""«II» öffnet sie; Weiter · Extras · Karte · Spielstand · Optionen · Beenden; punkte = Knotennamen, die es darin geben muss"""
	await klick(knopf)
	await _warte(0.4)
	var p = karte.call()
	pruef(p != null and is_instance_valid(p) and p.has_method("zurueck") and p.is_visible_in_tree(), wo + ": «II» öffnet die Pause", [p, knopf.is_visible_in_tree(), m.maggie.phase, root.gui_get_hovered_control()])
	if p == null or not p.has_method("zurueck"):
		return
	pruef(not knopf.is_visible_in_tree(), wo + ": in der Pause ist «II» weg")
	var y := -1.0
	var x := -1.0
	var der_reihe_nach := true
	for n in ["weiter", "karte", "spielstand", "optionen", "beenden"]:
		var b: Control = p.find_child(n, true, false)
		if b == null or not b.is_visible_in_tree():
			der_reihe_nach = false
			break
		var o := b.get_global_rect().position
		der_reihe_nach = der_reihe_nach and (o.y > y or (o.y == y and o.x > x))
		y = o.y
		x = o.x
	pruef(der_reihe_nach, wo + ": Weiter, Karte, Spielstand, Optionen, Beenden in dieser Reihenfolge")
	pruef(Rect2(Vector2.ZERO, Vector2(root.size)).encloses(p.get_global_rect()), wo + ": die Pause passt ins Bild", p.get_global_rect())
	for n in ["steuerung", "y_umkehren", "pflanzen_spiel"] + punkte:
		pruef(p.find_child(n, true, false) != null, "%s: «%s» ist da" % [wo, n])
	pruef(p.find_children("beenden", "Button", true, false).size() == 1 and p.find_child("Beenden", true, false) == null, wo + ": «Beenden» steht nur einmal da")
	await foto(wo.to_lower().replace(" ", "_") + "_pause")
	# Esc: zuerst die Unterseite, dann die Pause
	p._sc.ensure_control_visible(p.find_child("optionen", true, false))     # (Handy quer: die Liste rollt)
	await process_frame
	await process_frame
	await klick(p.find_child("optionen", true, false))
	pruef(p.seite == "optionen", wo + ": Optionen offen", p.seite)
	await taste(KEY_ESCAPE)
	pruef(is_instance_valid(p) and karte.call() == p and p.seite == "haupt", wo + ": Esc geht eine Seite zurück")
	await taste(KEY_ESCAPE)
	await _warte(0.2)
	pruef(not _pause_offen(karte), wo + ": Esc nochmals: es geht weiter")


func _pause_offen(karte: Callable) -> bool:
	var p = karte.call()
	return p != null and is_instance_valid(p) and not p.is_queued_for_deletion() and p.has_method("zurueck")


# ---- Ablauf --------------------------------------------------------------------------------------------------------------------------------
func _lauf() -> void:
	bilder = _wert("bilder")
	if bilder != "":
		RenderingServer.render_loop_enabled = false
	var data := OS.get_user_data_dir()
	if not (data.begins_with("/tmp/") or OS.get_environment("HOME").begins_with("/tmp/")):
		push_error("Gamen-Geschichten-Test: nur mit einem Test-HOME unter /tmp (jetzt: %s)" % data)
		quit(1)
		return
	root.size = GROESSEN[0]
	A = load("res://scripts/spiel_anzeigen.gd")
	m = load("res://main.tscn").instantiate()
	m.news_popup = false
	root.add_child(m)
	current_scene = m
	m.mini_box.auto = false                                  # (ohne Bild gilt das Fenster als verkleinert)
	for i in 120:
		await process_frame
	await _warte(2.0)
	m.eco_idle = false
	m.auto_perf = false
	m.kids_on = false
	root.size = GROESSEN[0]
	pruef("pause_btn" in m.localplay and "_pause_btn" in m.maggie and "b_ii" in m.horror.spiel, "Maggie, Hospiz und Spiel am PC haben «II» für das Gamen")
	if not errs.is_empty():
		_ende()
		return
	var nur := _wert("nur")
	for e in [["pc", _pc], ["maggie", _maggie], ["hospiz", _hospiz]]:
		if nur == "" or e[0] in nur.split(","):
			A.zeit_test = uhr
			await e[1].call()
			A.zeit_test = -1.0
			await groesse(GROESSEN[0])
	_ende()


func _pc() -> void:
	var l = m.localplay
	m.gamewiz.apply_preset("kids_pc")
	m.game.set_bots(0)
	l.start("runner")
	m.game.start_round()
	pruef(await _bis(func(): return m.game.round_state == "play" and str(l._st.get("rs", "")) == "play", 40.0), "Spiel am PC: die Runde läuft", m.game.round_state)
	await _warte(0.5)
	var vorher := [l._bar.position, l.arrow.position, l.help_l.position, l.help_l.visible]
	pruef(not l.pause_btn.visible and l.help_l.visible, "Spiel am PC, «MoveEye testen»: kein «II», die Tastenzeile ist da")
	gamen(true)
	for g in GROESSEN:
		await groesse(g)
		if g.x < 1000 and m.entdecken != null:                  # («Foto fürs Buch» kommt, wenn gerade ein Tier im Bild ist: nicht im Test)
			m.entdecken.set_process(false)
			m.entdecken._set_photo("")
		frei("Spiel am PC")
		pruef(l.pause_btn.is_visible_in_tree() and not l.help_l.visible, "Spiel am PC bei %d × %d: «II» da, keine Tastenzeile" % [g.x, g.y])
		await foto("pc")
		await pause("PC", func(): return l.menu_box, l.pause_btn, [])
		pruef(l.active, "Spiel am PC: die Runde läuft noch")
	l._open_menu()
	var hz: CheckButton = l.menu_box.seiten["spiel"].find_child("game_heart", true, false)
	var hz0 := bool(m.game_heart)
	hz.button_pressed = not hz0
	pruef(bool(m.game_heart) != hz0, "Spiel am PC, Optionen › Spiel: «Herzschlag» schaltet die Einstellung")
	hz.button_pressed = hz0
	l._close_menu()
	await groesse(GROESSEN[0])
	m.entdecken.set_process(true)
	m.spiel_anzeigen = "immer"
	await _warte(0.4)
	pruef(l.help_l.visible, "Spiel am PC, «Immer»: die Tastenzeile ist da")
	gamen(false)
	await _warte(0.5)
	pruef([l._bar.position, l.arrow.position, l.help_l.position, l.help_l.visible] == vorher and not l.pause_btn.visible, "Spiel am PC: «MoveEye testen» sieht aus wie vorher",
			[vorher, l._bar.position, l.arrow.position, l.help_l.position])
	l._open_menu()
	await _warte(0.3)
	l.menu_box.find_child("beenden", true, false).pressed.emit()
	await _warte(0.5)
	pruef(not l.active and l.menu_box == null, "Spiel am PC: «Beenden» beendet und räumt die Pause weg")
	if m.game.round_state in ["countdown", "play"]:
		m.game.end_round()
	await _warte(0.5)


func _maggie_lage(st) -> Array:
	return [st._hud_box.position, st._hud_box.visible, st._arrow.offset_top, st._hud_goal.offset_left, st._hud_goal.offset_top, st._kbtn.offset_left, st._kbtn.offset_top, st._help.visible,
			st._hud_tasks.text, st.get_node("maggie_spiel").knopf.visible, st.get_node("maggie_hund")._bar.visible, st.get_node("maggie_gefahr")._box.visible,
			st.get_node("maggie_hund")._unten.offset_bottom]


func _maggie() -> void:
	var st = m.maggie
	st.control({"do": "reset"})
	st.control({"do": "region", "id": "herbst"})
	pruef(await _bis(func(): return str(st.phase) == "region" and st.spieler() != null, 200.0), "Maggie läuft", st.phase)
	await _warte(1.0)
	for i in 3:                                              # die Karte zur Etappe: «Los!» (wie der Spieler)
		await _bis(func(): return st._card != null and is_instance_valid(st._card) and not st._card.is_queued_for_deletion(), 4.0)
		if st._card == null or not is_instance_valid(st._card):
			break
		for b in st._card.find_children("*", "Button", true, false):
			if b.text == T("Los!"):
				b.pressed.emit()
				break
		await _bis(func(): return str(st.phase) == "region" and st._hud.visible, 30.0)
		await _warte(0.5)
	pruef(st._hud.visible, "Maggie: das Bild zum Spielen")
	st._safe_until = m.now() + 100000.0                       # (kein Tier unterbricht den Test)
	st._me_box.visible = false
	st._tipp.visible = false
	var sp = st.get_node("maggie_spiel")
	var hu = st.get_node("maggie_hund")
	await _warte(0.5)
	var vorher := _maggie_lage(st)
	pruef(not st._pause_btn.visible and st._help.visible and vorher[8].split("\n").size() > 2, "Maggie, «MoveEye testen»: kein «II», ganze Liste, Tastenzeile")
	gamen(true)
	for g in GROESSEN:
		await groesse(g)
		sp._fortschritt()
		A.nach_pause()
		st._me_box.visible = false
		st._tipp.visible = false
		hu._msg.visible = false
		await _warte(0.3)
		pruef(st._hud_box.visible and st._arrow.visible and st._pause_btn.visible, "Maggie bei %d × %d: Ziel, Pfeil, «II» sind da" % [g.x, g.y])
		pruef(st._hud_tasks.text.split("\n").size() == 1 and st._hud_tasks.text != "", "Maggie: oben links nur die nächste Aufgabe", st._hud_tasks.text)
		frei("Maggie")
		await foto("maggie")
		var laufen := func():
			sp._fortschritt()
			sp.test_mv = Vector2(0.4, 0)
		await vor(12.0, laufen)
		pruef(not st._hud_box.visible and not st._arrow.visible and not st._hud_goal.visible, "Maggie: nach 12 s Laufen sind Ziel und Pfeil weg", [st._hud_tasks.text, st._hud_box.visible, st._arrow.visible])
		sp.test_mv = Vector2.ZERO
		await _warte(0.2)
		await vor(5.0, func(): sp._fortschritt())
		pruef(st._hud_box.visible and st._arrow.visible, "Maggie: stehen bleiben bringt sie wieder")
		sp.angebot = true
		await pause("Maggie", func(): return st._card, st._pause_btn, ["springen", "zur_auswahl", "fenster_zeigen", "spielstand_wechseln"])
		pruef(str(st.phase) == "region", "Maggie: nach der Pause geht es weiter", st.phase)
	await groesse(GROESSEN[0])
	# Maggies Knöpfe haben am PC keine Taste: an einer Station und nach Stillstand sind sie da, sonst nicht
	hu._steht_t = 0.0
	sp._fortschritt()
	var st_: Dictionary = hu.aktuell()
	if not hu._nah(st_, 9.0):
		sp.test_mv = Vector2(0.4, 0)
		await _warte(0.3)
		pruef(not hu._bar.visible, "Maggie am PC: unterwegs keine Knöpfe unten")
		sp.test_mv = Vector2.ZERO
	pruef(await _bis(func(): return hu._bar.visible, 8.0), "Maggie am PC: wer stehen bleibt, sieht «Riechen», «Graben», «Durchschlüpfen»")
	m.spiel_anzeigen = "aus"
	sp._fortschritt()
	await _warte(0.3)
	pruef(not st._hud_box.visible and not st._arrow.visible and not st._pause_btn.visible, "Maggie, «Aus»: Ziel, Pfeil und «II» weg (am PC)")
	m.explore.device = "touch"
	await _warte(0.3)
	pruef(st._pause_btn.visible and hu._bar.visible and sp.knopf.visible, "Maggie, «Aus» mit dem Finger: «II» und die Knöpfe zum Spielen bleiben")
	m.explore.device = "mouse"
	sp.hilfe_stufe = 1
	await _warte(0.3)
	pruef(st._arrow.visible, "Maggie, «Aus»: wer feststeckt, sieht den Pfeil (MoveEye spricht davon)")
	m.spiel_anzeigen = "immer"
	await _warte(0.3)
	pruef(st._hud_tasks.text.split("\n").size() > 2 and st._help.visible, "Maggie, «Immer»: ganze Liste und Tastenzeile")
	# Ende: zurück zu «MoveEye testen»
	gamen(false)
	await _warte(0.5)
	var nachher := _maggie_lage(st)
	pruef(nachher == vorher, "Maggie: «MoveEye testen» sieht aus wie vorher", [vorher, nachher])
	# «Speichern und zur Auswahl»: zuerst endet die Geschichte, dann kommt die Wahl des Spielstands
	gamen(true)
	st._pause()
	await _warte(0.3)
	st._card.find_child("spielstand_wechseln", true, false).pressed.emit()
	pruef(await _bis(func(): return not st.running and not m.ein_fenster.offen().is_empty(), 10.0), "Maggie: «Speichern und zur Auswahl» beendet und öffnet die Wahl", [st.running, m.ein_fenster.offen()])
	await _warte(0.5)
	gamen(false)
	m.mehr.close_window()
	await _warte(0.5)


func _hospiz_lage(h) -> Array:
	var sp = h.spiel
	return [h._hud_title.position, h._hud_bilder.scale, h._hud_bilder.position, h._hud_bilder.visible, h._hud_hint.visible, sp._bar.position, sp._b_fuss.visible, sp._b_pause.visible,
			sp._b_fenster.visible, h._hud_sub.offset_top, h._hud_alarm.offset_top]


func _hospiz() -> void:
	var h = m.horror
	var sp = h.spiel
	h.set_password(PW)
	h.command({"do": "start", "chapter": 1, "strength": 0.0})
	pruef(await _bis(func(): return h.running and str(h.phase) == "intro", 200.0), "Hospiz: Nacht 1", h.phase)
	h.filme.ueberspringen()
	await _warte(0.5)
	h.command({"do": "go"})
	h._beats = []                                              # (nichts von selbst: der Test bewegt die Gestalt)
	h._amb_next = 1.0e9
	h._fig_hide()
	sp._sag_bis = 0.0
	await _warte(0.6)
	var vorher := _hospiz_lage(h)
	pruef(not sp.b_ii.visible and vorher[3] and vorher[6] and vorher[7] and vorher[8], "Hospiz, «MoveEye testen»: Bilder und alle drei Knöpfe wie immer", vorher)
	gamen(true)
	for g in GROESSEN:
		await groesse(g)
		h._fig_hide()
		h._clip_pending.clear()
		sp._bilder_bis = -100.0
		h._sub_until = 0.0
		h._alarm_until = 0.0
		A.nach_pause()
		await _warte(0.3)
		pruef(not h._hud_bilder.visible, "Hospiz bei %d × %d: ruhig = keine Bilder von MoveEye" % [g.x, g.y])
		pruef(sp.b_ii.is_visible_in_tree() and sp._b_fuss.is_visible_in_tree() and not sp._b_pause.visible and not sp._b_fenster.visible, "Hospiz: «II» und unten «Erkunden»")
		frei("Hospiz")
		h._fig_place(20.0, 14.0, -20.0, false, false)
		await _warte(0.4)
		pruef(h._hud_bilder.visible, "Hospiz: etwas bewegt sich, die Bilder sind da")
		var sicht: Array = h._hud_bilder.get_children().filter(func(c): return c.visible)
		pruef(sicht.size() == (2 if g.x > 1000 else 1), "Hospiz: %d Bild(er)" % sicht.size())
		pruef(h._hud_bilder.scale.x < 0.61, "Hospiz: die Bilder sind klein", h._hud_bilder.scale)
		frei("Hospiz mit Bildern")
		await foto("hospiz")
		h._sub("Ganz nah, im Nebel: «Hier oben … hier!»", 9.0)
		h._alarm("MoveEye: Alarm – PIR Zelt. Im Kamerabild: niemand.")
		sp.sag("Bleib beim Zelt. Ich sage dir, wenn etwas kommt.", 9.0)
		await _warte(0.4)
		frei("Hospiz mit Alarm und Untertitel", false)
		h._sub_until = 0.0
		h._alarm_until = 0.0
		sp._sag_bis = 0.0
		h._fig_hide()
		sp._bilder_bis = -100.0
		await pause("Hospiz", func(): return h._card, sp.b_ii, ["zum_morgen", "schreck_staerke", "fenster_zeigen", "spielstand_wechseln"])
		pruef(not h.paused and str(h.phase) == "night", "Hospiz: nach der Pause geht die Nacht weiter")
	await groesse(GROESSEN[0])
	m.spiel_anzeigen = "aus"
	h._fig_place(20.0, 14.0, -20.0, false, false)
	await _warte(0.3)
	pruef(not h._hud_bilder.visible and not h._hud_title.visible and not sp.b_ii.visible, "Hospiz, «Aus»: Titel, Bilder und «II» weg (am PC)")
	m.spiel_anzeigen = "immer"
	h._fig_hide()
	await _warte(0.3)
	pruef(h._hud_bilder.visible and h._hud_bilder.scale.x == 1.0 and h._hud_hint.visible, "Hospiz, «Immer»: beide Bilder gross, immer da")
	m.spiel_anzeigen = "auto"
	await _zu_fuss(h, sp)
	gamen(false)
	await groesse(GROESSEN[0])
	var nachher := _hospiz_lage(h)
	pruef(nachher == vorher, "Hospiz: «MoveEye testen» sieht aus wie vorher", [vorher, nachher])
	# Rätsel 1: beim Suchen hilft das Wärmebild
	gamen(true)
	h._morning()
	pruef(await _bis(func(): return str(h.raetsel.active) == "k1", 5.0), "Hospiz: Rätsel «Der Hüttenschlüssel»")
	h.raetsel._search()
	await _warte(0.4)
	pruef(h._hud_bilder.is_visible_in_tree(), "Hospiz: beim Suchen im Rätsel sind die Bilder da")
	for g in GROESSEN:
		await groesse(g)
		frei("Hospiz beim Suchen")
	await groesse(GROESSEN[0])
	gamen(false)
	h.stop()
	await _warte(1.0)


func _zu_fuss(h, sp) -> void:
	var p = m.explore.person
	pruef(sp.zu_fuss(true) and await _bis(func(): return m.explore.person_on(), 5.0), "Hospiz: zu Fuss")
	for g in GROESSEN:
		p.touch.forced = 1 if g.x < 1000 else 0
		await groesse(g)
		sp._sag_bis = 0.0
		await _warte(1.2)
		pruef(sp.b_ii.is_visible_in_tree() and not p.ruhe.knopf.visible, "Hospiz zu Fuss bei %d × %d: «II» statt «☰ Menü»" % [g.x, g.y])
		pruef(not m.explore.visible, "Hospiz zu Fuss: die Leiste oben ist weg")
		var ko: Control = p.sachen._kompass
		pruef(ko.is_visible_in_tree() and (g.x < 1000 or ko.position.y < 10.0), "Hospiz zu Fuss: wer steht, sieht den Kompass ganz oben", ko.position)
		frei("Hospiz zu Fuss", g.x > 1000)
		await foto("hospiz_zu_fuss")
	p.touch.forced = 0
	await groesse(GROESSEN[0])
	await pause("Hospiz zu Fuss", func(): return h._card, sp.b_ii, ["zum_lager", "zum_morgen", "fenster_zeigen"])
	pruef(sp._geht(), "Hospiz zu Fuss: nach der Pause ist man noch unterwegs")
	await taste(KEY_ESCAPE)
	pruef(await _bis(func(): return not m.explore.on, 3.0) and not h.paused, "Hospiz zu Fuss: Esc führt zurück zum Lager, nicht in die Pause", [m.explore.on, h.paused, m.explore.is_processing_input(), p.camp._frage if "_frage" in p.camp else "", felder(root, [])])
	pruef(not p.leisten_haken.has(sp.leiste_aus), "Hospiz: der Haken beim Erkunden ist wieder weg")
	await _warte(0.4)


func _ende() -> void:
	DirAccess.remove_absolute(OS.get_user_data_dir().path_join("bergtal_horror.json"))
	if errs.is_empty():
		print("Gamen-Geschichten-Test OK")
		quit(0)
	else:
		printerr("SCRIPT ERROR: Gamen-Geschichten-Test: " + "; ".join(errs))
		quit(1)
