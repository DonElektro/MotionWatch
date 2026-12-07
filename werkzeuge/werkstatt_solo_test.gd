extends SceneTree
## Test «Teil allein zeigen» in «Bauen» im Simulator (ohne Bild, mw-werkstatt-solo 02.12.2026, wie MoveEye 639wc / 639wd):
## 5.4 und v6 Beta: Teil anklicken → «Nur dieses Teil zeigen» (und Doppeltipp) → nur 1 Teil sichtbar, Kamera nah, zurück mit
## «Alle Teile» → alle wieder; v6: der Pan-Servo MG90S ist im Modell (mit Horn, Kugeln, Lager 61800, Stift), Explosion zeigt ihn.
##   cd simulator3d && <godot> --headless --path . -s "$PWD/../werkzeuge/werkstatt_solo_test.gd"   (absoluter Pfad nötig)
## Ende: «Werkstatt-Solo-Test OK» oder «SCRIPT ERROR: Werkstatt-Solo-Test: …» (Exit-Code 0 / 1).

const TT = preload("res://scripts/i18n.gd")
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
	_mein_weg()
	W.mein = {"var": {}, "done": []}
	W.v6.on = false
	W.set_meta("no_shell", true)
	W.open()
	_teil_54()
	_teil_v6()
	W.control({"do": "case", "value": "v5"})
	W.close()
	_mein_weg()
	if errs.is_empty():
		print("Werkstatt-Solo-Test OK")
		quit(0)
	else:
		for e in errs:
			push_error("Werkstatt-Solo-Test: " + str(e))
		quit(1)
	return true


func _mein_weg() -> void:
	if FileAccess.file_exists(W.MEIN_PFAD):
		DirAccess.remove_absolute(ProjectSettings.globalize_path(W.MEIN_PFAD))


func _treffer(sel_of: Callable) -> Vector2:
	"""a point of the 3D picture that hits a part (x / y 0..1), else (-1, -1)"""
	for p in [Vector2(0.5, 0.55), Vector2(0.5, 0.65), Vector2(0.45, 0.75), Vector2(0.55, 0.45), Vector2(0.5, 0.35), Vector2(0.5, 0.85)]:
		W.control({"do": "click", "x": p.x, "y": p.y})
		if str(sel_of.call()) != "":
			return p
	return Vector2(-1, -1)


func _teil_54() -> void:
	yes("5.4: Pan-Servo im Modell", W.parts.has("servo1") and W.parts.has("horn1") and W.parts.has("servo2"))
	var n0 := int(W.info()["visible"])
	W.control({"do": "pick", "id": "servo1"})
	eq("5.4: Knopf «Nur dieses Teil zeigen»", (W._w["solo_btn"] as Button).visible, true)
	eq("5.4: Hinweis Doppeltipp", (W._w["solo_hint"] as Control).visible, true)
	(W._w["solo_btn"] as Button).pressed.emit()
	var e: Dictionary = W.info()["einzel"]
	eq("5.4: nur dieses Teil", e["visible"], ["servo1"])
	yes("5.4: Kamera nah (%.3f)" % W.dist, W.dist < 0.25)
	yes("5.4: Knopf «Alle Teile» in der Karte", _texte(W.einzel._ui["btns"]).find(TT.t("Alle Teile")) >= 0)
	eq("5.4: «Wo es hingehört» beim Einzelteil", e["inset"], true)
	W.control({"do": "whole"})
	eq("5.4: «Alle Teile» – alle wieder", int(W.info()["visible"]), n0)
	eq("5.4: «Wo es hingehört» danach weg", W.info()["einzel"]["inset"], false)
	var p := _treffer(func(): return W.sel)
	yes("5.4: Klick ins Bild trifft ein Teil", p.x >= 0)
	if p.x >= 0:
		var i: Dictionary = W.control({"do": "dtap", "x": p.x, "y": p.y})
		eq("5.4: Doppeltipp – Einzelteil", i["einzel"]["mode"], "teil")
		eq("5.4: Doppeltipp – 1 Teil sichtbar", (i["einzel"]["visible"] as Array).size(), 1)
		W.control({"do": "whole"})
	eq("5.4: wieder ganz", W.einzel.mode, "")


func _teil_v6() -> void:
	var i: Dictionary = W.control({"do": "case", "value": "v6"})
	eq("v6 gewählt", i["v6"]["on"], true)
	eq("v6: kein «Wo es hingehört» von 5.4", i["einzel"]["inset"], false)
	for id in ["servo1", "horn1", "horn2", "balls", "bearing", "pin"]:
		yes("v6-Modell hat %s" % id, W.v6.P.has(id) and W.v6.pname(id) != id)
	var g: Array = W.v6.E.get("servo1", {}).get("groesse", [0, 0, 0])
	yes("v6: Pan-Servo so gross wie ein MG90S (%s)" % str(g), absf(float(g[0]) - 0.0124) < 0.001 and absf(float(g[2]) - 0.0325) < 0.0015)
	W.control({"do": "inner", "on": true})
	W.control({"do": "explode", "value": 1.0})
	var vis: Array = W.info()["v6"]["visible"]
	yes("v6: Explosion mit Innenleben zeigt Pan-Servo und Horn", "servo1" in vis and "horn1" in vis)
	var nv := vis.size()
	W.control({"do": "pick", "id": "servo1"})
	eq("v6: Knopf «Nur dieses Teil zeigen»", (W._w["solo_btn"] as Button).visible, true)
	yes("v6: Name Pan-Servo", str((W._w["name"] as Label).text).find("MG90S") >= 0)
	(W._w["solo_btn"] as Button).pressed.emit()
	i = W.info()
	eq("v6: nur dieses Teil", i["v6"]["visible"], ["servo1"])
	eq("v6: solo", i["v6"]["solo"], "servo1")
	yes("v6: Kamera rahmt das Teil ein (%.3f)" % W.dist, W.dist < 0.25)
	eq("v6: Knopf «Alle Teile»", (W._w["all_btn"] as Button).visible, true)
	yes("v6: Karte Einzelteil + Grösse", str((W._w["name"] as Label).text).find(TT.t("Einzelteil")) >= 0 and str((W._w["bom"] as Label).text).find("× ") >= 0)
	eq("v6: Explosion ruht", (W._w["explode"] as HSlider).editable, false)
	var d0: float = W.dist
	W.control({"do": "view", "yaw": 30.0, "pitch": 10.0, "dist": d0})
	eq("v6: drehen – weiter nur dieses Teil", W.info()["v6"]["visible"], ["servo1"])
	(W._w["all_btn"] as Button).pressed.emit()
	i = W.info()
	eq("v6: «Alle Teile» – solo aus", i["v6"]["solo"], "")
	eq("v6: «Alle Teile» – alle wieder", (i["v6"]["visible"] as Array).size(), nv)
	yes("v6: Kamera wieder weit (%.3f)" % W.dist, W.dist > 0.4)
	eq("v6: Explosion wieder frei", (W._w["explode"] as HSlider).editable, true)
	var p := _treffer(func(): return W.v6.sel)
	yes("v6: Klick ins Bild trifft ein Teil", p.x >= 0)
	if p.x >= 0:
		i = W.control({"do": "dtap", "x": p.x, "y": p.y})
		eq("v6: Doppeltipp – 1 Teil", (i["v6"]["visible"] as Array).size(), 1)
		yes("v6: Doppeltipp – solo", str(i["v6"]["solo"]) != "")
	var sp := 11                                      # the step with the pan servo (Runde 12: 12, after the fan step)
	for k in W.v6.steps().size():
		if "servo1" in (W.v6.steps()[k]["teile"] as Array):
			sp = k + 1
			break
	i = W.control({"do": "step", "n": sp})
	eq("v6: Montage-Schritt beendet «Nur dieses Teil»", i["v6"]["solo"], "")
	yes("v6: Schritt %d nennt den Pan-Servo" % sp, "servo1" in (W.v6.steps()[sp - 1]["teile"] as Array))
	W.control({"do": "solo", "id": "head"})
	eq("v6: Befehl solo", W.info()["v6"]["visible"], ["head"])
	W.control({"do": "whole"})
	eq("v6: Befehl whole", W.info()["v6"]["solo"], "")
	W.control({"do": "explode", "value": 0.0})


func _texte(n: Node) -> String:
	var out := ""
	for c in n.get_children():
		if c is Label:
			out += (c as Label).text + "\n"
		elif c is Button:
			out += (c as Button).text + "\n"
		out += _texte(c)
	return out
