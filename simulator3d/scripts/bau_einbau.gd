extends Node
## Baustelle (Nr. haeuser-3, Punkt 6): bringt Kran, Bagger, Container, Gerüst und Material in die Welten. Die alten Kisten werden weiter gebaut
## und bleiben im Wärmebild; Hindernisse, Höhen, Zufall, Türsensor und Werkzeugkiste stehen weiter in scenes.gd. Aufrufe dort:
##   platz(sc, c, ex, tools, neue)            _baustelle(), vor meadow(): c Bürocontainer, ex Bagger, tools Werkzeugkiste
##   versteck(sc, kind, p, rot_y, neue)       prop(), am Ende: «container» und «pallets» überall, «crates», «barrels», «wall» nur auf der Baustelle
## neue = die Knoten, die der Aufruf unter sc.root angelegt hat. Was wo steht, bestimmt der Ort, nie der Zufall der Szene.
## Alle drei Fassungen entstehen beim Bauen der Szene im Hauptfaden (zusammen rund 0,4 s, danach gemerkt); läuft noch ein Hintergrund-Faden,
## wird er zuerst fertig (faden_sperre.gd: nie zwei Fäden über denselben festen Listen). Im Spiel wird darum nie etwas gebaut.
## Leichte Fassung (Pi, Handy, Browser, «einfach»): nur Stufe 0. Wie früher: --quality (Flora «alt»), Testlauf, Prüfstand, MW_BAUSTELLE=alt.
## Test: werkzeuge/bau_einbau_test.gd, Bilder: werkzeuge/bau_bilder.gd, werkzeuge/bau_welt_bilder.gd

const Quality = preload("res://scripts/quality.gd")
const Flora = preload("res://scripts/flora.gd")
const Sperre = preload("res://scripts/faden_sperre.gd")
const Haus = preload("res://scripts/haeuser_netz.gd")
const Auto = preload("res://scripts/auto_netz.gd")
const Netz = preload("res://scripts/bau_netz.gd")
const Kran = preload("res://scripts/bau_kran.gd")
const Bagger = preload("res://scripts/bau_bagger.gd")
const Cont = preload("res://scripts/bau_container.gd")
const Geruest = preload("res://scripts/bau_geruest.gd")
const Ding = preload("res://scripts/bau_material.gd")

const UEBERALL := ["container", "pallets"]
const HIER := ["crates", "barrels", "wall"]
const WEIT := [INF, 26.0, 9.0]                 # m: bis hier gilt die Stufe (Kran weiter: er ist höher als alles andere)
const WEIT_KRAN := [INF, 45.0, 14.0]
const WEIT_ZAUN := [INF, 9.0, 3.0]            # er ist lang: eine ganze Seite in der nahen Fassung, nur weil ein Pfosten nah ist, lohnt nicht
const LUFT := 3.0
const TAKT := 0.25
const LACK := Color(0.95, 0.68, 0.1)
const SCHEIBE_Z := 1.145                       # die leuchtende Scheibe sitzt jetzt hinter dem Fensterrahmen
# Innenräume in der Lage des Modells: dort liegt kein Schnee
const DRIN := {"bagger": [Vector3(-1.2, 1.0, 0.0), Vector3(0.1, 2.30, 1.2)], "kran": [Vector3(-1.0, 19.4, 0.55), Vector3(0.3, 21.05, 1.48)]}

var m
var teile: Array = []                          # {node, art, netze, stufe, alte, haus, auto, klar, schatten, schnee, scheibe}
var alt := false
var ist_platz := false                         # hier steht die Baustelle selbst
var _t := 0.0
static var _netze := {}                        # Form -> [je Stufe [haus, auto, klar, Schneefläche der runden Teile, Schatten]]
static var gebaut := 0                         # Zähler (Test)


# ---- Fragen --------------------------------------------------------------------------------------------------------------
static func an(main) -> bool:
	return main != null and OS.get_environment("MW_BAUSTELLE") != "alt" and Flora.stufe(main) != "alt"


static func leicht(main) -> bool:
	return Quality.lite() or OS.has_feature("web") or str(main.quality) == "simple"


static func soll_alt(main) -> bool:
	"""Testlauf und Prüfstand sehen die alten Kisten (wie auto_einbau.gd)"""
	if main == null:
		return false
	if OS.get_environment("MW_BAUSTELLE") == "alt":
		return true
	if main.get("testrun") != null and main.testrun.running:
		return true
	return main.get("pruef") != null and main.pruef.running


static func zahl(p: Vector3) -> float:
	"""0 … 1, fest am Ort"""
	return fposmod(sin(snappedf(p.x, 0.01) * 12.9898 + snappedf(p.z, 0.01) * 78.233) * 43758.5453, 1.0)


# ---- Aufrufe aus scenes.gd ------------------------------------------------------------------------------------------------
static func verwalter(main, wurzel: Node3D) -> Node:
	var v = wurzel.get_node_or_null("baustelle_neu")
	if v == null:
		v = load("res://scripts/bau_einbau.gd").new()
		v.name = "baustelle_neu"
		v.m = main
		v.alt = soll_alt(main)
		wurzel.add_child(v)
	return v


static func platz(sc, c: Node3D, ex: Node3D, tools: Node3D, neue: Array) -> void:
	var v := verwalter(sc.m, sc.root)
	if v.ist_platz:
		return
	v.ist_platz = true
	var zaun := []
	var rohre := []
	var kran := []
	for k in neue:
		if not k is MeshInstance3D or k.layers != 1:
			continue
		var g: Vector3 = (k.mesh as BoxMesh).size if k.mesh is BoxMesh else Vector3.ZERO
		if (is_equal_approx(g.y, 2.0) and is_equal_approx(g.x, 0.12)) or (is_equal_approx(g.y, 0.08) and is_equal_approx(g.z, 0.05)):
			zaun.append(k)
		elif k.mesh is CylinderMesh and is_equal_approx((k.mesh as CylinderMesh).height, 5.0):
			rohre.append(k)
		elif k.position.y > 10.0:
			kran.append(k)
	var lagen := [[44.0, Vector3(0, 0, -4), 0.0], [26.0, Vector3(-22, 0, -17), PI / 2.0], [26.0, Vector3(22, 0, -17), PI / 2.0]]
	for i in range(3):
		v._dazu(sc.root, Transform3D(Basis(Vector3.UP, lagen[i][2]), lagen[i][1]), "bauzaun", {"l": lagen[i][0]}, zaun if i == 0 else [])
	v._dazu(sc.root, Transform3D(Basis(), Vector3(16, 0, -26)), "kran", {}, kran)
	# im Hindernis der Rohre (5 × 4 m um -2,5 / -24): vorn Absperrung und Rohre, hinten das Gerüst an seiner Mauer
	v._dazu(sc.root, Transform3D(Basis(), Vector3(-2.5, 0, -23.35)), "rohre", {}, rohre)
	v._dazu(sc.root, Transform3D(Basis(), Vector3(-2.5, 0, -25.05)), "rohbau", {}, [])
	v._dazu(sc.root, Transform3D(Basis(), Vector3(-3.6, 0, -22.38)), "absperrung", {"l": 2.0}, [])
	v._dazu(sc.root, Transform3D(Basis(), Vector3(-1.9, 0, -22.3)), "kegel", {}, [])
	v._dazu(sc.root, Transform3D(Basis(), Vector3(-0.4, 0, -22.3)), "kegel", {}, [])
	v._dazu(ex, Transform3D(), "bagger", {}, _bilder(ex))
	v._dazu(tools, Transform3D(), "kiste", {}, _bilder(tools))
	# Bürocontainer: die leuchtende Scheibe bleibt, das Türblatt hängt an der Tür des Sensors
	var scheibe: MeshInstance3D = null
	var alte := []
	var tuer: Node3D = null
	for k in c.get_children():
		if k is MeshInstance3D and k.layers == 1:
			if (k.mesh as BoxMesh).size.x < 2.0:
				scheibe = k
			else:
				alte.append(k)
		elif k is Node3D and not k is VisualInstance3D:
			tuer = k
	var e: Dictionary = v._dazu(c, Transform3D(), "buero", {}, alte)
	e["scheibe"] = scheibe
	v._alt_zeigen(e)
	if tuer != null:
		v._dazu(tuer, Transform3D(), "tuer", {}, _bilder(tuer))


static func versteck(sc, kind: String, p: Vector3, rot_y: float, neue: Array) -> void:
	if not kind in UEBERALL and not kind in HIER:
		return
	var da = sc.root.get_node_or_null("baustelle_neu")
	var hier: bool = da != null and da.ist_platz
	if not hier and not kind in UEBERALL:
		return
	neue = neue.filter(func(x: Node) -> bool: return x is Node3D)
	if neue.is_empty():
		return
	var v := verwalter(sc.m, sc.root)
	var z := zahl(p)
	if kind == "wall":                                          # liegt direkt in der Szene, die Länge ist gewürfelt
		var k: MeshInstance3D = neue[0]
		v._dazu(sc.root, Transform3D(Basis(Vector3.UP, rot_y), p), "mauer", {"l": snappedf((k.mesh as BoxMesh).size.x, 0.05)}, [k])
		return
	var n: Node3D = neue[0]
	var alte := _bilder(n)
	if alte.is_empty():
		return
	match kind:
		"container":
			v._dazu(n, Transform3D(), "container", {"col": _farbe(alte[0])}, alte)
		"pallets":
			var art: String = Ding.PALETTEN_PLATZ[int(z * 5.999)] if hier else "paletten"
			v._dazu(n, Transform3D(), art, {"n": alte.size() - 1} if art in ["backsteine", "zement", "paletten"] else {}, alte)
		"crates":
			v._dazu(n, Transform3D(), "kies" if z < 0.5 else "kisten", {}, alte)
		"barrels":
			v._dazu(n, Transform3D(), "faesser", {"col": _farbe(alte[-1])}, alte)


static func _bilder(n: Node) -> Array:
	return n.get_children().filter(func(x: Node) -> bool: return x is MeshInstance3D and x.layers == 1)


static func _farbe(k: MeshInstance3D) -> Color:
	var mt := k.material_override as StandardMaterial3D
	return mt.albedo_color if mt != null else Color(0.5, 0.5, 0.5)


# ---- Netze ----------------------------------------------------------------------------------------------------------------
static func _rechne(art: String, q: Dictionary, s: int) -> Netz:
	match art:
		"kran":
			return Kran.bauen(s)
		"bagger":
			return Bagger.bauen(s)
		"container":
			return Cont.lager(q["col"], s)
		"buero":
			return Cont.buero(Color(0.15, 0.35, 0.65), s, false)
		"tuer":
			return Cont.tuer(Color(0.12, 0.28, 0.5), s)
		"rohbau":
			return Geruest.rohbau(s)
	return Ding.bauen(art, s, q)


static func netze_fuer(art: String, q: Dictionary, stufen: int) -> Array:
	"""die Fassungen 0 … stufen - 1 einer Form, einmal gebaut für alle Szenen"""
	var key := art + str(q)
	if not _netze.has(key):
		_netze[key] = []
	var l: Array = _netze[key]
	if l.size() < stufen:
		Sperre.warten(Sperre._nr)                                  # gleich welcher Art: dieselben Baukästen, dieselben Listen
	while l.size() < stufen:
		var d := _rechne(art, q, l.size()).daten()
		var weiss := Auto.schnee_daten([d[1], null])
		l.append([Netz.aus_daten(d, LACK, [0]), Netz.aus_daten(d, LACK, [1]), Netz.aus_daten(d, LACK, [2, 3, 4]),
				Auto.aus_daten(weiss) if weiss[0] != null else null, Netz.aus_daten(d, LACK, [0, 1]) if l.is_empty() else l[0][4]])
		gebaut += 1
	return l


func _dazu(eltern: Node3D, xf: Transform3D, art: String, q: Dictionary, alte: Array) -> Dictionary:
	var h := Node3D.new()
	h.name = "bau_neu"
	h.transform = xf
	eltern.add_child(h, true)
	var e := {"node": h, "art": art, "q": q, "stufe": -1, "alte": alte, "scheibe": null}
	for k: String in ["haus", "auto", "klar", "schatten", "schnee"]:
		var mi := MeshInstance3D.new()
		mi.name = k
		mi.layers = 1
		h.add_child(mi)
		e[k] = mi
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	(e["schatten"] as MeshInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY      # immer die leichte Fassung
	(e["schnee"] as MeshInstance3D).layers = int(m.HELPER_LAYER)   # nie für MoveEye; auf der Foto-Ebene nur, solange Schnee liegt (_wetter)
	(e["schnee"] as MeshInstance3D).visible = false
	e["netze"] = netze_fuer(art, q, 1 if leicht(m) else 3)
	teile.append(e)
	_stellen(e, 0)
	_alt_zeigen(e)
	return e


func _stellen(e: Dictionary, s: int) -> void:
	if int(e["stufe"]) == s:
		return
	e["stufe"] = s
	var l: Array = e["netze"][s]
	(e["haus"] as MeshInstance3D).mesh = l[0]
	(e["auto"] as MeshInstance3D).mesh = l[1]
	(e["klar"] as MeshInstance3D).mesh = l[2]
	(e["schnee"] as MeshInstance3D).mesh = l[3]
	(e["schatten"] as MeshInstance3D).mesh = l[4]


func _alt_zeigen(e: Dictionary) -> void:
	(e["node"] as Node3D).visible = not alt
	for k in e["alte"]:
		if is_instance_valid(k):
			k.visible = alt
	if e["scheibe"] != null and is_instance_valid(e["scheibe"]):
		(e["scheibe"] as Node3D).position.z = 1.22 if alt else SCHEIBE_Z


# ---- laufend --------------------------------------------------------------------------------------------------------------
func _process(dt: float) -> void:
	_t -= dt
	if _t > 0.0:
		return
	_t = TAKT
	stand()


func augen() -> Array:
	var out := [Vector3(0, 1.2, 0)]
	if m.get("head") != null and (m.head as Node3D).is_inside_tree():
		out[0] = m.head.global_position
	var c := get_viewport().get_camera_3d() if is_inside_tree() else null
	if c != null:
		out.append(c.global_position)
	if m.get("view_cam") != null and m.view_cam.is_inside_tree():
		out.append(m.view_cam.global_position)
	return out


func abstand(e: Dictionary, a: Array) -> float:
	"""bis zum nächsten Punkt des Teils (der Zaun ist 44 m lang)"""
	var n: Node3D = e["node"]
	var box := AABB()
	for k: String in ["haus", "auto"]:
		var netz: Mesh = (e[k] as MeshInstance3D).mesh
		if netz != null:
			box = netz.get_aabb() if box.size == Vector3.ZERO else box.merge(netz.get_aabb())
	var d := INF
	for p: Vector3 in a:
		var l := n.global_transform.affine_inverse() * p
		d = minf(d, l.distance_to(l.clamp(box.position, box.end)))
	return d


func stand() -> void:
	"""Fassung je Teil nach Abstand, Testlauf, Wetter"""
	teile = teile.filter(func(e: Dictionary) -> bool: return is_instance_valid(e["node"]))
	var soll := soll_alt(m)
	if soll != alt:
		alt = soll
		for e: Dictionary in teile:
			_alt_zeigen(e)
	_wetter()
	if alt:
		return
	var a := augen()
	for e: Dictionary in teile:
		var s := 0
		if not leicht(m) and (e["netze"] as Array).size() == 3:
			var d := abstand(e, a)
			var weit: Array = WEIT_KRAN if e["art"] == "kran" else (WEIT_ZAUN if e["art"] == "bauzaun" else WEIT)
			for k in [2, 1]:
				if d < float(weit[k]) + (LUFT if int(e["stufe"]) >= k else 0.0):
					s = k
					break
		_stellen(e, s)


func _wetter() -> void:
	"""dieselben Werte wie haeuser_einbau.gd _wetter() (in manchen Szenen steht kein Haus); Schnee auf den runden Teilen wie auto_einbau.gd"""
	var st := Haus.stoff()
	st.set_shader_parameter("nacht", clampf((0.30 - float(m.light_level())) / 0.18, 0.0, 1.0))
	var weiss := 0.0
	var nass := 0.0
	if m.get("grass_mat") is ShaderMaterial:
		var w = m.grass_mat.get_shader_parameter("snow_amount")
		weiss = float(w) if w != null else 0.0
		w = m.grass_mat.get_shader_parameter("wet")
		nass = float(w) if w != null else 0.0
	st.set_shader_parameter("schnee", clampf(weiss * 1.1, 0.0, 1.0))
	st.set_shader_parameter("nass", nass)
	Haus.einfach(leicht(m))
	Auto.nass(nass)
	Netz.tageslicht(float(m.light_level()))
	var dinge = m.schnee.dinge if m.get("schnee") != null else null
	var da: bool = dinge != null and bool(dinge._soll) and not alt
	var weit: float = float(dinge.grenzen()[0]) if da else 0.0
	for e: Dictionary in teile:
		var b: MeshInstance3D = e["schnee"]
		if da and b.mesh != null and abstand(e, [dinge._mitte]) < weit:
			if not b.visible:
				b.material_override = _schnee(e)
				b.layers = int(m.HELPER_LAYER) | int(m.FOTO_LAYER)           # wie die Hauben: nur im Fenster
				b.visible = true
		elif b.visible:
			b.visible = false
			b.layers = int(m.HELPER_LAYER)


func _schnee(e: Dictionary) -> ShaderMaterial:
	if not e.has("decke"):
		var s := ShaderMaterial.new()
		s.shader = load("res://shaders/schnee_ding.gdshader")
		s.set_shader_parameter("noise_tex", m.noise_tex)
		if DRIN.has(e["art"]):
			var r: Array = DRIN[e["art"]]
			var null_ := Projection.IDENTITY
			s.set_shader_parameter("raeume", 1)
			s.set_shader_parameter("raum_inv", [Projection((e["node"] as Node3D).global_transform.affine_inverse()), null_, null_, null_, null_, null_])
			s.set_shader_parameter("raum_min", PackedVector3Array([r[0]]))
			s.set_shader_parameter("raum_max", PackedVector3Array([r[1]]))
		e["decke"] = s
	return e["decke"]
