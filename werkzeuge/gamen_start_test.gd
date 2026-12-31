extends SceneTree
## Test «Knopf Gamen, Start und Modus» (Nr. sim-62, Paket 1), echter Simulator, ohne Bild:
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/gamen_start_test.gd" -- --no-update --no-tour
## 1. Startoptionen: jede aus der Liste ohne Startbild, ohne die Wahl zu ändern; Kiosk trotz --stream mit Startbild
## 2. bei jedem Start das Startbild mit zwei Hälften; ✕ = wie bisher; die Wahl steht in der Datei und ist beim nächsten Start vorgewählt
## 3. Gamen: Rahmen weg (Bedienfeld, Leiste, Fenster, Handy-Teile), Spielbereich im ganzen Bild, nie leer; Zurück (✕, Esc, B) führt zum
##    Startbild; Frei erkunden und Hinreisen als Figur, danach wieder der Spielbereich; Taste H, TV-Modus
## 4. «MoveEye testen»: genau wie vorher; Controller, SpaceMouse, Kinder-Modus, Kiosk, Handy; /control gleich; Messung schliesst das Startbild
## 5. Kapitel: Fenster auf Handy-Grösse verkleinert zeigt keine Handy-Leiste
## Mit GAMEN_BILDER=<Ordner> (und Bildschirm) statt der Prüfungen Bilder. Ende: «Gamen-Start-Test OK» oder «SCRIPT ERROR: Gamen-Start-Test: …».

const T = preload("res://scripts/i18n.gd")
const GAMEN := "res://scripts/gamen.gd"

var main
var g
var errs := []
var bt := []


func ok(was: String, gut: bool, info = null) -> void:
	print(("  ok   " if gut else "  FEHLER ") + was + ("" if gut or info == null else "  (%s)" % str(info)))
	if not gut:
		errs.append(was)


func _initialize() -> void:
	if OS.get_environment("GAMEN_BILDER") != "":
		RenderingServer.render_loop_enabled = false            # nur für die Bilder an (_foto); braucht --fixed-fps
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main
	bt.resize(18)
	bt.fill(0.0)
	_run.call_deferred()


func bilder(n := 3) -> void:
	for i in n:
		await process_frame


func wait(s: float) -> void:
	await create_timer(s, true, false, true).timeout


func bis(c: Callable, s := 8.0) -> bool:
	var e := Time.get_ticks_msec() + int(s * 1000.0)
	while Time.get_ticks_msec() < e and not c.call():
		await process_frame
	return bool(c.call())


func taste(k: int) -> void:
	for an in [true, false]:
		var ev := InputEventKey.new()
		ev.keycode = k
		ev.physical_keycode = k
		ev.pressed = an
		root.push_input(ev)
	await bilder()


func pad(i: int) -> void:
	"""ein Knopf des Controllers (Browser-Controller, wie in ein_fenster_test.gd)"""
	for w in [1.0, 0.0]:
		bt[i] = w
		for n in 5:
			_pad_da()
			await process_frame


func _pad_da() -> void:
	var ex = main.explore
	ex.rp_ax = [0.0, 0.0, 0.0, 0.0]
	ex.rp_bt = bt.duplicate()
	ex.rp_t = main.now()
	ex.rp_name = "DualSense Wireless Controller"


func druecke(id: String) -> void:
	var b = g.bild.find_child(id, true, false) if g.startbild_offen() else null
	if b == null:
		ok("Startbild: Knopf «%s» da" % id, false)
		return
	b.pressed.emit()
	await bilder()


func rahmen() -> Dictionary:
	"""was vom Rahmen des Simulators zu sehen ist"""
	var d := {"panel": main.ui_root.is_visible_in_tree(), "zeigen": main.show_btn.is_visible_in_tree(), "leiste": main.toolbar.is_visible_in_tree(),
			"alte_leiste": main.view_bar.is_visible_in_tree(), "handy_sim": main.phone.is_visible_in_tree()}
	for id in main.fenster.wins:
		if id != "blinki":
			d["f_" + id] = main.fenster.wins[id].is_visible_in_tree()
	for n in ["bar", "top", "win_box", "dpad"]:
		d["h_" + n] = main.handy.on and main.handy.get(n).is_visible_in_tree()
	return d


func gleich(a: Dictionary) -> Array:
	"""was gegenüber a anders ist (leer = genau wie vorher)"""
	var b := rahmen()
	return b.keys().filter(func(k): return b[k] != a.get(k))


func sichtbar() -> Array:
	var r := rahmen()
	return r.keys().filter(func(k): return r[k])


func _run() -> void:
	await wait(1.0)
	if not FileAccess.file_exists("res://scripts/gamen_start.gd"):
		ok("Startbild gibt es", false)
		_ende()
		return
	await bis(func(): return main.get("gamen") != null and main.gamen._bereit, 60.0)
	g = main.gamen
	main.eco_idle = false
	main.news_popup = false
	root.size = Vector2i(1600, 900)
	await wait(1.0)
	main.show_panel(true)
	await wait(1.0)
	if OS.get_environment("GAMEN_BILDER") != "":
		await _bilder(OS.get_environment("GAMEN_BILDER"))
		quit(0)
		return
	await _optionen()
	await _erster_start()
	await _gamen()
	await _wechsel()
	await _geraete()
	await _messung()
	await _handy()
	await _kapitel()
	_ende()


func _ende() -> void:
	if errs.is_empty():
		print("Gamen-Start-Test OK")
		quit(0)
	else:
		for e in errs:
			push_error("Gamen-Start-Test: " + str(e))
		quit(1)


func _optionen() -> void:
	print("Startoptionen")
	var G = load(GAMEN)
	for o in ["--no-tour", "--autostart", "--stream", "--mwpc", "--moveeye-intern", "--grossvater-neu", "--grossvater-kapitel=2", "--roboter", "--roboter=1", "--trailer"]:
		ok("«%s»: kein Startbild" % o, G.start_ohne(["--port", "5055", o]) == o, G.start_ohne([o]))
	ok("ohne Option: Startbild", G.start_ohne(["--port", "5055", "--no-update", "--grafik", "lite"]) == "")
	ok("Kiosk startet immer mit --stream: trotzdem Startbild; nach einem Update gilt die letzte Wahl", G.start_ohne(["--stream", "--no-update"], true) == "" and G.start_ohne(["--updated"], true) == "")
	ok("dieser Test (--no-tour): «testen», kein Startbild, Wahl leer", g.ohne == "--no-tour" and not g.an() and not g.startbild_offen() and main.start_wahl == "")
	main.start_wahl = "gamen"                                # gemerkt ist «Gamen», der Start hat eine Option
	g._ruht = "gamen"
	g.beginnen()
	await wait(1.0)
	ok("gemerkt «Gamen» und eine Option: «testen» gilt, die Wahl bleibt", not g.an() and main.start_wahl == "gamen" and main.ein_fenster.offen().is_empty())
	main.start_wahl = ""
	g._ruht = "-"


func _erster_start() -> void:
	print("Erster Start")
	g.ohne = ""
	var vor := rahmen()
	g.beginnen()
	await bilder()
	ok("noch keine Wahl: Startbild, dem Controller bekannt", g.startbild_offen() and main.ein_fenster.offen() == ["startbild"] and main.ein_fenster.oben() == g.bild, main.ein_fenster.offen())
	var ks: Array = g.bild.find_children("*", "Button", true, false).map(func(b): return str(b.name))
	ok("zwei Knöpfe und ✕", "gamen" in ks and "testen" in ks and "schliessen" in ks and not "simulator_pc" in ks, ks)
	ok("ganzes Bild", g.bild.get_global_rect().size.is_equal_approx(root.get_visible_rect().size), g.bild.get_global_rect())
	ok("Neuigkeiten und Rundgang warten", main.ein_fenster.beschaeftigt())
	await druecke("schliessen")
	await wait(0.8)
	ok("✕ ohne Wahl: wie bisher, nichts gemerkt", not g.startbild_offen() and main.start_wahl == "" and gleich(vor).is_empty(), gleich(vor))
	g.beginnen()
	await bilder()
	await druecke("testen")
	ok("«MoveEye testen»: genau wie vorher", main.start_wahl == "testen" and not g.startbild_offen() and gleich(vor).is_empty(), gleich(vor))
	main._save_settings()
	main.start_wahl = "gamen"
	main._load_settings()
	ok("die Wahl steht in der Datei", main.start_wahl == "testen", main.start_wahl)
	g.beginnen()
	await wait(0.8)
	var fo = root.gui_get_focus_owner()
	ok("nächster Start: wieder das Startbild, «MoveEye testen» ist vorgewählt (Nr. sim-70)", g.startbild_offen() and fo != null and str(fo.name) == "testen", fo)
	ok("die vorgewählte Hälfte ist grösser", g.bild._halb[1].size.x > g.bild._halb[0].size.x and g.bild._taste[1].scale.x > g.bild._taste[0].scale.x)
	await taste(KEY_LEFT)
	await wait(0.8)
	ok("Pfeil links: «Gamen» ist gewählt und grösser", str(root.gui_get_focus_owner().name) == "gamen" and g.bild._halb[0].size.x > g.bild._halb[1].size.x, [root.gui_get_focus_owner(), g.bild._wahl, g.bild._soll()])
	await taste(KEY_RIGHT)
	var gr: Vector2 = root.get_visible_rect().size
	var wo := [_haelfte_bei(Vector2(gr.x * 0.05, gr.y * 0.3)), _haelfte_bei(Vector2(gr.x * 0.95, gr.y * 0.3)), _haelfte_bei(Vector2(gr.x * 0.30, gr.y * 0.95)), _haelfte_bei(Vector2(gr.x * 0.70, gr.y * 0.05))]
	ok("die ganze Hälfte ist Knopf, auch an der schrägen Linie nie beide", wo == ["gamen", "testen", "gamen", "testen"], wo)
	await taste(KEY_ENTER)
	await wait(0.5)
	ok("einmal Enter genügt: «MoveEye testen»", not g.startbild_offen() and main.start_wahl == "testen" and gleich(vor).is_empty(), gleich(vor))


func _haelfte_bei(p: Vector2) -> String:
	"""welche Hälfte hier den Tipp bekommt («» = keine oder beide)"""
	var l: Array = g.bild._halb.filter(func(b): return b._has_point(b.get_global_transform().affine_inverse() * p))
	return str(l[0].name) if l.size() == 1 else ""


func _gamen() -> void:
	print("Gamen")
	main.start_wahl = "gamen"
	g.beginnen()
	await wait(0.5)
	ok("nächster Start: Startbild, «Gamen» vorgewählt", g.startbild_offen() and str(root.gui_get_focus_owner().name) == "gamen" and not main.spielbereich.is_open())
	await taste(KEY_ENTER)
	await wait(0.5)
	ok("Enter: Spielbereich", main.spielbereich.is_open() and not g.startbild_offen())
	ok("Spielbereich füllt das Bild", main.mehr.win.get_global_rect().size.is_equal_approx(root.get_visible_rect().size), main.mehr.win.get_global_rect())
	ok("✕ gross genug für den Finger", main.mehr.win.find_child("schliessen", true, false).size.x >= 44.0)
	ok("Rahmen weg", sichtbar().is_empty(), sichtbar())
	for d in [[Vector2i(390, 844), "hoch"], [Vector2i(844, 390), "quer"], [Vector2i(1600, 900), "breit"]]:
		root.size = d[0]
		await wait(1.0)
		var r: Rect2 = main.mehr.win.get_global_rect()
		ok("Spielbereich %s: genau das Bild" % d[1], r.size.is_equal_approx(root.get_visible_rect().size), [r, root.get_visible_rect()])
	main.mehr.close_window()                                  # irgendwie zu, nichts beginnt: nie ein leeres Bild
	ok("nichts offen: der Spielbereich kommt wieder", await bis(func(): return main.spielbereich.is_open(), 6.0))
	await taste(KEY_ESCAPE)
	ok("Esc im Spielbereich: Startbild", g.startbild_offen() and not main.spielbereich.is_open())
	await taste(KEY_ESCAPE)
	ok("Esc im Startbild: zurück in die letzte Wahl", not g.startbild_offen() and main.spielbereich.is_open())
	main.mehr.win.find_child("schliessen", true, false).pressed.emit()
	await bilder()
	ok("✕ im Spielbereich: Startbild", g.startbild_offen())
	await druecke("gamen")
	ok("Knopf «Gamen»: Spielbereich", main.spielbereich.is_open() and not g.startbild_offen())
	await taste(KEY_H)
	ok("Taste H: kein Bedienfeld", sichtbar().is_empty(), sichtbar())
	main.entdecken.open_book()
	await bilder()
	main.mehr.close_window()
	ok("Entdeckungsbuch zu: wieder der Spielbereich", await bis(func(): return main.spielbereich.is_open(), 6.0))
	ok("Frei erkunden beginnt", main.spielbereich.frei_erkunden())
	await wait(1.5)
	ok("… ohne Fenster und Rahmen", main.explore.on and main.ein_fenster.offen().is_empty() and sichtbar().is_empty(), [main.ein_fenster.offen(), sichtbar()])
	g.fenster_zeigen(true)
	await bilder()
	ok("«Fenster zeigen»: Bedienfeld da", main.ui_root.visible)
	g.fenster_zeigen(false)
	await bilder()
	ok("… und wieder weg", sichtbar().is_empty(), sichtbar())
	main.explore.set_on(false)
	ok("Erkunden zu Ende: Spielbereich", await bis(func(): return main.spielbereich.is_open(), 6.0) and sichtbar().is_empty(), sichtbar())
	var r2: Dictionary = main.spielbereich.start_adventure("camping")
	await bilder()
	ok("Hinreisen: gleich als Figur unterwegs", bool(r2.ok) and main.explore.on, r2)
	main.explore.set_on(false)
	await bis(func(): return main.spielbereich.is_open(), 6.0)
	main.tv.set_on(true, false)
	await bilder()
	ok("TV-Modus: Gamen hält sich zurück", not g.an())
	main.tv.set_on(false)
	await wait(0.3)
	ok("… danach wieder", g.an() and sichtbar().is_empty(), sichtbar())


func _wechsel() -> void:
	print("Wechsel")
	main.control_set("start_wahl", "testen")
	await wait(0.3)
	var a := rahmen()
	ok("«MoveEye testen»: Bedienfeld, Leiste und Fenster wieder da", a["panel"] and a["leiste"] and a["f_map"] and not main.spielbereich.is_open(), a)
	main.templates.toggle(0)
	await bilder()
	main._mode_row.get_node("gamen").pressed.emit()
	await wait(0.3)
	ok("Knopf «Gamen» im Bedienfeld", g.an() and main.ein_fenster.offen() == ["mehr"] and sichtbar().is_empty(), [main.ein_fenster.offen(), sichtbar()])
	g.waehlen("testen")
	await wait(0.3)
	ok("und zurück: genau wie vorher", gleich(a).is_empty(), gleich(a))
	main.show_panel(false)
	await bilder()
	a = rahmen()
	g.waehlen("gamen")
	await wait(0.3)
	g.waehlen("testen")
	await wait(0.3)
	ok("ein ausgeblendetes Bedienfeld bleibt ausgeblendet", gleich(a).is_empty(), gleich(a))
	main.show_panel(true)
	g.waehlen("gamen")
	main.spielbereich.frei_erkunden()
	await wait(0.5)
	g.waehlen("testen")                                       # mitten im Spiel (Pause): das Spiel geht weiter, danach ist alles da
	await wait(0.3)
	ok("im Spiel gewechselt: das Spiel läuft weiter", main.explore.on and not g.an())
	main.explore.set_on(false)
	await wait(0.4)
	ok("… danach das Bedienfeld", main.ui_root.visible and main.ein_fenster.offen().is_empty(), main.ein_fenster.offen())
	main.control_set("spiel_anzeigen", "immer")
	ok("Anzeigen: Wahl gemerkt", main.spiel_anzeigen == "immer" and "spiel_anzeigen" in main.KEEP and "start_wahl" in main.KEEP)
	main.control_set("spiel_anzeigen", "auto")


func _geraete() -> void:
	print("Controller, Kinder-Modus, Kiosk")
	g.waehlen("gamen")
	g.startbild()
	for n in 8:
		_pad_da()
		await process_frame
	var f = root.gui_get_focus_owner()
	ok("Controller: die letzte Wahl ist schon gewählt", main.padmap.menu and f != null and str(f.name) == "gamen", f)
	await pad(0)
	ok("Controller A: Spielbereich", main.spielbereich.is_open() and not g.startbild_offen())
	await pad(1)
	ok("Controller B: Startbild", g.startbild_offen() and not main.spielbereich.is_open())
	main.explore.rp_t = -100.0
	main.padmap.set_menu(false)
	main.kids_on = true
	main.kids_ask = true
	await druecke("testen")
	ok("Kinder-Modus: zuerst die Rechenaufgabe, über dem Startbild", g.startbild_offen() and main.start_wahl == "gamen" and main._adult_box.get_parent() == g._frage_ebene)
	main._adult_box.queue_free()
	await bilder()
	g.startbild_zu()
	main.spielbereich.frei_erkunden()
	await wait(0.5)
	g.waehlen("testen")                                       # so ruft es die Pause
	await bilder()
	ok("… auch mitten im Spiel, über jeder Pause", main.start_wahl == "gamen" and g.an() and main._adult_box.is_visible_in_tree() and g._frage_ebene.layer > 118)
	var zahlen := RegEx.create_from_string("\\d+").search_all(main._adult_box.find_children("*", "Label", true, false).filter(func(l): return "×" in l.text)[0].text)
	var feld: LineEdit = main._adult_box.find_children("*", "LineEdit", true, false)[0]
	feld.text = "1"
	feld.text_submitted.emit(feld.text)
	await bilder()
	ok("… falsch gelöst: es bleibt beim Gamen", main.start_wahl == "gamen")
	feld.text = str(int(zahlen[0].get_string()) * int(zahlen[1].get_string()))
	feld.text_submitted.emit(feld.text)
	await bilder()
	ok("… richtig gelöst: «MoveEye testen», das Spiel läuft weiter", main.start_wahl == "testen" and main.explore.on)
	main.explore.set_on(false)
	await wait(0.4)
	g.waehlen("gamen")
	g.startbild()
	await bilder()
	main.kids_ask = false
	await druecke("testen")
	ok("… ohne Rechenaufgabe (Schalter aus): «MoveEye testen»", main.start_wahl == "testen" and not g.startbild_offen())
	main.kids_on = false
	main.kids_ask = true
	if main.hp_kiosk != null:
		var vor: String = main.hp_kiosk.helper
		main.hp_kiosk.helper = "/bin/true"
		g.startbild()
		await druecke("simulator_pc")
		ok("Kiosk: «Simulator-PC» auf dem Startbild", main.hp_kiosk.win_id == "klein")
		main.hp_kiosk.close()
		main.hp_kiosk.helper = vor
		g.startbild_zu()
	await bilder()


func _messung() -> void:
	print("Messung und /control")
	g.waehlen("testen")
	await bilder()
	var frage := {"action": "spielbereich", "do": "info"}
	var a1 = main._control(frage)
	var b1: String = main.busy_with()
	g.waehlen("gamen")
	g.startbild()
	await bilder()
	var a2 = main._control(frage)
	for k in ["open"]:
		a1.erase(k)
		a2.erase(k)
	ok("/control antwortet beim Startbild gleich, busy_with() auch", JSON.stringify(a1) == JSON.stringify(a2) and main.busy_with() == b1 and b1 == "")
	main.blindmap.busy = true
	await bilder()
	ok("eine Messung schliesst das Startbild", not g.startbild_offen() and main.ein_fenster.offen().is_empty(), main.ein_fenster.offen())
	ok("… oben steht «MoveEye misst: …», «Spielen» ist der Ausweg", g.schild.visible and "Blinde Flecken" in g._schild_l.text and g.knopf.visible, g._schild_l.text)
	await wait(1.2)
	ok("… nichts geht von selbst darüber auf, die Wahl bleibt", main.ein_fenster.offen().is_empty() and main.start_wahl == "gamen")
	main.blindmap.busy = false
	ok("Messung fertig: das Startbild kommt wieder", await bis(func(): return g.startbild_offen(), 6.0) and not g.schild.visible)
	g.waehlen("testen")
	main.start_wahl = ""
	g.startbild()
	await bilder()
	main.blindmap.busy = true
	await bilder()
	ok("ohne Wahl: auch zu, das Bedienfeld ist da", not g.startbild_offen() and main.ui_root.visible and g.schild.visible)
	main.blindmap.busy = false
	ok("… und wieder da", await bis(func(): return g.startbild_offen(), 6.0))
	g.waehlen("testen")


func _handy() -> void:
	print("Handy")
	root.size = Vector2i(390, 844)
	await wait(0.6)
	await bilder(10)
	var a := rahmen()
	ok("Handy, «MoveEye testen»: Leiste, Kreuz und Zustand da", main.handy.on and a["h_bar"] and a["h_dpad"] and a["h_top"], a)
	main.handy._sheet("more")
	await bilder()
	g.waehlen("gamen")
	await wait(0.4)
	ok("Handy, Gamen: alles weg, Spielbereich im ganzen Bild", sichtbar().is_empty() and main.handy.cur == "" and main.spielbereich.is_open()
			and main.mehr.win.get_global_rect().size.is_equal_approx(root.get_visible_rect().size), [sichtbar(), main.mehr.win.get_global_rect()])
	g.startbild()
	await bilder()
	for d in [Vector2i(390, 844), Vector2i(844, 390), Vector2i(360, 640)]:
		root.size = d
		await wait(0.3)
		var vr := root.get_visible_rect()
		var gut := true
		for id in ["gamen", "testen", "schliessen"]:
			var b: Control = g.bild.find_child(id, true, false)
			gut = gut and vr.encloses(b.get_global_rect()) and b.size.y >= 44.0
			for l in b.find_children("*", "Label", true, false):
				gut = gut and b.get_global_rect().encloses(l.get_global_rect())
		ok("Startbild %s: alles im Bild, Text im Knopf" % str(d), gut and g.bild._taste.all(func(p): return vr.encloses(p.get_global_rect())), [g.bild.get_combined_minimum_size(), vr.size])
	root.size = Vector2i(390, 844)
	await druecke("gamen")
	main.spielbereich.frei_erkunden()
	await wait(1.2)
	ok("Handy, Frei erkunden: der Stick zum Gehen bleibt", main.explore.on and main.handy.geh.is_visible_in_tree() and sichtbar().is_empty(), sichtbar())
	main.explore.set_on(false)
	await wait(0.2)
	g.waehlen("testen")
	await wait(0.4)
	ok("zurück: genau wie vorher", gleich(a).is_empty(), gleich(a))
	root.size = Vector2i(1600, 900)
	await wait(0.5)


func _kapitel() -> void:
	print("Kapitel")
	main._control({"action": "kit", "do": "start", "kapitel": 1, "rolle": "enkelin", "name": "Test", "touch": false, "kette": false})
	await bis(func(): return main.kit != null and main.kit.running, 90.0)
	await wait(0.5)
	root.size = Vector2i(390, 844)
	await wait(0.6)
	ok("im Kapitel verkleinert: keine Handy-Leiste", main.handy.on and not main.handy.layer.visible)
	main.kit.stop()
	await wait(0.6)
	ok("nach dem Kapitel: Handy-Leiste da", main.handy.layer.visible and main.handy.bar.is_visible_in_tree())
	root.size = Vector2i(1600, 900)
	await wait(0.5)
	ok("wieder gross: Handy-Leiste weg", not main.handy.layer.visible)


func _bilder(o: String) -> void:
	for d in [["pc", Vector2i(1600, 900)], ["handy", Vector2i(390, 844)], ["quer", Vector2i(844, 390)]]:
		root.size = d[1]
		await wait(1.0)
		g.waehlen("testen")
		await _foto("%s/testen_%s.png" % [o, d[0]])
		g.startbild()
		await _foto("%s/startbild_%s.png" % [o, d[0]])
		await druecke("gamen")
		await _foto("%s/spielbereich_%s.png" % [o, d[0]])


func _foto(datei: String) -> void:
	await wait(0.6)
	RenderingServer.render_loop_enabled = true
	await bilder(4)
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(datei)
	RenderingServer.render_loop_enabled = false
	print("Bild ", datei)
