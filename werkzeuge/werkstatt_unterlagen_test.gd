extends SceneTree
## Test «Unterlagen» in der Werkstatt «Bauen» des Simulators (ohne Bild, real-werkstatt-unterlagen 13.12.2026, wie MoveEye 639we):
## Besitzer: «Zwei Knöpfe oben im Reiter «Verkabeln»», «MoveEye und Simulator»; dazu «Pin-Belegung + Stromlaufplan (Verkabeln)»,
## «Offene Punkte Verkabelung (Hinweis)», «Einrichtung Raspberry Pi (Software)», «SSD statt Speicherkarte (Wartung)». Prüft:
## unterlagen.json + die zwei JPG (Bild lädt, 795 × 1560 / 823 × 1177), Verkabeln: Knöpfe «📌 Pin-Belegung (Pi 5)» und
## «⚡ Stromlaufplan» oben (vor dem Kasten «Offen» und dem Plan), Kasten mit zwei Punkten; Knopf = Ansicht mit Titel und ✕,
## zoomen / Einpassen / verschieben, ✕ schliesst; Software → Einrichtung, Wartung → SSD (Text da); Esc schliesst zuerst die
## Ansicht; Französisch (Knopf, Dokument übersetzt); Texte in 5 Sprachen. Drucken: «🔧 Spezialteile (provisorisch)» (Taster-
## Führung + Stopfen, Kopf + Seitendeckel SG90, Dreh-Adapter, K1–K4, Platte «Zusatzteile»; Gehäuse 6.3.6) mit v6 und 5.4, STL speichern
## (Grösse stimmt); «Platte zusammenstellen» (Sim 3.99.0): Liste = v6-Teile + Spezialteile, «Alle Zusatzteile», Auftrag an DruckStudio
## (STL base64 + Menge), «3MF über MoveEye» = /build/platte?t=…
## (Grösse stimmt), Skizze öffnet, Französisch. «💾 DruckStudio herunterladen» (Sim 3.101.0): Knopf immer da, Hinweis darunter,
## neueste druckstudio-* mit .exe (kein Entwurf, nur github.com), ohne Antwort die Release-Seite.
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
	eq("Daten: ein offener Punkt (Wärmebild-Kabel geklärt 13.12.2026)", (D["offen"] as Array).size(), 1)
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
	eq("Kasten «Offen»: ein Punkt (Lampen-Vorwiderstände)", U.info()["offen"], 1)
	bp.pressed.emit()
	var i: Dictionary = U.info()
	yes("Pin-Belegung offen", i["open"] and i["cur"] == "pinout")
	eq("Titel", i["title"], "Pin-Belegung (Pi 5)")
	eq("Bild in der Ansicht", i["tex"], [int(D["bilder"]["pinout"]["w"]), int(D["bilder"]["pinout"]["h"])])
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
	eq("Stromlaufplan über /control", U.info()["tex"], [int(D["bilder"]["strom"]["w"]), int(D["bilder"]["strom"]["h"])])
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
	yes("Französisch: Dokument übersetzt (kein Hinweis «nur auf Deutsch», ab Sim 3.99.0)", not U.info()["note"] and U.info()["doc"] > 500
			and "carte mémoire" in str((U._ui["doc"] as RichTextLabel).get_parsed_text()))
	W.control({"do": "unterlagen", "id": ""})
	W.set_tab("verkabeln")
	eq("Französisch: «Offen»", (U._ui["offen_titel"] as Label).text, "⚠ En suspens")
	T.set_lang("de")
	# «Spezialteile (provisorisch)» in Drucken (bis Sim 3.98 «Nachrüsten») (Besitzer 13.12.2026: «Ich will dieses Teil auch in der Werkstatt verfügbar haben»)
	W.set_tab("drucken")
	var ni: Dictionary = U.info()
	yes("Drucken: Abschnitt «Spezialteile» da", ni["nr"])
	eq("Drucken: Titel", ni["nr_titel"], "🔧 Spezialteile (provisorisch)")
	eq("Drucken: 9 Teile zum Speichern (Taster 2, SG90 2, Adapter 1, K1–K4)", ni["nr_stl"], 9)
	yes("Drucken: Knopf Platte «Zusatzteile»", U._ui.has("nr_platte") and is_instance_valid(U._ui["nr_platte"]))
	var pz: String = U.save_stl("MoveEye_Platte_Zusatzteile_X2D.3mf")
	yes("Platte «Zusatzteile» gespeichert (3MF)", pz.ends_with(".3mf") and FileAccess.get_file_as_bytes(pz).size() == int(D["dateien"]["MoveEye_Platte_Zusatzteile_X2D.3mf"]["groesse"]))
	# «Platte zusammenstellen» (Besitzer: «verschiedene Teile auswählen … auf eine Druckplatte verteilen»)
	var ids: Array = U.teile().map(func(p): return str(p["id"]))
	yes("Platte: alle v6-Druckteile + Spezialteile in der Liste (%d)" % ids.size(), ids.size() == U.w.v6.D["teile"].size() + 5 and "sp:kopf_sg90" in ids and "v6:01" in ids)
	U.pick("zusatz")
	eq("«Alle Zusatzteile» = 5 Spezialteile + K1–K4", U.auswahl().size(), 9)
	U.pick("")
	eq("«Keine»", U.auswahl().size(), 0)
	(U.wahl["sp:taster_stopfen"][0] as CheckBox).button_pressed = true
	(U.wahl["sp:taster_stopfen"][1] as SpinBox).value = 3
	(U.wahl["sp:kopf_sg90"][0] as CheckBox).button_pressed = true
	U.w.set_meta("ds_url", "http://127.0.0.1:9")
	yes("An DruckStudio: Auftrag gebaut", U.an_druckstudio() and U.last_ds["teile"].size() == 2)
	if U.last_ds.has("teile") and U.last_ds["teile"].size() == 2:
		eq("An DruckStudio: Menge", int(U.last_ds["teile"][0]["menge"]) + int(U.last_ds["teile"][1]["menge"]), 4)
		yes("An DruckStudio: STL als base64", Marshalls.base64_to_raw(str(U.last_ds["teile"][1]["stl"])).size() > 1000)
	U.ueber_moveeye()
	yes("3MF über MoveEye: Adresse /build/platte (%s)" % U.last_mw, U.last_mw.begins_with("/build/platte?t=") and "sp" in U.last_mw.uri_decode() and ":3" in U.last_mw.uri_decode())
	# «💾 DruckStudio herunterladen» (Sim 3.101.0 = MoveEye 4.90.0, Besitzer 14.12.2026): immer sichtbar, unter der Platte, neueste .exe
	var dlb: Button = U._ui.get("wp_dl")
	yes("Download-Knopf da (auch ohne DruckStudio)", dlb != null and is_instance_valid(dlb) and dlb.visible and U.info()["dl_btn"] and not U.ds_ok)
	if dlb != null:
		eq("Download-Knopf: Text", dlb.text, "💾 DruckStudio herunterladen")
		yes("Download-Knopf nach «An DruckStudio senden»", _index(U._ui["wp"], dlb) > _index(U._ui["wp"], U._ui["wp_ds"]))
		var hint_da := false
		for c in (U._ui["wp"] as Node).get_children():
			if c is Label and "Trotzdem ausführen" in (c as Label).text and "Nur Windows" in (c as Label).text:
				hint_da = c.get_index() == dlb.get_index() + 1
		yes("Hinweis Windows-Warnung gleich unter dem Knopf", hint_da)
	var L0 := [{"tag_name": "sim-3.100.0", "assets": [{"name": "MoveEyeSim3D.exe", "browser_download_url": "https://github.com/x/sim.exe"}]},
			{"tag_name": "druckstudio-0.3.0", "draft": true, "assets": [{"name": "DruckStudio.exe", "browser_download_url": "https://github.com/x/d030.exe"}]},
			{"tag_name": "druckstudio-0.2.9", "assets": [{"name": "LIESMICH.txt", "browser_download_url": "https://github.com/x/l.txt"}]},
			{"tag_name": "druckstudio-0.2.8", "assets": [{"name": "DruckStudio.exe", "browser_download_url": "https://github.com/x/d028.exe"}]},
			{"tag_name": "druckstudio-0.2.7", "assets": [{"name": "DruckStudio.exe", "browser_download_url": "https://github.com/x/d027.exe"}]}]
	eq("neueste .exe (kein Entwurf, nur druckstudio-*, mit .exe)", U.ds_neueste(L0), {"url": "https://github.com/x/d028.exe", "tag": "druckstudio-0.2.8"})
	eq("fremde Adresse gilt nicht", U.ds_neueste([{"tag_name": "druckstudio-1", "assets": [{"name": "D.exe", "browser_download_url": "http://evil.example/D.exe"}]}]), {})
	eq("keine Liste", U.ds_neueste(null), {})
	U.w.set_meta("ds_api", "kein-netz")
	dlb.pressed.emit()
	eq("ohne Antwort von GitHub: Release-Seite «druckstudio»", U.last_dl, U.DS_SEITE)
	U.w.remove_meta("ds_api")
	for fn in ["Taster_Fuehrung.stl", "Taster_Stopfen.stl"]:
		var sp: String = U.save_stl(fn)
		yes("STL %s gespeichert" % fn, sp != "" and FileAccess.get_file_as_bytes(sp).size() == int(D["dateien"][fn]["groesse"]))
	yes("Skizze öffnet in der Ansicht", U.open("taster_skizze") and U.info()["tex"] == [int(D["bilder"]["taster_skizze"]["w"]), int(D["bilder"]["taster_skizze"]["h"])])
	U.close()
	W.set_case("v5")
	W.set_tab("drucken")
	yes("Drucken (5.4 = %s): Abschnitt «Spezialteile» auch da" % str(not W.v6.on), U.info()["nr"])
	W.set_case("v6")
	T.set_lang("fr")
	W.set_tab("drucken")
	eq("Französisch: Titel «Spezialteile»", U.info()["nr_titel"], "🔧 Pièces spéciales (provisoires)")
	T.set_lang("de")
	var tj = JSON.parse_string(FileAccess.get_file_as_string("res://i18n/texte.json"))
	for k in ["Offen", "Noch nicht geklärt – vor dem Löten prüfen:", "Dieses Dokument gibt es nur auf Deutsch.", "Einpassen", "Vergrössern",
			"Verkleinern", "Ziehen = verschieben · zwei Finger / Rad = zoomen · Doppeltipp = Zoom", "STL speichern", "Dazu braucht es", "Einbau",
			"Gespeichert: %s", "🔧 Spezialteile (provisorisch)", "Führung für Taster PSW", "Stopfen mit Lasche (fürs Loch Ø 3)",
			"Platte zusammenstellen", "An DruckStudio senden", "3MF über MoveEye", "DruckStudio herunterladen", U.DS_HINT,
			"Suche die neueste Version auf GitHub …", "Download geöffnet: %s", "Release-Seite von DruckStudio geöffnet.", "Alle Zusatzteile", "entfällt mit der Gehäuse-Beta", "Kopf SG90 (statt 06)"]:
		for L in ["en", "fr", "it", "rm"]:
			yes("Text «%s» %s" % [k, L], tj.has(k) and str((tj[k] as Dictionary).get(L, "")) != "")
	for o in D["offen"]:
		for L in ["de", "en", "fr", "it", "rm"]:
			yes("offener Punkt %s: %s" % [o["id"], L], str(o["text"].get(L, "")) != "")
	W.close()
	yes("Bauen zu: Ansicht zu", not U.info()["open"])
