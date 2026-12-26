extends Node
## Bergtal · «Das Hospiz» – Spielweise wie im ersten Spiel «Die Karte des Grossvaters» (Besitzer 29.11.2026, 13:24).
## Die Geschichte, die Nächte, die Rätsel und die Stimmung bleiben die von bergtal_horror.gd / horror_raetsel.gd; dieses
## Skript (ein Kind von bergtal_horror.gd, «spiel») legt nur den Spielrahmen darüber:
##   * Schlanker Bildschirm wie kit_abenteuer.gd (_layers_aus): beim Start der ersten Nacht EINMAL alles ausblenden, was man
##     zum Spielen nicht braucht (Bedienfeld, Fenster, Kamerabilder, Leisten …), beim Beenden genau so wieder zeigen.
##     Es bleiben: das Spiel-HUD des Hospizes (Titel, die zwei Bilder von MoveEye, Untertitel, Karten), «Erkunden» mit dem
##     grünen Stick und die Leiste dieses Skripts. Was man während der Nacht SELBST öffnet (F2, «Fenster»), bleibt offen –
##     nichts wird laufend wieder versteckt (nicht die Falle von erkunden_ruhe.gd vor dem Fix «Flackern»).
##     «Fenster» = alles zurück / wieder schlank. Beim Gehen zu Fuss übernimmt der ruhige Bildschirm von «Frei erkunden»
##     (erkunden_ruhe.gd); das Hospiz-HUD steht dort in der Gruppe «ruhe_bleibt».
##   * Zu Fuss mit Maggie: «Erkunden» = «Frei erkunden» (explore.frei_erkunden) vor dem Zelt, mit Stirnlampe. Maggie kommt
##     mit (Schalter auf der Startkarte, ab Werk an; nur solange das Hospiz läuft, main.ex_maggie danach wie vorher).
##     Person ⇄ Maggie: dieselbe Lösung wie «Frei erkunden» und die Kapitel des ersten Spiels (erkunden_hund.gd mit der Belegung
##     von erkunden_tasten.gd: Standard H, Controller L3, Knopf in der Hund-Leiste); der andere folgt. Keine zweite Umsetzung.
##     Maggie löst im Hospiz keinen Alarm aus (Besitzer 29.11.2026, 17:39): für die Kamera und das Wärmebild von MoveEye
##     unsichtbar (nur die Ebene der Hilfsmarken, wie «MoveEye sieht die Figur: aus»), kein Schatten, MoveEye hört ihr Bellen nicht.
##   * Der Helfer Blinki wie im ersten Spiel: gestaffelte Hilfe, wenn man in einem Rätsel nicht weiterkommt (nach einer Weile
##     ein Tipp, später der Hinweis auf «Hinweis» = Lösung), einmal zu Beginn, was man tun kann. Ruhig, ohne Schreck.
##   * Wie im ersten Spiel: Nacht wählen (schon erreichte Nächte), Abzeichen (pro Spielstand, auf der Schlusskarte), Pause-Knopf
##     auch für Handy / iPad. Stimmen: keine (das Hospiz hat keine vorgesprochenen Texte; die Untertitel bleiben).
##   * Kinder-Modus: das Hospiz bleibt dort gesperrt (may_play, H1); wird der Kinder-Modus während einer Nacht eingeschaltet,
##     endet das Hospiz sofort.
## Steuerbefehl {"action": "horror", "do": "spiel", "zu_fuss": bool, "fenster": bool, "maggie_mit": bool, "maggie": bool,
##   "hilfe_t": Sekunden (Test: so tun, als stecke man so lange fest)} – Zustand unter info() / «spiel».

const T = preload("res://scripts/i18n.gd")
const UI = preload("res://scripts/ui_style.gd")

const BLINKI_FARBE := Color(0.55, 0.9, 1.0)           # wie «blinki» in kit_k*_daten.gd SPRECHER
# gestaffelte Hilfe pro Lage: [[Sekunden ohne Fortschritt, Text], …]
const HILFE := {
	"k1": [[35.0, "Drück «Suchen gehen» – dann mit «Erkunden» zu Fuss zum warmen Fleck."]],
	"k1_suche": [[40.0, "Der warme Fleck war im Wärmebild vor dem Zelteingang. Geh mit «Erkunden» ein paar Schritte hin."],
			[85.0, "Immer noch nichts? «Hinweis» zeigt einen schwachen Lichtpunkt an der Stelle."],
			[150.0, "Drück nochmals «Hinweis», dann findest du ihn sicher."]],
	"k2": [[45.0, "Öffne «Aufnahmen»: die Ziffern stehen warm an der Hüttenwand – nur im Wärmebild zu sehen."],
			[95.0, "Kommst du nicht weiter? «Hinweis» gibt zuerst einen Tipp, dann die Lösung."]],
	"k3": [[45.0, "Die Uhrzeit steht oben links auf der Aufnahme «Die Glocke, ganz nah» aus der zweiten Nacht."],
			[95.0, "Kommst du nicht weiter? «Hinweis» gibt zuerst einen Tipp, dann die Lösung."]]}
const ABZEICHEN := {
	"schluessel": "Den Hüttenschlüssel gefunden",
	"ohne_hilfe": "Ein Rätsel ohne Hinweis gelöst",
	"zu_fuss": "Nachts mit der Stirnlampe unterwegs",
	"maggie": "Maggie gesteuert",
	"drei_naechte": "Alle drei Nächte überstanden"}

var h                                 # bergtal_horror.gd
var main:                             # = bergtal_horror.main (set after this node exists)
	get:
		return h.main if h != null else null
var maggie_mit := true                # «Maggie kommt mit» (Startkarte), gemerkt in user://bergtal_horror.json «spiel_maggie»
var schlank := false                  # der Bildschirm ist schlank (was ausgeblendet ist: _weg)
var fenster_zeigen := false           # «Fenster»: alles wieder da (bis nochmals gedrückt)
var _weg := {}                        # instance id -> [WeakRef, sichtbar vorher]
var _panel_vorher := true
var _zu_fuss := false                 # «Erkunden» von hier aus gestartet
var _fuss_t := -100.0                 # zuletzt zu Fuss gesehen (Esc beendet erst das Gehen, nicht gleich auch die Pause)
var _ex_maggie_vorher = null
var _ex_blinki_vorher = null
# Hilfe
var _lage := ""
var _lage_t0 := 0.0
var _stufe := 0
var _tries_vorher := -1
var _test_t := 0.0                    # Steuerbefehl «hilfe_t»: so viele Sekunden mehr
var _begruesst := false
var hilfe_log: Array = []             # was Blinki gesagt hat (Tests)
var _hinweise_raetsel := {}           # k -> Anzahl Hinweise in diesem Rätsel
# HUD
var _bar: HBoxContainer
var _b_fuss: Button
var _b_pause: Button
var _b_fenster: Button
var _sag: PanelContainer
var _sag_lbl: Label
var _sag_bis := 0.0
var _maggie_weg = null               # WeakRef: Maggie, die für MoveEye ausgeblendet ist
var _mw_t := 0.0
var _info_vorher := ""                # main.start_info: beim Gehen zu Fuss unten zeigen (das Bedienfeld ist weg)


func laden() -> void:
	"""bergtal_horror._ready, after its _load()"""
	maggie_mit = bool(h._store.get("spiel_maggie", true))


func _now() -> float:
	return Time.get_ticks_msec() / 1000.0


# =======================================================================================================================
# HUD: eine kleine Leiste oben links (unter dem Titel) und die Untertitel von Blinki
# =======================================================================================================================
func bauen(ui: Control) -> void:
	"""bergtal_horror._build_hud: die Leiste und Blinkis Zeile in die Ebene des Hospizes"""
	_bar = HBoxContainer.new()
	_bar.name = "hospiz_leiste"
	_bar.position = Vector2(16, 40)
	_bar.add_theme_constant_override("separation", 6)
	_bar.visible = false
	ui.add_child(_bar)
	_b_fuss = _knopf(T.t("Erkunden"), func(): zu_fuss(not _geht()))
	_b_pause = _knopf(T.t("Pause"), func(): h._set_pause(not h.paused))
	_b_fenster = _knopf(T.t("Fenster"), func(): fenster(not fenster_zeigen))
	_sag = PanelContainer.new()
	_sag.name = "blinki_sagt"
	_sag.add_theme_stylebox_override("panel", UI.box(Color(0.03, 0.05, 0.08, 0.82), BLINKI_FARBE, 10, 10, 1))
	h._anchor(_sag, 0.5, 1.0, 0.5, 1.0, -320, -78, 320, -40)
	_sag.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_sag.visible = false
	ui.add_child(_sag)
	_sag_lbl = Label.new()
	_sag_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_sag_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_sag_lbl.add_theme_font_size_override("font_size", 15)
	_sag_lbl.add_theme_color_override("font_color", Color(0.9, 0.95, 1.0))
	_sag.add_child(_sag_lbl)
	ui.add_to_group("ruhe_bleibt")                  # erkunden_ruhe.gd: das Hospiz-HUD bleibt beim Gehen zu Fuss


func _knopf(t: String, cb: Callable) -> Button:
	var b := Button.new()
	b.text = t
	b.focus_mode = Control.FOCUS_NONE
	b.custom_minimum_size = Vector2(0, 40)
	b.add_theme_font_size_override("font_size", 14)
	b.pressed.connect(cb)
	_bar.add_child(b)
	return b


func sag(text: String, secs := 0.0) -> void:
	"""Blinki sagt etwas (Untertitel mit Namen, wie kit_abenteuer.sag(…, "blinki"))"""
	hilfe_log.append(text)
	zeige(T.t("Blinki") + ": " + text, secs)


func zeige(text: String, secs := 0.0) -> void:
	"""eine Zeile unten (Blinki oder eine Meldung des Simulators, die sonst im ausgeblendeten Bedienfeld stünde)"""
	if _sag_lbl == null:
		return
	_sag_lbl.text = text
	_sag.visible = true
	_sag_bis = _now() + (secs if secs > 0.0 else clampf(2.0 + text.length() * 0.06, 3.5, 9.0))


# =======================================================================================================================
# 2. schlanker Bildschirm (einmal ausblenden, beim Ende genau so zurück)
# =======================================================================================================================
func _bleibt(n: Node) -> bool:
	"""a layer of the Hospiz itself or of «Erkunden» (the figure, Maggie, the edge buttons): never hidden here"""
	for a in [h, main.get("explore")]:
		if a != null and is_instance_valid(a) and (a == n or (a as Node).is_ancestor_of(n)):
			return true
	return false


func _weg_damit(n: CanvasItem) -> void:
	var id := n.get_instance_id()
	if not _weg.has(id):
		_weg[id] = [weakref(n), n.visible]
	n.visible = false


func ausblenden() -> void:
	"""wie kit_abenteuer._layers_aus: was JETZT sichtbar ist, verschwindet - später Geöffnetes bleibt (kein Nachscannen)"""
	if schlank:
		return
	schlank = true
	fenster_zeigen = false
	_panel_vorher = main.ui_root == null or main.ui_root.visible
	if main.has_method("show_panel"):
		main.show_panel(false)
	for n in get_tree().root.find_children("*", "CanvasLayer", true, false):
		var cl := n as CanvasLayer                      # whole layers like the first game (their own managers may keep
		if not cl.visible or _bleibt(cl):               # showing their parts every frame - a hidden layer stays hidden)
			continue
		var id := cl.get_instance_id()
		if not _weg.has(id):
			_weg[id] = [weakref(cl), true]
		cl.visible = false
	for w in get_tree().root.find_children("*", &"Window", true, false):
		if w is Window and (w as Window).visible and w != get_tree().root and not _bleibt(w):
			var wid := (w as Object).get_instance_id()
			if not _weg.has(wid):
				_weg[wid] = [weakref(w), true]
			(w as Window).visible = false


func zurueck() -> void:
	"""alles genau so, wie es vor der ersten Nacht war"""
	for id in _weg:
		var n = (_weg[id][0] as WeakRef).get_ref()
		if n != null and is_instance_valid(n):
			n.visible = bool(_weg[id][1])
	_weg = {}
	if schlank and _panel_vorher and main.has_method("show_panel"):
		main.show_panel(true)
	schlank = false


func fenster(zeigen: bool) -> void:
	"""«Fenster»: alles zurück (das Bedienfeld auch) – nochmals = wieder schlank (was dann offen ist)"""
	if not h.running:
		return
	if zeigen:
		var pv := _panel_vorher
		zurueck()
		_panel_vorher = pv
		if main.has_method("show_panel"):
			main.show_panel(true)                       # «alles zurück» = the panel too
		fenster_zeigen = true
	else:
		var pv2 := _panel_vorher
		ausblenden()
		_panel_vorher = pv2
	_farben()


# =======================================================================================================================
# 1. zu Fuss mit Maggie (dieselbe Lösung wie «Frei erkunden»)
# =======================================================================================================================
func _ex():
	return main.get("explore")


func _geht() -> bool:
	var ex = _ex()
	return ex != null and is_instance_valid(ex) and bool(ex.person_on())


func zu_fuss(an: bool) -> bool:
	var ex = _ex()
	if ex == null or not h.running:
		return false
	if not an:
		if bool(ex.on):
			ex.set_on(false)
		_fuss_ende()
		return true
	if _geht():
		return true
	if maggie_mit and _ex_maggie_vorher == null:
		_ex_maggie_vorher = bool(main.get("ex_maggie"))
		main.ex_maggie = true
	if _ex_blinki_vorher == null:
		_ex_blinki_vorher = bool(main.get("ex_blinki"))
		main.ex_blinki = false                      # (Blinki spricht hier selbst, unten - nicht zweimal in der Ecke)
	_ui_layer(true)                                 # «Erkunden» lives in the layer of the panel: erkunden_ruhe.gd takes over
	if not bool(ex.frei_erkunden()):
		_fuss_ende()
		_meldung(str(main.start_info))
		return false
	_zu_fuss = true
	var p: Vector3 = h._tent_front()
	var bp: Vector3 = h._bed_pos()
	var aus := Vector3(p.x - bp.x, 0, p.z - bp.z).normalized()
	var st: Vector3 = p + aus * 1.2                 # einen Schritt vor dem Zelt (nicht im Zelt)
	ex.person.place(st)
	if ex.person.figur != null:
		ex.person.figur.setzen(ex.person.figur.pos(), atan2(-aus.x, -aus.z))
	if ex.person.regie != null:
		ex.person.regie.hinter_figur()
	abzeichen("zu_fuss")
	var k := _wechsel_text()
	if maggie_mit:
		sag(T.t("Zu Fuss mit der Stirnlampe. Maggie ist bei dir – {k} = Maggie steuern, die Figur folgt. Esc = zurück zum Lager.", {"k": k}))
	else:
		sag(T.t("Zu Fuss mit der Stirnlampe. Esc = zurück zum Lager."))
	_farben()
	if h.wege != null:
		h.wege.sofort()                             # wege: erst zeigen, wenn die Anordnung steht
	return true


func _wechsel_text() -> String:
	var ex = _ex()
	var code := KEY_H
	if ex != null and ex.person != null and ex.person.get("tasten") != null and ex.person.tasten.get("steu") != null:
		code = int((ex.person.tasten.steu.prof()["tasten"] as Dictionary).get("wechsel", KEY_H))
	return OS.get_keycode_string(code) if code != 0 else "H"


func _ui_layer(zeigen: bool) -> void:
	"""while walking the layer of the panel is visible (erkunden_ruhe.gd keeps it quiet), afterwards slim again"""
	var uil = main.get("ui_layer")
	if uil == null or not is_instance_valid(uil) or not _weg.has((uil as Object).get_instance_id()):
		return
	(uil as CanvasLayer).visible = zeigen or fenster_zeigen or not schlank


func _fuss_ende() -> void:
	_zu_fuss = false
	maggie_fuer_mw_zurueck()
	_ui_layer(false)
	if _ex_maggie_vorher != null:
		main.ex_maggie = bool(_ex_maggie_vorher)
		_ex_maggie_vorher = null
	if _ex_blinki_vorher != null:
		main.ex_blinki = bool(_ex_blinki_vorher)
		_ex_blinki_vorher = null
	_farben()


func esc_gehoert_erkunden() -> bool:
	"""bergtal_horror._input: Esc beim Gehen (oder im selben Augenblick beendet) = zurück zum Lager, keine Pause"""
	return _geht() or _now() - _fuss_t < 0.3


func maggie_gesteuert() -> bool:
	var ex = _ex()
	return _geht() and ex.person.get("hund") != null and bool(ex.person.hund.steuert)


func maggie(an: bool) -> bool:
	"""Person ⇄ Maggie wie die Taste (erkunden_hund.umschalten)"""
	var ex = _ex()
	if not _geht() or ex.person.get("hund") == null:
		return false
	ex.person.hund.umschalten(an)
	return maggie_gesteuert() == an


# ---- Maggie löst im Hospiz keinen Alarm aus (Besitzer 29.11.2026, 17:39) ---------------------------------------------------
# wie «MoveEye sieht die Figur: aus» (erkunden_begleiter.mw_anwenden): Maggie nur auf der Ebene der Hilfsmarken (das Fenster
# sieht sie, die Kamera und das Wärmebild von MoveEye nicht), kein Schatten; ihr Bellen hört MoveEye nicht.
const HELPER := 128                   # main.HELPER_LAYER


func _maggie_knoten() -> Node3D:
	var ex = _ex()
	if ex == null or ex.person == null or ex.person.get("begleiter") == null:
		return null
	var b = ex.person.begleiter
	return b.hund if b._hund_da() else null


func maggie_fuer_mw_weg() -> void:
	"""jedes halbe Sekunde, solange das Hospiz läuft: auch Teile, die später dazukommen"""
	var ex = _ex()
	if ex != null and ex.person != null and ex.person.get("hund") != null:
		ex.person.hund.fuer_mw_still = true
	var d := _maggie_knoten()
	if d == null:
		return
	_maggie_weg = weakref(d)
	for n in d.find_children("*", "GeometryInstance3D", true, false):
		var g := n as GeometryInstance3D
		if g.has_meta("hs_layers"):
			continue
		g.set_meta("hs_layers", g.layers)
		g.set_meta("hs_shadow", g.cast_shadow)
		g.layers = HELPER if (g.layers & 1) != 0 else 0          # thermal-only parts (layer 2): gone
		g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


func maggie_fuer_mw_zurueck() -> void:
	var ex = _ex()
	if ex != null and ex.person != null and ex.person.get("hund") != null:
		ex.person.hund.fuer_mw_still = false
	var d = _maggie_weg.get_ref() if _maggie_weg != null else null
	_maggie_weg = null
	if d == null or not is_instance_valid(d):
		return
	for n in (d as Node).find_children("*", "GeometryInstance3D", true, false):
		var g := n as GeometryInstance3D
		if g.has_meta("hs_layers"):
			g.layers = int(g.get_meta("hs_layers"))
			g.cast_shadow = int(g.get_meta("hs_shadow"))
			g.remove_meta("hs_layers")
			g.remove_meta("hs_shadow")


func maggie_fuer_mw_unsichtbar() -> bool:
	"""Tests: alle Teile von Maggie nur noch für das Fenster"""
	var d := _maggie_knoten()
	if d == null:
		return false
	for n in d.find_children("*", "GeometryInstance3D", true, false):
		if ((n as GeometryInstance3D).layers & 3) != 0:
			return false
	return true


func set_maggie_mit(v: bool) -> void:
	maggie_mit = v
	h._store["spiel_maggie"] = v
	h._save()


func _meldung(t: String) -> void:
	if t != "":
		sag(t, 4.0)


# =======================================================================================================================
# 3. Blinki: gestaffelte Hilfe, wenn man nicht weiterkommt
# =======================================================================================================================
func _lage_jetzt() -> String:
	var r = h.raetsel
	if h.wege != null and not h.paused and h.wege.lage() != "":  # wege
		return h.wege.lage()
	if r == null or str(r.active) == "" or h.paused:
		return ""
	if h.wege != null and h.wege.an() and str(r.active) in ["k2", "k3"] and r.geloest(str(r.active)):
		return ""                                                # wege: schon gelöst (die Karte danach)
	var k := str(r.active)
	if k == "k1" and bool(r.searching):
		return "k1_suche"
	return k


func _hilfe_tick() -> void:
	var lg := _lage_jetzt()
	var r = h.raetsel
	var tr := int(r._tries) if r != null else -1
	if lg != _lage or tr != _tries_vorher:
		_lage = lg
		_lage_t0 = _now()
		_stufe = 0
		_tries_vorher = tr
		_test_t = 0.0
	if lg == "":
		return
	var L: Array = HILFE.get(lg, h.wege.HILFE.get(lg, []))
	if _stufe >= L.size():
		return
	var e: Array = L[_stufe]
	if _now() - _lage_t0 + _test_t > float(e[0]):
		_stufe += 1
		sag(T.t(str(e[1])))


func hinweis_benutzt(k: String) -> void:
	"""horror_raetsel._hint: zählt für das Abzeichen «ohne Hinweis»"""
	_hinweise_raetsel[k] = int(_hinweise_raetsel.get(k, 0)) + 1


func raetsel_geloest(k: String) -> void:
	"""horror_raetsel._found / _solved"""
	if k == "k1":
		abzeichen("schluessel")
	if int(_hinweise_raetsel.get(k, 0)) == 0:
		abzeichen("ohne_hilfe")
	_hinweise_raetsel.erase(k)


# =======================================================================================================================
# Abzeichen (pro Spielstand), Nacht wählen, Pause, Ablauf
# =======================================================================================================================
func _abz_key() -> String:
	return h._pk() + "_abzeichen"


func abzeichen_liste() -> Dictionary:
	var a = h._store.get(_abz_key(), {})
	return a if a is Dictionary else {}


func abzeichen(id: String) -> void:
	if not ABZEICHEN.has(id):
		return
	var a := abzeichen_liste().duplicate()
	if a.has(id):
		return
	a[id] = true
	h._store[_abz_key()] = a
	h._save()
	if h.running and id != "drei_naechte":
		sag(T.t("Abzeichen: {a}", {"a": T.t(str(ABZEICHEN[id]))}), 3.5)


func abzeichen_zeile(v: Control) -> void:
	"""bergtal_horror._ending_card: die Abzeichen dieses Spielstands"""
	abzeichen("drei_naechte")
	var a := abzeichen_liste()
	var teile: Array = []
	for id in ABZEICHEN:
		teile.append(("🏅 " if a.has(id) else "◻ ") + T.t(str(ABZEICHEN[id])))
	h._text(v, T.t("Abzeichen ({n} von {m})", {"n": a.size(), "m": ABZEICHEN.size()}), 15, UI.TXT)
	h._text(v, "\n".join(teile), 13, UI.MUT)


func start_zeilen(v: Control, done: int) -> void:
	"""bergtal_horror._show_start: «Maggie kommt mit» und – wenn schon eine Nacht geschafft ist – Nacht wählen"""
	var cb := CheckButton.new()
	cb.text = T.t("Maggie kommt mit (zu Fuss: H = Maggie steuern, die Figur folgt)")
	cb.button_pressed = maggie_mit
	cb.focus_mode = Control.FOCUS_NONE
	cb.toggled.connect(func(on): set_maggie_mit(on))
	v.add_child(cb)
	if done < 1:
		return
	var r: Container = h._row(v)
	var l := Label.new()
	l.text = T.t("Nacht wählen:")
	r.add_child(l)
	for n in range(1, mini(3, done + 1) + 1):
		var nn := n
		var b: Button = h._button(r, T.t("Nacht {n}", {"n": n}), func(): h._continue(nn))
		b.name = "nacht_%d" % n


func pause_knoepfe(r: Control) -> void:
	"""bergtal_horror._set_pause: Fenster zeigen / ausblenden, zurück zum Lager"""
	var b: Button = h._button(r, T.t("Fenster ausblenden") if fenster_zeigen else T.t("Fenster zeigen"), func():
		fenster(not fenster_zeigen)
		h._set_pause(false)
		h._set_pause(true))
	b.name = "fenster"
	h.KF.kachel(b, "tv")
	if _geht():
		h.KF.kachel(h._button(r, T.t("Zurück zum Lager"), func():
			zu_fuss(false)
			h._set_pause(false)), "house")


func beginn() -> void:
	"""bergtal_horror.begin: die erste Nacht dieses Laufs - schlank; Blinki stellt sich einmal vor"""
	ausblenden()
	if _bar != null:
		_bar.visible = true
	if not _begruesst:
		_begruesst = true
		sag(T.t("Ich bin Blinki. Wenn du in einem Rätsel feststeckst, sage ich dir Bescheid. «Erkunden» = zu Fuss, «Pause» oder Esc = Pause."), 8.0)
	_farben()


func ende() -> void:
	"""bergtal_horror.stop: zu Fuss beenden, alles zurück"""
	var ex = _ex()
	if _zu_fuss and ex != null and bool(ex.on):
		ex.set_on(false)
	_fuss_ende()
	zurueck()
	fenster_zeigen = false
	_begruesst = false
	_lage = ""
	_hinweise_raetsel = {}
	if _bar != null:
		_bar.visible = false
	if _sag != null:
		_sag.visible = false


func _farben() -> void:
	if _b_fuss == null:
		return
	_b_fuss.text = T.t("Zum Lager") if _geht() else T.t("Erkunden")
	_b_fenster.text = T.t("Schlank") if fenster_zeigen else T.t("Fenster")


func _process(_dt: float) -> void:
	if h == null or not h.running:
		return
	if bool(main.get("kids_on")):                    # Kinder-Modus während der Nacht: das Hospiz endet sofort
		main.start_info = T.t("Kinder-Modus: «Das Hospiz» ist beendet.")
		h.stop()
		return
	if schlank and not fenster_zeigen and not _geht() and main.ui_root != null and main.ui_root.visible:
		fenster(true)                               # opened by hand (F2): everything back, nothing hidden again
	if _geht():
		_fuss_t = _now()
		if _now() - _mw_t > 0.2:
			_mw_t = _now()
			maggie_fuer_mw_weg()
	if _zu_fuss and not _geht():
		_fuss_ende()                                # Esc / «Zurück in den Mover» beim Erkunden
	if maggie_gesteuert():
		abzeichen("maggie")
	var si := str(main.get("start_info")) if main.get("start_info") != null else ""
	if si != _info_vorher:
		_info_vorher = si
		if _geht() and si != "":
			zeige(si, 3.5)                          # z. B. «Du steuerst jetzt den Hund · H = zurück zur Person»
	_hilfe_tick()
	if _sag != null and _sag.visible and _now() > _sag_bis:
		_sag.visible = false
	if _bar != null:
		_bar.visible = not h.paused
		_bar.position = Vector2(16, 40) if not _geht() else Vector2(16, floorf(_bar.get_viewport_rect().size.y * 0.42))
		_b_fenster.visible = not _geht()            # zu Fuss: «☰ Menü» des ruhigen Bildschirms (erkunden_ruhe.gd)
		_b_fuss.disabled = h._card != null and is_instance_valid(h._card) and not _geht() and str(h.phase) != "raetsel" \
				or h.wege._kasten_sicht                       # (am Kasten: zuerst fertig)
	if _b_fuss != null and _geht() != (_b_fuss.text == T.t("Zum Lager")):
		_farben()


func info() -> Dictionary:
	return {"schlank": schlank, "fenster": fenster_zeigen, "versteckt": _weg.size(), "zu_fuss": _geht(), "maggie_mit": maggie_mit,
			"maggie_gesteuert": maggie_gesteuert(), "lage": _lage, "stufe": _stufe, "hilfe": hilfe_log.slice(-6),
			"abzeichen": abzeichen_liste().keys(), "leiste": _bar != null and _bar.visible,
			"blinki": _sag_lbl.text if _sag != null and _sag.visible else ""}


func command(d: Dictionary) -> Dictionary:
	if d.has("maggie_mit"):
		set_maggie_mit(bool(d["maggie_mit"]))
	if d.has("fenster"):
		fenster(bool(d["fenster"]))
	if d.has("zu_fuss"):
		zu_fuss(bool(d["zu_fuss"]))
	if d.has("maggie"):
		maggie(bool(d["maggie"]))
	if d.has("hilfe_t"):
		_test_t += float(d["hilfe_t"])
		_hilfe_tick()
	return {"ok": true, "spiel": info()}
