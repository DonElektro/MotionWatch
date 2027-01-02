extends SceneTree
## Test Gehäuse v7 Beta (Beta-2) in der Werkstatt des Simulators (ohne Bild; real-v7-beta1, Besitzer 14.12.2026 19:16 / Fragebogen 21:44 / 21:48,
## wie MoveEye 639wd + 639wg): dritte Wahl «v7 Beta (ungetestet)» neben «v6 (Standard)» (5.4 wie bisher nur, wenn angeboten), dieselben
## Knöpfe wie v6 (Teile antippen, Haube / Halterung, Auswahl, Kopf), eigenes Modell (K1–K4 im Unterteil, keine Teile 38–41), eigene Daten
## (Hinweis «ungetestet», Nachmessen, 26 Teile; Beta-2 mit Regenhaube 42 + U-Teil 45, Knopf «Regenhaube»), Druck-ZIP «geh7-beta-N», «Platte zusammenstellen» mit den v7-Teilen,
## Wahl in «Mein Bau» gemerkt, zurück auf v6 = v6-Modell wie bisher. Texte en / fr / it / rm.
##   cd simulator3d && <godot> --headless --path . -s "$PWD/../werkzeuge/werkstatt_v7_test.gd"   (absoluter Pfad nötig)
## Ende: «Werkstatt-v7-Test OK» oder «SCRIPT ERROR: Werkstatt-v7-Test: …» (Exit-Code 0 / 1).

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
		print("Werkstatt-v7-Test OK")
		quit(0)
	else:
		for e in errs:
			push_error("Werkstatt-v7-Test: " + str(e))
		quit(1)
	return true


func _texte(n: Node) -> String:
	var s := ""
	if n is Label:
		s += (n as Label).text + "\n"
	elif n is Button:
		s += (n as Button).text + "\n"
	for c in n.get_children():
		s += _texte(c)
	return s


func _test() -> void:
	# --- Daten und Modell
	var D = JSON.parse_string(FileAccess.get_file_as_string("res://inhalte/gehaeuse/v7_beta.json"))
	yes("v7_beta.json lesbar", D is Dictionary and (D["teile"] as Array).size() >= 20)
	yes("Pin: Release geh7-beta-N (eigene Linie, nie geh6 / geh-X.Y.Z)", str(D["download"]["tag"]).begins_with("geh7-beta-")
		and str(D["download"]["url"]).ends_with("/releases/download/" + str(D["download"]["tag"]) + "/" + str(D["download"]["datei"])))
	yes("Hinweis «Beta – ungetestet»", str(D["hinweis"]["de"]).to_lower().find("ungetestet") >= 0)
	var nrs := []
	for t in D["teile"]:
		nrs.append(str(t["nr"]))
	yes("Beta-2 mit Regenhaube 42 und U-Teil 45", "42" in nrs and "45" in nrs and "01" in nrs and "34" in nrs and "43" in nrs and "44" in nrs)
	yes("Klebehalter 38–41 fest im Unterteil (keine eigenen Teile)", not ("38" in nrs) and not ("41" in nrs))
	var nm := ""
	for n in D["nachmessen"]:
		nm += str(n["de"]) + " "
	for wort in ["Taster", "Moosgummi", "Rastmasse", "PETG-Brücken", "Gaze", "X1206", "Gummiband", "Seitendeckel 07", "Bandzug", "Schraubhalt",
			"U-Teil", "Lampe weiss", "Lichtkegel"]:
		yes("Nachmessen: " + wort, nm.find(wort) >= 0)
	var M = JSON.parse_string(FileAccess.get_file_as_string("res://inhalte/gehaeuse/gehaeuse_v7_beta_modell.json"))
	var ids := []
	for e in M["teile"]:
		ids.append(str(e["id"]))
	yes("Modell: wie v6 mit Haube, Halter, Kopf; ohne K1–K4 einzeln", "tub" in ids and "haube" in ids and "halter_hinten" in ids and "head" in ids and not ("kleb_mic" in ids))
	yes("Beta-4: Lüfterhalter 20 und Luftkanal 21 entfallen", not ("20" in nrs) and not ("21" in nrs) and not ("fanholder" in ids) and not ("duct" in ids) and not ("cooler" in ids))
	yes("Beta-4: SSD-Karte, Folientastatur, Ladebuchse, Lade-LED, Haube 43 im Modell", "ssd_karte" in ids and "folientastatur" in ids and "ladebuchse" in ids and "lade_led" in ids and "haube_klein" in ids)
	yes("Modell Beta-2: Regenhaube, U-Teil, Gummiband", "regenhaube" in ids and "u_teil" in ids and "gummiband" in ids)
	var TX = JSON.parse_string(FileAccess.get_file_as_string("res://i18n/texte.json"))
	for k in ["v7 Beta (ungetestet)", "Druckteile v7 Beta", "Druckdateien v7 Beta", "Montage v7 Beta – kurz", "Gehäuse v7 Beta",
			"Bauen – Gehäuse v7 Beta (ungetestet)", "Einkauf v7 Beta – alles für ein Gerät", "Alle Druckdaten v7 Beta herunterladen (ZIP, %s MB)",
		"Regenhaube", "Regenhaube (42, 45, Gummiband) ein- oder ausblenden"]:
		var e = TX.get(k, {})
		yes("Text in en/fr/it/rm: " + k, e is Dictionary and str(e.get("en", "")) != "" and str(e.get("fr", "")) != "" and str(e.get("it", "")) != "" and str(e.get("rm", "")) != "")
	eq("fr: v7 bêta", str(TX.get("v7 Beta (ungetestet)", {}).get("fr", "")), "v7 bêta (non testé)")
	# --- Werkstatt: v6 ab Werk, dann v7
	if FileAccess.file_exists(W.MEIN_PFAD):
		DirAccess.remove_absolute(ProjectSettings.globalize_path(W.MEIN_PFAD))
	W.mein = {"var": {}, "done": []}
	W.v6.on = W._v6_ab_werk()
	W.set_meta("no_shell", true)
	W.open()
	var i: Dictionary = W.control({"do": "case", "value": "v6"})
	eq("v6 gewählt", i["v6"]["linie"], "v6")
	yes("v6: Modell mit den Klebehaltern (%d Teile)" % int(i["v6"]["loaded"]), "kleb_mic" in (i["v6"]["visible"] as Array))
	yes("Auswahl: v6 · v7 Beta", W.v6._ui.has("case_v6") and W.v6._ui.has("case_v7") and (W.v6._ui["case_row"] as Control).visible)
	eq("5.4 nur wenn angeboten", (W.v6._ui["case_v5"] as Control).visible, not W.V6.nur())
	yes("Reihenfolge: v6, v7 Beta", (W.v6._ui["case_v6"] as Control).get_index() < (W.v6._ui["case_v7"] as Control).get_index())
	i = W.control({"do": "case", "value": "v7"})
	eq("v7 gewählt", i["v6"]["on"], true)
	eq("v7: Linie", i["v6"]["linie"], "v7")
	yes("v7: Modell geladen (%d)" % int(i["v6"]["loaded"]), int(i["v6"]["loaded"]) >= 30)
	var vis: Array = i["v6"]["visible"]
	yes("v7: Unterteil, Deckel, Kopf sichtbar", "tub" in vis and "lid" in vis and "head" in vis)
	yes("v7: keine Klebehalter K1–K4 als eigene Teile", not ("kleb_mic" in vis) and not ("kleb_pam" in vis))
	eq("v7: 5.x-Teile ausgeblendet", int(i["visible"]), 0)
	eq("v7: Hinweis sichtbar", i["v6"]["warn"], true)
	eq("v7: 26 Druckteile", int(i["v6"]["teile"]), (D["teile"] as Array).size())
	eq("v7: Pin", str(i["v6"]["pin"]["sha256"]), str(D["download"]["sha256"]))
	yes("v7: Knopf gedrückt", (W.v6._ui["case_v7"] as Button).button_pressed and not (W.v6._ui["case_v6"] as Button).button_pressed)
	yes("v7: Titel", str((W._w["title"] as Label).text).find("v7") >= 0)
	eq("Wahl gemerkt", str(W.mein.get("geh", "")), "v7")
	# alle Knöpfe wie v6: Haube / Halterung, Teil antippen, Auswahl, Kopf
	W.v6.set_toggle("haube", true)
	yes("v7: «Haube» zeigt die Transporthaube 34 Beta", "haube" in (W.info()["v6"]["visible"] as Array))
	W.v6.set_toggle("haube", false)
	yes("v7: «Haube» aus", not ("haube" in (W.info()["v6"]["visible"] as Array)))
	# real-v7-beta2: Knopf «Regenhaube» (42, 45, Gummiband), höchstens eine Haube aufs Mal, Farbe anders als die Transporthaube
	yes("v7: Knopf «Regenhaube» sichtbar", W.v6._ui.has("tg_regen") and (W.v6._ui["tg_regen"] as Control).visible)
	eq("v7: Knopf heisst «Regenhaube»", str((W.v6._ui["tg_regen"] as Button).text), "Regenhaube")
	vis = W.info()["v6"]["visible"]
	yes("v7: Regenhaube beim Öffnen aus", not ("regenhaube" in vis) and not ("u_teil" in vis) and not ("gummiband" in vis))
	(W.v6._ui["tg_regen"] as Button).button_pressed = true
	vis = W.info()["v6"]["visible"]
	yes("v7: «Regenhaube» zeigt 42, U-Teil 45, Gummiband", "regenhaube" in vis and "u_teil" in vis and "gummiband" in vis and not ("haube" in vis))
	W.v6.set_toggle("haube", true)
	vis = W.info()["v6"]["visible"]
	yes("v7: nur eine Haube aufs Mal (Transporthaube ein = Regenhaube aus)", "haube" in vis and not ("regenhaube" in vis))
	eq("v7: Knopf Regenhaube wieder aus", (W.v6._ui["tg_regen"] as Button).button_pressed, false)
	W.v6.set_toggle("haube", false)
	# gehaeuse-5: Kabel am Kopf (biegen sich mit), Knöpfe nach Art, weitere Farben gehören zum Bauteil
	W.v6.set_zeigen("kabel", true)
	W.set_inner(true)
	W.set_explode(0.0)
	var ka: Dictionary = W.info()["v6"]["kabel"]
	vis = W.info()["v6"]["visible"]
	yes("v7: Schrauben der Regenhaube nur mit der Regenhaube", not ("schrauben_regen" in vis))
	yes("v7: Kabel am Kopf da und ab Werk sichtbar", ka["da"] and ka["sichtbar"] and ka["variante"] == "lang")
	yes("v7: starre Schlaufe weg, Kabel im Gehäuse da", not ("kabel_schlaufe" in vis) and not ("kabel_kopf_innen" in vis) and "kabel_i2c" in vis)
	yes("v7: Knöpfe Kabel / Geplante Teile / Kleinteile", (W.v6._ui["art_row"] as Control).visible and str((W.v6._ui["art_kabel"] as Button).text) == "Kabel zeigen")
	W.v6.set_toggle("regen", true)
	eq("v7: mit Regenhaube die kurze Schlaufe", W.info()["v6"]["kabel"]["variante"], "kurz")
	W.v6.kabel.stelle(130.0, 0.0, true)
	yes("v7: kurze Schlaufe über 108° zu kurz (rot)", W.info()["v6"]["kabel"]["zu_kurz"])
	W.v6.set_toggle("regen", false)
	W.v6.set_zeigen("kabel", false)
	vis = W.info()["v6"]["visible"]
	yes("v7: «Kabel zeigen» aus = alle Kabel weg", not W.info()["v6"]["kabel"]["sichtbar"] and not ("kabel_i2c" in vis) and not ("kabel_i2c_2" in vis))
	var gem = JSON.parse_string(FileAccess.get_file_as_string("user://bauen_zeigen.json"))
	yes("v7: Wahl gespeichert", gem is Dictionary and gem["kabel"] == false)
	W.v6.set_zeigen("kabel", true)
	W.v6.set_zeigen("geplant", false)
	vis = W.info()["v6"]["visible"]
	yes("v7: geplante Teile aus", not ("relais" in vis) and not ("relais_2" in vis) and "mikrofon" in vis)
	W.v6.set_zeigen("geplant", true)
	W.set_explode(1.0)
	yes("v7: zerlegt keine biegsamen Kabel", not W.info()["v6"]["kabel"]["sichtbar"])
	W.set_explode(0.0)
	eq("v7: weitere Farbe gehört zum Bauteil", W.v6.haupt("mikrofon_2"), "mikrofon")
	var gr_ok := true
	for g in W.v6.gruppen():
		if "mikrofon_2" in (g["teile"] as Array):
			gr_ok = false
	yes("v7: weitere Farben nicht in den Gruppen", gr_ok)
	W.set_inner(false)
	yes("v7: Regenhaube und Transporthaube unterscheidbar (Farbe)", str(W.v6.E["regenhaube"]["farbe"]) != str(W.v6.E["haube"]["farbe"]))
	i = W.control({"do": "pick", "id": "tub"})
	eq("v7: Teil anklicken", i["v6"]["sel"], "tub")
	yes("v7: Karte zeigt das Unterteil 01", str((W._w["name"] as Label).text).find("01") >= 0)
	W.v6.toggle("lid")
	yes("v7: Auswahl mehrerer Teile", "lid" in (W.info()["v6"]["msel"] as Array))
	W.v6.clear_sel()
	yes("v7: Kopf-Schieber da", W.v6.kopf != null and not (W.v6.kopf.info() as Dictionary).is_empty())
	# Reiter
	for tb in ["teile", "einkauf", "drucken"]:
		W.control({"do": "tab", "name": tb})
		var txt := _texte(W._w["pv"])
		yes("v7 %s: Hinweis oben" % tb, txt.find(str(W.v6.WK.erster_satz(W.v6.tx(D["hinweis"]))[0])) >= 0)   # real-werkstatt-klappen: der erste Satz bleibt sichtbar, der Rest eingeklappt
		var want: String = {"teile": W.v6.tx(D["teile"][0]["name"]), "einkauf": "CHF", "drucken": str(D["download"]["sha256"]).left(16)}[tb]
		yes("v7 %s: v7-Liste (%s)" % [tb, want], txt.find(want) >= 0)
	yes("v7 drucken: Download-Knopf v7", W.v6._ui.has("dl_btn") and str((W.v6._ui["dl_btn"] as Button).text).find("v7") >= 0)
	var T7: Array = W.wu.teile()
	var n7 := 0
	for p in T7:
		if str(p["quelle"]) == "v7":
			n7 += 1
			yes("Platte: Kennung v7:%s" % p["nr"], str(p["id"]) == "v7:" + str(p["nr"]))
		yes("Platte: keine v6-Teile, wenn v7 gewählt", str(p["quelle"]) != "v6")
	eq("Platte zusammenstellen: alle v7-Teile", n7, (D["teile"] as Array).size())
	W.control({"do": "step", "n": 5})
	eq("v7: Montage-Schritt 5 (Taster PSW)", W.v6.step, 5)
	# gemerkt, wieder geöffnet
	W.close()
	W.mein = {"var": {}, "done": []}
	W._mein_load()
	eq("Wahl v7 bleibt in «Mein Bau»", str(W.mein.get("geh", "")), "v7")
	W.v6.on = W._v6_ab_werk()
	eq("wieder geöffnet: v7", W.v6.linie, "v7")
	W.open()
	yes("wieder geöffnet: v7-Modell", not ("kleb_mic" in (W.info()["v6"]["visible"] as Array)) and int(W.info()["v6"]["loaded"]) >= 30)
	# zurück auf v6
	i = W.control({"do": "case", "value": "v6"})
	eq("zurück auf v6", i["v6"]["linie"], "v6")
	yes("v6: wieder mit den Klebehaltern", "kleb_mic" in (i["v6"]["visible"] as Array))
	yes("v6: Hinweis v6", W.v6.tx(W.v6.D["hinweis"]).find("v7") < 0)
	yes("v6: keine Kabel am Kopf, keine Knöpfe dafür", not i["v6"]["kabel"]["da"] and not (W.v6._ui["art_row"] as Control).visible)
	yes("v6: kein Knopf «Regenhaube»", not (W.v6._ui["tg_regen"] as Control).visible)
	var n6 := 0
	for p in W.wu.teile():
		if str(p["quelle"]) == "v6":
			n6 += 1
	eq("Platte: wieder die v6-Teile", n6, (W.v6.D["teile"] as Array).size())
	W.close()
