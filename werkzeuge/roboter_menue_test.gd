extends SceneTree
## Test «Roboter-Labor, Menü» (Besitzer, Fragebogen 28.11.2026 14:49: 5 Reiter statt 9, Gruppen, Suche – nichts entfernt,
## nur umsortiert). Ohne Bild. Geprüft:
##   · Kopf: «Roboter-Labor» in Orange, Versionsanzeige rechts = «Sim » + VERSION aus main.gd, gezeichnetes Logo
##   · Genau 5 Reiter (Fahren, Haltung, Bauen, Welt, Messen); die alten 9 Namen (/control «tab») führen in den neuen Reiter
##   · Auswahlliste «Modell» mit Bild je Eintrag; jede Variante aus VARIANTEN ist wählbar, die aktive ist ausgewählt
##   · JEDE frühere Bedienfunktion (Liste VORHER: Knöpfe, Schalter, Regler der 9 alten Reiter) ist in der neuen Struktur da,
##     mindestens so oft wie vorher, und erreichbar (ihr Reiter gewählt, ihre Gruppe offen → sichtbar)
##   · «Alle zuklappen · Nur Gruppen · Alle aufklappen» und das Suchfeld (Treffer aus allen Reitern, «Kein Treffer»)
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

# Die Bedienfunktionen VOR dem Umbau (9 Reiter, Stand main 28.11.2026 + sim-ring-oeffnen): [Text, Art, wie oft mindestens]
#   Art «=»: Text eines Knopfs / Schalters / Regler-Titels genau so; «~»: Text enthält es; «tip»: Tooltip genau so
const VORHER := [
	# Form
	["Segmente", "=", 1], ["Halbe Breite", "=", 1], ["Halbe Breite Spitze", "=", 1], ["Länge Mittelteil", "=", 1],
	["Abstand im Gelenk", "=", 1], ["Oberschenkel", "=", 1], ["Unterschenkel", "=", 1], ["Mast der Kamera", "=", 1],
	["Massstab (Meter pro Einheit)", "=", 1], ["Masse je Segment", "=", 1], ["Masse je Bein", "=", 1],
	["Startwerte (modell.json)", "=", 1],
	# Gelenke
	["Kamera schwenken", "=", 1], ["Riegel darf schliessen (Ring)", "=", 1], ["Segmentgelenk 1", "~", 1], ["Beine an Segment 1", "~", 1],
	# Posen
	["Sofort (ohne Weg)", "=", 1], ["Füsse seitlich", "=", 1], ["Neu aufstellen (R)", "=", 1],
	["Körperhöhe über dem Boden", "=", 2], ["Ring öffnen (gerade)", "=", 2],
	# Bewegen
	["Körper passt sich dem Untergrund an", "=", 1], ["Im Ring rollen (die Füsse stossen, Kurve = Ring neigen)", "=", 1],
	["Kurve (− rechts, + links)", "=", 1], ["Tempo", "=", 1], ["Spurbreite beim Gehen (Fuss links bis Fuss rechts)", "=", 1],
	["Schrittlänge", "=", 1], ["Schritthöhe", "=", 1],
	# (die 9 Richtungsknöpfe und «an Ort drehen links / rechts» ersetzt der Besitzer am 28.11.2026 14:47 durch einen Stick mit
	#  Dreh-Regler, sim-robo-steuerung: geprüft unten unter «Stick in der Gruppe Richtung»)
	# Anzeigen
	["Servo-Last an den Gelenken (grün bis rot)", "=", 1], ["Schwerpunkt und Stützfläche", "=", 1],
	# Rund rollen
	["Höhe über Boden (0 = auf den Ecken, mehr = auf Stelzen)", "=", 1], ["Spurbreite beim Rollen (Fuss links bis Fuss rechts)", "=", 1],
	["Im Ring rollen", "=", 1], ["Stopp", "=", 1], ["Messen (diese Methode)", "=", 1], ["Alle Methoden vergleichen", "=", 1],
	["Reihe Höhe (C)", "=", 1], ["Reihe Spurbreite (C)", "=", 1], ["Beste Methode als Standard übernehmen", "=", 1],
	# Gelände
	["Im Ring rollen statt gehen", "=", 1], ["Alle nacheinander", "=", 1], ["Abbrechen", "=", 1],
	# Physik
	["Schwerkraft", "=", 1], ["Servo-Moment Segmentgelenk", "=", 1], ["Servo-Moment Bein", "=", 1], ["Servo-Tempo", "=", 1],
	["Reibung am Boden", "=", 1], ["Physik anhalten (P)", "=", 1], ["Festhalten: mittleres Segment in der Luft (F)", "=", 1],
	# Ansicht
	["Kamerabild klein einblenden (K)", "=", 1], ["Info-Feld oben links einblenden (I)", "=", 1], ["Ansicht folgt dem Roboter", "=", 1],
	# Kopf
	["Schliessen (Esc)", "tip", 1],
	# sim-robo-steuerung (28.11.2026): im Bedienfeld
	["Untere Leiste mit Steuerung ein / aus", "=", 1], ["Belegung …", "=", 1], ["Körper verschieben", "=", 1],
	["Loslassen = zur Mitte", "=", 1],
	# sim-gang-ki-a / -b: Gruppe «Gang-KI» (Fahren) und der Schalter im Gelände-Test
	["Mit der KI gehen", "=", 1], ["Mit der Gang-KI gehen", "=", 1],
]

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


static func vorher() -> Array:
	"""VORHER plus the lists that come from the constants (every pose, gait, sequence, ring method, terrain, view, variant)"""
	var out := VORHER.duplicate()
	for lst in [BEW.POSEN, BEW.GAENGE, BEW.ABLAEUFE, BEW.RING_METHODEN, GEL.NAMEN]:
		for e in lst:
			out.append([e[1], "=", 1])
	for v in [["Frei"], ["Seite"], ["Oben"], ["Roboter-Kamera"]]:
		out.append([v[0], "=", 1])                         # the group «Ansicht» (the bar in the view is outside the panel)
	return out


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


func page_of(c: Node) -> String:
	var n := c
	while n != null:
		for tb in L.TABS:
			if lab._w.get("page_" + tb[0]) == n:
				return tb[0]
		n = n.get_parent()
	return ""


func _process(_dt: float) -> bool:
	if now() - t_start > 200.0:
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
			# Kopf
			var ver: Label = lab._w.get("version")
			var soll: String = "Sim " + MAIN_GD.VERSION
			check("Versionsanzeige = «Sim » + VERSION (main.gd)", ver != null and ver.text == soll and ver.is_visible_in_tree(),
					"%s / %s" % [ver.text if ver != null else "-", soll])
			var tl: Label = lab._w.get("titel")
			check("Kopf «Roboter-Labor» in Orange wie die Kupplung", tl != null and tl.get_theme_color("font_color").is_equal_approx(Color("#ef9f27"))
					and L.AKZENT.is_equal_approx(MODELL.FARBE["kupplung"]))
			# Reiter
			check("5 Reiter: Fahren, Haltung, Bauen, Welt, Messen", L.TABS.map(func(x): return x[0]) == ["fahren", "haltung", "bauen", "welt", "messen"])
			var bl: Label = (lab._w["tab_bauen"] as Button).get_meta("label")
			check("Reiter «Bauen» mit eigenem Schlüssel «Labor|Bauen» (en «Build»), angezeigt ohne «Labor|»",
					bl.text == L.tx("Labor|Bauen") and not bl.text.contains("|") and T.lookup("Labor|Bauen", "en") == "Build", bl.text)
			var alt_ok := true
			var alt_det := []
			for alt in ["form", "gelenke", "posen", "bewegen", "anzeigen", "rund", "gelaende", "physik", "ansicht"]:
				lab.control({"do": "tab", "value": alt})
				var want: String = L.TAB_ALT[alt][0]
				var grp: Control = lab._gruppen.get(L.TAB_ALT[alt][1])
				if lab.tab != want or not (lab._w["page_" + want] as Control).visible or grp == null or not grp.is_visible_in_tree():
					alt_ok = false
					alt_det.append(alt)
			check("Alte Reiter-Namen führen in den neuen Reiter, ihre Gruppe offen", alt_ok, ", ".join(alt_det))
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
			# jede frühere Funktion da und erreichbar
			lab.fold_all("open")
			var cs := controls(lab._w["panel"], [])
			var fehlt := []
			var weg := []
			for e in vorher():
				var txt: String = T.t(e[0])
				var found := cs.filter(func(c): return passt(c, txt, e[1]))
				if found.size() < int(e[2]):
					fehlt.append("%s (%d/%d)" % [e[0], found.size(), e[2]])
					continue
				for c in found:
					var pg := page_of(c)
					if pg != "":
						lab.set_tab(pg)
					var ctl: Control = c
					if not ctl.is_visible_in_tree():
						weg.append(e[0])
						break
			check("Jede frühere Bedienfunktion ist im neuen Menü (%d Einträge)" % vorher().size(), fehlt.is_empty(), ", ".join(fehlt))
			check("… und erreichbar (Reiter gewählt, Gruppen offen → sichtbar)", weg.is_empty(), ", ".join(weg))
			var stick_ok := false
			lab.set_tab("fahren")
			for c in controls(lab._gruppen["richtung"], []):
				if c.get_script() == load("res://scripts/roboter_stick.gd") and (c as Control).is_visible_in_tree():
					stick_ok = true
			check("Stick in der Gruppe «Richtung» (Reiter Fahren)", stick_ok)
			# zuklappen / Nur Gruppen / aufklappen
			(lab._w["fold_close"] as Button).pressed.emit()
			var zu: bool = lab._gruppen.values().all(func(b): return not (b as Control).visible)
			(lab._w["fold_groups"] as Button).pressed.emit()
			var gr_auf: bool = lab._gruppen.values().all(func(b): return (b as Control).visible)
			var sub_zu: bool = lab._sub_folds(lab._gruppen["gelenke"]).all(func(b): return not (b.get_meta("fold") as Control).visible)
			(lab._w["fold_open"] as Button).pressed.emit()
			var sub_auf: bool = lab._sub_folds(lab._gruppen["gelenke"]).all(func(b): return (b.get_meta("fold") as Control).visible)
			check("Alle zuklappen · Nur Gruppen · Alle aufklappen", zu and gr_auf and sub_zu and sub_auf, "%s %s %s %s" % [zu, gr_auf, sub_zu, sub_auf])
			# Suche: über alle Reiter
			lab.set_tab("fahren")
			lab.fold_all("close")
			lab.suche(T.t("Reibung am Boden").to_lower())
			var hit: Control = null
			for c in controls(lab._w["panel"], []):
				if passt(c, T.t("Reibung am Boden"), "="):
					hit = c
			var other_hidden: bool = not (lab._gruppen["gang"].get_meta("card") as Control).visible
			check("Suche findet «Reibung am Boden» (Reiter Welt) vom Reiter Fahren aus", hit != null and hit.is_visible_in_tree() and other_hidden)
			lab.suche("zzzz-nichts")
			check("Suche ohne Treffer: «Kein Treffer»", (lab._w["kein_treffer"] as Control).visible)
			lab.suche("")
			check("Suche leer: alles wie vorher (nur der aktive Reiter)", not (lab._w["kein_treffer"] as Control).visible
					and (lab._w["page_fahren"] as Control).visible and not (lab._w["page_welt"] as Control).visible
					and (lab._gruppen["gang"].get_meta("card") as Control).visible)
			# Zeichen, die die Schrift nicht kann
			var f: Font = lab._w["panel"].get_theme_default_font()
			var miss := {}
			lab.fold_all("open")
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
			var hint_ok := false
			lab.set_tab("fahren")
			for c in controls(lab._gruppen["ring"], []):
				if passt(c, T.t("Ring braucht mindestens 4 Segmente"), "=") and c.is_visible_in_tree():
					hint_ok = true
			check("2 Segmente: Ring-Knopf gesperrt, Hinweis «Ring braucht mindestens 4 Segmente» in «Im Ring rollen»",
					lab.model.n() == 2 and hint_ok and (lab._w["ring_btn"] as Button).disabled)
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
			main.roboter.control({"do": "close"})
			return _end()
	return false


func knoepfe() -> Array:
	"""every plain button of the lab (no switches, lists, tabs, fold buttons or drawn crosses)"""
	var out := []
	for c in controls(lab.win, []):
		if not c is Button or c is CheckButton or c is OptionButton or (c as Button).flat:
			continue
		if L.TABS.any(func(tb): return lab._w.get("tab_" + tb[0]) == c):
			continue
		if ["fold_close", "fold_groups", "fold_open"].any(func(k): return lab._w.get(k) == c):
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
	check("«Nur Symbol»: Reiter ohne Namen, mehr Knöpfe pro Zeile", not ((lab._w["tab_fahren"] as Button).get_meta("label") as Control).visible
			and (gang.get_parent() as GridContainer).columns >= 4)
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
	check("«Text»: keine Symbole, Text zurück", mit.is_empty() and gang.text == txt and not ((lab._w["tab_fahren"] as Button).get_meta("icon") as Control).visible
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
