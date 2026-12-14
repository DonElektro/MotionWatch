extends SceneTree
## Test «Gehäuse v6 Beta» in «Bauen» im Simulator (ohne Bild, mw-werkstatt-v6-beta 01.12.2026, wie MoveEye 639wd):
## ab Werk 5.4 (die 5.x-Teile, kein Beta-Hinweis; mw-v6standard: ab Werk v6, wenn bau.json es sagt), «v6 Beta» zeigt das eigene Modell, den Hinweis zum Nachmessen, Teile /
## Einkauf / Drucken / Montage von v6 und blendet die 5.x-Teile aus; Teil anklicken, Schritt, zurück auf 5.4 (5.x unverändert);
## Download nur mit genau der Grösse + SHA-256 des Pins (eine veränderte Datei gilt nicht, ein Fehler lässt nichts liegen).
##   cd simulator3d && <godot> --headless --path . -s "$PWD/../werkzeuge/werkstatt_v6_test.gd"   (absoluter Pfad nötig)
## Ende: «Werkstatt-v6-Test OK» oder «SCRIPT ERROR: Werkstatt-v6-Test: …» (Exit-Code 0 / 1).

const FAKE_MAIN := """extends Node
var ui_root = null
var gehaeuse = null
var mw := {}
var mw_t := 0.0
var mw_addr := ""
var feedback_dlg = null
var quality := 1
const VERSION := "test"
func now() -> float:
	return Time.get_ticks_msec() / 1000.0
"""

var errs := []
var W
var _n := 0
var _t0 := 0
var _phase := 0
var tmp := ""


func eq(what: String, got, want) -> void:
	if str(got) != str(want):
		errs.append("%s: %s statt %s" % [what, got, want])


func yes(what: String, c: bool) -> void:
	if not c:
		errs.append(what)


func _init() -> void:
	var D = JSON.parse_string(FileAccess.get_file_as_string("res://inhalte/gehaeuse/v6_beta.json"))
	yes("v6_beta.json lesbar", D is Dictionary and (D["teile"] as Array).size() >= 17)
	yes("Pin: Release geh6-beta-N, nie geh-X.Y.Z", str(D["download"]["tag"]).begins_with("geh6-beta-") and str(D["download"]["url"]).ends_with("/releases/download/" + str(D["download"]["tag"]) + "/" + str(D["download"]["datei"])))
	var M = JSON.parse_string(FileAccess.get_file_as_string("res://inhalte/gehaeuse/gehaeuse_v6_beta_modell.json"))
	yes("Modell-Daten lesbar", M is Dictionary and (M["teile"] as Array).size() >= 17)
	var fm := GDScript.new()
	fm.source_code = FAKE_MAIN
	fm.reload()
	var main := Node.new()
	main.set_script(fm)
	root.add_child.call_deferred(main)
	W = load("res://scripts/werkstatt.gd").new()
	W.main = main
	root.add_child.call_deferred(W)
	tmp = ProjectSettings.globalize_path("user://v6_test")
	DirAccess.make_dir_recursive_absolute(tmp)


func _process(_dt: float) -> bool:
	_n += 1
	if _n < 3:
		return false
	if _phase == 0:
		_phase = 1
		_teil1()
		return false
	if _phase == 1:                                   # wait for the failed download (a closed port)
		var st := str(W.v6.dl["state"])
		if st == "load" and Time.get_ticks_msec() - _t0 < 20000:
			return false
		eq("Download ohne Server: Fehler", st, "err")
		yes("Download-Fehler: keine halbe Datei", not FileAccess.file_exists(tmp.path_join(str(W.v6.pin()["datei"])) + ".part"))
		_teil2()
		return _ende()
	return false


func _teil1() -> void:
	if FileAccess.file_exists(W.MEIN_PFAD):
		DirAccess.remove_absolute(ProjectSettings.globalize_path(W.MEIN_PFAD))
	W.mein = {"var": {}, "done": []}
	W.v6.on = W._v6_ab_werk()                         # mw-v6standard: what a computer without an own choice gets
	W.set_meta("no_shell", true)
	W.open()
	var i: Dictionary = W.info()
	var std: bool = W.V6.std()
	var nur: bool = W.V6.nur()
	eq("ab Werk " + ("v6 (Standard)" if std else "5.4"), i["v6"]["on"], std)
	eq("Gehäuse-Spur " + ("6.x" if std else "5.x"), str(W.DATA.VERSION).begins_with("6." if std else "5."), true)
	if std:
		eq("Standard v6: Hinweis sichtbar", i["v6"]["warn"], true)
		eq("Standard v6: ältere Version 5.4 in den Daten", str((W.DATA.BAU.get("gehaeuse_standard", {}) as Dictionary).get("aeltere", {}).get("version", "")).begins_with("5.4"), true)
		yes("Standard v6: Titel ohne «Beta»", str((W._w["title"] as Label).text).find("Beta") < 0 and str((W._w["title"] as Label).text).find("v6") >= 0)
		i = W.control({"do": "case", "value": "v5"})
		eq("5.4 (ältere Version) wählbar" if not nur else "nur v6: 5.4 lässt sich nicht wählen", i["v6"]["on"], nur)
	if nur:                                           # 08.12.2026 (Besitzer): 5.4 wird nicht mehr angeboten
		# real-v7-beta1 (14.12.2026): the row shows «v6 · v7 Beta» – 5.4 is still not offered
		eq("nur v6: keine Auswahl 5.4", (W.v6._ui["case_v5"] as Control).visible, false)
		var pk: Array = W.v6.pakete()
		eq("nur v6: 3 Pakete", pk.size(), 3)
		for p in pk:
			var ids := []
			for b in p["zeilen"]:
				ids.append(b["id"])
			yes("Paket %s: ganze Liste mit Pi 5 und Gehäuse v6 (%d Zeilen, CHF %.2f)" % [p["id"], ids.size(), p["summe"]],
				"pi5" in ids and "v6_klotz" in ids and not ("bme" in ids) and not ("gx16" in ids) and float(p["summe"]) > 300.0)
	else:
		yes("5.4: 5.x-Teile sichtbar (%d)" % int(i["visible"]), int(i["visible"]) > 20)
		eq("5.4: kein v6-Hinweis", i["v6"]["warn"], false)
	i = W.control({"do": "case", "value": "v6"})
	eq("v6 gewählt", i["v6"]["on"], true)
	yes("v6: Modell geladen (%d)" % int(i["v6"]["loaded"]), int(i["v6"]["loaded"]) >= 30)
	yes("v6: Teile sichtbar (%d)" % (i["v6"]["visible"] as Array).size(), (i["v6"]["visible"] as Array).size() >= 17)
	eq("v6: 5.x-Teile ausgeblendet", int(i["visible"]), 0)
	eq("v6: Beta-Hinweis sichtbar", i["v6"]["warn"], true)
	yes("v6: Titel", str((W._w["title"] as Label).text).find("v6") >= 0)
	eq("v6: Varianten von 5.x ausgeblendet", (W._w["var_head"] as Control).visible, false)
	W.control({"do": "inner", "on": false})
	var vin: int = (W.info()["v6"]["visible"] as Array).size()
	W.control({"do": "inner", "on": true})
	yes("v6: Innenleben aus blendet Zukaufteile aus", vin < (W.info()["v6"]["visible"] as Array).size())
	i = W.control({"do": "pick", "id": "head"})
	eq("v6: Teil anklicken", i["v6"]["sel"], "head")
	yes("v6: Karte zeigt den Kopf", str((W._w["name"] as Label).text).find("06") >= 0 and str((W._w["bom"] as Label).text).find("PETG") >= 0)
	i = W.control({"do": "pick", "id": "x1206"})
	yes("v6: Zukaufteil", str((W._w["bom"] as Label).text) != "" and str((W._w["name"] as Label).text).find("X1206") >= 0)
	# 02.12.2026 (Runde 9): die Bildmitte liegt jetzt in der Fuge zwischen den Bügeln - einige Punkte über dem Gehäuse probieren
	for y in [0.55, 0.65, 0.75, 0.85]:
		i = W.control({"do": "click", "x": 0.5, "y": y})
		if str(i["v6"]["sel"]) != "":
			break
	yes("v6: Klick ins Bild trifft ein v6-Teil (%s)" % i["v6"]["sel"], str(i["v6"]["sel"]) != "")
	i = W.control({"do": "step", "n": 7})
	eq("v6: Schritt 7", i["v6"]["step"], 7)
	yes("v6: Schritt-Text", str((W._w["stitle"] as Label).text) == W.v6.tx(W.v6.steps()[6]["titel"]))
	W.control({"do": "next"})
	eq("v6: Weiter", W.v6.step, 8)
	for tb in ["teile", "einkauf", "drucken", "verkabeln"]:
		W.control({"do": "tab", "name": tb})
		var pv: VBoxContainer = W._w["pv"]
		var txt := _texte(pv)
		yes("v6 %s: Beta-Hinweis oben" % tb, txt.find(W.v6.tx(W.v6.D["hinweis"]).left(20)) >= 0)
		if tb == "verkabeln":
			yes("v6 verkabeln: Seite von 5.4 bleibt", pv.get_child_count() > 3)
		else:
			var want: String = {"teile": W.v6.tx(W.v6.D["teile"][0]["name"]), "einkauf": str(W.v6.D["einkauf"][0]["nr"]), "drucken": "SHA-256"}[tb]
			yes("v6 %s: v6-Liste (%s)" % [tb, want], txt.find(want) >= 0)
	yes("v6 drucken: Download-Knopf", W.v6._ui.has("dl_btn") and str((W.v6._ui["dl_btn"] as Button).text).find("ZIP") >= 0)
	# download: a stand-in pin for a small file (the real pin stays in v6_beta.json)
	W.set_meta("v6_dir", tmp)
	var pin0: Dictionary = W.v6.pin().duplicate()
	var fake := "MoveEye v6 Beta Ersatz-ZIP".to_utf8_buffer()
	var h := HashingContext.new()
	h.start(HashingContext.HASH_SHA256)
	h.update(fake)
	W.v6.D["download"] = pin0.duplicate()
	W.v6.D["download"]["groesse"] = fake.size()
	W.v6.D["download"]["sha256"] = h.finish().hex_encode()
	var dest: String = tmp.path_join(str(pin0["datei"]))
	var f := FileAccess.open(dest, FileAccess.WRITE)
	f.store_buffer(fake)
	f.close()
	W.control({"do": "v6_download"})
	eq("Download: passende Datei liegt schon da", W.v6.dl["state"], "ok")
	var bad := fake.duplicate()
	bad[3] = bad[3] ^ 1
	f = FileAccess.open(dest, FileAccess.WRITE)
	f.store_buffer(bad)
	f.close()
	yes("Download: veränderte Datei gilt nicht", not W.v6.check(dest))
	W.v6.dl["state"] = ""
	W.set_meta("v6_url", "http://127.0.0.1:9/geh6-beta-1/x.zip")
	W.control({"do": "v6_download"})
	_t0 = Time.get_ticks_msec()


func _teil2() -> void:
	if W.V6.nur():                                    # 08.12.2026: nur v6 – 5.4 nicht wählbar, eine gemerkte Wahl 5.4 wird v6
		_teil2_nur()
		return
	var i: Dictionary = W.control({"do": "case", "value": "v5"})
	eq("zurück auf 5.4", i["v6"]["on"], false)
	yes("5.4: 5.x-Teile wieder sichtbar (%d)" % int(i["visible"]), int(i["visible"]) > 20)
	eq("5.4: v6-Teile weg", (i["v6"]["visible"] as Array).size(), 0)
	eq("5.4: kein Beta-Hinweis", i["v6"]["warn"], false)
	eq("5.4: Varianten wieder da", (W._w["var_head"] as Control).visible, true)
	eq("Wahl gemerkt", str(W.mein.get("geh", "")), "v5")
	if W.V6.std():
		eq("eigene Wahl: Umstellung auf v6 gilt als erledigt", bool(W.mein.get("geh_v6std", false)), true)
	W.control({"do": "case", "value": "v6"})
	W.close()
	W.mein = {"var": {}, "done": []}
	W._mein_load()
	eq("Wahl v6 bleibt in «Mein Bau»", str(W.mein.get("geh", "")), "v6")
	W.control({"do": "case", "value": "v5"})
	W.close()
	# mw-v6standard (F7, 08.12.2026): a remembered 5.4 switches ONCE to v6; afterwards an own choice 5.4 stays
	var f := FileAccess.open(W.MEIN_PFAD, FileAccess.WRITE)
	f.store_string(JSON.stringify({"var": {}, "done": [], "geh": "v5"}))
	f.close()
	W.mein = {"var": {}, "done": []}
	W._mein_load()
	var std: bool = W.V6.std()
	eq("alte «Mein Bau» mit 5.4: einmal auf " + ("v6" if std else "5.4"), W._v6_ab_werk(), std)
	if std:
		var d = JSON.parse_string(FileAccess.get_file_as_string(W.MEIN_PFAD))
		eq("Umstellung gemerkt (geh_v6std)", bool((d as Dictionary).get("geh_v6std", false)), true)
		f = FileAccess.open(W.MEIN_PFAD, FileAccess.WRITE)      # what set_case("v5") stores after the switch
		f.store_string(JSON.stringify({"var": {}, "done": [], "geh": "v5", "geh_v6std": true}))
		f.close()
		W.mein = {"var": {}, "done": []}
		W._mein_load()
		eq("danach eigene Wahl 5.4 bleibt", str(W.mein.get("geh", "")), "v5")
		eq("danach eigene Wahl 5.4: nicht v6", W._v6_ab_werk(), false)
	for fn in [str(W.v6.pin()["datei"]), str(W.v6.pin()["datei"]) + ".part"]:
		if FileAccess.file_exists(tmp.path_join(fn)):
			DirAccess.remove_absolute(tmp.path_join(fn))
	DirAccess.remove_absolute(tmp)
	if FileAccess.file_exists(W.MEIN_PFAD):
		DirAccess.remove_absolute(ProjectSettings.globalize_path(W.MEIN_PFAD))


func _teil2_nur() -> void:
	var i: Dictionary = W.control({"do": "case", "value": "v5"})
	eq("nur v6: Befehl case v5 bleibt bei v6", i["v6"]["on"], true)
	eq("nur v6: «Mein Bau» bleibt v6", str(W.mein.get("geh", "")), "v6")
	W.close()
	for d0 in [{"geh": "v5"}, {"geh": "v5", "geh_v6std": true}]:
		var f := FileAccess.open(W.MEIN_PFAD, FileAccess.WRITE)
		f.store_string(JSON.stringify((d0 as Dictionary).merged({"var": {}, "done": []})))
		f.close()
		W.mein = {"var": {}, "done": []}
		W._mein_load()
		yes("nur v6: gemerkte Wahl 5.4 (%s) wird v6" % JSON.stringify(d0), str(W.mein.get("geh", "")) != "v5" and W._v6_ab_werk())
	for fn in [str(W.v6.pin()["datei"]), str(W.v6.pin()["datei"]) + ".part"]:
		if FileAccess.file_exists(tmp.path_join(fn)):
			DirAccess.remove_absolute(tmp.path_join(fn))
	DirAccess.remove_absolute(tmp)
	if FileAccess.file_exists(W.MEIN_PFAD):
		DirAccess.remove_absolute(ProjectSettings.globalize_path(W.MEIN_PFAD))


func _texte(n: Node) -> String:
	var out := ""
	for c in n.get_children():
		if c is Label:
			out += (c as Label).text + "\n"
		elif c is Button:
			out += (c as Button).text + "\n"
		out += _texte(c)
	return out


func _ende() -> bool:
	if errs.is_empty():
		print("Werkstatt-v6-Test OK")
		quit(0)
	else:
		for e in errs:
			push_error("Werkstatt-v6-Test: " + str(e))
		quit(1)
	return true
