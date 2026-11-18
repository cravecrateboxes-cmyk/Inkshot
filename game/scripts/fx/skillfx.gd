class_name SkillFX
extends RefCounted
## Port of Inkbolt src/game/skillfx.js (IB.SkillFX): the combat side of the skill tree and its effects
## (core rules: InkSkills.effects()). The game loop calls: begin (level start), refresh (Tab menu closed),
## hit_mul + on_hit (shoot), hurt_mul (hurt), regen + update (every play frame), sync_mesh (acid pool decals),
## try_cloak (F), clear (level reset).
##   Electrify       every hit adds 25% of its damage as shock over 5 s (InkStatus pools)
##   Stream          chance a bullet punches through into the robot behind it for x2
##   Ricochet        chance a bullet bounces into another robot within 10 m (line of sight) for 60%, with a tracer
##   Hazard          chance a hit leaves a bubbling acid pool on the floor for 5 s; ground robots in it burn (acid, 5 s)
##   Hydrate         chance a hit coats the robot in electrified liquid for 6 s; every robot within 3 m takes shock
##   Undercover      F: invisible for 7 s, 25 s cooldown after it wears off
##   Chain Reaction  a hit on a robot with 2+ others within 4 m: 10% chance (1 s cooldown) the group blows up
## Robots, the AI and the map are reached through FxEnv (FxEnv.ai: damage(r, amount, opts, on_kill), robots(),
## raycast(x, y, z, dx, dy, dz, max, skip) -> {robot, t} | null, cloak(on, x, z); FxEnv.world: los). A robot is a
## Dictionary or object with on, x, y, z, type, state, rogue, hp, maxHp, wet.

const PALE := 0x8ED2FF
const WET := 0x5FC2FF
const ACID := 0x7BE34A
const ACID_LT := 0xC8FF8A
const POOL_CAP := 10
const COAT_CAP := 10
const TICK := 0.25

class Pool:
	var on := false
	var x := 0.0; var z := 0.0; var t := 0.0; var life := 5.0; var R := 1.3; var dps := 0.0; var tick := 0.0; var puff := 0.0; var seed := 0.0

class Coat:
	var on := false
	var r: Variant = null
	var t := 0.0; var dps := 0.0; var tick := 0.0; var drip := 0.0

static var fx: Dictionary = {}           ## SF.fx (empty = no skills begun)
static var pools: Array[Pool] = []
static var coats: Array[Coat] = []
static var cloak_t := 0.0
static var cloak_cd := 0.0
static var chain_cd := 0.0
static var surge_t := 0.0
static var surge_val := 0.0
static var force := {}                   ## SF.force[id] overrides a chance (test hooks: 1 = always, 0 = never)
static var stats := {"pierce": 0, "ricochet": 0, "pools": 0, "coats": 0, "chains": 0}
static var mesh: FxAssets.Batch
static var _mat: ShaderMaterial


static func _ensure() -> void:
	if pools.is_empty():
		for i in POOL_CAP:
			pools.append(Pool.new())
		for i in COAT_CAP:
			coats.append(Coat.new())


static func _robots() -> Array:
	if FxEnv.ai != null:
		if FxEnv.ai.has_method("robots"):
			return FxEnv.ai.call("robots")
		var v: Variant = FxEnv.ai.get("robots")
		if v is Array:
			return v
	return []


static func _num(x: float, y: float, z: float, n: float, kind: String) -> void:
	InkFX.damage_number(x, y, z, n, kind)


static func _chance(id: String, p: float) -> bool:
	return FxRand.r() < (float(force[id]) if force.has(id) else p)


static func _fightable(o: Variant) -> bool:
	if o == null or not bool(FxEnv.g(o, "on", true)):
		return false
	var st := str(FxEnv.g(o, "state", ""))
	return st != "pose" and st != "spawn" and not (float(FxEnv.g(o, "rogue", 0.0)) > 0.0)


static func _mid(o: Variant) -> float:
	var v: Variant = FxEnv.vis(str(FxEnv.g(o, "type", "")))
	return float(FxEnv.g(o, "y")) + ((float(v["y0"]) + float(v["y1"])) * 0.5 if v != null else 0.5)


static func _top(o: Variant) -> float:
	var v: Variant = FxEnv.vis(str(FxEnv.g(o, "type", "")))
	return float(FxEnv.g(o, "y")) + (float(v["y1"]) if v != null else 0.9) + 0.22


static func _damage(o: Variant, d: float, opts: Dictionary, on_kill: Callable) -> bool:
	if FxEnv.ai != null and FxEnv.ai.has_method("damage"):
		return bool(FxEnv.ai.call("damage", o, d, opts, on_kill))
	return false


static func _apply_ai() -> void:
	if fx.is_empty() or FxEnv.ai == null:
		return
	FxEnv.s(FxEnv.ai, "rogueChance", force["rogue"] if force.has("rogue") else fx["rogue"])
	FxEnv.s(FxEnv.ai, "rogueTime", fx["rogueTime"])
	FxEnv.s(FxEnv.ai, "rogueDmgMul", fx["rogueDmgMul"])
	FxEnv.s(FxEnv.ai, "rogueHpMul", fx["rogueHpMul"])


## SF.begin(skills)
static func begin(skills: Variant) -> Dictionary:
	_ensure()
	fx = InkSkills.effects(skills if skills != null else {})
	clear()
	ensure_mesh()
	_apply_ai()
	return fx


## SF.refresh(skills): skills changed mid-level (Tab menu); a cloak in progress ends if the skill was refunded
static func refresh(skills: Variant) -> Dictionary:
	fx = InkSkills.effects(skills if skills != null else {})
	if not fx["cloak"]:
		end_cloak()
	_apply_ai()
	return fx


static func hit_mul() -> float:
	return float(fx["dmgMul"]) if not fx.is_empty() else 1.0
static func boom_mul() -> float:
	return float(fx["boomMul"]) if not fx.is_empty() else 1.0
static func dart_mul() -> float:
	return float(fx["dartMul"]) if not fx.is_empty() else 1.0
static func grenade_bonus() -> int:
	return int(fx["grenadeCount"]) if not fx.is_empty() else 0


## Surge Up: a kill sets the boost to the rank's value and restarts its timer; overlapping kills never add up
static func surge_kill() -> void:
	if fx.is_empty() or not (float(fx["surgeMul"]) > 0.0):
		return
	surge_val = maxf(surge_val, float(fx["surgeMul"])) if surge_t > 0.0 else float(fx["surgeMul"])
	surge_t = float(fx["surgeTime"])


static func surge_now() -> float:
	return surge_val if surge_t > 0.0 else 0.0


## SF.shock(r, dps, dur)
static func shock(r: Variant, dps: float, dur: float) -> void:
	InkStatus.apply(r, "shock", dps, dur)


static func _electrify(r: Variant, dmg: float, killed: bool) -> void:
	if fx["shock"] and not killed and bool(FxEnv.g(r, "on", true)) and not (float(FxEnv.g(r, "rogue", 0.0)) > 0.0):
		shock(r, InkSkills.shock_dps(fx, dmg), float(fx["shockTime"]))


# a pierce / ricochet hit on o: damage, number, sparks, Electrify
static func _secondary(o: Variant, d: float, x: float, y: float, z: float, dx: float, dy: float, dz: float, kind: String, on_kill: Callable) -> bool:
	var killed := _damage(o, d, {"kx": dx * 3.0, "kz": dz * 3.0}, on_kill)
	_num(float(FxEnv.g(o, "x")), _top(o), float(FxEnv.g(o, "z")), d, kind)
	Boom.robot_hit(o, x, y, z, dx, dy, dz, "body", killed)
	Sfx.at("hit", Vector3(float(FxEnv.g(o, "x")), 0, float(FxEnv.g(o, "z"))), 0.7, 1.15)
	_electrify(o, d, killed)
	return killed


## SF.onHit(r, dmg, zone, killed, end, onKill, shot): after a bullet landed. r robot, dmg final damage, end the hit
## point (Vector3), shot {ox, oy, oz, dx, dy, dz, t (hit distance), wt (wall distance), def} for the player's own
## bullets (null / empty = secondary)
static func on_hit(r: Variant, dmg: float, _zone: String, killed: bool, end: Vector3, on_kill := Callable(), shot: Variant = null) -> void:
	if fx.is_empty():
		return
	_electrify(r, dmg, killed)
	if not (shot is Dictionary) or (shot as Dictionary).is_empty():
		return
	var ex := end.x
	var ey := end.y
	var ez := end.z
	if float(fx["pierce"]) > 0.0 and _chance("stream", float(fx["pierce"])):
		_pierce(r, dmg, ex, ey, ez, shot, on_kill)
	if float(fx["ricochet"]) > 0.0 and _chance("ricochet", float(fx["ricochet"])):
		_ricochet(r, dmg, ex, ey, ez, shot, on_kill)
	if float(fx["pool"]) > 0.0 and _chance("hazard", float(fx["pool"])):
		add_pool(float(FxEnv.g(r, "x")), float(FxEnv.g(r, "z")), InkSkills.pool_dps(fx, dmg))
	if float(fx["coat"]) > 0.0 and bool(FxEnv.g(r, "on", true)) and not (float(FxEnv.g(r, "rogue", 0.0)) > 0.0) and _chance("hydrate", float(fx["coat"])):
		add_coat(r, InkSkills.coat_dps(fx, dmg))
	if float(fx["chain"]) > 0.0 and chain_cd <= 0.0:
		_chain_reaction(r, ex, ez, on_kill)


# Stream: the bullet carries on past r into whatever robot is behind it (up to the wall it would have hit)
static func _pierce(r: Variant, dmg: float, ex: float, ey: float, ez: float, shot: Dictionary, on_kill: Callable) -> void:
	var rem: float = float(shot["wt"]) - float(shot["t"]) - 0.05
	if rem < 0.3:
		return
	var dx: float = shot["dx"]; var dy: float = shot["dy"]; var dz: float = shot["dz"]
	var sx := ex + dx * 0.05
	var sy := ey + dy * 0.05
	var sz := ez + dz * 0.05
	if FxEnv.ai == null or not FxEnv.ai.has_method("raycast"):
		return
	var h: Variant = FxEnv.ai.call("raycast", sx, sy, sz, dx, dy, dz, rem, r)
	if h == null:
		return
	var o: Variant = FxEnv.g(h, "robot", null)
	var t: float = FxEnv.g(h, "t")
	var hx := sx + dx * t
	var hy := sy + dy * t
	var hz := sz + dz * t
	stats["pierce"] += 1
	Boom.tracer(ex, ey, ez, hx, hy, hz, {"cls": "sniper"})
	_secondary(o, dmg * float(fx["pierceMul"]), hx, hy, hz, dx, dy, dz, "crit", on_kill)
	if FxRand.r() < 0.35:
		Boom.word("POW!", hx, hy + 0.7, hz, 1.2)


# Ricochet: bounce off the hit point into the nearest other robot within range that the hit point can see
static func _ricochet(r: Variant, dmg: float, ex: float, ey: float, ez: float, shot: Dictionary, on_kill: Callable) -> void:
	var best: Variant = null
	var bd: float = float(fx["ricochetRange"]) * float(fx["ricochetRange"])
	for o: Variant in _robots():
		if is_same(o, r) or not _fightable(o):
			continue
		var ox: float = FxEnv.g(o, "x"); var oz: float = FxEnv.g(o, "z")
		var dx := ox - ex
		var dz := oz - ez
		var oy := _mid(o)
		var dy := oy - ey
		var d2 := dx * dx + dy * dy + dz * dz
		if d2 >= bd:
			continue
		if not FxEnv.los(ex, ey, ez, ox, oy, oz):
			continue
		bd = d2; best = o
	if best == null:
		return
	var by := _mid(best)
	var L := sqrt(bd)
	if L == 0.0:
		L = 1.0
	var bx: float = FxEnv.g(best, "x"); var bz: float = FxEnv.g(best, "z")
	stats["ricochet"] += 1
	if Boom.ready:
		Boom.tracer(ex, ey, ez, bx, by, bz, shot.get("def"))
		Boom.sparks(ex, ey, ez, (bx - ex) / L, (by - ey) / L, (bz - ez) / L, 5, 0xFFE15A)
	else:
		InkFX.tracer(ex, ey, ez, bx, by, bz)
	Sfx.at("clank", Vector3(bx, 0, bz), 0.5, 1.8)
	_secondary(best, dmg * float(fx["ricochetFrac"]), bx, by, bz, (bx - ex) / L, (by - ey) / L, (bz - ez) / L, "hit", on_kill)


# ---------------- Hazard: acid pools ----------------
static func add_pool(x: float, z: float, dps: float) -> Pool:
	_ensure()
	var free: Pool = null
	var oldest: Pool = null
	for p in pools:
		if p.on and Vector2(p.x - x, p.z - z).length() < p.R * 1.2:   # tops up a pool already there
			p.t = minf(p.t, 0.25); p.life = float(fx["poolTime"]) + p.t; p.dps = maxf(p.dps, dps)
			return p
		if not p.on and free == null:
			free = p
		if p.on and (oldest == null or p.life - p.t < oldest.life - oldest.t):
			oldest = p
	var q: Pool = free if free != null else oldest
	q.on = true; q.x = x; q.z = z; q.t = 0.0; q.life = float(fx["poolTime"]); q.R = float(fx["poolRadius"]); q.dps = dps; q.tick = TICK; q.puff = 0.0; q.seed = FxRand.r()
	stats["pools"] += 1
	InkFX.puff(x, 0.15, z, 5, ACID, 0.1, 0.3, 2.2, 3.0)
	Sfx.at("sizzle", Vector3(x, 0, z), 0.6)
	return q


static func _update_pools(dt: float) -> void:
	for p in pools:
		if not p.on:
			continue
		p.t += dt
		if p.t >= p.life:
			p.on = false
			continue
		p.tick -= dt; p.puff -= dt
		if p.puff <= 0.0:
			# bubbles rise and pop off the surface
			p.puff = 0.12 + FxRand.r() * 0.16
			var a := FxRand.r() * PI * 2.0
			var rr := sqrt(FxRand.r()) * p.R * 0.75
			InkFX.puff(p.x + cos(a) * rr, 0.06, p.z + sin(a) * rr, 1, ACID_LT if FxRand.r() < 0.6 else ACID, 0.05, 0.13, 0.35, -1.6)
		if p.tick > 0.0 or fx.is_empty():
			continue
		p.tick = TICK
		# ground robots standing in it: acid that keeps burning for poolBurn s after they walk out
		for o: Variant in _robots():
			if not _fightable(o) or float(FxEnv.g(o, "y")) > 0.6:
				continue
			var v: Variant = FxEnv.vis(str(FxEnv.g(o, "type", "")))
			if v != null and bool(v.get("flying", false)):
				continue
			if Vector2(float(FxEnv.g(o, "x")) - p.x, float(FxEnv.g(o, "z")) - p.z).length() > p.R + (float(v["radius"]) * 0.6 if v != null else 0.2):
				continue
			InkStatus.apply(o, "acid", p.dps * TICK / float(fx["poolBurn"]), float(fx["poolBurn"]))


# ---------------- Hydrate: electrified coats ----------------
static func add_coat(r: Variant, dps: float) -> Coat:
	_ensure()
	var free: Coat = null
	for c in coats:
		if c.on and is_same(c.r, r):
			c.t = float(fx["coatTime"]); c.dps = maxf(c.dps, dps)
			FxEnv.s(r, "wet", c.t)
			return c
		if not c.on and free == null:
			free = c
	if free == null:
		return null
	free.on = true; free.r = r; free.t = float(fx["coatTime"]); free.dps = dps; free.tick = 0.05; free.drip = 0.0
	FxEnv.s(r, "wet", free.t)
	stats["coats"] += 1
	var y := _mid(r)
	var rx: float = FxEnv.g(r, "x"); var rz: float = FxEnv.g(r, "z")
	InkFX.puff(rx, y + 0.3, rz, 6, WET, 0.08, 0.22, 2.2, 6.0)
	InkFX.puff(rx, y, rz, 3, 0xFFFDF7, 0.05, 0.12, 2.5, 4.0)
	if Boom.ready:
		Boom.zap(rx, y, rz, 0.7, WET)
	Sfx.at("zap", Vector3(rx, 0, rz), 0.5)
	return free


static func _update_coats(dt: float) -> void:
	for c in coats:
		if not c.on:
			continue
		var r: Variant = c.r
		if r == null or (r is Object and not is_instance_valid(r)) or not bool(FxEnv.g(r, "on", true)) or float(FxEnv.g(r, "rogue", 0.0)) > 0.0:
			if r != null and not (r is Object and not is_instance_valid(r)):
				FxEnv.s(r, "wet", 0.0)
			c.on = false; c.r = null
			continue
		c.t -= dt
		FxEnv.s(r, "wet", maxf(0.0, c.t))
		if c.t <= 0.0:
			c.on = false; c.r = null
			FxEnv.s(r, "wet", 0.0)
			continue
		var v: Variant = FxEnv.vis(str(FxEnv.g(r, "type", "")))
		var rad := float(v["radius"]) if v != null else 0.4
		var rx: float = FxEnv.g(r, "x"); var ry: float = FxEnv.g(r, "y"); var rz: float = FxEnv.g(r, "z")
		var y0 := ry + (float(v["y0"]) if v != null else 0.1)
		var y1 := ry + (float(v["y1"]) if v != null else 0.9)
		c.drip -= dt
		if c.drip <= 0.0:
			# drips run off the body and fall; now and then a little crackle of blue
			c.drip = 0.07 + FxRand.r() * 0.06
			var a := FxRand.r() * PI * 2.0
			var py := y0 + (y1 - y0) * (0.3 + FxRand.r() * 0.7)
			InkFX.puff(rx + cos(a) * rad * 0.85, py, rz + sin(a) * rad * 0.85, 1, WET if FxRand.r() < 0.7 else PALE, 0.05, 0.09, 0.3, 11.0)
			if Boom.ready and FxRand.r() < 0.12:
				var ay := y0 + (y1 - y0) * FxRand.r()
				var by := y0 + (y1 - y0) * FxRand.r()
				Boom.arc(rx + cos(a) * rad, ay, rz + sin(a) * rad, rx - cos(a) * rad, by, rz - sin(a) * rad, WET, 0.09, 0.4)
		c.tick -= dt
		if c.tick > 0.0 or fx.is_empty():
			continue
		c.tick = TICK
		var rmid := (y0 + y1) * 0.5
		for o: Variant in _robots():
			if not _fightable(o):
				continue
			var ox: float = FxEnv.g(o, "x"); var oz: float = FxEnv.g(o, "z")
			var dx := ox - rx
			var dz := oz - rz
			var oy := _mid(o)
			var dy := oy - rmid
			if dx * dx + dy * dy + dz * dz > float(fx["coatRadius"]) * float(fx["coatRadius"]):
				continue
			InkStatus.apply(o, "shock", c.dps * TICK / float(fx["coatBurn"]), float(fx["coatBurn"]))
			if not is_same(o, r) and Boom.ready and FxRand.r() < 0.3:
				Boom.arc(rx, rmid, rz, ox, oy, oz, WET, 0.12, 0.45)   # the charge jumps across


# ---------------- Chain Reaction ----------------
static func _chain_reaction(r: Variant, ex: float, ez: float, on_kill: Callable) -> void:
	var r_on := bool(FxEnv.g(r, "on", true))
	var cx: float = float(FxEnv.g(r, "x")) if r_on else ex
	var cz: float = float(FxEnv.g(r, "z")) if r_on else ez
	var R: float = fx["chainRadius"]
	var others := 0
	var grp: Array = []
	for o: Variant in _robots():
		if not _fightable(o):
			continue
		if Vector2(float(FxEnv.g(o, "x")) - cx, float(FxEnv.g(o, "z")) - cz).length() > R:
			continue
		grp.append(o)
		if not is_same(o, r):
			others += 1
	if others < int(fx["chainMin"]) or not _chance("chain", float(fx["chain"])):
		return
	chain_cd = float(fx["chainCooldown"])
	stats["chains"] += 1
	var hp: Array = []
	var mx: Array = []
	for o: Variant in grp:
		hp.append(float(FxEnv.g(o, "hp")))
		mx.append(float(FxEnv.g(o, "maxHp")))
	var dmg: Array = InkSkills.chain_damage(fx, hp, mx)
	if Boom.ready:
		Boom.chain_burst(cx, cz, R)
		Boom.word("KA-BOOM!", cx, 2.2, cz, 2.2, true)
	Sfx.at("boom", Vector3(cx, 0, cz), 1.0)
	FxEnv.add_trauma(0.3)
	for k in grp.size():
		var o: Variant = grp[k]
		if not bool(FxEnv.g(o, "on", true)) or float(FxEnv.g(o, "rogue", 0.0)) > 0.0:
			continue
		var ox: float = FxEnv.g(o, "x"); var oz: float = FxEnv.g(o, "z")
		var dx := ox - cx
		var dz := oz - cz
		var d := Vector2(dx, dz).length()
		if d == 0.0:
			d = 1.0
		if Boom.ready:
			Boom.explode(ox, _mid(o), oz, str(FxEnv.g(o, "type", "crawler")), 0.7, true)   # a comic blast on every robot of the group
		_num(ox, _top(o), oz, float(dmg[k]), "crit")
		_damage(o, float(dmg[k]), {"stagger": true, "kx": dx / d * 5.0, "kz": dz / d * 5.0}, on_kill)


# ---------------- player side ----------------
## damage the player takes is scaled by this (Tank)
static func hurt_mul() -> float:
	return float(fx["dmgTakenMul"]) if not fx.is_empty() else 1.0


## Healthy (% of max health) + Tank (flat) repair after regenDelay s without damage. p: {alive, lastHurt, health, maxHp}
static func regen(p: Dictionary, dt: float) -> void:
	if fx.is_empty() or not p.get("alive", true) or float(p.get("lastHurt", 0.0)) <= float(fx["regenDelay"]) or float(p["health"]) >= float(p["maxHp"]):
		return
	var r := InkSkills.regen_rate(fx, float(p["maxHp"]))
	if r > 0.0:
		p["health"] = minf(float(p["maxHp"]), float(p["health"]) + r * dt)


# ---------------- Undercover ----------------
static func cloak_state() -> Dictionary:
	var owned: bool = not fx.is_empty() and bool(fx["cloak"])
	return {"owned": owned, "active": cloak_t > 0.0, "t": cloak_t, "cd": cloak_cd, "time": float(fx["cloakTime"]) if not fx.is_empty() else 7.0,
		"cooldown": float(fx["cloakCooldown"]) if not fx.is_empty() else 25.0, "ready": owned and cloak_t <= 0.0 and cloak_cd <= 0.0}


## SF.tryCloak(p). p: {alive, x, z}
static func try_cloak(p: Dictionary) -> bool:
	if fx.is_empty() or not fx["cloak"] or p.is_empty() or not p.get("alive", true):
		return false
	if cloak_t > 0.0 or cloak_cd > 0.0:
		Sfx.play("dry", {"gain": 0.6})
		return false
	cloak_t = float(fx["cloakTime"]); cloak_cd = float(fx["cloakCooldown"])   # the cooldown runs once the cloak wears off
	if FxEnv.ai != null and FxEnv.ai.has_method("cloak"):
		FxEnv.ai.call("cloak", true, float(p["x"]), float(p["z"]))
	InkFX.puff(float(p["x"]), 1.0, float(p["z"]), 10, 0x15121C, 0.2, 0.6, 2.6)
	Sfx.play("shove", {"pitch": 0.5, "gain": 0.9})
	Sfx.play("ui", {"pitch": 0.6})
	return true


static func end_cloak() -> void:
	if cloak_t > 0.0:
		cloak_t = 0.0
		Sfx.play("uiBack", {"pitch": 0.7})
	if FxEnv.ai != null and FxEnv.ai.has_method("cloak") and bool(FxEnv.g(FxEnv.ai, "cloaked", false)):
		FxEnv.ai.call("cloak", false, 0.0, 0.0)


## SF.update(dt, onKill, p)
static func update(dt: float, _on_kill := Callable(), p: Dictionary = {}) -> void:
	if not (dt > 0.0):
		return
	_ensure()
	if cloak_t > 0.0:
		cloak_t -= dt
		if cloak_t <= 0.0 or (not p.is_empty() and not p.get("alive", true)):
			end_cloak()
	elif cloak_cd > 0.0:
		cloak_cd = maxf(0.0, cloak_cd - dt)
	chain_cd = maxf(0.0, chain_cd - dt)
	if surge_t > 0.0:
		surge_t = maxf(0.0, surge_t - dt)
	if not p.is_empty():
		p["surgeMul"] = surge_now()   # player: move speed
	_update_pools(dt)
	_update_coats(dt)


static func clear() -> void:
	_ensure()
	for p in pools:
		p.on = false
	for c in coats:
		if c.r != null and not (c.r is Object and not is_instance_valid(c.r)):
			FxEnv.s(c.r, "wet", 0.0)
		c.on = false; c.r = null
	cloak_t = 0.0; cloak_cd = 0.0; chain_cd = 0.0; surge_t = 0.0; surge_val = 0.0
	if FxEnv.ai != null:
		FxEnv.s(FxEnv.ai, "cloaked", false)
	if mesh != null and is_instance_valid(mesh.node):
		mesh.flush(0)


## SF.acidPool(x, z, dps, life, R): a launcher's Acid rocket: an acid pool of its own size and life, whatever the skills
static func acid_pool(x: float, z: float, dps: float, life := 0.0, R := 0.0) -> Pool:
	if fx.is_empty():
		return null
	var q := add_pool(x, z, dps)
	if life != 0.0:
		q.life = q.t + life
	if R != 0.0:
		q.R = R
	return q


static func active_pools() -> int:
	var n := 0
	for p in pools:
		if p.on:
			n += 1
	return n


static func active_coats() -> int:
	var n := 0
	for c in coats:
		if c.on:
			n += 1
	return n


# ---------------- acid pool decal: one instanced draw, a bubbling comic puddle in a shader ----------------
static func ensure_mesh() -> void:
	if mesh != null and is_instance_valid(mesh.node):
		return
	if not InkFX.ready or not is_instance_valid(InkFX.root):
		return
	_mat = FxAssets.material("fx_pool", {"u_time": 0.0}, false, 2)
	mesh = FxAssets.Batch.new(FxAssets.plane(2, 2, Vector3.ZERO, true), _mat, POOL_CAP, InkFX.root, "AcidPools")


## SF.syncMesh(t): t = the game clock (seconds)
static func sync_mesh(t: float) -> void:
	ensure_mesh()
	if mesh == null:
		return
	var n := 0
	for p in pools:
		if not p.on:
			continue
		var grow := minf(1.0, p.t / 0.22)
		var left := p.life - p.t
		var spread := 0.55 + 0.45 * (1.0 - pow(1.0 - grow, 3.0))
		var alpha := minf(1.0, left / 0.6) * 0.95
		mesh.set_axes(n, p.R, 0, 0, 0, 1, 0, 0, 0, p.R, p.x, 0.03, p.z)
		mesh.set_custom(n, p.seed, alpha, spread, 0.0)
		n += 1
	if n > 0:
		_mat.set_shader_parameter("u_time", t)
	mesh.flush(n)
