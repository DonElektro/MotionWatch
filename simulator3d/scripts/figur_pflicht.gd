extends Node
## «Spielfigur immer schön» (Besitzer 29.11.2026): die eigene Spielfigur (actor.gd controlled: Grossvater-Karte, Maggie und
## der Bergkristall, Frei erkunden, Spiele) und die Story-Figuren der Grossvater-Kapitel (kit_abenteuer.gd _person: Lia,
## Grossvater, Toni …, npc_look «schoen») sind IMMER die MakeHuman-Figur (figur_mensch.gd, Menschen-Paket) - auch in Lite
## und bei Grafik «einfach». Besucher und Hintergrund-Figuren bleiben wie bisher (Lite / «einfach»: einfache Formen).
##
## Fehlt das Menschen-Paket (menschen_v1.zip ist nicht im Simulator-ZIP), lädt es dieser Teil von selbst (einmal pro
## Start, wie «Menschen-Paket laden» unter System → Grafik, mit Prüfsumme) und zeigt oben rechts «Schöne Figur wird
## geladen … 42 %». Bis dahin ist die Figur die einfache. Ist das Paket da, baut die Figur sich neu (Rückruf
## actor.schoen_neu, den das Spiel setzt: Frei erkunden, Grossvater, Maggie) - sonst ab der nächsten Figur.
##
## Leistung: läuft eine schöne Figur, misst dieser Teil 10 s lang die Bilder pro Sekunde. Unter 20 (bzw. unter der eigenen
## Grenze «Bilder pro Sekunde im Fenster» minus 2) kommt einmal ein Hinweis - es wird NIE automatisch zurückgeschaltet.
## Tests: laden_mode "" (echt) | "aus" (nie laden) | "probe" (nur merken, kein Netz); info() für /state und Tests.

const FM = preload("res://scripts/figur_mensch.gd")
const FP = preload("res://scripts/figur_paket.gd")
const Figur = preload("res://scripts/figur.gd")
const T = preload("res://scripts/i18n.gd")

const FPS_MIN := 20.0                  # darunter: Hinweis (nie zurückschalten)
const MESS_S := 10.0                   # so lange wird gemessen

static var laden_mode := ""            # tests: "" | "aus" | "probe"
static var laden_start := 0            # so oft wurde ein Laden gestartet (Tests)
static var status := ""                # "" | "laedt" | "fertig" | "fehler"
static var prozent := -1
static var fps_mittel := -1.0          # gemessen mit schöner Figur (-1 = noch nicht)
static var fps_hinweis := false        # der Hinweis kam schon
static var _knoten = null              # dieser Knoten (Anzeige, Messung), einer pro Start

var main
var _lbl: Label = null
var _lbl_t := 0.0
var _mess := []                        # Bilder/s, einmal pro Sekunde
var _mess_acc := 0.0


# ---- Abfragen (actor.gd) ---------------------------------------------------------------------------------------------
static func pflicht(a) -> bool:
	"""muss diese Figur die schöne sein? (Spieler, Story-Figur; nie die Vorschau in Listen)"""
	return (a.controlled or a.schoen) and not a.preview


static func erzwungen_aus() -> bool:
	"""Tests, die ausdrücklich die alten Figuren wollen (figur.gd «alt», figur_paket.gd / figur_mensch.gd «aus»)"""
	var m := Figur.mode if Figur.mode != "" else OS.get_environment("MW3D_FIGUR")
	return m == "alt" or FP.mode == "aus" or FM.mensch_mode == "aus"


static func bereit(main_, a) -> bool:
	"""das Menschen-Paket ist geladen (dann baut actor.gd die MakeHuman-Figur) - sonst: laden starten, false"""
	if erzwungen_aus():
		return false
	if FM.ensure_mloaded() and FM.clips_ok():
		_sicher(main_).call_deferred("_messen_start")
		return true
	if a != null:
		a.add_to_group("figur_schoen_wartet")
	laden(main_)
	return false


static func _sicher(main_):
	if _knoten == null or not is_instance_valid(_knoten):
		_knoten = load("res://scripts/figur_pflicht.gd").new()
		_knoten.name = "FigurPflicht"
		_knoten.main = main_
		_knoten.process_mode = Node.PROCESS_MODE_ALWAYS
		main_.add_child.call_deferred(_knoten)
	return _knoten


static func laden(main_) -> void:
	"""einmal pro Start: das Menschen-Paket holen (figur_paket.gd fetch, Prüfsumme), danach die wartenden Figuren neu"""
	if status in ["laedt", "fertig", "fehler"] or laden_mode == "aus":
		return
	laden_start += 1
	status = "laedt"
	prozent = 0
	var k = _sicher(main_)
	if laden_mode == "probe":
		return
	FP.fetch(main_, FM.MPACK, FM.MPACK_URL, FM.MPACK_SIZE, FM.MPACK_SHA, "Menschen-Paket", func(): k._fertig(), func(pz: int): prozent = pz)
	k.call_deferred("_nach_fetch")


static func info() -> Dictionary:
	return {"status": status, "prozent": prozent, "laden_start": laden_start, "fps": snappedf(fps_mittel, 0.1),
			"fps_hinweis": fps_hinweis, "paket": FM.mpack_path()}


static func reset_tests() -> void:
	status = ""
	prozent = -1
	laden_start = 0
	fps_mittel = -1.0
	fps_hinweis = false


# ---- Knoten: Anzeige und Messung -------------------------------------------------------------------------------------
func _ready() -> void:
	var cl := CanvasLayer.new()
	cl.layer = 120
	add_child(cl)
	_lbl = Label.new()
	_lbl.name = "SchoeneFigurHinweis"
	_lbl.add_theme_font_size_override("font_size", 15)
	_lbl.add_theme_color_override("font_color", Color(1, 1, 1))
	_lbl.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.85))
	_lbl.add_theme_constant_override("outline_size", 5)
	_lbl.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_lbl.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	_lbl.offset_left = -520
	_lbl.offset_right = -14
	_lbl.offset_top = 52
	_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_lbl.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_lbl.visible = false
	_lbl.add_to_group("ruhe_bleibt")                     # 23.12.2026: erkunden_ruhe.gd blendete den Hinweis alle 0,25 s für ein Bild aus (er blinkte)
	cl.add_child(_lbl)


func text_jetzt() -> String:
	"""der Text oben rechts (leer = nichts)"""
	if status == "laedt":
		return T.t("Schöne Figur wird geladen …") + ("" if prozent <= 0 else " %d %%" % prozent)
	if _lbl_t > 0.0:
		return _lbl.text
	return ""


var _spaeter := false                    # der Leistungshinweis wartet, bis kein Spiel und kein Fenster offen ist


func _zeige(t: String, s: float, spaeter := false) -> void:
	_spaeter = spaeter
	if _lbl == null:
		return
	_lbl.text = t
	_lbl_t = s
	_lbl.visible = true


func _process(dt: float) -> void:
	if _lbl != null:
		if status == "laedt":
			_lbl.text = text_jetzt()
			_lbl.visible = true
		elif _lbl_t > 0.0:                                     # Leistungshinweis: nie über einem Spiel, dem TV-Modus oder einem Fenster
			var ef = main.get("ein_fenster") if main != null else null
			var frei: bool = not _spaeter or ef == null or not ef.beschaeftigt()
			if frei:
				_lbl_t -= dt
			_lbl.visible = frei and _lbl_t > 0.0
		else:
			_lbl.visible = false
	if _mess_acc >= 0.0 and not fps_hinweis and _mess.size() * 1.0 < MESS_S:
		_mess_acc += dt
		if _mess_acc >= 1.0:
			_mess_acc = 0.0
			if get_tree().get_nodes_in_group("figur_schoen").size() > 0:
				_mess.append(Engine.get_frames_per_second())
				if _mess.size() * 1.0 >= MESS_S:
					_messen_ende()


func _messen_start() -> void:
	if _mess.is_empty():
		_mess_acc = 0.0


func grenze() -> float:
	"""unter so vielen Bildern pro Sekunde kommt der Hinweis (eine eigene tiefere Grenze im Fenster zählt)"""
	var cap: int = int(main.get("win_fps")) if main != null and main.get("win_fps") != null else 0
	if Engine.max_fps > 0:
		cap = Engine.max_fps if cap <= 0 else mini(cap, Engine.max_fps)
	return FPS_MIN if cap <= 0 or cap > int(FPS_MIN) + 2 else float(cap) - 2.0


func _messen_ende() -> void:
	var s := 0.0
	for v in _mess:
		s += float(v)
	fps_mittel = s / maxf(1.0, _mess.size())
	print("Schöne Spielfigur: %.1f Bilder/s im Mittel (%d s, Grenze %.0f)" % [fps_mittel, _mess.size(), grenze()])
	if fps_mittel < grenze() and not DisplayServer.get_name() == "headless":
		fps_hinweis = true
		_zeige(T.t("Wenige Bilder pro Sekunde (%d) mit der schönen Spielfigur. Sie bleibt – schneller wird es mit kleinerer «Schärfe der Ansicht» (Grafik).", [roundi(fps_mittel)]), 9.0, true)


func _nach_fetch() -> void:
	"""fetch() endet ohne Rückruf, wenn der Download misslingt: dann eine Meldung (die einfache Figur bleibt)"""
	while status == "laedt" and is_inside_tree():
		await get_tree().create_timer(0.5).timeout
		if not FP._busy and status == "laedt":
			status = "fehler"
			_zeige(T.t("Schöne Figur konnte nicht geladen werden – die einfache Figur bleibt. «Menschen-Paket laden» unter System → Grafik versucht es nochmals."), 9.0)


func _fertig() -> void:
	status = "fertig"
	prozent = 100
	FM.mreset()
	if not (FM.ensure_mloaded() and FM.clips_ok()):
		status = "fehler"
		return
	_zeige(T.t("Schöne Figur geladen."), 4.0)
	for a in get_tree().get_nodes_in_group("figur_schoen_wartet"):
		a.remove_from_group("figur_schoen_wartet")
		if is_instance_valid(a) and not a.is_queued_for_deletion() and a.schoen_neu.is_valid():
			a.schoen_neu.call_deferred()
