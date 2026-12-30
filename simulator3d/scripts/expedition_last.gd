extends Node3D
## Expedition (Nr. expedition-1, 30.12.2026): die Ladung auf dem Roboter. GERECHNET, kein eigener Körper: sie wiegt für den Roboter
## nichts (40 kg würden die kleinen Modelle erdrücken und jedes Modell anders fahren lassen), rutscht und kippt aber wie eine echte.
##   * Auf der Ladefläche wirkt die Schwere samt Beschleunigung im Rahmen des Roboters: quer dazu mehr als die Haftung -> sie rutscht,
##     die Gurte (GURT) ziehen sie langsam zurück. Über den Rand (RAND) -> «gefallen». Länger zu schräg -> «gekippt».
##   * heil (0 … 1): harte Stösse und das Anschlagen in den Gurten kosten etwas.
##   * Rahmen: X nach vorne, Y nach oben (body_xf() der Modelle; die Segment-Roboter: das mittlere Segment).
## Test: werkzeuge/expedition_test.gd.

const G := 9.81
const HAFT := 0.52                     # Haftung der Kiste auf der Ladefläche
const GURT := 12.0                     # 1/s²: so stark ziehen die Gurte zurück
const RAND := 0.20                     # m: weiter verrutscht fällt sie (Kiste 0.40 m breit)
const KIPP := 1.05                     # quer / senkrecht: darüber kippt sie (rund 46°)
const KIPP_S := 0.35                   # s, so lange muss es sein
const STOSS := 16.0                    # m/s²: härter kostet
const GLATT := 0.20                    # s: Glättung der Beschleunigung (Schritte der Beine sind keine Stösse)

const WIEGEN := 0.25                    # s: das Schaukeln bei jedem Schritt der Beine federn die Gurte ab

var _f := Vector3.ZERO
var art := "brot"                      # brot | holz
var v := Vector2.ZERO                  # Verschiebung (vorne, rechts) in m bei Massstab 1
var tempo := Vector2.ZERO
var heil := 1.0
var halt := 1.0                        # nach einem Verlust fester gezurrt (×), an der nächsten guten Stelle wieder lockerer
var zustand := "fest"                  # fest | rutscht | gefallen | gekippt
var schraeg := 0.0                     # quer / senkrecht, geglättet (Anzeige: 0 … KIPP)
var _kipp_t := 0.0
var _acc := Vector3.ZERO
var _v_alt := Vector3.ZERO
var _da := false
var _bild: Node3D = null


func bauen(a: String) -> void:
	art = a
	if _bild != null:
		_bild.queue_free()
	_bild = Node3D.new()
	add_child(_bild)
	if art == "holz":
		for i in range(7):
			var z := CylinderMesh.new()
			z.top_radius = 0.052
			z.bottom_radius = 0.056
			z.height = 0.5
			z.radial_segments = 9
			var reihe := 0 if i < 4 else 1
			var q := (i - 1.5) * 0.105 if reihe == 0 else (i - 5.0) * 0.105
			_teil(z, Vector3(0, 0.056 + reihe * 0.095, q), Color("7a5a3a").lightened(0.06 * (i % 3)), Vector3(0, 0, PI / 2))
		for x in [-0.15, 0.15]:
			_teil(_quader(Vector3(0.025, 0.012, 0.43)), Vector3(x, 0.215, 0), Color("c8642a"))
	else:
		_teil(_quader(Vector3(0.44, 0.03, 0.40)), Vector3(0, 0.015, 0), Color("8a6239"))
		for s in [-1.0, 1.0]:
			for h in [0.075, 0.155]:
				_teil(_quader(Vector3(0.44, 0.06, 0.018)), Vector3(0, h, s * 0.19), Color("a87b4a"))
				_teil(_quader(Vector3(0.018, 0.06, 0.40)), Vector3(s * 0.21, h, 0), Color("a87b4a"))
		for i in range(6):                             # die Brote schauen oben heraus
			var k := SphereMesh.new()
			k.radius = 0.5
			k.height = 1.0
			k.radial_segments = 12
			k.rings = 6
			var b := _teil(k, Vector3(-0.13 + 0.13 * (i % 3), 0.185, -0.085 + 0.17 * (i / 3)), Color("b9773a") if i % 2 else Color("a8652e"))
			b.scale = Vector3(0.12, 0.10, 0.16)
		for x in [-0.1, 0.1]:
			_teil(_quader(Vector3(0.022, 0.008, 0.42)), Vector3(x, 0.24, 0), Color("c8642a"))
	neu()


static func _quader(g: Vector3) -> BoxMesh:
	var b := BoxMesh.new()
	b.size = g
	return b


func _teil(m: Mesh, p: Vector3, c: Color, dreh := Vector3.ZERO) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.mesh = m
	mi.position = p
	mi.rotation = dreh
	var mt := StandardMaterial3D.new()
	mt.albedo_color = c
	mt.roughness = 0.9
	mi.material_override = mt
	_bild.add_child(mi)
	return mi


func neu(h := 1.0) -> void:
	"""frisch festgezurrt (Start oder letzte gute Stelle)"""
	v = Vector2.ZERO
	tempo = Vector2.ZERO
	heil = h
	zustand = "fest"
	schraeg = 0.0
	_kipp_t = 0.0
	_acc = Vector3.ZERO
	_f = Vector3.ZERO
	_da = false


func verloren() -> bool:
	return zustand in ["gefallen", "gekippt"]


func schritt(rahmen: Basis, geschw: Vector3, dt: float) -> void:
	"""ein Physik-Schritt: Drehung des Roboters und seine Geschwindigkeit (Welt)"""
	if verloren() or dt <= 0.0:
		return
	var a := (geschw - _v_alt) / dt if _da else Vector3.ZERO
	_v_alt = geschw
	_da = true
	_acc = _acc.lerp(a, clampf(dt / GLATT, 0.0, 1.0))
	var f := rahmen.orthonormalized().inverse() * (Vector3(0, -G, 0) - _acc)      # was die Kiste spürt
	_f = _f.lerp(f, clampf(dt / WIEGEN, 0.0, 1.0)) if _f != Vector3.ZERO else f
	f = _f
	var quer := Vector2(f.x, f.z)
	var druck := -f.y
	var stoss := _acc.length()
	if stoss > STOSS:
		heil = maxf(0.0, heil - (stoss - STOSS) * 0.02 * dt / GLATT)
	var k := quer.length() / druck if druck > 0.5 else 9.0
	schraeg = lerpf(schraeg, minf(k, 2.0), clampf(dt * 6.0, 0.0, 1.0))
	_kipp_t = _kipp_t + dt if k > KIPP * halt else maxf(0.0, _kipp_t - dt * 2.0)
	if _kipp_t > KIPP_S:
		zustand = "gekippt"
		return
	var zug := quer - v * GURT * halt
	var haft := HAFT * halt * maxf(druck, 0.0)
	if tempo.length() < 0.01 and zug.length() <= haft:
		tempo = Vector2.ZERO
		zustand = "fest"
	else:
		var brems := (tempo.normalized() if tempo.length() > 0.01 else zug.normalized()) * haft * 0.85
		var neu_t := tempo + (zug - brems) * dt
		if tempo.length() > 0.01 and neu_t.dot(tempo) < 0.0 and zug.length() <= haft:
			neu_t = Vector2.ZERO
		tempo = neu_t
		v += tempo * dt
		zustand = "rutscht"
	if v.length() > RAND:
		zustand = "gefallen"


func zeigen(rahmen: Transform3D, platz: Vector3, mass: float) -> void:
	"""das Bild auf die Ladefläche setzen (platz im Rahmen des Roboters)"""
	var b := rahmen.basis.orthonormalized()
	var loc := platz + Vector3(v.x, 0.0, v.y) * mass
	var n := b
	if zustand == "gekippt":
		n = b * Basis(Vector3.RIGHT, 1.3)
	elif zustand == "gefallen":
		loc += Vector3(v.x, -0.4, v.y).normalized() * 0.35 * mass
	global_transform = Transform3D(n * Basis.from_scale(Vector3.ONE * mass), rahmen.origin + b * loc)


func fester() -> void:
	"""ist die Ladung verloren gegangen, hält sie beim nächsten Mal besser: so kommt mit Geduld jeder Roboter ans Ziel"""
	halt = minf(halt * 1.35, 4.0)


func lockerer() -> void:
	halt = maxf(halt * 0.85, 1.0)
