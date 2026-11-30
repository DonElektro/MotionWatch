extends "res://scripts/kit_schlucht.gd"
## Kapitel 6 (H6W, 29.11.2026): die Schlucht «Wo das Wasser singt» – das Set von kit_schlucht.gd mit den Daten
## kit_k6_gelaende.SCHLUCHT, dazu Rampen (Bänder an der Wand): neben dem Ersten Fall die Rippe links hinauf, beim Zweiten
## Fall rechts hinauf auf das Felsband, hinter dem Wasservorhang durch und links durch die Rinne auf die Talstufe.
## Den Ausschnitt im Gelände macht kit_k6_welt.gd (das Gelände des Tals ist nicht das des Bergtals).

var _rampen: Array = []


func _init(bt_, daten_schlucht: Dictionary) -> void:
	super._init(bt_, daten_schlucht)
	_rampen = daten_schlucht.get("rampen", [])


func boden_sq(sv: float, qv: float) -> float:
	var h := super.boden_sq(sv, qv)
	for r in _rampen:
		var a0 := float(r[0])
		var a1 := float(r[1])
		var q0 := float(r[2])
		var q1 := float(r[3])
		if sv < a0 - 0.6 or sv > a1 + 0.6 or qv < q0 - 0.6 or qv > q1 + 0.6:
			continue
		var oben := float(r[6]) if r.size() > 6 else a1
		var f := clampf((sv - a0) / maxf(oben - a0, 0.01), 0.0, 1.0)
		var hr := lerpf(float(r[4]), float(r[5]), f)
		var w := smoothstep(q0 - 0.6, q0, qv) * (1.0 - smoothstep(q1, q1 + 0.6, qv)) * smoothstep(a0 - 0.6, a0, sv) * (1.0 - smoothstep(a1, a1 + 0.6, sv))
		h = lerpf(h, hr, w)
	return h


const G = preload("res://scripts/kit_k6_gelaende.gd")


func _farbe(sv: float, qv: float, h: float, F: float, R: float, steil: float) -> Color:
	"""up on the rim: the colours of the valley ground round it (no coloured carpet seen from above)"""
	var c := super._farbe(sv, qv, h, F, R, steil)
	var oben := smoothstep(R - 3.0, R - 0.5, h) * smoothstep(0.7, 0.4, steil)
	if oben <= 0.0 or not G.bereit():
		return c
	var t := tal(sv, qv)
	var gc: Color = G.col_at(int(round((t.x - G.X0) / G.STEP)), int(round((t.y - G.Z0) / G.STEP)))
	return c.lerp(Color(gc.r, gc.g, gc.b), oben)


func _ausschneiden() -> void:
	pass                                                   # kit_k6_welt.gd cuts its own ground


func turn() -> float:
	"""the turn for the clip of bergtal_boden.gdshader (local x along the gorge)"""
	return -atan2(d.y, d.x)
