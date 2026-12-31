extends Node
## «Maggie und der Bergkristall» (Besitzer, 31.10.2026) – eine Geschichte für Kinder (ca. 12) im Bergtal. Paket S1 «Rahmen».
## Eine Karte im Regal «Geschichten» unter «Spielen» (geschichten.gd). Alles selbst erfunden (nur lose Inspiration: vier Reiche = vier
## Jahreszeiten). Ablauf:
##   Figur wählen (Name + Aussehen) → Einstieg: Spaziergang auf der Alp, Maggie gräbt einen leuchtenden Bergkristall aus,
##   in seinem Licht kurze Bilder der Zukunft → Auswahl der Region (Reihenfolge frei: Herbst, Winter, Frühling, Sommer) →
##   jede Region: Rastplätze (Autosave), Aufgaben der Module, Jahreszeiten-Tor am Ende → nach allen vier: Finale am Gipfel
##   (Bergkapelle, dort ruht der Kristall sicher) → Abspann.
## Gehen: W A S D / Pfeile (Shift = rennen), Maus ziehen = umschauen, Rad = näher / weiter, K = in den Kristall schauen
## (Bild der Zukunft), Esc = Pause. Controller: linker Stick = gehen, rechter Stick = umschauen.
## Erwischt von einem bösen Tier: kurzer Schreck (dunkler, ein Rauschen – kein Schrei, nichts Hartes), dann sicher
## zurück zum letzten Rastplatz; der Kristall bleibt bei dir. MoveEye wird nicht aufgestellt: es ist «einfach dabei»
## und sagt ab und zu, was es jetzt machen würde (moveeye_sagt).
## Speichern: user://maggie/spielstand.json (pro Spielstand: spielstand.gd path_maggie; Name, Aussehen, geschaffte Regionen, Region + letzter Rastplatz, Finale).
## Lite (Quality.lite()): kein Bild-Effekt beim Zukunftsbild (nur Tönung), weniger Teilchen, keine Schatten der Lichter.
##
## API für S2 (maggie_hund.gd / maggie_helfer.gd) und S3 (maggie_gefahr.gd) – Zugriff über main.maggie (oder `story`):
##   region_aktiv() -> String         "herbst" | "winter" | "fruehling" | "sommer" | "" (keine Region läuft: Einstieg, Auswahl,
##                                    Finale; Pause / Zukunftsbild zählen als laufend)
##   spieler_pos() -> Vector3         wo die Spielfigur steht (WELT-Koordinaten, wie main.ground_y / visitors)
##   spieler() -> Node3D              die Figur selbst (actor.gd, controlled) oder null
##   kristall_bei_spieler() -> bool   der Kristall ist bei der Figur (true, sobald Maggie ihn ausgegraben hat)
##   erwischt(von: String)            ein böses Tier hat die Figur erwischt ("wildschwein" | "wolf" | "kraehe" | "viper" …):
##                                    kurzer Schreck, dann sicher zurück zum letzten Rastplatz; der Kristall bleibt. Danach
##                                    ein paar Sekunden Schonzeit (geschuetzt() = true) – in der Zeit nicht nochmals erwischen.
##   geschuetzt() -> bool             gerade erwischt / Schreck läuft / Karte offen / Pause / Film: böse Tiere warten
##   tipp(text: String)               kurzer Tipp unten im Bild (einfache Sprache; schon mit T.t() übersetzt übergeben)
##   moveeye_sagt(text: String)       ein kurzer Satz «MoveEye würde jetzt …» (kindgerecht, keine Technik-Wörter)
##   aufgabe_anmelden(id: String, text: String)   eine Aufgabe der Region (Rätsel, Schutzding …) – nach region_gestartet
##   aufgabe_erledigt(id: String)     die Aufgabe ist geschafft. Sind alle angemeldeten Aufgaben erledigt, leuchtet das
##                                    Jahreszeiten-Tor am Ende der Region; wer hindurchgeht, hat die Region geschafft
##                                    (ohne angemeldete Aufgaben ist das Tor nach 2 s offen). region_fertig(id) geht auch direkt.
##   tor_pos() -> Vector3             wo das Jahreszeiten-Tor der Region steht (Welt)
##   region_fertig(id: String)        die Region ist geschafft -> Freude, Speichern, zurück zur Auswahl der Regionen
##   region_mitte(id: String) -> Vector3   die Mitte einer Region in WELT-Koordinaten auf dem Boden (gilt für die Szene,
##                                    die gerade gebaut ist; jede Region baut das Bergtal neu, mit ihrer Jahreszeit)
##   tal_punkt(x: float, z: float) -> Vector3   Tal-Koordinaten (bergtal.gd: x = Osten, z = Süden) -> Welt, auf dem Boden
##   rastplatz_pos() -> Vector3       der letzte Rastplatz (Welt)
##   zukunftsbild_ort(pos: Vector3, text: String)   ein Ort, den der Kristall als «Bild der Zukunft» zeigen darf (eine
##                                    Gefahr oder ein Weg; text z. B. T.t("Hinter den Felsen warten Wölfe.")) – gilt bis
##                                    zum Ende der Region
##   spieler_setzen(welt_pos: Vector3)  die Figur dorthin setzen (Steinbock trägt dich; Maggie setzt S2 selbst)
##   speichern()                      sofort speichern (nach einem gelösten Rätsel); dabei auch zustand() der Module
##   boese_ablenken(welt_pos, sekunden)   die bösen Tiere laufen dorthin (Fuchs, S2) -> ablenken(pos, secs) der Module (S3)
## Module-Speicher: hat ein Modul zustand() -> Dictionary, wird das beim Autosave (Rastplatz, speichern()) mitgespeichert
##   und beim Weiterspielen mit laden(d) bzw. lade(d) zurückgegeben; neu() (wenn vorhanden) beim Neubeginn.
## Sperren: hat ein Modul sperren() -> [[welt_pos, radius], …], hält der Rahmen die Figur aus diesen Kreisen heraus.
## Tasten: der Rahmen nimmt W A S D, Pfeile, Shift, K, Esc; die Module (Kinder dieses Knotens) bekommen jede Taste zuerst
##   (S3: B = Schutzding benutzen); Maggies Knöpfe sind am Bildschirm.
##   signal szene_bereit(art)         das Bergtal ist (neu) gebaut und die Figur steht dort: art = "einstieg" | Region-id |
##                                    "finale" (S2: Maggie neben die Figur setzen)
##   signal region_gestartet(id)      eine Region beginnt (Szene fertig gebaut, Figur am ersten / letzten Rastplatz)
##   signal region_beendet(id)        die Region ist vorbei (geschafft oder verlassen): eigene Knoten der Region entfernen
##   signal einstieg_graben(pos)      der Einstieg: Maggie soll bei pos graben (S2 lässt den Hund hinlaufen und graben)
##   signal geschichte_beendet()      die Geschichte wurde verlassen oder ist fertig (alles aufräumen)
## Module: gibt es res://scripts/maggie_hund.gd oder maggie_gefahr.gd (maggie_helfer.gd legt der Hund selbst an), wird jedes beim Start der
## Geschichte angelegt (als Kind dieses Knotens, wenn es ein Node ist); vorher werden (wenn vorhanden) die Variablen
## `main` und `story` gesetzt. Beim Beenden werden sie wieder entfernt.
## Vorführmodus (Besitzer 31.10.2026, maggie_vorfuehrung.gd): `demo` = true -> eigener Spielstand user://maggie/vorfuehrung.json
##   (die Spielstände des Besitzers bleiben unberührt), der Autopilot `vf` lenkt die Figur (_steer), die Kamera (_cam) und die Tasten.
## Test / Fernsteuerung: /control {"action": "maggie", "do": "info" | "open" | "start" (name, look) | "region" (id) |
##   "aufgabe" (id, text) | "erledigt" (id) | "fertig" | "erwischt" (von) | "zukunft" | "finale" | "rast" (i) | "gehe" (x, z
##   = Welt) | "pause" | "weiter" | "stop" | "reset"}

const Pads = preload("res://scripts/pads.gd")   # die eine Controller-Liste, ohne SpaceMouse
const SmSpiel = preload("res://scripts/spacemouse_spiel.gd")   # Hinweise mit den Tasten der SpaceMouse (Nr. sim-76)
const AnimKamera = preload("res://scripts/anim_kamera.gd")
const T = preload("res://scripts/i18n.gd")
const UI = preload("res://scripts/ui_style.gd")
const KF = preload("res://scripts/kacheln_fenster.gd")
const GA = preload("res://scripts/geschichten_anzeigen.gd")   # Nr. sim-62: beim «Gamen» nur zeigen, was nötig ist
const Pause = preload("res://scripts/spiel_pause.gd")
const Welt = preload("res://scripts/maggie_welt.gd")
const Spieltest = preload("res://scripts/spieltest.gd")   # Haken für den Spieltest-Assistenten (nichts, solange er aus ist)
const ActorS = preload("res://scripts/actor.gd")
const Figur = preload("res://scripts/figur.gd")

signal szene_bereit(art: String)
signal region_gestartet(id: String)
signal region_beendet(id: String)
signal einstieg_graben(pos: Vector3)
signal geschichte_beendet()

const REGIONEN := ["herbst", "winter", "fruehling", "sommer"]
# the middle of every region (valley coordinates x, z of bergtal.gd)
const MITTE := {"herbst": Vector2(-640, -200), "winter": Vector2(590, 360), "fruehling": Vector2(-120, -250), "sommer": Vector2(-530, 480)}
const SAVE_FILE := "user://maggie/spielstand.json"
const MODULES := ["res://scripts/maggie_hund.gd", "res://scripts/maggie_gefahr.gd", "res://scripts/geschichten_faden.gd", "res://scripts/maggie_zwei.gd",
		"res://scripts/maggie_spiel.gd"]   # (maggie_helfer.gd baut maggie_hund.gd selbst; maggie_spiel.gd: wie das erste Spiel, 29.11.2026)
const COLS := ["red", "orange", "navy", "olive", "brown", "grey", "white", "black"]
const COL_NAMES := {"red": "Rot", "orange": "Orange", "navy": "Dunkelblau", "olive": "Olivgrün", "brown": "Braun", "grey": "Grau",
		"white": "Weiss", "black": "Schwarz"}
const TIERE := {"wildschwein": "Ein Wildschwein", "wolf": "Ein Wolf", "kraehe": "Der Krähenschwarm", "viper": "Eine Viper"}
const WALK := ["intro_walk", "region", "finale_walk"]
const REST_R := 5.0                   # a rest place counts as reached closer than this (m)
const TOR_R := 2.0
const ZK_PAUSE := 35.0                # the crystal needs a rest between two pictures of the future (s)

var main
var running := false                  # the story is on (from the start of the walk to the end)
var phase := ""                       # "" | figur | reise | intro | intro_walk | intro_dig | auswahl | region | schreck | film |
                                      # pause | geschafft | finale | finale_walk | finale_cut | abspann | ende
var region := ""
var player: Node3D = null
var has_crystal := false
var S := {}                           # the saved state
var _seq := 0                         # +1 on every new stage: old timers stop
var _root: Node3D = null              # the things of the stage (rest places, gate, chapel …)
var _proot: Node3D = null             # the figure
var _crystal: Node3D = null
var _crystal_on_player := false
var _rests: Array = []                # [{pos, node, reached}]
var _last_rest := 0
var _rest := Vector3.ZERO
var _tor: Node3D = null
var _tor_p := Vector3.ZERO
var _tor_open := false
var _tor_check_at := 0.0
var _beam: MeshInstance3D = null
var _tasks := {}                      # id -> {text, done}
var _task_order: Array = []
var _safe_until := 0.0
var _zk_orte: Array = []              # [pos, text]
var _zk_i := 0
var _zk_ready_at := 0.0
var _modules: Array = []
var _saved := {}
var _dig_p := Vector3.ZERO
var _chapel: Node3D = null
var _me_next := 0.0
var _region_t0 := 0.0
var _resume_phase := ""
var _resume_card: PanelContainer = null   # the card under the pause (Esc on a card): back on «Weiter»
var _resume_frozen := false
const NO_PAUSE := ["", "figur", "reise", "film", "abspann", "pause", "intro_dig", "finale_cut", "schreck"]
var _cam_fix = null                   # tests: Transform3D of a fixed view (/control maggie kamera), null = follow the figure
var demo := false                     # Vorführmodus: own save file, the autopilot plays (maggie_vorfuehrung.gd)
var vf = null                         # maggie_vorfuehrung.gd while a Vorführung runs
const DEMO_FILE := "user://maggie/vorfuehrung.json"
# camera
var cam_yaw := 0.0
var cam_pitch := 0.42
var cam_dist := 6.5
var _drag_t := -10.0
var _shots: Array = []                # film: [{at, look, fly, hold, text}]
var _shot_i := 0
var _shot_t := 0.0
var _shot_from := Transform3D.IDENTITY
var _shot_cb := Callable()
var _film_back := false
var _film_prev := ""
# ui
var _layer: CanvasLayer = null
var _ui: Control = null
var _card: PanelContainer = null
var _hud: Control = null
var _hud_box: PanelContainer = null
var _pause_btn: Button = null         # «II» oben rechts (nur beim Gamen)
var _hud_title: Label = null
var _hud_tasks: Label = null
var _hud_goal: Label = null
var _arrow: Control = null
var _tipp: Label = null
var _tipp_until := 0.0
var _me_box: PanelContainer = null
var _me_lbl: Label = null
var _me_until := 0.0
var _help: Label = null
var _help_griff = null               # 29.11.2026: legende.gd - die Hilfezeile unten rechts verschieben / ✕ / «Legende»
var _kbtn: Button = null
var _fade: ColorRect = null
var _fade_lbl: Label = null
var _zk_fx: ColorRect = null
var _zk_lbl: Label = null
var _credits: Control = null
var _snd: AudioStreamPlayer = null
var _streams := {}


class Arrow:
	extends Control
	var ang := 0.0
	var col := Color(1, 1, 1)

	func _draw() -> void:
		var c := size / 2.0
		var pts := PackedVector2Array([Vector2(0, -16), Vector2(11, 10), Vector2(0, 4), Vector2(-11, 10)])
		var out := PackedVector2Array()
		for p in pts:
			out.append(c + p.rotated(ang))
		draw_colored_polygon(out, col)
		draw_polyline(out + PackedVector2Array([out[0]]), Color(0, 0, 0, 0.7), 2.0)


class Eye:
	extends Control

	func _draw() -> void:
		var c := size / 2.0
		var pts := PackedVector2Array()
		for i in range(24):
			var a := i * TAU / 24.0
			pts.append(c + Vector2(cos(a) * 16.0, sin(a) * 9.0 * pow(absf(sin(a)), 0.4)))
		draw_colored_polygon(pts, Color(0.9, 0.94, 1.0))
		draw_circle(c, 6.0, Color(0.23, 0.55, 1.0))
		draw_circle(c, 2.6, Color(0.02, 0.04, 0.08))


func _ready() -> void:
	process_priority = 50                 # after main: the camera of the window is ours while walking
	_load()


# =======================================================================================================================
# API (S2 / S3)
# =======================================================================================================================
func _bt():
	if main == null or main.scenes == null:
		return null
	return main.scenes.data.get("bergtal", null)


func tal_punkt(x: float, z: float) -> Vector3:
	var bt = _bt()
	if bt == null:
		return Vector3(x, 0.0, z)
	var p: Vector3 = bt.WG(x, z)
	p.y = main.ground_y(p.x, p.z)
	return p


func region_mitte(id: String) -> Vector3:
	var m: Vector2 = MITTE.get(id, Vector2.ZERO)
	return tal_punkt(m.x, m.y)


func region_aktiv() -> String:
	return region if running else ""


func spieler() -> Node3D:
	return player if player != null and is_instance_valid(player) else null


func spieler_pos() -> Vector3:
	var p := spieler()
	return p.global_position if p != null else Vector3.ZERO


func kristall_bei_spieler() -> bool:
	return running and has_crystal


func geschuetzt() -> bool:
	return not running or phase not in WALK or main.now() < _safe_until


func rastplatz_pos() -> Vector3:
	return _rest


func tor_pos() -> Vector3:
	return _tor_p


func tipp(text: String) -> void:
	if _tipp == null or not running:                     # (Paket «Dauer»: nach dem Verlassen blieb ein Tipp im Bild stehen)
		return
	_tipp.text = text
	_texte_ort()
	_tipp.visible = true
	_tipp_until = main.now() + clampf(3.0 + text.length() * 0.06, 5.0, 11.0)


func moveeye_sagt(text: String) -> void:
	if _me_lbl == null or not running:
		return
	_me_lbl.text = text
	_texte_ort()
	_me_box.visible = true
	_me_until = main.now() + clampf(3.0 + text.length() * 0.07, 6.0, 12.0)
	_me_next = maxf(_me_next, main.now() + 45.0)


func zukunftsbild_ort(pos: Vector3, text: String) -> void:
	for z in _zk_orte:
		if (z[0] as Vector3).distance_to(pos) < 3.0:
			z[1] = text
			return
	_zk_orte.append([pos, text])


func aufgabe_anmelden(id: String, text: String) -> void:
	if not _tasks.has(id):
		_task_order.append(id)
	_tasks[id] = {"text": text, "done": bool(_tasks.get(id, {}).get("done", false))}
	_paint_tasks()


func aufgabe_erledigt(id: String) -> void:
	if not _tasks.has(id):
		_tasks[id] = {"text": id, "done": true}
		_task_order.append(id)
	_tasks[id]["done"] = true
	_paint_tasks()


func erwischt(von: String) -> void:
	var z = get_node_or_null("maggie_zwei")             # zwei Spieler: der andere kann retten (maggie_zwei.gd)
	if z != null and z.faengt(von):
		return
	_schreck(von)                                  # (no await here: S3 calls this through callv)


func _schreck(von: String) -> void:
	if not running or phase not in ["region", "finale_walk", "intro_walk"] or main.now() < _safe_until:
		return
	var sq := _seq
	phase = "schreck"
	_safe_until = main.now() + 9.0
	_freeze(true)
	S["erwischt"] = int(S.get("erwischt", 0)) + 1
	Spieltest.ereignis("maggie", "erwischt", {"von": von})                    # Spieltest: erwischt
	_play("whoosh")
	_fade_lbl.text = T.t("Puh, das war knapp!") + "\n\n" + T.t("%s wollte den Kristall. Maggie bellt laut – und ihr lauft schnell zurück zum Rastplatz.",
			[T.t(TIERE.get(von, "Ein wildes Tier"))])
	var tw := create_tween()
	tw.tween_property(_fade, "color:a", 0.86, 0.35)
	tw.parallel().tween_property(_fade_lbl, "modulate:a", 1.0, 0.35)
	await get_tree().create_timer(2.4).timeout
	if sq != _seq or not running:
		return
	_place_player(_rest)
	_cam_snap()
	var tw2 := create_tween()
	tw2.tween_property(_fade, "color:a", 0.0, 0.9)
	tw2.parallel().tween_property(_fade_lbl, "modulate:a", 0.0, 0.5)
	await tw2.finished
	if sq != _seq or not running or phase != "schreck":
		return
	phase = "finale_walk" if str(S.get("region", "")) == "finale" else ("region" if region != "" else "intro_walk")
	_freeze(false)
	_safe_until = main.now() + 5.0
	moveeye_sagt(T.t(_pick(Welt.MOVEEYE["erwischt"])))


func spieler_setzen(welt_pos: Vector3) -> void:
	_place_player(welt_pos)


func speichern() -> void:
	_modules_save()
	_save()


func boese_ablenken(welt_pos: Vector3, sekunden: float) -> void:
	for m in _modules:
		if is_instance_valid(m) and m.has_method("ablenken"):
			m.ablenken(welt_pos, sekunden)


func _mod_key(m) -> String:
	var sc = m.get_script()
	return str(sc.resource_path.get_file().get_basename()) if sc != null else ""


func _modules_save() -> void:
	var d := {}
	for m in _modules:
		if is_instance_valid(m) and m.has_method("zustand"):
			d[_mod_key(m)] = m.zustand()
	S["module"] = d


func _modules_load() -> void:
	var d: Dictionary = S.get("module", {}) if S.get("module", {}) is Dictionary else {}
	for m in _modules:
		if not is_instance_valid(m):
			continue
		var k := _mod_key(m)
		if not d.has(k):
			if m.has_method("neu"):
				m.neu()
			elif m.has_method("laden"):
				m.laden({})
			elif m.has_method("lade"):
				m.lade({})
			continue
		if m.has_method("laden"):
			m.laden(d[k])
		elif m.has_method("lade"):
			m.lade(d[k])


func _modules_pause(on: bool) -> void:
	for m in _modules:
		if is_instance_valid(m) and m.has_method("pause"):
			m.pause(on)


func _sperren() -> void:
	var a = spieler()
	if a == null:
		return
	for m in _modules:
		if not is_instance_valid(m) or not m.has_method("sperren"):
			continue
		for e in m.sperren():
			var c: Vector3 = e[0]
			var r := float(e[1]) + 0.3
			var dv := Vector2(a.position.x - c.x, a.position.z - c.z)
			if dv.length() < r:
				var n := dv.normalized() if dv.length() > 0.01 else Vector2(1, 0)
				a.position.x = c.x + n.x * r
				a.position.z = c.z + n.y * r


func region_fertig(id: String) -> void:
	if not running or id != region or region == "":
		return
	Spieltest.ereignis("maggie", "ende", {"ergebnis": "fertig"})              # Spieltest: Region fertig
	_seq += 1
	phase = "geschafft"
	_freeze(true)
	var done: Array = S.get("done", [])
	if not (id in done):
		done.append(id)
	S["done"] = done
	S["region"] = ""
	S["rest"] = 0
	var mins := int((main.now() - _region_t0) / 60.0)
	var times: Dictionary = S.get("minutes", {})
	times[id] = int(times.get(id, 0)) + mins
	S["minutes"] = times
	_modules_save()
	_save()
	_play("fanfare")
	region_beendet.emit(id)
	var r: Dictionary = Welt.REG[id]
	region = ""
	_clear_stage_things()
	_hud.visible = false
	var v := _new_card(T.t("Geschafft!"), r["col"])
	_text(v, T.t(str(r["done"])), 17)
	var left := 4 - done.size()
	if left > 0:
		_text(v, T.t("Noch %d Jahreszeiten – dann geht es hinauf zum Gipfel.", [left]) if left > 1 else T.t("Noch eine Jahreszeit – dann geht es hinauf zum Gipfel."), 14, UI.MUT)
	else:
		_text(v, T.t("Alle vier Jahreszeiten sind geschafft! Jetzt bringst du den Kristall hinauf zur Bergkapelle."), 15, UI.GRN)
	var row := _row(v)
	_button(row, T.t("Weiter"), _choose_card, true)


# =======================================================================================================================
# state
# =======================================================================================================================
func _file() -> String:
	if demo:
		return DEMO_FILE                                   # Vorführung: never the owner's Spielstände (spielstand.gd)
	return preload("res://scripts/spielstand.gd").path_maggie()   # Geschichten-Menü: per Spielstand (place 1 = SAVE_FILE)


func _load() -> void:
	S = {}
	if FileAccess.file_exists(_file()):
		var d = JSON.parse_string(FileAccess.get_file_as_string(_file()))
		if d is Dictionary:
			S = d


func _save() -> void:
	DirAccess.make_dir_recursive_absolute(_file().get_base_dir())
	var f := FileAccess.open(_file(), FileAccess.WRITE)
	if f != null:
		f.store_string(JSON.stringify(S))
		f.close()


func done_count() -> int:
	return (S.get("done", []) as Array).size()


func _pick(a: Array) -> String:
	return str(a[randi() % a.size()]) if not a.is_empty() else ""


func info() -> Dictionary:
	var p := spieler_pos()
	var tasks := []
	for id in _task_order:
		tasks.append({"id": id, "text": _tasks[id]["text"], "done": _tasks[id]["done"]})
	var rs := []
	for r in _rests:
		rs.append(bool(r["reached"]))
	return {"ok": true, "running": running, "phase": phase, "region": region, "has_crystal": has_crystal, "save": S,
			"player": [snappedf(p.x, 0.1), snappedf(p.y, 0.1), snappedf(p.z, 0.1)], "rests": rs, "last_rest": _last_rest,
			"tor": [snappedf(_tor_p.x, 0.1), snappedf(_tor_p.z, 0.1)], "tor_open": _tor_open, "tasks": tasks,
			"zukunft_orte": _zk_orte.size(), "modules": _modules.size(), "geschuetzt": geschuetzt(), "scene": main.scene,
			"ziel": _goal_info(),
			"lite": Welt.lite()}


# (the card under «Spielen» → «Geschichten» is drawn by geschichten.gd: fortschritt(), weiter(), beginnen(), figur())


# =======================================================================================================================
# start: the common start of all stories (geschichten.gd: Spielstand → Figur), or go on
# =======================================================================================================================
func _demo_weg() -> void:
	"""a real start from «Spielen» while a Vorführung runs: the Vorführung ends first"""
	if demo and vf != null and is_instance_valid(vf):
		vf.beenden("abgebrochen")


func open() -> void:
	_demo_weg()
	_ensure_ui()
	if main.mehr != null:
		main.mehr.close_menu()
	if running:
		if phase in WALK:
			_pause()
		return
	_load()
	if not bool(S.get("intro", false)):
		_common_start()
	else:
		_continue_card()


func _common_start() -> void:
	"""Geschichten-Menü (Besitzer 31.10.2026): the same start for every story - Spielstand, then the figure (geschichten.gd)"""
	_close_cards()
	var rg = main.spielbereich.regal if main.spielbereich != null else null
	if rg != null:
		rg.open_start("maggie", "neu")
	else:
		beginnen(T.t("Du"), {})


func _continue_card() -> void:
	phase = "figur"
	var v := _new_card(T.t("Maggie und der Bergkristall"), Color(0.62, 0.85, 1.0))
	if bool(S.get("finale", false)):
		_text(v, T.t("Du hast die Geschichte schon geschafft – der Kristall ruht in der Bergkapelle. Willst du nochmals von vorne beginnen?"))
	else:
		_text(v, T.t("Schön, bist du wieder da, %s! %d von 4 Jahreszeiten sind geschafft.", [str(S.get("name", "")), done_count()]))
		var rg := str(S.get("region", ""))
		if Welt.REG.has(rg):
			_text(v, T.t("Du warst im %s, beim Rastplatz %d.", [T.t(str(Welt.REG[rg]["name"])), int(S.get("rest", 0)) + 1]), 14, UI.MUT)
	var row := _row(v)
	if not bool(S.get("finale", false)):
		_button(row, T.t("Weiter spielen"), _resume, true)
	_button(row, T.t("Neu beginnen"), _common_start, bool(S.get("finale", false)))
	_button(row, T.t("Schliessen"), _close_cards)


func beginnen(nm: String, look: Dictionary) -> void:
	"""the common start is done (geschichten.gd): a new story with this figure, from the very beginning"""
	_demo_weg()
	_load()
	nm = nm.strip_edges().left(16)
	S = {"name": nm if nm != "" else T.t("Du"), "look": look if not look.is_empty() else {"col": "red", "size": "", "build": "", "hat": "", "pack": true},
			"started": int(main.now())}
	_save()
	if running:
		stop()
	_ensure_ui()
	_start()
	_start_intro()


func figur() -> Dictionary:
	"""name and look saved last (the common start shows them again)"""
	_load()
	return {"name": str(S.get("name", "")), "look": (S.get("look", {}) as Dictionary).duplicate() if S.get("look", {}) is Dictionary else {}}


func fortschritt() -> Dictionary:
	"""Geschichten-Menü: {pct, where, started, done} of the active Spielstand"""
	if not running:
		_load()
	var n := done_count()
	var pct := 0
	if bool(S.get("finale", false)):
		pct = 100
	elif bool(S.get("intro", false)):
		pct = 10 + n * 20
	var where := ""
	var rg := region if running and region != "" else str(S.get("region", ""))
	if bool(S.get("finale", false)):
		where = T.t("Geschafft")
	elif Welt.REG.has(rg):
		where = T.t(str(Welt.REG[rg]["name"]))
	elif rg == "finale":
		where = T.t("Finale am Gipfel")
	elif bool(S.get("intro", false)):
		where = T.t("%d von 4 Jahreszeiten", [n])
	elif running:
		where = T.t("Einstieg auf der Alp")
	return {"pct": pct, "where": where, "started": bool(S.get("intro", false)) or running, "done": bool(S.get("finale", false))}


func weiter() -> void:
	"""«Weiterspielen» on the card: straight back into the story (running: the pause menu)"""
	_demo_weg()
	_ensure_ui()
	if main.mehr != null:
		main.mehr.close_menu()
	if running:
		if phase in WALK:
			_pause()
		return
	_load()
	if bool(S.get("intro", false)) and not bool(S.get("finale", false)):
		_resume()
	else:
		open()


func _resume() -> void:
	_start()
	var rg := str(S.get("region", ""))
	has_crystal = true
	if Welt.REG.has(rg):
		_start_region(rg, int(S.get("rest", 0)))
	elif rg == "finale":
		_start_finale()
	else:
		_choose_card()


func _start() -> void:
	"""the story takes the world: keep what it changes"""
	if running:
		return
	_ensure_ui()
	running = true
	_saved = {"hour": main.hour(), "speed": main.speed, "weather": main.weather, "auto": main.auto_visitors, "bt_events": main.bt_events,
			"bt_season": main.bt_season, "bt_spot": main.bt_spot, "bt_free": (main.bt_free as Array).duplicate(), "bt_bed": main.bt_bed,
			"scene": main.scene, "panel": main.ui_root.visible}
	main.auto_visitors = false
	main.bt_events = false
	main.show_panel(false)
	if main.explore != null and main.explore.on:
		main.explore.set_on(false)
	_root = Node3D.new()
	_root.name = "MaggieWelt"
	add_child(_root)
	_proot = Node3D.new()
	_proot.name = "MaggieFigur"
	add_child(_proot)
	_load_modules()
	_modules_load()


func _load_modules() -> void:
	for path in MODULES:
		if not ResourceLoader.exists(path):
			continue
		var scr = load(path)
		if scr == null:
			continue
		var m = scr.new()
		if "main" in m:
			m.main = main
		if "story" in m:
			m.story = self
		if demo and "eigene_datei" in m:
			m.eigene_datei = false                      # Vorführung: maggie_gefahr.gd writes no file of its own
		if m is Node:
			m.name = path.get_file().get_basename()           # S2 / S3 finden sich so (has_node("maggie_hund"))
			add_child(m)
		_modules.append(m)


func stop() -> void:
	"""leave the story: everything back as before (the progress stays saved)"""
	_cam_fix = null
	if not running:
		_close_cards()
		return
	_seq += 1
	if region != "":
		region_beendet.emit(region)
	region = ""
	geschichte_beendet.emit()
	for m in _modules:
		if m is Node and is_instance_valid(m):
			(m as Node).queue_free()
	_modules.clear()
	running = false
	phase = ""
	has_crystal = false
	_crystal = null
	_crystal_on_player = false
	if _root != null:
		_root.queue_free()
	if _proot != null:
		_proot.queue_free()
	_root = null
	_proot = null
	player = null
	_rests.clear()
	_tor = null
	_chapel = null
	_beam = null
	_shots.clear()
	_close_cards()
	if _hud != null:
		_hud.visible = false
	if _tipp != null:
		_tipp.visible = false
	if _me_box != null:
		_me_box.visible = false
	if _zk_fx != null:
		_zk_fx.visible = false
	if _credits != null:
		_credits.queue_free()
		_credits = null
	_fade.color.a = 0.0
	_fade_lbl.modulate.a = 0.0
	main.auto_visitors = bool(_saved.get("auto", true))
	main.bt_events = bool(_saved.get("bt_events", true))
	main.weather = str(_saved.get("weather", "clear"))
	main.bt_season = str(_saved.get("bt_season", "auto"))
	main.bt_spot = str(_saved.get("bt_spot", "huette"))
	main.bt_free = _saved.get("bt_free", [])
	main.bt_bed = str(_saved.get("bt_bed", "tent"))
	main.set_hour(float(_saved.get("hour", 12.0)))
	main._set_speed(float(_saved.get("speed", 1.0)))
	var sc := str(_saved.get("scene", main.scene))
	if sc != "" and (sc != main.scene or sc == "bergtal"):
		main.set_scene(sc)
	if bool(_saved.get("panel", true)):
		main.show_panel(true)


# =======================================================================================================================
# building a stage: the Bergtal with a season, the spot of MoveEye at the first rest place
# =======================================================================================================================
func _build_stage(season: String, spot: Vector2, hour: float, weather: String, art: String) -> bool:
	_seq += 1
	var sq := _seq
	phase = "reise"
	_hud.visible = false
	var v := _new_card(T.t("Unterwegs …"), Color(0.62, 0.85, 1.0), 460)
	_text(v, T.t("Einen Moment – das Tal wird vorbereitet."), 15, UI.MUT)
	await get_tree().process_frame
	await get_tree().process_frame
	if sq != _seq or not running:
		return false
	_clear_stage_things()
	main.bt_season = season
	main.bt_spot = "frei"
	main.bt_free = [spot.x, spot.y, 0.0]
	main.bt_bed = "tent"
	main.set_scene("bergtal")
	await get_tree().process_frame
	if sq != _seq or not running:
		return false
	if _bt() == null:
		main.start_info = T.t("Das Bergtal fehlt – die Geschichte braucht die Szene Bergtal.")
		stop()
		return false
	main.weather = weather
	main.set_hour(hour)
	main._set_speed(0.0)
	_clear_card()
	_ensure_player(tal_punkt(spot.x, spot.y) + Vector3(-2.0, 0, 3.5))
	_cam_snap()
	szene_bereit.emit(art)
	return true


func _clear_stage_things() -> void:
	if _root != null:
		for c in _root.get_children():
			if c != _crystal:
				c.queue_free()
	_rests.clear()
	_tor = null
	_tor_open = false
	_chapel = null
	_beam = null
	_tasks.clear()
	_task_order.clear()
	_zk_orte.clear()
	_zk_i = 0


func _ensure_player(at: Vector3) -> void:
	if spieler() == null:
		var a = ActorS.new()
		a.controlled = true
		var lk: Dictionary = S.get("look", {}) if S.get("look", {}) is Dictionary else {}
		a.look = lk.duplicate()
		a.look["pack"] = true
		a.player_color = Figur.LOOK_COLS.get(str(lk.get("col", "red")), Figur.LOOK_COLS["red"])
		a.schoen_neu = func(): _schoen_neu(a)            # figur_pflicht.gd: Menschen-Paket nachgeladen -> schöne Figur
		_proot.add_child(a)
		a.setup(main, "person", at, at + Vector3(0, 0, -1), 1.5)
		player = a
	_place_player(at)
	if has_crystal:
		_crystal_to_player()


func _schoen_neu(a) -> void:
	"""figur_pflicht.gd: das Menschen-Paket ist da - die Spielfigur am selben Ort als MakeHuman neu (Richtung, Halt bleiben)"""
	if spieler() != a or a.get_parent() == null:
		return
	var at: Vector3 = a.position
	var hd := float(a.heading)
	var fr: bool = a.frozen
	a.get_parent().remove_child(a)
	a.queue_free()
	player = null
	_ensure_player(at)
	var b = spieler()
	if b != null:
		b.heading = hd
		b.rotation.y = hd
		b.frozen = fr


func _place_player(at: Vector3) -> void:
	var a = spieler()
	if a == null:
		return
	at.y = main.ground_y(at.x, at.z)
	a.position = at
	a.cur_speed = 0.0
	a.ctl_move = Vector2.ZERO


func _freeze(on: bool) -> void:
	var a = spieler()
	if a != null:
		a.frozen = on
		a.ctl_move = Vector2.ZERO


func _crystal_to_player() -> void:
	if _crystal == null or not is_instance_valid(_crystal):
		_crystal = Welt.crystal(1.0)
		_root.add_child(_crystal)
	_crystal_on_player = true


# =======================================================================================================================
# the start: a walk with Maggie on the Alp – Maggie digs out the crystal
# =======================================================================================================================
func _start_intro() -> void:
	has_crystal = false
	var ok: bool = await _build_stage("herbst", Welt.INTRO_SPOT, 17.3, "clear", "einstieg")
	if not ok:
		return
	_dig_p = tal_punkt(Welt.INTRO_DIG.x, Welt.INTRO_DIG.y)
	_beam = Welt.beam(Color(0.62, 0.85, 1.0))
	_root.add_child(_beam)
	_beam.position = _dig_p + Vector3(0, 35, 0)
	phase = "intro"
	_freeze(true)
	var v := _new_card(T.t("Ein Abendspaziergang"), Color(0.62, 0.85, 1.0))
	_text(v, T.t("Ein ruhiger Herbstabend auf der Alp. Du gehst mit Maggie spazieren, eurem kleinen Hund. MoveEye ist auch mit dabei."), 16)
	_text(v, T.t("Plötzlich bleibt Maggie stehen. Sie schnuppert … und rennt los!"), 16)
	_text(v, T.t("Gehen: W A S D oder Pfeiltasten · Shift = rennen · Maus ziehen = umschauen · Esc = Pause"), 13, UI.MUT)
	var row := _row(v)
	_button(row, T.t("Maggie folgen"), func():
		_clear_card()
		phase = "intro_walk"
		_freeze(false)
		_hud.visible = true
		_hud_title.text = T.t("Ein Abendspaziergang")
		_hud_tasks.text = ""
		einstieg_graben.emit(_dig_p)
		tipp(T.t("Folge Maggie! Sie hat etwas gerochen – dort, wo das Licht leuchtet."))
		moveeye_sagt(T.t(_pick(Welt.MOVEEYE["einstieg"]))), true)


func _dig() -> void:
	var sq := _seq
	phase = "intro_dig"
	_freeze(true)
	tipp(T.t("Maggie gräbt und gräbt …"))
	var d := Welt.dirt()
	_root.add_child(d)
	d.position = _dig_p + Vector3(0, 0.1, 0)
	d.emitting = true
	await get_tree().create_timer(2.6).timeout
	if sq != _seq:
		return
	d.emitting = false
	_crystal = Welt.crystal(1.6)
	_root.add_child(_crystal)
	_crystal.position = _dig_p + Vector3(0, -0.3, 0)
	var sp := Welt.sparkles(Color(0.7, 0.9, 1.0))
	_crystal.add_child(sp)
	sp.emitting = true
	_play("chime")
	var tw := create_tween()
	tw.tween_property(_crystal, "position", _dig_p + Vector3(0, 1.1, 0), 1.8).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
	tipp(T.t("Ein Bergkristall! Er leuchtet ganz von selbst."))
	await get_tree().create_timer(2.6).timeout
	if sq != _seq:
		return
	_crystal.queue_free()
	_crystal = null
	has_crystal = true
	_crystal_to_player()
	if _beam != null:
		_beam.visible = false
	# the first pictures of the future: the four valleys and the summit
	var shots := []
	for id in Welt.ORDER:
		var c := region_mitte(id)
		shots.append({"look": c, "at": c + Vector3(80, 60, 80), "fly": 1.8, "hold": 2.8,
				"text": T.t(str(Welt.REG[id]["short"]))})
	var g := tal_punkt(Welt.CHAPEL.x, Welt.CHAPEL.y)
	shots.append({"look": g, "at": g + Vector3(40, 30, -30), "fly": 1.8, "hold": 3.2,
			"text": T.t("Ganz oben am Gipfel steht eine kleine Bergkapelle. Dort ist der Kristall sicher.")})
	_film(shots, T.t("Im Licht des Kristalls siehst du Bilder der Zukunft …"), _story_card)


func _story_card() -> void:
	phase = "intro"
	_freeze(true)
	S["intro"] = true
	_save()
	var v := _new_card(T.t("Der Bergkristall"), Color(0.62, 0.85, 1.0))
	_text(v, T.t("In seinem Licht sieht man kurze Bilder der Zukunft. Darum darf der Kristall nicht in falsche Hände geraten."), 16)
	_text(v, T.t("Böse Tiere wollen ihn haben. Bring ihn mit Maggie durch alle vier Jahreszeiten hinauf zur Bergkapelle am Gipfel. Dort ruht er sicher."), 16)
	_text(v, T.t("Die Reihenfolge darfst du selbst wählen. Wenn dich ein Tier erwischt, ist das nicht schlimm: Du kommst zurück zum letzten Rastplatz, und der Kristall bleibt bei dir."), 14, UI.MUT)
	_text(v, T.t("Drück K, um in den Kristall zu schauen – er zeigt dir dann eine Gefahr oder einen Weg."), 14, UI.MUT)
	var row := _row(v)
	_button(row, T.t("Wohin zuerst?"), _choose_card, true)


# =======================================================================================================================
# choose the region (free order) – and the summit after all four
# =======================================================================================================================
func _choose_card() -> void:
	phase = "auswahl"
	_freeze(true)
	_hud.visible = false
	var done: Array = S.get("done", [])
	var v := _new_card(T.t("Wohin gehst du?"), Color(0.62, 0.85, 1.0), 660)
	_text(v, T.t("Jede Jahreszeit ist ein eigenes Tal mit eigenen Gefahren. Wohin willst du zuerst?"), 15)
	var g := GridContainer.new()
	g.columns = 2
	g.add_theme_constant_override("h_separation", 10)
	g.add_theme_constant_override("v_separation", 10)
	v.add_child(g)
	for id in Welt.ORDER:
		var r: Dictionary = Welt.REG[id]
		var b := Button.new()
		var ok: bool = id in done
		b.text = T.t(str(r["name"])) + ("   ✓" if ok else "") + "\n" + T.t(str(r["short"]))
		b.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		b.custom_minimum_size = Vector2(305, 74)
		b.alignment = HORIZONTAL_ALIGNMENT_LEFT
		b.disabled = ok
		if not ok:
			var sb := UI.box(UI.PANEL2, r["col"], 10, 8, 2)
			b.add_theme_stylebox_override("normal", sb)
		var rid: String = id
		b.pressed.connect(func(): _start_region(rid, 0))
		g.add_child(b)
	_text(v, T.t("%d von 4 geschafft", [done.size()]), 13, UI.MUT)
	var row := _row(v)
	var fb := _button(row, T.t("Zum Gipfel"), _start_finale, done.size() >= 4)
	fb.disabled = done.size() < 4
	fb.tooltip_text = T.t("Erst wenn alle vier Jahreszeiten geschafft sind.")
	_button(row, T.t("Speichern und beenden"), stop)


# =======================================================================================================================
# a region
# =======================================================================================================================
func _start_region(id: String, rest_i: int) -> void:
	var r: Dictionary = Welt.REG[id]
	S["region"] = id
	S["rest"] = rest_i
	_save()
	var rs: Array = r["rests"]
	var ok: bool = await _build_stage(id, rs[0], float(r["hour"]), str(r["weather"]), id)
	if not ok:
		return
	var sq := _seq
	region = id
	_region_t0 = main.now()
	var zw = get_node_or_null("maggie_zwei")
	Spieltest.ereignis("maggie", "start", {"einheit": str(r["name"]), "id": id, "spieler": zw.spieler_zahl() if zw != null else 1})     # Spieltest: Region gestartet
	Spieltest.ereignis("maggie", "ort", {"name": str(r["name"])})
	var col: Color = r["col"]
	for i in range(rs.size()):
		var p := tal_punkt((rs[i] as Vector2).x, (rs[i] as Vector2).y)
		var mp := p + (Vector3(-3.5, 0, -1.0) if i == 0 else Vector3.ZERO)      # (the first one: beside the tent and MoveEye)
		mp.y = main.ground_y(mp.x, mp.z)
		var n := Welt.rest_place(i + 1, col)
		_root.add_child(n)
		n.position = mp
		_rests.append({"pos": mp, "node": n, "reached": i <= rest_i})
		if i <= rest_i:
			Welt.rest_lit(n, col)
	_last_rest = clampi(rest_i, 0, rs.size() - 1)
	_rest = _rests[_last_rest]["pos"] + Vector3(1.5, 0, 2.0)
	var tz: Vector2 = r["tor"]
	_tor_p = tal_punkt(tz.x, tz.y)
	_tor = Welt.gate(col)
	_root.add_child(_tor)
	_tor.position = _tor_p
	var from := _rests[_rests.size() - 1]["pos"] as Vector3
	_tor.rotation.y = atan2(from.x - _tor_p.x, from.z - _tor_p.z)
	_tor_open = false
	_beam = Welt.beam(col)
	_root.add_child(_beam)
	_place_player(_rest)
	_cam_snap()
	_tor_check_at = main.now() + 2.0
	region_gestartet.emit(id)
	_freeze(true)
	phase = "region"
	_safe_until = main.now() + 1e6                       # the card first
	var v := _new_card(T.t(str(r["name"])), col)
	_text(v, T.t(str(r["intro"])), 16)
	_text(v, T.t("Geh von Rastplatz zu Rastplatz bis zum Jahreszeiten-Tor. Das Tor leuchtet, wenn alle Aufgaben gelöst sind."), 14, UI.MUT)
	var row := _row(v)
	_button(row, T.t("Los!"), func():
		if sq != _seq:
			return
		_clear_card()
		_hud.visible = true
		_paint_tasks()
		_film([_shot_to(_tor_p)], T.t("Der Kristall zeigt dir das Ziel: das Jahreszeiten-Tor."), func():
			_safe_until = main.now() + 3.0
			tipp(T.t(str(r["tipp"])))
			moveeye_sagt(T.t(_pick(Welt.MOVEEYE["start"])))
			_me_next = main.now() + 70.0
			_zk_ready_at = main.now() + 20.0), true)
	_button(row, T.t("Zurück zur Auswahl"), func():
		region_beendet.emit(id)
		region = ""
		S["region"] = ""
		_save()
		_clear_stage_things()
		_choose_card())


func _region_tick() -> void:
	_sperren()
	var p := spieler_pos()
	var r: Dictionary = Welt.REG[region]
	for i in range(_rests.size()):
		var e: Dictionary = _rests[i]
		if Vector2(p.x - e["pos"].x, p.z - e["pos"].z).length() < REST_R:
			if not bool(e["reached"]) or _last_rest != i:
				var first := not bool(e["reached"])
				e["reached"] = true
				_last_rest = i
				_rest = e["pos"] + Vector3(1.5, 0, 2.0)
				S["rest"] = i
				_modules_save()
				_save()
				if first:
					Welt.rest_lit(e["node"], r["col"])
					_paint_tasks()                          # (Paket «Dauer»: «Rastplätze: n von 3» blieb sonst stehen)
					_play("rest")
					tipp(T.t("Rastplatz %d erreicht – gespeichert. Wenn dich ein Tier erwischt, kommst du hierher zurück.", [i + 1]))
					moveeye_sagt(T.t(_pick(Welt.MOVEEYE["rast"])))
	if not _tor_open and main.now() > _tor_check_at and _all_tasks_done():
		_tor_open = true
		Welt.gate_open(_tor, r["col"], true)
		_play("chime")
		tipp(T.t("Das Jahreszeiten-Tor leuchtet! Geh hindurch."))
		moveeye_sagt(T.t(_pick(Welt.MOVEEYE["tor"])))
	if _tor_open and Vector2(p.x - _tor_p.x, p.z - _tor_p.z).length() < TOR_R and not _zwei_wartet():
		region_fertig(region)
		return
	if main.now() > _me_next:
		_me_next = main.now() + randf_range(80.0, 130.0)
		moveeye_sagt(T.t(_pick(Welt.MOVEEYE.get(region, []))))


func _zwei_wartet() -> bool:
	"""Zwei-Spieler-Bausteine (Gummiband): das Tor wartet, bis beide dort sind"""
	var z = get_node_or_null("maggie_zwei")
	return z != null and z.get("team_zb") != null and z.team_zb.haelt()


func _all_tasks_done() -> bool:
	for id in _tasks:
		if not bool(_tasks[id]["done"]):
			return false
	return true


func _next_goal() -> Array:
	"""[world position, name] of where to go next"""
	if str(S.get("region", "")) == "finale" and _chapel != null:
		return [_chapel.to_global(Welt.ALTAR + Vector3(0, 0, 1.2)), T.t("Bergkapelle")]
	if phase == "intro_walk":
		return [_dig_p, T.t("Maggie")]
	if _tor != null and _tor_open:                       # the gate shines: straight there («Geh hindurch»)
		return [_tor_p, T.t("Jahreszeiten-Tor")]
	var wg := _weg_goal()
	if not wg.is_empty():
		return wg
	if region == "" or not Welt.REG.has(region) or not Welt.REG[region].has("weg"):
		for i in range(_rests.size()):
			if not bool(_rests[i]["reached"]):
				return [_rests[i]["pos"], T.t("Rastplatz %d", [i + 1])]
	if _tor != null:
		return [_tor_p, T.t("Jahreszeiten-Tor") if _tor_open else T.t("Jahreszeiten-Tor (noch zu)")]
	return []


func _goal_info() -> Array:
	"""(tests) [name, distance m] of the goal the arrow shows"""
	if not running or not (phase in WALK or phase == "pause"):
		return []
	var g := _next_goal()
	if g.is_empty():
		return []
	var p := spieler_pos()
	return [str(g[1]), snappedf(Vector2((g[0] as Vector3).x - p.x, (g[0] as Vector3).z - p.z).length(), 0.1)]


func _weg_goal() -> Array:
	"""Paket «Dauer» (31.10.2026): der Pfeil führt der Reihe nach durch die Region (Welt.REG[…]["weg"]: s = nächste Station
	von Maggie, r = nächster Rastplatz, x = das Schutzding). Vorher zeigte er nur Rastplätze und Tor – die Stationen fand man
	kaum, und das Tor blieb zu (Stelle, an der man nicht weiterkam). Übersprungene Rastplätze sind kein Ziel mehr.
	[] = nichts mehr offen (dann das Tor)"""
	if region == "" or not Welt.REG.has(region):
		return []
	var weg := str(Welt.REG[region].get("weg", ""))
	var hund = null
	var gef = null
	for m in _modules:
		if is_instance_valid(m) and m.has_method("aktuell") and m.get("stationen") is Array:
			hund = m
		if is_instance_valid(m) and m.has_method("schutz_ort"):
			gef = m
	var items := []                                      # [pos (Welt), name, done, kind]
	var si := 0
	var ri := 1
	for k in weg:
		match k:
			"s":
				if hund != null and si < (hund.stationen as Array).size():
					var st_: Dictionary = hund.stationen[si]
					var id := str(st_["id"])
					if st_.has("p") and _tasks.has(id):
						var p: Vector3 = st_["p"]
						items.append([tal_punkt(p.x, p.z), str(_tasks[id]["text"]), bool(_tasks[id]["done"]), "s"])
				si += 1
			"r":
				if ri < _rests.size():
					items.append([_rests[ri]["pos"], T.t("Rastplatz %d", [ri + 1]), bool(_rests[ri]["reached"]), "r"])
				ri += 1
			"x":
				var xid := "schutz_" + region
				if gef != null and _tasks.has(xid):
					items.append([gef.schutz_ort(region), str(_tasks[xid]["text"]), bool(_tasks[xid]["done"]), "x"])
	var last := -1                                       # the furthest station / rest already done (the Schutzding: any time)
	for i in range(items.size()):
		if bool(items[i][2]) and str(items[i][3]) != "x":
			last = i
	for i in range(last + 1, items.size()):
		if not bool(items[i][2]):
			return [items[i][0], items[i][1]]
	for it in items:                                     # a station or the Schutzding left behind
		if not bool(it[2]) and str(it[3]) != "r":
			return [it[0], it[1]]
	return []


# =======================================================================================================================
# the summit: the Bergkapelle – there the crystal is safe
# =======================================================================================================================
func _start_finale() -> void:
	S["region"] = "finale"
	_save()
	var ok: bool = await _build_stage("sommer", Welt.FIN_START, 19.4, "clear", "finale")
	if not ok:
		return
	var sq := _seq
	var c := tal_punkt(Welt.CHAPEL.x, Welt.CHAPEL.y)
	var st := spieler_pos()
	_chapel = Welt.chapel()
	_root.add_child(_chapel)
	_chapel.position = c
	_chapel.rotation.y = atan2(st.x - c.x, st.z - c.z)
	if Welt.lite():
		var cl := _chapel.get_node_or_null("candles") as OmniLight3D
		if cl != null:
			cl.omni_range = 3.5
	_beam = Welt.beam(Color(1.0, 0.9, 0.6))
	_root.add_child(_beam)
	_rest = st
	phase = "finale"
	_freeze(true)
	_safe_until = main.now() + 1e6
	var v := _new_card(T.t("Hinauf zum Gipfel"), Color(1.0, 0.85, 0.5))
	_text(v, T.t("Alle vier Jahreszeiten sind geschafft. Die Sonne geht langsam unter. Nur noch ein kurzes Stück – oben wartet die kleine Bergkapelle."), 16)
	_text(v, T.t("Bring den Kristall hinein und leg ihn auf den Stein vor dem Altar."), 14, UI.MUT)
	var row := _row(v)
	_button(row, T.t("Los!"), func():
		if sq != _seq:
			return
		_clear_card()
		_hud.visible = true
		_hud_title.text = T.t("Zum Gipfel")
		_hud_tasks.text = ""
		phase = "finale_walk"
		_film([_shot_to(c + Vector3(0, 2, 0))], T.t("Der Kristall zeigt dir die Bergkapelle."), func():
			_safe_until = main.now() + 2.0
			moveeye_sagt(T.t("MoveEye würde jetzt den Weg nach oben im Auge behalten."))), true)


func _finale_tick() -> void:
	var a = spieler()
	if a == null or _chapel == null:
		return
	var lp := _chapel.to_local(a.global_position)
	var q := Welt.chapel_push(lp, 0.3)
	if q != lp:
		var g := _chapel.to_global(q)
		a.position.x = g.x
		a.position.z = g.z
	var altar := _chapel.to_global(Welt.ALTAR + Vector3(0, 0, 0.75))
	if Vector2(a.global_position.x - altar.x, a.global_position.z - altar.z).length() < 0.9:
		_finale_cut()


func _finale_cut() -> void:
	var sq := _seq
	phase = "finale_cut"
	_freeze(true)
	_hud.visible = false
	S["region"] = ""
	_save()
	var holder := _chapel.to_global(Welt.ALTAR + Vector3(0, 1.14, 0))
	_crystal_on_player = false
	var tw := create_tween()
	tw.tween_property(_crystal, "global_position", holder, 2.2).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	tw.parallel().tween_property(_crystal, "scale", Vector3.ONE * 1.8, 2.2)
	await tw.finished
	if sq != _seq:
		return
	has_crystal = false
	_play("chime")
	var sp := Welt.sparkles(Color(0.75, 0.92, 1.0))
	_crystal.add_child(sp)
	sp.emitting = true
	var l := _crystal.get_node_or_null("light") as OmniLight3D
	if l != null:
		create_tween().tween_property(l, "light_energy", 3.0, 2.0)
		l.omni_range = 6.0
	if _beam != null:
		_beam.position = holder + Vector3(0, 35, 0)
		_beam.visible = true
	moveeye_sagt(T.t(_pick(Welt.MOVEEYE["finale"])))
	var c := _chapel.global_position
	var fw := _chapel.global_transform.basis.z
	var rt := _chapel.global_transform.basis.x
	var shots := [{"look": holder, "at": _chapel.to_global(Vector3(0.9, 1.6, 0.6)), "fly": 2.0, "hold": 2.5, "text": T.t("Der Kristall leuchtet heller als je zuvor.")},
			{"look": c + Vector3(0, 3, 0), "at": c + fw * 14.0 + rt * 8.0 + Vector3(0, 5, 0), "fly": 2.5, "hold": 2.5, "text": T.t("Jetzt ruht er sicher in der Bergkapelle.")},
			{"look": c + Vector3(0, 3, 0), "at": c - fw * 12.0 + rt * 14.0 + Vector3(0, 9, 0), "fly": 3.0, "hold": 2.5, "text": T.t("Die bösen Tiere können ihn hier nicht mehr finden.")},
			{"look": c + Vector3(0, 2, 0), "at": c - rt * 30.0 + Vector3(0, 18, 0), "fly": 3.5, "hold": 3.0, "text": T.t("Und unten im Tal wird es ganz still.")}]
	_play("fanfare")
	_film(shots, "", _final_card, false)


func _final_card() -> void:
	phase = "ende"
	_play("fanfare")
	var v := _new_card(T.t("Geschafft!"), Color(1.0, 0.85, 0.5))
	_text(v, T.t("Du hast den Bergkristall durch alle vier Jahreszeiten getragen, %s. Jetzt ruht er sicher in der Bergkapelle.", [str(S.get("name", ""))]), 17)
	_text(v, T.t("Danke, Maggie – ohne deine Nase hätten wir das nie geschafft!"), 16)
	var mins := 0
	for k in (S.get("minutes", {}) as Dictionary):
		mins += int(S["minutes"][k])
	_text(v, T.t("Unterwegs: etwa %d Minuten · erwischt: %d Mal (zum Glück immer gut ausgegangen)", [mins, int(S.get("erwischt", 0))]), 13, UI.MUT)
	var row := _row(v)
	_button(row, T.t("Abspann"), _abspann, true)


func _abspann() -> void:
	var sq := _seq
	phase = "abspann"
	_clear_card()
	S["finale"] = true
	_save()
	if _credits != null:
		_credits.queue_free()
	_credits = ColorRect.new()
	(_credits as ColorRect).color = Color(0.02, 0.03, 0.06, 0.92)
	_credits.set_anchors_preset(Control.PRESET_FULL_RECT)
	_ui.add_child(_credits)
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 14)
	box.custom_minimum_size = Vector2(700, 0)
	_credits.add_child(box)
	var lines := [[T.t("Maggie und der Bergkristall"), 30], ["", 20],
			[T.t("Mit"), 15], [str(S.get("name", "")), 24], [T.t("Maggie, der kleine Terrier mit der guten Nase"), 18], ["", 10],
			[T.t("Die Helfer"), 15], [T.t("die Eule, die im Dunkeln den Weg zeigt"), 17], [T.t("der Steinbock, der über steile Felsen trägt"), 17],
			[T.t("das Murmeltier, das pfeift und Geheimgänge kennt"), 17], [T.t("der Fuchs, der die bösen Tiere ablenkt"), 17], ["", 10],
			[T.t("Die bösen Tiere (die am Ende leer ausgingen)"), 15], [T.t("Wildschweine · Wölfe · Krähen · Vipern"), 17], ["", 10],
			[T.t("Immer dabei"), 15], [T.t("MoveEye, das gut aufgepasst hat"), 18], ["", 10],
			[T.t("Eine Geschichte im Bergtal des MoveEye-Simulators"), 14], [T.t("Für alle, die gerne mit ihrem Hund unterwegs sind."), 14], ["", 30],
			[T.t("Ende"), 28]]
	for ln in lines:
		var l := Label.new()
		l.text = str(ln[0])
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l.custom_minimum_size = Vector2(700, 0)
		l.add_theme_font_size_override("font_size", int(ln[1]))
		l.add_theme_color_override("font_color", UI.TXT if int(ln[1]) >= 17 else UI.MUT)
		box.add_child(l)
	var skip := Button.new()
	skip.text = T.t("Überspringen")
	skip.position = Vector2(20, 20)
	skip.pressed.connect(func():
		if sq == _seq and phase == "abspann":
			_end_card())
	_credits.add_child(skip)
	await get_tree().process_frame
	if sq != _seq or _credits == null:
		return
	var vs := _ui.size
	box.position = Vector2((vs.x - 700.0) / 2.0, vs.y + 10.0)
	var tw := create_tween()
	tw.tween_property(box, "position:y", -box.size.y - 20.0, 30.0)
	await tw.finished
	if sq == _seq and phase == "abspann":
		_end_card()


func _end_card() -> void:
	phase = "ende"
	if _credits != null:
		_credits.queue_free()
		_credits = null
	var v := _new_card(T.t("Ende"), Color(1.0, 0.85, 0.5), 520)
	_text(v, T.t("Danke fürs Spielen!"), 17)
	var row := _row(v)
	_button(row, T.t("Zurück zu «Spielen»"), func():
		stop()
		if main.spielbereich != null:
			main.spielbereich.open(), true)
	_button(row, T.t("Nochmals von vorne"), func():
		var keep := {"name": S.get("name", ""), "look": S.get("look", {})}
		S = keep
		_save()
		stop()
		open())


# =======================================================================================================================
# pictures of the future (the crystal) and other camera films
# =======================================================================================================================
func _shot_to(target: Vector3) -> Dictionary:
	var p := spieler_pos()
	var d := Vector3(target.x - p.x, 0, target.z - p.z)
	if d.length() < 1.0:
		d = Vector3(0, 0, -1)
	d = d.normalized()
	var at := target - d * 16.0 + Vector3(0, 8.0, 0) + d.cross(Vector3.UP) * 5.0
	at.y = maxf(at.y, main.ground_y(at.x, at.z) + 4.0)
	return {"look": target + Vector3(0, 1.0, 0), "at": at, "fly": 1.6, "hold": 3.0, "text": ""}


func _film(shots: Array, title: String, cb: Callable, crystal_fx := true) -> void:
	if shots.is_empty():
		cb.call()
		return
	_film_prev = phase if phase != "film" else _film_prev
	phase = "film"
	_freeze(true)
	_shots = shots
	_shot_i = 0
	_shot_t = 0.0
	_shot_from = main.view_cam.global_transform
	_shot_cb = cb
	_film_back = false
	_zk_fx.visible = crystal_fx
	if crystal_fx:
		_play("chime")
	_zk_lbl.visible = true
	_zk_lbl.text = title if title != "" else str(shots[0].get("text", ""))
	_hud.visible = false


func _film_tick(dt: float) -> void:
	var cam: Camera3D = main.view_cam
	_shot_t += dt
	if _film_back:
		var k := clampf(_shot_t / 1.0, 0.0, 1.0)
		cam.global_transform = _shot_from.interpolate_with(_follow_xform(), smoothstep(0.0, 1.0, k))
		if k >= 1.0:
			_film_end()
		return
	var s: Dictionary = _shots[_shot_i]
	var to := Transform3D(Basis.IDENTITY, s["at"]).looking_at(s["look"], Vector3.UP)
	var fly := float(s["fly"])
	var k2 := clampf(_shot_t / fly, 0.0, 1.0)
	cam.global_transform = _shot_from.interpolate_with(to, smoothstep(0.0, 1.0, k2))
	if _shot_t > fly * 0.6 and str(s.get("text", "")) != "":
		_zk_lbl.text = str(s["text"])
	if _shot_t >= fly + float(s["hold"]):
		_shot_i += 1
		_shot_t = 0.0
		_shot_from = cam.global_transform
		if _shot_i >= _shots.size():
			_film_back = phase_after_film_follows()


func phase_after_film_follows() -> bool:
	"""after the film: fly back to the figure (true) – except when a card or the end follows"""
	if _film_prev in WALK or _film_prev == "region" or spieler() != null:
		return true
	_film_end()
	return false


func _film_end() -> void:
	_shots.clear()
	_film_back = false
	_zk_fx.visible = false
	_zk_lbl.visible = false
	phase = _film_prev
	if phase in WALK:
		_freeze(false)
		_hud.visible = true
	if _shot_cb.is_valid():
		var cb := _shot_cb
		_shot_cb = Callable()
		cb.call()


func _film_skip() -> void:
	if phase != "film":
		return
	_shot_i = _shots.size() - 1
	var s: Dictionary = _shots[_shot_i]
	_shot_t = float(s["fly"]) + float(s["hold"])


func look_into_crystal() -> void:
	"""K: the crystal shows a danger or a way (a place S2 / S3 told, else the next goal)"""
	if not running or phase not in WALK or not has_crystal:
		return
	var t: float = main.now()
	if t < _zk_ready_at:
		tipp(T.t("Der Kristall muss sich noch ein wenig ausruhen (%d s).", [int(ceil(_zk_ready_at - t))]))
		return
	_zk_ready_at = t + ZK_PAUSE
	var pos := Vector3.ZERO
	var text := ""
	if not _zk_orte.is_empty():
		var best := -1
		var bd := 1e9
		for k in range(_zk_orte.size()):            # the nearest of the ones not shown last time
			var i := (_zk_i + k) % _zk_orte.size()
			var d := (_zk_orte[i][0] as Vector3).distance_to(spieler_pos())
			if d < bd and (i != _zk_i - 1 or _zk_orte.size() == 1):
				bd = d
				best = i
		best = maxi(best, 0)
		_zk_i = best + 1
		pos = _zk_orte[best][0]
		text = str(_zk_orte[best][1])
	else:
		var g := _next_goal()
		if g.is_empty():
			return
		pos = g[0]
		text = T.t("Hier geht es weiter – %s.", [str(g[1])])
	var keep := _safe_until
	_film([_shot_to(pos)], T.t("Der Kristall zeigt: %s", [text]), func():
		_safe_until = maxf(keep, main.now() + 2.0))


# =======================================================================================================================
# every frame: walking, camera, HUD
# =======================================================================================================================
func _process(dt: float) -> void:
	_finger_tick()
	if not running:
		return
	if _crystal != null and is_instance_valid(_crystal) and _crystal_on_player and spieler() != null:
		var a = spieler()
		var tt: float = Time.get_ticks_msec() / 1000.0
		var side: Vector3 = a.global_transform.basis.x
		_crystal.global_position = a.global_position + side * 0.38 + Vector3(0, 1.25 + 0.05 * sin(tt * 2.2), 0)
		_crystal.rotation.y = tt * 0.8
	if phase == "film":
		_film_tick(dt)
		return
	if phase == "abspann" or phase == "reise":
		return
	if spieler() == null:
		return
	if main.scene != "bergtal" or _bt() == null:
		main.start_info = T.t("Die Geschichte wurde unterbrochen (andere Szene).")
		stop()
		return
	_steer(dt)
	_cam(dt)
	_hud_tick()
	match phase:
		"intro_walk":
			if Vector2(spieler_pos().x - _dig_p.x, spieler_pos().z - _dig_p.z).length() < 3.5:
				_dig()
		"region":
			_region_tick()
		"finale_walk":
			_finale_tick()


func _steer(dt: float) -> void:
	var a = spieler()
	if phase not in WALK or a.frozen:
		a.ctl_move = Vector2.ZERO
		return
	if demo and vf != null:                 # Vorführung: the autopilot walks (maggie_vorfuehrung.gd)
		vf.steuern(a, dt)
		return
	var k := Vector2.ZERO                   # (forward, right)
	if not main.typing():
		if Input.is_key_pressed(KEY_W) or Input.is_key_pressed(KEY_UP):
			k.x += 1.0
		if Input.is_key_pressed(KEY_S) or Input.is_key_pressed(KEY_DOWN):
			k.x -= 1.0
		if Input.is_key_pressed(KEY_D) or Input.is_key_pressed(KEY_RIGHT):
			k.y += 1.0
		if Input.is_key_pressed(KEY_A) or Input.is_key_pressed(KEY_LEFT):
			k.y -= 1.0
	var run := Input.is_key_pressed(KEY_SHIFT)
	if _finger != null and _finger.mv.length() > 0.08:       # Nr. sim-83
		k += Vector2(-_finger.mv.y, _finger.mv.x)
		run = run or _finger.mv.length() > 0.96
	for j in Pads.geraete():
		if _zwei_eigen(j):
			continue                                      # der Controller von Spieler 2 (maggie_zwei.gd)
		var lx := Input.get_joy_axis(j, JOY_AXIS_LEFT_X)
		var ly := Input.get_joy_axis(j, JOY_AXIS_LEFT_Y)
		if Vector2(lx, ly).length() > 0.2:
			k += Vector2(-ly, lx)
		var rx := Input.get_joy_axis(j, JOY_AXIS_RIGHT_X)
		var ry := Input.get_joy_axis(j, JOY_AXIS_RIGHT_Y)
		if absf(rx) > 0.2:
			cam_yaw -= rx * dt * 2.2
			_drag_t = main.now()
		if absf(ry) > 0.2:
			blick_neigen(ry, dt)
		run = run or Input.get_joy_axis(j, JOY_AXIS_TRIGGER_RIGHT) > 0.5
		if Input.is_joy_button_pressed(j, JOY_BUTTON_Y) and phase in WALK:
			look_into_crystal()
	var sp = _spiel()
	if sp != null and sp.test_mv != Vector2.ZERO:
		k = sp.test_mv                                     # tests / pictures (maggie_spiel.gd)
	k = k.limit_length(1.0)
	var fwd := Vector3(-sin(cam_yaw), 0, -cos(cam_yaw))
	var rt := Vector3(cos(cam_yaw), 0, -sin(cam_yaw))
	var mv := fwd * k.x + rt * k.y
	if sp != null and sp.gesteuert:                        # 29.11.2026: one steers Maggie, the figure follows (maggie_spiel.gd)
		sp.steuern(a, Vector2(mv.x, mv.z), run, dt)
		var hh = sp.kamera_richtung()
		if hh != null and mv.length() > 0.1 and main.now() - _drag_t > 1.5:
			cam_yaw = lerp_angle(cam_yaw, float(hh), clampf(dt * 0.9, 0.0, 1.0))
		return
	a.ctl_move = Vector2(mv.x, mv.z)
	a.ctl_run = run
	if mv.length() > 0.1 and main.now() - _drag_t > 1.5:      # walking: the view swings slowly behind the figure
		cam_yaw = lerp_angle(cam_yaw, a.heading, clampf(dt * 0.9, 0.0, 1.0))


func _spiel():
	"""maggie_spiel.gd (Figur ⇄ Maggie, schlanker Bildschirm, Hilfe in Stufen) – null, solange die Geschichte nicht läuft"""
	return get_node_or_null("maggie_spiel")


func _zwei_eigen(j: int) -> bool:
	var z = get_node_or_null("maggie_zwei")
	return z != null and z.eigen(j)


func _follow_xform() -> Transform3D:
	var tp := spieler_pos() + Vector3(0, 1.35, 0)
	var sp = _spiel()
	var kp = sp.kamera_pos() if sp != null else null
	if kp != null:
		tp = (kp as Vector3) + Vector3(0, 0.7, 0)          # one steers Maggie: the camera follows her
	var back := Vector3(sin(cam_yaw), 0, cos(cam_yaw))
	var want := tp + back * cam_dist * cos(cam_pitch) + Vector3(0, cam_dist * sin(cam_pitch), 0)
	want.y = maxf(want.y, main.ground_y(want.x, want.z) + 0.8)
	return Transform3D(Basis.IDENTITY, want).looking_at(tp, Vector3.UP)


func blick_neigen(ry: float, dt: float) -> void:
	"""rechter Stick hoch / runter: Stick hoch = Blick hoch, mit «Y umkehren» verkehrt (padmap.blick_y)"""
	cam_pitch = clampf(cam_pitch + (-ry if main.pad_inv_y else ry) * dt * 1.2, 0.08, 1.2)


func _cam(dt: float) -> void:
	var cam: Camera3D = main.view_cam
	AnimKamera.weg(cam)                                  # «Animationen»: the bob of the last frame back
	main.view_mode = 0
	if demo and vf != null and vf.kamera(cam, dt):     # Vorführung: the camera of the film
		return
	if _cam_fix != null:                                 # tests (/control maggie kamera): a fixed view for photos
		cam.global_transform = _cam_fix
		return
	var want := _follow_xform()
	cam.global_transform = cam.global_transform.interpolate_with(want, clampf(dt * 5.0, 0.0, 1.0))
	AnimKamera.wippen(main, cam, spieler(), dt)          # anim_kamera.gd: a little up and down with the steps


func _cam_snap() -> void:
	var a = spieler()
	if a == null:
		return
	cam_yaw = a.heading
	main.view_cam.global_transform = _follow_xform()


func _hud_tick() -> void:
	_texte_ort()
	var t: float = main.now()
	if _tipp.visible and t > _tipp_until:
		_tipp.visible = false
	if _me_box.visible and t > _me_until:
		_me_box.visible = false
	if not _hud.visible:
		return
	var g := _next_goal()
	var lg := _hud_lage(g)
	if g.is_empty():
		_arrow.visible = false
		_hud_goal.text = ""
	else:
		var gp: Vector3 = g[0]
		var cam: Camera3D = main.view_cam
		var loc := cam.global_transform.basis.inverse() * (gp - cam.global_position)
		(_arrow as Arrow).ang = atan2(loc.x, -loc.z)
		_arrow.visible = GA.zeigt(main, "kompass", lg) if _gamen() else true
		_hud_goal.visible = _arrow.visible
		_arrow.queue_redraw()
		var d := Vector2(gp.x - spieler_pos().x, gp.z - spieler_pos().z).length()
		_hud_goal.text = "%s · %d m" % [str(g[1]), int(d)]
		if _beam != null and phase != "finale_cut":
			_beam.visible = d > 6.0
			_beam.position = gp + Vector3(0, 35, 0)
	var left := maxf(0.0, _zk_ready_at - t)
	_kbtn.visible = has_crystal and phase in WALK and (not demo or (vf != null and is_instance_valid(vf) and bool(vf.knoepfe)))
	_help_ort(demo)                                  # PS5-Legende: Ort / ausgeblendet wie gemerkt (sim-ps5-belegung)
	var sp = _spiel()
	var ht := steuerung_text()
	if _help.text != ht:
		_help.text = ht
	_kbtn.text = (T.t("K · Kristall") if left <= 0.0 else T.t("Kristall %d s", [int(ceil(left))]))
	_kbtn.disabled = left > 0.0
	_hud_gamen(g, lg)


# ---- Nr. sim-62: das Bild beim «Gamen» (die Mitte frei, nur was gerade nötig ist); unter «MoveEye testen» wie bisher ---------------
func _gamen() -> bool:
	return not demo and GA.an(main)


func _schmal() -> bool:
	return _bild_b() < 600.0


func _unten_h() -> float:
	"""so viel höher stehen Tipp und Schild, wenn unten zwei Reihen Platz brauchen (Schutzding, darüber Maggies Knöpfe)"""
	return 0.0 if _bild_b() >= 830.0 else (24.0 if _schmal() else 48.0)


func _quer() -> bool:
	"""Handy quer: Schutzding links, Maggies Knöpfe rechts daneben, der Knopf «Maggie» darüber"""
	return _bild_b() >= 830.0 and _bild_b() < 1100.0


func _naechste_aufgabe(g: Array) -> String:
	"""die Zeile oben links bei «Automatisch»: die erste offene Aufgabe, sonst das Ziel des Pfeils"""
	for id in _task_order:
		if not bool(_tasks[id]["done"]):
			return str(_tasks[id]["text"])
	return str(g[1]) if not g.is_empty() else ""


func _hud_lage(g: Array) -> Dictionary:
	"""für spiel_anzeigen.gd: ein neues Ziel, stillstehen; wer feststeckt, sieht Ziel und Pfeil immer (Hilfe Stufe 1 zeigt darauf)"""
	var sp = _spiel()
	var a = spieler()
	return {"wert": str(g[1]) if not g.is_empty() else "", "wichtig": sp != null and int(sp.hilfe_stufe) > 0,
			"steht": a != null and (a.ctl_move as Vector2).length() < 0.1 and not (sp != null and sp.gesteuert and sp.laeuft)}


var _hud_war := false


func _hud_gamen(g: Array, lg: Dictionary) -> void:
	var an := _gamen()
	if not an and not _hud_war:
		return
	_hud_war = an
	_pause_btn.visible = phase in WALK and GA.pause_da(main) and an
	if not an:                                             # wieder wie in _build_hud
		_hud_box.visible = true
		_hud_box.position = Vector2(16, 14)
		_hud_goal.visible = true
		for l in [_hud_title, _hud_tasks]:
			l.autowrap_mode = TextServer.AUTOWRAP_OFF
			l.custom_minimum_size = Vector2.ZERO
		_hud_box.reset_size()
		_anchor(_arrow, 0.5, 0.0, 0.5, 0.0, -22, 12, 22, 56)
		_anchor(_hud_goal, 0.5, 0.0, 0.5, 0.0, -250, 58, 250, 82)
		_anchor(_kbtn, 1.0, 0.0, 1.0, 0.0, -170, 16, -70, 56)
		_paint_tasks()
		return
	var b := _bild_b()
	var schmal := _schmal()
	GA.pause_ort(_pause_btn, b)
	var kb := maxf(100.0, _kbtn.get_combined_minimum_size().x)
	_anchor(_kbtn, 1.0, 0.0, 1.0, 0.0, -GA.FREI_R - kb, 8, -GA.FREI_R, 52)
	# oben links: das nächste Ziel, bei «Immer» die ganze Liste
	var alles: bool = GA.zeigt(main, "aufgaben")
	if alles:
		_paint_tasks()
	else:
		_hud_tasks.text = _naechste_aufgabe(g)
	var zl := lg.duplicate()
	zl["wert"] = _hud_tasks.text
	_hud_box.visible = phase in WALK and (alles or GA.zeigt(main, "ziel", zl))
	_hud_tasks.visible = _hud_tasks.text != ""
	var hb := 150.0 if b < 1000.0 else 250.0                # halbe Breite von «Ziel · 84 m»
	var frei := b - 16.0 - GA.FREI_R - (kb + 8.0 if _kbtn.visible else 0.0) if schmal else b * 0.5 - hb - 16.0
	for l in [_hud_title, _hud_tasks]:
		var f: Font = l.get_theme_font("font")
		var w := 0.0
		for z in str(l.text).split("\n"):
			w = maxf(w, f.get_string_size(z, HORIZONTAL_ALIGNMENT_LEFT, -1, l.get_theme_font_size("font_size")).x)
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l.custom_minimum_size.x = minf(ceilf(w) + 2.0, minf(frei - 22.0, 340.0))
	_hud_box.size = Vector2.ZERO
	_hud_box.position = Vector2(8, 8)
	# oben in der Mitte: der Pfeil mit «Ziel · 84 m»; am Handy darunter
	var y := 6.0
	if schmal:
		hb = b * 0.5 - 12.0
		y = 58.0 if not _hud_box.visible else maxf(58.0, _hud_box.position.y + _hud_box.get_combined_minimum_size().y + 4.0)
	_anchor(_arrow, 0.5, 0.0, 0.5, 0.0, -22, y, 22, y + 40.0)
	_anchor(_hud_goal, 0.5, 0.0, 0.5, 0.0, -hb, y + 42.0, hb, y + 66.0)


func _paint_tasks() -> void:
	if _hud_title == null or region == "":
		return
	var r: Dictionary = Welt.REG[region]
	_hud_title.text = T.t(str(r["name"]))
	var lines := []
	for id in _task_order:
		lines.append(("✓ " if bool(_tasks[id]["done"]) else "○ ") + str(_tasks[id]["text"]))
	var n := 0
	for e in _rests:
		n += 1 if bool(e["reached"]) else 0
	lines.append(T.t("Rastplätze: %d von %d", [n, _rests.size()]))
	_hud_tasks.text = "\n".join(lines)


# =======================================================================================================================
# input (before main: W A S D must not fly the view, Esc = our pause)
# =======================================================================================================================
func walking() -> bool:
	"""main._fly asks: the keys belong to the story"""
	return running and phase not in ["", "figur"]


func _unhandled_input(ev: InputEvent) -> void:
	if not running and _card != null and is_instance_valid(_card) and ev is InputEventKey and ev.pressed and not ev.echo \
			and (ev as InputEventKey).keycode == KEY_ESCAPE and not demo:
		_close_cards()                      # a card without the story running (e.g. «Weiter spielen?»): Esc closes it
		get_viewport().set_input_as_handled()
		return
	if not running or phase in ["", "figur"]:
		return
	if demo and vf != null:                 # Vorführung: Esc = beenden, Leertaste = Pause … (maggie_vorfuehrung.gd)
		if vf.taste(ev):
			get_viewport().set_input_as_handled()
		return
	if ev is InputEventKey and ev.pressed and not ev.echo:
		match ev.keycode:
			KEY_ESCAPE:
				if phase == "film":
					_film_skip()
				elif phase == "pause":
					if not Pause.zurueck_in(_card):
						_unpause()
				elif phase == "abspann":
					_end_card()
				elif phase in WALK or _card_open():
					_pause()                    # also on a card (start card, choice, «Geschafft!»): the pause, «Weiter» = back to the card
			KEY_K:
				look_into_crystal()
			KEY_SPACE, KEY_ENTER:
				if phase == "film":
					_film_skip()
	if ev is InputEventKey:
		get_viewport().set_input_as_handled()
	elif ev is InputEventMouseMotion:
		if (ev.button_mask & (MOUSE_BUTTON_MASK_LEFT | MOUSE_BUTTON_MASK_RIGHT)) != 0 and phase in WALK:
			_umsehen(ev.relative)
		get_viewport().set_input_as_handled()
	elif ev is InputEventMouseButton:
		if ev.button_index == MOUSE_BUTTON_WHEEL_UP:
			cam_dist = clampf(cam_dist - 0.6, 2.5, 16.0)
		elif ev.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			cam_dist = clampf(cam_dist + 0.6, 2.5, 16.0)
		get_viewport().set_input_as_handled()
	elif ev is InputEventJoypadButton and ev.pressed and not Pads.fremd(ev):
		if ev.button_index == JOY_BUTTON_START:
			if phase == "pause":
				_unpause()
			elif phase in WALK or _card_open():
				_pause()
		elif ev.button_index == JOY_BUTTON_X and phase in WALK:          # Nr. sim-56: das Schutzding, wie die Taste B (maggie_gefahr.gd)
			for m in _modules:
				if is_instance_valid(m) and m.has_method("benutze") and str(m.get("region")) != "":
					m.benutze()
		get_viewport().set_input_as_handled()


func _umsehen(rel: Vector2) -> void:
	cam_yaw -= rel.x * 0.006
	cam_pitch = clampf(cam_pitch + rel.y * 0.004, 0.08, 1.2)
	_drag_t = main.now()


var _finger = null                      # finger_tasten.gd: Stick zum Gehen, nur mit dem Schalter «Tablet»


func _finger_tick() -> void:
	if _finger == null:
		return
	var an: bool = running and not demo and phase in WALK and _hud != null and _hud.visible and not _card_open()
	var pause: bool = _pause_btn.visible
	if _finger.knoepfe.is_empty() == not pause:              # «II» gibt es nur beim Gamen: sonst hier
		_finger.setzen([] if pause else [[T.t("Pause"), Color(0.8, 0.85, 0.9), _pause]])
	var kn: Control = _spiel().knopf if _spiel() != null else null
	_finger.hoeher = _ui.size.y - kn.position.y if kn != null and kn.is_visible_in_tree() else 0.0
	_finger.stick_hoeher = 64.0                              # unten links steht zeitweise das Schutzding: der Stick springt nicht
	_finger.zeigen(an)


func _card_open() -> bool:
	"""a card of the story is shown where a pause makes sense (not «Unterwegs …», not the film)"""
	return running and phase not in NO_PAUSE and _card != null and is_instance_valid(_card)


func _pause() -> void:
	if not running or phase in NO_PAUSE or not (phase in WALK or _card_open()):
		return
	_drop_resume_card()
	_resume_phase = phase
	var a = spieler()
	_resume_frozen = a != null and bool(a.frozen)
	if _card != null and is_instance_valid(_card):
		_resume_card = _card                     # the card stays, hidden under the pause
		_resume_card.visible = false
		_card = null
	phase = "pause"
	_freeze(true)
	if _resume_phase in WALK:
		_modules_pause(true)
	_card = Pause.bauen(main, {"spiel": "maggie", "zeile": _pause_zeile(), "weiter": _unpause, "ende": func(): GA.ende(main, stop),
			"text": steuerung_text, "extras": _pause_extras, "spielstand": true, "optionen": {"anzeigen": _pause_anzeigen()}})   # Nr. sim-62: überall gleich
	_ui.add_child(_card)


func _pause_zeile() -> String:
	"""wie weit man ist und die ganze Aufgabenliste (im Bild steht beim Gamen nur die nächste)"""
	var t := T.t("%d von 4 Jahreszeiten geschafft. Gespeichert wird an jedem Rastplatz.", [done_count()])
	if region != "" and _resume_phase in WALK:
		_paint_tasks()
		if _ui.size.y > 200.0 and _ui.size.y < 500.0:       # Handy quer: in einer Zeile, sonst rutschen die Knöpfe hinaus
			t += "\n" + _hud_title.text + ": " + _hud_tasks.text.replace("\n", " · ")
		else:
			t += "\n\n" + _hud_title.text + "\n" + _hud_tasks.text
	return t


func _pause_extras() -> Array:
	var out := []
	var sp = _spiel()
	if sp != null and _resume_phase in WALK:
		out.append_array(sp.pause_extras())                  # «Zum nächsten Ziel springen» (Hilfe Stufe 3)
	if region != "":
		out.append([T.t("Zur Auswahl"), "map", _zur_auswahl, false, "zur_auswahl"])
	return out


func _pause_anzeigen() -> Array:
	var sp = _spiel()
	return sp.pause_anzeigen() if sp != null and _resume_phase in WALK else []


func _zur_auswahl() -> void:
	"""Pause «Zur Auswahl»: zurück zur Wahl der Jahreszeit"""
	_drop_resume_card()
	_modules_pause(false)
	region_beendet.emit(region)
	region = ""
	S["region"] = ""
	_save()
	_clear_stage_things()
	_choose_card()


func pause_umschalten() -> void:
	"""Start am Controller im Browser (padmap.gd) wie Esc"""
	if phase == "pause":
		_unpause()
	else:
		_pause()


func steuerung_text() -> String:
	"""die Tasten des Geräts, mit dem gerade gespielt wird"""
	var sp = _spiel()
	if main.padmap != null and main.padmap.zuletzt_pad():
		if Pads.maus_vorn:
			return SmSpiel.hilfe("maggie")
		return T.t("Controller: linker Stick gehen · rechter Stick umschauen · R2 rennen · Y Kristall · Start Pause")
	return T.t("W A S D gehen · Shift rennen · Maus ziehen umschauen · K Kristall · Esc Pause") + (sp.hilfe_text() if sp != null else "")


func _unpause() -> void:
	if phase != "pause":
		return
	_clear_card()
	phase = _resume_phase
	if _resume_card != null and is_instance_valid(_resume_card):
		_card = _resume_card                     # back to the card that was open (start card …)
		_card.visible = true
		_center_card.call_deferred()
	_resume_card = null
	_freeze(_resume_frozen)
	if phase in WALK:
		_modules_pause(false)
	_safe_until = maxf(_safe_until, main.now() + 2.0)


func _drop_resume_card() -> void:
	if _resume_card != null and is_instance_valid(_resume_card):
		_resume_card.queue_free()
	_resume_card = null


func card_quit() -> void:
	"""«× Beenden» at the top right of every card: the story is saved and ends (not running: the card closes)"""
	if demo and vf != null and is_instance_valid(vf):
		vf.beenden("abgebrochen")
		return
	if running:
		if phase in WALK or phase == "pause" or region != "":
			_save()
		stop()
	else:
		_close_cards()


# =======================================================================================================================
# ui
# =======================================================================================================================
func _ensure_ui() -> void:
	if _layer != null:
		return
	_layer = CanvasLayer.new()
	_layer.layer = 60
	add_child(_layer)
	_ui = Control.new()
	_ui.set_anchors_preset(Control.PRESET_FULL_RECT)
	_ui.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_ui.theme = UI.theme()
	_layer.add_child(_ui)
	# the picture of the future: a bluish, slightly wavy view through the crystal (Lite: only a tint)
	_zk_fx = ColorRect.new()
	_zk_fx.set_anchors_preset(Control.PRESET_FULL_RECT)
	_zk_fx.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_zk_fx.visible = false
	if Welt.lite():
		_zk_fx.color = Color(0.35, 0.55, 1.0, 0.22)
	else:
		var sh := Shader.new()
		sh.code = """shader_type canvas_item;
uniform sampler2D screen_tex : hint_screen_texture, filter_linear;
void fragment() {
	vec2 uv = SCREEN_UV;
	vec2 d = uv - 0.5;
	float r = length(d);
	uv += d * 0.012 * sin(TIME * 2.0 + r * 14.0);
	vec3 c = texture(screen_tex, uv).rgb;
	float g = dot(c, vec3(0.3, 0.59, 0.11));
	vec3 t = mix(c, vec3(g * 0.75, g * 0.95, g * 1.3), 0.6);
	float v = smoothstep(0.78, 0.28, r);
	t = t * mix(0.35, 1.0, v) + vec3(0.12, 0.22, 0.42) * (1.0 - v);
	COLOR = vec4(t, 1.0);
}"""
		var m := ShaderMaterial.new()
		m.shader = sh
		_zk_fx.material = m
	_ui.add_child(_zk_fx)
	_zk_lbl = Label.new()
	_anchor(_zk_lbl, 0.5, 0.0, 0.5, 0.0, -380, 40, 380, 120)
	_zk_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_zk_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_zk_lbl.add_theme_font_size_override("font_size", 20)
	_zk_lbl.add_theme_color_override("font_color", Color(0.85, 0.94, 1.0))
	_zk_lbl.add_theme_color_override("font_outline_color", Color(0.02, 0.05, 0.12))
	_zk_lbl.add_theme_constant_override("outline_size", 6)
	_zk_lbl.visible = false
	_ui.add_child(_zk_lbl)
	_build_hud()
	_finger = preload("res://scripts/finger_tasten.gd").new()   # Nr. sim-83
	_finger.blick = func(r: Vector2): _umsehen(r)
	_ui.add_child(_finger)
	_fade = ColorRect.new()                                    # the short fright: darker for a moment
	_fade.color = Color(0.02, 0.03, 0.08, 0.0)
	_fade.set_anchors_preset(Control.PRESET_FULL_RECT)
	_fade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_ui.add_child(_fade)
	_fade_lbl = Label.new()
	_anchor(_fade_lbl, 0.5, 0.5, 0.5, 0.5, -330, -90, 330, 90)
	_fade_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_fade_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_fade_lbl.add_theme_font_size_override("font_size", 20)
	_fade_lbl.add_theme_color_override("font_color", UI.TXT)
	_fade_lbl.modulate.a = 0.0
	_ui.add_child(_fade_lbl)
	_snd = AudioStreamPlayer.new()
	_snd.volume_db = -6.0
	add_child(_snd)


func _build_hud() -> void:
	_hud = Control.new()
	_hud.set_anchors_preset(Control.PRESET_FULL_RECT)
	_hud.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_hud.visible = false
	_ui.add_child(_hud)
	var tp := PanelContainer.new()
	tp.add_theme_stylebox_override("panel", UI.box(Color(0.04, 0.06, 0.1, 0.72), UI.LINE, 10, 10, 1))
	tp.position = Vector2(16, 14)
	tp.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_hud.add_child(tp)
	_hud_box = tp
	var tv := VBoxContainer.new()
	tv.mouse_filter = Control.MOUSE_FILTER_IGNORE
	tp.add_child(tv)
	_hud_title = Label.new()
	_hud_title.add_theme_font_size_override("font_size", 18)
	tv.add_child(_hud_title)
	_hud_tasks = Label.new()
	_hud_tasks.add_theme_font_size_override("font_size", 14)
	_hud_tasks.add_theme_color_override("font_color", Color(0.82, 0.86, 0.92))
	tv.add_child(_hud_tasks)
	_arrow = Arrow.new()
	_anchor(_arrow, 0.5, 0.0, 0.5, 0.0, -22, 12, 22, 56)
	_arrow.mouse_filter = Control.MOUSE_FILTER_IGNORE
	(_arrow as Arrow).col = Color(1.0, 0.9, 0.55)
	_hud.add_child(_arrow)
	_hud_goal = _out_label(15)
	_anchor(_hud_goal, 0.5, 0.0, 0.5, 0.0, -250, 58, 250, 82)
	_hud_goal.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_hud.add_child(_hud_goal)
	_tipp = _out_label(19)
	_anchor(_tipp, 0.5, 1.0, 0.5, 1.0, -380, -200, 380, -110)
	_tipp.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_tipp.vertical_alignment = VERTICAL_ALIGNMENT_BOTTOM
	_tipp.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_tipp.visible = false
	_ui.add_child(_tipp)
	# MoveEye's speech bubble (bottom left): an eye and a short sentence
	_me_box = PanelContainer.new()
	_me_box.add_theme_stylebox_override("panel", UI.box(Color(0.04, 0.07, 0.12, 0.85), UI.ACC, 14, 10, 1))
	_anchor(_me_box, 0.0, 1.0, 0.0, 1.0, 16, -230, 420, -120)
	_me_box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_me_box.visible = false
	_ui.add_child(_me_box)
	var mh := HBoxContainer.new()
	mh.add_theme_constant_override("separation", 10)
	_me_box.add_child(mh)
	var eye := Eye.new()
	eye.custom_minimum_size = Vector2(34, 24)
	eye.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	mh.add_child(eye)
	var mv := VBoxContainer.new()
	mv.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	mh.add_child(mv)
	var mn := Label.new()
	mn.text = "MoveEye"
	mn.add_theme_font_size_override("font_size", 12)
	mn.add_theme_color_override("font_color", UI.ACC)
	mv.add_child(mn)
	_me_lbl = Label.new()
	_me_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_me_lbl.custom_minimum_size = Vector2(330, 0)
	_me_lbl.add_theme_font_size_override("font_size", 15)
	mv.add_child(_me_lbl)
	_help = _out_label(12)
	_anchor(_help, 1.0, 1.0, 1.0, 1.0, -520, -30, -16, -10)
	_help.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_help.add_theme_color_override("font_color", Color(0.75, 0.8, 0.88))
	_help.text = T.t("W A S D gehen · Shift rennen · Maus ziehen umschauen · K Kristall · Esc Pause")
	_hud.add_child(_help)
	_help_griff = preload("res://scripts/legende.gd").new()
	_help_griff.main = main
	_help_griff.art = "maggie_hilfe"
	_hud.add_child(_help_griff)
	_kbtn = Button.new()
	_anchor(_kbtn, 1.0, 0.0, 1.0, 0.0, -170, 16, -70, 56)
	_kbtn.tooltip_text = T.t("In den Kristall schauen: ein Bild der Zukunft (eine Gefahr oder ein Weg)")
	_kbtn.pressed.connect(look_into_crystal)
	_kbtn.focus_mode = Control.FOCUS_NONE
	_hud.add_child(_kbtn)
	_pause_btn = GA.pause_knopf(_hud, _pause)


func _out_label(size: int) -> Label:
	var l := Label.new()
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", Color(0.95, 0.96, 0.98))
	l.add_theme_color_override("font_outline_color", Color.BLACK)
	l.add_theme_constant_override("outline_size", 5)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return l


func _texte_ort() -> void:
	"""Untertitel über der Knopfreihe, das Schild von MoveEye darüber: nichts liegt übereinander"""
	_me_lbl.custom_minimum_size.x = minf(330.0, _bild_b() - 100.0)
	var h := _unten_h() if _gamen() else 0.0
	if _bild_b() < 600.0:
		_anchor(_tipp, 0.0, 1.0, 1.0, 1.0, 12, -290 - h, -12, -190 - h)
		_anchor(_me_box, 0.0, 1.0, 1.0, 1.0, 12, -400 - h, -12, -296 - h)
	else:
		var bx := minf(380.0, _bild_b() * 0.5 - 12.0) if _gamen() else 380.0
		_anchor(_tipp, 0.5, 1.0, 0.5, 1.0, -bx, -200 - h, bx, -110 - h)
		_anchor(_me_box, 0.0, 1.0, 0.0, 1.0, 16, -330 - h, 420, -210 - h)


func _help_ort(demo: bool) -> void:
	"""die Hilfezeile unten rechts: verschoben / ausgeblendet wie gemerkt (legende.gd, «maggie_hilfe:…»)"""
	const Leg = preload("res://scripts/legende.gd")
	var o: Vector2 = Leg.versatz(main, "maggie_hilfe")
	_anchor(_help, 1.0, 1.0, 1.0, 1.0, -520 + o.x, -30 + o.y, -16 + o.x, -10 + o.y)
	var handy: bool = _bild_b() < 600.0                      # Handy: keine Tastatur-Zeile, dafür Platz (Besitzer 23.12.2026)
	var da: bool = not demo and not handy and GA.zeigt(main, "tasten")   # Nr. sim-62: beim Gamen steht sie in der Pause
	da = da and not (_finger != null and _finger.visible)    # Nr. sim-83: mit dem Finger keine Tastatur-Zeile
	_help.visible = da and Leg.an(main, "maggie_hilfe")
	if _help_griff != null:
		_help_griff.zustand(da)
		_anchor(_help_griff, 1.0, 1.0, 1.0, 1.0, -16 + o.x - 48.0, -54 + o.y, -16 + o.x - 26.0, -34 + o.y)


func _anchor(c: Control, al: float, at: float, ar: float, ab: float, ol: float, ot: float, orr: float, ob: float) -> void:
	c.anchor_left = al
	c.anchor_top = at
	c.anchor_right = ar
	c.anchor_bottom = ab
	c.offset_left = ol
	c.offset_top = ot
	c.offset_right = orr
	c.offset_bottom = ob


func _close_cards() -> void:
	_clear_card()
	_drop_resume_card()
	if not running:
		phase = ""


func _clear_card() -> void:
	if _card != null and is_instance_valid(_card):
		_card.queue_free()
	_card = null


func _bild_b() -> float:
	"""die Breite des Bilds - die Ebene selbst hat im ersten Bild noch keine Grösse"""
	if _ui.size.x > 200.0:
		return _ui.size.x
	return maxf(300.0, get_viewport().get_visible_rect().size.x) if is_inside_tree() else 1280.0


func _new_card(title: String, accent := UI.ACC, width := 600) -> VBoxContainer:
	_clear_card()
	_card = PanelContainer.new()
	_card.add_theme_stylebox_override("panel", UI.box(Color(UI.BG, 0.95), accent, 16, 20, 2))
	_card.custom_minimum_size = Vector2(minf(width, _bild_b() - 24.0), 0)   # Handy hoch: nie breiter als das Bild
	_ui.add_child(_card)
	var aussen := VBoxContainer.new()
	aussen.add_theme_constant_override("separation", 12)
	_card.add_child(aussen)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 12)
	var hr := HBoxContainer.new()                  # the title and «× Beenden» at the top right (also for the finger in MoveEye's stream)
	hr.add_theme_constant_override("separation", 10)
	aussen.add_child(hr)
	UI.rollen(aussen, v, _ui)
	var h := Label.new()
	h.text = title
	h.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	h.custom_minimum_size.x = maxf(120.0, _card.custom_minimum_size.x - 170.0)   # (ohne: im ersten Bild Buchstabe um Buchstabe umbrochen)
	h.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h.add_theme_font_size_override("font_size", 24)
	h.add_theme_color_override("font_color", UI.TXT)
	hr.add_child(h)
	KF.titel(h)
	var x := Button.new()
	x.name = "Beenden"
	x.text = T.t("× Beenden")
	x.tooltip_text = T.t("Speichern und beenden") if running else T.t("Schliessen")
	x.custom_minimum_size = Vector2(0, 34)
	x.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	x.add_theme_font_size_override("font_size", 14)
	x.focus_mode = Control.FOCUS_NONE
	x.pressed.connect(card_quit)
	hr.add_child(x)
	_card.resized.connect(_center_card)
	_center_card.call_deferred()
	return v


func _center_card() -> void:
	if _card != null and is_instance_valid(_card):
		_card.position = ((_ui.size - _card.size) * 0.5).floor()


func _text(parent: Control, t: String, size := 15, col := UI.TXT) -> Label:
	var l := Label.new()
	l.text = t
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.custom_minimum_size = Vector2(maxf(300.0, (_card.custom_minimum_size.x if _card != null else 600.0) - 44.0), 0)
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", col)
	parent.add_child(l)
	return l


func _row(parent: Control) -> Container:
	var r: Container = HFlowContainer.new() if _bild_b() < 600.0 else HBoxContainer.new()   # Handy hoch: Knöpfe brechen um
	for k in ["separation", "h_separation", "v_separation"]:
		r.add_theme_constant_override(k, 10)
	parent.add_child(r)
	return r


func _button(parent: Control, t: String, cb: Callable, primary := false) -> Button:
	var b := Button.new()
	b.text = t
	b.custom_minimum_size = Vector2(0, 40)
	b.add_theme_font_size_override("font_size", 15)
	if primary:
		UI.primary(b)
	b.pressed.connect(cb)
	parent.add_child(b)
	return b


func _play(kind: String) -> void:
	if _snd == null:
		return
	if preload("res://scripts/klang.gd").ersetze(kind):
		return                                         # Spielton: the real glockenspiel / strings play (klang.gd); else as before
	if not _streams.has(kind):
		match kind:
			"chime":
				_streams[kind] = Welt.snd_chime()
			"fanfare":
				_streams[kind] = Welt.snd_fanfare()
			"whoosh":
				_streams[kind] = Welt.snd_whoosh()
			"rest":
				_streams[kind] = Welt.snd_rest()
			_:
				return
	_snd.stream = _streams[kind]
	_snd.play()


# =======================================================================================================================
# /control {"action": "maggie", …}
# =======================================================================================================================
func control(d: Dictionary) -> Dictionary:
	match str(d.get("do", "info")):
		"open":
			open()
		"start":                                       # tests: figure without the card
			_ensure_ui()
			S = {"name": str(d.get("name", "Test")), "look": d.get("look", {"col": "red", "size": "", "build": "", "hat": "", "pack": true})}
			_save()
			if running:
				stop()
			_start()
			_start_intro()
		"region":
			var id := str(d.get("id", ""))
			if not Welt.REG.has(id):
				return {"ok": false, "error": "unknown region"}
			if not running:
				_ensure_ui()
				_start()
			has_crystal = true
			S["intro"] = true
			_start_region(id, int(d.get("rest", 0)))
		"spiel":                                       # wie das erste Spiel (maggie_spiel.gd): {k: info | wechsel (on) | hilfe (stufe) | springen | fenster (on)}
			var sp = _spiel()
			return sp.control(d) if sp != null else {"ok": false, "error": "not running"}
		"zwei":                                        # zwei Spieler (maggie_zwei.gd): {k: wahl | info | join | pad | p1 | hin | fest …}
			return preload("res://scripts/maggie_zwei.gd").steuer(self, d)
		"los":                                         # tests: press the primary button of the card
			_press_primary()
		"aufgabe":
			aufgabe_anmelden(str(d.get("id", "")), str(d.get("text", d.get("id", ""))))
		"erledigt":
			aufgabe_erledigt(str(d.get("id", "")))
		"fertig":
			if region != "":
				region_fertig(region)
		"erwischt":
			erwischt(str(d.get("von", "wolf")))
		"zukunft":
			_zk_ready_at = 0.0
			look_into_crystal()
		"finale":
			if not running:
				_ensure_ui()
				_start()
			has_crystal = true
			_start_finale()
		"rast":
			var i := int(d.get("i", 0))
			if i >= 0 and i < _rests.size():
				_place_player(_rests[i]["pos"])
		"kamera":                                       # tests / photos: {at: [x, y, z], look: [x, y, z]} (Welt) = fixed view;
			# {yaw, pitch, dist} = follow view turned; {} = follow again (Paket «Dauer»)
			_cam_fix = null
			if d.has("at") and d.has("look"):
				var at_: Array = d["at"]
				var lk: Array = d["look"]
				_cam_fix = Transform3D(Basis(), Vector3(float(at_[0]), float(at_[1]), float(at_[2]))).looking_at(
						Vector3(float(lk[0]), float(lk[1]), float(lk[2])), Vector3.UP)
			if d.has("yaw"):
				cam_yaw = deg_to_rad(float(d["yaw"]))
				_drag_t = main.now() + 3600.0
			if d.has("pitch"):
				cam_pitch = float(d["pitch"])
			if d.has("dist"):
				cam_dist = float(d["dist"])
			if (d.has("yaw") or d.has("pitch") or d.has("dist")) and spieler() != null:
				main.view_cam.global_transform = _follow_xform()
		"gehe_tal":                                     # tests: to a point in valley coordinates (x, z)
			_place_player(tal_punkt(float(d.get("x", 0.0)), float(d.get("z", 0.0))))
		"gehe":
			_place_player(Vector3(float(d.get("x", 0.0)), 0.0, float(d.get("z", 0.0))))
		"zum_ziel":                                     # tests: right in front of the next goal
			var g := _next_goal()
			if not g.is_empty():
				_place_player(g[0])
		"pause":
			_pause()
		"weiter":
			_unpause()
		"stop":
			stop()
		"reset":
			if running:
				stop()
			S = {}
			_save()
	return info()


func _press_primary() -> void:
	if _card == null:
		return
	var st: Array = [_card]
	while not st.is_empty():
		var n: Node = st.pop_back()
		if UI.ist_haupt(n) and not (n as Button).disabled:
			(n as Button).pressed.emit()
			return
		for c in n.get_children():
			st.append(c)
