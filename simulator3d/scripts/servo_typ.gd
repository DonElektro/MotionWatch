extends RefCounted
## Servo-Typ pro Achse (Sim 3.101.0, wie MoveEye 4.89.0 Teil 639zzzzzzzzzzv; Regel 10 «gleiche Menüs in MoveEye und Simulator»).
## Entscheide des Besitzers (wörtlich): 13.12.2026 «Software: Drehwinkel 280° einstellbar», Wo «MoveEye und Simulator»;
## 13.12.2026 23:06 «Bei 270° und 360° wird «eigener» angezeigt, und die Felder dafür erscheinen nur, wenn «eigener» gewählt ist.»
##   · Vorlagen wie MoveEye: «MG90S / SG90 180°» (Standard, wie bisher), «FeeTech FT90M 280°» (1000–2000 µs), «eigener»
##     (Drehbereich + Pulse; die Felder nur sichtbar bei «eigener» – add_control «only»).
##   · Ort wie MoveEye: Kamerabild (= «Kameras & Kopf») → Teil «Kopf (Servos)» → Unterabschnitt «Servo-Typ ▸»
##     (Name aus ui_gemeinsam.json «subs» servotype; zugeordnet über SIM_SUBS in main_einstellungen.gd – ui_gemeinsam.json bleibt
##     unverändert, weil sie in MoveEye eingebettet ist).
##   · Wirkung: der eigene Kopf ohne MoveEye (kopf_selbst.gd: Schritt und Grenze) und die Kopf-Schieber in «Bauen»
##     (werkstatt_kopf.gd): FT90M → Schwenken ±140°. Die Pulse wirken im Simulator nicht (er bekommt Winkel) – sie stehen da,
##     damit die Menüs gleich sind, und werden wie in MoveEye geprüft (unter 100 µs -> 1000–2000 µs).
##   · Ist MoveEye verbunden, gilt dessen Servo: MoveEye schickt im Zustand «servo.pan_range» (ganzer Drehbereich des
##     Schwenk-Servos). Die Auswahl zeigt dann diesen Bereich (180° = Standard, 280° = FT90M, sonst «eigener») und ist grau.
##     MoveEye schickt keinen Bereich fürs Neigen – dort gilt dann die eigene Wahl (Neigen ist ohnehin ±70° wie eingebaut).
## Test: werkzeuge/servo_typ_test.gd.
## sim-v7-geraet (Sim 3.108.0, Besitzer 19.12.2026 21:39 / 21:40 «Auch die Drehung von 280° will ich umgesetzt haben so wie es bei
## MoveEye auch ist»): zeigt das Gerät das Gehäuse v7 (FeeTech FT90M für Pan), ist FT90M der Standard fürs Schwenken – solange
## keine eigene Wahl gespeichert ist («pan_gewaehlt», oder ein anderer Typ als «std» aus früheren Versionen). Neigen bleibt Standard.
## Ist MoveEye verbunden, gilt wie immer dessen Servo.

const TYPES := ["std", "ft90m", "custom"]
const NAMES := {"std": "MG90S / SG90 180° (Standard, wie bisher)", "ft90m": "FeeTech FT90M 280° (1000–2000 µs)",
		"custom": "eigener (Drehbereich und Pulse unten)"}
const SPECS := {"std": [180.0, 500.0, 2500.0], "ft90m": [280.0, 1000.0, 2000.0]}   # MoveEye 290 servo_spec / SERVO_TYPE_SPECS
const US_SAFE := [1000.0, 2000.0]      # MoveEye SERVO_US_SAFE: nonsense in «own» -> the narrow range every hobby servo accepts
const STD := {"pan_servo_type": "std", "tilt_servo_type": "std", "pan_servo_deg": 180, "pan_servo_min_us": 500, "pan_servo_max_us": 2500,
		"tilt_servo_deg": 180, "tilt_servo_min_us": 500, "tilt_servo_max_us": 2500}
const LABELS := {"pan_servo_type": "Schwenk-Servo: Typ", "tilt_servo_type": "Neige-Servo: Typ",
		"pan_servo_deg": "Schwenk-Servo, eigener: Drehbereich (Grad)", "pan_servo_min_us": "Schwenk-Servo, eigener: Puls am einen Ende (µs)",
		"pan_servo_max_us": "Schwenk-Servo, eigener: Puls am anderen Ende (µs)", "tilt_servo_deg": "Neige-Servo, eigener: Drehbereich (Grad)",
		"tilt_servo_min_us": "Neige-Servo, eigener: Puls am einen Ende (µs)", "tilt_servo_max_us": "Neige-Servo, eigener: Puls am anderen Ende (µs)"}
const SLIDER := {"deg": [90, 360, 10, "°"], "min_us": [400, 1500, 10, "µs"], "max_us": [1500, 2700, 10, "µs"]}   # MoveEye SLIDERS
const SUB := "Kopf (Servos)"           # the part (MoveEye «Head (servos)»)
const USUB := "Servo-Typ"              # the sub-section (ui_gemeinsam.json «subs» servotype, de)
const TIP_OWN := "Nur für den Typ «eigener»: die Werte aus dem Datenblatt des Servos (Drehbereich, Puls an beiden Enden). Ein Bereich unter 100 µs gilt nicht – dann gelten 1000–2000 µs."
const RO_TIP := "MoveEye ist verbunden: es gilt dessen Servo-Typ (in MoveEye ändern)."


static func norm(d) -> Dictionary:
	"""the 8 values, complete and checked like MoveEye servo_typ_clean (unknown type -> «std», pulses closer than 100 µs -> 1000–2000)"""
	var out := STD.duplicate()
	if typeof(d) != TYPE_DICTIONARY:
		return out
	for ax in ["pan", "tilt"]:
		var t := str(d.get(ax + "_servo_type", "std"))
		out[ax + "_servo_type"] = t if t in TYPES else "std"
		out[ax + "_servo_deg"] = int(clampf(_num(d.get(ax + "_servo_deg"), 180.0), 10.0, 360.0))
		var mn := clampf(_num(d.get(ax + "_servo_min_us"), 500.0), 300.0, 2700.0)
		var mx := clampf(_num(d.get(ax + "_servo_max_us"), 2500.0), 300.0, 2700.0)
		if mx - mn < 100.0:
			mn = US_SAFE[0]
			mx = US_SAFE[1]
		out[ax + "_servo_min_us"] = int(mn)
		out[ax + "_servo_max_us"] = int(mx)
		if bool(d.get(ax + "_gewaehlt", false)) or out[ax + "_servo_type"] != "std":
			out[ax + "_gewaehlt"] = true          # sim-v7-geraet: an own choice stays (else the case decides the standard)
	return out


static func _num(v, dflt: float) -> float:
	if typeof(v) in [TYPE_INT, TYPE_FLOAT] and is_finite(float(v)):
		return float(v)
	if typeof(v) == TYPE_STRING and str(v).is_valid_float():
		return float(v)
	return dflt


static func own(main) -> Dictionary:
	"""the own choice of the simulator (main.servo_typ, saved in the settings); sim-v7-geraet: without an own choice the pan servo
	of the case on the device (v7: FT90M 280°)"""
	var d = main.get("servo_typ") if main != null else null
	var out := norm(d)
	if not bool(out.get("pan_gewaehlt", false)):
		var t := case_pan(main)
		if t != "":
			out["pan_servo_type"] = t
	return out


static func case_pan(main) -> String:
	"""sim-v7-geraet: the pan servo of the case shown on the device («ft90m» with v7), "" = none (the box: standard)"""
	var gh = main.get("gehaeuse") if main != null else null
	if gh == null or not gh.has_method("v7") or not gh.v7():
		return ""
	var t := str(gh.G7.get("pan_servo", ""))
	return t if t in TYPES else ""


static func mw_range(main) -> float:
	"""the whole pan range MoveEye sends («servo.pan_range»), 0 = not connected / not sent"""
	if main == null or not main.has_method("connected") or not main.connected():
		return 0.0
	var mw = main.get("mw")
	var s = mw.get("servo", {}) if mw is Dictionary else {}
	if s is Dictionary and float(s.get("pan_range", 0.0)) >= 20.0:
		return clampf(float(s["pan_range"]), 20.0, 360.0)
	return 0.0


static func from_mw(main) -> bool:
	return mw_range(main) > 0.0


static func value(main, key: String):
	"""what the menu shows: with MoveEye connected its pan servo (180° = standard, 280° = FT90M, else «own» with its range)"""
	var r := mw_range(main)
	if r > 0.0 and key.begins_with("pan_"):
		if key == "pan_servo_type":
			return "std" if absf(r - 180.0) < 0.5 else ("ft90m" if absf(r - 280.0) < 0.5 else "custom")
		if key == "pan_servo_deg":
			return int(round(r))
	return own(main)[key]


static func spec(main, ax: String) -> Array:
	"""[turning range in degrees, pulse at 0 %, pulse at 100 %] like MoveEye servo_spec (pan: MoveEye's range while connected)"""
	var d := own(main)
	var t: String = d[ax + "_servo_type"]
	var out: Array = SPECS[t].duplicate() if SPECS.has(t) else [float(d[ax + "_servo_deg"]), float(d[ax + "_servo_min_us"]), float(d[ax + "_servo_max_us"])]
	var r := mw_range(main)
	if ax == "pan" and r > 0.0:
		out[0] = r
	return out


static func half(main, ax: String) -> float:
	"""half the turning range: 0 … 100 % = -half … +half (MoveEye servo_half)"""
	return clampf(float(spec(main, ax)[0]), 10.0, 360.0) / 2.0


static func set_value(main, key: String, v) -> void:
	if from_mw(main):
		return                                 # MoveEye leads (the row is grey)
	var d := norm(main.get("servo_typ"))       # sim-v7-geraet: the saved choice (the standard of the case is not saved by itself)
	if key.begins_with("pan_") and key != "pan_servo_type":
		d["pan_servo_type"] = own(main)["pan_servo_type"]
	d[key] = v
	for ax in ["pan", "tilt"]:
		if key.begins_with(ax + "_"):
			d[ax + "_gewaehlt"] = true          # sim-v7-geraet: from now on the own choice counts (also «std»)
	main.servo_typ = norm(d)
	main._settings_dirty = true
	if key.ends_with("_servo_type") and main.has_method("_apply_simple"):
		main._apply_simple()                   # the fields of «own» appear / disappear at once
	if main.get("kopf_selbst") != null and main.kopf_selbst.has_method("range_changed"):
		main.kopf_selbst.range_changed()


static func add_controls(main) -> void:
	"""Kamerabild → «Kopf (Servos)» → «Servo-Typ ▸»: type for pan and tilt, the own values only with «own» (like MoveEye)"""
	var opts := []
	for t in TYPES:
		opts.append([t, NAMES[t]])
	var ro := func(): return from_mw(main)
	for ax in ["pan", "tilt"]:                 # the order of MoveEye: both types, then the own values (pan, tilt)
		var kt: String = ax + "_servo_type"
		main.add_control("select", kt, LABELS[kt], func(): return value(main, kt), func(v): set_value(main, kt, str(v)), "Kamerabild",
				{"sub": SUB, "options": opts, "ro_tip": RO_TIP})
		main.controls[-1]["ro"] = ro
	for ax in ["pan", "tilt"]:
		for f in ["deg", "min_us", "max_us"]:
			var k: String = ax + "_servo_" + f
			var sl: Array = SLIDER[f]
			main.add_control("slider", k, LABELS[k], func(): return value(main, k), func(v): set_value(main, k, int(v)), "Kamerabild",
					{"sub": SUB, "min": sl[0], "max": sl[1], "step": sl[2], "unit": sl[3], "tip": TIP_OWN, "ro_tip": RO_TIP})
			main.controls[-1]["ro"] = ro
			var axx: String = ax
			main.controls[-1]["only"] = func(): return str(value(main, axx + "_servo_type")) == "custom"
