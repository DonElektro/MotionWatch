extends SceneTree
## Test «Symbol auf dem Desktop und im Startmenü» unter Linux (scripts/desktop_symbol.gd, Nr. sim-88), echter Simulator, ohne Bild:
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/desktop_symbol_test.gd" -- --no-update --no-tour
## Alles in einem Wegwerf-Ordner (HOME, Simulator-Ordner mit Leerzeichen im Namen), das echte installieren.sh. Geprüft: nie im Testlauf,
## im Kiosk, am Simulator-PC, unter Windows, im Kinder-Modus, mitten im Spiel, mit vorhandenem Symbol; einmal beim ersten Start über dem
## Startbild; «Nein», × und Esc gemerkt; «Ja» legt beide Einträge an; Fehler wird gesagt; Knopf unter «System»; Texte in fünf Sprachen.
## Mit SYMBOL_BILD=<Ordner> (und Bildschirm) entstehen Bilder der Frage. Ende: «Desktop-Symbol-Test OK» oder «SCRIPT ERROR: …».

const DS := preload("res://scripts/desktop_symbol.gd")
const T = preload("res://scripts/i18n.gd")

var main
var s
var dir := "/tmp/mw_symbol_test_%d" % OS.get_process_id()
var errs := []


func ok(was: String, gut: bool, info = null) -> void:
	print(("  ok   " if gut else "  FEHLER ") + was + ("" if gut or info == null else "  (%s)" % str(info)))
	if not gut:
		errs.append(was)


func bis(c: Callable, sek := 10.0) -> bool:
	var e := Time.get_ticks_msec() + int(sek * 1000.0)
	while Time.get_ticks_msec() < e and not c.call():
		await process_frame
	return bool(c.call())


func bilder(n := 4) -> void:
	for i in n:
		await process_frame


func _initialize() -> void:
	main = load("res://main.tscn").instantiate()
	main.news_popup = false
	root.add_child(main)
	current_scene = main
	_run.call_deferred()


func leeren() -> void:
	OS.execute("rm", ["-rf", dir])
	for d in ["heim/Desktop", "Sim Ordner"]:
		DirAccess.make_dir_recursive_absolute(dir + "/" + d)
	for n in ["MoveEyeSim3D.x86_64", "MoveEyeSim3D.arm64"]:
		FileAccess.open(dir + "/Sim Ordner/" + n, FileAccess.WRITE).store_string("x")
	FileAccess.open(dir + "/Sim Ordner/installieren.sh", FileAccess.WRITE).store_string(
			FileAccess.get_file_as_string(ProjectSettings.globalize_path("res://beilagen_linux/installieren.sh")))


func knopf(text: String) -> Button:
	if s.win == null:
		return null
	for b in s.win.find_children("*", "Button", true, false):
		if b.text == T.t(text):
			return b
	return null


func _run() -> void:
	await bis(func(): return main.desktop_symbol != null and main.gamen._bereit, 90.0)
	await bilder()
	s = main.desktop_symbol
	OS.set_environment("HOME", dir + "/heim")
	OS.set_environment("XDG_DATA_HOME", "")
	OS.set_environment("XDG_SESSION_DESKTOP", "")
	OS.set_environment("MOVEEYE_HP_KIOSK", "")
	OS.set_environment("PATH", OS.get_environment("PATH"))
	leeren()
	ok("Testlauf: nichts gefragt, kein Knopf", s.win_id == "" and main.symbol_frage == "" and not s._offen and not s.moeglich())
	s.ordner = dir + "/Sim Ordner"
	s.projekt_pc = dir + "/gibt_es_nicht"
	ok("Startoption --no-tour: nie fragen", s.moeglich() and not s.noetig([]))
	main.gamen.ohne = ""
	ok("erster Start: fragen", s.noetig([]))
	ok("--no-update: nie fragen", not s.noetig(["--no-update"]))
	ok("nach einem Update (--updated): fragen", s.noetig(["--updated"]))
	OS.set_environment("XDG_SESSION_DESKTOP", "moveeye-kiosk")
	ok("Kiosk: nie fragen, kein Knopf", not s.moeglich() and not s.noetig([]))
	OS.set_environment("XDG_SESSION_DESKTOP", "")
	OS.set_environment("MOVEEYE_HP_KIOSK", s.ordner + "/installieren.sh")
	ok("Kiosk (Hilfsprogramm): nie fragen", not s.moeglich())
	OS.set_environment("MOVEEYE_HP_KIOSK", "")
	s.projekt_pc = s.ordner + "/installieren.sh"
	ok("Simulator-PC des Projekts: nie fragen", not s.moeglich())
	s.projekt_pc = dir + "/gibt_es_nicht"
	s.linux = false
	ok("Windows: nichts davon", not s.moeglich() and not s.noetig([]))
	s.linux = true
	for d in ["heim/.local/share/applications", "heim/Desktop"]:
		DirAccess.make_dir_recursive_absolute(dir + "/" + d)
		var f: String = dir + "/" + d + "/moveeye-sim.desktop"
		FileAccess.open(f, FileAccess.WRITE).store_string("x")
		ok("Symbol schon da (%s): nicht fragen" % d, not s.noetig([]))
		DirAccess.remove_absolute(f)

	main.kids_on = true
	main.gamen.startbild()
	s._offen = true
	await bilder()
	ok("Kinder-Modus: nicht fragen", s.win_id == "" and main.symbol_frage == "")
	main.kids_on = false
	await bilder()
	ok("über dem Startbild: die Frage steht da", s.win_id == "frage" and main.gamen.startbild_offen() and knopf("Ja") != null and knopf("Nein") != null)
	ok("Enter legt nicht aus Versehen an: «Nein» ist vorgewählt", root.gui_get_focus_owner() == knopf("Nein"))
	var bild := OS.get_environment("SYMBOL_BILD")
	if bild != "":
		for g in [Vector2i(1280, 720), Vector2i(390, 844)]:
			root.size = g
			s.fragen()
			await bilder(20)
			await RenderingServer.frame_post_draw
			root.get_texture().get_image().save_png(bild + "/symbol_%d.png" % g.x)
	knopf("Nein").pressed.emit()
	await bilder()
	ok("«Nein»: zu, gemerkt, nichts angelegt, nie wieder", s.win_id == "" and main.symbol_frage == "nein" and not s.da() and not s.noetig([]) and "symbol_frage" in main.KEEP)
	main.symbol_frage = ""
	s.fragen()
	var ev := InputEventKey.new()
	ev.keycode = KEY_ESCAPE
	ev.pressed = true
	root.push_input(ev)
	await bilder()
	ok("Esc zählt wie «Nein», das Startbild bleibt", s.win_id == "" and main.symbol_frage == "nein" and main.gamen.startbild_offen())

	main.symbol_frage = ""
	s.fragen()
	main.padmap.set_menu(true)
	await bilder()
	ok("Controller: die Auswahl bleibt in der Frage, nicht im Startbild darunter", s.win.is_ancestor_of(root.gui_get_focus_owner()))
	main.padmap._ui("ui_right")
	await bilder()
	ok("Controller nach rechts: «Ja» gewählt", root.gui_get_focus_owner() == knopf("Ja") or knopf("Ja") == null, root.gui_get_focus_owner())
	main.padmap.set_menu(false)
	s.win_id = ""
	s.close()

	main.symbol_frage = ""
	s.fragen()
	knopf("Ja").pressed.emit()
	ok("«Ja»: ein Tipp genügt", main.symbol_frage == "ja" and s.pid > 0)
	await bis(func(): return s.win_id == "ergebnis")
	var m := dir + "/heim/.local/share/applications/moveeye-sim.desktop"
	var t := dir + "/heim/Desktop/moveeye-sim.desktop"
	ok("Startmenü und Desktop: beide Einträge da, sie starten diesen Simulator", FileAccess.file_exists(m) and FileAccess.file_exists(t)
			and ('Exec="%s/MoveEyeSim3D.' % s.ordner) in FileAccess.get_file_as_string(t) and FileAccess.get_file_as_string(m) == FileAccess.get_file_as_string(t))
	ok("Meldung: angelegt", _text().contains(T.t("«MoveEye Sim» steht jetzt auf dem Desktop und im Startmenü.")), _text())
	knopf("Schliessen").pressed.emit()
	ok("danach nie wieder fragen", s.win_id == "" and main.symbol_frage == "ja" and not s.noetig([]))

	leeren()
	OS.execute("rm", ["-rf", dir + "/heim/Desktop"])
	s.anlegen()
	await bis(func(): return s.win_id == "ergebnis")
	ok("ohne Desktop-Ordner: nur Startmenü, und das steht da", FileAccess.file_exists(m) and _text().contains(T.t("«MoveEye Sim» steht jetzt im Startmenü. Einen Desktop-Ordner gibt es auf diesem PC nicht.")), _text())
	s.close()
	leeren()
	for n in ["MoveEyeSim3D.x86_64", "MoveEyeSim3D.arm64"]:
		DirAccess.remove_absolute(dir + "/Sim Ordner/" + n)
	s.anlegen()
	await bis(func(): return s.win_id == "ergebnis")
	ok("klappt es nicht, sagt er es", not s.da() and _text().contains("installieren.sh"), _text())
	s.close()

	main.gamen.startbild_zu()
	main.symbol_frage = ""
	s._offen = true
	main.spielbereich.open()
	await bilder()
	ok("ein Fenster ist offen: warten", s.win_id == "" and s._offen)
	main.mehr.close_window()
	await bis(func(): return s.win_id == "frage", 4.0)
	ok("danach fragt er", s.win_id == "frage")
	s.close()
	var d = JSON.parse_string(FileAccess.get_file_as_string("res://i18n/texte.json"))
	var re := RegEx.create_from_string("T\\.t\\(\"([^\"]+)\"\\)")
	var fehlt := re.search_all(FileAccess.get_file_as_string("res://scripts/desktop_symbol.gd")).map(func(x): return x.get_string(1)).filter(func(k):
		return not d.has(k) or ["en", "fr", "it", "rm"].any(func(l): return str(d[k].get(l, "")) == ""))
	ok("alle Texte in fünf Sprachen", fehlt.is_empty(), fehlt)
	OS.execute("rm", ["-rf", dir])
	print("Desktop-Symbol-Test OK" if errs.is_empty() else "SCRIPT ERROR: Desktop-Symbol-Test: " + " | ".join(errs))
	quit(0 if errs.is_empty() else 1)


func _text() -> String:
	return " ".join(s.win.find_children("*", "Label", true, false).map(func(l): return l.text)) if s.win != null else ""
