extends Node3D
## Stellt die Maschinen und Geräte (Nr. sim-74, maschinen.gd) in die Orte: wenige je Ort, passend zur Jahreszeit. Die Welten rufen
## stelle() am Schluss ihres Baus auf, wenn alle Hindernisse stehen. Ist ein Platz besetzt, rückt das Gerät bis 7 m weiter, sonst fehlt es.
##   Eintrag: [Art, x, z, Drehung in Grad, wann]   wann: "" immer · "heu" Juni bis August ohne Schnee · "schnee" nur bei Schnee ·
##   "trocken" nur ohne Schnee. Zwei Einträge am gleichen Punkt teilen sich ein Hindernis (Schneefräse im Winter, Roller im Sommer).
## Nur Kulisse. Im Wärmebild ein Zwilling (Ebene 2). Leichte Fassung: einfache Netze, nur in der Nähe.
## Nie auf einem Wander- oder Tourenweg (maschinen_test misst es nach): dort gehen Figuren, Maggie und die Geschichten.
## MW_MASCHINEN=aus: keine (Vergleichstests der Häuser). Prüfläufe von MoveEye (Flora «alt») und MW_HAEUSER=alt: nichts davon, damit die Erkennung vergleichbar bleibt.

const Ma = preload("res://scripts/maschinen.gd")
const Netz = preload("res://scripts/haeuser_netz.gd")
const Haeuser = preload("res://scripts/haeuser_einbau.gd")

const ORTE := {
	"bergtal": [["balkenmaeher", 30.5, 38.5, 200.0, "trocken"], ["heureihe", 24.0, 47.5, 20.0, "heu"], ["heureihe", 27.4, 46.3, 20.0, "heu"],
			["heureihe", 30.8, 45.1, 18.0, "heu"], ["heureihe", 34.2, 43.9, 20.0, "heu"], ["bandrechen", 38.5, 47.0, 200.0, "heu"],
			["transporter", 78.0, -0.5, 80.0, ""], ["milchkannen", 72.5, -9.5, 0.0, "trocken"], ["zaungeraet", 95.0, -69.4, 0.0, "trocken"],
			["leiterwagen", 50.0, -6.0, 130.0, "trocken"], ["schlitten", 50.0, -6.0, 40.0, "schnee"],
			["rueckewagen", -30.0, -620.0, 60.0, ""], ["spaltbock", -38.0, -612.0, 0.0, ""], ["motorsaege", -36.4, -613.6, 120.0, ""]],
	"bergdorf": [["schneefraese", 17.6, -5.4, 200.0, "schnee"], ["motorroller", 17.6, -5.4, 200.0, "trocken"], ["schneeschaufeln", 20.0, -10.2, 0.0, "schnee"],
			["schlitten", 6.5, -5.0, 120.0, "schnee"], ["leiterwagen", 6.5, -5.0, 60.0, "trocken"]],
	"hofladen": [["balkenmaeher", -4.0, -6.0, 40.0, "trocken"], ["transporter", -20.0, -2.0, 200.0, ""], ["milchkannen", 7.0, -14.8, 0.0, ""],
			["spaltbock", -17.0, 4.0, 0.0, ""]],
	"camping": [["leiterwagen", 3.9, -4.0, 40.0, "trocken"], ["kanister", -3.0, -6.3, 20.0, ""], ["motorroller", 9.5, 3.0, 250.0, "trocken"],
			["auffahrkeile", -1.0, -9.7, 118.0, ""]],
	"stellplatz": [["auffahrkeile", 4.0, -17.2, 0.0, ""], ["kanister", -3.0, -17.4, 20.0, ""], ["motorroller", 6.4, -16.0, 230.0, "trocken"]],
	"ferienpark": [["leiterwagen", -50.0, -56.0, 60.0, "trocken"], ["kanister", 14.0, -16.0, 0.0, ""], ["auffahrkeile", 16.0, -24.0, 0.0, ""],
			["motorroller", 20.0, -18.0, 200.0, "trocken"]],
	"pfadilager": [["spaltbock", 9.0, 9.0, 0.0, ""], ["leiterwagen", -9.0, 8.0, 70.0, "trocken"], ["kanister", 6.0, -8.0, 0.0, ""]],
	"wald": [["spaltbock", 8.0, 7.0, 0.0, ""], ["motorsaege", 9.7, 5.8, 130.0, ""], ["rueckewagen", -14.0, 10.0, 60.0, ""]]}

const HINDERNIS := ["balkenmaeher", "transporter", "bandrechen", "spaltbock", "rueckewagen", "leiterwagen", "motorroller", "schneefraese"]
const AN_DER_WAND := ["schneeschaufeln", "milchkannen", "zaungeraet"]     # dürfen dicht an ein Haus oder einen Zaun
const NAH := 26.0                              # m: bis hier das feine Netz
const WEIT := 140.0
const KLEIN := ["kanister", "motorsaege", "auffahrkeile", "schlitten", "schneeschaufeln", "zaungeraet", "milchkannen"]     # früher weg

var m
var ort := ""
var dinge: Array = []                          # {art, node, wann, ort (Welt), soll}
var fehlt: Array = []                          # kein Platz gefunden (Test)
var _t := 0.0
static var _netze := {}


static func an(main) -> bool:
	return Haeuser.an(main) and OS.get_environment("MW_MASCHINEN") != "aus"


static func stelle(main, wurzel: Node3D, ort_: String, boden: Callable, gesperrt := Callable()) -> Node3D:
	"""boden(x, z) -> Punkt am Boden im Knoten wurzel; gesperrt(punkt) -> true: dort steht ein anderer Ort"""
	if not ORTE.has(ort_) or not an(main):
		return null
	var s = load("res://scripts/maschinen_orte.gd").new()
	s.name = "maschinen"
	s.m = main
	s.ort = ort_
	wurzel.add_child(s)
	s._baue(ORTE[ort_], boden, gesperrt)
	return s


static func netz(art: String, stufe: int, saat := 0.0) -> ArrayMesh:
	var k := "%s|%d|%.2f" % [art, stufe, saat]
	if not _netze.has(k):
		_netze[k] = Ma.netz(art, stufe, saat)
	return _netze[k]


func _baue(liste: Array, boden: Callable, gesperrt: Callable) -> void:
	var leicht: bool = Haeuser.leicht(m)
	Netz.einfach(leicht)
	var xf: Transform3D = (get_parent() as Node3D).transform
	var schon := {}
	for e in liste:
		var art: String = e[0]
		var ziel := Vector2(e[1], e[2])
		if gesperrt.is_valid() and gesperrt.call(boden.call(ziel.x, ziel.y)):
			continue
		var g: Array = Ma.ARTEN[art]
		var r: float = maxf(float(g[1]), float(g[2])) * 0.5
		var platz = schon.get(ziel, null)
		if platz == null:
			platz = ziel if art in AN_DER_WAND else _platz(ziel, r, boden, xf)
			if platz == null:
				fehlt.append(art)
				continue
			schon[ziel] = platz
			if art in HINDERNIS:
				var w: Vector3 = xf * (boden.call(platz.x, platz.y) as Vector3)
				m.add_obstacle_box(w, float(g[1]), float(g[2]), deg_to_rad(float(e[3])) + xf.basis.get_euler().y)
		dinge.append(_ding(art, platz, deg_to_rad(float(e[3])), str(e[4]), boden, leicht, dinge.size()))
	_wann()


func _platz(p: Vector2, r: float, boden: Callable, xf: Transform3D):
	for d in [0.0, 1.5, 3.0, 5.0, 7.0]:
		for i in range(1 if d == 0.0 else 8):
			var q := p + Vector2(cos(TAU * i / 8.0), sin(TAU * i / 8.0)) * float(d)
			var w: Vector3 = xf * (boden.call(q.x, q.y) as Vector3)
			if Vector2(w.x, w.z).length() > r + 2.2 and not m.blocked(Vector2(w.x, w.z), r + 0.15):
				return q
	return null


func _ding(art: String, p: Vector2, rot: float, wann: String, boden: Callable, leicht: bool, nr: int) -> Dictionary:
	var g: Array = Ma.ARTEN[art]
	var n := Node3D.new()
	n.name = "%s_%d" % [art, nr]
	var b := Basis(Vector3.UP, rot)
	var hx := float(g[1]) * 0.45
	var hz := float(g[2]) * 0.45
	var q := func(x: float, z: float) -> Vector3:
		var v := b * Vector3(x, 0, z)
		return boden.call(p.x + v.x, p.y + v.z)
	var vz: Vector3 = (q.call(0.0, hz) - q.call(0.0, -hz)).normalized()        # der Boden unter dem Gerät: es liegt satt auf
	var vx: Vector3 = (q.call(hx, 0.0) - q.call(-hx, 0.0)).normalized()
	var y := vz.cross(vx).normalized()
	var mitte: Vector3 = (q.call(hx, hz) + q.call(-hx, hz) + q.call(hx, -hz) + q.call(-hx, -hz)) * 0.25
	n.transform = Transform3D(Basis(y.cross(vz).normalized(), y, vz), mitte)
	add_child(n)
	var weit := WEIT * (0.4 if art in KLEIN else 1.0) * (0.6 if leicht else 1.0)
	var saat := float(nr % 3) / 3.0 if art == "heureihe" else 0.0
	if not leicht:
		_teil(n, netz(art, 2, saat), 0.0, NAH, 1)
	_teil(n, netz(art, 0, saat), 0.0 if leicht else NAH, weit, 1)
	var th := _teil(n, netz(art, 0, saat), 0.0, weit, 2)
	th.material_override = m.tmat("caravan")
	th.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return {"art": art, "node": n, "wann": wann, "p": p}


func _teil(n: Node3D, netz_: ArrayMesh, von: float, bis: float, ebene: int) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.mesh = netz_
	mi.layers = ebene
	mi.visibility_range_begin = von
	mi.visibility_range_end = bis
	mi.visibility_range_begin_margin = 1.0 if von > 0.0 else 0.0
	mi.visibility_range_end_margin = 1.0
	n.add_child(mi)
	return mi


func passt(wann: String) -> bool:
	var schnee: bool = m.weather == "snow" or (m.jahreszeiten != null and float(m.jahreszeiten.snow_now()) > 0.40)
	var zeit := str(m.jahreszeit())
	var bt = m.scenes.data.get("bergtal", null) if m.scenes != null else null
	if bt != null and bt.get("season") != null:              # das Bergtal hat seine eigene Jahreszeit
		zeit = str(bt.season)
		schnee = m.weather == "snow" or zeit == "winter"
	match wann:
		"schnee":
			return schnee
		"trocken":
			return not schnee
		"heu":
			return not schnee and zeit in ["sommer", "summer"]
	return true


func _wann() -> void:
	for d in dinge:
		(d["node"] as Node3D).visible = passt(d["wann"])


func _process(dt: float) -> void:
	_t += dt
	if _t > 1.0:
		_t = 0.0
		_wann()
