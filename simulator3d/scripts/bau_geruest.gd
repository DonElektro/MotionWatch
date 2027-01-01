extends RefCounted
## Baustelle (Nr. haeuser-3, Punkt 6): Fassadengerüst mit Rohren, Belägen, Bordbrettern, Leitern und Netz. Neu, heute steht keines da.
## Ursprung am Boden in der Mitte, lang in x, Wand bei -z, Netz bei +z. felder zu 2,5 m, lagen zu 2,0 m (oberste Brüstung 1 m darüber).
## Vorgabe 2 Felder, 2 Lagen: 5,1 × 0,9 m, 5,1 m hoch: passt auf die Rückseite des Hindernisses der Rohre (5 × 4 m). Das Netz beginnt
## erst bei 2 m: wer dahinter geht, bleibt im Kamerabild sichtbar.

const Netz = preload("res://scripts/bau_netz.gd")
const Ding = preload("res://scripts/bau_material.gd")
const ROHR := Color(0.64, 0.66, 0.68)
const HOLZ := Color(0.70, 0.54, 0.33)
const BORD := Color(0.84, 0.66, 0.16)
const TUCH := Color(0.22, 0.58, 0.32, 0.9)
const TIEF := 0.73
const FELD := 2.5
const LAGE := 2.0


static func bauen(stufe := 2, felder := 2, lagen := 2, netz := true) -> Netz:
	var b := Netz.new(stufe, 0.4)
	var x0 := -FELD * felder / 2.0
	var x1 := -x0
	var zi := -TIEF / 2.0
	var za := TIEF / 2.0
	var oben := LAGE * lagen + 1.05
	var r := 0.024 if stufe > 0 else 0.03
	for i in range(felder + 1):
		var x := x0 + FELD * i
		for z: float in [zi, za]:
			b.h.kiste(1, Vector3(x, 0.02, z), Vector3(0.28, 0.04, 0.22), HOLZ.darkened(0.25))                # Unterlage und Spindel
			b.h.kiste(0, Vector3(x, 0.045, z), Vector3(0.15, 0.012, 0.15), ROHR)
			if stufe > 0:
				b.rohr(Vector3(x, 0.05, z), Vector3(x, 0.24, z), 0.017, ROHR.darkened(0.2))
				b.h.kiste(0, Vector3(x, 0.21, z), Vector3(0.12, 0.025, 0.05), ROHR.darkened(0.3))
			b.rohr(Vector3(x, 0.20 if stufe > 0 else 0.0, z), Vector3(x, oben if z > 0.0 else oben - 0.95, z), r, ROHR)
		for k in range(lagen + 1):
			var y := LAGE * k + 0.28 if k == 0 else LAGE * k - 0.05
			b.rohr(Vector3(x, y, zi), Vector3(x, y, za), r, ROHR)
			if stufe > 0 and k > 0:                          # Eckaussteifung im Rahmen
				b.rohr(Vector3(x, y, zi + 0.22), Vector3(x, y - 0.24, zi), 0.014, ROHR)
				b.rohr(Vector3(x, y, za - 0.22), Vector3(x, y - 0.24, za), 0.014, ROHR)
		if stufe > 0:
			for k in range(1, lagen + 1):                       # Anker zur Wand, Kupplungen
				b.rohr(Vector3(x, LAGE * k - 0.20, za * 0.2), Vector3(x, LAGE * k - 0.20, zi - 0.16), 0.016, ROHR.darkened(0.15))
				for z: float in [zi, za]:
					b.h.kiste(0, Vector3(x, LAGE * k + 0.03, z), Vector3(0.07, 0.07, 0.07), ROHR.darkened(0.25))
	for z: float in [zi, za]:                                  # Fussriegel
		b.rohr(Vector3(x0, 0.28, z), Vector3(x1, 0.28, z), r, ROHR)
	for i in range(felder):
		var xa := x0 + FELD * i
		var xb := xa + FELD
		for k in range(1, lagen + 1):
			var y := LAGE * k
			var luke := (i + k) % 2 == 1                         # hier geht die Leiter durch
			for q in range(3):
				var z := zi + 0.13 + 0.235 * q
				var a0 := xa + 0.03
				if luke and q < 2:
					a0 = xa + 0.68
				b.h.kiste(6, Vector3((a0 + xb - 0.03) / 2.0, y, z), Vector3(xb - 0.03 - a0, 0.045, 0.225), HOLZ.darkened(0.08 * ((q + i + k) % 3)))
				if stufe > 1:                                    # Beschlag an den Enden
					for xx: float in [a0 + 0.02, xb - 0.05]:
						b.h.kiste(0, Vector3(xx, y, z), Vector3(0.045, 0.052, 0.229), ROHR)
			b.h.kiste(6, Vector3((xa + xb) / 2.0, y + 0.10, za - 0.035), Vector3(FELD - 0.05, 0.15, 0.03), BORD)
			for dy: float in [0.5, 1.0]:
				b.rohr(Vector3(xa, y + dy, za), Vector3(xb, y + dy, za), r * 0.85, ROHR)
			if luke and stufe > 0:
				_leiter(b, Vector3(xa + 0.50, y - LAGE + 0.05, zi + 0.23), Vector3(xa + 0.14, y + 0.95, zi + 0.23))
			if i % 2 == k % 2:
				b.rohr(Vector3(xa, y - LAGE + 0.28, za + 0.03), Vector3(xb, y - 0.06, za + 0.03), r * 0.85, ROHR)
			else:
				b.rohr(Vector3(xb, y - LAGE + 0.28, za + 0.03), Vector3(xa, y - 0.06, za + 0.03), r * 0.85, ROHR)
	for x: float in [x0, x1]:                                   # Stirnseiten
		for k in range(1, lagen + 1):
			for dy: float in [0.5, 1.0]:
				b.rohr(Vector3(x, LAGE * k + dy, zi), Vector3(x, LAGE * k + dy, za), r * 0.85, ROHR)
			b.h.kiste(6, Vector3(x, LAGE * k + 0.10, 0), Vector3(0.03, 0.15, TIEF - 0.08), BORD)
			if k == lagen:
				b.rohr(Vector3(x, LAGE * k, zi), Vector3(x, LAGE * k + 1.02, zi), r, ROHR)
	if netz:
		_tuch(b, x0, x1, LAGE - 0.05, oben - 0.02, za + 0.065)
	return b


static func _leiter(b: Netz, p: Vector3, q: Vector3) -> void:
	for z: float in [-0.17, 0.17]:
		b.h.stange(0, p + Vector3(0, 0, z), q + Vector3(0, 0, z), 0.018, ROHR, 6)
	var n := int(p.distance_to(q) / 0.28)
	for i in range(1, n):
		var m := p.lerp(q, float(i) / n)
		b.stab(m + Vector3(0, 0, -0.17), m + Vector3(0, 0, 0.17), 0.024, ROHR)


static func _tuch(b: Netz, x0: float, x1: float, y0: float, y1: float, z: float) -> void:
	"""das Netz hängt zwischen den Kabelbindern leicht durch"""
	var nx: int = [2, 10, 20][b.stufe]
	var ny: int = [1, 4, 8][b.stufe]
	var ort := func(i: int, j: int) -> Vector3:
		var u := float(i) / nx
		var v := float(j) / ny
		var bauch := 0.0 if b.stufe == 0 else 0.05 * absf(sin(PI * u * 4.0)) * (0.55 + 0.45 * sin(v * 7.0 + u * 5.0))
		return Vector3(lerpf(x0, x1, u), lerpf(y0, y1, v) - (0.0 if j > 0 else 0.03 * absf(sin(PI * u * 4.0))), z + bauch)
	for i in range(nx):
		for j in range(ny):
			b.tuch(ort.call(i, j), ort.call(i + 1, j), ort.call(i + 1, j + 1), ort.call(i, j + 1), TUCH.darkened(0.10 * absf(sin(i * 2.4 + j))), Vector2(0.04, 0.04))


static func rohbau(stufe := 2) -> Netz:
	"""das Gerüst an einer angefangenen Backsteinmauer mit Fensterloch (4,9 m lang, 3,9 m hoch), zusammen 5,3 × 1,4 m"""
	var b := bauen(stufe)
	b.dazu(Ding.bauen("mauer", stufe, {"l": 4.9, "h": 3.9, "dick": 0.25, "loch": [-1.5, 1.0, 0.1, 2.3]}), Transform3D(Basis(), Vector3(0, 0, -0.68)))
	return b
