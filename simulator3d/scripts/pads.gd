extends RefCounted
## Die eine Liste der angeschlossenen Controller (Nr. sim-45): alle Stellen fragen hier, keine fragt Godot direkt. Eine SpaceMouse meldet
## sich am PC auch als Controller; ihre Achsen sahen aus wie Stick-Drift. Sie zählt nie mit, auch wenn ihre Funktionen aus sind
## (sie steuert nur über spacemouse.gd). In Spielen und Menüs meldet spacemouse_spiel.gd dafür einen gedachten Controller an (gedacht). Der Controller im Browser steht nicht hier: padmap.devices() hängt ihn an.

const KENNUNGEN := ["6d0400002bc60000", "00006f250000"]        # 046d:c62b (SpaceMouse Pro) und alle mit dem Hersteller 256f, wie Godot sie schreibt
const NAMEN := ["3dconnexion", "spacemouse", "space mouse", "spacenavigator", "spacepilot"]

static var probe = null                   # nur Tests: {Gerät: {"guid", "name"}} statt der angeschlossenen Controller

static var gedacht := -1                  # die SpaceMouse als Controller in Spielen und Menüs (spacemouse_spiel.gd), -1 = nicht da
static var maus_vorn := false             # zuletzt spielte die SpaceMouse, kein richtiger Controller: Hinweise nennen ihre Tasten (Nr. sim-76)


static func alle() -> Array:
	return (probe as Dictionary).keys() if probe != null else Array(Input.get_connected_joypads())


static func geraete() -> Array:
	"""die Controller am PC, ohne SpaceMouse"""
	return alle().filter(func(d): return not ist_spacemouse(d)) + ([gedacht] if gedacht >= 0 else [])


static func ist_spacemouse(d: int) -> bool:
	var g := guid(d).to_lower()
	var n := geraete_name(d).to_lower()
	return KENNUNGEN.any(func(k): return k in g) or NAMEN.any(func(k): return k in n)


static func fremd(ev: InputEvent) -> bool:
	"""kommt dieses Ereignis von der SpaceMouse als Controller? Dann gilt es nirgends (auch nicht als «Knopf drücken …»)"""
	return (ev is InputEventJoypadButton or ev is InputEventJoypadMotion) and ist_spacemouse(ev.device)


static func guid(d: int) -> String:
	if d == gedacht and d >= 0:
		return ""
	return str((probe as Dictionary).get(d, {}).get("guid", "")) if probe != null else Input.get_joy_guid(d)


static func geraete_name(d: int) -> String:
	if d == gedacht and d >= 0:
		return "Controller (3D-Maus)"
	return str((probe as Dictionary).get(d, {}).get("name", "")) if probe != null else Input.get_joy_name(d)
