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
##   · Reifen (ab 22.12.2026 «Haft-Anker», Bürsten-Modell): der Reifen hängt am Boden an einem Anker mit Feder und Dämpfer
##     (längs UND quer). Der Anker folgt dem Schlupf und entspannt sich mit dem abgerollten Weg: ein stehendes Rad haftet
##     wie an einer echten Feder (hält am Hang bis μ·N, kriecht nicht), ein rollendes zieht nach Schlupf-Verhältnis und
##     Schräglauf-Winkel (Haftgrenze beim Schlupf «v0» des Bodens). Haftkreis: Längs + Quer zusammen höchstens μ·N; darüber
##     wird der Anker nachgezogen = es gleitet, mit dem Haftwert, der mit der Gleitgeschwindigkeit auf den Gleitwert abfällt
##     (Stribeck). Haft- und Gleitwert, Rollwiderstand und Einsinken je Boden (BODEN; wie draussen hoehle_roboter.gd REIBUNG).
##   · Eigene Drehzahl je Rad (Trägheit ½·m·r²): Motor = Drehzahlregler mit Drehmoment- und Leistungsgrenze. Rad und Boden
##     werden zusammen implizit gerechnet (stabil auch bei kleinen Rädern) - zu viel Moment = das Rad dreht durch. Kein
##     Fahrbefehl: die Bremse hält (trockene Reibung bis zum Bremsmoment, ohne Strom). Schlupfregelung: kennt den Boden
##     nicht, sie begrenzt nur die Raddrehzahl gegen das Tempo des Fahrzeugs. Strom aus dem Drehmoment (ein Motor, der am
##     Hang oder an einer Stufe hält, zieht Strom, auch wenn sich nichts dreht).
##   · Stufe höher als die Nabe / Wand: das Rad als Kreis - ein Fächer von Strahlen in der Radebene findet Berührpunkt und
##     Normale an der Stufe (zweiter Kontakt neben dem Boden, gleiche Raddrehzahl). Das Rad klettert nur, wenn die Reibung
##     an der Stufe es trägt.
##   · Mover: je Seite eine Hauptwippe (Vorderrad + Bogie), Bogie mit Mittel- und Hinterrad, Differential (links = − rechts).
##     Die Wippen stellen sich so, dass sich die Momente um ihre Drehpunkte ausgleichen (gedämpft, ohne eigene Masse).
##   · Kippen, Überschlagen, Aufsetzen: echt (Kollisionsform Rumpf, Kopf, Anschläge der Räder). Kipp-Reserve: Lot des
##     Schwerpunkts (mit der Beschleunigung, also auch in schnellen Kurven) zur Stützfläche der Räder mit Bodenkontakt.
##   · Vereinfacht: die Räder haben keine eigene Hubmasse (sie sind in der Masse des Rumpfs), die Federachse steht senkrecht im
##     Rumpf (Schwinge nur als Bild). Lite (schwache Geräte): gleiche Rechnung, nur gröber (60 statt 120 Schritte / s im Labor,
##     einfachere Räder) - die Steifigkeiten passen sich der Schrittweite an (nie instabil).
## Aussehen von Quad und Mover (22.12.2026): roboter_fahrzeug_form.gd, nur Bild.
## Koordinaten wie die Laufroboter: X nach vorne, Y nach oben, Z nach rechts; Seite −1 links, +1 rechts. Kennung «q4» / «mover».

const Quality = preload("res://scripts/quality.gd")
const BILD = preload("res://scripts/roboter_fahrzeug_form.gd")   # Aussehen von Quad und Mover (22.12.2026), nur Bild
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
	"feder": 1.75, "daempfer": 60.0, "moment": 10.0, "leistung": 100.0, "bremse": 10.0, "tempo_max": 1.5,   # (Moment 6 → 10 N·m, 22.12.2026: mit 6 N·m blieb das Hinterrad an der 20-cm-Stufe am Momentlimit stehen)
	"lenkwinkel": 35.0, "haftung": 1.0, "allrad": 1.0, "asr": 1.0,
}
# Tabelle je Art (22.12.2026, vor dem dritten Fahrzeug «Wanderwagen»; vorher rund 17 Abfragen art == "mover"):
#   start = Startwerte · achsen = Kennung je Achse (v / m / h; a = die eine Achse des Wagens) · x = Lage der Achsen als Anteil des
#   Radstands · wippen = Rocker-Bogie · anschlaege = Anschlag-Kugel je Rad · einzeln = Schwinge und Feder je Rad als Bild ·
#   breite_ab / laenge = Rumpf aus Spur und Radstand · mast = Lage des Masts (Anteil der Rumpflänge)
const ARTEN := {
	"q4": {"start": START_Q, "achsen": ["v", "h"], "x": [0.5, -0.5], "wippen": false, "anschlaege": true, "einzeln": true,
			"breite_ab": 0.07, "laenge": 0.85, "mast": 0.3},
	"mover": {"start": START_M, "achsen": ["v", "m", "h"], "x": [], "wippen": true, "anschlaege": false, "einzeln": false,
			"breite_ab": 0.16, "laenge": 0.92, "mast": 0.25},   # (x: mover_fahrwerk.gd, siehe _rad_x())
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
const KA := 2500.0                     # N/m: (bis 22.12.2026 die Haft-Feder nur im Stand; jetzt ANKER_WEG - der Wert bleibt stehen)
const ANKER_WEG := 0.005               # m: so weit gibt der Reifen am Boden nach, bis die Haftgrenze erreicht ist (Haft-Anker)
const STRIBECK_V := 0.5                # m/s: mit dieser Gleitgeschwindigkeit fällt der Haftwert auf den Gleitwert ab (e-Funktion)
const ASR_V0 := 0.08                   # m/s: Schlupfregelung - so viel darf das Rad schneller drehen, als das Fahrzeug fährt …
const ASR_ANTEIL := 0.15               # … plus dieser Anteil des Tempos (15 % Schlupf)
const ASR_QUER := 1.5                  # … plus so viel mal die Quergeschwindigkeit des Rads (Radieren beim Drehen an Ort)
const SCHLUPF_AB := 0.05               # m/s: darunter wird kein Schlupf ausgewiesen (Stillstand)
const VERLUST := 0.2                   # Anteil der Motorleistung, der am vollen Drehmoment als Wärme in der Wicklung bleibt (Annahme)
const WAND_K := 20000.0                # N/m: so hart ist der Reifen gegen eine Stufe / Wand (begrenzt durch die Schrittweite)
const WAND_SCHRITT := 0.174533         # rad (10°): Abstand der Strahlen im Fächer
const WAND_FAECHER := [-1.483530, -1.308997, -1.134464, -0.959931, -0.785398, -0.610865, -0.436332, -0.261799, -0.087266, 0.087266, 0.261799, 0.436332,
		0.610865, 0.785398, 0.959931]      # −85° … +55° gegen die Fahrtrichtung (unten = eine Kante fast unter dem Rad)
const POWER_FLOTT := 1.7                 # Power-Mode: Höchsttempo × dies
const KIPP_WARNUNG := 10.0             # °: darunter «Kippgefahr»
const INNEN_MAX := 1.134464            # rad (65°): weiter schlägt das kurveninnere Rad nie ein (Auto-Lenkung)
const LENK_TEMPO := 360.0              # °/s: Lenk-Servo
const U_AKKU := 14.8                   # V (4 Zellen): Strom = Leistung / Spannung
const SEITEN := {"vl": "vorne links", "vr": "vorne rechts", "ml": "Mitte links", "mr": "Mitte rechts", "hl": "hinten links", "hr": "hinten rechts", "al": "links", "ar": "rechts"}

var fahrzeug := true                   # (hoehle_roboter.gd, roboter_labor.gd: «ist ein Fahrzeug»)
var art := "q4"                        # q4 | mover | wagen (roboter_fahrzeug_wagen.gd)
var tab: Dictionary = ARTEN["q4"]      # die Zeile dieser Art
var chassis: RigidBody3D = null
var raeder: Array = []                 # see _rad()
var lenkung := "auto"                  # panzer | auto | allrad (bew.gang)
var befehl := Vector3.ZERO             # (vx m/s, vz m/s (+ rechts), wz rad/s (+ links)) - set by roboter_fahrzeug_bewegung.gd
var bremsen := true                    # no drive command: hold
var brems_anteil := 1.0                # Anteil des Bremsmoments beim Bremsen (L2 stufenlos; 1 = die Bremse hält ganz)
var vereinfacht := false               # Lite
var haft_masse := 1.0                  # Anteil der Radmasse, der am Berührpunkt träge ist (hoher Schwerpunkt: weniger, siehe Wanderwagen)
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
var _ray: PhysicsRayQueryParameters3D
var freilauf := false                  # (Tests / Messung: kein Befehl = die Räder rollen frei statt zu bremsen)
# Turbo und Sprung (roboter_fahrzeug_sprung.gd, Nr. sim-68); so wie hier steht, federt und fährt es wie immer
var turbo_v := 0.0                     # m/s: mindestens dieses Höchsttempo
var bein_kraft := []                   # N je Rad: das Federbein stösst mit dieser Kraft statt mit der Feder ([] = Feder)
var bein_tiefer := 0.0                 # m: die Feder gibt so viel nach (er duckt sich)
var bein_aus := 0.0                    # m: das Rad hängt so viel weniger tief (−, hochgezogen)
var bein_brems := 1.0                  # Dämpfer × dies
var _acc := Vector3.ZERO
var _v_alt := Vector3.ZERO
var _kopf_basis: Node3D = null
var _mat_cache := {}
var _netze := {}                       # (roboter_fahrzeug_form.gd: Netze, die sich die Räder teilen)
var _bild_n: Node3D = null             # what one sees hangs here (at 1× the body itself, bigger: a node that is scaled)
var wippen_knoten := []                # Mover: [[Hauptwippe, Bogie] links, rechts]


func _init() -> void:
	p = START_Q.duplicate()
	bp = p.duplicate()


static func start_werte(a: String) -> Dictionary:
	var ta: Dictionary = ARTEN.get(a, ARTEN["q4"])
	return _start_je_rad(ta["start"], (ta["achsen"] as Array).size() * 2)


static func _start_je_rad(start: Dictionary, nr: int) -> Dictionary:
	"""Startwerte mit Feder und Dämpfer je Rad"""
	var d: Dictionary = start.duplicate()
	d["feder_rad"] = []
	d["daempfer_rad"] = []
	for i in nr:
		(d["feder_rad"] as Array).append(float(d["feder"]))
		(d["daempfer_rad"] as Array).append(float(d["daempfer"]))
	return d


func setze_art(a: String) -> void:
	"""Quad («q4») oder Mover («mover») mit den Startwerten (das Labor legt die gespeicherten darüber)"""
	art = a if ARTEN.has(a) else "q4"
	tab = ARTEN[art]
	p = start_werte(art)
	bp = p.duplicate(true)


func grenzen() -> Dictionary:
	return GRENZEN_F


func rad_zahl() -> int:
	return (tab["achsen"] as Array).size() * 2


func rad_namen() -> Array:
	"""Kennungen der Räder in der Reihenfolge von «raeder» (auch vor dem Aufbau: das Bedienfeld entsteht zuerst)"""
	var out := []
	for a in tab["achsen"]:
		out += [str(a) + "l", str(a) + "r"]
	return out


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
			var g: Array = grenzen()[parts[0]]
			if p.has(arr_k) and i >= 0 and i < (p[arr_k] as Array).size():
				(p[arr_k] as Array)[i] = clampf(float(v), float(g[0]), float(g[1]))
				bp[arr_k] = (p[arr_k] as Array).duplicate()
		return
	if not p.has(k):
		return
	var g = grenzen().get(k, null)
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
	if k in live():
		bp[k] = val


const LIVE := ["feder", "daempfer", "moment", "leistung", "bremse", "tempo_max", "lenkwinkel", "haftung", "allrad", "asr"]   # no rebuild needed


func live() -> Array:
	return LIVE


func braucht_neubau(k: String) -> bool:
	return not (k in live() or k.begins_with("feder_") or k.begins_with("daempfer_"))


# ---- Geometrie -----------------------------------------------------------------------------------------------------------
func r() -> float:
	return float(bp["rad_d"]) * 0.5


func rad_b() -> float:
	return float(bp["rad_d"]) * RAD_B_ANTEIL


func bodenfreiheit() -> float:
	if tab["wippen"]:
		return r() * 4.0 / 3.0                       # wie mover_fahrwerk.gd: Rad Ø 30 cm, Unterseite 20 cm
	return r() * 0.5 + float(bp["federweg"]) * 0.75 + 0.02


func rumpf_mass() -> Vector3:
	"""Länge, Höhe, Breite des Rumpfs (m)"""
	var sp := float(bp["spur"])
	var w := maxf(0.16, sp - rad_b() - float(tab["breite_ab"]))
	var l := float(bp["radstand"]) * float(tab["laenge"]) + 0.06
	return Vector3(l, RUMPF_H, w)


func _rad_x() -> Array:
	var L := float(bp["radstand"])
	if tab["wippen"]:
		var k := L / 0.82                              # mover_fahrwerk.gd: vorne 0.42, Mitte 0, hinten −0.40 (Radstand 0.82)
		return [0.42 * k, 0.0, -0.40 * k]
	return (tab["x"] as Array).map(func(a): return L * float(a))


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
	if not tab["wippen"]:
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
	_netze = {}
	wippen_knoten = []
	built_ok = false


func build(at: Transform3D, _angles := {}) -> void:
	clear()
	g = groesse
	bp = p.duplicate(true)
	root_xf = at
	vereinfacht = Quality.lite()
	h_mitte = bodenfreiheit() + rumpf_mass().y * 0.5
	wippe = 0.0
	bogie = [0.0, 0.0]
	var rm := rumpf_mass()
	var nr := rad_zahl()
	var xs: Array = _rad_x()
	var achsen: Array = tab["achsen"]
	raeder = []
	for ai in range(xs.size()):
		for s in [-1, 1]:
			raeder.append(_rad(raeder.size(), float(xs[ai]), s, str(achsen[ai])))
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
	var cs := _kollision(rb, rm)
	if tab["anschlaege"]:                             # stops of the swing arms (a wheel that bottoms out stands on its stop)
		for i in nr:
			var ss := CollisionShape3D.new()
			var sp := SphereShape3D.new()
			sp.radius = r() * 0.9
			ss.shape = sp
			ss.position = feder_oben_lokal(i)
			rb.add_child(ss)
	_bild_n = rb
	if g != 1.0:
		for c in rb.get_children():
			if c is CollisionShape3D:
				(c as CollisionShape3D).position *= g
				form_mal((c as CollisionShape3D).shape, g)
		_bild_n = Node3D.new()
		_bild_n.name = "bild"
		_bild_n.scale = Vector3.ONE * g
		rb.add_child(_bild_n)
	_massen()
	_bild_rumpf(_bild_n, rm)
	for i in nr:
		_bild_rad(_bild_n, i)
	_bild_kopf(_bild_n)
	_ringe_bauen()
	bodies.append({"rb": rb, "kind": "seg", "seg": 0, "side": 0, "off": Transform3D(), "mis": [], "col": FARBE["koerper"], "cs": cs})
	seg_body = [0, 0]
	total_mass = rb.mass / pow(g, 3.0)
	_kugel = SphereShape3D.new()
	_kugel.radius = r() * g
	_q = PhysicsShapeQueryParameters3D.new()
	_q.shape = _kugel
	_q.collision_mask = LAYER_GELAENDE
	_q.exclude = [rb.get_rid()]
	_ray = PhysicsRayQueryParameters3D.new()
	_ray.collision_mask = LAYER_GELAENDE
	_ray.exclude = [rb.get_rid()]
	place(true)
	built_ok = true


func _kollision(rb: RigidBody3D, rm: Vector3) -> CollisionShape3D:
	"""the shapes of the body that hit the ground / walls (without the wheels); -> the main one"""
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
	return cs


func _rad(i: int, x: float, s: int, achse: String) -> Dictionary:
	var key := achse + ("l" if s < 0 else "r")
	return {"i": i, "x": x, "s": s, "achse": achse, "key": key, "phi": 0.0, "phi_t": 0.0, "w": 0.0, "spin": 0.0, "v_t": 0.0,
			"comp": 0.0, "comp_alt": 0.0, "fs": 0.0, "fn": 0.0, "fx": 0.0, "fy": 0.0, "schlupf": 0.0, "boden": "", "kontakt": false,
			"pc": Vector3.ZERO, "nrm": Vector3.UP, "oy": 0.0, "kraefte": [], "e": [Vector2.ZERO, Vector2.ZERO], "fax": 0.0, "zug": 0.0,
			"steil": false, "am_boden": false, "T": 0.0, "P": 0.0, "tc": 0.0, "scheibe": 0.0, "scheibe_v": 0.0, "T_scheibe": 0.0, "mitte": Vector3.ZERO,
			"knoten": null, "lenk": null, "dreh": null, "arm": null, "feder": null, "gleitet": false}


func _mast_x() -> float:
	return rumpf_mass().x * float(tab["mast"])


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
	_massen_setzen(M, c, I)
	total_mass = M


func _massen_setzen(M: float, c: Vector3, I: Vector3) -> void:
	chassis.mass = M * pow(g, 3.0)
	chassis.center_of_mass_mode = RigidBody3D.CENTER_OF_MASS_MODE_CUSTOM
	chassis.center_of_mass = c * g
	chassis.inertia = I * pow(g, 5.0)


# ---- Grösse 2× und 4× (Nr. sim-67): dieses Skript rechnet immer in den Massen des kleinen Fahrzeugs, siehe roboter_masse.gd ------
class Strahlen:
	## the questions to the physics of the world, in the measures of the small vehicle
	var st: PhysicsDirectSpaceState3D
	var g := 1.0

	func intersect_ray(q: PhysicsRayQueryParameters3D) -> Dictionary:
		if g == 1.0:
			return st.intersect_ray(q)
		var a := q.from
		var b := q.to
		q.from = a * g
		q.to = b * g
		var h := st.intersect_ray(q)
		q.from = a
		q.to = b
		if not h.is_empty():
			h["position"] = (h["position"] as Vector3) / g
		return h

	func _gross(q: PhysicsShapeQueryParameters3D, frage: Callable) -> Variant:
		var x := q.transform
		var m := q.motion
		q.transform = Transform3D(x.basis, x.origin * g)
		q.motion = m * g
		var r = frage.call(q)
		q.transform = x
		q.motion = m
		return r

	func cast_motion(q: PhysicsShapeQueryParameters3D) -> PackedFloat32Array:
		return st.cast_motion(q) if g == 1.0 else _gross(q, st.cast_motion)

	func get_rest_info(q: PhysicsShapeQueryParameters3D) -> Dictionary:
		if g == 1.0:
			return st.get_rest_info(q)
		var h: Dictionary = _gross(q, st.get_rest_info)
		if not h.is_empty():
			h["point"] = (h["point"] as Vector3) / g
		return h


func _strahlen() -> Strahlen:
	var s := PhysicsServer3D.space_get_direct_state(space_rid) if space_rid.is_valid() else null
	if s == null:
		return null
	var o := Strahlen.new()
	o.st = s
	o.g = g
	return o


func _xf() -> Transform3D:
	var x := chassis.global_transform
	return Transform3D(x.basis, x.origin / g)


func _v() -> Vector3:
	return chassis.linear_velocity / sqrt(g)


func _om() -> Vector3:
	return chassis.angular_velocity * sqrt(g)


func _kraft(f: Vector3, wo: Vector3) -> void:
	chassis.apply_force(f * pow(g, 3.0), wo * g)


func _root() -> Transform3D:
	return Transform3D(root_xf.basis, root_xf.origin / g)


func masse_echt() -> float:
	return total_mass * pow(g, 3.0)


func tempo_echt() -> float:
	return tempo * sqrt(g)


func flott() -> float:
	var f := POWER_FLOTT if power else 1.0
	return maxf(f, turbo_v / maxf(float(p["tempo_max"]), 0.05)) if turbo_v > 0.0 else f


func springt() -> bool:
	"""die Federbeine arbeiten gerade (ducken, abstossen, Landung)"""
	return not bein_kraft.is_empty() or bein_tiefer > 0.0 or bein_brems != 1.0


func bein_ruhe() -> void:
	"""die Federbeine sind wieder nur Federn"""
	bein_kraft = []
	bein_tiefer = 0.0
	bein_aus = 0.0
	bein_brems = 1.0


func _ringe_bauen() -> void:
	"""a ring on every hub that glows in the Power-Mode (built only when it is switched on)"""
	_leucht = []
	if not power:
		return
	for w in raeder:
		if not (w["dreh"] is Node3D):
			continue
		for s in [-1.0, 1.0]:
			var tm := TorusMesh.new()
			tm.inner_radius = r() * 0.34
			tm.outer_radius = r() * 0.42
			tm.rings = 24
			tm.ring_segments = 6
			var mat := StandardMaterial3D.new()
			mat.albedo_color = POWER_FARBE
			mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
			var mi := _mi(w["dreh"], tm, Transform3D(Basis(Vector3.RIGHT, PI * 0.5), Vector3(0, 0, s * rad_b() * 0.52)), mat)
			mi.add_to_group("power_ring")
			_leucht.append(mi)


func _leuchten() -> void:
	if power and _leucht.is_empty():
		_ringe_bauen()
	for mi in _leucht:
		(mi as MeshInstance3D).visible = power


func traegheit() -> Vector3:
	return chassis.inertia / pow(g, 5.0) if chassis != null else Vector3.ZERO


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


func _bild_rumpf(rb: Node3D, rm: Vector3) -> void:
	"""Karosserie, Ablage, Stossstange; Mover: dazu die Wippen (roboter_fahrzeug_form.gd, nur Bild)"""
	BILD.rumpf(self, rb, rm)
	if tab["wippen"]:
		BILD.wippen(self, rb)


func _bild_rad(rb: Node3D, i: int) -> void:
	BILD.rad(self, rb, i)


func _bild_kopf(rb: Node3D) -> void:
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
	if tab["wippen"]:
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


func _stand_xf(ein: Array) -> Transform3D:
	"""wo der Rumpf im Stand auf root_xf steht, mit den Einfederungen ein (m je Rad)"""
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
	var nick := atan2(hinten - vorne, float(bp["radstand"])) if not tab["wippen"] else 0.0
	var xf := _root() * Transform3D(Basis(Vector3(0, 0, 1), nick), Vector3(0, h_mitte - (mittel - fw * RUHE_ANTEIL) + 0.001, 0))
	xf.basis = xf.basis.orthonormalized()
	return xf


func place(_snap_cmd := true) -> void:
	"""steht im Stand an root_xf: Räder auf dem Boden, keine Geschwindigkeit, die Federn so weit eingefedert, wie Masse und
	Federrate es verlangen (kein Sprung, auch mit harter oder weicher Feder)"""
	if chassis == null:
		return
	wippe = 0.0
	bogie = [0.0, 0.0]
	var ein := ruhe_einfederung()
	var xf := _stand_xf(ein)
	xf.origin *= g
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
	turbo_v = 0.0
	bein_ruhe()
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
			out.append((w["pc"] as Vector3) * g)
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
	var vmax := float(bp["tempo_max"]) * flott()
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
	var tm := float(bp["moment"]) * (POWER_MOMENT if power else 1.0)
	var wv := absf(float(w["w"]))
	return minf(tm, float(bp["leistung"]) * (POWER_MOMENT * POWER_TEMPO if power else 1.0) / maxf(wv, 0.5)) if wv > 0.5 else tm


# ---- Physik-Schritt ---------------------------------------------------------------------------------------------------------
func step(dt: float) -> void:
	"""(bigger: everything inside is still reckoned in the measures of the small vehicle, its clock runs slower)"""
	_rechnen(dt * zeit())


func _rechnen(dt: float) -> void:
	if not built_ok or chassis == null or hold:
		return
	_tick += 1
	if not space_rid.is_valid():
		return
	var st := _strahlen()
	if st == null:
		return
	var xf := _xf()
	var bas := xf.basis.orthonormalized()
	var up := bas.y
	var fwd := bas.x
	var c_w := xf * com_lokal
	var v := _v()
	var om := _om()
	var g := Vector3(0, -PhysicsServer3D.area_get_param(space_rid, PhysicsServer3D.AREA_PARAM_GRAVITY), 0)
	var gl := maxf(0.5, g.length())
	ziele_rechnen()
	if tab["wippen"]:
		_wippen_step(dt)
	var fw := float(bp["federweg"])
	var rr := r()
	var iw := 0.5 * float(bp["masse_rad"]) * rr * rr + 2.0e-3   # + Motor / Getriebe
	var haft := float(bp["haftung"])
	var tb := float(bp["bremse"]) * (POWER_MOMENT if power else 1.0)
	var m_rad := total_mass / float(raeder.size())
	var asr := float(bp.get("asr", 1.0)) >= 0.5
	kontakte = 0
	leistung_jetzt = 0.0
	total_current = 0.0
	for w in raeder:
		# steering servo
		w["phi"] = move_toward(float(w["phi"]), float(w["phi_t"]), deg_to_rad(LENK_TEMPO) * dt)
		var phi := float(w["phi"])
		var h := (fwd * cos(phi) - bas.z * sin(phi))
		var achse := up.cross(h).normalized()               # the axle (to the left)
		var ol := feder_oben_lokal(int(w["i"]))
		var oben: Vector3 = xf * ol
		var kfed := float(bp["feder_rad"][w["i"]]) * 1000.0 if bp.has("feder_rad") else float(bp["feder"]) * 1000.0
		var cdam := float(bp["daempfer_rad"][w["i"]]) if bp.has("daempfer_rad") else float(bp["daempfer"])
		# where the hub is on its spring axis and what the tyre touches: the ground below and / or a step face in front
		var geo := _rad_geometrie(st, w, oben, up, h, achse, fw, rr, kfed, cdam, dt)
		var comp: float = geo["comp"]
		var hit: bool = geo["boden"] != ""
		var hub: Vector3 = oben - up * (fw - comp)
		w["mitte"] = hub
		w["boden"] = geo["boden"] if hit else (str(geo["wand"]["boden"]) if not (geo["wand"] as Dictionary).is_empty() else "")
		# damper: how fast the body comes nearer to the ground at this wheel - from the speed of the body there against the
		# ground normal (not from the difference of two compressions: cast_motion answers in steps of ~0.5 mm, the damper
		# made a jitter of the wheel loads out of that). (Mover: what the rocker moves is not a spring stroke.)
		var nrm_b: Vector3 = geo["nrm"]
		var xdot := clampf(-(v + om.cross(oben - c_w)).dot(nrm_b) / maxf(nrm_b.dot(up), 0.3), -3.0, 3.0) if hit else 0.0
		w["comp_alt"] = comp
		w["oy"] = ol.y
		w["comp"] = comp
		w["am_boden"] = hit
		var fs := maxf(0.0, kfed * (comp - bein_tiefer) + cdam * bein_brems * xdot) if hit else 0.0
		if hit and not bein_kraft.is_empty():
			fs = float(bein_kraft[w["i"]])
		w["fs"] = fs
		# the contacts of this wheel: [slot (0 ground, 1 step face), point, normal, normal force, extra force, ground]
		var K := []
		if hit:
			var pc: Vector3 = geo["pc"]
			var nrm: Vector3 = geo["nrm"]
			# bottomed out: the tyre itself is pressed in (rubber stop) - along the contact normal, stiff but stable at this step size
			var f_anschlag := Vector3.ZERO
			var tief: float = geo["tief"]
			if tief > 0.0:
				var k_st := minf(kfed * 20.0, 0.2 * m_rad / (dt * dt))
				var vpen := (v + om.cross(pc - c_w)).dot(nrm)
				f_anschlag = nrm * maxf(0.0, k_st * minf(tief, 0.05) - 2.0 * sqrt(k_st * m_rad) * 0.5 * vpen)
			# hub in balance along the spring axis (the wheel has no mass of its own): N·(n·up) + F·(t·up) + what a step
			# face carries = spring force. On the flat N = spring force; at an edge the traction carries a part of it
			var ft0 := achse.cross(nrm).normalized()
			var cosn := maxf(nrm.dot(up) + float(w["zug"]) * ft0.dot(up), 0.3)
			var fn := maxf(0.0, fs - float(w["fax"])) / cosn
			if fn > 0.0 or f_anschlag != Vector3.ZERO:
				K.append({"slot": 0, "pc": pc, "nrm": nrm, "fn": fn, "plus": f_anschlag, "boden": str(geo["boden"])})
		var wand: Dictionary = geo["wand"]
		if not wand.is_empty():
			# pressed against a step face / edge: the tyre gives way a little (stiff, but stable at this step size)
			var wp: Vector3 = wand["p"]
			var wn: Vector3 = wand["n"]
			var k_w := minf(WAND_K, 0.3 * m_rad / (dt * dt))
			var vn := (v + om.cross(wp - c_w)).dot(wn)
			var n_w := maxf(0.0, k_w * minf(float(wand["pen"]), 0.06) - sqrt(k_w * m_rad) * vn)
			if n_w > 0.0:
				K.append({"slot": 1, "pc": wp, "nrm": wn, "fn": n_w, "plus": Vector3.ZERO, "boden": str(wand["boden"]), "seite": bool(wand["seite"])})
		# motor: a speed controller with torque and power limit; no command: the brake holds (dry friction, no motor)
		var a := iw / dt
		var t_lim := _t_motor(w)
		var r0 := maxf(rr - float(BODEN.get(str(w["boden"]), BODEN["labor"])["sinken"]), 0.05)
		var wt := float(w["v_t"]) / r0
		var kp := t_lim * 4.0
		if bremsen:
			wt = 0.0
			t_lim = 0.0 if freilauf else tb * brems_anteil
			kp = 0.0 if freilauf else 1.0e6                    # (rigid up to the brake torque: it holds, it does not creep)
		var om_w := float(w["w"])
		var tc := 0.0                                      # a given motor torque (Wanderwagen: torque control instead of a speed)
		if tab.get("moment_regler", false):
			tc = float(w["tc"])
			t_lim = float(w["scheibe"])                      # the disc brake: dry friction towards «scheibe_v» (0 = hold)
			wt = float(w["scheibe_v"])
			kp = 1.0e6 if t_lim > 0.0 else 0.0
		var antr := a * om_w + tc
		w["kraefte"] = []
		w["fax"] = 0.0
		if K.is_empty():
			# in the air: only the motor (and the brake)
			w["kontakt"] = false
			w["fn"] = 0.0
			w["fx"] = 0.0
			w["fy"] = 0.0
			w["e"] = [Vector2.ZERO, Vector2.ZERO]
			w["schlupf"] = 0.0
			w["zug"] = 0.0
			w["gleitet"] = false
			var wn0 := (antr + kp * wt) / (a + kp) if kp > 0.0 else (om_w + tc / a) * 0.995
			var tq := kp * (wt - wn0)
			if absf(tq) > t_lim:
				tq = signf(tq) * t_lim
				wn0 = om_w + (tq + tc) / a
			w["w"] = wn0
			w["T"] = tq + tc
			w["P"] = (tq + tc) * wn0
			w["T_scheibe"] = tq if tab.get("moment_regler", false) else 0.0
			continue
		kontakte += 1
		w["kontakt"] = true
		# every contact: its frame (rolling direction ft, to the left lt), the speed of the body there, the tyre as a brush
		# with an anchor: F = k · e + c · s. The anchor e (m) follows the slip s (m/s) and relaxes with the rolled way
		# (length σ): standing = a real spring (it holds up to the grip), rolling = force by slip ratio and slip angle.
		var sA := 0.0
		var sAv := 0.0
		for c in K:
			var nrm: Vector3 = c["nrm"]
			var pc: Vector3 = c["pc"]
			var bd: Dictionary = BODEN.get(str(c["boden"]), BODEN["labor"])
			var ft := achse.cross(nrm)
			if ft.length() < 0.3 or bool(c.get("seite", false)):  # the side of the tyre against a wall: it only pushes
				c["nur_druck"] = true
				continue
			ft = ft.normalized()
			var lt := nrm.cross(ft).normalized()
			var vc := v + om.cross(pc - c_w)
			var fg: float = float(c["fn"]) + (c["plus"] as Vector3).length()      # pressed against the stop: that grips too
			var r_eff := maxf(rr - float(bd["sinken"]), 0.05) if int(c["slot"]) == 0 else rr
			var vx := vc.dot(ft)
			var vy := vc.dot(lt)
			var mu := float(bd["mu"]) * haft
			var m_eff := maxf(fg, 1.0) / gl                     # the share of the mass on this contact
			if springt():                                       # (pushing off / landing: the force is much more than the weight)
				m_eff = minf(m_eff, m_rad)
			var m_t := m_eff * haft_masse
			var k := minf(mu * fg / ANKER_WEG, 0.3 * m_t / (dt * dt))   # stable at every step size
			k = maxf(k, 1.0)
			var sigma := maxf(mu * fg / k / float(bd["v0"]), 0.01)   # grip reached at the slip «v0» of this ground
			var lam := absf(om_w * r_eff) * dt / sigma         # (only a rolling tyre brings fresh tread: a locked one keeps its anchor)
			var cd := minf(1.2 * sqrt(k * m_t), 0.3 * m_t / dt) / (1.0 + maxf(absf(vx), absf(om_w * r_eff)) / 0.3)   # (damps the standing vehicle on its tyres)
			var e: Vector2 = (w["e"] as Array)[int(c["slot"])]
			c["ft"] = ft
			c["lt"] = lt
			c["vx"] = vx
			c["vy"] = vy
			c["fg"] = fg
			c["r"] = r_eff
			c["k"] = k
			c["lam"] = lam
			c["A"] = k * dt / (1.0 + lam) + cd
			c["B"] = k * e.x / (1.0 + lam)
			c["By"] = k * e.y / (1.0 + lam)
			c["mu"] = mu
			c["mug"] = float(bd["gleit"]) * haft
			c["roll"] = float(bd["roll"])
			c["fest"] = false
			sA += r_eff * r_eff * float(c["A"])
			sAv += r_eff * (float(c["A"]) * vx - float(c["B"]))
		if not bremsen and asr and not tab.get("moment_regler", false) and not K.is_empty() and K[0].has("ft"):
			# Schlupfregelung: sie kennt den Boden nicht - sie vergleicht nur die Raddrehzahl mit dem Tempo des Fahrzeugs
			# (am Rad gemessen) und lässt das Rad höchstens ASR_SCHLUPF schneller / langsamer drehen
			var vref: float = K[0]["vx"]
			# (radiert das Rad quer - Panzerlenkung beim Drehen -, darf es längs entsprechend mehr schlupfen: sonst zeigt die
			# Reibung nur quer und das Fahrzeug dreht nicht. Die Regelung kennt das aus Drehrate und Geometrie.)
			var darf := ASR_V0 + ASR_ANTEIL * absf(vref) + ASR_QUER * absf(float(K[0]["vy"]))
			wt = clampf(wt, (vref - darf) / float(K[0]["r"]), (vref + darf) / float(K[0]["r"]))
		# implicit: wheel + ground + motor
		var wn2 := (antr + kp * wt + sAv) / (a + kp + sA)
		var tq2 := kp * (wt - wn2)
		if absf(tq2) > t_lim:
			tq2 = signf(tq2) * t_lim
			wn2 = (antr + tq2 + sAv) / (a + sA)
		if tab.get("moment_regler", false) and tq2 * wt > 0.0:   # a brake never drives the wheel
			kp = 0.0
			t_lim = 0.0
			tq2 = 0.0
			wn2 = (antr + sAv) / (a + sA)
		# grip circle of every contact: along + across together at most μ · N; μ falls from the grip value (sticking) to
		# the sliding value with the sliding speed (Stribeck) - below the limit nothing creeps
		var s_fest := 0.0
		var neu := false
		for c in K:
			if not c.has("ft"):
				continue
			var sx: float = wn2 * float(c["r"]) - float(c["vx"])
			var sy: float = -float(c["vy"])
			var f2 := Vector2(float(c["A"]) * sx + float(c["B"]), float(c["A"]) * sy + float(c["By"]))
			var mu_s: float = float(c["mug"]) + (float(c["mu"]) - float(c["mug"])) * exp(-Vector2(sx, sy).length() / STRIBECK_V)
			var lim: float = mu_s * float(c["fg"])
			if f2.length() > lim:
				f2 = f2 * (lim / f2.length())
				c["fest"] = true
				neu = true
			c["f2"] = f2
		if neu:
			# a sliding contact pulls with its limit: the wheel again, with these forces given
			var sA2 := 0.0
			var sAv2 := 0.0
			for c in K:
				if not c.has("ft"):
					continue
				if bool(c["fest"]):
					s_fest += float(c["r"]) * (c["f2"] as Vector2).x
				else:
					sA2 += float(c["r"]) * float(c["r"]) * float(c["A"])
					sAv2 += float(c["r"]) * (float(c["A"]) * float(c["vx"]) - float(c["B"]))
			var w_alt2 := wn2
			wn2 = (antr + kp * wt + sAv2 - s_fest) / (a + kp + sA2)
			tq2 = kp * (wt - wn2)
			if absf(tq2) > t_lim:
				tq2 = signf(tq2) * t_lim
				wn2 = (antr + tq2 + sAv2 - s_fest) / (a + sA2)
			for c in K:
				if not c.has("ft"):
					continue
				var sx2: float = wn2 * float(c["r"]) - float(c["vx"])
				if bool(c["fest"]):
					# a sliding tyre never turns the slip round within one step: then it grips (rolls) again
					var fx_alt: float = (c["f2"] as Vector2).x
					if K.size() == 1 and absf(fx_alt) > 1.0e-6 and sx2 * fx_alt < 0.0:
						wn2 = float(c["vx"]) / float(c["r"])
						tq2 = clampf(kp * (wt - wn2), -t_lim, t_lim)
						var fx_n := clampf((a * (om_w - wn2) + tc + tq2) / float(c["r"]), -absf(fx_alt), absf(fx_alt))
						c["f2"] = Vector2(fx_n, (c["f2"] as Vector2).y)
				else:
					var sy2: float = -float(c["vy"])
					var f3 := Vector2(float(c["A"]) * sx2 + float(c["B"]), float(c["A"]) * sy2 + float(c["By"]))
					var lim2: float = (float(c["mug"]) + (float(c["mu"]) - float(c["mug"])) * exp(-Vector2(sx2, sy2).length() / STRIBECK_V)) * float(c["fg"])
					if f3.length() > lim2:
						f3 = f3 * (lim2 / f3.length())
						c["fest"] = true
					c["f2"] = f3
			if is_nan(wn2):
				wn2 = w_alt2
		# forces on the body, anchors for the next step
		var gleitet := false
		var fax := 0.0
		var ee: Array = [Vector2.ZERO, Vector2.ZERO]
		for c in K:
			var nrm: Vector3 = c["nrm"]
			var pc: Vector3 = c["pc"]
			var f: Vector3 = nrm * float(c["fn"]) + (c["plus"] as Vector3)
			if c.has("ft"):
				var f2: Vector2 = c["f2"]
				var sx: float = wn2 * float(c["r"]) - float(c["vx"])
				var sy: float = -float(c["vy"])
				if bool(c["fest"]):
					ee[int(c["slot"])] = f2 / float(c["k"])           # the anchor is dragged along: the spring stays at the limit
					gleitet = true
				else:
					var e: Vector2 = (w["e"] as Array)[int(c["slot"])]
					ee[int(c["slot"])] = (e + Vector2(sx, sy) * dt) / (1.0 + float(c["lam"]))
				# rolling resistance (more in mud / snow), against the motion over the ground
				var f_roll := -float(c["roll"]) * float(c["fn"]) * tanh(float(c["vx"]) / 0.05) if int(c["slot"]) == 0 else 0.0
				f += (c["ft"] as Vector3) * (f2.x + f_roll) + (c["lt"] as Vector3) * f2.y
				if int(c["slot"]) == 0:
					w["zug"] = lerpf(float(w["zug"]), clampf(f2.x / maxf(float(c["fn"]), 0.1), -1.5, 1.5), 0.3)
			_kraft(f, pc - xf.origin)
			(w["kraefte"] as Array).append([xf.affine_inverse() * pc, bas.inverse() * f])   # (Mover: they turn the rockers)
			if int(c["slot"]) == 1:
				fax += f.dot(up)                                   # what the step face carries of this wheel (lifts the hub)
		w["e"] = ee
		w["fax"] = fax
		w["gleitet"] = gleitet
		w["w"] = wn2
		w["T"] = tq2 + tc
		w["P"] = (tq2 + tc) * wn2
		w["T_scheibe"] = tq2 if tab.get("moment_regler", false) else 0.0
		var c0: Dictionary = K[0]
		w["fn"] = float(c0["fn"])
		w["pc"] = c0["pc"]
		w["nrm"] = c0["nrm"]
		w["fx"] = (c0["f2"] as Vector2).x if c0.has("f2") else 0.0
		w["fy"] = (c0["f2"] as Vector2).y if c0.has("f2") else 0.0
		if int(c0["slot"]) != 0:
			w["zug"] = 0.0                                     # (no ground under the wheel)
		var umf := wn2 * (float(c0["r"]) if c0.has("r") else rr)
		var vx0: float = float(c0["vx"]) if c0.has("vx") else 0.0
		var gross := maxf(absf(vx0), absf(umf))
		# (standing: no slip shown - below SCHLUPF_AB the ratio of two tiny speeds says nothing)
		w["schlupf"] = clampf((umf - vx0) / gross, -1.0, 1.0) if gross >= SCHLUPF_AB else 0.0
	_strom(dt)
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


func _strom(dt: float) -> void:
	"""Leistung und Strom aller Motoren (und die Drehung der Räder für das Bild)"""
	for w in raeder:
		# Strom: aus dem Drehmoment (nicht aus der mechanischen Leistung): ein Motor, der am Hang oder an einer Stufe hält,
		# zieht Strom, auch wenn sich nichts dreht. I = T / kt mit kt = Drehmoment / (Leistung / Spannung); Wärme in der
		# Wicklung am vollen Moment = VERLUST der Leistung (Annahme). Die Bremse (kein Fahrbefehl) hält ohne Strom.
		var pw := float(w["P"])
		leistung_jetzt += maxf(0.0, pw)
		var p_el := 0.0
		if not bremsen:
			var anteil := absf(float(w["T"])) / maxf(float(bp["moment"]), 0.01)
			p_el = pw + VERLUST * float(bp["leistung"]) * anteil * anteil
		total_current += absf(p_el) / U_AKKU
		w["spin"] = wrapf(float(w["spin"]) + float(w["w"]) * dt, -PI, PI)


func _rad_geometrie(st: Strahlen, w: Dictionary, oben: Vector3, up: Vector3, h: Vector3, achse: Vector3,
		fw: float, rr: float, kfed: float, cdam: float, dt: float) -> Dictionary:
	"""Wo steht die Nabe auf ihrer Federachse und was berührt der Reifen? -> {comp (Einfederung m), boden ("" = keiner),
	pc, nrm, tief (m in den Anschlag gedrückt), wand ({} oder p, n, pen, boden, seite)}.
	Normal: die Kugel (Ø = Rad) von ganz oben nach unten schieben - wo sie anstösst, steht das Rad. Trifft sie dabei
	etwas Steiles (Stufe, Kante neben der Nabe, Wand; Normale mehr als 60° von der Federachse), oder steht schon ganz oben
	etwas Steiles im Weg, gilt der Weg «steil»: der Boden mit einem Strahl nach unten und die Stufe mit einem Fächer von
	Strahlen in der Radebene (das Rad als Kreis: Berührpunkt und Normale an der Stufe / Kante - zweiter Kontakt NEBEN dem
	Boden). Der Reifen gibt dort ein wenig nach (Kraft aus der Eindrückung), die Nabe hebt sich nur, wenn Stufe und Reibung
	sie tragen (Rad ohne eigene Masse an Feder und Dämpfer). Bis der Fächer nichts mehr findet (Rad ganz oben)."""
	var lauf := fw + bein_aus                               # (so tief hängt das Rad höchstens; hochgezogen weniger)
	var c0 := -bein_aus
	var out := {"comp": c0, "boden": "", "pc": oben - up * (lauf + rr), "nrm": up, "tief": 0.0, "wand": {}}
	_q.transform = Transform3D(Basis(), oben)
	_q.motion = Vector3.ZERO
	var info0 := st.get_rest_info(_q)
	var steil := bool(w["steil"]) or (not info0.is_empty() and (info0["normal"] as Vector3).normalized().dot(up) < 0.5)
	if not steil:
		if not info0.is_empty():                           # already in the ground at the stop: bottomed out
			var pc0: Vector3 = info0["point"]
			out["comp"] = fw
			out["pc"] = pc0
			out["nrm"] = (info0["normal"] as Vector3).normalized()
			out["boden"] = boden_von(instance_from_id(int(info0["collider_id"])))
			out["tief"] = maxf(0.0, rr - (oben - pc0).length())
			return out
		_q.motion = -up * lauf
		var res := st.cast_motion(_q)
		if res.size() == 2 and res[1] < 1.0:
			var comp := fw * (1.0 - res[0]) if bein_aus == 0.0 else fw - lauf * res[0]
			var mitte_u := oben - up * lauf * res[1]
			_q.transform = Transform3D(Basis(), mitte_u)
			_q.motion = Vector3.ZERO
			var info := st.get_rest_info(_q)
			out["boden"] = "labor"
			out["pc"] = oben - up * (lauf * res[0] + rr)
			if not info.is_empty():
				var pc: Vector3 = info["point"]
				var nrm := (info["normal"] as Vector3).normalized()
				if nrm.dot(up) < 0.5:
					steil = true                               # the tyre meets something steep first (a step face, an edge beside the hub)
				out["pc"] = pc
				out["nrm"] = nrm
				out["boden"] = boden_von(instance_from_id(int(info["collider_id"])))
			out["comp"] = comp
		elif springt():
			# (the pushed sphere sometimes misses a big flat ground for one step: in a jump every strut counts, so a ray asks again)
			_ray.from = oben
			_ray.to = oben - up * (lauf + rr)
			var hs2 := st.intersect_ray(_ray)
			if not hs2.is_empty() and (hs2["normal"] as Vector3).dot(up) > 0.9:
				out["pc"] = hs2["position"]
				out["nrm"] = (hs2["normal"] as Vector3).normalized()
				out["boden"] = boden_von(instance_from_id(int(hs2["collider_id"])))
				out["comp"] = clampf(fw + rr - (oben - (hs2["position"] as Vector3)).dot(up), c0, fw)
		if not steil:
			return out
		out = {"comp": c0, "boden": "", "pc": oben - up * (lauf + rr), "nrm": up, "tief": 0.0, "wand": {}}
	# something steep at the wheel (it can touch the ground AND a step at the same time): the ground by a ray, the step
	# by rays in the wheel plane
	w["steil"] = true
	var comp_geo := c0 - 1.0
	_ray.from = oben
	_ray.to = oben - up * (fw + rr * 2.0)
	var hitr := st.intersect_ray(_ray)
	if not hitr.is_empty():
		var nb := (hitr["normal"] as Vector3).normalized()
		var cb := maxf(nb.dot(up), 0.3)
		comp_geo = fw - ((oben - (hitr["position"] as Vector3)).dot(up) - rr / cb)
		if comp_geo >= c0:
			out["nrm"] = nb if nb.dot(up) >= 0.05 else up
			out["boden"] = boden_von(instance_from_id(int(hitr["collider_id"])))
			if comp_geo > fw:
				out["tief"] = (comp_geo - fw) * cb
				comp_geo = fw
	var comp_frei := clampf((float(w["comp"]) + dt * float(w["fax"]) / maxf(cdam, 1.0)) / (1.0 + dt * kfed / maxf(cdam, 1.0)), c0, fw)
	var comp2 := maxf(comp_geo, comp_frei)
	if comp_geo < c0 or comp_geo < comp_frei - 1.0e-4:
		out["boden"] = ""                                  # lifted off the ground (the step face carries the wheel)
		out["tief"] = 0.0
	out["comp"] = comp2
	var hub := oben - up * (fw - comp2)
	if out["boden"] != "":
		out["pc"] = hub - (out["nrm"] as Vector3) * rr
	# the fan of rays: the deepest point of the wheel circle in what stands in front of / behind it
	var best := {}
	var best_pen := 0.0
	var best_a := 0.0
	var best_s := 1.0
	for s in [1.0, -1.0]:
		for a in WAND_FAECHER:
			var d: Vector3 = h * (s * cos(a)) + up * sin(a)
			_ray.from = hub
			_ray.to = hub + d * rr
			var hr := st.intersect_ray(_ray)
			if not hr.is_empty():
				var pen := rr - hub.distance_to(hr["position"])
				if out["boden"] != "" and (hub - (hr["position"] as Vector3)).normalized().dot(out["nrm"]) > 0.985:
					continue                                   # (that is the ground under the wheel again, not a step)
				if pen > best_pen:
					best_pen = pen
					best = hr
					best_a = a
					best_s = s
	var da := WAND_SCHRITT * 0.5
	if not best.is_empty():
		for it in 3:                                       # finer around the best ray (an edge lies between two rays)
			for a2 in [best_a - da, best_a + da]:
				var d2: Vector3 = h * (best_s * cos(a2)) + up * sin(a2)
				_ray.from = hub
				_ray.to = hub + d2 * rr
				var hr2 := st.intersect_ray(_ray)
				if not hr2.is_empty():
					var pen2 := rr - hub.distance_to(hr2["position"])
					if pen2 > best_pen:
						best_pen = pen2
						best = hr2
						best_a = a2
			da *= 0.5
		var p: Vector3 = best["position"]
		out["wand"] = {"p": p, "n": (hub - p).normalized(), "pen": best_pen, "boden": boden_von(instance_from_id(int(best["collider_id"]))), "seite": false}
	else:
		for s in [1.0, -1.0]:                              # the side of the tyre against a wall
			_ray.from = hub
			_ray.to = hub + achse * (s * rad_b() * 0.5)
			var hs := st.intersect_ray(_ray)
			if not hs.is_empty():
				var pen3 := rad_b() * 0.5 - hub.distance_to(hs["position"])
				if pen3 > best_pen:
					best_pen = pen3
					out["wand"] = {"p": hs["position"], "n": -achse * s, "pen": pen3, "boden": boden_von(instance_from_id(int(hs["collider_id"]))), "seite": true}
	if (out["wand"] as Dictionary).is_empty():
		w["steil"] = false                                 # nothing steep any more: from the next step the normal way
	return out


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
		for e in w["kraefte"]:                              # every force of the ground on this wheel [point, force] (body frame)
			var q: Vector3 = e[0]
			var fl: Vector3 = e[1]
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
		var comp := float(w["comp"]) if (bool(w["kontakt"]) or bool(w["steil"])) else -bein_aus
		var sink := float(bd["sinken"]) if bool(w["kontakt"]) else 0.0
		var m := oben - Vector3(0, fw - comp + sink, 0)
		k.position = m
		(w["lenk"] as Node3D).rotation = Vector3(0, float(w["phi"]), 0)
		(w["dreh"] as Node3D).rotation = Vector3(0, 0, -float(w["spin"]))
		if w["arm"] != null:                             # Quad: swing arm and spring follow the wheel
			BILD.quad_rad(self, w, m)
	if tab["wippen"]:
		BILD.wippen_stellen(self)


func _balken(nm: String, a: Vector3, b: Vector3, dick: float) -> void:
	var mi := _bild_n.get_node_or_null(nm) as MeshInstance3D
	if mi == null:
		mi = MeshInstance3D.new()
		mi.name = nm
		var bm := BoxMesh.new()
		bm.size = Vector3(1, dick, dick)
		mi.mesh = bm
		mi.material_override = _mat(Color(0.9, 0.55, 0.1) if nm.ends_with("c") else Color(0.45, 0.45, 0.47), 0.5, 0.4)
		_bild_n.add_child(mi)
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
