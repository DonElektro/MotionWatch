extends RefCounted
## Neuer Kopf der Spielfigur (Besitzer 22.12.2026, «Gesicht, Haare, Kopfbedeckung»), PROBESTÜCK: Frau und Mann (schlank, erwachsen).
## Köpfe-Paket koepfe_v1.zip (werkzeuge/koepfe_paket.py) zusätzlich zum Menschen-Paket: der Körper bleibt figur_mensch.gd, Kopf, Hals,
## Haare und Kopfbedeckung kommen von hier (gleiches Skelett). Nur für die eigene Figur (look «figur»); alle anderen Menschen und alles,
## was es im Paket (noch) nicht gibt, bleiben wie bisher. Blinzeln, Blick und Mimik (Blend Shapes): takt() / mimik().

const RUHE_LAECHELN := 0.16                  # in Ruhe freundlich, nicht streng
const PAKET := "koepfe_v1.zip"
const AUGEN := {"f": Color(0.30, 0.40, 0.33), "m": Color(0.34, 0.24, 0.15)}
# Stoffe: Bild, Kachel (m), Relief (m), Rauheit, Glanz, Flaum, Art, Metall, Farbe ("" = gewählte Farbe, "2" = zweite, sonst fest)
const STOFFE := {
	"strick": ["strick", Vector2(0.0072, 0.0062), 0.0016, 1.0, 0.12, 0.55, 1, 0.0, ""],
	"rippe": ["rippe", Vector2(0.0105, 0.0062), 0.0022, 1.0, 0.12, 0.55, 0, 0.0, ""],
	"canvas": ["canvas", Vector2(0.0125, 0.0125), 0.00035, 0.96, 0.18, 0.12, 0, 0.0, ""],
	"krempe": ["canvas", Vector2(0.0125, 0.0125), 0.00035, 0.96, 0.18, 0.12, 2, 0.0, ""],
	"cap": ["canvas", Vector2(0.0125, 0.0125), 0.00030, 0.95, 0.18, 0.12, 3, 0.0, ""],
	"schirm": ["canvas", Vector2(0.0125, 0.0125), 0.00030, 0.95, 0.18, 0.12, 4, 0.0, ""],
	"naht": ["filz", Vector2(0.02, 0.02), 0.0001, 0.9, 0.2, 0.0, 0, 0.0, "2"],
	"leder": ["leder", Vector2(0.03, 0.03), 0.0005, 0.55, 0.45, 0.0, 0, 0.0, "3a2417"],
	"schnur": ["canvas", Vector2(0.004, 0.004), 0.0005, 0.9, 0.2, 0.1, 0, 0.0, "4a3524"],
	"metall": ["filz", Vector2(0.02, 0.02), 0.00003, 0.32, 0.6, 0.0, 0, 0.9, "b9b4a6"],
	"kleid2": ["canvas", Vector2(0.010, 0.010), 0.0003, 0.9, 0.2, 0.05, 0, 0.0, "k2"],
	"tasche": ["canvas", Vector2(0.012, 0.012), 0.0003, 0.94, 0.18, 0.05, 0, 0.0, "h"],
	"reiss": ["rippe", Vector2(0.0060, 0.0030), 0.0008, 0.5, 0.45, 0.0, 0, 0.2, "1b1c1e"],
	"schuhleder": ["leder", Vector2(0.040, 0.040), 0.00025, 0.72, 0.32, 0.0, 0, 0.0, "s"],
	"futter": ["canvas", Vector2(0.008, 0.008), 0.0005, 0.95, 0.15, 0.1, 0, 0.0, "26272a"],
	"sohle": ["filz", Vector2(0.01, 0.01), 0.0002, 0.9, 0.2, 0.0, 0, 0.0, "17181a"],
	"schnuer": ["canvas", Vector2(0.004, 0.004), 0.0005, 0.85, 0.2, 0.1, 0, 0.0, "a8502a"],
	"socke": ["rippe", Vector2(0.008, 0.005), 0.0014, 1.0, 0.1, 0.4, 0, 0.0, "6d6f70"],
	"sack": ["ripstop", Vector2(0.010, 0.010), 0.0004, 0.82, 0.28, 0.05, 0, 0.0, "r"],
	"sack2": ["canvas", Vector2(0.010, 0.010), 0.0003, 0.85, 0.25, 0.05, 0, 0.0, "r2"],
	"gurtr": ["canvas", Vector2(0.007, 0.007), 0.0004, 0.8, 0.28, 0.05, 0, 0.0, "202225"],
	"polster": ["netz", Vector2(0.012, 0.012), 0.0006, 0.95, 0.15, 0.1, 0, 0.0, "2b2e31"],
	"netz": ["netz", Vector2(0.009, 0.009), 0.0008, 0.9, 0.2, 0.0, 5, 0.0, "17181a"],
	"flasche": ["filz", Vector2(0.02, 0.02), 0.0, 0.28, 0.6, 0.0, 0, 0.75, "3f7d8c"],
	"helm": ["filz", Vector2(0.004, 0.004), 0.0, 0.34, 0.5, 0.0, 0, 0.0, ""],
	"gummi": ["filz", Vector2(0.01, 0.01), 0.0001, 0.85, 0.3, 0.0, 0, 0.0, "1c1d1f"],
	"gurt": ["canvas", Vector2(0.008, 0.008), 0.0004, 0.85, 0.25, 0.05, 0, 0.0, "26282b"],
	"gurtband": ["canvas", Vector2(0.009, 0.009), 0.0004, 0.88, 0.2, 0.05, 0, 0.0, "2d3035"],
	"plastik": ["filz", Vector2(0.006, 0.006), 0.00004, 0.5, 0.45, 0.0, 0, 0.0, "2a2c30"],
	"linse": ["filz", Vector2(0.02, 0.02), 0.0, 0.08, 0.7, 0.0, 0, 0.0, "e8edf2"]}
# Farbe ab Werk je Kopfbedeckung (Regler in «Figur gestalten» kommt mit dem Rest)
const HUTFARBE := {"muetze": ["8c2f2b", "e9dfc8"], "hut": ["7d7150", "3a3120"], "cap": ["2c4a5e", "d8d2c0"], "helm": ["d9582b", "2a2c30"]}

static var _pk := {}
static var _versucht := ""
static var test_kurz := false                # Tests / Bilder: Sommer-Shirt
static var aus := false                      # Tests: der alte Kopf

var fig                                      # figur_mensch.gd
var netze := []                              # [MeshInstance3D] mit Mimik
var hut_art := ""
var kurz := false                             # Sommer: Shirt mit kurzen Ärmeln statt Jacke
var sack := false                             # Rucksack getragen
var _umriss := []
var _farbig := {"j": [], "h": []}             # Stoffe in der Farbe von Jacke / Hose (recolour)
var _auge: ShaderMaterial = null
var _haar_m: ShaderMaterial = null
var _haut_m: ShaderMaterial = null
var _t := 0.0
var _zu := 2.0                               # nächstes Blinzeln
var _bl := 0.0
var _blick := Vector2.ZERO
var _ziel := Vector2.ZERO
var _naechst := 1.0
var _vor := Vector3.ZERO                      # Blickrichtung des Kopfes im Knochen «Head»
var _lid := 0.0
var _fest := {}                              # von aussen gesetzte Mimik


static func pfad() -> String:
	var exe := OS.get_executable_path().get_base_dir()
	for p in [exe.path_join(PAKET), exe.path_join("figuren").path_join(PAKET), ProjectSettings.globalize_path("user://" + PAKET),
			ProjectSettings.globalize_path("res://").path_join("pakete").path_join(PAKET)]:
		if FileAccess.file_exists(p):
			return p
	return ""


static func laden() -> bool:
	if not _pk.is_empty():
		return true
	var p := pfad()
	if p == "" or p == _versucht:
		return false
	_versucht = p
	var z := ZIPReader.new()
	if z.open(p) != OK:
		return false
	var man = JSON.parse_string(z.read_file("koepfe.json").get_string_from_utf8())
	if typeof(man) != TYPE_DICTIONARY:
		z.close()
		return false
	var bilder := {}
	for n in man["bilder"]:
		var im := Image.new()
		if im.load_webp_from_buffer(z.read_file(str(n) + ".webp")) != OK:
			z.close()
			return false
		if str(n) != "muster":
			im.generate_mipmaps()
		bilder[n] = ImageTexture.create_from_image(im)
	_pk = {"man": man, "bilder": bilder, "pfad": p, "teile": {}}
	z.close()
	return true


static func _teile(key: String) -> Dictionary:
	"""die Netze eines Kopfes (erst beim ersten Gebrauch gelesen)"""
	if _pk["teile"].has(key):
		return _pk["teile"][key]
	var z := ZIPReader.new()
	z.open(_pk["pfad"])
	var d := z.read_file(str(_pk["man"]["koepfe"][key]["file"]))
	z.close()
	var n: Node = load("res://scripts/figur_paket.gd")._gen(d)
	var out := {}
	if n != null:
		for m in n.find_children("*", "MeshInstance3D", true, false):
			out[str(m.name)] = [m.mesh, m.skin]
		n.free()
	_pk["teile"][key] = out
	return out


static func kleider(key: String) -> bool:
	"""hat das Paket Kleider für diesen Körper?"""
	return not aus and laden() and _pk["man"]["koepfe"].has(key) and bool(_pk["man"]["koepfe"][key].get("kleider", false))


static func gibt_es(key: String, haar: String, hut: String) -> bool:
	"""hat das Paket diesen Kopf mit dieser Frisur und Kopfbedeckung?"""
	if aus or not laden() or not _pk["man"]["koepfe"].has(key):
		return false
	var k: Dictionary = _pk["man"]["koepfe"][key]
	return haar in k["haare"] and (hut == "" or k["huete"].has(hut))


func bauen(f, key: String, haar: String, hut: String, p: Dictionary) -> void:
	fig = f
	hut_art = hut
	kurz = bool(p.get("short_sleeves", false)) or test_kurz
	sack = bool(fig.a.look.get("pack", false))
	var t := _teile(key)
	var sk: Skin = t["Haut"][1]
	for i in range(sk.get_bind_count()):
		if sk.get_bind_name(i) == "Head" or (sk.get_bind_bone(i) >= 0 and fig.skel.get_bone_name(sk.get_bind_bone(i)) == "Head"):
			_vor = (sk.get_bind_pose(i).basis * Vector3(0, 0, 1)).normalized()
	var k: Dictionary = _pk["man"]["koepfe"][key]
	for n in t:
		var nm := str(n)
		if nm.begins_with("Haar_") and nm != ("Haar_" + haar + ("_" + hut if hut != "" else "")):
			continue
		if nm.begins_with("Hut_") and (hut == "" or not nm.begins_with("Hut_" + hut + "_")):
			continue
		if nm.begins_with("Kleid_"):
			var kl := nm.trim_prefix("Kleid_")
			if (kl.begins_with("Jacke") and kurz) or (kl.begins_with("Shirt") and not kurz) or (kl.begins_with("Sack") and not sack):
				continue
		var m := MeshInstance3D.new()
		m.name = nm
		m.mesh = t[n][0]
		fig.skel.add_child(m)
		m.skin = t[n][1]
		m.skeleton = NodePath("..")
		m.lod_bias = 100.0
		for si in range(m.mesh.get_surface_count()):
			m.set_surface_override_material(si, _stoff(str(m.mesh.surface_get_material(si).resource_name), key, k, p, nm.begins_with("Kleid_Hose")))
		if nm in ["Wimpern", "Zaehne"]:
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if m.mesh.get_blend_shape_count() > 0:
			netze.append(m)
		_waerme(m, nm, p)
		if nm in ["Haut", "Kleid_Jacke", "Kleid_Shirt", "Kleid_Shirt_Arme", "Kleid_Hose", "Kleid_Schuh_Leder", "Kleid_Schuh_Sohle"]:
			_umriss.append(m)
	_setzen("laecheln", RUHE_LAECHELN)


func koerper() -> Array:
	"""die Netze, die den Umriss bestimmen (Kasten der Haltung, MoveEye-Rahmen)"""
	return _umriss


func _waerme(m: MeshInstance3D, nm: String, p: Dictionary) -> void:
	"""Zwilling fürs Wärmebild (Ebene 2): Haut warm, Haar und Kopfbedeckung kühler"""
	if nm in ["Wimpern", "Brauen", "Zaehne", "Kleid_Schuh_Haken", "Kleid_Schuh_Schnur", "Kleid_Jacke_Zip", "Kleid_Sack_Zip", "Kleid_Hose_Knoepfe"]:
		return
	var tw := MeshInstance3D.new()
	tw.name = "W_" + nm
	tw.mesh = m.mesh
	fig.skel.add_child(tw)
	tw.skin = m.skin
	tw.skeleton = NodePath("..")
	tw.layers = 2
	tw.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var temp := 34.5
	if nm.begins_with("Haar"):
		temp = 30.0
	elif nm.begins_with("Hut"):
		temp = 27.0
	elif nm.begins_with("Kleid_Schuh"):
		temp = float(p.get("cloth_t", 26.0)) - 4.0
	elif nm.begins_with("Kleid_Sack"):
		temp = float(fig.a.main.ambient) + 3.0
	elif nm.begins_with("Kleid_Hose"):
		temp = float(p.get("cloth_t", 26.0)) - 1.0
	elif nm.begins_with("Kleid_") and nm != "Kleid_Shirt_Arme":
		temp = float(p.get("cloth_t", 26.0))
	elif nm == "Kleid_Shirt_Arme":
		temp = 32.0
	tw.material_override = fig.a.main.tmat_fixed(temp)


func _stoff(mat: String, key: String, k: Dictionary, p: Dictionary, hose := false) -> Material:
	var b: Dictionary = _pk["bilder"]
	var haarc: Color = p.get("hair", Color(0.3, 0.2, 0.1))
	var s := ShaderMaterial.new()
	s.resource_name = mat
	match mat:
		"kopf_haut":
			s.shader = load("res://shaders/kopf_haut.gdshader")
			s.set_shader_parameter("haut", p.get("skin", Color(0.85, 0.66, 0.55)))
			s.set_shader_parameter("haarfarbe", haarc)
			s.set_shader_parameter("bild", b["haut_" + key])
			s.set_shader_parameter("hoehe", b["haut_" + key + "_h"])
			if hut_art != "":
				var e: Array = k["huete"][hut_art]["ebene"]
				s.set_shader_parameter("hut", Vector3(e[1], e[2], e[3]))
			_haut_m = s
		"kopf_haar":
			s.shader = load("res://shaders/kopf_haar.gdshader")
			s.set_shader_parameter("farbe", haarc)
			s.set_shader_parameter("bild", b["straehne"])
			_haar_m = s
		"kopf_auge":
			s.shader = load("res://shaders/kopf_auge.gdshader")
			s.set_shader_parameter("bild", b["auge"])
			s.set_shader_parameter("iris", p.get("augen", AUGEN.get(key.left(1), AUGEN["f"])))
			_auge = s
		"kopf_haerchen", "kopf_wimper", "kopf_mund":
			var m := StandardMaterial3D.new()
			m.resource_name = mat
			m.vertex_color_use_as_albedo = true
			m.cull_mode = BaseMaterial3D.CULL_DISABLED
			m.roughness = 0.6 if mat == "kopf_mund" else 0.8
			m.metallic_specular = 0.12 if mat == "kopf_mund" else 0.15
			m.albedo_color = haarc.lerp(p.get("skin", haarc), 0.16) if mat == "kopf_haerchen" else (Color(0.25, 0.17, 0.13) if mat == "kopf_wimper" else Color.WHITE)
			return m
		"kleid":
			s.shader = load("res://shaders/kopf_kleid.gdshader")
			s.set_shader_parameter("struktur", b["ripstop" if hose else "canvas"])
			s.set_shader_parameter("knitter", b["knitter"])
			var kn: Array = k.get("masse", [1.36, 0.49, 0.03])
			s.set_shader_parameter("masse", Vector4(kn[0], kn[1], kn[2], 1.0 if sack else 0.0))
			_faerben(s, "h" if hose else "j", p.get("trousers" if hose else "jacket", Color(0.3, 0.3, 0.3)))
		_:
			var d: Array = STOFFE.get(mat, STOFFE["canvas"])
			var hf: Array = p.get("hutfarbe", HUTFARBE.get(hut_art, ["777777", "dddddd"]))
			s.shader = load("res://shaders/kopf_stoff.gdshader")
			s.set_shader_parameter("struktur", b[d[0]])
			s.set_shader_parameter("muster", b["muster"])
			s.set_shader_parameter("kachel", d[1])
			s.set_shader_parameter("relief", d[2])
			s.set_shader_parameter("rauh", d[3])
			s.set_shader_parameter("glanz", d[4])
			s.set_shader_parameter("flaum", d[5])
			s.set_shader_parameter("art", d[6])
			s.set_shader_parameter("metall", d[7])
			if d[8] in ["k2", "h", "s", "r", "r2"]:
				var jc: Color = p.get("jacket", Color(0.3, 0.3, 0.3))
				var rc: Color = jc.darkened(0.5).lerp(Color(0.2, 0.3, 0.2), 0.5)          # wie actor.gd add_backpack
				match d[8]:
					"k2":
						_faerben(s, "h2" if hose else "j2", p.get("trousers", jc) if hose else jc)
					"h":
						_faerben(s, "h", p.get("trousers", jc))
					"s":
						s.set_shader_parameter("farbe", (p.get("shoe", Color(0.35, 0.22, 0.12)) as Color).lerp(Color(0.33, 0.22, 0.13), 0.5))
					"r":
						s.set_shader_parameter("farbe", rc.lightened(0.10))
					"r2":
						s.set_shader_parameter("farbe", rc.darkened(0.35))
				return s
			s.set_shader_parameter("farbe", Color.html(hf[0] if d[8] == "" else (hf[1] if d[8] == "2" else d[8])))
			s.set_shader_parameter("farbe2", Color.html(hf[1]))
			if mat == "linse":
				s.set_shader_parameter("leuchten", Color(1.0, 0.97, 0.9))
				s.set_shader_parameter("leucht_kraft", 0.35)
	return s


static func dunkler(c: Color) -> Color:
	"""zweite Farbe: dunkler; ist die Farbe schon sehr dunkel, etwas heller (sonst sieht man den Einsatz nicht)"""
	return c.lightened(0.10) if c.get_luminance() < 0.06 else c.darkened(0.45)


func _faerben(s: ShaderMaterial, art: String, c: Color) -> void:
	var g := art.left(1)
	_farbig[g].append([s, art])
	s.set_shader_parameter("farbe", dunkler(c) if art.length() > 1 else c)
	s.set_shader_parameter("farbe2", dunkler(c))


func recolour(jacke, hose) -> void:
	for x in [["j", jacke], ["h", hose]]:
		if x[1] == null:
			continue
		var l: Array = _farbig[x[0]]
		_farbig[x[0]] = []
		for e in l:
			_faerben(e[0], e[1], x[1])


# ---- Leben im Gesicht ------------------------------------------------------------------------------------------------
func mimik(form: String, wert: float) -> void:
	"""von aussen: laecheln, mund_auf, mund_rund, brauen_hoch, brauen_zu, blinzeln_l, blinzeln_r (0..1)"""
	_fest[form] = wert
	_setzen(form, wert)


func blick(v: Vector2) -> void:
	"""v: Blick zur Seite / nach oben; senkt sich der Kopf, schauen die Augen weiter geradeaus"""
	_blick = v
	if _auge == null:
		return
	var h := 0.0
	if _vor != Vector3.ZERO and fig._bi.has("Head"):
		var d: Vector3 = (fig.skel.global_transform.basis * fig.skel.get_bone_global_pose(fig._bi["Head"]).basis * _vor).normalized()
		h = clampf(-d.y * 0.45, -0.10, 0.14)
	_auge.set_shader_parameter("blick", v + Vector2(0.0, h))
	_lid = -maxf(0.0, h) * 1.7                                    # schaut es nach oben, geht das Lid mit


func _setzen(form: String, wert: float) -> void:
	for m in netze:
		var i: int = m.find_blend_shape_by_name(form)
		if i >= 0:
			m.set_blend_shape_value(i, wert)


func takt(dt: float) -> void:
	"""jedes Bild: blinzeln (alle 2-6 s, manchmal doppelt), der Blick springt ein wenig"""
	if dt <= 0.0 or _fest.has("blinzeln_l"):
		return
	_t += dt
	if _t > _zu:
		_bl = 0.24
		_zu = _t + (randf_range(0.3, 0.45) if randf() < 0.15 else randf_range(2.0, 6.0))
	if _bl > 0.0:
		_bl = maxf(0.0, _bl - dt)
		var q := 1.0 - _bl / 0.24
		var z := smoothstep(0.0, 0.35, q) * (1.0 - smoothstep(0.5, 1.0, q))
		_setzen("blinzeln_l", z)
		_setzen("blinzeln_r", z)
	if _t > _naechst:
		_naechst = _t + randf_range(0.7, 3.2)
		_ziel = Vector2(randf_range(-0.16, 0.16), randf_range(-0.06, 0.05)) if randf() < 0.6 else Vector2.ZERO
	_blick = _blick.lerp(_ziel, 1.0 - exp(-dt * 26.0))
	blick(_blick)
	if _bl <= 0.0:
		_setzen("blinzeln_l", _lid)
		_setzen("blinzeln_r", _lid)
