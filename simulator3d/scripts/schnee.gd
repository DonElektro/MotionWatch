extends Node3D
## «Tiefer Schnee» (Nr. haeuser-3, Punkt 2): eine Schneefläche über dem Boden mit Verwehungen, Spuren und Flocken im Wind.
## Nur im Fenster: alles liegt auf main.HELPER_LAYER | main.FOTO_LAYER. Die Kameras von MoveEye und das Wärmebild sehen den Schnee
## wie früher. main.ground_y ändert sich nie: die Figur steht auf dem Boden und steckt darum von selbst im Schnee.
##
## Karte: 128 × 128 Punkte alle 0,5 m rund um die Figur (sonst um die Kamera), umlaufend; beim Gehen kommen nur neue Reihen dazu.
## Je Punkt: Boden, Anteil der offenen Tiefe (höchstens 12 cm), Verwehung an Wänden, Hecken und in Mulden (zusammen höchstens
## 45 cm), Schatten am Fuss. Spuren: zweite Karte, 512 × 512 Punkte zu 5 cm, dazu die letzten Abdrücke zum Neuzeichnen.
## Leichte Fassung (quality.gd lite: Pi, Handy, Browser, schwache PCs): kleineres Netz bis 12 m, 900 Flocken, ohne Glitzern und ohne
## Rand an den Spuren (vom Besitzer so bestätigt).
## Aus (alles wie früher): --quality, MW_SCHNEE=alt, laufender Testlauf oder Prüfstand.
## Test: werkzeuge/schnee_test.gd, Bilder: werkzeuge/schnee_bilder.gd

const Natur = preload("res://scripts/grafik_natur.gd")
const Wetter = preload("res://scripts/wetter.gd")
const Hang = preload("res://scripts/erkunden_hang.gd")
const Anim = preload("res://scripts/anim_mensch.gd")
const Quality = preload("res://scripts/quality.gd")
const ZELLE := 0.5
const OFFEN := 0.12                    # m: höchste Tiefe auf offener Fläche
const HOECHST := 0.45                  # m: höchste Tiefe überhaupt (Knie)
const WAND := 0.35                     # m: Verwehung am Fuss einer Wand
const WEG_K := 0.25                    # auf Wegen und Strassen: höchstens 3 cm
const STEIL_A := 0.6                   # Steigung: ab hier wird es weniger, ab STEIL_B (gut 40°) nichts mehr
const STEIL_B := 0.85
const GROB := 2.0                      # m: Raster für Mulden, Hang, Wasser
const SPUR_M := 25.6
# Fassungen: Punkte der Karte je Seite, Reichweite m, Auslauf m, Netz aussen, feines Netz, Punkte der Spurkarte, Flocken, Körner beim Schneefegen
const LEICHT := {"n": 64, "weit": 12.0, "auslauf": 4.0, "aussen": 49, "innen": 0, "spur": 256, "flocken": 760, "koerner": 140}
const NORMAL := {"n": 128, "weit": 30.0, "auslauf": 8.0, "aussen": 129, "innen": 121, "spur": 512, "flocken": 4000, "koerner": 800}
const HOCH := {"n": 128, "weit": 30.0, "auslauf": 8.0, "aussen": 129, "innen": 201, "spur": 512, "flocken": 8000, "koerner": 1600}
const VOLL := 100.0                    # Schneefall-Uhr: nach so viel ist eine Spur wieder zugeschneit ...
const VOLL_S := 600.0                  # ... bei mittlerem Schneefall (8 mm/h) nach 10 Minuten, bei stärkerem schneller
const SPUR_MAX := 1500
const INNEN := 0.05                    # m: Maschen des feinen Netzes, gleich wie die Spurkarte
const BUDGET_US := 3000                # höchstens so lange je Bild an der Karte rechnen
const KASTEN := [Vector3(5, 4.5, 5), Vector3(14, 10, 14), Vector3(36, 18, 36), Vector3(26, 1, 26)]
const KASTEN_LEICHT := [Vector3(4, 3.6, 4), Vector3(9, 7, 9), Vector3(22, 12, 22), Vector3(14, 1, 14)]
const DINGE := "res://scripts/schnee_dinge.gd"

var main
var deckung := 0.0
var offen := 0.0                       # m
var verweh := 0.0
var dinge = null                       # schnee_dinge.gd (Schicht auf festen Dingen), wenn vorhanden
var _an := false
var _t := 0.0
var _key := ""
var _rausch := FastNoiseLite.new()
var _f: Dictionary = NORMAL           # die Fassung, die gerade gebaut ist
var N: int = 128
var SPUR_N: int = 512
var fegen := 0.0                       # Schneefegen 0 … 1 (Wind ab etwa 20 km/h über losem Schnee)
var _fegen_weg := 0.0
var _fuell := 0.0                      # Schneefall-Uhr
var _kopf_r := Vector2(1.5, 2.6)       # MoveEye: so weit bleibt es frei (fährt der Mover, weniger)
var _rad_t := 0.0
var _rad := {}                         # wer -> letzter Ort (Fahrspuren, Schritte ohne anim_spuren)
var _haeuser: Array = []               # Hindernisse, die Häuser sind
var _innenraeume: Array = []           # [Mitte, halbe Grösse, Drehung]: begehbare Häuser
var _tueren: Array = []                # [Mitte, nach aussen, halbe Breite]
var _k := PackedFloat32Array()         # Karte, umlaufend, 4 Zahlen je Punkt
var _mitte := Vector2i.ZERO            # Zelle in der Mitte der geladenen Karte
var _da := false
var _bau := PackedFloat32Array()       # die nächste Karte, Reihe für Reihe
var _bau_mitte := Vector2i.ZERO
var _bau_z := -1
var _y0 := 0.0
var _tex: ImageTexture
var _grob := {}                        # Vector2i -> [Boden, Mulde, Hang-Anteil, Wasser]
var _grob_h := {}
var _nahe := {}                        # Vector2i (4 m) -> Hindernisse
var _wege := {}                        # Vector2i (4 m) -> [[a, b, halbe Breite] …], Welt x / z: Wege und Strassen
var _linien: Array = []                # [Linie (Welt x / z), halbe Breite]: alle Wege der Welt; _wege nur die in der Nähe
var _wege_mitte := Vector2.INF
var _bt = null
var _strasse := INF
var _hohl: Array = []                  # [Mitte, halbe Grösse, Drehung]
var _aussen: Node3D = null             # Netz in Kacheln (_kacheln): was nicht im Bild ist, wird nicht gerechnet
var _innen: Node3D = null
var _mats: Array = []
var _spur: Image
var _spur_tex: ImageTexture
var _spur_mitte := Vector2i.ZERO       # in Punkten zu 5 cm
var _abdruecke: Array = []             # [Ort, Richtung, Art (0 Fuss, 1 Pfote, 2 Rad), Tiefe, von, Schneefall-Uhr]
var _spur_neu := false
var _fl: MeshInstance3D
var _fl_mat: ShaderMaterial
var _fl_weg := [Vector3.ZERO, Vector3.ZERO, Vector3.ZERO, Vector3.ZERO]
var _fl_zeit := 0.0
var _alt_mat: ShaderMaterial
var _alt_vorher: Material = null
var _alt_weg := false
var _blume_mat: ShaderMaterial = null


func _ready() -> void:
	process_priority = 101                # nach allen anderen: liest nur ab
	_rausch.seed = 7
	_rausch.frequency = 1.0


func an() -> bool:
	if main == null or main.env == null or main.view_cam == null:
		return false
	if "--quality" in OS.get_cmdline_args() or "--quality" in OS.get_cmdline_user_args() or OS.get_environment("MW_SCHNEE") == "alt":
		return false
	if main.get("testrun") != null and main.testrun.running:
		return false
	if main.get("pruef") != null and main.pruef.running:
		return false
	return true


func _process(dt: float) -> void:
	_t -= dt
	if _bt != null and not is_instance_valid(_bt.tal):           # das Bergtal ist gerade weg: sofort neu ablesen
		_bt = null
		_t = 0.0
	if _t <= 0.0:
		_t = 0.25
		_lage()
	if not _an:
		return
	_karte()
	_uhr(dt)
	_rad_t -= dt
	if _rad_t <= 0.0 and _da:
		_rad_t = 0.1
		_fahrspuren()
	_spuren_tick()
	_flocken(dt)
	if _da and _aussen != null:
		var c := _kamera()
		var kopf: Vector3 = main.head.global_position
		var zur: Vector3 = main.sun.global_transform.basis.z.normalized()
		var hell := clampf(float(main.sun.light_energy), 0.55, 1.0) if main.sun.visible else 0.4
		for m in _mats:
			m.set_shader_parameter("auge", c)
			m.set_shader_parameter("sonne", zur)
			m.set_shader_parameter("form", hell)
			m.set_shader_parameter("kopf", Vector4(kopf.x, kopf.z, _kopf_r.x, _kopf_r.y))
			m.set_shader_parameter("fuell", fposmod(_fuell, 256.0))
			m.set_shader_parameter("fegen", fegen)
			m.set_shader_parameter("fegen_weg", _fegen_weg)


func _exit_tree() -> void:
	RenderingServer.global_shader_parameter_set("schnee_lage", Vector4.ZERO)


# ---- Lage -----------------------------------------------------------------------------------------------------------
func _bergtal():
	if main.get("scenes") == null:
		return null
	var b = main.scenes.data.get("bergtal")
	return b if b != null and b.get("tal") != null and is_instance_valid(b.tal) and b.tal.is_inside_tree() else null


func _lage() -> void:
	"""alle 0,25 s: wie viel Schnee liegt (abgelesen, nie gesetzt)"""
	var a := an()
	var b = _bergtal() if a else null
	var fall := false
	deckung = 0.0
	offen = 0.0
	if a:
		var cm: float = float(main.wetter.snow_cm) if main.get("wetter") != null else 0.0
		var jz: float = float(main.jahreszeiten.snow_now()) if main.get("jahreszeiten") != null else 0.0
		if b != null and str(b.get("season")) == "winter":
			jz = 0.95
		var v = main.grass_mat.get_shader_parameter("snow_amount")
		deckung = clampf(maxf(float(v) if v != null else 0.0, jz), 0.0, 1.0)
		offen = clampf(maxf(cm / 100.0, OFFEN * smoothstep(0.1, 0.8, jz)), 0.0, OFFEN)
		fall = str(main.weather) == "snow"
		if fall and main.get("wetter") != null and not bool(main.wetter.w_snow_stays):
			offen = maxf(offen, 0.06)
		if deckung < 0.05:
			offen = 0.0
		verweh = smoothstep(0.0, 0.08, offen) * lerpf(0.9, 1.15, smoothstep(12.0, 50.0, cm))
	var neu := a and (offen > 0.005 or fall)
	RenderingServer.global_shader_parameter_set("schnee_lage", Vector4(deckung, offen, _glitzern(), 1.0) if neu else Vector4.ZERO)
	if neu != _an:
		_an = neu
		if not neu:
			_aus()
	if not _an:
		return
	var fs: Dictionary = LEICHT if Quality.lite() else (HOCH if str(main.get("grafik_mode")) in ["hoch", "ultra"] else NORMAL)
	if not is_same(fs, _f) or _spur_n_falsch():
		_fassung(fs)
	fegen = smoothstep(17.0, 40.0, float(main.wind) * float(main.gust())) * smoothstep(0.02, 0.05, offen) * (1.0 if float(main.ambient) < 1.0 else 0.0)
	if str(main.weather) == "rain":
		fegen = 0.0
	var wurzel: Variant = main.scenes.root                     # jeder Bau einer Szene hat einen neuen Knoten: auch dieselbe Szene an einem anderen Platz
	var key := "%s %d|%d|%s" % [main.scene, (wurzel as Object).get_instance_id() if is_instance_valid(wurzel) else 0, main.obstacles.size(), str(b.get("season")) if b != null else ""]
	if key != _key:
		if key.get_slice("|", 0) != _key.get_slice("|", 0):
			_da = false
			_abdruecke.clear()
			_spur = null
			_rad.clear()
		_key = key
		_bt = b
		_welt_neu()
		_bau_z = -1
		_bau_los()
		if dinge != null:
			dinge.neu()
	_bluemchen(true)
	_hohl_nah()
	var da := offen > 0.005
	if da and _aussen == null:
		_bauen()
	if _aussen != null:
		_aussen.visible = da and _da
		if _innen != null:
			_innen.visible = da and _da and _spur_nahe()
			for m in _mats:
				m.set_shader_parameter("innen_halb", _innen_halb() if _innen.visible else 0.0)
		for m in _mats:
			m.set_shader_parameter("verweh", verweh)
			m.set_shader_parameter("ton", Vector3(0.97, 0.975, 0.985).lerp(Vector3(1.09, 1.08, 1.06), float(main.sun_behind_hills())) if b != null else (Vector3(0.965, 0.97, 0.98) if fall else Vector3(0.895, 0.905, 0.927)))
	if dinge == null and ResourceLoader.exists(DINGE):
		dinge = load(DINGE).new()
		dinge.main = main
		if dinge is Node:
			add_child(dinge)
	if dinge != null:
		dinge.stellen(deckung, _zentrum())


func _spur_n_falsch() -> bool:
	return N != int(_f["n"]) or SPUR_N != int(_f["spur"])


func _fassung(f: Dictionary) -> void:
	"""Grafikstufe gewechselt: Netze, Karte und Flocken in der anderen Grösse neu"""
	_f = f
	N = f["n"]
	SPUR_N = f["spur"]
	for n in [_aussen, _innen, _fl]:
		if n != null:
			n.free()
	_aussen = null
	_innen = null
	_fl = null
	_fl_mat = null
	_fl_bau = []
	_mats.clear()
	_kasten_y = Vector2.INF
	_tex = null
	_spur = null
	_spur_tex = null
	_da = false
	_bau_z = -1
	_key = ""


func _glitzern() -> float:
	"""nur bei direkter Sonne, nicht bei Schneefall, nicht in der leichten Fassung"""
	if Quality.lite() or not str(main.weather) in ["clear", "cloudy"] or not main.sun.visible:
		return 0.0
	return clampf(1.15 - float(main.clouds()), 0.0, 1.0) * smoothstep(1.0, 6.0, float(main.sun_el())) * (1.0 - float(main.sun_behind_hills()))


func _uhr(dt: float) -> void:
	if str(main.weather) == "snow" and float(main.ambient) < 2.0:
		_fuell += VOLL / VOLL_S * float(main.wetter.rain_mmh()) / 8.0 * dt * float(main.speed)
	_fegen_weg += float(main.wind) / 3.6 * float(main.gust()) * 0.6 * dt
	if _fegen_weg > 4000.0:
		_fegen_weg = 0.0
	var faehrt: bool = bool(main.mover_on) and Vector2(main.rig.position.x - main.home_pos.x, main.rig.position.z - main.home_pos.z).length() > 0.5
	_kopf_r = _kopf_r.lerp(Vector2(0.5, 0.85) if faehrt else Vector2(1.5, 2.6), clampf(dt * 1.5, 0.0, 1.0))


func _innen_halb() -> float:
	return INNEN * (int(_f["innen"]) - 1) * 0.5


func _spur_nahe() -> bool:
	"""das feine Netz gibt es nur, wo Abdrücke liegen; sonst zeichnet das grobe allein (sieht gleich aus)"""
	var z := _zentrum()
	var p := Vector2(z.x, z.z)
	var weit := _innen_halb() + 1.0
	for i in range(_abdruecke.size() - 1, -1, -1):
		if p.distance_squared_to(_abdruecke[i][0]) < weit * weit:
			return true
	return false


func _aus() -> void:
	for n in [_aussen, _innen, _fl]:
		if n != null:
			n.visible = false
	_alte_flocken(false)
	_bluemchen(false)
	if dinge != null:
		dinge.weg()


func _kamera() -> Vector3:
	var c: Camera3D = main.get_viewport().get_camera_3d()
	return (c if c != null else main.view_cam).global_position


func _figur():
	var ex = main.get("explore")
	return ex.person if ex != null and ex.get("person") != null and ex.person_on() and ex.person.ok() else null


func _zentrum() -> Vector3:
	var p = _figur()
	if p != null:
		return p.figur.pos()
	return _kamera()


# ---- die Welt ablesen --------------------------------------------------------------------------------------------------
func _welt_neu() -> void:
	_grob.clear()
	_grob_h.clear()
	_nahe.clear()
	_wege.clear()
	_linien.clear()
	_wege_mitte = Vector2.INF
	_haeuser = main.obstacles.filter(func(o: Dictionary) -> bool: return o.has("h") and not o.get("wasser", false) and _haus(o))
	_innenraeume.clear()
	_tueren.clear()
	for hv in _verwalter():                                  # haeuser_einbau.gd: begehbare Häuser
		for e in (hv.get("haeuser") if hv.get("haeuser") is Array else []):
			var b = e["node"].get_node_or_null("begehbar") if is_instance_valid(e["node"]) else null
			if b == null:
				continue
			var t: Transform3D = (b as Node3D).global_transform
			var ra: Rect2 = b.plan["raum"]
			var m: Vector3 = t * Vector3(ra.get_center().x, 0.0, ra.get_center().y)
			_innenraeume.append([Vector2(m.x, m.z), ra.size * 0.5 + Vector2(0.1, 0.1), t.basis.get_euler().y])
			var tu: Array = b.plan["tuer"]
			var tm: Vector3 = t * Vector3(tu[0], 0.0, tu[1])
			var ta: Vector3 = t.basis * Vector3(0.0, 0.0, 1.0)
			_tueren.append([Vector2(tm.x, tm.z), Vector2(ta.x, ta.z).normalized(), float(tu[2]) * 0.5])
	_strasse = INF
	var fp = main.scenes.data.get("ferienpark")
	if main.scenes.data.has("road_z") and not main.scenes.data.has("road_line") and _bt == null:
		_strasse = float(main.scenes.data["road_z"]) - 1.2
	if main.gelaende != null and main.gelaende.on:
		for pa in main.gelaende.paths:
			_linien.append([pa[0], float(pa[1]) + 0.1])
	if _bt != null:                                          # die Passstrasse
		var l := PackedVector2Array()
		for q in _bt.road_pts:
			var w: Vector3 = _bt.W(Vector3(q.x, 0.0, q.y))
			l.append(Vector2(w.x, w.z))
		_linien.append([l, 3.2])
		for tr in _bt.TRAILS + Hang.STEIGE + ([["", _bt.via_ferrata]] if _bt.via_ferrata.size() > 1 else []) + Hang.Touren.WEGE.values().map(func(w): return ["", w]):
			var l3 := PackedVector2Array()                   # wie erkunden_hang.wege()
			for q in tr[1]:
				var w3: Vector3 = _bt.W(Vector3(q.x, 0.0, q.y))
				l3.append(Vector2(w3.x, w3.z))
			_linien.append([l3, 0.9])
	elif fp != null and fp.has_method("WG"):
		var alle: Array = [[[Vector2(-185.0, -104.0), Vector2(-185.0, 72.0)], 3.2], [[Vector2(-330.0, -58.0), Vector2(-185.0, -58.0)], 3.2],
				[[Vector2(-291.0, -58.0), Vector2(-291.0, 35.0)], 3.2], [fp.FOREST_PATH, 1.0], [fp.BRIDGE_PATH, 1.0]]      # wie ferienpark._strassen_neu
		for ln in fp.LANES:
			alle.append([[Vector2(ln[1], ln[0]), Vector2(ln[2], ln[0])], 2.2])
		for a in alle:
			var l2 := PackedVector2Array()
			for q in a[0]:
				var w2: Vector3 = fp.WG(q.x, q.y)
				l2.append(Vector2(w2.x, w2.z))
			_linien.append([l2, a[1]])


func _verwalter() -> Array:
	var out: Array = []
	var stufe: Array = [main.scene_parent]
	for tiefe_ in range(3):                                  # hängt höchstens drei Knoten tief (Szene, Park)
		var neu: Array = []
		for n in stufe:
			var h = (n as Node).get_node_or_null("haeuser")
			if h != null and h.get("haeuser") is Array:
				out.append(h)
			elif tiefe_ < 2:
				neu.append_array((n as Node).get_children())
		stufe = neu
	return out


func _wege_nah() -> void:
	"""nur die Wege bis 110 m ins Raster; nach 50 m Weg neu"""
	var z := _zentrum()
	var p := Vector2(z.x, z.z)
	if p.distance_to(_wege_mitte) < 50.0:
		return
	_wege_mitte = p
	_wege.clear()
	for l in _linien:
		_weg_dazu(l[0], l[1], p)


func _weg_dazu(l: PackedVector2Array, hw: float, nah: Vector2) -> void:
	for i in range(l.size() - 1):
		if (l[i] - nah).length() - (l[i + 1] - l[i]).length() > 110.0:
			continue
		var st := maxi(1, int(ceil(l[i].distance_to(l[i + 1]) / 2.0)))
		var e := [l[i], l[i + 1], hw]
		for j in range(st + 1):
			var k := Vector2i((l[i].lerp(l[i + 1], float(j) / st) / 4.0).floor())
			for x in [-1, 0, 1]:
				for z in [-1, 0, 1]:
					var kk := k + Vector2i(x, z)
					if not _wege.has(kk):
						_wege[kk] = []
					if not e in _wege[kk]:
						_wege[kk].append(e)


func _hohl_nah() -> void:
	"""die 16 nächsten Häuser: innen kein Schnee und keine Flocken"""
	var hier := _zentrum()
	var p := Vector2(hier.x, hier.z)
	var alle: Array = []
	for r in _innenraeume:
		if p.distance_to(r[0]) < 60.0:
			alle.append(r)
	for o in _haeuser:
		if p.distance_to(o["c"]) < 60.0:
			alle.append([o["c"], (o["h"] as Vector2) - Vector2(0.15, 0.15), (o["b"] as Basis).get_euler().y])
	if _bt != null:
		for d in _bt.decks:
			var w: Vector3 = _bt.W(Vector3(d[0].x, float(d[3]), d[0].y))
			if p.distance_to(Vector2(w.x, w.z)) < 60.0:
				alle.append([Vector2(w.x, w.z), d[1], _bt.wrot(-float(d[2]))])
	alle.sort_custom(func(a, b): return p.distance_squared_to(a[0]) < p.distance_squared_to(b[0]))
	_hohl = alle.slice(0, 16)
	var ha: Array = []
	var hb: Array = []
	for h in _hohl:
		ha.append(Vector4(h[0].x, h[0].y, h[1].x, h[1].y))
		hb.append(Vector4(cos(h[2]), sin(h[2]), 0.0, 0.0))
	for m in _mats + ([_fl_mat] if _fl_mat != null else []):
		m.set_shader_parameter("hohl_n", ha.size())
		if not ha.is_empty():
			m.set_shader_parameter("hohl_a", ha)
			m.set_shader_parameter("hohl_b", hb)


static func _haus(o: Dictionary) -> bool:
	if not o.has("h"):
		return false
	var h: Vector2 = o["h"]
	return minf(h.x, h.y) >= 1.0 and maxf(h.x, h.y) < 40.0 and (float(o["ht"]) >= 2.0 if o.get("ht") != null else minf(h.x, h.y) >= 1.3)


func _hoehe_grob(c: Vector2i) -> float:
	var v = _grob_h.get(c)
	if v == null:
		v = float(main.ground_y(c.x * GROB, c.y * GROB))
		_grob_h[c] = v
	return v


func _grob_punkt(c: Vector2i) -> Array:
	"""[Mulde m, Anteil nach Hang und Wasser]"""
	var g = _grob.get(c)
	if g != null:
		return g
	var h := _hoehe_grob(c)
	var l := _hoehe_grob(c + Vector2i(-2, 0))
	var r := _hoehe_grob(c + Vector2i(2, 0))
	var o := _hoehe_grob(c + Vector2i(0, -2))
	var u := _hoehe_grob(c + Vector2i(0, 2))
	var mulde := (l + r + o + u) * 0.25 - h
	var st := Vector2(_hoehe_grob(c + Vector2i(1, 0)) - _hoehe_grob(c + Vector2i(-1, 0)), _hoehe_grob(c + Vector2i(0, 1)) - _hoehe_grob(c + Vector2i(0, -1))).length() / (2.0 * GROB)
	var k := 1.0 - smoothstep(0.5, 0.7, st)              # über 35° hält kein tiefer Schnee
	if _bt != null:
		var v: Vector3 = _bt.V(Vector3(c.x * GROB, h, c.y * GROB))
		if str(_bt.zone(v.x, v.z)) == "lake":
			k = 0.0
	g = [mulde, k]
	_grob[c] = g
	return g


func _auf_weg(x: float, z: float) -> bool:
	if absf(z - _strasse) < 2.7:
		return true
	var p := Vector2(x, z)
	for e in _wege.get(Vector2i(floori(x / 4.0), floori(z / 4.0)), []):
		if Geometry2D.get_closest_point_to_segment(p, e[0], e[1]).distance_to(p) < float(e[2]):
			return true
	if bool(main.terrain) and _bt == null and main.geo != null:       # ein echter Ort: die Strassen der Karte (Rand 1 m inbegriffen)
		for g in main.geo.road_segs.get(Vector2i(floori(x / 8.0), floori(z / 8.0)), []):
			if Geometry2D.get_closest_point_to_segment(p, g[0], g[1]).distance_to(p) < float(g[2]) - 0.9:
				return true
	return false


func _boden(x: float, z: float) -> float:
	"""der Boden für den Schnee: im begehbaren Haus und bis zur Wand der draussen davor (haeuser_begehbar.gd hebt den Boden innen an,
	das ist keine Felswand, an der nichts hält)"""
	for r in _innenraeume:
		var p := Vector2(x, z) - (r[0] as Vector2)
		var h: Vector2 = r[1]
		if absf(p.x) + absf(p.y) > 2.0 * (h.x + h.y):
			continue
		var c := cos(float(r[2]))
		var s := sin(float(r[2]))
		var q := Vector2(p.x * c - p.y * s, p.x * s + p.y * c)
		var raus := Vector2(h.x + 0.4 - absf(q.x), h.y + 0.4 - absf(q.y))
		if raus.x > 0.0 and raus.y > 0.0:
			if raus.x < raus.y:
				q.x = (h.x + 0.45) * (1.0 if q.x >= 0.0 else -1.0)
			else:
				q.y = (h.y + 0.45) * (1.0 if q.y >= 0.0 else -1.0)
			x = (r[0] as Vector2).x + q.x * c + q.y * s
			z = (r[0] as Vector2).y - q.x * s + q.y * c
			break
	return float(main.ground_y(x, z))


func _punkt(x: float, z: float) -> Vector4:
	"""Boden (Welt), Anteil der offenen Tiefe, Verwehung m, Schatten - alles nur gelesen"""
	var h := _boden(x, z)
	var gx := floori(x / GROB)
	var gz := floori(z / GROB)
	var fx := x / GROB - gx
	var fz := z / GROB - gz
	var a := _grob_punkt(Vector2i(gx, gz))
	var b := _grob_punkt(Vector2i(gx + 1, gz))
	var c := _grob_punkt(Vector2i(gx, gz + 1))
	var d := _grob_punkt(Vector2i(gx + 1, gz + 1))
	var mulde := lerpf(lerpf(a[0], b[0], fx), lerpf(c[0], d[0], fx), fz)
	var k := lerpf(lerpf(a[1], b[1], fx), lerpf(c[1], d[1], fx), fz)
	var off := clampf(0.82 + 0.4 * _rausch.get_noise_2d(x * 0.13, z * 0.13), 0.5, 1.0)
	var hoch := clampf(mulde * 0.55, -0.02, 0.28)
	var dunkel := clampf(mulde * 0.5, 0.0, 0.35)
	var auf := 0.0
	var ab := 0.0
	var deckel := HOECHST                                    # niedrige Dinge (Zelt, Klotz, Bank) versinken nicht
	var p := Vector2(x, z)
	var zelle := Vector2i(floori(x / 4.0), floori(z / 4.0))
	var nahe = _nahe.get(zelle)
	if nahe == null:
		nahe = main._ob_near(Vector2(zelle) * 4.0 + Vector2(2.0, 2.0))
		_nahe[zelle] = nahe
	for o in nahe:
		var e: Array = main._ob_closest(o, p)
		var dd: float = e[1]
		if o.get("wasser", false):
			k *= smoothstep(0.0, 0.8, dd)
			continue
		if dd > 2.6:
			continue
		var ht: float = float(o["ht"]) if o.get("ht") != null else -1.0
		if ht > 0.0:
			deckel = minf(deckel, lerpf(clampf(ht * 0.25, 0.08, HOECHST), HOECHST, smoothstep(0.2, 1.5, dd)))
		var kraft := 0.0
		var breit := 1.5
		if o.has("r"):
			var r: float = o["r"]
			if ht < 0.0 and r < 0.36:                            # Baumstamm, Pfosten: eine kleine Mulde im Windschutz der Krone
				ab = minf(ab, -0.05 * (1.0 - smoothstep(0.0, 0.55, dd)))
				dunkel = maxf(dunkel, 0.5 * (1.0 - smoothstep(0.0, 0.4, dd)))
				continue
			kraft = clampf((ht if ht > 0.0 else 0.6) * 0.16, 0.04, 0.24)
			breit = clampf(r * 1.3, 0.5, 1.4)
		else:
			var hs: Vector2 = o["h"]
			var dick := minf(hs.x, hs.y)
			if dick < 0.25 and ht < 1.6:                        # Zaun: wenig
				kraft = 0.12
				breit = 1.1
			elif _haus(o):
				kraft = WAND
			elif dick >= 0.8 and ht < 1.9:                      # Zelt, Auto, Wohnwagen: niedriger, der Schnee drückt nicht hinein
				kraft = 0.16
				breit = 1.2
			else:                                               # Hecke, Mauer
				kraft = clampf((ht if ht > 0.0 else 1.0) * 0.2, 0.06, WAND)
		var n: Vector2 = e[2]
		var lee := n.dot(Wetter.WIND_DIR.normalized())
		breit *= 1.0 + 0.6 * maxf(lee, 0.0)
		kraft *= (0.86 + 0.14 * lee) * clampf(0.88 + 0.35 * _rausch.get_noise_2d(p.x * 0.45 + 40.0, p.y * 0.45), 0.7, 1.0)
		breit *= 1.0 + 0.3 * _rausch.get_noise_2d(p.x * 0.3 - 70.0, p.y * 0.3)
		# Profil einer Wächte: am Fuss hoch, bis zur Kante wenig fallend, dann steil hinunter
		var u := maxf(dd, 0.0) / breit
		var f := (1.0 - 0.3 * u) * (1.0 - smoothstep(0.5, 1.0, u))
		if dd < -0.4 and not _haus(o):
			f *= 1.0 - smoothstep(0.4, 1.0, -dd)
		auf = maxf(auf, kraft * f)
		dunkel = maxf(dunkel, (0.9 if kraft > 0.1 else 0.5) * exp(-maxf(dd, 0.0) / 0.45))
	hoch = minf(hoch + auf + ab, maxf(deckel - OFFEN * off, 0.0))
	if _auf_weg(x, z):
		off *= WEG_K
		hoch = 0.0
	for t in _tueren:                                        # vor der Ladentür ist geräumt
		var tv: Vector2 = p - (t[0] as Vector2)
		var raus: float = tv.dot(t[1])
		if raus > -0.6 and raus < 3.0:
			var frei := smoothstep(float(t[2]) + 0.2, float(t[2]) + 0.9, absf(tv.dot((t[1] as Vector2).orthogonal()))) 
			frei = maxf(frei, smoothstep(1.8, 3.0, raus))
			hoch *= frei
			off *= lerpf(WEG_K, 1.0, frei)
	return Vector4(h, off * k, hoch * k, dunkel * k)


func _im_haus(p: Vector2) -> bool:
	for h in _hohl:
		var q: Vector2 = (p - h[0])
		var c := cos(float(h[2]))
		var s := sin(float(h[2]))
		if absf(q.x * c - q.y * s) < h[1].x and absf(q.x * s + q.y * c) < h[1].y:
			return true
	return false


func tiefe(x: float, z: float, kreis := true) -> float:
	"""so tief liegt der Schnee hier (m), ohne Spuren; 0 = keiner oder alles aus"""
	if not _an or offen <= 0.005 or _im_haus(Vector2(x, z)):
		return 0.0
	var v := _punkt(x, z)
	var kopf: Vector3 = main.head.global_position                 # um MoveEye bleibt es frei
	if kreis:
		v *= smoothstep(_kopf_r.x, _kopf_r.y, Vector2(x - kopf.x, z - kopf.z).length())
	var e := 0.5                                                 # wie im Shader: an der Felswand hält nichts
	var st := Vector2(_boden(x + e, z) - _boden(x - e, z), _boden(x, z + e) - _boden(x, z - e)).length() / (2.0 * e)
	return clampf(offen * v.y + verweh * v.z, 0.0, HOECHST) * (1.0 - smoothstep(STEIL_A, STEIL_B, st))


func tempo(person) -> float:
	"""× das Tempo der selbst gesteuerten Figur: bis 12 cm wie heute, dann langsamer bis 0,55 bei 45 cm - auch mit Pickel. Der
	heutige Faktor 0,75 ohne Pickel (erkunden_sachen.tempo_faktor) zählt nicht doppelt"""
	if not _an or person == null or not person.ok() or person.hund_steuert() or person.story() != null or person.wasser != "":
		return 1.0
	if (main.get("kit") != null and bool(main.kit.running)) or str(person.figur.zustand) != "boden":
		return 1.0
	var p: Vector3 = person.figur.pos()
	if p.y - float(main.ground_y(p.x, p.z)) > 0.3:               # auf einer Bank, einer Brücke
		return 1.0
	var vor: Vector3 = p + person.figur.vorne() * 0.45
	var d := tiefe(vor.x, vor.z)
	d *= 1.0 - 0.6 * gespurt(vor.x, vor.z)                       # in der eigenen Spur geht es leichter
	var k := lerpf(1.0, 0.55, clampf((d - OFFEN) / (HOECHST - OFFEN), 0.0, 1.0))
	if person.sachen != null and person.sachen.auf_schnee() and not person.sachen.hat("pickel"):
		return minf(k / 0.75, 1.0)
	return k


# ---- Karte -------------------------------------------------------------------------------------------------------------
func _soll() -> Vector2i:
	var z := _zentrum()
	return Vector2i(roundi(z.x / ZELLE), roundi(z.z / ZELLE))


func _bau_los() -> void:
	_hoehen = Vector2.ZERO
	_bau_mitte = _soll()
	_bau_z = 0
	_bau.resize(N * N * 4)


func _reihe(ziel: PackedFloat32Array, von: Vector2i, schritt: Vector2i, y: float, n: int) -> void:
	for i in range(n):
		var c := von + schritt * i
		var v := _punkt(c.x * ZELLE, c.y * ZELLE)
		var j := ((c.y & (N - 1)) * N + (c.x & (N - 1))) * 4
		ziel[j] = v.x - y
		_hoehen = Vector2(minf(_hoehen.x, v.x - y), maxf(_hoehen.y, v.x - y))
		ziel[j + 1] = v.y
		ziel[j + 2] = v.z
		ziel[j + 3] = v.w


func _karte() -> void:
	if offen <= 0.005:
		return
	var t0 := Time.get_ticks_usec()
	var h := N / 2
	_wege_nah()
	if _bau_z >= 0:
		if _bau_z == 0:
			_bau_y = float(main.ground_y(_bau_mitte.x * ZELLE, _bau_mitte.y * ZELLE))
		while _bau_z < N * 4 and Time.get_ticks_usec() - t0 < BUDGET_US:           # Viertelreihen: kein Ruck
			_reihe(_bau, _bau_mitte + Vector2i((_bau_z % 4) * N / 4 - h, _bau_z / 4 - h), Vector2i(1, 0), _bau_y, N / 4)
			_bau_z += 1
		if _bau_z >= N * 4:
			_bau_z = -1
			_k = _bau.duplicate()
			_y0 = _bau_y
			_mitte = _bau_mitte
			_da = true
			_hochladen()
		return
	var s := _soll()
	var w := s - _mitte
	if not _da or maxi(absi(w.x), absi(w.y)) > N * 5 / 16:
		_da = false
		_bau_los()
		return
	var neu := false
	var zeit := BUDGET_US if maxi(absi(w.x), absi(w.y)) > 6 else 200          # sonst eine Reihe je Bild
	while w != Vector2i.ZERO and Time.get_ticks_usec() - t0 < zeit:
		if absi(w.x) >= absi(w.y):
			var dx := signi(w.x)
			_mitte.x += dx
			_reihe(_k, _mitte + Vector2i(h - 1 if dx > 0 else -h, -h), Vector2i(0, 1), _y0, N)
		else:
			var dz := signi(w.y)
			_mitte.y += dz
			_reihe(_k, _mitte + Vector2i(-h, h - 1 if dz > 0 else -h), Vector2i(1, 0), _y0, N)
		neu = true
		w = s - _mitte
	if neu:
		_hochladen()


var _bau_y := 0.0
var _hoehen := Vector2.ZERO            # tiefster und höchster Boden der Karte (für die Kästen der Kacheln)
var _kasten_y := Vector2.INF


func _hochladen() -> void:
	var im := Image.create_from_data(N, N, false, Image.FORMAT_RGBAF, _k.to_byte_array())
	if _tex == null:
		_tex = ImageTexture.create_from_image(im)
	else:
		_tex.update(im)
	_stellen()


# ---- Fläche ------------------------------------------------------------------------------------------------------------
static func _gitter(n: int, s: float) -> PlaneMesh:
	var m := PlaneMesh.new()
	m.size = Vector2.ONE * (n - 1) * s
	m.subdivide_width = n - 2
	m.subdivide_depth = n - 2
	return m


func _im_fenster(mi: GeometryInstance3D) -> void:
	mi.layers = int(main.HELPER_LAYER) | int(main.FOTO_LAYER)
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED


static var _leicht_shader: Shader = null


static func _flaeche_shader(leicht: bool) -> Shader:
	var sh: Shader = load("res://shaders/schnee_flaeche.gdshader")
	if not leicht:
		return sh
	if _leicht_shader == null:
		_leicht_shader = Shader.new()
		_leicht_shader.code = sh.code.replace("shader_type spatial;", "shader_type spatial;\n#define LEICHT") \
				.replace("render_mode cull_disabled;", "render_mode cull_disabled, diffuse_lambert, specular_disabled;")
	return _leicht_shader


func _bauen() -> void:
	var fein: int = _f["innen"]
	for teil in range(1 if fein == 0 else 2):
		var mi := Node3D.new()
		mi.name = ["schnee_aussen", "schnee_innen"][teil]
		var m := ShaderMaterial.new()
		m.shader = _flaeche_shader(is_same(_f, LEICHT))
		m.render_priority = -100              # zuerst: was unter dem Schnee liegt, muss dann nicht gerechnet werden
		m.set_shader_parameter("noise_tex", main.noise_tex)
		m.set_shader_parameter("fein", teil == 1)
		m.set_shader_parameter("wind_dir", Wetter.WIND_DIR.normalized())
		m.set_shader_parameter("hoechst", HOECHST)
		m.set_shader_parameter("kart_n", N)
		m.set_shader_parameter("spur_n", SPUR_N)
		m.set_shader_parameter("spur_halb", SPUR_M * 0.5)
		m.set_shader_parameter("weit", _f["weit"])
		m.set_shader_parameter("auslauf", _f["auslauf"])
		m.set_shader_parameter("innen_halb", 0.0)
		var maschen: int = (int(_f["aussen"]) if teil == 0 else fein) - 1
		var weite: float = ZELLE if teil == 0 else INNEN
		var k: int = 4 if maschen == 128 else 2                    # Kacheln je Seite
		var netz := _gitter(maschen / k + 1, weite)
		var seite: float = maschen / k * weite
		for i in range(k * k):
			var ka := MeshInstance3D.new()
			ka.mesh = netz
			ka.material_override = m
			_im_fenster(ka)
			ka.custom_aabb = AABB(Vector3(-seite * 0.5, -40.0, -seite * 0.5), Vector3(seite, 80.0, seite))
			ka.position = Vector3((i % k - (k - 1) * 0.5) * seite, 0.0, (i / k - (k - 1) * 0.5) * seite)
			mi.add_child(ka)
		mi.visible = false
		add_child(mi)
		_mats.append(m)
		if teil == 0:
			_aussen = mi
		else:
			_innen = mi
	_spur_bild()
	if _tex != null:
		_stellen()
	_hohl_nah()


func _stellen() -> void:
	if _aussen == null:
		return
	# flache Kästen: sonst rechnet die Grafik jede Lampe weit darüber oder darunter mit
	var ky := Vector2(floorf(_hoehen.x) - 0.5, ceilf(_hoehen.y) + 1.0)
	if ky != _kasten_y:
		_kasten_y = ky
		for t in _aussen.get_children() + (_innen.get_children() if _innen != null else []):
			var b: AABB = (t as MeshInstance3D).custom_aabb
			(t as MeshInstance3D).custom_aabb = AABB(Vector3(b.position.x, ky.x, b.position.z), Vector3(b.size.x, ky.y - ky.x, b.size.z))
	var m := Vector2(_mitte) * ZELLE
	var z := _zentrum()
	var i := (Vector2(z.x, z.z) / (INNEN * 4.0)).round() * INNEN * 4.0
	# um eine halbe Masche versetzt: dort knickt die Steigung der weichen Kurve, das grobe Netz trifft sie so genau (keine Naht)
	_aussen.global_position = Vector3(m.x + ZELLE * 0.5, _y0, m.y + ZELLE * 0.5)
	if _innen != null:
		_innen.global_position = Vector3(i.x, _y0, i.y)
	for mt in _mats + ([_fl_mat] if _fl_mat != null else []):
		mt.set_shader_parameter("karte", _tex)
		mt.set_shader_parameter("mitte", m)
		mt.set_shader_parameter("innen", i)
		mt.set_shader_parameter("y0", _y0)


# ---- Spuren ------------------------------------------------------------------------------------------------------------
func tritt(p: Vector3, heading: float, pfote: bool) -> void:
	"""von anim_spuren.gd bei jedem Schritt (Figur, Besucher, Hund, Tiere)"""
	var d := _hier_tief(p)
	if d <= 0.0:
		return
	var q := Vector2(p.x, p.z)
	var von := q
	if not pfote and d > 0.18:                                   # tief: das Bein zieht eine Furche vom letzten Tritt derselben Seite
		var best := 1.75
		for i in range(_abdruecke.size() - 1, maxi(-1, _abdruecke.size() - 9), -1):
			var a: Array = _abdruecke[i]
			var quer := absf((q - (a[0] as Vector2)).dot(Vector2(cos(heading), -sin(heading))))
			var weit := q.distance_to(a[0])
			if int(a[2]) == 0 and weit < best and weit > 0.2 and quer < 0.11:
				best = weit
				von = a[0]
	_dazu([q, heading, 1 if pfote else 0, d, von, _fuell])


func _hier_tief(p: Vector3, kreis := true) -> float:
	if not _an or not _da:
		return 0.0
	var z := _zentrum()
	if Vector2(p.x - z.x, p.z - z.z).length() > 40.0 or absf(p.y - float(main.ground_y(p.x, p.z))) > 0.35:      # (Brücke, Bank: kein Abdruck)
		return 0.0
	var d := tiefe(p.x, p.z, kreis)
	return d if d >= 0.012 else 0.0


func _dazu(e: Array) -> void:
	_abdruecke.append(e)
	if _abdruecke.size() > SPUR_MAX:
		_abdruecke.pop_front()
	if _spur != null:
		_stempel(e)
		_spur_neu = true


func _fahrspuren() -> void:
	"""alle 0,1 s: Autos und der Mover ziehen zwei Rillen, Velos eine; wo anim_spuren.gd nicht läuft (einfachere Grafik), kommen auch
	die Schritte von hier (Ort alle 0,65 m, wie tracks.gd)"""
	var schritte: bool = not Anim.hoch(main)
	if bool(main.mover_on):
		_rillen("mover", main.rig.global_position, 0.37, 0.07)
	else:
		_rad.erase("mover")
	if main.visitors != null:
		for v in main.visitors.get_children():
			if not v is Node3D or v.get("kind") == null or v.get("cur_speed") == null or float(v.cur_speed) < 0.05 or bool(v.get("preview")):
				continue
			var k := str(v.kind)
			if k == "car":
				_rillen(v, (v as Node3D).global_position, 0.78, 0.1)
			elif k == "person" and str(v.get("variant")) in ["cyclist", "escooter"]:
				_rillen(v, (v as Node3D).global_position, 0.0, 0.03)
			elif schritte and not k in ["bats", "owl"]:
				_schritt(v, k)
	if schritte:
		var p = _figur()
		if p != null and str(p.figur.zustand) == "boden":
			_schritt(p.actor, "person")
			if p.hund != null and p.hund.bereit():
				_schritt(p.hund.gang.a, "dog")


func _rillen(wer: Variant, p: Vector3, halb: float, r: float) -> void:
	var k: Variant = wer if wer is String else (wer as Object).get_instance_id()
	if not _rad.has(k):
		_rad[k] = [p, false]
		return
	var a: Vector3 = _rad[k][0]
	var w := Vector2(p.x - a.x, p.z - a.z)
	if w.length() < 0.3:
		return
	_rad[k][0] = p
	if w.length() > 6.0:                                         # versetzt, nicht gefahren
		return
	var quer := w.normalized().orthogonal() * halb
	for s in ([-1.0, 1.0] if halb > 0.0 else [0.0]):
		var q: Vector2 = Vector2(p.x, p.z) + quer * float(s)
		var d := _hier_tief(Vector3(q.x, p.y, q.y), not wer is String)          # (der Mover fährt in seinem eigenen freien Kreis)
		if d > 0.0:
			_dazu([q, r, 2, d, Vector2(a.x, a.z) + quer * float(s), _fuell])


func _schritt(wer: Node3D, art: String) -> void:
	var k := wer.get_instance_id()
	var p := wer.global_position
	if not _rad.has(k):
		_rad[k] = [p, false]
		return
	var a: Vector3 = _rad[k][0]
	var w := Vector2(p.x - a.x, p.z - a.z)
	var mensch := art == "person"
	if w.length() < (0.65 if mensch else 0.45):
		return
	var links: bool = _rad[k][1]
	_rad[k] = [p, not links]
	if w.length() > 4.0:
		return
	w = w.normalized()
	var q := Vector2(p.x, p.z) + w.orthogonal() * (0.09 if mensch else 0.05) * (1.0 if links else -1.0)
	tritt(Vector3(q.x, p.y, q.y), atan2(-w.x, -w.y), not mensch)


func gespurt(x: float, z: float) -> float:
	"""0 … 1: hier ist der Schnee schon getreten"""
	if _spur == null:
		return 0.0
	var c := Vector2i(floori(x * SPUR_N / SPUR_M), floori(z * SPUR_N / SPUR_M))
	var w := (c - _spur_mitte).abs()
	if maxi(w.x, w.y) >= SPUR_N / 2:
		return 0.0
	var f := _spur.get_pixel(posmod(c.x, SPUR_N), posmod(c.y, SPUR_N))
	return f.r * _frisch(f.b8)


func _frisch(uhr: int) -> float:
	"""1 = neu, 0 = wieder zugeschneit"""
	return clampf(1.0 - float(posmod(int(_fuell) - uhr, 256)) / VOLL, 0.0, 1.0)


func _spur_bild() -> void:
	_spur = Image.create(SPUR_N, SPUR_N, false, Image.FORMAT_RGBA8)
	var z := _zentrum()
	_spur_mitte = Vector2i(floori(z.x * SPUR_N / SPUR_M), floori(z.z * SPUR_N / SPUR_M))
	_nachholen = _abdruecke.duplicate()                             # nach und nach (_spuren_tick)
	_spur_neu = true


var _nachholen: Array = []


func _kasten(a: Array) -> Array:
	"""[e0, e1, Radius, Rand, kleinster und grösster Punkt]"""
	var m := SPUR_M / SPUR_N
	var q: Vector2 = a[0]
	var von: Vector2 = a[4]
	var art: int = a[2]
	var e0 := von
	var e1 := q
	var r: float = a[1]
	var rand := 0.07
	if art < 2:
		var vorn := Vector2(-sin(float(a[1])), -cos(float(a[1]))) * (0.03 if art == 1 else 0.09)      # halbe Länge der Sohle ohne Rundung
		e0 = q - vorn
		e1 = q + vorn
		r = 0.035 if art == 1 else 0.05 + 0.05 * smoothstep(0.1, 0.35, float(a[3]))
		rand = 0.05 if art == 1 else 0.09
	r = maxf(r, m * 0.55)
	var lo := e0.min(e1).min(von) - Vector2.ONE * (r + rand + m)
	var hi := e0.max(e1).max(von) + Vector2.ONE * (r + rand + m)
	return [e0, e1, r, rand, Vector2i((lo / m).floor()), Vector2i((hi / m).ceil())]


func _stempel(a: Array) -> void:
	"""ein Abdruck: eingedrückt mit weicher Wand, rundherum ein kleiner Rand (nicht in der leichten Fassung)"""
	var k := _kasten(a)
	var lo: Vector2i = k[4]
	var hi: Vector2i = k[5]
	var h := SPUR_N / 2
	if lo.x - _spur_mitte.x >= h or _spur_mitte.x - hi.x >= h or lo.y - _spur_mitte.y >= h or _spur_mitte.y - hi.y >= h:
		return
	var m := SPUR_M / SPUR_N
	var weich := m * 0.5
	var q: Vector2 = a[0]
	var von: Vector2 = a[4]
	var furche: bool = int(a[2]) == 0 and von != q
	var mit_rand: bool = not is_same(_f, LEICHT)
	var r: float = k[2]
	var rand: float = k[3]
	var uhr := int(a[5]) & 255
	for z in range(maxi(lo.y, _spur_mitte.y - h + 1), mini(hi.y, _spur_mitte.y + h - 1) + 1):
		for x in range(maxi(lo.x, _spur_mitte.x - h + 1), mini(hi.x, _spur_mitte.x + h - 1) + 1):
			var p := Vector2(x + 0.5, z + 0.5) * m
			var d := Geometry2D.get_closest_point_to_segment(p, k[0], k[1]).distance_to(p)
			var druck := 1.0 - smoothstep(r - 0.045, r + weich + 0.035, d)
			if furche:
				var f := Geometry2D.get_closest_point_to_segment(p, von, q).distance_to(p)
				druck = maxf(druck, 0.72 * (1.0 - smoothstep(r - 0.035, r + weich + 0.035, f)))
				d = minf(d, f)
			if d > r + rand + m:
				continue
			var wulst := smoothstep(r, r + 0.055, d) * (1.0 - smoothstep(r + 0.055, r + rand + 0.015, d)) if mit_rand else 0.0
			var px := posmod(x, SPUR_N)
			var pz := posmod(z, SPUR_N)
			var alt := _spur.get_pixel(px, pz)
			var fr := _frisch(alt.b8) if alt.r + alt.g > 0.0 else 0.0
			var dr := maxf(alt.r * fr, druck)
			var c := Color(dr, maxf(alt.g * fr, wulst) * (1.0 - dr), 0.0)
			c.b8 = alt.b8 if fr > _frisch(uhr) else uhr
			_spur.set_pixel(px, pz, c)


func _alte_weg() -> void:
	"""was ganz zugeschneit ist, wird gelöscht (sonst käme es nach einer Runde der Uhr wieder)"""
	for i in range(12):
		if _abdruecke.is_empty() or _fuell - float(_abdruecke[0][5]) < VOLL + 5.0:
			return
		var k := _kasten(_abdruecke.pop_front())
		var h := SPUR_N / 2
		for z in range(k[4].y, k[5].y + 1):
			for x in range(k[4].x, k[5].x + 1):
				if absi(x - _spur_mitte.x) < h and absi(z - _spur_mitte.y) < h:
					var c := _spur.get_pixel(posmod(x, SPUR_N), posmod(z, SPUR_N))
					if c.r + c.g > 0.0 and _frisch(c.b8) <= 0.0:
						_spur.set_pixel(posmod(x, SPUR_N), posmod(z, SPUR_N), Color(0, 0, 0))
		_spur_neu = true


func _spuren_tick() -> void:
	if _spur == null:
		if _aussen == null or not _da:
			return
		_spur_bild()
	var t0 := Time.get_ticks_usec()
	var z := _zentrum()
	var c := Vector2i(floori(z.x * SPUR_N / SPUR_M), floori(z.z * SPUR_N / SPUR_M))
	var w := c - _spur_mitte
	var m := SPUR_M / SPUR_N
	if maxi(absi(w.x), absi(w.y)) >= SPUR_N / 2:
		_spur_bild()
	elif maxi(absi(w.x), absi(w.y)) >= SPUR_N / 32:                # neue Streifen leeren und neu stempeln
		var alt := _spur_mitte
		_spur_mitte = c
		var h := SPUR_N / 2
		for i in range(absi(w.x)):
			var x := (alt.x + h + i) if w.x > 0 else (alt.x - h - 1 - i)
			_spur.fill_rect(Rect2i(posmod(x, SPUR_N), 0, 1, SPUR_N), Color(0, 0, 0))
		for i in range(absi(w.y)):
			var y := (alt.y + h + i) if w.y > 0 else (alt.y - h - 1 - i)
			_spur.fill_rect(Rect2i(0, posmod(y, SPUR_N), SPUR_N, 1), Color(0, 0, 0))
		var luft := ceili(1.5 / m)
		for a in _abdruecke:
			var q := (a[0] as Vector2) / m
			var rel := (q - Vector2(alt)).abs()
			var neu := (q - Vector2(c)).abs()
			if maxf(rel.x, rel.y) > h - luft and maxf(neu.x, neu.y) < h + luft:
				_nachholen.append(a)
		_spur_neu = true
	while not _nachholen.is_empty() and Time.get_ticks_usec() - t0 < 2000:
		_stempel(_nachholen.pop_front())
		_spur_neu = true
	_alte_weg()
	if _spur_neu and not _mats.is_empty():
		_spur_neu = false
		if _spur_tex == null:
			_spur_tex = ImageTexture.create_from_image(_spur)
		else:
			_spur_tex.update(_spur)
		for mt in _mats:
			mt.set_shader_parameter("spuren", not _abdruecke.is_empty())
			mt.set_shader_parameter("spur", _spur_tex)
			mt.set_shader_parameter("spur_mitte", Vector2(_spur_mitte) * m)


# ---- Flocken -----------------------------------------------------------------------------------------------------------
var _fl_bau: Array = []                # beim Bauen: [Zufall, v, uv, uv2, ix, nächste Flocke]


func _flocken_bauen() -> void:
	"""400 Flocken je Bild, damit nichts ruckt"""
	if _fl_bau.is_empty():
		var r0 := RandomNumberGenerator.new()
		r0.seed = 5
		_fl_bau = [r0, PackedVector3Array(), PackedVector2Array(), PackedVector2Array(), PackedInt32Array(), 0]
	var rng: RandomNumberGenerator = _fl_bau[0]
	var v := PackedVector3Array()
	var uv := PackedVector2Array()
	var uv2 := PackedVector2Array()
	var ix := PackedInt32Array()
	var viele: int = _f["flocken"]
	var alle: int = viele + int(_f["koerner"])
	var bis := mini(alle, int(_fl_bau[5]) + 400)
	for i in range(int(_fl_bau[5]), bis):
		var art := 0 if i < viele * 0.14 else (1 if i < viele * 0.5 else (2 if i < viele else 3))
		var o := Vector3(rng.randf(), rng.randf(), rng.randf())
		var z := Vector2(art + rng.randf() * 0.99, rng.randf())
		for e in [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)]:
			v.append(o)
			uv.append(e)
			uv2.append(z)
		for k in [0, 1, 2, 0, 2, 3]:
			ix.append(i * 4 + k)
	_fl_bau[1] = _fl_bau[1] + v
	_fl_bau[2] = _fl_bau[2] + uv
	_fl_bau[3] = _fl_bau[3] + uv2
	_fl_bau[4] = _fl_bau[4] + ix
	_fl_bau[5] = bis
	if bis < alle:
		return
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = _fl_bau[1]
	arr[Mesh.ARRAY_TEX_UV] = _fl_bau[2]
	arr[Mesh.ARRAY_TEX_UV2] = _fl_bau[3]
	arr[Mesh.ARRAY_INDEX] = _fl_bau[4]
	_fl_bau = []
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	_fl = MeshInstance3D.new()
	_fl.name = "schnee_flocken"
	_fl.mesh = m
	_fl_mat = ShaderMaterial.new()
	_fl_mat.shader = load("res://shaders/schnee_flocken.gdshader")
	_fl_mat.set_shader_parameter("kasten", _kaesten())
	_fl_mat.set_shader_parameter("kart_n", N)
	_fl_mat.set_shader_parameter("weit", _f["weit"])
	_fl.material_override = _fl_mat
	_im_fenster(_fl)
	_fl.custom_aabb = AABB(Vector3.ONE * -1.0e5, Vector3.ONE * 2.0e5)
	add_child(_fl)
	if _tex != null:
		_stellen()
	_hohl_nah()


func _kaesten() -> Array:
	return KASTEN_LEICHT if is_same(_f, LEICHT) else KASTEN


func _flocken(dt: float) -> void:
	var schneit: bool = str(main.weather) == "snow"
	_alte_flocken(schneit and _fl != null)
	var koerner: bool = fegen > 0.02 and _da and offen > 0.005
	if not schneit and not koerner:
		if _fl != null:
			_fl.visible = false
		return
	if _fl == null:
		_flocken_bauen()
		if _fl == null:
			return
	_fl.visible = true
	var wind_ms: float = float(main.wind) / 3.6 * float(main.gust())
	var wd: Vector2 = Wetter.WIND_DIR.normalized()
	_fl_zeit = fmod(_fl_zeit + dt, 10000.0)
	for i in range(4):
		var f: float = [1.0, 0.92, 0.85, 0.75][i]
		var w: Vector3 = _fl_weg[i] + Vector3(wd.x * wind_ms * f, -1.0 * f, wd.y * wind_ms * f) * dt
		_fl_weg[i] = w.posmodv(_kaesten()[i])
	_fl_mat.set_shader_parameter("fegen", fegen if koerner else 0.0)
	_fl_mat.set_shader_parameter("offen", offen)
	_fl_mat.set_shader_parameter("verweh", verweh)
	var tag := clampf((float(main.sun_el()) + 6.0) / 18.0, 0.0, 1.0)
	_fl_mat.set_shader_parameter("weg", _fl_weg)
	_fl_mat.set_shader_parameter("zeit", _fl_zeit)
	_fl_mat.set_shader_parameter("auge", _kamera())
	_fl_mat.set_shader_parameter("bahn", Vector3(wd.x * wind_ms, -1.0, wd.y * wind_ms))
	_fl_mat.set_shader_parameter("wirbel", clampf(0.12 + wind_ms * 0.05, 0.12, 0.5))
	_fl_mat.set_shader_parameter("menge", clampf(sqrt(float(main.wetter.rain_mmh()) / 12.0), 0.25, 1.0) if schneit else 0.0)
	_fl_mat.set_shader_parameter("farbe", Vector3(1.0, 1.0, 1.0) * lerpf(0.1, 1.0, tag))
	_fl_mat.set_shader_parameter("dicht", lerpf(0.4, 1.0, tag))          # nachts nur ein Hauch: vor Lampenlicht sonst dunkle Flecken


func _bluemchen(zu: bool) -> void:
	"""die Blümchen der einfachen Wiese (scenes.gd meadow, Standardmaterial): derselbe Stoff als Shader, der sie nur im Fenster unter dem
	Schnee verschwinden lässt"""
	if zu and _blume_mat == null:
		var sh := Shader.new()
		sh.code = "shader_type spatial;\nrender_mode blend_mix, depth_draw_opaque, cull_back, diffuse_burley, specular_schlick_ggx;\n" \
				+ "#include \"res://shaders/schnee_teile.gdshaderinc\"\nvoid vertex() {\n\tVERTEX *= 1.0 - smoothstep(0.2, 0.6, schnee_deckung(CAMERA_VISIBLE_LAYERS));\n}\n" \
				+ "void fragment() {\n\tALBEDO = COLOR.rgb;\n\tMETALLIC = 0.0;\n\tSPECULAR = 0.5;\n\tROUGHNESS = 1.0;\n}\n"
		_blume_mat = ShaderMaterial.new()
		_blume_mat.shader = sh
	for n in get_tree().get_nodes_in_group("meadow"):
		var mi := n as MultiMeshInstance3D
		if mi == null or mi.multimesh == null or not mi.multimesh.mesh is SphereMesh:
			continue
		if zu and mi.material_override == null and (mi.multimesh.mesh as SphereMesh).material is StandardMaterial3D:
			mi.material_override = _blume_mat
		elif not zu and mi.material_override == _blume_mat:
			mi.material_override = null


func _alte_flocken(weg: bool) -> void:
	"""die alten Kügelchen bleiben für MoveEye; im Fenster zeichnet sie dieses Material nicht"""
	if weg == _alt_weg:
		return
	_alt_weg = weg
	if weg:
		if _alt_mat == null:
			# -1 = alle Ebenen: der Durchgang für die Schatten; die Schatten der Kügelchen bleiben, sonst ändert sich das Kamerabild
			var s := Shader.new()
			s.code = "shader_type spatial;\nrender_mode unshaded;\nvoid vertex() {\n\tint e = int(CAMERA_VISIBLE_LAYERS);\n\tif (e != -1 && (e & 1152) != 0) {\n\t\tVERTEX = vec3(0.0);\n\t}\n}\n" \
					+ "uniform vec4 farbe : source_color = vec4(0.95, 0.95, 0.97, 1.0);\nvoid fragment() {\n\tALBEDO = farbe.rgb;\n}\n"
			_alt_mat = ShaderMaterial.new()
			_alt_mat.shader = s
		_alt_vorher = main.snow.material_override
		main.snow.material_override = _alt_mat
	elif main.snow.material_override == _alt_mat:
		main.snow.material_override = _alt_vorher


func info() -> Dictionary:
	return {"an": _an, "da": _da, "deckung": snappedf(deckung, 0.01), "offen": snappedf(offen, 0.001), "verweh": snappedf(verweh, 0.01), "abdruecke": _abdruecke.size(), "hohl": _hohl.size(), "leicht": is_same(_f, LEICHT), "fegen": snappedf(fegen, 0.01), "uhr": snappedf(_fuell, 0.1), "mitte": _mitte}
