extends RefCounted
## Fortschritt von «Die Karte des Grossvaters» im neuen Modus (8 Kapitel, kit_abenteuer.gd) – Spielprüfung 22.12.2026, Fund P1:
## bisher wurde nur der Held und der Rucksack gemerkt; die Geschichten-Karte zeigte «0 %», «Weiterspielen» startete den alten
## Ablauf, das Abzeichen «Beide Geschichten geschafft» war mit den 6 Kapiteln nicht erreichbar.
##   * Gemerkt wird pro Spielstand-Platz (spielstand.gd, 1–3) in user://spielstand.json unter «k_stand» (Liste mit 3 Einträgen):
##       {"fertig": [1, 2], "abzeichen": {"1": [...]}, "funde": {"1": [...]},
##        "lauf": {"kapitel": 3, "szene": "s04_floss", "erledigt": [...], "funde": [...], "merker": [...], "abzeichen": [...], "nass": 0}}
##     «lauf» = wo man gerade ist: beim Start jedes Abschnitts (Szene mit eigenem Startpunkt) mit dem, was bis dahin erledigt /
##     gefunden / gemerkt war. Am Ende eines Kapitels kommt es in «fertig», «lauf» zeigt auf den Anfang des nächsten.
##   * «Weiterspielen» (Geschichten-Karte, Kapitelwähler): das Kapitel startet am ANFANG dieses Abschnitts (wie der Sprung zu
##     einer Szene), mit den gemerkten Funden / Abzeichen; Tageszeit, Wetter, Tor und Ofen aus den Filmen davor werden nachgeholt.
##     Nicht gemerkt wird der einzelne Schritt mitten im Abschnitt (Rätsel-Zustände der Kapitel wären sonst halb da).
##   * Fundbuch (24.12.2026, kit_fundbuch.gd): «funde» eines Kapitels wächst schon beim Finden (funde_merken), nicht erst am Ende;
##     es wird nie weniger, auch wenn man ein Kapitel nochmals spielt. Alte Spielstände haben dasselbe Feld und gehen weiter.
##   * Alte Spielstände: fehlt «k_stand» (oder ist es kaputt), gilt «nichts gespielt» – der alte Ablauf (bergtal_abenteuer.gd,
##     eigene Dateien) wird nicht angefasst und bleibt auf der Karte, solange im neuen Modus nichts begonnen ist.
##   * Tests / Kapitel-Sprung des Entwicklers (Engine-Meta «dev_test») und «figur_test» speichern nichts.
## Test: werkzeuge/kit_stand_test.gd.

const SS = preload("res://scripts/spielstand.gd")
const T = preload("res://scripts/i18n.gd")
const KEY := "k_stand"
const KAPITEL := [1, 2, 3, 4, 5, 6, 7, 8]       # (= kit_abenteuer.gd KAPITEL_FERTIG; kit_stand_test.gd vergleicht)
const KARTE_BIS := 6                         # so weit reicht die Karte des Grossvaters: das Abzeichen «Beide Geschichten geschafft» (3.127.0:
                                             # neue Kapitel nehmen es niemandem wieder weg)


static func _leer() -> Dictionary:
	return {"fertig": [], "abzeichen": {}, "funde": {}, "lauf": {}}


static func _alle() -> Array:
	var a = SS.setting(KEY, [])
	var out: Array = []
	for i in range(SS.N):
		var d = a[i] if a is Array and i < (a as Array).size() else null
		out.append(_sauber(d))
	return out


static func _sauber(d) -> Dictionary:
	"""one place as it must look (JSON brings floats, an old or broken entry brings anything)"""
	var o := _leer()
	if not (d is Dictionary):
		return o
	if d.get("fertig") is Array:
		for k in d["fertig"]:
			if int(k) in KAPITEL and not int(k) in o["fertig"]:
				(o["fertig"] as Array).append(int(k))
		(o["fertig"] as Array).sort()
	for key in ["abzeichen", "funde"]:
		if d.get(key) is Dictionary:
			for k in d[key]:
				if d[key][k] is Array:
					o[key][str(int(str(k)))] = (d[key][k] as Array).map(func(x): return str(x))
	var l = d.get("lauf")
	if l is Dictionary and int(l.get("kapitel", 0)) in KAPITEL:
		var lo := {"kapitel": int(l["kapitel"]), "szene": str(l.get("szene", "")), "nass": int(l.get("nass", 0))}
		for key in ["erledigt", "funde", "merker", "abzeichen"]:
			lo[key] = (l[key] as Array).map(func(x): return str(x)) if l.get(key) is Array else []
		o["lauf"] = lo
	# the last chapter of then was done, a new one came with an update (3.127.0: Kapitel 7): «Weiterspielen» goes on there
	if (o["lauf"] as Dictionary).is_empty() and not (o["fertig"] as Array).is_empty():
		for k in KAPITEL:
			if int(k) > int((o["fertig"] as Array).max()):
				o["lauf"] = {"kapitel": int(k), "szene": "", "erledigt": [], "funde": [], "merker": [], "abzeichen": [], "nass": 0}
				break
	return o


static func stand(n := -1) -> Dictionary:
	"""the state of the place n (the active one without n)"""
	n = SS.slot() if n < 1 else clampi(n, 1, SS.N)
	return _alle()[n - 1]


static func _schreiben(d: Dictionary, n := -1) -> void:
	n = SS.slot() if n < 1 else clampi(n, 1, SS.N)
	var a := _alle()
	a[n - 1] = d
	SS.set_setting(KEY, a)


static func loeschen(n := -1) -> void:
	_schreiben(_leer(), n)


static func _still(kit) -> bool:
	"""nothing is saved: tests of the figure, the developer's chapter jump, a start that says so"""
	return kit == null or Engine.has_meta("dev_test") or bool(kit.test_frei) or not bool(kit.stand_merken) or int(kit.szene_i) < 0


# ---- what the game reports ---------------------------------------------------------------------------------------------------
static func szene_merken(kit) -> void:
	"""the start of a scene: this is where «Weiterspielen» comes back to (only scenes with a start point of their own)"""
	if _still(kit):
		return
	var sz: Dictionary = kit.daten.SZENEN[kit.szene_i]
	if int(kit.szene_i) > 0 and not (sz.get("start") is Array and (sz["start"] as Array).size() >= 2):
		return
	var d := stand()
	d["lauf"] = {"kapitel": int(kit.kapitel), "szene": str(sz["id"]) if int(kit.szene_i) > 0 else "",
			"erledigt": kit.erledigt.keys(), "funde": kit.funde.keys(), "merker": kit.merker.keys(),
			"abzeichen": kit.abzeichen.keys(), "nass": int(kit.figur.nass) if kit.figur != null else 0}
	_schreiben(d)


static func kapitel_fertig(kit) -> void:
	"""the end card of a chapter: done; its badges and finds are kept; «lauf» = the start of the next chapter (or nothing)"""
	if _still(kit):
		return
	var d := stand()
	var k := int(kit.kapitel)
	if not k in d["fertig"]:
		(d["fertig"] as Array).append(k)
		(d["fertig"] as Array).sort()
	for paar in [["abzeichen", kit.abzeichen], ["funde", kit.funde]]:
		var alt: Array = d[paar[0]].get(str(k), [])
		for id in (paar[1] as Dictionary).keys():
			if not str(id) in alt:
				alt.append(str(id))
		d[paar[0]][str(k)] = alt
	var nx := -1
	for kk in KAPITEL:
		if int(kk) > k:
			nx = int(kk)
			break
	d["lauf"] = {"kapitel": nx, "szene": "", "erledigt": [], "funde": [], "merker": [], "abzeichen": [], "nass": 0} if nx > 0 else {}
	_schreiben(d)


static func funde_merken(kit) -> void:
	"""a find goes into the book at once (kit_hud.gd, only when there is a new one)"""
	if _still(kit) or not int(kit.kapitel) in KAPITEL or (kit.funde as Dictionary).is_empty():
		return
	var d := stand()
	var k := str(int(kit.kapitel))
	var alt: Array = d["funde"].get(k, [])
	var n := alt.size()
	for id in (kit.funde as Dictionary).keys():
		if not str(id) in alt:
			alt.append(str(id))
	if alt.size() > n:
		d["funde"][k] = alt
		_schreiben(d)


static func alle_funde(kit = null) -> Dictionary:
	"""{"3": [ids], …}: everything found on this place - kept, in the running chapter and just now"""
	var d := stand()
	var o: Dictionary = (d["funde"] as Dictionary).duplicate(true)
	var mehr: Array = []
	if not (d["lauf"] as Dictionary).is_empty():
		mehr.append([str(int(d["lauf"]["kapitel"])), d["lauf"]["funde"]])
	if kit != null:
		mehr.append([str(int(kit.kapitel)), (kit.funde as Dictionary).keys()])
	for e in mehr:
		var L: Array = o.get(e[0], [])
		for id in e[1]:
			if not str(id) in L:
				L.append(str(id))
		if not L.is_empty():
			o[e[0]] = L
	return o


# ---- what the menus ask ------------------------------------------------------------------------------------------------------
static func begonnen(n := -1) -> bool:
	var d := stand(n)
	return not (d["fertig"] as Array).is_empty() or not (d["lauf"] as Dictionary).is_empty()


static func alle_fertig(n := -1) -> bool:
	var f: Array = stand(n)["fertig"]
	for k in KAPITEL:
		if not int(k) in f:
			return false
	return true


static func karte_geschafft(n := -1) -> bool:
	"""the badge «Beide Geschichten geschafft»: chapters 1 to KARTE_BIS (alle_fertig = every chapter there is)"""
	var f: Array = stand(n)["fertig"]
	for k in KAPITEL:
		if int(k) <= KARTE_BIS and not int(k) in f:
			return false
	return true


static func weiter_optionen(n := -1) -> Dictionary:
	"""what «Weiterspielen» starts: {kapitel, szene, weiter} for kit_abenteuer.grossvater() - {} when there is nothing to go on with"""
	var l: Dictionary = stand(n)["lauf"]
	if l.is_empty():
		return {}
	return {"kapitel": int(l["kapitel"]), "szene": str(l["szene"]), "weiter": true}


static func _szenen_teil(l: Dictionary) -> float:
	"""how far into its chapter the running scene is (0 … <1)"""
	var pfad := "res://scripts/kit_k%d_daten.gd" % int(l.get("kapitel", 0))
	if str(l.get("szene", "")) == "" or not ResourceLoader.exists(pfad):
		return 0.0
	var S: Array = load(pfad).get_script_constant_map().get("SZENEN", [])
	for i in range(S.size()):
		if str(S[i]["id"]) == str(l["szene"]):
			return float(i) / float(maxi(1, S.size()))
	return 0.0


static func fortschritt(n := -1) -> Dictionary:
	"""Geschichten-Karte: {pct, where, started, done} - every finished chapter counts the same, the running one counts by its scenes"""
	var d := stand(n)
	var f: Array = d["fertig"]
	var l: Dictionary = d["lauf"]
	if alle_fertig(n):
		return {"pct": 100, "where": T.t("Geschafft"), "started": true, "done": true}
	var teil := float(f.size())
	if not l.is_empty() and not int(l["kapitel"]) in f:
		teil += _szenen_teil(l)
	var wo := ""
	if not l.is_empty():
		wo = T.t("Kapitel %d") % int(l["kapitel"])
	elif not f.is_empty():
		wo = T.t("Kapitel %d") % int(f[f.size() - 1])
	return {"pct": clampi(int(round(100.0 * teil / float(KAPITEL.size()))), 0, 99), "where": wo, "started": begonnen(n), "done": false}


# ---- «Weiterspielen»: the state of the scene's start back into the running chapter ---------------------------------------------
const FILM_ZUSTAND := ["zeit", "wetter", "tor_auf", "ofen"]     # film keys that change the world for good (replayed from the scenes before)


static func laden_in(kit, szene_n: int) -> void:
	"""kit_abenteuer.start() with «weiter», before the scene starts: what was done / found / noted up to this scene, and the
	lasting changes of the films before it (time of day, weather, the opened gate, the stove)"""
	var l: Dictionary = stand()["lauf"]
	if l.is_empty() or int(l["kapitel"]) != int(kit.kapitel):
		return
	for id in l["erledigt"]:
		kit.erledigt[id] = true
		kit.par.erledigt[id] = true
	for id in l["funde"]:
		kit.funde[id] = true
		if kit.par.dinge.has(id):
			kit.par.fund_weg(id)
			if kit.par.dinge[id]["node"] != null:
				(kit.par.dinge[id]["node"] as Node).set_meta("genommen", true)
	for id in l["merker"]:
		kit.merker[id] = true
	for id in l["abzeichen"]:
		kit.abzeichen[id] = true
	if kit.figur != null:
		kit.figur.nass = int(l["nass"])
	for i in range(mini(szene_n, kit.daten.SZENEN.size())):
		for st in kit.daten.SZENEN[i]["schritte"]:
			if not (st as Dictionary).has("film"):
				continue
			for e in st["film"]:
				if str((e as Dictionary).get("k", "")) in FILM_ZUSTAND:
					kit.regie._eintrag(e, true)
