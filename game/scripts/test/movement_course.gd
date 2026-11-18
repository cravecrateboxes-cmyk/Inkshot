extends Node3D
## Movement checkpoint: a grey test course that exercises every move.
## Built in code so it can be tuned fast; real areas will be hand-built scenes.

const PLAYER := preload("res://scenes/player.tscn")
const ENEMY := preload("res://scripts/enemies/enemy.gd")
const CAMP := Vector3(45, 0, 20)

var player: CharacterBody3D
var hud: Label
var timer_label: Label
var run_time := 0.0
var timing := false
var best := INF
var mat_floor: StandardMaterial3D
var mat_block: StandardMaterial3D
var mat_wall: StandardMaterial3D
var mat_grip: StandardMaterial3D
var mat_goal: StandardMaterial3D


func _ready() -> void:
	_env()
	_mats()
	_build()
	player = PLAYER.instantiate()
	add_child(player)
	player.global_position = Vector3(0, 1.0, 0)
	player.spawn_point = player.global_position
	_hud()
	_bake_nav()
	_spawn_camp()
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--shot="):
			_shot(a.substr(7))


func _shot(path: String) -> void:
	player.sim_input = true
	player.global_position = CAMP + Vector3(-18, 0.1, 6)
	player.look_at(CAMP + Vector3(0, 0.1, 0))
	player.rotation.x = 0
	for e in get_tree().get_nodes_in_group("enemies"):
		e.sim = true
	for i in 40:
		await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png(path)
	get_tree().quit()


func _env() -> void:
	var we := WorldEnvironment.new()
	var env := Environment.new()
	var sky := Sky.new()
	var sm := ProceduralSkyMaterial.new()
	sm.sky_top_color = Color(0.36, 0.62, 0.92)
	sm.sky_horizon_color = Color(0.78, 0.87, 0.95)
	sm.ground_horizon_color = Color(0.7, 0.75, 0.72)
	sm.ground_bottom_color = Color(0.35, 0.4, 0.35)
	sky.sky_material = sm
	env.background_mode = Environment.BG_SKY
	env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_energy = 0.45
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.fog_enabled = true
	env.fog_light_color = Color(0.78, 0.86, 0.94)
	env.fog_density = 0.0025
	we.environment = env
	add_child(we)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-50, -35, 0)
	sun.light_energy = 1.1
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 150.0
	add_child(sun)


func _mk(c: Color) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = c
	m.roughness = 0.9
	m.uv1_triplanar = true
	m.uv1_scale = Vector3(0.25, 0.25, 0.25)
	return m


func _mats() -> void:
	mat_floor = _mk(Color(0.55, 0.6, 0.55))
	mat_block = _mk(Color(0.72, 0.72, 0.74))
	mat_wall = _mk(Color(0.42, 0.55, 0.75))   # blue = wall-runnable
	mat_grip = _mk(Color(0.95, 0.55, 0.15))   # orange = grapple target
	mat_goal = _mk(Color(0.95, 0.85, 0.2))
	# A grid texture so speed and distance read clearly.
	var img := Image.create(64, 64, false, Image.FORMAT_RGB8)
	img.fill(Color(1, 1, 1))
	for i in 64:
		for j in [0, 32]:
			img.set_pixel(i, j, Color(0.86, 0.86, 0.86))
			img.set_pixel(j, i, Color(0.86, 0.86, 0.86))
	var tex := ImageTexture.create_from_image(img)
	for m in [mat_floor, mat_block, mat_wall, mat_grip]:
		m.albedo_texture = tex


func box(pos: Vector3, size: Vector3, mat: Material, rot_deg := Vector3.ZERO) -> StaticBody3D:
	var b := StaticBody3D.new()
	var mi := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = size
	mi.mesh = bm
	mi.material_override = mat
	var cs := CollisionShape3D.new()
	var sh := BoxShape3D.new()
	sh.size = size
	cs.shape = sh
	b.add_child(mi)
	b.add_child(cs)
	b.position = pos
	b.rotation_degrees = rot_deg
	add_child(b)
	return b


func label3d(pos: Vector3, text: String) -> void:
	var l := Label3D.new()
	l.text = text
	l.font_size = 64
	l.pixel_size = 0.02
	l.outline_size = 18
	l.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	l.position = pos
	add_child(l)


func _build() -> void:
	# Big open ground so it never feels boxed in.
	box(Vector3(0, -0.5, -150), Vector3(600, 1, 600), mat_floor)

	# 1. Start pad and mantle steps (1.0, 1.4, 1.7 m).
	label3d(Vector3(0, 4, -6), "MANTLE: run into a ledge + hold W")
	box(Vector3(-4, 0.5, -10), Vector3(3, 1.0, 3), mat_block)
	box(Vector3(0, 0.7, -10), Vector3(3, 1.4, 3), mat_block)
	box(Vector3(4, 0.85, -10), Vector3(3, 1.7, 3), mat_block)

	# 2. Slide ramp: long downhill slope into a flat run-out.
	label3d(Vector3(-30, 14, -20), "SLIDE: sprint + crouch downhill")
	box(Vector3(-30, 6, -20), Vector3(10, 12, 10), mat_block)
	box(Vector3(-30, 6.2, -42), Vector3(10, 0.6, 36), mat_block, Vector3(-18, 0, 0))
	# Steps up the back of the slide tower.
	for i in 12:
		var top := (i + 1) * 1.0
		box(Vector3(-30, top * 0.5, -15.6 + (12 - i) * 1.2), Vector3(6, top, 1.2), mat_block)

	# 3. Wall-run canyon over a pit: two parallel walls, no floor between.
	label3d(Vector3(25, 9, -20), "WALL-RUN: jump at a blue wall, hold W")
	box(Vector3(19, 3, -45), Vector3(1, 10, 34), mat_wall)
	box(Vector3(31, 3, -60), Vector3(1, 10, 22), mat_wall)
	box(Vector3(25, 1.5, -24), Vector3(12, 3, 6), mat_block)   # launch platform
	box(Vector3(25, 1.5, -71), Vector3(12, 3, 8), mat_block)   # landing

	# 4. Wall-run zigzag: alternate walls for chained wall-jumps.
	label3d(Vector3(60, 10, -30), "CHAIN: wall-run, jump to the next wall")
	for i in 5:
		var x := 55.0 if i % 2 == 0 else 65.0
		box(Vector3(x, 4, -30 - i * 14), Vector3(1, 8, 12), mat_wall)

	# 5. Grapple tower with orange targets.
	label3d(Vector3(-60, 26, -60), "GRAPPLE: aim at orange, press Q")
	box(Vector3(-60, 10, -70), Vector3(8, 20, 8), mat_block)
	box(Vector3(-60, 21, -70), Vector3(3, 2, 3), mat_grip)
	box(Vector3(-35, 16, -95), Vector3(3, 2, 3), mat_grip)
	box(Vector3(-35, 7.5, -95), Vector3(4, 15, 4), mat_block)
	box(Vector3(-80, 12, -100), Vector3(3, 2, 3), mat_grip)
	box(Vector3(-80, 5.5, -100), Vector3(4, 11, 4), mat_block)

	# 6. Rooftop run: gaps that need double jump or slide-hop.
	label3d(Vector3(0, 16, -90), "ROOFTOPS: double jump + slide-hop gaps")
	var z := -100.0
	for i in 6:
		var h := 6.0 + i * 1.5
		box(Vector3(0, h * 0.5, z), Vector3(10, h, 12), mat_block)
		z -= 12.0 + 6.0 + i * 1.2

	# 7. Timed loop: start gate and goal.
	box(Vector3(0, 0.05, -3), Vector3(6, 0.1, 1), mat_goal)
	label3d(Vector3(0, 20, z + 24.0), "GOAL")
	var goal := Area3D.new()
	var gs := CollisionShape3D.new()
	var gb := BoxShape3D.new()
	gb.size = Vector3(10, 4, 10)
	gs.shape = gb
	goal.add_child(gs)
	goal.position = Vector3(0, 13.5 + 2.0, z + 24.0)
	goal.body_entered.connect(func(b): if b == player and timing: _finish())
	add_child(goal)
	var start := Area3D.new()
	var ss := CollisionShape3D.new()
	var sb := BoxShape3D.new()
	sb.size = Vector3(6, 3, 1)
	ss.shape = sb
	start.add_child(ss)
	start.position = Vector3(0, 1.5, -3)
	start.body_entered.connect(func(b): if b == player: timing = true; run_time = 0.0)
	add_child(start)

	# Distant landmarks so there is always a horizon.
	for i in 10:
		var a := TAU * i / 10.0
		var r := 260.0
		box(Vector3(cos(a) * r, 25, sin(a) * r - 150), Vector3(30, 50 + (i % 3) * 25, 30), mat_block)


func _bake_nav() -> void:
	var region := NavigationRegion3D.new()
	var nm := NavigationMesh.new()
	nm.geometry_parsed_geometry_type = NavigationMesh.PARSED_GEOMETRY_STATIC_COLLIDERS
	nm.geometry_collision_mask = 1
	nm.agent_radius = 0.6
	nm.agent_height = 1.8
	nm.agent_max_climb = 0.5
	nm.cell_size = 0.25
	nm.cell_height = 0.25
	nm.filter_baking_aabb = AABB(CAMP - Vector3(60, 5, 60), Vector3(120, 30, 120))
	region.navigation_mesh = nm
	add_child(region)
	var src := NavigationMeshSourceGeometryData3D.new()
	NavigationServer3D.parse_source_geometry_data(nm, src, self)
	NavigationServer3D.bake_from_source_geometry_data(nm, src)
	region.navigation_mesh = nm


## A small enemy camp to the right of the start: cover crates plus every Stage 2 enemy type.
func _spawn_camp() -> void:
	if not has_node("CampCover"):
		var cover := Node3D.new()
		cover.name = "CampCover"
		add_child(cover)
		label3d(CAMP + Vector3(0, 8, 0), "ENEMY CAMP: F6 respawns it")
		for o in [Vector3(-6, 0, 4), Vector3(5, 0, -3), Vector3(0, 0, 9), Vector3(-9, 0, -6), Vector3(10, 0, 8)]:
			var b := box(CAMP + o + Vector3(0, 0.75, 0), Vector3(3, 1.5, 1.2), mat_block)
			b.reparent(cover)
		var tower := box(CAMP + Vector3(14, 3, -10), Vector3(4, 6, 4), mat_block)
		tower.reparent(cover)
	for e in get_tree().get_nodes_in_group("enemies"):
		e.queue_free()
	var spots := [["soldier", Vector3(-4, 0, 6)], ["soldier", Vector3(6, 0, -5)], ["spotter", Vector3(14, 6.1, -10)],
		["gunner", Vector3(2, 0, 11)], ["gunner", Vector3(-10, 0, -8)], ["shieldbot", Vector3(0, 0, 0)], ["bruiser", Vector3(8, 0, 10)]]
	for sp in spots:
		var e := CharacterBody3D.new()
		e.set_script(ENEMY)
		e.type_id = sp[0]
		add_child(e)
		e.global_position = CAMP + sp[1]
		e.look_at(Vector3(0, e.global_position.y, 0), Vector3.UP)


func _finish() -> void:
	timing = false
	best = min(best, run_time)


func _hud() -> void:
	var cl := CanvasLayer.new()
	add_child(cl)
	var cross := Label.new()
	cross.text = "+"
	cross.add_theme_font_size_override("font_size", 28)
	cross.set_anchors_preset(Control.PRESET_CENTER)
	cross.position -= Vector2(8, 18)
	cl.add_child(cross)
	hud = Label.new()
	hud.position = Vector2(24, 20)
	hud.add_theme_font_size_override("font_size", 22)
	hud.add_theme_color_override("font_outline_color", Color.BLACK)
	hud.add_theme_constant_override("outline_size", 6)
	cl.add_child(hud)
	var help := Label.new()
	help.text = "WASD move  SPACE jump  CTRL/C slide  Q grapple  LMB fire  RMB aim  R reload  1-3 guns  G grenade  V melee  [ ] all guns  F5 restart  F6 camp  F8 feedback"
	help.set_anchors_preset(Control.PRESET_BOTTOM_LEFT)
	help.position = Vector2(24, -40)
	help.add_theme_font_size_override("font_size", 18)
	help.add_theme_color_override("font_outline_color", Color.BLACK)
	help.add_theme_constant_override("outline_size", 5)
	cl.add_child(help)


func _process(dt: float) -> void:
	if timing:
		run_time += dt
	if Input.is_action_just_pressed("respawn_camp"):
		_spawn_camp()
	if Input.is_action_just_pressed("restart"):
		player.respawn()
		timing = false
	var spd: float = player.h_speed()
	var w: Node = player.weapons
	var wd: Dictionary = w.def()
	hud.text = "HP %d\n%s  %d / %d\nSPEED %4.1f m/s\nSTATE %s\nGRAPPLE %s\nTIME %s   BEST %s" % [
		player.hp, String(wd.get("name", "")), w.mag(), w.reserve(),
		spd, player.state.to_upper(),
		"READY" if player.grapple_cd <= 0.0 else "%.1f" % player.grapple_cd,
		"%.2f" % run_time if timing else "--",
		"--" if best == INF else "%.2f" % best]
