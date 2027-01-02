extends RefCounted
## Häuser (Nr. haeuser-1): die einfachen Häuser der echten Orte (geo.gd, Daten aus OpenStreetMap) im Stil von haeuser_netz.gd.
## Der Grundriss ist ein beliebiges Vieleck; Hunderte Häuser stehen im selben Netz, darum sparsam: nah höchstens rund 700, fern rund
## 150 Dreiecke je Haus. haus(n, poly, o) schreibt ein Haus in das Netz-Objekt n.
## o: y0 (Wandfuss), top (Traufe), roof_h, gable, r (geo._min_rect), kind (building=…), saat 0…1, stufe, schnee (m);
## freiwillig: boden (Höhe des Erdgeschosses, sonst y0 + 0.4), gelaende (Callable (x, z) -> Höhe, für Haustür und Stufen),
## dach (zweites Netz-Objekt für Dach und Kamin, weil die Wärmekamera Wand und Dach verschieden zeigt).
## So spart es: Fensterreihen teilen sich Leibung und Rahmen (durchgehende Flächen, die hinter der Wand verschwinden), Wandstücke
## in derselben Ebene dürfen sich überdecken, weil Farbe und Muster gleich sind.

const Netz = preload("res://scripts/haeuser_netz.gd")
const Einbau = preload("res://scripts/haeuser_einbau.gd")
const Sperre = preload("res://scripts/faden_sperre.gd")          # nie zwei Fäden über denselben festen Listen
const ZELLE := 60.0                          # Häuser in Feldern von 60 m, je Feld ein Netz
const SCHRITT_MS := 4.0                      # Browser ohne Fäden: so lange höchstens je Bild rechnen
const NAH := 110.0                           # bis hier (Mitte des Felds) die nahe Fassung
const ARTEN := ["rechteck", "l_form", "garage", "garagen", "scheune", "schopf", "block", "kirche", "bauernhaus", "gewerbe", "laden", "hang", "strasse"]

const PUTZ := ["ece7dc", "e6dcc8", "efede8", "d9d1c2", "e2d6cb", "e5d9b8", "dadcd4", "d9cabb"]
const PUTZ_BLOCK := ["ecebe6", "ded8cc", "d2d3d0", "e6dcc8", "cfc4b4"]
const HOLZ := ["9a7a5a", "84664c", "a58a68", "786150", "93877a"]
const STEINE := ["a89f90", "b3a790", "9a958c"]
const LADEN := ["58806a", "8e4a42", "70889c", "6a5546", "8a9490"]
const ZIEGEL := ["94685a", "9a7060", "86604f", "766058", "636060"]
const TUEREN := ["5a3820", "3f5a48", "7a2e26", "44525e", "8a6238"]
const TORE := ["d9d8d2", "7d8488", "6a4a30", "a9b0ae"]

const ANSICHTEN := {
	"rechteck": ["rechteck", {"saat": 0.12}, Vector3(11.0, 2.6, 14.5), Vector3(0.0, 3.0, 0.0), 42.0, "tag", 2],
	"rechteck_dach": ["rechteck", {"saat": 0.47}, Vector3(-13.0, 11.0, 12.0), Vector3(0.0, 3.0, 0.0), 42.0, "tag", 2],
	"rechteck_nah": ["rechteck", {"saat": 0.12}, Vector3(3.5, 1.7, 8.5), Vector3(0.0, 2.0, 3.0), 60.0, "tag", 2],
	"l_form": ["l_form", {"saat": 0.33}, Vector3(14.0, 7.0, 16.0), Vector3(0.0, 2.6, 0.0), 45.0, "tag", 2],
	"garage": ["garage", {"saat": 0.2}, Vector3(5.0, 2.0, 8.5), Vector3(0.0, 1.3, 0.0), 45.0, "tag", 2],
	"garagen": ["garagen", {"saat": 0.6}, Vector3(7.0, 3.6, 12.0), Vector3(0.0, 1.3, 0.0), 50.0, "tag", 2],
	"scheune": ["scheune", {"saat": 0.4}, Vector3(15.0, 3.0, 18.0), Vector3(0.0, 3.6, 0.0), 45.0, "tag", 2],
	"schopf": ["schopf", {"saat": 0.7}, Vector3(4.5, 1.9, 7.0), Vector3(0.0, 1.4, 0.0), 45.0, "tag", 2],
	"block": ["block", {"saat": 0.3}, Vector3(24.0, 7.0, 32.0), Vector3(0.0, 5.0, 0.0), 45.0, "tag", 2],
	"block_dach": ["block", {"saat": 0.3}, Vector3(-20.0, 24.0, 24.0), Vector3(0.0, 8.0, 0.0), 45.0, "tag", 2],
	"kirche": ["kirche", {"saat": 0.5}, Vector3(22.0, 5.0, 24.0), Vector3(0.0, 7.0, 0.0), 48.0, "tag", 2],
	"bauernhaus": ["bauernhaus", {"saat": 0.15}, Vector3(-15.0, 3.0, 17.0), Vector3(0.0, 4.0, 0.0), 45.0, "tag", 2],
	"gewerbe": ["gewerbe", {"saat": 0.35}, Vector3(24.0, 6.0, 26.0), Vector3(0.0, 3.0, 0.0), 45.0, "tag", 2],
	"laden": ["laden", {"saat": 0.8}, Vector3(14.0, 3.0, 18.0), Vector3(0.0, 2.6, 0.0), 45.0, "tag", 2],
	"hang": ["hang", {"saat": 0.55}, Vector3(12.0, 2.6, 14.5), Vector3(0.0, 2.6, 0.0), 45.0, "tag", 2],
	"rechteck_tuer": ["rechteck", {"saat": 0.47}, Vector3(-6.5, 1.8, 11.0), Vector3(0.0, 2.2, 0.0), 50.0, "tag", 2],
	"scheune_tor": ["scheune", {"saat": 0.4}, Vector3(-15.0, 3.0, -17.0), Vector3(0.0, 3.6, 0.0), 45.0, "tag", 2],
	"schopf_tuer": ["schopf", {"saat": 0.7}, Vector3(-4.5, 1.9, -7.0), Vector3(0.0, 1.4, 0.0), 45.0, "tag", 2],
	"kirche_tor": ["kirche", {"saat": 0.5}, Vector3(-25.0, 3.0, -20.0), Vector3(-2.0, 7.0, -1.0), 52.0, "tag", 2],
	"block_tuer": ["block", {"saat": 0.3}, Vector3(-16.0, 3.0, -24.0), Vector3(0.0, 5.0, 0.0), 50.0, "tag", 2],
	"hang_hinten": ["hang", {"saat": 0.55}, Vector3(-8.0, 3.6, -11.0), Vector3(0.0, 3.0, 0.0), 48.0, "tag", 2],
	"gewerbe_tor": ["gewerbe", {"saat": 0.35}, Vector3(-22.0, 6.0, -24.0), Vector3(0.0, 3.0, 0.0), 45.0, "tag", 2],
	"l_form_hinten": ["l_form", {"saat": 0.33}, Vector3(-12.0, 4.0, -13.0), Vector3(0.0, 2.6, 0.0), 45.0, "tag", 2],
	"laden_hinten": ["laden", {"saat": 0.8}, Vector3(-14.0, 3.0, -16.0), Vector3(0.0, 2.6, 0.0), 45.0, "tag", 2],
	"strasse": ["strasse", {"saat": 0.1}, Vector3(2.0, 9.0, 34.0), Vector3(0.0, 2.0, -6.0), 60.0, "tag", 2],
	"strasse_mensch": ["strasse", {"saat": 0.1}, Vector3(-26.8, 1.8, 10.0), Vector3(-14.0, 2.6, -4.0), 60.0, "tag", 2],
	"strasse_winter": ["strasse", {"saat": 0.1, "schnee": 0.2}, Vector3(-30.0, 5.0, 14.0), Vector3(4.0, 2.0, -6.0), 58.0, "abend", 2],
	"strasse_fern": ["strasse", {"saat": 0.1}, Vector3(2.0, 9.0, 34.0), Vector3(0.0, 2.0, -6.0), 60.0, "tag", 0],
	"rechteck_winter": ["rechteck", {"saat": 0.12, "schnee": 0.2}, Vector3(11.0, 2.6, 14.5), Vector3(0.0, 3.0, 0.0), 42.0, "abend", 2],
	"rechteck_fern": ["rechteck", {"saat": 0.12}, Vector3(11.0, 2.6, 14.5), Vector3(0.0, 3.0, 0.0), 42.0, "tag", 0],
	"block_fern": ["block", {"saat": 0.3}, Vector3(24.0, 7.0, 32.0), Vector3(0.0, 5.0, 0.0), 45.0, "tag", 0],
	"block_abend": ["block", {"saat": 0.3, "schnee": 0.15}, Vector3(24.0, 7.0, 32.0), Vector3(0.0, 5.0, 0.0), 45.0, "abend", 2],
}


class Stift:
	"""schreibt Flächen schnell in eigene Felder; Rahmen: o (Ursprung), r (rechts), n (nach aussen), y ist die Welthöhe"""
	var v := PackedVector3Array()
	var nn := PackedVector3Array()
	var u := PackedVector2Array()
	var w := PackedVector2Array()
	var c := PackedColorArray()
	var o := Vector3.ZERO
	var r := Vector3.RIGHT
	var n := Vector3.BACK
	var uo := 0.0                                                # Versatz des Musters je Wand

	func rahmen(o_: Vector3, r_: Vector3, n_: Vector3) -> void:
		o = Vector3(o_.x, 0.0, o_.z)
		r = r_
		n = n_

	func p(x: float, y: float, z: float) -> Vector3:
		return Vector3(o.x + r.x * x + n.x * z, y, o.z + r.z * x + n.z * z)

	func tri(a: Vector3, b: Vector3, d: Vector3, no: Vector3, ua: Vector2, ub: Vector2, ud: Vector2, art: int, col: Color, z: float) -> void:
		var k := Vector2(art, z)
		v.append(a)
		u.append(ua)
		if (b - a).cross(d - a).dot(no) > 0.0:                   # Vorderseite wie in haeuser_netz.dreieck
			v.append(d)
			v.append(b)
			u.append(ud)
			u.append(ub)
		else:
			v.append(b)
			v.append(d)
			u.append(ub)
			u.append(ud)
		for _i in range(3):
			nn.append(no)
			w.append(k)
			c.append(col)

	func vier(a: Vector3, b: Vector3, d: Vector3, e: Vector3, no: Vector3, ua: Vector2, ub: Vector2, ud: Vector2, ue: Vector2, art: int, col: Color, z: float) -> void:
		tri(a, b, d, no, ua, ub, ud, art, col, z)
		tri(a, d, e, no, ua, ud, ue, art, col, z)

	func feld(art: int, x0: float, y0: float, x1: float, y1: float, z: float, col: Color, s: float, hoch := false, oben = null) -> void:
		"""ein stehendes Rechteck in der Wandebene; oben = andere Farbe an der Oberkante"""
		var ox := o.x + n.x * z
		var oz := o.z + n.z * z
		var a := Vector3(ox + r.x * x0, y0, oz + r.z * x0)
		var b := Vector3(ox + r.x * x0, y1, oz + r.z * x0)
		var d := Vector3(ox + r.x * x1, y1, oz + r.z * x1)
		var e := Vector3(ox + r.x * x1, y0, oz + r.z * x1)
		var c1: Color = col if oben == null else oben
		var ua := Vector2(x0 + uo, y0)
		var ub := Vector2(x0 + uo, y1)
		var ud := Vector2(x1 + uo, y1)
		var ue := Vector2(x1 + uo, y0)
		if hoch:
			ua = Vector2(y0, x0 + uo)
			ub = Vector2(y1, x0 + uo)
			ud = Vector2(y1, x1 + uo)
			ue = Vector2(y0, x1 + uo)
		v.append(a)
		v.append(b)
		v.append(d)
		v.append(a)
		v.append(d)
		v.append(e)
		u.append(ua)
		u.append(ub)
		u.append(ud)
		u.append(ua)
		u.append(ud)
		u.append(ue)
		c.append(col)
		c.append(c1)
		c.append(c1)
		c.append(col)
		c.append(c1)
		c.append(col)
		var k := Vector2(art, s)
		for _i in range(6):
			nn.append(n)
			w.append(k)

	func glas(x0: float, y0: float, x1: float, y1: float, z: float, uv: Rect2, gross: Vector2, licht: float, s: float) -> void:
		"""eine Scheibe; uv = Ausschnitt des ganzen Fensters in Metern, gross = Breite und Höhe des ganzen Fensters"""
		var ox := o.x + n.x * z
		var oz := o.z + n.z * z
		var a := Vector3(ox + r.x * x0, y0, oz + r.z * x0)
		var b := Vector3(ox + r.x * x0, y1, oz + r.z * x0)
		var d := Vector3(ox + r.x * x1, y1, oz + r.z * x1)
		var e := Vector3(ox + r.x * x1, y0, oz + r.z * x1)
		var g := uv.end
		for q in [a, b, d, a, d, e]:
			v.append(q)
		var ua := uv.position
		u.append(ua)
		u.append(Vector2(ua.x, g.y))
		u.append(g)
		u.append(ua)
		u.append(g)
		u.append(Vector2(g.x, ua.y))
		var col := Color(gross.x / 4.0, gross.y / 4.0, licht)
		var k := Vector2(Netz.FENSTER, s)
		for _i in range(6):
			nn.append(n)
			w.append(k)
			c.append(col)

	func liegend(art: int, x0: float, x1: float, z0: float, z1: float, y: float, auf: float, col: Color, s: float) -> void:
		"""ein waagrechtes Rechteck, auf = +1 schaut nach oben, -1 nach unten"""
		vier(p(x0, y, z0), p(x1, y, z0), p(x1, y, z1), p(x0, y, z1), Vector3(0, auf, 0),
				Vector2(x0, z0), Vector2(x1, z0), Vector2(x1, z1), Vector2(x0, z1), art, col, s)

	func quer(art: int, x: float, y0: float, y1: float, z0: float, z1: float, seite: float, col: Color, s: float) -> void:
		"""ein stehendes Rechteck quer zur Wand, seite = +1 schaut nach rechts, -1 nach links"""
		vier(p(x, y0, z0), p(x, y1, z0), p(x, y1, z1), p(x, y0, z1), r * seite,
				Vector2(z0, y0), Vector2(z0, y1), Vector2(z1, y1), Vector2(z1, y0), art, col, s)

	func kasten(art: int, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, col: Color, s: float, unten := false, oben := true) -> void:
		"""ein Quader an der Wand, ohne Rückseite"""
		feld(art, x0, y0, x1, y1, z1, col, s)
		quer(art, x0, y0, y1, z0, z1, -1.0, col, s)
		quer(art, x1, y0, y1, z0, z1, 1.0, col, s)
		if oben:
			liegend(art, x0, x1, z0, z1, y1, 1.0, col, s)
		if unten:
			liegend(art, x0, x1, z0, z1, y0, -1.0, col, s)

	func ab(ziel) -> void:
		ziel._v.append_array(v)
		ziel._n.append_array(nn)
		ziel._u.append_array(u)
		ziel._w.append_array(w)
		ziel._c.append_array(c)


static func hat(art: String) -> bool:
	return art in ARTEN


static func zahl(saat: float, k: float) -> float:
	return fposmod(sin(k * 12.9898 + saat * 78.233) * 43758.5453, 1.0)


static func f(c: String) -> Color:
	return Color.html("#" + c)


# ---- wie sieht das Haus aus -------------------------------------------------------------------------------------------
static func _stil(kind: String, flaeche: float, hoch: float, gable: bool, saat: float) -> Dictionary:
	"""Wandarten (unten, oben, Giebel), Fenster und Zubehör je Gebäudeart"""
	var z1 := zahl(saat, 1.0)
	var z2 := zahl(saat, 2.0)
	var z3 := zahl(saat, 3.0)
	var z4 := zahl(saat, 4.0)
	var holz := f(HOLZ[int(z1 * 4.99)])
	var putz := f(PUTZ[int(z2 * 7.99)])
	var stein := f(STEINE[int(z3 * 2.99)])
	var s := {"typ": "haus", "a0": Netz.PUTZ, "c0": putz, "a1": Netz.PUTZ, "c1": putz, "hoch": false, "ag": Netz.PUTZ, "cg": putz, "sockel": 0.3,
			"cs": f("a9a49b"), "as": Netz.PUTZ, "raster": 2.75 + 0.7 * z3, "fb": 1.0, "fh": 1.3, "sims": 0.92, "px": 2, "py": 2, "laden": null,
			"rahmen": f("f2ede2"), "licht": 0.55, "geschoss": 2.7, "ecken": false, "kamin": true, "tor": "", "tuer": f(TUEREN[int(z4 * 4.99)]),
			"balkon": false, "ziegel": f(ZIEGEL[int(zahl(saat, 5.0) * 4.99)]), "holz": holz, "vorhang": true}
	if kind in ["garage", "garages", "carport"]:
		s.merge({"typ": "garage", "raster": 0.0, "kamin": false, "tor": "garage", "sockel": 0.12, "tuer": f(TORE[int(z4 * 3.99)])}, true)
	elif kind in ["barn", "farm_auxiliary", "stable", "shed", "hut", "cabin", "roof", "cowshed", "sty"] or flaeche < 20.0 or hoch < 2.7 and flaeche < 40.0:
		var gross := flaeche > 60.0 and hoch > 3.2
		s.merge({"typ": "scheune" if gross else "schopf", "a0": Netz.BRETTER, "c0": holz, "a1": Netz.BRETTER, "c1": holz, "hoch": true, "ag": Netz.BRETTER,
				"cg": holz.lightened(0.05), "sockel": 0.7 if gross else 0.2, "as": Netz.STEIN, "cs": stein, "raster": 4.2 if gross else 2.4, "fb": 0.8, "fh": 0.7,
				"sims": 1.45 if gross else 1.15, "py": 1, "kamin": kind == "cabin", "tor": "scheune" if gross else "", "ecken": true, "licht": 0.12, "geschoss": 20.0,
				"tuer": holz.darkened(0.25), "vorhang": kind == "cabin", "rahmen": holz.lightened(0.28)}, true)
		if kind == "roof":
			s["raster"] = 0.0
	elif kind in ["church", "chapel", "cathedral", "temple"]:
		s.merge({"typ": "kirche", "raster": 3.9, "fb": 1.15, "fh": clampf(hoch - 3.2, 1.2, 5.0), "sims": 1.9, "px": 2, "py": 3, "kamin": false, "geschoss": 60.0, "licht": 0.9,
				"as": Netz.STEIN, "cs": stein, "sockel": 0.6, "vorhang": false, "tuer": f("5a3820"), "rahmen": f("8d877c")}, true)
		if z1 < 0.35:
			s.merge({"a0": Netz.STEIN, "a1": Netz.STEIN, "ag": Netz.STEIN, "c0": stein.lightened(0.12), "c1": stein.lightened(0.12), "cg": stein.lightened(0.12)}, true)
	elif kind in ["industrial", "warehouse", "commercial", "greenhouse", "hangar"]:
		var blech := f(["b9c0c4", "8fa0aa", "d6d6d0", "9aa59a"][int(z1 * 3.99)])
		s.merge({"typ": "gewerbe", "a0": Netz.BLECH, "a1": Netz.BLECH, "ag": Netz.BLECH, "c0": blech, "c1": blech, "cg": blech, "raster": 3.4, "fb": 2.7, "fh": 1.0,
				"sims": 1.3, "px": 2, "py": 1, "kamin": false, "tor": "gewerbe", "geschoss": 3.4, "sockel": 0.45, "licht": 0.3, "vorhang": false, "rahmen": f("4a5052"),
				"tuer": f("5a6468")}, true)
	elif kind in ["apartments", "retail", "school", "office", "public", "hospital", "hotel", "university", "supermarket", "dormitory"] or (not gable and hoch > 7.0):
		var pb := f(PUTZ_BLOCK[int(z2 * 4.99)])
		s.merge({"typ": "block", "c0": pb, "c1": pb, "cg": pb, "raster": 3.1 + 0.5 * z3, "fb": 1.7, "fh": 1.4, "sims": 0.85, "px": 2, "py": 1, "geschoss": 2.9,
				"rahmen": f("f0efea") if z4 < 0.55 else f("4a5052"), "balkon": kind == "apartments" or kind == "yes", "tuer": f("4a5052"), "kamin": true}, true)
		if z1 < 0.45:                                              # Erdgeschoss in einem dunkleren Ton
			s["c0"] = pb.darkened(0.22)
		if kind in ["retail", "supermarket"]:
			s.merge({"sims": 0.45, "fh": 1.95, "fb": 2.3, "raster": 3.4, "licht": 0.8}, true)      # grosse Schaufenster
	elif kind == "farm" or kind == "farmhouse" or (kind in ["house", "detached", "yes", "residential"] and gable and z1 > 0.72):
		s.merge({"typ": "bauernhaus", "a1": Netz.BRETTER, "c1": holz, "ag": Netz.BRETTER, "cg": holz.lightened(0.06), "as": Netz.STEIN, "cs": stein, "sockel": 0.55,
				"laden": f(LADEN[int(z4 * 3.99)]), "ecken": true}, true)
		if z2 < 0.3:
			s.merge({"a0": Netz.STEIN, "c0": stein.lightened(0.08)}, true)
	else:
		if gable and z3 < 0.35:                                   # Giebel mit Brettern
			s.merge({"ag": Netz.BRETTER, "cg": holz}, true)
		if gable and z4 < 0.65:
			s["laden"] = f(LADEN[int(zahl(saat, 6.0) * 4.99)])
	if not gable and s["typ"] == "haus":                         # Flachdach: neueres Haus
		s.merge({"py": 1, "fb": 1.5, "rahmen": f("4a5052") if z4 < 0.5 else f("f0efea"), "kamin": false}, true)
	return s


# ---- das Haus ---------------------------------------------------------------------------------------------------------
static func haus(n, poly: PackedVector2Array, o: Dictionary) -> void:
	var stufe := int(o.get("stufe", 2))
	var saat := float(o.get("saat", 0.0))
	var y0 := float(o["y0"])
	var top := float(o["top"])
	var eg := clampf(float(o.get("boden", y0 + 0.4)), y0, top - 2.0)
	var r: Dictionary = o.get("r", {})
	var gable: bool = bool(o.get("gable", false)) and not r.is_empty()
	var rh: float = float(o.get("roof_h", 0.0)) if gable else 0.0
	var schnee := float(o.get("schnee", 0.0))
	var gel: Callable = o.get("gelaende", Callable())
	var pp := _sauber(poly)
	var m := pp.size()
	if m < 3:
		return
	var fl := 0.0
	for i in range(m):
		fl += pp[i].cross(pp[(i + 1) % m])
	if fl < 0.0:                                                   # immer gleiche Umlaufrichtung
		pp.reverse()
	fl = absf(fl) / 2.0
	var s := _stil(str(o.get("kind", "yes")), fl, top - eg, gable, saat)
	var stift := Stift.new()
	# Geschosse
	var g_n := maxi(1, int((top - eg) / float(s["geschoss"]) + 0.32))
	var gh := (top - eg) / g_n
	var sims: float = minf(float(s["sims"]), gh * 0.42) if s["typ"] != "kirche" else float(s["sims"])
	var fh: float = minf(float(s["fh"]), gh - sims - 0.28)
	# Wände und Zahl der Fenster
	var seiten := []                                               # [Anfang, Länge, rechts, aussen, Spalten]
	var fenster := 0
	var raster: float = s["raster"]
	for i in range(m):
		var a := pp[(i + 1) % m]                                  # von aussen gesehen links
		var b := pp[i]
		var L := a.distance_to(b)
		var d := (b - a) / maxf(L, 0.001)
		var sp := 0
		if raster > 0.0 and fh > 0.35 and L > float(s["fb"]) + 1.0:
			sp = maxi(1, int((L - 0.7) / raster))
		seiten.append([a, L, d, Vector2(-d.y, d.x), sp])
		fenster += sp * g_n
	var eng := maxf(1.0, fenster / (130.0 if stufe > 0 else 110.0))   # sehr grosse Gebäude: weniger, dafür breitere Fenster
	if eng > 1.0:
		fenster = 0
		for q in seiten:
			if q[4] > 0:
				q[4] = maxi(1, int(q[4] / eng))
			fenster += q[4] * g_n
	var fb: float = float(s["fb"]) * minf(eng, 1.8)
	var genau: int = 3 if fenster <= 14 else (2 if fenster <= 26 else (1 if fenster <= 50 else 0))      # wie viel je Fenster
	if stufe == 1:
		genau = mini(genau, 1)
	# Haustür und Tor: die Seite, vor der der Boden am besten passt, sonst lange Seiten zuerst
	var vorn := -1
	var best := -INF
	for i in range(m):
		var q: Array = seiten[i]
		var L: float = q[1]
		if L < 2.2:
			continue
		var mitte: Vector2 = q[0] + q[2] * L * 0.5 + q[3] * 0.7
		var tief: float = absf(eg - float(gel.call(mitte.x, mitte.y))) if gel.is_valid() else 0.0
		var wert: float = minf(L, 14.0) * 0.25 - tief * 4.0 + 1.6 * zahl(saat, 20.0 + i)
		if s["tor"] == "garage" and L < 7.5:                       # Einzelgarage: Tor an der schmalen Seite
			wert = -absf(L - 3.2) - tief * 4.0 + 0.4 * zahl(saat, 20.0 + i)
		if s["typ"] == "kirche" and gable:                          # Kirche: Portal in der Giebelwand
			wert += 20.0 if _am_first(q, r) else 0.0
		if wert > best:
			best = wert
			vorn = i
	if s["typ"] == "kirche" and vorn >= 0:                       # gerade Zahl Fenster, das Portal steht dazwischen
		seiten[vorn][4] = int(seiten[vorn][4]) / 2 * 2
	for i in range(m):
		var q: Array = seiten[i]
		if float(q[1]) < 0.05:
			continue
		stift.rahmen(Vector3(q[0].x, 0, q[0].y), Vector3(q[2].x, 0, q[2].y), Vector3(q[3].x, 0, q[3].y))
		stift.uo = zahl(saat, 40.0 + i) * 9.0
		if stufe > 0:
			_seite(stift, q, s, i == vorn, y0, eg, top, g_n, gh, sims, fb, fh, genau, stufe, saat + i * 0.071, gel, gable and maxf(_hoch_ueber(q, r, 0.0), _hoch_ueber(q, r, q[1])) < 0.1 * float(r["b"]) and not _am_first(q, r) or not gable)
		else:
			_seite_fern(stift, q, s, i == vorn, y0, eg, top, g_n, gh, sims, fb, fh, fenster, saat + i * 0.071)
		if gable:
			_giebel(stift, q, s, r, rh, top, stufe, saat + i * 0.071)
	stift.ab(n)
	var dach := Stift.new()
	if gable:
		_satteldach(dach, r, top, rh, s, stufe, schnee, y0 if m <= 6 else INF)
	else:
		_flachdach(dach, pp, top, s, stufe, schnee)
	if bool(s["kamin"]) and not r.is_empty() and (gable or stufe > 0):
		var c: Vector2 = r["c"]
		var u: Vector2 = r["u"]
		var ort := c + u * float(r["a"]) * (0.5 if zahl(saat, 9.0) < 0.5 else -0.45)
		if gable:
			ort += Vector2(-u.y, u.x) * float(r["b"]) * 0.22
		if Geometry2D.is_point_in_polygon(ort, pp):
			_kamin(dach, ort, u, top + rh * 0.78 - 0.25 if gable else top - 0.2, top + rh + 0.55 if gable else top + 0.9, s, stufe, schnee)
	dach.ab(o.get("dach", n))


static func _hoch_ueber(q: Array, r: Dictionary, x: float) -> float:
	"""Abstand eines Wandpunkts von der Traufe nach innen (0 = an der Traufe, r.b = unter dem First)"""
	var u: Vector2 = r["u"]
	var p: Vector2 = q[0] + q[2] * x
	return maxf(0.0, float(r["b"]) - absf((p - (r["c"] as Vector2)).dot(Vector2(-u.y, u.x))))


static func _am_first(q: Array, r: Dictionary) -> bool:
	"""kreuzt diese Wand den First (Giebelwand)?"""
	var u: Vector2 = r["u"]
	var v := Vector2(-u.y, u.x)
	var a: Vector2 = q[0] - r["c"]
	return a.dot(v) * (a + q[2] * float(q[1])).dot(v) < 0.0


static func _sauber(poly: PackedVector2Array) -> PackedVector2Array:
	"""ohne Punkte, die (fast) auf einer geraden Wand liegen (höchstens 3 cm daneben)"""
	var out := PackedVector2Array()
	var m := poly.size()
	for i in range(m):
		var b := poly[i]
		var a := out[out.size() - 1] if not out.is_empty() else poly[m - 1]
		var c := poly[(i + 1) % m]
		if a.distance_to(b) < 0.03:
			continue
		var d := c - a
		if d.length() > 0.1 and absf((b - a).cross(d)) / d.length() < 0.03 and (b - a).dot(d) > 0.0 and (c - b).dot(d) > 0.0:
			continue
		out.append(b)
	return out


static func _seite(t: Stift, q: Array, s: Dictionary, ist_vorn: bool, y0: float, eg: float, top: float, g_n: int, gh: float, sims: float, fb: float, fh: float, genau: int, stufe: int, saat: float, gel: Callable, traufe: bool) -> void:
	"""eine Wand aus der Nähe: Sockel, Wandbänder, Fensterreihen mit Tiefe, Läden, Tür"""
	var L: float = q[1]
	var sp: int = q[4]
	var ys: float = eg + float(s["sockel"])
	var cs: Color = s["cs"]
	var hoch: bool = s["hoch"]
	t.feld(s["as"], -0.05, y0, L + 0.05, ys, 0.05, cs, 0.4)
	t.liegend(s["as"], -0.05, L + 0.05, 0.0, 0.05, ys, 1.0, cs.lightened(0.12), 0.4)
	var laden = s["laden"] if genau >= 1 else null
	var cw := L / maxi(1, sp)
	if laden != null and cw < fb * 2.0 + 0.3:
		laden = null
	var tor_x := -1.0
	if ist_vorn:
		tor_x = _tor(t, s, L, eg, top, saat, gel, sp, cw, fb, fh, sims)
	var zonen := [[ys, top, s["a0"], s["c0"], 0, g_n]]               # [von, bis, Art, Farbe, erste Reihe, letzte + 1]
	if g_n > 1 and (s["a0"] != s["a1"] or s["c0"] != s["c1"]):
		zonen = [[ys, eg + gh, s["a0"], s["c0"], 0, 1], [eg + gh, top, s["a1"], s["c1"], 1, g_n]]
	for zo in zonen:
		var art: int = zo[2]
		var col: Color = zo[3]
		var r0: int = zo[4]
		var r1: int = zo[5]
		var ho: bool = hoch and art == Netz.BRETTER
		var z := 0.37
		var schatten := col.darkened(0.30) if traufe else col
		if sp == 0:
			if zo[1] - zo[0] > 1.2 and zo[1] == top:
				t.feld(art, 0, zo[0], L, top - 0.6, 0, col, z, ho)
				t.feld(art, 0, top - 0.6, L, top, 0, col, z, ho, schatten)
			else:
				t.feld(art, 0, zo[0], L, zo[1], 0, col, z, ho)
			continue
		var y: float = zo[0]
		var u0 := eg + r0 * gh + sims
		var o1 := eg + (r1 - 1) * gh + sims + fh
		var lc := col.darkened(0.16)
		for k in range(r0, r1):                                      # Bänder unter, zwischen und über den Reihen
			t.feld(art, 0, y, L, eg + k * gh + sims, 0, col, z, ho)
			y = eg + k * gh + sims + fh
		t.feld(art, 0, y, L, zo[1], 0, col, z, ho, schatten if zo[1] == top else null)
		var x := 0.0
		for i in range(sp):                                          # Pfeiler und seitliche Leibungen, einmal je Spalte
			var xl := (i + 0.5) * cw - fb / 2.0
			t.feld(art, x, u0, xl, o1, 0, col, z, ho)
			if r0 == 0:                                                # über alle Geschosse, die Wandbänder verdecken den Rest
				var oo := eg + (g_n - 1) * gh + sims + fh
				var lq := (s["c1"] as Color).lerp(s["c0"], 0.5).darkened(0.16)
				t.quer(Netz.PUTZ, xl, u0, oo, -0.17, 0.0, 1.0, lq, z)
				t.quer(Netz.PUTZ, xl + fb, u0, oo, -0.17, 0.0, -1.0, lq, z)
			x = xl + fb
		t.feld(art, x, u0, L, o1, 0, col, z, ho)
		var xa := 0.5 * cw - fb / 2.0
		var xb := L - xa
		for k in range(r0, r1):                                      # Sturz und Rahmen, einmal je Reihe
			var yu := eg + k * gh + sims
			t.liegend(Netz.PUTZ, xa, xb, -0.17, 0.0, yu + fh, -1.0, lc.darkened(0.15), z)
			t.feld(Netz.BALKEN, xa, yu, xb, yu + fh, -0.17, s["rahmen"], z)
			if genau <= 1:
				t.liegend(Netz.GLATT, xa, xb, -0.17, 0.0, yu, 1.0, cs.lightened(0.2), z)
	if sp == 0:
		return
	# je Fenster: Scheiben, Sims, Läden
	var gr := Vector2(fb, fh)
	var px: int = s["px"] if genau >= 1 else 1
	var py: int = s["py"] if genau >= 3 or s["typ"] == "kirche" else 1
	var sc: Color = cs.lightened(0.25) if s["typ"] != "bauernhaus" else (s["rahmen"] as Color)
	for k in range(g_n):
		var yu := eg + k * gh + sims
		for i in range(sp):
			var xm := (i + 0.5) * cw
			if k == 0 and tor_x >= 0.0 and absf(xm - tor_x) < cw * 0.5:
				continue
			var z := zahl(saat, 60.0 + k * 31.0 + i)
			var bx := (fb - 0.14 - 0.06 * (px - 1)) / px
			var by := (fh - 0.14 - 0.05 * (py - 1)) / py
			for ix in range(px):
				for iy in range(py):
					var gx := 0.07 + ix * (bx + 0.06)
					var gy := 0.07 + iy * (by + 0.05)
					var uv := Rect2(gx, gy, bx, by)
					if not s["vorhang"]:                               # Mitte des Fensters: dort zeichnet das Muster keinen Vorhang
						uv = Rect2(fb * (0.38 + 0.2 * gx / fb), gy, 0.2 * bx, by)
					t.glas(xm - fb / 2.0 + gx, yu + gy, xm - fb / 2.0 + gx + bx, yu + gy + by, -0.135, uv, gr, s["licht"], z)
			if genau >= 2:                                             # Sims
				t.liegend(Netz.GLATT, xm - fb / 2 - 0.08, xm + fb / 2 + 0.08, -0.17, 0.08, yu + 0.01, 1.0, sc, z)
				t.feld(Netz.GLATT, xm - fb / 2 - 0.08, yu - 0.06, xm + fb / 2 + 0.08, yu + 0.01, 0.08, sc.darkened(0.06), z)
			if laden != null:
				_laeden(t, xm, yu, fb, fh, laden, genau >= 2, z)
			if s["typ"] == "kirche":
				_bogen(t, xm, yu + fh, fb, s)
	if s["ecken"] and L > 1.5:                                       # Eckbretter
		var hc := (s["c1"] as Color).lightened(0.12)
		var yv: float = ys if s["a0"] == Netz.BRETTER else eg + gh
		if yv < top - 0.5:
			t.feld(Netz.BALKEN, -0.04, yv, 0.16, top - 0.12, 0.04, hc, 0.2, true)
			t.feld(Netz.BALKEN, L - 0.16, yv, L + 0.04, top - 0.12, 0.04, hc, 0.7, true)
	if s["a0"] != s["a1"]:                                           # Balken zwischen Mauer und Holz
		t.feld(Netz.BALKEN, -0.05, eg + gh - 0.12, L + 0.05, eg + gh + 0.08, 0.05, (s["c1"] as Color).lightened(0.12), 0.3)
		t.liegend(Netz.BALKEN, -0.05, L + 0.05, 0.0, 0.05, eg + gh - 0.12, -1.0, s["c1"], 0.3)
	if s["balkon"] and g_n > 2 and L > 12.0:
		_balkone(t, s, L, sp, cw, eg, gh, g_n, saat)


static func _laeden(t: Stift, xm: float, yu: float, fb: float, fh: float, col: Color, kante: bool, z: float) -> void:
	"""offene Fensterläden; die Lamellen zeichnet das Brettermuster (enger, weil die Musterhöhe gestreckt ist)"""
	var lb := fb * 0.5
	for se: float in [-1.0, 1.0]:
		var x0: float = xm + se * (fb / 2.0 + 0.04)
		var x1: float = x0 + se * lb
		var a := minf(x0, x1)
		var b := maxf(x0, x1)
		var n0 := t.u.size()
		t.feld(Netz.BRETTER, a, yu - 0.02, b, yu + fh + 0.02, 0.05, col, z)
		for i in range(n0, n0 + 6):
			t.u[i].y = (t.u[i].y - yu) * 1.4
		if kante:
			t.quer(Netz.GLATT, x1, yu - 0.02, yu + fh + 0.02, 0.0, 0.05, se, col.darkened(0.15), z)


static func _bogen(t: Stift, xm: float, yo: float, fb: float, s: Dictionary) -> void:
	"""runder Abschluss: zwei Ecken der Öffnung in der Wandfarbe"""
	var rr := fb / 2.0
	for se: float in [-1.0, 1.0]:
		var pts := []
		for i in range(4):
			var w := PI / 2.0 * i / 3.0
			pts.append(Vector2(xm + se * rr * cos(w), yo - rr + rr * sin(w)))
		var e := Vector2(xm + se * rr, yo)
		for i in range(3):
			t.tri(t.p(e.x, e.y, 0), t.p(pts[i].x, pts[i].y, 0), t.p(pts[i + 1].x, pts[i + 1].y, 0), t.n, e + Vector2(t.uo, 0), pts[i] + Vector2(t.uo, 0), pts[i + 1] + Vector2(t.uo, 0), s["a0"], s["c0"], 0.37)


static func _tor(t: Stift, s: Dictionary, L: float, eg: float, top: float, saat: float, gel: Callable, sp: int, cw: float, fb: float, fh: float, sims: float) -> float:
	"""Haustür, Garagen- oder Scheunentor; gibt die Mitte zurück (dort entfällt das Fenster), -1 = keines"""
	var z := zahl(saat, 11.0)
	var col: Color = s["tuer"]
	var hoch := top - eg
	if s["tor"] == "garage":
		var zahl_t := maxi(1, int((L - 0.3) / 3.0))
		var gb := minf(2.6, L / zahl_t - 0.4)
		var th := minf(2.15, hoch - 0.25)
		var hell := (s["c0"] as Color).darkened(0.12)
		for i in range(zahl_t):
			var xm := L * (i + 0.5) / zahl_t
			t.feld(Netz.BLECH, xm - gb / 2, eg - 0.05, xm + gb / 2, eg + th, 0.06, col, 0.21, true)
			var yb := eg + th - 0.42                                   # Lichtband im Tor
			for k in range(3):
				var x0 := xm - gb * 0.42 + gb * 0.29 * k
				t.glas(x0, yb, x0 + gb * 0.26, yb + 0.22, 0.07, Rect2(0.1, 0, 0.05, 0.2), Vector2(0.25, 0.22), 0.0, 0.5)
			_rahmen(t, xm, eg, gb, th, 0.12, 0.10, hell)
			t.feld(Netz.BLECH, xm - 0.14, eg + 0.85, xm + 0.14, eg + 0.89, 0.075, f("3a3d3e"), 0.5)
		return -1.0
	if s["tor"] == "scheune" or s["tor"] == "gewerbe":
		var tb := clampf(L * 0.42, 2.0, 3.6)
		var th := minf(3.4, hoch - 0.35)
		var xm := L * 0.5
		if sp > 0:                                                    # mittig auf einer Spalte
			xm = (int(sp / 2) + 0.5) * cw
			tb = maxf(minf(tb, cw - 0.3), fb + 0.1)
			th = maxf(th if s["tor"] == "scheune" else minf(th, 3.0), sims + fh + 0.05)
			th = minf(th, hoch - 0.1)
		if s["tor"] == "gewerbe":
			t.feld(Netz.BLECH, xm - tb / 2, eg - 0.05, xm + tb / 2, eg + th, 0.07, f("d2d5d2"), 0.21, true)
			_rahmen(t, xm, eg, tb, th, 0.14, 0.14, f("4a5052"))
			return xm
		t.feld(Netz.BRETTER, xm - tb / 2, eg - 0.05, xm + tb / 2, eg + th, 0.07, col, 0.21, true)
		var hell := (s["c0"] as Color).lightened(0.16)
		_rahmen(t, xm, eg, tb, th, 0.16, 0.14, hell)
		t.feld(Netz.GLATT, xm - 0.02, eg, xm + 0.02, eg + th, 0.08, col.darkened(0.6), 0.5)
		for se: float in [-1.0, 1.0]:                                       # Querhölzer und Strebe je Flügel
			var x0: float = xm + (0.06 if se > 0.0 else -tb / 2 + 0.04)
			var x1 := x0 + tb / 2 - 0.10
			t.feld(Netz.BALKEN, x0, eg + th * 0.12, x1, eg + th * 0.12 + 0.15, 0.105, hell, 0.3)
			t.feld(Netz.BALKEN, x0, eg + th * 0.82, x1, eg + th * 0.82 + 0.15, 0.105, hell, 0.6)
			var a := Vector2(x0 if se < 0.0 else x1, eg + th * 0.12 + 0.15)
			var b := Vector2(x1 if se < 0.0 else x0, eg + th * 0.82)
			t.vier(t.p(a.x - 0.09, a.y, 0.10), t.p(a.x + 0.09, a.y, 0.10), t.p(b.x + 0.09, b.y, 0.10), t.p(b.x - 0.09, b.y, 0.10), t.n,
					Vector2(0, 0), Vector2(0, 0.18), Vector2(3, 0.18), Vector2(3, 0), Netz.BALKEN, hell, 0.4)
		return xm
	# Haustür
	if s["typ"] == "schopf" and hoch < 2.0:
		return -1.0
	var gross: bool = s["typ"] == "kirche"
	var glas_t: bool = s["typ"] == "block"
	var tb := 1.7 if gross else (maxf(fb, 1.2) if glas_t else maxf(1.0, fb if sp > 0 else 0.0))
	var th := minf(3.0 if gross else 2.12, hoch - 0.2)
	if sp > 0 and not gross:
		th = maxf(th, sims + fh + 0.02)
	var xt := L * 0.5
	if sp > 0:
		xt = (int(z * sp * 0.999) + 0.5) * cw
	if gross:
		xt = L * 0.5
	if s["typ"] == "schopf":
		tb = minf(1.0, L * 0.5) if sp == 0 else maxf(1.0, fb)
	if glas_t:
		t.feld(Netz.BALKEN, xt - tb / 2, eg, xt + tb / 2, eg + th, 0.06, col, 0.3)
		for se: float in [-1.0, 1.0]:
			var x0: float = xt + (0.04 if se > 0.0 else -tb / 2 + 0.08)
			t.glas(x0, eg + 0.12, x0 + tb / 2 - 0.12, eg + th - 0.08, 0.08, Rect2(tb * 0.4, 0.3, 0.2, th - 0.5), Vector2(tb, th), 1.0, 0.3)
	else:
		t.feld(Netz.BRETTER, xt - tb / 2, eg, xt + tb / 2, eg + th, 0.06, col, 0.3, true)        # knapp vor dem Sockel
		if s["typ"] != "schopf" and not gross:
			t.glas(xt - tb * 0.28, eg + th * 0.64, xt + tb * 0.28, eg + th * 0.9, 0.08, Rect2(0.2, 0.0, 0.1, 0.4), Vector2(0.5, 0.5), 1.0, 0.3)
		t.feld(Netz.BLECH, xt - tb * 0.42, eg + 0.98, xt - tb * 0.42 + 0.14, eg + 1.03, 0.11, f("c9b98a"), 0.5)
	var rc: Color = s["rahmen"] if s["a0"] != Netz.BRETTER else (s["c0"] as Color).lightened(0.15)
	_rahmen(t, xt, eg, tb, th, 0.12, 0.14, rc)
	# Stufe, am Hang so hoch wie nötig
	var hier := eg - 0.16
	if gel.is_valid():
		var vor := t.p(xt, 0, 0.5)
		hier = minf(hier, float(gel.call(vor.x, vor.z)))
	var st := f("b4afa6")
	t.kasten(Netz.STEIN, xt - tb / 2 - 0.25, xt + tb / 2 + 0.25, hier - 0.15, eg + 0.01, 0.0, 0.55, st, 0.6)
	if eg - hier > 0.3:
		t.kasten(Netz.STEIN, xt - tb / 2 - 0.25, xt + tb / 2 + 0.25, hier - 0.15, (eg + hier) / 2.0, 0.55, 0.9, st, 0.2)
	# Vordach
	if not gross and s["typ"] != "schopf" and hoch > th + 0.45:
		var b2 := tb / 2 + 0.35
		var yv := eg + th + 0.34
		var aus := 0.95
		var dc: Color = s["ziegel"] if not glas_t else f("5a6468")
		var no := (Vector3.UP * aus + t.n * 0.22).normalized()
		t.vier(t.p(xt - b2, yv, 0), t.p(xt + b2, yv, 0), t.p(xt + b2, yv - 0.22, aus), t.p(xt - b2, yv - 0.22, aus), no,
				Vector2(-b2, 1.0), Vector2(b2, 1.0), Vector2(b2, 0), Vector2(-b2, 0), Netz.ZIEGEL if not glas_t else Netz.BLECH, dc, 0.4)
		var hc: Color = (s["holz"] as Color) if not glas_t else dc
		t.vier(t.p(xt - b2, yv - 0.09, 0), t.p(xt + b2, yv - 0.09, 0), t.p(xt + b2, yv - 0.31, aus), t.p(xt - b2, yv - 0.31, aus), -no,
				Vector2(-b2, 1.0), Vector2(b2, 1.0), Vector2(b2, 0), Vector2(-b2, 0), Netz.BRETTER, hc.darkened(0.2), 0.4)
		t.feld(Netz.BALKEN, xt - b2, yv - 0.33, xt + b2, yv - 0.20, aus + 0.01, hc, 0.4)
		for se: float in [-1.0, 1.0]:
			t.vier(t.p(xt + se * b2, yv - 0.11, 0), t.p(xt + se * b2, yv + 0.02, 0), t.p(xt + se * b2, yv - 0.20, aus), t.p(xt + se * b2, yv - 0.33, aus), t.r * se,
					Vector2(0, 0), Vector2(0, 0.13), Vector2(1, 0.13), Vector2(1, 0), Netz.BALKEN, hc, 0.4)
	return xt if sp > 0 and not gross else -1.0


static func _rahmen(t: Stift, xm: float, y: float, b: float, h: float, r: float, vor: float, col: Color) -> void:
	"""Einfassung um Tür oder Tor: drei Hölzer mit Dicke (14 Dreiecke)"""
	var x0 := xm - b / 2
	var x1 := xm + b / 2
	t.feld(Netz.BALKEN, x0 - r, y, x0, y + h, vor, col, 0.2, true)
	t.feld(Netz.BALKEN, x1, y, x1 + r, y + h, vor, col, 0.8, true)
	t.feld(Netz.BALKEN, x0 - r, y + h, x1 + r, y + h + r, vor, col, 0.5)
	t.quer(Netz.GLATT, x0 - r, y, y + h + r, 0.0, vor, -1.0, col.darkened(0.12), 0.5)
	t.quer(Netz.GLATT, x1 + r, y, y + h + r, 0.0, vor, 1.0, col.darkened(0.12), 0.5)
	t.quer(Netz.GLATT, x0, y, y + h, 0.0, vor, 1.0, col.darkened(0.25), 0.5)
	t.quer(Netz.GLATT, x1, y, y + h, 0.0, vor, -1.0, col.darkened(0.25), 0.5)


static func _balkone(t: Stift, s: Dictionary, L: float, sp: int, cw: float, eg: float, gh: float, g_n: int, saat: float) -> void:
	"""Balkone übereinander, erst ab dem ersten Stock"""
	var je := maxi(3, int(ceil(sp / 3.0)))
	var gel := f(["5a6468", "8fa0aa", "b9c0c4", "7a6a58"][int(zahl(saat, 15.0) * 3.99)])
	var i := 1
	while i < sp - 1:
		var x0 := i * cw + 0.12
		var x1 := (i + 1) * cw - 0.12
		for k in range(1, g_n):
			var y := eg + k * gh
			var beton := (s["c1"] as Color).darkened(0.1)
			t.feld(Netz.BLECH, x0, y - 0.12, x1, y + 1.02, 1.3, gel, 0.4)
			t.liegend(Netz.GLATT, x0, x1, 0.0, 1.3, y - 0.12, -1.0, beton.darkened(0.2), 0.4)
			t.liegend(Netz.GLATT, x0, x1, 0.0, 1.3, y + 0.05, 1.0, beton, 0.4)
			t.quer(Netz.BLECH, x0, y - 0.12, y + 1.02, 0.0, 1.3, -1.0, gel, 0.4)
			t.quer(Netz.BLECH, x1, y - 0.12, y + 1.02, 0.0, 1.3, 1.0, gel, 0.4)
		i += je


static func _seite_fern(t: Stift, q: Array, s: Dictionary, ist_vorn: bool, y0: float, eg: float, top: float, g_n: int, gh: float, sims: float, fb: float, fh: float, fenster: int, saat: float) -> void:
	"""eine Wand aus der Ferne: glatte Wand, davor je Fenster eine Fläche mit Läden oder Rahmen und eine Scheibe"""
	var L: float = q[1]
	var sp: int = q[4]
	var ys: float = eg + float(s["sockel"])
	var hoch: bool = s["hoch"]
	t.feld(s["as"], 0, y0, L, ys, 0, s["cs"], 0.4)
	if g_n > 1 and (s["a0"] != s["a1"] or s["c0"] != s["c1"]):
		t.feld(s["a0"], 0, ys, L, eg + gh, 0, s["c0"], 0.37)
		t.feld(s["a1"], 0, eg + gh, L, top, 0, s["c1"], 0.37)
	else:
		t.feld(s["a0"], 0, ys, L, top, 0, s["c0"], 0.37, hoch)
	var tor_x := -9.0
	if ist_vorn:
		var col: Color = s["tuer"]
		if s["tor"] == "garage":
			var zt := maxi(1, int((L - 0.3) / 3.0))
			var gb := minf(2.6, L / zt - 0.4)
			for i in range(zt):
				var xm := L * (i + 0.5) / zt
				t.feld(Netz.BLECH, xm - gb / 2, eg, xm + gb / 2, eg + minf(2.15, top - eg - 0.25), 0.06, col, 0.21, true)
		else:
			var tb := 1.05
			var th := 2.12
			tor_x = L * 0.5
			if s["tor"] != "":
				tb = clampf(L * 0.42, 2.0, 3.6)
				th = 3.4 if s["tor"] == "scheune" else 3.0
				if sp > 0:
					tor_x = (int(sp / 2) + 0.5) * cw_von(L, sp)
					tb = maxf(minf(tb, L / sp - 0.3), fb + 0.1)
				if s["tor"] == "gewerbe":
					col = f("c9ccca")
			elif sp > 0:
				tor_x = (int(zahl(saat, 11.0) * sp * 0.999) + 0.5) * cw_von(L, sp)
			if s["typ"] == "kirche":
				tor_x = L * 0.5
				tb = 1.7
				th = 3.0
			t.feld(Netz.BRETTER, tor_x - tb / 2, eg, tor_x + tb / 2, eg + minf(th, top - eg - 0.2), 0.10, col, 0.3, true)
	if sp == 0:
		return
	var cw := L / sp
	var laden = s["laden"]
	if laden != null and cw < fb * 2.0 + 0.3:
		laden = null
	var paar := 2 if fenster > 90 else 1                             # viele Fenster: zwei nebeneinander als eine Fläche
	var mit_rahmen: bool = fenster <= 26
	var vh: bool = s["vorhang"] and paar == 1
	for k in range(g_n):
		var yu := eg + k * gh + sims
		var i := 0
		while i < sp:
			var i1 := mini(i + paar, sp)
			var xl := (i + 0.5) * cw - fb / 2.0
			var xr := (i1 - 0.5) * cw + fb / 2.0
			var z := zahl(saat, 60.0 + k * 31.0 + i)
			i = i1
			if k == 0 and tor_x > xl - 0.4 and tor_x < xr + 0.4:
				continue
			if mit_rahmen:
				var lb := fb * 0.5 if laden != null else 0.0
				t.feld(Netz.GLATT, xl - lb, yu - 0.04, xr + lb, yu + fh, 0.05, laden if laden != null else s["rahmen"], z)
			t.glas(xl + 0.08, yu + 0.06, xr - 0.08, yu + fh - 0.08, 0.10, Rect2(0.07, 0.07, xr - xl - 0.14, fh - 0.14) if vh else Rect2(0.4 * fb, 0, 0.2 * fb, fh),
					Vector2(xr - xl if vh else fb, fh), s["licht"], z)


static func cw_von(L: float, sp: int) -> float:
	return L / maxi(1, sp)


# ---- Giebel und Dach --------------------------------------------------------------------------------------------------
static func _giebel(t: Stift, q: Array, s: Dictionary, r: Dictionary, rh: float, top: float, stufe: int, saat: float) -> void:
	"""die Wand über der Traufe bis unter das Dach (gleiche Höhen wie geo._gable_h)"""
	var u: Vector2 = r["u"]
	var v := Vector2(-u.y, u.x)
	var c: Vector2 = r["c"]
	var b := maxf(0.1, float(r["b"]))
	var L: float = q[1]
	var qa: float = ((q[0] as Vector2) - c).dot(v)
	var qb: float = qa + (q[2] as Vector2).dot(v) * L
	var ha := rh * clampf(1.0 - absf(qa) / b, 0.0, 1.0)
	var hb := rh * clampf(1.0 - absf(qb) / b, 0.0, 1.0)
	var spitze := -1.0
	if qa * qb < 0.0:
		spitze = L * qa / (qa - qb)
	if maxf(ha, hb) < 0.06 and spitze < 0.0:
		return
	var art: int = s["ag"]
	var col: Color = s["cg"]
	var ho := art == Netz.BRETTER
	var hoehe := func(x: float) -> float:
		return top + rh * clampf(1.0 - absf(qa + (qb - qa) * x / L) / b, 0.0, 1.0)
	var stueck := func(x0: float, x1: float, unten: float) -> void:
		var y0: float = hoehe.call(x0)
		var y1: float = hoehe.call(x1)
		var uv := func(x: float, y: float) -> Vector2: return Vector2(y, x + t.uo) if ho else Vector2(x + t.uo, y)
		t.vier(t.p(x0, unten, 0), t.p(x0, y0, 0), t.p(x1, y1, 0), t.p(x1, unten, 0), t.n, uv.call(x0, unten), uv.call(x0, y0), uv.call(x1, y1), uv.call(x1, unten), art, col, 0.37)
	if ho and stufe > 0:                                              # Balken am Fuss des Giebels
		t.feld(Netz.BALKEN, 0.0 if ha > 0.2 else 0.14, top - 0.12, L if hb > 0.2 else L - 0.14, top + 0.04, 0.05, col.lightened(0.14), 0.4)
	if spitze < 0.0:
		stueck.call(0.0, L, top)
		return
	if s["raster"] == 0.0 or rh < 1.9 or L < 4.5 or spitze < 1.2 or L - spitze < 1.2:
		stueck.call(0.0, spitze, top)
		stueck.call(spitze, L, top)
		return
	var fb := 0.8
	var fh := minf(1.0, rh - 1.15)
	var yu := top + 0.35
	var z := zahl(saat, 55.0)
	if s["typ"] == "kirche":
		fh = 0.8
		yu = top + rh * 0.3
	if stufe == 0:
		stueck.call(0.0, spitze, top)
		stueck.call(spitze, L, top)
		t.glas(spitze - fb / 2, yu, spitze + fb / 2, yu + fh, 0.10, Rect2(0, 0, fb, fh), Vector2(fb, fh), s["licht"], z)
		return
	stueck.call(0.0, spitze - fb / 2, top)
	stueck.call(spitze + fb / 2, L, top)
	t.feld(art, spitze - fb / 2, top, spitze + fb / 2, yu, 0, col, 0.37, ho)
	stueck.call(spitze - fb / 2, spitze, yu + fh)
	stueck.call(spitze, spitze + fb / 2, yu + fh)
	var lc := col.darkened(0.16)
	t.quer(Netz.PUTZ, spitze - fb / 2, yu, yu + fh, -0.17, 0.0, 1.0, lc, z)
	t.quer(Netz.PUTZ, spitze + fb / 2, yu, yu + fh, -0.17, 0.0, -1.0, lc, z)
	t.liegend(Netz.PUTZ, spitze - fb / 2, spitze + fb / 2, -0.17, 0.0, yu + fh, -1.0, lc, z)
	t.feld(Netz.BALKEN, spitze - fb / 2, yu, spitze + fb / 2, yu + fh, -0.17, s["rahmen"], z)
	for k in range(2):
		var gx := 0.07 + k * (fb - 0.08) / 2.0
		var gb := fb / 2.0 - 0.10
		t.glas(spitze - fb / 2 + gx, yu + 0.07, spitze - fb / 2 + gx + gb, yu + fh - 0.07, -0.135, Rect2(gx, 0.07, gb, fh - 0.14), Vector2(fb, fh), s["licht"], z)
	t.liegend(Netz.GLATT, spitze - fb / 2 - 0.08, spitze + fb / 2 + 0.08, -0.17, 0.08, yu + 0.01, 1.0, s["rahmen"], z)
	t.feld(Netz.GLATT, spitze - fb / 2 - 0.08, yu - 0.06, spitze + fb / 2 + 0.08, yu + 0.01, 0.08, s["rahmen"], z)


static func _satteldach(t: Stift, r: Dictionary, top: float, rh: float, s: Dictionary, stufe: int, schnee: float, rohr: float) -> void:
	"""gleiche Lage und gleicher Überstand wie geo._gable_roof, dazu Dicke, Untersicht, Sichtbretter, Rinne und Firstziegel"""
	var u: Vector2 = r["u"]
	var c: Vector2 = r["c"]
	var a := float(r["a"]) + 0.35
	var b := float(r["b"]) + 0.45
	var drop := rh * 0.45 / maxf(0.1, float(r["b"]))
	var u3 := Vector3(u.x, 0, u.y)
	var v3 := Vector3(-u.y, 0, u.x)
	var m := Vector3(c.x, 0, c.y)
	var ziegel: Color = s["ziegel"]
	var holz: Color = (s["holz"] as Color).lightened(0.06)
	var hang := Vector2(b, rh + drop).length()
	var dick := 0.17
	for se: float in [-1.0, 1.0]:
		var no := (v3 * se * (rh + drop) + Vector3.UP * b).normalized()
		var e1 := m - u3 * a + v3 * se * b + Vector3.UP * (top - drop)
		var e2 := m + u3 * a + v3 * se * b + Vector3.UP * (top - drop)
		var f1 := m - u3 * a + Vector3.UP * (top + rh)
		var f2 := m + u3 * a + Vector3.UP * (top + rh)
		var tief := Vector3.DOWN * dick
		if schnee <= 0.0:
			t.vier(e1, e2, f2, f1, no, Vector2(0, 0), Vector2(2 * a, 0), Vector2(2 * a, hang), Vector2(0, hang), Netz.ZIEGEL, ziegel, 0.3)
		else:                                                          # die Schneedecke verdeckt die Ziegel ganz
			var auf := Vector3.UP * schnee
			var weiss := f("f4f7fb")
			t.vier(e1 + auf, e2 + auf, f2 + auf, f1 + auf, no, Vector2(0, 0), Vector2(2 * a, 0), Vector2(2 * a, hang), Vector2(0, hang), Netz.SCHNEE, weiss, 0.3)
			t.vier(e1, e2, e2 + auf, e1 + auf, v3 * se, Vector2(0, 0), Vector2(2 * a, 0), Vector2(2 * a, schnee), Vector2(0, schnee), Netz.SCHNEE, weiss, 0.3)
			t.vier(e1, f1, f1 + auf, e1 + auf, -u3, Vector2(0, 0), Vector2(hang, 0), Vector2(hang, schnee), Vector2(0, schnee), Netz.SCHNEE, weiss, 0.3)
			t.vier(e2, f2, f2 + auf, e2 + auf, u3, Vector2(0, 0), Vector2(hang, 0), Vector2(hang, schnee), Vector2(0, schnee), Netz.SCHNEE, weiss, 0.3)
		t.vier(e1 + tief, e2 + tief, f2 + tief, f1 + tief, -no, Vector2(0, 0), Vector2(2 * a, 0), Vector2(2 * a, hang), Vector2(0, hang), Netz.BRETTER, holz, 0.3)
		t.vier(e1, e2, e2 + tief, e1 + tief, v3 * se, Vector2(0, 0.17), Vector2(2 * a, 0.17), Vector2(2 * a, 0), Vector2(0, 0), Netz.BALKEN, holz, 0.3)
		for g in [[e1, f1, -u3], [e2, f2, u3]]:                      # Sichtbrett am Ortgang
			var raus: Vector3 = g[2] * 0.02 if stufe > 0 else Vector3.ZERO
			var bu := Vector3.DOWN * (0.27 if stufe > 0 else dick)
			var bo := Vector3.UP * (0.03 if stufe > 0 else 0.0)
			t.vier(g[0] + raus + bo, g[1] + raus + bo, g[1] + raus + bu, g[0] + raus + bu, g[2], Vector2(0, 0.3), Vector2(hang, 0.3), Vector2(hang, 0), Vector2(0, 0), Netz.BALKEN, holz.lightened(0.08), 0.6)
		if stufe == 0:
			continue
		if schnee <= 0.0:                                             # Firstziegel
			var fz := v3 * se * 0.16 + Vector3.DOWN * (0.16 * (rh + drop) / b)
			var auf2 := Vector3.UP * 0.07
			t.vier(f1 + auf2, f2 + auf2, f2 + auf2 + fz, f1 + auf2 + fz, no, Vector2(0, 0.3), Vector2(2 * a, 0.3), Vector2(2 * a, 0.1), Vector2(0, 0.1), Netz.GLATT, ziegel.darkened(0.12), 0.3)
		# Rinne: Boden und Vorderseite, dazu das Fallrohr
		var rc := f("7a6a5c")
		var i1 := e1 + Vector3.DOWN * 0.13
		var i2 := e2 + Vector3.DOWN * 0.13
		var k1 := i1 + v3 * se * 0.13
		var k2 := i2 + v3 * se * 0.13
		var ho := Vector3.UP * 0.12
		t.vier(i1, i2, k2, k1, Vector3.DOWN, Vector2(), Vector2(), Vector2(), Vector2(), Netz.GLATT, rc, 0.5)
		t.vier(k1, k2, k2 + ho, k1 + ho, v3 * se, Vector2(), Vector2(), Vector2(), Vector2(), Netz.GLATT, rc, 0.5)
		t.vier(i1 + ho * 0.4, i2 + ho * 0.4, k2 + ho * 0.4, k1 + ho * 0.4, Vector3.UP, Vector2(), Vector2(), Vector2(), Vector2(), Netz.GLATT, rc.darkened(0.3), 0.5)
		if rohr < INF and float(r["area"]) < 700.0:
			var fu := m + u3 * (a - 0.35 - 0.3) * se + v3 * se * (float(r["b"]) + 0.06)
			for x in [[u3 * 0.05, v3 * se], [v3 * se * 0.05, u3], [v3 * se * 0.05, -u3]]:     # drei Seiten, flach an der Wand
				var w0: Vector3 = fu + (x[1] as Vector3) * 0.05
				t.vier(w0 - x[0] + Vector3.UP * rohr, w0 + x[0] + Vector3.UP * rohr, w0 + x[0] + Vector3.UP * (top - 0.25), w0 - x[0] + Vector3.UP * (top - 0.25), x[1],
						Vector2(), Vector2(), Vector2(), Vector2(), Netz.GLATT, rc, 0.5)


static func _flachdach(t: Stift, pp: PackedVector2Array, top: float, s: Dictionary, stufe: int, schnee: float) -> void:
	"""Kies mit Rand aus Blech; Oberkante des Randes = alte Dachhöhe"""
	var m := pp.size()
	var rand: bool = stufe > 0 and m <= 24
	var y := top - (0.16 if rand else 0.0)
	var art: int = Netz.KIES
	var col := f("a7a39a")
	if schnee > 0.0:
		y += schnee
		art = Netz.SCHNEE
		col = f("f4f7fb")
	var tri := Geometry2D.triangulate_polygon(pp)
	for i in range(0, tri.size(), 3):
		var a := pp[tri[i]]
		var b := pp[tri[i + 1]]
		var c := pp[tri[i + 2]]
		t.tri(Vector3(a.x, y, a.y), Vector3(b.x, y, b.y), Vector3(c.x, y, c.y), Vector3.UP, a, b, c, art, col, 0.4)
	if not rand:
		return
	var blech := f("868b8d") if s["typ"] != "schopf" else (s["c0"] as Color).lightened(0.1)
	var aussen := _versetzt(pp, 0.07)
	var innen := _versetzt(pp, -0.24)
	for i in range(m):
		var j := (i + 1) % m
		var d := (pp[j] - pp[i]).normalized()
		var no := Vector3(d.y, 0, -d.x)
		var L := pp[i].distance_to(pp[j])
		var a := aussen[i]
		var b := aussen[j]
		var ia := innen[i]
		var ib := innen[j]
		t.vier(Vector3(a.x, top - 0.24, a.y), Vector3(b.x, top - 0.24, b.y), Vector3(b.x, top, b.y), Vector3(a.x, top, a.y), no,
				Vector2(0, 0), Vector2(L, 0), Vector2(L, 0.24), Vector2(0, 0.24), Netz.GLATT, blech, 0.4)
		t.vier(Vector3(a.x, top, a.y), Vector3(b.x, top, b.y), Vector3(ib.x, top, ib.y), Vector3(ia.x, top, ia.y), Vector3.UP,
				Vector2(0, 0), Vector2(L, 0), Vector2(L, 0.3), Vector2(0, 0.3), Netz.GLATT, blech.lightened(0.1), 0.4)
		t.vier(Vector3(a.x, top - 0.24, a.y), Vector3(b.x, top - 0.24, b.y), Vector3(pp[j].x, top - 0.24, pp[j].y), Vector3(pp[i].x, top - 0.24, pp[i].y), Vector3.DOWN,
				Vector2(0, 0), Vector2(L, 0), Vector2(L, 0.1), Vector2(0, 0.1), Netz.GLATT, blech.darkened(0.2), 0.4)
		if schnee <= 0.0:
			t.vier(Vector3(ia.x, top - 0.17, ia.y), Vector3(ib.x, top - 0.17, ib.y), Vector3(ib.x, top, ib.y), Vector3(ia.x, top, ia.y), -no,
					Vector2(0, 0), Vector2(L, 0), Vector2(L, 0.17), Vector2(0, 0.17), Netz.GLATT, blech.darkened(0.1), 0.4)


static func _versetzt(pp: PackedVector2Array, weit: float) -> PackedVector2Array:
	"""das Vieleck um weit nach aussen (+) oder innen (-) verschoben, Ecken auf Gehrung"""
	var out := PackedVector2Array()
	var m := pp.size()
	for i in range(m):
		var d0 := (pp[i] - pp[(i + m - 1) % m]).normalized()
		var d1 := (pp[(i + 1) % m] - pp[i]).normalized()
		var n0 := Vector2(d0.y, -d0.x)
		var n1 := Vector2(d1.y, -d1.x)
		var g := n0 + n1
		out.append(pp[i] + g * weit / maxf(0.5, 1.0 + n0.dot(n1)))
	return out


static func _kamin(t: Stift, ort: Vector2, u: Vector2, y0: float, y1: float, s: Dictionary, stufe: int, schnee: float) -> void:
	var u3 := Vector3(u.x, 0, u.y)
	var v3 := Vector3(-u.y, 0, u.x)
	var col: Color = f("a59c8e") if s["typ"] != "block" else f("9a9c9a")
	var art: int = Netz.STEIN if s["a1"] != Netz.PUTZ else Netz.PUTZ
	for k in range(2 if stufe > 0 else 1):                             # Schaft, dann die Platte
		var h := 0.32 if k == 0 else 0.41
		var a := y0 if k == 0 else y1
		var b := y1 if k == 0 else y1 + 0.09
		for w in [[u3, v3], [v3, -u3], [-u3, -v3], [-v3, u3]]:
			var no: Vector3 = w[0]
			var m := Vector3(ort.x, 0, ort.y) + no * h
			var q: Vector3 = w[1] * h
			t.vier(m - q + Vector3.UP * a, m + q + Vector3.UP * a, m + q + Vector3.UP * b, m - q + Vector3.UP * b, no,
					Vector2(0, a), Vector2(2 * h, a), Vector2(2 * h, b), Vector2(0, b), art, col if k == 0 else col.lightened(0.15), 0.4)
		if k == 1 or stufe == 0:
			var o := Vector3(ort.x, b, ort.y)
			t.vier(o - u3 * h - v3 * h, o + u3 * h - v3 * h, o + u3 * h + v3 * h, o - u3 * h + v3 * h, Vector3.UP, Vector2(0, 0), Vector2(0.8, 0), Vector2(0.8, 0.8), Vector2(0, 0.8),
					Netz.SCHNEE if schnee > 0.0 else Netz.GLATT, f("f4f7fb") if schnee > 0.0 else f("4a4644"), 0.4)


# ---- Beispiele für die Bilder und Tests -------------------------------------------------------------------------------
static func _kasten(w: float, d: float, mitte := Vector2.ZERO, dreh := 0.0) -> PackedVector2Array:
	var out := PackedVector2Array()
	for e in [[-1, -1], [1, -1], [1, 1], [-1, 1]]:
		out.append(mitte + Vector2(e[0] * w / 2.0, e[1] * d / 2.0).rotated(dreh))
	return out


static func _werte(poly: PackedVector2Array, kind: String, h: float, flach: bool, q: Dictionary, stufe: int, saat: float) -> Dictionary:
	"""die Höhen wie in geo._building, mit h = Traufhöhe"""
	var r: Dictionary = load("res://scripts/geo.gd")._min_rect(poly)
	var g := not flach
	return {"y0": -0.4, "top": h, "roof_h": clampf(float(r["b"]) * 0.75, 1.2, 6.0) if g else 0.0, "gable": g, "r": r, "kind": kind, "saat": saat,
			"stufe": stufe, "schnee": float(q.get("schnee", 0.0)), "boden": 0.0}


static func baue(art: String, q := {}, stufe := 2):
	var saat := float(q.get("saat", 0.0))
	var n = Netz.new(stufe, saat)
	var alle := []                                                    # [Grundriss, Art, Traufe, flach]
	match art:
		"rechteck":
			alle = [[_kasten(11.0, 8.5), "house", 4.9, false]]
		"l_form":
			alle = [[PackedVector2Array([Vector2(-6, -4.5), Vector2(6, -4.5), Vector2(6, 4.5), Vector2(2.5, 4.5), Vector2(2.5, 1.0), Vector2(-6, 1.0)]), "yes", 5.6, true]]
		"garage":
			alle = [[_kasten(3.4, 6.0), "garage", 2.6, true]]
		"garagen":
			alle = [[_kasten(12.4, 5.8), "garages", 2.6, true]]
		"scheune":
			alle = [[_kasten(16.0, 11.0), "barn", 5.1, false]]
		"schopf":
			alle = [[_kasten(4.2, 3.2), "shed", 2.4, false]]
		"block":
			alle = [[_kasten(26.0, 12.0), "apartments", 12.0, true]]
		"kirche":
			alle = [[_kasten(24.0, 11.0, Vector2.ZERO, 0.4), "church", 11.5, false]]
		"bauernhaus":
			alle = [[_kasten(14.0, 11.0), "farm", 5.6, false]]
		"gewerbe":
			alle = [[_kasten(32.0, 18.0), "industrial", 8.0, true]]
		"laden":
			alle = [[_kasten(17.0, 12.0), "retail", 6.0, true]]
		"hang":
			alle = [[_kasten(11.0, 8.5), "house", 4.9, false]]
		"strasse":
			for i in range(12):
				var hinten := i % 2 == 1
				var x := -33.0 + 12.5 * (i / 2)
				var g := zahl(saat, 70.0 + i)
				var k: Array = [["house", 4.9, false], ["house", 4.6, false], ["yes", 5.6, true], ["detached", 5.0, false], ["residential", 6.6, false], ["farm", 5.4, false],
						["garage", 2.6, true], ["yes", 5.0, false], ["house", 4.8, false], ["apartments", 9.0, true], ["house", 5.0, false], ["shed", 2.4, false]][i]
				var b := 8.0 + 2.6 * g
				var t := 7.6 + 1.4 * zahl(saat, 90.0 + i)
				if k[0] == "garage":
					b = 3.4
					t = 5.8
				elif k[0] == "shed":
					b = 4.0
					t = 3.0
				alle.append([_kasten(b, t, Vector2(x, -8.0 if hinten else 8.0) + Vector2(0, -8.0), (g - 0.5) * 0.16 + (PI / 2.0 if i % 5 == 1 else 0.0)), k[0], k[1], k[2]])
	for i in range(alle.size()):
		var e: Array = alle[i]
		var o := _werte(e[0], e[1], e[2], e[3], q, stufe, saat if alle.size() == 1 else fposmod(saat + i * 0.3819, 1.0))
		if art == "hang":                                              # Gelände fällt nach vorn um 1.2 m
			o["boden"] = 0.9
			o["top"] = 5.8
			o["gelaende"] = func(_x: float, z: float) -> float: return clampf(-z * 0.2, -1.0, 0.85)
		haus(n, e[0], o)
	return n


# ---- Einbau am Ort von der Karte (geo.gd ruft dazu() je Haus und einmal fertig() auf) -----------------------------------
static var _liste := []                                            # [Grundriss, o] des Orts, der gerade gebaut wird


static func dazu(geo, poly: PackedVector2Array, o: Dictionary) -> void:
	"""ein Haus merken; die alten Wände und Dächer baut geo.gd weiter, sie bleiben nur im Wärmebild"""
	if not Einbau.an(geo.main):
		return
	o["saat"] = fposmod(sin(poly[0].x * 12.9898 + poly[0].y * 78.233) * 43758.5453, 1.0)
	_liste.append([poly, o])


static func fertig(geo) -> bool:
	"""die gemerkten Häuser in die Szene; false = nichts da, die alten bleiben sichtbar"""
	var l := _liste
	_liste = []
	if l.is_empty():
		return false
	var k := Felder.new()
	k.name = "haeuser_orte"
	k.m = geo.main
	k.fuellen(l, _boden(geo))
	geo.sc.root.add_child(k)
	Einbau.verwalter(geo.main, geo.sc.root)                        # Nacht, Schnee, Nässe
	return true


static func _boden(geo) -> Callable:
	"""geo.height mit eigenen Feldern: der Faden rechnet noch, wenn schon der nächste Ort geladen wird"""
	var g = geo.get_script()
	var nh: PackedFloat32Array = geo.near_h.duplicate()
	var fh: PackedFloat32Array = geo.far_h.duplicate()
	var nn: int = geo.near_n
	var fn: int = geo.far_n
	return func(x: float, z: float) -> float:
		if nn > 0 and absf(x) <= g.NEAR and absf(z) <= g.NEAR:
			return g._grid(nh, nn, g.NEAR, g.NEAR_STEP, x, z)
		return 0.0 if fn == 0 else g._grid(fh, fn, g.FAR, g.FAR_STEP, clampf(x, -g.FAR, g.FAR), clampf(z, -g.FAR, g.FAR))


class Felder extends Node3D:
	"""je Feld genau eine Fassung: fern (sofort gebaut) oder nah (im Hintergrund-Faden, höchstens ein Feld aufs Mal, nur in der Nähe).
	Leichte Fassung (Pi, Handy, «einfach»): nur fern"""
	var m
	var felder: Array = []                                           # {l, mi, mitte, fern, nah}
	var boden: Callable
	var _t := 0.0
	var _faden := -1
	var _bau := {}                                                   # {f: Feld, n: Netz-Objekt, i: so viele Häuser fertig (ohne Fäden)}

	func fuellen(l: Array, boden_: Callable) -> void:
		boden = boden_
		Sperre.haupt("haus")                                        # rechnet noch ein Faden an Häusern, erst fertig werden lassen
		var z := {}
		for e in l:
			var k := Vector2i((e[0][0] / ZELLE).floor())
			if not z.has(k):
				z[k] = []
			z[k].append(e)
		for k in z:
			var mi := MeshInstance3D.new()
			mi.layers = 1
			add_child(mi)
			mi.mesh = rechnen(z[k], 0).netz()
			felder.append({"l": z[k], "mi": mi, "mitte": mi.mesh.get_aabb().get_center(), "fern": mi.mesh, "nah": null})

	func rechnen(l: Array, stufe: int):
		var n = Netz.new(stufe, 0.0)
		for e in l:
			_eins(n, e, stufe)
		return n

	func _eins(n, e: Array, stufe: int) -> void:
		var werk = load("res://scripts/haeuser_orte.gd")          # eine innere Klasse sieht die Funktionen aussen nicht
		var o: Dictionary = e[1].duplicate()
		o["stufe"] = stufe
		o["gelaende"] = boden
		werk.haus(n, e[0], o)

	func _schritt() -> void:
		"""ohne Fäden (Browser): Haus für Haus im Hauptfaden, je Bild höchstens SCHRITT_MS (mindestens ein Haus)"""
		var bis := Time.get_ticks_usec() + int(SCHRITT_MS * 1000.0)
		var l: Array = _bau["f"]["l"]
		while _bau["i"] < l.size():
			_eins(_bau["n"], l[_bau["i"]], 2)
			_bau["i"] += 1
			if Time.get_ticks_usec() > bis:
				break
		if _bau["i"] >= l.size():
			_bau["f"]["nah"] = _bau["n"].netz()
			_bau = {}
			_t = 0.0

	func _exit_tree() -> void:
		if _faden >= 0:
			Sperre.warten(_faden)
			_faden = -1

	func _process(dt: float) -> void:
		if _bau.has("i"):
			_schritt()
			return
		if _faden >= 0:
			if not Sperre.fertig(_faden):
				return
			_faden = -1
			_bau["f"]["nah"] = _bau["n"].netz()
			_bau = {}
			_t = 0.0
		_t -= dt
		if _t > 0.0:
			return
		_t = Einbau.TAKT
		stand()

	func stand(sofort := false) -> void:
		"""die passende Fassung je Feld (sofort: gleich hier rechnen, für Tests und Bilder)"""
		var v = get_parent().get_node_or_null("haeuser")
		var a: Array = v.augen() if v != null else [Vector3.ZERO]
		var leicht: bool = Einbau.leicht(m)
		var naechst = null
		var nd := INF
		for f in felder:
			var d := INF
			for x in a:
				d = minf(d, (f["mitte"] as Vector3).distance_to(x))
			var mi: MeshInstance3D = f["mi"]
			var nah: bool = not leicht and d < NAH + (Einbau.LUFT if mi.mesh == f["nah"] else 0.0)
			if nah and f["nah"] == null and sofort:
				Sperre.haupt("haus")
				f["nah"] = rechnen(f["l"], 2).netz()
			if nah and f["nah"] == null and d < nd:
				nd = d
				naechst = f
			var soll = f["nah"] if nah and f["nah"] != null else f["fern"]
			if mi.mesh != soll:
				mi.mesh = soll
			if leicht or d > NAH * 2.0:                                  # weit weg: Speicher frei
				f["nah"] = null
		if naechst != null and _faden < 0 and _bau.is_empty():
			if not Einbau.mit_faden:
				_bau = {"f": naechst, "n": Netz.new(2, 0.0), "i": 0}
				return
			_bau = {"f": naechst}
			_faden = Sperre.los("haus", _im_faden)
			if _faden < 0:                                            # gerade rechnet jemand anders: beim nächsten Takt wieder
				_bau = {}

	func _im_faden() -> void:
		_bau["n"] = rechnen(_bau["f"]["l"], 2)
