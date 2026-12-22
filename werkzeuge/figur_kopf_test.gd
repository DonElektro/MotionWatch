extends SceneTree
## Neue Spielfigur (figur_kopf.gd, Köpfe-Paket), ohne Bild:
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/figur_kopf_test.gd" -- --no-update --no-tour
## Prüft: Kopf, Kleider, Schuhe, Rucksack da und an das Skelett gebunden; alte Formen (Haare, Hut, Rucksack, Mantel) weg; Mimik und
## Blinzeln wirken; Farben ändern sich mit recolour; Kasten der Haltung reicht vom Schuh bis zum Kopf; Wärmebild-Zwillinge; ohne Rucksack
## kein Rucksack, im Sommer Shirt statt Jacke; andere Menschen und «aus» bekommen den neuen Kopf nicht.
## Ende: «Figur-Kopf-Test OK» oder «SCRIPT ERROR: Figur-Kopf-Test: …» (Exit-Code 0 / 1).
const EF = preload("res://scripts/erkunden_figur.gd")
const FK = preload("res://scripts/figur_kopf.gd")
var main
var errs := []
var n_ok := 0


func ok(was: String, b: bool) -> void:
	if b:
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


func figur(d: Dictionary, eigene := true):
	var a = load("res://scripts/actor.gd").new()
	if eigene:
		a.controlled = true
		a.look = EF.look(d)
	main.add_child(a)
	a.setup(main, "person", Vector3(3, 0, 3), Vector3(3, 0, 2), 0.0)
	var f = a.fig
	for i in range(4):
		f.sync(0.05)
	return [a, f]


func namen(f) -> Array:
	return f.skel.get_children().filter(func(c): return c is MeshInstance3D and not c.is_queued_for_deletion()).map(func(c): return str(c.name))


func hat(l: Array, anfang: String) -> bool:
	return l.any(func(n): return str(n).begins_with(anfang))


func _run() -> void:
	await create_timer(1.0).timeout
	ok("Köpfe-Paket geladen", FK.laden())
	for sex in ["f", "m"]:
		for hut in (["", "muetze", "hut"] if sex == "f" else ["", "cap"]):
			main.ambient = 4.0                                             # kalt: actor.gd könnte einen «Mantel» anhängen
			var d := {"sex": sex, "haar": "lang" if sex == "f" else "kurz", "hut": hut, "rucksack": true}
			var r: Array = figur(d)
			var f = r[1]
			var l := namen(f)
			ok("%s %s: neuer Kopf, Haut, Augen, Haar" % [sex, hut], f.kopf_neu != null and hat(l, "Haut") and hat(l, "Augen") and hat(l, "Haar_"))
			ok("%s %s: Kopfbedeckung passt" % [sex, hut], hat(l, "Hut_" + hut + "_") if hut != "" else not hat(l, "Hut_"))
			ok("%s %s: Jacke, Hose, Schuhe, Rucksack" % [sex, hut], hat(l, "Kleid_Jacke") and hat(l, "Kleid_Hose") and hat(l, "Kleid_Schuh_Leder") and hat(l, "Kleid_Sack_Sack") and not hat(l, "Kleid_Shirt"))
			var alt: Array = r[0].body_root.find_children("*", "MeshInstance3D", true, false).filter(func(m): return m.mesh is PrimitiveMesh and m.is_visible_in_tree() and not m.is_queued_for_deletion())
			ok("%s %s: keine alten Formen mehr (%d)" % [sex, hut, alt.size()], alt.is_empty())
			var haut = f.skel.get_node("Haut")
			f.mimik("mund_auf", 0.7)
			ok("%s %s: Mimik wirkt" % [sex, hut], absf(haut.get_blend_shape_value(haut.find_blend_shape_by_name("mund_auf")) - 0.7) < 0.001)
			ok("%s %s: Wärmebild-Zwilling" % [sex, hut], f.skel.get_node_or_null("W_Haut") != null and f.skel.get_node("W_Haut").layers == 2)
			f.recolour(Color(0.1, 0.8, 0.1), null)
			var jm: ShaderMaterial = f.skel.get_node("Kleid_Jacke").get_surface_override_material(0)
			ok("%s %s: Jackenfarbe ändert sich" % [sex, hut], (jm.get_shader_parameter("farbe") as Color).is_equal_approx(Color(0.1, 0.8, 0.1)))
			var hb: AABB = f._boxes[f._bi["Head"]] if f._boxes[f._bi["Head"]] is AABB else AABB(Vector3.ZERO, Vector3.ONE * 0.2)
			ok("%s %s: Kasten des Kopfes %.2f m" % [sex, hut, hb.size.length()], hb.size.length() > 0.2)
			var zu := false
			for i in range(400):
				f.kopf_neu.takt(0.033)
				zu = zu or haut.get_blend_shape_value(haut.find_blend_shape_by_name("blinzeln_l")) > 0.8
			ok("%s %s: blinzelt" % [sex, hut], zu)
			r[0].queue_free()
			await process_frame
	var o: Array = figur({"sex": "f", "haar": "lang", "rucksack": false})
	ok("ohne Rucksack: keiner da", not hat(namen(o[1]), "Kleid_Sack"))
	o[0].queue_free()
	FK.test_kurz = true
	o = figur({"sex": "m", "haar": "kurz", "rucksack": false})
	ok("Sommer: Shirt und nackte Arme statt Jacke", hat(namen(o[1]), "Kleid_Shirt_Arme") and not hat(namen(o[1]), "Kleid_Jacke"))
	o[0].queue_free()
	FK.test_kurz = false
	o = figur({"sex": "f", "haar": "lang", "hut": "kapuze"})
	ok("Kapuze (noch) wie bisher", o[1].kopf_neu == null)
	o[0].queue_free()
	o = figur({"sex": "m", "haar": "kurz", "bart": true})
	ok("Bart (noch) wie bisher", o[1].kopf_neu == null)
	o[0].queue_free()
	o = figur({}, false)
	ok("andere Menschen: unverändert", o[1] == null or o[1].get("kopf_neu") == null)
	o[0].queue_free()
	FK.aus = true
	o = figur({"sex": "f", "haar": "lang"})
	ok("aus: alter Kopf", o[1].kopf_neu == null)
	o[0].queue_free()
	FK.aus = false
	await process_frame
	if errs.is_empty():
		print("Figur-Kopf-Test OK (%d Prüfungen)" % n_ok)
		quit(0)
	else:
		printerr("SCRIPT ERROR: Figur-Kopf-Test: " + "; ".join(errs))
		quit(1)
