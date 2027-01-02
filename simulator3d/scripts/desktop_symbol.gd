extends "res://scripts/kleines_fenster.gd"
## Linux: «Symbol auf dem Desktop und im Startmenü anlegen?» (Nr. sim-88). Beim ersten Start einmal von selbst, ein Tipp auf «Ja» genügt,
## später unter System › Gerät & Hilfe. Die Arbeit macht installieren.sh aus dem Simulator-Ordner (ohne Passwort, nur im eigenen Konto).
##   * Gefragt wird nie: im Kiosk, am Simulator-PC des Projekts, in Testläufen und bei jedem Start ohne Startbild (gamen.gd OHNE,
##     --no-update), im Kinder-Modus, mitten im Spiel, wenn moveeye-sim.desktop schon da ist, und nie zweimal (main.symbol_frage).
##   * Ein selbst gemachtes Symbol erkennt er nicht. Windows, Browser, Handy: nichts davon.
## Test: werkzeuge/desktop_symbol_test.gd (Wegwerf-Ordner).

const Spiel = preload("res://scripts/pflanzen_spiel.gd")
const Kiosk = preload("res://scripts/hp_kiosk.gd")
const SKRIPT := "installieren.sh"
const EINTRAG := "moveeye-sim.desktop"

var linux := OS.get_name() == "Linux"
var ordner := OS.get_executable_path().get_base_dir()      # Tests: ein Wegwerf-Ordner
var projekt_pc := "/usr/local/sbin/moveeye-hp-update"
var pid := -1
var _offen := false                      # fragen, sobald nichts anderes läuft


func moeglich() -> bool:
	"""kann dieser Simulator hier ein Symbol anlegen? (Knopf unter «System»)"""
	return linux and FileAccess.file_exists(ordner.path_join(SKRIPT)) and Kiosk.helper_path() == "" \
			and not OS.get_environment("XDG_SESSION_DESKTOP").to_lower().contains("kiosk") and not FileAccess.file_exists(projekt_pc)


static func orte() -> Array:
	"""wo der Eintrag liegen kann: Startmenü, Desktop"""
	var heim := OS.get_environment("HOME")
	var daten := OS.get_environment("XDG_DATA_HOME")
	var o := [(daten if daten != "" else heim.path_join(".local/share")).path_join("applications")]
	for d in [OS.get_system_dir(OS.SYSTEM_DIR_DESKTOP), heim + "/Schreibtisch", heim + "/Desktop"]:
		if d != "" and not d in o:
			o.append(d)
	return o.map(func(d): return d.path_join(EINTRAG))


static func da() -> bool:
	return orte().any(func(f): return FileAccess.file_exists(f))


func noetig(args: Array) -> bool:
	"""beim Start von selbst fragen?"""
	return moeglich() and main.symbol_frage == "" and not "--no-update" in args and main.gamen.ohne == "" and not da()


func beginnen() -> void:
	"""am Ende von main._ready()"""
	_offen = noetig(Array(OS.get_cmdline_args() + OS.get_cmdline_user_args()))


func _frei() -> bool:
	"""stört die Frage jetzt niemanden? Über dem Startbild ja, sonst nur, wenn nichts offen ist und niemand spielt"""
	if bool(main.kids_on):
		return false
	return main.gamen.startbild_offen() or (Spiel.spiel(main) == "" and main.ein_fenster.spiele() == "" and main.ein_fenster.offen().is_empty())


func _process(_dt: float) -> void:
	if _offen and _frei():
		_offen = false
		fragen()
	if pid > 0 and not OS.is_process_running(pid):
		var gut := OS.get_process_exit_code(pid) == 0 and da()
		pid = -1
		if not gut:
			_ergebnis(T.t("Kein Symbol angelegt"), T.t("Das Anlegen hat nicht geklappt. Im Simulator-Ordner liegt «installieren.sh», das geht auch von Hand."))
		elif orte().slice(1).any(func(f): return FileAccess.file_exists(f)):
			_ergebnis(T.t("Symbol angelegt"), T.t("«MoveEye Sim» steht jetzt auf dem Desktop und im Startmenü."))
		else:
			_ergebnis(T.t("Symbol angelegt"), T.t("«MoveEye Sim» steht jetzt im Startmenü. Einen Desktop-Ordner gibt es auf diesem PC nicht."))


func fragen() -> void:
	var v := _fenster("frage", T.t("Symbol auf dem Desktop und im Startmenü anlegen?"))
	_text(v, T.t("Damit startest du den Simulator wie jedes andere Programm. Später geht es auch unter «System»."))
	_reihe(v, [[T.t("Nein"), close], [T.t("Ja"), anlegen, true]])
	(v.get_child(0).get_child(1) as Button).focus_mode = Control.FOCUS_NONE      # ×: der Controller wählt zwischen Nein und Ja


func _input(e: InputEvent) -> void:
	"""Esc gehört zuerst diesem Fenster, sonst schliesst es das Startbild darunter"""
	if win_id != "":
		_unhandled_key_input(e)


func close() -> void:
	"""Nein, × und Esc: gefragt ist gefragt"""
	if win_id == "frage":
		_merken("nein")
	super()


func _merken(was: String) -> void:
	main.symbol_frage = was
	main._settings_dirty = true


func anlegen() -> void:
	"""«Ja» im Fenster oder der Knopf unter «System»"""
	if pid > 0 or not moeglich():
		return
	win_id = "" if win_id == "frage" else win_id               # nicht als «Nein» merken
	close()
	_merken("ja")
	pid = OS.create_process("/bin/bash", PackedStringArray([ordner.path_join(SKRIPT)]))
	if pid <= 0:
		pid = -1
		_ergebnis(T.t("Kein Symbol angelegt"), T.t("Das Anlegen hat nicht geklappt. Im Simulator-Ordner liegt «installieren.sh», das geht auch von Hand."))


func _ergebnis(titel: String, text: String) -> void:
	_text(_fenster("ergebnis", titel), text)
	_reihe(win.get_child(0), [[T.t("Schliessen"), close]])
