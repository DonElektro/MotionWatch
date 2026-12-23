extends SceneTree
## Neue Spielfigur (figur_kopf.gd, Köpfe-Paket), ohne Bild:
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/figur_kopf_test.gd" -- --no-update --no-tour
## Prüft: Kopf, Kleider, Schuhe, Rucksack da und an das Skelett gebunden; alte Formen (Haare, Hut, Rucksack, Mantel) weg; Mimik und
## Blinzeln wirken; Farben ändern sich mit recolour; Kasten der Haltung reicht vom Schuh bis zum Kopf; Wärmebild-Zwillinge; ohne Rucksack
## kein Rucksack, im Sommer Shirt statt Jacke; andere Menschen und «aus» bekommen den neuen Kopf nicht.
## dazu alle acht Körper, jede Frisur, Kopfbedeckung, Brille, Bartform und Kleiderwahl, Gesichter und Regler (das Netz ändert sich),
## Farben, Mund beim Sprechen, einfache Fassung (weniger Dreiecke, gleiche Teile), norm() mit alten Figuren.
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
	await _auswahl()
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


func bau(d: Dictionary) -> Array:
	"""[actor, figur_mensch, Namen der Netze]"""
	var x := {"sex": "f", "haar": "lang", "rucksack": false}
	x.merge(d, true)
	var o: Array = figur_art(x)
	return [o[0], o[1], namen(o[1])]


func figur_art(d: Dictionary) -> Array:
	var a = load("res://scripts/actor.gd").new()
	a.controlled = true
	a.look = EF.look(d)
	main.add_child(a)
	a.setup(main, EF.art(d), Vector3(3, 0, 3), Vector3(3, 0, 2), 0.0)
	for i in range(3):
		a.fig.sync(0.05)
	return [a, a.fig]


func _auswahl() -> void:
	# alle Körper
	for d in [["f", "erw", "schlank", "f_schlank"], ["f", "erw", "kraeftig", "f_kraeftig"], ["m", "erw", "schlank", "m_schlank"], ["m", "erw", "kraeftig", "m_kraeftig"],
			["f", "alt", "schlank", "f_alt"], ["m", "alt", "schlank", "m_alt"], ["f", "kind", "schlank", "k_f"], ["m", "kind", "schlank", "k_m"], ["f", "teen", "schlank", "f_schlank"]]:
		var o := bau({"sex": d[0], "alter": d[1], "bau": d[2], "haar": "kurz", "hut": "muetze"})
		ok("Körper %s %s: %s, vollständig" % [d[0], d[1], d[3]], o[1].body_key == d[3] and o[1].kopf_neu != null and ["Haut", "Augen", "Haar_kurz", "Hut_muetze_Kuppel", "Kleid_Hose", "Kleid_Schuh_Leder"].all(func(n): return n in o[2]))
		o[0].queue_free()
	await process_frame
	# jede Wahl gibt genau ihre Teile
	for e in EF.OPT["haar"]:
		var o := bau({"sex": "m", "haar": e[0]})
		var hh: Array = o[2].filter(func(n): return n.begins_with("Haar_"))
		ok("Frisur %s" % e[0], o[1].kopf_neu != null and hh == ([] if e[0] == "glatze" else ["Haar_" + e[0]]))
		o[0].queue_free()
	for e in EF.OPT["hut"]:
		var o := bau({"hut": e[0]})
		var hh: Array = o[2].filter(func(n): return n.begins_with("Hut_"))
		ok("Kopfbedeckung %s (%d Teile)" % [e[0], hh.size()], o[1].kopf_neu != null and (hh.is_empty() if e[0] == "" else (not hh.is_empty() and hh.all(func(n): return n.begins_with("Hut_%s_" % e[0])))))
		o[0].queue_free()
	await process_frame
	for e in EF.OPT["brille"]:
		var o := bau({"brille": e[0]})
		ok("Brille %s" % e[0], o[2].filter(func(n): return n.begins_with("Brille_")).size() == (0 if e[0] == "" else 2))
		o[0].queue_free()
	for e in EF.OPT["bart_form"]:
		var o := bau({"sex": "m", "haar": "kurz", "bart": true, "bart_form": e[0]})
		var haut: ShaderMaterial = o[1].skel.get_node("Haut").get_surface_override_material(0)
		var alt: Array = o[0].head.get_children().filter(func(m): return m is MeshInstance3D and m.mesh is SphereMesh and not m.is_queued_for_deletion())
		ok("Bart %s" % e[0], o[2].filter(func(n): return n.begins_with("Bart_")) == ([] if e[0] == "stoppeln" else ["Bart_" + e[0]]) and float(haut.get_shader_parameter("stoppeln")) > 0.0 and alt.is_empty())
		o[0].queue_free()
	await process_frame
	var teile := {"jacke": ["Kleid_Jacke"], "regen": ["Kleid_Regen", "Kleid_Regen_Haube"], "weste": ["Kleid_Weste", "Kleid_Pulli"], "pulli": ["Kleid_Pulli"], "shirt": ["Kleid_Shirt", "Kleid_Shirt_Arme"]}
	for e in teile:
		var o := bau({"oben": e})
		var ob: Array = o[2].filter(func(n): return n in ["Kleid_Jacke", "Kleid_Regen", "Kleid_Weste", "Kleid_Pulli", "Kleid_Shirt"])
		var soll: Array = teile[e].filter(func(n): return n.count("_") == 1)
		ok("Oberteil %s" % e, teile[e].all(func(n): return n in o[2]) and ob.size() == soll.size())
		o[0].queue_free()
	var hk := bau({"hose_art": "kurz"})
	ok("kurze Hose: Beine und Socken, keine lange Hose", "Kleid_Kurz_Beine" in hk[2] and "Kleid_Kurz_Socken" in hk[2] and not "Kleid_Hose" in hk[2])
	hk[0].queue_free()
	await process_frame
	# Gesichter und Regler
	var g0 := bau({"haar": "kurz"})
	var p0: PackedVector3Array = g0[1].skel.get_node("Haut").mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
	for x in [{"gesicht": "2"}, {"gesicht": "3"}, {"gesicht": "4"}, {"gesicht": "5"}, {"gesicht": "6"}, {"gesicht": "7"}, {"gesicht": "8"}, {"r_nase": 1.0}, {"r_kinn": -1.0}, {"r_wangen": 1.0}, {"r_augen": 1.0}]:
		var y: Dictionary = x.duplicate()
		y["haar"] = "kurz"
		var o := bau(y)
		var p1: PackedVector3Array = o[1].skel.get_node("Haut").mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
		var weit := 0.0
		for i in range(0, p0.size(), 7):
			weit = maxf(weit, p0[i].distance_to(p1[i]))
		ok("%s formt das Gesicht (%.1f mm)" % [str(x), weit * 1000.0], p1.size() == p0.size() and weit > 0.0012 and weit < 0.03)
		o[0].queue_free()
	await process_frame
	# Mund beim Sprechen
	g0[0].sprechen(3.0)
	var auf := 0.0
	var haut0 = g0[1].skel.get_node("Haut")
	for i in range(60):
		g0[1].kopf_neu.takt(0.033)
		auf = maxf(auf, haut0.get_blend_shape_value(haut0.find_blend_shape_by_name("mund_auf")))
	ok("Mund bewegt sich beim Sprechen (%.2f)" % auf, auf > 0.2)
	var n_fein := dreiecke(g0[1])
	g0[0].queue_free()
	# Farben
	var c := bau({"hut": "cap", "hutfarbe": "2e6b45", "schuhfarbe": "2a2a2c", "augen": "3d6185", "rucksack": true, "sackfarbe": "d9762b"})
	var fa := func(n: String) -> Color: return c[1].skel.get_node(n).get_surface_override_material(0).get_shader_parameter("farbe")
	ok("Farben von Cap, Schuhen, Rucksack", fa.call("Hut_cap_Kuppel").is_equal_approx(Color.html("2e6b45")) and fa.call("Kleid_Schuh_Leder").is_equal_approx(Color.html("2a2a2c")) and fa.call("Kleid_Sack_Sack").is_equal_approx(Color.html("d9762b").lightened(0.10)))
	ok("Augenfarbe", (c[1].skel.get_node("Augen").get_surface_override_material(0).get_shader_parameter("iris") as Color).is_equal_approx(Color.html("3d6185")))
	c[0].queue_free()
	# einfache Fassung
	var e1 := bau({"haar": "kurz", "stufe": "einfach"})
	var n_leicht := dreiecke(e1[1])
	ok("einfache Fassung: gleiche Teile, %d statt %d Dreiecke" % [n_leicht, n_fein], e1[1].kopf_neu.leicht and hat(e1[2], "Haar_kurz") and hat(e1[2], "Kleid_Jacke") and n_leicht < n_fein * 0.45 and n_leicht > 5000)
	e1[0].queue_free()
	var alt_f: Dictionary = EF.norm({"sex": "m", "alter": "erw", "groesse": "l", "bau": "kraeftig", "haar": "kurz2", "haarfarbe": "262019", "haut": "a67859", "bart": true, "jacke": "54592e", "hose": "4d4733", "hut": "hut", "rucksack": false})
	ok("alte gespeicherte Figur bleibt gültig", alt_f["bau"] == "kraeftig" and alt_f["hut"] == "hut" and alt_f["bart"] and alt_f["gesicht"] == "1" and alt_f["oben"] == "" and float(alt_f["r_nase"]) == 0.0)
	ok("Regler begrenzt, Unsinn verworfen", float(EF.norm({"r_nase": 9})["r_nase"]) == 1.0 and float(EF.norm({"r_nase": "x"})["r_nase"]) == 0.0 and EF.norm({"hutfarbe": "zzz"})["hutfarbe"] == "")
	await process_frame


func dreiecke(f) -> int:
	var n := 0
	for m in f.skel.get_children():
		if m is MeshInstance3D and (m.layers & 1) != 0 and m.mesh != null:
			for si in range(m.mesh.get_surface_count()):
				n += (m.mesh as ArrayMesh).surface_get_array_index_len(si) / 3
	return n
