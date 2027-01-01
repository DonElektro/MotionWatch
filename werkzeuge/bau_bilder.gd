extends SceneTree
## Bilder der Baustelle (Nr. haeuser-3, Punkt 6) im kleinen Studio, ohne den Simulator zu starten:
##   cd simulator3d && xvfb-run -a -s "-screen 0 1280x720x24" <godot> --path . --rendering-driver opengl3 -s "$PWD/../werkzeuge/bau_bilder.gd" -- --aus <ordner/> [--nur kran,bagger] [--stufe 0|1|2] [--zahlen] [--ohne-alt]
## _alt baut die echten heutigen Kisten mit scenes.gd (_baustelle, prop), _neu die Skripte bau_*.gd; gleicher Blick. Hellstes von vier Bildern.
## «baustelle» = alles zusammen, so wie es im Plan (PLAN_BAUSTELLE.md) stehen soll. Nichts davon ist in den Welten.

const Szenen = preload("res://scripts/scenes.gd")
const Netz = preload("res://scripts/bau_netz.gd")
const Kran = preload("res://scripts/bau_kran.gd")
const Bagger = preload("res://scripts/bau_bagger.gd")
const Cont = preload("res://scripts/bau_container.gd")
const Geruest = preload("res://scripts/bau_geruest.gd")
const Material_ = preload("res://scripts/bau_material.gd")
const GELB := Color(0.95, 0.68, 0.1)
const OHNE_ALT := ["geruest", "rohbau", "karre", "absperrung", "mischer", "zement", "eisen", "schalbretter", "kies"]      # neu, heute gibt es nichts davon
## Name: [Auge, Ziel, Winkel]
const SICHT := {
	"kran": [Vector3(-17, 2.0, 24), Vector3(-5.5, 11.8, 0), 52.0], "kran_oben": [Vector3(-7.5, 23.5, 8.5), Vector3(-0.6, 20.9, 0), 46.0], "kran_haken": [Vector3(-13.2, 6.6, 3.4), Vector3(-11, 7.2, 0), 40.0],
	"bagger": [Vector3(-5.2, 2.2, 6.8), Vector3(0, 1.75, 1.0), 44.0], "bagger_hinten": [Vector3(5.0, 2.8, -5.0), Vector3(0, 1.5, 0.6), 46.0], "bagger_kabine": [Vector3(-2.9, 2.2, 3.1), Vector3(-0.4, 1.6, 0.5), 46.0],
	"container": [Vector3(7.0, 2.3, 6.4), Vector3(0.4, 1.15, 0), 42.0], "container_seite": [Vector3(-5.0, 1.7, 6.5), Vector3(-0.3, 1.25, 0), 42.0],
	"buero": [Vector3(3.4, 1.8, 7.8), Vector3(0.1, 1.25, 0), 44.0], "buero_hinten": [Vector3(-6.4, 3.2, 5.0), Vector3(0, 1.2, 0), 44.0],
	"geruest": [Vector3(4.4, 1.8, 8.2), Vector3(0, 2.5, 0), 46.0], "geruest_hinten": [Vector3(-4.2, 3.0, -6.2), Vector3(0, 2.4, 0), 50.0], "rohbau": [Vector3(-4.2, 1.7, 9.0), Vector3(0, 2.3, 0), 46.0],
	"backsteine": [Vector3(1.9, 1.5, 3.2), Vector3(0.6, 0.55, 0), 42.0], "zement": [Vector3(1.9, 1.5, 3.2), Vector3(0.6, 0.55, 0), 42.0], "paletten": [Vector3(1.9, 1.5, 3.2), Vector3(0.6, 0.55, 0), 42.0],
	"schalbretter": [Vector3(2.6, 1.5, 3.0), Vector3(0.6, 0.4, 0), 42.0], "eisen": [Vector3(2.6, 1.4, 2.9), Vector3(0.6, 0.35, 0), 42.0], "mischer": [Vector3(2.0, 1.5, 3.2), Vector3(0.6, 0.65, 0), 44.0],
	"karre": [Vector3(1.3, 1.1, 1.9), Vector3(-0.1, 0.35, 0), 42.0], "kisten": [Vector3(3.2, 2.0, 5.0), Vector3(0, 0.95, 0.2), 42.0], "kies": [Vector3(2.4, 2.4, 4.8), Vector3(0, 0.75, 0.2), 42.0],
	"faesser": [Vector3(1.7, 1.7, 2.9), Vector3(0, 0.42, 0), 42.0], "mauer": [Vector3(3.0, 1.7, 5.2), Vector3(0, 0.6, 0), 48.0], "rohre": [Vector3(5.4, 2.1, 4.6), Vector3(0.3, 0.4, 0), 44.0],
	"bauzaun": [Vector3(3.5, 1.7, 6.5), Vector3(0, 0.95, 0), 46.0], "absperrung": [Vector3(1.2, 1.3, 3.2), Vector3(0, 0.5, 0), 44.0], "kiste": [Vector3(1.2, 1.2, 1.9), Vector3(0, 0.38, 0), 42.0],
	"baustelle": [Vector3(-5.0, 1.7, 11.0), Vector3(1.0, 4.6, -16.0), 66.0], "baustelle_hoch": [Vector3(-24, 17, 10), Vector3(2, 3.0, -15), 50.0], "baustelle_innen": [Vector3(-10.5, 1.7, -14.5), Vector3(2.0, 2.2, -19.5), 62.0],
}


class Ersatz extends Node:                      # was scenes.gd von main braucht, mehr nicht
	var ambient := 15.0
	var window_mat: StandardMaterial3D
	var door_node: Node3D
	var door_light: OmniLight3D
	var bike_node: Node3D
	var obj := {}
	var test_props := {}
	var lamp_mats := []
	var lamps := []
	var kisten := []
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

	func pos_of(az: float, d: float, y := 0.0) -> Vector3:
		return Vector3(sin(deg_to_rad(az)) * d, y, -cos(deg_to_rad(az)) * d)

	func add_obstacle(p: Vector3, r: float, _l := false) -> void:
		kisten.append([p, r])

	func add_obstacle_box(p: Vector3, sx: float, sz: float, rot: float, _l := false) -> void:
		kisten.append([p, sx, sz, rot])

	func add_obstacle_node(n: Node3D, c: Vector3, sx: float, sz: float, _l := false) -> void:
		kisten.append([n.transform * c, sx, sz, n.rotation.y])

	func set_obstacle_height(_h: float) -> void:
		pass


class Platz extends Szenen:                       # die echte Baustelle, nur ohne Strasse, Wiese und Bäume
	func road(_z: float, _w := 5.0) -> void:
		pass

	func meadow(_n: int, _a: float, _b: float, _k := Callable()) -> void:
		pass

	func tree(_p: Node3D, _o: Vector3, _s: float, _c := -1) -> void:
		pass


var vp: SubViewport
var cam: Camera3D
var sonne: DirectionalLight3D
var env: Environment
var welt: Node3D
var stufe := 2


func _arg(k: String, d := "") -> String:
	var a := OS.get_cmdline_user_args()
	var i := a.find(k)
	return a[i + 1] if i >= 0 and i + 1 < a.size() else d


func _initialize() -> void:
	_lauf.call_deferred()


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
	sonne.shadow_normal_bias = 2.5
	sonne.shadow_bias = 0.12
	sonne.light_color = Color("fff6ea")
	sonne.light_energy = 0.80
	vp.add_child(sonne)
	env = Environment.new()
	env.background_mode = Environment.BG_SKY
	env.sky = Sky.new()
	var sm := ProceduralSkyMaterial.new()
	sm.sky_top_color = Color("4a86c8")
	sm.sky_horizon_color = Color("c4d8e6")
	sm.ground_horizon_color = sm.sky_horizon_color
	sm.ground_bottom_color = Color("8a9a80")
	env.sky.sky_material = sm
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.80, 0.92, 1.0)
	env.ambient_light_energy = 0.40
	env.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	var we := WorldEnvironment.new()
	we.environment = env
	vp.add_child(we)
	var boden := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(300, 300)
	boden.mesh = pm
	var mt := StandardMaterial3D.new()
	mt.albedo_texture = load("res://texturen/boden_rasen.jpg")
	mt.uv1_scale = Vector3(110, 110, 1)
	mt.roughness = 1.0
	boden.material_override = mt
	vp.add_child(boden)
	var aus := _arg("--aus", "/tmp/")
	var zusatz := "" if stufe == 2 else "_stufe%d" % stufe
	for name: String in _arg("--nur", ",".join(SICHT.keys())).split(","):
		var v: Array = SICHT[name]
		var gross := name.begins_with("baustelle") or name.begins_with("kran")
		sonne.directional_shadow_max_distance = 70.0 if gross else 22.0
		sonne.rotation_degrees = Vector3(-42, -28.0 if name.ends_with("_hinten") and name != "buero_hinten" else 32.0, 0)
		var art := name.get_slice("_", 0)
		for neu: bool in ([true] if art in OHNE_ALT or "--ohne-alt" in OS.get_cmdline_user_args() else [false, true]):
			for c in welt.get_children():
				c.free()
			if neu:
				_neu(art)
			else:
				_alt(art)
			cam.fov = v[2]
			cam.look_at_from_position(v[0], v[1], Vector3.UP)
			var bild := await _bild()
			var hell := 0.0
			for y in range(0, 800, 8):
				for x in range(0, 1280, 8):
					hell += bild.get_pixel(x, y).get_luminance()
			print("BILD %s %s: mittlere Helligkeit %.1f von 255" % [name, "neu" if neu else "alt", hell / 16000.0 * 255.0])
			bild.save_png("%s%s%s_%s.png" % [aus, name, zusatz, "neu" if neu else "alt"])
	quit()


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


# ---- heute ----------------------------------------------------------------------------------------------------------------
func _szene() -> Platz:
	var s := Platz.new()
	s.m = Ersatz.new()
	s.root = Node3D.new()
	s.rng.seed = 7
	return s


func _alt(art: String) -> void:
	var s := _szene()
	var weg := func(behalten: Callable, mitte: Vector3, dreh := 0.0) -> void:      # ein Teil der echten Baustelle, in die Mitte gerückt
		s._baustelle()
		for c in s.root.get_children():
			if not c is Node3D or not behalten.call(c):
				c.free()
		s.root.transform = Transform3D(Basis(Vector3.UP, dreh), Vector3.ZERO).affine_inverse() * Transform3D(Basis(), -mitte)
	match art:
		"baustelle":
			s._baustelle()
			for e in PLAETZE:                              # dieselben Verstecke am selben Ort
				s.prop(e[1], e[2], e[3])
		"kran":
			weg.call(func(c: Node3D) -> bool: return c.position.y > 10.0, Vector3(16, 0, -26))
		"bagger":
			weg.call(func(c: Node3D) -> bool: return c.position.is_equal_approx(Vector3(6, 0, -16)), Vector3(6, 0, -16), 0.7)
		"buero":
			weg.call(func(c: Node3D) -> bool: return c.position.is_equal_approx(Vector3(-14, 0, -10)), Vector3(-14, 0, -10))
		"rohre":
			weg.call(func(c: Node3D) -> bool: return is_equal_approx(c.position.z, -24.0), Vector3(-2.5, 0, -24))
		"kiste":
			weg.call(func(c: Node3D) -> bool: return c.position.is_equal_approx(Vector3(-6, 0, -8)), Vector3(-6, 0, -8), 0.2)
		"bauzaun":
			s._fence(Vector3(-5, 0, 0), Vector3(5, 0, 0), 2.0, Color(0.75, 0.75, 0.78))
		_:
			s.prop({"container": "container", "backsteine": "pallets", "paletten": "pallets", "kisten": "crates", "faesser": "barrels", "mauer": "wall"}[art], Vector3.ZERO, 0.0)
	welt.add_child(s.root)
	s.m.free()


# ---- neu ------------------------------------------------------------------------------------------------------------------
func _dazu(b: Netz, t := Transform3D(), lack := GELB) -> void:
	var mi := MeshInstance3D.new()
	mi.mesh = b.netz(lack)
	mi.transform = t
	welt.add_child(mi)


func teil(art: String, st: int) -> Netz:
	match art:
		"kran":
			return Kran.bauen(st)
		"bagger":
			return Bagger.bauen(st)
		"container":
			return Cont.lager(Color(0.15, 0.35, 0.55), st)
		"buero":
			return Cont.buero(Color(0.15, 0.35, 0.65), st, true, true)
		"geruest":
			return Geruest.bauen(st)
		"rohbau":
			var b := Material_.bauen("mauer", st, {"l": 4.9, "h": 3.9, "dick": 0.25, "loch": [-1.5, 1.0, 0.1, 2.3]})
			var beide := Netz.new(st)
			beide.dazu(b, Transform3D(Basis(), Vector3(0, 0, -0.68)))
			beide.dazu(Geruest.bauen(st))
			return beide
	return Material_.bauen(art, st)


## die zwölf Verstecke der Szene: [neu, heute, Ort, Drehung] (Beispiel, im Spiel würfelt scenes.gd hide_props die Orte)
const PLAETZE := [["container", "container", Vector3(13.5, 0, -12.5), 0.25], ["backsteine", "pallets", Vector3(-9.5, 0, -16.5), 0.3], ["zement", "pallets", Vector3(-1.2, 0, -13.0), -0.4],
	["mischer", "pallets", Vector3(-4.6, 0, -17.6), 0.2], ["eisen", "pallets", Vector3(8.6, 0, -23.5), -0.2], ["schalbretter", "pallets", Vector3(-11.5, 0, -22.5), 0.5], ["kies", "crates", Vector3(1.6, 0, -20.0), 0.1],
	["kisten", "crates", Vector3(17.6, 0, -19.0), -0.5], ["faesser", "barrels", Vector3(-17.8, 0, -16.5), 0.0], ["mauer", "wall", Vector3(-16.5, 0, -25.5), 0.15]]


func _neu(art: String) -> void:
	if art != "baustelle":
		_dazu(teil(art, stufe))
		return
	var bo := MeshInstance3D.new()                           # der Platz wie heute, und Masten
	bo.mesh = BoxMesh.new()
	bo.mesh.size = Vector3(44, 0.03, 26)
	bo.position = Vector3(0, 0.015, -17)
	bo.material_override = StandardMaterial3D.new()
	bo.material_override.albedo_color = Color(0.45, 0.38, 0.3)
	bo.material_override.roughness = 0.85
	welt.add_child(bo)
	var s := _szene()
	for x: float in [-18.0, 0.0, 18.0]:
		s.lamp_post(Vector3(x, 0, -6))
	welt.add_child(s.root)
	s.m.free()
	_dazu(teil("kran", stufe), Transform3D(Basis(), Vector3(16, 0, -26)))
	_dazu(teil("bagger", stufe), Transform3D(Basis(Vector3.UP, 0.7), Vector3(6, 0, -16)))
	_dazu(teil("buero", stufe), Transform3D(Basis(), Vector3(-14, 0, -10)))
	_dazu(teil("kiste", stufe), Transform3D(Basis(Vector3.UP, 0.2), Vector3(-6, 0, -8)))
	_dazu(Material_.bauen("rohre", stufe, {"stapel": true}), Transform3D(Basis(), Vector3(-2.5, 0, -23.1)))
	_dazu(teil("rohbau", stufe), Transform3D(Basis(), Vector3(-2.5, 0, -25.05)))
	for e in [[44.0, Vector3(0, 0, -4), 0.0], [26.0, Vector3(-22, 0, -17), PI / 2.0], [26.0, Vector3(22, 0, -17), PI / 2.0]]:
		_dazu(Material_.bauen("bauzaun", stufe, {"l": e[0]}), Transform3D(Basis(Vector3.UP, e[2]), e[1]))
	for e in PLAETZE:
		_dazu(Cont.lager(Color(0.65, 0.2, 0.12), stufe) if e[0] == "container" else teil(e[0], stufe), Transform3D(Basis(Vector3.UP, e[3]), e[2]))


func _zahlen() -> void:
	var summe := [0, 0, 0]
	for art: String in ["kran", "bagger", "container", "buero", "geruest", "rohbau"] + Material_.ARTEN:
		var z := "%-13s" % art
		for st in [0, 1, 2]:
			var t0 := Time.get_ticks_usec()
			var b := teil(art, st)
			var d := b.daten()
			var ms := (Time.get_ticks_usec() - t0) / 1000.0
			summe[st] += b.zahl()
			z += " | %d: %6d Dreiecke %6.1f ms" % [st, b.zahl(), ms]
			if st == 2:
				var g := Netz.aus_daten(d).get_aabb()
				z += " | x %.2f … %.2f, y %.2f … %.2f, z %.2f … %.2f, %d Flächen" % [g.position.x, g.end.x, g.position.y, g.end.y, g.position.z, g.end.z, d.filter(func(e) -> bool: return e != null).size()]
		print("TEIL ", z)
	print("SUMME ", summe)
