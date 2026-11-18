extends Node3D
## The physics side of the hit contract for one live robot (pooled by EnemyAI): group "enemies", take_hit(info), and
## three Area3D hit zones on physics layer 8 with meta "target" (this node) and "part" ('body' | 'core' | 'head').
## The volumes are the ones AI.raycast tests (ai.js): the body capsule, the core sphere, the head sphere (troopers).
## Weapons that use AI.raycast / AI.damage (the Inkbolt path) never touch these.

var ai: Object
var robot: EnemyRobot
var type_id := ""
var hp := 0.0
var max_hp := 1.0
var _body: Area3D; var _core: Area3D; var _head: Area3D
var _cap: CapsuleShape3D; var _cs: SphereShape3D; var _hs: SphereShape3D
var _on_kill: Callable


func _init() -> void:
	_body = _area("body"); _core = _area("core"); _head = _area("head")
	_cap = CapsuleShape3D.new(); _cs = SphereShape3D.new(); _hs = SphereShape3D.new()
	(_body.get_child(0) as CollisionShape3D).shape = _cap
	(_core.get_child(0) as CollisionShape3D).shape = _cs
	(_head.get_child(0) as CollisionShape3D).shape = _hs


func _area(part: String) -> Area3D:
	var a := Area3D.new()
	a.name = part
	a.collision_layer = 8
	a.collision_mask = 0
	a.monitoring = false
	a.set_meta("target", self)
	a.set_meta("part", part)
	a.add_child(CollisionShape3D.new())
	add_child(a)
	return a


func bind(owner_ai: Object, r: EnemyRobot) -> void:
	if not is_same(robot, r):
		robot = r; ai = owner_ai; type_id = r.type
		if not is_in_group("enemies"):
			add_to_group("enemies")
		var v := r.v
		var rad: float = v["radius"]
		_cap.radius = rad
		_cap.height = maxf(2.0 * rad, float(v["y1"]) - float(v["y0"]) + rad)   # cylinder from y0 + r/2 to y1 - r/2, sphere caps
		_body.position = Vector3(0.0, (float(v["y0"]) + float(v["y1"])) * 0.5, 0.0)
		_cs.radius = v["coreR"]
		_core.position = Vector3(0.0, v["coreY"], v["coreZ"])
		var has_head: bool = v.has("headR") and float(v["headR"]) > 0.0
		_head.process_mode = Node.PROCESS_MODE_INHERIT if has_head else Node.PROCESS_MODE_DISABLED
		(_head.get_child(0) as CollisionShape3D).disabled = not has_head
		if has_head:
			_hs.radius = v["headR"]
			_head.position = Vector3(0.0, v["headY"], v.get("headZ", 0.0))
		for a: Area3D in [_body, _core, _head]:
			a.collision_layer = 8
	visible = true
	hp = r.hp; max_hp = r.maxHp
	position = Vector3(r.x, r.y - r.crouch * 0.12, r.z)
	rotation = Vector3(0.0, r.yaw, 0.0)


func unbind() -> void:
	if robot == null:
		return
	robot = null
	hp = 0.0
	if is_in_group("enemies"):
		remove_from_group("enemies")
	for a: Area3D in [_body, _core, _head]:
		a.collision_layer = 0


## the hit contract: info {damage, part / zone, kx, kz, stagger, on_kill ...}
func take_hit(info: Dictionary) -> void:
	if robot == null or ai == null or not robot.on:
		return
	var cb: Variant = info.get("on_kill", info.get("onKill"))
	ai.call("damage", robot, float(info.get("damage", 0.0)), {"kx": float(info.get("kx", 0.0)), "kz": float(info.get("kz", 0.0)), "stagger": bool(info.get("stagger", false))}, cb)
	hp = robot.hp if robot != null and robot.on else 0.0
