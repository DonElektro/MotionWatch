extends RefCounted
## «Die Karte des Grossvaters», Kapitel 6 «Das versteckte Tal»: der Boden für das Spiel. Baut die WELT des Tals von H6W
## (kit_k6_welt.gd: Gelände, Schlucht, Pflanzen, Tiere, Licht – bergtal.H kennt dann das Tal) VOR dem Parcours (dessen
## Oberkanten brauchen die Höhen) und dazu, bis Kapitel 5 (H5) die Kristallkluft mit dem Gang baut, einen PLATZHALTER für
## Kammer und Gang (kit_k6_daten.gd TAL_WEG: [x, z, Boden-y, halbe Breite, Wandhöhe], x −842 … −886).
## Tal-Koordinaten wie bergtal.gd (x Osten, z Süden, y = Tal-Höhe). Nur in Kapitel 6 (und im «Frei erkunden», wenn das Tal
## freigeschaltet ist und man durch die Kammer geht) – sonst bleibt der Kartenrand wie er ist.

const Bt = preload("res://scripts/bergtal.gd")
const Schlucht = preload("res://scripts/kit_schlucht.gd")
const WELT := "res://scripts/kit_k6_welt.gd"            # H6W (sim-k6-welt): the world of the valley
const KAMMER_SKRIPT := "res://scripts/kit_kammer.gd"     # H5 (sim-k5): the chamber - when there (and the passage of H6W): no placeholder

var bt
var D                                  # kit_k6_daten.gd
var weg: Array = []                    # [Vector2 p, y, w, wand] per node
var _laenge: Array = []                # distance along the path at each node
var echt = null                        # the chamber of H5 (kit_k5_kluft.gd) or null = the placeholder of the passage
var welt = null                        # kit_k6_welt.gd (H6W)
var mesh_mi: MeshInstance3D = null
var _twin: MeshInstance3D = null
var _mat_alt := {}
var _mm_alt: Array = []
var bau_ms := 0
var ecken := 0
var _cache := {}


func _init(bt_, daten) -> void:
	bt = bt_
	D = daten
	var L := 0.0
	for i in range(D.TAL_WEG.size()):
		var n: Array = D.TAL_WEG[i]
		var p := Vector2(float(n[0]), float(n[1]))
		if i > 0:
			L += p.distance_to(weg[i - 1][0])
		weg.append([p, float(n[2]), float(n[3]), float(n[4])])
		_laenge.append(L)
	if ResourceLoader.exists(KAMMER_SKRIPT):
		echt = true


func laenge() -> float:
	return float(_laenge[-1])


func punkt(t: float) -> Vector2:
	"""the point of the path at distance t (m from the start)"""
	for i in range(1, weg.size()):
		if t <= float(_laenge[i]) or i == weg.size() - 1:
			var a: float = _laenge[i - 1]
			var f := clampf((t - a) / maxf(0.01, float(_laenge[i]) - a), 0.0, 1.0)
			return (weg[i - 1][0] as Vector2).lerp(weg[i][0], f)
	return weg[-1][0]


func naechst(v: Vector2) -> Array:
	"""[distance to the path, t along it, floor y, half width, wall height]"""
	var bd := 1.0e9
	var best := [1.0e9, 0.0, 0.0, 1.0, 10.0]
	for i in range(1, weg.size()):
		var a: Vector2 = weg[i - 1][0]
		var b: Vector2 = weg[i][0]
		var ab := b - a
		var f := clampf((v - a).dot(ab) / maxf(0.0001, ab.length_squared()), 0.0, 1.0)
		var d := v.distance_to(a + ab * f)
		if d < bd:
			bd = d
			best = [d, lerpf(float(_laenge[i - 1]), float(_laenge[i]), f), lerpf(float(weg[i - 1][1]), float(weg[i][1]), f),
				lerpf(float(weg[i - 1][2]), float(weg[i][2]), f), lerpf(float(weg[i - 1][3]), float(weg[i][3]), f)]
	return best


func hoehe(x: float, z: float):
	"""the valley height at (x, z): the placeholder passage, the gorge of the world - null elsewhere (bergtal.H = the valley)"""
	if welt != null and x <= -855.6 and x >= -862.4 and absf(z - 489.7) < 1.0:
		return 745.0                                         # the first 5 m of the passage (Kapitel 5): its floor also in K6 (H6W gang from −862.2)
	if welt != null and (echt != null or x < -886.5 or x > -838.0):
		return welt._boden_fn(x, z)                          # the gorge, the passage, the floor of the chamber (H6W)
	if echt != null or x > -838.0 or x < -886.5 or z < 480.0 or z > 502.0:
		return null
	var v := Vector2(x, z)
	var n := naechst(v)
	var d := float(n[0])
	var F := float(n[2])
	var w := float(n[3])
	var wand := float(n[4])
	var dicke := 3.0 + wand * 0.35
	if d > w + dicke + 8.0:
		return null
	var h: float
	if d <= w:
		h = F + 0.12 * sin(x * 0.9 + z * 0.7) * smoothstep(w * 0.5, w, d)
	else:
		var u := clampf((d - w) / dicke, 0.0, 1.0)
		var fb := u * 4.0
		var stair: float = (floor(fb) + smoothstep(0.35, 0.95, fb - floor(fb))) / 4.0
		h = F + wand * lerpf(stair, u, 0.3)
	for k in D.KERBEN:                                       # the gap, the pools: lower; the steps of the ledge
		var kc := Vector2(float(k[0]), float(k[1]))
		var kd := v.distance_to(kc)
		if kd < float(k[2]):
			h = minf(h, F - float(k[3])) if float(k[3]) > 0.0 else h
	return h


func drin(v: Vector2) -> bool:
	return hoehe(v.x, v.y) != null


# =======================================================================================================================
# the picture
# =======================================================================================================================
func bauen(holder: Node3D, m, lite: bool) -> void:
	var t0 := Time.get_ticks_msec()
	if ResourceLoader.exists(WELT):
		welt = load(WELT).new()
		welt.bauen(bt)
	if echt != null:
		bau_ms = Time.get_ticks_msec() - t0
		return
	var step := 1.0 if lite else 0.6
	var nq := 17 if lite else 25
	var L := laenge()
	var ns := int(ceil(L / step)) + 1
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var hs := PackedFloat32Array()
	hs.resize(ns * nq)
	var ps: Array = []
	for i in range(ns):
		var t := minf(i * step, L)
		var p := punkt(t)
		var p2 := punkt(minf(t + 1.0, L)) if t < L - 0.5 else p + (p - punkt(t - 1.0))
		var dir := (p2 - p).normalized()
		var nrm := Vector2(-dir.y, dir.x)
		var nn := naechst(p)
		var halb := float(nn[3]) + 3.0 + float(nn[4]) * 0.35 + 2.0
		for j in range(nq):
			var qv := lerpf(-halb, halb, float(j) / float(nq - 1))
			var v := p + nrm * qv
			var h = hoehe(v.x, v.y)
			hs[i * nq + j] = float(h) if h != null else float(nn[2]) + float(nn[4])
			ps.append(v)
	for i in range(ns):
		for j in range(nq):
			var v: Vector2 = ps[i * nq + j]
			var h := hs[i * nq + j]
			var nn := naechst(v)
			var rel := clampf((h - float(nn[2])) / maxf(1.0, float(nn[4])), 0.0, 1.0)
			var gras := Color(0.42, 0.53, 0.25).lerp(Color(0.55, 0.58, 0.3), 0.5 + 0.5 * sin(v.x * 0.11 + v.y * 0.07))
			var fels := Color(0.62, 0.56, 0.48).lerp(Color(0.5, 0.46, 0.42), 0.5 + 0.5 * sin(h * 0.6))
			var c := gras.lerp(fels, smoothstep(0.04, 0.2, rel))
			if float(nn[2]) > 738.0 and float(nn[3]) < 3.5:
				c = Color(0.42, 0.4, 0.38)                    # the chamber and the passage: bare rock
			c.a = 1.0 - 0.3 * smoothstep(0.0, 0.1, rel) * (1.0 - smoothstep(0.1, 0.4, rel))
			st.set_color(c)
			st.set_uv(Vector2(v.x * 0.25, h * 0.25))
			st.add_vertex(Vector3(v.x, h, v.y))
	for i in range(ns - 1):
		for j in range(nq - 1):
			var a := i * nq + j
			st.add_index(a)
			st.add_index(a + nq)
			st.add_index(a + 1)
			st.add_index(a + 1)
			st.add_index(a + nq)
			st.add_index(a + nq + 1)
	st.generate_normals()
	var mesh := st.commit()
	mesh_mi = MeshInstance3D.new()
	mesh_mi.name = "k6_boden"
	mesh_mi.mesh = mesh
	var mt := Schlucht.fels_material(false)
	mesh_mi.material_override = mt
	mesh_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF if lite else GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	holder.add_child(mesh_mi)
	if m != null and m.has_method("tmat_fixed"):              # MoveEye's thermal picture: rock and meadow at about 12 °C
		_twin = MeshInstance3D.new()
		_twin.mesh = mesh
		_twin.material_override = m.tmat_fixed(12.0)
		_twin.layers = 2
		_twin.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		holder.add_child(_twin)
	_ausschneiden()
	_steine_weg()
	ecken = ns * nq
	bau_ms = Time.get_ticks_msec() - t0


func _ausschneiden() -> void:
	"""the ground of the Bergtal is not drawn where the valley lies inside its map (x > -1024): oriented boxes along the path"""
	var clips: Array = []
	if bt.orte != null and bt.orte.get("_clips") is Array:
		clips = (bt.orte._clips as Array).duplicate()
	for seg in D.TAL_SCHNITT:
		var a := Vector2(float(seg[0]), float(seg[1]))
		var b := Vector2(float(seg[2]), float(seg[3]))
		var d := b - a
		clips.append([(a + b) * 0.5, Vector2(d.length() * 0.5, float(seg[4])), atan2(d.y, d.x), -10000.0, 10000.0])
	for cell in bt._chunk_mi:
		for mi in bt._chunk_mi[cell]:
			if is_instance_valid(mi):
				_mat_alt[mi] = (mi as MeshInstance3D).material_override
	bt.clip_ground(clips)


func _steine_weg() -> void:
	"""rocks, grass, trees of the valley inside the band would float or stick out: hidden until the end"""
	var inv: Transform3D = bt.tal.global_transform.affine_inverse()
	for mmi in bt.tal.find_children("*", "MultiMeshInstance3D", true, false):
		var mm: MultiMesh = (mmi as MultiMeshInstance3D).multimesh
		if mm == null or mm.transform_format != MultiMesh.TRANSFORM_3D:
			continue
		var xf: Transform3D = inv * (mmi as Node3D).global_transform
		var n := mm.visible_instance_count if mm.visible_instance_count >= 0 else mm.instance_count
		for i in range(n):
			var it := mm.get_instance_transform(i)
			var p := xf * it.origin
			if p.x < -836.0 and p.x > -887.0 and p.z > 480.0 and p.z < 502.0 and drin(Vector2(p.x, p.z)):
				_mm_alt.append([mm, i, it])
				mm.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3.ONE * 0.0001), it.origin))


func aufraeumen() -> void:
	if welt != null and is_instance_valid(welt):
		welt.aufraeumen()
	welt = null
	for mi in _mat_alt:
		if is_instance_valid(mi):
			(mi as MeshInstance3D).material_override = _mat_alt[mi]
	_mat_alt.clear()
	for e in _mm_alt:
		if is_instance_valid(e[0]):
			(e[0] as MultiMesh).set_instance_transform(int(e[1]), e[2])
	_mm_alt.clear()
	for n in [mesh_mi, _twin]:
		if n != null and is_instance_valid(n):
			n.queue_free()
	mesh_mi = null
	_twin = null


func info() -> Dictionary:
	return {"echt": echt != null, "welt": welt.info() if welt != null and is_instance_valid(welt) else {}, "laenge": snappedf(laenge(), 0.1), "ecken": ecken, "bau_ms": bau_ms, "versteckt": _mm_alt.size()}
