extends RefCounted
## Baustelle (Nr. haeuser-3, Punkt 6): Turmdrehkran ohne Spitze. Masse wie scenes.gd _baustelle: Mast 1 × 1 m, 22 m hoch, Ausleger quer dazu von
## x = -18 bis +6, Unterkante 21,2 m. Ursprung = Mastfuss, Ausleger zeigt nach -x (wie heute). Das Seil hängt frei, der Haken 6,4 m über
## dem Boden: niemand stösst an. Erfundene Form, keine Marke.

const Netz = preload("res://scripts/bau_netz.gd")
const Auto = preload("res://scripts/auto_netz.gd")
const GELB := Color(0.93, 0.66, 0.08)
const GRAU := Color(0.42, 0.44, 0.46)
const DUNKEL := Color(0.15, 0.16, 0.17)
const BETON := Color(0.66, 0.65, 0.62)
const UNTEN := 21.2                               # Ausleger
const OBEN := 21.95
const KATZE := -11.0                              # hier steht die Laufkatze
const HAKEN := 6.4


static func bauen(stufe := 2) -> Netz:
	var b := Netz.new(stufe)
	_mast(b)
	_drehkranz(b)
	_ausleger(b)
	_gegenausleger(b)
	_kabine(b)
	_katze(b)
	return b


static func _mast(b: Netz) -> void:
	var s := 0.45
	b.h.kiste(3, Vector3(0, 0.2, 0), Vector3(1.5, 0.4, 1.5), BETON)
	for x: float in [-s, s]:
		for z: float in [-s, s]:
			b.h.kiste(0, Vector3(x, 0.44, z), Vector3(0.24, 0.08, 0.24), GRAU)
	var n: int = [10, 20, 20][b.stufe]
	var y0 := 0.44
	var y1 := 19.9
	var f := (y1 - y0) / n
	var e := [Vector3(-s, 0, -s), Vector3(s, 0, -s), Vector3(s, 0, s), Vector3(-s, 0, s)]
	for k in range(4):
		b.stab(e[k] + Vector3(0, y0, 0), e[k] + Vector3(0, y1, 0), 0.11, GELB)
		var p: Vector3 = e[k]
		var q: Vector3 = e[(k + 1) % 4]
		for i in range(n):                          # Zickzack, jede zweite Seite gegengleich
			var um := (i + k) % 2 == 0
			b.stab((p if um else q) + Vector3(0, y0 + f * i, 0), (q if um else p) + Vector3(0, y0 + f * (i + 1), 0), 0.055 if b.stufe > 0 else 0.075, GELB)
			if b.stufe > 0:
				b.stab(p + Vector3(0, y0 + f * i, 0), q + Vector3(0, y0 + f * i, 0), 0.05, GELB)
	if b.stufe == 0:
		return
	for i in range(1, 7):                           # Stösse der Mastteile: Laschen mit Bolzen
		var y := y0 + (y1 - y0) * i / 7.0
		for k in range(4):
			b.h.kiste(0, e[k] + Vector3(0, y, 0), Vector3(0.15, 0.34, 0.15), GELB.darkened(0.12))
			if b.stufe > 1:
				for dy: float in [-0.1, 0.1]:
					b.h.stange(8, e[k] + Vector3(-0.1, y + dy, 0), e[k] + Vector3(0.1, y + dy, 0), 0.018, GRAU, 6)
	# Leiter innen mit Ruhebühnen
	for z: float in [-0.17, 0.17]:
		b.stab(Vector3(0.28, 0.5, z), Vector3(0.28, 19.9, z), 0.03, GRAU)
	var sp := 65 if b.stufe > 1 else 32
	for i in range(sp):
		var y := 0.6 + 19.2 * i / sp
		b.stab(Vector3(0.28, y, -0.17), Vector3(0.28, y, 0.17), 0.022, GRAU)
	for i in range(1, 4):
		b.h.kiste(0, Vector3(-0.14, y0 + (y1 - y0) * i * 0.25, 0), Vector3(0.56, 0.03, 0.82), GRAU)


static func _drehkranz(b: Netz) -> void:
	b.h.kiste(0, Vector3(0, 19.98, 0), Vector3(1.06, 0.16, 1.06), GELB.darkened(0.1))
	b.h.stange(8, Vector3(0, 20.06, 0), Vector3(0, 20.22, 0), 0.60, DUNKEL, [10, 18, 28][b.stufe])
	b.h.kiste(0, Vector3(0, 20.32, 0), Vector3(1.1, 0.2, 1.1), GELB)
	for x: float in [-0.48, 0.48]:                    # Turmstück bis zum Ausleger
		for z: float in [-0.40, 0.40]:
			b.stab(Vector3(x, 20.4, z), Vector3(x, OBEN, z), 0.12, GELB)
	if b.stufe > 0:
		for z: float in [-0.40, 0.40]:
			b.stab(Vector3(-0.48, 20.42, z), Vector3(0.48, 21.2, z), 0.06, GELB)
		b.h.stange(0, Vector3(0.38, 20.42, 0.1), Vector3(0.38, 20.85, 0.1), 0.13, GRAU, 12)      # Drehmotor


static func _ausleger(b: Netz) -> void:
	"""Dreigurtträger: oben ein Gurt, unten zwei, auf denen die Katze fährt"""
	var x0 := -0.48
	var x1 := -18.0
	var n: int = [10, 15, 18][b.stufe]
	var f := (x1 - x0) / n
	var z := 0.40
	for i in range(n):
		var xa := x0 + f * i
		var xb := xa + f
		var xm := (xa + xb) / 2.0
		for s: float in [-1.0, 1.0]:
			b.stab(Vector3(xa, UNTEN + 0.05, z * s), Vector3(xm, OBEN - 0.04, 0), 0.05 if b.stufe > 0 else 0.07, GELB)
			b.stab(Vector3(xm, OBEN - 0.04, 0), Vector3(xb, UNTEN + 0.05, z * s), 0.05 if b.stufe > 0 else 0.07, GELB)
		if b.stufe > 0:
			b.stab(Vector3(xb, UNTEN + 0.05, -z), Vector3(xb, UNTEN + 0.05, z), 0.045, GELB)
			b.stab(Vector3(xa, UNTEN + 0.05, -z if i % 2 == 0 else z), Vector3(xb, UNTEN + 0.05, z if i % 2 == 0 else -z), 0.035, GELB)
	for s: float in [-1.0, 1.0]:
		b.h.kiste(0, Vector3((x0 + x1) / 2.0, UNTEN + 0.05, z * s), Vector3(x0 - x1, 0.1, 0.085), GELB)
	b.h.kiste(0, Vector3((x0 + x1 + f * 0.5) / 2.0, OBEN - 0.05, 0), Vector3(x0 - x1 + f * 0.5, 0.1, 0.1), GELB)
	b.h.kiste(0, Vector3(x1 - 0.03, UNTEN + 0.1, 0), Vector3(0.08, 0.2, 0.9), GELB.darkened(0.1))
	b.a.polster("glanz", Vector3(x1 + 0.15, UNTEN + 0.34, 0), Vector3(0.12, 0.16, 0.12), 0.04, Color(0.55, 0.06, 0.05))      # Warnlampe, aus


static func _gegenausleger(b: Netz) -> void:
	var x0 := 0.48
	var x1 := 6.0
	for s: float in [-1.0, 1.0]:
		b.h.kiste(0, Vector3((x0 + x1) / 2.0, UNTEN + 0.12, 0.42 * s), Vector3(x1 - x0, 0.24, 0.1), GELB)
	b.h.kiste(0, Vector3(2.4, UNTEN + 0.25, 0), Vector3(3.8, 0.03, 0.8), GRAU)                       # Laufsteg
	if b.stufe > 0:
		for s: float in [-1.0, 1.0]:
			for i in range(5):
				b.stab(Vector3(0.6 + 0.93 * i, UNTEN + 0.24, 0.46 * s), Vector3(0.6 + 0.93 * i, OBEN + 0.05, 0.46 * s), 0.035, GELB)
			for y: float in [UNTEN + 0.50, OBEN + 0.05]:
				b.stab(Vector3(0.5, y, 0.46 * s), Vector3(4.34, y, 0.46 * s), 0.035, GELB)
		b.h.stange(0, Vector3(2.9, UNTEN + 0.52, -0.3), Vector3(2.9, UNTEN + 0.52, 0.3), 0.19, DUNKEL, 14)        # Hubwinde mit Seil
		for z: float in [-0.32, 0.32]:
			b.h.stange(0, Vector3(2.9, UNTEN + 0.52, z - 0.02), Vector3(2.9, UNTEN + 0.52, z + 0.02), 0.25, GELB.darkened(0.15), 16)
		b.stab(Vector3(2.9, UNTEN + 0.70, 0), Vector3(-0.4, UNTEN + 0.42, 0), 0.025, DUNKEL)
	b.h.kiste(8, Vector3(1.5, UNTEN + 0.60, -0.15), Vector3(0.8, 0.68, 0.45), Color(0.72, 0.73, 0.72))     # Schaltschrank
	for i in range(4):                               # Gegengewichte aus Beton
		b.h.kiste(3, Vector3(4.62 + 0.36 * i, UNTEN - 0.10, 0), Vector3(0.32, 1.30, 0.72), BETON.darkened(0.04 * (i % 2)))
		b.h.kiste(0, Vector3(4.62 + 0.36 * i, UNTEN + 0.52, 0), Vector3(0.10, 0.1, 1.0), GRAU)


static func _kabine(b: Netz) -> void:
	"""hängt vorn am Turmstück unter dem Ausleger, Blick nach -x"""
	var m := Vector3(-0.35, 20.2, 1.02)
	var g := Vector3(1.35, 1.75, 0.95)
	var a := b.a
	a.kiste("lack", m + Vector3(0, -g.y / 2.0 + 0.05, 0), Vector3(g.x, 0.10, g.z), GELB)
	a.polster("lack", m + Vector3(0, g.y / 2.0, 0), Vector3(g.x + 0.12, 0.10, g.z + 0.10), 0.04, Color(0.86, 0.86, 0.84))
	a.kiste("lack", m + Vector3(g.x / 2.0 - 0.03, 0, 0), Vector3(0.06, g.y, g.z), GELB)                     # Rückwand
	for s: float in [-1.0, 1.0]:
		a.kiste("lack", m + Vector3(0.1, -0.52, s * (g.z / 2.0 - 0.025)), Vector3(g.x - 0.2, 0.70, 0.05), GELB)
		for x: float in [-g.x / 2.0 + 0.03, 0.12]:
			a.kiste("matt", m + Vector3(x, 0.05, s * (g.z / 2.0 - 0.03)), Vector3(0.06, g.y - 0.1, 0.06), DUNKEL)
	var x0 := m.x - g.x / 2.0 + 0.02
	var x1 := m.x + g.x / 2.0 - 0.06
	var y0 := m.y - 0.17
	var y1 := m.y + g.y / 2.0 - 0.05
	for s: float in [-1.0, 1.0]:
		_scheibe(b, Vector3(x0, y0, m.z + s * 0.46), Vector3(x1, y0, m.z + s * 0.46), Vector3(x1, y1, m.z + s * 0.46), Vector3(x0, y1, m.z + s * 0.46), Vector3(0, 0, s))
	_scheibe(b, Vector3(x0, m.y - 0.78, m.z - 0.44), Vector3(x0, m.y - 0.78, m.z + 0.44), Vector3(x0, y1, m.z + 0.44), Vector3(x0, y1, m.z - 0.44), Vector3(-1, 0, 0))
	for y: float in [20.55, 20.85]:                    # Halter zum Turm
		b.h.kiste(0, Vector3(0.1, y, 0.47), Vector3(0.5, 0.08, 0.2), GELB)
	if b.stufe > 0:
		a.polster("leder", m + Vector3(0.18, -0.38, 0), Vector3(0.46, 0.13, 0.46), 0.04, DUNKEL)
		a.polster("leder", m + Vector3(0.40, -0.02, 0), Vector3(0.12, 0.66, 0.44), 0.04, DUNKEL)
		a.polster("matt", m + Vector3(0.18, -0.62, 0), Vector3(0.3, 0.36, 0.3), 0.04, GRAU)
		for s: float in [-1.0, 1.0]:
			a.polster("matt", m + Vector3(0.05, -0.24, 0.31 * s), Vector3(0.42, 0.10, 0.12), 0.03, GRAU)


static func _scheibe(b: Netz, p: Vector3, q: Vector3, r: Vector3, s: Vector3, n: Vector3) -> void:
	b.a.viereck("glanz" if b.stufe == 0 else "glas", p, q, r, s, n, Color(0.15, 0.2, 0.25))


static func _katze(b: Netz) -> void:
	"""Laufkatze, vier Seilstränge, Hakenflasche und Haken"""
	b.h.kiste(0, Vector3(KATZE, UNTEN - 0.10, 0), Vector3(0.9, 0.12, 0.72), GRAU)
	for x: float in [-0.35, 0.35]:
		for z: float in [-0.42, 0.42]:
			b.h.stange(0, Vector3(KATZE + x, UNTEN + 0.04, z * 1.13 - 0.03), Vector3(KATZE + x, UNTEN + 0.04, z * 1.13 + 0.03), 0.09, DUNKEL, [6, 10, 14][b.stufe])
			if b.stufe > 0:
				b.h.kiste(0, Vector3(KATZE + x, UNTEN - 0.03, z * 1.13), Vector3(0.08, 0.22, 0.03), GRAU)
	var y := HAKEN + 0.95
	for x: float in ([0.0] if b.stufe == 0 else [-0.16, 0.16]):
		for z: float in ([0.0] if b.stufe == 0 else [-0.07, 0.07]):
			b.stab(Vector3(KATZE + x, UNTEN - 0.14, z), Vector3(KATZE + x, y, z), 0.028 if b.stufe > 0 else 0.05, DUNKEL)
	b.a.polster("lack", Vector3(KATZE, y - 0.16, 0), Vector3(0.56, 0.42, 0.20), 0.05, GELB)
	if b.stufe > 0:
		for s: float in [-1.0, 1.0]:
			for i in range(3):                         # schwarze Warnstreifen
				b.a.kiste("matt", Vector3(KATZE - 0.17 + 0.17 * i, y - 0.16, 0.101 * s), Vector3(0.06, 0.36, 0.006), DUNKEL, Basis(Vector3.BACK, 0.35))
	b.a.rohr("chrom", [Vector3(KATZE, y - 0.36, 0), Vector3(KATZE, y - 0.47, 0)], 0.045, GRAU, 0, 1)
	var hk := []
	for e in [[0.0, -0.45], [0.015, -0.54], [0.10, -0.63], [0.125, -0.74], [0.06, -0.84], [-0.05, -0.86], [-0.135, -0.79], [-0.15, -0.69]]:
		hk.append(Vector3(KATZE + float(e[0]), y + float(e[1]), 0))
	b.a.schlauch("matt", Auto.lauf(hk, [0.034, 0.036, 0.046, 0.055, 0.058, 0.052, 0.036, 0.014], 3, 1.0, Vector3.BACK), b.a.seg(10, 7, 5), DUNKEL)
