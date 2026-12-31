extends Node
## A second MoveEye device in the same world (3D-3.27): its own pole with a pan/tilt head camera and a fixed camera,
## its own lamps, at another place (opposite, left or right). It answers on its own port (the port of the simulator + 20,
## normally 8785) exactly like the simulator itself, so a second MoveEye (or a second copy on the PC) connects to it
## like to a simulator. A person crossing the place is then seen by both, one after the other.

var main
var Net = preload("res://scripts/net.gd")
var net
var port := 8785
var on := false
var place := "opposite"
var rig: Node3D
var head: Node3D
var dreibein: Node3D = null           # dreibein.gd (Nr. sim-72)
var _drop := 0.0
var head_pitch: Node3D
var white: SpotLight3D
var ir: SpotLight3D
var vps: Array = []
var cams: Array = []
var jpgs: Array = [PackedByteArray(), PackedByteArray()]
var frame_no := [0, 0]
var last_cap := [0.0, 0.0]
var snap_want := [0.0, 0.0]
var busy := false
var mw := {"servo": {"pan_deg": 0.0, "tilt_deg": 0.0}, "lights": {}}
var case := {}                         # sim-echte-kamera: das echte Gehäuse (gehaeuse.gd build_copy) oder leer (roter Kasten)
var led_mat: StandardMaterial3D
var mw_t := 0.0

const PLACES := {"opposite": Vector3(0, 0, -30), "left": Vector3(-20, 0, -12), "right": Vector3(20, 0, -12)}
# the interface net.gd needs (the same names as in main.gd)
var CAM_FPS := [10.0, 6.0]
var TH_W := 80
var TH_H := 62
var VERSION := ""
var game:
	get:
		return main.game
var view_no:
	get:
		return main.view_no
var view_want_t:
	get:
		return main.view_want_t
	set(v):
		main.view_want_t = v
var view_jpg:
	get:
		return main.view_jpg
var view_fps:
	get:
		return main.view_fps
	set(v):
		main.view_fps = v


func now() -> float:
	return main.now()


func set_on(v: bool) -> void:
	if v == on:
		return
	on = v
	if on:
		VERSION = main.VERSION
		TH_W = main.TH_W
		TH_H = main.TH_H
		_build()
		net = Net.new()
		net.main = self
		add_child(net)
		port = int(main.stream_port) + 20
		net.start(port)
	else:
		if net != null:
			net.stop()
			net.queue_free()
			net = null
		for n in [rig] + vps:
			if n != null:
				n.queue_free()
		rig = null
		case = {}
		led_mat = null
		vps.clear()
		cams.clear()
		thermal = PackedFloat32Array()


func status() -> String:
	if not on:
		return ""
	var c := "verbunden" if main.now() - mw_t < 3.0 else "wartet auf MoveEye"
	return "Gerät 2: Port %d, %s" % [port, c] + ("" if net == null or net.listening else " (Port belegt!)")


const NAMED := ["door", "bike", "car"]                 # 3D-3.84 (makeover 16): guards a thing of the scene


func set_place(p: String) -> void:
	place = p if (PLACES.has(p) or p in NAMED) else "opposite"
	if rig != null:
		_put()


func _named_target() -> Vector3:
	var o: Dictionary = main.obj
	match place:
		"door":
			return o.get("door", Vector3(0, 0, -10))
		"bike":
			return o.get("bike", Vector3(4, 0, -9))
		_:
			var rz: float = float(main.scenes.data.get("road_z", -30.0)) - 1.2
			return Vector3(6, 0, rz + 3.0)


func _put() -> void:
	var p: Vector3
	var to: Vector3
	if place in NAMED:                                      # 6 m away from the thing, looking at it (from the side of MoveEye 1)
		var tg := _named_target()
		var side := Vector3(tg.x, 0, tg.z).normalized()
		if side.length() < 0.1:
			side = Vector3(0, 0, -1)
		p = tg + side.rotated(Vector3.UP, 0.9) * 6.0
		to = tg - p
	else:
		p = PLACES[place]
		to = -p
	p.y = main.ground_y(p.x, p.z)
	rig.position = p
	if dreibein != null:
		dreibein.setze.call_deferred(main.HEAD_H - _drop)   # its feet on the ground there
	rig.rotation.y = atan2(-to.x, -to.z)                  # it looks towards the first device / the guarded thing


func _build() -> void:
	rig = Node3D.new()
	main.add_child(rig)
	head = Node3D.new()
	head.position = Vector3(0, main.HEAD_H, 0)
	rig.add_child(head)
	head_pitch = Node3D.new()
	head.add_child(head_pitch)
	white = SpotLight3D.new()
	white.spot_range = 40.0
	white.spot_angle = 32.0
	white.light_energy = 0.0
	white.light_color = Color(1.0, 0.97, 0.92)
	head_pitch.add_child(white)
	ir = SpotLight3D.new()
	ir.spot_range = 28.0
	ir.spot_angle = 48.0
	ir.light_energy = 0.0
	head_pitch.add_child(ir)
	# sim-echte-kamera (Idee 4): Gerät 2 sieht aus wie das echte Gerät (ab Sim 3.108.0 Gehäuse v7 Beta-2, grobe Teile wie in Lite) - der rote
	# Kasten bleibt nur, wenn die Modelle fehlen oder «Echtes Gehäuse» aus ist
	var gh = main.get("gehaeuse")
	if gh == null or gh.on:
		case = preload("res://scripts/gehaeuse.gd").build_copy(rig, head, head_pitch)
	var real := bool(case.get("ok", false))
	var drop := float(case.get("drop", 0.0)) if real else 0.0
	if real:
		(case["base"] as Node3D).position = head.position      # the lower part does not pan
		var lp = case.get("lamp")                               # gaeste-licht: the lights sit in the lamps and tilt with them
		var g7: Dictionary = case.get("g", {})
		if g7.has("lampe_weiss"):                                # sim-v7-geraet: v7 - the lamp holder is on the head (tilts by itself)
			var G = preload("res://scripts/gehaeuse.gd")
			G.light_to(white, head_pitch, G.v3(g7["lampe_weiss"], Vector3.ZERO) + Vector3(0, 0, -0.01))
			G.light_to(ir, head_pitch, G.v3(g7["lampe_ir"], Vector3.ZERO) + Vector3(0, 0, -0.01))
		elif lp != null:
			var G = preload("res://scripts/gehaeuse.gd")
			if (lp as Node3D).has_meta("lens_w"):
				G.light_to(white, lp, (lp as Node3D).get_meta("lens_w") + Vector3(0, 0, -0.01))
			if (lp as Node3D).has_meta("lens_ir"):
				G.light_to(ir, lp, (lp as Node3D).get_meta("lens_ir") + Vector3(0, 0, -0.01))
		led_mat = StandardMaterial3D.new()                      # its status LED (MoveEye 2 sends «led» like the first)
		led_mat.albedo_color = Color(0.85, 0.86, 0.88)
		led_mat.emission_enabled = true
		led_mat.emission = Color.BLACK
		var led := MeshInstance3D.new()
		var sm := SphereMesh.new()
		sm.radius = 0.006
		sm.height = 0.007
		sm.radial_segments = 10
		sm.rings = 4
		led.mesh = sm
		led.position = preload("res://scripts/gehaeuse.gd").v3((case.get("g", {}) as Dictionary).get("status_led"), preload("res://scripts/gehaeuse.gd").LED_POS) + Vector3(0, 0.002, 0)
		led.material_override = led_mat
		led.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		head_pitch.add_child(led)
	else:
		var hm := MeshInstance3D.new()
		hm.mesh = main.box(0.25, 0.18, 0.2)
		hm.material_override = main.mat(Color(0.75, 0.2, 0.15))   # a red head: the second device is easy to find
		head_pitch.add_child(hm)
	dreibein = preload("res://scripts/dreibein.gd").bauen(main, rig, 512)       # Nr. sim-72: from the ground up to the feet of the case
	_drop = drop
	dreibein.setze(main.HEAD_H - drop)
	for i in range(2):
		var vp := SubViewport.new()
		vp.size = Vector2i(main.CAM_W[i], main.CAM_H[i])
		vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
		vp.msaa_3d = Viewport.MSAA_2X
		vp.world_3d = main.get_viewport().world_3d
		add_child(vp)
		var cam := Camera3D.new()
		cam.keep_aspect = Camera3D.KEEP_WIDTH
		cam.fov = main.CAM_FOV[i]
		cam.near = 0.1
		cam.far = 2000.0
		cam.cull_mask = 1 | (256 if i == 0 else main.CASE_LAYERS)   # sim-gehaeuse-ebene: its head camera without its own case (512)
		vp.add_child(cam)
		vps.append(vp)
		cams.append(cam)
	# 3D-3.98: its own thermal camera (before: a flat picture at air temperature - persons were invisible for it)
	var tvp := SubViewport.new()
	tvp.size = Vector2i(main.TH_W * 2, main.TH_H * 2)
	tvp.render_target_update_mode = SubViewport.UPDATE_DISABLED
	tvp.msaa_3d = Viewport.MSAA_DISABLED
	tvp.world_3d = main.get_viewport().world_3d
	add_child(tvp)
	var tcam := Camera3D.new()
	tcam.keep_aspect = Camera3D.KEEP_WIDTH
	tcam.fov = main.TH_FOV
	tcam.near = 0.1
	tcam.far = 2000.0
	tcam.cull_mask = 2
	tcam.environment = main.th_env
	tvp.add_child(tcam)
	vps.append(tvp)
	cams.append(tcam)
	_put()


func _process(dt: float) -> void:
	if not on or rig == null:
		return
	var s: Dictionary = mw.get("servo", {})
	var step := deg_to_rad(main.SERVO_DEG_S) * dt
	head.rotation.y = move_toward(head.rotation.y, -deg_to_rad(float(s.get("pan_deg", 0.0))), step)
	head_pitch.rotation.x = move_toward(head_pitch.rotation.x, deg_to_rad(float(s.get("tilt_deg", 0.0)) - 6.0), step)
	if case.get("lamp") != null:
		preload("res://scripts/gehaeuse.gd").lamp_follow(case["lamp"], head_pitch)   # gaeste-licht: the lamps tilt too
	var GH = preload("res://scripts/gehaeuse.gd")
	var g7: Dictionary = case.get("g", {})
	var real := bool(case.get("ok", false))
	cams[0].global_transform = head_pitch.global_transform.translated_local(GH.cam_off_g(g7, 0, real))   # sim-v7-geraet
	cams[1].global_transform = rig.global_transform * Transform3D(Basis.from_euler(Vector3(deg_to_rad(-10.0), 0, 0)), Vector3(0, 2.4, 0.5))
	cams[2].global_transform = head_pitch.global_transform.translated_local(GH.cam_off_g(g7, 2, real))
	var L: Dictionary = mw.get("lights", {})
	white.light_energy = 9.0 * clampf(float(L.get("white_level", 1.0)), 0.05, 1.0) if L.get("white", false) else 0.0   # gaeste-licht: dimmed / fading
	if bool(case.get("ok", false)):                      # sim-echte-kamera: the lamps of its case glow, its status LED shows «led»
		preload("res://scripts/gehaeuse.gd").set_glow(case["lists"], bool(L.get("white", false)), bool(L.get("ir", false)), false, main.is_dark())
		if led_mat != null:
			var ld = mw.get("led", null)
			var lc := Color.BLACK
			if typeof(ld) == TYPE_DICTIONARY and bool(ld.get("on", true)) and main.now() - mw_t < 3.0:
				lc = Color.html(str(ld.get("rgb", "#000000")))
				led_mat.emission_energy_multiplier = 1.5 * clampf(float(ld.get("br", 0.0)), 0.0, 1.0)
			led_mat.emission = lc
	if busy:
		return
	var d: Dictionary = net.stream_demand() if net != null else {}
	for i in range(2):
		var f := float(d.get(i, 0.0))
		if main.now() - float(snap_want[i]) < 3.0:
			f = max(f, 2.0)
		if f > 0.0 and (main.now() - float(last_cap[i])) * f >= 1.0:
			_capture(i)
			return
	if main.now() - _th_asked < 3.0 and main.now() - _th_cap >= 0.25:     # MoveEye 2 reads the thermal picture: 4 per second
		_capture_thermal()


func _capture(i: int) -> void:
	busy = true
	last_cap[i] = main.now()
	var dark: bool = main.is_dark()
	var L: Dictionary = mw.get("lights", {})
	ir.light_energy = 6.0 if i == 0 and L.get("ir", false) else 0.0
	cams[i].environment = main.night_envs[0 if (i == 0 and L.get("ir", false)) else 1] if dark and main.night_envs[0] != null else null
	vps[i].render_target_update_mode = SubViewport.UPDATE_ONCE
	await RenderingServer.frame_post_draw
	if vps.size() > i:
		var img: Image = vps[i].get_texture().get_image()
		if img != null and not img.is_empty():
			jpgs[i] = img.save_jpg_to_buffer(0.8)
			frame_no[i] += 1
	ir.light_energy = 0.0
	busy = false


var thermal := PackedFloat32Array()
var _th_asked := 0.0
var _th_cap := 0.0


func _capture_thermal() -> void:
	busy = true
	_th_cap = main.now()
	vps[2].render_target_update_mode = SubViewport.UPDATE_ONCE
	await RenderingServer.frame_post_draw
	if vps.size() > 2:
		var img: Image = vps[2].get_texture().get_image()
		if img != null and not img.is_empty():
			thermal = main.decode_thermal_img(img, false)
	busy = false


# ---- what net.gd asks --------------------------------------------------------------------------------------------
func beacon_name() -> String:
	return preload("res://scripts/versionen.gd").label(main.VERSION) + " · Gerät 2"


func cpu_now() -> Dictionary:
	return main.cpu_now()


func host_name() -> String:
	return main.host_name()


func info() -> Dictionary:
	var d: Dictionary = main.info()
	d["name"] = beacon_name()
	d["sensors"] = []
	d["device"] = 2
	return d


func latest_jpg(i: int) -> PackedByteArray:
	return jpgs[clampi(i, 0, 1)]


func want_snapshot(i: int) -> void:
	snap_want[clampi(i, 0, 1)] = main.now()


func on_state(d: Dictionary, _host: String) -> void:
	mw = d
	mw_t = main.now()


func world_reply() -> Dictionary:
	var r: Dictionary = main.world_reply()
	r["last_event"] = 0
	r["mover"] = false
	r.erase("mw_cmd")          # 3D-3.98: requests from the buttons here (reference scan …) are for the first MoveEye only
	r.erase("sound_ev")        # claps / sneezes: at the first device (the second hears the level only)
	r["ps5"] = {"an": false}   # PS5-Brücke: nur für das erste Gerät (Port und Schlüssel nie an Gerät 2)
	return r


func events_since(_n: int) -> Array:
	return []


func thermal_values() -> PackedFloat32Array:
	_th_asked = main.now()
	if thermal.size() == TH_W * TH_H:
		return thermal
	var a := PackedFloat32Array()
	a.resize(TH_W * TH_H)
	a.fill(float(main.ambient))
	return a


func control(d: Dictionary) -> Dictionary:
	return main.control(d)


func control_info() -> Dictionary:
	return main.control_info()
