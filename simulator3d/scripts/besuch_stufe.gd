extends RefCounted
## Nr. sim-61 (Besitzer 29.12.2026): «Wie viel los ist» – Ruhig · Normal · Belebt, ein Schalter direkt unter der Szene (Haken «besuch_stufe»).
## Eine Stufe ist nur eine Abkürzung für drei Werte, die es schon gibt: visit_rate, max_visitors und die Statisten «frei» (statisten.gd menge).
## Gespeichert wird keine Stufe, sie wird aus den drei Werten abgelesen: passt keine, zeigt der Schalter ehrlich «eigene Werte».
##   * NORMAL = genau die Werte ab Werk bis Sim 3.146.0
##   * Messungen, Testläufe, Geschichten und Spiele (main.busy_with), die Nacht im Zeitraffer und alles, was «Besuch von selbst»
##     abstellt (auch der Erkennungstest von aussen), rechnen mit NORMAL statt mit der Stufe: tempo(), hoechstens(), menge().
##     Eigene Werte gelten dort wie bisher. Darum: neue Stellen lesen diese drei Funktionen, nie main.visit_rate / main.max_visitors.
##   * In «Ruhig» zählt die Grenze auch für Gruppen: passt() vor dem Besuch, kuerzen() macht Herden kleiner.

const Quality := preload("res://scripts/quality.gd")
# [visit_rate, max_visitors, Statisten «frei»]. Ruhig: 0.75 × und «wenig» (nur 45 % der Leute kommen) zusammen = gut halb so viel Besuch
const STUFEN := {"ruhig": [0.75, 4, "wenig"], "normal": [1.0, 12, "normal"], "belebt": [1.5, 18, "belebt"]}
const WERK := "ruhig"
const EIGEN := "eigen"
const NAMEN := [["ruhig", "Ruhig"], ["normal", "Normal"], ["belebt", "Belebt"], [EIGEN, "eigene Werte"]]
const TITEL := "Wie viel los ist"
const TIPP := "«Ruhig»: höchstens 4 Besucher aufs Mal, gut halb so oft, wenige Leute im Hintergrund. «Normal»: wie früher. «Belebt»: mehr Besuch und mehr Leute. Testläufe, Geschichten und Spiele bleiben immer gleich."
# so viele Plätze braucht ein Besuch in «Ruhig» (ohne Eintrag 1); mehr als 4 = kommt dort nicht
const PLATZ := {"couple": 2, "dogwalk": 2, "horse_walk": 2, "homecoming": 2, "parcel": 2, "herd": 2, "group2": 2, "group3": 3, "group4": 4,
		"berg_auto": 2, "boar_group": 3, "cows": 3, "sheep_flock": 3, "m_familie": 3, "m_gespraech": 3, "m_sitzen": 3, "kids_tag": 4, "car_park": 4,
		"bbq": 6, "children": 2}
const KUERZBAR := ["herd", "boar_group", "cows", "sheep_flock", "m_familie", "m_gespraech", "berg_auto"]


static func _grenze(m) -> int:
	"""die gewählte Grenze (Lite senkt main.max_visitors nur vorübergehend, die Wahl steht dann in _perf_orig)"""
	return int(m._perf_orig.get("max_visitors", m.max_visitors))


static func _frei(m) -> String:
	return str(m.statisten.menge["frei"]) if m.statisten != null else str(STUFEN[WERK][2])


static func passende(m) -> String:
	"""die Stufe zu den drei Werten, sonst «eigen»"""
	for k in STUFEN:
		var s: Array = STUFEN[k]
		if is_equal_approx(float(m.visit_rate), float(s[0])) and _grenze(m) == int(s[1]) and _frei(m) == str(s[2]):
			return k
	return EIGEN


static func anzeige(m) -> String:
	"""was der Schalter zeigt: ohne Besuch von selbst ist es keine der drei Stufen (eine Messung stellt ihn nur vorübergehend ab)"""
	if not m.auto_visitors and m.busy_with() == "":
		return EIGEN
	return passende(m)


static func setzen(m, id: String) -> void:
	if not STUFEN.has(id):
		return                                                   # «eigene Werte» ist nur eine Anzeige
	var s: Array = STUFEN[id]
	m.visit_rate = float(s[0])
	if m._perf_orig.has("max_visitors"):
		m._perf_orig["max_visitors"] = int(s[1])
		m.max_visitors = mini(int(s[1]), Quality.VISITORS)
	else:
		m.max_visitors = int(s[1])
	if m.statisten != null:
		m.statisten.set_menge("frei", str(s[2]))
	if m.busy_with() == "":
		m.auto_visitors = true
	m.visit_preset = ""                                      # eine Vorlage gilt nicht mehr, auch nicht ihre eigenen Besucher
	m.preset_kinds = []
	m._settings_dirty = true


static func gilt(m) -> bool:
	"""gilt die Stufe gerade? Nicht beim Messen, in Geschichten, in Spielen und in der Nacht im Zeitraffer"""
	return m.auto_visitors and not (m.stories != null and m.stories.lapse) and m.busy_with() == ""


static func _wert(m, i: int, eigen):
	return eigen if passende(m) == EIGEN or gilt(m) else STUFEN["normal"][i]


static func tempo(m) -> float:
	return float(_wert(m, 0, m.visit_rate))


static func hoechstens(m) -> int:
	var n := int(_wert(m, 1, _grenze(m)))
	return mini(n, Quality.VISITORS) if m._perf_orig.has("max_visitors") else n


static func menge(m) -> String:
	return str(_wert(m, 2, _frei(m)))


static func _ruhig(m) -> bool:
	return passende(m) == "ruhig" and gilt(m)


static func da(m) -> int:
	"""so viele Besucher sind da; in «Ruhig» ohne die Tiere, die im Bergtal wohnen (Merker «bleibt»: sonst käme dort nie jemand)"""
	if not _ruhig(m):
		return m.visitors.get_child_count()
	return m.visitors.get_children().filter(func(v): return not v.has_meta("bleibt")).size()


static func passt(m, kind := "") -> bool:
	"""hat dieser Besuch in «Ruhig» noch Platz? (sonst immer ja, dort gelten nur die alten Prüfungen)"""
	return not _ruhig(m) or da(m) + int(PLATZ.get(kind, 1)) <= hoechstens(m)


static func kuerzen(m, kind: String, vorher: int) -> void:
	"""«Ruhig»: von einer Herde oder Gruppe, die eben gekommen ist, bleiben nur so viele, wie Platz haben"""
	if not kind in KUERZBAR or not _ruhig(m):
		return
	var alle: Array = m.visitors.get_children()
	while alle.size() > vorher + 1 and da(m) > hoechstens(m):
		var v: Node = alle.pop_back()
		m.visitors.remove_child(v)
		v.queue_free()
