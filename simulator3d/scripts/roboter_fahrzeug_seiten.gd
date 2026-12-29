extends RefCounted
## Roboter-Labor: das Bedienfeld der Fahrzeuge (Quad, Mover; Besitzer 21.12.2026 Nr. 46). Gleiche Reiter und aufklappbare
## Gruppen wie bei den Laufrobotern (Regel 10: gleiche Menüstruktur), mit den Bauteilen des Labors (_slider, _toggle, _button).
##   Fahren:  Lenkung (Panzer / Auto / Allrad) · Fahren (Richtungen, Stopp, Ziel per Klick) · Steuerung (Leiste, Belegung)
##   Haltung: Schwerpunkt (höher / tiefer, vor / zurück)
##   Bauen:   Grösse und Massen (Rad, Spur, Radstand, Federweg, Mast, Massen) · Federn und Dämpfer (alle oder je Rad) ·
##            Motoren und Bremsen (Drehmoment, Leistung, Bremse, Höchsttempo, Lenkwinkel, Allradantrieb)
##   Welt:    Gelände (hinstellen auf Fels / Schlamm / Schnee / Gras / Kies / Hang / quer am Hang, Steigung, Untergrund) ·
##            Physik (Schwerkraft, Reifenhaftung, anhalten, festhalten) · Ansicht (wie bisher)
##   Messen:  Fahrdaten (Tempo, Schlupf, Neigung, Kipp-Reserve, Leistung, Last je Rad) · Anzeigen (Balken, Schwerpunkt)

const UI = preload("res://scripts/ui_style.gd")
const T = preload("res://scripts/i18n.gd")
const FM = preload("res://scripts/roboter_fahrzeug_modell.gd")
const FG = preload("res://scripts/roboter_fahrzeug_gelaende.gd")
const GRUPPEN := [["kraft", "Grösse und Power-Mode", "fahren"], ["fz_lenkung", "Lenkung", "fahren"], ["fz_fahren", "Fahren", "fahren"], ["steuerung", "Steuerung", "fahren"],
		["fz_schwerpunkt", "Schwerpunkt", "haltung"],
		["fz_form", "Grösse und Massen", "bauen"], ["fz_federn", "Federn und Dämpfer", "bauen"], ["fz_antrieb", "Motoren und Bremsen", "bauen"],
		["fz_gelaende", "Gelände", "welt"], ["physik", "Physik", "welt"], ["ansicht", "Ansicht", "welt"],
		["fz_anzeige", "Fahrdaten", "messen"], ["anzeigen", "Anzeigen", "messen"]]
const LENK_TEXT := {"panzer": "Räder links und rechts verschieden schnell – dreht auch an Ort",
		"auto": "Die Vorderräder lenken (wie ein Auto) – Kurven nur beim Fahren",
		"allrad": "Alle Räder lenken: enge Kurven, an Ort drehen und seitwärts (A / D)"}
const ORTE := [["fels", "Fels"], ["schlamm", "Schlamm"], ["schnee", "Schnee"], ["gras", "Gras"], ["kies", "Kies"], ["hang", "Hang (unten)"],
		["hang_quer", "Quer am Hang"]]

# Anleitung der Fahrzeuge (Gruppe «Fahren», eingeklappt) - jede Zeile ein Text in 5 Sprachen
const ANLEITUNG := [
	"Quad: 4 Räder, jedes einzeln gefedert. Mover: 6 Räder an Wippen (wie ein Mars-Rover), er steigt über höhere Stufen. Beide tragen den MoveEye-Kopf auf dem Mast.",
	"Lenkung: Panzerlenkung dreht an Ort; «wie ein Auto» lenkt mit den Vorderrädern (der Regler «Lenkwinkel» gilt für die Mitte der Achse, das kurveninnere Rad schlägt mehr ein); Allradlenkung fährt auch seitwärts.",
	"Controller: linker Stick lenkt (bei Allradlenkung fährt er seitwärts), rechter Stick dreht / lenkt immer. R2 (RT) = Gas, L2 (LT) = Bremse und aus dem Stand rückwärts, beide stufenlos. Steuerkreuz hoch / runter = Tempo-Stufe, R1 / L1 (RB / LB) = Lenkart.",
	"In der geheimen Höhle und draussen im Bergtal lenkt der Stick bei jeder Lenkart, R2 (RT) und L2 (LT) gelten auch dort. Das Steuerkreuz bleibt dort bei Lampe, Nacht, Rucksack und Ort; Modell und Lenkart wählt man vor dem Losfahren.",
	"Antrieb: Allrad oder nur Heck (2WD, wie ein Modellauto). Die Schlupfregelung vergleicht nur Raddrehzahl und Tempo – den Boden kennt sie nicht.",
	"Gelände: Fels mit Stufen 10 und 20 cm, Schlamm, Schnee, Gras, Kies und ein Hang von 5 bis 45°. Jeder Boden hat seine eigene Haftung, seinen Rollwiderstand und sein Einsinken.",
	"Am Hang: ohne Fahrbefehl hält die Bremse. Das Fahrzeug steht, solange die Haftung reicht (Fels bis etwa 42°, Gras 37°, Schnee 19°) – darüber rutscht es.",
	"Messen: Die Kipp-Reserve sagt, wie viele Grad bis zum Kippen über die nächste Radkante fehlen (Warnung unter 10°). Dazu Last und Schlupf je Rad, Leistung und Strom – ein Motor, der am Hang hält, zieht Strom.",
	"Bauen: Grösse, Massen, Federn, Dämpfer, Motoren und Bremsen über Regler. Beim Hinstellen federt das Fahrzeug gleich richtig ein – mit weicher Feder sitzt es tiefer.",
]

var lab
var w := {}


func bauen(l) -> void:
	lab = l
	w = {}
	for g in GRUPPEN:
		lab.gruppe(g[0], g[1], g[2])
	lab._page_kraft(lab.gruppe("kraft"))
	_lenkung(lab.gruppe("fz_lenkung"))
	_fahren(lab.gruppe("fz_fahren"))
	_steuerung(lab.gruppe("steuerung"))
	_schwerpunkt(lab.gruppe("fz_schwerpunkt"))
	_form(lab.gruppe("fz_form"))
	_federn(lab.gruppe("fz_federn"))
	_antrieb(lab.gruppe("fz_antrieb"))
	_gelaende(lab.gruppe("fz_gelaende"))
	_physik(lab.gruppe("physik"))
	lab._page_ansicht(lab.gruppe("ansicht"))
	_anzeige(lab.gruppe("fz_anzeige"))
	_anzeigen(lab.gruppe("anzeigen"))


func _regler(pg: Control, f: Array) -> void:
	var key: String = f[0]
	var g: Array = lab.model.grenzen()[key]
	var d: Dictionary = lab._slider(pg, T.t(f[1]), g[0], g[1], f[3], float(lab.model.p[key]), f[2], func(x: float): lab.set_shape(key, x))
	lab._w["form_" + key] = d


func _lenkung(pg: VBoxContainer) -> void:
	pg.add_child(UI.small(T.t("Wie das Fahrzeug lenkt – jederzeit umschalten (auch mit «Nächste Gangart» der Steuerung).")))
	for e in FM.LENKARTEN:
		var id: String = e[0]
		var b: Button = lab._button(pg, T.t(e[1]), func(): lab.set_lenkung(id))
		b.alignment = HORIZONTAL_ALIGNMENT_LEFT
		lab._w["gang_" + id] = b
		pg.add_child(UI.small(T.t(LENK_TEXT[id])))


func _fahren(pg: VBoxContainer) -> void:
	pg.add_child(UI.small(T.t("W / S vor / zurück · A / D oder Q / E lenken (Allradlenkung: A / D seitwärts) · Leertaste Stopp. Klick in die Welt = dorthin fahren.")))
	var gr := GridContainer.new()
	gr.columns = 3
	gr.add_theme_constant_override("h_separation", 4)
	gr.add_theme_constant_override("v_separation", 4)
	pg.add_child(gr)
	for e in [["Kurve links", Vector3(0, 1, 1), "pfeil315"], ["Vorwärts", Vector3(0, 1, 0), "pfeil0"], ["Kurve rechts", Vector3(0, 1, -1), "pfeil45"],
			["Seitwärts links", Vector3(1, 0, 0), "pfeil270"], ["Stopp", Vector3.ZERO, "stopp"], ["Seitwärts rechts", Vector3(-1, 0, 0), "pfeil90"],
			["An Ort drehen links", Vector3(0, 0, 1), "dreh_l"], ["Rückwärts", Vector3(0, -1, 0), "pfeil180"], ["An Ort drehen rechts", Vector3(0, 0, -1), "dreh_r"]]:
		var c: Vector3 = e[1]
		var b: Button = lab._button(gr, T.t(e[0]), func(): lab.drive_dir(c))
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.clip_text = true
	lab._button(pg, T.t("Neu hinstellen (R)"), func(): lab.reset())
	var gi := UI.small("", UI.TXT)
	pg.add_child(gi)
	lab._w["gang_info"] = gi
	# the manual of the vehicles, where one drives (Regel 10: Anleitung ergänzen; 5 Sprachen über T.t)
	var an := UI.sub_fold(pg, T.t("Anleitung: Fahrzeuge (Quad, Mover)"), false)
	for zeile in ANLEITUNG:
		var al := UI.small("· " + T.t(zeile), UI.TXT)
		al.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		an.add_child(al)
	w["anleitung"] = an


func _steuerung(pg: VBoxContainer) -> void:
	if lab.steu == null:
		return
	lab._w["t_leiste"] = lab._toggle(pg, T.t("Untere Leiste mit Steuerung ein / aus"), lab.steu.leiste, func(on: bool): lab.steu.set_leiste(on))
	var bl: Button = lab._button(pg, T.t("Belegung …"), func(): lab.steu.open_map(), false, "belegung")
	bl.tooltip_text = T.t("Tasten und Controller frei belegen, Profile")


func _schwerpunkt(pg: VBoxContainer) -> void:
	pg.add_child(UI.small(T.t("Der Schwerpunkt kommt aus Rumpf, Kopf mit Mast und Rädern; hier zusätzlich verschieben (z. B. Ladung oben). Höher = kippt früher.")))
	for f in FM.SCHWER_F:
		_regler(pg, f)
	var l := UI.small("", UI.TXT)
	pg.add_child(l)
	w["sp_info"] = l


func _form(pg: VBoxContainer) -> void:
	pg.add_child(UI.small(T.t("Nach einer Änderung baut das Labor das Fahrzeug neu auf (am gleichen Startplatz).")))
	for f in FM.FORM_F:
		_regler(pg, f)
	var l := UI.small("", UI.TXT)
	pg.add_child(l)
	w["form_info"] = l


func _federn(pg: VBoxContainer) -> void:
	pg.add_child(UI.small(T.t("Feder (N/mm) und Dämpfer (N·s/m) – für alle Räder gleich oder je Rad einzeln. Weicher = mehr Einfederung im Stand.")))
	_regler(pg, ["feder", "Feder (alle Räder)", "N/mm", 0.05])
	_regler(pg, ["daempfer", "Dämpfer (alle Räder)", "N·s/m", 1.0])
	var b := UI.sub_fold(pg, T.t("Je Rad einzeln"), false)
	w["je_rad"] = b
	_je_rad_fuellen()
	var l := UI.small("", UI.TXT)
	pg.add_child(l)
	w["feder_info"] = l


func _je_rad_fuellen() -> void:
	var b: Control = w.get("je_rad")
	if b == null:
		return
	for c in b.get_children():
		b.remove_child(c)
		c.queue_free()
	var m = lab.model
	var namen: Array = m.rad_namen()
	for i in namen.size():
		var nm := T.t(str(FM.SEITEN[namen[i]]))
		var gf: Array = lab.model.grenzen()["feder"]
		var gd: Array = lab.model.grenzen()["daempfer"]
		lab._w["form_feder_%d" % i] = lab._slider(b, nm + " · " + T.t("Feder"), gf[0], gf[1], 0.05, float(m.p["feder_rad"][i]), "N/mm",
				func(x: float): lab.set_shape("feder_%d" % i, x))
		lab._w["form_daempfer_%d" % i] = lab._slider(b, nm + " · " + T.t("Dämpfer"), gd[0], gd[1], 1.0, float(m.p["daempfer_rad"][i]), "N·s/m",
				func(x: float): lab.set_shape("daempfer_%d" % i, x))


func je_rad_nachziehen() -> void:
	"""after «alle Räder»: the single sliders show the new values"""
	var m = lab.model
	for i in m.rad_zahl():
		for k in ["feder", "daempfer"]:
			var d: Dictionary = lab._w.get("form_%s_%d" % [k, i], {})
			if not d.is_empty():
				var v := float(m.p[k + "_rad"][i])
				(d["sl"] as HSlider).set_value_no_signal(v)
				(d["val"] as Label).text = (d["fmt"] as Callable).call(v).strip_edges()


func _antrieb(pg: VBoxContainer) -> void:
	pg.add_child(UI.small(T.t("Je Rad ein Motor (Nabenmotor). Mehr Moment als die Haftung trägt = das Rad dreht durch.")))
	for f in FM.ANTRIEB_F:
		_regler(pg, f)
	# Antrieb wählbar (Besitzer 21.12.2026 23:33: «wie bei einem Modellauto … zwei oder vier WD»)
	pg.add_child(UI.small(T.t("Antrieb")))
	var ab := HBoxContainer.new()
	ab.add_theme_constant_override("separation", 4)
	pg.add_child(ab)
	var b2: Button = lab._button(ab, T.t("Heck (2WD)") if lab.model.art != "mover" else T.t("Ohne Vorderräder (4 von 6)"), func(): lab.set_shape("allrad", 0.0))
	var b4: Button = lab._button(ab, T.t("Allrad (4WD)") if lab.model.art != "mover" else T.t("Allrad (alle 6)"), func(): lab.set_shape("allrad", 1.0))
	b2.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	b4.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	lab._w["antrieb_2"] = b2
	lab._w["antrieb_4"] = b4
	# Panzerlenkung lenkt über die Drehzahl links / rechts und braucht dazu alle Räder: «Heck (2WD)» ist dort gesperrt
	var ah := UI.small(T.t("Panzerlenkung treibt immer alle Räder an – «Heck (2WD)» gilt bei «wie ein Auto» und bei der Allradlenkung."), UI.TXT)
	ah.visible = false
	pg.add_child(ah)
	w["antrieb_hinweis"] = ah
	var mb: Button = lab._button(pg, T.t("Wie ein Modellauto: vorne lenken, hinten Gas"), func():
		lab.set_lenkung("auto")
		lab.set_shape("allrad", 0.0))
	mb.tooltip_text = T.t("Lenkung «wie ein Auto» und Heckantrieb (2WD) in einem Schritt")
	pg.add_child(UI.small(T.t("Mit Heckantrieb ziehen nur die hinteren Räder: im Schlamm und am Hang kommt es weniger weit als mit Allrad.")))
	lab._w["t_asr"] = lab._toggle(pg, T.t("Schlupfregelung (Räder drehen nicht durch)"), float(lab.model.p.get("asr", 1.0)) >= 0.5,
			func(on: bool): lab.set_shape("asr", 1.0 if on else 0.0))
	pg.add_child(UI.small(T.t("Aus: volles Moment – auf Schlamm, Schnee und am steilen Hang drehen die Räder durch.")))


func _gelaende(pg: VBoxContainer) -> void:
	pg.add_child(UI.small(T.t("Bahnen mit Fels (Stufen 10 / 20 cm, Brocken), Schlamm, Schnee, Gras, Kies und einem Hang. Hinstellen = an den Anfang der Bahn.")))
	var gr := GridContainer.new()
	gr.columns = 2
	gr.add_theme_constant_override("h_separation", 4)
	gr.add_theme_constant_override("v_separation", 4)
	pg.add_child(gr)
	for e in ORTE:
		var id: String = e[0]
		var b: Button = lab._button(gr, T.t(e[1]), func(): lab.fz_hinstellen(id))
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		lab._w["ort_" + id] = b
	var d: Dictionary = lab._slider(pg, T.t("Steigung des Hangs"), 5.0, 45.0, 1.0, float(lab.hang_grad), "°", func(x: float): lab.set_hang(x, lab.hang_boden))
	lab._w["hang_grad"] = d
	pg.add_child(UI.small(T.t("Untergrund des Hangs")))
	var hb := HFlowContainer.new()
	hb.add_theme_constant_override("h_separation", 4)
	hb.add_theme_constant_override("v_separation", 4)
	pg.add_child(hb)
	for k in ["fels", "gras", "kies", "schnee", "schlamm"]:
		var bk: String = k
		var b2: Button = lab._button(hb, T.t(str(FM.BODEN[k]["name"])), func(): lab.set_hang(lab.hang_grad, bk))
		lab._w["hang_boden_" + k] = b2


func _physik(pg: VBoxContainer) -> void:
	pg.add_child(UI.small(T.t("Masse, Schwerpunkt und Trägheit aus den Teilen; Haftung und Rollwiderstand je Boden. Mehr Haftung = Reifen mit Profil.")))
	lab._slider(pg, T.t("Schwerkraft"), 0.0, 20.0, 0.1, lab.gravity, "m/s²", lab.set_gravity)
	_regler(pg, ["haftung", "Reifenhaftung (Profil)", "×", 0.05])
	lab._w["t_pause"] = lab._toggle(pg, T.t("Physik anhalten (P)"), lab.paused, lab.set_paused)
	lab._w["t_hold"] = lab._toggle(pg, T.t("Festhalten: Rumpf in der Luft (F)"), false, lab.set_hold)
	var l := UI.small("", UI.TXT)
	pg.add_child(l)
	lab._w["phys_info"] = l


func _anzeige(pg: VBoxContainer) -> void:
	var kl := Label.new()
	kl.add_theme_font_size_override("font_size", 14)
	pg.add_child(kl)
	lab._w["fz_kipp"] = kl
	var tl := UI.small("", UI.TXT)
	pg.add_child(tl)
	lab._w["fz_werte"] = tl
	var gr := GridContainer.new()
	gr.columns = 3
	gr.add_theme_constant_override("h_separation", 6)
	pg.add_child(gr)
	var rows := []
	for rk in lab.model.rad_namen():
		var nm := Label.new()
		nm.text = T.t(str(FM.SEITEN[rk]))
		nm.add_theme_font_size_override("font_size", 12)
		nm.custom_minimum_size = Vector2(96, 0)
		gr.add_child(nm)
		var pb := ProgressBar.new()
		pb.min_value = 0.0
		pb.max_value = 2.5
		pb.show_percentage = false
		pb.custom_minimum_size = Vector2(90, 12)
		pb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		pb.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		gr.add_child(pb)
		var sl := Label.new()
		sl.add_theme_font_size_override("font_size", 12)
		sl.custom_minimum_size = Vector2(120, 0)
		gr.add_child(sl)
		rows.append([pb, sl])
	lab._w["fz_raeder"] = rows
	pg.add_child(UI.small(T.t("Balken = Last je Rad (1 × = Last im Stand auf ebenem Boden); Schlupf: grün bis 10 %, orange bis 40 %, rot = dreht durch / rutscht.")))


func _anzeigen(pg: VBoxContainer) -> void:
	lab._toggle(pg, T.t("Last je Rad als Balken (Farbe = Schlupf)"), lab.anz.show_load, func(on: bool): lab.anz.show_load = on)
	lab._toggle(pg, T.t("Schwerpunkt und Stützfläche"), lab.anz.show_support, func(on: bool): lab.anz.show_support = on)


func status_zeilen() -> Array:
	"""eigene Zeilen im Info-Feld oben links (leer = die üblichen, roboter_labor.gd _refresh_fz)"""
	return []


# ---- auffrischen (5 × pro Sekunde, nur was sichtbar ist) -----------------------------------------------------------------
func auffrischen() -> void:
	var m = lab.model
	for e in FM.LENKARTEN:
		var b: Button = lab._w.get("gang_" + e[0])
		if b != null:
			lab._paint_btn(b, m.lenkung == e[0])
	var panzer: bool = m.lenkung == "panzer"
	var a4: bool = float(m.p["allrad"]) >= 0.5 or panzer
	for e in [["antrieb_2", not a4], ["antrieb_4", a4]]:
		var ba: Button = lab._w.get(e[0])
		if ba != null:
			lab._paint_btn(ba, bool(e[1]))
	var b2w: Button = lab._w.get("antrieb_2")
	if b2w != null:
		b2w.disabled = panzer
	var ahw: Label = w.get("antrieb_hinweis")
	if ahw != null:
		ahw.visible = panzer
	for k in ["fels", "gras", "kies", "schnee", "schlamm"]:
		var b2: Button = lab._w.get("hang_boden_" + k)
		if b2 != null:
			lab._paint_btn(b2, lab.hang_boden == k)
	for e in ORTE:
		var b3: Button = lab._w.get("ort_" + e[0])
		if b3 != null:
			lab._paint_btn(b3, lab.fz_ort == "fz_" + e[0])
	if lab._sichtbar("gang_info"):
		(lab._w["gang_info"] as Label).text = lab._move_text()
	var si: Label = w.get("sp_info")
	if si != null and si.is_visible_in_tree():
		var I: Vector3 = m.traegheit()
		si.text = T.t("Schwerpunkt %.0f cm über dem Boden, %.0f cm vor der Mitte · Trägheit %.2f / %.2f / %.2f kg·m² (rollen / gieren / nicken)") % [
				(m.com_lokal.y + m.h_mitte) * 100.0, m.com_lokal.x * 100.0, I.x, I.y, I.z]
	var fi: Label = w.get("form_info")
	if fi != null and fi.is_visible_in_tree():
		var rm: Vector3 = m.rumpf_mass()
		fi.text = T.t("Masse %.1f kg · Rumpf %.2f × %.2f m · Bodenfreiheit %.0f cm · %d Antriebe") % [m.total_mass, rm.x, rm.z, m.bodenfreiheit() * 100.0, m.actuator_count()]
	var fe: Label = w.get("feder_info")
	if fe != null and fe.is_visible_in_tree():
		var parts := []
		for rad in m.raeder:
			parts.append("%s %.0f mm" % [str(rad["key"]).to_upper(), float(rad["comp"]) * 1000.0])
		fe.text = T.t("Einfederung jetzt: %s (Federweg %.0f mm)") % [", ".join(parts), float(m.p["federweg"]) * 1000.0]
	if lab._sichtbar("fz_werte"):
		var kl: Label = lab._w["fz_kipp"]
		kl.text = (T.t("ÜBERSCHLAGEN") if m.gekippt else ((T.t("KIPPGEFAHR") + " – ") if m.kipp_warnung else "") + T.t("Kipp-Reserve %.0f°") % m.kipp_winkel)
		kl.add_theme_color_override("font_color", UI.RED if (m.kipp_warnung or m.gekippt) else UI.GRN)
		(lab._w["fz_werte"] as Label).text = T.t("Tempo %.2f m/s (%.1f km/h) · Schlupf %.0f %%") % [m.tempo, absf(m.tempo) * 3.6, m.schlupf_mittel() * 100.0] + "\n" \
				+ T.t("Neigung: nicken %.1f° · rollen %.1f°") % [m.neigung.x, m.neigung.y] + "\n" \
				+ T.t("Leistung %.0f W · Strom ca. %.1f A · %d Räder am Boden") % [m.leistung_jetzt, m.total_current, m.kontakte]
		var rows: Array = lab._w.get("fz_raeder", [])
		var st: float = m.static_last()
		for i in mini(rows.size(), m.raeder.size()):
			var rad: Dictionary = m.raeder[i]
			var pb: ProgressBar = rows[i][0]
			pb.value = float(rad["fn"]) / maxf(st, 1.0)
			pb.modulate = lab.anz.schlupf_farbe(float(rad["schlupf"]))
			(rows[i][1] as Label).text = ("%.0f N · %.0f %% · %s" % [float(rad["fn"]), absf(float(rad["schlupf"])) * 100.0,
					T.t(str(FM.BODEN.get(str(rad["boden"]), {"name": "–"})["name"]))]) if bool(rad["kontakt"]) else T.t("in der Luft")
	var pi: Label = lab._w.get("phys_info")
	if pi != null and pi.is_visible_in_tree():
		pi.text = T.t("Masse %.1f kg · Schwerpunkt %.0f cm über dem Boden · Strom ca. %.1f A") % [m.total_mass, (m.com_lokal.y + m.h_mitte) * 100.0, m.total_current]
