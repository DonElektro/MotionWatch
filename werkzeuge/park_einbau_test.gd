extends SceneTree
## Park-Dinge (Nr. haeuser-3, Punkt 7): prüft park_einbau.gd im echten Simulator, ohne Bild:
##   cd simulator3d && HOME=<leer> <godot> --headless --path . -s "$PWD/../werkzeuge/park_einbau_test.gd" -- --no-update --no-inhalte [--nur <szene>|einzeln|zeit]
## Die elf Einbaustellen setzt park_stellen.gd im Speicher ein (stehen sie schon in den Dateien, gelten die dortigen).
## Jede Szene einmal mit MW_PARK=alt und einmal neu gebaut: Hindernisse, Zufall, Wärmebild, Sitzplätze, Lichter, Lampen-Materialien, Ziele gleich;
## jedes alte Teil ist weg, jedes neue steht am Ort. Dazu Schalter (Testlauf, Prüfstand, --quality, MW_PARK), Lampen mit licht.gd, Stufen,
## leichte Fassung, Winter, verschwundene und wandernde Knoten, Aufräumen, «Mein Zuhause», Boot am Ufer.

const SZENEN := ["ferienpark", "bergdorf", "hofladen", "pfadilager", "garten", "stellplatz", "lustig", "seeufer"]
var main
var E                                     # park_einbau.gd
var fehler := 0


func ok(was: String, gut: bool) -> void:
	print("  ok   " if gut else "  FEHLER ", was)
	if not gut:
		fehler += 1


func _initialize() -> void:
	var s: String = load((get_script() as GDScript).resource_path.get_base_dir() + "/park_stellen.gd").einsetzen()
	ok("Einbaustellen passen %s" % s, s == "")
	if s != "":
		quit(1)
		return
	E = load("res://scripts/park_einbau.gd")
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main
	_run.call_deferred()


func _bilder(n: int) -> void:
	for i in range(n):
		await process_frame


func _run() -> void:
	main.eco_idle = false
	main._check_active()
	main.auto_perf = false
	main.control({"action": "set", "id": "auto", "value": false})
	main.set_grafik_mode("normal")
	main._set_quality("nice")
	await _bilder(10)
	var a := OS.get_cmdline_user_args()
	var nur: String = a[a.find("--nur") + 1] if "--nur" in a else ""
	if nur == "zeit":
		await _zeit()
	else:
		_bau(nur if nur in SZENEN else "garten", true)                 # der allererste Bau einer Sitzung zählt nicht mit (wie park_baeume_test.gd)
		await _bilder(3)
		for w: String in SZENEN:
			if nur == "" or nur == w:
				await _welt(w)
		if nur in ["", "einzeln"]:
			await _einzeln()
	print("FERTIG: %d Fehler" % fehler)
	quit(1 if fehler > 0 else 0)


func _bau(w: String, alt: bool) -> int:
	OS.set_environment("MW_PARK", "alt" if alt else "")
	seed(4711)
	var t := Time.get_ticks_msec()
	main.set_scene(w)
	return Time.get_ticks_msec() - t


func _knoten() -> Array:
	return main.scene_parent.find_children("park_neu", "", true, false).filter(func(n: Node) -> bool: return not _geht(n))


func _geht(n: Node) -> bool:
	while n != null:
		if n.is_queued_for_deletion():
			return true
		n = n.get_parent()
	return false


func _stand() -> Dictionary:
	# Die Sammelnetze der Bibliothek teilen sich neu auf (Dinge mit neuem Bild liegen in eigenen Netzen): je Wärme-Stoff zählen darum alle
	# Ecken, die Summe ihrer Orte und die Summe der Quadrate; MultiMeshes werden einzeln verglichen
	var warm := []
	var summen := {}
	for c in main.scene_parent.find_children("*", "GeometryInstance3D", true, false):
		if not (c.layers & 2) or _geht(c):
			continue
		var stoff: Variant = main.tmats.find_key(c.material_override)
		if stoff == null:
			stoff = main.tmat_fixed_cache.find_key(c.material_override)
		var z := "%s %s %.0f" % [stoff if stoff != null else "eigenes", c.is_visible_in_tree(), c.visibility_range_end]
		if c is MeshInstance3D and c.mesh != null:
			if not summen.has(z):
				summen[z] = [0, Vector3.ZERO, 0.0]
			var su: Array = summen[z]
			for i in range(c.mesh.get_surface_count()):
				var v: PackedVector3Array = c.global_transform * (c.mesh.surface_get_arrays(i)[Mesh.ARRAY_VERTEX] as PackedVector3Array)
				var schritt := 1
				su[0] += v.size()
				for j in range(0, v.size(), schritt):
					su[1] += v[j]
					su[2] += v[j].length_squared()
		elif c is MultiMeshInstance3D and c.multimesh != null:
			warm.append("%s %d %s %s" % [z, c.multimesh.instance_count, c.multimesh.mesh.get_aabb(), c.global_transform * c.multimesh.get_instance_transform(c.multimesh.instance_count - 1)])
	var lichter: Array = main.lamps.filter(func(l: Variant) -> bool: return is_instance_valid(l) and not _geht(l)).map(func(l: Light3D) -> String: return "%s %s %s" % [l.global_position, l.light_color, l.omni_range])
	var sitze: Array = main.scenes.data.get("sitze", [])
	return {"Hindernisse": main.obstacles.map(func(x: Dictionary) -> String: return "%s %s %s %s %s" % [x.get("c"), x.get("h"), x.get("r"), x.get("ht"), x.get("po")]),
			"Zufall der Szene": str(main.scenes.rng.state), "Gemeinsamer Zufall": str(randi()), "Wärmebild, viele": warm, "Wärmebild": summen, "Sitzplätze": sitze.map(func(x: Variant) -> String: return str(x)),
			"Bänke": str([main.scenes.data.get("bench"), main.scenes.data.get("bench2")]), "Ziele": var_to_str(main.obj), "Lichter": lichter,
			"Lampen-Materialien": main.lamp_mats.map(func(x: StandardMaterial3D) -> String: return x.emission.to_html()), "Nachbarn": str(main.scenes.data.get("nachbarn"))}


func _welt(w: String) -> void:
	_bau(w, true)
	var a := _stand()
	await _bilder(3)
	ok("%s alt: nichts Neues da" % w, _knoten().is_empty())
	var davor: int = E.gebaut
	_bau(w, "--kontrolle" in OS.get_cmdline_user_args())           # Gegenprobe: zweimal alt
	var b := _stand()
	# Der gemeinsame Zufall und ein Ding, das davon lebt, schwanken im Ferienpark auch zwischen zwei alten Bauten (--kontrolle zeigt es: zwei
	# Werte, je nach Uhr). Verschiebt der Einbau den Zufall, trifft er nie denselben Wert; sonst nach wenigen Versuchen
	var versuche := 1
	while a["Gemeinsamer Zufall"] != b["Gemeinsamer Zufall"] and versuche < 7:
		await _bilder(3)
		_bau(w, "--kontrolle" in OS.get_cmdline_user_args())
		b = _stand()
		versuche += 1
	if versuche > 1:
		print("       %s: gleicher Zufall beim %d. Bau" % [w, versuche])
	for k: String in a:
		var x: Variant = a[k]
		var y: Variant = b[k]
		if k == "Lampen-Materialien":
			x.sort()
			y.sort()
		var gleich: bool = x == y
		if k == "Wärmebild" and not gleich:
			gleich = _warm_gleich(x, y)
		ok("%s: %s gleich%s" % [w, k, " (%d)" % x.size() if x is Array or x is Dictionary else ""], gleich)
		if not gleich:
			print("       ", x.size() if x is Array else x, " / ", y.size() if y is Array else y)
	await _bilder(3)
	var n := {}
	for v in _knoten():
		v.stand()
		for e: Dictionary in v.teile:
			n[e["kind"]] = n.get(e["kind"], 0) + 1
	print("       %s: %s, %d Fassungen neu gebaut" % [w, n, E.gebaut - davor])
	ok("%s: neue Dinge da" % w, not n.is_empty())
	for v in _knoten():
		_dinge(w, v)
		_schalter(w, v)


func _warm_gleich(x: Dictionary, y: Dictionary) -> bool:
	if x.size() != y.size():
		return false
	for k: String in x:
		if not y.has(k) or x[k][0] != y[k][0] or (x[k][1] as Vector3).distance_to(y[k][1]) > 1.0 + 1e-4 * (x[k][1] as Vector3).length() or absf(x[k][2] - y[k][2]) > 1e-4 * (1.0 + x[k][2]):
			print("       verschieden ", k, ": ", x[k], " / ", y.get(k))
			return false
	return true


func _dinge(w: String, v) -> void:
	var offen := 0
	for e: Dictionary in v.teile:
		for k in e["alte"]:
			if is_instance_valid(k) and k.visible:
				offen += 1
	ok("%s: kein altes Teil zu sehen" % w, offen == 0)
	var gezeigt := 0
	var soll := 0
	for f: String in v.formen:
		for paar: Array in v.formen[f]["mm"]:
			if paar[0] != null and paar[0].visible:
				gezeigt += paar[0].multimesh.instance_count
	for e: Dictionary in v.teile:
		soll += 1 if int(e["stufe"]) >= 0 else 0
	ok("%s: %d Dinge, davon %d in Sichtweite, alle gezeichnet, %d Formen" % [w, v.teile.size(), soll, v.formen.size()], gezeigt == soll)


func _ist_alt(e: Dictionary) -> bool:
	if (e["alte"] as Array).is_empty() and e["kind"] != "hedge":        # (lange Hecke: das alte Teil hängt am ersten Stück)
		return false
	if not e["alte"].all(func(k: Node3D) -> bool: return k.visible):
		return false
	return e["glut"] == null or e["glut"][0].mesh == e["glut"][1]


func _schalter(w: String, v) -> void:
	var altes := func() -> bool:
		v.stand()
		var g: bool = v.formen.values().all(func(f: Dictionary) -> bool: return f["mm"].all(func(p: Array) -> bool: return p.all(func(x: Variant) -> bool: return x == null or not x.visible)))
		return g and v.teile.all(_ist_alt)
	var neues := func() -> bool:
		v.stand()
		return v.teile.all(func(e: Dictionary) -> bool: return not e["alte"].any(func(k: Node3D) -> bool: return k.visible) and (e["glut"] == null or e["glut"][0].mesh != e["glut"][1]))
	for was: String in ["testrun", "pruef"]:
		main.get(was).running = true
		ok("%s: %s zeigt das Alte" % [w, was], altes.call())
		main.get(was).running = false
		ok("%s: nach %s neu" % [w, was], neues.call())
	OS.set_environment("MW_PARK", "alt")
	ok("%s: MW_PARK=alt zeigt das Alte" % w, altes.call() and not E.an(main))
	OS.set_environment("MW_PARK", "")
	ok("%s: danach neu" % w, neues.call() and E.an(main))


func _mit(was: String) -> Node:
	"""der Knoten (jeder Ort hat einen eigenen), der so ein Ding hat"""
	for v in _knoten():
		if v.teile.any(func(e: Dictionary) -> bool: return e["kind"] == was or (was == "lamp_post" and e["glut"] != null)):
			return v
	return null


func _einzeln() -> void:
	var fl = load("res://scripts/flora.gd")
	fl.modus = "alt"
	ok("--quality schaltet aus", not E.an(main))
	fl.modus = ""
	# ---- Lampen in der Szene mit Platzlampen: licht.gd findet und schaltet denselben Kopf
	_bau("stellplatz", false)
	await _bilder(5)
	var v = _mit("lamp_post")
	var lampen: Array = v.teile.filter(func(e: Dictionary) -> bool: return e["glut"] != null)
	ok("Platzlampen: %d, licht.gd kennt jeden Kopf" % lampen.size(), not lampen.is_empty() and lampen.all(func(e: Dictionary) -> bool:
		return main.licht._platz.any(func(p: Dictionary) -> bool: return e["glut"][0] in p["glow"])))
	for stunde: float in [12.5, 23.0]:
		main.set_hour(stunde)
		main._update_sky()
		await _bilder(3)
		var nachts := stunde > 20.0
		ok("%.1f Uhr: Lampen %s" % [stunde, "an" if nachts else "aus"], lampen.all(func(e: Dictionary) -> bool:
			return ((e["glut"][0].material_override as StandardMaterial3D).emission_energy_multiplier > 1.0) == nachts))
	main.set_hour(12.5)
	# ---- Stufen nach Abstand, leichte Fassung
	var b: Dictionary = v.teile.filter(func(e: Dictionary) -> bool: return e["kind"] == "bench")[0]
	var n: Node3D = b["anker"]
	var p0 := n.position
	var folge := []
	for d: float in [500.0, 25.0, 6.0]:
		n.position = main.view_cam.global_position + Vector3(d, 0, 0) if d > 100.0 else Vector3(0, 0, -d)
		v.stand()
		folge.append(b["stufe"])
	ok("Bank wandert mit ihrem Knoten, Stufen %s" % [folge], folge == [0, 1, 2])
	n.position = p0
	v.stand()
	ok("und zurück", (b["lage"] as Transform3D).origin.is_equal_approx(p0))
	var anz: int = E.gebaut
	n.free()
	v.stand()
	ok("Knoten weg: neue Bank auch weg, nichts gebaut", not b in v.teile and E.gebaut == anz)
	var q = load("res://scripts/quality.gd")
	q.set_lite(true)
	v._auge = Vector3.INF
	v.stand()
	ok("leichte Fassung: alles Stufe 0", v.teile.all(func(e: Dictionary) -> bool: return int(e["stufe"]) <= 0))
	q.set_lite(false)
	# ---- Winter: Geranien weg
	var modus: String = main.jahreszeiten.mode
	main.jahreszeiten.set_mode("sommer")
	_bau("bergdorf", false)
	await _bilder(5)
	v = _mit("fountain")
	var br: Dictionary = v.teile.filter(func(e: Dictionary) -> bool: return e["kind"] == "fountain")[0]
	var schnee0: Variant = main.grass_mat.get_shader_parameter("snow_amount")
	main.grass_mat.set_shader_parameter("snow_amount", 0.0)
	v.stand()
	ok("Sommer: Geranien auf dem Brunnen", br["q"]["blumen"])
	main.grass_mat.set_shader_parameter("snow_amount", 1.0)
	v.stand()
	ok("Winter: Schale leer, Schnee auf den Dingen", not br["q"]["blumen"] and float(load("res://scripts/park_netz.gd").stoff().get_shader_parameter("schnee")) > 0.9)
	main.grass_mat.set_shader_parameter("snow_amount", schnee0)
	main.jahreszeiten.set_mode("winter")
	v.stand()
	ok("Winter im Bergtal (dort bleibt snow_amount 0): Schale leer", not br["q"]["blumen"])
	main.jahreszeiten.set_mode(modus)
	# ---- einzelne Aufrufe: Ufer-Boot, lange Hecke, kleiner Sandkasten
	OS.set_environment("MW_PARK", "")
	main.set_scene("garten")
	await _bilder(5)
	v = E.verwalter(main, main.scenes.root)
	var vor: int = v.teile.size()
	main.scenes.prop("boat", Vector3(30, 0, 30), 0.4)
	main.scenes.home_item({"k": "hecke", "x": 20.0, "z": 20.0, "x2": 34.0, "z2": 20.0, "s": 1.0})
	main.scenes.home_item({"k": "sandkasten", "x": 25.0, "z": 25.0, "r": 20.0, "s": 1.5})
	main.scenes.home_item({"k": "bank", "x": 27.0, "z": 25.0, "r": 20.0, "s": 1.0})
	main.scenes.home_item({"k": "laterne", "x": 29.0, "z": 25.0, "r": 0.0, "s": 1.0})
	var neu: Array = v.teile.slice(vor)
	ok("Zuhause und Ufer: %s" % [neu.map(func(e: Dictionary) -> String: return e["kind"])], neu.map(func(e: Dictionary) -> String: return e["kind"]) == ["boat", "hedge", "hedge", "hedge", "sandpit", "bench", "lamp"])
	var h := AABB()
	for e: Dictionary in neu.slice(1, 4):
		var x: AABB = (e["lage"] as Transform3D) * AABB(Vector3(-float(e["q"]["len"]) / 2, 0, -0.5), Vector3(e["q"]["len"], e["q"]["h"], 1.0))
		h = x if h.size == Vector3.ZERO else h.merge(x)
	ok("Hecke von 14 m: drei Stücke, x %.2f … %.2f, hoch %.2f" % [h.position.x, h.end.x, h.size.y], absf(h.position.x - 20.0) < 0.05 and absf(h.end.x - 34.0) < 0.05 and absf(h.size.y - 1.8) < 0.03)
	ok("Sandkasten 1,5-fach gross", absf((neu[4]["lage"] as Transform3D).basis.get_scale().x - 1.5) < 0.001)
	main.set_scene("camping")
	await _bilder(5)
	var alte_k: Array = _knoten().map(func(x: Node) -> WeakRef: return weakref(x))
	main.set_scene("wald")
	await _bilder(5)
	ok("Szenenwechsel räumt auf (Camping hatte %d)" % alte_k.size(), alte_k.size() > 0 and alte_k.all(func(x: WeakRef) -> bool: return x.get_ref() == null))


func _zeit() -> void:
	"""Bauzeit der Szenen in ms, nach einem Bau zum Aufwärmen: alt, neu mit leerem Merkspeicher (wie beim ersten Mal), neu mit gemerkten Netzen"""
	for w: String in ["ferienpark", "bergdorf", "garten"]:
		_bau(w, true)
		await _bilder(3)
		var z := [[], [], []]
		var n := 0
		for i in range(3):
			for art in range(3):
				if art == 1:
					for l: Dictionary in [E._netze, E._daten, E._laub]:
						l.clear()
					n = E.gebaut
				z[art].append(_bau(w, art == 0))
				if art == 1:
					n = E.gebaut - n
				await _bilder(3)
		for l: Array in z:
			l.sort()
		print("ZEIT %s: alt %s, neu beim ersten Mal %s (%d Fassungen), neu danach %s ms" % [w, z[0], z[1], n, z[2]])
