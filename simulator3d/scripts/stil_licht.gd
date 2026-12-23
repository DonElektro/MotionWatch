extends RefCounted
## Stil «Landschaft» (Probestück 23.12.2026, Optik von Kapitel 7 für die anderen Kapitel), Teil Licht: warme Sonne, klare, kühle
## Schatten, leichter warmer Dunst. Werte aus kit_k7_welt.gd _process, aber für ein OFFENES Tal: Kapitel 7 liegt fast immer im
## Schatten seiner Wände und braucht viel mehr Umgebungslicht; auf einer Wiese in der Sonne wäre das überbelichtet.
## Läuft jedes Bild nach kit_abenteuer._licht() (absolute Werte, nichts summiert sich). Nachts und im IR- / Wärmebild: nichts.
## Benutzung: StilLicht.setzen(m [, OFFEN | eigene Werte]) im _process der Welt, process_priority über der von kit_abenteuer.

const OFFEN := {"sonne": 1.5, "umgebung": 1.12, "belichtung": 1.0, "dunst": 0.0013, "sonne_farbe": Color(1.0, 0.88, 0.68),
		"umgebung_farbe": Color(0.7, 0.76, 0.82), "dunst_farbe": Color(0.82, 0.84, 0.82)}


static func setzen(m, w: Dictionary = OFFEN) -> bool:
	"""true = the light is set (false: night, IR, thermal picture - as before)"""
	if m == null or m.env == null or m.sun == null or not m.has_method("sun_pos"):
		return false
	var k = m.get("kit")
	if k != null and bool(k.get("ir_an")):
		return false
	var sp: Vector2 = m.sun_pos()
	var tag := smoothstep(-2.0, 6.0, sp.x)
	if tag <= 0.02:
		return false
	var ab := (1.0 - smoothstep(6.0, 30.0, sp.x)) if sp.y > 180.0 else 0.0        # towards the evening: golden
	var mo := (1.0 - smoothstep(8.0, 28.0, sp.x)) if sp.y <= 180.0 else 0.0       # early: softer, a little cooler
	var so: Color = w["sonne_farbe"]
	m.sun.light_color = so.lerp(Color(1.0, 0.67, 0.38), ab).lerp(Color(1.0, 0.9, 0.78), mo * 0.6)
	m.sun.light_energy = lerpf(float(w["sonne"]), float(w["sonne"]) * 1.2, ab) * tag
	m.env.ambient_light_color = (w["umgebung_farbe"] as Color).lerp(Color(0.86, 0.74, 0.64), ab * 0.8)
	m.env.ambient_light_energy = lerpf(float(w["umgebung"]), float(w["umgebung"]) * 1.3, ab) * lerpf(0.45, 1.0, tag)
	m.env.tonemap_exposure = lerpf(float(w["belichtung"]), float(w["belichtung"]) * 1.1, ab)
	m.env.fog_light_color = (w["dunst_farbe"] as Color).lerp(Color(0.93, 0.74, 0.56), ab) * lerpf(0.2, 1.0, tag)
	m.env.fog_density = float(w["dunst"])
	m.env.fog_sky_affect = 0.08
	m.env.fog_aerial_perspective = 0.3
	return true
