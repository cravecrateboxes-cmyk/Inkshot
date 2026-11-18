extends Area3D
## Rockets, launcher shells and thrown grenades. Explodes on contact (rockets) or on its fuse (grenades),
## dealing splash damage with distance falloff (Inkbolt: radius, splash, exponent).

const HITBOX_MASK := 8
var owner_body: Node3D
var d := {}
var vel := Vector3.ZERO
var grav := 0.0
var fuse := 0.0
var thrown := false
var life := 6.0
var mesh: MeshInstance3D


func setup(from: Node3D, def: Dictionary, pos: Vector3, dir: Vector3, is_thrown := false) -> void:
	owner_body = from
	d = def
	thrown = is_thrown
	position = pos
	var spd := float(def.get("speed", 0.0))
	if spd <= 0.0:
		spd = 16.0 if is_thrown else 60.0
	vel = dir * spd
	grav = 18.0 if is_thrown else float(def.get("gravity", 0.0))
	fuse = float(def.get("fuse", 0.0)) if is_thrown else 0.0
	if is_thrown and fuse <= 0.0:
		fuse = 1.6


func _ready() -> void:
	collision_layer = 0
	collision_mask = 1 | HITBOX_MASK
	var cs := CollisionShape3D.new()
	var sh := SphereShape3D.new()
	sh.radius = 0.15
	cs.shape = sh
	add_child(cs)
	mesh = MeshInstance3D.new()
	var sm := SphereMesh.new()
	sm.radius = 0.12
	sm.height = 0.24
	mesh.mesh = sm
	var m := StandardMaterial3D.new()
	m.albedo_color = Color(0.15, 0.13, 0.18) if thrown else Color(1.0, 0.6, 0.15)
	m.emission_enabled = not thrown
	m.emission = Color(1.0, 0.5, 0.1)
	mesh.material_override = m
	add_child(mesh)


func _physics_process(dt: float) -> void:
	life -= dt
	vel.y -= grav * dt
	var from := global_position
	var to := from + vel * dt
	var q := PhysicsRayQueryParameters3D.create(from, to, collision_mask)
	q.collide_with_areas = true
	if owner_body is CollisionObject3D:
		q.exclude = [(owner_body as CollisionObject3D).get_rid()]
	var hit := get_world_3d().direct_space_state.intersect_ray(q)
	if not hit.is_empty():
		if thrown:
			# Bounce, lose energy.
			var n: Vector3 = hit.normal
			vel = vel.bounce(n) * 0.45
			global_position = hit.position + n * 0.05
		else:
			global_position = hit.position
			explode()
			return
	else:
		global_position = to
	if thrown:
		fuse -= dt
		if fuse <= 0.0:
			explode()
	elif life <= 0.0:
		explode()


func explode() -> void:
	var radius := float(d.get("radius", 4.0))
	if radius <= 0.0:
		radius = 4.0
	var dmg := float(d.get("damage", 100))
	var expo := float(d.get("exponent", 1.0))
	var shape := SphereShape3D.new()
	shape.radius = radius
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = shape
	q.collide_with_areas = true
	q.collide_with_bodies = false
	q.collision_mask = HITBOX_MASK
	q.transform = Transform3D(Basis(), global_position)
	var done := {}
	for r in get_world_3d().direct_space_state.intersect_shape(q, 32):
		var a: Object = r.collider
		if not (a is Area3D and a.has_meta("target")):
			continue
		var t: Object = a.get_meta("target")
		if done.has(t) or not is_instance_valid(t):
			continue
		done[t] = true
		var dist := (a as Area3D).global_position.distance_to(global_position)
		var k: float = pow(clamp(1.0 - dist / radius, 0.0, 1.0), expo)
		var amount: float = dmg * max(k, 0.25)
		t.take_hit({"damage": amount, "weapon": d.get("id", ""), "cls": d.get("cls", "rocket"), "part": "body",
			"crit": false, "point": (a as Area3D).global_position, "normal": Vector3.UP, "dist": dist,
			"source": owner_body, "element": "blast", "splash": true})
	Fx.explosion(get_tree().current_scene, global_position, radius)
	queue_free()
