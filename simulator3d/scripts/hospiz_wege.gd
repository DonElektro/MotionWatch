extends Node
## Bergtal · «Das Hospiz» – selbst gehen und selbst öffnen (Besitzer 24.12.2026, 22:48: H1, H3, H4). Ein Kind von
## bergtal_horror.gd («wege»); Geschichte, Rätsel und Karten bleiben die von bergtal_horror.gd / horror_raetsel.gd.
##   * spur (H3, Morgen nach Nacht 1, «Der Spur folgen»): vom Zelt zu Fuss den Spuren nach zur verlassenen Hütte. Maggie läuft
##     voraus, wartet und schaut zurück (erkunden_hund.gd ki_haken). An der Tür kommt die Karte mit der Seite aus dem
##     Hospizbuch wie bisher. «Hinweis» = Lichtpunkt auf dem Weg, «Direkt zur Hütte» = hin, «×» / Esc = zurück zur Wahl.
##   * kasten (H4, Morgen nach Nacht 2): der Wandkasten in der Hütte mit vier Zahlenrädern. Tasten: Pfeile oder 0–9, Enter
##     öffnet; Controller: ✚ / linker Stick, A öffnet, B Karte; Finger / Maus: ▲ ▼ an jedem Rad. Die Karte (Aufnahme, Hinweis,
##     Eingabefeld) bleibt als Hilfe («Karte mit Hilfe», «×», und von selbst nach zwei falschen Versuchen).
##   * hospiz (H1, Abend vor Nacht 3, nach dem Schloss): man steht drinnen hinter der Haustür (bergtal_orte.gd _wall mauert die
##     Lücke der Haustür mit den Fenstern darüber zu, darum beginnt es in der Halle), dann durch die Eingangshalle und die Gaststube zum leeren Haken; die Lichter
##     führen (bergtal_orte.gd hospiz_door / hospiz_light). «Draussen bleiben» = die Karte wie bisher.
## Kamera im Hospiz: die Raum-Kamera von kit_regie.gd (unverändert) bekommt die Räume (RAEUME) als «Decken» und die Decke über
##   decke_haken; das Achsenkreuz des Hauses kommt über explore_person.par (Haus). Danach alles wie vorher.
## Im Browser (Web-Ausgabe) ist hier alles aus: «Das Hospiz» bleibt dort, wie es ist (Besitzer 24.12.2026, 22:41) - an().
## Geht das Gehen zu Fuss gerade nicht (Messung …), kommt die Karte wie bisher: nie eine Sackgasse.
## Lite: im Hospiz höchstens EIN Licht (das Licht im Raum; die Stirnlampe ist solange aus), sonst zwei Raumlichter.
## Test: /control {"action": "horror", "do": "w_info" | "w_weiter" | "w_zurueck" | "w_kasten" (code) | "w_hinein"}.

const T = preload("res://scripts/i18n.gd")
const UI = preload("res://scripts/ui_style.gd")
const Person = preload("res://scripts/explore_person.gd")
const Welt = preload("res://scripts/erkunden_welt.gd")
const GehStick = preload("res://scripts/geh_stick.gd")

const VORAUS := 4.5                    # m: so weit läuft Maggie auf dem Weg voraus
const TUER_R := 2.2                    # m: so nah an der Hüttentür = angekommen
const HAKEN_R := 1.6                   # m: so nah am leeren Haken = angekommen
const KASTEN := Vector3(0.9, 1.45, -1.99)            # in der Hütte: Mitte der Rückseite des Kastens an der Rückwand
const RAD_R := 0.1                     # m: ein Zahlenrad
const RAD_AB := 0.115                  # m: Abstand der Räder
# das Hospiz (bergtal_orte.gd _hospice, Achsen des Hauses, +z = Haustür)
const START := Vector3(0.0, 0.0, 3.7)   # in der Halle, gleich hinter der Haustür (die Mauer hat dort keine offene Lücke, s. unten)
const HAKEN := Vector3(-9.27, 1.75, 3.1)   # neben dem Gang zwischen den Tischen, damit die Figur ihn nicht verdeckt
# Decke für die Kamera über dem Hausboden. Die echte Decke liegt auf 2.86 m; quer durch das Erdgeschoss geht aber auf 2.2 m die
# weisse Fläche vom Pass (nicht freigegeben, bleibt vorerst): die Kamera bleibt darunter, sonst verdeckt sie die Figur.
const DECKE := 2.25
const ARM := 2.8                       # m: Abstand der Kamera hinter der Figur im Hospiz
# Räume für die Kamera: Mitte und halbe Grösse (kit_regie.gd DECKEN: s, q, ls, lq)
const RAEUME := [{"id": "halle", "s": 0.0, "q": 0.0, "ls": 1.45, "lq": 5.3}, {"id": "gaststube", "s": -5.525, "q": 2.475, "ls": 3.775, "lq": 2.825},
		{"id": "kueche", "s": -5.525, "q": -2.975, "ls": 3.775, "lq": 2.325}, {"id": "schlafsaal", "s": 5.525, "q": 2.225, "ls": 3.775, "lq": 3.075},
		{"id": "kapelle", "s": 5.525, "q": -3.225, "ls": 3.775, "lq": 2.075}]
# Türen im Haus: [Mitte x, z, Achse (durch die Tür)] - dort stellt sich die Kamera gerade hinter die Figur (_tuer_kamera)
const TUEREN := [[-1.6, 2.5, Vector3(1, 0, 0)], [1.6, 2.5, Vector3(1, 0, 0)], [-1.6, -3.2, Vector3(1, 0, 0)], [1.6, -3.2, Vector3(1, 0, 0)],
		[-7.5, -0.5, Vector3(0, 0, 1)]]
const HILFE := {
	"w_spur": [[40.0, "Bleib auf den Spuren. Maggie läuft voraus und wartet auf dich, wenn sie dabei ist."],
			[85.0, "«Hinweis» zeigt einen Lichtpunkt auf dem Weg, «Direkt zur Hütte» bringt dich hin."]],
	"w_kasten": [[45.0, "Die vier Ziffern stehen warm auf der Aufnahme «Zahlen an der Wand». «Karte mit Hilfe» zeigt sie."],
			[95.0, "Kommst du nicht weiter? «Hinweis» auf der Karte gibt zuerst einen Tipp, dann die Lösung."]],
	"w_hospiz": [[40.0, "Folge dem Licht: durch die Halle, dann links in die Gaststube."],
			[85.0, "«Hinweis» zeigt einen Lichtpunkt am Ziel, «Direkt zum Haken» bringt dich hin."]]}

var h                                  # bergtal_horror.gd
var modus := ""                        # "" | spur | kasten | hospiz
var weg := PackedVector3Array()        # der Weg (Welt), spur
var stufe := 0                         # hospiz: 0 in der Halle, 1 das Licht der Gaststube brennt, 2 Gaststube
var ziffern := [0, 0, 0, 0]
var wahl := 0                          # das gewählte Rad
var _sicht := {}                       # die Ansicht vorher {xf, fov, near, szene}
var _kasten_sicht := false             # die Ansicht steht am Kasten (auch hinter der Karte)
var _gestartet := false                # zu Fuss von hier aus gestartet
var _knoten: Array = []                # Spuren, Lichtpunkt, Haken
var _punkt: MeshInstance3D = null      # der Hinweis (nur fürs Fenster)
var _punkt_an := false
var _halten_karte := false             # eine Karte von hier ist offen: die Figur steht
# Kasten
var _kasten: Node3D = null
var _deckel: Node3D = null
var _raeder: Array = []
var _rahmen: MeshInstance3D = null
var _auf_t := -1.0
var _schub := 0.0                      # m: so weit steht der Kasten tiefer im Bild (Handy quer: Platz für die Karte oben)
var _falsch := false
var _nav := Vector2.ZERO
var _nav_t := 0.0
# Hospiz
var _orte = null
var _haus := Transform3D()             # Haus -> Welt
var _licht := {}                       # Raum -> an
var _person = null                     # wo die Raum-Kamera eingehängt ist
var _par_vorher = null
var _arm_vorher := 4.2
# Bildschirm
var _leiste: PanelContainer = null
var _leiste_lbl: Label = null
var _leiste_k: Container = null
var _k_ebene: Control = null
var _k_lbl: Label = null
var _k_kopf: PanelContainer = null
var _k_fuss: Container = null
var _k_tasten: Array = []              # [[▲, ▼], …]
var _leiste_t := 0.0
var _leiste_schmal := false


class Haus extends Person.ParLeer:
	## explore_person.par im Hospiz: s = x, q = z des Hauses (kit_regie.gd rechnet die Räume in s / q)
	var xf := Transform3D()

	func sq_von(w: Vector3) -> Vector2:
		var p := xf.affine_inverse() * w
		return Vector2(p.x, p.z)

	func welt(s: float, q: float) -> Vector3:
		return xf * Vector3(s, 0, q)


static func an() -> bool:
	"""im Browser-Simulator nie (dort bleibt «Das Hospiz», wie es ist); Meta «hospiz_wie_web»: Tests"""
	return not (OS.has_feature("web") or Engine.has_meta("hospiz_wie_web"))


func _ready() -> void:
	process_priority = 97                                   # nach der Kamera der Figur (95)


func _main():
	return h.main


func _now() -> float:
	return Time.get_ticks_msec() / 1000.0


func _ex():
	return _main().get("explore")


func _hund():
	var ex = _ex()
	return ex.person.get("hund") if ex != null and ex.person != null else null


func _maggie_da() -> bool:
	var hu = _hund()
	return hu != null and bool(hu.hund_gewuenscht())


func _wer() -> Vector3:
	"""wo man ist: die Figur oder – wenn man sie steuert – Maggie"""
	var ex = _ex()
	return ex.person.hund_pos() if ex.person.hund_steuert() else ex.person.figur.pos()


static func _flach(a: Vector3, b: Vector3) -> float:
	return Vector2(a.x - b.x, a.z - b.z).length()


# =======================================================================================================================
# gemeinsam: Ansicht merken, zu Fuss, aufräumen
# =======================================================================================================================
func _sicht_merken() -> void:
	if not _sicht.is_empty():
		return
	if h.filme != null:
		h.filme.ende()                                       # nie die Ansicht einer Filmszene merken
	var c: Camera3D = _main().view_cam
	_sicht = {"xf": c.global_transform, "fov": c.fov, "near": c.near, "szene": str(_main().scene)}


func _sicht_zurueck() -> void:
	_kasten_sicht = false
	if _sicht.is_empty():
		return
	var c: Camera3D = _main().view_cam
	if str(_main().scene) == str(_sicht["szene"]) and not h.spiel._geht():
		c.global_transform = _sicht["xf"]
		c.fov = float(_sicht["fov"])
		c.near = float(_sicht["near"])
	_sicht = {}


func _los_zu_fuss() -> bool:
	"""zu Fuss wie mit «Erkunden» (horror_spiel.gd); geht man schon, bleibt man, wo man ist"""
	if not h.spiel._geht():
		_sicht_merken()
		if not h.spiel.zu_fuss(true) or not h.spiel._geht():
			_sicht = {}
			return false
		_gestartet = true
	h.spiel._fuss_t = h.spiel._now()                          # (Esc im selben Augenblick: zurück, nicht auch noch Pause)
	var p = _ex().person
	if not p.halte_haken.has(_steht):
		p.halte_haken.append(_steht)
	var hu = _hund()
	if hu != null and not hu.ki_haken.has(_maggie_ki):
		hu.ki_haken.append(_maggie_ki)
	return true


func _steht() -> bool:
	return _halten_karte and h._card != null and is_instance_valid(h._card)


func _fuss_aus() -> void:
	"""war man von hier aus zu Fuss, ist man wieder beim Lager, mit der Ansicht von vorher"""
	var ex = _ex()
	if ex != null and ex.person != null:
		ex.person.halte_haken.erase(_steht)
		var hu = _hund()
		if hu != null:
			hu.ki_haken.erase(_maggie_ki)
	if _gestartet and h.spiel._geht():
		h.spiel.zu_fuss(false)
	_rand_weg()
	_gestartet = false


func _rand_weg() -> void:
	"""Handy / iPad: die Knöpfe der Figur am Rand gehen mit ihr weg (sie prüfen das nur, solange jemand geht)"""
	var ex = _ex()
	if ex != null and ex.person != null and ex.person.get("touch") != null and not h.spiel._geht():
		ex.person.touch.tick()


func _weg_damit() -> void:
	for n in _knoten:
		if n != null and is_instance_valid(n):
			(n as Node).queue_free()
	_knoten.clear()
	_punkt = null
	_punkt_an = false
	weg = PackedVector3Array()


func heim() -> void:
	"""bergtal_horror.begin: die nächste Nacht beginnt beim Lager (nach dem Weg zur Hütte)"""
	if modus == "" and _sicht.is_empty() and not _gestartet and not _halten_karte:
		return
	ende()


func ende() -> void:
	"""bergtal_horror.stop, horror_raetsel._done: alles von hier weg, alles wie vorher"""
	modus = ""
	_halten_karte = false
	_haken_t = -1.0
	_leiste_weg()
	_kasten_weg()
	_haus_zurueck()
	_weg_damit()
	_fuss_aus()
	_sicht_zurueck()


func _abbruch() -> void:
	"""«×» / Esc / «Zurück»: wieder die Karte, von der man losging"""
	var m := modus
	ende()
	if not h.running:
		return
	if m == "spur":
		h._door_to = 0.0
		h._morning_card()
	elif m == "hospiz":
		hospiz_karte()


func laeuft() -> bool:
	return modus in ["spur", "hospiz"]


func reshow() -> void:
	"""bergtal_horror._reshow_phase: nach der Pause"""
	if laeuft():
		_leiste_zeigen()
	elif modus == "kasten":
		_kasten_ebene(true)


# =======================================================================================================================
# H3: der Spur folgen
# =======================================================================================================================
func tuer_welt() -> Vector3:
	return h._hut.global_transform * Vector3(-0.4, 0, 3.4)


func spur_start() -> bool:
	"""bergtal_horror._choose («Der Spur folgen»): true = man geht selbst, die Karte kommt an der Hütte"""
	if not an() or not h.running or h._hut == null or not is_instance_valid(h._hut):
		return false
	h._clear_card()
	if not _los_zu_fuss():
		return false
	modus = "spur"
	_punkt_an = false
	weg = _weg_suchen(_ex().person.figur.pos(), tuer_welt())
	_spuren_legen()
	var ex = _ex()
	var d := weg[mini(2, weg.size() - 1)] - weg[0]
	ex.person.figur.setzen(ex.person.figur.pos(), atan2(-d.x, -d.z))
	ex.person.regie.hinter_figur()
	_leiste_zeigen()
	return true


func _weg_suchen(a: Vector3, b: Vector3) -> PackedVector3Array:
	"""ein ruhiger Bogen vom Zelt zur Hüttentür: der mit am wenigsten Wasser, Hindernissen und Steilem"""
	var m = _main()
	var v := Vector2(b.x - a.x, b.z - a.z)
	var n := maxi(4, int(ceil(v.length() / 1.5)))
	var q := Vector2(-v.y, v.x).normalized()
	var best := PackedVector3Array()
	var bk := INF
	for bogen in [3.0, -3.0, 0.0, 7.0, -7.0, 12.0, -12.0]:
		var L := PackedVector3Array()
		var kosten := absf(absf(bogen) - 3.0) * 0.3
		for i in range(n + 1):
			var f := float(i) / n
			var p: Vector2 = Vector2(a.x, a.z) + v * f + q * float(bogen) * sin(f * PI)
			var frei: Vector2 = m.keep_out(p, 0.5, true, true)
			kosten += 2.0 * minf(2.0, frei.distance_to(p))
			var w := Vector3(frei.x, m.ground_y(frei.x, frei.y), frei.y)
			var nass: Dictionary = Welt.wasser(m, w)
			if not nass.is_empty():
				kosten += 20.0 if float(nass.get("tiefe", 0.0)) > 0.4 else 4.0
			if i > 0:
				kosten += 6.0 * maxf(0.0, absf(w.y - L[i - 1].y) / maxf(0.3, _flach(w, L[i - 1])) - 0.5)
			L.append(w)
		if kosten < bk:
			bk = kosten
			best = L
	return best


func _spuren_legen() -> void:
	"""die Schuhabdrücke von der Nacht (wie die ums Zelt, bergtal_horror._camp_changes) – ein einziges MultiMesh"""
	var m = _main()
	var orte: Array = []
	var links := true
	var rest := 0.0
	for i in range(1, weg.size()):
		var d := weg[i] - weg[i - 1]
		d.y = 0.0
		var l := d.length()
		if l < 0.01:
			continue
		var dir := d / l
		var s := rest
		while s < l:
			var p: Vector3 = weg[i - 1] + dir * s + dir.cross(Vector3.UP) * (-0.12 if links else 0.12)
			p.y = m.ground_y(p.x, p.z) + 0.012
			var e := 0.25
			var nx: float = m.ground_y(p.x - e, p.z) - m.ground_y(p.x + e, p.z)
			var nz: float = m.ground_y(p.x, p.z - e) - m.ground_y(p.x, p.z + e)
			var up := Vector3(nx, 2.0 * e, nz).normalized()          # flach auf dem Hang
			var bz := (-dir - up * (-dir).dot(up)).normalized()
			orte.append(Transform3D(Basis(up.cross(bz), up, bz) * Basis.from_scale(Vector3(1.0, 1.0, 1.9)), p))
			links = not links
			s += 0.62
		rest = s - l
	var fp := CylinderMesh.new()
	fp.top_radius = 0.08
	fp.bottom_radius = 0.08
	fp.height = 0.012
	fp.radial_segments = 8
	fp.rings = 0
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = fp
	mm.instance_count = orte.size()
	for i in range(orte.size()):
		mm.set_instance_transform(i, orte[i])
	var mi := MultiMeshInstance3D.new()
	mi.name = "hospiz_spur"
	mi.multimesh = mm
	mi.material_override = m.mat(Color(0.12, 0.11, 0.09))
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	h._root.add_child(mi)
	_knoten.append(mi)


func _weg_laenge() -> float:
	var l := 0.0
	for i in range(1, weg.size()):
		l += _flach(weg[i], weg[i - 1])
	return l


func _weg_s(p: Vector3) -> float:
	"""wie weit auf dem Weg (m) der nächste Punkt zu p liegt"""
	var best := INF
	var bs := 0.0
	var s := 0.0
	var q := Vector2(p.x, p.z)
	for i in range(1, weg.size()):
		var a := Vector2(weg[i - 1].x, weg[i - 1].z)
		var b := Vector2(weg[i].x, weg[i].z)
		var c := Geometry2D.get_closest_point_to_segment(q, a, b)
		if c.distance_to(q) < best:
			best = c.distance_to(q)
			bs = s + a.distance_to(c)
		s += a.distance_to(b)
	return bs


func _weg_punkt(s: float) -> Vector3:
	var r := s
	for i in range(1, weg.size()):
		var l := _flach(weg[i], weg[i - 1])
		if r <= l and l > 0.001:
			return weg[i - 1].lerp(weg[i], maxf(0.0, r) / l)
		r -= l
	return weg[weg.size() - 1]


var _bell_t := 0.0


func _maggie_ki(dt: float) -> bool:
	"""erkunden_hund.gd _ki: Maggie zeigt den Weg – sie läuft voraus, wartet, wenn man zurückbleibt, und schaut zu einem"""
	var hu = _hund()
	if modus == "" or h.paused or str(hu.modus) != "folgen":
		return false
	var g = hu.gang
	var ex = _ex()
	var pp: Vector3 = ex.person.figur.pos()
	var v: float = ex.person.speed_now()
	var ziel := Vector3.ZERO
	if modus == "spur":
		ziel = _weg_punkt(minf(_weg_s(pp) + VORAUS, _weg_laenge() - 1.2))
	elif modus == "hospiz" and stufe > 0:
		return false                                       # in den engen Räumen geht sie hinter einem (die Kamera bleibt frei)
	else:
		return false
	var da: bool = hu._hin(ziel, clampf(v * 1.3 + 2.2, 2.2, 7.0), 0.6)
	if da:
		g.blick = pp + Vector3(0, 1.5, 0)
		g.drehen_zu(pp)
		_bell_t += dt
		if _bell_t > 7.0 and v < 0.3:                      # man bleibt stehen: sie ruft einmal
			_bell_t = 0.0
			hu._bellen()
	else:
		_bell_t = 0.0
		g.blick = null
	return true


func _an_der_huette() -> void:
	modus = ""
	_leiste_weg()
	_weg_damit()
	_halten_karte = true
	h._door_to = 1.6                                         # der Schlüssel passt
	h._huette_karte()


# =======================================================================================================================
# H4: der Wandkasten
# =======================================================================================================================
func kasten_start() -> bool:
	"""horror_raetsel._open («k2»): true = man steht am Kasten statt vor der Karte"""
	if not an() or not h.running or h._hut == null or not is_instance_valid(h._hut):
		return false
	if h.spiel._geht():
		h.spiel.zu_fuss(false)
	_rand_weg()
	h.phase = "raetsel"
	h._clear_card()
	_sicht_merken()
	_kasten_sicht = true
	h._hut_lit(true)                                         # das eine Licht in der Hütte
	if _kasten == null or not is_instance_valid(_kasten):
		_kasten_bauen()
	modus = "kasten"
	_falsch = false
	_auf_t = -1.0
	_kasten_ebene(true)
	_kamera_kasten()
	return true


func kasten_karte() -> void:
	"""die Karte als Hilfe (Aufnahme, Hinweis, Eingabefeld); die Ansicht bleibt am Kasten"""
	if modus == "kasten" and _auf_t < 0.0:
		h.raetsel._card_code("k2")


func kasten_zur_karte() -> void:
	"""horror_raetsel._card_code: eine Karte ist da - die Knöpfe am Kasten weg"""
	if modus == "kasten":
		modus = ""
	_kasten_ebene(false)


func kasten_offen() -> void:
	"""horror_raetsel._solved («k2», auch über die Karte): die Klappe steht offen"""
	if _deckel != null and is_instance_valid(_deckel):
		_deckel.rotation.y = deg_to_rad(-105.0)


func _kasten_weg() -> void:
	_kasten_ebene(false)
	_auf_t = -1.0
	if _kasten != null and is_instance_valid(_kasten):
		_kasten.queue_free()
		h._hut_lit(false)
	_kasten = null
	_deckel = null
	_rahmen = null
	_raeder.clear()
	ziffern = [0, 0, 0, 0]
	wahl = 0


func _teil(p: Node3D, gr: Vector3, wo: Vector3, mt: Material) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	var b := BoxMesh.new()
	b.size = gr
	mi.mesh = b
	mi.position = wo
	mi.material_override = mt
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	p.add_child(mi)
	return mi


func _kasten_bauen() -> void:
	var m = _main()
	_kasten = Node3D.new()
	_kasten.name = "wandkasten"
	_kasten.position = KASTEN
	h._hut.add_child(_kasten)
	var holz: Material = m.mat(Color(0.3, 0.2, 0.12))
	var eisen: Material = m.mat(Color(0.2, 0.2, 0.21))
	var papier: Material = m.mat(Color(0.85, 0.78, 0.6))
	for e in [[Vector3(0.7, 0.03, 0.22), Vector3(0, 0.235, 0.11)], [Vector3(0.7, 0.03, 0.22), Vector3(0, -0.235, 0.11)],
			[Vector3(0.03, 0.44, 0.22), Vector3(-0.335, 0, 0.11)], [Vector3(0.03, 0.44, 0.22), Vector3(0.335, 0, 0.11)],
			[Vector3(0.7, 0.5, 0.02), Vector3(0, 0, 0.01)]]:
		_teil(_kasten, e[0], e[1], holz)
	_teil(_kasten, Vector3(0.21, 0.29, 0.004), Vector3(0.02, -0.02, 0.03), papier)            # die Seite aus dem Hospizbuch
	_deckel = Node3D.new()                                   # die Klappe mit den Rädern, Scharnier links
	_deckel.position = Vector3(-0.32, 0, 0.225)
	_kasten.add_child(_deckel)
	_teil(_deckel, Vector3(0.64, 0.16, 0.02), Vector3(0.32, 0.14, 0), holz)
	_teil(_deckel, Vector3(0.64, 0.16, 0.02), Vector3(0.32, -0.14, 0), holz)
	_teil(_deckel, Vector3(0.08, 0.12, 0.02), Vector3(0.04, 0, 0), eisen)
	_teil(_deckel, Vector3(0.08, 0.12, 0.02), Vector3(0.60, 0, 0), eisen)
	_teil(_deckel, Vector3(0.5, 0.012, 0.03), Vector3(0.32, 0.066, 0.004), eisen)
	_teil(_deckel, Vector3(0.5, 0.012, 0.03), Vector3(0.32, -0.066, 0.004), eisen)
	var bein := StandardMaterial3D.new()
	bein.albedo_color = Color(0.82, 0.76, 0.62)
	bein.roughness = 0.8
	_raeder.clear()
	for i in range(4):
		var rad := Node3D.new()
		rad.position = Vector3(0.32 + (i - 1.5) * RAD_AB, 0, 0.03 - RAD_R)
		_deckel.add_child(rad)
		var zy := MeshInstance3D.new()
		var cy := CylinderMesh.new()
		cy.top_radius = RAD_R
		cy.bottom_radius = RAD_R
		cy.height = RAD_AB - 0.015
		cy.radial_segments = 20
		cy.rings = 0
		zy.mesh = cy
		zy.rotation.z = PI / 2.0
		zy.material_override = bein
		zy.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		rad.add_child(zy)
		for z in range(10):
			var l := Label3D.new()
			var w := deg_to_rad(36.0 * z)
			l.text = str(z)
			l.font_size = 64
			l.pixel_size = 0.0009
			l.outline_size = 0
			l.modulate = Color(0.1, 0.08, 0.06)
			l.double_sided = false
			l.transform = Transform3D(Basis(Vector3.RIGHT, w), Basis(Vector3.RIGHT, w) * Vector3(0, 0, RAD_R + 0.002))
			rad.add_child(l)
		rad.rotation.x = deg_to_rad(-36.0 * int(ziffern[i]))
		_raeder.append(rad)
	var gold := StandardMaterial3D.new()
	gold.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	gold.albedo_color = Color(1.0, 0.75, 0.25)
	_rahmen = MeshInstance3D.new()                           # ein Strich unter dem gewählten Rad
	var rb := BoxMesh.new()
	rb.size = Vector3(RAD_AB - 0.02, 0.01, 0.008)
	_rahmen.mesh = rb
	_rahmen.material_override = gold
	_rahmen.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_deckel.add_child(_rahmen)
	_waehlen(0)


func _waehlen(i: int) -> void:
	wahl = clampi(i, 0, 3)
	if _rahmen != null and is_instance_valid(_rahmen):
		_rahmen.position = Vector3(0.32 + (wahl - 1.5) * RAD_AB, -0.066, 0.024)


func drehen(i: int, um: int) -> void:
	"""das Rad i um «um» Ziffern weiter"""
	if modus != "kasten" or _auf_t >= 0.0:
		return
	_waehlen(i)
	ziffern[i] = posmod(int(ziffern[i]) + um, 10)
	_rad_stellen(i)


func stellen(i: int, z: int) -> void:
	if modus != "kasten" or _auf_t >= 0.0:
		return
	_waehlen(i)
	ziffern[i] = clampi(z, 0, 9)
	_rad_stellen(i)


func _rad_stellen(i: int) -> void:
	if _falsch:
		_falsch = false
		_kasten_text()
	var rad: Node3D = _raeder[i]
	var soll := deg_to_rad(-36.0 * int(ziffern[i]))
	var tw := rad.create_tween()
	tw.tween_property(rad, "rotation:x", rad.rotation.x + wrapf(soll - rad.rotation.x, -PI, PI), 0.12)
	h._ui_play("step", -24.0)


func code() -> String:
	return "".join(ziffern.map(func(z): return str(z)))


func oeffnen() -> bool:
	"""der Riegel: richtig = die Klappe geht auf und die Karte «Der Kasten ist offen» kommt; falsch wie auf der Karte"""
	if modus != "kasten" or _auf_t >= 0.0:
		return false
	if h.raetsel.check("k2", code()):
		_auf_t = 1.1
		_kasten_ebene(false)
		var tw := _deckel.create_tween()
		tw.tween_property(_deckel, "rotation:y", deg_to_rad(-105.0), 0.9).set_trans(Tween.TRANS_SINE)
		return true
	_falsch = true
	h.raetsel._try("k2", code())                             # (zählt; nach zwei falschen kommt die Karte mit dem Tipp)
	if modus == "kasten":
		_kasten_text()
	return false


var _px_m := 600.0                     # Punkte pro Meter am Kasten


func _kamera_kasten() -> void:
	"""die Ansicht vor dem Kasten: so nah, dass die Knöpfe an den Rädern nicht aufeinander liegen – auch hochkant"""
	var m = _main()
	var c: Camera3D = m.view_cam
	var s: Vector2 = get_viewport().get_visible_rect().size
	var fov := 50.0
	var k := 2.0 * tan(deg_to_rad(fov * 0.5))
	var d := minf(s.y / (k * (58.0 / RAD_AB)), 1.35)          # mindestens 58 Punkte von Rad zu Rad
	d = clampf(maxf(d, 0.72 / (k * minf(1.0, s.x / maxf(1.0, s.y))) if s.x >= 420.0 else 0.0), 0.55, 1.9)
	_px_m = s.y / (k * d)
	var auge: Vector3 = _kasten.global_transform * Vector3(0, 0.05 + _schub, 0.24 + d)
	m.view_mode = 0
	c.fov = fov
	c.near = 0.05
	c.global_transform = Transform3D(Basis.IDENTITY, auge).looking_at(_kasten.global_transform * Vector3(0, _schub, 0.2), Vector3.UP)


func _knopf(t: String, cb: Callable, gr := Vector2(0, 46)) -> Button:
	var b := Button.new()
	b.text = t
	b.focus_mode = Control.FOCUS_NONE
	b.custom_minimum_size = gr
	b.add_theme_font_size_override("font_size", 15)
	b.pressed.connect(cb)
	return b


func _kasten_ebene(zeigen: bool) -> void:
	if not zeigen:
		if _k_ebene != null and is_instance_valid(_k_ebene):
			_k_ebene.queue_free()
			if h.spiel._sag != null:                         # Blinki wieder unten in der Mitte (horror_spiel.gd bauen)
				h._anchor(h.spiel._sag, 0.5, 1.0, 0.5, 1.0, -320, -78, 320, -40)
		_k_ebene = null
		_schub = 0.0
		_k_tasten.clear()
		return
	if _k_ebene != null and is_instance_valid(_k_ebene):
		_k_ebene.visible = true
		return
	_k_ebene = Control.new()
	_k_ebene.name = "kasten_ebene"
	_k_ebene.set_anchors_preset(Control.PRESET_FULL_RECT)
	_k_ebene.mouse_filter = Control.MOUSE_FILTER_STOP         # die Maus dreht dahinter nicht die Ansicht
	h._ui.add_child(_k_ebene)
	h._ui.move_child(_k_ebene, 0)                             # (die Leiste mit «Pause» bleibt darüber)
	_k_kopf = PanelContainer.new()
	_k_kopf.add_theme_stylebox_override("panel", UI.box(Color(UI.BG, 0.92), UI.ORG, 10, 10, 1))
	_k_ebene.add_child(_k_kopf)
	var hb := HBoxContainer.new()
	hb.add_theme_constant_override("separation", 10)
	_k_kopf.add_child(hb)
	_k_lbl = Label.new()
	_k_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_k_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_k_lbl.add_theme_font_size_override("font_size", 14)
	hb.add_child(_k_lbl)
	var x := _knopf("×", kasten_karte, Vector2(46, 46))
	x.name = "zu"
	x.tooltip_text = T.t("Zurück")
	x.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	hb.add_child(x)
	_k_tasten.clear()
	for i in range(4):
		var nr := i
		var auf := _knopf("▲", func(): drehen(nr, 1))
		var ab := _knopf("▼", func(): drehen(nr, -1))
		_k_ebene.add_child(auf)
		_k_ebene.add_child(ab)
		_k_tasten.append([auf, ab])
	_k_fuss = HFlowContainer.new()
	(_k_fuss as HFlowContainer).alignment = FlowContainer.ALIGNMENT_CENTER
	_k_fuss.add_theme_constant_override("h_separation", 10)
	_k_fuss.add_theme_constant_override("v_separation", 6)
	_k_ebene.add_child(_k_fuss)
	var o := _knopf(T.t("Öffnen"), oeffnen, Vector2(120, 48))
	o.name = "oeffnen"
	UI.primary(o)
	_k_fuss.add_child(o)
	var kb := _knopf(T.t("Karte mit Hilfe"), kasten_karte, Vector2(0, 48))
	kb.name = "karte"
	_k_fuss.add_child(kb)
	_kasten_text()
	_kasten_layout()


func _finger() -> bool:
	"""bedient man mit dem Finger (Touchscreen oder Handy-Modus)?"""
	var ha = _main().get("handy")
	return DisplayServer.is_touchscreen_available() or (ha != null and bool(ha.on)) or str(_ex().device) == "touch"


func _kasten_text() -> void:
	if _k_lbl == null or not is_instance_valid(_k_lbl):
		return
	var t := T.t("Der Wandkasten in der Hütte: vier Ziffern öffnen ihn.")
	if _falsch:
		t = T.t("Falsch – das Schloss bleibt zu.")
	var pm = _main().get("padmap")
	if pm != null and pm.zuletzt_pad():
		t += "\n" + T.t("✚ stellt die Ziffern · A öffnet · B zeigt die Karte")
	elif _finger():
		t += "\n" + T.t("Tippe auf ▲ und ▼, dann auf «Öffnen».")
	else:
		t += "\n" + T.t("Pfeile oder 0–9 stellen die Ziffern · Enter öffnet")
	_k_lbl.text = t


func _kasten_layout() -> void:
	for i in range(3):                                       # (Karte, Räder und Kamera hängen voneinander ab: gleich fertig rechnen)
		_sortieren(_k_kopf)
		_sortieren(_k_fuss)
		_sortieren(h.spiel._sag)
		_kasten_stellen()


func _kasten_stellen() -> void:
	"""nichts übereinander: links die runden Knöpfe und oben das Schild von handy.gd, daneben die Leiste, die Karte, der Kasten"""
	var c: Camera3D = _main().view_cam
	var s: Vector2 = h._ui.size if h._ui.size.x > 200.0 else get_viewport().get_visible_rect().size
	var sk: Vector2 = s / get_viewport().get_visible_rect().size
	var ha = _main().get("handy")
	var handy: bool = ha != null and bool(ha.on) and _da(ha.root)
	var frei := Rect2(Vector2.ZERO, s)                       # ohne die Leiste von handy.gd (unten oder rechts)
	var links := 12.0
	var y := 40.0
	if handy:
		frei = ha.free_rect()
		if _da(ha.win_box):
			links = ha.win_box.get_global_rect().end.x + 8.0
		if _da(ha.top):
			y = maxf(8.0, ha.top.get_global_rect().end.y + 6.0)
	var quer := s.y < 500.0
	var lb: HBoxContainer = h.spiel._bar
	lb.reset_size()
	lb.position = Vector2(links if handy else 16.0, y).floor()
	var br := minf(560.0, frei.end.x - 24.0)
	var wo := Vector2((frei.end.x - br) * 0.5, maxf(84.0, y + lb.size.y + 6.0))
	if quer:                                                 # Handy quer: neben der Leiste (Erkunden, Pause, Fenster)
		wo = Vector2(lb.position.x + lb.size.x + 8.0, y)
		br = minf(560.0, frei.end.x - wo.x - 8.0 - (h.GA.FREI_R if _gamen() else 0.0))
	elif handy:                                              # Handy hoch: unter der Leiste, neben den runden Knöpfen
		br = frei.end.x - links - 12.0
		wo.x = links
	_k_kopf.size = Vector2(br, 0)
	_k_kopf.position = wo.floor()
	var kopf_unten := _k_kopf.position.y + _k_kopf.get_combined_minimum_size().y
	var unten := 0.0
	var oben := INF
	var rad_links := INF
	for i in range(4):
		var rw: Vector3 = _deckel.global_transform * Vector3(0.32 + (i - 1.5) * RAD_AB, 0, 0.03)
		var o: Vector2 = c.unproject_position(rw + _kasten.global_transform.basis.y * 0.075) * sk
		var u: Vector2 = c.unproject_position(rw - _kasten.global_transform.basis.y * 0.075) * sk
		var bx := clampf(absf(c.unproject_position(rw + _kasten.global_transform.basis.x * RAD_AB).x - c.unproject_position(rw).x) * sk.x - 4.0, 46.0, 84.0)
		var auf: Button = _k_tasten[i][0]
		var ab: Button = _k_tasten[i][1]
		auf.size = Vector2(bx, 48)
		ab.size = Vector2(bx, 48)
		auf.position = Vector2(o.x - bx * 0.5, o.y - 48.0).floor()
		ab.position = Vector2(u.x - bx * 0.5, u.y).floor()
		unten = maxf(unten, ab.position.y + 48.0)
		oben = minf(oben, auf.position.y)
		rad_links = minf(rad_links, auf.position.x)
	var fb := 0.0
	for k in _k_fuss.get_children():
		fb += (k as Control).get_combined_minimum_size().x + 10.0
	fb = minf(fb - 10.0, frei.end.x - 24.0)
	_k_fuss.size = Vector2(fb, 0)
	var fh: float = _k_fuss.get_combined_minimum_size().y
	_k_fuss.position = Vector2((s.x - fb) * 0.5, minf(unten + 10.0, frei.end.y - fh - 8.0)).floor()
	# zu wenig Platz unter der Karte: der Kasten (und mit ihm die Knöpfe) rückt im Bild etwas tiefer
	var fehlt := kopf_unten + 6.0 - oben
	if (fehlt > 0.5 or _schub > 0.0) and absf(fehlt) > 0.5:
		_schub = clampf(_schub + fehlt / sk.y / _px_m, 0.0, 0.25)
		_kamera_kasten()
	# Blinki: unter den Knöpfen; am Handy quer links neben dem Kasten, hoch neben dem Kreuz
	var sg: Control = h.spiel._sag
	if _da(sg):
		var sb := minf(640.0, frei.end.x - 24.0)
		var sp := Vector2((s.x - sb) * 0.5, _k_fuss.position.y + fh + 10.0)
		if quer:
			sb = minf(rad_links, _k_fuss.position.x) - 20.0
			sp = Vector2(12.0, maxf(maxf(lb.position.y + lb.size.y, kopf_unten), ha.win_box.get_global_rect().end.y if handy and _da(ha.win_box) else 0.0) + 8.0)
		elif handy and _da(ha.dpad):
			sb = ha.dpad.get_global_rect().position.x - 20.0
			sp.x = 12.0
		h.spiel._sag_lbl.custom_minimum_size.x = 0.0
		sg.size = Vector2(sb, 0)
		sg.position = sp.floor()


func _input(ev: InputEvent) -> void:
	if modus != "kasten" or h.paused or _k_ebene == null or not (ev is InputEventKey and ev.pressed):
		return
	var k: int = (ev as InputEventKey).keycode
	if k == 0:
		k = (ev as InputEventKey).physical_keycode
	var echo: bool = (ev as InputEventKey).echo
	if k == KEY_LEFT:
		_waehlen(posmod(wahl - 1, 4))
	elif k == KEY_RIGHT:
		_waehlen(posmod(wahl + 1, 4))
	elif k == KEY_UP:
		drehen(wahl, 1)
	elif k == KEY_DOWN:
		drehen(wahl, -1)
	elif k >= KEY_0 and k <= KEY_9 and not echo:
		stellen(wahl, k - KEY_0)
		_waehlen(mini(3, wahl + 1))
	elif k >= KEY_KP_0 and k <= KEY_KP_9 and not echo:
		stellen(wahl, k - KEY_KP_0)
		_waehlen(mini(3, wahl + 1))
	elif k in [KEY_ENTER, KEY_KP_ENTER] and not echo:
		oeffnen()
	else:
		return                                               # (Esc = Pause, bergtal_horror.gd)
	get_viewport().set_input_as_handled()


func pad(devs: Array) -> bool:
	"""padmap.gd _geschichte: der Controller am Kasten; true = der Rest dieses Bilds entfällt"""
	if modus != "kasten" or h.paused:
		return false
	var pm = _main().padmap
	if pm.hit("a", devs):
		oeffnen()
		return true
	if pm.hit("b", devs):
		kasten_karte()
		return true
	var v: Vector2 = pm.dpad(devs)
	if v == Vector2.ZERO:
		var s: Vector2 = pm._strongest(0, devs)
		if s.length() > 0.5:
			v = Vector2(signf(s.x), 0) if absf(s.x) > absf(s.y) else Vector2(0, signf(s.y))
	if v == Vector2.ZERO:
		_nav = v
	elif v != _nav or _now() >= _nav_t:
		_nav_t = _now() + (0.4 if v != _nav else 0.16)
		_nav = v
		if v.x != 0.0:
			_waehlen(posmod(wahl + int(v.x), 4))
		else:
			drehen(wahl, -int(v.y))
	return true


# =======================================================================================================================
# H1: ins Hospiz
# =======================================================================================================================
func _orte_da() -> bool:
	var bt = h._bt
	_orte = bt.get("orte") if bt != null else null
	return _orte != null and (_orte._xf as Dictionary).has("hospiz") and not (_orte.hospiz["doors"] as Dictionary).is_empty()


func hospiz_karte() -> bool:
	"""horror_raetsel._solved («k3»): die Tür ist offen - hineingehen oder draussen bleiben (die Karte wie bisher)"""
	if not an() or not h.running or not _orte_da():
		return false
	var v: VBoxContainer = h._new_card(T.t("Das Hospiz ist offen"), UI.GRN, 600)
	h._text(v, T.t("Die Tür geht knarrend auf. Drinnen ist es kalt und still. In der Halle glimmt ein Licht."))
	var r: Container = h._row(v)
	h._button(r, T.t("Hineingehen"), hospiz_start, true)
	h._button(r, T.t("Draussen bleiben"), func(): h.raetsel._hospiz_offen_karte())
	return true


func hospiz_start() -> void:
	h._clear_card()
	if not _orte_da() or not _los_zu_fuss():
		h.raetsel._hospiz_offen_karte()
		return
	_sicht_merken()
	modus = "hospiz"
	stufe = 0
	_haus = (h._bt.tal as Node3D).global_transform * (_orte._xf["hospiz"] as Transform3D)
	_haken_bauen()
	_raum_kamera(true)
	_orte.hospiz_door("eingang", 0.0, 0.05)                    # die Haustür ist hinter einem zu
	_tuer_t = 2.5
	_licht_setzen({"halle": 0.9})
	_hinstellen(START, Vector3(0, 0, -1))
	_leiste_zeigen()


var _tuer_t := -1.0


func _hinstellen(lp: Vector3, blick: Vector3) -> void:
	"""die Figur (und Maggie dahinter) an einen Ort des Hauses, Blick in eine Richtung des Hauses"""
	var ex = _ex()
	var d := _haus.basis * blick
	var kurs := atan2(-d.x, -d.z)
	ex.person.place(_haus * lp)
	ex.person.figur.setzen(ex.person.figur.pos(), kurs)
	ex.person.regie.hinter_figur()
	var hu = _hund()
	if hu != null and hu.bereit():
		hu.gang.setzen(_haus * (lp - blick * 1.3 + Vector3(0.6, 0, 0)), kurs)


func _raum_kamera(on: bool) -> void:
	"""die Räume des Hauses für die Kamera der Figur (kit_regie.gd bleibt unverändert) – und wieder weg"""
	if on:
		var p = _ex().person
		if _person != null:
			return
		_person = p
		_par_vorher = p.par
		var hs := Haus.new()
		hs.xf = _haus
		p.par = hs
		_arm_vorher = float(p.regie.dist)
		p.regie.dist = minf(_arm_vorher, ARM)                 # enge Räume: ein kurzer Arm, der kaum je an eine Wand stösst
		p.regie._decken = RAEUME
		p.regie._decken_ok = true
		p.decke_haken.append(_decke)
	elif _person != null:
		if is_instance_valid(_person):
			_person.par = _par_vorher
			_person.regie.dist = _arm_vorher
			_person.regie._decken = []
			_person.regie._raum = {}
			_person.regie._um_dk = []
			_person.decke_haken.erase(_decke)
		_person = null
		_par_vorher = null


func _tuer_kamera(dt: float) -> void:
	"""schräg durch eine Tür stösst der Arm der Kamera an den Pfosten und wird ganz kurz (Kopf im Bild): vor und in der Tür dreht
	sie sich weich in die Achse der Tür - nie gegen die Hand (Maus, rechter Stick, Wischen)"""
	var p = _ex().person
	var g = p.regie
	if p.hund_steuert() or p.speed_now() < 0.3 or p.uhr - float(g.drag_t) < 1.4:
		return
	var q := _haus.affine_inverse() * (p.figur.pos() as Vector3)
	var kurs := float(p.actor.heading)
	var vorn := Vector3(-sin(kurs), 0, -cos(kurs))
	for t in TUEREN:
		var achse: Vector3 = _haus.basis * (t[2] as Vector3)
		var a := achse if achse.dot(vorn) >= 0.0 else -achse
		if Vector2(q.x - float(t[0]), q.z - float(t[1])).length() > 2.0 or a.dot(vorn) < 0.6:
			continue
		var b := a                                           # wohin die Kamera schaut: durch die Mitte der Tür zur Figur
		var vor: Vector3 = _haus * Vector3(float(t[0]), 0, float(t[1])) - a * 1.2
		var d: Vector3 = p.figur.pos() - vor
		d.y = 0.0
		if d.dot(a) > 0.5:
			b = d.normalized()
		var diff := wrapf(atan2(-b.x, -b.z) - float(g.yaw), -PI, PI)
		g.yaw = wrapf(float(g.yaw) + clampf(diff * clampf(dt * 6.0, 0.0, 1.0), -2.4 * dt, 2.4 * dt), -PI, PI)
		return


func _decke(w: Vector3, _figur_y: float) -> float:
	var p := _haus.affine_inverse() * w
	for r in RAEUME:
		if absf(p.x - float(r["s"])) < float(r["ls"]) + 0.2 and absf(p.z - float(r["q"])) < float(r["lq"]) + 0.2:
			return _haus.origin.y + DECKE
	return INF


func raum() -> String:
	"""in welchem Raum man ist ("" = draussen)"""
	var p := _haus.affine_inverse() * _wer()
	for r in RAEUME:
		if absf(p.x - float(r["s"])) < float(r["ls"]) + 0.2 and absf(p.z - float(r["q"])) < float(r["lq"]) + 0.2:
			return str(r["id"])
	return ""


func _licht_setzen(d: Dictionary) -> void:
	if _orte == null:
		return
	for k in ["halle", "gaststube"]:
		if d.has(k) != _licht.has(k):
			var ol = _orte.hospiz["lights"].get(k, null)
			if ol != null and is_instance_valid(ol):
				_orte.hospiz_light(k, d.has(k), float(d.get(k, 0.8)))
	_licht = d


func lampe_aus() -> bool:
	"""bergtal_horror._tick_lamp: in Lite höchstens ein Licht im Hospiz – brennt eines im Haus, ist die Stirnlampe aus"""
	return modus == "hospiz" and not _licht.is_empty() and h._lite()


func _haken_bauen() -> void:
	"""der leere Haken an der hintersten Wand der Gaststube, darunter der helle Fleck, wo die Glocke hing"""
	var m = _main()
	var n := Node3D.new()
	n.name = "leerer_haken"
	h._root.add_child(n)
	n.global_transform = _haus * Transform3D(Basis(Vector3.UP, PI / 2.0), HAKEN)       # +z = in den Raum
	var eisen: Material = m.mat(Color(0.1, 0.1, 0.11))
	var hell := StandardMaterial3D.new()
	hell.albedo_color = Color(0.93, 0.9, 0.82)
	hell.roughness = 1.0
	var fl := MeshInstance3D.new()
	var cy := CylinderMesh.new()
	cy.top_radius = 0.13
	cy.bottom_radius = 0.17
	cy.height = 0.006
	cy.radial_segments = 20
	cy.rings = 0
	fl.mesh = cy
	fl.rotation.x = PI / 2.0
	fl.scale = Vector3(1.0, 1.0, 1.25)
	fl.position = Vector3(0, -0.28, 0.012)
	fl.material_override = hell
	n.add_child(fl)
	_teil(n, Vector3(0.09, 0.16, 0.02), Vector3(0, 0, 0.02), eisen)
	_teil(n, Vector3(0.025, 0.025, 0.13), Vector3(0, 0.02, 0.09), eisen)
	_teil(n, Vector3(0.025, 0.07, 0.025), Vector3(0, 0.045, 0.15), eisen)
	_knoten.append(n)


func _hospiz_tick() -> void:
	var r := raum()
	var neu := stufe
	if r == "gaststube":
		if stufe == 0:
			_tuer_auf()
		neu = 2
	if neu != stufe:
		stufe = neu
		_leiste_text()
	if stufe >= 1:                                           # die Lichter führen: in der Halle geht das der Gaststube an
		var l := {"gaststube": 1.1}
		if not h._lite():
			l["halle"] = 0.5
		_licht_setzen(l)
	if _flach(_wer(), _haus * HAKEN) < HAKEN_R and r == "gaststube":
		_am_haken()


func _am_haken() -> void:
	"""angekommen: einen Moment sieht man den Haken, dann kommt die Karte"""
	modus = "haken"                                          # (Licht und Raum bleiben, bis man «Weiter» drückt)
	_leiste_weg()
	_haken_t = 1.6


var _haken_t := -1.0


func _haken_karte() -> void:
	_halten_karte = true
	var v: VBoxContainer = h._new_card(T.t("Der leere Haken"), UI.GRN, 560)
	h._text(v, T.t("An der Wand ein leerer Haken, darunter ein heller Fleck – hier hing die Glocke der Hospizwartin."))
	h._button(v, T.t("Weiter"), h.raetsel._done, true)


func _haus_zurueck() -> void:
	_raum_kamera(false)
	if _orte == null:
		return
	if h.main.scenes.data.get("bergtal", null) == _orte.bt and is_instance_valid(_orte.bt.tal):
		_licht_setzen({})
		for k in ["eingang", "gaststube"]:
			_orte.hospiz_door(k, _tuer_grad(k), 2.5)            # (länger als jede laufende Bewegung: am Schluss steht sie wie ab Werk)
	_licht = {}
	_tuer_t = -1.0
	_orte = null
	stufe = 0


func _tuer_grad(k: String) -> float:
	"""wie weit die Tür ab Werk offen steht (bergtal_orte.gd _door_node)"""
	var piv = _orte.hospiz["doors"].get(k, null)
	return float(piv.get_meta("open", 0.0)) if piv != null and is_instance_valid(piv) else 0.0


# =======================================================================================================================
# die Leiste beim Gehen (Hinweis, direkt hin, ×)
# =======================================================================================================================
func _leiste_zeigen() -> void:
	_leiste_weg()
	_leiste_schmal = h._bild_b() < 760.0
	_leiste = PanelContainer.new()
	_leiste.name = "wege_leiste"
	_leiste.modulate.a = 0.0                                 # (bis der Text umgebrochen ist: vorher ist sie so hoch wie das Bild)
	_leiste_neu = true
	_leiste.add_theme_stylebox_override("panel", UI.box(Color(UI.BG, 0.92), UI.ORG, 10, 10, 1))
	h._ui.add_child(_leiste)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 6)
	_leiste.add_child(v)
	var hb := HBoxContainer.new()
	hb.add_theme_constant_override("separation", 10)
	v.add_child(hb)
	_leiste_lbl = Label.new()
	_leiste_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_leiste_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_leiste_lbl.add_theme_font_size_override("font_size", 14)
	hb.add_child(_leiste_lbl)
	_leiste_k = hb if not _leiste_schmal else HBoxContainer.new()
	if _leiste_k != hb:
		_leiste_k.add_theme_constant_override("separation", 8)
		v.add_child(_leiste_k)
	var b1 := _knopf(T.t("Hinweis"), hinweis, Vector2(0, 44))
	b1.name = "hinweis"
	_leiste_k.add_child(b1)
	var b2 := _knopf(_direkt_text(), direkt, Vector2(0, 44))
	b2.name = "direkt"
	_leiste_k.add_child(b2)
	if _ziel_oben():                                         # Nr. sim-62: beim Gamen am PC nur der Satz, oben links; die Knöpfe stehen in der Pause
		b1.visible = false
		b2.visible = false
	var x := _knopf("×", _abbruch, Vector2(46, 44))
	x.name = "zu"
	x.tooltip_text = T.t("Zurück")
	hb.add_child(x)
	x.visible = not _ziel_oben()
	_leiste_oben = _ziel_oben()
	_leiste_text()
	_leiste_layout()


# ---- Nr. sim-62 «Gamen» ----------------------------------------------------------------------------------------------------
var _leiste_oben := false              # so ist die Leiste gerade gebaut


func _gamen() -> bool:
	return h.spiel.b_ii != null and h.spiel.gamen()


func _ziel_oben() -> bool:
	"""am PC steht das Ziel des Wegs oben links (wie überall beim Gamen), mit dem Finger bleibt die Leiste mit ihren Knöpfen"""
	return _gamen() and not h.GA.finger(_main())


func _leiste_da() -> bool:
	return not _leiste_oben or h.GA.zeigt(_main(), "ziel", {"wert": modus + str(stufe), "steht": _ex().person.speed_now() < 0.1})


func _menue_knopf() -> Control:
	"""der Knopf oben rechts: «☰ Menü» des ruhigen Bildschirms, beim Gamen «II»"""
	return h.spiel.b_ii if _gamen() else _ex().person.ruhe.knopf


func _direkt_text() -> String:
	return T.t("Direkt zur Hütte") if modus == "spur" else T.t("Direkt zum Haken")


func _leiste_text() -> void:
	if _leiste_lbl == null or not is_instance_valid(_leiste_lbl):
		return
	var t := ""
	if modus == "spur":
		var d := int(round(_flach(_wer(), tuer_welt())))
		t = T.t("Folge Maggie und den Spuren zur Hütte – noch {m} m.", {"m": d}) if _maggie_da() else T.t("Folge den Spuren zur Hütte – noch {m} m.", {"m": d})
	elif stufe == 0:
		t = T.t("Du stehst in der Eingangshalle. Folge dem Licht.")
	elif stufe == 1:
		t = T.t("Links in der Gaststube geht ein Licht an. Geh hinein.")
	else:
		t = T.t("Ganz hinten an der Wand hängt etwas. Geh näher.")
	if _leiste_lbl.text != t:
		_leiste_lbl.text = t


func _leiste_layout() -> void:
	"""gedreht: neu bauen (eine oder zwei Zeilen); den Platz bestimmt _anordnen()"""
	if ((h._ui.size.x if h._ui.size.x > 200.0 else h._bild_b()) < 760.0) != _leiste_schmal or _ziel_oben() != _leiste_oben:
		_leiste_zeigen()


# ---- zu Fuss: alles an seinem Platz, nichts über dem anderen (Besitzer 25.12.2026) -------------------------------------------
# Jeder Teil von «Erkunden» stellt sich jedes Bild selbst auf; am Ende des Bilds (call_deferred) ordnet das hier sie, solange im
# Hospiz jemand zu Fuss ist. Handy und iPad: der Reihe nach von oben (Leiste der Wege, Auge, Kompass, Uhr), die Leiste oben mit
# «Mover, Rennen, Figur» macht solange Platz, die Hund-Leiste ist auf dem Handy zugeklappt («Hund steuern» und das Trick-Rad
# mit allen Tricks bleiben, T klappt sie auf). Danach wie vorher.
const LUFT := 6.0
var _geordnet := false
var _hund_zu = null                    # wie die Hund-Leiste vorher war (null = nicht zugeklappt von hier)


func _klein() -> bool:
	var s: Vector2 = get_viewport().get_visible_rect().size
	return s.x < 900.0 or s.y < 500.0


func _leiste_oben_aus(was: String) -> bool:
	"""explore_person.gd leisten_haken"""
	return was == "leiste" and h.running and _klein()


func _da(c) -> bool:
	return c is Control and is_instance_valid(c) and (c as Control).is_visible_in_tree()


var _geh: Control = null                # geh_stick.gd: derselbe kleine Stick wie beim «Frei erkunden» am Handy


func _stick() -> Control:
	"""der sichtbare Stick zum Gehen: der grüne, nur im Handy-Modus (dort sind alle Fenster ausgeblendet) der kleine - nie beide.
	null: am PC ist das Fenster mit dem grünen Stick noch nicht da (die ersten Bilder)"""
	var gruen = _main().rover_pad
	var ha = _main().get("handy")
	if gruen == null or _da(gruen) or ha == null or not bool(ha.on):
		_geh_weg()
		return gruen if _da(gruen) else null
	if _geh == null or not is_instance_valid(_geh):
		_geh = GehStick.new()
		_geh.pad = gruen
		_geh.tooltip_text = T.t("Gehen")
		h._ui.add_child(_geh)
	var s: Vector2 = get_viewport().get_visible_rect().size
	_geh.position = (s - _geh.size - Vector2(12, 14)).floor()
	_geh.visible = not h.paused
	return _geh


func _geh_weg() -> void:
	if _geh != null and is_instance_valid(_geh):
		_geh.loslassen()
		_geh.visible = false
		_geh.queue_free()
	_geh = null


func _hund_klappen(zu: bool) -> void:
	var hu = _hund()
	if hu == null or hu._bar == null or zu == (_hund_zu != null):
		return
	if zu:
		_hund_zu = bool(hu._bar.get_meta("zu", false))
		hu._bar.set_meta("zu", true)
	else:
		hu._bar.set_meta("zu", bool(_hund_zu))
		_hund_zu = null


# ---- erst zeigen, wenn alles steht (25.12.2026, Bilder vom HP) -----------------------------------------------------------------
# In den ersten Bildern nach dem Losgehen (und nach dem Drehen des Handys) stellt sich jeder Teil erst auf: «Menü» und «Camp»
# lagen aufeinander, die neue Leiste war so hoch wie das Bild, das Fenster mit dem Stick fehlte noch. Solange ist darum alles
# durchsichtig (_schleier: gezählte Bilder). _setzen() ordnet alles in einem einzigen Bild fertig; sichtbar wird es ab dem zweiten
# Bild, sobald Stick, «Menü» und «Camp» da sind - auch bei 3 Bildern pro Sekunde nach höchstens rund einer Sekunde. (Zuerst
# brauchte es vier bis fünf Bilder: auf dem HP fehlte die Anzeige nach dem Drehen sekundenlang.) Notbremse in Echtzeit:
const SCHLEIER_MS := 900
var _schleier_ms := 0
var _schleier := 0                     # Bilder, die der Schleier schon da ist (0 = keiner)
var _verdeckt := {}                    # CanvasItem -> modulate vorher
var _fest := false                     # _setzen() ist fertig geworden: nichts verschiebt sich mehr
var _groesse := Vector2.ZERO
var _leiste_neu := false               # eine neue Leiste: durchsichtig, bis sie einmal geordnet ist


func _teile() -> Array:
	"""alles, was beim Gehen auf dem Bildschirm steht"""
	var p = _ex().person
	return [_leiste, h.spiel._sag, h.spiel._bar, h.spiel.b_ii, h._hud, _geh, _main().explore, p.touch.root, p.hund._bar if p.hund != null else null,
			p.sachen._hud, p.begleiter.auge, p.ruhe.knopf, p.camp.knopf, _oberstes(_main().rover_pad)]


func _oberstes(c) -> Control:
	"""der äusserste Rahmen (das Fenster, in dem der grüne Stick steckt)"""
	while c is Control and c.get_parent() is Control:
		c = c.get_parent()
	return c if c is Control else null


func sofort() -> void:
	"""horror_spiel.zu_fuss: es geht los - ab jetzt durchsichtig, bis die Anordnung steht (nie im Browser)"""
	if an() and h._ui != null and h.spiel._bar != null:
		_schleier_an()
		_anordnen.call_deferred()


func _schleier_an() -> void:
	_schleier = 1
	_schleier_ms = Time.get_ticks_msec()
	_verdecken()


func _verdecken() -> void:
	for c in _teile():
		if c != null and is_instance_valid(c):
			if not _verdeckt.has(c):
				_verdeckt[c] = c.modulate
			c.modulate.a = 0.0


func _schleier_weg() -> void:
	_schleier = 0
	for c in _verdeckt:
		if c != null and is_instance_valid(c):
			c.modulate = _verdeckt[c]
	_verdeckt.clear()


func _bild_sig() -> String:
	var p = _ex().person
	var sig := ""
	for c in _teile() + [p.sachen._kompass, p.sachen._uhr, h._hud_bilder, p.touch.knoepfe["haltung"], p.touch.knoepfe["rucksack"]]:
		if _da(c):
			sig += str((c as Control).get_global_rect())
	return sig


static func _sortieren(c) -> void:
	"""die Behälter jetzt gleich ordnen (Godot tut es sonst erst nach diesem Bild): dann stimmen Umbruch und Höhe sofort"""
	if not (c is Control) or not is_instance_valid(c) or not (c as Control).visible:
		return
	if c is Container:
		c.notification(Container.NOTIFICATION_SORT_CHILDREN)
	for k in c.get_children():
		_sortieren(k)
	if c is Label:
		c.update_minimum_size()                              # (neu umgebrochen: die Behälter darüber sollen es gleich wissen)


func _setzen() -> Control:
	"""alles an seinen Platz, im selben Bild fertig: stellen und ordnen, bis sich nichts mehr verschiebt (meist zwei Runden)"""
	var p = _ex().person
	var hu = _hund()
	var stick: Control = null
	var alt := ""
	_fest = false
	for i in range(6):
		p.camp._layout()                                     # («Camp» richtet sich nach «Menü», das sich erst nach ihm aufstellt)
		if hu != null and hu._bar != null:
			hu._beschriften()
			hu._layout()
		for c in [_leiste, h.spiel._sag, h.spiel._bar, hu._bar if hu != null else null, h._hud_bilder]:
			_sortieren(c)
		stick = _stellen()
		var sig := _bild_sig()
		if sig == alt:
			_fest = true
			break
		alt = sig
	return stick


func _schleier_tick(stick: Control) -> void:
	"""am Ende von _anordnen: steht alles? Dann zeigen"""
	if _schleier <= 0:
		return
	_schleier += 1
	var p = _ex().person
	var mk := _menue_knopf()
	var fertig: bool = _schleier > 2 and _fest and (stick != null or _ziel_oben()) and (_da(mk) or _gamen()) and (_da(p.camp.knopf) or _ziel_oben()) \
			and not (_da(mk) and _da(p.camp.knopf) and mk.get_global_rect().intersects(p.camp.knopf.get_global_rect()))
	if fertig or (_schleier > 3 and Time.get_ticks_msec() - _schleier_ms > SCHLEIER_MS):
		_schleier_weg()
	else:
		_verdecken()


func _anordnen() -> void:
	if not is_inside_tree() or not h.running or not h.spiel._geht():
		return
	if h._ui == null or h.spiel._bar == null:                # (noch keine Knöpfe: später nochmals, _geordnet bleibt aus)
		return
	var gr: Vector2 = get_viewport().get_visible_rect().size
	if (not _geordnet and _schleier <= 0) or (_geordnet and gr != _groesse):
		_schleier_an()
	_groesse = gr
	_geordnet = true
	if _da(_leiste):
		_leiste_layout()                                     # (gedreht: gleich mit einer oder zwei Zeilen neu bauen)
	_schleier_tick(_setzen() if _schleier > 0 or _leiste_neu else _stellen())
	if _leiste_neu and _da(_leiste):
		_leiste_neu = false
		if _schleier <= 0:
			_leiste.modulate.a = 1.0
		elif _verdeckt.has(_leiste):
			_verdeckt[_leiste] = Color.WHITE


func _stellen() -> Control:
	"""alles an seinen Platz; Rückgabe: der Stick"""
	var s: Vector2 = get_viewport().get_visible_rect().size
	var p = _ex().person
	var hoch := s.y > s.x and s.x < 600.0
	var quer := s.y < 500.0
	if not p.leisten_haken.has(_leiste_oben_aus):
		p.leisten_haken.append(_leiste_oben_aus)
	_hund_klappen(hoch or quer)
	if _main().get("handy") != null and _main().handy.dpad != null:
		_main().handy.dpad.visible = false                   # (das Kreuz für den Kopf von MoveEye liegt genau unter dem Stick)
	if _gamen():
		p.ruhe.knopf.visible = false                         # (Nr. sim-62: oben rechts steht «II», «Camp» daneben oder darunter)
		if _da(p.camp.knopf) and not hoch:
			var ii: Control = h.spiel.b_ii
			p.camp.knopf.position = Vector2((ii.position.x - LUFT if quer else s.x - 2.0) - p.camp.knopf.size.x - LUFT, 8.0 if quer else 58.0).floor()
	# links die Knöpfe am Rand, unten rechts der Stick, oben rechts «Menü» und «Camp»
	var links := 12.0
	if p.touch.visible:
		if quer:
			_rand_quer(s)
		links = (p.touch.knoepfe["haltung"] as Control).get_rect().end.x + LUFT
	var stick: Control = null
	if _ziel_oben():                                         # (beim Gamen am PC ist kein Stick im Bild)
		_geh_weg()
	else:
		stick = _stick()
	var rechts := s.x - 12.0
	var stick_y := s.y - LUFT
	if stick != null:
		rechts = stick.get_global_rect().position.x - LUFT
		stick_y = stick.get_global_rect().position.y - LUFT
	var oben_r := s.x - 12.0
	var menu_r := links                                      # Handy hoch: «Menü» und «Camp» stehen links über den Knöpfen
	for k in [_menue_knopf(), p.camp.knopf]:
		if _da(k):
			if (k as Control).position.x > s.x * 0.5:
				oben_r = minf(oben_r, (k as Control).position.x - LUFT)
			else:
				menu_r = maxf(menu_r, (k as Control).get_rect().end.x + LUFT)
	var lb: HBoxContainer = h.spiel._bar
	lb.reset_size()
	var hb: Control = p.hund._bar if p.hund != null and _da(p.hund._bar) else null
	var unten := s.y - 10.0                                  # die Oberkante dessen, was unten steht
	if _klein():
		var y := 8.0
		if h._hud.visible:                                   # nachts: der Titel in der ersten Zeile
			h._hud_title.position = Vector2(12.0 if hoch or not quer else links, 6.0)
			y = 32.0
			if _gamen():
				h._hud_title.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
				h._hud_title.size = Vector2(oben_r - h._hud_title.position.x, 0)
				y = maxf(32.0, 12.0 + h._hud_title.get_combined_minimum_size().y)
		oben_r = _hud_bilder_setzen(hoch, quer, oben_r, stick_y)
		if _da(_leiste):
			_leiste.size = Vector2(minf(700.0, oben_r - (12.0 if hoch or not quer else links)), 0)
			_leiste.position = Vector2(12.0 if hoch or not quer else links, y).floor()
			y = _leiste.position.y + _leiste.get_combined_minimum_size().y + LUFT
		var x0 := 12.0 if hoch else (links if quer else 12.0)
		if not hoch:
			lb.position = Vector2(x0, y).floor()
			x0 = lb.position.x + lb.size.x + 8.0
		for e in [[p.begleiter.auge, 34.0], [p.sachen._kompass, 30.0]]:
			var c: Control = e[0]
			if _da(c):
				c.size.x = minf(c.size.x, oben_r - x0)        # (Handy quer nachts: rechts davon die zwei Bilder)
				c.position = Vector2(clampf((s.x - c.size.x) * 0.5, x0, maxf(x0, oben_r - c.size.x)), y).floor()
				y += float(e[1]) + LUFT
		if _da(p.sachen._uhr):
			var u: Control = p.sachen._uhr
			var k: Control = p.sachen._kompass
			u.position = Vector2((k.position.x + k.size.x if _da(k) else x0 + 360.0) - 64.0, y - 2.0)
			y += u.size.y + LUFT
		if h._hud.visible and not hoch and not quer:         # iPad hochkant: auch unter der Uhr
			h._hud_bilder.position.y = maxf(h._hud_bilder.position.y, y)
		if hoch:                                             # darunter, rechts von «Menü» und «Camp»
			lb.position = Vector2(menu_r, y).floor()
			y += lb.size.y + LUFT
			if hb != null:
				hb.size = Vector2(hb.custom_minimum_size.x, 0)
				hb.position = Vector2(menu_r, y).floor()
				y += hb.get_combined_minimum_size().y + LUFT
				hb = null
			if h._hud.visible:
				h._hud_bilder.position = Vector2(s.x - 12.0 - 250.0 * h._hud_bilder.scale.x, y).floor()
	else:
		_hud_bilder_setzen(hoch, quer, oben_r, stick_y)
		lb.position.x = links if p.touch.visible else 16.0
		if _gamen():
			var lbr := minf(360.0, s.x * 0.5 - 200.0)
			h._hud_title.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
			h._hud_title.size = Vector2(lbr, 0)
			h._hud_title.position = Vector2(12, 10)
			if _leiste_oben and _da(_leiste):                    # das Ziel oben links, unter dem Titel
				_leiste.size = Vector2(lbr, 0)
				_leiste.position = Vector2(8.0, 16.0 + h._hud_title.get_combined_minimum_size().y if h._hud.visible else 8.0)
			var ko: Control = p.sachen._kompass                  # der Kompass ganz oben, die Uhr daneben, darunter das Auge
			if _da(ko):
				ko.position = Vector2((s.x - ko.size.x) * 0.5, 8.0).floor()
			if _da(p.sachen._uhr):
				p.sachen._uhr.position = Vector2((s.x + ko.size.x) * 0.5 + 10.0, 10.0).floor()
			var au: Control = p.begleiter.auge
			if _da(au):
				au.position = Vector2((s.x - au.size.x) * 0.5, 44.0 if _da(ko) else 8.0).floor()
	if hb != null:
		hb.size = Vector2(hb.custom_minimum_size.x, 0)
		hb.position.y = s.y - hb.get_combined_minimum_size().y - 10.0
		hb.position.x = clampf((s.x - hb.size.x) * 0.5, minf(links, 12.0) if not p.touch.visible else links, maxf(links, rechts - hb.size.x))
		unten = hb.position.y - LUFT
	if _da(_leiste) and not _klein() and not _leiste_oben:
		var hh: float = _leiste.get_combined_minimum_size().y
		var br := minf(700.0, rechts - links)
		_leiste.size = Vector2(br, 0)
		_leiste.position = Vector2(clampf((s.x - br) * 0.5, links, rechts - br), unten - hh).floor()
		unten = _leiste.position.y - LUFT
	var sg: Control = h.spiel._sag                           # Blinki: über allem, was unten steht
	if _da(sg):
		var r1 := rechts
		if hoch:                                             # neben den Knöpfen am Rand, über dem Stick
			r1 = s.x - 12.0
			unten = stick_y
		var b2 := minf(640.0, r1 - links)
		h.spiel._sag_lbl.custom_minimum_size.x = 0.0
		sg.size = Vector2(b2, 0)
		sg.position = Vector2(clampf((s.x - b2) * 0.5, links, r1 - b2), unten - sg.get_combined_minimum_size().y).floor()
		unten = sg.position.y - LUFT
	elif hoch:
		unten = stick_y
	if h._hud.visible:                                       # nachts: Untertitel und Alarm über Blinki, «Esc = Pause» nur ohne Finger
		var r2 := s.x - 12.0 if hoch else rechts
		var b3 := minf(640.0, r2 - links)
		for l in [h._hud_sub, h._hud_alarm]:
			if not _da(l):
				continue
			(l as Label).autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
			l.size = Vector2(b3, 0)
			l.position = Vector2(clampf((s.x - b3) * 0.5, links, r2 - b3), unten - l.get_combined_minimum_size().y).floor()
			unten = l.position.y - 2.0
		h._hud_hint.visible = not p.touch.visible and not _gamen()
	return stick


func _hud_bilder_setzen(hoch: bool, quer: bool, oben_r: float, stick_y: float) -> float:
	"""nachts die zwei Bilder von MoveEye neben / unter «Menü» und «Camp» statt darüber; Rückgabe: bis wohin oben Platz ist"""
	var b: Control = h._hud_bilder
	if not h._hud.visible or not b.visible:
		return oben_r
	var p = _ex().person
	var s: Vector2 = get_viewport().get_visible_rect().size
	var hh: float = b.get_combined_minimum_size().y
	b.size = Vector2(250.0, hh)
	if hoch:                                                 # Handy hoch: klein rechts, der Platz kommt am Schluss
		b.scale = Vector2(0.5, 0.5)
		return oben_r
	if quer:                                                 # Handy quer: klein, links neben «Menü» und «Camp»
		b.scale = Vector2(0.48, 0.48)
		b.position = Vector2(oben_r - 250.0 * 0.48, 8.0).floor()
		return b.position.x - LUFT
	var y := 12.0                                            # sonst unter «Camp», über dem Stick
	for k in [_menue_knopf(), p.camp.knopf]:
		if _da(k) and (k as Control).position.x > s.x * 0.5:
			y = maxf(y, (k as Control).get_rect().end.y + LUFT)
	var f := clampf((stick_y - y) / maxf(1.0, hh), 0.3, 1.0 if not _gamen() or h.GA.Anzeigen.stufe(_main()) == "immer" else 0.6)
	b.scale = Vector2(f, f)
	b.position = Vector2(s.x - 12.0 - 250.0 * f, y).floor()
	return oben_r


func _rand_quer(s: Vector2) -> void:
	"""Handy quer: die Reihe am linken Rand war höher als das Bild (der Rucksack ragte oben hinaus) – etwas kleinere Knöpfe"""
	var K: Dictionary = _ex().person.touch.knoepfe
	var hb: Control = K["haltung"]
	var gr := hb.size.x
	hb.position.y = s.y - gr - 8.0
	var platz := (hb.position.y - 8.0) / 5.0
	var kl := clampf(platz - 6.0, 44.0, gr * 0.78)
	var i := 1
	for id in ["sprung", "sitzen", "liegen", "ansicht", "rucksack"]:
		var b: Control = K[id]
		b.size = Vector2(kl, kl)
		b.position = Vector2(hb.position.x + (gr - kl) * 0.5, hb.position.y - platz * i + 3.0)
		i += 1


func _ordnung_zurueck() -> void:
	"""nicht mehr zu Fuss im Hospiz: jeder Teil wieder an seinem Platz (Auge, Kompass, Uhr, Menü tun das jedes Bild selbst)"""
	if not _geordnet:
		return
	_geordnet = false
	_schleier_weg()
	_geh_weg()
	_hund_klappen(false)
	var ex = _ex()
	if ex != null and ex.person != null:
		ex.person.leisten_haken.erase(_leiste_oben_aus)
		ex.person.touch._layout()
		if ex.person.hund != null:
			ex.person.hund._sig = ""
	if h._hud != null:                                       # wie in bergtal_horror._build_hud
		h.hud_grund()
	if h.spiel._sag != null:
		h._anchor(h.spiel._sag, 0.5, 1.0, 0.5, 1.0, -320, -78, 320, -40)


func _leiste_weg() -> void:
	if _leiste != null and is_instance_valid(_leiste):
		_leiste.queue_free()
	_leiste = null
	_leiste_lbl = null
	_leiste_k = null


func pause_extras() -> Array:
	"""bergtal_horror._set_pause: dasselbe wie die Leiste – so erreicht es auch der Controller"""
	if not laeuft():
		return []
	return [[T.t("Hinweis"), "bulb", func():
		h._set_pause(false)
		hinweis(), false, "wege_hinweis"],
		[_direkt_text(), "flag", func():
		h._set_pause(false)
		direkt(), false, "wege_direkt"],
		[T.t("Zurück"), "back", func():
		h._set_pause(false)
		_abbruch(), false, "wege_zurueck"]]


func hinweis() -> void:
	"""ein Lichtpunkt (nur im Fenster): auf dem Weg vor einem, im Hospiz am nächsten Ziel"""
	if not laeuft():
		return
	if _punkt == null or not is_instance_valid(_punkt):
		_punkt = MeshInstance3D.new()
		var sp := SphereMesh.new()
		sp.radius = 0.09
		sp.height = 0.18
		_punkt.mesh = sp
		var bm := StandardMaterial3D.new()
		bm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		bm.albedo_color = Color(1.0, 0.85, 0.5)
		bm.emission_enabled = true
		bm.emission = Color(1.0, 0.8, 0.4)
		_punkt.material_override = bm
		_punkt.layers = h.HELPER_LAYER
		_punkt.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		h._root.add_child(_punkt)
		_knoten.append(_punkt)
	_punkt_an = true
	_punkt_tick()


func _punkt_tick() -> void:
	if not _punkt_an or _punkt == null or not is_instance_valid(_punkt):
		return
	var p := Vector3.ZERO
	if modus == "spur":
		p = _weg_punkt(minf(_weg_s(_wer()) + 5.0, _weg_laenge())) + Vector3(0, 0.9, 0)
	else:
		p = _haus * ([Vector3(-1.2, 1.5, 2.5), Vector3(-2.4, 1.5, 2.5), HAKEN + Vector3(0.4, 0.3, 0)][stufe] as Vector3)
	_punkt.global_position = _punkt.global_position.lerp(p, 0.15) if _punkt.global_position.distance_to(p) < 12.0 else p
	_punkt.scale = Vector3.ONE * (0.8 + 0.3 * sin(_now() * 4.0))


func direkt() -> void:
	"""der kurze Weg: gleich an der Hütte / am Haken"""
	if modus == "spur":
		var d: Vector3 = h._hut.global_position - tuer_welt()
		var ex = _ex()
		if ex.person.hund_steuert():
			_hund().umschalten(false)
		ex.person.place(tuer_welt())
		ex.person.figur.setzen(ex.person.figur.pos(), atan2(-d.x, -d.z))
		ex.person.regie.hinter_figur()
	elif modus == "hospiz":
		if _ex().person.hund_steuert():
			_hund().umschalten(false)
		_tuer_auf()
		_hinstellen(Vector3(-7.9, 0, 2.45), Vector3(-1, 0, 0))


func _tuer_auf() -> void:
	"""die Tür der Gaststube geht ganz auf, von selbst, und drinnen geht das Licht an"""
	_tuer_t = -1.0
	stufe = maxi(1, stufe)
	_leiste_text()
	_orte.hospiz_door("gaststube", -95.0, 1.8)
	if float(h.strength) >= 0.25:                            # unter 25 % kein Schreckmoment: still
		h._sound("creak", _haus * Vector3(-1.7, 1.2, 2.5), -16.0)


# =======================================================================================================================
# jedes Bild
# =======================================================================================================================
func _process(dt: float) -> void:
	if h == null or not an():
		return
	if h.running and h.spiel._geht():
		_anordnen.call_deferred()
	else:
		_ordnung_zurueck()
	if not h.running:
		return
	if _kasten_sicht and _kasten != null and is_instance_valid(_kasten):
		_kamera_kasten()
		if modus == "kasten" and _k_ebene != null and is_instance_valid(_k_ebene):
			_k_ebene.visible = not h.paused
			_kasten_text()
			_kasten_layout()
	if modus == "" or h.paused:
		if _leiste != null and is_instance_valid(_leiste):
			_leiste.visible = not h.paused and _leiste_da()
		return
	if _auf_t >= 0.0:
		_auf_t -= dt
		if _auf_t < 0.0:
			_auf_t = -1.0
			modus = ""
			h.raetsel._try("k2", code())
		return
	if modus == "haken" and _haken_t > 0.0:
		_haken_t -= dt
		if _haken_t <= 0.0:
			_haken_karte()
	if not laeuft():
		return
	if not h.spiel._geht():                                              # Esc, «Zum Lager», «Mover»: wieder die Karte
		_abbruch()
		return
	if _leiste != null and is_instance_valid(_leiste):
		_leiste.visible = _leiste_da()
		_leiste_t -= dt
		if _leiste_t <= 0.0:
			_leiste_t = 0.25
			_leiste_layout()
			_leiste_text()
	_punkt_tick()
	if modus == "spur":
		if _flach(_wer(), tuer_welt()) < TUER_R or _flach(_wer(), h._hut.global_position) < 3.6:
			_an_der_huette()
	else:
		if _tuer_t > 0.0:
			_tuer_t -= dt
			if _tuer_t <= 0.0:
				_tuer_auf()
		_tuer_kamera(dt)
		_hospiz_tick()


# =======================================================================================================================
# Hilfe von Blinki (horror_spiel.gd), Zustand, Test
# =======================================================================================================================
func lage() -> String:
	"""horror_spiel._lage_jetzt: "" = hier ist nichts (dann gilt die Karte des Rätsels)"""
	return "w_" + modus if modus in ["spur", "kasten", "hospiz"] else ""


func info() -> Dictionary:
	var o := {"modus": modus, "an": an(), "stufe": stufe, "code": code(), "wahl": wahl, "licht": _licht.keys(), "punkt": _punkt_an,
			"leiste": _leiste != null and is_instance_valid(_leiste) and _leiste.is_visible_in_tree()}
	if modus == "spur":
		o["m"] = snappedf(_flach(_wer(), tuer_welt()), 0.1)
		o["weg"] = snappedf(_weg_laenge(), 0.1)
	if modus in ["hospiz", "haken"] and h.spiel._geht():
		o["raum"] = raum()
		o["m"] = snappedf(_flach(_wer(), _haus * HAKEN), 0.1)
	return o


func command(d: Dictionary) -> Dictionary:
	match str(d.get("do", "w_info")):
		"w_weiter":
			direkt()
		"w_zurueck":
			if laeuft():
				_abbruch()
			elif modus == "kasten":
				kasten_karte()
		"w_hinein":
			if h.phase == "raetsel" and str(h.raetsel.active) == "k3" and h.raetsel.geloest("k3") and modus == "":
				hospiz_start()
		"w_hinweis":
			hinweis()
		"w_kasten":
			if modus != "kasten":
				return {"ok": false, "error": "no box"}
			var s := str(d.get("code", "")).left(4)
			for i in range(s.length()):
				stellen(i, int(s[i]))
			return {"ok": oeffnen(), "wege": info()}
	return {"ok": true, "wege": info()}
