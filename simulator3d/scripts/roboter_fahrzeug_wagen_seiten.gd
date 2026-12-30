extends "res://scripts/roboter_fahrzeug_seiten.gd"
## Roboter-Labor: das Bedienfeld des Wanderwagens (Besitzer 22.12.2026, Schritt 1) - gleiche fünf Reiter und aufklappbare Gruppen
## wie Quad und Mover, die Bauteile und die Gruppen Steuerung, Gelände, Physik, Ansicht und Anzeigen von dort.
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
const GRUPPEN_W := [["kraft", "Grösse und Power-Mode", "fahren"], ["fz_hilfe", "Hilfe-Stufe", "fahren"], ["fz_fahren", "Gehen", "fahren"], ["steuerung", "Steuerung", "fahren"],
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
	"Akku: die Verluste in Motor, Regler, Akku und Elektronik sind mitgerechnet. Die Hochrechnung zeigt, für wie viele Höhenmeter ein voller Akku reicht.",
]


func bauen(l) -> void:
	lab = l
	w = {}
	lab.model.robi_erlaubt = true                       # (only in the lab: in the cave and in the valley the figure pulls)
	for g in GRUPPEN_W:
		lab.gruppe(g[0], g[1], g[2])
	lab._page_kraft(lab.gruppe("kraft"))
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


# ---- auffrischen ---------------------------------------------------------------------------------------------------------------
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


func _deichsel_text() -> String:
	var m = lab.model
	var ro := robi_text()
	if ro != "" and not m.angekuppelt:
		return ro + " · " + T.t("Losgelassen – Motoren aus, die Bremsen halten")
	if not m.angekuppelt:
		return T.t("Losgelassen – Motoren aus, die Bremsen halten")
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


func status_zeilen() -> Array:
	var m = lab.model
	return [T.t("Roboter-Labor") + " · " + (T.t("Physik angehalten") if lab.paused else T.t("Physik läuft")) + (" · " + T.t("Rumpf festgehalten") if m.hold else "")
			+ (" · " + T.t("Feststellbremse") if m.feststell else ""), _deichsel_text(), _akku_kurz() + " · " + T.t("Neigung %.0f°") % m.neigung.x,
			_warnung() + T.t("Kipp-Reserve %.0f°") % m.kipp_winkel + " · " + lab._move_text()]


func auffrischen() -> void:
	var m = lab.model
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
		(lab._w["gang_info"] as Label).text = lab._move_text()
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
		(lab._w["fz_werte"] as Label).text = T.t("Tempo %.2f m/s (%.1f km/h) · Schlupf %.0f %%") % [m.tempo, absf(m.tempo) * 3.6, m.schlupf_mittel() * 100.0] + "\n" \
				+ T.t("Neigung: nicken %.1f° · rollen %.1f°") % [m.neigung.x, m.neigung.y]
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
