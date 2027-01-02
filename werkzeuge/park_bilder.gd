extends SceneTree
## Bilder der Park-Dinge (Nr. haeuser-3, Punkt 7) im kleinen Studio, ohne den Simulator zu starten:
##   cd simulator3d && xvfb-run -a -s "-screen 0 1280x720x24" <godot> --path . --rendering-driver opengl3 -s "$PWD/../werkzeuge/park_bilder.gd" -- --aus <ordner/> [--nur bank,hecke] [--stufe 0|1|2] [--ohne-alt]
## Ohne Bild: <godot> --headless --path . -s … -- --zahlen   (Dreiecke, Flächen, Bauzeit, Masse je Teil und Stufe)
## _alt baut die echten heutigen Formen (bib_objekte.gd, bib_berg.gd, scenes.gd), _neu die Skripte park_*.gd; gleicher Blick, hellstes von vier
## Bildern. Nichts davon ist in den Welten.

const Szenen = preload("res://scripts/scenes.gd")
const Bib = preload("res://scripts/bib_berg.gd")
const Netz = preload("res://scripts/park_netz.gd")
const Boote = preload("res://scripts/park_boote.gd")
const Spiel = preload("res://scripts/park_spielplatz.gd")
const Wege = preload("res://scripts/park_wege.gd")
const BOOTE := ["rowboat", "pedalboat", "sailboat", "boat", "sunken_boat"]
const SPIEL := ["swing", "slide", "sandpit", "climbing", "seesaw"]
## Name: [Teile [[Art, q, Ort, Drehung], …], Auge, Ziel, Winkel, Zeit tag | nacht, Wasser]
const SICHT := {
	"ruderboot": [[["rowboat", {"col": "2a6fb0"}, Vector3.ZERO, 0.0]], Vector3(2.9, 1.9, 3.1), Vector3(0, 0.2, 0), 46.0, "tag", true],
	"ruderboot_innen": [[["rowboat", {"col": "c0392b"}, Vector3.ZERO, 0.0]], Vector3(1.3, 1.7, -2.5), Vector3(0, 0.25, 0.1), 50.0, "tag", true],
	"pedalo": [[["pedalboat", {"col": "f2c22e"}, Vector3.ZERO, 0.0]], Vector3(2.5, 1.7, 2.9), Vector3(0, 0.45, 0), 44.0, "tag", true],
	"pedalo_hinten": [[["pedalboat", {"col": "e85a1a"}, Vector3.ZERO, 0.0]], Vector3(-2.3, 1.9, -2.9), Vector3(0, 0.45, 0), 44.0, "tag", true],
	"segelboot": [[["sailboat", {"len": 7.0}, Vector3.ZERO, 0.0]], Vector3(10.5, 3.2, 9.5), Vector3(0, 4.3, -0.2), 46.0, "tag", true],
	"segelboot_hinten": [[["sailboat", {"len": 7.0}, Vector3.ZERO, 0.0]], Vector3(-3.8, 2.9, -6.0), Vector3(0, 1.1, -0.3), 52.0, "tag", true],
	"uferboot": [[["boat", {}, Vector3.ZERO, 0.0]], Vector3(3.8, 1.7, 3.9), Vector3(0, 0.3, 0), 46.0, "tag", false],
	"schaukel": [[["swing", {"seats": 3}, Vector3.ZERO, 0.0]], Vector3(3.4, 1.7, 5.6), Vector3(0, 1.15, 0), 50.0, "tag", false],
	"rutsche": [[["slide", {}, Vector3.ZERO, 0.0]], Vector3(5.6, 2.2, 6.2), Vector3(0, 1.9, 1.0), 46.0, "tag", false],
	"rutsche_hinten": [[["slide", {}, Vector3.ZERO, 0.0]], Vector3(-4.2, 2.4, -5.2), Vector3(0, 1.9, 0.5), 50.0, "tag", false],
	"sandkasten": [[["sandpit", {}, Vector3.ZERO, 0.0]], Vector3(3.4, 2.5, 4.3), Vector3(0, 0.1, 0.1), 46.0, "tag", false],
	"klettergeruest": [[["climbing", {}, Vector3.ZERO, 0.0]], Vector3(2.9, 1.8, 3.6), Vector3(0, 0.98, 0), 44.0, "tag", false],
	"wippe": [[["seesaw", {}, Vector3.ZERO, 0.0]], Vector3(1.9, 1.4, 3.1), Vector3(0, 0.45, 0), 50.0, "tag", false],
	"hecke": [[["hedge", {"len": 3.4, "h": 1.5}, Vector3(-3.4, 0, 0), 0.0], ["hedge", {"len": 3.4, "h": 1.5}, Vector3.ZERO, 0.0], ["hedge", {"len": 3.4, "h": 1.5}, Vector3(3.4, 0, 0), 0.0]], Vector3(4.6, 1.7, 5.0), Vector3(0.3, 0.7, 0), 50.0, "tag", false],
	"hecke_nah": [[["hedge", {"len": 3.4, "h": 1.5}, Vector3.ZERO, 0.0], ["hedge", {"len": 3.4, "h": 1.5}, Vector3(-3.4, 0, 0), 0.0]], Vector3(1.6, 1.6, 2.1), Vector3(0.0, 0.9, 0.3), 55.0, "tag", false],
	"brunnen": [[["fountain", {"r": 1.8}, Vector3.ZERO, 0.0]], Vector3(2.9, 2.0, 4.4), Vector3(0, 0.85, 0), 46.0, "tag", false],
	"brunnen_nah": [[["fountain", {"r": 1.8}, Vector3.ZERO, 0.0]], Vector3(1.5, 1.75, 2.1), Vector3(0, 1.0, 0), 50.0, "tag", false],
	"trog": [[["trough", {"len": 3.0}, Vector3.ZERO, 0.0]], Vector3(1.8, 1.7, 3.4), Vector3(-0.1, 0.55, 0), 48.0, "tag", false],
	"bank": [[["bench", {}, Vector3.ZERO, 0.0]], Vector3(1.55, 1.25, 1.95), Vector3(0, 0.45, 0), 48.0, "tag", false],
	"bank_seite": [[["bench", {}, Vector3.ZERO, 0.0]], Vector3(1.9, 0.75, 0.75), Vector3(0.45, 0.45, 0), 44.0, "tag", false],
	"laterne": [[["lamp", {"style": "lantern"}, Vector3.ZERO, 0.0]], Vector3(1.5, 1.7, 5.0), Vector3(0, 2.0, 0), 50.0, "tag", false],
	"laterne_kopf": [[["lamp", {"style": "lantern"}, Vector3.ZERO, 0.0]], Vector3(0.8, 3.3, 1.5), Vector3(0, 3.45, 0), 46.0, "tag", false],
	"laterne_nacht": [[["lamp", {"style": "lantern"}, Vector3.ZERO, 0.0], ["bench", {}, Vector3(-1.5, 0, -0.3), 0.15], ["hedge", {"len": 6.0, "h": 1.3}, Vector3(0, 0, -1.9), 0.0]], Vector3(1.8, 1.7, 5.6), Vector3(-0.4, 1.9, 0), 50.0, "nacht", false],
	"strassenlampe": [[["lamp", {"style": "street"}, Vector3.ZERO, 0.0]], Vector3(4.0, 1.7, 7.5), Vector3(0.5, 3.1, 0), 50.0, "tag", false],
	"wegleuchte": [[["lamp", {"style": "path"}, Vector3.ZERO, 0.0]], Vector3(0.9, 1.2, 1.5), Vector3(0, 0.55, 0), 42.0, "tag", false],
	"platzlampe": [[["lamp_post", {"h": 4.4}, Vector3.ZERO, 0.0]], Vector3(1.8, 1.7, 6.2), Vector3(0, 2.4, 0), 50.0, "tag", false],
	"spielplatz": [[["swing", {"seats": 3}, Vector3(-2.5, 0, -3.5), 0.0], ["slide", {}, Vector3(4.0, 0, -3.5), 0.5], ["sandpit", {}, Vector3(-1.2, 0, 1.6), 0.0], ["climbing", {}, Vector3(6.6, 0, 0.6), 0.3], ["seesaw", {}, Vector3(3.0, 0, 3.2), 0.5],
			["bench", {}, Vector3(-4.6, 0, 1.0), 1.3], ["lamp", {"style": "lantern"}, Vector3(-5.2, 0, -1.6), 0.0], ["hedge", {"len": 3.4, "h": 1.5}, Vector3(-3.4, 0, -6.6), 0.0], ["hedge", {"len": 3.4, "h": 1.5}, Vector3(0, 0, -6.6), 0.0],
			["hedge", {"len": 3.4, "h": 1.5}, Vector3(3.4, 0, -6.6), 0.0], ["hedge", {"len": 3.4, "h": 1.5}, Vector3(6.8, 0, -6.6), 0.0]], Vector3(-2.6, 2.6, 9.6), Vector3(1.0, 1.0, -1.0), 58.0, "tag", false],
	"dorfplatz": [[["fountain", {"r": 1.6}, Vector3.ZERO, 0.0], ["bench", {}, Vector3(-3.2, 0, -1.4), 0.9], ["bench", {}, Vector3(3.1, 0, -1.6), -0.8], ["lamp", {"style": "lantern"}, Vector3(-2.2, 0, -2.8), 0.0], ["lamp", {"style": "lantern"}, Vector3(4.2, 0, 0.6), 0.0],
			["hedge", {"len": 2.5, "h": 1.3}, Vector3(-2.5, 0, -4.2), 0.0], ["hedge", {"len": 2.5, "h": 1.3}, Vector3(0, 0, -4.2), 0.0], ["hedge", {"len": 2.5, "h": 1.3}, Vector3(2.5, 0, -4.2), 0.0]], Vector3(1.4, 1.9, 6.6), Vector3(0.2, 1.3, 0), 56.0, "tag", false],
}


class Ersatz extends Node:                      # was bib_objekte.gd und scenes.gd von main brauchen, mehr nicht
	var ambient := 15.0
	var quality := "normal"
	var colors = null
	var obj := {}
	var lamp_mats := []
	var lamps := []
	var _m := {}

	func mat(c: Color) -> StandardMaterial3D:
		if not _m.has(c):
			_m[c] = StandardMaterial3D.new()
			_m[c].albedo_color = c
			_m[c].roughness = 0.85
		return _m[c]

	func box(x: float, y: float, z: float) -> BoxMesh:
		var b := BoxMesh.new()
		b.size = Vector3(x, y, z)
		return b

	func add_mesh(parent: Node3D, mesh: Mesh, p: Vector3, m: Material, _t, rot := Vector3.ZERO, scl := Vector3.ONE) -> MeshInstance3D:
		var mi := MeshInstance3D.new()
		mi.mesh = mesh
		mi.position = p
		mi.rotation = rot
		mi.scale = scl
		mi.material_override = m
		parent.add_child(mi)
		return mi

	func ground_y(_x: float, _z: float) -> float:
		return 0.0

	func add_obstacle(_p: Vector3, _r: float, _l := false) -> void:
		pass

	func add_obstacle_node(_n: Node3D, _c: Vector3, _sx: float, _sz: float, _l := false) -> void:
		pass

	func set_obstacle_height(_h: float) -> void:
		pass

	func tmat(_k: String) -> Material:
		return null

	func tmat_fixed(_t: float) -> Material:
		return null

	func _mat_detail(_mt: StandardMaterial3D, _an: bool) -> void:
		pass


var vp: SubViewport
var cam: Camera3D
var sonne: DirectionalLight3D
var env: Environment
var himmel: ProceduralSkyMaterial
var welt: Node3D
var see: MeshInstance3D
var stufe := 2
var rauschen: NoiseTexture2D
static var _hecken := {}


func _arg(k: String, d := "") -> String:
	var a := OS.get_cmdline_user_args()
	var i := a.find(k)
	return a[i + 1] if i >= 0 and i + 1 < a.size() else d


func _initialize() -> void:
	_lauf.call_deferred()


static func teil(art: String, q: Dictionary, st: int) -> Netz:
	if art in BOOTE:
		return Boote.bauen(art, st, q)
	if art in SPIEL:
		return Spiel.bauen(art, st, q)
	if art == "lamp_post":
		return Wege.bauen("lamp", st, {"style": "lantern", "h": float(q["h"]) - 0.1})
	return Wege.bauen(art, st, q)


func _lauf() -> void:
	stufe = int(_arg("--stufe", "2"))
	if "--zahlen" in OS.get_cmdline_user_args():
		_zahlen()
		quit()
		return
	vp = SubViewport.new()
	vp.size = Vector2i(1280, 800)
	vp.msaa_3d = Viewport.MSAA_4X
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(vp)
	welt = Node3D.new()
	vp.add_child(welt)
	cam = Camera3D.new()
	cam.near = 0.05
	cam.far = 400.0
	vp.add_child(cam)
	cam.current = true
	sonne = DirectionalLight3D.new()
	sonne.shadow_enabled = true
	sonne.shadow_blur = 1.2
	sonne.shadow_normal_bias = 1.6
	sonne.shadow_bias = 0.06
	sonne.light_color = Color("fff6ea")
	sonne.rotation_degrees = Vector3(-42, 32, 0)
	vp.add_child(sonne)
	env = Environment.new()
	env.background_mode = Environment.BG_SKY
	env.sky = Sky.new()
	himmel = ProceduralSkyMaterial.new()
	env.sky.sky_material = himmel
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.80, 0.92, 1.0)
	env.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	var we := WorldEnvironment.new()
	we.environment = env
	vp.add_child(we)
	rauschen = NoiseTexture2D.new()
	rauschen.noise = FastNoiseLite.new()
	rauschen.seamless = true
	rauschen.width = 256
	rauschen.height = 256
	await rauschen.changed
	var boden := _flaeche(0.0, load("res://texturen/boden_rasen.jpg"), Color.WHITE)
	see = _flaeche(0.02, null, Color("33667a"))
	Netz.einfach(stufe == 0)
	var aus := _arg("--aus", "/tmp/")
	var zusatz := "" if stufe == 2 else "_stufe%d" % stufe
	for name: String in _arg("--nur", ",".join(SICHT.keys())).split(","):
		var v: Array = SICHT[name]
		see.visible = v[5]
		boden.visible = not v[5]
		_zeit(v[4] == "nacht")
		var weit: float = (v[1] as Vector3).distance_to(v[2])
		sonne.directional_shadow_max_distance = maxf(9.0, weit * 2.2)
		for neu: bool in ([true] if "--ohne-alt" in OS.get_cmdline_user_args() else [false, true]):
			for c in welt.get_children():
				c.free()
			for e: Array in v[0]:
				var t := Transform3D(Basis(Vector3.UP, e[3]), e[2])
				if neu:
					_neu(e[0], (e[1] as Dictionary).duplicate(), t, v[5])
				else:
					_alt(e[0], e[1], t)
				if v[4] == "nacht" and str(e[0]).begins_with("lamp"):
					var ol := OmniLight3D.new()
					ol.position = t * Vector3(0, 3.4, 0)
					ol.light_color = Color(1.0, 0.82, 0.55)
					ol.omni_range = 11.0
					ol.light_energy = 2.2
					welt.add_child(ol)
			cam.fov = v[3]
			cam.look_at_from_position(v[1], v[2], Vector3.UP)
			var bild := await _bild()
			var hell := 0.0
			for y in range(0, 800, 8):
				for x in range(0, 1280, 8):
					hell += bild.get_pixel(x, y).get_luminance()
			print("BILD %s %s: mittlere Helligkeit %.1f von 255" % [name, "neu" if neu else "alt", hell / 16000.0 * 255.0])
			bild.save_png("%s%s%s_%s.png" % [aus, name, zusatz, "neu" if neu else "alt"])
	quit()


func _flaeche(y: float, tex: Texture2D, col: Color) -> MeshInstance3D:
	var b := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(300, 300)
	b.mesh = pm
	b.position.y = y
	var mt := StandardMaterial3D.new()
	mt.albedo_color = col
	mt.roughness = 1.0 if tex != null else 0.25
	if tex != null:
		mt.albedo_texture = tex
		mt.uv1_scale = Vector3(110, 110, 1)
	b.material_override = mt
	vp.add_child(b)
	return b


func _zeit(nacht: bool) -> void:
	sonne.light_energy = 0.03 if nacht else 0.80
	env.ambient_light_energy = 0.03 if nacht else 0.40
	himmel.sky_top_color = Color("060a14") if nacht else Color("4a86c8")
	himmel.sky_horizon_color = Color("101824") if nacht else Color("c4d8e6")
	himmel.ground_horizon_color = himmel.sky_horizon_color
	himmel.ground_bottom_color = Color("0a0c0a") if nacht else Color("8a9a80")
	Netz.lampen_stoff().emission_energy_multiplier = 3.0 if nacht else 0.0


func _bild() -> Image:
	var best: Image = null
	var hell := -1.0
	for i in range(5):
		await process_frame
	for i in range(4):
		await RenderingServer.frame_post_draw
		var b: Image = vp.get_texture().get_image()
		var s := 0.0
		for y in range(0, b.get_height(), 16):
			for x in range(0, b.get_width(), 16):
				s += b.get_pixel(x, y).get_luminance()
		if s > hell:
			hell = s
			best = b
	return best


static func alt_wurzel(art: String, q: Dictionary, t: Transform3D) -> Array:
	"""[Ersatz, Knoten] mit der heutigen Form aus dem echten Code (nur Ebene 1 zählt)"""
	OS.set_environment("MW_PARK", "alt")                               # scenes.gd hängt sonst die neuen Dinge an
	var m := Ersatz.new()
	var w := Node3D.new()
	if art in ["boat", "lamp_post"]:
		var s := Szenen.new()
		s.m = m
		s.root = w
		s.rng.seed = 7
		if art == "boat":
			s.prop("boat", t.origin, t.basis.get_euler().y)
		else:
			s.lamp_post(t.origin, q["h"])
	else:
		var b := Bib.new(m, null, w)
		b.parts_of(art, t, q)
		b.finish()
	return [m, w]


func _alt(art: String, q: Dictionary, t: Transform3D) -> void:
	var a := alt_wurzel(art, q, t)
	for c: Node in (a[1] as Node3D).get_children():
		if c is OmniLight3D or (c is VisualInstance3D and c.layers == 2):
			c.free()
	for mi: MeshInstance3D in (a[1] as Node3D).find_children("*", "MeshInstance3D", true, false):
		mi.visibility_range_end = 0.0
		var mt := mi.material_override as StandardMaterial3D
		if mt != null and mt.albedo_color == Color.WHITE and not mt.vertex_color_use_as_albedo:
			mi.material_override = Netz.lampen_stoff()                      # ohne scenes.gd gibt die Bibliothek der Lampe kein Material
	welt.add_child(a[1])
	a[0].free()


func _neu(art: String, q: Dictionary, t: Transform3D, wasser: bool) -> void:
	if wasser and art == "rowboat":
		q["tief"] = 0.12
	var laub: Material = null
	if art == "hedge" and stufe > 0:
		var col := Color.html(str(q.get("col", "2f5a24")))
		if not _hecken.has(col):
			_hecken[col] = Netz.laub_stoff(col, rauschen)
		laub = _hecken[col]
	var mi := MeshInstance3D.new()
	mi.mesh = Netz.aus_daten(teil(art, q, stufe).daten(), laub)
	mi.transform = t
	if art == "sailboat":                                            # Segel sind hauchdünn und beschatten sich sonst selbst (Streifen)
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	welt.add_child(mi)


func _zahlen() -> void:
	var summe := [0, 0, 0]
	var zeit := [0.0, 0.0, 0.0]
	for e: Array in [["rowboat", {"tief": 0.12}], ["sunken_boat", {}], ["pedalboat", {}], ["sailboat", {"len": 7.0}], ["boat", {}], ["swing", {"seats": 3}], ["slide", {}], ["sandpit", {}], ["climbing", {}], ["seesaw", {}], ["hedge", {"len": 3.4, "h": 1.5}],
			["hedge", {"len": 6.0, "h": 1.3}], ["fountain", {"r": 1.8}], ["trough", {}], ["bench", {}], ["lamp", {"style": "lantern"}], ["lamp", {"style": "street"}], ["lamp", {"style": "path"}], ["lamp_post", {"h": 4.5}]]:
		var z := "%-12s %-20s" % [e[0], str(e[1]).replace("\"", "")]
		for st in range(3):
			var t0 := Time.get_ticks_usec()
			var b := teil(e[0], e[1], st)
			var d := b.daten()
			var ms := (Time.get_ticks_usec() - t0) / 1000.0
			summe[st] += b.zahl_dreiecke()
			zeit[st] += ms
			z += " | %d: %5d Dreiecke, %d Flächen, %5.1f ms" % [st, b.zahl_dreiecke(), d.filter(func(x: Variant) -> bool: return x != null).size(), ms]
		print("TEIL ", z)
	print("SUMME ", summe, " Dreiecke, ", zeit, " ms")
