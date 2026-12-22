extends SceneTree
## Kameraführung der Spielfigur in «Die Karte des Grossvaters» (Besitzer 22.12.2026, Paket C: «Kein Springen an der Tür, kein
## Flackern an Wänden, mehr Abstand in engen Räumen»). Mit der echten Welt und der echten Figur, ohne Bild:
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/spiel_kamera_test.gd" -- --no-update --no-tour
##       [--kap=1,2,3,5,6] [--messen=DATEI.json] [--spur=DATEI.jsonl]
## Die Figur läuft an den Stellen der Spielprüfung vom 22.12.2026 feste Wege ab (Hüttentür Kapitel 1, Riegelwand Kapitel 2,
## Seeblock Kapitel 3, Kristallkluft Kapitel 5, Kammer / Vorhang Kapitel 6) und zum Vergleich über eine offene Strecke und durch
## den Wald; dazu Wechsel Figur ⇄ Maggie und Kamera von Hand (rechter Stick). Gemessen wird pro Bild:
##   * Sprung der Kamera (m, ohne die Bewegung der Figur) und Drehung (Grad) – auf 30 Bilder/s gerechnet
##   * Figur verdeckt (Boden / Fels / Hindernis zwischen Kamera und Kopf), Figur nicht im Bild
##   * Kamera in Geometrie (im Boden, in einem Felsbrocken, in einem Hindernis unter dessen Höhe, über der Decke)
##   * Abstand Kamera–Kopf (Anteil unter 1.4 m), Richtungswechsel der Kamera pro Sekunde (Flackern), Verzug des Blickpunkts
## Ohne --messen gelten die Grenzwerte (GRENZEN, je Stelle überschreibbar). Vor dem Umbau (Sim 3.118.1) war der Test rot:
## Hüttentür Sprung 4.0 m / 77°, Kristallkluft 4.4 m / 88°, Riegelwand rundum 1.3 m / 50° (Zahlen: UEBERGABE.md).
## Ende: «Spiel-Kamera-Test OK» oder «SCRIPT ERROR: Spiel-Kamera-Test: …» (Exit-Code 0 / 1).

const BILD := 1.0 / 30.0
# limits for every station (a station may set its own): jumps per picture at 30 pictures/s
const GRENZEN := {"sprung_m": 0.6, "dreh_grad": 9.0, "geometrie": 0, "verdeckt_anteil": 0.02, "nicht_im_bild_anteil": 0.02,
		"wechsel_pro_s": 1.5}

# s / q of the chapter (Kapitel 6: valley x / z). «start»: [] = the start of the scene
const STATIONEN := [
	{"id": "k1_huettentuer", "kap": 1, "szene": "s02_ofen", "start": [-6.6, -2.2],
		"weg": [[-3.0, -2.0], [-1.0, 0.0], [1.4, 1.8], [-1.0, 0.0], [-2.7, -2.0], [-6.6, -2.2], [-9.0, -1.0]],
		"orte": [[-3.6, -2.0], [-2.6, -1.9], [-4.1, -0.6], [1.9, 2.4]],
		"grenzen": {"sprung_m": 1.0, "dreh_grad": 12.0, "nah_anteil": 0.12},
		# (standing in the frame of the door with the camera put sideways: there is no room - it only must not jump)
		"grenzen_rundum": {"nah_anteil": 0.42, "geometrie": 75, "nicht_im_bild_anteil": 0.22}},
	{"id": "k1_dachboden", "kap": 1, "szene": "s03_dachboden", "ebene": true, "start": [0.9, 1.6],
		"weg": [[1.1, -1.2], [0.3, -3.1], [2.4, -0.8], [-1.3, 0.8], [0.9, 1.6]],
		"orte": [[0.9, 1.6], [2.4, 0.0], [0.3, -3.2]], "punkte_min": 3, "grenzen": {"nah_anteil": 0.05},
		"grenzen_rundum": {"nah_anteil": 0.2, "geometrie": 8, "nicht_im_bild_anteil": 0.09}},
	{"id": "k2_riegelwand", "kap": 2, "szene": "s03_maggie_riegel", "start": [34.0, -0.2],
		"weg": [[35.0, -0.7], [35.6, -2.6], [36.7, -3.0], [35.4, -1.6], [34.4, 0.0], [35.3, -2.0]],
		"orte": [[35.4, -1.8], [35.0, -0.7], [36.7, -3.0]], "hand": true, "hand_geo": 15,
		"grenzen_rundum": {"geometrie": 5, "verdeckt_anteil": 0.16}},
	{"id": "k3_seeblock", "kap": 3, "szene": "s07_kiste", "start": [],
		"weg": [[42.1, 33.9], [44.4, 34.6], [42.1, 33.9], [39.6, 34.6], [42.8, 35.2], [41.0, 34.0]],
		"orte": [[42.1, 33.9], [42.9, 34.66]]},
	{"id": "k5_kristallkluft", "kap": 5, "szene": "s11_schatz", "start": [],
		"weg": [[149.6, -19.6], [150.0, -24.6], [151.4, -21.0], [148.8, -23.6], [150.2, -19.4]],
		"orte": [[150.0, -24.5], [150.3, -25.2], [149.0, -19.5]], "grenzen": {"nah_anteil": 0.05, "sprung_m": 1.0}, "grenzen_rundum": {"nah_anteil": 0.22}},
	{"id": "k6_kammer", "kap": 6, "szene": "s02_risse", "start": [],
		"weg": [[-855.0, 489.7], [-852.0, 491.6], [-849.4, 488.6], [-854.6, 488.6], [-850.0, 491.4], [-855.2, 489.8]],
		"orte": [[-850.0, 489.6], [-852.9, 489.7], [-855.2, 489.7]], "grenzen": {"nah_anteil": 0.05, "dreh_grad": 12.0}, "grenzen_rundum": {"nah_anteil": 0.12}},
	# 22.12.2026: «Maggie zuerst» (the camera stood in front of her in the rock), the passage crawling, the Gemsband with Maggie
	{"id": "k6_maggie_zuerst", "kap": 6, "szene": "s03_maggie", "start": [], "hund": true, "gang": [0, 7]},
	{"id": "k6_kriechgang", "kap": 6, "szene": "s04_gang", "start": [], "gang": [1, 8], "kriechen": true, "weg": [],
		"grenzen": {"nah_anteil": 0.9, "sprung_m": 1.0, "dreh_grad": 14.0}},   # (the roof is 1 m high: 0.7 m behind is all there is)
	{"id": "k6_gemsband", "kap": 6, "szene": "s09_gemsband", "start": [], "hund": true,
		"weg": [[-1060.0, 409.0], [-1064.0, 407.0], [-1060.0, 409.0], [-1056.0, 411.0]]},
	{"id": "k6_vorhang", "kap": 6, "szene": "s16_vorhang", "start": [-1235.4, 616.0],
		"weg": [[-1238.5, 620.8], [-1241.9, 620.5], [-1238.5, 620.8], [-1236.4, 617.6], [-1238.9, 621.0]],
		"orte": [[-1238.45, 620.77, -1241.9, 620.5], [-1237.7, 619.6]], "punkte_min": 1,
		"grenzen_rundum": {"nah_anteil": 0.37, "geometrie": 35, "verdeckt_anteil": 0.18, "dreh_grad": 15.0}},
	{"id": "k6_offen", "kap": 6, "szene": "s17_wiese", "start": [], "rennen": true,
		"weg": [[-1262.0, 655.0], [-1272.0, 668.0], [-1262.0, 676.0], [-1250.0, 664.0], [-1256.0, 648.0]],
		"orte": [[-1262.0, 655.0]], "hand": true, "maggie": true, "grenzen": {"verzug_m": 1.6}},
	{"id": "k6_wald", "kap": 6, "szene": "s10_urwald", "start": [], "rennen": true,
		"weg": [[-1104.0, 396.0], [-1114.0, 400.0], [-1122.0, 404.0], [-1112.0, 399.0], [-1100.0, 394.0]],
		"orte": [[-1114.0, 400.0]], "grenzen": {"verzug_m": 1.6, "sprung_m": 0.85, "nicht_im_bild_anteil": 0.08}},
]

var errs: Array = []
var m = null
var k = null
var kapitel: Array = []
var messen := ""
var spur_pfad := ""
var spur: FileAccess = null
var erg := {}


func _init() -> void:
	# the CI starts every test without --fixed-fps; here every picture counts, so the test starts itself once more with 30
	# pictures per second of game time (the same result on every machine, 3 minutes instead of 15)
	var ua := OS.get_cmdline_user_args()
	if not ua.has("--fest"):
		var out := []
		var par := ["--headless", "--fixed-fps", "30", "--path", ProjectSettings.globalize_path("res://"), "-s", ProjectSettings.globalize_path((get_script() as Script).resource_path), "--"]
		par.append_array(Array(ua) + ["--fest"])
		var code := OS.execute(OS.get_executable_path(), PackedStringArray(par), out, true)
		print("".join(PackedStringArray(out)))
		quit(code)
		return
	for a in ua:
		if a.begins_with("--kap="):
			for x in a.substr(6).split(","):
				kapitel.append(int(x))
		elif a.begins_with("--messen="):
			messen = a.substr(9)
		elif a.begins_with("--spur="):
			spur_pfad = a.substr(7)
	_lauf.call_deferred()


func pruef(ok: bool, was: String) -> void:
	print(("ok   " if ok else "FEHL ") + was)
	if not ok:
		errs.append(was)


func c(d: Dictionary) -> Dictionary:
	d["action"] = "kit"
	return m.control(d)


func _bilder(n: int) -> void:
	for _i in range(n):
		await process_frame


func _start(kap: int) -> bool:
	if k != null and k.running:
		c({"do": "stop"})
		await _bilder(20)
	c({"do": "start", "kapitel": kap, "rolle": "enkelin", "name": "Test", "touch": false, "kette": false})
	for _i in range(9000):
		await process_frame
		if m.get("kit") != null and m.kit.running and str(m.kit.phase) in ["spiel", "film"]:
			k = m.kit
			return true
	return false


# =============================================================================================================================
# measuring one picture
# =============================================================================================================================
var _alt := {}


func _neu(id: String) -> Dictionary:
	_alt = {}
	return {"id": id, "n": 0, "t": 0.0, "sprung_max": 0.0, "dreh_max": 0.0, "spruenge": 0, "drehrucke": 0, "verdeckt": 0, "nicht_im_bild": 0,
		"geometrie": 0, "geo_boden": 0, "geo_fels": 0, "geo_hindernis": 0, "geo_decke": 0, "hindernis_roh": 0, "nah": 0, "min_d": 99.0,
		"sum_d": 0.0, "wechsel": 0, "verzug_max": 0.0, "verzug_sum": 0.0, "wo_sprung": [], "wo_geo": []}


func _in_geometrie(cp: Vector3) -> String:
	var g: float = m.ground_y(cp.x, cp.z)
	if cp.y < g + 0.15:
		return "boden"
	var c2 := Vector2(cp.x, cp.z)
	for o in m._ob_near(c2):
		var ht: float = float(o.get("ht", 1.2 if o["po"] else 3.0))
		if float(m._ob_closest(o, c2)[1]) < 0.2 and cp.y - g < ht:
			return "hindernis"
	for kg in k.regie._kugeln_nah(k.regie.ziel_figur(), cp):
		if cp.distance_to(kg[0]) < float(kg[1]) + 0.05:
			return "fels"
	var dk := float(k.decke_bei(cp, k.figur.pos().y))
	if k.k3 != null and k.k3.has_method("gang_decke_welt"):   # Kapitel 6: the real roof of the passage (decke_bei knows one height
		var gd: float = k.k3.gang_decke_welt(k.par.sq_von(cp))   # for the whole sloping passage)
		dk = gd if gd < INF else maxf(dk, g + 1.25)
	if cp.y > dk - 0.05:
		return "decke"
	return ""


func _bild(s: Dictionary, dt: float, schnitt := false) -> void:
	var cam: Camera3D = m.view_cam
	var cp: Vector3 = cam.global_position
	var kopf: Vector3 = k.regie.ziel_figur() if str(k.regie.art) == "folge" else k.hund_pos() + Vector3(0, 0.35, 0)
	var fp: Vector3 = k.figur.pos() if str(k.regie.art) == "folge" else k.hund_pos()
	var fw: Vector3 = -cam.global_transform.basis.z
	var d := cp.distance_to(kopf)
	s["n"] = int(s["n"]) + 1
	s["t"] = float(s["t"]) + dt
	s["sum_d"] = float(s["sum_d"]) + d
	s["min_d"] = minf(float(s["min_d"]), d)
	if d < 1.4:
		s["nah"] = int(s["nah"]) + 1
	var blk: float = k.regie._blocker(cp, kopf, 16)
	if blk > 0.0 or not (m.line_blocker(cp, kopf) as Dictionary).is_empty():
		s["verdeckt"] = int(s["verdeckt"]) + 1
	if not cam.is_position_in_frustum(fp + Vector3(0, 0.9, 0)):
		s["nicht_im_bild"] = int(s["nicht_im_bild"]) + 1
	var geo := _in_geometrie(cp)
	if geo != "":
		s["geometrie"] = int(s["geometrie"]) + 1
		s["geo_" + geo] = int(s["geo_" + geo]) + 1
		if (s["wo_geo"] as Array).size() < 4:
			(s["wo_geo"] as Array).append([geo, _sq(fp), _r(cp)])
	var c2 := Vector2(cp.x, cp.z)
	if (m.keep_out(c2, 0.2, true) as Vector2).distance_to(c2) > 0.02 and cp.y < float(m.ground_y(cp.x, cp.z)) + 3.0:
		s["hindernis_roh"] = int(s["hindernis_roh"]) + 1     # (the measure of the game check: without the height of the thing)
	if str(k.regie.art) == "folge":
		var vz := Vector2(k.regie._tp.x - kopf.x, k.regie._tp.z - kopf.z).length()
		s["verzug_max"] = maxf(float(s["verzug_max"]), vz)
		s["verzug_sum"] = float(s["verzug_sum"]) + vz
	if not _alt.is_empty() and not schnitt and dt > 0.0:
		var f := BILD / dt                                   # (as at 30 pictures per second)
		var rel: Vector3 = (cp - (_alt["cp"] as Vector3)) - (fp - (_alt["fp"] as Vector3))
		var dc := (cp.distance_to(_alt["cp"]) - fp.distance_to(_alt["fp"])) * minf(f, 1.0)
		var wi := rad_to_deg(fw.angle_to(_alt["fw"])) * minf(f, 1.0)
		s["sprung_max"] = maxf(float(s["sprung_max"]), dc)
		s["dreh_max"] = maxf(float(s["dreh_max"]), wi)
		if dc > 0.6:
			s["spruenge"] = int(s["spruenge"]) + 1
			if (s["wo_sprung"] as Array).size() < 4:
				(s["wo_sprung"] as Array).append([snappedf(dc, 0.01), snappedf(wi, 0.1), _sq(fp), str(k.figur.zustand)])
		if wi > 9.0:
			s["drehrucke"] = int(s["drehrucke"]) + 1
		# flicker: the camera's own movement turns round (faster than 1.5 m/s both ways)
		var ra: Vector3 = _alt.get("rel", Vector3.ZERO)
		if rel.length() > 0.05 * dt / BILD and ra.length() > 0.05 * dt / BILD and rel.normalized().dot(ra.normalized()) < -0.5:
			s["wechsel"] = int(s["wechsel"]) + 1
		_alt["rel"] = rel
	else:
		_alt["rel"] = Vector3.ZERO
	_alt["cp"] = cp
	_alt["fp"] = fp
	_alt["fw"] = fw
	if spur != null:
		spur.store_line(JSON.stringify({"st": s["id"], "n": s["n"], "sq": _sq(fp), "cam": _r(cp), "d": snappedf(d, 0.01), "yaw": snappedf(float(k.regie.yaw), 0.01),
			"z": str(k.figur.zustand), "geo": geo, "blk": blk > 0.0, "art": str(k.regie.art)}))


func _r(p: Vector3) -> Array:
	return [snappedf(p.x, 0.01), snappedf(p.y, 0.01), snappedf(p.z, 0.01)]


func _sq(p: Vector3) -> Array:
	var v: Vector2 = k.par.sq_von(p)
	return [snappedf(v.x, 0.01), snappedf(v.y, 0.01)]


func _schluss(s: Dictionary) -> Dictionary:
	var n := maxi(1, int(s["n"]))
	var o := {"bilder": n, "sekunden": snappedf(float(s["t"]), 0.1), "sprung_m": snappedf(float(s["sprung_max"]), 0.01), "dreh_grad": snappedf(float(s["dreh_max"]), 0.1),
		"spruenge": s["spruenge"], "drehrucke": s["drehrucke"], "verdeckt": s["verdeckt"], "verdeckt_anteil": snappedf(float(s["verdeckt"]) / n, 0.001),
		"nicht_im_bild": s["nicht_im_bild"], "nicht_im_bild_anteil": snappedf(float(s["nicht_im_bild"]) / n, 0.001),
		"geometrie": s["geometrie"], "geo": [s["geo_boden"], s["geo_fels"], s["geo_hindernis"], s["geo_decke"]], "hindernis_roh": s["hindernis_roh"],
		"nah_anteil": snappedf(float(s["nah"]) / n, 0.001), "min_d": snappedf(float(s["min_d"]), 0.01), "mittel_d": snappedf(float(s["sum_d"]) / n, 0.01),
		"wechsel_pro_s": snappedf(float(s["wechsel"]) / maxf(0.1, float(s["t"])), 0.01), "verzug_m": snappedf(float(s["verzug_max"]), 0.01),
		"verzug_mittel": snappedf(float(s["verzug_sum"]) / n, 0.01), "wo_sprung": s["wo_sprung"], "wo_geo": s["wo_geo"]}
	return o


# =============================================================================================================================
# the stations
# =============================================================================================================================
func _gehen(s: Dictionary, weg: Array, rennen: bool, frist := 7.0) -> int:
	"""the figure walks the way like a player (stick towards the next point); -> how many points it reached"""
	var da := 0
	for p in weg:
		var w: Vector3 = k.par.welt(float(p[0]), float(p[1]))
		var t0: float = k.uhr
		while float(k.uhr) - t0 < frist:
			var fp: Vector3 = k.figur.pos()
			if Vector2(fp.x, fp.z).distance_to(Vector2(w.x, w.z)) < 0.5:
				da += 1
				break
			c({"do": "eingabe", "ziel": [w.x, w.z], "s": 0.2, "run": rennen})
			var u0: float = k.uhr
			await process_frame
			if str(k.phase) != "spiel" or str(k.figur.zustand) in ["zurueck", "film"]:
				_alt = {}
				continue
			_bild(s, float(k.uhr) - u0)
	return da


func _station(st: Dictionary) -> void:
	var id := str(st["id"])
	c({"do": "frei", "on": true})
	c({"do": "szene", "value": str(st["szene"])})
	await _bilder(10)
	if str(k.phase) == "film":
		c({"do": "skip"})
		await _bilder(20)
	if int(st["kap"]) == 1:
		k._ebene("dach", bool(st.get("ebene", false)))
	if bool(st.get("kriechen", false)):
		k.funde["seite1"] = true                          # (the passage is open)
	var sa: Array = st["start"]
	if sa.size() >= 2:
		c({"do": "setzen", "s": float(sa[0]), "q": float(sa[1])})
	else:
		k.regie.hinter_figur()
	await _bilder(30)
	if bool(st.get("kriechen", false)):
		c({"do": "haltung", "setzen": "geduckt"})
		await _bilder(10)
		c({"do": "haltung", "setzen": "kriechen"})
		await _bilder(20)
	var s := _neu(id)
	var weg: Array = st.get("weg", [])
	if st.has("gang"):
		weg = Array(k.k3.gang_weg().slice(int(st["gang"][0]), int(st["gang"][1]))).map(func(v): return [v.x, v.y])
	if bool(st.get("hund", false)):
		await _hund_weg(st, s, weg)
		return
	var da: int = await _gehen(s, weg, bool(st.get("rennen", false)), 20.0 if bool(st.get("kriechen", false)) else 7.0)   # (crawling: 0.44 m/s)
	var o := _schluss(s)
	o["punkte"] = "%d/%d" % [da, weg.size()]
	o["rechnen_us"] = _rechnen()
	erg[id] = o
	print("     %s: %s" % [id, JSON.stringify(o)])
	if st.has("orte"):
		await _rundum(st)
	if bool(st.get("hand", false)):
		await _hand(id, int(st.get("hand_geo", 0)))
	if bool(st.get("maggie", false)):
		await _maggie(id)
	if messen != "":
		return
	var g: Dictionary = GRENZEN.duplicate()
	g.merge(st.get("grenzen", {}), true)
	pruef(da >= int(st.get("punkte_min", weg.size() - 1)), "%s: die Figur läuft den Weg ab (%s Punkte)" % [id, o["punkte"]])
	if erg.has(id + "_rundum"):
		var gr: Dictionary = GRENZEN.duplicate()
		gr.merge(st.get("grenzen_rundum", {}), true)
		for key in gr.keys():
			pruef(float(erg[id + "_rundum"][key]) <= float(gr[key]) + 0.0001, "%s rundum: %s %s (Grenze %s)" % [id, key, str(erg[id + "_rundum"][key]), str(gr[key])])
	for key in g.keys():
		pruef(float(o[key]) <= float(g[key]) + 0.0001, "%s: %s %s (Grenze %s)" % [id, key, str(o[key]), str(g[key])])


func _hund_weg(st: Dictionary, s: Dictionary, weg: Array) -> void:
	"""a player steers Maggie along the way (the stick relative to the camera): she is in the picture, in front of the camera,
	not hidden, and at a sensible distance"""
	var id := str(st["id"])
	c({"do": "k3", "was": "hund", "an": true})
	await _bilder(36)                                     # (the change over: 1.1 s)
	var da := 0
	var weg_bild := 0
	var weit := 0.0
	for p in weg:
		var w: Vector3 = k.par.welt(float(p[0]), float(p[1]))
		var t0: float = k.uhr
		while float(k.uhr) - t0 < 9.0:
			var hp: Vector3 = k.hund_pos()
			var d := Vector3(w.x - hp.x, 0, w.z - hp.z)
			if d.length() < 0.6:
				da += 1
				break
			d = d.normalized()
			var fw: Vector3 = -m.view_cam.global_transform.basis.z
			fw.y = 0.0
			fw = fw.normalized()
			c({"do": "eingabe", "mv": [d.dot(fw), d.dot(fw.cross(Vector3.UP).normalized())], "s": 0.1})
			var u0: float = k.uhr
			await process_frame
			_bild(s, float(k.uhr) - u0)
			var kopf: Vector3 = k.hund_pos() + Vector3(0, 0.3, 0)
			weg_bild += int(not m.view_cam.is_position_in_frustum(kopf))
			weit = maxf(weit, m.view_cam.global_position.distance_to(kopf))
	c({"do": "k3", "was": "hund", "an": false})
	await _bilder(36)
	var o := _schluss(s)
	o["punkte"] = "%d/%d" % [da, weg.size()]
	o["maggie_weg_anteil"] = snappedf(float(weg_bild) / maxi(1, int(s["n"])), 0.001)
	o["maggie_weit"] = snappedf(weit, 0.01)
	erg[id] = o
	print("     %s: %s" % [id, JSON.stringify(o)])
	if messen != "":
		return
	pruef(da >= weg.size() - 1, "%s: Maggie läuft den Weg ab (%s Punkte)" % [id, o["punkte"]])
	pruef(float(o["maggie_weg_anteil"]) <= 0.02, "%s: Maggie im Bild (weg in %s der Bilder)" % [id, str(o["maggie_weg_anteil"])])
	pruef(float(o["verdeckt_anteil"]) <= 0.05, "%s: Maggie nicht verdeckt (%s)" % [id, str(o["verdeckt_anteil"])])
	pruef(weit < 5.5 and float(o["min_d"]) > 0.3, "%s: Abstand zu Maggie %s bis %s m" % [id, str(o["min_d"]), str(o["maggie_weit"])])
	pruef(float(o["sprung_m"]) <= 1.0 and float(o["dreh_grad"]) <= 14.0, "%s: kein Sprung (%s m, %s°)" % [id, str(o["sprung_m"]), str(o["dreh_grad"])])


func _rechnen() -> int:
	"""what the follow camera costs per picture here (microseconds, only a number to compare - the machine decides)"""
	var t0 := Time.get_ticks_usec()
	for i in range(100):
		k.regie._folge_xform(k.regie.ziel_figur(), k.regie.dist, 0.0001, float(k.figur.a.heading))
	return int((Time.get_ticks_usec() - t0) / 100.0)


func _rundum(st: Dictionary) -> void:
	"""the figure stands at a place (or pushes on towards a point: [s, q, to s, to q]) and the camera is put at 12 headings
	round it, one after the other (a cut each time; 0.2 s to settle, then 0.5 s are measured) - at a wall it changed between
	two places with every picture, whatever the heading"""
	var s := _neu(str(st["id"]) + "_rundum")
	for o in st["orte"]:
		c({"do": "setzen", "s": float(o[0]), "q": float(o[1])})
		await _bilder(8)
		for i in range(12):
			k.regie.yaw = TAU * i / 12.0
			k.regie.drag_t = k.uhr + 100.0                 # (nobody walks the camera round: it stays at this heading)
			_alt = {}
			for j in range(21):
				if (o as Array).size() >= 4:
					var w: Vector3 = k.par.welt(float(o[2]), float(o[3]))
					c({"do": "eingabe", "ziel": [w.x, w.z], "s": 0.2})
				var u0: float = k.uhr
				await process_frame
				if j < 6 or str(k.phase) != "spiel" or str(k.figur.zustand) in ["zurueck", "film"]:
					_alt = {}
					continue
				_bild(s, float(k.uhr) - u0)
	k.regie.drag_t = k.uhr - 10.0
	var e := _schluss(s)
	erg[str(st["id"]) + "_rundum"] = e
	print("     %s_rundum: %s" % [str(st["id"]), JSON.stringify(e)])


func _hand(id: String, geo_max: int) -> void:
	"""the right stick / the mouse turn the camera: it follows at once and all the way (the smoothing never works against it)"""
	c({"do": "eingabe", "mv": [0, 0], "s": 0.1})
	await _bilder(20)
	var s := _neu(id + "_hand")
	var y0: float = k.regie.yaw
	var summe := 0.0
	var fehler := 0.0
	for i in range(75):                                   # 2.5 s: right, then back to the left
		var dy := -0.04 if i < 45 else 0.05
		k.regie.yaw = float(k.regie.yaw) + dy
		k.regie.drag_t = k.uhr
		summe += dy
		var u0: float = k.uhr
		var soll: float = k.regie.yaw
		await process_frame
		_bild(s, float(k.uhr) - u0)
		var cp: Vector3 = m.view_cam.global_position
		var tp: Vector3 = k.regie._tp
		var ist := atan2(cp.x - tp.x, cp.z - tp.z)
		if Vector2(cp.x - tp.x, cp.z - tp.z).length() > 0.3:
			fehler = maxf(fehler, absf(wrapf(ist - soll, -PI, PI)))
	var o := _schluss(s)
	o["yaw_fehler"] = snappedf(fehler, 0.001)
	o["yaw_abweichung"] = snappedf(absf(wrapf(float(k.regie.yaw) - (y0 + summe), -PI, PI)), 0.001)
	erg[id + "_hand"] = o
	print("     %s_hand: %s" % [id, JSON.stringify(o)])
	if messen == "":
		pruef(float(o["yaw_fehler"]) < 0.03, "%s: Kamera von Hand – sie steht in jedem Bild dort, wohin gedreht wurde (Fehler %s rad)" % [id, str(o["yaw_fehler"])])
		pruef(float(o["yaw_abweichung"]) < 0.02, "%s: Kamera von Hand – nichts dreht dagegen (Abweichung %s rad)" % [id, str(o["yaw_abweichung"])])
		pruef(int(o["geometrie"]) <= geo_max, "%s: Kamera von Hand – nicht in Geometrie (%s Bilder, Grenze %d)" % [id, str(o["geometrie"]), geo_max])


func _maggie(id: String) -> void:
	"""figure ⇄ Maggie: the camera goes over softly both ways"""
	var s := _neu(id + "_maggie")
	var r: Dictionary = c({"do": "maggie", "on": true})
	for i in range(90):
		c({"do": "eingabe", "mv": [1, 0.3 if i > 45 else 0.0], "s": 0.2})
		var u0: float = k.uhr
		await process_frame
		_bild(s, float(k.uhr) - u0)
	c({"do": "maggie", "on": false})
	for i in range(60):
		c({"do": "eingabe", "mv": [1, 0], "s": 0.2})
		var u0: float = k.uhr
		await process_frame
		_bild(s, float(k.uhr) - u0)
	var o := _schluss(s)
	o["wechsel_ok"] = bool(r.get("ok", false))
	erg[id + "_maggie"] = o
	print("     %s_maggie: %s" % [id, JSON.stringify(o)])
	if messen == "":
		pruef(bool(o["wechsel_ok"]), "%s: Wechsel zu Maggie geht" % id)
		pruef(float(o["sprung_m"]) <= 0.6 and float(o["dreh_grad"]) <= 9.0, "%s: Wechsel Figur ⇄ Maggie ohne Sprung (%s m, %s°)" % [id, str(o["sprung_m"]), str(o["dreh_grad"])])


func _lauf() -> void:
	m = load("res://main.tscn").instantiate()
	root.add_child(m)
	await _bilder(120)
	if spur_pfad != "":
		spur = FileAccess.open(spur_pfad, FileAccess.WRITE)
	var kaps := []
	for st in STATIONEN:
		if not kaps.has(int(st["kap"])) and (kapitel.is_empty() or kapitel.has(int(st["kap"]))):
			kaps.append(int(st["kap"]))
	for kap in kaps:
		var ok: bool = await _start(kap)
		pruef(ok, "Start Kapitel %d" % kap)
		if not ok:
			continue
		await _bilder(30)
		for st in STATIONEN:
			if int(st["kap"]) == kap:
				await _station(st)
		_sichern()
	if k != null and k.running:
		c({"do": "stop"})
	_sichern()
	if errs.is_empty():
		print("Spiel-Kamera-Test OK")
		quit(0)
	else:
		for e in errs:
			push_error("Spiel-Kamera-Test: " + str(e))
		quit(1)


func _sichern() -> void:
	if messen == "":
		return
	var fa := FileAccess.open(messen, FileAccess.WRITE)
	fa.store_string(JSON.stringify(erg, " "))
	fa.close()
