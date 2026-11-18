extends CharacterBody3D
## Inkshot enemy (rebuilt system): health by time-to-kill tier, armour types, weak points, roles, alarm.
## Models are Inkbolt parts from fps-bots.glb (BOT_<TYPE>_*), assembled as-is.

signal died(enemy: Node)
signal spotted_player(enemy: Node)
signal plate_off(enemy: Node, at: Vector3)

const BOTS := preload("res://assets/models/fps-bots.glb")
const HITBOX_LAYER := 8

## Time-to-kill tiers (design doc v3, section 2): seconds with a same-level, fitting gun.
const TTK := {"fodder": 1.5, "standard": 3.0, "heavy": 8.0}
## Reference player DPS at level 1; enemy health = TTK * REF_DPS * level scale.
const REF_DPS := 150.0
## Damage multiplier: weapon class (or element) vs armour type. Favoured 1.35, neutral 1.0, poor 0.7.
const ARMOUR := {
	"flesh":   {"pistol": 1.35, "smg": 1.35, "rifle": 1.0, "sniper": 1.0, "shotgun": 1.0, "rocket": 1.0, "melee": 1.2, "acid": 1.35},
	"plating": {"pistol": 0.7, "smg": 0.7, "rifle": 1.0, "sniper": 1.35, "shotgun": 0.85, "rocket": 1.35, "melee": 1.0, "blast": 1.35},
	"shield":  {"pistol": 1.0, "smg": 1.35, "rifle": 1.0, "sniper": 0.85, "shotgun": 1.0, "rocket": 0.85, "melee": 1.0, "shock": 1.5},
	"swarm":   {"pistol": 0.85, "smg": 1.0, "rifle": 0.85, "sniper": 0.7, "shotgun": 1.35, "rocket": 1.35, "melee": 1.0, "blast": 1.35},
}
## Enemy types. role: rifle / spotter / shield / brute. model: BOT_ prefix in fps-bots.glb.
const TYPES := {
	"gunner":    {"name": "Gunner", "tier": "fodder", "armour": "plating", "model": "GUNNER", "role": "rifle",
		"speed": 3.5, "range": 22.0, "dmg": 6.0, "burst": 4, "rof": 0.11, "pause": 1.4, "radius": 0.6, "height": 1.6},
	"soldier":   {"name": "Hardline Soldier", "tier": "fodder", "armour": "flesh", "model": "SOLDIER", "role": "rifle",
		"speed": 4.5, "range": 26.0, "dmg": 5.0, "burst": 5, "rof": 0.1, "pause": 1.2, "radius": 0.45, "height": 1.85},
	"spotter":   {"name": "Hardline Spotter", "tier": "fodder", "armour": "flesh", "model": "SOLDIER", "role": "spotter",
		"speed": 4.0, "range": 30.0, "dmg": 4.0, "burst": 3, "rof": 0.15, "pause": 1.6, "radius": 0.45, "height": 1.85},
	"shieldbot": {"name": "Shieldbot", "tier": "heavy", "armour": "shield", "model": "DRONE", "role": "shield",
		"speed": 3.0, "range": 18.0, "dmg": 4.0, "burst": 2, "rof": 0.3, "pause": 2.0, "radius": 0.8, "height": 1.6, "hover": 1.4},
	"bruiser":   {"name": "Bruiser", "tier": "heavy", "armour": "plating", "model": "BLADER", "role": "brute",
		"speed": 5.5, "range": 2.6, "dmg": 28.0, "burst": 1, "rof": 0.0, "pause": 1.1, "radius": 0.9, "height": 2.2},
}

@export var type_id := "gunner"
var t: Dictionary
var level := 1
var elite := false
var max_hp := 100.0
var hp := 100.0
var plates := 0                # robots: armour plates to shoot off before the core is exposed
var state := "idle"            # idle -> alert -> combat
var target: Node3D
var nav: NavigationAgent3D
var shoot_cd := 1.0
var burst_left := 0
var think := 0.0
var shielded_by: Node = null   # a living Shieldbot covering this enemy
var hit_flash := 0.0
var model: Node3D
var rng := RandomNumberGenerator.new()
var sim := false               # tests: no AI movement


func _ready() -> void:
	t = TYPES[type_id]
	add_to_group("enemies")
	rng.randomize()
	var scale_lv := 1.0 + 0.09 * float(level - 1)
	max_hp = TTK[t.tier] * REF_DPS * scale_lv * (2.5 if elite else 1.0)
	hp = max_hp
	plates = 2 if t.armour == "plating" else 0
	collision_layer = 2
	collision_mask = 1
	var cs := CollisionShape3D.new()
	var cap := CapsuleShape3D.new()
	cap.radius = t.radius
	cap.height = t.height
	cs.shape = cap
	cs.position.y = t.height * 0.5
	add_child(cs)
	_build_model()
	_build_hitboxes()
	nav = NavigationAgent3D.new()
	nav.path_desired_distance = 1.0
	nav.target_desired_distance = 1.5
	nav.radius = t.radius
	add_child(nav)


func _build_model() -> void:
	var src: Node = BOTS.instantiate()
	model = Node3D.new()
	add_child(model)
	var prefix: String = "BOT_" + t.model + "_"
	for c in src.get_children():
		var n := String(c.name)
		# Variant parts (Body2, Axe2, HelmB...) are alternatives; keep the first of each.
		if n.begins_with(prefix) and not n.ends_with("2") and not n.ends_with("B") and not n.ends_with("C"):
			c.owner = null
			src.remove_child(c)
			model.add_child(c)
	src.queue_free()
	# Inkbolt look (ai.js AI.mat / AI.lightMat): surface light model 'actor', robot ink set; *_Light parts are emissive.
	var lights: Array = []
	for lm in model.find_children("*", "MeshInstance3D", true, false):
		if String(lm.name).ends_with("_Light"):
			lights.append(String(lm.name))
	InkLook.convert(model, "actor", {"family": "bots", "light_names": lights})
	# Normalise height to the collision capsule.
	var box := AABB()
	var first := true
	for m in model.find_children("*", "MeshInstance3D", true, false):
		var a: AABB = (m as MeshInstance3D).transform * (m as MeshInstance3D).get_aabb()
		box = a if first else box.merge(a)
		first = false
	if not first and box.size.y > 0.01:
		var s: float = t.height / box.size.y
		model.scale = Vector3.ONE * s
		model.position.y = -box.position.y * s + float(t.get("hover", 0.0))
	model.rotation.y = PI   # Inkbolt models face +Z; Godot forward is -Z


func _build_hitboxes() -> void:
	var h: float = t.height
	_box("body", Vector3(0, h * 0.45 + float(t.get("hover", 0.0)), 0), Vector3(t.radius * 1.8, h * 0.7, t.radius * 1.8))
	if t.armour == "flesh":
		_box("head", Vector3(0, h * 0.9, 0), Vector3(0.32, 0.32, 0.32))
	else:
		_box("core", Vector3(0, h * 0.55 + float(t.get("hover", 0.0)), t.radius * 0.6), Vector3(0.35, 0.35, 0.3))


func _box(part: String, pos: Vector3, size: Vector3) -> void:
	var a := Area3D.new()
	a.collision_layer = HITBOX_LAYER
	a.collision_mask = 0
	a.monitoring = false
	a.set_meta("target", self)
	a.set_meta("part", part)
	var cs := CollisionShape3D.new()
	var b := BoxShape3D.new()
	b.size = size
	cs.shape = b
	a.add_child(cs)
	a.position = pos
	add_child(a)


## Called by weapons. hit: damage, cls, part, crit, point, element, splash.
func take_hit(hit: Dictionary) -> void:
	if hp <= 0.0:
		return
	var dmg: float = hit.damage
	var key: String = hit.get("element", "")
	var table: Dictionary = ARMOUR[t.armour]
	var mul: float = table.get(key, table.get(hit.get("cls", ""), 1.0)) if key != "" else table.get(hit.get("cls", ""), 1.0)
	dmg *= mul
	var part: String = hit.get("part", "body")
	# Plated robots: the core only takes bonus damage once the plates are off.
	if part == "core" and plates > 0:
		dmg /= 1.75
		plates -= 1
		plate_off.emit(self, hit.point)
		Fx.label(get_tree().current_scene, hit.point, "PLATE OFF", 1.2, Color(0.6, 0.85, 1.0))
	if is_instance_valid(shielded_by) and shielded_by != self and not hit.get("splash", false):
		dmg *= 0.3
	hp -= dmg
	hit_flash = 0.08
	Fx.damage_number(get_tree().current_scene, hit.point, dmg, bool(hit.get("crit", false)) and (part != "core" or plates == 0))
	if hit.has("source") and hit.source is Node3D:
		_alert(hit.source)
	if hp <= 0.0:
		_die()


func _die() -> void:
	died.emit(self)
	Fx.label(get_tree().current_scene, global_position + Vector3.UP * t.height, "KRAK", 2.0, Fx.AMBER)
	queue_free()


func _alert(who: Node3D) -> void:
	target = who
	if state != "combat":
		state = "combat"
		spotted_player.emit(self)


func _see(p: Node3D) -> bool:
	var eye: Vector3 = global_position + Vector3.UP * t.height * 0.85
	var to := p.global_position + Vector3.UP * 1.4
	if eye.distance_to(to) > 45.0:
		return false
	var fwd := -global_transform.basis.z
	if state == "idle" and fwd.dot((to - eye).normalized()) < 0.3:
		return false
	var q := PhysicsRayQueryParameters3D.create(eye, to, 1)
	q.exclude = [get_rid()]
	return get_world_3d().direct_space_state.intersect_ray(q).is_empty()


func _physics_process(dt: float) -> void:
	if sim:
		return
	hit_flash = max(0.0, hit_flash - dt)
	var p := get_tree().get_first_node_in_group("player") as Node3D
	if p == null:
		return
	think -= dt
	if think <= 0.0:
		think = 0.25
		if _see(p):
			_alert(p)
		_update_shield_cover()
	if not is_on_floor():
		velocity.y -= 20.0 * dt
	else:
		velocity.y = 0.0
	if state == "combat" and target:
		_combat(dt)
	else:
		velocity.x = move_toward(velocity.x, 0, 10 * dt)
		velocity.z = move_toward(velocity.z, 0, 10 * dt)
	move_and_slide()


func _combat(dt: float) -> void:
	var to := target.global_position - global_position
	to.y = 0
	var dist := to.length()
	if dist > 0.1:
		look_at(global_position + to.normalized() * 2.0, Vector3.UP)
	var want: float = t.range * (0.7 if t.role != "brute" else 0.0)
	var move := Vector3.ZERO
	if dist > want + 2.0 or not _see(target):
		nav.target_position = target.global_position
		var nxt := nav.get_next_path_position()
		move = (nxt - global_position)
		move.y = 0
		move = move.normalized()
	elif dist < want - 4.0 and t.role != "brute":
		move = -to.normalized()
	else:
		# Strafe while in range.
		move = to.normalized().cross(Vector3.UP) * (1.0 if int(Time.get_ticks_msec() / 1500 + get_instance_id()) % 2 == 0 else -1.0) * 0.6
	velocity.x = move.x * t.speed
	velocity.z = move.z * t.speed
	_attack(dt, dist)


func _attack(dt: float, dist: float) -> void:
	shoot_cd -= dt
	if shoot_cd > 0.0 or dist > t.range:
		return
	if t.role == "brute":
		if dist <= t.range:
			_damage_player(t.dmg)
			shoot_cd = t.pause
		return
	if not _see(target):
		return
	if burst_left <= 0:
		burst_left = t.burst
	burst_left -= 1
	shoot_cd = t.rof if burst_left > 0 else t.pause
	# Accuracy falls off with distance and player speed.
	var pv: float = (target as CharacterBody3D).velocity.length() if target is CharacterBody3D else 0.0
	var chance: float = clamp(0.85 - dist / 80.0 - pv / 40.0, 0.15, 0.85)
	var from: Vector3 = global_position + Vector3.UP * t.height * 0.75
	var aim: Vector3 = target.global_position + Vector3.UP * 1.2
	if rng.randf() < chance:
		_damage_player(t.dmg)
	else:
		aim += Vector3(rng.randf_range(-1.5, 1.5), rng.randf_range(-0.5, 1.5), rng.randf_range(-1.5, 1.5))
	Fx.tracer(get_tree().current_scene, from, aim)


func _damage_player(amount: float) -> void:
	if target and target.has_method("take_damage"):
		target.take_damage(amount * (1.6 if elite else 1.0), self)


func _update_shield_cover() -> void:
	# A living Shieldbot within 8 m protects this enemy.
	shielded_by = null
	if t.role == "shield":
		return
	for e in get_tree().get_nodes_in_group("enemies"):
		if e != self and (e as Node).get("type_id") == "shieldbot" and (e as Node3D).global_position.distance_to(global_position) < 8.0:
			shielded_by = e
			return
