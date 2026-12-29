extends RefCounted
## Nr. sim-63 «Menüs als Seiten»: was auf den Seiten steht – Wichtiges, «Mehr <Name>», kurze Namen, Text hinter dem ⓘ.
## Bleibt immer gleich: ids, «title» und «fold_key» der Teile, die Reihenfolge der Einstellungen und alles, was an MoveEye geht. Hier ändern
## sich nur der Ort im Bedienfeld und die Anzeige (Meta «anzeige»). Zeichen: «id» an der Zeile einer Einstellung (_ui_control) · «mehr» am
## neuen Teil «Mehr <Gruppe>» · «erklaerung» an einem Label = steht nur hinter dem ⓘ der Seite (true oder der Knopf, zu dem es gehört) ·
## «erkl» an einer Zeile = ihr ganzer Text

const T := preload("res://scripts/i18n.gd")
const UI := preload("res://scripts/ui_style.gd")
const FEIN := "Feineinstellungen"
# Gruppe -> ids und Teile, die gleich sichtbar sind; der Rest kommt in heutiger Reihenfolge in «Mehr <Gruppe>». Nur Gruppen mit mehr als
# 7 Zeilen; bei den anderen heisst einfach ihre Klappe «Feineinstellungen» neu «Mehr <Gruppe>»
const WICHTIG := {
	"Szene": ["scene", "besuch_stufe", "jahr_tag", "welt_ort_bergtal", "welt_ort_ferienpark", "welt_ort_daheim", "home_edit", "fp_spot", "szene_spot", "hour", "Bergtal"],
	"Wetter": ["weather", "wind", "real_weather", "ambient", "w_rain"],
	"Besuch": ["Vorlagen", "Menschen einzeln", "Wildtiere", "Abläufe", "Von selbst"]}
# langer Name eines Teils («title») -> kurzer
const NAMEN := {
	"Ort von der Karte": "Ort auf der Karte", "Foto des Platzes": "Platz-Foto", "Mehr Wetter": "Wolken, Nebel, Schnee",
	"Besucher hinsetzen": "Hinsetzen", "Menschen einzeln": "Einzelne Menschen", "Gruppen und Alltag": "Gruppen",
	"Mit Hund oder Pferd": "Hund und Pferd", "Schwierige Fälle (Tarnung, Diebe)": "Tarnung und Diebe",
	"Haus- und Nutztiere": "Haustiere", "Vögel und Kleintiere": "Vögel, Kleintiere",
	"Weitwinkel-Kamera": "Weitwinkel", "Kopf (Servos)": "Kopf", "Schwierige Bedingungen": "Erschwerte Sicht",
	"Status-LED & Tasten": "LED und Tasten", "Umgebungsgeräusche": "Umgebung", "Stimme (Piper)": "Stimme",
	"Bewegungsmelder (PIR)": "Bewegungsmelder", "Zusatz-Bildschirm (SmallTV)": "SmallTV",
	"Erkennung messen (Testlauf, Prüfstand, blinde Flecken)": "Erkennung",
	"Aufnahme: Besuch aufnehmen und genau gleich abspielen": "Aufnahme",
	"Geräusche (Klatschschalter, Gesundheit, Lärm)": "Geräusche",
	"Störungen (Servos, Unterspannung, I2C – reagiert MoveEye richtig?)": "Störungen",
	"Einbruch-Abläufe (auskundschaften, ablenken, stehlen – wann warnt MoveEye?)": "Einbruch",
	"Diebstahlschutz prüfen (Referenz-Scan, Sabotage, Überraschung)": "Diebstahlschutz",
	"Trainingsbilder für eine eigene KI": "Trainingsbilder",
	"Karte und Livebild": "Karte, Livebild", "Start mit dem PC": "Autostart",
	"Tunnel zu MoveEye (Firewall ohne Adminrechte)": "Tunnel"}
# Teile, deren langer Name nichts erklärt: ein Satz hinter das ⓘ
const SATZ := {"Abläufe": "Dieb, Einbruch, Paket und andere Besuche, die von Anfang bis Ende ablaufen.",
	"Von selbst": "Besuch, der von allein kommt: wie oft, wer und wann."}
const KURZ := {}                                      # id einer Einstellung -> kurzer Name (eigener Auftrag, noch leer: Einstellungen heissen wie bisher)


static func ordnen(main) -> void:
	"""ein Aufruf in main_menues.gd nach _fine_flatten; Namen der Teile: Meta «anzeige» am Inhalt setzen, dann sein «paint» rufen"""
	for g in WICHTIG:
		if main.group_bodies.has(g):
			_mehr(main, g, main.group_bodies[g], WICHTIG[g])
	for fb in main.fine_bodies + main.sub_bodies.filter(func(b): return b.get_meta("title", "") == "Servo-Typ"):
		if not fb.has_meta("immer_offen") and _einziger(main, fb):
			_offen(fb)
	for b in main.sub_bodies:                            # die Sätze unter diesen Namen stehen neu hinter dem ⓘ
		if str(b.get_meta("title", "")) in ["Besucher hinsetzen", "Tunnel zu MoveEye (Firewall ohne Adminrechte)",
				"Geräusche (Klatschschalter, Gesundheit, Lärm)", "Störungen (Servos, Unterspannung, I2C – reagiert MoveEye richtig?)"]:
			for l in b.get_children():
				if l is Label and l.text != "":
					erklaerung(l)
					break
	namen(main)
	var stand := [-1]                                    # die Sprache folgt ohne Neustart; der erste Lauf nimmt auch die Karten, die erst nach ordnen() entstehen
	var uhr := Timer.new()
	uhr.name = "SeitenNamen"
	uhr.wait_time = 0.5
	uhr.autostart = true
	uhr.timeout.connect(func():
		if stand[0] != T.version:
			stand[0] = T.version
			namen(main)
			main._mod("menues")._card_subs())
	main.add_child(uhr)


static func namen(main) -> void:
	"""die sichtbaren Namen aller Karten und Teile in der Sprache von jetzt"""
	for b in main.fold_bodies + main.sub_bodies:
		if is_instance_valid(b):
			b.set_meta("anzeige", _name(b))
			if b.has_meta("paint"):
				b.get_meta("paint").call()


static func titel(b: Control) -> String:
	"""der Name im Kopf der Seite"""
	return _name(b)


static func info(b: Control) -> String:
	"""die Erklärung hinter dem ⓘ neben dem Seitentitel; leer = kein ⓘ"""
	var out := PackedStringArray()
	var lang := str(b.get_meta("title", ""))
	if NAMEN.has(lang) and not b.has_meta("mehr"):
		out.append(T.t(lang))
	if SATZ.has(lang):
		out.append(T.t(SATZ[lang]))
	_sammeln(b, out)
	return "\n".join(out)


static func suchtext(it: Array) -> String:
	"""worin die Suche sucht (it = Eintrag aus main.ui_items): ihr Name, dazu der lange und der kurze Name der Teile, in denen sie steht"""
	var out := PackedStringArray([str(it[1])])
	var b: Control = it[4] if it.size() > 4 else null
	while b != null and b.has_meta("wrap"):
		var lang := str(b.get_meta("title", ""))
		if lang != FEIN and not b.has_meta("mehr"):        # («Mehr Wetter» fände sonst alles darin)
			out.append(lang)
			out.append(_name(b))
		b = _eltern(b)
	return "\n".join(out)


static func erklaerung(l: Label, zu = true) -> void:
	"""ein Satz, der neu hinter dem ⓘ der Seite steht (zu = der Knopf, zu dem er gehört: ist der weg, dann auch der Satz)"""
	l.set_meta("erklaerung", zu)
	l.visible = false


static func info_knopf(l: Label, voll: String, neben: Control) -> Button:
	"""das kleine ⓘ in einer Zeile: ihr ganzer Text statt des kurzen, am selben Platz, und wieder zurück. Mit dem Controller nur mit → vom
	Schalter / der Auswahl aus erreichbar («neben»), nie in der Reihe nach unten"""
	var kurz := l.text
	var b := Button.new()
	b.flat = true
	b.focus_mode = Control.FOCUS_CLICK
	b.custom_minimum_size = Vector2(34, 32)
	b.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	b.tooltip_text = voll
	b.set_meta("k_info", true)                           # (kachel_feld.gd: gehört nicht zur Reihenfolge Symbol · Text · Schalter)
	b.draw.connect(func():
		var c := b.size / 2.0
		var f: Color = UI.farbe("acc") if l.text != kurz else UI.farbe("mut")
		if l.text == kurz and l.has_theme_color_override("font_color"):
			f = l.get_theme_color("font_color")            # (ein helles Feld in «Kacheln»)
		b.draw_arc(c, 8.0, 0.0, TAU, 28, f, 1.4, true)
		b.draw_circle(c + Vector2(0, -3.6), 1.2, f)
		b.draw_line(c + Vector2(0, -0.9), c + Vector2(0, 4.6), f, 1.8, true))
	b.pressed.connect(func():
		l.text = kurz if l.text != kurz else T.t(voll)
		b.queue_redraw())
	b.ready.connect(func():
		neben.focus_neighbor_right = neben.get_path_to(b)
		b.focus_neighbor_left = b.get_path_to(neben), CONNECT_ONE_SHOT)
	return b


static func einzeilig(hb: BoxContainer, l: Label, ob: OptionButton) -> void:
	"""ein Auswahlfeld: Name links, Wert rechts, wenn beides Platz hat (die längste Wahl zählt, damit nichts springt), sonst untereinander"""
	var i := l.get_parent() as Control if l.get_parent() != hb else null   # Name und ⓘ in einer Reihe
	var neu := func():
		if UI.kacheln:                                   # (dort setzt das Feld die Teile selbst)
			hb.vertical = true
			ob.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			return
		if hb.size.x < 10.0:
			return
		var f := ob.get_theme_font("font")
		var gr := ob.get_theme_font_size("font_size")
		var w := 60.0
		for k in ob.item_count:
			w = maxf(w, f.get_string_size(ob.get_item_text(k), HORIZONTAL_ALIGNMENT_LEFT, -1, gr).x)
		w += 48.0                                        # Rand und Pfeil
		var n := l.get_theme_font("font").get_string_size(str(l.get_meta("kurz", l.text)), HORIZONTAL_ALIGNMENT_LEFT, -1, l.get_theme_font_size("font_size")).x + 6.0
		var platz: bool = n + w + (44.0 if i != null else 6.0) <= hb.size.x
		if hb.vertical == platz:
			hb.vertical = not platz
		var m := w if platz else 0.0
		if not is_equal_approx(ob.custom_minimum_size.x, m):
			ob.custom_minimum_size.x = m
		ob.size_flags_horizontal = Control.SIZE_SHRINK_END if platz else Control.SIZE_EXPAND_FILL
		(i if i != null else l).size_flags_horizontal = Control.SIZE_EXPAND_FILL
		l.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	hb.resized.connect(neu)
	ob.theme_changed.connect(neu)


# ---- innen --------------------------------------------------------------------------------------------------------------------
static func _name(b: Control) -> String:
	var lang := str(b.get_meta("title", ""))
	if b.has_meta("wrap") and (lang == FEIN or b.has_meta("mehr")):
		var e := _eltern(b)
		return T.t("Mehr %s") % (_name(e) if e != null else "")
	return T.t(NAMEN.get(lang, lang))


static func _eltern(b: Control) -> Control:
	"""der Inhalt (Karte oder Teil), in dem dieser Teil steht"""
	var n: Node = (b.get_meta("wrap") as Node).get_parent()
	while n != null and not (n.has_meta("title") and (n.has_meta("card") or n.has_meta("wrap"))):
		n = n.get_parent()
	return n


static func _mehr(main, gruppe: String, karte: VBoxContainer, wichtig: Array) -> void:
	"""alles, was nicht in «wichtig» steht, in den neuen Teil «Mehr <Gruppe>»; «Feineinstellungen» bleibt als Klappe darin (der Bedienermodus
	blendet sie aus) und steht einfach offen am Schluss"""
	var alt := karte.get_children()
	var mehr: VBoxContainer = UI.sub_fold(karte, "Mehr " + gruppe, false)
	mehr.set_meta("mehr", true)
	mehr.set_meta("always", true)
	mehr.set_meta("fold_key", "s:%s/Mehr" % gruppe)
	for ch in alt:
		if ch.has_meta("sub_title"):
			var teil := _inhalt(main, ch)
			if str(ch.get_meta("sub_title")) in wichtig:
				continue
			if teil != null and teil in main.fine_bodies:
				_wichtig_aus_fein(main, karte, teil, wichtig, mehr)
				_offen(teil)
			karte.remove_child(ch)
			mehr.add_child(ch)
			if teil != null:
				teil.set_meta("outer", mehr)
		elif ch is HFlowContainer:                         # Knöpfe nebeneinander: jeder für sich
			_zeilen(main, ch.get_children().filter(func(k): return not str(k.get_meta("id", "")) in wichtig), ch, mehr)
		elif ch.has_meta("id") and not str(ch.get_meta("id")) in wichtig:
			_zeilen(main, [ch], karte, mehr)
	main.sub_bodies.append(mehr)


static func _zeilen(main, zeilen: Array, von: Container, nach: VBoxContainer) -> void:
	if zeilen.is_empty():
		return
	var ziel: Container = nach
	if von is HFlowContainer:
		ziel = HFlowContainer.new()
		for k in ["h_separation", "v_separation"]:
			ziel.add_theme_constant_override(k, von.get_theme_constant(k))
		nach.add_child(ziel)
	for z in zeilen:
		von.remove_child(z)
		ziel.add_child(z)
		for it in main.ui_items:
			if it[0] == z:
				it[4] = nach
	if von is HFlowContainer and von.get_child_count() == 0:
		von.get_parent().remove_child(von)
		von.queue_free()


static func _wichtig_aus_fein(main, karte: VBoxContainer, fein: VBoxContainer, wichtig: Array, mehr: VBoxContainer) -> void:
	"""eine wichtige Zeile aus «Feineinstellungen» (Szene: «Standort an diesem Ort»): auf die Karte, aber in einer eigenen offenen Klappe
	derselben Art, damit der Bedienermodus sie weiter ausblendet"""
	var z := fein.get_children().filter(func(k): return str(k.get_meta("id", "")) in wichtig)
	if z.is_empty():
		return
	var neu: VBoxContainer = UI.sub_fold(karte, FEIN, false)
	neu.set_meta("fold_key", "s:%s/Standort" % str(karte.get_meta("title", "")))
	_zeilen(main, z, fein, neu)
	karte.move_child(neu.get_meta("wrap"), mehr.get_meta("wrap").get_index())
	_offen(neu)
	main.sub_bodies.append(neu)
	main.fine_bodies.append(neu)


static func _inhalt(main, wrap: Control) -> VBoxContainer:
	for b in main.sub_bodies:
		if b.get_meta("wrap") == wrap:
			return b
	return null


static func _einziger(main, fb: Control) -> bool:
	"""steht in diesem Teil sonst nichts? (Klappen, die es nur in einer bestimmten Welt gibt, zählen nicht: Wetter › Bergtal)"""
	var e := _eltern(fb)
	if e == null or not e.has_meta("wrap"):
		return false
	for ch in e.get_children():
		if ch == fb.get_meta("wrap"):
			continue
		var teil: Control = _inhalt(main, ch) if ch.has_meta("sub_title") else null
		if teil == null or str(teil.get_meta("title")) != "Bergtal":
			return false
	return true


static func _offen(b: Control) -> void:
	"""die Klappe bleibt als Knoten, zeigt aber keinen Kopf mehr: ihr Inhalt steht offen auf der Seite darüber"""
	b.set_meta("immer_offen", true)
	var w: Control = b.get_meta("wrap")
	w.get_child(0).visible = false
	w.get_child(1).visible = false
	var mc: MarginContainer = b.get_meta("fold")
	mc.visible = true
	b.set_meta("paint", func(): mc.add_theme_constant_override("margin_left", 0))   # (ohne Kopf gibt es nichts zu zeichnen, und nichts eingerückt)
	b.get_meta("paint").call()


static func _sammeln(n: Node, out: PackedStringArray) -> void:
	"""was auf dieser Seite (nicht auf ihren Unterseiten) nur als Tipp beim Zeigen mit der Maus da ist: Sätze, Knöpfe und Schieber (neben ihnen
	ist kein Platz für ein ⓘ, oder der Controller käme nicht hin)"""
	for c in n.get_children():
		if not c is Control:
			continue
		if c is Label and c.has_meta("erklaerung"):
			var zu = c.get_meta("erklaerung")
			if not (zu is Control) or zu.visible:
				_dazu(out, T.t(c.text))
			continue
		if not c.visible:
			continue
		if c.has_meta("sub_title"):
			if not c.get_child(1).visible:                 # (immer offen)
				_sammeln(c.get_child(2), out)
			continue
		if c.has_meta("erkl"):
			_dazu(out, "• " + T.t(str(c.get_meta("erkl"))))
		elif c is Button and c.text != "" and not c.has_meta("id") and not c is OptionButton and c.tooltip_text != "" and c.tooltip_text != c.text:
			_dazu(out, "• %s: %s" % [c.text, T.t(c.tooltip_text)])
		else:
			_sammeln(c, out)


static func _dazu(out: PackedStringArray, t: String) -> void:
	if not t in out:
		out.append(t)
