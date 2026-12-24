extends "res://scripts/bib_berg.gd"
## Kapitel 6 (H6W, 29.11.2026): die Dinge des versteckten Tals – wie bib_berg.gd gebaut (Teile in Netzen, viele gleiche
## als MultiMesh, Wärme-Zwilling, Sichtweite, Lite). Neu: Riesenarve (knorrig, dick, drei Formen, eine vom Blitz gespalten),
## alte Lärche, liegender Stamm mit Moos, Wurzelteller, Steinmannli des Grossvaters («drei Steine und oben ein Zeiger»),
## Feuerring, Steinbank.

const K6 := {"riesenarve": ["Riesenarve", "Berg"], "laerche_alt": ["Alte Lärche", "Berg"], "stamm": ["Liegender Stamm mit Moos", "Berg"],
		"wurzelteller": ["Wurzelteller", "Berg"], "steinmannli_g": ["Steinmannli des Grossvaters", "Berg"],
		"feuerring": ["Feuerring (alt)", "Berg"], "steinbank": ["Steinbank", "Berg"], "moospolster": ["Moospolster", "Berg"]}
const RINDE := "5a4634"
const RINDE_D := "463628"
const NADEL := "2a4628"


func make(kind: String, q := {}) -> Dictionary:
	if K6.has(kind):
		var d: Dictionary = call("_k6_" + kind, q)
		if not d.has("t"):
			d["t"] = "stone"
		if not d.has("lod"):
			d["lod"] = "mid"
		if bool(q.get("noob", false)):
			d.erase("ob")
		return d
	return super.make(kind, q)


func _k6_riesenarve(q: Dictionary) -> Dictionary:
	"""eine uralte Arve: Stamm bis 1.5 m dick (r = Radius am Fuss), knorrig, breite unregelmässige Krone; v 2 = vom Blitz
	gespalten (ein toter grauer Teil). 15–20 m hoch."""
	var r := float(_q(q, "r", 0.6))
	var v := int(_q(q, "v", 0)) % 3
	var col := str(_q(q, "col", NADEL))
	var p := [C(r * 0.75, 5.0, 0, 2.5, 0, RINDE, r, 0, 0, 0, "tree"), C(r * 0.55, 5.0, 0.15, 7.4, 0.1, RINDE_D, r * 0.75, 4, 0, -3, "tree"),
			S(r * 1.5, 1.0, 0, 0.3, 0, RINDE_D, "tree")]                      # the foot: wide roots
	for k in range(3):                                                         # thick roots on the ground
		var a := k * 2.1 + v
		p.append(C(r * 0.32, r * 3.2, cos(a) * r * 1.1, 0.25, sin(a) * r * 1.1, RINDE, r * 0.4, 0, rad_to_deg(-a), 78, "tree"))
	if not bool(_q(q, "krone", true)):                                         # (its crown and its bark: stil_krone.gd; here a straight trunk under the bark)
		p[1] = C(r * 0.55, 5.0, 0, 7.4, 0, RINDE, r * 0.75, 0, 0, 0, "tree")
		return {"p": p, "t": "tree", "lod": "tree", "low": true, "ob": [["circ", 0, 0, r * 1.05, 16.0]]}
	var tops := [[0.0, 11.0, 0.0, 3.4], [1.6, 9.0, 0.8, 2.6], [-1.5, 9.6, -0.6, 2.8], [0.4, 13.8, -0.3, 2.4], [-0.6, 15.6, 0.5, 1.6]]
	if v == 1:
		tops = [[0.8, 10.0, 0.4, 3.0], [-1.8, 12.0, 0.2, 2.8], [1.2, 13.5, -1.0, 2.2], [-0.4, 16.5, 0.0, 1.8], [2.4, 8.5, 1.4, 2.0]]
	for i in range(tops.size()):
		var t: Array = tops[i]
		if v == 2 and i in [1, 3]:
			continue                                                           # split by lightning: one side bare
		var c := cc(col).lightened(0.05 * (i % 2)).darkened(0.04 * (i % 3))
		p.append(S(float(t[3]), float(t[3]) * 1.1, float(t[0]), float(t[1]), float(t[2]), c, "tree"))
		p.append(B(abs(float(t[0])) + 0.6, 0.22, 0.22, float(t[0]) * 0.5, float(t[1]) - 0.8, float(t[2]) * 0.5, RINDE_D, 0, rad_to_deg(atan2(float(t[2]), float(t[0]))), 12, "tree"))
	if v == 2:
		p.append(C(r * 0.4, 7.0, 0.5, 11.0, 0.3, "8e887c", r * 0.5, 0, 0, 14, "tree"))      # the dead grey part
		p.append(B(2.4, 0.14, 0.14, 1.2, 13.0, 0.2, "8e887c", 0, 30, 28, "tree"))
	return {"p": p, "t": "tree", "lod": "tree", "low": true, "ob": [["circ", 0, 0, r * 1.05, 16.0]]}


func _k6_laerche_alt(q: Dictionary) -> Dictionary:
	var season := str(_q(q, "season", "sommer"))
	var col: String = {"fruehling": "6f9c48", "sommer": "4a6e36", "herbst": "d8a42a", "winter": "5a4c40"}.get(season, "4a6e36")
	var p := [C(0.22, 12.0, 0, 6.0, 0, "5e4230", 0.45, 0, 0, 0, "tree"), K(2.4, 6.5, 0, 6.0, 0, col, 0, 0, 0, "tree"),
			K(1.8, 5.5, 0.3, 9.4, 0.2, cc(col).darkened(0.06), 0, 0, 0, "tree"), K(1.1, 4.5, -0.2, 12.6, 0, cc(col).lightened(0.05), 0, 0, 0, "tree")]
	if not bool(_q(q, "krone", true)):
		p = [p[0]]
	if bool(_q(q, "hohl", false)):                                             # the hollow larch: a dark opening at the foot
		p.append(B(0.5, 1.0, 0.1, 0, 0.7, 0.44, "1a140e", 0, 0, 0, "tree"))
	return {"p": p, "t": "tree", "lod": "tree", "low": true, "ob": [["circ", 0, 0, 0.5, 12.0]]}


func _k6_stamm(q: Dictionary) -> Dictionary:
	"""ein umgestürzter Stamm (Länge l, Radius r) mit Moos oben und ein paar Aststummeln - liegt entlang x"""
	var l := float(_q(q, "l", 9.0))
	var r := float(_q(q, "r", 0.35))
	var y := float(_q(q, "y", r * 0.8))
	var p := [C(r, l, 0, y, 0, "6a5644", r * 1.1, 0, 0, 90, "tree"), C(r * 0.98, l * 0.85, 0, y + r * 0.35, 0, str(_q(q, "moos", "4f6a2c")), r * 1.02, 0, 0, 90, "tree"),
			S(r * 1.4, r * 1.6, -l * 0.5, y, 0, RINDE_D, "tree")]
	for k in range(3):
		p.append(C(0.06, 1.0, -l * 0.3 + k * l * 0.3, y + r * 0.7, 0.1 * k, "6a5644", 0.09, 25 - 20 * k, 0, 0, "tree"))
	return {"p": p, "t": "tree", "lod": "mid", "low": true, "ob": [["box", 0, 0, l * 0.5, r * 1.1, y + r]]}


func _k6_wurzelteller(q: Dictionary) -> Dictionary:
	"""der aufgestellte Wurzelteller eines umgestürzten Baums (2.5 m hoch): Erde, Wurzeln, Steine darin"""
	var s := float(_q(q, "s", 1.0))
	var p := [S(1.4 * s, 2.6 * s, 0, 1.2 * s, 0, "4a3a2a", "stone"), S(1.1 * s, 2.0 * s, 0.1, 1.3 * s, 0.25 * s, "5a4838", "stone"),
			S(0.3 * s, 0.3 * s, 0.4 * s, 1.8 * s, 0.4 * s, "8e8a82", "stone"), S(0.25 * s, 0.25 * s, -0.5 * s, 0.9 * s, 0.4 * s, "7c7a74", "stone")]
	for k in range(5):
		var a := k * 1.25
		p.append(C(0.07 * s, 1.2 * s, cos(a) * 1.2 * s, 1.3 * s + sin(a) * 1.0 * s, 0.3 * s, RINDE, 0.04 * s, 0, 0, rad_to_deg(a) + 90, "tree"))
	return {"p": p, "t": "stone", "lod": "mid", "low": true, "ob": [["circ", 0, 0, 1.3 * s, 2.5 * s]]}


func _k6_steinmannli_g(q: Dictionary) -> Dictionary:
	"""das Steinmannli des Grossvaters: genau drei flache Steine und oben ein kleiner länglicher Stein, der zeigt (+z = vorne)"""
	var cs := ["8e8a82", "7c7a74", "9a968e", "6a6862"]
	var p := [S(0.34, 0.24, 0, 0.11, 0, cs[0], "stone"), S(0.27, 0.2, 0.02, 0.31, -0.01, cs[1], "stone"),
			S(0.2, 0.17, -0.01, 0.48, 0.01, cs[2], "stone"), B(0.07, 0.07, 0.3, 0, 0.6, 0.08, cs[3], -6, 0, 0, "stone")]
	return {"p": p, "t": "stone", "lod": "small", "low": true}


func _k6_feuerring(_q: Dictionary) -> Dictionary:
	var p := [S(0.75, 0.05, 0, 0.0, 0, "2e2a26", "stone")]
	for k in range(9):
		var a := TAU * k / 9.0
		p.append(S(0.17, 0.16, cos(a) * 0.62, 0.06, sin(a) * 0.62, ["7c7a74", "8e8a82", "6a6862"][k % 3], "stone"))
	return {"p": p, "t": "stone", "lod": "small", "low": true}


func _k6_steinbank(_q: Dictionary) -> Dictionary:
	var p := [B(1.6, 0.14, 0.45, 0, 0.42, 0, "9a968e", 0, 0, 2, "stone"), B(0.35, 0.36, 0.4, -0.55, 0.18, 0, "7c7a74", 0, 0, 0, "stone"),
			B(0.35, 0.36, 0.4, 0.55, 0.18, 0, "7c7a74", 0, 0, 0, "stone")]
	return {"p": p, "t": "stone", "lod": "small", "low": true, "ob": [["circ", 0, 0, 0.6, 0.5, true]]}


func _k6_moospolster(q: Dictionary) -> Dictionary:
	var s := float(_q(q, "s", 1.0))
	var p := [S(0.9 * s, 0.3 * s, 0, 0.02, 0, "4a5e26", "stone"), S(0.6 * s, 0.25 * s, 0.5 * s, 0.04, 0.3 * s, "56702c", "stone")]
	return {"p": p, "t": "stone", "lod": "small", "low": true}
