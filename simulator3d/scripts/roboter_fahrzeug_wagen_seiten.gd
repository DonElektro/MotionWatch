extends "res://scripts/roboter_fahrzeug_seiten.gd"
## Roboter-Labor: das Bedienfeld des Wanderwagens (Besitzer 22.12.2026, Schritt 2: Nr. robi-4) - gleiche Seiten wie Quad und Mover
## (was wo liegt: roboter_menue.gd), die Bauteile und die Gruppen Steuerung, Gelände, Physik, Ansicht und Anzeigen von dort.
##   Start:   Fahrart (ziehen | mitfahren | Zugbügel, je nach Fahrart ihre Regler) · Zelt, Licht und MoveEye-Mast; die beiden Zeilen stehen oben
##            und unter Auto-Power (_platz()). Hilfe-Stufe und Gehtempo gelten nur an der Deichsel, sonst sind sie ausgeblendet.
##   Lehnt der Wagen etwas ab, steht der Grund an Ort und Stelle (_grundzeile), daneben ein Knopf, der ihn behebt (HILFEN). Er verschwindet,
##   sobald es geht.
##   Fahren:  Hilfe-Stufe · Gehen (Wer zieht: Figur | Robi, Richtungen, Loslassen, Feststellbremse, Anleitung) · Steuerung
##   Haltung: Schwerpunkt
##   Bauen:   Gepäck und Achse (Gepäck, Lage der Achse, Kupplung, Deckel, Massen) · Federn und Dämpfer · Motoren, Bremsen und Akku
##   Messen:  Fahrdaten (Deichsel, Kippen, Tempo, Räder) · Akku und Reichweite · Anzeigen

const WG = preload("res://scripts/roboter_fahrzeug_wagen.gd")
const ZIEHER = preload("res://scripts/roboter_robi_zieher.gd")
const ANTRIEB_R = preload("res://scripts/roboter_robi_antrieb.gd")     # (nur für die Übersetzung mit Zahlen)
const WER := [["figur", "Gehende Figur"], ["robi", "Robi"]]
const ZUSTAND_R := {"kommt": "Robi geht zur Deichsel", "liegt": "Robi ist umgefallen", "steht_auf": "Robi steht auf",
		"bleibt_liegen": "Robi kommt nicht hoch: «Wieder ankuppeln» stellt ihn neu hin"}
const SYMBOLE = preload("res://scripts/roboter_symbole.gd")
const MODUS_TEXT := [
	"An der Deichsel ziehen: die Figur geht voraus, der Wagen hilft und bremst.",
	"Mitfahren: vorne klappt ein drittes Rad aus, die Figur sitzt auf dem Deckel und lenkt mit Füssen und Lenker. Bis 25 km/h. Vor engen Kurven bremst der Wagen selbst, bergab lädt er den Akku. Auf den Deckel gehört dann kein Gepäck (höchstens 35 kg, alles in der Wanne).",
	"Vom Wagen ziehen lassen: die Figur hält hinten den Zugbügel mit Gas und Lenkung. Lässt sie los, bremst der Wagen sanft bis zum Halt.",
	"Umstellen geht nur im Stand. Wird es zu steil, bleibt der Wagen stehen, bevor das vordere Rad abhebt.",
]
const AUFBAU_TEXT := [
	"Zelt: die Klappen gehen nach vorne und hinten auf, vier Stützen tragen die Liegefläche von 200 × 60 cm. Es braucht Platz, höchstens 12° Neigung und die Feststellbremse. Mit offenem Zelt fährt der Wagen nicht.",
	"Licht: weiss in Fahrtrichtung, rot hinten, dazu Bremslicht und Blinker. «Automatisch» leuchtet beim Fahren und kurz danach.",
	"MoveEye-Mast: derselbe Kopf wie bei Quad und Mover, abnehmbar. Er hebt den Schwerpunkt etwas an. Das Kamerabild erscheint im kleinen Bild der Ansicht.",
]
const LICHT_W := [["aus", "Aus"], ["auto", "Automatisch"], ["ein", "Ein"]]
const MAST_W := ["Ohne Mast", "Niedrig (1,45 m)", "Hoch (2,10 m)"]
const TEMPO_W := {"gehen": "Tempo beim Gehen", "joggen": "Tempo beim Joggen", "skates": "Tempo auf Inlineskates"}
# Was einen Grund behebt: Grund -> [Knopf, was er tut (_helfen)]
const HILFEN := {
	"Auf dem Deckel liegt Gepäck: zum Mitfahren höchstens 35 kg laden.": ["Gepäck auf 35 kg", "gepaeck"],
	"Zelt: Zuerst das Gepäck vom Deckel nehmen (höchstens 35 kg, alles in der Wanne).": ["Gepäck auf 35 kg", "gepaeck"],
	"Zelt: Zuerst die Feststellbremse anziehen.": ["Feststellbremse anziehen", "bremse"],
	"Das Zelt ist offen: Zuerst abbauen.": ["Zelt abbauen", "zelt_ab"],
	"Zuerst wieder ankuppeln.": ["Wieder ankuppeln", "ankuppeln"],
}
const GRUPPEN_W := [["fz_modus", "Fahrart", "fahren"], ["fz_aufbau", "Zelt, Licht und Mast", "fahren"], ["kraft", "Grösse und Power-Mode", "fahren"], ["fz_hilfe", "Hilfe-Stufe", "fahren"], ["fz_fahren", "Gehen", "fahren"], ["steuerung", "Steuerung", "fahren"],
		["fz_schwerpunkt", "Schwerpunkt", "haltung"],
		["fz_form", "Gepäck und Achse", "bauen"], ["fz_federn", "Federn und Dämpfer", "bauen"], ["fz_antrieb", "Motoren, Bremsen und Akku", "bauen"],
		["fz_gelaende", "Gelände", "welt"], ["physik", "Physik", "welt"], ["ansicht", "Ansicht", "welt"],
		["fz_anzeige", "Fahrdaten", "messen"], ["fz_akku", "Akku und Reichweite", "messen"], ["anzeigen", "Anzeigen", "messen"]]
const ANLEITUNG_W := [
	"Wanderwagen: zwei Räder mit Nabenmotoren, eine lange Deichsel und eine Figur, die ihn zieht. Du steuerst die Figur, der Wagen folgt und hilft von selbst.",
	"Hilfe-Stufe: so viel der Arbeit übernehmen die Motoren bergauf und in der Ebene. Der Wagen misst dafür die Kraft an der Deichsel und seine Neigung – sein Gewicht muss ihm niemand sagen.",
	"Bergab bremst der Wagen immer selbst mit den Motoren und lädt den Akku, auch bei «Hilfe aus». Ist der Akku voll, übernehmen die Scheibenbremsen.",
	"Loslassen / Sturz: die Motoren gehen aus, die Scheibenbremsen halten den Wagen sanft an und halten ihn fest. Das lässt sich nicht abschalten. Der Bug senkt sich dabei auf den Boden.",
	"Lage der Achse: weiter hinten = mehr Gewicht an der Hüfte, aber der Wagen hebt dich bergauf nicht an. Weiter vorne = leichter in der Ebene, am steilen Hang zieht die Deichsel nach oben.",
	"Kippen: der Wagen ist nur 60 cm breit. Quer an einem steilen Hang (ab etwa 20°) kippt er mit hohem Gepäck um – die Kipp-Reserve in den Fahrdaten warnt vorher.",
	"Controller: linker Stick = abbiegen, R2 (RT) = gehen, L2 (LT) = anhalten und dann rückwärts, Steuerkreuz hoch / runter = Gehtempo, R1 / L1 (RB / LB) = Hilfe-Stufe.",
	"Wer zieht: die Figur geht immer genau, wie du steuerst. Robi hält sich beim Ziehen selbst im Gleichgewicht, die Deichsel zieht und schiebt wirklich an ihm. Stürzt er oder lässt er los, bremst der Wagen sanft. Er steht auf und geht mit «Wieder ankuppeln» zur Deichsel zurück.",
	"Mitfahren und Zugbügel: R2 (RT) = Gas, L2 (LT) = Bremse und dann rückwärts, linker Stick = lenken, Steuerkreuz hoch / runter = Tempo. Mit der Tastatur W / S und A / D.",
	"Tasten: M (Controller X) = nächste Fahrart, L (B) = Licht, X (Back) = loslassen oder wieder ankuppeln, N (R1 / L1) = am Zugbügel Gehen, Joggen, Inlineskates.",
	"Akku: die Verluste in Motor, Regler, Akku und Elektronik sind mitgerechnet. Die Hochrechnung zeigt, für wie viele Höhenmeter ein voller Akku reicht.",
]


var _wunsch := {}                      # Zeile -> was zuletzt abgelehnt wurde ("" = nichts)


func bauen(l) -> void:
	lab = l
	w = {}
	lab.model.robi_erlaubt = true                       # (only in the lab: in the cave and in the valley the figure pulls)
	if not lab.model.built_ok:
		lab.model.einrichten()
	_wunsch = {}
	for g in GRUPPEN_W:
		lab.gruppe(g[0], g[1], g[2])
	lab._page_kraft(lab.gruppe("kraft"))
	_fahrart(lab.gruppe("fz_modus"))
	_aufbau(lab.gruppe("fz_aufbau"))
	_hilfe(lab.gruppe("fz_hilfe"))
	_gehen(lab.gruppe("fz_fahren"))
	_steuerung(lab.gruppe("steuerung"))
	_schwerpunkt_w(lab.gruppe("fz_schwerpunkt"))
	_gepaeck(lab.gruppe("fz_form"))
	_federn(lab.gruppe("fz_federn"))
	_motoren(lab.gruppe("fz_antrieb"))
	_gelaende(lab.gruppe("fz_gelaende"))
	_physik(lab.gruppe("physik"))
	lab._page_ansicht(lab.gruppe("ansicht"))
	_anzeige(lab.gruppe("fz_anzeige"))
	_akku(lab.gruppe("fz_akku"))
	_anzeigen(lab.gruppe("anzeigen"))
	lab._toggle(lab.gruppe("anzeigen"), T.t("Kräfte an der Deichsel (blau = Zug, orange = Druck, gelb = Last)"), lab.model.linien_an,
			func(on: bool): lab.model.linien_an = on)
	_platz.call_deferred()                              # (the menu sorts its pages right after this)


func _platz() -> void:
	"""Fahrart zuoberst auf der Startseite, Zelt, Licht und Mast unter Auto-Power"""
	if not lab.is_open() or lab.fz_seiten != self:
		return
	for id in ["fz_modus", "fz_aufbau"]:
		(lab._gruppen[id] as Control).set_meta("reiter", "fahren")
	var pg: Control = lab._w["page_fahren"]
	var zm: Button = lab.menue.seiten["fz_modus"]["zeile"]
	pg.move_child(zm, (lab.menue._w["wahl"] as Control).get_index())
	pg.move_child(lab.menue.seiten["fz_aufbau"]["zeile"], (lab._w["autopower_btn"] as Control).get_index() + 1)
	var r := Label.new()                               # the one chosen now, at the right (like «Hilfe-Stufe»)
	r.set_anchors_preset(Control.PRESET_FULL_RECT)
	r.offset_left = 92
	r.offset_right = -36
	r.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	r.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	r.clip_text = true
	r.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	r.add_theme_color_override("font_color", UI.ACC)
	zm.add_child(r)
	w["modus_zeile"] = r
	auffrischen()


static func _sym(k: String) -> String:
	return k if SYMBOLE.SYM.has(k) else ""


static func _fest(t: String) -> String:
	"""Zahl und Einheit bleiben beim Umbrechen beisammen («1,45 m», «35 kg»)"""
	return t.replace(" m)", "\u00a0m)").replace(" kg", "\u00a0kg")


func _reihe(pg: Control) -> HBoxContainer:
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 4)
	pg.add_child(h)
	return h


func _grundzeile(pg: Control, k: String) -> void:
	"""warum etwas nicht ging (steht nur da, solange es gilt), daneben der Knopf, der es behebt"""
	var h := _reihe(pg)
	h.visible = false
	var l := UI.small("", UI.RED)
	l.add_theme_font_size_override("font_size", 13)
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	l.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	h.add_child(l)
	var b: Button = lab._button(h, "", func(): _helfen(k))
	b.custom_minimum_size = Vector2(130, 44)
	b.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	b.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	w["grund_" + k] = h


func _fahrart(pg: VBoxContainer) -> void:
	for t in MODUS_TEXT:
		pg.add_child(UI.small(T.t(t)))
	for e in WG.MODI:
		var id: String = e[0]
		var b: Button = lab._button(pg, T.t(e[1]), func(): modus_waehlen(id), false, _sym("w_" + id))
		b.alignment = HORIZONTAL_ALIGNMENT_LEFT
		b.custom_minimum_size.y = 44
		w["modus_" + id] = b
	_grundzeile(pg, "modus")
	w["fest_hier"] = lab._toggle(pg, T.t("Feststellbremse"), false, func(on: bool): lab.model.set_feststell(on))   # (only while it is on: it holds him)
	w["modus_info"] = _zeile(pg)
	_regler(pg, ["v_fahrt", "Höchsttempo", "km/h", 1.0])
	var h := _reihe(pg)
	w["gangarten"] = h
	for e in lab.model.gangarten():
		var id: String = e[0]
		var b: Button = lab._button(h, T.t(e[1]), func(): lab.set_shape("gangart", _index(lab.model.gangarten(), id)), false, _sym("w_" + id))
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.size_flags_stretch_ratio = 1.5 if id == "skates" else 1.0      # (the long word fits on one line)
		w["gangart_" + id] = b
	for k in TEMPO_W:
		_regler(pg, ["v_" + str(k), TEMPO_W[k], "km/h", 1.0])


static func _index(liste: Array, id: String) -> float:
	return float(liste.map(func(x): return x[0]).find(id))


func modus_waehlen(id: String) -> void:
	lab.stop_all()
	lab.set_shape("modus", _index(WG.MODI, id))
	_wunsch["modus"] = id if lab.model.modus != id else ""
	auffrischen()


func _aufbau(pg: VBoxContainer) -> void:
	for t in AUFBAU_TEXT:
		pg.add_child(UI.small(T.t(t)))
	var zb: Button = lab._button(pg, T.t("Zelt aufbauen"), func(): zelt_um(), false, _sym("w_zelt"))
	zb.custom_minimum_size.y = 44
	w["zelt"] = zb
	_grundzeile(pg, "zelt")
	w["zelt_info"] = _zeile(pg)
	pg.add_child(UI.small(T.t("Licht")))
	var h := _reihe(pg)
	for i in LICHT_W.size():
		var b: Button = lab._button(h, T.t(LICHT_W[i][1]), func(): lab.set_shape("licht", float(i)))
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		w["licht_" + str(LICHT_W[i][0])] = b
	w["camping"] = lab._toggle(pg, T.t("Campinglicht"), lab.model.aufbau.licht.camping, func(on: bool): lab.set_shape("camping", float(on)))
	pg.add_child(UI.small(T.t("MoveEye-Mast")))
	var hm := _reihe(pg)
	for i in MAST_W.size():
		var b: Button = lab._button(hm, _fest(T.t(MAST_W[i])), func(): mast_waehlen(i))
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		w["mast_%d" % i] = b
	_grundzeile(pg, "mast")
	w["mastbild"] = lab._toggle(pg, T.t("Kamerabild vom Mast"), lab.model.aufbau.mast.bild_an, func(on: bool): mastbild(on))
	for e in [["schwenk", "Kamera schwenken", -170.0, 170.0], ["neige", "Kamera neigen", -35.0, 25.0]]:
		var k: String = e[0]
		w[k] = lab._slider(pg, T.t(e[1]), e[2], e[3], 1.0, 0.0, "°", func(x: float): lab.model.aufbau.setze(k, x))
	w["watt"] = _zeile(pg)


func zelt_um() -> void:
	"""Knopf «Zelt aufbauen» / «Zelt abbauen»"""
	var auf: bool = not lab.model.aufbau.zelt.auf
	if auf:
		lab.stop_all()
	_wunsch["zelt"] = "" if lab.model.aufbau.setze("zelt", int(auf)) else "auf"
	auffrischen()


func mast_waehlen(i: int) -> void:
	var war: int = lab.model.aufbau.mast.stufe
	lab.set_shape("mast", float(i))
	_wunsch["mast"] = "" if lab.model.aufbau.mast.stufe == i else str(i)
	if war == 0 and lab.model.aufbau.mast.stufe > 0 and lab.model.aufbau.mast.bild_an:
		lab.set_pip(true)
	auffrischen()


func mastbild(on: bool) -> void:
	lab.set_shape("mastbild", float(on))
	if on:
		lab.set_pip(true)


func _warum(k: String) -> String:
	"""geht der abgelehnte Wunsch jetzt? sonst der Grund"""
	var id := str(_wunsch.get(k, ""))
	if id == "":
		return ""
	var a = lab.model.aufbau
	match k:
		"modus":
			return lab.model.modus_frei(id)
		"zelt":
			if a.zelt.auf:
				return ""
			var g: String = a.zelt.pruefen()
			return "" if g == "" else a.zelt.GRUENDE[g]
	return a.mast_frei(int(id))


func _gruende() -> void:
	for k in ["modus", "zelt", "mast"]:
		var h: Control = w["grund_" + k]
		var g := _warum(k)
		if g == "":
			_wunsch[k] = ""
		_sichtbar(h, g != "")
		if g == "":
			continue
		(h.get_child(0) as Label).text = T.t(g)
		var b: Button = h.get_child(1)
		b.visible = HILFEN.has(g)
		if b.visible:
			b.set_meta("tut", HILFEN[g][1])
			var t := _fest(T.t(HILFEN[g][0]))
			if b.text != t:
				b.text = t


func _helfen(k: String) -> void:
	match str(((w["grund_" + k] as Control).get_child(1) as Button).get_meta("tut", "")):
		"gepaeck":
			lab.set_shape("last", WG.WANNE_KG)
		"bremse":
			lab.model.set_feststell(true)
		"zelt_ab":
			lab.model.aufbau.setze("zelt", 0)
		"ankuppeln":
			lab.wagen_loslassen(false)
	auffrischen()


func _sichtbar(c: Control, an: bool) -> void:
	if lab._such == "" and c.visible != an:              # (the search shows and hides the rows itself)
		c.visible = an


func _zeile(pg: Control) -> Label:
	var l := UI.small("", UI.TXT)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	pg.add_child(l)
	return l


func _hilfe(pg: VBoxContainer) -> void:
	pg.add_child(UI.small(T.t("So viel übernehmen die Motoren bergauf und in der Ebene (auch mit «Nächste Gangart» der Steuerung). Bergab bremst der Wagen immer selbst.")))
	for e in WG.STUFEN:
		var id: String = e[0]
		var b: Button = lab._button(pg, T.t(e[1]), func(): lab.set_lenkung(id))
		b.alignment = HORIZONTAL_ALIGNMENT_LEFT
		lab._w["gang_" + id] = b


func _gehen(pg: VBoxContainer) -> void:
	pg.add_child(UI.small(T.t("W / S gehen vor / zurück · A / D oder Q / E abbiegen · Leertaste Stopp. Klick in die Welt = die Figur geht dorthin.")))
	pg.add_child(UI.small(T.t("Wer zieht")))
	var hw := HBoxContainer.new()
	hw.add_theme_constant_override("separation", 4)
	pg.add_child(hw)
	for i in WER.size():
		var bw: Button = lab._button(hw, T.t(WER[i][1]), func(): lab.set_shape("zieher", float(i)))
		bw.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		w["wer_%d" % i] = bw
	w["wer_info"] = _zeile(pg)
	var gr := GridContainer.new()
	gr.columns = 3
	gr.add_theme_constant_override("h_separation", 4)
	gr.add_theme_constant_override("v_separation", 4)
	pg.add_child(gr)
	for e in [["Kurve links", Vector3(0, 1, 1)], ["Vorwärts", Vector3(0, 1, 0)], ["Kurve rechts", Vector3(0, 1, -1)],
			["An Ort drehen links", Vector3(0, 0, 1)], ["Stopp", Vector3.ZERO], ["An Ort drehen rechts", Vector3(0, 0, -1)],
			["", Vector3.ZERO], ["Rückwärts", Vector3(0, -1, 0)]]:
		if e[0] == "":
			gr.add_child(Control.new())
			continue
		var c: Vector3 = e[1]
		var b: Button = lab._button(gr, T.t(e[0]), func(): lab.drive_dir(c))
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.clip_text = true
	_regler(pg, ["tempo_max", "Gehtempo", "m/s", 0.05])
	w["los"] = lab._button(pg, T.t("Loslassen / Sturz"), func(): lab.wagen_loslassen(lab.model.angekuppelt))
	w["fest"] = lab._toggle(pg, T.t("Feststellbremse"), lab.model.feststell, func(on: bool): lab.model.set_feststell(on))
	lab._button(pg, T.t("Neu hinstellen (R)"), func(): lab.reset())
	var gi := _zeile(pg)
	lab._w["gang_info"] = gi
	var an := UI.sub_fold(pg, T.t("Anleitung: Wanderwagen"), false)
	for z in ANLEITUNG_W:
		var al := UI.small("· " + T.t(z), UI.TXT)
		al.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		an.add_child(al)
	w["anleitung"] = an


func _schwerpunkt_w(pg: VBoxContainer) -> void:
	pg.add_child(UI.small(T.t("Der Schwerpunkt kommt aus Wanne, Akku, Rädern, Deichsel und Gepäck; hier zusätzlich verschieben (z. B. Gepäck weiter vorne). Höher = kippt früher.")))
	for f in FM.SCHWER_F:
		_regler(pg, f)
	w["sp_info"] = _zeile(pg)


func _gepaeck(pg: VBoxContainer) -> void:
	pg.add_child(UI.small(T.t("Bis 35 kg liegen in der Wanne, der Rest auf dem Deckel. Die Achse weiter hinten = mehr Gewicht an der Hüfte.")))
	for f in WG.LADUNG_W:
		_regler(pg, f)
	pg.add_child(UI.small(T.t("Deichsel angehängt am")))
	var hb := HBoxContainer.new()
	hb.add_theme_constant_override("separation", 4)
	pg.add_child(hb)
	for i in WG.KUPPLUNGEN.size():
		var b: Button = lab._button(hb, T.t(str(WG.KUPPLUNGEN[i][0])), func(): lab.set_shape("kupplung", float(i)))
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		w["kup_%d" % i] = b
	w["deckel"] = lab._toggle(pg, T.t("Deckel offen"), lab.model.deckel_offen, func(on: bool): lab.model.set_deckel(on))
	w["deckel_hinweis"] = _zeile(pg)
	for f in WG.FORM_W:
		_regler(pg, f)
	w["form_info"] = _zeile(pg)


func _motoren(pg: VBoxContainer) -> void:
	pg.add_child(UI.small(T.t("Je Rad ein Nabenmotor und eine Scheibenbremse. Reicht das Moment nicht, zieht die Figur den Rest.")))
	for f in WG.ANTRIEB_W:
		_regler(pg, f)
	lab._w["t_asr"] = lab._toggle(pg, T.t("Schlupfregelung (Räder drehen nicht durch)"), float(lab.model.p.get("asr", 1.0)) >= 0.5,
			func(on: bool): lab.set_shape("asr", 1.0 if on else 0.0))


func _anzeige(pg: VBoxContainer) -> void:
	w["deichsel"] = _zeile(pg)
	super._anzeige(pg)


func _akku(pg: VBoxContainer) -> void:
	w["akku"] = _zeile(pg)
	w["prognose"] = _zeile(pg)
	lab._button(pg, T.t("Zähler auf null"), func(): lab.model.zaehler_null())


# ---- Tasten, Controller (roboter_steuerung.gd) und /control «set» ------------------------------------------------------------------
func befehl(id: String, wert) -> String:
	"""dasselbe wie die Bedienelemente; -> "" oder der Grund, warum nicht"""
	var m = lab.model
	match id:
		"fahrart":
			var name := str(wert)
			if not name in WG.MODI.map(func(x): return x[0]):
				return "Diesen Modus gibt es nicht."
			modus_waehlen(name)
			return "" if m.modus == name else m.modus_frei(name)
		"gangart":
			if not m.set_gangart(str(wert)):
				return m.aufbau.GRUENDE["unbekannt"]
		"tempo":
			lab.set_shape(_tempo_k(), float(wert))
		_:
			if not m.aufbau.setze(id, wert):
				return m.aufbau.grund()
	lab.mark_dirty()
	auffrischen()
	return ""


func _tempo_k() -> String:
	"""der Regler, der bei dieser Fahrart das Höchsttempo gibt"""
	var m = lab.model
	return "tempo_max" if m.modus == "ziehen" else "v_fahrt" if m.modus == "mitfahren" else "v_" + str(m.gangarten()[int(roundf(float(m.p["gangart"])))][0])


func aktion(akt: String) -> void:
	var m = lab.model
	match akt:
		"w_fahrart":
			var ids := WG.MODI.map(func(x): return x[0])
			var id: String = ids[posmod(ids.find(m.modus) + 1, ids.size())]
			modus_waehlen(id)
			var g: String = "" if m.modus == id else m.modus_frei(id)
			lab.steu.schild(T.t(g) if g != "" else T.t(m.modus_info()["name"]))
		"w_licht":
			var i := posmod(int(roundf(float(m.p["licht"]))) + 1, LICHT_W.size())
			lab.set_shape("licht", float(i))
			lab.steu.schild(T.t("Licht") + ": " + T.t(LICHT_W[i][1]))
		"w_los":
			lab.wagen_loslassen(m.angekuppelt)
	auffrischen()


func tempo_stufe(d: int) -> bool:
	"""Mitfahren, Zugbügel: 1 km/h schneller / langsamer; false = an der Deichsel (Gehtempo wie bisher)"""
	var k := _tempo_k()
	if k == "tempo_max":
		return false
	lab.set_shape(k, roundf(float(lab.model.p[k])) + d)
	lab.steu.schild(T.t("Tempo") + " %d km/h" % int(lab.model.p[k]))
	return true


func gang_wechseln(d: int) -> bool:
	"""am Zugbügel Gehen / Joggen / Inlineskates; beim Mitfahren nichts; false = an der Deichsel (Hilfe-Stufe wie bisher)"""
	var m = lab.model
	if m.modus == "ziehen":
		return false
	if m.modus == "buegel":
		var i := posmod(int(roundf(float(m.p["gangart"]))) + d, m.gangarten().size())
		lab.set_shape("gangart", float(i))
		lab.steu.schild(T.t(m.gangarten()[i][1]))
		auffrischen()
	return true


# ---- Texte ---------------------------------------------------------------------------------------------------------------
func robi_text() -> String:
	"""was Robi an der Deichsel gerade macht oder warum er steht; "" = nichts Besonderes"""
	var z = lab.model.zieher
	if z == null:
		return ""
	if ZUSTAND_R.has(z.zustand):
		return T.t(ZUSTAND_R[z.zustand])
	if lab.model.angekuppelt and lab.model.wird_angehoben():
		return T.t("Robi zieht die Deichsel herauf")
	return ANTRIEB_R.uebersetzt(T, z.grund())


func _fahrt_text() -> String:
	"""Mitfahren, Zugbügel und Umbau in einer Zeile"""
	var m = lab.model
	var i: Dictionary = m.modus_info()
	var a := T.t(str(i["name"]))
	if i["umbau"]:
		return a + " · " + T.t("wird umgebaut: %.0f %%") % (float(i["fortschritt"]) * 100.0)
	if i["gestuerzt"]:
		return a + " · " + T.t("umgekippt: «Neu» stellt ihn wieder hin")
	if not m.angekuppelt:
		return a + " · " + T.t("Losgelassen – Motoren aus, die Bremsen halten")
	a += " · " + T.t("%.0f von %.0f km/h") % [absf(float(i["tempo_kmh"])), i["grenze_kmh"]]
	if i["zu_steil"]:
		a += " · " + T.t("zu steil, er bleibt stehen")
	elif i["hang_halt"] == "runter":
		a += " · " + T.t("zu steil hinunter, er hält an: rückwärts oder anders lenken")
	elif i["hang_halt"] == "quer":
		a += " · " + T.t("zu schräg, er hält an: rückwärts oder anders lenken")
	elif i["hang_langsam"]:
		a += " · " + T.t("langsam wegen des Hangs")
	elif i["kurve_bremst"]:
		a += " · " + T.t("bremst vor der Kurve")
	elif float(i["buegel_n"]) > 5.0:
		a += " · " + T.t("zieht mit %.0f N") % i["buegel_n"]
	return a


func _zelt_text() -> String:
	var z = lab.model.aufbau.zelt if lab.model.aufbau != null else null
	if z == null or z.zu():
		return ""
	if z.steht():
		return T.t("Das Zelt steht")
	return (T.t("Das Zelt wird aufgebaut: %.0f %%") if z.auf else T.t("Das Zelt wird abgebaut: %.0f %%")) % ((z.anteil() if z.auf else 1.0 - z.anteil()) * 100.0)


func _deichsel_text() -> String:
	var m = lab.model
	if m.fahrt != null:
		return _fahrt_text()
	if _zelt_text() != "":
		return _zelt_text()
	var ro := robi_text()
	if ro != "" and not m.angekuppelt:
		return ro + " · " + T.t("Losgelassen – Motoren aus, die Bremsen halten")
	if not m.angekuppelt:
		return T.t("Losgelassen – Motoren aus, die Bremsen halten")
	if m.abgrund:
		return T.t("Kante: weiter geht es mit dem Wagen nicht")
	var z: float = m.zug
	var a := (T.t("Zug %.0f N (%.1f kg)") if z >= 0.0 else T.t("Druck %.0f N (%.1f kg)")) % [absf(z), absf(z) / 9.81]
	return (ro + " · " if ro != "" else "") + a + " · " + T.t("Gewicht an der Deichsel %.1f kg") % (float(m.stuetzlast) / 9.81)


func _akku_kurz() -> String:
	var m = lab.model
	var pw: float = m.p_akku
	return T.t("Akku %.0f %%") % m.soc + " · " + (T.t("lädt mit %.0f W") % -pw if pw < -0.5 else T.t("braucht %.0f W") % maxf(0.0, pw))


func _warnung() -> String:
	var m = lab.model
	if m.gekippt:
		return T.t("UMGEKIPPT") + " · "
	if m.hebt():
		return T.t("Deichsel zieht nach oben") + " · "
	return T.t("KIPPGEFAHR") + " · " if m.kipp_warnung else ""


static func _null(v: float, stufe: float) -> float:
	"""gerundet, und 0 ohne Minus"""
	return snappedf(v, stufe) + 0.0


func _bewegt() -> String:
	return lab._move_text().replace("-0.00 ", "0.00 ") if lab.model.fahrt == null else lab._dir_text(lab.bew.cmd) if lab.bew.cmd != Vector3.ZERO else T.t("Stillstand") if absf(lab.model.tempo) < 0.05 else T.t("Rollt aus")


func status_zeilen() -> Array:
	var m = lab.model
	var licht: float = m.aufbau.watt() if m.aufbau != null else 0.0
	return [T.t("Roboter-Labor") + " · " + (T.t("Physik angehalten") if lab.paused else T.t("Physik läuft")) + (" · " + T.t("Rumpf festgehalten") if m.hold else "")
			+ (" · " + T.t("Feststellbremse") if m.feststell else ""), _deichsel_text(), _akku_kurz() + (" (" + T.t("Licht und Mast %.0f W") % licht + ")" if licht > 0.0 else "") + " · " + T.t("Neigung %.0f°") % _null(m.neigung.x, 1.0),
			_warnung() + T.t("Kipp-Reserve %.0f°") % m.kipp_winkel + " · " + _bewegt()]


func _schritt2() -> void:
	"""Fahrart, Zelt, Licht und Mast"""
	var m = lab.model
	var a = m.aufbau
	if a == null:
		return
	if w.has("modus_zeile"):
		(w["modus_zeile"] as Label).text = T.t(m.modus_info()["name"])
	var zieht: bool = m.modus == "ziehen"
	if lab.menue._w.has("wahl"):
		_sichtbar(lab.menue._w["wahl"], zieht)
	_sichtbar(lab._w["form_tempo_max"]["box"], zieht)
	_sichtbar(lab._w["form_v_fahrt"]["box"], m.modus == "mitfahren")
	_sichtbar(w["gangarten"], m.modus == "buegel")
	var gang: String = m.gangarten()[int(roundf(float(m.p["gangart"])))][0]
	for e in m.gangarten():
		lab._paint_btn(w["gangart_" + str(e[0])], e[0] == gang)
		_sichtbar(lab._w["form_v_" + str(e[0])]["box"], m.modus == "buegel" and e[0] == gang)
	for e in WG.MODI:
		lab._paint_btn(w["modus_" + str(e[0])], e[0] == m.modus)
	_gruende()
	(w["fest_hier"] as CheckButton).set_pressed_no_signal(m.feststell)
	_sichtbar(w["fest_hier"], m.feststell)
	_sichtbar(w["modus_info"], not zieht or m.fahrt != null)
	if (w["modus_info"] as Control).is_visible_in_tree():
		(w["modus_info"] as Label).text = _fahrt_text() + "\n" + _akku_kurz()
	lab.set_text(w["zelt"], T.t("Zelt abbauen") if a.zelt.auf else T.t("Zelt aufbauen"))
	(w["zelt_info"] as Label).text = _zelt_text()
	_sichtbar(w["zelt_info"], _zelt_text() != "")
	for e in LICHT_W:
		lab._paint_btn(w["licht_" + str(e[0])], a.licht.modus == e[0])
	(w["camping"] as CheckButton).set_pressed_no_signal(a.licht.camping)
	for i in MAST_W.size():
		lab._paint_btn(w["mast_%d" % i], a.mast.stufe == i)
	(w["mastbild"] as CheckButton).set_pressed_no_signal(a.mast.bild_an)
	for k in ["mastbild", "schwenk", "neige"]:
		_sichtbar(w[k]["box"] if w[k] is Dictionary else w[k], a.mast.stufe > 0)
	for k in ["schwenk", "neige"]:
		if not is_equal_approx((w[k]["sl"] as HSlider).value, float(a.mast.get(k))):
			(w[k]["sl"] as HSlider).set_value_no_signal(float(a.mast.get(k)))
			(w[k]["val"] as Label).text = (w[k]["fmt"] as Callable).call(float(a.mast.get(k))).strip_edges()
	(w["watt"] as Label).text = T.t("Licht und Mast brauchen %.0f W") % a.watt()
	_sichtbar(w["watt"], a.watt() > 0.0)


# ---- auffrischen ----------------------------------------------------------------------------------------------------------------
func auffrischen() -> void:
	var m = lab.model
	_schritt2()
	for e in WG.STUFEN:
		var b: Button = lab._w.get("gang_" + e[0])
		if b != null:
			lab._paint_btn(b, m.lenkung == e[0])
	for k in ["fels", "gras", "kies", "schnee", "schlamm"]:
		var b2: Button = lab._w.get("hang_boden_" + k)
		if b2 != null:
			lab._paint_btn(b2, lab.hang_boden == k)
	for e in ORTE:
		var b3: Button = lab._w.get("ort_" + e[0])
		if b3 != null:
			lab._paint_btn(b3, lab.fz_ort == "fz_" + e[0])
	for i in WG.KUPPLUNGEN.size():
		lab._paint_btn(w["kup_%d" % i], int(roundf(float(m.p["kupplung"]))) == i)
	for i in WER.size():
		lab._paint_btn(w["wer_%d" % i], int(roundf(float(m.p["zieher"]))) == i)
	(w["wer_info"] as Label).visible = float(m.p["zieher"]) >= 0.5
	(w["wer_info"] as Label).text = T.t("Robi geht mit dem Wagen höchstens %s m/s, rückwärts %s m/s, in engen Kurven, an Rampen und mit viel Zug langsamer. Er zieht höchstens rund %d N. Wird es zu schwer, bleibt er stehen.") % [
			str(ZIEHER.V_VOR), str(ZIEHER.V_ZURUECK), int(ZIEHER.ZUG_MAX)]
	lab.set_text(w["los"], T.t("Loslassen / Sturz") if m.angekuppelt else T.t("Wieder ankuppeln"))
	(w["fest"] as CheckButton).set_pressed_no_signal(m.feststell)
	(w["deckel"] as CheckButton).set_pressed_no_signal(m.deckel_offen)
	(w["deckel"] as CheckButton).disabled = not m.deckel_frei()
	(w["deckel_hinweis"] as Label).visible = not m.deckel_frei()
	(w["deckel_hinweis"] as Label).text = T.t("Auf dem Deckel liegt Gepäck: zum Öffnen höchstens 35 kg laden.")
	var ak: Dictionary = lab._w.get("form_akku_stand", {})       # the slider follows the battery (not while it is dragged)
	if not ak.is_empty() and not Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT):
		(ak["sl"] as HSlider).set_value_no_signal(m.soc)
		(ak["val"] as Label).text = "%.0f %%" % m.soc
	if lab._sichtbar("gang_info"):
		(lab._w["gang_info"] as Label).text = _bewegt()
	if (w["sp_info"] as Control).is_visible_in_tree():
		(w["sp_info"] as Label).text = T.t("Schwerpunkt %.0f cm über dem Boden, %.0f cm vor der Achse") % [(m.com_lokal.y + m.h_mitte) * 100.0,
				(m.com_lokal.x - float(m._rad_x()[0])) * 100.0]
	if (w["form_info"] as Control).is_visible_in_tree():
		(w["form_info"] as Label).text = T.t("Wagen leer %.0f kg, mit Gepäck %.0f kg · in der Ebene %.1f kg an der Deichsel") % [
				m.total_mass - float(m.bp["last"]), m.total_mass, m.stuetzlast_eben() / m._g()]
	var fe: Label = w.get("feder_info")
	if fe != null and fe.is_visible_in_tree():
		fe.text = T.t("Einfederung jetzt: %s (Federweg %.0f mm)") % ["%.0f / %.0f mm" % [float(m.raeder[0]["comp"]) * 1000.0, float(m.raeder[1]["comp"]) * 1000.0],
				float(m.p["federweg"]) * 1000.0]
	if lab._sichtbar("fz_werte"):
		(w["deichsel"] as Label).text = _deichsel_text() + "\n" + T.t("Motoren %.0f N · Scheibenbremsen %.0f N am Boden") % [m.motorkraft, m.scheibenkraft]
		var kl: Label = lab._w["fz_kipp"]
		kl.text = _warnung() + T.t("Kipp-Reserve %.0f°") % m.kipp_winkel
		kl.add_theme_color_override("font_color", UI.RED if (m.kipp_warnung or m.gekippt) else UI.GRN)
		(lab._w["fz_werte"] as Label).text = T.t("Tempo %.2f m/s (%.1f km/h) · Schlupf %.0f %%") % [_null(m.tempo, 0.01), absf(m.tempo) * 3.6, m.schlupf_mittel() * 100.0] + "\n" \
				+ T.t("Neigung: nicken %.1f° · rollen %.1f°") % [_null(m.neigung.x, 0.1), _null(m.neigung.y, 0.1)]
		var rows: Array = lab._w.get("fz_raeder", [])
		var st: float = m.static_last()
		for i in mini(rows.size(), m.raeder.size()):
			var rad: Dictionary = m.raeder[i]
			var pb: ProgressBar = rows[i][0]
			pb.value = float(rad["fn"]) / maxf(st, 1.0)
			pb.modulate = lab.anz.schlupf_farbe(float(rad["schlupf"]))
			(rows[i][1] as Label).text = ("%.0f N · %.0f %% · %s" % [float(rad["fn"]), absf(float(rad["schlupf"])) * 100.0,
					T.t(str(FM.BODEN.get(str(rad["boden"]), {"name": "–"})["name"]))]) if bool(rad["kontakt"]) else T.t("in der Luft")
	if (w["akku"] as Control).is_visible_in_tree():
		(w["akku"] as Label).text = _akku_kurz() + "\n" + T.t("Verbraucht %.2f Wh · zurückgewonnen %.2f Wh") % [m.e_raus, m.e_rein] + "\n" \
				+ T.t("Weg %.0f m · hinauf %.1f m · hinunter %.1f m") % [m.strecke, m.hm_hoch, m.hm_runter]
		var h: Dictionary = m.hochrechnung()
		(w["prognose"] as Label).text = T.t("Hochrechnung 1000 Höhenmeter (Steigung 20 %%, Gras): hinauf %.0f Wh, hinunter kommen %.0f Wh zurück.") % [
				h["hinauf_wh"], maxf(0.0, h["zurueck_wh"])] + "\n" + T.t("Ein voller Akku (%.0f Wh) reicht für etwa %.0f Höhenmeter.") % [float(m.bp["akku_wh"]), h["reicht_hm"]]
	var pi: Label = lab._w.get("phys_info")
	if pi != null and pi.is_visible_in_tree():
		pi.text = T.t("Masse %.1f kg · Schwerpunkt %.0f cm über dem Boden · Strom ca. %.1f A") % [m.total_mass, (m.com_lokal.y + m.h_mitte) * 100.0, m.total_current]
