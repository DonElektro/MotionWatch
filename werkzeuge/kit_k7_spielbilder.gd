extends SceneTree
## Bilder aus dem laufenden Spiel von Kapitel 7 (Räuberleiter, Ringblick, Bellen, Lia unterwegs), dazu die Anzeige (<name>_ui.png).
## Aufruf wie kit_k7_bilder.gd, --nur stufe,ring,bellen,lia,rast
##   (K7_SKRIPT=kit_k7_spielbilder.gd /home/claude/hbild.sh …)

const G = preload("res://scripts/kit_k7_gelaende.gd")
const O = preload("res://scripts/kit_k7_orte.gd")

var m
var vp: SubViewport
var cam: Camera3D
var aus := "/tmp/k7_"


func _initialize() -> void:
	aus = _arg("--aus", aus)
	root.disable_3d = true
	DisplayServer.window_set_size(Vector2i(1280, 720))
	m = load("res://main.tscn").instantiate()
	root.add_child(m)
	current_scene = m
	_lauf.call_deferred()


func _arg(k: String, d := "") -> String:
	var a := OS.get_cmdline_user_args()
	var i := a.find(k)
	return a[i + 1] if i >= 0 and i + 1 < a.size() else d


func _ort(a) -> Vector2:
	return load("res://scripts/kit_k7_orte.gd").ort(a) if a is String else Vector2(a[0], a[1])


func _cpu() -> float:
	var t := FileAccess.open("/proc/self/stat", FileAccess.READ).get_line()
	var w := t.get_slice(") ", 1).split(" ")
	return (float(w[11]) + float(w[12])) * 10.0


func c(d: Dictionary) -> Dictionary:
	d["action"] = "kit"
	return m.control(d)


func _frames(n: int) -> void:
	for i in range(n):
		await process_frame


func _lauf() -> void:
	await _frames(20)
	for v in m.vps:
		(v as SubViewport).size = Vector2i(64, 64)
		(v as SubViewport).render_target_update_mode = SubViewport.UPDATE_DISABLED
	m.eco_idle = false
	m.auto_perf = false
	if m.get("handy") != null:
		m.handy.on = false
	m._set_quality(_arg("--qual", "medium"))
	var k6 := false
	c({"do": "start", "kapitel": 6 if k6 else 7, "rolle": "tochter", "name": "Nina", "touch": false, "kette": false, "speichern": false})
	for i in range(3000):
		await process_frame
		if m.kit != null and m.kit.running and m.kit.phase in ["spiel", "film"]:
			break
	c({"do": "frei", "on": true})
	for i in range(6):
		if m.kit.phase == "film":
			c({"do": "skip"})
		await _frames(4)
	# sex and hair of the figure come by chance in the game (also for «Tochter»): here one of the possible ones that fits the role
	for i in range(30):
		var f = m.kit.figur.a
		if str(f.sex) == "f" and f.fig != null and str(f.fig.get("hair_key")) in ["lang", "dutt"]:
			break
		m.kit.figur.bauen("tochter", m.kit.figur.pos(), 0.0)
		await _frames(2)
	m.control({"action": "set", "id": "auto", "value": false})
	m.wind = 3.0
	print(Time.get_ticks_msec(), " K7 bereit, qualität ", m.quality, " grafik ", m.grafik_mode, " ", c({"do": "info"}).get("kit", {}).get("phase"))
	vp = SubViewport.new()
	var g := _arg("--groesse", "1280x720")
	vp.size = Vector2i(int(g.get_slice("x", 0)), int(g.get_slice("x", 1)))
	vp.world_3d = root.world_3d
	vp.msaa_3d = Viewport.MSAA_2X
	vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
	root.add_child(vp)
	cam = Camera3D.new()
	cam.far = 9000.0
	vp.add_child(cam)
	cam.current = true
	# ohne «flora_licht» (Farbstimmung): deren Ebene liest das Bild im eigenen SubViewport hier als schwarz; sie ändert nur ~3 % Farbton
	var nur := _arg("--nur")
	var kit = m.kit
	RenderingServer.render_loop_enabled = false
	c({"do": "k3", "was": "lia", "ort": "spalt"})
	await _frames(10)
	var teile := nur.split(",", false)
	if teile.is_empty() or "lia" in teile:
		await _setz("spalt_aus", O.ort("steinbock"))
		await _geh(G.punkt(52.0), 200)
		await _bild("lia_wald")
		await _geh(G.punkt(62.0), 60)
		await _bild("lia_wiese")
	if teile.is_empty() or "stufe" in teile:
		var S = kit.k3.stufe
		await _setz("stufe_unten", O.ort("stufe"))
		await _geh(S.fuss(1.0), 60)
		await _frames(20)
		await _aktion()
		await _bis(func(): return S.ph == 1 and S.t > 0.45)
		await _bild("stufe1_bereit")
		await _bis(func(): return S.ph == 2 and S.t > 0.95)
		await _bild("stufe2_hoch")
		await _bis(func(): return S.ph == 3 and kit.figur.zustand == "klettern" and kit.figur.t > 0.7)
		await _bild("stufe3_kante")
		await _bis(func(): return kit.erledigt.has("raeuberleiter"))
		await _frames(25)
		await _aktion()
		await _bis(func(): return S.ph == 1 and S.t > 0.9)
		await _bild("stufe4_maggie")
		await _bis(func(): return S.ph == 2 and S.t > 0.8)
		await _bild("stufe5_maggie_hoch")
		await _bis(func(): return kit.erledigt.has("maggie_hinauf"))
		await _frames(25)
		await _aktion()
		await _bis(func(): return S.ph == 2 and S.t > 0.9)
		await _bild("stufe6_lia")
		await _bis(func(): return kit.erledigt.has("lia_hochziehen"))
	if teile.is_empty() or "ring" in teile:
		var R = kit.k3.ring
		await _setz("ring_blick", O.ort("ring"))
		await _frames(10)
		await _bild("ring0_davor")
		await _aktion()
		await _frames(50)
		await _bild("ring1_blick")
		for i in range(400):
			c({"do": "eingabe", "mv": [0, R.richtung()], "s": 0.3})
			await process_frame
			if absf(R.q) < 1.8:
				break
		await _bild("ring2_schieben")
		for i in range(400):
			c({"do": "eingabe", "mv": [0, R.richtung()], "s": 0.3})
			await process_frame
			if R.t_ein > 1.5:
				break
		await _bild("ring3_linie")
		await _bis(func(): return R.t_ein > 3.5 or not R.an)
		await _bild("ring4_durchgang")
	if teile.is_empty() or "rast" in teile:
		m.set_hour(19.4)
		c({"do": "k3", "was": "lia", "ort": "rast"})
		await _setz("rast", O.ort("zeichen"))
		await _geh(O.ort("zeichen"), 200)
		await _frames(30)
		await _bild("rast_zeichen")
	if teile.is_empty() or "bellen" in teile:
		await _setz("gang_vor", O.ort("gang_ein"))
		await _frames(25)
		await _bild("bellen0_gang")
		kit.k3.bellt._los()
		await _setz("gabel2", O.ort("hochfluh"))
		var B = kit.k3.bellt
		await _bis(func(): return B.bellt >= 3 and B._puls > 0.55)
		await _bild("bellen1_ringe")
	print("K7 fertig")
	quit(0)


func _setz(n: String, zu: Vector2) -> void:
	var p: Vector2 = O.ort(n)
	c({"do": "setzen", "tal": [p.x, p.y], "blick": atan2(-(zu.x - p.x), -(zu.y - p.y))})
	await _frames(12)


func _aktion() -> void:
	c({"do": "eingabe", "mv": [0, 0], "aktion": true, "s": 0.1})
	await _frames(3)


func _geh(p: Vector2, n: int) -> void:
	var w: Vector3 = m.kit.par.W(m.kit.par.G(p.x, p.y))
	for i in range(n):
		if m.kit.par.tal_von(m.kit.figur.pos()).distance_to(p) < 0.6:
			break
		c({"do": "eingabe", "ziel": [w.x, w.z], "s": 0.1})
		await process_frame


func _bis(cond: Callable) -> void:
	for i in range(400):
		if cond.call():
			return
		await process_frame
	print("K7BILD nicht erreicht")


func _bild(nm: String) -> void:
	RenderingServer.render_loop_enabled = true               # (between the pictures nothing is drawn: many times faster)
	Engine.time_scale = 0.0
	cam.global_transform = m.view_cam.global_transform
	cam.fov = m.view_cam.fov
	cam.near = m.view_cam.near
	cam.cull_mask = m.view_cam.cull_mask
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	for i in range(3):
		await RenderingServer.frame_post_draw
	vp.get_texture().get_image().save_png(aus + nm + ".png")
	var ui := root.get_texture().get_image()
	if ui != null:
		ui.save_png(aus + nm + "_ui.png")
	print("K7BILD ", nm, " ", m.kit.k3.info()["ring"], " ", m.kit.figur.zustand)
	vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
	Engine.time_scale = 1.0
	RenderingServer.render_loop_enabled = false
