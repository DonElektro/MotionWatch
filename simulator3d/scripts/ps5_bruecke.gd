extends Node
## PS5-Brücke (Besitzer 19.12.2026, Vertrag docs/PS5_Bruecke_Schnittstelle.md): das Live-Bild eines PS5-Spiels (Remote Play mit
## chiaki-ng) als Kopfkamera für MoveEye, die Eingaben des Controllers von MoveEye zurück an die PS5.
##   * Die Brücke ist eine Beilage (simulator3d/beilagen/ps5_bruecke/, ps5_bruecke.exe; zum Entwickeln ps5_bruecke.py mit python3).
##     Linux (Sim 3.110.0): ps5_bruecke.x86_64 oben im Simulator-Ordner, gleiche Schnittstelle, Pad "kein_uinput" ohne Rechte.
##     Dieser Teil startet / stoppt sie: automatisch AN, sobald MoveEye verbunden ist UND die Einstellung «PS5-Brücke» an ist;
##     AUS, wenn die Verbindung weg ist, die Einstellung aus geht oder der Simulator endet (POST /ende, sonst Prozess beenden).
##     Start: --port-bild 8772 --port-steuer 8771 --schluessel <16 hex> --breite --hoehe --fps --fenster "<Titel>" (Vertrag 1).
##     Der Schlüssel ist bei jedem Start neu (Zufall), steht nie in einer Datei, nie im Protokoll, nur im Speicher.
##   * /status etwa 1 × pro Sekunde (Zustand auf der Karte), /frame.jpg so oft wie die gewählten fps, nur solange MoveEye die
##     Kopfkamera holt; Auflösung / fps ändern = POST /einstellungen (ohne Neustart), anderer Fenstertitel = Neustart.
##   * world_reply «ps5» (Vertrag 3, main.gd world_reply): {an, bereit, port, k, fenster, fps} - nur an das führende MoveEye
##     (net.gd: ein MoveEye, das nur zuschaut, und Gerät 2 bekommen {"an": false}).
##   * «Bild von der PS5» (Vertrag 4): net.gd liefert für sim:0 (Kopfkamera) das neueste Bild der Brücke statt der 3D-Welt;
##     Weitwinkel und Wärmebild bleiben 3D. Ohne frisches Brückenbild (älter als 3 s): wie bisher die 3D-Welt.
##   * Karte «PS5-Brücke» im Bedienfeld (main_menues.gd), Einstellungen in user://ps5_bruecke.json (ohne Schlüssel).
##   * Linux (Sim 3.111.0): Knopf «chiaki-ng installieren» / «chiaki-ng starten» und «Controller-Recht» (udev-Regel) - unten.
## Test: werkzeuge/ps5_bruecke_test.gd (Attrappe der Brücke über MWSIM_PS5_BRUECKE).

const T = preload("res://scripts/i18n.gd")
const UI = preload("res://scripts/ui_style.gd")
const FILE := "user://ps5_bruecke.json"
const AUFL := [[854, 480], [1280, 720], [1920, 1080]]
const FPS_WAHL := [5, 10, 15, 30]
const PORT_BILD := 8772
const PORT_STEUER := 8771
const ENV_PFAD := "MWSIM_PS5_BRUECKE"     # Tests: ein anderes Programm statt der Brücke (ganzer Pfad; .py = mit python3)
const BILD_FRISCH_S := 3.0               # so lange gilt das letzte Bild der Brücke (sonst wieder die 3D-Welt)
const MAX_BILD := 8 * 1024 * 1024
const FENSTER_STD := "chiaki"

var main
var port_bild := PORT_BILD
var port_steuer := PORT_STEUER

# Einstellungen (gespeichert)
var an := false                          # ab Werk aus
var bild := true                         # «Bild von der PS5», ab Werk an
var breite := 1280                       # ab Werk 1280 × 720
var hoehe := 720
var fps := 10                            # ab Werk 10
var fenster := FENSTER_STD               # Titel des chiaki-ng-Fensters (ab Werk «chiaki»)

# Lauf
var pid := -1
var _k := ""                             # Schlüssel dieses Starts - nur im Speicher
var grund := "inaktiv"                       # inaktiv | warten | laeuft | fehlt | start_fehler | beendet
var status := {}                         # die letzte gültige Antwort von /status
var status_t := -100.0
var jpg := PackedByteArray()             # das neueste Bild der Brücke
var jpg_t := -100.0
var bild_no := 0
var _start_t := -100.0
var _retry_t := -100.0
var _poll_t := -100.0
var _bild_holen_t := -100.0
var _kill_pid := -1
var _kill_t := 0.0
var _einst_offen := false
var _h_status: HTTPRequest
var _h_bild: HTTPRequest
var _h_post: HTTPRequest
var _ende_gesendet := false
var _beendet := false                    # der Simulator endet (ende()): kein neuer Start

# Karte
var body: VBoxContainer = null
var _w := {}
var _zust_t := 0.0


static func uhr() -> float:
	return Time.get_ticks_msec() / 1000.0


func _ready() -> void:
	_lade()
	_h_status = _http(2.0)
	_h_status.request_completed.connect(_status_da)
	_h_bild = _http(2.0)
	_h_bild.body_size_limit = MAX_BILD
	_h_bild.request_completed.connect(_bild_da)
	_h_post = _http(2.0)
	_h_post.request_completed.connect(func(_r, _c, _h, _b): _post_fertig())


func _http(timeout: float) -> HTTPRequest:
	var h := HTTPRequest.new()
	h.timeout = timeout
	h.use_threads = false
	add_child(h)
	return h


# ---- Einstellungen ------------------------------------------------------------------------------------------------------
func _lade() -> void:
	if not FileAccess.file_exists(FILE):
		return
	var d = JSON.parse_string(FileAccess.get_file_as_string(FILE))
	if typeof(d) != TYPE_DICTIONARY:
		return
	an = typeof(d.get("an")) == TYPE_BOOL and d["an"]
	bild = not (typeof(d.get("bild")) == TYPE_BOOL and not d["bild"])
	var a := aufl_index(_zahl(d.get("breite"), 1280), _zahl(d.get("hoehe"), 720))
	breite = AUFL[a][0]
	hoehe = AUFL[a][1]
	var f := _zahl(d.get("fps"), 10)
	fps = f if f in FPS_WAHL else 10
	fenster = norm_fenster(str(d.get("fenster", FENSTER_STD)) if typeof(d.get("fenster")) == TYPE_STRING else FENSTER_STD)


func speichern() -> void:
	var f := FileAccess.open(FILE, FileAccess.WRITE)
	if f != null:
		f.store_string(JSON.stringify({"an": an, "bild": bild, "breite": breite, "hoehe": hoehe, "fps": fps, "fenster": fenster}, " "))


static func _zahl(v, d: int) -> int:
	return int(v) if typeof(v) in [TYPE_INT, TYPE_FLOAT] else d


static func aufl_index(b: int, h: int) -> int:
	for i in range(AUFL.size()):
		if AUFL[i][0] == b and AUFL[i][1] == h:
			return i
	return 1


static func norm_fenster(t: String) -> String:
	"""der Fenstertitel: ohne Steuerzeichen und Anführungszeichen, höchstens 64 Zeichen, leer = «chiaki»"""
	var out := ""
	for ch in t.strip_edges():
		if ch.unicode_at(0) >= 32 and ch != "\"":
			out += ch
	out = out.strip_edges().left(64)
	return out if out != "" else FENSTER_STD


func set_an(on: bool) -> void:
	if on == an:
		return
	an = on
	speichern()
	if not an:
		stop("inaktiv")
	_tick_zustand()


func set_bild(on: bool) -> void:
	bild = on
	speichern()


func set_aufl(i: int) -> void:
	i = clampi(i, 0, AUFL.size() - 1)
	breite = AUFL[i][0]
	hoehe = AUFL[i][1]
	speichern()
	_einst_senden()


func set_fps(f: int) -> void:
	fps = f if f in FPS_WAHL else 10
	speichern()
	_einst_senden()


func set_fenster(t: String) -> void:
	var n := norm_fenster(t)
	if n == fenster:
		return
	fenster = n
	speichern()
	if laeuft():                                     # der Titel geht nur beim Start mit: neu starten
		stop("warten", true)


# ---- Starten / Stoppen ----------------------------------------------------------------------------------------------------
func verbunden() -> bool:
	if main == null:
		return false
	if main.has_method("connected"):
		return bool(main.connected())
	return false


func gewollt() -> bool:
	return an and not _beendet and verbunden() and not OS.has_feature("web")


func laeuft() -> bool:
	return pid > 0


func bereit() -> bool:
	"""die Brücke antwortet (letztes /status höchstens 3 s alt und ok)"""
	return laeuft() and uhr() - status_t < 3.0 and bool(status.get("ok", false))


static func programm() -> Array:
	"""[Programm, [Argumente davor]] - die Brücke neben dem Simulator oder im Projekt; [] = nicht gefunden"""
	var env := OS.get_environment(ENV_PFAD)
	var cand: Array = []
	if env != "":
		cand.append(env)
	var exe_dir := OS.get_executable_path().get_base_dir()
	cand.append(exe_dir.path_join("ps5_bruecke").path_join("ps5_bruecke.exe"))
	cand.append(exe_dir.path_join("ps5_bruecke.exe"))
	cand.append(exe_dir.path_join("beilagen").path_join("ps5_bruecke").path_join("ps5_bruecke.exe"))
	if OS.get_name() != "Windows":                   # Linux-Fassung (Sim 3.110.0): oben im Ordner (moveeye-hp-update spielt nur dort ein)
		cand.append(exe_dir.path_join("ps5_bruecke.x86_64"))
		cand.append(exe_dir.path_join("ps5_bruecke").path_join("ps5_bruecke"))
	var res := ProjectSettings.globalize_path("res://beilagen/ps5_bruecke")
	if not res.begins_with("res://"):
		cand.append(res.path_join("ps5_bruecke.exe"))
		cand.append(res.path_join("ps5_bruecke.py"))
	for p in cand:
		var s := str(p)
		if not s.is_absolute_path() or not FileAccess.file_exists(s):
			continue
		if s.get_extension().to_lower() == "exe":
			if OS.get_name() != "Windows" and s != env:
				continue                                 # eine .exe nur unter Windows (eine Attrappe für Tests darf alles)
			return [s, []]
		if s.get_extension().to_lower() == "py":
			return ["python" if OS.get_name() == "Windows" else "python3", [s]]
		return [s, []]
	return []


static func neuer_schluessel() -> String:
	return Crypto.new().generate_random_bytes(8).hex_encode()     # 16 hex, Zufall


func start_args() -> PackedStringArray:
	return PackedStringArray(["--port-bild", str(port_bild), "--port-steuer", str(port_steuer), "--schluessel", _k,
			"--breite", str(breite), "--hoehe", str(hoehe), "--fps", str(fps), "--fenster", fenster])


func start() -> bool:
	if laeuft():
		return true
	_kill_jetzt()                                    # eine eben gestoppte Brücke muss den Port erst freigeben
	var p := programm()
	if p.is_empty():
		grund = "fehlt"
		_retry_t = uhr() + 10.0
		return false
	if _post_sofort("/ende", 0.3):                   # eine alte Brücke (Absturz des Simulators) hält noch den Port
		OS.delay_msec(300)
	_k = neuer_schluessel()
	var args := PackedStringArray(p[1])
	args.append_array(start_args())
	var n := OS.create_process(str(p[0]), args, false)
	if n <= 0:
		_k = ""
		grund = "start_fehler"
		_retry_t = uhr() + 10.0
		print("PS5-Brücke: startet nicht (%s)" % str(p[0]).get_file())
		return false
	pid = n
	grund = "laeuft"
	_start_t = uhr()
	_ende_gesendet = false
	status = {}
	status_t = -100.0
	jpg = PackedByteArray()
	jpg_t = -100.0
	print("PS5-Brücke gestartet (pid %d, %d × %d, %d fps, Fenster «%s»)" % [pid, breite, hoehe, fps, fenster])   # ohne Schlüssel
	return true


func stop(warum := "inaktiv", sofort := false) -> void:
	"""POST /ende; läuft sie nach 2 s noch, wird sie beendet (sofort: jetzt warten, z. B. vor einem Neustart)"""
	var alt := pid
	if alt > 0:
		_kill_jetzt()
		print("PS5-Brücke gestoppt (%s)" % warum)
		if sofort:
			_post_sofort("/ende", 0.5)
			_warte_ende(alt, 1.5)
		else:
			_post_async("/ende", {})
			_kill_pid = alt
			_kill_t = uhr() + 2.0
	pid = -1
	_k = ""
	grund = warum
	status = {}
	status_t = -100.0
	jpg = PackedByteArray()
	jpg_t = -100.0
	_einst_offen = false


func _kill_jetzt() -> void:
	if _kill_pid > 0:
		_warte_ende(_kill_pid, maxf(0.0, _kill_t - uhr()))
		_kill_pid = -1


static func _warte_ende(p: int, s: float) -> void:
	var bis := uhr() + s
	while OS.is_process_running(p) and uhr() < bis:
		OS.delay_msec(50)
	if OS.is_process_running(p):
		OS.kill(p)


func ende() -> void:
	"""der Simulator endet: Brücke sauber beenden (gibt den virtuellen Controller frei), sonst Prozess beenden"""
	if _ende_gesendet:
		return
	_ende_gesendet = true
	_beendet = true                                  # danach nie wieder starten
	_kill_jetzt()
	if pid > 0:
		var p := pid
		pid = -1
		_k = ""
		_post_sofort("/ende", 0.5)
		_warte_ende(p, 1.0)
		print("PS5-Brücke beendet (Simulator endet)")


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_CLOSE_REQUEST or what == NOTIFICATION_PREDELETE:
		ende()


func _exit_tree() -> void:
	ende()


# ---- HTTP zur Brücke (nur 127.0.0.1) ------------------------------------------------------------------------------------------
func _url(pfad: String) -> String:
	return "http://127.0.0.1:%d%s" % [port_bild, pfad]


func _post_async(pfad: String, d: Dictionary) -> void:
	if _h_post == null:
		return
	if _h_post.get_http_client_status() != HTTPClient.STATUS_DISCONNECTED:
		_h_post.cancel_request()
	_h_post.request(_url(pfad), PackedStringArray(["Content-Type: application/json"]), HTTPClient.METHOD_POST, JSON.stringify(d))


func _post_fertig() -> void:
	if _einst_offen and laeuft():
		_einst_offen = false
		_einst_senden()


func _einst_senden() -> void:
	if not laeuft():
		return
	if _h_post != null and _h_post.get_http_client_status() != HTTPClient.STATUS_DISCONNECTED:
		_einst_offen = true                          # nach der laufenden Anfrage
		return
	_post_async("/einstellungen", {"breite": breite, "hoehe": hoehe, "fps": fps})


func _post_sofort(pfad: String, s: float) -> bool:
	"""ein POST, der wartet (höchstens s Sekunden): true = die Brücke hat die Verbindung angenommen"""
	var tcp := StreamPeerTCP.new()
	if tcp.connect_to_host("127.0.0.1", port_bild) != OK:
		return false
	var bis := uhr() + s
	while uhr() < bis:
		tcp.poll()
		var st := tcp.get_status()
		if st == StreamPeerTCP.STATUS_CONNECTED:
			break
		if st == StreamPeerTCP.STATUS_ERROR or st == StreamPeerTCP.STATUS_NONE:
			return false
		OS.delay_msec(10)
	if tcp.get_status() != StreamPeerTCP.STATUS_CONNECTED:
		tcp.disconnect_from_host()
		return false
	tcp.put_data(("POST %s HTTP/1.1\r\nHost: 127.0.0.1:%d\r\nContent-Type: application/json\r\nContent-Length: 2\r\nConnection: close\r\n\r\n{}" % [pfad, port_bild]).to_utf8_buffer())
	while uhr() < bis:                               # kurz auf die Antwort warten (dann ist /ende angekommen)
		tcp.poll()
		if tcp.get_status() != StreamPeerTCP.STATUS_CONNECTED or tcp.get_available_bytes() > 0:
			break
		OS.delay_msec(10)
	tcp.disconnect_from_host()
	return true


func _status_da(result: int, code: int, _h: PackedStringArray, b: PackedByteArray) -> void:
	if result != HTTPRequest.RESULT_SUCCESS or code != 200 or not laeuft():
		return
	var js := JSON.new()
	if js.parse(b.get_string_from_utf8()) != OK or typeof(js.data) != TYPE_DICTIONARY:
		return
	status = norm_status(js.data)
	status_t = uhr()


static func norm_status(d: Dictionary) -> Dictionary:
	"""nur bekannte Felder mit dem richtigen Typ (Vertrag 1, GET /status)"""
	var st = d.get("steuer", {})
	st = st if typeof(st) == TYPE_DICTIONARY else {}
	var pad := str(st.get("pad", "aus"))
	var bl = d.get("bild", [])
	var bild_wh: Array = [_zahl(bl[0], 0), _zahl(bl[1], 0)] if typeof(bl) == TYPE_ARRAY and bl.size() == 2 else [0, 0]
	return {"ok": typeof(d.get("ok")) == TYPE_BOOL and d["ok"], "fenster": typeof(d.get("fenster")) == TYPE_BOOL and d["fenster"],
			"fps": clampf(float(d.get("fps", 0.0)) if typeof(d.get("fps")) in [TYPE_INT, TYPE_FLOAT] else 0.0, 0.0, 240.0),
			"bild": bild_wh,
			"pakete": maxi(0, int(st.get("pakete", 0)) if typeof(st.get("pakete")) in [TYPE_INT, TYPE_FLOAT] else 0),
			"letztes_ms": int(st.get("letztes_ms", -1)) if typeof(st.get("letztes_ms")) in [TYPE_INT, TYPE_FLOAT] else -1,
			"pad": pad if pad in ["ok", "kein_vigem", "kein_uinput", "aus"] else "aus",
			"fehler": str(d.get("fehler", "")).left(160) if typeof(d.get("fehler")) == TYPE_STRING else ""}


func _bild_da(result: int, code: int, _h: PackedStringArray, b: PackedByteArray) -> void:
	if result != HTTPRequest.RESULT_SUCCESS or code != 200 or not laeuft():
		return
	if b.size() < 4 or b[0] != 0xFF or b[1] != 0xD8:                # nur JPEG
		return
	jpg = b
	jpg_t = uhr()
	bild_no += 1


# ---- jede Sekunde / jedes Bild ------------------------------------------------------------------------------------------
func bild_bedarf() -> bool:
	"""MoveEye holt die Kopfkamera (Strom offen oder Einzelbild in den letzten 3 s)"""
	if main == null:
		return false
	var n = main.get("net")
	if n != null and n.has_method("stream_demand") and (n.stream_demand() as Dictionary).has(0):
		return true
	var sw = main.get("snap_want")
	return typeof(sw) == TYPE_ARRAY and sw.size() > 0 and main.has_method("now") and float(main.now()) - float(sw[0]) < 3.0


func bild_aktiv() -> bool:
	"""liefert der Simulator für sim:0 gerade das Bild der Brücke? (Schalter an, Brücke läuft, Bild frisch)"""
	return bild and laeuft() and jpg.size() > 0 and uhr() - jpg_t < BILD_FRISCH_S


func bild_key() -> int:
	"""Bildnummer für net.gd (eigener Bereich, damit sie nie mit den Nummern der 3D-Kamera zusammenfällt)"""
	return 1000000000 + bild_no


func _process(dt: float) -> void:
	var t := uhr()
	if _kill_pid > 0 and t >= _kill_t:
		_warte_ende(_kill_pid, 0.0)
		_kill_pid = -1
	if gewollt():
		if not laeuft() and t >= _retry_t:
			start()
	elif laeuft():
		stop("inaktiv" if not an else "warten")
	else:
		grund = "inaktiv" if not an else "warten"
	if laeuft() and not OS.is_process_running(pid):
		print("PS5-Brücke hat sich beendet")
		pid = -1
		_k = ""
		grund = "beendet"
		status = {}
		jpg = PackedByteArray()
		_retry_t = t + 5.0
	if laeuft():
		if t - _poll_t >= 1.0 and _h_status != null and _h_status.get_http_client_status() == HTTPClient.STATUS_DISCONNECTED:
			_poll_t = t
			_h_status.request(_url("/status"))
		if bild and bild_bedarf() and t - _bild_holen_t >= 1.0 / float(maxi(1, fps)) * 0.95 \
				and _h_bild != null and _h_bild.get_http_client_status() == HTTPClient.STATUS_DISCONNECTED:
			_bild_holen_t = t
			_h_bild.request(_url("/frame.jpg"))
	_zust_t -= dt
	if _zust_t <= 0.0:
		_zust_t = 0.5
		_tick_zustand()


# ---- an MoveEye (world_reply «ps5», Vertrag 3) ------------------------------------------------------------------------------
func reply() -> Dictionary:
	if not laeuft():
		return {"an": false}
	return {"an": true, "bereit": bereit(), "port": port_steuer, "k": _k, "fenster": bool(status.get("fenster", false)),
			"fps": snappedf(float(status.get("fps", 0.0)), 0.1)}


# ---- Karte «PS5-Brücke» -------------------------------------------------------------------------------------------------
func build(box_: VBoxContainer) -> void:
	body = UI.fold_card(box_, T.t("PS5-Brücke"), false, "pad")
	if main != null:
		if "fold_bodies" in main:
			main.fold_bodies.append(body)
		if "top_cards" in main:
			main.top_cards.append(body.get_meta("card"))
	var cb_an := CheckButton.new()
	cb_an.text = T.t("PS5-Brücke an")
	cb_an.tooltip_text = T.t("Startet die Brücke von selbst, sobald MoveEye verbunden ist, und stoppt sie, wenn die Verbindung weg ist.")
	cb_an.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	cb_an.button_pressed = an
	cb_an.toggled.connect(set_an)
	body.add_child(cb_an)
	_w["an"] = cb_an
	var cb_bild := CheckButton.new()
	cb_bild.text = T.t("Bild von der PS5")
	cb_bild.tooltip_text = T.t("MoveEye bekommt als Kopfkamera das Bild der PS5 statt der 3D-Welt. Weitwinkel und Wärmebild bleiben.")
	cb_bild.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	cb_bild.button_pressed = bild
	cb_bild.toggled.connect(set_bild)
	body.add_child(cb_bild)
	_w["bild"] = cb_bild
	var ob_a := OptionButton.new()
	for a in AUFL:
		ob_a.add_item("%d × %d" % [a[0], a[1]])
	ob_a.select(aufl_index(breite, hoehe))
	ob_a.item_selected.connect(set_aufl)
	_zeile(T.t("Auflösung"), ob_a)
	_w["aufl"] = ob_a
	var ob_f := OptionButton.new()
	for f in FPS_WAHL:
		ob_f.add_item(str(f))
	ob_f.select(FPS_WAHL.find(fps))
	ob_f.item_selected.connect(func(i): set_fps(FPS_WAHL[i]))
	_zeile(T.t("Bilder pro Sekunde"), ob_f)
	_w["fps"] = ob_f
	var le := LineEdit.new()
	le.text = fenster
	le.max_length = 64
	le.placeholder_text = FENSTER_STD
	le.tooltip_text = T.t("Ein Teil des Titels des Fensters von chiaki-ng (Remote Play). Ab Werk «chiaki».")
	le.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	le.text_submitted.connect(func(t_): set_fenster(t_); le.text = fenster)
	le.focus_exited.connect(func(): set_fenster(le.text); le.text = fenster)
	_zeile(T.t("Fenstertitel"), le)
	_w["fenster"] = le
	if hp_linux():                                   # chiaki-ng am Simulator-PC (Sim 3.111.0), Windows unverändert
		var bc := Button.new()
		bc.tooltip_text = T.t("Installiert chiaki-ng (Remote Play) am Simulator-PC über den Dienst des Updates – ohne Befehle tippen. Danach startet derselbe Knopf chiaki-ng.")
		bc.pressed.connect(chiaki_knopf)
		body.add_child(bc)
		_w["chiaki"] = bc
	var zf := UI.sub_fold(body, T.t("Zustand"), true)
	zf.set_meta("always", true)
	if main != null and "sub_bodies" in main:
		main.sub_bodies.append(zf)
	var zl := UI.small("")
	zl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	zf.add_child(zl)
	_w["zustand"] = zl
	_tick_zustand()


func _zeile(name_: String, c: Control) -> void:
	var r := HBoxContainer.new()
	r.add_theme_constant_override("separation", 8)
	var l := Label.new()
	l.text = name_
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	r.add_child(l)
	if not c is LineEdit:
		c.size_flags_horizontal = Control.SIZE_SHRINK_END
	r.add_child(c)
	body.add_child(r)


func zustand_text() -> String:
	var z := PackedStringArray()
	match grund:
		"laeuft":
			z.append(T.t("Brücke: läuft") if bereit() else T.t("Brücke: startet …"))
		"warten":
			z.append(T.t("Brücke: wartet auf MoveEye"))
		"fehlt":
			if OS.get_name() == "Windows":
				z.append(T.t("Brücke: nicht gefunden (ps5_bruecke.exe fehlt neben dem Simulator)"))
			else:
				z.append(T.t("Brücke: nicht gefunden (ps5_bruecke.x86_64 fehlt neben dem Simulator)"))
		"start_fehler":
			z.append(T.t("Brücke: startet nicht – neuer Versuch in 10 s"))
		"beendet":
			z.append(T.t("Brücke: hat sich beendet – neuer Versuch in 5 s"))
		_:
			z.append(T.t("Brücke: aus"))
	if bereit():
		z.append(T.t("chiaki-Fenster gefunden") if bool(status.get("fenster", false)) else T.t("chiaki-Fenster nicht gefunden"))
		z.append(T.t("Bilder pro Sekunde: %s", ["%.1f" % float(status.get("fps", 0.0))]))
		z.append(T.t("Controller-Pakete: %d", [int(status.get("pakete", 0))]))
		if str(status.get("pad", "")) == "kein_vigem":
			z.append(T.t("Hinweis: ViGEmBus fehlt – die Eingaben gehen nicht an die PS5. ViGEmBus installieren, dann Brücke aus und wieder an."))
		elif str(status.get("pad", "")) == "kein_uinput":
			z.append(T.t("Hinweis: kein Zugriff auf /dev/uinput – die Eingaben gehen nicht an die PS5. Die udev-Regel aus ps5_bruecke_LIESMICH.md einrichten, dann Brücke aus und wieder an."))
		if str(status.get("fehler", "")) != "":
			z.append(str(status["fehler"]))
		if bild and bild_aktiv():
			z.append(T.t("Kopfkamera an MoveEye: Bild der PS5"))
	z.append_array(chiaki_zeilen())
	return "\n".join(z)


func _tick_zustand() -> void:
	if body == null or not is_instance_valid(body):
		return
	var zl: Label = _w.get("zustand")
	if zl != null:
		var t := zustand_text()
		if zl.text != t:
			zl.text = t
	var bc: Button = _w.get("chiaki")
	if bc != null and is_instance_valid(bc):
		var bt := T.t("chiaki-ng starten") if not chiaki_programm().is_empty() else T.t("chiaki-ng installieren")
		if bc.text != bt:
			bc.text = bt
	var st := 0
	if laeuft():
		st = 1 if bereit() and not (str(status.get("pad", "")) in ["kein_vigem", "kein_uinput"]) and bool(status.get("fenster", false)) else 2
	elif an and grund in ["fehlt", "start_fehler", "beendet"]:
		st = 2
	UI.fold_active(body, st)


# ---- chiaki-ng am Simulator-PC (Linux, Sim 3.111.0, Besitzer 20.12.2026 «ohne Befehle tippen») ---------------------------------
# Knopf «chiaki-ng installieren»: legt nur die leere Wunsch-Datei /run/moveeye-spiel/chiaki_installieren an; der Dienst
# moveeye-chiaki (root, moveeye-hp-update HP_FASSUNG 10, hp_chiaki.sh) installiert flatpak, Flathub und chiaki-ng und schreibt
# den Fortschritt nach /run/moveeye-chiaki/status.json. Ist chiaki-ng da, heisst derselbe Knopf «chiaki-ng starten»
# (flatpak run …, als Benutzer des Kiosks; Openbox gibt dem neuen Fenster den Fokus). Koppeln mit der PS5 macht der Besitzer in
# chiaki-ng. Dazu «Controller-Recht»: ist die udev-Regel 60-moveeye-ps5-bruecke.rules eingerichtet (kommt mit dem Update)?
# Windows: nichts davon. Test: MWSIM_PS5_HP_WURZEL = Ersatz-Wurzel für alle Pfade (werkzeuge/ps5_bruecke_test.gd).
const CHIAKI_APP := "io.github.streetpea.Chiaki4deck"
const ENV_WURZEL := "MWSIM_PS5_HP_WURZEL"
const CHIAKI_WUNSCH := "/run/moveeye-spiel/chiaki_installieren"
const CHIAKI_STATUS := "/run/moveeye-chiaki/status.json"
const CHIAKI_FLATPAK := "/var/lib/flatpak/app/io.github.streetpea.Chiaki4deck/current"
const CHIAKI_NATIV := ["/usr/bin/chiaki-ng", "/usr/local/bin/chiaki-ng", "/usr/bin/chiaki", "/usr/local/bin/chiaki"]
const FLATPAK_BIN := ["/usr/bin/flatpak", "/usr/local/bin/flatpak"]
const UINPUT_REGEL := "/etc/udev/rules.d/60-moveeye-ps5-bruecke.rules"
var chiaki_pid := -1
var _chiaki_wunsch_t := 0.0                      # Unix-Zeit des letzten Wunschs (bis der Dienst antwortet: «Wunsch gesendet»)
var _chiaki_st := {}
var _chiaki_st_t := -100.0


static func _hp(p: String) -> String:
	var r := OS.get_environment(ENV_WURZEL)
	return (r.trim_suffix("/") + p) if r != "" else p


static func hp_linux() -> bool:
	return OS.get_name() == "Linux" or OS.get_environment(ENV_WURZEL) != ""


static func chiaki_programm() -> Array:
	"""[Programm, [Argumente]] um chiaki-ng zu starten; [] = nicht installiert"""
	if DirAccess.dir_exists_absolute(_hp(CHIAKI_FLATPAK)):
		for f in FLATPAK_BIN:
			if FileAccess.file_exists(_hp(f)):
				return [_hp(f), ["run", CHIAKI_APP]]
	for p in CHIAKI_NATIV:
		if FileAccess.file_exists(_hp(p)):
			return [_hp(p), []]
	return []


static func uinput_regel() -> bool:
	return FileAccess.file_exists(_hp(UINPUT_REGEL))


func chiaki_status() -> Dictionary:
	"""die letzte Meldung des Dienstes {schritt, ok, t} (höchstens alle 2 s gelesen); {} = keine"""
	var t := uhr()
	if t - _chiaki_st_t < 2.0:
		return _chiaki_st
	_chiaki_st_t = t
	_chiaki_st = {}
	var f := FileAccess.open(_hp(CHIAKI_STATUS), FileAccess.READ)
	if f != null and f.get_length() < 4096:
		var d = JSON.parse_string(f.get_as_text())
		if typeof(d) == TYPE_DICTIONARY and str(d.get("schritt", "")) in ["flatpak", "flathub", "laden", "fertig", "fehler_flatpak", "fehler_flathub", "fehler_laden"]:
			_chiaki_st = {"schritt": str(d["schritt"]), "ok": bool(d.get("ok", false)), "t": float(d.get("t", 0.0))}
	return _chiaki_st


func chiaki_installieren() -> bool:
	"""nur die leere Wunsch-Datei anlegen - installieren tut der Dienst (root); false = kein Simulator-PC (Ordner fehlt)"""
	var p := _hp(CHIAKI_WUNSCH)
	if not DirAccess.dir_exists_absolute(p.get_base_dir()):
		return false
	var f := FileAccess.open(p, FileAccess.WRITE)
	if f == null:
		return false
	f.close()
	_chiaki_wunsch_t = Time.get_unix_time_from_system()
	_chiaki_st_t = -100.0
	return true


func chiaki_starten() -> bool:
	if chiaki_pid > 0 and OS.is_process_running(chiaki_pid):
		return true                                  # läuft schon (das Fenster ist da; Alt+Tab)
	var pr := chiaki_programm()
	if pr.is_empty():
		return false
	chiaki_pid = OS.create_process(str(pr[0]), PackedStringArray(pr[1]))
	print("chiaki-ng gestartet (pid %d)" % chiaki_pid)
	return chiaki_pid > 0


func chiaki_knopf() -> void:
	if not chiaki_programm().is_empty():
		chiaki_starten()
	else:
		chiaki_installieren()
	_tick_zustand()


func chiaki_zeilen() -> PackedStringArray:
	var z := PackedStringArray()
	if not hp_linux():
		return z
	z.append(T.t("Controller-Recht: ok") if uinput_regel() else T.t("Controller-Recht: fehlt – kommt mit dem nächsten Update"))
	if not chiaki_programm().is_empty():
		z.append(T.t("chiaki-ng: läuft") if chiaki_pid > 0 and OS.is_process_running(chiaki_pid) else T.t("chiaki-ng: installiert"))
		return z
	var st := chiaki_status()
	var neu: bool = not st.is_empty() and float(st.get("t", 0.0)) >= _chiaki_wunsch_t - 1.0
	if _chiaki_wunsch_t > 0.0 and not neu:
		z.append(T.t("chiaki-ng: Wunsch gesendet – wartet auf den Dienst …"))
	elif not st.is_empty():
		match str(st["schritt"]):
			"flatpak":
				z.append(T.t("chiaki-ng: flatpak wird installiert …"))
			"flathub":
				z.append(T.t("chiaki-ng: Flathub wird eingerichtet …"))
			"laden":
				z.append(T.t("chiaki-ng: wird geladen (einige Minuten) …"))
			"fertig":
				z.append(T.t("chiaki-ng: installiert"))
			_:
				z.append(T.t("chiaki-ng: Installation fehlgeschlagen – Protokoll: /var/log/moveeye-hp-update.log"))
	elif not DirAccess.dir_exists_absolute(_hp(CHIAKI_WUNSCH).get_base_dir()):
		z.append(T.t("chiaki-ng: nicht installiert (der Knopf geht nur am Simulator-PC)"))
	else:
		z.append(T.t("chiaki-ng: nicht installiert"))
	return z
