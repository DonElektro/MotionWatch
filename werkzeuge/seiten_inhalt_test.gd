extends SceneTree
## Nr. sim-63 «Menüs als Seiten», was auf den Seiten steht (seiten_inhalt.gd):
##   HOME=<test-home> <godot> --headless --fixed-fps 60 --path simulator3d -s "$PWD/werkzeuge/seiten_inhalt_test.gd" -- --no-update --no-tour
## Prüft: jede Einstellung von vorher ist noch da und über Seiten erreichbar (Einfach und Experte) · dieselbe Reihenfolge · je Gruppe höchstens
## 7 Zeilen und «Mehr» (Testen Experte 8) · Namen an MoveEye unverändert · der Bedienermodus blendet genau dasselbe aus wie vorher · kein
## Teil, in dem man zweimal tippen muss · kurze und lange Namen in der Suche · kurze Namen in 5 Sprachen, Wechsel ohne Neustart · ⓘ in der
## Zeile und an der Seite · Auswahl neben ihrem Namen · «Kacheln» und zurück.
## Ende: «Seiten-Inhalt-Test OK» oder «SCRIPT ERROR: Seiten-Inhalt-Test: …».

const T := preload("res://scripts/i18n.gd")
var I = load("res://scripts/seiten_inhalt.gd")
var main
var errs := []
var n_ok := 0


func ok(what: String, cond: bool, mehr = "") -> void:
	if cond:
		n_ok += 1
		print("  ok ", what)
	else:
		errs.append(what)
		print("  FEHLER ", what, "  ", mehr)


func _initialize() -> void:
	main = load("res://main.tscn").instantiate()
	main.news_popup = false
	root.add_child(main)
	current_scene = main
	_run.call_deferred()


func wait(s: float) -> void:
	await create_timer(s, true, false, true).timeout


func _regler() -> Array:
	return main.controls.filter(func(c): return not (c.extra.get("hide", false) or c.extra.get("wiz", false) or c.extra.get("devwin", false)
			or c.id in ["testrun_plan", "testrun_start"]))


func _teil(titel: String, mehr := false) -> Control:
	for b in main.sub_bodies:
		if b.get_meta("title") == titel and b.has_meta("mehr") == mehr:
			return b
	return null


func _kette(b: Control) -> Array:
	"""die Klappen über einer Zeile, von innen nach aussen, zuletzt die Karte"""
	var out := []
	while b != null:
		out.append(b)
		var n: Node = b.get_meta("wrap").get_parent() if b.has_meta("wrap") else null
		while n != null and not (n.has_meta("title") and (n.has_meta("card") or n.has_meta("wrap"))):
			n = n.get_parent()
		b = n
	return out


func _run() -> void:
	var t := 0.0
	while (main.mehr == null or main.kids == null or main.ui_items.is_empty()) and t < 120.0:
		await wait(0.5)
		t += 0.5
	await wait(2.0)
	main.gamen.waehlen("testen")
	main.show_panel(true)
	main.set_simple(false)
	await wait(0.5)
	var R := _regler()
	var nach_id := {}                                    # id -> Eintrag in ui_items
	for it in main.ui_items:
		if it[0].has_meta("id"):
			nach_id[str(it[0].get_meta("id"))] = it
	# --- alles noch da ------------------------------------------------------------------------------------------------------------
	var fehlt := R.filter(func(c): return not nach_id.has(str(c.id))).map(func(c): return c.id)
	ok("alle %d Einstellungen stehen im Bedienfeld (vorher 481 und 2 in der Karte «Testen»)" % R.size(), R.size() >= 481 and fehlt.is_empty(), fehlt)
	ok("es gibt «Mehr Szene», «Mehr Wetter» und «Mehr Besuch»", ["Szene", "Wetter", "Besuch"].all(func(g): return _teil("Mehr " + g, true) != null))
	if not errs.is_empty():
		_ende()
		return
	var los := []
	for c in R:
		var it: Array = nach_id.get(str(c.id), [])
		if it.is_empty():
			continue
		var k := _kette(it[4])
		if not it[4].is_ancestor_of(it[0]) or k.back() != it[3] or not (it[3] in main.fold_bodies) or k.slice(0, -1).any(func(b): return not (b in main.sub_bodies)):
			los.append(c.id)
	ok("jede hängt in ihrem Teil, jeder Teil in seiner Karte", los.is_empty(), los)
	for einfach in [true, false]:
		main.set_simple(einfach)
		await wait(0.2)
		var zu := []
		var gezeigt := 0
		var letzte = null
		for it in main.ui_items:
			if not it[0].visible or it[3] == main.dev_body and not it[3].get_meta("card").visible:
				continue
			if it[4] != letzte:                          # wie von Hand: Karte, dann jeder Teil von aussen nach innen, alles über die sichtbare Zeile
				main.seiten.heim()
				var weg := _kette(it[4])
				weg.reverse()
				for b in weg:
					var kopf: Button = b.get_meta("wrap").get_child(1) if b.has_meta("wrap") else b.get_meta("card").get_child(0).get_child(0)
					if b.has_meta("immer_offen"):
						continue
					if kopf.is_visible_in_tree():
						kopf.pressed.emit()
				letzte = it[4]
			gezeigt += 1
			if not it[0].is_visible_in_tree():
				zu.append(it[0].get_meta("id", it[1]))
		main.seiten.heim()
		ok("%s: alle %d gezeigten Einstellungen mit Tippen auf sichtbare Zeilen erreicht" % ["Einfach" if einfach else "Experte", gezeigt], gezeigt > 300 and zu.is_empty(), zu)
	# --- Reihenfolge, Zahl der Zeilen --------------------------------------------------------------------------------------------------
	var platz := {}
	for i in main.controls.size():                         # (Einstellungen für «Experte» standen in ihrem Teil schon bisher am Schluss)
		var e: Dictionary = main.controls[i].extra
		platz[str(main.controls[i].id)] = i + (10000 if e.get("expert", false) and str(e.get("usub", "")) == "" and not main.controls[i].group in ["Testen", "Entwickler"] else 0)
	var falsch := []
	for b in main.fold_bodies + main.sub_bodies:
		var zeilen := []
		_ids(b, zeilen)
		var z := zeilen.map(func(id): return platz.get(id, -1))
		var s := z.duplicate()
		s.sort()
		if z != s:
			falsch.append("%s %s" % [b.get_meta("title"), zeilen])
	ok("in jedem Teil dieselbe Reihenfolge wie bisher", falsch.is_empty(), falsch)
	for g in main.group_bodies:
		if g == "Entwickler":
			continue
		var n := []
		for ch in main.group_bodies[g].get_children():
			if ch.visible and (ch.has_meta("sub_title") or ch.has_meta("id") or ch is HFlowContainer):
				n.append_array(ch.get_children().filter(func(x): return x.visible) if ch is HFlowContainer else [ch])
		var mehr: int = n.filter(func(x): return x.has_meta("sub_title") and x.get_child(1).text.begins_with("Mehr ")).size()
		ok("%s: %d Zeilen und %d «Mehr»" % [g, n.size() - mehr, mehr], n.size() - mehr <= 7 and mehr <= 1 and n.size() > 0, n)
	ok("Testen: 7 Teile und der Knopf", main.tools_body.get_children().filter(func(x): return x.has_meta("sub_title") and x.visible).size() == 7)
	# --- Namen an MoveEye ----------------------------------------------------------------------------------------------------------------
	var kurz: Array = I.NAMEN.values()
	var teile := {}
	for g in main.GROUPS:
		teile[g[0]] = g[3] + ["Updates"]
	var anders := R.filter(func(c): return not str(c.extra.get("sub", "")) in teile.get(c.group, [])).map(func(c): return [c.id, c.group, c.extra.get("sub", "")])
	ok("MoveEye bekommt weiter die langen Namen der Teile", kurz.size() > 20 and anders.is_empty()
			and ["Schwierige Fälle (Tarnung, Diebe)", "Foto des Platzes", "Mehr Wetter", "Kopf (Servos)", "Start mit dem PC"].all(func(k): return R.any(func(c): return c.extra.get("sub", "") == k)), anders)
	ok("«title» der Teile bleibt lang", _teil("Haus- und Nutztiere") != null and _teil("Haus- und Nutztiere").get_meta("wrap").get_child(1).text == "Haustiere")
	ok("die Einstellungen selbst heissen wie bisher", main.ui_items.all(func(it): return R.any(func(c): return c.label == it[1])))
	# --- Bedienermodus: dieselben Einstellungen in «Feineinstellungen» wie vorher -----------------------------------------------------------
	var topf := {}
	for c in R:
		if c.group in ["Entwickler", "Testen"] or str(c.extra.get("usub", "")) != "" or not c.extra.get("expert", false):
			continue
		var s2 := str(c.extra.get("sub", ""))
		var key: String = c.group + "/" + ("" if s2 == I.FEIN else s2)
		topf[key] = topf.get(key, []) + [str(c.id)]
	var soll := []
	for key in topf:
		if topf[key].size() > 2:                          # (eine oder zwei standen schon bisher ohne Klappe da)
			soll.append_array(topf[key])
	var ist := []
	for it in main.ui_items:
		if it[4] in main.fine_bodies:
			ist.append(str(it[0].get_meta("id")))
	soll.sort()
	ist.sort()
	ok("Bedienermodus blendet dieselben %d aus wie vorher" % soll.size(), soll.size() > 100 and ist == soll, [soll.filter(func(x): return not x in ist), ist.filter(func(x): return not x in soll)])
	main.set_simple(true)
	for fb in main.fine_bodies:
		fb.get_meta("wrap").visible = false              # (wie abgleich.gd _lock_apply)
	ok("… und «Mehr Szene / Wetter / Besuch» bleiben für Gäste da", ["Szene", "Wetter", "Besuch"].all(func(g): return _teil("Mehr " + g, true) != null and _teil("Mehr " + g, true).get_meta("wrap").visible))
	main.set_simple(false)
	# --- nie zweimal tippen ---------------------------------------------------------------------------------------------------------------
	var leer := []
	for b in main.sub_bodies:
		var da: Array = b.get_children().filter(func(x): return x.visible)
		if da.size() == 1 and da[0].has_meta("sub_title") and da[0].get_child(1).visible:
			leer.append(b.get_meta("title"))
	ok("kein Teil, der nur eine zweite Klappe zeigt (vorher 21)", leer.is_empty(), leer)
	main.UI.set_sub_open(_teil("Wildtiere"), true)
	ok("Wildtiere: der Fuchs steht gleich da", nach_id["spawn_fox"][0].is_visible_in_tree())
	# --- Suche ----------------------------------------------------------------------------------------------------------------------------
	for q in [["autostart", "Start mit dem PC"], ["start mit dem pc", "Start mit dem PC"], ["haustiere", "Haus- und Nutztiere"], ["nutztiere", "Haus- und Nutztiere"], ["platz-foto", "Foto des Platzes"]]:
		var b := _teil(q[1])
		ok("Suche «%s» findet alles in «%s»" % q, main.ui_items.filter(func(it): return b in _kette(it[4])).all(func(it): return I.suchtext(it).to_lower().contains(q[0])))
	var allein: Array = main.ui_items.filter(func(it): return I.suchtext(it).to_lower().contains("feineinstellungen"))
	ok("«Mehr» und «Feineinstellungen» sind keine Suchnamen", allein.is_empty(), allein.size())
	main._search("autostart")
	await wait(0.2)
	var treffer: Array = main.ui_items.filter(func(it): return it[0].is_visible_in_tree())
	ok("die Suche zeigt die Treffer", treffer.size() >= 3 and treffer.all(func(it): return _teil("Start mit dem PC") in _kette(it[4])), treffer.size())
	main._search("")
	await wait(0.2)
	# --- ⓘ --------------------------------------------------------------------------------------------------------------------------------
	var ohne := []
	for c in R:
		var it2: Array = nach_id.get(str(c.id), [])
		var voll: String = main._mod("einstellungen")._voll(c)
		if it2.is_empty() or voll == "" or c.type == "map":
			continue
		if c.type == "button":
			if not I.info(it2[4]).contains(main.no_emoji(c.label)) and it2[0].visible and not it2[4].has_meta("immer_offen"):
				ohne.append(c.id)
		elif it2[0].find_children("*", "Button", true, false).filter(func(x): return x.has_meta("k_info")).size() != 1:
			ohne.append(c.id)
	ok("jede gekürzte Zeile hat ihr ⓘ, jeder gekürzte Knopf steht im ⓘ der Seite", ohne.is_empty(), ohne)
	main.UI.set_open(main.group_bodies["Wetter"], true)
	var rr: Control = nach_id["real_weather"][0]
	var kn: Button = rr.find_children("*", "Button", true, false).filter(func(x): return x.has_meta("k_info"))[0]
	var lb: Label = kn.get_parent().get_children().filter(func(x): return x is Label)[0]
	var vorher := lb.text
	kn.pressed.emit()
	ok("ⓘ klappt den ganzen Text auf", lb.text.length() > vorher.length() and lb.text.contains("Internet"), lb.text)
	kn.pressed.emit()
	ok("… und wieder zu", lb.text == vorher)
	var sw: Control = main.ui_rows["real_weather"]
	sw.grab_focus()
	ok("mit → vom Schalter zum ⓘ, nie der Reihe nach", sw.find_valid_focus_neighbor(SIDE_RIGHT) == kn and kn.focus_mode == Control.FOCUS_CLICK)
	sw.release_focus()
	ok("Seiten-ⓘ: langer Name", I.info(_teil("Schwierige Fälle (Tarnung, Diebe)")).begins_with("Schwierige Fälle (Tarnung, Diebe)"))
	ok("Seiten-ⓘ: der Satz, der unter «Hinsetzen» stand", I.info(_teil("Besucher hinsetzen")).contains("Bild in die Welt ziehen"))
	ok("Seiten-ⓘ: MoveEye auf diesem PC", I.info(main.tools_body).contains("KI-Rechenhilfe") and not main.mwpc_label.visible)
	ok("Seiten-ⓘ: Regeln der Tasten", I.info(_teil("Status-LED & Tasten")).contains("Regeln der Tasten"))
	# --- Name links, Wert rechts ---------------------------------------------------------------------------------------------------------------
	main.UI.set_open(main.group_bodies["Wetter"], true)
	await wait(0.3)
	var wt: OptionButton = main.ui_rows["weather"]
	ok("Wetter: Name und Auswahl in einer Zeile", not nach_id["weather"][0].vertical and wt.global_position.x > nach_id["weather"][0].global_position.x + 60.0)
	var breit := []
	for c in R:
		if c.type == "select" and nach_id.has(str(c.id)) and nach_id[str(c.id)][0].get_combined_minimum_size().x > 372.0:
			breit.append(c.id)
	ok("keine Auswahl macht das Bedienfeld breiter", breit.is_empty(), breit)
	# --- Sprachen -----------------------------------------------------------------------------------------------------------------------------------
	T.t("Wetter")
	var luecken := []
	var namen: Array = ["Mehr %s"] + kurz + I.SATZ.values()
	for b in main.fold_bodies + main.sub_bodies:
		namen.append(str(b.get_meta("title")) if not b.has_meta("mehr") else "Mehr %s")
	for nm in namen:
		for l in ["en", "fr", "it", "rm"]:
			if str(T._tx.get(nm, {}).get(l, "")) == "" and not nm in luecken:
				luecken.append(nm)
	ok("alle Namen der Karten und Teile in 5 Sprachen", luecken.is_empty(), luecken)
	T.set_lang("fr")
	await wait(1.2)
	ok("Französisch ohne Neustart: Karte, Teil, Mehr", main.group_bodies["Wetter"].get_meta("anzeige") == "Météo" and _teil("Haus- und Nutztiere").get_meta("wrap").get_child(1).text != "Haustiere"
			and _teil("Mehr Szene", true).get_meta("wrap").get_child(1).text.contains("Scène"), _teil("Mehr Szene", true).get_meta("anzeige"))
	T.set_lang("de")
	await wait(1.2)
	ok("zurück auf Deutsch", _teil("Haus- und Nutztiere").get_meta("wrap").get_child(1).text == "Haustiere")
	# --- «Kacheln» ------------------------------------------------------------------------------------------------------------------------------------
	main.seiten.heim()
	var bau := _bau()
	main.set_stil("kacheln")
	await wait(0.5)
	main.UI.set_open(main.group_bodies["Wetter"], true)
	await wait(0.5)
	ok("Kacheln: ⓘ neben dem Schalter, nichts übereinander", kn.is_visible_in_tree() and not kn.get_global_rect().grow(-1).intersects(sw.get_global_rect().grow(-1)) and kn.size.x >= 44.0, [kn.get_global_rect(), sw.get_global_rect()])
	ok("Kacheln: die Auswahl füllt ihr Feld", wt.size.x > nach_id["weather"][0].size.x - 40.0, [wt.size, nach_id["weather"][0].size])
	main.seiten.heim()
	main.set_stil("apple")
	await wait(0.5)
	ok("Kacheln und zurück: alles am alten Platz", _bau() == bau)
	_ende()


func _ende() -> void:
	if errs.is_empty():
		print("Seiten-Inhalt-Test OK (%d Prüfungen)" % n_ok)
		quit(0)
	else:
		print("SCRIPT ERROR: Seiten-Inhalt-Test: ", "; ".join(errs))
		quit(1)


func _ids(n: Node, out: Array) -> void:
	"""die Zeilen, die direkt in diesem Teil stehen, von oben nach unten"""
	for ch in n.get_children():
		if ch.has_meta("sub_title"):
			continue
		if ch.has_meta("id"):
			out.append(str(ch.get_meta("id")))
		else:
			_ids(ch, out)


func _bau() -> Array:
	var out := []
	for b in main.fold_bodies + main.sub_bodies:
		out.append([b.get_meta("title"), b.get_children().map(func(x): return x.get_instance_id())])
	return out
