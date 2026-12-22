extends RefCounted
## «Flora und Fauna» Paket 1 – Bäume und Sträucher mit echten Ästen (Freigabe des Besitzers):
## ARTEN (Nadelbäume mit Quirlen: FSPEC; Laubbäume, Kiefer, Sträucher: SPEC; Rinde: RINDE / RINDE_P; Ferne-Bild: FERN).
## «fichte» und «laub» der Szenen werden nach dem Ort aufgeteilt (split: Tanne, Lärche, Ahorn, Esche) – ohne Zufall der Szene.
## Aufgerufen von flora.gd: Flora.dress (Bäume / Sträucher aus Knoten), Flora.hedge (Blätter auf Hecken), Flora.bib
## (Bergtal-Bäume der Bibliothek: nur nahe ≤ NAH + 15 m um den Ursprung, die MultiMesh-Bäume bleiben ganz). Nur Normal / Hoch.
##
##   - Äste: zu jedem Baum ein Gerüst aus Röhren (Stamm, Astquirle bzw. Hauptäste + Seitenäste), das genau in die alten
##     Kronen-Teile (Kugeln / Kegel) hineinwächst. Alle Äste einer Zelle (32 m) sind EIN Mesh mit EINEM Rinden-Material
##     (shaders/rinde.gdshader, Muster je Art aus der Farbe der Ecke) – wenige Zeichenaufrufe auch auf dem HP.
##   - Blätter / Nadeln: Büschel aus Karten (shaders/baum_karten.gdshader, Alpha-Test) an den Astenden, Bilder je Art im
##     Code gezeichnet (Fichten-, Kiefern-, Buchen-, Hasel-, Birken-, Eichenzweig). Ein MultiMesh pro Art und Zelle; die Farbe, Jahreszeit
##     (kahl, Blüte) und der Wind kommen aus den Kronen-Materialien (Liste in der Karte, jede Viertelsekunde abgeglichen).
##   - Kern: die alten Kronen-Teile bleiben als kleinerer Kern in Blattfarbe sichtbar (verdeckt Lücken, kahl im Winter weg).
##   - Ferne: ab NAH (Normal 45 m, Hoch 90 m) zeigt jeder Baum statt Ästen / Karten / Kern ein flaches Bild, das sich zur
##     Kamera dreht (shaders/baum_fern.gdshader, Bild texturen/flora_fern_<art>.png, mit werkzeuge/flora_fernbilder.gd aus
##     genau diesen Bäumen gerendert). Wechsel pro Baum im Shader (gleicher Abstand für alle Teile eines Baums).
##
## Grafik «Bäume nah / fern» (Besitzer 21.12.2026, «deutlich realistischer», auch im Bergtal): GFX (ab Werk an; Umgebung
## MW_BAEUME=alt oder Baeume.gfx = false = wie vorher, für Vergleiche):
##   - nah: Foto-Zweige statt gezeichneter (texturen/baum_<art>.webp, werkzeuge/baum_fototexturen.py, CC0 Poly Haven,
##     LIZENZEN.md), umgefärbt nach Kronenfarbe / Jahreszeit (FOTO_REF); kein Kugel-Kern mehr (die alten Kronen-Teile werfen
##     nur noch den Schatten), dichtere Kronen (DICHTE), Wind pro Ast (shaders/baum_wind.gdshaderinc, Rinde und Blätter gleich).
##   - fern: ein 3D-Bild (Impostor): der Baum aus 8 Richtungen und 2 Höhen fotografiert (werkzeuge/baum_impostor.gd ->
##     texturen/baum_imp_<art>.webp + _n.webp, IMP), das Bild dreht sich mit, Licht aus den gebackenen Normalen; Übergang
##     nah <-> fern weich (gerastert über FADE m, ohne Springen). Bergtal: alle Bäume (Fichte, Lärche, Arve, Legföhre) als
##     3D-Bild statt der Kegel / Kugeln (die werfen nur noch Schatten) und nah im ganzen Tal mit Ästen (gemeinsame
##     Baum-Netze, _netz: je Art drei Bäume, ein MultiMesh pro 64 m) – vorher nur 60 m um den Schlafplatz.
##
## Nachtrag 22.12.2026 (zweite Runde, «deutlich realistischer»):
##   - Licht: die Kronen-Normale der Nadelbäume zeigt vom STAMM weg (vorher von der Kronenmitte: untere Baumhälfte schwarz);
##     dazu Tiefe (innen / unten dunkler, Unterseite eines Zweigs im eigenen Schatten), jeder Baum sein eigenes Grün.
##   - Schatten: die alten Kronen-Teile werfen ihn mit kleinerem Umriss (shaders/baum_schatten.gdshader, schatten_mat) – sonst
##     stünde jede Karte im Schatten des eigenen Kegels; das Ferne-Bild empfängt keinen Schatten (es steht mitten im Kegel).
##   - Rinde aus Fotos (texturen/baum_rinde.webp, vier Lagen, rinde_tex, RINDE_LAGE / RINDE_REF / RINDE_FOTO;
##     werkzeuge/baum_rinde.py) statt des gesprenkelten Musters; Birke bleibt gezeichnet.
##   - Nadel-Zweigbilder = ein ganzes Astende (Fischgrat aus vielen kleinen Foto-Zweigen) statt eines grossen Fächers.
##   - Lite (Besitzer 22.12.2026, Variante A): im Bergtal Fichte, Lärche, Arve als 3D-Bild statt der Kegel, in jeder Entfernung,
##     ohne Äste, ohne Normalen-Bild (lite_bilder, baum_fern.gdshader «einfach»). Das Pi-Paket hat keine texturen/ -> dort Kegel.
##   - Schnell ansehen: werkzeuge/baum_studio.gd (ein paar Bäume auf leerer Fläche, rund 30 s).
##
## Unverändert (Invarianten): Hindernisse, tree_spots, die Kronen-Teile selbst (Lage, Grösse, Material-Zwilling im
## Wärmebild, Ebene 2), sc.rng (eigener Zufall mit Startwert aus dem Ort). Die alten Stämme werfen weiter den Schatten
## (nur Schatten, bis NAH); die neuen Teile sind nur auf Ebene 1.

const ARTEN := ["fichte", "tanne", "laerche", "buche", "ahorn", "esche", "hasel", "kiefer", "birke", "eiche", "obst", "holunder",
		"alpenrose", "arve", "legfoehre"]
const NADEL := ["fichte", "tanne", "laerche", "kiefer", "arve", "legfoehre"]
# Nadelbäume mit Quirlen (_fichte): Hängen der Äste (von, bis), Behänge pro Ast, Äste pro Quirl / Zweige pro Ast (Faktor),
# Neigung der Zweige (0 = waagrecht, Tanne flach, Fichte hängend)
const FSPEC := {
	"fichte": {"droop": Vector2(0.15, 0.35), "vorhang": 2, "nb": 1.0, "sprigs": 1.0, "tilt": Vector2(0.5, 1.1)},
	"tanne": {"droop": Vector2(-0.06, 0.08), "vorhang": 0, "nb": 0.9, "sprigs": 1.3, "tilt": Vector2(0.35, 0.8)},
	"laerche": {"droop": Vector2(0.2, 0.45), "vorhang": 1, "nb": 0.75, "sprigs": 0.9, "tilt": Vector2(0.5, 1.2), "gfx_sprigs": 1.3, "karte": 0.8},
}
# Laubbäume / Kiefer / Sträucher (_laub): stamm gabel | leiter (durchgehend) | ruten (vom Boden); bend = Bogen der Hauptäste,
# knorr = knorrig, sec = Menge Seitenäste, tuft = Grösse der Büschel zum Kronen-Teil, haengt / auf = Büschel hängend / nach oben
const SPEC := {
	"buche": {"stamm": "gabel", "bend": 0.4, "tuft": 0.95},
	"ahorn": {"stamm": "gabel", "bend": 0.45, "tuft": 1.0},
	"esche": {"stamm": "gabel", "bend": 0.35, "sec": 0.85, "tuft": 1.05},
	"eiche": {"stamm": "gabel", "bend": 0.7, "knorr": 1.0, "sec": 1.1, "tuft": 0.9},
	"obst": {"stamm": "gabel", "bend": 0.6, "knorr": 0.5, "tuft": 0.85},
	"hasel": {"stamm": "ruten", "tuft": 1.0},
	"holunder": {"stamm": "ruten", "tuft": 0.95, "haengt": 0.2},
	"alpenrose": {"stamm": "ruten", "sec": 0.7, "tuft": 0.8},
	"birke": {"stamm": "leiter", "bend": 0.3, "tuft": 0.8, "haengt": 0.75},
	"kiefer": {"stamm": "leiter", "bend": 0.5, "sec": 1.5, "tuft": 0.8, "auf": 0.1},
	"arve": {"stamm": "leiter", "bend": 0.4, "sec": 1.4, "tuft": 0.8, "auf": 0.1},
	"legfoehre": {"stamm": "ruten", "sec": 1.2, "tuft": 0.8, "auf": 0.15},
}
const TEX_OF := {"arve": "kiefer", "legfoehre": "kiefer", "thuja": "tanne"}   # same twig picture
const BLUETE := {"holunder": Color(0.62, 0.07, 0.05), "alpenrose": Color(0.85, 0.16, 0.36)}   # berries / flowers (blue channel)
const CELL := 32.0
# Ferne-Bilder: Breite / Höhe des Bild-Rahmens in m bei Grösse 1 (aus werkzeuge/flora_fernbilder.gd); ohne Eintrag: kein Bild
const FERN := {"fichte": Vector2(4.44, 7.10), "buche": Vector2(5.84, 5.84), "hasel": Vector2(3.59, 2.56),
		"kiefer": Vector2(6.51, 10.41), "birke": Vector2(3.35, 7.14), "eiche": Vector2(9.02, 7.01), "tanne": Vector2(4.44, 7.10),
		"laerche": Vector2(3.78, 6.05), "ahorn": Vector2(5.78, 5.78), "esche": Vector2(5.72, 5.72), "obst": Vector2(4.18, 3.58),
		"holunder": Vector2(2.20, 1.57)}
# Rinde: Farbe (rgb) + Nummer (a = (Nummer + 0.5) / 16) -> Muster in RINDE_P (Art, Massstab x, y, Relief):
# Art 0 Schuppen, 1 glatt, 2 Korkporen, 3 Kiefer (Borke unten, orange oben), 4 Birke, 5 Furchen
const RINDE_ARTEN := ["fichte", "buche", "hasel", "kiefer", "birke", "eiche", "tanne", "laerche", "ahorn", "esche", "obst", "holunder",
		"alpenrose", "arve", "legfoehre", "liguster"]
const RINDE := {"fichte": Color(0.36, 0.25, 0.19), "buche": Color(0.34, 0.34, 0.32), "hasel": Color(0.45, 0.38, 0.31),
		"kiefer": Color(0.38, 0.3, 0.25), "birke": Color(0.86, 0.85, 0.82), "eiche": Color(0.3, 0.26, 0.22),
		"tanne": Color(0.5, 0.5, 0.48), "laerche": Color(0.4, 0.26, 0.2), "ahorn": Color(0.4, 0.36, 0.3), "esche": Color(0.42, 0.42, 0.38),
		"obst": Color(0.3, 0.25, 0.21), "holunder": Color(0.5, 0.45, 0.37), "alpenrose": Color(0.38, 0.3, 0.24),
		"arve": Color(0.4, 0.36, 0.32), "legfoehre": Color(0.32, 0.26, 0.22), "liguster": Color(0.4, 0.35, 0.28)}
const RINDE_P := {"fichte": Vector4(0, 7, 5, 1), "buche": Vector4(1, 1, 1, 1), "hasel": Vector4(2, 3, 14, 1), "kiefer": Vector4(3, 2.2, 0.9, 1.6),
		"birke": Vector4(4, 1, 1, 1), "eiche": Vector4(5, 3.2, 0.35, 2.0), "tanne": Vector4(1, 1, 1, 0.8), "laerche": Vector4(5, 2.4, 0.5, 1.8),
		"ahorn": Vector4(0, 3.0, 1.6, 1.3), "esche": Vector4(5, 5.0, 0.9, 1.4), "obst": Vector4(0, 2.5, 2.2, 1.6), "holunder": Vector4(5, 3.5, 0.6, 1.4),
		"alpenrose": Vector4(2, 3, 10, 0.8), "arve": Vector4(0, 4, 2, 1.2), "legfoehre": Vector4(0, 5, 3, 1.2), "liguster": Vector4(2, 3, 12, 1)}


static func rinde(art: String) -> Color:
	"""Farbe + Nummer der Rinde (für die Ecken des Gerüsts)"""
	var c: Color = RINDE.get(art, RINDE["hasel"])
	c.a = (maxi(0, RINDE_ARTEN.find(art)) + 0.5) / 16.0
	return c


static func split(art: String, p: Vector3) -> String:
	"""Paket 1: die vorhandenen Arten nach dem Ort aufteilen (kein Zufall aus der Szene): «fichte» -> auch Tanne, Lärche,
	«buche» (laub) -> auch Ahorn, Esche"""
	if force != "":
		return force                                        # werkzeuge/flora_fernbilder.gd
	var h := float(absi(hash(Vector2i(roundi(p.x * 4.0), roundi(p.z * 4.0)))) % 1000) / 1000.0
	if art == "fichte":
		return "tanne" if h < 0.25 else ("laerche" if h < 0.37 else "fichte")
	if art == "buche":
		return "ahorn" if h < 0.25 else ("esche" if h < 0.45 else "buche")
	return art


# Grafik «Bäume nah / fern» (21.12.2026)
static var gfx := OS.get_environment("MW_BAEUME") != "alt"
const FADE := 8.0                    # m: weicher Übergang nah -> fern (gerastert)
const DICHTE := 1.45                 # mehr Seitenäste / Büschel als vorher (kein Kern mehr dahinter)
# mittlere Blattfarbe der Foto-Zweige (linear, von werkzeuge/baum_fototexturen.py)
const FOTO_REF := {"fichte": Color(0.0531, 0.0773, 0.0182), "tanne": Color(0.0595, 0.0855, 0.0210), "kiefer": Color(0.0685, 0.0858, 0.0321), "laerche": Color(0.1049, 0.1507, 0.0363), "buche": Color(0.0817, 0.1006, 0.0248), "hasel": Color(0.1351, 0.1774, 0.0249), "birke": Color(0.1937, 0.2215, 0.0276), "obst": Color(0.1202, 0.1355, 0.0533), "liguster": Color(0.1443, 0.1604, 0.0702), "eiche": Color(0.0799, 0.0996, 0.0259), "ahorn": Color(0.1351, 0.1722, 0.0229), "esche": Color(0.1638, 0.1805, 0.0836), "holunder": Color(0.1443, 0.1907, 0.0288), "alpenrose": Color(0.1051, 0.1409, 0.0570)}
# 3D-Bilder (werkzeuge/baum_impostor.gd): Rahmen (Breite, Höhe in m), Mitte über dem Fuss, Höhe des gebackenen Baums (m),
# Pixel pro Rahmen (Höhe); 8 Richtungen × 2 Höhen (0°, 40°). Bergtal-Arten mit «berg_».
const IMP_NA := 8
const IMP_NE := 2
const IMP_ELEV := 40.0
# (Zeile von werkzeuge/baum_impostor.py)
const IMP := {"ahorn": {"w": 6.046, "h": 9.069, "mid": 3.150, "baum_h": 5.776, "px": 192}, "berg_arve": {"w": 6.659, "h": 10.654, "mid": 3.931, "baum_h": 7.480, "px": 192}, "berg_fichte": {"w": 5.918, "h": 13.527, "mid": 5.918, "baum_h": 12.000, "px": 192}, "berg_laerche": {"w": 4.984, "h": 11.391, "mid": 5.050, "baum_h": 10.100, "px": 192}, "berg_legfoehre": {"w": 4.586, "h": 4.891, "mid": 0.451, "baum_h": 1.000, "px": 192}, "birke": {"w": 3.943, "h": 8.228, "mid": 3.506, "baum_h": 7.140, "px": 192}, "buche": {"w": 6.846, "h": 9.666, "mid": 3.228, "baum_h": 5.841, "px": 192}, "eiche": {"w": 10.860, "h": 13.366, "mid": 3.959, "baum_h": 7.015, "px": 192}, "esche": {"w": 6.330, "h": 9.495, "mid": 3.327, "baum_h": 5.719, "px": 192}, "fichte": {"w": 4.855, "h": 8.964, "mid": 3.539, "baum_h": 7.100, "px": 192}, "hasel": {"w": 3.914, "h": 5.077, "mid": 1.551, "baum_h": 2.562, "px": 192}, "holunder": {"w": 3.766, "h": 4.519, "mid": 0.766, "baum_h": 1.568, "px": 192}, "kiefer": {"w": 7.579, "h": 13.992, "mid": 5.639, "baum_h": 10.412, "px": 192}, "laerche": {"w": 4.653, "h": 7.976, "mid": 3.025, "baum_h": 6.050, "px": 192}, "obst": {"w": 5.001, "h": 6.669, "mid": 2.028, "baum_h": 3.583, "px": 192}, "tanne": {"w": 5.369, "h": 9.205, "mid": 3.550, "baum_h": 7.100, "px": 192}}
const BERG_IMP := {"spruce": "berg_fichte", "larch": "berg_laerche", "arve": "berg_arve", "pine_shrub": "berg_legfoehre"}
# Laubbäume mit eigenem Winterbild (22.12.2026): baum_imp_<art>_kahl.webp + _kahl_n.webp = derselbe Baum ohne Blätter, gleiche
# Rahmen (IMP). Aus dem Sommerbild allein blieben im Winter nur verklumpte Zweige. Der Shader wechselt pro Bildpunkt mit «bare»
# (Herbst / Frühling ohne Sprung); geladen ist nur, was gebraucht wird (_imp_bilder).
const IMP_KAHL := ["ahorn", "birke", "buche", "eiche", "esche", "hasel", "laerche", "obst"]
static var bake := false             # werkzeuge/baum_impostor.gd: no far pictures while baking
# Foto-Rinde (22.12.2026): texturen/baum_rinde.webp = vier Lagen übereinander (werkzeuge/baum_rinde.py, dort RINDE_REF);
# Lage je Art (-1 = gezeichnetes Muster wie bisher: Birke)
const RINDE_REF := [Color(0.509, 0.464, 0.421), Color(0.373, 0.330, 0.290), Color(0.362, 0.337, 0.276), Color(0.406, 0.369, 0.299)]
const RINDE_LAGE := {"fichte": 0, "arve": 0, "legfoehre": 0, "obst": 0, "ahorn": 0, "laerche": 1, "kiefer": 1, "eiche": 2, "esche": 2,
		"holunder": 2, "buche": 3, "tanne": 3, "hasel": 3, "alpenrose": 3, "liguster": 3, "birke": -1}
# Rindenfarbe mit Foto: Fichte und Lärche grauer (die rotbraunen Farben waren für das gezeichnete Muster)
const RINDE_FOTO := {"fichte": Color(0.3, 0.25, 0.21), "laerche": Color(0.36, 0.27, 0.22), "arve": Color(0.36, 0.33, 0.3),
		"tanne": Color(0.4, 0.4, 0.37), "esche": Color(0.36, 0.36, 0.32)}
static var _rinde_tex: Texture2DArray = null
# Lite (Besitzer 22.12.2026, Variante A): die Bergtal-Bäume als 3D-Bild statt der Kegel, in jeder Entfernung, ohne Äste und
# ohne Normalen-Bild (eine Textur-Abfrage pro Bildpunkt). MW_BAEUME_LITE=0 = Kegel wie vorher (zum Messen).
static var lite_bilder := OS.get_environment("MW_BAEUME_LITE") != "0"
const LITE_WEIT := 350.0             # m: so weit sind die Bilder in Lite zu sehen (die Kegel: 220 m)
static var _schatten_mat: ShaderMaterial = null

static var _tex := {}
static var _imp_mesh: ArrayMesh = null
static var last := {}                # the last tree built (for werkzeuge/flora_fernbilder.gd)
static var force := ""               # werkzeuge/flora_fernbilder.gd: this species instead of the split by place


static func nah(st: String) -> float:
	return 70.0 if st == "hoch" else 45.0                     # Hoch: 70 m (dichter Wald: 90 m war schwer)


static func foto(art: String) -> Texture2D:
	"""das Foto-Zweigbild einer Art (oder null: gezeichnet wie bisher)"""
	if not gfx:
		return null
	var a: String = TEX_OF.get(art, art)
	var p := "res://texturen/baum_%s.webp" % a
	return load(p) if ResourceLoader.exists(p) else null


static func rinde_tex() -> Texture2DArray:
	"""die Foto-Rinde als Textur mit vier Lagen (oder null: gezeichnet wie bisher)"""
	if not gfx:
		return null
	if _rinde_tex == null and ResourceLoader.exists("res://texturen/baum_rinde.webp"):
		var img: Image = (load("res://texturen/baum_rinde.webp") as Texture2D).get_image()
		if img != null and img.get_width() > 0:
			if img.is_compressed():
				img.decompress()
			img.convert(Image.FORMAT_RGB8)
			var w := img.get_width()
			var lagen: Array[Image] = []
			for i in range(img.get_height() / w):
				var l := img.get_region(Rect2i(0, i * w, w, w))
				l.generate_mipmaps()
				lagen.append(l)
			_rinde_tex = Texture2DArray.new()
			_rinde_tex.create_from_images(lagen)
	return _rinde_tex


static func schatten_mat() -> ShaderMaterial:
	"""Material der alten Kronen-Teile, die nur noch den Schatten werfen (kleiner: shaders/baum_schatten.gdshader)"""
	if _schatten_mat == null:
		_schatten_mat = ShaderMaterial.new()
		_schatten_mat.shader = load("res://shaders/baum_schatten.gdshader")
	return _schatten_mat


static func imp_info(art: String) -> Dictionary:
	"""Rahmen des 3D-Bilds einer Art (leer: keins -> flaches Bild wie bisher)"""
	if not gfx:
		return {}
	var i: Dictionary = IMP.get(art, {})
	if i.is_empty() or not ResourceLoader.exists("res://texturen/baum_imp_%s.webp" % art):
		return {}
	return i


# ---- Gerüst ------------------------------------------------------------------------------------------------------------
static func _cell(job: Dictionary, p: Vector3, size := CELL) -> Vector2i:
	return Vector2i(floori(p.x / size), floori(p.z / size))


static func _bark_buf(bm: Dictionary, _p: Vector3) -> Dictionary:
	var key: Vector2i = bm["cur"]                              # the cell of the tree's foot: a tree stays together
	if not bm["bark"].has(key):
		bm["bark"][key] = {"v": PackedVector3Array(), "n": PackedVector3Array(), "uv": PackedVector2Array(), "uv2": PackedVector2Array(),
				"c": PackedColorArray(), "cu": PackedFloat32Array(), "i": PackedInt32Array()}
	return bm["bark"][key]


static func _tube(B: Dictionary, pts: Array, rads: Array, sides: int, col: Color, ctr: Vector3, ups: Array, wts: Array) -> void:
	"""eine Röhre durch pts (Raum der Szene) mit Radien rads; ups / wts = Höhe im Kronen-Teil + 1 und Wind-Gewicht je Punkt"""
	var n := pts.size()
	if n < 2:
		return
	var base: int = B["v"].size()
	var vlen := 0.0
	var bx := Vector3.ZERO
	for i in range(n):
		var t: Vector3
		if i == 0:
			t = pts[1] - pts[0]
		elif i == n - 1:
			t = pts[i] - pts[i - 1]
		else:
			t = pts[i + 1] - pts[i - 1]
		t = t.normalized()
		if i == 0:
			var ref := Vector3.UP if absf(t.y) < 0.9 else Vector3.RIGHT
			bx = ref.cross(t).normalized()
		else:
			vlen += (pts[i] as Vector3).distance_to(pts[i - 1])
			bx = (bx - t * bx.dot(t)).normalized()             # carried along: no twist
		var by := t.cross(bx)
		for s in range(sides + 1):
			var a := TAU * s / sides
			var nn := bx * cos(a) + by * sin(a)
			B["v"].append(pts[i] + nn * float(rads[i]))
			B["n"].append(nn)
			B["uv"].append(Vector2(float(s) / sides, vlen))
			B["uv2"].append(Vector2(float(wts[i]), float(rads[i])))
			B["c"].append(col)
			B["cu"].append_array([ctr.x, ctr.y, ctr.z, float(ups[i])])
	for i in range(n - 1):
		for s in range(sides):
			var a0 := base + i * (sides + 1) + s
			var b0 := a0 + sides + 1
			B["i"].append_array([a0, b0, a0 + 1, a0 + 1, b0, b0 + 1])


static func _curve(a: Vector3, b: Vector3, bend: Vector3, steps: int) -> Array:
	"""Punkte von a nach b, in der Mitte um bend ausgebogen"""
	var out := []
	for i in range(steps + 1):
		var u := float(i) / steps
		out.append(a.lerp(b, u) + bend * (4.0 * u * (1.0 - u)))
	return out


static func _up_in(parts: Array, p: Vector3) -> float:
	"""Höhe im nächsten Kronen-Teil + 1 (wie «up» in foliage.gdshader: Teil-Raum, ohne Grösse des Baums)"""
	var best := 1e9
	var up := 1.0
	for pt in parts:
		var d: float = (pt["t"].origin as Vector3).distance_squared_to(p)
		if d < best:
			best = d
			up = (pt["t"].affine_inverse() * p).y + 1.0
	return up


# ---- Karten ------------------------------------------------------------------------------------------------------------
static func _card(bm: Dictionary, art: String, pos: Vector3, b: Basis, ctr: Vector3, up: float, k: int) -> void:
	var key: Vector2i = bm["cur"]
	var lists: Dictionary = bm["cards"]
	if not lists.has(art):
		lists[art] = {}
	if not lists[art].has(key):
		lists[art][key] = []
	lists[art][key].append([Transform3D(b, pos), Color(ctr.x - pos.x, ctr.y - pos.y, ctr.z - pos.z, clampf(up, 0.0, 2.0) + 4.0 * k)])


static func _basis_y(ydir: Vector3, face: Vector3, w: float, h: float) -> Basis:
	"""Karte mit «oben» des Bildes entlang ydir, Fläche möglichst zu face gedreht; Breite w, Höhe h"""
	var y := ydir.normalized()
	var z := (face - y * face.dot(y))
	if z.length() < 0.01:
		z = Vector3.UP.cross(y) if absf(y.y) < 0.9 else Vector3.RIGHT
	z = z.normalized()
	var x := y.cross(z).normalized()
	return Basis(x * w, y * h, z * w)


static func _tuft(bm: Dictionary, art: String, r: RandomNumberGenerator, tip: Vector3, dir: Vector3, out: Vector3, sz: float,
		ctr: Vector3, parts: Array, k: int, cards := 2) -> void:
	"""ein Büschel am Astende: «cards» Karten, um die Astrichtung gedreht, Zweig-Ansatz am Astende"""
	var up := _up_in(parts, tip)
	var d := dir.normalized()
	for c in range(cards):
		var face := out.rotated(d, (float(c) / cards) * PI + r.randf_range(-0.3, 0.3))
		var b := _basis_y(d, face, sz, sz)
		_card(bm, art, tip + d * sz * 0.42, b, ctr, up, k)


# ---- die Arten ---------------------------------------------------------------------------------------------------------
static func _fichte(bm: Dictionary, r: RandomNumberGenerator, base_t: Transform3D, parts: Array, trunk_r: float, st: String, k: int, ctr: Vector3, art := "fichte") -> Dictionary:
	"""Nadelbaum mit Quirlen in den Kegeln (Fichte, Tanne, Lärche nach FSPEC)"""
	var fs: Dictionary = FSPEC.get(art, FSPEC["fichte"])
	var droop: Vector2 = fs["droop"]
	var tilt: Vector2 = fs["tilt"]
	var s := base_t.basis.get_scale().x
	var upv := base_t.basis.y.normalized()
	var root := base_t.origin
	var top_y := 0.0
	var bot_y := 1e9
	for pt in parts:
		var h: float = pt["h"]
		top_y = maxf(top_y, ((pt["t"].origin as Vector3) - root).dot(upv) + h * 0.5 * s)
		bot_y = minf(bot_y, ((pt["t"].origin as Vector3) - root).dot(upv) - h * 0.5 * s)
	var B := _bark_buf(bm, root)
	var col: Color = rinde(art)
	var pts := []
	var rads := []
	var ups := []
	var wts := []
	var nseg := 8
	for i in range(nseg + 1):
		var u := float(i) / nseg
		var wob := Vector3(r.randf_range(-1, 1), 0, r.randf_range(-1, 1)) * 0.03 * s * u
		pts.append(root - upv * 0.15 * s + upv * (top_y + 0.15 * s) * u + wob)
		rads.append(lerpf(trunk_r * 1.25, 0.012 * s, pow(u, 0.8)))
		ups.append(1.0)
		wts.append(clampf((u * top_y - bot_y) / maxf(0.1, top_y - bot_y), 0.0, 1.0) * 0.4)
	_tube(B, pts, rads, 7 if st == "hoch" else 6, col, ctr, ups, wts)
	var whorls := 4 if st == "hoch" else 3
	var nb := maxi(3, int((8 if st == "hoch" else 7) * float(fs["nb"])))
	var sprigs := maxi(2, int((6 if st == "hoch" else 4) * float(fs.get("gfx_sprigs", fs["sprigs"]) if gfx else fs["sprigs"]) * (DICHTE if gfx else 1.0)))
	if gfx:
		# Grafik «Bäume nah»: Quirle gleichmässig den ganzen Stamm hinauf, Astlänge nach dem Umriss aller Kegel zusammen
		# (vorher je Kegel: übereinander gestapelte Scheiben, «Pagode»)
		# (round 2: small trees of the scenes closer whorls, the tall ones of the Bergtal as before)
		var spacing := minf(0.42 if st == "hoch" else 0.55, maxf(0.36, top_y / s / 20.0)) * s * float({"tanne": 0.75, "laerche": 0.8}.get(art, 1.0))
		var y := maxf(bot_y + 0.25 * s, 0.6 * s)
		var a0 := r.randf() * TAU
		while y < top_y - 0.3 * s:
			var rad := 0.0
			for pt in parts:
				var cy: float = ((pt["t"].origin as Vector3) - root).dot(upv)
				var hw: float = float(pt["h"]) * 0.5 * s
				if y >= cy - hw and y <= cy + hw:
					rad = maxf(rad, float(pt["r"]) * s * (1.0 - (y - (cy - hw)) / (2.0 * hw)))
			if rad > 0.15 * s:
				var start := root + upv * y
				var nbw := maxi(3, int(nb * clampf(rad / (1.2 * s), 0.6, 1.2)))
				for bi in range(nbw):
					var a := a0 + TAU * bi / nbw + r.randf_range(-0.3, 0.3)
					var outw := Vector3(cos(a), 0, sin(a))
					outw = (outw - upv * outw.dot(upv)).normalized()
					var ln := rad * r.randf_range(0.82, 1.02)
					var endw := start + outw * ln - upv * ln * r.randf_range(droop.x, droop.y)
					_ast_nadel(bm, art, r, start, endw, ln / s, upv, s, fs, tilt, sprigs, parts, ctr, k, B, col)
			a0 += 2.39996                                          # golden angle: no two whorls alike
			y += spacing * r.randf_range(0.8, 1.2)
	else:
		for pt in parts:
			var t: Transform3D = pt["t"]
			var h: float = pt["h"]
			var rb: float = pt["r"]
			for wv in range(whorls):
				var f := lerpf(0.3, 1.0, (wv + r.randf_range(0.2, 0.8)) / whorls)    # 1 = lower edge of the layer
				var a0 := r.randf() * TAU
				for bi in range(nb):
					var a := a0 + TAU * bi / nb + r.randf_range(-0.25, 0.25)
					var lp := Vector3(0, h * 0.5 - h * f, 0)
					var start: Vector3 = t * lp
					var outl := Vector3(cos(a), 0, sin(a))
					var ln := rb * f * r.randf_range(0.85, 1.0)
					var endl := lp + outl * ln + Vector3(0, -ln * r.randf_range(droop.x, droop.y), 0)
					var endw: Vector3 = t * endl
					_ast_nadel(bm, art, r, start, endw, ln, upv, s, fs, tilt, sprigs, parts, ctr, k, B, col)
	var topw := root + upv * top_y
	for c in range(2):                                          # the leader at the top
		var face := Vector3(cos(c * PI * 0.5), 0, sin(c * PI * 0.5))
		_card(bm, art, topw - upv * 0.25 * s, _basis_y(upv, face, 0.5 * s, 0.8 * s), ctr, 2.0, k)
	return {"h": top_y, "s": s}


static func _ast_nadel(bm: Dictionary, art: String, r: RandomNumberGenerator, start: Vector3, endw: Vector3, ln: float, upv: Vector3, s: float,
		fs: Dictionary, tilt: Vector2, sprigs: int, parts: Array, ctr: Vector3, k: int, B: Dictionary, col: Color) -> void:
	"""ein Ast eines Nadelbaums: Röhre, flache Seitenzweige, Spitze, hängende Vorhänge (ln = Länge ohne Grösse des Baums)"""
	var bend := upv * ln * s * 0.12
	var bp := _curve(start, endw, bend, 3)
	var br := clampf(0.012 + 0.02 * ln, 0.01, 0.05) * s
	_tube(B, bp, [br, br * 0.7, br * 0.45, br * 0.25], 3, col, ctr,
			[_up_in(parts, bp[0]), _up_in(parts, bp[1]), _up_in(parts, bp[2]), _up_in(parts, bp[3])], [0.25, 0.55, 0.8, 1.0])
	var dirw := (endw - start).normalized()
	var side := upv.cross(dirw).normalized()
	var csz := clampf(ln * s * 0.85, 0.45, 1.4) * (float(fs.get("karte", 1.0)) if gfx else 1.0)   # larch: smaller, more sprays
	for sp in range(sprigs):                         # flat side sprigs, tilted so you see them from the side too
		var u2 := lerpf(0.35, 0.95, (sp + r.randf()) / sprigs)
		var at: Vector3 = start.lerp(endw, u2) + bend * (4.0 * u2 * (1.0 - u2))
		var sd := side * (1.0 if sp % 2 == 0 else -1.0)
		var d2 := (dirw * 0.75 + sd * 0.55 - upv * 0.15).normalized()
		var face := upv.rotated(d2, r.randf_range(tilt.x, tilt.y) * (1.0 if r.randf() < 0.5 else -1.0))
		_card(bm, art, at + d2 * csz * 0.4, _basis_y(d2, face, csz * 0.8, csz), ctr, _up_in(parts, at), k)
	# the tip and a curtain of hanging twigs below the branch (seen from the side)
	_card(bm, art, endw + dirw * csz * 0.3, _basis_y(dirw + upv * 0.2, upv.rotated(dirw, r.randf_range(-0.6, 0.6)), csz * 0.8, csz),
			ctr, _up_in(parts, endw), k)
	for cu in [0.5, 0.85].slice(0, maxi(1, int(fs["vorhang"])) if gfx else int(fs["vorhang"])):   # hanging curtains: no gaps between the whorls
		var mid: Vector3 = start.lerp(endw, cu)
		_card(bm, art, mid - upv * csz * 0.35, _basis_y(-upv * 0.8 + dirw * 0.4, Vector3(dirw.x, 0, dirw.z).rotated(Vector3.UP, r.randf_range(-0.5, 0.5)), csz * 0.9, csz * 0.95),
				ctr, _up_in(parts, mid), k)


static func _laub(bm: Dictionary, r: RandomNumberGenerator, base_t: Transform3D, parts: Array, trunk_r: float, st: String, k: int, ctr: Vector3, art: String) -> Dictionary:
	"""Laubbäume, Kiefer, Sträucher nach SPEC: Stamm mit Gabel (Buche, Eiche), durchgehender Stamm (Kiefer, Birke) oder
	Ruten vom Boden (Hasel); Hauptast in jeden Kronen-Teil, Seitenäste bis an seinen Rand, Büschel an den Enden"""
	var sp: Dictionary = SPEC[art]
	var s := base_t.basis.get_scale().x
	var upv := base_t.basis.y.normalized()
	var root := base_t.origin
	var B := _bark_buf(bm, root)
	var col: Color = rinde(art)
	var stamm: String = sp["stamm"]
	var top_y := 0.0
	var fork_y := 1e9
	for pt in parts:
		var cy: float = ((pt["t"].origin as Vector3) - root).dot(upv)
		top_y = maxf(top_y, cy + float(pt["ry"]))
		fork_y = minf(fork_y, cy - float(pt["ry"]) * 0.45)
	fork_y = clampf(fork_y, 1.6 * s, 3.4 * s)
	var forkw := root + upv * fork_y
	var lead_top := top_y * 0.9
	var wob := Vector3(r.randf_range(-1, 1), 0, r.randf_range(-1, 1)) * 0.04 * s
	if stamm == "gabel":
		var pts := []
		var rads := []
		for i in range(6):
			var u := float(i) / 5
			pts.append(root - upv * 0.15 * s + upv * (fork_y + 0.35 * s) * u + wob * u)
			rads.append(lerpf(trunk_r * 1.3, trunk_r * 0.75, pow(u, 0.6)))
		_tube(B, pts, rads, 8 if st == "hoch" else 6, col, ctr, [1, 1, 1, 1, 1, 1], [0, 0, 0, 0, 0.05, 0.1])
	elif stamm == "leiter":                                     # pine, birch: the trunk goes up through the crown
		var pts2 := []
		var rads2 := []
		var ups2 := []
		var wts2 := []
		for i in range(9):
			var u := float(i) / 8
			var p: Vector3 = root - upv * 0.15 * s + upv * (lead_top + 0.15 * s) * u + wob * u * u * 3.0
			pts2.append(p)
			rads2.append(lerpf(trunk_r * 1.2, 0.015 * s, pow(u, 1.3)))
			ups2.append(_up_in(parts, p) if u > 0.6 else 1.0)
			wts2.append(clampf((u - 0.55) / 0.45, 0.0, 1.0) * 0.6)
		_tube(B, pts2, rads2, 8 if st == "hoch" else 6, col, ctr, ups2, wts2)
	var sec_mul: float = sp.get("sec", 1.0)
	var dk := DICHTE if gfx else 1.0
	var nsec := int(((13 if st == "hoch" else 10) if stamm != "ruten" else (9 if st == "hoch" else 6)) * sec_mul * dk)
	var extra := int(((16 if st == "hoch" else 12) if stamm != "ruten" else (11 if st == "hoch" else 7)) * sec_mul * dk)
	var bend_k: float = sp.get("bend", 0.4)
	var knorr: float = sp.get("knorr", 0.0)
	var haengt: float = sp.get("haengt", 0.0)
	var auf: float = sp.get("auf", 0.0)
	for pi in range(parts.size()):
		var pt: Dictionary = parts[pi]
		var c: Vector3 = pt["t"].origin
		var rx: float = pt["rx"]
		var ry: float = pt["ry"]
		var start: Vector3
		if stamm == "ruten":                                    # a rod from the ground, arching outwards (vase shape)
			var a := r.randf() * TAU
			start = root + Vector3(cos(a), 0, sin(a)) * 0.12 * s - upv * 0.05
		elif stamm == "leiter":
			var hy := clampf((c - root).dot(upv) - ry * 0.7, lead_top * 0.45, lead_top * 0.95)
			start = root + upv * hy + wob * pow(hy / maxf(lead_top, 0.1), 2.0) * 3.0
		else:
			var a2 := r.randf() * TAU
			start = forkw + Vector3(cos(a2), 0, sin(a2)) * trunk_r * 0.4 - upv * 0.3 * s
		var endw := c + upv * ry * 0.55
		var outv := Vector3(c.x - root.x, 0, c.z - root.z)
		var bend := (outv.normalized() * 0.25 if outv.length() > 0.05 else Vector3.ZERO) * (start.distance_to(endw)) * (0.6 if stamm == "ruten" else bend_k)
		var lp := _curve(start, endw, bend, 4)
		if knorr > 0.0:                                         # oak: gnarled limbs
			var ll := start.distance_to(endw)
			for q in range(1, 4):
				lp[q] = (lp[q] as Vector3) + Vector3(r.randf_range(-1, 1), r.randf_range(-0.5, 0.5), r.randf_range(-1, 1)) * knorr * ll * 0.12
		var lr := 0.03 * s if stamm == "ruten" else clampf(trunk_r * (0.45 if stamm == "leiter" else 0.55), 0.04, 0.16)
		var lrad := [lr, lr * 0.85, lr * 0.65, lr * 0.45, lr * 0.25]
		_tube(B, lp, lrad, 4 if stamm == "ruten" else (6 if st == "hoch" else 5), col, ctr,
				[_up_in(parts, lp[0]), _up_in(parts, lp[1]), _up_in(parts, lp[2]), _up_in(parts, lp[3]), _up_in(parts, lp[4])],
				[0.0 if stamm != "leiter" else 0.4, 0.25 if stamm == "ruten" else 0.15, 0.5, 0.8, 1.0])
		var csz := clampf(rx * float(sp.get("tuft", 0.9)), 0.5, 1.4)
		for j in range(nsec):                                   # side branches out to the edge of the crown part, a tuft at the end
			var u := r.randf_range(0.45, 0.95)
			var i0 := mini(3, int(u * 4.0))
			var at: Vector3 = (lp[i0] as Vector3).lerp(lp[i0 + 1], u * 4.0 - i0)
			var th := r.randf() * TAU
			var ph := acos(r.randf_range(-0.85, 1.0))         # all round: you see crowns from below and the side
			var dl := Vector3(sin(ph) * cos(th), cos(ph), sin(ph) * sin(th))
			var tip := c + Vector3(dl.x * rx, dl.y * ry, dl.z * rx) * r.randf_range(0.7, 0.86)
			var sb := (tip - at) * 0.15 + upv * 0.08 * s - upv * haengt * at.distance_to(tip) * 0.3
			var bp := _curve(at, tip, sb, 2)
			var sr := (0.012 if stamm == "ruten" else 0.02) * s
			_tube(B, bp, [sr, sr * 0.6, sr * 0.3], 3, col, ctr, [_up_in(parts, at), _up_in(parts, bp[1]), _up_in(parts, tip)], [0.7, 0.85, 1.0])
			var outw := (tip - c).normalized()
			var dd := _tuft_dir(tip - at, outw, upv, haengt, auf)
			_tuft(bm, art, r, tip, dd, outw, csz, ctr, parts, k, 2)
			_tuft(bm, art, r, bp[1], dd, outw, csz * 0.85, ctr, parts, k, 1)
		for j in range(extra):                                  # more leaves on the outside of the crown part
			var th2 := r.randf() * TAU
			var ph2 := acos(r.randf_range(-0.9, 1.0))
			var dl2 := Vector3(sin(ph2) * cos(th2), cos(ph2), sin(ph2) * sin(th2))
			var p2 := c + Vector3(dl2.x * rx, dl2.y * ry, dl2.z * rx) * r.randf_range(0.72, 0.9)
			_tuft(bm, art, r, p2 - dl2 * csz * 0.3, _tuft_dir(dl2 + upv * 0.3, dl2, upv, haengt, auf), dl2, csz * 0.9, ctr, parts, k, 1)
	return {"h": top_y, "s": s}


static func _tuft_dir(dir: Vector3, out: Vector3, upv: Vector3, haengt: float, auf: float) -> Vector3:
	"""Richtung eines Büschels: entlang des Asts und nach aussen; Birke hängend, Kiefer nach oben"""
	var d := (dir.normalized() * 0.6 + out.normalized() * 0.4).normalized()
	if haengt > 0.0:
		d = d.lerp(-upv + out * 0.3, haengt).normalized()
	if auf > 0.0:
		d = d.lerp(upv + out * 0.4, auf).normalized()
	return d


# ---- Einstieg (von Flora.dress) ----------------------------------------------------------------------------------------
static func _bm(job: Dictionary, st: String) -> Dictionary:
	if not job.has("bm"):
		job["bm"] = {"bark": {}, "cards": {}, "imp": {}, "crowns": [], "st": st, "bluete": {}, "netz": {}}
	return job["bm"]


static func _k(bm: Dictionary, crown: ShaderMaterial) -> int:
	var k: int = bm["crowns"].find(crown)
	if k < 0:
		bm["crowns"].append(crown)
		k = bm["crowns"].size() - 1
	return mini(k, 15)


static func build(sc, plant: Node3D, art: String, st: String, job: Dictionary, base_t: Transform3D, rel: Callable, kern_of: Callable) -> void:
	"""ein Baum / Strauch aus Knoten (scenes.tree, vegetation.tree / bush): Kronen-Teile lesen, Kern, alte Stämme nur Schatten"""
	var bm := _bm(job, st)
	art = split(art, base_t.origin)
	var parts := []
	var trunk_r := 0.0
	var crown: ShaderMaterial = null
	var d_near := nah(st)
	var leaf_crown: ShaderMaterial = null
	if art == "laerche" and sc.has_method("foliage"):
		leaf_crown = sc.foliage(7)                              # larch: a broad-leaved crown material (yellow in autumn, bare in winter)
	var all: Array = plant.find_children("*", "MeshInstance3D", true, false)
	for ch in all:
		var mi := ch as MeshInstance3D
		if mi.layers != 1:
			continue                                            # the thermal twins stay as they are
		var t: Transform3D = rel.call(mi)
		var fol := mi.material_override is ShaderMaterial and (mi.material_override as ShaderMaterial).shader != null \
				and (mi.material_override as ShaderMaterial).shader.resource_path.ends_with("foliage.gdshader")
		if fol:
			crown = mi.material_override if leaf_crown == null else leaf_crown
			if mi.mesh is SphereMesh:
				var sm := mi.mesh as SphereMesh
				var sv := t.basis.get_scale()
				parts.append({"t": t, "rx": sm.radius * sv.x, "ry": sm.height * 0.5 * sv.y, "h": sm.height, "r": sm.radius})
			elif mi.mesh is CylinderMesh:
				var cy := mi.mesh as CylinderMesh
				parts.append({"t": t, "h": cy.height, "r": maxf(cy.bottom_radius, cy.top_radius), "rx": 0.0, "ry": 0.0})
			if gfx:
				mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY   # no core: only the shadow of the crown
				mi.material_override = schatten_mat()              # (smaller: the cards outside stand in the sun)
			else:
				mi.material_override = kern_of.call(crown, art)    # smaller core (the same part: same place, same twin)
			mi.visibility_range_end = d_near
		elif mi.mesh is CylinderMesh:
			if t.origin.y - base_t.origin.y < 5.0 * base_t.basis.get_scale().x:
				trunk_r = maxf(trunk_r, (mi.mesh as CylinderMesh).bottom_radius * t.basis.get_scale().x)   # the thickest low one
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY   # the old trunk: only its shadow
			mi.visibility_range_end = d_near
	if parts.is_empty() or crown == null:
		return
	if trunk_r <= 0.0:
		trunk_r = 0.2 * base_t.basis.get_scale().x
	_grow(bm, art, st, base_t, parts, crown, trunk_r, {})


static func _grow(bm: Dictionary, art: String, st: String, base_t: Transform3D, parts: Array, crown: ShaderMaterial, trunk_r: float, opts: Dictionary) -> void:
	"""Gerüst, Büschel und (wenn es ein Bild gibt) das Ferne-Bild eines Baums; opts: no_imp, no_cards"""
	bm["cur"] = _cell(bm, base_t.origin)
	var r := RandomNumberGenerator.new()
	r.seed = hash(Vector3i(roundi(base_t.origin.x * 10), roundi(base_t.origin.y * 10), roundi(base_t.origin.z * 10))) + 17 + int(opts.get("seed", 0)) * 101
	var k := _k(bm, crown)
	var ctr := Vector3.ZERO
	for pt in parts:
		ctr += pt["t"].origin
	ctr /= parts.size()
	var cards_before := {}
	if opts.get("no_cards", false):
		for a in bm["cards"]:
			cards_before[a] = bm["cards"][a].duplicate(true)
	var info: Dictionary
	if FSPEC.has(art):
		info = _fichte(bm, r, base_t, parts, trunk_r, st, k, ctr, art)
	else:
		info = _laub(bm, r, base_t, parts, trunk_r, st, k, ctr, art)
	if opts.get("no_cards", false):
		bm["cards"] = cards_before                            # e.g. a larch in the Bergtal winter: only the bare frame
	last = {"art": art, "h": info["h"], "k": k, "crown": crown}
	if opts.get("no_imp", false) or not FERN.has(art):
		return
	# the far picture: one quad per tree (turns to the camera in the shader)
	var s: float = info["s"]
	var ii := imp_info(art)
	if not ii.is_empty():                                           # 3D picture: own direction, as high as this tree
		_add_imp(bm, art, base_t.origin, r.randf() * TAU, s, float(info["h"]) / maxf(0.1, float(ii["baum_h"])), ctr - base_t.origin, k)
		return
	var fs: Vector2 = FERN[art]
	var hy: float = float(info["h"]) / maxf(0.1, fs.y)          # as high as this tree
	var flip := 1.0 if r.randf() < 0.5 else -1.0
	var ikey := _cell(bm, base_t.origin, CELL * 2.0)
	if not bm["imp"].has(art):
		bm["imp"][art] = {}
	if not bm["imp"][art].has(ikey):
		bm["imp"][art][ikey] = []
	bm["imp"][art][ikey].append([Transform3D(Basis().scaled(Vector3(s * flip, hy, s)), base_t.origin),
			Color(ctr.x - base_t.origin.x, ctr.y - base_t.origin.y, ctr.z - base_t.origin.z, float(k))])


static func _add_imp(bm: Dictionary, art: String, foot: Vector3, yaw: float, s: float, hy: float, to_ctr: Vector3, k: int, cell := CELL * 2.0) -> void:
	"""ein 3D-Bild (Impostor): Lage, Richtung, Grösse"""
	if bake:
		return
	var ikey := _cell(bm, foot, cell)
	if not bm["imp"].has(art):
		bm["imp"][art] = {}
	if not bm["imp"][art].has(ikey):
		bm["imp"][art][ikey] = []
	bm["imp"][art][ikey].append([Transform3D(Basis(Vector3.UP, yaw).scaled(Vector3(s, hy, s)), foot),
			Color(to_ctr.x, to_ctr.y, to_ctr.z, float(k))])


static func hedge(job: Dictionary, st: String, xf: Transform3D, L: float, h: float, thick: float, kind: String, crown: ShaderMaterial, ground: Callable) -> void:
	"""Blatt-Karten auf einer Hecke (Veg.hedge): beide Seiten und oben, nach aussen gedreht; der Kern der Hecke (Kästen,
	Buckel, Wärmebild, Hindernis) bleibt genau gleich. xf = Lage der Hecke (x entlang, z quer), ground(x_lokal) = Bodenhöhe"""
	var bm := _bm(job, st)
	bm["cur"] = _cell(bm, xf.origin)
	var art: String = {"buche": "buche", "thuja": "thuja"}.get(kind, "liguster")
	var k := _k(bm, crown)
	var r := RandomNumberGenerator.new()
	r.seed = hash(Vector3i(roundi(xf.origin.x * 10), 7, roundi(xf.origin.z * 10)))
	var step := 0.42 if st == "hoch" else 0.55
	var nx := maxi(1, int(L / step))
	var ny := maxi(1, int(h / step))
	var ax := xf.basis.x.normalized()
	var az := xf.basis.z.normalized()
	for ix in range(nx):
		var lx := -L * 0.5 + (ix + r.randf()) * L / nx
		var gy: float = ground.call(lx)
		for side in [-1.0, 1.0]:
			var nrm: Vector3 = az * side
			for iy in range(ny):
				var y := gy + (iy + r.randf_range(0.1, 0.9)) * h / ny
				var p: Vector3 = xf.origin + ax * lx + nrm * thick * r.randf_range(0.42, 0.52)
				p.y = y
				var sz := r.randf_range(0.5, 0.7) * (0.9 if art == "liguster" else 1.0)
				var face := nrm.rotated(Vector3.UP, r.randf_range(-0.5, 0.5))
				var b := _basis_y(Vector3.UP.rotated(nrm, r.randf_range(-0.9, 0.9)), face, sz, sz)
				_card(bm, art, p, b, p - nrm * 0.4, 0.0, k)
		var top: Vector3 = xf.origin + ax * lx + az * r.randf_range(-0.35, 0.35) * thick
		top.y = gy + h - 0.05
		var bt := _basis_y((ax * r.randf_range(-1, 1) + az * r.randf_range(-1, 1)).normalized() + Vector3.UP * 0.4, Vector3.UP, 0.6, 0.6)
		_card(bm, art, top, bt, top - Vector3.UP * 0.4, 0.0, k)


static func _bib_parts(d: Dictionary, xf: Transform3D, sc: float) -> Array:
	"""[Kronen-Teile, Radius des Stamms] eines Bergtal-Baums (Teile der Bibliothek ohne Schnee) im Raum von xf"""
	var parts := []
	var trunk_r := 0.0
	for part in d["p"]:
		var typ := str(part[0])
		if str(part[7]) == "e8ecf0":
			continue                                           # snow on the branches
		var pos := Vector3(float(part[4]), float(part[5]), float(part[6]))
		var t: Transform3D = xf * Transform3D(Basis.from_euler(Vector3(deg_to_rad(float(part[8])), deg_to_rad(float(part[9])), deg_to_rad(float(part[10])))), pos)
		if typ == "k":
			parts.append({"t": t, "h": float(part[2]), "r": float(part[1]) * 1.08, "rx": 0.0, "ry": 0.0})
		elif typ == "s":
			parts.append({"t": t, "rx": float(part[1]) * sc * 1.1, "ry": float(part[2]) * 0.5 * sc * 1.1, "h": float(part[2]), "r": float(part[1])})
		elif typ == "c":
			trunk_r = maxf(trunk_r, maxf(float(part[1]), float(part[3])) * sc)
	return [parts, trunk_r if trunk_r > 0.0 else 0.03 * sc]


static func bib(bm_job: Dictionary, st: String, kind: String, items: Array, d: Dictionary, to_world: Transform3D, crown: ShaderMaterial, season: String, mmis := [], voll := {}) -> int:
	"""Bergtal (bib_berg.gd, MultiMesh-Bäume). Mit 3D-Bild (gfx, BERG_IMP): jeder Baum im ganzen Tal bekommt nah Äste und
	Nadeln (gemeinsame Netze, _netz) und fern das 3D-Bild; die Kegel / Kugeln (mmis = ihre sichtbaren MultiMeshes) werfen nur
	noch den Schatten; voll = Teile des belaubten Baums (die Lärche im Winter: gleiches Gerüst, kahl).
	Sonst wie vorher: Gerüst + Büschel nur nahe beim Schlafplatz, um die Kegel / Kugeln herum (Zwergsträucher)."""
	var art: String = {"spruce": "fichte", "larch": "laerche", "arve": "arve", "pine_shrub": "legfoehre", "dwarf_shrub": "alpenrose"}.get(kind, "")
	var ia: String = BERG_IMP.get(kind, "")
	var ii := imp_info(ia) if ia != "" and not bake else {}
	if art == "" or (art == "laerche" and season == "winter" and ii.is_empty()):
		return 0
	var bm := _bm(bm_job, st)
	if art == "alpenrose":
		bm["bluete"]["alpenrose"] = season == "sommer"
	if season == "winter":
		bm["schnee"] = true
	var n := 0
	if not ii.is_empty():
		for g: GeometryInstance3D in mmis:                 # the cones / balls: only their shadow (the far ones: nothing)
			if g.layers != 1:
				continue
			if g.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_OFF:
				g.visible = false
			else:
				g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
				g.material_override = schatten_mat()
		var k := _k(bm, crown)
		var mid := _mitte(_bib_parts(voll, Transform3D(), 1.0)[0])
		if st == "lite":                                       # only the pictures (Lite has no shadows of the trees: cones away)
			for g: GeometryInstance3D in mmis:
				if g.layers == 1:
					g.visible = false
			for e in items:
				var sc0 := float(e[2]) if e.size() > 2 else 1.0
				var xf0: Transform3D = to_world * Transform3D(Basis(Vector3.UP, float(e[1])).scaled(Vector3.ONE * sc0), e[0])
				_add_imp(bm, ia, xf0.origin, float(e[1]) + to_world.basis.get_euler().y, sc0, sc0, mid * sc0, k, CELL * 8.0)
				n += 1
			return n
		var netz: Dictionary = bm["netz"]
		if not netz.has(art):
			netz[art] = {"d": voll, "cells": {}}
		for e in items:
			var sc := float(e[2]) if e.size() > 2 else 1.0
			var xf: Transform3D = to_world * Transform3D(Basis(Vector3.UP, float(e[1])).scaled(Vector3.ONE * sc), e[0])
			_add_imp(bm, ia, xf.origin, float(e[1]) + to_world.basis.get_euler().y, sc, sc, mid * sc, k, CELL * 8.0)
			var key := _cell(bm, xf.origin, NETZ_CELL)
			if not netz[art]["cells"].has(key):
				netz[art]["cells"][key] = []
			netz[art]["cells"][key].append([xf, Color(k, 0, 0, 0)])
			n += 1
		return n
	var lim := nah(st) + 15.0
	for e in items:
		var p: Vector3 = e[0]
		var sc := float(e[2]) if e.size() > 2 else 1.0
		var xf: Transform3D = to_world * Transform3D(Basis(Vector3.UP, float(e[1])).scaled(Vector3.ONE * sc), p)
		if Vector2(xf.origin.x, xf.origin.z).length() > lim:
			continue                                           # the cards would be too far (collapse anyway)
		var bp := _bib_parts(d, xf, sc)
		if bp[0].is_empty():
			continue
		_grow(bm, art, st, xf, bp[0], crown, bp[1], {"no_imp": true})
		n += 1
	return n


# ---- gemeinsame Baum-Netze (Bergtal: Tausende Bäume, je Art NETZ_V verschiedene) -----------------------------------------
const NETZ_V := 3
const FALTE := 0.42                  # tan of the fold of a spray (about 23°)
static var falten := OS.get_environment("MW_BAEUME_FALTEN") != "0"   # (0 = flat cards, to compare the cost)
const NETZ_CELL := 64.0
static var _netze := {}              # "art|st|v" -> [Rinde ArrayMesh, Karten ArrayMesh]


static func _mitte(parts: Array) -> Vector3:
	var c := Vector3.ZERO
	for pt in parts:
		c += pt["t"].origin
	return c / maxf(1.0, parts.size())


static func _netz(art: String, st: String, v: int, d: Dictionary) -> Array:
	"""ein ganzer Baum als zwei Netze (Rinde, Karten) im eigenen Raum (Fuss im Nullpunkt, Grösse 1) – einmal pro Sitzung gebaut;
	CUSTOM0 = Mitte der Krone + Höhe, CUSTOM1 = Mitte der Karte (shaders/baum_karten.gdshader «netz»)"""
	var key := "%s|%s|%d" % [art, st, v]
	if _netze.has(key):
		return _netze[key]
	var bm := {"bark": {}, "cards": {}, "imp": {}, "crowns": [], "st": st, "bluete": {}, "netz": {}}
	var bp := _bib_parts(d, Transform3D(), 1.0)
	_grow(bm, art, st, Transform3D(), bp[0], null, bp[1], {"no_imp": true, "seed": v + 1})
	var B: Dictionary = bm["bark"].values()[0]
	var V := PackedVector3Array()
	var N := PackedVector3Array()
	var U := PackedVector2Array()
	var C0 := PackedFloat32Array()
	var C1 := PackedFloat32Array()
	var I := PackedInt32Array()
	for c in bm["cards"][art].values()[0]:
		var t: Transform3D = c[0]
		var o: Vector3 = t.origin
		var cu: Color = c[1]
		var b0 := V.size()
		if gfx and falten and (st == "hoch" or (b0 / 4) % 2 == 0):   # Normal: about every second spray (triangles), Hoch: all
			# round 2 («ganz nah»): a spray is folded along its axis, both sides drooping (two quads) - no flat boards
			var nz := t.basis.z.normalized()
			var xh := t.basis.x.normalized()
			var dn := -nz if nz.y > 0.15 else (nz if nz.y < -0.15 else nz * (1.0 if b0 % 16 < 8 else -1.0))
			var amt := t.basis.x.length() * 0.5 * FALTE
			for q in [Vector2(-0.5, 0.5), Vector2(0.0, 0.5), Vector2(0.5, 0.5), Vector2(-0.5, -0.5), Vector2(0.0, -0.5), Vector2(0.5, -0.5)]:
				var side := signf(q.x)
				V.append(o + t.basis.x * q.x + t.basis.y * q.y + dn * amt * absf(side))
				N.append((nz + xh * side * FALTE * nz.dot(-dn)).normalized())
				U.append(Vector2(q.x + 0.5, 0.5 - q.y))
				C0.append_array([o.x + cu.r, o.y + cu.g, o.z + cu.b, cu.a])
				C1.append_array([o.x, o.y, o.z, 0.0])
			I.append_array([b0, b0 + 1, b0 + 4, b0, b0 + 4, b0 + 3, b0 + 1, b0 + 2, b0 + 5, b0 + 1, b0 + 5, b0 + 4])
			continue
		for q in [Vector2(-0.5, 0.5), Vector2(0.5, 0.5), Vector2(0.5, -0.5), Vector2(-0.5, -0.5)]:
			V.append(o + t.basis.x * q.x + t.basis.y * q.y)
			N.append(t.basis.z.normalized())
			U.append(Vector2(q.x + 0.5, 0.5 - q.y))
			C0.append_array([o.x + cu.r, o.y + cu.g, o.z + cu.b, cu.a])
			C1.append_array([o.x, o.y, o.z, 0.0])
		I.append_array([b0, b0 + 1, b0 + 2, b0, b0 + 2, b0 + 3])
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = V
	arr[Mesh.ARRAY_NORMAL] = N
	arr[Mesh.ARRAY_TEX_UV] = U
	arr[Mesh.ARRAY_CUSTOM0] = C0
	arr[Mesh.ARRAY_CUSTOM1] = C1
	arr[Mesh.ARRAY_INDEX] = I
	var am := ArrayMesh.new()
	am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr, [], {},
			(Mesh.ARRAY_CUSTOM_RGBA_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT) | (Mesh.ARRAY_CUSTOM_RGBA_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM1_SHIFT))
	_netze[key] = [_bark_mesh(B), am]
	return _netze[key]


static func _bark_mesh(B: Dictionary) -> ArrayMesh:
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = B["v"]
	arr[Mesh.ARRAY_NORMAL] = B["n"]
	arr[Mesh.ARRAY_TEX_UV] = B["uv"]
	arr[Mesh.ARRAY_TEX_UV2] = B["uv2"]
	arr[Mesh.ARRAY_COLOR] = B["c"]
	arr[Mesh.ARRAY_CUSTOM0] = B["cu"]
	arr[Mesh.ARRAY_INDEX] = B["i"]
	var am := ArrayMesh.new()
	am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr, [], {},
			Mesh.ARRAY_CUSTOM_RGBA_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT)
	return am


# ---- in die Szene (von Flora._flush) -----------------------------------------------------------------------------------
static func flush(job: Dictionary, root: Node3D, sync: Node, noise: Texture2D) -> void:
	if not job.has("bm"):
		return
	var bm: Dictionary = job["bm"]
	var st: String = bm["st"]
	var d_near := nah(st) if st != "lite" else 0.0
	var mats := []
	var bark_m := ShaderMaterial.new()
	bark_m.shader = load("res://shaders/rinde.gdshader")
	bark_m.set_shader_parameter("noise_tex", noise)
	bark_m.set_shader_parameter("near_d", d_near)
	bark_m.set_shader_parameter("fine", 1.0 if st == "hoch" else 0.0)
	var fade := FADE if gfx else 0.0
	bark_m.set_shader_parameter("fade_band", fade)
	var bc := PackedColorArray()
	var bp := PackedColorArray()
	for a in RINDE_ARTEN:
		bc.append(RINDE[a])
		var v: Vector4 = RINDE_P[a]
		bp.append(Color(v.x, v.y, v.z, v.w))
	bark_m.set_shader_parameter("bark_cols", bc)
	bark_m.set_shader_parameter("bark_p", bp)
	var rt := rinde_tex() if st != "lite" else null
	if rt != null:
		var lg := PackedFloat32Array()
		for a in RINDE_ARTEN:
			lg.append(float(RINDE_LAGE.get(a, -1)))
		for a in RINDE_FOTO:
			bc[RINDE_ARTEN.find(a)] = RINDE_FOTO[a]
		bark_m.set_shader_parameter("bark_cols", bc)
		bark_m.set_shader_parameter("foto", 1.0)
		bark_m.set_shader_parameter("foto_tex", rt)
		bark_m.set_shader_parameter("foto_ref", PackedColorArray(RINDE_REF))
		bark_m.set_shader_parameter("foto_lage", lg)
	mats.append(bark_m)
	for key in bm["bark"]:
		var B: Dictionary = bm["bark"][key]
		if B["v"].is_empty():
			continue
		var mi := MeshInstance3D.new()
		mi.name = "rinde"
		mi.set_meta("flora_teil", "rinde")
		mi.mesh = _bark_mesh(B)
		mi.material_override = bark_m
		mi.layers = 1
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF   # the old trunks throw the shadow
		mi.visibility_range_end = d_near + CELL * 0.75
		root.add_child(mi)
	for art in bm["cards"]:
		var cm := _karten_mat(bm, art, st, noise, d_near, fade)
		mats.append(cm)
		for key in bm["cards"][art]:
			var list: Array = bm["cards"][art][key]
			_mm(root, "baum_karten", list, _quad(), cm, d_near + CELL * 0.75, 0.0)
	for art in bm["netz"]:                                     # Bergtal: whole trees as shared meshes, cells of 64 m
		var nm := _karten_mat(bm, art, st, noise, d_near, fade)
		nm.set_shader_parameter("netz", 1.0)
		mats.append(nm)
		var cells: Dictionary = bm["netz"][art]["cells"]
		for key: Vector2i in cells:
			var ms := _netz(art, st, posmod(key.x * 2 + key.y, NETZ_V), bm["netz"][art]["d"])
			_mm(root, "rinde", cells[key], ms[0], bark_m, d_near + NETZ_CELL * 0.75, 0.0)
			_mm(root, "baum_karten", cells[key], ms[1], nm, d_near + NETZ_CELL * 0.75, 0.0)
	for art in bm["imp"]:
		var im := ShaderMaterial.new()
		im.shader = load("res://shaders/baum_fern.gdshader")
		im.set_shader_parameter("noise_tex", noise)
		im.set_shader_parameter("near_d", d_near)
		var ii := imp_info(art)
		var berg := str(art).begins_with("berg_")
		var ra: String = {"berg_fichte": "fichte", "berg_laerche": "laerche", "berg_arve": "arve", "berg_legfoehre": "legfoehre"}.get(art, art)
		im.set_shader_parameter("bark_col", (RINDE_FOTO if gfx else RINDE).get(ra, RINDE.get(ra, RINDE["fichte"])))
		if not ii.is_empty():
			im.set_shader_parameter("imp", 1.0)
			var kahl: bool = art in IMP_KAHL and st != "lite" and ResourceLoader.exists("res://texturen/baum_imp_%s_kahl.webp" % art) \
					and ResourceLoader.exists("res://texturen/baum_imp_%s_kahl_n.webp" % art)
			if kahl:                                           # summer / bare pictures: sync_group sets what the season needs
				var ks := {}
				for key in bm["imp"][art]:
					for e in bm["imp"][art][key]:
						ks[clampi(int((e[1] as Color).a + 0.5), 0, 15)] = true
				im.set_meta("kahl_art", art)
				im.set_meta("kahl_ks", ks.keys())
				im.set_shader_parameter("kahl_da", 1.0)
			else:
				im.set_shader_parameter("imp_tex", load("res://texturen/baum_imp_%s.webp" % art))
			if kahl:
				pass
			elif st == "lite" or not ResourceLoader.exists("res://texturen/baum_imp_%s_n.webp" % art):   # (Web-Paket «lite»: no normal pictures)
				im.set_shader_parameter("einfach", 1.0)
			else:
				im.set_shader_parameter("imp_nrm", load("res://texturen/baum_imp_%s_n.webp" % art))
			im.set_shader_parameter("size", Vector2(float(ii["w"]), float(ii["h"])))
			im.set_shader_parameter("mid", float(ii["mid"]))
			im.set_shader_parameter("px_h", float(ii.get("px", 192)))
			im.set_shader_parameter("na", float(IMP_NA))
			im.set_shader_parameter("ne", float(IMP_NE))
			im.set_shader_parameter("elev", IMP_ELEV)
			im.set_shader_parameter("fade_band", fade if st != "lite" else 0.0)
			im.set_shader_parameter("schnee", 1.0 if bm.get("schnee", false) else 0.0)
		else:
			im.set_shader_parameter("imp_tex", load("res://texturen/flora_fern_%s.png" % art) if ResourceLoader.exists("res://texturen/flora_fern_%s.png" % art) else tex(art))
			im.set_shader_parameter("size", FERN[art])
		mats.append(im)
		for key in bm["imp"][art]:
			# Bergtal: big groups (256 m), visible much further than the cones were (480 m; only two triangles per tree); scenes: from a bit before NAH on
			_mm(root, "baum_fern", bm["imp"][art][key], _imp(), im, (LITE_WEIT if st == "lite" else 1100.0) if berg else 0.0,
					0.0 if berg else maxf(0.0, d_near - CELL * 1.5 - fade))
	sync.groups.append([bm["crowns"], mats])
	sync_group([bm["crowns"], mats])


static func _karten_mat(bm: Dictionary, art: String, st: String, noise: Texture2D, d_near: float, fade: float) -> ShaderMaterial:
	"""Material der Blatt- / Nadel-Karten einer Art"""
	var cm := ShaderMaterial.new()
	cm.shader = load("res://shaders/baum_karten.gdshader")
	cm.set_shader_parameter("noise_tex", noise)
	cm.set_shader_parameter("near_d", d_near)
	cm.set_shader_parameter("backlight_k", 0.25 if st == "hoch" else 0.15)
	cm.set_shader_parameter("twig_col", RINDE.get(art, RINDE["hasel"]))
	cm.set_shader_parameter("conifer", 1.0 if art in NADEL or art == "thuja" else 0.0)
	cm.set_shader_parameter("bluete_col", BLUETE.get(art, Color(0.8, 0.8, 0.8)))
	cm.set_shader_parameter("bluete_an", 1.0 if bm["bluete"].get(art, true) else 0.0)
	cm.set_shader_parameter("fade_band", fade)
	var ft := foto(art)
	if ft == null:
		cm.set_shader_parameter("leaf_tex", tex(TEX_OF.get(art, art)))   # drawn in code (Pi package without texturen/)
	else:
		cm.set_shader_parameter("foto", 1.0)
		cm.set_shader_parameter("foto_tex", ft)
		var rc: Color = FOTO_REF.get(TEX_OF.get(art, art), Color(0.1, 0.13, 0.03))
		cm.set_shader_parameter("foto_ref", rc.linear_to_srgb())     # source_color: as the crown colours
		cm.set_shader_parameter("schnee", 1.0 if bm.get("schnee", false) else 0.0)
	return cm


static func _mm(root: Node3D, nm: String, list: Array, mesh: Mesh, mat: Material, vis_end: float, vis_begin: float) -> void:
	if list.is_empty():
		return
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_custom_data = true
	mm.mesh = mesh
	mm.instance_count = list.size()
	var lo := Vector3(INF, INF, INF)
	var hi := -lo
	for i in range(list.size()):
		mm.set_instance_transform(i, list[i][0])
		mm.set_instance_custom_data(i, list[i][1])
		lo = lo.min(list[i][0].origin)
		hi = hi.max(list[i][0].origin)
	var mmi := MultiMeshInstance3D.new()
	mmi.name = nm
	mmi.set_meta("flora_teil", nm)
	mmi.multimesh = mm
	mmi.material_override = mat
	mmi.layers = 1
	mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mmi.custom_aabb = AABB(lo - Vector3(4, 2, 4), hi - lo + Vector3(8, 22, 8))
	if vis_end > 0.0:
		mmi.visibility_range_end = vis_end
	if vis_begin > 0.0:
		mmi.visibility_range_begin = vis_begin
	root.add_child(mmi)


static var _q: QuadMesh = null


static func _quad() -> QuadMesh:
	if _q == null:
		_q = QuadMesh.new()
		_q.size = Vector2(1, 1)
	return _q


static func _imp() -> ArrayMesh:
	"""Viereck für das Ferne-Bild: x -0.5 .. 0.5, y 0 .. 1 (der Shader dreht es zur Kamera)"""
	if _imp_mesh == null:
		var arr := []
		arr.resize(Mesh.ARRAY_MAX)
		arr[Mesh.ARRAY_VERTEX] = PackedVector3Array([Vector3(-0.5, 0, 0), Vector3(0.5, 0, 0), Vector3(0.5, 1, 0), Vector3(-0.5, 1, 0)])
		arr[Mesh.ARRAY_NORMAL] = PackedVector3Array([Vector3.BACK, Vector3.BACK, Vector3.BACK, Vector3.BACK])
		arr[Mesh.ARRAY_TEX_UV] = PackedVector2Array([Vector2(0, 1), Vector2(1, 1), Vector2(1, 0), Vector2(0, 0)])
		arr[Mesh.ARRAY_INDEX] = PackedInt32Array([0, 2, 1, 0, 3, 2])
		_imp_mesh = ArrayMesh.new()
		_imp_mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
		_imp_mesh.custom_aabb = AABB(Vector3(-6, -2, -6), Vector3(12, 16, 12))   # 3D picture: centred, turns to the camera
	return _imp_mesh


static func _imp_bilder(im: ShaderMaterial, states: PackedColorArray) -> void:
	"""Ferne-Bild mit Winterbild: nur die Bilder im Speicher halten, die «bare» gerade braucht (0 = Sommer, 1 = kahl, dazwischen beide)"""
	var lo := 1.0
	var hi := 0.0
	for k: int in im.get_meta("kahl_ks"):
		lo = minf(lo, states[k].r)
		hi = maxf(hi, states[k].r)
	var want := (1 if lo < 0.995 else 0) + (2 if hi > 0.005 else 0)      # the same limits as in baum_fern.gdshader
	if int(im.get_meta("kahl_ist", 0)) == want:
		return
	im.set_meta("kahl_ist", want)
	var p: String = "res://texturen/baum_imp_%s" % im.get_meta("kahl_art")
	im.set_shader_parameter("imp_tex", load(p + ".webp") if want & 1 else null)
	im.set_shader_parameter("imp_nrm", load(p + "_n.webp") if want & 1 else null)
	im.set_shader_parameter("imp_kahl", load(p + "_kahl.webp") if want & 2 else null)
	im.set_shader_parameter("imp_kahl_n", load(p + "_kahl_n.webp") if want & 2 else null)


# ---- Abgleich (Flora-Knoten, jede Viertelsekunde) ----------------------------------------------------------------------
const GLOBAL := ["wind", "cloud_amt", "cloud_off", "gust_amt", "dir"]


static func sync_group(g: Array) -> void:
	var crowns: Array = g[0]
	if crowns.is_empty():
		return
	var cols := PackedColorArray()
	var states := PackedColorArray()
	cols.resize(16)
	states.resize(16)
	for i in range(mini(16, crowns.size())):
		var c: ShaderMaterial = crowns[i]
		if c == null:
			continue
		var cv = c.get_shader_parameter("color")
		cols[i] = cv if cv != null else Color(0.2, 0.4, 0.15)                      # sRGB, like the crown (source_color in the shaders)
		var b = c.get_shader_parameter("bare")
		var bl = c.get_shader_parameter("blossom")
		if c.get_meta("kahl", false):
			b = 1.0                                              # Bergtal: the larch in winter
		states[i] = Color(float(b) if b != null else 0.0, float(bl) if bl != null else 0.0, 0, 0)
	var c0: ShaderMaterial = crowns[0]
	for m in g[1]:
		var sm := m as ShaderMaterial
		if sm.has_meta("kahl_art"):
			_imp_bilder(sm, states)                              # before the new state: the picture is there when it is needed
		sm.set_shader_parameter("cols", cols)
		sm.set_shader_parameter("states", states)
		for kk in GLOBAL:
			var v = c0.get_shader_parameter(kk)
			if v != null:
				sm.set_shader_parameter(kk, v)


# ---- Zweig-Bilder (im Code gezeichnet, einmal pro Sitzung) -------------------------------------------------------------
## R = Helligkeit, G = 1 Blatt / Nadel, 0 Zweig, A = Deckung. Fuss des Zweigs unten in der Mitte (Ansatz am Ast).
static func tex(art: String) -> ImageTexture:
	if _tex.has(art):
		return _tex[art]
	var img := Image.create(256, 256, false, Image.FORMAT_RGBA8)
	img.fill(Color(0.5, 1.0, 0.0, 0.0))
	var r := RandomNumberGenerator.new()
	r.seed = 1200 + maxi(0, RINDE_ARTEN.find(art)) + (50 if art == "tanne" else 0)
	match art:
		"fichte":
			_draw_fichte(img, r)
		"tanne":
			_draw_tanne(img, r)
		"laerche":
			_draw_laerche(img, r)
		"ahorn":
			_draw_ahorn(img, r)
		"esche", "holunder":
			_draw_fieder(img, r, art == "holunder")
		"alpenrose", "liguster":
			_draw_klein(img, r, art == "alpenrose")
		"obst":
			_draw_laub(img, r, "obst")
		"kiefer":
			_draw_kiefer(img, r)
		"hasel":
			_draw_laub(img, r, "hasel")
		"birke":
			_draw_birke(img, r)
		"eiche":
			_draw_laub(img, r, "eiche")
		_:
			_draw_laub(img, r, "buche")
	_bleed(img)
	img.generate_mipmaps()
	var t := ImageTexture.create_from_image(img)
	_tex[art] = t
	return t


static func _px(img: Image, x: int, y: int, g: float, leaf: float, bl := 0.0) -> void:
	if x >= 0 and y >= 0 and x < img.get_width() and y < img.get_height():
		img.set_pixel(x, y, Color(clampf(g, 0.0, 1.0), leaf, bl, 1.0))


static func _line(img: Image, a: Vector2, b: Vector2, w: float, g: float, leaf: float) -> void:
	var n := int(a.distance_to(b)) + 1
	for i in range(n + 1):
		var p := a.lerp(b, float(i) / n)
		var rr := int(ceil(w * 0.5))
		for dy in range(-rr, rr + 1):
			for dx in range(-rr, rr + 1):
				if dx * dx + dy * dy <= w * w * 0.25 + 0.3:
					_px(img, int(p.x) + dx, int(p.y) + dy, g, leaf)


static func _draw_fichte(img: Image, r: RandomNumberGenerator) -> void:
	"""Fichtenzweig: Hauptzweig vom Fuss nach oben, Seitenzweige gefiedert, Nadeln rundum (vorne heller)"""
	var base := Vector2(128, 252)
	var tip := Vector2(128 + r.randf_range(-10, 10), 14)
	var side_pts := []
	var n := 9
	for i in range(n):
		var u := lerpf(0.12, 0.92, float(i) / (n - 1))
		var p := base.lerp(tip, u)
		for sd in [-1.0, 1.0]:
			var ln := lerpf(105.0, 35.0, u) * r.randf_range(0.8, 1.05)
			var ang: float = -PI / 2 + sd * r.randf_range(0.75, 1.05)
			side_pts.append([p, p + Vector2(cos(ang), sin(ang)) * ln])
	var segs := [[base, tip]]
	segs.append_array(side_pts)
	for sg in segs:                                            # needles first (behind), the twigs on top
		var a: Vector2 = sg[0]
		var b: Vector2 = sg[1]
		var dirv := (b - a).normalized()
		var L := a.distance_to(b)
		var steps := int(L / 1.6)
		for s in range(steps):
			var u := float(s) / steps
			var p := a.lerp(b, u)
			var nl := lerpf(13.0, 7.0, u) * (1.0 if sg == segs[0] else 0.85)
			for sd in [-1.0, 1.0, -0.5, 0.5]:
				var na: float = dirv.angle() + sd * r.randf_range(0.9, 1.35)
				var g := r.randf_range(0.55, 1.0) * (0.85 if absf(sd) < 1.0 else 1.0)
				for t in range(int(nl * (0.75 if absf(sd) < 1.0 else 1.0))):
					var q := p + Vector2(cos(na), sin(na)) * t
					_px(img, int(q.x), int(q.y), g * (0.8 + 0.2 * t / nl), 1.0)
	for sg in segs:
		_line(img, sg[0], sg[1], 2.2 if sg == segs[0] else 1.4, 0.42, 0.0)


static func _leaf(img: Image, c: Vector2, ang: float, ln: float, wd: float, shade: float, serr: float, round_k: float, lobes := 0.0) -> void:
	"""ein Blatt (Grauwert): Stielansatz bei c, Spitze vorne, Rand gezähnt (serr), Seitennerven"""
	var dirv := Vector2(cos(ang), sin(ang))
	var nrm := Vector2(-dirv.y, dirv.x)
	var rr := int(ceil(ln)) + 2
	var sz := img.get_size()
	for y in range(maxi(0, int(c.y) - rr), mini(sz.y, int(c.y) + rr)):
		for x in range(maxi(0, int(c.x) - rr), mini(sz.x, int(c.x) + rr)):
			var d := Vector2(x, y) - c
			var u := d.dot(dirv) / ln
			var v := d.dot(nrm)
			if u < 0.0 or u > 1.0:
				continue
			var half := wd * 0.5 * pow(sin(PI * pow(u, round_k)), 0.8)
			half *= 1.0 - serr * (0.5 + 0.5 * sin(u * 70.0))                 # teeth
			if lobes > 0.0:
				half *= 0.55 + 0.45 * absf(sin(u * PI * lobes))              # oak: round lobes
			if absf(v) > half:
				continue
			var vein := absf(fposmod(u * 9.0 - absf(v) / maxf(wd, 1.0) * 5.0, 1.0) - 0.5) < 0.08
			var g := shade * (0.8 + 0.25 * (absf(v) / maxf(half, 0.01)))
			if absf(v) < 0.8 or vein:
				g = minf(1.0, g * 1.18)
			_px(img, x, y, g, 1.0)


static func _draw_laub(img: Image, r: RandomNumberGenerator, art: String) -> void:
	"""Laubzweig: Zweig vom Fuss nach oben, Blätter wechselständig (Buche: oval, glatt; Hasel: rund, gezähnt;
	Eiche: gelappt, an den Zweigenden gehäuft)"""
	var hasel := art == "hasel"
	var eiche := art == "eiche"
	var twigs := []
	var base := Vector2(128, 252)
	var main_tip := Vector2(128 + r.randf_range(-18, 18), 20)
	twigs.append([base, main_tip])
	for i in range(2):
		var u := 0.35 + 0.25 * i
		var p := base.lerp(main_tip, u)
		var sd := -1.0 if i == 0 else 1.0
		twigs.append([p, p + Vector2(sd * r.randf_range(70, 95), -r.randf_range(70, 100))])
	var leaves := []
	for tw in twigs:
		var a: Vector2 = tw[0]
		var b: Vector2 = tw[1]
		var n := 5 if hasel else (6 if eiche else 7)
		for j in range(n):
			var u := lerpf(0.55 if eiche else 0.25, 1.0, float(j) / (n - 1))
			var p := a.lerp(b, u)
			var sd: float = 1.0 if j % 2 == 0 else -1.0
			var ang: float = (b - a).angle() + sd * r.randf_range(0.6, 1.0) * (1.4 if eiche else 1.0)
			if j == n - 1:
				ang = (b - a).angle()
			var ln := r.randf_range(52, 62) if hasel else (r.randf_range(50, 62) if eiche else r.randf_range(40, 50))
			var wd := ln * (0.85 if hasel else (0.62 if eiche else 0.58))
			leaves.append([p, ang, ln, wd, r.randf_range(0.6, 1.0)])
	for tw in twigs:
		_line(img, tw[0], tw[1], 2.2, 0.4, 0.0)
	leaves.sort_custom(func(x, y): return x[4] < y[4])      # darker ones behind
	for lf in leaves:
		_leaf(img, lf[0], lf[1], lf[2], lf[3], lf[4], 0.12 if hasel else (0.06 if art == "obst" else 0.015), 0.55 if hasel else (1.0 if eiche else 0.8), 4.5 if eiche else 0.0)


static func _draw_birke(img: Image, r: RandomNumberGenerator) -> void:
	"""Birkenzweig: dünne, überhängende Zweige (Fuss oben am Bild wäre falsch: der Fuss bleibt unten, die Karte hängt),
	kleine dreieckige, gezähnte Blätter"""
	var leaves := []
	var twigs := []
	for t in range(3):
		var a := Vector2(128 + (t - 1) * 30, 252)
		var pts := [a]
		var ang := -PI / 2 + (t - 1) * 0.35
		for q in range(6):
			ang += r.randf_range(-0.15, 0.15)
			pts.append(pts[-1] + Vector2(cos(ang), sin(ang)) * r.randf_range(34, 42))
		twigs.append(pts)
		for q in range(1, pts.size()):
			for side in [-1.0, 1.0]:
				var p: Vector2 = (pts[q - 1] as Vector2).lerp(pts[q], r.randf_range(0.2, 0.9))
				var la: float = ang + side * r.randf_range(0.5, 1.1)
				leaves.append([p, la, r.randf_range(24, 32), r.randf_range(17, 22), r.randf_range(0.6, 1.0)])
	for pts in twigs:
		for q in range(1, pts.size()):
			_line(img, pts[q - 1], pts[q], 1.6, 0.3, 0.0)
	leaves.sort_custom(func(x, y): return x[4] < y[4])
	for lf in leaves:
		_leaf(img, lf[0], lf[1], lf[2], lf[3], lf[4], 0.1, 0.45)


static func _draw_kiefer(img: Image, r: RandomNumberGenerator) -> void:
	"""Kiefernzweig: kurze, kräftige Triebe, am Ende dichte Pinsel aus Nadeln nach vorne und zur Seite (Büschel-Ballen)"""
	for t in range(4):
		var a := Vector2(128 + (t - 1.5) * 26, 252)
		var b := Vector2(128 + (t - 1.5) * 60 + r.randf_range(-12, 12), r.randf_range(70, 120))
		_line(img, a, b, 2.6, 0.38, 0.0)
		var dirv := (b - a).normalized()
		for q in range(90):                                    # the brush: needles from the last third, fanning out
			var u := r.randf_range(0.55, 1.0)
			var p := a.lerp(b, u)
			var na: float = dirv.angle() + r.randf_range(-1.3, 1.3) * (0.4 + 0.6 * u)
			var nl := r.randf_range(26, 44)
			var g := r.randf_range(0.5, 1.0)
			for k2 in range(int(nl)):
				var pp := p + Vector2(cos(na), sin(na)) * k2
				_px(img, int(pp.x), int(pp.y), g * (0.75 + 0.25 * k2 / nl), 1.0)
				_px(img, int(pp.x) + 1, int(pp.y), g * (0.7 + 0.25 * k2 / nl), 1.0)   # 2 px: stays in the small mipmaps


static func _draw_tanne(img: Image, r: RandomNumberGenerator) -> void:
	"""Tannenzweig: flach, Seitenzweige in einer Ebene, kurze breite Nadeln in zwei Reihen (gescheitelt), dunkel"""
	var base := Vector2(128, 252)
	var tip := Vector2(128 + r.randf_range(-8, 8), 16)
	var segs := [[base, tip]]
	for i in range(8):
		var u := lerpf(0.15, 0.9, float(i) / 7)
		var p := base.lerp(tip, u)
		for sd in [-1.0, 1.0]:
			var ln := lerpf(95.0, 30.0, u) * r.randf_range(0.85, 1.05)
			var ang: float = -PI / 2 + sd * r.randf_range(0.9, 1.15)
			segs.append([p, p + Vector2(cos(ang), sin(ang)) * ln])
	for sg in segs:
		var a: Vector2 = sg[0]
		var b: Vector2 = sg[1]
		var dirv := (b - a).normalized()
		var steps := int(a.distance_to(b) / 2.0)
		for s2 in range(steps):
			var p := a.lerp(b, float(s2) / steps)
			for sd in [-1.0, 1.0]:
				var na: float = dirv.angle() + sd * r.randf_range(1.35, 1.6)
				var g := r.randf_range(0.5, 0.85)
				for t in range(10):
					var q := p + Vector2(cos(na), sin(na)) * t
					_px(img, int(q.x), int(q.y), g * (0.85 + 0.15 * t / 10.0), 1.0)
					_px(img, int(q.x) + 1, int(q.y), g * 0.8, 1.0)
	for sg in segs:
		_line(img, sg[0], sg[1], 2.0 if sg == segs[0] else 1.4, 0.45, 0.0)


static func _draw_laerche(img: Image, r: RandomNumberGenerator) -> void:
	"""Lärchenzweig: hängende Langtriebe mit Kurztrieben = kleine Nadel-Rosetten (weich, hellgrün)"""
	for t in range(3):
		var a := Vector2(128 + (t - 1) * 34, 252)
		var b := a + Vector2((t - 1) * 40 + r.randf_range(-15, 15), -r.randf_range(170, 225))
		_line(img, a, b, 1.6, 0.4, 0.0)
		var n := 9
		for q in range(n):
			var c: Vector2 = a.lerp(b, lerpf(0.15, 1.0, float(q) / (n - 1))) + Vector2(r.randf_range(-6, 6), 0)
			for k2 in range(22):
				var na := r.randf() * TAU
				var nl := r.randf_range(9, 16)
				var g := r.randf_range(0.65, 1.0)
				for j in range(int(nl)):
					var pp := c + Vector2(cos(na), sin(na)) * j
					_px(img, int(pp.x), int(pp.y), g, 1.0)


static func _palm(img: Image, c: Vector2, ang: float, sz: float, shade: float) -> void:
	"""ein Ahornblatt: fünf spitze Lappen, Nerven von der Mitte, Stiel bei c"""
	var ctr := c + Vector2(cos(ang), sin(ang)) * sz * 0.45
	var rr := int(ceil(sz)) + 2
	for y in range(maxi(0, int(ctr.y) - rr), mini(img.get_height(), int(ctr.y) + rr)):
		for x in range(maxi(0, int(ctr.x) - rr), mini(img.get_width(), int(ctr.x) + rr)):
			var d := Vector2(x, y) - ctr
			var th := wrapf(d.angle() - ang, -PI, PI)
			if absf(th) > PI * 0.86:
				continue                                         # the notch at the stalk
			var lobe := pow(absf(cos(th * 2.5)), 0.7)
			var R := sz * (0.38 + 0.62 * lobe) * (1.0 - 0.25 * absf(th) / PI)
			var dl := d.length()
			if dl > R:
				continue
			var g := shade * (0.82 + 0.2 * dl / maxf(R, 1.0))
			if lobe > 0.97:
				g = minf(1.0, g * 1.15)                          # the main veins
			_px(img, x, y, g, 1.0)


static func _draw_ahorn(img: Image, r: RandomNumberGenerator) -> void:
	"""Ahornzweig: gegenständige, langgestielte, fünflappige Blätter"""
	var base := Vector2(128, 252)
	var tip := Vector2(128 + r.randf_range(-12, 12), 40)
	_line(img, base, tip, 2.4, 0.4, 0.0)
	var leaves := []
	for i in range(4):
		var p := base.lerp(tip, lerpf(0.3, 1.0, float(i) / 3))
		for sd in [-1.0, 1.0]:
			var ang: float = -PI / 2 + sd * r.randf_range(0.7, 1.2)
			var stalk := p + Vector2(cos(ang), sin(ang)) * r.randf_range(14, 24)
			_line(img, p, stalk, 1.4, 0.5, 0.0)
			leaves.append([stalk, ang, r.randf_range(34, 44), r.randf_range(0.6, 1.0)])
	leaves.sort_custom(func(x, y): return x[3] < y[3])
	for lf in leaves:
		_palm(img, lf[0], lf[1], lf[2], lf[3])


static func _draw_fieder(img: Image, r: RandomNumberGenerator, holunder: bool) -> void:
	"""gefiederte Blätter (Esche: 4–5 schmale Paare + Endblatt; Holunder: 2–3 breite, gezähnte Paare) und beim Holunder
	eine Dolde roter Beeren (Blau-Kanal: Farbe aus BLUETE)"""
	var base := Vector2(128, 252)
	for f in range(3):
		var a := base + Vector2((f - 1) * 18, 0)
		var ang: float = -PI / 2 + (f - 1) * 0.55 + r.randf_range(-0.1, 0.1)
		var L := r.randf_range(170, 215) * (0.85 if holunder else 1.0)
		var b := a + Vector2(cos(ang), sin(ang)) * L
		_line(img, a, b, 1.6, 0.45, 0.0)
		var pairs := 3 if holunder else 5
		for q in range(pairs):
			var u := lerpf(0.3, 0.9, float(q) / maxf(1, pairs - 1))
			var p := a.lerp(b, u)
			for sd in [-1.0, 1.0]:
				var la: float = ang + sd * r.randf_range(0.9, 1.2)
				_leaf(img, p, la, r.randf_range(38, 46) if holunder else r.randf_range(34, 40), 18.0 if holunder else 12.0,
						r.randf_range(0.6, 1.0), 0.09 if holunder else 0.04, 0.7)
		_leaf(img, b - Vector2(cos(ang), sin(ang)) * 4.0, ang, 36.0, 15.0 if holunder else 12.0, r.randf_range(0.7, 1.0), 0.05, 0.7)
	if holunder:
		var c := Vector2(128 + r.randf_range(-20, 20), 60)
		for k2 in range(70):                                  # the umbel of berries
			var pp := c + Vector2.from_angle(r.randf() * TAU) * r.randf_range(0.0, 26.0)
			for dy in range(-3, 4):
				for dx in range(-3, 4):
					if dx * dx + dy * dy <= 8:
						_px(img, int(pp.x) + dx, int(pp.y) + dy, r.randf_range(0.6, 1.0) * (1.0 - (dx * dx + dy * dy) / 16.0), 1.0, 1.0)


static func _draw_klein(img: Image, r: RandomNumberGenerator, alpenrose: bool) -> void:
	"""kleine, schmale, ledrige Blätter dicht an kurzen Trieben (Liguster; Alpenrose rostrot unten, mit Blütendolden)"""
	for t in range(4):
		var a := Vector2(128 + (t - 1.5) * 30, 252)
		var ang: float = -PI / 2 + (t - 1.5) * 0.35
		var b := a + Vector2(cos(ang), sin(ang)) * r.randf_range(150, 210)
		_line(img, a, b, 1.8, 0.4, 0.0)
		var n := 12
		for q in range(n):
			var u := lerpf(0.3, 1.0, float(q) / (n - 1))
			if alpenrose:
				u = lerpf(0.55, 1.0, float(q) / (n - 1))       # the leaves crowded at the end of the shoot
			var p := a.lerp(b, u)
			var la: float = ang + (1.0 if q % 2 == 0 else -1.0) * r.randf_range(0.5, 1.1)
			_leaf(img, p, la, r.randf_range(26, 34), r.randf_range(10, 13), r.randf_range(0.55, 1.0), 0.0, 0.7)
		if alpenrose:
			for k2 in range(9):                                 # a cluster of funnel flowers at the tip
				var pp := b + Vector2.from_angle(r.randf() * TAU) * r.randf_range(2.0, 16.0)
				for dy in range(-5, 6):
					for dx in range(-5, 6):
						if dx * dx + dy * dy <= 22:
							_px(img, int(pp.x) + dx, int(pp.y) + dy, r.randf_range(0.7, 1.0) * (1.0 - (dx * dx + dy * dy) / 40.0), 1.0, 1.0)


static func _bleed(img: Image) -> void:
	"""Farbe unter den durchsichtigen Pixeln = Nachbar (keine dunklen Ränder in den kleinen Mipmaps); Deckung bleibt 0"""
	var w := img.get_width()
	var h := img.get_height()
	var done := PackedByteArray()
	done.resize(w * h)
	for y in range(h):
		for x in range(w):
			done[y * w + x] = 1 if img.get_pixel(x, y).a > 0.0 else 0
	for it in range(3):
		var src := img.duplicate() as Image
		var now := done.duplicate()
		for y in range(h):
			for x in range(w):
				if done[y * w + x] != 0:
					continue
				for o in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
					var q: Vector2i = Vector2i(x, y) + o
					if q.x >= 0 and q.y >= 0 and q.x < w and q.y < h and done[q.y * w + q.x] != 0:
						var c := src.get_pixel(q.x, q.y)
						img.set_pixel(x, y, Color(c.r, c.g, c.b, 0.0))
						now[y * w + x] = 1
						break
		done = now
