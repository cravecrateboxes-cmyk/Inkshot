extends Node3D
## Headless movement tests. Run:
##   godot --headless --path game res://scenes/test/movement_tests.tscn
## Prints PASS/FAIL per move and exits with code 1 on any failure.

const PLAYER := preload("res://scenes/player.tscn")

var results: Array[String] = []
var failed := false


func _ready() -> void:
	await _run()
	for r in results:
		print(r)
	print("MOVEMENT TESTS: ", "FAILED" if failed else "ALL PASS")
	get_tree().quit(1 if failed else 0)


func _box(pos: Vector3, size: Vector3, rot := Vector3.ZERO) -> StaticBody3D:
	var b := StaticBody3D.new()
	var cs := CollisionShape3D.new()
	var sh := BoxShape3D.new()
	sh.size = size
	cs.shape = sh
	b.add_child(cs)
	b.position = pos
	b.rotation_degrees = rot
	add_child(b)
	return b


func _check(name: String, ok: bool, info: String) -> void:
	results.append(("PASS " if ok else "FAIL ") + name + "  (" + info + ")")
	if not ok:
		failed = true


func _spawn(pos: Vector3, yaw_deg := 0.0) -> CharacterBody3D:
	var p: CharacterBody3D = PLAYER.instantiate()
	p.sim_input = true
	p.sim_sprint = true      # the owner's tuned run is Inkbolt's sprint (Shift); stamina is refilled between moves
	p.stamina_secs = 999.0; p.stamina = 999.0
	add_child(p)
	p.global_position = pos
	p.rotation_degrees.y = yaw_deg
	return p


func _frames(n: int) -> void:
	for i in n:
		await get_tree().physics_frame


func _run() -> void:
	_box(Vector3(0, -0.5, 0), Vector3(400, 1, 400))
	await _frames(2)

	# 1. Run reaches run speed.
	var p := _spawn(Vector3(0, 0.1, 0))
	p.sim_move = Vector2(0, 1)
	await _frames(60)
	_check("run", abs(p.h_speed() - p.run_speed) < 0.6, "speed %.1f" % p.h_speed())

	# 2. Jump height about jump_v^2 / 2g.
	var y0 := p.global_position.y
	var peak := y0
	p.sim_jump = true
	for i in 50:
		await get_tree().physics_frame
		peak = max(peak, p.global_position.y)
	_check("jump", peak - y0 > 0.9 and peak - y0 < 1.6, "height %.2f" % (peak - y0))

	# 3. Double jump goes higher than one jump.
	await _frames(40)
	y0 = p.global_position.y
	peak = y0
	p.sim_jump = true
	await _frames(12)
	p.sim_jump = true
	for i in 70:
		await get_tree().physics_frame
		peak = max(peak, p.global_position.y)
	_check("double jump", peak - y0 > 1.9, "height %.2f" % (peak - y0))

	# 4. Slide gives a speed boost and keeps going.
	await _frames(40)
	p.sim_crouch = true
	await _frames(2)
	var s_slide: float = p.h_speed()
	var st: String = p.state
	await _frames(20)
	_check("slide", st == "slide" and s_slide > p.run_speed + 2.0 and p.h_speed() > p.run_speed, "state %s boost %.1f after %.1f" % [st, s_slide, p.h_speed()])

	# 5. Slide-hop keeps momentum in the air.
	p.sim_jump = true
	await _frames(3)
	_check("slide-hop", p.state == "air" and p.h_speed() > p.run_speed + 1.0, "air speed %.1f" % p.h_speed())
	p.sim_crouch = false
	p.queue_free()
	await _frames(2)

	# 6. Wall-run: wall on the right, player running along it in the air.
	_box(Vector3(30.6, 4, -20), Vector3(1, 8, 40))
	p = _spawn(Vector3(29.6, 2.5, 0))
	p.velocity = Vector3(0, 3, -10)
	p.sim_move = Vector2(0, 1)
	await _frames(6)
	var wr: bool = p.state == "wallrun"
	var z0 := p.global_position.z
	var ymin := p.global_position.y
	for i in 45:
		await get_tree().physics_frame
		ymin = min(ymin, p.global_position.y)
	var dist := z0 - p.global_position.z
	_check("wall-run", wr and dist > 8.0 and ymin > 1.0, "started %s, %.1f m along wall, lowest y %.1f" % [wr, dist, ymin])

	# 7. Wall-jump pushes away from the wall.
	p.sim_jump = true
	await _frames(10)
	_check("wall-jump", p.velocity.x < -3.0 and p.state == "air", "push x %.1f state %s" % [p.velocity.x, p.state])
	p.queue_free()
	await _frames(2)

	# 8. Mantle onto a 1.5 m ledge.
	_box(Vector3(-30, 0.75, -3), Vector3(4, 1.5, 4))
	p = _spawn(Vector3(-30, 0.1, 0))
	p.sim_move = Vector2(0, 1)
	p.sim_jump = true
	await _frames(70)
	_check("mantle", p.global_position.y > 1.4, "y %.2f" % p.global_position.y)
	p.queue_free()
	await _frames(2)

	# 9. Grapple pulls toward a target 25 m away and up.
	_box(Vector3(60, 15, -25), Vector3(3, 3, 3))
	p = _spawn(Vector3(60, 0.1, 0))
	p.get_node("Head").rotation.x = atan2(13.4, 23.5)
	await _frames(3)
	var d0: float = p.global_position.distance_to(Vector3(60, 15, -25))
	p.sim_grapple = true
	await _frames(40)
	var d1: float = p.global_position.distance_to(Vector3(60, 15, -25))
	_check("grapple", d1 < d0 - 10.0, "distance %.1f -> %.1f" % [d0, d1])
	p.queue_free()
