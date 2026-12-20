extends SceneTree
## Test «Eigenes Gehäuse ausblenden» (sim-gehaeuse-ebene, Sim 3.111.0, Besitzer 20.12.2026: «Eigenes Gehäuse ausblenden
## (Empfohlen)» · Weitwinkel «Nein, nur Kopfkamera»): die Kopfkamera sah beim Blick nach unten (360°-Foto) ins eigene
## Gehäuse v7 hinein. Jetzt liegen die Gehäuse-Teile auf einer eigenen Render-Ebene (gehaeuse.gd CASE_LAYER 256, Gerät 2
## CASE2_LAYER 512); die Kopfkamera lässt nur die Ebene des EIGENEN Gehäuses weg. Geprüft:
##  - alle Teile des Gehäuses (fein, grob, nur Schatten, Regenhaube) auf 256 und NICHT auf Ebene 1; Schatten unverändert
##  - Kopfkamera cams[0]: Ebene 1 ja, eigenes Gehäuse (256) nein, Gehäuse von Gerät 2 (512) ja
##  - Weitwinkel cams[1] und Fenster-Kamera: beide Gehäuse-Ebenen; Wärmebild unverändert (nur Ebene 2)
##  - Gerät 2: seine Teile auf 512; seine Kopfkamera ohne 512, mit 256 (sieht Gerät 1); seine Weitwinkel-Kamera mit beiden
## Ohne Bild (headless). Das Bild nach unten: werkzeuge/kamerabild_bilder.gd --tilt -60 unter Xvfb.
##   cd simulator3d && <godot> --headless --path . -s "$PWD/../werkzeuge/gehaeuse_ebene_test.gd"   (absoluter Pfad nötig)
## Ende: «GehaeuseEbene OK» oder «SCRIPT ERROR: GehaeuseEbene: …» (Exit-Code 0 / 1).

const GH = preload("res://scripts/gehaeuse.gd")

var main
var t0 := 0.0
var step := 0
var errs := []
var phase_t := 0.0


func _initialize() -> void:
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main


func _check(ok: bool, what: String) -> void:
	print(("  ok   " if ok else "  FEHLER ") + what)
	if not ok:
		errs.append(what)


func _case_meshes(nodes: Array) -> Array:
	var out := []
	for n in nodes:
		if n == null or not is_instance_valid(n):
			continue
		for c in (n as Node).find_children("geh_*", "GeometryInstance3D", true, false):
			out.append(c)
	return out


func _layers_ok(ms: Array, lay: int) -> Array:
	"""[alle auf genau lay, Zahl, Zahl mit Schatten]"""
	var good := true
	var sh := 0
	for mi in ms:
		if (mi as VisualInstance3D).layers != lay:
			good = false
			print("    falsche Ebene: %s %d" % [mi.name, (mi as VisualInstance3D).layers])
		if (mi as GeometryInstance3D).cast_shadow != GeometryInstance3D.SHADOW_CASTING_SETTING_OFF:
			sh += 1
	return [good, ms.size(), sh]


func _process(_dt: float) -> bool:
	var t := Time.get_ticks_msec() / 1000.0
	if step == 0:
		t0 = t
		step = 1
		return false
	if step == 1 and t - t0 > 10.0:
		main.eco_idle = false
		main.auto_visitors = false
		if main.patrol != null:
			main.patrol.active = false
		var gh = main.gehaeuse
		_check(gh != null and gh.ok and gh.on, "Gehäuse v7 am Gerät geladen")
		if gh == null or not gh.ok:
			return _end()
		_check(GH.CASE_LAYER == 256 and GH.CASE2_LAYER == 512 and int(main.CASE_LAYERS) == (GH.CASE_LAYER | GH.CASE2_LAYER),
				"Ebenen: Gerät 1 = 256, Gerät 2 = 512, main.CASE_LAYERS = beide")
		var ms := _case_meshes(gh._nodes)
		var r := _layers_ok(ms, GH.CASE_LAYER)
		_check(int(r[1]) > 10 and bool(r[0]), "alle %d Teile des Gehäuses nur auf Ebene 256 (nicht 1)" % int(r[1]))
		_check(int(r[2]) > 0, "Gehäuse wirft weiter Schatten (%d Teile mit Schatten)" % int(r[2]))
		var regen := 0
		for mi in (gh.lists as Dictionary).get("regen", []):
			regen += 1
			_check((mi as VisualInstance3D).layers == GH.CASE_LAYER, "Regenhaube auf 256: " + str(mi.name))
		print("    Regenhaube: %d Teile" % regen)
		var c0: Camera3D = main.cams[0]
		var c1: Camera3D = main.cams[1]
		var c2: Camera3D = main.cams[2]
		_check((c0.cull_mask & 1) != 0 and (c0.cull_mask & GH.CASE_LAYER) == 0 and (c0.cull_mask & GH.CASE2_LAYER) != 0,
				"Kopfkamera: Welt ja, eigenes Gehäuse nein, Gerät 2 ja (Maske %d)" % c0.cull_mask)
		_check((c1.cull_mask & 1) != 0 and (c1.cull_mask & main.CASE_LAYERS) == main.CASE_LAYERS,
				"Weitwinkel sieht beide Gehäuse (Maske %d)" % c1.cull_mask)
		_check(c2.cull_mask == 2, "Wärmebild unverändert nur Ebene 2 (Maske %d)" % c2.cull_mask)
		var vc: Camera3D = main.view_cam
		_check((vc.cull_mask & main.CASE_LAYERS) == main.CASE_LAYERS and (vc.cull_mask & 1) != 0,
				"Fenster-Kamera sieht beide Gehäuse (Maske %d)" % vc.cull_mask)
		main.dev2.set_on(true)
		phase_t = t
		step = 2
	elif step == 2 and t - phase_t > 2.0:
		# Kamera 0 sitzt im Kopf des Gehäuses (wenige cm von der Kippachse): genau darum sah sie es von innen
		var dk: float = (main.cams[0] as Camera3D).global_position.distance_to((main.head_pitch as Node3D).global_position)
		_check(dk < 0.1, "Kopfkamera sitzt im Kopf des Gehäuses (%.3f m von der Kippachse)" % dk)
		var d2 = main.dev2
		var real := bool(d2.case.get("ok", false))
		_check(real, "Gerät 2 mit Gehäuse v7")
		if real:
			var ms2 := _case_meshes(d2.case.get("nodes", []))
			var r2 := _layers_ok(ms2, GH.CASE2_LAYER)
			_check(int(r2[1]) > 5 and bool(r2[0]), "alle %d Teile von Gerät 2 nur auf Ebene 512" % int(r2[1]))
			_check(int(r2[2]) > 0, "Gerät 2 wirft weiter Schatten")
		var k0: Camera3D = d2.cams[0]
		var k1: Camera3D = d2.cams[1]
		_check((k0.cull_mask & 1) != 0 and (k0.cull_mask & GH.CASE2_LAYER) == 0 and (k0.cull_mask & GH.CASE_LAYER) != 0,
				"Gerät 2 Kopfkamera: eigenes Gehäuse nein, Gerät 1 ja (Maske %d)" % k0.cull_mask)
		_check((k1.cull_mask & main.CASE_LAYERS) == main.CASE_LAYERS, "Gerät 2 Weitwinkel sieht beide Gehäuse (Maske %d)" % k1.cull_mask)
		_check((d2.cams[2] as Camera3D).cull_mask == 2, "Gerät 2 Wärmebild unverändert")
		_check(((main.cams[0] as Camera3D).cull_mask & GH.CASE2_LAYER) != 0, "Kopfkamera von Gerät 1 sieht Gerät 2")
		main.dev2.set_on(false)
		return _end()
	return false


func _end() -> bool:
	if errs.is_empty():
		print("GehaeuseEbene OK")
		quit(0)
	else:
		for e in errs:
			printerr("SCRIPT ERROR: GehaeuseEbene: " + str(e))
		quit(1)
	return true
