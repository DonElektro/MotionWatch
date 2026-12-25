extends Node
## «Grafik Wasser und Himmel» (Besitzer 21.12.2026: «5 Wasser», «6 Himmel»; wirkt im ganzen Simulator und im Bergtal / in den
## Spielen «Grossvater» und «Verschollen im Bergtal»). Nur eingebaute Mittel von Godot 4.3: alle Rauschen entstehen hier
## (keine Dateien, nichts zu laden).
##
## Himmel (sky.gdshader, Werte «atmo», «wolken_q» …; 0 = genau wie bisher):
##   * echte Wolken: Licht durch eine Wolkenschicht 1,5 … 2,5 km über dem Auge (Schatten in der Wolke, Silberrand im
##     Gegenlicht, flache graue Basis, helle runde Köpfe), ziehen mit dem Wind; bedeckt / Regen = eine dicke dunkle Decke
##   * Morgen- und Abendrot: die Sonne oben in der Luft wird rot (Luftmasse), die Unterseiten der Wolken glühen noch nach
##     Sonnenuntergang; über der Sonne Gelb-Orange-Rot, gegenüber der rosa Gürtel über dem blaugrauen Erdschatten
##   * Dunst: am Horizont, um die Sonne; im Bergtal Dunst über dem Tal (morgens dichter, ferne Berge bläulich)
## Wasser (Bergtal: Bäche, Wasserfälle, Bergsee; bergtal.gd / bergtal_landschaft.gd holen die Materialien hier):
##   * Bach mit Strömung (Wellen wandern bachab, schneller wo es steil ist, Schaum über Stufen und am Ufer, Grund im Flachen)
##   * Wasserfall: fallende Wasserfäden, Schleier, Gischt-Wolke am Fuss (weiche Teilchen)
##   * Bergsee: feine Wellen im Wind, Glitzern in der Sonne, die Spiegelung zittert leicht
##
## Stufen (stufe()): 0 = Lite oder Qualität «einfach» (alles wie bisher), 1 = Normal, 2 = Hoch, 3 = Ultra (grafik_hoch.gd).
## Wolken: Normal 14 … 30 Schritte (mehr zum Horizont hin), Hoch 24 … 48, Ultra 40 … 72 (+ feine Ränder); im Licht-Abbild des
## Himmels (Cubemap, Umgebungslicht und Spiegelungen) nur 6 Schritte.
## Einbau: main.gd (_ready: natur anlegen; _update_sky am Schluss: natur.sky_tick()), bergtal.gd (_water, _waterfall),
## bergtal_landschaft.gd (lake_material). Test: werkzeuge/grafik_natur_test.gd, Bilder: werkzeuge/gfx_himmel_bilder.gd.

const Quality = preload("res://scripts/quality.gd")

var main
var _sky_ready := false
var _weg := Vector2.ZERO               # wie weit die Wolken schon gezogen sind (m)
var _haze_vol: FogVolume               # Ultra im Bergtal: Dunst über dem Tal (Volumen-Nebel)
var _haze_on := false
var _dunst: MeshInstance3D              # Dunst über dem Tal (Fläche vor der grossen Ansicht, taldunst.gdshader)
var _dunst_mat: ShaderMaterial
static var _tex := {}


# ---- Stufe ----------------------------------------------------------------------------------------------------------------
static var test_stufe := -1            # nur für Bild-Werkzeuge (gfx_himmel_bilder.gd): Stufe 2 / 3 auch unter OpenGL ansehen
static var dunst_msaa2 := false        # Forward+ mit MSAA 2× (= «Hoch»): das Tiefenbild kam im Test (Software-Vulkan, 22.12.2026) falsch
                                       # zurück, die ganze untere Bildhälfte lag im Nebel; 4× (Ultra) und ohne MSAA stimmen. Bis
                                       # das auf einer echten Grafikkarte geprüft ist: dort kein Taldunst (true = trotzdem)
static var dunst_ab := 1               # Dunst über dem Tal (ganze Bildfläche, liest das Tiefenbild) ab Normal: gemessen +1 … 3 %
                                       # (Software-Renderer, 22.12.2026). Bremst es auf einer schwachen Grafikkarte: 2 = erst ab Hoch


static func fwd() -> bool:
	return RenderingServer.get_rendering_device() != null   # Forward+ (Vulkan); OpenGL hat keines


static func stufe(m) -> int:
	if test_stufe >= 0 and not (m == null or Quality.lite() or str(m.get("quality")) == "simple"):
		return test_stufe
	if m == null or Quality.lite() or str(m.get("quality")) == "simple":
		return 0
	var h = m.get("hoch")
	if h != null and bool(h.active):
		return 3 if str(h.stufe) == "ultra" else 2
	return 1


# ---- Rauschen (einmal pro Sitzung) -----------------------------------------------------------------------------------------
static func tex(key: String) -> Texture:
	if _tex.has(key):
		return _tex[key]
	var t: Texture
	match key:
		"wolken3d":                                         # Quellformen: Zellen (Worley), umgedreht = runde Ballen
			var fn := FastNoiseLite.new()
			fn.noise_type = FastNoiseLite.TYPE_CELLULAR
			fn.cellular_return_type = FastNoiseLite.RETURN_DISTANCE
			fn.cellular_distance_function = FastNoiseLite.DISTANCE_EUCLIDEAN
			fn.frequency = 0.07
			fn.fractal_type = FastNoiseLite.FRACTAL_FBM
			fn.fractal_octaves = 3
			fn.fractal_gain = 0.45
			var n3 := NoiseTexture3D.new()
			n3.width = 64
			n3.height = 64
			n3.depth = 64
			n3.seamless = true
			n3.invert = true
			n3.normalize = true
			n3.noise = fn
			t = n3
		"wolkenkarte":                                      # wo Wolken sind (grosse Flecken)
			var fk := FastNoiseLite.new()
			fk.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
			fk.frequency = 0.012
			fk.fractal_octaves = 4
			var nk := NoiseTexture2D.new()
			nk.width = 256
			nk.height = 256
			nk.seamless = true
			nk.normalize = true
			nk.noise = fk
			t = nk
		"wellen":                                           # Normalkarte für Bach und See
			var fw := FastNoiseLite.new()
			fw.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
			fw.frequency = 0.045
			fw.fractal_octaves = 3
			var nw := NoiseTexture2D.new()
			nw.width = 256
			nw.height = 256
			nw.seamless = true
			nw.as_normal_map = true
			nw.bump_strength = 6.0
			nw.generate_mipmaps = true
			nw.noise = fw
			t = nw
		"wellen_fein":                                      # feine, unregelmässige Kräusel (Bach, See): mehr Oktaven, weich
			var fw2 := FastNoiseLite.new()
			fw2.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
			fw2.frequency = 0.018
			fw2.fractal_type = FastNoiseLite.FRACTAL_FBM
			fw2.fractal_octaves = 5
			fw2.fractal_gain = 0.55
			var nw2 := NoiseTexture2D.new()
			nw2.width = 512
			nw2.height = 512
			nw2.seamless = true
			nw2.as_normal_map = true
			nw2.bump_strength = 3.0
			nw2.generate_mipmaps = true
			nw2.noise = fw2
			t = nw2
		"fall":                                             # Wasserfäden (in einer Richtung lang gezogen)
			var ff := FastNoiseLite.new()
			ff.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
			ff.frequency = 0.03
			ff.fractal_octaves = 4
			var nf := NoiseTexture2D.new()
			nf.width = 128
			nf.height = 256
			nf.seamless = true
			nf.normalize = true
			nf.noise = ff
			t = nf
		"tropfen":                                          # weiche runde Teilchen (Gischt)
			var g := Gradient.new()
			g.set_color(0, Color(1, 1, 1, 1))
			g.set_color(1, Color(1, 1, 1, 0))
			g.add_point(0.45, Color(1, 1, 1, 0.45))
			var gt := GradientTexture2D.new()
			gt.gradient = g
			gt.fill = GradientTexture2D.FILL_RADIAL
			gt.fill_from = Vector2(0.5, 0.5)
			gt.fill_to = Vector2(1.0, 0.5)
			gt.width = 64
			gt.height = 64
			t = gt
	_tex[key] = t
	return t


# ---- Himmel ---------------------------------------------------------------------------------------------------------------
func _process(dt: float) -> void:
	if main == null or main.sky_mat == null or not _sky_ready:
		return
	# die Wolken ziehen mit dem Wind (oben etwas schneller als unten): ~ 4 … 25 m/s
	var w := float(main.wind)
	var spd := (4.0 + w * 0.45) / 3.6 * 2.0
	_weg += Vector2(0.92, 0.38) * spd * dt
	if _weg.length() > 1.0e6:
		_weg = Vector2.ZERO
	main.sky_mat.set_shader_parameter("wolken_weg", _weg)
	if _haze_on and _dunst_mat != null:
		_dunst_mat.set_shader_parameter("weg", _weg * 0.15)


static func sonne_farbe(el_deg: float) -> Color:
	"""Farbe der Sonne oben in der Luft (Wolkenhöhe) nach der Luftmasse: mittags fast weiss, tief gelb-orange, am Horizont
	rot; die Wolken sehen sie noch bis ~3° unter dem Horizont"""
	var e := el_deg + 1.5
	var vis := smoothstep(-3.5, 0.0, e)
	var ee := maxf(e, 0.0)
	var am := 1.0 / (sin(deg_to_rad(ee)) + 0.50572 * pow(ee + 6.07995, -1.6364))
	am = minf(am, 40.0)
	var k := Vector3(0.03, 0.075, 0.16)                 # Luft + etwas Dunst (Aerosol)
	return Color(exp(-am * k.x), exp(-am * k.y), exp(-am * k.z)) * vis


func sky_tick() -> void:
	"""am Schluss von main._update_sky (alle 0,5 s, nach Farben, Licht & Nacht, Wetter): die Werte des Himmels"""
	var sm: ShaderMaterial = main.sky_mat
	if sm == null:
		return
	var st := stufe(main)
	if st == 0:
		if _sky_ready:
			sm.set_shader_parameter("atmo", 0.0)
			sm.set_shader_parameter("wolken_q", 0.0)
			_sky_ready = false
		_haze(false)
		return
	if not _sky_ready:
		sm.set_shader_parameter("wolken_tex", tex("wolken3d"))
		sm.set_shader_parameter("wolken_karte", tex("wolkenkarte"))
		_sky_ready = true
	var el: float = main.sun_el()
	var sun: DirectionalLight3D = main.sun
	var to_sun: Vector3 = sun.global_transform.basis.z.normalized()
	if el < -4.0:                                           # main dreht die Sonne nur bis -10°; Richtung aus der Höhe
		var flat := Vector3(to_sun.x, 0.0, to_sun.z).normalized()
		to_sun = (flat * cos(deg_to_rad(el)) + Vector3.UP * sin(deg_to_rad(el))).normalized()
	var cl := float(main.clouds())
	var w := str(main.weather)
	var day := clampf((el + 6.0) / 18.0, 0.0, 1.0)
	var sc := sonne_farbe(el)
	var dull := 1.0 - 0.55 * smoothstep(0.5, 1.0, cl)            # bedeckt: weniger direkte Sonne auf den Wolken
	var sl := sc * 1.75 * dull * (0.55 + 0.45 * smoothstep(-2.0, 6.0, el))     # nach Sonnenuntergang glühen die Wolken schwächer
	var top: Color = sm.get_shader_parameter("top_color")
	var hor: Color = sm.get_shader_parameter("horizon_color")
	if w == "cloudy" and day > 0.3:
		# bewölkt: mit echten Wolken bleiben die Lücken blau (main färbt den ganzen Himmel grau - das war für die flachen Wolken)
		var dusk := maxf(0.0, 1.0 - absf(el - 2.0) / 10.0) if el > -8.0 else 0.0
		var ce := cl * 0.4
		var k := maxf(0.02, day)
		top = Color(0.25, 0.45, 0.8).lerp(Color(0.55, 0.57, 0.6), ce) * k + Color(0.01, 0.015, 0.03) * (1.0 - k)
		hor = Color(0.7, 0.78, 0.88).lerp(Color(0.95, 0.65, 0.45), dusk).lerp(Color(0.7, 0.71, 0.72), ce * 0.8) * k + Color(0.02, 0.025, 0.04) * (1.0 - k)
		sm.set_shader_parameter("top_color", top)
		sm.set_shader_parameter("horizon_color", hor)
	var moon := float(main.moon) * (1.0 - day)
	var hl := (top * 0.9 + hor * 0.35) * (0.25 + 0.75 * day) + Color(0.012, 0.015, 0.024) + Color(0.03, 0.035, 0.045) * moon
	var bl := (Color(0.36, 0.37, 0.36) * day + hor * 0.25) * (1.0 - 0.35 * cl) + Color(0.006, 0.007, 0.01)
	if w in ["rain", "snow"]:
		hl = hl * 0.62
		bl = bl * 0.55
	sm.set_shader_parameter("atmo", 1.0)
	# Regen / Schnee / Nebel (alle Stufen): die bisherige geschlossene graue Decke – einzelne Wolken wirken dort falsch
	sm.set_shader_parameter("wolken_q", 0.0 if w in ["rain", "snow", "fog"] else float(st))
	sm.set_shader_parameter("sonne_dir", to_sun)
	sm.set_shader_parameter("sonne_licht", sl)
	sm.set_shader_parameter("himmel_licht", hl)
	sm.set_shader_parameter("boden_licht", bl)
	sm.set_shader_parameter("wolken_dicht", {"rain": 1.7, "snow": 1.5, "fog": 1.2, "cloudy": 1.15}.get(w, 1.0))
	sm.set_shader_parameter("dunst", 0.45 if w in ["clear", "cloudy"] else 0.2)
	for wr in _wasser:                                      # Himmel im Spiegel von See und Bach (Normal; Hoch / Ultra: SSR)
		var wm = wr.get_ref()
		if wm != null:
			wm.set_shader_parameter("spiegel", 0.0 if fwd() and st >= 2 else 1.0)   # Hoch / Ultra: echte Spiegelung (SSR von Godot)
			wm.set_shader_parameter("gl", 0.0 if fwd() else 1.0)
			wm.set_shader_parameter("helfer_ebene", int(main.HELPER_LAYER))
			wm.set_shader_parameter("sonne_dir", to_sun)
			wm.set_shader_parameter("sonne_licht", sl * (1.0 - float(main.sun_behind_hills())) * smoothstep(-0.5, 2.0, el) * (1.0 - 0.8 * cl))
			wm.set_shader_parameter("sky_top", top)
			wm.set_shader_parameter("sky_hor", hor)
	var d_ok: bool = st >= dunst_ab and (dunst_msaa2 or not (fwd() and main.get_viewport().msaa_3d == Viewport.MSAA_2X))
	_haze(d_ok and str(main.scene) == "bergtal" and w in ["clear", "cloudy"] and el > -8.0, st, top, hor, sl, to_sun)


func _haze(on: bool, st := 0, top := Color.BLACK, hor := Color.BLACK, sl := Color.BLACK, to_sun := Vector3.UP) -> void:
	"""Dunst über dem Bergtal: unten dicht, oben klar, morgens am meisten, abends etwas (taldunst.gdshader, nur die grosse
	Ansicht). Die Kameras von MoveEye behalten ihren Nebel aus dem Wetter: ihre Bilder werden nicht milchig."""
	if not on:
		if _dunst != null:
			_dunst.visible = false
		if _haze_vol != null:
			_haze_vol.visible = false
		_haze_on = false
		return
	var bt = main.scenes.data.get("bergtal", null) if main.scenes != null else null
	if bt == null or bt.get("tal") == null or not is_instance_valid(bt.tal):
		return
	var h := float(main.hour())
	var morgen := smoothstep(4.5, 6.5, h) * (1.0 - smoothstep(8.5, 11.0, h))
	var abend := smoothstep(18.0, 20.5, h) * (1.0 - smoothstep(21.5, 23.0, h))
	var see_y: float = bt.W(Vector3(-60.0, bt.H(-60.0, -390.0), -390.0)).y
	# (kein eigener Wert für env.fog_aerial_perspective mehr: der gälte auch für die Kameras von MoveEye - deren Bilder bleiben
	# wie bisher, der Dunst liegt nur in der grossen Ansicht)
	_haze_on = true
	if _dunst == null:
		_dunst = MeshInstance3D.new()
		var qm := QuadMesh.new()
		_dunst.mesh = qm
		_dunst_mat = ShaderMaterial.new()
		_dunst_mat.shader = load("res://shaders/taldunst.gdshader")
		_dunst_mat.set_shader_parameter("noise_tex", main.noise_tex)
		_dunst_mat.render_priority = 100
		_dunst.material_override = _dunst_mat
		_dunst.layers = main.HELPER_LAYER | main.FOTO_LAYER      # (window and the saved photo of the photo mode)
		_dunst.custom_aabb = AABB(Vector3.ONE * -1.0e5, Vector3.ONE * 2.0e5)
		_dunst.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		main.add_child(_dunst)
	_dunst.visible = true
	# Ultra hat dazu den Volumen-Nebel (unten): die Fläche dort nur noch schwach, sonst wird das Tal weiss
	_dunst_mat.set_shader_parameter("dichte", (0.0004 + 0.0026 * morgen + 0.0008 * abend) * (0.35 if st >= 3 else 1.0))
	_dunst_mat.set_shader_parameter("gl", 0.0 if fwd() else 1.0)
	_dunst_mat.set_shader_parameter("boden_y", see_y)
	_dunst_mat.set_shader_parameter("hoehe", 60.0 + 25.0 * morgen)
	_dunst_mat.set_shader_parameter("farbe", (hor * 0.8 + top * 0.2) * 0.92)
	_dunst_mat.set_shader_parameter("sonne", sl * 0.28 * (morgen + abend * 0.8 + 0.15))
	_dunst_mat.set_shader_parameter("sonne_dir", to_sun)
	if st >= 3:
		if _haze_vol == null:
			_haze_vol = FogVolume.new()
			_haze_vol.shape = RenderingServer.FOG_VOLUME_SHAPE_BOX
			var fm := FogMaterial.new()
			fm.albedo = Color(0.9, 0.92, 0.95)
			fm.edge_fade = 0.6
			fm.height_falloff = 0.025
			_haze_vol.material = fm
			main.add_child(_haze_vol)
		_haze_vol.visible = true
		_haze_vol.size = Vector3(2600.0, 320.0, 2600.0)
		var c: Vector3 = bt.W(Vector3(0.0, 0.0, -200.0))
		_haze_vol.global_position = Vector3(c.x, see_y + 120.0, c.z)
		(_haze_vol.material as FogMaterial).density = 0.00012 + 0.0006 * morgen + 0.00025 * abend
	elif _haze_vol != null:
		_haze_vol.visible = false


# ---- Wasser (Bergtal) -----------------------------------------------------------------------------------------------------
static var _bach_sh: Shader
static var _wasser: Array = []          # WeakRef auf die Wasser-Materialien (Himmel im Spiegel, sky_tick)


static func wasser_merken(mt: ShaderMaterial) -> void:
	"""See / Bach: bekommt in sky_tick die Farben des Himmels (Spiegel in Normal)"""
	_wasser = _wasser.filter(func(w): return w.get_ref() != null)
	_wasser.append(weakref(mt))
static var _fall_sh: Shader


static func bach_material(m, winter: bool) -> ShaderMaterial:
	"""Bach mit Strömung: UV = (quer in m, längs in m), UV2 = (-1 Ufer links … 1 Ufer rechts, steil 0 … 1)"""
	if _bach_sh == null:
		_bach_sh = load("res://shaders/bach.gdshader")
	var mt := ShaderMaterial.new()
	mt.shader = _bach_sh
	mt.set_shader_parameter("noise_tex", m.noise_tex)
	mt.set_shader_parameter("wellen", tex("wellen_fein"))
	mt.set_shader_parameter("winter", 1.0 if winter else 0.0)
	wasser_merken(mt)
	return mt


static func fall_material(m, breite: float, hoehe: float, winter: bool, meter := false) -> ShaderMaterial:
	"""Wasserfall auf einer QuadMesh (UV 0 … 1, oben v = 0): Wasserfäden fallen, Schleier, unten Gischt"""
	if _fall_sh == null:
		_fall_sh = load("res://shaders/wasserfall.gdshader")
	var mt := ShaderMaterial.new()
	mt.shader = _fall_sh
	mt.set_shader_parameter("faden_tex", tex("fall"))
	mt.set_shader_parameter("noise_tex", m.noise_tex)
	mt.set_shader_parameter("groesse", Vector2(breite, hoehe))
	mt.set_shader_parameter("v_meter", 1.0 if meter else 0.0)    # Tuffwasserfall: v schon in m
	mt.set_shader_parameter("winter", 1.0 if winter else 0.0)
	return mt


static func fall_band(bt, top: Vector2, bot: Vector2, breite: float, ab := 0.35) -> ArrayMesh:
	"""Wasserfall-Band, das der Wand folgt (Tal-Koordinaten): nie über der Kante in der Luft, unten etwas breiter;
	UV wie eine QuadMesh (v = 0 oben)"""
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var d := (bot - top).normalized()
	var q := Vector2(-d.y, d.x)
	var n := maxi(6, int(top.distance_to(bot) / 1.5))
	var pts := []
	var len := 0.0
	for i in range(n + 1):
		var c := top.lerp(bot, float(i) / n)
		var y := -INF
		for o in [-0.5, 0.0, 0.5]:
			y = maxf(y, bt.H(c.x + q.x * breite * o, c.y + q.y * breite * o))
		if i > 0:
			y = minf(y, float(pts[i - 1][1].y) - 0.02)              # Wasser fällt immer
			len += Vector2(c.distance_to(pts[i - 1][0]), y - float(pts[i - 1][1].y)).length()
		pts.append([c, Vector3(c.x + d.x * ab, y + ab, c.y + d.y * ab), len])
	for i in range(n):
		var quad := []
		for e in [[i, -1.0], [i, 1.0], [i + 1, 1.0], [i + 1, -1.0]]:
			var pt: Array = pts[e[0]]
			var v: float = float(pt[2]) / maxf(len, 0.1)
			var hw: float = breite * 0.5 * (1.0 + 0.5 * v) * float(e[1])
			quad.append([pt[1] + Vector3(q.x * hw, 0, q.y * hw), Vector2(0.5 + 0.5 * float(e[1]), v)])
		var nm := Vector3(d.x, 0.35, d.y).normalized()
		for k in [0, 1, 2, 0, 2, 3]:
			st.set_normal(nm)
			st.set_uv(quad[k][1])
			st.add_vertex(quad[k][0])
	return st.commit()


static func gischt(amount: int, box: Vector3, groesse: float) -> CPUParticles3D:
	"""eine Wolke feiner Tröpfchen am Fuss eines Wasserfalls (weich, langsam aufsteigend und zerfliessend)"""
	var sp := CPUParticles3D.new()
	sp.amount = amount
	sp.lifetime = 3.2
	sp.preprocess = 3.0
	sp.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	sp.emission_box_extents = box
	sp.direction = Vector3(0, 1, 0)
	sp.spread = 75.0
	sp.initial_velocity_min = 0.6
	sp.initial_velocity_max = 2.2
	sp.gravity = Vector3(0.25, -0.35, 0)
	sp.damping_min = 0.4
	sp.damping_max = 0.9
	sp.scale_amount_min = 0.5
	sp.scale_amount_max = 1.3
	var cv := Curve.new()
	cv.add_point(Vector2(0.0, 0.4))
	cv.add_point(Vector2(0.4, 1.0))
	cv.add_point(Vector2(1.0, 1.6))
	sp.scale_amount_curve = cv
	var gr := Gradient.new()
	gr.set_color(0, Color(1, 1, 1, 0.0))
	gr.set_color(1, Color(1, 1, 1, 0.0))
	gr.add_point(0.15, Color(1, 1, 1, 0.32))
	gr.add_point(0.6, Color(1, 1, 1, 0.16))
	sp.color_ramp = gr
	var qm := QuadMesh.new()
	qm.size = Vector2(groesse, groesse)
	var pm := StandardMaterial3D.new()
	pm.albedo_texture = tex("tropfen")
	pm.albedo_color = Color(0.93, 0.95, 0.97, 1.0)
	pm.vertex_color_use_as_albedo = true
	pm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	pm.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	pm.shading_mode = BaseMaterial3D.SHADING_MODE_PER_VERTEX
	pm.disable_receive_shadows = true
	pm.roughness = 1.0
	qm.material = pm
	sp.mesh = qm
	sp.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return sp


func info() -> Dictionary:
	var sm: ShaderMaterial = main.sky_mat if main != null else null
	return {"stufe": stufe(main), "himmel": _sky_ready, "wolken_q": float(sm.get_shader_parameter("wolken_q")) if sm != null and sm.get_shader_parameter("wolken_q") != null else 0.0,
			"dunst_tal": _haze_on, "dunst_volumen": _haze_vol != null and _haze_vol.visible}
