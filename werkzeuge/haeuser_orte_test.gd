extends SceneTree
## Test Häuser am Ort von der Karte (Nr. haeuser-1), ohne Bild und ohne Internet (nachgemachte Daten wie aus OpenStreetMap):
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/haeuser_orte_test.gd" -- --no-update --no-inhalte
##   1. gleich wie mit MW_HAEUSER=alt: Hindernisse, buildings[], Zähler, Bäume, Orte (gleiche Zufallsfolge), Wärmebild
##   2. neu: alte Wände und Dächer unsichtbar, je Feld genau EIN sichtbares Netz, nah nur in der Nähe, «einfach» und Lite nur fern
##   3. Netze: keine kaputten Punkte, Grenze der Dreiecke je Haus, Wände stehen auf dem Grundriss, Höhe wie bisher
##   4. Nacht, Schnee und Nässe kommen an; Szenenwechsel (auch während der Faden rechnet) räumt auf; 3D-Gebäude: keine doppelten Häuser
## Ende: «Haeuser-Orte-Test OK» oder «SCRIPT ERROR: Haeuser-Orte-Test: …» (Exit-Code 0 / 1).

const JE_HAUS := [150.0, 0.0, 700.0]                 # Dreiecke je Haus im Mittel laut Kopf von haeuser_orte.gd
const ARTEN := ["house", "yes", "detached", "farm", "barn", "shed", "garage", "garages", "apartments", "church", "chapel", "industrial", "retail", "school", "hut", "roof"]

var main
var errs := []
var n_ok := 0


func ok(what: String, cond: bool) -> void:
	if cond:
		n_ok += 1
		print("  ok ", what)
	else:
		errs.append(what)
		print("  FEHLER ", what)


func _initialize() -> void:
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main
	_run.call_deferred()


func wait(s: float) -> void:
	await create_timer(s, true, false, true).timeout


func _weg(pts: Array, tags: Dictionary, zu := true) -> Dictionary:
	var g := []
	for p in pts + ([pts[0]] if zu else []):
		var ll: Vector2 = main.geo.to_ll(p)
		g.append({"lat": ll.x, "lon": ll.y})
	return {"type": "way", "tags": tags, "geometry": g}


func _ort() -> void:
	"""ein Dorf mit 120 Häusern am Hang, ohne Internet"""
	var g = main.geo
	g.lat = 47.0
	g.lon = 8.0
	g.k = cos(deg_to_rad(47.0))
	g.m0 = g.merc(47.0, 8.0)
	g.place_name = "Testdorf"
	g.near_n = int(round(2 * g.NEAR / g.NEAR_STEP)) + 1
	g.far_n = int(round(2 * g.FAR / g.FAR_STEP)) + 1
	g.near_h.resize(g.near_n * g.near_n)
	g.far_h.resize(g.far_n * g.far_n)
	for j in range(g.near_n):
		for i in range(g.near_n):
			g.near_h[j * g.near_n + i] = 0.04 * (-g.NEAR + i * g.NEAR_STEP)
	for j in range(g.far_n):
		for i in range(g.far_n):
			g.far_h[j * g.far_n + i] = 0.04 * (-g.FAR + i * g.FAR_STEP)
	var img := Image.create(64, 64, false, Image.FORMAT_RGB8)
	img.fill(Color(0.55, 0.6, 0.45))
	g.photo_near_img = img
	g.photo_far_img = img
	g.photo_near = ImageTexture.create_from_image(img)
	g.photo_far = g.photo_near
	g.rect_near = Rect2(-g.NEAR, -g.NEAR, 2 * g.NEAR, 2 * g.NEAR)
	g.rect_far = Rect2(-g.FAR, -g.FAR, 2 * g.FAR, 2 * g.FAR)
	g.osm = []
	var r := RandomNumberGenerator.new()
	r.seed = 4
	var n := 0
	for iz in range(-6, 6):
		for ix in range(-5, 5):
			var m := Vector2(ix * 36.0 + 18.0, iz * 32.0 + 16.0) + Vector2(r.randf(), r.randf()) * 4.0
			var art: String = ARTEN[n % ARTEN.size()]
			var b: float = {"shed": 4.0, "hut": 4.0, "garage": 3.4, "garages": 11.0, "church": 20.0, "industrial": 24.0, "apartments": 22.0}.get(art, 11.0)
			var t: float = {"shed": 3.0, "hut": 3.0, "garage": 6.0, "garages": 6.0}.get(art, 9.0)
			var pts := [Vector2(-b, -t) / 2, Vector2(b, -t) / 2, Vector2(b, t) / 2, Vector2(-b, t) / 2]
			if n % 9 == 1:                                              # L-Form
				pts = [Vector2(-b, -t) / 2, Vector2(b, -t) / 2, Vector2(b, t) / 2, Vector2(b * 0.1, t / 2), Vector2(b * 0.1, 0), Vector2(-b / 2, 0)]
			if n % 2 == 1:                                              # beide Umlaufrichtungen kommen vor
				pts.reverse()
			var w := r.randf() * TAU
			var tags := {"building": art}
			if n % 5 == 0:
				tags["building:levels"] = str(1 + n % 4)
			if n % 11 == 0:
				tags["roof:shape"] = "flat"
			g.osm.append(_weg(pts.map(func(p): return m + p.rotated(w)), tags))
			n += 1
	g.osm.append(_weg([Vector2(-190, 1), Vector2(190, 1)], {"highway": "residential"}, false))
	g.osm.append(_weg([Vector2(-190, -196), Vector2(-120, -196), Vector2(-120, -170), Vector2(-190, -170)], {"natural": "wood"}))
	g.b3d_meshes = []
	g.b3d_on = false
	g.b3d_foot = []
	g.loaded = true
	g.busy = false
	main.ort_lat = g.lat
	main.ort_lon = g.lon


func _bauen(id: String, alt: bool, pause := 1.0) -> int:
	OS.set_environment("MW_HAEUSER", "alt" if alt else "")
	var t := Time.get_ticks_msec()
	main.set_scene(id)
	t = Time.get_ticks_msec() - t
	await wait(pause)
	return t


func _lage() -> Dictionary:
	var ob := []
	for o in main.obstacles:
		var d: Dictionary = o.duplicate()
		d.erase("id")
		ob.append(str(d))
	var warm := []
	var wand := []                                                 # die alten Wände und Dächer: [Ecken, sichtbar]
	var kinder: Array = main.scenes.root.get_children()
	for i in range(kinder.size()):
		var mi := kinder[i] as MeshInstance3D
		if mi == null or not (mi.mesh is ArrayMesh) or mi.mesh.get_surface_count() == 0:
			continue
		if mi.layers == 2:
			var v: PackedVector3Array = mi.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
			warm.append([v.size(), hash(v), str(mi.transform)])
			var mt := (kinder[i - 1] as MeshInstance3D).material_override
			if mi.material_override in [main.tmat("caravan"), main.tmat("stone")] and v.size() > 200 and (mt is ShaderMaterial and mt.shader.resource_path.ends_with("facade.gdshader") or mt is StandardMaterial3D and mt.albedo_color in main.geo.ROOFS):
				wand.append([v.size(), kinder[i - 1].visible])
	return {"Hindernisse": ob, "Häuser": str(main.geo.buildings), "Zähler": str(main.geo.counts), "Orte": str(main.obj), "Tür": str(main.door_node.global_transform), "Wärmebild": warm, "wand": wand}


func _felder() -> Node:
	return main.scenes.root.get_node_or_null("haeuser_orte") if main.scenes.root != null else null


func _netze(f: Node, stufe: int, zahl: int) -> void:
	var tris := 0
	var bad := 0
	var hoch := 0
	var daneben := 0
	for e in f.felder:
		for h in e["l"]:
			var n = f.rechnen([h], stufe)
			tris += n.ecken() / 3
			var o: Dictionary = h[1]
			var gr: Array = Geometry2D.offset_polygon(h[0], 1.6)
			for i in range(n._v.size()):
				var p: Vector3 = n._v[i]
				if not p.is_finite() or absf(n._n[i].length() - 1.0) > 0.02:
					bad += 1
				elif p.y > o["top"] + o["roof_h"] + 1.3 or p.y < o["y0"] - 0.6:
					hoch += 1
				elif i % 7 == 0 and not gr.any(func(q): return Geometry2D.is_point_in_polygon(Vector2(p.x, p.z), q)):
					daneben += 1
			for i in range(0, n._v.size(), 3):
				if (n._v[i + 1] - n._v[i]).cross(n._v[i + 2] - n._v[i]).dot(n._n[i]) > 1e-6:
					bad += 1
	print("  Stufe ", stufe, ": Dreiecke je Haus ", snappedf(float(tris) / zahl, 0.1), ", kaputt ", bad, ", zu hoch / tief ", hoch, ", neben dem Grundriss ", daneben)
	ok("Stufe %d: höchstens %d Dreiecke je Haus" % [stufe, JE_HAUS[stufe]], float(tris) / zahl <= JE_HAUS[stufe])
	ok("Stufe %d: Netze in Ordnung, auf dem Grundriss, Höhe wie bisher" % stufe, bad + hoch + daneben == 0)


func _run() -> void:
	await wait(3.0)
	main.auto_perf = false
	main.eco_idle = false
	main.season = "7"
	main.control({"action": "set", "id": "auto", "value": false})
	main._set_quality("medium")
	var quality = load("res://scripts/quality.gd")
	quality.set_lite(false)
	_ort()
	# 1. gleich wie bisher
	await _bauen("ort", true)
	var t_alt := await _bauen("ort", true)
	var alt := _lage()
	ok("MW_HAEUSER=alt: keine neuen Häuser, alte sichtbar", _felder() == null and alt["wand"].size() > 3 and alt["wand"].all(func(w): return w[1]))
	var t_neu := await _bauen("ort", false)
	var neu := _lage()
	print("  ZEIT Ort ms: neu ", t_neu, ", alt ", t_alt)
	ok("alle Häuser gebaut (%d)" % main.geo.buildings.size(), main.geo.buildings.size() >= 115)
	for k in ["Hindernisse", "Häuser", "Zähler", "Orte", "Tür", "Wärmebild"]:
		ok("gleich wie bisher: " + k, str(alt[k]) == str(neu[k]) and str(alt[k]).length() > 4)
	# 2. neue Netze
	ok("alte Wände und Dächer unsichtbar", neu["wand"].size() == alt["wand"].size() and neu["wand"].all(func(w): return not w[1]))
	var f := _felder()
	ok("neue Häuser da", f != null)
	if f == null:
		_ende()
		return
	var zahl := 0
	for e in f.felder:
		zahl += e["l"].size()
	ok("jedes Haus genau einmal (%d)" % zahl, zahl == main.geo.buildings.size())
	ok("je Feld genau ein Netz", f.get_child_count() == f.felder.size() and f.get_children().all(func(c): return c.layers == 1 and c.visible))
	for i in range(100):                                            # der Faden baut die nahen Felder
		if f.felder.any(func(e): return e["nah"] != null and e["mi"].mesh == e["nah"]):
			break
		await wait(0.1)
	ok("der Faden baut die nahe Fassung", f.felder.any(func(e): return e["nah"] != null and e["mi"].mesh == e["nah"]))
	f.stand(true)
	var nah: Array = f.felder.filter(func(e): return e["mi"].mesh == e["nah"])
	ok("nah nur in der Nähe (%d von %d Feldern)" % [nah.size(), f.felder.size()], nah.size() > 0 and nah.size() < f.felder.size())
	main._set_quality("simple")
	f.stand(true)
	ok("«einfach»: nur fern", f.felder.all(func(e): return e["mi"].mesh == e["fern"] and e["nah"] == null))
	main._set_quality("medium")
	quality.set_lite(true)
	f.stand(true)
	ok("Lite: nur fern", f.felder.all(func(e): return e["mi"].mesh == e["fern"]))
	quality.set_lite(false)
	# 3. Netze
	_netze(f, 0, zahl)
	_netze(f, 2, zahl)
	# 4. Wetter
	var st: ShaderMaterial = load("res://scripts/haeuser_netz.gd").stoff()
	var werte := []
	for x in [[23.5, "clear"], [12.0, "snow"], [12.0, "rain"], [12.0, "clear"]]:
		main.weather = x[1]
		main.set_hour(x[0])
		for i in range(6):
			main._update_sky()
			await wait(0.1)
		if x[1] in ["snow", "rain"]:                                   # der Schnee am Boden wächst langsam (wetter.gd): gleich ganz weiss
			main.grass_mat.set_shader_parameter("snow_amount" if x[1] == "snow" else "wet", 0.85)
		main.scenes.root.get_node("haeuser")._wetter(0.1)
		werte.append(["nacht", "schnee", "nass"].map(func(k): return snappedf(float(st.get_shader_parameter(k)), 0.01)))
	print("  Nacht, Schnee, Nässe: ", werte)
	ok("Nacht, Schnee und Nässe kommen an", werte[0][0] > 0.8 and werte[1][1] > 0.5 and werte[2][2] > 0.5 and werte[3][0] < 0.05)
	# 5. Szenenwechsel, auch während der Faden rechnet
	for e in f.felder:
		e["nah"] = null
	f._t = 0.0
	await process_frame
	await process_frame
	var lief: bool = f._faden >= 0
	await _bauen("camping", false)
	ok("Szenenwechsel räumt auf (Faden lief: %s)" % lief, not is_instance_valid(f) and main.scene_parent.find_child("haeuser_orte", true, false) == null)
	# 6. mit den 3D-Gebäuden von swisstopo: keine zweiten Häuser
	var bm := BoxMesh.new()
	main.geo.b3d_meshes = [{"mesh": bm, "t": "caravan"}]
	await _bauen("ort", false)
	ok("3D-Gebäude von swisstopo: keine doppelten Häuser", _felder() == null)
	main.geo.b3d_meshes = []
	# 7. Hütte als Lager
	main.ort_camp = 2
	await _bauen("ort", false)
	var h: Node3D = main.scenes.root.find_child("haus_hut*", true, false)
	ok("Lager «Hütte»: neue Form, Türblatt am Türsensor", h != null and main.door_node.find_child("tuer_haus", false, false) != null)
	_ende()


func _ende() -> void:
	OS.set_environment("MW_HAEUSER", "")
	if errs.is_empty():
		print("Haeuser-Orte-Test OK (", n_ok, ")")
		quit(0)
	else:
		printerr("SCRIPT ERROR: Haeuser-Orte-Test: ", "; ".join(errs))
		quit(1)
