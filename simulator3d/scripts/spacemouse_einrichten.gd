extends "res://scripts/kleines_fenster.gd"
## SpaceMouse unter Linux ohne Terminal einrichten (Freigabe Nr. sim-48). Fehlt das Leserecht, fragt der Simulator «SpaceMouse einrichten?».
##   * Erst nach dem Klick auf «Einrichten» startet pkexec, das normale Passwort-Fenster von Linux. Der Simulator sieht das Passwort nie.
##     Das ist die einzige Stelle, an der der Simulator nach Systemrechten fragt; nie von selbst, nie für etwas anderes.
##   * Als root läuft nur befehl(): ein fester Text ohne Angaben von aussen. Er schreibt genau eine Datei (DATEI) mit REGEL und lädt udev
##     neu. Die Regel-Datei neben dem Programm wird dafür NICHT gelesen (sie liegt im Ordner des Benutzers und wäre veränderbar).
##   * REGEL: Leserecht für den Benutzer am Bildschirm und kein Mauszeiger mehr, beides nur für dieses Gerät (046d:c62b). Gleich wie in
##     beilagen/spacemouse/70-moveeye-spacemouse.rules und SM_REGEL_ZEILEN in werkzeuge/test_runner/hp_update.sh (Tests vergleichen es).
##   * Am Simulator-PC des Projekts richtet moveeye-hp-update die Regel ein, dort fragt der Simulator nie.
## Tests: werkzeuge/spacemouse_test.gd (Fenster, Ersatz für pkexec, befehl() in einem Wegwerf-Ordner), spacemouse_test.py (gleiche Regel überall).

const Spiel = preload("res://scripts/pflanzen_spiel.gd")
const DATEI := "/etc/udev/rules.d/70-moveeye-spacemouse.rules"
const REGEL := [
	'KERNEL=="hidraw*", SUBSYSTEM=="hidraw", ATTRS{idVendor}=="046d", ATTRS{idProduct}=="c62b", TAG+="uaccess"',
	'SUBSYSTEM=="input", ATTRS{idVendor}=="046d", ATTRS{idProduct}=="c62b", ENV{LIBINPUT_IGNORE_DEVICE}="1"']
const WARTEN_S := 5.0                    # so lange darf das Gerät nach dem Einrichten brauchen

var sm                                   # spacemouse.gd
var linux := OS.get_name() == "Linux"
var datei := DATEI                       # Tests: andere Pfade (befehl() nimmt immer DATEI)
var pkexec := "/usr/bin/pkexec"
var projekt_pc := "/usr/local/sbin/moveeye-hp-update"
var pid := -1
var gefragt := false                     # höchstens einmal je Start von selbst
var _offen := false                      # fragen, sobald nicht mehr gespielt wird
var _fertig_t := -100.0
var _stand := ""
var _stand_t := -100.0


static func befehl() -> String:
	"""das Einzige, was als root läuft (/bin/sh -c …)"""
	var zeilen := PackedStringArray(["'# MoveEye: SpaceMouse Pro, vom Simulator eingerichtet. Entfernen: diese Datei loeschen.'"])
	for z in REGEL:
		zeilen.append("'" + z + "'")
	return "\n".join(PackedStringArray([
		"set -eu",
		"umask 022",
		"d=" + DATEI.get_base_dir(),
		"mkdir -p \"$d\"",
		"t=$(mktemp \"$d/.moveeye-spacemouse.XXXXXX\")",
		"trap 'rm -f \"$t\"' EXIT",
		"printf '%s\\n' " + " ".join(zeilen) + " > \"$t\"",
		"chmod 644 \"$t\"",
		"mv -fT \"$t\" \"$d/" + DATEI.get_file() + "\"",
		"udevadm control --reload-rules",
		"udevadm trigger --subsystem-match=hidraw || true",
		"udevadm trigger --subsystem-match=input --property-match=ID_MODEL_ID=c62b || true"]))


func stand() -> String:
	"""die Regel auf diesem PC: «» = keine · gut · alt (eine andere Fassung)"""
	if uhr() - _stand_t > 2.0:
		_stand_t = uhr()
		_stand = ""
		if linux and FileAccess.file_exists(datei):
			var L := PackedStringArray()
			for z in FileAccess.get_file_as_string(datei).split("\n"):
				if z.strip_edges() != "" and not z.strip_edges().begins_with("#"):
					L.append(z)
			_stand = "gut" if Array(L) == REGEL else "alt"
	return _stand


static func uhr() -> float:
	return Time.get_ticks_msec() / 1000.0


func hier() -> bool:
	"""ein normaler Linux-PC (nicht der Simulator-PC des Projekts)?"""
	return linux and not FileAccess.file_exists(projekt_pc)


func noetig() -> bool:
	"""lohnt sich «Einrichten»? Leserecht fehlt, oder eine alte Regel lässt den Mauszeiger noch wandern"""
	if not hier() or not FileAccess.file_exists(pkexec) or not sm.frisch():
		return false
	var z := str(sm.p["z"])
	return (z == "kein_zugriff" and stand() != "gut") or (z == "ok" and stand() == "alt")


func warnung() -> String:
	"""die Zeile in der Gruppe «SpaceMouse» (nur Linux)"""
	var z := str(sm.p["z"])
	if z == "kein_zugriff":
		if not hier():
			return T.t("Die SpaceMouse ist da, aber das Leserecht fehlt. Es kommt mit dem nächsten Update, danach die SpaceMouse neu einstecken.")
		if stand() == "gut":
			return T.t("Die SpaceMouse ist eingerichtet. Bitte einmal aus- und wieder einstecken.")
		if not FileAccess.file_exists(pkexec):
			return T.t("Die SpaceMouse ist da, aber das Leserecht fehlt. Auf diesem PC fehlt das Passwort-Fenster (pkexec). Die Anleitung steht in spacemouse_LIESMICH.md im Simulator-Ordner.")
		return T.t("Die SpaceMouse ist da, aber das Leserecht fehlt. Tippe auf «SpaceMouse einrichten».")
	if z == "ok" and noetig():
		return T.t("Damit die SpaceMouse den Mauszeiger nicht mehr bewegt: einmal auf «SpaceMouse einrichten» tippen.")
	return ""


func anbieten() -> void:
	"""das Leserecht fehlt: einmal je Start von selbst fragen, nie mitten in einem Spiel"""
	_offen = not gefragt and noetig()


func _process(_dt: float) -> void:
	if _offen and not Spiel.spiel(main):
		_offen = false
		if noetig():
			fragen()
	if pid > 0 and not OS.is_process_running(pid):
		var code := OS.get_process_exit_code(pid)
		pid = -1
		_stand_t = -100.0
		if code == 0:
			_fertig_t = uhr()
		else:
			_ergebnis(T.t("Nicht eingerichtet"), T.t("Abgebrochen. Es wurde nichts geändert.") if code in [126, 127]
					else T.t("Das Einrichten hat nicht geklappt. Bitte «Werte kopieren» antippen und den Text schicken."))
	if _fertig_t > 0.0 and (sm.da() or uhr() - _fertig_t > WARTEN_S):
		_fertig_t = -100.0
		if sm.da():
			_ergebnis(T.t("SpaceMouse eingerichtet"), T.t("Sie geht jetzt. Bewegt sie noch den Mauszeiger, einmal aus- und wieder einstecken."))
		else:
			_ergebnis(T.t("SpaceMouse eingerichtet"), T.t("Bitte die SpaceMouse einmal aus- und wieder einstecken."))


func fragen() -> void:
	gefragt = true
	if pid > 0:
		return
	var v := _fenster("frage", T.t("SpaceMouse einrichten?"))
	_text(v, T.t("Linux gibt dem Simulator noch kein Leserecht für die SpaceMouse. Nach «Einrichten» fragt Linux nach deinem Passwort. Der Simulator sieht es nicht und bekommt nur dieses eine Recht."))
	_text(v, T.t("Die SpaceMouse bewegt danach den Mauszeiger nicht mehr."))
	_reihe(v, [[T.t("Später"), close], [T.t("Einrichten"), einrichten, true]])


func einrichten() -> void:
	"""nur nach dem Klick im Fenster"""
	if win_id != "frage" or pid > 0 or not noetig():
		return
	pid = OS.create_process(pkexec, PackedStringArray(["/bin/sh", "-c", befehl()]))
	if pid <= 0:
		pid = -1
		_ergebnis(T.t("Nicht eingerichtet"), T.t("Das Einrichten hat nicht geklappt. Bitte «Werte kopieren» antippen und den Text schicken."))
		return
	var v := _fenster("laeuft", T.t("SpaceMouse einrichten"))
	_text(v, T.t("Bitte das Passwort im Fenster von Linux eingeben."))
	_reihe(v, [[T.t("Schliessen"), close]])


func _ergebnis(titel: String, text: String) -> void:
	_text(_fenster("ergebnis", titel), text)
	_reihe(win.get_child(0), [[T.t("Schliessen"), close]])
