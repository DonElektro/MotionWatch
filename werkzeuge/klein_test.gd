extends SceneTree
## Test kleine Objekte (klein_streu.gd, klein_orte.gd, klein_netz.gd; Nr. haeuser-4), ohne Bild:
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/klein_test.gd" -- --no-update --no-inhalte
##   1. Netze: jede Art und Fassung baut, zweimal gleich, nie höher als angegeben, steht am Boden
##   2. Garten, Mein Zuhause, Ferienpark (drei Standorte), alle vier Jahreszeiten: Hindernisse, Höhen, tree_spots, Zufall der Szene und Wärmebild
##      unverändert; nichts um MoveEye, in seinem Blick, auf Wegen, in Türen oder in Hindernissen; nichts schwebt; zweimal gleich
##   3. Testlauf: unsichtbar, die alten Blütenkugeln wieder da; MW_KLEINES=alt, Flora «alt», Bergtal: nichts; Lite: nur feste Dinge; Aufräumen
## Ende: «Kleines-Test OK» oder «SCRIPT ERROR: Kleines-Test: …» (Exit-Code 0 / 1).

const Netz = preload("res://scripts/klein_netz.gd")
const Streu = preload("res://scripts/klein_streu.gd")
const Flora = preload("res://scripts/flora.gd")
const Quality = preload("res://scripts/quality.gd")
const PFLANZEN := ["wiese", "gaense", "fruehling", "tulpe", "sommer", "aster", "farn", "halme", "nessel", "kraut", "salat", "topf", "kanne"]
var main
var errs := []
var n_ok := 0


func ok(was: String, gut: bool) -> void:
	if gut:
		n_ok += 1
		print("  ok ", was)
	else:
		errs.append(was)
		print("  FEHLER ", was)


func _initialize() -> void:
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main
	_run.call_deferred()


func _warm() -> String:
	"""alles, was das Wärmebild sieht: Ort, Netz, sichtbar"""
	var h := []
	for g: Node in main.scenes.root.find_children("*", "GeometryInstance3D", true, false):
		if ((g as GeometryInstance3D).layers & 2) != 0:
			h.append([g.get_instance_id(), (g as Node3D).global_transform, (g as Node3D).visible])
	return str(hash(h)) + "/" + str(h.size())


func _stand() -> Array:
	return [hash(str(main.obstacles)), main.obstacles.size(), main.ob_grid.size(), hash(str(main.tree_spots)), main.scenes.rng.state, _warm(), main.ground_y(7.0, -9.0)]


func _netze() -> void:
	var t0 := Time.get_ticks_usec()
	var tri := 0
	var ecken := 0
	for a: String in Netz.ARTEN:
		for v in range(int(Netz.ARTEN[a][0])):
			var n: ArrayMesh = Netz.netz(a, v)
			tri += n.surface_get_array_index_len(0) / 3
			ecken += n.surface_get_array_len(0)
	print("ZEIT alle Netze %.0f ms, %d Dreiecke, %d Ecken" % [(Time.get_ticks_usec() - t0) / 1000.0, tri, ecken])
	for a: String in Netz.GROB:
		for v in range(int(Netz.ARTEN[a][0])):
			var f: ArrayMesh = Netz.netz(a, v)
			var g: ArrayMesh = Netz.grob(a, v)
			var nf := f.surface_get_array_index_len(0) / 3
			var ng := g.surface_get_array_index_len(0) / 3
			ok("grob %s %d: %d statt %d Dreiecke, gleich hoch" % [a, v, ng, nf], ng < nf * 0.72 and absf(g.get_aabb().end.y - f.get_aabb().end.y) < 0.09)
	for a: String in Netz.ARTEN:
		for v in range(int(Netz.ARTEN[a][0])):
			var n: ArrayMesh = Netz.netz(a, v)
			var b := n.get_aabb()
			var gleich: bool = Netz._bauen(a, v).surface_get_arrays(0)[Mesh.ARRAY_VERTEX] == n.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
			ok("Netz %s %d: %d Dreiecke, %.2f bis %.2f m, zweimal gleich" % [a, v, n.surface_get_array_index_len(0) / 3, b.position.y, b.end.y],
					gleich and b.end.y <= float(Netz.ARTEN[a][2]) + 0.03 and b.position.y < (0.04 if a == "gaense" else 0.03) and b.position.y > -0.5)


func _welt(name_: String, ort: String) -> void:
	if name_ == "ferienpark":
		main.fp_spot = ort
	main.set_scene(name_)
	await process_frame
	await process_frame
	var vor := _stand()
	var k = Streu.bauen(main)
	var wo := "%s %s" % [name_, ort]
	ok(wo + ": angehängt", k != null)
	var erst := 0
	for jahr: String in ["fruehling", "sommer", "herbst", "winter"]:
		main.jahreszeiten.set_mode(jahr)
		main.scenes.rng.state = vor[4]
		k.merk = []
		k.neu()
		k.jetzt()
		var l: Array = k.merk
		var w := wo + " " + jahr
		ok("%s: %d Dinge" % [w, l.size()], l.size() > 150)
		var z := {"kopf": 0, "blick": 0, "weg": 0, "tuer": 0, "hindernis": 0, "schwebt": 0, "falsch": 0}
		for e: Array in l:
			var t: Transform3D = e[1]
			var p := Vector2(t.origin.x, t.origin.z)
			var d: float = p.distance_to(k._kopf())
			if d < 2.0:
				z["kopf"] += 1
			if float(e[2]) > 0.16 + 0.045 * d:
				z["blick"] += 1
			if absf(t.origin.y - float(k.orte.boden_y.call(p.x, p.y))) > (0.42 if e[0] in ["sommer", "tulpe", "aster", "fruehling", "duerr", "salat"] else 0.02):
				z["schwebt"] += 1
			if main.obj.has("door") and p.distance_to(Vector2(main.obj["door"].x, main.obj["door"].z)) < 0.9:
				z["tuer"] += 1
			if jahr == "winter" and e[0] in PFLANZEN:
				z["falsch"] += 1
			if jahr != "herbst" and jahr != "winter" and e[0] == "laub":
				z["falsch"] += 1
			if name_ == "ferienpark":
				var q: Vector3 = k.orte.fp.inv * Vector3(p.x, 0, p.y)
				for ln: Array in k.orte.fp.LANES:
					if absf(q.z - float(ln[0])) < 2.0 and q.x > float(ln[1]) and q.x < float(ln[2]):
						z["weg"] += 1
				if absf(q.x) < 1.3 and q.z > -140.0 and q.z < 112.0:
					z["weg"] += 1
			elif name_ == "garten" and absf(p.x) < 0.6 and p.y < -20.0 and p.y > -26.0 or absf(p.y + (31.0 if name_ == "garten" else 34.0)) < 2.5:
				z["weg"] += 1
			if Streu.ART.has(e[0]) and not e[0] in ["duerr", "fruehling"]:
				for o: Dictionary in main._ob_near(p):
					if float(main._ob_closest(o, p)[1]) < 0.0:
						z["hindernis"] += 1
						break
		for c: String in z:
			ok("%s: %s = %d" % [w, c, z[c]], z[c] == 0)
		var h := hash(l)
		k.merk = []
		k.neu()
		k.jetzt()
		ok(w + ": zweimal gleich", hash(k.merk) == h)
		if jahr == "sommer":
			erst = k.orte.fest.size()
	var nach := _stand()
	ok(wo + ": Hindernisse, Bäume, Zufall, Wärmebild, Boden unverändert", vor == nach)
	ok(wo + ": feste Dinge (%d)" % erst, erst > 40)
	var mats: Array = Netz.alle_mats()
	ok(wo + ": Schnee und Nässe angeschlossen", mats.all(func(x) -> bool: return main.ground_mats.has(x)))


func _schalter() -> void:
	main.set_scene("garten")
	await process_frame
	var k = Streu.bauen(main)
	k.jetzt()
	ok("Garten: alte Blütenkugeln gefunden (%d)" % k.orte.alte.size(), k.orte.alte.size() == 28)
	var e: Array = k.orte.alte
	ok("Kugeln unsichtbar", e.all(func(x: Array) -> bool: return (x[0] as MeshInstance3D).layers == 0))
	main.testrun.running = true
	k._t = 0.0
	k._process(0.01)
	ok("Testlauf: kleine Objekte weg, Kugeln da", not k.visible and e.all(func(x: Array) -> bool: return (x[0] as MeshInstance3D).layers == 1))
	main.testrun.running = false
	k._t = 0.0
	k._process(0.01)
	ok("danach wieder da", k.visible and e.all(func(x: Array) -> bool: return (x[0] as MeshInstance3D).layers == 0))
	OS.set_environment("MW_KLEINES", "alt")
	ok("MW_KLEINES=alt: nichts", Streu.bauen(main) == null)
	OS.set_environment("MW_KLEINES", "")
	Flora.modus = "alt"
	ok("--quality (Flora alt): nichts", Streu.bauen(main) == null)
	Flora.modus = ""
	main.set_scene("camping")
	await process_frame
	await process_frame
	ok("Szenenwechsel räumt auf", not is_instance_valid(k) and Netz.alle_mats().all(func(x) -> bool: return not main.ground_mats.has(x)))
	ok("andere Welten: nichts", Streu.bauen(main) == null)
	Quality.set_lite(true)
	main.fp_spot = "bungalow"
	main.set_scene("ferienpark")
	await process_frame
	var l = Streu.bauen(main)
	l.merk = []
	l.jetzt()
	ok("Lite: nur feste Dinge (%d)" % l.merk.size(), l.merk.size() > 10 and l.merk.all(func(x: Array) -> bool: return x[0] in ["erde", "topf", "sommer", "tulpe", "aster", "fruehling", "duerr", "salat"]))
	Quality.set_lite(false)


func _run() -> void:
	await process_frame
	main.control({"action": "set", "id": "auto", "value": false})
	main.set_grafik_mode("normal")
	_netze()
	await _welt("garten", "")
	await _welt("zuhause", "")
	for o: String in ["bungalow", "steg", "zelt"]:
		await _welt("ferienpark", o)
	await _schalter()
	print("%d ok, %d Fehler" % [n_ok, errs.size()])
	print("Kleines-Test OK" if errs.is_empty() else "SCRIPT ERROR: Kleines-Test: " + "; ".join(errs).left(600))
	quit(0 if errs.is_empty() else 1)
