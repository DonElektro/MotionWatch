extends Node
## Expedition, Stufe 1 (Nr. expedition-1, 30.12.2026): freie Aufträge für die Roboter im Bergtal. Ein Kind von hoehle_labor.gd,
## es liest nur dessen Zustand (modus, robo) und fährt über dessen Befehle los; ohne laufenden Auftrag tut es nichts, das
## Labor und das freie Fahren bleiben gleich.
##   * Ablauf: Auftrag wählen -> starten(id): losfahren, an den Ausstieg im Tal -> fahren -> am Ziel anhalten = geschafft.
##   * Kompass: Pfeil auf den gerechneten Weg (expedition_auftraege.gd WEGE), dazu Meter bis zum Ziel.
##   * Ladung: expedition_last.gd. Fällt oder kippt sie, oder liegt der Roboter um: zurück an die letzte gute Stelle (alle
##     GUT_M Meter, nur aufrecht, langsam gedreht und mit fester Ladung gemerkt). Keine Zeitlimite.
##   * Geschafftes und Belohnungen je Spielstand: expedition.json neben entdecken.json.
##   * Ins Tal bringt ihn die Materialseilbahn (expedition_seilbahn.gd), Ausstieg ANLAUF Meter vor dem Ziel.
## Test: werkzeuge/expedition_test.gd.

const T = preload("res://scripts/i18n.gd")
const SS = preload("res://scripts/spielstand.gd")
const A = preload("res://scripts/expedition_auftraege.gd")
const LAST = preload("res://scripts/expedition_last.gd")
const ANZEIGE = preload("res://scripts/expedition_anzeige.gd")
const SUCHE = preload("res://scripts/expedition_suche.gd")
const STEG = preload("res://scripts/expedition_steg.gd")
const TEILE = preload("res://scripts/expedition_teile.gd")
const SEILBAHN = preload("res://scripts/expedition_seilbahn.gd")

const DA := 6.0                        # m: so nah am Ziel …
const DA_TEMPO := 0.35                 # m/s: … und fast angehalten
const DA_S := 1.2
const GUT_M := 60.0                    # m Weg zwischen zwei guten Stellen
const VORAUS := 16.0
const ANLAUF := 400.0                  # m Weg vom Ausstieg bis zum Ziel
const LIEGT_S := 2.5

signal geschafft(id: String)

var main
var hl                                 # hoehle_labor.gd
var aktiv := ""
var fertig: Array = []
var last: Node3D = null
var anzeige = null
var rest := 0.0
var neben := 0.0
var fehler := 0                        # wie oft zurück an die letzte gute Stelle
var ziel_welt := Vector3.ZERO          # dorthin zeigt der Pfeil
var _weg: Array = []
var _s := 0.0
var _gut := {}                         # {xf, s, heil}
var _da_t := 0.0
var _liegt_t := 0.0
var _platz := Vector3.ZERO
var _mass := 1.0
var _t := 0.0
var _datei := ""
var bahn: Node3D = null                # die Seilbahn, solange der Auftrag läuft
var _faehrt := false                   # gerade auf der Seilbahn
var ziel_n: Node3D = null              # Abladeplatz
var tafel_n: Node3D = null             # die Tafel an der Wand der Halle
var phase := "hin"                     # hin | suchen | geleiten
var suche: Node = null                 # Aufträge 3 und 4
var steg: Node3D = null                # Auftrag 5
var farbe := ""                        # gewählte Farbe (expedition_auftraege.gd FARBEN), "" = ab Werk
var aus: Array = []                    # verdiente Teile, die gerade weggelassen sind
var _gut_alt: Array = []               # frühere gute Stellen
var _vergebens := 0                    # so oft schon an die gleiche zurück
var verluste: Array = []               # warum es zurück ging (Test)
var _weg_y: Array = []                 # Höhe je Punkt, wo der Weg nicht auf dem Boden liegt (Steg), sonst INF
var _ziel := Vector2.ZERO
var _ziel_h := INF
var _tempo_vor := -1.0
var _abgeliefert: Array = []           # Ladung und Rost bleiben am Ziel liegen, bis der nächste Auftrag beginnt
var teil_n: Node3D = null              # verdienter Gepäckträger am Roboter
var _teil_m = null                     # an diesem Modell
var _pause := 0.0                      # s nach dem Umsetzen: noch nichts werten


func _ready() -> void:
	if hl == null:
		hl = get_parent()
	if main == null and hl != null:
		main = hl.main
	anzeige = ANZEIGE.new()
	anzeige.ex = self
	add_child(anzeige)


# ---- Spielstand ------------------------------------------------------------------------------------------------------------
func laden() -> void:
	var f := SS.path_ent().get_base_dir().path_join("expedition.json")
	if f == _datei:
		return
	_datei = f
	fertig = []
	farbe = ""
	aus = []
	if FileAccess.file_exists(f):
		var d = JSON.parse_string(FileAccess.get_file_as_string(f))
		if d is Dictionary and d.get("fertig") is Array:
			fertig = d["fertig"].filter(func(x): return not A.auftrag(str(x)).is_empty())
			farbe = str(d.get("farbe", ""))
			aus = d["aus"] if d.get("aus") is Array else []


func _speichern() -> void:
	DirAccess.make_dir_recursive_absolute(_datei.get_base_dir())
	var f := FileAccess.open(_datei, FileAccess.WRITE)
	if f != null:
		f.store_string(JSON.stringify({"v": 1, "fertig": fertig, "farbe": farbe, "aus": aus}))


# ---- Start und Ende --------------------------------------------------------------------------------------------------------
func robo():
	return hl.robo if hl != null and hl.robo != null and is_instance_valid(hl.robo) and hl.robo.gebaut() else null


func startbar(id: String) -> bool:
	laden()
	return A.gebaut(id) and A.offen(id, fertig) and robo() != null and str(hl.modus) in ["wahl", "fahren"]


func ausstieg() -> float:
	"""Meter auf dem Weg, wo die Fahrt im Tal beginnt"""
	return maxf(0.0, A.laenge(_weg) - ANLAUF)


func starten(id: String) -> bool:
	if not startbar(id):
		return false
	beenden()
	for n in _abgeliefert:
		if is_instance_valid(n):
			n.queue_free()
	_abgeliefert = []
	if steg != null and is_instance_valid(steg):
		steg.queue_free()
	steg = null
	_weg = A.WEGE[id].duplicate()
	aktiv = id
	phase = "hin"
	verluste = []
	_gut_alt = []
	_vergebens = 0
	fehler = 0
	var au := A.auftrag(id)
	if au.has("last"):
		last = LAST.new()
		robo().holder.add_child(last)
		last.bauen(str(au["last"]))
	_ziel = au["ziel"]
	_ziel_h = INF
	_weg_y = []
	if au.has("steg"):
		_steg_bauen()
	_s = ausstieg()
	_gut = {"s": _s, "xf": _stelle(_s), "heil": 1.0}
	_ladeflaeche()
	anzeige.auftrag(au)
	bahn = SEILBAHN.new()
	hl.bt.tal.add_child(bahn)
	var p0 := A.punkt(_weg, _s)
	var unten := p0 - (A.punkt(_weg, _s + 8.0) - p0).normalized() * 6.0      # der Mast steht hinter dem Roboter
	bahn.bauen(hl.bt, hl.tal_xz(-7.0, 3.5), unten, robo().umriss().z)
	if au.has("last"):
		ziel_n = TEILE.abladeplatz(T.t(str(au["ort"])))
		hl.bt.tal.add_child(ziel_n)
		var z: Vector2 = au["ziel"]
		var r := (z - A.punkt(_weg, A.laenge(_weg) - 12.0)).normalized()
		z += r * 2.6                                     # hinter dem Haltepunkt, die Schrift schaut dem Weg entgegen
		var Bt = hl.bt.get_script()
		ziel_n.transform = Transform3D(Basis(Vector3.UP, atan2(-r.x, -r.y)), Vector3(z.x, Bt.H(z.x, z.y), z.y))
	if str(au["art"]) == "suchen":
		suche = SUCHE.new()
		suche.ex = self
		add_child(suche)
		suche.bauen(au)
	_haken(true)
	if str(hl.modus) == "wahl":
		_faehrt = true
		hl.modus = "expedition"                          # weder Auswahl noch Fahren: die Höhle lässt ihn in Ruhe
		hl._panel_zu()
		_mitfahren()
	else:
		_hinstellen()
	return true


func _boden(x: float, z: float) -> float:
	return hl.hoehe_netz(x, z)


func _steg_bauen() -> void:
	"""der Weg im Gelände bis zum Fuss des Turms, dann der Steg hinauf und die Brücke zum Gipfel"""
	while (_weg[-1] as Vector2).distance_to(STEG.TURM) < 17.0:
		_weg.pop_back()
	var von: Vector2 = _weg[-1] - STEG.TURM             # der Steg beginnt, wo der Weg den Kreis berührt: gerade hinauf, ohne Ecke
	var p := STEG.linie(_boden, von.angle() + acos(STEG.UNTEN / von.length()))
	steg = STEG.new()
	hl.bt.tal.add_child(steg)
	steg.bauen(p, _boden)
	for i in range(_weg.size()):
		_weg_y.append(INF)
	for q in p:
		_weg.append(Vector2(q.x, q.z))
		_weg_y.append(q.y)
	var o := STEG.oben(p)
	_weg.append(Vector2(o.x, o.z))
	_weg_y.append(o.y)
	var ende := Vector2(o.x, o.z).lerp(STEG.TURM, 0.8)
	_weg.append(ende)
	_weg_y.append(o.y)
	_ziel = ende
	_ziel_h = o.y


func hoehe(s: float) -> float:
	"""Höhe des Wegs s Meter nach dem Anfang (Tal)"""
	var p := A.punkt(_weg, s)
	if not _weg_y.is_empty():
		var r := s
		for i in range(_weg.size() - 1):
			var l := (_weg[i] as Vector2).distance_to(_weg[i + 1])
			if r <= l and l > 0.0:
				if _weg_y[i] < INF:
					return lerpf(_weg_y[i], _weg_y[i + 1], maxf(0.0, r) / l)
				return _boden(p.x, p.y)
			r -= l
		return _weg_y[-1]
	return _boden(p.x, p.y)


func auf_steg() -> bool:
	"""steht er höher als der Boden darunter?"""
	if steg == null or robo() == null:
		return false
	var p: Vector3 = robo().tal_pos()
	return Vector2(p.x, p.z).distance_to(STEG.TURM) < STEG.UNTEN + 1.6


func _tempo_steg() -> void:
	"""auf dem Steg fast ohne Schub: der Schub kennt nur den Boden darunter und drückte ihn sonst ins Holz"""
	var r = robo()
	if r == null:
		return
	if auf_steg():
		if _tempo_vor < 0.0:
			_tempo_vor = r.tempo_draussen
			r.set_tempo(minf(3.0, _tempo_vor), false)
	elif _tempo_vor >= 0.0:
		r.set_tempo(_tempo_vor, false)
		_tempo_vor = -1.0


func gefunden(noch: int) -> void:
	if noch > 0:
		anzeige.sag(T.t("Gefunden! Noch {n} fehlt.", {"n": noch}))
		suche.zeit = 0.0
		return
	if A.auftrag(aktiv).get("zurueck", false):
		phase = "geleiten"                               # den Weg zurück, alle hinterher
		_weg.reverse()
		_ziel = _weg[-1]
		_s = A.naechster(_weg, Vector2(robo().tal_pos().x, robo().tal_pos().z)).x
		_gut = {"s": _s, "xf": _stelle(_s), "heil": 1.0}
		_gut_alt = []
		suche.laeuft = false
		anzeige.sag(T.t("Alle gefunden! Führ sie langsam zurück zur Seilbahn."), 5.0)
	else:
		_geschafft()


func auf_seilbahn() -> bool:
	return _faehrt


func _mitfahren() -> void:
	"""eingefroren auf der Plattform"""
	var m = robo().model
	m.root_xf = bahn.stand()
	m.place(true)
	rest = A.laenge(_weg) - _s


func ankommen() -> void:
	"""unten: absteigen, ab hier rechnet die Physik"""
	_faehrt = false
	bahn.stellen(1.0)
	hl.modus = "wahl"
	hl.losfahren()
	_hinstellen()
	robo()._cam_ok = false
	anzeige.sag(T.t("Folge dem Pfeil. Fahr ruhig, dann bleibt die Ladung heil.") if last != null else T.t("Folge dem Pfeil."))


func abbrechen() -> void:
	"""der Roboter fährt frei weiter; von der Seilbahn geht es zurück ins Labor"""
	var war := _faehrt
	beenden()
	if war:
		hl.zurueck()
	anzeige.sag(T.t("Auftrag abgebrochen"), 2.5)


func _haken(on: bool) -> void:
	var p = main.explore.person if main != null and main.get("explore") != null else null
	if p == null or not is_instance_valid(p):
		return
	var cb := Callable(self, "_kamera")
	p.kamera_haken.erase(cb)
	if on:
		p.kamera_haken.push_front(cb)


func _kamera(cam: Camera3D, dt: float, _o: float, _p: float, _d: float) -> bool:
	if not _faehrt or bahn == null:
		return false
	var st: Transform3D = bahn.stand()
	var f: float = bahn.t / bahn.FAHRT
	var weit: float = 5.0 + 1.5 * robo().laenge()
	var seite := lerpf(0.9, 2.5, smoothstep(0.0, 1.0, f))      # langsam um ihn herum, das Tal im Hintergrund
	var ziel := st.origin + Vector3(0, 1.1, 0)
	var von := ziel + st.basis * Vector3(-cos(seite) * weit, 1.6, sin(seite) * weit)
	main.view_mode = 0
	cam.fov = 60.0
	cam.near = 0.05
	cam.global_position = hl._ueber_boden(von)
	cam.look_at(ziel, Vector3.UP)
	return true


func pfeil_winkel() -> float:
	"""Pfeil in der Leiste: 0 = geradeaus im Bild, rechts positiv"""
	var cam: Camera3D = main.view_cam
	var p: Vector3 = robo().model.com() if robo() != null else cam.global_position
	var d := ziel_welt - p
	var f := -cam.global_basis.z
	return wrapf(atan2(d.x, -d.z) - atan2(f.x, -f.z), -PI, PI)


func beenden() -> void:
	aktiv = ""
	_gut = {}
	_faehrt = false
	_haken(false)
	if bahn != null and is_instance_valid(bahn):
		bahn.queue_free()
	bahn = null
	if suche != null and is_instance_valid(suche):
		suche.weg()
		suche.queue_free()
	suche = null
	if _tempo_vor >= 0.0 and robo() != null:
		robo().set_tempo(_tempo_vor, false)
	_tempo_vor = -1.0
	if ziel_n != null and is_instance_valid(ziel_n):
		ziel_n.queue_free()
	ziel_n = null
	if last != null and is_instance_valid(last):
		last.queue_free()
	last = null
	if anzeige != null:
		anzeige.zu()


func _stelle(s: float) -> Transform3D:
	"""auf dem Weg, in Fahrtrichtung (Welt)"""
	var b = hl.bt
	var p := A.punkt(_weg, s)
	var q := A.punkt(_weg, s + 4.0)
	if p.distance_to(q) < 0.5:
		p = A.punkt(_weg, s - 4.0)
	var d: Vector3 = b.WG(q.x, q.y) - b.WG(p.x, p.y)
	p = A.punkt(_weg, s)
	return Transform3D(Basis(Vector3.UP, atan2(-d.z, d.x)), b.W(Vector3(p.x, hoehe(s), p.y)))


func _hinstellen() -> void:
	var r = robo()
	r.stop_all()
	r.versetzen(_gut["xf"])
	r._cam_ok = false                                    # die Kamera springt mit
	var hoch: float = hl.bt.V((_gut["xf"] as Transform3D).origin).y
	var xf: Transform3D = _gut["xf"]
	if hoch > _boden(hl.bt.V(xf.origin).x, hl.bt.V(xf.origin).z) + 0.5:    # auf dem Steg: versetzen() stellt ihn auf den Boden darunter
		xf.origin.y += 0.25
		r.model.root_xf = xf
		r.model.place(true)
	_s = float(_gut["s"])
	_pause = 1.0
	_liegt_t = 0.0
	_da_t = 0.0
	if last != null:
		last.neu(float(_gut["heil"]))
		_ladeflaeche()
	_ort()


func zurueck_gut(grund := "") -> void:
	"""an die letzte gute Stelle, die Ladung wieder festgezurrt"""
	if aktiv == "" or robo() == null:
		return
	fehler += 1
	verluste.append([grund, snappedf(_s, 0.1), last.v if last != null else null, last.schraeg if last != null else 0.0])
	_vergebens += 1
	if _vergebens >= 3 and not _gut_alt.is_empty():        # hier geht es nicht weiter: eine gute Stelle weiter zurück
		_gut = _gut_alt.pop_back()
		_vergebens = 0
	_hinstellen()
	anzeige.sag(grund + " " + T.t("Weiter an der letzten guten Stelle.") if grund != "" else T.t("Weiter an der letzten guten Stelle."))


# ---- der Körper, auf dem die Ladung liegt ----------------------------------------------------------------------------------
func traeger() -> RigidBody3D:
	var m = robo().model
	if m.has_method("body_xf"):
		if m.get("chassis") != null:
			return m.chassis
		if m.get("rumpf") is int and int(m.rumpf) < m.bodies.size():
			return m.bodies[int(m.rumpf)]["rb"]
		return m.bodies[m.seg_body[0]]["rb"]
	return m.bodies[m.seg_body[m.n() / 2]]["rb"]


func rahmen() -> Transform3D:
	var m = robo().model
	return m.body_xf() if m.has_method("body_xf") else m.frame_of(m.seg_body[m.n() / 2])


func _ladeflaeche() -> void:
	"""wo die Ladung steht: oben auf dem Körper, bei Robi am Rücken; Grösse nach der Breite des Körpers"""
	var rb := traeger()
	var inv := rahmen().orthonormalized().affine_inverse()
	var kisten: Array = []
	for c in rb.get_children():
		if c is CollisionShape3D and c.shape != null:
			kisten.append(inv * (c as CollisionShape3D).global_transform * c.shape.get_debug_mesh().get_aabb())
	if kisten.is_empty():
		return
	kisten.sort_custom(func(p, q): return p.size.x * p.size.z > q.size.x * q.size.z)
	var deck: AABB = kisten[0]                           # das grösste Teil von oben gesehen, ein Mast zählt nicht
	if robo().ist_robi():
		_mass = clampf(deck.size.z / 0.44, 0.3, 4.0)
		_platz = Vector3(deck.position.x - 0.16 * _mass, deck.position.y + deck.size.y * 0.35, deck.get_center().z)
		return
	var hinten := deck.position.x
	var vorne := deck.end.x
	var oben := deck.end.y
	for k in kisten.slice(1):
		if k.end.y > deck.end.y + 0.02 and k.size.x * k.size.z > 0.35 * deck.size.x * deck.size.z:
			oben = maxf(oben, k.end.y)                   # ein breiter Aufbau trägt mit
		elif k.end.y > deck.end.y + 0.1:                 # Mast oder Arm: die Ladung kommt auf die längere freie Seite
			if k.get_center().x > (hinten + vorne) * 0.5:
				vorne = minf(vorne, k.position.x)
			else:
				hinten = maxf(hinten, k.end.x)
	_mass = clampf(minf(deck.size.z / 0.42, (vorne - hinten) / 0.40), 0.25, 4.0)
	_platz = Vector3((hinten + vorne) * 0.5, oben + 0.005, deck.get_center().z)


# ---- jeder Schritt ---------------------------------------------------------------------------------------------------------
func _physics_process(dt: float) -> void:
	if aktiv == "":
		return
	var r = robo()
	if r == null or not r.aktiv or str(hl.modus) != "fahren":
		return
	_pause = maxf(0.0, _pause - dt)
	if last != null and _pause <= 0.0:
		last.schritt(rahmen().basis, traeger().linear_velocity, dt)
		if last.verloren():
			last.fester()
			zurueck_gut(T.t("Die Ladung ist umgekippt.") if last.zustand == "gekippt" else T.t("Die Ladung ist heruntergefallen."))
		elif last.heil <= 0.0:
			_gut["heil"] = 1.0
			zurueck_gut(T.t("Die Ladung ist kaputt."))


func _halle_tick() -> void:
	"""die Tafel hängt zwischen Gang und Werkbank, solange die Halle gebaut ist"""
	if hl.innen_n == null or not is_instance_valid(hl.innen_n):
		tafel_n = null
	elif tafel_n == null or not is_instance_valid(tafel_n):
		laden()
		tafel_n = TEILE.wandtafel(fertig)
		tafel_n.transform = Transform3D(Basis(Vector3.UP, PI / 2), Vector3(hl.GANG_L + 0.05, 1.65, 2.9))
		hl.innen_n.add_child(tafel_n)


func an(teil: String) -> bool:
	return A.belohnt(teil, fertig) and not teil in aus


func aussehen_neu() -> void:
	"""nach einer Wahl: Teile und Farbe neu anbringen, merken"""
	_teil_m = null
	_speichern()


func _teile_tick() -> void:
	var r = robo()
	if r == null:
		_teil_m = null
		teil_n = null
		return
	if _teil_m != r.model or not is_instance_valid(teil_n):
		if is_instance_valid(teil_n):
			teil_n.queue_free()
		_teil_m = r.model
		_ladeflaeche()
		teil_n = TEILE.am_roboter(A.TEILE.filter(an), r.ist_robi())
		r.holder.add_child(teil_n)
		TEILE.faerben(traeger(), A.FARBEN[farbe] if A.FARBEN.has(farbe) and A.belohnt(farbe, fertig) else null)
	var f := rahmen().orthonormalized()
	teil_n.global_transform = Transform3D(f.basis * Basis.from_scale(Vector3.ONE * _mass), f.origin + f.basis * _platz)


func _process(dt: float) -> void:
	if hl != null and hl.holder != null:
		_halle_tick()
		_teile_tick()
	if aktiv == "":
		return
	var r = robo()
	if r == null or str(hl.modus) == "":
		beenden()                                        # zurück zur Figur: der Auftrag ist vorbei
		return
	if _faehrt:
		if bahn.schritt(dt):
			ankommen()
		else:
			_mitfahren()
	elif str(hl.modus) != "fahren":
		return
	if last != null and is_instance_valid(last):
		last.zeigen(rahmen(), _platz, _mass)
	if _faehrt:
		return
	_t -= dt
	if _t <= 0.0:
		_ort()
		_werten(0.2 - _t)
		_t = 0.2


func _ort() -> void:
	var p: Vector3 = robo().tal_pos()
	var q := Vector2(p.x, p.z)
	var n := A.naechster(_weg, q, maxf(0.0, _s - 40.0), _s + (25.0 if steg != null else 80.0))
	if n.y > 40.0:
		n = A.naechster(_weg, q)
	_s = n.x
	neben = n.y
	rest = A.laenge(_weg) - _s + neben
	var vor := _voraus(q)
	var z := A.punkt(_weg, _s + vor)
	ziel_welt = hl.bt.W(Vector3(z.x, hoehe(_s + vor), z.y))
	if phase == "suchen":
		var h = suche.hinweis_ort()
		if h != null:
			ziel_welt = hl.bt.WG(h.x, h.y)
	_tempo_steg()


func _voraus(q: Vector2) -> float:
	"""so weit voraus zeigt der Pfeil; vor Kurven weniger, sonst führt er quer über die Böschung"""
	if neben > 12.0:
		return 0.0
	for d in ([6.0, 4.5, 3.0] if auf_steg() else [VORAUS, 11.0, 7.5, 5.0, 3.5]):
		var z := A.punkt(_weg, _s + d)
		var gut := true
		var x := 1.5
		while x < d:
			var w := A.punkt(_weg, _s + x)
			if Geometry2D.get_closest_point_to_segment(w, A.punkt(_weg, _s), z).distance_to(w) > (0.35 if steg != null else 0.9):
				gut = false
				break
			x += 1.5
		if gut:
			return d
	return 3.0


func aufrecht() -> float:
	return rahmen().basis.orthonormalized().y.y


func _werten(dt: float) -> void:
	if _pause > 0.0:
		return
	var r = robo()
	var auf := aufrecht()
	_liegt_t = _liegt_t + dt if auf < 0.35 and not (r.ist_robi() and r.bew.hinweis(T) != "") else 0.0
	if _liegt_t > LIEGT_S:
		zurueck_gut(T.t("Der Roboter liegt um."))
		return
	var fest: bool = last == null or (last.zustand == "fest" and last.schraeg < 0.4)
	if steg != null and not auf_steg() and _s > A.laenge(_weg) - 40.0 and _s > float(_gut["s"]) + 6.0:
		zurueck_gut(T.t("Vom Steg gefallen."))
		return
	if phase == "suchen":
		return
	if _s > float(_gut["s"]) + (12.0 if auf_steg() else GUT_M) and neben < 10.0 and auf > 0.9 and fest:
		_gut_alt.append(_gut)
		_vergebens = 0
		_gut = {"s": _s, "xf": _stelle(_s) if auf_steg() else Transform3D(r.richtung_basis(), hl.bt.WG(r.tal_pos().x, r.tal_pos().z)), "heil": last.heil if last != null else 1.0}
		if last != null:
			last.lockerer()
		anzeige.gute_stelle()
	var p: Vector3 = r.tal_pos()
	var nah: bool = Vector2(p.x, p.z).distance_to(_ziel) < (2.0 if _ziel_h < INF else DA) + r.laenge() * 0.5
	if _ziel_h < INF and p.y < _ziel_h - 0.5:
		nah = false
	if suche != null and phase == "hin":
		if nah or (A.auftrag(aktiv).has("gebiet_s") and _s > float(A.auftrag(aktiv)["gebiet_s"].x) - 12.0):
			phase = "suchen"
			suche.laeuft = true
			suche.bild(true)
			anzeige.sag(T.t("Hier irgendwo. Such mit dem Wärmebild: Menschen leuchten hell."), 6.0)
		return
	_da_t = _da_t + dt if nah and float(r.speed) < DA_TEMPO else 0.0
	if _da_t >= DA_S:
		_geschafft()


func _geschafft() -> void:
	var id := aktiv
	var neu := not id in fertig
	laden()
	if neu:
		fertig.append(id)
		_teil_m = null
		if A.FARBEN.has(A.auftrag(id)["lohn"]):
			farbe = A.auftrag(id)["lohn"]                # gleich zeigen, die Tafel kann es ändern
		_speichern()
	var h := int(round(last.heil * 100.0)) if last != null else -1
	if last != null and ziel_n != null:
		var kiste := LAST.new()
		ziel_n.add_child(kiste)
		kiste.bauen(last.art)
		kiste.position = Vector3(0, 0.16, 0.1)
		kiste.scale = Vector3.ONE * 1.6
		_abgeliefert = [ziel_n]
		ziel_n = null
	if tafel_n != null and is_instance_valid(tafel_n):
		tafel_n.queue_free()                             # mit dem neuen Haken
	tafel_n = null
	beenden()
	anzeige.fertig(A.auftrag(id), neu, h)
	geschafft.emit(id)


func info() -> Dictionary:
	return {"phase": phase, "verluste": verluste, "aktiv": aktiv, "fertig": fertig.duplicate(), "rest": snappedf(rest, 0.1), "neben": snappedf(neben, 0.1), "s": snappedf(_s, 0.1), "fehler": fehler,
			"gut": float(_gut.get("s", -1.0)), "last": last.zustand if last != null else "", "heil": last.heil if last != null else -1.0,
			"schraeg": last.schraeg if last != null else 0.0, "v": last.v if last != null else Vector2.ZERO}
