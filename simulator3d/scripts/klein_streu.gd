extends Node3D
## Kleine Objekte (Nr. haeuser-4): Steine, Zapfen, Laub, Pilze, Kraut, Blumen, Sträucher, Schilf, Treibholz, Heu, Becher, Bretter und Beete in
## den Welten und an den Orten im Bergtal (das Tal selbst hat seine eigenen: boden_streu.gd, boden_nah.gd). Aufruf nach dem Bau der Szene
## (main.gd _build_scene): bauen(main).
##
## - Nester statt gleichmässiger Streuung: je Feld von 16 m einige Nester, dazu Nester am Fuss von Hecken, Zäunen und Mauern, unter Bäumen und
##   am Wasser. Fest am Ort berechnet, der Zufall der Szene bleibt unberührt.
## - Gebaut werden nur die Felder rund um die Ansicht und um MoveEye, höchstens JE_BILD_US je Bild; je Feld und Art ein MultiMesh. Am Rand der
##   Sichtweite werden die Dinge einzeln kleiner (shaders/klein.gdshader).
## - Zwei Fassungen ohne Sprung: die feine wird zwischen 4 und 7 m im Schattierer zur groben (klein_netz.gd), erst danach wechselt das Netz.
## - Nie auf Wegen, Plätzen, in Türen, an Sensoren, in Hindernissen (klein_orte.gd). Um MoveEye 2 m frei, danach nur so hoch wie FREI_*:
##   nichts ragt ihm in den Blick. Keine Hindernisse, nichts im Wärmebild.
## - Jahreszeit: Frühling und Sommer Blumen, Herbst Laub und Pilze, Winter nur Festes und dürre Halme, mit Schnee obenauf.
## - Aus: --quality (Flora «alt»), MW_KLEINES=alt, Bergtal ohne Ort, Ort von der Karte, Spielorte (WELTEN); im Testlauf und Prüfstand unsichtbar. Leichte Fassung: nur die festen Dinge bis 20 m.
## Test: werkzeuge/klein_test.gd, Bilder und Bildzeit: werkzeuge/klein_bilder.gd

const Quality = preload("res://scripts/quality.gd")
const Flora = preload("res://scripts/flora.gd")
const Worlds = preload("res://scripts/worlds.gd")
const Netz = preload("res://scripts/klein_netz.gd")
const Orte = preload("res://scripts/klein_orte.gd")
const FELD := 16.0
const WEIT := 36.0                     # m: so weit um die Ansicht werden Felder gebaut
const WEIT_ME := 30.0                  # m: um MoveEye, immer da
const LEICHT_WEIT := 20.0
const GRUPPE := 8.0                    # m: Pflanzen in kleineren Gruppen, damit nur die nächsten fein sind
const STRAUCH_WEG := 25.0              # m: so weit vor MoveEye (±70°) kein Strauch
const NAH := 7.0                       # m: ab hier ist jede Pflanze in der groben Form (klein_netz.gd MORPH_BIS)
const JE_BILD_US := 1500
const FREI_M := 2.0                    # um MoveEye gar nichts
const FREI_H := 0.1                    # m: so hoch darf etwas gleich daneben sein …
const FREI_STEIG := 0.045              # … und so viel mehr je Meter Abstand (bleibt weit unter dem Blick)
const WELTEN := ["ferienpark", "camping_voll", "lustig", "velodieb", "parkplatz", "stellplatz", "hofladen", "garten", "baustelle", "zuhause", "camping",
		"festival", "wald", "wild", "seeufer", "bauernhof", "pfadilager", "bergdorf"]
# Boden -> [Nester je 24 × 24 m, {Art: Gewicht}]; Jahreszeiten siehe _passt
const NESTER := {
	"wiese": [26, {"gaense": 5.0, "kraut": 3.0, "wiese": 3.0, "fruehling": 3.5, "halme": 1.5, "kiesel": 0.7, "laub": 1.0, "duerr": 1.6, "steine": 0.25}],
	"rasen": [12, {"gaense": 3.0, "kraut": 2.0, "kiesel": 1.0, "laub": 1.5, "fruehling": 1.0, "zapfen": 0.6}],
	"kies": [8, {"kiesel": 3.0, "kraut": 1.2, "laub": 1.5, "zapfen": 0.6}],
	"camp": [24, {"gaense": 4.0, "kraut": 2.5, "wiese": 2.5, "zapfen": 1.6, "kiesel": 1.6, "fruehling": 3.0, "halme": 1.0, "laub": 1.0, "duerr": 1.6}],
	"alp": [32, {"wiese": 6.0, "gaense": 2.0, "kraut": 1.5, "halme": 1.5, "fruehling": 5.0, "steine": 0.5, "laub": 0.6, "duerr": 3.0}],
	"hof": [20, {"heu": 4.0, "kiesel": 2.0, "kraut": 1.5, "halme": 0.8, "laub": 0.8, "duerr": 0.5}],
	"bau": [38, {"kiesel": 4.0, "steine": 1.0, "brett": 1.3, "kraut": 1.8, "halme": 1.6, "becher": 0.3, "duerr": 1.2}],
	"fest": [26, {"becher": 5.0, "kraut": 1.5, "kiesel": 1.0, "halme": 0.6, "laub": 0.5, "duerr": 0.6}],
	"zeltstadt": [18, {"gaense": 3.0, "kraut": 2.0, "becher": 1.6, "halme": 1.0, "wiese": 1.0, "laub": 0.8, "duerr": 1.0}],
	"weide": [9, {"kraut": 2.5, "halme": 2.0, "nessel": 0.6, "steine": 0.6, "laub": 1.0, "duerr": 2.0, "wiese": 1.0, "fruehling": 1.0}],
	"sand": [6, {"rund": 1.2, "kiesel": 1.6, "treibholz": 0.5, "duerr": 0.4}],
	"ufer": [22, {"rund": 2.0, "steine": 1.0, "treibholz": 0.8, "halme": 4.5, "kraut": 0.6, "duerr": 2.5}],
	"wald": [110, {"farn": 7.0, "altlaub": 7.5, "streu": 15.0, "moos": 4.5, "aeste": 1.6, "zapfen": 2.2, "pilz": 0.8, "strunk": 0.5, "stamm": 0.3, "steine": 0.9, "kraut": 0.8, "halme": 1.2, "laub": 1.5}]}
# Art -> [Stück je Nest von, bis, Radius m, Grösse von, bis, Luft zu Hindernissen m]
const ART := {
	"kraut": [3, 9, 1.8, 0.7, 1.2, 0.12], "wiese": [3, 10, 2.0, 0.75, 1.15, 0.2], "fruehling": [3, 9, 1.5, 0.8, 1.15, 0.2], "halme": [3, 8, 0.9, 0.65, 1.1, 0.08],
	"gaense": [3, 8, 2.2, 0.8, 1.2, 0.15], "kiesel": [2, 5, 1.0, 0.6, 1.2, 0.15], "steine": [1, 3, 0.9, 0.55, 1.1, 0.5], "rund": [2, 5, 1.3, 0.6, 1.25, 0.4], "treibholz": [1, 2, 1.0, 0.7, 1.15, 0.6],
	"laub": [4, 11, 1.9, 0.8, 1.35, 0.1], "altlaub": [5, 11, 2.3, 0.9, 1.5, 0.1], "duerr": [2, 6, 1.1, 0.7, 1.1, 0.1], "zapfen": [1, 4, 1.4, 0.8, 1.15, 0.25],
	"pilz": [2, 4, 0.7, 0.75, 1.2, 0.2], "farn": [2, 6, 1.9, 0.7, 1.15, 0.5], "aeste": [1, 2, 0.9, 0.7, 1.1, 0.5], "strunk": [1, 1, 0.1, 0.6, 1.0, 0.7],
	"stamm": [1, 1, 0.1, 0.6, 0.9, 2.2], "nessel": [2, 4, 0.7, 0.7, 1.05, 0.1], "schilf": [1, 3, 1.1, 0.75, 1.1, 0.5], "apfel": [2, 4, 1.0, 0.9, 1.1, 0.2],
	"streu": [3, 7, 2.6, 0.9, 1.35, 0.1], "moos": [1, 3, 1.3, 0.7, 1.3, 0.2], "strauch": [1, 3, 0.9, 0.75, 1.1, 0.34], "heu": [2, 6, 1.5, 0.8, 1.3, 0.1],
	"becher": [1, 3, 1.3, 0.9, 1.1, 0.25], "brett": [1, 1, 0.3, 0.8, 1.05, 0.8]}
const SEITLICH := {"stamm": 2.0, "brett": 0.8, "streu": 1.2, "laub": 0.65, "altlaub": 0.65, "gaense": 0.7, "farn": 0.6, "treibholz": 0.7, "rund": 0.8, "steine": 0.8,
		"wiese": 0.45, "aeste": 0.7, "moos": 0.7, "heu": 0.75, "becher": 0.6, "schilf": 0.8, "strunk": 0.6}      # m: so weit reicht ein Stück zur Seite (sonst 0,3)
# Gruppe «meadow»: geht mit dem Schalter «Gras und Blumen auf der Wiese» an und aus, weicht begehbaren Häusern, bekommt keine zweite Schneeschicht
const GRAS := ["halme", "duerr", "nessel", "kraut", "wiese", "gaense", "fruehling", "farn"]
const LIEGT := ["laub", "altlaub", "kiesel", "zapfen", "stamm", "treibholz", "aeste", "apfel", "steine", "rund", "streu", "moos", "heu", "becher", "brett"]      # folgen dem Hang

static var _aktiv: Node3D = null         # die alte Szene wird erst nach dem Bau der neuen frei
var m
var orte
var felder := {}                        # Vector2i -> [Knoten, …]
var anzahl := {}                        # Art -> Stück (Test, Bericht)
var jahr := ""
var leicht := false
var alt := false
var merk = null                         # Test: ein Array -> jede Lage [Art, Lage, Höhe]
var focus_cam: Camera3D = null          # Bilderwerkzeug
var _offen: Array = []                  # Felder, die noch fehlen, das nächste zuletzt
var _job := {}
var _mitte := Vector2.INF
var _t := 0.0
var _fest := {}                         # Vector2i -> feste Dinge in diesem Feld
var _nz := FastNoiseLite.new()


# ---- Fragen ---------------------------------------------------------------------------------------------------------------
static func an(main) -> bool:
	return main != null and OS.get_environment("MW_KLEINES") != "alt" and Flora.stufe(main) != "alt" and str(main.scene) in WELTEN


static func soll_alt(main) -> bool:
	if main.get("testrun") != null and main.testrun.running:
		return true
	return main.get("pruef") != null and main.pruef.running


static func bauen(main) -> Node3D:
	if not an(main):
		if _aktiv != null and is_instance_valid(_aktiv):
			_aktiv._exit_tree()                                       # Szene ohne kleine Dinge: Materialien gleich abmelden
		return null
	var n: Node3D = (load("res://scripts/klein_streu.gd") as GDScript).new()
	n.name = "kleines"
	n.m = main
	_aktiv = n
	main.scenes.root.add_child(n)
	n._beginnen()
	return n


func _beginnen() -> void:
	leicht = Quality.lite() or OS.has_feature("web") or str(m.quality) == "simple" or Flora.stufe(m) == "lite"
	_nz.seed = 404
	_nz.frequency = 1.0 / 17.0
	orte = Orte.new(m)
	for e: Array in orte.alte:
		(e[0] as MeshInstance3D).layers = 0
	var fest: Array = orte.fest
	for e: Array in fest:
		var p: Vector3 = (e[2] as Transform3D).origin
		var k := Vector2i(floori(p.x / FELD), floori(p.z / FELD))
		if not _fest.has(k):
			_fest[k] = []
		_fest[k].append(e)
	jahr = _jahreszeit()
	_material()


func _jahreszeit() -> String:
	return str(load("res://scripts/bergtal.gd").season_of(m)) if orte != null and orte.im_tal else str(m.jahreszeit())


func _exit_tree() -> void:
	if _aktiv != self:                                            # die nächste Szene steht schon, ihr gehören die Materialien jetzt
		return
	_aktiv = null
	for mt: ShaderMaterial in Netz.alle_mats():
		m.ground_mats.erase(mt)
		if m.get("wind_fx") != null:
			m.wind_fx.blade_mats.erase(mt)


func _material() -> void:
	for a: String in Netz.ARTEN:
		Netz.mat(_weite(a), m.noise_tex)
	for mt: ShaderMaterial in Netz.alle_mats():
		if not m.ground_mats.has(mt):
			m.ground_mats.append(mt)                                # Schnee und Nässe des Wetters
			for w: String in ["snow_amount", "wet"]:
				var da = m.grass_mat.get_shader_parameter(w) if m.get("grass_mat") is ShaderMaterial else null
				mt.set_shader_parameter(w, float(da) if da != null else 0.0)


func _weite(art: String) -> float:
	return minf(float(Netz.ARTEN[art][1]), LEICHT_WEIT if leicht else 99.0)


# ---- Felder rund um die Ansicht -----------------------------------------------------------------------------------------------
func _process(dt: float) -> void:
	_t -= dt
	if _t <= 0.0:
		_t = 0.5
		var a := soll_alt(m)
		if a != alt:
			alt = a
			visible = not a
			for e: Array in orte.alte:
				if is_instance_valid(e[0]):
					(e[0] as MeshInstance3D).layers = e[1] if a else 0
		for mt: ShaderMaterial in Netz.alle_mats():
			mt.set_shader_parameter("wind", maxf(float(m.wind), 0.01))
			mt.set_shader_parameter("schnee_zeit", 1.0 if orte.im_tal and jahr == "winter" else 0.0)
		if _jahreszeit() != jahr:
			neu()
	if alt:
		return
	_suchen()
	if _job.is_empty() and not _offen.is_empty():
		_job = _anfang(_offen.pop_back())
	if not _job.is_empty():
		_weiter(Time.get_ticks_usec() + JE_BILD_US)


func neu() -> void:
	"""andere Jahreszeit: alles neu"""
	jahr = _jahreszeit()
	for k: Vector2i in felder.keys():
		_frei(k)
	_job = {}
	anzahl.clear()
	_mitte = Vector2.INF


func jetzt() -> void:
	"""Test, Bilder: alles Fehlende sofort bauen"""
	if _jahreszeit() != jahr:
		neu()
	_mitte = Vector2.INF
	_suchen()
	while not _job.is_empty() or not _offen.is_empty():
		if _job.is_empty():
			_job = _anfang(_offen.pop_back())
		_weiter(Time.get_ticks_usec() + 1000000)


func _suchen() -> void:
	var c: Camera3D = focus_cam if focus_cam != null else (get_viewport().get_camera_3d() if is_inside_tree() else null)
	if c == null:
		c = m.view_cam
	var p := Vector2(c.global_position.x, c.global_position.z)
	if p.distance_to(_mitte) < 3.0:
		return
	_mitte = p
	var soll := {}
	for e: Array in [[p, LEICHT_WEIT if leicht else WEIT], [_kopf(), LEICHT_WEIT if leicht else WEIT_ME]]:
		var o: Vector2 = e[0]
		var r: float = e[1]
		for j in range(floori((o.y - r) / FELD), floori((o.y + r) / FELD) + 1):
			for i in range(floori((o.x - r) / FELD), floori((o.x + r) / FELD) + 1):
				var nah := Vector2(clampf(o.x, i * FELD, (i + 1) * FELD), clampf(o.y, j * FELD, (j + 1) * FELD))
				if nah.distance_to(o) < r:
					soll[Vector2i(i, j)] = true
	for k: Vector2i in felder.keys():
		if not soll.has(k) and k != _job.get("k") and _mitte_von(k).distance_to(p) > WEIT + FELD * 1.3:
			_frei(k)
	_offen.clear()
	for k: Vector2i in soll:
		if not felder.has(k) and k != _job.get("k"):
			_offen.append(k)
	_offen.sort_custom(func(a: Vector2i, b: Vector2i) -> bool: return _mitte_von(a).distance_squared_to(p) > _mitte_von(b).distance_squared_to(p))


func _kopf() -> Vector2:
	if m.get("head") != null and (m.head as Node3D).is_inside_tree():
		return Vector2(m.head.global_position.x, m.head.global_position.z)
	return Vector2.ZERO


static func _mitte_von(k: Vector2i) -> Vector2:
	return (Vector2(k) + Vector2(0.5, 0.5)) * FELD


func _frei(k: Vector2i) -> void:
	for n: Node in felder[k]:
		n.queue_free()
	felder.erase(k)


# ---- ein Feld: zuerst die Nester, dann Stück für Stück -------------------------------------------------------------------------
func _passt(art: String) -> float:
	"""Jahreszeit: wie viel davon (0 = nichts)"""
	match art:
		"fruehling":
			return 1.0 if jahr == "fruehling" else 0.0
		"gaense":
			return {"fruehling": 1.0, "sommer": 0.8, "herbst": 0.15}.get(jahr, 0.0)
		"wiese":
			return {"fruehling": 0.6, "sommer": 1.0, "herbst": 0.2}.get(jahr, 0.0)
		"kraut":
			return {"fruehling": 1.0, "sommer": 0.9, "herbst": 0.5}.get(jahr, 0.0)
		"halme", "nessel", "farn":
			return {"fruehling": 0.6, "sommer": 1.0, "herbst": 0.6}.get(jahr, 0.0)
		"laub":
			return {"herbst": 2.6, "winter": 0.35}.get(jahr, 0.0)
		"pilz":
			return {"herbst": 2.0, "sommer": 0.5}.get(jahr, 0.0)
		"kiesel", "zapfen", "altlaub", "streu", "moos", "heu", "becher":
			return 0.25 if jahr == "winter" else 1.0                # unter dem Schnee
		"apfel":
			return 1.0 if jahr == "herbst" else 0.0
		"duerr":
			return {"winter": 1.0, "herbst": 0.5}.get(jahr, 0.0)
	return 1.0


func _waehlen(tab: Dictionary, r: RandomNumberGenerator) -> String:
	var s := 0.0
	for a: String in tab:
		s += float(tab[a]) * _passt(a)
	var w := r.randf() * s
	for a: String in tab:
		w -= float(tab[a]) * _passt(a)
		if w < 0.0:
			return a
	return ""


func _anfang(k: Vector2i) -> Dictionary:
	felder[k] = []
	var r := RandomNumberGenerator.new()
	r.seed = hash(k) ^ 0x6b1e
	var job := {"k": k, "r": r, "nester": [], "i": 0, "l": {}, "fest": {}}
	var von := Vector2(k) * FELD
	orte.einlesen(von, FELD)
	_feste(job)
	if leicht:
		return job
	var nester: Array = job["nester"]
	# 1. Nester auf der Fläche; das Rauschen lässt ganze Flecken leer
	for i in range(roundi(120.0 * FELD * FELD / 576.0)):
		var p := von + Vector2(r.randf(), r.randf()) * FELD
		var wer := r.randf()
		var b: String = orte.boden(p.x, p.y)
		if b == "" or b == "nass" or i >= roundi(float(NESTER[b][0]) * FELD * FELD / 576.0) or wer > (1.25 if b == "wald" else 0.76) + 0.9 * _nz.get_noise_2d(p.x, p.y):
			continue
		var a := _waehlen(NESTER[b][1], r)
		if a != "":
			nester.append([a, p, 1.0, Vector2.ZERO])
	var straeucher: bool = Worlds.world_of(str(m.scene)) == "ferienpark" or str(m.scene) == "camping"
	var bauer: bool = str(m.scene) in ["hofladen", "bauernhof"]
	# 2. am Fuss von Hecken, Zäunen und Mauern (lange dünne Hindernisse), an den Ecken der Häuser
	for o: Dictionary in _hindernisse(von):
		if not o.has("h"):
			continue
		var h: Vector2 = o["h"]
		var lang := maxf(h.x, h.y)
		var duenn := minf(h.x, h.y)
		var laengs := Vector2(1, 0) if h.x > h.y else Vector2(0, 1)
		var quer := Vector2(laengs.y, laengs.x)
		if lang > 0.9 and duenn <= 1.05 and lang > duenn * 2.6:
			for s: float in [-1.0, 1.0]:
				var t := -lang + r.randf() * 1.5
				while t < lang:
					var p2 := _aussen(o, laengs * t + quer * s * (duenn + 0.2))
					t += r.randf_range(0.6, 1.9)
					if _nz.get_noise_2d(p2.x * 2.0 + 70.0, p2.y * 2.0) > -0.22 and Rect2(von, Vector2(FELD, FELD)).has_point(p2):
						var a := _waehlen({"halme": 3.2, "kraut": 1.4, "nessel": 3.0 if bauer else 0.7, "laub": 1.7, "duerr": 2.6, "kiesel": 0.3}, r)
						if a != "":
							nester.append([a, p2, 0.6, _richtung(o, laengs)])
				var p6 := _aussen(o, laengs * (lang - 0.5) * (1.0 if r.randf() < 0.5 else -1.0) + quer * s * (duenn + 0.45))      # Sträucher am Ende der Hecke
				if straeucher and duenn > 0.3 and r.randf() < 0.4 and Rect2(von, Vector2(FELD, FELD)).has_point(p6):
					nester.append(["strauch", p6, 1.0, _richtung(o, laengs)])
		elif duenn >= 1.2 and lang >= 2.0:
			for s: Vector2 in [Vector2(1, 1), Vector2(-1, 1), Vector2(1, -1), Vector2(-1, -1)]:
				var p2 := _aussen(o, Vector2((h.x + 0.2) * s.x, (h.y - 0.4) * s.y))
				if r.randf() < 0.6 and Rect2(von, Vector2(FELD, FELD)).has_point(p2):
					var a := _waehlen({"halme": 2.5, "kraut": 1.5, "nessel": 2.5 if bauer else 0.5, "laub": 1.6, "duerr": 2.0}, r)
					if a != "":
						nester.append([a, p2, 0.5, _richtung(o, Vector2(0, 1))])
				var p5 := _aussen(o, Vector2((h.x + 0.5) * s.x, (h.y - 0.9) * s.y))      # Sträucher neben dem Haus
				if straeucher and r.randf() < 0.6 and Rect2(von, Vector2(FELD, FELD)).has_point(p5):
					nester.append(["strauch", p5, 1.0, _richtung(o, Vector2(0, 1)) * 0.8])
	# 3. unter Bäumen
	for t: Array in m.tree_spots:
		var p3: Vector2 = t[0]
		if not Rect2(von, Vector2(FELD, FELD)).has_point(p3):
			continue
		var nadel: bool = float(t[2]) < float(t[1]) * 1.3
		for a: String in (["zapfen", "zapfen", "altlaub", "aeste"] if nadel else ["laub", "laub", "altlaub", "halme", "duerr"]):
			if r.randf() < 0.75 * minf(1.0, _passt(a)):
				nester.append([a, p3 + Vector2.from_angle(r.randf() * TAU) * r.randf_range(0.2, 1.3), 1.0, Vector2.ZERO])
	if str(m.scene) == "garten" and Rect2(von, Vector2(FELD, FELD)).has_point(Vector2(4, -12)) and _passt("apfel") > 0.0:
		for i in range(3):
			nester.append(["apfel", Vector2(4, -12) + Vector2.from_angle(i * 2.1) * 0.9, 1.0, Vector2.ZERO])
	# 4. am Wasser
	for e: Array in orte.wasserlinien(von, FELD):
		var p4 := Vector2(e[0].x, e[0].z)
		var w := _nz.get_noise_2d(p4.x * 1.3, p4.y * 1.3 + 40.0)
		match str(e[1]):
			"schilf":
				if w > -0.2:
					nester.append(["schilf", p4, 1.0, Vector2.ZERO])
				elif r.randf() < 0.6:
					nester.append(["rund" if r.randf() < 0.7 else "treibholz", p4, 1.0, Vector2.ZERO])
			"strand":
				if w > 0.12 and r.randf() < 0.7:
					nester.append([["rund", "rund", "kiesel", "treibholz"][r.randi() % 4], p4, 1.0, Vector2.ZERO])
			"boeschung":                                            # zwischen Schilf und Wiese
				var a := _waehlen({"halme": 4.0, "rund": 1.3, "steine": 0.6, "kraut": 0.8, "treibholz": 0.3, "duerr": 3.0, "wiese": 0.6}, r)
				if w > -0.3 and a != "":
					nester.append([a, p4, 1.0, Vector2.ZERO])
			_:
				nester.append([["rund", "steine", "rund", "halme" if jahr != "winter" else "duerr"][r.randi() % 4], p4, 1.0, Vector2.ZERO])
	return job


func _hindernisse(von: Vector2) -> Array:
	var out := []
	var da := {}
	for j in range(int(FELD / 4.0)):
		for i in range(int(FELD / 4.0)):
			for o: Dictionary in m.ob_grid.get(Vector2i(floori(von.x / 4.0) + i, floori(von.y / 4.0) + j), []):
				if not da.has(o["id"]):
					da[o["id"]] = true
					out.append(o)
	return out


static func _aussen(o: Dictionary, p: Vector2) -> Vector2:
	var v: Vector3 = (o["b"] as Basis) * Vector3(p.x, 0, p.y)
	return (o["c"] as Vector2) + Vector2(v.x, v.z)


static func _richtung(o: Dictionary, p: Vector2) -> Vector2:
	var v: Vector3 = (o["b"] as Basis) * Vector3(p.x, 0, p.y)
	return Vector2(v.x, v.z)


func _weiter(bis: int) -> void:
	var nester: Array = _job["nester"]
	while int(_job["i"]) < nester.size():
		_nest(nester[_job["i"]])
		_job["i"] += 1
		if Time.get_ticks_usec() > bis:
			return
	_fertig()


func _nest(n: Array) -> void:
	var r: RandomNumberGenerator = _job["r"]
	var art: String = n[0]
	var w: Array = ART[art]
	var c: Vector2 = n[1]
	var kopf := _kopf()
	var ob: Array = m._ob_near(c)
	var pl: Array = orte.platten_bei(c.x, c.y, 3.5)
	var tabu: Array = orte.tabu.filter(func(t: Array) -> bool: return c.distance_to(t[0]) < float(t[1]) + 3.5)
	var fassung := r.randi()
	var fahl: bool = art == "schilf" and jahr == "winter"
	var hell: bool = orte.boden(c.x, c.y) in ["sand", "nass"] and art in ["rund", "kiesel", "steine"] and orte.fp != null      # am See heller Stein
	for i in range(maxi(1, roundi(r.randi_range(w[0], w[1]) * (float(n[2]) if float(n[2]) < 1.0 else 1.0)))):
		var d := Vector2.from_angle(r.randf() * TAU) * float(w[2]) * r.randf() * r.randf_range(0.5, 1.2)
		if n[3] != Vector2.ZERO:                                    # am Rand: der Kante entlang
			d = (n[3] as Vector2) * r.randf_range(-0.9, 0.9) + Vector2(r.randf_range(-0.1, 0.1), r.randf_range(-0.1, 0.1))
		var p := c + (d if i > 0 or n[3] != Vector2.ZERO else d * 0.2)
		var gr := r.randf_range(w[3], w[4])
		var rot := r.randf() * TAU
		var ton := r.randf()
		var v := (fassung + (0 if r.randf() < 0.6 else 1)) % int(Netz.ARTEN[art][0])
		if not _platz(art, p, gr, ob, pl, tabu, kopf):
			continue
		_dazu(art if art != "strauch" or jahr != "winter" else "reisig", v, _lage(art, p, gr, rot), Color(1.22, 1.2, 1.15) if hell else Color(1.3, 1.02, 0.95) if fahl else Color(0.8, 0.8, 0.79).darkened(0.2 * ton) if orte.im_tal and not art in Netz.GROB else Color(1, 1, 1).darkened(0.2 * ton))


func _platz(art: String, p: Vector2, gr: float, ob: Array, pl: Array, tabu: Array, kopf: Vector2) -> bool:
	"""darf hier etwas liegen?"""
	var dk := p.distance_to(kopf)
	var hoch: float = float(Netz.ARTEN[art][2]) * gr
	if dk < FREI_M or hoch > FREI_H + FREI_STEIG * dk:
		return false
	if art == "strauch" and _vor_moveeye(p, kopf):
		return false
	var b: String = orte.boden(p.x, p.y)
	if b == "" or (b == "nass" and not art in ["schilf", "rund", "steine", "treibholz"]) or (b != "nass" and b != "ufer" and art == "schilf") \
			or (b == "sand" and art in ["halme", "nessel", "farn", "fruehling", "wiese", "kraut", "gaense"]):
		return false
	for t: Array in tabu:
		if p.distance_to(t[0]) < float(t[1]):
			return false
	if Orte.auf(pl, p.x, p.y, 0.5 if art in ["laub", "altlaub", "farn", "wiese", "steine", "rund"] else 0.22):
		return false
	for o: Dictionary in ob:
		if float(m._ob_closest(o, p)[1]) < float(ART[art][5]) * gr:
			return false
	if orte.drinnen(p.x, p.y, float(SEITLICH.get(art, 0.3)) * gr):
		return false
	return true


func _vor_moveeye(p: Vector2, kopf: Vector2) -> bool:
	var d := p - kopf
	if d.length() > STRAUCH_WEG:
		return false
	var vorn := Vector2(0, -1)
	if m.get("rig") != null and is_instance_valid(m.rig) and m.rig.is_inside_tree():
		vorn = Vector2(-sin(m.rig.global_rotation.y), -cos(m.rig.global_rotation.y))
	return absf(vorn.angle_to(d)) < deg_to_rad(70.0)


func _lage(art: String, p: Vector2, gr: float, rot: float) -> Transform3D:
	var y: float = orte.boden_y.call(p.x, p.y)
	var b := Basis(Vector3.UP, rot)
	if art in LIEGT:
		var e := 0.5
		var n := Vector3(orte.boden_y.call(p.x - e, p.y) - orte.boden_y.call(p.x + e, p.y), 2.0 * e, orte.boden_y.call(p.x, p.y - e) - orte.boden_y.call(p.x, p.y + e)).normalized()
		if n.y < 0.9999:
			b = Basis(Quaternion(Vector3.UP, n)) * b
	return Transform3D(b.scaled(Vector3.ONE * gr), Vector3(p.x, y, p.y))


func _dazu(art: String, v: int, lage: Transform3D, farbe: Color, fest := false) -> void:
	v %= int(Netz.ARTEN[art][0])
	var key := "%s|%d" % [art, v]
	if art in Netz.GROB and not leicht:                              # Pflanzen in Gruppen von 8 m
		var gp := GRUPPE if art != "schilf" else GRUPPE * 0.5             # das Schilf ist fein am teuersten
		key += "|%d|%d" % [floori(lage.origin.x / gp), floori(lage.origin.z / gp)]
	if fest:                                                         # Beete bleiben eigene Netze: sie gehören nicht zur Wiese
		key += "|fest"
		_job["fest"][key] = true
	var l: Dictionary = _job["l"]
	if not l.has(key):
		l[key] = []
	l[key].append([lage, farbe])
	anzahl[art] = int(anzahl.get(art, 0)) + 1
	if merk != null:
		merk.append([art, lage, float(Netz.ARTEN[art][2]) * lage.basis.get_scale().y])


func _feste(job: Dictionary) -> void:
	"""Beete, Töpfe, Giesskanne: Ort steht fest, die Pflanzen wechseln mit der Jahreszeit"""
	var war := _job
	_job = job
	var kopf := _kopf()
	for e: Array in _fest.get(job["k"], []):
		var art: String = e[0]
		var v: int = e[1]
		var t: Transform3D = e[2]
		if (jahr == "winter" and art in ["topf", "kanne"]) or (leicht and art in ["randstein", "kanne"]):      # im Winter im Keller
			continue
		match art:
			"beet", "topfblume":
				match jahr:
					"fruehling":
						art = "tulpe" if art == "topfblume" or v % 4 < 3 else "fruehling"
					"sommer":
						art = "sommer"
					"herbst":
						art = "aster"
					_:
						if art == "topfblume":
							continue
						art = "duerr"
						t.basis = t.basis.scaled(Vector3.ONE * 0.6)
						if Orte._zahl(t.origin, 7.0) < 0.55:
							continue
			"salatbeet":
				if jahr == "winter":
					continue
				art = "salat"
		var p := Vector2(t.origin.x, t.origin.z)
		var hoch := float(Netz.ARTEN[art][2]) * t.basis.get_scale().y
		if e[0] in ["topf", "topfblume"]:                             # Töpfe stehen an der Wand: ab 5 m, sonst gar nicht
			if p.distance_to(kopf) < 5.0:
				continue
		elif p.distance_to(kopf) < FREI_M + 0.5 or hoch > FREI_H + 0.05 + FREI_STEIG * p.distance_to(kopf):
			continue
		_dazu(art, v % int(Netz.ARTEN[art][0]), t, e[3], true)
	_job = war


func _fertig() -> void:
	var k: Vector2i = _job["k"]
	var l: Dictionary = _job["l"]
	for key: String in l:
		var art := key.get_slice("|", 0)
		var liste: Array = l[key]
		var mitte := Vector3.ZERO
		for e: Array in liste:
			mitte += (e[0] as Transform3D).origin / liste.size()
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_colors = true
		mm.mesh = Netz.netz(art, int(key.get_slice("|", 1)), leicht)
		mm.instance_count = liste.size()
		var weit := 0.0
		for i in range(liste.size()):
			var t: Transform3D = liste[i][0]
			t.origin -= mitte
			weit = maxf(weit, Vector2(t.origin.x, t.origin.z).length())
			mm.set_instance_transform(i, t)
			mm.set_instance_color(i, liste[i][1])
		var g := _knoten(art, mm, mitte)
		g.visibility_range_end = _weite(art) + weit + 1.0
		felder[k].append(g)
		_anmelden(g, key, k)
		var nah := NAH + weit + 1.0                                     # dann steht jede Pflanze der Gruppe schon in der groben Form
		if art in Netz.GROB and not leicht and nah < g.visibility_range_end:
			var fern := MultiMesh.new()
			fern.transform_format = MultiMesh.TRANSFORM_3D
			fern.use_colors = true
			fern.mesh = Netz.grob(art, int(key.get_slice("|", 1)))
			fern.instance_count = liste.size()
			fern.buffer = mm.buffer
			var g2 := _knoten(art, fern, mitte)
			g2.visibility_range_begin = nah
			g2.visibility_range_end = g.visibility_range_end
			g.visibility_range_end = nah
			felder[k].append(g2)
			_anmelden(g2, key, k)
	_job = {}


func _anmelden(g: MultiMeshInstance3D, key: String, _k: Vector2i) -> void:
	"""Gras und Blumen in die Gruppe «meadow»; alles Gestreute weicht Zelten und Dingen, die später dazukommen (boden_frei.gd, Nr. sim-86)"""
	var art := key.get_slice("|", 0)
	if not ART.has(art) or _job["fest"].has(key):
		return
	if art in GRAS:
		g.add_to_group("meadow")
		g.visible = m.meadow_on
	if m.get("boden_frei") != null:
		m.boden_frei.neu(g)


func _knoten(art: String, mm: MultiMesh, mitte: Vector3) -> MultiMeshInstance3D:
	var g := MultiMeshInstance3D.new()
	g.set_meta("art", art)
	g.multimesh = mm
	g.position = mitte
	g.layers = 1
	g.material_override = Netz.mat(_weite(art), m.noise_tex)
	g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if Netz.ARTEN[art][3] and not leicht else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(g)
	return g
