extends RefCounted
## «Fahrwerk» des Movers (Wunsch des Besitzers 20.12.2026: geländegängig, Federung, Ballonreifen):
##   «raupen» = das Kettenfahrwerk wie bisher (main._build_chassis, unverändert); ab Werk «6rad» (Besitzer 20.12.2026)
##   «6rad»   = 6 Ballonreifen Ø 30 cm an Wippen wie beim Mars-Rover (Rocker-Bogie): je Seite eine Hauptwippe mit dem
##              Vorderrad und einem Drehpunkt am Rumpf, hinten daran ein Bogie mit Mittel- und Hinterrad; ein Differential
##              über dem Rumpf verbindet die beiden Hauptwippen (der Rumpf nimmt den Mittelwert ihrer Neigung).
## Nur sichtbar: die Räder folgen dem Boden (main.ground_y je Rad), Wippen und Rumpf stellen sich danach (Nick / Roll),
## leicht gefedert. Die Fahrlogik (main._drive: Tempo, Lenkung, Hindernisse) und die Kamerahöhe (main.mast_h über dem
## Boden) bleiben wie bisher; der Kopf neigt sich nicht mit. Lite (quality.gd): weniger Segmente und Stollen.

const R := 0.15                       # Radius der Ballonreifen (Ø 30 cm)
const W := 0.13                       # Breite der Reifen
const WX := 0.42                      # Abstand der Radmitte von der Mitte (Spur 0.84 m)
const RX := 0.33                      # die Wippen: zwischen Rumpf und Rädern
const ZF := -0.42                     # Vorderrad (vorne = -z)
const ZM := 0.0                       # Mittelrad
const ZR := 0.40                      # Hinterrad
const CLEAR := 0.20                   # Bodenfreiheit (Unterseite des Rumpfs über ebenem Boden)
const BODY_H := 0.15                  # Höhe des Rumpfs
const PIV := Vector2(-0.04, 0.29)     # Drehpunkt der Hauptwippe (z, Höhe über ebenem Boden)
const BOG := Vector2(0.20, 0.22)      # Drehpunkt des Bogies (z, Höhe über ebenem Boden)

var main
var root: Node3D                      # unter main.chassis, sichtbar bei «6rad»
var body: Node3D
var diff_bar: Node3D
var sides := []                       # je Seite: {sx, wheels: [{node, spin}], rocker: [Node3D …], bogie: Node3D, spring}
var lite_built := false
var pitch := 0.0                      # Zustand des Rumpfs (gefedert): Nicken, Rollen, Höhe
var roll := 0.0
var heave := CLEAR
var _vp := 0.0
var _vr := 0.0
var _vh := 0.0
var _last_pos := Vector3.INF
var _last_yaw := 0.0
var dist := [0.0, 0.0]                # zurückgelegter Weg links / rechts (Räder drehen sich danach)
var last := {}                        # für Tests: Radhöhen, Wippenwinkel, Rumpf


func _init(m) -> void:
	main = m


static func optionen() -> Array:
	return [["raupen", "Raupen (wie bisher)"], ["6rad", "6 Räder mit Wippen (geländegängig)"]]


func build() -> void:
	"""das 6-Rad-Fahrwerk bauen (einmal; bei einem Wechsel nach / von Lite neu)"""
	if root != null and is_instance_valid(root):
		root.queue_free()
	sides.clear()
	var lite: bool = main.Quality.lite()
	lite_built = lite
	root = Node3D.new()
	root.name = "Fahrwerk6"
	main.chassis.add_child(root)
	var dark: Material = main.mat(Color(0.25, 0.27, 0.22))       # wie der Rumpf der Raupen-Variante
	var metal: Material = main.mat(Color(0.45, 0.45, 0.47))
	var tire: Material = main.mat(Color(0.08, 0.08, 0.08))
	var orange: Material = main.mat(Color(0.9, 0.55, 0.1))
	var spring_m: Material = main.mat(Color(0.85, 0.75, 0.15))
	# Rumpf: Unterseite glatt, vorne und hinten abgeschrägt (fährt auf eine Stufe auf, statt anzustossen)
	body = Node3D.new()
	root.add_child(body)
	main.add_mesh(body, _hull_mesh(), Vector3.ZERO, dark, "caravan")
	main.add_mesh(body, main.box(0.3, 0.05, 0.06), Vector3(0, 0.155, -0.33), orange, "tent")      # vorne: oranger Balken wie bisher
	diff_bar = Node3D.new()                                         # das Differential oben auf dem Rumpf
	diff_bar.position = Vector3(0, BODY_H + 0.03, 0.12)
	body.add_child(diff_bar)
	main.add_mesh(diff_bar, main.box(0.70, 0.03, 0.04), Vector3.ZERO, metal, "stone")
	main.add_mesh(diff_bar, main.box(0.06, 0.05, 0.06), Vector3(0, -0.02, 0), metal, "stone")
	var tm := _tire_mesh(lite)
	var hub := CylinderMesh.new()
	hub.top_radius = 0.06
	hub.bottom_radius = 0.06
	hub.height = W + 0.01
	hub.radial_segments = 8 if lite else 14
	hub.rings = 1
	var lug: Mesh = main.box(W * 0.8, 0.018, 0.026)
	var n_lug := 10 if lite else 18
	for sx in [-1.0, 1.0]:
		var s := {"sx": sx, "wheels": [], "links": [], "spring": null, "diff": null}
		for z in [ZF, ZM, ZR]:
			var wn := Node3D.new()
			wn.position = Vector3(sx * WX, R, z)
			root.add_child(wn)
			var spin := Node3D.new()
			wn.add_child(spin)
			main.add_mesh(spin, tm, Vector3.ZERO, tire, "stone", Vector3(0, 0, PI / 2))
			main.add_mesh(spin, hub, Vector3.ZERO, metal, "stone", Vector3(0, 0, PI / 2))
			for k in range(n_lug):                                   # Profil: einfache Stollen
				var a := TAU * k / n_lug
				main.add_mesh(spin, lug, Vector3(0, cos(a) * (R - 0.01), sin(a) * (R - 0.01)), tire, "stone", Vector3(a, 0, 0))
			s["wheels"].append({"node": wn, "spin": spin})
		for i in range(5):                # Wippe vorne, Wippe hinten, Bogie vorne, Bogie hinten, Achse Bogie
			s["links"].append(_link(metal, 0.045))
		s["spring"] = _link(spring_m, 0.05)                           # Federbein: Rumpf -> Hauptwippe
		s["diff"] = _link(metal, 0.02)                                # Stange: Differential -> Hauptwippe
		sides.append(s)
	pitch = 0.0
	roll = 0.0
	heave = CLEAR
	_vp = 0.0
	_vr = 0.0
	_vh = 0.0
	_last_pos = Vector3.INF
	tick(0.0, true)


func _link(m: Material, t: float) -> Node3D:
	"""ein Stab von Punkt zu Punkt (Länge 1 entlang z, wird in _place gestreckt)"""
	var n := Node3D.new()
	root.add_child(n)
	main.add_mesh(n, main.box(t, t, 1.0), Vector3.ZERO, m, "stone")
	return n


func _place(n: Node3D, a: Vector3, b: Vector3) -> void:
	var d := b - a
	var L := d.length()
	if L < 0.001:
		n.visible = false
		return
	n.visible = true
	var up := Vector3.UP if absf(d.normalized().y) < 0.95 else Vector3.RIGHT
	n.transform = Transform3D(Basis.looking_at(d, up) * Basis.from_scale(Vector3(1, 1, L)), (a + b) / 2.0)


func _tire_mesh(lite: bool) -> Mesh:
	var t := TorusMesh.new()                    # Ballonreifen: dicker, runder Wulst
	t.outer_radius = R - 0.012
	t.inner_radius = R - 0.012 - W
	t.rings = 14 if lite else 28
	t.ring_segments = 8 if lite else 14
	return t


func _hull_mesh() -> Mesh:
	"""Rumpf als Prisma: Seitenprofil (z, Höhe) mit glatter Unterseite und Schrägen vorne / hinten, Breite 0.58 m"""
	var prof := [Vector2(-0.24, 0.0), Vector2(0.24, 0.0), Vector2(0.38, 0.09), Vector2(0.36, BODY_H),
			Vector2(-0.36, BODY_H), Vector2(-0.39, 0.09)]
	var hx := 0.29
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	st.set_smooth_group(-1)
	var n := prof.size()
	for i in range(1, n - 1):                    # die beiden Seiten (konvex: Fächer)
		for sx in [-1.0, 1.0]:
			var tri := [prof[0], prof[i], prof[i + 1]]
			if sx > 0:
				tri.reverse()
			for p in tri:
				st.add_vertex(Vector3(sx * hx, p.y, p.x))
	for i in range(n):                           # der Mantel
		var a: Vector2 = prof[i]
		var b: Vector2 = prof[(i + 1) % n]
		var q := [Vector3(-hx, a.y, a.x), Vector3(hx, a.y, a.x), Vector3(hx, b.y, b.x), Vector3(-hx, b.y, b.x)]
		for k in [0, 2, 1, 0, 3, 2]:
			st.add_vertex(q[k])
	st.generate_normals()
	var m := st.commit()
	return m


static func _rot(v: Vector2, a: float) -> Vector2:
	"""Drehung um die x-Achse wie Godot (v = (z, y)): (0,1,0) -> (0, cos, sin)"""
	return Vector2(v.y * sin(a) + v.x * cos(a), v.y * cos(a) - v.x * sin(a))


static func _ang(v: Vector2) -> float:
	"""der Winkel eines Vektors (z, y) im Sinne von _rot (Vektor (1, 0) = 0)"""
	return atan2(-v.y, v.x)


func _ground(sx: float, z: float) -> float:
	"""Bodenhöhe unter einem Rad, relativ zum Mover (rig)"""
	var rig: Node3D = main.rig
	var w: Vector3 = rig.global_transform * Vector3(sx * WX, 0, z)
	return float(main.ground_y(w.x, w.z)) - rig.global_position.y


func _side(sx: float) -> Dictionary:
	"""eine Seite des Rocker-Bogie: Radhöhen -> Bogie -> Hauptwippe -> Drehpunkt am Rumpf (alles in (z, Höhe))"""
	var aF := Vector2(ZF, _ground(sx, ZF) + R)
	var aM := Vector2(ZM, _ground(sx, ZM) + R)
	var aR := Vector2(ZR, _ground(sx, ZR) + R)
	var m_loc := Vector2(ZM - BOG.x, R - BOG.y)                       # Mittelrad vom Bogie-Drehpunkt aus (eben)
	var phi := _ang(aR - aM) - _ang(Vector2(ZR - ZM, 0.0))
	var bog := aM - _rot(m_loc, phi)
	var a_loc := Vector2(ZF - PIV.x, R - PIV.y)                       # Vorderrad und Bogie-Drehpunkt von der Wippe aus
	var b_loc := Vector2(BOG.x - PIV.x, BOG.y - PIV.y)
	var th := _ang(bog - aF) - _ang(b_loc - a_loc)
	var piv := aF - _rot(a_loc, th)
	return {"F": aF, "M": aM, "R": aR, "bog": bog, "phi": phi, "th": th, "piv": piv}


func tick(dt: float, snap := false) -> void:
	"""jedes Bild (main._process nach _drive): Räder auf den Boden, Wippen, Rumpf gefedert, Räder drehen"""
	if root == null or not is_instance_valid(root) or not root.is_visible_in_tree():
		_last_pos = Vector3.INF
		return
	if lite_built != bool(main.Quality.lite()):
		build()
		return
	var rig: Node3D = main.rig
	var s2 := [_side(-1.0), _side(1.0)]
	var L: Dictionary = s2[0]
	var Rr: Dictionary = s2[1]
	var t_pitch := (float(L["th"]) + float(Rr["th"])) / 2.0             # Differential: der Mittelwert der beiden Wippen
	var pl: Vector2 = L["piv"]
	var pr: Vector2 = Rr["piv"]
	var t_roll := atan2(pr.y - pl.y, 2.0 * RX)
	var t_heave := (pl.y + pr.y) / 2.0 - (PIV.y - CLEAR)
	if snap or dt <= 0.0 or dt > 0.5:
		pitch = t_pitch
		roll = t_roll
		heave = t_heave
		_vp = 0.0
		_vr = 0.0
		_vh = 0.0
	else:                                         # Federung: gedämpfte Feder (schwingt kurz nach, ω 16/s, ζ 0.55)
		var w := 16.0
		var z := 0.55
		var n := maxi(1, int(ceil(dt / 0.01)))
		var h := dt / n
		for _i in range(n):
			_vp += (w * w * (t_pitch - pitch) - 2.0 * z * w * _vp) * h
			pitch += _vp * h
			_vr += (w * w * (t_roll - roll) - 2.0 * z * w * _vr) * h
			roll += _vr * h
			_vh += (w * w * (t_heave - heave) - 2.0 * z * w * _vh) * h
			heave += _vh * h
	body.position = Vector3(0, heave, 0)
	body.rotation = Vector3(pitch, 0, roll)
	diff_bar.rotation = Vector3(0, (float(L["th"]) - float(Rr["th"])) * 0.5, 0)
	# Räder drehen nach dem Weg jeder Seite (vorwärts, rückwärts, an Ort drehen)
	var pos: Vector3 = rig.global_position
	var yaw: float = rig.rotation.y
	if _last_pos != Vector3.INF and pos.distance_to(_last_pos) < 3.0:
		var fwd := Vector3(-sin(yaw), 0, -cos(yaw))
		var dfw := (pos - _last_pos).dot(fwd)
		var dy := wrapf(yaw - _last_yaw, -PI, PI)
		dist[0] += dfw - dy * WX
		dist[1] += dfw + dy * WX
	_last_pos = pos
	_last_yaw = yaw
	for i in range(2):
		var s: Dictionary = sides[i]
		var d: Dictionary = s2[i]
		var sx: float = s["sx"]
		var ws: Array = s["wheels"]
		var pts := [d["F"], d["M"], d["R"]]
		for k in range(3):
			var p: Vector2 = pts[k]
			ws[k]["node"].position = Vector3(sx * WX, p.y, p.x)
			ws[k]["spin"].rotation.x = -float(dist[i]) / R
		var x := sx * RX
		var piv: Vector2 = d["piv"]
		var bog: Vector2 = d["bog"]
		var aF: Vector2 = d["F"]
		var aM: Vector2 = d["M"]
		var aR: Vector2 = d["R"]
		var P := Vector3(x, piv.y, piv.x)
		var lk: Array = s["links"]
		var knee := P + Vector3(0, 0.03, 0)
		_place(lk[0], knee, Vector3(x, aF.y, aF.x))                 # Hauptwippe vorne zum Vorderrad
		_place(lk[1], knee, Vector3(x, bog.y, bog.x))               # Hauptwippe hinten zum Bogie
		var bmid := Vector3(x, bog.y - 0.03, bog.x)
		_place(lk[2], bmid, Vector3(x, aM.y, aM.x))                 # Bogie zum Mittelrad
		_place(lk[3], bmid, Vector3(x, aR.y, aR.x))                 # Bogie zum Hinterrad
		_place(lk[4], Vector3(x, bog.y, bog.x), Vector3(x + sx * 0.0, bog.y - 0.035, bog.x))   # Bogie-Lager
		# Federbein: vom Rumpf (oben, über dem Drehpunkt hinten) zur Hauptwippe - wird kürzer / länger
		var top: Vector3 = body.transform * Vector3(sx * (RX - 0.04), BODY_H, 0.16)
		var on_rocker := P.lerp(Vector3(x, bog.y, bog.x), 0.45)
		_place(s["spring"], top, on_rocker)
		var dend: Vector3 = body.transform * diff_bar.transform * Vector3(sx * 0.35, 0, 0)
		_place(s["diff"], dend, on_rocker + Vector3(0, 0.02, 0))
	var foot: float = heave + BODY_H
	if absf(foot - float(main.mast_foot)) > 0.001:                  # die Stange steht oben auf dem Rumpf
		main.mast_foot = foot
		main.set_mast(main.mast_h)
	last = {"heights": [_ground(-1, ZF), _ground(-1, ZM), _ground(-1, ZR), _ground(1, ZF), _ground(1, ZM), _ground(1, ZR)],
			"wheel_y": [L["F"].y, L["M"].y, L["R"].y, Rr["F"].y, Rr["M"].y, Rr["R"].y],
			"th": [L["th"], Rr["th"]], "phi": [L["phi"], Rr["phi"]], "pitch": pitch, "roll": roll, "heave": heave,
			"t_pitch": t_pitch, "t_roll": t_roll}
