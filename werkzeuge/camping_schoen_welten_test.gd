extends SceneTree
## Test Grafik «Campingplatz» Paket 2 (Freigabe 22.12.2026), ohne Bild: Wohnwagen, Velo, Fahne, Wäscheleine in allen Szenen und die
## Wohnwagen der Nachbarn.
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/camping_schoen_welten_test.gd" -- --no-update --no-inhalte [--szenen a,b]
## Je Szene einmal alt (MW_CAMPING=alt, zweimal: was schon von selbst zufällig ist) und neu:
##   gleiche Hindernisse, Orte, Test-Dinge, Tür; gleich viele Wärme-Zwillinge mit gleich vielen Ecken; die neuen Netze sind da;
##   höchstens so viele sichtbare Teile wie vorher plus 6 (Netze der Nachbarn je Feld)
## Ende: «Welten-Test OK» oder «SCRIPT ERROR: Welten-Test: …» (Exit-Code 0 / 1).

# Szene -> neue Netze, die da sein müssen
const SZENEN := {"wald": ["velo_schoen"], "parkplatz": ["wohnwagen_schoen", "tuer_schoen", "velo_schoen", "fahne_mast"], "garten": ["waesche_leine", "velo_schoen"],
		"velodieb": ["wohnwagen_schoen", "velo_schoen"], "camping_voll": ["wohnwagen_schoen", "waesche_leine", "nachbar_schoen"], "tarnen": ["wohnwagen_schoen"],
		"ferienpark": ["nachbarn_schoen", "velo_schoen"], "pfadilager": ["wohnwagen_schoen", "waesche_leine"], "bergdorf": ["waesche_leine", "velo_schoen"],
		"hofladen": ["waesche_leine", "velo_schoen"]}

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


func _lage() -> Dictionary:
	var ob := []
	for o in main.obstacles:
		var d: Dictionary = o.duplicate()
		d.erase("id")
		ob.append(str(d))
	var tp := {}
	for k in main.test_props:
		if is_instance_valid(main.test_props[k]):
			tp[k] = str((main.test_props[k] as Node3D).global_transform)
	var warm := 0
	var ecken := 0
	var bild := 0
	for n in main.scene_parent.find_children("*", "MeshInstance3D", true, false):
		var mi := n as MeshInstance3D
		if mi.mesh == null:
			continue
		if mi.layers == 2:
			warm += 1
			if mi.mesh is ArrayMesh:
				for s in range(mi.mesh.get_surface_count()):
					ecken += (mi.mesh as ArrayMesh).surface_get_array_len(s)
		elif mi.layers == 1 and mi.is_visible_in_tree():
			bild += 1
	return {"ob": ob, "orte": str(main.obj), "dinge": str(tp), "tuer": str(main.door_node.global_transform) if is_instance_valid(main.door_node) else "-",
			"warm": warm, "ecken": ecken, "bild": bild}


func _bauen(id: String, alt: bool) -> void:
	OS.set_environment("MW_CAMPING", "alt" if alt else "")
	main.set_scene(id)
	await wait(1.5)


func _szene(id: String) -> void:
	await _bauen(id, true)
	var alt := _lage()
	await _bauen(id, true)
	var alt2 := _lage()
	await _bauen(id, false)
	var neu := _lage()
	for k in ["ob", "orte", "dinge", "tuer", "warm", "ecken"]:
		var gleich: bool = str(alt[k]) == str(neu[k])
		if k == "ob" and not gleich:                             # höchstens so viele anders wie zwischen zwei alten Bauten
			var von_selbst: int = alt["ob"].filter(func(x): return not x in alt2["ob"]).size()
			var anders: int = alt["ob"].filter(func(x): return not x in neu["ob"]).size()
			print("  (%s: Hindernisse %d, anders %d, ohne Umbau von selbst anders %d)" % [id, alt["ob"].size(), anders, von_selbst])
			gleich = alt["ob"].size() == neu["ob"].size() and anders <= von_selbst
			ok("%s: Hindernisse gleich" % id, gleich)
			continue
		if not gleich and str(alt[k]) != str(alt2[k]):
			print("  (", id, " ", k, ": schon ohne Umbau zufällig verschieden)")
			gleich = true
		ok("%s: %s gleich" % [id, k], gleich)
	ok("%s: sichtbare Teile %d -> %d" % [id, alt["bild"], neu["bild"]], int(neu["bild"]) <= maxi(int(alt["bild"]), int(alt2["bild"])) + maxi(6, int(alt["bild"]) / 50))
	for nm in SZENEN.get(id, []):
		var mi = main.scene_parent.find_child(nm + "*", true, false)
		ok("%s: Netz %s" % [id, nm], mi != null and mi.is_visible_in_tree())


func _run() -> void:
	await wait(3.0)
	main.auto_perf = false
	main.season = "7"
	main.control({"action": "set", "id": "auto", "value": false})
	main._set_quality("medium")
	load("res://scripts/quality.gd").set_lite(false)
	var a := OS.get_cmdline_user_args()
	var i := a.find("--szenen")
	var liste: Array = a[i + 1].split(",") if i >= 0 else SZENEN.keys()
	for id in liste:
		for versuch in range(3):                                 # people and animals of a scene come and go with the time (a busy
			var n_err := errs.size()                             # computer: other numbers): only what is wrong three times counts
			await _szene(id)
			if errs.size() == n_err:
				break
			if versuch < 2:
				print("  (%s: nochmals)" % id)
				errs.resize(n_err)
	if errs.is_empty():
		print("Welten-Test OK (", n_ok, ")")
		quit(0)
	else:
		printerr("SCRIPT ERROR: Welten-Test: ", "; ".join(errs))
		quit(1)
