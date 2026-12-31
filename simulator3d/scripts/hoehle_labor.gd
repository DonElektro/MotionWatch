extends Node
## Geheime Höhle mit Roboter-Labor im Bergtal (Idee 48; Besitzer 30.11.2026, Fragebögen 20.12.2026). Nur im «Frei erkunden»
## (Erkunden im Bergtal, nicht in den Spielen / Kapiteln / der Geschichte), versteckt: nie auf der Karte, nicht in der Suche,
## nicht im Kartenpaket (bergkarte.gd kennt sie nicht), kein Eintrag im Entdeckungsbuch - nur wer hinläuft, findet sie.
## Ein Kind von explore.gd (wie k6_frei.gd); prüft viermal pro Sekunde, gebaut nur in der Nähe (BAU_R), sonst ist nichts da.
##
## Ort: unter dem Gipfelplateau über dem Schwarzseeli, westlich der Lärchenlichtung (Markierung «Laboreingang» des Besitzers
## auf der Bergtal-Karte ≈ MARKE; der Eingang selbst EINGANG ≈ 20 m südwestlich davon auf der flachen Geländestufe am Fuss der
## Gipfelflanke, ~2205 m ü. M. - dort liegt der Vorplatz flach genug für ein Fahrzeug, Gang und Halle liegen ganz im Fels).
## Aufbau (Rahmen «lokal»: a = in den Berg hinein, b = quer, y = über dem Boden des Gangs):
##   * aussen: ein Felsriegel mit einer FELSPLATTE (B «Platte klappt hoch»: aussen Fels-Look, klappt wie ein Garagentor nach
##     oben), schwache REIFENSPUREN im Kies führen zum Fels (Detail «Reifenspuren im Kies»), daneben ein unauffälliger STEIN
##     («Stein drücken»: Taste «Klettern / Aktion» der Belegung, E / □, oder der Knopf, der nur direkt daneben erscheint).
##     Öffnung 3,0 × 2,6 m (Fahrzeuggrösse «Mittel (Quad/Buggy)»), Gang und Halle ebenso befahrbar.
##   * innen: dunkler Felsgang (GANG_L), dann Licht und die Halle mit Werkbank, Licht und dem Parcours des Roboter-Labors
##     (roboter_gelaende.gd) - «Gang wird zu Labor», ohne Ladebildschirm.
##   * Ablauf: die Figur geht hinein und BLEIBT IM EINGANG STEHEN (AUSLOESER), die Kamera fliegt durch den Gang zum Roboter in
##     der Halle; Auswahl (Modell aus roboter_labor.gd modell_liste() = MODELLE, Gangart, «Losfahren» - der Rest bleibt im
##     grossen Roboter-Labor); er fährt hinaus und frei im ganzen Bergtal (hoehle_roboter.gd). ZURÜCK ZUR FIGUR jederzeit mit
##     derselben Taste wie Figur ⇄ Maggie (Aktion «wechsel» der Belegung, H / Controller; erkunden_hund.gd wechsel_haken) oder
##     dem Knopf: der Roboter bleibt nicht stehen, er wird zurück ins Labor versetzt.
##   * Leistung «automatisch»: aussen erst ab BAU_R, innen (Halle, Lichter, Parcours) erst ab INNEN_R; Physik nur um den Roboter
##     (hoehle_roboter.gd); Lite: weniger Felsen / Kies / Lichter, keine Schatten.
## Haken (Listen statt Hüllen): explore_person.gd halte_haken / kamera_haken / raum_haken / decke_haken, erkunden_hund.gd
## wechsel_haken, erkunden_tasten.gd aktion_haken; Böden der Höhle als bt.decks, Wände als Hindernisse von main - beides nur,
## solange die Figur drin ist (sonst stünde, wer oben auf dem Plateau geht, plötzlich in der Halle).
##   * Besitzer 21.12.2026: draussen fährt der Roboter schneller (ab Werk 10 ×, Regler «Tempo draussen» 1 × … 10 × in der
##     Roboter-Leiste; im Labor immer 1 ×, hoehle_roboter.gd); solange er gesteuert wird, sind die Leiste oben und der Stick
##     «Mover fahren» ausgeblendet (explore_person.gd leisten_haken; auf Touch bleibt der Stick: er lenkt den Roboter); ebenso
##     Kompass, «Nicht im Bild», «Hund steuern», die Uhr «◷» und Blinki links (Besitzer 08:53) - es bleiben Roboter-Leiste und «Camp»;
##     die Reifenspuren sind nur noch ein feines Detail (von weit nicht zu sehen).
## Für Tests: control({"do": "info | hin | stein | wahl (modell, gang) | los | fahren (v, r) | tempo (f) | zurueck"}) dieses Knotens
## (main.explore.get_node("hoehle_labor")); Test: werkzeuge/hoehle_labor_test.gd.

const T = preload("res://scripts/i18n.gd")
const UI = preload("res://scripts/ui_style.gd")
const Bt = preload("res://scripts/bergtal.gd")
const RL = preload("res://scripts/roboter_labor.gd")
const GEL = preload("res://scripts/roboter_gelaende.gd")
const Quality = preload("res://scripts/quality.gd")
const Robo = preload("res://scripts/hoehle_roboter.gd")
const FZG = preload("res://scripts/roboter_fahrzeug_gelaende.gd")

const MARKE := Vector2(-703.0, -1003.0)           # the owner's mark «Laboreingang» on the map (from his photo, ± 10 m)
const EINGANG := Vector2(-716.0, -988.0)          # the outer face of the plate, middle (valley x, z)
const RICHTUNG := Vector2(1.0, 0.0)               # into the hill (valley)
const OEFF_B := 3.0                               # the opening: width, height (Quad / Buggy)
const OEFF_H := 2.6
const GANG_L := 14.0
const HALLE_L := 24.0                             # along a
const HALLE_B := 24.0                             # across
const HALLE_H := 4.5
const BAU_R := 300.0                              # m: closer than this the outside is built
const WEG_R := 420.0
const INNEN_R := 110.0                            # the inside (hall, lights, course)
const STEIN := Vector2(-1.7, -4.6)                # the stone to press (a, b)
const STEIN_R := 1.9
const AUSLOESER := Vector2(1.6, 4.0)              # a from … to: the figure stops in the entrance
const PLATTE_S := 3.6                             # s to open / close
const FLUG_S := 3.4
const FELS_FARBE := [Color("4d4f47"), Color("45473f"), Color("575950")]   # 21.12.2026: like the slope there (was 7c7a74 …)
const SPUR_SICHT := 15.0                          # m: farther away the tyre tracks are not drawn (Besitzer 21.12.2026: getarnt)
const SPUR_KIES := 0.08                           # how much the darker gravel / the tracks darken the ground (0 … 1)
const SPUR_REIFEN := 0.18
const SPUR_SHADER := preload("res://shaders/hoehle_spur.gdshader")
const ROBO_START := Vector2(16.6, 0.0)            # where the robot stands in the hall (a, b), looking out

var main
var bt = null
var holder: Node3D = null
var innen_n: Node3D = null
var robo = null                                   # hoehle_roboter.gd
var modus := ""                                   # "" | flug | wahl | fahren
var platte := 0.0                                 # 0 closed … 1 open
var platte_ziel := 0.0
var figur_drin := false                           # decks / walls of the cave are on
var scharf := true                                # the entrance stops the figure (again after it left)
var modell := ""
var gangart := "ki"
var _t := 0.0
var _aktiv := false
var _pivot: Node3D = null
var _stein: Node3D = null
var _stein_t := -1.0
var _decks: Array = []
var _ob_aussen: Array = []
var _ob_innen: Array = []
var _ob_platte = null
var _ob_sturz = null
var _clip_alt := {}                               # chunk mesh -> material_override before the clip
var _clip_mat = null
var _flug := {}
var _ui: CanvasLayer = null
var _panel: Control = null
var _hud: Control = null
var _hud_lbl: Label = null
var _stein_btn: Button = null
var _w := {}
var _person = null
var _haken_an := false
var _y0 := 0.0
var test_eingabe = null                           # tests: (vor, rechts) instead of the figure's input
var test_touch := -1                              # tests: 1 = touch screen, 0 = none, -1 = ask the device


# ---- the frame of the cave (static: also for the test without a scene) ----------------------------------------------------
static func quer() -> Vector2:
	return Vector2(-RICHTUNG.y, RICHTUNG.x)


static func tal_xz(a: float, b: float) -> Vector2:
	return EINGANG + RICHTUNG * a + quer() * b


static func lokal_xz(v: Vector2) -> Vector2:
	var o := v - EINGANG
	return Vector2(o.dot(RICHTUNG), o.dot(quer()))


static func hoehe_netz(x: float, z: float) -> float:
	"""the ground exactly as the valley draws it (its triangles of 4 m, bergtal.gd chunk_mesh) - Bt.H is bilinear and lies
	up to some decimetres off on curved slopes: tyre tracks and the robot's ground follow the drawn one"""
	if Bt._hm.is_empty() or (Bt.aussen_rect.has_point(Vector2(x, z)) and Bt.aussen_fn.is_valid()):
		return Bt.H(x, z)
	var fx := clampf((x - Bt.LO) / Bt.STEP, 0.0, Bt.N - 1.001)
	var fz := clampf((z - Bt.LO) / Bt.STEP, 0.0, Bt.N - 1.001)
	var i := mini(int(fx), Bt.N - 2)
	var j := mini(int(fz), Bt.N - 2)
	var u := fx - i
	var v := fz - j
	var k := j * Bt.N + i
	var h00: float = Bt._hm[k]
	var h10: float = Bt._hm[k + 1]
	var h01: float = Bt._hm[k + Bt.N]
	var h11: float = Bt._hm[k + Bt.N + 1]
	if u + v <= 1.0:
		return h00 + u * (h10 - h00) + v * (h01 - h00)
	return h11 + (1.0 - u) * (h01 - h11) + (1.0 - v) * (h10 - h11)


static func boden_y() -> float:
	"""the floor of the gang and hall (valley height) = the ground at the face"""
	return Bt.H(EINGANG.x, EINGANG.y)


static func raum_bei(a: float, b: float) -> String:
	"""gang | halle | "" (lokal)"""
	if a >= -0.6 and a <= GANG_L + 0.2 and absf(b) <= OEFF_B * 0.5 + 0.05:
		return "gang"
	if a > GANG_L and a <= GANG_L + HALLE_L and absf(b) <= HALLE_B * 0.5:
		return "halle"
	return ""


static func deckung() -> Dictionary:
	"""how much rock lies over the gang (behind the portal rock) and the hall: the least, and where (valley) - the cave must
	never come out of the hill"""
	var y0 := boden_y()
	var lo := INF
	var wo := Vector2.ZERO
	var a := 6.8
	while a <= GANG_L + HALLE_L:
		var bb := OEFF_B * 0.5 + 0.8 if a <= GANG_L else HALLE_B * 0.5 + 0.4
		var b := -bb
		while b <= bb:
			var top := y0 + (OEFF_H + 0.5 if a <= GANG_L else HALLE_H + 0.4)
			var v := tal_xz(a, b)
			var d := Bt.H(v.x, v.y) - top
			if d < lo:
				lo = d
				wo = v
			b += 1.0
		a += 1.0
	return {"min": lo, "wo": wo}


# ---- every frame ----------------------------------------------------------------------------------------------------------------
func _process(dt: float) -> void:
	if main == null:
		return
	_t -= dt
	if _t <= 0.0:
		_t = 0.25
		_pruefen()
	if holder == null or not is_instance_valid(holder):
		return
	_platte_tick(dt)
	_stein_tick(dt)
	_figur_tick()
	if modus == "fahren" and robo != null:
		robo.eingabe = test_eingabe if test_eingabe is Vector2 else _befehl()
	if _person != null and is_instance_valid(_person) and _person.tasten != null:   # vehicles: R2 = Gas, L2 = Bremse / rückwärts
		var fz: bool = modus == "fahren" and robo != null and robo.ist_fahrzeug()
		_person.tasten.trigger_fahren = fz
		if robo != null:
			robo.trigger = _person.tasten.trigger() if fz else Vector2.ZERO
	_hud_tick()


func _befehl() -> Vector2:
	"""(vorwärts, rechts) der Figur. Am PC ist der grüne Stick beim Steuern ausgeblendet (_leisten) - rover_pad.gd schreibt
	_person.cmd dann nicht mehr (Tasten und Controller lenkten den Roboter darum nicht): direkt dort fragen"""
	var rp = main.get("rover_pad")
	if rp != null and not bool(rp.visible):
		return rp.command()
	return _person.cmd if _person != null else Vector2.ZERO


func aktiv_hier() -> bool:
	"""«Frei erkunden» im Bergtal: Erkunden an, keine Geschichte, kein Kapitel / Spiel"""
	var ex = main.get("explore")
	if ex == null or not bool(ex.on) or main.scene != "bergtal" or ex.get("person") == null:
		return false
	var kit = main.get("kit")
	if kit != null and bool(kit.get("running")):
		return false
	if ex.person.has_method("story") and ex.person.story() != null:
		return false
	return main.scenes.data.get("bergtal", null) != null


func _pruefen() -> void:
	var an := aktiv_hier()
	var b = main.scenes.data.get("bergtal", null) if main.get("scenes") != null else null
	if holder != null and (not is_instance_valid(holder) or b != bt):
		abbauen()                                        # the valley was built anew (place, season): build again
	if not an:
		if holder != null or robo != null or _haken_an:
			abbauen()
		return
	_person = main.explore.person
	_haken(true)
	var w = main.walker_pos()
	if w == null:
		w = main.view_cam.global_position if main.get("view_cam") != null else Vector3.ZERO
	var p: Vector3 = b.V(w)
	var d := Vector2(p.x, p.z).distance_to(EINGANG)
	if holder == null:
		if d < BAU_R:
			bt = b
			_bauen()
	elif d > WEG_R and modus == "" and (robo == null or not robo.aktiv):
		abbauen()
		return
	if holder != null:
		var innen_soll := d < INNEN_R or modus != ""
		if innen_soll and innen_n == null:
			_innen()
		elif not innen_soll and innen_n != null and d > INNEN_R + 40.0:
			innen_n.queue_free()
			innen_n = null
		if platte_ziel > 0.5 and modus == "" and not figur_drin and d > 45.0:
			platte_ziel = 0.0                            # nobody near: the plate goes down again


func _haken(on: bool) -> void:
	if _person == null or not is_instance_valid(_person):
		return
	var lists := [[_person.halte_haken, Callable(self, "_halten")], [_person.kamera_haken, Callable(self, "_kamera")],
			[_person.raum_haken, Callable(self, "_raum")], [_person.decke_haken, Callable(self, "_decke")]]
	if _person.tasten != null:
		lists.append([_person.tasten.aktion_haken, Callable(self, "_aktion")])
	if _person.hund != null:
		lists.append([_person.hund.wechsel_haken, Callable(self, "_wechsel")])
	if _person.get("leisten_haken") != null:
		lists.append([_person.leisten_haken, Callable(self, "_leisten")])
	for l in lists:
		var arr: Array = l[0]
		var cb: Callable = l[1]
		var da := arr.has(cb)
		if on and not da:
			arr.append(cb)
		elif not on and da:
			arr.erase(cb)
	if not on and _person.tasten != null:
		_person.tasten.trigger_fahren = false
	_haken_an = on


# ---- build / take down ----------------------------------------------------------------------------------------------------------
func _lite() -> bool:
	return Quality.lite() or str(main.get("quality")) == "simple"


func _bauen() -> void:
	_y0 = boden_y()
	holder = Node3D.new()
	holder.name = "hoehle_labor"
	var ang := -atan2(RICHTUNG.y, RICHTUNG.x)
	holder.transform = Transform3D(Basis(Vector3.UP, ang), Vector3(EINGANG.x, _y0, EINGANG.y))
	bt.tal.add_child(holder)
	platte = 0.0
	platte_ziel = 0.0
	_aussen()
	_clip(true)
	_ui_basis()


func abbauen() -> void:
	if modus != "":
		_zur_figur(false)
	if robo != null and is_instance_valid(robo):
		robo.entfernen()
		robo.queue_free()
	robo = null
	_figur_drin(false)
	for o in _ob_aussen:
		_ob_weg(o)
	_ob_aussen = []
	_ob_weg(_ob_platte)
	_ob_weg(_ob_sturz)
	_ob_platte = null
	_ob_sturz = null
	_clip(false)
	if holder != null and is_instance_valid(holder):
		holder.queue_free()
	holder = null
	innen_n = null
	_pivot = null
	_stein = null
	bt = null
	_ui_weg()
	_haken(false)


func _clip(on: bool) -> void:
	"""the ground of the valley is not drawn inside the portal (bergtal.clip_ground) - and again like before when taken down"""
	if bt == null:
		return
	if on:
		_clip_alt = {}
		var c := tal_xz(3.0, 0.0)
		var cell := Vector2i(clampi(int(floor((c.x - Bt.LO) / Bt.CH)), 0, 7), clampi(int(floor((c.y - Bt.LO) / Bt.CH)), 0, 7))
		var mis: Array = bt._chunk_mi.get(cell, [])
		for mi in mis:
			_clip_alt[mi] = (mi as MeshInstance3D).material_override
		var n0: int = main.ground_mats.size()
		bt.clip_ground([[c, Vector2(3.7, OEFF_B * 0.5 + 0.12), -atan2(RICHTUNG.y, RICHTUNG.x), _y0 - 0.06, _y0 + OEFF_H + 0.06]])
		_clip_mat = main.ground_mats[-1] if main.ground_mats.size() > n0 else null
	else:
		for mi in _clip_alt:
			if is_instance_valid(mi):
				(mi as MeshInstance3D).material_override = _clip_alt[mi]
		_clip_alt = {}
		if _clip_mat != null:
			main.ground_mats.erase(_clip_mat)
		_clip_mat = null


# ---- small helpers (local frame of the holder) -------------------------------------------------------------------------------
func L(a: float, y: float, b: float) -> Vector3:
	return Vector3(a, y, b)


func W(a: float, y: float, b: float) -> Vector3:
	"""local -> world"""
	return holder.global_transform * Vector3(a, y, b)


func lokal(w: Vector3) -> Vector3:
	"""world -> local (a, y, b)"""
	return holder.global_transform.affine_inverse() * w


func hoehe_lokal(a: float, b: float) -> float:
	"""the ground of the valley at (a, b) over the floor of the cave"""
	var v := tal_xz(a, b)
	return hoehe_netz(v.x, v.y) - _y0


func _box(par: Node3D, groesse: Vector3, p: Vector3, mt: Material, rot := Vector3.ZERO, zwilling := false) -> MeshInstance3D:
	var bm := BoxMesh.new()
	bm.size = groesse
	var mi: MeshInstance3D
	if zwilling:
		mi = main.add_mesh(par, bm, p, mt, "stone", rot)
	else:
		mi = MeshInstance3D.new()
		mi.mesh = bm
		mi.position = p
		mi.rotation = rot
		mi.material_override = mt
		par.add_child(mi)
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF if _lite() else GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	return mi


func _kollider(par: Node3D, groesse: Vector3, p: Vector3, rot := Vector3.ZERO, reib := 0.8) -> StaticBody3D:
	"""a static box the robot stands on / runs against (layer 1 like the lab)"""
	var sb := StaticBody3D.new()
	sb.collision_layer = 1
	sb.collision_mask = 0
	sb.position = p
	sb.rotation = rot
	var pm := PhysicsMaterial.new()
	pm.friction = reib
	sb.physics_material_override = pm
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = groesse
	cs.shape = bs
	sb.add_child(cs)
	par.add_child(sb)
	return sb


func _mat(c: Color, rough := 0.9, metal := 0.0) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = c
	m.roughness = rough
	m.metallic = metal
	return m


func _glow(c: Color, e := 2.0) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = c
	m.emission_enabled = true
	m.emission = c
	m.emission_energy_multiplier = e
	return m


func _lampe(par: Node3D, p: Vector3, col: Color, energie: float, reichweite: float, schatten := false) -> OmniLight3D:
	var l := OmniLight3D.new()
	l.position = p
	l.light_color = col
	l.light_energy = energie
	l.omni_range = reichweite
	l.shadow_enabled = schatten and not _lite()
	l.distance_fade_enabled = true                    # far away: no cost
	l.distance_fade_begin = 60.0
	l.distance_fade_length = 20.0
	par.add_child(l)
	return l


# ---- outside: the rock with the plate, the tracks, the stone ----------------------------------------------------------------
func _aussen() -> void:
	var lite := _lite()
	# Besitzer 21.12.2026 «Dunkler + rauer»: the rock of the entrance in the colour of the slope round it (measured on the
	# picture: the old grey gneiss 7c7a74 looked lighter and smoother than the ground there) and with a rougher surface
	var fels: Material = _fels_mat(FELS_FARBE[0])
	var fels2: Material = _fels_mat(FELS_FARBE[1])
	var fels3: Material = _fels_mat(FELS_FARBE[2])
	var hb := OEFF_B * 0.5
	var rng := RandomNumberGenerator.new()
	rng.seed = 4848
	var feine := 1 if lite else 2
	# the portal rock: three rough masses (left, right, over the opening), sunk into the slope - shaped like the boulders
	# round about, the opening cut out of them; boxes (invisible) for the robot
	var massen := [[Vector3(2.8, 0.9, -(hb + 2.5)), Vector3(7.0, 4.6, 5.4), fels], [Vector3(2.6, 0.7, hb + 2.4), Vector3(6.6, 4.2, 5.2), fels2],
			[Vector3(3.4, OEFF_H + 1.45, 0.0), Vector3(7.4, 2.9, 6.6), fels], [Vector3(5.6, OEFF_H + 1.9, -0.5), Vector3(5.5, 3.2, 9.0), fels3]]
	for i in range(massen.size()):
		var m: Array = massen[i]
		var mi := MeshInstance3D.new()
		mi.mesh = _brocken(m[0], m[1], 4848 + i * 17, 14 * feine, 9 * feine)
		mi.material_override = m[2]
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF if lite else GeometryInstance3D.SHADOW_CASTING_SETTING_ON
		holder.add_child(mi)
	for s in [-1.0, 1.0]:
		_kollider(holder, Vector3(6.4, 5.0, 4.8), L(3.0, 0.5, s * (hb + 2.4)))
	_kollider(holder, Vector3(7.0, 2.6, OEFF_B + 0.4), L(3.4, OEFF_H + 1.3, 0.0))
	for i in range(4 if lite else 9):                    # boulders round about, like the others on the slope
		var s := -1.0 if i % 2 == 0 else 1.0
		var bq := s * rng.randf_range(hb + 4.5, hb + 9.0)
		var aq := rng.randf_range(-3.0, 4.0)
		var r := rng.randf_range(0.4, 1.3)
		var mi2 := MeshInstance3D.new()
		mi2.mesh = _brocken(L(aq, hoehe_lokal(aq, bq) + r * 0.25, bq), Vector3(r * 2.2, r * 1.4, r * 1.9), 900 + i, 8, 5)
		mi2.material_override = [fels, fels2, fels3][i % 3]
		holder.add_child(mi2)
	var geroell: Material = _fels_mat(FELS_FARBE[2])
	for i in range(6 if lite else 16):                   # rubble at the foot of the rock (not on the tracks)
		var s := -1.0 if i % 2 == 0 else 1.0
		var bq := s * rng.randf_range(hb + 0.5, hb + 5.0)
		var aq := rng.randf_range(-1.4, -0.3)
		var r := rng.randf_range(0.1, 0.32)
		var mi3 := MeshInstance3D.new()
		mi3.mesh = _brocken(L(aq, hoehe_lokal(aq, bq) + r * 0.2, bq), Vector3(r * 2.0, r * 1.2, r * 1.7), 700 + i, 6, 4)
		mi3.material_override = geroell if i % 3 else fels2
		holder.add_child(mi3)
	# the plate: hinged at its top, opens out and up like a garage door; outside the same rock
	_pivot = Node3D.new()
	_pivot.name = "platte"
	_pivot.position = L(-0.45, OEFF_H + 0.18, 0.0)
	holder.add_child(_pivot)
	var ph := OEFF_H + 0.18 + 0.2                        # down into the gravel a little
	var pm := MeshInstance3D.new()
	# 21.12.2026 (getarnt): wider and a little higher than before - through the seams between the plate and the rock masses one
	# saw the lit gang (a warm glow) and the bright hall; now the plate overlaps the rock round the opening
	pm.mesh = _brocken(Vector3(0.12, -ph * 0.5 + 0.15, 0.0), Vector3(0.62, ph + 0.6, OEFF_B + 1.15), 5151, 16 * feine, 10 * feine, true)
	pm.material_override = fels
	pm.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF if lite else GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	_pivot.add_child(pm)
	_box(_pivot, Vector3(0.22, ph + 0.2, OEFF_B + 0.9), Vector3(0.3, -ph * 0.5 + 0.1, 0.0), fels2)   # (no gap at the rounded corners)
	_kollider(_pivot, Vector3(0.42, ph, OEFF_B + 0.36), Vector3(0.21, -ph * 0.5, 0.0))
	# Tarnung (Besitzer 21.12.2026: von weit darf nichts auffallen): a sill of gravel under the front of the plate - there the
	# ground of the valley is cut out (clip), one saw through it at the corners. (The plate itself is wider now, see above.)
	_box(holder, Vector3(0.6, 0.4, OEFF_B + 0.24), L(-0.36, -0.28, 0.0), main.mat(Color(0.22, 0.22, 0.2)))
	# the stone to press: a plain boulder at the foot of the rock, a little apart
	_stein = Node3D.new()
	_stein.name = "stein"
	_stein.position = L(STEIN.x, hoehe_lokal(STEIN.x, STEIN.y), STEIN.y)
	holder.add_child(_stein)
	var sm := MeshInstance3D.new()
	sm.mesh = _brocken(Vector3(0, 0.16, 0), Vector3(0.85, 0.55, 0.7), 333, 9, 6)
	sm.material_override = fels2
	_stein.add_child(sm)
	_spuren(rng)
	# obstacles for the figure (outside): the rock beside and over the opening, the closed plate
	for s in [-1.0, 1.0]:
		_ob_aussen.append(_ob_box(L(1.2, 0, s * (hb + 2.8)), 3.8, 5.6))
	_ob_platte = _ob_box(L(-0.35, 0, 0), 0.6, OEFF_B + 0.3)
	_ob_sturz = _ob_box(L(3.6, 0, 0), 5.2, OEFF_B)


func _fels_mat(c: Color) -> Material:
	"""rock of the entrance: the plain material of main (with its fine structure), rougher: stronger bumps, finer"""
	var m: StandardMaterial3D = (main.mat(c) as StandardMaterial3D).duplicate()
	m.roughness = 1.0
	if m.normal_enabled:
		m.normal_scale = 1.0
		m.uv1_scale = Vector3(2.4, 2.4, 2.4)
	return m


func _brocken(c: Vector3, gr: Vector3, sd: int, seg: int, ringe: int, platte := false) -> ArrayMesh:
	"""a rough rock: a sphere stretched to gr (whole size) round c (local frame), bumped by noise, with hard facets; the gang
	is kept free (no corner of it reaches into the opening / the gang behind it). platte: the slab of the door (flat back)"""
	var fn := FastNoiseLite.new()
	fn.seed = sd
	fn.frequency = 0.55
	var sp := SphereMesh.new()
	sp.radius = 0.5
	sp.height = 1.0
	sp.radial_segments = maxi(6, seg)
	sp.rings = maxi(3, ringe)
	var arr: Array = sp.get_mesh_arrays()
	var vs: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
	var idx: PackedInt32Array = arr[Mesh.ARRAY_INDEX]
	var hb := OEFF_B * 0.5
	var out := PackedVector3Array()
	out.resize(vs.size())
	for i in range(vs.size()):
		var v: Vector3 = vs[i]
		var n := v.normalized() if v.length() > 0.001 else Vector3.UP
		var k := 1.0 + 0.22 * fn.get_noise_3dv(n * 2.2) + 0.08 * fn.get_noise_3dv(n * 6.0 + Vector3(9, 9, 9)) \
				+ 0.05 * fn.get_noise_3dv(n * 13.0 + Vector3(3, 7, 1))           # (21.12.2026: rougher)
		var q := Vector3(v.x * gr.x, v.y * gr.y, v.z * gr.z) * k
		if platte:
			q.x = minf(q.x, 0.1)                           # the back of the slab is flat (it closes the opening)
			q.x = maxf(q.x, -0.42)
		else:
			q += c
			if q.x > -1.0 and q.x < GANG_L and q.y < OEFF_H + 0.06 and absf(q.z) < hb + 0.05:   # keep the opening free
				var dz := hb + 0.05 - absf(q.z)
				var dy := OEFF_H + 0.06 - q.y
				if dz < dy or q.y < 0.0:
					q.z = signf(q.z if q.z != 0.0 else 1.0) * (hb + 0.05)
				else:
					q.y = OEFF_H + 0.06
			q -= c
		out[i] = q + c
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for t in range(0, idx.size(), 3):                    # hard facets: every triangle its own normal
		var a: Vector3 = out[idx[t]]
		var b2: Vector3 = out[idx[t + 1]]
		var c2: Vector3 = out[idx[t + 2]]
		var nn := (b2 - a).cross(c2 - a)
		nn = -nn.normalized() if nn.length() > 1e-6 else Vector3.UP
		for v3 in [a, b2, c2]:
			st.set_normal(nn)
			st.add_vertex(v3)
	return st.commit()


func _spuren(rng: RandomNumberGenerator) -> void:
	"""«Reifenspuren im Kies» - Besitzer 21.12.2026: der Eingang soll getarnt sein, die Spuren nur ein feines Detail. Kein
	heller Kiesweg und keine zwei durchgehenden schwarzen Linien mehr: nur leicht dunklerer, verwischter Kies, die zwei
	Reifenspuren darin schwach und immer wieder unterbrochen. Von weit (> SPUR_SICHT m) nicht zu sehen (blenden aus), von nah nur
	bei genauem Hinschauen"""
	var lite := _lite()
	var weg := [Vector2(-0.4, -0.2), Vector2(-3.0, -0.1), Vector2(-6.0, 0.9), Vector2(-9.0, 3.2), Vector2(-11.2, 6.6), Vector2(-12.6, 10.5),
			Vector2(-13.2, 15.0)]
	var pts := PackedVector2Array()
	for i in range(weg.size() - 1):                      # dense (every 0.5 m) along the way
		var p0: Vector2 = weg[i]
		var p1: Vector2 = weg[i + 1]
		var k := int(ceil(p0.distance_to(p1) / 0.5))
		for j in range(k):
			pts.append(p0.lerp(p1, float(j) / float(k)))
	pts.append(weg[-1])
	var kies := _spur_mat(Color(0.3, 0.29, 0.27), _kies_tex(), SPUR_KIES)
	var reifen := _spur_mat(Color(0.25, 0.24, 0.22), _profil_tex(), SPUR_REIFEN)
	_band(pts, 0.0, 2.2, 0.04, kies, 1.0, 0.4, 0.0)
	for s in [-0.62, 0.62]:
		_band(pts, s, 0.28, 0.05, reifen, 1.0, 1.0 / 0.6, 0.45 if s < 0.0 else 0.6)
	if lite:
		return
	var mm := MultiMesh.new()                            # loose gravel round the way (small, only seen from close)
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	var sm := SphereMesh.new()
	sm.radius = 0.5
	sm.height = 1.0
	sm.radial_segments = 5
	sm.rings = 3
	mm.mesh = sm
	var n := 160
	mm.instance_count = n
	for i in range(n):
		var p: Vector2 = pts[rng.randi() % pts.size()]
		var q := p + Vector2(rng.randf_range(-1.0, 1.0), rng.randf_range(-2.0, 2.0))
		if absf(absf(q.y - p.y) - 0.62) < 0.2:
			q.y += 0.35                                  # not on the tracks themselves
		var r := rng.randf_range(0.02, 0.05)
		mm.set_instance_transform(i, Transform3D(Basis.from_euler(Vector3(rng.randf(), rng.randf() * TAU, 0)).scaled(Vector3(r * 2, r * 1.2, r * 1.7)),
				L(q.x, hoehe_lokal(q.x, q.y) + r * 0.3, q.y)))
		var g := rng.randf_range(0.36, 0.52)
		mm.set_instance_color(i, Color(g, g * 0.97, g * 0.9))
	var mmi := MultiMeshInstance3D.new()
	mmi.multimesh = mm
	var gm := StandardMaterial3D.new()
	gm.vertex_color_use_as_albedo = true
	gm.roughness = 1.0
	mmi.material_override = gm
	mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mmi.visibility_range_end = SPUR_SICHT
	holder.add_child(mmi)


func _spur_mat(c: Color, tex: Texture2D, staerke: float) -> ShaderMaterial:
	"""a faint darkening of the ground: single dark grains (shaders/hoehle_spur.gdshader) - fewer with the distance, none
	beyond SPUR_SICHT"""
	var m := ShaderMaterial.new()
	m.shader = SPUR_SHADER
	m.set_shader_parameter("farbe", c)
	m.set_shader_parameter("muster", tex)
	m.set_shader_parameter("staerke", staerke)
	m.set_shader_parameter("sicht_nah", 3.0)
	m.set_shader_parameter("sicht_fern", SPUR_SICHT - 3.0)
	return m


func _band(pts: PackedVector2Array, ab: float, breite: float, lift: float, mt: Material, alpha0: float, v_m: float, luecken := 0.0) -> void:
	"""a ribbon on the ground along pts (a, b), ab = beside the line, fading out at the far end; luecken > 0: broken (the
	gravel covers the track again here and there)"""
	var fn := FastNoiseLite.new()
	fn.seed = 4811 + int(ab * 100.0)
	fn.frequency = 0.35
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var v := 0.0
	var prev := Vector3.ZERO
	var rows := []
	for i in range(pts.size()):
		var p: Vector2 = pts[i]
		var d: Vector2 = (pts[mini(i + 1, pts.size() - 1)] - pts[maxi(i - 1, 0)]).normalized()
		var nrm := Vector2(-d.y, d.x)
		var c := p + nrm * ab
		var row := []
		for s in [-0.5, 0.5]:
			var q: Vector2 = c + nrm * breite * s
			row.append(L(q.x, hoehe_lokal(q.x, q.y) + lift, q.y))
		var mid: Vector3 = (row[0] + row[1]) * 0.5
		if i > 0:
			v += mid.distance_to(prev)
		prev = mid
		var f := float(i) / float(pts.size() - 1)
		var al := alpha0 * (1.0 - smoothstep(0.45, 1.0, f)) * (1.0 - 0.6 * smoothstep(0.0, 0.08, 0.08 - f)) * (0.7 + 0.3 * sin(v * 1.7 + ab * 3.0))
		if luecken > 0.0:
			al *= smoothstep(luecken - 0.2, luecken + 0.25, 0.5 + 0.5 * fn.get_noise_1d(v * 4.0))
		rows.append([row, v, al])
	for i in range(rows.size() - 1):
		var r0: Array = rows[i]
		var r1: Array = rows[i + 1]
		var quad := [[r0[0][0], 0.0, r0[1], r0[2]], [r0[0][1], 1.0, r0[1], r0[2]], [r1[0][1], 1.0, r1[1], r1[2]],
				[r0[0][0], 0.0, r0[1], r0[2]], [r1[0][1], 1.0, r1[1], r1[2]], [r1[0][0], 0.0, r1[1], r1[2]]]
		for q in quad:
			st.set_color(Color(1, 1, 1, float(q[3])))
			st.set_uv(Vector2(float(q[1]), float(q[2]) * v_m))
			st.set_normal(Vector3.UP)
			st.add_vertex(q[0])
	var mi := MeshInstance3D.new()
	mi.mesh = st.commit()
	mi.material_override = mt
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.visibility_range_end = SPUR_SICHT
	holder.add_child(mi)


static func _profil_tex() -> ImageTexture:
	"""the tread of a quad tyre (chevrons), soft"""
	var img := Image.create(32, 32, false, Image.FORMAT_RGBA8)
	for y in range(32):
		for x in range(32):
			var u := absf(float(x) - 15.5) / 16.0
			var k := fposmod(float(y) / 32.0 * 2.0 + u * 0.9, 1.0)
			var stollen := 1.0 if k < 0.45 else 0.35
			var rand := 1.0 - smoothstep(0.75, 1.0, u)
			img.set_pixel(x, y, Color(1, 1, 1, stollen * rand))
	return ImageTexture.create_from_image(img)


static func _kies_tex() -> ImageTexture:
	var img := Image.create(64, 64, false, Image.FORMAT_RGBA8)
	var rng := RandomNumberGenerator.new()
	rng.seed = 77
	for y in range(64):
		for x in range(64):
			var u := absf(float(x) - 31.5) / 32.0
			var g := rng.randf_range(0.75, 1.1)
			img.set_pixel(x, y, Color(g, g, g * 0.97, (1.0 - smoothstep(0.55, 1.0, u)) * rng.randf_range(0.6, 1.0)))
	return ImageTexture.create_from_image(img)


# ---- inside: the dark gang, then light and the lab --------------------------------------------------------------------------
func _innen() -> void:
	var lite := _lite()
	innen_n = Node3D.new()
	innen_n.name = "innen"
	holder.add_child(innen_n)
	var hb := OEFF_B * 0.5
	var fels_dunkel: Material = main.mat(Color("3a3936"))
	var boden := _mat(Color(0.22, 0.21, 0.2))
	# gang: floor (from the plate), walls and ceiling behind the portal rock, everything for the robot as well
	_box(innen_n, Vector3(GANG_L + 0.1, 0.5, OEFF_B + 0.2), L(GANG_L * 0.5 - 0.05, -0.25, 0), boden)
	_kollider(innen_n, Vector3(GANG_L + 1.0, 0.5, OEFF_B + 0.4), L(GANG_L * 0.5 - 0.3, -0.25, 0), Vector3.ZERO, 0.85)
	# Fahrzeuge (Besitzer 21.12.2026 Nr. 46, Quad / Mover mit echter Fahrdynamik): vom Ende des Gangbodens (a = −0.8) eine
	# Kies-Rampe auf den Hang hinaus - sonst fallen die Räder über eine Kante von ~30 cm (Laufroboter steigen darüber)
	var a_e := -2.8
	var ve := tal_xz(a_e, 0.0)
	var te := hoehe_netz(ve.x, ve.y) - _y0
	if te < -0.1:
		FZG._keil(innen_n, L(a_e, te, -(hb + 0.2)), -0.8 - a_e, -te, OEFF_B + 0.4, false, boden, "kies")
	var g0 := 4.0                                        # (in the portal rock and behind it)
	for s in [-1.0, 1.0]:
		_box(innen_n, Vector3(GANG_L - g0 + 0.4, OEFF_H + 0.6, 0.8), L((g0 + GANG_L) * 0.5, OEFF_H * 0.5, s * (hb + 0.4)), fels_dunkel)
		_kollider(innen_n, Vector3(GANG_L - g0 + 0.4, OEFF_H + 0.6, 0.8), L((g0 + GANG_L) * 0.5, OEFF_H * 0.5, s * (hb + 0.4)))
		for k in range(3 if lite else 6):                # rough walls
			_box(innen_n, Vector3(0.9, 0.5 + 0.12 * (k % 3), 0.3), L(4.6 + k * 1.5, 0.4 + float((k * 7) % 5) * 0.42, s * (hb - 0.02)),
					fels_dunkel, Vector3(0.1 * s, 0.15 * k, 0.2))
	_box(innen_n, Vector3(GANG_L - g0 + 0.4, 0.5, OEFF_B + 1.6), L((g0 + GANG_L) * 0.5, OEFF_H + 0.25, 0), fels_dunkel)
	# the last metres become the lab: concrete, a steel frame, a light strip on the floor
	var beton := _mat(Color(0.7, 0.71, 0.72), 0.8)
	var stahl := _mat(Color(0.32, 0.35, 0.38), 0.4, 0.6)
	for s in [-1.0, 1.0]:
		_box(innen_n, Vector3(3.0, OEFF_H, 0.12), L(GANG_L - 1.5, OEFF_H * 0.5, s * (hb - 0.06)), beton)
		_box(innen_n, Vector3(0.2, OEFF_H, 0.2), L(GANG_L - 0.1, OEFF_H * 0.5, s * (hb - 0.1)), stahl)
		_box(innen_n, Vector3(3.0, 0.04, 0.06), L(GANG_L - 1.5, 0.03, s * (hb - 0.18)), _glow(Color(0.55, 0.8, 1.0), 1.6))
	_box(innen_n, Vector3(0.2, 0.2, OEFF_B), L(GANG_L - 0.1, OEFF_H - 0.1, 0), stahl)
	_lampe(innen_n, L(8.5, 2.2, 0), Color(1.0, 0.78, 0.55), 0.35, 4.0)
	if not lite:
		_lampe(innen_n, L(11.8, 2.2, 0), Color(0.85, 0.92, 1.0), 0.7, 5.0)
	# the hall
	_halle()


func _halle() -> void:
	var lite := _lite()
	var a0 := GANG_L
	var a1 := GANG_L + HALLE_L
	var am := (a0 + a1) * 0.5
	var bb := HALLE_B * 0.5
	var hb := OEFF_B * 0.5
	var wand := _mat(Color(0.78, 0.79, 0.8), 0.85)
	var decke := _mat(Color(0.28, 0.29, 0.31), 0.9)
	var rand := _mat(Color(0.5, 0.51, 0.52), 0.85)
	var hall := Node3D.new()
	hall.name = "halle"
	innen_n.add_child(hall)
	# floor round the course (the course has its own 20 × 20 m floor in the middle)
	var kurs := 20.0
	for e in [[Vector3(a0 + 1.0, 0, 0), Vector3(2.0, 0.5, HALLE_B)], [Vector3(a1 - 1.0, 0, 0), Vector3(2.0, 0.5, HALLE_B)],
			[Vector3(am, 0, -(kurs * 0.5 + 1.0)), Vector3(kurs, 0.5, 2.0)], [Vector3(am, 0, kurs * 0.5 + 1.0), Vector3(kurs, 0.5, 2.0)]]:
		var c: Vector3 = e[0]
		var gr: Vector3 = e[1]
		_box(hall, gr, L(c.x, -0.25, c.z), rand)
		_kollider(hall, gr, L(c.x, -0.25, c.z))
	var kn := Node3D.new()
	kn.name = "parcours"
	kn.position = L(am, 0, 0)
	hall.add_child(kn)
	GEL.build(kn)                                     # the course of the Roboter-Labor (ramp, step, gravel, ditch …)
	# walls: west with the opening of the gang, east, north, south; ceiling
	var wd := 0.4
	for s in [-1.0, 1.0]:
		var w := bb - hb
		_box(hall, Vector3(wd, HALLE_H, w), L(a0 - wd * 0.5, HALLE_H * 0.5, s * (hb + w * 0.5)), wand)
		_kollider(hall, Vector3(wd, HALLE_H, w), L(a0 - wd * 0.5, HALLE_H * 0.5, s * (hb + w * 0.5)))
		_box(hall, Vector3(HALLE_L + 2 * wd, HALLE_H, wd), L(am, HALLE_H * 0.5, s * (bb + wd * 0.5)), wand)
		_kollider(hall, Vector3(HALLE_L + 2 * wd, HALLE_H, wd), L(am, HALLE_H * 0.5, s * (bb + wd * 0.5)))
	_box(hall, Vector3(wd, HALLE_H - OEFF_H, OEFF_B), L(a0 - wd * 0.5, (HALLE_H + OEFF_H) * 0.5, 0), wand)
	_box(hall, Vector3(wd, HALLE_H, HALLE_B), L(a1 + wd * 0.5, HALLE_H * 0.5, 0), wand)
	_kollider(hall, Vector3(wd, HALLE_H, HALLE_B), L(a1 + wd * 0.5, HALLE_H * 0.5, 0))
	_box(hall, Vector3(HALLE_L + 2 * wd, wd, HALLE_B + 2 * wd), L(am, HALLE_H + wd * 0.5, 0), decke)
	# a dark band low on the walls, light strips under the ceiling
	var sockel := _mat(Color(0.3, 0.31, 0.33), 0.8)
	for s in [-1.0, 1.0]:
		_box(hall, Vector3(HALLE_L, 0.35, 0.05), L(am, 0.175, s * (bb - 0.03)), sockel)
	var led := _glow(Color(0.92, 0.96, 1.0), 2.4)
	for k in range(4):
		_box(hall, Vector3(HALLE_L - 3.0, 0.06, 0.22), L(am, HALLE_H - 0.05, -bb + 3.0 + k * (HALLE_B - 6.0) / 3.0), led)
	var lichter := [[a0 + 6.0, -6.0], [a1 - 6.0, 6.0]] if lite else [[a0 + 6.0, -6.0], [a0 + 6.0, 6.0], [a1 - 6.0, -6.0], [a1 - 6.0, 6.0]]
	for i in range(lichter.size()):
		_lampe(hall, L(float(lichter[i][0]), HALLE_H - 0.5, float(lichter[i][1])), Color(0.95, 0.97, 1.0), 1.5 if lite else 1.15, 16.0, i == 0)
	# the workbench (beside the gang, north of it): table, screen, tools, boxes
	var holz := _mat(Color(0.55, 0.42, 0.28), 0.8)
	var bank := Node3D.new()
	bank.name = "werkbank"
	bank.position = L(a0 + 0.9, 0, 5.8)
	hall.add_child(bank)
	_box(bank, Vector3(1.0, 0.06, 3.2), Vector3(0, 0.92, 0), holz)
	_kollider(bank, Vector3(1.0, 0.95, 3.2), Vector3(0, 0.47, 0))
	for p in [Vector2(-0.42, -1.5), Vector2(0.42, -1.5), Vector2(-0.42, 1.5), Vector2(0.42, 1.5)]:
		_box(bank, Vector3(0.06, 0.9, 0.06), Vector3(p.x, 0.45, p.y), _mat(Color(0.3, 0.32, 0.34), 0.5, 0.5))
	_box(bank, Vector3(0.9, 0.04, 3.0), Vector3(0, 0.25, 0), holz)
	_box(bank, Vector3(0.06, 0.5, 0.8), Vector3(-0.3, 1.25, -0.6), _mat(Color(0.08, 0.08, 0.09), 0.4))
	_box(bank, Vector3(0.02, 0.44, 0.74), Vector3(-0.26, 1.25, -0.6), _glow(Color(0.25, 0.55, 0.8), 1.2))
	_box(bank, Vector3(0.18, 0.12, 0.25), Vector3(0.1, 1.01, 0.5), _mat(Color(0.85, 0.45, 0.1), 0.6))
	_box(bank, Vector3(0.3, 0.08, 0.12), Vector3(0.2, 0.99, 1.1), _mat(Color(0.2, 0.2, 0.22), 0.4, 0.7))
	_box(bank, Vector3(0.04, 1.2, 2.6), Vector3(-0.48, 1.7, 0), _mat(Color(0.45, 0.47, 0.5), 0.7))   # tool wall
	for k in range(6):
		_box(bank, Vector3(0.05, 0.35 - 0.04 * (k % 3), 0.05), Vector3(-0.43, 1.75, -1.0 + k * 0.4), _mat(Color(0.25, 0.25, 0.27), 0.4, 0.7))
	if not lite:
		for k in range(3):
			_box(bank, Vector3(0.6, 0.35, 0.45), Vector3(0.0, 0.18, -0.9 + k * 0.62), _mat([Color(0.2, 0.4, 0.7), Color(0.75, 0.25, 0.2), Color(0.35, 0.36, 0.38)][k], 0.6))
	var schild := Label3D.new()
	schild.text = T.t("Roboter-Labor")
	schild.font_size = 64
	schild.pixel_size = 0.006
	schild.modulate = Color(0.95, 0.62, 0.15)
	schild.position = L(a0 + 0.04, 3.3, 0)
	schild.rotation = Vector3(0, PI / 2.0, 0)          # (readable from the hall)
	hall.add_child(schild)
	# the parking place of the robot (where it is put back): orange lines on the floor
	var orange := _glow(Color(0.94, 0.62, 0.15), 0.6)
	var ps := ROBO_START
	for s in [-1.0, 1.0]:
		_box(hall, Vector3(2.0, 0.01, 0.05), L(ps.x, 0.006, ps.y + s * 0.8), orange)
		_box(hall, Vector3(0.05, 0.01, 1.6), L(ps.x + s * 1.0, 0.006, ps.y), orange)


# ---- the plate and the stone --------------------------------------------------------------------------------------------------
func stein_druecken() -> void:
	"""«Stein drücken»: the plate goes up (or down again, when nobody needs it open)"""
	_stein_t = 0.0
	_ton("klick")
	if platte_ziel < 0.5:
		platte_ziel = 1.0
		main.start_info = T.t("Ein leises Klicken im Fels … die Felsplatte hebt sich")
	elif modus == "" and (robo == null or not robo.aktiv or bool(robo.innen)):
		platte_ziel = 0.0
		main.start_info = T.t("Die Felsplatte senkt sich wieder")
	_ton("riegel")


func _ton(nm: String) -> void:
	var k = main.get("klang")
	if k != null and k.has_method("kit_ton"):
		k.kit_ton(nm)


func _platte_tick(dt: float) -> void:
	if _pivot == null:
		return
	var vor := platte
	platte = move_toward(platte, platte_ziel, dt / PLATTE_S)
	if platte != vor:
		var e := smoothstep(0.0, 1.0, platte)
		_pivot.rotation = Vector3(0, 0, -deg_to_rad(96.0) * e)
		if (vor < 1.0 and platte >= 1.0) or (vor > 0.0 and platte <= 0.0):
			_ton("klick")
	var offen := platte > 0.85
	if offen and _ob_platte != null:
		_ob_weg(_ob_platte)
		_ob_platte = null
	elif platte < 0.5 and _ob_platte == null and holder != null:
		_ob_platte = _ob_box(L(-0.35, 0, 0), 0.6, OEFF_B + 0.3)


func platte_offen() -> bool:
	return platte > 0.85


func _stein_tick(dt: float) -> void:
	if _stein == null:
		return
	if _stein_t >= 0.0:
		_stein_t += dt
		var k := clampf(_stein_t / 0.25, 0.0, 1.0) if _stein_t < 0.6 else clampf(1.0 - (_stein_t - 0.6) / 0.4, 0.0, 1.0)
		_stein.position.y = hoehe_lokal(STEIN.x, STEIN.y) - 0.06 * k
		if _stein_t > 1.0:
			_stein_t = -1.0


func am_stein() -> bool:
	if _person == null or not _person.ok() or holder == null or modus != "":
		return false
	var p := lokal(_person.actor.global_position)
	return Vector2(p.x, p.z).distance_to(STEIN) < STEIN_R


# ---- the figure: in the cave (decks, walls), stops in the entrance -----------------------------------------------------------
func _figur_tick() -> void:
	if _person == null or not _person.ok():
		return
	var p := lokal(_person.actor.global_position)
	var raum := raum_bei(p.x, p.z)
	var drin := false
	if figur_drin:
		drin = raum != "" and p.y < 2.0
	else:
		drin = raum == "gang" and p.x < 1.4 and p.y < 1.2 and platte_offen()   # stepped in through the open plate
	if drin != figur_drin:
		_figur_drin(drin)
	if not scharf and (p.x < AUSLOESER.x - 1.0 or p.x > AUSLOESER.y + 1.0 or raum == ""):
		scharf = true
	if figur_drin and scharf and modus == "" and p.x >= AUSLOESER.x and p.x <= AUSLOESER.y:
		hin()


func _figur_drin(on: bool) -> void:
	if on == figur_drin or bt == null:
		figur_drin = on if bt != null else false
		return
	figur_drin = on
	for d in _decks:
		bt.decks.erase(d)
	_decks = []
	for o in _ob_innen:
		_ob_weg(o)
	_ob_innen = []
	if on:
		var hb := OEFF_B * 0.5
		var c1 := tal_xz(GANG_L * 0.5 - 0.3, 0)
		var c2 := tal_xz(GANG_L + HALLE_L * 0.5, 0)
		var rot := atan2(RICHTUNG.y, RICHTUNG.x)
		_decks = [[c1, Vector2(GANG_L * 0.5 + 0.5, hb + 0.2), rot, _y0], [c2, Vector2(HALLE_L * 0.5, HALLE_B * 0.5), rot, _y0]]
		for d in _decks:
			bt.decks.push_front(d)                        # before the bridges (nothing else lies here)
		_ob_weg(_ob_sturz)
		_ob_sturz = null
		for s in [-1.0, 1.0]:
			_ob_innen.append(_ob_box(L(GANG_L * 0.5, 0, s * (hb + 0.3)), GANG_L, 0.6))
			_ob_innen.append(_ob_box(L(GANG_L - 0.2, 0, s * (HALLE_B * 0.25 + hb * 0.5 + 0.2)), 0.6, HALLE_B * 0.5 - hb))
			_ob_innen.append(_ob_box(L(GANG_L + HALLE_L * 0.5, 0, s * (HALLE_B * 0.5 + 0.3)), HALLE_L, 0.6))
		_ob_innen.append(_ob_box(L(GANG_L + HALLE_L + 0.3, 0, 0), 0.6, HALLE_B))
		_ob_innen.append(_ob_box(L(GANG_L + 0.9, 0, 5.8), 1.0, 3.2))   # the workbench
	elif _ob_sturz == null and holder != null:
		_ob_sturz = _ob_box(L(3.6, 0, 0), 5.2, OEFF_B)


func _ob_box(c: Vector3, sa: float, sb: float):
	"""an obstacle of main (people, animals): a box sa (along a) × sb around the local point c - returns it (to take it away)"""
	var w := holder.global_transform * c
	var rot := holder.global_rotation.y
	var n0: int = main.obstacles.size()
	main.add_obstacle_box(w, sa, sb, rot)
	if main.obstacles.size() > n0:
		var o: Dictionary = main.obstacles[-1]
		o["ht"] = 4.0
		return o
	return null


func _ob_weg(o) -> void:
	if o == null or not (o is Dictionary):
		return
	var c: Vector2 = o["c"]
	var ext := (o["h"] as Vector2).length() if o.has("h") else float(o.get("r", 1.0))
	var cell := 4.0                                      # main.OB_CELL
	for x in range(int(floor((c.x - ext) / cell)), int(floor((c.x + ext) / cell)) + 1):
		for z in range(int(floor((c.y - ext) / cell)), int(floor((c.y + ext) / cell)) + 1):
			var k := Vector2i(x, z)
			if main.ob_grid.has(k):
				(main.ob_grid[k] as Array).erase(o)


# ---- hooks ---------------------------------------------------------------------------------------------------------------------
# Vierbeiner Pro: Lampe = Licht an der Kamera, Aktion / Klettern = Kamera-Arm, Springen = umdrehen (dieselben Tasten wie sonst)
const PRO_TASTEN := {"lampe": "licht", "klettern": "arm", "sprung": "umdrehen"}


func _halten() -> bool:
	return modus != ""


func _aktion(id: String) -> bool:
	if id == "klettern" and modus == "" and am_stein():
		stein_druecken()
		return true
	if modus == "fahren" and robo != null and PRO_TASTEN.has(id) and robo.pro_aktion(PRO_TASTEN[id]):
		return true
	if id == "wechsel" and modus != "":                  # (also without Maggie: the key of Figur ⇄ Maggie = back to the figure)
		zurueck()
		return true
	return false


func _leisten(was: String) -> bool:
	"""Besitzer 21.12.2026 «Ausblenden»: solange der Roboter gesteuert wird (Flug, Auswahl, Fahren) sind die Leiste oben, der
	Stick «Mover fahren», der Kompass, «Nicht im Bild von MoveEye», «Hund steuern», die Uhr «◷» und Blinki (links, 08:53) weg - nur
	die Roboter-Leiste und «Camp» bleiben. Ausnahme: auf Handy / iPad (Touch) bleibt der grüne Stick,
	er lenkt dort den Roboter (ohne ihn ginge Fahren nicht)"""
	if modus == "":
		return false
	if was == "stick":
		return not touch()
	return true


func touch() -> bool:
	"""Handy / iPad: gesteuert wird mit dem grünen Stick (wie erkunden_touch.gd zeigen())"""
	if test_touch >= 0:
		return test_touch == 1
	if DisplayServer.is_touchscreen_available():
		return true
	var ex = main.get("explore") if main != null else null
	return ex != null and str(ex.get("device")) == "touch"


func _wechsel(_v: bool) -> bool:
	if modus == "":
		return false
	zurueck()
	return true


func _raum(w: Vector3) -> Vector3:
	if not figur_drin or holder == null:
		return w
	return W_klemmen(w, lokal(_person.actor.global_position) if _person != null and _person.ok() else lokal(w))


func W_klemmen(w: Vector3, bezug: Vector3) -> Vector3:
	"""a camera point inside the gang / hall the reference point is in (both world / local)"""
	var p := lokal(w)
	var hb := OEFF_B * 0.5
	if bezug.x < GANG_L - 0.5:
		p.z = clampf(p.z, -hb + 0.3, hb - 0.3)
		p.y = clampf(p.y, 0.25, OEFF_H - 0.25)
		p.x = clampf(p.x, -8.0, GANG_L + 4.0)
		if p.x > GANG_L - 0.2:
			p.z = clampf(p.z, -hb + 0.3, hb - 0.3)
	else:
		p.x = clampf(p.x, GANG_L - 3.0 if absf(p.z) < hb - 0.3 else GANG_L + 0.35, GANG_L + HALLE_L - 0.35)
		p.z = clampf(p.z, -HALLE_B * 0.5 + 0.35, HALLE_B * 0.5 - 0.35)
		p.y = clampf(p.y, 0.25, (HALLE_H if p.x > GANG_L else OEFF_H) - 0.25)
	return holder.global_transform * p


func _decke(w: Vector3, _fy: float) -> float:
	if not figur_drin or holder == null:
		return INF
	var p := lokal(w)
	var r := raum_bei(p.x, p.z)
	if r == "":
		return INF
	return W(p.x, (OEFF_H if r == "gang" else HALLE_H) - 0.2, p.z).y


func _kamera(cam: Camera3D, dt: float, d_or: float, d_pi: float, d_di: float) -> bool:
	if modus == "" or holder == null:
		return false
	if modus == "flug":
		_flug_tick(cam, dt)
		return true
	if robo != null and robo.gebaut():
		robo.kamera(cam, dt, d_or, d_pi, d_di, 0.42, Callable(self, "_robo_klemmen"))
	return true


func _robo_klemmen(want: Vector3, ziel: Vector3) -> Vector3:
	var zl := lokal(ziel)
	if raum_bei(zl.x, zl.z) != "" and zl.y < 2.5:
		var ww := W_klemmen(want, zl)
		if zl.x < 1.0:                                     # in the opening: the camera may stand outside
			var wl := lokal(want)
			if wl.x < -0.3:
				ww = want
		return _ueber_boden(ww) if lokal(ww).x < -0.3 else ww
	return _ueber_boden(want)


func _ueber_boden(w: Vector3) -> Vector3:
	var v: Vector3 = bt.V(w)
	var g: float = bt.H(v.x, v.z) + 0.35
	if v.y < g:
		v.y = g
		return bt.W(v)
	return w


# ---- the entrance: stop, fly to the robot, choose, drive, back -----------------------------------------------------------------
func hin() -> void:
	"""the figure stops in the entrance, the camera flies through the gang to the robot in the hall"""
	if holder == null or modus != "":
		return
	if innen_n == null:
		_innen()
	if _person != null and _person.hund != null and _person.hund_steuert():
		_person.hund.umschalten(false)
	scharf = false
	var store := RL.speicher_lesen()
	if modell == "":
		modell = RL.variante_aus(store.get("aktiv", "8"))
	if robo == null:
		robo = Robo.new()
		robo.name = "roboter"
		robo.main = main
		robo.hoehle = self
		add_child(robo)
	if get_node_or_null("expedition") == null:
		var ex = load("res://scripts/expedition.gd").new()      # die Aufträge im Bergtal (Tafel in der Halle, Nr. expedition-1)
		ex.name = "expedition"
		add_child(ex)
	_robo_bauen()
	var cam: Camera3D = main.view_cam
	var p0: Vector3 = cam.global_position
	var r0: Vector3 = lokal(p0)
	_flug = {"t": 0.0, "pts": [p0, W(maxf(r0.x, 0.5) + 1.0, 1.7, 0), W(GANG_L * 0.5, 1.5, 0), W(GANG_L - 1.0, 1.5, 0),
			W(ROBO_START.x - 2.2, 1.3, ROBO_START.y + 2.0)], "blick": [W(GANG_L, 1.2, 0), W(ROBO_START.x, 0.2, ROBO_START.y)], "q0": cam.global_basis}
	modus = "flug"
	main.start_info = T.t("Durch den Felsgang ins Labor …")


func _robo_bauen() -> void:
	var y := 0.0
	var start := holder.global_transform * Transform3D(Basis(Vector3.UP, PI), L(ROBO_START.x, y, ROBO_START.y))
	robo.bauen(bt, modell, start, gangart)
	gangart = robo.gang


func _flug_tick(cam: Camera3D, dt: float) -> void:
	_flug["t"] = float(_flug["t"]) + dt
	var f := clampf(float(_flug["t"]) / FLUG_S, 0.0, 1.0)
	var e := smoothstep(0.0, 1.0, f)
	var pts: Array = _flug["pts"]
	var seg := e * float(pts.size() - 1)
	var i := mini(int(seg), pts.size() - 2)
	var u := seg - float(i)
	var a: Vector3 = pts[i]
	var b: Vector3 = pts[i + 1]
	var p := a.lerp(b, smoothstep(0.0, 1.0, u) * 0.3 + u * 0.7)
	var blick: Array = _flug["blick"]
	var ziel: Vector3 = (blick[0] as Vector3).lerp(blick[1], smoothstep(0.45, 1.0, e))
	main.view_mode = 0
	cam.fov = 62.0
	cam.near = 0.05
	cam.global_position = p
	if p.distance_to(ziel) > 0.05:
		var tr := Transform3D(Basis.IDENTITY, p).looking_at(ziel, Vector3.UP)
		cam.global_transform = tr if e > 0.15 else Transform3D(Basis(_flug["q0"]).slerp(tr.basis.orthonormalized(), e / 0.15), p)
	if f >= 1.0:
		modus = "wahl"
		_panel_zeigen()
		main.start_info = T.t("Roboter-Labor: Modell und Gangart wählen, dann «Losfahren»")


func waehlen(m: String, g := "") -> void:
	"""Modell (und Gangart) wählen - der Roboter steht neu im Labor"""
	if modus == "" or robo == null:
		return
	var neu := RL.variante_aus(m) if m != "" else modell
	var liste := RL.modell_liste()
	for e in liste:
		if str(e[0]) == neu and not bool(e[2]):
			return                                        # (not built yet: grey in the list)
	if g != "":
		gangart = g
	var war_aktiv: bool = robo.aktiv
	if neu != modell or not robo.gebaut():
		modell = neu
		_robo_bauen()
		if war_aktiv:
			losfahren()
	else:
		robo.set_gang(gangart)
		gangart = robo.gang
	_panel_fuellen()


func set_groesse(v: float, speichern := true) -> void:
	"""Grösse 1× / 2× / 4× (Nr. sim-67): er steht neu im Labor; zu gross für den Gang, startet er draussen vor der Höhle"""
	if modus == "" or robo == null:
		return
	robo.set_groesse(v, speichern)
	var war_aktiv: bool = robo.aktiv
	_robo_bauen()
	if war_aktiv:
		losfahren()
	_panel_fuellen()


func set_power(on: bool) -> void:
	if robo != null:
		robo.set_power(on)
	_panel_fuellen()


func springen() -> void:
	if robo == null or not robo.ist_pro():
		return
	if not robo.power:
		main.start_info = T.t("Zum Springen zuerst den Power-Mode einschalten.")
	elif not robo.springen():
		main.start_info = T.t("Er kann gerade nicht springen.")


func _nach_draussen() -> void:
	"""vor die Platte auf den Vorplatz, mit dem Rücken zur Höhle"""
	var q := tal_xz(-9.0 - robo.umriss().x * 0.5, 0.0)
	robo.versetzen(Transform3D(robo.start_xf.basis, bt.W(Vector3(q.x, Bt.H(q.x, q.y), q.y))))


func losfahren() -> void:
	if robo == null or not robo.gebaut():
		return
	if modus == "flug":
		modus = "wahl"
	platte_ziel = 1.0                                    # the way out is open
	robo.set_gang(gangart)
	robo.losfahren()
	var draussen: bool = not robo.passt_in_gang(OEFF_B, OEFF_H)
	if draussen:
		_nach_draussen()
	modus = "fahren"
	_panel_zu()
	_hud_zeigen()
	var k := _taste_text()
	main.start_info = T.t("Fahren: W A S D / Stick · {taste} = zurück zur Figur", {"taste": k})
	if draussen:
		main.start_info = T.t("Zu gross für den Gang: er startet draussen vor der Höhle.") + " · " + main.start_info


func zurueck() -> void:
	"""zurück zur Figur (Taste wie Figur ⇄ Maggie, Knopf, ×): der Roboter wird ins Labor versetzt"""
	_zur_figur(true)


func _zur_figur(meldung: bool) -> void:
	if robo != null and is_instance_valid(robo) and robo.gebaut():
		robo.ins_labor()
	modus = ""
	_flug = {}
	test_eingabe = null
	scharf = false
	_panel_zu()
	_hud_zu()
	if _person != null and is_instance_valid(_person) and _person.get("regie") != null:
		_person.regie.hinter_figur()
	if meldung:
		main.start_info = T.t("Zurück bei der Figur – der Roboter steht wieder im Labor")


func _taste_text() -> String:
	var k := ""
	if _person != null and _person.tasten != null:
		k = str(_person.tasten.text_von("wechsel"))
	return k if k != "" else "H"


# ---- the robot's own place ------------------------------------------------------------------------------------------------------
func roboter_innen(p: Vector3) -> bool:
	"""is the robot (valley point) in the gang / hall (then the ground of the cave carries it)?"""
	var q := lokal_xz(Vector2(p.x, p.z))
	if p.y > _y0 + 2.2:
		return false
	if q.x > -2.0 and q.x <= GANG_L + 0.5 and absf(q.y) < OEFF_B * 0.5 + 0.6:
		return true
	return q.x > GANG_L - 0.5 and q.x < GANG_L + HALLE_L + 0.6 and absf(q.y) < HALLE_B * 0.5 + 0.6


func roboter_raum(p: Vector3) -> String:
	"""gang | halle | "" für einen Punkt im Tal (Tempo des Roboters, hoehle_roboter.gd); der letzte Meter vor der Halle zählt zur Halle"""
	if p.y > _y0 + 2.2:
		return ""
	var q := lokal_xz(Vector2(p.x, p.z))
	if q.x > GANG_L - 1.0 and q.x <= GANG_L + HALLE_L and absf(q.y) <= HALLE_B * 0.5:
		return "halle"
	return raum_bei(q.x, q.y)


func gang_frei(p: Vector3, halb: float) -> bool:
	"""hat er an dieser Stelle des Gangs links und rechts noch Platz? (halb = seine halbe Breite)"""
	return absf(lokal_xz(Vector2(p.x, p.z)).y) + halb < OEFF_B * 0.5 - 0.05


func boden_fuer_roboter(x: float, z: float, h: float, innen: bool) -> float:
	"""the height map under the robot: inside the cave lowered (there its own floor carries), else the ground"""
	if not innen:
		return h
	var q := lokal_xz(Vector2(x, z))
	if q.x >= -0.8 and q.x <= GANG_L + 0.6 and absf(q.y) < OEFF_B * 0.5 + 1.2:   # (whole floor of the gang: no hillside sill at the plate)
		return _y0 - 3.0
	if q.x > GANG_L - 0.6 and q.x < GANG_L + HALLE_L + 1.5 and absf(q.y) < HALLE_B * 0.5 + 1.5:
		return _y0 - 3.0
	return h


# ---- screen: the choice and the bar while driving ----------------------------------------------------------------------------
func _ui_basis() -> void:
	if _ui != null and is_instance_valid(_ui):
		return
	_ui = CanvasLayer.new()
	_ui.layer = 26
	_ui.name = "hoehle_ui"
	add_child(_ui)
	var root := Control.new()
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.theme = UI.theme()
	root.name = "wurzel"
	_ui.add_child(root)
	_w["root"] = root
	_stein_btn = Button.new()
	_stein_btn.name = "stein"
	_stein_btn.focus_mode = Control.FOCUS_NONE
	_stein_btn.visible = false
	_stein_btn.pressed.connect(stein_druecken)
	root.add_child(_stein_btn)


func _ui_weg() -> void:
	if _ui != null and is_instance_valid(_ui):
		_ui.queue_free()
	_ui = null
	_panel = null
	_hud = null
	_hud_lbl = null
	_stein_btn = null
	_w = {}


func _klein() -> bool:
	var s: Vector2 = get_viewport().get_visible_rect().size
	return s.x < 700.0 or s.y < 500.0


func _panel_zeigen() -> void:
	_ui_basis()
	if _panel != null and is_instance_valid(_panel):
		_panel.visible = true
		_panel_fuellen()
		return
	var pc := PanelContainer.new()
	pc.name = "auswahl"
	pc.add_theme_stylebox_override("panel", UI.box(Color(0.08, 0.1, 0.13, 0.94), Color(0.94, 0.62, 0.15, 0.7), 12, 12, 1))
	(_w["root"] as Control).add_child(pc)
	_panel = pc
	var sc := ScrollContainer.new()
	sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	pc.add_child(sc)
	var v := VBoxContainer.new()
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	v.add_theme_constant_override("separation", 8)
	sc.add_child(v)
	var kopf := HBoxContainer.new()
	v.add_child(kopf)
	var h := UI.heading(T.t("Roboter-Labor in der Höhle"))
	h.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	kopf.add_child(h)
	var x := Button.new()
	x.name = "schliessen"
	x.text = "×"
	x.tooltip_text = T.t("Zurück zur Figur")
	x.custom_minimum_size = Vector2(40, 40)
	x.focus_mode = Control.FOCUS_NONE
	x.pressed.connect(zurueck)
	kopf.add_child(x)
	var hint := UI.small(T.t("Modell wählen, Gangart, losfahren – alles Weitere im grossen Roboter-Labor."))
	hint.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	v.add_child(hint)
	v.add_child(UI.small(T.t("Modell")))
	var gm := GridContainer.new()
	gm.columns = 2
	gm.add_theme_constant_override("h_separation", 6)
	gm.add_theme_constant_override("v_separation", 6)
	v.add_child(gm)
	_w["modelle"] = gm
	v.add_child(UI.small(T.t("Gangart")))
	var gg := HFlowContainer.new()
	gg.add_theme_constant_override("h_separation", 6)
	gg.add_theme_constant_override("v_separation", 6)
	v.add_child(gg)
	_w["gaenge"] = gg
	v.add_child(UI.small(T.t("Grösse und Power-Mode")))
	var gk := HFlowContainer.new()
	gk.add_theme_constant_override("h_separation", 6)
	gk.add_theme_constant_override("v_separation", 6)
	v.add_child(gk)
	_w["kraft"] = gk
	for gv in RL.MODELL.GROESSEN:
		var b := Button.new()
		b.name = "groesse_%d" % int(gv)
		b.text = "%d ×" % int(gv)
		b.toggle_mode = true
		b.focus_mode = Control.FOCUS_NONE
		b.custom_minimum_size = Vector2(56, 38)
		b.set_meta("groesse", gv)
		b.pressed.connect(func(): set_groesse(gv))
		gk.add_child(b)
	var pwb := Button.new()
	pwb.name = "power"
	pwb.text = T.t("Power-Mode")
	pwb.toggle_mode = true
	pwb.focus_mode = Control.FOCUS_NONE
	pwb.custom_minimum_size = Vector2(0, 38)
	pwb.pressed.connect(func(): set_power(not robo.power))
	gk.add_child(pwb)
	var los := Button.new()
	los.name = "losfahren"
	los.text = T.t("Losfahren")
	los.focus_mode = Control.FOCUS_NONE
	los.custom_minimum_size = Vector2(0, 46)
	UI.primary(los)
	los.pressed.connect(losfahren)
	v.add_child(los)
	var zb := Button.new()
	zb.name = "zurueck"
	zb.focus_mode = Control.FOCUS_NONE
	zb.custom_minimum_size = Vector2(0, 40)
	zb.pressed.connect(zurueck)
	v.add_child(zb)
	_w["zurueck"] = zb
	_panel_fuellen()


func _panel_fuellen() -> void:
	if _panel == null or not is_instance_valid(_panel):
		return
	var klein := _klein()
	var s: Vector2 = get_viewport().get_visible_rect().size
	if klein:
		_panel.position = Vector2(8, s.y * 0.42)
		_panel.size = Vector2(s.x - 16, s.y * 0.58 - 8)
	else:
		_panel.position = Vector2(s.x - 392, 124)          # (under «☰ Menü» and «Camp» at the top right: never over them)
		_panel.size = Vector2(380, minf(600.0, s.y - 140))
	_panel.custom_minimum_size = _panel.size
	var gm: GridContainer = _w["modelle"]
	gm.columns = 3 if klein and s.x > 520 else 2
	for c in gm.get_children():
		gm.remove_child(c)                               # (at once: the new buttons keep their names)
		c.queue_free()
	for e in RL.modell_liste():
		var id := str(e[0])
		var b := Button.new()
		b.name = "m_" + id
		b.text = T.t(str(e[1]))
		b.icon = RL.modell_bild(id)
		b.expand_icon = false
		b.toggle_mode = true
		b.button_pressed = id == modell
		b.disabled = not bool(e[2])
		b.focus_mode = Control.FOCUS_NONE
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.custom_minimum_size = Vector2(0, 40)
		b.alignment = HORIZONTAL_ALIGNMENT_LEFT
		b.pressed.connect(func(): waehlen(id))
		gm.add_child(b)
	var gg: HFlowContainer = _w["gaenge"]
	for c in gg.get_children():
		gg.remove_child(c)
		c.queue_free()
	if robo != null:
		for g in robo.gaenge():
			var gid := str(g[0])
			var b := Button.new()
			b.name = "g_" + gid
			b.text = T.t(str(g[1]))
			b.toggle_mode = true
			b.button_pressed = gid == gangart
			b.focus_mode = Control.FOCUS_NONE
			b.custom_minimum_size = Vector2(0, 38)
			b.pressed.connect(func(): waehlen("", gid))
			gg.add_child(b)
	if robo != null:
		for b in (_w["kraft"] as Control).get_children():
			(b as Button).set_pressed_no_signal(is_equal_approx(float(b.get_meta("groesse")), float(robo.groesse)) if b.has_meta("groesse") else bool(robo.power))
	(_w["zurueck"] as Button).text = T.t("Zurück zur Figur ({taste})", {"taste": _taste_text()})


func _panel_zu() -> void:
	if _panel != null and is_instance_valid(_panel):
		_panel.visible = false


func _hud_zeigen() -> void:
	_ui_basis()
	if _hud == null or not is_instance_valid(_hud):
		var pc := PanelContainer.new()
		pc.name = "fahren"
		pc.add_theme_stylebox_override("panel", UI.box(Color(0.08, 0.1, 0.13, 0.85), Color(0.94, 0.62, 0.15, 0.6), 10, 8, 1))
		(_w["root"] as Control).add_child(pc)
		var vb := VBoxContainer.new()
		vb.add_theme_constant_override("separation", 4)
		pc.add_child(vb)
		var hb := HBoxContainer.new()
		hb.add_theme_constant_override("separation", 10)
		vb.add_child(hb)
		_hud_lbl = Label.new()
		_hud_lbl.name = "zeile"
		_hud_lbl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		hb.add_child(_hud_lbl)
		var wahl := Button.new()
		wahl.name = "auswahl"
		wahl.text = T.t("Auswahl")
		wahl.focus_mode = Control.FOCUS_NONE
		wahl.pressed.connect(func():
			_panel_zeigen())
		hb.add_child(wahl)
		var zb := Button.new()
		zb.name = "zurueck"
		zb.focus_mode = Control.FOCUS_NONE
		zb.pressed.connect(zurueck)
		hb.add_child(zb)
		_w["hud_zurueck"] = zb
		# Besitzer 21.12.2026: draussen schneller, Regler 1 × … 10 × (ab Werk 10 ×), im Labor immer 1 ×
		var tr := HBoxContainer.new()
		tr.add_theme_constant_override("separation", 8)
		vb.add_child(tr)
		var tl := Label.new()
		tl.name = "tempo_text"
		tl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		tr.add_child(tl)
		_w["tempo_text"] = tl
		var sl := HSlider.new()
		sl.name = "tempo"
		sl.min_value = Robo.TEMPO_MIN
		sl.max_value = Robo.TEMPO_MAX
		sl.step = 1.0
		sl.focus_mode = Control.FOCUS_NONE
		sl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		sl.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		sl.custom_minimum_size = Vector2(160, 30)
		sl.tooltip_text = T.t("Wie viel mal so schnell der Roboter draussen fährt wie im Labor (im Labor immer 1 ×)")
		sl.value_changed.connect(func(x: float):
			if robo != null:
				robo.set_tempo(x))
		tr.add_child(sl)
		_w["tempo"] = sl
		var pr := HBoxContainer.new()                      # Vierbeiner Pro (Besitzer 23.12.2026): Arm, Licht, Umdrehen
		pr.name = "pro"
		pr.add_theme_constant_override("separation", 6)
		vb.add_child(pr)
		_w["pro"] = pr
		for e in [["arm", "Kamera-Arm", "klettern"], ["licht", "Licht an der Kamera", "lampe"], ["umdrehen", "Umdrehen", "sprung"]]:
			var pid: String = e[0]
			var pb := Button.new()
			pb.name = "pro_" + pid
			pb.focus_mode = Control.FOCUS_NONE
			pb.custom_minimum_size = Vector2(0, 40)
			pb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			pb.text = T.t(str(e[1]))
			pb.set_meta("aktion", e[2])
			pb.pressed.connect(func(): robo.pro_aktion(pid))
			pr.add_child(pb)
		_wagen_feld()
		var kr := HBoxContainer.new()                      # Power-Mode und Springen beim Fahren (Nr. sim-67)
		kr.name = "kraft"
		kr.add_theme_constant_override("separation", 6)
		vb.add_child(kr)
		for e in [["power", "Power-Mode"], ["springen", "Springen"]]:
			var kid: String = e[0]
			var kb := Button.new()
			kb.name = "kraft_" + kid
			kb.focus_mode = Control.FOCUS_NONE
			kb.custom_minimum_size = Vector2(0, 40)
			kb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			kb.text = T.t(str(e[1]))
			kb.toggle_mode = kid == "power"
			kb.pressed.connect(func():
				if kid == "power":
					set_power(not robo.power)
				else:
					springen())
			kr.add_child(kb)
			_w["hud_" + kid] = kb
		_hud = pc
	_hud.visible = true
	if robo != null:
		(_w["tempo"] as HSlider).set_value_no_signal(float(robo.tempo_draussen))
	(_w["hud_zurueck"] as Button).text = T.t("Zurück zur Figur ({taste})", {"taste": _taste_text()})


func _hud_zu() -> void:
	if _w.has("wagen") and is_instance_valid(_w["wagen"]):
		(_w["wagen"] as Control).visible = false
	if _hud != null and is_instance_valid(_hud):
		_hud.visible = false


const UNTERGRUND := {"hoehle": "Höhle", "rock": "Fels", "scree": "Geröll", "snow": "Schnee", "glacier": "Gletscher",
		"meadow": "Wiese", "forest": "Wald", "moor": "Moor", "road": "Strasse", "pass": "Passhöhe"}


func _wagen_feld() -> void:
	"""Wanderwagen (Nr. robi-4): eigenes Feld oben links, damit der Wagen in der Mitte frei bleibt; die Zeile «Wanderwagen» klappt die Knöpfe
	ein und aus (auf kleinen Bildschirmen zuerst zu). Was sie tun: hoehle_roboter.gd wagen_aktion()"""
	var pc := PanelContainer.new()
	pc.name = "wagen"
	pc.add_theme_stylebox_override("panel", UI.box(Color(0.08, 0.1, 0.13, 0.85), Color(0.94, 0.62, 0.15, 0.6), 10, 8, 1))
	pc.position = Vector2(8, 8)
	(_w["root"] as Control).add_child(pc)
	_w["wagen"] = pc
	var v := VBoxContainer.new()
	v.custom_minimum_size = Vector2(216, 0)
	v.add_theme_constant_override("separation", 4)
	pc.add_child(v)
	var kn := VBoxContainer.new()
	kn.add_theme_constant_override("separation", 4)
	kn.visible = not _klein()
	for wid in ["zeile", "fahrart", "gangart", "los", "licht", "zelt", "mast", "gepaeck"]:
		var wb := Button.new()
		wb.name = "wagen_" + wid
		wb.focus_mode = Control.FOCUS_NONE
		wb.custom_minimum_size = Vector2(0, 40)
		wb.alignment = HORIZONTAL_ALIGNMENT_LEFT
		if wid == "zeile":
			wb.pressed.connect(func(): kn.visible = not kn.visible)
			v.add_child(wb)
			v.add_child(kn)
		else:
			wb.pressed.connect(func(): robo.wagen_aktion(wid))
			kn.add_child(wb)
		_w["wagen_" + wid] = wb
	_w["wagen_knoepfe"] = kn
	var wl := Label.new()
	wl.name = "wagen_text"
	wl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	v.add_child(wl)
	_w["wagen_text"] = wl
	var wt := TextureRect.new()                            # the camera on the mast (not on Lite)
	wt.name = "wagen_bild"
	wt.custom_minimum_size = Vector2(216, 122)
	wt.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	wt.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	v.add_child(wt)
	_w["wagen_bild"] = wt


func _wagen_zeile() -> void:
	"""das Feld «Wanderwagen» nachführen"""
	var an: bool = robo.ist_wagen() and robo.gebaut()
	(_w["wagen"] as Control).visible = an
	if not an:
		return
	var m = robo.model
	var a = m.aufbau
	var S := RL.FZ_WAGEN_SEITEN
	(_w["wagen_gangart"] as Control).visible = m.modus == "buegel"
	var tx := {"fahrart": T.t("Fahrart") + ": " + T.t(m.modus_info()["name"]), "gangart": T.t(m.gangarten()[int(m.p["gangart"])][1]),
			"los": T.t("Neu hinstellen") if m.gekippt else T.t("Loslassen / Sturz") if m.angekuppelt else T.t("Wieder ankuppeln"),
			"licht": T.t("Licht") + ": " + T.t(S.LICHT_W[a.LICHT.ARTEN.find(a.licht.modus)][1]), "zelt": T.t("Zelt abbauen") if a.zelt.auf else T.t("Zelt aufbauen"),
			"mast": T.t("MoveEye-Mast") + ": " + T.t(S.MAST_W[a.mast.stufe]), "gepaeck": T.t("Gepäck") + ": " + str(int(m.p["last"])) + " kg"}
	for k in tx:
		var b: Button = _w["wagen_" + str(k)]
		if b.text != tx[k]:
			b.text = tx[k]
	(_w["wagen_text"] as Label).text = robo.wagen_text()
	(_w["wagen_zeile"] as Button).text = T.t("Wanderwagen") + ("  –" if (_w["wagen_knoepfe"] as Control).visible else "  +")
	var wt: TextureRect = _w["wagen_bild"]
	wt.texture = a.mast.bild(wt) if a.mast.stufe > 0 else null
	wt.visible = wt.texture != null
	(_w["wagen"] as Control).size = Vector2.ZERO


func _hud_tick() -> void:
	if _stein_btn != null and is_instance_valid(_stein_btn):
		var nah := am_stein()
		_stein_btn.visible = nah
		if nah:
			var k := ""
			if _person.tasten != null:
				k = str(_person.tasten.text_von("klettern"))
			_stein_btn.text = (k + " · " if k != "" else "") + T.t("Stein untersuchen")
			var s: Vector2 = get_viewport().get_visible_rect().size
			_stein_btn.size = Vector2(0, 0)
			_stein_btn.position = Vector2(s.x * 0.5 - _stein_btn.get_combined_minimum_size().x * 0.5, s.y * 0.68)
	if _hud == null or not is_instance_valid(_hud) or not _hud.visible or robo == null:
		return
	(_w["pro"] as Control).visible = robo.ist_pro()
	(_w["hud_springen"] as Button).visible = robo.ist_pro()
	_wagen_zeile()
	(_w["hud_power"] as Button).set_pressed_no_signal(bool(robo.power))
	if robo.ist_pro():
		for pb in (_w["pro"] as Control).get_children():
			var tk := str(_person.tasten.text_von(str(pb.get_meta("aktion")))) if _person != null and _person.tasten != null else ""
			(pb as Button).tooltip_text = tk
	var name := ""
	for e in RL.modell_liste():
		if str(e[0]) == modell:
			name = T.t(str(e[1]))
	var gname := gangart
	for g in robo.gaenge():
		if str(g[0]) == gangart:
			gname = T.t(str(g[1]))
	_hud_lbl.text = "%s · %s · %s · %.2f m/s · × %d" % [name, gname, T.t(str(UNTERGRUND.get(str(robo.untergrund), "Gelände"))), float(robo.speed),
			int(robo.faktor())]
	if (robo.ist_pro() or robo.ist_robi()) and robo.bew.hinweis(T) != "":
		_hud_lbl.text += " · " + robo.bew.hinweis(T)
	(_w["tempo_text"] as Label).text = T.t("Tempo draussen und im Gang: {f} ×", {"f": int(robo.tempo_draussen)}) + ("" if not bool(robo.innen) or bool(robo.im_gang()) else "  (" + T.t("im Labor 1 ×") + ")")
	if robo.has_method("ist_fahrzeug") and robo.ist_fahrzeug():      # Quad / Mover: echte Fahrdynamik, kein Schub
		(_w["tempo_text"] as Label).text = T.t("Fahrzeug: echte Fahrdynamik, immer 1 ×")
	elif robo.ist_robi():
		(_w["tempo_text"] as Label).text = T.t("Robi hält sein Gleichgewicht selbst, immer 1 ×")
	var s2: Vector2 = get_viewport().get_visible_rect().size
	_hud.size = Vector2(0, 0)
	var ms := _hud.get_combined_minimum_size()
	var hx := s2.x * 0.5 - ms.x * 0.5
	if _panel != null and is_instance_valid(_panel) and _panel.visible and not _klein():
		hx = maxf(8.0, minf(hx, _panel.position.x - ms.x - 10.0))   # (beside the open choice, not under it)
	var hy := s2.y - ms.y - (150.0 if _klein() else 70.0)
	if _panel != null and is_instance_valid(_panel) and _panel.visible and _klein():
		hy = maxf(4.0, _panel.position.y - ms.y - 6.0)           # (phone: the choice fills the bottom - above it)
	_hud.position = Vector2(hx, hy)


# ---- state, control --------------------------------------------------------------------------------------------------------------
func info() -> Dictionary:
	var d := {"aktiv": aktiv_hier(), "gebaut": holder != null, "innen": innen_n != null, "modus": modus, "platte": snappedf(platte, 0.01),
			"figur_drin": figur_drin, "modell": modell, "gang": gangart, "eingang": [EINGANG.x, EINGANG.y], "y": snappedf(_y0, 0.01)}
	if robo != null:
		d["roboter"] = robo.info()
	if _person != null and _person.ok() and holder != null:
		var p := lokal(_person.actor.global_position)
		d["figur"] = [snappedf(p.x, 0.01), snappedf(p.y, 0.01), snappedf(p.z, 0.01)]
	return d


func control(d: Dictionary) -> Dictionary:
	match str(d.get("do", "info")):
		"stein":
			stein_druecken()
		"hin":
			hin()
		"wahl":
			waehlen(str(d.get("modell", "")), str(d.get("gang", "")))
		"los":
			losfahren()
		"fahren":
			test_eingabe = Vector2(float(d.get("v", 0.0)), float(d.get("r", 0.0))) if d.has("v") else null
		"zurueck":
			zurueck()
		"wagen":                                         # {"id", "value"}: hoehle_roboter.gd wagen_aktion()
			var iw := info()
			iw["ok"] = robo != null and robo.wagen_aktion(str(d.get("id", "")), d.get("value"))
			iw["error"] = robo.wagen_grund if robo != null else ""
			return iw
		"tempo":
			if robo != null:
				robo.set_tempo(float(d.get("f", Robo.TEMPO_WERK)), bool(d.get("speichern", true)))
				if _w.has("tempo") and is_instance_valid(_w["tempo"]):
					(_w["tempo"] as HSlider).set_value_no_signal(float(robo.tempo_draussen))
	return info()
