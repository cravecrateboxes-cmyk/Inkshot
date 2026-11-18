extends CharacterBody3D
## Inkshot player controller: run, slide, slide-hop, double jump, wall-run, mantle, grapple.
## All tuning lives in the exported values below.

signal state_changed(new_state: String)
signal health_changed(hp: float, max_hp: float)
signal downed
signal damaged(amount: float, from: Node)   ## after the damage filter; the HUD shows the hit direction

const VIEWMODEL := preload("res://scripts/weapons/viewmodel.gd")   # InkWeapons: the first-person arms + guns
const WEAPONS := preload("res://scripts/weapons/weapon_system.gd")

@export_group("Health")
@export var max_hp := 100.0
@export var regen_delay := 4.0
@export var regen_rate := 18.0

@export_group("Ground")
@export var run_speed := 8.5          ## top ground speed (sprint); thresholds for slide / air keep using it
@export var walk_speed := 6.0         ## player.js MOVE.walk
@export var sprint_speed := 8.5       ## player.js MOVE.sprint (8.4) rounded to the owner's tuned run speed
@export var stamina_secs := 4.0       ## player.js MOVE.stamina: seconds of sprint
@export var ground_accel := 70.0
@export var ground_friction := 9.0
@export var crouch_speed := 4.0

@export_group("Air")
@export var gravity := 22.0
@export var jump_velocity := 7.2
@export var double_jump_velocity := 7.0
@export var air_accel := 18.0
@export var air_speed_cap := 9.0      ## air strafing only adds speed up to this; existing momentum is kept
@export var coyote_time := 0.12
@export var jump_buffer := 0.12

@export_group("Slide")
@export var slide_min_speed := 6.0
@export var slide_boost := 4.0
@export var slide_boost_cooldown := 1.2
@export var slide_friction := 1.6
@export var slide_slope_accel := 1.0  ## multiplier on gravity along downhill slopes
@export var slide_end_speed := 4.5

@export_group("Wall-run")
@export var wallrun_min_speed := 6.0
@export var wallrun_speed := 12.0
@export var wallrun_max_time := 1.9
@export var wallrun_gravity := 3.0
@export var walljump_push := 7.5
@export var walljump_up := 7.0
@export var wallrun_tilt_deg := 11.0

@export_group("Mantle")
@export var mantle_reach := 1.7       ## highest ledge above feet that can be mantled
@export var mantle_time := 0.24

@export_group("Grapple")
@export var grapple_range := 45.0
@export var grapple_pull := 55.0
@export var grapple_max_speed := 28.0
@export var grapple_max_time := 1.6
@export var grapple_cooldown := 2.5

@export_group("Camera")
@export var mouse_sens := 0.0022
@export var base_fov := 67.673 ## vertical degrees: Inkbolt's 100 horizontal at 16:9 (recomputed for the window aspect)
@export var fov_speed_kick := 12.0

const STAND_HEIGHT := 1.8
const CROUCH_HEIGHT := 1.0
const EYE_STAND := 1.55   ## player.js MOVE.eye
const EYE_CROUCH := 0.85

var state := "ground"
var air_jumps := 1
var coyote := 0.0
var jump_buf := 0.0
var slide_cd := 0.0
var wall_normal := Vector3.ZERO
var wallrun_t := 0.0
var last_wall: Object = null
var wall_lock := 0.0
var mantle_from := Vector3.ZERO
var mantle_to := Vector3.ZERO
var mantle_t := 0.0
var grapple_point := Vector3.ZERO
var grapple_t := 0.0
var grapple_cd := 0.0
var spawn_point := Vector3.ZERO
var hp := 100.0
var since_hit := 99.0
var damage_filter := Callable()   ## optional (amount: float) -> float: shield / armour (scripts/loot/loot_manager.gd)
var vm: Node3D
var weapons: Node
var look_delta := Vector2.ZERO
var _fov_base := 72.0
var piloting := false            ## inside BOLT: heavy, no parkour, armoured
# player.js / game.js feel: sprint + stamina, head bob, landing dip + kick, camera roll, trauma shake, death tip
var sprinting := false
var stamina := 4.0
var stamina_max := 4.0
var stamina_rest := 0.0
var bob_t := 0.0
var bob := 0.0
var dip := 0.0
var land_kick := 0.0
var fall_start_y := 0.0
var cam_roll := 0.0
var trauma := 0.0                ## game.js G.trauma (0..1), shake = trauma^2
var shake := 0.0                 ## game.js G.shake (degrees of random jitter)
var shake_on := true             ## settings.shake
var head_bob_on := true          ## settings.headBob
var alive := true
var dead_t := 0.0
var protect := 0.0               ## seconds of spawn protection (game.js respawn: 2 s)
var killer := ""
var cam_offset := Vector2.ZERO   ## pitch / yaw added on top of recoil by scripts/weapons/weapon_system.gd
var _t_all := 0.0
var _step_i := 0
var _was_floor := true
var _fov_ready := false
signal died(killer: String)
signal footstep(sprint: bool)
## Starting loadout for the test course (Inkbolt ids). Level sets the slot count (3 from LV 10).
@export var start_weapons: Array[String] = ["rivet", "scrapper", "pip", "frag", "dagger"]
@export var player_level := 10

## Input can be driven by code (tests, replays); when sim_input is true, real input is ignored.
var sim_input := false
var auto_respawn := true         ## old levels / tests: respawn at once; the Farmlands level runs Inkbolt's 3 s death sequence
var sim_move := Vector2.ZERO
var sim_jump := false
var sim_crouch := false
var sim_sprint := false
var sim_grapple := false

@onready var head: Node3D = $Head
@onready var cam: Camera3D = $Head/Camera
@onready var shape: CollisionShape3D = $Shape
@onready var rope: MeshInstance3D = $Rope


func _ready() -> void:
	add_to_group("player")
	spawn_point = global_position
	hp = max_hp
	vm = VIEWMODEL.new()
	_setup_viewmodel_view()
	weapons = WEAPONS.new()
	add_child(weapons)
	weapons.sim_input = sim_input
	weapons.setup(self, cam, vm, start_weapons, player_level)
	floor_snap_length = 0.35
	floor_max_angle = deg_to_rad(50)
	if not sim_input:
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


## The arms and gun render in their own overlay viewport with their own lens and scene (Inkbolt render.js R.vmScene /
## R.vmCam: 58 deg vertical, near 0.01, far 10, camera at the origin), so they never stretch at wide FOV and never
## clip into walls. The viewmodel node (scripts/weapons/weapons.gd, Inkbolt's W.vmRoot) is a child of that camera.
var vm_cam: Camera3D

func _setup_viewmodel_view() -> void:
	var layer := CanvasLayer.new()
	layer.layer = -1
	add_child(layer)
	var box := SubViewportContainer.new()
	box.stretch = true
	box.set_anchors_preset(Control.PRESET_FULL_RECT)
	box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	layer.add_child(box)
	var sv := SubViewport.new()
	sv.own_world_3d = true
	box.add_child(sv)
	vm_cam = Camera3D.new()
	sv.add_child(vm_cam)
	vm_cam.current = true
	InkLook.setup_viewmodel_view(sv, vm_cam)
	vm_cam.add_child(vm)
	# the look's grade and bloom (post.js) on both views
	if DisplayServer.get_name() != "headless":   # no rendering device in headless test runs
		if InkLook.post_of(cam) == null:
			InkLook.install_post(cam)
		InkLook.install_post(vm_cam, "high", true)


func _unhandled_input(e: InputEvent) -> void:
	if sim_input:
		return
	if e is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		look_delta += e.relative
		var sens: float = mouse_sens * (cam.get_meta("fov_mul", 1.0) as float)   # Inkbolt: sens * R.fovMul
		rotate_y(-e.relative.x * sens)
		head.rotation.x = clamp(head.rotation.x - e.relative.y * sens, -1.5, 1.5)
		return
	if e is InputEventMouseButton and e.pressed and Input.mouse_mode != Input.MOUSE_MODE_CAPTURED:
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	elif e.is_action_pressed("pause"):
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE


func _move_input() -> Vector2:
	if sim_input:
		return sim_move
	return Input.get_vector("move_left", "move_right", "move_back", "move_fwd")


func _jump_pressed() -> bool:
	if sim_input:
		var j := sim_jump
		sim_jump = false
		return j
	return Input.is_action_just_pressed("jump")


func _crouch_held() -> bool:
	return sim_crouch if sim_input else Input.is_action_pressed("crouch")


func _grapple_pressed() -> bool:
	if sim_input:
		var g := sim_grapple
		sim_grapple = false
		return g
	return Input.is_action_just_pressed("grapple")


func _set_state(s: String) -> void:
	if s != state:
		state = s
		state_changed.emit(s)


func wish_dir() -> Vector3:
	var m := _move_input()
	var d := (transform.basis * Vector3(m.x, 0, -m.y))
	d.y = 0
	return d.normalized() if d.length() > 0.01 else Vector3.ZERO


func h_speed() -> float:
	return Vector2(velocity.x, velocity.z).length()


func _physics_process(dt: float) -> void:
	if not alive:
		velocity.x = 0.0; velocity.z = 0.0
		velocity.y -= gravity * dt
		move_and_slide()
		_camera(dt)
		return
	_stamina(dt)
	slide_cd = max(0.0, slide_cd - dt)
	grapple_cd = max(0.0, grapple_cd - dt)
	wall_lock = max(0.0, wall_lock - dt)
	jump_buf = max(0.0, jump_buf - dt)
	if _jump_pressed():
		jump_buf = jump_buffer
	if _grapple_pressed():
		_try_grapple()

	var y_before := global_position.y
	if _was_floor:
		fall_start_y = y_before
	else:
		fall_start_y = maxf(fall_start_y, y_before)
	match state:
		"mantle":
			_do_mantle(dt)
			_camera(dt)
			return
		"grapple":
			_do_grapple(dt)
		"wallrun":
			_do_wallrun(dt)
		"slide":
			_do_slide(dt)
		_:
			_do_ground_air(dt)

	move_and_slide()
	_post_move(dt)
	_feel(dt)
	_camera(dt)
	if global_position.y < -30:
		respawn()


func _do_ground_air(dt: float) -> void:
	var wish := wish_dir()
	if is_on_floor():
		coyote = coyote_time
		air_jumps = 1
		last_wall = null
		var aim_k := 0.7 if aiming() else 1.0
		var target := wish * (6.5 if piloting else (crouch_speed if _crouch_held() else (sprint_speed if sprinting else walk_speed)) * aim_k)
		var hv := Vector3(velocity.x, 0, velocity.z)
		# Friction only above target speed from momentum, so landing from a slide-hop keeps flow briefly.
		if wish == Vector3.ZERO:
			hv = hv.move_toward(Vector3.ZERO, ground_friction * run_speed * dt)
		elif hv.length() > run_speed + 0.5:
			hv = hv.move_toward(target, ground_friction * 0.5 * dt * hv.length())
		else:
			hv = hv.move_toward(target, ground_accel * dt)
		velocity.x = hv.x
		velocity.z = hv.z
		_set_state("ground")
		if _crouch_held() and h_speed() >= slide_min_speed and not piloting:
			_start_slide()
			return
	else:
		coyote = max(0.0, coyote - dt)
		velocity.y -= gravity * dt
		# Quake-style air control: add speed along wish only while under the cap, never remove momentum.
		if wish != Vector3.ZERO:
			var cur := Vector3(velocity.x, 0, velocity.z).dot(wish)
			var add: float = clamp(air_speed_cap - cur, 0.0, air_accel * dt)
			velocity.x += wish.x * add
			velocity.z += wish.z * add
		_set_state("air")
		_try_start_wallrun()
		if state == "wallrun":
			return
	if jump_buf > 0.0:
		if coyote > 0.0:
			_jump(jump_velocity)
			coyote = 0.0
		elif air_jumps > 0 and not piloting and not _try_mantle():
			air_jumps -= 1
			# Double jump redirects toward input so it can turn corners.
			var wish2 := wish_dir()
			if wish2 != Vector3.ZERO:
				var hs: float = max(h_speed(), run_speed * 0.8)
				velocity.x = wish2.x * hs
				velocity.z = wish2.z * hs
			_jump(double_jump_velocity)
	elif not is_on_floor() and _move_input().y > 0.5 and velocity.y < 2.0:
		_try_mantle()


func _jump(v: float) -> void:
	velocity.y = v
	Sfx.play("step", {"gain": 1.4})
	jump_buf = 0.0
	_set_state("air")


func _start_slide() -> void:
	if slide_cd <= 0.0:
		var dir := Vector3(velocity.x, 0, velocity.z).normalized()
		velocity += dir * slide_boost
		slide_cd = slide_boost_cooldown
	_set_crouch(true)
	_set_state("slide")
	sprinting = false
	Sfx.play("shove", {"pitch": 0.65, "gain": 1.2})
	add_trauma(0.12)


func _do_slide(dt: float) -> void:
	if not is_on_floor():
		_set_crouch(false)
		_set_state("air")
		_do_ground_air(dt)
		return
	var n := get_floor_normal()
	var hv := Vector3(velocity.x, 0, velocity.z)
	hv = hv.move_toward(Vector3.ZERO, slide_friction * dt)
	# Downhill pull.
	var downhill := Vector3(n.x, 0, n.z)
	hv += downhill * gravity * slide_slope_accel * dt
	velocity.x = hv.x
	velocity.z = hv.z
	velocity.y = -1.0
	if jump_buf > 0.0:
		# Slide-hop keeps all momentum.
		_set_crouch(false)
		_jump(jump_velocity * 0.92)
		return
	if not _crouch_held() or hv.length() < slide_end_speed:
		_set_crouch(false)
		_set_state("ground")


func _set_crouch(on: bool) -> void:
	var cap := shape.shape as CapsuleShape3D
	var h := CROUCH_HEIGHT if on else STAND_HEIGHT
	if not on and cap.height < STAND_HEIGHT:
		# Only stand up if there is room.
		var q := PhysicsShapeQueryParameters3D.new()
		var test := CapsuleShape3D.new()
		test.radius = cap.radius
		test.height = STAND_HEIGHT
		q.shape = test
		q.transform = Transform3D(Basis(), global_position + Vector3(0, STAND_HEIGHT * 0.5 + 0.05, 0))
		q.exclude = [get_rid()]
		if not get_world_3d().direct_space_state.intersect_shape(q, 1).is_empty():
			return
	cap.height = h
	shape.position.y = h * 0.5


func _wall_probe() -> Dictionary:
	# Cast left and right of the player for a near-vertical wall.
	var space := get_world_3d().direct_space_state
	var origin := global_position + Vector3(0, 1.0, 0)
	for side in [-1.0, 1.0]:
		var dir: Vector3 = transform.basis.x * side
		var q := PhysicsRayQueryParameters3D.create(origin, origin + dir * 0.9)
		q.exclude = [get_rid()]
		var hit := space.intersect_ray(q)
		if not hit.is_empty() and abs(hit.normal.y) < 0.3:
			return hit
	return {}


func _try_start_wallrun() -> void:
	if piloting:
		return
	if wall_lock > 0.0 or h_speed() < wallrun_min_speed or _move_input().y < 0.3:
		return
	var hit := _wall_probe()
	if hit.is_empty() or hit.collider == last_wall:
		return
	wall_normal = hit.normal
	last_wall = hit.collider
	wallrun_t = 0.0
	air_jumps = 1
	var along := Vector3(velocity.x, 0, velocity.z).slide(wall_normal).normalized()
	velocity = along * max(h_speed(), wallrun_speed)
	velocity.y = max(velocity.y, 1.5) if velocity.y > 0 else 0.5
	_set_state("wallrun")


func _do_wallrun(dt: float) -> void:
	wallrun_t += dt
	var hit := _wall_probe()
	if hit.is_empty() or wallrun_t > wallrun_max_time or _move_input().y < 0.1 or is_on_floor():
		_end_wallrun()
		return
	wall_normal = hit.normal
	var along := Vector3(velocity.x, 0, velocity.z).slide(wall_normal)
	var spd: float = max(along.length(), wallrun_speed)
	along = along.normalized() * spd
	# Gentle stick, gentle fall that grows near the end of the run.
	var fall := wallrun_gravity * (1.0 + 2.0 * wallrun_t / wallrun_max_time)
	velocity = Vector3(along.x, velocity.y - fall * dt, along.z) - wall_normal * 0.5
	if jump_buf > 0.0:
		velocity += wall_normal * walljump_push
		velocity.y = walljump_up
		jump_buf = 0.0
		_end_wallrun()


func _end_wallrun() -> void:
	wall_lock = 0.25
	_set_state("air")


func _try_mantle() -> bool:
	if piloting:
		return false
	var space := get_world_3d().direct_space_state
	var fwd := -transform.basis.z
	fwd.y = 0
	fwd = fwd.normalized()
	# Must be facing a wall at chest height.
	var chest := global_position + Vector3(0, 1.0, 0)
	var q := PhysicsRayQueryParameters3D.create(chest, chest + fwd * 0.8)
	q.exclude = [get_rid()]
	var wall := space.intersect_ray(q)
	if wall.is_empty() or abs(wall.normal.y) > 0.3:
		return false
	# Find the ledge top just past the wall.
	var top_probe: Vector3 = wall.position + fwd * 0.45 + Vector3(0, mantle_reach + 0.4, 0)
	var q2 := PhysicsRayQueryParameters3D.create(top_probe, top_probe + Vector3.DOWN * (mantle_reach + 0.4))
	q2.exclude = [get_rid()]
	var top := space.intersect_ray(q2)
	if top.is_empty() or top.normal.y < 0.7:
		return false
	var rise: float = top.position.y - global_position.y
	if rise < 0.4 or rise > mantle_reach:
		return false
	mantle_from = global_position
	mantle_to = top.position + Vector3(0, 0.05, 0)
	mantle_t = 0.0
	jump_buf = 0.0
	_set_state("mantle")
	return true


func _do_mantle(dt: float) -> void:
	mantle_t += dt / mantle_time
	var t: float = clamp(mantle_t, 0.0, 1.0)
	# Up first, then over.
	var up_t: float = clamp(t * 1.6, 0.0, 1.0)
	var fwd_t: float = clamp((t - 0.35) / 0.65, 0.0, 1.0)
	global_position = Vector3(
		lerp(mantle_from.x, mantle_to.x, fwd_t),
		lerp(mantle_from.y, mantle_to.y, up_t),
		lerp(mantle_from.z, mantle_to.z, fwd_t))
	if mantle_t >= 1.0:
		var fwd := -transform.basis.z
		velocity = Vector3(fwd.x, 0, fwd.z).normalized() * run_speed * 0.8
		_set_state("ground")


func _try_grapple() -> void:
	if state == "grapple":
		_end_grapple()
		return
	if grapple_cd > 0.0 or piloting:
		return
	var from := cam.global_position
	var to := from - cam.global_transform.basis.z * grapple_range
	var q := PhysicsRayQueryParameters3D.create(from, to)
	q.exclude = [get_rid()]
	var hit := get_world_3d().direct_space_state.intersect_ray(q)
	if hit.is_empty():
		return
	grapple_point = hit.position
	grapple_t = 0.0
	air_jumps = 1
	if is_on_floor():
		velocity.y = 4.0
	_set_state("grapple")


func _do_grapple(dt: float) -> void:
	grapple_t += dt
	var to_p := grapple_point - (global_position + Vector3(0, 1.0, 0))
	if to_p.length() < 2.0 or grapple_t > grapple_max_time:
		_end_grapple()
		return
	velocity += to_p.normalized() * grapple_pull * dt
	velocity.y -= gravity * 0.35 * dt
	# Steer a little with input.
	velocity += wish_dir() * air_accel * 0.5 * dt
	if velocity.length() > grapple_max_speed:
		velocity = velocity.normalized() * grapple_max_speed
	if jump_buf > 0.0:
		velocity.y = max(velocity.y, jump_velocity)
		jump_buf = 0.0
		_end_grapple()


func _end_grapple() -> void:
	grapple_cd = grapple_cooldown
	_set_state("air")


func _post_move(_dt: float) -> void:
	if state == "air" and is_on_floor():
		_set_state("ground")
		# Landing while holding crouch at speed chains straight into a slide.
		if _crouch_held() and h_speed() >= slide_min_speed:
			_start_slide()


func _camera(dt: float) -> void:
	var tilt := 0.0
	if state == "wallrun":
		var side := transform.basis.x.dot(wall_normal)
		tilt = -sign(side) * deg_to_rad(wallrun_tilt_deg)
	# game.js: the roll leans into slides and slightly into strafes; wall-runs tilt toward the wall
	var right_v := velocity.dot(global_transform.basis.x)
	cam_roll += (((-0.07 if state == "slide" else 0.0) - right_v * 0.0035) - cam_roll) * minf(1.0, dt * 8.0)
	_t_all += dt
	shake = maxf(0.0, shake - dt / 0.25 * maxf(shake, 0.3))
	trauma = maxf(0.0, trauma - dt * 1.6)
	var tr := trauma * trauma if shake_on else 0.0
	var sh := deg_to_rad(shake) if shake_on else 0.0
	var tt := _t_all * 31.0
	var nx := sin(tt * 1.3) * cos(tt * 0.7)
	var ny := sin(tt * 1.1 + 2.0) * cos(tt * 0.9)
	var nr := sin(tt * 0.8 + 4.0)
	var tip := minf(1.0, dead_t / 0.5) if not alive else 0.0
	cam_offset = Vector2((randf() - 0.5) * sh * 2.0 + ny * tr * 0.05 - tip * 0.2 - land_kick * 0.025,
		(randf() - 0.5) * sh * 2.0 + nx * tr * 0.05)
	cam.rotation.z = lerp_angle(cam.rotation.z, tilt, 10.0 * dt) if tilt != 0.0 else cam_roll
	cam.rotation.z += tip * 0.5 + nr * tr * 0.06
	var eye := EYE_CROUCH if state == "slide" else (3.6 if piloting else (1.0 if (_crouch_held() and is_on_floor()) else EYE_STAND))
	head.position.y = lerp(head.position.y, eye, 14.0 * dt)
	cam.position.y = -dip + (bob if (head_bob_on and state != "slide") else 0.0) - tip * 1.1
	var kick: float = clamp((velocity.length() - sprint_speed - 1.5) / 12.0, 0.0, 1.0) * fov_speed_kick
	# Inkbolt: 100 degrees HORIZONTAL; the aim zoom and the sprint / slide widen come from the weapons (fov_mul)
	var vp := get_viewport()
	if vp != null:
		var sz := vp.get_visible_rect().size
		base_fov = rad_to_deg(2.0 * atan(tan(deg_to_rad(50.0)) / maxf(0.5, sz.x / maxf(1.0, sz.y))))
	var zoom: float = cam.get_meta("ads_zoom", 1.0)
	if not _fov_ready:
		_fov_base = base_fov; _fov_ready = true
	_fov_base = lerp(_fov_base, base_fov + kick, 12.0 * dt)
	cam.fov = _fov_base * zoom
	look_delta = Vector2.ZERO
	since_hit += dt
	protect = maxf(0.0, protect - dt)
	if not alive:
		dead_t += dt
	if since_hit > regen_delay and hp < max_hp and hp > 0.0:
		hp = min(max_hp, hp + regen_rate * dt)
		health_changed.emit(hp, max_hp)
	# Grapple rope.
	rope.visible = state == "grapple"
	if rope.visible:
		var a := cam.global_position + cam.global_transform.basis * Vector3(0.25, -0.25, -0.4)
		var mid := (a + grapple_point) * 0.5
		rope.global_position = mid
		var len := a.distance_to(grapple_point)
		rope.look_at(grapple_point, Vector3.UP if abs((grapple_point - a).normalized().y) < 0.99 else Vector3.RIGHT)
		rope.scale = Vector3(1, 1, len)


## game.js G.addTrauma
func add_trauma(t: float) -> void:
	trauma = minf(1.0, trauma + t)


func aiming() -> bool:
	if weapons == null:
		return false
	var w: Variant = weapons.get("ws")
	return w is Dictionary and float((w as Dictionary).get("aim", 0.0)) > 0.5


func _sprint_held() -> bool:
	return sim_sprint if sim_input else Input.is_action_pressed("sprint")


## player.js: stamina / sprint (sprint only forward, never while aiming or swinging)
func _stamina(dt: float) -> void:
	stamina_max = stamina_secs
	var mv := _move_input()
	var melee := false
	if weapons != null and weapons.get("ws") is Dictionary:
		melee = InkWeapons.truthy((weapons.ws as Dictionary).get("melee", null))
	var want := _sprint_held() and mv.y > 0.2 and not aiming() and not melee and state in ["ground", "air"] and not piloting
	if want and stamina > 0.0:
		sprinting = true; stamina = maxf(0.0, stamina - dt); stamina_rest = 0.0
	else:
		sprinting = false; stamina_rest += dt
		if stamina_rest >= 1.0:
			stamina = minf(stamina_max, stamina + stamina_max / 2.0 * dt)


## player.js: landing dip + kick, head bob and footsteps
func _feel(dt: float) -> void:
	var on := is_on_floor()
	if on and not _was_floor:
		var fell := maxf(0.0, fall_start_y - global_position.y)
		dip = minf(0.12, fell * 0.04 + 0.02)
		land_kick = minf(1.0, 0.25 + fell * 0.4)
		Sfx.play("land", {"gain": minf(1.0, 0.4 + fell * 0.3)})
	_was_floor = on
	dip = maxf(0.0, dip - dt * (0.12 / 0.2))
	var hs := h_speed()
	if on and hs > 1.0 and state != "slide":
		bob_t += dt * hs * 1.15
		bob = sin(bob_t * 2.0) * (0.020 if sprinting else 0.012)
		var k := int(floor(bob_t / PI))
		if k != _step_i:
			_step_i = k
			Sfx.play("step", {"gain": 1.2 if sprinting else 0.9, "pitch": 0.9 + randf() * 0.2})
			footstep.emit(sprinting)
	else:
		bob *= maxf(0.0, 1.0 - dt * 10.0)
	land_kick = maxf(0.0, land_kick - dt * 3.5)


func take_damage(amount: float, _from: Node = null) -> void:
	if hp <= 0.0 or not alive or protect > 0.0:
		return
	if piloting:
		amount *= 0.25
	if damage_filter.is_valid():
		amount = damage_filter.call(amount)
	damaged.emit(amount, _from)
	hp -= amount
	since_hit = 0.0
	health_changed.emit(hp, max_hp)
	shake = maxf(shake, 0.5)
	add_trauma(minf(0.5, 0.12 + amount * 0.012))
	if hp <= 0.0:
		hp = 0.0
		if auto_respawn:
			downed.emit()
			respawn()
		else:
			alive = false; dead_t = 0.0
			killer = str(_from.get_meta("killer_name", "")) if _from != null and _from.has_meta("killer_name") else killer
			downed.emit()
			died.emit(killer)


func respawn() -> void:
	alive = true; dead_t = 0.0; protect = 2.0
	trauma = 0.0; shake = 0.0; dip = 0.0; land_kick = 0.0
	hp = max_hp
	health_changed.emit(hp, max_hp)
	global_position = spawn_point
	velocity = Vector3.ZERO
	_set_crouch(false)
	_set_state("ground")
