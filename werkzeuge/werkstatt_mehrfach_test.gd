extends SceneTree
## Test «mehrere Teile auswählen» in der Werkstatt Gehäuse v6 im Simulator (ohne Bild, real-werkstatt-mehrfach 10.12.2026, wie
## MoveEye 639wd). Besitzer: «Ich möchte aber auch mehrere Teile anwählen können um mir nur die Teile anzeigen lassen» – Antippen =
## dazu / weg (im 3D, Häkchen in der Teileliste, Gruppen-Knöpfe), ausgewählte Teile blau, «Nur Auswahl», «Auswahl leeren».
## Prüft: Gruppen aus den Modell-Daten (wie geh6_gruppen); zwei Teile antippen = beide blau, nochmals = weg; aus der Liste = dazu;
## Häkchen (Seitenleiste und Reiter «Teile»); Doppeltipp-Weg + Einzelteil; Gruppe Klebehalter K1–K4 (Knopf gedrückt), nochmals =
## weg; «Nur Auswahl» = nur die Auswahl, Kamera rahmt sie, Explosion wirkt weiter, vom Einzelteil zurück wieder nur die Auswahl;
## «Auswahl leeren» = alles wieder, Kamera weit; Klick ins Bild dazu / weg; Texte in 5 Sprachen; neu geöffnet = leer.
##   cd simulator3d && <godot> --headless --path . -s "$PWD/../werkzeuge/werkstatt_mehrfach_test.gd"   (absoluter Pfad nötig)
## Ende: «Werkstatt-Mehrfach-Test OK» oder «SCRIPT ERROR: Werkstatt-Mehrfach-Test: …» (Exit-Code 0 / 1).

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
		print("Werkstatt-Mehrfach-Test OK")
		quit(0)
	else:
		for e in errs:
			push_error("Werkstatt-Mehrfach-Test: " + str(e))
		quit(1)
	return true


func _v6() -> Dictionary:
	return W.info()["v6"]


func _u(k: String) -> Control:
	return W.v6._ui.get(k) as Control


const KLEB := ["kleb_mic", "kleb_usb", "kleb_pca", "kleb_pam"]


func _test() -> void:
	W.mein = {"var": {}, "done": []}
	W.set_meta("no_shell", true)
	W.open()
	W.control({"do": "case", "value": "v6"})
	var i: Dictionary = _v6()
	eq("v6 gewählt", i["on"], true)
	var n0: int = (i["visible"] as Array).size()
	eq("beim Öffnen: Auswahl leer", i["msel"], [])
	yes("Block «Auswahl» da und sichtbar", _u("sel_box") != null and _u("sel_box").is_visible_in_tree())
	if _u("sel_box") == null:
		return
	eq("Knopf «Nur Auswahl»", (_u("sel_only") as Button).text, "Nur Auswahl")
	eq("Knopf «Auswahl leeren»", (_u("sel_clear") as Button).text, "Auswahl leeren")
	yes("«Nur Auswahl» ist ein Umschalter", (_u("sel_only") as Button).toggle_mode)
	yes("leer: beide Knöpfe ruhen", (_u("sel_only") as Button).disabled and (_u("sel_clear") as Button).disabled)
	# the groups: the same rules as MoveEye geh6_gruppen (only from the model data)
	var G := {}
	for g in W.v6.gruppen():
		G[g["id"]] = g["teile"]
	eq("Gruppen in dieser Reihenfolge", G.keys(), ["kleb", "base", "pan", "tilt", "druck", "kauf"])
	eq("Gruppe Klebehalter = K1–K4", G.get("kleb", []), KLEB)
	yes("Haube / Halter nicht in den grossen Gruppen", not ("haube" in G["druck"]) and not ("halter_hinten" in G["base"]) and not ("halter" in G["druck"]))
	yes("Kopf-Gruppe hat den Kopf, Sockel das Unterteil", "head" in G["tilt"] and "tub" in G["base"] and "turntable" in G["pan"])
	yes("Zukaufteile ohne Druckteile", "x1206" in G["kauf"] and not ("tub" in G["kauf"]))
	yes("Gruppen-Knöpfe da", _u("sel_gr_kleb") != null and (_u("sel_gr_kleb") as Button).text == "Klebehalter · 4")
	# tap = add / remove
	W.control({"do": "toggle", "id": "head"})
	W.control({"do": "toggle", "id": "tub"})
	i = _v6()
	eq("zwei Teile angetippt", i["msel"], ["head", "tub"])
	eq("Karte = das zuletzt angetippte", i["sel"], "tub")
	yes("beide blau (%s)" % str(i["blue"]), "head" in i["blue"] and "tub" in i["blue"] and (i["blue"] as Array).size() == 2)
	yes("Zähler «2 Teile ausgewählt»", (_u("sel_n") as Label).text.find("2 Teile ausgewählt") >= 0)
	W.control({"do": "toggle", "id": "head"})
	eq("nochmals antippen = weg", _v6()["msel"], ["tub"])
	# «Teil im 3D zeigen» / pick: added, not toggled
	W.control({"do": "pick", "id": "lid"})
	W.control({"do": "pick", "id": "lid"})
	eq("aus der Liste gewählt = dazu (zweimal bleibt)", _v6()["msel"], ["tub", "lid"])
	# ticks
	var ck := _u("sel_ck_kleb_pca") as CheckBox
	yes("Häkchen in der Teileliste (K3)", ck != null)
	if ck != null:
		ck.button_pressed = true
		yes("Häkchen setzen = dazu", "kleb_pca" in _v6()["msel"])
		ck.button_pressed = false
		yes("Häkchen weg = weg", not ("kleb_pca" in _v6()["msel"]))
		eq("Häkchen beim Kopf folgt dem Antippen", (_u("sel_ck_tub") as CheckBox).button_pressed, true)
	# the double-tap path: the 2nd tap keeps the part, then only this part
	W.v6.toggle("head")
	W.v6.toggle("head", true)
	W.solo("head")
	i = _v6()
	eq("Doppeltipp: nur dieses Teil", i["visible"], ["head"])
	yes("Doppeltipp: bleibt in der Auswahl", "head" in i["msel"])
	yes("Einzelteil: Auswahl-Knöpfe ruhen", (_u("sel_only") as Button).disabled and (_u("sel_gr_kleb") as Button).disabled)
	W.control({"do": "whole"})
	eq("«Alle Teile»: Auswahl bleibt", _v6()["msel"], ["tub", "lid", "head"])
	# group
	W.control({"do": "sel_group", "id": "kleb"})
	i = _v6()
	for k in KLEB:
		yes("Gruppe Klebehalter: %s ausgewählt, blau, sichtbar" % k, k in i["msel"] and k in i["blue"] and k in i["visible"])
	eq("Gruppen-Knopf gedrückt (blau)", (_u("sel_gr_kleb") as Button).button_pressed, true)
	W.control({"do": "sel_group", "id": "kleb"})
	yes("nochmals = K1–K4 weg", not ("kleb_mic" in _v6()["msel"]) and not (_u("sel_gr_kleb") as Button).button_pressed)
	W.control({"do": "sel_group", "id": "kleb"})
	for k in ["tub", "lid", "head"]:
		W.control({"do": "toggle", "id": k})
	eq("nur K1–K4 ausgewählt", _v6()["msel"], KLEB)
	# only the selection
	var d0: float = W.dist
	(_u("sel_only") as Button).button_pressed = true          # like a click: emits «toggled»
	i = _v6()
	var vs: Array = i["visible"]
	vs.sort()
	var ks: Array = KLEB.duplicate()
	ks.sort()
	eq("«Nur Auswahl»: nur die Auswahl sichtbar", vs, ks)
	eq("«Nur Auswahl» an", i["nur"], true)
	yes("Kamera rahmt die Auswahl (%.3f statt %.3f)" % [W.dist, d0], W.dist < d0 and bool(i["framed"]))
	W.control({"do": "explode", "value": 1.0})
	vs = _v6()["visible"]
	vs.sort()
	eq("Explosion mit «Nur Auswahl»: weiter nur die Auswahl", vs, ks)
	yes("Explosion mit «Nur Auswahl»: Kamera bleibt bei der Auswahl (%.3f)" % W.dist, W.dist < 0.6)
	W.control({"do": "explode", "value": 0.0})
	var d1: float = W.dist
	W.control({"do": "view", "yaw": 10.0, "pitch": 5.0, "dist": 0.9})
	W.v6.frame_sel()
	yes("«Ansicht zurücksetzen» rahmt wieder die Auswahl", absf(W.dist - d1) < 0.05)
	W.control({"do": "pick", "id": "servo1"})
	yes("dazu gewählt: sichtbar mit «Nur Auswahl»", "servo1" in _v6()["visible"])
	W.control({"do": "solo", "id": "head"})
	W.control({"do": "whole"})
	yes("vom Einzelteil zurück: wieder nur die Auswahl", not ("tub" in _v6()["visible"]) and "kleb_mic" in _v6()["visible"])
	# clear
	(_u("sel_clear") as Button).pressed.emit()
	i = _v6()
	eq("«Auswahl leeren»: leer", i["msel"], [])
	eq("«Auswahl leeren»: «Nur Auswahl» aus", i["nur"], false)
	eq("«Auswahl leeren»: nichts blau", i["blue"], [])
	eq("«Auswahl leeren»: alle Teile wieder", (i["visible"] as Array).size(), n0)
	yes("Kamera wieder weit (%.3f)" % W.dist, W.dist > 0.4)
	# the tab «Teile»: ticks too
	W.control({"do": "tab", "name": "teile"})
	var pk: CheckBox = null
	for k in W.v6._ui:
		if str(k).begins_with("page_ck_") and is_instance_valid(W.v6._ui[k]) and str((W.v6._ui[k] as CheckBox).get_meta("id", "")) == "kleb_pam":
			pk = W.v6._ui[k]
	yes("Häkchen im Reiter «Teile» (K4)", pk != null)
	if pk != null:
		pk.button_pressed = true
		eq("Häkchen im Reiter «Teile» = ausgewählt", _v6()["msel"], ["kleb_pam"])
	W.control({"do": "tab", "name": "uebersicht"})
	# a click in the picture: add, again: remove
	W.control({"do": "sel_clear"})
	var hit := ""
	for y in [0.55, 0.65, 0.75, 0.45, 0.85]:
		W.control({"do": "click", "x": 0.5, "y": y})
		if not (_v6()["msel"] as Array).is_empty():
			hit = str(_v6()["msel"][0])
			W.control({"do": "click", "x": 0.5, "y": y})
			break
	yes("Klick ins Bild nimmt ein Teil dazu (%s)" % hit, hit != "")
	eq("nochmals klicken = wieder heraus", _v6()["msel"], [])
	var tx = JSON.parse_string(FileAccess.get_file_as_string("res://i18n/texte.json"))
	for k in ["Auswahl", "Nur Auswahl", "Auswahl leeren", "Klebehalter", "Sockel", "Drehteil", "Druckteile", "Zukaufteile", "%d Teile ausgewählt", "Teile ankreuzen"]:
		for L in ["en", "fr", "it", "rm"]:
			yes("Text «%s» %s" % [k, L], tx.has(k) and str((tx[k] as Dictionary).get(L, "")) != "")
	W.close()
	W.open()
	W.control({"do": "case", "value": "v6"})
	eq("wieder geöffnet: Auswahl leer", _v6()["msel"], [])
	W.control({"do": "case", "value": "v5"})
	W.close()
	if FileAccess.file_exists(W.MEIN_PFAD):
		DirAccess.remove_absolute(ProjectSettings.globalize_path(W.MEIN_PFAD))
