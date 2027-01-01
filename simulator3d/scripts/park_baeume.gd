extends Node3D
## Bäume statt Kugeln (Nr. haeuser-3 Punkt 3, haeuser-8): Ferienpark, Bergdorf, Hofladen, Pfadilager, Festival. Die Bibliothek
## (bib_objekte.gd add / many) ruft einzeln() / viele() mit ihrer fertigen Liste auf; hier stehen an genau denselben Orten die Bäume aus
## baeume.gd: nah mit Ästen und Blättern (gemeinsame Netze, baeume.gd _netz), ab NAH als 3D-Bild.
##   Tanne -> Tanne · Laubbaum, Baum mit Astloch -> Buche, Ahorn, Esche nach dem Ort · Obstbaum -> Obstbaum · Baumhütte -> Eiche
## Die alten Kugeln und Kegel bleiben im Wärmebild und werfen weiter den Schatten. Hindernisse, tree_spots und die Zufallsfolge der Szene
## rührt diese Datei nicht an. Leichte Fassung (Handy, Browser, «einfach»): nur das 3D-Bild, ohne Schatten.
## Wie früher (Kugeln): --quality (Flora «alt»), MW_PARKBAEUME=alt, MW_BAEUME=alt, Paket ohne Baum-Bilder (Pi); während eines
## Testlaufs oder des Prüfstands schaltet der Knoten in der Szene zurück.
## Test: werkzeuge/park_baeume_test.gd, Bilder und Bildzeit: werkzeuge/park_baeume_bilder.gd

const Baeume = preload("res://scripts/baeume.gd")
const Flora = preload("res://scripts/flora.gd")
const Worlds = preload("res://scripts/worlds.gd")
const ARTEN := {"conifer": ["tanne"], "tree": ["buche", "ahorn", "esche"], "knothole_tree": ["buche", "ahorn", "esche"],
		"orchard_tree": ["obst"], "tree_house": ["eiche"]}
const NAH := {"normal": 30.0, "hoch": 70.0}      # m: bis hier Äste und Blätter (normal 45 m war im Pfadilager zu schwer)
const FELD_NAH := 32.0                           # m: Gruppen der nahen Bäume (weiter weg rechnet die Grafik sie gar nicht)
const FELD := 256.0                              # m: Gruppen der 3D-Bilder (leichte Fassung: 128 m, bis LITE_WEIT)
const LITE_FELD := 128.0
const LITE_WEIT := 320.0
const HUETTE_HOCH := 2.7                         # m: so viel höher sitzt die Eiche der Baumhütte (ihr alter Stamm bleibt)
# 3D-Bild: Breite und Höhe so gestreckt, dass der Umriss der alten Kugeln bleibt (an den Bildern in texturen/ ausgemessen)
const BILD := {"tanne": Vector2(1.0, 1.11), "buche": Vector2(0.885, 0.97), "ahorn": Vector2(0.925, 0.985), "esche": Vector2(0.975, 0.94),
		"obst": Vector2(0.72, 0.81), "eiche": Vector2(0.735, 1.0)}
# Bauplan der nahen Bäume im selben Umriss, Teile wie in bib_objekte.gd: [Form, Radius, Höhe, Radius unten, x, y, z]
const LAUB := [["c", 0.15, 3.0, 0.19, 0.0, 1.5, 0.0], ["s", 1.0, 1.9, 0.0, 0.0, 4.55, 0.0], ["s", 0.95, 1.6, 0.0, 0.75, 4.0, 0.2],
		["s", 0.95, 1.6, 0.0, -0.7, 4.1, 0.4], ["s", 0.9, 1.5, 0.0, 0.25, 3.75, -0.75], ["s", 0.85, 1.5, 0.0, -0.3, 3.8, 0.15]]
const PLAN := {
	"tanne": [["c", 0.12, 2.0, 0.22, 0.0, 1.0, 0.0], ["k", 1.4, 4.8, 0.0, 0.0, 3.6, 0.0], ["k", 0.95, 3.9, 0.0, 0.0, 5.95, 0.0]],
	"buche": LAUB, "ahorn": LAUB, "esche": LAUB,
	"obst": [["c", 0.1, 1.6, 0.13, 0.0, 0.8, 0.0], ["s", 0.55, 1.0, 0.0, 0.0, 2.5, 0.0], ["s", 0.55, 0.9, 0.0, 0.55, 2.1, 0.1],
			["s", 0.55, 0.9, 0.0, -0.45, 2.15, 0.4], ["s", 0.5, 0.9, 0.0, -0.1, 2.05, -0.5]],
	"eiche": [["c", 0.25, 3.0, 0.27, 0.0, 1.5, 0.0], ["s", 1.5, 2.4, 0.0, 0.0, 5.9, 0.0], ["s", 1.4, 2.0, 0.0, 1.45, 4.9, 0.6],
			["s", 1.4, 2.0, 0.0, -1.2, 5.0, 0.9], ["s", 1.3, 2.0, 0.0, -0.25, 4.8, -1.5]]}
# so viel kleiner wird das nahe Netz gebaut (und grösser aufgestellt): gleicher Umriss, aber weniger, dafür grössere Zweige.
# Bei der Tanne rund halb so viele Karten; mit allen kostete der Tannenwald im Ferienpark 35 % mehr Bildzeit.
const WENIGER := {"tanne": 0.65}
# nah so gefärbt wie das 3D-Bild (Teiler je Farbe, ausgemessen mit park_baeume_bilder.gd --farben): kein Sprung beim Näherkommen.
const FARBE_NAH := {"tanne": Vector3(1.54, 0.68, 0.91), "buche": Vector3(1.5, 0.76, 0.83), "ahorn": Vector3(1.17, 0.72, 1.04),
		"esche": Vector3(0.82, 0.47, 0.72), "obst": Vector3(0.96, 0.44, 0.61), "eiche": Vector3(1.4, 0.75, 0.9)}
const MATT := 0.51                               # Laub im matten Zweig von baum_karten.gdshader (> 0.5): spiegelt den Himmel nur halb so stark
const SCHATTEN_K := 0.7                          # Schatten der alten Teile: so breit im Vergleich zur Krone (im Wald der Szenen 0.55)
const HUETTE_STAMM := ["c", 0.39, 5.9, 0.5, 0.0, 2.95, 0.0, "4a3624", 0, 0, 0, "tree"]   # der alte Stamm bis unter das Dach (darüber die Eiche)
const FRUCHT_R := 0.1                            # Kugeln bis zu diesem Radius sind Früchte

var main
var groups: Array = []                           # wie flora.gd: [[Kronen-Farben], [Materialien]] (baeume.gd sync_group)
var stufe := "normal"
var baeume := {}                                 # Baumart -> [Lage im Raum der Bibliothek, …] (Test)
var alt := false                                 # gerade stehen die Kugeln da
var _bm := {}
var _farben := {}                                # Name -> Kronen-Material
var _neu: Array = []                             # Materialien, die noch nicht in main.foliage_mats sind
var _alte: Array = []                            # [Netz, Material, Schatten, sichtbar]: die Kugeln, wie die Bibliothek sie gebaut hat
var _schoene: Array = []                         # die neuen Netze
var _fruechte: Array = []
var _bilder: Array = []                          # leichte Fassung: [Material, Art, Farben, kahl?]
var _karten: Array = []                          # [Material der nahen Blätter, Art, seine Bezugsfarbe (linear), Kronenfarbe beim letzten Abgleich]
var _geplant := false
var _t := 0.0


# ---- Fragen der Bibliothek ----------------------------------------------------------------------------------------------
static func an(bib) -> bool:
	if bib == null or bib.m == null or bib.root == null or OS.get_environment("MW_PARKBAEUME") == "alt" or Flora.stufe(bib.m) == "alt" \
			or not Baeume.gfx:
		return false
	for art: String in PLAN:
		if Baeume.imp_info(art).is_empty() or Baeume.foto(art) == null:
			return false                             # Paket ohne Baum-Bilder
	return true


static func hat(kind: String) -> bool:
	return ARTEN.has(kind)


static func krone(_kind: String, part: Array) -> bool:
	"""ersetzt der neue Baum diesen Teil im normalen Bild? (Früchte, Astloch und Hütte bleiben; den Stamm der Hütte stellt _huette neu)"""
	match str(part[0]):
		"k", "c":
			return true
		"s":
			return float(part[1]) > 0.3
	return false


static func viele(bib, kind: String, liste: Array, q: Dictionary, netze: Array) -> void:
	"""bib_objekte.gd many(): liste = [[Ort, Drehung, Grösse?], …], netze = die eben gebauten Netze der Art"""
	var v := _knoten(bib)
	for g in netze:
		if g is GeometryInstance3D and (g as GeometryInstance3D).layers == 1:
			v._nur_schatten(g)
	for e: Array in liste:
		var sc := float(e[2]) if e.size() > 2 else float(q.get("scale", 1.0))
		v._dazu(bib, kind, q, Transform3D(Basis(Vector3.UP, float(e[1])).scaled(Vector3.ONE * sc), e[0]))
	if kind == "orchard_tree":
		v._obst(bib, kind, liste, q)


static func einzeln(bib, kind: String, q: Dictionary, xf: Transform3D) -> void:
	"""bib_objekte.gd add(): ein Baum; seine alte Krone liegt dort nur noch im Wärmebild, hier wirft sie den Schatten"""
	var v := _knoten(bib)
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for part: Array in bib.make(kind, q)["p"]:
		if krone(kind, part):
			bib._append(st, part, Transform3D.IDENTITY)
	var mi := MeshInstance3D.new()
	mi.name = "alte_krone"
	mi.mesh = st.commit()
	mi.layers = 1
	mi.material_override = bib._vmat("wood")
	bib._lod(mi, "big")
	mi.transform = xf
	v.add_child(mi)
	v._nur_schatten(mi)
	if kind == "tree_house":
		v._huette(bib, xf)
	v._dazu(bib, kind, q, xf)


static func _knoten(bib) -> Node3D:
	var v: Node3D = (bib.root as Node3D).get_node_or_null("park_baeume")
	if v == null:
		v = (load("res://scripts/park_baeume.gd") as GDScript).new()
		v.name = "park_baeume"
		v.main = bib.m
		var f := Flora.stufe(bib.m)
		v.stufe = "lite" if f == "lite" or bib.is_lite() else f
		bib.root.add_child(v)
	return v


# ---- sammeln ------------------------------------------------------------------------------------------------------------
func _nur_schatten(g: GeometryInstance3D) -> void:
	_alte.append([g, g.material_override, g.cast_shadow, g.visible])
	_alte_stellen(_alte[-1])


func _alte_stellen(e: Array) -> void:
	var g: GeometryInstance3D = e[0]
	if not is_instance_valid(g):
		return
	if alt:
		g.material_override = e[1]
		g.cast_shadow = e[2]
		g.visible = e[3]
	elif e[2] == GeometryInstance3D.SHADOW_CASTING_SETTING_OFF:
		g.visible = false
	else:
		g.material_override = _schatten()
		g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY


static var _schatten_mat: ShaderMaterial = null


static func _schatten() -> ShaderMaterial:
	if _schatten_mat == null:
		_schatten_mat = Baeume.schatten_mat().duplicate()
		_schatten_mat.set_shader_parameter("k", SCHATTEN_K)
	return _schatten_mat


func _farbe(name: String, col: Color, laub: bool) -> ShaderMaterial:
	"""steht für die Krone (Farbe, Wind, Jahreszeit), wird selbst nie gezeichnet"""
	if not _farben.has(name):
		var fm := ShaderMaterial.new()
		fm.shader = load("res://shaders/foliage.gdshader")
		fm.set_shader_parameter("noise_tex", main.noise_tex)
		fm.set_shader_parameter("color", col)
		fm.set_meta("broad", laub)
		_farben[name] = fm
		_neu.append([fm, name.begins_with("obst")])
	return _farben[name]


static func _wuerfel(p: Vector3) -> float:
	"""0 bis 1, fest am Ort (kein Zufall aus der Szene)"""
	return float(absi(hash(Vector2i(roundi(p.x * 4.0), roundi(p.z * 4.0)) + Vector2i(77, 13))) % 1000) / 1000.0


func _dazu(bib, kind: String, q: Dictionary, xf: Transform3D) -> void:
	if _bm.is_empty():
		_bm = {"bark": {}, "cards": {}, "imp": {}, "crowns": [], "st": stufe, "bluete": {}, "netz": {},
				"schnee": Worlds.world_of(main.scene) == "bergtal" and load("res://scripts/bergtal.gd").season_of(main) == "winter"}
	var art: String = ARTEN[kind][0]
	if art == "buche":
		art = Baeume.split("buche", xf.origin)
	var fm: ShaderMaterial
	var w := _wuerfel(xf.origin)
	match kind:
		"conifer":
			var c1 := str(q.get("col", "24452a"))
			var c: Color = bib._color(c1)
			fm = _farbe("tanne " + c1, c, false) if w < 0.6 else _farbe("tanne dunkel " + c1, c.darkened(0.1), false)
		"orchard_tree":
			fm = _farbe("obst", bib._color("3d7a30"), true)
		_:
			var c2 := str(q.get("col", "3a6a2a"))
			var l: Color = bib._color(c2)
			fm = _farbe("laub " + c2, l, true) if w < 0.55 else _farbe("laub dunkel " + c2, l.darkened(0.12), true)
	var k: int = Baeume._k(_bm, fm)
	var fuss := xf
	if kind == "tree_house":
		fuss.origin.y += HUETTE_HOCH * xf.basis.get_scale().y
	var sc := xf.basis.get_scale().x
	var plan := _plan(art)
	var klein: float = WENIGER.get(art, 1.0) if stufe == "normal" else 1.0
	var str_: Vector2 = BILD[art]
	Baeume._add_imp(_bm, art, fuss.origin, fuss.basis.get_euler().y, sc * str_.x, sc * str_.y,
			Baeume._mitte(Baeume._bib_parts(plan, Transform3D(), 1.0)[0]) * sc, k, LITE_FELD if stufe == "lite" else FELD)
	if stufe != "lite":
		var netz: Dictionary = _bm["netz"]
		if not netz.has(art):
			netz[art] = {"d": _plan(art, klein), "cells": {}}
		var key := Baeume._cell(_bm, fuss.origin, FELD_NAH)
		if not netz[art]["cells"].has(key):
			netz[art]["cells"][key] = []
		netz[art]["cells"][key].append([fuss.scaled_local(Vector3.ONE / klein), Color(k, 0, 0, 0)])
	if not baeume.has(art):
		baeume[art] = []
	baeume[art].append(xf)
	if not _geplant:
		_geplant = true
		_bauen.call_deferred()


static func _plan(art: String, f := 1.0) -> Dictionary:
	"""PLAN in der Schreibweise der Bibliothek (baeume.gd _bib_parts); die Mitte der Krone liegt genau über dem Stamm"""
	var p: Array = PLAN[art]
	var mitte := Vector3.ZERO
	var n := 0
	for t: Array in p:
		if t[0] != "c":
			mitte += Vector3(t[4], 0.0, t[6])
			n += 1
	mitte /= maxi(1, n)
	var out := []
	for t: Array in p:
		var m: Vector3 = Vector3.ZERO if t[0] == "c" else mitte
		out.append([t[0], float(t[1]) * f, float(t[2]) * f, float(t[3]) * f, (float(t[4]) - m.x) * f, float(t[5]) * f, (float(t[6]) - m.z) * f, "3a6a2a", 0, 0, 0, "tree"])
	return {"p": out}


func _obst(bib, kind: String, liste: Array, q: Dictionary) -> void:
	"""die Früchte der Obstbäume, ein Netz je Gruppe von 64 m (im Winter und zur Blüte weg)"""
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var da := false
	for part: Array in bib.make(kind, q)["p"]:
		if str(part[0]) == "s" and float(part[1]) <= FRUCHT_R and not bib._skip(part):
			bib._append(st, part, Transform3D.IDENTITY)
			da = true
	if not da:
		return
	var netz := st.commit()
	var felder := {}
	for e: Array in liste:
		var key := Vector2i(floori((e[0] as Vector3).x / 64.0), floori((e[0] as Vector3).z / 64.0))
		felder[key] = felder.get(key, []) + [e]
	for key: Vector2i in felder:
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = netz
		mm.instance_count = felder[key].size()
		for i in range(felder[key].size()):
			var e: Array = felder[key][i]
			var sc := float(e[2]) if e.size() > 2 else float(q.get("scale", 1.0))
			mm.set_instance_transform(i, Transform3D(Basis(Vector3.UP, float(e[1])).scaled(Vector3.ONE * sc), e[0]))
		var mmi := MultiMeshInstance3D.new()
		mmi.name = "fruechte"
		mmi.multimesh = mm
		mmi.layers = 1
		mmi.material_override = bib._vmat("wood")
		bib._lod(mmi, "small")
		mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(mmi)
		_fruechte.append(mmi)


func _huette(bib, xf: Transform3D) -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	bib._append(st, HUETTE_STAMM, Transform3D.IDENTITY)
	var mi := MeshInstance3D.new()
	mi.name = "huette_stamm"
	mi.mesh = st.commit()
	mi.layers = 1
	mi.material_override = bib._vmat("wood")
	bib._lod(mi, "big")
	mi.transform = xf
	add_child(mi)
	_schoene.append(mi)


# ---- bauen --------------------------------------------------------------------------------------------------------------
func _weg() -> bool:
	"""die Szene ist schon wieder abgeräumt (Szenenwechsel im selben Bild)"""
	var n: Node = self
	while n != null:
		if n.is_queued_for_deletion():
			return true
		n = n.get_parent()
	return not is_inside_tree()


func _bauen() -> void:
	_geplant = false
	if _bm.is_empty() or _weg():
		return
	_anmelden()
	var vorher := get_child_count()
	Baeume.flush({"bm": _bm}, self, self, main.noise_tex)
	var nah: float = NAH.get(stufe, 0.0)
	for m: ShaderMaterial in groups[-1][1]:
		m.set_shader_parameter("near_d", nah)
		if m.shader.resource_path.ends_with("baum_karten.gdshader"):
			var art: String = (m.get_shader_parameter("foto_tex") as Resource).resource_path.get_file().trim_prefix("baum_").trim_suffix(".webp")
			_karten.append([m, art, (m.get_shader_parameter("foto_ref") as Color).srgb_to_linear(), Color(-1, 0, 0)])
			if art != "tanne":
				m.set_shader_parameter("conifer", MATT)
		if stufe == "lite" and m.shader.resource_path.ends_with("baum_fern.gdshader"):
			_bilder.append([m, (m.get_shader_parameter("imp_tex") as Resource).resource_path.get_file().trim_prefix("baum_imp_").trim_suffix(".webp"),
					groups[-1][0], false])
	for g: GeometryInstance3D in get_children().slice(vorher):
		if str(g.get_meta("flora_teil")) == "baum_fern":
			g.visibility_range_begin = 0.0           # Gruppen von 256 m: nah / fern entscheidet der Shader je Baum
			g.visibility_range_end = LITE_WEIT if stufe == "lite" else 0.0
		else:
			g.visibility_range_end = nah + FELD_NAH * 0.75
		g.visible = not alt
		_schoene.append(g)
	_bm = {}
	_stand()


func _anmelden() -> void:
	"""die neuen Kronen-Farben in die Liste der Szene (Wind, Herbst, kahl). Von den Laub-Farben blüht jede dritte (jahreszeiten.gd
	update): der Obstbaum bekommt diesen Platz, und es kommen immer drei dazu, damit die übrigen Bäume blühen wie bisher"""
	var obst := []
	var laub := []
	for e: Array in _neu:
		if not bool((e[0] as ShaderMaterial).get_meta("broad")):
			main.foliage_mats.append(e[0])
		elif e[1]:
			obst.append(e[0])
		else:
			laub.append(e[0])
	_neu.clear()
	var n := 0
	for fm in main.foliage_mats:
		if is_instance_valid(fm) and bool(fm.get_meta("broad", false)):
			n += 1
	var dazu := 0
	while not obst.is_empty() or not laub.is_empty() or dazu % 3 != 0:
		n += 1
		dazu += 1
		var aus := obst if n % 3 == 1 else laub
		var fm: ShaderMaterial = null
		if not aus.is_empty():
			fm = aus.pop_front()
		else:                                                        # Platzhalter, gehört zu keinem Baum
			fm = ShaderMaterial.new()
			fm.shader = load("res://shaders/foliage.gdshader")
			fm.set_shader_parameter("color", Color(0.2, 0.4, 0.15))
			fm.set_meta("broad", true)
		main.foliage_mats.append(fm)
	if main.colors != null:
		main.colors._tag = -1                                    # sonst fehlt die Herbstfarbe bis zum nächsten Tag


# ---- laufend ------------------------------------------------------------------------------------------------------------
func _soll_alt() -> bool:
	"""Testlauf und Prüfstand sehen die Kugeln (wie himmel.gd an)"""
	if OS.get_environment("MW_PARKBAEUME") == "alt":
		return true
	if main.get("testrun") != null and main.testrun.running:
		return true
	return main.get("pruef") != null and main.pruef.running


static func _grau(c: Vector3) -> Vector3:
	return Vector3.ONE * c.dot(Vector3(0.3, 0.6, 0.1))


func _angleichen(e: Array) -> void:
	"""die nahe Farbe folgt dem 3D-Bild durchs ganze Jahr: der matte Zweig des Shaders mischt 26 % Grau dazu, darum gilt der im Sommer
	ausgemessene Teiler (FARBE_NAH) nur für die Sommerfarbe und wird für die heutige Kronenfarbe umgerechnet"""
	var wie := "tanne" if e[1] == "tanne" else ("obst" if e[1] == "obst" else "laub")
	var fm: ShaderMaterial = null
	for name: String in _farben:
		if name.begins_with(wie):
			fm = _farben[name]
			break
	var heute: Color = fm.get_shader_parameter("color")
	if heute == e[3]:
		return
	e[3] = heute
	var c0: Color = (fm.get_meta("base", heute) as Color).srgb_to_linear()
	var c1 := heute.srgb_to_linear()
	var sommer := Vector3(c0.r, c0.g, c0.b)
	var jetzt := Vector3(c1.r, c1.g, c1.b)
	var vor: Vector3 = sommer / (FARBE_NAH[e[1]] as Vector3)
	var ziel: Vector3 = (vor * 0.74 + _grau(vor) * 0.26) / sommer * jetzt          # so viel Farbe soll herauskommen
	vor = ((ziel - _grau(ziel) * 0.26) / 0.74).max(jetzt * 0.15)
	var t := jetzt / vor
	var ref: Color = e[2]
	(e[0] as ShaderMaterial).set_shader_parameter("foto_ref", Color(ref.r * t.x, ref.g * t.y, ref.b * t.z).linear_to_srgb())


func _process(dt: float) -> void:
	_t -= dt
	if _t > 0.0:
		return
	_t = 0.25
	_stand()


func _stand() -> void:
	var a := _soll_alt()
	if a != alt:
		alt = a
		for e: Array in _alte:
			_alte_stellen(e)
		for g: GeometryInstance3D in _schoene:
			g.visible = not alt
	for g: Array in groups:
		Baeume.sync_group(g)
	for e: Array in _karten:
		_angleichen(e)
	for e: Array in _bilder:                                    # leichte Fassung: ein Bild je Art, im Winter das kahle
		var kahl: bool = e[1] in Baeume.IMP_KAHL and _wert(e[2], "bare") > 0.6
		var p := "res://texturen/baum_imp_%s%s.webp" % [e[1], "_kahl" if kahl else ""]
		if kahl != bool(e[3]) and ResourceLoader.exists(p):
			e[3] = kahl
			(e[0] as ShaderMaterial).set_shader_parameter("imp_tex", load(p))
	if not _fruechte.is_empty():
		var fm: ShaderMaterial = _farben["obst"]
		var reif: bool = alt or (_wert([fm], "bare") < 0.3 and _wert([fm], "blossom") < 0.1)
		for g: GeometryInstance3D in _fruechte:
			g.visible = reif and not alt                         # (die alten Kugeln bringen ihre eigenen Früchte mit)


static func _wert(farben: Array, was: String) -> float:
	var w := 0.0
	for fm: ShaderMaterial in farben:
		var v = fm.get_shader_parameter(was) if fm != null and bool(fm.get_meta("broad", false)) else null
		w = maxf(w, float(v) if v != null else 0.0)
	return w
