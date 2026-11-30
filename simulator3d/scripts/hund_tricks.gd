extends RefCounted
## Die Tricks des Hundes (Besitzer 29.11.2026, «Hund steuern»): eine Liste, die hund_gang.gd abspielt. Ein neuer Trick =
## ein Eintrag in LISTE (id, Name auf Deutsch für T.t(), Taste) und seine Posen in POSEN.
##
## Eine Pose (alle Felder frei, fehlende = 0 / Bein normal):
##   y, z          Körper hoch / tief (m) und vor / zurück (+z = zurück)
##   pitch, roll   Neigen (+ = vorne hoch) und Rollen (um die Längsachse), um «pivot»: mitte | hinten (Gesäss) | vorne | boden
##   kopf          Vector3(neigen + = hoch, drehen, kippen)   kopf_wackel: Vector3(Amplitude neigen, drehen, kippen)
##   schwanz       heben (+) / senken (-)
##   beine         [VR, VL, HR, HL]: null = die Pfote bleibt, wo sie ist; {art: boden, v} = auf dem Boden, gegenüber dem
##                 Ruheplatz um v verschoben (m, Raum des Hundes, -z = vorne); {art: koerper, v} = gegenüber der Schulter /
##                 Hüfte im Körper (angezogen, gehoben); wink / wink_f = auf und ab (Pfote geben)
##   beweglich     der Hund darf dabei gehen (schnüffeln), v_max
## Ein Trick: «keys» = [[Zeit s, Pose], …] weich verbunden; «halten» = die letzte Pose bleibt, bis man losgeht oder einen
## anderen Trick wählt (Sitz, Platz, Männchen); sonst endet er nach der letzten Zeit. «schleife» = [von, bis] wiederholt
## (Graben, Schnüffeln), «idle» = actor.idle_kind dazu (die Ohren schlackern beim Schütteln).
## Der Spezialtrick «Festbeissen» (Besitzer 29.11.2026) braucht die Welt (was ist in Reichweite?): erkunden_hund.gd; hier nur
## seine Posen («beissen_zerren», «beissen_schnapp», «beissen_hoch»: auf den Hinterbeinen am Rucksack-Riemen / Ärmel).

const LISTE := [
	{"id": "sitz", "name": "Sitz", "taste": "X"},
	{"id": "platz", "name": "Platz", "taste": "Z"},
	{"id": "pfote", "name": "Pfote geben", "taste": ""},
	{"id": "maennchen", "name": "Männchen", "taste": ""},
	{"id": "rolle", "name": "Rolle", "taste": ""},
	{"id": "schuetteln", "name": "Schütteln", "taste": ""},
	{"id": "schnueffeln", "name": "Schnüffeln", "taste": "C"},
	{"id": "graben", "name": "Graben", "taste": ""},
	{"id": "bellen", "name": "Bellen", "taste": "B"},
	{"id": "festbeissen", "name": "Festbeissen", "taste": "G", "spezial": true},
]

const _SITZ := {"pivot": "hinten", "pitch": 0.45, "y": -0.03, "z": -0.065, "kopf": Vector3(0.05, 0, 0), "schwanz": -0.5,
		"beine": [{"art": "boden", "v": Vector3(0, 0, 0.0)}, {"art": "boden", "v": Vector3(0, 0, 0.0)},
				{"art": "boden", "v": Vector3(0.015, 0, -0.1)}, {"art": "boden", "v": Vector3(-0.015, 0, -0.1)}]}
const _PLATZ := {"pivot": "mitte", "pitch": 0.02, "y": -0.165, "z": 0.0, "kopf": Vector3(0.25, 0, 0), "schwanz": -0.3,
		"beine": [{"art": "boden", "v": Vector3(0, 0, -0.16)}, {"art": "boden", "v": Vector3(0, 0, -0.16)},
				{"art": "boden", "v": Vector3(0.04, 0, -0.1)}, {"art": "boden", "v": Vector3(-0.04, 0, -0.1)}]}

const POSEN := {
	"sitz": {"keys": [[0.0, {}], [0.45, _SITZ]], "halten": true},
	"platz": {"keys": [[0.0, {}], [0.3, _SITZ], [0.8, _PLATZ]], "halten": true},
	"pfote": {"keys": [[0.0, {}], [0.4, _SITZ],
			[0.8, {"pivot": "hinten", "pitch": 0.48, "y": -0.03, "z": -0.065, "roll": -0.06, "kopf": Vector3(0.1, 0.1, 0.15), "schwanz": -0.3,
				"beine": [{"art": "koerper", "v": Vector3(0, -0.06, -0.12), "wink": 0.025, "wink_f": 6.0}, {"art": "boden", "v": Vector3(0, 0, 0.0)},
						{"art": "boden", "v": Vector3(0.015, 0, -0.1)}, {"art": "boden", "v": Vector3(-0.015, 0, -0.1)}]}],
			[2.4, {"pivot": "hinten", "pitch": 0.48, "y": -0.03, "z": -0.065, "roll": -0.06, "kopf": Vector3(0.1, 0.1, 0.15), "schwanz": -0.3,
				"beine": [{"art": "koerper", "v": Vector3(0, -0.06, -0.12), "wink": 0.025, "wink_f": 6.0}, {"art": "boden", "v": Vector3(0, 0, 0.0)},
						{"art": "boden", "v": Vector3(0.015, 0, -0.1)}, {"art": "boden", "v": Vector3(-0.015, 0, -0.1)}]}],
			[2.8, _SITZ], [3.3, {}]]},
	"maennchen": {"keys": [[0.0, {}], [0.4, _SITZ],
			[1.0, {"pivot": "hinten", "pitch": 1.25, "y": -0.02, "z": -0.11, "kopf": Vector3(-0.55, 0, 0), "schwanz": -0.6,
				"beine": [{"art": "koerper", "v": Vector3(0, -0.07, -0.05)}, {"art": "koerper", "v": Vector3(0, -0.07, -0.05)},
						{"art": "boden", "v": Vector3(0.02, 0, -0.12)}, {"art": "boden", "v": Vector3(-0.02, 0, -0.12)}]}]],
			"halten": true, "kopf_wackel": Vector3(0.0, 0.0, 0.0)},
	"rolle": {"keys": [[0.0, {}], [0.3, _SITZ], [0.75, _PLATZ],
			[1.15, {"pivot": "mitte", "y": -0.12, "roll": 1.5, "kopf": Vector3(0.2, 0, -0.6), "schwanz": -0.2,
				"beine": [{"art": "koerper", "v": Vector3(0, -0.07, -0.03)}, {"art": "koerper", "v": Vector3(0, -0.07, -0.03)},
						{"art": "koerper", "v": Vector3(0, -0.08, -0.03)}, {"art": "koerper", "v": Vector3(0, -0.08, -0.03)}]}],
			[1.55, {"pivot": "mitte", "y": -0.11, "roll": 3.14, "kopf": Vector3(0.1, 0, 0), "schwanz": -0.2,
				"beine": [{"art": "koerper", "v": Vector3(0, -0.06, -0.02)}, {"art": "koerper", "v": Vector3(0, -0.06, -0.02)},
						{"art": "koerper", "v": Vector3(0, -0.07, 0.0)}, {"art": "koerper", "v": Vector3(0, -0.07, 0.0)}]}],
			[1.95, {"pivot": "mitte", "y": -0.12, "roll": 4.75, "kopf": Vector3(0.2, 0, 0.6), "schwanz": -0.2,
				"beine": [{"art": "koerper", "v": Vector3(0, -0.07, -0.03)}, {"art": "koerper", "v": Vector3(0, -0.07, -0.03)},
						{"art": "koerper", "v": Vector3(0, -0.08, -0.03)}, {"art": "koerper", "v": Vector3(0, -0.08, -0.03)}]}],
			[2.35, {"pivot": "mitte", "pitch": 0.02, "y": -0.15, "roll": 6.283, "kopf": Vector3(0.25, 0, 0), "schwanz": -0.3, "beine": _PLATZ["beine"]}],
			[2.9, _SITZ], [3.4, {}]]},
	"schuetteln": {"keys": [[0.0, {}], [0.15, {"y": -0.01}], [1.25, {"y": -0.01}], [1.45, {}]], "idle": "schuetteln", "schuetteln": true},
	"schnueffeln": {"keys": [[0.0, {}], [0.35, {"y": -0.02, "pitch": -0.06, "kopf": Vector3(-0.85, 0, 0), "kopf_wackel": Vector3(0.06, 0.35, 0), "schwanz": 0.15}]],
			"halten": true, "beweglich": true, "v_max": 0.7},
	"graben": {"keys": [[0.0, {}], [0.3, {"y": -0.03, "pitch": -0.16, "z": 0.02, "kopf": Vector3(-0.7, 0, 0), "schwanz": 0.3,
				"beine": [null, null, {"art": "boden", "v": Vector3(0.02, 0, 0.04)}, {"art": "boden", "v": Vector3(-0.02, 0, 0.04)}]}],
			[3.5, {"y": -0.03, "pitch": -0.16, "z": 0.02, "kopf": Vector3(-0.7, 0, 0), "schwanz": 0.3,
				"beine": [null, null, {"art": "boden", "v": Vector3(0.02, 0, 0.04)}, {"art": "boden", "v": Vector3(-0.02, 0, 0.04)}]}],
			[3.9, {}]], "graben": true},
	"bellen": {"keys": [[0.0, {}], [0.12, {"y": -0.012, "pitch": -0.04, "kopf": Vector3(0.25, 0, 0)}], [0.3, {"kopf": Vector3(0.05, 0, 0)}],
			[0.45, {"y": -0.012, "pitch": -0.04, "kopf": Vector3(0.25, 0, 0)}], [0.65, {"kopf": Vector3(0.05, 0, 0)}], [0.8, {}]], "bellen": true},
	"beissen_zerren": {"keys": [[0.0, {}], [0.25, {"y": -0.03, "z": 0.035, "pitch": -0.09, "schwanz": 0.4, "kopf_wackel": Vector3(0.05, 0.0, 0.25),
				"beine": [{"art": "boden", "v": Vector3(0, 0, -0.04)}, {"art": "boden", "v": Vector3(0, 0, -0.04)},
						{"art": "boden", "v": Vector3(0.01, 0, 0.03)}, {"art": "boden", "v": Vector3(-0.01, 0, 0.03)}]}]], "halten": true},
	"beissen_hoch": {"keys": [[0.0, {}], [0.18, {"y": -0.04, "pitch": -0.05, "z": 0.02}],                 # hoch an den Riemen / Ärmel:
			[0.5, {"pivot": "hinten", "pitch": 1.0, "y": 0.04, "z": -0.02, "kopf": Vector3(-0.35, 0, 0), "schwanz": 0.5,   # auf den Hinterbeinen,
				"kopf_wackel": Vector3(0.04, 0.0, 0.22),                                                             # vorne hängen die Pfoten
				"beine": [{"art": "koerper", "v": Vector3(0, -0.1, -0.04)}, {"art": "koerper", "v": Vector3(0, -0.1, -0.04)},
						{"art": "boden", "v": Vector3(0.025, 0, -0.06)}, {"art": "boden", "v": Vector3(-0.025, 0, -0.06)}]}]], "halten": true},
	"beissen_schnapp": {"keys": [[0.0, {}], [0.12, {"y": -0.02, "z": -0.03, "pitch": -0.1, "kopf": Vector3(-0.15, 0, 0)}], [0.4, {}]]},
}


static func liste() -> Array:
	return LISTE


static func eintrag(id: String) -> Dictionary:
	for e in LISTE:
		if str(e["id"]) == id:
			return e
	return {}


static func dauer(id: String) -> float:
	var p: Dictionary = POSEN.get(id, {})
	var ks: Array = p.get("keys", [])
	return float(ks[ks.size() - 1][0]) if not ks.is_empty() else 0.0


static func pose_bei(id: String, t: float) -> Dictionary:
	"""die Pose des Tricks zur Zeit t (weich zwischen den Schlüsseln)"""
	var p: Dictionary = POSEN.get(id, {})
	var ks: Array = p.get("keys", [])
	if ks.is_empty():
		return {}
	if t <= float(ks[0][0]):
		return _mit(p, ks[0][1])
	for i in range(ks.size() - 1):
		var t0 := float(ks[i][0])
		var t1 := float(ks[i + 1][0])
		if t <= t1:
			var u := smoothstep(0.0, 1.0, (t - t0) / maxf(0.001, t1 - t0))
			return _mit(p, mischen(ks[i][1], ks[i + 1][1], u))
	return _mit(p, ks[ks.size() - 1][1])


static func _mit(p: Dictionary, pose: Dictionary) -> Dictionary:
	var o := pose.duplicate()
	if bool(p.get("beweglich", false)):
		o["beweglich"] = true
		o["v_max"] = float(p.get("v_max", 0.6))
	if not o.has("kopf_wackel") and p.has("kopf_wackel"):
		o["kopf_wackel"] = p["kopf_wackel"]
	return o


static func mischen(a: Dictionary, b: Dictionary, u: float) -> Dictionary:
	var o := {}
	for k in ["y", "z", "pitch", "roll", "schwanz"]:
		if a.has(k) or b.has(k):
			o[k] = lerpf(float(a.get(k, 0.0)), float(b.get(k, 0.0)), u)
	for k2 in ["kopf", "kopf_wackel"]:
		if a.has(k2) or b.has(k2):
			o[k2] = (a.get(k2, Vector3.ZERO) as Vector3).lerp(b.get(k2, Vector3.ZERO) as Vector3, u)
	o["pivot"] = str(b.get("pivot", a.get("pivot", "mitte"))) if u > 0.5 or not a.has("pivot") else str(a["pivot"])
	if a.has("pivot") and b.has("pivot") and str(a["pivot"]) != str(b["pivot"]):
		o["pivot"] = str(b["pivot"])
	if a.has("beine") or b.has("beine"):
		var bl := []
		for i in range(4):
			var sa = a.get("beine", [null, null, null, null])[i]
			var sb = b.get("beine", [null, null, null, null])[i]
			if sa == null and sb == null:
				bl.append(null)
				continue
			var da: Dictionary = sa if sa != null else {"art": str(sb["art"]) if str(sb["art"]) == "boden" else "boden", "v": Vector3.ZERO}
			var db: Dictionary = sb if sb != null else {"art": "boden", "v": Vector3.ZERO}
			var art: String = str(db["art"]) if u > 0.5 else str(da["art"])
			if str(da["art"]) == str(db["art"]):
				bl.append({"art": art, "v": (da["v"] as Vector3).lerp(db["v"] as Vector3, u),
						"wink": lerpf(float(da.get("wink", 0.0)), float(db.get("wink", 0.0)), u), "wink_f": float(db.get("wink_f", da.get("wink_f", 7.0)))})
			else:
				bl.append({"art": art, "v": db["v"] if u > 0.5 else da["v"], "misch": [da, db, u]})
		o["beine"] = bl
	return o
