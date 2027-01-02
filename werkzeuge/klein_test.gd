extends SceneTree
## Test kleine Objekte (klein_streu.gd, klein_orte.gd, klein_netz.gd; Nr. haeuser-4), ohne Bild:
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/klein_test.gd" -- --no-update --no-inhalte
##   1. Netze: jede Art und Fassung baut, zweimal gleich, nie höher als angegeben, steht am Boden;
##      die feine Form, ganz gewandert, ist genau die grobe (kein Sprung)
##   2. Alle Welten der Liste (Ferienpark an drei Standorten), alle vier Jahreszeiten: Hindernisse, Höhen, tree_spots, Zufall der Szene und Wärmebild
##      unverändert; nichts um MoveEye, in seinem Blick, auf Wegen, in Türen oder in Hindernissen; nichts schwebt, nichts in Zelten, Vorzelten, Häusern, Fahrzeugen; zweimal gleich
##   3. Testlauf: unsichtbar, die alten Blütenkugeln wieder da; MW_KLEINES=alt, Flora «alt», Bergtal: nichts; Lite: nur feste Dinge; Aufräumen
## Ende: «Kleines-Test OK» oder «SCRIPT ERROR: Kleines-Test: …» (Exit-Code 0 / 1).

const Netz = preload("res://scripts/klein_netz.gd")
const Streu = preload("res://scripts/klein_streu.gd")
const Flora = preload("res://scripts/flora.gd")
const Quality = preload("res://scripts/quality.gd")
const STRASSE := {"garten": 31.0, "zuhause": 34.0, "camping": 29.0, "bauernhof": 38.0, "baustelle": 36.0, "stellplatz": 40.0, "velodieb": 26.0, "parkplatz": 32.0}
const PFLANZEN := ["strauch", "wiese", "gaense", "fruehling", "tulpe", "sommer", "aster", "farn", "halme", "nessel", "kraut", "salat", "topf", "kanne"]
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
	for a: String in Netz.ARTEN:
		for v in range(int(Netz.ARTEN[a][0])):
			var n: ArrayMesh = Netz.netz(a, v)
			tri += Netz.dreiecke(n)
	print("ZEIT alle Netze %.0f ms, %d Dreiecke" % [(Time.get_ticks_usec() - t0) / 1000.0, tri])
	for a: String in Netz.GROB:
		for v in range(int(Netz.ARTEN[a][0])):
			var f: ArrayMesh = Netz.netz(a, v)
			var g: ArrayMesh = Netz.grob(a, v)
			# kein Sprung: die feine Form, ganz gewandert, ist Dreieck für Dreieck die grobe; der Rest hat keine Fläche mehr
			var fa := f.surface_get_arrays(0)
			var ziel: PackedFloat32Array = fa[Mesh.ARRAY_CUSTOM0]
			var gv: PackedVector3Array = g.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
			var gc: PackedColorArray = g.surface_get_arrays(0)[Mesh.ARRAY_COLOR]
			var haupt: PackedByteArray = f.get_meta("haupt")
			var j := 0
			var gut: bool = ziel.size() == fa[Mesh.ARRAY_VERTEX].size() * 3
			for t in range(haupt.size()):
				var p := []
				for i in range(t * 3, t * 3 + 3):
					p.append(Vector3(ziel[i * 3], ziel[i * 3 + 1], ziel[i * 3 + 2]))
				if haupt[t] == 1:
					for i in range(3):
						gut = gut and j < gv.size() and (p[i] as Vector3).distance_to(gv[j]) < 0.0001 and gc[j] == fa[Mesh.ARRAY_COLOR][t * 3 + i]
						j += 1
				else:
					gut = gut and p[0] == p[1] and p[1] == p[2]
			ok("grob %s %d: %d statt %d Dreiecke, ohne Sprung" % [a, v, Netz.dreiecke(g), Netz.dreiecke(f)], gut and j == gv.size() and Netz.dreiecke(g) <= Netz.dreiecke(f) * 0.72)
	for a: String in Netz.ARTEN:
		for v in range(int(Netz.ARTEN[a][0])):
			var n: ArrayMesh = Netz.netz(a, v)
			var b := n.get_aabb()
			var gleich: bool = Netz._bauen(a, v).surface_get_arrays(0)[Mesh.ARRAY_VERTEX] == n.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
			ok("Netz %s %d: %d Dreiecke, %.2f bis %.2f m, zweimal gleich" % [a, v, Netz.dreiecke(n), b.position.y, b.end.y],
					gleich and b.end.y <= float(Netz.ARTEN[a][2]) + 0.03 and b.position.y < (0.04 if a == "gaense" else 0.03) and b.position.y > -0.5)


func _topf_bei(k, p: Vector3) -> Vector3:
	for e: Array in k.orte.fest:
		if e[0] == "topf" and (e[2] as Transform3D).origin.distance_to(p) < 0.5:
			return (e[2] as Transform3D).origin
	return Vector3.INF


func _daecher() -> Dictionary:
	"""alle Dreiecke aus Zeltstoff und Fahrzeug- / Hauswand, nach Feldern von 2 m: [a, b, c, Art]"""
	var out := {}
	for n: Node in main.scenes.root.find_children("*", "MeshInstance3D", true, false):
		var g := n as MeshInstance3D
		if g.layers != 2 or g.mesh == null or g.is_queued_for_deletion():
			continue
		var art := "zelt" if g.material_override == main.tmats.get("tent") else ("haus" if g.material_override == main.tmats.get("caravan") or g.material_override == main.tmats.get("car", 0) else "")
		if art == "":
			continue
		var f := g.mesh.get_faces()
		for i in range(0, f.size(), 3):
			var d := [g.global_transform * f[i], g.global_transform * f[i + 1], g.global_transform * f[i + 2], art]
			var r := Rect2(d[0].x, d[0].z, 0, 0).expand(Vector2(d[1].x, d[1].z)).expand(Vector2(d[2].x, d[2].z))
			if art == "haus" and absf((Vector2(d[1].x - d[0].x, d[1].z - d[0].z)).cross(Vector2(d[2].x - d[0].x, d[2].z - d[0].z))) < 0.3 * maxf(r.size.length(), 0.1):
				continue                                               # Fenstersims und andere Leisten sind kein Dach
			if r.get_area() < 0.01 or r.position.length() > 90.0:
				continue
			for x in range(floori(r.position.x / 2.0), floori(r.end.x / 2.0) + 1):
				for y in range(floori(r.position.y / 2.0), floori(r.end.y / 2.0) + 1):
					if not out.has(Vector2i(x, y)):
						out[Vector2i(x, y)] = []
					out[Vector2i(x, y)].append(d)
	return out


func _darueber(raeume: Array, daecher: Dictionary, p: Vector3) -> String:
	for h: Node3D in raeume:
		var q: Vector3 = h.global_transform.affine_inverse() * p
		if (h.plan["raum"] as Rect2).has_point(Vector2(q.x, q.z)):
			return "im Haus"
	for d: Array in daecher.get(Vector2i(floori(p.x / 2.0), floori(p.z / 2.0)), []):
		var t: Variant = Geometry3D.ray_intersects_triangle(p + Vector3(0.003, 0.0, 0.007), Vector3.UP, d[0], d[1], d[2])
		if t != null and (t as Vector3).y - p.y > 0.1 and (t as Vector3).y - p.y < (6.0 if d[3] == "zelt" else 2.2):
			return "unter %s bei %s, %.1f m hoch" % [d[3], p.snapped(Vector3.ONE * 0.1), (t as Vector3).y - p.y]
	return ""


func _welt(name_: String, ort: String, arten: Array = []) -> void:
	"""ohne die Zeile in main.gd bauen, dann von Hand anhängen: so sieht man, dass sich sonst nichts ändert"""
	if name_ == "ferienpark":
		main.fp_spot = ort
	elif ort != "":
		main.szene_spot = "%s=%s" % [name_, ort]
	OS.set_environment("MW_KLEINES", "alt")
	main.set_scene(name_)
	OS.set_environment("MW_KLEINES", "")
	await process_frame
	await process_frame
	var vor := _stand()
	var k = Streu.bauen(main)
	var wo := "%s %s" % [name_, ort]
	ok(wo + ": angehängt", k != null)
	if "--gegenprobe" in OS.get_cmdline_user_args():               # ohne die Sperre: der Test muss Funde melden
		k.orte._netze.clear()
		k.orte._raeume.clear()
	var erst := 0
	var daecher: Dictionary = _daecher()
	var raeume: Array = main.scenes.root.find_children("begehbar", "", true, false)
	var gesehen := {}
	for jahr: String in ["fruehling", "sommer", "herbst", "winter"]:
		main.jahreszeiten.set_mode(jahr)
		main.scenes.rng.state = vor[4]
		k.merk = []
		k.neu()
		k.jetzt()
		var l: Array = k.merk
		var w := wo + " " + jahr
		ok("%s: %d Dinge" % [w, l.size()], l.size() > (150 if arten.is_empty() else 60))
		var z := {"kopf": 0, "blick": 0, "weg": 0, "tuer": 0, "hindernis": 0, "schwebt": 0, "falsch": 0, "strauch": 0, "drinnen": 0}
		var wer := {}
		for e: Array in l:
			var t: Transform3D = e[1]
			var p := Vector2(t.origin.x, t.origin.z)
			var d: float = p.distance_to(k._kopf())
			gesehen[e[0]] = true
			if e[0] in ["strauch", "reisig"] and (k._vor_moveeye(p, k._kopf()) or float(e[2]) > 0.6):
				z["strauch"] += 1
			if d < 2.0:
				z["kopf"] += 1
			if float(e[2]) > 0.16 + 0.045 * d and not (d > 5.0 and t.origin.distance_to(_topf_bei(k, t.origin)) < 0.5):
				z["blick"] += 1
			if absf(t.origin.y - float(k.orte.boden_y.call(p.x, p.y))) > (0.42 if e[0] in ["sommer", "tulpe", "aster", "fruehling", "duerr", "salat"] else 0.02):
				z["schwebt"] += 1
			if main.obj.has("door") and p.distance_to(Vector2(main.obj["door"].x, main.obj["door"].z)) < 0.9:
				z["tuer"] += 1
			if jahr == "winter" and e[0] in PFLANZEN:
				z["falsch"] += 1
			if jahr != "herbst" and jahr != "winter" and e[0] == "laub":
				z["falsch"] += 1
			if k.orte.k != null:                                     # kompakte Orte: Wege und Bach aus ihren eigenen Regeln
				var q2: Vector3 = k.orte.k.inv * Vector3(p.x, 0, p.y)
				if k.orte.k.inside(q2.x, q2.z) and (k.orte.k._on_way(q2.x, q2.z, 0.0) or (k.orte.k.creek_dist(q2.x, q2.z) < 0.8 and e[0] != "schilf")):
					z["weg"] += 1
					wer[e[0]] = str(q2)
			elif name_ == "ferienpark":
				var q: Vector3 = k.orte.fp.inv * Vector3(p.x, 0, p.y)
				for ln: Array in k.orte.fp.LANES:
					if absf(q.z - float(ln[0])) < 2.0 and q.x > float(ln[1]) and q.x < float(ln[2]):
						z["weg"] += 1
				if absf(q.x) < 1.3 and q.z > -140.0 and q.z < 112.0:
					z["weg"] += 1
			elif name_ == "garten" and absf(p.x) < 0.6 and p.y < -20.0 and p.y > -26.0 or (name_ in STRASSE and absf(p.y + float(STRASSE[name_])) < 2.5 and absf(p.x) < 30.0):
				z["weg"] += 1
			if Streu.ART.has(e[0]) and not e[0] in ["duerr", "fruehling", "kiste", "holzstapel"]:
				for o: Dictionary in main._ob_near(p):
					if float(main._ob_closest(o, p)[1]) < 0.0:
						z["hindernis"] += 1
						break
		for e: Array in l:                                          # Gegenprobe ohne das Raster von klein_orte.gd: liegt ein Dach darüber?
			var da: String = _darueber(raeume, daecher, (e[1] as Transform3D).origin)
			if da != "":
				z["drinnen"] += 1
				wer[e[0]] = da
		for c: String in z:
			ok("%s: %s = %d%s" % [w, c, z[c], "" if z[c] == 0 or wer.is_empty() else " " + str(wer)], z[c] == 0)
		var h := hash(l)
		k.merk = []
		k.neu()
		k.jetzt()
		ok(w + ": zweimal gleich", hash(k.merk) == h)
		if jahr == "sommer":
			erst = k.orte.fest.size()
	var nach := _stand()
	ok(wo + ": Hindernisse, Bäume, Zufall, Wärmebild, Boden unverändert", vor == nach)
	for a: String in arten:
		ok("%s: %s ist da" % [wo, a], gesehen.has(a))
	if arten.is_empty():
		ok(wo + ": feste Dinge (%d)" % erst, erst > 40)
	var mats: Array = Netz.alle_mats()
	ok(wo + ": Schnee und Nässe angeschlossen", mats.all(func(x) -> bool: return main.ground_mats.has(x)))


func _schalter() -> void:
	main.set_scene("garten")
	await process_frame
	await process_frame
	var k = main.scenes.root.get_node_or_null("kleines")
	ok("main.gd hängt die kleinen Objekte selbst an", k != null)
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
	# Gruppe «meadow»: Gras und Blumen ja, Beete, Steine und Laub nein; der Schalter gilt auch für Felder, die später entstehen
	var gras := []
	var rest := []
	for l: Array in k.felder.values():
		for g: MultiMeshInstance3D in l:
			(gras if g.is_in_group("meadow") else rest).append(g)
	ok("Gras und Blumen in «meadow» (%d von %d)" % [gras.size(), gras.size() + rest.size()], gras.size() > 20 and gras.all(func(g) -> bool: return g.get_meta("art") in Streu.GRAS) \
			and rest.all(func(g) -> bool: return not g.get_meta("art") in Streu.GRAS or g.get_meta("art") in ["duerr", "fruehling"]))
	main.set_meadow(false)
	ok("Schalter aus: Gras weg, Beete da", gras.all(func(g) -> bool: return not g.visible) and rest.all(func(g) -> bool: return g.visible))
	k.neu()
	k.jetzt()
	var aus: Array = k.find_children("*", "MultiMeshInstance3D", false, false).filter(func(g) -> bool: return not g.is_queued_for_deletion() and g.is_in_group("meadow"))
	ok("auch neue Felder bleiben aus", aus.size() > 20 and aus.all(func(g) -> bool: return not g.visible))
	main.set_meadow(true)
	ok("Schalter an: wieder da", aus.all(func(g) -> bool: return g.visible))
	if main.get("boden_frei") != null:                              # Nr. sim-86: ein Zelt, das später dazukommt
		var wo := Vector3.ZERO
		for g: MultiMeshInstance3D in aus:
			if g.visibility_range_begin == 0.0 and g.global_position.length() > 6.0:
				wo = g.global_position
				break
		main.add_obstacle_box(wo, 6.0, 6.0, 0.0)
		main.set_obstacle_boden(true)
		main.gras_frei()
		var weg := 0
		for g: Node in k.get_children():
			if g is MultiMeshInstance3D and not g.is_queued_for_deletion():
				weg += (g.multimesh.get_meta("frei_weg", {}) as Dictionary).size()
		ok("unter einem neuen Zelt verschwinden sie (%d)" % weg, weg > 0)
		k.neu()
		k.jetzt()
	else:
		print("  (boden_frei.gd fehlt in diesem Stand)")
	# die Ansicht springt weit weg, während ein Feld erst halb gebaut ist
	k._job = k._anfang(Vector2i(0, 0))
	var weit := Camera3D.new()
	main.add_child(weit)
	weit.global_position = Vector3(400, 2, 400)
	k.focus_cam = weit
	k._mitte = Vector2.INF
	k._suchen()
	ok("das Feld im Bau bleibt", k.felder.has(Vector2i(0, 0)))
	k.jetzt()
	k.focus_cam = null
	weit.queue_free()
	k.jetzt()
	OS.set_environment("MW_KLEINES", "alt")
	ok("MW_KLEINES=alt: nichts", Streu.bauen(main) == null)
	OS.set_environment("MW_KLEINES", "")
	Flora.modus = "alt"
	ok("--quality (Flora alt): nichts", Streu.bauen(main) == null)
	Flora.modus = ""
	main.set_scene("tarnen")
	await process_frame
	await process_frame
	ok("Szenenwechsel räumt auf", not is_instance_valid(k) and Netz.alle_mats().all(func(x) -> bool: return not main.ground_mats.has(x)))
	for w: String in ["tarnen", "parcours", "verstecken", "schlafzimmer", "ort", "vorlage", "bergtal"]:
		main.scene = w
		ok(w + ": nichts", not Streu.an(main))
	main.set_scene("garten")
	main.set_scene("ferienpark")
	await process_frame
	await process_frame
	ok("zweimal gewechselt: Schnee und Nässe bleiben angeschlossen", Netz.alle_mats().all(func(x) -> bool: return main.ground_mats.has(x)))
	Quality.set_lite(true)
	main.fp_spot = "bungalow"
	main.set_scene("ferienpark")
	await process_frame
	var l = main.scenes.root.get_node("kleines")
	l.neu()
	l.merk = []
	l.jetzt()
	ok("Lite: nur feste Dinge (%d)" % l.merk.size(), l.merk.size() > 10 and l.merk.all(func(x: Array) -> bool: return x[0] in ["erde", "topf", "sommer", "tulpe", "aster", "fruehling", "duerr", "salat"]))
	Quality.set_lite(false)


func _run() -> void:
	await process_frame
	main.control({"action": "set", "id": "auto", "value": false})
	main.set_grafik_mode("normal")
	_netze()
	var nur := OS.get_cmdline_user_args().find("--nur")
	if nur >= 0 and OS.get_cmdline_user_args()[nur + 1] == "schalter":
		await _schalter()
		print("%d ok, %d Fehler" % [n_ok, errs.size()])
		quit(0 if errs.is_empty() else 1)
		return
	if nur >= 0:
		await _welt(OS.get_cmdline_user_args()[nur + 1], "", ["kraut"])
		print("%d ok, %d Fehler" % [n_ok, errs.size()])
		quit(0 if errs.is_empty() else 1)
		return
	await _welt("garten", "")
	await _welt("zuhause", "")
	for o: String in ["bungalow", "steg", "zelt"]:
		await _welt("ferienpark", o)
	for w: Array in [["camping", "", ["kiesel", "zapfen", "randstein", "gaense"]], ["camping_voll", "", ["randstein", "zapfen"]], ["stellplatz", "", ["randstein", "strauch"]],
			["velodieb", "", ["randstein"]], ["parkplatz", "", []], ["lustig", "", []], ["seeufer", "", ["schilf", "treibholz", "rund"]], ["wald", "", ["farn", "pilz", "strunk", "aeste", "streu"]],
			["wild", "", ["farn", "halme"]], ["pfadilager", "bach", ["farn", "pilz", "strunk", "aeste"]], ["bauernhof", "", ["heu", "nessel", "kiste"]],
			["hofladen", "hofladen", ["heu", "nessel", "kiste"]], ["bergdorf", "platz", ["topf", "sommer", "wiese", "holzstapel"]], ["festival", "food", ["becher", "kraut"]],
			["festival", "zeltstadt", ["becher"]], ["baustelle", "", ["brett", "kiesel", "kraut"]]]:
		await _welt(w[0], w[1], w[2] if not (w[2] as Array).is_empty() else ["kraut"])
	await _schalter()
	print("%d ok, %d Fehler" % [n_ok, errs.size()])
	print("Kleines-Test OK" if errs.is_empty() else "SCRIPT ERROR: Kleines-Test: " + "; ".join(errs).left(600))
	quit(0 if errs.is_empty() else 1)
