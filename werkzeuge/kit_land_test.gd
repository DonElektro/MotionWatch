extends SceneTree
## Landschaft der Kapitel 2, 4 und 5 (schlucht_optik.gd) ist NUR das Bild, ohne Bild geprüft:
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/kit_land_test.gd" -- --no-update --no-tour
## Mit und ohne Stil gleich: Bodenhöhe an 200 Punkten (Tal und main.ground_y), Decks, Gefahren, Aktionen, Kamera-Kugeln, Netze des
## Wärmebilds. Kletterstufen haben ihre helle Kante; nichts Neues ragt über die Oberkante eines Decks. Nach dem Abbauen ist alles alte
## wieder da und nichts von uns liegt in main.ground_mats. Bei «einfach» kein neuer Stil. Kapitel 1 und 3: tal_optik_test.gd.
## Ende: «Land-Test OK» oder «SCRIPT ERROR: Land-Test: …».

const Optik = preload("res://scripts/schlucht_optik.gd")
var errs: Array = []
var m = null


func _init() -> void:
	_lauf.call_deferred()


func pruef(ok: bool, was: String) -> void:
	print(("ok   " if ok else "FEHL ") + was)
	if not ok:
		errs.append(was)


func _bis(cond: Callable, secs: float) -> bool:
	var t := 0.0
	while t < secs:
		if cond.call():
			return true
		await create_timer(0.1, true, false, true).timeout
		t += 0.1
	return cond.call()


func _start(n: int) -> bool:
	m.control({"action": "kit", "do": "start", "kapitel": n, "rolle": "enkelin", "name": "Test", "touch": false, "kette": false, "speichern": false})
	var da: bool = await _bis(func(): return m.kit != null and m.kit.running and m.kit.kapitel == n and m.kit.phase in ["film", "spiel"], 150.0)
	pruef(da, "Kapitel %d gestartet" % n)
	return da


func _stand() -> Dictionary:
	var par = m.kit.par
	var s = par.schlucht
	var h := []
	var rng := RandomNumberGenerator.new()
	rng.seed = 77
	for i in range(200):
		var t: Vector2 = s.tal(rng.randf_range(s.s0, s.s1), rng.randf_range(-s.qmax, s.qmax))
		var w: Vector3 = par.W(Vector3(t.x, 0, t.y))
		h.append([snappedf(par._H(t.x, t.y), 0.0001), snappedf(float(m.ground_y(w.x, w.z)), 0.0001)])
	var warm := 0
	for x in par.holder.find_children("*", "VisualInstance3D", true, false):
		if (x as VisualInstance3D).layers == 2:
			warm += 1
	var tops := {}
	for id in par.dinge:
		tops[id] = par.dinge[id]["top"]
	return {"höhen": h, "decks": par._decks.duplicate(true), "gefahren": par.gefahren.duplicate(true), "aktionen": par.aktionen.size(), "kugeln": s.kugeln.duplicate(true),
			"wärmebild": warm, "oberkanten": tops}


func _teile() -> Dictionary:
	"""every drawn part of the scene Bergtal: id -> its parent. Not boden_nah (the grass round the camera, it plants itself) and not
	the people (a film may bring one in between)"""
	var out := {}
	for x in m.kit.bt.s.root.find_children("*", "GeometryInstance3D", true, false):
		var pf := str(x.get_parent().get_path())
		if not pf.contains("boden_nah") and not pf.contains("Skeleton3D"):
			out[x.get_instance_id()] = pf
	return out


func _sichtbar(par, sch) -> Array:
	var out := []
	for x in par.holder.find_children("*", "GeometryInstance3D", true, false):
		var g: GeometryInstance3D = x
		if m.kit.land != null and m.kit.land.is_ancestor_of(g):
			continue
		out.append([g.get_instance_id(), g.visible, g.material_override, (g as MeshInstance3D).mesh if g is MeshInstance3D else null])
	return out


func _nah_drin(bt, sch) -> Array:
	"""[stones, tufts, flowers of boden_nah.gd inside the set, outside]: planted now, the camera in the middle of it"""
	var nah = bt.tal.get_node_or_null("boden_nah")
	if nah == null:
		return [-1, -1]
	var cam := Camera3D.new()
	m.add_child(cam)
	var c: Vector2 = sch.tal((sch.s0 + sch.s1) * 0.5, 0.0)
	cam.global_position = bt.W(Vector3(c.x, 0.0, c.y)) if bt.has_method("W") else bt.tal.global_transform * Vector3(c.x, 0.0, c.y)
	nah.focus_cam = cam
	nah.fill_now()                                           # what the lock or its end has thrown away, planted anew
	for k in nah.cells.keys():                               # and once more, all of it, written down
		for x in nah.cells[k]:
			x.queue_free()
	nah.cells.clear()
	nah.merk = []
	nah.fill_now()
	var z := [0, 0]
	for p in nah.merk:
		z[0 if sch.drin(p) else 1] += 1
	nah.merk = null
	nah.focus_cam = null
	cam.queue_free()
	return z


func _kapitel(n: int) -> void:
	if not await _start(n):
		return
	var k = m.kit
	var land = k.land
	pruef(land != null, "Kapitel %d: neuer Stil an (Qualität %s)" % [n, m.quality])
	if land == null:
		return
	await process_frame
	var par = k.par
	var bt = k.bt
	var sch = par.schlucht
	var nah4 = null
	var sperre_weg := false
	if n == 4:                                               # 24.12.2026: flat stones of the valley hung in the air over the traverse
		var z := _nah_drin(bt, sch)
		pruef(z[0] == 0 and z[1] > 0, "Kapitel 4: in der Schlucht schwebt nichts vom alten Talboden (drin %d, daneben %d)" % z)
		nah4 = bt.tal.get_node_or_null("boden_nah")
		sch._nah_frei(false)
		z = _nah_drin(bt, sch)
		pruef(z[0] > 0, "Kapitel 4: ohne die Sperre liegen dort die Steine und Büschel des Tals (%d)" % z[0])
		var alte := []                                       # what lies there now has to go at once, not only stay away later
		for key in nah4.cells:
			if sch.drin((Vector2(key) + Vector2(0.5, 0.5)) * nah4.CELL):
				alte.append_array(nah4.cells[key])
		sch._nah_frei(true)
		pruef(alte.size() > 0 and alte.all(func(x): return not is_instance_valid(x) or x.is_queued_for_deletion()), "Kapitel 4: die Sperre räumt weg, was schon da liegt (%d)" % alte.size())
		z = _nah_drin(bt, sch)
		pruef(z[0] == 0, "Kapitel 4: mit der Sperre wieder nichts (%d)" % z[0])
	var neu := _stand()
	var kanten := 0
	var stufen := 0
	for id in par.dinge:
		var e: Dictionary = par.dinge[id]
		if bool((e["d"] as Dictionary).get("kante", false)):
			stufen += 1
			for c in (e["band"] as Node3D).get_parent().get_children():
				if c is MeshInstance3D and (c as MeshInstance3D).material_override == land.kante_mt and (c as MeshInstance3D).visible:
					kanten += 1
	pruef(stufen > 0 and kanten == stufen * 2, "Kapitel %d: %d Kletterstufen, %d helle Kanten" % [n, stufen, kanten])
	var hoch := 0.0
	for id in par.dinge:
		var e: Dictionary = par.dinge[id]
		if not str(e["d"]["art"]) in ["block", "stein"]:
			continue
		for c in (e["node"] as Node3D).get_children():
			if c is MeshInstance3D and (c as MeshInstance3D).visible and (c as MeshInstance3D).material_override == land.fels_mt:
				var bb: AABB = (c as MeshInstance3D).transform * (c as MeshInstance3D).get_aabb()
				hoch = maxf(hoch, absf((e["node"] as Node3D).position.y + bb.end.y - float(e["top"])))
	pruef(hoch < 0.06, "Kapitel %d: Oberkanten der Tritte und Blöcke stimmen mit den Decks (grösste Abweichung %.3f m)" % [n, hoch])
	var unsere: Array = land._mats.duplicate()
	pruef(unsere.size() > 3, "Kapitel %d: %d eigene Materialien" % [n, unsere.size()])
	land.abbauen()
	await process_frame
	await process_frame
	var alt := _stand()
	for was in neu:
		pruef(neu[was] == alt[was], "Kapitel %d: %s mit und ohne Stil gleich" % [n, was])
	pruef(unsere.filter(func(x): return m.ground_mats.has(x)).is_empty(), "Kapitel %d: nach dem Abbauen keine Materialien von uns im Wetter" % n)
	pruef(par.schlucht.mesh_mi.visible and land.get_child_count() == 0, "Kapitel %d: das alte Netz ist wieder da" % n)
	var v0 := _sichtbar(par, par.schlucht)
	var alle := _teile()
	land.aufbauen()
	for i in range(5):                                       # (flora.gd plants the trees one frame later)
		await process_frame
	land.abbauen()
	await process_frame
	await process_frame
	pruef(v0 == _sichtbar(par, par.schlucht), "Kapitel %d: auf- und abgebaut = wie vorher" % n)
	var neue := {}
	var danach := _teile()
	for id in danach:
		if not alle.has(id):
			neue[danach[id]] = int(neue.get(danach[id], 0)) + 1
	pruef(neue.is_empty(), "Kapitel %d: nichts liegen geblieben, auch keine Bäume %s" % [n, neue if not neue.is_empty() else ""])
	pruef(m.sun.shadow_enabled, "Kapitel %d: der Schattenwurf der Sonne ist nach dem Abbauen wieder an" % n)
	land.aufbauen()
	m.quality = "simple"
	pruef(not Optik.moeglich(m), "Kapitel %d: bei «einfach» kein neuer Stil" % n)
	m.quality = "medium"
	unsere = land._mats.duplicate()
	m.control({"action": "kit", "do": "stop"})
	sperre_weg = not is_instance_valid(nah4) or not (nah4.nichts_bei as Callable).is_valid()
	print("     Kapitel %d: Bodensteine des Tals nach dem Ende %s" % [n, "noch da" if is_instance_valid(nah4) else "mit der Szene weg"])
	await _bis(func(): return not k.running, 20.0)
	pruef(not k.running and unsere.filter(func(x): return m.ground_mats.has(x)).is_empty(), "Kapitel %d: nach dem Ende nichts liegen geblieben" % n)
	if n == 4:                                               # (the end builds the whole scene anew: only the lock itself can be asked)
		pruef(sperre_weg, "Kapitel 4: die Sperre ist nach dem Aufräumen weg")
		# and the valley as one finds it afterwards («Frei erkunden»): the stones and tufts lie there again
		m.bt_season = "sommer"
		m.set_scene("bergtal")
		for i in range(10):
			await process_frame
		var bt2 = m.scenes.data.get("bergtal")
		pruef(bt2 != null and is_instance_valid(bt2.tal), "Kapitel 4: danach lässt sich das Bergtal öffnen")
		if bt2 != null and is_instance_valid(bt2.tal):
			var z2 := _nah_drin(bt2, sch)
			pruef(z2[0] > 0, "Kapitel 4: nach dem Ende liegen die Steine und Büschel des Tals wieder da (%d, daneben %d)" % z2)


func _lauf() -> void:
	m = load("res://main.tscn").instantiate()
	root.add_child(m)
	current_scene = m
	await _bis(func(): return m.scenes != null and m.kit != null or m.get_child_count() > 20, 30.0)
	for i in range(10):
		await process_frame
	m.auto_perf = false
	m.set_grafik_mode("normal")                                 # (without a graphics card it starts in Lite: no style there)
	m._set_quality("medium")
	for n in [2, 4, 5]:
		await _kapitel(n)
	if await _start(3):
		pruef(m.kit.land == null or m.kit.land.get_script().resource_path.ends_with("k3_optik.gd"), "Kapitel 3: eigene Optik (tal_optik_test.gd)")
	if errs.is_empty():
		print("Land-Test OK")
		quit(0)
	else:
		for e in errs:
			printerr("SCRIPT ERROR: Land-Test: ", e)
		quit(1)
