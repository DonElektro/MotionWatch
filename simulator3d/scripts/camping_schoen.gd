extends RefCounted
## Grafik «Campingplatz» (Besitzer 22.12.2026, Codewort 16:08): neues Aussehen für Wohnwagen, Firstzelt, Velo, Tisch, Kühlboxen,
## Grill, Fahne und Wäscheleine der Szene «Camping-Platz». Boden, Gras und Berge: scripts/camping_umgebung.gd.
##
##   - Lage und Grösse bleiben: die alten Teile werden weiter genau gleich gebaut (gleiche Zufallszahlen, Hindernisse,
##     Wärme-Zwillinge auf Ebene 2, Türsensor, Fenster-Material). Hier werden nur die sichtbaren alten Teile ausgeblendet
##     (alt_weg) und ein neues Netz an denselben Knoten gehängt. Das Wärmebild ist unverändert.
##   - Ausgeblendete Teile bleiben auf Ebene 1: licht.gd erkennt das Zelt an seinem PrismMesh, die Fenster am Leucht-Material.
##   - fein(m) = 1 ab «mittel», 0 in Lite / «einfach»: gleiche Formen mit weniger Ecken (weniger Zeichenaufrufe als vorher).
##   - Prüfstand (--quality, Flora.stufe «alt») und MW_CAMPING=alt: alles wie vorher (vergleichbare Bilder).
## Paket 2 (Freigabe 22.12.2026 18:21): Wohnwagen mit Türsensor, Velo, Fahne und Wäscheleine neu in ALLEN Szenen (an()); Zelt, Tisch,
## Kühlboxen, Grill, Boden und Berge nur auf dem Camping-Platz (an_platz()). Die Wohnwagen der Nachbarn (bib_objekte.gd add(),
## szenenplus.gd) kommen aus nachbar(): eigene Länge, Farbe, Streifen und Markise wie bisher; alle Wagen eines 48-m-Felds
## teilen sich die Netze (kein Zeichenaufruf pro Wagen). Der verlassene Wohnwagen (old_caravan) bleibt ein Wrack wie vorher.

const Netz = preload("res://scripts/schoen_netz.gd")
const Flora = preload("res://scripts/flora.gd")
const Quality = preload("res://scripts/quality.gd")

const WEISS := Color(0.9, 0.91, 0.92)
const GRAU := Color(0.62, 0.64, 0.67)
const DUNKEL := Color(0.13, 0.14, 0.16)
const GUMMI := Color(0.07, 0.07, 0.075)
const ALU := Color(0.68, 0.7, 0.72)


static func an_platz(m) -> bool:
	return an(m) and str(m.scene) == "camping"


static func an(m) -> bool:
	return m != null and OS.get_environment("MW_CAMPING") != "alt" and Flora.stufe(m) != "alt"


static func fein(m) -> int:
	return 0 if Quality.lite() or str(m.quality) == "simple" else 1


static var _sh := {}


static func _shader(pfad: String, f: int) -> Shader:
	"""in Lite / «einfach» ohne durchscheinendes Licht (BACKLIGHT kostet in jedem Bildpunkt)"""
	if f > 0:
		return load(pfad)
	if not _sh.has(pfad):
		var out := PackedStringArray()
		for z in (load(pfad) as Shader).code.split("\n"):
			if not z.strip_edges().begins_with("BACKLIGHT"):
				out.append(z)
		_sh[pfad] = Shader.new()
		_sh[pfad].code = "\n".join(out)
	return _sh[pfad]


static func alt_weg(n: Node3D, ab := 0, behalten: Material = null) -> void:
	"""die sichtbaren alten Teile (Kinder ab Nummer «ab») ausblenden; die Wärme-Zwillinge (Ebene 2) bleiben"""
	for i in range(ab, n.get_child_count()):
		var mi := n.get_child(i) as MeshInstance3D
		if mi != null and mi.layers == 1 and (behalten == null or mi.material_override != behalten):
			mi.visible = false


# ---- Wohnwagen ----------------------------------------------------------------------------------------------------------
static func wohnwagen(sc, cv: Node3D) -> void:
	var m = sc.m
	var f := fein(m)
	alt_weg(cv, 0, m.window_mat)
	(m.window_mat as StandardMaterial3D).roughness = 0.08
	var b := Netz.new(f)
	var E := b.seg(6, 2)
	# Aufbau (vorn = -x, dort oben stark gerundet), Fahrgestell
	b.platte("glatt", Netz.rund_eck(-2.8, 0.5, 2.8, 2.58, [0.2, 0.12, 0.2, 0.5], E), -1.15, 1.15, 0.07, WEISS)
	b.kiste("matt", Vector3(0, 0.42, 0), Vector3(5.3, 0.2, 2.0), DUNKEL)
	for s: float in [1.0, -1.0]:                                          # beide Längsseiten
		var t := Transform3D(Basis(Vector3.UP, 0.0 if s > 0.0 else PI), Vector3.ZERO)
		var sx: float = s                                             # x der hinteren Seite ist gespiegelt
		b.platte("glatt", Netz.rund_eck(-2.72, 0.52, 2.72, 0.78, [0.08, 0.08, 0.02, 0.02], b.seg(3, 1)), 1.15, 1.156, 0.0, GRAU, t, true)
		b.platte("glatt", Netz.rund_eck(-2.76, 1.0, 2.76, 1.06, [0.01, 0.01, 0.01, 0.01], 1), 1.15, 1.156, 0.0, Color(0.14, 0.36, 0.62), t, true)
		if f > 0:
			b.platte("glatt", Netz.rund_eck(-2.76, 1.085, 2.76, 1.1, [0.004, 0.004, 0.004, 0.004], 1), 1.15, 1.156, 0.0, Color(0.55, 0.6, 0.66), t, true)
			# Schwung hinten: drei schräge Balken
			for k in range(3):
				var x0 := (2.2 - k * 0.2) * sx
				var pf := PackedVector2Array([Vector2(x0, 1.12), Vector2(x0 + 0.1, 1.12), Vector2(x0 + 0.1 + 0.45 * sx, 1.12 + 0.42), Vector2(x0 + 0.45 * sx, 1.12 + 0.42)])
				if s < 0.0:                                                 # nur auf der Rückseite (vorn steht dort die Tür)
					b.platte("glatt", pf, 1.15, 1.156, 0.0, Color(0.14, 0.36, 0.62) if k == 0 else Color(0.55, 0.6, 0.66), t, true)
		for x in [-0.37, 0.37]:                                       # Tandemachse mit Radkasten
			var bogen := PackedVector2Array()
			for k in range(b.seg(14, 7) + 1):
				var a := PI * k / b.seg(14, 7)
				bogen.append(Vector2(x + cos(a) * 0.4, 0.4 + sin(a) * 0.4))
			b.platte("matt", bogen, 1.15, 1.162, 0.0, DUNKEL, t, true)
			var c := Vector3(x, 0.33, 1.07 * s)
			var ax := Vector3(0, 0, s)
			b.reif("matt", c, ax, 0.25, 0.08, GUMMI)
			b.stab("metall", c - ax * 0.05, c + ax * 0.055, 0.19, ALU, -1.0, b.seg(20, 10))
			b.stab("matt", c, c + ax * 0.065, 0.05, DUNKEL)
			if f > 0:
				for k in range(5):
					var a2 := TAU * k / 5.0
					b.stab("matt", c + Vector3(cos(a2) * 0.125, sin(a2) * 0.125, 0) + ax * 0.04, c + Vector3(cos(a2) * 0.125, sin(a2) * 0.125, 0) + ax * 0.058, 0.032, DUNKEL)
	# Fensterrahmen (die Scheiben sind die alten Teile mit dem Leucht-Material des Türsensors)
	var fr := [[Transform3D(), -1.5, 1.75, 0.86, 0.41], [Transform3D(Basis(Vector3.UP, PI), Vector3.ZERO), 1.5, 1.75, 0.56, 0.36]]
	for w in fr:
		b.platte("glatt", Netz.rund_eck(w[1] - w[3], w[2] - w[4], w[1] + w[3], w[2] + w[4], [0.09, 0.09, 0.09, 0.09], E), 1.15, 1.178, 0.0, DUNKEL, w[0], true)
		if f > 0:                                                       # Fuge, Griffe
			b.kiste("metall", w[0] * Vector3(w[1], w[2] - w[4] + 0.03, 1.188), Vector3(w[3] * 1.5, 0.012, 0.012), ALU)
	b.platte("glatt", Netz.rund_eck(-0.52, 1.36, 0.52, 2.04, [0.09, 0.09, 0.09, 0.09], E), 2.8, 2.822, 0.0, DUNKEL,
			Transform3D(Basis(Vector3.UP, -PI / 2.0), Vector3.ZERO), true)
	# Türrahmen, Vorzeltleuchte, Klappen
	b.platte("matt", Netz.rund_eck(1.56, 0.42, 2.39, 2.39, [0.05, 0.05, 0.1, 0.1], E), 1.15, 1.16, 0.0, DUNKEL, Transform3D(), true)
	b.kiste("glatt", Vector3(1.42, 2.1, 1.17), Vector3(0.1, 0.06, 0.05), Color(0.95, 0.94, 0.88))
	if f > 0:
		for kl in [[-2.45, 0.86, 0.22, 0.13], [0.95, 0.88, 0.2, 0.11]]:        # Gasklappe / Serviceklappe
			b.platte("matt", Netz.rund_eck(kl[0] - kl[2], kl[1] - kl[3], kl[0] + kl[2], kl[1] + kl[3], [0.03, 0.03, 0.03, 0.03], 3), 1.15, 1.158, 0.0, GRAU, Transform3D(), true)
			b.platte("glatt", Netz.rund_eck(kl[0] - kl[2] + 0.012, kl[1] - kl[3] + 0.012, kl[0] + kl[2] - 0.012, kl[1] + kl[3] - 0.012, [0.025, 0.025, 0.025, 0.025], 3), 1.15, 1.162, 0.0, WEISS, Transform3D(), true)
		b.rohr("matt", [Vector3(2.5, 1.2, 1.15), Vector3(2.5, 1.22, 1.21), Vector3(2.5, 1.58, 1.21), Vector3(2.5, 1.6, 1.15)], 0.014, DUNKEL, 6)
	# Dach: Hauben, Reling
	b.platte("glatt", Netz.rund_eck(0.3, 2.56, 0.9, 2.72, [0.01, 0.01, 0.06, 0.06], b.seg(4, 1)), -0.28, 0.28, 0.03, Color(0.8, 0.82, 0.84))
	b.platte("glatt", Netz.rund_eck(-1.45, 2.56, -1.0, 2.67, [0.01, 0.01, 0.05, 0.05], b.seg(4, 1)), -0.22, 0.22, 0.03, Color(0.8, 0.82, 0.84))
	# Heck: Leuchten, Nummernschild, Griffe
	for s2: float in [-1.0, 1.0]:
		b.kiste("glatt", Vector3(2.805, 0.95, 0.92 * s2), Vector3(0.03, 0.34, 0.13), Color(0.62, 0.05, 0.04))
		b.kiste("glatt", Vector3(2.808, 0.86, 0.92 * s2), Vector3(0.03, 0.08, 0.11), Color(0.85, 0.45, 0.08))
		if f > 0:
			b.rohr("metall", [Vector3(2.79, 1.25, 0.95 * s2), Vector3(2.85, 1.25, 0.95 * s2), Vector3(2.85, 1.25, 0.6 * s2), Vector3(2.79, 1.25, 0.6 * s2)], 0.013, ALU, 6)
			for x3 in [-2.55, 2.55]:                                      # Stützen
				b.stab("metall", Vector3(x3, 0.4, 0.85 * s2), Vector3(x3 + (0.12 if x3 > 0 else -0.12), 0.03, 0.92 * s2), 0.02, GRAU)
				b.kiste("matt", Vector3(x3 + (0.12 if x3 > 0 else -0.12), 0.02, 0.92 * s2), Vector3(0.16, 0.03, 0.16), DUNKEL)
	b.kiste("glatt", Vector3(2.805, 0.68, 0), Vector3(0.02, 0.12, 0.5), Color(0.9, 0.9, 0.88))
	# Deichsel, Stützrad, Gasflasche
	for s3: float in [-1.0, 1.0]:
		b.stab("metall", Vector3(-2.7, 0.44, 0.55 * s3), Vector3(-4.05, 0.44, 0.03 * s3), 0.04, GRAU)
	b.stab("matt", Vector3(-3.95, 0.46, 0), Vector3(-4.2, 0.5, 0), 0.05, DUNKEL)
	b.stab("metall", Vector3(-3.75, 0.2, 0.16), Vector3(-3.75, 0.85, 0.16), 0.024, ALU)
	b.stab("matt", Vector3(-3.75, 0.1, 0.12), Vector3(-3.75, 0.1, 0.2), 0.1, GUMMI, -1.0, b.seg(14, 8))
	b.kiste("matt", Vector3(-3.2, 0.48, 0), Vector3(0.62, 0.03, 0.5), DUNKEL)
	b.stab("glatt", Vector3(-3.3, 0.5, 0), Vector3(-3.3, 0.86, 0), 0.15, Color(0.6, 0.14, 0.1), -1.0, b.seg(18, 9))
	b.schale("glatt", Vector3(-3.3, 0.86, 0), 0.15, 0.07, 0.0, 1.0, Color(0.6, 0.14, 0.1))
	b.stab("metall", Vector3(-3.3, 0.92, 0), Vector3(-3.3, 0.98, 0), 0.03, ALU)
	# Trittstufe
	b.kiste("metall", Vector3(1.97, 0.24, 1.4), Vector3(0.7, 0.04, 0.4), ALU)
	for x4 in [1.66, 2.28]:
		for z4 in [1.24, 1.56]:
			b.stab("matt", Vector3(x4, 0.0, z4), Vector3(x4, 0.23, z4), 0.015, DUNKEL, -1.0, 5)
	_markise(b)
	b.fertig(cv, "wohnwagen_schoen")
	_tuer(m, f)


static func _markise(b) -> void:
	"""Kassette, Tuch mit Streifen (fällt nach aussen leicht ab, hängt etwas durch), Volant, zwei Stützen"""
	b.platte("glatt", Netz.rund_eck(-0.36, 2.4, 2.36, 2.53, [0.05, 0.05, 0.05, 0.05], b.seg(4, 1)), 1.14, 1.26, 0.0, WEISS)
	var x0 := -0.3
	var n := 13
	var k: int = b.seg(6, 1)
	for i in range(n):
		var col := Color(0.8, 0.42, 0.14) if i % 2 == 0 else Color(0.9, 0.87, 0.78)
		var xa := x0 + 2.6 * i / n
		var xb := x0 + 2.6 * (i + 1) / n
		for j in range(k):
			var fa := float(j) / k
			var fb := float(j + 1) / k
			var ya := 2.45 - 0.2 * fa - 0.05 * sin(PI * fa) * (0.0 if k == 1 else 1.0)
			var yb := 2.45 - 0.2 * fb - 0.05 * sin(PI * fb) * (0.0 if k == 1 else 1.0)
			var za := 1.25 + 1.3 * fa
			var zb := 1.25 + 1.3 * fb
			var nn := Vector3(0, zb - za, ya - yb).normalized()
			b.viereck("matt", Vector3(xa, ya, za), Vector3(xb, ya, za), Vector3(xb, yb, zb), Vector3(xa, yb, zb), nn, col)
			b.viereck("matt", Vector3(xa, ya - 0.012, za), Vector3(xb, ya - 0.012, za), Vector3(xb, yb - 0.012, zb), Vector3(xa, yb - 0.012, zb), -nn, col.darkened(0.12))
		for s: float in [1.0, -1.0]:                                          # Volant mit runden Zipfeln
			var z := 2.55 + 0.004 * s
			var xm := (xa + xb) * 0.5
			b.viereck("matt", Vector3(xa, 2.26, z), Vector3(xb, 2.26, z), Vector3(xb, 2.14, z), Vector3(xa, 2.14, z), Vector3(0, 0, s), col)
			b.dreieck("matt", Vector3(xa, 2.14, z), Vector3(xb, 2.14, z), Vector3(xm, 2.09, z), Vector3(0, 0, s), Vector3(0, 0, s), Vector3(0, 0, s), col)
	b.stab("metall", Vector3(-0.32, 2.25, 2.54), Vector3(2.32, 2.25, 2.54), 0.022, ALU)
	for x in [-0.25, 2.25]:
		b.stab("metall", Vector3(x, 0.0, 2.5), Vector3(x, 2.24, 2.5), 0.02, ALU)
		b.stab("matt", Vector3(x, 0.0, 2.5), Vector3(x, 0.03, 2.5), 0.05, DUNKEL)
		b.stab("metall", Vector3(x, 2.42, 1.24), Vector3(x, 2.24, 2.5), 0.014, ALU)


static func _tuer(m, f: int) -> void:
	"""die Tür des Türsensors (dreht sich mit m.door_node)"""
	alt_weg(m.door_node)
	var b := Netz.new(f)
	var E := b.seg(5, 1)
	b.platte("glatt", Netz.rund_eck(0.005, 0.0, 0.745, 1.9, [0.04, 0.04, 0.09, 0.09], E), -0.02, 0.03, 0.0, WEISS)
	b.platte("glatt", Netz.rund_eck(0.15, 1.05, 0.6, 1.72, [0.07, 0.07, 0.07, 0.07], E), 0.03, 0.036, 0.0, Color(0.1, 0.12, 0.15), Transform3D(), true)
	b.kiste("matt", Vector3(0.65, 0.92, 0.045), Vector3(0.05, 0.16, 0.03), DUNKEL)
	if f > 0:
		b.platte("matt", Netz.rund_eck(0.08, 0.1, 0.67, 0.82, [0.04, 0.04, 0.04, 0.04], E), 0.03, 0.033, 0.0, GRAU, Transform3D(), true)
		b.platte("glatt", Netz.rund_eck(0.09, 0.11, 0.66, 0.81, [0.035, 0.035, 0.035, 0.035], E), 0.03, 0.035, 0.0, WEISS, Transform3D(), true)
	b.fertig(m.door_node, "tuer_schoen")


static func nachbar(q: Dictionary, f: int) -> Netz:
	"""der Wohnwagen eines Nachbarn, Masse wie bib_objekte.gd _k_caravan: Länge len, Farbe col, Streifen stripe, Markise awning /
	awning_col. Die Fenster mit Licht liefert die Bibliothek; «glas» = eigene dunkle Scheiben"""
	var L := float(q.get("len", 5.6))
	var h := L / 2.0
	var weiss := Color(str(q.get("col", "e4e6e8")))
	var str_ := Color(str(q.get("stripe", "2a6fb0")))
	var tx := L * 0.28                                               # Mitte der Tür
	var b := Netz.new(f)
	var E := b.seg(5, 2)
	b.platte("glatt", Netz.rund_eck(-h, 0.5, h, 2.58, [0.2, 0.12, 0.2, 0.5], E), -1.15, 1.15, 0.07, weiss)
	b.kiste("matt", Vector3(0, 0.42, 0), Vector3(L - 0.3, 0.2, 2.0), DUNKEL)
	for s: float in [1.0, -1.0]:
		var t := Transform3D(Basis(Vector3.UP, 0.0 if s > 0.0 else PI), Vector3.ZERO)
		b.platte("glatt", Netz.rund_eck(-h + 0.08, 0.52, h - 0.08, 0.78, [0.06, 0.06, 0.02, 0.02], b.seg(3, 1)), 1.15, 1.156, 0.0, GRAU, t, true)
		b.platte("glatt", Netz.rund_eck(-h + 0.04, 0.98, h - 0.04, 1.06, [0.01, 0.01, 0.01, 0.01], 1), 1.15, 1.156, 0.0, str_, t, true)
		var bogen := PackedVector2Array()
		var nb := b.seg(12, 6)
		for k in range(nb + 1):
			bogen.append(Vector2(cos(PI * k / nb) * 0.42, 0.4 + sin(PI * k / nb) * 0.42))
		b.platte("matt", bogen, 1.15, 1.162, 0.0, DUNKEL, t, true)
		var c := Vector3(0, 0.33, 1.07 * s)
		if f > 0:
			b.reif("matt", c, Vector3(0, 0, s), 0.25, 0.08, GUMMI)
		else:
			b.stab("matt", c - Vector3(0, 0, 0.09 * s), c + Vector3(0, 0, 0.09 * s), 0.33, GUMMI, -1.0, 10)
		b.stab("metall", c, c + Vector3(0, 0, 0.1 * s), 0.19, ALU, -1.0, b.seg(16, 8))
		b.stab("metall", Vector3(-h + 0.1, 0.44, 0.5 * s), Vector3(-h - 1.35, 0.44, 0.03 * s), 0.04, GRAU, -1.0, b.seg(8, 4))   # Deichsel
		b.kiste("glatt", Vector3(h + 0.005, 0.93, 0.92 * s), Vector3(0.03, 0.4, 0.13), Color(0.62, 0.05, 0.04))
	# Fensterrahmen vorn, hinten, Bug (Lage der Scheiben: _k_caravan)
	var fr := [[Transform3D(), -L * 0.27, 1.75, 0.86, 0.41], [Transform3D(Basis(Vector3.UP, PI), Vector3.ZERO), L * 0.1, 1.75, 0.56, 0.36],
			[Transform3D(Basis(Vector3.UP, -PI / 2.0), Vector3(-h + 1.15, 0, 0)), 0.0, 1.7, 0.52, 0.34]]
	for w in fr:
		b.platte("glatt", Netz.rund_eck(w[1] - w[3], w[2] - w[4], w[1] + w[3], w[2] + w[4], [0.08, 0.08, 0.08, 0.08], E), 1.15, 1.174, 0.0, DUNKEL, w[0], true)
		if q.get("glas", false):
			b.platte("glatt", Netz.rund_eck(w[1] - w[3] + 0.05, w[2] - w[4] + 0.05, w[1] + w[3] - 0.05, w[2] + w[4] - 0.05, [0.05, 0.05, 0.05, 0.05], E),
					1.15, 1.18, 0.0, Color(0.25, 0.3, 0.38), w[0], true)
	# Tür
	b.platte("matt", Netz.rund_eck(tx - 0.41, 0.42, tx + 0.41, 2.38, [0.04, 0.04, 0.08, 0.08], b.seg(4, 1)), 1.15, 1.16, 0.0, DUNKEL, Transform3D(), true)
	b.platte("glatt", Netz.rund_eck(tx - 0.375, 0.45, tx + 0.375, 2.35, [0.03, 0.03, 0.07, 0.07], b.seg(4, 1)), 1.15, 1.195, 0.0, weiss.darkened(0.04), Transform3D(), true)
	b.platte("glatt", Netz.rund_eck(tx - 0.22, 1.5, tx + 0.22, 2.15, [0.06, 0.06, 0.06, 0.06], b.seg(4, 1)), 1.15, 1.2, 0.0, Color(0.1, 0.12, 0.15), Transform3D(), true)
	b.kiste("metall", Vector3(tx, 0.24, 1.4), Vector3(0.65, 0.04, 0.36), ALU)
	for s4: float in [-0.29, 0.29]:                                      # Füsse der Trittstufe
		b.kiste("matt", Vector3(tx + s4, 0.11, 1.4), Vector3(0.03, 0.22, 0.3), DUNKEL)
	# Dachhaube, Gasflasche, Stützrad
	b.platte("glatt", Netz.rund_eck(0.2, 2.56, 0.75, 2.7, [0.01, 0.01, 0.05, 0.05], b.seg(3, 1)), -0.26, 0.26, 0.0, Color(0.78, 0.8, 0.82))
	b.kiste("matt", Vector3(-h - 0.6, 0.475, 0), Vector3(0.4, 0.03, 0.6), DUNKEL)                          # Platte auf der Deichsel
	b.stab("glatt", Vector3(-h - 0.6, 0.49, 0), Vector3(-h - 0.6, 0.93, 0), 0.15, Color(0.6, 0.14, 0.1), -1.0, b.seg(14, 7))
	b.stab("metall", Vector3(-h - 1.1, 0.03, 0.14), Vector3(-h - 1.1, 0.8, 0.14), 0.03, ALU, -1.0, b.seg(8, 4))
	if bool(q.get("awning", true)):
		var mx := L * 0.15                                             # Mitte der Markise, 2,6 m breit, 1,6 m tief
		var mc := Color(str(q.get("awning_col", "c86a2a")))
		b.kiste("glatt", Vector3(mx, 2.44, 1.2), Vector3(2.68, 0.1, 0.1), weiss)
		var n := b.seg(9, 5)
		for i in range(n):
			var col := mc if i % 2 == 0 else Color(0.9, 0.87, 0.78)
			var xa := mx - 1.3 + 2.6 * i / n
			var xb := mx - 1.3 + 2.6 * (i + 1) / n
			var nn := Vector3(0, 1.5, 0.2).normalized()
			b.viereck("matt", Vector3(xa, 2.45, 1.22), Vector3(xb, 2.45, 1.22), Vector3(xb, 2.25, 2.72), Vector3(xa, 2.25, 2.72), nn, col)
			b.viereck("matt", Vector3(xa, 2.44, 1.22), Vector3(xb, 2.44, 1.22), Vector3(xb, 2.24, 2.72), Vector3(xa, 2.24, 2.72), -nn, col.darkened(0.12))
			for s2: float in [1.0, -1.0]:
				b.viereck("matt", Vector3(xa, 2.25, 2.72 + 0.004 * s2), Vector3(xb, 2.25, 2.72 + 0.004 * s2), Vector3(xb, 2.11, 2.72 + 0.004 * s2),
						Vector3(xa, 2.11, 2.72 + 0.004 * s2), Vector3(0, 0, s2), col)
		for x in [mx - 1.25, mx + 1.25]:
			b.stab("metall", Vector3(x, 0.0, 2.68), Vector3(x, 2.24, 2.68), 0.02, ALU, -1.0, b.seg(8, 4))
	return b


# ---- Firstzelt ----------------------------------------------------------------------------------------------------------
const ZW := 1.45                       # halbe Breite, Höhe, halbe Länge des Aussenzelts (wie vorher)
const ZH := 1.58
const ZL := 1.2


static func _dach(z: float, v: float, s: float) -> Vector3:
	"""ein Punkt der Dachfläche: z = -1 … 1 längs, v = 0 Boden … 1 First, s = Seite"""
	var mitte := 1.0 - z * z
	var y := lerpf(0.05 + 0.05 * absf(sin(z * PI * 1.5)), ZH - 0.05 * mitte, v)
	var x := ZW * (1.0 - v) - 0.09 * sin(PI * v) * (0.35 + 0.65 * mitte)   # die Bahn hängt etwas durch
	return Vector3(s * maxf(0.0, x), y, z * ZL)


static func _stoff(tn: Node3D, st: SurfaceTool, mat: ShaderMaterial, name_: String) -> void:
	var mi := MeshInstance3D.new()
	mi.name = name_
	mi.mesh = st.commit()
	mi.material_override = mat
	mi.layers = 1
	tn.add_child(mi)


static func _stoff_mat(m, col: Color, f: int) -> ShaderMaterial:
	var mat: ShaderMaterial
	var wf = m.get("wind_fx")
	if wf != null:
		mat = wf.tent_mat(col, ZH)                                    # angemeldet: Wind und Böen
	else:
		mat = ShaderMaterial.new()
		mat.set_shader_parameter("color", col)
		mat.set_shader_parameter("noise_tex", m.noise_tex)
	mat.shader = _shader("res://shaders/zeltstoff.gdshader", f)
	mat.set_shader_parameter("fein", float(f))
	return mat


static func zelt(sc, tn: Node3D) -> void:
	var m = sc.m
	var f := fein(m)
	alt_weg(tn)
	var nz := 12 if f > 0 else 4
	var nv := 8 if f > 0 else 3
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for s: float in [-1.0, 1.0]:
		for i in range(nz):
			for j in range(nv):
				var e := []
				for q in [[i, j], [i + 1, j], [i + 1, j + 1], [i, j + 1]]:
					e.append(Vector2(float(q[0]) / nz, float(q[1]) / nv))
				for k in [0, 1, 2, 0, 2, 3]:
					var uv: Vector2 = e[k]
					var z := uv.x * 2.0 - 1.0
					var h := 0.02
					var dz := _dach(minf(1.0, z + h), uv.y, s) - _dach(maxf(-1.0, z - h), uv.y, s)
					var dv := _dach(z, minf(1.0, uv.y + h), s) - _dach(z, maxf(0.0, uv.y - h), s)
					var n := dz.cross(dv).normalized()
					if n.x * s < 0.0:
						n = -n
					st.set_normal(n)
					st.set_uv(uv)
					st.add_vertex(_dach(z, uv.y, s))
	_stoff(tn, st, _stoff_mat(m, Color(0.88, 0.47, 0.13), f), "zelt_dach")
	# Giebel: hinten geschlossen, vorn mit offenem Eingang (0,5 m halbe Breite, 1,2 m hoch), etwas eingerückt
	st = SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var wand := func(p: Array, z: float, nn: Vector3) -> void:
		for q in p:
			st.set_normal(nn)
			st.set_uv(Vector2(0.5 + q.x / 2.9, q.y / ZH))
			st.add_vertex(Vector3(q.x, q.y, z))
	var kante := func(v: float, s4: float, z: float) -> Vector2:       # der Rand liegt genau auf der Dachfläche (sonst klafft ein Spalt)
		var g := (z / ZL + 1.0) * 0.5 * nz
		var i0 := mini(int(g), nz - 1)
		var q: Vector3 = _dach(2.0 * i0 / nz - 1.0, v, s4).lerp(_dach(2.0 * (i0 + 1) / nz - 1.0, v, s4), g - i0)
		return Vector2(q.x, q.y)
	var zg := ZL - 0.07
	for s2: float in [-1.0, 1.0]:
		var a := Vector2(1.43 * s2, 0.02)
		var b2 := Vector2(0.5 * s2, 0.02)
		var c := Vector2(0, 1.2)
		var mitte := Vector2(0, 0.02)
		wand.call([mitte, a, kante.call(0.0, s2, -zg)], -zg, Vector3(0, 0, -1))
		wand.call([a, b2, c], zg, Vector3(0, 0, 1))
		wand.call([a, c, kante.call(0.0, s2, zg)], zg, Vector3(0, 0, 1))
		for j in range(nv):
			var v0 := float(j) / nv
			var v1 := float(j + 1) / nv
			wand.call([mitte, kante.call(v0, s2, -zg), kante.call(v1, s2, -zg)], -zg, Vector3(0, 0, -1))
			wand.call([c, kante.call(v0, s2, zg), kante.call(v1, s2, zg)], zg, Vector3(0, 0, 1))
	var im := _stoff_mat(m, Color(0.86, 0.66, 0.4), f)
	im.set_shader_parameter("bahnen", 2.0)
	_stoff(tn, st, im, "zelt_giebel")
	# Boden, Schlafsack, Stangen, Leinen, Heringe, aufgerollte Türbahnen
	var b := Netz.new(f)
	b.kiste("matt", Vector3(0, 0.015, 0), Vector3(2.6, 0.02, 2.24), Color(0.2, 0.23, 0.25))
	b.platte("matt", Netz.rund_eck(-0.95, 0.03, -0.3, 0.2, [0.05, 0.05, 0.08, 0.08], b.seg(4, 1)), -0.9, 0.85, 0.05, Color(0.13, 0.24, 0.38))
	b.platte("matt", Netz.rund_eck(-0.88, 0.16, -0.38, 0.28, [0.05, 0.05, 0.05, 0.05], b.seg(4, 1)), -0.88, -0.58, 0.04, Color(0.75, 0.73, 0.66))
	for s3: float in [-1.0, 1.0]:
		var bahn := Color(0.84, 0.64, 0.38)
		b.stab("matt", Vector3(0.52 * s3, 0.05, ZL - 0.05), Vector3(0.05 * s3, 1.2, ZL - 0.05), 0.05, bahn, 0.03, b.seg(9, 5))
		b.stab("matt", Vector3(0.36 * s3, 0.46, ZL - 0.05), Vector3(0.33 * s3, 0.52, ZL - 0.05), 0.055, DUNKEL, -1.0, b.seg(9, 5))
		b.stab("metall", Vector3(0, 0, (ZL + 0.02) * s3), Vector3(0, ZH + 0.1, (ZL + 0.02) * s3), 0.016, ALU)
		var hering := Vector3(0, 0.02, 2.35 * s3)                       # Leine zum Hering
		b.stab("matt", Vector3(0, ZH + 0.05, (ZL + 0.02) * s3), hering, 0.006, Color(0.85, 0.84, 0.76), -1.0, 4, false)
		b.stab("metall", hering + Vector3(0, -0.04, 0.02 * s3), hering + Vector3(0, 0.07, 0.05 * s3), 0.008, ALU, -1.0, 4)
		var zs: Array = [-0.95, 0.0, 0.95] if f > 0 else []
		for z: float in zs:
			var auge := _dach(z / ZL, 0.3, s3)
			var pf := Vector3(1.8 * s3, 0.02, z)
			b.stab("matt", auge, pf, 0.005, Color(0.85, 0.84, 0.76), -1.0, 4, false)
			b.stab("metall", pf + Vector3(0.02 * s3, -0.04, 0), pf + Vector3(0.05 * s3, 0.07, 0), 0.008, ALU, -1.0, 4)
	b.fertig(tn, "zelt_kleinzeug")


# ---- Velo ------------------------------------------------------------------------------------------------------------------
static func velo(sc, bk: Node3D, rahmen: Color) -> void:
	"""Trekkingvelo: Räder an denselben Stellen (z = ±0,55, r = 0,34), vorn = -z, Lenker 0,9 m hoch"""
	var f := fein(sc.m)
	alt_weg(bk)
	var b := Netz.new(f)
	var X := Vector3.RIGHT
	for z: float in [-0.55, 0.55]:
		var c := Vector3(0, 0.34, z)
		b.reif("matt", c, X, 0.32, 0.02, GUMMI)
		b.reif("metall", c, X, 0.294, 0.009, ALU, 1.4)
		b.stab("metall", c - X * 0.045, c + X * 0.045, 0.02, ALU)
		for k in range(b.seg(18, 8)):
			var a := TAU * k / b.seg(18, 8)
			var seite := 0.03 if k % 2 == 0 else -0.03
			b.stab("metall", c + Vector3(seite, 0, 0), c + Vector3(0, cos(a) * 0.29, sin(a) * 0.29), 0.0022, ALU, -1.0, 3, false)
		if f > 0:                                                        # Schutzblech
			var pk := []
			for k in range(10):
				var a3 := lerpf(-0.35, 1.9, k / 9.0)                          # beide Bleche reichen nach hinten (+z)
				pk.append(c + Vector3(0, cos(a3) * 0.362, sin(a3) * 0.362))
			for k in range(9):
				var p0: Vector3 = pk[k]
				var p1: Vector3 = pk[k + 1]
				var no: Vector3 = ((p0 + p1) * 0.5 - c).normalized()
				b.viereck("glatt", p0 - X * 0.026, p0 + X * 0.026, p1 + X * 0.026, p1 - X * 0.026, no, DUNKEL)
				b.viereck("glatt", p0 - X * 0.026, p0 + X * 0.026, p1 + X * 0.026, p1 - X * 0.026, -no, DUNKEL)
	var tret := Vector3(0, 0.3, 0.1)
	var sattel := Vector3(0, 0.72, 0.23)
	var steuer_u := Vector3(0, 0.72, -0.395)                             # über dem Vorderrad (Reifen bis 0,34 m um die Achse)
	var steuer_o := Vector3(0, 0.82, -0.37)
	b.stab("glatt", tret, sattel, 0.017, rahmen)
	b.stab("glatt", sattel + Vector3(0, -0.02, 0), steuer_o + Vector3(0, -0.03, 0), 0.016, rahmen)
	b.stab("glatt", tret, steuer_u + Vector3(0, 0.02, 0), 0.02, rahmen)
	b.stab("glatt", steuer_u, steuer_o, 0.021, rahmen)
	for s: float in [-1.0, 1.0]:
		b.stab("glatt", steuer_u + X * 0.035 * s, Vector3(0.05 * s, 0.34, -0.55), 0.012, rahmen)
		b.stab("glatt", sattel + X * 0.012 * s, Vector3(0.05 * s, 0.34, 0.55), 0.008, rahmen)
		b.stab("glatt", tret + X * 0.03 * s, Vector3(0.05 * s, 0.34, 0.55), 0.01, rahmen)
		b.stab("metall", tret + X * 0.07 * s, tret + Vector3(0.07 * s, -0.16 * s, 0.04), 0.01, ALU)      # Kurbel, Pedal
		b.kiste("matt", tret + Vector3(0.12 * s, -0.16 * s, 0.04), Vector3(0.09, 0.02, 0.07), DUNKEL)
		b.stab("metall", Vector3(0, 0.88, -0.36), Vector3(0.18 * s, 0.9, -0.36), 0.012, ALU)
		b.stab("matt", Vector3(0.17 * s, 0.9, -0.36), Vector3(0.28 * s, 0.89, -0.32), 0.017, DUNKEL)
	b.stab("metall", steuer_o, Vector3(0, 0.88, -0.36), 0.014, ALU)
	b.stab("metall", sattel, Vector3(0, 0.83, 0.262), 0.013, ALU)
	b.platte("matt", Netz.rund_eck(-0.13, 0.0, 0.13, 0.05, [0.02, 0.02, 0.025, 0.02], b.seg(3, 1)), -0.07, 0.07, 0.02, DUNKEL,
			Transform3D(Basis(Vector3.UP, -PI / 2.0), Vector3(0, 0.83, 0.28)))
	b.stab("metall", tret - X * 0.05, tret + X * 0.05, 0.022, ALU)
	b.reif("metall", tret + X * 0.045, X, 0.085, 0.007, DUNKEL)
	for y in [0.085, -0.085]:                                            # Kette
		b.stab("matt", tret + Vector3(0.045, y, 0), Vector3(0.045, 0.34 + y * 0.4, 0.55), 0.005, DUNKEL, -1.0, 4, false)
	b.stab("metall", Vector3(-0.04, 0.3, 0.2), Vector3(-0.16, 0.02, 0.26), 0.009, ALU)                      # Ständer
	b.stab("metall", Vector3(0, 0.79, -0.38), Vector3(0, 0.8, -0.52), 0.008, ALU, -1.0, 5)                  # Lampe am Halter, vorn der Reflektor (simreal.gd)
	b.kiste("glatt", Vector3(0, 0.8, -0.532), Vector3(0.075, 0.06, 0.05), Color(0.85, 0.86, 0.84))
	if f > 0:                                                             # Gepäckträger
		for s2: float in [-1.0, 1.0]:
			b.rohr("metall", [Vector3(0.05 * s2, 0.34, 0.56), Vector3(0.06 * s2, 0.73, 0.62), Vector3(0.06 * s2, 0.73, 0.28)], 0.006, DUNKEL, 5)
		for k in range(3):
			b.stab("metall", Vector3(-0.06, 0.73, 0.3 + k * 0.15), Vector3(0.06, 0.73, 0.3 + k * 0.15), 0.005, DUNKEL, -1.0, 4)
	b.fertig(bk, "velo_schoen")


# ---- Tisch, Kühlboxen, Grill --------------------------------------------------------------------------------------------------
static func tisch(sc, tbl: Node3D, p: Vector3) -> void:
	"""Roll-Tisch aus Alu, 1,2 × 0,8 m, 0,745 m hoch (wie vorher)"""
	alt_weg(tbl)
	var f := fein(sc.m)
	var b := Netz.new(f)
	var h := 0.745
	var n := b.seg(10, 1)
	for i in range(n):
		var z := -0.4 + 0.8 * (i + 0.5) / n
		b.kiste("metall", p + Vector3(0, h - 0.012, z), Vector3(1.2, 0.024, 0.8 / n - (0.008 if n > 1 else 0.0)), Color(0.74, 0.75, 0.76) if i % 2 == 0 else Color(0.7, 0.71, 0.72))
	for s: float in [-1.0, 1.0]:
		b.kiste("matt", p + Vector3(0.6 * s, h - 0.015, 0), Vector3(0.03, 0.035, 0.82), DUNKEL)
		b.stab("metall", p + Vector3(-0.5, h - 0.04, 0.33 * s), p + Vector3(0.5, h - 0.04, 0.33 * s), 0.012, ALU)
		for x in [-0.5, 0.5]:
			b.stab("metall", p + Vector3(x, h - 0.03, 0.3 * s), p + Vector3(x, 0.0, 0.33 * s), 0.014, ALU)
			b.stab("matt", p + Vector3(x, 0.0, 0.33 * s), p + Vector3(x, 0.04, 0.33 * s), 0.02, DUNKEL)
		if f > 0:
			b.stab("metall", p + Vector3(-0.5, 0.12, 0.32 * s), p + Vector3(0.5, h - 0.06, 0.3 * s), 0.008, ALU, -1.0, 5)
			b.stab("metall", p + Vector3(0.5, 0.12, 0.32 * s), p + Vector3(-0.5, h - 0.06, 0.3 * s), 0.008, ALU, -1.0, 5)
	b.fertig(tbl, "tisch_schoen")


static func kuehlbox(sc, cbx: Node3D, p: Vector3) -> void:
	"""0,45 m Würfel wie vorher: blaue Wanne, weisser Deckel, Bügel"""
	var f := fein(sc.m)
	var b := Netz.new(f)
	var E := b.seg(4, 1)
	var ort := Vector3(p.x, 0.23, p.z)
	p = p - Vector3(p.x, 0.23, p.z)                               # Netz um die Mitte: der Knoten steht genau wie die alte Box
	var t := Transform3D(Basis(), p)                              # (gameplus.gd «Kühlbox stehlen» trägt alles an diesem Ort weg)
	b.platte("glatt", Netz.rund_eck(-0.215, 0.005, 0.215, 0.35, [0.04, 0.04, 0.01, 0.01], E), -0.205, 0.205, 0.03, Color(0.12, 0.27, 0.52), t)
	b.platte("glatt", Netz.rund_eck(-0.225, 0.345, 0.225, 0.45, [0.01, 0.01, 0.04, 0.04], E), -0.215, 0.215, 0.03, Color(0.88, 0.89, 0.9), t)
	b.kiste("matt", p + Vector3(0, 0.33, 0.21), Vector3(0.08, 0.09, 0.02), Color(0.8, 0.81, 0.82))
	if f > 0:
		for s: float in [-1.0, 1.0]:
			b.stab("matt", p + Vector3(0.215 * s, 0.31, 0), p + Vector3(0.235 * s, 0.31, 0), 0.025, Color(0.8, 0.81, 0.82))
		b.rohr("matt", [p + Vector3(-0.232, 0.31, 0), p + Vector3(-0.232, 0.3, -0.23), p + Vector3(0.232, 0.3, -0.23), p + Vector3(0.232, 0.31, 0)], 0.01, Color(0.85, 0.86, 0.87), 6)
		b.platte("glatt", Netz.rund_eck(-0.13, 0.12, 0.13, 0.22, [0.02, 0.02, 0.02, 0.02], 3), 0.205, 0.208, 0.0, Color(0.75, 0.82, 0.9), t, true)
	b.fertig(cbx, "kuehlbox_schoen").position = ort


static func grill(sc, gr: Node3D) -> void:
	"""Kugelgrill, r = 0,3 m, 1 m hoch (wie vorher)"""
	alt_weg(gr)
	var f := fein(sc.m)
	var b := Netz.new(f)
	var schwarz := Color(0.075, 0.078, 0.085)
	b.schale("glatt", Vector3(0, 0.79, 0), 0.3, 0.2, -1.0, 0.0, schwarz)
	b.schale("glatt", Vector3(0, 0.805, 0), 0.3, 0.17, 0.0, 1.0, schwarz)
	b.reif("metall", Vector3(0, 0.797, 0), Vector3.UP, 0.298, 0.009, ALU)
	b.rohr("matt", [Vector3(-0.07, 0.965, 0), Vector3(-0.06, 1.02, 0), Vector3(0.06, 1.02, 0), Vector3(0.07, 0.965, 0)], 0.012, Color(0.3, 0.2, 0.13), b.seg(8, 4))
	for k in range(3):
		var a := TAU * k / 3.0
		var d := Vector3(cos(a), 0, sin(a))
		b.stab("metall", d * 0.17 + Vector3(0, 0.66, 0), d * 0.3 + Vector3(0, 0.02, 0), 0.013, GRAU)
	b.stab("metall", Vector3(0, 0.3, 0), Vector3(0, 0.315, 0), 0.17, GRAU, -1.0, b.seg(18, 9))
	b.stab("metall", Vector3(0, 0.52, 0), Vector3(0, 0.56, 0), 0.09, GRAU, -1.0, b.seg(14, 8))
	if f > 0:
		for k: int in [1, 2]:                                                   # zwei Räder
			var a2 := TAU * k / 3.0
			var c := Vector3(cos(a2) * 0.3, 0.075, sin(a2) * 0.3)
			b.stab("matt", c - Vector3(0, 0, 0.02), c + Vector3(0, 0, 0.02), 0.075, GUMMI, -1.0, 16)
			b.stab("metall", c - Vector3(0, 0, 0.024), c + Vector3(0, 0, 0.024), 0.03, ALU, -1.0, 10)
		b.stab("metall", Vector3(0.14, 0.935, 0.05), Vector3(0.145, 0.95, 0.055), 0.035, ALU, -1.0, 12)
		b.rohr("matt", [Vector3(0.0, 0.79, 0.29), Vector3(-0.07, 0.79, 0.37), Vector3(0.07, 0.79, 0.37), Vector3(0.0, 0.79, 0.29)], 0.01, Color(0.3, 0.2, 0.13), 6)
	b.fertig(gr, "grill_schoen")


# ---- Fahne, Wäscheleine ---------------------------------------------------------------------------------------------------------
static func _tuch(mi: MeshInstance3D, form: int, f: int) -> void:
	"""das vorhandene Tuch behält Grösse, Lage und Material-Anmeldung (Wind), nur der Shader wechselt"""
	var sm := mi.material_override as ShaderMaterial
	var g: Vector2 = (mi.mesh as QuadMesh).size
	sm.shader = _shader("res://shaders/tuch_schoen.gdshader", f)
	sm.set_shader_parameter("form", form)
	sm.set_shader_parameter("seiten", g.x / g.y)


static func fahne(sc, ab: int, p: Vector3, tuch: MeshInstance3D, rot: bool) -> void:
	alt_weg(sc.root, ab)
	tuch.visible = sc.m.world_cloth
	var b := Netz.new(fein(sc.m))
	b.stab("metall", p, p + Vector3(0, 6.0, 0), 0.05, Color(0.82, 0.83, 0.85), 0.03, b.seg(12, 6))
	b.stab("matt", p, p + Vector3(0, 0.12, 0), 0.11, GRAU, 0.07, b.seg(12, 6))
	b.schale("metall", p + Vector3(0, 6.04, 0), 0.06, 0.06, -1.0, 1.0, Color(0.75, 0.6, 0.25))
	b.stab("matt", p + Vector3(0.055, 1.1, 0), p + Vector3(0.04, 5.9, 0), 0.004, Color(0.85, 0.85, 0.8), -1.0, 4, false)
	b.fertig(sc.root, "fahne_mast")
	_tuch(tuch, 3 if rot else 0, fein(sc.m))                           # nur die rote Fahne trägt das Schweizerkreuz


static func waesche(sc, n: Node3D) -> void:
	var tuecher := []
	for c in n.get_children():
		if c is MeshInstance3D and (c as MeshInstance3D).mesh is QuadMesh and c.is_in_group("cloth"):
			tuecher.append(c)
	alt_weg(n)
	var b := Netz.new(fein(sc.m))
	for s: float in [-1.0, 1.0]:
		var x: float = 1.6 * s
		b.stab("matt", Vector3(x, 0, 0), Vector3(x, 1.95, 0), 0.03, Color(0.45, 0.33, 0.22))
		b.stab("matt", Vector3(x, 1.86, -0.25), Vector3(x, 1.86, 0.25), 0.02, Color(0.45, 0.33, 0.22))
		b.stab("matt", Vector3(x, 1.5, 0), Vector3(x + 0.75 * s, 0.0, 0), 0.005, Color(0.85, 0.84, 0.78), -1.0, 4, false)
	for z in [-0.2, 0.0, 0.2]:                                              # Leinen, in der Mitte leicht durchhängend
		b.rohr("matt", [Vector3(-1.6, 1.87, z), Vector3(-0.6, 1.852, z), Vector3(0.6, 1.852, z), Vector3(1.6, 1.87, z)], 0.004, Color(0.9, 0.9, 0.88), 4)
	var i := 0
	for t in tuecher:
		t.visible = sc.m.world_cloth
		_tuch(t, [4, 1, 2, 1][i % 4], fein(sc.m))
		var br: float = ((t as MeshInstance3D).mesh as QuadMesh).size.x
		for s2 in [-0.3, 0.3]:
			b.kiste("matt", Vector3(t.position.x + br * s2, 1.845, 0), Vector3(0.014, 0.07, 0.02), Color(0.7, 0.52, 0.3))
		i += 1
	b.fertig(n, "waesche_leine")
