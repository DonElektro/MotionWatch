extends SceneTree
## Test «Kopf bewegen» in «Bauen» (Gehäuse v6) im Simulator, ohne Bild (real-sim-werkstatt-kopf, Besitzer 13.12.2026: «den Kopf
## bewegen können … über zwei Schieber jeweils die Stellungen der Servos einstellen … dann sollen sich die Teile, die daran hängen,
## bewegen»; Fragebogen: «Echter Servo-Bereich, Rot bei Anstossen, Knopf «Grundstellung», Mit Haube anzeigen»).
## Prüft: Schieber «Schwenken» / «Neigen» unter «Ansicht» (nur v6), Bereich ±90° (MG90S) bzw. nach MoveEye («pan_range» 280° =
## ±140°), Neigen ±70°; die Achsen aus dem Modell (Pan durch die Kugeln, Kippachse durch Lager / Stift / Rohr); Schwenken dreht pan +
## tilt um die senkrechte Achse, Neigen nur tilt um die Kippachse (verschachtelt), das Unterteil bleibt; Grenzen; Schieber ziehen =
## Prüfung im Hintergrund; Grundstellung 0° / 0° ohne Anstossen; ±70° ohne Haube frei (wie check6.py); mit Transport-Haube stösst der
## Kopf nach wenigen Grad an (wie haube6_check.py «Sperre»): Kopf + Haube rot (material_overlay), Meldung «Stösst an»; Grundstellung
## = wieder frei, kein Rot; nur eine Haube aufs Mal (HAUBEN); Einzelteil = Schieber ruhen; schliessen / öffnen = 0° / 0°; Texte in
## 5 Sprachen.
##   cd simulator3d && <godot> --headless --path . -s "$PWD/../werkzeuge/werkstatt_kopf_test.gd"   (absoluter Pfad nötig)
## Ende: «Werkstatt-Kopf-Test OK» oder «SCRIPT ERROR: Werkstatt-Kopf-Test: …» (Exit-Code 0 / 1).

const FAKE_MAIN := """extends Node
var ui_root = null
var gehaeuse = null
var mw := {}
var mw_t := 0.0
var mw_addr := ""
var feedback_dlg = null
var quality := 1
var conn := false
var servo_typ := {}
const VERSION := "test"
func now() -> float:
	return Time.get_ticks_msec() / 1000.0
func connected() -> bool:
	return conn
"""

var errs := []
var W
var M
var _n := 0


func eq(what: String, got, want) -> void:
	if str(got) != str(want):
		errs.append("%s: %s statt %s" % [what, got, want])


func yes(what: String, c: bool) -> void:
	if not c:
		errs.append(what)


func near(what: String, a: Vector3, b: Vector3, tol := 0.0002) -> void:
	if a.distance_to(b) > tol:
		errs.append("%s: %s statt %s" % [what, a, b])


func _init() -> void:
	var fm := GDScript.new()
	fm.source_code = FAKE_MAIN
	fm.reload()
	M = Node.new()
	M.set_script(fm)
	root.add_child.call_deferred(M)
	W = load("res://scripts/werkstatt.gd").new()
	W.main = M
	root.add_child.call_deferred(W)


func _process(_dt: float) -> bool:
	_n += 1
	if _n < 3:
		return false
	_test()
	if errs.is_empty():
		print("Werkstatt-Kopf-Test OK")
		quit(0)
	else:
		for e in errs:
			push_error("Werkstatt-Kopf-Test: " + str(e))
		quit(1)
	return true


func K() -> Dictionary:
	return W.info()["v6"]["kopf"]


func _xf(id: String) -> Transform3D:
	return (W.v6.P[id]["mi"] as MeshInstance3D).transform


func _test() -> void:
	W.mein = {"var": {}, "done": []}
	W.set_meta("no_shell", true)
	W.open()
	W.control({"do": "case", "value": "v6"})
	var kp = W.v6.kopf
	yes("Kopf-Modul da", kp != null)
	if kp == null:
		return
	var k := K()
	yes("Block «Kopf bewegen» sichtbar bei v6", bool(k["shown"]))
	for id in ["head", "cam3", "therm", "holder", "lens_w", "servo2", "yoke", "arm2", "turntable", "horn1", "horn2", "tub", "lid", "haube"]:
		yes("Modell hat %s" % id, W.v6.P.has(id))
	# the axes from the model
	near("Pan-Achse durch die Kugeln", Vector3(k["pan_c"][0], k["pan_c"][1], k["pan_c"][2]), Vector3(0, 0, 0), 0.001)
	near("Kippachse durch Lager / Stift / Rohr", Vector3(k["tilt_c"][0], k["tilt_c"][1], k["tilt_c"][2]), Vector3(0, 0.005, 0), 0.001)
	# ranges
	var sp: HSlider = kp._ui["sl_pan"]
	var stl: HSlider = kp._ui["sl_tilt"]
	eq("Schwenken ±90° (MG90S, ohne MoveEye)", [sp.min_value, sp.max_value], [-90.0, 90.0])
	eq("Neigen ±70° (wie eingebaut)", [stl.min_value, stl.max_value], [-70.0, 70.0])
	yes("Hinweis zum Bereich", "90" in (kp._ui["range"] as Label).text and "70" in (kp._ui["range"] as Label).text)
	# rest
	eq("beim Öffnen 0° / 0°", [k["pan"], k["tilt"]], [0.0, 0.0])
	W.control({"do": "kopf_grund"})
	k = K()
	eq("Grundstellung: nichts stösst an", k["pairs"], [])
	yes("Grundstellung: kein Rot", (k["red"] as Array).is_empty())
	yes("Grundstellung: Meldung «Nichts stösst an»", str(k["status"]).begins_with("✓"))
	yes("Knopf «Grundstellung» ruht in Grundstellung", (kp._ui["grund"] as Button).disabled)
	var tub0 := _xf("tub")
	# tilt only
	W.control({"do": "kopf", "pan": 0, "tilt": 30})
	var piv := Vector3(0.2, 0.005, 0.0)                     # a point on the tilt axis stays where it is
	near("Neigen: Punkt auf der Kippachse bleibt", _xf("head") * piv, piv)
	var fwd := _xf("head").basis * Vector3(0, 0, -1)
	yes("Neigen +30°: Kopf schaut nach oben (%s)" % fwd, fwd.y > 0.45 and fwd.y < 0.55)
	eq("Neigen: Kamera, Wärmebild, Lampe, Kipp-Servo drehen mit", [_xf("cam3").basis.is_equal_approx(_xf("head").basis),
		_xf("therm").basis.is_equal_approx(_xf("head").basis), _xf("lens_w").basis.is_equal_approx(_xf("head").basis),
		_xf("servo2").basis.is_equal_approx(_xf("head").basis)], [true, true, true, true])
	yes("Neigen: Bügel bleiben", _xf("yoke").basis.is_equal_approx(Basis()) and _xf("arm2").basis.is_equal_approx(Basis()))
	yes("Neigen: Unterteil bleibt", _xf("tub").is_equal_approx(tub0))
	# pan + tilt, nested
	W.control({"do": "kopf", "pan": 40, "tilt": 30})
	var want := Basis(Vector3.UP, deg_to_rad(-40.0)) * Basis(Vector3.RIGHT, deg_to_rad(30.0))
	yes("Schwenken + Neigen verschachtelt (Kopf = Pan × Tilt)", _xf("head").basis.is_equal_approx(want))
	yes("Schwenken: Bügel, Drehteller, Hörner drehen um die senkrechte Achse",
		_xf("yoke").basis.is_equal_approx(Basis(Vector3.UP, deg_to_rad(-40.0))) and _xf("turntable").basis.is_equal_approx(_xf("yoke").basis)
		and _xf("horn2").basis.is_equal_approx(_xf("yoke").basis))
	var r := _xf("yoke").basis * Vector3(0, 0, -1)
	yes("Schwenken +40°: nach rechts (%s)" % r, r.x > 0.6)
	near("Schwenken: Pan-Achse bleibt", _xf("turntable") * Vector3(0, -0.05, 0), Vector3(0, -0.05, 0))
	yes("Schwenken: Pan-Servo (im Unterteil) bleibt", _xf("servo1").basis.is_equal_approx(Basis()))
	yes("Schwenken: Unterteil + Deckel bleiben", _xf("tub").is_equal_approx(tub0) and _xf("lid").basis.is_equal_approx(Basis()))
	eq("Schieber zeigen den Stand", [sp.value, stl.value, (kp._ui["val_pan"] as Label).text, (kp._ui["val_tilt"] as Label).text], [40.0, 30.0, "+40°", "+30°"])
	# limits
	W.control({"do": "kopf", "pan": 200, "tilt": -100})
	k = K()
	eq("Grenzen: ±90° / ±70°", [k["pan"], k["tilt"]], [90.0, -70.0])
	for pt in [[90, 70], [-90, -70], [90, -70], [-90, 70], [0, 70], [0, -70]]:
		W.control({"do": "kopf", "pan": pt[0], "tilt": pt[1]})
		eq("ohne Haube %s: nichts stösst an (wie check6.py)" % str(pt), K()["pairs"], [])
	# the slider: the check runs in the background
	W.control({"do": "haube", "id": "haube", "on": true})
	W.control({"do": "kopf_grund"})
	eq("mit Haube in Grundstellung: nichts stösst an (0,8 mm Luft)", K()["pairs"], [])
	sp.value = 12.0                                        # like a drag: emits value_changed
	eq("Schieber: Stand sofort", K()["pan"], 12.0)
	var t0 := Time.get_ticks_msec()
	while (kp._dirty or kp._task >= 0) and Time.get_ticks_msec() - t0 < 20000:
		kp.poll(0.05)
		OS.delay_msec(20)
	k = K()
	yes("Schieber mit Haube: Kopf stösst an (%s)" % str(k["pairs"]), ["head", "haube"] in k["pairs"])
	yes("Schieber mit Haube: Kopf und Haube rot (%s)" % str(k["red"]), "head" in k["red"] and "haube" in k["red"])
	yes("Schieber mit Haube: Meldung «Stösst an»", str(k["status"]).begins_with("⚠") and "Haube" in str(k["status"]))
	yes("rot = Überlagerung, eigenes Material bleibt", (W.v6.P["head"]["mi"] as MeshInstance3D).material_overlay != null
		and (W.v6.P["head"]["mi"] as MeshInstance3D).material_override == W.v6.P["head"]["mat"])
	W.control({"do": "kopf", "pan": 0, "tilt": 8})
	yes("Neigen +8° mit Haube: stösst an", not (K()["pairs"] as Array).is_empty())
	(kp._ui["grund"] as Button).pressed.emit()
	k = K()
	eq("Knopf «Grundstellung»: 0° / 0°", [k["pan"], k["tilt"]], [0.0, 0.0])
	eq("Grundstellung mit Haube: frei", k["pairs"], [])
	yes("Grundstellung: kein Rot mehr", (k["red"] as Array).is_empty())
	W.control({"do": "kopf", "pan": 20, "tilt": 0})
	W.control({"do": "haube", "id": "haube", "on": false})
	eq("Haube aus: frei", K()["pairs"], [])
	yes("Haube aus: kein Rot", (K()["red"] as Array).is_empty())
	yes("Hauben: Transporthaube + Regenhaube (nur eine aufs Mal)", W.v6.HAUBEN == ["haube", "regen"])
	# a single part: the sliders rest
	W.control({"do": "solo", "id": "head"})
	yes("Einzelteil: Schieber ruhen", not sp.editable and not stl.editable)
	near("Einzelteil: an seinem Platz ohne Bewegung", _xf("head").origin, Vector3.ZERO, 0.00001)
	W.control({"do": "whole"})
	yes("alle Teile: Schieber wieder bedienbar", sp.editable)
	# close / open
	W.close()
	W.open()
	W.control({"do": "case", "value": "v6"})
	k = K()
	eq("wieder geöffnet: 0° / 0°", [k["pan"], k["tilt"]], [0.0, 0.0])
	yes("wieder geöffnet: Bügel in Grundstellung", _xf("yoke").basis.is_equal_approx(Basis()))
	# the servo of a connected MoveEye (FT90M 280°)
	W.close()
	M.conn = true
	M.mw = {"servo": {"pan_deg": 0.0, "tilt_deg": 0.0, "pan_range": 280.0}}
	W.open()
	W.control({"do": "case", "value": "v6"})
	sp = W.v6.kopf._ui["sl_pan"]
	eq("mit MoveEye (FT90M 280°): Schwenken ±140°", [sp.min_value, sp.max_value], [-140.0, 140.0])
	yes("Hinweis «Servo von MoveEye»", "140" in (W.v6.kopf._ui["range"] as Label).text)
	W.control({"do": "kopf", "pan": 130, "tilt": 0})
	eq("Schwenken 130° geht", K()["pan"], 130.0)
	W.close()
	M.conn = false
	# Sim 3.101.0: without MoveEye the Servo-Typ of the simulator (FT90M 280° = ±140°; «eigener» tilt 100° = ±50°)
	M.mw = {}
	M.servo_typ = {"pan_servo_type": "ft90m", "tilt_servo_type": "custom", "tilt_servo_deg": 100}
	W.open()
	W.control({"do": "case", "value": "v6"})
	sp = W.v6.kopf._ui["sl_pan"]
	var stt: HSlider = W.v6.kopf._ui["sl_tilt"]
	eq("Servo-Typ FT90M im Simulator: Schwenken ±140°", [sp.min_value, sp.max_value], [-140.0, 140.0])
	eq("Servo-Typ «eigener» 100° fürs Neigen: ±50°", [stt.min_value, stt.max_value], [-50.0, 50.0])
	yes("Hinweis nennt FT90M (%s)" % (W.v6.kopf._ui["range"] as Label).text, "FT90M" in (W.v6.kopf._ui["range"] as Label).text and not K()["from_mw"])
	W.close()
	M.conn = true
	M.mw = {"servo": {"pan_deg": 0.0, "tilt_deg": 0.0, "pan_range": 180.0}}
	W.open()
	W.control({"do": "case", "value": "v6"})
	sp = W.v6.kopf._ui["sl_pan"]
	eq("MoveEye verbunden (180°) gilt vor dem eigenen FT90M: ±90°", [sp.min_value, sp.max_value], [-90.0, 90.0])
	W.close()
	M.conn = false
	M.mw = {}
	M.servo_typ = {}
	# texts
	var tx = JSON.parse_string(FileAccess.get_file_as_string("res://i18n/texte.json"))
	for key in ["Kopf bewegen", "Schwenken", "Neigen", "Grundstellung", "Kopf zurück in die Transportstellung (0° / 0°)",
			"Schwenk-Servo (Pan): + = nach rechts", "Kipp-Servo (Tilt): + = nach oben", "Nichts stösst an", "Stösst an (rot)",
			"Servo von MoveEye", "Standard MG90S – mit MoveEye verbunden gilt dessen Servo",
			"Servo-Typ «%s» (Einstellungen) – mit MoveEye verbunden gilt dessen Servo",
			"Schwenken ±%d° (%s) · Neigen ±%d° (wie eingebaut)"]:
		for L in ["en", "fr", "it", "rm"]:
			yes("Text «%s» %s" % [key, L], tx.has(key) and str((tx[key] as Dictionary).get(L, "")) != "")
