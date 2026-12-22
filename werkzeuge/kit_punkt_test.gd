extends SceneTree
## Leuchtender Punkt und «Zum nächsten Abschnitt springen» in allen Schritten der 6 Kapitel («Die Karte des Grossvaters»,
## Bildprüfung 22.12.2026) – mit der echten Welt, ohne Bild:
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/kit_punkt_test.gd" -- --no-update --no-tour
## Je Schritt mit Ziel (und je Zwischenziel «ueber»):
##   H  Höhe: der Ring liegt auf der Fläche, auf der man dort steht (Block, Steg, Brücke, Dachboden) – nicht darunter im Fels
##   F  freie Sicht: aus mindestens 2 von 12 Richtungen sieht man aus 1.6 bis 3 m Ring oder Lichtstrahl (echte Netze + Boden)
##   R  Ring und Strahl an jedem Ziel, zu dem man geht (auch «aktion:» / «fund:»); nur Maggies Fenster ist ein Punkt in der Luft
##   S  «Abschnitt springen» schliesst den Schritt ab (auch Schloss, Mauer, Skizze) und der Punkt bleibt nicht am alten Ort
## Dazu: Rätsel nach dem Springen wirklich gelöst, Hinweis «Hinsetzen», Film nach dem Hinsetzen, Kapitelwähler bei wenig Höhe.
## Lokal nur ein Teil: TEST_PUNKT_KAPITEL=1,3 (0 = nur der Kapitelwähler). Ende: «Punkt-Test OK» oder «SCRIPT ERROR: Punkt-Test: …».

const OHNE_ORT := ["aktion:haengen", "aktion:festhalten", "aktion:foto"]     # done where one is: no marker

var errs: Array = []
var m = null
var k = null
var _netze: Array = []                # [MeshInstance3D, world AABB]
var _tri := {}
var _tri_leer := 0
var n_punkte := 0


func _init() -> void:
	_lauf.call_deferred()


func _warte(s: float) -> void:
	await create_timer(s, true, false, true).timeout


func c(d: Dictionary) -> Dictionary:
	d["action"] = "kit"
	return m.control(d)


func pruef(ok: bool, was: String) -> void:
	if not ok:
		errs.append(was)
	print(("ok   " if ok else "FEHL ") + was)


func _bis(cond: Callable, secs: float) -> bool:
	var t := 0.0
	while t < secs:
		if cond.call():
			return true
		await _warte(0.05)
		t += 0.05
	return cond.call()


func _bereit() -> bool:
	"""skip films and cards until the game waits at a goal (false = the chapter is over)"""
	for i in range(1200):
		if not k.running or str(k.phase) == "ende":
			return false
		if k.hud.wahl_offen():
			c({"do": "wahl", "ids": ["seil", "stirnlampe", "kompass"]})
		elif str(k.phase) == "film":
			c({"do": "skip"})
		elif str(k.phase) == "spiel":
			if k.schritt.is_empty() and str(k.ziel_text) != "":
				return false                                 # (after the last step)
			if k.schritt.has("ziel"):
				return true
		await process_frame
	return false


func szene() -> String:
	return str(k.daten.SZENEN[k.szene_i]["id"])


# ---- free view -------------------------------------------------------------------------------------------------------------
func _netze_sammeln() -> void:
	_netze.clear()
	var weg: Array = [k._marker, k.figur.a, k.hund]
	for p in k.personen.values():
		weg.append(p)
	if m.visitors != null:
		weg.append(m.visitors)
	for n in root.find_children("*", "MeshInstance3D", true, false):
		var mi: MeshInstance3D = n
		if mi.mesh == null or not mi.is_visible_in_tree():
			continue
		var fremd := false
		for w in weg:
			fremd = fremd or (w != null and is_instance_valid(w) and (w == mi or (w as Node).is_ancestor_of(mi)))
		if fremd:
			continue
		var bb: AABB = mi.global_transform * mi.get_aabb()
		if bb.get_longest_axis_size() > 60.0:               # (the big ground: ground_y)
			continue
		var mt = mi.material_override if mi.material_override != null else (mi.mesh.surface_get_material(0) if mi.mesh.get_surface_count() > 0 else null)
		if mt is BaseMaterial3D and (mt as BaseMaterial3D).transparency == BaseMaterial3D.TRANSPARENCY_ALPHA:
			continue
		if mt is ShaderMaterial and (mt as ShaderMaterial).shader != null and ((mt as ShaderMaterial).shader.code.contains("ALPHA") or (mt as ShaderMaterial).shader.code.contains("blend_")):
			continue
		_netze.append([mi, bb])


func _verdeckt(a: Vector3, b: Vector3) -> String:
	for i in range(1, 24):
		var q := a.lerp(b, float(i) / 24.0)
		if float(m.ground_y(q.x, q.z)) > q.y + 0.02:
			return "Boden"
	for e in _netze:
		if not (e[1] as AABB).intersects_segment(a, b):
			continue
		var mi: MeshInstance3D = e[0]
		if not is_instance_valid(mi):
			continue
		var id := mi.mesh.get_instance_id()
		if not _tri.has(id):
			_tri[id] = mi.mesh.get_faces()
			_tri_leer += int((_tri[id] as PackedVector3Array).is_empty())
		var F: PackedVector3Array = _tri[id]
		var inv := mi.global_transform.affine_inverse()
		var la: Vector3 = inv * a
		var lb: Vector3 = inv * b
		for j in range(0, F.size() - 2, 3):
			if Geometry3D.segment_intersects_triangle(la, lb, F[j], F[j + 1], F[j + 2]) != null:
				return str(mi.get_path()).right(60)
	return ""


func _frei(fuss: Vector3) -> Array:
	"""[from how many of 12 directions (3 m, eye height) one sees the ring or the beam, what hides it]"""
	var n := 0
	var wer := ""
	for i in range(12):
		var a := TAU * i / 12.0
		var frei := false
		for blick in [[3.0, 1.6], [1.6, 1.6], [1.6, 0.5]]:       # (1.6 m: in a hut, a gully, the crawling passage)
			var von := fuss + Vector3(cos(a), 0, sin(a)) * float(blick[0])
			var g := float(m.ground_y(von.x, von.z))
			von.y = (g if absf(g - fuss.y) < 2.5 else fuss.y) + float(blick[1])
			for h in [0.1, 0.8, 1.6, 2.4]:
				var w := _verdeckt(von, fuss + Vector3(0, h, 0)) if not frei else ""
				frei = frei or w == ""
				if w != "" and not w in wer:
					wer += w + " · "
		n += int(frei)
	return [n, wer]


func _punkt_pruefen(was: String) -> void:
	var zp = k.ziel_welt()
	if not (zp is Vector3):
		pruef(str(k.schritt.get("bis", "")) in OHNE_ORT, "%s: kein Punkt nur, wo es keinen Ort gibt (%s)" % [was, str(k.schritt.get("bis", ""))])
		return
	if k.k3 != null and k.k3.has_method("kein_marker") and k.k3.kein_marker():
		return
	n_punkte += 1
	var fuss: Vector3 = k.marker_fuss(zp)
	var g: float = m.ground_y(zp.x, zp.z)
	if k.steuer_maggie and not k.maggie_gesteuert:
		pruef(fuss != zp or zp.y < g, "%s: Maggies Ziel: Ring am Boden oder Punkt im Fenster" % was)
		return
	var see: bool = bool(k.schritt.get("floss", false))      # the raft: on the water, the ground is the bottom of the lake
	var soll: float = k.par.y_welt(k.k3.wl) if see else g
	pruef(absf(fuss.y - 0.05 - soll) < 0.35, "%s H: Ring %.2f m über der Fläche" % [was, fuss.y - soll])
	await process_frame
	await process_frame
	pruef(k._marker != null and (k._marker.get_node("ring") as Node3D).visible and (k._marker.get_node("beam") as Node3D).visible,
			"%s R: Ring und Strahl" % was)
	_netze_sammeln()
	var f := _frei(fuss)
	pruef(int(f[0]) >= 2, "%s F: frei aus %d von 12 Richtungen%s" % [was, int(f[0]), "" if int(f[0]) == 12 else " (sonst: %s)" % str(f[1])])


func _erwartet():
	"""where the marker of the running step belongs by its own data (null = the chapter leads it itself)"""
	if k.steuer_maggie or k.schritt.has("duft") or k.schritt.has("floss") or k.schritt.has("peilung"):
		return null
	return k._ziel_p


func _kapitel(kap: int) -> void:
	c({"do": "start", "kapitel": kap, "rolle": "enkelin", "name": "Test", "touch": false, "kette": false, "speichern": false})
	var ok: bool = await _bis(func(): return m.kit != null and m.kit.running and str(m.kit.phase) in ["film", "spiel"], 120.0)
	k = m.kit
	pruef(ok and k.kapitel == kap, "Start Kapitel %d" % kap)
	if not ok:
		return
	var n := 0
	while await _bereit():
		n += 1
		if n > 60:
			break
		await _warte(0.15)
		var st: int = k.schritt_i
		var sz: int = k.szene_i
		if str(k.phase) != "spiel" or not k.schritt.has("ziel"):
			continue
		var b := str(k.schritt.get("bis", ""))
		var was := "K%d %s %s" % [kap, szene(), b]
		var alt = k.ziel_welt()
		var e = _erwartet()
		if e is Vector3:
			pruef(alt is Vector3 and Vector2(alt.x - e.x, alt.z - e.z).length() < 0.5, "%s S: der Punkt gehört zu diesem Schritt" % was)
		k.test_frei = true                                   # (the step stays while we look)
		await _punkt_pruefen(was)
		var U: Array = k.schritt.get("ueber", [])
		for i in range(1, U.size() + 1):
			k.schritt["_ueber_i"] = i
			k._ueber_ziel()
			await _punkt_pruefen("%s [%d]" % [was, i])
		k.test_frei = false
		if k.schritt_i != st or k.szene_i != sz:
			continue
		c({"do": "abschnitt"})
		ok = await _bis(func(): return k.schritt_i != st or k.szene_i != sz or str(k.phase) != "spiel" or k.schritt.is_empty(), 4.0)
		pruef(ok, "%s S: «Abschnitt springen» geht weiter" % was)
		match b:
			"aktion:schloss":
				pruef(k.k3.schloss_auf and k.erledigt.has("schloss"), "%s S: das Schloss ist offen" % was)
			"aktion:marken":
				pruef(k.k3.gelesen.size() == 3, "%s S: alle drei Zeichen lesbar" % was)
			"aktion:duft":
				pruef(k.k3.duft.is_empty() and k.k3.ziel() == null, "%s S: Duftspur zu Ende" % was)
			"aktion:floss":
				pruef(not bool(k.k3.floss.get("an", true)) and k.k3.ziel() == null and not k.merker.has("kapitaen"), "%s S: vom Floss, kein Abzeichen geschenkt" % was)
			"aktion:mauer":
				pruef(k.erledigt.has("mauer"), "%s S: die Mauer ist offen" % was)
			"aktion:brett":
				pruef(k.k3.brett, "%s S: das Brett liegt" % was)
			"aktion:skizze":
				pruef(k.erledigt.has("skizze") and not k.k3.skizze_an, "%s S: Skizze erledigt" % was)
			"aktion:sonne":
				pruef(not k.k3.warten_an, "%s S: nicht mehr am Warten" % was)
		if not ok:
			k._naechster_schritt()
	pruef(n > 5, "Kapitel %d durch: %d Schritte" % [kap, n])
	c({"do": "stop"})
	await _warte(1.0)


func _sitzen() -> void:
	"""Kapitel 5: the hint beside Lia, and the film after it with the figure sitting beside her"""
	c({"do": "start", "kapitel": 5, "rolle": "enkelin", "name": "Test", "touch": true, "kette": false, "speichern": false, "szene": "s08_licht"})
	await _bis(func(): return m.kit.running and str(m.kit.phase) in ["film", "spiel"], 120.0)
	k = m.kit
	await _bereit()
	c({"do": "setzen", "s": 131.6, "q": -0.4})
	await _warte(0.4)
	pruef(str(k.hud._prompt.text).contains(preload("res://scripts/i18n.gd").t("Hinsetzen")), "K5: Hinweis neben Lia «%s»" % str(k.hud._prompt.text))
	c({"do": "eingabe", "mv": [0, 0], "aktion": true, "s": 0.15})
	var ok: bool = await _bis(func(): return str(k.phase) == "film", 4.0)
	await _warte(0.4)
	pruef(ok and k.k3.figur_sitzt and str(k.figur.a.idle_kind) == "sit", "K5: im Film nach «Hinsetzen» sitzt die Figur")
	c({"do": "stop"})
	await _warte(1.0)


func _waehler() -> void:
	const SS = preload("res://scripts/spielstand.gd")
	SS.set_setting("k_held", {"rolle": "enkelin", "name": "Test"})
	SS.set_setting("k_stand", [{"fertig": [1], "abzeichen": {}, "lauf": {"kapitel": 2, "szene": "s04_wasserfall", "funde": []}}])
	k = load("res://scripts/kit_abenteuer.gd").ensure(m)
	var alt: Vector2i = root.size
	var alt_f: float = root.content_scale_factor
	root.content_scale_factor = 1.0
	for g in [Vector2i(480, 270), Vector2i(640, 360), Vector2i(844, 390), Vector2i(960, 540), Vector2i(390, 844), Vector2i(1280, 800)]:
		root.size = g
		await process_frame
		c({"do": "grossvater"})
		await _warte(0.2)
		var bild := Rect2(Vector2.ZERO, root.get_visible_rect().size)
		for name in ["weiter", "zu", "held"]:
			var b = k._wahl_layer.find_child(name, true, false)
			pruef(b != null and bild.encloses((b as Control).get_global_rect()), "Kapitelwähler %s: «%s» im Bild %s" % [str(g), name, str((b as Control).get_global_rect()) if b != null else "-"])
		var sc: ScrollContainer = k._wahl_layer.find_child("scroll", true, false)
		var l6: Control = k._wahl_layer.find_child("kapitel6", true, false)
		sc.ensure_control_visible(l6)
		await process_frame
		await process_frame
		pruef(sc.get_global_rect().grow(1.0).encloses(l6.get_global_rect()) and bild.encloses(sc.get_global_rect()), "Kapitelwähler %s: Kapitel 6 erreichbar (Liste %d hoch)" % [str(g), int(sc.size.y)])
		c({"do": "waehler", "wahl": "zu"})
		await process_frame
	root.size = alt
	root.content_scale_factor = alt_f


func _lauf() -> void:
	m = load("res://main.tscn").instantiate()
	root.add_child(m)
	m.eco_idle = false
	for i in range(120):
		await process_frame
	await _warte(2.0)
	var nur := OS.get_environment("TEST_PUNKT_KAPITEL")
	var L: Array = Array(nur.split(",")) if nur != "" else ["0", "1", "2", "3", "4", "5", "6"]
	if "0" in L:
		await _waehler()
	for n in range(1, 7):
		if str(n) in L:
			await _kapitel(n)
	if "5" in L:
		await _sitzen()
	print("Punkte geprüft: %d, Netze ohne Dreiecke: %d von %d" % [n_punkte, _tri_leer, _tri.size()])
	if n_punkte > 0:
		pruef(_tri.size() > _tri_leer * 2, "echte Netze für die freie Sicht")
	if errs.is_empty():
		print("Punkt-Test OK")
		quit(0)
	else:
		for e in errs:
			push_error("Punkt-Test: " + str(e))
		print("SCRIPT ERROR: Punkt-Test: %d Fehler" % errs.size())
		quit(1)
