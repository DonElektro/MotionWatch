extends SceneTree
## CI: --fixed-fps 120
## Test «Roboter-Labor, Robi» (freigegeben, Nr. robi-1): die Probe, ohne Bild und ohne das Labor, echte Physik auf ebenem Boden.
##   · 26 Antriebe, rund 1.8 m hoch · steht 20 s · geht vor, zurück, seitwärts, dreht, hält an und bleibt stehen
##   · keine Kraft von aussen hält ihn: ohne seine Regelung fällt er um (Gegenprobe) · ein leichter Stoss wirft ihn nicht um
##   cd simulator3d && <godot> --headless --fixed-fps 120 --path . -s "$PWD/../werkzeuge/roboter_robi_test.gd"
## Ende: «RoboterRobi-Test OK» oder «SCRIPT ERROR: RoboterRobi-Test: …» (Exit-Code 0 / 1).

const M = preload("res://scripts/roboter_robi_modell.gd")
const B = preload("res://scripts/roboter_robi_bewegung.gd")
# [Name, Dauer s, Soll-Tempo (vor, drehen, seitwärts), Weg mindestens (m, in dieser Richtung), Stoss N·s (vor, seitwärts), regeln]
const LAEUFE := [["steht", 20.0, Vector3.ZERO, 0.0, Vector2.ZERO, true], ["geht vor", 20.0, Vector3(0.4, 0, 0), 5.0, Vector2.ZERO, true],
		["geht zurück", 16.0, Vector3(-0.3, 0, 0), 2.5, Vector2.ZERO, true], ["geht nach rechts", 16.0, Vector3(0, 0, 0.25), 2.0, Vector2.ZERO, true],
		["geht nach links", 16.0, Vector3(0, 0, -0.25), 2.0, Vector2.ZERO, true], ["dreht an Ort", 12.0, Vector3(0, 0.5, 0), 0.0, Vector2.ZERO, true],
		["leichter Stoss", 10.0, Vector3.ZERO, 0.0, Vector2(20, 0), true], ["ohne Regelung", 6.0, Vector3.ZERO, 0.0, Vector2(5, 0), false]]
var m
var b
var nr := -1
var t := 0.0
var errs := []


func _initialize() -> void:
	Engine.physics_ticks_per_second = 120
	Engine.max_physics_steps_per_frame = 1
	PhysicsServer3D.space_set_param(root.get_world_3d().space, PhysicsServer3D.SPACE_PARAM_SOLVER_ITERATIONS, M.LOESER)
	var sb := StaticBody3D.new()
	sb.collision_layer = M.LAYER_GELAENDE
	var cs := CollisionShape3D.new()
	var bx := BoxShape3D.new()
	bx.size = Vector3(100, 1, 100)
	cs.shape = bx
	cs.position.y = -0.5
	sb.add_child(cs)
	root.add_child(sb)
	m = M.new()
	root.add_child(m)


func check(name: String, ok: bool, detail := "") -> void:
	print(("  ok   " if ok else "  FEHLER ") + name + "  (" + detail + ")")
	if not ok:
		errs.append(name + " (" + detail + ")")


func _neu() -> void:
	nr += 1
	t = 0.0
	if nr >= LAEUFE.size():
		print("RoboterRobi-Test OK" if errs.is_empty() else "SCRIPT ERROR: RoboterRobi-Test: " + "; ".join(errs))
		quit(0 if errs.is_empty() else 1)
		return
	m.space_rid = root.get_world_3d().space
	m.build(Transform3D())
	b = B.new(m)
	b.stell_auf()
	if nr == 0:
		check("26 Antriebe", m.fk_order.size() == 26 and m.actuator_count() == 26, str(m.fk_order.size()))
		var oben: float = (m.frame_of(m.kopf_bi) * Vector3(0, 0.185, 0)).y
		check("rund 1.8 m gross", absf(oben - 1.8) < 0.05, "%.2f m, %.0f kg" % [oben, m.total_mass])


func _physics_process(dt: float) -> bool:
	if nr < 0:
		_neu()
		return false
	if nr >= LAEUFE.size():
		return true
	var l: Array = LAEUFE[nr]
	var ende: float = l[1]
	t += dt
	b.gehen = l[2] != Vector3.ZERO and t > 1.0 and t < ende - 3.0
	b.soll_v = l[2] * clampf(t - 1.0, 0.0, 1.0) if b.gehen else Vector3.ZERO
	if t > 2.0 and t <= 2.1:
		m.bodies[m.rumpf]["rb"].apply_central_force(Vector3(l[4].x, 0, l[4].y) / 0.1)
	b.step(dt)
	if not l[5]:
		for s in [-1, 1]:
			m.bein[s]["tau"] = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
	m.step(dt)
	if t < ende and not b.umgefallen:
		return false
	var o: Vector3 = m.frame_of(m.becken).origin
	var weg: float = o.dot(Vector3(l[2].x, 0, l[2].z).normalized())
	var detail := "%.1f s, Weg %.2f m, %d Schritte" % [t, weg, b.schritte]
	if l[5]:
		check(l[0], not b.umgefallen and weg >= float(l[3]) and b.phase == "stand", detail)
	else:
		check("Gegenprobe: ohne Regelung fällt er um", b.umgefallen, detail)
	_neu()
	return false
