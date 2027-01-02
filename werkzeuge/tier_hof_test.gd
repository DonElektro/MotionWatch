extends SceneTree
## Test: Kuh, Pferd, Schaf, Ziege, Steinbock, Gämse, Luchs als Modell (haeuser-3, Punkt 5, 02.01.2027; tier_modell.gd, tier_stehend.gd).
## Ohne Bild, mit der echten Welt:
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/tier_hof_test.gd" -- --no-update --no-tour
## Geprüft:
##   · je Art: Modell da, Rückenhöhe wie die Grundform, Hufe über Gang, Stand, Fressen und Liegen am Boden, grobe Fassung klein
##   · Gegenprobe zu MW_TIERE=alt mit demselben Startwert: gleiche Grundformen, gleiches Wärmebild (Netz, Lage, Temperatur, sichtbar),
##     gleiche Masse (body_h, body_r, radius), gleiche nächste Zufallszahl
##   · Rahmen (pose_aabb): umschliesst die wirkliche Haut samt Hörnern, höchstens 4.5 cm und 5 % der Rückenhöhe grösser
##   · Testlauf / Prüfstand / MW_HOFTIERE=alt: nur die Grundformen sichtbar, danach wieder das Modell
##   · bergtal.gd _recolor: Fell gefärbt, Netz und Shader bleiben, Grundform und Wärmebild wie bisher; Ziege der Aufgabe
##   · die zehn Arten davor: Masse, Netz, Rahmen, Wärme-Zwilling wie vor dem Einbau (feste Zahlen)
##   · Höfe: Kisten und Modell, Hindernisse und Wärmebild wie mit MW_TIERE=alt, Testlauf schaltet zurück
##   · leichte Stufe und --quality: kein Modell
##   · Infrarot: der Schalter am Fell geht nur nachts mit Infrarot und ohne Weisslicht an (Helligkeit: tier_ir_bilder.gd), nur die
##     Ebenen der Kopf-Kamera lösen ihn aus, im Testlauf bleibt die Grundform; Wärmebild unverändert
## --zahlen: gibt die festen Zahlen der zehn Arten neu aus (nur auf einem Stand, der stimmt).

const TierModell = preload("res://scripts/tier_modell.gd")
const Flora = preload("res://scripts/flora.gd")
const Bib = preload("res://scripts/bib_objekte.gd")
const HOF := ["cow", "horse", "sheep", "ibex", "chamois", "lynx"]
const ZEHN := {
	"fox": [0.3269, 0.3922, 0.2942, 0.17035, 3752, Vector3(-0.818, 0, -3.046), Vector3(1.547, 2.926, 5.577), 25.0, 27.0, [0.75, 3.2], 4],
	"deer": [0.5799, 0.6326, 0.4745, 0.23292, 4278, Vector3(-0.857, 0, -1.862), Vector3(1.566, 4.409, 3.978), 25.5, 27.5, [1.331, 5.677], 6],
	"dog": [0.4859, 0.4081, 0.3061, 0.28227, 3900, Vector3(-0.611, 0, -1.551), Vector3(1.221, 3.297, 3.641), 27.0, 29.0, [1.21, 5.161], 4],
	"cat": [0.2138, 0.2332, 0.1749, 0.15259, 3752, Vector3(-0.772, -0.462, -3.271), Vector3(1.544, 2.766, 5.51), 26.5, 28.5, [0.532, 2.271], 4],
	"hedgehog": [0.1265, 0.1645, 0.1582, 0.09405, 15752, Vector3(-0.812, -1.149, -1.684), Vector3(1.623, 2.847, 3.387), 20.0, 26.0, [0.293, 1.251], 4],
	"wolf": [0.6959, 0.6326, 0.4745, 0.38148, 3994, Vector3(-0.526, 0, -2.594), Vector3(1.044, 2.761, 4.803), 24.5, 26.5, [1.595, 6.804], 4],
	"badger": [0.232, 0.4428, 0.3321, 0.20355, 3752, Vector3(-0.664, -0.662, -1.828), Vector3(1.327, 2.394, 3.92), 24.5, 26.5, [0.612, 2.612], 4],
	"boar": [0.6115, 0.6643, 0.4982, 0.47054, 3994, Vector3(-0.484, -0.21, -1.916), Vector3(0.967, 2.237, 3.782), 26.5, 28.5, [1.54, 6.569], 8],
	"hare": [0.2952, 0.2657, 0.1993, 0.15096, 3752, Vector3(-1.216, -0.003, -1.581), Vector3(2.349, 3.374, 3.818), 25.0, 27.0, [0.678, 2.893], 4],
}

var main
var errs := 0


func ok(was: String, gut: bool) -> void:
	if gut:
		print("  ok ", was)
	else:
		errs += 1
		print("  FEHLER ", was)


func _initialize() -> void:
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main
	_run.call_deferred()


func _tier(k: String, samen: int):
	seed(samen)
	var v = main.spawn(k, Vector3(6, 0, -9), Vector3(6, 0, 30))
	v.set_process(false)
	return v


func _bild(v, nur_waerme := false) -> Array:
	"""Fingerabdruck der Grundformen: je Netz Ebene, Lage, Kasten, Temperatur (Ebene 2), sichtbar (Ebene 2)"""
	var aus := []
	var inv: Transform3D = v.global_transform.affine_inverse()
	for n in v.body_root.find_children("*", "MeshInstance3D", true, false):
		var g := n as MeshInstance3D
		if str(v.body_root.get_path_to(g)).begins_with("modell"):
			continue
		if nur_waerme and g.layers != 2:
			continue
		var t = null
		if g.layers == 2 and g.material_override is ShaderMaterial:
			t = (g.material_override as ShaderMaterial).get_shader_parameter("temp")
		aus.append([g.layers, (inv * g.global_transform), g.get_aabb(), t, g.visible if g.layers == 2 else true])
	return aus


func _haut(tm) -> AABB:
	"""der wirkliche Kasten der Haut in der jetzigen Haltung (Raum des Netzes), von Hand gerechnet"""
	var arr: Array = tm._fein.surface_get_arrays(0)
	var p: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
	var bo: PackedInt32Array = arr[Mesh.ARRAY_BONES]
	var w: PackedFloat32Array = arr[Mesh.ARRAY_WEIGHTS]
	var sk: Skeleton3D = tm.sk
	var skin: Skin = tm.mi.skin
	var x := []
	for i in range(skin.get_bind_count()):
		var b := skin.get_bind_bone(i)
		if b < 0:
			b = sk.find_bone(skin.get_bind_name(i))
		x.append(sk.get_bone_global_pose(b) * skin.get_bind_pose(i))
	var box := AABB()
	for i in range(p.size()):
		var q := Vector3.ZERO
		for k in range(4):
			if w[i * 4 + k] > 0.0:
				q += (x[bo[i * 4 + k]] * p[i]) * w[i * 4 + k]
		if i == 0:
			box = AABB(q, Vector3.ZERO)
		else:
			box = box.expand(q)
	return box


func _haltung(tm, anim: String, t: float) -> void:
	tm.ap.play(anim)
	tm.ap.seek(t, true)
	tm.ap.advance(0.0)


func _run() -> void:
	await process_frame
	main.auto_visitors = false
	main.set_grafik_mode("normal")
	Flora.modus = "normal"
	main.set_scene("camping")
	await create_timer(1.0).timeout
	main.weather = "clear"
	main.set_hour(12.5)
	if "--zahlen" in OS.get_cmdline_user_args():
		for k: String in ["fox", "deer", "dog", "cat", "hedgehog", "wolf", "badger", "boar", "hare"]:
			print("ZAHL \t\"%s\": %s," % [k, var_to_str(_zehn(k))])
		quit()
		return
	for k: String in HOF:
		await _art(k)
	_alte()
	await _geschichten()
	await _hoefe()
	_infrarot()
	Flora.modus = "lite"
	var v = _tier("cow", 5)
	ok("leichte Fassung: kein Modell", v.get_node_or_null("tier_modell") == null)
	v.free()
	Flora.modus = "alt"
	v = _tier("cow", 5)
	ok("--quality (Flora «alt»): kein Modell", v.get_node_or_null("tier_modell") == null)
	v.free()
	Flora.modus = ""
	if errs == 0:
		print("Tier-Hof-Test OK")
	else:
		printerr("SCRIPT ERROR: Tier-Hof-Test: %d Fehler" % errs)
	quit(1 if errs > 0 else 0)


func _art(k: String) -> void:
	OS.set_environment("MW_TIERE", "alt")
	var v0 = _tier(k, 77)
	var z0 := randi()
	var b0 := _bild(v0)
	var m0 := [v0.body_h, v0.body_r, v0.radius, v0.body_root.scale, v0.legs.size()]
	v0.free()
	OS.set_environment("MW_TIERE", "")
	var v = _tier(k, 77)
	ok(k + ": gleiche nächste Zufallszahl", randi() == z0)
	ok(k + ": gleiche Grundformen und gleiches Wärmebild (%d Netze)" % b0.size(), _bild(v) == b0 and b0.size() > 10)
	ok(k + ": gleiche Masse", [v.body_h, v.body_r, v.radius, v.body_root.scale, v.legs.size()] == m0)
	var tm = v.get_node_or_null("tier_modell")
	ok(k + ": Modell da", tm != null)
	if tm == null:
		v.free()
		return
	tm.set_process(false)
	var ruecken: float = float(tm.meta["ruecken"]) * tm.einheit
	ok(k + ": Rückenhöhe %.3f m" % ruecken, absf(ruecken - float(TierModell.ARTEN[k]["ruecken_m"])) < 0.01)
	ok(k + ": grobe Fassung klein", tm._grob != tm._fein and (tm._grob.surface_get_arrays(0)[Mesh.ARRAY_INDEX] as PackedInt32Array).size() / 3 <= 2000)
	var tief := [INF, -INF]
	var zu_klein := 0.0
	var zu_gross := 0.0
	for h in [["Idle_2", 0.5], ["Walk", 0.0], ["Walk", 0.3], ["Walk", 0.6], ["Walk", 0.9], ["Eating", 2.0], ["Gallop", 0.2], ["liegt", 0.0]]:
		_haltung(tm, h[0] if h[0] != "liegt" else "Idle_2", h[1])
		if h[0] == "liegt":
			TierModell.hinlegen(tm.sk, tm._liegen, 1.0)
		var echt := _haut(tm)
		tm._update_box()
		var box: AABB = tm.mi.get_meta("pose_aabb")
		for a in range(3):
			zu_klein = maxf(zu_klein, maxf(box.position[a] - echt.position[a], echt.end[a] - box.end[a]) * tm.einheit)
			zu_gross = maxf(zu_gross, maxf(echt.position[a] - box.position[a], box.end[a] - echt.end[a]) * tm.einheit)
		if h[0] in ["Idle_2", "Walk", "Eating"]:
			print("    ", k, " ", h, " tiefster Punkt %.1f cm" % (echt.position.y * tm.einheit * 100.0))
			tief = [minf(tief[0], echt.position.y * tm.einheit), maxf(tief[1], echt.position.y * tm.einheit)]
		if h[0] == "liegt":
			var y: float = (echt.position.y - float(tm.meta["bein_y"]) * float(TierModell.LIEGEN["senken"])) * tm.einheit
			ok(k + ": liegt am Boden (%.1f cm)" % (y * 100.0), absf(y) < 0.10)
	ok(k + ": Hufe am Boden (%.1f bis %.1f cm)" % [tief[0] * 100.0, tief[1] * 100.0], tief[0] > -0.025 and tief[1] < 0.02)
	ok(k + ": Rahmen umschliesst die Haut (fehlt %.1f cm, zu gross %.1f cm)" % [zu_klein * 100.0, zu_gross * 100.0], zu_klein < 0.002 and zu_gross < 0.045 + 0.05 * ruecken)
	# Schalter und Testlauf
	tm.set_process(true)
	var formen := func() -> int:
		return v.body_root.find_children("*", "MeshInstance3D", true, false).filter(func(n): return n.layers == 1 and n.visible and not tm.gehoert(n)).size()
	var modell := func() -> int:
		return tm._eigene.filter(func(n): return n.is_visible_in_tree()).size()
	var w1 := _bild(v, true)
	await create_timer(0.3).timeout
	ok(k + ": nur das Modell sichtbar", formen.call() == 0 and modell.call() == 4)
	OS.set_environment("MW_HOFTIERE", "alt")
	tm._alt_t = 0.0                                          # (ohne Zuschauer steht die Welt still: von Hand weiter)
	tm._process(0.01)
	ok(k + ": Schalter: nur die Grundform", formen.call() == b0.filter(func(e): return e[0] == 1).size() and modell.call() == 0)
	OS.set_environment("MW_HOFTIERE", "")
	main.testrun.running = true
	tm._alt_t = 0.0
	tm._process(0.01)
	ok(k + ": Testlauf: nur die Grundform", formen.call() > 5 and modell.call() == 0)
	main.testrun.running = false
	tm._alt_t = 0.0
	tm._process(0.01)
	ok(k + ": danach wieder das Modell, Wärmebild unverändert", formen.call() == 0 and modell.call() == 4 and _bild(v, true) == w1)
	v.free()


func _zehn(k: String) -> Array:
	"""[Masse, Ecken des Netzes, Rahmen, Wärme-Zwilling, sichtbare Grundformen] - gerundet"""
	var v = _tier(k, 31)
	var tm = v.get_node_or_null("tier_modell")
	if tm == null:
		v.free()
		return []
	tm.set_process(false)
	_haltung(tm, "Idle_2", 0.5)
	tm._update_box()
	var b: AABB = tm.mi.get_meta("pose_aabb")
	var aus := [snappedf(v.body_h, 0.0001), snappedf(v.body_r, 0.0001), snappedf(v.radius, 0.0001), snappedf(tm.einheit, 0.00001),
			(tm.mi.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX] as PackedVector3Array).size(), b.position.snapped(Vector3.ONE * 0.001),
			b.size.snapped(Vector3.ONE * 0.001), snappedf(float(tm.th.material_override.get_shader_parameter("t_rumpf")), 0.01),
			snappedf(float(tm.th.material_override.get_shader_parameter("t_kopf")), 0.01), [snappedf(tm._stp[0], 0.001), snappedf(tm._stp[1], 0.001)],
			v.body_root.find_children("*", "MeshInstance3D", true, false).filter(func(n): return n.visible).size()]
	v.free()
	return aus


func _alte() -> void:
	ok("feste Zahlen für die Arten davor", ZEHN.size() == 9)
	for k: String in ZEHN:
		var z := _zehn(k)
		ok(k + ": wie vor dem Einbau", var_to_str(z) == var_to_str(ZEHN[k]))
		if var_to_str(z) != var_to_str(ZEHN[k]):
			print("      ", z, "\n      ", ZEHN[k])


func _infrarot() -> void:
	var v = _tier("ibex", 3)
	var tm = v.get_node("tier_modell")
	tm.set_process(false)
	var h := _hof(4)
	var st: Array = h[0].find_children("tier_stehend", "", true, false)
	var w0 := [_bild(v, true), _hof_bild(h[0])]
	var an := func(erw: float) -> bool:
		tm._alt_t = 0.0
		tm._process(0.01)
		var gut: bool = _schalter(tm.mi) == erw
		for s in st:
			s._t = 0.0
			s._process(0.01)
			gut = gut and _schalter(s.mi) == erw
		return gut
	main.mw["lights"]["ir"] = true
	main.set_hour(12.5)
	ok("Infrarot: am Tag aus", an.call(0.0))
	main.set_hour(23.5)
	ok("Infrarot: nachts an", main.is_dark() and an.call(1.0))
	var z: float = tm.mi.get_surface_override_material(0).get_shader_parameter("ir_ziel")
	ok("Infrarot: Helligkeit aus der Grundform (%.3f)" % z, z > 0.05 and z < 0.5 and is_equal_approx(z, TierModell.ir_ziel(tm._formen, "ibex")))
	var hell: float = main.white_light.light_energy
	main.white_light.light_energy = 9.0
	ok("Infrarot: mit Weisslicht aus", an.call(0.0))
	main.white_light.light_energy = hell
	main.testrun.running = true
	an.call(1.0)
	ok("Infrarot: im Testlauf die Grundformen", not tm.holder.visible and st.all(func(s): return not s.holder.visible))
	main.testrun.running = false
	an.call(1.0)
	ok("Infrarot: Wärmebild unverändert", [_bild(v, true), _hof_bild(h[0])] == w0)
	main.mw["lights"]["ir"] = false
	ok("Infrarot: ohne Infrarot-Licht aus", an.call(0.0))
	var kopf: int = (main.cams[0] as Camera3D).cull_mask & 768
	ok("Infrarot: die Kopf-Kamera sieht eine Gehäuse-Ebene, das Fenster beide", kopf in [256, 512] and (main.view_cam as Camera3D).cull_mask & 768 == 768)
	main.set_hour(12.5)
	v.free()
	h[0].free()


func _schalter(mi: MeshInstance3D) -> float:
	var x = (mi.get_surface_override_material(0) as ShaderMaterial).get_shader_parameter("infrarot")
	return float(x) if x != null else 0.0


func _geschichten() -> void:
	var bt: GDScript = load("res://scripts/bergtal.gd")
	var b = bt.new.callv([]) if bt.get_script_method_list().filter(func(e): return e["name"] == "_init" and not e["args"].is_empty()).is_empty() else null
	if b == null:
		print("  (bergtal.gd braucht Angaben im _init: _recolor an einer leeren Hülle)")
	else:
		b.m = main
		for f in [["ibex", Color(0.96, 0.95, 0.91), null], ["sheep", Color(0.1, 0.1, 0.1), 37.0], ["cow", Color(0.45, 0.3, 0.2), 36.0]]:
			OS.set_environment("MW_TIERE", "alt")
			var v0 = _tier(f[0], 9)
			b._recolor(v0, f[1], f[2])
			var soll := _farben(v0)
			var w0 := _bild(v0, true)
			v0.free()
			OS.set_environment("MW_TIERE", "")
			var v = _tier(f[0], 9)
			b._recolor(v, f[1], f[2])
			var tm = v.get_node("tier_modell")
			ok(f[0] + ": Anstrich lässt Netz und Shader des Modells", tm.mi.material_override == null and tm.mi.get_surface_override_material(0) is ShaderMaterial
					and float(tm.mi.get_surface_override_material(0).get_shader_parameter("umfaerben")) == 1.0)
			ok(f[0] + ": Anstrich der Grundform und Wärmebild wie bisher", _farben(v) == soll and _bild(v, true) == w0)
			if f[0] == "sheep":
				var n = TierModell.als(v, "goat")
				ok("Ziege der Aufgabe: Ziegenmodell, Art bleibt Schaf", n != null and v.kind == "sheep" and v.get_node("tier_modell") == n and n.kind == "goat"
						and v.body_root.find_children("modell*", "Node3D", false, false).size() == 1)
				ok("Ziege der Aufgabe: so gross wie das Schaf", absf(float(n.meta["ruecken"]) * n.einheit - 0.781) < 0.01)
				ok("Ziege der Aufgabe: Wärmebild wie bisher", _bild(v, true) == w0)
				OS.set_environment("MW_HOFTIERE", "alt")
				n._alt_t = 0.0
				n._process(0.01)
				ok("Ziege der Aufgabe: Schalter zeigt die Grundform", not n.holder.visible and n._formen.size() > 5 and (n._formen[0] as MeshInstance3D).visible)
				OS.set_environment("MW_HOFTIERE", "")
			v.free()
		if b is Node:
			b.free()
	var q := FileAccess.get_file_as_string("res://scripts/abenteuer_figuren.gd")
	ok("abenteuer_figuren.gd zeigt die Ziege", q.contains('als(v, "goat")'))


func _farben(v) -> Array:
	var aus := []
	for n in v.body_root.find_children("*", "MeshInstance3D", true, false):
		if n.layers == 1 and not str(v.body_root.get_path_to(n)).begins_with("modell") and n.material_override is StandardMaterial3D:
			aus.append(n.material_override.albedo_color)
	return aus


func _hof(samen: int) -> Array:
	"""[Halter, bib]: die drei Arten an festen Orten"""
	var h := Node3D.new()
	main.add_child(h)
	seed(samen)
	var b = Bib.new(main, main.scenes, h)
	b.add("cow", Vector3(20, 0, 20), 0.4)
	b.add("cow", Vector3(24, 0, 20), 2.2, {"col": "8a5a3a"})
	b.add("goat", Vector3(28, 0, 20), 1.0)
	b.add("sheep", Vector3(32, 0, 20), 2.0)
	b.add("chicken", Vector3(36, 0, 20), 2.0)
	return [h, b]


func _hof_bild(h: Node3D) -> Array:
	var aus := []
	for n in h.find_children("*", "MeshInstance3D", true, false):
		if n.layers == 2:
			aus.append([n.global_transform, n.get_aabb(), n.visible, n.material_override])
	return aus


func _hoefe() -> void:
	OS.set_environment("MW_TIERE", "alt")
	var h0 := _hof(4)
	var z0 := randi()
	var w0 := _hof_bild(h0[0])
	var s0 := str(h0[1].stats)
	ok("Höfe mit MW_TIERE=alt: nur Kisten", h0[0].find_children("tier_stehend", "", true, false).is_empty())
	h0[0].free()
	OS.set_environment("MW_TIERE", "")
	var h1 := _hof(4)
	ok("Höfe: gleiche Zufallsfolge", randi() == z0)
	ok("Höfe: gleiches Wärmebild (%d Netze)" % w0.size(), _hof_bild(h1[0]) == w0 and w0.size() > 20)
	ok("Höfe: gleiche Zählung", str(h1[1].stats) == s0)
	var st: Array = h1[0].find_children("tier_stehend", "", true, false)
	ok("Höfe: vier Modelle, das Huhn bleibt", st.size() == 4)
	for s in st:
		var k: String = s.art
		var hoch: float = s.holder.scale.y * float(TierModell._datei_laden({"cow": "kuh", "goat": "ziege", "sheep": "schaf"}[k])["meta"]["ruecken"])
		ok("%s: Rücken %.2f m" % [k, hoch], absf(hoch - float(s.RUECKEN[k])) < 0.01)
		ok(k + ": Kisten unsichtbar, Modell da", s.kisten.size() > 3 and s.kisten.all(func(n): return not n.visible) and s.holder.visible)
		s.kopf.rotation.z = -s.amp
		s._t = 99.0
		s._n = 1
		s._process(0.01)
		ok(k + ": frisst, wenn der alte Kopf unten ist", s._cur == "Eating")
	main.testrun.running = true
	for s in st:
		s._t = 0.0
		s._process(0.01)
	ok("Höfe: im Testlauf die Kisten", st.all(func(s): return not s.holder.visible and s.kisten.all(func(n): return n.visible)))
	main.testrun.running = false
	for s in st:
		s._t = 0.0
		s._process(0.01)
	ok("Höfe: danach wieder die Modelle", st.all(func(s): return s.holder.visible))
	h1[0].free()
