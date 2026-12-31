extends RefCounted
## Kopf bewegen in «Bauen» (Gehäuse v6; real-sim-werkstatt-kopf, Besitzer 13.12.2026: «den Kopf bewegen können … über zwei
## Schieber jeweils die Stellungen der Servos einstellen … dann sollen sich die Teile, die daran hängen, bewegen»).
##   · Schieber «Schwenken» (Pan) und «Neigen» (Tilt) unter «Ansicht». Schwenken dreht alle Teile der Gruppe «pan» (Drehteller,
##     Bügel, Hörner, Lager) und «tilt» um die senkrechte Achse des Pan-Servos; Neigen dreht die Gruppe «tilt» (Kopf, Seitendeckel,
##     Lampenhalter, Kamera, Wärmebild, Lampen, Kipp-Servo …) um die Kippachse (Lager / Stift / Rohr) – verschachtelt wie echt.
##     Die Achsen kommen aus dem Modell (gehaeuse_v6_beta_modell.json: Ursprung = Kippachse; Mitte der Kugeln = Pan-Achse, Mitte
##     von Lager 61800 / 685 / Stift / Rohr = Kippachse). Gruppen wie werkzeuge/gehaeuse_v6_beta.py («gruppe» base / pan / tilt).
##   · Bereich: Neigen ±70° (wie eingebaut, v6_entwurf.py TILT_RANGE); Schwenken ±90° (MG90S 180°), mit verbundenem MoveEye nach
##     dessen Servo («pan_range» im Zustand, z. B. FT90M 280° = ±140°). Vorzeichen wie im Simulator: + = rechts / nach oben.
##     3.101.0: ohne MoveEye nach dem Servo-Typ des Simulators (servo_typ.gd, Kamerabild → Kopf (Servos) → Servo-Typ).
##   · «Grundstellung» = Transportstellung (0° / 0°, so passt die Transport-Haube).
##   · Rot bei Anstossen: Punkte auf der Oberfläche (alle ~1,5 mm) des einen Teils, die im Körper des anderen stecken (Strahl-Zählung
##     in Säulen alle ≤ 2 mm, mindestens 0,5 mm tief, auch seitlich), in beiden Richtungen; ab 4 Punkten gilt ein Paar als
##     «stösst an» und beide Teile leuchten rot (material_overlay). Geprüft werden nur sichtbare Teile: Kopfteile gegen Bügel /
##     Drehteller und gegen das feste Gehäuse (Deckel, Unterteil, Haube, Stopfen, Halter), Bügel / Drehteller gegen das feste Gehäuse.
## /control {"action": "werkstatt", "do": "kopf", "pan": …, "tilt": …} · {"do": "kopf_grund"}

const T = preload("res://scripts/i18n.gd")
const UI = preload("res://scripts/ui_style.gd")
const WK = preload("res://scripts/werkstatt_klappen.gd")   # Sim 3.105.0: «Kopf bewegen» einklappbar wie MoveEye 4.96.0

const TILT_MAX := 70.0             # ± degrees, as built (v6_entwurf.py TILT_RANGE, check6.py)
const PAN_STD := 180.0             # MG90S: the whole range when no MoveEye tells another one
const ServoTyp = preload("res://scripts/servo_typ.gd")   # 3.101.0: Servo-Typ pro Achse
const TILT_TEILE := ["head", "side", "holder", "lhdeckel", "diff"]
const PAN_TEILE := ["turntable", "yoke", "arm2"]
const FEST_TEILE := ["lid", "tub", "haube", "stopfen", "regenhaube", "u_teil", "gummiband", "halter_hinten", "halter"]   # real-v7-beta2: Regenhaube
const TOL := 0.0005                # 0.5 mm: only deeper counts (generous: the hood has 0.8 mm air in the transport position)
const N_MIN := 4                   # points per pair before it counts
const ABSTAND := 0.0015            # 1.5 mm between the surface points
const BUCKET := 0.01               # 1 cm: buckets of the surface points
const SEITE := [Vector2(TOL, 0), Vector2(-TOL, 0), Vector2(0, TOL), Vector2(0, -TOL)]

var v6                             # werkstatt_v6.gd
var pan := 0.0
var tilt := 0.0
var hits := {}                     # id -> true (red)
var pairs: Array = []              # [[id_a, id_b], …] that touch
var pan_c := Vector3.ZERO          # a point on the pan axis (vertical)
var tilt_c := Vector3(0, 0.005, 0) # a point on the tilt axis (along X)
var ms_last := 0.0                 # how long the last check took (ms)
var _ui := {}
var _cache := {}                   # id -> {pts, grid, aabb}
var _dirty := false
var _wait := 0.0
var _red: StandardMaterial3D = null
var _geo := {}                     # id -> the triangles from the GLB (rest position; read on the CPU, also headless)
var _task := -1                    # WorkerThreadPool task of a running check
var _task_job := {}
var _sig := ""                     # what the last check saw (pose, visible parts, explosion)


func _init(p_v6) -> void:
	v6 = p_v6


func pan_half() -> float:
	"""half of the pan range: ±90° (MG90S), with a connected MoveEye its servo («pan_range», e.g. FT90M 280° = ±140°);
	3.101.0: without MoveEye the Servo-Typ of the simulator (servo_typ.gd: FT90M = ±140°)"""
	var m = v6.w.main if v6 != null and v6.w != null else null
	return clampf(ServoTyp.half(m, "pan"), 10.0, 180.0)


func tilt_max() -> float:
	"""± degrees of tilting: as built (±70°), at most half of the tilt servo (3.101.0, Servo-Typ «eigener» under 140°)"""
	var m = v6.w.main if v6 != null and v6.w != null else null
	return minf(TILT_MAX, ServoTyp.half(m, "tilt"))


func from_mw() -> bool:
	var m = v6.w.main if v6 != null and v6.w != null else null
	return ServoTyp.from_mw(m)


func servo_src() -> String:
	"""where the range comes from (the line under the sliders)"""
	if from_mw():
		return T.t("Servo von MoveEye")
	var m = v6.w.main if v6 != null and v6.w != null else null
	var t: String = ServoTyp.own(m)["pan_servo_type"]
	if t == "std":
		return T.t("Standard MG90S – mit MoveEye verbunden gilt dessen Servo")
	return T.t("Servo-Typ «%s» (Einstellungen) – mit MoveEye verbunden gilt dessen Servo") % ("FeeTech FT90M 280°" if t == "ft90m" else T.t("eigener Servo"))


# ---- the panel ---------------------------------------------------------------------------------------------------------
func build_ui(v: VBoxContainer) -> void:
	_ui = {}
	pan = 0.0
	tilt = 0.0
	hits = {}
	pairs = []
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 4)
	v.add_child(box)
	_ui["box"] = box
	# Sim 3.105.0 / MoveEye 4.96.0 (Besitzer 15.12.2026 «/build einklappbar, beim ersten Aufruf alles zu»): «Kopf bewegen» ist eine Klappe
	# (id «v6-kopf» wie MoveEye, gemerkt wie die anderen der Werkstatt); Schieber, Grundstellung und Hinweise darin
	var fb := WK.fold(box, "v6-kopf", T.t("Kopf bewegen"), false)
	for k in ["pan", "tilt"]:
		var r := HBoxContainer.new()
		fb.add_child(r)
		var l := Label.new()
		l.text = T.t("Schwenken") if k == "pan" else T.t("Neigen")
		l.custom_minimum_size = Vector2(92, 0)
		r.add_child(l)
		var sl := HSlider.new()
		sl.step = 1.0
		sl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		sl.tooltip_text = T.t("Schwenk-Servo (Pan): + = nach rechts") if k == "pan" else T.t("Kipp-Servo (Tilt): + = nach oben")
		var kk: String = k
		sl.value_changed.connect(func(val: float):
			if kk == "pan":
				set_pose(val, tilt, false)
			else:
				set_pose(pan, val, false))
		r.add_child(sl)
		var vl := Label.new()
		vl.custom_minimum_size = Vector2(48, 0)
		vl.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		r.add_child(vl)
		_ui["sl_" + k] = sl
		_ui["val_" + k] = vl
	var gb := Button.new()
	gb.text = "⟲ " + T.t("Grundstellung")
	gb.tooltip_text = T.t("Kopf zurück in die Transportstellung (0° / 0°)")
	gb.pressed.connect(grund)
	fb.add_child(gb)
	_ui["grund"] = gb
	var rl := UI.small("")
	rl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	fb.add_child(rl)
	_ui["range"] = rl
	var st := UI.small("")
	st.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	fb.add_child(st)
	_ui["status"] = st
	box.visible = v6.on
	_ranges()
	_show()


func _ranges() -> void:
	if not _ui.has("sl_pan") or not is_instance_valid(_ui["sl_pan"]):
		return
	var h := pan_half()
	var sp: HSlider = _ui["sl_pan"]
	sp.min_value = -h
	sp.max_value = h
	var stl: HSlider = _ui["sl_tilt"]
	stl.min_value = -tilt_max()
	stl.max_value = tilt_max()
	(_ui["range"] as Label).text = T.t("Schwenken ±%d° (%s) · Neigen ±%d° (wie eingebaut)") % [roundi(h), servo_src(), roundi(tilt_max())]


func visible(on: bool) -> void:
	if _ui.has("box") and is_instance_valid(_ui["box"]):
		(_ui["box"] as Control).visible = on


func _show() -> void:
	"""the sliders, the values and the state of the collision check"""
	if not _ui.has("sl_pan") or not is_instance_valid(_ui["sl_pan"]):
		return
	(_ui["sl_pan"] as HSlider).set_value_no_signal(pan)
	(_ui["sl_tilt"] as HSlider).set_value_no_signal(tilt)
	(_ui["val_pan"] as Label).text = "%+d°" % roundi(pan)
	(_ui["val_tilt"] as Label).text = "%+d°" % roundi(tilt)
	var dis: bool = v6.solo != ""
	for k in ["sl_pan", "sl_tilt"]:
		(_ui[k] as HSlider).editable = not dis
	(_ui["grund"] as Button).disabled = dis or (pan == 0.0 and tilt == 0.0)
	var st: Label = _ui["status"]
	if pairs.is_empty():
		st.text = "✓ " + T.t("Nichts stösst an")
		st.add_theme_color_override("font_color", UI.MUT)
	else:
		var nm := []
		for p in pairs:
			if nm.size() == 3:
				nm.append("+%d" % (pairs.size() - 3))
				break
			nm.append("%s ↔ %s" % [kurz(str(p[0])), kurz(str(p[1]))])
		st.text = "⚠ " + T.t("Stösst an (rot)") + ": " + " · ".join(nm)
		st.add_theme_color_override("font_color", UI.RED)


func kurz(id: String) -> String:
	"""the short name of a part: number and name without the explanation in brackets («06 Kopf 66 × 64»)"""
	var n: String = v6.pname(id)
	var i := n.find(" (")
	return n.substr(0, i) if i > 0 else n


# ---- the pose -------------------------------------------------------------------------------------------------------------
func set_pose(p: float, t: float, now := true) -> void:
	"""now = check the collision at once (commands, tests); else a little later (a slider that is being dragged)"""
	var h := pan_half()
	pan = clampf(roundf(p * 10.0) / 10.0, -h, h)
	tilt = clampf(roundf(t * 10.0) / 10.0, -tilt_max(), tilt_max())
	v6.w._paint()
	if now:
		check()
	else:
		_dirty = true
		_wait = 0.12
	_show()


func grund() -> void:
	set_pose(0.0, 0.0)


func model_ready() -> void:
	"""the axes from the model data («mitte» in gehaeuse_v6_beta_modell.json): the balls = pan axis, the bearings 61800 / 685,
	the pin and the tube = tilt axis"""
	var E: Dictionary = v6.E
	if E.has("balls"):
		var c := _mitte("balls")
		pan_c = Vector3(c.x, 0.0, c.z)
	var n := 0
	var sy := 0.0
	var sz := 0.0
	for id in ["bearing", "bearing2", "pin", "tube"]:
		if E.has(id):
			var c2 := _mitte(id)
			sy += c2.y
			sz += c2.z
			n += 1
	if n > 0:
		tilt_c = Vector3(0.0, sy / n, sz / n)
	_ranges()


func _mitte(id: String) -> Vector3:
	var m: Array = (v6.E[id] as Dictionary).get("mitte", [0, 0, 0])
	return Vector3(float(m[0]), float(m[1]), float(m[2]))


func pan_xf() -> Transform3D:
	"""die Drehung des Drehtellers (für die Kabel am Kopf, gehaeuse-5)"""
	var bp := Basis(Vector3.UP, deg_to_rad(-pan))
	return Transform3D(bp, pan_c - bp * pan_c)


func xf(id: String) -> Transform3D:
	"""the movement of a part: tilt inside pan (like the real head), the base stays"""
	var g := str((v6.E.get(id, {}) as Dictionary).get("gruppe", ""))
	if g != "pan" and g != "tilt":
		return Transform3D.IDENTITY
	var bp := Basis(Vector3.UP, deg_to_rad(-pan))
	var tp := Transform3D(bp, pan_c - bp * pan_c)
	if g == "pan":
		return tp
	var bt := Basis(Vector3.RIGHT, deg_to_rad(tilt))
	return tp * Transform3D(bt, tilt_c - bt * tilt_c)


func overlay(id: String, mi: MeshInstance3D) -> void:
	"""red over the parts that touch (Material-Überlagerung)"""
	if hits.has(id) and mi.visible:
		if _red == null:
			_red = StandardMaterial3D.new()
			_red.albedo_color = Color(1.0, 0.12, 0.1, 0.62)
			_red.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
			_red.emission_enabled = true
			_red.emission = Color(1.0, 0.1, 0.05)
			_red.emission_energy_multiplier = 0.8
			_red.cull_mode = BaseMaterial3D.CULL_DISABLED
		mi.material_overlay = _red
	else:
		mi.material_overlay = null


# ---- the collision check ----------------------------------------------------------------------------------------------------
func _signature() -> String:
	var vis := []
	for id in v6.P:
		if (v6.P[id]["mi"] as MeshInstance3D).visible:
			vis.append(id)
	return "%s|%s|%s|%s|%s" % [pan, tilt, v6.w.explode, v6.solo, ",".join(vis)]


func after_paint() -> void:
	"""a hood, the explosion or the visible parts changed: check again (a moment later)"""
	if _ui.is_empty() or v6.P.is_empty():
		return
	if _signature() != _sig and not _dirty:
		_dirty = true
		_wait = 0.05


func _job() -> Dictionary:
	"""what to check now: the pairs of visible parts and where each part is (a copy: the check may run in a thread)"""
	var P: Dictionary = v6.P
	var job := {"todo": [], "xf": {}, "sig": _signature()}
	if v6.solo != "" or P.is_empty():
		return job
	var vis := func(id: String) -> bool:
		return P.has(id) and (P[id]["mi"] as MeshInstance3D).visible
	var tl := TILT_TEILE.filter(vis)
	var pl := PAN_TEILE.filter(vis)
	var fl := FEST_TEILE.filter(vis)
	for a in tl:
		for b in pl + fl:
			job["todo"].append([a, b])
	for a in pl:
		for b in fl:
			job["todo"].append([a, b])
	for id in tl + pl + fl:
		job["xf"][id] = _move(id)
	_load_geo()                                            # main thread: the GLB is read once, here
	return job


func _run(job: Dictionary) -> void:
	var t0 := Time.get_ticks_usec()
	var out := []
	for pr in job["todo"]:
		if touch(str(pr[0]), str(pr[1]), job["xf"]):
			out.append(pr)
	job["pairs"] = out
	job["ms"] = (Time.get_ticks_usec() - t0) / 1000.0


func _apply(job: Dictionary) -> void:
	var old := hits
	hits = {}
	pairs = job.get("pairs", [])
	for pr in pairs:
		hits[pr[0]] = true
		hits[pr[1]] = true
	ms_last = float(job.get("ms", 0.0))
	if hits != old:
		for id in v6.P:
			overlay(id, v6.P[id]["mi"])


func check() -> void:
	"""check at once (commands, tests, hood on / off)"""
	_finish()
	_dirty = false
	var job := _job()
	_sig = job["sig"]
	_run(job)
	_apply(job)


func poll(dt: float) -> void:
	"""while the sliders move: the check runs in a thread (the picture stays smooth), then the parts turn red"""
	if _task >= 0:
		if not WorkerThreadPool.is_task_completed(_task):
			return
		_finish()
		_show()
	if not _dirty:
		return
	_wait -= dt
	if _wait > 0.0:
		return
	_dirty = false
	var job := _job()
	_sig = job["sig"]
	_task_job = job
	_task = WorkerThreadPool.add_task(_run.bind(job), false, "werkstatt_kopf")


func _finish() -> void:
	if _task < 0:
		return
	WorkerThreadPool.wait_for_task_completion(_task)
	_task = -1
	if str(_task_job.get("sig", "")) == _signature():   # still the same pose: show it (else the next check comes)
		_apply(_task_job)
	else:
		_dirty = true
		_wait = 0.0
	_task_job = {}


func _move(id: String) -> Transform3D:
	"""rest position -> where the part is now (movement + explosion)"""
	var p: Dictionary = v6.P[id]
	return (p["mi"] as MeshInstance3D).transform * (p.get("t0", Transform3D.IDENTITY) as Transform3D).affine_inverse()


func touch(a: String, b: String, xf: Dictionary = {}) -> bool:
	var A := _data(a)
	var B := _data(b)
	if A.is_empty() or B.is_empty():
		return false
	var ta: Transform3D = xf[a] if xf.has(a) else _move(a)
	var tb: Transform3D = xf[b] if xf.has(b) else _move(b)
	var ba: AABB = ta * (A["aabb"] as AABB)
	var bb: AABB = tb * (B["aabb"] as AABB)
	if not ba.intersects(bb):
		return false
	var box := ba.intersection(bb).grow(0.001)
	var n := _count(A, ta, B, tb, box, N_MIN)
	if n >= N_MIN:
		return true
	return n + _count(B, tb, A, ta, box, N_MIN - n) >= N_MIN


func _count(S: Dictionary, ts: Transform3D, D: Dictionary, td: Transform3D, box: AABB, need: int) -> int:
	"""how many surface points of S (in the box) are inside the body of D"""
	var inv := ts.affine_inverse()
	var lb: AABB = inv * box
	var m := td.affine_inverse() * ts
	var bk: Dictionary = S["pts"]
	var lo := Vector3i((lb.position / BUCKET).floor())
	var hi := Vector3i((lb.end / BUCKET).floor())
	var n := 0
	for ix in range(lo.x, hi.x + 1):
		for iy in range(lo.y, hi.y + 1):
			for iz in range(lo.z, hi.z + 1):
				var arr = bk.get(Vector3i(ix, iy, iz))
				if arr == null:
					continue
				for p in (arr as PackedVector3Array):
					if not lb.has_point(p):
						continue
					if _solid(D, m * p):
						n += 1
						if n >= need:
							return n
	return n


func _solid(D: Dictionary, q: Vector3) -> bool:
	"""q (local of D) is in its body, at least TOL deep (up / down and sideways)"""
	if not _inside(D, q.x, q.z, q.y, true):
		return false
	for o in SEITE:
		if not _inside(D, q.x + o.x, q.z + o.y, q.y, false):
			return false
	return true


func _inside(D: Dictionary, x: float, z: float, y: float, deep: bool) -> bool:
	var c: float = D["cell"]
	var i := int(floor((x - float(D["x0"])) / c))
	var j := int(floor((z - float(D["z0"])) / c))
	if i < 0 or j < 0 or i >= int(D["nx"]) or j >= int(D["nz"]):
		return false
	var col = (D["grid"] as Dictionary).get(i * int(D["nz"]) + j)
	if col == null:
		return false
	var above := 0
	for cy in (col as PackedFloat32Array):
		if deep and absf(cy - y) < TOL:
			return false
		if cy > y:
			above += 1
	return above % 2 == 1


func _data(id: String) -> Dictionary:
	"""once per part: the surface points (in buckets) and the columns of the body (heights where a vertical ray crosses it)"""
	if _cache.has(id):
		return _cache[id]
	_load_geo()
	var fs: PackedVector3Array = _geo.get(id, PackedVector3Array())
	if fs.size() < 3:
		_cache[id] = {}
		return {}
	var ab := AABB(fs[0], Vector3.ZERO)
	for q in fs:
		ab = ab.expand(q)
	var d := {"aabb": ab}
	var c := clampf(maxf(ab.size.x, ab.size.z) / 200.0, 0.0005, 0.002)
	var nx := int(ceil(ab.size.x / c)) + 1
	var nz := int(ceil(ab.size.z / c)) + 1
	var x0 := ab.position.x - c * 0.37      # odd offsets: column centres seldom hit an edge exactly
	var z0 := ab.position.z - c * 0.41
	var cols := {}
	var bk := {}
	for f in range(0, fs.size(), 3):
		var a := fs[f]
		var b := fs[f + 1]
		var e := fs[f + 2]
		# columns: the heights where a vertical ray through a column centre crosses this triangle
		var den := (b.z - e.z) * (a.x - e.x) + (e.x - b.x) * (a.z - e.z)
		if absf(den) > 1e-14:
			var i0 := maxi(0, int(floor((minf(a.x, minf(b.x, e.x)) - x0) / c - 0.5)))
			var i1 := mini(nx - 1, int(ceil((maxf(a.x, maxf(b.x, e.x)) - x0) / c - 0.5)))
			var j0 := maxi(0, int(floor((minf(a.z, minf(b.z, e.z)) - z0) / c - 0.5)))
			var j1 := mini(nz - 1, int(ceil((maxf(a.z, maxf(b.z, e.z)) - z0) / c - 0.5)))
			for i in range(i0, i1 + 1):
				var px := x0 + (i + 0.5) * c
				for j in range(j0, j1 + 1):
					var pz := z0 + (j + 0.5) * c
					var l1 := ((b.z - e.z) * (px - e.x) + (e.x - b.x) * (pz - e.z)) / den
					var l2 := ((e.z - a.z) * (px - e.x) + (a.x - e.x) * (pz - e.z)) / den
					var l3 := 1.0 - l1 - l2
					if l1 < 0.0 or l2 < 0.0 or l3 < 0.0:
						continue
					var key := i * nz + j
					if not cols.has(key):
						cols[key] = []
					(cols[key] as Array).append(l1 * a.y + l2 * b.y + l3 * e.y)
		# surface points: the corners and points spread over the triangle (about every ABSTAND)
		var ar := (b - a).cross(e - a).length() * 0.5
		var n := int(ceil(sqrt(ar / (ABSTAND * ABSTAND)) ))
		for u in range(0, n + 1):
			for vv in range(0, n + 1 - u):
				var p := a + (b - a) * (float(u) / maxf(1.0, n)) + (e - a) * (float(vv) / maxf(1.0, n))
				var kk := Vector3i((p / BUCKET).floor())
				if not bk.has(kk):
					bk[kk] = []
				(bk[kk] as Array).append(p)
	var grid := {}
	for key in cols:
		var arr: Array = cols[key]
		arr.sort()
		grid[key] = PackedFloat32Array(arr)
	var pts := {}
	for kk in bk:
		pts[kk] = PackedVector3Array(bk[kk])
	d.merge({"grid": grid, "pts": pts, "cell": c, "nx": nx, "nz": nz, "x0": x0, "z0": z0})
	_cache[id] = d
	return d


func _load_geo() -> void:
	"""the triangles of the parts straight from the GLB (ImporterMesh keeps them on the CPU: the meshes of the 3D view may
	live only on the graphics card, and headless they have no data at all)"""
	if not _geo.is_empty():
		return
	_geo["-"] = PackedVector3Array()
	var doc := GLTFDocument.new()
	var st := GLTFState.new()
	if doc.append_from_file(v6.DIR + "gehaeuse_v6_beta.glb", st) != OK:
		return
	var nodes: Array = st.get_nodes()
	var meshes: Array = st.get_meshes()
	var want := {}
	for id in TILT_TEILE + PAN_TEILE + FEST_TEILE:
		want[id] = true
	for n in nodes:
		var gn: GLTFNode = n
		var id := str(gn.original_name if gn.original_name != "" else gn.resource_name)
		if not want.has(id) or gn.mesh < 0 or gn.mesh >= meshes.size():
			continue
		var xf := gn.xform
		var par := gn.parent
		while par >= 0 and par < nodes.size():
			xf = (nodes[par] as GLTFNode).xform * xf
			par = (nodes[par] as GLTFNode).parent
		var im: ImporterMesh = (meshes[gn.mesh] as GLTFMesh).mesh
		var out := PackedVector3Array()
		for si in im.get_surface_count():
			if im.get_surface_primitive_type(si) != Mesh.PRIMITIVE_TRIANGLES:
				continue
			var arr: Array = im.get_surface_arrays(si)
			var vx: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
			var ix = arr[Mesh.ARRAY_INDEX]
			if ix != null and (ix as PackedInt32Array).size() > 0:
				for k in (ix as PackedInt32Array):
					out.append(xf * vx[k])
			else:
				for q in vx:
					out.append(xf * q)
		_geo[id] = out


func closed() -> void:
	_finish()
	_ui = {}
	hits = {}
	pairs = []
	pan = 0.0
	tilt = 0.0
	_dirty = false


func info() -> Dictionary:
	var red := []
	for id in v6.P:
		var mi: MeshInstance3D = v6.P[id]["mi"]
		if mi.material_overlay != null and mi.visible:
			red.append(id)
	return {"pan": pan, "tilt": tilt, "pan_half": pan_half(), "tilt_max": tilt_max(), "from_mw": from_mw(),
			"pairs": pairs.duplicate(true), "red": red, "ms": snappedf(ms_last, 0.1),
			"pan_c": [pan_c.x, pan_c.y, pan_c.z], "tilt_c": [tilt_c.x, tilt_c.y, tilt_c.z],
			"shown": _ui.has("box") and is_instance_valid(_ui["box"]) and (_ui["box"] as Control).is_visible_in_tree(),
			"status": str((_ui["status"] as Label).text) if _ui.has("status") and is_instance_valid(_ui["status"]) else ""}
