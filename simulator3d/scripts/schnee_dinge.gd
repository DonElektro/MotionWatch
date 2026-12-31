extends Node
## Schnee auf festen Dingen (Nr. haeuser-3, Punkt 2): legt rund um die Ansicht eine zweite Schicht (material_overlay,
## shaders/schnee_ding.gdshader) auf parkierte Autos, Zäune, Wohnwagen, Tische, Baumstämme. Gesteuert von scripts/schnee.gd:
##   stellen(deckung, mitte)  darf jedes Bild kommen; gesucht und angelegt wird in kleinen Stücken (_process)
##   weg()                    räumt sofort alles ab
##
## Gesucht wird nur in main.scene_parent: Besucher, Tiere, fahrende Autos, die eigene Figur und MoveEye liegen nicht dort. Was sich doch
## bewegt (Karussell, Tür), verliert die Schicht beim nächsten Durchgang und bekommt sie nie wieder. Keine Schicht auf Glas,
## Leuchten, Stoff, flachen Bodenflächen, in Häusern und wo schon ein material_overlay ist.
## Hecken (vegetation.gd hedge) bekommen oben eine zusammenhängende Haube, ein eigenes Netz nur auf den Ebenen des Fensters.
## Pflanzen und Zeltstoff schneien in ihren eigenen Shadern ein (schnee_teile.gdshaderinc), Dächer in haeuser.gdshader.
## Test: werkzeuge/schnee_dinge_test.gd, Bilder: werkzeuge/schnee_dinge_bilder.gd

const Stil = preload("res://scripts/bergtal_stil.gd")
const Quality = preload("res://scripts/quality.gd")
const GLAS := Color(0.15, 0.2, 0.25)       # scenes.gd static_car, caravan: Scheiben ohne durchsichtiges Material
const NEU_AB := 8.0                        # m Weg der Ansicht: neu suchen
const NEU_S := 8.0                         # s: sonst so oft (neue Dinge, Bewegtes)
const JE_BILD_US := 700                    # so lange wird je Bild gesucht
const JE_BILD := 6                         # so viele Schichten je Bild anlegen oder abräumen

var main
var hauben := {}                           # Nummer einer Hecke -> [Hecke, Haube]
var _hecken: Array = []                    # beim Suchen gefunden
var _mats := {}                            # halbe Höhe eines Quaders in cm (0 = andere Netze) -> Material
var an := {}                               # Knoten-Nummer -> [Knoten, Lage beim Anlegen]
var _nie := {}                             # Knoten-Nummern, die sich bewegt haben
var _soll := false
var _mitte := Vector3.ZERO
var _mitte_alt := Vector3.INF
var _t := 0.0
var _stapel: Array = []                    # Suche: noch zu besuchende Knoten
var _suche := false
var _funde: Array = []                     # [Abstand, Knoten]
var _dazu: Array = []
var _ab: Array = []
var _raeume: Array = []                    # [Lage umgekehrt, AABB]: Innenräume
var _raeume_da: Array = []                 # dieselben, nach der Suche: gelten in den Materialien
var _bloecke: Array = []                   # Hindernisse ab 2 m Höhe rund um die Ansicht


func grenzen() -> Array:
	"""[Weite in m, höchstens so viele Netze]"""
	if Quality.lite():
		return [25.0, 30]
	if main != null and str(main.get("grafik_mode")) in ["hoch", "ultra"]:
		return [90.0, 300]
	return [60.0, 150]


func stellen(deckung: float, mitte: Vector3) -> void:
	if main == null or main.scene_parent == null:
		return
	if get_parent() == null:
		main.add_child(self)
	if deckung <= 0.02:
		if _soll or not an.is_empty():
			weg()
		return
	_soll = true
	_mitte = mitte


func weg() -> void:
	_soll = false
	_suche = false
	_mitte_alt = Vector3.INF
	_t = 0.0
	for l in [_stapel, _funde, _dazu, _ab, _raeume, _bloecke, _hecken]:
		(l as Array).clear()
	for k in an.keys():
		_abnehmen(k)
	an.clear()
	for k in hauben.keys():
		_haube_weg(k)
	_nie.clear()


func neu() -> void:
	"""die Szene ist neu gebaut: gleich suchen, nicht erst nach NEU_S"""
	_t = 0.0
	_mitte_alt = Vector3.INF


func fertig() -> bool:
	"""alles angelegt, was gerade nötig ist (Test, Bilder)"""
	return _soll and not _suche and _dazu.is_empty() and _ab.is_empty() and _mitte_alt != Vector3.INF


func _exit_tree() -> void:
	weg()


func _process(dt: float) -> void:
	if not _soll or main == null or not is_instance_valid(main.scene_parent):
		return
	if _suche:
		_suchen()
		return
	for i in range(JE_BILD):
		if not _ab.is_empty():
			_abnehmen(_ab.pop_back())
		elif not _dazu.is_empty():
			_anlegen(_dazu.pop_back())
		else:
			break
	_t -= dt
	if _ab.is_empty() and _dazu.is_empty() and (_t <= 0.0 or _mitte.distance_to(_mitte_alt) > NEU_AB):
		_beginnen()


# ---- suchen -------------------------------------------------------------------------------------------------------------
func _beginnen() -> void:
	_t = NEU_S
	_mitte_alt = _mitte
	_suche = true
	_funde.clear()
	_stapel = [main.scene_parent]
	_raeume.clear()
	_bloecke.clear()
	_hecken.clear()
	var bt = main.scenes.data.get("bergtal") if main.scenes != null else null       # Berghütten (bergtal_stil.gd RAEUME, Tal-Koordinaten)
	if bt != null and bt.get("orte") != null and bt.get("tal") != null and is_instance_valid(bt.tal):
		for k in Stil.RAEUME:
			if bt.orte._xf.has(k):
				var r: Array = Stil.RAEUME[k]
				_raeume.append([(bt.orte._xf[k] as Transform3D).affine_inverse() * (bt.tal as Node3D).global_transform.affine_inverse(),
						AABB(r[0], (r[1] as Vector3) - (r[0] as Vector3) - Vector3(0.0, 0.45, 0.0))])      # (das Dach selbst liegt darüber)
	var weit: float = grenzen()[0]
	for o in main.obstacles:
		if o.has("h") and float(o.get("ht", 0.0)) >= 2.0 and not o.has("wasser") \
				and (o["c"] as Vector2).distance_to(Vector2(_mitte.x, _mitte.z)) < weit + 30.0:
			_bloecke.append(o)


func _suchen() -> void:
	var t0 := Time.get_ticks_usec()
	while not _stapel.is_empty():
		var n = _stapel.pop_back()
		if not is_instance_valid(n):
			continue
		if n is Node3D and not (n as Node3D).visible:
			continue
		if n is GeometryInstance3D:
			var d := _pruefen(n)
			if d < INF:
				_funde.append([d, n])
		if (n as Node).has_meta("hedge"):
			_hecken.append(n)
		if not _zu(n):
			_stapel.append_array((n as Node).get_children())
		if Time.get_ticks_usec() - t0 > JE_BILD_US:
			return
	_suche = false
	_auswerten()


func _zu(n: Node) -> bool:
	"""Äste des Baums, in denen nichts zu suchen ist: Figuren und das Innere der Häuser"""
	if n.name == &"zelt_dach":                 # Firstzelt (camping_schoen.gd): der Zeltboden bleibt frei
		_raeume.append([(n as Node3D).global_transform.affine_inverse(), AABB(Vector3(-1.25, -0.2, -1.2), Vector3(2.5, 0.7, 2.4))])
	if n.name == &"begehbar":
		var p = n.get("plan")
		if typeof(p) == TYPE_DICTIONARY and p.has("raum"):
			var r: Rect2 = p["raum"]
			_raeume.append([(n as Node3D).global_transform.affine_inverse(), AABB(Vector3(r.position.x, -1.0, r.position.y), Vector3(r.size.x, 5.0, r.size.y))])
		return true
	return n is Skeleton3D or n is Light3D or n is Camera3D or n is SubViewport or n.is_in_group("cloth") or n.get("kind") is String and n.has_method("scare")


func _auswerten() -> void:
	_funde.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0])
	var hoechstens: int = grenzen()[1]
	var soll := {}
	for f in _funde:
		if soll.size() >= hoechstens:
			break
		if is_instance_valid(f[1]) and not _drinnen(f[1]):
			soll[(f[1] as Object).get_instance_id()] = f[1]
	_funde.clear()
	for k in an.keys():
		var n = an[k][0]
		if not is_instance_valid(n):
			an.erase(k)
			continue
		if (n as Node3D).is_inside_tree() and not (n as Node3D).global_transform.is_equal_approx(an[k][1]):
			_nie[k] = true
		if _nie.has(k) or not soll.has(k):
			_ab.append(k)
	for k in soll:
		if not an.has(k) and not _nie.has(k):
			_dazu.append(soll[k])
	_hauben_stellen()
	_raeume_da = _raeume.duplicate()
	for m in _mats.values():
		_raeume_setzen(m)
	_dazu.reverse()                            # hinten beginnt die Arbeit: das Nächste zuerst


func _pruefen(g: GeometryInstance3D) -> float:
	"""Abstand zur Ansicht oder INF, wenn hier kein Schnee liegen soll"""
	if (g.layers & 1) == 0 or g.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY or _nie.has(g.get_instance_id()):
		return INF
	if g.material_overlay != null and not _unser(g):
		return INF
	var netz: Mesh = null
	if g is MeshInstance3D:
		if (g as MeshInstance3D).skin != null:
			return INF
		netz = (g as MeshInstance3D).mesh
	elif g is MultiMeshInstance3D and (g as MultiMeshInstance3D).multimesh != null:
		if g.is_in_group("meadow"):
			return INF
		netz = (g as MultiMeshInstance3D).multimesh.mesh
	if netz == null or netz is QuadMesh or netz is PlaneMesh or netz is TextMesh:
		return INF
	var box: AABB = g.global_transform * g.get_aabb()
	var nah := _mitte.clamp(box.position, box.end)
	var d := _mitte.distance_to(nah)
	var gr: Array = grenzen()
	if d > float(gr[0]) or maxf(box.size.x, box.size.z) > 260.0:
		return INF
	if maxf(box.size.x, maxf(box.size.y, box.size.z)) < 0.04 * d:          # zu klein auf diese Entfernung (Äpfel, Schrauben)
		return INF
	if box.size.y < 0.05 and maxf(box.size.x, box.size.z) > 0.5 and absf(box.end.y - float(main.ground_y(nah.x, nah.z))) < 0.15:
		return INF                             # Platten und Striche am Boden deckt die Schneefläche zu
	if box.size.y > 2.2 and maxf(box.size.x, box.size.z) < 0.7:            # Masten und gerade Stämme: oben nichts zu sehen
		return INF
	if g.visibility_range_end > 0.0 and d > g.visibility_range_end:
		return INF
	if not _stoff_geht(g, netz):
		return INF
	return d


func _stoff_geht(g: GeometryInstance3D, netz: Mesh) -> bool:
	if g.material_override != null:
		return _mat_geht(g.material_override)
	for i in range(netz.get_surface_count()):
		var m: Material = netz.surface_get_material(i)
		if g is MeshInstance3D and (g as MeshInstance3D).get_surface_override_material(i) != null:
			m = (g as MeshInstance3D).get_surface_override_material(i)
		if not _mat_geht(m):
			return false                       # die Schicht gilt für das ganze Netz: mit Glas oder Licht darin lieber keine
	return netz.get_surface_count() > 0


func _mat_geht(m: Material) -> bool:
	var s := m as BaseMaterial3D
	if s == null or s.transparency != BaseMaterial3D.TRANSPARENCY_DISABLED or s.emission_enabled \
			or s.shading_mode == BaseMaterial3D.SHADING_MODE_UNSHADED or s.billboard_mode != BaseMaterial3D.BILLBOARD_DISABLED:
		return false
	if s == main.window_mat:
		return false
	return not s.albedo_color.is_equal_approx(GLAS)


func _drinnen(g: GeometryInstance3D) -> bool:
	"""steht es in einem Haus? (begehbare Häuser, Berghütten, sonst: ganz in einem hohen Hindernis und deutlich niedriger)"""
	var box: AABB = g.global_transform * g.get_aabb()
	var p := box.get_center()
	for r in _raeume:
		if (r[1] as AABB).encloses((r[0] as Transform3D) * box):          # (Haus und Möbel in einem Netz: das macht der Shader)
			return true
	if box.size.x > 12.0 or box.size.z > 12.0:
		return false
	var oben: float = box.end.y - float(main.ground_y(p.x, p.z))
	for o in _bloecke:
		if oben < float(o["ht"]) - 0.6:
			var l: Vector3 = (o["bi"] as Basis) * Vector3(p.x - (o["c"] as Vector2).x, 0.0, p.z - (o["c"] as Vector2).y)
			if absf(l.x) < (o["h"] as Vector2).x - 0.15 and absf(l.z) < (o["h"] as Vector2).y - 0.15:
				return true
	return false


# ---- Haube auf Hecken ---------------------------------------------------------------------------------------------------
func _hauben_stellen() -> void:
	var weit: float = grenzen()[0]
	var soll := {}
	for n in _hecken:
		if not is_instance_valid(n):
			continue
		var e: Array = (n as Node).get_meta("hedge")
		var p := Geometry2D.get_closest_point_to_segment(Vector2(_mitte.x, _mitte.z), e[0], e[1])
		if p.distance_to(Vector2(_mitte.x, _mitte.z)) < weit:
			soll[(n as Object).get_instance_id()] = n
	_hecken.clear()
	for k in hauben.keys():
		if not soll.has(k):
			_haube_weg(k)
	for k in soll:
		if not hauben.has(k):
			hauben[k] = [soll[k], _haube(soll[k])]


func _haube_weg(k: int) -> void:
	if is_instance_valid(hauben[k][1]):
		(hauben[k][1] as Node).free()
	hauben.erase(k)


func _haube(n: Node3D) -> MeshInstance3D:
	"""der Schnee oben auf einer Hecke: folgt den Blätter-Buckeln, hängt vorn und hinten unregelmässig über"""
	var e: Array = n.get_meta("hedge")
	var a: Vector2 = e[0]
	var b: Vector2 = e[1]
	var lang := a.distance_to(b)
	var h: float = e[2]
	var schritte := maxi(2, ceili(lang / (0.6 if Quality.lite() else 0.3)))
	var hoch := PackedFloat32Array()                # oberster Punkt und halbe Breite je Schritt
	var breit := PackedFloat32Array()
	for i in range(schritte + 1):
		var w := a.lerp(b, float(i) / schritte)
		hoch.append(float(main.ground_y(w.x, w.y)) + h - 0.02)
		breit.append(0.3)
	for c in n.get_children():
		var mm: MultiMesh = (c as MultiMeshInstance3D).multimesh if c is MultiMeshInstance3D and (c as MultiMeshInstance3D).layers == 1 else null
		if mm == null:
			continue
		for i in range(mm.instance_count):
			var t := mm.get_instance_transform(i)
			var r := t.basis.get_scale()
			var j := clampi(roundi((t.origin.x / lang + 0.5) * schritte), 0, schritte)
			if t.origin.y + 0.4 * r.y > hoch[j] - 0.35:                      # nur die Buckel ganz oben (Kugel 1.0 × 0.85)
				hoch[j] = clampf(t.origin.y + 0.4 * r.y, hoch[j], hoch[j] + 0.15)
				breit[j] = maxf(breit[j], minf(absf(t.origin.z) + 0.42 * r.x, 0.9))
	var q := 6 if Quality.lite() else 10
	var ecken := PackedVector3Array()
	var normalen := PackedVector3Array()
	var folge := PackedInt32Array()
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(a)
	var wellen := FastNoiseLite.new()
	wellen.seed = rng.randi() % 1000
	wellen.frequency = 0.45
	for i in range(schritte + 1):
		var i0 := maxi(i - 1, 0)
		var i1 := mini(i + 1, schritte)
		var y := (hoch[i0] + hoch[i] * 2.0 + hoch[i1]) / 4.0 + 0.1
		var bb := (breit[i0] + breit[i] * 2.0 + breit[i1]) / 4.0 + 0.1
		var x := (float(i) / schritte - 0.5) * lang
		var ende := 1.0 if i > 0 and i < schritte else 0.75
		for s in range(q + 1):
			var w := (float(s) / q - 0.5) * PI
			var fall := 0.3 + 0.3 * (0.5 + 0.5 * wellen.get_noise_2d(x * 4.0, signf(w) * 9.0))      # so weit hängt sie über
			ecken.append(Vector3(x, y - fall * (1.0 - pow(maxf(cos(w), 0.0), 0.6)) + 0.03 * wellen.get_noise_2d(x * 5.0, w * 3.0), signf(w) * pow(absf(sin(w)), 0.8) * bb * ende))
			normalen.append(Vector3(0.0, cos(w) * bb + 0.02, sin(w) * fall).normalized())
	for i in range(schritte):
		for s in range(q):
			var o := i * (q + 1) + s
			folge.append_array([o, o + q + 1, o + 1, o + 1, o + q + 1, o + q + 2])
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = ecken
	arr[Mesh.ARRAY_NORMAL] = normalen
	arr[Mesh.ARRAY_INDEX] = folge
	var netz := ArrayMesh.new()
	netz.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	var mi := MeshInstance3D.new()
	mi.name = "schnee_haube"
	mi.mesh = netz
	mi.layers = int(main.HELPER_LAYER) | int(main.FOTO_LAYER)
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	mi.material_override = _mat_haube()
	add_child(mi)
	mi.global_transform = n.global_transform
	return mi


func _mat_haube() -> ShaderMaterial:
	if not _mats.has(-1):
		var m := ShaderMaterial.new()
		m.shader = load("res://shaders/schnee_ding.gdshader")
		m.set_shader_parameter("noise_tex", main.noise_tex)
		m.set_shader_parameter("haube", 1.0)
		_mats[-1] = m
	return _mats[-1]


# ---- anlegen und abräumen -------------------------------------------------------------------------------------------------
func _raeume_setzen(m: ShaderMaterial) -> void:
	"""Netze der Bibliothek enthalten Haus und Möbel in einem Stück: der Shader lässt die nächsten sechs Innenräume frei"""
	var l := _raeume_da.duplicate()
	l.sort_custom(func(a: Array, b: Array) -> bool:
			return ((a[0] as Transform3D) * _mitte).length() < ((b[0] as Transform3D) * _mitte).length())
	l = l.slice(0, 6)
	m.set_shader_parameter("raeume", l.size())
	if l.is_empty():
		return
	m.set_shader_parameter("raum_inv", l.map(func(r: Array) -> Projection: return Projection(r[0] as Transform3D)))
	m.set_shader_parameter("raum_min", PackedVector3Array(l.map(func(r: Array) -> Vector3: return (r[1] as AABB).position)))
	m.set_shader_parameter("raum_max", PackedVector3Array(l.map(func(r: Array) -> Vector3: return (r[1] as AABB).end)))


func _unser(g: GeometryInstance3D) -> bool:
	return g.material_overlay != null and g.material_overlay in _mats.values()


func _mat_fuer(g: GeometryInstance3D) -> ShaderMaterial:
	"""aufrechte Quader kennen ihre Oberkante: dort hängt der Schnee ein Stück über (ein Material je Höhe, auf 1 cm)"""
	var cm := 0
	if g is MeshInstance3D and (g as MeshInstance3D).mesh is BoxMesh and g.global_basis.y.normalized().y > 0.97:
		cm = roundi(((g as MeshInstance3D).mesh as BoxMesh).size.y * 50.0 * g.global_basis.y.length())
	if not _mats.has(cm):
		var m := ShaderMaterial.new()
		m.shader = load("res://shaders/schnee_ding.gdshader")
		m.set_shader_parameter("noise_tex", main.noise_tex)
		m.set_shader_parameter("kiste", cm / 100.0 if cm > 0 else -1.0)
		_raeume_setzen(m)
		_mats[cm] = m
	return _mats[cm]


func _anlegen(n) -> void:
	if not is_instance_valid(n) or not (n as Node3D).is_inside_tree() or (n as GeometryInstance3D).material_overlay != null:
		return
	(n as GeometryInstance3D).material_overlay = _mat_fuer(n)
	an[(n as Object).get_instance_id()] = [n, (n as Node3D).global_transform]


func _abnehmen(k: int) -> void:
	if an.has(k):
		var n = an[k][0]
		if is_instance_valid(n) and _unser(n):
			(n as GeometryInstance3D).material_overlay = null
		an.erase(k)
