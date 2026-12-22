extends SceneTree
## Test Grafik «Bäume nah / fern» (21.12.2026, scripts/baeume.gd, flora.gd, bib_berg.gd): ohne Bild (headless) geprüft:
##  - jede Art hat ihr Foto-Zweigbild (texturen/baum_<art>.webp) und FOTO_REF; jede Art mit Ferne-Bild und jeder Bergtal-Baum
##    ein 3D-Bild (texturen/baum_imp_<art>.webp + _n.webp, Rahmen in IMP)
##  - ein Baum der Szenen (Normal): kein Kugel-Kern (die alten Kronen-Teile nur noch Schatten), Karten mit Foto (foto = 1),
##    Ferne als 3D-Bild (imp = 1), weicher Übergang (fade_band = FADE) bei Karten, Rinde und Ferne
##  - Bergtal (bib_berg.gd many): zwei Bäume, einer nah beim Schlafplatz, einer 360 m weg: beide mit Ästen (gemeinsames Netz) und
##    3D-Bild; die Lärche im Winter kahl; die Kegel werfen nur noch Schatten, Hindernisse / Wärmebild unverändert
##  - Baeume.gfx = false: alles wie vorher (Kern, gezeichnete Zweige, flaches Ferne-Bild); Lite: Szenen-Bäume ohne neue Teile
##  - 22.12.2026: Foto-Rinde (vier Lagen, texturen/baum_rinde.webp), die Schatten-Kegel mit kleinerem Material
##    (baum_schatten.gdshader), Lite im Bergtal (Variante A): nur das 3D-Bild (einfach = 1, ohne Normalen-Bild, Kegel weg,
##    keine Äste), mit Baeume.lite_bilder = false Kegel wie vorher
##  - 22.12.2026: jedes 3D-Bild hat Blätter / Nadeln (> 5 % grüner Kanal; im Winter gebacken wären die Laubbäume immer kahl)
##  - 22.12.2026: die 8 Laubbaum-Arten (IMP_KAHL) haben dazu ein kahles Winterbild; geladen ist nur, was die Jahreszeit braucht
##   cd simulator3d && <godot> --headless --path . -s "$PWD/../werkzeuge/baeume_gfx_test.gd"   (absoluter Pfad nötig)
## Ende: «BaeumeGfx OK» oder «SCRIPT ERROR: BaeumeGfx: …» (Exit-Code 0 / 1).

const Baeume = preload("res://scripts/baeume.gd")
const Flora = preload("res://scripts/flora.gd")
const BibBerg = preload("res://scripts/bib_berg.gd")

var main
var t0 := 0.0
var step := 0
var errs := []
var holder: Node3D
var holder2: Node3D
var old_root: Node3D
var phase_t := 0.0


func _initialize() -> void:
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main


func _check(ok: bool, what: String) -> void:
	print(("  ok   " if ok else "  FEHLER ") + what)
	if not ok:
		errs.append(what)


func _teile(h: Node, name: String) -> Array:
	var out := []
	for n in h.find_children("*", "GeometryInstance3D", true, false):
		if n.has_meta("flora_teil") and str(n.get_meta("flora_teil")) == name:
			out.append(n)
	return out


func _param(g: GeometryInstance3D, k: String) -> float:
	var v = (g.material_override as ShaderMaterial).get_shader_parameter(k) if g.material_override is ShaderMaterial else null
	return float(v) if v != null else -1.0


func _blatt_anteil(art: String) -> float:
	"""Anteil Blätter (grüner Kanal) an den gedeckten Pixeln des 3D-Bilds in %"""
	var im := Image.load_from_file(ProjectSettings.globalize_path("res://texturen/baum_imp_%s.webp" % art))
	if im == null or im.is_empty():
		return 0.0
	im.convert(Image.FORMAT_RGBA8)
	var d := im.get_data()
	var n := 0
	var g := 0
	for i in range(0, d.size(), 4):
		if d[i + 3] > 127:
			n += 1
			if d[i + 1] > 127:
				g += 1
	return 100.0 * g / maxi(1, n)


func _jahreszeit(art: String) -> void:
	"""Sommer / Übergang / Winter: welche Bilder das Ferne-Material hält (nie mehr als nötig im Speicher)"""
	var crown := ShaderMaterial.new()
	crown.shader = load("res://shaders/foliage.gdshader")
	var nadel := ShaderMaterial.new()                              # a needle tree in the same group: stays green, must not matter
	nadel.shader = crown.shader
	var im := ShaderMaterial.new()
	im.shader = load("res://shaders/baum_fern.gdshader")
	im.set_meta("kahl_art", art)
	im.set_meta("kahl_ks", [1])
	for f in [[0.0, true, false, "Sommer"], [0.5, true, true, "Übergang"], [1.0, false, true, "Winter"], [0.3, true, true, "Frühling"], [0.0, true, false, "wieder Sommer"]]:
		crown.set_shader_parameter("bare", f[0])
		Baeume.sync_group([[nadel, crown], [im]])
		var ok := true
		for e in [["imp_tex", "", f[1]], ["imp_nrm", "_n", f[1]], ["imp_kahl", "_kahl", f[2]], ["imp_kahl_n", "_kahl_n", f[2]]]:
			var tx = im.get_shader_parameter(e[0])
			ok = ok and ((tx != null and tx.resource_path == "res://texturen/baum_imp_%s%s.webp" % [art, e[1]]) if e[2] else tx == null)
		_check(ok, "%s %s (kahl %.1f): Sommerbild %s, Winterbild %s" % [art, f[3], f[0], f[1], f[2]])


func _build_tree(h: Node3D, art: String) -> void:
	var sc = main.scenes
	sc.root = h
	Baeume.force = art
	sc.tree(h, Vector3(0, 0, 0), 1.0, 1 if art in ["fichte", "tanne", "laerche"] else 0)
	Baeume.force = ""
	sc.root = old_root


func _process(_dt: float) -> bool:
	t0 += _dt
	var t := t0
	if step == 0 and t > 3.0:
		if main.scenes == null or main.scenes.root == null:
			if t > 120.0:
				errs.append("Simulator nicht bereit (main.scenes fehlt)")
				return _end()
			return false                                        # the simulator is still starting
		# 1) files
		for art in Baeume.FOTO_REF:
			_check(Baeume.foto(art) != null, "Foto-Zweig %s" % art)
		for a in ["arve", "legfoehre", "thuja"]:
			_check(Baeume.foto(a) != null, "Foto-Zweig %s (wie %s)" % [a, Baeume.TEX_OF[a]])
		for art in Baeume.FERN:
			_check(not Baeume.imp_info(art).is_empty() and ResourceLoader.exists("res://texturen/baum_imp_%s_n.webp" % art), "3D-Bild %s" % art)
		for k in Baeume.BERG_IMP:
			var ia: String = Baeume.BERG_IMP[k]
			_check(not Baeume.imp_info(ia).is_empty() and ResourceLoader.exists("res://texturen/baum_imp_%s_n.webp" % ia), "3D-Bild Bergtal %s" % ia)
		# 22.12.2026: every far picture has leaves / needles (baked in December without a season, 8 species were bare in summer too)
		for art in Baeume.FERN.keys() + Baeume.BERG_IMP.values():
			var bl := _blatt_anteil(art)
			_check(bl > 5.0, "3D-Bild %s: Blätter im Bild (%.1f %%)" % [art, bl])
		for art in Baeume.IMP_KAHL:
			var bk := _blatt_anteil(art + "_kahl")
			_check(bk == 0.0, "Winterbild %s: kahl (%.1f %% Blätter)" % [art, bk])
			for e in ["", "_n"]:
				var so = load("res://texturen/baum_imp_%s%s.webp" % [art, e])
				var wi = load("res://texturen/baum_imp_%s_kahl%s.webp" % [art, e])
				_check(so != null and wi != null and so.get_size() == wi.get_size(), "Winterbild %s%s: da, so gross wie das Sommerbild" % [art, e])
		for art in Baeume.IMP_KAHL:
			_jahreszeit(art)
		# 2) a tree of the scenes on Normal
		Flora.modus = "normal"
		old_root = main.scenes.root
		holder = Node3D.new()
		main.add_child(holder)
		_build_tree(holder, "buche")
		holder2 = Node3D.new()
		main.add_child(holder2)
		main.scenes.root = holder2
		var bib = BibBerg.new(main, main.scenes, holder2, Transform3D())
		bib.many("spruce", [[Vector3(4, 0, 3), 0.3, 1.0], [Vector3(300, 0, -200), 1.2, 1.1]], {"season": "sommer"})
		bib.finish()
		main.scenes.root = old_root
		phase_t = t
		step = 1
	elif step == 1 and t - phase_t > 0.5:
		var crowns := 0
		var shadow_only := true
		var kern := false
		for n in holder.find_children("*", "MeshInstance3D", true, false):
			var mi := n as MeshInstance3D
			if mi.has_meta("flora_teil") or mi.layers != 1:
				continue
			if mi.mesh is SphereMesh:
				crowns += 1
				shadow_only = shadow_only and mi.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
				var sm = mi.material_override
				if sm is ShaderMaterial and sm.get_shader_parameter("kern") != null and float(sm.get_shader_parameter("kern")) > 0.0:
					kern = true
		_check(crowns > 0 and shadow_only, "Buche: %d Kronen-Teile nur noch Schatten" % crowns)
		_check(not kern, "Buche: kein Kugel-Kern")
		var karten := _teile(holder, "baum_karten")
		_check(not karten.is_empty() and _param(karten[0], "foto") == 1.0, "Buche: Karten mit Foto-Zweig")
		_check(not karten.is_empty() and _param(karten[0], "fade_band") == Baeume.FADE, "Buche: Karten weicher Übergang")
		var rinde := _teile(holder, "rinde")
		_check(not rinde.is_empty() and _param(rinde[0], "fade_band") == Baeume.FADE, "Buche: Rinde weicher Übergang")
		var rt = Baeume.rinde_tex()
		_check(rt != null and rt.get_layers() == Baeume.RINDE_REF.size(), "Foto-Rinde: Textur mit %d Lagen" % Baeume.RINDE_REF.size())
		_check(not rinde.is_empty() and _param(rinde[0], "foto") == 1.0, "Buche: Rinde mit Foto")
		for a in Baeume.RINDE_ARTEN:
			_check(Baeume.RINDE_LAGE.has(a) and int(Baeume.RINDE_LAGE[a]) < Baeume.RINDE_REF.size(), "Foto-Rinde: Lage für %s" % a)
		var fern := _teile(holder, "baum_fern")
		_check(not fern.is_empty() and _param(fern[0], "imp") == 1.0, "Buche: Ferne als 3D-Bild")
		_check(not fern.is_empty() and _param(fern[0], "kahl_da") == 1.0, "Buche: Ferne mit Winterbild")
		# Bergtal
		var fern2 := _teile(holder2, "baum_fern")
		var n_imp := 0
		for f in fern2:
			var mm: MultiMesh = (f as MultiMeshInstance3D).multimesh
			for i in range(mm.instance_count):
				n_imp += 1
		_check(n_imp == 2, "Bergtal: 2 Fichten mit 3D-Bild (%d)" % n_imp)
		var nk := _teile(holder2, "baum_karten")
		_check(nk.size() == 2 and _teile(holder2, "rinde").size() == 2 and _param(nk[0], "netz") == 1.0, "Bergtal: beide Fichten nah mit Ästen und Nadeln (%d)" % nk.size())
		var cones_vis := 0
		var cones_th := 0
		for n in holder2.get_children():
			if n is MultiMeshInstance3D and not n.has_meta("flora_teil"):
				if n.layers == 1 and n.visible and n.cast_shadow != GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY:
					cones_vis += 1
				if n.layers == 2:
					cones_th += 1
		_check(cones_vis == 0, "Bergtal: Kegel nur noch Schatten (%d sichtbar)" % cones_vis)
		var klein := 0
		for n in holder2.get_children():
			if n is MultiMeshInstance3D and not n.has_meta("flora_teil") and n.layers == 1 and n.visible:
				if n.material_override == Baeume.schatten_mat():
					klein += 1
		_check(klein > 0, "Bergtal: Schatten-Kegel mit kleinerem Material (%d)" % klein)
		_check(cones_th > 0, "Bergtal: Wärmebild-Zwilling der Kegel bleibt (%d)" % cones_th)
		holder.free()
		holder2.free()
		# 3) switched off: as before
		Baeume.gfx = false
		holder = Node3D.new()
		main.add_child(holder)
		_build_tree(holder, "buche")
		phase_t = t
		step = 2
	elif step == 2 and t - phase_t > 0.5:
		var kern := false
		for n in holder.find_children("*", "MeshInstance3D", true, false):
			var mi := n as MeshInstance3D
			if mi.mesh is SphereMesh and mi.layers == 1 and mi.material_override is ShaderMaterial:
				var k = (mi.material_override as ShaderMaterial).get_shader_parameter("kern")
				if k != null and float(k) > 0.0:
					kern = true
		_check(kern, "aus: Kern wie vorher")
		var karten := _teile(holder, "baum_karten")
		_check(not karten.is_empty() and _param(karten[0], "foto") <= 0.0, "aus: gezeichnete Zweige wie vorher")
		var fern := _teile(holder, "baum_fern")
		_check(not fern.is_empty() and _param(fern[0], "imp") <= 0.0, "aus: flaches Ferne-Bild wie vorher")
		holder.free()
		Baeume.gfx = true
		# 4) Lite: nothing new
		Flora.modus = "lite"
		holder = Node3D.new()
		main.add_child(holder)
		_build_tree(holder, "fichte")
		phase_t = t
		step = 3
	elif step == 3 and t - phase_t > 0.5:
		_check(_teile(holder, "baum_karten").is_empty() and _teile(holder, "baum_fern").is_empty(), "Lite: Szenen-Baum ohne neue Teile")
		holder.free()
		# 5) Lite in the Bergtal (Variante A): only the 3D picture
		holder2 = Node3D.new()
		main.add_child(holder2)
		main.scenes.root = holder2
		var bib = BibBerg.new(main, main.scenes, holder2, Transform3D())
		bib.many("spruce", [[Vector3(4, 0, 3), 0.3, 1.0], [Vector3(300, 0, -200), 1.2, 1.1]], {"season": "sommer"})
		bib.many("pine_shrub", [[Vector3(8, 0, 3), 0.3, 1.0]], {"season": "sommer"})
		bib.finish()
		main.scenes.root = old_root
		phase_t = t
		step = 4
	elif step == 4 and t - phase_t > 0.5:
		var fern := _teile(holder2, "baum_fern")
		_check(fern.size() == 2 and _param(fern[0], "einfach") == 1.0 and _param(fern[0], "imp") == 1.0, "Lite Bergtal: 2 Fichten als einfaches 3D-Bild (%d)" % fern.size())
		_check(not fern.is_empty() and (fern[0].material_override as ShaderMaterial).get_shader_parameter("imp_nrm") == null, "Lite Bergtal: ohne Normalen-Bild")
		_check(not fern.is_empty() and _param(fern[0], "near_d") == 0.0, "Lite Bergtal: Bild in jeder Entfernung")
		_check(_teile(holder2, "baum_karten").is_empty() and _teile(holder2, "rinde").is_empty(), "Lite Bergtal: keine Äste / Nadel-Karten")
		var sichtbar := 0
		var waerme := 0
		for n in holder2.get_children():
			if n is MultiMeshInstance3D and not n.has_meta("flora_teil"):
				if n.layers == 1 and n.visible:
					sichtbar += 1
				if n.layers == 2:
					waerme += 1
		_check(sichtbar == 1, "Lite Bergtal: Fichten-Kegel weg, Legföhre bleibt (%d sichtbar)" % sichtbar)
		_check(waerme > 0, "Lite Bergtal: Wärmebild-Zwilling bleibt (%d)" % waerme)
		holder2.free()
		Baeume.lite_bilder = false
		holder2 = Node3D.new()
		main.add_child(holder2)
		main.scenes.root = holder2
		var bib2 = BibBerg.new(main, main.scenes, holder2, Transform3D())
		bib2.many("spruce", [[Vector3(4, 0, 3), 0.3, 1.0]], {"season": "sommer"})
		bib2.finish()
		main.scenes.root = old_root
		phase_t = t
		step = 5
	elif step == 5 and t - phase_t > 0.5:
		var sichtbar := 0
		for n in holder2.get_children():
			if n is MultiMeshInstance3D and not n.has_meta("flora_teil") and n.layers == 1 and n.visible:
				sichtbar += 1
		_check(_teile(holder2, "baum_fern").is_empty() and sichtbar > 0, "Lite aus (lite_bilder = false): Kegel wie vorher")
		holder2.free()
		Baeume.lite_bilder = true
		Flora.modus = ""
		return _end()
	return false


func _end() -> bool:
	if errs.is_empty():
		print("BaeumeGfx OK")
		quit(0)
	else:
		for e in errs:
			printerr("SCRIPT ERROR: BaeumeGfx: " + str(e))
		quit(1)
	return true
