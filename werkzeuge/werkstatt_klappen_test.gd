extends SceneTree
## Test «Bauen» des Simulators: einklappbare Bereiche (ohne Bild, real-werkstatt-klappen 14.12.2026, wie MoveEye 639wa).
## Besitzer: «Kannst du gewisse Bereiche ein klappbar machen» (21:47); Drucken «Drucker passt» (22:00): offen = ZIP-Knopf / Status /
## Druckhinweis, «Druckplatten (3MF) (11)», Spezialteile-Überschrift + ⚠-Hinweis + Platten-Knopf; zu = «Einzelne Dateien aus dem ZIP
## (28)» (+ SHA-256), die 4 Gruppen der Spezialteile (je einzeln), «Platte zusammenstellen»; Verkabeln (22:01): zu = Verbindungen
## (Titel mit Anzahl); Hinweis-Kasten (22:03): nur der erste Satz, Rest + «Vor dem Druck nachmessen (N)» zu; Plan (22:07): MoveEye und
## Sim gleich, der Zustand wird gemerkt. Prüft auch: Antippen klappt auf, gemerkt nach dem Neuzeichnen und in user://, Französisch.
##   cd simulator3d && <godot> --headless --path . -s "$PWD/../werkzeuge/werkstatt_klappen_test.gd"   (absoluter Pfad nötig)
## Ende: «Werkstatt-Klappen-Test OK» oder «SCRIPT ERROR: Werkstatt-Klappen-Test: …» (Exit-Code 0 / 1).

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
const WK = preload("res://scripts/werkstatt_klappen.gd")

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
		print("Werkstatt-Klappen-Test OK")
		quit(0)
	else:
		for e in errs:
			push_error("Werkstatt-Klappen-Test: " + str(e))
		quit(1)
	return true


func _titel(body: Control) -> String:
	return str(body.get_meta("title", ""))


func _offen(body) -> bool:
	return body != null and is_instance_valid(body) and WK.offen(body)


func _klick(body: Control) -> void:
	"""tap the heading of a fold (UI.sub_fold: the button before the fold)"""
	var wrap: Control = body.get_meta("wrap")
	for c in wrap.get_children():
		if c is Button:
			(c as Button).pressed.emit()
			return


func _test() -> void:
	errs.append("Test nicht zu Ende gelaufen (Skriptfehler?)")      # removed at the very end: a script error mid-test stays red
	WK.vergessen()
	T.set_lang("de")
	W.mein = {"var": {}, "done": []}
	W.set_meta("no_shell", true)
	W.v6.on = true
	W.open()
	var V = W.v6
	var U = W.wu
	yes("v6 aktiv", V != null and V.on and V.ok())
	# Hinweis-Kasten (Seitenleiste und oben auf jeder Seite): nur der erste Satz, Rest + Liste zu
	var nm: int = (V.D.get("nachmessen", []) as Array).size()
	var wf = V._ui.get("warn_fold")
	yes("Hinweis: Klappe da", wf != null)
	if wf != null:
		eq("Hinweis: Titel", _titel(wf), "Vor dem Druck nachmessen (%d)" % nm)
		yes("Hinweis: zu", not _offen(wf))
	var hs: Array = WK.erster_satz(V.tx(V.D.get("hinweis")))
	eq("erster Satz", hs[0], "Gehäuse v6 ist der Standard.")
	# Drucken
	W.set_tab("drucken")
	var fe = V._ui.get("fold_einzel")
	var fp = V._ui.get("fold_platten")
	yes("Drucken: Download-Knopf sichtbar (nicht in einer Klappe)", V._ui.has("dl_btn") and (V._ui["dl_btn"] as Button).is_visible_in_tree())
	yes("Drucken: Klappen da", fe != null and fp != null)
	if fe != null and fp != null:
		eq("Einzeldateien: Titel", _titel(fe), "Einzelne Dateien aus dem ZIP (%d)" % (V.D["teile"] as Array).size())
		eq("Platten: Titel", _titel(fp), "Druckplatten (3MF) (%d)" % (V.D["platten"] as Array).size())
		yes("Einzeldateien zu, Platten offen", not _offen(fe) and _offen(fp))
	var N: Dictionary = W.DATA.BAU.get("nachruesten", {})
	var ng := 0
	for g in N.get("gruppen", []):
		var gb = U._ui.get("nr_fold_" + str(g["id"]))
		ng += 1
		yes("Spezialteile %s: zu, Titel mit Anzahl" % g["id"], gb != null and not _offen(gb) and _titel(gb).ends_with("(%d)" % (g["teile"] as Array).size()))
	eq("Spezialteile: 4 Gruppen", ng, 4)
	yes("Spezialteile: Platten-Knopf sichtbar", U._ui.has("nr_platte") and (U._ui["nr_platte"] as Button).is_visible_in_tree())
	var wp = U._ui.get("wp")
	yes("Platte zusammenstellen: ganz zu, Titel mit Anzahl", wp != null and not _offen(wp) and _titel(wp) == "🧩 Platte zusammenstellen (%d)" % U.teile().size())
	# antippen = auf, gemerkt (Neuzeichnen und Datei)
	if fe != null:
		_klick(fe)
		yes("Einzeldateien antippen = offen", _offen(fe))
	if fp != null:
		_klick(fp)
	var g0 := str(N["gruppen"][1]["id"])
	_klick(U._ui["nr_fold_" + g0])
	W.set_tab("verkabeln")
	W.set_tab("drucken")
	yes("gemerkt nach dem Neuzeichnen: Einzeldateien offen, Platten zu, Gruppe %s offen" % g0,
			_offen(V._ui.get("fold_einzel")) and not _offen(V._ui.get("fold_platten")) and _offen(U._ui.get("nr_fold_" + g0))
			and not _offen(U._ui.get("nr_fold_" + str(N["gruppen"][0]["id"]))))
	var j = JSON.parse_string(FileAccess.get_file_as_string(WK.PFAD))
	yes("gemerkt in user:// (%s)" % str(j), j is Dictionary and bool(j.get("g6-einzel", false)) and not bool(j.get("g6-platten", true)))
	# Verkabeln
	W.set_tab("verkabeln")
	var vf = W._w.get("wire_fold")
	var nv := 0
	for c in W.DATA.BAU["verkabelung"]["verbindungen"]:
		if W._ok(c.get("wenn")):
			nv += 1
	yes("Verkabeln: Verbindungen zu, «Verbindungen (%d)»" % nv, vf != null and not _offen(vf) and _titel(vf) == "Verbindungen (%d)" % nv)
	if vf != null:
		eq("Verkabeln: eine Karte je Verbindung", (vf as Node).get_child_count(), nv)
	# Einkauf (Besitzer 22:40 «Ja»): Umschalter bleibt, Gruppen + «Optional» je einzeln zu, Titel mit Anzahl, Gesamt sichtbar
	W.set_tab("einkauf")
	var bf: Array = V._ui.get("buy_folds", [])
	var P: Dictionary = {}
	for p in V.pakete():
		if p["id"] == V.pak:
			P = p
	var nz := 0
	var alle_zu := true
	for f in bf:
		alle_zu = alle_zu and not _offen(f)
		nz += (f as Node).get_child_count()
		yes("Einkauf: Titel mit Anzahl (%s)" % _titel(f), _titel(f).ends_with("(%d)" % (f as Node).get_child_count()))
	yes("Einkauf: %d Klappen, alle zu" % bf.size(), bf.size() >= 10 and alle_zu)
	eq("Einkauf: alle Zeilen in den Klappen", nz, (P.get("zeilen", []) as Array).size() + (P.get("extras", []) as Array).size())
	yes("Einkauf: Gesamt sichtbar", V._ui.has("buy_sum") and (V._ui["buy_sum"] as Label).is_visible_in_tree())
	yes("Einkauf: Umschalter da", V._ui.has("pak_basis"))
	# Französisch
	T.set_lang("fr")
	W.set_tab("verkabeln")
	vf = W._w.get("wire_fold")
	yes("Französisch: «Connexions (…)» (%s)" % _titel(vf), vf != null and _titel(vf).begins_with("Connexions ("))
	W.set_tab("drucken")
	yes("Französisch: «Fichiers seuls du ZIP (…)»", _titel(V._ui.get("fold_einzel")).begins_with("Fichiers seuls du ZIP ("))
	T.set_lang("de")
	var tj = JSON.parse_string(FileAccess.get_file_as_string("res://i18n/texte.json"))
	for k in ["Einzelne Dateien aus dem ZIP", "Verbindungen", "Vor dem Druck nachmessen", "Druckplatten (3MF)", "Platte zusammenstellen"]:
		for L in ["en", "fr", "it", "rm"]:
			yes("Text «%s» %s" % [k, L], tj.has(k) and str((tj[k] as Dictionary).get(L, "")) != "")
	W.close()
	WK.vergessen()
	errs.erase("Test nicht zu Ende gelaufen (Skriptfehler?)")
