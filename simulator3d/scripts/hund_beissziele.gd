extends RefCounted
## Festbeissen: weitere Ziele (Besitzer 29.11.2026, Fragebogen 09:07) - nur Bauen und Rechnen, den Ablauf hat erkunden_hund.gd.
##   * Äste und Stöcke am Boden (überall beim Frei erkunden, auch im Bergtal): kurze trägt der Hund quer im Maul, lange
##     packt er an einem Ende und schleift sie hinter sich her (das andere Ende bleibt am Boden).
##   * Wanderstöcke (ein Paar liegt irgendwo in der Nähe): wie ein langer Ast - am Griff gepackt und geschleift.
##   * Der Rucksack am Boden (Camp, erkunden_camp.gd): am Tragegriff gepackt und geschleift; bleibt dort, wo er ihn lässt.
##   * Der Rucksack, den die Figur trägt: ein Riemen hängt unten am Rucksack; der Hund springt hoch, hängt sich daran und
##     zieht - die Person wird ein wenig mitgezogen (lehnt sich zurück, kleiner Schritt). Spielerisch, keine Verletzung.
##   * Der Jackenärmel: nur wenn die Person sitzt, sich duckt (kniet, bückt) oder kriecht - der Hund zerrt am Ärmelende.
## Ein Ziel in der Welt ist ein Node3D in der Gruppe «hund_greifbar» mit den Metas «beiss_art» (tragen | ziehen),
## «beiss_was» (Text für T.t()), «beiss_griff» (Punkt im Raum des Knotens) und «beiss_laenge» (m, beim Schleifen).

const Quality = preload("res://scripts/quality.gd")
const GRUPPE := "hund_greifbar"
const N_AESTE := 9                    # so viele Äste / Stöcke um den Startplatz (Lite: 5)
const LANG := 0.75                    # m: längere Äste werden geschleift, kürzere getragen
const RIEMEN_L := 0.3                 # m: der Riemen hängt so weit unter dem Rucksack


# ---- Äste, Stöcke, Wanderstöcke ---------------------------------------------------------------------------------------------
static func _mat(c: Color, rau := 0.85, metall := 0.0) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = c
	m.roughness = rau
	m.metallic = metall
	return m


static func _zyl(r0: float, r1: float, h: float, seg := 7) -> CylinderMesh:
	var c := CylinderMesh.new()
	c.top_radius = r1
	c.bottom_radius = r0
	c.height = h
	c.radial_segments = seg
	c.rings = 1
	return c


static func ast(laenge: float, dicke: float, rng: RandomNumberGenerator) -> Node3D:
	"""ein Ast entlang +x (Mitte im Ursprung, liegt mit der Unterseite auf y = 0): zwei, drei leicht geknickte Stücke,
	Rinde dunkler / heller, ein, zwei Seitenzweige, das dicke Ende links (-x)"""
	var n := Node3D.new()
	n.name = "ast"
	var rinde := Color(0.33, 0.24, 0.16).lerp(Color(0.48, 0.4, 0.3), rng.randf())
	var mt := _mat(rinde)
	var teile := 3 if laenge > 0.6 else 2
	var x := -laenge * 0.5
	var r := dicke
	var knick := 0.0
	var y := dicke
	for i in range(teile):
		var l := laenge / float(teile)
		var r2 := r * 0.78
		var mi := MeshInstance3D.new()
		mi.mesh = _zyl(r, r2, l + r * 0.6)
		mi.material_override = mt
		var mitte := Vector3(x + cos(knick) * l * 0.5, y, sin(knick) * l * 0.5)
		mi.position = mitte
		mi.rotation = Vector3(0, -knick, -PI / 2.0)
		n.add_child(mi)
		if i > 0 and rng.randf() < 0.7 and not Quality.lite():          # ein Seitenzweig an der Knickstelle
			var zl := l * rng.randf_range(0.35, 0.6)
			var zw := MeshInstance3D.new()
			zw.mesh = _zyl(r * 0.55, r * 0.3, zl, 5)
			zw.material_override = mt
			var s := 1.0 if rng.randf() < 0.5 else -1.0
			var w := knick + s * rng.randf_range(0.5, 0.9)
			zw.position = Vector3(x + cos(w) * zl * 0.5, y * 0.9, sin(w) * zl * 0.5)
			zw.rotation = Vector3(0, -w, -PI / 2.0)
			n.add_child(zw)
		x += cos(knick) * l
		knick += rng.randf_range(-0.25, 0.25)
		r = r2
	var stumpf := MeshInstance3D.new()                                   # die helle Bruchstelle am dicken Ende
	var sm := SphereMesh.new()
	sm.radius = dicke * 1.02
	sm.height = dicke * 0.6
	sm.radial_segments = 7
	sm.rings = 2
	stumpf.mesh = sm
	stumpf.material_override = _mat(Color(0.72, 0.6, 0.42))
	stumpf.position = Vector3(-laenge * 0.5, dicke, 0)
	stumpf.rotation = Vector3(0, 0, PI / 2.0)
	n.add_child(stumpf)
	for c in n.get_children():
		(c as GeometryInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	var tragen := laenge <= LANG
	n.set_meta("beiss_art", "tragen" if tragen else "ziehen")
	n.set_meta("beiss_was", "Stock" if tragen else "Ast")
	n.set_meta("beiss_griff", Vector3(0.0 if tragen else -laenge * 0.5 + 0.06, dicke, 0))
	n.set_meta("beiss_laenge", laenge)
	n.set_meta("beiss_dicke", dicke)
	n.add_to_group(GRUPPE)
	return n


static func wanderstock() -> Node3D:
	"""ein Wanderstock entlang +x: Griff (schwarz, Kork) mit Schlaufe links, drei Rohre (Alu, das untere dünner), Teller
	und Spitze rechts - 1.15 m"""
	var n := Node3D.new()
	n.name = "wanderstock"
	var l := 1.15
	var alu := _mat(Color(0.62, 0.66, 0.72), 0.35, 0.7)
	var blau := _mat(Color(0.16, 0.32, 0.62), 0.4, 0.5)
	var teile := [[-0.575, -0.43, 0.017, _mat(Color(0.08, 0.08, 0.09), 0.9)], [-0.43, -0.37, 0.013, _mat(Color(0.62, 0.48, 0.3), 0.95)],
			[-0.37, 0.0, 0.009, blau], [0.0, 0.42, 0.0075, alu], [0.42, 0.56, 0.006, alu], [0.56, 0.575, 0.003, _mat(Color(0.2, 0.2, 0.22), 0.3, 0.9)]]
	for t in teile:
		var mi := MeshInstance3D.new()
		mi.mesh = _zyl(float(t[2]), float(t[2]), float(t[1]) - float(t[0]), 8)
		mi.material_override = t[3]
		mi.position = Vector3((float(t[0]) + float(t[1])) * 0.5, 0.018, 0)
		mi.rotation = Vector3(0, 0, -PI / 2.0)
		n.add_child(mi)
	var teller := MeshInstance3D.new()
	teller.mesh = _zyl(0.03, 0.03, 0.006, 10)
	teller.material_override = _mat(Color(0.1, 0.1, 0.1), 0.8)
	teller.position = Vector3(0.5, 0.018, 0)
	teller.rotation = Vector3(0, 0, -PI / 2.0)
	n.add_child(teller)
	var schlaufe := MeshInstance3D.new()
	var tm := TorusMesh.new()
	tm.inner_radius = 0.035
	tm.outer_radius = 0.045
	tm.rings = 10
	tm.ring_segments = 4
	schlaufe.mesh = tm
	schlaufe.material_override = _mat(Color(0.12, 0.14, 0.2), 0.9)
	schlaufe.position = Vector3(-0.6, 0.008, 0.02)
	schlaufe.scale = Vector3(1.0, 0.3, 1.4)
	n.add_child(schlaufe)
	n.set_meta("beiss_art", "ziehen")
	n.set_meta("beiss_was", "Wanderstock")
	n.set_meta("beiss_griff", Vector3(-0.5, 0.018, 0))
	n.set_meta("beiss_laenge", l)
	n.set_meta("beiss_dicke", 0.018)
	n.add_to_group(GRUPPE)
	return n


static func streuen(main, um: Vector3, holder: Node3D, seed_: int) -> Array:
	"""Äste, Stöcke und ein Paar Wanderstöcke um den Punkt um (3 … 22 m), nicht in Hindernissen oder im Wasser"""
	var rng := RandomNumberGenerator.new()
	rng.seed = seed_
	var out := []
	var n := N_AESTE if not Quality.lite() else 5
	for i in range(n + 2):
		var node: Node3D
		if i >= n:
			node = wanderstock()
		else:
			var lang := rng.randf() < 0.45
			node = ast(rng.randf_range(0.85, 1.4) if lang else rng.randf_range(0.32, 0.65), rng.randf_range(0.022, 0.035) if lang else rng.randf_range(0.011, 0.02), rng)
		var w := rng.randf() * TAU
		var r := rng.randf_range(3.0, 22.0) if i < n else 4.5
		var p := um + Vector3(cos(w) * r, 0, sin(w) * r)
		if i == n + 1 and not out.is_empty():
			p = (out[out.size() - 1] as Node3D).global_position + Vector3(0.12, 0, 0.18)   # das Paar: der zweite daneben
		var q: Vector2 = main.keep_out(Vector2(p.x, p.z), 0.6, true, false)
		holder.add_child(node)
		node.global_position = Vector3(q.x, main.ground_y(q.x, q.y), q.y)
		node.rotation.y = rng.randf() * TAU if i != n + 1 else (out[out.size() - 1] as Node3D).rotation.y + 0.15
		out.append(node)
	return out


# ---- tragen / schleifen / ablegen ---------------------------------------------------------------------------------------------
static func boden_legen(main, n: Node3D) -> void:
	"""losgelassen: flach auf den Boden (die Richtung bleibt)"""
	var yaw := n.global_rotation.y
	var p := n.global_position
	n.global_rotation = Vector3(0, yaw, 0)
	n.global_position = Vector3(p.x, main.ground_y(p.x, p.z), p.z)


static func tragen(n: Node3D, s: Vector3, heading: float, kopf_roll: float) -> void:
	"""im Maul, quer zur Schnauze: der Griffpunkt an der Schnauze"""
	var b := Basis(Vector3.UP, heading + PI / 2.0) * Basis(Vector3(1, 0, 0), kopf_roll * 0.6)
	var g: Vector3 = n.get_meta("beiss_griff", Vector3.ZERO)
	n.global_transform = Transform3D(b, s - b * g)


static func schleifen(main, n: Node3D, s: Vector3, heading: float, seite: float) -> void:
	"""am Griff im Maul, das andere Ende hinten (etwas zur Seite) am Boden"""
	var l := float(n.get_meta("beiss_laenge", 1.0))
	var g: Vector3 = n.get_meta("beiss_griff", Vector3.ZERO)
	var rest := maxf(0.2, l * 0.5 - g.x)                                  # vom Griff bis zum anderen Ende
	var fw := Vector3(-sin(heading), 0, -cos(heading))
	var rt := fw.cross(Vector3.UP)
	var hd := (-fw * 0.8 + rt * seite * 0.6).normalized()
	var ende := s + hd * rest
	var gy: float = main.ground_y(ende.x, ende.z) + float(n.get_meta("beiss_dicke", 0.02))
	var dy := s.y - gy
	var hz := sqrt(maxf(0.01, rest * rest - dy * dy))
	ende = s + hd * hz
	ende.y = gy
	var x := (ende - s).normalized()
	var z := x.cross(Vector3.UP).normalized()
	var y := z.cross(x).normalized()
	var b := Basis(x, y, z)
	n.global_transform = Transform3D(b, s - b * g)


static func rucksack_schleifen(main, n: Node3D, s: Vector3, heading: float, hoch: float) -> void:
	"""der Rucksack am Boden, am Tragegriff oben gepackt: er kippt auf den Rücken und rutscht hinter dem Hund her"""
	var fw := Vector3(-sin(heading), 0, -cos(heading))
	var unten := s - fw * hoch * 0.92
	unten.y = main.ground_y(unten.x, unten.z) + 0.08
	var y := (s - unten).normalized()
	var x := y.cross(Vector3.UP).normalized() if absf(y.y) < 0.98 else Vector3.RIGHT
	var z := x.cross(y).normalized()
	var b := Basis(x, y, z)
	n.global_transform = Transform3D(b, s - b * Vector3(0, hoch, 0))


static func hoehe(n: Node3D) -> float:
	"""wie hoch ein Ding ist (alle Meshes darunter, im eigenen Raum)"""
	var top := 0.0
	var st: Array = [n]
	while not st.is_empty():
		var c: Node = st.pop_back()
		if c is MeshInstance3D and (c as MeshInstance3D).mesh != null:
			var ab: AABB = (n.global_transform.affine_inverse() * (c as MeshInstance3D).global_transform) * (c as MeshInstance3D).get_aabb()
			top = maxf(top, ab.end.y)
		for k in c.get_children():
			st.append(k)
	return clampf(top, 0.2, 0.9)


# ---- der Riemen am getragenen Rucksack ----------------------------------------------------------------------------------------
static func riemen_bauen(main) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.name = "rucksack_riemen"
	var bm := BoxMesh.new()
	bm.size = Vector3(0.032, 1.0, 0.006)
	mi.mesh = bm
	mi.material_override = _mat(Color(0.1, 0.11, 0.12), 0.9)
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var schnalle := MeshInstance3D.new()
	var sb := BoxMesh.new()
	sb.size = Vector3(0.045, 0.03, 0.012)
	schnalle.mesh = sb
	schnalle.material_override = _mat(Color(0.05, 0.05, 0.05), 0.4)
	schnalle.name = "schnalle"
	mi.add_child(schnalle)
	main.add_child(mi)
	return mi


static func riemen_anker(actor) -> Vector3:
	"""wo der Riemen am Rucksack hängt (unten rechts, Welt) - actor.gd: der Rucksack sitzt am Torso bei (0, 0.3, 0.19)"""
	var t: Node3D = actor.get("torso")
	if t == null:
		return (actor as Node3D).global_position + Vector3(0, 1.0, 0)
	return t.global_transform * Vector3(0.1, 0.1, 0.25)


static func riemen_setzen(mi: MeshInstance3D, a: Vector3, e: Vector3) -> void:
	"""der Riemen von a (am Rucksack) nach e (das Ende, dort die Schnalle)"""
	var d := e - a
	var l := maxf(0.02, d.length())
	var y := d / l
	var x := y.cross(Vector3.FORWARD)
	if x.length() < 0.01:
		x = y.cross(Vector3.RIGHT)
	x = x.normalized()
	var z := x.cross(y).normalized()
	mi.global_transform = Transform3D(Basis(x, y * l, z), a + d * 0.5)
	var sc := mi.get_node_or_null("schnalle") as Node3D
	if sc != null:
		sc.position = Vector3(0, 0.5 - 0.04 / l, 0)
		sc.scale = Vector3(1, 1.0 / l, 1)


static func aermel_punkt(actor, s: Vector3) -> Vector3:
	"""das Ärmelende (Bündchen) des Arms, der näher an der Schnauze ist"""
	var arms: Array = actor.get("arms") if actor.get("arms") != null else []
	var best := Vector3.INF
	for e in arms:
		var el: Node3D = e[2]
		if el == null:
			continue
		var p: Vector3 = el.global_transform * Vector3(0, -0.235, 0)
		if best == Vector3.INF or p.distance_to(s) < best.distance_to(s):
			best = p
	return best
