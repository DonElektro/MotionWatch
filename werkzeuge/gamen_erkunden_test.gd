extends SceneTree
## Nr. sim-62 «Gamen», Paket 3: Frei erkunden und die Kapitel vom Grossvater - freies Bild und Pause.
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/gamen_erkunden_test.gd" -- --no-update --no-tour
## Prüft: unter «MoveEye testen» ist das Erkunden wie immer (Leiste oben, «☰ Menü», Esc beendet). Beim Gamen: die Mitte ist frei,
## der Kompass ganz oben, «II» oben rechts, kein leerer Kasten, nichts flackert, die Tasten bewegen die Figur und den Mover weiter;
## Esc öffnet die Pause (vorher gehen offene Fenster zu), darin steht die Figur, die vier Knöpfe der Leiste sind erreichbar,
## «Beenden» fragt nach dem Camp. In den Kapiteln: jeder Pausenpunkt von vorher ist noch da, B und Esc schliessen zuerst die Seite.
## Bilder statt Prüfung: GE_BILDER=<Ordner> GE_NUR=frei|kapitel mit xvfb-run und --rendering-driver opengl3 --fixed-fps 60.
## Ende: «Gamen-Erkunden-Test OK» oder «SCRIPT ERROR: Gamen-Erkunden-Test: …».

const PC := Vector2i(1600, 900)
const HANDY := Vector2i(390, 844)
const QUER := Vector2i(844, 390)

var main
var errs := []
var n_ok := 0
var cnt := {}


func ok(what: String, cond: bool) -> void:
	if cond:
		n_ok += 1
		print("  ok ", what)
	else:
		errs.append(what)
		print("  FEHLER ", what)


func _initialize() -> void:
	root.size = PC
	if OS.get_environment("GE_BILDER") != "":
		RenderingServer.render_loop_enabled = false       # nur die Bilder selbst zeichnen (braucht --fixed-fps 60)
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main
	_run.call_deferred()


func wait(s: float) -> void:
	await create_timer(s, true, false, true).timeout


func bis(f: Callable, s := 60.0) -> bool:
	var t0 := Time.get_ticks_msec()
	while Time.get_ticks_msec() - t0 < int(s * 1000.0):
		if f.call():
			return true
		await process_frame
	return false


func taste(k: Key, gedrueckt := true) -> void:
	var e := InputEventKey.new()
	e.keycode = k
	e.physical_keycode = k
	e.pressed = gedrueckt
	Input.parse_input_event(e)
	await process_frame


func tippen(k: Key) -> void:
	await taste(k)
	await taste(k, false)
	await wait(0.2)


func felder(n: Node, out: Array) -> void:
	"""alles Sichtbare, das etwas zeigt: [Rechteck, Name]"""
	for k in n.get_children():
		if (k is CanvasLayer or k is CanvasItem) and not k.visible:
			continue
		if k is Window:
			continue
		if k is Control:
			var r: Rect2 = k.get_global_rect()
			var s := Vector2(root.size)
			var voll: bool = r.size.x >= s.x * 0.9 and r.size.y >= s.y * 0.9
			var zeigt: bool = k is PanelContainer or k is BaseButton or k is Label or k is TextureRect or k is ProgressBar or k.get_script() != null
			if (k as Control).modulate.a < 0.05:
				continue
			if zeigt and not voll and r.size.x > 2 and r.size.y > 2 and not (k is Label and k.text == ""):
				out.append([r, "%s «%s»" % [k.name, str(k.get("text")).left(30) if k is Label or k is Button else ""]])
				continue
		felder(k, out)


func mitte_belegt() -> Array:
	"""was in den mittleren 50 × 50 % steht (der Stick für den Finger ragt am Handy ein wenig hinein, wie immer)"""
	var s := Vector2(root.size)
	var m := Rect2(s * 0.25, s * 0.5)
	var f := []
	felder(root, f)
	return f.filter(func(e): return m.intersects(e[0]) and not str(e[1]).begins_with("geh_stick")).map(func(e): return "%s %s" % [e[1], Rect2i(e[0])])


func _hook(n: Node) -> void:
	if n is CanvasItem and not n.has_meta("_flk"):
		var ci := n as CanvasItem
		ci.set_meta("_flk", ci.visible)
		ci.visibility_changed.connect(func():
			if is_instance_valid(ci) and ci.visible != bool(ci.get_meta("_flk")):
				ci.set_meta("_flk", ci.visible)
				cnt[ci] = int(cnt.get(ci, 0)) + 1)
	for k in n.get_children():
		_hook(k)


func flackert(s: float) -> Array:
	cnt = {}
	_hook(root)
	await wait(s)
	var out := []
	for n in cnt:
		if is_instance_valid(n) and int(cnt[n]) >= 3:
			out.append("%s×%d" % [n.get_path(), cnt[n]])
	return out


func finde(w: Node, name_: String) -> Node:
	return w.find_child(name_, true, false) if w != null else null


func gross(g: Vector2i) -> void:
	root.size = g
	await wait(0.8)


func _start() -> void:
	await wait(2.0)
	var mb = main.get("mini_box")
	if mb != null:                                        # (headless zählt das Fenster als minimiert)
		mb.auto = false
		if bool(mb.mini):
			mb.saved["size"] = PC
			mb.leave()
	root.size = PC
	main.eco_idle = false
	main.news_popup = false
	main.auto_visitors = false
	main.set_scene("camping")
	await wait(2.0)
	if main.news != null:
		main.news.visible = false


func _run() -> void:
	await _start()
	var o := OS.get_environment("GE_BILDER")
	if o != "":
		await _bilder(o)
		quit(0)
		return
	await _testen()
	await _frei()
	await _pause_frei()
	await _mover()
	await _handy()
	await _kapitel()
	main.gamen.waehlen("testen")
	main.explore.set_on(false)
	if errs.is_empty():
		print("Gamen-Erkunden-Test OK (%d Prüfungen)" % n_ok)
		quit(0)
	else:
		push_error("Gamen-Erkunden-Test: " + "; ".join(PackedStringArray(errs)))
		print("SCRIPT ERROR: Gamen-Erkunden-Test: ", "; ".join(PackedStringArray(errs)))
		quit(1)


# ---- «MoveEye testen»: wie immer -----------------------------------------------------------------------------------------------
func _testen() -> void:
	print("MoveEye testen")
	main.gamen.waehlen("testen")
	var ex = main.explore
	ex.frei_erkunden()
	await wait(1.5)
	var p = ex.person
	ok("testen: Leiste oben da, Kompass darunter", ex.visible and p.sachen._kompass.position.y >= ex.get_global_rect().end.y)
	ok("testen: «☰ Menü» oben rechts, «Camp», Auge, Hund-Leiste und Stick da", p.ruhe.knopf.visible and p.ruhe.knopf.text.begins_with("☰") and p.camp.knopf.visible
			and p.begleiter.auge.visible and p.hund._bar.visible and main.rover_pad.modulate.a > 0.9)
	p.ruhe.knopf.pressed.emit()
	await wait(0.4)
	ok("testen: «☰ Menü» zeigt die Fenster", bool(p.ruhe.menu_zeigen) and not p.pause.offen())
	p.ruhe.knopf.pressed.emit()
	await wait(0.4)
	await tippen(KEY_ESCAPE)
	ok("testen: Esc beendet das Erkunden", not ex.on and not p.pause.offen())


# ---- beim Gamen: das freie Bild --------------------------------------------------------------------------------------------------
func _frei() -> void:
	print("Gamen, Frei erkunden")
	main.gamen.waehlen("gamen")
	main.set("spiel_anzeigen", "auto")
	var ex = main.explore
	var p = ex.person
	main.ex_blinki = false
	main.ex_mw_sieht = false                              # (sonst wechselt das Auge, wann immer sich der Kopf von MoveEye dreht)
	ex.frei_erkunden()
	ok("das Auge zeigt sich beim Wechsel", await bis(func(): return p.begleiter.auge.visible, 10.0))   # (gleich schauen: die 3 s sind echte Zeit)
	await wait(1.0)
	ok("Kompass ganz oben (%s)" % p.sachen._kompass.position, p.sachen._kompass.visible and p.sachen._kompass.position.y <= 12.0)
	await wait(5.0)
	ok("die Leiste oben ist weg, auch ihr Kasten", not ex.is_visible_in_tree())
	var k: Button = p.ruhe.knopf
	ok("«II» oben rechts", k.visible and k.text == "II" and k.get_global_rect().end.x > 1580.0 and k.position.y < 20.0)
	ok("«Camp», Hund-Leiste und das Bild des Sticks sind am PC weg", not p.camp.knopf.visible and not p.hund._bar.visible and main.rover_pad.modulate.a < 0.05)
	await bis(func(): return not p.begleiter.auge.visible, 15.0)   # (hängt ein Bild über 2 s, zählen die 3 s neu)
	ok("das Auge ist nach 3 s weg, solange MoveEye einen nicht sieht", not p.begleiter.auge.visible)
	var b := mitte_belegt()
	ok("die Mitte ist frei %s" % [b], b.is_empty())
	var fl: Array = await flackert(3.0)
	ok("nichts flackert %s" % [fl], fl.is_empty())
	var a: Vector3 = p.figur.pos()
	await taste(KEY_W)
	await wait(1.2)
	await taste(KEY_W, false)
	ok("W geht, auch wenn der Stick nicht zu sehen ist (%.1f m)" % a.distance_to(p.figur.pos()), a.distance_to(p.figur.pos()) > 0.5)
	main.ex_blinki = true
	p.begleiter.sag("Hallo", 1.0)
	ok("Blinki kommt mit seinem Satz", await bis(func(): return p.begleiter.blinki.visible and p.begleiter._bl_box.visible, 10.0))
	await bis(func(): return not p.begleiter.blinki.visible, 30.0)   # (er sagt vielleicht noch etwas zu MoveEye)
	ok("und geht danach", not p.begleiter.blinki.visible)
	main.ex_blinki = false
	p.hund.leiste_umschalten()
	await wait(0.2)
	ok("T zeigt die Hund-Leiste", p.hund._bar.visible)
	p.hund.leiste_umschalten()
	await wait(0.2)
	ok("nochmals T: weg", not p.hund._bar.visible)
	main.ex_kraft_echt = true
	p.sachen.kraft = 90.0
	await wait(0.2)
	var voll: bool = p.sachen._bars.visible
	p.sachen.kraft = 20.0
	await wait(0.2)
	ok("die Balken erscheinen erst, wenn etwas knapp ist", not voll and p.sachen._bars.visible)
	p.sachen.kraft = 100.0
	main.ex_kraft_echt = false
	main.spiel_anzeigen = "aus"
	await wait(0.3)
	ok("Anzeigen «Aus»: Kompass und Uhr weg, «II» bleibt", not p.sachen._kompass.visible and not p.sachen._uhr.visible and k.visible)
	main.spiel_anzeigen = "immer"
	await wait(0.3)
	ok("Anzeigen «Immer»: Kompass, Uhr und Auge da, die Leiste bleibt weg", p.sachen._kompass.visible and p.sachen._uhr.visible and p.begleiter.auge.visible and not ex.visible)
	main.spiel_anzeigen = "auto"
	main.ex_mw_sieht = true


# ---- die Pause beim Erkunden -----------------------------------------------------------------------------------------------------
func _pause_frei() -> void:
	print("Pause beim Erkunden")
	var ex = main.explore
	var p = ex.person
	p.sachen.menu(true)
	await wait(0.3)
	await tippen(KEY_ESCAPE)
	ok("Esc schliesst zuerst den Rucksack", not p.sachen.menu_offen() and not p.pause.offen() and ex.on)
	await tippen(KEY_ESCAPE)
	ok("Esc öffnet die Pause, das Erkunden läuft weiter", p.pause.offen() and ex.on)
	var a: Vector3 = p.figur.pos()
	await taste(KEY_W)
	await wait(1.0)
	await taste(KEY_W, false)
	ok("in der Pause steht die Figur", a.distance_to(p.figur.pos()) < 0.1)
	var f: Control = p.pause.fenster
	for n in ["weiter", "karte", "optionen", "beenden", "steuerung", "y_umkehren", "pflanzen_spiel", "belegung", "ex_blinki", "ex_kraft_echt", "fenster_zeigen",
			"camp", "rucksack", "figur", "wechsel", "hund"]:
		ok("Pause: «%s» ist da" % n, finde(f, n) != null)
	f.zeige("optionen")
	await tippen(KEY_ESCAPE)
	ok("Esc auf einer Seite: nur eine Seite zurück", p.pause.offen() and f.seite == "haupt")
	await tippen(KEY_ESCAPE)
	ok("Esc: weiter", not p.pause.offen() and ex.on)
	ok("Start am Controller öffnet die Pause", main.padmap.erkunden_pause() and p.pause.offen())
	ex.pause_umschalten()
	await wait(0.2)
	ok("nochmals Start: weiter", not p.pause.offen() and ex.on)
	p.ruhe.knopf.pressed.emit()
	await wait(0.2)
	ok("«II» öffnet die Pause", p.pause.offen() and not p.ruhe.knopf.visible)
	(finde(p.pause.fenster, "weiter") as Button).pressed.emit()
	await wait(0.2)
	ok("Weiter", not p.pause.offen())
	for e in [["Camp", func(): return p.camp.menu_offen(), func(): p.camp.menu(false)],
			["Rucksack", func(): return p.sachen.menu_offen(), func(): p.sachen.menu(false)],
			["Figur gestalten", func(): return p.gestalten.offen, func(): p.gestalten.zeigen(false)]]:
		await _extra(str(e[0]))
		ok("Pause › %s" % e[0], e[1].call() and not p.pause.offen())
		e[2].call()
	await _extra("Hund steuern")
	ok("Pause › Hund steuern", bool(p.hund.steuert) or bool(p.hund.ruf_wechsel))
	await bis(func(): return p.hund_steuert(), 15.0)
	await wait(0.4)
	ok("als Hund ist seine Leiste da", p.hund._bar.visible)
	await _extra("Person steuern")
	ok("Pause › Person steuern", not bool(p.hund.steuert))
	main.gamen.fenster_zeigen(true)
	await wait(0.5)
	ok("«Fenster zeigen»: alles kurz zurück, «II» bleibt", bool(p.ruhe.menu_zeigen) and ex.visible and p.ruhe.knopf.text == "II")
	main.gamen.fenster_zeigen(false)
	await wait(0.5)
	ok("und wieder weg", not bool(p.ruhe.menu_zeigen) and not ex.visible)
	p.camp.stehen.append({"id": "tarp", "x": 0.0, "z": 0.0, "yaw": 0.0})
	p.pause.zeigen(true)
	await wait(0.2)
	(finde(p.pause.fenster, "beenden") as Button).pressed.emit()
	await wait(0.2)
	ok("Beenden fragt zuerst nach dem Camp", p.camp.dialog == "ende" and ex.on and not p.pause.offen())
	p.camp._dlg_zu()
	p.camp.stehen.pop_back()
	p.pause.zeigen(true)
	await wait(0.2)
	(finde(p.pause.fenster, "beenden") as Button).pressed.emit()
	await wait(0.3)
	ok("Beenden: Erkunden aus", not ex.on and not p.pause.offen())
	ok("danach «Spielen», kein Startbild", main.spielbereich.is_open() and not main.gamen.startbild_offen())


func _extra(text: String) -> void:
	var p = main.explore.person
	p.pause.zeigen(true)
	await wait(0.2)
	for e in p.pause.fenster.angaben["extras"]:
		if str(e[0]) == text:
			var b: Button = knopf(p.pause.fenster, text)
			ok("«%s» steht in der Pause" % text, b != null)
			if b != null:
				b.pressed.emit()
			await wait(0.3)
			return
	ok("«%s» ist in den Angaben der Pause" % text, false)


func knopf(n: Node, text: String) -> Button:
	if n is Button and (n as Button).text.strip_edges() == text:
		return n
	for k in n.get_children():
		var b := knopf(k, text)
		if b != null:
			return b
	return null


func _mover() -> void:
	print("Gamen, im Mover")
	var ex = main.explore
	var p = ex.person
	ex.frei_erkunden()
	await wait(0.5)
	await _extra("Mover fahren")
	await wait(0.5)
	ok("im Mover: Start am Controller öffnet und schliesst die Pause", main.padmap.erkunden_pause() and p.pause.offen() and main.padmap.erkunden_pause() and not p.pause.offen())
	ok("im Mover: Leiste weg, «II» da", ex.on and not ex.person_on() and not ex.visible and p.ruhe.knopf.visible)
	var a: Vector3 = main.rig.position
	await taste(KEY_W)
	await bis(func(): return a.distance_to(main.rig.position) > 0.3, 20.0)   # (der Mover rechnet mit der echten Uhr)
	await taste(KEY_W, false)
	ok("W fährt den Mover", a.distance_to(main.rig.position) > 0.3)
	await wait(0.5)
	await tippen(KEY_ESCAPE)
	a = main.rig.position
	await taste(KEY_W)
	var t0 := Time.get_ticks_msec()
	await bis(func(): return Time.get_ticks_msec() - t0 > 1500, 3.0)
	await taste(KEY_W, false)
	ok("Pause: der Mover steht", p.pause.offen() and a.distance_to(main.rig.position) < 0.05)
	ok("Pause im Mover: Tempo ist da", finde(p.pause.fenster, "tempo") != null)
	await _extra_offen("Person")
	ok("Pause › Person", ex.person_on())


func _extra_offen(text: String) -> void:
	main.explore.person.pause.zeigen(false)
	await _extra(text)


func _handy() -> void:
	print("Gamen, Handy")
	var ex = main.explore
	var p = ex.person
	p.touch.forced = 1
	for g in [HANDY, QUER]:
		await gross(g)
		main.spiel_anzeigen = "immer"                        # alles auf einmal: der engste Fall
		await wait(0.6)
		main.spiel_anzeigen = "auto"
		await wait(5.0)
		var b := mitte_belegt()
		ok("%s: die Mitte ist frei %s" % [g, b], b.is_empty())
		var L := {"II": p.ruhe.knopf, "Camp": p.camp.knopf, "Kompass": p.sachen._kompass, "Uhr": p.sachen._uhr, "Auge": p.begleiter.auge}
		main.spiel_anzeigen = "immer"
		p.hund.zeig_bis = -100.0
		await wait(0.4)
		var ueber := []
		var namen := L.keys()
		for i in namen.size():
			for j in range(i + 1, namen.size()):
				var x: Control = L[namen[i]]
				var y: Control = L[namen[j]]
				if x.is_visible_in_tree() and y.is_visible_in_tree() and x.get_global_rect().grow(-1).intersects(y.get_global_rect().grow(-1)):
					ueber.append("%s/%s" % [namen[i], namen[j]])
		ok("%s: nichts liegt übereinander %s" % [g, ueber], ueber.is_empty())
		main.spiel_anzeigen = "auto"
		p.pause.zeigen(true)
		await wait(0.5)
		var r: Rect2 = p.pause.fenster.get_global_rect()
		ok("%s: die Pause passt ins Bild %s" % [g, Rect2i(r)], Rect2(Vector2.ZERO, Vector2(g)).grow(1).encloses(r) and r.size.x > 100.0)
		p.pause.zeigen(false)
	p.touch.forced = -1
	await gross(PC)


# ---- Karte des Grossvaters -------------------------------------------------------------------------------------------------------
func _kapitel_los(finger := false) -> bool:
	main.control({"action": "kit", "do": "start", "kapitel": 1, "rolle": "tochter", "name": "Nina", "touch": finger, "kette": false, "speichern": false})
	await bis(func(): return main.kit != null and main.kit.running and main.kit.phase in ["spiel", "film"])
	for i in 60:
		if main.kit.phase == "film":
			main.control({"action": "kit", "do": "skip"})
		await wait(0.2)
		if main.kit.phase == "spiel" and i > 8:
			return true
	return false


func _kapitel() -> void:
	print("Gamen, Kapitel 1")
	main.explore.set_on(false)
	ok("Kapitel 1 läuft", await _kapitel_los())
	var k = main.kit
	var h = k.hud
	main.spiel_anzeigen = "aus"
	await wait(0.3)
	ok("Anzeigen «Aus»: Ziel und Kompass weg, Pause da", not h._ziel_box.visible and not h._kompass.visible and h._pause_btn.visible)
	main.spiel_anzeigen = "immer"
	await wait(0.3)
	ok("Anzeigen «Immer»: Ziel links oben, Kompass Mitte, Pause rechts", h._ziel_box.visible and h._kompass.visible and h._ziel_box.get_global_rect().end.x < h._kompass.position.x
			and h._kompass.get_global_rect().end.x < h._pause_btn.position.x)
	main.spiel_anzeigen = "aus"
	main.gamen.waehlen("testen")
	await wait(0.3)
	ok("«MoveEye testen»: Ziel und Kompass wie immer da", h._ziel_box.visible and h._kompass.visible)
	main.gamen.waehlen("gamen")
	main.spiel_anzeigen = "auto"
	await tippen(KEY_ESCAPE)
	ok("Esc: Pause", k.phase == "pause" and h._menu.visible)
	for n in ["weiter", "karte", "spielstand", "optionen", "beenden", "checkpoint", "fundbuch_auf", "steuerung", "y_umkehren", "pflanzen_spiel", "kindermodus"]:
		ok("Pause im Kapitel: «%s» ist da" % n, finde(h._menu, n) != null)
	ok("ohne Angebot kein «Zum nächsten Abschnitt springen»", h._abschnitt_btn == null)
	ok("die Steuerung steht unter Optionen", str(finde(h._menu, "steuerung_text").text) == h._hilfe_text())
	h._menu.zeige("steuerung")
	await tippen(KEY_ESCAPE)
	ok("Esc auf einer Seite: eine Seite zurück, die Pause bleibt", k.phase == "pause" and h._menu.seite == "optionen")
	ok("B: zuerst die Seite", h.zurueck() and h._menu.seite == "haupt" and not h.zurueck())
	var ki: bool = k.kinder
	(finde(h._menu, "kindermodus") as CheckButton).button_pressed = not ki
	ok("Kindermodus schaltet", bool(k.kinder) != ki)
	(finde(h._menu, "kindermodus") as CheckButton).button_pressed = ki
	(finde(h._menu, "fundbuch_auf") as Button).pressed.emit()
	await wait(0.3)
	ok("Fundbuch im selben Feld, B schliesst es", h._fundbuch != null and not h._menu_inhalt.visible and h.zurueck() and h._fundbuch == null and h._menu_inhalt.visible)
	(finde(h._menu, "weiter") as Button).pressed.emit()
	await wait(0.2)
	ok("Weiter", k.phase == "spiel" and not h._menu.visible)
	k.abschnitt_angebot = true
	k.pause(true)
	await wait(0.2)
	ok("steckt man fest: «Zum nächsten Abschnitt springen» zuoberst", h._abschnitt_btn != null and h._abschnitt_btn.is_visible_in_tree() and h._abschnitt_btn.get_index() == 0)
	for g in [HANDY, QUER, PC]:
		await gross(g)
		var r: Rect2 = h._menu.get_global_rect()
		ok("%s: die Pause passt ins Bild %s" % [g, Rect2i(r)], Rect2(Vector2.ZERO, Vector2(g)).encloses(r))
	k.pause(false)
	k.stop()
	await wait(1.0)


# ---- Bilder ------------------------------------------------------------------------------------------------------------------------
func _foto(datei: String) -> void:
	await wait(0.5)
	RenderingServer.render_loop_enabled = true
	for i in range(5):
		await process_frame
	root.get_texture().get_image().save_png(datei)
	RenderingServer.render_loop_enabled = false
	print("  Bild ", datei.get_file())


func _bilder(o: String) -> void:
	main.gamen.waehlen("gamen")
	if OS.get_environment("GE_NUR") == "kapitel":
		await _bilder_kapitel(o)
		return
	main.set_scene("bergtal")
	await wait(1.0)
	main.explore.frei_erkunden()
	var p = main.explore.person
	for g in [["pc", PC], ["handy", HANDY]]:
		await gross(g[1])
		p.touch.forced = 1 if g[0] == "handy" else -1
		main.spiel_anzeigen = "auto"
		await wait(2.0)
		await _foto("%s/frei_%s.png" % [o, g[0]])
		p.pause.zeigen(true)
		await _foto("%s/frei_%s_pause.png" % [o, g[0]])
		p.pause.zeigen(false)


func _bilder_kapitel(o: String) -> void:
	for g in [["pc", PC], ["handy", HANDY]]:
		await gross(g[1])                                    # (am Handy beginnt das Kapitel schon in dieser Grösse)
		await _kapitel_los(g[0] == "handy")
		await wait(1.0)
		await _foto("%s/kapitel1_%s.png" % [o, g[0]])
		main.kit.pause(true)
		await wait(0.5)
		await _foto("%s/kapitel1_%s_pause.png" % [o, g[0]])
		main.kit.pause(false)
		main.kit.stop()
		await wait(1.0)
