extends SceneTree
## Test «Servo-Typ pro Achse» im Simulator (Sim 3.101.0, wie MoveEye 4.89.0 Teil 639zzzzzzzzzzv) – ohne Bild, mit Ersatz-Hauptszene.
## Entscheide: «Software: Drehwinkel 280° einstellbar», Wo «MoveEye und Simulator»; «Bei 270° und 360° wird «eigener» angezeigt,
## und die Felder dafür erscheinen nur, wenn «eigener» gewählt ist.» (Besitzer 13.12.2026). Prüft:
##   · servo_typ.gd norm (unbekannt -> Standard, Pulse unter 100 µs -> 1000–2000, Grenzen), spec / half (MG90S 180°, FT90M 280° =
##     ±140°, eigener), MoveEye verbunden: dessen «pan_range» gilt (Anzeige 180 = Standard, 280 = FT90M, 270 = eigener), Auswahl grau
##   · Menü: 8 Einstellungen in Kamerabild → «Kopf (Servos)», Unterabschnitt «Servo-Typ» (= ui_gemeinsam.json «subs» servotype,
##     gleiche Schlüssel), drei Vorlagen, Felder nur bei «eigener» (only), Schieber-Grenzen wie MoveEye, Speichern (KEEP)
##   · kopf_selbst.gd: Pfeile ohne MoveEye – MG90S bis ±90° (1 % = 1,8°), FT90M bis ±140° (1 % = 2,8°), Wechsel zurück = in den Bereich
##   · Texte in en / fr / it / rm (i18n/texte.json)
##   cd simulator3d && <godot> --headless --path . -s "$PWD/../werkzeuge/sim_servo_typ_test.gd"   (absoluter Pfad nötig)
## Ende: «Servo-Typ-Sim-Test OK» oder «SCRIPT ERROR: Servo-Typ-Sim-Test: …» (Exit-Code 0 / 1).

const FAKE := """extends Node
var t := 1000.0
var mw_t := -100.0
var mw := {"servo": {"pan_deg": 0.0, "tilt_deg": 0.0, "moving": false}}
var conn := false
var servo_typ := {}
var controls := []
var _settings_dirty := false
var simple_n := 0
var kopf_selbst = null
func now() -> float:
	return t
func connected() -> bool:
	return conn
func measuring() -> bool:
	return false
func busy_with(_e := "") -> String:
	return ""
func head_owner() -> String:
	return ""
func _srv_ahead(s: Dictionary, ax: String) -> float:
	return float(s.get(ax + "_deg", 0.0))
func _apply_simple() -> void:
	simple_n += 1
func add_control(type: String, id: String, label: String, getter, setter, group: String, extra) -> void:
	controls.append({"type": type, "id": id, "label": label, "group": group, "get": getter, "set": setter, "extra": extra})
"""

var errs := []


func eq(what: String, got, want) -> void:
	if str(got) != str(want):
		errs.append("%s: %s statt %s" % [what, got, want])


func yes(what: String, c: bool) -> void:
	if not c:
		errs.append(what)


func _c(m, id: String) -> Dictionary:
	for c in m.controls:
		if c.id == id:
			return c
	return {}


func _initialize() -> void:
	var S = load("res://scripts/servo_typ.gd")
	var fs := GDScript.new()
	fs.source_code = FAKE
	fs.reload()
	var m := Node.new()
	m.set_script(fs)
	# ---- norm / spec ----
	eq("Standard ohne Werte", S.norm(null)["pan_servo_type"], "std")
	var n: Dictionary = S.norm({"pan_servo_type": "xyz", "tilt_servo_type": "custom", "tilt_servo_min_us": 1500, "tilt_servo_max_us": 1550, "tilt_servo_deg": 9999})
	eq("unbekannter Typ -> Standard", n["pan_servo_type"], "std")
	eq("Pulse unter 100 µs -> 1000–2000", [n["tilt_servo_min_us"], n["tilt_servo_max_us"]], [1000, 2000])
	eq("Drehbereich höchstens 360°", n["tilt_servo_deg"], 360)
	eq("MG90S: 180°, 500–2500 µs", S.spec(m, "pan"), [180.0, 500.0, 2500.0])
	m.servo_typ = {"pan_servo_type": "ft90m"}
	eq("FT90M: 280°, 1000–2000 µs", S.spec(m, "pan"), [280.0, 1000.0, 2000.0])
	eq("FT90M: ±140°", S.half(m, "pan"), 140.0)
	eq("Neigen bleibt MG90S / SG90", S.half(m, "tilt"), 90.0)
	m.servo_typ = {"tilt_servo_type": "custom", "tilt_servo_deg": 270, "tilt_servo_min_us": 600, "tilt_servo_max_us": 2400}
	eq("eigener 270°", S.spec(m, "tilt"), [270.0, 600.0, 2400.0])
	# ---- menu ----
	m.servo_typ = {}
	S.add_controls(m)
	var ids: Array = m.controls.map(func(c): return c.id)
	var UG = JSON.parse_string(FileAccess.get_file_as_string("res://ui_gemeinsam.json"))
	var sub: Dictionary = UG["subs"]["servotype"]
	eq("8 Einstellungen = Schlüssel von «servotype» in ui_gemeinsam.json", ids, sub["keys"])
	yes("alle in Kamerabild → «Kopf (Servos)»", m.controls.all(func(c): return c.group == "Kamerabild" and c.extra["sub"] == "Kopf (Servos)"))
	var ME = load("res://scripts/main_einstellungen.gd")
	yes("Unterabschnitt «%s» = ui_gemeinsam «servotype» de" % sub["names"]["de"], ids.all(func(k): return ME.SIM_SUBS.get(k, "") == str(sub["names"]["de"])))
	var src := FileAccess.get_file_as_string("res://scripts/main.gd")
	yes("main.gd: Teil «Kopf (Servos)» in Kamerabild", '"Wärmebild", "Kopf (Servos)", "Wie echt"' in src)
	yes("main.gd: servo_typ wird gespeichert (KEEP)", 'const KEEP := ["servo_typ",' in src)
	yes("main_einstellungen.gd ruft add_controls", "servo_typ.gd\").add_controls(main)" in FileAccess.get_file_as_string("res://scripts/main_einstellungen.gd"))
	var o: Array = _c(m, "pan_servo_type").extra["options"]
	eq("drei Vorlagen", o.map(func(x): return x[0]), ["std", "ft90m", "custom"])
	eq("Vorlage 1", o[0][1], "MG90S / SG90 180° (Standard, wie bisher)")
	eq("Schieber Drehbereich wie MoveEye", [_c(m, "pan_servo_deg").extra["min"], _c(m, "pan_servo_deg").extra["max"], _c(m, "pan_servo_deg").extra["step"]], [90, 360, 10])
	eq("Schieber Puls min", [_c(m, "tilt_servo_min_us").extra["min"], _c(m, "tilt_servo_min_us").extra["max"]], [400, 1500])
	eq("Schieber Puls max", [_c(m, "tilt_servo_max_us").extra["min"], _c(m, "tilt_servo_max_us").extra["max"]], [1500, 2700])
	var vis := func(id): return bool(_c(m, id)["only"].call())
	yes("Standard: Felder versteckt", not vis.call("pan_servo_deg") and not vis.call("tilt_servo_max_us"))
	yes("Typ-Auswahl hat kein «only»", not _c(m, "pan_servo_type").has("only"))
	_c(m, "tilt_servo_type")["set"].call("custom")
	yes("«eigener» beim Neigen: nur dessen Felder sichtbar", vis.call("tilt_servo_deg") and vis.call("tilt_servo_min_us") and not vis.call("pan_servo_deg"))
	yes("Typ-Wechsel: Menü neu (apply_simple) + gespeichert", m.simple_n == 1 and m._settings_dirty)
	_c(m, "tilt_servo_deg")["set"].call(200)
	eq("eigener Wert gespeichert", m.servo_typ["tilt_servo_deg"], 200)
	_c(m, "pan_servo_type")["set"].call("ft90m")
	eq("FT90M gewählt", _c(m, "pan_servo_type")["get"].call(), "ft90m")
	yes("FT90M: Felder versteckt", not vis.call("pan_servo_deg"))
	yes("nicht verbunden: nicht grau", not bool(_c(m, "pan_servo_type")["ro"].call()))
	# ---- MoveEye connected ----
	m.conn = true
	m.mw = {"servo": {"pan_deg": 0.0, "tilt_deg": 0.0, "pan_range": 180.0}}
	yes("verbunden: grau", bool(_c(m, "pan_servo_type")["ro"].call()) and bool(_c(m, "tilt_servo_deg")["ro"].call()))
	eq("verbunden 180°: Anzeige Standard", _c(m, "pan_servo_type")["get"].call(), "std")
	eq("verbunden 180° gilt (nicht das eigene FT90M)", S.half(m, "pan"), 90.0)
	m.mw["servo"]["pan_range"] = 280.0
	eq("verbunden 280°: Anzeige FT90M", _c(m, "pan_servo_type")["get"].call(), "ft90m")
	m.mw["servo"]["pan_range"] = 270.0
	eq("verbunden 270°: Anzeige «eigener»", _c(m, "pan_servo_type")["get"].call(), "custom")
	yes("verbunden 270°: Feld Drehbereich sichtbar mit 270", vis.call("pan_servo_deg") and int(_c(m, "pan_servo_deg")["get"].call()) == 270)
	_c(m, "pan_servo_type")["set"].call("std")
	eq("verbunden: eigene Wahl bleibt unverändert", m.servo_typ["pan_servo_type"], "ft90m")
	m.conn = false
	m.mw = {"servo": {"pan_deg": 0.0, "tilt_deg": 0.0, "moving": false}}
	# ---- kopf_selbst ----
	var K = load("res://scripts/kopf_selbst.gd").new()
	K.main = m
	m.kopf_selbst = K
	m.servo_typ = {}
	eq("MG90S: 1 % = 1,8°", K.pct_deg("pan"), 1.8)
	for i in range(20):
		K.look("right", 25.0)
	eq("MG90S: Ziel höchstens +90°", K.goal["pan"], 90.0)
	eq("Zustand: pan_range 180", m.mw["servo"].get("pan_range"), 180.0)
	_c(m, "pan_servo_type")["set"].call("ft90m")
	eq("FT90M: 1 % = 2,8°", snappedf(K.pct_deg("pan"), 0.001), 2.8)
	for i in range(20):
		K.look("right", 25.0)
	eq("FT90M: Ziel bis +140°", K.goal["pan"], 140.0)
	eq("FT90M: Neigen bleibt ±60°", K.limit("tilt"), 60.0)
	_c(m, "pan_servo_type")["set"].call("std")
	eq("zurück auf MG90S: Ziel wieder im Bereich", K.goal["pan"], 90.0)
	K.free()
	# ---- texts ----
	var tj = JSON.parse_string(FileAccess.get_file_as_string("res://i18n/texte.json"))
	var keys := ["Kopf (Servos)", "Servo-Typ", "eigener Servo", S.TIP_OWN, S.RO_TIP]
	keys.append_array(S.NAMES.values())
	keys.append_array(S.LABELS.values())
	for k in keys:
		for L in ["en", "fr", "it", "rm"]:
			yes("Text «%s» %s" % [k, L], tj.has(k) and str((tj[k] as Dictionary).get(L, "")) != "")
	m.free()
	if errs.is_empty():
		print("Servo-Typ-Sim-Test OK")
		quit(0)
	else:
		for e in errs:
			push_error("Servo-Typ-Sim-Test: " + str(e))
		quit(1)
