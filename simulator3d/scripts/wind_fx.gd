extends Node
## F6 «Wind» (31.10.2026): Gras, Büsche, Baumkronen und Zeltplanen bewegen sich im Wind (Vertex-Shader), Stärke aus dem
## Wetter (main.wind × main.gust(): Regler «Wind», Schalter «Böen»), Böen rollen als Wellen in Windrichtung über Wiese
## und Bäume. Lite: Gras still, Bäume / Büsche / Zelte schwach. Schalter: Wetter → Natur und Wind.
## The shaders: grass_wind.gdshader (meadow tufts, scenes.gd meadow()), tent_wind.gdshader (tent fabric, scenes.gd /
## szenenplus.gd), foliage.gdshader (crowns, bushes, hedges - main.foliage_mats, new uniforms gust_amt / dir).
## Nr. sim-37: EIN Takt für alle Pflanzen-Shader (_takt, shaders/pflanzen_wind.gdshaderinc): Zeit, Wind × Zeit und der Weg der Böen
## werden aufsummiert, statt TIME × Wind im Shader (da sprang jede Pflanze bei jeder Böe, immer stärker, je länger der
## Simulator lief). Der Wert «wind» am Material sagt nur noch, ob die Pflanze sich bewegt (0 = still).
## Flags and laundry (cloth.gdshader) and loose tarps (flap.gdshader) move as before (main.cloth_mats).

const Quality = preload("res://scripts/quality.gd")
const Flora = preload("res://scripts/flora.gd")      # «Flora und Fauna» Paket 2: one gust wave for grass, ground, trees
const Pflanzen = preload("res://scripts/pflanzen_spiel.gd")   # Nr. sim-37: «Pflanzen im Spiel»
const SAVE := "user://wind_fx.json"

var main
var on := true                         # «Wind bewegt Gras, Büsche, Bäume und Zelte»
var grass_mats := {}                   # colour -> ShaderMaterial
var tent_mats: Array = []
var blade_mats: Array = []             # Paket 2: grass blades and flowers (vegetation.gd blade_mat)
var dir_a := 0.65                      # where the wind blows to (rad, world x/z); turns slowly
var _t := 0.0
# Nr. sim-37: der gemeinsame Takt der Pflanzen
const TRAEGE := 0.4                    # s: ein neuer Wind (Regler, Sturm) kommt weich an, nicht in einem Bild
const RUND_T := 400.0 * PI             # hier beginnt der Takt von vorn, ohne dass man es sieht: alle Tempi der Shader sind
const RUND_W := 48000.0 * PI           # ganze Vielfache von 1 / 200 (Zeit) und 1 / 24000 (Wind × Zeit)
const RUND_WEG := 200.0                # m: 4 bzw. 7 ganze Kacheln des Rauschens (0.02, 0.035 pro m)
var staerke := 1.0                     # wie weit sich Pflanzen bewegen, 1 = normal, 0 = still (pflanzen_spiel.gd)
var tempo := 1.0                       # wie schnell, 1 = normal, 0 = still
var flattern := 1.0                    # wie stark einzelne Blätter flattern
var takt := [0.0, 0.0, 0.0]             # Sekunden, Wind × Zeit, dasselbe bis höchstens 80 km/h (Zahlen in GDScript sind doppelt so
var weg := [0.0, 0.0]                  # genau wie Vector4: sonst verschluckt die lange Summe kleine Schritte); Weg der Böen (m)
var _ist := Vector4(-1.0, 0.0, 1.0, 1.0)   # Wind mit Böen, ohne Böen, Stärke, Flattern - wie sie jetzt gelten
var _tempo_ist := 1.0


func _ready() -> void:
	var f := FileAccess.open(SAVE, FileAccess.READ)
	if f != null:
		var d = JSON.parse_string(f.get_as_text())
		if typeof(d) == TYPE_DICTIONARY:
			on = bool(d.get("on", true))


func _save() -> void:
	var f := FileAccess.open(SAVE, FileAccess.WRITE)
	if f != null:
		f.store_string(JSON.stringify({"on": on}))


func grass_mat(col: Color) -> Material:
	"""scenes.gd meadow(): the material of the grass tufts (one per colour, shared)"""
	var k := col.to_html()
	if not grass_mats.has(k):
		var m := ShaderMaterial.new()
		m.shader = load("res://shaders/grass_wind.gdshader")
		m.set_shader_parameter("color", col)
		m.set_shader_parameter("noise_tex", main.noise_tex)
		grass_mats[k] = m
		_apply_one(m, _wind_now(), true)
	return grass_mats[k]


func tent_mat(col: Color, h := 1.5) -> Material:
	"""scenes.gd / szenenplus.gd: tent and flysheet (PrismMesh) - the fabric moves in the wind"""
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/tent_wind.gdshader")
	m.set_shader_parameter("color", col)
	m.set_shader_parameter("tent_h", h)
	m.set_shader_parameter("seed", randf() * 10.0)
	m.set_shader_parameter("noise_tex", main.noise_tex)
	tent_mats.append(m)
	_apply_one(m, _wind_now(), false)
	return m


func _wind_now() -> float:
	return float(main.wind) * float(main.gust()) if main != null else 0.0


func _takt(dt: float) -> void:
	"""der gemeinsame Wind der Pflanzen: weich nachführen, Takt aufsummieren, an alle Shader geben (jedes Bild)"""
	var soll := Vector4(_wind_now(), float(main.wind), staerke, flattern)
	if _ist.x < 0.0:                                     # das erste Mal: gleich richtig
		_ist = soll
		_tempo_ist = tempo
	var k := 1.0 - exp(-dt / TRAEGE)
	_ist = _ist.lerp(soll, k)
	_tempo_ist = lerpf(_tempo_ist, tempo, k)
	var t := dt * _tempo_ist
	takt[0] = fmod(takt[0] + t, RUND_T)
	takt[1] = fmod(takt[1] + _ist.x * t, RUND_W)
	takt[2] = fmod(takt[2] + minf(_ist.x, 80.0) * t, RUND_W)
	var v := (0.6 + 0.03 * _ist.x) * t
	weg[0] = fposmod(weg[0] + cos(dir_a) * v, RUND_WEG)
	weg[1] = fposmod(weg[1] + sin(dir_a) * v, RUND_WEG)
	RenderingServer.global_shader_parameter_set("pflanzen_takt", Vector4(takt[0], takt[1], takt[2], 0.0))
	RenderingServer.global_shader_parameter_set("pflanzen_wind", _ist)
	RenderingServer.global_shader_parameter_set("pflanzen_weg", Vector2(weg[0], weg[1]))


static func lebt(w: float) -> float:
	"""«wind» am Material einer Pflanze: nie ganz 0 (0 = sie steht still); auch bei Windstille läuft der Wind weich aus"""
	return maxf(w, 0.01)


func amounts() -> Array:
	"""[grass, trees / bushes / tents]: 0 = still"""
	if not on:
		return [0.0, 0.0]
	if Quality.lite():
		return [0.0, 0.4]
	return [1.0, 1.0]


func _apply_one(m: ShaderMaterial, w: float, grass: bool) -> void:
	var am := amounts()
	m.set_shader_parameter("wind", lebt(w) if grass else w)
	m.set_shader_parameter("amount", am[0] if grass else am[1])
	if grass:
		m.set_shader_parameter("dir", Vector2(cos(dir_a), sin(dir_a)))


func _process(dt: float) -> void:
	if main != null:
		Pflanzen.setzen(self)
		_takt(dt)
	_t -= dt
	if _t > 0.0 or main == null:
		return
	_t = 0.1                                             # 10 × per second is enough (the shaders move on their own)
	dir_a = 0.65 + 0.35 * sin(main.now() * 0.003)        # the direction wanders a little
	var w := _wind_now()
	var am := amounts()
	var d := Vector2(cos(dir_a), sin(dir_a))
	for m in grass_mats.values():
		m.set_shader_parameter("wind", lebt(w))
		m.set_shader_parameter("amount", am[0])
		m.set_shader_parameter("dir", d)
	for i in range(tent_mats.size() - 1, -1, -1):
		var tm = tent_mats[i]
		if tm == null or (tm as RefCounted).get_reference_count() <= 1:
			tent_mats.remove_at(i)                       # the scene was changed: only this list still had it
			continue
		tm.set_shader_parameter("wind", w)
		tm.set_shader_parameter("amount", am[1])
	for fm in main.foliage_mats:
		if is_instance_valid(fm):
			fm.set_shader_parameter("gust_amt", am[1])
			fm.set_shader_parameter("dir", d)
	# Paket 2 (Normal / Hoch only; Lite, alt, --quality: as before): the same wave over grass and ground
	var p2: bool = Flora.stufe(main) in ["normal", "hoch"]
	for m in grass_mats.values():
		m.set_shader_parameter("wave_k", 0.02 if p2 else 0.035)
	for i in range(blade_mats.size() - 1, -1, -1):
		var bm = blade_mats[i]
		if bm == null or (bm as RefCounted).get_reference_count() <= 1:
			blade_mats.remove_at(i)                      # the scene was changed
			continue
		bm.set_shader_parameter("gust_amt", am[0] if p2 else 0.0)
		bm.set_shader_parameter("dir", d)
	if main.grass_mat != null:
		main.grass_mat.set_shader_parameter("gust_amt", am[0] if p2 else 0.0)
		main.grass_mat.set_shader_parameter("dir", d)
		main.grass_mat.set_shader_parameter("wind", lebt(w))


func add_controls() -> void:
	main.add_control("toggle", "wind_plants", "Wind bewegt Gras, Büsche, Baumkronen und Zeltplanen (Böen als Wellen; Lite: schwach)",
			func(): return on, func(v): on = bool(v); _save(); _t = 0.0, "Wetter", {"sub": "Natur und Wind"})


func control(d: Dictionary) -> Dictionary:
	"""test action {"action": "wind_fx", "do": info | set (on)}"""
	if str(d.get("do", "info")) == "set":
		on = bool(d.get("on", on))
		_save()
		_t = 0.0
	return {"ok": true, "on": on, "wind_kmh": snappedf(_wind_now(), 0.1), "amounts": amounts(), "grass_mats": grass_mats.size(),
			"tent_mats": tent_mats.size(), "foliage_mats": main.foliage_mats.size(), "lite": Quality.lite()}
