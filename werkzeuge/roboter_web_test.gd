extends SceneTree
## Test «Roboter-Labor im Browser» (Besitzer 28.11.2026): die Hauptszene der kleinen Web-Ausgabe (labor.tscn, labor_web.gd,
## Vorlage «Roboter-Labor Web»). Ohne Bild, ohne Export. Geprüft:
##   · labor.tscn startet gleich das Labor (ohne main.gd: keine MoveEye-Welt, kein Demo-MoveEye)
##   · Kopf: «Sim » + die Nummer aus --sim-version (hier: ohne = leer, mit der Funktion sim_version())
##   · variante(): ?variante=4 / ?roboter=k6 werden genommen, Unsinn nicht
##   · Schliessen (Esc / ✕): das Labor geht von selbst wieder auf (es ist die ganze Seite)
##   · die Vorlage «Roboter-Labor Web» nimmt jedes Skript mit, das labor_web.gd (über preload) braucht, und kein main.gd
##   cd simulator3d && <godot> --headless --path . -s "$PWD/../werkzeuge/roboter_web_test.gd"   (absoluter Pfad nötig)
## Ende: «Roboter-Web-Labor-Test OK» oder «SCRIPT ERROR: Roboter-Web-Labor-Test: …» (Exit-Code 0 / 1).

const LW = preload("res://scripts/labor_web.gd")


func _fail(msg: String) -> void:
	push_error("Roboter-Web-Labor-Test: " + msg)
	quit(1)


func _vorlage_dateien() -> PackedStringArray:
	var cfg := ConfigFile.new()
	if cfg.load("res://export_presets.cfg") != OK:
		return PackedStringArray()
	for i in range(20):
		var sec := "preset.%d" % i
		if cfg.has_section(sec) and str(cfg.get_value(sec, "name", "")) == "Roboter-Labor Web":
			if str(cfg.get_value(sec, "custom_features", "")) != "labor" or str(cfg.get_value(sec, "platform", "")) != "Web":
				return PackedStringArray(["(Merkmal «labor» / Web fehlt)"])
			return PackedStringArray(cfg.get_value(sec, "export_files", PackedStringArray()))
	return PackedStringArray()


func _preloads(start: String) -> Dictionary:
	var seen := {}
	var todo := [start]
	var re := RegEx.new()
	re.compile("preload\\(\"(res://[^\"]+)\"\\)")
	while not todo.is_empty():
		var f: String = todo.pop_back()
		if seen.has(f):
			continue
		seen[f] = true
		if not f.ends_with(".gd"):
			continue
		for m in re.search_all(FileAccess.get_file_as_string(f)):
			todo.append(m.get_string(1))
	return seen


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	# die Vorlage
	var files := _vorlage_dateien()
	if files.is_empty() or not files.has("res://labor.tscn"):
		return _fail("Vorlage «Roboter-Labor Web» fehlt oder ohne labor.tscn: %s" % [files])
	for f in _preloads("res://scripts/labor_web.gd"):
		if not files.has(f):
			return _fail("Vorlage «Roboter-Labor Web»: %s fehlt in export_files (labor_web.gd braucht es)" % f)
	for f in ["res://scripts/roboter_ki_lernen.gd", "res://schrift/symbole.ttf"]:   # (nur mit load() geholt)
		if not files.has(f):
			return _fail("Vorlage «Roboter-Labor Web»: %s fehlt" % f)
	# Fahrzeuge (Quad, Mover): der MoveEye-Kopf auf dem Mast als echtes Modell (Gehäuse v7 grob, 0.9 MB) statt eines Kastens -
	# das Skript und seine drei Dateien müssen im Paket sein (roboter_fahrzeug_modell.gd lädt sie nur, wenn sie da sind)
	if not files.has("res://scripts/gehaeuse.gd"):
		return _fail("Vorlage «Roboter-Labor Web»: gehaeuse.gd fehlt (Kopf der Fahrzeuge wäre nur ein Kasten)")
	var cfg2 := FileAccess.get_file_as_string("res://export_presets.cfg")
	var ab := cfg2.find("name=\"Roboter-Labor Web\"")
	var filt := cfg2.substr(ab, cfg2.find("[preset.4.options]", ab) - ab)
	for f in ["inhalte/gehaeuse/geraet_v7.json", "inhalte/gehaeuse/gehaeuse_v7_beta_modell.json", "inhalte/gehaeuse/gehaeuse_v7_lite.glb"]:
		if filt.find(f) < 0 or not FileAccess.file_exists("res://" + f):
			return _fail("Vorlage «Roboter-Labor Web»: %s fehlt im include_filter (Kopf der Fahrzeuge)" % f)
	var GEH = load("res://scripts/gehaeuse.gd")
	var g7: Dictionary = GEH.geraet()
	if g7.is_empty() or str(g7["grob"]["datei"]) != "gehaeuse_v7_lite.glb" or GEH.modell7().is_empty() or GEH.load_v7(str(g7["grob"]["datei"]), g7).is_empty():
		return _fail("Gehäuse v7 grob lässt sich nicht mit genau den Dateien des Pakets laden")
	if files.has("res://scripts/main.gd") or _preloads("res://scripts/labor_web.gd").has("res://scripts/main.gd"):
		return _fail("die Labor-Seite darf main.gd (die ganze Welt) nicht mitnehmen")
	if str(ProjectSettings.get_setting("application/run/main_scene.labor", "")) != "res://labor.tscn":
		return _fail("project.godot: run/main_scene.labor fehlt")
	# variante()
	if LW.variante({"variante": "4"}) != "4" or LW.variante({"roboter": "k6"}) != "k6" or LW.variante({}) != "" \
			or LW.variante({"variante": "a b"}) != "":
		return _fail("variante()")
	# die Szene
	var sc: PackedScene = load("res://labor.tscn")
	var n = sc.instantiate()
	root.add_child(n)
	var t0 := Time.get_ticks_msec()
	while Time.get_ticks_msec() - t0 < 5000 and not (n.roboter != null and n.roboter.is_open()):
		await process_frame
	if n.roboter == null or not n.roboter.is_open():
		return _fail("das Labor ist nach dem Start nicht offen")
	if n.roboter.sim_version() != n.sim_version():
		return _fail("Kopf: sim_version() kommt nicht von labor_web.gd")
	for x in root.get_children():
		if x.get_script() != null and str(x.get_script().resource_path).ends_with("main.gd"):
			return _fail("main.gd läuft mit")
	n.roboter.close()
	if n.roboter.is_open():
		return _fail("close() schliesst nicht")
	t0 = Time.get_ticks_msec()
	while Time.get_ticks_msec() - t0 < 3000 and not n.roboter.is_open():
		await process_frame
	if not n.roboter.is_open():
		return _fail("nach dem Schliessen nicht wieder offen")
	n.queue_free()
	await process_frame
	print("Roboter-Web-Labor-Test OK")
	quit(0)
