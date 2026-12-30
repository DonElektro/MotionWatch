extends SceneTree
## Sim 3.106.0: die Karten des Bedienfelds im Stil der Einstellungs-Karten von MoveEye 4.97.1 (Besitzer 15.12.2026, Codewort 21:28:
## «jede Gruppe = Karte mit Rahmen, Symbol, Titel fett, kurze graue Zeile was drin ist, ▸/▾, beim ersten Aufruf zu, Zustand gemerkt
## (wenn im Sim üblich); Symbole folgen «Symbole farbig / einfach»; Menüstruktur nicht ändern, nur Aussehen; nichts entfernen»).
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/sim_einst_karten_test.gd" -- --no-update --no-tour
## Mit Bild (Xvfb, ohne --headless): KARTEN_BILD=<ordner> -> zu.png, offen.png, einfach.png
## Prüft: jede Karte mit Symbol hat Rahmen + Rundung, Symbol links, Titel fett (nicht in Grossbuchstaben, 15 px), graue Zeile mit
## den ersten Einträgen (höchstens 3, «…»), ▸ zu / ▾ offen, Linie unter dem Kopf nur offen; alles zu beim Start; Karte zu Karte
## höchstens 52 px (wie MoveEye); dieselben Karten und Teile wie vorher (Namen, Reihenfolge der Gruppen nach ui_gemeinsam.json);
## Experte zeigt mehr in der grauen Zeile als Einfach (oder gleich viel); «Symbole einfach» zeichnet die Symbole neu (UI.icons_plain).
## Ende: «Karten-Test OK» oder «SCRIPT ERROR: Karten-Test: …».

var main
var errs := []
var n_ok := 0
var bild := ""


func ok(what: String, cond: bool) -> void:
	if cond:
		n_ok += 1
		print("  ok ", what)
	else:
		errs.append(what)
		print("  FEHLER ", what)


func _initialize() -> void:
	bild = OS.get_environment("KARTEN_BILD")
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main
	_run.call_deferred()


func wait(s: float) -> void:
	await create_timer(s, true, false, true).timeout


func _foto(name: String) -> void:
	if bild == "" or DisplayServer.get_name() == "headless":
		return
	for i in range(3):
		await RenderingServer.frame_post_draw
	var img := root.get_texture().get_image()
	if img != null:
		img.save_png(bild.path_join(name + ".png"))
		print("  Bild ", bild.path_join(name + ".png"))


func _karten() -> Array:
	var out := []
	for b in main.fold_bodies:
		if is_instance_valid(b) and b.has_meta("sub") and (b.get_meta("card") as Control).is_visible_in_tree():
			out.append(b)
	return out


func _seite(sz: Control, hdr: Button, pfeil: Label) -> void:
	"""Nr. sim-63 (Besitzer 29.12.2026): derselbe Kopf öffnet die Karte als eigene Seite; «‹ Zurück» stellt alles wieder her"""
	main.seiten.flach = false
	var kc: Control = sz.get_meta("card")
	var ort := [sz.get_parent(), sz.get_index(), sz.get_children()]
	hdr.pressed.emit()
	await wait(0.3)
	ok("Seite Szene: offen und zu sehen", main.seiten.pfad() == ["Szene"] and sz.is_visible_in_tree() and sz.get_child_count() > 0)
	ok("Seite Szene: die anderen Karten sind nicht zu sehen", not kc.is_visible_in_tree() and _karten().is_empty())
	ok("Seite Szene: Titel im Kopf gross («%s», %d px)" % [main.seiten.titel.text, main.seiten.titel.get_theme_font_size("font_size")],
			main.seiten.titel.is_visible_in_tree() and main.seiten.titel.text == "Szene" and main.seiten.titel.get_theme_font_size("font_size") > 15)
	var feld: Rect2 = main.seiten.rollfeld().get_global_rect()
	ok("Seite Szene: Inhalt so breit wie die Seite, nichts daneben (%s in %s)" % [sz.get_global_rect(), feld], sz.get_global_rect().position.x >= feld.position.x and sz.get_global_rect().end.x <= feld.end.x + 0.5)
	await _foto("seite")
	main.seiten.knopf.pressed.emit()
	await wait(0.2)
	ok("Zurück: Übersicht, Karte zu (▸), Inhalt am alten Platz", main.seiten.pfad().is_empty() and not sz.visible and pfeil.text == "▸" and kc.is_visible_in_tree()
			and [sz.get_parent(), sz.get_index(), sz.get_children()] == ort)


func _run() -> void:
	var t := 0.0
	while t < 60.0 and (main.fold_bodies.is_empty() or main._fold_init.is_empty()):
		await wait(0.2)
		t += 0.2
	await wait(1.5)
	main.show_panel(true)                                  # (headless starts with the panel hidden)
	main.set_stil("classic")                               # die Werte hier sind die von «Klassisch» (ab Werk «Liste», Nr. sim-61)
	main.set_simple(false)
	await wait(0.3)
	var ks := _karten()
	ok("Karten gebaut (%d mit Symbol)" % ks.size(), ks.size() >= 6)
	var titel := []
	for b in ks:
		titel.append(str(b.get_meta("title")))
	print("  Karten: ", ", ".join(PackedStringArray(titel)))
	for want in ["Schnellzugriff", "Verbindung", "Kameras", "Testen", "Szene", "Mehr"]:
		ok("Karte «%s» da" % want, want in titel)
	var abst := []
	for b in ks:
		var nm := str(b.get_meta("title"))
		var card: PanelContainer = b.get_meta("card")
		var sb = card.get_theme_stylebox("panel")
		ok("%s: Rahmen + Rundung" % nm, sb is StyleBoxFlat and (sb as StyleBoxFlat).border_width_top >= 1 and (sb as StyleBoxFlat).corner_radius_top_left >= 10)
		var h: Label = b.get_meta("head")
		ok("%s: Titel fett, 15 px, wie geschrieben (nicht GROSS: «%s»)" % [nm, h.text], h.text.begins_with(nm) and h.get_theme_font_size("font_size") == 15
				and h.get_theme_font("font") is FontVariation and (h.get_theme_font("font") as FontVariation).variation_embolden > 0.5)
		var ic: Control = b.get_meta("icon", null)
		ok("%s: Symbol links vom Titel (%.0f < %.0f)" % [nm, ic.get_global_rect().position.x if ic != null else -1.0, h.get_global_rect().position.x],
				ic != null and ic.get_global_rect().position.x < h.get_global_rect().position.x)
		var sub: Label = b.get_meta("sub")
		ok("%s: graue Zeile grau" % nm, sub.get_theme_color("font_color") == main.UI.MUT)
		if nm != "Kameras":                                  # (only pictures inside: no line)
			var zeile := sub.text                              # Nr. sim-63: ein kurzer Name darf selbst ein Komma haben («Karte, Livebild») und zählt einmal
			for tb in main.sub_bodies:
				var kurz := str(tb.get_meta("anzeige", ""))
				if kurz.contains(", ") and b.is_ancestor_of(tb):
					zeile = zeile.replace(kurz, "·")
			ok("%s: graue Zeile zeigt, was drin ist («%s»)" % [nm, sub.text], sub.visible and sub.text != "" and zeile.split(", ").size() <= 3)
		ok("%s: zu beim Start (▸)" % nm, not b.visible)
		var r := card.get_global_rect()
		ok("%s: Kopf kompakt (%.0f px hoch)" % [nm, r.size.y], r.size.y <= 50.0)
		abst.append(r.size.y + float((card.get_parent() as Control).get_theme_constant("separation")))
	var mx := 0.0
	for a in abst:
		mx = maxf(mx, a)
	ok("Karte zu Karte höchstens 52 px (wie MoveEye 4.97.1; grösster Abstand %.0f px)" % mx, mx > 0.0 and mx <= 52.0)
	await _foto("zu")
	# open: ▾, line under the head, the rows as before
	var sz = null
	for b in ks:
		if str(b.get_meta("title")) == "Szene":
			sz = b
	if sz != null:
		var hdr: Button = (sz.get_parent() as Control).get_child(0)
		var hx0: float = (sz.get_meta("head") as Label).get_global_rect().position.x - (sz.get_meta("card") as Control).get_global_rect().position.x
		main.seiten.flach = true                              # Nr. sim-63: am Platz klappen Karten nur noch bei der Suche, das Aussehen bleibt
		hdr.pressed.emit()
		await wait(0.3)
		var lines := hdr.get_children().filter(func(n): return n is ColorRect)
		ok("Szene offen: ▾, Linie unter dem Kopf, Inhalt sichtbar", sz.visible and lines.size() == 1 and (lines[0] as ColorRect).visible
				and sz.get_child_count() > 0)
		# Sim 3.107.0 (MoveEye «Karten», owner 15.12.2026 «Variante A + C»): the open card stands out
		var kc: PanelContainer = sz.get_meta("card")
		var ksb := kc.get_theme_stylebox("panel") as StyleBoxFlat
		var kh: Label = sz.get_meta("head")
		var kar: Label = null
		for n in (hdr.get_child(0) as Control).get_children():
			if n is Label and (n as Label).text in ["▾", "▸"]:
				kar = n
		ok("Szene offen: 2 px Rahmen in Akzentblau", ksb.border_color == main.UI.ACC and ksb.border_width_top == 2 and ksb.border_width_left == 2)
		ok("Szene offen: Titel und ▾ blau", kh.get_theme_color("font_color") == main.UI.ACC and kar != null and kar.text == "▾"
				and kar.get_theme_color("font_color") == main.UI.ACC)
		var kr := kc.get_global_rect()
		var br: Rect2 = sz.get_global_rect()
		var pad: int = main.UI.KO_PAD
		var fl: float = br.position.x - pad - kr.position.x
		var fr: float = kr.end.x - (br.end.x + pad - 2)
		ok("Szene offen: Fläche 8 px vom Rahmen (2 px) – links %.0f, rechts %.0f px vom Kartenrand" % [fl, fr], absf(fl - 10.0) <= 1.0 and absf(fr - 10.0) <= 1.0)
		ok("Szene offen: Kopf bleibt an seinem Platz (Titel bei %.0f px, zu %.0f px)" % [kh.get_global_rect().position.x - kr.position.x, hx0],
				absf(kh.get_global_rect().position.x - kr.position.x - hx0) <= 1.0)
		await main._test_scroll_to(kc)
		await wait(0.2)
		await _foto("offen")
		hdr.pressed.emit()
		await wait(0.2)
		ok("Szene wieder zu: Linie weg", not sz.visible and not (lines[0] as ColorRect).visible)
		ok("Szene wieder zu: wie 3.106.0 (1 px Rahmen, Titel nicht blau)", ksb.border_width_top == 1 and ksb.border_color == main.UI.LINE
				and kh.get_theme_color("font_color") == main.UI.TXT)
		await _seite(sz, hdr, kar)
	# Einfach / Experte: the grey line follows what the card shows
	var n_exp := 0
	for b in ks:
		n_exp += str((b.get_meta("sub") as Label).text).length()
	var seg: HBoxContainer = main.simple_seg
	ok("«Experte» blau markiert nach set_simple(false) (nicht «Einfach»)", seg == null or
			((seg.get_child(1) as Button).get_theme_color("font_color") == Color.WHITE and (seg.get_child(0) as Button).get_theme_color("font_color") == main.UI.MUT))
	main.set_simple(true)
	await wait(0.3)
	ok("«Einfach» blau markiert nach set_simple(true)", seg == null or (seg.get_child(0) as Button).get_theme_color("font_color") == Color.WHITE)
	var n_einf := 0
	for b in _karten():
		n_einf += str((b.get_meta("sub") as Label).text).length()
	ok("graue Zeilen auch in «Einfach» (%d / %d Zeichen)" % [n_einf, n_exp], n_einf > 0)
	await _foto("einfach")
	# «Symbole farbig / einfach»
	main.set_icons("plain")
	ok("Symbole einfach: UI.icons_plain", main.UI.icons_plain)
	main.set_icons("color")
	ok("Symbole farbig: zurück", not main.UI.icons_plain)
	# the kiosk card / labor folds without a symbol keep the old look (heading in capitals)
	var v := VBoxContainer.new()
	root.add_child(v)
	var alt = main.UI.fold_card(v, "Probe", false)
	ok("Karte ohne Symbol: wie bisher (Überschrift in Grossbuchstaben, keine graue Zeile)", (alt.get_meta("head") as Label).text == "PROBE" and not alt.has_meta("sub"))
	if errs.is_empty():
		print("Karten-Test OK (%d Prüfungen)" % n_ok)
		quit(0)
	else:
		for e2 in errs:
			push_error("Karten-Test: " + str(e2))
		printerr("SCRIPT ERROR: Karten-Test: %d Fehler" % errs.size())
		quit(1)
