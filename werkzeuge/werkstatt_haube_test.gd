extends SceneTree
## Test «Haube» / «Halterung» in der Werkstatt Gehäuse v6 im Simulator (ohne Bild, real-haube-v6 09.12.2026, wie MoveEye 639wd):
## Besitzer: «In der Werkstatt von MoveEye möchte ich die Haube und auch die Halterung separat ein und ausblenden lassen können in
## der Übersicht» – Simulator mitziehen, beim Öffnen beide aus, Knöpfe bei den Ansicht-Knöpfen. Prüft: Modell mit Haube (34),
## Stopfen (35) und Halter (18); Daten Teile 34–36 + Schritt 18; beim Öffnen beide Knöpfe aus und die drei Teile unsichtbar;
## «Haube» zeigt Haube + Stopfen (nicht den Halter), «Halterung» den Halter; aus = wieder weg; Montage-Schritt 18 zeigt die
## Haube auch ohne Knopf; schliessen und wieder öffnen = beide wieder aus; Texte in 5 Sprachen.
##   cd simulator3d && <godot> --headless --path . -s "$PWD/../werkzeuge/werkstatt_haube_test.gd"   (absoluter Pfad nötig)
## Ende: «Werkstatt-Haube-Test OK» oder «SCRIPT ERROR: Werkstatt-Haube-Test: …» (Exit-Code 0 / 1).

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
		print("Werkstatt-Haube-Test OK")
		quit(0)
	else:
		for e in errs:
			push_error("Werkstatt-Haube-Test: " + str(e))
		quit(1)
	return true


func _vis() -> Array:
	return W.info()["v6"]["visible"]


func _btn(k: String) -> Button:
	return W.v6._ui.get("tg_" + k) as Button


func _test() -> void:
	var D = JSON.parse_string(FileAccess.get_file_as_string("res://inhalte/gehaeuse/v6_beta.json"))
	var nrs := []
	for t in D["teile"]:
		nrs.append(str(t["nr"]))
	yes("Daten: Teile 34, 35, 36, 37", "34" in nrs and "35" in nrs and "36" in nrs and "37" in nrs)
	var hs := false
	for s in D["schritte"]:
		if "haube" in (s["teile"] as Array) and "stopfen" in (s["teile"] as Array):
			hs = true
	yes("Daten: Montage-Schritt mit Haube und Stopfen", hs)
	W.mein = {"var": {}, "done": []}
	W.set_meta("no_shell", true)
	W.open()
	W.control({"do": "case", "value": "v6"})
	var i: Dictionary = W.info()
	eq("v6 gewählt", i["v6"]["on"], true)
	for id in ["haube", "stopfen", "halter", "halter_hinten"]:
		yes("Modell hat %s" % id, W.v6.P.has(id))
	yes("Knöpfe da", _btn("haube") != null and _btn("halterung") != null)
	if _btn("haube") == null or _btn("halterung") == null:
		return
	yes("Knöpfe sichtbar bei v6", (W.v6._ui["tg_row"] as Control).is_visible_in_tree())
	yes("v6: kein Knopf «Regenhaube» (nur v7 Beta-2)", not W.v6._ui.has("tg_regen") or not (W.v6._ui["tg_regen"] as Control).visible)
	eq("Knopf Haube heisst «Haube»", _btn("haube").text, "Haube")
	eq("Knopf Halterung heisst «Halterung»", _btn("halterung").text, "Halterung")
	yes("Knöpfe sind Umschalter", _btn("haube").toggle_mode and _btn("halterung").toggle_mode)
	eq("beim Öffnen: Haube aus", _btn("haube").button_pressed, false)
	eq("beim Öffnen: Halterung aus", _btn("halterung").button_pressed, false)
	eq("beim Öffnen: Zustand", i["v6"]["tg"], {"haube": false, "regen": false, "halterung": false})
	var v := _vis()
	yes("beim Öffnen: Haube, Stopfen und Halter ausgeblendet (%s)" % str(v), not ("haube" in v) and not ("stopfen" in v) and not ("halter" in v) and not ("halter_hinten" in v))
	yes("beim Öffnen: das Gehäuse ist da (%d Teile)" % v.size(), v.size() >= 17 and "tub" in v and "head" in v)
	_btn("haube").button_pressed = true                  # like a click: emits «toggled»
	v = _vis()
	yes("Haube ein: Haube + Stopfen sichtbar", "haube" in v and "stopfen" in v)
	yes("Haube ein: Halter weiter aus", not ("halter" in v) and not ("halter_hinten" in v))
	eq("Haube ein: Knopf gedrückt (blau)", _btn("haube").button_pressed, true)
	_btn("halterung").button_pressed = true
	v = _vis()
	yes("Halterung ein: Halter hinten (Standard) sichtbar", "halter_hinten" in v and "haube" in v)
	yes("Halterung ein: Halter seitlich (18) nicht", not ("halter" in v))
	_btn("haube").button_pressed = false
	v = _vis()
	yes("Haube aus: weg, Halter bleibt", not ("haube" in v) and not ("stopfen" in v) and "halter_hinten" in v)
	_btn("halterung").button_pressed = false
	v = _vis()
	yes("Halterung aus: weg", not ("halter_hinten" in v))
	W.control({"do": "pick", "id": "halter"})
	yes("Halter seitlich (18) gewählt: sichtbar", "halter" in _vis())
	W.control({"do": "pick", "id": ""})
	var sn := 0
	for s in W.v6.steps():
		if "haube" in (s["teile"] as Array):
			sn = int(s["nr"])
	W.control({"do": "step", "n": sn})
	v = _vis()
	yes("Montage-Schritt %d zeigt die Haube auch ohne Knopf" % sn, "haube" in v and "stopfen" in v)
	eq("Schritt ändert den Knopf nicht", _btn("haube").button_pressed, false)
	W.control({"do": "step", "n": 0})
	W.control({"do": "solo", "id": "head"})
	yes("nur ein Teil: Knöpfe ruhen", _btn("haube").disabled and _btn("halterung").disabled)
	W.control({"do": "whole"})
	yes("alle Teile: Knöpfe wieder bedienbar", not _btn("haube").disabled)
	_btn("haube").button_pressed = true
	_btn("halterung").button_pressed = true
	W.close()
	W.open()
	W.control({"do": "case", "value": "v6"})
	eq("wieder geöffnet: beide aus", W.info()["v6"]["tg"], {"haube": false, "regen": false, "halterung": false})
	eq("wieder geöffnet: Knopf Haube aus", _btn("haube").button_pressed, false)
	v = _vis()
	yes("wieder geöffnet: Haube und Halter ausgeblendet", not ("haube" in v) and not ("halter_hinten" in v))
	var tx = JSON.parse_string(FileAccess.get_file_as_string("res://i18n/texte.json"))
	for k in ["Haube", "Halterung", "Transport-Haube (34, 35) ein- oder ausblenden", "Halter (hinten, 37) ein- oder ausblenden"]:
		for L in ["en", "fr", "it", "rm"]:
			yes("Text «%s» %s" % [k, L], tx.has(k) and str((tx[k] as Dictionary).get(L, "")) != "")
	W.close()
