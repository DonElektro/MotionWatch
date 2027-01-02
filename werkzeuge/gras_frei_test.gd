extends SceneTree
## Test «Kein Gras unter Dingen mit Boden» und «Versionsnummer auf dem Startbild» (Nr. sim-86): boden_frei.gd, gamen_start.gd.
##   cd simulator3d && HOME=<test-home> xvfb-run -a <godot> --rendering-driver opengl3 --audio-driver Dummy --fixed-fps 60 --path . -s "$PWD/../werkzeuge/gras_frei_test.gd" -- --no-update --no-tour
## Ohne Bildschirm (--headless, so auf GitHub) merkt sich Godot die Halme nicht: dann zählen nur die Flächen («boden_frei.drin»), mit xvfb
## dazu die Halme selbst.
## CI: --fixed-fps 60
## Prüft in mehreren Szenen: kein Büschel und keine Blume auf dem Boden von Zelt, Wohnwagen, Hütte; rundherum wächst es weiter, und es
## sind gleich viele Halme wie vorher (gleicher Zufall); unter Tisch und Hochsitz bleibt das Gras. Ein Zelt, das man später hinstellt, und das
## Camp beim Erkunden: aufgestellt = frei, eingepackt oder verschoben = das Gras ist genau wieder da. Startbild: «Sim X.Y.Z» klein unten
## rechts, ganz im Bild, über keinem anderen Text (Handy hoch / quer, iPad, PC). GRAS_BILD=<ordner> (xvfb): Bilder, GRAS_NUR=szenen|camp|start: nur ein Teil.
## Ende: «Gras-Frei-Test OK» oder «SCRIPT ERROR: Gras-Frei-Test: …».

var main
var errs := []
var n_ok := 0
var dumm := DisplayServer.get_name() == "headless"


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


func bilder(n := 8) -> void:
	for i in n:
		await process_frame


func halme() -> Array:
	"""[Vector3, …] der sichtbaren Büschel und Blumen"""
	var out := []
	for mi in get_nodes_in_group("meadow") + get_nodes_in_group("halme_frei"):
		if mi.is_queued_for_deletion():
			continue
		for i in range(mi.multimesh.instance_count):
			var t: Transform3D = mi.multimesh.get_instance_transform(i)
			if t.basis.y.length() > 0.01 and t.origin.y > -20.0:
				out.append(mi.global_transform * t.origin)
	return out


func zahl(h: Array, xf: Transform3D, lo: Vector2, hi: Vector2) -> int:
	"""wie viele im Rechteck lo … hi (im Rahmen des Dings)"""
	var inv := xf.affine_inverse()
	var n := 0
	for p in h:
		var q: Vector3 = inv * p
		if q.x > lo.x and q.x < hi.x and q.z > lo.y and q.z < hi.y:
			n += 1
	return n


func in_boden(h: Array, xf: Transform3D, b: float, t: float) -> int:
	return zahl(h, xf, Vector2(-b, -t) / 2.0, Vector2(b, t) / 2.0)


func flaeche(was: String, xf: Transform3D, b: float, t: float, soll: bool) -> void:
	"""Punkte im Boden des Dings: dort darf nichts wachsen (soll) / dort wächst es (nicht soll)"""
	var n := 0
	for i in 5:
		for j in 5:
			if main.boden_frei.drin(xf * Vector3((i / 4.0 - 0.5) * b * 0.96, 0, (j / 4.0 - 0.5) * t * 0.96)):
				n += 1
	ok("%s (%d von 25 Punkten)" % [was, n], n == 25 if soll else n == 0)


func szene(s: String) -> void:
	main.set_scene(s)
	await bilder(12)


func platz_mit_gras(h: Array) -> Vector3:
	"""wo am meisten wächst und nichts steht"""
	var best := Vector3.ZERO
	var bn := -1
	for i in range(0, h.size(), 7):
		var p: Vector3 = h[i]
		var q := Vector2(p.x, p.z)
		if q.length() < 7.0 or q.length() > 32.0:
			continue
		var frei := true
		for o in main._ob_near(q):
			frei = frei and float(main._ob_closest(o, q)[1]) > 2.5
		if not frei:
			continue
		var n := in_boden(h, Transform3D(Basis(), Vector3(p.x, 0, p.z)), 2.4, 2.2)
		if n > bn:
			bn = n
			best = Vector3(p.x, 0, p.z)
	return best


func _szenen() -> void:
	for s in ["camping", "camping_voll", "tarnen"]:
		await szene(s)
		var zelt: Node3D = main.test_props.get("Zelt")
		if zelt != null:
			flaeche("%s: Boden des Zelts" % s, zelt.global_transform, 2.6, 2.24, true)
			var neben := 0                                # (an einer Seite darf etwas anderes stehen)
			for v in [Vector3(1.9, 0, 0), Vector3(-1.9, 0, 0), Vector3(0, 0, -1.8), Vector3(0, 0, 1.8)]:
				neben += 0 if main.boden_frei.drin(zelt.global_transform * v) else 1
			ok("%s: neben dem Zelt wächst es (%d von 4 Seiten)" % [s, neben], neben >= 3)
		if dumm:
			continue
		var h := halme()
		ok("%s: es wächst Gras (%d)" % [s, h.size()], h.size() > 500)
		var tn: Node3D = main.test_props.get("Zelt")
		if tn != null:
			ok("%s: im Zelt wächst nichts" % s, in_boden(h, tn.global_transform, 2.6, 2.3) == 0)
			var rund := zahl(h, tn.global_transform, Vector2(-3, -3), Vector2(3, 3))
			ok("%s: rund ums Zelt wächst es (%d)" % [s, rund], rund > 0)
		for o in main.obstacles:
			if o.has("h") and (o["h"] as Vector2).is_equal_approx(Vector2(3.3, 1.25)):     # der Wohnwagen
				var xf := Transform3D(o["b"], Vector3(o["c"].x, 0, o["c"].y))
				ok("%s: unter dem Wohnwagen wächst nichts" % s, in_boden(h, xf, 6.4, 2.3) == 0)
	await szene("wild")                                       # Hochsitz auf Beinen: das Gras darunter bleibt
	for o in main.obstacles:
		if o.has("h") and o.get("boden", true) == false:
			ok("Wildbeobachtung: unter dem Hochsitz darf es wachsen", not main.boden_frei.drin(Vector3(o["c"].x, 0, o["c"].y)))
	if dumm:
		return
	var unter := 0
	for o in main.obstacles:
		if o.has("h") and o.get("boden", true) == false:
			unter += in_boden(halme(), Transform3D(o["b"], Vector3(o["c"].x, 0, o["c"].y)), 2.0, 2.4)
	ok("Wildbeobachtung: unter dem Hochsitz wächst es weiter (%d)" % unter, unter > 0)


func _hinstellen() -> void:
	await szene("camping")
	if dumm:
		var q := Transform3D(Basis(), Vector3(-9, 0, 6))
		main.zwilling.clear_items()
		await bilder(12)
		flaeche("vor dem Hinstellen", q, 2.6, 2.3, false)
		main.zwilling.add_item("tent", -9.0, 6.0, 0.0)
		flaeche("ein Zelt hingestellt", q, 2.6, 2.3, true)
		main.zwilling.clear_items()
		await bilder(12)
		flaeche("das Zelt ist weg", q, 2.6, 2.3, false)
		return
	main.zwilling.clear_items()
	await bilder(12)
	var h := halme()
	var p := platz_mit_gras(h)
	var xf := Transform3D(Basis(), p)
	var vor := in_boden(h, xf, 2.6, 2.4)
	ok("vorher wächst dort Gras (%d)" % vor, vor > 3)
	main.zwilling.add_item("tent", p.x, p.z, 0.0)
	ok("ein Zelt hingestellt: darin wächst nichts", in_boden(halme(), xf, 2.6, 2.4) == 0)
	main.zwilling.clear_items()
	await bilder(12)
	ok("das Zelt ist weg: das Gras ist wieder da", in_boden(halme(), xf, 2.6, 2.4) == vor)


func _camp(s: String) -> void:
	"""das Zelt beim Erkunden: aufstellen, verschieben, einpacken (boden_frei.camp wie aus erkunden_camp.gd)"""
	if s == "bergtal":
		main.bt_season = "sommer"
		main.bt_spot = "huette"
		main._set_quality("medium")
	await szene(s)
	await bilder(60)                                         # im Bergtal wächst es Feld um Feld
	main.boden_frei.camp([])
	if dumm:
		var q := Transform3D(Basis(Vector3.UP, 0.4), Vector3(-9, 0, 6))
		main.boden_frei.camp([{"id": "einmannzelt", "x": -9.0, "z": 6.0, "yaw": 0.4}])
		flaeche("%s, Camp: Einmannzelt" % s, q, 0.9, 2.3, true)
		main.boden_frei.camp([{"id": "einmannzelt", "x": -3.0, "z": 9.0, "yaw": 0.4}])
		flaeche("%s, Camp: verschoben" % s, q, 0.9, 2.3, false)
		main._build_scene()
		flaeche("%s, Camp: Szene neu gebaut, es steht noch" % s, Transform3D(Basis(Vector3.UP, 0.4), Vector3(-3, 0, 9)), 0.9, 2.3, true)
		main.boden_frei.camp([])
		flaeche("%s, Camp: eingepackt" % s, Transform3D(Basis(Vector3.UP, 0.4), Vector3(-3, 0, 9)), 0.9, 2.3, false)
		return
	if s == "bergtal":
		ok("Bergtal: das Gras rund um die Figur ist dabei (%d Felder)" % get_nodes_in_group("halme_frei").size(), not get_nodes_in_group("halme_frei").is_empty())
	var h := halme()
	var a := platz_mit_gras(h)
	var xa := Transform3D(Basis(Vector3.UP, 0.4), a)
	var va := in_boden(h, xa, 1.6, 1.6)
	ok("%s, Camp: am Platz wächst Gras (%d)" % [s, va], va > 1)
	main.boden_frei.camp([{"id": "kuppelzelt", "x": a.x, "z": a.z, "yaw": 0.4}])
	ok("%s, Camp: Kuppelzelt steht, darin wächst nichts" % s, in_boden(halme(), xa, 1.6, 1.6) == 0)
	main.boden_frei.camp([{"id": "kuppelzelt", "x": a.x + 6.0, "z": a.z, "yaw": 0.4}, {"id": "stuhl", "x": a.x, "z": a.z, "yaw": 0.0}])
	ok("%s, Camp: verschoben, am alten Platz wächst es wieder" % s, in_boden(halme(), xa, 1.6, 1.6) == va)
	ok("%s, Camp: am neuen Platz nicht mehr" % s, in_boden(halme(), Transform3D(Basis(Vector3.UP, 0.4), a + Vector3(6, 0, 0)), 1.6, 1.6) == 0)
	main.boden_frei.camp([])
	var h2 := halme()
	var gleich := h2.size() == h.size()
	for i in range(mini(h.size(), h2.size())):
		gleich = gleich and (h[i] as Vector3).is_equal_approx(h2[i])
	ok("%s, Camp: eingepackt, alles genau wie vorher" % s, gleich)


func _startbild() -> void:
	await szene("camping")
	main.show_panel(true)
	for g in [Vector2i(390, 844), Vector2i(844, 390), Vector2i(820, 1180), Vector2i(1280, 720), Vector2i(1920, 1080)]:
		root.size = g
		await bilder(20)
		if main.find_child("Startbild", true, false) == null and root.find_children("Startbild", "Control", true, false).is_empty():
			main.gamen.startbild()
		await bilder(20)
		var bild = main.find_child("Startbild", true, false)
		if bild == null:
			for x in root.find_children("Startbild", "Control", true, false):
				bild = x
		var nr: Label = bild.get_node_or_null("version") if bild != null else null
		ok("%s: Versionsnummer da" % g, nr != null and nr.text == "Sim " + str(main.VERSION))
		if nr == null:
			continue
		var r := nr.get_global_rect()
		var ganz: Rect2 = bild.get_global_rect()
		ok("%s: ganz im Bild, unten rechts" % g, ganz.encloses(r) and r.end.x > ganz.end.x - 20.0 and r.end.y > ganz.end.y - 20.0)
		ok("%s: eine Zeile, klein (%d × %d)" % [g, r.size.x, r.size.y], r.size.y < 24.0 and r.size.x > 40.0 and r.size.x < 120.0)
		var frei := true
		for l in bild.find_children("*", "Label", true, false):
			if l != nr and l.is_visible_in_tree() and l.text != "":
				frei = frei and not (l.get_global_rect() as Rect2).intersects(r)
		for k in bild.find_children("*", "PanelContainer", true, false):
			frei = frei and not (k.get_global_rect() as Rect2).intersects(r)
		ok("%s: über keinem anderen Text" % g, frei)
		if OS.get_environment("GRAS_BILD") != "":
			await bilder(30)
			root.get_texture().get_image().save_png("%s/start_%dx%d.png" % [OS.get_environment("GRAS_BILD"), g.x, g.y])


func _run() -> void:
	await bilder(40)
	main.eco_idle = false
	main.news_popup = false
	RenderingServer.render_loop_enabled = false              # (mit Bildschirm: nichts zeichnen, nur rechnen; braucht --fixed-fps)
	var nur := OS.get_environment("GRAS_NUR")                # szenen | camp | start (zum Probieren)
	if nur in ["", "szenen"]:
		await _szenen()
		await _hinstellen()
	if nur in ["", "camp"]:
		await _camp("camping")
		await _camp("bergtal")
	RenderingServer.render_loop_enabled = true
	if nur in ["", "start"]:
		await _startbild()
	if errs.is_empty():
		print("Gras-Frei-Test OK (%d Prüfungen)" % n_ok)
		quit(0)
	else:
		for e in errs:
			printerr("SCRIPT ERROR: Gras-Frei-Test: ", e)
		quit(1)
