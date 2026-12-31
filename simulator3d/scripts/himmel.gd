extends Node
## «Neuer Himmel» (Nr. haeuser-3, haeuser-5): echte Wolken mit Form, hellen Rändern und Schatten in allen Grafikstufen (auch
## «einfach» und Lite); bewölkt mit blauen Lücken, Regen mit tiefen dunklen Wolken und Schleiern, Gewitter mit Türmen, Schnee und
## Nebel grau; Abend- und Morgenrot in allen Welten.
##
## Eine Fläche ganz hinten im Bild (himmel.gdshader) auf den Ebenen der Helfer und der Fotos: die Kameras von MoveEye und das
## Wärmebild sehen sie nie. Der alte Himmel (sky.gdshader) läuft dahinter unverändert weiter und gibt das Umgebungslicht; darum wird
## hier nie in main.env oder main.sky_mat geschrieben. Nur die Sonne bekommt in der Dämmerung Farbe (nicht im Bergtal und nicht in
## den Kapiteln, die machen es selbst).
##
## Aus (alles wie früher): Start mit --quality (Prüfstand, Erkennungstest), MW_HIMMEL=alt, laufender Testlauf oder Prüfstand.
## Test: werkzeuge/himmel_test.gd, Bilder und Rechenzeit: werkzeuge/himmel_bilder.gd

const Natur = preload("res://scripts/grafik_natur.gd")
const Wetter = preload("res://scripts/wetter.gd")
const SCHATTEN_WEIT := 200.0
# Wetter: [menge, bank, decke, decke_hell, decke_form, fetzen, schleier, tuerme, nebel, kontrast]
const WETTER := {
	"clear": [0.56, 0.0, 0.0, 1.0, 0.5, 0.0, 0.0, 0.0, 0.0, 1.0],
	"cloudy": [0.8, 1.0, 0.0, 1.0, 0.5, 0.0, 0.0, 0.0, 0.0, 1.0],
	"rain": [0.9, 1.0, 1.0, 0.6, 1.35, 1.0, 1.0, 0.0, 0.0, 0.8],
	"thunder": [0.9, 1.0, 1.0, 0.5, 1.3, 0.9, 0.7, 1.0, 0.0, 1.0],
	"snow": [0.9, 1.0, 1.0, 1.06, 0.25, 0.0, 0.0, 0.0, 0.0, 0.5],
	"fog": [0.5, 0.0, 0.0, 1.0, 0.3, 0.0, 0.0, 0.0, 1.0, 0.5]}
const FELDER := ["menge", "bank", "decke", "decke_hell", "decke_form", "fetzen", "schleier", "tuerme", "nebel", "kontrast"]
# Werte, die ohne Änderung vom alten Himmel übernommen werden
const GLEICH := ["ground_color", "energy", "cloud_cover", "night", "moon_phase", "moon_dir", "star_lim", "star_rot", "milky", "dusk_band",
		"contrails", "rays"]
const BACK_TEILE := 24                 # so viele Bilder lang wird gerechnet (kein langer Ruck auf schwachen Geräten)

static var _bilder: Array = []         # [Streifen, Feld] - einmal pro Sitzung

var main
var flaeche: MeshInstance3D
var mat: ShaderMaterial
var glut: MeshInstance3D               # Gipfelglühen (himmel_glut.gdshader), nur in der Dämmerung
var glut_mat: ShaderMaterial
var abendrot := 0.0                    # 0 … 1, wie stark Abend- oder Morgenrot gerade ist (Test)
var _an := false
var _t := 0.0
var _weg := 0.0
var _back: Array = []                  # beim Rechnen: [SubViewport, ColorRect] je Bild
var _schritt := -1
var _fertig := false
var _farbe_roh := Color.WHITE          # Sonne ohne Abendlicht
var _farbe_ich := Color(-1, 0, 0)      # was hier zuletzt gesetzt wurde
var _kraft_roh := 0.0
var _kraft_ich := -1.0
var _schatten_roh := -1.0


func _ready() -> void:
	process_priority = 100               # nach main und allen anderen: liest nur ab


func an() -> bool:
	if main == null or main.sky_mat == null or main.env == null:
		return false
	if "--quality" in OS.get_cmdline_args() or "--quality" in OS.get_cmdline_user_args() or OS.get_environment("MW_HIMMEL") == "alt":
		return false
	if main.get("testrun") != null and main.testrun.running:
		return false
	if main.get("pruef") != null and main.pruef.running:
		return false
	return true


func wetter_art() -> String:
	var w := str(main.weather)
	if w == "rain" and (bool(main.thunder) or (float(main.storm_t) > 0.0 and main.now() - float(main.storm_t) > 60.0)):   # wie main._lightning
		return "thunder"
	return w if WETTER.has(w) else "clear"


func _process(dt: float) -> void:
	_t -= dt
	if _t <= 0.0:
		_t = 0.25
		var a: bool = an() and main.sky_mat.get_shader_parameter("top_color") != null      # (erst nach dem ersten main._update_sky)
		if a != _an:
			_an = a
			if not a:
				_aus()
		if _an:
			if flaeche == null:
				_bauen()
			_werte()
			flaeche.visible = _fertig
	if not _an:
		return
	if not _fertig:
		_rechnen()
	if flaeche == null:
		return
	_weg += (4.0 + float(main.wind) * 0.45) / 3.6 * 2.0 * dt
	if _weg > 4.0e5:
		_weg = 0.0
	mat.set_shader_parameter("weg", _weg)
	mat.set_shader_parameter("energy", main.sky_mat.get_shader_parameter("energy"))
	mat.set_shader_parameter("blitz", float(main._flash_boost))
	_abendlicht()


func _exit_tree() -> void:
	_rechnen_weg()


# ---- Fläche und Wolkenbilder ----------------------------------------------------------------------------------------
func _bauen() -> void:
	flaeche = MeshInstance3D.new()
	flaeche.name = "himmel_flaeche"
	flaeche.mesh = QuadMesh.new()
	mat = ShaderMaterial.new()
	mat.shader = load("res://shaders/himmel.gdshader")
	mat.render_priority = 127             # als Letztes der festen Dinge: nur wo noch Himmel ist, wird gerechnet
	mat.set_shader_parameter("gl", 0.0 if Natur.fwd() else 1.0)
	mat.set_shader_parameter("wind_dir", Wetter.WIND_DIR.normalized())
	flaeche.material_override = mat
	flaeche.layers = int(main.HELPER_LAYER) | int(main.FOTO_LAYER)
	flaeche.custom_aabb = AABB(Vector3.ONE * -1.0e5, Vector3.ONE * 2.0e5)
	flaeche.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	flaeche.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	flaeche.visible = false
	main.add_child(flaeche)
	if not _bilder.is_empty():
		_einsetzen()


func _einsetzen() -> void:
	mat.set_shader_parameter("streifen", _bilder[0])
	mat.set_shader_parameter("feld", _bilder[1])
	mat.set_shader_parameter("wolken_da", 1.0)
	_fertig = true


func _rechnen() -> void:
	"""die beiden Wolkenbilder Stück für Stück zeichnen lassen, dann als normale Bilder (mit Verkleinerungen) übernehmen"""
	if DisplayServer.get_name() == "headless":        # ohne Bild gibt es nichts zu zeichnen
		_fertig = true
		return
	if _back.is_empty():
		for i in range(2):
			var g := Vector2i(1024, 768) if i == 0 else Vector2i(512, 512)
			var v := SubViewport.new()
			v.size = g
			v.disable_3d = true
			v.transparent_bg = true
			v.render_target_clear_mode = SubViewport.CLEAR_MODE_ONCE
			v.render_target_update_mode = SubViewport.UPDATE_DISABLED
			var m := ShaderMaterial.new()
			m.shader = load("res://shaders/himmel_backen.gdshader")
			m.set_shader_parameter("teil", i)
			m.set_shader_parameter("groesse", Vector2(g))
			var r := Polygon2D.new()
			r.material = m
			v.add_child(r)
			add_child(v)
			_back.append([v, r])
		_schritt = 0
	if _schritt < BACK_TEILE:
		for b in _back:
			var v: SubViewport = b[0]
			var h := float(v.size.y) / BACK_TEILE
			var y0 := floorf(_schritt * h)
			var y1 := floorf((_schritt + 1) * h)
			(b[1] as Polygon2D).polygon = PackedVector2Array([Vector2(0, y0), Vector2(v.size.x, y0), Vector2(v.size.x, y1), Vector2(0, y1)])
			v.render_target_update_mode = SubViewport.UPDATE_ONCE
		_schritt += 1
		return
	if _schritt < BACK_TEILE + 2:         # das letzte Stück sicher fertig zeichnen lassen
		_schritt += 1
		return
	var neu: Array = []
	for b in _back:
		var im: Image = (b[0] as SubViewport).get_texture().get_image()
		if im == null or im.is_empty():
			return
		im.generate_mipmaps()
		neu.append(ImageTexture.create_from_image(im))
	_bilder = neu
	_rechnen_weg()
	_einsetzen()


func _rechnen_weg() -> void:
	for b in _back:
		if is_instance_valid(b[0]):
			(b[0] as Node).queue_free()
	_back.clear()


# ---- Werte ----------------------------------------------------------------------------------------------------------
func _werte() -> void:
	"""alle 0,25 s: Farben und Lage vom alten Himmel ablesen, Wetter und Licht der Wolken dazu"""
	var sm: ShaderMaterial = main.sky_mat
	for k in GLEICH:
		var v = sm.get_shader_parameter(k)
		if v != null:
			mat.set_shader_parameter(k, v)
	var moon_v = sm.get_shader_parameter("moon_vis")
	mat.set_shader_parameter("moon_vis", maxf(0.0, float(moon_v)) if moon_v != null else 0.0)
	var star_v = sm.get_shader_parameter("star_vis")
	mat.set_shader_parameter("star_vis", maxf(0.0, float(star_v)) if star_v != null else 0.0)
	var el: float = main.sun_el()
	var sun: DirectionalLight3D = main.sun
	var zur: Vector3 = sun.global_transform.basis.z.normalized()
	if el < -4.0:                                       # main dreht die Sonne nur bis -10°
		var flach := Vector3(zur.x, 0.0, zur.z).normalized()
		zur = (flach * cos(deg_to_rad(el)) + Vector3.UP * sin(deg_to_rad(el))).normalized()
	var cl := float(main.clouds())
	var day := clampf((el + 6.0) / 18.0, 0.0, 1.0)
	var w := wetter_art()
	var klar := 1.0 if w in ["clear", "cloudy"] else 0.0
	var top: Color = sm.get_shader_parameter("top_color")
	var hor: Color = sm.get_shader_parameter("horizon_color")
	if w == "cloudy" and day > 0.3 and Natur.stufe(main) == 0:
		# wie grafik_natur.gd ab Normal: die Lücken zwischen den Wolken sind blau
		var ce := cl * 0.4
		var dk := maxf(0.02, day)
		var dusk := maxf(0.0, 1.0 - absf(el - 2.0) / 10.0)
		top = Color(0.25, 0.45, 0.8).lerp(Color(0.55, 0.57, 0.6), ce) * dk + Color(0.01, 0.015, 0.03) * (1.0 - dk)
		hor = Color(0.7, 0.78, 0.88).lerp(Color(0.95, 0.65, 0.45), dusk).lerp(Color(0.7, 0.71, 0.72), ce * 0.8) * dk + Color(0.02, 0.025, 0.04) * (1.0 - dk)
	if klar > 0.0:                                       # kräftigeres Blau, gleich hell
		top = top.lerp(Color(0.17, 0.46, 0.88) * day + top * (1.0 - day), 0.75)
	mat.set_shader_parameter("top_color", top)
	mat.set_shader_parameter("horizon_color", hor)
	mat.set_shader_parameter("sonne_dir", zur)
	var scheibe: bool = sun.visible and sun.sky_mode != DirectionalLight3D.SKY_MODE_LIGHT_ONLY
	mat.set_shader_parameter("sonne_an", clampf(sun.light_energy, 0.0, 2.0) * (0.0 if w in ["fog", "rain", "thunder", "snow"] else 1.0) if scheibe else 0.0)
	mat.set_shader_parameter("sonne_farbe", sun.light_color)
	var sl := Natur.sonne_farbe(el) * 1.05 * (0.5 + 0.5 * smoothstep(-2.0, 6.0, el)) * (1.0 if klar > 0.0 else 0.45)
	var mond := float(main.moon) * (1.0 - day)
	var hl := (top * 0.75 + hor * 0.4) * (0.25 + 0.75 * day) + Color(0.012, 0.015, 0.024) + Color(0.03, 0.035, 0.045) * mond
	var bl := (Color(0.42, 0.43, 0.45) * day + hor * 0.25) * (1.0 - 0.2 * cl) + Color(0.006, 0.007, 0.01)
	mat.set_shader_parameter("sonne_licht", sl)
	var blau := smoothstep(-13.0, -5.0, el) * (1.0 - smoothstep(-4.0, 0.0, el)) * klar * (1.0 - cl * 0.5)
	hl += Color(0.07, 0.1, 0.19) * blau                  # blaue Stunde: Wolken blaugrau
	mat.set_shader_parameter("himmel_licht", hl)
	mat.set_shader_parameter("boden_licht", bl)
	# Abendrot / Morgenrot auf den Unterseiten: am stärksten bei Sonne -2° … 3°, keines bei Regen, Schnee, Nebel, dichter Decke
	abendrot = smoothstep(-6.5, -1.5, el) * (1.0 - smoothstep(2.0, 9.0, el)) * klar * (1.0 - cl * 0.6)
	var ton := Color(1.0, 0.42, 0.34).lerp(Color(1.0, 0.5, 0.2), smoothstep(-2.0, 4.0, el))
	ton = Color(0.15, 0.2, 0.38).lerp(ton, smoothstep(-4.6, -2.0, el))
	mat.set_shader_parameter("glut", ton * abendrot)
	mat.set_shader_parameter("rot", abendrot)
	mat.set_shader_parameter("leicht", Natur.stufe(main) == 0)
	# am Tag im Mittel so hell wie der alte Himmel (gemessen mit himmel_bilder.gd --vergleich)
	var gleich: float = ({"clear": 0.82, "cloudy": 0.92} if Natur.stufe(main) == 0 else {"clear": 0.85}).get(w, 1.0)
	mat.set_shader_parameter("ausgleich", lerpf(1.0, gleich, smoothstep(5.0, 15.0, el)))
	mat.set_shader_parameter("blau", blau)
	mat.set_shader_parameter("dunst", 0.45 if klar > 0.0 else 0.2)
	mat.set_shader_parameter("nebel_farbe", main.env.fog_light_color)
	mat.set_shader_parameter("nebel_k", clampf(main.env.fog_sky_affect, 0.0, 1.0) if main.env.fog_enabled else 0.0)
	_gipfel(el, zur)
	var ws: Array = WETTER[w]
	for i in range(FELDER.size()):
		mat.set_shader_parameter(FELDER[i], float(ws[i]))


func _gipfel(el: float, zur: Vector3) -> void:
	"""Gipfelglühen: morgens zuerst die Spitzen rosa, dann weiter hinunter und orange; abends umgekehrt"""
	var k := smoothstep(-4.5, -1.0, el) * (1.0 - smoothstep(4.0, 10.0, el)) * abendrot / maxf(0.01, maxf(abendrot, 0.5))
	var geht: bool = Natur.stufe(main) > 0 and not (Natur.fwd() and main.get_viewport().msaa_3d == Viewport.MSAA_2X)   # wie grafik_natur._haze
	if k < 0.01 or not geht:
		if glut != null:
			glut.visible = false
		return
	if glut == null:
		glut = MeshInstance3D.new()
		glut.name = "himmel_gipfel"
		glut.mesh = QuadMesh.new()
		glut_mat = ShaderMaterial.new()
		glut_mat.shader = load("res://shaders/himmel_glut.gdshader")
		glut_mat.render_priority = 90                 # vor dem Taldunst (100)
		glut_mat.set_shader_parameter("gl", 0.0 if Natur.fwd() else 1.0)
		glut.material_override = glut_mat
		glut.layers = int(main.HELPER_LAYER) | int(main.FOTO_LAYER)
		glut.custom_aabb = AABB(Vector3.ONE * -1.0e5, Vector3.ONE * 2.0e5)
		glut.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		glut.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		main.add_child(glut)
	glut.visible = _fertig
	var y0: float = main.head.global_position.y if main.head != null else 0.0
	var tief := smoothstep(-4.0, 5.0, el)                  # so weit reicht das Licht schon hinunter
	glut_mat.set_shader_parameter("unten", y0 + lerpf(170.0, 25.0, tief))
	glut_mat.set_shader_parameter("oben", y0 + lerpf(420.0, 200.0, tief))
	glut_mat.set_shader_parameter("sonne_dir", zur)
	var ton := Color(1.0, 0.36, 0.42).lerp(Color(1.0, 0.44, 0.2), smoothstep(-0.5, 3.0, el))
	if float(main.hour()) >= 12.0:
		ton = Color(1.0, 0.33, 0.3).lerp(Color(1.0, 0.42, 0.16), smoothstep(-2.0, 1.5, el))
	glut_mat.set_shader_parameter("farbe", ton)
	glut_mat.set_shader_parameter("kraft", 0.34 * k)
	glut_mat.set_shader_parameter("dunst", clampf(float(main.env.fog_density) * 0.5, 0.0, 0.002))


# ---- Abendlicht in der Landschaft ------------------------------------------------------------------------------------
func abendlicht_hier() -> bool:
	"""das Bergtal und die Kapitel färben die Sonne selbst"""
	return _an and str(main.scene) != "bergtal" and not (main.kit != null and bool(main.kit.running))


func _abendlicht() -> void:
	"""Sonne über dem Land: morgens zuerst rosa, dann orange, abends orange-rot; knapp unter dem Horizont trifft sie nur noch, was
	zur Sonne schaut (Gipfel). main setzt Farbe und Stärke alle 0,5 s neu: der Wert von dort ist immer der Ausgangspunkt"""
	var sun: DirectionalLight3D = main.sun
	var el: float = main.sun_el()
	var k := 0.0
	if abendlicht_hier() and str(main.weather) in ["clear", "cloudy"] and el > -5.0 and el < 7.0:
		k = clampf(1.0 - absf(el - 1.0) / 6.0, 0.0, 1.0) * (1.0 - 0.8 * float(main.clouds()))
	if k <= 0.0:
		_sonne_zurueck()
		return
	if sun.light_color != _farbe_ich:
		_farbe_roh = sun.light_color
	if sun.light_energy != _kraft_ich:
		_kraft_roh = sun.light_energy
	var ton := Color(1.0, 0.4, 0.18)
	if float(main.hour()) < 12.0:
		ton = Color(1.0, 0.45, 0.55).lerp(Color(1.0, 0.5, 0.22), smoothstep(-1.0, 3.5, el))
	sun.light_color = _farbe_roh.lerp(ton, k * 0.8)
	_farbe_ich = sun.light_color
	var kraft := _kraft_roh
	if el < 0.0 and el > -4.5:
		kraft = maxf(kraft, 0.12 * k * (1.0 - float(main.sun_behind_hills())))
	sun.light_energy = kraft
	_kraft_ich = sun.light_energy
	# lange Schatten (nicht «einfach» / Lite)
	if k > 0.3 and Natur.stufe(main) > 0:
		if _schatten_roh < 0.0 and sun.directional_shadow_max_distance < SCHATTEN_WEIT:
			_schatten_roh = sun.directional_shadow_max_distance
			sun.directional_shadow_max_distance = SCHATTEN_WEIT
	else:
		_schatten_zurueck()


func _schatten_zurueck() -> void:
	if _schatten_roh > 0.0:
		if main.sun.directional_shadow_max_distance == SCHATTEN_WEIT:
			main.sun.directional_shadow_max_distance = _schatten_roh
		_schatten_roh = -1.0


func _sonne_zurueck() -> void:
	if _farbe_ich.r >= 0.0:
		if main.sun.light_color == _farbe_ich:
			main.sun.light_color = _farbe_roh
		if main.sun.light_energy == _kraft_ich:
			main.sun.light_energy = _kraft_roh
		_farbe_ich = Color(-1, 0, 0)
		_kraft_ich = -1.0
	_schatten_zurueck()


func _aus() -> void:
	abendrot = 0.0
	_sonne_zurueck()
	for f in [flaeche, glut]:
		if f != null:
			f.visible = false


func info() -> Dictionary:
	return {"an": _an, "fertig": _fertig, "wetter": wetter_art(), "abendrot": snappedf(abendrot, 0.01), "weg": snappedf(_weg, 1.0)}
