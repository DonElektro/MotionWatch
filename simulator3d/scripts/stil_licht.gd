extends RefCounted
## Stil «Landschaft» (Probestück 23.12.2026, Optik von Kapitel 7 für die anderen Kapitel), Teil Licht: warme Sonne, klare, kühle
## Schatten, leichter warmer Dunst. Werte aus kit_k7_welt.gd _process, aber für ein OFFENES Tal: Kapitel 7 liegt fast immer im
## Schatten seiner Wände und braucht viel mehr Umgebungslicht; auf einer Wiese in der Sonne wäre das überbelichtet.
## Läuft jedes Bild nach kit_abenteuer._licht() (dessen Werte gelten vorher absolut, nichts summiert sich).
## Regen, Wolken, Nebel, Schnee, Nacht, IR-Bild und Innenräume behalten ihre bisherige Stimmung (kraft 0 = nichts ändern).
## ACHTUNG: ändert main.env, und das teilen sich das Fenster und die Kameras von MoveEye. Darum nur in den eigenen Tälern der
## Kapitel (6, 7), NIE im Bergtal selbst (Kapitel 1 bis 5, «Frei erkunden»).
## Benutzung: k = StilLicht.nachfuehren(k, dt, m, innen), dann StilLicht.setzen(m, k [, OFFEN | eigene Werte]) im _process der
## Welt, process_priority über der von kit_abenteuer.

const OFFEN := {"sonne": 1.5, "umgebung": 1.38, "belichtung": 1.0, "dunst": 0.0009, "sonne_farbe": Color(1.0, 0.88, 0.68),
		"umgebung_farbe": Color(0.76, 0.79, 0.8), "dunst_farbe": Color(0.84, 0.85, 0.76)}


static func nachfuehren(k: float, dt: float, m, innen: bool) -> float:
	"""how strong the style is now: 1 on a clear day outside, 0 in any other weather and indoors; changes within 2 s"""
	return move_toward(k, 1.0 if str(m.weather) == "clear" and not innen else 0.0, dt * 0.5)


static func setzen(m, kraft: float, w: Dictionary = OFFEN, umg: Environment = null) -> bool:
	"""true = the light is set (false: other weather, indoors, night, IR, thermal picture - as before).
	umg: the own surroundings of the player's view (tal_optik.gd, in the Bergtal) - then main.env and the sun stay untouched"""
	if m == null or m.env == null or m.sun == null or not m.has_method("sun_pos"):
		return false
	var k = m.get("kit")
	if k != null and bool(k.get("ir_an")):
		return false
	var sp: Vector2 = m.sun_pos()
	var tag := smoothstep(-2.0, 6.0, sp.x)
	if tag <= 0.02 or kraft <= 0.0:
		if umg == null and m.env.fog_sky_affect < 0.349 and k != null and bool(k.get("running")):   # just gone back: the light of main again, at once
			m.env.fog_sky_affect = 0.35
			m._update_sky()
		return false
	var ab := (1.0 - smoothstep(6.0, 30.0, sp.x)) if sp.y > 180.0 else 0.0        # towards the evening: golden
	var mo := (1.0 - smoothstep(8.0, 28.0, sp.x)) if sp.y <= 180.0 else 0.0       # early: softer, a little cooler
	var so: Color = w["sonne_farbe"]
	var berg := float(m.sun_behind_hills()) if m.has_method("sun_behind_hills") else 0.0      # behind the mountains: no sun, as before
	var s = m.sun
	var e = umg if umg != null else m.env
	if umg == null:
		s.light_color = (s.light_color as Color).lerp(so.lerp(Color(1.0, 0.67, 0.38), ab).lerp(Color(1.0, 0.9, 0.78), mo * 0.6), kraft)
		s.light_energy = lerpf(s.light_energy, lerpf(float(w["sonne"]), float(w["sonne"]) * 1.2, ab) * tag * (1.0 - berg), kraft)
	e.ambient_light_color = (e.ambient_light_color as Color).lerp((w["umgebung_farbe"] as Color).lerp(Color(0.86, 0.74, 0.64), ab * 0.8), kraft)
	e.ambient_light_energy = lerpf(e.ambient_light_energy, lerpf(float(w["umgebung"]), float(w["umgebung"]) * 1.3, ab) * lerpf(0.45, 1.0, tag), kraft)
	e.tonemap_exposure = lerpf(e.tonemap_exposure, lerpf(float(w["belichtung"]), float(w["belichtung"]) * 1.1, ab), kraft)
	e.fog_light_color = (e.fog_light_color as Color).lerp((w["dunst_farbe"] as Color).lerp(Color(0.93, 0.74, 0.56), ab) * lerpf(0.2, 1.0, tag), kraft)
	e.fog_density = lerpf(e.fog_density, float(w["dunst"]), kraft)
	e.fog_sky_affect = lerpf(0.35, 0.08, kraft)
	e.fog_aerial_perspective = lerpf(e.fog_aerial_perspective, 0.3, kraft)
	return true
