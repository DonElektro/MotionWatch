extends RefCounted
## Häuser (Nr. haeuser-1): Dorf und Platz von aussen: Bungalow, Wohnhaus, Bäckerei, Kiosk, Sanitärgebäude, gebaut mit haeuser_netz.gd.
## Masse, Türen, Dachlage und Platz wie in bib_objekte.gd (_k_bungalow, _k_house, _k_bakery, _k_kiosk, _k_sanitary): Ursprung am Boden
## in der Mitte, vorn und Tür = +z. baue(art, q, stufe) -> Netz-Objekt oder null. q wie in der Bibliothek, dazu «saat» 0 … 1 und «schnee» (m).
## Wohnhaus nach saat: unter 1/3 Putz, bis 2/3 Putz mit Holz oben (mit Balkon), darüber Riegel. Schildtafeln sind leer, den Text setzt der Simulator.

const Netz = preload("res://scripts/haeuser_netz.gd")

const ARTEN := ["bungalow", "house", "bakery", "kiosk", "sanitary"]
const LADEN := ["3f7550", "94392c", "557a98", "5b4632", "6f8a86", "8a8f6a"]       # grün, rot, blau, braun, graublau, oliv
const PUTZFARBEN := ["f1e8d6", "ecd6a4", "e6c0a2", "d3dac6", "d2dbe0", "ebe5dc"]  # creme, gelb, lachs, grüngrau, blaugrau, hell
const SCHNEEWEISS := "f4f7fb"
const FUGE := "a39c90"

const ANSICHTEN := {
	"bungalow_vorn": ["bungalow", {"saat": 0.0, "chimney": true}, Vector3(6.5, 2.3, 13.0), Vector3(0.0, 1.9, 2.0), 42.0, "tag", 2],
	"bungalow_hinten": ["bungalow", {"saat": 0.45, "col": "d8c09a", "roof": "3a3a3e", "chimney": true, "porch": false}, Vector3(-8.5, 6.5, -10.0), Vector3(0.0, 1.9, 0.0), 42.0, "tag", 2],
	"bungalow_winter": ["bungalow", {"saat": 0.7, "col": "8a6a4a", "schnee": 0.2}, Vector3(-5.5, 2.0, 12.5), Vector3(0.0, 1.9, 2.0), 42.0, "abend", 2, [[Vector3(2.02, 2.4, 4.4), 5.0, 1.0]]],
	"bungalow_fern": ["bungalow", {"saat": 0.0, "chimney": true}, Vector3(6.5, 2.3, 13.0), Vector3(0.0, 1.9, 2.0), 42.0, "tag", 0],
	"bungalow_mittel": ["bungalow", {"saat": 0.0, "chimney": true}, Vector3(6.5, 2.3, 13.0), Vector3(0.0, 1.9, 2.0), 42.0, "tag", 1],
	"haus_putz": ["house", {"saat": 0.12, "w": 9.0, "d": 9.0, "floors": 2, "col": "f0e8d8", "roof": "4a4a4e"}, Vector3(9.0, 2.6, 16.0), Vector3(0.0, 3.8, 0.5), 45.0, "tag", 2],
	"haus_holz": ["house", {"saat": 0.45, "w": 8.5, "d": 8.0, "floors": 2, "col": "e8dcc4", "roof": "6a3a2a", "smoke": true}, Vector3(-8.5, 2.6, 15.5), Vector3(0.0, 3.8, 0.5), 45.0, "tag", 2],
	"haus_riegel": ["house", {"saat": 0.75, "w": 10.0, "d": 9.0, "floors": 3, "col": "e8dcc4"}, Vector3(11.0, 3.0, 19.0), Vector3(0.0, 5.0, 0.5), 46.0, "tag", 2],
	"haus_holz3": ["house", {"saat": 0.6, "w": 10.0, "d": 9.0, "floors": 3}, Vector3(11.0, 3.0, 19.0), Vector3(0.0, 5.0, 0.5), 46.0, "tag", 2],
	"haus_klein": ["house", {"saat": 0.9, "w": 8.0, "d": 7.0, "floors": 1}, Vector3(8.0, 2.4, 13.0), Vector3(0.0, 2.4, 0.5), 44.0, "tag", 2],
	"haus_klein_holz": ["house", {"saat": 0.4, "w": 8.0, "d": 7.0, "floors": 1}, Vector3(8.0, 2.4, 13.0), Vector3(0.0, 2.4, 0.5), 44.0, "tag", 2],
	"haus_hinten": ["house", {"saat": 0.75, "w": 8.0, "d": 7.0, "floors": 2, "col": "c8b898"}, Vector3(-10.0, 9.5, -12.0), Vector3(0.0, 3.6, 0.0), 45.0, "tag", 2],
	"haus_winter": ["house", {"saat": 0.80, "w": 8.5, "d": 8.0, "floors": 2, "schnee": 0.22}, Vector3(-8.5, 2.6, 15.5), Vector3(0.0, 3.8, 0.5), 45.0, "abend", 2, [[Vector3(2.1, 2.2, 4.7), 5.0, 1.0]]],
	"haus_mittel": ["house", {"saat": 0.75, "w": 10.0, "d": 9.0, "floors": 3, "col": "e8dcc4"}, Vector3(11.0, 3.0, 19.0), Vector3(0.0, 5.0, 0.5), 46.0, "tag", 1],
	"haus_fern": ["house", {"saat": 0.75, "w": 10.0, "d": 9.0, "floors": 3, "col": "e8dcc4"}, Vector3(11.0, 3.0, 19.0), Vector3(0.0, 5.0, 0.5), 46.0, "tag", 0],
	"baeckerei_vorn": ["bakery", {"saat": 0.1, "w": 9.0, "d": 8.0, "text": "Bäckerei"}, Vector3(6.5, 2.2, 14.5), Vector3(0.0, 3.3, 1.0), 47.0, "tag", 2],
	"baeckerei_nah": ["bakery", {"saat": 0.1, "w": 9.0, "d": 8.0}, Vector3(-0.4, 1.65, 8.0), Vector3(-1.2, 1.5, 3.5), 55.0, "tag", 2],
	"baeckerei_winter": ["bakery", {"saat": 0.7, "w": 9.0, "d": 7.0, "schnee": 0.2}, Vector3(-6.0, 2.2, 13.5), Vector3(0.0, 3.3, 1.0), 48.0, "abend", 2, [[Vector3(-1.0, 2.2, 4.6), 5.0, 0.8]]],
	"baeckerei_mittel": ["bakery", {"saat": 0.1, "w": 9.0, "d": 8.0}, Vector3(6.5, 2.2, 14.5), Vector3(0.0, 3.3, 1.0), 47.0, "tag", 1],
	"baeckerei_fern": ["bakery", {"saat": 0.1, "w": 9.0, "d": 8.0}, Vector3(6.5, 2.2, 14.5), Vector3(0.0, 3.3, 1.0), 47.0, "tag", 0],
	"kiosk_vorn": ["kiosk", {"saat": 0.2}, Vector3(2.8, 1.8, 6.4), Vector3(0.0, 1.55, 0.4), 42.0, "tag", 2],
	"kiosk_hinten": ["kiosk", {"saat": 0.2, "col": "2e7d32", "text": "MINIGOLF"}, Vector3(-4.0, 3.8, -5.0), Vector3(0.0, 1.5, 0.0), 42.0, "tag", 2],
	"kiosk_winter": ["kiosk", {"saat": 0.6, "col": "1a1a1a", "text": "BAR", "schnee": 0.15}, Vector3(-2.6, 1.8, 6.2), Vector3(0.0, 1.55, 0.4), 42.0, "abend", 2, [[Vector3(0, 2.3, 1.6), 5.0, 0.8]]],
	"kiosk_mittel": ["kiosk", {"saat": 0.2, "col": "c8102e"}, Vector3(2.8, 1.8, 6.4), Vector3(0.0, 1.55, 0.4), 42.0, "tag", 1],
	"kiosk_fern": ["kiosk", {"saat": 0.2}, Vector3(2.8, 1.8, 6.4), Vector3(0.0, 1.55, 0.4), 42.0, "tag", 0],
	"sanitaer_vorn": ["sanitary", {"saat": 0.2}, Vector3(7.5, 2.4, 14.0), Vector3(0.0, 1.8, 1.0), 48.0, "tag", 2],
	"sanitaer_hinten": ["sanitary", {"saat": 0.2}, Vector3(1.5, 2.2, -10.0), Vector3(-1.5, 1.5, -2.0), 50.0, "tag", 2],
	"sanitaer_lang": ["sanitary", {"saat": 0.7, "w": 16.0, "text": "WC · Dusche · Abwasser"}, Vector3(-8.0, 6.5, 14.0), Vector3(0.0, 1.8, 0.5), 50.0, "tag", 2],
	"sanitaer_klein": ["sanitary", {"saat": 0.7, "w": 8.0, "d": 3.0, "text": "WC"}, Vector3(5.0, 2.0, 8.5), Vector3(0.0, 1.7, 0.5), 48.0, "tag", 2],
	"sanitaer_winter": ["sanitary", {"saat": 0.2, "schnee": 0.2}, Vector3(-7.5, 2.2, 13.0), Vector3(0.0, 1.8, 1.0), 48.0, "abend", 2, [[Vector3(0, 2.7, 4.1), 6.0, 0.9], [Vector3(-4.9, 2.7, 4.1), 6.0, 0.9]]],
	"sanitaer_mittel": ["sanitary", {"saat": 0.2}, Vector3(7.5, 2.4, 14.0), Vector3(0.0, 1.8, 1.0), 48.0, "tag", 1],
	"sanitaer_fern": ["sanitary", {"saat": 0.2}, Vector3(7.5, 2.4, 14.0), Vector3(0.0, 1.8, 1.0), 48.0, "tag", 0],
}


static func hat(art: String) -> bool:
	return art in ARTEN


static func baue(art: String, q := {}, stufe := 2):
	match art:
		"bungalow":
			return bungalow(q, stufe)
		"house":
			return haus(q, stufe, bool(q.get("shop", false)))
		"bakery":
			var q2: Dictionary = q.duplicate()
			if not q2.has("col"):
				q2["col"] = "f2e4c4"
			return haus(q2, stufe, true)
		"kiosk":
			return kiosk(q, stufe)
		"sanitary":
			return sanitaer(q, stufe)
	return null


# ---- kleine Helfer ----------------------------------------------------------------------------------------------------
static func seite(k: int, w: float, d: float) -> Transform3D:
	"""die vier Wände: 0 vorn, 1 rechts, 2 hinten, 3 links (Ursprung unten in der Wandmitte, z nach aussen)"""
	var b := Basis(Vector3.UP, [0.0, PI / 2.0, PI, -PI / 2.0][k])
	return Transform3D(b, b * Vector3(0, 0, (d if k % 2 == 0 else w) / 2.0))


static func vor(t: Transform3D, z: float) -> Transform3D:
	return t * Transform3D(Basis(), Vector3(0, 0, z))


static func wahl(liste: Array, saat: float, mal: float) -> String:
	"""eine Farbe aus der Liste; verschiedene «mal» geben voneinander unabhängige Wahlen"""
	return liste[int(fposmod(saat * mal + 0.001, 1.0) * liste.size()) % liste.size()]


static func dachfarbe(c) -> Color:
	"""die alten Dachfarben sind für glatte Flächen; mit Ziegelmuster etwas heller"""
	return Netz.f(c).lightened(0.12).lerp(Color.html("#8a6a58"), 0.18)


static func tafel(n, art: int, t: Transform3D, x: float, y: float, b: float, h: float, z: float, col, dreh := 0.0) -> void:
	"""eine flache Tafel auf einer Wand (Mitte x, y), Stufe 0 statt Kisten; Faser längs der langen Seite"""
	var c := Netz.f(col)
	var g := Basis(Vector3.BACK, dreh)
	var p := []
	var uv := []
	for e in [[-1, -1], [1, -1], [1, 1], [-1, 1]]:
		var v := Vector3(e[0] * b / 2.0, e[1] * h / 2.0, 0)
		p.append(t * (Vector3(x, y, z) + g * v))
		uv.append(Vector2(v.y, v.x) if h > b else Vector2(v.x, v.y))
	n.viereck(art, p, t.basis.z.normalized(), uv, [c, c, c, c], n.zahl())


static func balken(n, t: Transform3D, x: float, y: float, b: float, h: float, vorne: float, col, dreh := 0.0) -> void:
	"""ein Balken auf der Wand, Vorderkante «vorne» Meter vor der Wand"""
	if n.stufe == 0:
		tafel(n, n.BALKEN, t, x, y, b, h, vorne, col, dreh)
	else:
		n.kiste(n.BALKEN, t * Vector3(x, y, vorne / 2.0 - 0.01), Vector3(b, h, vorne + 0.02), col, t.basis * Basis(Vector3.BACK, dreh), ["z-"])


static func strebe(n, t: Transform3D, a: Vector2, b: Vector2, dick: float, vorne: float, col) -> void:
	var m := (a + b) / 2.0
	balken(n, t, m.x, m.y, a.distance_to(b), dick, vorne, col, (b - a).angle())


static func fen(n, t: Transform3D, x: float, y: float, b: float, h: float, o := {}) -> Array:
	"""fenster() mit weniger Teilen in Stufe 1 und 0 (Läden als Tafeln, in Stufe 0 flacher Rahmen)"""
	if n.stufe > 1:
		return n.fenster(t, x, y, b, h, o)
	var hin := -float(o.get("tief", 0.14)) if n.stufe == 1 else 0.012
	var ra = o.get("rahmen", "f0ebe0")
	var fb := Color(b / 4.0, h / 4.0, float(o.get("licht", 0.7)))
	n.viereck(n.FENSTER, [t * Vector3(x - b / 2, y, hin), t * Vector3(x + b / 2, y, hin), t * Vector3(x + b / 2, y + h, hin), t * Vector3(x - b / 2, y + h, hin)],
			t.basis.z.normalized(), [Vector2(0, 0), Vector2(b, 0), Vector2(b, h), Vector2(0, h)], [fb, fb, fb, fb], n.zahl())
	var teile := [[0.0, 0.04, b, 0.08], [0.0, h - 0.04, b, 0.08], [-b / 2 + 0.04, h / 2, 0.08, h], [b / 2 - 0.04, h / 2, 0.08, h]]
	if int(o.get("sprossen", [1, 1])[1]) > 0:
		teile.append([0.0, h / 2, 0.07, h])
	if n.stufe == 1 and int(o.get("sprossen", [1, 1])[0]) > 0:
		teile.append([0.0, h / 2, b, 0.04])
	for e in teile:
		tafel(n, n.GLATT, t, x + e[0], y + e[1], e[2], e[3], hin + 0.025, ra)
	if n.stufe == 1 and bool(o.get("sims", true)):
		n.kiste(n.BALKEN, t * Vector3(x, y - 0.03, 0.045), Vector3(b + 0.2, 0.06, 0.15), o.get("simsfarbe", ra), t.basis, ["z-"])
	if n.stufe == 1 and bool(o.get("blumen", false)):
		n.blumenkasten(t * Transform3D(Basis(), Vector3(x, y - 0.17, 0.16)), b * 0.98)
	if o.has("laden"):
		for s in [-1.0, 1.0]:
			var mx: float = x + s * (b * 0.75 + 0.07)
			if n.stufe == 1:
				n.kiste(n.GLATT, t * Vector3(mx, y + h / 2, 0.03), Vector3(b / 2, h, 0.05), Netz.f(o["laden"]).darkened(0.12), t.basis, ["z-"])
			else:
				tafel(n, n.GLATT, t, mx, y + h / 2, b / 2, h, 0.045, Netz.f(o["laden"]).darkened(0.12))
	return [x - b / 2, y, x + b / 2, y + h]


static func sockel(n, t: Transform3D, breit: float, hoch: float, luecken: Array, col) -> void:
	"""Bruchsteinsockel vor der Wand, an den Türen unterbrochen; luecken = [[x0, x1], …] der Reihe nach"""
	var x := -breit / 2.0
	for l in luecken + [[breit / 2.0, breit / 2.0]]:
		if l[0] - x > 0.02:
			n.kiste(n.STEIN, t * Vector3((x + l[0]) / 2.0, hoch / 2.0, 0.0), Vector3(l[0] - x, hoch, 0.10), col, t.basis, ["z-", "y-"])
		x = l[1]


static func lampe(n, o: Vector3) -> void:
	"""Wandlaterne, o = Mitte der Leuchte, 0.2 m vor der Wand"""
	if n.stufe == 0:
		return
	n.kiste(n.BLECH, o + Vector3(0, 0.15, -0.10), Vector3(0.05, 0.05, 0.2), "2e2c2a")
	leuchte(n, o, Vector3(0.13, 0.2, 0.13))
	n.kiste(n.BLECH, o + Vector3(0, 0.12, 0), Vector3(0.18, 0.03, 0.18), "2e2c2a")


static func schild(n, t: Transform3D, x: float, y: float, b: float, h: float, vorne: float, col, rand) -> void:
	"""eine leere Schildtafel, Vorderkante «vorne»; der Rahmen liegt aussen um die Tafel"""
	n.kiste(n.GLATT, t * Vector3(x, y, vorne / 2.0), Vector3(b, h, vorne), col, t.basis)
	if n.stufe > 0:
		for e in [[0.0, h / 2 + 0.025, b + 0.1, 0.05], [0.0, -h / 2 - 0.025, b + 0.1, 0.05], [-b / 2 - 0.025, 0.0, 0.05, h], [b / 2 + 0.025, 0.0, 0.05, h]]:
			n.kiste(n.BALKEN, t * Vector3(x + e[0], y + e[1], vorne / 2.0 + 0.01), Vector3(e[2], e[3], vorne + 0.02), rand, t.basis)


static func nische(n, t: Transform3D, l: Array, tief: float, wandfarbe) -> void:
	"""ein flacher Raum hinter einer Öffnung: Boden, Decke, Seiten und eine Rückwand, die abends warm leuchtet"""
	var c := Netz.f(wandfarbe)
	var a := -0.13
	var z := -tief
	var e := [Vector2(l[0], l[1]), Vector2(l[2], l[1]), Vector2(l[2], l[3]), Vector2(l[0], l[3])]
	var nn := [Vector3.UP, Vector3.LEFT, Vector3.DOWN, Vector3.RIGHT]
	for k in range(4):
		var p: Vector2 = e[k]
		var r: Vector2 = e[(k + 1) % 4]
		var L := p.distance_to(r)
		n.viereck(n.PUTZ, [t * Vector3(p.x, p.y, a), t * Vector3(r.x, r.y, a), t * Vector3(r.x, r.y, z), t * Vector3(p.x, p.y, z)], t.basis * nn[k],
				[Vector2(0, 0), Vector2(L, 0), Vector2(L, tief), Vector2(0, tief)], [c, c, c.darkened(0.25), c.darkened(0.25)], 0.4)
	var b: float = l[2] - l[0]
	var h: float = l[3] - l[1]
	n.kiste(n.PUTZ, t * Vector3((l[0] + l[2]) / 2.0, (l[1] + l[3]) / 2.0, z - 0.02), Vector3(b, h, 0.04), c.darkened(0.15), t.basis)
	# Leuchten unter der Decke
	for s in [-0.27, 0.27]:
		leuchte(n, t * Vector3((l[0] + l[2]) / 2.0 + s * b, l[3] - 0.03, (a + z) / 2.0), Vector3(b * 0.34, 0.05, 0.10), t.basis)


static func leuchtend(n, ab: int) -> void:
	"""alle Ecken ab Nummer «ab» werden zur gleichmässigen Leuchte: Fensterart, Punkt am Rand des Vorhangs (am Tag beige, abends warm
	und hell). Mit kiste(FENSTER) allein gäbe es auf kleinen Leuchten das Streifenmuster der Vorhänge."""
	for i in range(ab, n.ecken()):
		n._u[i] = Vector2(1.004, 3.6)
		n._w[i] = Vector2(n.FENSTER, 0.3)
		n._c[i] = Color(1.0, 1.0, 1.0)


static func leuchte(n, m: Vector3, g: Vector3, b := Basis()) -> void:
	var ab: int = n.ecken()
	n.kiste(n.FENSTER, m, g, "ffffff", b)
	leuchtend(n, ab)


static func schein(n, t: Transform3D, x: float, y: float, b: float, h: float, z: float) -> void:
	"""eine Rückwand, die abends warm leuchtet"""
	var ab: int = n.ecken()
	tafel(n, n.FENSTER, t, x, y, b, h, z, "ffffff")
	leuchtend(n, ab)


static func schneelage(n, m: Vector3, g: Vector3, b := Basis()) -> void:
	n.kiste(n.SCHNEE, m, g, SCHNEEWEISS, b)


# ---- Bungalow ---------------------------------------------------------------------------------------------------------
static func bungalow(q: Dictionary, stufe: int):
	var w := float(q.get("w", 6.0))
	var d := float(q.get("d", 8.0))
	var saat := float(q.get("saat", 0.0))
	var schnee := float(q.get("schnee", 0.0))
	var n = Netz.new(stufe, saat)
	var holz := Netz.f(q.get("col", "b98a5a")).lerp(Color.html("#9a7650"), 0.15)
	var hell := holz.lightened(0.22)
	var dachf := dachfarbe(q.get("roof", "5a3426"))
	var laden := wahl(LADEN, saat, 7.3)
	var hoch := fposmod(saat * 5.7, 1.0) > 0.6                  # manche mit senkrechten Brettern
	var u := 0.35
	var tr := w + 0.9
	var traufe := 3.05
	var dach := func(x: float) -> float: return traufe + 1.5 * (1.0 - absf(x) / (tr / 2.0)) - 0.10
	var rahmen := "f2ece0"
	n.kiste(n.STEIN, Vector3(0, 0.155, 0), Vector3(w + 0.24, 0.31, d + 0.24), FUGE, Basis(), ["y-"])
	n.kiste(n.STEIN, Vector3(0, 0.325, 0), Vector3(w + 0.30, 0.05, d + 0.30), "bdb7ab")
	var tx := w * 0.22
	for k in range(4):
		var t := seite(k, w, d)
		var ls := []
		if k == 0:
			ls.append(fen(n, t, -tx, 1.275, 1.1, 0.95, {"laden": laden, "sprossen": [1, 1], "rahmen": rahmen}))
			ls.append(n.tuer(t, tx, u, 0.95, 2.0, wahl(["6b4a32", "5a6e58", "7a3a2c", "4a5f70"], saat, 3.1), {"rahmen": hell}))
		elif k == 2:
			ls.append(fen(n, t, 0.0, 1.45, 0.8, 0.6, {"sprossen": [0, 1], "rahmen": rahmen}))
		else:
			for x in [-d * 0.175, d * 0.175]:
				ls.append(fen(n, t, x, 1.35, 0.9, 0.8, {"laden": laden, "sprossen": [1, 1], "rahmen": rahmen, "blumen": schnee <= 0.0 and stufe > 0 and k == 1 and x < 0.0}))
		var bb := w if k % 2 == 0 else d
		if k % 2 == 0:
			n.wand(n.BRETTER, t, bb, func(_x): return traufe + 0.10, ls, holz, 0.14, hoch, u)
			var tg := vor(t, 0.05)                                 # Giebel: senkrechte Bretter, etwas vor der Wand
			var g := []
			if k == 0 or stufe > 0:
				g.append(fen(n, tg, 0, 3.42, 0.55, 0.42, {"sprossen": [0, 1], "rahmen": rahmen, "licht": 0.3}))
			n.wand(n.BRETTER, tg, w, dach, g, holz.lightened(0.07), 0.12, not hoch, traufe, true)
			n.kiste(n.BALKEN, t * Vector3(0, traufe, 0.05), Vector3(w + 0.06, 0.18, 0.13), hell, t.basis)
		else:
			n.wand(n.BRETTER, t, bb, func(_x): return dach.call(w / 2.0), ls, holz, 0.14, hoch, u)
	for x in [-1.0, 1.0]:                                      # Eckpfosten
		for z in [-1.0, 1.0]:
			n.kiste(n.BALKEN, Vector3(x * (w / 2.0 - 0.03), u + 1.35, z * (d / 2.0 - 0.03)), Vector3(0.16, 2.7, 0.16), hell)
	n.satteldach(Transform3D(), tr, d + 1.0, traufe, 1.5, dachf, {"dick": 0.12, "holz": holz.darkened(0.12), "sparren": false, "schnee": schnee,
			"wandx": w / 2.0, "rohr": [[1.0, -d / 2.0 + 0.25], [-1.0, -d / 2.0 + 0.25]]})
	if bool(q.get("chimney", false)):
		n.kamin(Transform3D(), Vector3(w * 0.25, 3.45, -d * 0.2), Vector3(0.5, 1.1, 0.5), FUGE, schnee)
	lampe(n, Vector3(tx + 0.7, 2.4, d / 2.0 + 0.2))
	if bool(q.get("porch", true)):
		_veranda(n, w, d / 2.0, tx, u, holz, dachf, schnee)
	else:
		n.kiste(n.STEIN, Vector3(tx, 0.08, d / 2.0 + 0.45), Vector3(1.1, 0.17, 0.6), "b4afa6", Basis(), ["y-"])
	return n


static func _veranda(n, w: float, z0: float, tx: float, u: float, holz: Color, dachf: Color, schnee: float) -> void:
	"""gedeckter Vorplatz: Bohlen, Geländer links, zwei Stühle, Tischchen, Vordach auf zwei Pfosten"""
	var hell := holz.lightened(0.15)
	n.kiste(n.BRETTER, Vector3(0, u - 0.04, z0 + 1.1), Vector3(w, 0.10, 2.2), hell)
	n.kiste(n.BALKEN, Vector3(0, 0.18, z0 + 2.14), Vector3(w - 0.02, 0.24, 0.08), holz.darkened(0.1))
	if n.stufe > 0:
		for s in [-1.0, 1.0]:
			n.kiste(n.BALKEN, Vector3(s * (w / 2.0 - 0.05), 0.18, z0 + 1.1), Vector3(0.08, 0.24, 2.1), holz.darkened(0.1))
			n.kiste(n.STEIN, Vector3(s * (w / 2.0 - 0.15), 0.05, z0 + 2.1), Vector3(0.24, 0.12, 0.24), "b4afa6")
	n.kiste(n.BALKEN, Vector3(tx, 0.10, z0 + 2.33), Vector3(1.3, 0.19, 0.30), hell, Basis(), ["y-"])        # Tritt
	# Vordach: gleiche Lage wie bisher, vorn tiefer
	var b := Basis(Vector3.RIGHT, deg_to_rad(8.0))
	var m := Vector3(0, 2.98, z0 + 1.2)
	n.kiste(n.BRETTER, m, Vector3(w + 0.2, 0.05, 2.5), hell, b)
	n.kiste(n.BLECH, m + b * Vector3(0, 0.045, 0.02), Vector3(w + 0.3, 0.04, 2.6), dachf, b)
	if schnee > 0.0:
		schneelage(n, m + b * Vector3(0, 0.065 + schnee * 0.4, 0.06), Vector3(w + 0.3, schnee * 0.8, 2.5), b)
	n.kiste(n.BALKEN, Vector3(0, 2.74, z0 + 2.1), Vector3(w + 0.1, 0.16, 0.12), holz)
	if n.stufe > 0:
		for i in range(6):
			n.kiste(n.BALKEN, m + b * Vector3(-w / 2.0 + 0.2 + (w - 0.4) * i / 5.0, -0.08, 0), Vector3(0.08, 0.12, 2.4), holz, b)
	for s in [-1.0, 1.0]:
		var x: float = s * (w / 2.0 - 0.15)
		n.kiste(n.BALKEN, Vector3(x, 1.53, z0 + 2.1), Vector3(0.13, 2.36, 0.13), holz)
		if n.stufe > 0:
			n.kiste(n.BALKEN, Vector3(x - s * 0.24, 2.46, z0 + 2.1), Vector3(0.08, 0.66, 0.08), holz, Basis(Vector3.BACK, s * PI / 4.0))
	# Geländer von der linken Ecke bis zum Aufgang (wie bisher)
	var x0 := -w * 0.5 + 0.2
	var x1 := w * 0.1
	n.kiste(n.BALKEN, Vector3((x0 + x1) / 2.0, 1.38, z0 + 2.12), Vector3(x1 - x0, 0.07, 0.13), hell)
	n.kiste(n.BALKEN, Vector3(x1, 0.86, z0 + 2.12), Vector3(0.10, 1.04, 0.10), hell)
	if n.stufe == 0:
		return
	n.kiste(n.BALKEN, Vector3((x0 + x1) / 2.0, 0.50, z0 + 2.12), Vector3(x1 - x0, 0.06, 0.06), hell)
	var z := int((x1 - x0) / (0.16 if n.stufe > 1 else 0.32))
	for i in range(z):
		n.kiste(n.BALKEN, Vector3(x0 + (x1 - x0) * (i + 0.5) / z, 0.93, z0 + 2.12), Vector3(0.07, 0.84, 0.028), hell)
	if schnee > 0.0:
		schneelage(n, Vector3((x0 + x1) / 2.0, 1.44, z0 + 2.12), Vector3(x1 - x0, 0.06, 0.12))
	else:
		n.blumenkasten(Transform3D(Basis(), Vector3((x0 + x1) / 2.0, 1.27, z0 + 2.29)), 1.5)
	for x in [-w * 0.35, -w * 0.15]:
		_stuhl(n, Vector3(x, u + 0.01, z0 + 1.0), "3f6f9c")
	var o := Vector3(-w * 0.25, u + 0.01, z0 + 1.05)
	n.stange(n.BALKEN, o + Vector3(0, 0.46, 0), o + Vector3(0, 0.49, 0), 0.24, hell, 16 if n.stufe > 1 else 8)
	n.stange(n.BALKEN, o, o + Vector3(0, 0.46, 0), 0.03, holz)
	if n.stufe > 1:
		n.stange(n.GLATT, o + Vector3(0.05, 0.49, 0.04), o + Vector3(0.05, 0.58, 0.04), 0.035, "f4f0e6", 10)
		n.kiste(n.LAUB, Vector3(tx, u + 0.02, z0 + 0.6), Vector3(0.8, 0.02, 0.5), "5a4a3c")                 # Fussmatte


static func _stuhl(n, o: Vector3, stoff) -> void:
	"""Holzstuhl mit Kissen, schaut nach vorn"""
	var c := "8a6240"
	for x in [-0.21, 0.21]:
		n.kiste(n.BALKEN, o + Vector3(x, 0.30, 0.20), Vector3(0.04, 0.60, 0.04), c)
		n.kiste(n.BALKEN, o + Vector3(x, 0.44, -0.20), Vector3(0.04, 0.88, 0.04), c)
		n.kiste(n.BALKEN, o + Vector3(x, 0.61, 0.0), Vector3(0.055, 0.03, 0.46), c)
	n.kiste(n.BALKEN, o + Vector3(0, 0.40, 0), Vector3(0.42, 0.03, 0.42), c)
	n.kiste(n.LAUB, o + Vector3(0, 0.445, 0.01), Vector3(0.40, 0.06, 0.40), stoff)
	n.kiste(n.LAUB, o + Vector3(0, 0.68, -0.18), Vector3(0.38, 0.38, 0.06), stoff)


# ---- Wohnhaus und Bäckerei --------------------------------------------------------------------------------------------
static func haus(q: Dictionary, stufe: int, laden_unten: bool):
	var w := float(q.get("w", 9.0))
	var d := float(q.get("d", 8.0))
	var fl := maxi(1, int(q.get("floors", 2)))
	var saat := float(q.get("saat", 0.0))
	var schnee := float(q.get("schnee", 0.0))
	var n = Netz.new(stufe, saat)
	var stil := clampi(int(saat * 3.0), 0, 2)                   # 0 Putz, 1 Holz oben, 2 Riegel
	if laden_unten:                                            # die Schrift liegt knapp vor der Wand: hier immer Putz
		stil = 0
	var h := 2.8 * fl
	var putz := Netz.f(q.get("col", "e8dcc4")).lerp(Netz.f(wahl(PUTZFARBEN, saat, 11.7)), 0.30 if laden_unten else 0.5)
	if stil == 2:
		putz = putz.lerp(Color.html("#f3ecdf"), 0.6)
	var fl_farbe := wahl(LADEN, saat, 7.3)
	var holz := Netz.f(wahl(["8a5a34", "7a4b2a", "9a7048"], saat, 4.9)).lerp(Color.html("#9a7650"), 0.35)
	var riegel := Netz.f(wahl(["8c5e40", "985440", "7c6656"], saat, 9.1))
	var stein := "c9c0ae"                                      # Einfassungen aus Sandstein
	var tr := w + 1.0
	var dach := func(x: float) -> float: return h + 2.6 * (1.0 - absf(x) / (tr / 2.0)) - 0.12
	var kante := 2.8
	var tx := w * 0.25
	var balkon := stil == 1 and fl > 1
	var frisch := schnee <= 0.0
	for k in range(4):
		var t := seite(k, w, d)
		var th := vor(t, 0.04) if stil == 1 else t
		var bb := w if k % 2 == 0 else d
		var unten := []
		var oben := []
		var xs: Array = [[-w * 0.8 / 3.0, 0.0, w * 0.8 / 3.0], [-d * 0.175, d * 0.175], [-w * 0.22, w * 0.22], [-d * 0.175, d * 0.175]][k]
		for f in range(fl):
			for x in xs:
				if k == 0 and f == 0 and (x > 0.1 or laden_unten):
					continue
				var o := {"laden": fl_farbe, "sprossen": [2, 1], "rahmen": "f2ece0"}
				if stil == 0:
					o["einfass"] = stein
					o["simsfarbe"] = stein
				var y := 1.05 + 2.8 * f
				var tt := th if f > 0 else t
				var ziel := oben if f > 0 else unten
				if balkon and k == 0 and f == 1 and absf(x) < 0.1:       # Balkontür
					o.erase("laden")
					o["sims"] = false
					o["einfass"] = holz.lightened(0.15)
					o["sprossen"] = [3, 1]
					ziel.append(fen(n, tt, x, 2.90, 0.95, 2.05, o))
					continue
				if k == 0 and frisch and (stufe > 0 or f == 1):
					o["blumen"] = (f > 0 or fl == 1) and not (laden_unten and f == 1) and not (balkon and f == 1) and (fl < 3 or f == 1 or absf(x) < 0.1)
				if k == 2:
					o.erase("laden")
				ziel.append(fen(n, tt, x, y, 0.9, 1.1, o))
		var luecken := []
		if k == 0:
			unten.append(n.tuer(t, tx, 0.0, 1.0, 2.1, wahl(["6a4228", "4a6a52", "7a3428", "4c6478"], saat, 3.3), {"rahmen": stein if stil == 0 else holz}))
			luecken.append([tx - 0.63, tx + 0.63])
			if laden_unten:
				unten.append(_schaufenster(n, t, w, stein))
		if k % 2 == 0:
			var o3 := {"sprossen": [1, 1], "rahmen": "f2ece0", "laden": fl_farbe, "licht": 0.4}
			if stil == 0:
				o3["einfass"] = stein
			oben.append(fen(n, th, 0.0, h + 0.55, 0.75, 0.85, o3))
		var ob: Callable = dach if k % 2 == 0 else func(_x): return dach.call(w / 2.0)
		if stil == 1:
			n.wand(n.PUTZ, t, bb, func(_x): return kante + (0.55 if fl > 1 else 0.1), unten, putz, 0.14)
			n.wand(n.BRETTER, th, bb + 0.08, ob, oben, holz, 0.14, fposmod(saat * 5.7, 1.0) > 0.5, kante, k % 2 == 0)
			balken(n, t, 0, kante, bb + 0.2, 0.2, 0.10, holz.lightened(0.14))
		else:
			n.wand(n.PUTZ, t, bb, ob, unten + oben, putz, 0.14, false, 0.0, k % 2 == 0)
			if stil == 2:
				_riegelwerk(n, t, bb, k, fl, h, w, dach, xs, unten + oben, riegel)
			elif stufe > 0:                                       # Gesims zwischen den Geschossen
				for f in range(1, fl):
					if not (laden_unten and k == 0 and f == 1):
						n.kiste(n.PUTZ, t * Vector3(0, 2.8 * f + 0.02, 0.03), Vector3(bb + 0.12, 0.14, 0.07), stein, t.basis)
		sockel(n, t, bb + 0.10, 0.42, luecken, FUGE)
	var fuss := kante if fl > 1 and stil > 0 else 0.40
	for x in [-1.0, 1.0]:                                      # Ecken: Pfosten oder Sandsteinquader
		for z in [-1.0, 1.0]:
			if stil == 1:
				n.kiste(n.BALKEN, Vector3(x * (w / 2.0 - 0.02), (kante + h + 0.12) / 2.0, z * (d / 2.0 - 0.02)), Vector3(0.22, h - kante + 0.14, 0.22), holz.lightened(0.14))
			elif stil == 2:
				n.kiste(n.BALKEN, Vector3(x * (w / 2.0 - 0.05), (fuss + h) / 2.0, z * (d / 2.0 - 0.05)), Vector3(0.22, h - fuss, 0.22), riegel)
			elif stufe > 1:
				var qz := int((h - 0.42) / 0.42)
				for i in range(qz):
					var lang := 0.46 if i % 2 == 0 else 0.30
					var ho := (h - 0.42) / qz
					n.kiste(n.PUTZ, Vector3(x * (w / 2.0 + 0.03 - lang / 2.0), 0.42 + ho * (i + 0.5), z * (d / 2.0 + 0.03 - (0.76 - lang) / 2.0)), Vector3(lang, ho - 0.025, 0.76 - lang), Netz.f(stein).darkened(0.08 * n.zahl()))
			else:
				n.kiste(n.PUTZ, Vector3(x * (w / 2.0 - 0.16), h / 2.0, z * (d / 2.0 - 0.16)), Vector3(0.38, h, 0.38), stein)
	if balkon:
		_balkon(n, w * 0.62, d / 2.0 + 0.04, holz, schnee)
	n.satteldach(Transform3D(), tr, d + 0.9, h, 2.6, dachfarbe(q.get("roof", "8b3a2a")), {"holz": holz.lightened(0.05), "schnee": schnee,
			"wandx": w / 2.0 + 0.04, "rohr": [[1.0, d / 2.0 - 0.32], [-1.0, d / 2.0 - 0.32]]})
	n.kamin(Transform3D(), Vector3(-w * 0.25, h + 0.85, -d * 0.1), Vector3(0.6, 1.3, 0.6), FUGE, schnee)
	if laden_unten:
		_ladenfront(n, q, w, d / 2.0, schnee)
	elif not balkon:
		_vordach(n, tx, d / 2.0, holz, dachfarbe(q.get("roof", "8b3a2a")), schnee)
	return n


static func _quer(n, t: Transform3D, y: float, dick: float, a: float, b: float, loecher: Array, vorne: float, col) -> void:
	"""ein waagrechter Balken von a bis b, an Fenstern und Türen unterbrochen"""
	var x := a
	var hier := loecher.filter(func(l): return l[1] < y and l[3] > y)
	hier.sort_custom(func(p, q): return p[0] < q[0])
	for l in hier + [[b, 0, b, 0]]:
		if l[0] - x > 0.05:
			balken(n, t, (x + l[0]) / 2.0, y, l[0] - x, dick, vorne, col)
		x = l[2]


static func _riegelwerk(n, t: Transform3D, bb: float, k: int, fl: int, h: float, w: float, dach: Callable, xs: Array, loecher: Array, col: Color) -> void:
	"""Riegel (Fachwerk) auf dem Putz: Schwellen, Ständer, Streben und Kreuze ab dem ersten Stock, dazu der Giebel"""
	var a := 1 if fl > 1 else 0
	var st := []                                               # Ständer: mitten zwischen den Fenstern und aussen neben den Läden
	for i in range(xs.size() - 1):
		st.append((xs[i] + xs[i + 1]) / 2.0)
	var aussen: float = xs[-1] + 1.05
	if bb / 2.0 - aussen > 0.35:
		st.append(-aussen)
		st.append(aussen)
	st.sort()
	for f in range(a, fl):
		var y0 := 2.8 * f
		var yb := y0 + 0.09 if f > 0 else 0.50                   # im Erdgeschoss liegt die Schwelle auf dem Sockel
		_quer(n, t, yb, 0.2, -bb / 2.0, bb / 2.0, loecher, 0.055, col)
		_quer(n, t, y0 + 0.93, 0.12, -bb / 2.0, bb / 2.0, loecher, 0.05, col)
		_quer(n, t, y0 + 2.25, 0.14, -bb / 2.0, bb / 2.0, loecher, 0.05, col)
		for x in st:
			balken(n, t, x, (yb + y0 + 2.8) / 2.0, 0.16, y0 + 2.8 - yb, 0.045, col)
		var felder: Array = [-bb / 2.0 + 0.06] + st + [bb / 2.0 - 0.06]
		for i in range(felder.size() - 1):
			var x0: float = felder[i] + 0.08
			var x1: float = felder[i + 1] - 0.08
			var y1 := yb + 0.10
			if loecher.any(func(l): return l[0] < x1 and l[2] > x0 and l[1] < y0 + 0.85 and l[3] > y0 + 0.2):
				continue
			if x1 - x0 < 1.1:                                      # schmales Feld am Rand: eine Strebe über die ganze Höhe
				var s := x0 > 0.0
				if x1 - x0 > 0.22:
					strebe(n, t, Vector2(x1 if s else x0, y1), Vector2(x0 if s else x1, y0 + 2.18), 0.13, 0.040, col)
			elif n.stufe > 0 or k == 0:
				strebe(n, t, Vector2(x0, y1), Vector2(x1, y0 + 0.87), 0.12, 0.040, col)
				strebe(n, t, Vector2(x0, y0 + 0.87), Vector2(x1, y1), 0.12, 0.035, col)
	balken(n, t, 0, h - 0.02, bb, 0.2, 0.055, col)
	if k % 2 == 1:
		return
	for s in [-1.0, 1.0]:                                      # Giebel
		for x in [0.125, 0.31]:
			var hx: float = float(dach.call(w * x)) - h
			balken(n, t, s * w * x, h + hx / 2.0, 0.15, hx, 0.045, col)
		strebe(n, t, Vector2(s * w * 0.30, h + 0.1), Vector2(s * (w * 0.125 + 0.07), h + 1.5), 0.13, 0.040, col)
	balken(n, t, 0, h + 1.56, (w + 1.0) * (1.0 - 1.72 / 2.6), 0.14, 0.05, col)


static func _vordach(n, x: float, z0: float, holz: Color, dachf: Color, schnee: float) -> void:
	"""kleines Ziegeldach über der Haustür mit zwei Bügen und einer Leuchte"""
	var b := Basis(Vector3.RIGHT, 0.42)
	var m := Vector3(x, 2.60, z0 + 0.42)
	n.kiste(n.ZIEGEL, m + b * Vector3(0, 0.03, 0), Vector3(1.7, 0.05, 0.98), dachf, b)
	n.kiste(n.BRETTER, m + b * Vector3(0, -0.02, 0), Vector3(1.62, 0.05, 0.94), holz, b)
	if schnee > 0.0:
		schneelage(n, m + b * Vector3(0, 0.055 + schnee * 0.35, 0), Vector3(1.74, schnee * 0.7, 1.0), b)
	if n.stufe == 0:
		return
	for s in [-1.0, 1.0]:
		var sx: float = x + s * 0.72
		n.kiste(n.BALKEN, Vector3(sx, 2.30, z0 + 0.06), Vector3(0.10, 0.80, 0.10), holz)
		n.kiste(n.BALKEN, m + Vector3(s * 0.72, 0, 0) + b * Vector3(0, -0.09, 0), Vector3(0.09, 0.10, 0.90), holz, b)
		n.stange(n.BALKEN, Vector3(sx, 2.0, z0 + 0.10), Vector3(sx, 2.42, z0 + 0.62), 0.045, holz, 4)
	leuchte(n, Vector3(x, 2.40, z0 + 0.35), Vector3(0.16, 0.12, 0.16))
	n.kiste(n.BLECH, Vector3(x, 2.48, z0 + 0.35), Vector3(0.20, 0.03, 0.20), "2e2c2a")


static func _balkon(n, b: float, z0: float, holz: Color, schnee: float) -> void:
	"""Holzbalkon im ersten Stock (Unterkante 2.6 m), zugleich Vordach der Haustür"""
	var y := 2.80
	var tief := 0.95
	var hell := holz.lightened(0.12)
	n.kiste(n.BRETTER, Vector3(0, y, z0 + tief / 2.0), Vector3(b, 0.08, tief), hell)
	n.kiste(n.BALKEN, Vector3(0, y - 0.05, z0 + tief - 0.05), Vector3(b + 0.04, 0.2, 0.1), hell)
	n.kiste(n.BALKEN, Vector3(0, y + 0.95, z0 + tief - 0.05), Vector3(b + 0.04, 0.08, 0.14), hell)
	for s in [-1.0, 1.0]:
		n.kiste(n.BALKEN, Vector3(s * (b / 2.0 - 0.05), y + 0.95, z0 + tief / 2.0), Vector3(0.10, 0.08, tief), hell)
		n.kiste(n.BALKEN, Vector3(s * (b / 2.0 - 0.05), y + 0.46, z0 + tief - 0.05), Vector3(0.10, 0.95, 0.10), hell)
	if n.stufe == 0:
		tafel(n, n.BRETTER, Transform3D(), 0, y + 0.50, b, 0.74, z0 + tief - 0.05, holz)
		return
	for i in range(4):
		n.kiste(n.BALKEN, Vector3(-b / 2.0 + 0.2 + (b - 0.4) * i / 3.0, y - 0.11, z0 + tief / 2.0 - 0.04), Vector3(0.12, 0.16, tief - 0.1), holz)
	n.kiste(n.BALKEN, Vector3(0, y + 0.13, z0 + tief - 0.05), Vector3(b, 0.06, 0.06), hell)
	var z := int(b / (0.135 if n.stufe > 1 else 0.27))
	for i in range(z):
		n.kiste(n.BALKEN, Vector3(-b / 2.0 + b * (i + 0.5) / z, y + 0.50, z0 + tief - 0.05), Vector3(b / z - 0.045, 0.80, 0.028), holz.darkened(0.1 * n.zahl()), Basis(), ["y+", "y-"])
	for s in [-1.0, 1.0]:
		var zs := 6 if n.stufe > 1 else 3
		for i in range(zs):
			n.kiste(n.BALKEN, Vector3(s * (b / 2.0 - 0.05), y + 0.50, z0 + 0.05 + (tief - 0.15) * (i + 0.5) / zs), Vector3(0.028, 0.86, 0.09), holz)
	leuchte(n, Vector3(b * 0.36, y - 0.23, z0 + 0.45), Vector3(0.16, 0.10, 0.16))
	if schnee > 0.0:
		schneelage(n, Vector3(0, y + 1.02, z0 + tief - 0.05), Vector3(b + 0.02, 0.07, 0.13))
	else:
		for i in range(2):
			n.blumenkasten(Transform3D(Basis(), Vector3(b * (i - 0.5) * 0.5, y + 0.84, z0 + tief + 0.11)), b / 2.0 - 0.2)


static func _schaufenster(n, t: Transform3D, w: float, stein) -> Array:
	"""grosses Ladenfenster (Lage wie bisher) mit Auslage: Bretter mit Brot, Gipfeli, Kuchen; gibt das Loch zurück"""
	var b := w * 0.5
	var x := -w * 0.15
	var y := 0.5
	var h := 1.6
	var klar: bool = n.stufe > 0
	var l: Array = n.fenster(t, x, y, b, h, {"sprossen": [0, 2], "rahmen": "5a3a26", "klar": klar, "licht": 1.0, "simsfarbe": stein})
	if not klar:
		for i in range(4):
			tafel(n, n.GLATT, t, x - b / 2.0 + 0.04 + (b - 0.08) * i / 3.0, y + h / 2.0, 0.08, h, 0.035, "5a3a26")
		return l
	nische(n, t, l, 1.0, "f0dfc0")
	var z := t.origin.z
	schein(n, t, x, y + h / 2.0, b - 0.1, h - 0.1, -0.965)
	var bretter := [[0.62, -0.42, 0.50], [1.08, -0.66, 0.38], [1.52, -0.80, 0.26]]   # Höhe, Mitte, Tiefe: wie eine Treppe
	for r in range(3):
		var by: float = bretter[r][0]
		var bz: float = z + bretter[r][1]
		var bt: float = bretter[r][2]
		n.kiste(n.BALKEN, Vector3(x, by, bz), Vector3(b - 0.04, 0.035, bt), "b98a58")
		n.kiste(n.BALKEN, Vector3(x, by - 0.03, bz + bt / 2.0), Vector3(b - 0.04, 0.07, 0.015), "8a5c36")
		var zahl := int(b / (0.42 if n.stufe > 1 else 0.85))
		for i in range(zahl):
			_backware(n, Vector3(x - b / 2.0 + b * (i + 0.5) / zahl, by + 0.018, bz), (i + r * 2 + int(n.zahl() * 2.0)) % 5, minf(1.0, bt / 0.38))
	return l


static func _backware(n, o: Vector3, was: int, g: float) -> void:
	"""ein Korb Brötchen, ein Laib, Stangenbrote, Gipfeli oder eine Torte, höchstens 0.38 m breit"""
	var kn := 8 if n.stufe > 1 else 5
	var kk := 5 if n.stufe > 1 else 3
	match was:
		0:                                                        # Korb mit Brötchen
			n.stange(n.BRETTER, o, o + Vector3(0, 0.08, 0), 0.13 * g, "9a6c3c", kn, 0.17 * g)
			var bz := 5 if n.stufe > 1 else 3
			for i in range(bz):
				var a := TAU * i / bz
				n.kugel(n.GLATT, o + Vector3(cos(a) * 0.09 * g, 0.10, sin(a) * 0.09 * g), Vector3(0.055, 0.04, 0.05), Color.html("#e0a562").darkened(0.15 * n.zahl()), kn, kk)
			n.kugel(n.GLATT, o + Vector3(0, 0.14, 0), Vector3(0.055, 0.04, 0.05), "d09a58", kn, kk)
		1:                                                        # zwei Laibe
			for s in [-0.09, 0.09]:
				n.kugel(n.GLATT, o + Vector3(s, 0.065, 0), Vector3(0.085, 0.075, 0.13 * g), Color.html("#c98a4c").darkened(0.2 * n.zahl()), kn, kk)
				n.kiste(n.GLATT, o + Vector3(s, 0.138, 0), Vector3(0.012, 0.008, 0.12 * g), "e8cfa0")
		2:                                                        # Stangenbrote
			for i in range(4):
				var x := -0.12 + 0.08 * i
				n.stange(n.GLATT, o + Vector3(x, 0.035, -0.15 * g), o + Vector3(x, 0.035, 0.16 * g), 0.032, Color.html("#e2ad68").darkened(0.12 * n.zahl()), kn)
		3:                                                        # Gipfeli auf dem Blech
			n.kiste(n.BLECH, o + Vector3(0, 0.008, 0), Vector3(0.34, 0.016, 0.30 * g), "b8bcc0")
			for i in range(4):
				var m := o + Vector3(-0.08 + 0.16 * (i % 2), 0.04, (-0.07 + 0.14 * (i / 2)) * g)
				for s in [-1.0, 1.0]:
					n.stange(n.GLATT, m + Vector3(0, 0, 0.012), m + Vector3(s * 0.065, -0.008, -0.03), 0.030, "e8b066", 5, 0.012)
		4:                                                        # Torte auf dem Fuss
			n.stange(n.GLATT, o, o + Vector3(0, 0.05, 0), 0.05, "f4f0e6", kn)
			n.stange(n.GLATT, o + Vector3(0, 0.05, 0), o + Vector3(0, 0.06, 0), 0.15 * g, "f4f0e6", kn * 2)
			n.stange(n.GLATT, o + Vector3(0, 0.06, 0), o + Vector3(0, 0.14, 0), 0.125 * g, "f2dcc8" if n.zahl() > 0.5 else "8a5838", kn * 2)
			for i in range(6 if n.stufe > 1 else 0):
				n.kugel(n.GLATT, o + Vector3(cos(i * TAU / 6) * 0.09 * g, 0.15, sin(i * TAU / 6) * 0.09 * g), Vector3.ONE * 0.018, "c8283a", 5, 3)


static func _ladenfront(n, q: Dictionary, w: float, z0: float, schnee: float) -> void:
	"""gestreifte Markise (Lage wie bisher), leere Schildtafel, Brezel am Ausleger"""
	var b := Basis(Vector3.RIGHT, deg_to_rad(15.0))
	var m := Vector3(0, 2.55, z0 + 0.65)
	var za := 12 if n.stufe > 0 else 6
	var sb := w * 0.6 / za
	for i in range(za):
		var x := -w * 0.3 + sb * (i + 0.5)
		var c := "c0392b" if i % 2 == 0 else "f2f2f2"
		n.kiste(n.GLATT, m + Vector3(x, 0, 0), Vector3(sb, 0.03, 1.3), c, b)
		if n.stufe > 0:                                          # Volant
			n.kiste(n.GLATT, m + b * Vector3(x, -0.10, 0.65), Vector3(sb - 0.004, 0.17, 0.012), c)
			n.stange(n.GLATT, m + b * Vector3(x, -0.185, 0.644), m + b * Vector3(x, -0.185, 0.656), sb / 2.0 - 0.002, c, 10 if n.stufe > 1 else 6)
	if n.stufe > 0:
		n.stange(n.BLECH, m + b * Vector3(-w * 0.3, -0.03, 0.64), m + b * Vector3(w * 0.3, -0.03, 0.64), 0.02, "d8d8d8")
		n.kiste(n.BLECH, Vector3(0, 2.76, z0 + 0.06), Vector3(w * 0.6 + 0.08, 0.13, 0.13), "e4e0d6")
		for s in [-1.0, 1.0]:
			n.stange(n.BLECH, Vector3(s * w * 0.28, 2.30, z0 + 0.04), m + b * Vector3(s * w * 0.28, -0.03, 0.55), 0.014, "c8c8c8")
	if schnee > 0.0:
		schneelage(n, m + b * Vector3(0, 0.015 + schnee * 0.25, 0), Vector3(w * 0.6, schnee * 0.5, 1.28), b)
	var text := str(q.get("text", "Bäckerei"))
	schild(n, Transform3D(Basis(), Vector3(0, 0, z0)), 0, 3.30, clampf(text.length() * 0.40 + 0.5, 2.0, w - 0.6), 0.66, 0.035, "e4d6b8", "6a4228")
	if n.stufe == 0:
		return
	var o := Vector3(-w / 2.0 + 0.45, 3.38, z0)                 # Ausleger
	n.stange(n.BLECH, o, o + Vector3(0, 0, 0.85), 0.016, "2e2c2a")
	n.stange(n.BLECH, o + Vector3(0, 0.32, 0), o + Vector3(0, 0.02, 0.6), 0.012, "2e2c2a")
	n.kiste(n.BLECH, o + Vector3(0, 0.15, 0.01), Vector3(0.05, 0.5, 0.02), "2e2c2a")
	var mi := o + Vector3(0, -0.29, 0.50)
	for s in [-0.12, 0.12]:
		n.stange(n.BLECH, Vector3(o.x, o.y, mi.z + s), Vector3(o.x, mi.y + 0.12, mi.z + s), 0.005, "2e2c2a", 4)
	var pk := []                                               # Brezel: von einem Ende über beide Bögen zum anderen
	for p in [[-0.13, -0.13], [-0.05, -0.02], [0.03, 0.05], [0.13, 0.13], [0.20, 0.08], [0.21, -0.03], [0.13, -0.15], [0.0, -0.19]]:
		pk.append(Vector2(p[0], p[1]))
	var feiner := []
	var je := 3 if n.stufe > 1 else 1
	for i in range(pk.size() - 1):
		for j in range(je):
			feiner.append(pk[i].cubic_interpolate(pk[i + 1], pk[maxi(0, i - 1)], pk[mini(pk.size() - 1, i + 2)], float(j) / je))
	feiner.append(pk[-1])
	for s in [1.0, -1.0]:
		for i in range(feiner.size() - 1):
			var p0: Vector2 = feiner[i]
			var p1: Vector2 = feiner[i + 1]
			p1 += (p1 - p0).normalized() * 0.006                   # leicht überlappend, sonst klaffen die Bögen
			n.stange(n.GLATT, mi + Vector3(s * 0.012, p0.y, s * p0.x), mi + Vector3(s * 0.012, p1.y, s * p1.x), 0.030, "c08a3a", 6 if n.stufe > 1 else 4)


# ---- Kiosk ------------------------------------------------------------------------------------------------------------
static func kiosk(q: Dictionary, stufe: int):
	var saat := float(q.get("saat", 0.0))
	var schnee := float(q.get("schnee", 0.0))
	var n = Netz.new(stufe, saat)
	var farbe := Netz.f(q.get("col", "2a7ab0")).lerp(Color.html("#8a8478"), 0.25)
	if farbe.get_luminance() < 0.12:
		farbe = farbe.lightened(0.10)
	var weiss := "ece6d8"
	var holz := Color.html("#a87c50")
	var w := 3.0
	var d := 2.5
	var wink := atan2(0.7, 1.45)
	var dach := func(x: float) -> float: return 2.5 + 0.7 * (1.0 - absf(x) / 1.45) - 0.06
	var l := [-0.9, 1.1, 0.9, 2.0]                             # Ausgabe wie bisher: 1.8 × 0.9 m
	for k in range(4):
		var t := seite(k, w, d)
		var bb := w if k % 2 == 0 else d
		var ls := []
		if k == 0:
			ls.append(l)
		elif k % 2 == 1:
			ls.append(fen(n, t, 0.0, 1.35, 0.8, 0.6, {"sprossen": [0, 1], "rahmen": weiss, "licht": 1.0}))
		n.wand(n.BRETTER, t, bb, dach if k % 2 == 1 else func(_x): return dach.call(d / 2.0), ls, farbe, 0.13, true, 0.0, k % 2 == 1, weiss)
		n.kiste(n.BALKEN, t * Vector3(0, 0.12, 0.0), Vector3(bb + 0.08, 0.24, 0.08), "6a6660", t.basis)
	for x in [-1.0, 1.0]:
		for z in [-1.0, 1.0]:
			n.kiste(n.BALKEN, Vector3(x * (w / 2.0 - 0.03), 1.27, z * (d / 2.0 - 0.03)), Vector3(0.12, 2.46, 0.12), weiss)
	var v := seite(0, w, d)
	if stufe > 0:
		nische(n, v, l, 0.85, "efe2c8")
		schein(n, v, 0, 1.55, 1.7, 0.8, -0.815)
		_ware(n, d / 2.0)
		for e in [[0.0, 2.045, 2.0, 0.09], [-0.945, 1.55, 0.09, 0.9], [0.945, 1.55, 0.09, 0.9]]:
			n.kiste(n.BALKEN, v * Vector3(e[0], e[1], 0.015), Vector3(e[2], e[3], 0.05), weiss)
	else:
		var fb := Color(0.45, 0.225, 1.0)
		n.viereck(n.FENSTER, [v * Vector3(-0.9, 1.1, 0.012), v * Vector3(0.9, 1.1, 0.012), v * Vector3(0.9, 2.0, 0.012), v * Vector3(-0.9, 2.0, 0.012)], Vector3.BACK,
				[Vector2(0, 0), Vector2(1.8, 0), Vector2(1.8, 0.9), Vector2(0, 0.9)], [fb, fb, fb, fb], 0.4)
	# Theke
	n.kiste(n.BALKEN, Vector3(0, 1.04, 1.55), Vector3(2.1, 0.07, 0.62), "c89a68")
	if stufe > 0:
		for x in [-0.8, 0.0, 0.8]:
			n.stange(n.BALKEN, Vector3(x, 0.62, 1.27), Vector3(x, 1.0, 1.72), 0.035, weiss, 4)
		for i in range(4):
			n.kiste(n.BALKEN, Vector3(0, 0.37 + 0.165 * i, 1.265), Vector3(2.0, 0.15, 0.03), Netz.f(weiss).darkened(0.05 + 0.05 * n.zahl()))
		if schnee <= 0.0:                                        # Blumentopf und Serviettenhalter auf der Theke
			n.stange(n.GLATT, Vector3(-0.85, 1.075, 1.60), Vector3(-0.85, 1.19, 1.60), 0.05, "b9603c", 10, 0.065)
			n.blaetter(Transform3D(Basis(), Vector3(-0.85, 1.27, 1.60)), Vector3(0.09, 0.09, 0.09), 60 if stufe > 1 else 16, "6aa048", 0.05)
			n.blaetter(Transform3D(Basis(), Vector3(-0.85, 1.33, 1.60)), Vector3(0.08, 0.05, 0.08), 26 if stufe > 1 else 8, "e8b832", 0.045)
		n.kiste(n.BLECH, Vector3(0.80, 1.14, 1.58), Vector3(0.14, 0.13, 0.10), "c9ccce")
		n.kiste(n.GLATT, Vector3(0.80, 1.20, 1.58), Vector3(0.12, 0.06, 0.07), "f6f2e8")
	# gelbe Markise (Lage wie bisher), mit weissen Streifen
	var mb := Basis(Vector3.RIGHT, deg_to_rad(30.0))
	var mm := Vector3(0, 2.13, 1.58)
	var za := 10 if stufe > 0 else 1
	for i in range(za):
		var c := ("eec23a" if i % 2 == 0 else "f4f0e4") if stufe > 0 else "f1d98e"
		var x := -1.0 + 2.0 * (i + 0.5) / za
		n.kiste(n.GLATT, mm + Vector3(x, 0, 0), Vector3(2.0 / za, 0.025, 0.80), c, mb)
		if stufe > 0:
			n.kiste(n.GLATT, mm + mb * Vector3(x, 0, 0.395) + Vector3(0, -0.06, 0), Vector3(2.0 / za - 0.004, 0.13, 0.012), c)
	if schnee > 0.0:
		schneelage(n, mm + mb * Vector3(0, 0.045, 0), Vector3(2.0, 0.07, 0.8), mb)
	# Blechdach, First quer wie bisher
	for s in [-1.0, 1.0]:
		var b := Basis(Vector3.RIGHT, s * wink)
		var m := Vector3(0, 2.85, s * 0.725)
		var L := Vector2(1.45, 0.7).length()
		n.kiste(n.BLECH, m, Vector3(3.4, 0.04, L + 0.02), "c4cacc", b)
		n.kiste(n.BRETTER, m + b * Vector3(0, -0.05, 0), Vector3(3.34, 0.06, L - 0.04), holz, b, ["y+"])
		if stufe > 0:
			for x in range(8):                                    # Stehfalze
				n.kiste(n.BLECH, m + b * Vector3(-1.68 + 0.48 * x, 0.03, 0), Vector3(0.02, 0.04, L), "aeb5b8", b)
			for x in [-1.71, 1.71]:
				n.kiste(n.BALKEN, m + b * Vector3(x, -0.05, 0), Vector3(0.03, 0.16, L + 0.02), weiss, b)
		if schnee > 0.0:
			schneelage(n, m + b * Vector3(0, 0.02 + schnee / 2.0, 0), Vector3(3.46, schnee, L + 0.06), b)
	n.stange(n.BLECH if schnee <= 0.0 else n.SCHNEE, Vector3(-1.72, 3.21 + schnee * 0.7, 0), Vector3(1.72, 3.21 + schnee * 0.7, 0), 0.05 + schnee * 0.5, "aeb5b8")
	# leere Schildtafel vor dem Dachrand
	var text := str(q.get("text", "KIOSK"))
	schild(n, Transform3D(Basis(), Vector3(0, 0, 1.63)), 0, 2.85, clampf(text.length() * 0.36 + 0.4, 2.0, 3.3), 0.56, 0.06, "ddd4be", farbe)
	if stufe > 0:
		for x in [-0.8, 0.8]:
			n.stange(n.BLECH, Vector3(x, 2.66, 1.05), Vector3(x, 2.66, 1.64), 0.02, "6f7678")
			n.stange(n.BLECH, Vector3(x, 3.0, 0.35), Vector3(x, 3.0, 1.64), 0.015, "6f7678")
		for i in range(9):                                       # Lichterkette unter dem Schild
			var x := -1.35 + 2.7 * i / 8.0
			var dy := 0.06 * absf(sin(i * PI / 2.0))
			var ab: int = n.ecken()
			n.kugel(n.FENSTER, Vector3(x, 2.47 - dy, 1.68), Vector3.ONE * 0.035, "ffffff", 6, 4)
			leuchtend(n, ab)
			n.stange(n.BLECH, Vector3(x, 2.50 - dy, 1.68), Vector3(x, 2.55, 1.68), 0.008, "2e2c2a", 4)
		for s in [-1.0, 1.0]:                                    # Tafeln neben der Ausgabe: Angebot (leer) und Glacebilder
			n.kiste(n.BALKEN, v * Vector3(s * 1.21, 1.55, 0.02), Vector3(0.36, 0.74, 0.04), "6a4a30")
			n.kiste(n.GLATT, v * Vector3(s * 1.21, 1.55, 0.042), Vector3(0.30, 0.68, 0.01), "2c3230" if s > 0.0 else "f4f0e4")
		for i in range(6):
			var o := v * Vector3(-1.28 + 0.14 * (i % 2), 1.76 - 0.21 * (i / 2), 0.05)
			n.kiste(n.GLATT, o, Vector3(0.05, 0.10, 0.006), ["d8553a", "7a4a30", "e8a0b0", "6ab0a0", "f0c840", "8a5a9a"][i])
			n.kiste(n.GLATT, o + Vector3(0, -0.07, 0), Vector3(0.016, 0.05, 0.006), "c8a070")
	return n


static func _ware(n, z0: float) -> void:
	"""Regal in der Ausgabe: Flaschen, Dosen, Schachteln, vorn ein Glas mit Süssem"""
	for r in range(2):
		var y := 1.22 + r * 0.36
		n.kiste(n.BALKEN, Vector3(0, y, z0 - 0.68), Vector3(1.76, 0.025, 0.24), "a87c50")
		var za := 17 if n.stufe > 1 else 9
		for i in range(za):
			var x := -0.82 + 1.64 * i / (za - 1.0)
			var c: String = ["c8402c", "e8b832", "4f8a4a", "2f7fae", "e8e0cc", "d87a34"][int(n.zahl() * 5.99)]
			var o := Vector3(x, y + 0.012, z0 - 0.66)
			match (i / 3 + r) % 3:
				0:
					n.stange(n.GLATT, o, o + Vector3(0, 0.17, 0), 0.032, c, 8 if n.stufe > 1 else 5)
					n.stange(n.GLATT, o + Vector3(0, 0.17, 0), o + Vector3(0, 0.25, 0), 0.030, c, 8 if n.stufe > 1 else 5, 0.013)
				1:
					n.stange(n.BLECH, o, o + Vector3(0, 0.12, 0), 0.034, c, 8 if n.stufe > 1 else 5)
				2:
					n.kiste(n.GLATT, o + Vector3(0, 0.10, 0), Vector3(0.085, 0.20, 0.10), c)
	n.stange(n.GLATT, Vector3(0.55, 1.10, z0 - 0.22), Vector3(0.55, 1.28, z0 - 0.22), 0.07, "e8a0b0", 12)
	n.stange(n.GLATT, Vector3(0.55, 1.28, z0 - 0.22), Vector3(0.55, 1.31, z0 - 0.22), 0.075, "c0392b", 12)
	n.kiste(n.BLECH, Vector3(-0.45, 1.20, z0 - 0.30), Vector3(0.34, 0.20, 0.26), "9aa0a4")


# ---- Sanitärgebäude ---------------------------------------------------------------------------------------------------
static func sanitaer(q: Dictionary, stufe: int):
	var w := float(q.get("w", 14.0))
	var d := float(q.get("d", 7.0))
	var saat := float(q.get("saat", 0.0))
	var schnee := float(q.get("schnee", 0.0))
	var n = Netz.new(stufe, saat)
	var putz := Netz.f("ddd6c8").lerp(Netz.f(wahl(["f1e8d6", "e4d8bc", "d6dcd4"], saat, 5.3)), 0.6)
	var laerche := Color.html("#a87c50")
	var frontholz := saat >= 0.5                                # die Front aus Putz oder aus Lärche
	var tr := d + 0.8
	var dach := func(x: float) -> float: return 3.0 + 1.2 * (1.0 - absf(x) / (tr / 2.0)) - 0.09
	var v := seite(0, w, d)
	var text := str(q.get("text", "WC · Dusche"))
	var sb := clampf(text.length() * 0.35 + 0.5, 1.5, w - 0.6)
	var za := maxi(1, int(w / 2.6))
	var ls := []
	var luecken := []
	for i in range(za):
		var x := -w / 2.0 + w * (i + 0.5) / za
		ls.append(_wc_tuer(n, v, x, ["2a6fb0", "c0392b"][i % 2], i % 2 == 0))
		luecken.append([x - 0.52, x + 0.52])
		ls.append(fen(n, v, x, 2.275, 0.5, 0.25, {"sprossen": [0, 0], "rahmen": "e8e6e0", "sims": false, "licht": 1.0, "tief": 0.08}))
		if stufe > 0:
			if absf(x) > sb / 2.0 + 0.25:                          # Leuchte über der Tür wie bisher
				n.kiste(n.BLECH, v * Vector3(x, 2.77, 0.10), Vector3(0.29, 0.03, 0.22), "4c4f50")
				leuchte(n, v * Vector3(x, 2.70, 0.10), Vector3(0.25, 0.10, 0.18))
			else:                                                  # unter dem Schild: flacher Lichtbalken
				leuchte(n, v * Vector3(x, 2.565, 0.06), Vector3(0.45, 0.04, 0.07))
	n.wand(n.BRETTER if frontholz else n.PUTZ, v, w, func(_x): return dach.call(d / 2.0), ls, laerche if frontholz else putz, 0.12, true, 0.0, false, putz if frontholz else null)
	sockel(n, v, w + 0.10, 0.4, luecken, "9a958d")
	schild(n, v, 0, 2.85, sb, 0.44, 0.03, "f3eee2", laerche.darkened(0.2))
	n.kiste(n.FLIESEN, Vector3(0, 0.012, d / 2.0 + 0.45), Vector3(w, 0.025, 0.9), "a8a49a", Basis(), ["y-"])
	# hinten: Waschplatz links aussen, sonst hohe Fenster
	var h := seite(2, w, d)
	var hl := []
	var frei := w * 0.8 - 2.7                                   # von hinten gesehen liegt der Waschplatz rechts (+x)
	var hz := int(frei / 2.4)
	for i in range(hz):
		var hx := -w / 2.0 + frei * (i + 0.5) / hz
		hl.append(fen(n, h, hx, 2.0, 0.9, 0.5, {"sprossen": [0, 1], "rahmen": "e8e6e0", "simsfarbe": "9a958d"}))
	n.wand(n.PUTZ, h, w, func(_x): return dach.call(d / 2.0), hl, putz, 0.12)
	sockel(n, h, w + 0.10, 0.4, [], "9a958d")
	_waschplatz(n, w, d, laerche)
	for k in [1, 3]:
		var t := seite(k, w, d)
		var sl := []
		for x in ([-d * 0.22, d * 0.22] if d > 5.0 else [0.0]):
			sl.append(fen(n, t, x, 2.0, 0.9, 0.5, {"sprossen": [0, 1], "rahmen": "e8e6e0", "simsfarbe": "9a958d"}))
		n.wand(n.PUTZ, t, d, func(_x): return 3.0, sl, putz, 0.12)
		n.wand(n.BRETTER, vor(t, 0.03), d + 0.06, dach, [], laerche, 0.0, true, 2.86, true)
		n.kiste(n.BALKEN, t * Vector3(0, 2.86, 0.035), Vector3(d + 0.08, 0.12, 0.09), laerche.darkened(0.1), t.basis)
		sockel(n, t, d + 0.10, 0.4, [], "9a958d")
	n.satteldach(Transform3D(Basis(Vector3.UP, PI / 2.0), Vector3.ZERO), tr, w + 0.8, 3.0, 1.2, dachfarbe("6e3b2a"), {"dick": 0.08, "holz": laerche, "sparren": false, "schnee": schnee,
			"wandx": d / 2.0, "rohr": [[-1.0, w / 2.0 - 0.18], [-1.0, -w / 2.0 + 0.18], [1.0, w / 2.0 - 0.18]]})
	# Dach: Sonnenkollektoren fürs Duschwasser, Lüftungsrohre
	var a := atan2(1.2, tr / 2.0)
	var b := Basis(Vector3.RIGHT, a)
	if d >= 5.0 and schnee <= 0.0:
		for i in range(3):
			var m := Vector3(w * 0.12 + 1.25 * i, 3.6, tr / 4.0) + b.y * 0.07
			n.kiste(n.BLECH, m, Vector3(1.18, 0.07, 2.0), "8f979a", b)
			n.kiste(n.GLATT, m + b.y * 0.037, Vector3(1.08, 0.008, 1.9), "1c2c40", b)
			if stufe > 1:
				for j in range(1, 6):
					n.kiste(n.GLATT, m + b * Vector3(-0.54 + 0.18 * j, 0.043, 0), Vector3(0.008, 0.004, 1.9), "5f7890", b)
	if stufe > 0:
		for x in [-w * 0.3, -w * 0.3 + 0.7]:
			n.stange(n.BLECH, Vector3(x, 3.7, -0.9 if d > 5.0 else -0.5), Vector3(x, 4.45, -0.9 if d > 5.0 else -0.5), 0.055, "7f8688")
			n.stange(n.BLECH, Vector3(x, 4.45, -0.9 if d > 5.0 else -0.5), Vector3(x, 4.53, -0.9 if d > 5.0 else -0.5), 0.11, "7f8688", 0, 0.02)
	return n


static func _wc_tuer(n, t: Transform3D, x: float, col: String, mann: bool) -> Array:
	"""glatte Tür in Blau oder Rot (0.9 × 2.05 m) mit Lüftungsgitter, Griff und kleiner Figur auf weissem Schildchen"""
	var c := Netz.f(col).lerp(Color.html("#8a8a86"), 0.12)
	var hin := -0.10 if n.stufe > 0 else 0.02
	n.kiste(n.GLATT, t * Vector3(x, 1.025, hin), Vector3(0.9, 2.05, 0.05), c, t.basis)
	if n.stufe > 0:
		for e in [[0.0, 2.08, 1.04, 0.07], [-0.485, 1.025, 0.07, 2.05], [0.485, 1.025, 0.07, 2.05]]:
			n.kiste(n.BLECH, t * Vector3(x + e[0], e[1], 0.01), Vector3(e[2], e[3], 0.05), "d8d8d4", t.basis)
		n.kiste(n.BLECH, t * Vector3(x, 0.14, hin + 0.028), Vector3(0.82, 0.22, 0.01), "a8acae", t.basis)
		n.kiste(n.BLECH, t * Vector3(x - 0.36, 1.04, hin + 0.03), Vector3(0.05, 0.20, 0.012), "c9ccce", t.basis)
		n.stange(n.BLECH, t * Vector3(x - 0.36, 1.06, hin + 0.09), t * Vector3(x - 0.23, 1.06, hin + 0.09), 0.012, "c9ccce")
		n.stange(n.BLECH, t * Vector3(x - 0.36, 1.06, hin + 0.02), t * Vector3(x - 0.36, 1.06, hin + 0.09), 0.012, "c9ccce")
		n.kiste(n.STEIN, t * Vector3(x, 0.0, -0.02), Vector3(0.96, 0.06, 0.22), "a8a49c", t.basis)
	if n.stufe > 1:
		for i in range(4):                                       # Lüftungsschlitze
			n.kiste(n.GLATT, t * Vector3(x, 0.07 + 0.045 * i, hin + 0.034), Vector3(0.70, 0.014, 0.004), "4a4e50", t.basis)
		var y := 1.50
		var z := hin + 0.030
		n.kiste(n.GLATT, t * Vector3(x, y, z), Vector3(0.24, 0.36, 0.01), "f4f2ec", t.basis)
		n.kugel(n.GLATT, t * Vector3(x, y + 0.115, z + 0.005), Vector3(0.030, 0.030, 0.006), "2a2e32", 10, 4)
		if mann:
			n.kiste(n.GLATT, t * Vector3(x, y + 0.02, z + 0.007), Vector3(0.085, 0.12, 0.004), "2a2e32", t.basis)
		else:
			for i in range(4):
				n.kiste(n.GLATT, t * Vector3(x, y + 0.062 - 0.035 * i, z + 0.007), Vector3(0.05 + 0.028 * i, 0.036, 0.004), "2a2e32", t.basis)
		for s in [-0.022, 0.022]:
			n.kiste(n.GLATT, t * Vector3(x + s, y - 0.095, z + 0.007), Vector3(0.030, 0.13, 0.004), "2a2e32", t.basis)
	return [x - 0.45, 0.0, x + 0.45, 2.05]


static func _waschplatz(n, w: float, d: float, holz: Color) -> void:
	"""drei Waschbecken an der Rückwand (Lage wie bisher) mit Plättli, Spiegeln, Wasserhahnen und Ablage"""
	var x0 := -w * 0.3
	var z0 := -d / 2.0
	var mx := x0 + 1.0
	n.kiste(n.FLIESEN, Vector3(mx, 1.05, z0 - 0.01), Vector3(3.1, 1.30, 0.04), "c4d6d8")
	n.kiste(n.BLECH, Vector3(mx, 1.715, z0 - 0.02), Vector3(3.14, 0.03, 0.06), "a8acae")
	for i in range(3):
		var x := x0 + i * 1.0
		n.kiste(n.GLATT, Vector3(x, 0.86, z0 - 0.26), Vector3(0.70, 0.18, 0.46), "eceae4")
		if n.stufe == 0:
			continue
		n.kiste(n.GLATT, Vector3(x, 0.952, z0 - 0.29), Vector3(0.54, 0.006, 0.30), "9aa2a4")
		for e in [[0.0, -0.475, 0.70, 0.05], [0.0, -0.07, 0.70, 0.08]]:
			n.kiste(n.GLATT, Vector3(x + e[0], 0.965, z0 + e[1]), Vector3(e[2], 0.03, e[3]), "f4f2ec")
		for s in [-0.325, 0.325]:
			n.kiste(n.GLATT, Vector3(x + s, 0.965, z0 - 0.27), Vector3(0.05, 0.03, 0.44), "f4f2ec")
		n.stange(n.BLECH, Vector3(x, 0.97, z0 - 0.09), Vector3(x, 1.17, z0 - 0.09), 0.016, "c0c4c6")
		n.stange(n.BLECH, Vector3(x, 1.17, z0 - 0.09), Vector3(x, 1.13, z0 - 0.26), 0.014, "c0c4c6")
		n.kiste(n.BLECH, Vector3(x, 1.20, z0 - 0.09), Vector3(0.09, 0.02, 0.03), "c0c4c6")
		n.stange(n.BLECH, Vector3(x, 0.78, z0 - 0.22), Vector3(x, 0.45, z0 - 0.22), 0.022, "a8acae")
		n.stange(n.BLECH, Vector3(x, 0.45, z0 - 0.22), Vector3(x, 0.45, z0 - 0.02), 0.022, "a8acae")
		n.kiste(n.BALKEN, Vector3(x, 1.46, z0 - 0.045), Vector3(0.56, 0.44, 0.03), holz)
		n.kiste(n.BLECH, Vector3(x, 1.46, z0 - 0.062), Vector3(0.50, 0.38, 0.006), "b4c4cc")
	if n.stufe > 0:
		n.kiste(n.BLECH, Vector3(mx, 2.12, z0 - 0.08), Vector3(1.6, 0.03, 0.16), "4c4f50")
		leuchte(n, Vector3(mx, 2.08, z0 - 0.08), Vector3(1.5, 0.05, 0.10))
