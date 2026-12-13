extends SceneTree
## Test «Unterlagen» in der Werkstatt «Bauen» des Simulators (ohne Bild, real-werkstatt-unterlagen 13.12.2026, wie MoveEye 639we):
## Besitzer: «Zwei Knöpfe oben im Reiter «Verkabeln»», «MoveEye und Simulator»; dazu «Pin-Belegung + Stromlaufplan (Verkabeln)»,
## «Offene Punkte Verkabelung (Hinweis)», «Einrichtung Raspberry Pi (Software)», «SSD statt Speicherkarte (Wartung)». Prüft:
## unterlagen.json + die zwei JPG (Bild lädt, 795 × 1560 / 823 × 1177), Verkabeln: Knöpfe «📌 Pin-Belegung (Pi 5)» und
## «⚡ Stromlaufplan» oben (vor dem Kasten «Offen» und dem Plan), Kasten mit zwei Punkten; Knopf = Ansicht mit Titel und ✕,
## zoomen / Einpassen / verschieben, ✕ schliesst; Software → Einrichtung, Wartung → SSD (Text da); Esc schliesst zuerst die
## Ansicht; Französisch (Knopf, Hinweis «nur auf Deutsch»); Texte in 5 Sprachen. Drucken: «🔧 Nachrüsten (provisorisch)» (Taster-
## Führung + Stopfen, Gehäuse 6.3.5; Besitzer: «Drucken: als «Nachrüsten (provisorisch)»») mit v6 und 5.4, beide STL speichern
## (Grösse stimmt), Skizze öffnet, Französisch.
##   cd simulator3d && <godot> --headless --path . -s "$PWD/../werkzeuge/werkstatt_unterlagen_test.gd"   (absoluter Pfad nötig)
## Ende: «Werkstatt-Unterlagen-Test OK» oder «SCRIPT ERROR: Werkstatt-Unterlagen-Test: …» (Exit-Code 0 / 1).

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
const T = preload("res://scripts/i18n.gd")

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
		print("Werkstatt-Unterlagen-Test OK")
		quit(0)
	else:
		for e in errs:
			push_error("Werkstatt-Unterlagen-Test: " + str(e))
		quit(1)
	return true


func _index(pv: Node, n: Node) -> int:
	"""position of n (or its ancestor) among the children of pv"""
	var x := n
	while x != null and x.get_parent() != pv:
		x = x.get_parent()
	return x.get_index() if x != null else -1


func _test() -> void:
	var D = JSON.parse_string(FileAccess.get_file_as_string("res://inhalte/gehaeuse/unterlagen.json"))
	yes("unterlagen.json lesbar", D is Dictionary)
	if not D is Dictionary:
		return
	yes("Daten: Bilder pinout + strom, Dokumente einrichtung + ssd", D["bilder"].has("pinout") and D["bilder"].has("strom") and D["doks"].has("einrichtung") and D["doks"].has("ssd"))
	eq("Daten: zwei offene Punkte", (D["offen"] as Array).size(), 2)
	T.set_lang("de")
	W.mein = {"var": {}, "done": []}
	W.set_meta("no_shell", true)
	W.open()
	var U = W.wu
	yes("werkstatt_unterlagen.gd geladen", U != null and U.ok())
	for id in ["pinout", "strom"]:
		var tx: ImageTexture = U.texture(id)
		yes("Bild %s lädt (JPG roh aus res://)" % id, tx != null)
		if tx != null:
			eq("Bild %s Grösse" % id, [tx.get_width(), tx.get_height()], [int(D["bilder"][id]["w"]), int(D["bilder"][id]["h"])])
	W.set_tab("verkabeln")
	var pv: VBoxContainer = W._w["pv"]
	var bp: Button = U._ui.get("btn_pinout")
	var bs: Button = U._ui.get("btn_strom")
	yes("Verkabeln: zwei Knöpfe", bp != null and bs != null and is_instance_valid(bp) and is_instance_valid(bs))
	if bp == null or bs == null:
		return
	eq("Knopf 1", bp.text, "📌 Pin-Belegung (Pi 5)")
	eq("Knopf 2", bs.text, "⚡ Stromlaufplan")
	var plan_i := -1
	for c in pv.get_children():
		if c is Control and (c as Control).custom_minimum_size == Vector2(960, 470):
			plan_i = c.get_index()
			break
	var hi := -1
	for c in pv.get_children():
		if c is Label and (c as Label).text == "VERKABELN":
			hi = c.get_index()
	var ib := _index(pv, bp)
	var io := _index(pv, U._ui["offen"])
	yes("Knöpfe oben (gleich nach der Überschrift %d), dann «Offen» (%d, %d)" % [hi, ib, io], hi >= 0 and ib == hi + 1 and io == hi + 2)
	yes("Plan nach dem Kasten «Offen» (%d)" % plan_i, plan_i > io)
	eq("Kasten «Offen»: Titel", (U._ui["offen_titel"] as Label).text, "⚠ Offen")
	eq("Kasten «Offen»: zwei Punkte", U.info()["offen"], 2)
	bp.pressed.emit()
	var i: Dictionary = U.info()
	yes("Pin-Belegung offen", i["open"] and i["cur"] == "pinout")
	eq("Titel", i["title"], "Pin-Belegung (Pi 5)")
	eq("Bild in der Ansicht", i["tex"], [795, 1560])
	yes("✕ da", U._ui.has("x") and (U._ui["x"] as Button).text == "✕")
	(U._ui["zoom"] as Control).size = Vector2(900, 600)  # headless: give the picture area a size
	U.start()
	var s0: float = U.Z["s"]
	U.zoom(1.4)
	U.zoom(1.4)
	yes("zoomen (%.2f → %.2f)" % [s0, U.Z["s"]], U.Z["s"] > s0 * 1.5)
	var x0: float = U.Z["x"]
	U.move(Vector2(-60, -50))
	yes("verschieben", U.Z["x"] < x0 - 30)
	U.fit()
	yes("Einpassen = ganzes Bild", absf(U.Z["s"] - U.Z["min"]) < 0.0001 and U.Z["s"] <= 1.0)
	(U._ui["x"] as Button).pressed.emit()
	yes("✕ schliesst", not U.info()["open"] and W.is_open())
	W.control({"do": "unterlagen", "id": "strom"})
	eq("Stromlaufplan über /control", U.info()["tex"], [823, 1177])
	var ev := InputEventKey.new()
	ev.keycode = KEY_ESCAPE
	ev.pressed = true
	W._unhandled_key_input(ev)
	yes("Esc schliesst zuerst die Ansicht, Bauen bleibt offen", not U.info()["open"] and W.is_open())
	W.set_tab("software")
	var be: Button = U._ui.get("btn_einrichtung")
	yes("Software: Knopf «📘 Einrichtung Raspberry Pi»", be != null and is_instance_valid(be) and be.text == "📘 Einrichtung Raspberry Pi")
	if be != null:
		be.pressed.emit()
		yes("Einrichtung: Text da (%d)" % U.info()["doc"], U.info()["doc"] > 2000 and U.info()["title"] == "Einrichtung Raspberry Pi")
		yes("Deutsch: kein Hinweis «nur auf Deutsch»", not U.info()["note"])
		U.close()
	W.set_tab("wartung")
	var bd: Button = U._ui.get("btn_ssd")
	yes("Wartung: Knopf «💾 SSD statt Speicherkarte»", bd != null and is_instance_valid(bd) and bd.text == "💾 SSD statt Speicherkarte")
	T.set_lang("fr")
	W.set_tab("wartung")
	bd = U._ui.get("btn_ssd")
	eq("Französisch: Knopf", bd.text if bd != null else "", "💾 SSD au lieu de la carte mémoire")
	W.control({"do": "unterlagen", "id": "ssd"})
	yes("Französisch: Hinweis «nur auf Deutsch»", U.info()["note"] and U.info()["doc"] > 500)
	W.control({"do": "unterlagen", "id": ""})
	W.set_tab("verkabeln")
	eq("Französisch: «Offen»", (U._ui["offen_titel"] as Label).text, "⚠ En suspens")
	T.set_lang("de")
	# «Nachrüsten (provisorisch)» in Drucken (Besitzer 13.12.2026: «Ich will dieses Teil auch in der Werkstatt verfügbar haben»)
	W.set_tab("drucken")
	var ni: Dictionary = U.info()
	yes("Drucken: Abschnitt «Nachrüsten» da", ni["nr"])
	eq("Drucken: Titel", ni["nr_titel"], "🔧 Nachrüsten (provisorisch)")
	eq("Drucken: zwei STL zum Speichern", ni["nr_stl"], 2)
	for fn in ["Taster_Fuehrung.stl", "Taster_Stopfen.stl"]:
		var sp: String = U.save_stl(fn)
		yes("STL %s gespeichert" % fn, sp != "" and FileAccess.get_file_as_bytes(sp).size() == int(D["dateien"][fn]["groesse"]))
	yes("Skizze öffnet in der Ansicht", U.open("taster_skizze") and U.info()["tex"] == [int(D["bilder"]["taster_skizze"]["w"]), int(D["bilder"]["taster_skizze"]["h"])])
	U.close()
	W.set_case("v5")
	W.set_tab("drucken")
	yes("Drucken (5.4 = %s): Abschnitt «Nachrüsten» auch da" % str(not W.v6.on), U.info()["nr"])
	W.set_case("v6")
	T.set_lang("fr")
	W.set_tab("drucken")
	eq("Französisch: Titel «Nachrüsten»", U.info()["nr_titel"], "🔧 Équipement ultérieur (provisoire)")
	T.set_lang("de")
	var tj = JSON.parse_string(FileAccess.get_file_as_string("res://i18n/texte.json"))
	for k in ["Offen", "Noch nicht geklärt – vor dem Löten prüfen:", "Dieses Dokument gibt es nur auf Deutsch.", "Einpassen", "Vergrössern",
			"Verkleinern", "Ziehen = verschieben · zwei Finger / Rad = zoomen · Doppeltipp = Zoom", "STL speichern", "Dazu braucht es", "Einbau",
			"Gespeichert: %s", "🔧 Nachrüsten (provisorisch)", "Führung für Taster PSW", "Stopfen mit Lasche (fürs Loch Ø 3)"]:
		for L in ["en", "fr", "it", "rm"]:
			yes("Text «%s» %s" % [k, L], tj.has(k) and str((tj[k] as Dictionary).get(L, "")) != "")
	for o in D["offen"]:
		for L in ["de", "en", "fr", "it", "rm"]:
			yes("offener Punkt %s: %s" % [o["id"], L], str(o["text"].get(L, "")) != "")
	W.close()
	yes("Bauen zu: Ansicht zu", not U.info()["open"])
