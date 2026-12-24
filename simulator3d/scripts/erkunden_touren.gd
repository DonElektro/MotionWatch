extends Node
## «Frei erkunden», Tagestouren (E2, Freigabe des Besitzers 24.12.2026): vier Touren im Bergtal, gewählt im Menü «Rucksack».
## Der Kompass führt (gelber Pfeil, erkunden_sachen.gd zeichnet ihn), unterwegs liegen 2 bis 3 Funde aus dem Entdeckungsbuch
## (entdecken.gd). Freies Herumlaufen bleibt wie bisher: nichts sperrt, nichts drängt, die Tour lässt sich jederzeit beenden.
##   * WEGE: Punkte in Tal-Metern, auf der Landschaft gerechnet (werkzeuge/erkunden_touren_wege.gd) und in
##     werkzeuge/erkunden_touren_test.gd von der echten Figur abgelaufen. Ändert sich das Gelände: beides nochmals laufen lassen.
##   * Der Pfeil zeigt nicht Luftlinie zum Fund, sondern auf den Weg bis 20 m voraus (vor Kurven weniger); neben dem Weg: zurück zum Weg.
##   * Ein Fund zählt, sobald man dort ist (auch wenn er schon früher im Buch stand); neu entdeckt kommt er ins Buch.
##   * Geschaffte Touren bekommen einen Haken, gespeichert pro Spielstand (neben entdecken.json).
## Nur im ganzen Bergtal, nicht in der Geschichte (dort bleibt man bei der Gruppe). Sparsam: 4 Abfragen pro Sekunde, keine
## neuen Dinge in der Welt.
## Steuerbefehl {"action": "explore", "tour": id | ""} - Zustand in explore.state() unter «person» → «touren».

const T = preload("res://scripts/i18n.gd")
const UI = preload("res://scripts/ui_style.gd")
const SS = preload("res://scripts/spielstand.gd")

const VORAUS := 20.0                 # m: so weit voraus zeigt der Pfeil auf dem Weg
const DA := 9.0                      # m: so nah = beim Fund / am Ziel
# id, Name, Text, Halte: [Tal-Ort, Eintrag im Entdeckungsbuch ("" = nur das Ziel), Name]
const TOUREN := [
	["see", "Seerunde", "Rund um den Gumpisee und zurück zur Alp Tschuggen.",
		[[Vector2(-195, -588), "berg.ort.tuffwasserfall", "Der Tuffwasserfall"], [Vector2(107, -424), "berg.ort.felsturm", "Der Gumpizahn"],
			[Vector2(66, -4), "", "Alp Tschuggen"]]],
	["kapelle", "Kapellenweg", "Durch die Schlucht zum Gumpifall und weiter zur Kapelle St. Jodern.",
		[[Vector2(214, -334), "berg.ort.wasserfallhoehle", "Die Höhle hinter dem Gumpifall"], [Vector2(210, -693), "berg.ort.kapelle", "Kerzen in St. Jodern"]]],
	["gletscher", "Gletschertour", "Dem Tschuggenbach nach hinauf, über den Chalchstock bis zum Eis.",
		[[Vector2(256, 249), "berg.ort.gumpen", "Die Gumpen im Tschuggenbach"], [Vector2(441, 212), "berg.ort.chalchstock", "Auf dem Chalchstock"],
			[Vector2(641, 440), "berg.ort.gletschertor", "Das Gletschertor"]]],
	["pass", "Passwanderung", "Der Passweg zur Furgga: das alte Hospiz, die Aussicht und der Säumerweg.",
		[[Vector2(28, 794), "berg.ort.hospiz", "Im alten Hospiz"], [Vector2(-26, 846), "berg.aussicht.pass", "Passchanzle Furgga"],
			[Vector2(2, 897), "berg.ort.saeumerweg", "Der alte Säumerweg"]]]]

# der Weg jeder Tour (Tal-Meter), gerechnet mit werkzeuge/erkunden_touren_wege.gd
const WEGE := {
	"see": [Vector2(66, -4), Vector2(48, -20), Vector2(30, -44), Vector2(28, -52), Vector2(18, -56), Vector2(18, -60), Vector2(-6, -76),
		Vector2(-30, -88), Vector2(-54, -100), Vector2(-72, -122), Vector2(-90, -146), Vector2(-106, -170), Vector2(-122, -194), Vector2(-140, -218),
		Vector2(-154, -242), Vector2(-166, -266), Vector2(-178, -290), Vector2(-190, -314), Vector2(-198, -338), Vector2(-196, -358), Vector2(-196, -360),
		Vector2(-200, -360), Vector2(-200, -384), Vector2(-202, -408), Vector2(-190, -432), Vector2(-166, -456), Vector2(-142, -474), Vector2(-128, -496),
		Vector2(-146, -520), Vector2(-162, -544), Vector2(-180, -568), Vector2(-195, -588), Vector2(-178, -568), Vector2(-158, -544), Vector2(-140, -520),
		Vector2(-122, -496), Vector2(-98, -488), Vector2(-74, -484), Vector2(-50, -482), Vector2(-26, -478), Vector2(-2, -474), Vector2(22, -454),
		Vector2(44, -430), Vector2(62, -406), Vector2(86, -400), Vector2(110, -400), Vector2(112, -398), Vector2(118, -398), Vector2(118, -420),
		Vector2(112, -426), Vector2(106, -424), Vector2(112, -426), Vector2(116, -422), Vector2(118, -400), Vector2(118, -398), Vector2(114, -398),
		Vector2(114, -394), Vector2(90, -370), Vector2(86, -346), Vector2(92, -322), Vector2(96, -298), Vector2(102, -274), Vector2(108, -250),
		Vector2(94, -226), Vector2(70, -202), Vector2(46, -178), Vector2(42, -154), Vector2(46, -148), Vector2(46, -132), Vector2(54, -116),
		Vector2(60, -92), Vector2(68, -76), Vector2(66, -74), Vector2(70, -70), Vector2(68, -68), Vector2(70, -66), Vector2(66, -62),
		Vector2(68, -56), Vector2(66, -32), Vector2(64, -8), Vector2(66, -4)],
	"kapelle": [Vector2(66, -4), Vector2(64, -28), Vector2(68, -52), Vector2(72, -64), Vector2(70, -66), Vector2(72, -68), Vector2(70, -70),
		Vector2(72, -72), Vector2(68, -78), Vector2(62, -102), Vector2(58, -106), Vector2(52, -130), Vector2(46, -142), Vector2(50, -166),
		Vector2(74, -190), Vector2(98, -214), Vector2(122, -238), Vector2(142, -262), Vector2(166, -286), Vector2(190, -310), Vector2(214, -334),
		Vector2(214, -359), Vector2(214, -383), Vector2(214, -407), Vector2(214, -431), Vector2(214, -455), Vector2(214, -479), Vector2(214, -503),
		Vector2(214, -527), Vector2(214, -551), Vector2(214, -575), Vector2(214, -599), Vector2(214, -623), Vector2(214, -647), Vector2(214, -671),
		Vector2(210, -693)],
	"gletscher": [Vector2(66, -4), Vector2(70, 20), Vector2(80, 44), Vector2(86, 64), Vector2(92, 70), Vector2(102, 94), Vector2(112, 118),
		Vector2(122, 134), Vector2(146, 134), Vector2(170, 136), Vector2(194, 152), Vector2(218, 172), Vector2(242, 190), Vector2(254, 210),
		Vector2(254, 234), Vector2(256, 248), Vector2(260, 249), Vector2(262, 251), Vector2(264, 249), Vector2(268, 249), Vector2(268, 245),
		Vector2(276, 241), Vector2(300, 223), Vector2(324, 235), Vector2(348, 249), Vector2(372, 263), Vector2(396, 273), Vector2(420, 281),
		Vector2(444, 289), Vector2(448, 291), Vector2(450, 293), Vector2(452, 297), Vector2(462, 299), Vector2(486, 285), Vector2(491, 260),
		Vector2(499, 236), Vector2(507, 228), Vector2(509, 220), Vector2(485, 202), Vector2(463, 184), Vector2(447, 188), Vector2(449, 190),
		Vector2(445, 190), Vector2(447, 192), Vector2(445, 192), Vector2(447, 194), Vector2(443, 194), Vector2(445, 196), Vector2(443, 196),
		Vector2(445, 198), Vector2(441, 198), Vector2(443, 200), Vector2(443, 204), Vector2(439, 212), Vector2(441, 212), Vector2(439, 208),
		Vector2(443, 204), Vector2(443, 200), Vector2(441, 198), Vector2(445, 198), Vector2(443, 196), Vector2(445, 196), Vector2(443, 194),
		Vector2(449, 192), Vector2(447, 190), Vector2(459, 186), Vector2(461, 186), Vector2(461, 184), Vector2(469, 188), Vector2(493, 208),
		Vector2(509, 220), Vector2(507, 228), Vector2(497, 252), Vector2(487, 276), Vector2(485, 284), Vector2(478, 305), Vector2(484, 311),
		Vector2(486, 311), Vector2(500, 327), Vector2(524, 351), Vector2(548, 373), Vector2(572, 389), Vector2(596, 395), Vector2(620, 413),
		Vector2(630, 417), Vector2(640, 437), Vector2(640, 439)],
	"pass": [Vector2(66, -4), Vector2(66, 20), Vector2(78, 44), Vector2(86, 64), Vector2(90, 68), Vector2(96, 92), Vector2(106, 116),
		Vector2(110, 140), Vector2(112, 164), Vector2(112, 188), Vector2(116, 200), Vector2(116, 224), Vector2(118, 248), Vector2(118, 272),
		Vector2(116, 296), Vector2(110, 320), Vector2(106, 344), Vector2(102, 368), Vector2(98, 392), Vector2(92, 416), Vector2(88, 440),
		Vector2(82, 464), Vector2(78, 488), Vector2(72, 512), Vector2(68, 536), Vector2(62, 560), Vector2(58, 584), Vector2(56, 608),
		Vector2(52, 632), Vector2(48, 656), Vector2(44, 680), Vector2(42, 704), Vector2(38, 720), Vector2(26, 730), Vector2(36, 734),
		Vector2(34, 736), Vector2(36, 738), Vector2(34, 744), Vector2(34, 768), Vector2(28, 792), Vector2(28, 794), Vector2(24, 802),
		Vector2(14, 808), Vector2(-10, 830), Vector2(-26, 846), Vector2(-24, 870), Vector2(0, 894), Vector2(2, 896)]}

var person                           # explore_person.gd
var main
var aktiv := ""                      # id der laufenden Tour
var da := []                         # welche Halte schon erreicht sind (bool)
var fertig: Array = []               # geschaffte Touren (ids)
var _s := 0.0                        # m auf dem Weg (vom Start)
var _pfeil = null                    # Vector3 (Welt): dorthin zeigt der Kompass
var _rest := 0.0                     # m bis zum nächsten Halt, dem Weg entlang
var _neben := 0.0                    # m neben dem Weg
var _t := 0.0
var _datei := ""


func _pfad() -> String:
	return SS.path_ent().get_base_dir().path_join("erkunden_touren.json")


func _laden() -> void:
	var f := _pfad()
	if f == _datei:
		return
	_datei = f                                                # (another place of the Spielstand: its own ticks)
	fertig = []
	if FileAccess.file_exists(f):
		var d = JSON.parse_string(FileAccess.get_file_as_string(f))
		if d is Dictionary and d.get("fertig") is Array:
			fertig = d["fertig"]


func _speichern() -> void:
	DirAccess.make_dir_recursive_absolute(_datei.get_base_dir())
	var f := FileAccess.open(_datei, FileAccess.WRITE)
	if f != null:
		f.store_string(JSON.stringify({"v": 1, "fertig": fertig}))
		f.close()


static func tour(id: String) -> Array:
	for e in TOUREN:
		if str(e[0]) == id:
			return e
	return []


static func laenge(w: Array) -> float:
	var L := 0.0
	for i in range(w.size() - 1):
		L += (w[i] as Vector2).distance_to(w[i + 1])
	return L


static func funde(e: Array) -> int:
	return (e[3] as Array).filter(func(h): return str(h[1]) != "").size()


static func halt_s(id: String) -> Array:
	"""m from the start to every stop, along the way (in order: a way may pass the same place twice)"""
	var w: Array = WEGE[id]
	var out := []
	var i0 := 0
	for h in tour(id)[3]:
		var best := i0
		var letzter: bool = out.size() == (tour(id)[3] as Array).size() - 1
		if letzter:
			best = w.size() - 1
		else:
			for i in range(i0, w.size()):
				if (w[i] as Vector2).distance_to(h[0]) < (w[best] as Vector2).distance_to(h[0]):
					best = i
		out.append(laenge(w.slice(0, best + 1)))
		i0 = best
	return out


static func punkt(id: String, s: float) -> Vector2:
	"""the point s metres along the way"""
	var w: Array = WEGE[id]
	for i in range(w.size() - 1):
		var L := (w[i] as Vector2).distance_to(w[i + 1])
		if s <= L and L > 0.0:
			return (w[i] as Vector2).lerp(w[i + 1], maxf(0.0, s) / L)
		s -= L
	return w[-1]


static func naechster(id: String, q: Vector2, von: float, bis: float) -> Array:
	"""[metres along the way, distance]: the point of the way nearest to q, between von and bis"""
	var w: Array = WEGE[id]
	var s := 0.0
	var best := [von, INF]
	for i in range(w.size() - 1):
		var a: Vector2 = w[i]
		var c: Vector2 = w[i + 1]
		var L := a.distance_to(c)
		if s + L >= von and s <= bis and L > 0.0:
			var t := clampf((q - a).dot(c - a) / (L * L), 0.0, 1.0)
			var sp := clampf(s + t * L, von, bis)
			var d := a.lerp(c, clampf((sp - s) / L, 0.0, 1.0)).distance_to(q)
			if d < float(best[1]):
				best = [sp, d]
		s += L
	return best


func _bt():
	"""the whole Bergtal, or null (another scene, one of the small places in it)"""
	if main == null or str(main.scene) != "bergtal" or main.scenes == null:
		return null
	var b = main.scenes.data.get("bergtal", null)
	if b == null or b.get("tal") == null or str(b.get("place")) != "":
		return null
	return b


func warum_nicht() -> String:
	"""'' = the day tours are possible here, else why not (menu «Rucksack»)"""
	if _bt() == null:
		return T.t("Tagestouren gibt es nur im Bergtal")
	if person.story() != null:
		return T.t("Nicht während der Geschichte")
	if person.sachen == null or not person.sachen.hat("kompass"):
		return T.t("Dafür braucht es den Kompass im Rucksack")
	return ""


func starten(id: String) -> bool:
	if tour(id).is_empty() or not WEGE.has(id) or warum_nicht() != "":
		return false
	aktiv = id
	da = (tour(id)[3] as Array).map(func(_h): return false)
	_s = -1.0
	_t = 0.0
	_ort_tick()
	person.sachen.sag(T.t("Tour «%s» – folge dem gelben Pfeil im Kompass") % T.t(str(tour(id)[1])), 4.0)
	return true


func beenden(melden := true) -> void:
	if aktiv != "" and melden and person.sachen != null:
		person.sachen.sag(T.t("Tour beendet"), 2.0)
	aktiv = ""
	da = []
	_pfeil = null


func halt() -> int:
	"""the next stop not reached yet; -1 = none"""
	return da.find(false)


func _ort_tick() -> void:
	var b = _bt()
	if b == null or person.story() != null:
		beenden(false)                                           # another world: the tour is over
		return
	var wp: Vector3 = person.hund_pos() if person.hund_steuert() else person.figur.pos()
	var v: Vector3 = b.V(wp)
	var q := Vector2(v.x, v.z)
	var H: Array = tour(aktiv)[3]
	var k := halt()
	if k < 0:
		return
	if q.distance_to(H[k][0]) < DA:
		_erreicht(k)
		if aktiv == "":
			return
		k = halt()
	var hs := halt_s(aktiv)
	var von: float = 0.0 if k == 0 else float(hs[k - 1])
	var bis: float = float(hs[k])
	var n := [0.0, INF]
	if _s >= von:                                              # stays on its stretch (hairpins, there and back)
		n = naechster(aktiv, q, maxf(von, _s - 30.0), minf(bis, _s + 60.0))
	if float(n[1]) > 25.0:
		n = naechster(aktiv, q, von, bis)                        # far away or just started: anywhere up to the next stop
	_s = float(n[0])
	_neben = float(n[1])
	_rest = bis - _s + _neben
	var z := punkt(aktiv, _voraus(q, _s, bis) if _neben < 12.0 else _s)
	_pfeil = b.WG(z.x, z.y)


func _voraus(q: Vector2, s: float, bis: float) -> float:
	"""how far along the way the arrow points: at most VORAUS, less at a bend (the straight line there would cut the corner,
	through a tree or a wall beside the way)"""
	for d in [VORAUS, 14.0, 9.0, 6.0]:
		var e := minf(bis, s + float(d))
		var z := punkt(aktiv, e)
		var gut := true
		var x := s + 2.0
		while x < e:
			var w := punkt(aktiv, x)
			if Geometry2D.get_closest_point_to_segment(w, q, z).distance_to(w) > 1.2:
				gut = false
				break
			x += 2.0
		if gut:
			return e
	return minf(bis, s + 4.0)


func _erreicht(k: int) -> void:
	var e := tour(aktiv)
	var h: Array = e[3][k]
	da[k] = true
	var id := str(h[1])
	var ed = main.get("entdecken")
	var txt := ""
	if id != "":
		var nr := (e[3] as Array).slice(0, k + 1).filter(func(x): return str(x[1]) != "").size()
		txt = T.t("Fund %d von %d: %s") % [nr, funde(e), T.t(str(h[2]))]
		if ed != null and not ed.is_found(id):
			ed.mark_found(id, "tour")                             # (its message with the picture comes from entdecken.gd)
	if halt() >= 0:
		if txt != "":
			person.sachen.sag(txt, 4.0)
		return
	_laden()
	if not aktiv in fertig:
		fertig.append(aktiv)
		_speichern()
	person.sachen.sag((txt + "\n" if txt != "" else "") + T.t("Tour geschafft: %s") % T.t(str(e[1])), 6.0)
	beenden(false)


func _process(dt: float) -> void:
	if aktiv == "" or person == null or not person.ok() or not bool(person.active) or not bool(person.ex.on):
		return
	_t -= dt
	if _t <= 0.0:
		_t = 0.25
		_ort_tick()


# ---- for the compass (erkunden_sachen.gd) -----------------------------------------------------------------------------------
func kompass_ziel():
	return _pfeil if aktiv != "" else null


func zeile() -> String:
	"""the line below the compass: «Seerunde · Fund 2 / 3 · 420 m»"""
	if aktiv == "" or halt() < 0:
		return ""
	var e := tour(aktiv)
	var k := halt()
	var ziel := T.t("Ziel")
	if str(e[3][k][1]) != "":
		ziel = T.t("Fund") + " %d / %d" % [(e[3] as Array).slice(0, k + 1).filter(func(x): return str(x[1]) != "").size(), funde(e)]
	return "%s · %s · %d m" % [T.t(str(e[1])), ziel, int(round(_rest / 10.0) * 10.0)]


# ---- the page «Tagestouren» in the menu «Rucksack» ------------------------------------------------------------------------------
func hoehenmeter(id: String) -> int:
	var b = _bt()
	if b == null:
		return 0
	var L := laenge(WEGE[id])
	var up := 0.0
	var alt := INF
	var s := 0.0
	while s <= L:                                               # every 10 m, small bumps do not count
		var q := punkt(id, s)
		var w: Vector3 = b.WG(q.x, q.y)
		var h: float = main.ground_y(w.x, w.z)
		if alt < INF and h > alt:
			up += h - alt
		alt = h
		s += 10.0
	return int(round(up / 10.0) * 10.0)


func seite_bauen(box: VBoxContainer) -> void:
	_laden()
	var kopf := HBoxContainer.new()
	box.add_child(kopf)
	var zur := Button.new()
	zur.text = "‹"
	zur.name = "zurueck"
	zur.tooltip_text = T.t("Zurück")
	zur.focus_mode = Control.FOCUS_NONE
	zur.custom_minimum_size = Vector2(44, 40)
	zur.pressed.connect(func():
		person.sachen.seite = ""
		person.sachen._wahl = "touren"
		person.sachen._menu_bauen())
	kopf.add_child(zur)
	var ti := Label.new()
	ti.text = T.t("Tagestouren")
	ti.add_theme_font_override("font", UI.heading_font())
	ti.add_theme_font_size_override("font_size", 16)
	ti.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	kopf.add_child(ti)
	var zu := Button.new()
	zu.text = "✕"
	zu.name = "zu"
	zu.tooltip_text = T.t("Schliessen")
	zu.focus_mode = Control.FOCUS_NONE
	zu.custom_minimum_size = Vector2(44, 40)
	zu.pressed.connect(func(): person.sachen.menu(false))
	kopf.add_child(zu)
	for e in TOUREN:
		var id := str(e[0])
		var b := Button.new()
		b.name = "tour_" + id
		b.focus_mode = Control.FOCUS_NONE
		b.alignment = HORIZONTAL_ALIGNMENT_LEFT
		b.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		b.custom_minimum_size = Vector2(170, 48)
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.text = "%s%s%s\n%s" % ["✓ " if id in fertig else "", T.t(str(e[1])), " · " + T.t("läuft") if id == aktiv else "",
				T.t("%.1f km · %d m hinauf · %d Funde") % [laenge(WEGE[id]) / 1000.0, hoehenmeter(id), funde(e)]]
		b.tooltip_text = T.t(str(e[2]))
		b.pressed.connect(func():
			if starten(id):
				person.sachen.menu(false))
		box.add_child(b)
		box.add_child(UI.small(T.t(str(e[2])), UI.MUT))
	if aktiv != "":
		var en := Button.new()
		en.name = "tour_ende"
		en.text = T.t("Tour beenden")
		en.focus_mode = Control.FOCUS_NONE
		en.custom_minimum_size = Vector2(170, 44)
		en.pressed.connect(func():
			beenden()
			person.sachen.menu(false))
		box.add_child(en)


func info() -> Dictionary:
	return {"aktiv": aktiv, "da": da.duplicate(), "fertig": fertig.duplicate(), "zeile": zeile(), "rest": snappedf(_rest, 0.1),
			"neben": snappedf(_neben, 0.1) if _neben < INF else -1.0, "warum_nicht": warum_nicht() if person != null and person.ok() else ""}
