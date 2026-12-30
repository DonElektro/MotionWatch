extends RefCounted
## Roboter-Labor: das Menü als Seiten (Nr. sim-69, Besitzer 30.12.2026: «vereinfacht, klein, Optionen nur, wenn sie gebraucht werden»).
## Startseite (Kennung «fahren»): Modell, Gangart (Fahrzeuge: Lenkung / Hilfe-Stufe), Tempo, Stopp, Neu, Power, Auto-Power, darunter die
## Zeilen Haltung, Bauen, Welt, Messen. Ein Tipp öffnet nur diese eine Seite, oben «‹ Zurück»; der Rest steht unter «Mehr ▸».
##   Die Inhalte bauen weiterhin die Seiten-Funktionen (roboter_labor.gd _page_*, roboter_*_seiten.gd) über lab.gruppe(id, …).
##   ordnen() legt jede Gruppe an ihren Platz: als eigene Seite mit einer Zeile (_zeile) oder offen auf einer Seite (_rein). Eine Gruppe,
##   die hier niemand kennt, bekommt von selbst eine Zeile in ihrem Reiter: ein neues Modell braucht hier nichts.
##   Lange graue Texte (Erklärungen) sammelt _erklaeren() ein, sie stehen hinter ⓘ.
## Zeichen am Inhalt einer Gruppe: Meta «gruppe», «reiter» (Hauptseite), «card» (ihre Zeile; sonst sie selbst), «nie» an der Karte = aus.
## UI.set_open(gruppe, true) und lab.set_tab(name) führen auf die richtige Seite (klappe()).

const UI = preload("res://scripts/ui_style.gd")
const KF = preload("res://scripts/kacheln_fenster.gd")
const T = preload("res://scripts/i18n.gd")

# andere Namen als in GRUPPEN der einzelnen Modelle (dort heissen sie noch wie vor dem Umbau)
const TITEL := {"kraft": "Auto-Power ausprobieren", "steuerung": "Steuerung", "ansicht": "Kamera und Knöpfe", "ring": "Ring"}
# was in einem langen Blatt oben bleibt, der Rest geht unter «Mehr»
const WICHTIG := {
	"form": ["segmente", "halbe_breite", "koerper_laenge", "oberschenkel", "unterschenkel", "massstab", "masse_koerper", "masse_rumpf"],
	"fz_form": ["rad_d", "spur", "radstand", "masse", "last", "achse"],
	"physik": ["reibung", "haftung"]}
const DOPPELT := ["Neu aufstellen (R)", "Neu hinstellen (R)"]     # steht als «Neu» auf der Startseite

var lab                                # roboter_labor.gd
var pfad := ["fahren"]                 # die offenen Seiten von aussen nach innen
var seiten := {}                       # Kennung -> {box, kopf, titel, eltern, info: [Texte], zeile, roll}
var wo := {}                           # Gruppe -> Kennung der Seite, auf der sie liegt
var _blatt: VBoxContainer
var _lager: VBoxContainer              # Gruppen, die noch keinen Platz haben
var _w := {}


# ---- der Rahmen ------------------------------------------------------------------------------------------------------------------
func rahmen(pv: VBoxContainer) -> void:
	"""Kopf (Zurück / Modell, Lupe, ⓘ, ×), grosser Titel, Suchfeld und das Rollfeld mit allen Seiten"""
	var hd := HBoxContainer.new()
	hd.add_theme_constant_override("separation", 4)
	pv.add_child(hd)
	_w["kopf"] = hd
	var zb := Button.new()
	zb.text = T.t("‹ Zurück")
	zb.focus_mode = Control.FOCUS_NONE
	zb.custom_minimum_size = Vector2(104, 44)
	zb.pressed.connect(func(): zurueck())
	zb.set_meta("rahmen", true)
	hd.add_child(zb)
	_w["zurueck"] = zb
	var luft := Control.new()
	luft.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	luft.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hd.add_child(luft)
	_w["luft"] = luft
	hd.add_child(_modell())
	for e in [["lupe", "Suchen", func(): suche_zeigen(not (lab._w["suche"] as Control).visible)], ["info", "Erklärung und Tasten", info_um]]:
		var b := _bild_knopf(e[0], T.t(e[1]), e[2])
		_w[e[0]] = b
		hd.add_child(b)
	var x: Button = lab._close_btn(UI.TXT, T.t("Schliessen (Esc)"), lab.close, 44.0)
	x.set_meta("k_x", true)
	hd.add_child(x)
	var akz := ColorRect.new()                             # a thin orange line under the head: the lab at a glance
	akz.color = lab.AKZENT
	akz.custom_minimum_size = Vector2(0, 2)
	pv.add_child(akz)
	var tz := HBoxContainer.new()
	tz.custom_minimum_size = Vector2(0, 44)
	pv.add_child(tz)
	_w["titelzeile"] = tz
	var tl := Label.new()
	tl.add_theme_font_override("font", UI.card_font())
	tl.add_theme_font_size_override("font_size", 22)
	tl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	tl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	tz.add_child(tl)
	_w["titel"] = tl
	KF.titel(tl)
	var se := UI.search_field(T.t("Einstellung suchen …"))
	se.custom_minimum_size = Vector2(0, 44)
	se.visible = false
	se.text_changed.connect(suche)
	se.text_submitted.connect(func(_t): se.release_focus())
	pv.add_child(se)
	lab._w["suche"] = se
	var sc := ScrollContainer.new()
	sc.size_flags_vertical = Control.SIZE_EXPAND_FILL
	sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	sc.set_meta("rad_scroll", true)
	pv.add_child(sc)
	lab._w["scroll"] = sc
	_blatt = VBoxContainer.new()
	_blatt.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_blatt.add_theme_constant_override("separation", 8)
	var rand := MarginContainer.new()                      # (the numbers at the right do not touch the scroll bar)
	rand.add_theme_constant_override("margin_right", 6)
	rand.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	sc.add_child(rand)
	rand.add_child(_blatt)
	_w["info_feld"] = _info_feld()
	var none := UI.small(T.t("Kein Treffer"))
	none.visible = false
	_blatt.add_child(none)
	lab._w["kein_treffer"] = none
	_lager = VBoxContainer.new()
	_lager.visible = false
	_blatt.add_child(_lager)
	for tb in lab.TABS:
		_seite(tb[0], lab.tx(tb[1]), "" if tb[0] == "fahren" else "fahren")
		lab._w["page_" + tb[0]] = seiten[tb[0]]["box"]


func _bild_knopf(art: String, tip: String, cb: Callable) -> Button:
	var b := Button.new()
	b.flat = true
	b.focus_mode = Control.FOCUS_NONE
	b.tooltip_text = tip
	b.custom_minimum_size = Vector2(44, 44)
	b.set_meta("k_x", true)
	var d: Control = lab._icon(art, UI.TXT, Vector2(22, 22))
	b.add_child(d)
	d.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 11)
	b.pressed.connect(cb)
	return b


func _titel_farbe() -> Color:
	"""orange like the clutch; on light surfaces it is hard to read, there the darker orange of the style"""
	return UI.vor(UI.KA_HELL["org"]) if UI.theme_now == "light" else lab.AKZENT


func _titel(c: Control) -> void:
	for k in (["font_color", "font_hover_color", "font_pressed_color", "font_focus_color", "font_hover_pressed_color"] if c is Button else ["font_color"]):
		c.add_theme_color_override(k, _titel_farbe())


func _modell() -> OptionButton:
	"""the model, orange like the clutch, with a small picture of each"""
	var ob := OptionButton.new()
	ob.focus_mode = Control.FOCUS_NONE
	ob.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	ob.custom_minimum_size = Vector2(0, 44)
	ob.clip_text = true
	ob.fit_to_longest_item = false
	ob.tooltip_text = T.t("Modell")
	ob.add_theme_font_override("font", UI.card_font())
	ob.add_theme_font_size_override("font_size", 16)
	ob.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	_titel(ob)
	var liste: Array = lab.modell_liste()
	for i in liste.size():
		var mid: String = liste[i][0]
		ob.add_icon_item(lab.modell_bild(mid), T.t(liste[i][1]), i)
		ob.set_item_metadata(i, mid)
		ob.set_item_disabled(i, not bool(liste[i][2]))
		if mid == lab.variante:
			ob.select(i)
	ob.text = ob.text.split(" (")[0]                       # («Quad (4 Räder)»: the short name fits, the list shows all)
	ob.item_selected.connect(func(i: int): lab.set_variante.call_deferred(str(ob.get_item_metadata(i))))
	lab._w["modell"] = ob
	return ob


func _info_feld() -> Control:
	"""hinter ⓘ: auf der Startseite Name und Nummer des Labors, dann die Erklärungen dieser Seite"""
	var pc := PanelContainer.new()
	pc.add_theme_stylebox_override("panel", UI.box(UI.PANEL2, UI.LINE, 10, 10, 1))
	pc.visible = false
	_blatt.add_child(pc)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 8)
	pc.add_child(v)
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 8)
	v.add_child(h)
	_w["info_kopf"] = h
	var logo: Control = lab._icon("roboter", lab.AKZENT, Vector2(26, 26))
	logo.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	h.add_child(logo)
	var tl := Label.new()
	tl.text = T.t("Roboter-Labor")
	tl.add_theme_font_override("font", UI.heading_font())
	tl.add_theme_font_size_override("font_size", 17)
	_titel(tl)
	tl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h.add_child(tl)
	lab._w["titel"] = tl
	var ver := UI.small(T.t("Sim %s") % lab.sim_version())
	ver.autowrap_mode = TextServer.AUTOWRAP_OFF
	ver.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	h.add_child(ver)
	lab._w["version"] = ver
	var l := UI.small("", UI.TXT)
	l.add_theme_font_size_override("font_size", 13)
	v.add_child(l)
	_w["info_text"] = l
	return pc


func _seite(id: String, titel: String, eltern: String) -> VBoxContainer:
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 8)
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	v.visible = false
	_blatt.add_child(v)
	var k := UI.small(titel, UI.TXT)                       # (only while searching: where the hits below are)
	k.visible = false
	k.set_meta("such_kopf", true)
	v.add_child(k)
	seiten[id] = {"box": v, "kopf": k, "titel": titel, "eltern": eltern, "info": [], "zeile": null, "roll": 0}
	return v


func neue_gruppe(id: String, titel: String, reiter: String) -> VBoxContainer:
	"""der Inhalt einer Gruppe (lab.gruppe); den Platz bekommt er in ordnen()"""
	var b := VBoxContainer.new()
	b.add_theme_constant_override("separation", 8)
	b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	b.set_meta("gruppe", id)
	b.set_meta("title", T.t(titel))
	b.set_meta("reiter", reiter)
	b.set_meta("card", b)
	b.set_meta("seite", self)
	_lager.add_child(b)
	return b


# ---- alles an seinen Platz ---------------------------------------------------------------------------------------------------------
func ordnen() -> void:
	"""am Schluss von lab._build_ui: Reihenfolge der Seiten, für alle Modelle hier"""
	for id in lab._gruppen:
		_doppeltes_weg(lab._gruppen[id])
	_start(lab._w["page_fahren"])
	_haltung(lab._w["page_haltung"])
	_bauen(lab._w["page_bauen"])
	_welt(lab._w["page_welt"])
	_messen(lab._w["page_messen"])
	for id in lab._gruppen:                                # (a group nobody here knows: a row in its own part)
		if not wo.has(id):
			var tb: String = lab._gruppen[id].get_meta("reiter")
			_zeile(lab._w["page_" + tb], tb, [id])
	for id in ["form", "fz_form", "physik"]:
		_kuerzen(id)
	for id in lab._gruppen:
		_erklaeren(id)
	for id in lab._gruppen:                                # nothing left of its own (Robi: «Gang und Schritt»): no row for it
		if id != "gelenke" and seiten.has(id) and wo.values().count(id) == 1 and lab._gruppen[id].get_child_count() == 0:
			seiten["fahren"]["info"].append_array(seiten[id]["info"])
			(seiten[id]["zeile"] as Control).set_meta("nie", true)
			(seiten[id]["zeile"] as Control).visible = false
	_info_start()
	gelenke_neu()
	for id in seiten:
		_klappen(seiten[id]["box"])
		_umbrechen(seiten[id]["box"])


func _da(id: String) -> bool:
	return lab._gruppen.has(id)


func _rein(pg: Control, seite: String, id: String) -> void:
	"""die Gruppe steht offen auf dieser Seite"""
	if not _da(id):
		return
	var b: Control = lab._gruppen[id]
	b.get_parent().remove_child(b)
	pg.add_child(b)
	wo[id] = seite
	var s := seite
	while seiten[s]["eltern"] not in ["", "fahren"]:
		s = seiten[s]["eltern"]
	b.set_meta("reiter", s)


func _zeile(pg: Control, eltern: String, ids: Array, titel := "") -> void:
	"""eine Zeile «Name ›», die eine eigene Seite öffnet; ids: ihre Gruppen von oben nach unten, die letzte gibt Kennung und Name"""
	ids = ids.filter(_da)
	if ids.is_empty():
		return
	var id: String = ids[-1]
	if titel == "":
		titel = T.t(str(TITEL.get(id, ""))) if str(TITEL.get(id, "")) != "" else str(lab._gruppen[id].get_meta("title"))
	var box := _seite(id, titel, eltern)
	for g in ids:
		_rein(box, id, g)
	var b := zeilen_knopf(titel, "", func(): auf(id))
	b.set_meta("ziel", id)
	pg.add_child(b)
	seiten[id]["zeile"] = b
	for g in ids:
		lab._gruppen[g].set_meta("card", b)


func zeilen_knopf(titel: String, bild: String, cb: Callable, pfeil := "pf_rechts") -> Button:
	var b := Button.new()
	b.text = titel
	b.alignment = HORIZONTAL_ALIGNMENT_LEFT
	b.focus_mode = Control.FOCUS_NONE
	b.clip_text = true
	b.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	b.custom_minimum_size = Vector2(0, 44)
	b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	b.add_theme_font_size_override("font_size", 15)
	b.set_meta("rahmen", true)
	for st in ["normal", "hover", "pressed", "focus"]:
		var k := UI.box(UI.BTN2 if st in ["hover", "pressed"] else UI.FIELD, UI.LINE, 10, 6, 1)
		k.content_margin_left = 44 if bild != "" else 14
		k.content_margin_right = 34
		b.add_theme_stylebox_override(st, k)
	b.pressed.connect(cb)
	if bild != "":
		var ic: Control = lab._icon(bild, UI.TXT, Vector2(20, 20))
		b.add_child(ic)
		ic.set_anchors_preset(Control.PRESET_CENTER_LEFT)
		ic.offset_left = 13
		ic.offset_right = 33
		ic.offset_top = -10
		ic.offset_bottom = 10
	var p: Control = lab._icon(pfeil, UI.MUT, Vector2(16, 16))
	b.add_child(p)
	p.set_anchors_preset(Control.PRESET_CENTER_RIGHT)
	p.offset_left = -28
	p.offset_right = -12
	p.offset_top = -8
	p.offset_bottom = 8
	b.set_meta("pfeil", p)
	return b


func mehr(pg: Control) -> VBoxContainer:
	"""«Mehr ▸» am Ende einer Seite: selten Gebrauchtes, klappt an Ort und Stelle auf"""
	var b := UI.sub_fold(pg, T.t("Mehr"), false)
	b.set_meta("mehr", true)
	b.add_theme_constant_override("separation", 8)
	return b


func _hinein(ziel: Control, was) -> void:
	var c: Control = was["box"] if was is Dictionary else was
	if c.get_parent() != null:
		c.get_parent().remove_child(c)
	ziel.add_child(c)


func _regler(k: String) -> Dictionary:
	"""«tempo» / «hoehe»: wo dieses Modell seinen Regler gebaut hat"""
	if lab.fahrzeug():
		return lab._w.get("form_tempo_max", {}) if k == "tempo" else {}
	if lab.pro_seiten != null:
		return lab.pro_seiten._w.get(k, {})
	return lab._w.get("regler_" + k, {})


func _start(pg: Control) -> void:
	var gid := "gang"
	for g in ["fz_lenkung", "fz_hilfe"]:
		if _da(g):
			gid = g
	_w["wahl_gruppe"] = gid
	var arten: Array = lab._gaenge()
	if arten.size() > 1:
		var b := zeilen_knopf("", "", func(): wahl_zeigen(not (lab._gruppen[gid] as Control).visible), "pf_unten")
		pg.add_child(b)
		var r := Label.new()                               # the one chosen now, at the right
		r.set_anchors_preset(Control.PRESET_FULL_RECT)
		r.offset_left = 100
		r.offset_right = -36
		r.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		r.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		r.clip_text = true
		r.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
		r.mouse_filter = Control.MOUSE_FILTER_IGNORE
		r.add_theme_color_override("font_color", UI.ACC)
		b.add_child(r)
		b.text = T.t("Hilfe-Stufe") if gid == "fz_hilfe" else T.t("Lenkung") if gid == "fz_lenkung" else T.t("Gangart")
		_w["wahl"] = b
		_w["wahl_text"] = r
		for g in arten:
			var gb = lab._w.get("gang_" + g[0])
			if gb != null:
				gb.pressed.connect(wahl_zeigen.bind(false))
	_rein(pg, "fahren", gid)
	(lab._gruppen[gid] as Control).visible = arten.size() <= 1
	if arten.size() == 1 and lab._w.has("gang_" + arten[0][0]):
		var gr = lab._w["gang_" + arten[0][0]].get_parent()
		if gr is GridContainer:
			gr.columns = 1
	if not _regler("tempo").is_empty():
		_hinein(pg, _regler("tempo"))
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 6)
	pg.add_child(h)
	var st: Button = lab._button(h, T.t("Stopp"), lab.stopp_alles, false, "stopp")
	st.tooltip_text = T.t("Hält an und bricht laufende Tests ab (Leertaste: nur anhalten)")
	lab._w["stopp_btn"] = st
	var nb: Button = lab._button(h, lab.tx("Labor|Neu"), lab.reset, false, "neu_aufstellen")
	nb.tooltip_text = T.t("Neu hinstellen (R)") if lab.fahrzeug() else T.t("Neu aufstellen (R)")
	lab._w["neu_btn"] = nb
	var pb: Button = lab._button(h, T.t("Power"), func(): lab.set_power(not lab.power), false, "power")
	pb.tooltip_text = T.t("Stärkere und schnellere Antriebe, die Gelenke leuchten")
	lab._w["power_btn"] = pb
	for b in [st, nb, pb]:
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.size_flags_stretch_ratio = 1.0
	var ab: Button = lab._button(pg, T.t("Auto-Power"), func(): lab.set_autopower(not lab.auto.an), false, "autopower")
	ab.tooltip_text = T.t("Geht aussen herum, wenn es einfach geht. Sonst schaltet er Power ein, springt oder klettert und schaltet Power wieder aus.")
	lab._w["autopower_btn"] = ab
	for b in [st, nb, pb, ab]:
		b.custom_minimum_size.y = 44
	for tb in lab.TABS.slice(1):
		var z := zeilen_knopf(lab.tx(tb[1]), "tab_" + tb[0], lab.set_tab.bind(tb[0]))
		z.set_meta("ziel", tb[0])
		pg.add_child(z)
		seiten[tb[0]]["zeile"] = z
		lab._w["tab_" + tb[0]] = z


func _haltung(pg: Control) -> void:
	var S := "haltung"
	if lab.fz_seiten != null:                              # Wanderwagen: loslassen und Feststellbremse gleich zur Hand
		for k in ["los", "fest"]:
			if lab.fz_seiten.w.has(k):
				_hinein(pg, lab.fz_seiten.w[k])
	_zeile(pg, S, ["gleichgewicht"])
	_zeile(pg, S, ["posen"])
	if not _regler("hoehe").is_empty():
		_hinein(pg, _regler("hoehe"))
	_koennen(pg)
	_zeile(pg, S, ["ring"])
	_zeile(pg, S, ["arm"])
	_zeile(pg, S, ["kopf"])
	_zeile(pg, S, ["fz_schwerpunkt"])
	if lab.fahrzeug():
		_zeile(pg, S, ["fz_fahren", "steuerung"])
		return
	var m := mehr(pg)
	_zeile(m, S, ["ablaeufe"])
	_rein(m, S, "koerper")
	_zeile(m, S, ["tempo"])
	_zeile(m, S, ["ki"])
	_zeile(m, S, ["richtung", "steuerung"])
	if _da("ki") and lab.ki.get("_w") != null and lab.ki._w.has("vergessen"):      # die Grund-Strategien von Hand: selten
		var kb: Control = lab._gruppen["ki"]
		var ab: int = (lab.ki._w["vergessen"] as Node).get_index()
		var rest := kb.get_children().slice(ab)
		var km := mehr(kb)
		for c in rest:
			_hinein(km, c)


func _koennen(pg: Control) -> void:
	"""das Spezialkönnen: Springen und Turbo hier, «Ring rollen / öffnen» auf der Seite Ring"""
	var sn: String = lab.spezial_name()
	if sn == "":
		return
	var pro: bool = lab.pro()
	var fz: bool = lab.fz_koennen()
	var sb: Button = lab._button(pg if pro or fz else lab._gruppen["ring"], sn, func(): lab.spezial(), false, "sprung" if pro else ("fz_sprung" if fz else "ring_rollen"))
	lab._w["spezial_btn"] = sb
	if not (pro or fz):
		sb.get_parent().move_child(sb, 0)
	if fz:
		sb.tooltip_text = T.t("Die Federbeine ziehen sich zusammen und stossen ihn ab: im Stand hoch, beim Fahren nach vorne.")
		var tb: Button = lab._button(pg, T.t("Turbo (Power-Mode)"), func(): lab.turbo(), false, "turbo")
		tb.tooltip_text = T.t("Kurzer Schub, danach geht er von selbst aus. Ohne Fahrbefehl fährt er geradeaus.")
		lab._w["turbo_btn"] = tb


func _bauen(pg: Control) -> void:
	var S := "bauen"
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 6)
	pg.add_child(h)
	var l := Label.new()
	l.text = T.t("Grösse")
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h.add_child(l)
	for v in lab.MODELL.GROESSEN:
		var gv: float = v
		var b: Button = lab._button(h, "%d ×" % int(gv), func(): lab.set_groesse(gv), false, "groesse_%d" % int(gv))
		b.custom_minimum_size = Vector2(66, 44)
		b.tooltip_text = T.t("Gewicht, Kraft und Tempo wachsen mit. Er steht danach neu am Start.")
		lab._w["groesse_%d" % int(gv)] = b
	seiten[S]["info"].append(T.t("Gewicht, Kraft und Tempo wachsen mit. 4 × ist rund 64-mal so schwer. Bei 1 × ohne Power-Mode ist alles so echt wie bisher."))
	for g in ["form", "gelenke", "fz_form", "fz_federn", "fz_antrieb"]:
		_zeile(pg, S, [g])


func _welt(pg: Control) -> void:
	for g in ["gelaende", "fz_gelaende", "kraft", "physik", "ansicht"]:
		_zeile(pg, "welt", [g])


func _messen(pg: Control) -> void:
	var da := ["fz_anzeige", "fz_akku", "anzeigen", "rund"].filter(func(g): return _da(g) and not (g == "rund" and (lab.klassisch() or lab.variante in ["2", "3"])))
	if da.size() == 1:                                     # only one: no extra tap for it
		_rein(pg, "messen", da[0])
		if _da("rund"):
			_zeile(pg, "messen", ["rund"])
		return
	for g in ["fz_anzeige", "fz_akku", "anzeigen", "rund"]:
		_zeile(pg, "messen", [g])


func _kuerzen(id: String) -> void:
	"""ein langes Blatt mit Reglern: die wichtigen oben, die anderen unter «Mehr»"""
	if not _da(id):
		return
	var pg: Control = lab._gruppen[id]
	var rest := []
	for k in lab._w:
		if str(k).begins_with("form_") and lab._w[k] is Dictionary and lab._w[k]["box"].get_parent() == pg and not str(k).substr(5) in WICHTIG[id]:
			rest.append(lab._w[k])
	if rest.size() < 2:
		return
	var m := mehr(pg)
	for d in rest:
		_hinein(m, d)


func _doppeltes_weg(n: Node) -> void:
	for c in n.get_children():
		if c is Button and DOPPELT.any(func(t): return (c as Button).text == T.t(t)):
			n.remove_child(c)
			c.queue_free()
		else:
			_doppeltes_weg(c)


# ---- Erklärungen hinter ⓘ -----------------------------------------------------------------------------------------------------------
func _erklaeren(id: String) -> void:
	var ziel: Array = seiten[wo[id]]["info"]
	_einsammeln(lab._gruppen[id], ziel)
	if id == "fz_fahren" and lab.fz_seiten != null and lab.fz_seiten.w.has("anleitung"):
		var an: Control = lab.fz_seiten.w["anleitung"]
		var zeilen := []
		for c in an.get_children():
			zeilen.append((c as Label).text)
		ziel.append("\n".join(zeilen))
		an.get_meta("wrap").queue_free()
		lab.fz_seiten.w.erase("anleitung")


func _einsammeln(n: Node, ziel: Array) -> void:
	for c in n.get_children():
		if c is Label:
			var l := c as Label
			var t := l.text.strip_edges()
			if l.autowrap_mode != TextServer.AUTOWRAP_OFF and l.has_theme_color_override("font_color") and l.get_theme_color("font_color").is_equal_approx(UI.MUT) \
					and (t.length() > 45 or t.ends_with(".")) and not t.ends_with(":"):
				if not t in ziel:
					ziel.append(t)
				n.remove_child(l)
				l.queue_free()
		else:
			_einsammeln(c, ziel)


func _info_start() -> void:
	var v: String = lab.variante
	var i: Array = seiten["fahren"]["info"]
	i.push_front(T.t("Gepäckwagen, den eine Figur zieht – Hilfe, Bremsen und Akku ausprobieren") if v == "wagen"
			else T.t("Fahrzeug mit Rädern – Lenkung, Federung und Fahrdynamik ausprobieren") if lab.fahrzeug()
			else T.t("Zweibeiner – hält sich selbst im Gleichgewicht") if lab.robi()
			else (T.t("Laufroboter – Form, Gelenke und Physik ausprobieren") if lab.klassisch() else T.t("Segment-Roboter – Form, Gelenke und Physik ausprobieren")))
	i.append((T.t("1 Finger: drehen · 2 Finger: zoomen, verschieben") if lab.touch else T.t("ziehen = drehen · rechts ziehen = verschieben · Rad = zoomen")).replace(" · ", "\n"))
	var t := T.t("W / S gehen · A / D oder Q / E abbiegen · Leertaste Stopp · G Gehen · 1 – 4 Ansicht · R neu hinstellen · P anhalten · F festhalten · K Kamerabild · I Info · H Bedienfeld · Esc schliessen") if v == "wagen" \
			else T.t("W / S vor / zurück · A / D oder Q / E lenken (Allradlenkung: A / D seitwärts) · Leertaste Stopp · G Fahren · 1 – 4 Ansicht · R neu hinstellen · P anhalten · F festhalten · K Kamerabild · I Info · H Bedienfeld · Esc schliessen") if lab.fahrzeug() \
			else T.t("W / S vor / zurück · A / D seitwärts · Q / E drehen · Leertaste Stopp · G Gehen · 1 – 4 Ansicht · R neu aufstellen · P anhalten · F festhalten · K Kamerabild · I Info · H Bedienfeld · Esc schliessen")
	if lab.pro():
		t += " · " + T.t("Pfeiltasten Blick der Kamera · C Kamera-Arm · L Licht · U umdrehen · J / B Knie vorne / hinten · V Körper verschieben")
	elif lab.robi():
		t += " · " + T.t(lab.ROBI_SEITEN.TASTEN_TEXT)
	i.append(T.t("Tasten") + "\n" + t.replace(" · ", "\n"))


func info_um() -> void:
	(_w["info_feld"] as Control).visible = not (_w["info_feld"] as Control).visible
	(lab._w["scroll"] as ScrollContainer).scroll_vertical = 0
	_bild(_w["info"], (_w["info_feld"] as Control).visible)


func _bild(b: Button, an: bool) -> void:
	var d: Control = b.get_child(0)
	d.set_meta("col", lab.AKZENT if an else (UI.ka("txt") if UI.kacheln else UI.TXT))
	d.queue_redraw()


# ---- auf und zurück -----------------------------------------------------------------------------------------------------------------
func auf(id: String) -> void:
	"""die Seite (oder die Seite, auf der diese Gruppe steht)"""
	if wo.has(id) and not seiten.has(id):
		if id == _w.get("wahl_gruppe"):
			auf("fahren")
			wahl_zeigen(true)
			return
		var b: Control = lab._gruppen[id]
		var n := b.get_parent()
		while n != null and n != _blatt:                   # it stands under «Mehr»
			if n.has_meta("mehr"):
				klappe(n, true)
			n = n.get_parent()
		id = wo[id]
	if not seiten.has(id):
		id = "fahren"
	if lab._such != "" or (lab._w["suche"] as Control).visible:
		suche_zeigen(false)
	_merken()
	var p := [id]
	while str(seiten[p[0]]["eltern"]) != "":
		p.push_front(seiten[p[0]]["eltern"])
	if p != pfad:
		(_w["info_feld"] as Control).visible = false
		seiten[id]["roll"] = 0
		wahl_zeigen(false)
	pfad = p
	_zeigen()


func zurueck() -> bool:
	"""eine Seite höher; false = schon auf der Startseite"""
	if lab._such != "":
		suche_zeigen(false)
		return true
	if pfad.size() < 2:
		return false
	pfad.pop_back()
	wahl_zeigen(false)
	(_w["info_feld"] as Control).visible = false
	_zeigen()
	return true


func _merken() -> void:
	seiten[pfad[-1]]["roll"] = (lab._w["scroll"] as ScrollContainer).scroll_vertical


func _zeigen() -> void:
	var id: String = pfad[-1]
	var such: bool = lab._such != ""
	lab.tab = pfad[1] if pfad.size() > 1 else "fahren"
	for s in seiten:
		if not such:
			(seiten[s]["box"] as Control).visible = s == id
	var start: bool = id == "fahren" and not such
	(_w["zurueck"] as Control).visible = not start
	(_w["luft"] as Control).visible = not start
	(lab._w["modell"] as Control).visible = start
	(_w["titelzeile"] as Control).visible = not start
	(_w["titel"] as Label).text = T.t("Suchen") if such else str(seiten[id]["titel"])
	(_w["info_kopf"] as Control).visible = start
	var ib: Control = _w["info"]                           # ⓘ stands beside the big title, on the front page in the head
	var bei: Control = _w["kopf"] if start else _w["titelzeile"]
	if ib.get_parent() != bei:
		ib.reparent(bei, false)
		if start:
			bei.move_child(ib, (_w["lupe"] as Control).get_index() + 1)
	(_w["info_text"] as Label).text = "\n\n".join(seiten[id]["info"])
	(_w["info"] as Control).visible = not such and not (seiten[id]["info"] as Array).is_empty()
	if such:
		(_w["info_feld"] as Control).visible = false
	_bild(_w["info"], (_w["info_feld"] as Control).visible)
	_bild(_w["lupe"], (lab._w["suche"] as Control).visible)
	_rollen.call_deferred(id)
	lab._sync_servo_sliders()


func _rollen(id: String) -> void:
	if lab._w.get("scroll") != null and pfad[-1] == id:
		(lab._w["scroll"] as ScrollContainer).scroll_vertical = seiten[id]["roll"]


func wahl_zeigen(on: bool) -> void:
	"""Gangart / Lenkung / Hilfe-Stufe: die Auswahl gleich unter der Zeile"""
	if not _w.has("wahl"):
		return
	(lab._gruppen[_w["wahl_gruppe"]] as Control).visible = on
	auffrischen()


func klappe(b: Control, open: bool) -> bool:
	"""von ui_style.gd: Gruppen gehen als Seite auf; ein Teil darin klappt am Platz auf und schliesst die anderen"""
	if b.has_meta("gruppe"):
		if open:
			auf(b.get_meta("gruppe"))
		elif pfad[-1] == b.get_meta("gruppe"):
			zurueck()
		return true
	if not b.has_meta("fold"):
		return false
	if open:
		for w in (b.get_meta("wrap") as Node).get_parent().get_children():
			var a = w.get_meta("klappe") if w.has_meta("klappe") else null
			if a != null and a != b and is_instance_valid(a):
				_klapp(a, false)
	_klapp(b, open)
	return true


func _klapp(b: Control, open: bool) -> void:
	(b.get_meta("fold") as Control).visible = open
	b.get_meta("paint").call()
	var k: Button = (b.get_meta("wrap") as Node).get_child(1)
	k.custom_minimum_size.y = maxf(k.custom_minimum_size.y, 44.0 if lab.touch else 36.0)


func _klappen(n: Node) -> void:
	"""die Teile innerhalb einer Seite anmelden, alle zu"""
	for b in lab._sub_folds(n):
		if not b.has_meta("seite"):
			b.set_meta("seite", self)
			(b.get_meta("wrap") as Node).set_meta("klappe", b)
			_klapp(b, false)


func gelenke_neu() -> void:
	"""nach jedem Neubau der Gelenk-Regler (lab._fill_servo_sliders)"""
	if not _da("gelenke") or not wo.has("gelenke"):
		return
	_einsammeln(lab._gruppen["gelenke"], seiten["gelenke"]["info"])
	_klappen(lab._gruppen["gelenke"])
	_umbrechen(lab._gruppen["gelenke"])
	finger(lab._gruppen["gelenke"])


func _umbrechen(n: Node) -> void:
	"""lange Namen brechen um, statt das Bedienfeld breiter zu machen"""
	for c in n.get_children():
		if c is Button and not c is OptionButton and not c.has_meta("rahmen"):
			var p := c.get_parent()
			if p is VBoxContainer or ((p is GridContainer or (p is HBoxContainer and not c in [lab._w["stopp_btn"], lab._w["neu_btn"], lab._w["power_btn"]])) and (c.size_flags_horizontal & Control.SIZE_EXPAND) != 0):
				(c as Button).autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
				if not p is VBoxContainer:                    # (room for two lines)
					(c as Button).custom_minimum_size.y = 44
				if p is GridContainer and (p as GridContainer).columns == 3:      # (the nine directions: narrow, up to three lines)
					(c as Button).custom_minimum_size.y = 62
					(c as Button).clip_text = false
					(c as Button).add_theme_font_size_override("font_size", 12)
		_umbrechen(c)


func finger(n: Node) -> void:
	"""gross genug: am Finger mindestens 44 hoch, mit der Maus 36"""
	var h := 44.0 if lab.touch else 36.0
	for c in n.get_children():
		if c is BaseButton or c is LineEdit:
			(c as Control).custom_minimum_size.y = maxf((c as Control).custom_minimum_size.y, h)
			if lab.touch:
				(c as Control).custom_minimum_size.x = maxf((c as Control).custom_minimum_size.x, 44.0)
		elif c is HSlider:
			(c as Control).custom_minimum_size.y = maxf((c as Control).custom_minimum_size.y, 36.0 if lab.touch else 22.0)
		finger(c)


# ---- Suche --------------------------------------------------------------------------------------------------------------------------
func suche_zeigen(on: bool) -> void:
	var se: LineEdit = lab._w["suche"]
	se.visible = on
	if on:
		if lab.steu != null:
			lab.steu.loslassen()
		se.grab_focus()
	else:
		se.release_focus()
		if lab._such != "":
			se.text = ""
			suche("")
	_bild(_w["lupe"], on)


func suche(q: String) -> void:
	"""die passenden Zeilen aller Seiten untereinander, darüber der Name der Seite; leer = wie vorher"""
	q = q.strip_edges().to_lower()
	if q != "" and lab._such == "":
		_merken()
	lab._such = q
	var irgend := false
	for id in seiten:
		var s: Dictionary = seiten[id]
		var z = s["zeile"]
		if z != null and z.has_meta("nie"):
			continue
		var t := _filtern(s["box"], q)
		if q != "":
			(s["box"] as Control).visible = t
			irgend = irgend or t
		var k: Label = s["kopf"]
		k.visible = q != "" and id != "fahren"
		var weg := str(s["titel"])
		var e: String = s["eltern"]
		while e not in ["", "fahren"]:
			weg = str(seiten[e]["titel"]) + " › " + weg
			e = seiten[e]["eltern"]
		k.text = weg
	(lab._w["kein_treffer"] as Control).visible = q != "" and not irgend
	_zeigen()


func _filtern(n: Node, q: String) -> bool:
	var treffer := false
	for r in n.get_children():
		if not r is Control or r.has_meta("such_kopf"):
			continue
		var innen: Control = null
		if r.has_meta("gruppe"):
			innen = r
		elif r.has_meta("klappe") and is_instance_valid(r.get_meta("klappe")):
			innen = r.get_meta("klappe")
		if q == "":
			if r.has_meta("such_war"):
				r.visible = r.get_meta("such_war")
				r.remove_meta("such_war")
			if innen != null:
				_filtern(innen, q)
				if innen.has_meta("such_auf"):
					innen.remove_meta("such_auf")
					_klapp(innen, false)
			continue
		var gruppe := innen != null and innen.has_meta("gruppe")
		if (not r.visible and not r.has_meta("such_war") and not gruppe) or r.has_meta("nie"):
			continue                                       # (not for this robot, or not now)
		var ok := false
		if innen != null:
			ok = _filtern(innen, q)
			if not gruppe:
				ok = ok or (r.get_child(1) as Button).text.to_lower().contains(q)
				if ok and not (innen.get_meta("fold") as Control).visible:
					innen.set_meta("such_auf", true)
					_klapp(innen, true)
		else:
			ok = lab.texte(r).to_lower().contains(q)
		if not r.has_meta("such_war"):
			r.set_meta("such_war", r.visible)
		r.visible = ok
		treffer = treffer or ok
	return treffer


# ---- laufend ------------------------------------------------------------------------------------------------------------------------
func auffrischen() -> void:
	"""5 × pro Sekunde: was von Tasten, Controller und Leiste aus ändern kann"""
	if _w.has("wahl_text"):
		(_w["wahl_text"] as Label).text = lab.gang_name(lab.bew.gang)
	for k in ["tempo", "hoehe"]:
		var d := _regler(k)
		if not d.is_empty() and lab.bew.get(k) != null:
			var v := float(lab.bew.get(k))
			if absf((d["sl"] as HSlider).value - v) > (d["sl"] as HSlider).step * 0.6:
				(d["sl"] as HSlider).set_value_no_signal(v)
				(d["val"] as Label).text = (d["fmt"] as Callable).call(v).strip_edges()
	var kz: Control = _w.get("koerper_zusatz")
	if kz != null and lab.steu != null and lab._such == "":
		kz.visible = lab.steu.koerper
	var nk: Dictionary = lab._w.get("regler_neigen", {})
	if not nk.is_empty() and lab.steu != null:
		(nk["sl"] as HSlider).set_value_no_signal(lab.steu.neigen)
	var tz: CheckButton = lab._w.get("t_zur_mitte")
	if tz != null and lab.steu != null:
		tz.set_pressed_no_signal(lab.steu.zur_mitte)


func stil() -> void:
	"""nach einem Wechsel von Stil oder hell / dunkel"""
	_bild(_w["info"], (_w["info_feld"] as Control).visible)
	_bild(_w["lupe"], (lab._w["suche"] as Control).visible)
	_titel(lab._w["modell"])
	_titel(lab._w["titel"])
	var col: Color = UI.ka("txt") if UI.kacheln else UI.TXT
	for s in seiten.values():
		var z = s["zeile"]
		if z != null:
			for c in z.get_children():
				if c.has_meta("col") and c != z.get_meta("pfeil"):
					c.set_meta("col", col)
					c.queue_redraw()
