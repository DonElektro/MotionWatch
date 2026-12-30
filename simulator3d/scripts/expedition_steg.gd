extends Node3D
## Expedition, Auftrag 5: der Holzsteg um den Gumpizahn. Der Felsturm steht frei (30 m), im Gelände führt nichts hinauf. Darum windet sich
## während des Auftrags ein Steg darum herum, mit festen Körpern für die Roboter; danach ist er wieder weg. Rund 28° steil,
## mit Querlatten: Kletterer mögen das, für Räder ist es viel.
## punkte: Mitte des Stegs (Tal-Meter, y = Höhe im Tal); expedition.gd hängt sie an den Weg.

const TURM := Vector2(110.0, -420.0)
const HOCH := 30.0
const TEILE := 60
const BREIT := 2.6
const UNTEN := 8.8                     # Abstand von der Mitte unten und oben
const OBEN := 5.6
const RUND := 7.8                      # rad, zuerst über Osten: im Südwesten steht eine 10 m hohe Böschung am Turm
const MODELL = preload("res://scripts/roboter_modell.gd")
const TE = preload("res://scripts/expedition_teile.gd")

var punkte := PackedVector3Array()


static func linie(H: Callable, anfang: float) -> PackedVector3Array:
	"""H(x, z) = Boden; anfang = Winkel, aus dem der Weg kommt"""
	var g := INF
	for o in [Vector2(-4, -4), Vector2(4, -4), Vector2(-4, 4), Vector2(4, 4), Vector2.ZERO]:
		g = minf(g, H.call(TURM.x + o.x, TURM.y + o.y))
	var out := PackedVector3Array()
	var e := TURM + Vector2.from_angle(anfang) * UNTEN
	var y0: float = H.call(e.x, e.y)
	for i in range(TEILE + 1):
		var f := float(i) / TEILE
		var r := lerpf(UNTEN, OBEN, f)
		var p := TURM + Vector2.from_angle(anfang + RUND * f) * r
		var hoch := (UNTEN + r) * 0.5 * f / ((UNTEN + OBEN) * 0.5)    # nach der Länge verteilt: überall gleich steil
		out.append(Vector3(p.x, maxf(lerpf(y0, g + HOCH + 0.35, hoch), H.call(p.x, p.y) + 0.06), p.y))
	return out


func bauen(p: PackedVector3Array, H: Callable) -> void:
	punkte = p
	var holz := TE.mat(Color("8a6a45"), 0.95)
	var dunkel := TE.mat(Color("5f482f"), 0.95)
	for i in range(p.size() - 1):
		var d := p[i + 1] - p[i]
		var b: Basis = _rahmen(d)
		var m: Vector3 = (p[i] + p[i + 1]) * 0.5
		var l := d.length() + 0.22
		_brett(Vector3(l, 0.14, BREIT), Transform3D(b, m - b.y * 0.07), holz)
		for k in range(3):
			_brett(Vector3(0.07, 0.03, BREIT - 0.1), Transform3D(b, m + b.x * l * ((k + 0.5) / 3.0 - 0.5) + b.y * 0.012), dunkel)
		for s in ([-1.0, 1.0] if i > 2 else []):          # unten offen: leicht hineinzufahren
			_brett(Vector3(l, 0.3, 0.09), Transform3D(b, m + b.z * s * (BREIT * 0.5) + b.y * 0.12), dunkel)
		if i % 4 == 2:
			for s in ([-1.0, 1.0] if RUND * i / TEILE < TAU - 0.3 else [-1.0]):    # über der ersten Runde nur Pfosten auf einer Seite
				var q: Vector3 = m + b.z * s * (BREIT * 0.5 - 0.1)
				var h: float = q.y - float(H.call(q.x, q.z)) + 0.4
				if h > 0.6:
					TE.quader(self, Vector3(0.16, h, 0.16), Vector3(q.x, q.y - h * 0.5, q.z), dunkel)
	# oben: eine Brücke zum Gipfel
	var o := p[p.size() - 1]
	var hin := Vector3(TURM.x - o.x, 0, TURM.y - o.z)
	var br := _rahmen(hin)
	var lang := hin.length() + 1.4
	_brett(Vector3(lang, 0.14, BREIT + 0.6), Transform3D(br, o + br.x * (hin.length() * 0.5 - 0.6) - Vector3(0, 0.07, 0)), holz)
	for s in [-1.0, 1.0]:
		_brett(Vector3(lang - 2.4, 0.3, 0.09), Transform3D(br, o + br.x * (hin.length() * 0.5 + 0.6) + br.z * s * (BREIT * 0.5 + 0.3) + Vector3(0, 0.12, 0)), dunkel)


static func _rahmen(d: Vector3) -> Basis:
	var x := d.normalized()
	var z := x.cross(Vector3.UP).normalized()
	return Basis(x, z.cross(x), z)


func _brett(g: Vector3, t: Transform3D, m: Material) -> void:
	var sb := StaticBody3D.new()
	sb.collision_layer = MODELL.LAYER_GELAENDE
	sb.collision_mask = 0
	sb.transform = t
	sb.set_meta("boden", "road")
	var pm := PhysicsMaterial.new()
	pm.friction = 1.0
	sb.physics_material_override = pm
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = g
	cs.shape = bs
	sb.add_child(cs)
	TE.quader(sb, g, Vector3.ZERO, m)
	add_child(sb)
