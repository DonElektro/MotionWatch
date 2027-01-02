extends Node3D
## Park-Dinge (Nr. haeuser-3, Punkt 7): bringt Boote, Spielplatz, Hecken, Brunnen, Bänke und Lampen in die Welten. Die alten Teile werden weiter
## gebaut und bleiben im Wärmebild; Hindernisse, Höhen, Sitzplätze, Lichter und Zufall stehen weiter in bib_objekte.gd und scenes.gd. Aufrufe dort:
##   stelle(bib, kind, q, xf) in add() · viele(bib, kind, liste, q, neue) in many()           (Bibliothek: Ferienpark, Dorf, Hof, Lager, Bergtal)
##   knoten(sc, kind, n, q): Bank, Sandkasten, Hecke an einem Knoten · lampe(sc, p, h, neue): lamp_post() · versteck(sc, kind, p, dreh, neue): prop()
## neue = die Knoten, die der Aufruf angelegt hat. Gleiche Dinge zeichnet ein MultiMesh je Form und Abstandsstufe (auch wenn es nur eines gibt).
## Alle Fassungen entstehen beim Bauen der Szene im Hauptfaden (zusammen höchstens rund 0,5 s, danach gemerkt), im Spiel nur die Geranien-Schale
## des Brunnens neu, wenn der Winter kommt oder geht. Rechnet gerade ein Faden der Häuser, wird auf ihn gewartet (feste Listen: faden_sperre.gd).
## Leichte Fassung (Pi, Handy, Browser, «einfach»): nur Stufe 0. Wie früher: --quality (Flora «alt»), Testlauf, Prüfstand, MW_PARK=alt.
## Test: werkzeuge/park_einbau_test.gd, Bilder: werkzeuge/park_bilder.gd (Studio), werkzeuge/park_welt_bilder.gd (echte Welt)

const Quality = preload("res://scripts/quality.gd")
const Flora = preload("res://scripts/flora.gd")
const Netz = preload("res://scripts/park_netz.gd")
const Sperre = preload("res://scripts/faden_sperre.gd")
const Boote = preload("res://scripts/park_boote.gd")
const Spiel = preload("res://scripts/park_spielplatz.gd")
const Wege = preload("res://scripts/park_wege.gd")
const Worlds = preload("res://scripts/worlds.gd")

const BOOTE := ["rowboat", "pedalboat", "sailboat", "sunken_boat", "boat"]
const SPIEL := ["swing", "slide", "sandpit", "climbing", "seesaw"]
const WEGE := ["hedge", "fountain", "trough", "bench", "lamp"]
const WEIT := [INF, 26.0, 9.0]                 # m: bis hier gilt die Stufe
const WEIT_HECKE := [INF, 22.0, 6.0]            # die Zweige sind durchbrochene Karten und kosten am meisten Bildzeit
const LUFT := 2.0                              # m: so viel später wieder zurück (kein Hin und Her)
const SCHATTEN := 150.0                        # m: weiter weg wirft nichts mehr Schatten (wie many() in bib_objekte.gd)
const TAKT := 0.25
const HECKE_LANG := 6.0                        # m: längere Hecken aus mehreren Stücken

var m
var teile: Array = []                          # {form, lokal, anker, lage, stufe, weit, alte, bib, kind, q, glut}
var formen := {}                               # Name -> {netze, mm [je Stufe [fest, licht]], …}
var alt := false
var winter := false
var _t := 0.0
var _auge := Vector3.INF
static var _daten := {}                        # Form -> [je Stufe daten()]
static var _netze := {}                        # Form -> [je Stufe [fest, licht]]
static var _laub := {}                         # Farbe -> Material der Zweige
static var gebaut := 0                         # Zähler (Test)


# ---- Fragen ---------------------------------------------------------------------------------------------------------------
static func an(main) -> bool:
	return main != null and OS.get_environment("MW_PARK") != "alt" and Flora.stufe(main) != "alt"


static func hat(kind: String) -> bool:
	return kind in BOOTE or kind in SPIEL or kind in WEGE


static func leicht(main) -> bool:
	return Quality.lite() or OS.has_feature("web") or str(main.quality) == "simple"


static func soll_alt(main) -> bool:
	"""Testlauf und Prüfstand sehen die alten Teile (wie bau_einbau.gd)"""
	if main == null:
		return false
	if OS.get_environment("MW_PARK") == "alt":
		return true
	if main.get("testrun") != null and main.testrun.running:
		return true
	return main.get("pruef") != null and main.pruef.running


# ---- Aufrufe der Bibliothek -------------------------------------------------------------------------------------------------
static func verwalter(main, wurzel: Node3D) -> Node3D:
	var v: Node3D = wurzel.get_node_or_null("park_neu")
	if v == null or v.is_queued_for_deletion():
		v = (load("res://scripts/park_einbau.gd") as GDScript).new()
		v.name = "park_neu"
		v.m = main
		v.alt = soll_alt(main)
		v.winter = _schnee_da(main)
		wurzel.add_child(v)
	return v


static func stelle(bib, kind: String, q: Dictionary, xf: Transform3D) -> void:
	"""ein Ding aus add(): seine alten Teile liegen nur im Wärmebild; braucht sie der Testlauf, entstehen sie dann (_alt_bauen)"""
	var v := verwalter(bib.m, bib.root)
	v._dazu(bib, kind, q, xf, null, [])


static func viele(bib, kind: String, liste: Array, q: Dictionary, neue: Array) -> void:
	"""many(): liste = [[Ort, Drehung, Grösse?], …]"""
	var v := verwalter(bib.m, bib.root)
	var alte := neue.filter(func(x: Node) -> bool: return x is MultiMeshInstance3D and x.layers == 1)
	for e: Array in liste:
		var sc := float(e[2]) if e.size() > 2 else float(q.get("scale", 1.0))
		v._dazu(bib, kind, q, Transform3D(Basis(Vector3.UP, float(e[1])).scaled(Vector3.ONE * sc), e[0]), null, alte)


# ---- Aufrufe aus scenes.gd --------------------------------------------------------------------------------------------------
static func knoten(sc, kind: String, n: Node3D, q: Dictionary) -> void:
	"""ein Ding, dessen alte Teile unter dem Knoten n liegen; verschwindet oder wandert n, geht das neue mit"""
	verwalter(sc.m, sc.root)._dazu(null, kind, q, Transform3D(), n, _bilder(n.get_children()))


static func lampe(sc, p: Vector3, h: float, neue: Array) -> void:
	"""lamp_post(): der leuchtende Kopf bleibt derselbe Knoten (licht.gd schaltet ihn) und bekommt nur eine neue Form"""
	var alte := _bilder(neue)
	var glut: MeshInstance3D = null
	for k: MeshInstance3D in alte:
		if k.material_override in sc.m.lamp_mats:
			glut = k
	if glut == null:
		return
	alte.erase(glut)
	var v := verwalter(sc.m, sc.root)
	var e: Dictionary = v._dazu(null, "lamp", {"style": "lantern", "h": h - 0.1}, glut.transform.affine_inverse() * Transform3D(Basis(), p), glut, alte)
	e["glut"] = [glut, glut.mesh]
	v._glut_setzen(e)


static func versteck(sc, kind: String, _p: Vector3, _dreh: float, neue: Array) -> void:
	var v := verwalter(sc.m, sc.root)
	neue = neue.filter(func(x: Node) -> bool: return x is Node3D)
	if neue.is_empty():
		return
	if kind == "hedge":                                          # ein Kasten direkt in der Szene, die Länge ist gewürfelt
		var k := neue[0] as MeshInstance3D
		if k != null and k.mesh is BoxMesh:
			var g: Vector3 = (k.mesh as BoxMesh).size
			v._dazu(null, "hedge", {"len": g.x, "h": g.y, "dick": g.z}, Transform3D(Basis(), Vector3(0, -g.y / 2, 0)), k, [k])
	elif kind == "boat":
		var alte := _bilder((neue[0] as Node3D).get_children())
		if not alte.is_empty():
			v._dazu(null, "boat", {"col": _farbe(alte[0])}, Transform3D(), neue[0], alte)


static func _bilder(l: Array) -> Array:
	return l.filter(func(x: Node) -> bool: return x is MeshInstance3D and x.layers == 1)


static func _farbe(k: MeshInstance3D) -> Color:
	var mt := k.material_override as StandardMaterial3D
	return mt.albedo_color if mt != null else Color(0.85, 0.85, 0.82)


# ---- Formen -----------------------------------------------------------------------------------------------------------------
func _dazu(bib, kind: String, q: Dictionary, xf: Transform3D, anker: Node3D, alte: Array) -> Dictionary:
	"""anker = Knoten, an dem das Ding hängt (xf gilt dann in ihm); sonst liegt xf im Raum der Wurzel"""
	var stueck := [[kind, q, xf]]
	if kind == "hedge":                                          # Längen auf halbe Meter, Höhen auf 5 cm gerundet und gestreckt: wenige Formen
		stueck = []
		var l := float(q.get("len", 2.5))
		var h := float(q.get("h", 1.6))
		var n := maxi(1, ceili(l / HECKE_LANG - 0.01))
		var fl := maxf(0.5, snappedf(l / n, 0.5))
		var fh := maxf(0.3, snappedf(h, 0.05))
		var form := {"len": fl, "h": fh, "col": q.get("col", "2f5a24"), "dick": snappedf(float(q.get("dick", 0.9)), 0.1)}
		for i in range(n):
			stueck.append([kind, form, xf * Transform3D(Basis.from_scale(Vector3(l / n / fl, h / fh, 1.0)), Vector3(l * ((i + 0.5) / n - 0.5), 0, 0))])
	var e := {}
	for i in range(stueck.size()):
		e = {"kind": kind, "q": _nur(kind, stueck[i][1], bib, stueck[i][2]), "lokal": stueck[i][2], "anker": anker, "haengt": anker != null, "lage": stueck[i][2], "stufe": -2, "fern": INF,
				"weit": _weit(bib, kind, q), "alte": alte if i == 0 else [], "bib": bib if anker == null and alte.is_empty() else null, "alt_q": q, "glut": null}
		if anker != null:
			e["lage"] = _von(anker) * (stueck[i][2] as Transform3D)
		e["form"] = _form(e, bib)
		teile.append(e)
		_alt_zeigen(e)
	_auge = Vector3.INF
	_t = 0.0
	return e


func _von(anker: Node3D) -> Transform3D:
	"""die Lage des Ankers im Raum der Wurzel"""
	var t := anker.transform
	var n := anker.get_parent()
	while n != null and n != get_parent():
		if n is Node3D:
			t = (n as Node3D).transform * t
		n = n.get_parent()
	return t


func _nur(kind: String, q: Dictionary, bib, xf: Transform3D) -> Dictionary:
	"""nur, was die Form bestimmt (gleiche Form = ein MultiMesh)"""
	match kind:
		"rowboat":
			return {"len": float(q.get("len", 3.6)), "col": q.get("col", "d8d8d0"), "tief": 0.12 if _im_wasser(bib, xf) else 0.0}
		"pedalboat":
			return {"col": q.get("col", "f2c22e")}
		"sailboat":
			return {"len": float(q.get("len", 7.0))}
		"boat":
			return {"col": q["col"]}
		"swing":
			return {"seats": int(q.get("seats", 2))}
		"slide":
			return {"h": float(q.get("h", 2.0))}
		"sandpit":
			return {"w": float(q.get("w", 4.0))}
		"hedge":
			return q
		"fountain":
			return {"r": float(q.get("r", 2.0)), "blumen": not winter}
		"trough":
			return {"len": float(q.get("len", 3.0)), "ice": bool(q.get("ice", false))}
		"bench":
			return {"col": q["col"]} if q.has("col") else {}
		"lamp":
			var st := str(q.get("style", "lantern"))
			return {"style": st, "h": snappedf(float(q.get("h", 3.5)), 0.05)} if not st in ["path", "street"] else {"style": st}
	return {}


func _im_wasser(bib, xf: Transform3D) -> bool:
	if bib == null:
		return false
	var w: Vector3 = (bib.to_world as Transform3D) * xf.origin
	return float(m.ground_y(w.x, w.z)) < w.y - 0.25


func _weit(bib, kind: String, q: Dictionary) -> float:
	"""so weit sichtbar wie die alten Teile (bib_objekte.gd _lod); Dinge aus scenes.gd immer"""
	if bib == null:
		return INF
	var art := "small"
	match kind:
		"sailboat":
			art = "big"
		"hedge", "fountain", "trough":
			art = "mid"
		"lamp":
			art = "small" if str(q.get("style", "")) == "path" else "mid"
	var lite: bool = bib.is_lite()
	if art == "big":
		return 320.0 if lite else INF
	return (110.0 if lite else 170.0) if art == "mid" else (45.0 if lite else 75.0)


static func _rechne(kind: String, q: Dictionary, s: int) -> Netz:
	if kind in BOOTE:
		return Boote.bauen(kind, s, q)
	if kind in SPIEL:
		return Spiel.bauen(kind, s, q)
	return Wege.bauen(kind, s, q)


static func netze_fuer(main, kind: String, q: Dictionary, stufen: int) -> Array:
	"""die Fassungen 0 … stufen - 1 einer Form, je [alles Feste, Leuchtkörper], einmal gebaut für alle Szenen"""
	var key := kind + str(q)
	if not _netze.has(key):
		_netze[key] = []
	var l: Array = _netze[key]
	if l.size() < stufen:
		Sperre.warten(Sperre._nr)                                  # gleich welcher Art: dieselben Baukästen, dieselben Listen
	while l.size() < stufen:
		var d := _rechne(kind, q, l.size()).daten()
		var laub: Material = null
		if kind == "hedge":
			var col := Netz.f(q["col"])
			if not _laub.has(col):
				_laub[col] = Netz.laub_stoff(col, main.noise_tex)
			laub = _laub[col]
		var licht = d[Netz.F_LICHT]
		d[Netz.F_LICHT] = null
		var b: ArrayMesh = null
		if licht != null:
			b = ArrayMesh.new()
			b.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, licht)
		l.append([Netz.aus_daten(d, laub), b])
		gebaut += 1
	return l


func _form(e: Dictionary, bib) -> String:
	var k: String = str(e["kind"]) + str(e["q"]) + ("" if bib != null else "_s")
	if formen.has(k):
		return k
	var f := {"netze": netze_fuer(m, e["kind"], e["q"], 1 if leicht(m) else 3), "mm": [], "kind": e["kind"], "schatten": null}
	var klein: bool = float(e["weit"]) < 100.0
	for s in range((f["netze"] as Array).size()):
		var paar := []
		for i in range(2):
			var netz: Mesh = f["netze"][s][i]
			if netz == null or (i == 1 and bib == null):              # Platzlampe: dort leuchtet der alte Knoten
				paar.append(null)
				continue
			var mm := MultiMesh.new()
			mm.transform_format = MultiMesh.TRANSFORM_3D
			mm.use_custom_data = e["kind"] == "hedge" and s > 0       # baum_karten.gdshader liest dort die Nummer der Farbe (0)
			mm.use_colors = mm.use_custom_data                         # ohne eigene Farben wären die Eckfarben dann schwarz (Kompatibilitäts-Grafik)
			mm.mesh = netz
			var mi := MultiMeshInstance3D.new()
			mi.name = "%s_%d%s" % [e["kind"], s, "" if i == 0 else "_licht"]
			mi.multimesh = mm
			mi.layers = 1
			mi.visible = false
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			if i == 1:
				mi.material_override = bib._gmat(bib.cc("ffe2a8" if str(e["q"]["style"]) == "lantern" or not str(e["q"]["style"]) in ["path", "street"] else "fff0c8"))
			add_child(mi, true)
			paar.append(mi)
		f["mm"].append(paar)
	# Schatten wirft immer die leichte Fassung (wie bau_einbau.gd); wer: wie bei den alten Teilen, dazu die nahen kleinen Dinge. Segel sind
	# hauchdünn und würden sich selbst streifen
	if e["kind"] != "sailboat" and not (bib != null and bib.is_lite()) and not (klein and leicht(m)):
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = f["netze"][0][0]
		var mi := MultiMeshInstance3D.new()
		mi.name = "%s_schatten" % e["kind"]
		mi.multimesh = mm
		mi.layers = 1
		mi.visible = false
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
		add_child(mi, true)
		f["schatten"] = mi
	f["klein"] = klein
	formen[k] = f
	return k


# ---- alt und neu ------------------------------------------------------------------------------------------------------------
func _alt_zeigen(e: Dictionary) -> void:
	if alt and e["bib"] != null and (e["alte"] as Array).is_empty():
		_alt_bauen(e)
	for k in e["alte"]:
		if is_instance_valid(k):
			k.visible = alt
	_glut_setzen(e)


func _alt_bauen(e: Dictionary) -> void:
	"""die alten Teile eines Dings aus add(), so wie sie die Bibliothek sonst in ihre Sammelnetze legt"""
	var bib = e["bib"]
	var d: Dictionary = bib.make(e["kind"], e["alt_q"])
	var st := {}
	for part: Array in d["p"]:
		if bib._skip(part):
			continue
		var glow = bib._glow_of(part[7])
		var mt: Material = bib._gmat(glow) if glow != null else bib._vmat(bib._kind_of(part[11] if part.size() > 11 and part[11] != null else d["t"]))
		if not st.has(mt):
			st[mt] = SurfaceTool.new()
			st[mt].begin(Mesh.PRIMITIVE_TRIANGLES)
		bib._append(st[mt], part, Transform3D.IDENTITY)
	for mt: Material in st:
		var mi := MeshInstance3D.new()
		mi.name = "alt_" + str(e["kind"])
		mi.mesh = st[mt].commit()
		mi.layers = 1
		mi.material_override = mt
		bib._lod(mi, str(d["lod"]))
		mi.transform = e["lage"]
		add_child(mi, true)
		e["alte"].append(mi)


func _glut_setzen(e: Dictionary) -> void:
	"""die leuchtende Kiste der Platzlampe: alte Form oder der neue Leuchtkörper am selben Knoten"""
	if e["glut"] == null or not is_instance_valid(e["glut"][0]):
		return
	var k: MeshInstance3D = e["glut"][0]
	if alt:
		k.mesh = e["glut"][1]
		k.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
		return
	k.mesh = _glut_netz(e["q"], maxi(0, mini(int(e["stufe"]), (formen[e["form"]]["netze"] as Array).size() - 1)), (e["lokal"] as Transform3D).origin.y)
	k.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


static func _glut_netz(q: Dictionary, s: int, hoch: float) -> ArrayMesh:
	"""der Leuchtkörper, um hoch verschoben (der alte Knoten sitzt oben am Mast)"""
	var key := "glut_" + str([q, s, snappedf(hoch, 0.01)])
	if not _daten.has(key):
		var a: Array = (_netze["lamp" + str(q)][s][1] as ArrayMesh).surface_get_arrays(0).duplicate()
		var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
		for i in range(v.size()):
			v[i].y += hoch
		a[Mesh.ARRAY_VERTEX] = v
		var am := ArrayMesh.new()
		am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
		_daten[key] = am
	return _daten[key]


# ---- laufend ----------------------------------------------------------------------------------------------------------------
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


func stand() -> void:
	"""Fassung je Ding nach Abstand, Testlauf, Winter, Wetter"""
	if m == null or is_queued_for_deletion() or not is_inside_tree():
		return
	var neu := _auge == Vector3.INF
	var n0 := teile.size()
	teile = teile.filter(func(e: Dictionary) -> bool: return not e["haengt"] or (is_instance_valid(e["anker"]) and not (e["anker"] as Node).is_queued_for_deletion()))
	neu = neu or teile.size() != n0
	var soll := soll_alt(m)
	if soll != alt:
		alt = soll
		neu = true
		for e: Dictionary in teile:
			_alt_zeigen(e)
	var w := _schnee_da(m, winter)
	if w != winter:
		winter = w
		for e: Dictionary in teile:
			if e["kind"] == "fountain":
				e["q"]["blumen"] = not winter
				e["form"] = _form(e, e["bib"])
				neu = true
	_wetter()
	var a := augen()
	for e: Dictionary in teile:                                       # Anker, die wandern («Mein Zuhause» beim Einrichten)
		if e["haengt"]:
			var l: Transform3D = _von(e["anker"]) * (e["lokal"] as Transform3D)
			if not l.is_equal_approx(e["lage"]):
				e["lage"] = l
				neu = true
	var summe := Vector3.ZERO
	for p: Vector3 in a:
		summe += p * 1.37
	if not neu and summe.distance_to(_auge) < 0.3:
		return
	_auge = summe
	var inv := global_transform.affine_inverse()
	a = a.map(func(p: Vector3) -> Vector3: return inv * p)
	for e: Dictionary in teile:
		var d := INF
		for p: Vector3 in a:
			d = minf(d, p.distance_to((e["lage"] as Transform3D).origin))
		neu = neu or (d < SCHATTEN) != (float(e["fern"]) < SCHATTEN)
		e["fern"] = d
		var s := 0
		if d > float(e["weit"]) + 8.0 or alt:
			s = -1
		elif not leicht(m) and (formen[e["form"]]["netze"] as Array).size() == 3:
			for k in [2, 1]:
				if d < float((WEIT_HECKE if e["kind"] == "hedge" else WEIT)[k]) + (LUFT if int(e["stufe"]) >= k else 0.0):
					s = k
					break
		if s != int(e["stufe"]):
			e["stufe"] = s
			neu = true
			_glut_setzen(e)
	if neu:
		_verteilen()


func _verteilen() -> void:
	var l := {}
	for e: Dictionary in teile:
		if int(e["stufe"]) >= 0:
			var k := [e["form"], e["stufe"]]
			if not l.has(k):
				l[k] = []
			l[k].append(e["lage"])
			if float(e["fern"]) < SCHATTEN and (int(e["stufe"]) > 0 or not formen[e["form"]]["klein"]):
				var k2 := [e["form"], "schatten"]
				if not l.has(k2):
					l[k2] = []
				l[k2].append(e["lage"])
	for name: String in formen:
		var mm: Array = formen[name]["mm"]
		for s in range(mm.size()):
			var lagen: Array = l.get([name, s], [])
			for mi: MultiMeshInstance3D in mm[s]:
				if mi != null:
					_fuellen(mi, lagen)
		if formen[name]["schatten"] != null:
			_fuellen(formen[name]["schatten"], l.get([name, "schatten"], []))


static func _fuellen(mi: MultiMeshInstance3D, lagen: Array) -> void:
	mi.visible = not lagen.is_empty()
	if mi.multimesh.instance_count != lagen.size():
		mi.multimesh.instance_count = lagen.size()
	for i in range(lagen.size()):
		mi.multimesh.set_instance_transform(i, lagen[i])
		if mi.multimesh.use_custom_data:
			mi.multimesh.set_instance_custom_data(i, Color(0, 0, 0, 0))
			mi.multimesh.set_instance_color(i, Color.WHITE)


static func _schnee_da(main, war := false) -> bool:
	"""liegt Schnee? (Schwellen wie haeuser_einbau.gd; im Bergtal gilt die Jahreszeit, dort bleibt snow_amount 0)"""
	if main == null:
		return false
	if Worlds.world_of(main.scene) == "bergtal" and load("res://scripts/bergtal.gd").season_of(main) == "winter":
		return true
	if not main.get("grass_mat") is ShaderMaterial:
		return false
	var w: Variant = main.grass_mat.get_shader_parameter("snow_amount")
	return w != null and float(w) > (0.25 if war else 0.40)


func _wetter() -> void:
	"""dieselben Werte wie haeuser_einbau.gd _wetter() (in manchen Szenen steht kein Haus); die Zweige bekommen den Wind"""
	var st := Netz.stoff()
	st.set_shader_parameter("nacht", clampf((0.30 - float(m.light_level())) / 0.18, 0.0, 1.0))
	var weiss := 0.0
	var nass := 0.0
	if m.get("grass_mat") is ShaderMaterial:
		var w: Variant = m.grass_mat.get_shader_parameter("snow_amount")
		weiss = float(w) if w != null else 0.0
		w = m.grass_mat.get_shader_parameter("wet")
		nass = float(w) if w != null else 0.0
	st.set_shader_parameter("schnee", clampf(weiss * 1.1, 0.0, 1.0))
	st.set_shader_parameter("nass", nass)
	Netz.einfach(leicht(m))
	for l in _laub.values():
		if l != null:
			(l as ShaderMaterial).set_shader_parameter("wind", maxf(float(m.wind), 0.01))
