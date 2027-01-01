extends SceneTree
## Bergtal im Stil von Kapitel 7 (bergtal_stil.gd) ist NUR das Fenster des Spielers, ohne Bild geprüft:
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/bergtal_stil_test.gd" -- --no-update --no-tour
## main.env, Sonne und Nebel mit und ohne Stil gleich (alle Werte); cams[0], cams[1] und Wärmebild haben nie die Umgebung des Fensters;
## Dichte und Höhe des Nebels im Fenster wie in main.env; aus bei «einfach», Lite, Nacht, Regen, in Räumen, im Kapitel und im
## Horror-Modus; die vier Jahreszeiten und ein Wechsel der Szene lassen nichts zurück; kein neuer Halm und keine neue Blume auf Ebene 1,
## keine näher als 26 m am Lagerplatz; die Büschel, Blumen und Steine von boden_nah.gd sind mit und ohne Stil dieselben.
## Ende: «Bergtal-Stil-Test OK» oder «SCRIPT ERROR: Bergtal-Stil-Test: …».

const Stil = preload("res://scripts/bergtal_stil.gd")
var errs: Array = []
var m = null


func _init() -> void:
	_lauf.call_deferred()


func pruef(ok: bool, was: String) -> void:
	print(("ok   " if ok else "FEHL ") + was)
	if not ok:
		errs.append(was)


func _warte(s: float) -> void:
	await create_timer(s, true, false, true).timeout


func _bis(cond: Callable, secs: float) -> bool:
	var t := 0.0
	while t < secs:
		if cond.call():
			return true
		await _warte(0.1)
		t += 0.1
	return cond.call()


func bt():
	return m.scenes.data.get("bergtal", null)


func stil():
	return bt().tal.get_node_or_null("bergtal_stil") if bt() != null and is_instance_valid(bt().tal) else null


func _werte(e: Environment) -> Dictionary:
	var out := {}
	for p in e.get_property_list():
		if int(p["usage"]) & PROPERTY_USAGE_STORAGE and not str(p["name"]) in ["resource_name", "resource_path", "script", "resource_local_to_scene"]:
			out[str(p["name"])] = e.get(p["name"])
	return out


func _stunde(h: float, wetter := "clear") -> void:
	m.weather = wetter
	m.set_hour(h)
	m._sun_cache = [-1.0, Vector2.ZERO]
	m._update_sky()


func _aussen() -> void:
	var p: Vector2 = bt().spot_xz
	bt().orte.control({"what": "cam", "from": [p.x - 45.0, 2.0, p.y + 60.0], "to": [p.x - 60.0, 1.0, p.y + 90.0]})


func _aus_ist(was: String) -> void:
	stil().sofort()
	pruef(m.view_cam.environment == null and stil().kraft == 0.0 and _satt() == 0.0, was + ": Fenster wie bisher")


func _satt() -> float:
	var s := 0.0
	for mt in stil().boden_mats():
		var v = mt.get_shader_parameter("fenster_satt")
		s = maxf(s, float(v) if v != null else 0.0)
	return s


func _nah_stand() -> Array:
	var nah = bt().tal.get_node_or_null("boden_nah")
	if nah == null:
		return []
	nah.fill_now()
	var n := [0, 0]
	for k in nah.cells:
		for x in nah.cells[k]:
			n[0] += 1
			n[1] += x.multimesh.instance_count
			if x.layers != 1:
				n[0] += 1000000
	return [n, nah._dichte, nah._flowers]


func _jahr(j: String) -> void:
	m.bt_spot = "huette"
	m.set_bt("bt_season", j)
	if m.scene != "bergtal":                                    # (the start is another place)
		m.set_scene("bergtal")
	await _bis(func(): return stil() != null and bt().season == j, 60.0)
	if bt() == null:
		pruef(false, j + ": Bergtal geladen")
		return
	await _warte(0.5)
	_stunde(11.0)
	_aussen()
	pruef(stil() != null and bt().season == j, j + ": Stil angelegt")
	if stil() == null:
		return
	Stil.test_aus = true
	stil().sofort()
	var nah0 := _nah_stand()
	var env0 := _werte(m.env)
	var sonne0 := [m.sun.light_energy, m.sun.light_color, m.sun.rotation]
	Stil.test_aus = false
	stil().sofort()
	var st = stil()
	pruef(st.kraft == 1.0 and m.view_cam.environment != null and m.view_cam.environment != m.env, j + ": eigene Umgebung im Fenster")
	pruef(_werte(m.env) == env0 and [m.sun.light_energy, m.sun.light_color, m.sun.rotation] == sonne0, j + ": main.env und Sonne unverändert")
	if m.view_cam.environment == null:
		return
	var u: Environment = m.view_cam.environment
	var anders := []
	var w := _werte(u)
	for k in w:
		if w[k] != env0[k]:
			anders.append(k)
	pruef(anders.all(func(k): return k in ["ambient_light_energy", "ambient_light_color", "tonemap_exposure", "fog_light_color"]), "%s: nur Licht und Farben verschoben (%s)" % [j, anders])
	for i in range(m.cams.size()):
		pruef(m.cams[i].environment != u and (int(m.cams[i].cull_mask) & (128 | 1024)) == 0, "%s: Kamera %d hat nicht das Licht des Fensters und sieht die Ebenen 128 und 1024 nicht" % [j, i])
	var ex: Node = load("res://scripts/erkunden_extras.gd").new()      # the saved photo of the photo mode: like the window, without helper marks
	ex.main = m
	var fk := Camera3D.new()
	ex.foto_kamera(fk)
	pruef(fk.environment == u and (int(fk.cull_mask) & 1024) != 0 and (int(fk.cull_mask) & 128) == 0, j + ": Foto mit Licht und Pflanzen des Fensters, ohne Hilfsmarken")
	fk.free()
	ex.free()
	var fremd: Array = m.find_children("*", "GeometryInstance3D", true, false).filter(func(n): return (int(n.layers) & 1024) != 0 and n.get_parent().get_script() != preload("res://scripts/bergtal_stil_flora.gd") and n != m.natur._dunst and n != m.himmel.flaeche and n != m.himmel.glut and not n.get_parent() in [m.schnee._aussen, m.schnee._innen])
	pruef(fremd.is_empty(), "%s: nur Pflanzen, Dunst, Himmel und Schnee des Fensters auf der Foto-Ebene (%s)" % [j, fremd.map(func(n): return str(n.get_path()))])   # (flora of the season before may still be on its way out)
	pruef(_nah_stand() == nah0, j + ": Büschel, Blumen und Steine von boden_nah gleich")
	if j == "winter":
		pruef(is_equal_approx(u.ambient_light_energy, m.env.ambient_light_energy) and u.tonemap_exposure <= m.env.tonemap_exposure and _satt() == 0.0,
				"winter: nicht heller, kein satteres Grün")
	else:
		pruef(_satt() > 0.1, j + ": satteres Grün im Fenster")
	if j == "winter":
		pruef(st.flora == null, j + ": keine neuen Pflanzen")
	else:
		st.flora.alles_jetzt()
		var falsch := 0
		var zu_nah := 0
		for k in st.flora.felder:
			for vi in st.flora.felder[k]:
				falsch += 1 if vi.layers != (128 | 1024) or vi.cast_shadow != GeometryInstance3D.SHADOW_CASTING_SETTING_OFF else 0
				for i in range(vi.multimesh.instance_count):
					var o: Vector3 = vi.multimesh.get_instance_transform(i).origin
					zu_nah += 1 if Vector2(o.x, o.z).distance_to(bt().spot_xz) < 26.0 else 0
		pruef(st.flora.n_blumen == 0 if j == "herbst" else st.flora.n_blumen > 20, "%s: %d Blumen mehr" % [j, st.flora.n_blumen])
		pruef(st.flora.n_halme > 100 and falsch == 0 and zu_nah == 0, "%s: %d Büschel mehr, alle auf den Ebenen 128 und 1024, ohne Schatten (%d falsch), keine am Lagerplatz (%d)" % [j, st.flora.n_halme, falsch, zu_nah])
	# summing up: many pictures later the same values
	var vorher := _werte(u)
	for i in range(20):
		st._process(0.016)
	pruef(_werte(m.view_cam.environment) == vorher or m.view_cam.environment.ambient_light_energy < m.env.ambient_light_energy * 2.1, j + ": nichts summiert sich")


func _lauf() -> void:
	m = load("res://main.tscn").instantiate()
	root.add_child(m)
	current_scene = m
	await _bis(func(): return m.scenes != null and m.get_child_count() > 20, 30.0)
	for i in range(10):
		await process_frame
	m.auto_perf = false
	m.set_grafik_mode("normal")                                 # (without a graphics card it starts in Lite: no style there)
	m._set_quality("medium")
	m._set_speed(0.0)
	m.bt_events = false
	for j in ["fruehling", "herbst", "winter", "sommer"]:
		await _jahr(j)
	if stil() == null:
		_ende()
		return
	# off
	_stunde(23.5)
	_aus_ist("Nacht")
	for w in ["rain", "fog", "snow"]:
		_stunde(11.0, w)
		_aus_ist("Wetter " + w)
	_stunde(11.0)
	stil().sofort()
	pruef(m.view_cam.environment != null, "klar: wieder an")
	for r in bt().orte.INSIDE:
		var xf: Transform3D = bt().orte._xf.get(r[1], Transform3D())
		m.view_cam.global_position = bt().W(xf * Vector3(float(r[2]), float(r[3]), float(r[4])))
		pruef(stil().innen(m.view_cam.global_position), "%s: als Raum erkannt" % r[0])
		_aus_ist(str(r[0]))
	_aussen()
	m._set_quality("simple")
	if stil() != null:
		_aus_ist("Qualität «einfach»")
	else:
		pruef(m.view_cam.environment == null, "Qualität «einfach»: kein Stil")
	m._set_quality("medium")
	m.set_bt("bt_season", "sommer")
	await _bis(func(): return stil() != null, 60.0)
	_stunde(11.0)
	_aussen()
	stil().sofort()
	pruef(m.view_cam.environment != null, "wieder «mittel»: an")
	m.horror.running = true
	_aus_ist("Horror-Modus")
	m.horror.running = false
	stil().sofort()
	# a chapter in the same valley
	m.control({"action": "kit", "do": "start", "kapitel": 1, "rolle": "enkelin", "name": "Test", "touch": false, "kette": false, "speichern": false})
	await _bis(func(): return m.kit != null and m.kit.running and m.kit.phase in ["film", "spiel"], 120.0)
	pruef(m.kit.running, "Kapitel 1 läuft")
	await _warte(0.5)
	if stil() != null:
		pruef(not stil().moeglich() and stil()._umg == null and _satt() == 0.0, "im Kapitel: dieser Stil ist aus")
	m.kit.stop()
	await _bis(func(): return not m.kit.running, 30.0)
	# the scene goes: nothing stays
	m.set_scene("bergtal")
	await _warte(1.0)
	_stunde(11.0)
	_aussen()
	stil().sofort()
	if stil().flora != null:
		var mt = stil().flora._mat
		var mh = stil().flora._mat_h
		m.set_scene("camping")
		await _warte(1.0)
		pruef(m.view_cam.environment == null and not m.ground_mats.has(mt) and not m.ground_mats.has(mh) and not m.wind_fx.blade_mats.has(mt), "andere Szene: nichts zurückgelassen")
	_ende()


func _ende() -> void:
	if errs.is_empty():
		print("Bergtal-Stil-Test OK")
		quit(0)
	else:
		for e in errs:
			printerr("SCRIPT ERROR: Bergtal-Stil-Test: ", e)
		quit(1)
