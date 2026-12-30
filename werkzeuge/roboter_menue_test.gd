extends SceneTree
## Test «Roboter-Labor, Menü als Seiten» (Nr. sim-69, Besitzer 30.12.2026; vorher 5 Reiter, 28.11.2026). Ohne Bild. Geprüft:
##   · Kopf: Modell in Orange, hinter ⓘ «Roboter-Labor», Versionsanzeige = «Sim » + VERSION aus main.gd, Erklärungen, Tasten
##   · Startseite und vier Hauptseiten; die alten Reiter-Namen (/control «tab») führen auf ihre Seite; «‹ Zurück»; UI.set_open
##   · Auswahlliste «Modell» mit Bild je Eintrag; jede Variante aus VARIANTEN ist wählbar, die aktive ist ausgewählt
##   · ALLE 12 MODELLE DURCHGEKLICKT, nur über sichtbare Knöpfe: jedes Bedienelement von vor dem Umbau (Bestand in
##     testdaten/roboter_menue_vorher.json, aufgenommen im alten Menü, mit Anzahl) ist noch da und erreichbar. Was weg ist, steht in
##     WEG (vom Besitzer gestrichen), was anders heisst in ERSATZ, was es vorher doppelt gab in EINMAL, Ring-Teile ohne Ring in OHNE_RING
##   · breit, Tablet, Handy quer und hoch: auf jeder Seite × oder «‹ Zurück», nichts ragt hinaus, am Finger jeder Knopf mindestens 44 hoch
##   · «Körper verschieben» zeigt seine Regler erst, wenn es an ist; Steuerleiste ab Werk zu, ein gespeicherter Stand bleibt
##   · das Suchfeld (Treffer aus allen Seiten, «Kein Treffer»), auch mit der Tastatur (die Buchstaben fahren dann nicht)
##   · Kein Zeichen im Bedienfeld, das die Schrift nicht kann (leere Kästchen; ▾ ▸ der Simulator-Gruppen ausgenommen)
##   · Symbole (Besitzer 28.11.2026 23:38): jeder Knopf des Labors (Bedienfeld, Leiste in der Ansicht, Fahr-Leiste) hat eine
##     gezeichnete Skizze, jede Skizze lässt sich rendern; Schalter «Text» / «Symbol + Text» / «Nur Symbol» wirkt (Text weg,
##     Text im Tooltip, Suche findet ihn weiter), wird gespeichert und kommt nach dem Neuöffnen wieder
##   cd simulator3d && <godot> --headless --path . -s "$PWD/../werkzeuge/roboter_menue_test.gd"   (absoluter Pfad nötig)
## Ende: «Roboter-Menü-Test OK» oder «SCRIPT ERROR: Roboter-Menü-Test: …» (Exit-Code 0 / 1).

const T = preload("res://scripts/i18n.gd")
const BEW = preload("res://scripts/roboter_bewegung.gd")
const GEL = preload("res://scripts/roboter_gelaende.gd")
const MAIN_GD = preload("res://scripts/main.gd")
const L = preload("res://scripts/roboter_labor.gd")
const MODELL = preload("res://scripts/roboter_modell.gd")
const SYM = preload("res://scripts/roboter_symbole.gd")
const UI = preload("res://scripts/ui_style.gd")

# «Art Name» wie in testdaten/roboter_menue_vorher.json
const WEG := ["Knopf Alle zuklappen", "Knopf Nur Gruppen", "Knopf Alle aufklappen",      # vom Besitzer gestrichen
	"Knopf Fahren"]                                          # der frühere Reiter «Fahren» ist die Startseite selbst
const ERSATZ := {"Knopf Power-Mode": "Knopf Power", "Knopf Neu aufstellen (R)": "Knopf Neu", "Knopf Neu hinstellen (R)": "Knopf Neu",
	"Schalter Untere Leiste mit Steuerung ein / aus": "Knopf Steuerung", "Schalter Kamerabild klein einblenden (K)": "Knopf Kamerabild",
	"Schalter Info-Feld oben links einblenden (I)": "Knopf Info", "Knopf Kamera": "Knopf Kamerabild",
	"Knopf Feedback zum Roboter-Labor": "Knopf Feedback",
	"Regler Füsse seitlich": "Regler Spurbreite beim Gehen (Fuss links bis Fuss rechts)"}      # derselbe Wert (spreiz); der Pro hat nur den ersten
const EINMAL := ["Knopf Frei", "Knopf Seite", "Knopf Oben", "Knopf Roboter-Kamera", "Regler Körperhöhe über dem Boden", "Knopf Ring öffnen (gerade)",
	"Knopf Neu aufstellen (R)", "Schalter Physik anhalten (P)"]
const OHNE_RING := ["Knopf Ring rollen / öffnen", "Knopf Im Ring rollen (die Füsse stossen, Kurve = Ring neigen)", "Knopf Ring öffnen (gerade)", "Knopf Einrollen und öffnen",
	"Schalter Riegel darf schliessen (Ring)", "Schalter Im Ring rollen statt gehen", "Knopf Nur stossen", "Knopf A: Beine stemmen an den Ecken",
	"Knopf B: Beine als Speichen-Kreis", "Knopf C: Füsse passen sich an", "Regler Höhe über Boden (0 = auf den Ecken, mehr = auf Stelzen)",
	"Regler Spurbreite beim Rollen (Fuss links bis Fuss rechts)", "Knopf Im Ring rollen", "Knopf Messen (diese Methode)",
	"Knopf Alle Methoden vergleichen", "Knopf Reihe Höhe (C)", "Knopf Reihe Spurbreite (C)", "Schalter Beste Methode als Standard übernehmen",
	"Knopf Ring"]                                          # (der Modus «Ring» der Steuerleiste bleibt, die Pose «Ring» nicht)
const MODELLE_ALLE := ["8", "6", "4", "3", "2", "k4", "kp", "k6", "robi", "q4", "mover", "wagen"]

var main
var lab
var errs := []
var step := 0
var t_start := 0.0
var t0 := 0.0


func _initialize() -> void:
	for f in ["user://roboter_labor.json", "user://roboter_steuerung.json"]:
		var p := ProjectSettings.globalize_path(f)
		if FileAccess.file_exists(p):
			DirAccess.remove_absolute(p)
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main
	t_start = Time.get_ticks_msec() / 1000.0


func check(name: String, ok: bool, detail := "") -> void:
	print(("  ok   " if ok else "  FEHLER ") + name + ("" if detail == "" else "  (" + detail + ")"))
	if not ok:
		errs.append(name + ("" if detail == "" else " (" + detail + ")"))


func now() -> float:
	return Time.get_ticks_msec() / 1000.0


func controls(n: Node, out: Array) -> Array:
	if n is Control:
		out.append(n)
	for c in n.get_children():
		controls(c, out)
	return out


static func passt(c: Control, txt: String, art: String) -> bool:
	if art == "tip":
		return c.tooltip_text == txt
	var t := ""
	if c is Button:
		t = (c as Button).text
	elif c is Label:
		t = (c as Label).text
	else:
		return false
	return t.strip_edges() == txt if art == "=" else t.contains(txt)


func _process(_dt: float) -> bool:
	if now() - t_start > 700.0:
		errs.append("Zeit abgelaufen in Schritt %d" % step)
		return _end()
	match step:
		0:
			if now() - t_start < 2.0:
				return false
			main.control({"action": "roboter", "do": "open", "variante": "8"})
			lab = main.roboter
			t0 = now()
			step = 1
		1:
			if now() - t0 < 1.5:
				return false
			# Kopf und ⓘ
			var ver: Label = lab._w.get("version")
			var soll: String = "Sim " + MAIN_GD.VERSION
			check("ⓘ ist zu, bis man es antippt", not ver.is_visible_in_tree())
			(lab.menue._w["info"] as Button).pressed.emit()
			check("ⓘ: Versionsanzeige = «Sim » + VERSION (main.gd)", ver.text == soll and ver.is_visible_in_tree(), "%s / %s" % [ver.text, soll])
			var tl: Label = lab._w.get("titel")
			check("ⓘ: «Roboter-Labor» in Orange wie die Kupplung", tl.is_visible_in_tree() and tl.get_theme_color("font_color").is_equal_approx(Color("#ef9f27"))
					and L.AKZENT.is_equal_approx(MODELL.FARBE["kupplung"]))
			var it: Label = lab.menue._w["info_text"]
			check("ⓘ: Erklärung und Tasten", it.text.contains(T.t("Tasten")) and it.text.count("\n") > 15, str(it.text.length()))
			(lab.menue._w["info"] as Button).pressed.emit()
			check("Modell im Kopf in Orange", (lab._w["modell"] as Control).is_visible_in_tree() and (lab._w["modell"] as Control).get_theme_color("font_color").is_equal_approx(L.AKZENT))
			# Seiten
			check("Startseite und 4 Hauptseiten: Haltung, Bauen, Welt, Messen", L.TABS.map(func(x): return x[0]) == ["fahren", "haltung", "bauen", "welt", "messen"]
					and ["haltung", "bauen", "welt", "messen"].all(func(t): return (lab._w["tab_" + t] as Button).is_visible_in_tree()))
			check("Zeile «Bauen» mit eigenem Schlüssel «Labor|Bauen» (en «Build»), angezeigt ohne «Labor|»", (lab._w["tab_bauen"] as Button).text == L.tx("Labor|Bauen")
					and not (lab._w["tab_bauen"] as Button).text.contains("|") and T.lookup("Labor|Bauen", "en") == "Build", (lab._w["tab_bauen"] as Button).text)
			var alt_ok := true
			var alt_det := []
			for alt in L.TAB_ALT:
				lab.control({"do": "tab", "value": alt})
				var want: String = L.TAB_ALT[alt][0]
				var grp: Control = lab._gruppen.get(L.TAB_ALT[alt][1])
				if lab.tab != want or lab.info().get("tab") != want or grp == null or not grp.is_visible_in_tree():
					alt_ok = false
					alt_det.append(alt)
			check("Alte Reiter-Namen führen auf die Seite ihrer Gruppe", alt_ok, ", ".join(alt_det))
			lab.set_tab("fahren")
			UI.set_open(lab._gruppen["ki"], true)              # («Mehr» auf der Seite Haltung geht dafür nicht auf, die Seite schon)
			var ki_da: bool = lab._gruppen["ki"].is_visible_in_tree() and lab.menue.pfad == ["fahren", "haltung", "ki"]
			var zb: Button = lab.menue._w["zurueck"]
			zb.pressed.emit()
			var hal: bool = lab.tab == "haltung" and (lab._w["page_haltung"] as Control).visible and zb.is_visible_in_tree()
			zb.pressed.emit()
			check("Seite öffnen, «‹ Zurück» zweimal bis zur Startseite", ki_da and hal and lab.tab == "fahren" and not zb.is_visible_in_tree() and (lab._w["page_fahren"] as Control).visible,
					"%s %s %s" % [ki_da, hal, lab.tab])
			# Modell
			var ob: OptionButton = lab._w.get("modell")
			var ids := []
			var pics := true
			for i in ob.item_count:
				if not ob.is_item_disabled(i):
					ids.append(str(ob.get_item_metadata(i)))
				pics = pics and ob.get_item_icon(i) != null
			var want_ids: Array = (L.VARIANTEN + L.VARIANTEN_K).map(func(x): return x[0])
			var all_in := want_ids.all(func(v): return v in ids)
			check("Auswahlliste «Modell»: jede Variante wählbar, mit Bild, aktive ausgewählt", all_in and pics
					and str(ob.get_item_metadata(ob.selected)) == lab.variante, "%s / %s" % [ids, want_ids])
			var stick_ok := false
			lab.set_tab("richtung")
			for c in controls(lab._gruppen["richtung"], []):
				if c.get_script() == load("res://scripts/roboter_stick.gd") and (c as Control).is_visible_in_tree():
					stick_ok = true
			check("Stick in der Gruppe «Richtung» (Seite Steuerung)", stick_ok and lab.menue.pfad[-1] == "steuerung")
			check("Steuerleiste ab Werk zu, unten nur «Ansicht»", not lab.steu.leiste and not (lab.steu._ui["bar"] as Control).visible
					and (lab._w["viewbar"] as Control).get_child_count() == 1 and not (lab._w["ansicht_feld"] as Control).visible)
			var ST = load("res://scripts/roboter_steuerung.gd").new()
			lab.steu.set_leiste(true)
			ST.laden()
			var an: bool = ST.leiste
			lab.steu.set_leiste(false)
			check("Steuerleiste: der gespeicherte Stand bleibt", an)
			# Suche: über alle Seiten
			lab.set_tab("fahren")
			lab.menue.suche_zeigen(true)
			lab.suche(T.t("Reibung am Boden").to_lower())
			var hit: Control = null
			for c in controls(lab._w["panel"], []):
				if passt(c, T.t("Reibung am Boden"), "="):
					hit = c
			var other_hidden: bool = not (lab._gruppen["gang"] as Control).is_visible_in_tree() and not (lab._w["stopp_btn"] as Control).is_visible_in_tree()
			check("Suche findet «Reibung am Boden» (Welt › Physik) von der Startseite aus", hit != null and hit.is_visible_in_tree() and other_hidden)
			lab.suche("zzzz-nichts")
			check("Suche ohne Treffer: «Kein Treffer»", (lab._w["kein_treffer"] as Control).visible)
			lab.suche("")
			check("Suche leer: alles wie vorher (nur die offene Seite)", not (lab._w["kein_treffer"] as Control).visible
					and (lab._w["page_fahren"] as Control).visible and not (lab._w["page_welt"] as Control).visible
					and (lab._w["stopp_btn"] as Control).is_visible_in_tree() and not (lab._gruppen["gang"] as Control).visible
					and not (lab.menue.seiten["physik"]["box"] as Control).visible, "%s %s %s %s %s %s" % [(lab._w["kein_treffer"] as Control).visible, (lab._w["page_fahren"] as Control).visible,
					(lab._w["page_welt"] as Control).visible, (lab._w["stopp_btn"] as Control).is_visible_in_tree(), (lab._gruppen["gang"] as Control).visible, (lab.menue.seiten["physik"]["box"] as Control).visible])
			lab.suche(T.t("Posen").to_lower())
			(lab.menue.seiten["posen"]["zeile"] as Button).pressed.emit()
			check("Treffer antippen öffnet seine Seite, die Suche ist zu", lab.menue.pfad[-1] == "posen" and lab._such == "" and not (lab._w["suche"] as Control).visible
					and (lab._w["pose_bogen"] as Control).is_visible_in_tree())
			lab.set_tab("fahren")
			(lab.menue._w["lupe"] as Button).pressed.emit()
			for e in [[KEY_W, 119], [KEY_E, 101]]:
				var ev := InputEventKey.new()
				ev.keycode = e[0]
				ev.unicode = e[1]
				ev.pressed = true
				root.push_input(ev)
			check("Lupe: die Tastatur schreibt ins Suchfeld, der Roboter fährt nicht", (lab._w["suche"] as LineEdit).text == "we" and not lab.steu._keys.has(KEY_W), (lab._w["suche"] as LineEdit).text)
			lab.menue.suche_zeigen(false)
			# Zeichen, die die Schrift nicht kann
			var f: Font = lab._w["panel"].get_theme_default_font()
			var miss := {}
			for c in controls(lab._w["panel"], []):
				var t := ""
				if c is Button:
					t = (c as Button).text
				elif c is Label:
					t = (c as Label).text
				for i in t.length():
					var ch := t.unicode_at(i)
					if ch > 32 and not t[i] in ["▾", "▸"] and not f.has_char(ch):
						miss[t[i]] = true
			check("Keine Zeichen, die die Schrift nicht kann (leere Kästchen)", miss.is_empty(), " ".join(miss.keys()))
			_symbole()
			# Variante wechseln über die Liste
			for i in ob.item_count:
				if str(ob.get_item_metadata(i)) == "4":
					ob.select(i)
					ob.item_selected.emit(i)
			t0 = now()
			step = 2
		2:
			if now() - t0 < 1.5:
				return false
			lab = main.roboter
			var ob2: OptionButton = lab._w.get("modell")
			check("Modell «4 Segmente» aus der Liste gewählt", lab.variante == "4" and lab.model.n() == 4 and str(ob2.get_item_metadata(ob2.selected)) == "4",
					"%s / %d" % [lab.variante, lab.model.n()])
			var gw: Button = lab._w["gang_welle"]
			check("Ansichtsart «Nur Symbol» nach dem Neuaufbau noch da", lab.symbol_modus == "symbol" and gw.text == "" and gw.icon != null)
			lab.control({"do": "symbole", "value": "beide"})
			_pick(ob2, "2")
			t0 = now()
			step = 3
		3:
			if now() - t0 < 1.5:
				return false
			lab = main.roboter
			var ring_teile: Array = lab._w["ring_need"]
			check("2 Segmente: kein Ring, darum keine Zeile «Ring» / «Rund rollen» und keine Ring-Knöpfe, sie sind auch gesperrt",
					lab.model.n() == 2 and (lab._w["ring_btn"] as Button).disabled and not (lab._gruppen["ring"].get_meta("card") as Control).visible
					and not (lab._gruppen["rund"].get_meta("card") as Control).visible and ring_teile.all(func(c): return c is HSlider or not (c as Control).visible))
			_pick(lab._w["modell"], "k4")
			t0 = now()
			step = 4
		4:
			if now() - t0 < 1.5:
				return false
			lab = main.roboter
			lab.set_tab("messen")
			var rund_card: Control = lab._gruppen["rund"].get_meta("card")
			var ring_card: Control = lab._gruppen["ring"].get_meta("card")
			lab.suche("")
			check("Vierbeiner: Gruppen «Rund rollen» und «Im Ring rollen» ausgeblendet (auch nach der Suche)",
					lab.variante == "k4" and not rund_card.visible and not ring_card.visible, lab.variante)
			var ohne := knoepfe().filter(func(b): return not (b as Button).has_meta("sym") or (b as Button).icon == null)
			check("Vierbeiner: jeder Knopf mit Symbol (Posen, Gangarten, Abläufe)", ohne.is_empty(),
					", ".join(ohne.map(func(b): return (b as Button).text)))
			step = 5
			_begehen_alle()
		6:
			return _end()
	return false


# ---- alle Modelle durchklicken ----------------------------------------------------------------------------------------------------------
func name_von(c: Control) -> String:
	"""wie beim Aufnehmen des Bestands im alten Menü"""
	if c is OptionButton:
		return "Liste " + c.tooltip_text
	if c is CheckButton:
		return "Schalter " + (c as Button).text
	if c is Button:
		return "Knopf " + ((c as Button).text if (c as Button).text != "" else c.tooltip_text)
	if c is HSlider:
		var b := c.get_parent().get_child(0)
		if not b is Label:
			return "Regler " + (b.get_child(0) as Label).text
		var t := (b as Label).text
		for i in t.length():
			if t[i].is_valid_int() or t[i] == "-":
				return "Regler " + t.left(i).strip_edges()
		return "Regler " + t
	if c is LineEdit:
		return "Feld " + (c as LineEdit).placeholder_text
	if c.get_script() == load("res://scripts/roboter_stick.gd"):
		return "Stick " + str(c.achsen)
	return ""


var gesehen := {}                      # instance id -> «Art Name»
var maengel := {}
var ort := ""


func _sehen() -> void:
	"""alles, was jetzt sichtbar ist, und wie es liegt"""
	for i in 3:
		await process_frame
	var bild: Vector2 = lab.get_viewport().get_visible_rect().size
	var pn: Control = lab._w["panel"]
	for c in controls(lab.win, []):
		if not c.is_visible_in_tree():
			continue
		var nm := name_von(c)
		if nm.contains(" ") and nm.split(" ", true, 1)[1] != "":
			gesehen[c.get_instance_id()] = nm
		if not (c is BaseButton or c is HSlider or c is LineEdit):
			continue
		var r: Rect2 = c.get_global_rect()
		var im_feld := pn.is_ancestor_of(c)
		var rechts: float = pn.get_global_rect().end.x if im_feld else (pn.global_position.x if pn.visible and (lab._w["area"] as Control).visible else bild.x)
		if r.position.x < -1.0 or r.end.x > rechts + 1.0:
			maengel["%s: %s ragt hinaus (%d … %d von %d)" % [ort, nm, r.position.x, r.end.x, rechts]] = true
		if c.size.x + 1.0 < c.get_combined_minimum_size().x:
			maengel["%s: %s ist zu schmal" % [ort, nm]] = true
		if lab.touch and c is BaseButton and r.size.y < 43.5:
			maengel["%s: %s nur %d hoch" % [ort, nm, r.size.y]] = true
	if pn.visible:
		var x_da := controls(pn, []).any(func(c): return c is Button and c.tooltip_text == T.t("Schliessen (Esc)") and c.is_visible_in_tree())
		var z_da: bool = (lab.menue._w["zurueck"] as Control).is_visible_in_tree()
		if not x_da or z_da == (lab.menue.pfad.size() < 2):
			maengel["%s: × oder «‹ Zurück» fehlt" % ort] = true


func _druecken(b: Button) -> void:
	if not b.is_visible_in_tree() or b.disabled:
		maengel["%s: «%s» nicht anzutippen" % [ort, b.text]] = true
	b.pressed.emit()


func _seite(v: String) -> void:
	"""diese Seite: ansehen, jede Klappe öffnen, jede Zeile hinein und wieder zurück"""
	var id: String = lab.menue.pfad[-1]
	var box: Control = lab.menue.seiten[id]["box"]
	ort = "%s %s" % [v, id]
	await _sehen()
	if id == "fahren" and lab.menue._w.has("wahl"):
		_druecken(lab.menue._w["wahl"])
		await _sehen()
		_druecken(lab.menue._w["wahl"])
	if (lab.menue._w["info"] as Control).is_visible_in_tree():
		_druecken(lab.menue._w["info"])
		await _sehen()
		_druecken(lab.menue._w["info"])
	for z in controls(box, []).filter(func(c): return c.has_meta("ziel") and c.is_visible_in_tree()):
		await _hinein(z, v, id)
	for b in lab._sub_folds(box):
		var k: Button = (b.get_meta("wrap") as Node).get_child(1)
		if not k.is_visible_in_tree():
			continue
		_druecken(k)
		ort = "%s %s «%s»" % [v, id, k.text]
		await _sehen()
		for z in controls(b, []).filter(func(c): return c.has_meta("ziel") and c.is_visible_in_tree()):
			await _hinein(z, v, id)
			ort = "%s %s «%s»" % [v, id, k.text]


func _hinein(z: Button, v: String, von: String) -> void:
	_druecken(z)
	if lab.menue.pfad[-1] != str(z.get_meta("ziel")):
		maengel["%s: «%s» öffnet %s" % [v, z.text, lab.menue.pfad[-1]]] = true
		return
	await _seite(v)
	_druecken(lab.menue._w["zurueck"])
	if lab.menue.pfad[-1] != von:
		maengel["%s: Zurück von %s führt nach %s" % [v, z.text, lab.menue.pfad[-1]]] = true


func _begehen_alle() -> void:
	T.set_lang("de")                                       # (der Bestand ist deutsch aufgenommen)
	var alt: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(ProjectSettings.globalize_path("res://").path_join("../werkzeuge/testdaten/roboter_menue_vorher.json")))
	check("Bestand für alle 12 Modelle", alt.size() == 12 and MODELLE_ALLE.all(func(v): return alt.has(v)))
	lab.feedback_on = true
	for groesse in [[Vector2i(1280, 720), false, "breit"], [Vector2i(1180, 820), true, "Tablet"], [Vector2i(844, 390), true, "quer"], [Vector2i(390, 844), true, "hoch"]]:
		root.size = groesse[0]
		for v in MODELLE_ALLE:
			var tt := now()
			lab.control({"do": "close"})
			lab.control({"do": "open", "variante": v})
			lab.touch = groesse[1]
			lab.menue.finger(lab.win)
			lab.steu.set_leiste(false)
			for i in 8:
				await process_frame
			var kz: Control = lab.menue._w.get("koerper_zusatz")
			var kz_zu := kz == null or not kz.visible
			if not lab.fahrzeug() and v != "robi" and groesse[2] == "breit":
				lab.set_tab("koerper")
				for i in 60:                                  # (er muss erst still stehen)
					await process_frame
				lab.steu.aktion("koerper")
				for i in 40:
					await process_frame
				check("%s: «Körper verschieben» zeigt seine Regler erst, wenn es an ist" % v, kz_zu and lab.steu.koerper and kz.is_visible_in_tree())
			lab.set_paused(true)
			gesehen = {}
			lab.set_panel(true)
			lab.set_tab("fahren")
			await _seite("%s %s" % [groesse[2], v])
			if groesse[2] == "breit":
				(lab.menue._w["lupe"] as Button).pressed.emit()
				await _sehen()
				(lab.menue._w["lupe"] as Button).pressed.emit()
			# «Ansicht» und die Steuerleiste (auf dem Handy bei geschlossenem Bedienfeld)
			lab.set_panel(not lab._schmal())
			ort = "%s %s Ansicht" % [groesse[2], v]
			await process_frame
			_druecken(lab._w["ansicht_btn"])
			await _sehen()
			var af: Rect2 = (lab._w["ansicht_feld"] as Control).get_global_rect()
			if af.position.y < 0.0 or af.end.y > root.size.y:
				maengel[ort + ": Feld «Ansicht» ragt hinaus %s" % af] = true
			_druecken(lab.steu._ui["chip"])
			lab.ansicht_zeigen(false)
			ort = "%s %s Leiste" % [groesse[2], v]
			await _sehen()
			if groesse[2] == "breit":
				_vergleich(v, alt[v])
			print("  %s %s: %d Elemente, %.1f s" % [groesse[2], v, gesehen.size(), now() - tt])
			lab.set_paused(false)
		check("%s: alle 12 Modelle durchgeklickt, nichts ragt hinaus, alles gross genug" % groesse[2], maengel.is_empty(), "\n      ".join(maengel.keys()))
		maengel = {}
	main.roboter.control({"do": "close"})
	step = 6


func _vergleich(v: String, alt: Dictionary) -> void:
	var jetzt := {}
	for t in gesehen.values():
		jetzt[t] = int(jetzt.get(t, 0)) + 1
	var ring := v in ["8", "6", "4"]
	var fehlt := []
	for t in alt:
		var n := int(alt[t])
		var such: String = t
		if t in WEG:
			continue
		if t in OHNE_RING and not ring:
			if t != "Knopf Ring" or not v in ["3", "2"]:
				continue
			n = 1                                             # (die Steuerleiste hat den Modus «Ring» weiter)
		if t.begins_with("Knopf Anleitung"):              # steht hinter ⓘ der Seite «Steuerung»
			if not "\n".join(lab.menue.seiten["steuerung"]["info"]).contains("Controller"):
				fehlt.append(t)
			continue
		if ERSATZ.has(t) and not (t == "Regler Füsse seitlich" and v == "kp"):
			such = ERSATZ[t]
			n = 1
		if t in EINMAL:
			n = 1
		if int(jetzt.get(such, 0)) < n:
			fehlt.append("%s (%d von %d)" % [t, int(jetzt.get(such, 0)), n])
	check("%s: jede frühere Bedienfunktion erreichbar (%d Einträge)" % [v, alt.size()], fehlt.is_empty(), ", ".join(fehlt))


func knoepfe() -> Array:
	"""every plain button of the lab (no switches, lists, rows that open a page, fold rows or drawn crosses)"""
	var out := []
	for c in controls(lab.win, []):
		if not c is Button or c is CheckButton or c is OptionButton or (c as Button).flat or c.has_meta("rahmen"):
			continue
		out.append(c)
	return out


func _symbole() -> void:
	# jede Skizze lässt sich rendern
	var bad := []
	var keys: Array = SYM.SYM.keys()
	for m in L.MODELLE:
		keys.append("modell_" + m[0])
	for k in keys:
		if SYM.textur(k, 40) == null:
			bad.append(k)
	check("Jede Skizze lässt sich rendern (%d)" % keys.size(), bad.is_empty(), ", ".join(bad))
	# ab Werk «Symbol + Text»: jeder Knopf mit Skizze und Text
	check("Ab Werk «Symbol + Text»", lab.symbol_modus == "beide", lab.symbol_modus)
	var ks := knoepfe()
	var ohne := []
	for b in ks:
		var bb := b as Button
		if not bb.has_meta("sym") or not SYM.has(str(bb.get_meta("sym"))) or bb.icon == null or bb.text == "":
			ohne.append(bb.text if bb.text != "" else bb.tooltip_text)
	check("Jeder Labor-Knopf hat ein Symbol und Text (%d Knöpfe)" % ks.size(), ohne.is_empty() and ks.size() > 60, ", ".join(ohne))
	var ob: OptionButton = lab._w["modell"]
	var pics := true
	for i in ob.item_count:
		pics = pics and ob.get_item_icon(i) != null and ob.get_item_icon(i).get_width() >= 48
	check("Liste «Modell»: gezeichnete Skizze je Modell (scharf, 2× gerendert)", pics)
	# Nur Symbol: Text im Tooltip, Raster breiter, Suche findet den Knopf weiter
	var gang: Button = lab._w["gang_welle"]
	var txt := gang.text
	lab.control({"do": "symbole", "value": "symbol"})
	var leer := ks.filter(func(b): return not (b as Button).has_meta("sym_fest") and ((b as Button).text != "" or (b as Button).icon == null
			or not (b as Button).tooltip_text.contains(str((b as Button).get_meta("sym_txt")))))
	check("«Nur Symbol»: kein Text, Symbol da, Text im Tooltip", leer.is_empty() and gang.tooltip_text.begins_with(txt),
			", ".join(leer.map(func(b): return str((b as Button).get_meta("sym_txt")))))
	check("«Nur Symbol»: mehr Knöpfe pro Zeile, die Zeilen der Seiten behalten ihren Namen", (gang.get_parent() as GridContainer).columns >= 4
			and (lab._w["tab_welt"] as Button).text == T.t("Welt"))
	lab.set_tab("haltung")
	lab.suche(txt.to_lower())
	check("«Nur Symbol»: Suche findet «%s» über den Tooltip" % txt, gang.is_visible_in_tree())
	lab.suche("")
	lab.set_tab("fahren")
	lab._save_store()
	var d = JSON.parse_string(FileAccess.get_file_as_string("user://roboter_labor.json"))
	check("Ansichtsart gespeichert", typeof(d) == TYPE_DICTIONARY and str(d.get("symbole", "")) == "symbol")
	lab.control({"do": "symbole", "value": "text"})
	var mit := ks.filter(func(b): return (b as Button).icon != null and not (b as Button).has_meta("sym_fest"))
	check("«Text»: keine Symbole, Text zurück", mit.is_empty() and gang.text == txt
			and (gang.get_parent() as GridContainer).columns == 2)
	lab.control({"do": "symbole", "value": "beide"})
	check("«Symbol + Text» wieder: Symbol und Text", gang.icon != null and gang.text == txt and lab.info().get("symbole") == "beide")
	# Zeichen auch in den Tooltips (nur Symbol zeigt dort den Text)
	var f: Font = lab._w["panel"].get_theme_default_font()
	var miss := {}
	for b in ks:
		var t := (b as Button).tooltip_text + (b as Button).text
		for i in t.length():
			if t.unicode_at(i) > 32 and not f.has_char(t.unicode_at(i)):
				miss[t[i]] = true
	check("Keine fehlenden Zeichen in Knopf-Texten und Tooltips", miss.is_empty(), " ".join(miss.keys()))
	lab.control({"do": "symbole", "value": "symbol"})     # bleibt beim Wechsel der Variante (Neuaufbau) erhalten: Schritt 2


func _pick(ob: OptionButton, id: String) -> void:
	for i in ob.item_count:
		if str(ob.get_item_metadata(i)) == id:
			ob.select(i)
			ob.item_selected.emit(i)


func _end() -> bool:
	if errs.is_empty():
		print("Roboter-Menü-Test OK")
		quit(0)
	else:
		printerr("SCRIPT ERROR: Roboter-Menü-Test: " + " | ".join(errs))
		quit(1)
	return true
