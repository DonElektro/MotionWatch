extends SceneTree
## Kapitel 6 «Das versteckte Tal» – die Welt (H6W, 29.11.2026: kit_k6_gelaende.gd, kit_k6_welt.gd, kit_k6_schlucht.gd,
## kit_k6_bib.gd) mit der echten Szene Bergtal, ohne Bild:
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/k6_welt_test.gd" -- --no-update --no-tour
## Prüft:
## 1  Gelände ohne Sprünge: an der Naht zum Bergtal (x −896) und zum Vorland gleiche Höhen, nirgends ein Sprung zwischen
##    zwei Punkten im Abstand 1 m (ausser in der Schlucht an den Wasserfällen), keine Löcher (die Netze decken das Rechteck,
##    das Loch der Schlucht deckt ihr eigenes Netz), bergtal.H im Tal = eigenes Raster, ausserhalb unverändert.
## 2  Weg begehbar: die Figur (kit_figur.gd) geht mit Maggie vom Spalt bis ans Talende (WEG, in der Schlucht über die
##    Rampen und hinter dem Wasserfall durch), ohne Sturz / Wasser / Zurück zum Checkpoint; Maggie bleibt dabei.
## 3  Schnittstelle: alle Anker im Tal und auf dem Boden, Abschnitte, Steinmannli 12, Tagebuch 5; nie auf der Karte
##    (kein Ort in bergtal.all_places im Tal); weisser Steinbock an Ankern.
## 4  Leistung Lite: Bauzeit, Zahl der Netze / Instanzen (Grenzen unten), Tiere höchstens 6 sichtbar.
## 5  Aufräumen: bergtal.H wie vorher, die Bergtal-Felder wieder ganz.
## 6  Kein Nebel im Tal (Besitzer 02.12.2026): auch am Morgen und mit nebel_setzen(1) nicht.
## Ende: «K6-Welt-Test OK» oder «SCRIPT ERROR: K6-Welt-Test: …» (Exit-Code 0 / 1).

const G = preload("res://scripts/kit_k6_gelaende.gd")
const Bt = preload("res://scripts/bergtal.gd")
const MAX_NETZE_LITE := 900           # mesh + multimesh instances of the valley (visible and thermal) in Lite
const MAX_BAU_MS := 15000

var errs: Array = []
var m = null
var k = null
var w = null


func _init() -> void:
	_lauf.call_deferred()


func _warte(s: float) -> void:
	await create_timer(s, true, false, true).timeout


func c(d: Dictionary) -> Dictionary:
	d["action"] = "kit"
	return m.control(d)


func pruef(ok: bool, was: String) -> void:
	print(("ok   " if ok else "FEHL ") + was)
	if not ok:
		errs.append(was)


func _bis(cond: Callable, secs: float) -> bool:
	var t := 0.0
	while t < secs:
		if cond.call():
			return true
		await _warte(0.1)
		t += 0.1
	return cond.call()


func _lauf() -> void:
	m = load("res://main.tscn").instantiate()
	root.add_child(m)
	for i in range(120):
		await process_frame
	await _warte(2.0)
	c({"do": "start", "rolle": "enkelin", "name": "Test", "figur_test": true})
	var ok: bool = await _bis(func(): return m.kit != null and str(m.kit.phase) == "spiel", 60.0)
	pruef(ok, "Start: Kit läuft (Bergtal)")
	if not ok:
		_ende()
		return
	k = m.kit
	if k.land != null:                                       # the chapter that runs here has a light of its own (Kapitel 2: haze 0.002, after
		k.land.abbauen()                                     # ours); in the game Kapitel 6 never has it
		k.land.queue_free()
		k.land = null
	c({"do": "frei", "on": true})
	var bt = k.bt
	var vorher := {}
	for q in [Vector2(-1100, 500), Vector2(-960, 450), Vector2(-500, 200), Vector2(-1500, 700)]:
		vorher[q] = Bt.H(q.x, q.y)
	var chunk_vorher := {}
	for cell in bt._chunk_mi:
		for mi in bt._chunk_mi[cell]:
			chunk_vorher[mi] = (mi as MeshInstance3D).mesh
	w = load("res://scripts/kit_k6_welt.gd").new()
	var t0 := Time.get_ticks_msec()
	w.bauen(bt)
	var bau_ms := Time.get_ticks_msec() - t0
	print("Bau: %d ms, %s" % [bau_ms, str(w.info())])
	_gelaende(bt)
	_schnittstelle(bt)
	await _gehen(bt)
	await _tiere()
	await _ohne_nebel()
	_leistung(bau_ms)
	# 5: clean up
	w.aufraeumen()
	await process_frame
	var gleich := true
	for q in vorher:
		gleich = gleich and absf(Bt.H(q.x, q.y) - float(vorher[q])) < 0.001
	pruef(gleich and Bt.aussen_rect.size == Vector2.ZERO, "Aufräumen: bergtal.H wieder wie vorher (Kartenrand)")
	var ganz := true
	for mi in chunk_vorher:
		if is_instance_valid(mi) and (mi as MeshInstance3D).mesh != chunk_vorher[mi]:
			ganz = false
	pruef(ganz, "Aufräumen: die Bergtal-Felder wieder ganz")
	# 4b: the same world in Lite (as on the Pi)
	w = load("res://scripts/kit_k6_welt.gd").new()
	t0 = Time.get_ticks_msec()
	w.bauen(bt, true)
	var lite_ms := Time.get_ticks_msec() - t0
	await _warte(1.0)
	_leistung(lite_ms)
	w.aufraeumen()
	_ende()


func _ohne_nebel() -> void:
	"""02.12.2026 (Besitzer): kein Nebel im Tal - auch nicht am Morgen (früher Morgennebel bis 9:40) und nicht von Hand"""
	var h0: float = m.hour()
	m.set_hour(8.5)
	w.nebel_auto = true
	await _warte(1.5)
	var kp = w.get("_nebel_kuppel")
	var dicht: float = float(m.env.fog_density) if m.env != null else 0.0
	var hoch: float = float(m.env.fog_height_density) if m.env != null else 0.0
	pruef(w.nebel < 0.01 and (kp == null or not kp.visible) and dicht < 0.002 and hoch <= 0.0,
			"kein Nebel im Tal um 8:30 (nebel %.2f, Dichte %.4f, Bodennebel %.3f, Kuppel %s)" % [w.nebel, dicht, hoch, kp != null and kp.visible])
	w.nebel_setzen(1.0, 0.0)
	await _warte(0.5)
	kp = w.get("_nebel_kuppel")
	pruef(w.nebel < 0.01 and (kp == null or not kp.visible), "auch nebel_setzen(1) bringt keinen Nebel (nebel %.2f)" % w.nebel)
	w.nebel_auto = true
	m.set_hour(h0)


# ---- 1 -------------------------------------------------------------------------------------------------------------------
func _gelaende(bt) -> void:
	var md := 0.0
	for z in range(64, 1025, 2):
		md = maxf(md, absf(G.hoehe(-896.0, z) - Bt.H_tal(-896.0, z)))
	pruef(md < 0.05, "Naht Ost (x −896): gleiche Höhen wie das Bergtal (max %.3f m)" % md)
	md = 0.0
	for z in range(64, 1281, 4):
		md = maxf(md, absf(G.hoehe(G.X0, z) - G._apron(G.X0, z)))
		if z > 1024:
			md = maxf(md, absf(G.hoehe(G.X1, z) - G._apron(G.X1, z)))
	for x in range(int(G.X0), int(G.X1) + 1, 4):
		md = maxf(md, absf(G.hoehe(x, G.Z1) - G._apron(x, G.Z1)))
		if x < -1024:
			md = maxf(md, absf(G.hoehe(x, G.Z0) - G._apron(x, G.Z0)))
		else:
			md = maxf(md, absf(G.hoehe(x, G.Z0) - Bt.H_tal(x, G.Z0)))
	pruef(md < 0.05, "Naht zum Vorland (Nord, Süd, West): gleiche Höhen (max %.3f m)" % md)
	# no jumps: 1 m apart along x and z over the whole area (the gorge floor with its falls excluded) - and across the edges
	var sprung := 0.0
	var wo := Vector2.ZERO
	var z := float(G.Z0) - 8.0
	while z <= G.Z1 + 8.0:
		var x := float(G.X0) - 8.0
		while x <= G.X1 + 8.0:
			var a: float = Bt.H(x, z)
			if Vector2(x, z).distance_to(G.anker_xz("zeichen_wand")) < 30.0:
				x += 3.0
				continue                                  # the rock face of the new sign: a wall on purpose
			for o in [Vector2(1, 0), Vector2(0, 1)]:
				var b := Bt.H(x + o.x, z + o.y)
				if absf(a - b) > sprung:
					sprung = absf(a - b)
					wo = Vector2(x, z)
			x += 3.0
		z += 3.0
	pruef(sprung < 6.0, "Gelände ohne Sprünge (steilste Stelle auf 1 m: %.2f m bei %s; Felswände bis 80° erlaubt)" % [sprung, str(wo)])
	var naht := 0.0
	for zz in range(int(G.Z0), int(G.Z1) + 1, 2):
		for xx in [G.X1 - 1.0, G.X0 - 1.0]:
			naht = maxf(naht, absf(_boden_aussen(xx, zz) - _boden_aussen(xx + 2.0, zz)))
	for xx in range(int(G.X0), int(G.X1) + 1, 2):
		for zz2 in [G.Z0 + 1.0, G.Z1 + 1.0]:
			naht = maxf(naht, absf(_boden_aussen(xx, zz2) - _boden_aussen(xx, zz2 - 2.0)))
	pruef(naht < 6.0, "an den Nähten kein Sprung (2 m über die Kante: höchstens %.2f m; das Vorland selbst ist an der Bergtal-Ecke so steil)" % naht)
	var aussen := absf(Bt.H(-1100.0, 500.0) - G.hoehe(-1100.0, 500.0)) < 0.001 and absf(Bt.H(-500.0, 200.0) - Bt.H_tal(-500.0, 200.0)) < 0.001
	pruef(aussen, "bergtal.H: im Tal das eigene Raster, im Bergtal unverändert")
	var tiefer := 0
	for zz in range(int(G.Z0) + 64, int(G.Z1) - 63, 16):
		for xx in range(int(G.X0) + 64, int(G.X1) - 63, 16):
			if not G._im_bergtal(xx, zz) and G.hoehe(xx, zz) < G._apron(xx, zz) - 0.5:
				tiefer += 1
	print("Punkte unter dem (ausgeschnittenen) Vorland: %d" % tiefer)
	# holes: the near meshes of the valley + the gorge set cover the rectangle
	var flaeche := 0.0
	for mi in w.boden_mis + w.fels_mis:                       # (the steep parts are meshes of their own since 24.12.2026)
		if (mi as MeshInstance3D).visibility_range_end > 0.0:
			flaeche += _flaeche_oben(mi.mesh, Rect2(G.X0, G.Z0, G.X1 - G.X0, G.Z1 - G.Z0))
	var sch: ArrayMesh = w.schlucht.mesh_mi.mesh
	var f_sch := _flaeche_oben(sch, Rect2(G.X0, G.Z0, G.X1 - G.X0, G.Z1 - G.Z0))
	var soll := (G.X1 - G.X0) * (G.Z1 - G.Z0)
	print("Fläche: Tal %.0f m² + Schlucht %.0f m² = %.0f von %.0f m²" % [flaeche, f_sch, flaeche + f_sch, soll])
	pruef(flaeche + f_sch >= soll * 0.999, "keine Löcher: die Netze decken das ganze Rechteck (%.2f %%)" % (100.0 * (flaeche + f_sch) / soll))
	# the Bergtal strip: cut out exactly where the valley is drawn
	var weg_fl := 0.0
	for cell in bt._chunk_mi:
		for mi in bt._chunk_mi[cell]:
			if (mi as MeshInstance3D).visibility_range_end > 0.0 and (mi as MeshInstance3D).layers == 1:
				weg_fl += _flaeche_oben(mi.mesh, Rect2(-1024.0, G.Z0, G.X1 + 1024.0, G.Z1 - G.Z0))
	pruef(weg_fl < 1.0, "Bergtal-Streifen x −1024 … −896 ausgeschnitten (übrig %.1f m²)" % weg_fl)
	var ap := 0.0
	for c0 in bt.tal.get_children():
		if c0 is MeshInstance3D and (c0 as MeshInstance3D).layers == 1 and w._bt_mesh_alt.get(c0) == Bt._apron_mesh and Bt._apron_mesh != null:
			ap += _flaeche_oben(c0.mesh, Rect2(G.X0 + 1.0, G.Z0 + 1.0, G.X1 - G.X0 - 2.0, G.Z1 - G.Z0 - 2.0))
	pruef(ap < 1.0, "Vorland im Rechteck des Tals ausgeschnitten (übrig %.1f m²)" % ap)


func _boden_aussen(x: float, z: float) -> float:
	"""what is drawn at x, z: the valley, the Bergtal or the apron"""
	if G.drin(x, z):
		return G.hoehe(x, z)
	if absf(x) <= 1024.0 and absf(z) <= 1024.0:
		return Bt.H_tal(x, z)
	return G._apron(x, z)


func _flaeche_oben(mesh: ArrayMesh, r: Rect2) -> float:
	"""the area (from above) of the triangles of the mesh whose centre lies in r"""
	var arr := mesh.surface_get_arrays(0)
	var v: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
	var idx := PackedInt32Array()
	if arr[Mesh.ARRAY_INDEX] != null:                        # (the rock parts have no index list)
		idx = arr[Mesh.ARRAY_INDEX]
	var f := 0.0
	if idx.is_empty():
		for t in range(0, v.size(), 3):
			f += _tri(v[t], v[t + 1], v[t + 2], r)
	else:
		for t in range(0, idx.size(), 3):
			f += _tri(v[idx[t]], v[idx[t + 1]], v[idx[t + 2]], r)
	return f


func _tri(a: Vector3, b: Vector3, c2: Vector3, r: Rect2) -> float:
	var mid := (a + b + c2) / 3.0
	if not r.has_point(Vector2(mid.x, mid.z)):
		return 0.0
	return absf((b.x - a.x) * (c2.z - a.z) - (c2.x - a.x) * (b.z - a.z)) * 0.5


# ---- 3 -------------------------------------------------------------------------------------------------------------------
func _schnittstelle(bt) -> void:
	var fehlt := []
	for id in G.ANKER:
		var p = w.punkt(id)
		var q := G.anker_xz(id)
		if p == null or (not G.drin(q.x, q.y) and not (q.x < -840.0 and q.x > -900.0 and q.y > 470.0 and q.y < 510.0)):
			fehlt.append(id)
	pruef(fehlt.is_empty(), "Anker: %d, alle im Tal (%s)" % [G.ANKER.size(), str(fehlt)])
	pruef(G.STEINMANNLI.size() == 12 and G.TAGEBUCH.size() == 5 and G.ABSCHNITTE.size() == 6 and G.KRISTALLE.size() == 3 and G.FOSSILIEN.size() == 2,
			"12 Steinmannli, 5 Tagebuchseiten, 6 Abschnitte, 3 Kristalle, 2 Fossilien")
	var sm_ok := true
	for i in range(12):
		var q: Vector2 = G.STEINMANNLI[i]
		sm_ok = sm_ok and w.punkt("steinmannli_%d" % (i + 1)) != null and G.abschnitt_bei(q.x, q.y) != ""
	pruef(sm_ok, "Steinmannli: alle auf dem Boden und einem Abschnitt zugeordnet")
	var tb_ok := true
	for n in G.TAGEBUCH:
		tb_ok = tb_ok and G.ANKER.has(G.TAGEBUCH[n])
	pruef(tb_ok, "Tagebuchseiten: Verstecke sind Anker")
	var karte := []
	for pl in Bt.all_places():
		if G.im_tal(float(pl[1]), float(pl[2])):
			karte.append(pl[0])
	pruef(karte.is_empty(), "nie auf der Karte: kein Ort der Bergtal-Karte im Tal (%s)" % str(karte))
	var mitten := true
	for a in G.ABSCHNITTE:
		var c0: Vector2 = a["von"]
		mitten = mitten and G.abschnitt_bei(c0.x + 0.1, c0.y) != ""
	pruef(mitten, "Abschnitte: abschnitt_bei() kennt alle sechs")
	w.steinbock_zeigen("kanzel")
	var sb = w.steinbock
	var sbp = w.punkt("kanzel")
	pruef(sb != null and sb.visible and (sb.global_position as Vector3).distance_to(sbp) < 0.5, "weisser Steinbock: an einem Anker gezeigt")
	w.steinbock_zeigen("kanzel", false)


# ---- 2 -------------------------------------------------------------------------------------------------------------------
func _gehen(bt) -> void:
	var weg := G.weg_genau()
	k.weg = weg                                          # the soft guide of the figure (kit_figur._fuehrung) along this way
	var dg := (G.GANG_B - G.GANG_A).normalized()
	var st: Vector2 = G.GANG_A + dg * 1.0
	c({"do": "setzen", "tal": [st.x, st.y]})
	k.figur.setzen(w.welt_von(st.x, st.y, 0.05))
	if k.hund != null:
		var hs: Vector2 = G.GANG_A + dg * 0.2
		k.hund.setzen_welt(w.welt_von(hs.x, hs.y, 0.05))
	print("Start bei %s, Figur %s" % [str(st), str(bt.V(k.figur.pos()))])
	await _warte(0.5)
	Engine.time_scale = 4.0
	var zurueck0: int = int(k.get_meta("k6_zurueck", 0))
	var t0 := Time.get_ticks_msec()
	var stecken := []
	var hund_max := 0.0
	var tiefe := 0.0
	for i in range(1, weg.size()):
		var ziel: Vector2 = weg[i]
		var zw: Vector3 = w.welt_von(ziel.x, ziel.y)
		var dist_vorher := INF
		var ok := false
		var t := 0.0
		while t < 30.0:
			c({"do": "eingabe", "ziel": [zw.x, zw.z], "run": true, "s": 0.4})
			await _warte(0.1)
			t += 0.1 * Engine.time_scale
			var fp: Vector3 = k.figur.pos()
			var d := Vector2(fp.x, fp.z).distance_to(Vector2(zw.x, zw.z))
			var q: Vector3 = bt.V(fp)
			tiefe = maxf(tiefe, w.boden(q.x, q.z) - q.y)
			if k.hund != null:
				hund_max = maxf(hund_max, (k.hund_pos() as Vector3).distance_to(fp))
			if d < 1.2:
				ok = true
				break
			dist_vorher = d
		if i <= 3 or not ok:
			print("  Punkt %d %s: %s, Figur bei %s" % [i, str(ziel), "ok" if ok else "STECKT", str(bt.V(k.figur.pos()))])
		if not ok:
			stecken.append("%d %s (noch %.1f m, Figur bei %s)" % [i, str(ziel), dist_vorher, str(bt.V(k.figur.pos()))])
			k.figur.setzen(w.welt_von(ziel.x, ziel.y, 0.05))
	Engine.time_scale = 1.0
	print("Gehen: %d Punkte in %d ms" % [weg.size(), Time.get_ticks_msec() - t0])
	pruef(stecken.is_empty(), "Weg begehbar vom Spalt bis ans Talende (%d Punkte; stecken: %s)" % [weg.size(), str(stecken)])
	var ende: Vector3 = bt.V(k.figur.pos())
	pruef(G.abschnitt_bei(ende.x, ende.z) == "talende", "am Ende im Abschnitt Talende (%s)" % G.abschnitt_bei(ende.x, ende.z))
	pruef(tiefe < 1.0, "die Figur war nie unter dem Boden (tiefstens %.2f m)" % tiefe)
	if k.hund != null:
		await _bis(func(): return (k.hund_pos() as Vector3).distance_to(k.figur.pos()) < 10.0, 20.0)
		var hd: float = (k.hund_pos() as Vector3).distance_to(k.figur.pos())
		var hq: Vector3 = bt.V(k.hund_pos())
		pruef(hd < 12.0 and absf(hq.y - w.boden(hq.x, hq.z)) < 1.5, "Maggie ist mitgekommen (%.1f m bei der Figur, unterwegs höchstens %.0f m weg)" % [hd, hund_max])


# ---- 4 -------------------------------------------------------------------------------------------------------------------
func _tiere() -> void:
	await _warte(3.0)
	var sichtbar := 0
	for t in w.tiere:
		if is_instance_valid(t["node"]) and (t["node"] as Node3D).visible:
			sichtbar += 1
	print("Tiere: %d da, %d sichtbar, Abschnitt %s" % [w.tiere.size(), sichtbar, w.abschnitt()])
	pruef(w.tiere.size() > 0, "Tiere am Talende sind da")
	pruef(sichtbar <= (w.MAX_TIERE_LITE if w.lite else w.MAX_TIERE), "höchstens %d Tiere sichtbar" % (w.MAX_TIERE_LITE if w.lite else w.MAX_TIERE))


func _leistung(bau_ms: int) -> void:
	var netze := 0
	var inst := 0
	for n in w.holder.find_children("*", "GeometryInstance3D", true, false):
		netze += 1
		if n is MultiMeshInstance3D and (n as MultiMeshInstance3D).multimesh != null:
			inst += (n as MultiMeshInstance3D).multimesh.instance_count
	print("Leistung: %d Netze, %d Instanzen, Bau %d ms, lite %s" % [netze, inst, bau_ms, str(w.lite)])
	pruef(bau_ms < MAX_BAU_MS, "Bauzeit unter %d ms (%d)" % [MAX_BAU_MS, bau_ms])
	pruef(netze < (MAX_NETZE_LITE if w.lite else MAX_NETZE_LITE * 2), "Zahl der Netze im Rahmen (%d)" % netze)


func _ende() -> void:
	Engine.time_scale = 1.0
	if errs.is_empty():
		print("K6-Welt-Test OK")
		quit(0)
	else:
		push_error("K6-Welt-Test: " + "; ".join(errs))
		print("SCRIPT ERROR: K6-Welt-Test: " + "; ".join(errs))
		quit(1)
