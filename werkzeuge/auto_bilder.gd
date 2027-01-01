extends SceneTree
## Bilder der Fahrzeuge (Nr. haeuser-3, Punkt 4) im kleinen Studio (Himmel, Sonne, Wiese), ohne den Simulator zu starten:
##   cd simulator3d && xvfb-run -a -s "-screen 0 1280x720x24" <godot> --path . --rendering-driver opengl3 -s "$PWD/../werkzeuge/auto_bilder.gd" -- --aus <ordner/> [--nur auto,traktor,toeff] [--sicht vorn,hinten,innen,abend,tuer,leicht] [--ohne-alt]
## _alt baut das echte heutige Fahrzeug mit actor.gd (_build_car und so weiter), _neu die neuen Skripte auto_*.gd; gleicher Blick, gleiche Farbe.
## Hellstes von vier Bildern (Software-Grafik). Nennt die Dreiecke je Stufe, die Bauzeit und die Masse. Nichts davon ist in den Welten.

const Actor = preload("res://scripts/actor.gd")
const Netz = preload("res://scripts/auto_netz.gd")
const Pkw = preload("res://scripts/auto_pkw.gd")
const Gross = preload("res://scripts/auto_gross.gd")
const Traktor = preload("res://scripts/auto_traktor.gd")
const Toeff = preload("res://scripts/auto_toeff.gd")
const Mofa = preload("res://scripts/auto_mofa.gd")
const Fahrzeuge = preload("res://scripts/fahrzeuge.gd")

## Sicht: [Auge, Ziel, Winkel, abend, Stufe]
const SICHT := {
	"auto": {"vorn": [Vector3(3.5, 1.55, -4.6), Vector3(0.05, 0.62, -0.25), 38.0], "hinten": [Vector3(-3.5, 1.75, 4.6), Vector3(0, 0.62, 0.2), 38.0],
		"seite": [Vector3(6.6, 1.2, 0.0), Vector3(0, 0.66, 0.0), 38.0], "innen": [Vector3(0.05, 1.2, 0.95), Vector3(-0.1, 0.78, -0.5), 72.0], "griff": [Vector3(1.9, 1.0, -0.2), Vector3(0.85, 0.85, 0.15), 40.0], "tuer": [Vector3(-3.2, 1.7, -2.2), Vector3(-0.3, 0.75, 0.0), 42.0],
		"oben": [Vector3(2.6, 4.2, -4.0), Vector3(0, 0.6, 0), 40.0]},
	"traktor": {"vorn": [Vector3(4.0, 2.1, -5.2), Vector3(0, 1.15, -0.3), 40.0], "hinten": [Vector3(-4.0, 2.3, 5.0), Vector3(0, 1.15, 0.1), 40.0],
		"seite": [Vector3(7.0, 1.6, -0.3), Vector3(0, 1.25, -0.3), 38.0], "innen": [Vector3(0.25, 2.2, 1.12), Vector3(-0.05, 1.5, -0.6), 78.0]},
	"toeff": {"vorn": [Vector3(2.1, 1.45, -2.4), Vector3(0, 0.82, 0.0), 42.0], "hinten": [Vector3(-2.1, 1.45, 2.4), Vector3(0, 0.82, 0.0), 42.0],
		"seite": [Vector3(3.2, 0.95, 0.0), Vector3(0, 0.68, 0.0), 42.0], "innen": [Vector3(0.0, 1.58, 0.12), Vector3(0, 0.95, -0.62), 62.0]},
	"lieferwagen": {"vorn": [Vector3(4.0, 1.9, -5.0), Vector3(0.05, 0.95, -0.1), 40.0], "hinten": [Vector3(-4.0, 2.0, 5.2), Vector3(0, 0.95, 0.2), 40.0],
		"seite": [Vector3(7.2, 1.4, 0.0), Vector3(0, 1.0, 0.0), 40.0], "innen": [Vector3(0.0, 1.62, -0.06), Vector3(-0.1, 1.1, -1.3), 80.0], "tuer": [Vector3(-3.6, 1.9, -3.0), Vector3(-0.3, 1.0, -0.5), 42.0]},
	"wohnmobil": {"vorn": [Vector3(5.4, 2.3, -7.0), Vector3(0.1, 1.45, -0.3), 42.0], "hinten": [Vector3(-5.4, 2.4, 7.0), Vector3(0, 1.45, 0.2), 42.0],
		"seite": [Vector3(10.0, 1.8, 0.0), Vector3(0, 1.5, 0.0), 42.0], "innen": [Vector3(0.0, 1.78, -1.70), Vector3(-0.1, 1.2, -3.2), 80.0], "tuer": [Vector3(6.0, 2.0, 2.4), Vector3(0.6, 1.4, 0.2), 42.0]},
}
const GLEICH := {"kombi": "auto", "gelaende": "auto", "mofa": "toeff", "van_park": "lieferwagen", "wm_park": "wohnmobil", "wm_integriert": "wohnmobil"}     # Blick wie …
const VARIANTE := {"auto": "", "kombi": "", "traktor": "tractor", "toeff": "moto", "mofa": "moto", "lieferwagen": "van", "wohnmobil": "camper"}
const FARBE := {"auto": Color(0.1, 0.25, 0.55), "kombi": Color(0.25, 0.35, 0.25), "gelaende": Color(0.63, 0.09, 0.09), "traktor": Color(0.15, 0.5, 0.2), "toeff": Color(0.8, 0.1, 0.1), "mofa": Color(0.9, 0.55, 0.1),
		"lieferwagen": Color(0.92, 0.92, 0.9), "van_park": Color(0.17, 0.37, 0.66), "wohnmobil": Color(0.93, 0.93, 0.9), "wm_park": Color(0.94, 0.94, 0.93), "wm_integriert": Color(0.88, 0.86, 0.81)}


class Ersatz extends Node:                      # was actor.gd von main braucht, mehr nicht
	var ambient := 15.0
	var simreal = null
	var fahrzeuge = null
	var _m := {}

	func mat(c: Color) -> StandardMaterial3D:
		if not _m.has(c):
			_m[c] = StandardMaterial3D.new()
			_m[c].albedo_color = c
			_m[c].roughness = 0.9
		return _m[c]

	func tmat_fixed(_t: float) -> Material:
		return mat(Color.BLACK)


var vp: SubViewport
var cam: Camera3D
var sonne: DirectionalLight3D
var env: Environment
var welt: Node3D


func _arg(k: String, d := "") -> String:
	var a := OS.get_cmdline_user_args()
	var i := a.find(k)
	return a[i + 1] if i >= 0 and i + 1 < a.size() else d


func _initialize() -> void:
	_lauf.call_deferred()


func _lauf() -> void:
	vp = SubViewport.new()
	vp.size = Vector2i(1280, 800)
	vp.msaa_3d = Viewport.MSAA_4X
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(vp)
	welt = Node3D.new()
	vp.add_child(welt)
	cam = Camera3D.new()
	cam.near = 0.03
	cam.far = 400.0
	vp.add_child(cam)
	cam.current = true
	sonne = DirectionalLight3D.new()
	sonne.shadow_enabled = not "--ohne-schatten" in OS.get_cmdline_user_args()
	sonne.directional_shadow_max_distance = 25.0
	sonne.shadow_blur = 1.2
	sonne.shadow_normal_bias = 1.4
	sonne.shadow_bias = 0.08
	vp.add_child(sonne)
	env = Environment.new()
	env.background_mode = Environment.BG_SKY
	env.sky = Sky.new()
	env.sky.sky_material = ProceduralSkyMaterial.new()
	env.sky.process_mode = Sky.PROCESS_MODE_REALTIME
	env.sky.radiance_size = Sky.RADIANCE_SIZE_256
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR      # fest: das Himmelslicht kommt in der Software-Grafik nicht jedes Mal an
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
	var welche := _arg("--nur", "auto,kombi,lieferwagen,wohnmobil,traktor,toeff,mofa").split(",")
	var sichten := _arg("--sicht", "vorn,hinten,innen,abend").split(",")
	for name: String in welche:
		_zahlen(name)
		for s: String in sichten:
			var sn: Dictionary = SICHT[GLEICH.get(name, name)]
			var v: Array = sn.get(s, sn["vorn"])
			for neu: bool in ([true] if not VARIANTE.has(name) or "--ohne-alt" in OS.get_cmdline_user_args() else [false, true]):
				for c in welt.get_children():
					c.free()
				_zeit(s == "abend")
				if s == "hinten":                               # Sonne von hinten links, damit auch diese Seite Licht hat
					sonne.rotation_degrees.y = -28.0
				if neu:
					_neu(name, s)
				else:
					_alt(name, s == "abend")
				cam.fov = v[2]
				cam.look_at_from_position(v[0], v[1], Vector3.UP)
				(await _bild()).save_png("%s%s_%s_%s.png" % [aus, name, s, "neu" if neu else "alt"])
	quit()


func _bild() -> Image:
	var best: Image = null
	var hell := -1.0
	for i in range(6):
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


func _zeit(abend: bool) -> void:
	var sm: ProceduralSkyMaterial = env.sky.sky_material
	sm.sky_top_color = Color("1b2744") if abend else Color("4a86c8")
	sm.sky_horizon_color = Color("8a6a6e") if abend else Color("c4d8e6")
	sm.ground_horizon_color = sm.sky_horizon_color
	sm.ground_bottom_color = Color("2a2a30") if abend else Color("8a9a80")
	env.ambient_light_color = Color(0.62, 0.66, 0.80) if abend else Color(0.80, 0.92, 1.0)
	env.ambient_light_energy = 0.42 if abend else 0.40
	sonne.rotation_degrees = Vector3(-7, 60, 0) if abend else Vector3(-42, 142, 0)
	sonne.light_color = Color("ff9a68") if abend else Color("fff6ea")
	sonne.light_energy = 0.15 if abend else 0.80


func _alt(name: String, abend: bool) -> Node3D:
	var a = Actor.new()
	a.main = Ersatz.new()
	a.main.fahrzeuge = Fahrzeuge.new()
	a.main.fahrzeuge.main = a.main
	a.kind = "car"
	a.variant = VARIANTE[name]
	a.body_root = Node3D.new()
	for z in range(400):                                       # dieselbe Farbe wie das neue
		seed(z)
		for c in a.body_root.get_children():
			c.free()
		a.lights.clear()
		a._build_car()
		if a.body_root.get_children().any(func(c: Node) -> bool: return c is MeshInstance3D and c.mesh is BoxMesh and c.material_override.albedo_color.is_equal_approx(FARBE[name])):
			break
	for c in a.body_root.get_children():
		if c is MeshInstance3D and c.layers == 2:
			c.visible = false
	var br: Node3D = a.body_root
	for l in a.lights:
		if l is SpotLight3D:
			l.light_energy = 3.5 if abend else 0.0
			l.visible = abend
			l.spot_range = 55.0
			l.spot_angle = 30.0
			l.rotation = Vector3(-0.04, 0, 0)
		else:
			l.emission_energy_multiplier = 4.0 if abend else 0.0
	welt.add_child(br)
	a.main.fahrzeuge.free()
	a.main.free()
	a.free()
	return br


func _leucht(col: Color, em: Color, e: float) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = col
	m.roughness = 0.1
	m.emission_enabled = true
	m.emission = em
	m.emission_energy_multiplier = e
	return m


func _knoten(m: Mesh, mat: Material = null, t := Transform3D()) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.mesh = m
	mi.material_override = mat
	mi.transform = t
	welt.add_child(mi)
	return mi


func _neu(name: String, sicht: String) -> void:
	var stufe := 0 if sicht == "leicht" else (1 if sicht == "mittel" else 2)
	var abend := sicht == "abend"
	var teile := {}
	var raeder := []
	if sicht in ["leicht", "mittel", "parkiert"] or not VARIANTE.has(name):
		_knoten(_parkiert(name, stufe).netz(FARBE[name]))
		return
	var einzeln := sicht == "tuer"
	var fahrer := sicht != "innen"
	match name:
		"auto", "kombi":
			teile = Pkw.auto(stufe, Netz.LACK, einzeln, name == "kombi").teile
			for t: Transform3D in Pkw.raeder():
				raeder.append([Pkw.rad(stufe), t])
		"lieferwagen":
			teile = Gross.lieferwagen(stufe, Netz.LACK, einzeln).teile
			for t: Transform3D in Gross.van_raeder():
				raeder.append([Gross.van_rad(stufe), t])
		"wohnmobil":
			teile = Gross.wohnmobil(stufe, Netz.LACK, einzeln)
			for t: Transform3D in Gross.wm_raeder(6.75, 0.91, 1.27):
				raeder.append([Gross.wm_rad(stufe), t])
		"traktor":
			teile = Traktor.bauen(stufe)
			raeder = Traktor.raeder(stufe)
		"toeff":
			teile = Toeff.bauen(stufe, Netz.LACK, fahrer)
			raeder = Toeff.raeder(stufe)
		"mofa":
			teile = Mofa.bauen(stufe, Netz.LACK, fahrer)
			raeder = Mofa.raeder(stufe)
	for k: String in teile:
		var mat: Material = null
		if k == "licht":
			mat = _leucht(Color(1, 1, 0.9), Color(1, 0.97, 0.85), 4.0 if abend else 0.3)
		elif k == "schluss":
			mat = _leucht(Color(0.75, 0.04, 0.03), Color(1.0, 0.05, 0.02), 2.2 if abend else 0.0)
		elif k.begins_with("blink"):
			mat = _leucht(Color(0.85, 0.45, 0.05), Color(1.0, 0.55, 0.05), 0.0)
		var mi := _knoten(teile[k].netz(FARBE[name]), mat)
		if k.begins_with("tuer"):                               # offen wie fahrzeuge.gd _doors
			var s := 1.0 if k == "tuer_r" else -1.0
			var an := Vector3(0.9 * s, 0, -0.62)
			if name == "lieferwagen":
				an = Vector3(0.99 * s, 0, -1.0)
			elif name == "wohnmobil":                             # die Mitte liegt hier bei 0, in fahrzeuge.gd bei -0.25
				an = Vector3(1.17, 0, 0.60) if s > 0.0 else Vector3(-1.09, 0, -3.2)
			mi.transform = Transform3D(Basis(Vector3.UP, s * 1.15), an) * Transform3D(Basis(), -an)
	for r: Array in raeder:
		_knoten(r[0].netz(), null, r[1])
	if abend:
		for x: float in ([0.0] if name in ["toeff", "mofa"] else [-0.35, 0.35] if name == "traktor" else [-0.6, 0.6]):
			var l := SpotLight3D.new()
			l.position = {"traktor": Vector3(x, 1.25, -1.8), "toeff": Vector3(0, 0.9, -1.02), "mofa": Vector3(0, 0.9, -1.02), "wohnmobil": Vector3(x, 0.78, -3.45)}.get(name, Vector3(x, 0.7, -2.2))
			l.rotation = Vector3(-0.04, 0, 0)
			l.spot_range = 55.0
			l.spot_angle = 30.0
			l.light_energy = 3.5
			l.light_color = Color(1.0, 0.95, 0.85)
			welt.add_child(l)


func _parkiert(name: String, stufe: int) -> Netz:
	match name:
		"auto", "kombi":
			return Pkw.parkiert(stufe, Netz.LACK, name == "kombi")
		"gelaende":
			return Pkw.gelaende(stufe)
		"van_park":
			return Gross.van_parkiert(stufe)
		"lieferwagen":
			return Gross.van_parkiert(stufe, Netz.LACK, Vector3.ONE)
		"wohnmobil":
			return Gross.wm_parkiert(stufe, Netz.LACK, 6.75, {"achse_v": 0.91, "achse_h": 1.27, "hoch": 3.0, "bib": false})
		"wm_park":
			return Gross.wm_parkiert(stufe)
		"wm_integriert":
			return Gross.wm_parkiert(stufe, Netz.LACK, 7.2, {"integriert": true})
		"traktor":
			return Traktor.parkiert(stufe)
		"mofa":
			return Mofa.parkiert(stufe)
	return Toeff.parkiert(stufe)


func _zahlen(name: String) -> void:
	for stufe in [2, 1, 0]:
		var t0 := Time.get_ticks_msec()
		var a := _parkiert(name, stufe)
		var t1 := Time.get_ticks_msec()
		var box := a.netz().get_aabb()
		print("FAHRZEUG %s Stufe %d: %d Dreiecke, %d + %d ms, Masse %.2f × %.2f × %.2f, unten %.3f, z %.2f … %.2f" % [name, stufe, a.zahl(), t1 - t0, Time.get_ticks_msec() - t1, box.size.x, box.size.y, box.size.z, box.position.y, box.position.z, box.end.z])
