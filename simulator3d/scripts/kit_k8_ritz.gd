extends Node
## Kapitel 8, Station 7: «Drei Zeichen». Unterwegs sind drei Ritzzeichen im Fels: ein Kreis, Punkte, ein Strich – die drei Teile
## des alten Hirtenzeichens. Am Tor stehen drei Drehsteine nebeneinander, jeder mit allen drei Zeichen auf seinen Seiten.
## Richtig: der erste (links) zeigt den Kreis, der zweite die Punkte, der dritte den Strich. Dann geht das Tor auf.
##   * was man gelesen hat, steht am Tor als Merkzettel über den Steinen (kein Gedächtnis-Test); ein Zeichen, das man nicht
##     gefunden hat, steht dort als «?» – es bleibt ja nur eines übrig. Darum ist das Tor auch ohne alle drei zu öffnen
##   * liegt ein Zeichen nur auf einem Weg der Gabelung, gibt es auf dem anderen ein zweites («ritz_2b», ZWEITE)
##   * kein Zeitdruck, kein Scheitern: jederzeit zurück, die Steine bleiben, wie sie stehen
##   * Hilfe: HILFE_1 s ohne Erfolg sagt Blinki, worum es geht, HILFE_2 s blinkt der Stein, der noch falsch steht (Kindermodus:
##     gleich, und jeder Dreh bleibt beim richtigen Zeichen stehen)
## Bedienung: links / rechts (A / D, Pfeile, Stick, Wischrad) wählt den Stein, Aktion (E, X, Knopf) dreht ihn, Springen = zurück.
## Maus / Handy: die drei Karten unter den Steinen antippen (dreht), «×» = zurück.
## Welt: teile «ritz_1…3», «drehstein_1…3» (Kinder-Lage: Drehung 0 = der Kreis schaut zur Figur, +120° Punkte, +240° Strich, siehe
## SEITE) und «ritz_tor» (senkt sich in den Boden); fehlt etwas, baut _ersatz() schlichte Steine.

const G = preload("res://scripts/kit_k8_gelaende.gd")
const T = preload("res://scripts/i18n.gd")
const UI = preload("res://scripts/ui_style.gd")
const HILFE_1 := 25.0
const HILFE_2 := 50.0
const SEITE := TAU / 3.0               # one third of a turn: the next sign
const DREH_S := 0.55                   # s for one turn
const TOR_S := 3.4                     # s the gate needs
const NAMEN := ["Kreis", "Punkte", "Strich"]
const SAGT := ["Ein Kreis, tief in den Fels geritzt.", "Drei Punkte, sauber nebeneinander.", "Ein Strich. Er zeigt nach oben, wie ein Weg."]
const START := [1, 2, 0]               # the sign each stone shows at the beginning (none is right)

var regeln
var kit
var par
var main
var da := false
var an := false                        # standing at the gate, turning the stones
var geloest := false
var gelesen := {}                      # 0…2 -> true: the signs one has read on the way
var zeigt := START.duplicate()         # what each stone shows
var wahl := 0                          # the chosen stone
var versuche := 0
var t := 0.0
var t_ein := -1.0                      # > 0: right, the gate goes down
var steine: Array = []                 # the three nodes
var tor: Node3D = null
var tor_y := 0.0
var _grund: Array = []                 # their turn at the beginning (Basis)
var _dreh: Array = [0.0, 0.0, 0.0]     # the turn one sees (follows zeigt)
var _hilfe := 0
var _ohne := 0.0
var _alt_x := 0.0
var _wieder := 0.0
var _mitte := Vector3.ZERO             # world: between the stones
var _vor := Vector3(0, 0, 1)           # from the stones to the figure
var _rechts := Vector3(1, 0, 0)        # to the right as the figure sees it
var _steh := Vector2.ZERO              # valley: where the figure stands
var _von := Transform3D()
var _hoch := 1.0                       # height of the signs over the ground
var _box: Control = null
var _karten: Array = []
var _zettel: Array = []
var _zeile: Label
var _merk: PanelContainer = null
var _merk_z
var _merk_t := 0.0
var _ersatz_n: Array = []


## a sign drawn on a card: 0 circle, 1 three dots, 2 stroke, -1 «?»
class Zeichen extends Control:
	var art := 0
	var farbe := Color(1.0, 0.86, 0.55)

	func setze(n: int, f: Color) -> void:
		if n != art or f != farbe:
			art = n
			farbe = f
			queue_redraw()

	func _draw() -> void:
		var c := size * 0.5
		var r := minf(size.x, size.y) * 0.3
		var d := maxf(3.0, r * 0.26)
		match art:
			0:
				draw_arc(c, r, 0.0, TAU, 40, farbe, d, true)
			1:
				for i in range(3):
					draw_circle(c + Vector2((i - 1) * r * 0.95, 0), d * 0.85, farbe)
			2:
				draw_line(c + Vector2(0, r * 1.1), c - Vector2(0, r * 1.1), farbe, d, true)
			_:
				var f := get_theme_default_font()
				var g := int(r * 1.7)
				var b := f.get_string_size("?", HORIZONTAL_ALIGNMENT_LEFT, -1, g)
				draw_string(f, c + Vector2(-b.x * 0.5, g * 0.35), "?", HORIZONTAL_ALIGNMENT_LEFT, -1, g, farbe)


func _init(k) -> void:
	regeln = k
	kit = k.kit
	par = k.par
	main = k.main
	name = "ritz"
	process_priority = 97                                   # after kit_spaet.gd: the look at the stones wins


# =======================================================================================================================
# the places
# =======================================================================================================================
func bauen() -> void:
	for i in range(3):
		var p: Vector2 = regeln.ort("ritz_%d" % (i + 1))
		regeln._akt("ritz_%d" % (i + 1), p, 2.6, "Das Ritzzeichen lesen", {"einmal": true})
		var nd: Node3D = regeln.teil("ritz_%d" % (i + 1))
		if nd == null:
			_ersatz_zeichen(p, i)
	_zweite()
	var z: Vector2 = regeln.ort("ritz_tor")
	var L: PackedVector2Array = G.pfad
	var j: int = regeln.naechst_auf(L, z)
	var hin: Vector2 = (L[mini(j + 3, L.size() - 1)] - L[maxi(j - 3, 0)]).normalized()   # through the gate
	_vor = Vector3(-hin.x, 0, -hin.y)
	_rechts = Vector3(-hin.y, 0, hin.x)
	for i in range(3):
		var s: Node3D = regeln.teil("drehstein_%d" % (i + 1))
		if s == null:
			steine = []
			break
		steine.append(s)
	tor = regeln.teil("ritz_tor")
	if steine.is_empty():
		_ersatz_steine(z, hin)
	if tor == null:
		_ersatz_tor(z, hin)
	_mitte = Vector3.ZERO
	for s in steine:
		_mitte += (s as Node3D).global_position / 3.0
		_grund.append((s as Node3D).basis)
	var m: Vector2 = par.tal_von(_mitte)
	# the stones may stand beside the gate: the figure looks at them across their row
	var reihe: Vector3 = (steine[2] as Node3D).global_position - (steine[0] as Node3D).global_position
	reihe.y = 0.0
	if reihe.length() > 0.5:
		var v := reihe.normalized().cross(Vector3.UP)       # (to the right × up = away from the figure)
		if v.dot(_vor) < 0.0:
			v = -v
		_vor = v
		_rechts = -_vor.cross(Vector3.UP).normalized()
		if reihe.dot(_rechts) < 0.0:                         # the row is numbered from right to left: count from the left all the same
			steine.reverse()
			_grund.reverse()
	_steh = m + Vector2(_vor.x, _vor.z) * 2.3
	for r in [2.3, 1.9, 1.5]:
		var q: Vector2 = m + Vector2(_vor.x, _vor.z) * float(r)
		if G.abstand(q.x, q.y) > 0.4:
			_steh = q
			break
	tor_y = tor.position.y if tor != null else 0.0
	regeln._akt("ritz_tor", _steh, 3.2, "Die Drehsteine drehen", {"einmal": true})
	_tor_sperre(true)
	_stellen()
	da = true


func _zweite() -> void:
	"""both lanes of the fork lead to all three signs: one that lies on one lane only has a twin on the other"""
	if regeln.routen.size() < 3:
		return
	var L: PackedVector2Array = regeln.routen[2]
	for i in range(3):
		var id := "ritz_%d" % (i + 1)
		var p: Vector2 = regeln.ort(id)
		var a0: int = regeln.naechst_auf(G.pfad, L[0])
		var a1: int = regeln.naechst_auf(G.pfad, L[-1])
		var iw: int = regeln.naechst_auf(G.pfad, p)
		var il: int = regeln.naechst_auf(L, p)
		var dw := p.distance_to(G.pfad[iw])
		var dl := p.distance_to(L[il])
		var q := Vector2.INF
		if dl < dw and il > 6 and il < L.size() - 7:            # on the second lane: the twin on the trail
			q = _wand_bei(G.pfad, int(lerpf(a0, a1, float(il) / L.size())))
		elif dw <= dl and iw > a0 + 6 and iw < a1 - 6:           # on the trail between fork and end: the twin on the second lane
			q = _wand_bei(L, int(float(iw - a0) / maxi(a1 - a0, 1) * L.size()))
		if q != Vector2.INF:
			_ersatz_zeichen(q, i)
			regeln._akt(id + "b", q, 2.6, "Das Ritzzeichen lesen", {"art": id, "einmal": true, "bedingung": id + "b"})


func _wand_bei(L: PackedVector2Array, i: int) -> Vector2:
	"""a place at the foot of the wall beside a lane near its point i"""
	for k in [0, 3, -3, 6, -6, 10, -10]:
		var j := clampi(i + int(k), 1, L.size() - 2)
		var d := (L[j + 1] - L[j - 1]).normalized()
		for sd in [1.0, -1.0]:
			var n := Vector2(-d.y, d.x) * float(sd)
			var w := G.strahl(L[j], n, 9.0)
			if w > 1.2 and w < 8.0:
				return L[j] + n * (w - 0.75)
	return L[clampi(i, 0, L.size() - 1)]


func bedingung(id: String) -> bool:
	if an or geloest and id == "ritz_tor":
		return false
	if id == "ritz_tor":
		return not kit.erledigt.has(id)
	return not gelesen.has(int(id.substr(5, 1)) - 1)


# =======================================================================================================================
# plain parts while the world has none
# =======================================================================================================================
func _ersatz_zeichen(p: Vector2, i: int) -> void:
	"""a slab leaning at the wall with the sign on it, looking at the trail"""
	var n := G.grad_d(p, 0.8)
	var nd: Node3D = par.node(par.holder, Vector3(p.x - n.x * 0.55, par._H(p.x, p.y), p.y - n.y * 0.55))
	nd.name = "k8_ritz_%d" % (i + 1)
	nd.rotation.y = atan2(n.x, n.y)
	par.fels(par.part(nd, par.boxm(1.1, 1.5, 0.3), Vector3(0, 0.7, 0), Color(0.55, 0.54, 0.5), "stone", Vector3(-0.12, 0, 0)))
	_zeichen_an(nd, i, Vector3(0, 0.95, 0.2), 0.0, 0.27)
	_ersatz_n.append(nd)


func _zeichen_an(nd: Node3D, art: int, p: Vector3, dreh: float, r: float) -> void:
	"""a sign out of small bodies on a face (z = outwards), pale like freshly scratched rock"""
	var h := Node3D.new()
	nd.add_child(h)
	h.rotation.y = dreh
	var mt := StandardMaterial3D.new()
	mt.albedo_color = Color(0.93, 0.87, 0.7)
	mt.roughness = 0.9
	var L := []
	match art:
		0:
			var to := TorusMesh.new()
			to.inner_radius = r * 0.78
			to.outer_radius = r
			to.rings = 24
			to.ring_segments = 6
			L.append([to, Vector3.ZERO, Vector3(PI / 2.0, 0, 0)])
		1:
			for k in range(3):
				var sp := SphereMesh.new()
				sp.radius = r * 0.2
				sp.height = r * 0.4
				sp.radial_segments = 10
				sp.rings = 5
				L.append([sp, Vector3((k - 1) * r * 0.75, 0, 0), Vector3.ZERO])
		2:
			var bx := BoxMesh.new()
			bx.size = Vector3(r * 0.24, r * 2.0, 0.05)
			L.append([bx, Vector3.ZERO, Vector3.ZERO])
	for e in L:
		var mi := MeshInstance3D.new()
		mi.mesh = e[0]
		mi.material_override = mt
		mi.position = p + (e[1] as Vector3)
		mi.rotation = e[2]
		h.add_child(mi)


func _ersatz_steine(z: Vector2, hin: Vector2) -> void:
	var quer := Vector2(-hin.y, hin.x)
	for i in range(3):
		var p: Vector2 = z - hin * 1.5 + quer * (i - 1) * 1.05
		var nd: Node3D = par.node(par.holder, Vector3(p.x, par._H(p.x, p.y), p.y))
		nd.name = "k8_drehstein_%d" % (i + 1)
		nd.rotation.y = atan2(-hin.x, -hin.y)                # its z looks at the figure
		var pr := CylinderMesh.new()
		pr.top_radius = 0.46
		pr.bottom_radius = 0.5
		pr.height = 1.5
		pr.radial_segments = 3
		pr.rings = 1
		# (a cylinder with three sides has a corner at +z: turned by half a side, a face looks there)
		par.fels(par.part(nd, pr, Vector3(0, 0.75, 0), Color(0.6, 0.57, 0.5), "stone", Vector3(0, PI / 3.0, 0)))
		for s in range(3):
			_zeichen_an(nd, s, Vector3(0, 1.0, 0.27), -SEITE * s, 0.18)
		steine.append(nd)
		_ersatz_n.append(nd)


func _ersatz_tor(z: Vector2, hin: Vector2) -> void:
	var nd: Node3D = par.node(par.holder, Vector3(z.x, par._H(z.x, z.y), z.y))
	nd.name = "k8_ritz_tor"
	nd.rotation.y = atan2(-hin.x, -hin.y)
	par.fels(par.part(nd, par.boxm(4.6, 3.0, 0.7), Vector3(0, 1.3, -0.4), Color(0.5, 0.49, 0.45), "stone"))
	tor = nd
	_ersatz_n.append(nd)


func _tor_sperre(zu: bool) -> void:
	"""the closed gate counts in the ground (kit_k8_gelaende.sperren), as the ivy did in Kapitel 7"""
	var K: Dictionary = (G as Script).get_script_constant_map()
	if (K.get("SPERREN", {}) as Dictionary).has("ritz_tor"):
		G.sperren["ritz_tor"] = zu


# =======================================================================================================================
# reading, turning
# =======================================================================================================================
func lesen(n: int) -> void:
	"""a sign on the way: n = 1 … 3"""
	var i := clampi(n - 1, 0, 2)
	var neu := not gelesen.has(i)
	gelesen[i] = true
	if not neu:
		return
	kit.ton("fund")
	kit.sag(kit.tx(SAGT[i]), "figur")
	_merk_zeigen(i)
	if gelesen.size() == 3:
		kit.merke("ritz_alle")


func richtig(i: int) -> bool:
	return int(zeigt[i]) == i


func start() -> void:
	if an or geloest or not da:
		return
	an = true
	t = 0.0
	_ohne = 0.0
	_alt_x = 0.0
	_hilfe = 2 if kit.kinder else 0
	_von = main.view_cam.global_transform
	wahl = 0
	for i in range(3):
		if not richtig(i):
			wahl = i
			break
	var f = kit.figur
	f.setzen(par.W(par.G(_steh.x, _steh.y)), atan2(_vor.x, _vor.z))
	f.geh_zu("steuern")
	kit.regie.yaw = float(f.a.heading)
	if kit.hund != null and kit.hund.modus in ["folgen", "warten"]:
		kit.hund.modus = "warten"
	var L = regeln.lia
	if L.da and L.ok():
		L._abbrechen()
		L.modus = "wartet"
		var p: Vector2 = _steh + Vector2(_rechts.x, _rechts.z) * 1.5
		if not L.frei(p, 0.4):
			p = _steh - Vector2(_rechts.x, _rechts.z) * 1.5
		if L.frei(p, 0.4):
			L.setzen(p)
			L.modus = "wartet"
		L.schauen(par.tal_von(_mitte))
	_ui(true)


func ende() -> void:
	"""back - also in the middle of it; the stones stay as they are"""
	if not an:
		return
	an = false
	_ui(false)
	var f = kit.figur
	if f != null and f.ok():
		f.a.visible = true
		if f.zustand == "steuern":
			f.geh_zu("boden")
	regeln.lia.weiter()
	if kit.hund != null and kit.hund.modus == "warten":
		kit.hund.modus = "folgen"
	kit.regie.hinter_figur()


func drehen(i: int) -> void:
	"""the stone i one side on"""
	if geloest or t_ein >= 0.0:
		return
	wahl = clampi(i, 0, 2)
	if kit.kinder and richtig(wahl):                        # (children: what is right stays right)
		kit.ton("klick")
		return
	zeigt[wahl] = (int(zeigt[wahl]) + 1) % 3
	versuche += 1
	kit.ton("riegel")
	if richtig(0) and richtig(1) and richtig(2):
		t_ein = 0.0
		geloest = true
		if _hilfe == 0:
			kit.merke("ritz_ohne_hilfe")


func loesen() -> void:
	"""solved at once («Zum nächsten Abschnitt springen», tests)"""
	zeigt = [0, 1, 2]
	geloest = true
	t_ein = -1.0
	_stellen()
	_tor_offen(1.0)
	_tor_sperre(false)
	ende()
	regeln.fertig("ritz_tor")


func _stellen() -> void:
	for i in range(steine.size()):
		_dreh[i] = SEITE * int(zeigt[i])
		_drehung(i)


func _drehung(i: int) -> void:
	if i < steine.size() and is_instance_valid(steine[i]):
		(steine[i] as Node3D).basis = (_grund[i] as Basis) * Basis(Vector3.UP, float(_dreh[i]))


func _tor_offen(u: float) -> void:
	if tor != null and is_instance_valid(tor):
		tor.position.y = tor_y - 3.4 * smoothstep(0.0, 1.0, u)
		tor.visible = u < 1.0


func prompt() -> String:
	return "Drehen" if an and t_ein < 0.0 else ""


func tick(dt: float, ein: Dictionary) -> void:
	"""kit_k8.tick while one stands at the stones"""
	t += dt
	kit.regie.drag_t = kit.uhr
	if t_ein >= 0.0:
		return
	if t > 0.35 and bool(ein.get("sprung", false)):
		ende()
		return
	var mv: Vector2 = ein.get("mv", Vector2.ZERO)
	var x := mv.dot(Vector2(_rechts.x, _rechts.z))          # left / right as one sees the stones
	_wieder -= dt
	if absf(x) > 0.45 and (absf(_alt_x) <= 0.45 or _wieder <= 0.0):
		_wieder = 0.45
		wahl = clampi(wahl + int(signf(x)), 0, 2)
	_alt_x = x
	if t > 0.35 and bool(ein.get("aktion", false)):
		drehen(wahl)
	_ohne += dt
	if _hilfe == 0 and _ohne > HILFE_1:
		_hilfe = 1
		kit.sag(kit.tx("Drei Steine, drei Zeichen. Links der Kreis, in der Mitte die Punkte, rechts der Strich.") if gelesen.size() >= 2
				else kit.tx("Jedes Zeichen kommt genau einmal vor. Unterwegs sind sie in den Fels geritzt, der Reihe nach."), "blinki")
	elif _hilfe == 1 and _ohne > HILFE_2:
		_hilfe = 2


func _process(dt: float) -> void:
	if not da or not kit.running or kit.phase in ["pause", "laden"]:
		return
	_merk_tick(dt)
	for i in range(steine.size()):
		var z := SEITE * int(zeigt[i])
		if absf(wrapf(z - float(_dreh[i]), -PI, PI)) > 0.001:   # always on in the same direction
			var rest := fposmod(z - float(_dreh[i]), TAU)
			_dreh[i] = float(_dreh[i]) + minf(rest, SEITE / DREH_S * dt)
			_drehung(i)
	if not an:
		return
	if t_ein >= 0.0:
		var vor := t_ein
		t_ein += dt
		if vor < 0.8 and t_ein >= 0.8:
			kit.ton("riegel")
			kit.regie.schuetteln(0.35)
		_tor_offen(clampf((t_ein - 0.8) / TOR_S, 0.0, 1.0))
		if t_ein > TOR_S + 1.3:
			t_ein = -1.0
			_tor_sperre(false)
			ende()
			regeln.fertig("ritz_tor")
			return
	if kit.phase != "spiel":
		return
	_kamera()
	_ui_tick()


func _kamera() -> void:
	"""over the shoulder: all three stones and the gate behind them; while the gate goes down a little back"""
	var cam: Camera3D = main.view_cam
	var auge := _mitte + _vor * 3.5 + _rechts * 0.25
	var g: float = main.ground_y(auge.x, auge.z)
	auge.y = maxf(_mitte.y + 1.75, g + 0.9)
	if G.abstand(par.tal_von(auge).x, par.tal_von(auge).y) < 0.4:
		auge = _mitte + _vor * 2.4 + Vector3(0, 1.75, 0)
	var ziel := _mitte + Vector3(0, 0.75, 0)
	if t_ein > 0.8:
		ziel.y += 0.35 * smoothstep(0.8, 2.0, t_ein)
	var zu := Transform3D(Basis.IDENTITY, auge).looking_at(ziel, Vector3.UP)
	kit.figur.a.visible = false                             # (one looks with her eyes: she would stand before the stones)
	var L = regeln.lia
	if L.da and L.ok() and L.a.global_position.distance_to(auge) < 1.6:
		L.a.visible = false
	cam.fov = 56.0
	cam.global_transform = _von.interpolate_with(zu, smoothstep(0.0, 0.7, t))


# =======================================================================================================================
# the screen
# =======================================================================================================================
func _karte(i: int, gross: float) -> Array:
	var b := Button.new()
	b.focus_mode = Control.FOCUS_NONE
	b.custom_minimum_size = Vector2(gross, gross)
	var z := Zeichen.new()
	z.set_anchors_preset(Control.PRESET_FULL_RECT)
	z.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.add_child(z)
	b.pressed.connect(func(): drehen(i))
	return [b, z]


func _ui(on: bool) -> void:
	if on and _box == null:
		_box = Control.new()
		_box.name = "k8_ritz_ui"
		_box.set_anchors_preset(Control.PRESET_FULL_RECT)
		_box.mouse_filter = Control.MOUSE_FILTER_IGNORE
		regeln.oberflaeche().add_child(_box)
		for i in range(3):
			var e := _karte(i, 88.0)
			_box.add_child(e[0])
			_karten.append(e)
			var z := Zeichen.new()                           # the note: what was read on the way
			z.size = Vector2(54, 54)
			z.mouse_filter = Control.MOUSE_FILTER_IGNORE
			_box.add_child(z)
			_zettel.append(z)
		_zeile = Label.new()
		_zeile.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		_zeile.add_theme_font_size_override("font_size", 16)
		_zeile.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.8))
		_zeile.add_theme_constant_override("outline_size", 6)
		_box.add_child(_zeile)
		var x := Button.new()
		x.name = "zu"
		x.text = "×"
		x.focus_mode = Control.FOCUS_NONE
		x.custom_minimum_size = Vector2(56, 56)
		x.add_theme_font_size_override("font_size", 28)
		x.pressed.connect(func(): if t_ein < 0.0: ende())
		_box.add_child(x)
	if _box != null:
		_box.visible = on


func _ui_tick() -> void:
	if _box == null or not _box.visible:
		return
	var vs: Vector2 = _box.get_viewport().get_visible_rect().size
	var cam: Camera3D = main.view_cam
	for i in range(3):
		var b: Button = _karten[i][0]
		var fuss: Vector2 = cam.unproject_position((steine[i] as Node3D).global_position + Vector3(0, 0.1, 0))
		var oben: Vector2 = cam.unproject_position((steine[i] as Node3D).global_position + Vector3(0, 1.75, 0))
		var x := clampf(fuss.x, vs.x * 0.5 + (i - 1) * 104.0 - 60.0, vs.x * 0.5 + (i - 1) * 104.0 + vs.x * 0.2 * absf(i - 1.0) + 60.0) if absf(fuss.x - vs.x * 0.5) > vs.x * 0.45 else fuss.x
		b.position = Vector2(x - 44.0, minf(fuss.y + 6.0, vs.y * 0.62))
		b.size = Vector2(88, 88)
		var falsch: bool = _hilfe >= 2 and not richtig(i) and t_ein < 0.0
		var hell := 0.7
		if t_ein >= 0.0 or i == wahl:
			hell = 1.0
		if falsch:
			hell = 0.75 + 0.25 * sin(t * 6.0)
		b.modulate = Color(1, 1, 1, hell)
		(_karten[i][1] as Zeichen).setze(int(zeigt[i]), Color(0.65, 1.0, 0.6) if t_ein >= 0.0 else Color(1.0, 0.86, 0.45) if i == wahl else Color(0.9, 0.9, 0.86))
		var z: Zeichen = _zettel[i]
		z.position = Vector2(x - 27.0, clampf(oben.y - 60.0, 70.0, vs.y * 0.35))
		z.setze(i if gelesen.has(i) or _hilfe >= 2 else -1, Color(1, 1, 1, 0.8))
	var sp: String = kit.taste_text("sprung")
	_zeile.text = T.t("Gelesen – stell die Steine genauso") if t_ein < 0.0 else T.t("Das Tor geht auf")
	if sp != "" and t_ein < 0.0:
		_zeile.text += " · " + sp + ": " + T.t("Zurück")
	_zeile.size = Vector2(vs.x, 26)
	_zeile.position = Vector2(0, maxf(40.0, (_zettel[1] as Control).position.y - 30.0))
	var zu: Button = _box.get_node("zu")
	zu.position = Vector2(vs.x - 74.0, 74.0)
	zu.visible = t_ein < 0.0


func _merk_zeigen(i: int) -> void:
	"""a small card for some seconds: the sign one has just read, one … three"""
	if _merk == null:
		_merk = PanelContainer.new()
		_merk.add_theme_stylebox_override("panel", UI.box(Color(0.04, 0.06, 0.08, 0.78), Color(1, 0.8, 0.45, 0.8), 18, 10, 2))
		_merk.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var h := HBoxContainer.new()
		_merk.add_child(h)
		_merk_z = []
		for _k in range(3):
			var z := Zeichen.new()
			z.custom_minimum_size = Vector2(56, 56)
			h.add_child(z)
			_merk_z.append(z)
		regeln.oberflaeche().add_child(_merk)
	for k in range(3):
		(_merk_z[k] as Zeichen).setze(k if gelesen.has(k) else -1, Color(1.0, 0.86, 0.45) if k == i else Color(0.9, 0.9, 0.86, 0.7))
	_merk_t = 5.0
	_merk.visible = true


func _merk_tick(dt: float) -> void:
	if _merk == null or not _merk.visible:
		return
	_merk_t -= dt
	_merk.modulate.a = clampf(_merk_t, 0.0, 1.0)
	_merk.visible = _merk_t > 0.0 and not an
	var vs: Vector2 = _merk.get_viewport().get_visible_rect().size
	_merk.position = Vector2((vs.x - _merk.size.x) * 0.5, vs.y * 0.17)


func info() -> Dictionary:
	return {"da": da, "an": an, "geloest": geloest, "zeigt": zeigt.duplicate(), "wahl": wahl, "gelesen": gelesen.keys(), "hilfe": _hilfe, "versuche": versuche}


func aufraeumen() -> void:
	for n in _ersatz_n:
		if is_instance_valid(n):
			n.queue_free()
	_ersatz_n.clear()
