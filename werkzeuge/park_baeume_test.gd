extends SceneTree
## Test Bäume statt Kugeln (park_baeume.gd, Nr. haeuser-3 Punkt 3), ohne Bild:
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/park_baeume_test.gd" -- --no-update --no-inhalte
##   1. Die 3D-Bilder haben den Umriss der alten Kugeln: Breite und Höhe ±5 %
##   2. Fünf Welten, je mit MW_PARKBAEUME=alt und ohne: Hindernisse, tree_spots, info["trees"], nächste Zufallszahlen, Bodenhöhe und
##      Wärmebild gleich; je Kugelbaum genau ein neuer am selben Ort; Kugeln nur Schatten; Stamm unten im Boden
##   3. Testlauf und Prüfstand: der Knoten schaltet auf die Kugeln und wieder zurück
##   4. Jahreszeit: im Winter kahl (Tannen nicht) und ohne Früchte, die übrigen Bäume blühen wie bisher; der Schnee im Fenster
##      überzieht die alten Kugeln nicht
##   5. Leichte Fassung nur 3D-Bilder, im Winter die kahlen; Flora «alt» (--quality) baut nichts; Szenenwechsel räumt auf
## --nur <welt>: nur diese Welt in Teil 2. Ende: «Parkbaeume-Test OK» oder «SCRIPT ERROR: Parkbaeume-Test: …» (Exit-Code 0 / 1).

const Baeume = preload("res://scripts/baeume.gd")
const Flora = preload("res://scripts/flora.gd")
const Park = preload("res://scripts/park_baeume.gd")
const Bib = preload("res://scripts/bib_objekte.gd")
const WELTEN := ["hofladen", "bergdorf", "pfadilager", "festival", "ferienpark"]
const ALT_MASS := {"tanne": Vector2(4.35, 8.0), "buche": Vector2(4.4, 6.1), "ahorn": Vector2(4.4, 6.1), "esche": Vector2(4.4, 6.1),
		"obst": Vector2(2.65, 3.2), "eiche": Vector2(6.3, 7.5)}      # Umriss der alten Teile, von allen Seiten gemittelt (Eiche: über HUETTE_HOCH)
var main
var errs := []
var n_ok := 0


func ok(was: String, gut: bool) -> void:
	if gut:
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


func wait(s: float) -> void:
	await create_timer(s, true, false, true).timeout


func _bild_mass(art: String) -> Vector2:
	var im := Image.load_from_file(ProjectSettings.globalize_path("res://texturen/baum_imp_%s.webp" % art))
	im.convert(Image.FORMAT_RGBA8)
	var ii: Dictionary = Baeume.IMP[art]
	var fw := im.get_width() / Baeume.IMP_NA
	var fh := im.get_height() / Baeume.IMP_NE
	var breit := 0.0
	var hoch := 0.0
	for i in range(Baeume.IMP_NA):
		var x0 := fw
		var x1 := 0
		var y0 := fh
		for y in range(fh):
			for x in range(fw):
				if im.get_pixel(i * fw + x, y).a > 0.43:
					x0 = mini(x0, x)
					x1 = maxi(x1, x)
					y0 = mini(y0, y)
		breit += float(x1 - x0 + 1) / fw * float(ii["w"]) / Baeume.IMP_NA
		hoch += (float(ii["mid"]) + (0.5 - float(y0) / fh) * float(ii["h"])) / Baeume.IMP_NA
	return Vector2(breit, hoch) * (Park.BILD[art] as Vector2)


func _knoten() -> Array:
	return main.scene_parent.find_children("park_baeume", "", true, false).filter(func(n: Node) -> bool: return not n.is_queued_for_deletion())


func _orte() -> Array:
	"""ferienpark.gd / kompakt.gd der Szene (der Hofladen steht im Ferienpark: beide)"""
	var out := []
	for v in main.scenes.data.values():
		if v is Object and v.get("bib") != null and v.get("info") is Dictionary and v.get("rng") != null:
			out.append(v)
	return out


func _summe(v: PackedVector3Array, xf: Transform3D, s: Array) -> void:
	var a := Vector3.ZERO
	var b := 0.0
	for p in v:
		var w := xf * p
		a += w
		b += w.length_squared()
	s[0] += v.size()
	s[1] += a
	s[2] += b


func _warm() -> Array:
	"""Fingerabdruck der Netze der Bibliothek im Wärmebild (Ebene 2): je Material Punkte, Summe der Orte, Summe der Quadrate"""
	var out := {}
	var alle := []
	for o in _orte():
		alle.append_array(o.bib.root.get_children())
	for g in alle:
		if not g is GeometryInstance3D or (g as GeometryInstance3D).layers != 2:
			continue
		var mat: Material = g.material_override
		var k := str(mat.get_shader_parameter("temp")) + str(mat.get_shader_parameter("base")) if mat is ShaderMaterial else str(mat)
		if not out.has(k):
			out[k] = [0, Vector3.ZERO, 0.0]
		var netz: Mesh = g.mesh if g is MeshInstance3D else (g.multimesh.mesh if g is MultiMeshInstance3D else null)
		if netz == null:
			continue
		var v := PackedVector3Array()
		for i in range(netz.get_surface_count()):
			v.append_array(netz.surface_get_arrays(i)[Mesh.ARRAY_VERTEX])
		if g is MeshInstance3D:
			_summe(v, g.transform, out[k])
		else:
			var kasten := PackedVector3Array()           # die Lagen genügen: das Netz selbst zählt mit seiner Grösse
			for i in range(0, v.size(), maxi(1, v.size() / 6)):
				kasten.append(v[i])
			for i in range(g.multimesh.instance_count):
				_summe(kasten, g.multimesh.get_instance_transform(i), out[k])
				out[k][0] += v.size()
	var l := out.values()
	l.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0] or (a[0] == b[0] and a[2] < b[2]))
	return l


func _gleich(a: Array, b: Array) -> bool:
	if a.size() != b.size():
		return false
	for i in range(a.size()):
		if a[i][0] != b[i][0] or (a[i][1] as Vector3).distance_to(b[i][1]) > 1e-4 * (1.0 + (a[i][1] as Vector3).length()) + 0.5 \
				or absf(a[i][2] - b[i][2]) > 1e-5 * (1.0 + absf(a[i][2])):
			print("    verschieden: ", a[i], " / ", b[i])
			return false
	return true


func _stand() -> Dictionary:
	var o := _orte()
	var hind := []
	for h in main.obstacles:
		hind.append([(h["c"] as Vector2).snapped(Vector2.ONE * 0.001), h.get("r", 0.0), h.get("h", Vector2.ZERO), snappedf(float(h.get("ht", 0.0)), 0.001), h["po"]])
	var boden := []
	for i in range(40):
		boden.append(snappedf(float(main.ground_y(-100.0 + i * 5.0, 60.0 - i * 3.0)), 0.001))
	return {"hind": hind, "spots": main.tree_spots.duplicate(true), "trees": o.map(func(x): return x.info.get("trees", -1)), "rng": o.map(func(x): return x.rng.state), "rng_s": main.scenes.rng.state,
			"boden": boden, "warm": _warm(), "stats": o.map(func(x): 
				var st: Dictionary = x.bib.stats.duplicate()
				st.erase("nets")                                 # Astloch und Baumhütte liegen in eigenen Netzen fürs Wärmebild (wie die Häuser)
				return st)}


func _bauen(w: String, alt: bool) -> void:
	OS.set_environment("MW_PARKBAEUME", "alt" if alt else "")
	seed(4711)                                           # einzelne Dinge im Bergtal würfeln mit dem gemeinsamen Zufall
	main.set_scene(w)
	await process_frame


func _welt(w: String) -> void:
	await _bauen(w, true)
	var a := _stand()
	ok(w + " alt: kein neuer Baum", _knoten().is_empty())
	await _bauen(w, false)
	var b := _stand()
	for k in a:
		if k == "warm":
			ok("%s: Wärmebild gleich (%d Materialien)" % [w, a[k].size()], _gleich(a[k], b[k]))
		else:
			ok("%s: %s gleich" % [w, k], str(a[k]) == str(b[k]))
			if str(a[k]) != str(b[k]):
				print("    Länge ", a[k].size(), " / ", b[k].size())
				for i in range(mini(a[k].size(), b[k].size())):
					if str(a[k][i]) != str(b[k][i]):
						print("    verschieden bei ", i, ": ", a[k][i], " / ", b[k][i])
	var kn := _knoten()
	ok(w + ": ein Knoten je Ort mit Bäumen (%d)" % kn.size(), kn.size() == (2 if w == "hofladen" else 1))
	for p in kn:
		_baeume(w, p)


func _baeume(w: String, p) -> void:
	var alte := 0
	var orte := {}
	var schatten := true
	for e in p._alte:
		var g: GeometryInstance3D = e[0]
		schatten = schatten and (not g.visible or g.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY)
		if g is MultiMeshInstance3D:
			alte += g.multimesh.instance_count
			for i in range(g.multimesh.instance_count):
				orte[g.multimesh.get_instance_transform(i).origin.snapped(Vector3.ONE * 0.01)] = true
		else:
			alte += 1
			orte[g.transform.origin.snapped(Vector3.ONE * 0.01)] = true
	var bilder := 0
	var nahe := 0
	var am_ort := true
	var weit := true                                     # die 3D-Bilder sieht man, so weit die Kugeln zu sehen waren
	for g in p.get_children():
		if g is MultiMeshInstance3D and g.has_meta("flora_teil"):
			var t := str(g.get_meta("flora_teil"))
			bilder += g.multimesh.instance_count if t == "baum_fern" else 0
			weit = weit and (t != "baum_fern" or (g.visibility_range_begin == 0.0 and (g.visibility_range_end == 0.0 or g.visibility_range_end >= 320.0)))
			nahe += g.multimesh.instance_count if t == "baum_karten" else 0
			for i in range(g.multimesh.instance_count):
				var o: Vector3 = g.multimesh.get_instance_transform(i).origin
				am_ort = am_ort and (orte.has(o.snapped(Vector3.ONE * 0.01)) or orte.has((o - Vector3(0, Park.HUETTE_HOCH, 0)).snapped(Vector3.ONE * 0.01)))
	ok("%s: je Kugelbaum ein neuer (%d, nah %d, fern %d)" % [w, alte, nahe, bilder], alte > 0 and alte == bilder and alte == nahe)
	ok(w + ": am selben Ort", am_ort)
	ok(w + ": 3D-Bilder in jeder Entfernung", weit)
	ok(w + ": die Kugeln werfen nur noch Schatten", schatten)
	ok(w + ": höchstens 16 Farben", p.groups.all(func(g): return g[0].size() <= 16))


func _umschalten() -> void:
	var p = _knoten()[0]
	for was in ["testrun", "pruef"]:
		main.get(was).running = true
		p._stand()
		var kugeln: bool = p.alt and p._alte.all(func(e): return e[0].visible == e[3] and e[0].cast_shadow == e[2] and e[0].material_override == e[1])
		var weg: bool = p._schoene.all(func(g): return not g.visible) and p._fruechte.all(func(g): return not g.visible)
		main.get(was).running = false
		p._stand()
		ok("%s läuft: Kugeln da, neue Bäume weg" % was, kugeln and weg)
		ok("%s fertig: neue Bäume wieder da" % was, not p.alt and p._schoene.all(func(g): return g.visible))


func _karte(p, art: String) -> ShaderMaterial:
	for g in p.groups:
		for m: ShaderMaterial in g[1]:
			if m.has_meta("kahl_art") and m.get_meta("kahl_art") == art:
				return m
			if p.stufe == "lite" and m.shader.resource_path.ends_with("baum_fern.gdshader") and str(m.get_shader_parameter("imp_tex").resource_path).contains("imp_" + art):
				return m
	return null


func _tag(d: int) -> void:
	main.jahreszeiten.set_mode({15: "winter", 115: "fruehling", 196: "sommer", 288: "herbst"}[d])
	main.colors._tag = -1
	main._update_sky()
	for k in _knoten():
		k._stand()


func _werte(p, name: String) -> Array:
	var fm: ShaderMaterial = p._farben[p._farben.keys().filter(func(k): return k.begins_with(name))[0]]
	return [float(fm.get_shader_parameter("bare")), float(fm.get_shader_parameter("blossom")), fm.get_shader_parameter("color")]


func _run() -> void:
	await wait(2.0)
	main.eco_idle = false
	main._check_active()
	main.auto_perf = false
	main.set_grafik_mode("normal")
	main._set_quality("medium")
	OS.set_environment("MW_SCHNEE", "alt")               # der Schnee kommt unten gezielt (schnee_dinge.gd)
	for art in ALT_MASS:
		var m := _bild_mass(art)
		var s: Vector2 = ALT_MASS[art]
		ok("Umriss %s: %.2f × %.2f m statt %.2f × %.2f" % [art, m.x, m.y, s.x, s.y], absf(m.x / s.x - 1.0) <= 0.05 and absf(m.y / s.y - 1.0) <= 0.05)
	var a := OS.get_cmdline_user_args()
	var nur: String = a[a.find("--nur") + 1] if "--nur" in a else ""
	await _bauen("hofladen", true)                        # der allererste Bau einer Sitzung zählt nicht mit
	for w in WELTEN:
		if nur == "" or w == nur:
			await _welt(w)
	if nur != "":
		_ende()
		return
	_umschalten()
	# ---- Jahreszeit (die letzte Welt: Ferienpark mit allen Arten)
	var p = _knoten()[0]
	var modus: String = main.jahreszeiten.mode
	var laub: Array = main.foliage_mats.filter(func(fm): return bool(fm.get_meta("broad", false)))
	var unsere: Array = laub.filter(func(fm): return fm in p._farben.values() or not fm in main.scenes.fol_mats)
	ok("Laub-Farben: immer drei dazu (%d von %d)" % [unsere.size(), laub.size()], unsere.size() % 3 == 0 and unsere.size() > 0)
	_tag(196)
	ok("Sommer: Laub da, Früchte da", _werte(p, "laub")[0] == 0.0 and p._fruechte.size() > 0 and p._fruechte.all(func(g): return g.visible))
	var gruen: Color = _werte(p, "laub")[2]
	_tag(288)
	ok("Herbst: Laub anders gefärbt", (_werte(p, "laub")[2] as Color).r > gruen.r + 0.05)
	_tag(115)
	print("    Blüte: Obst ", _werte(p, "obst")[1], ", Laub ", _werte(p, "laub")[1])
	ok("Frühling: nur der Obstbaum blüht", _werte(p, "obst")[1] > 0.0 and _werte(p, "laub")[1] == 0.0 and not p._fruechte[0].visible)
	ok("Frühling: von den übrigen Laub-Farben blüht jede dritte", main.scenes.fol_mats.is_empty() or main.scenes.fol_mats.slice(6).filter(func(fm): return float(fm.get_shader_parameter("blossom")) > 0.0).size() == 2)
	_tag(15)
	ok("Winter: Laub und Obst kahl, Tannen grün, keine Früchte", _werte(p, "laub")[0] >= 0.99 and _werte(p, "obst")[0] >= 0.99 and _werte(p, "tanne")[0] == 0.0 and not p._fruechte[0].visible)
	ok("Winter: kahles 3D-Bild geladen", _karte(p, "buche").get_shader_parameter("imp_kahl") != null)
	# Schnee im Fenster: keine Schicht auf den alten Kugeln
	var d = load("res://scripts/schnee_dinge.gd").new()
	d.main = main
	var nahster: Vector3 = p.global_transform * (p.baeume["buche"][0] as Transform3D).origin
	d.stellen(1.0, nahster)
	for i in range(3000):
		await process_frame
		if d.fertig():
			break
	ok("Schnee: fertig gesucht, keine alte Kugel weiss", d.fertig() and p._alte.all(func(e): return e[0].material_overlay == null))
	var weiss := [0, 0]                                  # Gegenprobe: stünden die Kugeln da, würden sie überzogen
	for i in range(2):
		OS.set_environment("MW_PARKBAEUME", "alt" if i == 1 else "")
		p._stand()
		for e in p._alte:                                 # (ohne Bildschirm kennt nur ein einzelnes Netz seine Grösse, kein MultiMesh)
			d._mitte = (e[0] as Node3D).global_position
			weiss[i] += 1 if e[0].visible and d._pruefen(e[0]) < INF else 0
	OS.set_environment("MW_PARKBAEUME", "")
	p._stand()
	ok("Schnee: alte Kugeln, die weiss würden: jetzt %d, wenn sie da stünden %d" % weiss, weiss[0] == 0 and weiss[1] > 0)
	d.weg()
	d.queue_free()
	_tag(196)
	# ---- leichte Fassung
	main.set_grafik_mode("lite")
	await _bauen("hofladen", false)
	await _bauen("ferienpark", false)
	p = _knoten()[0]
	ok("leicht: nur 3D-Bilder", p.stufe == "lite" and p.get_children().all(func(g): return not g.has_meta("flora_teil") or str(g.get_meta("flora_teil")) == "baum_fern"))
	ok("leicht: Kugeln ganz weg", p._alte.all(func(e): return not e[0].visible or e[0].cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY))
	_tag(15)
	ok("leicht, Winter: kahles Bild", str(_karte(p, "buche").get_shader_parameter("imp_tex").resource_path).ends_with("_kahl.webp"))
	_tag(196)
	ok("leicht, Sommer: grünes Bild", str(_karte(p, "buche").get_shader_parameter("imp_tex").resource_path).ends_with("buche.webp"))
	main.set_grafik_mode("normal")
	main._set_quality("medium")
	# ---- Prüfstand und Szenenwechsel
	Flora.modus = "alt"                                    # so steht es bei --quality
	await _bauen("hofladen", false)
	ok("--quality: kein neuer Baum", _knoten().is_empty())
	Flora.modus = ""
	main.set_scene("hofladen")                             # zweimal im selben Bild: nur die zweite Szene zählt
	main.set_scene("camping")
	var vorher: int = main.foliage_mats.size()
	await wait(0.5)
	ok("Szenenwechsel: aufgeräumt, keine Farben übrig", _knoten().is_empty() and main.foliage_mats.size() == vorher)
	main.jahreszeiten.set_mode(modus)
	_ende()


func _ende() -> void:
	if errs.is_empty():
		print("Parkbaeume-Test OK (%d Prüfungen)" % n_ok)
	else:
		print("SCRIPT ERROR: Parkbaeume-Test: ", ", ".join(errs))
	quit(0 if errs.is_empty() else 1)
