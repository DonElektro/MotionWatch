extends "res://scripts/roboter_modell.gd"
## Roboter-Labor: Fahrzeuge mit Rädern (Besitzer 21.12.2026, Nr. 46): «Quad» (4 Räder, jedes Rad einzeln an einer Schwinge mit
## Feder) und der «Mover» als Modell (6 Räder, Rocker-Bogie mit Wippen und Differential, Federbeine) - beide mit Mast und
## MoveEye-Kopf (Gehäuse v7, grob), mit echter Fahrdynamik. Der Mover in den normalen Szenen (mover_fahrwerk.gd) bleibt, wie er ist.
##
## Physik (Wahl, begründet): EIN RigidBody3D (Rumpf mit Mast und Kopf; Masse, Schwerpunkt und Trägheit aus den Teilen, Räder
## eingerechnet) + «Raycast-Räder», gerechnet in diesem Skript. Nicht VehicleBody3D: es kennt nur einen Strahl je Rad (fährt
## gegen jede Stufe), keine Wippen, keine Panzer- / Allradlenkung mit 90°, kein Haftwert je Boden und kein Durchdrehen mit
## eigener Raddrehzahl. Nicht ein RigidBody je Rad mit Gelenken: bei 120 Schritten / s wackeln leichte Räder an schweren
## Rümpfen und Gelenke lassen sich nicht sauber federn (gemessen im Segment-Roboter).
##   · Jedes Rad: eine Kugel (Ø = Rad, passt zum Ballonreifen) wird entlang der Federachse nach unten geschoben (cast_motion,
##     Ebene 1 = Gelände). Wo sie anstösst: Einfederung, Berührpunkt und Normale (auch an einer Stufenkante: dann drückt der
##     Boden schräg und der Reifen klettert hoch). Feder (N/mm) + Dämpfer (N·s/m) je Rad.
##   · Reifen: Normalkraft N; Längs- und Querkraft nach Schlupf-Geschwindigkeit, linear bis zum Haftwert μ·N, darüber
##     Gleiten mit dem kleineren Gleitwert (Haftkreis: Längs + Quer zusammen höchstens μ·N). Haft- und Gleitwert, Rollwiderstand
##     und Einsinken je Boden (BODEN; Werte wie draussen hoehle_roboter.gd REIBUNG). Ruhende Räder haften wirklich (kleine
##     Feder am Berührpunkt), sie kriechen nicht den Hang hinunter.
##   · Eigene Drehzahl je Rad (Trägheit ½·m·r²): Motor = Drehzahlregler mit Drehmoment- und Leistungsgrenze, Bremse. Rad
##     und Boden werden zusammen implizit gerechnet (stabil auch bei kleinen Rädern) - zu viel Moment = das Rad dreht durch.
##   · Mover: je Seite eine Hauptwippe (Vorderrad + Bogie), Bogie mit Mittel- und Hinterrad, Differential (links = − rechts).
##     Die Wippen stellen sich so, dass sich die Momente um ihre Drehpunkte ausgleichen (gedämpft, ohne eigene Masse).
##   · Kippen, Überschlagen, Aufsetzen: echt (Kollisionsform Rumpf, Kopf, Anschläge der Räder). Kipp-Reserve: Lot des
##     Schwerpunkts (mit der Beschleunigung, also auch in schnellen Kurven) zur Stützfläche der Räder mit Bodenkontakt.
##   · Vereinfacht: die Räder haben keine eigene Hubmasse (sie sind in der Masse des Rumpfs), die Federachse steht senkrecht im
##     Rumpf (Schwinge nur als Bild). Lite (schwache Geräte): gleiche Rechnung, nur gröber (60 statt 120 Schritte / s im Labor,
##     einfachere Räder) - die Steifigkeiten passen sich der Schrittweite an (nie instabil).
## Koordinaten wie die Laufroboter: X nach vorne, Y nach oben, Z nach rechts; Seite −1 links, +1 rechts. Kennung «q4» / «mover».

const Quality = preload("res://scripts/quality.gd")
const GEH_PFAD := "res://scripts/gehaeuse.gd"      # (load, not preload: the lab on its own in the browser has no device model -> a box)

# Böden: mu = Haftwert, gleit = Gleitwert, roll = Rollwiderstand, v0 = Schlupf (m/s) bis zum Haftwert, sinken = Einsinken (m)
# Haftwerte wie draussen (hoehle_roboter.gd REIBUNG: rock 0.9, scree 0.55, snow 0.35, meadow 0.75, moor 0.5)
const BODEN := {
	"fels": {"mu": 0.9, "gleit": 0.75, "roll": 0.015, "v0": 0.10, "sinken": 0.0, "name": "Fels"},
	"kies": {"mu": 0.55, "gleit": 0.45, "roll": 0.035, "v0": 0.16, "sinken": 0.008, "name": "Kies"},
	"gras": {"mu": 0.75, "gleit": 0.55, "roll": 0.045, "v0": 0.14, "sinken": 0.004, "name": "Gras"},
	"schnee": {"mu": 0.35, "gleit": 0.2, "roll": 0.08, "v0": 0.22, "sinken": 0.03, "name": "Schnee"},
	"schlamm": {"mu": 0.5, "gleit": 0.22, "roll": 0.14, "v0": 0.30, "sinken": 0.05, "name": "Schlamm"},
	"labor": {"mu": 0.85, "gleit": 0.7, "roll": 0.012, "v0": 0.10, "sinken": 0.0, "name": "Laborboden"},
}
# draussen (Bergtal-Zonen, hoehle_roboter.gd) -> Boden
const ZONE_BODEN := {"rock": "fels", "scree": "kies", "snow": "schnee", "glacier": "schnee", "meadow": "gras", "forest": "gras",
		"moor": "schlamm", "road": "fels", "pass": "kies", "hoehle": "fels"}
const LENKARTEN := [["panzer", "Panzerlenkung"], ["auto", "Wie ein Auto (Vorderräder)"], ["allrad", "Allradlenkung (auch seitwärts)"]]
const START_Q := {
	"rad_d": 0.30, "spur": 0.70, "radstand": 0.70, "federweg": 0.12, "mast": 0.50,
	"masse": 14.0, "masse_kopf": 1.5, "masse_rad": 0.9, "sp_hoehe": 0.0, "sp_vor": 0.0,
	"feder": 1.1, "daempfer": 60.0, "moment": 8.0, "leistung": 150.0, "bremse": 12.0, "tempo_max": 2.0,
	"lenkwinkel": 35.0, "haftung": 1.0, "allrad": 1.0, "asr": 1.0,
}
const START_M := {
	"rad_d": 0.30, "spur": 0.84, "radstand": 0.82, "federweg": 0.05, "mast": 0.50,
	"masse": 12.0, "masse_kopf": 1.5, "masse_rad": 0.9, "sp_hoehe": 0.0, "sp_vor": 0.0,
	"feder": 1.75, "daempfer": 60.0, "moment": 6.0, "leistung": 100.0, "bremse": 10.0, "tempo_max": 1.5,
	"lenkwinkel": 35.0, "haftung": 1.0, "allrad": 1.0, "asr": 1.0,
}
const GRENZEN_F := {
	"rad_d": [0.12, 0.60], "spur": [0.40, 1.40], "radstand": [0.40, 1.60], "federweg": [0.02, 0.30], "mast": [0.15, 1.50],
	"masse": [2.0, 120.0], "masse_kopf": [0.2, 6.0], "masse_rad": [0.1, 6.0], "sp_hoehe": [-0.15, 1.0], "sp_vor": [-0.4, 0.4],
	"feder": [0.2, 12.0], "daempfer": [2.0, 600.0], "moment": [0.5, 60.0], "leistung": [10.0, 2000.0], "bremse": [0.5, 100.0],
	"tempo_max": [0.2, 6.0], "lenkwinkel": [10.0, 45.0], "haftung": [0.3, 1.5], "allrad": [0.0, 1.0], "asr": [0.0, 1.0],
}
# Regler im Labor: [key, Name, Einheit, Schritt] (Namen gehen durch T.t)
const FORM_F := [["rad_d", "Radgrösse (Durchmesser)", "m", 0.01], ["spur", "Spurbreite", "m", 0.01], ["radstand", "Radstand", "m", 0.01],
	["federweg", "Federweg", "m", 0.005], ["mast", "Mast des Kopfs", "m", 0.01], ["masse", "Masse des Rumpfs", "kg", 0.1],
	["masse_kopf", "Masse Kopf mit Mast", "kg", 0.05], ["masse_rad", "Masse je Rad", "kg", 0.05]]
const ANTRIEB_F := [["moment", "Drehmoment je Motor", "N·m", 0.5], ["leistung", "Leistung je Motor", "W", 10.0],
	["bremse", "Bremsmoment je Rad", "N·m", 0.5], ["tempo_max", "Höchsttempo", "m/s", 0.1], ["lenkwinkel", "Lenkwinkel (Auto)", "°", 1.0]]
const SCHWER_F := [["sp_hoehe", "Schwerpunkt höher / tiefer", "m", 0.01], ["sp_vor", "Schwerpunkt vor / zurück", "m", 0.01]]
const RUMPF_H := 0.16                  # Höhe des Rumpfs (m)
const RAD_B_ANTEIL := 0.42             # Reifenbreite = Anteil des Durchmessers
const RUHE_ANTEIL := 0.35              # Einfederung im Stand (Anteil des Federwegs) mit den Startwerten
const KA := 2500.0                     # N/m: Haft-Feder am Berührpunkt (ruhende Räder haften)
const KIPP_WARNUNG := 10.0             # °: darunter «Kippgefahr»
const INNEN_MAX := 1.134464            # rad (65°): weiter schlägt das kurveninnere Rad nie ein (Auto-Lenkung)
const LENK_TEMPO := 360.0              # °/s: Lenk-Servo
const U_AKKU := 14.8                   # V (4 Zellen): Strom = Leistung / Spannung
const SEITEN := {"vl": "vorne links", "vr": "vorne rechts", "ml": "Mitte links", "mr": "Mitte rechts", "hl": "hinten links", "hr": "hinten rechts"}

var fahrzeug := true                   # (hoehle_roboter.gd, roboter_labor.gd: «ist ein Fahrzeug»)
var art := "q4"                        # q4 | mover
var chassis: RigidBody3D = null
var raeder: Array = []                 # see _rad()
var lenkung := "auto"                  # panzer | auto | allrad (bew.gang)
var befehl := Vector3.ZERO             # (vx m/s, vz m/s (+ rechts), wz rad/s (+ links)) - set by roboter_fahrzeug_bewegung.gd
var bremsen := true                    # no drive command: hold
var vereinfacht := false               # Lite
var kipp_reserve := 0.0                # m (Lot des Schwerpunkts zum Rand der Stützfläche; innen +)
var kipp_winkel := 0.0                 # ° bis zum Kippen (aus Reserve und Schwerpunkthöhe)
var kipp_warnung := false
var gekippt := false
var kontakte := 0
var neigung := Vector2.ZERO            # (Nicken + = Nase hoch, Rollen + = rechts tiefer) in °
var tempo := 0.0                       # m/s vorwärts (Rumpf)
var leistung_jetzt := 0.0              # W, alle Motoren
var stuetz := PackedVector2Array()     # support polygon (world x / z) for the display
var lot := Vector3.ZERO                # where the plumb line of the centre of mass meets the ground (world)
var com_lokal := Vector3.ZERO
var wippe := 0.0                       # Mover: Differential (rad), links = +, rechts = −
var bogie := [0.0, 0.0]                # Mover: Bogie links / rechts (rad)
var h_mitte := 0.27                    # m: Rumpfmitte über dem Boden im Stand
var _q: PhysicsShapeQueryParameters3D
var _kugel: SphereShape3D
var _acc := Vector3.ZERO
var _v_alt := Vector3.ZERO
var _kopf_basis: Node3D = null
var _mat_cache := {}


func _init() -> void:
	p = START_Q.duplicate()
	bp = p.duplicate()


static func start_werte(a: String) -> Dictionary:
	var d: Dictionary = (START_M if a == "mover" else START_Q).duplicate()
	var nr := 6 if a == "mover" else 4
	d["feder_rad"] = []
	d["daempfer_rad"] = []
	for i in nr:
		(d["feder_rad"] as Array).append(float(d["feder"]))
		(d["daempfer_rad"] as Array).append(float(d["daempfer"]))
	return d


func setze_art(a: String) -> void:
	"""Quad («q4») oder Mover («mover») mit den Startwerten (das Labor legt die gespeicherten darüber)"""
	art = "mover" if a == "mover" else "q4"
	p = start_werte(art)
	bp = p.duplicate(true)


func grenzen() -> Dictionary:
	return GRENZEN_F


func rad_zahl() -> int:
	return 6 if art == "mover" else 4


func rad_namen() -> Array:
	"""Kennungen der Räder in der Reihenfolge von «raeder» (auch vor dem Aufbau: das Bedienfeld entsteht zuerst)"""
	return ["vl", "vr", "ml", "mr", "hl", "hr"] if art == "mover" else ["vl", "vr", "hl", "hr"]


# ---- what the lab / the cave ask every robot -------------------------------------------------------------------------------
func n() -> int:
	return 2                            # «Achsen» (the camera of the lab sizes the view with n() × pitch_len())


func ring_ok() -> bool:
	return false


func u(k: String) -> float:
	return float(bp.get(k, 0.0))


func pitch_len() -> float:
	return float(bp["radstand"]) * 0.75


func run_len() -> float:
	return 0.0


func actuator_count() -> int:
	"""Motoren + Lenk-Servos + Kamera-Schwenk"""
	return rad_zahl() + lenk_servos() + 1


func lenk_servos() -> int:
	return 0 if lenkung == "panzer" else (2 if lenkung == "auto" else rad_zahl())


func set_param(k: String, v) -> void:
	if k.begins_with("feder_") or k.begins_with("daempfer_"):    # «feder_2» = Feder von Rad 2 (N/mm)
		var parts := k.split("_")
		if parts.size() == 2 and parts[1].is_valid_int():
			var arr_k := parts[0] + "_rad"
			var i := int(parts[1])
			var g: Array = GRENZEN_F[parts[0]]
			if p.has(arr_k) and i >= 0 and i < (p[arr_k] as Array).size():
				(p[arr_k] as Array)[i] = clampf(float(v), float(g[0]), float(g[1]))
				bp[arr_k] = (p[arr_k] as Array).duplicate()
		return
	if not p.has(k):
		return
	var g = GRENZEN_F.get(k, null)
	var val := float(v)
	if g != null:
		val = clampf(val, float(g[0]), float(g[1]))
	p[k] = val
	if k in ["feder", "daempfer"]:                    # the global slider: all wheels the same
		var arr: Array = []
		for i in rad_zahl():
			arr.append(val)
		p[k + "_rad"] = arr
		bp[k + "_rad"] = arr.duplicate()
	if k in LIVE:
		bp[k] = val


const LIVE := ["feder", "daempfer", "moment", "leistung", "bremse", "tempo_max", "lenkwinkel", "haftung", "allrad", "asr"]   # no rebuild needed


func braucht_neubau(k: String) -> bool:
	return not (k in LIVE or k.begins_with("feder_") or k.begins_with("daempfer_"))


# ---- Geometrie -----------------------------------------------------------------------------------------------------------
func r() -> float:
	return float(bp["rad_d"]) * 0.5


func rad_b() -> float:
	return float(bp["rad_d"]) * RAD_B_ANTEIL


func bodenfreiheit() -> float:
	if art == "mover":
		return r() * 4.0 / 3.0                       # wie mover_fahrwerk.gd: Rad Ø 30 cm, Unterseite 20 cm
	return r() * 0.5 + float(bp["federweg"]) * 0.75 + 0.02


func rumpf_mass() -> Vector3:
	"""Länge, Höhe, Breite des Rumpfs (m)"""
	var sp := float(bp["spur"])
	var w := maxf(0.16, sp - rad_b() - (0.16 if art == "mover" else 0.07))
	var l := float(bp["radstand"]) * (0.92 if art == "mover" else 0.85) + 0.06
	return Vector3(l, RUMPF_H, w)


func _rad_x() -> Array:
	var L := float(bp["radstand"])
	if art == "mover":
		var k := L / 0.82                              # mover_fahrwerk.gd: vorne 0.42, Mitte 0, hinten −0.40 (Radstand 0.82)
		return [0.42 * k, 0.0, -0.40 * k]
	return [L * 0.5, -L * 0.5]


func y_rad_ruhe() -> float:
	"""Radmitte im Stand (Rumpf-Koordinaten)"""
	return r() - h_mitte


func _wippen_geo(s: int) -> Dictionary:
	"""Mover: Drehpunkte und Hebel (Rumpf-Koordinaten, ohne Drehung); mover_fahrwerk.gd PIV / BOG, mit Radstand skaliert"""
	var k := float(bp["radstand"]) / 0.82
	var kr := r() / 0.15
	var piv := Vector2(0.04 * k, 0.29 * kr - h_mitte)
	var bog := Vector2(-0.20 * k, 0.22 * kr - h_mitte)
	var xs: Array = _rad_x()
	var yw := y_rad_ruhe()
	return {"piv": piv, "bog": bog, "f": Vector2(xs[0], yw) - piv, "b": bog - piv, "m": Vector2(xs[1], yw) - bog, "h": Vector2(xs[2], yw) - bog, "s": s}


static func _dreh(v: Vector2, a: float) -> Vector2:
	return Vector2(v.x * cos(a) - v.y * sin(a), v.x * sin(a) + v.y * cos(a))


func rad_ruhe_lokal(i: int) -> Vector3:
	"""wo die Mitte von Rad i im Stand sitzt (Rumpf-Koordinaten, mit den Wippen von jetzt)"""
	var w: Dictionary = raeder[i]
	var s: int = w["s"]
	var z := s * float(bp["spur"]) * 0.5
	if art != "mover":
		return Vector3(float(w["x"]), y_rad_ruhe(), z)
	var g := _wippen_geo(s)
	var rho := wippe * (1.0 if s < 0 else -1.0)
	var be: float = bogie[0 if s < 0 else 1]
	var piv: Vector2 = g["piv"]
	var bp2: Vector2 = piv + _dreh(g["b"], rho)
	var q := Vector2.ZERO
	match str(w["achse"]):
		"v":
			q = piv + _dreh(g["f"], rho)
		"m":
			q = bp2 + _dreh(g["m"], rho + be)
		_:
			q = bp2 + _dreh(g["h"], rho + be)
	return Vector3(q.x, q.y, z)


func feder_oben_lokal(i: int) -> Vector3:
	"""der obere Anschlag der Federachse von Rad i (ganz eingefedert)"""
	return rad_ruhe_lokal(i) + Vector3(0, float(bp["federweg"]) * (1.0 - RUHE_ANTEIL), 0)


# ---- Aufbau --------------------------------------------------------------------------------------------------------------
func clear() -> void:
	for c in get_children():
		remove_child(c)
		c.free()
	bodies = []
	servos = []
	seg_body = []
	fk_order = []
	collide = {}
	_excl = []
	pan_servo = -1
	cam_head = null
	robot_cam = null
	chassis = null
	raeder = []
	_kopf_basis = null
	built_ok = false


func build(at: Transform3D, _angles := {}) -> void:
	clear()
	bp = p.duplicate(true)
	root_xf = at
	vereinfacht = Quality.lite()
	h_mitte = bodenfreiheit() + RUMPF_H * 0.5
	wippe = 0.0
	bogie = [0.0, 0.0]
	var rm := rumpf_mass()
	var nr := rad_zahl()
	var xs: Array = _rad_x()
	var achsen := ["v", "m", "h"] if art == "mover" else ["v", "h"]
	raeder = []
	for ai in range(xs.size()):
		for s in [-1, 1]:
			raeder.append(_rad(raeder.size(), float(xs[ai]), s, achsen[ai]))
	# the body: one rigid body (Rumpf + Mast + Kopf), masses of the wheels inside
	var rb := RigidBody3D.new()
	rb.name = "rumpf"
	rb.collision_layer = LAYER_ROBOTER
	rb.collision_mask = LAYER_GELAENDE
	rb.can_sleep = false
	rb.contact_monitor = true
	rb.max_contacts_reported = 8
	rb.linear_damp_mode = RigidBody3D.DAMP_MODE_REPLACE
	rb.angular_damp_mode = RigidBody3D.DAMP_MODE_REPLACE
	rb.linear_damp = 0.0
	rb.angular_damp = 0.05
	var pm := PhysicsMaterial.new()
	pm.friction = 0.6
	rb.physics_material_override = pm
	add_child(rb)
	chassis = rb
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = rm
	cs.shape = bs
	rb.add_child(cs)
	# head on the mast: collides too (on its back / side after a roll-over)
	var mx := _mast_x()
	var mast := float(bp["mast"])
	var hs := CollisionShape3D.new()
	var hb := BoxShape3D.new()
	hb.size = Vector3(0.12, 0.18, 0.12)
	hs.shape = hb
	hs.position = Vector3(mx, RUMPF_H * 0.5 + mast + 0.09, 0)
	rb.add_child(hs)
	if art != "mover":                                # Quad: stops of the swing arms (a wheel that bottoms out stands on its stop)
		for i in nr:
			var ss := CollisionShape3D.new()
			var sp := SphereShape3D.new()
			sp.radius = r() * 0.9
			ss.shape = sp
			ss.position = feder_oben_lokal(i)
			rb.add_child(ss)
	_massen()
	_bild_rumpf(rb, rm)
	for i in nr:
		_bild_rad(rb, i)
	_bild_kopf(rb)
	bodies.append({"rb": rb, "kind": "seg", "seg": 0, "side": 0, "off": Transform3D(), "mis": [], "col": FARBE["koerper"], "cs": cs})
	seg_body = [0, 0]
	total_mass = rb.mass
	_kugel = SphereShape3D.new()
	_kugel.radius = r()
	_q = PhysicsShapeQueryParameters3D.new()
	_q.shape = _kugel
	_q.collision_mask = LAYER_GELAENDE
	_q.exclude = [rb.get_rid()]
	place(true)
	built_ok = true


func _rad(i: int, x: float, s: int, achse: String) -> Dictionary:
	var key := achse + ("l" if s < 0 else "r")
	return {"i": i, "x": x, "s": s, "achse": achse, "key": key, "phi": 0.0, "phi_t": 0.0, "w": 0.0, "spin": 0.0, "v_t": 0.0,
			"comp": 0.0, "comp_alt": 0.0, "fs": 0.0, "fn": 0.0, "fx": 0.0, "fy": 0.0, "schlupf": 0.0, "boden": "", "kontakt": false,
			"pc": Vector3.ZERO, "nrm": Vector3.UP, "oy": 0.0, "f_lokal": Vector3.ZERO, "ex": 0.0, "ey": 0.0, "T": 0.0, "P": 0.0, "mitte": Vector3.ZERO,
			"knoten": null, "lenk": null, "dreh": null, "arm": null, "feder": null, "gleitet": false}


func _mast_x() -> float:
	return rumpf_mass().x * (0.25 if art == "mover" else 0.3)


func _massen() -> void:
	"""Masse, Schwerpunkt (aus Rumpf, Kopf mit Mast, Rädern + Verschiebung) und Trägheit"""
	var rm := rumpf_mass()
	var m_r := float(bp["masse"])
	var m_k := float(bp["masse_kopf"])
	var m_w := float(bp["masse_rad"])
	var teile := [[m_r, Vector3.ZERO], [m_k, Vector3(_mast_x(), RUMPF_H * 0.5 + float(bp["mast"]) * 0.75, 0)]]
	for i in raeder.size():
		teile.append([m_w, rad_ruhe_lokal(i)])
	var M := 0.0
	var s := Vector3.ZERO
	for t in teile:
		M += float(t[0])
		s += (t[1] as Vector3) * float(t[0])
	var c := s / M + Vector3(float(bp["sp_vor"]), float(bp["sp_hoehe"]), 0)
	com_lokal = c
	var I := Vector3(m_r * (rm.y * rm.y + rm.z * rm.z) / 12.0, m_r * (rm.x * rm.x + rm.z * rm.z) / 12.0, m_r * (rm.x * rm.x + rm.y * rm.y) / 12.0)
	for t in teile:
		var d: Vector3 = (t[1] as Vector3) - c
		var m := float(t[0])
		I += Vector3(m * (d.y * d.y + d.z * d.z), m * (d.x * d.x + d.z * d.z), m * (d.x * d.x + d.y * d.y))
	chassis.mass = M
	chassis.center_of_mass_mode = RigidBody3D.CENTER_OF_MASS_MODE_CUSTOM
	chassis.center_of_mass = c
	chassis.inertia = I
	total_mass = M


func traegheit() -> Vector3:
	return chassis.inertia if chassis != null else Vector3.ZERO


# ---- Bild ------------------------------------------------------------------------------------------------------------------
func _mat(col: Color, rough := 0.8, metal := 0.0) -> StandardMaterial3D:
	var k := "%s|%.2f|%.2f" % [col.to_html(), rough, metal]
	if _mat_cache.has(k):
		return _mat_cache[k]
	var m := StandardMaterial3D.new()
	m.albedo_color = col
	m.roughness = rough
	m.metallic = metal
	_mat_cache[k] = m
	return m


func _mi(parent: Node3D, mesh: Mesh, xf: Transform3D, mat: Material) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	mi.transform = xf
	mi.material_override = mat
	parent.add_child(mi)
	return mi


func _bild_rumpf(rb: RigidBody3D, rm: Vector3) -> void:
	var dunkel := _mat(Color(0.25, 0.27, 0.22))          # wie der Rumpf des Movers (mover_fahrwerk.gd)
	var bm := BoxMesh.new()
	bm.size = rm
	_mi(rb, bm, Transform3D(), dunkel)
	var ob := BoxMesh.new()                               # vorne: oranger Balken wie beim Mover
	ob.size = Vector3(0.05, 0.05, rm.z * 0.45)
	_mi(rb, ob, Transform3D(Basis(), Vector3(rm.x * 0.5 - 0.02, RUMPF_H * 0.5 - 0.005, 0)), _mat(Color(0.9, 0.55, 0.1)))
	var deck := BoxMesh.new()
	deck.size = Vector3(rm.x * 0.6, 0.006, rm.z * 0.7)
	_mi(rb, deck, Transform3D(Basis(), Vector3(-rm.x * 0.1, RUMPF_H * 0.5 + 0.003, 0)), _mat(Color(0.18, 0.19, 0.17)))
	if art == "mover":                                   # das Differential oben auf dem Rumpf
		var db := BoxMesh.new()
		db.size = Vector3(0.04, 0.03, float(bp["spur"]) * 0.82)
		var d := _mi(rb, db, Transform3D(Basis(), Vector3(-0.12 * float(bp["radstand"]) / 0.82, RUMPF_H * 0.5 + 0.03, 0)), _mat(Color(0.45, 0.45, 0.47), 0.5, 0.4))
		d.name = "differential"


func _bild_rad(rb: RigidBody3D, i: int) -> void:
	var w: Dictionary = raeder[i]
	var rr := r()
	var lite := vereinfacht
	var reifen := _mat(Color(0.08, 0.08, 0.08), 0.95)
	var felge := _mat(Color(0.55, 0.56, 0.58), 0.4, 0.5)
	var k := Node3D.new()                               # position = wheel centre (follows the spring)
	k.name = "rad_" + str(w["key"])
	rb.add_child(k)
	var lenk := Node3D.new()                            # steering (about Y)
	k.add_child(lenk)
	var dreh := Node3D.new()                            # spinning (about Z)
	lenk.add_child(dreh)
	var cy := CylinderMesh.new()
	cy.top_radius = rr
	cy.bottom_radius = rr
	cy.height = rad_b()
	cy.radial_segments = 14 if lite else 28
	cy.rings = 1
	_mi(dreh, cy, Transform3D(Basis(Vector3.RIGHT, PI * 0.5), Vector3.ZERO), reifen)
	var hub := CylinderMesh.new()
	hub.top_radius = rr * 0.45
	hub.bottom_radius = rr * 0.45
	hub.height = rad_b() + 0.006
	hub.radial_segments = 10 if lite else 16
	_mi(dreh, hub, Transform3D(Basis(Vector3.RIGHT, PI * 0.5), Vector3.ZERO), felge)
	if not lite:                                         # Stollen: zeigen, dass sich das Rad dreht
		var st := BoxMesh.new()
		st.size = Vector3(rr * 0.16, rr * 0.08, rad_b() * 0.96)
		for j in 12:
			var a := TAU * j / 12.0
			_mi(dreh, st, Transform3D(Basis(Vector3.BACK, a), Vector3(cos(a + PI * 0.5), sin(a + PI * 0.5), 0) * rr * 0.99), reifen)
	var sp := BoxMesh.new()                             # one spoke in colour: the turning is visible also without lugs
	sp.size = Vector3(rr * 0.9, rr * 0.12, rad_b() + 0.01)
	_mi(dreh, sp, Transform3D(), _mat(Color(0.9, 0.55, 0.1)))
	w["knoten"] = k
	w["lenk"] = lenk
	w["dreh"] = dreh
	if art == "mover":
		return
	# Quad: swing arm (Schwinge) from the body to the hub, with a spring
	var arm := MeshInstance3D.new()
	var am := BoxMesh.new()
	am.size = Vector3(1, 0.035, 0.035)
	arm.mesh = am
	arm.material_override = _mat(Color(0.45, 0.45, 0.47), 0.5, 0.4)
	rb.add_child(arm)
	w["arm"] = arm
	var fe := MeshInstance3D.new()
	var fm := CylinderMesh.new()
	fm.top_radius = 0.018
	fm.bottom_radius = 0.018
	fm.height = 1.0
	fm.radial_segments = 8
	fe.mesh = fm
	fe.material_override = _mat(Color(0.85, 0.75, 0.15), 0.6)
	rb.add_child(fe)
	w["feder"] = fe


func _bild_kopf(rb: RigidBody3D) -> void:
	"""Mast + MoveEye-Kopf (Gehäuse v7 grob wie am Gerät in der Szene; fehlt es: ein Kasten)"""
	var mx := _mast_x()
	var mast := float(bp["mast"])
	var top := RUMPF_H * 0.5 + mast
	var mm := CylinderMesh.new()
	mm.top_radius = 0.015
	mm.bottom_radius = 0.018
	mm.height = mast
	_mi(rb, mm, Transform3D(Basis(), Vector3(mx, RUMPF_H * 0.5 + mast * 0.5, 0)), _mat(Color(0.45, 0.45, 0.47), 0.5, 0.4))
	cam_head = Node3D.new()                            # pan (about Y), forward = +X
	cam_head.name = "kamerakopf"
	rb.add_child(cam_head)
	var GEH = load(GEH_PFAD) if ResourceLoader.exists(GEH_PFAD) else null
	var g7: Dictionary = GEH.geraet() if GEH != null else {}
	var achse := 0.1623
	if not g7.is_empty():
		achse = float(g7.get("kippachse_ueber_boden_m", achse))
	cam_head.position = Vector3(mx, top, 0)
	var dev := Node3D.new()                            # the device: front = −Z there, +X here
	dev.rotation = Vector3(0, -PI * 0.5, 0)
	cam_head.add_child(dev)
	var tilt := Node3D.new()
	tilt.position = Vector3(0, achse, 0)
	dev.add_child(tilt)
	var ok := false
	var man: Dictionary = GEH.modell7() if GEH != null else {}
	if not g7.is_empty() and not man.is_empty():
		var ms: Dictionary = GEH.load_v7(str(g7["grob"]["datei"]), g7)
		if not ms.is_empty():
			var L: Dictionary = GEH.place_v7(g7, man, ms, tilt, tilt, tilt, GEH.materials7(man), true, 0.0, 150.0,
					GeometryInstance3D.SHADOW_CASTING_SETTING_ON, false, 1)
			ok = not (L["alle"] as Array).is_empty()
			GEH.show_regen(L, false)                    # without the rain hood (as delivered)
	if not ok:
		var kb := BoxMesh.new()
		kb.size = Vector3(0.11, 0.13, 0.12)
		_mi(tilt, kb, Transform3D(), _mat(Color(0.6, 0.62, 0.64)))
		var ln := CylinderMesh.new()
		ln.top_radius = 0.02
		ln.bottom_radius = 0.02
		ln.height = 0.02
		_mi(tilt, ln, Transform3D(Basis(Vector3.RIGHT, PI * 0.5), Vector3(0, 0.01, -0.065)), _mat(Color("#378add")))
	_kopf_basis = dev
	robot_cam = Node3D.new()                           # looks −Z like a Camera3D: turned to +X of the vehicle
	robot_cam.name = "roboterkamera"
	robot_cam.position = Vector3(0.07, achse + 0.015, 0)
	robot_cam.rotation = Vector3(0, -PI * 0.5, 0)
	cam_head.add_child(robot_cam)


# ---- an seinen Platz ------------------------------------------------------------------------------------------------------
func rad_last_ruhe() -> Array:
	"""N je Rad im Stand auf ebenem Boden, aus Masse und Schwerpunkt (Quad: vorne / hinten nach dem Hebel; Mover: Vorderrad
	und Bogie nach dem Hebel, der Bogie teilt auf Mittel- und Hinterrad)"""
	var gl := 9.81
	if space_rid.is_valid():
		gl = float(PhysicsServer3D.area_get_param(space_rid, PhysicsServer3D.AREA_PARAM_GRAVITY))
	var W := total_mass * gl
	var xs: Array = _rad_x()
	var anteil := {"v": 0.5, "m": 0.0, "h": 0.5}
	if art == "mover":
		var g := _wippen_geo(-1)
		var xb: float = (g["bog"] as Vector2).x
		var av := clampf((com_lokal.x - xb) / maxf(float(xs[0]) - xb, 0.05), 0.0, 1.0)
		var lm := absf((g["m"] as Vector2).x)
		var lh := absf((g["h"] as Vector2).x)
		anteil = {"v": av, "m": (1.0 - av) * lh / maxf(lm + lh, 0.01), "h": (1.0 - av) * lm / maxf(lm + lh, 0.01)}
	else:
		var av2 := clampf((com_lokal.x - float(xs[1])) / maxf(float(xs[0]) - float(xs[1]), 0.05), 0.0, 1.0)
		anteil = {"v": av2, "m": 0.0, "h": 1.0 - av2}
	var out := []
	for w in raeder:
		out.append(W * float(anteil[str(w["achse"])]) * 0.5)
	return out


func ruhe_einfederung() -> Array:
	"""Einfederung je Rad im Stand (m): Last / Federrate, höchstens der Federweg (dann steht es auf dem Anschlag)"""
	var last := rad_last_ruhe()
	var out := []
	for i in raeder.size():
		var k := float(bp["feder_rad"][i]) * 1000.0 if bp.has("feder_rad") else float(bp["feder"]) * 1000.0
		out.append(clampf(float(last[i]) / maxf(k, 1.0), 0.0, float(bp["federweg"])))
	return out


func place(_snap_cmd := true) -> void:
	"""steht im Stand an root_xf: Räder auf dem Boden, keine Geschwindigkeit, die Federn so weit eingefedert, wie Masse und
	Federrate es verlangen (kein Sprung, auch mit harter oder weicher Feder)"""
	if chassis == null:
		return
	wippe = 0.0
	bogie = [0.0, 0.0]
	var ein := ruhe_einfederung()
	var fw := float(bp["federweg"])
	var mittel := 0.0
	var vorne := 0.0
	var hinten := 0.0
	for i in raeder.size():
		mittel += float(ein[i]) / float(raeder.size())
		if str(raeder[i]["achse"]) == "v":
			vorne += float(ein[i]) * 0.5
		elif str(raeder[i]["achse"]) == "h":
			hinten += float(ein[i]) * 0.5
	# (rest position of the wheels = RUHE_ANTEIL of the stroke: more compression = the body sits lower)
	var nick := atan2(hinten - vorne, float(bp["radstand"])) if art != "mover" else 0.0
	var xf := root_xf * Transform3D(Basis(Vector3(0, 0, 1), nick), Vector3(0, h_mitte - (mittel - fw * RUHE_ANTEIL) + 0.001, 0))
	xf.basis = xf.basis.orthonormalized()
	chassis.global_transform = xf
	chassis.linear_velocity = Vector3.ZERO
	chassis.angular_velocity = Vector3.ZERO
	if chassis.is_inside_tree():
		PhysicsServer3D.body_set_state(chassis.get_rid(), PhysicsServer3D.BODY_STATE_TRANSFORM, xf)
		PhysicsServer3D.body_set_state(chassis.get_rid(), PhysicsServer3D.BODY_STATE_LINEAR_VELOCITY, Vector3.ZERO)
		PhysicsServer3D.body_set_state(chassis.get_rid(), PhysicsServer3D.BODY_STATE_ANGULAR_VELOCITY, Vector3.ZERO)
	for w in raeder:
		w["w"] = 0.0
		w["e"] = [Vector2.ZERO, Vector2.ZERO]
		w["kraefte"] = []
		w["fax"] = 0.0
		w["zug"] = 0.0
		w["steil"] = false
		w["am_boden"] = true
		w["comp"] = float(ein[int(w["i"])])
		w["comp_alt"] = w["comp"]
		w["oy"] = feder_oben_lokal(int(w["i"])).y
		w["phi"] = 0.0
		w["phi_t"] = 0.0
	_v_alt = Vector3.ZERO
	_acc = Vector3.ZERO
	gekippt = false
	latch["state"] = "open"
	_bild_raeder()
	if hold:
		set_hold(true)


func set_hold(on: bool) -> void:
	"""«Festhalten»: der Rumpf bleibt in der Luft stehen (die Räder hängen)"""
	hold = on
	if chassis == null:
		return
	chassis.freeze_mode = RigidBody3D.FREEZE_MODE_STATIC
	chassis.freeze = on


func set_target(id: String, deg: float) -> void:
	if id == "pan" and cam_head != null:
		cam_head.rotation.y = deg_to_rad(clampf(deg, -170.0, 170.0))


func targets() -> Dictionary:
	return {}


func servo_index(_id: String) -> int:
	return -1


func coupling_error() -> Array:
	return [99.0, 180.0, Vector3.ZERO, Vector3.ZERO]


func unlock() -> void:
	latch["state"] = "open"


func _latch_step(_dt: float) -> void:
	latch["state"] = "open"


func overloaded() -> Array:
	"""Motoren am Anschlag (volles Moment) - wie «überlastete Servos» der Laufroboter"""
	var out := []
	for w in raeder:
		if absf(float(w["T"])) > _t_motor(w) * 0.98 and _t_motor(w) > 0.0 and not bremsen:
			out.append("motor_" + str(w["key"]))
	return out


func colliding_names() -> Array:
	return []


func ground_contacts() -> int:
	return kontakte


func body_xf() -> Transform3D:
	return chassis.global_transform if chassis != null else root_xf


func segment_xf(_i: int) -> Transform3D:
	return body_xf()


func legs() -> Array:
	return []


func com() -> Vector3:
	if chassis == null:
		return root_xf.origin
	return chassis.global_transform * chassis.center_of_mass


func max_speed() -> float:
	return chassis.linear_velocity.length() if chassis != null else 0.0


func feet_on_ground() -> Array:
	var out := []
	for w in raeder:
		if bool(w["kontakt"]):
			out.append(w["pc"])
	return out


func contact_points(_kinds := []) -> Array:
	return feet_on_ground()


# ---- Lenkung und Fahrbefehl --------------------------------------------------------------------------------------------------
func lenkbar(w: Dictionary) -> bool:
	match lenkung:
		"panzer":
			return false
		"auto":
			return str(w["achse"]) == "v"
	return true


func lenk_max(w: Dictionary) -> float:
	if not lenkbar(w):
		return 0.0
	return lenk_innen_max() if lenkung == "auto" else PI * 0.5


func achs_abstand() -> float:
	"""Auto-Lenkung: von der Linie ohne Querschlupf (Mitte der nicht gelenkten Räder) bis zur gelenkten Achse (m)"""
	var xs: Array = _rad_x()
	return maxf(0.05, float(xs[0]) - _x_ref())


func wende_radius() -> float:
	"""Auto-Lenkung, voller Einschlag: Radius der Kurve (m), gemessen an der Linie ohne Querschlupf in der Fahrzeugmitte.
	Der Regler «Lenkwinkel» gilt für die MITTE der gelenkten Achse (Einspur-Modell): R = Achsabstand / tan(Lenkwinkel).
	Echte Ackermann-Geometrie: das innere Rad schlägt mehr ein (arctan(L / (R − Spur / 2))), das äussere weniger; das
	innere höchstens INNEN_MAX (65°) - nur bei sehr breiter Spur und kurzem Radstand wird der Radius dadurch grösser."""
	var L := achs_abstand()
	var R := L / tan(deg_to_rad(clampf(float(bp["lenkwinkel"]), 1.0, 89.0)))
	return maxf(R, float(bp["spur"]) * 0.5 + L / tan(INNEN_MAX))


func lenk_innen_max() -> float:
	"""so weit schlägt das kurveninnere Vorderrad beim vollen Einschlag ein (rad)"""
	return atan2(achs_abstand(), wende_radius() - float(bp["spur"]) * 0.5)


func angetrieben(w: Dictionary) -> bool:
	"""Allrad (4WD / alle 6) oder Heck (2WD: Quad nur hinten, Mover ohne Vorderräder); Panzerlenkung braucht alle Räder"""
	if float(bp["allrad"]) >= 0.5 or lenkung == "panzer":
		return true
	return str(w["achse"]) != "v"                     # Hinterrad- (Mover: Mittel- und Hinterrad-) Antrieb


func _x_ref() -> float:
	"""Auto-Lenkung: die Linie ohne Querschlupf = Mitte der nicht gelenkten Räder"""
	var s := 0.0
	var k := 0
	for w in raeder:
		if not lenkbar(w):
			s += float(w["x"])
			k += 1
	return s / float(k) if k > 0 else 0.0


func ziele_rechnen() -> void:
	"""aus befehl (vx, vz, wz) für jedes Rad Lenkwinkel und Tempo (m/s am Umfang)"""
	var vx := befehl.x
	var vz := befehl.y
	var wz := befehl.z
	if lenkung == "auto":
		vz = wz * _x_ref()                           # rear axle (fixed wheels) rolls without side slip
	var vmax := float(bp["tempo_max"])
	var out := []
	var groesste := 0.0
	for w in raeder:
		var lz := float(w["s"]) * float(bp["spur"]) * 0.5
		var lx := float(w["x"])
		var vix := vx + wz * lz
		var viz := vz - wz * lx
		var phi := 0.0
		var v := vix
		if lenkbar(w) and Vector2(vix, viz).length() > 0.005:
			phi = atan2(-viz, vix)
			v = Vector2(vix, viz).length()
			if absf(phi) > PI * 0.5 + 0.01:
				phi -= signf(phi) * PI
				v = -v
			var lm := lenk_max(w)
			phi = clampf(phi, -lm, lm)
		elif lenkbar(w):
			phi = float(w["phi_t"])                    # standing: keep the angle
		out.append([phi, v])
		groesste = maxf(groesste, absf(v))
	var k := vmax / groesste if groesste > vmax else 1.0
	for i in raeder.size():
		raeder[i]["phi_t"] = out[i][0]
		raeder[i]["v_t"] = out[i][1] * k


func _t_motor(w: Dictionary) -> float:
	if not angetrieben(w):
		return 0.0
	var tm := float(bp["moment"])
	var wv := absf(float(w["w"]))
	return minf(tm, float(bp["leistung"]) / maxf(wv, 0.5)) if wv > 0.5 else tm


# ---- Physik-Schritt ---------------------------------------------------------------------------------------------------------
func step(dt: float) -> void:
	if not built_ok or chassis == null or hold:
		return
	_tick += 1
	if not space_rid.is_valid():
		return
	var st := PhysicsServer3D.space_get_direct_state(space_rid)
	if st == null:
		return
	var xf := chassis.global_transform
	var bas := xf.basis.orthonormalized()
	var up := bas.y
	var fwd := bas.x
	var c_w := xf * chassis.center_of_mass
	var v := chassis.linear_velocity
	var om := chassis.angular_velocity
	var g := Vector3(0, -PhysicsServer3D.area_get_param(space_rid, PhysicsServer3D.AREA_PARAM_GRAVITY), 0)
	var gl := maxf(0.5, g.length())
	ziele_rechnen()
	if art == "mover":
		_wippen_step(dt)
	var fw := float(bp["federweg"])
	var rr := r()
	var iw := 0.5 * float(bp["masse_rad"]) * rr * rr + 2.0e-3   # + Motor / Getriebe
	var haft := float(bp["haftung"])
	var tb := float(bp["bremse"])
	kontakte = 0
	leistung_jetzt = 0.0
	total_current = 0.0
	for w in raeder:
		# steering servo
		w["phi"] = move_toward(float(w["phi"]), float(w["phi_t"]), deg_to_rad(LENK_TEMPO) * dt)
		var ol := feder_oben_lokal(int(w["i"]))
		var oben: Vector3 = xf * ol
		_q.transform = Transform3D(Basis(), oben)
		_q.motion = Vector3.ZERO
		var info0 := st.get_rest_info(_q)                 # already in the ground at the stop: bottomed out
		var res := PackedFloat32Array([1.0, 1.0])
		var tief := 0.0
		if info0.is_empty():
			_q.motion = -up * fw
			res = st.cast_motion(_q)
		else:
			res = PackedFloat32Array([0.0, 0.0])
		var hit := res.size() == 2 and res[1] < 1.0
		var comp := 0.0
		var pc := oben - up * (fw + rr)
		var nrm := up
		var boden := ""
		if hit:
			comp = fw * (1.0 - res[0])
			var info := info0
			if info.is_empty():
				_q.transform = Transform3D(Basis(), oben - up * fw * res[1])
				_q.motion = Vector3.ZERO
				info = st.get_rest_info(_q)
			if not info.is_empty():
				pc = info["point"]
				nrm = (info["normal"] as Vector3).normalized()
				boden = boden_von(instance_from_id(int(info["collider_id"])))
				if not info0.is_empty():
					tief = maxf(0.0, rr - (oben - pc).length())
			else:
				pc = oben - up * (fw * res[0] + rr)
				boden = "labor"
			if nrm.dot(up) < 0.05:
				nrm = up
		w["mitte"] = oben - up * fw * (res[0] if hit else 1.0)
		var bd: Dictionary = BODEN.get(boden, BODEN["labor"])
		w["boden"] = boden
		var kfed := float(bp["feder_rad"][w["i"]]) * 1000.0 if bp.has("feder_rad") else float(bp["feder"]) * 1000.0
		var cdam := float(bp["daempfer_rad"][w["i"]]) if bp.has("daempfer_rad") else float(bp["daempfer"])
		# (Mover: what the rocker moves is not a spring stroke - only the motion against the ground damps)
		var xdot := clampf((comp - float(w["comp_alt"]) + ol.y - float(w["oy"])) / dt, -3.0, 3.0) if hit and bool(w["kontakt"]) else 0.0
		w["comp_alt"] = comp
		w["oy"] = ol.y
		w["comp"] = comp
		var fs := maxf(0.0, kfed * comp + cdam * xdot) if hit else 0.0
		# bottomed out: the tyre itself is pressed in (rubber stop) - along the contact normal, stiff but stable at this step size
		var f_anschlag := Vector3.ZERO
		if tief > 0.0:
			var m_rad := total_mass / float(raeder.size())
			var k_st := minf(kfed * 20.0, 0.2 * m_rad / (dt * dt))
			var vpen := (v + om.cross(pc - c_w)).dot(nrm)
			f_anschlag = nrm * maxf(0.0, k_st * minf(tief, 0.05) - 2.0 * sqrt(k_st * m_rad) * 0.5 * vpen)
		w["fs"] = fs
		var a := iw / dt
		var t_lim := _t_motor(w)
		var wt := float(w["v_t"]) / maxf(rr - float(bd["sinken"]), 0.05)
		var kp := t_lim * 4.0
		if bremsen:
			wt = 0.0
			t_lim += tb
			kp = t_lim * 6.0
		var om_w := float(w["w"])
		if not info0.is_empty() and nrm.dot(up) < 0.5:
			fs = 0.0                                     # against a step face: the spring is not pressed, only the tyre (stop)
			w["fs"] = 0.0
		if fs <= 0.0 and f_anschlag == Vector3.ZERO:
			# in the air: only the motor (and the brake)
			w["kontakt"] = false
			w["f_lokal"] = Vector3.ZERO
			w["fn"] = 0.0
			w["fx"] = 0.0
			w["fy"] = 0.0
			w["ex"] = 0.0
			w["ey"] = 0.0
			w["schlupf"] = 0.0
			var wn := (a * om_w + kp * wt) / (a + kp) if kp > 0.0 else om_w * 0.995
			var tq := kp * (wt - wn)
			if absf(tq) > t_lim:
				tq = signf(tq) * t_lim
				wn = om_w + tq / a
			w["w"] = wn
			w["T"] = tq
			w["P"] = tq * wn
			continue
		if fs > 0.0:
			kontakte += 1
		w["kontakt"] = fs > 0.0
		var cosn := maxf(nrm.dot(up), 0.5)
		var fn := fs / cosn
		w["fn"] = fn
		w["pc"] = pc
		w["nrm"] = nrm
		# wheel frame on the ground
		var phi := float(w["phi"])
		var h := (fwd * cos(phi) - bas.z * sin(phi))
		# rolling direction at the contact = axle × (contact -> hub): on the ground forward, at a step face upward
		var achse := up.cross(h).normalized()               # (to the left)
		var rv: Vector3 = (w["mitte"] as Vector3) - pc
		if rv.length() < 0.01:
			rv = nrm
		var ft := achse.cross(rv.normalized())
		ft = (ft - nrm * nrm.dot(ft)).normalized()
		if ft.length() < 0.5:
			ft = (h - nrm * nrm.dot(h)).normalized()
		var lt := nrm.cross(ft).normalized()                # to the left
		var vc := v + om.cross(pc - c_w)
		var vx := vc.dot(ft)
		var vy := vc.dot(lt)
		var mu := float(bd["mu"]) * haft
		var mug := float(bd["gleit"]) * haft
		var r_eff := maxf(rr - float(bd["sinken"]), 0.05)
		var fg := fn + f_anschlag.length()                  # pressed against a step face: that pressure grips too
		var m_eff := maxf(fn, fg * 0.5) / gl                # the share of the mass on this wheel
		var kmax := 0.5 * m_eff / dt                         # stable at every step size
		var kx := minf(mu * fg / float(bd["v0"]), kmax)
		var ky := minf(mu * fg / float(bd["v0"]), kmax)
		var ka := minf(KA, 0.3 * m_eff / (dt * dt))
		var k2 := kx + ka * dt
		var f0 := ka * float(w["ex"])
		if not bremsen and float(bp.get("asr", 1.0)) >= 0.5:
			# Schlupfregelung (wie ein Fahrtregler mit Traktionskontrolle): höchstens so viel Moment, wie der Boden trägt
			var t_haft := 0.9 * mu * fg * r_eff
			if t_lim > t_haft:
				t_lim = t_haft
		# implicit: wheel + ground + motor
		var wn2 := (a * om_w + kp * wt + r_eff * k2 * vx - r_eff * f0) / (a + kp + r_eff * r_eff * k2)
		var tq2 := kp * (wt - wn2)
		if absf(tq2) > t_lim:
			tq2 = signf(tq2) * t_lim
			wn2 = (a * om_w + tq2 + r_eff * k2 * vx - r_eff * f0) / (a + r_eff * r_eff * k2)
		var fx := k2 * (wn2 * r_eff - vx) + f0
		var fy := -(ky + ka * dt) * vy - ka * float(w["ey"])
		var f_lim := mu * fg
		var gleitet := Vector2(fx, fy).length() > f_lim
		if gleitet:
			var s := mug * fg / Vector2(fx, fy).length()
			fx *= s
			fy *= s
			w["ex"] = 0.0
			w["ey"] = 0.0
			wn2 = (a * om_w + kp * wt - r_eff * fx) / (a + kp)
			tq2 = kp * (wt - wn2)
			if absf(tq2) > t_lim:
				tq2 = signf(tq2) * t_lim
				wn2 = om_w + (tq2 - r_eff * fx) / a
		else:
			# the «sticking» spring only while the wheel stands (rolling: brush slip, no wind-up)
			var steht := absf(vx) < 0.05 and absf(wn2 * r_eff) < 0.05
			w["ex"] = float(w["ex"]) + (wn2 * r_eff - vx) * dt if steht else 0.0
			w["ey"] = float(w["ey"]) + vy * dt if absf(vx) < 0.1 else float(w["ey"]) * 0.9
		w["gleitet"] = gleitet
		# rolling resistance (more in mud / snow), against the motion over the ground
		var f_roll := -float(bd["roll"]) * fn * tanh(vx / 0.05)
		w["w"] = wn2
		w["T"] = tq2
		w["P"] = tq2 * wn2
		w["fx"] = fx
		w["fy"] = fy
		var umf := wn2 * r_eff
		w["schlupf"] = clampf((umf - vx) / maxf(maxf(absf(vx), absf(umf)), 0.05), -1.0, 1.0)
		var f := nrm * fn + ft * (fx + f_roll) + lt * fy + f_anschlag
		chassis.apply_force(f, pc - xf.origin)
		w["f_lokal"] = bas.inverse() * f                     # (Mover: the rockers turn with the whole ground force)
	for w in raeder:
		var pw := float(w["P"])
		leistung_jetzt += maxf(0.0, pw)
		total_current += absf(pw) / U_AKKU
		w["spin"] = wrapf(float(w["spin"]) + float(w["w"]) * dt, -PI, PI)
	# numbers for the display (and the tip warning) every step: cheap
	var a_now := (v - _v_alt) / dt
	_v_alt = v
	_acc = _acc.lerp(a_now, clampf(dt * 8.0, 0.0, 1.0))
	tempo = v.dot(fwd)
	neigung = Vector2(rad_to_deg(asin(clampf(fwd.y, -1.0, 1.0))), rad_to_deg(asin(clampf(-bas.z.y, -1.0, 1.0))))
	gekippt = up.y < 0.5
	_kippen(c_w, g)
	if _tick % (2 if vereinfacht else 1) == 0:
		_bild_raeder()


static func boden_von(o) -> String:
	"""der Boden unter einem Rad: Merker «boden» am Körper (Labor, Höhle), sonst aus der Reibung geschätzt"""
	if o == null:
		return "labor"
	if o is Object and (o as Object).has_meta("boden"):
		var b := str((o as Object).get_meta("boden"))
		return b if BODEN.has(b) else str(ZONE_BODEN.get(b, "labor"))
	if o is CollisionObject3D:
		var pm = o.get("physics_material_override")
		if pm is PhysicsMaterial:
			var fr: float = (pm as PhysicsMaterial).friction
			if fr >= 0.78:
				return "labor"                       # (Laborboden, Höhle: fest und griffig)
			var best := "labor"
			var d := 99.0
			for k in ["fels", "kies", "gras", "schnee", "schlamm"]:
				var dd := absf(float(BODEN[k]["mu"]) - fr)
				if dd < d:
					d = dd
					best = k
			return best
	return "labor"


func _wippen_step(dt: float) -> void:
	"""Mover: die Wippen stellen sich, bis die Momente um ihre Drehpunkte ausgeglichen sind (gedämpft, ohne eigene Masse)"""
	var tau := [0.0, 0.0]
	var tb := [0.0, 0.0]
	var kmax := 0.0
	for w in raeder:
		kmax = maxf(kmax, float(bp["feder_rad"][w["i"]]) * 1000.0)
	for w in raeder:
		var s: int = w["s"]
		var si := 0 if s < 0 else 1
		var g := _wippen_geo(s)
		var rho := wippe * (1.0 if s < 0 else -1.0)
		var piv: Vector2 = g["piv"]
		var bpv: Vector2 = piv + _dreh(g["b"], rho)
		var q := rad_ruhe_lokal(int(w["i"])) - Vector3(0, r(), 0)   # where the ground pushes (under the hub)
		var fl: Vector3 = w["f_lokal"]                      # whole ground force (spring, step face, traction) in the body frame
		tau[si] += (q.x - piv.x) * fl.y - (q.y - piv.y) * fl.x
		if str(w["achse"]) != "v":
			tb[si] += (q.x - bpv.x) * fl.y - (q.y - bpv.y) * fl.x
	var L := float(bp["radstand"]) * 0.5
	var c := maxf(2.5 * kmax * L * L * dt, 0.5)
	var dmax := deg_to_rad(60.0) * dt                       # (at most 60 °/s: no jolt from a hard knock)
	wippe = clampf(wippe + clampf((tau[0] - tau[1]) / (2.0 * c) * dt, -dmax, dmax), -0.45, 0.45)
	var lb := float(bp["radstand"]) * 0.25
	var cb := maxf(2.5 * kmax * lb * lb * dt, 0.2)
	for si in 2:
		bogie[si] = clampf(float(bogie[si]) + clampf(float(tb[si]) / cb * dt, -dmax, dmax), -0.6, 0.6)


func _kippen(c_w: Vector3, g: Vector3) -> void:
	"""Kipp-Reserve. Winkel (°): um wie viel sich die Richtung der Schwerkraft (minus Beschleunigung, also auch in schnellen
	Kurven) noch drehen darf, bis ihre Linie durch den Schwerpunkt über die nächste Kante der Stützfläche (Linie zwischen
	zwei Rad-Berührpunkten) hinausgeht - um jede Kante einzeln gerechnet, mit der Höhe des Schwerpunkts über genau dieser
	Kante (am Hang liegt die talseitige Kante tiefer; früher: über der mittleren Höhe aller Räder = am Hang zu gross).
	Handrechnung Quad ab Werk (Spur 0.70 m, Schwerpunkt 0.279 m hoch): eben arctan(0.35 / 0.279) = 51.4°; quer am Hang
	20°: 51.4° − 20° = 31.4° (minus das Wanken auf den Federn, rund 1 - 2°).
	Reserve (m): Abstand des Lots vom Rand der Stützfläche im Grundriss (innen +)."""
	var P: Array = []
	var nsum := Vector3.ZERO
	for w in raeder:
		if bool(w["kontakt"]):
			P.append(w["pc"])
			nsum += w["nrm"] as Vector3
	var d := g - _acc
	if d.y > -0.5:
		d.y = -0.5
	if P.is_empty():
		stuetz = PackedVector2Array()
		kipp_reserve = -0.1
		kipp_winkel = 0.0
		kipp_warnung = not hold
		lot = c_w
		return
	var mid := Vector3.ZERO
	var pts := PackedVector2Array()
	for q in P:
		mid += q as Vector3
		pts.append(Vector2((q as Vector3).x, (q as Vector3).z))
	mid /= float(P.size())
	var nb := nsum.normalized() if nsum.length() > 0.01 else Vector3.UP
	var den := d.dot(nb)
	lot = c_w + d * ((mid - c_w).dot(nb) / den) if absf(den) > 1.0e-4 else c_w
	var hull := Geometry2D.convex_hull(pts) if pts.size() >= 3 else pts
	stuetz = hull
	var q2 := Vector2(lot.x, lot.z)
	var res := INF
	var win := INF
	if hull.size() >= 4:                                 # closed hull (first point repeated)
		var inside := Geometry2D.is_point_in_polygon(q2, hull)
		var dn := d.normalized()
		for i in range(hull.size() - 1):
			var cp := Geometry2D.get_closest_point_to_segment(q2, hull[i], hull[i + 1])
			res = minf(res, cp.distance_to(q2))
			var pa := _punkt3(P, hull[i])
			var ax := _punkt3(P, hull[i + 1]) - pa
			if ax.length() < 1.0e-4:
				continue
			ax = ax.normalized()
			var rp := c_w - pa                               # from the edge to the centre of mass, square to the edge
			rp -= ax * ax.dot(rp)
			var dp := dn - ax * ax.dot(dn)                   # the pull of gravity, square to the edge
			var mp := mid - pa
			mp -= ax * ax.dot(mp)
			if rp.length() < 1.0e-4 or dp.length() < 1.0e-4:
				continue
			var np := ax.cross(dp)                           # the plane through the edge along the pull: inside = the side of the wheels
			var ang := (-rp).angle_to(dp)
			win = minf(win, ang if rp.dot(np) * mp.dot(np) > 0.0 else -ang)
		res = res if inside else -res
	else:
		res = -0.05
		if hull.size() == 2:
			res = -Geometry2D.get_closest_point_to_segment(q2, hull[0], hull[1]).distance_to(q2)
	kipp_reserve = res
	if win == INF:
		win = atan2(res, maxf(0.05, c_w.y - mid.y))
	kipp_winkel = rad_to_deg(win)
	kipp_warnung = (kipp_winkel < KIPP_WARNUNG or kontakte < 3) and not hold


static func _punkt3(P: Array, q: Vector2) -> Vector3:
	"""the contact point (world) that belongs to a corner of the support polygon (ground plan)"""
	var best := Vector3.ZERO
	var dd := INF
	for e in P:
		var v3: Vector3 = e
		var l := Vector2(v3.x, v3.z).distance_squared_to(q)
		if l < dd:
			dd = l
			best = v3
	return best


func _bild_raeder() -> void:
	if chassis == null:
		return
	var fw := float(bp["federweg"])
	for w in raeder:
		var k: Node3D = w["knoten"]
		if k == null:
			continue
		var bd: Dictionary = BODEN.get(str(w["boden"]), BODEN["labor"])
		var oben := feder_oben_lokal(int(w["i"]))
		var comp := float(w["comp"]) if bool(w["kontakt"]) else 0.0
		var sink := float(bd["sinken"]) if bool(w["kontakt"]) else 0.0
		var m := oben - Vector3(0, fw - comp + sink, 0)
		k.position = m
		(w["lenk"] as Node3D).rotation = Vector3(0, float(w["phi"]), 0)
		(w["dreh"] as Node3D).rotation = Vector3(0, 0, -float(w["spin"]))
		var arm: MeshInstance3D = w["arm"]
		if arm != null:                                  # Quad: swing arm from the body side to the hub, spring on top
			var s := float(w["s"])
			var rm := rumpf_mass()
			var piv := Vector3(float(w["x"]) - signf(float(w["x"])) * minf(0.22, float(bp["radstand"]) * 0.3), oben.y + 0.02, s * rm.z * 0.5)
			var hub := Vector3(m.x, m.y, s * (float(bp["spur"]) * 0.5 - rad_b() * 0.5 - 0.01))
			var dv := hub - piv
			var ln := dv.length()
			if ln > 0.01:
				var bx := dv / ln
				var by := Vector3.UP.cross(bx).cross(bx).normalized() * -1.0
				var bz := bx.cross(by).normalized()
				arm.transform = Transform3D(Basis(bx * ln, by, bz), (piv + hub) * 0.5)
			var fe: MeshInstance3D = w["feder"]
			var unten := piv.lerp(hub, 0.6) + Vector3(0, 0.02, 0)
			var o2 := Vector3(unten.x - signf(float(w["x"])) * 0.02, RUMPF_H * 0.5 + 0.04, s * rm.z * 0.42)
			var fd := o2 - unten
			var fl := fd.length()
			if fl > 0.01:
				var yb := fd / fl
				var xb := yb.cross(Vector3.BACK if absf(yb.z) < 0.9 else Vector3.RIGHT).normalized()
				var zb := xb.cross(yb).normalized()
				fe.transform = Transform3D(Basis(xb, yb * fl, zb), (o2 + unten) * 0.5)
	if art == "mover":
		_bild_wippen()


func _bild_wippen() -> void:
	"""Mover: Hauptwippen und Bogies als Balken (aus den Winkeln von jetzt)"""
	if chassis == null:
		return
	for s in [-1, 1]:
		var name_r := "wippe_%d" % s
		var name_b := "bogie_%d" % s
		var g := _wippen_geo(s)
		var rho := wippe * (1.0 if s < 0 else -1.0)
		var be: float = bogie[0 if s < 0 else 1]
		var piv: Vector2 = g["piv"]
		var front: Vector2 = piv + _dreh(g["f"], rho)
		var bpv: Vector2 = piv + _dreh(g["b"], rho)
		var mid: Vector2 = bpv + _dreh(g["m"], rho + be)
		var rear: Vector2 = bpv + _dreh(g["h"], rho + be)
		var z: float = s * (float(bp["spur"]) * 0.5 - rad_b() * 0.5 - 0.035)
		var fw := float(bp["federweg"]) * (1.0 - RUHE_ANTEIL)
		_balken(name_r + "a", Vector3(front.x, front.y + fw, z), Vector3(piv.x, piv.y, z), 0.04)
		_balken(name_r + "b", Vector3(piv.x, piv.y, z), Vector3(bpv.x, bpv.y, z), 0.04)
		_balken(name_b + "a", Vector3(mid.x, mid.y + fw, z), Vector3(bpv.x, bpv.y, z), 0.035)
		_balken(name_b + "b", Vector3(bpv.x, bpv.y, z), Vector3(rear.x, rear.y + fw, z), 0.035)
		_balken(name_r + "c", Vector3(piv.x, piv.y, z), Vector3(piv.x, piv.y, s * rumpf_mass().z * 0.5), 0.03)


func _balken(nm: String, a: Vector3, b: Vector3, dick: float) -> void:
	var mi := chassis.get_node_or_null(nm) as MeshInstance3D
	if mi == null:
		mi = MeshInstance3D.new()
		mi.name = nm
		var bm := BoxMesh.new()
		bm.size = Vector3(1, dick, dick)
		mi.mesh = bm
		mi.material_override = _mat(Color(0.9, 0.55, 0.1) if nm.ends_with("c") else Color(0.45, 0.45, 0.47), 0.5, 0.4)
		chassis.add_child(mi)
	var d := b - a
	var ln := d.length()
	if ln < 0.005:
		mi.visible = false
		return
	mi.visible = true
	var bx := d / ln
	var hilf := Vector3.UP if absf(bx.y) < 0.9 else Vector3.BACK
	var bz := bx.cross(hilf).normalized()
	var by := bz.cross(bx).normalized()
	mi.transform = Transform3D(Basis(bx * ln, by, bz), (a + b) * 0.5)


# ---- für Anzeige, Tests und /control ------------------------------------------------------------------------------------------
func rad_info() -> Array:
	var out := []
	for w in raeder:
		out.append({"rad": w["key"], "kontakt": w["kontakt"], "last": snappedf(float(w["fn"]), 0.1), "schlupf": snappedf(float(w["schlupf"]), 0.001),
				"boden": w["boden"], "lenkwinkel": snappedf(rad_to_deg(float(w["phi"])), 0.1), "einfederung": snappedf(float(w["comp"]), 0.001),
				"drehzahl": snappedf(float(w["w"]), 0.01), "moment": snappedf(float(w["T"]), 0.01), "gleitet": w["gleitet"]})
	return out


func info_fz() -> Dictionary:
	var rm := rumpf_mass()
	return {"art": art, "lenkung": lenkung, "raeder": rad_zahl(), "masse": snappedf(total_mass, 0.01), "schwerpunkt_lokal": [snappedf(com_lokal.x, 0.001), snappedf(com_lokal.y, 0.001), snappedf(com_lokal.z, 0.001)],
			"schwerpunkt_hoehe": snappedf(com_lokal.y + h_mitte, 0.001), "traegheit": [snappedf(traegheit().x, 0.001), snappedf(traegheit().y, 0.001), snappedf(traegheit().z, 0.001)],
			"tempo": snappedf(tempo, 0.001), "neigung": [snappedf(neigung.x, 0.1), snappedf(neigung.y, 0.1)], "kipp_reserve": snappedf(kipp_reserve, 0.001),
			"kipp_winkel": snappedf(kipp_winkel, 0.1), "kipp_warnung": kipp_warnung, "gekippt": gekippt, "kontakte": kontakte,
			"leistung": snappedf(leistung_jetzt, 0.1), "antrieb": "4wd" if (float(bp["allrad"]) >= 0.5 or lenkung == "panzer") else "2wd", "antrieb_wahl": "4wd" if float(bp["allrad"]) >= 0.5 else "2wd", "strom": snappedf(total_current, 0.01), "wippe": snappedf(rad_to_deg(wippe), 0.1),
			"bogie": [snappedf(rad_to_deg(float(bogie[0])), 0.1), snappedf(rad_to_deg(float(bogie[1])), 0.1)], "rumpf": [rm.x, rm.y, rm.z],
			"bodenfreiheit": snappedf(bodenfreiheit(), 0.001), "vereinfacht": vereinfacht, "raeder_info": rad_info()}


func schlupf_mittel() -> float:
	"""mittlerer Längsschlupf der angetriebenen Räder mit Kontakt (0 … 1)"""
	var s := 0.0
	var k := 0
	for w in raeder:
		if bool(w["kontakt"]) and angetrieben(w):
			s += absf(float(w["schlupf"]))
			k += 1
	return s / float(k) if k > 0 else 0.0


func static_last() -> float:
	"""N je Rad im Stand auf ebenem Boden"""
	return total_mass * 9.81 / float(maxi(1, rad_zahl()))
