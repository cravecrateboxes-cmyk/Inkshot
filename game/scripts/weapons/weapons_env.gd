class_name WeaponsEnv
extends RefCounted
## The ONE adapter between the weapons port (weapons.gd, launchers.gd, throwables.gd, projectiles.gd, gear.gd,
## weapon_system.gd) and code other files own. Every call is guarded, so the weapons run before those parts exist.
##   effects   IB.FX / IB.Boom / IB.Status / IB.SkillFX / IB.HUD  -> classes InkFX, Boom, InkStatus, SkillFX looked up
##             by class name at call time (snake_case of the JS names), so a file that is missing or mid-edit never
##             breaks the weapons. FxEnv (scripts/fx/fx_env.gd) is read for ai / world / trauma when it exists.
##   map       level.world of zones.js: ray(x, y, z, dx, dy, dz, max) -> {t, nx, ny, nz, box} | null,
##             los(ax, ay, az, bx, by, bz), floor_at(x, z, y), query(x0, z0, x1, z1) -> boxes {x0, y0, z0, x1, y1, z1}.
##             Without one: Godot physics on layer 1 (the static world), no box list.
##   robots    IB.AI: robots(), VIS, damage(r, dmg, opts, on_kill), raycast(...), hear(x, z, r).
##             Without one: the hit contract of scripts/enemies: nodes in group "enemies" with Area3D hitboxes on
##             physics layer 8 (meta "target", "part") and target.take_hit(info). info carries what Inkbolt's damage
##             call does: damage, weapon, cls, part, zone, crit, point, normal, dist, source, element, splash,
##             kx, kz (knockback m/s), stagger, kind ('hit' | 'core' | 'crit' | 'shock' ...), def.

const WORLD_MASK := 1
const HITBOX_MASK := 8

static var world: Object            ## level.world; null = FxEnv.world, then physics
static var ai: Object               ## IB.AI; null = FxEnv.ai, then group "enemies"
static var space: Node3D            ## any node in the 3D world (physics queries, effect parents); the player sets it
static var hud: Object              ## IB.HUD: hit(kind), toast(text, secs, kind)
static var hurt: Callable           ## IB.Game.hurt(src, dmg): damage to the player
static var blast_level: Callable    ## up('blast')
static var _cls := {}
static var _methods := {}


## a global script class by name (null when it does not exist or does not compile)
static func cls(name: String) -> Script:
	if _cls.has(name):
		return _cls[name]
	var scr: Script = null
	for c: Dictionary in ProjectSettings.get_global_class_list():
		if c["class"] == name and ResourceLoader.exists(c["path"]):
			scr = load(c["path"])
			break
	if scr != null and not scr.can_instantiate():
		scr = null
	_cls[name] = scr
	if scr != null:
		var m := {}
		for d: Dictionary in scr.get_script_method_list():
			m[d["name"]] = true
		_methods[name] = m
	return scr


static func has(name: String, method: String) -> bool:
	return cls(name) != null and (_methods[name] as Dictionary).has(method)


## call a static function of a class another file owns; null when it is not there
static func call_cls(name: String, method: String, args: Array = []) -> Variant:
	if not has(name, method):
		return null
	return cls(name).callv(method, args)


static func fx(method: String, args: Array = []) -> Variant:
	return call_cls("InkFX", method, args)


static func boom(method: String, args: Array = []) -> Variant:
	if cls("Boom") == null or not bool(cls("Boom").get("ready")):
		return null
	return call_cls("Boom", method, args)


static func boom_ready() -> bool:
	return cls("Boom") != null and bool(cls("Boom").get("ready"))


static func _fxenv(prop: String) -> Variant:
	var e := cls("FxEnv")
	return e.get(prop) if e != null else null


static func add_trauma(t: float) -> void:
	call_cls("FxEnv", "add_trauma", [t])


static func set_hitstop(t: float) -> void:
	call_cls("FxEnv", "set_hitstop", [t])


static func hud_call(method: String, args: Array = []) -> void:
	if hud != null and is_instance_valid(hud) and hud.has_method(method):
		hud.callv(method, args)


# ---------------------------------------------------------------- map
static func get_world() -> Object:
	if world != null and is_instance_valid(world):
		return world
	var w: Variant = _fxenv("world")
	return w if (w is Object and is_instance_valid(w)) else null


static func _space_state() -> PhysicsDirectSpaceState3D:
	if space == null or not is_instance_valid(space) or not space.is_inside_tree():
		return null
	return space.get_world_3d().direct_space_state


## level.world.ray: {t, nx, ny, nz, box} or null
static func ray(o: Vector3, d: Vector3, max_t: float) -> Variant:
	var w := get_world()
	if w != null and w.has_method("ray"):
		return w.call("ray", o.x, o.y, o.z, d.x, d.y, d.z, max_t)
	var ss := _space_state()
	if ss == null:
		return null
	var q := PhysicsRayQueryParameters3D.create(o, o + d * max_t, WORLD_MASK)
	var r := ss.intersect_ray(q)
	if r.is_empty():
		return null
	var n: Vector3 = r["normal"]
	return {"t": o.distance_to(r["position"]), "nx": n.x, "ny": n.y, "nz": n.z, "box": r["collider"]}


static func los(a: Vector3, b: Vector3) -> bool:
	var w := get_world()
	if w != null and w.has_method("los"):
		return bool(w.call("los", a.x, a.y, a.z, b.x, b.y, b.z))
	var ss := _space_state()
	if ss == null:
		return true
	return ss.intersect_ray(PhysicsRayQueryParameters3D.create(a, b, WORLD_MASK)).is_empty()


static func floor_at(x: float, z: float, y: float) -> float:
	var w := get_world()
	if w != null:
		if w.has_method("floor_at"):
			return float(w.call("floor_at", x, z, y))
		if w.has_method("floor_y"):
			return float(w.call("floor_y", x, z, y))
	var ss := _space_state()
	if ss == null:
		return 0.0
	var r := ss.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(x, y, z), Vector3(x, y - 200.0, z), WORLD_MASK))
	return float(r["position"].y) if not r.is_empty() else 0.0


## level.world.query(x0, z0, x1, z1): the collision boxes over that rectangle ([] without a map)
static func query(x0: float, z0: float, x1: float, z1: float) -> Array:
	var w := get_world()
	if w != null and w.has_method("query"):
		var out: Variant = w.call("query", x0, z0, x1, z1)
		return out if out is Array else []
	return []


## a field of a collision box (Dictionary or Object)
static func bf(b: Variant, key: String, def: Variant = null) -> Variant:
	if b is Dictionary:
		return (b as Dictionary).get(key, def)
	if b is Object and is_instance_valid(b):
		var v: Variant = (b as Object).get(key)
		return def if v == null else v
	return def


# ---------------------------------------------------------------- robots
static func get_ai() -> Object:
	if ai != null and is_instance_valid(ai):
		return ai
	var a: Variant = _fxenv("ai")
	return a if (a is Object and is_instance_valid(a)) else null


static func robots() -> Array:
	var a := get_ai()
	if a != null:
		if a.has_method("robots"):
			return a.call("robots")
		var v: Variant = a.get("robots")
		if v is Array:
			return v
	var t := Engine.get_main_loop() as SceneTree
	return t.get_nodes_in_group("enemies") if t != null else []


## a robot field (x, y, z, type, state, rogue, yaw, seesPlayer, on ...), whatever the owner's representation
static func g(r: Variant, key: String, def: Variant = 0.0) -> Variant:
	if r is Dictionary:
		return (r as Dictionary).get(key, def)
	if r is Node3D and is_instance_valid(r):
		var n := r as Node3D
		match key:
			"x": return n.global_position.x
			"y": return n.global_position.y
			"z": return n.global_position.z
			"yaw": return n.global_rotation.y
			"on": return (not n.is_queued_for_deletion()) and float(_fget(n, "hp", 1.0)) > 0.0
			"type": return _fget(n, "type_id", _fget(n, "type", ""))
		return _fget(n, key, def)
	if r is Object and is_instance_valid(r):
		return _fget(r, key, def)
	return def


static func _fget(o: Object, key: String, def: Variant) -> Variant:
	var v: Variant = o.get(key)
	return def if v == null else v


static func pos(r: Variant) -> Vector3:
	return Vector3(float(g(r, "x")), float(g(r, "y")), float(g(r, "z")))


## AI.VIS[r.type]: {radius, y0, y1, flying}
static func vis(r: Variant) -> Dictionary:
	var a := get_ai()
	var type := str(g(r, "type", ""))
	if a != null:
		var V: Variant = a.get("VIS")
		if V is Dictionary and (V as Dictionary).has(type):
			return V[type]
	var fv: Variant = _fxenv("VIS")
	if fv is Dictionary and (fv as Dictionary).has(type):
		return fv[type]
	if r is Object and is_instance_valid(r):
		var t: Variant = (r as Object).get("t")   # scripts/enemies/enemy.gd type row
		if t is Dictionary:
			return {"radius": float(t.get("radius", 0.5)), "y0": 0.0, "y1": float(t.get("height", 1.7)), "flying": float(t.get("hover", 0.0)) > 0.0}
	return {"radius": 0.5, "y0": 0.0, "y1": 1.7, "flying": false}


## the JS guard `r.on && r.state !== 'spawn' && r.state !== 'pose'`
static func fightable(r: Variant) -> bool:
	if r == null or (r is Object and not is_instance_valid(r)) or not bool(g(r, "on", true)):
		return false
	var st := str(g(r, "state", ""))
	return st != "spawn" and st != "pose"


static func rogue(r: Variant) -> bool:
	return float(g(r, "rogue", 0.0)) > 0.0


## AI.raycast(ox, oy, oz, dx, dy, dz, max, skip): the first robot along a ray: {robot, t, zone, point, normal}
static func raycast(o: Vector3, d: Vector3, max_t: float, skip: Array = []) -> Variant:
	var a := get_ai()
	if a != null and a.has_method("raycast"):
		var h: Variant = a.call("raycast", o.x, o.y, o.z, d.x, d.y, d.z, max_t, skip)
		if h == null:
			return null
		return {"robot": g(h, "robot", null), "t": float(g(h, "t")), "zone": str(g(h, "zone", "body")), "point": o + d * float(g(h, "t")), "normal": -d}
	var ss := _space_state()
	if ss == null:
		return null
	var q := PhysicsRayQueryParameters3D.create(o, o + d * max_t, HITBOX_MASK)
	q.collide_with_areas = true
	q.collide_with_bodies = false
	var excl: Array[RID] = []
	for i in 16:
		q.exclude = excl
		var r := ss.intersect_ray(q)
		if r.is_empty():
			return null
		var col: Object = r["collider"]
		if col is Area3D and col.has_meta("target") and is_instance_valid(col.get_meta("target")) and not skip.has(col.get_meta("target")):
			return {"robot": col.get_meta("target"), "t": o.distance_to(r["position"]), "zone": str(col.get_meta("part", "body")), "point": r["position"], "normal": r["normal"]}
		excl.append(r["rid"])
	return null


## AI.damage(r, dmg, opts, onKill): true when the robot died. opts: kx, kz, stagger. info: the extra fields of the
## hit contract (weapon, cls, zone, crit, point, normal, dist, element, splash, kind, def).
static func damage(r: Variant, dmg: float, opts: Dictionary = {}, on_kill: Callable = Callable(), info: Dictionary = {}) -> bool:
	if r == null or (r is Object and not is_instance_valid(r)):
		return false
	if r is Object and (r as Object).has_method("take_hit"):
		var hit := info.duplicate()
		hit["damage"] = dmg
		hit["kx"] = float(opts.get("kx", 0.0))
		hit["kz"] = float(opts.get("kz", 0.0))
		hit["stagger"] = bool(opts.get("stagger", false))
		if not hit.has("part"):
			hit["part"] = hit.get("zone", "body")
		if not hit.has("zone"):
			hit["zone"] = hit["part"]
		if not hit.has("point"):
			hit["point"] = pos(r) + Vector3(0, float(vis(r)["y1"]) * 0.5, 0)
		for k: String in ["cls", "element"]:
			if not hit.has(k):
				hit[k] = ""
		if not hit.has("crit"):
			hit["crit"] = false
		var was_alive := float(_fget(r, "hp", 1.0)) > 0.0
		(r as Object).call("take_hit", hit)
		var killed: bool = was_alive and (not is_instance_valid(r) or (r as Node).is_queued_for_deletion() or float(_fget(r, "hp", 1.0)) <= 0.0)
		if killed and on_kill.is_valid():
			on_kill.call(r)
		return killed
	var a := get_ai()
	if a != null and a.has_method("damage"):
		return bool(a.call("damage", r, dmg, opts, on_kill))
	return false


static func hear(x: float, z: float, radius: float) -> void:
	var a := get_ai()
	if a != null and a.has_method("hear"):
		a.call("hear", x, z, radius)


## AI.nearest(x, z, range, filter)
static func nearest(x: float, z: float, rng: float, filter: Callable = Callable()) -> Variant:
	var best: Variant = null
	var bd := rng
	for o in robots():
		if not fightable(o) or rogue(o) or (filter.is_valid() and not filter.call(o)):
			continue
		var d := Vector2(float(g(o, "x")) - x, float(g(o, "z")) - z).length()
		if d < bd:
			bd = d
			best = o
	return best


static func status_apply(r: Variant, kind: String, dps: float, dur: float) -> void:
	call_cls("InkStatus", "apply", [r, kind, dps, dur])


## IB.SkillFX.hitMul(zone) / boomMul() / dartMul(): 1 without the skills
static func skill_mul(method: String) -> float:
	var v: Variant = call_cls("SkillFX", method, [])
	return float(v) if v != null else 1.0


static func skill_fx() -> Dictionary:
	var c := cls("SkillFX")
	var v: Variant = c.get("fx") if c != null else null
	return v if v is Dictionary else {}
