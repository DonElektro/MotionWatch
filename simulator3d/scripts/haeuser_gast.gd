extends RefCounted
## Häuser (Nr. haeuser-1): Laden und Restaurant im Ferienpark, von aussen und innen, gebaut mit haeuser_netz.gd. Masse, Tür und Platz
## wie in bib_objekte.gd (_k_shop, _k_restaurant): Ursprung am Boden in der Mitte, vorn und Tür = +z. Der Innenraum kommt ab Stufe 1.
## Türflügel sind nie im Netz: fluegel(art, q, stufe) gibt sie einzeln (nur für Bilder baut q «offen» = 0 … 1 sie mit ein).
## innen_plan(art, q): Boden, Raum, Tür, Möbel als Hindernisse, Plätze für Leute und Lampen, auch für die Rezeption («reception»,
## gebaut in haeuser_aussen.gd und haeuser_innen.gd). Blickrichtung in Grad: 0 = nach vorn (+z), 90 = nach rechts (+x), wie rotation.y.

const Netz = preload("res://scripts/haeuser_netz.gd")
const Innen = preload("res://scripts/haeuser_innen.gd")

const ARTEN := ["shop", "restaurant"]
const BUNT := ["c8402c", "2f7fae", "e2b43a", "4f8a4a", "8a5a9a", "efe6d2", "d87a34", "3aa0a0", "b83a5a", "7a4a2c", "f0d060", "28486a"]
const OBST := ["d8412f", "e8902a", "7fae3a", "f0cc3c", "8a2f4a", "b8d04a", "c86a2a", "5a8a3a"]
const RAHMEN := "3f4a4c"

# Name: [Haus, q, Auge, Ziel, Bildwinkel, Zeit, Stufe, Lampen [[Ort, Reichweite, Stärke], …]]
const L_LADEN := [[Vector3(-1.9, 2.4, 0.7), 6.0, 0.9], [Vector3(1.6, 2.4, 0.4), 6.0, 0.9], [Vector3(-0.6, 2.5, -1.8), 5.0, 0.7]]
const L_HAUS := [[Vector3(-5.6, 2.6, 1.9), 7.5, 1.0], [Vector3(-3.0, 2.6, -1.4), 7.5, 0.9], [Vector3(4.6, 2.6, 2.6), 7.5, 0.9], [Vector3(5.4, 3.0, -3.2), 5.0, 0.9]]
const L_LADEN_AB := [[Vector3(-1.9, 2.4, 0.7), 6.0, 1.3], [Vector3(1.6, 2.4, 0.4), 6.0, 1.3], [Vector3(0, 2.3, 4.4), 6.0, 0.8]]
const L_HAUS_AB := [[Vector3(-5.6, 2.6, 1.9), 7.5, 1.4], [Vector3(-3.0, 2.6, -1.4), 7.5, 1.2], [Vector3(4.6, 2.6, 2.6), 7.5, 1.3], [Vector3(5.4, 3.0, -3.2), 5.0, 1.0],
		[Vector3(-2.0, 3.0, 5.7), 5.0, 0.8], [Vector3(2.0, 3.0, 5.7), 5.0, 0.8]]
const ANSICHTEN := {
	"laden_vorn": ["shop", {"offen": 0.0}, Vector3(5.5, 2.3, 11.5), Vector3(-0.3, 1.6, 1.5), 46.0, "tag", 2, L_LADEN],
	"laden_hinten": ["shop", {"offen": 0.0}, Vector3(-8.5, 4.6, -9.0), Vector3(0, 1.4, 0), 46.0, "tag", 2, L_LADEN],
	"laden_innen_tuer": ["shop", {"offen": 1.0}, Vector3(2.7, 1.7, 2.6), Vector3(-1.2, 1.1, -1.2), 80.0, "tag", 2, L_LADEN],
	"laden_innen_kasse": ["shop", {"offen": 1.0}, Vector3(-2.6, 1.7, 1.6), Vector3(2.6, 1.0, -0.6), 78.0, "tag", 2, L_LADEN],
	"laden_innen_regal": ["shop", {"offen": 1.0}, Vector3(1.5, 1.6, -1.8), Vector3(-3.0, 1.0, -1.4), 78.0, "tag", 2, L_LADEN],
	"laden_innen_front": ["shop", {"offen": 1.0}, Vector3(-2.7, 1.8, -1.9), Vector3(0.6, 0.8, 2.2), 78.0, "tag", 2, L_LADEN],
	"laden_mittel": ["shop", {"offen": 1.0}, Vector3(2.7, 1.7, 2.6), Vector3(-1.2, 1.1, -1.2), 80.0, "tag", 1, L_LADEN],
	"laden_abend": ["shop", {"offen": 1.0, "saat": 0.4, "schnee": 0.2}, Vector3(4.6, 1.9, 10.0), Vector3(-0.3, 1.6, 1.5), 48.0, "abend", 2, L_LADEN_AB],
	"laden_fern": ["shop", {}, Vector3(5.5, 2.3, 11.5), Vector3(-0.3, 1.6, 1.5), 46.0, "tag", 0, []],
	"hofladen_vorn": ["shop", {"w": 7.0, "d": 5.0, "saat": 0.7, "offen": 0.0}, Vector3(-4.5, 2.3, 10.5), Vector3(0, 1.6, 1.5), 46.0, "tag", 2, L_LADEN],
	"hofladen_innen": ["shop", {"w": 7.0, "d": 5.0, "saat": 0.7, "offen": 1.0}, Vector3(2.4, 1.7, 2.1), Vector3(-1.0, 1.1, -1.2), 82.0, "tag", 2, L_LADEN],
	"haus_vorn": ["restaurant", {"offen": 0.0}, Vector3(10.5, 3.2, 17.5), Vector3(-0.4, 3.0, 2.0), 46.0, "tag", 2, L_HAUS],
	"haus_tuer": ["restaurant", {"offen": 1.0}, Vector3(-3.2, 2.1, 10.6), Vector3(0.3, 2.6, 4.6), 55.0, "tag", 2, L_HAUS],
	"haus_oben": ["restaurant", {"offen": 0.0}, Vector3(-15.0, 10.5, 14.0), Vector3(0, 3.2, 0), 46.0, "tag", 2, L_HAUS],
	"haus_hinten": ["restaurant", {"offen": 0.0}, Vector3(14.0, 4.0, -14.5), Vector3(0, 3.0, 0), 46.0, "tag", 2, L_HAUS],
	"haus_innen_tuer": ["restaurant", {"offen": 1.0}, Vector3(0.0, 2.3, 4.5), Vector3(0.6, 1.6, -2.0), 85.0, "tag", 2, L_HAUS],
	"haus_innen_theke": ["restaurant", {"offen": 1.0}, Vector3(1.9, 2.35, 2.3), Vector3(5.6, 1.7, -1.4), 75.0, "tag", 2, L_HAUS],
	"haus_innen_stube": ["restaurant", {"offen": 1.0}, Vector3(0.9, 2.4, 1.2), Vector3(-5.6, 1.3, -0.8), 80.0, "tag", 2, L_HAUS],
	"haus_innen_ecke": ["restaurant", {"offen": 1.0}, Vector3(-7.4, 2.6, -4.4), Vector3(2.0, 1.3, 1.4), 80.0, "tag", 2, L_HAUS],
	"haus_mittel": ["restaurant", {"offen": 1.0}, Vector3(0.0, 2.3, 4.5), Vector3(0.6, 1.6, -2.0), 85.0, "tag", 1, L_HAUS],
	"haus_abend": ["restaurant", {"offen": 1.0, "saat": 0.35, "schnee": 0.22}, Vector3(-8.5, 2.8, 15.5), Vector3(0.2, 3.0, 2.0), 46.0, "abend", 2, L_HAUS_AB],
	"haus_fern": ["restaurant", {}, Vector3(10.5, 3.2, 17.5), Vector3(-0.4, 3.0, 2.0), 46.0, "tag", 0, []],
}


static func hat(art: String) -> bool:
	return art in ARTEN


static func baue(art: String, q := {}, stufe := 2):
	match art:
		"shop":
			return laden(q, stufe)
		"restaurant":
			return restaurant(q, stufe)
	return null


static func _seite(k: int, w: float, d: float) -> Transform3D:
	"""die vier Wände: 0 vorn, 1 rechts, 2 hinten, 3 links (wie haeuser_aussen.gd seite())"""
	var b := Basis(Vector3.UP, [0.0, PI / 2.0, PI, -PI / 2.0][k])
	return Transform3D(b, b * Vector3(0, 0, (d if k % 2 == 0 else w) / 2.0))


static func _ort(x: float, y: float, z: float) -> Transform3D:
	return Transform3D(Basis(), Vector3(x, y, z))


static func _farbe(liste: Array, saat: float, k: int) -> String:
	return liste[(int(saat * 10.0) + k) % liste.size()]


# =======================================================================================================================
# Pläne: wo was steht (die Bauteile unten lesen dieselben Zahlen)
# =======================================================================================================================
static func innen_plan(art: String, q := {}) -> Dictionary:
	match art:
		"shop":
			return _plan_laden(q)
		"restaurant":
			return _plan_restaurant(q)
		"reception":
			return _plan_rezeption(q)
	return {}


static func _plan_laden(q: Dictionary) -> Dictionary:
	var w := float(q.get("w", 8.0))
	var d := float(q.get("d", 6.0))
	var iw := w / 2.0 - 0.18                                   # halbe Innenmasse
	var it := d / 2.0 - 0.18
	var gross := d > 5.8
	var kz0 := maxf(-1.0, -it + 0.4 + 1.12)                     # Kasse: hinterer Rand
	var g0 := -it + 0.4 + 1.15                                 # Mittelregal: hinterer Rand
	var gx0 := -iw + 0.37 + 1.15
	var gx1 := iw - 1.72 - 1.2
	var m := {"rueck": [-0.75, -it + 0.2, 2.0 * iw - 1.5, 0.4],                        # [Mitte x, z, Breite, Tiefe]
			"kuehl": [iw - 0.75, -it + 0.33, 1.45, 0.62],
			"links": [-iw + 0.185, (g0 - 0.35) if gross else (g0 + 0.1), 1.5 if gross else 1.3, 0.37],
			"gondel": [(gx0 + gx1) / 2.0, g0 + 0.33, gx1 - gx0, 0.66],
			"kasse": [iw - 1.42, kz0 + 0.9, 0.6, 1.8],
			"truhe": [-iw + 0.42, it - 1.55 if gross else it - 1.15, 0.78, 1.9 if gross else 1.3],
			"obst": [-w * 0.15 + (0.35 if gross else 0.45), it - 0.28, w * 0.55 - (0.9 if gross else 1.1), 0.52]}
	if gross:
		m["insel"] = [-0.75, it - 0.55 - 1.14 - 0.3, 1.9, 0.6]
	var hoehen := {"rueck": 2.0, "kuehl": 2.05, "links": 2.0, "gondel": 1.45, "kasse": 1.0, "truhe": 0.9, "obst": 1.0, "insel": 1.0}
	var hin := []
	for k in m:
		hin.append([m[k][0], m[k][1], m[k][2], m[k][3], hoehen[k]])
	var pl := [[iw - 0.62, kz0 + 0.75, -90.0, "arbeitet"], [iw - 1.42 - 0.75, kz0 + 0.75, 90.0, "steht"],
			[m["rueck"][0] - 0.6, -it + 0.4 + 0.5, 180.0, "steht"], [m["obst"][0] + 0.3, m["obst"][1] - 0.72, 0.0, "steht"]]
	if gross:
		pl.append([m["truhe"][0] + 0.85, m["truhe"][1] + 0.2, -90.0, "steht"])
	return {"boden": 0.02, "raum": Rect2(-iw, -it, 2.0 * iw, 2.0 * it), "decke": 2.9, "tuer": [w * 0.3, d / 2.0, 1.2, 2.2],
			"fluegel": "zwei Glasflügel, schieben zur Seite in die Wand", "hindernisse": hin, "plaetze": pl, "moebel": m,
			"lampen": [[-iw * 0.5, 2.55, 0.7], [gx1 * 0.8, 2.55, 0.7], [iw - 1.42, 2.3, kz0 + 0.9], [-iw * 0.5, 2.55, -it + 1.0], [gx1 * 0.8, 2.55, -it + 1.0]]}


static func _plan_restaurant(q: Dictionary) -> Dictionary:
	var w := float(q.get("w", 16.0))
	var d := float(q.get("d", 10.0))
	var iw := w / 2.0 - 0.18
	var it := d / 2.0 - 0.18
	var kz := -d * 0.16                                        # Trennwand zur Küche
	var kx := w * 0.1125                                       # linke Ecke der Küche
	var tische := []                                           # [x, z]
	for z in [it - 1.52, it - 4.42, it - 7.32]:
		for x in [-iw + 0.82, -iw + 3.42, -iw + 5.95]:
			tische.append([x, z])
	for x in [iw - 5.40, iw - 3.10, iw - 0.82]:
		tische.append([x, it - 1.52])
	var hin := []
	for t in tische:
		hin.append([t[0], t[1], 1.2, 1.74, 0.95])
	var tx0 := kx + 1.6                                        # Theke von hier bis zur rechten Wand
	var theke := [(tx0 + iw) / 2.0, kz + 1.55, iw - tx0, 0.6]
	hin.append([theke[0], theke[1], theke[2], theke[3], 1.12])
	hin.append([(kx + iw) / 2.0, (kz - it) / 2.0, iw - kx, it + kz, 3.0])              # Küche: Kulisse hinter der Wand
	hin.append([0.55, -it + 0.5, 1.5, 1.0, 2.0])               # Kachelofen
	var hocker := []
	for k in range(4):
		hocker.append([tx0 + 0.55 + k * 1.05, kz + 2.13])
		hin.append([tx0 + 0.55 + k * 1.05, kz + 2.13, 0.36, 0.36, 0.75])
	hin.append([-iw + 0.3, -it + 0.3, 0.55, 0.55, 1.5])         # Pflanze
	var t0: Array = tische[0]
	var t4: Array = tische[4]
	return {"boden": 0.6, "raum": Rect2(-iw, -it, 2.0 * iw, 2.0 * it), "decke": 3.7, "tuer": [0.0, d / 2.0, 1.4, 2.3],
			"fluegel": "zwei Holzflügel mit Glas, drehen nach innen", "hindernisse": hin,
			"plaetze": [[tx0 + 1.9, kz + 0.72, 0.0, "arbeitet"], [t0[0] - 0.29, t0[1] - 0.64, 0.0, "sitzt"], [t0[0] + 0.29, t0[1] + 0.64, 180.0, "sitzt"],
					[t4[0] - 0.29, t4[1] + 0.64, 180.0, "sitzt"], [0.2, kz + 1.9, 90.0, "steht"]],
			"lampen": [[-iw + 0.82, 2.55, it - 1.52], [-iw + 3.42, 2.55, it - 4.42], [-iw + 5.95, 2.55, it - 7.32], [iw - 3.1, 2.55, it - 1.52],
					[tx0 + 1.2, 2.75, theke[1]], [tx0 + 3.2, 2.75, theke[1]], [(kx + iw) / 2.0, 3.3, (kz - it) / 2.0]],
			"tische": tische, "theke": theke, "hocker": hocker, "kueche": [kx, kz], "treppe": [2.2, 0.95, 3, 0.3],
			"sitzhoehe": 0.46}


static func _plan_rezeption(q: Dictionary) -> Dictionary:
	"""die Rezeption aus haeuser_aussen.gd / haeuser_innen.gd (Möbel stehen dort fest für 12 × 8 m)"""
	var w := float(q.get("w", 12.0))
	var d := float(q.get("d", 8.0))
	var sz := -d * 0.20
	var hz := -d / 2.0 + 0.2
	return {"boden": 0.02, "raum": Rect2(-w / 2.0 + 0.18, -d / 2.0 + 0.18, w - 0.36, d - 0.36), "decke": 3.0, "tuer": [w * 0.3, d / 2.0, 1.6, 2.2],
			"fluegel": "zwei Glasflügel, schieben zur Seite in die Wand",
			"hindernisse": [[2.2, sz + 0.04, 4.8, 0.75, 1.1], [-0.05, sz - 0.72, 0.62, 1.3, 1.1], [5.1, hz + 0.16, 1.1, 0.32, 1.9], [-1.9, hz + 0.1, 1.9, 0.24, 2.15],
					[-5.2, 0.9, 0.85, 2.3, 0.95], [-3.0, -0.35, 1.25, 1.0, 0.95], [-2.35, 1.6, 1.1, 1.3, 0.95], [-3.75, 0.95, 0.96, 0.96, 0.46],
					[-5.45, -0.75, 0.7, 0.7, 1.5], [5.35, 3.3, 0.7, 0.7, 1.3]],
			"plaetze": [[1.2, sz - 0.75, 0.0, "arbeitet"], [3.3, sz - 0.75, 0.0, "arbeitet"], [2.3, sz + 0.95, 180.0, "steht"], [-5.2, 0.45, 90.0, "sitzt"],
					[-1.9, hz + 0.85, 180.0, "steht"]],
			"lampen": [[-3.75, 2.15, 0.95], [1.0, 2.2, sz], [2.4, 2.2, sz], [3.8, 2.2, sz]], "sitzhoehe": 0.5}


# =======================================================================================================================
# Türflügel
# =======================================================================================================================
static func fluegel(art: String, q := {}, stufe := 2) -> Array:
	"""je Flügel [Netz, Ort, «dreh»|«schieb», Weg]. dreh: Ursprung an der Angel, Weg in Grad um y (ganz offen). schieb: Ursprung in der
	Flügelmitte am Boden, Weg in m längs x. Stufe 0: leer (die Tür ist dort im Hausnetz, geschlossen und undurchsichtig)"""
	var out := []
	if stufe < 1:
		return out
	for e in _fluegel_masse(art, q):
		var n = Netz.new(stufe, float(q.get("saat", 0.0)))
		_ein_fluegel(n, art, Transform3D(), e, q)
		out.append([n, e[0], e[1], e[2]])
	return out


static func _fluegel_masse(art: String, q: Dictionary) -> Array:
	"""[Ort, Weise, Weg, Breite, Höhe, Seite]"""
	var p := innen_plan(art, q)
	if p.is_empty():
		return []
	var t: Array = p["tuer"]
	var b: float = t[2] / 2.0
	var out := []
	for s in [-1.0, 1.0]:
		if art == "restaurant":
			out.append([Vector3(t[0] + s * b, 0.6, t[1] - 0.13), "dreh", -s * 88.0, b, t[3], s])
		else:
			out.append([Vector3(t[0] + s * b / 2.0, 0.0, t[1] - (0.13 if art == "reception" else 0.09)), "schieb", s * (b - (0.08 if art == "reception" else 0.04)), b, t[3], s])
	return out


static func _ein_fluegel(n, art: String, t: Transform3D, e: Array, q: Dictionary) -> void:
	var b: float = e[3]
	var h: float = e[4]
	if art != "restaurant":
		for r in [[0, 0.05, b, 0.1], [0, h - 0.04, b, 0.08], [-b / 2 + 0.03, h / 2, 0.06, h - 0.18], [b / 2 - 0.03, h / 2, 0.06, h - 0.18]]:
			n.kiste(n.BLECH, t * Vector3(r[0], r[1], 0), Vector3(r[2], r[3], 0.05), RAHMEN, t.basis)
		n.scheibe(t * Vector3(-b / 2, 0.1, 0), t * Vector3(b / 2, 0.1, 0), t * Vector3(b / 2, h - 0.08, 0), t * Vector3(-b / 2, h - 0.08, 0))
		n.kiste(n.GLATT, t * Vector3(0, 1.25, 0.004), Vector3(b - 0.12, 0.05, 0.004), "e8eef0", t.basis)
		return
	var s: float = e[5]                                        # Holzflügel: Angel bei x = 0, reicht zur Türmitte
	var c: Color = Color.html("#5a3a22")
	var m := t * _ort(-s * b / 2.0, 0, 0)
	b -= 0.012
	for r in [[0, 0.10, b - 0.2, 0.2], [0, 0.93, b - 0.2, 0.14], [0, h - 0.07, b - 0.2, 0.12], [-b / 2 + 0.05, h / 2, 0.1, h - 0.02], [b / 2 - 0.05, h / 2, 0.1, h - 0.02]]:
		n.kiste(n.BALKEN, m * Vector3(r[0], r[1], 0), Vector3(r[2], r[3], 0.055), c, m.basis)
	n.kiste(n.BRETTER, m * Vector3(0, 0.53, 0), Vector3(b - 0.2, 0.66, 0.028), c.lightened(0.08), m.basis)
	n.kiste(n.BALKEN, m * Vector3(0, 1.6, 0), Vector3(b - 0.2, 0.03, 0.03), c, m.basis)
	n.kiste(n.BALKEN, m * Vector3(0, 1.6, 0), Vector3(0.03, h - 1.13, 0.03), c, m.basis)
	n.scheibe(m * Vector3(-b / 2 + 0.1, 1.0, 0), m * Vector3(b / 2 - 0.1, 1.0, 0), m * Vector3(b / 2 - 0.1, h - 0.13, 0), m * Vector3(-b / 2 + 0.1, h - 0.13, 0))
	var gx := -s * (b / 2.0 - 0.05)
	for z in [-1.0, 1.0]:                                      # Griffe innen und aussen
		n.stange(n.BLECH, m * Vector3(gx, 0.95, z * 0.07), m * Vector3(gx, 1.3, z * 0.07), 0.012, "c9b98a", 6)
		for y in [0.98, 1.27]:
			n.stange(n.BLECH, m * Vector3(gx, y, z * 0.025), m * Vector3(gx, y, z * 0.07), 0.008, "c9b98a", 4)


static func _fluegel_ins_netz(n, art: String, q: Dictionary) -> void:
	"""nur für Bilder: q «offen» 0 … 1"""
	if n.stufe < 1 or not q.has("offen"):
		return
	var auf := float(q["offen"])
	for e in _fluegel_masse(art, q):
		var t := Transform3D(Basis(), e[0])
		if e[1] == "dreh":
			t.basis = Basis(Vector3.UP, deg_to_rad(float(e[2]) * auf))
		else:
			t.origin.x += float(e[2]) * auf
		_ein_fluegel(n, art, t, e, q)


# =======================================================================================================================
# Laden
# =======================================================================================================================
static func laden(q: Dictionary, stufe: int):
	var w := float(q.get("w", 8.0))
	var d := float(q.get("d", 6.0))
	var saat := float(q.get("saat", 0.0))
	var schnee := float(q.get("schnee", 0.0))
	var n = Netz.new(stufe, saat)
	var putz: String = _farbe(["f0e6d0", "efe2c4", "e9e4d8", "f0dcc4"], saat, 0)
	var gruen: String = _farbe(["2e7d32", "2e7d32", "2f6f8a", "a8402f"], saat, 0)
	var holz := Color.html("#a87c50")
	var klar := stufe > 0
	var v := _seite(0, w, d)
	var hoch := func(_x): return 3.32
	var tx := w * 0.3
	var fm := -w * 0.15                                        # Schaufenster wie bisher
	var fb := w * 0.55
	var lo := []
	for k in range(3):
		lo.append(n.fenster(v, fm - fb / 2.0 + fb * (k + 0.5) / 3.0, 0.4, fb / 3.0 - 0.07, 2.0, {"sprossen": [0, 0], "rahmen": RAHMEN, "sims": false, "klar": klar, "licht": 1.0, "tief": 0.10}))
	var tl := [tx - 0.6, 0.0, tx + 0.6, 2.2]
	if stufe > 0:
		lo.append(tl)
	else:
		n.viereck(n.FENSTER, [v * Vector3(tl[0], 0, 0.02), v * Vector3(tl[2], 0, 0.02), v * Vector3(tl[2], 2.2, 0.02), v * Vector3(tl[0], 2.2, 0.02)], Vector3.BACK,
				[Vector2(), Vector2(1.2, 0), Vector2(1.2, 2.2), Vector2(0, 2.2)], [Color(0.3, 0.55, 1), Color(0.3, 0.55, 1), Color(0.3, 0.55, 1), Color(0.3, 0.55, 1)], 0.3)
	n.wand(n.PUTZ, v, w, hoch, lo, putz, 0.18)
	# Rahmen aus Holz um Schaufenster und Tür, Sockel
	for e in [[fm - fb / 2.0 - 0.05, 1.3, 0.12, 2.3], [fm + fb / 2.0 + 0.05, 1.3, 0.12, 2.3], [tx - 0.67, 1.12, 0.12, 2.24], [tx + 0.67, 1.12, 0.12, 2.24]]:
		n.kiste(n.BALKEN, v * Vector3(e[0], e[1], 0.02), Vector3(e[2], e[3], 0.07), holz)
	n.kiste(n.BALKEN, v * Vector3(fm, 2.46, 0.02), Vector3(fb + 0.22, 0.13, 0.07), holz)
	n.kiste(n.BALKEN, v * Vector3(tx, 2.28, 0.03), Vector3(1.5, 0.14, 0.09), holz)
	n.kiste(n.BALKEN, v * Vector3(fm, 0.37, 0.05), Vector3(fb + 0.26, 0.06, 0.18), holz.lightened(0.1))
	n.kiste(n.STEIN, v * Vector3((tl[0] - 0.12 - w / 2.0 - 0.04) / 2.0, 0.17, 0.03), Vector3(tl[0] - 0.12 + w / 2.0 + 0.04, 0.34, 0.07), "a39c90")
	n.kiste(n.STEIN, v * Vector3((tl[2] + 0.12 + w / 2.0 + 0.04) / 2.0, 0.17, 0.03), Vector3(w / 2.0 + 0.04 - tl[2] - 0.12, 0.34, 0.07), "a39c90")
	var seiten := {1: [], 2: [], 3: []}
	for k in [1, 2, 3]:
		var t := _seite(k, w, d)
		var bb := w if k == 2 else d
		var ls := []
		if k != 2:
			for x in [-bb * 0.25, bb * 0.25]:                       # hohe Fenster über den Regalen
				var nb := 1.1
				if k == 3 or x < 0.0:
					ls.append(n.fenster(t, x, 2.12, nb, 0.55, {"sprossen": [0, 1], "rahmen": RAHMEN, "klar": klar, "licht": 1.0, "simsfarbe": "8a8f90"}))
		n.wand(n.PUTZ, t, bb, hoch, ls, putz, 0.14)
		seiten[k] = ls
		n.kiste(n.STEIN, t * Vector3(0, 0.17, 0.03), Vector3(bb + 0.08, 0.34, 0.07), "a39c90", t.basis)
	if stufe > 0:                                              # hinten eine Lagertür, Kästen mit Harassen
		var h := _seite(2, w, d)
		n.tuer(h * _ort(0, 0, 0.09), w * 0.22, 0.02, 0.95, 2.05, "6a7478", {"tief": 0.03})
		for k in range(4):
			n.kiste(n.BALKEN, h * Vector3(-w * 0.2 + (k % 2) * 0.5, 0.16 + (k / 2) * 0.31, 0.32), Vector3(0.46, 0.29, 0.36), [holz, holz.darkened(0.2)][k % 2], h.basis)
	# Flachdach mit Holzrand und Blech, gleich hoch wie bisher (3.5 m)
	n.kiste(n.BRETTER, Vector3(0, 3.35, 0), Vector3(w + 0.52, 0.06, d + 0.52), holz.lightened(0.06))
	for k in range(4):
		var t := _seite(k, w + 0.56, d + 0.56)
		var bb: float = (w if k % 2 == 0 else d) + 0.56
		n.kiste(n.BALKEN, t * Vector3(0, 3.41, 0), Vector3(bb + 0.04, 0.18, 0.04), holz.darkened(0.08), t.basis)
		n.kiste(n.BLECH, t * Vector3(0, 3.505, -0.05), Vector3(bb + 0.06, 0.03, 0.16), "4c4f50", t.basis)
	n.kiste(n.KIES, Vector3(0, 3.42, 0), Vector3(w + 0.5, 0.08, d + 0.5), "a7a39a")
	if stufe > 0:
		n.kiste(n.BLECH, Vector3(-w * 0.22, 3.62, -d * 0.2), Vector3(0.9, 0.36, 0.7), "9aa0a2")        # Lüftung
		n.kiste(n.GLATT, Vector3(-w * 0.22, 3.62, -d * 0.2 + 0.352), Vector3(0.7, 0.22, 0.01), "3a3f42")
		for s in [-1.0, 1.0]:
			n.stange(n.BLECH, Vector3(s * (w / 2.0 + 0.09), 0.05, -d / 2.0 + 0.2), Vector3(s * (w / 2.0 + 0.09), 3.32, -d / 2.0 + 0.2), 0.04, "6f7678")
	if schnee > 0.0:
		n.kiste(n.SCHNEE, Vector3(0, 3.50 + schnee / 2.0, 0), Vector3(w + 0.52, schnee, d + 0.52), "f4f7fb")
	# Schildtafel (Schrift kommt aus dem Simulator)
	var z1 := d / 2.0
	n.kiste(n.GLATT, Vector3(0, 3.0, z1 + 0.1), Vector3(w * 0.9, 0.62, 0.10), gruen)
	if stufe > 0:
		for e in [[0, 0.31, w * 0.9 + 0.06, 0.035], [0, -0.31, w * 0.9 + 0.06, 0.035], [-w * 0.45, 0, 0.035, 0.62], [w * 0.45, 0, 0.035, 0.62]]:
			n.kiste(n.BALKEN, Vector3(e[0], 3.0 + e[1], z1 + 0.105), Vector3(e[2], e[3], 0.12), holz.lightened(0.15))
	_markise(n, w * 0.9, z1, gruen, schnee)
	_auslage(n, w, z1, holz, stufe)
	if stufe > 0:
		n.kiste(n.FLIESEN, Vector3(tx, 0.012, z1 + 0.4), Vector3(1.5, 0.024, 0.75), "4a4a48")
		_laden_innen(n, q, w, d, lo, seiten)
		_fluegel_ins_netz(n, "shop", q)
	return n


static func _markise(n, b: float, z0: float, col, schnee: float) -> void:
	"""gestreifte Markise, 1.6 m tief, mit Gestell und Volant"""
	var oben := 2.66
	var unten := 2.36
	var tief := 1.55
	var streif := 8
	var wk := atan2(oben - unten, tief)
	var L := Vector2(tief, oben - unten).length()
	var ba := Basis(Vector3.RIGHT, wk)
	for i in range(streif):
		var c: String = "f2f2ee" if i % 2 == 0 else str(col)
		var x := -b / 2.0 + b * (i + 0.5) / streif
		n.kiste(n.GLATT, Vector3(x, (oben + unten) / 2.0, z0 + 0.03 + tief / 2.0), Vector3(b / streif, 0.02, L), c, ba)
		if n.stufe > 0:
			n.kiste(n.GLATT, Vector3(x, unten - 0.07, z0 + 0.03 + tief), Vector3(b / streif, 0.15, 0.015), c)
			if n.stufe > 1:                                        # kleine Bögen unten am Volant
				var bb := b / streif / 3.0
				for k in range(3):
					n.stange(n.GLATT, Vector3(x + (k - 1) * bb, unten - 0.145, z0 + 0.024 + tief), Vector3(x + (k - 1) * bb, unten - 0.145, z0 + 0.036 + tief), bb / 2.0, c, 8)
	if n.stufe > 0:
		n.stange(n.BLECH, Vector3(-b / 2.0, unten, z0 + tief), Vector3(b / 2.0, unten, z0 + tief), 0.022, "c9ccce")
		n.stange(n.BLECH, Vector3(-b / 2.0, oben, z0 + 0.04), Vector3(b / 2.0, oben, z0 + 0.04), 0.045, "c9ccce")
		for s in [-1.0, 1.0]:
			n.stange(n.BLECH, Vector3(s * (b / 2.0 - 0.1), 2.0, z0 + 0.02), Vector3(s * (b / 2.0 - 0.1), unten - 0.02, z0 + tief), 0.016, "c9ccce")
	if schnee > 0.0:
		n.kiste(n.SCHNEE, Vector3(0, (oben + unten) / 2.0 + schnee * 0.22, z0 + 0.03 + tief / 2.0), Vector3(b, schnee * 0.4, L), "f4f7fb", ba)


static func _harasse(n, t: Transform3D, g: Vector3, holz: Color, sorte: int, kugeln: int) -> void:
	"""Holzkiste mit Obst oder Gemüse, t = Mitte unten"""
	if n.stufe < 1:
		n.kiste(n.BALKEN, t * Vector3(0, g.y / 2, 0), g, holz, t.basis)
		n.kiste(n.LAUB, t * Vector3(0, g.y, 0), Vector3(g.x - 0.05, 0.1, g.z - 0.05), OBST[sorte % OBST.size()], t.basis)
		return
	n.kiste(n.BALKEN, t * Vector3(0, 0.02, 0), Vector3(g.x, 0.03, g.z), holz.darkened(0.2), t.basis)
	for s in [-1.0, 1.0]:
		n.kiste(n.BALKEN, t * Vector3(s * (g.x / 2 - 0.01), g.y / 2, 0), Vector3(0.02, g.y, g.z), holz.darkened(0.08), t.basis)
		if n.stufe > 1:
			for y in [0.28, 0.78]:
				n.kiste(n.BALKEN, t * Vector3(0, g.y * y, s * (g.z / 2)), Vector3(g.x, g.y * 0.40, 0.016), holz, t.basis)
		else:
			n.kiste(n.BALKEN, t * Vector3(0, g.y / 2, s * (g.z / 2)), Vector3(g.x, g.y, 0.016), holz, t.basis)
	var c := Color.html("#" + OBST[sorte % OBST.size()])
	n.kiste(n.LAUB, t * Vector3(0, g.y * 0.72, 0), Vector3(g.x - 0.05, 0.02, g.z - 0.03), c.darkened(0.45), t.basis)
	if n.stufe < 2:
		n.kugel(n.LAUB, t * Vector3(0, g.y * 0.72, 0), Vector3(g.x * 0.45, g.y * 0.55, g.z * 0.42), c, 6, 3)
		return
	var nx := maxi(2, int(g.x / 0.11))
	var nz := maxi(2, int(ceil(float(kugeln) / nx)))
	for i in range(nx * nz):
		var x := (float(i % nx) + 0.5) / nx - 0.5
		var z := (float(i / nx) + 0.5) / nz - 0.5
		var lang := 1.7 if sorte % OBST.size() in [5, 7] else 1.0           # Gurken, Zucchetti
		n.kugel(n.GLATT, t * Vector3(x * (g.x - 0.05) + 0.015 * (n.zahl() - 0.5), g.y * (0.86 + 0.16 * n.zahl()), z * (g.z - 0.05)),
				Vector3(0.05 * lang, 0.05, 0.052), c.darkened(0.16 * n.zahl()).lightened(0.10 * n.zahl()), 6, 3)


static func _auslage(n, w: float, z1: float, holz: Color, stufe: int) -> void:
	"""drei Kisten mit Obst und die Glacetruhe vor dem Schaufenster (Platz wie bisher)"""
	for i in range(3):
		var x := -w * 0.35 + i * 0.7
		var t := Transform3D(Basis(Vector3.RIGHT, 0.16 if stufe > 0 else 0.0), Vector3(x, 0.44, z1 + 0.5))
		_harasse(n, t, Vector3(0.6, 0.30, 0.42), holz, [1, 2, 0][i], 16)
		if stufe > 0:
			for s in [-0.24, 0.24]:
				n.kiste(n.BALKEN, Vector3(x + s, 0.23, z1 + 0.35), Vector3(0.05, 0.46, 0.05), holz.darkened(0.25))
				n.kiste(n.BALKEN, Vector3(x + s, 0.19, z1 + 0.66), Vector3(0.05, 0.38, 0.05), holz.darkened(0.25))
		else:
			n.kiste(n.BALKEN, Vector3(x, 0.22, z1 + 0.5), Vector3(0.1, 0.44, 0.1), holz.darkened(0.25))
	var tr := Vector3(w * 0.08, 0.45, z1 + 0.4)
	n.kiste(n.GLATT, tr + Vector3(0, -0.01, 0), Vector3(0.9, 0.80, 0.6), "e6eef5")
	if stufe > 0:
		n.kiste(n.GLATT, tr + Vector3(0, -0.42, 0), Vector3(0.84, 0.06, 0.54), "3a3f42")
		n.kiste(n.GLATT, tr + Vector3(0, 0.05, 0.302), Vector3(0.9, 0.18, 0.004), "4f9fc8")
		n.kiste(n.BLECH, tr + Vector3(0, 0.40, 0), Vector3(0.92, 0.05, 0.62), "c9ccce")
		n.kiste(n.GLATT, tr + Vector3(0, 0.427, 0), Vector3(0.80, 0.008, 0.50), "9fc4d4")
		n.kiste(n.BLECH, tr + Vector3(0.02, 0.44, 0), Vector3(0.03, 0.02, 0.50), "c9ccce")
		for i in range(3):                                      # Bild mit drei Glacen, ohne Schrift
			n.kiste(n.GLATT, tr + Vector3(-0.28 + i * 0.28, -0.17, 0.303), Vector3(0.09, 0.15, 0.004), ["e87a9a", "7a4a2c", "f0d060"][i])
			n.kiste(n.GLATT, tr + Vector3(-0.28 + i * 0.28, -0.28, 0.303), Vector3(0.02, 0.07, 0.004), "d8b888")


# ---- Laden innen ------------------------------------------------------------------------------------------------------
static func _ware(n, t: Transform3D, b: float, h: float, tief: float, art: int, c: String) -> void:
	"""eine Packung im Regal, t = Mitte unten, vorn +z"""
	match art:
		0:                                                      # Flasche
			_flasche(n, t.origin, h, b * 0.42, c, 5)
		1:                                                      # Dose, Glas
			_mantel(n, t.origin, t * Vector3(0, h * 0.62, 0), b * 0.45, b * 0.45, c, 7)
			_kreis(n, t * Vector3(0, h * 0.62 - 0.004, 0), b * 0.45, "d8dcde", 7)
		_:                                                      # Schachtel, Beutel
			n.kiste(n.GLATT, t * Vector3(0, h / 2, 0), Vector3(b * 0.92, h, tief), c, t.basis, ["y-", "z-"])
			n.kiste(n.GLATT, t * Vector3(0, h * 0.58, tief / 2 + 0.002), Vector3(b * 0.66, h * 0.32, 0.002), "f4efe0" if c != "efe6d2" else "c8402c", t.basis, ["x+", "x-", "y+", "y-", "z-"])


static func _regal(n, t: Transform3D, b: float, h: float, tief: float, boeden: int, holz: Color) -> void:
	"""ein Regal mit Waren, t = hinten unten in der Mitte, vorn +z"""
	n.kiste(n.BRETTER, t * Vector3(0, h / 2, 0.012), Vector3(b, h, 0.024), "e8dcc4", t.basis)
	n.kiste(n.BALKEN, t * Vector3(0, 0.05, tief / 2), Vector3(b, 0.1, tief - 0.04), holz.darkened(0.3), t.basis)
	var felder := maxi(1, int(round(b / 1.1)))
	for i in range(felder + 1):
		var x := clampf(-b / 2 + b * i / felder, -b / 2 + 0.015, b / 2 - 0.015)
		n.kiste(n.BALKEN, t * Vector3(x, h / 2, tief / 2), Vector3(0.03, h, tief), holz, t.basis)
	var abst := (h - 0.14) / boeden
	for r in range(boeden):
		var y := 0.12 + r * abst
		n.kiste(n.BALKEN, t * Vector3(0, y, tief / 2), Vector3(b, 0.025, tief - 0.01), holz.lightened(0.06), t.basis)
		n.kiste(n.GLATT, t * Vector3(0, y - 0.002, tief + 0.001), Vector3(b, 0.035, 0.006), "f0e8d0", t.basis)
		var x := -b / 2 + 0.05
		while x < b / 2 - 0.12:                                 # Gruppen gleicher Ware nebeneinander
			var c: String = BUNT[int(n.zahl() * 11.99)]
			var art := int(n.zahl() * 5.0)
			var wb: float = [0.085, 0.10, 0.14, 0.17, 0.12][art] as float
			var wh: float = abst * (0.58 + 0.24 * n.zahl())
			var zahl := 2 + int(n.zahl() * 3.5)
			if n.stufe < 2:                                        # mittel: die ganze Gruppe als Block
				var gb := minf(wb * zahl * 1.9, b / 2 - 0.04 - x)
				n.kiste(n.GLATT, t * Vector3(x + gb / 2, y + 0.012 + wh / 2, tief * 0.55), Vector3(gb - 0.03, wh, tief * 0.7), c, t.basis, ["y-", "z-", "x+", "x-"])
				x += gb
				continue
			for k in range(zahl):
				if x + wb > b / 2 - 0.03:
					break
				if n.zahl() > 0.05:                                  # ab und zu eine Lücke
					_ware(n, t * _ort(x + wb / 2, y + 0.013, tief * 0.60), wb, wh, tief * 0.6, art, c)
				x += wb
			x += 0.02


static func _laden_innen(n, q: Dictionary, w: float, d: float, vorn: Array, seiten: Dictionary) -> void:
	var p := _plan_laden(q)
	var m: Dictionary = p["moebel"]
	var iw := w / 2.0 - 0.18
	var it := d / 2.0 - 0.18
	var holz := Color.html("#b88a58")
	Innen.raum(n, w, d, 2.9, {0: vorn, 1: seiten[1], 2: [], 3: seiten[3]}, [n.FLIESEN, "cbbfa8"], "f5eee0", "c79a66")
	for i in range(3):
		n.kiste(n.BALKEN, Vector3(-iw * 0.62 + iw * 0.62 * i, 2.82, 0), Vector3(0.14, 0.16, d - 0.34), "8a5a34")
	# Regale: Rückwand, linke Wand, Mitte von beiden Seiten
	var r: Array = m["rueck"]
	_regal(n, _ort(r[0], 0.02, -it), r[2], 2.0, 0.4, 5, holz)
	r = m["links"]
	_regal(n, Transform3D(Basis(Vector3.UP, PI / 2.0), Vector3(-iw, 0.02, r[1])), r[3 - 1], 2.0, 0.37, 5, holz)
	r = m["gondel"]
	for s in [0.0, PI]:
		_regal(n, Transform3D(Basis(Vector3.UP, s), Vector3(r[0], 0.02, r[1])), r[2], 1.45, 0.33, 4, holz)
	n.kiste(n.BALKEN, Vector3(r[0], 1.49, r[1]), Vector3(r[2] + 0.04, 0.04, 0.68), holz.lightened(0.1))
	_kuehlschrank(n, m["kuehl"], -it)
	_truhe(n, m["truhe"])
	_kasse(n, m["kasse"], iw, holz)
	# Obst und Gemüse unter dem Schaufenster, schräg zum Raum
	r = m["obst"]
	var k := maxi(2, int(r[2] / 0.58))
	var brot := not m.has("insel")
	for i in range(k):
		var x: float = r[0] - r[2] / 2.0 + r[2] * (i + 0.5) / k
		var b2: float = r[2] / k - 0.03
		n.kiste(n.BALKEN, Vector3(x, 0.30, r[1] + 0.02), Vector3(b2, 0.56, 0.44), holz.darkened(0.18))
		if brot and i == k - 1:
			_brotkorb(n, Vector3(x, 0.62, r[1]), 0.26, 0)
			continue
		_harasse(n, Transform3D(Basis(Vector3.RIGHT, -0.30), Vector3(x, 0.63, r[1])), Vector3(b2, 0.2, 0.46), holz, i + (3 if i > 2 else 0), 20)
	if m.has("insel"):                                         # Tisch mit Brotkörben
		r = m["insel"]
		n.kiste(n.BALKEN, Vector3(r[0], 0.74, r[1]), Vector3(r[2], 0.05, r[3]), holz)
		for sx in [-1.0, 1.0]:
			for sz in [-1.0, 1.0]:
				n.kiste(n.BALKEN, Vector3(r[0] + sx * (r[2] / 2 - 0.07), 0.37, r[1] + sz * (r[3] / 2 - 0.07)), Vector3(0.07, 0.70, 0.07), holz.darkened(0.15))
		n.kiste(n.BALKEN, Vector3(r[0], 0.2, r[1]), Vector3(r[2] - 0.1, 0.03, r[3] - 0.1), holz.darkened(0.1))
		for i in range(3):
			_brotkorb(n, Vector3(r[0] - 0.62 + i * 0.62, 0.765, r[1]), 0.26, i)
		if n.stufe > 1:
			for i in range(4):                                     # Säcke mit Mehl darunter
				n.kugel(n.GLATT, Vector3(r[0] - 0.66 + i * 0.44, 0.36, r[1]), Vector3(0.17, 0.17, 0.2), ["e8dcc0", "d8c49a"][i % 2], 8, 5)
	# Lampen, Bilder, Fussmatte
	for l in p["lampen"]:
		_lampe(n, Vector3(l[0], l[1], l[2]), 2.9, "2f5a42")
	_bild(n, Transform3D(Basis(), Vector3(r[0] - 0.6, 2.42, -it + 0.02)), 0.9, 0.5, 0)
	_bild(n, Transform3D(Basis(), Vector3(-iw + 0.9, 2.42, -it + 0.02)), 0.7, 0.5, 1)
	_bild(n, Transform3D(Basis(Vector3.UP, -PI / 2.0), Vector3(iw - 0.02, 1.75, m["kasse"][1] + 0.4)), 0.7, 0.5, 2)
	n.kiste(n.LAUB, Vector3(w * 0.3, 0.03, it - 0.5), Vector3(1.3, 0.02, 0.8), "4a4642")
	if n.stufe > 1:                                            # Einkaufskörbe neben der Tür
		for i in range(4):
			n.kiste(n.GLATT, Vector3(iw - 0.26, 0.12 + i * 0.07, it - 0.32), Vector3(0.44, 0.20 if i == 3 else 0.06, 0.32), "c8402c")
		n.kiste(n.GLATT, Vector3(iw - 0.26, 0.435, it - 0.32), Vector3(0.38, 0.004, 0.26), "5a1a12")


static func _brotkorb(n, o: Vector3, r: float, sorte: int) -> void:
	"""ein geflochtener Korb: runde Brote, Weggli oder Stangenbrote"""
	n.stange(n.BALKEN, o, o + Vector3(0, 0.15, 0), r * 0.82, "a87a44", 12, r)
	n.stange(n.LAUB, o + Vector3(0, 0.15, 0), o + Vector3(0, 0.153, 0), r * 0.92, "5a3a1c", 12)
	if n.stufe < 2:
		n.kugel(n.GLATT, o + Vector3(0, 0.15, 0), Vector3(r * 0.85, 0.12, r * 0.85), "b8762e", 8, 4)
		return
	if sorte == 1:                                             # Stangenbrote schräg im Korb
		for i in range(9):
			var a := TAU * i / 9.0
			var f := o + Vector3(cos(a) * r * 0.45, 0.06, sin(a) * r * 0.45)
			n.stange(n.GLATT, f, f + Vector3(cos(a) * 0.12, 0.36 + 0.08 * n.zahl(), sin(a) * 0.12), 0.040, Color.html("#e4b064").darkened(0.12 * n.zahl()), 7, 0.026)
		return
	var zahl := 6 if sorte == 0 else 14
	var g := 0.105 if sorte == 0 else 0.062
	for i in range(zahl):
		var a := TAU * i / (zahl - 1.0)
		var rr := 0.0 if i == zahl - 1 else r * (0.62 if i % 2 == 0 or sorte == 0 else 0.35)
		var m := o + Vector3(cos(a) * rr, 0.17 + (0.07 if rr < r * 0.5 else 0.0), sin(a) * rr)
		n.kugel(n.GLATT, m, Vector3(g, g * 0.62, g * 0.85), Color.html("#cc8a40").lerp(Color.html("#e8b868"), n.zahl()), 8, 5)
		if sorte == 0:
			for k in [-0.03, 0.03]:
				n.kiste(n.GLATT, m + Vector3(k, g * 0.58, 0), Vector3(0.012, 0.008, 0.10), "ecd0a0")


static func _kuehlschrank(n, r: Array, hinten: float) -> void:
	"""Getränkekühler mit Glastüren"""
	var b: float = r[2]
	var t: float = r[3]
	var x: float = r[0]
	var z: float = hinten + t / 2.0 + 0.01
	for e in [[-b / 2 + 0.03, 1.02, 0.06, 2.0], [b / 2 - 0.03, 1.02, 0.06, 2.0], [0, 1.94, b, 0.22], [0, 0.13, b, 0.22]]:
		n.kiste(n.BLECH, Vector3(x + e[0], e[1], z), Vector3(e[2], e[3], t), "d8dcde")
	n.kiste(n.GLATT, Vector3(x, 1.0, hinten + 0.03), Vector3(b - 0.1, 1.7, 0.03), "eef4f8")
	n.kiste(n.FENSTER, Vector3(x, 1.94, z + t / 2 + 0.003), Vector3(b - 0.1, 0.14, 0.004), Color(0.03, 0.03, 1.0), Basis(), ["x+", "x-", "y+", "y-", "z-"])
	for i in range(4):
		var y := 0.25 + i * 0.4
		n.kiste(n.BLECH, Vector3(x, y, z - 0.02), Vector3(b - 0.12, 0.02, t - 0.12), "b8c0c4")
		if n.stufe < 2:
			for k in range(4):
				n.kiste(n.GLATT, Vector3(x - b / 2 + 0.06 + (b - 0.12) * (k + 0.5) / 4, y + 0.14, z), Vector3((b - 0.12) / 4 - 0.02, 0.26, 0.3), BUNT[(i * 3 + k) % 12], Basis(), ["y-", "z-", "x+", "x-"])
			continue
		for k in range(12):
			_ware(n, _ort(x - b / 2 + 0.10 + (b - 0.2) * (k + 0.5) / 12, y + 0.012, z + 0.10), 0.095, 0.29, 0.1, 0, BUNT[(i * 5 + k / 3) % 12])
	n.scheibe(Vector3(x - b / 2 + 0.06, 0.24, z + t / 2 - 0.01), Vector3(x + b / 2 - 0.06, 0.24, z + t / 2 - 0.01), Vector3(x + b / 2 - 0.06, 1.83, z + t / 2 - 0.01), Vector3(x - b / 2 + 0.06, 1.83, z + t / 2 - 0.01))
	n.kiste(n.BLECH, Vector3(x, 1.03, z + t / 2 - 0.01), Vector3(0.05, 1.6, 0.03), "8a9296")
	for s in [-0.06, 0.06]:
		n.stange(n.BLECH, Vector3(x + s, 0.9, z + t / 2 + 0.03), Vector3(x + s, 1.3, z + t / 2 + 0.03), 0.01, "5a6266", 4)


static func _truhe(n, r: Array) -> void:
	"""Kühltruhe mit Glasdeckel, längs z"""
	var o := Vector3(r[0], 0, r[1])
	var b: float = r[2]
	var l: float = r[3]
	n.kiste(n.GLATT, o + Vector3(0, 0.07, 0), Vector3(b - 0.08, 0.1, l - 0.08), "3a3f42")
	for e in [[-b / 2 + 0.03, 0, 0.06, l], [b / 2 - 0.03, 0, 0.06, l], [0, -l / 2 + 0.03, b, 0.06], [0, l / 2 - 0.03, b, 0.06]]:
		n.kiste(n.GLATT, o + Vector3(e[0], 0.47, e[1]), Vector3(e[2], 0.72, e[3]), "eef2f4")
		n.kiste(n.BLECH, o + Vector3(e[0], 0.85, e[1]), Vector3(e[2] + 0.01, 0.05, e[3] + 0.01), "9aa4a8")
	n.kiste(n.GLATT, o + Vector3(b / 2 + 0.003, 0.5, 0), Vector3(0.004, 0.16, l), "4f9fc8")
	n.kiste(n.GLATT, o + Vector3(0, 0.55, 0), Vector3(b - 0.12, 0.02, l - 0.12), "dfeef6")
	var nz := int(l / (0.20 if n.stufe > 1 else 0.45))
	for i in range(nz):
		for k in range(3):
			n.kiste(n.GLATT, o + Vector3((k - 1) * 0.21, 0.61 + 0.05 * n.zahl(), -l / 2 + 0.08 + (l - 0.16) * (i + 0.5) / nz), Vector3(0.18, 0.12, (l - 0.16) / nz - 0.02),
					["e87a9a", "f4f4f0", "4f9fc8", "7a4a2c", "7fae3a", "f0d060"][(i / 2 + k * 2) % 6], Basis(), ["y-"])
	n.scheibe(o + Vector3(-b / 2 + 0.05, 0.868, l / 2 - 0.05), o + Vector3(b / 2 - 0.05, 0.868, l / 2 - 0.05), o + Vector3(b / 2 - 0.05, 0.868, -l / 2 + 0.05), o + Vector3(-b / 2 + 0.05, 0.868, -l / 2 + 0.05))
	n.kiste(n.BLECH, o + Vector3(0, 0.875, 0), Vector3(b - 0.08, 0.02, 0.05), "9aa4a8")


static func _kasse(n, r: Array, iw: float, holz: Color) -> void:
	"""Kasse mit Band längs z; Kundschaft links, bedient wird rechts"""
	var o := Vector3(r[0], 0, r[1])
	var l: float = r[3]
	n.kiste(n.BRETTER, o + Vector3(0, 0.44, 0), Vector3(0.52, 0.84, l - 0.04), holz)
	n.kiste(n.GLATT, o + Vector3(0, 0.06, 0), Vector3(0.54, 0.1, l - 0.02), "4a4642")
	n.kiste(n.BLECH, o + Vector3(0, 0.885, 0), Vector3(0.6, 0.05, l), "c4c9cc")
	n.kiste(n.GLATT, o + Vector3(-0.02, 0.914, l * 0.20), Vector3(0.44, 0.012, l * 0.54), "24272a")      # Band
	n.kiste(n.GLATT, o + Vector3(0, 0.914, -l * 0.18), Vector3(0.30, 0.012, 0.28), "3a5a6a")             # Leser
	n.kiste(n.BLECH, o + Vector3(-0.27, 0.95, 0), Vector3(0.03, 0.08, l), "9aa0a2")
	for i in range(7 if n.stufe > 1 else 3):                   # Einkauf auf dem Band
		var t := Transform3D(Basis(Vector3.UP, n.zahl() * 2.0), o + Vector3(-0.10 + 0.17 * (i % 2), 0.92, l * 0.42 - i * 0.12))
		_ware(n, t, 0.09, 0.14 + 0.08 * n.zahl(), 0.09, i % 4, BUNT[(i * 5 + 1) % 12])
	n.kiste(n.GLATT, o + Vector3(-0.02, 0.94, -l * 0.02), Vector3(0.36, 0.04, 0.03), "e2b43a")
	var bs := Basis(Vector3.UP, PI / 2.0 - 0.25)                # Bildschirm zur Bedienung
	n.stange(n.BLECH, o + Vector3(-0.12, 0.91, -l * 0.36), o + Vector3(-0.12, 1.22, -l * 0.36), 0.02, "3a3f42", 6)
	n.kiste(n.GLATT, o + Vector3(-0.12, 1.32, -l * 0.36), Vector3(0.36, 0.26, 0.04), "22262a", bs)
	n.kiste(n.GLATT, o + Vector3(-0.12, 1.32, -l * 0.36) + bs.z * 0.022, Vector3(0.32, 0.22, 0.003), "bcd8e4", bs)
	n.kiste(n.GLATT, o + Vector3(-0.20, 1.02, -l * 0.20), Vector3(0.09, 0.03, 0.16), "2a2e32", Basis(Vector3.BACK, 0.5))       # Kartengerät
	n.kiste(n.GLATT, o + Vector3(0.12, 0.96, -l * 0.40), Vector3(0.28, 0.1, 0.30), "4a4f54")             # Schublade
	# Hocker für die Bedienung
	var hx := iw - 0.42
	n.stange(n.BLECH, Vector3(hx, 0.03, o.z - 0.25), Vector3(hx, 0.6, o.z - 0.25), 0.03, "5a6266", 6)
	n.stange(n.BLECH, Vector3(hx, 0.02, o.z - 0.25), Vector3(hx, 0.05, o.z - 0.25), 0.2, "5a6266", 10)
	n.stange(n.LAUB, Vector3(hx, 0.6, o.z - 0.25), Vector3(hx, 0.67, o.z - 0.25), 0.18, "8f4a3a", 12)


static func _lampe(n, o: Vector3, decke: float, col, r := 0.17) -> void:
	_mantel(n, o + Vector3(0, 0.12, 0), Vector3(o.x, decke, o.z), 0.008, 0.008, "2e2c2a", 3)
	_mantel(n, o, o + Vector3(0, 0.16, 0), r, 0.05, col, 14 if n.stufe > 1 else 7)
	if n.stufe > 1:
		_mantel(n, o + Vector3(0, 0.16, 0), o + Vector3(0, 0.19, 0), 0.05, 0.008, col, 6)
	n.kugel(n.FENSTER, o + Vector3(0, -0.01, 0), Vector3(0.07, 0.07, 0.07), Color(0.03, 0.03, 1.0), 7 if n.stufe > 1 else 4, 4 if n.stufe > 1 else 2)


static func _bild(n, t: Transform3D, b: float, h: float, sorte: int) -> void:
	"""ein gerahmtes Bild: Berge und See, t = Mitte, z in den Raum"""
	n.kiste(n.BALKEN, t.origin, Vector3(b + 0.08, h + 0.08, 0.03), "5a3a22", t.basis)
	n.kiste(n.GLATT, t * Vector3(0, 0, 0.016), Vector3(b, h, 0.004), ["a8cfe4", "f0c89a", "c8dce8"][sorte % 3], t.basis)
	var f := func(p: Array, c: String, z: float) -> void:
		var cc := Color.html("#" + c)
		n.dreieck(n.GLATT, p.map(func(v): return t * Vector3(v[0] * b, v[1] * h, z)), [t.basis.z, t.basis.z, t.basis.z], [Vector2(), Vector2(), Vector2()], [cc, cc, cc], 0.5)
	f.call([[-0.5, -0.15], [0.12, -0.15], [-0.22, 0.36]], ["7a8a9a", "8a5a6a", "6a7a6a"][sorte % 3], 0.020)
	f.call([[-0.1, -0.15], [0.5, -0.15], [0.24, 0.26]], ["5a6a7a", "6a4a5a", "5a6a5a"][sorte % 3], 0.021)
	f.call([[-0.30, 0.16], [-0.13, 0.17], [-0.22, 0.36]], "f4f7fb", 0.022)
	n.kiste(n.GLATT, t * Vector3(0, -h * 0.325, 0.020), Vector3(b, h * 0.35, 0.004), ["3f8a9a", "4a7a5a", "5a8a4a"][sorte % 3], t.basis)


# =======================================================================================================================
# Restaurant
# =======================================================================================================================
static func restaurant(q: Dictionary, stufe: int):
	var w := float(q.get("w", 16.0))
	var d := float(q.get("d", 10.0))
	var saat := float(q.get("saat", 0.0))
	var schnee := float(q.get("schnee", 0.0))
	var n = Netz.new(stufe, saat)
	var putz: String = _farbe(["e6d8c0", "ecdfc8", "e8d2b0", "e4dccb"], saat, 0)
	var ladenf: String = _farbe(["94392c", "3f7550", "557a98", "5b4632"], saat, 0)
	var ziegel: String = _farbe(["8c4c38", "9a5038", "a4583c"], saat, 0)
	var holz := Color.html("#7a5030")
	var hell := holz.lightened(0.14)
	var klar := stufe > 0
	var o := {"sprossen": [1, 1], "rahmen": "f2ece0", "klar": klar, "licht": 1.0}
	if stufe != 1:
		o["einfass"] = "b9ad98"
	else:
		o["sprossen"] = [0, 1]
	var ol := o.duplicate()
	if stufe != 1:
		ol["laden"] = ladenf
	# Sockel aus Bruchstein, Boden innen und Tür auf 0.6 m
	for k in range(4):
		var t := _seite(k, w + 0.18, d + 0.18)
		n.wand(n.STEIN, t, (w if k % 2 == 0 else d) + 0.18, func(_x): return 0.56, [], "9a9389", 0.0)
	n.kiste(n.STEIN, Vector3(0, 0.555, 0), Vector3(w + 0.24, 0.07, d + 0.24), "bdb7ab")
	# Wände
	var tb := 1.4
	var loecher := {}
	for k in range(4):
		var t := _seite(k, w, d)
		var bb := w if k % 2 == 0 else d
		var l := []
		if k == 0:
			for i in range(4):
				var x := -w * 0.425 + w * 0.85 * (i + 0.5) / 4.0
				l.append(n.fenster(t, x, 1.45, 1.4, 1.5, ol if i in [0, 3] else o))
				if stufe == 1 and i in [0, 3]:                         # mittel: glatte Läden
					for s in [-1.0, 1.0]:
						n.kiste(n.GLATT, t * Vector3(x + s * 1.12, 2.2, 0.03), Vector3(0.7, 1.5, 0.04), Color.html("#" + ladenf).darkened(0.12), t.basis, ["z-"])
				if stufe > 0 and schnee <= 0.0:
					_blumen(n, t * _ort(x, 1.28, 0.17), 1.36)
			if klar:
				l.append([-tb / 2.0, 0.6, tb / 2.0, 2.9])
			else:
				n.kiste(n.BALKEN, t * Vector3(0, 1.75, 0.02), Vector3(tb, 2.3, 0.05), "5a3a22")
				n.kiste(n.GLATT, t * Vector3(0, 2.2, 0.05), Vector3(tb - 0.4, 1.0, 0.01), "2a2c30")
			for e in [[0, 2.98, tb + 0.34, 0.17], [-tb / 2 - 0.075, 1.75, 0.15, 2.3], [tb / 2 + 0.075, 1.75, 0.15, 2.3]]:
				n.kiste(n.BALKEN, t * Vector3(e[0], e[1], 0.03), Vector3(e[2], e[3], 0.10), hell, t.basis)
		elif k == 2:
			for x in [-w * 0.32, w * 0.106, w * 0.32]:
				l.append(n.fenster(t, x, 1.6, 1.2, 1.2, o))
		else:
			for i in range(3):
				l.append(n.fenster(t, -d * 0.35 + d * 0.7 * (i + 0.5) / 3.0, 1.55, 1.2, 1.3, o))
		loecher[k] = l
		n.wand(n.PUTZ, t, bb, func(_x): return 4.32 if k % 2 == 0 else 4.25, l, putz, 0.18, false, 0.59)
		if k % 2 == 1:                                           # Giebel mit senkrechten Brettern
			var tg := t * _ort(0, 0, 0.05)
			var dachu := func(x: float) -> float: return 4.2 + 2.6 * (1.0 - absf(x) / (d / 2.0 + 0.6)) - 0.14
			var g := [n.fenster(tg, 0, 4.95, 0.9, 0.8, {"sprossen": [1, 1], "rahmen": "f2ece0", "einfass": hell})]
			n.wand(n.BRETTER, tg, d, dachu, g, holz.lightened(0.10), 0.14, true, 4.2, true)
			n.kiste(n.BALKEN, t * Vector3(0, 4.2, 0.07), Vector3(d + 0.16, 0.2, 0.16), hell, t.basis)
		if stufe > 0:                                            # Ecksteine
			for i in range(5):
				for s in [-1.0, 1.0]:
					var lb := 0.46 if (i + k) % 2 == 0 else 0.28
					n.kiste(n.STEIN, t * Vector3(s * (bb / 2.0 - lb / 2.0 + 0.02), 0.99 + i * 0.73, 0.012), Vector3(lb, 0.70, 0.03), "b0a899", t.basis, ["y-", "z-"] if stufe > 1 else ["x+", "x-", "y+", "y-", "z-"])
	_dach(n, w, d, ziegel, holz, schnee)
	n.kamin(Transform3D(), Vector3(w * 0.3, 4.9, -d * 0.2), Vector3(0.7, 1.42, 0.7), "9a9389", schnee)
	# Eingang: Zwerchgiebel mit Schildtafel, Laternen, Stufen
	var z1 := d / 2.0
	n.kiste(n.BALKEN, Vector3(0, 4.0, z1 + 0.29), Vector3(4.5, 0.8, 0.10), "3a2a1a")
	if stufe > 0:
		for e in [[0, 0.40, 4.6, 0.06], [0, -0.40, 4.6, 0.06], [-2.27, 0, 0.06, 0.8], [2.27, 0, 0.06, 0.8]]:
			n.kiste(n.BALKEN, Vector3(e[0], 4.0 + e[1], z1 + 0.29), Vector3(e[2], e[3], 0.14), "b08a50")
		for s in [-1.0, 1.0]:
			for y in ([3.75, 4.25] if stufe > 1 else []):
				n.kiste(n.BLECH, Vector3(s * 1.7, y, z1 + 0.14), Vector3(0.05, 0.05, 0.24), "2e2c2a")
			var lx: float = s * 2.0                                 # Laternen am alten Lampenort
			n.kiste(n.BLECH, Vector3(lx, 3.42, z1 + 0.22), Vector3(0.03, 0.03, 0.42), "2e2c2a")
			if stufe > 1:
				n.kiste(n.BLECH, Vector3(lx, 3.36, z1 + 0.42), Vector3(0.02, 0.10, 0.02), "2e2c2a")
			n.stange(n.BLECH, Vector3(lx, 3.27, z1 + 0.42), Vector3(lx, 3.35, z1 + 0.42), 0.13, "2e2c2a", 8 if stufe > 1 else 4, 0.03)
			n.kiste(n.FENSTER, Vector3(lx, 3.17, z1 + 0.42), Vector3(0.14, 0.2, 0.14), Color(0.03, 0.05, 1.0))
			n.kiste(n.BLECH, Vector3(lx, 3.06, z1 + 0.42), Vector3(0.18, 0.03, 0.18), "2e2c2a")
		var tm := Vector3(-w * 0.2, 2.1, z1 + 0.04)               # Tafel mit der Tageskarte (leer)
		n.kiste(n.BALKEN, tm, Vector3(0.62, 0.86, 0.05), hell)
		n.kiste(n.GLATT, tm + Vector3(0, 0, 0.028), Vector3(0.52, 0.76, 0.006), "26302c")
	_stufen(n, z1 + 0.09, schnee)
	if stufe > 0:
		_restaurant_innen(n, q, w, d, loecher)
		_fluegel_ins_netz(n, "restaurant", q)
	return n


static func _hang(n, s: float, x0: float, x1: float, za: float, zb: float, tr: float, y: float, hoch: float, col, holz: Color, schnee: float, rinne: bool) -> void:
	"""ein Stück Dachhang, First längs x: s = Seite (+1 vorn), za = unten, zb = oben (Abstand vom First), tr = halbe Dachbreite"""
	var wk := atan2(hoch, tr)
	var b := Basis(Vector3.RIGHT, s * wk)
	var hy := func(z: float) -> float: return y + hoch * (1.0 - z / tr)
	var L := (za - zb) / cos(wk)
	var m := Vector3((x0 + x1) / 2.0, (hy.call(za) + hy.call(zb)) / 2.0, s * (za + zb) / 2.0)
	var v0 := (tr - za) / cos(wk)
	var c: Color = Netz.f(col)
	var h := Vector3(0, 0, s * L / 2.0)
	var xh := Vector3((x1 - x0) / 2.0, 0, 0)
	n.viereck(n.ZIEGEL, [m - xh + b * h, m + xh + b * h, m + xh - b * h, m - xh - b * h], b.y, [Vector2(x0, v0), Vector2(x1, v0), Vector2(x1, v0 + L), Vector2(x0, v0 + L)], [c, c, c, c], 0.37)
	n.kiste(n.BRETTER, m - b.y * 0.08, Vector3(x1 - x0 - 0.02, 0.16, L), holz, b, ["y+"])
	if n.stufe > 0 and za > tr - 0.1:                          # Sparren, nur wo man sie sieht (Vordach)
		var k := int((x1 - x0) / 0.85)
		for i in range(k + 1 if n.stufe > 1 else 0):
			var px := x0 + 0.12 + (x1 - x0 - 0.24) * i / k
			var zm := tr - 0.36
			n.kiste(n.BALKEN, Vector3(px, hy.call(zm), s * zm) - b.y * 0.23, Vector3(0.1, 0.15, 0.72), holz.darkened(0.12), b, ["y+", "z-" if s > 0.0 else "z+"])
		if rinne:
			n.rinne(Vector3(x0, y - 0.03, s * (tr + 0.06)), Vector3(x1, y - 0.03, s * (tr + 0.06)), 0.075)
	if schnee > 0.0:
		n.kiste(n.SCHNEE, m + b.y * schnee * 0.5, Vector3(x1 - x0 + 0.04, schnee, L + 0.06), "f4f7fb", b)


static func _dach(n, w: float, d: float, col, holz: Color, schnee: float) -> void:
	"""Satteldach mit First längs x (Traufe 4.2, First 6.8 m wie bisher), über dem Eingang ein kleiner Quergiebel für das Schild"""
	var tr := d / 2.0 + 0.6
	var hx := w / 2.0 + 0.6
	var gx := 2.6
	var dach := holz.lightened(0.05)
	_hang(n, -1.0, -hx, hx, tr, 0.0, tr, 4.2, 2.6, col, dach, schnee, true)
	_hang(n, 1.0, -hx, -gx, tr, 0.0, tr, 4.2, 2.6, col, dach, schnee, true)
	_hang(n, 1.0, gx, hx, tr, 0.0, tr, 4.2, 2.6, col, dach, schnee, true)
	_hang(n, 1.0, -gx, gx, d / 2.0 - 0.05, 0.0, tr, 4.2, 2.6, col, dach, schnee, false)
	var wk := atan2(2.6, tr)
	var L := Vector2(tr, 2.6).length()
	if n.stufe > 0:
		for s in [-1.0, 1.0]:                                     # Ortgang an beiden Giebeln
			for x in [-1.0, 1.0]:
				var b := Basis(Vector3.RIGHT, s * wk)
				var m := Vector3(x * (hx + 0.02), 4.2 + 1.3, s * tr / 2.0)
				n.kiste(n.BALKEN, m - b.y * 0.10, Vector3(0.05, 0.26, L + 0.05), holz.lightened(0.14), b)
				n.kiste(n.BLECH, m + b.y * 0.045 - Vector3(x * 0.02, 0, 0), Vector3(0.14, 0.03, L + 0.02), "4c4a48", b)
		var fz := 24 if n.stufe > 1 else 1
		for i in range(fz):
			var x0 := -hx + 2.0 * hx * i / fz
			n.stange(n.GLATT, Vector3(x0, 6.8, 0), Vector3(x0 + 2.0 * hx / fz + 0.03, 6.8, 0), 0.10, Netz.f(col).darkened(0.14 * n.zahl()), 8 if n.stufe > 1 else 4, 0.115)
		for x in [-1.0, 1.0]:                                     # Fallrohre vorn und hinten
			for s in [-1.0, 1.0]:
				var k := Vector3(x * (w / 2.0 - 0.30), 3.6, s * (d / 2.0 + 0.08))
				n.stange(n.BLECH, Vector3(k.x, 4.12, s * (tr + 0.06)), k, 0.045, "7a6a5c", 8 if n.stufe > 1 else 3)
				n.stange(n.BLECH, k, Vector3(k.x, 0.05, s * (d / 2.0 + 0.16)), 0.045, "7a6a5c", 8 if n.stufe > 1 else 3)
	if schnee > 0.0:
		n.stange(n.SCHNEE, Vector3(-hx - 0.02, 6.8 + schnee * 0.75, 0), Vector3(hx + 0.02, 6.8 + schnee * 0.75, 0), schnee * 0.7, "f4f7fb", 10)
	# Quergiebel: Wand mit Brettern, eigenes kleines Dach bis in den Hang
	var v := _seite(0, w, d)
	var oben := func(x: float) -> float: return 4.55 + 1.6 * (1.0 - absf(x) / 2.95) - 0.14
	var tg := v * _ort(0, 0, 0.03)
	var g := [n.fenster(tg, 0, 4.72, 0.8, 0.68, {"sprossen": [1, 1], "rahmen": "f2ece0", "sims": false, "licht": 0.0})]
	n.wand(n.BRETTER, tg, gx * 2.0, oben, g, holz.lightened(0.10), 0.12, true, 3.55, true)
	for s in [-1.0, 1.0]:                                      # Wangen und Abschluss des Hauptdachs daneben
		n.kiste(n.BRETTER, Vector3(s * (gx - 0.03), 4.25, d / 2.0 - 0.3), Vector3(0.06, 0.9, 0.7), holz)
		n.kiste(n.BALKEN, Vector3(s * gx, 4.22, d / 2.0 + 0.31), Vector3(0.05, 0.34, 0.60), holz.lightened(0.14), Basis(Vector3.RIGHT, wk))
	var st: int = n.stufe
	if st == 1:                                                # mittel: Dachstück ohne einzelne Firstziegel, nur mit Ortgang vorn
		n.stufe = 0
		for s in [-1.0, 1.0]:
			var bq := Basis(Vector3.BACK, -s * atan2(1.6, 2.95))
			n.kiste(n.BALKEN, Vector3(s * 1.475, 5.35, tr + 0.02) - bq.y * 0.10, Vector3(3.4, 0.26, 0.05), holz.lightened(0.14), bq, ["z-"])
	n.satteldach(_ort(0, 0, (tr + 1.0) / 2.0), 5.9, tr - 1.0, 4.55, 1.6, col, {"holz": dach, "schnee": schnee, "rinne": false, "sparren": false})
	n.stufe = st


static func _stufen(n, z0: float, schnee: float) -> void:
	"""vier Tritte zur Tür (0.6 m): Podest 0.95 m, drei Stufen zu 0.3 m, zwei Handläufe"""
	var b := 2.2
	n.kiste(n.STEIN, Vector3(0, 0.27, z0 + 0.47), Vector3(b, 0.54, 0.96), "a39c90")
	n.kiste(n.STEIN, Vector3(0, 0.57, z0 + 0.45), Vector3(b + 0.08, 0.06, 1.08), "c4beb2")
	for i in range(3):
		var h := 0.45 - 0.15 * i
		var z := z0 + 0.95 + 0.3 * (i + 0.5)
		n.kiste(n.STEIN, Vector3(0, (h - 0.03) / 2.0, z), Vector3(b, h - 0.03, 0.30), "a39c90")
		n.kiste(n.STEIN, Vector3(0, h - 0.025, z + 0.015), Vector3(b + 0.08, 0.05, 0.34), "c4beb2")
	if n.stufe < 1:
		return
	n.kiste(n.LAUB, Vector3(0, 0.61, z0 + 0.42), Vector3(1.2, 0.02, 0.6), "4a4642")
	var ek := 6 if n.stufe > 1 else 3
	for s in [-1.0, 1.0]:
		var x: float = s * (b / 2.0 - 0.05)
		var p0 := Vector3(x, 0.6, z0 + 0.06)
		var p1 := Vector3(x, 0.6, z0 + 0.88)
		var p2 := Vector3(x, 0.15, z0 + 1.72)
		for y in ([0.92, 0.48] if n.stufe > 1 else [0.92]):
			n.stange(n.BLECH, p0 + Vector3(0, y, 0), p1 + Vector3(0, y, 0), 0.022, "33312e", ek)
			n.stange(n.BLECH, p1 + Vector3(0, y, 0), p2 + Vector3(0, y, 0), 0.022, "33312e", ek)
		for p in [p0, p1, p2]:
			n.stange(n.BLECH, p, p + Vector3(0, 0.92, 0), 0.02, "33312e", ek)
		n.stange(n.GLATT, Vector3(s * 1.55, 0, z0 + 0.45), Vector3(s * 1.55, 0.5, z0 + 0.45), 0.20, "8a6a54", 12 if n.stufe > 1 else 7, 0.27)      # Kübel mit Buchs
		n.kugel(n.GLATT, Vector3(s * 1.55, 0.82, z0 + 0.45), Vector3(0.24, 0.32, 0.24), "2c4a26", 7 if n.stufe > 1 else 5, 4 if n.stufe > 1 else 3)
		n.blaetter(_ort(s * 1.55, 0.82, z0 + 0.45), Vector3(0.30, 0.38, 0.30), 150 if n.stufe > 1 else 30, "5f9648", 0.105)
		if schnee > 0.0:
			n.kugel(n.SCHNEE, Vector3(s * 1.55, 1.12, z0 + 0.45), Vector3(0.22, 0.12, 0.22), "f4f7fb", 9, 5)


# ---- Restaurant innen -------------------------------------------------------------------------------------------------
static func _raum(n, w: float, d: float, y0: float, y1: float, loecher: Dictionary) -> void:
	"""wie Innen.raum, aber mit erhöhtem Boden und Täfer unten an der Wand"""
	n.kiste(n.BRETTER, Vector3(0, y0 - 0.02, 0), Vector3(w - 0.3, 0.04, d - 0.3), "c8a070")
	n.kiste(n.BRETTER, Vector3(0, y1 + 0.03, 0), Vector3(w - 0.3, 0.06, d - 0.3), "c79a66")
	for k in range(4):
		var b := Basis(Vector3.UP, [0.0, PI / 2.0, PI, -PI / 2.0][k])
		var br: float = (w if k % 2 == 0 else d) - 0.32
		var t := Transform3D(b * Basis(Vector3.UP, PI), b * Vector3(0, 0, (d if k % 2 == 0 else w) / 2.0 - 0.18))
		var l := []
		var lt := []
		for e in loecher[k]:
			l.append([-e[2], e[1], -e[0], e[3]])
			if e[1] < y0 + 0.5:                                    # die Tür geht durch das Täfer
				lt.append([-e[2], e[1], -e[0], e[3]])
			if n.stufe > 1:                                        # Futter um Fenster und Tür
				var hm: float = (e[1] + e[3]) / 2.0
				var hh: float = e[3] - e[1]
				for g in [[-e[2] - 0.03, hm, 0.09, hh], [-e[0] + 0.03, hm, 0.09, hh], [-(e[0] + e[2]) / 2.0, e[3] + 0.03, e[2] - e[0] + 0.15, 0.09]]:
					n.kiste(n.BALKEN, t * Vector3(g[0], g[1], -0.005), Vector3(g[2], g[3], 0.09), "a8764a", t.basis, ["z-"])
				if e[1] > y0 + 0.5:
					n.kiste(n.BALKEN, t * Vector3(-(e[0] + e[2]) / 2.0, e[1] - 0.02, 0.02), Vector3(e[2] - e[0] + 0.2, 0.05, 0.2), "a8764a", t.basis)
		n.wand(n.PUTZ, t, br, func(_x): return y1 + 0.02, l, "f1e6d0", 0.0, false, y0)
		n.wand(n.BRETTER, t * _ort(0, 0, 0.02), br, func(_x): return y0 + 0.78, lt.map(func(e): return [e[0] - 0.02, e[1], e[2] + 0.02, y0 + 0.78]), "b4865a", 0.0, true, y0)
		var x := -br / 2.0                                       # Abschlussleiste
		for e in lt + [[br / 2.0, 0, 0, 0]]:
			n.kiste(n.BALKEN, t * Vector3((x + e[0]) / 2.0, y0 + 0.80, 0.025), Vector3(e[0] - x, 0.05, 0.05), "7a5230", t.basis)
			x = e[2]


static func _stuhl(n, t: Transform3D, holz: Color) -> void:
	"""Holzstuhl, t = Mitte am Boden, Blick +z"""
	n.kiste(n.BALKEN, t * Vector3(0, 0.445, 0), Vector3(0.40, 0.035, 0.40), holz, t.basis, ["y-"])
	if n.stufe < 2:
		n.kiste(n.BALKEN, t * Vector3(0, 0.72, -0.19), Vector3(0.36, 0.34, 0.03), holz, t.basis, ["x+", "x-", "y-", "y+"])
		for s in [-1.0, 1.0]:
			n.kiste(n.BALKEN, t * Vector3(s * 0.17, 0.22, 0), Vector3(0.035, 0.44, 0.34), holz.darkened(0.3), t.basis, ["y+", "y-", "z+", "z-", "x-" if s > 0.0 else "x+"])
		return
	for s in [-1.0, 1.0]:
		n.kiste(n.BALKEN, t * Vector3(s * 0.17, 0.22, 0.17), Vector3(0.035, 0.44, 0.035), holz.darkened(0.12), t.basis, ["y+", "y-"])
		n.kiste(n.BALKEN, t * Vector3(s * 0.17, 0.46, -0.185), Vector3(0.035, 0.92, 0.035), holz.darkened(0.12), t.basis, ["y-"])
	n.kiste(n.BALKEN, t * Vector3(0, 0.84, -0.185), Vector3(0.32, 0.15, 0.022), holz, t.basis)
	n.kiste(n.BALKEN, t * Vector3(0, 0.64, -0.185), Vector3(0.32, 0.07, 0.022), holz, t.basis)


static func _kreis(n, o: Vector3, r: float, col, k := 10) -> void:
	"""eine runde Fläche nach oben (Teller)"""
	var c: Color = Netz.f(col)
	for i in range(k):
		var a := TAU * i / k
		var b := TAU * (i + 1) / k
		n.dreieck(n.GLATT, [o, o + Vector3(cos(a) * r, 0.006, sin(a) * r), o + Vector3(cos(b) * r, 0.006, sin(b) * r)], [Vector3.UP, Vector3.UP, Vector3.UP],
				[Vector2(), Vector2(), Vector2()], [c, c, c], 0.5)


static func _mantel(n, a: Vector3, b: Vector3, r: float, r2: float, col, k := 6) -> void:
	"""nur die Wand eines Bechers, ohne Boden und Deckel (die Flächen sind von beiden Seiten sichtbar)"""
	var c: Color = Netz.f(col)
	for i in range(k):
		var u := Vector3(cos(TAU * i / k), 0, sin(TAU * i / k))
		var v := Vector3(cos(TAU * (i + 1) / k), 0, sin(TAU * (i + 1) / k))
		n.dreieck(n.GLATT, [a + u * r, a + v * r, b + v * r2], [u, v, v], [Vector2(), Vector2(), Vector2()], [c, c, c], 0.5)
		n.dreieck(n.GLATT, [a + u * r, b + v * r2, b + u * r2], [u, v, u], [Vector2(), Vector2(), Vector2()], [c, c, c], 0.5)


static func _glas(n, o: Vector3, h: float, c := "c4d8de") -> void:
	"""ein Weinglas (hell statt durchsichtig, spart Glasflächen)"""
	_mantel(n, o + Vector3(0, 0.004, 0), o + Vector3(0, h * 0.5, 0), 0.02, 0.006, c, 3)
	_mantel(n, o + Vector3(0, h * 0.45, 0), o + Vector3(0, h, 0), 0.016, 0.036, c, 6)


static func _flasche(n, o: Vector3, h: float, r: float, c, k := 6) -> void:
	_mantel(n, o, o + Vector3(0, h * 0.62, 0), r, r, c, k)
	_mantel(n, o + Vector3(0, h * 0.62, 0), o + Vector3(0, h * 0.78, 0), r, r * 0.36, c, k)
	_mantel(n, o + Vector3(0, h * 0.78, 0), o + Vector3(0, h, 0), r * 0.36, r * 0.32, c, 4)


static func _blumen(n, t: Transform3D, b: float) -> void:
	"""Geranienkasten wie Netz.blumenkasten, mit weniger Blättern (hier sind es viele Fenster)"""
	if n.stufe < 2:
		n.kiste(n.BALKEN, t * Vector3(0, -0.02, 0), Vector3(b, 0.18, 0.2), "6b4226", t.basis)
		n.blaetter(t * _ort(0, 0.12, 0.03), Vector3(b / 2.0, 0.13, 0.13), 18, "5c9440", 0.24)
		n.blaetter(t * _ort(0, 0.18, 0.05), Vector3(b / 2.0, 0.13, 0.13), 18, "e8303c", 0.14)
		return
	n.kiste(n.BALKEN, t * Vector3(0, -0.02, 0), Vector3(b, 0.18, 0.2), "6b4226", t.basis)
	n.blaetter(t * _ort(0, 0.13, 0.02), Vector3(b / 2.0, 0.13, 0.13), int(b * 62), "5c9440", 0.125)
	n.blaetter(t * _ort(0, -0.02, 0.13), Vector3(b / 2.0 - 0.03, 0.12, 0.05), int(b * 26), "6aa048", 0.11)
	for i in range(int(b * 15)):
		var o := t * Vector3((b - 0.08) * (n.zahl() - 0.5), 0.06 + 0.26 * n.zahl(), 0.06 + 0.12 * n.zahl())
		n.blaetter(Transform3D(Basis(), o), Vector3.ONE * 0.05, 8, ["e8303c", "f05060", "d82038"][int(n.zahl() * 2.99)], 0.078)


static func _tisch(n, x: float, y0: float, z: float, k: int, holz: Color, saat: float) -> void:
	"""Tisch für vier: 1.2 × 0.8 m, Stühle vorn und hinten"""
	var o := Vector3(x, y0, z)
	n.kiste(n.BALKEN, o + Vector3(0, 0.735, 0), Vector3(1.2, 0.04, 0.8), holz)
	for s in [-1.0, 1.0]:
		n.kiste(n.BALKEN, o + Vector3(s * 0.45, 0.36, 0), Vector3(0.08, 0.72, 0.09), holz.darkened(0.15), Basis(), ["y+", "y-"])
		if n.stufe > 1:
			n.kiste(n.BALKEN, o + Vector3(s * 0.45, 0.03, 0), Vector3(0.09, 0.06, 0.62), holz.darkened(0.2), Basis(), ["y-"])
		for sx in [-0.29, 0.29]:
			var ba := Basis(Vector3.UP, (0.0 if s < 0.0 else PI) + 0.12 * (n.zahl() - 0.5))
			_stuhl(n, Transform3D(ba, o + Vector3(sx, 0, s * 0.64)), holz.lightened(0.08))
	var tuch: String = _farbe(["b03a30", "3f6a4a", "3f6a8a"], saat, 0)
	n.kiste(n.LAUB, o + Vector3(0, 0.758, 0), Vector3(0.36, 0.008, 0.84), tuch, Basis(), ["y-", "x+", "x-"] if n.stufe > 1 else ["y-", "x+", "x-", "z+", "z-"])
	if n.stufe < 2:
		return
	for s in [-1.0, 1.0]:                                      # vier Gedecke, Kerze oder Blumen
		for sx in [-0.38, 0.38]:
			var p := o + Vector3(sx, 0.757, s * 0.24)
			_kreis(n, p + Vector3(0, 0.008, 0), 0.115, "f6f4ee")
			n.kiste(n.LAUB, p + Vector3(0, 0.018, 0), Vector3(0.055, 0.016, 0.13), tuch, Basis(Vector3.UP, 0.78), ["y-"])
			n.kiste(n.BLECH, p + Vector3(0.145, 0.003, 0), Vector3(0.015, 0.005, 0.18), "d0d4d6", Basis(), ["y-", "x+", "x-", "z+", "z-"])
			n.kiste(n.BLECH, p + Vector3(-0.145, 0.003, 0), Vector3(0.015, 0.005, 0.18), "d0d4d6", Basis(), ["y-", "x+", "x-", "z+", "z-"])
			_glas(n, p + Vector3(0.12 * s, 0, -s * 0.15), 0.16)
	if k % 2 == 0:
		n.stange(n.GLATT, o + Vector3(0, 0.76, 0), o + Vector3(0, 0.86, 0), 0.035, "f4f0e6", 8)
		n.kugel(n.FENSTER, o + Vector3(0, 0.885, 0), Vector3(0.012, 0.025, 0.012), Color(0.01, 0.01, 1.0), 5, 4)
	else:
		n.stange(n.GLATT, o + Vector3(0, 0.76, 0), o + Vector3(0, 0.88, 0), 0.04, "5a8a9a", 8, 0.028)
		n.blaetter(Transform3D(Basis(), o + Vector3(0, 0.95, 0)), Vector3(0.08, 0.07, 0.08), 24, "5c9440", 0.06)
		n.blaetter(Transform3D(Basis(), o + Vector3(0, 0.99, 0)), Vector3(0.08, 0.05, 0.08), 18, ["e8b832", "e8303c", "f0e8d8"][k % 3], 0.05)


static func _restaurant_innen(n, q: Dictionary, w: float, d: float, loecher: Dictionary) -> void:
	var p := _plan_restaurant(q)
	var y0 := 0.6
	var y1 := 3.7
	var iw := w / 2.0 - 0.18
	var it := d / 2.0 - 0.18
	var holz := Color.html("#b88858")
	var saat: float = n.saat
	_raum(n, w, d, y0, y1, loecher)
	for i in range(6):                                         # Deckenbalken und ein Unterzug
		n.kiste(n.BALKEN, Vector3(-iw + 2.0 * iw * (i + 0.5) / 6.0, y1 - 0.09, 0), Vector3(0.18, 0.2, d - 0.34), "7a5030")
	var kx: float = p["kueche"][0]
	var kz: float = p["kueche"][1]
	n.kiste(n.BALKEN, Vector3(kx, (y0 + y1) / 2.0, kz), Vector3(0.2, y1 - y0, 0.2), "7a5030")
	for i in range(p["tische"].size()):
		_tisch(n, p["tische"][i][0], y0, p["tische"][i][1], i, holz, saat)
	_kueche(n, kx, kz, iw, it, y0, y1)
	_theke(n, p, kz, iw, y0, y1)
	_ofen(n, Vector3(0.55, y0, -it), y1)
	var pf := Vector3(-iw + 0.32, y0, -it + 0.32)              # Topfpflanze
	n.stange(n.GLATT, pf, pf + Vector3(0, 0.4, 0), 0.17, "b9603c", 12 if n.stufe > 1 else 6, 0.22)
	n.stange(n.BALKEN, pf + Vector3(0, 0.38, 0), pf + Vector3(0, 1.0, 0), 0.02, "5a3a22", 5)
	n.blaetter(Transform3D(Basis(), pf + Vector3(0.02, 1.02, 0.02)), Vector3(0.27, 0.5, 0.27), 150 if n.stufe > 1 else 40, "4f8a44", 0.19)
	for i in range(p["lampen"].size()):
		var l: Array = p["lampen"][i]
		_lampe(n, Vector3(l[0], l[1], l[2]), y1, "8a3a2a" if i < 4 else "2e2c2a", 0.24 if i < 4 else 0.15)
	for t in p["tische"]:                                      # über den übrigen Tischen nur kleine Schirme, ohne eigenes Licht
		if not p["lampen"].any(func(l): return absf(l[0] - t[0]) < 0.1 and absf(l[2] - t[1]) < 0.1):
			_lampe(n, Vector3(t[0], 2.55, t[1]), y1, "8a3a2a", 0.24)
	# Bilder an der Rückwand und links, Garderobe neben der Tür
	_bild(n, _ort(-iw + 0.9, 2.35, -it + 0.02), 0.8, 0.55, 0)
	_bild(n, _ort(-3.45, 2.35, -it + 0.02), 1.0, 0.65, 1)
	_bild(n, _ort(-0.75, 2.5, -it + 0.02), 0.6, 0.45, 2)
	for z in ([-1.17, 1.17] if n.stufe > 1 else []):
		_bild(n, Transform3D(Basis(Vector3.UP, PI / 2.0), Vector3(-iw + 0.02, 2.4, z * d / 10.0)), 0.6, 0.5, 0 if z < 0.0 else 2)
	_bild(n, Transform3D(Basis(Vector3.UP, PI), Vector3(w * 0.2125, 2.35, it - 0.02)), 0.9, 0.6, 0)


static func _kueche(n, kx: float, kz: float, iw: float, it: float, y0: float, y1: float) -> void:
	"""Küche als Kulisse: Trennwand mit Durchreiche und Schwingtür, dahinter Herd, Haube, Regale"""
	var b := iw - kx
	var mx := (kx + iw) / 2.0
	var h := y1 - y0
	var dl := [-0.05, 1.05, 2.25, 1.95]                         # Durchreiche (von der Mitte der Wand aus)
	var tl := [-b / 2.0 + 0.25, 0.0, -b / 2.0 + 1.1, 2.05]       # Schwingtür, zu
	var v := Transform3D(Basis(), Vector3(mx, y0, kz + 0.06))
	n.wand(n.PUTZ, v, b, func(_x): return h, [dl, tl], "f1e6d0", 0.12, false, 0.0, false, "9a6a40")
	n.wand(n.PUTZ, Transform3D(Basis(Vector3.UP, PI), Vector3(mx, y0, kz - 0.06)), b, func(_x): return h, [[-dl[2], dl[1], -dl[0], dl[3]]], "eef0ee", 0.0)
	var vl := Transform3D(Basis(Vector3.UP, -PI / 2.0), Vector3(kx - 0.02, y0, (kz - it) / 2.0))          # Seitenwand zum Saal
	n.wand(n.PUTZ, vl, it + kz + 0.1, func(_x): return h, [], "f1e6d0", 0.0)
	n.wand(n.BRETTER, vl * _ort(0, 0, 0.02), it + kz + 0.1, func(_x): return 0.78, [], "b4865a", 0.0, true)
	n.wand(n.PUTZ, Transform3D(Basis(Vector3.UP, PI / 2.0), Vector3(kx + 0.06, y0, (kz - it) / 2.0)), it + kz + 0.1, func(_x): return h, [], "eef0ee", 0.0)
	var nah: bool = n.stufe > 1
	# Schwingtür mit Bullauge
	var tx: float = (tl[0] + tl[2]) / 2.0
	n.kiste(n.BALKEN, v * Vector3(tx, 1.02, -0.06), Vector3(0.86, 2.08, 0.04), "a87444")
	n.stange(n.BLECH, v * Vector3(tx, 1.55, -0.045), v * Vector3(tx, 1.55, -0.03), 0.15, "c9ccce", 16 if nah else 8)
	n.stange(n.GLATT, v * Vector3(tx, 1.55, -0.04), v * Vector3(tx, 1.55, -0.026), 0.12, "5a6a70", 16 if nah else 8)
	n.kiste(n.BLECH, v * Vector3(tx, 0.25, -0.035), Vector3(0.78, 0.3, 0.008), "c9ccce")
	# Rahmen und Sims der Durchreiche, zwei Teller bereit
	for e in [[(dl[0] + dl[2]) / 2.0, dl[3] + 0.04, dl[2] - dl[0] + 0.2, 0.1], [dl[0] - 0.05, (dl[1] + dl[3]) / 2.0, 0.1, dl[3] - dl[1]], [dl[2] + 0.05, (dl[1] + dl[3]) / 2.0, 0.1, dl[3] - dl[1]]]:
		n.kiste(n.BALKEN, v * Vector3(e[0], e[1], 0.01), Vector3(e[2], e[3], 0.05), "7a5230")
	n.kiste(n.BLECH, v * Vector3((dl[0] + dl[2]) / 2.0, dl[1] - 0.01, -0.06), Vector3(dl[2] - dl[0] + 0.1, 0.03, 0.42), "c9ccce")
	for i in range(3 if nah else 0):
		var o := v * Vector3(dl[0] + 0.45 + i * 0.62, dl[1] + 0.006, 0.02)
		n.stange(n.GLATT, o, o + Vector3(0, 0.014, 0), 0.08, "f6f4ee", 12, 0.125)
		n.kugel(n.GLATT, o + Vector3(0, 0.025, 0), Vector3(0.07, 0.03, 0.06), ["c8863a", "5c9440", "b04a2c"][i], 7, 4)
	# hinten: Fliesenwand, Kochzeile, Haube, Töpfe, Regal
	var hz := -it + 0.03
	n.kiste(n.BLECH, Vector3(mx, y0 + 0.44, hz + 0.33), Vector3(b - 0.1, 0.86, 0.62), "b4babd")
	n.kiste(n.BLECH, Vector3(mx, y0 + 0.89, hz + 0.33), Vector3(b - 0.06, 0.04, 0.68), "d8dcde")
	for i in range(int(b / 0.9) if nah else 0):
		n.kiste(n.GLATT, Vector3(kx + 0.5 + i * 0.9, y0 + 0.48, hz + 0.645), Vector3(0.80, 0.62, 0.008), "9aa2a6" if i % 3 != 1 else "2a2e32")
	n.kiste(n.BLECH, Vector3(mx + 0.9, y0 + 2.05, hz + 0.35), Vector3(1.9, 0.30, 0.8), "c9ced0")
	n.kiste(n.BLECH, Vector3(mx + 0.9, (y0 + 2.2 + y1) / 2.0, hz + 0.25), Vector3(0.6, y1 - y0 - 2.2, 0.45), "c9ced0")
	for i in range(4 if nah else 0):
		var o := Vector3(mx + 0.25 + i * 0.42, y0 + 0.91, hz + 0.3)
		n.stange(n.BLECH, o, o + Vector3(0, [0.22, 0.14, 0.3, 0.1][i], 0), 0.14, ["c9ccce", "b87a4a", "c9ccce", "3a3d40"][i], 12)
	n.kiste(n.BLECH, Vector3(mx - 1.6, y0 + 1.5, hz + 0.14), Vector3(1.0, 0.03, 0.28), "c9ccce")
	for i in range(6 if nah else 0):
		n.stange(n.GLATT, Vector3(mx - 2.0 + i * 0.16, y0 + 1.52, hz + 0.14), Vector3(mx - 2.0 + i * 0.16, y0 + 1.66 + 0.06 * (i % 2), hz + 0.14), 0.06, ["f6f4ee", "c8402c", "e2b43a"][i % 3], 8)


static func _theke(n, p: Dictionary, kz: float, iw: float, y0: float, _y1: float) -> void:
	"""Theke mit Hockern, Zapfsäule, Kaffeemaschine; an der Wand dahinter Gläser und Flaschen"""
	var r: Array = p["theke"]
	var o := Vector3(r[0], y0, r[1])
	var b: float = r[2]
	var x0 := o.x - b / 2.0
	var holz := Color.html("#8a5a34")
	n.kiste(n.BRETTER, o + Vector3(0, 0.55, 0), Vector3(b - 0.04, 1.02, 0.46), holz)
	n.kiste(n.STEIN, o + Vector3(0, 0.09, 0.01), Vector3(b - 0.01, 0.18, 0.47), "8d877c")
	n.kiste(n.BALKEN, o + Vector3(0, 1.09, 0.02), Vector3(b, 0.06, 0.62), holz.lightened(0.18))
	n.stange(n.BLECH, Vector3(x0 + 0.05, y0 + 0.22, o.z + 0.33), Vector3(iw - 0.05, y0 + 0.22, o.z + 0.33), 0.02, "d8b040")
	for i in range(5 if n.stufe > 1 else 0):
		n.kiste(n.BALKEN, Vector3(x0 + b * (i + 0.5) / 5.0, y0 + 0.62, o.z + 0.235), Vector3(b / 5.0 - 0.14, 0.62, 0.02), holz.darkened(0.12))
	for h in p["hocker"]:
		var u := Vector3(h[0], y0, h[1])
		n.stange(n.LAUB, u + Vector3(0, 0.68, 0), u + Vector3(0, 0.75, 0), 0.17, "8f3a2e", 12 if n.stufe > 1 else 6)
		n.stange(n.BLECH, u + Vector3(0, 0.02, 0), u + Vector3(0, 0.68, 0), 0.025, "5a5f62", 6 if n.stufe > 1 else 3)
		n.stange(n.BLECH, u, u + Vector3(0, 0.03, 0), 0.18, "5a5f62", 12 if n.stufe > 1 else 5)
	# Kaffeemaschine rechts auf der Theke
	var ka := Vector3(iw - 0.62, y0 + 1.12, o.z)
	n.kiste(n.BLECH, ka + Vector3(0, 0.05, 0), Vector3(0.72, 0.08, 0.46), "b8bec2")
	n.kiste(n.BLECH, ka + Vector3(0, 0.22, 0.08), Vector3(0.70, 0.30, 0.26), "a8322a")
	n.kiste(n.BLECH, ka + Vector3(0, 0.42, 0), Vector3(0.74, 0.12, 0.46), "d0d5d8")
	if n.stufe < 2:
		_theke_mittel(n, x0, y0, o.z, kz, iw, holz)
		return
	n.stange(n.BLECH, ka + Vector3(-0.33, 0.49, 0.20), ka + Vector3(0.33, 0.49, 0.20), 0.01, "d8b040", 5)
	for i in range(2):
		var g := ka + Vector3(-0.17 + i * 0.34, 0.31, -0.12)
		n.stange(n.BLECH, g, g + Vector3(0, 0.05, 0), 0.035, "5a5f62", 8)
		n.stange(n.GLATT, g + Vector3(0, 0.02, 0), g + Vector3(0, 0.0, -0.17), 0.013, "22201e", 5)
		n.stange(n.GLATT, g - Vector3(0, 0.22, 0), g - Vector3(0, 0.16, 0), 0.025, "f6f4ee", 8, 0.035)
	if n.stufe > 1:
		for i in range(10):                                      # Tassen auf der Maschine
			var g := ka + Vector3(-0.28 + (i % 5) * 0.14, 0.48, -0.08 + (i / 5) * 0.13)
			n.stange(n.GLATT, g, g + Vector3(0, 0.06, 0), 0.028, "f6f4ee", 7, 0.042)
	# Zapfsäule, Kasse, Glasglocke mit Kuchen
	var za := Vector3(x0 + 2.2, y0 + 1.12, o.z)
	n.stange(n.BLECH, za, za + Vector3(0, 0.36, 0), 0.045, "d8b040", 10)
	n.stange(n.BLECH, za + Vector3(-0.2, 0.36, 0), za + Vector3(0.2, 0.36, 0), 0.045, "d8b040", 10)
	for i in range(3):
		var g := za + Vector3(-0.14 + i * 0.14, 0.36, 0)
		n.stange(n.BLECH, g, g + Vector3(0, -0.03, -0.12), 0.012, "c9ccce", 5)
		n.stange(n.GLATT, g + Vector3(0, 0.04, 0), g + Vector3(0, 0.17, 0.02), 0.013, ["2a2c30", "a8322a", "f4f0e6"][i], 6, 0.02)
	n.kiste(n.GLATT, Vector3(x0 + 0.45, y0 + 1.28, o.z - 0.05), Vector3(0.34, 0.24, 0.04), "22262a", Basis(Vector3.UP, 0.15) * Basis(Vector3.RIGHT, 0.2))
	n.kiste(n.GLATT, Vector3(x0 + 0.45, y0 + 1.14, o.z - 0.03), Vector3(0.22, 0.05, 0.18), "3a3f42")
	var ku := Vector3(x0 + 1.3, y0 + 1.12, o.z + 0.02)
	n.stange(n.GLATT, ku, ku + Vector3(0, 0.05, 0), 0.05, "f6f4ee", 8)
	n.stange(n.GLATT, ku + Vector3(0, 0.05, 0), ku + Vector3(0, 0.065, 0), 0.19, "f6f4ee", 16)
	n.stange(n.GLATT, ku + Vector3(0, 0.065, 0), ku + Vector3(0, 0.14, 0), 0.15, "7a4422", 14)
	n.stange(n.GLATT, ku + Vector3(0, 0.14, 0), ku + Vector3(0, 0.155, 0), 0.152, "f4e6d8", 14)
	for i in range(8 if n.stufe > 1 else 0):
		n.kugel(n.GLATT, ku + Vector3(cos(i * TAU / 8) * 0.11, 0.17, sin(i * TAU / 8) * 0.11), Vector3.ONE * 0.018, "c8202c", 5, 3)
	for i in range(8 if n.stufe > 1 else 3):                   # Gläser auf der Theke
		_glas(n, Vector3(x0 + 2.75 + (i % 4) * 0.10, y0 + 1.12, o.z - 0.12 + (i / 4) * 0.1), 0.15)
	# Regale an der Trennwand: links Gläser, rechts Flaschen (über Kopfhöhe des Durchgangs frei)
	var wz := kz + 0.06
	for e in [[iw - 0.42, 0.75], [x0 + 0.15, 0.95]]:
		for i in range(3):
			var y := y0 + 1.35 + i * 0.36
			n.kiste(n.BALKEN, Vector3(e[0], y, wz + 0.12), Vector3(e[1], 0.03, 0.22), holz)
			var zahl := int(e[1] / (0.095 if n.stufe > 1 else 0.24))
			for k in range(zahl):
				var g := Vector3(e[0] - e[1] / 2.0 + e[1] * (k + 0.5) / zahl, y + 0.015, wz + 0.13)
				if e[0] > x0 + 1.0:
					_flasche(n, g, 0.28, 0.034, ["4a6b34", "7a3a1c", "c8a040", "2a4a5a", "a8322a"][(k + i) % 5])
				else:
					_glas(n, g, 0.17)


static func _theke_mittel(n, x0: float, y0: float, z: float, kz: float, iw: float, holz: Color) -> void:
	"""die Kleinteile der Theke in Stufe 1: Zapfsäule, Kuchen, Kasse und Regale als einfache Formen"""
	n.kiste(n.BLECH, Vector3(x0 + 2.2, y0 + 1.3, z), Vector3(0.09, 0.36, 0.09), "d8b040")
	n.kiste(n.BLECH, Vector3(x0 + 2.2, y0 + 1.48, z), Vector3(0.4, 0.09, 0.09), "d8b040")
	n.stange(n.GLATT, Vector3(x0 + 1.3, y0 + 1.12, z), Vector3(x0 + 1.3, y0 + 1.27, z), 0.15, "7a4422", 8)
	n.kiste(n.GLATT, Vector3(x0 + 0.45, y0 + 1.28, z - 0.05), Vector3(0.34, 0.24, 0.04), "22262a")
	for e in [[iw - 0.42, 0.75, "7a4a2c", 0.26], [x0 + 0.15, 0.95, "b8ccd2", 0.12]]:
		for i in range(3):
			var y := y0 + 1.35 + i * 0.36
			n.kiste(n.BALKEN, Vector3(e[0], y, kz + 0.18), Vector3(e[1], 0.03, 0.22), holz, Basis(), ["z-"])
			for k in range(3):
				n.kiste(n.GLATT, Vector3(e[0] - e[1] / 2.0 + e[1] * (k + 0.5) / 3.0, y + 0.015 + e[3] / 2.0, kz + 0.19), Vector3(0.2, e[3], 0.07), e[2], Basis(), ["z-", "y-", "x+", "x-"])


static func _ofen(n, o: Vector3, decke: float) -> void:
	"""Kachelofen mit Sitzbank, o = Mitte an der Wand am Boden"""
	var c := "3f6f5a"
	n.kiste(n.STEIN, o + Vector3(0, 0.1, 0.42), Vector3(1.4, 0.2, 0.82), "a39c90")
	n.kiste(n.FLIESEN, o + Vector3(0, 0.95, 0.36), Vector3(1.2, 1.5, 0.68), c)
	n.kiste(n.GLATT, o + Vector3(0, 1.73, 0.36), Vector3(1.3, 0.08, 0.76), "5a8a72")
	n.kiste(n.FLIESEN, o + Vector3(0, 1.95, 0.32), Vector3(0.8, 0.4, 0.52), c)
	n.kiste(n.GLATT, o + Vector3(0, 2.17, 0.32), Vector3(0.88, 0.06, 0.60), "5a8a72")
	n.stange(n.BLECH, o + Vector3(0, 2.2, 0.28), Vector3(o.x, decke, o.z + 0.28), 0.08, "3a3a3a", 10)
	n.kiste(n.BLECH, o + Vector3(0, 0.72, 0.71), Vector3(0.46, 0.42, 0.03), "2e2c2a")
	n.kiste(n.FENSTER, o + Vector3(0, 0.72, 0.728), Vector3(0.34, 0.28, 0.004), Color(0.085, 0.07, 1.0), Basis(), ["x+", "x-", "y+", "y-", "z-"])
	n.kiste(n.BALKEN, o + Vector3(0, 0.44, 0.86), Vector3(1.4, 0.05, 0.28), "a87444")
	for s in [-0.6, 0.6]:
		n.kiste(n.BALKEN, o + Vector3(s, 0.2, 0.86), Vector3(0.07, 0.4, 0.24), "8a5a34")
