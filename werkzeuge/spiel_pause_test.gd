extends SceneTree
## CI: --fixed-fps 60
## Test «Pause, Optionen, Anzeigen» (Nr. sim-62; spiel_pause.gd, spiel_optionen.gd, spiel_karte.gd, spiel_anzeigen.gd), echter Simulator ohne Bild:
##   cd simulator3d && HOME=<test-home> <godot> --headless --fixed-fps 60 --path . -s "$PWD/../werkzeuge/spiel_pause_test.gd" -- --no-update --no-tour
##   · fünf Spiele, dieselbe Reihenfolge; jeder Pausenpunkt von früher ist da und wirkt (Liste PUNKTE: Tabelle B2 des Bauplans)
##   · Controller, SpaceMouse (gedachter Controller), Tastatur und Finger; B / Esc gehen eine Seite zurück
##   · die Optionen setzen die bestehenden ids; der Wechsel zu «MoveEye testen»; Spielstand; Karte mit Ort und Ziel, ohne Geheimnisse
##   · Regel «Automatisch», «Immer», «Aus»; nichts läuft über (PC, Handy hoch und quer, drei Stile)
## Ob die Spiele diese Pause auch wirklich benutzen, prüfen gamen_erkunden_test.gd und gamen_geschichten_test.gd.
## Bilder von Hand: PAUSE_BILDER=<Ordner> mit xvfb-run und --rendering-driver opengl3.
## Ende: «Spiel-Pause-Test OK» oder «SCRIPT ERROR: Spiel-Pause-Test: …» (Exit-Code 0 / 1).

const GROESSEN := [Vector2i(1600, 900), Vector2i(390, 844), Vector2i(844, 390)]
const NEU := ["res://scripts/spiel_optionen.gd", "res://scripts/spiel_karte.gd"]
# Spiel -> [Extras: Text, Symbol, blau], Spielstand?
const SPIELE := {
	"kit": [[["Zum letzten Checkpoint", "flag", false], ["⏭ Zum nächsten Abschnitt springen", "flag", true], ["Fundbuch", "book", false]], true],
	"maggie": [[["Zur Auswahl", "map", false], ["Zum nächsten Ziel springen", "flag", true]], true],
	"horror": [[["Zum Morgen springen", "dawn", false], ["Aufnahmen", "camera", false], ["Zurück zum Lager", "back", false], ["Hinweis", "bulb", false], ["Direkt zur Hütte", "flag", false]], true],
	"erkunden": [[["Camp", "tent", false], ["Rucksack", "box", false], ["Figur gestalten", "person", false], ["Mover fahren", "car", false]], false],
	"runde": [[], false]}
const FEST := ["karte", "spielstand", "optionen"]

var main
var P
var A
var K
var errs := []
var ebene: CanvasLayer
var p: Control = null
var gerufen := []
var bt := []


func ok(was: String, gut: bool, info = null) -> void:
	print(("  ok   " if gut else "  FEHLER ") + was + ("" if gut or info == null else "  (%s)" % str(info)))
	if not gut:
		errs.append(was)


func _initialize() -> void:
	bt.resize(18)
	bt.fill(0.0)
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main
	_run.call_deferred()


func bilder(n := 3) -> void:
	for i in n:
		await process_frame


func b(name_: String) -> Control:
	return p.find_child(name_, true, false)


func auf(spiel: String, dazu := {}) -> void:
	"""die Pause dieses Spiels, wie das Spiel sie baut"""
	zu()
	gerufen = []
	var ex: Array = SPIELE[spiel][0].map(func(x): return [x[0], x[1], func(): gerufen.append(x[0]), x[2]])
	var kind := CheckButton.new()
	kind.name = "kindermodus"
	kind.text = "Kindermodus"
	kind.custom_minimum_size = Vector2(0, 44)
	var a := {"spiel": spiel, "zeile": "2 von 4 Jahreszeiten geschafft. Gespeichert wird an jedem Rastplatz.", "weiter": func(): gerufen.append("weiter"); p.visible = false,
			"ende": func(): gerufen.append("ende"), "text": func(): return "W A S D gehen · Shift rennen · Leertaste springen / greifen · E Aktion · Esc Pause",
			"extras": ex, "spielstand": SPIELE[spiel][1], "optionen": {"spiel": [kind]}}
	a.merge(dazu, true)
	p = P.bauen(main, a)
	ebene.add_child(p)
	await bilder(8)


func zu() -> void:
	if p != null and is_instance_valid(p):
		p.queue_free()
	p = null


func _taste(i: int) -> void:
	"""ein Knopf am Controller (Browser-Zählung, wie pflanzen_schalter_test.gd)"""
	for an in [1.0, 0.0]:
		bt[i] = an
		for k in 4:
			main.explore.rp_ax = [0.0, 0.0, 0.0, 0.0]
			main.explore.rp_bt = bt.duplicate()
			main.explore.rp_t = main.now()
			main.explore.rp_name = "DualSense Wireless Controller"
			await process_frame


func _key(k: int) -> void:
	for an in [true, false]:
		var e := InputEventKey.new()
		e.keycode = k
		e.physical_keycode = k
		e.pressed = an
		Input.parse_input_event(e)
		await bilder(2)


func _tippen(c: Control) -> void:
	var o: Vector2 = root.get_final_transform() * c.get_global_transform_with_canvas() * (c.size * 0.5)
	for an in [true, false]:
		var e := InputEventScreenTouch.new()
		e.position = o
		e.pressed = an
		Input.parse_input_event(e)
		await bilder(2)


func fokus() -> String:
	var f := root.gui_get_focus_owner()
	return str(f.name) if f != null else ""


func _run() -> void:
	await create_timer(1.0, true, false, true).timeout
	main.eco_idle = false
	main.news_popup = false                                # (sonst geht nach 3 s «Neu in dieser Version» auf)
	if main.news != null and main.news.visible:
		main.news.close(false)
	root.size = GROESSEN[0]
	if main.mini_box != null:
		main.mini_box.set_process(false)
		if main.mini_box.mini:
			main.mini_box.leave()
	for f in NEU:
		ok("gibt es: " + f.get_file(), ResourceLoader.exists(f))
	if errs.is_empty():
		P = load("res://scripts/spiel_pause.gd")
		A = load("res://scripts/spiel_anzeigen.gd")
		K = load("res://scripts/spiel_karte.gd")
		ebene = CanvasLayer.new()
		ebene.layer = 116
		root.add_child(ebene)
		if OS.get_environment("PAUSE_SPRACHE") != "":           # von Hand: andere Sprache, auch mit Übersetzungen, die noch nicht in texte.json stehen
			var T = load("res://scripts/i18n.gd")
			T.set_lang(OS.get_environment("PAUSE_SPRACHE"))
			T._load()
			if FileAccess.file_exists(OS.get_environment("PAUSE_TEXTE")):
				T._tx.merge(JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("PAUSE_TEXTE"))))
			T._changed()
			print("  Sprache: ", T.t("Optionen"), " · ", T.t("Zu mir"))
		if OS.get_environment("PAUSE_BILDER") != "":
			await _bilder(OS.get_environment("PAUSE_BILDER"))
		else:
			var nur := OS.get_environment("PAUSE_NUR")            # von Hand: nur diese Teile
			for t in ["_regel", "_reihenfolge", "_controller", "_spacemouse", "_tastatur", "_finger", "_optionen", "_wechsel", "_platz", "_karte", "_stand"]:
				if nur == "" or t in nur.split(","):
					await call(t)
	zu()
	if errs.is_empty():
		print("Spiel-Pause-Test OK")
		quit(0)
		return
	for e in errs:
		printerr("SCRIPT ERROR: Spiel-Pause-Test: " + str(e))
	quit(1)


# ---- überall dasselbe ----------------------------------------------------------------------------------------------------------------
func _reihe() -> Array:
	"""die sichtbaren Punkte der offenen Seite von oben nach unten"""
	return p.seiten[p.seite].find_children("*", "Button", true, false).filter(func(x): return x.is_visible_in_tree()).map(func(x): return str(x.name))


func _reihenfolge() -> void:
	for s in SPIELE:
		await auf(s)
		var r := _reihe()
		ok("%s: Weiter zuerst, Beenden zuletzt" % s, r[0] == "weiter" and r[-1] == "beenden", r)
		ok("%s: davor Karte, Spielstand, Optionen" % s, r.slice(-4, -1) == FEST, r)
		ok("%s: Beenden steht nur einmal" % s, p.find_children("*", "Button", true, false).filter(func(x): return "Beenden" in x.text).size() == 1)
		ok("%s: Zeile unter dem Titel" % s, b("zeile").is_visible_in_tree() and "Jahreszeiten" in b("zeile").text)
		var extras: Array = SPIELE[s][0]
		if extras.any(func(x): return x[2]):
			ok("%s: das Angebot steht zuoberst und ist blau" % s, (b(r[1]) as Button).text == extras.filter(func(x): return x[2])[0][0] and b(r[1]).has_meta("k_blau"), r)
		ok("%s: höchstens vier Extras, sonst «Mehr …»" % s, r.size() == 5 + mini(extras.size(), 5) and ("mehr" in r) == (extras.size() > 4), r)
		for x in extras:
			var k: Array = p.find_children("*", "Button", true, false).filter(func(y): return y.text == x[0])
			if k.size() == 1 and not k[0].is_visible_in_tree():
				p.zeige("mehr")
			ok("%s: «%s» ist erreichbar" % [s, x[0]], k.size() == 1 and k[0].is_visible_in_tree())
			if k.size() == 1:
				k[0].pressed.emit()
			ok("%s: «%s» wirkt" % [s, x[0]], x[0] in gerufen, gerufen)
			p.zeige("haupt")
		for n in ["steuerung", "steuerung_text", "y_umkehren", "pflanzen_spiel", "kindermodus"]:
			ok("%s: «%s» ist da" % [s, n], b(n) != null)
		ok("%s: Spielstand %s" % [s, "geht" if SPIELE[s][1] else "grau mit Grund"], b("spielstand").disabled != SPIELE[s][1] and ("\n" in b("spielstand").text) != SPIELE[s][1], b("spielstand").text)
	await auf("kit")
	ok("das Fundbuch behält seinen Knotennamen", b("fundbuch_auf") != null)
	var viel := [["Eins", "flag", func(): pass, false]]
	await auf("kit", {"extras": func(): return viel})
	viel.push_front(["Zwei", "flag", func(): pass, true])
	p.auffrischen()
	ok("Extras als Callable: beim Auffrischen neu gelesen", _reihe().size() == 7, _reihe())
	p.zeige("ton")
	p.visible = false
	p.visible = true
	ok("wieder gezeigt: das Hauptmenü", p.seite == "haupt")


# ---- Eingaben ------------------------------------------------------------------------------------------------------------------------
func _controller() -> void:
	await auf("kit")
	await _taste(13)
	ok("Controller: ✚ wählt zuerst «Weiter»", fokus() == "weiter", fokus())
	var n := 0
	while fokus() != "optionen" and n < 12:
		await _taste(13)
		n += 1
	ok("Controller: ✚ ↓ bis «Optionen»", fokus() == "optionen", fokus())
	await _taste(0)
	ok("Controller: A öffnet die Optionen, das erste ist gewählt", p.seite == "optionen" and fokus() == "opt_spiel", [p.seite, fokus()])
	await _taste(13)
	await _taste(0)
	ok("Controller: Steuerung", p.seite == "steuerung" and b("steuerung_text").is_visible_in_tree() and "W A S D" in b("steuerung_text").text, p.seite)
	ok("Controller: «Y umkehren» gewählt", fokus() == "y_umkehren", fokus())
	var war: bool = main.pad_inv_y
	await _taste(0)
	ok("Controller: A schaltet um", main.pad_inv_y != war)
	await _taste(0)
	while fokus() != "pad_sens" and n < 40:
		await _taste(13)
		n += 1
	var sens: float = main.pad_sens
	await _taste(15)
	ok("Controller: ✚ → bewegt den Regler", main.pad_sens > sens, [sens, main.pad_sens, fokus()])
	await _taste(14)
	await _taste(1)
	ok("Controller: B geht eine Seite zurück, zum Knopf von vorher", p.seite == "optionen" and fokus() == "steuerung", [p.seite, fokus()])
	await _taste(1)
	ok("Controller: B nochmals = Hauptmenü", p.seite == "haupt" and gerufen.is_empty(), [p.seite, gerufen])
	await _taste(1)
	ok("Controller: B im Hauptmenü = weiter", gerufen == ["weiter"], gerufen)
	await auf("kit")
	await _taste(9)
	ok("Controller: Start = weiter", gerufen == ["weiter"], gerufen)
	main.explore.rp_t = -100.0
	main.padmap.last_use = -100.0
	await bilder(5)


func _spacemouse() -> void:
	var sp = main.spacemouse.spiel
	main.spacemouse.set_process(false)
	await auf("maggie")
	ok("SpaceMouse: erkennt die Pause", sp._pause_da())
	sp._da(true)
	for k in [JOY_BUTTON_DPAD_DOWN, JOY_BUTTON_DPAD_DOWN]:
		sp._knopf(k, true)
		await bilder(4)
		sp._knopf(k, false)
		await bilder(4)
	ok("SpaceMouse: wählt in der Pause", p.is_ancestor_of(root.gui_get_focus_owner()) if root.gui_get_focus_owner() != null else false, fokus())
	p.zeige("optionen")
	await bilder(3)
	ok("SpaceMouse: Tasten 1 bis 4 = die ersten vier Punkte, ohne ‹ und ×", sp.antworten().map(func(x): return str(x.name)) == ["opt_spiel", "steuerung", "opt_bild", "opt_ton"], sp.antworten())
	sp._knopf(JOY_BUTTON_B, true)
	await bilder(4)
	sp._knopf(JOY_BUTTON_B, false)
	await bilder(4)
	ok("SpaceMouse: ESC (B) geht eine Seite zurück", p.seite == "haupt", p.seite)
	sp._da(false)
	main.spacemouse.set_process(true)
	main.padmap.last_use = -100.0
	await bilder(3)


func _tastatur() -> void:
	await auf("horror")
	await _key(KEY_DOWN)
	ok("Tastatur: Pfeil wählt «Weiter»", fokus() == "weiter", fokus())
	for i in 12:
		if fokus() == "optionen":
			break
		await _key(KEY_DOWN)
	await _key(KEY_ENTER)
	ok("Tastatur: Enter öffnet die Optionen", p.seite == "optionen", [p.seite, fokus()])
	await _key(KEY_ESCAPE)
	ok("Tastatur: Esc geht eine Seite zurück", p.seite == "haupt" and gerufen.is_empty(), p.seite)


func _finger() -> void:
	for g in GROESSEN:
		root.size = g
		await auf("horror")
		await _tippen(b("optionen"))
		ok("Finger %s: Optionen" % g, p.seite == "optionen", p.seite)
		await bilder(6)
		await _tippen(b("opt_anzeigen"))
		await bilder(6)
		await _tippen(b("spiel_anzeigen_immer"))
		ok("Finger %s: Anzeigen «Immer»" % g, main.spiel_anzeigen == "immer", main.spiel_anzeigen)
		await _tippen(b("zurueck"))
		ok("Finger %s: ‹ geht zurück" % g, p.seite == "optionen", p.seite)
		await bilder(6)
		await _tippen(b("schliessen"))
		ok("Finger %s: × spielt weiter" % g, gerufen == ["weiter"], gerufen)
	root.size = GROESSEN[0]
	main.spiel_anzeigen = "auto"


# ---- Optionen ------------------------------------------------------------------------------------------------------------------------
func _optionen() -> void:
	await auf("erkunden")
	var ids: Array = main.controls.map(func(c): return c.id)
	for id in ["pad_swap", "pad_rumble", "pad_sens", "cam_wippen", "grafik_mode", "reduce_motion", "st_musik", "st_vol_musik", "st_vol_eff", "st_vol_umg", "st_vol_ui", "stimme_modus", "ex_ptempo"]:
		ok("Optionen: «%s» ist eine bestehende Einstellung" % id, id in ids and b(id) != null)
	for id in ["pad_swap", "pad_rumble", "cam_wippen", "ex_kraft_echt", "ex_blinki"]:
		var war := bool(main.get(id))
		b(id).button_pressed = not war
		ok("Optionen: «%s» schaltet" % id, bool(main.get(id)) != war)
		b(id).button_pressed = war
	b("st_vol_eff").value = 35.0
	ok("Optionen: Lautstärke der Effekte", is_equal_approx(float(main.klang.vol["Effekte"]), 35.0))
	b("reduce_motion_an").pressed.emit()
	ok("Optionen: Bewegung reduzieren", main.reduce_motion == "an")
	main.control({"action": "set", "id": "reduce_motion", "value": "auto"})
	p.auffrischen()
	ok("Optionen: zeigen, was gilt", b("reduce_motion_auto").button_pressed and not b("reduce_motion_an").button_pressed)
	b("ex_ptempo_5").pressed.emit()
	ok("Optionen: Tempo beim Erkunden", is_equal_approx(main.ex_ptempo, 5.0), main.ex_ptempo)
	ok("Optionen: Hoch und Ultra (Neustart) nicht mitten im Spiel", b("grafik_mode_hoch") == null and b("grafik_mode_ultra") == null)
	b("spiel_anzeigen_aus").pressed.emit()
	ok("Optionen: Anzeigen «Aus»", main.spiel_anzeigen == "aus" and main._settings_dirty)
	main.spiel_anzeigen = "auto"


func _wechsel() -> void:
	await auf("kit")
	ok("Wechsel: unter «testen» steht «Zu Gamen»", "Gamen" in b("modus_wechseln").text, b("modus_wechseln").text)
	b("modus_wechseln").pressed.emit()
	ok("Wechsel zu «Gamen»: das Spiel geht weiter", main.start_wahl == "gamen" and gerufen.is_empty(), [main.start_wahl, gerufen])
	ok("Wechsel: jetzt steht «MoveEye testen» da", "MoveEye testen" in b("modus_wechseln").text, b("modus_wechseln").text)
	b("modus_wechseln").pressed.emit()
	ok("Wechsel zu «MoveEye testen»: das Spiel endet", main.start_wahl == "testen" and gerufen == ["ende"], [main.start_wahl, gerufen])


# ---- die Regel ------------------------------------------------------------------------------------------------------------------------
func _regel() -> void:
	ok("Anzeigen: unter «testen» wie bisher", ["ziel", "tasten", "aufgaben", "blinki"].all(func(w): return A.an(main, w)))
	main.start_wahl = "gamen"
	A.zeit_test = 1000.0
	A._pause = -100.0
	var f := func(t: float, was: String, lg := {}) -> bool:
		while A.zeit_test < t - 0.001:                      # (in jedem Bild gefragt)
			A.zeit_test = minf(A.zeit_test + 0.5, t)
			A.an(main, was, lg)
		return A.an(main, was, lg)
	ok("Automatisch: Ziel am Anfang", f.call(1000.0, "ziel", {"wert": "A"}) and f.call(1007.5, "ziel", {"wert": "A"}))
	ok("… nach 8 s weg", not f.call(1008.5, "ziel", {"wert": "A"}))
	ok("… neues Ziel: wieder da, dann weg", f.call(1010.0, "ziel", {"wert": "B"}) and not f.call(1019.0, "ziel", {"wert": "B"}))
	ok("… 2 s stehen: noch nichts", not f.call(1021.0, "ziel", {"wert": "B", "steht": true}))
	ok("… 3 s stehen: da", f.call(1023.0, "ziel", {"wert": "B", "steht": true}))
	ok("… geht weiter: weg", not f.call(1023.5, "ziel", {"wert": "B"}))
	ok("… wichtig: immer", f.call(1024.0, "ziel", {"wert": "B", "wichtig": true}))
	A.nach_pause()
	ok("… nach der Pause kurz da", f.call(1026.0, "ziel", {"wert": "B"}) and not f.call(1033.0, "ziel", {"wert": "B"}))
	ok("Uhr: die Minute allein zeigt sie nicht", f.call(1040.0, "uhr", {"wert": "14:00"}) and not f.call(1049.0, "uhr", {"wert": "14:01"}))
	A.zeit_test = 1060.0
	ok("Auge: 3 s nach dem Wechsel", f.call(1060.0, "auge", {"wert": "weg"}) and not f.call(1063.5, "auge", {"wert": "weg"}) and f.call(1064.0, "auge", {"wert": "da"}))
	ok("Blinki nur mit Satz", not A.an(main, "blinki") and A.an(main, "blinki", {"wert": "Schau!"}))
	ok("Aufgabenliste und Tasten nur bei «Immer»", not A.an(main, "aufgaben", {"wert": "x"}) and not A.an(main, "tasten"))
	main.spiel_anzeigen = "immer"
	ok("Immer: alles", ["ziel", "aufgaben", "tasten", "blinki", "bilder"].all(func(w): return A.an(main, w)))
	main.spiel_anzeigen = "aus"
	ok("Aus: nichts, ausser Wichtiges", not A.an(main, "ziel", {"wert": "neu"}) and A.an(main, "bilder", {"wichtig": true}))
	main.spiel_anzeigen = "auto"
	main.start_wahl = "testen"
	A.zeit_test = -1.0


# ---- Platz ----------------------------------------------------------------------------------------------------------------------------
func _platz() -> void:
	for st in ["apple", "kacheln", "classic"]:
		main.set_stil(st)
		for g in GROESSEN:
			root.size = g
			for s in ["horror", "erkunden"]:
				await auf(s)
				for n in p.seiten.keys():
					if p.seiten[n].get_child_count() == 0:
						continue                              # («Mehr …» gibt es hier nicht)
					p.zeige(n)
					await bilder(10)
					var r := p.get_global_rect()
					var aus := []
					for c in p.find_children("*", "Control", true, false):
						if c.is_visible_in_tree() and c.size.x > 0.0 and (c.global_position.x < r.position.x - 1.0 or c.get_global_rect().end.x > r.end.x + 1.0):
							aus.append([c.name, c.get_global_rect()])
					ok("%s %s %s «%s»: ganz im Bild, nichts läuft über" % [st, g, s, n], Rect2(Vector2.ZERO, g).encloses(r) and aus.is_empty() and r.size.y > 80.0, [r, aus.slice(0, 3)])
	main.set_stil("apple")
	root.size = GROESSEN[2]
	await auf("kit")
	ok("Handy quer: zwei Spalten, alles ohne Rollen", p._gitter.columns == 2 and p._stapel.size.y <= p._sc.size.y + 1.0, [p._gitter.columns, p._stapel.size, p._sc.size])
	root.size = GROESSEN[0]


# ---- Karte und Spielstand -------------------------------------------------------------------------------------------------------------
func _karte() -> void:
	await auf("kit")
	ok("Karte: ohne Spiel grau mit Grund", b("karte").disabled and "\n" in b("karte").text, b("karte").text)
	await auf("kit", {"karte": func(): return "In der Höhle hilft keine Karte."})
	ok("Karte: der Grund des Spiels steht da", "Höhle" in b("karte").text and b("karte").disabled)
	await auf("kit", {"karte": null})
	ok("Karte: null = grau", b("karte").disabled)
	main.set_scene("bergtal")
	await bilder(30)
	main.explore.frei_erkunden()
	for i in 900:
		if main.explore.person_on() and main.explore.person.figur != null:
			break
		await process_frame
	await bilder(30)
	await auf("erkunden")
	var l: Dictionary = p.lage()
	ok("Karte beim Erkunden: eigener Ort", l.get("ort") is Vector3 and l["ort"].distance_to(main.explore.person.figur.pos()) < 0.5 and not b("karte").disabled, l)
	main.explore.person.sachen.ziel = l["ort"] + Vector3(300, 0, 100)
	b("karte").pressed.emit()
	await bilder(8)
	var kb = p.kartenbild
	ok("Karte: offen, ich in der Mitte, das Ziel im Bild", p.seite == "karte" and kb.w2m(l["ort"].x, l["ort"].z).distance_to(kb.size * 0.5) < 2.0 \
			and Rect2(Vector2.ZERO, kb.size).has_point(kb.w2m(l["ort"].x + 300.0, l["ort"].z + 100.0)), [kb.size, kb.span])
	var sp: float = kb.span
	await _tippen(b("naeher"))
	ok("Karte: + geht näher", kb.span < sp)
	var mi: Array = main.scenes.data["map_img"]
	var west: Vector3 = mi[1] + (mi[1] - mi[2]) * 0.1 + (mi[3] - mi[1]) * 0.7
	ok("Karte: ein Ziel im versteckten Tal wird nicht verraten", not K._auf_karte(main, west) and K._auf_karte(main, l["ort"]))
	ok("Karte: der geheime Pfad fehlt, alle anderen Wege sind da", K.linien(main).size() == main.scenes.data["map_lines"].size() - 1, [K.linien(main).size(), main.scenes.data["map_lines"].size()])
	ok("Karte: im versteckten Tal keine Karte", K._grund(main, west) != "")
	ok("Karte: unter der Erde keine Karte", K._grund(main, l["ort"] + Vector3(0, -20, 0)) != "" and K._grund(main, l["ort"]) == "", K._grund(main, l["ort"]))
	main.start_wahl = "testen"
	ok("Start beim Erkunden unter «testen»: Bedienfeld wie bisher", not main.padmap.erkunden_pause())
	main.explore.set_on(false)
	await bilder(5)


func _stand() -> void:
	await auf("kit", {"ende": func(): gerufen.append("ende")})
	b("spielstand").pressed.emit()
	ok("Spielstand: zeigt den Platz", "Spielstand 1" in b("spielstand_text").text, b("spielstand_text").text)
	b("spielstand_wechseln").pressed.emit()
	await bilder(20)
	ok("Spielstand wechseln: zuerst endet das Spiel, dann die Auswahl", gerufen == ["ende"] and main.spielbereich.regal.start_open(), [gerufen, main.mehr.win_id])
	main.mehr.close_window()


# ---- Bilder (von Hand) -----------------------------------------------------------------------------------------------------------------
func _foto(datei: String) -> void:
	await bilder(12)
	RenderingServer.render_loop_enabled = true
	await bilder(4)
	root.get_texture().get_image().save_png(datei)
	RenderingServer.render_loop_enabled = false
	print("  Bild ", datei.get_file())


func _bilder(o: String) -> void:
	RenderingServer.render_loop_enabled = false
	var stil := OS.get_environment("PAUSE_STIL")
	main.set_stil(stil if stil != "" else "apple")
	main.set_scene("bergtal")
	await bilder(30)
	main.explore.frei_erkunden()
	for i in 900:
		if main.explore.person_on() and main.explore.person.figur != null:
			break
		await process_frame
	await bilder(30)
	main.explore.person.sachen.ziel = main.explore.person.figur.pos() + Vector3(260, 0, -180)
	main.show_panel(false)
	var nur := OS.get_environment("PAUSE_NUR")               # «quer» · «pc_karte», mit Komma
	for g in [["pc", GROESSEN[0]], ["hoch", GROESSEN[1]], ["quer", GROESSEN[2]]]:
		root.size = g[1]
		await auf("kit", {"karte": func(): return K.lage(main, "erkunden")})
		for n in p.seiten.keys():
			if n != "mehr" and (nur == "" or g[0] in nur.split(",") or (g[0] + "_" + n) in nur.split(",")):
				p.zeige(n)
				await _foto("%s/%s%s_%s.png" % [o, stil, g[0], n])
