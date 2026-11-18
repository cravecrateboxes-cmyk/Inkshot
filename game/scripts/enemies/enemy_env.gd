class_name EnemyEnv
extends RefCounted
## The ONE adapter between the enemy port (ai.gd, troops.gd, trooperrig.gd, jets.gd, hpbars.gd, helpersight.gd) and
## code other files own: effects (IB.FX -> InkFX, IB.Boom -> Boom, IB.Status -> InkStatus), sound (IB.Audio -> Sfx),
## the robots' bolts and blasts (IB.Projectiles -> an InkProjectiles node), weapon drops (IB.WeaponDrops) and the
## random source (Math.random). Classes are looked up by name at call time and every call is guarded, so the robots
## run before those parts exist (and a file that is mid-edit never breaks the robots).
##   EnemyEnv.projectiles   the InkProjectiles node of the running game (the game loop sets it)
##   EnemyEnv.rand          Callable() -> float in [0, 1): Math.random (tests install a seeded generator)
##   EnemyEnv.mute          true: effects and sounds are no-ops (headless behaviour tests, numeric comparisons); the
##                          guards `IB.FX && ...` / `IB.Boom.ready` still read true, exactly like stubbed IB.FX / IB.Boom

static var projectiles: Object
static var rand: Callable = func() -> float: return randf()
static var mute := false
## guards as the JS reads them: IB.FX truthy, IB.Boom && IB.Boom.ready, IB.Audio truthy
static var force_fx := false       ## tests: IB.FX / IB.Boom count as present even without their classes
static var _cls := {}
static var _has := {}


static func rnd() -> float:
	return rand.call()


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
	var m := {}
	if scr != null:
		for d: Dictionary in scr.get_script_method_list():
			m[d["name"]] = true
	_has[name] = m
	return scr


static func has(name: String, method: String) -> bool:
	return cls(name) != null and (_has[name] as Dictionary).has(method)


# ---------------------------------------------------------------- IB.FX
static func fx_on() -> bool:
	return force_fx or cls("InkFX") != null


static func puff(x: float, y: float, z: float, n: float, color: int, s0: float, s1: float, spd: float, grav := 0.0) -> void:
	if mute or not has("InkFX", "puff"):
		return
	cls("InkFX").call("puff", x, y, z, n, color, s0, s1, spd, grav)


static func chunk(x: float, y: float, z: float, n: int, power: float) -> void:
	if mute or not has("InkFX", "chunk"):
		return
	cls("InkFX").call("chunk", x, y, z, n, power)


static func blob(x: float, y: float, z: float, r: float) -> void:
	if mute or not has("InkFX", "blob"):
		return
	cls("InkFX").call("blob", x, y, z, r)


static func damage_number(x: float, y: float, z: float, amount: float, kind: String) -> void:
	if mute or not has("InkFX", "damage_number"):
		return
	cls("InkFX").call("damage_number", x, y, z, amount, kind)


# ---------------------------------------------------------------- IB.Boom
static func boom_ready() -> bool:
	if force_fx:
		return true
	var b := cls("Boom")
	return b != null and bool(b.get("ready"))


static func boom_on() -> bool:      ## `IB.Boom` truthy (some call sites do not ask for .ready)
	return force_fx or cls("Boom") != null


static func _boom(method: String, args: Array) -> void:
	if mute or not has("Boom", method):
		return
	cls("Boom").callv(method, args)


static func zap(x: float, y: float, z: float, size: float, color := -1) -> void:
	_boom("zap", [x, y, z, size, color])


static func word(text: String, x: float, y: float, z: float, size: float) -> void:
	_boom("word", [text, x, y, z, size])


static func sparks(x: float, y: float, z: float, nx: float, ny: float, nz: float, n: float, color := -1) -> void:
	_boom("sparks", [x, y, z, nx, ny, nz, n, color])


static func muzzle(x: float, y: float, z: float, size: float) -> void:
	_boom("muzzle", [x, y, z, size])


static func robot_death(r: Variant, quiet: bool) -> void:
	_boom("robot_death", [r, quiet])


# ---------------------------------------------------------------- IB.Audio
## IB.Audio.play(name, {pos, gain, pitch}); pos: anything with x / z (a robot, a grenade, the player)
static func play(name: String, x: float, z: float, gain := 1.0, pitch := 1.0) -> void:
	if mute or not has("Sfx", "at"):
		return
	cls("Sfx").call("at", name, Vector2(x, z), gain, pitch)


# ---------------------------------------------------------------- IB.Projectiles
static func proj() -> Object:
	return projectiles if (projectiles != null and is_instance_valid(projectiles)) else null


## Projectiles.fire: the bolt (a Dictionary: set "kind" / "dmg" after) or null
static func fire(x: float, y: float, z: float, dx: float, dy: float, dz: float, speed: float, dmg: float, src: Variant, vs: int) -> Variant:
	var p := proj()
	if p == null or not p.has_method("fire"):
		return null
	return p.call("fire", x, y, z, dx, dy, dz, speed, dmg, src, vs)


static func can_explode() -> bool:
	var p := proj()
	return p != null and p.has_method("explode")


static func explode(x: float, y: float, z: float, R: float, D: float, Dr: float, src: Variant) -> void:
	var p := proj()
	if p != null and p.has_method("explode"):
		p.call("explode", x, y, z, R, D, Dr, src)


## Projectiles.segHitsCapsule (projectiles.js): segment a-b (radius br) against an upright capsule
static func seg_hits_capsule(ax: float, ay: float, az: float, bx: float, by: float, bz: float, cx: float, y0: float, y1: float, cz: float, cr: float, br: float) -> bool:
	return _seg_seg_dist2(ax, ay, az, bx, by, bz, cx, y0, cz, cx, y1, cz) <= (cr + br) * (cr + br)


static func _clamp01(x: float) -> float:
	return 0.0 if x < 0.0 else (1.0 if x > 1.0 else x)


## Pj.segSegDist2 (Ericson 5.1.9), verbatim
static func _seg_seg_dist2(p0x: float, p0y: float, p0z: float, p1x: float, p1y: float, p1z: float, q0x: float, q0y: float, q0z: float, q1x: float, q1y: float, q1z: float) -> float:
	var d1x := p1x - p0x; var d1y := p1y - p0y; var d1z := p1z - p0z
	var d2x := q1x - q0x; var d2y := q1y - q0y; var d2z := q1z - q0z
	var rx := p0x - q0x; var ry := p0y - q0y; var rz := p0z - q0z
	var a := d1x * d1x + d1y * d1y + d1z * d1z
	var e := d2x * d2x + d2y * d2y + d2z * d2z
	var f := d2x * rx + d2y * ry + d2z * rz
	var s := 0.0
	var t := 0.0
	if a <= 1e-12 and e <= 1e-12:
		pass
	elif a <= 1e-12:
		t = _clamp01(f / e)
	else:
		var c := d1x * rx + d1y * ry + d1z * rz
		if e <= 1e-12:
			s = _clamp01(-c / a)
		else:
			var b := d1x * d2x + d1y * d2y + d1z * d2z
			var den := a * e - b * b
			s = _clamp01((b * f - c * e) / den) if den > 1e-12 else 0.0
			t = (b * s + f) / e
			if t < 0.0:
				t = 0.0; s = _clamp01(-c / a)
			elif t > 1.0:
				t = 1.0; s = _clamp01((b - c) / a)
	var dx := (p0x + d1x * s) - (q0x + d2x * t)
	var dy := (p0y + d1y * s) - (q0y + d2y * t)
	var dz := (p0z + d1z * s) - (q0z + d2z * t)
	return dx * dx + dy * dy + dz * dz


# ---------------------------------------------------------------- IB.Status / IB.WeaponDrops
static func status_clear_robot(r: Variant) -> void:
	if has("InkStatus", "clear_robot"):
		cls("InkStatus").call("clear_robot", r)


static func weapon_drops_roll(r: Variant) -> void:
	if has("WeaponDrops", "roll"):
		cls("WeaponDrops").call("roll", r)


static func weapon_drops_melee(r: Variant, weapon_id: String) -> void:
	if has("WeaponDrops", "melee"):
		cls("WeaponDrops").call("melee", r, weapon_id)


## robots / troopers / their launchers receive the sun shadow of a map that has one (Inkbolt shadows.js markActors):
## an InkLook actor material moved onto ZoneLook's shadow-receiving variant (u_sh_on = 0 on maps without shadows)
static var actor_shadows := true
static func shadowed(mat: ShaderMaterial) -> ShaderMaterial:
	if not actor_shadows or mat == null:
		return mat
	var zl := cls("ZoneLook")
	if zl != null and zl.has_method("with_shadow"):
		return zl.call("with_shadow", mat)
	return mat
