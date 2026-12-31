extends SceneTree
## Bilder der Häuser (Nr. haeuser-1) in einem kleinen Studio (Himmel, Sonne, Wiese), ohne den Simulator zu starten:
##   cd simulator3d && xvfb-run -a -s "-screen 0 1280x720x24" <godot> --path . --rendering-driver opengl3 -s "$PWD/../werkzeuge/haeuser_bilder.gd" -- --aus <ordner/> [--nur name,name]
## --modul <skript> zeigt die ANSICHTEN eines anderen Skripts in scripts/ (Zeile: Art, q, Auge, Ziel, Winkel, tag|abend, Stufe, Lampen).
## Schreibt je Ansicht ein PNG und nennt Dreiecke je Stufe.

const Aussen = preload("res://scripts/haeuser_aussen.gd")
const Netz = preload("res://scripts/haeuser_netz.gd")
var vp: SubViewport
var cam: Camera3D
var sonne: DirectionalLight3D
var env: Environment
var welt: Node3D
var boden: MeshInstance3D
var modul: GDScript = Aussen
var liste: Dictionary = ANSICHTEN

# Name: [Haus, q, Auge, Ziel, Bildwinkel, Zeit, Stufe]
const ANSICHTEN := {
	"chalet_vorn": ["chalet", {"saat": 0.0}, Vector3(8.5, 2.6, 15.5), Vector3(0.0, 3.6, 1.0), 42.0, "tag", 2],
	"chalet_nah": ["chalet", {"saat": 0.0}, Vector3(3.6, 1.9, 9.6), Vector3(-0.6, 2.9, 4.4), 55.0, "tag", 2],
	"chalet_winter": ["chalet", {"saat": 0.1, "schnee": 0.22, "col": "8a5a32"}, Vector3(-9.0, 2.6, 15.0), Vector3(0.0, 3.6, 1.0), 42.0, "abend", 2],
	"rezeption_vorn": ["reception", {}, Vector3(7.5, 2.5, 16.5), Vector3(-0.6, 1.9, 3.0), 48.0, "tag", 2],
	"rezeption_innen": ["reception", {"offen": 1.0}, Vector3(5.2, 1.75, 3.3), Vector3(-1.4, 1.15, -2.2), 78.0, "tag", 2],
	"rezeption_abend": ["reception", {"offen": 1.0}, Vector3(6.0, 1.9, 13.0), Vector3(-0.6, 1.8, 3.0), 52.0, "abend", 2],
	"chalet_dach": ["chalet", {"saat": 0.2, "col": "6a3e22"}, Vector3(13.0, 10.5, 11.0), Vector3(0.0, 4.4, 0.0), 42.0, "tag", 2],
	"chalet_fern": ["chalet", {"saat": 0.0}, Vector3(8.5, 2.6, 15.5), Vector3(0.0, 3.6, 1.0), 42.0, "tag", 0],
}


func _initialize() -> void:
	_lauf.call_deferred()


func _lauf() -> void:
	var a := OS.get_cmdline_user_args()
	var aus := a[a.find("--aus") + 1] if "--aus" in a else "/tmp/"
	var nur := a[a.find("--nur") + 1].split(",") if "--nur" in a else PackedStringArray(ANSICHTEN.keys())
	vp = SubViewport.new()
	vp.size = Vector2i(1280, 800)
	vp.msaa_3d = Viewport.MSAA_4X
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(vp)
	welt = Node3D.new()
	vp.add_child(welt)
	cam = Camera3D.new()
	cam.far = 400.0
	vp.add_child(cam)
	cam.current = true
	sonne = DirectionalLight3D.new()
	sonne.shadow_enabled = true
	sonne.directional_shadow_max_distance = 60.0
	sonne.shadow_blur = 1.2
	sonne.shadow_normal_bias = 2.5
	sonne.shadow_bias = 0.12
	vp.add_child(sonne)
	env = Environment.new()
	env.background_mode = Environment.BG_SKY
	env.sky = Sky.new()
	env.sky.sky_material = ProceduralSkyMaterial.new()
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	var we := WorldEnvironment.new()
	we.environment = env
	vp.add_child(we)
	boden = MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(300, 300)
	boden.mesh = pm
	vp.add_child(boden)
	if "--modul" in a:                                         # ein anderes Skript mit baue(art, q, stufe) und const ANSICHTEN
		modul = load("res://scripts/" + a[a.find("--modul") + 1] + ".gd")
		liste = modul.ANSICHTEN
		if not "--nur" in a:
			nur = PackedStringArray(liste.keys())
	for name in nur:
		await _bild(name, liste[name], aus)
	quit()


func _zeit(z: String, schnee: float) -> void:
	var sm: ProceduralSkyMaterial = env.sky.sky_material
	var abend := z == "abend"
	sm.sky_top_color = Color("1b2744") if abend else Color("4a86c8")
	sm.sky_horizon_color = Color("8a6a6e") if abend else Color("c4d8e6")
	sm.ground_horizon_color = sm.sky_horizon_color
	sm.ground_bottom_color = Color("2a2a30") if abend else Color("8a9a80")
	env.ambient_light_energy = 0.38 if abend else 0.62
	sonne.rotation_degrees = Vector3(-7, 60, 0) if abend else Vector3(-40, 38, 0)
	sonne.light_color = Color("ff9a68") if abend else Color("fff0da")
	sonne.light_energy = 0.22 if abend else 0.95
	var mt := StandardMaterial3D.new()
	mt.albedo_color = Color("dfe6f0") if schnee > 0.0 else Color("5f7f3c")
	if schnee <= 0.0:
		mt.albedo_texture = load("res://texturen/boden_rasen.jpg")
		mt.uv1_scale = Vector3(110, 110, 1)
		mt.albedo_color = Color.WHITE
	mt.roughness = 1.0
	boden.material_override = mt
	Netz.stoff().set_shader_parameter("nacht", 1.0 if abend else 0.0)
	Netz.stoff().set_shader_parameter("schnee", 0.0)


func _bild(name: String, v: Array, aus: String) -> void:
	for c in welt.get_children():
		c.queue_free()
	_zeit(v[5], float(v[1].get("schnee", 0.0)))
	var t0 := Time.get_ticks_msec()
	var n = modul.baue(v[0], v[1], v[6])
	var mi := MeshInstance3D.new()
	mi.mesh = n.netz()
	welt.add_child(mi)
	print("HAUS ", name, " Dreiecke ", n.ecken() / 3, " ms ", Time.get_ticks_msec() - t0)
	if v[0] == "reception":
		var lb := Label3D.new()
		lb.text = "REZEPTION"
		lb.font_size = 100
		lb.pixel_size = 0.005
		lb.position = Vector3(0, 4.05, 4.48)
		welt.add_child(lb)
		for o in [Vector3(-3.6, 2.4, 0.9), Vector3(2.2, 2.4, -0.6)]:
			_licht(o, 7.0, 1.3 if v[5] == "abend" else 1.3)
		if v[5] == "abend":
			_licht(Vector3(-0.6, 2.6, 5.6), 6.0, 0.8)
	elif v.size() > 7:                                         # eigene Lampen [[Ort, Reichweite, Stärke], …]
		for l in v[7]:
			_licht(l[0], l[1], l[2])
	elif v[5] == "abend":
		_licht(Vector3(0.9, 2.7, 5.0), 5.0, 1.0)
	cam.fov = v[4]
	cam.look_at_from_position(v[2], v[3], Vector3.UP)
	for i in range(10):
		await process_frame
	await RenderingServer.frame_post_draw
	vp.get_texture().get_image().save_png(aus + name + ".png")


func _licht(o: Vector3, weit: float, e: float) -> void:
	var l := OmniLight3D.new()
	l.position = o
	l.omni_range = weit
	l.light_energy = e
	l.light_color = Color("ffd09a")
	welt.add_child(l)
