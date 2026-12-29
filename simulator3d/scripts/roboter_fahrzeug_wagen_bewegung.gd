extends "res://scripts/roboter_fahrzeug_bewegung.gd"
## Roboter-Labor, Wanderwagen (Besitzer 22.12.2026): der Fahrbefehl geht an die FIGUR (gehen, stehen, abbiegen), nicht an die
## Räder - der Wagen folgt ihr an der Deichsel und regelt seine Motoren selbst (roboter_fahrzeug_wagen.gd).
##   «Gangart» = Hilfe-Stufe (aus / 30 / 60 / 80 / 95 %), umschaltbar wie die Gangart. «Tempo» der Leiste = Gehtempo.

const WAGEN = preload("res://scripts/roboter_fahrzeug_wagen.gd")


func _init() -> void:
	gang = WAGEN.STUFE_WERK
	gang_now = gang


func _gang_pruefen(v: String) -> String:
	if v in gaenge().map(func(x): return x[0]):
		return v
	return gang if gang in gaenge().map(func(x): return x[0]) else WAGEN.STUFE_WERK


func gang_werk() -> String:
	"""die Hilfe-Stufe, wenn die Höhle eine unbekannte «Gangart» wählt (die gespeicherte)"""
	return gang


func gaenge() -> Array:
	return WAGEN.STUFEN


func _ziel_befehl() -> Vector3:
	"""zum Ziel: die Figur dreht sich zuerst hin, dann geht sie"""
	var xf: Transform3D = m.figur_xf()
	var d: Vector3 = (goal as Vector3) / float(m.g) - xf.origin
	d.y = 0.0
	if d.length() < 0.3:
		goal_reached = true
		plan = "angekommen"
		return Vector3.ZERO
	var a := xf.basis.x.signed_angle_to(d.normalized(), Vector3.UP)
	plan = "kurve"
	return Vector3(0, clampf(1.2 - absf(a), 0.25, 1.0), clampf(a * 2.0, -1.0, 1.0))


func step(_dt: float) -> void:
	if m == null or not m.built_ok:
		return
	m.lenkung = gang
	var c := cmd
	if goal != null and c == Vector3.ZERO and not goal_reached:
		c = _ziel_befehl()
	if bremse > 0.02 and m.fig_v > 0.1:                   # L2 while walking forward: stop first, then backwards
		c.y = 0.0
	if c.length() > 0.02:
		mode = "gang"
	gang_now = gang
	m.geh_v = clampf(c.y, -0.6, 1.0) * float(m.p["tempo_max"]) * float(m.flott())       # (backwards slower)
	m.geh_wz = clampf(c.z, -1.0, 1.0) * m.DREH_GEHEN
