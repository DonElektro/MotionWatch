extends Node
## Kapitel 7, Probestück (22.12.2026): die Regeln des Kapitels (Schnittstelle wie kit_k6.gd): Maggie bleibt im Tal, der
## leuchtende Punkt erscheint erst, wenn man lange steht (Entscheide «Führung»), das Licht im dunklen Spalt, der Steinbock.

const G = preload("res://scripts/kit_k7_gelaende.gd")
const STEH_S := 20.0                   # s standing still until the glowing point helps

var kit
var par
var main
var welt = null
var _steh := 0.0
var _alt := Vector3.ZERO
var _ziel_s := 0.0
var _pitch_alt := -1.0


func _init(k) -> void:
	kit = k
	par = k.par
	main = k.main
	name = "kit_k7"


func bauen() -> void:
	welt = par.boden.welt if par.boden != null else null
	if kit.regie != null:                                   # the camera a little flatter: one sees the walls and the sky
		_pitch_alt = kit.regie.pitch
		kit.regie.pitch = 0.15


func schritt_start(_st: Dictionary) -> void:
	_steh = 0.0


func ziel():
	"""the glowing point: 14 m further on along the trail"""
	if kit.figur == null or not kit.figur.ok():
		return null
	var p: Vector2 = par.tal_von(kit.figur.pos())
	var s := minf(G.s_bei(p) + 14.0, G.laenge() - 6.0)
	var i := G.naechst(G.punkt(s))
	return kit.punkt_auf(G.pfad[i].x, G.pfad[i].y)


func kein_marker() -> bool:
	return _steh < STEH_S


func tick(dt: float, ein: Dictionary) -> Dictionary:
	var p: Vector3 = kit.figur.pos()
	if p.distance_to(_alt) > 0.6:
		_alt = p
		_steh = 0.0
	else:
		_steh += dt
	if ein.has("mv") and kit.figur.zustand == "boden":
		ein["mv"] = _an_der_wand(ein["mv"], par.tal_von(p))
	return ein


func _an_der_wand(mv: Vector2, p: Vector2) -> Vector2:
	"""running into the rock at an angle: along the wall instead of standing still in front of it"""
	var l := mv.length()
	if l < 0.05:
		return mv
	var v: Vector2 = p + mv / l * 0.7                       # (valley and world: the same directions, LAGER turned by 0)
	var k := 1.0 - smoothstep(0.35, 0.75, G.abstand(v.x, v.y))
	if k <= 0.0:
		return mv
	var n := G.grad_d(p, 0.6)
	var rein := -mv.dot(n)
	if rein <= 0.0 or rein > 0.93 * l:                      # straight at it: one stops
		return mv
	return (mv + n * (rein + 0.12 * l) * k).normalized() * l


func maggie_frei(a: Vector2, b: Vector2) -> bool:
	var n := maxi(1, int(a.distance_to(b)))
	for i in range(n + 1):
		var q := a.lerp(b, float(i) / n)
		if G.abstand(q.x, q.y) < 0.1:
			return false
	return true


func maggie_boden(_von: Vector2, nach: Vector2, _y := 0.0):
	"""steering Maggie: anywhere in the valley, never into the rock"""
	return null if G.abstand(nach.x, nach.y) > 0.35 else false


func kugeln_welt() -> Array:
	return welt.kugeln_welt() if welt != null and is_instance_valid(welt) else []


func haltung_erlaubt() -> bool:
	return true


func film(_e: Dictionary, _sprung: bool) -> void:
	pass


func aktion(_art: String, _ak: Dictionary) -> void:
	pass


func control(_d: Dictionary) -> Dictionary:
	return {"ok": true, "info": info()}


func info() -> Dictionary:
	return {"steh": snappedf(_steh, 0.1), "welt": welt.info() if welt != null and is_instance_valid(welt) else {}}


func aufraeumen() -> void:
	if kit != null and kit.get("regie") != null and _pitch_alt >= 0.0:
		kit.regie.pitch = _pitch_alt
