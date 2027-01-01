extends Node
## Fahrzeuge (Nr. haeuser-3, Punkt 4): bringt die neuen Fahrzeuge in die Welten. Die alten Kisten werden weiter gebaut und bleiben im
## Wärmebild; Hindernisse, Höhen, Motorwärme, Türzeiten und Lampen-Logik stehen weiter dort, wo sie waren. Aufrufe:
##   parkiert(sc, c, col)          scenes.gd static_car, am fertigen Knoten
##   stelle(bib, kind, q, xf)      bib_objekte.gd add() (die Bibliothek baut ihre Teile dann nur für das Wärmebild, siehe weg())
##   fahrend(a) / anbauten(s)      actor.gd nach _build_car, fahrzeuge.gd am Ende von _register
##   knoten(bib, n, kind, q)       bib_objekte.gd _node_thing: ein Auto, das die Szene selbst bewegt (Bergtal)
## Kombi und Mofa bestimmt der Ort oder die Farbe, nie der Zufall der Szene. Ein Verwalter je Szene wechselt nach Abstand zwischen nah, mittel
## und leicht, legt Schnee auf (wie schnee_dinge.gd) und zeigt im Testlauf und im Prüfstand die alten Kisten.
## Leichte Fassung (Pi, Handy, Browser, «einfach»): nur Stufe 0. Wie früher: --quality (Flora «alt») und MW_AUTOS=alt.
## Test: werkzeuge/auto_einbau_test.gd, Bilder: werkzeuge/auto_bilder.gd

const Quality = preload("res://scripts/quality.gd")
const Flora = preload("res://scripts/flora.gd")
const Netz = preload("res://scripts/auto_netz.gd")
const Lager = preload("res://scripts/auto_lager.gd")
const Fahrend = preload("res://scripts/auto_fahrend.gd")
const WEIT := [INF, 26.0, 9.0]               # m: bis hier gilt die Stufe
const LUFT := 3.0                              # m: so viel weiter weg, bis sie wieder geht
const HOECHSTENS := [0, 4, 1]                  # parkiert: so viele gleichzeitig mittel und nah
const MOFA_KMH := 30.0
const KOMBI_FARBEN := [Color(0.25, 0.35, 0.25), Color(0.08, 0.08, 0.1)]      # actor.gd _build_car: zwei von sechs Farben
const MOFA_FARBE := Color(0.9, 0.55, 0.1)      # actor.gd _build_moto: eine von vier
# Innenraum in der Lage des Modells: dort liegt kein Schnee [von, bis]
const DRIN := {"auto": [Vector3(-0.85, 0.2, -0.95), Vector3(0.85, 1.29, 1.48)], "kombi": [Vector3(-0.85, 0.2, -0.95), Vector3(0.85, 1.29, 2.0)],
		"b_auto": [Vector3(-0.85, 0.2, -0.94), Vector3(0.85, 1.38, 1.46)], "b_kombi": [Vector3(-0.85, 0.2, -0.94), Vector3(0.85, 1.38, 1.97)],
		"b_suv": [Vector3(-0.85, 0.4, -1.0), Vector3(0.85, 1.55, 2.1)], "b_van": [Vector3(-0.9, 0.3, -1.6), Vector3(0.9, 2.05, 2.4)],
		"b_traktor": [Vector3(-0.58, 0.9, 0.12), Vector3(0.58, 2.52, 1.2)]}

var m
var wagen: Array = []                          # {node, blech, glas, licht, form, farbe, stufe, alte, bib, kind, q, weit}
var alt := false
var _t := 0.0


# ---- Fragen -------------------------------------------------------------------------------------------------------------
static func an(main) -> bool:
	return main != null and OS.get_environment("MW_AUTOS") != "alt" and Flora.stufe(main) != "alt"


static func leicht(main) -> bool:
	return Quality.lite() or OS.has_feature("web") or str(main.quality) == "simple"


static func soll_alt(main) -> bool:
	"""Testlauf und Prüfstand sehen die alten Kisten (wie park_baeume.gd)"""
	if main == null:
		return false
	if OS.get_environment("MW_AUTOS") == "alt":
		return true
	if main.get("testrun") != null and main.testrun.running:
		return true
	return main.get("pruef") != null and main.pruef.running


static func hat(kind: String) -> bool:
	return kind in ["car", "motorhome", "tractor"]                 # der Imbisswagen bleibt wie bisher


static func weg(part: Array) -> bool:
	"""dieses alte Teil nur noch im Wärmebild zeigen; die leuchtenden Fenster des Wohnmobils bleiben"""
	return not (typeof(part[7]) == TYPE_STRING and str(part[7]).begins_with("%"))


static func zahl(p: Vector3) -> float:
	"""0 … 1, fest am Ort (gleiche Szene = gleiche Wagen)"""
	return fposmod(sin(p.x * 12.9898 + p.z * 78.233) * 43758.5453, 1.0)


static func form_bib(kind: String, q: Dictionary, p: Vector3) -> String:
	match kind:
		"tractor":
			return "b_traktor"
		"motorhome":
			return "b_wm|%.1f|%s" % [snappedf(float(q.get("len", 7.0)), 0.2), "i" if str(q.get("style", "alcove")) == "integrated" else "a"]
	match str(q.get("style", "sedan")):
		"van":
			return "b_van"
		"suv":
			return "b_suv"
		"hatch":
			return "b_kombi"
	return "b_kombi" if zahl(p) < 0.33 else "b_auto"


static func augen(main) -> Array:
	var out := [Vector3(0, 1.2, 0)]
	if main.get("head") != null and (main.head as Node3D).is_inside_tree():
		out[0] = main.head.global_position
	var c: Camera3D = main.get_viewport().get_camera_3d() if main.is_inside_tree() else null
	if c != null:
		out.append(c.global_position)
	if main.get("view_cam") != null and main.view_cam.is_inside_tree():
		out.append(main.view_cam.global_position)
	return out


static func stufe_fuer(main, p: Vector3, jetzt: int) -> int:
	if leicht(main) or not Lager.mit_faden:
		return 0
	var d := INF
	for a: Vector3 in augen(main):
		d = minf(d, a.distance_to(p))
	for s in [2, 1]:
		if d < float(WEIT[s]) + (LUFT if jetzt >= s else 0.0):
			return s
	return 0


# ---- fahrend --------------------------------------------------------------------------------------------------------------
static func fahrend(a) -> void:
	if a.body_root.get_node_or_null("auto_neu") != null:
		return
	var farbe := lack(a.body_root)
	var form: String = {"van": "f_van", "camper": "f_camper", "tractor": "f_traktor", "moto": "f_toeff"}.get(str(a.variant), "f_auto")
	if form == "f_auto" and KOMBI_FARBEN.any(func(c: Color) -> bool: return c.is_equal_approx(farbe)):
		form = "f_kombi"
	elif form == "f_toeff" and farbe.is_equal_approx(MOFA_FARBE):
		form = "f_mofa"
	var licht: Material = null
	for l in a.lights:
		if l is StandardMaterial3D:
			licht = l
			break
	var n := Fahrend.new()
	n.name = "auto_neu"
	a.body_root.add_child(n)
	n.aufbauen(a.main, form, farbe, licht)
	n.merken(a.body_root)
	n._zeigen()
	_strahler(a.body_root)


static func anbauten(s: Dictionary) -> void:
	var n = s["a"].body_root.get_node_or_null("auto_neu")
	if n == null:
		return
	n.anbauten(s)
	if n.form == "f_mofa" and not s.has("mofa"):                    # fährt nur 30 km/h
		s["mofa"] = true
		s["a"].speed = MOFA_KMH / 3.6


static func lack(br: Node3D) -> Color:
	"""die Farbe der grössten sichtbaren Kiste (wie fahrzeuge.gd _body_color)"""
	var best := 0.0
	var c := Color(0.7, 0.7, 0.72)
	for ch in br.get_children():
		if ch is MeshInstance3D and ch.layers == 1 and ch.mesh is BoxMesh and ch.material_override is StandardMaterial3D:
			var g: Vector3 = (ch.mesh as BoxMesh).size
			if g.x * g.y * g.z > best and not (ch.material_override as StandardMaterial3D).albedo_color.is_equal_approx(Color(0.2, 0.25, 0.3)):
				best = g.x * g.y * g.z
				c = (ch.material_override as StandardMaterial3D).albedo_color
	return c


static func _strahler(n: Node3D) -> void:
	"""die roten Rückstrahler (simreal.gd note_car) sitzen an der runden Ecke auf dem Blech statt in der Luft"""
	for c in n.get_children():
		if c is MeshInstance3D and c.mesh is QuadMesh and absf(absf(c.position.x) - 0.72) < 0.01 and c.position.z > 2.1:
			c.position.z = 2.105


# ---- parkiert ---------------------------------------------------------------------------------------------------------------
static func verwalter(main, wurzel: Node3D) -> Node:
	var v = wurzel.get_node_or_null("fahrzeuge_neu")
	if v == null:
		v = load("res://scripts/auto_einbau.gd").new()
		v.name = "fahrzeuge_neu"
		v.m = main
		wurzel.add_child(v)
	return v


static func parkiert(sc, c: Node3D, _col: Color) -> void:
	if c.get_node_or_null("auto_neu") != null:
		return
	var farbe := lack(c)
	var form := "kombi" if zahl(c.position) < 0.33 else "auto"
	var v := verwalter(sc.m, sc.root)
	var e: Dictionary = v._dazu(c, Transform3D(), form, farbe)
	for ch in c.get_children():
		if ch is MeshInstance3D and ch.layers == 1 and not ch.mesh is QuadMesh:
			e["alte"].append(ch)
	v._alt_zeigen(e)
	_strahler(c)


static func stelle(bib, kind: String, q: Dictionary, xf: Transform3D) -> void:
	var form := form_bib(kind, q, xf.origin)
	var v := verwalter(bib.m, bib.root)
	var e: Dictionary = v._dazu(bib.root, xf * _dreh_bib(kind), form, bib._color(_farbe_bib(kind, q)))
	e["bib"] = bib
	e["kind"] = kind
	e["q"] = q
	e["xf"] = xf
	for mi: MeshInstance3D in [e["blech"], e["glas"], e["licht"]]:
		if mi != null:
			bib._lod(mi, "mid", false)
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if leicht(bib.m):                                              # wie die alten Teile: dort ohne Schatten
		(e["schatten"] as MeshInstance3D).visible = false
	else:
		bib._lod(e["schatten"], "mid", false)
	if e["licht"] != null:
		(e["licht"] as MeshInstance3D).material_override = bib._gmat(bib.cc("*fff4d8"))      # brennt wie die alte Lampe


static func _farbe_bib(kind: String, q: Dictionary) -> Variant:
	return q.get("col", {"car": "2b5fa8", "tractor": "2f7a2f", "motorhome": "f0f0ee"}[kind])


static func _dreh_bib(kind: String) -> Transform3D:
	"""Auto und Traktor der Bibliothek schauen nach +z, das Wohnmobil nach +x"""
	if kind == "motorhome":
		return Transform3D(Basis(Vector3.UP, -PI / 2.0), Vector3.ZERO)
	return Transform3D(Basis(Vector3.UP, PI), Vector3(0, 0, -0.1 if kind == "tractor" else 0.0))


static func knoten(bib, n: Node3D, kind: String, q: Dictionary) -> void:
	"""ein Auto als eigener Knoten, das die Szene bewegt: neues Bild mit drehenden Rädern"""
	if kind != "car" or n.get_node_or_null("auto_neu") != null:
		return
	var f := Fahrend.new()
	f.name = "auto_neu"
	f.transform = Transform3D(Basis(Vector3.UP, PI), Vector3.ZERO)
	n.add_child(f)
	f.aufbauen(bib.m, "f_van" if str(q.get("style", "sedan")) == "van" else "f_auto", bib._color(_farbe_bib(kind, q)))
	f.merken(n)
	f._zeigen()


func _dazu(eltern: Node3D, xf: Transform3D, form: String, farbe: Color) -> Dictionary:
	var h := Node3D.new()
	h.name = "auto_neu"
	h.transform = xf
	eltern.add_child(h, true)
	var d = Lager.hole(form, 0, form.begins_with("b_"))            # bei static_car stehen sonst noch kurz die Kisten da
	var e := {"node": h, "form": form, "farbe": farbe, "stufe": -1, "alte": [], "bib": null, "blech": _teil(h, "blech"), "glas": _teil(h, "glas"), "schatten": _teil(h, "schatten"), "schnee": _teil(h, "schnee"),
			"licht": _teil(h, "licht") if d != null and d.has("licht") else null}
	for k: String in ["blech", "glas"]:                            # den Schatten wirft immer die leichte Fassung
		e[k].cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	e["schatten"].cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	e["schnee"].cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	e["schnee"].layers = int(m.HELPER_LAYER)                       # nie für MoveEye; auf der Foto-Ebene nur, solange Schnee liegt (_wetter)
	e["schnee"].visible = false
	wagen.append(e)
	_stellen(e, 0)
	return e


static func _teil(h: Node3D, name_: String) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.name = name_
	mi.layers = 1
	h.add_child(mi)
	return mi


func _stellen(e: Dictionary, s: int) -> void:
	if int(e["stufe"]) == s:
		return
	var d = Lager.hole(e["form"], s)
	if d == null:
		return
	var erst: bool = int(e["stufe"]) < 0
	e["stufe"] = s
	if erst:
		_alt_zeigen(e)
	var b: MeshInstance3D = e["blech"]
	b.mesh = d["haupt"]
	b.set_surface_override_material(0, Netz.material(e["farbe"], false))
	(e["glas"] as MeshInstance3D).mesh = d.get("glas")
	(e["schnee"] as MeshInstance3D).mesh = d.get("schnee")
	(e["schatten"] as MeshInstance3D).mesh = Lager.hole(e["form"], 0)["haupt"]
	if e["licht"] != null:
		(e["licht"] as MeshInstance3D).mesh = d.get("licht")


# ---- laufend ------------------------------------------------------------------------------------------------------------------
func _process(dt: float) -> void:
	_t -= dt
	if _t > 0.0:
		return
	_t = 0.25
	Lager.vorrat()
	stand()
	Lager.takt()


func stand(sofort := false) -> void:
	"""Fassung je Wagen: die nächsten zuerst, höchstens einer nah; fehlt ein Netz, baut es der Faden (sofort: gleich hier, für Tests)"""
	var a := soll_alt(m)
	if a != alt:
		alt = a
		for e: Dictionary in wagen:
			_alt_zeigen(e)
	_wetter()
	wagen = wagen.filter(func(e: Dictionary) -> bool: return is_instance_valid(e["node"]))
	if alt:
		return
	var liste := []
	if not leicht(m) and (Lager.mit_faden or sofort):
		var auge := augen(m)
		var blick := []
		var c: Camera3D = m.get_viewport().get_camera_3d()
		if c != null:
			blick.append(-c.global_transform.basis.z)
		if m.get("view_cam") != null and m.view_cam.is_inside_tree():
			blick.append(-m.view_cam.global_transform.basis.z)
		for e: Dictionary in wagen:
			var d := INF
			var p: Vector3 = (e["node"] as Node3D).global_position
			for i in range(auge.size()):
				var w: Vector3 = p - auge[i]
				var hinten: bool = i > 0 and w.length() > 4.0 and w.dot(blick[i - 1]) < 0.0      # hinter der Ansicht: andere zuerst
				d = minf(d, w.length() * (2.5 if hinten else 1.0))
			if d < float(WEIT[1]) + LUFT:
				liste.append([d, e])
		liste.sort_custom(func(x: Array, y: Array) -> bool: return x[0] < y[0])
	var soll := {}
	var n := [0, 0, 0]
	for z: Array in liste:
		var e: Dictionary = z[1]
		for s in [2, 1]:
			if float(z[0]) < float(WEIT[s]) + (LUFT if int(e["stufe"]) >= s else 0.0) and n[s] < int(HOECHSTENS[s]):
				n[s] += 1
				soll[e["node"]] = s
				if sofort:
					Lager.hole(e["form"], s, true)
				break
	for z: Array in liste:                                         # die nächsten zuerst bauen
		_stellen(z[1], soll.get(z[1]["node"], 0))
	for e: Dictionary in wagen:
		if not soll.has(e["node"]):
			_stellen(e, 0)


func _alt_zeigen(e: Dictionary) -> void:
	"""Testlauf: die Kisten. Bei der Bibliothek liegen sie nur im Wärmebild, darum entsteht ihr Bild hier aus denselben Teilen"""
	var kisten: bool = alt or int(e["stufe"]) < 0                 # oder der Faden rechnet gerade und das neue Bild fehlt noch
	(e["node"] as Node3D).visible = not kisten
	if e["bib"] != null and kisten and (e["alte"] as Array).is_empty():
		e["alte"] = _kisten(e["bib"], e["kind"], e["q"], e["xf"])
	for mi in e["alte"]:
		if is_instance_valid(mi):
			mi.visible = kisten


static func _kisten(bib, kind: String, q: Dictionary, xf: Transform3D) -> Array:
	var d: Dictionary = bib.make(kind, q)
	var st := {}
	for part: Array in d["p"]:
		if not weg(part) or bib._skip(part):
			continue
		var glow = bib._glow_of(part[7])
		var tk = part[11] if part.size() > 11 and part[11] != null else d["t"]
		var k: String = "*" if glow != null else bib._kind_of(tk)
		if not st.has(k):
			st[k] = [SurfaceTool.new(), glow]
			st[k][0].begin(Mesh.PRIMITIVE_TRIANGLES)
		bib._append(st[k][0], part, xf)
	var out := []
	for k: String in st:
		var mi := MeshInstance3D.new()
		mi.name = "auto_kisten"
		mi.mesh = st[k][0].commit()
		mi.layers = 1
		mi.material_override = bib._gmat(st[k][1]) if st[k][1] != null else bib._vmat(k)
		bib._lod(mi, str(d["lod"]))
		bib.root.add_child(mi)
		out.append(mi)
	return out


func _wetter() -> void:
	"""nass wie die Häuser; Schnee als zweite Schicht, sobald und so weit schnee_dinge.gd sie auf die übrigen Dinge legt"""
	var w = m.grass_mat.get_shader_parameter("wet") if m.get("grass_mat") is ShaderMaterial else null
	Netz.nass(float(w) if w != null else 0.0)
	var dinge = m.schnee.dinge if m.get("schnee") != null else null
	var da: bool = dinge != null and bool(dinge._soll) and not alt
	var weit: float = float(dinge.grenzen()[0]) if da else 0.0
	for e: Dictionary in wagen:
		if not is_instance_valid(e["node"]):
			continue
		var b: MeshInstance3D = e["schnee"]
		var d: float = (e["node"] as Node3D).global_position.distance_to(dinge._mitte) if da else INF
		if d < weit:
			if not b.visible:
				b.material_override = _schnee(e)
				b.layers = int(m.HELPER_LAYER) | int(m.FOTO_LAYER)   # wie die Hauben: nur im Fenster
				b.visible = true
		elif b.visible:
			b.visible = false
			b.layers = int(m.HELPER_LAYER)


func _schnee(e: Dictionary) -> ShaderMaterial:
	if not e.has("decke"):
		var s := ShaderMaterial.new()
		s.shader = load("res://shaders/schnee_ding.gdshader")
		s.set_shader_parameter("noise_tex", m.noise_tex)
		var r: Array = DRIN.get(e["form"], [])
		if r.is_empty():                                           # Wohnmobil: das Führerhaus
			var z := -float(str(e["form"]).split("|")[1]) / 2.0
			r = [Vector3(-1.0, 0.4, z + 0.10), Vector3(1.0, 2.12, z + 1.9)]
		s.set_shader_parameter("raeume", 1)
		var null_ := Projection.IDENTITY
		s.set_shader_parameter("raum_inv", [Projection((e["node"] as Node3D).global_transform.affine_inverse()), null_, null_, null_, null_, null_])
		s.set_shader_parameter("raum_min", PackedVector3Array([r[0]]))
		s.set_shader_parameter("raum_max", PackedVector3Array([r[1]]))
		e["decke"] = s
	return e["decke"]


func _exit_tree() -> void:
	Lager.ende()
