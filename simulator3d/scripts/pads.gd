extends RefCounted
## Die eine Liste der angeschlossenen Controller (Nr. sim-45): alle Stellen fragen hier, keine fragt Godot direkt. Eine SpaceMouse meldet
## sich am PC auch als Controller; ihre Achsen sahen aus wie Stick-Drift. Sie zählt nie mit, auch wenn ihre Funktionen aus sind
## (sie steuert nur über spacemouse.gd). In Spielen und Menüs meldet spacemouse_spiel.gd dafür einen gedachten Controller an (gedacht). Der Controller im Browser steht nicht hier: padmap.devices() hängt ihn an.

const KENNUNGEN := ["6d0400002bc60000", "00006f250000"]        # 046d:c62b (SpaceMouse Pro) und alle mit dem Hersteller 256f, wie Godot sie schreibt
const NAMEN := ["3dconnexion", "spacemouse", "space mouse", "spacenavigator", "spacepilot"]

static var probe = null                   # nur Tests: {Gerät: {"guid", "name"}} statt der angeschlossenen Controller

static var gedacht := -1                  # die SpaceMouse als Controller in Spielen und Menüs (spacemouse_spiel.gd), -1 = nicht da
static var maus_vorn := false             # zuletzt spielte die SpaceMouse, kein richtiger Controller: Hinweise nennen ihre Tasten (Nr. sim-76)


static var ersatz := {}                   # Nr. sim-71: echtes Gerät -> gedachtes mit den angelernten Tasten (pad_lernen.gd)
static var gesperrt := -1                 # dieses echte Gerät wird gerade angelernt: es gilt sonst nirgends


static func alle() -> Array:
	return (probe as Dictionary).keys() if probe != null else Array(Input.get_connected_joypads())


static func geraete() -> Array:
	"""die Controller am PC, ohne SpaceMouse"""
	return alle().filter(func(d): return not ist_spacemouse(d) and d != gesperrt).map(func(d): return ersatz.get(d, d)) + ([gedacht] if gedacht >= 0 else [])


static func echt(d: int) -> int:
	"""das Gerät am PC hinter einem gedachten (Vibration, Name)"""
	var k = ersatz.find_key(d)
	return d if k == null else int(k)


static func kennung(d: int) -> String:
	return guid(d).to_lower() + "|" + geraete_name(d)


static func ist_kanex(d: int) -> bool:
	"""Kanex GoPlay Sidekick (0ec2:1140, in Linux «Gamepad»), auch angelernt"""
	return "c20e000040110000" in guid(d).to_lower()


static func menu_lang(d: int, sonst: float) -> float:
	"""so lange muss Menu gehalten werden, damit es beendet: beim Kanex 3 s (dort hält man Menu für andere Tasten)"""
	return maxf(3.0, sonst) if ist_kanex(d) else sonst

static func ist_spacemouse(d: int) -> bool:
	var g := guid(d).to_lower()
	return KENNUNGEN.any(func(k): return k in g) or heisst_spacemouse(geraete_name(d))


static func heisst_spacemouse(n: String) -> bool:
	"""auch für den Controller im Browser, dort gibt es nur den Namen (Nr. sim-87)"""
	return NAMEN.any(func(k): return k in n.to_lower())


static func fremd(ev: InputEvent) -> bool:
	"""kommt dieses Ereignis von der SpaceMouse als Controller (oder vom echten Gerät hinter einem angelernten)? Dann gilt es nirgends (auch nicht als «Knopf drücken …»)"""
	return (ev is InputEventJoypadButton or ev is InputEventJoypadMotion) and (ist_spacemouse(ev.device) or ersatz.has(ev.device) or (ev.device == gesperrt and gesperrt >= 0))


static func guid(d: int) -> String:
	if d == gedacht and d >= 0:
		return ""
	return str((probe as Dictionary).get(echt(d), {}).get("guid", "")) if probe != null else Input.get_joy_guid(echt(d))


static func geraete_name(d: int) -> String:
	if d == gedacht and d >= 0:
		return "Controller (3D-Maus)"
	return str((probe as Dictionary).get(echt(d), {}).get("name", "")) if probe != null else Input.get_joy_name(echt(d))
