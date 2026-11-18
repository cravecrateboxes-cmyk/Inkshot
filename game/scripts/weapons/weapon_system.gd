extends Node
## Guns, grenades and melee for the player. Weapon numbers come from Inkbolt's table (data/inkbolt/weapons.json).
## Hits are delivered to anything with take_hit(hit: Dictionary) via its hitbox Area3D (meta "target").

signal fired(id: String)
signal hit_landed(hit: Dictionary)
signal ammo_changed

const WORLD_MASK := 1          # static world
const HITBOX_MASK := 8         # enemy hitbox areas
const RANGE := 400.0
const PROJECTILE := preload("res://scripts/weapons/projectile.gd")

var player: CharacterBody3D
var cam: Camera3D
var vm: Node3D                 # viewmodel.gd
var defs := {}                 # id -> weapon def
var loadout: Array[String] = []
var slot_max := 2
var grenade_id := "frag"
var melee_id := "dagger"
var guns := {}                 # id -> {mag, reserve}
var cur := ""
var cool := 0.0                # time until next shot
var burst_left := 0
var burst_t := 0.0
var reloading := 0.0
var swap_t := 0.0
var melee_t := -1.0
var melee_hit_done := false
var grenades := 3
var aiming := false
var ads := 0.0
var recoil_pitch := 0.0
var sim_input := false         # tests drive fire()/reload() directly
var rng := RandomNumberGenerator.new()
## Run modifiers (upgrade cards, BOLT, skills later).
var dmg_mul := 1.0
var reload_mul := 1.0
var mag_mul := 1.0
var rof_mul := 1.0
var override_def := {}         ## while piloting BOLT: the mech cannon replaces the gun in hand


func _ready() -> void:
	var f := FileAccess.open("res://data/inkbolt/weapons.json", FileAccess.READ)
	var data: Dictionary = JSON.parse_string(f.get_as_text())
	defs = data["WEAPONS"]


func setup(p: CharacterBody3D, camera: Camera3D, viewmodel: Node3D, ids: Array, level := 1) -> void:
	player = p
	cam = camera
	vm = viewmodel
	slot_max = 3 if level >= 10 else 2
	loadout.clear()
	for id in ids:
		give(id)
	if not loadout.is_empty():
		switch_to(loadout[0])


func def(id := "") -> Dictionary:
	if id == "" and not override_def.is_empty():
		return override_def
	return defs.get(cur if id == "" else id, {})


func mag_size(d: Dictionary) -> int:
	return int(round(float(d.get("mag", 0)) * mag_mul))


func give(id: String) -> void:
	if not defs.has(id):
		return
	var d: Dictionary = defs[id]
	if not guns.has(id):
		guns[id] = {"mag": int(d.get("mag", 0)), "reserve": int(d.get("reserve", 0))}
	var c: String = d.cls
	if c == "melee":
		melee_id = id
	elif d.get("fire", "") == "throw":
		grenade_id = id
	elif not loadout.has(id):
		if loadout.size() < slot_max:
			loadout.append(id)
		elif cur != "":
			loadout[loadout.find(cur)] = id


func switch_to(id: String) -> void:
	if id == cur or not loadout.has(id):
		return
	cur = id
	reloading = 0.0
	burst_left = 0
	swap_t = 0.3
	if vm:
		vm.show_weapon(id)
	ammo_changed.emit()


func cycle(step: int) -> void:
	if loadout.size() < 2:
		return
	var i := (loadout.find(cur) + step + loadout.size()) % loadout.size()
	switch_to(loadout[i])


func _unhandled_input(e: InputEvent) -> void:
	if sim_input or Input.mouse_mode != Input.MOUSE_MODE_CAPTURED:
		return
	for i in 3:
		if e.is_action_pressed("weapon_%d" % (i + 1)) and i < loadout.size():
			switch_to(loadout[i])
	if e.is_action_pressed("weapon_next"):
		cycle(1)
	elif e.is_action_pressed("weapon_prev"):
		cycle(-1)
	elif e.is_action_pressed("reload"):
		reload()
	elif e.is_action_pressed("grenade"):
		throw_grenade()
	elif e.is_action_pressed("melee"):
		melee()
	elif e.is_action_pressed("debug_next_gun") or e.is_action_pressed("debug_prev_gun"):
		debug_swap(1 if e.is_action_pressed("debug_next_gun") else -1)


## Test helper: replace the gun in hand with the next one in Inkbolt's weapon order.
func debug_swap(step: int) -> void:
	var guns_only: Array = []
	for id in defs:
		var d: Dictionary = defs[id]
		if d.cls != "melee" and d.get("fire", "") != "throw":
			guns_only.append(id)
	var i := (guns_only.find(cur) + step + guns_only.size()) % guns_only.size()
	var nid: String = guns_only[i]
	while loadout.has(nid) and nid != cur:
		i = (i + step + guns_only.size()) % guns_only.size()
		nid = guns_only[i]
	if not guns.has(nid):
		var d: Dictionary = defs[nid]
		guns[nid] = {"mag": int(d.get("mag", 0)), "reserve": int(d.get("reserve", 0))}
	loadout[loadout.find(cur)] = nid
	cur = ""
	switch_to(nid)


func _physics_process(dt: float) -> void:
	cool = max(0.0, cool - dt)
	swap_t = max(0.0, swap_t - dt)
	if not sim_input:
		aiming = Input.is_action_pressed("aim") and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED
	var d := def()
	ads = move_toward(ads, 1.0 if aiming and reloading <= 0.0 else 0.0, dt / 0.2)
	if reloading > 0.0:
		reloading -= dt
		if reloading <= 0.0:
			_finish_reload()
	if melee_t >= 0.0:
		_tick_melee(dt)
	elif burst_left > 0:
		burst_t -= dt
		if burst_t <= 0.0:
			_shoot_one()
			burst_left -= 1
			burst_t = float(d.get("burstGap", 0.06))
	elif not sim_input and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		var held := Input.is_action_pressed("fire")
		var pressed := Input.is_action_just_pressed("fire")
		if (d.get("fire", "") == "auto" and held) or pressed:
			fire()
	# Recoil recovers back toward zero.
	if recoil_pitch > 0.0:
		var back: float = min(recoil_pitch, dt * 6.0)
		recoil_pitch -= back
		if cam:
			cam.get_parent().rotation.x -= deg_to_rad(back)
	if vm and cam:
		vm.ads = ads
		var zoom: float = float(d.get("scopeZoom", 0.0)) if float(d.get("scopeZoom", 0.0)) > 0.0 else float(d.get("aimZoom", 0.85))
		cam.set_meta("ads_zoom", lerp(1.0, zoom, ads))


## Pull the trigger once (auto weapons call this every frame the trigger is held).
func fire() -> bool:
	var d := def()
	if d.is_empty() or cool > 0.0 or swap_t > 0.0 or reloading > 0.0 or melee_t >= 0.0:
		return false
	if not override_def.is_empty():
		cool = float(d.get("cycle", 0.2))
		_shoot_override(d)
		return true
	var g: Dictionary = guns[cur]
	if int(g.mag) <= 0:
		reload()
		return false
	cool = float(d.get("cycle", 0.2)) / rof_mul
	var fm: String = d.get("fire", "semi")
	if fm == "burst":
		burst_left = int(d.get("burst", 3)) - 1
		burst_t = float(d.get("burstGap", 0.06))
	_shoot_one()
	return true


func _shoot_one() -> void:
	var d := def()
	var g: Dictionary = guns[cur]
	if int(g.mag) <= 0:
		burst_left = 0
		return
	g.mag = int(g.mag) - 1
	var fm: String = d.get("fire", "semi")
	if fm == "projectile" or fm == "rocket":
		_launch(d)
	else:
		var pellets := int(d.get("pellets", 1))
		for i in pellets:
			_hitscan(d)
	# Recoil: camera climb plus viewmodel kick.
	var rec := float(d.get("recoil", 1.0)) * (0.5 if ads > 0.5 else 1.0)
	recoil_pitch += rec
	if cam:
		cam.get_parent().rotation.x += deg_to_rad(rec)
		player.rotate_y(deg_to_rad(rng.randf_range(-1, 1) * float(d.get("recoilH", 0.0))))
	if vm:
		vm.add_kick(0.35 + rec * 0.1)
		vm.play("Fire", true)
	fired.emit(cur)
	ammo_changed.emit()


func _shoot_override(d: Dictionary) -> void:
	for i in int(d.get("pellets", 1)):
		_hitscan(d)
	recoil_pitch += float(d.get("recoil", 1.0))
	cam.get_parent().rotation.x += deg_to_rad(float(d.get("recoil", 1.0)))
	fired.emit("bolt")


func _aim_dir(spread_deg: float) -> Vector3:
	var b := cam.global_transform.basis
	var a := deg_to_rad(spread_deg) * sqrt(rng.randf())
	var t := rng.randf() * TAU
	var dir := -b.z + (b.x * cos(t) + b.y * sin(t)) * tan(a)
	return dir.normalized()


func _spread(d: Dictionary) -> float:
	var hip := float(d.get("spreadHip", 1.0))
	var aim := float(d.get("spreadAim", hip * 0.5))
	var s: float = lerp(hip, aim, ads)
	if not player.is_on_floor():
		s *= 1.5
	return s


func _hitscan(d: Dictionary) -> void:
	var from := cam.global_position
	var dir := _aim_dir(_spread(d))
	var q := PhysicsRayQueryParameters3D.create(from, from + dir * RANGE, WORLD_MASK | HITBOX_MASK)
	q.collide_with_areas = true
	q.exclude = [player.get_rid()]
	var res := player.get_world_3d().direct_space_state.intersect_ray(q)
	var end := from + dir * RANGE
	if not res.is_empty():
		end = res.position
		var col: Object = res.collider
		if col is Area3D and col.has_meta("target"):
			_deliver(col, d, res.position, res.normal, from.distance_to(res.position))
		Fx.impact(get_tree().current_scene, res.position, res.normal)
	Fx.tracer(get_tree().current_scene, vm.muzzle_global() if vm else from, end)


func _deliver(box: Area3D, d: Dictionary, point: Vector3, normal: Vector3, dist: float) -> void:
	var target: Object = box.get_meta("target")
	if not is_instance_valid(target):
		return
	var part: String = box.get_meta("part", "body")
	var dmg := float(d.get("damage", 10)) * dmg_mul
	var crit := false
	if part == "core":
		dmg *= float(d.get("coreMul", 1.75))
		crit = true
	elif part == "head":
		dmg *= float(d.get("headMul", d.get("coreMul", 1.75)))
		crit = true
	var hit := {"damage": dmg, "weapon": cur, "cls": d.get("cls", ""), "part": part, "crit": crit,
		"point": point, "normal": normal, "dist": dist, "source": player, "element": ""}
	target.take_hit(hit)
	hit_landed.emit(hit)


func _launch(d: Dictionary) -> void:
	var p := Area3D.new()
	p.set_script(PROJECTILE)
	var dir := _aim_dir(_spread(d))
	p.setup(player, d, cam.global_position + dir * 0.8, dir)
	get_tree().current_scene.add_child(p)


func reload() -> void:
	var d := def()
	var g: Dictionary = guns.get(cur, {})
	if g.is_empty() or reloading > 0.0 or int(g.mag) >= mag_size(d) or int(g.reserve) <= 0:
		return
	reloading = float(d.get("reload", 1.5)) * reload_mul
	burst_left = 0
	if vm:
		var clip: float = vm.clip_length("Reload")
		vm.play("Reload", true, clip / reloading if clip > 0.0 else 1.0)


func _finish_reload() -> void:
	var d := def()
	var g: Dictionary = guns[cur]
	var need := mag_size(d) - int(g.mag)
	var take: int = min(need, int(g.reserve))
	g.mag = int(g.mag) + take
	g.reserve = int(g.reserve) - take
	ammo_changed.emit()


func throw_grenade() -> void:
	if grenades <= 0 or melee_t >= 0.0:
		return
	grenades -= 1
	var d := def(grenade_id)
	var p := Area3D.new()
	p.set_script(PROJECTILE)
	var dir := (-cam.global_transform.basis.z + Vector3.UP * 0.25).normalized()
	p.setup(player, d, cam.global_position + dir * 0.6, dir, true)
	get_tree().current_scene.add_child(p)
	ammo_changed.emit()


func melee() -> void:
	if melee_t >= 0.0:
		return
	melee_t = 0.0
	melee_hit_done = false
	reloading = 0.0
	if vm:
		vm.play("Throw", true)


func _tick_melee(dt: float) -> void:
	var d := def(melee_id)
	var dur := float(d.get("swing", 0.4)) + 0.25
	melee_t += dt
	if not melee_hit_done and melee_t >= float(d.get("swing", 0.32)) * float(d.get("hit", 0.45)):
		melee_hit_done = true
		var shape := SphereShape3D.new()
		shape.radius = 0.9
		var q := PhysicsShapeQueryParameters3D.new()
		q.shape = shape
		q.collide_with_areas = true
		q.collide_with_bodies = false
		q.collision_mask = HITBOX_MASK
		q.transform = Transform3D(Basis(), cam.global_position - cam.global_transform.basis.z * 1.4)
		var seen := {}
		for r in player.get_world_3d().direct_space_state.intersect_shape(q, 16):
			var a: Object = r.collider
			if a is Area3D and a.has_meta("target") and not seen.has(a.get_meta("target")):
				seen[a.get_meta("target")] = true
				var saved := cur
				cur = melee_id
				_deliver(a, d, (a as Area3D).global_position, Vector3.UP, 1.0)
				cur = saved
	if melee_t >= dur:
		melee_t = -1.0


func mag() -> int:
	return int(guns.get(cur, {}).get("mag", 0))


func reserve() -> int:
	return int(guns.get(cur, {}).get("reserve", 0))
