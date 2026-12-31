extends Node
## SpaceMouse Pro als zusätzliche Steuerung (Freigabe Nr. sim-39). Der normale Controller bleibt, wie er ist, und geht daneben weiter.
##   * Das Hilfsprogramm (Beilage simulator3d/beilagen/spacemouse/, dort steht auch die Schnittstelle) liest das Gerät über USB und
##     schickt Achsen und Tasten über UDP (nur 127.0.0.1, Schlüssel bei jedem Start neu). Es läuft nur, wenn eine Funktion an ist.
##   * Zwei Funktionen, einzeln schaltbar, je mit Tempo, Totzone, hoch / runter umkehren (main.gd sm_*; ab Werk beide aus):
##     «ansicht»: freie Ansicht fliegen (main.view_cam), beim Erkunden um Mover / Figur kreisen (explore.gd orbit, pitch, dist), im
##     Roboter-Labor kreisen und verschieben (danach folgt die Kamera erst wieder nach FIT). FIT = Ansicht zurück.
##     «kopf»: am Bildschirm «Fahren»: schieben = fahren, drehen = der Mover dreht. Der Kopf bewegt sich nur mit ALT (Nr. sim-60).
##   * Tasten (Nr. sim-55): drei Belegungen «ansicht», «laufroboter», «fahrzeug» (spacemouse_belegung.gd), sie wechseln von selbst. MENU kurz:
##     ausserhalb des Labors Ansicht / Fahren (Ausgeschaltetes übersprungen), im Labor Roboter / Ansicht. MENU lang: das Bild ein / aus.
##   * Halten und die Kappe bewegen (stick()): ALT = Kopf und Stange · CTRL = Fahren (Mover). Loslassen = Ansicht, was fährt, bleibt
##     stehen. Dafür muss «Kopf, Rover und Roboter steuern» an sein. Im Labor (Nr. sim-67) fährt die Kappe ohne Taste, ALT = umschauen,
##     CTRL = Blick und Kamera-Arm (Vierbeiner Pro), SHIFT = Körper; ohne diesen Schalter bewegt sie dort nur die Ansicht.
##   * spacemouse_bild.gd = das kleine Bild der Maus, spacemouse_fenster.gd = «Eigene Belegung».
##   * Kommt 0,5 s nichts vom Hilfsprogramm oder ist das Gerät weg: alles steht, wie losgelassen.
##   * Gruppe «SpaceMouse» in Mover › Controller: Zeile «Gerät erkannt» mit Live-Werten, Warnungen (Treiber, Mausrad), «Werte kopieren».
##   * Linux ohne Leserecht: spacemouse_einrichten.gd fragt «SpaceMouse einrichten?» (Nr. sim-48).
## Test: werkzeuge/spacemouse_test.gd (nachgeahmtes Hilfsprogramm über MWSIM_SPACEMOUSE), werkzeuge/spacemouse_test.py (Hilfsprogramm).

const T = preload("res://scripts/i18n.gd")
const UI = preload("res://scripts/ui_style.gd")
const Person = preload("res://scripts/explore_person.gd")
const ENV_PFAD := "MWSIM_SPACEMOUSE"      # Tests: ein anderes Programm (ganzer Pfad; .py = mit python3)
const VOLL := 350.0                      # grösster Achsenwert (Quelle: LIESMICH der Beilage)
const FRISCH_S := 0.5
const Pads = preload("res://scripts/pads.gd")
const Einrichten = preload("res://scripts/spacemouse_einrichten.gd")
const GUID := "6d0400002bc60000"          # 046d:c62b, wie Godot es in der Kennung eines Joypads schreibt
const TASTEN := {0: "MENU", 1: "FIT", 2: "T", 4: "R", 5: "F", 8: "ROLL", 12: "1", 13: "2", 14: "3", 15: "4", 22: "ESC", 23: "ALT", 24: "SHIFT", 25: "CTRL", 26: "ROT"}
const Belegung = preload("res://scripts/spacemouse_belegung.gd")
const Bild = preload("res://scripts/spacemouse_bild.gd")
const Anzeige = preload("res://scripts/spacemouse_anzeige.gd")
const Fenster = preload("res://scripts/spacemouse_fenster.gd")
const Spiel = preload("res://scripts/spacemouse_spiel.gd")
const LANG_S := 0.5                      # so lange gedrückt = lang
const KURZ_S := 0.4                      # ALT, CTRL, SHIFT: kürzer und ohne Bewegung der Kappe = kurz gedrückt
const STANGE_AB := 0.45                  # Hochziehen / Runterdrücken erst ab hier: leichtes Drücken aus Versehen zählt nicht
const HALTE := ["ALT", "CTRL", "SHIFT"]
const RAD_FENSTER_S := 0.2               # Mausrad so kurz nach einer Bewegung der Kappe = gleichzeitig
const RAD_ANZAHL := 3

var main
var modus := "ansicht"                   # zuletzt mit MENU gewählt: ansicht | kopf (aktiv() beachtet die Schalter)
var pid := -1
var grund := "aus"                       # aus | laeuft | fehlt | start_fehler | beendet
var p := {}                              # das letzte gültige Paket
var p_t := -100.0
var rad_n := 0                           # Mausrad-Meldungen, solange das Hilfsprogramm läuft
var rad_mit := 0                         # davon gleichzeitig mit der Kappe
var rad_t := -100.0                      # die Warnung gilt ab hier 60 s
var _rad_letzte: Array = []
var _bewegt_t := -100.0
var _udp: PacketPeerUDP = null
var _k := ""
var _n := 0
var _b := 0
var _neu := true                         # nach einem Unterbruch zählen gehaltene Tasten erst, wenn sie neu gedrückt werden
var _seit := {}                          # gedrückte Taste (Name) -> seit wann
var _fertig := {}                        # diese Tasten haben schon gewirkt (lang, oder die Kappe wurde bewegt)
var _stick := ""                         # was die Kappe im letzten Bild bewegt hat
var _koerper_sm := false                 # SHIFT hat «Körper verschieben» eingeschaltet
var sperre := false                      # ROT: Drehen gesperrt
var labor_ansicht := false               # im Labor mit MENU auf «Ansicht» gestellt
var bel                                  # spacemouse_belegung.gd
var bild                                 # spacemouse_bild.gd
var anzeige                              # spacemouse_anzeige.gd
var fenster                              # spacemouse_fenster.gd
var spiel                                # spacemouse_spiel.gd
var _tipp_t := -100.0
var _da_t := -100.0
var _retry_t := -100.0
var _kopf_t := -100.0
var _kopf_ax := 0
var _z_alt := ""
var _beendet := false
var _w := {}
var _ui_t := 0.0
var einr                                 # spacemouse_einrichten.gd
var _hinweis: PanelContainer = null
var _hinweis_l: Label
var _hinweis_bis := -100.0


static func uhr() -> float:
	return Time.get_ticks_msec() / 1000.0


func _ready() -> void:
	einr = Einrichten.new()
	einr.name = "einrichten"
	einr.main = main
	einr.sm = self
	add_child(einr)
	bel = Belegung.new()
	bel.main = main
	bel.sm = self
	spiel = Spiel.new()
	spiel.main = main
	spiel.sm = self
	fenster = Fenster.new()
	fenster.name = "belegung"
	fenster.main = main
	fenster.sm = self
	add_child(fenster)
	var cl := CanvasLayer.new()
	cl.layer = 69
	cl.add_to_group("spiel_bleibt")                            # Nr. sim-66: bleibt auch in den Geschichten (kit_abenteuer.gd, maggie_spiel.gd)
	add_child(cl)
	bild = Bild.new()
	bild.name = "spacemouse_bild"
	bild.sm = self
	bild.visible = false
	bild.add_to_group("ruhe_bleibt")                          # Nr. sim-60: erkunden_ruhe.gd blendete es als Figur alle 0,25 s für ein Bild aus
	cl.add_child(bild)
	anzeige = Anzeige.new()
	anzeige.name = "spacemouse_anzeige"
	anzeige.sm = self
	anzeige.visible = false
	var ca := CanvasLayer.new()
	ca.layer = 118                                             # über den Geschichten und dem Labor, unter dem Hinweis
	ca.add_to_group("spiel_bleibt")
	add_child(ca)
	ca.add_child(anzeige)


# ---- Hilfsprogramm --------------------------------------------------------------------------------------------------------
static func programm() -> Array:
	"""[Programm, [Argumente davor]], [] = nicht gefunden"""
	var env := OS.get_environment(ENV_PFAD)
	var win := OS.get_name() == "Windows"
	var ordner := OS.get_executable_path().get_base_dir()
	var cand: Array = [env] if env != "" else []
	cand.append(ordner.path_join("spacemouse/spacemouse.exe") if win else ordner.path_join("spacemouse.x86_64"))
	var res := ProjectSettings.globalize_path("res://beilagen/spacemouse/spacemouse.py")
	if not res.begins_with("res://"):
		cand.append(res)
	for s in cand:
		if str(s).is_absolute_path() and FileAccess.file_exists(s):
			return [("python" if win else "python3"), [s]] if str(s).get_extension() == "py" else [s, []]
	return []


func gewollt() -> bool:
	return not _beendet and (bool(main.sm_ansicht_an) or bool(main.sm_kopf_an))


func laeuft() -> bool:
	return pid > 0


func start() -> bool:
	var pr := programm()
	_retry_t = uhr() + 10.0
	if pr.is_empty():
		grund = "fehlt"
		return false
	_udp = PacketPeerUDP.new()
	if _udp.bind(0, "127.0.0.1") != OK:
		_udp = null
		grund = "start_fehler"
		return false
	_k = Crypto.new().generate_random_bytes(8).hex_encode()
	var args := PackedStringArray(pr[1])
	args.append_array(PackedStringArray(["--port", str(_udp.get_local_port()), "--schluessel", _k]))
	pid = OS.create_process(str(pr[0]), args, false)
	if pid <= 0:
		pid = -1
		_udp.close()
		_udp = null
		grund = "start_fehler"
		return false
	grund = "laeuft"
	_leeren()
	print("SpaceMouse: Hilfsprogramm gestartet")                # ohne Schlüssel
	return true


func _leeren() -> void:
	p = {}
	p_t = -100.0
	_n = 0
	_verloren()
	_z_alt = ""
	rad_n = 0
	rad_mit = 0
	rad_t = -100.0
	_rad_letzte = []
	_bewegt_t = -100.0


func stop(warum := "aus") -> void:
	"""um das Ende bitten, höchstens 1 s warten, sonst beenden"""
	var alt := pid
	pid = -1
	grund = warum
	if alt > 0:
		_sende("ende")
		var bis := uhr() + 1.0
		while OS.is_process_running(alt) and uhr() < bis:
			OS.delay_msec(20)
		if OS.is_process_running(alt):
			OS.kill(alt)
		print("SpaceMouse: Hilfsprogramm beendet")
	if _udp != null:
		_udp.close()
		_udp = null
	_k = ""
	_leeren()


func ende() -> void:
	"""der Simulator endet"""
	_beendet = true
	if laeuft():
		stop()


func _exit_tree() -> void:
	ende()


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_CLOSE_REQUEST:
		ende()


func _sende(op: String) -> void:
	if _udp != null and _udp.is_socket_connected():
		_udp.put_packet(JSON.stringify({"k": _k, "op": op}).to_utf8_buffer())


func _empfangen() -> void:
	while _udp != null and _udp.get_available_packet_count() > 0:
		var roh := _udp.get_packet()
		var js := JSON.new()
		if roh.size() > 2048 or js.parse(roh.get_string_from_utf8()) != OK:
			continue
		var d := norm(js.data)
		if d.is_empty() or str(js.data.get("k", "")) != _k or int(d["n"]) <= _n:
			continue
		if not _udp.is_socket_connected():
			_udp.connect_to_host("127.0.0.1", _udp.get_packet_port())
		_n = int(d["n"])
		p = d
		p_t = uhr()
		for i in range(6):
			if absf(float(d["a"][i])) > VOLL * 0.1:
				_bewegt_t = p_t
		if str(d["z"]) == "ok":
			_tasten(int(d["b"]))
		var z := str(d["z"])
		if z != _z_alt:
			_z_alt = z
			if z == "kein_zugriff":
				zeigen(warnung(), 6.0)
				einr.anbieten()


static func _zahl(v) -> int:
	return int(clampf(float(v), -4294967295.0, 4294967295.0)) if typeof(v) in [TYPE_INT, TYPE_FLOAT] else 0


static func norm(d) -> Dictionary:
	"""nur bekannte Felder mit dem richtigen Typ; {} = kein gültiges Paket"""
	if typeof(d) != TYPE_DICTIONARY or _zahl(d.get("v")) != 1 or not str(d.get("z", "")) in ["ok", "kein_geraet", "kein_zugriff", "fehler"]:
		return {}
	var o := {"n": _zahl(d.get("n")), "z": str(d["z"]), "b": _zahl(d.get("b")), "bg": _zahl(d.get("bg")), "rep": _zahl(d.get("rep")),
			"treiber": d["treiber"] if typeof(d.get("treiber")) == TYPE_BOOL else null, "arten": {}}
	for k in ["a", "mn", "mx"]:
		var L = d.get(k)
		if typeof(L) != TYPE_ARRAY or L.size() != 6:
			return {}
		o[k] = L.map(func(v): return clampi(_zahl(v), -32768, 32767))
	for k in ["id", "fw", "sys", "fassung", "fehler"]:
		o[k] = str(d.get(k, "")).left(120)
	if typeof(d.get("arten")) == TYPE_DICTIONARY:
		for k in d["arten"]:
			o["arten"][str(k).left(3)] = _zahl(d["arten"][k])
	return o


func frisch() -> bool:
	return laeuft() and not p.is_empty() and uhr() - p_t < FRISCH_S


func da() -> bool:
	return frisch() and str(p["z"]) == "ok"


# ---- was gilt gerade ------------------------------------------------------------------------------------------------------
func labor():
	"""das offene Roboter-Labor (ohne es zu erzeugen), sonst null"""
	var r = main.get("roboter_da")
	return r if r != null and is_instance_valid(r) and r.is_open() else null


func hoehlen_roboter():
	"""der Roboter in der Höhle, solange er gefahren oder gewählt wird, sonst null"""
	var ex = main.get("explore")
	var h = ex.get_node_or_null("hoehle_labor") if ex != null else null
	return h.robo if h != null and str(h.modus) != "" else null


func aktiv() -> String:
	"""ansicht | kopf | «» (beide aus, oder im Labor ohne «Ansicht»)"""
	if labor() != null or hoehlen_roboter() != null:
		return "ansicht" if main.sm_ansicht_an else ""
	var an := {"ansicht": bool(main.sm_ansicht_an), "kopf": bool(main.sm_kopf_an)}
	if an[modus]:
		return modus
	return "ansicht" if an["ansicht"] else ("kopf" if an["kopf"] else "")


func frei() -> bool:
	"""darf die SpaceMouse gerade etwas bewegen? (nicht in Spielen, Geschichten, Menüs und unter grossen Fenstern)"""
	if fenster.offen():
		return false
	if labor() != null:
		return true
	if spiel.figur() != null or spiel._rundgang():                   # als Figur unterwegs, Rundgang (Nr. sim-57)
		return false
	if main.patrol != null and str(main.patrol.edit) != "":         # die Route antippen: spacemouse_spiel.gd (Zeiger)
		return false
	if Person.why_not(main) != "" or main.spectate or (main.padmap != null and main.padmap.menu):
		return false
	if main.get("horror") != null and bool(main.horror.running):
		return false
	for k in ["replay", "tv"]:
		if main.get(k) != null and bool(main.get(k).on):
			return false
	if main.get("karte") != null and main.karte.visible:
		return false
	return main.get("ein_fenster") == null or main.ein_fenster.oben() == null


static func kurve(roh: float, tot: float) -> float:
	"""-1 … 1; in der Totzone 0, danach weich ab 0 und am Anschlag 1"""
	var v := clampf(roh / VOLL, -1.0, 1.0)
	tot = clampf(tot, 0.0, 0.9)
	return 0.0 if absf(v) <= tot else signf(v) * (absf(v) - tot) / (1.0 - tot)


func achsen(fuer: String) -> Dictionary:
	"""rechts, hoch, vor (schieben) · links, auf, (drehen, + = nach links / nach oben), mit Totzone und Umkehren dieser Funktion"""
	var o := {"rechts": 0.0, "hoch": 0.0, "vor": 0.0, "links": 0.0, "auf": 0.0}
	if not da():
		return o
	var tot: float = main.sm_ansicht_tot if fuer == "ansicht" else main.sm_kopf_tot
	var um: float = -1.0 if (main.sm_ansicht_um if fuer == "ansicht" else main.sm_kopf_um) else 1.0
	var a: Array = p["a"].map(func(v): return kurve(float(v), tot))
	# roh: x + rechts, y + zu dir, z + runter; drehen nach der Rechte-Hand-Regel: rx + = Vorderkante hoch, rz + = im Uhrzeigersinn
	return {"rechts": a[0], "vor": -a[1], "hoch": -a[2] * um, "auf": a[3] * um, "links": -a[5]}


# ---- Tasten ---------------------------------------------------------------------------------------------------------------
func _verloren() -> void:
	"""kein Gerät mehr oder nichts mehr gekommen: wie alle Tasten losgelassen, ohne dass eine wirkt"""
	_b = 0
	_seit = {}
	_fertig = {}
	_neu = true


func _tasten(b: int) -> void:
	if not _neu:
		for i in TASTEN:
			var n: String = TASTEN[i]
			if b & ~_b & (1 << i):
				_seit[n] = uhr()
				_fertig.erase(n)
				var war: bool = spiel.aktiv()
				_gedrueckt(n)
				if not war and spiel.aktiv():
					_fertig[n] = true                         # diese Taste hat das Menü geöffnet: sie gilt darin nicht nochmals
			elif _b & ~b & (1 << i) and _seit.has(n):
				var s: float = uhr() - _seit[n]
				_seit.erase(n)
				if not _fertig.has(n):
					_los(n, s)
	_neu = false
	_b = b


func haelt(n: String) -> bool:
	return _seit.has(n)


func _wartet(n: String) -> bool:
	"""wirkt diese Taste erst beim Loslassen? (sie hat auch «lang» oder ist zum Halten da)"""
	if spiel.aktiv():
		return n in ["MENU", "ROT"] or n in spiel.mit_lang()
	return n in HALTE or n == "MENU" or (bel.hat_lang(belegung(), n) and not bel.funktion(belegung(), n) in Belegung.HALTEN)


func _gedrueckt(n: String) -> void:
	if fenster.offen():
		fenster.waehle(n)                                     # «Eigene Belegung» ist offen: die Taste wählt nur ihren Platz
		_fertig[n] = true
	elif spiel.aktiv():
		spiel.gedrueckt(n)
	elif n == "ESC":
		if frei():
			_stopp()
	elif not _wartet(n) and frei():
		var f: String = bel.funktion(belegung(), n)
		if not f in Belegung.HALTEN:
			bel.tun(f)


func _los(n: String, s: float) -> void:
	if n == "MENU":
		if spiel.aktiv():
			spiel.pause()
		else:
			wechseln()
	elif n == "ROT" and spiel.aktiv():
		spiel.tippe(JOY_BUTTON_RIGHT_STICK)
	elif spiel.aktiv():
		if n in spiel.mit_lang():
			spiel.rolle_taste(n, false)
	elif _wartet(n) and frei() and (s < KURZ_S or not n in HALTE):
		bel.tun(bel.funktion(belegung(), n))


func _gehalten(dt: float) -> void:
	"""jedes Bild: lange gedrückt, und Funktionen, die wirken, solange die Taste gedrückt ist"""
	for n in _seit.keys():
		if _fertig.has(n):
			continue
		if spiel.aktiv() and not _wartet(n):
			continue                                      # spacemouse_spiel.gd liest die gehaltenen Tasten selbst
		if n in HALTE:
			if _bewegt_t > float(_seit[n]):
				_fertig[n] = true
		elif not _wartet(n):
			if n != "ESC" and frei():
				bel.halten(bel.funktion(belegung(), n), dt)
		elif uhr() - float(_seit[n]) >= LANG_S:
			_fertig[n] = true
			if n == "MENU":
				bild_weiter()
			elif spiel.aktiv() and n == "ROT":
				spiel.tippe(JOY_BUTTON_LEFT_STICK)              # ROT lang
			elif spiel.aktiv():
				spiel.rolle_taste(n, true)
			elif frei():
				bel.tun(bel.funktion(belegung(), n + "_lang"))


func bild_weiter() -> void:
	"""MENU lang: das Bild mit vier Tasten, mit allen, aus (Nr. sim-76)"""
	if not main.sm_bild_an:
		main.sm_bild_an = true
		main.sm_bild_alles = false
	elif not main.sm_bild_alles:
		main.sm_bild_alles = true
	else:
		main.sm_bild_an = false
	main._settings_dirty = true
	zeigen(T.t("Bild der SpaceMouse aus") if not main.sm_bild_an else (T.t("Bild der SpaceMouse: alle Tasten") if main.sm_bild_alles else T.t("Bild der SpaceMouse ein")), 2.0)


func _stopp() -> void:
	"""ESC, fest: im Labor Stopp, sonst Erkunden oder Flug beenden, sonst das Menü"""
	var l = labor()
	if l != null:
		if l.steu != null:
			l.steu.aktion("stopp")
	elif main.padmap != null and main.explore != null and (main.explore.on or main.explore.fly):
		main.padmap.do_sim("exit")
	elif main.padmap != null:
		main.padmap.set_menu(true)                              # nichts zu beenden: das Menü (Nr. sim-57)


func belegung() -> String:
	"""ansicht | laufroboter | fahrzeug | spiel"""
	if spiel.aktiv():
		return "spiel"
	var l = labor()
	if l == null or labor_ansicht:
		return "ansicht"
	return "fahrzeug" if l.fahrzeug() else "laufroboter"


func _stick_labor(l) -> String:
	"""Roboter-Labor (Nr. sim-67): die Kappe fährt ohne gehaltene Taste (schieben = fahren, drehen = lenken); ALT = umschauen,
	CTRL = Blick und Kamera-Arm (Vierbeiner Pro, sonst auch fahren), SHIFT = Körper; mit MENU auf «Ansicht»: alles die Ansicht"""
	var sehen := "ansicht" if main.sm_ansicht_an or main.sm_kopf_an else ""
	if haelt("ALT") or not main.sm_kopf_an:
		return sehen
	if haelt("CTRL"):
		return "blick" if l.pro() else "fahren"
	if haelt("SHIFT") and not l.fahrzeug():
		return "koerper"
	return sehen if labor_ansicht else "fahren"


func stick() -> String:
	"""was die Kappe gerade bewegt: ansicht | blick | nur_kopf | fahren | koerper | «» = nichts"""
	if not da() or not frei():
		return ""
	var l = labor()
	if l != null:
		return _stick_labor(l)
	var h = hoehlen_roboter()
	var was := aktiv()
	if haelt("ALT") and h == null:
		was = "nur_kopf"
	elif haelt("CTRL"):
		if h != null:
			was = "fahren" if h.get_parent() != null and str(main.explore.get_node("hoehle_labor").modus) == "fahren" else ""
		else:
			was = "fahren" if main.mover_on and not (main.explore != null and main.explore.person_on()) else ""
	elif was == "kopf":                                        # mit MENU auf «Fahren»: wie CTRL gehalten (Nr. sim-60)
		was = "fahren" if main.mover_on and not (main.explore != null and main.explore.person_on()) else ""
	else:
		return was
	return was if main.sm_kopf_an else ""


func stick_name() -> String:
	if spiel.aktiv():
		return spiel.stick_name()
	return {"ansicht": T.t("Ansicht"), "nur_kopf": T.t("Kopf und Stange"), "blick": T.t("Blick und Arm"),
			"fahren": T.t("Fahren"), "koerper": T.t("Körper")}.get(stick(), "–")


func _tipp() -> void:
	"""ALT, CTRL oder SHIFT gehalten und die Kappe bewegt, aber es geht gerade nicht: sagen, warum"""
	var l = labor()
	var shift: bool = haelt("SHIFT") and l == null and hoehlen_roboter() == null and stick() == "ansicht"   # draussen: die Ansicht geht weiter
	if (stick() != "" and not shift) or not frei() or uhr() - _bewegt_t > 0.1 or uhr() - _tipp_t < 4.0:
		return
	var t := ""
	if haelt("ALT") or haelt("CTRL") or haelt("SHIFT"):
		if not main.sm_kopf_an:
			t = T.t("Dafür zuerst «Kopf, Rover und Roboter steuern» einschalten (Mover › Controller › SpaceMouse).")
		elif haelt("ALT"):
			t = ""
		elif haelt("CTRL") and l == null and hoehlen_roboter() == null:
			t = T.t("Zum Fahren zuerst den Mover einschalten.") if not main.mover_on else ""
		elif shift:                                             # den Körper gibt es nur beim Laufroboter im Labor (Nr. sim-60)
			t = T.t("Zum Fahren CTRL halten.")
	elif aktiv() == "kopf" and not main.mover_on:
		t = T.t("Zum Fahren zuerst den Mover einschalten.")
	if t != "":
		_tipp_t = uhr()
		zeigen(t, 4.0)


func _wechsel_halten() -> void:
	"""CTRL oder SHIFT gedrückt oder losgelassen: Körper ein / aus, losgelassen bleibt stehen, was fährt"""
	var neu := stick()
	if neu == _stick:
		return
	var l = labor()
	if l != null and l.steu != null:
		if _stick == "fahren":
			l.steu.out = Vector3.ZERO                           # (sonst liefe die weiche Rampe den Gang gleich wieder an)
			if l.manual == Vector3.ZERO and l.bew.mode == "gang" and l.bew.goal == null:
				l.stop_all()                                   # (nicht, was mit einer Taste läuft, und keinen Sprung)
		elif _stick == "koerper" and _koerper_sm:
			l.steu.koerper_aus()
		if neu == "koerper":
			_koerper_sm = not l.steu.koerper
			if _koerper_sm:
				l.steu.koerper_an()
			elif l.steu.k_phase == "zurueck":                   # gleich wieder gedrückt: von vorn
				l.steu._k_ende()
				_koerper_sm = l.steu.koerper_an()
	_stick = neu


func name_von(m: String) -> String:
	return {"ansicht": T.t("Ansicht"), "kopf": T.t("Fahren"), "laufroboter": T.t("Laufroboter"), "fahrzeug": T.t("Fahrzeug"), "spiel": T.t("Spiel")}.get(m, T.t("aus"))


func wechseln() -> void:
	"""MENU kurz"""
	if labor() != null:
		labor_ansicht = not labor_ansicht
		zeigen("SpaceMouse: " + name_von(belegung()), 2.0)
		return
	if hoehlen_roboter() == null and main.sm_ansicht_an and main.sm_kopf_an:
		modus = "kopf" if modus == "ansicht" else "ansicht"
	zeigen("SpaceMouse: " + name_von(aktiv()), 2.0)


func zurueck() -> void:
	"""FIT: die Ansicht zurücksetzen"""
	var l = labor()
	if l != null:
		l.set_view("frei")
		l.yaw = -35.0
		l.pitch = 22.0
		l.dist = 3.2 if l.ist_gross(l.variante) else 1.9
		l.follow = true
		l._paint_toggles()
		return
	var ex = main.get("explore")
	if ex != null and ex.on and not ex.fly:
		var h = hoehlen_roboter()
		if h != null:
			h._cam_off = 0.0
			h._cam_dist = 0.0
		elif ex.person_on():
			ex.person.regie.hinter_figur()
		if ex.view == "top":                                  # von T
			ex.view = "chase"
			ex.queue_redraw()
		ex.orbit = 0.0
		ex.pitch = 0.5
		ex.dist = 6.0
		return
	main._view_preset("free")


# ---- bewegen --------------------------------------------------------------------------------------------------------------
func fahren() -> Vector2:
	"""(vorwärts, rechts drehen) für den Mover (rover_pad.gd), mit CTRL auch für den Roboter in der Höhle; als Figur: gehen"""
	if labor() == null and spiel.figur() != null:
		return spiel.gehen()
	var s := stick()
	if labor() != null or s != "fahren":
		return Vector2.ZERO
	var c := achsen("kopf")
	return (Vector2(c["vor"], clampf(c["rechts"] - c["links"], -1.0, 1.0)) * float(main.sm_kopf_tempo)).limit_length(1.0)


func roboter() -> Dictionary:
	"""für roboter_steuerung.gd tick(): {} oder r = (links, vor, nach links drehen), h = höher, n = Kopf runter (alles −1 … 1)"""
	var s := stick()
	if labor() == null or not s in ["fahren", "koerper"]:
		return {}
	var a := achsen("kopf")
	var k := float(main.sm_kopf_tempo)
	var r := (Vector3(-a["rechts"], a["vor"], a["links"]) * k).clamp(-Vector3.ONE, Vector3.ONE)
	if s == "fahren":
		return {"r": r}
	return {"r": r, "h": clampf(a["hoch"] * k, -1.0, 1.0), "n": clampf(-a["auf"] * k, -1.0, 1.0)}


func _blick(dt: float) -> void:
	"""ALT im Labor: der Blick des Vierbeiners Pro"""
	var l = labor()
	if l.pro_seiten == null or l.bew.arm == null:
		return
	var a := achsen("kopf")
	var v := Vector2(a["links"], a["auf"]) * float(main.sm_kopf_tempo)
	if v != Vector2.ZERO:
		l.pro_seiten.blicken(l.bew.arm, v, dt, false)


func _stange(dt: float) -> void:
	"""ALT: Hochziehen / Runterdrücken = Stange mit dem Kamerakopf, im Labor der Kamera-Arm"""
	var h: float = achsen("kopf")["hoch"]
	if absf(h) > STANGE_AB:
		bel.stange(signf(h) * (absf(h) - STANGE_AB) / (1.0 - STANGE_AB) * float(main.sm_kopf_tempo) * dt)


func _ansicht(dt: float) -> void:
	var a := achsen("ansicht")
	var schub := Vector3(a["rechts"], a["hoch"], -a["vor"])
	var dreh := Vector2(a["links"], a["auf"]) if not sperre else Vector2.ZERO
	if schub == Vector3.ZERO and dreh == Vector2.ZERO:
		return
	var k: float = clampf(float(main.sm_ansicht_tempo), 0.1, 3.0) * dt
	var l = labor()
	if l != null:
		if l.view == "roboter" or l.cam == null:
			return
		if l.view == "frei":
			l.yaw += dreh.x * 100.0 * k
			l.pitch = clampf(l.pitch - dreh.y * 70.0 * k, -5.0, 88.0)
		if schub != Vector3.ZERO:                            # wie mit zwei Fingern: verschieben, vor / zurück = näher / weiter
			var b: Basis = l.cam.global_transform.basis
			l.target += (b.x * schub.x + b.y * schub.y) * l.dist * l.model.g * 0.9 * k
			if l.view == "oben":
				l.target.y = maxf(l.target.y, 0.0)
			l.dist = clampf(l.dist * exp(schub.z * 1.5 * k), 0.3, 25.0)
			if l.follow:
				l.follow = false
				l._paint_toggles()
		return
	var ex = main.get("explore")
	if ex != null and ex.on and not ex.fly:                    # um Mover, Figur oder Höhlen-Roboter kreisen
		ex.orbit += dreh.x * 2.2 * k
		ex.pitch = clampf(ex.pitch - dreh.y * 1.2 * k, 0.05, 1.3)
		ex.dist = clampf(ex.dist + schub.z * 8.0 * k, 2.5, 30.0)
		return
	if main.fly_tw != null:
		main.fly_tw.kill()
	if main.view_mode != 0:
		main.set_view(0)
	main.follow = false
	var cam: Camera3D = main.view_cam
	var r := cam.rotation
	cam.rotation = Vector3(clampf(r.x + dreh.y * 1.2 * k, -1.5, 1.5), r.y + dreh.x * 1.8 * k, 0.0)
	cam.global_position += cam.global_transform.basis * schub * clampf(float(ex.fly_speed if ex != null and ex.fly else main.fly_speed), 2.0, 60.0) * k
	if ex == null or not ex.fly:
		main._keep_above()


func _kopf() -> void:
	"""wie der Kopf-Stick des Controllers (padmap.gd): kleine Schritte, abwechselnd seitlich und hoch / runter"""
	var a := achsen("kopf")
	var v := Vector2(-a["links"], a["auf"]) * clampf(float(main.sm_kopf_tempo), 0.1, 3.0)
	var t := uhr()
	if v == Vector2.ZERO or t - _kopf_t < 0.12:
		return
	_kopf_t = t
	_kopf_ax = 1 - _kopf_ax if v.x != 0.0 and v.y != 0.0 else (0 if v.x != 0.0 else 1)
	if _kopf_ax == 0:
		main.mw_look("right" if v.x > 0.0 else "left", 0.6 + 2.0 * minf(absf(v.x), 2.5))
	else:
		main.mw_look("up" if v.y > 0.0 else "down", 0.6 + 2.0 * minf(absf(v.y), 2.5))


func _process(dt: float) -> void:
	var t := uhr()
	if not gewollt():
		if laeuft():
			stop()
		grund = "aus"
	elif not laeuft():
		if t >= _retry_t:
			start()
	elif not OS.is_process_running(pid):
		pid = -1
		stop("beendet")
		_retry_t = t + 5.0
	if laeuft():
		_empfangen()
		if t - _da_t >= 1.0:
			_da_t = t
			_sende("da")
		if not da():
			_verloren()
		if labor() == null:
			labor_ansicht = false
		_gehalten(minf(dt, 0.1))
		_tipp()
		match stick():
			"ansicht":
				_ansicht(minf(dt, 0.1))
			"nur_kopf":
				_kopf()
				_stange(minf(dt, 0.1))
			"blick":
				_blick(minf(dt, 0.1))
				_stange(minf(dt, 0.1))
	spiel.tick(minf(dt, 0.1))
	_wechsel_halten()
	bild.zeigen_ob(main.sm_bild_an and not spiel.film() and da() and (frei() or spiel.aktiv()))
	anzeige.auffrischen(not spiel.film() and da() and not fenster.offen())
	if _hinweis != null and _hinweis.visible:
		_hinweis.reset_size()                                 # die Höhe steht erst fest, wenn der Text umgebrochen ist
		if t > _hinweis_bis:
			_hinweis.visible = false
	_ui_t -= dt
	if _ui_t <= 0.0:
		_ui_t = 0.15
		_malen()


func _input(ev: InputEvent) -> void:
	if da() and ev is InputEventMouseButton and ev.pressed and ev.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN,
			MOUSE_BUTTON_WHEEL_LEFT, MOUSE_BUTTON_WHEEL_RIGHT]:
		rad_n += 1
		var t := uhr()
		if t - _bewegt_t > RAD_FENSTER_S:
			return
		rad_mit += 1
		_rad_letzte = _rad_letzte.filter(func(x): return t - x < 3.0)
		_rad_letzte.append(t)
		if _rad_letzte.size() >= RAD_ANZAHL:
			var neu := t - rad_t > 60.0
			rad_t = t
			if neu:
				zeigen(warnung(), 6.0)


func ist_joypad(dev: int) -> bool:
	"""zeigt Godot die SpaceMouse selbst auch als Controller? Dann zählt sie dort nie mit, auch wenn beide Funktionen aus sind (pads.gd)"""
	return Pads.ist_spacemouse(dev)


static func ist_guid(g: String) -> bool:
	return GUID in g.to_lower()


# ---- Anzeige --------------------------------------------------------------------------------------------------------------
func zeigen(text: String, s: float) -> void:
	"""kurz oben in der Mitte, auch über dem Roboter-Labor"""
	if text == "":
		return
	if _hinweis == null:
		var cl := CanvasLayer.new()
		cl.layer = 119                                         # (Nr. sim-66: auch über den Geschichten, sonst sähe man «Bild ein / aus» dort nicht)
		cl.add_to_group("spiel_bleibt")
		add_child(cl)
		_hinweis = PanelContainer.new()
		_hinweis.set_meta("nur_fenster", true)                 # nicht im Bild der Live-Seite von MoveEye (padview.gd rein())
		_hinweis.name = "spacemouse_hinweis"
		_hinweis.theme = UI.theme()
		_hinweis.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_hinweis.add_to_group("ruhe_bleibt")                   # wie das Bild der Maus: als Figur sonst alle 0,25 s kurz weg
		_hinweis.set_meta("waechter_aus", true)                # geht von selbst wieder weg, braucht kein ✕ (fenster_waechter.gd)
		var sb := StyleBoxFlat.new()
		sb.bg_color = Color(0.05, 0.07, 0.09, 0.9)
		sb.set_corner_radius_all(10)
		sb.set_content_margin_all(12)
		_hinweis.add_theme_stylebox_override("panel", sb)
		_hinweis_l = Label.new()
		_hinweis_l.add_theme_color_override("font_color", Color.WHITE)
		_hinweis_l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		_hinweis_l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		_hinweis.add_child(_hinweis_l)
		cl.add_child(_hinweis)
	_hinweis_l.text = text
	var vw: float = get_viewport().get_visible_rect().size.x
	if labor() == null and main.ui_root != null and main.ui_root.visible and vw - main.ui_root.size.x > 480.0:
		vw -= main.ui_root.size.x                             # Mitte der Ansicht, neben dem Bedienfeld
	var b := minf(vw - 24.0, 260.0 if text.length() < 40 else 460.0)
	_hinweis_l.custom_minimum_size = Vector2(b - 24.0, 0)
	_hinweis.reset_size()
	_hinweis.position = Vector2((vw - b) * 0.5, maxf(64.0, anzeige.position.y + anzeige.size.y + 8.0 if anzeige.visible else 0.0))
	_hinweis.visible = true
	_hinweis_bis = uhr() + s


func zeile() -> String:
	"""die Zeile «Gerät erkannt»"""
	if not gewollt():
		return T.t("Aus: Schalte oben eine Funktion ein.")
	match grund:
		"fehlt":
			return T.t("Das Hilfsprogramm für die SpaceMouse fehlt im Simulator-Ordner.")
		"start_fehler", "beendet":
			return T.t("Das Hilfsprogramm startet nicht, neuer Versuch folgt.")
	if not frisch():
		return T.t("Hilfsprogramm startet …")
	if str(p["z"]) == "kein_geraet":
		return T.t("Keine SpaceMouse Pro gefunden. Bitte mit dem USB-Kabel anschliessen.")
	return T.t("Gerät erkannt: %s", ["SpaceMouse Pro (%s)" % p["id"]])


func werte() -> String:
	if not da():
		return ""
	var a: Array = p["a"]
	return "%s  X %d · Y %d · Z %d\n%s  X %d · Y %d · Z %d\n%s %s\n%s" % [T.t("Schieben"), a[0], a[1], a[2], T.t("Drehen"), a[3], a[4], a[5],
			T.t("Tasten:"), tasten_text(int(p["b"])), T.t("Aktiv: %s", [name_von(aktiv()) if stick() in ["", aktiv()] else stick_name()])]


static func tasten_text(b: int) -> String:
	var o := PackedStringArray()
	for i in range(32):
		if b & (1 << i):
			o.append(str(TASTEN.get(i, "#%d" % i)))
	return ", ".join(o) if not o.is_empty() else "–"


func warnung() -> String:
	if not frisch():
		return ""
	var z := PackedStringArray()
	if str(p["z"]) == "kein_zugriff":
		if not einr.linux:
			z.append(T.t("Die SpaceMouse ist da, lässt sich aber nicht öffnen. Ein anderes Programm hält sie fest: den Treiber von 3Dconnexion beenden und die SpaceMouse neu einstecken."))
		else:
			z.append(einr.warnung())
	elif str(p["z"]) == "ok" and int(p["rep"]) == 0:
		if p["treiber"] == true:
			z.append(T.t("Bitte Kappe bewegen. Bleibt alles auf 0, blockiert der Treiber.") + " " + T.t("Abhilfe: den Treiber von 3Dconnexion beenden (Task-Manager, Programme mit «3Dx» am Anfang), dann die SpaceMouse neu einstecken."))
		else:
			z.append(T.t("Bitte Kappe bewegen."))
	if str(p["z"]) == "ok" and einr.warnung() != "":
		z.append(einr.warnung())
	if uhr() - rad_t < 60.0:
		z.append(T.t("Das Mausrad meldet sich gleichzeitig mit der Kappe. Das macht der Treiber von 3Dconnexion: dort das Mausrad für dieses Programm ausschalten oder den Treiber beenden."))
	return "\n".join(z)


func kopie() -> String:
	"""der Text von «Werte kopieren»: keine Namen, kein Rechnername, kein Schlüssel; immer deutsch, er geht an die Entwicklung"""
	var z := PackedStringArray(["SpaceMouse " + str(main.VERSION)])
	z.append("Stand=%s Zustand=%s Aktiv=%s" % [grund, str(p.get("z", "-")), aktiv() if aktiv() != "" else "-"])
	if not p.is_empty():
		z.append("ID=%s FW=%s" % [p["id"], p["fw"]])
		var n := ["X", "Y", "Z", "RX", "RY", "RZ"]
		for i in range(6):
			z.append("%s=%d min=%d max=%d" % [n[i], p["a"][i], p["mn"][i], p["mx"][i]])
		z.append("T=%s T_alle=%s" % [tasten_text(int(p["b"])), tasten_text(int(p["bg"]))])
		z.append("3Dx=%s" % {true: "ja", false: "nein"}.get(p["treiber"], "?"))
		z.append("Pakete=%d Arten=%s" % [int(p["rep"]), JSON.stringify(p["arten"])])
		z.append("Hilfe=%s OS=%s Fehler=%s" % [p["fassung"], p["sys"], p["fehler"] if str(p["fehler"]) != "" else "-"])
	if einr.linux:
		z.append("Regel=%s pkexec=%s" % [einr.stand() if einr.stand() != "" else "keine", "ja" if FileAccess.file_exists(einr.pkexec) else "nein"])
	z.append("Rad=%d Rad_mit_Kappe=%d" % [rad_n, rad_mit])
	return "\n".join(z)


func build(box: VBoxContainer) -> void:
	"""unter die Regler der Gruppe «SpaceMouse» (main_menues.gd)"""
	_w["zeile"] = UI.small("", UI.farbe("txt"))
	_w["werte"] = UI.small("")
	_w["warnung"] = UI.small("", UI.ORG)
	for k in ["zeile", "werte", "warnung"]:
		_w[k].name = "sm_" + k
		box.add_child(_w[k])
	var e := Button.new()
	e.name = "sm_einrichten"
	e.text = T.t("SpaceMouse einrichten")
	e.tooltip_text = T.t("Gibt dem Simulator das Leserecht für die SpaceMouse. Linux fragt dafür nach dem Passwort.")
	e.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	e.visible = false
	e.pressed.connect(func(): einr.fragen())
	box.add_child(e)
	_w["einrichten"] = e
	var g := Button.new()
	g.name = "sm_belegung"
	g.text = T.t("Eigene Belegung")
	g.tooltip_text = T.t("Was jede Taste der SpaceMouse tut")
	g.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	g.pressed.connect(func(): fenster.open())
	box.add_child(g)
	_w["belegung"] = g
	var b := Button.new()
	b.name = "sm_kopieren"
	b.text = T.t("Werte kopieren")
	b.tooltip_text = T.t("Kopiert die Werte als Text, ohne Namen. Klemmt etwas, diesen Text schicken.")
	b.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	b.pressed.connect(func():
		DisplayServer.clipboard_set(kopie())
		b.text = T.t("Kopiert")
		get_tree().create_timer(1.5).timeout.connect(func():
			if is_instance_valid(b):
				b.text = T.t("Werte kopieren")))
	box.add_child(b)
	_w["knopf"] = b
	_malen(true)


func _malen(immer := false) -> void:
	if not _w.has("zeile") or not is_instance_valid(_w["zeile"]) or not (immer or (_w["zeile"].get_parent() as Control).is_visible_in_tree()):
		return
	for e in [["zeile", zeile()], ["werte", werte()], ["warnung", warnung()]]:
		var l: Label = _w[e[0]]
		if l.text != e[1]:
			l.text = e[1]
		if l.visible != (e[1] != ""):
			l.visible = e[1] != ""
	var n: bool = einr != null and einr.noetig()
	if _w["einrichten"].visible != n:
		_w["einrichten"].visible = n
