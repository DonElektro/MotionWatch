extends SceneTree
## Test Klebehalter K1–K4 (Teile 38–41) in der Werkstatt Gehäuse v6 im Simulator (ohne Bild, Gehäuse 6.3.0, 10.12.2026, wie
## MoveEye 639wd / werkzeuge/werkstatt_klebehalter_test.py): Besitzer «das Gehäuse nicht mehr neu drucken … Halterungen, die ich
## reinlegen oder reinkleben kann». Prüft: Modell mit den vier Haltern (eigene Teile), Daten Teile 38–41 + Platte K + Schritt
## «Klebehalter einkleben»; v6 gewählt = die Halter ohne Knopf sichtbar (Druckteile), keine neuen Knöpfe; der Schritt zeigt sie;
## ein Halter allein zeigen geht.
##   cd simulator3d && <godot> --headless --path . -s "$PWD/../werkzeuge/werkstatt_klebehalter_test.gd"   (absoluter Pfad nötig)
## Ende: «Werkstatt-Klebehalter-Test OK» oder «SCRIPT ERROR: Werkstatt-Klebehalter-Test: …» (Exit-Code 0 / 1).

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

const KLEB := {"kleb_mic": "38", "kleb_usb": "39", "kleb_pca": "40", "kleb_pam": "41"}

var errs := []
var W
var _n := 0


func eq(what: String, got, want) -> void:
	if str(got) != str(want):
		errs.append("%s: %s statt %s" % [what, got, want])


func yes(what: String, c: bool) -> void:
	if not c:
		errs.append(what)


func _init() -> void:
	var fm := GDScript.new()
	fm.source_code = FAKE_MAIN
	fm.reload()
	var main := Node.new()
	main.set_script(fm)
	root.add_child.call_deferred(main)
	W = load("res://scripts/werkstatt.gd").new()
	W.main = main
	root.add_child.call_deferred(W)


func _process(_dt: float) -> bool:
	_n += 1
	if _n < 3:
		return false
	_test()
	if errs.is_empty():
		print("Werkstatt-Klebehalter-Test OK")
		quit(0)
	else:
		for e in errs:
			push_error("Werkstatt-Klebehalter-Test: " + str(e))
		quit(1)
	return true


func _vis() -> Array:
	return W.info()["v6"]["visible"]


func _test() -> void:
	var D = JSON.parse_string(FileAccess.get_file_as_string("res://inhalte/gehaeuse/v6_beta.json"))
	var nrs := {}
	for t in D["teile"]:
		nrs[str(t["nr"])] = t
	for id in KLEB:
		var nr: String = KLEB[id]
		yes("Daten: Teil %s (%s)" % [nr, id], nrs.has(nr) and str(nrs[nr]["modell"]) == id and str(nrs[nr]["material"]) == "PETG")
	var pk := false
	for p in D["platten"]:
		if str(p["id"]) == "K" and (p["teile"] as Array) == ["38", "39", "40", "41"]:
			pk = true
	yes("Daten: Platte K mit 38–41", pk)
	var sn := 0
	for s in D["schritte"]:
		var t: Array = s["teile"]
		if "kleb_mic" in t and "kleb_usb" in t and "kleb_pca" in t and "kleb_pam" in t:
			sn = int(s["nr"])
			eq("Schritt-Titel", s["titel"]["de"], "Klebehalter einkleben")
			for L in ["de", "en", "fr", "it", "rm"]:
				yes("Schritt-Text %s" % L, str(s["text"].get(L, "")) != "")
	yes("Daten: Montage-Schritt mit den vier Haltern", sn > 0)
	W.mein = {"var": {}, "done": []}
	W.set_meta("no_shell", true)
	W.open()
	W.control({"do": "case", "value": "v6"})
	eq("v6 gewählt", W.info()["v6"]["on"], true)
	for id in KLEB:
		yes("Modell hat %s" % id, W.v6.P.has(id))
	var v := _vis()
	for id in KLEB:
		yes("ohne Knopf sichtbar: %s (%s)" % [id, str(v)], id in v)
	eq("Zustand der Knöpfe unverändert (keine neuen)", W.info()["v6"]["tg"], {"haube": false, "regen": false, "halterung": false})
	W.control({"do": "step", "n": sn})
	v = _vis()
	for id in KLEB:
		yes("Schritt %d zeigt %s" % [sn, id], id in v)
	W.control({"do": "step", "n": 0})
	W.control({"do": "solo", "id": "kleb_pca"})
	v = _vis()
	yes("nur Tablar K3 zeigen (%s)" % str(v), v.size() == 1 and "kleb_pca" in v)
	W.control({"do": "whole"})
	W.close()
