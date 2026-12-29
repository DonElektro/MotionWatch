extends Node
## «Frei erkunden»: Person ODER Hund steuern (Besitzer 29.11.2026, Fragebogen 00:30). Ein Kind von explore_person.gd
## («person»), vor den Figuren (process_priority -15). Der Hund ist Maggie aus erkunden_begleiter.gd (dasselbe Modell);
## sobald es sie gibt, bewegt sie hund_gang.gd (Schritt, Trab, Galopp, Sprünge, Tricks aus hund_tricks.gd).
##   * Umschalten: Taste H, Knopf «Hund» / «Person» in der Hund-Leiste, Controller L3. Gesteuert wird der Hund wie die
##     Person (W A S D / Stick / grüne Kugel relativ zur Kamera, Shift / Stick am Rand = Galopp); die Kamera folgt ihm tiefer
##     (kit_regie.gd «maggie»). Leertaste / ✚ ↑ = springen (aus dem Stand hoch, aus dem Lauf weit, auf Kanten, Trittsteine),
##     X / ✚ ← = Sitz, Z / ✚ ↓ = Platz, C = Schnüffeln, B = Bellen, G / ✚ → = Festbeissen (Spezialtrick), T halten / ✚ →
##     halten = Trick-Rad, Q = die Person wirft das Spielzeug. Die Person steht oder folgt (Knopf «Person folgt»).
##   * Steuert man die Person: der Hund folgt (wenn «Maggie» an ist oder man ihn einmal gesteuert hat), auf Befehl
##     «Komm!» (läuft her und setzt sich), «Bei Fuss» (links neben der Person), «Folgen»; Tricks über die Leiste / das Rad
##     (T halten, Controller L3 halten); Q / Knopf «Werfen» = Ball, Stock oder Zerrseil werfen - der Hund holt und bringt es.
##   * Festbeissen: der Kopf richtet sich auf den nächsten greifbaren Punkt (Spielzeug, Hosenbein der Person, Ast, Pfosten,
##     Tisch - die Hindernisse der Welt), der Hund geht nah heran, packt, zerrt mit Kopfschütteln und stemmt die Beine;
##     leichtes (Spielzeug) hebt er hoch und trägt es, Festes bleibt und er zieht daran. Nochmals = loslassen. Nichts in
##     Reichweite = kurzes Schnappen ins Leere. (Das Modell hat keinen Unterkiefer: das Maul selbst bewegt sich nicht.)
##     Ab 29.11.2026 09:07 (hund_beissziele.gd): Äste / Stöcke am Boden (kurze trägt er, lange schleift er), Wanderstöcke,
##     der Rucksack am Boden (Camp: am Griff geschleift), der getragene Rucksack (er hängt sich an den Riemen, die Person
##     wird leicht gezogen) und der Jackenärmel (nur wenn die Person sitzt, sich duckt oder kriecht).
##   * Wechsel zum Hund nur bis 25 m (Besitzer 29.11.2026, 17:39): weiter weg ruft der Wechsel ihn zuerst («Maggie kommt …»,
##     Befehl «Komm!») und schaltet um, sobald er höchstens 25 m entfernt ist (nochmals = Rufen abbrechen, nach 30 s aufgeben).
##     Gilt auch in den Kapiteln des ersten Spiels (kit_abenteuer.maggie_wechsel, MAGGIE_NAH).
##   * Tasten frei belegbar: erkunden_tasten.gd (Hinweise und Knöpfe zeigen die eigene Belegung).
## Lite: dasselbe (ein Hund), keine Erd-Krümel beim Graben, keine Pfotenspuren.
## Steuerbefehl {"action": "explore", "hund": {"steuern": bool, "trick": id, "befehl": komm | fuss | folgen,
##   "werfen": ball | stock | seil, "beissen": true, "sprung": auto | hoch | weit, "lauf": [vor, quer, Sekunden, galopp],
##   "person_folgt": bool}} - Zustand in explore.state() unter «person» → «hund».

const T = preload("res://scripts/i18n.gd")
const Gang = preload("res://scripts/hund_gang.gd")
const Tricks = preload("res://scripts/hund_tricks.gd")
const Quality = preload("res://scripts/quality.gd")
const UI = preload("res://scripts/ui_style.gd")
const Ziele = preload("res://scripts/hund_beissziele.gd")
const EFigur = preload("res://scripts/erkunden_figur.gd")

const V_TRAB := 1.9                  # m/s: Stick ganz (ohne Rennen) = Trab
const V_GALOPP := 6.5                # m/s: Rennen = Galopp
const WEIT := 25.0                   # m: weiter weg kommt der Hund hinter der Person wieder dazu
const GREIF_R := 0.6                 # m: so weit um die Schnauze sucht er etwas zum Festbeissen
const SPIELZEUGE := ["ball", "stock", "seil"]

var person
var wechsel_haken: Array = []        # [Callable(v: bool) -> bool] (Liste statt Hülle): true = «Person ⇄ Hund» ist dort erledigt
var ki_haken: Array = []             # [Callable(dt) -> bool] (Liste statt Hülle): true = sie führt den Hund in diesem Bild
var main
var steuert := false                 # true = man steuert den Hund
const NAH := 25.0                    # m: weiter weg wird der Hund zuerst gerufen (Besitzer 29.11.2026, 17:39)
const RUF_MAX := 30.0                # s: so lange wartet der Wechsel auf ihn, dann aufgeben
var fuer_mw_still := false           # «Das Hospiz» (horror_spiel.gd): MoveEye hört das Bellen nicht (kein Alarm durch Maggie)
var ruf_wechsel := false             # gerufen: sobald er höchstens NAH entfernt ist, wird umgeschaltet
var _ruf_t := 0.0
var benutzt := false                 # einmal gesteuert / gerufen: der Hund bleibt auch mit «Maggie» aus
var person_folgt := false            # beim Steuern des Hundes: die Person geht mit
var modus := "folgen"                # folgen | fuss | komm | holen | bringen | steht
var gang = null                      # hund_gang.gd am Hund
var _hund: Node3D = null
var spielzeug := {}                  # {art, node, v, zustand: hand | fliegt | liegt | maul, t}
var beissen := {}                    # {phase: hin | fest | schnapp, punkt, art, was, node, dyn, t} - art: leicht | fest | person |
                                     # tragen | ziehen | rucksack_boden (ein Ding der Welt) | rucksack | aermel (an der Person)
var _komm_t := 0.0
var _test := {}
var _rad: Control = null
var _layer: CanvasLayer
var _leiste: HFlowContainer
var _bar: PanelContainer
var _knoepfe := {}
var zeig_bis := -100.0               # beim Gamen: so lange bleibt die Leiste nach T (erkunden_pause.gd)
var _t_druck := -1.0                 # Taste T / ✚ → / L3: seit wann gehalten
var _t_quelle := ""
var _bellen_wav: AudioStream = null
var _erde: CPUParticles3D = null
var _loch: MeshInstance3D = null
var meldung := ""
var _sig := ""
var _nochmal := 0                      # phone across: the rows of the bar fit its new width only in the next frames
var _ziele: Node3D = null            # hund_beissziele.gd: Äste, Stöcke, Wanderstöcke um den Startplatz
var _ziele_szene := ""
var _riemen: MeshInstance3D = null   # der Riemen am getragenen Rucksack
var _zug := Vector3.ZERO             # so weit hat der Hund die Person schon gezogen (m, höchstens 0.5)
var _spaet: Node = null              # nach den Figuren und dem Gang: Riemen, Person lehnt sich (92)


func _ready() -> void:
	process_priority = -15
	_layer = CanvasLayer.new()
	_layer.layer = 6
	add_child(_layer)
	_bar = PanelContainer.new()
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(0.05, 0.07, 0.09, 0.7)
	sb.set_corner_radius_all(8)
	sb.set_content_margin_all(4)
	_bar.add_theme_stylebox_override("panel", sb)
	_layer.add_child(_bar)
	_leiste = HFlowContainer.new()
	_leiste.add_theme_constant_override("h_separation", 4)
	_leiste.add_theme_constant_override("v_separation", 4)
	_bar.add_child(_leiste)
	_knopf("wechsel", "", func(): umschalten(not steuert))
	_knopf("rad", T.t("Tricks …"), func(): pass)
	(_knoepfe["rad"] as Button).button_down.connect(func(): rad_halten(true, "knopf"))
	(_knoepfe["rad"] as Button).button_up.connect(func(): rad_halten(false, "knopf"))
	for e in Tricks.liste():
		var id := str(e["id"])
		_knopf("t_" + id, T.t(str(e["name"])), func(): trick(id))
	_knopf("komm", T.t("Komm!"), func(): befehl("komm"))
	_knopf("fuss", T.t("Bei Fuss"), func(): befehl("fuss"))
	_knopf("folgen", T.t("Folgen"), func(): befehl("folgen"))
	_knopf("pfolgt", "", func(): person_folgt = not person_folgt)
	_knopf("werfen", "", func(): werfen())
	_knopf("spielzeug", "", func(): spielzeug_wechseln())
	_rad = load("res://scripts/hund_rad.gd").new()
	_rad.visible = false
	var rl := CanvasLayer.new()                           # das Rad über allem anderen (Kompass, Uhr)
	rl.layer = 9
	add_child(rl)
	rl.add_child(_rad)
	_bar.visible = false
	_spaet = load("res://scripts/hund_spaet.gd").new()
	_spaet.hund = self
	add_child(_spaet)


func _knopf(id: String, text: String, cb: Callable) -> void:
	var b := Button.new()
	b.text = text
	b.focus_mode = Control.FOCUS_NONE
	b.add_theme_font_size_override("font_size", 13)
	b.pressed.connect(cb)
	_leiste.add_child(b)
	_knoepfe[id] = b


# ---- an / aus ---------------------------------------------------------------------------------------------------------
func an() -> bool:
	return person != null and person.ok() and bool(person.active) and person.ex != null and bool(person.ex.on)


func hund_gewuenscht() -> bool:
	"""soll es den Hund geben (erkunden_begleiter.gd baut ihn)?"""
	return steuert or benutzt or bool(main.get("ex_maggie"))


func hund() -> Node3D:
	var b = person.begleiter if person != null else null
	if b == null or not b._hund_da():
		return null
	return b.hund


func bereit() -> bool:
	return gang != null and is_instance_valid(gang) and gang.ok_


func abstand() -> float:
	"""m (flach) zwischen Person und Hund; -1 = es gibt den Hund (noch) nicht"""
	var h := hund()
	if h == null or not person.ok():
		return -1.0
	var a: Vector3 = person.actor.global_position
	return Vector2(h.global_position.x - a.x, h.global_position.z - a.z).length()


func umschalten(v: bool) -> void:
	"""Person (false) oder Hund (true) steuern. Zum Hund nur, wenn er höchstens NAH entfernt ist - sonst wird er zuerst
	gerufen («Maggie kommt …») und es schaltet um, sobald er nah ist (nochmals drücken = Rufen abbrechen).
	wechsel_haken (20.12.2026, Höhle mit Roboter-Labor): eine liefert true = dieselbe Taste hat dort ihre Aufgabe (zurück zur Figur)"""
	for h in wechsel_haken:
		if (h as Callable).is_valid() and bool((h as Callable).call(v)):
			return
	if v == steuert:
		return
	if v and abstand() > NAH:
		if ruf_wechsel:
			ruf_wechsel = false
			main.start_info = T.t("Rufen abgebrochen")
			return
		befehl("komm")
		ruf_wechsel = true
		_ruf_t = 0.0
		main.start_info = T.t("Maggie kommt … ({m} m) – dann steuerst du sie", {"m": int(abstand())})
		return
	ruf_wechsel = false
	steuert = v
	if v:
		benutzt = true
		modus = "steht"
		person.begleiter._hund_tick()
		_anbinden()
		person.regie.zu_maggie(true)
		main.start_info = T.t("Du steuerst jetzt den Hund") + _mit_taste_info(T.t("zurück zur Person"))
	else:
		modus = "folgen"
		person.regie.zur_folge(0.6)
		main.start_info = T.t("Du steuerst wieder die Person") + _mit_taste_info(T.t("Hund"))
	_beschriften()


func _anbinden() -> void:
	var h := hund()
	if h == null:
		gang = null
		_hund = null
		return
	if h == _hund and bereit():
		return
	_hund = h
	gang = Gang.neu(main, h)
	if gang == null:
		return
	h.add_child(gang)
	h.set_meta("hund_gang", true)
	gang.set_meta("nass_cb", func(): trick("schuetteln"))
	gang.ereignis.connect(_ereignis)
	if _erde != null and is_instance_valid(_erde):
		_erde.queue_free()
	_erde = null


func _ereignis(was: String) -> void:
	match was:
		"bellen":
			_bellen()
		"graben":
			_graben_fx()


# ---- Befehle ------------------------------------------------------------------------------------------------------------
func trick(id: String) -> bool:
	if not bereit():
		benutzt = true
		person.begleiter._hund_tick()
		_anbinden()
		if not bereit():
			return false
	if id == "festbeissen":
		festbeissen()
		return true
	if beissen.size() > 0:
		loslassen()
	if gang.trick == id and bool(Tricks.POSEN.get(id, {}).get("halten", false)):
		gang.trick_ende()                                  # nochmals = auflösen (Sitz, Platz, Schnüffeln …)
		return true
	if not steuert:
		modus = "steht"
		_komm_t = 3.0 if id in ["sitz", "platz", "maennchen", "schnueffeln"] else Tricks.dauer(id) + 0.3
	var ok: bool = gang.trick_start(id)
	if ok:
		meldung = T.t(str(Tricks.eintrag(id).get("name", id)))
	return ok


func befehl(b: String) -> void:
	benutzt = true
	if steuert:
		umschalten(false)
	person.begleiter._hund_tick()
	_anbinden()
	if bereit() and gang.trick != "":
		gang.trick_ende()
	modus = b
	_komm_t = 0.0
	meldung = {"komm": T.t("Komm!"), "fuss": T.t("Bei Fuss"), "folgen": T.t("Folgen")}.get(b, b)
	if b == "komm":
		_bellen()


func springen(art := "auto") -> bool:
	return bereit() and gang.springen(art)


# ---- jedes Bild ---------------------------------------------------------------------------------------------------------------
func _process(dt: float) -> void:
	if person == null:
		return
	if not an():
		_bar.visible = false
		_rad.visible = false
		if steuert and not (person.ok() and bool(person.active)):
			steuert = false
		if not beissen.is_empty():
			loslassen()
		_ziele_weg()
		if _riemen != null:
			_riemen.visible = false
		return
	_anbinden()
	_ziele_tick()
	_bar.visible = not person.ruhig() and not (person.gestalten != null and person.gestalten.offen) and not person.leisten_aus("hund")   # (21.12.2026)
	var sig := "%s|%s|%s|%s|%s|%s|%s|%s|%s" % [steuert, person_folgt, spielzeug_art(), gang.trick if bereit() else "", beissen.is_empty(),
			hund_gewuenscht(), bool(_bar.get_meta("zu", false)), get_viewport().get_visible_rect().size, T.version]
	sig += str(person.camp != null and person.camp.braucht_platz())   # (placing on a phone: the bar is small, see _layout)
	if person.touch != null and person.touch.quer():           # phone across: it follows the stick and the bar of «Erkunden»
		sig += "|%s|%s" % [person.touch.mitte(), main.handy.geh.position]
	if sig != _sig:                                         # (nur wenn sich etwas geändert hat: Leistung auf dem Pi)
		_sig = sig
		_beschriften()
		_layout()
		_nochmal = 2
	elif _nochmal > 0:
		_nochmal -= 1
		_layout()                                             # (the wrapped rows know their height only after a frame)
	_rad_tick()
	_spielzeug_tick(dt)
	if not bereit():
		return
	if ruf_wechsel:                                          # gerufen (umschalten): umschalten, sobald er nah ist
		_ruf_t += dt
		var d := abstand()
		if d >= 0.0 and d <= NAH:
			umschalten(true)
		elif _ruf_t > RUF_MAX or modus != "komm":
			ruf_wechsel = false
			if _ruf_t > RUF_MAX:
				main.start_info = T.t("Maggie kommt nicht durch – geh näher zu ihr")
	_beissen_tick(dt)
	if steuert:
		return                                             # die Eingabe kommt aus explore_person.gd (eingabe())
	_ki(dt)


func eingabe(ein: Dictionary, wunsch: Dictionary, dt: float) -> void:
	"""explore_person.gd: was die Tasten / Sticks wollen, für den gesteuerten Hund (mv = Welt x / z, relativ zur Ansicht)"""
	if not bereit():
		return
	var mv: Vector2 = ein.get("mv", Vector2.ZERO)
	if not _test.is_empty():
		_test["left"] = float(_test["left"]) - dt
		if float(_test["left"]) <= 0.0:
			_test = {}
		else:
			var f: Vector3 = gang.fwd()
			var r := f.cross(Vector3.UP)
			var tv: Vector2 = _test["v"]
			var w := f * tv.x + r * tv.y
			mv = Vector2(w.x, w.z)
			ein["run"] = bool(_test["run"])
	if _rad.visible:
		mv = Vector2.ZERO                                  # das Rad ist offen: der Stick wählt
	var v := V_GALOPP if bool(ein.get("run", false)) else V_TRAB
	if bool(ein.get("run", false)) and person.schnell_an(main):
		v = clampf(person.renn_tempo(main), V_GALOPP, Gang.V_MAX)
	if str(beissen.get("phase", "")) == "fest" and str(beissen.get("art", "")) in ["ziehen", "rucksack_boden"]:
		v = 0.9                                            # schleifen: langsam (und nie Galopp)
	gang.bewegen(Vector3(mv.x, 0, mv.y) * v)
	if bool(ein.get("sprung", false)) or bool(wunsch.get("sprung", false)) or bool(wunsch.get("klettern", false)):
		gang.springen("auto")
	if bool(wunsch.get("sitzen", false)):
		trick("sitz")
	if bool(wunsch.get("liegen", false)):
		trick("platz")
	if bool(wunsch.get("haltung", false)):
		trick("schnueffeln")


func person_ein(dt: float) -> Dictionary:
	"""die Person, während man den Hund steuert: steht still oder geht mit (bleibt ≈ 1.6 m hinter ihm)"""
	var ein := {"mv": Vector2.ZERO, "run": false, "sprung": false, "sprung_h": false, "aktion": false, "vor": 0.0, "quer": 0.0}
	if not person_folgt or not bereit():
		return ein
	var pp: Vector3 = person.figur.pos()
	var hp: Vector3 = gang.pos
	var d := Vector2(hp.x - pp.x, hp.z - pp.z)
	if d.length() > 1.7:
		ein["mv"] = d.normalized() * clampf((d.length() - 1.4) / 0.8, 0.35, 1.0)
		ein["run"] = d.length() > 4.0
	return ein


func test_lauf(v: Vector2, secs: float, galopp: bool) -> void:
	_test = {"v": v, "run": galopp, "left": secs}


# ---- der Hund, wenn man die Person steuert -------------------------------------------------------------------------------------
func _ki(dt: float) -> void:
	var a: Node3D = person.actor
	var pp: Vector3 = person.figur.pos()
	var ph := float(a.heading)
	var pf := Vector3(-sin(ph), 0, -cos(ph))
	var pr := pf.cross(Vector3.UP)
	var hp: Vector3 = gang.pos
	var dist := Vector2(hp.x - pp.x, hp.z - pp.z).length()
	if dist > WEIT or absf(hp.y - pp.y) > 4.0:            # zu weit (Schnelllauf, Klettern): hinter der Person wieder dazu
		var w: Vector3 = pp - pf * 1.4
		var q: Vector2 = main.keep_out(Vector2(w.x, w.z), 0.25, true, true)
		gang.setzen(Vector3(q.x, 0, q.y), ph)
		return
	for h in ki_haken:                                       # «Das Hospiz»: Maggie zeigt den Weg (hospiz_wege.gd)
		if (h as Callable).is_valid() and bool((h as Callable).call(dt)):
			return
	var p_v := float(a.cur_speed)
	gang.blick = pp + Vector3(0, 1.5, 0) if p_v < 0.3 else null
	match modus:
		"holen", "bringen":
			_holen_ki(dt, pp, pf)
			return
		"steht":
			_komm_t -= dt
			gang.bewegen(Vector3.ZERO)
			if _komm_t <= 0.0 and gang.trick == "" and beissen.is_empty():
				modus = "folgen"
			elif _komm_t <= 0.0 and gang.trick != "" and dist > 3.0:
				gang.trick_ende()
				modus = "folgen"
			return
		"komm":                                               # her, vor die Person, sitzen
			var z: Vector3 = pp + pf * 0.75
			if _hin(z, 7.0, 0.2):
				gang.drehen_zu(pp)
				if gang.trick == "" and absf(wrapf(_winkel_zu(pp) - float(gang.heading), -PI, PI)) < 0.3:
					gang.trick_start("sitz")
					modus = "steht"
					_komm_t = 3.0
			return
		"fuss":                                               # links neben dem Knie, Schulter auf Höhe des Beins
			var z2: Vector3 = pp - pr * 0.5 + pf * 0.1 + pf * clampf(p_v * 0.25, 0.0, 0.4)
			_hin(z2, maxf(2.0, p_v * 1.5 + 1.0), 0.12, p_v)
			if p_v < 0.2 and hp.distance_to(z2) < 0.3:
				gang.drehen_zu(gang.pos + pf)
			return
	# folgen: hinten rechts, mit Abstand; wartet, wenn die Person steht (schnüffelt dann)
	var z3: Vector3 = pp - pf * 1.3 + pr * 0.6
	if p_v < 0.2 and dist < 2.6:
		gang.bewegen(Vector3.ZERO)
		return
	_hin(z3, clampf(p_v * 1.2 + 1.5, 1.6, Gang.V_MAX), 0.35, p_v)


func _winkel_zu(p: Vector3) -> float:
	var d: Vector3 = p - gang.pos
	return atan2(-d.x, -d.z)


func _hin(z: Vector3, vmax: float, r: float, mit := 0.0) -> bool:
	"""zum Punkt z laufen (abbremsen), true = angekommen"""
	var d := Vector3(z.x - gang.pos.x, 0, z.z - gang.pos.z)
	var l := d.length()
	if l < r:
		gang.bewegen(Vector3.ZERO)
		return true
	var v := clampf(l * 2.0 + mit * 0.8, 0.4, vmax)
	gang.bewegen(d / l * v)
	return false


# ---- Spielzeug: werfen, holen, bringen -------------------------------------------------------------------------------------
func spielzeug_art() -> String:
	var a := str(main.get_meta("hund_spielzeug", "ball"))
	return a if a in SPIELZEUGE else "ball"


func spielzeug_wechseln() -> void:
	var i := SPIELZEUGE.find(spielzeug_art())
	main.set_meta("hund_spielzeug", SPIELZEUGE[(i + 1) % SPIELZEUGE.size()])
	if not spielzeug.is_empty() and str(spielzeug["zustand"]) in ["liegt", "hand"]:
		_spielzeug_weg()
	_beschriften()


func _spielzeug_bauen(art: String) -> Node3D:
	var n := Node3D.new()
	n.name = "hund_spielzeug"
	var mi := MeshInstance3D.new()
	var mt := StandardMaterial3D.new()
	mt.roughness = 0.7
	match art:
		"stock":
			var c := CylinderMesh.new()
			c.top_radius = 0.012
			c.bottom_radius = 0.016
			c.height = 0.42
			c.radial_segments = 6
			mi.mesh = c
			mi.rotation = Vector3(0, 0, PI / 2.0)
			mt.albedo_color = Color(0.45, 0.31, 0.18)
		"seil":
			var c2 := CapsuleMesh.new()
			c2.radius = 0.018
			c2.height = 0.34
			c2.radial_segments = 8
			mi.mesh = c2
			mi.rotation = Vector3(0, 0, PI / 2.0)
			mt.albedo_color = Color(0.85, 0.25, 0.2)
			for s in [-1.0, 1.0]:                              # die Knoten an den Enden
				var k := MeshInstance3D.new()
				var sm := SphereMesh.new()
				sm.radius = 0.03
				sm.height = 0.06
				sm.radial_segments = 8
				sm.rings = 4
				k.mesh = sm
				k.position = Vector3(0.17 * s, 0, 0)
				var km := StandardMaterial3D.new()
				km.albedo_color = Color(0.95, 0.9, 0.8)
				k.material_override = km
				n.add_child(k)
		_:
			var sm2 := SphereMesh.new()
			sm2.radius = 0.033
			sm2.height = 0.066
			sm2.radial_segments = 12
			sm2.rings = 6
			mi.mesh = sm2
			mt.albedo_color = Color(0.85, 0.95, 0.2)
	mi.material_override = mt
	n.add_child(mi)
	main.add_child(n)
	return n


func _spielzeug_weg() -> void:
	if not spielzeug.is_empty() and is_instance_valid(spielzeug["node"]):
		(spielzeug["node"] as Node3D).queue_free()
	spielzeug = {}


func werfen() -> bool:
	"""die Person wirft das Spielzeug (in Blickrichtung der Kamera); steuert man die Person, holt der Hund es"""
	if not person.ok():
		return false
	if not spielzeug.is_empty() and str(spielzeug["zustand"]) == "maul":
		loslassen()
	_spielzeug_weg()
	var art := spielzeug_art()
	var n := _spielzeug_bauen(art)
	var a: Node3D = person.actor
	var yaw: float = person._view_yaw() if not steuert else float(gang.heading) if bereit() else float(a.heading)
	var dir := Vector3(-sin(yaw), 0, -cos(yaw))
	n.global_position = person.figur.pos() + Vector3(0, 1.35, 0) + dir * 0.3
	var weit := randf_range(7.0, 10.0)
	spielzeug = {"art": art, "node": n, "v": dir * weit + Vector3(0, 4.2, 0), "zustand": "fliegt", "t": 0.0,
			"dreh": Vector3(randf_range(-9, 9), randf_range(-4, 4), randf_range(-9, 9)) if art != "ball" else Vector3.ZERO}
	a.heading = yaw
	a.rotation.y = yaw
	a.aktion("zeigen", 0.7)
	benutzt = true
	person.begleiter._hund_tick()
	_anbinden()
	if bereit() and not steuert:
		if gang.trick != "":
			gang.trick_ende()
		modus = "holen"
	meldung = T.t("Hol's!")
	return true


func _spielzeug_tick(dt: float) -> void:
	if spielzeug.is_empty():
		return
	var n: Node3D = spielzeug["node"]
	if not is_instance_valid(n):
		spielzeug = {}
		return
	if dt > 0.05 and str(spielzeug["zustand"]) == "fliegt":
		# 24.12.2026: Schritte von höchstens 0,05 s. Unter etwa 5 Bildern/s gab die Schwerkraft eines Bildes dem Ball am Boden immer
		# wieder genug Schwung: er kam nie zur Ruhe und der Hund stand wartend daneben
		var k := ceili(minf(dt, 1.0) / 0.05 - 0.001)
		for i in range(k):
			_spielzeug_tick(minf(dt, 1.0) / k)
		return
	spielzeug["t"] = float(spielzeug["t"]) + dt
	match str(spielzeug["zustand"]):
		"fliegt":                                             # Flug mit Aufprallen (Ball springt, Stock / Seil kaum)
			var v: Vector3 = spielzeug["v"]
			v.y -= 9.81 * dt
			var p := n.global_position + v * dt
			var q: Vector2 = main.keep_out(Vector2(p.x, p.z), 0.05, true, true)
			if Vector2(q.x - p.x, q.y - p.z).length() > 0.001:
				v = Vector3(-v.x * 0.3, v.y, -v.z * 0.3)
			p.x = q.x
			p.z = q.y
			var g: float = main.ground_y(p.x, p.z) + _radius()
			if p.y <= g:
				p.y = g
				var bounce := 0.5 if str(spielzeug["art"]) == "ball" else 0.15
				v = Vector3(v.x * 0.7, -v.y * bounce, v.z * 0.7)
				if absf(v.y) < 0.6:
					v.y = 0.0
					var hv := Vector2(v.x, v.z)
					hv = hv.move_toward(Vector2.ZERO, (3.0 if str(spielzeug["art"]) == "ball" else 9.0) * dt)
					v = Vector3(hv.x, 0, hv.y)
					if hv.length() < 0.05:
						spielzeug["zustand"] = "liegt"
						n.rotation = Vector3(0, n.rotation.y, 0)
			spielzeug["v"] = v
			n.global_position = p
			var dr: Vector3 = spielzeug.get("dreh", Vector3.ZERO)
			if v.y != 0.0 and dr != Vector3.ZERO:
				n.rotation += dr * dt
			elif str(spielzeug["art"]) == "ball":
				n.rotation.x -= Vector2(v.x, v.z).length() / 0.033 * dt
		"liegt":
			var p2 := n.global_position
			p2.y = main.ground_y(p2.x, p2.z) + _radius()
			n.global_position = p2
		"maul":
			if not bereit():
				spielzeug["zustand"] = "fliegt"
				spielzeug["v"] = Vector3.ZERO
				return
			var hd := (_hund.get("head") as Node3D)
			var m: Vector3 = gang.schnauze() + hd.global_transform.basis * Vector3(0, -0.02, 0.035)
			n.global_position = n.global_position.lerp(m, clampf(dt * 25.0, 0.0, 1.0))
			n.global_rotation = Vector3(0, float(gang.heading) + hd.rotation.y + PI / 2.0 + hd.rotation.z * 0.8 * 0.0, hd.rotation.z * 1.4)
	if steuert and bereit() and str(spielzeug["zustand"]) == "liegt" and beissen.is_empty():
		if gang.schnauze().distance_to(n.global_position) < 0.17:
			_packen_leicht(n.global_position, "spielzeug")    # der gesteuerte Hund nimmt es auf, wenn die Schnauze dran ist
	if bereit() and str(spielzeug["zustand"]) == "maul" and steuert:
		var pp: Vector3 = person.figur.pos()
		if Vector2(gang.pos.x - pp.x, gang.pos.z - pp.z).length() < 0.9 and gang.tempo < 0.3 and float(beissen.get("t", 0.0)) > 1.0:
			loslassen()                                         # vor der Person abgelegt
			meldung = T.t("Gebracht!")


func _radius() -> float:
	return {"ball": 0.033, "stock": 0.016, "seil": 0.03}.get(str(spielzeug.get("art", "ball")), 0.03)


func _holen_ki(dt: float, pp: Vector3, pf: Vector3) -> void:
	if spielzeug.is_empty():
		modus = "folgen"
		return
	var n: Node3D = spielzeug["node"]
	var zs := str(spielzeug["zustand"])
	if modus == "holen":
		if zs == "maul":
			modus = "bringen"
			return
		var tp: Vector3 = n.global_position
		if zs == "fliegt":
			var v: Vector3 = spielzeug["v"]
			tp += Vector3(v.x, 0, v.z) * 0.6                 # dorthin, wo es hinfällt
		var hz := Vector3(tp.x, 0, tp.z) - Vector3(gang.pos.x, 0, gang.pos.z)
		var l := hz.length()
		var zu: Vector3 = tp - hz.normalized() * 0.3 if l > 0.01 else tp
		var near := l < 0.6
		var t_h := float(spielzeug.get("t_holen", 0.0)) + dt
		spielzeug["t_holen"] = t_h
		if near and zs == "liegt":
			gang.kopf_ziel = n.global_position
			_hin(zu, 0.6, 0.06)
			spielzeug["t_nah"] = float(spielzeug.get("t_nah", 0.0)) + dt
			if gang.schnauze().distance_to(n.global_position) < 0.12 or l < 0.33 or float(spielzeug["t_nah"]) > 1.5:
				_packen_leicht(n.global_position, "spielzeug")   # (nicht ganz heran, z. B. an einem Zelt: er streckt sich)
		else:
			gang.kopf_ziel = null
			_hin(zu, 7.5, 0.05)
			if zs == "liegt" and t_h > 12.0:                   # unerreichbar (hinter einem Hindernis): aufgeben
				modus = "folgen"
				gang.kopf_ziel = null
				meldung = T.t("Nicht erreichbar")
		return
	# bringen: zur Person, vor ihr ablegen, sitzen
	var z: Vector3 = pp + pf * 0.7
	if _hin(z, 4.0, 0.25):
		gang.drehen_zu(pp)
		loslassen()
		gang.trick_start("sitz")
		modus = "steht"
		_komm_t = 2.0
		meldung = T.t("Gebracht!")


# ---- Festbeissen (Spezialtrick, Besitzer 29.11.2026) -----------------------------------------------------------------------
func festbeissen() -> void:
	"""Taste G / ✚ → / Knopf: festbeissen, nochmals = loslassen"""
	if not bereit():
		return
	if not beissen.is_empty():
		loslassen()
		return
	if gang.trick != "":
		gang.trick_ende()
	var z := greifbar()
	if z.is_empty():
		beissen = {"phase": "schnapp", "t": 0.0}
		gang.trick_start("beissen_schnapp")
		meldung = T.t("Schnapp! (nichts in Reichweite)")
		return
	beissen = {"phase": "hin", "t": 0.0, "punkt": z["punkt"], "art": z["art"], "was": z["was"], "dyn": z.get("dyn", ""), "node": z.get("node", null)}
	if not steuert:
		modus = "steht"
		_komm_t = 1.0e9
	meldung = T.t("Festbeissen") + " · " + T.t(str(z["was"]))


func greifbar() -> Dictionary:
	"""der nächste Punkt in Reichweite der Schnauze: {punkt, art (leicht | fest | person), was} oder {}"""
	var s: Vector3 = gang.schnauze()
	var best := {}
	var bd := GREIF_R
	if not spielzeug.is_empty() and is_instance_valid(spielzeug["node"]) and str(spielzeug["zustand"]) in ["liegt", "fliegt"]:
		var p: Vector3 = (spielzeug["node"] as Node3D).global_position
		var d := s.distance_to(p)
		if d < bd:
			bd = d
			best = {"punkt": p, "art": "leicht", "was": {"ball": "Ball", "stock": "Stock", "seil": "Zerrseil"}[str(spielzeug["art"])]}
	if person.ok():                                        # das Hosenbein (unten am Bein, auf der Seite zum Hund)
		var pp: Vector3 = person.figur.pos()
		var to := Vector3(s.x - pp.x, 0, s.z - pp.z)
		var hb: Vector3 = pp + (to.normalized() * 0.12 if to.length() > 0.01 else Vector3.ZERO) + Vector3(0, 0.24, 0)
		var d2 := s.distance_to(hb)
		if d2 < bd:
			bd = d2
			best = {"punkt": hb, "art": "person", "was": "Hosenbein", "dyn": "hosenbein"}
		var pa: Node3D = person.actor
		if _traegt_rucksack() and _riemen != null and _riemen.visible:   # der Riemen unten am Rucksack (hinter der Person)
			var re := riemen_ende()
			var hinten: float = (pa.global_transform.basis.inverse() * (gang.pos - pp)).z   # (der Körper des Hundes, nicht die Schnauze)
			var d4 := _abstand(s, re) * (0.35 if hinten > 0.05 else 1.4)
			if d4 < bd or (hinten > 0.05 and d4 < GREIF_R):          # hinter der Person: der Riemen geht dem Hosenbein vor
				bd = d4
				best = {"punkt": re, "art": "rucksack", "was": "Rucksack-Riemen", "dyn": "rucksack"}
		if str(person.haltung) in ["sitzen", "geduckt", "kriechen"]:   # der Ärmel: nur wenn die Person sitzt, kniet, sich bückt
			var ap: Vector3 = Ziele.aermel_punkt(pa, s)
			if ap != Vector3.INF:
				var d5 := _abstand(s, ap) * 0.8
				if d5 < bd:
					bd = d5
					best = {"punkt": ap, "art": "aermel", "was": "Jackenärmel", "dyn": "aermel"}
	for n in get_tree().get_nodes_in_group(Ziele.GRUPPE):     # Äste, Stöcke, Wanderstöcke, der Rucksack am Boden
		var nd := n as Node3D
		if nd == null or not nd.is_visible_in_tree():
			continue
		var gp: Vector3 = nd.global_transform * (nd.get_meta("beiss_griff", Vector3.ZERO) as Vector3)
		var d6 := _abstand(s, gp)
		if d6 < bd:
			bd = d6
			best = {"punkt": gp, "art": str(nd.get_meta("beiss_art", "tragen")), "was": str(nd.get_meta("beiss_was", "Stock")), "node": nd}
	if main.has_method("_ob_near"):                         # Äste, Pfosten, Tische, Zelte: die Hindernisse der Welt (fest)
		var q := Vector2(s.x, s.z)
		for o in main._ob_near(q):
			var r: Array = main._ob_closest(o, q)
			var cp: Vector2 = r[0]
			var p3 := Vector3(cp.x, s.y, cp.y)
			p3.y = clampf(s.y, main.ground_y(cp.x, cp.y) + 0.12, main.ground_y(cp.x, cp.y) + 0.38)
			var d3 := s.distance_to(p3)
			if d3 < bd:
				bd = d3
				best = {"punkt": p3, "art": "fest", "was": "Ast / Pfosten"}
	return best


func _abstand(s: Vector3, p: Vector3) -> float:
	"""wie weit ein Punkt von der Schnauze ist; was höher liegt, erreicht der Hund mit einem Sprung (zählt weniger)"""
	var h := Vector2(p.x - s.x, p.z - s.z).length()
	var dy := p.y - s.y
	var v := maxf(0.0, dy - 0.3) * 0.4 if dy > 0.0 else dy
	return sqrt(h * h + v * v)


func _traegt_rucksack() -> bool:
	if person == null or not person.ok():
		return false
	var fd = main.get("ex_figur")
	return bool(EFigur.norm(fd if fd is Dictionary else {}).get("rucksack", false))


func riemen_ende() -> Vector3:
	"""wo das Ende des Riemens jetzt hängt (Welt)"""
	if _riemen == null or not person.ok():
		return Vector3.ZERO
	return _riemen.global_transform * Vector3(0, 0.5, 0)


func _dyn_punkt():
	"""der Punkt eines Ziels an der Person - jedes Bild neu (sie bewegt sich)"""
	var s: Vector3 = gang.schnauze()
	match str(beissen.get("dyn", "")):
		"rucksack":
			var an_: Vector3 = Ziele.riemen_anker(person.actor)
			return an_ + Vector3(0, -Ziele.RIEMEN_L, 0) if str(beissen.get("phase", "")) != "fest" else riemen_ende()
		"aermel":
			var ap: Vector3 = Ziele.aermel_punkt(person.actor, s)
			return ap if ap != Vector3.INF else null
		"hosenbein":
			var pp: Vector3 = person.figur.pos()
			var to := Vector3(s.x - pp.x, 0, s.z - pp.z)
			return pp + (to.normalized() * 0.12 if to.length() > 0.01 else Vector3.ZERO) + Vector3(0, 0.24, 0)
	var nd = beissen.get("node", null)
	if nd != null and is_instance_valid(nd) and str(beissen.get("phase", "")) == "hin":
		return (nd as Node3D).global_transform * ((nd as Node3D).get_meta("beiss_griff", Vector3.ZERO) as Vector3)
	return null


func _packen_leicht(p: Vector3, was: String) -> void:
	beissen = {"phase": "fest", "t": 0.0, "punkt": p, "art": "leicht", "was": was}
	spielzeug["zustand"] = "maul"
	gang.kopf_ziel = null
	if steuert:
		meldung = T.t("Aufgenommen")


func loslassen() -> void:
	if beissen.is_empty():
		return
	var alt := beissen
	beissen = {}
	var nd = alt.get("node", null)
	if nd != null and is_instance_valid(nd) and str(alt.get("phase", "")) == "fest":
		Ziele.boden_legen(main, nd)                       # liegt dort, wo er es fallen lässt
		if str(alt.get("art", "")) == "rucksack_boden":
			_camp_nachfuehren(nd)
	if person != null and person.ok() and str(alt.get("art", "")) in ["person", "rucksack", "aermel"]:
		var pa: Node3D = person.actor
		pa.rotation.x = 0.0
		pa.rotation.z = 0.0
	_zug = Vector3.ZERO
	if bereit():
		gang.kopf_ziel = null
		gang.kopf_extra = Vector3.ZERO
		if gang.trick in ["beissen_zerren", "beissen_schnapp", "beissen_hoch"]:
			gang.trick_ende()
	if not spielzeug.is_empty() and str(spielzeug["zustand"]) == "maul":
		spielzeug["zustand"] = "fliegt"
		spielzeug["v"] = (Vector3(-sin(float(gang.heading)), 0, -cos(float(gang.heading))) * 0.6) if bereit() else Vector3.ZERO
	if not steuert and modus == "steht" and _komm_t > 1.0e8:
		_komm_t = 0.5


func _beissen_tick(dt: float) -> void:
	if beissen.is_empty():
		return
	beissen["t"] = float(beissen["t"]) + dt
	var t := float(beissen["t"])
	match str(beissen["phase"]):
		"schnapp":
			gang.kopf_extra = Vector3(-0.3, 0, 0) * sin(clampf(t / 0.3, 0.0, 1.0) * PI)
			if t > 0.45:
				beissen = {}
				gang.kopf_extra = Vector3.ZERO
		"hin":                                                 # nah heran, der Kopf richtet sich auf den Punkt
			var dp = _dyn_punkt()
			if dp != null:
				beissen["punkt"] = dp
			var p: Vector3 = beissen["punkt"]
			gang.kopf_ziel = p
			var s: Vector3 = gang.schnauze()
			var d := Vector3(p.x - s.x, 0, p.z - s.z)
			var hoch: bool = p.y - gang.pos.y > 0.55            # (Riemen, Ärmel einer sitzenden Person: mit einem Satz hoch)
			var nah := 0.2 if hoch else 0.05
			if d.length() > nah and t < 2.5:
				gang.bewegen(d.normalized() * clampf(d.length() * 3.0, 0.25, 0.8))
			else:
				gang.bewegen(Vector3.ZERO)
			if (s.distance_to(p) < 0.1 or (hoch and d.length() < 0.25)) or t > 2.0:
				if str(beissen["art"]) == "leicht":
					_packen_leicht(p, str(beissen["was"]))
					gang.trick_start("beissen_zerren")
				else:
					beissen["phase"] = "fest"
					beissen["t"] = 0.0
					beissen["hoch"] = hoch
					gang.trick_start("beissen_hoch" if hoch else "beissen_zerren")
					beissen["seite"] = 1.0 if randf() < 0.5 else -1.0
				_bellen_kurz()
		"fest":
			if str(beissen["art"]) == "leicht":                # hoch, tragen; im Stand zerren und schütteln
				gang.kopf_ziel = null
				var zerr: bool = gang.tempo < 0.2
				gang.kopf_extra = Vector3(0.1 + 0.05 * sin(t * 3.0), 0.35 * sin(t * 11.0), 0.25 * sin(t * 11.0 - 0.5)) * (1.0 if zerr else 0.25)
				if gang.trick == "beissen_zerren" and gang.tempo > 0.3:
					gang.trick_ende()
			elif str(beissen["art"]) in ["tragen", "ziehen", "rucksack_boden"]:   # ein Ding der Welt: tragen oder schleifen
				var nd = beissen.get("node", null)
				if nd == null or not is_instance_valid(nd):
					beissen = {}
					return
				gang.kopf_ziel = null
				var zerr2: bool = gang.tempo < 0.2
				gang.kopf_extra = Vector3(0.06 + 0.04 * sin(t * 3.0), 0.3 * sin(t * 10.0), 0.22 * sin(t * 10.0 - 0.5)) * (1.0 if zerr2 else 0.2)
				if not steuert:
					gang.bewegen(Vector3.ZERO)
				if zerr2 and gang.trick == "":
					gang.trick_start("beissen_zerren")
				elif not zerr2 and gang.trick == "beissen_zerren":
					gang.trick_ende()
				if not beissen.has("hoehe"):
					beissen["hoehe"] = Ziele.hoehe(nd)
			else:                                              # fest: dranbleiben, zurück ziehen, Kopf schütteln
				var dp2 = _dyn_punkt()
				if dp2 != null and str(beissen.get("dyn", "")) != "rucksack":
					beissen["punkt"] = dp2
				var p2: Vector3 = beissen["punkt"]
				gang.kopf_ziel = p2 if str(beissen.get("dyn", "")) != "rucksack" else Ziele.riemen_anker(person.actor) + Vector3(0, -Ziele.RIEMEN_L, 0)
				var zug := 0.5 + 0.5 * sin(t * 4.5)
				gang.kopf_extra = Vector3(0.0, 0.18 * sin(t * 12.0), 0.3 * sin(t * 12.0 - 0.4)) * (0.5 + 0.5 * zug)
				gang.bewegen(Vector3.ZERO)
				var tr := "beissen_hoch" if bool(beissen.get("hoch", false)) else "beissen_zerren"
				if gang.pose != null and tr == "beissen_zerren":
					gang.pose["z"] = 0.02 + 0.03 * zug              # das Gewicht nach hinten, im Takt des Ziehens
				if gang.trick != tr:
					gang.trick_start(tr)
				if str(beissen["art"]) in ["person", "rucksack", "aermel"] and person.ok():
					beissen["zug"] = zug                           # (die Person schwankt / lehnt sich: spaet(), nach den Figuren)
				if steuert and gang.want.length() > 0.5 and t > 0.5:
					loslassen()


# ---- Beiss-Ziele in der Welt, Riemen, die Person wird gezogen -----------------------------------------------------------------
func _ziele_tick() -> void:
	"""Äste, Stöcke und Wanderstöcke um den Platz, wo der Hund dazukommt (einmal pro Welt)"""
	if not hund_gewuenscht() or not person.ok():
		return
	if _ziele != null and is_instance_valid(_ziele) and _ziele_szene == str(main.scene):
		return
	_ziele_weg()
	_ziele = Node3D.new()
	_ziele.name = "hund_beissziele"
	main.add_child(_ziele)
	_ziele_szene = str(main.scene)
	Ziele.streuen(main, person.figur.pos(), _ziele, hash(_ziele_szene) & 0x7fffffff)


func _ziele_weg() -> void:
	if _ziele != null and is_instance_valid(_ziele):
		for c in _ziele.get_children():
			c.remove_from_group(Ziele.GRUPPE)
		_ziele.queue_free()
	_ziele = null
	_ziele_szene = ""


func ziele() -> Array:
	return get_tree().get_nodes_in_group(Ziele.GRUPPE)


func _camp_rucksack() -> void:
	"""der Rucksack, der im Camp steht (erkunden_camp.gd), wird ein Ziel: am Griff oben packen und schleifen"""
	var c = person.get("camp")
	if c == null:
		return
	for e in c.stehen:
		var n = e.get("node", null)
		if str(e.get("id", "")) == "rucksack" and n != null and is_instance_valid(n) and not (n as Node).is_in_group(Ziele.GRUPPE):
			var h := Ziele.hoehe(n)
			n.set_meta("beiss_art", "rucksack_boden")
			n.set_meta("beiss_was", "Rucksack")
			n.set_meta("beiss_griff", Vector3(0, h, 0))
			(n as Node).add_to_group(Ziele.GRUPPE)


func _camp_nachfuehren(n: Node3D) -> void:
	"""der Hund hat den Rucksack verschleppt: das Camp merkt sich den neuen Platz"""
	var c = person.get("camp")
	if c == null:
		return
	for i in range(c.stehen.size()):
		var e: Dictionary = c.stehen[i]
		if e.get("node", null) == n:
			c.stehen[i] = c._eintrag(str(e["id"]), n.global_position, n.global_rotation.y, n)
			if c.has_method("speichern"):
				c.speichern()


func spaet(dt: float) -> void:
	"""nach den Figuren (hund_spaet.gd, process_priority 92: nach hund_gang.gd): das getragene / geschleifte Ding an der Schnauze, der Riemen
	am Rucksack, die Person lehnt sich / wird gezogen"""
	if person == null or not an() or not person.ok():
		return
	_camp_rucksack()
	if bereit() and str(beissen.get("phase", "")) == "fest":
		var nd = beissen.get("node", null)
		if nd != null and is_instance_valid(nd):
			var hd2 := (_hund.get("head") as Node3D)
			var yaw2: float = float(gang.heading) + (hd2.rotation.y if hd2 != null else 0.0)
			var sn: Vector3 = gang.schnauze()
			match str(beissen["art"]):
				"tragen":
					Ziele.tragen(nd, sn, yaw2, hd2.rotation.z if hd2 != null else 0.0)
				"ziehen":
					Ziele.schleifen(main, nd, sn, yaw2, float(beissen.get("seite", 1.0)))
				"rucksack_boden":
					Ziele.rucksack_schleifen(main, nd, sn, yaw2, float(beissen.get("hoehe", 0.5)))
	var pack := _traegt_rucksack() and hund_gewuenscht()
	if pack and _riemen == null:
		_riemen = Ziele.riemen_bauen(main)
	if _riemen != null:
		_riemen.visible = pack and not person.ruhig()
		if pack:
			var an_: Vector3 = Ziele.riemen_anker(person.actor)
			var tn: float = main.now()
			var e := an_ + Vector3(0.015 * sin(tn * 2.1), -Ziele.RIEMEN_L, 0.012 * sin(tn * 1.7))
			if str(beissen.get("art", "")) == "rucksack" and str(beissen.get("phase", "")) == "fest" and bereit():
				e = gang.schnauze()
			Ziele.riemen_setzen(_riemen, an_, e)
	if str(beissen.get("phase", "")) != "fest" or not str(beissen.get("art", "")) in ["person", "rucksack", "aermel"] or not bereit():
		return
	var pa: Node3D = person.actor
	var zug := float(beissen.get("zug", 0.5))
	var t2 := float(beissen.get("t", 0.0))
	var zu_hund: Vector3 = pa.global_transform.basis.inverse() * (gang.pos - pa.global_position)
	var lz := Vector2(zu_hund.x, zu_hund.z).normalized() if Vector2(zu_hund.x, zu_hund.z).length() > 0.01 else Vector2.ZERO
	match str(beissen["art"]):
		"person":
			pa.rotation.z = 0.025 * sin(t2 * 4.5)              # (spielerisch: die Person schwankt ein wenig)
		"aermel":
			pa.rotation.z = -lz.x * (0.03 + 0.03 * zug)        # zum Hund hin gezogen, im Takt
			pa.rotation.x = lz.y * 0.02 * zug
		"rucksack":                                          # der Hund hängt hinten am Riemen: die Person lehnt sich zurück,
			pa.rotation.x = lz.y * (0.05 + 0.05 * zug)         # ein kleiner Schritt nach hinten (höchstens 0.5 m)
			pa.rotation.z = -lz.x * 0.04 * zug
			if float(pa.get("cur_speed")) < 0.3 and _zug.length() < 0.5:
				var w := Vector3(gang.pos.x - pa.global_position.x, 0, gang.pos.z - pa.global_position.z)
				if w.length() > 0.35:
					var dz := w.normalized() * 0.12 * zug * dt
					_zug += dz
					pa.global_position += dz


# ---- Bellen, Graben ------------------------------------------------------------------------------------------------------
func _bellen() -> void:
	if not bereit():
		return
	var p: Vector3 = gang.schnauze()
	if not fuer_mw_still:
		main.add_sound(-8.0, p, 0.6)                        # MoveEye hört es (Mikrofon)
	if not bool(main.sound_on) or DisplayServer.get_name() == "headless":
		return
	if _bellen_wav == null:
		var mh = person.begleiter.get("_mh")
		if mh != null and mh.has_method("_synth"):
			_bellen_wav = mh._synth("bark", [[0.0, 0.16, 720.0, 520.0, 1.0], [0.28, 0.16, 720.0, 520.0, 1.0]], 0.44)
	if _bellen_wav == null:
		return
	var pl := AudioStreamPlayer3D.new()
	pl.stream = _bellen_wav
	pl.unit_size = 8.0
	pl.volume_db = -2.0
	main.add_child(pl)
	pl.global_position = p
	pl.finished.connect(pl.queue_free)
	pl.play()


func _bellen_kurz() -> void:
	if bereit():
		if not fuer_mw_still:
			main.add_sound(-14.0, gang.schnauze(), 0.3)


func _graben_fx() -> void:
	if not bereit():
		return
	var vorn: Vector3 = gang.pos + gang.fwd() * 0.2
	if _loch == null or not is_instance_valid(_loch) or _loch.global_position.distance_to(vorn) > 0.3:
		_loch = MeshInstance3D.new()
		var cm := CylinderMesh.new()
		cm.top_radius = 0.06
		cm.bottom_radius = 0.06
		cm.height = 0.004
		cm.radial_segments = 12
		_loch.mesh = cm
		var mt := StandardMaterial3D.new()
		mt.albedo_color = Color(0.22, 0.16, 0.1)
		_loch.material_override = mt
		main.add_child(_loch)
		_loch.global_position = Vector3(vorn.x, main.ground_y(vorn.x, vorn.z) + 0.003, vorn.z)
		_loch.scale = Vector3(0.4, 1, 0.5)
	_loch.scale = Vector3(minf(1.6, _loch.scale.x + 0.08), 1, minf(1.9, _loch.scale.z + 0.09))
	if Quality.lite():
		return
	if _erde == null or not is_instance_valid(_erde):
		_erde = CPUParticles3D.new()
		_erde.amount = 12
		_erde.lifetime = 0.6
		_erde.one_shot = false
		_erde.direction = Vector3(0, 0.9, 1.0)
		_erde.spread = 25.0
		_erde.initial_velocity_min = 1.0
		_erde.initial_velocity_max = 2.0
		_erde.gravity = Vector3(0, -9.8, 0)
		var sm := SphereMesh.new()
		sm.radius = 0.012
		sm.height = 0.024
		sm.radial_segments = 5
		sm.rings = 3
		_erde.mesh = sm
		var m2 := StandardMaterial3D.new()
		m2.albedo_color = Color(0.36, 0.27, 0.18)
		_erde.material_override = m2
		_erde.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		_hund.add_child(_erde)
		_erde.position = Vector3(0, 0.05, -0.08)
	_erde.emitting = true
	get_tree().create_timer(0.35).timeout.connect(func(): if is_instance_valid(_erde) and (gang == null or gang.trick != "graben"): _erde.emitting = false)


# ---- Trick-Rad ----------------------------------------------------------------------------------------------------------
func rad_halten(an_: bool, quelle: String) -> bool:
	"""T / ✚ → / L3 / Knopf «Tricks …» gedrückt (an_) oder losgelassen. Quelle «belegung» (erkunden_tasten.gd): kurz
	getippt (das Rad ging nicht auf) = true, die Belegung führt dann die Aktion mit derselben Taste aus"""
	if an_:
		if _t_druck < 0.0:
			_t_druck = main.now()
			_t_quelle = quelle
		return false
	if _t_druck < 0.0:
		return false
	var kurz: bool = main.now() - _t_druck < 0.3
	_t_druck = -1.0
	if _rad.visible:
		var id: String = _rad.wahl
		_rad.visible = false
		if id != "":
			trick(id)
	elif kurz:
		match _t_quelle:
			"belegung":
				return true
			"taste":
				leiste_umschalten()                                # T kurz: die Leiste ein / aus
			"pad_rechts":
				festbeissen()                                      # ✚ → kurz: Festbeissen
			"l3":
				umschalten(not steuert)                            # L3 kurz: Person ⇄ Hund
			"knopf":
				_rad_oeffnen()                                     # (auf dem Handy: tippen öffnet das Rad)
				_t_druck = main.now() - 1.0
				_t_quelle = "offen"
	return false


func leiste_umschalten() -> void:
	"""die Hund-Leiste ein / aus (Standard: T kurz)"""
	if person.pause != null and person.pause.frei() and not steuert:   # Nr. sim-62: beim Gamen kommt sie für 10 s
		zeig_bis = main.now() + 10.0 if person.leisten_aus("hund") else -100.0
		_bar.set_meta("zu", false)
		return
	_bar.set_meta("zu", not bool(_bar.get_meta("zu", false)))


func _rad_oeffnen() -> void:
	_rad.eintraege = Tricks.liste().map(func(e): return [str(e["id"]), T.t(str(e["name"]))])
	var s: Vector2 = get_viewport().get_visible_rect().size
	var r := clampf(minf(s.x, s.y) * 0.36, 120.0, 220.0)
	_rad.size = Vector2(r * 2.0, r * 2.0)
	_rad.position = s * 0.5 - _rad.size * 0.5
	_rad.wahl = ""
	_rad.visible = true
	_rad.queue_redraw()


func _rad_tick() -> void:
	if _t_druck >= 0.0 and not _rad.visible and main.now() - _t_druck >= 0.3 and _t_quelle != "offen":
		_rad_oeffnen()
	if not _rad.visible:
		return
	var dir := Vector2.ZERO                                 # wählen: Stick / Tasten (wie gehen), sonst die Maus
	var c: Vector2 = person.cmd
	if c.length() > 0.4:
		dir = Vector2(c.y, -c.x)
	var pm = main.padmap
	if pm != null and pm.move() != Vector2.ZERO:
		dir = pm.move()
	if dir == Vector2.ZERO and _t_quelle in ["taste", "knopf", "offen"]:
		var mp := _rad.get_local_mouse_position() - _rad.size * 0.5
		if mp.length() > 20.0:
			dir = mp
	if dir.length() > 0.1:
		_rad.waehle_richtung(dir)


func rad_klick(id: String) -> void:
	"""ein Tipp auf ein Feld des Rads (Touch, Maus)"""
	_rad.visible = false
	_t_druck = -1.0
	if id != "":
		trick(id)


# ---- Leiste --------------------------------------------------------------------------------------------------------------
func _beschriften() -> void:
	if _knoepfe.is_empty():
		return
	(_knoepfe["wechsel"] as Button).text = T.t("Person steuern") if steuert else T.t("Hund steuern")
	(_knoepfe["wechsel"] as Button).tooltip_text = _mit_taste("wechsel", T.t("Person oder Hund steuern"))
	(_knoepfe["rad"] as Button).tooltip_text = _mit_taste("rad", T.t("Trick-Rad (halten)"))
	(_knoepfe["pfolgt"] as Button).text = T.t("Person folgt") if person_folgt else T.t("Person steht")
	for b0 in _knoepfe.values():
		(b0 as Button).visible = true
	(_knoepfe["pfolgt"] as Button).visible = steuert
	for id in ["komm", "fuss", "folgen"]:
		(_knoepfe[id] as Button).visible = not steuert
	var art := spielzeug_art()
	var nm: String = {"ball": T.t("Ball"), "stock": T.t("Stock"), "seil": T.t("Zerrseil")}[art]
	(_knoepfe["werfen"] as Button).text = T.t("Werfen: %s") % nm
	(_knoepfe["werfen"] as Button).tooltip_text = _mit_taste("werfen", T.t("die Person wirft, der Hund holt"))
	(_knoepfe["spielzeug"] as Button).text = "⇄"
	(_knoepfe["spielzeug"] as Button).tooltip_text = T.t("Spielzeug wechseln: Ball, Stock, Zerrseil")
	var akt: String = gang.trick if bereit() else ""
	for e in Tricks.liste():
		var b: Button = _knoepfe["t_" + str(e["id"])]
		var on: bool = akt == str(e["id"]) or (str(e["id"]) == "festbeissen" and not beissen.is_empty())
		b.modulate = Color(0.55, 0.8, 1.0) if on else Color(1, 1, 1)
		var tk := str(e.get("taste", ""))
		b.tooltip_text = (tk + " · " if tk != "" and steuert else "") + T.t(str(e["name"]))


func _mit_taste_info(was: String) -> String:
	var tb = person.get("tasten") if person != null else null
	var k: String = tb.text_von("wechsel") if tb != null else "H"
	return " · %s = %s" % [k, was] if k != "" else ""


func _mit_taste(id: String, text: String) -> String:
	"""«H · …» mit der Taste der eigenen Belegung (erkunden_tasten.gd)"""
	var tb = person.get("tasten") if person != null else null
	var k: String = tb.text_von(id) if tb != null else ""
	return (k + " · " if k != "" else "") + text


func _layout() -> void:
	var s: Vector2 = get_viewport().get_visible_rect().size
	var zu := bool(_bar.get_meta("zu", false)) or not hund_gewuenscht()   # ohne Hund: nur «Hund steuern» (und das Rad)
	var camp: bool = person.camp != null and person.camp.braucht_platz()   # sim-34: Camp aufstellen am Handy: klein, danach wie vorher
	zu = zu or camp
	if zu:
		for id2 in _knoepfe:
			if not id2 in ["wechsel", "rad"]:
				(_knoepfe[id2] as Button).visible = false
	if person.touch != null and person.touch.quer():          # phone across: small above the stick, open between buttons and stick
		var m: Rect2 = person.touch.mitte()
		var w3: float = 220.0 if zu else m.size.x
		_bar.custom_minimum_size = Vector2(w3, 0)
		_bar.size = Vector2(w3, 0)
		_bar.reset_size()
		_bar.position = Vector2(s.x - 8.0 - w3, main.handy.geh.position.y - 6.0 - _bar.size.y) if zu \
				else Vector2(m.position.x, s.y - 8.0 - _bar.size.y)
	elif s.x >= 768.0:
		var w := minf(640.0, s.x - 420.0) if not zu else 220.0
		_bar.custom_minimum_size = Vector2(w, 0)
		_bar.size = Vector2(w, 0)
		_bar.reset_size()
		_bar.position = Vector2(s.x * 0.5 - w * 0.5, s.y - _bar.size.y - 10.0)
	else:
		var w2 := s.x - 24.0 if not zu else 220.0
		_bar.custom_minimum_size = Vector2(w2, 0)
		_bar.size = Vector2(w2, 0)
		_bar.reset_size()
		var oben := 150.0
		var bg = person.begleiter
		if bg != null and bg.auge != null:
			oben = bg.auge.position.y + bg.auge.size.y + 52.0
		if person.pause != null and person.pause.frei():
			camp = true                                       # (rechts oben steht nur «II»)
		oben = maxf(oben, 262.0 if not camp else 0.0)         # unter «Menü» und «Camp» (rechts oben; beim Aufstellen daneben)
		_bar.position = Vector2(12.0, oben)


func info() -> Dictionary:
	var o := {"steuert": steuert, "ruf_wechsel": ruf_wechsel, "abstand": snappedf(abstand(), 0.1), "da": bereit(), "modus": modus, "person_folgt": person_folgt, "leiste": _bar.visible,
			"rad": _rad.visible, "spielzeug": str(spielzeug.get("zustand", "")), "spielzeug_art": spielzeug_art(),
			"beissen": str(beissen.get("phase", "")), "beissen_art": str(beissen.get("art", "")), "beissen_was": str(beissen.get("was", "")),
			"ziele": get_tree().get_nodes_in_group(Ziele.GRUPPE).size(), "riemen": _riemen != null and _riemen.visible, "meldung": meldung,
			"tricks": Tricks.liste().map(func(e): return str(e["id"]))}
	if bereit():
		o["gang"] = gang.info()
		o["trick"] = gang.trick
		var d := Vector2(gang.pos.x - person.figur.pos().x, gang.pos.z - person.figur.pos().z).length() if person.ok() else -1.0
		o["abstand"] = snappedf(d, 0.01)
	return o


func control(d: Dictionary) -> Dictionary:
	"""Steuerbefehl «explore» → «hund» (Tests)"""
	if d.has("steuern"):
		umschalten(bool(d["steuern"]))
	if d.has("person_folgt"):
		person_folgt = bool(d["person_folgt"])
	if d.has("befehl"):
		befehl(str(d["befehl"]))
	if d.has("trick"):
		trick(str(d["trick"]))
	if d.has("werfen"):
		main.set_meta("hund_spielzeug", str(d["werfen"]))
		werfen()
	if bool(d.get("beissen", false)):
		festbeissen()
	if d.has("sprung"):
		springen(str(d["sprung"]))
	if d.has("lauf"):
		var l: Array = d["lauf"]
		test_lauf(Vector2(float(l[0]), float(l[1])), float(l[2]), bool(l[3]) if l.size() > 3 else false)
	if d.has("rad"):
		if bool(d["rad"]):
			_rad_oeffnen()
		else:
			_rad.visible = false
	return info()
