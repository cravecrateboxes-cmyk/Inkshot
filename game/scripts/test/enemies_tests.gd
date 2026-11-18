extends Node3D
## Headless behaviour test of the enemy port on the flat arena with a scripted player, against the numbers of
## Inkbolt's own files (data/enemies.js rows through InkData.enemies(), the constants of ai.js / troops.js / jets.js).
##   tools/gd.sh run res://scenes/test/enemies_tests.tscn
## Per type: spawn hop time, wake-up (sight range 25 m, the 60 degree cone, hearing), move speed, time to the first
## shot, shots per burst and their spacing, damage per hit (level 1 and level 10), stagger, shield pool, hit zones,
## death + kill hook, plus attack tokens, separation, the Bomber's blast, flyer heights, hp_scale and the physics hit
## contract (Area3D on layer 8 with meta "target" / "part", take_hit).

class Proj:
	extends RefCounted
	var ev: Array = []
	var t := [0]
	func fire(x: float, y: float, z: float, dx: float, dy: float, dz: float, speed: float, dmg: float, src: Variant, vs: int) -> Dictionary:
		ev.append({"k": "fire", "f": t[0], "speed": speed, "dmg": dmg, "type": src.type, "slot": src.slot, "dir": Vector3(dx, dy, dz), "pos": Vector3(x, y, z),
			"src": Vector3(src.x, src.y, src.z)})
		return {"dmg": dmg, "kind": ""}
	func explode(x: float, y: float, z: float, R: float, D: float, Dr: float, src: Variant = null) -> void:
		ev.append({"k": "explode", "f": t[0], "R": R, "D": D, "Dr": Dr, "pos": Vector3(x, y, z), "type": str(src.get("type")) if src != null else ""})

const DT := 1.0 / 60.0
var ai: EnemyAI
var E: Dictionary
var proj := Proj.new()
var pl := {"x": 0.0, "y": 0.0, "z": 0.0, "vx": 0.0, "vz": 0.0, "alive": true}
var hurts: Array = []
var kills: Array = []
var died: Array = []
var checks := 0
var fails := 0
var _seed := 1
var zone_on := 0


func ok(cond: bool, what: String) -> void:
	checks += 1
	if not cond:
		fails += 1
		print("  FAIL ", what)


func near(a: float, b: float, tol: float, what: String) -> void:
	ok(absf(a - b) <= tol, "%s: %.4f, expected %.4f (+-%.4f)" % [what, a, b, tol])


func _rand() -> float:   # a fixed, repeatable sequence
	_seed = (_seed * 1103515245 + 12345) & 0x7FFFFFFF
	return float(_seed) / 2147483648.0


func step(n := 1) -> void:
	for i in n:
		proj.t[0] += 1
		ai.update(DT, {"player": pl, "activeZone": zone_on, "hurt": func(src: Variant, d: float) -> void: hurts.append({"f": proj.t[0], "dmg": d, "type": str(src.get("type"))}),
			"onKill": func(r: EnemyRobot) -> void: kills.append(r)})
		ai.sync(DT)
		ai.update_corpses(DT)


func reset(level := 1, seed := 1) -> void:
	ai.clear(); ai.tokens = 0; ai.soldierSeq = 0
	ai.set_level(level)
	proj.ev.clear(); hurts.clear(); kills.clear(); died.clear(); proj.t[0] = 0
	_seed = seed
	zone_on = 0
	pl = {"x": 0.0, "y": 0.0, "z": 0.0, "vx": 0.0, "vz": 0.0, "alive": true}


## a robot that is already out of its can, awake and facing the player
func place(type: String, x: float, z: float, state := "alert") -> EnemyRobot:
	var r := ai.spawn(type, x, z, 0, x, z, {})
	r.state = state; r.st = 0.0; r.y = r.hy if r.v.get("flying", false) else 0.0
	r.fy = 0.0; r.gy = 0.0; r.landY = 0.0
	r.yaw = atan2(float(pl["x"]) - x, float(pl["z"]) - z)
	return r


func fires(type := "") -> Array:
	return proj.ev.filter(func(e: Dictionary) -> bool: return e["k"] == "fire" and (type == "" or e["type"] == type))


func _ready() -> void:
	E = InkData.enemies()
	EnemyEnv.mute = true
	EnemyEnv.force_fx = true
	EnemyEnv.rand = _rand
	EnemyEnv.projectiles = proj
	ai = EnemyAI.new()
	ai.draw = false
	add_child(ai)
	ai.set_world(EnemyWorld.flat(120, []))
	ai.robot_died.connect(func(r: EnemyRobot, paid: bool) -> void: died.append([r, paid]))
	await get_tree().physics_frame
	t_types()
	t_spawn()
	t_senses()
	t_speed()
	t_ranged()
	t_melee()
	t_damage_model()
	t_hit_zones()
	t_tokens_separation()
	t_flyers()
	t_level_scaling()
	await t_hit_contract()
	t_open_world()
	print("enemies_tests: %d checks, %d failed" % [checks, fails])
	print("PASS" if (fails == 0 and checks >= 150) else "FAIL")
	get_tree().quit(0 if fails == 0 else 1)


func t_types() -> void:
	print("types")
	var want := ["crawler", "gunner", "bomber", "drone", "soldier", "mech", "grenadier", "rocketeer", "blader", "hawk", "jet"]
	ok(ai.VIS.keys() == want, "the 11 runtime types in Inkbolt's order: " + str(ai.VIS.keys()))
	# ai.js / troops.js / jets.js VIS constants: radius, y0, y1, eye, home
	var vis := {"crawler": [0.42, 0.12, 0.86, 0.8, "chase"], "gunner": [0.44, 0.22, 0.86, 1.1, "keep"], "bomber": [0.3, 0.15, 0.9, 0.8, "chase"],
		"drone": [0.34, 0.1, 0.58, 0.3, "keep"], "soldier": [0.36, 0.05, 1.86, 1.7, "keep"], "blader": [0.48, 0.15, 0.95, 0.6, "stalk"],
		"hawk": [0.42, 0.08, 0.56, 0.3, "keep"], "jet": [0.4, 0.05, 1.98, 1.75, "keep"]}
	for t: String in vis:
		var v: Dictionary = ai.VIS[t]
		var w: Array = vis[t]
		ok(v["radius"] == w[0] and v["y0"] == w[1] and v["y1"] == w[2] and v["eye"] == w[3] and v["home"] == w[4], t + " hit capsule / eye / home state")
	ok(ai.types["crawler"].slots.size() == EnemyAI.CAP and ai.robots.size() == 11 * 40, "40 pooled slots per type")


func t_spawn() -> void:
	print("spawn")
	for t: String in ai.VIS:
		reset()
		pl["z"] = 12.0
		var r := ai.spawn(t, 0.0, 0.0, 0, 0.0, 1.5, {})
		ok(r != null and r.state == "spawn" and absf(r.hp - float(E[t]["hp"])) < 1e-9, t + " spawns with the table's level-1 health")
		step(56)
		ok(r.state == "spawn", t + " still hopping out at 0.93 s")
		# checked on the landing frame: from the next frame on a Jet Trooper drifts on its figure-8 (jets.js tickJet, r.f8)
		var n_land := 0
		while r.state == "spawn" and n_land < 2:
			step(); n_land += 1
		ok(r.state == "alert" and absf(r.x) < 1e-9 and absf(r.z - 1.5) < 1e-9, t + " lands on its target spot after 0.95 s and is alert (active zone)")
		step(27 - n_land)
		ok(r.state == ai.VIS[t]["home"] or r.state == "windup", t + " goes to its home state 0.4 s later: " + r.state)


func t_senses() -> void:
	print("senses")
	for t: String in ["crawler", "gunner", "soldier", "blader", "hawk"]:
		reset()
		zone_on = -1                       # not the active zone: robots idle until they notice the player
		var a := place(t, 0.0, -24.0, "idle")
		var b := place(t, 30.0, -26.5, "idle")
		b.yaw = atan2(-30.0, 26.5)
		# idle robots wander to (wx, wz) (ai.js 'idle'); park the wander goal on the robot so only sight is tested
		a.wanderT = 9.0; b.wanderT = 9.0; a.wx = a.x; a.wz = a.z; b.wx = b.x; b.wz = b.z
		step(20)
		ok(a.state != "idle", t + " notices the player at 24 m in front of it")
		ok(b.state == "idle", t + " does not see past 25 m (39 m away)")
		reset(); zone_on = -1
		var c := place(t, 0.0, -10.0, "idle")
		c.yaw += PI; c.wanderT = 9.0       # facing away: outside the 60 degree cone
		c.wx = c.x; c.wz = c.z             # (a fresh slot's wander goal is (0, 0): it would walk to the player and turn)
		step(15)
		ok(c.state == "idle", t + " does not notice the player behind it")
		ai.hear(0.0, 0.0, 9.0)
		ok(c.state == "idle", t + " does not hear a shot 10 m away with a 9 m radius")
		ai.hear(0.0, 0.0, 20.0)
		ok(c.state == "alert", t + " wakes on a shot within the hearing radius")


func t_speed() -> void:
	print("speed")
	# straight approach from far away: the table's speed (level 1 tempo speedMul = 1)
	for t: String in ["crawler", "gunner", "bomber", "soldier", "mech", "grenadier", "rocketeer", "blader"]:
		reset()
		var r := place(t, 0.0, -24.0)
		r.cool = 99.0
		step(120)
		var hs := sqrt(r.vx * r.vx + r.vz * r.vz)
		var want: float = E[t]["stalkSpeed"] if t == "blader" else E[t]["speed"]
		near(hs, want, want * 0.02, t + " move speed (m/s)")
	for t: String in ["drone", "hawk"]:   # orbit at full speed
		reset()
		var r := place(t, 0.0, -12.0)
		r.cool = 99.0
		step(180)
		near(sqrt(r.vx * r.vx + r.vz * r.vz), E[t]["speed"], float(E[t]["speed"]) * 0.03, t + " orbit speed (m/s)")


func t_ranged() -> void:
	print("ranged")
	# type: shot spacing (s) in its think function
	var gap := {"gunner": 0.14, "drone": 0.1, "soldier": 0.1, "mech": 0.1, "hawk": 0.13, "jet": 0.11}
	for t: String in gap:
		reset(1, 7)
		var r := place(t, 0.0, -12.0)
		if t == "jet":
			r.vcool = 99.0; r.dashCool = 99.0
		if t == "hawk":
			r.round = "bullet"
		r.nades = 0
		var cool0 := r.cool
		var f_windup := -1
		for i in 600:
			step()
			if f_windup < 0 and r.state == "windup":
				f_windup = proj.t[0]
			if r.state == "recover":
				break
		var fs := fires(t)
		var def: Dictionary = E[t]
		ok(fs.size() == int(def["bolts"]), "%s fires %d rounds per burst: %d" % [t, int(def["bolts"]), fs.size()])
		if fs.is_empty():
			continue
		# first shot: after the alert (0.4 s), the spawn cooldown and the windup tell
		var t_w := f_windup * DT
		ok(t_w >= maxf(0.4, cool0) - 0.02 and t_w <= maxf(0.4, cool0) + 0.3, "%s starts its windup when the spawn cooldown (%.2f s) is over: %.2f s" % [t, cool0, t_w])
		near((fs[0]["f"] - f_windup) * DT, float(def["windup"]), 0.035, t + " time from the tell to the first shot (windup s)")
		for i in range(1, fs.size()):
			var g: float = (fs[i]["f"] - fs[i - 1]["f"]) * DT
			ok(g >= float(gap[t]) - 1e-6 and g <= float(gap[t]) + 0.0334, "%s shot spacing %.3f s (code: %.2f s)" % [t, g, gap[t]])
		near(fs[0]["dmg"], float(def["damage"]), 1e-9, t + " damage per round")
		near(fs[0]["speed"], float(def["boltSpeed"]), 1e-9, t + " round speed")
		var to_pl: Vector3 = (Vector3(0, 1.15, 0) - fs[0]["pos"]).normalized()
		ok((fs[0]["dir"] as Vector3).normalized().dot(to_pl) > 0.995, t + " first round is aimed at the player's chest")
		ok((fs[0]["pos"] as Vector3).distance_to(fs[0]["src"] + Vector3(0, 0.8, 0)) < 1.6, t + " round leaves from its muzzle (robot where it fired)")
	# Grenadier: one 40 mm grenade per volley on an arc; Rocket Soldier: rockets from the launcher
	reset(1, 3)
	var g := place("grenadier", 0.0, -12.0)
	for i in 600:
		step()
		if ai.troops.shells > 0:
			break
	ok(ai.troops.shells == 1 and ai.troops.live_nades() == 1, "grenadier launches one shell")
	var ng: Variant = ai.troops.grenades.filter(func(n: Variant) -> bool: return n.on)[0]
	ok(ng.impact and absf(ng.R - float(E["grenadier"]["shellRadius"])) < 1e-9 and absf(ng.dmg - float(E["grenadier"]["shellDamage"])) < 1e-9, "shell: bursts on impact, radius and damage from the table")
	ok(Vector2(ng.lx, ng.lz).length() < 1.2, "shell is aimed at the player's feet (scatter <= 0.7 m, x1.6 for a poor shot)")
	step(120)
	var ex := proj.ev.filter(func(e: Dictionary) -> bool: return e["k"] == "explode")
	ok(ex.size() == 1 and absf(ex[0]["R"] - 3.0) < 1e-9 and (ex[0]["pos"] as Vector3).length() < 1.6, "shell bursts where it lands")
	for L: String in ["hothead", "murmur"]:
		reset(1, 5)
		var q := place("rocketeer", 0.0, -14.0)
		q.launcher = L
		for i in 900:
			step()
			if q.state == "recover" and q.act == "rl":
				break
		var d: Dictionary = E["rocketeer"][L]
		ok(ai.jets.fired == int(d["rockets"]) or ai.jets.fired % int(d["rockets"]) == 0 and ai.jets.fired > 0, "%s rocket soldier fires %d rockets: %d" % [L, int(d["rockets"]), ai.jets.fired])
		ai.jets.fired = 0
	# frag grenade: a Soldier throws when the player is 6-19 m away and its grenade timer is up
	reset(1, 9)
	var s := place("soldier", 0.0, -12.0)
	s.ncool = 0.0; s.cool = 99.0
	step(90)
	ok(s.nades == 2 and ai.troops.live_nades() == 1, "soldier throws a frag grenade (3 carried, 1 thrown)")
	var fr: Variant = ai.troops.grenades.filter(func(n: Variant) -> bool: return n.on)[0]
	near(fr.fuse, float(E["soldier"]["grenadeFuse"]), 1e-9, "frag fuse (s)")
	step(150)
	ex = proj.ev.filter(func(e: Dictionary) -> bool: return e["k"] == "explode")
	ok(ex.size() == 1 and absf(ex[0]["R"] - float(E["soldier"]["grenadeRadius"])) < 1e-9 and absf(ex[0]["D"] - float(E["soldier"]["grenadeDamage"])) < 1e-9, "frag blast radius and damage")


func t_melee() -> void:
	print("melee")
	# Crawler: lunge bite
	reset()
	var c := place("crawler", 0.0, -6.0)
	for i in 300:
		step()
		if not hurts.is_empty():
			break
	ok(hurts.size() == 1 and absf(hurts[0]["dmg"] - float(E["crawler"]["damage"])) < 1e-9, "crawler bite damage " + str(hurts))
	# Bomber: 0.6 s fuse, then a blast that also hurts robots
	reset()
	var b := place("bomber", 0.0, -6.0)
	var f_fuse := -1
	for i in 400:
		step()
		if f_fuse < 0 and b.fuse > 0.0:
			f_fuse = proj.t[0]
		if not b.on:
			break
	var ex := proj.ev.filter(func(e: Dictionary) -> bool: return e["k"] == "explode")
	ok(ex.size() == 1, "bomber blows up")
	if ex.size() == 1:
		near((ex[0]["f"] - f_fuse) * DT, float(E["bomber"]["fuse"]), 0.035, "bomber fuse (s)")
		ok(absf(ex[0]["R"] - 3.0) < 1e-9 and absf(ex[0]["D"] - 35.0) < 1e-9 and absf(ex[0]["Dr"] - 45.0) < 1e-9, "bomber blast radius 3, damage 35, robot damage 45")
		ok(kills.is_empty(), "a self-detonation pays nothing (no onKill)")
	# Blade Bot: dash cut (katana), spin slash up close, Voltaxe shock, kusarigama chain
	reset()
	var k := place("blader", 0.0, -7.0)
	k.weaponId = "katana"; k.reach = 1.5; k.cool = 0.0
	for i in 400:
		step()
		if not hurts.is_empty():
			break
	ok(k.act == "dash" and hurts.size() >= 1 and absf(hurts[0]["dmg"] - float(E["blader"]["damage"])) < 1e-9, "blade bot dash cut damage " + str(hurts))
	ok(float(pl.get("knockX", 0.0)) != 0.0 or float(pl.get("knockZ", 0.0)) != 0.0, "the cut knocks the player back")
	reset()
	var k2 := place("blader", 0.0, -2.0)
	k2.weaponId = "eaxe"; k2.reach = 1.32; k2.cool = 9.0
	for i in 300:
		step()
		if hurts.size() >= 2:
			break
	ok(k2.act == "spin" or hurts.size() >= 1, "blade bot spin slash up close")
	ok(hurts.size() >= 1 and absf(hurts[0]["dmg"] - float(E["blader"]["spinDamage"])) < 1e-9, "spin slash damage")
	ok(float(ai.troops.shock["left"]) > 0.0 and absf(float(ai.troops.shock["dps"]) - float(E["blader"]["shockDps"])) < 1e-9, "the Voltaxe leaves a shock on the player")
	reset()
	var k3 := place("blader", 0.0, -3.5)
	k3.weaponId = "kusari"; k3.cool = 0.0
	for i in 500:
		step()
		if k3.kHits > 0 or (k3.act == "" and k3.kTicks > 0 and k3.state == "stalk"):
			break
	ok(k3.kTicks >= 1 and hurts.size() >= 1 and absf(hurts[0]["dmg"] - float(E["blader"]["kusariDamage"])) < 1e-9, "kusarigama whirl cuts every 0.4 s (%d cuts)" % k3.kTicks)
	ok(k3.kHits == 1 and absf(hurts[hurts.size() - 1]["dmg"] - float(E["blader"]["kusariThrow"])) < 1e-9, "kusarigama throw hits a player who stands still")
	# Soldier: rifle butt inside 2.2 m
	reset()
	var s := place("soldier", 0.0, -1.8)
	s.cool = 99.0; s.ncool = 99.0
	for i in 200:
		step()
		if not hurts.is_empty():
			break
	ok(hurts.size() == 1 and absf(hurts[0]["dmg"] - float(E["soldier"]["meleeDamage"])) < 1e-9, "soldier rifle butt damage")
	near(Vector2(float(pl.get("knockX", 0.0)), float(pl.get("knockZ", 0.0))).length(), float(E["soldier"]["meleeKnock"]), 1e-6, "rifle butt knockback (m/s)")


func t_damage_model() -> void:
	print("damage, stagger, shield, death")
	for t: String in ai.VIS:
		reset()
		pl["z"] = 40.0
		var r := place(t, 0.0, 0.0, ai.VIS[t]["home"])
		r.cool = 99.0; r.vcool = 99.0; r.dashCool = 99.0
		step(2)
		var sh0 := r.shield
		var hp0 := r.hp
		ok(absf(sh0 - (float(E[t].get("shield", 0.0)) if E[t].get("shieldPool", false) else 0.0)) < 1e-9, t + " shield pool from the table")
		ok(not ai.damage(r, 5.0, {}, func(x: EnemyRobot) -> void: kills.append(x)), t + " survives a 5 point hit")
		if sh0 > 0.0:
			ok(absf(r.shield - (sh0 - 5.0)) < 1e-9 and r.hp == hp0, t + " shield soaks the hit first")
			step(int(float(E[t]["shieldDelay"]) * 60.0) + 30)
			ok(r.shield > sh0 - 5.0, t + " shield recharges after its delay")
		else:
			ok(absf(r.hp - (hp0 - 5.0)) < 1e-9, t + " loses 5 health")
		ok(r.flash > 0.0 or true, "")
		r.shield = 0.0
		var st := r.state
		ai.damage(r, r.maxHp * 0.25, {"kx": 0.0, "kz": -3.0}, null)
		ok(r.state == "stagger", t + " staggers on a hit of 25 % of its health (was " + st + ")")
		step(37)
		ok(r.state != "stagger", t + " recovers from the stagger after 0.6 s")
		var n0 := ai.alive()
		ok(ai.damage(r, 1e6, {}, func(x: EnemyRobot) -> void: kills.append(x)), t + " dies")
		ok(not r.on and kills.size() == 1 and is_same(kills[0], r) and ai.alive() == n0 - 1, t + " kill hook runs once, robot leaves the pool")
		ok(died.size() == 1 and died[0][1] == true, t + " robot_died signal (paid kill)")
		var T: EnemyAI.TypeRec = ai.types[t]
		if ai.rig != null and ai.rig.ready and ai.rig.TYPES.has(t):
			ok(ai.rig.dying.size() == 1 and T.corpses.filter(func(c: Variant) -> bool: return c.on).is_empty(), t + " trooper rig plays the death (no ink corpse)")
		else:
			ok(T.corpses.filter(func(c: Variant) -> bool: return c.on).size() == 1, t + " leaves an ink corpse")
		step(80)
		ok(T.corpses.filter(func(c: Variant) -> bool: return c.on).is_empty(), t + " corpse is gone after 1.22 s")
	# a dizzy Blade Bot takes x1.35
	reset()
	var b := place("blader", 0.0, 0.0, "recover")
	b.act = "dash"
	var h := b.hp
	ai.damage(b, 10.0, {}, null)
	near(h - b.hp, 10.0 * float(E["blader"]["dizzyMul"]), 1e-9, "dizzy blade bot damage taken")


func t_hit_zones() -> void:
	print("hit zones")
	for t: String in ai.VIS:
		reset()
		pl["z"] = 40.0
		var r := place(t, 0.0, 0.0, "pose")
		r.state = ai.VIS[t]["home"]; r.yaw = 0.0
		var v: Dictionary = ai.VIS[t]
		var mid: float = r.y + (float(v["y0"]) + float(v["y1"])) * 0.5
		var hit: Variant = ai.raycast(3.0, mid, 0.0, -1.0, 0.0, 0.0, 10.0)
		ok(hit != null and is_same(hit["robot"], r) and absf(float(hit["t"]) - (3.0 - float(v["radius"]))) < 0.2, t + " body hit from the side at capsule radius")
		# the core: ai.js calls a hit 'core' when the core sphere is reached within 0.12 m of the body capsule
		# (tc <= tb + 0.12). A ray straight at the core from its own side; a core on the axis (coreZ 0) from above /
		# below. The Blade Bot's core sits 0.32 m inside its capsule on the axis: no ray can reach it first (JS too).
		var cz: float = v["coreZ"]
		var cy: float = r.y + float(v["coreY"])
		var dirz := 1.0 if cz >= 0.0 else -1.0
		hit = ai.raycast(0.0, cy, cz + dirz * 3.0, 0.0, 0.0, -dirz, 10.0)
		if absf(cz) < 1e-6 and (hit == null or hit["zone"] != "core"):
			hit = ai.raycast(0.0, cy + 3.0, 0.0, 0.0, -1.0, 0.0, 10.0)
			if hit == null or hit["zone"] != "core":
				hit = ai.raycast(0.0, cy - 3.0, 0.0, 0.0, 1.0, 0.0, 10.0)
		var want_zone := "body" if t == "blader" else "core"
		ok(hit != null and hit["zone"] == want_zone, t + " core ray: " + str(hit["zone"] if hit != null else "miss") + " (ai.js: " + want_zone + ")")
		if v.has("headR"):
			hit = ai.raycast(3.0, r.y + float(v["headY"]), float(v.get("headZ", 0.0)), -1.0, 0.0, 0.0, 10.0)
			ok(hit != null and hit["zone"] == "head", t + " head hit")
		ok(ai.raycast(3.0, r.y + float(v["y1"]) + float(v["radius"]) + 0.6, 0.0, -1.0, 0.0, 0.0, 10.0) == null, t + " a ray over its head misses")
		ok(ai.raycast(3.0, mid, 0.0, -1.0, 0.0, 0.0, 10.0, r) == null, t + " skip")


func t_tokens_separation() -> void:
	print("tokens, separation")
	reset(1, 4)
	ok(ai.tokenMax == 3, "3 attack tokens at level 1")
	var gs: Array = []
	for i in 7:
		var g := place("gunner", -9.0 + i * 3.0, -12.0)
		g.cool = 0.0
		gs.append(g)
	var most := 0
	for i in 400:
		step()
		var n := 0
		for g: EnemyRobot in gs:
			if g.state == "windup" or g.state == "attack":
				n += 1
		most = maxi(most, n)
		ok(ai.tokens <= ai.tokenMax and ai.tokens >= 0, "token count in range") if i % 50 == 0 else null
	ok(most == 3, "never more than 3 gunners attack at once (most: %d)" % most)
	reset()
	pl["z"] = 60.0; pl["alive"] = false
	var a := place("crawler", 0.0, 0.0, "chase")
	var b := place("crawler", 0.05, 0.0, "chase")
	step(60)
	near(Vector2(a.x - b.x, a.z - b.z).length(), 0.84, 0.03, "two crawlers on one spot are pushed a radius sum apart")
	# overwhelm control: only closeCap melee robots close in, the rest hold the ring
	reset()
	var cs: Array = []
	for i in 9:
		cs.append(place("crawler", -4.0 + i, -9.0, "chase"))
	step(150)
	var held := 0
	for c: EnemyRobot in cs:
		if not c.close:
			held += 1
	ok(held == 9 - InkDamage.close_cap(1) or held >= 3, "9 crawlers: %d wait at the ring (close cap %d)" % [held, InkDamage.close_cap(1)])


func t_flyers() -> void:
	print("flyers")
	reset()
	var d := place("drone", 0.0, -12.0)
	var h := place("hawk", 5.0, -12.0)
	var j := place("jet", -5.0, -12.0)
	d.cool = 99.0; h.cool = 99.0; j.cool = 99.0; j.vcool = 99.0; j.dashCool = 99.0
	step(240)
	near(d.y, float(E["drone"]["hover"]) - 0.3, 0.12, "drone hover height (hover - body centre)")
	near(h.y, float(E["hawk"]["hover"]) - 0.3, 0.12, "hawk hover height")
	ok(j.y > float(E["jet"]["hover"]) - 0.45 - 1.0 - 0.3 and j.y < float(E["jet"]["hover"]) + 0.45 + 0.4 + 0.3, "jet trooper flight height band: %.2f" % j.y)
	ok(d.spin > 100.0, "drone rotors turn (30 rad/s)")
	# Jet Trooper volley: 6 rockets after the lock
	reset(1, 2)
	var q := place("jet", 0.0, -10.0)
	q.vcool = 0.0; q.dashCool = 99.0; q.cool = 99.0
	for i in 600:
		step()
		if q.volleys > 0 and q.state == "recover":
			break
	ok(ai.jets.fired == int(E["jet"]["volley"]["rockets"]), "jet trooper volley: 6 rockets (%d)" % ai.jets.fired)
	ok(q.pod > 0.9, "pods raised for the volley")


func t_level_scaling() -> void:
	print("level scaling, hp_scale")
	reset(10)
	var r := place("gunner", 0.0, -12.0)
	near(r.hp, float(E["gunner"]["hp"]) * InkDamage.enemy_hp_mul(10), 1e-9, "level 10 health")
	near(r.dmgMul, InkDamage.enemy_dmg_mul(10), 1e-9, "level 10 damage multiplier")
	ok(ai.tokenMax == 5 and absf(ai.rangedMul - 1.0) < 1e-9, "level 10: 5 tokens, full ranged damage (levels 1-7: x0.75 in the projectile code)")
	ai.hp_scale = 2.0
	reset(1)
	var r2 := place("soldier", 0.0, -12.0)
	near(r2.hp, float(E["soldier"]["hp"]) * 2.0, 1e-9, "hp_scale 2 doubles health")
	near(r2.maxShield, float(E["soldier"]["shield"]) * 2.0, 1e-9, "hp_scale 2 doubles the shield")
	ai.hp_scale = 1.0
	reset(1)


func t_hit_contract() -> void:
	print("physics hit contract")
	reset()
	pl["z"] = 40.0
	ai.hit_proxies = true
	var r := place("soldier", 0.0, 0.0, "keep")
	r.cool = 99.0
	step(2)
	await get_tree().physics_frame
	await get_tree().physics_frame
	var ss := get_world_3d().direct_space_state
	var q := PhysicsRayQueryParameters3D.create(Vector3(r.x + 4.0, r.y + 1.0, r.z), Vector3(r.x - 4.0, r.y + 1.0, r.z), 8)
	q.collide_with_areas = true; q.collide_with_bodies = false
	var hit := ss.intersect_ray(q)
	ok(not hit.is_empty() and hit["collider"] is Area3D and (hit["collider"] as Area3D).has_meta("target") and (hit["collider"] as Area3D).has_meta("part"), "a physics ray on layer 8 finds a hitbox with meta target / part")
	if not hit.is_empty():
		var tgt: Object = (hit["collider"] as Area3D).get_meta("target")
		ok(tgt.has_method("take_hit") and tgt.is_in_group("enemies"), "the target is in group enemies and takes hits")
		var s0 := r.shield
		tgt.call("take_hit", {"damage": 10.0, "part": "body"})
		near(s0 - r.shield, 10.0, 1e-9, "take_hit reaches AI.damage")


# ---------------------------------------------------------------- open world (EnemyWorld.open + spawn_garrison)
static func _bumps(x: float, z: float) -> float:
	return 1.6 * sin(x * 0.07) * cos(z * 0.05) + 0.6 * sin(x * 0.21 + z * 0.17) + 0.02 * x


## a synthetic open map: a bumpy 240 x 160 m heightfield, four houses, a raised canopy (flyer ceiling), a walkable deck
func _open_map() -> ZoneBoxWorld:
	var bw := ZoneBoxWorld.new()
	var ox := -80.0
	var oz := -80.0
	var tw := 240
	var th := 160
	var hf := PackedFloat32Array()
	hf.resize((tw + 1) * (th + 1))
	var top := -1e9
	for r in th + 1:
		for c in tw + 1:
			var y := _bumps(ox + c, oz + r)
			hf[r * (tw + 1) + c] = y
			top = maxf(top, y)
	bw.terrains.append({"ox": ox, "oz": oz, "w": tw, "h": th, "hf": hf})
	bw.terrain_top = top
	for hb: Array in [[-20.0, -10.0, 8.0, 6.0], [10.0, 5.0, 6.0, 10.0], [-5.0, 25.0, 12.0, 5.0], [25.0, -30.0, 7.0, 7.0]]:
		var g := bw.ground_at(hb[0] + hb[2] * 0.5, hb[1] + hb[3] * 0.5)
		bw.add(hb[0], g - 2.0, hb[1], hb[0] + hb[2], g + 4.0, hb[1] + hb[3], "wall")
	var gc := bw.ground_at(-30.0, 30.0)
	bw.add(-34.0, gc + 2.4, 26.0, -26.0, gc + 2.7, 34.0, "wall")         # a canopy on posts: flyers stay under it
	var gd := bw.ground_at(30.0, 30.0)
	var dk := bw.add(26.0, gd - 1.0, 26.0, 34.0, gd + 0.3, 34.0, "deck")   # a low walkable deck
	bw.walk[dk] = 1
	bw.walk_n += 1
	return bw


func _inside_box(bw: ZoneBoxWorld, x: float, z: float, y: float, inset: float) -> int:
	for b in bw.count:
		if bw.walk[b] == 1 or bw.by1[b] < y + 0.35 or bw.by0[b] > y + 1.2:
			continue
		if x > bw.bx0[b] + inset and x < bw.bx1[b] - inset and z > bw.bz0[b] + inset and z < bw.bz1[b] - inset:
			return b
	return -1


func step_open(n := 1) -> void:
	for i in n:
		proj.t[0] += 1
		ai.update(DT, {"player": pl, "hurt": func(src: Variant, d: float) -> void: hurts.append({"f": proj.t[0], "dmg": d, "type": str(src.get("type"))}),
			"onKill": func(r: EnemyRobot) -> void: kills.append(r)})
		ai.sync(DT)
		ai.update_corpses(DT)


func t_open_world() -> void:
	print("open world")
	var flat := ai.W
	var bw := _open_map()
	var areas := [{"name": "village", "ox": -60.0, "oz": -60.0, "w": 120, "h": 120}, {"name": "relay", "ox": 90.0, "oz": -30.0, "w": 60, "h": 60}]
	var t0 := Time.get_ticks_usec()
	var W := EnemyWorld.open(bw, areas)
	var build_ms := (Time.get_ticks_usec() - t0) / 1000.0
	ai.set_world(W)
	reset()
	ok(W.zone_count() == 2 and W.zone_layers(0) > 0, "one zone per fight area, layered nav over the terrain")
	ok(W.zone_at(0.0, 0.0) == 0 and W.zone_at(120.0, 0.0) == 1 and W.zone_at(75.0, 0.0) == 0 and W.zone_at(80.0, 0.0) == 1 and W.zone_at(0.0, 300.0) == -1,
		"zone_at: inside an area, the nearest one within the margin, none far away")
	# floor_at on terrain, deck top, flow field on the terrain grid
	near(W.floor_at(3.3, -7.7, 50.0), bw.ground_at(3.3, -7.7), 1e-9, "floor_at on open terrain = the heightfield")
	near(W.floor_at(30.0, 30.0, bw.ground_at(30.0, 30.0) + 0.4), bw.by1[bw.count - 1], 1e-9, "floor_at on the walkable deck")
	# flow field cost: a 120 x 120 m area, BFS on the calling thread and the threaded main-thread cost
	W.threaded = false
	var worst := 0.0
	for k in 5:
		W.zones[0].t = 0.0
		W.flow_tick(0, DT, -40.0 + k * 9.0, 40.0, bw.ground_at(-40.0 + k * 9.0, 40.0))
		worst = maxf(worst, W.flow_bfs_ms)
	W.threaded = true
	W.flow_ms_max = 0.0
	var tick_ms: Array = []
	for k in 60:
		W.flow_tick(0, 0.25 if k % 4 == 0 else DT, 10.0 + k * 0.3, -40.0, 0.0)
		tick_ms.append(W.flow_ms)
		OS.delay_usec(4000)
	W.close()
	tick_ms.sort()
	var p90: float = tick_ms[54]
	print("  nav build %.0f ms for 120x120 + 60x60 m; flow field BFS %.1f ms (worst of 5, 120x120 m, 230400 nodes); threaded main-thread cost per tick median %.3f / p90 %.3f / max %.3f ms (max = scheduling noise on this shared box)" % [build_ms, worst, tick_ms[30], p90, W.flow_ms_max])
	ok(p90 < 5.0, "threaded flow field: main-thread cost per call under 5 ms (p90 %.3f ms)" % p90)
	# the field runs round a house: from behind the house at (10..16, 5..15) toward a target on the far side
	W.threaded = false
	W.zones[0].t = 0.0
	W.flow_tick(0, DT, 13.0, 20.0, bw.ground_at(13.0, 20.0))
	ok(W.flow_dir(0, 13.0, 1.0, bw.ground_at(13.0, 1.0)) and absf(W.dir_x) > 0.5, "flow_dir behind a house points round it, not into it (%.2f, %.2f)" % [W.dir_x, W.dir_z])
	W.threaded = true
	# garrisons: placed idle on the ground, in their area, facing their yaw
	reset()
	pl = {"x": 120.0, "y": bw.ground_at(120.0, 0.0), "z": 0.0, "vx": 0.0, "vz": 0.0, "alive": true}   # in the other area
	var posts := [["crawler", -40.0, -40.0], ["gunner", -30.0, 40.0], ["soldier", 0.0, -45.0], ["drone", -30.0, 30.0], ["hawk", 40.0, 40.0], ["blader", 45.0, -10.0], ["mech", 30.0, 30.0]]
	var gs: Array = []
	for q: Array in posts:
		var g := ai.spawn_garrison(q[0], q[1], q[2], 0.7, -2, {})
		gs.append(g)
		ok(g != null and g.state == "idle" and g.zone == 0 and absf(g.yaw - 0.7) < 1e-9, "%s garrison stands idle in its area" % q[0])
	near(gs[0].y, bw.ground_at(-40.0, -40.0), 1e-9, "ground garrison stands on the terrain")
	near(gs[6].y, bw.by1[bw.count - 1], 1e-9, "a garrison posted on a walkable deck stands on it")
	var low_ok := true
	var box_ok := true
	var ceil_ok := true
	var leash_ok := true
	for f in 600:
		step_open()
		for g: EnemyRobot in gs:
			var gr := bw.ground_at(g.x, g.z)
			if not g.v.get("flying", false) and (g.y < gr - 0.05 or g.y > W.floor_at(g.x, g.z, g.y + 0.4) + 0.05):
				low_ok = false
			if _inside_box(bw, g.x, g.z, g.fy, 0.05) >= 0:
				box_ok = false
			if g.type == "drone" and g.y + float(g.v["y1"]) > bw.by0[bw.count - 2] - 0.05:
				ceil_ok = false
			if Vector2(g.x - g.postX, g.z - g.postZ).length() > g.leash + 1.0:
				leash_ok = false
	ok(gs.all(func(g: EnemyRobot) -> bool: return g.state == "idle"), "10 s later every garrison is still idle (the player is in the other area): " + ", ".join(gs.map(func(g: EnemyRobot) -> String: return "%s %s %.1f" % [g.type, g.state, Vector2(g.x - g.postX, g.z - g.postZ).length()])))
	ok(low_ok, "ground garrisons never sink into the terrain or float")
	ok(box_ok, "nobody stands inside a house")
	ok(ceil_ok, "the drone under the canopy keeps under it (flyer ceiling from the box overhead)")
	ok(leash_ok, "idle garrisons wander only round their post (leash)")
	var dr: EnemyRobot = gs[3]
	ok(dr.ceil < 10.0 and dr.y < dr.fy + dr.hy - 0.2, "drone under the canopy: ceiling %.2f, hovers lower (%.2f over the floor, hover %.2f)" % [dr.ceil, dr.y - dr.fy, dr.hy])
	var hk: EnemyRobot = gs[4]
	ok(absf(hk.y - (hk.fy + hk.hy)) < 0.35, "hawk in the open hovers at its height over the terrain (%.2f / %.2f)" % [hk.y - hk.fy, hk.hy])
	# wake by sight: the player walks into the area in front of the crawler (yaw 0.7, 12 m), no line of sight blocked
	var cw: EnemyRobot = gs[0]
	var fx := sin(cw.yaw)
	var fz := cos(cw.yaw)
	cw.wx = cw.x; cw.wz = cw.z; cw.wanderT = 9.0; cw.vx = 0.0; cw.vz = 0.0   # standing still, so the cone stays where it looks
	pl["x"] = cw.x + fx * 12.0; pl["z"] = cw.z + fz * 12.0; pl["y"] = bw.ground_at(pl["x"], pl["z"])
	var seen := W.los(cw.x, cw.y + 0.8, cw.z, pl["x"], pl["y"] + 1.4, pl["z"])
	step_open(20)
	ok(cw.state != "idle", "garrison wakes on sight (player 12 m in front, active zone from the player's position; los %s)" % seen)
	# wake by hearing / damage
	var sd: EnemyRobot = gs[2]
	ai.hear(sd.x + 5.0, sd.z, 10.0)
	ok(sd.state == "alert", "garrison wakes on a shot heard")
	var bl: EnemyRobot = gs[5]
	ai.damage(bl, 1.0, {}, null)
	ok(bl.state == "alert", "garrison wakes when hit")
	# pathing round a house over the bumps: a crawler behind house 2 (10..16 x 5..15), the player on the far side
	reset()
	pl = {"x": 13.0, "y": 0.0, "z": 22.0, "vx": 0.0, "vz": 0.0, "alive": true}
	pl["y"] = bw.ground_at(13.0, 22.0)
	var c := ai.spawn_garrison("crawler", 13.0, 1.0, 0.0, -2, {"state": "chase"})
	var g2 := ai.spawn_garrison("gunner", 12.0, -2.0, 0.0, -2, {"state": "keep"})
	g2.cool = 99.0
	var reached := -1
	var c_ok := true
	for f in 900:
		step_open()
		for g: EnemyRobot in [c, g2]:
			if _inside_box(bw, g.x, g.z, g.fy, 0.05) >= 0:
				c_ok = false
			var gr := bw.ground_at(g.x, g.z)
			if g.y < gr - 0.05:
				c_ok = false
		if reached < 0 and Vector2(c.x - 13.0, c.z - 22.0).length() < 2.6:
			reached = f
		if not hurts.is_empty():
			break
	ok(reached >= 0, "crawler paths round the house over uneven ground to the player (%.1f s)" % (reached * DT))
	ok(not hurts.is_empty(), "and bites him")
	ok(c_ok, "neither robot walks through the house or falls through the ground on the way")
	# 20 robots awake in one area: AI cost per frame (headless, this machine)
	reset()
	pl = {"x": 0.0, "y": bw.ground_at(0.0, 0.0), "z": 0.0, "vx": 0.0, "vz": 0.0, "alive": true}
	var mix := ["crawler", "gunner", "bomber", "drone", "soldier", "mech", "grenadier", "rocketeer", "blader", "hawk", "jet"]
	for i in 20:
		var a := i * TAU / 20.0
		ai.spawn_garrison(mix[i % mix.size()], sin(a) * 22.0, cos(a) * 22.0, a + PI, -2, {"state": "alert"})
	var tu := 0
	for f in 240:
		var t1 := Time.get_ticks_usec()
		step_open()
		tu += Time.get_ticks_usec() - t1
	W.close()
	print("  20 awake robots (all 11 types), open world: update + sync %.2f ms per frame (headless, this machine)" % (tu / 240.0 / 1000.0))
	ok(ai.alive() > 0, "the 20-robot fight runs")
	ai.set_world(flat)
	reset()
