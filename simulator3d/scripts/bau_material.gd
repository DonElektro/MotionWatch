extends RefCounted
## Baustelle (Nr. haeuser-3, Punkt 6): Material und Geräte. bauen(art, stufe, q) -> Bauteil (q: n = Zahl der alten Paletten, l, col). Ursprung am Boden, vorn = +z.
## Plätze von heute (scenes.gd prop), die neuen Dinge passen genau hinein, darum bleibt jedes Hindernis wie es ist:
##   «pallets» 2,55 × 0,8 m, bis 1,4 m hoch, Mitte x 0,6 … backsteine, zement, paletten, schalbretter, eisen, mischer (mit Schubkarre)
##   «crates»  2,1 × 2,15 m, 2,0 m hoch, Mitte z 0,33 … kisten, kies (Haufen in einer Box)
##   «barrels» 1,7 m im Rund, 0,9 m hoch … faesser      «wall» Länge × 1,3 × 0,5 m … mauer
## Dazu rohre (fünf Stück, 5 m, 0,7 m hoch), bauzaun, absperrung, kegel, kiste (Werkzeugkiste), mauer als Rohbau. Keine Marken, keine Aufschriften.

const Netz = preload("res://scripts/bau_netz.gd")
const Auto = preload("res://scripts/auto_netz.gd")
const ARTEN := ["backsteine", "zement", "paletten", "schalbretter", "eisen", "mischer", "karre", "kisten", "kies", "faesser", "mauer", "rohre", "bauzaun", "absperrung", "kegel", "kiste"]
const PALETTEN_PLATZ := ["backsteine", "zement", "schalbretter", "eisen", "mischer", "paletten"]
const KISTEN_PLATZ := ["kisten", "kies"]
const HOLZ := Color(0.66, 0.51, 0.33)
const ZIEGEL := Color(0.72, 0.33, 0.20)
const ROST := Color(0.42, 0.24, 0.16)
const STAHL := Color(0.60, 0.61, 0.62)
const DUNKEL := Color(0.14, 0.14, 0.15)
const ROT := Color(0.78, 0.10, 0.08)
const WEISS := Color(0.92, 0.92, 0.90)


static func bauen(art: String, stufe := 2, q := {}) -> Netz:
	var b := Netz.new(stufe, float(q.get("saat", 0.2)))
	var hoch: float = 0.15 * int(q.get("n", 8))                  # «pallets»: so hoch war der alte Stapel aus n Paletten
	match art:
		"backsteine":
			_backsteine(b, Vector3.ZERO, int(round((hoch - 0.20) / 0.14)))
			_backsteine(b, Vector3(1.35, 0, 0), 2)
		"zement":
			_zement(b, Vector3.ZERO, int(round((hoch - 0.15) / 0.122)))
			_zement(b, Vector3(1.35, 0, 0), 2)
		"paletten":
			for i in range(int(q.get("n", 8))):
				_palette(b, Transform3D(Basis(Vector3.UP, (b.h.zahl() - 0.5) * 0.10), Vector3((b.h.zahl() - 0.5) * 0.07, 0.15 * i, 0)))
			_palette(b, Transform3D(Basis(), Vector3(1.35, 0, 0)))
		"schalbretter":
			_schalbretter(b)
		"eisen":
			_eisen(b)
		"mischer":
			_mischer(b)
			b.dazu(bauen("karre", stufe), Transform3D(Basis(Vector3.UP, 0.0), Vector3(1.28, 0, 0.0)))
		"karre":
			_karre(b)
		"kisten":
			_kisten(b)
		"kies":
			_kies(b)
		"faesser":
			_faesser(b, q.get("col", Color(0.15, 0.35, 0.6)))
		"mauer":
			_mauer(b, float(q.get("l", 5.0)), float(q.get("h", 1.3)), float(q.get("dick", 0.44)), q.get("loch", []))
		"rohre":
			_rohre(b)
		"bauzaun":
			_bauzaun(b, float(q.get("l", 10.0)), float(q.get("hoch", 2.0)))
		"absperrung":
			_absperrung(b, float(q.get("l", 2.0)))
		"kegel":
			_kegel(b, Vector3.ZERO)
		"kiste":
			_werkzeugkiste(b)
	return b


# ---- auf Paletten ---------------------------------------------------------------------------------------------------------
static func _palette(b: Netz, t: Transform3D) -> void:
	"""1,2 × 0,8 m, 0,144 m hoch: Bretter, Klötze, Kufen"""
	if b.stufe == 0:
		b.h.kiste(1, t * Vector3(0, 0.125, 0), Vector3(1.2, 0.035, 0.8), HOLZ, t.basis)
		for z: float in [-0.35, 0.0, 0.35]:
			b.h.kiste(6, t * Vector3(0, 0.054, z), Vector3(1.2, 0.108, 0.10), HOLZ.darkened(0.25), t.basis)
		return
	for z: float in [-0.35, 0.0, 0.35]:
		b.h.kiste(6, t * Vector3(0, 0.011, z), Vector3(1.2, 0.022, 0.10), HOLZ.darkened(0.15), t.basis)
		for x: float in [-0.53, 0.0, 0.53]:
			b.h.kiste(6, t * Vector3(x, 0.061, z), Vector3(0.14, 0.078, 0.10), HOLZ.darkened(0.2), t.basis, ["y+", "y-"])
	for x: float in [-0.53, 0.0, 0.53]:
		b.h.kiste(6, t * Vector3(x, 0.111, 0), Vector3(0.14, 0.022, 0.8), HOLZ.darkened(0.10), t.basis)
	for i in range(7 if b.stufe > 1 else 5):
		var n := 6.0 if b.stufe > 1 else 4.0
		b.h.kiste(6, t * Vector3(0, 0.133, -0.35 + 0.70 * i / n), Vector3(1.2, 0.022, 0.095), HOLZ.darkened(0.14 * b.h.zahl()), t.basis)


static func _backsteine(b: Netz, p: Vector3, lagen: int) -> void:
	_palette(b, Transform3D(Basis(), p))
	var ho := 0.14
	for i in range(lagen):
		var c := ZIEGEL.darkened(0.14 * b.h.zahl()).lerp(Color(0.80, 0.45, 0.28), 0.3 * b.h.zahl())
		b.steine(p + Vector3(0, 0.146 + ho * (i + 0.5), 0), Vector3(1.15, ho - 0.006, 0.76), Vector2(0.2875, 0.19), 0.5 if i % 2 == 0 else 0.0, c)
	var y := 0.146 + ho * lagen
	if b.stufe > 1:                                           # angefangene oberste Schicht, Lochung sichtbar
		for i in range(5):
			var m := p + Vector3(-0.43 + 0.2875 * (i % 3), y + ho / 2.0, -0.285 + 0.19 * (i / 3))
			b.h.kiste(0, m, Vector3(0.28, ho - 0.008, 0.182), ZIEGEL.darkened(0.12 * b.h.zahl()))
			for k in range(8):
				b.h.kiste(0, m + Vector3(-0.105 + 0.07 * (k % 4), ho / 2.0 - 0.003, -0.04 + 0.08 * (k / 4)), Vector3(0.045, 0.004, 0.05), ZIEGEL.darkened(0.72), Basis(), ["y-"])
	for x: float in [-0.3, 0.3]:                               # Umreifung
		for s: float in [-1.0, 1.0]:
			b.h.kiste(0, p + Vector3(x, 0.146 + ho * lagen / 2.0, s * 0.384), Vector3(0.016, ho * lagen, 0.003), DUNKEL)


static func _zement(b: Netz, p: Vector3, lagen: int) -> void:
	"""Säcke zu 0,58 × 0,39 m, im Verband, drei je Lage"""
	_palette(b, Transform3D(Basis(), p))
	var papier := Color(0.76, 0.70, 0.58)
	for i in range(lagen):
		var y := 0.146 + 0.062 + 0.122 * i
		for k in range(4):
			if i == lagen - 1 and k == 3:
				continue
			var m := p + Vector3(-0.29 + 0.58 * (k % 2), y, -0.195 + 0.39 * (k / 2))
			var dreh := (b.h.zahl() - 0.5) * 0.09
			var c := papier.darkened(0.10 * b.h.zahl())
			var ort := m + Vector3((b.h.zahl() - 0.5) * 0.03, 0, (b.h.zahl() - 0.5) * 0.02)
			if b.stufe > 1:
				b.a.polster("matt", ort, Vector3(0.57, 0.112, 0.375), 0.042, c, Basis(Vector3.UP, dreh), 0.010)
			else:
				b.a.kiste("matt", ort, Vector3(0.55, 0.098, 0.355), c, Basis(Vector3.UP, dreh))
			if b.stufe > 0:                                    # farbiger Streifen, kein Aufdruck
				var s := 1.0 if k / 2 == 1 else -1.0
				b.a.kiste("matt", m + Vector3(0, 0.0, 0.196 * s), Vector3(0.34, 0.040, 0.014), Color(0.20, 0.42, 0.50), Basis(Vector3.UP, dreh))


static func _schalbretter(b: Netz) -> void:
	"""gelbe Schaltafeln und rohe Bretter auf Kanthölzern, 2,5 m lang"""
	for x: float in [-0.35, 0.6, 1.55]:
		b.h.kiste(6, Vector3(x, 0.05, 0), Vector3(0.10, 0.10, 0.8), HOLZ.darkened(0.3))
	var y := 0.10
	var n: int = [3, 9, 14][b.stufe]
	var d := 0.38 / n
	for i in range(n):
		var v := Vector3(0.6 + (b.h.zahl() - 0.5) * 0.05, y + d * (i + 0.5), -0.14 + (b.h.zahl() - 0.5) * 0.02)
		b.h.kiste(0, v, Vector3(2.46, d - 0.004, 0.50), Color(0.88, 0.66, 0.14).darkened(0.10 * b.h.zahl()))
		if b.stufe > 0:
			for s: float in [-1.0, 1.0]:                       # rote Kantenschoner
				b.h.kiste(0, v + Vector3(1.225 * s, 0, 0), Vector3(0.018, d - 0.003, 0.504), Color(0.70, 0.14, 0.10))
	for i in range(3 if b.stufe > 0 else 1):
		b.h.kiste(6, Vector3(0.1 + 0.55 * i, 0.51, -0.14), Vector3(0.06, 0.06, 0.52), HOLZ.darkened(0.25))
	for i in range(5 if b.stufe > 0 else 2):                   # Bretter oben, etwas schief gestapelt
		for k in range(2 if b.stufe > 0 else 1):
			b.h.kiste(6, Vector3(0.58 + 0.05 * k, 0.56 + 0.04 * i, -0.26 + 0.24 * k), Vector3(2.35 - 0.2 * b.h.zahl(), 0.032, 0.20), HOLZ.lightened(0.10 * b.h.zahl()), Basis(Vector3.UP, 0.03 * (b.h.zahl() - 0.5)))
	for i in range(6 if b.stufe > 0 else 3):                   # Kanthölzer daneben
		b.h.kiste(6, Vector3(0.6, 0.15 + 0.105 * (i / 2), 0.20 + 0.115 * (i % 2) + 0.0), Vector3(2.4, 0.10, 0.10), HOLZ.darkened(0.12 * b.h.zahl()))


static func _eisen(b: Netz) -> void:
	"""Armierungseisen in Bündeln, Bügelkörbe und Matten, 2,5 m lang"""
	for x: float in [-0.35, 0.6, 1.55]:
		b.h.kiste(6, Vector3(x, 0.05, 0), Vector3(0.10, 0.10, 0.8), HOLZ.darkened(0.3))
	for k in range(3):                                        # Bündel
		var m := Vector3(0.6, 0.17, -0.28 + 0.155 * k)
		var n: int = [1, 7, 16][b.stufe]
		for i in range(n):
			var w := i * 2.4
			var q := Vector3(0, sin(w), cos(w)) * 0.058 * sqrt(float(i) / n)
			var lx := 0.04 * (b.h.zahl() - 0.5)
			b.stab(m + q + Vector3(-1.23 + lx, 0, 0), m + q + Vector3(1.23 + lx, 0, 0), 0.10 if b.stufe == 0 else 0.022, ROST.lightened(0.12 * b.h.zahl()))
		if b.stufe > 0:
			for x: float in [-0.7, 0.0, 0.7]:
				b.h.stange(0, m + Vector3(x - 0.008, 0, 0), m + Vector3(x + 0.008, 0, 0), 0.072, DUNKEL, 8)
	var s := 0.15                                              # Korb: vier Stäbe, Bügel
	var mk := Vector3(0.6, 0.30, 0.20)
	var ecken := [Vector3(0, -s, -s), Vector3(0, -s, s), Vector3(0, s, s), Vector3(0, s, -s)]
	for lage in range(2):
		var o := mk + Vector3(0, 0.33 * lage, 0)
		for e: Vector3 in ecken:
			b.stab(o + e + Vector3(-1.22, 0, 0), o + e + Vector3(1.22, 0, 0), 0.020, ROST)
		var n: int = [5, 10, 17][b.stufe]
		for i in range(n):
			var x := -1.12 + 2.24 * i / (n - 1)
			for k in range(4):
				b.stab(o + ecken[k] + Vector3(x, 0, 0), o + ecken[(k + 1) % 4] + Vector3(x, 0, 0), 0.014, ROST.lightened(0.08))
	for k in range(3 if b.stufe > 0 else 1):                     # Matten, darauf gelegt
		var y := 0.27 + 0.03 * k
		for i in range(4):
			b.stab(Vector3(-0.62, y, -0.36 + 0.12 * i), Vector3(1.80, y, -0.36 + 0.12 * i), 0.010, ROST.lightened(0.15))
		for i in range(14 if b.stufe > 0 else 6):
			var x := -0.58 + 2.34 * i / (13.0 if b.stufe > 0 else 5.0)
			b.stab(Vector3(x, y + 0.01, -0.38), Vector3(x, y + 0.01, 0.02), 0.010, ROST.lightened(0.15))


# ---- Geräte ---------------------------------------------------------------------------------------------------------------
static func _mischer(b: Netz) -> void:
	"""Betonmischer: gekippte Trommel im Bügel, Motorkasten, Handrad, zwei Räder; 1,2 × 0,8 × 1,4 m"""
	var a := b.a
	var orange := Color(0.90, 0.42, 0.08)
	var achse := Basis(Vector3.BACK, 0.62)                        # Öffnung schräg nach oben, zu -x … +x
	var tr := Transform3D(achse, Vector3(0.02, 0.86, 0))
	var n := a.seg(28, 18, 10)
	a.dreh("lack", [[-0.42, 0.0], [-0.42, 0.14], [-0.40, 0.17], [-0.22, 0.345], [-0.20, 0.36], [0.02, 0.36], [0.04, 0.345], [0.34, 0.205], [0.37, 0.205], [0.37, 0.185], [0.34, 0.185], [0.06, 0.32]], n, tr, orange)
	a.dreh("matt", [[-0.10, 0.355], [-0.10, 0.385], [-0.10, 0.385], [-0.04, 0.385], [-0.04, 0.385], [-0.04, 0.355]], n, tr, DUNKEL)      # Zahnkranz
	a.dreh("matt", [[0.05, 0.32], [0.05, 0.0]], n, tr, Color(0.40, 0.39, 0.37))                                     # Blick hinein: Betonreste
	if a.stufe > 0:
		for i in range(3):
			var w := TAU * i / 3.0
			a.kiste("matt", tr * Vector3(0.20, cos(w) * 0.16, sin(w) * 0.16), Vector3(0.24, 0.10, 0.015), Color(0.45, 0.44, 0.42), achse * Basis(Vector3.RIGHT, -w))
	var n2 := a.seg(9, 7, 4)
	var rahmen := Color(0.16, 0.33, 0.55)
	a.rohr("lack", [Vector3(0.02, 0.86, -0.40), Vector3(0.02, 0.50, -0.38), Vector3(0.02, 0.42, 0.0), Vector3(0.02, 0.50, 0.38), Vector3(0.02, 0.86, 0.40)], 0.030, rahmen, n2, 4)      # Bügel
	for s: float in [-1.0, 1.0]:
		a.rohr("lack", [Vector3(-0.38, 0.06, 0.34 * s), Vector3(-0.10, 0.60, 0.345 * s), Vector3(0.16, 0.60, 0.345 * s), Vector3(0.50, 0.03, 0.34 * s)], 0.024, rahmen, n2, 3)
		a.dreh("matt", [[-0.03, 0.0], [-0.03, 0.055], [-0.03, 0.055], [0.03, 0.055], [0.03, 0.055], [0.03, 0.0]], a.seg(14, 9, 6), Transform3D(Basis(Vector3.UP, -PI / 2.0 * s), Vector3(0.02, 0.86, 0.385 * s)), DUNKEL)
		var rad := Transform3D(Basis(Vector3.UP, -PI / 2.0 * s), Vector3(-0.38, 0.15, 0.37 * s))
		a.dreh("gummi", [[-0.03, 0.08], [-0.03, 0.13], [-0.02, 0.148], [0.02, 0.148], [0.03, 0.13], [0.03, 0.08]], a.seg(20, 12, 8), rad, DUNKEL)
		a.dreh("lack", [[0.02, 0.085], [0.0, 0.05], [0.03, 0.03], [0.03, 0.0]], a.seg(16, 10, 8), rad, WEISS.darkened(0.1))
	a.rohr("lack", [Vector3(-0.38, 0.15, -0.36), Vector3(-0.38, 0.15, 0.36)], 0.018, rahmen, n2, 1)
	a.rohr("lack", [Vector3(0.44, 0.13, -0.34), Vector3(0.44, 0.13, 0.34)], 0.020, rahmen, n2, 1)
	a.polster("lack", Vector3(-0.36, 0.66, 0.0), Vector3(0.24, 0.38, 0.30), 0.045, orange, Basis(Vector3.BACK, 0.25))                 # Motorkasten
	if a.stufe > 0:
		for i in range(5):
			a.polster("matt", Vector3(-0.478 + 0.0, 0.58 + 0.05 * i, 0.0) + Vector3(-0.012 * i, 0, 0), Vector3(0.012, 0.016, 0.20), 0.005, DUNKEL)
		a.polster("matt", Vector3(-0.36, 0.68, 0.155), Vector3(0.07, 0.10, 0.02), 0.008, DUNKEL)
		a.polster("matt", Vector3(-0.345, 0.70, 0.168), Vector3(0.022, 0.03, 0.014), 0.005, Color(0.1, 0.6, 0.2))
		a.polster("matt", Vector3(-0.375, 0.66, 0.168), Vector3(0.022, 0.03, 0.014), 0.005, ROT)
		var ring := []                                         # Handrad
		for i in range(13):
			var w := TAU * i / 12.0
			ring.append(Vector3(0.02 + cos(w) * 0.19, 0.86 + sin(w) * 0.19, 0.44))
		a.schlauch("matt", Auto.lauf(ring, 0.014, 2, 1.0, Vector3.BACK), 6, DUNKEL, false)
		for i in range(3):
			var w := TAU * i / 3.0
			a.rohr("matt", [Vector3(0.02, 0.86, 0.42), Vector3(0.02 + cos(w) * 0.19, 0.86 + sin(w) * 0.19, 0.44)], 0.009, DUNKEL, 5, 1)


static func _karre(b: Netz) -> void:
	"""Schubkarre: Mulde, Rad vorn (+x), Griffe hinten; 1,3 × 0,62 × 0,66 m"""
	var a := b.a
	var gruen := Color(0.16, 0.40, 0.24)
	var oben := [Vector3(-0.34, 0.66, -0.30), Vector3(0.50, 0.64, -0.27), Vector3(0.50, 0.64, 0.27), Vector3(-0.34, 0.66, 0.30)]
	var unten := [Vector3(-0.20, 0.36, -0.19), Vector3(0.22, 0.34, -0.17), Vector3(0.22, 0.34, 0.17), Vector3(-0.20, 0.36, 0.19)]
	var m := Vector3(0.05, 0.55, 0)
	for i in range(4):                                        # Mulde aussen und innen
		var j := (i + 1) % 4
		var n: Vector3 = (oben[j] - oben[i]).cross(unten[i] - oben[i]).normalized()
		if n.dot((oben[i] + unten[j]) / 2.0 - m) < 0.0:
			n = -n
		a.viereck("lack", unten[i], unten[j], oben[j], oben[i], n, gruen)
		var d := n * 0.008
		a.viereck("lack", unten[i] - d, unten[j] - d, oben[j] - d, oben[i] - d, -n, gruen.darkened(0.25))
		a.rohr("lack", [oben[i], oben[j]], 0.012, gruen, a.seg(7, 6, 4), 1)
	a.viereck("lack", unten[0], unten[1], unten[2], unten[3], Vector3.DOWN, gruen)
	var fuell := []                                           # Sand bis gut zur Hälfte
	for i in range(4):
		fuell.append((unten[i] as Vector3).lerp(oben[i], 0.55))
	a.viereck("matt", fuell[0], fuell[1], fuell[2], fuell[3], Vector3.UP, Color(0.60, 0.54, 0.45))
	if b.stufe > 0:
		b.haufen(Vector3(0.05, 0.53, 0), 0.27, 0.19, 0.15, Color(0.66, 0.60, 0.50), 2.0)              # Sand in der Mulde
	var r := a.seg(8, 6, 4)
	for s: float in [-1.0, 1.0]:
		a.rohr("lack", [Vector3(-0.78, 0.60, 0.27 * s), Vector3(-0.60, 0.58, 0.27 * s), Vector3(-0.22, 0.34, 0.22 * s), Vector3(0.22, 0.30, 0.15 * s), Vector3(0.52, 0.19, 0.075 * s)], 0.016, STAHL.darkened(0.15), r, 3)
		a.rohr("gummi", [Vector3(-0.80, 0.603, 0.27 * s), Vector3(-0.66, 0.587, 0.27 * s)], 0.021, DUNKEL, r, 1)
		a.rohr("lack", [Vector3(-0.22, 0.34, 0.22 * s), Vector3(-0.28, 0.02, 0.24 * s), Vector3(-0.12, 0.02, 0.23 * s), Vector3(0.05, 0.32, 0.18 * s)], 0.014, STAHL.darkened(0.15), r, 1)
	var t := Transform3D(Basis(Vector3.UP, PI / 2.0), Vector3(0.52, 0.19, 0))
	a.dreh("gummi", [[-0.035, 0.11], [-0.045, 0.15], [-0.03, 0.185], [0.0, 0.19], [0.03, 0.185], [0.045, 0.15], [0.035, 0.11]], a.seg(22, 14, 9), t, DUNKEL)
	for s: float in [-1.0, 1.0]:
		a.dreh("lack", [[0.03, 0.115], [0.01, 0.07], [0.035, 0.03], [0.04, 0.0]], a.seg(16, 10, 8), Transform3D(Basis(Vector3.UP, PI / 2.0 * s), t.origin), Color(0.80, 0.20, 0.12))


static func _werkzeugkiste(b: Netz) -> void:
	"""1,2 × 0,8 × 0,7 m, rot, mit Deckel, Kufen, Schlössern (das, was ein Dieb will)"""
	var a := b.a
	var c := Color(0.72, 0.10, 0.09)
	a.polster("lack", Vector3(0, 0.36, 0), Vector3(1.18, 0.54, 0.66), 0.03, c)
	a.polster("lack", Vector3(0, 0.72, 0), Vector3(1.20, 0.16, 0.70), 0.045, c.lightened(0.04))
	for x: float in [-0.42, 0.42]:
		a.polster("matt", Vector3(x, 0.045, 0), Vector3(0.12, 0.09, 0.66), 0.02, DUNKEL)
		if a.stufe > 0:
			a.polster("chrom", Vector3(x * 0.8, 0.63, 0.345), Vector3(0.07, 0.12, 0.02), 0.008, STAHL)
			a.polster("matt", Vector3(x * 0.8, 0.585, 0.362), Vector3(0.05, 0.055, 0.02), 0.008, Color(0.75, 0.62, 0.2))
	if a.stufe > 0:
		a.polster("matt", Vector3(0, 0.632, 0), Vector3(1.19, 0.012, 0.69), 0.004, DUNKEL)
		for s: float in [-1.0, 1.0]:
			a.rohr("matt", [Vector3(0.59 * s, 0.44, -0.14), Vector3(0.64 * s, 0.42, -0.12), Vector3(0.64 * s, 0.42, 0.12), Vector3(0.59 * s, 0.44, 0.14)], 0.012, DUNKEL, 7, 2)
		for x: float in [-0.25, 0.0, 0.25]:
			a.polster("lack", Vector3(x, 0.33, 0.332), Vector3(0.10, 0.36, 0.012), 0.005, c.darkened(0.12))


# ---- Kisten, Kies, Fässer, Mauer, Rohre ----------------------------------------------------------------------------------------
static func _kisten(b: Netz) -> void:
	"""fünf Transportkisten 1 × 1 × 1 m wie heute: je zwei übereinander, eine davor"""
	for e in [[-0.55, 0.5, 0.0], [0.55, 0.5, 0.0], [-0.55, 1.5, 0.0], [0.55, 1.5, 0.0], [0.2, 0.5, 1.15]]:
		var g := Basis(Vector3.UP, (b.h.zahl() - 0.5) * 0.12)
		var m := Vector3(e[0], e[1], e[2])
		var c := HOLZ.darkened(0.18 * b.h.zahl())
		b.h.kiste(1, m, Vector3(0.94, 0.94, 0.94), c, g, ["y-"])
		for s: float in [-1.0, 1.0]:
			for s2: float in [-1.0, 1.0]:
				b.h.kiste(6, m + g * Vector3(0.455 * s, 0, 0.455 * s2), Vector3(0.09, 1.0, 0.09), c.darkened(0.08), g)
				b.h.kiste(6, m + g * Vector3(0, 0.455 * s, 0.455 * s2), Vector3(0.82, 0.09, 0.085), c.darkened(0.08), g)
				b.h.kiste(6, m + g * Vector3(0.455 * s2, 0.455 * s, 0), Vector3(0.085, 0.09, 0.82), c.darkened(0.08), g)
			if b.stufe > 0:                                    # Schrägbrett
				b.h.kiste(6, m + g * Vector3(0, 0, 0.475 * s), Vector3(1.10, 0.09, 0.022), c.darkened(0.03), g * Basis(Vector3.BACK, 0.785))


static func _kies(b: Netz) -> void:
	"""Kieshaufen zwischen Betonblöcken: 2,1 × 2,15 m, Rückwand 1,6 m"""
	var beton := Color(0.64, 0.63, 0.60)
	for i in range(2):
		for k in range(2):
			var v := 0.5 * (k % 2)
			b.h.kiste(3, Vector3(-0.53 + 1.06 * i, 0.40 + 0.80 * k, -0.57), Vector3(1.05, 0.79, 0.36), beton.darkened(0.08 * b.h.zahl() + v * 0.04))
			if b.stufe > 0 and k == 0 or k == 1 and b.stufe > 0:
				for x: float in [-0.26, 0.26]:                    # Noppen
					if k == 1:
						b.h.kiste(3, Vector3(-0.53 + 1.06 * i + x, 1.63, -0.57), Vector3(0.18, 0.08, 0.18), beton)
	for s: float in [-1.0, 1.0]:
		b.h.kiste(3, Vector3(0.90 * s, 0.40, 0.34), Vector3(0.32, 0.79, 1.44), beton.darkened(0.06))
		if b.stufe > 0:
			for z: float in [0.0, 0.68]:
				b.h.kiste(3, Vector3(0.90 * s, 0.83, z), Vector3(0.18, 0.08, 0.18), beton)
	b.haufen(Vector3(0, 0, 0.02), 0.94, 1.22, 1.15, Color(0.64, 0.61, 0.56), 1.0, 0.50, 0.30)


static func _faesser(b: Netz, col: Color) -> void:
	"""fünf im Kreis, eines in der Mitte, 0,6 × 0,9 m wie heute"""
	var a := b.a
	var n := a.seg(18, 12, 9)
	for k in range(6):
		var w := k * TAU / 5.0
		var p := Vector3(cos(w) * 0.55, 0, sin(w) * 0.55) if k < 5 else Vector3.ZERO
		var c := col.darkened(0.2 * b.h.zahl())
		if a.stufe == 0:
			a.dreh("lack", [[0.0, 0.30], [0.88, 0.30], [0.88, 0.30], [0.88, 0.0]], n, Netz.hoch(p), c)
			continue
		a.dreh("lack", [[0.0, 0.295], [0.02, 0.302], [0.04, 0.29], [0.28, 0.285], [0.30, 0.30], [0.33, 0.30], [0.35, 0.285], [0.56, 0.285], [0.58, 0.30], [0.61, 0.30], [0.63, 0.285], [0.86, 0.29],
				[0.88, 0.302], [0.90, 0.295], [0.90, 0.28], [0.87, 0.275], [0.87, 0.275], [0.87, 0.0]], n, Netz.hoch(p), c)
		for e in [[0.16, 0.03], [-0.17, 0.018]]:
			a.dreh("chrom", [[0.87, e[1]], [0.89, e[1]], [0.89, e[1]], [0.89, 0.0]], 10, Netz.hoch(p + Vector3(cos(w + 1.0) * e[0], 0, sin(w + 1.0) * e[0])), STAHL)


static func _mauer(b: Netz, l: float, ho: float, dick: float, loch: Array) -> void:
	"""Mauer aus Backsteinen auf einer Betonkante, oben im Verband abgetreppt (Rohbau). loch = [x0, y0, x1, y1] für ein Fenster"""
	var sh := 0.1625
	var n := int(round((ho - 0.10) / sh))
	sh = (ho - 0.10) / n
	b.h.kiste(3, Vector3(0, 0.05, 0), Vector3(l, 0.10, minf(0.5, dick + 0.12)), Color(0.60, 0.59, 0.56))
	for i in range(n):
		var y := 0.10 + sh * (i + 0.5)
		var kurz := maxf(0.0, (i - n + 4) * 0.325) if b.stufe > 0 and ho < 2.0 else maxf(0.0, (i - n + 5) * 0.325)
		var x1 := l / 2.0 - kurz
		var c := ZIEGEL.darkened(0.10 * b.h.zahl()).lerp(Color(0.80, 0.45, 0.28), 0.25 * b.h.zahl())
		var stuecke := [[-l / 2.0, x1]]
		if not loch.is_empty() and y > float(loch[1]) and y < float(loch[3]):
			stuecke = [[-l / 2.0, loch[0]], [loch[2], x1]]
		for s: Array in stuecke:
			if float(s[1]) - float(s[0]) > 0.05:
				var m := (float(s[0]) + float(s[1])) / 2.0
				b.steine(Vector3(m, y, 0), Vector3(float(s[1]) - float(s[0]), sh - 0.002, dick), Vector2(0.325, dick), m / 0.325 + (0.5 if i % 2 == 0 else 0.0), c)
	if not loch.is_empty():                                   # Sturz und Brüstung aus Beton
		b.h.kiste(3, Vector3((float(loch[0]) + float(loch[2])) / 2.0, float(loch[3]) + sh * 0.5, 0), Vector3(float(loch[2]) - float(loch[0]) + 0.5, sh, dick + 0.01), Color(0.66, 0.65, 0.62))
		b.h.kiste(3, Vector3((float(loch[0]) + float(loch[2])) / 2.0, float(loch[1]) - 0.03, 0.02), Vector3(float(loch[2]) - float(loch[0]) + 0.1, 0.06, dick + 0.06), Color(0.66, 0.65, 0.62))


static func _rohre(b: Netz) -> void:
	"""fünf Betonrohre, 5 m lang in x, drei unten und zwei oben: zusammen 0,7 m hoch wie das Rohr von heute, 1,13 m tief"""
	var a := b.a
	var r := 0.1875
	var n := a.seg(26, 18, 10)
	var beton := Color(0.62, 0.62, 0.61)
	for i in range(5):
		var p := Vector3(0, r, -0.378 + 0.378 * i) if i < 3 else Vector3(0.10 * (i - 3) - 0.05, r + 0.325, -0.189 + 0.378 * (i - 3))
		var t := Transform3D(Basis(), p)
		var c := beton.darkened(0.10 * b.h.zahl())
		var l := 2.44
		a.dreh("matt", [[-l, 0.140], [-l, 0.160], [-l, 0.160], [-l + 0.10, 0.160], [-l + 0.10, 0.160], [-l + 0.12, 0.176], [l - 0.34, 0.176], [l - 0.30, r], [l - 0.30, r], [l, r], [l, r], [l, 0.148]], n, t, c)
		a.dreh("matt", [[l, 0.148], [l - 0.15, 0.140], [-l, 0.140]] if a.stufe > 0 else [[l - 0.01, 0.148], [l - 0.01, 0.0]], n, t, c.darkened(0.45 if a.stufe > 0 else 0.75))
		if a.stufe == 0:
			a.dreh("matt", [[-l + 0.01, 0.0], [-l + 0.01, 0.140]], n, t, c.darkened(0.75))
	for x: float in [-1.6, 1.6]:                                # Keile
		for s: float in [-1.0, 1.0]:
			b.h.kiste(6, Vector3(x, 0.05, s * 0.60), Vector3(0.10, 0.10, 0.12), HOLZ.darkened(0.2))


# ---- Absperrung -----------------------------------------------------------------------------------------------------------
static func _bauzaun(b: Netz, l: float, ho: float) -> void:
	"""Gitterfelder um 3,4 m in Betonfüssen, längs x; gleich lang und gleich hoch wie der heutige Zaun"""
	var n := maxi(1, int(round(l / 3.4)))
	var f := l / n
	var grau := Color(0.70, 0.72, 0.74)
	for i in range(n + 1):
		var x := -l / 2.0 + f * i
		b.a.polster("matt", Vector3(x, 0.07, 0), Vector3(0.24, 0.14, 0.70), 0.03, Color(0.50, 0.50, 0.49))
		if b.stufe > 0:
			for y: float in [0.5, 1.5]:
				b.h.kiste(0, Vector3(x, y, 0), Vector3(0.16, 0.05, 0.06), DUNKEL)
	for i in range(n):
		var x0 := -l / 2.0 + f * i + 0.05
		var x1 := x0 + f - 0.10
		for x: float in [x0, x1]:
			b.rohr(Vector3(x, 0.06, 0), Vector3(x, ho, 0), 0.021, grau)
		for y: float in [0.16, ho - 0.02]:
			b.rohr(Vector3(x0, y, 0), Vector3(x1, y, 0), 0.019, grau)
		if b.stufe > 0:
			for k in range(3):                               # Sicken im Gitter
				b.stab(Vector3(x0, 0.55 + 0.45 * k, 0), Vector3(x1, 0.55 + 0.45 * k, 0), 0.014, grau)
		b.tuch(Vector3(x0, 0.16, 0), Vector3(x1, 0.16, 0), Vector3(x1, ho - 0.02, 0), Vector3(x0, ho - 0.02, 0), Color(grau.r, grau.g, grau.b, 0.85), Vector2(0.05, 0.10), 1)


static func _absperrung(b: Netz, l: float) -> void:
	"""rot-weisse Schranke auf zwei Füssen mit zwei Warnlampen (aus), 1,05 m hoch"""
	var a := b.a
	for s: float in [-1.0, 1.0]:
		var x := s * (l / 2.0 - 0.18)
		a.polster("gummi", Vector3(x, 0.05, 0), Vector3(0.22, 0.10, 0.72), 0.03, DUNKEL)
		a.kiste("matt", Vector3(x, 0.55, 0), Vector3(0.05, 0.94, 0.05), WEISS.darkened(0.15))
		a.dreh("matt", [[1.02, 0.0], [1.02, 0.05], [1.02, 0.05], [1.06, 0.05]], a.seg(14, 10, 6), Netz.hoch(Vector3(x, 0, 0)), DUNKEL)
		a.dreh("glanz", [[-0.035, 0.0], [-0.03, 0.06], [-0.015, 0.085], [0.015, 0.085], [0.03, 0.06], [0.035, 0.0]], a.seg(18, 12, 8), Transform3D(Basis(Vector3.UP, PI / 2.0), Vector3(x, 1.13, 0)), Color(0.92, 0.55, 0.06))
	for y: float in [0.45, 0.88]:
		var hb := 0.10 if y > 0.6 else 0.06
		var n := maxi(3, int(round(l / 0.25)))
		var f := l / n
		for i in range(n):
			var c := ROT if i % 2 == 0 else WEISS
			var x0 := -l / 2.0 + f * i
			var schr := 0.07
			for s: float in [-1.0, 1.0]:
				var p := [Vector3(maxf(-l / 2.0, x0 - schr), y - hb, 0.028 * s), Vector3(x0 + f - (schr if i < n - 1 else 0.0), y - hb, 0.028 * s), Vector3(minf(l / 2.0, x0 + f + schr), y + hb, 0.028 * s), Vector3(x0 + (schr if i > 0 else 0.0), y + hb, 0.028 * s)]
				a.viereck("matt", p[0], p[1], p[2], p[3], Vector3(0, 0, s), c)
		a.kiste("matt", Vector3(0, y, 0), Vector3(l, hb * 2.0, 0.052), WEISS)


static func _kegel(b: Netz, p: Vector3) -> void:
	var a := b.a
	var n := a.seg(22, 14, 8)
	a.polster("gummi", p + Vector3(0, 0.02, 0), Vector3(0.36, 0.04, 0.36), 0.018, DUNKEL)
	var r := func(y: float) -> float: return lerpf(0.135, 0.028, (y - 0.04) / 0.66)
	var c := [Color(0.92, 0.30, 0.06), WEISS, Color(0.92, 0.30, 0.06), WEISS, Color(0.92, 0.30, 0.06)]
	var hh := [0.04, 0.22, 0.34, 0.46, 0.56, 0.70]
	for i in range(5):
		a.dreh("matt", [[hh[i], r.call(hh[i])], [hh[i + 1], r.call(hh[i + 1])]], n, Netz.hoch(p), c[i])
	a.dreh("matt", [[0.70, 0.028], [0.70, 0.0]], n, Netz.hoch(p), DUNKEL)
