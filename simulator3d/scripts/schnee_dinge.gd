extends Node
## Schnee auf festen Dingen (Nr. haeuser-3, Punkt 2): legt rund um die Ansicht eine zweite Schicht (material_overlay,
## shaders/schnee_ding.gdshader) auf parkierte Autos, Zäune, Wohnwagen, Tische, Baumstämme. Gesteuert von scripts/schnee.gd:
##   stellen(deckung, mitte)  darf jedes Bild kommen; gesucht und angelegt wird in kleinen Stücken (_process)
##   weg()                    räumt sofort alles ab
##
## Gesucht wird nur in main.scene_parent: Besucher, Tiere, fahrende Autos, die eigene Figur und MoveEye liegen nicht dort. Was sich doch
## bewegt (Karussell, Tür), verliert die Schicht beim nächsten Durchgang und bekommt sie nie wieder. Keine Schicht auf Glas,
## Leuchten, Stoff, flachen Bodenflächen, in Häusern und wo schon ein material_overlay ist.
## Pflanzen und Zeltstoff schneien in ihren eigenen Shadern ein (schnee_teile.gdshaderinc), Dächer in haeuser.gdshader.
## Test: werkzeuge/schnee_dinge_test.gd, Bilder: werkzeuge/schnee_dinge_bilder.gd

const Quality = preload("res://scripts/quality.gd")
const GLAS := Color(0.15, 0.2, 0.25)       # scenes.gd static_car, caravan: Scheiben ohne durchsichtiges Material
const NEU_AB := 8.0                        # m Weg der Ansicht: neu suchen
const NEU_S := 8.0                         # s: sonst so oft (neue Dinge, Bewegtes)
const JE_BILD_US := 700                    # so lange wird je Bild gesucht
const JE_BILD := 6                         # so viele Schichten je Bild anlegen oder abräumen

var main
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
	for l in [_stapel, _funde, _dazu, _ab, _raeume, _bloecke]:
		(l as Array).clear()
	for k in an.keys():
		_abnehmen(k)
	an.clear()
	_nie.clear()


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
		if not _zu(n):
			_stapel.append_array((n as Node).get_children())
		if Time.get_ticks_usec() - t0 > JE_BILD_US:
			return
	_suche = false
	_auswerten()


func _zu(n: Node) -> bool:
	"""Äste des Baums, in denen nichts zu suchen ist: Figuren und das Innere der Häuser"""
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
		if (r[1] as AABB).has_point((r[0] as Transform3D) * p):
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


# ---- anlegen und abräumen -------------------------------------------------------------------------------------------------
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
