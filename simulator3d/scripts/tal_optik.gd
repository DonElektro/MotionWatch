extends "res://scripts/schlucht_optik.gd"
## Landschaft (Besitzer 24.12.2026, 03:04): Kapitel 1 (Hütte Alp Tschuggen) und 3 (Gumpisee) im Stil von Kapitel 6 und 7 – NUR DAS BILD.
## Beide spielen im Bergtal selbst, das «Frei erkunden» und den Kameras von MoveEye gehört. Darum: alles hängt am Kapitel und geht mit
## ihm (abbauen()), Höhen, Wege, Decks, Hindernisse und Aktionen bleiben, und das Licht der Kapitel gilt nur für den Blick des Spielers
## (eigene Kopie der Umgebung an m.view_cam; main.env und die Sonne fasst dieser Teil nicht an).
## Eigene Werte je Kapitel: k1_optik.gd, k3_optik.gd (erben von hier). Aus bei Lite, «einfach», Web und mit MW_STIL=alt (wie schlucht_optik).
## Aufbau:   _boden()   die nahen Bodennetze in den satteren Farben (Kopien, gleiche Form), gegen aussen weich in die alten Farben
##           _wiese_()  dichte Büschel und Blumen (stil_wiese.gd) statt der von boden_nah.gd; dessen Steine bleiben
##           _eigenes() je Kapitel     _process()  Licht nur bei klarem Wetter, am Tag und draussen

const StilWiese = preload("res://scripts/stil_wiese.gd")

var wiese: Node3D = null
var _nah: Node3D = null                  # boden_nah.gd: its tufts make room for ours
var _nah_werte: Array = []
var _frei: Array = []                    # [a, b, half width]: no grass there (exact)
var _umg: Environment = null             # the surroundings of the player's view only
var _umg_props: Array = []


# ---- values of the chapter (overwritten) -------------------------------------------------------------------------------------
func mitten() -> Array:
	"""[[valley point, full colour up to m, old colour from m on], …]"""
	return []


func frei_liste() -> Array:
	return []


func weit_mittel() -> float:
	"""how far the grass reaches at «mittel» (m)"""
	return 36.0


func dichte_dazu(_x: float, _z: float, d: Vector2) -> Vector2:
	return d


# ---- on / off ----------------------------------------------------------------------------------------------------------------
static func einbauen_tal(k) -> Node3D:
	if not int(k.kapitel) in [1, 3] or k.par == null or k.par.lite or not moeglich(k.main):
		return null
	var o: Node3D = load("res://scripts/k%d_optik.gd" % int(k.kapitel)).new()
	o.start(k)
	return o


func aufbauen() -> void:
	if an_ist:
		return
	var t0 := Time.get_ticks_msec()
	an_ist = true
	_rauschen_bauen()
	_nah = bt.tal.get_node_or_null("boden_nah")
	var w := w_()
	fels_mt = _fels((w["ton"] as Vector3) * float(w["teil"]), float(w["moos"]))
	kante_mt = _fels(Vector3(0.95, 0.88, 0.74), 0.0, 0.85)
	_boden()
	if _nah != null:
		_wiese_()
	_eigenes()
	info_d["ms"] = Time.get_ticks_msec() - t0
	print("TAL-OPTIK k", kit.kapitel, " ", info_d)


func abbauen() -> void:
	if not an_ist:
		return
	if wiese != null and is_instance_valid(wiese):
		wiese.abbauen()
		Streu.flower_mat(m).set_shader_parameter("fade_far", float(_nah.get("_r")) if _nah != null and is_instance_valid(_nah) else 40.0)
	wiese = null
	if _nah != null and is_instance_valid(_nah) and not _nah_werte.is_empty():
		_nah_bueschel(_nah_werte[0], _nah_werte[1])
	_nah_werte.clear()
	_frei.clear()
	super.abbauen()


func _licht_aus() -> void:
	"""the view of the player sees the common surroundings again"""
	if m != null and m.view_cam != null and _umg != null and m.view_cam.environment == _umg:
		m.view_cam.environment = null
	_umg = null
	_licht_k = 0.0
	_hell = -1.0


# ---- light -------------------------------------------------------------------------------------------------------------------
func _innen() -> bool:
	"""camera or figure under a roof (the hut of Kapitel 1): stove, lantern and headlamp need the dark"""
	if kit.figur == null or not kit.figur.ok():
		return false
	var p: Vector3 = kit.figur.pos()
	return kit.decke_bei(p, p.y) < INF or (m.view_cam != null and kit.decke_bei(m.view_cam.global_position, p.y) < INF)


func _process(dt: float) -> void:
	if not an_ist or m == null or not kit.running:
		return
	var w := w_()
	_licht_k = StilLicht.nachfuehren(_licht_k, dt, m, _innen())
	var an := false
	if _licht_k > 0.0 and m.env != null and m.view_cam != null:
		if _umg == null:
			_umg = m.env.duplicate()                            # (the sky itself stays the common one)
			for e in _umg.get_property_list():
				if int(e["usage"]) & PROPERTY_USAGE_STORAGE and not str(e["name"]) in ["resource_name", "resource_path", "script", "resource_local_to_scene"]:
					_umg_props.append(str(e["name"]))
		for p in _umg_props:
			var v = m.env.get(p)
			if _umg.get(p) != v:
				_umg.set(p, v)
		an = StilLicht.setzen(m, _licht_k, w["licht"], _umg)
	if m.view_cam != null:
		if an and m.view_cam.environment == null:
			m.view_cam.environment = _umg
		elif not an and _umg != null and m.view_cam.environment == _umg:
			m.view_cam.environment = null
	_hell_tick(dt, w)
	_nass_tick()


const NASS := 0.3


func _nass_tick() -> void:
	"""in the rain the whole meadow mirrored the white sky (it looked like snow): here the ground gets damp and dark, not glossy. Only
	the picture - colors.wetness stays, the weather sets its own value again as soon as this look is gone"""
	if m.colors == null or float(m.colors.wetness) <= NASS or m.ground_mats.is_empty():
		return
	for mt in m.ground_mats:
		if mt != null and mt.get_shader_parameter("wet") != NASS:
			mt.set_shader_parameter("wet", NASS)


# ---- ground ------------------------------------------------------------------------------------------------------------------
func _k(x: float, z: float) -> float:
	"""1 = the new colours, 0 = those of the Bergtal"""
	var k := 0.0
	for e in mitten():
		k = maxf(k, 1.0 - smoothstep(float(e[1]), float(e[2]), Vector2(x, z).distance_to(e[0])))
	return k


func _farbe(c: Color, x: float, z: float) -> Color:
	var k := _k(x, z)
	if k <= 0.0:
		return c
	return c.lerp(StilWiese.satt(c, x, z), k)


func _boden() -> void:
	var n := 0
	for cell in bt._chunk_mi:
		var mitte := Vector2(Bt.LO + (cell.x + 0.5) * Bt.CH, Bt.LO + (cell.y + 0.5) * Bt.CH)
		var nah := false
		for e in mitten():
			nah = nah or (mitte - (e[0] as Vector2)).abs().x < float(e[2]) + Bt.CH * 0.5 and (mitte - (e[0] as Vector2)).abs().y < float(e[2]) + Bt.CH * 0.5
		if not nah:
			continue
		var mi: MeshInstance3D = bt._chunk_mi[cell][0]             # (the fine one, seen up to 720 m; the coarse one keeps its colours)
		var arr := mi.mesh.surface_get_arrays(0)
		var v: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
		var c: PackedColorArray = arr[Mesh.ARRAY_COLOR]
		for i in range(v.size()):
			var neu := _farbe(c[i], v[i].x, v[i].z)
			if neu != c[i]:
				c[i] = StilWiese._kraeftig(neu).lerp(neu, 1.0 - _k(v[i].x, v[i].z))
		arr[Mesh.ARRAY_COLOR] = c
		var am := ArrayMesh.new()
		am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
		_setzen(mi, "mesh", am)
		n += 1
	info_d["bodenteile"] = n


# ---- meadow ------------------------------------------------------------------------------------------------------------------
func _nah_bueschel(dichte: float, blumen: bool) -> void:
	"""boden_nah.gd plants anew with this density (0 = only its stones)"""
	_nah._dichte = dichte
	_nah._flowers = blumen
	for k in _nah.cells:
		for n in _nah.cells[k]:
			if is_instance_valid(n):
				n.queue_free()
	_nah.cells.clear()
	_nah.todo.clear()
	_nah._last = Vector2(1e9, 1e9)


func _wiese_() -> void:
	_nah_werte = [_nah._dichte, _nah._flowers]
	_nah_bueschel(0.0, false)
	_frei = frei_liste()
	for L in [Bt.TRAILS.map(func(t): return [t[1], 0.95]), Bt.STREAMS.map(func(t): return [t[0], float(t[1]) * 0.5 + 0.4]), [[Array(Bt.road_pts), 3.0]]]:
		for e in L:
			for i in range(e[0].size() - 1):
				if _k(e[0][i].x, e[0][i].y) > 0.0 or _k(e[0][i + 1].x, e[0][i + 1].y) > 0.0:
					_frei.append([e[0][i], e[0][i + 1], e[1]])
	for o in m.obstacles:                                       # everything one bumps into: trough, benches, tent, boulders
		var p: Vector3 = bt.V(Vector3(o["c"].x, 0.0, o["c"].y))
		var q := Vector2(p.x, p.z)
		var r := float(o["r"]) if o.has("r") else (o["h"] as Vector2).length() * 0.8
		if _k(q.x, q.y) > 0.5 and r < 6.0 and float(o.get("ht", 3.0)) > 0.2:
			_frei.append([q, q + Vector2(0.01, 0.0), r + 0.1])
	for id in par.dinge:                                        # finds, steps, blocks of the course
		var e: Dictionary = par.dinge[id]
		if str(e["d"]["art"]) in ["wasser", "deck", "decke", "licht"]:
			continue
		var c: Vector2 = e["c"]
		_frei.append([c, c + Vector2(0.01, 0.0), 1.2 if str(e["d"]["art"]) == "fund" else maxf(float(e["d"].get("ls", 0.6)), float(e["d"].get("lq", 0.6))) + 0.2])
	var ls: Vector2 = par.daten.LAGER
	_frei.append([ls, ls + Vector2(0.01, 0.0), 1.9])
	wiese = StilWiese.new()
	add_child(wiese)
	wiese.aufsetzen(bt, {"hoehe": Callable(_nah, "_h"), "farbe": Callable(self, "_gras_farbe"), "dichte": Callable(self, "gras_bei"),
			"strecken": _frei, "wald": func(x: float, z: float): return bt.forest_k(x, z, Bt.H(x, z))}, false)
	wiese._alt_nah = null                                       # (it stays: its stones)
	wiese.immer = [[bt.spot_xz, 24.0]]                          # MoveEye's cameras: grass there wherever the player is
	var hoch: bool = str(m.quality) != "medium"
	wiese.weit = 52.0 if hoch else weit_mittel()
	wiese.je_m2 = 5.4 if hoch else 4.0
	var fa := ShaderMaterial.new()                              # matt: the flower material mirrors the sky, the ferns were blue-green
	fa.shader = load("res://shaders/farn.gdshader")
	fa.set_shader_parameter("noise_tex", m.noise_tex)
	fa.set_shader_parameter("wind", float(m.wind))
	_merken(fa, true)
	wiese.farn_mat = fa
	for mt in [wiese._mat, Streu.flower_mat(m), fa]:
		mt.set_shader_parameter("fade_far", wiese.weit)


func _gras_farbe(x: float, z: float) -> Color:
	var c := _farbe(_nah._col(x, z), x, z)
	var kahl_ := 1.0 - smoothstep(0.12, 0.2, c.g - c.b) * smoothstep(-0.03, 0.03, c.g - c.r)      # grass on gravel and earth is green too
	if kahl_ <= 0.0:
		return c
	var n := StilWiese.rauschen().get_noise_2d(x * 1.7, z * 1.7)
	return c.lerp(StilWiese.C_SAFTIG.lerp(StilWiese.C_GOLD, clampf(0.3 + n, 0.0, 0.7)), kahl_ * 0.9 * _k(x, z))


func gras_bei(x: float, z: float) -> Vector2:
	"""grass, flowers 0 … 1: the rules of boden_nah.gd, but up to the walls of the hut"""
	var zn: String = Bt.zone(x, z)
	if zn in ["lake", "glacier", "moor", "scree"]:
		return Vector2.ZERO
	var p := Vector2(x, z)
	for b in bt._busy_pts:
		if (b[0] as Vector2) != Bt.HUT and (b[0] as Vector2) != bt.place_c and (b[0] as Vector2) != bt.spot_xz and p.distance_to(b[0]) < float(b[1]):
			return Vector2.ZERO
	var c: Color = _nah._col(x, z)
	if c.g - c.b < 0.13 or c.a < 0.5:
		return dichte_dazu(x, z, Vector2.ZERO)
	var h: float = Bt.H(x, z)
	var fk: float = bt.forest_k(x, z, h)
	var g := (1.0 - 0.6 * smoothstep(0.25, 0.7, fk)) * (1.0 - 0.6 * smoothstep(520.0, 700.0, h)) * (0.45 if zn == "boulders" else 1.0)
	return dichte_dazu(x, z, Vector2(g, (1.0 if zn == "flowers" else 0.55) * (1.0 - smoothstep(0.1, 0.4, fk))))
