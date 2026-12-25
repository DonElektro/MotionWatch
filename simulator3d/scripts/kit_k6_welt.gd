extends Node
## Kapitel 6 «Das versteckte Tal» (H6W, 29.11.2026): die WELT des Tals westlich vom Bergtal-Rand – gebaut in die laufende
## Szene «Bergtal» (bergtal.gd), solange Kapitel 6 läuft (oder später «Frei erkunden» über die Kammer). Menschenleer, friedlich.
##   * Gelände: kit_k6_gelaende.gd (eigenes Höhenraster, nahtlos zum Bergtal und zum Vorland). bergtal.H() schaut, solange
##     diese Welt steht, im Rechteck des Tals dort nach (bergtal.aussen_fn); im Streifen x −1024 … −896 werden die
##     Bergtal-Felder ohne diesen Streifen neu gebaut (Bild und Wärmebild), beim Aufräumen kommen die alten zurück.
##   * Schlucht: kit_k6_schlucht.gd (wie die von Kapitel 2), mit Rampen; ihr Boden über bergtal.boden_fn (gy: Figur, Kamera,
##     Tiere). Im eigenen Gelände ist dort ein Loch (Bild und Wärmebild).
##   * Bach, Wasserfälle (der zweite mit Hohlraum dahinter), Seeli, Tümpel; Urwald (Riesenarven, Lärchen, liegende Stämme,
##     Wurzelteller, Moos), Felsband, blühende Alpwiese, Blockschutt und Kalkwand am Talende (kit_k6_bib.gd).
##   * Licht über den Tag: klarer Morgen (Besitzer 02.12.2026: kein Nebel im Tal, NEBEL_IM_TAL), warmes Abendlicht.
##   * Tiere je Abschnitt (häufige ohne Scheu, seltene), nur in der Nähe (Lite: höchstens 6), der weisse Steinbock als Figur
##     mit Ankern (steinbock_zeigen / steinbock_gehen).
## Das Tal erscheint nie auf der Karte: keine Orte in bergtal.all_places(), nicht in der Landeskarte (map_texture), kein
## Schnellreisen; kit_k6_gelaende.im_tal(x, z) sagt, ob ein Punkt im Tal liegt.
## Benutzung (Kapitel 6, kit_k6.gd): var w = preload("res://scripts/kit_k6_welt.gd").new(); w.bauen(bt) … w.aufraeumen().
## Lite / Pi: Sichtweite 220 m (Bäume), weniger Bäume und Blumen, kein Moos, keine Wasserfall-Bewegung, Tiere höchstens 6.

const G = preload("res://scripts/kit_k6_gelaende.gd")
const Bt = preload("res://scripts/bergtal.gd")
const Bib = preload("res://scripts/kit_k6_bib.gd")
const Schlucht = preload("res://scripts/kit_k6_schlucht.gd")
const Quality = preload("res://scripts/quality.gd")
# Stil «Landschaft» (23.12.2026, Probestück): Licht, Boden + Wiese, Wasser, Fels wie Kapitel 7 - nur das Bild, Wege und Orte bleiben
const StilLicht = preload("res://scripts/stil_licht.gd")
const StilWiese = preload("res://scripts/stil_wiese.gd")
const StilWasser = preload("res://scripts/stil_wasser.gd")
const StilFels = preload("res://scripts/stil_fels.gd")
const StilKrone = preload("res://scripts/stil_krone.gd")

var bt
var m
var lite := false
var holder: Node3D
var bib
var schlucht
var info_d := {}
var _bt_mesh_alt := {}               # Bergtal chunk mesh instance -> its mesh before (the strip of the valley taken out)
var _mm_alt: Array = []              # hidden instances of the Bergtal in the strip: [multimesh, index, transform]
var _boden_vorher := Callable()
var _fertig := false
var _season_alt = null               # main.season (the date of the sun) before
var stil := true                     # MW_STIL=alt: the picture as before (to compare)
var _wiese = null
var _stil_fels: Material = null
var _stil_n := 0
var fels_mis: Array = []             # their steep parts in the rock of the new style (visible, near and far)
var boden_mis: Array = []            # the ground meshes of the valley (visible, near and far)

# light and fog
# 02.12.2026 (Besitzer): no fog in the valley - a clear, fine day, the valley in sight (story and «Frei erkunden»). The old
# morning fog (8:20 … 9:40, the white dome) stays in the code, off: NEBEL_IM_TAL = true brings it back.
const NEBEL_IM_TAL := false
var nebel_auto := true               # true = the fog follows the hour (with NEBEL_IM_TAL: morning fog lifts 8:20 … 9:40)
var nebel := 0.0                     # 0 … 1 now
var _nebel_ziel := 0.0
var _nebel_tempo := 0.2              # per second (nebel_setzen)
var licht_an := true                 # false = this world does not touch the light (H6S: own film light)

# animals
var tiere: Array = []                # {node, home, r, kind, abschnitt}
var _tier_t := 0.0
var _voegel: Array = []              # small birds / circling birds (own nodes): {node, art, ...}
var steinbock = null
const MAX_TIERE_LITE := 6
const MAX_TIERE := 16


func _h(x: float, z: float) -> float:
	return G.hoehe(x, z)


# =======================================================================================================================
# build / clean up
# =======================================================================================================================
func bauen(bt_, lite_erzwingen := false) -> void:
	"""lite_erzwingen: tests - build as on the Pi (Lite) whatever the quality is"""
	var t0 := Time.get_ticks_msec()
	bt = bt_
	m = bt.m
	lite = lite_erzwingen or bool(bt.lite) or Quality.lite()
	stil = OS.get_environment("MW_STIL") != "alt"
	G.generate()
	if m.get("season") != null:                              # a summer day (sun from 5:40 to 21:20): the chapter is one day in summer
		_season_alt = str(m.season)
		m.season = "7"
	var t1 := Time.get_ticks_msec()
	Bt.aussen_fn = Callable(self, "_h")
	Bt.aussen_rect = Rect2(G.X0, G.Z0, G.X1 - G.X0, G.Z1 - G.Z0)
	name = "k6_welt"
	process_priority = 100                                   # after kit_abenteuer._licht (it sets the light every frame)
	bt.tal.add_child(self)
	holder = Node3D.new()
	holder.name = "k6_tal"
	bt.tal.add_child(holder)
	schlucht = Schlucht.new(bt, G.SCHLUCHT)
	_gelaende()
	_bergtal_streifen()
	var t2 := Time.get_ticks_msec()
	bib = Bib.new(m, bt.s, holder, bt.tal.transform)
	_pflanzen()
	_felsen_und_orte()
	bib.finish()
	if stil:
		if not lite:
			StilFels.bloecke_waermer(holder, m)
		_wiese_bauen()
	var t3 := Time.get_ticks_msec()
	schlucht.bauen(holder, m, lite)                          # (after the plants: its _steine_weg hides those in the gorge)
	if stil and not lite and str(m.quality) != "simple":
		StilFels.schlucht(schlucht, m)
	_boden_vorher = bt.boden_fn
	bt.boden_fn = Callable(self, "_boden_fn")
	_wasser()
	_steinbock_bauen()
	_fertig = true
	info_d = {"ms": Time.get_ticks_msec() - t0, "gelaende_ms": t1 - t0, "boden_ms": t2 - t1, "pflanzen_ms": t3 - t2,
			"schlucht_ms": schlucht.bau_ms, "lite": lite, "bib": bib.stats.duplicate(), "gen_ms": G.info()["gen_ms"]}
	print("K6-Welt: %d ms (Gelände %d, Pflanzen %d, Schlucht %d), %s" % [info_d["ms"], t1 - t0, t3 - t2, schlucht.bau_ms, str(bib.stats)])


func aufraeumen() -> void:
	if not _fertig:
		return
	_fertig = false
	if Bt.aussen_fn == Callable(self, "_h"):
		Bt.aussen_fn = Callable()
		Bt.aussen_rect = Rect2()
	if bt != null and is_instance_valid(bt.tal):
		if bt.boden_fn == Callable(self, "_boden_fn"):
			bt.boden_fn = _boden_vorher
		for mi in _bt_mesh_alt:
			if is_instance_valid(mi):
				(mi as MeshInstance3D).mesh = _bt_mesh_alt[mi]
		for e in _mm_alt:
			if is_instance_valid(e[0]):
				(e[0] as MultiMesh).set_instance_transform(int(e[1]), e[2])
	if _wiese != null and is_instance_valid(_wiese):
		_wiese.abbauen()
	_wiese = null
	if _stil_fels != null:
		m.ground_mats.erase(_stil_fels)
	if kalkwand != null and is_instance_valid(kalkwand):
		m.ground_mats.erase(kalkwand.material_override)
	_bt_mesh_alt.clear()
	_mm_alt.clear()
	if schlucht != null:
		schlucht.aufraeumen()
	for t in tiere:
		if is_instance_valid(t["node"]):
			t["node"].queue_free()
	tiere.clear()
	for b in _voegel:
		if is_instance_valid(b["n"]):
			b["n"].queue_free()
	_voegel.clear()
	if steinbock != null and is_instance_valid(steinbock):
		steinbock.queue_free()
	steinbock = null
	if holder != null and is_instance_valid(holder):
		holder.queue_free()
	if m != null and m.env != null:
		m.env.fog_density = 0.0035
		m.env.fog_sky_affect = 0.35                          # (main's values)
		m.env.fog_aerial_perspective = 0.35
	if m != null and _season_alt != null:
		m.season = _season_alt
		_season_alt = null
	if is_inside_tree():
		queue_free()


func _exit_tree() -> void:
	if Bt.aussen_fn == Callable(self, "_h"):                 # the scene went away without aufraeumen: the edge as always
		Bt.aussen_fn = Callable()
		Bt.aussen_rect = Rect2()


func _boden_fn(x: float, z: float):
	"""bergtal.gy: in the gorge its floor, else what was there before (or null: bergtal.H, i.e. this valley)"""
	var hb = schlucht.boden(x, z) if schlucht != null else null
	if hb != null:
		return hb
	hb = G.gang_boden(x, z)
	if hb != null:
		return hb
	var kk := G.kammer_k(x, z)
	if kk > 0.0:                                             # the flat floor of the chamber (Kapitel 5, kit_kammer.gd)
		return lerpf(Bt.H(x, z), float(G.KAMMER_PLATZ[3]), kk)
	if _boden_vorher.is_valid():
		return _boden_vorher.call(x, z)
	return null


# =======================================================================================================================
# the interface for the game (H6S)
# =======================================================================================================================
func boden(x: float, z: float) -> float:
	"""valley y of the ground at valley x, z - in the gorge its floor"""
	var hb = schlucht.boden(x, z) if schlucht != null else null
	if hb == null:
		hb = G.gang_boden(x, z)
	if hb == null and G.kammer_k(x, z) > 0.0:
		hb = lerpf(Bt.H(x, z), float(G.KAMMER_PLATZ[3]), G.kammer_k(x, z))
	return float(hb) if hb != null else Bt.H(x, z)


func punkt(id: String, dy := 0.0):
	"""the WORLD point of an anchor (kit_k6_gelaende.ANKER / STEINBOCK / steinmannli_N), null if unknown"""
	var q := G.anker_xz(id)
	if q == Vector2.INF:
		return null
	return bt.W(Vector3(q.x, boden(q.x, q.y) + dy, q.y))


func welt_von(x: float, z: float, dy := 0.0) -> Vector3:
	return bt.W(Vector3(x, boden(x, z) + dy, z))


func spieler_tal():
	"""where the player is (valley coordinates, Vector3) - the figure of the kit, the walker, else the view"""
	var w = null
	var k = m.get("kit")
	if k != null and bool(k.get("running")) and k.figur != null and k.figur.ok():
		w = k.figur.pos()
	if w == null:
		w = m.walker_pos()
	if w == null and m.view_cam != null:
		w = m.view_cam.global_position
	return bt.V(w) if w != null else null


func abschnitt() -> String:
	var p = spieler_tal()
	return G.abschnitt_bei(p.x, p.z) if p != null else ""


func info() -> Dictionary:
	var d := info_d.duplicate()
	d["nebel"] = snappedf(nebel, 0.01)
	d["tiere"] = tiere.size()
	d["abschnitt"] = abschnitt()
	d["steinbock"] = steinbock != null and is_instance_valid(steinbock)
	return d


func nebel_setzen(k: float, sekunden := 4.0) -> void:
	"""the fog by hand (film «der Nebel reisst auf»): k 0 … 1 within the given seconds; nebel_auto = false"""
	nebel_auto = false
	_nebel_ziel = clampf(k, 0.0, 1.0) if NEBEL_IM_TAL else 0.0
	_nebel_tempo = 1.0 / maxf(sekunden, 0.05)
	if sekunden <= 0.0:
		nebel = _nebel_ziel


# =======================================================================================================================
# the ground
# =======================================================================================================================
func _schlucht_rect() -> Array:
	return schlucht._rect()


func _im_loch(p: Vector2) -> bool:
	var sq := G.schlucht_sq(p)
	return sq.x > float(G.SCHLUCHT["s"][0]) + 0.5 and sq.x < float(G.SCHLUCHT["s"][1]) - 0.5 and absf(sq.y) < float(G.SCHLUCHT["q"]) - 0.5


func _gelaende() -> void:
	"""the chunks of the valley (near 4 m, far 16 m), the material of the Bergtal ground; where the gorge is: a hole"""
	var near_end := 380.0 if lite else 720.0
	var n := 0
	for cj in range(G.NCZ):
		for ci in range(G.NCX):
			for lod in [1, 4]:
				var mesh: ArrayMesh = G.chunk_mesh(ci, cj, lod)
				var c0 := Vector2(G.X0 + ci * G.CHUNK, G.Z0 + cj * G.CHUNK)
				if _chunk_trifft_schlucht(c0):
					mesh = _mit_loch(mesh)
				var teile := {"boden": mesh, "fels": null}
				if stil:
					teile = StilWiese.boden_teile(mesh, Callable(self, "_boden_farbe"), _stil_strecken() if lod == 1 else [], StilWiese.TIEF,
							lod == 1 and not lite and str(m.quality) != "simple", func(x: float, z: float): return G._weg_sd(Vector2(x, z)).x < 240.0)
				if teile["fels"] != null:
					if _stil_fels == null:
						_stil_fels = StilFels.material(m, StilFels.TON, 0.85)
					var fi: MeshInstance3D = m.add_mesh(holder, teile["fels"], Vector3.ZERO, _stil_fels, "x")
					fels_mis.append(fi)
					var ft: MeshInstance3D = holder.get_child(holder.get_child_count() - 1)
					ft.material_override = m.tmats["ground"]
					for g in [fi, ft]:
						if lod == 1:
							g.visibility_range_end = near_end
							g.visibility_range_end_margin = 20.0
						else:
							g.visibility_range_begin = near_end - 20.0
					fi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if lod == 1 else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				if teile["boden"] == null:
					continue
				var mi: MeshInstance3D = m.add_mesh(holder, teile["boden"], Vector3(0, StilWiese.TIEF, 0) if stil else Vector3.ZERO, bt._gm, "x")
				var th: MeshInstance3D = holder.get_child(holder.get_child_count() - 1)
				th.material_override = m.tmats["ground"]
				boden_mis.append(mi)
				for g in [mi, th]:
					if lod == 1:
						g.visibility_range_end = near_end
						g.visibility_range_end_margin = 20.0
					else:
						g.visibility_range_begin = near_end - 20.0
				mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if lod == 1 and not lite else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				n += 1
	info_d["chunks"] = n


func _chunk_trifft_schlucht(c0: Vector2) -> bool:
	var r: Array = _schlucht_rect()
	var ctr: Vector2 = r[0]
	var rad := (r[1] as Vector2).length()
	var cc := c0 + Vector2(G.CHUNK, G.CHUNK) * 0.5
	return absf(cc.x - ctr.x) < G.CHUNK * 0.5 + rad and absf(cc.y - ctr.y) < G.CHUNK * 0.5 + rad


func _mit_loch(mesh: ArrayMesh) -> ArrayMesh:
	"""the same mesh without the triangles inside the gorge set (its own mesh lies there)"""
	return _ohne(mesh, func(p: Vector2): return _im_loch(p))


func _ohne(mesh: ArrayMesh, weg: Callable, flach := false) -> ArrayMesh:
	"""a copy of the mesh without the triangles whose corners all lie where weg(Vector2) is true; flach: the floor of the
	chamber of Kapitel 5 flattened in it"""
	var arr := mesh.surface_get_arrays(0)
	var v: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
	if flach:
		for i in range(v.size()):
			var kk := G.kammer_k(v[i].x, v[i].z)
			if kk > 0.0:
				v[i].y = lerpf(v[i].y, float(G.KAMMER_PLATZ[3]), kk)
		arr[Mesh.ARRAY_VERTEX] = v
	var idx: PackedInt32Array = arr[Mesh.ARRAY_INDEX]
	var neu := PackedInt32Array()
	for t in range(0, idx.size(), 3):
		var a := v[idx[t]]
		var b := v[idx[t + 1]]
		var c := v[idx[t + 2]]
		if weg.call(Vector2(a.x, a.z)) and weg.call(Vector2(b.x, b.z)) and weg.call(Vector2(c.x, c.z)):
			continue
		neu.append_array([idx[t], idx[t + 1], idx[t + 2]])
	arr[Mesh.ARRAY_INDEX] = neu
	var am := ArrayMesh.new()
	am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	return am


func _bergtal_streifen() -> void:
	"""the Bergtal chunks of the column x −1024 … −768 get meshes without the strip of the valley (x < −896, z 64 … 1024) -
	visible and thermal; the rocks / trees / grass of the Bergtal in the strip hide where the ground changed"""
	var cells := {}
	for cj in range(8):
		var z0 := Bt.LO + cj * Bt.CH
		if z0 + Bt.CH > G.Z0 and z0 < G.Z1:
			cells[Vector2i(0, cj)] = true
	var n := 0
	for cell in cells:
		for mi in bt._chunk_mi.get(cell, []):
			if not is_instance_valid(mi):
				continue
			var step := 1 if (mi as MeshInstance3D).visibility_range_end > 0.0 else 4
			var neu := _ohne(Bt.chunk_mesh(cell.x, cell.y, step), func(p: Vector2): return (p.x <= G.X1 + 0.01 and p.y >= G.Z0 - 0.01 and p.y <= G.Z1 + 0.01) or _unter_gang(p), true)
			for g in _mit_zwilling(mi):
				_bt_mesh_alt[g] = (g as MeshInstance3D).mesh
				(g as MeshInstance3D).mesh = neu
				n += 1
	info_d["bergtal_felder"] = n
	# the apron (the coarse land round the Bergtal): without the cells of this map (they lie partly above the valley)
	for c in bt.tal.get_children():
		if c is MeshInstance3D and (c as MeshInstance3D).mesh == Bt._apron_mesh and Bt._apron_mesh != null:
			if not has_meta("apron_neu"):
				set_meta("apron_neu", _ohne(Bt._apron_mesh, func(p: Vector2): return p.x >= G.X0 - 0.01 and p.x <= G.X1 + 0.01 and p.y >= G.Z0 - 0.01 and p.y <= G.Z1 + 0.01))
			_bt_mesh_alt[c] = (c as MeshInstance3D).mesh
			(c as MeshInstance3D).mesh = get_meta("apron_neu")
	var inv: Transform3D = bt.tal.global_transform.affine_inverse()
	for mmi in bt.tal.find_children("*", "MultiMeshInstance3D", true, false):
		if holder.is_ancestor_of(mmi):
			continue
		var mm: MultiMesh = (mmi as MultiMeshInstance3D).multimesh
		if mm == null or mm.transform_format != MultiMesh.TRANSFORM_3D:
			continue
		var xf: Transform3D = inv * (mmi as Node3D).global_transform
		var cnt := mm.visible_instance_count if mm.visible_instance_count >= 0 else mm.instance_count
		for i in range(cnt):
			var it := mm.get_instance_transform(i)
			var p := xf * it.origin
			var weg := p.x < G.X1 and p.x >= Bt.LO and p.z >= G.Z0 and p.z <= G.Z1 and absf(G.hoehe(p.x, p.z) - Bt.H_tal(p.x, p.z)) > 0.4
			weg = weg or _unter_gang(Vector2(p.x, p.z)) or G.kammer_k(p.x, p.z) > 0.0
			if weg:
				_mm_alt.append([mm, i, it])
				mm.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ONE * 0.0001), it.origin))
	info_d["bergtal_versteckt"] = _mm_alt.size()


func _unter_gang(p: Vector2) -> bool:
	"""the ground under the passage (and its walls) is taken out: the passage has its own floor"""
	var tq := G.gang_tq(p)
	return tq.x >= -0.01 and tq.x <= 1.0 and absf(tq.y) <= 3.4


func _mit_zwilling(mi: MeshInstance3D) -> Array:
	"""the mesh instance and its thermal twin (added right after it by main.add_mesh)"""
	var out := [mi]
	var p := mi.get_parent()
	var k := mi.get_index() + 1
	if k < p.get_child_count():
		var th = p.get_child(k)
		if th is MeshInstance3D and (th as MeshInstance3D).mesh == mi.mesh and (th as MeshInstance3D).layers == 2:
			out.append(th)
	return out


# =======================================================================================================================
# water
# =======================================================================================================================
const FALL_SHADER := """
shader_type spatial;
render_mode cull_disabled, depth_draw_opaque;
uniform float tempo = 1.6;
float h21(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float vn(vec2 p) { vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(h21(i), h21(i + vec2(1, 0)), f.x), mix(h21(i + vec2(0, 1)), h21(i + vec2(1, 1)), f.x), f.y); }
void fragment() {
	float s = vn(vec2(UV.x * 18.0, UV.y * 3.0 + TIME * tempo * 3.0)) * 0.6 + vn(vec2(UV.x * 41.0, UV.y * 7.0 + TIME * tempo * 5.0)) * 0.4;
	ALBEDO = mix(vec3(0.62, 0.74, 0.78), vec3(0.95, 0.97, 0.98), s);
	ALPHA = clamp(0.45 + 0.5 * s, 0.0, 0.92) * smoothstep(0.0, 0.08, UV.x) * smoothstep(1.0, 0.92, UV.x);
	ROUGHNESS = 0.3;
}
"""


func _wasser_mat() -> StandardMaterial3D:
	return bt._water_mat(false)


func _wasser() -> void:
	var wm: Material = _wasser_mat()
	_stil_wasser = stil and StilWasser.an(m, lite or str(m.quality) == "simple")
	if _stil_wasser:
		wm = StilWasser.material(m)
	# 1) the stream outside the gorge (from the little lake to the north)
	var pts := G.bach_punkte()
	var teile: Array = [PackedVector2Array(), PackedVector2Array()]
	for q in pts:
		var sq := G.schlucht_sq(q)
		if sq.x > -3.0 and sq.x < 149.0 and absf(sq.y) < 30.0:
			continue
		if q.y > 505.0 and G.schlucht_sq(q).x > 140.0:
			teile[0].append(q)                                     # above the gorge (meadow, end)
		elif q.y < 520.0:
			teile[1].append(q)                                     # below the gorge (forest, north)
	var n_seg := 0
	for tl in teile:
		if tl.size() < 2:
			continue
		var hs := PackedFloat32Array()
		var lo := INF
		for k in range(tl.size()):
			var q: Vector2 = tl[k]
			var mn := INF
			for o in [-2.5, -1.2, 0.0, 1.2, 2.5]:
				var d: Vector2 = (tl[mini(k + 1, tl.size() - 1)] - tl[maxi(k - 1, 0)]).normalized()
				var s: Vector2 = q + Vector2(-d.y, d.x) * o
				mn = minf(mn, G.hoehe(s.x, s.y))
			lo = minf(lo, mn + 0.25) if k > 0 else mn + 0.25
			hs.append(lo)
		if stil:
			hs = StilWasser.ueber_boden(tl, hs, Callable(self, "_h"))
		if _stil_wasser:
			n_seg += StilWasser.band(self, tl, hs, 2.0 if tl == teile[0] else 2.8, wm)
			StilFels.ufersteine(holder, m, tl, Callable(self, "_h"), func(p: Vector2): return _frei_vom_weg(p, 1.2), 7 + tl.size())
		else:
			n_seg += _band(tl, hs, 2.0 if tl == teile[0] else 2.8, wm)
	# 2) the stream in the gorge (on its floor, broken at the falls)
	var S: Dictionary = G.SCHLUCHT
	var stuecke := [[float(S["s"][0]) + 3.0, 49.3], [49.7, 124.3], [126.7, float(S["s"][1]) - 1.0]]
	for st in stuecke:
		var gp := PackedVector2Array()
		var gh := PackedFloat32Array()
		var sv: float = st[0]
		while sv <= float(st[1]):
			gp.append(G.schlucht_tal(sv, 0.0))
			gh.append(schlucht._tab(S["boden"], sv) + 0.12)
			sv += 1.0
		if _stil_wasser:
			n_seg += StilWasser.band(self, gp, gh, 1.8, wm, -1.0)
		else:
			n_seg += _band(gp, gh, 1.8, wm)
	# 3) the falls: a curtain (the second in front of the hollow behind it)
	for f in S["faelle"]:
		var s0 := float(f[0])
		var unten := float(f[1])
		var oben := float(f[2])
		var hb := float(f[3])
		if absf(s0 - 126.5) < 0.1:
			s0 = float(S["vorhang"][0])
		_vorhang(G.schlucht_tal(s0, 0.0), unten, oben, hb * 2.0)
	# the thin fall at the end of the valley (seen from the meadow, Rätsel 5): from the cirque wall into the little lake
	var wf_top := Vector2(-1414, 900)
	_vorhang(Vector2(-1410, 886), G.hoehe(-1410, 878) - 1.0, G.hoehe(wf_top.x, wf_top.y) - 2.0, 1.2, PI * 0.1)
	# 4) the little lake and the pond
	for lk in [G.SEELI, G.TUEMPEL]:
		var y := G.see_spiegel(lk)
		if _stil_wasser:
			StilWasser.see(self, lk, y, StilWasser.see_material(m))
			continue
		var mi: MeshInstance3D = m.add_mesh(holder, bt._lake_mesh(lk, 0.0, 1.08, y), Vector3.ZERO, wm, "pond")
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	info_d["wasser"] = n_seg


func _band(pts: PackedVector2Array, hs: PackedFloat32Array, w: float, mt: Material) -> int:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in range(pts.size() - 1):
		if pts[i].distance_to(pts[i + 1]) > 6.0:
			continue
		var na := Bt._side(pts, i) * w * 0.5
		var nb := Bt._side(pts, i + 1) * w * 0.5
		var a := pts[i]
		var b := pts[i + 1]
		var q := [Vector3(a.x - na.x, hs[i], a.y - na.y), Vector3(a.x + na.x, hs[i], a.y + na.y),
				Vector3(b.x + nb.x, hs[i + 1], b.y + nb.y), Vector3(b.x - nb.x, hs[i + 1], b.y - nb.y)]
		for k in [0, 2, 1, 0, 3, 2]:
			st.set_normal(Vector3.UP)
			st.add_vertex(q[k])
	var mi: MeshInstance3D = m.add_mesh(holder, st.commit(), Vector3.ZERO, mt, "pond")
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.visibility_range_end = 400.0 if lite else 900.0
	return 1


var _fall_mat: Material
var _stil_wasser := false


func _vorhang(at: Vector2, unten: float, oben: float, breite: float, extra_rot := 0.0) -> void:
	if oben - unten < 1.0:
		return
	if _fall_mat == null:
		if lite:
			var wm := StandardMaterial3D.new()
			wm.albedo_color = Color(0.9, 0.93, 0.96, 0.7)
			wm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
			wm.cull_mode = BaseMaterial3D.CULL_DISABLED
			_fall_mat = wm
		else:
			var sm := ShaderMaterial.new()
			sm.shader = Shader.new()
			sm.shader.code = FALL_SHADER
			_fall_mat = sm
	var qm := QuadMesh.new()
	qm.size = Vector2(breite, oben - unten)
	var d: Vector2 = (G.SCHLUCHT["achse"] as Vector2).normalized()
	var rot := Vector3(0, atan2(d.x, d.y) + extra_rot, 0)
	var fm: Material = StilWasser.Natur.fall_material(m, breite, oben - unten, false) if _stil_wasser else _fall_mat
	var mi: MeshInstance3D = m.add_mesh(holder, qm, Vector3(at.x, (oben + unten) * 0.5, at.y), fm, "pond", rot)
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.visibility_range_end = 600.0 if lite else 1500.0
	if _stil_wasser:
		StilWasser.gischt(self, Vector3(at.x, unten, at.y), breite)
	elif not lite:                                           # spray at the foot
		var gis := MeshInstance3D.new()
		var sp := SphereMesh.new()
		sp.radius = breite * 0.7
		sp.height = breite * 0.6
		gis.mesh = sp
		var gm := StandardMaterial3D.new()
		gm.albedo_color = Color(0.95, 0.97, 1.0, 0.35)
		gm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		gis.material_override = gm
		gis.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		gis.position = Vector3(at.x, unten + 0.3, at.y)
		gis.visibility_range_end = 120.0
		holder.add_child(gis)
	m.add_sound(-8.0, bt.W(Vector3(at.x, unten, at.y)), 1.0e7)


# =======================================================================================================================
# plants
# =======================================================================================================================
func _frei_vom_weg(p: Vector2, r: float) -> bool:
	var d := G._weg_sd(p)
	return d.x > r


func _pflanzen() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 6606
	var season: String = str(bt.season)
	var arven := []
	var laerchen := []
	var laerchen_jung := []
	var fichten := []
	var duerr := []
	var straeucher := []
	var moos := []
	var schritt := 9.0 if lite else 6.5
	# the forest: on the east foot and the lower valley (below the tree line)
	var z := 150.0
	while z < 600.0:
		var x := -1330.0
		while x < -1040.0:
			var p := Vector2(x + rng.randf_range(-2.5, 2.5), z + rng.randf_range(-2.5, 2.5))
			x += schritt
			var wk := G.wald_k(p.x, p.y)
			if wk < 0.3 or rng.randf() > wk or not _frei_vom_weg(p, 4.5) or _bach_nah(p, 3.0) or G.steil(p.x, p.y) > 36.0 or _im_loch(p):
				continue
			var y := G.hoehe(p.x, p.y)
			var e := [Vector3(p.x, y - 0.2, p.y), rng.randf() * TAU, rng.randf_range(1.2, 1.9)]
			var r := rng.randf()
			if r < 0.45:
				arven.append(e)
			elif r < 0.7:
				laerchen.append([e[0], e[1], rng.randf_range(0.9, 1.3)])
			elif r < 0.82:
				laerchen_jung.append([e[0], e[1], rng.randf_range(0.8, 1.2)])
			elif r < 0.94:
				fichten.append([e[0], e[1], rng.randf_range(0.9, 1.3)])
			else:
				duerr.append([e[0], e[1], rng.randf_range(0.9, 1.2)])
			if not lite and rng.randf() < 0.5:
				var mp := p + Vector2(rng.randf_range(-3, 3), rng.randf_range(-3, 3))
				moos.append([Vector3(mp.x, G.hoehe(mp.x, mp.y), mp.y), rng.randf() * TAU, rng.randf_range(0.8, 1.6)])
			if rng.randf() < 0.35:
				var sp := p + Vector2(rng.randf_range(-4, 4), rng.randf_range(-4, 4))
				if _frei_vom_weg(sp, 2.5):
					straeucher.append([Vector3(sp.x, G.hoehe(sp.x, sp.y), sp.y), rng.randf() * TAU, rng.randf_range(0.8, 1.3)])
		z += schritt
	bib.many("arve", arven, {"col": "2c4a2a"})
	if stil and not lite:                                    # the same places and sizes with the branches of baeume.gd
		bib.many("larch", laerchen.map(func(e): return [e[0], e[1], float(e[2]) * 1.45]), {"season": season})
	else:
		bib.many("laerche_alt", laerchen, {"season": season})
	bib.many("larch", laerchen_jung, {"season": season})
	bib.many("spruce", fichten)
	bib.many("spruce_dead", duerr)
	if not lite:
		bib.many("moospolster", moos)
	# the giant arolla pines: the five of the riddle (Rätsel 3: 2 · 2½ · 3 · 3½ · 4 arm spans) and more
	var armspanne := 1.6
	var kronen_neu := stil and not lite                      # the crown of the giants: branches (baeume.gd) instead of big balls
	var kronen := []
	for k in range(5):
		var q := G.anker_xz("arve_%d" % (k + 1))
		var umfang := (2.0 + k * 0.5) * armspanne
		bib.add("riesenarve", Vector3(q.x, G.hoehe(q.x, q.y) - 0.3, q.y), k * 1.3, {"r": umfang / TAU, "v": k % 3, "krone": not kronen_neu})
		kronen.append([Vector3(q.x, G.hoehe(q.x, q.y) - 0.3, q.y), k * 1.3, umfang / TAU])
	var gross := 0
	var versuche := 0
	while gross < (8 if lite else 14) and versuche < 400:
		versuche += 1
		var p := Vector2(rng.randf_range(-1240, -1090), rng.randf_range(380, 520))
		if G.wald_k(p.x, p.y) < 0.4 or not _frei_vom_weg(p, 7.0) or _im_loch(p) or G.steil(p.x, p.y) > 30.0:
			continue
		var nah := false
		for k in range(5):
			if p.distance_to(G.anker_xz("arve_%d" % (k + 1))) < 14.0:
				nah = true
		if nah:
			continue
		var dr := rng.randf() * TAU                               # (the same order of chance as before)
		var rr := rng.randf_range(0.45, 0.8)
		bib.add("riesenarve", Vector3(p.x, G.hoehe(p.x, p.y) - 0.3, p.y), dr, {"r": rr, "v": rng.randi() % 3, "krone": not kronen_neu})
		kronen.append([Vector3(p.x, G.hoehe(p.x, p.y) - 0.3, p.y), gross * 1.7, rr])
		gross += 1
	var hl := G.anker_xz("hohle_laerche")
	if kronen_neu:
		StilKrone.bauen(bib, holder, m, kronen)
		bib.many("larch", [[Vector3(hl.x, G.hoehe(hl.x, hl.y) - 0.2, hl.y), 0.7, 1.7]], {"season": season, "noob": true})
	bib.add("laerche_alt", Vector3(hl.x, G.hoehe(hl.x, hl.y) - 0.2, hl.y), deg_to_rad(90.0), {"season": season, "hohl": true, "scale": 1.2, "krone": not kronen_neu})
	# lying trunks and root plates (not on the way: the balance logs of the game come from the course, kit_parcours)
	var st := 0
	versuche = 0
	while st < (10 if lite else 22) and versuche < 500:
		versuche += 1
		var p := Vector2(rng.randf_range(-1250, -1085), rng.randf_range(330, 530))
		if G.wald_k(p.x, p.y) < 0.35 or not _frei_vom_weg(p, 8.0) or _im_loch(p) or G.steil(p.x, p.y) > 25.0 or _bach_nah(p, 4.0):
			continue
		var rot := rng.randf() * TAU
		var l := rng.randf_range(6.0, 13.0)
		var ende := p + Vector2(cos(rot), -sin(rot)) * l * 0.5
		var anfang := p - Vector2(cos(rot), -sin(rot)) * l * 0.5
		if not _frei_vom_weg(ende, 4.0) or not _frei_vom_weg(anfang, 4.0):
			continue
		var y := (G.hoehe(ende.x, ende.y) + G.hoehe(anfang.x, anfang.y)) * 0.5
		bib.add("stamm", Vector3(p.x, y, p.y), rot, {"l": l, "r": rng.randf_range(0.25, 0.45), "moos": "3a4d22" if stil else "4f6a2c"})
		if rng.randf() < 0.3:
			bib.add("wurzelteller", Vector3(anfang.x, G.hoehe(anfang.x, anfang.y) - 0.3, anfang.y), rot + PI * 0.5, {"s": rng.randf_range(0.8, 1.2)})
		st += 1
	# dwarf shrubs (alpine roses, bilberries) at the forest edge and on the Felsband
	z = 330.0
	while z < 520.0:
		var x2 := -1110.0
		while x2 < -900.0:
			var p := Vector2(x2 + rng.randf_range(-3, 3), z + rng.randf_range(-3, 3))
			x2 += 11.0 if lite else 7.0
			if not _frei_vom_weg(p, 2.5) or G.steil(p.x, p.y) > 38.0 or rng.randf() < 0.55:
				continue
			straeucher.append([Vector3(p.x, G.hoehe(p.x, p.y), p.y), rng.randf() * TAU, rng.randf_range(0.7, 1.2)])
		z += 11.0 if lite else 7.0
	bib.many("dwarf_shrub", straeucher, {"season": season})
	# the meadow: flowers (Enzian, Arnika, Männertreu …), cotton grass at the pond, edelweiss at the edge
	var blumen := []
	var n_bl := 260 if lite else 900
	var tries := 0
	while blumen.size() < n_bl and tries < n_bl * 4:
		tries += 1
		var p := Vector2(rng.randf_range(-1360, -1240), rng.randf_range(640, 800))
		var h := G.hoehe(p.x, p.y)
		if h > 668.0 or G.steil(p.x, p.y) > 22.0 or _bach_nah(p, 1.5) or Bt._ell(p, G.TUEMPEL) < 1.2 or not _frei_vom_weg(p, 1.2):
			continue
		blumen.append([Vector3(p.x, h, p.y), rng.randf() * TAU, rng.randf_range(0.7, 1.3)])
	if season != "winter":
		bib.many("flowers", blumen, {"season": season})
		var wg := []
		for k in range(14 if lite else 40):
			var a := rng.randf() * TAU
			var e := rng.randf_range(1.05, 1.5)
			var q := Vector2(cos(a) * float(G.TUEMPEL[1]) * e, sin(a) * float(G.TUEMPEL[2]) * e).rotated(float(G.TUEMPEL[3])) + (G.TUEMPEL[0] as Vector2)
			wg.append([Vector3(q.x, G.hoehe(q.x, q.y), q.y), rng.randf() * TAU])
		bib.many("cottongrass", wg)
	if stil and not lite:
		_talbaeume(season)
	info_d["baeume"] = arven.size() + laerchen.size() + laerchen_jung.size() + fichten.size() + duerr.size() + 5 + gross
	info_d["blumen"] = blumen.size()


func _talbaeume(season: String) -> void:
	"""light larches, arolla pines and dwarf pines on the slopes round the meadow and the end of the valley (only the picture: far from the
	way and the places, no obstacles)"""
	var rng := RandomNumberGenerator.new()
	rng.seed = 6640
	var L := {"larch": [], "arve": [], "pine_shrub": []}
	var n := 0
	for _i in range(4000):
		if n >= 150:
			break
		var p := Vector2(rng.randf_range(-1470, -1190), rng.randf_range(640, 860))
		var h := G.hoehe(p.x, p.y)
		if h < 652.0 or h > 735.0 or G.steil(p.x, p.y) > 34.0 or not _frei_vom_weg(p, 13.0) or _bach_nah(p, 5.0) or _im_loch(p) or Bt._ell(p, G.SEELI) < 1.6:
			continue
		if StilWiese.rauschen().get_noise_2d(p.x * 0.8, p.y * 0.8) < 0.02 + 0.3 * smoothstep(690.0, 735.0, h):      # in groups
			continue
		var zu_nah := false
		for id in G.ANKER:
			zu_nah = zu_nah or p.distance_to(G.anker_xz(str(id))) < 11.0
		if zu_nah:
			continue
		var r := rng.randf()
		var art := "pine_shrub" if r < 0.45 or h > 715.0 else ("larch" if r < 0.8 else "arve")
		(L[art] as Array).append([Vector3(p.x, h - 0.2, p.y), rng.randf() * TAU, rng.randf_range(0.5, 1.0) if art != "pine_shrub" else rng.randf_range(0.6, 1.2)])
		n += 1
	for art in L:
		bib.many(art, L[art], {"season": season, "noob": true} if art != "arve" else {"col": "33522c", "noob": true})


func _bach_nah(p: Vector2, r: float) -> bool:
	var a: Array = G._achse(p)
	return absf(float(a[1])) < r + 3.0 and p.y > 150.0


# =======================================================================================================================
# rocks and places
# =======================================================================================================================
var _stil_im_gang := false           # the narrow passage: walls almost flat (nothing sticks out into it)


func _wiese_bauen() -> void:
	"""grass and flowers round the camera (stil_wiese.gd): meadow, less in the forest, none on the way, in the water, in the gorge"""
	_wiese = StilWiese.new()
	holder.add_child(_wiese)
	_wiese.aufsetzen(bt, {"hoehe": Callable(self, "_h"), "farbe": Callable(self, "_wiese_farbe"), "dichte": Callable(self, "_wiese_dichte"),
			"strecken": _stil_strecken(), "wald": Callable(G, "wald_k")}, lite or str(m.quality) == "simple")


var _strecken_l: Array = []


func _stil_strecken() -> Array:
	"""the way and the stream as stretches [a, b, half width without grass, kind] (outside the gorge)"""
	if _strecken_l.is_empty():
		for i in range(G.WEG.size() - 1):
			if not _im_loch((G.WEG[i] as Vector2).lerp(G.WEG[i + 1], 0.5)):
				_strecken_l.append([G.WEG[i], G.WEG[i + 1], 0.5, "weg"])
		var b := G.bach_punkte()
		for i in range(b.size() - 1):
			if not _im_loch(b[i]):
				_strecken_l.append([b[i], b[i + 1], 1.45, "bach"])
	return _strecken_l


func _boden_farbe(c: Color, x: float, z: float) -> Color:
	"""the colour of the zone in the new style (ground and grass alike); towards the Bergtal (x −944 … −896) back to its own"""
	var k := 1.0 - smoothstep(-918.0, -897.0, x)
	if k <= 0.0:
		return c
	if x > G.MISCH[1] - 8.0:                                 # (here the zone colours are already those of the Bergtal: bare dark scree)
		c = c.lerp(Color(0.45, 0.51, 0.22, c.a), 0.85 * smoothstep(G.MISCH[1] - 8.0, G.MISCH[1] + 8.0, x) * k)
	var o := StilWiese.waldboden(StilWiese.satt(c, x, z), smoothstep(0.08, 0.4, G.wald_k(x, z)), x, z)
	return c.lerp(o, k)


func _wiese_farbe(x: float, z: float) -> Color:
	return _boden_farbe(G.col_at(int(round((x - G.X0) / G.STEP)), int(round((z - G.Z0) / G.STEP))), x, z)


func _wiese_dichte(x: float, z: float) -> Vector2:
	"""grass and flowers 0 … 1 there; x < 0 = not this valley (there the near field of the Bergtal goes on)"""
	if x > -903.0 or not G.drin(x, z):
		return Vector2(-1, 0)
	var p := Vector2(x, z)
	if _im_loch(p) or Bt._ell(p, G.SEELI) < 1.12 or Bt._ell(p, G.TUEMPEL) < 1.12:
		return Vector2.ZERO
	var h := G.hoehe(x, z)
	var wk := G.wald_k(x, z)
	var wiese := smoothstep(640.0, 665.0, z) * smoothstep(820.0, 780.0, z)
	var gras := lerpf(1.0, 0.6, smoothstep(0.15, 0.6, wk)) * smoothstep(860.0, 720.0, h)
	return Vector2(gras, (0.45 + 0.55 * wiese) * (1.0 - smoothstep(0.1, 0.5, wk)) * smoothstep(800.0, 700.0, h))


func _fels_box(c: Vector3, groesse: Vector3, rot_y: float, kipp := Vector3.ZERO) -> void:
	var form: Mesh = m.box(groesse.x, groesse.y, groesse.z)
	var fmt: Material
	if stil and not lite and str(m.quality) != "simple":
		if _stil_fels == null:
			_stil_fels = StilFels.material(m)
		_stil_n += 1
		form = StilFels.quader(groesse, 600 + _stil_n, 0.1 if _stil_im_gang else 0.3)
		fmt = _stil_fels
	else:
		fmt = Schlucht.fels_material(true)
	var mi: MeshInstance3D = m.add_mesh(holder, form, c, fmt, 12.0, Vector3(kipp.x, rot_y, kipp.z))
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if not lite else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.visibility_range_end = 500.0 if lite else 1200.0


func _felsen_und_orte() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 6616
	_stil_im_gang = true
	_gang()
	_stil_im_gang = false
	# section 2: the Felsband - rock teeth above the way (north side), boulders, the pulpit
	var felsband := []
	for k in range(0, 9):
		var t := k / 8.0
		var p: Vector2 = (G.WEG[3] as Vector2).lerp(G.WEG[10], t)
		var d := ((G.WEG[10] as Vector2) - (G.WEG[3] as Vector2)).normalized()
		var n := Vector2(-d.y, d.x)                                        # (to the north-east: uphill side)
		var q := p - n * rng.randf_range(7.0, 11.0)
		if not _frei_vom_weg(q, 5.0):
			continue
		felsband.append([Vector3(q.x, G.hoehe(q.x, q.y) - 1.5, q.y), rng.randf() * TAU, rng.randf_range(0.45, 0.8)])
	bib.many("rock_tooth", felsband, {"noob": true})
	var bl := []
	for k in range(26 if lite else 60):
		var p := Vector2(rng.randf_range(-1090, -910), rng.randf_range(380, 500))
		if not _frei_vom_weg(p, 3.5) or Vector2(p).distance_to(G.anker_xz("kanzel")) < 9.0:
			continue
		bl.append([Vector3(p.x, G.hoehe(p.x, p.y) - 0.2, p.y), rng.randf() * TAU, rng.randf_range(0.5, 1.6)])
	bib.many("boulder", bl, {"rock": "gneis", "v": 0})
	# section 5: blocks in the meadow (fallen from the flank), the resting place, the fossil block, the look-out block
	var wb := []
	for k in range(10 if lite else 22):
		var p := Vector2(rng.randf_range(-1365, -1245), rng.randf_range(650, 790))
		if not _frei_vom_weg(p, 4.0) or _bach_nah(p, 2.0) or p.distance_to(G.anker_xz("skizze_ort")) < 12.0:
			continue
		wb.append([Vector3(p.x, G.hoehe(p.x, p.y) - 0.3, p.y), rng.randf() * TAU, rng.randf_range(0.6, 1.8)])
	bib.many("karst", wb, {"c": 0, "v": 2, "ob": true})
	var rp := G.anker_xz("rastplatz")
	var ry := G.hoehe(rp.x, rp.y)
	var yaw := deg_to_rad(float(G.ANKER["rastplatz"][2]))
	var vorne := Vector2(sin(yaw), -cos(yaw))
	var hinten := rp - vorne * 4.5
	_fels_box(Vector3(hinten.x, ry + 2.0, hinten.y), Vector3(9.0, 6.0, 5.0), -yaw)                     # the big block
	var dach := rp - vorne * 1.0
	_fels_box(Vector3(dach.x, ry + 4.4, dach.y), Vector3(8.0, 1.6, 4.2), -yaw, Vector3(deg_to_rad(-6.0), 0, 0))   # the overhang
	bib.add("steinbank", Vector3(rp.x - vorne.y * 1.6, ry, rp.y + vorne.x * 1.6), -yaw + PI * 0.5)
	bib.add("feuerring", Vector3(rp.x + vorne.x * 1.8, ry, rp.y + vorne.y * 1.8), 0.0)
	var am := G.anker_xz("ammonit")
	bib.add("karst", Vector3(am.x, G.hoehe(am.x, am.y) - 0.2, am.y), 0.6, {"c": 0, "v": 0, "scale": 1.8, "ob": true})
	var ab := G.anker_xz("aussicht_block")
	_fels_box(Vector3(ab.x, G.hoehe(ab.x, ab.y) + 1.0, ab.y), Vector3(4.5, 3.6, 4.0), 0.4, Vector3(0.05, 0, -0.04))
	var kp := G.anker_xz("knochenplatte")
	_fels_box(Vector3(kp.x, G.hoehe(kp.x, kp.y) + 0.2, kp.y), Vector3(5.0, 0.8, 4.0), 0.2, Vector3(0.08, 0, 0.05))
	# section 6: block scree, the limestone wall (Kalkwand, the new sign: H6S), rock teeth on the cirque
	var bs := []
	for k in range(40 if lite else 110):
		var a := rng.randf_range(PI * 0.0, PI * 1.0)
		var r := rng.randf_range(25.0, 75.0)
		var p := G.KESSEL + Vector2(cos(a) * r, sin(a) * r * 0.6 + 5.0) + Vector2(rng.randf_range(-20, 20), -15.0)
		if not _frei_vom_weg(p, 2.5) or Bt._ell(p, G.SEELI) < 1.3 or p.distance_to(G.anker_xz("zeichen_stand")) < 5.0:
			continue
		var rs := rng.randf_range(0.4, 2.0)
		bs.append([Vector3(p.x, G.hoehe(p.x, p.y) - 0.35 * rs, p.y), rng.randf() * TAU, rs])
	bib.many("karst", bs, {"c": 0, "v": 0})
	var zw := G.anker_xz("zeichen_wand")
	var zyaw := deg_to_rad(float(G.ANKER["zeichen_wand"][2]))
	var zn := Vector2(sin(zyaw), -cos(zyaw))                                # the wall faces this way
	var zfuss: float = G.wand_rahmen()[3]
	var wall := MeshInstance3D.new()
	wall.name = "k6_kalkwand"
	wall.mesh = m.box(20.0, 30.0, 3.0)
	var wmt := StandardMaterial3D.new()
	wmt.albedo_color = Color(0.82, 0.8, 0.74)
	wmt.roughness = 0.92
	wall.material_override = wmt
	if stil and not lite and str(m.quality) != "simple":      # the same flat wall (the sign lies on it), only its surface
		wall.mesh = StilFels.faerben(wall.mesh, Color(1.0, 0.3, 0.0))
		wall.material_override = StilFels.material(m, StilFels.TON_KALK, 0.25)
	# set into the rock face of kit_k6_gelaende._kalkwand_fels (the ground rises behind the wall line)
	wall.position = Vector3(zw.x - zn.x * 1.2, zfuss + 13.0, zw.y - zn.y * 1.2)
	wall.rotation = Vector3(deg_to_rad(3.0), -zyaw, 0)
	holder.add_child(wall)
	var wth := MeshInstance3D.new()
	wth.mesh = wall.mesh
	wth.material_override = m.tmat_fixed(9.0)
	wth.layers = 2
	wth.transform = wall.transform
	holder.add_child(wth)
	kalkwand = wall
	var zaehne := []
	for k in range(14 if lite else 26):
		var a := deg_to_rad(rng.randf_range(100.0, 260.0))
		var r := rng.randf_range(140.0, 260.0)
		var p := G.KESSEL + Vector2(cos(a), sin(a)) * r
		if not G.drin(p.x, p.y):
			continue
		zaehne.append([Vector3(p.x, G.hoehe(p.x, p.y) - 3.0, p.y), rng.randf() * TAU, rng.randf_range(1.0, 2.2)])
	bib.many("rock_tooth", zaehne, {"noob": true})
	info_d["felsen"] = bl.size() + bs.size() + wb.size()


func _gang() -> void:
	"""the passage from the chamber (Kapitel 5) to the cleft: a rock rib on the plateau with the passage inside - own floor
	(the ground below is taken out), walls, roof (two places to crawl), at the end the cleft between two slabs"""
	var ab := G.GANG_B - G.GANG_A
	var l := ab.length()
	var d := ab / l
	var n := Vector2(-d.y, d.x)
	var rot := atan2(-d.y, d.x)                              # box local x along the passage
	var fmt := Schlucht.fels_material(true)
	# the floor: a strip 6.8 m wide (under the walls too), every 0.5 m
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var steps := int(ceil(l / 0.5))
	for i in range(steps):
		var t0 := float(i) / steps
		var t1 := float(i + 1) / steps
		var a := G.GANG_A + ab * t0
		var b := G.GANG_A + ab * t1
		var ya := G.gang_boden_y(t0)
		var yb := G.gang_boden_y(t1)
		var q := [Vector3(a.x - n.x * 3.4, ya, a.y - n.y * 3.4), Vector3(a.x + n.x * 3.4, ya, a.y + n.y * 3.4),
				Vector3(b.x + n.x * 3.4, yb, b.y + n.y * 3.4), Vector3(b.x - n.x * 3.4, yb, b.y - n.y * 3.4)]
		st.set_color(Color(0.5, 0.47, 0.42))
		for k in [0, 2, 1, 0, 3, 2]:
			st.set_normal(Vector3.UP)
			st.add_vertex(q[k])
	var boden: MeshInstance3D = m.add_mesh(holder, st.commit(), Vector3.ZERO, fmt, 12.0)
	boden.name = "k6_gang_boden"
	# walls and roof in pieces of 1 m (the width and height change along the passage)
	var seg := int(ceil(l / 1.0))
	var ob_n := 0
	for i in range(seg):
		var t := (i + 0.5) / seg
		if t < G.GANG_K5:
			continue                                         # the piece of Kapitel 5: its walls are kit_kammer.gd
		var f := G.gang_form(t)
		var c := G.GANG_A + ab * t
		var y := G.gang_boden_y(t)
		var len := l / seg + 0.08
		for sd in [-1.0, 1.0]:
			var wc: Vector2 = c + n * sd * (f.x * 0.5 + 1.5)
			var wh := f.y + 2.4 + 0.4 * sin(i * 1.7 + sd)
			_fels_box(Vector3(wc.x, y + wh * 0.5 - 0.3, wc.y), Vector3(len, wh + 0.6, 3.0), rot, Vector3(0, 0, deg_to_rad(2.0 * sd)))
			m.add_obstacle_box(bt.W(Vector3(wc.x, y, wc.y)), len, 3.0, rot + bt.tal.rotation.y)
			m.set_obstacle_height(4.0)
			ob_n += 1
		_fels_box(Vector3(c.x, y + f.y + 0.9, c.y), Vector3(len, 1.8, f.x + 0.6), rot)              # the roof
	# outside: a rough rock rib over it (boulders), the slabs of the cleft at the end
	var rng := RandomNumberGenerator.new()
	rng.seed = 884
	var bl := []
	for i in range(14):
		var t := rng.randf_range(G.GANG_K5, 1.0)
		var c := G.GANG_A + ab * t + n * rng.randf_range(-3.0, 3.0)
		bl.append([Vector3(c.x, G.gang_boden_y(t) + rng.randf_range(2.6, 3.6), c.y), rng.randf() * TAU, rng.randf_range(1.0, 1.8)])
	bib.many("boulder", bl, {"rock": "gneis", "v": 2, "noob": true})
	var sp := G.GANG_B
	var hy := G.gang_boden_y(1.0)
	for sd in [-1.0, 1.0]:
		var pc: Vector2 = sp - d * 0.8 + n * sd * 1.6
		_fels_box(Vector3(pc.x, hy + 2.6, pc.y), Vector3(3.0, 7.0, 2.2), rot + deg_to_rad(4.0 * sd), Vector3(0, 0, deg_to_rad(3.0 * sd)))
	info_d["gang"] = {"laenge": snappedf(l, 0.1), "hindernisse": ob_n, "boden": [G.GANG_Y0, snappedf(hy, 0.01)]}


var kalkwand: MeshInstance3D = null                          # H6S: the wall of the new sign (a box 20 × 30 × 3 m)


# =======================================================================================================================
# light over the day
# =======================================================================================================================
func _process(dt: float) -> void:
	if not _fertig or m == null:
		return
	_tiere_tick(dt)
	_voegel_tick(dt)
	if licht_an:
		_licht(dt)


func _im_tal_oder_nah() -> bool:
	var p = spieler_tal()
	if p == null:
		return false
	return p.x < -870.0 and p.z > G.Z0 and p.z < G.Z1


var _nebel_kuppel: MeshInstance3D = null


func _kuppel(k: float) -> void:
	"""the morning fog «nur Weiss»: the fog of the environment does not cover the sky (it stays blue behind grey ridges) -
	a white dome round the view (radius 220 m, Lite 160 m) hides what is farther; nearer things stay in the normal fog.
	Only in the picture (layer 1), not in the thermal picture."""
	if k <= 0.02:
		if _nebel_kuppel != null:
			_nebel_kuppel.visible = false
		return
	if _nebel_kuppel == null:
		var sp := SphereMesh.new()
		sp.radius = 160.0 if lite else 220.0
		sp.height = sp.radius * 2.0
		sp.radial_segments = 24
		sp.rings = 12
		var mt := StandardMaterial3D.new()
		mt.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		mt.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		mt.cull_mode = BaseMaterial3D.CULL_FRONT
		mt.disable_receive_shadows = true
		_nebel_kuppel = MeshInstance3D.new()
		_nebel_kuppel.name = "k6_nebel"
		_nebel_kuppel.mesh = sp
		_nebel_kuppel.material_override = mt
		_nebel_kuppel.layers = 1
		_nebel_kuppel.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		holder.add_child(_nebel_kuppel)
	_nebel_kuppel.visible = true
	(_nebel_kuppel.material_override as StandardMaterial3D).albedo_color = Color(0.86, 0.87, 0.88, clampf(k * 1.1, 0.0, 0.97))
	if m.view_cam != null:
		_nebel_kuppel.global_position = m.view_cam.global_position


var _stil_wald := 0.0
var _stil_k := 0.0                   # how strong the light of stil_licht.gd is now (clear day outside: 1)


func _innen() -> bool:
	"""in the passage from the chamber or in the hollow behind the second fall: their own dim light stays"""
	var p = spieler_tal()
	if p == null:
		return false
	var v := Vector2(p.x, p.z)
	var tq := G.gang_tq(v)
	var sq := G.schlucht_sq(v)
	return (tq.x > -0.3 and tq.x < 0.98 and absf(tq.y) < 3.4) or (sq.x > 124.4 and sq.x < 126.6 and absf(sq.y) < 4.0)


func _licht(dt: float) -> void:
	var std: float = m.hour()
	if nebel_auto:
		_nebel_ziel = 1.0 - smoothstep(8.33, 9.67, std)
		if std < 6.0:
			_nebel_ziel = 0.6
		_nebel_tempo = 0.5
	if not NEBEL_IM_TAL:
		_nebel_ziel = 0.0
		nebel = 0.0
	nebel = move_toward(nebel, _nebel_ziel, _nebel_tempo * dt)
	if not _im_tal_oder_nah() or m.env == null:
		if _nebel_kuppel != null:
			_nebel_kuppel.visible = false
		return
	_kuppel(nebel)
	if not NEBEL_IM_TAL:
		m.env.fog_height_density = 0.0                       # no autumn «Nebelmeer» of the Bergtal (bergtal.gd) in the valley
	m.env.fog_enabled = true                                 # the valley is wide: less haze than in the sets of the kit
	m.env.fog_density = lerpf(0.0011, 0.06 if not lite else 0.05, nebel)
	if nebel > 0.01:
		m.env.fog_light_color = Color(0.82, 0.84, 0.86).lerp(Color(0.92, 0.92, 0.9), nebel)
		m.env.fog_sky_affect = lerpf(0.35, 1.0, nebel)
	# in the morning fog «nur Weiss» (Entwurf): without the aerial perspective the fog takes the blue of the sky and the far
	# ridges stand as grey shapes against a blue sky (felsband_8.png, 29.11.); like Kapitel 4 in its fog
	m.env.fog_aerial_perspective = lerpf(0.35, 0.0, smoothstep(0.05, 0.6, nebel))
	if m.sun == null:
		return
	if stil:
		_stil_k = StilLicht.nachfuehren(_stil_k, dt, m, _innen())
		var sp = spieler_tal()                               # under the old trees: more warm light from all sides (no black shade)
		_stil_wald = move_toward(_stil_wald, smoothstep(0.1, 0.5, G.wald_k(sp.x, sp.z)) if sp != null else 0.0, dt * 0.4)
		var w := StilLicht.OFFEN.duplicate()
		w["umgebung"] = lerpf(float(w["umgebung"]), 1.95, _stil_wald)
		w["umgebung_farbe"] = (w["umgebung_farbe"] as Color).lerp(Color(0.84, 0.82, 0.7), _stil_wald)
		if nebel <= 0.01 and StilLicht.setzen(m, _stil_k, w):
			return
	var abend := smoothstep(17.3, 19.8, std)
	var morgen := 1.0 - smoothstep(7.0, 9.5, std)
	if abend > 0.0:                                          # warm evening light, alpenglow
		m.sun.light_color = (m.sun.light_color as Color).lerp(Color(1.0, 0.6, 0.38), abend * 0.85)
		m.env.ambient_light_color = (m.env.ambient_light_color as Color).lerp(Color(0.62, 0.52, 0.56), abend * 0.6)
		m.env.fog_light_color = (m.env.fog_light_color as Color).lerp(Color(0.85, 0.6, 0.5), abend * 0.5)
	elif morgen > 0.0:                                       # a cool, soft morning
		m.sun.light_color = (m.sun.light_color as Color).lerp(Color(0.95, 0.9, 0.86), morgen * 0.6)
		m.env.ambient_light_color = (m.env.ambient_light_color as Color).lerp(Color(0.6, 0.66, 0.76), morgen * 0.5)


# =======================================================================================================================
# animals: for each section the common ones (no fear while you walk) and the rare ones; only near the player
# =======================================================================================================================
# [section, kind (berg_… or actor kind), number, centre (valley), radius, scale]
const BEWOHNER := [
	["felsband", "chamois", 3, Vector2(-1040, 478), 30.0, 1.0], ["felsband", "berg_marmot", 2, Vector2(-985, 470), 15.0, 1.0],
	["urwald", "squirrel", 2, Vector2(-1150, 450), 25.0, 1.0], ["urwald", "berg_salamander", 2, Vector2(-1135, 425), 10.0, 1.0],
	["urwald", "deer", 2, Vector2(-1206, 440), 12.0, 1.25], ["urwald", "fox", 1, Vector2(-1210, 432), 10.0, 1.0],
	["schlucht", "lynx", 1, Vector2(-1230.4, 602.0), 0.0, 1.0],
	["alpwiese", "berg_marmot", 5, Vector2(-1290, 735), 30.0, 1.0], ["alpwiese", "chamois", 4, Vector2(-1350, 690), 30.0, 1.0],
	["alpwiese", "chamois", 2, Vector2(-1350, 690), 30.0, 0.55], ["alpwiese", "wolf", 1, Vector2(-1452, 690), 40.0, 1.0],
	["talende", "berg_snowhare", 1, Vector2(-1380, 830), 12.0, 1.0], ["talende", "berg_stoat", 1, Vector2(-1370, 840), 8.0, 1.0],
	["talende", "chamois", 2, Vector2(-1440, 820), 25.0, 1.0]]
const VOEGEL := [["felsband", "dohlen", Vector2(-950, 470)], ["felsband", "adler", Vector2(-1050, 420)], ["felsband", "geier", Vector2(-1060, 440)],
		["urwald", "haeher", Vector2(-1150, 440)], ["urwald", "specht", Vector2(-1170, 460)], ["schlucht", "wasseramsel", Vector2(-1224, 579)],
		["schlucht", "mauerlaeufer", Vector2(-1214, 562)], ["alpwiese", "geier", Vector2(-1300, 720)], ["alpwiese", "adler", Vector2(-1330, 700)],
		["talende", "dohlen", Vector2(-1400, 840)], ["talende", "fledermaus", Vector2(-1398, 852)]]
var _aktiv := {}                     # section id -> true (its animals are there)


func _abschnitt_mitte(id: String) -> Vector2:
	for a in G.ABSCHNITTE:
		if str(a["id"]) == id:
			return ((a["von"] as Vector2) + (a["bis"] as Vector2)) * 0.5
	return Vector2.INF


func _tiere_tick(dt: float) -> void:
	_tier_t -= dt
	if _tier_t > 0.0:
		return
	_tier_t = 1.0
	var p = spieler_tal()
	if p == null or m.visitors == null:
		return
	var pv := Vector2(p.x, p.z)
	for a in G.ABSCHNITTE:
		var id := str(a["id"])
		var c := _abschnitt_mitte(id)
		var dist := pv.distance_to(c)
		if dist < 190.0 and not _aktiv.has(id):
			_aktiv[id] = true
			_tiere_spawnen(id)
		elif dist > 320.0 and _aktiv.has(id):
			_aktiv.erase(id)
			_tiere_weg(id)
	var maxn := MAX_TIERE_LITE if lite else MAX_TIERE
	# keep them living there: a new point in their area now and then; Lite: only the nearest are visible
	var liste := []
	for i in range(tiere.size() - 1, -1, -1):
		var t: Dictionary = tiere[i]
		var v = t["node"]
		if not is_instance_valid(v) or bool(v.get("done")):
			tiere.remove_at(i)
			continue
		liste.append([v.global_position.distance_to(bt.W(p)), v])
		if float(t["r"]) > 0.0 and v.route.size() < 1 and v.position.distance_to(v.target) < 1.0:
			var home: Vector2 = t["home"]
			var q := home + Vector2(randf_range(-1, 1), randf_range(-1, 1)) * float(t["r"])
			v.route = [[welt_von(q.x, q.y), randf_range(6.0, 30.0), 0.0], welt_von(home.x, home.y)]
	liste.sort_custom(func(x, y): return x[0] < y[0])
	for k in range(liste.size()):
		(liste[k][1] as Node3D).visible = k < maxn


func _tiere_spawnen(id: String) -> void:
	for b in BEWOHNER:
		if str(b[0]) != id:
			continue
		var home: Vector2 = b[3]
		var r := float(b[4])
		for k in range(int(b[2])):
			var a := home + Vector2(randf_range(-1, 1), randf_range(-1, 1)) * r
			var c := home + Vector2(randf_range(-1, 1), randf_range(-1, 1)) * r
			var art := str(b[1])
			var v = m.spawn({"berg_marmot": "badger", "berg_salamander": "marten"}.get(art, art), welt_von(a.x, a.y), welt_von(c.x, c.y))
			if v == null or not is_instance_valid(v):
				continue
			if art == "berg_marmot":                            # Murmeltier like bergtal._marmot
				v.body_root.scale *= 0.85
				bt._recolor(v, Color(0.56, 0.44, 0.3))
			elif art == "berg_salamander":                      # Alpensalamander like bergtal._salamander
				v.body_root.scale *= 0.28
				bt._recolor(v, Color(0.04, 0.04, 0.04), float(m.ambient) + 0.5)
			if float(b[5]) != 1.0 and v.get("body_root") != null:
				v.body_root.scale *= float(b[5])
			v.speed *= 0.5
			v.set_meta("k6_tier", str(b[1]))
			if r <= 0.0:                                       # the lynx: sleeps on its ledge (only the thermal picture finds it)
				var lp := G.schlucht_tal(104.0, 8.0)
				var ly: float = schlucht.boden_sq(104.0, 8.0)
				v.global_position = bt.W(Vector3(lp.x, maxf(ly, schlucht._tab(G.SCHLUCHT["boden"], 104.0) + 14.0), lp.y))
				v.route = [[v.global_position, 1.0e6, 1.0]]
				v.speed = 0.0
			else:
				v.route = [[welt_von(c.x, c.y), randf_range(5.0, 25.0), 0.0], welt_von(home.x, home.y)]
			tiere.append({"node": v, "home": home, "r": r, "kind": str(b[1]), "abschnitt": id})
	for vg in VOEGEL:
		if str(vg[0]) == id:
			_vogel(str(vg[1]), vg[2], id)


func _tiere_weg(id: String) -> void:
	for i in range(tiere.size() - 1, -1, -1):
		if str(tiere[i]["abschnitt"]) == id:
			if is_instance_valid(tiere[i]["node"]):
				tiere[i]["node"].queue_free()
			tiere.remove_at(i)
	for i in range(_voegel.size() - 1, -1, -1):
		if str(_voegel[i]["ab"]) == id:
			if is_instance_valid(_voegel[i]["n"]):
				_voegel[i]["n"].queue_free()
			_voegel.remove_at(i)


func _vogel(art: String, c: Vector2, id: String) -> void:
	"""birds as own nodes (like bergtal: body and two wings): circling (Adler, Bartgeier), a flock (Alpendohlen), small
	birds that sit and hop (Tannenhäher, Specht, Wasseramsel, Mauerläufer), a bat at dusk"""
	var spec: Array = {"adler": [2.1, Color(0.3, 0.22, 0.14), 70.0, 90.0], "geier": [2.8, Color(0.55, 0.42, 0.3), 45.0, 60.0],
			"dohlen": [0.8, Color(0.06, 0.06, 0.07), 25.0, 30.0], "haeher": [0.55, Color(0.35, 0.25, 0.18), 0.0, 4.0],
			"specht": [0.4, Color(0.2, 0.2, 0.2), 0.0, 6.0], "wasseramsel": [0.3, Color(0.25, 0.18, 0.12), 0.0, 0.4],
			"mauerlaeufer": [0.3, Color(0.55, 0.55, 0.58), 0.0, 8.0], "fledermaus": [0.3, Color(0.12, 0.1, 0.09), 6.0, 5.0]}[art]
	var n := 5 if art == "dohlen" else 1
	for k in range(n):
		var b: Node3D = bt._bird_node(float(spec[0]), spec[1], 38.0)
		bt.s.root.add_child(b)
		if art == "mauerlaeufer":                               # red wing patches
			for w in b.find_children("wing_*", "", false, false):
				for mi in w.get_children():
					if mi is MeshInstance3D:
						(mi as MeshInstance3D).material_override = m.mat(Color(0.75, 0.15, 0.15))
		var h0 := boden(c.x, c.y)
		b.position = bt.W(Vector3(c.x, h0 + float(spec[3]), c.y))
		_voegel.append({"n": b, "art": art, "c": c, "h": h0 + float(spec[3]), "r": float(spec[2]) + k * 4.0, "ph": randf() * TAU,
				"ab": id, "k": k})


func _voegel_tick(dt: float) -> void:
	var t: float = m.now()
	var std: float = m.hour()
	for b in _voegel:
		var n: Node3D = b["n"]
		if not is_instance_valid(n):
			continue
		var c: Vector2 = b["c"]
		var art: String = b["art"]
		var r: float = b["r"]
		match art:
			"adler", "geier", "dohlen", "fledermaus":
				n.visible = art != "fledermaus" or std > 20.0 or std < 5.0
				var spd: float = {"adler": 0.1, "geier": 0.07, "dohlen": 0.35, "fledermaus": 1.6}[art]
				var a := t * spd + float(b["ph"]) + float(b["k"]) * 0.5
				var lp := Vector3(c.x + cos(a) * r, float(b["h"]) + 4.0 * sin(t * 0.3 + float(b["ph"])), c.y + sin(a) * r)
				n.global_position = bt.W(lp)
				n.rotation = Vector3(0, -a + bt.tal.rotation.y, 0.3 if art != "dohlen" else 0.15)
				for w in n.get_children():
					if str(w.name).begins_with("wing_"):
						var fl := 0.15 if art in ["adler", "geier"] else (0.9 if art == "dohlen" else 1.4)
						(w as Node3D).rotation.z = sin(t * (3.0 if art in ["adler", "geier"] else 14.0)) * fl * (1.0 if str(w.name) == "wing_r" else -1.0)
			_:                                                   # small birds: sit, hop a little, look round
				var hop := absf(sin(t * 2.3 + float(b["ph"]))) * (0.25 if art != "mauerlaeufer" else 0.0)
				var off := Vector2(sin(t * 0.21 + float(b["ph"])), cos(t * 0.17 + float(b["ph"]))) * 1.5
				var lp := Vector3(c.x + off.x, float(b["h"]) + hop, c.y + off.y)
				n.global_position = bt.W(lp)
				n.rotation.y = sin(t * 0.7 + float(b["ph"])) * 1.5


# ---- the white ibex (H6S moves it): quietly mysterious, always where it is needed --------------------------------------------
func _steinbock_bauen() -> void:
	var a = G.STEINBOCK["felsband_vorsprung"]
	var p := welt_von(float(a[0]), float(a[1]))
	steinbock = m.spawn("ibex", p, p + Vector3(0.1, 0, 0))
	if steinbock == null or not is_instance_valid(steinbock):
		steinbock = null
		return
	bt._recolor(steinbock, Color(0.96, 0.95, 0.91))
	steinbock.set_meta("k6_tier", "steinbock_weiss")
	steinbock.speed = 1.1
	steinbock.route = [[p, 1.0e6, 0.0]]
	steinbock.visible = false


func steinbock_zeigen(id: String, sichtbar := true) -> void:
	"""puts the white ibex at an anchor (kit_k6_gelaende.STEINBOCK / ANKER), standing, looking along its yaw"""
	if steinbock == null or not is_instance_valid(steinbock):
		return
	var q := G.anker_xz(id)
	if q == Vector2.INF:
		return
	var p := welt_von(q.x, q.y)
	steinbock.global_position = p
	steinbock.visible = sichtbar
	var yaw := float(G.STEINBOCK[id][2]) if G.STEINBOCK.has(id) else 0.0
	var blick := welt_von(q.x + sin(deg_to_rad(yaw)) * 5.0, q.y - cos(deg_to_rad(yaw)) * 5.0)
	steinbock.route = [[p, 1.0e6, 0.0, blick]]
	steinbock.target = p
	steinbock.wait_until = 0.0


func steinbock_gehen(ids: Array, tempo := 1.1) -> void:
	"""walks over the anchors (in order) and stays at the last"""
	if steinbock == null or not is_instance_valid(steinbock) or ids.is_empty():
		return
	steinbock.visible = true
	steinbock.speed = tempo
	var r := []
	for i in range(ids.size()):
		var q := G.anker_xz(str(ids[i]))
		if q == Vector2.INF:
			continue
		var p := welt_von(q.x, q.y)
		r.append([p, 1.0e6 if i == ids.size() - 1 else 0.3, 0.0])
	steinbock.route = r
	steinbock.wait_until = 0.0
	if not r.is_empty():
		steinbock.target = r[0][0]
		steinbock.route.pop_front()
