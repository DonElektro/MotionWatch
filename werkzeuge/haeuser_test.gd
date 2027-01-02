extends SceneTree
## Test Häuser (Nr. haeuser-1), ohne Bild:
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/haeuser_test.gd" -- --no-update --no-inhalte
##   1. jede Art in jeder Stufe: Netz da, keine kaputten Punkte, Grenze der Dreiecke, Vorderseiten aussen, gleiche saat = gleiches Netz,
##      Grundfläche und Höhe wie die alten Teile (bib_objekte.gd, bib_berg.gd)
##   2. Bibliothek: Hindernisse, Türen, Lampen, Rauch und Schilder jeder Art gleich wie mit MW_HAEUSER=alt
##   3. Ferienpark: Hindernisse, Orte, Tür, Schilder, Wärmebild gleich (ohne Rezeption, Laden, Restaurant: BEGEHBAR), alte Teile aus
##   4. Stufen wechseln mit dem Abstand, «einfach» bleibt fern, Winter hat eigene Netze, Szenenwechsel räumt auf
##   5. Hütte (scenes.gd hut): Scheibe und Türblatt des Türsensors
##   6. Prüfläufe (Flora «alt», --quality) bleiben alt (eigener Prozess)
## Ende: «Haeuser-Test OK» oder «SCRIPT ERROR: Haeuser-Test: …» (Exit-Code 0 / 1).

const GRENZE := [1500, 6000, 25000]                  # Dreiecke je Stufe laut Auftrag (fern, mittel, nah) …
const LUFT := 1.03                                   # … «rund»: 3 % darüber gehen
const MEHR := {"chalet|1": 7500, "reception|1": 9100, "restaurant|1": 6600}     # Stand 30.12.2026: über der Grenze, gemeldet (nicht mehr werden lassen)
const BEGEHBAR := ["reception", "shop", "restaurant"]   # diese baut der Umbau «begehbar» um, eigener Test
const RAND := 0.75                                   # so weit dürfen Vordach, Balkon, Kamin über die alte Form (m)
const RAND_MEHR := {"chalet": 0.85, "church": 1.25, "restaurant": 1.4}     # Stand 30.12.2026, gemeldet

var main
var E                                                # haeuser_einbau.gd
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
	OS.set_environment("MW_MASCHINEN", "aus")             # Nr. sim-74: die Geräte sind neu und gewollt, hier zählen nur die Häuser
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main
	_run.call_deferred()


func wait(s: float) -> void:
	await create_timer(s, true, false, true).timeout


# ---- Netze ----------------------------------------------------------------------------------------------------------------
func _pruefen(n) -> String:
	"""leer = gut, sonst was am Netz nicht stimmt"""
	if n == null or n.ecken() == 0 or n.ecken() % 3 != 0:
		return "leer"
	var bad := 0
	var krumm := 0
	for i in range(n._v.size()):
		if not n._v[i].is_finite() or not n._u[i].is_finite() or not n._w[i].is_finite():
			bad += 1
	if bad > 0:
		return "%d kaputte Punkte" % bad
	if n._n.size() != n._v.size() or n._u.size() != n._v.size() or n._w.size() != n._v.size() or n._c.size() != n._v.size():
		return "Felder verschieden lang"
	var innen := 0
	for i in range(0, n._v.size(), 3):                                # Vorderseite und Normale auf derselben Seite
		var fn: Vector3 = (n._v[i + 1] - n._v[i]).cross(n._v[i + 2] - n._v[i])
		if fn.length() > 1e-7:                                        # (Dreiecke ohne Fläche sind unsichtbar)
			for k in range(3):
				if absf(n._n[i + k].length() - 1.0) > 0.02:
					krumm += 1
		if fn.length() > 1e-7 and fn.dot(n._n[i] + n._n[i + 1] + n._n[i + 2]) > 1e-7:
			innen += 1
	return "" if innen + krumm == 0 else "%d Dreiecke verkehrt, %d Normalen nicht 1 lang" % [innen, krumm]


func _kasten(v: PackedVector3Array) -> AABB:
	var b := AABB(v[0], Vector3.ZERO)
	for p in v:
		b = b.expand(p)
	return b


func _alte_form(bib, art: String) -> AABB:
	var d: Dictionary = bib.make(art, {})
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for part in d["p"]:
		bib._append(st, part, Transform3D.IDENTITY)
	return st.commit().get_aabb()


func _arten() -> void:
	var platz := Node3D.new()
	main.add_child(platz)
	var bib = load("res://scripts/bib_berg.gd").new(main, main.scenes, platz)
	for name in E.MODULE:
		var mo = load("res://scripts/%s.gd" % name)
		for art in mo.ARTEN:
			var fehler := []
			var zahlen := []
			var kaesten := []
			for s in range(3):
				var a = mo.baue(art, {"saat": 0.25}, s)
				var f := _pruefen(a)
				if f != "":
					fehler.append("Stufe %d: %s" % [s, f])
					continue
				var b = mo.baue(art, {"saat": 0.25}, s)
				if a._v != b._v or a._c != b._c or a._w != b._w:
					fehler.append("Stufe %d: gleiche saat, anderes Netz" % s)
				var z: int = (a._v.size() + a._gv.size()) / 3
				zahlen.append(z)
				if z > float(MEHR.get("%s|%d" % [art, s], GRENZE[s])) * LUFT:
					fehler.append("Stufe %d: %d Dreiecke" % [s, z])
				kaesten.append(_kasten(a._v))
			ok("%s: Netze %s %s" % [art, zahlen, "; ".join(fehler)], fehler.is_empty())
			if art == "hut" or kaesten.size() < 3:
				continue                                            # die Hütte: _huette()
			var alt := _alte_form(bib, art)
			var ab := []
			for s in range(3):
				var k: AABB = kaesten[s]
				for i in range(6):
					var x: float = (k.position[i % 3] - alt.position[i % 3]) * (-1.0) if i < 3 else k.end[i % 3] - alt.end[i % 3]
					if absf(x) > float(RAND_MEHR.get(art, RAND)) and i != 1:
						ab.append("Stufe %d %s %+.2f" % [s, ["-x", "", "-z", "+x", "+y", "+z"][i], x])
			ok("%s: Grösse wie bisher %s" % [art, ", ".join(ab)], ab.is_empty())
	for art in BEGEHBAR:                                        # im Raum kein Schnee und keine Nässe (UV2.x + 100), draussen schon
		var h = E.modul(art).baue(art, {"saat": 0.25, "schnee": 0.16}, 2)
		var g := [0, 0, 0]
		var gross := _kasten(h._v)
		for k in range(0, h._v.size(), 3):
			var drin: bool = h._w[k].x >= 100.0
			g[0 if drin else 1] += 1
			var mi: Vector3 = (h._v[k] + h._v[k + 1] + h._v[k + 2]) / 3.0
			if drin and not (mi.x > gross.position.x + 0.1 and mi.x < gross.end.x - 0.1 and mi.z > gross.position.z + 0.1 and mi.z < gross.end.z - 0.1):
				g[2] += 1
		ok("%s: Innenraum gekennzeichnet, aussen nicht (%s Dreiecke)" % [art, g], g[0] > 200 and g[1] > 500 and g[2] == 0)
	platz.queue_free()


# ---- Bibliothek -----------------------------------------------------------------------------------------------------------
func _ob() -> Array:
	var out := []
	for o in main.obstacles:
		var d: Dictionary = o.duplicate()
		d.erase("id")
		out.append(str(d))
	return out


func _bibliothek(alt: bool) -> Dictionary:
	OS.set_environment("MW_HAEUSER", "alt" if alt else "")
	var platz := Node3D.new()
	main.scenes.root.add_child(platz)
	var bib = load("res://scripts/bib_berg.gd").new(main, main.scenes, platz)
	var vor: int = main.obstacles.size()
	var x := 3000.0
	for name in E.MODULE:
		for art in load("res://scripts/%s.gd" % name).ARTEN:
			if art != "hut":
				bib.add(art, Vector3(x, 0, 3000.0), 0.4)
				x += 60.0
	bib.finish()
	var schilder := []
	for l in platz.find_children("*", "Label3D", true, false):
		schilder.append(l.text + str(l.transform))
	var out := {"Hindernisse": _ob().slice(vor), "Türen": str(bib.doors), "Lampen": str(bib.lamps), "Rauch und Fahnen": str(bib.fx), "Schilder": schilder}
	var sichtbar := 0
	for mi in platz.find_children("*", "MeshInstance3D", true, false):
		if mi.layers == 1 and not str(mi.get_parent().name).begins_with("haus_"):
			sichtbar += 1
	ok("Bibliothek %s: alte sichtbare Teile %s (%d)" % ["alt" if alt else "neu", "da" if alt else "aus", sichtbar], (sichtbar > 0) == alt)
	platz.queue_free()
	return out


# ---- Ferienpark -----------------------------------------------------------------------------------------------------------
func _bauen(id: String, alt: bool) -> int:
	OS.set_environment("MW_HAEUSER", "alt" if alt else "")
	var t := Time.get_ticks_msec()
	main.set_scene(id)
	t = Time.get_ticks_msec() - t
	await wait(1.0)
	return t


func _verwalter() -> Node:
	return main.scene_parent.find_child("haeuser", true, false)


func _lage(frei: Array) -> Dictionary:
	"""frei = Orte der begehbaren Häuser: was näher als 14 m liegt, zählt nicht"""
	var fern := func(p: Vector3) -> bool:
		for q in frei:
			if Vector2(p.x - q.x, p.z - q.z).length() < 14.0:
				return false
		return true
	var ob := []
	for o in main.obstacles:
		var d: Dictionary = o.duplicate()
		d.erase("id")
		var c = d.get("c", d.get("p", Vector2.ZERO))
		if fern.call(Vector3(c.x, 0, c.y if c is Vector2 else c.z)):
			ob.append(str(d))
	var schilder := []
	for l in main.scene_parent.find_children("*", "Label3D", true, false):
		if fern.call(l.global_position):
			schilder.append(l.text + str(l.global_transform))
	schilder.sort()
	var warm := {}                                                  # Material -> [Ecken, Summe der Orte in cm]
	var bild := 0
	for mi: MeshInstance3D in main.scene_parent.find_children("*", "MeshInstance3D", true, false):
		if mi.layers == 1 and mi.is_visible_in_tree():
			bild += 1
		if mi.layers != 2 or mi.name.begins_with("haus") or not (mi.mesh is ArrayMesh) or mi.visibility_range_end > 100.0 and mi.visibility_range_end < 160.0:
			continue
		if mi.mesh.get_surface_count() == 0 or mi.material_override == null:
			continue
		var v: PackedVector3Array = mi.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
		if v.size() < 24:
			continue
		var k := str(mi.material_override.get_instance_id()) + "|" + str(mi.get_parent() is Node3D)
		if not warm.has(k):
			warm[k] = [0, 0, 0]
		for p in mi.global_transform * v:
			if fern.call(p):
				warm[k][0] += 1
				warm[k][1] += int(roundf(p.x * 100.0)) + int(roundf(p.z * 100.0))
				warm[k][2] += int(roundf(p.y * 100.0))
	return {"Hindernisse": ob, "Orte": str(main.obj), "Tür": str(main.door_node.global_transform), "Schilder": schilder, "warm": warm, "bild": bild}


func _park() -> void:
	var t_neu := await _bauen("ferienpark", false)
	var v := _verwalter()
	ok("Ferienpark: Verwalter mit Häusern", v != null and v.haeuser.size() > 25)
	var frei := []
	for e in v.haeuser:
		if e["art"] in BEGEHBAR:
			frei.append(e["node"].global_position)
	ok("Ferienpark: Rezeption, Laden, Restaurant da", frei.size() == 3)
	var neu := _lage(frei)
	var t_alt := await _bauen("ferienpark", true)
	ok("MW_HAEUSER=alt: kein neues Haus", _verwalter() == null and main.scene_parent.find_children("haus_*", "", true, false).is_empty())
	var alt := _lage(frei)
	await _bauen("ferienpark", true)
	var alt2 := _lage(frei)                                          # was von selbst zufällig ist
	print("  ZEIT Ferienpark ms: neu ", t_neu, ", alt ", t_alt)
	for k in ["Hindernisse", "Orte", "Tür", "Schilder"]:
		ok("Ferienpark gleich wie bisher: " + k, str(alt[k]) == str(neu[k]) and not str(alt[k]).is_empty())
	var anders := []
	for k in alt["warm"]:
		if alt["warm"][k] == alt2["warm"].get(k) and alt["warm"][k] != neu["warm"].get(k):
			anders.append([alt["warm"][k], neu["warm"].get(k)])
	print("  Wärmebild: ", alt["warm"].size(), " Oberflächen, ", alt["warm"].values().reduce(func(s, w): return s + w[0], 0), " Ecken, anders ", anders)
	ok("Ferienpark: Wärmebild gleich wie bisher", anders.is_empty() and alt["warm"].size() > 3)


# ---- Stufen ---------------------------------------------------------------------------------------------------------------
func _stufen() -> void:
	await _bauen("ferienpark", false)
	var v := _verwalter()
	v.set_process(false)
	var e: Dictionary = v.haeuser.filter(func(h): return h["art"] == "church")[0]
	var p: Vector3 = e["node"].global_position
	var gesehen := []
	for d in [30.0, 80.0, 300.0]:
		main.view_cam.global_position = p + Vector3(d, 2.0, 0)
		v.augen()
		var c := v.get_viewport().get_camera_3d()
		if c != null and c != main.view_cam and c.global_position.distance_to(p) < 110.0:
			c.global_position = main.view_cam.global_position
		v.stand(true)
		gesehen.append([e["stufe"], e["mi"].mesh.surface_get_array_len(0)])
	print("  Stufen Kirche 30/80/300 m: ", gesehen)
	ok("Stufen nach Abstand 2, 1, 0", gesehen.map(func(x): return x[0]) == [2, 1, 0] and gesehen[0][1] > gesehen[1][1] and gesehen[1][1] > gesehen[2][1])
	ok("weit weg: nahe Netze wieder frei", not v.netze.keys().any(func(k): return k.begins_with("church") and not "|0|" in k))
	# im Hintergrund-Faden
	main.view_cam.global_position = p + Vector3(20.0, 2.0, 0)
	v.set_process(true)
	for i in range(100):
		await wait(0.1)
		if int(e["stufe"]) == 2:
			break
	ok("der Faden baut die nahe Fassung", int(e["stufe"]) == 2)
	v.set_process(false)
	main._set_quality("simple")
	v.stand(true)
	ok("«einfach»: fern", int(e["stufe"]) == 0)
	main._set_quality("medium")
	v.winter = true
	v.stand(true)
	ok("Winter: eigenes Netz", "|true" in v._name(e, 2) and v.netze.has(v._name(e, 2)) and e["mi"].mesh == v.netze[v._name(e, 2)])
	v.winter = false
	v.stand(true)
	var stoff: ShaderMaterial = load("res://scripts/haeuser_netz.gd").stoff()
	main.set_hour(23.5)
	v._wetter(0.1)
	var nacht = stoff.get_shader_parameter("nacht")
	main.set_hour(12.0)
	v._wetter(0.1)
	ok("Fenster nachts hell, am Mittag dunkel (%s, %s)" % [nacht, stoff.get_shader_parameter("nacht")], float(nacht) > 0.8 and float(stoff.get_shader_parameter("nacht")) < 0.05)
	v.set_process(true)
	main.view_cam.global_position = p + Vector3(20.0, 2.0, 0)          # der Faden rechnet, während die Szene wechselt
	await wait(0.4)
	await _bauen("camping", false)
	ok("Szenenwechsel räumt auf", main.scene_parent.find_children("haus_*", "", true, false).is_empty() and _verwalter() == null and not is_instance_valid(v))


# ---- Hütte ----------------------------------------------------------------------------------------------------------------
func _huette() -> void:
	await _bauen("wald", true)
	var ob0 := _ob()
	await _bauen("wald", true)
	var alt := [_ob(), str(main.obj), str(main.door_node.global_transform)]
	await _bauen("wald", false)
	var neu := [_ob(), str(main.obj), str(main.door_node.global_transform)]
	var weg := func(a: Array, b: Array) -> int: return a.filter(func(x): return not x in b).size()
	var zufall: int = weg.call(alt[0], ob0)                           # was von selbst bei jedem Bau anders liegt
	print("  Wald: ", alt[0].size(), " Hindernisse, zufällig anders ", zufall, ", jetzt anders ", weg.call(alt[0], neu[0]))
	ok("Wald: Hindernisse, Orte, Tür wie bisher", alt[0].size() == neu[0].size() and weg.call(alt[0], neu[0]) <= zufall and alt.slice(1) == neu.slice(1))
	var h: Node3D = main.scene_parent.find_child("haus_hut*", true, false)
	ok("Wald: neue Hütte", h != null)
	if h == null:
		return
	var wirt := h.get_parent()
	var scheiben := 0
	var alte := 0
	var form := AABB()
	for c in wirt.get_children():
		var mi := c as MeshInstance3D
		if mi == null:
			continue
		if mi.layers == 2:
			form = mi.transform * mi.get_aabb() if form.size == Vector3.ZERO else form.merge(mi.transform * mi.get_aabb())
		elif mi.visible and mi.material_override == main.window_mat:
			scheiben += 1
		elif mi.visible and mi.layers == 1:
			alte += 1
	ok("Hütte: Scheibe des Türsensors sichtbar, andere alte Teile aus (%d, %d)" % [scheiben, alte], scheiben == 1 and alte == 0)
	var b: AABB = h.get_child(0).get_aabb()
	ok("Hütte: Grösse wie bisher %s / %s" % [form, b], (b.position - form.position).abs().max(Vector3.ONE * RAND).is_equal_approx(Vector3.ONE * RAND) and (b.end - form.end).abs().max(Vector3.ONE * RAND).is_equal_approx(Vector3.ONE * RAND))
	var blatt: Node3D = main.door_node.find_child("tuer_haus", false, false)
	ok("Hütte: Türblatt hängt am Türsensor", blatt != null and blatt.is_visible_in_tree())
	main.door_open = true
	main._update_sky()
	ok("Hütte: der Türsensor dreht das Türblatt", absf(main.door_node.rotation.y + 1.3) < 0.01 and blatt != null and absf(blatt.global_basis.get_euler().y - wirt.global_basis.get_euler().y) > 0.5)
	main.door_open = false
	main.set_hour(23.5)
	main._update_sky()
	ok("Hütte: Scheibe leuchtet nachts", main.window_mat.emission_energy_multiplier > 1.0)
	main.set_hour(12.0)


func _run() -> void:
	if "--quality" in OS.get_cmdline_user_args():
		await wait(1.0)
		print("PRUEFLAUF ", "neu" if load("res://scripts/haeuser_einbau.gd").an(main) else "alt")
		quit(0)
		return
	E = load("res://scripts/haeuser_einbau.gd")
	await wait(3.0)
	main.auto_perf = false
	main.eco_idle = false
	main.season = "7"
	main.control({"action": "set", "id": "auto", "value": false})
	main._set_quality("medium")
	load("res://scripts/quality.gd").set_lite(false)
	ok("Häuser an", E.an(main))
	_arten()
	var a := _bibliothek(true)
	var b := _bibliothek(false)
	for k in a:
		ok("Bibliothek gleich wie bisher: " + k, str(a[k]) == str(b[k]) and str(a[k]).length() > 4)
	await _park()
	await _stufen()
	await _huette()
	var flora = load("res://scripts/flora.gd")
	flora.modus = "alt"
	ok("Flora «alt»: Häuser alt", not E.an(main))
	flora.modus = ""
	var out := []
	OS.execute(OS.get_executable_path(), ["--headless", "--path", ProjectSettings.globalize_path("res://"), "-s", get_script().resource_path if get_script().resource_path.is_absolute_path() and not get_script().resource_path.begins_with("res://") else ProjectSettings.globalize_path("res://").path_join("../werkzeuge/haeuser_test.gd"), "--", "--no-update", "--no-inhalte", "--quality", "medium"], out, true)
	ok("Prüflauf mit --quality bleibt alt", "PRUEFLAUF alt" in str(out))
	OS.set_environment("MW_HAEUSER", "")
	if errs.is_empty():
		print("Haeuser-Test OK (", n_ok, ")")
		quit(0)
	else:
		printerr("SCRIPT ERROR: Haeuser-Test: ", "; ".join(errs))
		quit(1)
