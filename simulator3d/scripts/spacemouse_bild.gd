extends Control
## Die SpaceMouse Pro von oben, gezeichnet (Nr. sim-55). Zwei Orte: klein und halb durchsichtig über dem Bild (spacemouse.gd, MENU lang = ein /
## aus) und gross im Fenster «Eigene Belegung» (spacemouse_fenster.gd, gross = true). Gezeigt wird je Taste ihr Name und ihre Funktion in der
## aktuellen Belegung, gedrückte Tasten leuchten, auf der Kappe steht, was sie gerade bewegt.
## Umriss und Tasten sind nach dem echten Gerät gezeichnet (UMRISS, FORM: Punkte in Einheiten von 1600 × 1900, die Handauflage ist kürzer).
## Nr. sim-76: Jede Gruppe hat ihre Farbe (GRUPPEN, FARBEN). Über dem Bild stehen zuerst nur 1 bis 4 und die Kappe, gross; MENU lang zeigt alle
## Tasten, nochmals lang blendet das Bild aus (main.sm_bild_alles, auch als Schalter in den Einstellungen).
## Auf der Taste steht ihr Name, die Funktion links oder rechts daneben (ZEILEN), mit einer feinen Linie zur Taste.

const T = preload("res://scripts/i18n.gd")
const UI = preload("res://scripts/ui_style.gd")
const GR := Vector2(560, 300)            # ganzes Bild in Einheiten: links und rechts Text, in der Mitte die Maus
const GR_KLEIN := Vector2(560, 112)      # Nr. sim-76: nur 1 bis 4 und die Kappe, dafür gross
# Nr. sim-76: die Gruppen der Tasten, jede mit ihrer Farbe: Bewegung, Können, Ansicht, Umschalten, Stopp
const GRUPPEN := {"bewegung": ["1", "2"], "koennen": ["3", "4"], "ansicht": ["T", "F", "R", "ROLL", "ROT", "FIT"], "umschalten": ["MENU", "ALT", "CTRL", "SHIFT"], "stopp": ["ESC"]}
const FARBEN := {"bewegung": Color("#2f8f4e"), "koennen": Color("#c4691a"), "ansicht": Color("#2f6fd0"), "umschalten": Color("#7a4fc9"), "stopp": Color("#c4313a")}
const MAUS_K := 0.152                    # Einheiten der Punkte -> Bild
const MAUS_O := Vector2(157, 5)
const SPALTE := 146.0                    # so breit sind die Texte links und rechts
const KAPPE := Vector2(812, 812)
const UMRISS := [820, 70, 1075, 95, 1300, 165, 1400, 240, 1470, 370, 1530, 560, 1553, 700, 1530, 900, 1440, 1120, 1300, 1370, 1258, 1480, 1262, 1600, 1300, 1760,
	1270, 1850, 1160, 1885, 780, 1895, 380, 1865, 265, 1820, 232, 1720, 300, 1540, 312, 1420, 260, 1260, 130, 1010, 72, 780, 70, 640, 105, 490, 200, 260, 330, 150, 560, 92]
const FORM := {
	"1": [262, 322, 412, 436, 368, 562, 185, 508], "2": [352, 248, 572, 203, 603, 352, 447, 410],
	"3": [1090, 225, 1307, 290, 1207, 436, 1050, 378], "4": [1378, 360, 1452, 548, 1276, 588, 1230, 460],
	"ESC": [146, 608, 372, 650, 387, 780, 232, 772, 128, 742], "SHIFT": [128, 765, 212, 778, 264, 985, 232, 1026, 190, 1020],
	"CTRL": [240, 796, 396, 800, 436, 970, 290, 984], "ALT": [292, 1002, 440, 990, 446, 1156, 260, 1160, 212, 1050],
	"MENU": [303, 1244, 437, 1238, 415, 1380, 345, 1370],
	"ROLL": [1262, 676, 1362, 664, 1357, 832, 1278, 902, 1224, 902], "T": [1382, 660, 1482, 655, 1492, 780, 1462, 946, 1402, 932, 1366, 832],
	"ROT": [1292, 856, 1386, 866, 1372, 996, 1276, 990], "F": [1200, 920, 1268, 930, 1286, 1012, 1240, 1172, 1154, 1160],
	"R": [1392, 966, 1446, 970, 1340, 1196, 1258, 1186, 1312, 1016], "FIT": [1158, 1264, 1282, 1280, 1242, 1390, 1174, 1402]}
const ZEILEN := {"links": ["2", "1", "ESC", "SHIFT", "CTRL", "ALT", "MENU"], "rechts": ["3", "4", "T", "ROLL", "ROT", "F", "R", "FIT"]}

signal angetippt(taste: String)

var sm                                   # spacemouse.gd
var gross := false                       # im Fenster: antippbar, ohne Durchsicht
var bel := ""                            # im Fenster: diese Belegung statt der aktuellen
var gewaehlt := ""
var k := 1.0
var _stand := ""


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_STOP if gross else Control.MOUSE_FILTER_IGNORE
	set_meta("waechter_aus", true)
	if not gross:
		modulate.a = 0.78


static func gruppe(taste: String) -> String:
	for g in GRUPPEN:
		if taste in GRUPPEN[g]:
			return g
	return ""


func klein() -> bool:
	"""nur die vier Tasten und die Kappe? (über dem Bild, solange man nicht alles sehen will)"""
	return not gross and not bool(sm.main.sm_bild_alles)


func masse() -> Vector2:
	return GR_KLEIN if klein() else GR


func setze_k(neu: float) -> void:
	k = neu
	custom_minimum_size = masse() * k
	size = masse() * k
	queue_redraw()


func zeigen_ob(an: bool) -> void:
	"""jedes Bild von spacemouse.gd: sichtbar, am Platz, neu gezeichnet nur bei Änderungen"""
	var l = sm.labor()
	if an and l != null and not (l._w["area"] as Control).is_visible_in_tree():
		an = false                                            # Labor am Handy: das Bedienfeld füllt den Bildschirm
	if visible != an:
		visible = an
	if not an:
		return
	var vs := get_viewport().get_visible_rect().size
	var gr := masse()
	var kn := clampf(minf(vs.x * 0.36 / GR.x, vs.y * 0.36 / GR.y), 0.6, 1.5)
	var oben := vs.y * 0.42 if vs.x < 600.0 else vs.y - gr.y * kn - 84.0      # (Handy: über dem Steuerkreuz)
	var ebene := get_parent() as CanvasLayer                 # Nr. sim-66: in den Geschichten unter ihren Anzeigen, so verdeckt es nichts davon
	var soll: int = {"kit": 114, "maggie": 59}.get(sm.spiel.geschichte(), 69)
	if ebene != null and not gross and ebene.layer != soll:
		ebene.layer = soll
	if sm.spiel.figur() != null or sm.spiel.geschichte() != "":   # als Figur: über dem kleinen Kompass
		oben = vs.y * 0.36 if not klein() else vs.y - gr.y * kn - 24.0
		if klein() and not (sm.main.gamen != null and sm.main.gamen.versteckt()):
			oben = vs.y * 0.76 - gr.y * kn                    # ausserhalb von «Gamen» liegen der kleine Kompass und «1 alles» unten links
	if l != null:                                            # im Labor zwischen der Info und der Knopfreihe
		var ib: Control = l._w["info_box"]
		oben = ib.get_global_rect().end.y + 6.0 if ib.visible else 12.0
		kn = clampf(minf(kn, ((l._w["viewbar"] as Control).get_global_rect().position.y - oben - 6.0) / gr.y), 0.5, 1.5)
	if kn != k or size != gr * kn:
		setze_k(kn)
	position = Vector2(12.0, maxf(8.0, oben))
	auffrischen()


func auffrischen() -> void:
	var s := "%s|%s|%s|%s|%s|%s|%s|%s|%s" % [belegung(), sm.labor() != null and sm.labor().pro(), sm._seit.keys(), sm.stick_name(), sm.spiel.antworten().size() if belegung() == "spiel" else 0, sm.sperre, sm.main.sm_tasten, gewaehlt, T.version] + ("|k" if klein() else "")
	if belegung() == "spiel" and not gross:
		s += "|" + sm.spiel.text("ESC")                        # (Nr. sim-66: Pause oder Zurück)
	if s != _stand:
		_stand = s
		queue_redraw()


func belegung() -> String:
	return bel if bel != "" else sm.belegung()


func text_von(taste: String) -> String:
	"""die Funktion, wie sie auf der Taste steht"""
	var b := belegung()
	if b == "spiel":
		return sm.spiel.text(taste)
	if taste == "MENU":
		return T.t("Wechseln")
	if taste == "ESC":
		return (T.t("Beenden, Menü") if b == "ansicht" and sm.labor() == null else T.t("Stopp"))
	var kurz: String = sm.bel.name_von(b, sm.bel.funktion(b, taste))
	if taste in sm.HALTE:
		var h: String = {"ALT": T.t("Kopf") if b == "ansicht" else T.t("Umschauen"), "CTRL": T.t("Blick") if b == "laufroboter" and (gross or (sm.labor() != null and sm.labor().pro())) else T.t("Fahren"),
				"SHIFT": T.t("Körper") if b == "laufroboter" else ""}[taste]
		if h != "":
			return T.t("halten: %s", [h]) + ("\n" + kurz if kurz != "" else "")
	elif sm.bel.hat_lang(b, taste):
		return kurz + "\n" + T.t("lang: %s", [sm.bel.name_von(b, sm.bel.funktion(b, taste + "_lang"))])
	return kurz if kurz != "" else "–"


static func _punkte(l: Array) -> PackedVector2Array:
	var o := PackedVector2Array()
	for i in range(0, l.size(), 2):
		o.append(MAUS_O + Vector2(l[i], l[i + 1]) * MAUS_K)
	return o


static func _rund(p: PackedVector2Array, r: float) -> PackedVector2Array:
	"""die Ecken eines Vielecks abgerundet"""
	var o := PackedVector2Array()
	for i in range(p.size()):
		var v: Vector2 = p[posmod(i - 1, p.size())] - p[i]
		var n: Vector2 = p[(i + 1) % p.size()] - p[i]
		var a := p[i] + v.limit_length(minf(r, v.length() * 0.45))
		var e := p[i] + n.limit_length(minf(r, n.length() * 0.45))
		for t in [0.0, 0.33, 0.67, 1.0]:
			o.append(a.lerp(p[i], t).lerp(p[i].lerp(e, t), t))
	return o


static func zeile_rect(taste: String) -> Rect2:
	"""wo die Funktion dieser Taste steht"""
	var rechts: bool = taste in ZEILEN["rechts"]
	var L: Array = ZEILEN["rechts" if rechts else "links"]
	var h := (GR.y - 12.0) / L.size()
	return Rect2(GR.x - SPALTE - 4.0 if rechts else 4.0, 6.0 + h * L.find(taste), SPALTE, h - 4.0)


static func mitte_von(taste: String) -> Vector2:
	var p := _punkte(FORM[taste])
	var m := Vector2.ZERO
	for q in p:
		m += q
	return m / p.size()


func _draw() -> void:
	draw_set_transform(Vector2.ZERO, 0.0, Vector2(k, k))
	if klein():
		_klein()
		return
	var um := _rund(_punkte(UMRISS), 14.0)
	draw_colored_polygon(um, Color("#1b222b"))
	draw_polyline(um + PackedVector2Array([um[0]]), Color("#6b7887"), 1.6, true)
	for n in FORM:
		_linie(n)
	for n in FORM:
		_taste(n)
	var c := MAUS_O + KAPPE * MAUS_K
	draw_circle(c, 47.0, Color("#0c1015"))
	draw_circle(c, 41.0, Color("#2c3541"))
	draw_arc(c, 42.0, 0.0, TAU, 64, Color("#3f8cff"), 2.0, true)
	var sn: String = sm.stick_name() if not gross else T.t("Kappe")
	_zeilen(sn + ("\n" + T.t("nur schieben") if sm.sperre and not gross else ""), Rect2(c - Vector2(35, 22), Vector2(70, 44)), 13, 8, Color.WHITE)
	_zeilen(sm.name_von(belegung()), Rect2(c.x - 62.0, 228, 124, 30), 15, 10, Color("#8fbcff"))


func _klein() -> void:
	"""1 2 (Kappe) 3 4: gross genug, um im Spiel mit einem Blick zu sehen, was eine Taste tut"""
	var c := GR_KLEIN * 0.5
	var fo := UI.heading_font()
	var x := {"1": 4.0, "2": 118.0, "3": 340.0, "4": 454.0}
	for n in x:
		var an: bool = sm.haelt(n)
		var b := StyleBoxFlat.new()
		b.set_corner_radius_all(12)
		b.bg_color = _farbe(n)
		if an:
			b.set_border_width_all(3)
			b.border_color = Color.WHITE
		var r := Rect2(x[n], 8, 102, 96)
		draw_style_box(b, r)
		draw_string(fo, r.position + Vector2(0, 26), n, HORIZONTAL_ALIGNMENT_CENTER, r.size.x, 22, Color.WHITE)
		_zeilen(text_von(n), Rect2(r.position + Vector2(5, 32), r.size - Vector2(10, 37)), 16, 9, Color.WHITE)
	draw_circle(c, 54.0, Color("#0c1015"))
	draw_circle(c, 48.0, Color("#2c3541"))
	draw_arc(c, 49.0, 0.0, TAU, 64, FARBEN["umschalten"].lightened(0.35), 3.0, true)
	_zeilen(sm.stick_name() + ("\n" + T.t("nur schieben") if sm.sperre else ""), Rect2(c - Vector2(42, 32), Vector2(84, 64)), 16, 9, Color.WHITE)


func _farbe(n: String) -> Color:
	var f: Color = FARBEN[gruppe(n)]
	return f.lightened(0.45) if sm.haelt(n) else (f.lightened(0.2) if n == gewaehlt else (f if not gross or gewaehlt == "" else f.darkened(0.25)))


func _leer(n: String) -> bool:
	"""im Spiel ohne Aufgabe: keine Zeile, sonst verdeckt das Bild zu viel"""
	return belegung() == "spiel" and text_von(n) == "–"


func _linie(n: String) -> void:
	if _leer(n):
		return
	var r := zeile_rect(n)
	var a := Vector2(r.end.x if n in ZEILEN["links"] else r.position.x, r.get_center().y)
	draw_polyline(PackedVector2Array([a, mitte_von(n)]), Color(_farbe(n).lightened(0.35), 0.75), 1.0, true)


func _taste(n: String) -> void:
	var an: bool = sm.haelt(n)
	var f := Color("#10161d") if an else Color.WHITE
	var p := _rund(_punkte(FORM[n]), 4.0)
	draw_colored_polygon(p, _farbe(n))
	draw_polyline(p + PackedVector2Array([p[0]]), Color("#0c1015"), 1.0, true)
	var fo := UI.heading_font()
	var gs := 7 if n.length() > 2 else 9
	var br := fo.get_string_size(n, HORIZONTAL_ALIGNMENT_LEFT, -1, gs).x
	if n == "SHIFT":                                              # steht auf dem Gerät hochkant
		draw_set_transform(mitte_von(n) * k, -PI * 0.5 - 0.12, Vector2(k, k))
		draw_string(fo, Vector2(-br * 0.5, 2.5), n, HORIZONTAL_ALIGNMENT_LEFT, -1, gs, f)
		draw_set_transform(Vector2.ZERO, 0.0, Vector2(k, k))
	else:
		draw_string(fo, mitte_von(n) + Vector2(-br * 0.5, 3.0), n, HORIZONTAL_ALIGNMENT_LEFT, -1, gs, f)
	if _leer(n):
		return
	var r := zeile_rect(n)
	var b := StyleBoxFlat.new()
	b.set_corner_radius_all(6)
	b.bg_color = Color(_farbe(n), 1.0) if an or n == gewaehlt else Color(0.07, 0.09, 0.12, 0.92)
	draw_style_box(b, r)
	draw_string(fo, r.position + Vector2(5, r.size.y * 0.5 + 4.0), n, HORIZONTAL_ALIGNMENT_LEFT, 38, 10, f if an else _farbe(n).lightened(0.45) if n != gewaehlt else Color.WHITE)
	_zeilen(text_von(n), Rect2(r.position + Vector2(42, 1), r.size - Vector2(45, 2)), 12, 8, f)


func _zeilen(t: String, r: Rect2, gr: int, kleinste: int, col: Color) -> void:
	"""umgebrochen und in die Mitte, die Schrift so gross, dass es passt"""
	var fo := get_theme_default_font()
	var s := gr
	var m := Vector2.ZERO
	while true:
		m = fo.get_multiline_string_size(t, HORIZONTAL_ALIGNMENT_CENTER, r.size.x, s)
		var wort := 0.0
		for w in t.replace("\n", " ").split(" "):
			wort = maxf(wort, fo.get_string_size(w, HORIZONTAL_ALIGNMENT_LEFT, -1, s).x)
		if (m.y <= r.size.y + 1.0 and wort <= r.size.x) or s <= kleinste:
			break
		s -= 1
	draw_multiline_string(fo, Vector2(r.position.x, r.position.y + maxf(0.0, (r.size.y - m.y) * 0.5) + fo.get_ascent(s)), t, HORIZONTAL_ALIGNMENT_CENTER, r.size.x, s, -1, col)


func _gui_input(ev: InputEvent) -> void:
	if gross and ev is InputEventMouseButton and ev.pressed and ev.button_index == MOUSE_BUTTON_LEFT:
		var p: Vector2 = ev.position / k
		for n in FORM:
			if zeile_rect(n).has_point(p) or Geometry2D.is_point_in_polygon(p, _punkte(FORM[n])):
				angetippt.emit(n)
				accept_event()
				return
