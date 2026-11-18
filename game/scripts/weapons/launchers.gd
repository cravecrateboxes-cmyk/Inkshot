class_name InkLaunchers
extends Node3D
## Port of Inkbolt Source/src/game/launchers.js (IB.Launchers): the RL-3 Hothead (elemental rockets) and the ML-6
## Murmur (homing salvo), their rockets in flight, blasts, lock-on brackets, the rocket ammo pool and the rocket ammo
## director. Tables: data/inkbolt/weapons.json (hothead, murmur, LAUNCHER_ELEMENTS); rules: InkGunLevel.
##   start_level(plan_zones)                 pools; rocket pool from slot.rockets, magazines loaded from it
##   fire(def, cam, spread)                  weapons.gd _fire for fire 'rocket' (one rocket, or one salvo)
##   torpedo(gun_def, cam, spread)           the Torpedo skill: the last round of a magazine
##   update(dt, ctx)                         fixed step: flight, homing, impacts, blasts. ctx: {player, onKill}
##   sync(dt, t)                             render: rocket meshes, trails, lock brackets, crates, canister glow
##   on_kill(robot)                          rocket crates (soldiers; bladers at a quarter of the weight)
##   mag_of(def) / total() / on_acquire(id, is_new) / radar() / compute_locks(def, cam)
## Rocket ammo: ws.ammo.rocket is the spare pool (every launcher's reserve); slot.rockets saves the total (spare +
## loaded). Normal ammo boxes and respawns never refill rockets: only rocket crates do.

const ROCKET_CAP := 32
const CRATE_CAP := 6
const LOCK_CAP := 5
const BOMB_CAP := 12
const PLAYER_R := 0.35
const PLAYER_H := 1.7
const THREAT := {"soldier": 0.25, "grenadier": 0.25, "rocketeer": 0.25, "jet": 0.2, "mech": 0.2, "hawk": 0.15, "bruiser": 0.25, "blader": 0.15, "bomber": 0.2, "shieldbot": 0.1}
const TORPEDO := {"id": "torpedo", "name": "Torpedo", "damage": 0.0, "splash": 0.0, "radius": 4.5, "exponent": 0.7, "speed": 34.0, "life": 2.2, "turn": 0.0, "knockback": 8.0, "slow": 0.25, "slowTime": 5.0}
const TORPEDO_EL := {"id": "torpedo", "name": "", "color": "#5FE3FF", "splashMul": 1.0, "radiusMul": 1.15}

var W: InkWeapons
var ws: Dictionary = {}            ## G.ws
var slot: Dictionary = {}          ## G.slot (upgrades, rockets, arsenal)
var bank: Dictionary = {}          ## G.bank
var game_player: Dictionary = {}   ## G.player as the weapons read it: x, y, z, alive, sprinting
var run_time := 0.0                ## G.run.time
var plan_level := 1
var mode_play := true
var rand: Callable = func() -> float: return randf()
var rockets: Array = []
var crates: Array = []
var locks: Array = []
var salvo: Array = []
var bomblets: Array = []
var used: Array = []
var stats := {"fired": 0, "salvos": 0, "blasts": 0, "robotHits": 0, "selfDamage": 0.0, "crates": 0, "crateRockets": 0}
var dropped := 0.0
var dry := 0.0
var budget := 12.0
var soldiers := 0
var bladers := 0
var pre_t := 0.0
var _mm: MultiMesh
var _glow: MultiMesh
var _lock_layer: CanvasLayer
var _self := {"type": "rocket", "killer": "Your own rocket", "x": 0.0, "z": 0.0, "proj": true}
var _elem_glow: MeshInstance3D


func _up(id: String) -> float:
	var u: Variant = slot.get("upgrades")
	return InkWeapons.nz((u as Dictionary).get(id), 0.0) if u is Dictionary else 0.0


func _elem_of(def: Dictionary, roll: Variant) -> Dictionary:
	if InkWeapons.truthy(def.get("elements")) and roll is Dictionary:
		return InkGunLevel.element(str(roll.get("elem", "none")))
	return InkData.launcher_elements()["none"]


# ---------------- init / pools ----------------
func _init() -> void:
	var glb: Node = load("res://assets/models/fps-weapons.glb").instantiate()
	var mat := InkLook.actor_material("weapons", {"uni": "world"})
	var rk: MeshInstance3D = glb.get_node_or_null("PROJ_Rocket")
	_mm = MultiMesh.new()
	_mm.transform_format = MultiMesh.TRANSFORM_3D
	if rk != null:
		_mm.mesh = rk.mesh
	_mm.instance_count = ROCKET_CAP
	_mm.visible_instance_count = 0
	var mi := MultiMeshInstance3D.new()
	mi.multimesh = _mm
	mi.material_override = mat
	mi.custom_aabb = AABB(Vector3(-2000, -500, -2000), Vector3(4000, 1000, 4000))
	add_child(mi)
	# exhaust flare at each rocket's tail (element colour)
	_glow = MultiMesh.new()
	_glow.transform_format = MultiMesh.TRANSFORM_3D
	_glow.use_colors = true
	var sm := SphereMesh.new()
	sm.radius = 1.0
	sm.height = 2.0
	sm.radial_segments = 8
	sm.rings = 5
	var gm := ShaderMaterial.new()
	gm.shader = load("res://shaders/weapons/unlit.gdshader")
	gm.set_shader_parameter("u_display_out", InkLook.display_buffer)
	sm.material = gm
	_glow.mesh = sm
	_glow.instance_count = ROCKET_CAP
	_glow.visible_instance_count = 0
	var gi := MultiMeshInstance3D.new()
	gi.multimesh = _glow
	gi.custom_aabb = mi.custom_aabb
	gi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(gi)
	for i in ROCKET_CAP:
		rockets.append({"on": false, "x": 0.0, "y": 0.0, "z": 0.0, "vx": 0.0, "vy": 0.0, "vz": 0.0, "sp": 0.0, "t": 0.0, "def": {}, "elem": {}, "mul": 1.0, "lock": null, "homing": false, "sc": 1.0, "puff": 0.0, "color": "#FFB21E", "life": 2.4, "delay": 0.0})
	for i in BOMB_CAP:
		bomblets.append({"on": false, "t": 0.0, "x": 0.0, "y": 0.0, "z": 0.0, "R": 1.0, "D": 0.0, "def": {}, "mul": 1.0, "el": {}})
	var cg: MeshInstance3D = glb.get_node_or_null("PICKUP_Rockets")
	if cg == null:
		cg = glb.get_node_or_null("PICKUP_Ammo")
	var cmat := InkLook.family_material("weapons")
	for i in CRATE_CAP:
		var m := MeshInstance3D.new()
		if cg != null:
			m.mesh = cg.mesh
			m.material_override = cmat
		m.visible = false
		m.scale = Vector3.ONE * 0.9
		add_child(m)
		crates.append({"on": false, "mesh": m, "x": 0.0, "y": 0.0, "z": 0.0, "n": 0.0, "t": 0.0, "fullT": 0.0})
	glb.free()
	_init_locks()


func clear() -> void:
	for r: Dictionary in rockets:
		r["on"] = false
	for b: Dictionary in bomblets:
		b["on"] = false
	for c: Dictionary in crates:
		c["on"] = false
		(c["mesh"] as Node3D).visible = false
	for k: Dictionary in locks:
		k["on"] = false
		(k["el"] as Control).visible = false
	salvo.clear()
	used.clear()
	_mm.visible_instance_count = 0
	_glow.visible_instance_count = 0


# ---------------- rocket ammo pool ----------------
func pool() -> Dictionary:
	return ws["ammo"] if ws.has("ammo") else {"rocket": 0.0}


## rockets loaded in launcher magazines (carried ones, and the ones parked in the Tab-menu bank)
func loaded() -> float:
	var n := 0.0
	var seen := {}
	if ws.is_empty():
		return 0.0
	for id: String in (ws["guns"] as Dictionary):
		var gun: Dictionary = ws["guns"][id]
		if InkWeapons.truthy((gun["def"] as Dictionary).get("ammo")):
			n += float(gun["mag"]) * InkWeapons.nz(gun["def"].get("ammoPer"), 1.0)
			seen[id] = true
	for id: String in bank:
		var d: Variant = InkWeapons.WEAPONS.get(id)
		if not seen.has(id) and d is Dictionary and InkWeapons.truthy(d.get("ammo")) and bank[id] is Dictionary:
			n += InkWeapons.nz(bank[id].get("mag"), 0.0) * InkWeapons.nz(d.get("ammoPer"), 1.0)
	return n


func total() -> float:
	return float(pool()["rocket"]) + loaded()


func mag_of(def: Dictionary) -> float:
	var roll: Variant = W.roll_of.call(str(def.get("id", ""))) if W != null else null
	return float(roll["mag"]) if roll is Dictionary and roll.has("mag") else float(def["mag"])


## a launcher gun object that joined the carried guns: its magazine is filled from the pool, not for free
func settle() -> void:
	if ws.is_empty():
		return
	var P := pool()
	for id: String in (ws["guns"] as Dictionary):
		var gun: Dictionary = ws["guns"][id]
		if not InkWeapons.truthy((gun["def"] as Dictionary).get("ammo")) or gun.get("_settled", false):
			continue
		gun["_settled"] = true
		if gun.get("_fromBank", false):
			continue
		var per: float = InkWeapons.nz(gun["def"].get("ammoPer"), 1.0)
		var k: float = maxf(0.0, minf(float(gun["mag"]), floorf(float(P["rocket"]) / per)))
		gun["mag"] = k
		P["rocket"] = float(P["rocket"]) - k * per


## zones: the plan's zones ([{waves: [[[type, count, ...], ...], ...]}]) for the rocket budget
func start_level(zones: Array = []) -> void:
	clear()
	var P := pool()
	P["rocket"] = maxf(0.0, InkWeapons.nz(slot.get("rockets"), 0.0))
	settle()
	dropped = 0.0
	dry = 0.0
	soldiers = 0
	bladers = 0
	for z in zones:
		for w in (z as Dictionary).get("waves", []):
			for e in w:
				if e[0] in ["soldier", "grenadier", "rocketeer"]:
					soldiers += int(e[1])
				elif e[0] == "blader":
					bladers += int(e[1])
	budget = InkGunLevel.rocket_budget(soldiers)


## the rocket pool's cap: 16, or 24 with the Torpedo skill (+50%)
func rocket_cap() -> float:
	return InkGunLevel.rocket_cap(InkWeapons.truthy(WeaponsEnv.skill_fx().get("torpedo")))


## a launcher joined the arsenal (is_new) or replaced yours: a new one comes with one magazine of rockets
func on_acquire(id: String, is_new: bool) -> void:
	var def: Variant = InkWeapons.WEAPONS.get(id)
	if not (def is Dictionary) or not is_new:
		return
	var cap := rocket_cap()
	var P := pool()
	P["rocket"] = maxf(float(P["rocket"]), minf(cap - loaded(), float(P["rocket"]) + mag_of(def) * InkWeapons.nz(def.get("ammoPer"), 1.0)))
	slot["rockets"] = total()


# ---------------- firing ----------------
func _dmg_mul(def: Dictionary) -> float:
	var wd: Variant = WeaponsEnv.call_cls("WeaponDrops", "dmg_mul", [def.get("id", "")])
	return (float(wd) if wd != null else 1.0) * (1.0 + 0.15 * _up("dmg")) * WeaponsEnv.skill_mul("hit_mul")


func spawn_rocket(def: Dictionary, x: float, y: float, z: float, dx: float, dy: float, dz: float, speed: float, opts: Dictionary) -> Dictionary:
	var r: Dictionary = {}
	var found := false
	for i in ROCKET_CAP:
		if not rockets[i]["on"]:
			r = rockets[i]
			found = true
			break
	if not found:
		r = rockets[0]
		for i in range(1, ROCKET_CAP):
			if float(rockets[i]["t"]) > float(r["t"]):
				r = rockets[i]
	var n := sqrt(dx * dx + dy * dy + dz * dz)
	if n == 0.0:
		n = 1.0
	r["on"] = true; r["t"] = 0.0; r["x"] = x; r["y"] = y; r["z"] = z; r["sp"] = speed
	r["vx"] = dx / n * speed; r["vy"] = dy / n * speed; r["vz"] = dz / n * speed
	r["def"] = def; r["elem"] = opts.get("elem", {}); r["mul"] = opts.get("mul", 1.0); r["lock"] = opts.get("lock")
	r["homing"] = opts.get("lock") != null; r["sc"] = InkWeapons.nz(opts.get("sc"), 1.0); r["puff"] = 0.0
	r["color"] = str((r["elem"] as Dictionary).get("color", "#FFB21E"))
	r["life"] = InkWeapons.nz(def.get("life"), 2.4)
	r["delay"] = InkWeapons.nz(opts.get("delay"), 0.0)
	return r


## where the crosshair points: first robot or world surface along the camera ray (max m)
func aim_point(cam: Node3D, max_t: float) -> Vector3:
	var o := cam.global_position
	var d := -cam.global_transform.basis.z
	var wh: Variant = WeaponsEnv.ray(o, d, max_t)
	var t: float = float(WeaponsEnv.bf(wh, "t", max_t)) if wh != null else max_t
	var rh: Variant = WeaponsEnv.raycast(o, d, t)
	if rh != null:
		t = rh["t"]
	return o + d * t


func _used_now(n: float) -> void:
	for u in int(n):
		used.append(run_time)


func fire(def: Dictionary, cam: Node3D, spread: float = 0.0) -> void:
	var roll: Variant = W.roll_of.call(str(def.get("id", ""))) if W != null else null
	var el := _elem_of(def, roll)
	var mul := _dmg_mul(def)
	var d := -cam.global_transform.basis.z
	var mz := InkWeapons.muzzle_world(cam) + d * 0.25
	var per: float = InkWeapons.nz(def.get("ammoPer"), 1.0)
	stats["fired"] = int(stats["fired"]) + int(per)
	_used_now(per)
	WeaponsEnv.add_trauma(0.22 if def.get("launcher") == "homing" else 0.16)
	WeaponsEnv.hear(float(game_player.get("x", mz.x)), float(game_player.get("z", mz.z)), 22.0)
	if def.get("launcher") == "homing":
		_salvo(def, cam, el, mul, mz)
		return
	# straight rocket from the muzzle to the crosshair point, inside the spread cone
	var dir := _aimed_dir(cam, mz, spread)
	spawn_rocket(def, mz.x, mz.y, mz.z, dir.x, dir.y, dir.z, InkWeapons.nz(def.get("speed"), 40.0), {"elem": el, "mul": mul, "sc": 1.0})
	WeaponsEnv.fx("puff", [mz.x, mz.y, mz.z, 4, 0xE9E4F0, 0.12, 0.3, 1.6])


func _aimed_dir(cam: Node3D, mz: Vector3, spread: float) -> Vector3:
	var d := -cam.global_transform.basis.z
	var aim := aim_point(cam, 160.0)
	var v := aim - mz
	var dl := v.length()
	if dl < 2.5:
		v = d
		dl = 1.0
	var rt := cam.global_transform.basis.x
	var upv := cam.global_transform.basis.y
	var a: float = float(rand.call()) * PI * 2.0
	var rr: float = sqrt(float(rand.call())) * tan(spread)
	return v / dl + (rt * cos(a) + upv * sin(a)) * rr


## Torpedo (endgame skill): a fast rocket with no direct hit: torpedoMul x the gun's shot damage as a wide splash;
## the robots it hurts are slowed
func torpedo(gun: Dictionary, cam: Node3D, spread: float = 0.0) -> void:
	var sk := WeaponsEnv.skill_fx()
	var launcher := InkGunLevel.is_launcher(gun)
	# guns: the shot; rocket launchers: one rocket (direct + splash)
	var base: float = (InkWeapons.nz(gun.get("damage"), 0.0) + InkWeapons.nz(gun.get("splash"), 0.0)) * _dmg_mul(gun) if launcher else InkGunLevel.shot_damage(gun) * _dmg_mul(gun)
	var mul: float = InkWeapons.nz(sk.get("torpedoRocketMul"), 2.0) if launcher else InkWeapons.nz(sk.get("torpedoMul"), 3.0)
	var def := TORPEDO.duplicate()
	def["splash"] = base * mul
	def["radius"] = InkWeapons.nz(sk.get("torpedoRadius"), 4.5)
	def["slow"] = InkWeapons.nz(sk.get("torpedoSlow"), 0.0)
	def["slowTime"] = InkWeapons.nz(sk.get("torpedoSlowTime"), 5.0)
	var d := -cam.global_transform.basis.z
	var mz := InkWeapons.muzzle_world(cam) + d * 0.25
	var dir := _aimed_dir(cam, mz, spread)
	if launcher:
		var per: float = InkWeapons.nz(gun.get("ammoPer"), 1.0)
		stats["fired"] = int(stats["fired"]) + int(per)
		_used_now(per)
		WeaponsEnv.add_trauma(0.16)
	spawn_rocket(def, mz.x, mz.y, mz.z, dir.x, dir.y, dir.z, def["speed"], {"elem": TORPEDO_EL, "mul": 1.0, "sc": 0.8})
	Sfx.play("missile", {"pitch": 1.25, "gain": 0.5})
	WeaponsEnv.fx("puff", [mz.x, mz.y, mz.z, 3, 0x5FE3FF, 0.1, 0.25, 1.2])


# ---------------- Murmur: locks and the salvo ----------------
static func center(r: Variant) -> float:
	var v := WeaponsEnv.vis(r)
	return float(WeaponsEnv.g(r, "y")) + (float(v["y0"]) + float(v["y1"])) / 2.0


static func lockable(r: Variant) -> bool:
	return WeaponsEnv.fightable(r) and not WeaponsEnv.rogue(r) and str(WeaponsEnv.g(r, "state", "")) != "off"


## up to def.locks targets in front: robots in the lock cone with a clear line, best first (centre of the view,
## close, threatening: winding up, attacking or seeing you, heavy types); with fewer robots the aim point and spots
## around it fill the rest. [{robot | null, x, y, z}]
func compute_locks(def: Dictionary, cam: Node3D) -> Array:
	var o := cam.global_position
	var d := -cam.global_transform.basis.z
	var out: Array = []
	var cand: Array = []
	var cone: float = InkWeapons.nz(def.get("lockCone"), 26.0) * PI / 180.0
	var cos_cone := cos(cone)
	var rng: float = InkWeapons.nz(def.get("lockRange"), 60.0)
	var n_locks := int(InkWeapons.nz(def.get("locks"), 5.0))
	for r in WeaponsEnv.robots():
		if not lockable(r):
			continue
		var cy := center(r)
		var rp := WeaponsEnv.pos(r)
		var v := Vector3(rp.x - o.x, cy - o.y, rp.z - o.z)
		var dist := v.length()
		if dist > rng or dist < 1.0:
			continue
		var c := v.dot(d) / dist
		if c < cos_cone:
			continue
		if not WeaponsEnv.los(o, Vector3(rp.x, cy, rp.z)):
			continue
		var ang := acos(minf(1.0, c)) / cone
		var st := str(WeaponsEnv.g(r, "state", ""))
		var threat: float = float(THREAT.get(str(WeaponsEnv.g(r, "type", "")), 0.0)) + (0.3 if st in ["windup", "attack"] else (0.12 if InkWeapons.truthy(WeaponsEnv.g(r, "seesPlayer", false)) else 0.0))
		cand.append({"robot": r, "x": rp.x, "y": cy, "z": rp.z, "score": ang + 0.7 * dist / rng - threat})
	cand.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return float(a["score"]) < float(b["score"]))
	for i in mini(cand.size(), n_locks):
		out.append(cand[i])
	if out.size() < n_locks:
		var base := aim_point(cam, rng)
		var n := n_locks - out.size()
		if out.is_empty():   # no robots: the aim point first
			out.append({"robot": null, "x": base.x, "y": base.y, "z": base.z})
			n -= 1
		var dist2 := Vector2(base.x - o.x, base.z - o.z).length()
		var rad := maxf(1.6, minf(4.0, dist2 * 0.12))
		var yaw := atan2(d.x, d.z)
		for j in n:
			var a := yaw + PI / 2.0 + j * (PI * 2.0 / n)
			var px := base.x + sin(a) * rad
			var pz := base.z + cos(a) * rad
			var fy := WeaponsEnv.floor_at(px, pz, base.y + 0.5)
			out.append({"robot": null, "x": px, "y": maxf(fy + 0.3, minf(base.y, fy + 1.2)), "z": pz})
	return out


## missiles a salvo: def.missiles, or def.missilesLegend on a Legendary (orange) gun
static func missiles_for(def: Dictionary, tier_id: String) -> int:
	return int(def["missilesLegend"]) if tier_id == "orange" and InkWeapons.truthy(def.get("missilesLegend")) else int(InkWeapons.nz(def.get("missiles"), 6.0))


func _salvo(def: Dictionary, cam: Node3D, el: Dictionary, mul: float, mz: Vector3) -> void:
	var lk := compute_locks(def, cam)
	var n := missiles_for(def, str(W.tier_of.call(str(def.get("id", "")))) if W != null else "gray")
	stats["salvos"] = int(stats["salvos"]) + 1
	show_locks(lk, true)
	queue_salvo(def, cam.global_transform.basis, mz, lk, n, el, mul)


## the salvo queue: the best lock gets the spare missiles (6 over 5 locks: the first one takes two)
func queue_salvo(def: Dictionary, cam_basis: Basis, mz: Vector3, lk: Array, n: int, el: Dictionary, mul: float) -> void:
	var d := -cam_basis.z
	var rt := cam_basis.x
	var upv := cam_basis.y
	for i in n:
		var a := (float(i) / n) * PI * 2.0 + 0.4
		# fan out of the tubes: forward, then up / sideways before they curve in
		var f := d * 0.75 + rt * (cos(a) * 0.55) + upv * (0.45 + sin(a) * 0.35)
		salvo.append({"t": i * 0.055, "def": def, "x": mz.x, "y": mz.y, "z": mz.z, "dx": f.x, "dy": f.y, "dz": f.z, "lock": lk[i % lk.size()], "el": el, "mul": mul})


# ---------------- blasts ----------------
static func covered(a: Vector3, b: Vector3) -> bool:
	var v := b - a
	var d := v.length()
	if d < 0.25:
		return false
	var h: Variant = WeaponsEnv.ray(a, v / d, d - 0.2)
	return h != null and WeaponsEnv.bf(h, "box") != null


static func dmg_num(r: Variant, dmg: float, kind: String = "hit") -> void:
	var v := WeaponsEnv.vis(r)
	var p := WeaponsEnv.pos(r)
	WeaponsEnv.fx("damage_number", [p.x, p.y + float(v["y1"]) + 0.22, p.z, dmg, kind])


## the blast of one rocket: direct hit (robot | null), splash with falloff (x0.5 behind cover) on robots, the element
## on top, self damage like a frag (35 % of the splash, at most 35), canisters, comic explosion
func blast(x: float, y: float, z: float, def: Dictionary, el: Dictionary, mul: float, direct: Variant, ctx: Dictionary, small: Variant = null) -> void:
	mul *= WeaponsEnv.skill_mul("boom_mul")   # Boom: rocket damage
	var p: Dictionary = ctx.get("player", {})
	var on_kill: Callable = ctx.get("onKill", Callable())
	var R: float = InkDamage.blast_radius(InkWeapons.nz(def.get("radius"), 3.0) * InkWeapons.nz(el.get("radiusMul"), 1.0), _up("blast")) * (float(small["R"]) if small != null else 1.0)
	var D: float = (float(small["D"]) if small != null else float(def["splash"]) * InkWeapons.nz(el.get("splashMul"), 1.0)) * mul
	var hits: Array = []
	var here := Vector3(x, y, z)
	var cls := "rocket"
	var elem := str(el.get("id", "none"))
	var info := {"splash": true, "cls": cls, "weapon": def.get("id", ""), "element": "blast" if elem in ["none", "torpedo"] else ("blast" if elem == "boom" else elem), "source": ctx.get("source"), "def": def}
	stats["blasts"] = int(stats["blasts"]) + 1
	stats["last"] = [snappedf(x, 0.01), snappedf(y, 0.01), snappedf(z, 0.01)]
	if direct != null and lockable(direct) and small == null:
		var dd: float = float(def["damage"]) * mul
		var di := info.duplicate()
		di["splash"] = false; di["kind"] = "core"; di["point"] = here
		var killed := WeaponsEnv.damage(direct, dd, {"kx": 0.0, "kz": 0.0, "stagger": true}, on_kill, di)
		dmg_num(direct, dd, "core")
		stats["robotHits"] = int(stats["robotHits"]) + 1
		if not killed:
			WeaponsEnv.hud_call("hit", ["hit"])
	var ex: Variant = def.get("exponent")
	for r in WeaponsEnv.robots():
		if not lockable(r):
			continue
		var v := WeaponsEnv.vis(r)
		var rp := WeaponsEnv.pos(r)
		var ry := maxf(rp.y + float(v["y0"]), minf(rp.y + float(v["y1"]), y))
		var hx := rp.x - x; var hz := rp.z - z
		var hd := sqrt(hx * hx + hz * hz)
		var d := sqrt(hd * hd + (ry - y) * (ry - y)) - float(v["radius"])
		if d >= R:
			continue
		var sd := InkDamage.splash(D, R, d, 0.8 if ex == null else ex, covered(here, Vector3(rp.x, ry, rp.z)))
		if sd <= 0.5:
			continue
		var kb := InkWeapons.nz(def.get("knockback"), 6.0) * (1.0 - maxf(0.0, d) / R) / (hd if hd != 0.0 else 1.0)
		hits.append(r)
		var si := info.duplicate()
		si["kind"] = "hit"; si["point"] = Vector3(rp.x, ry, rp.z)
		var k2 := WeaponsEnv.damage(r, sd, {"kx": hx * kb, "kz": hz * kb, "stagger": d < R * 0.6}, on_kill, si)
		dmg_num(r, sd, "hit")
		stats["robotHits"] = int(stats["robotHits"]) + 1
		if InkWeapons.nz(def.get("slow"), 0.0) > 0.0 and not k2:   # Torpedo: the robots it hurts are slowed
			WeaponsEnv.call_cls("FxEnv", "s", [r, "slowT", def["slowTime"]])
			WeaponsEnv.call_cls("FxEnv", "s", [r, "slowMul", def["slow"]])
		if not k2 and InkWeapons.truthy(el.get("dot")):
			WeaponsEnv.status_apply(r, elem, sd * float(el["dot"]) / float(el["dur"]), el["dur"])
	# the player: a frag's share, capped
	if not p.is_empty() and bool(p.get("alive", true)):
		var cy := maxf(float(p["y"]) + PLAYER_R, minf(float(p["y"]) + PLAYER_H - PLAYER_R, y))
		var dp := Vector3(float(p["x"]) - x, cy - y, float(p["z"]) - z).length() - PLAYER_R
		if dp < R:
			var sf := minf(InkWeapons.nz(def.get("selfCap"), 35.0), InkWeapons.nz(def.get("selfMul"), 0.35) * InkDamage.splash(D, R, dp, InkWeapons.nz(ex, 0.8), covered(here, Vector3(p["x"], float(p["y"]) + 1.0, p["z"]))))
			if sf > 0.5 and WeaponsEnv.hurt.is_valid():
				_self["x"] = x; _self["z"] = z
				WeaponsEnv.hurt.call(_self, sf)
				stats["selfDamage"] = float(stats["selfDamage"]) + sf
	# effects
	var c := Color.html(str(el.get("color", "#FFB21E"))).to_rgba32() >> 8
	var homing: bool = def.get("launcher") == "homing"
	Sfx.play("boom", {"pos": Vector2(x, z), "gain": 0.55 if small != null else (0.7 if homing else 1.0), "pitch": 1.4 if small != null else (1.2 if homing else 1.0)})
	WeaponsEnv.boom("blast", [x, y, z, R, "rocket"])
	WeaponsEnv.boom("on_blast", [x, y, z, R])
	WeaponsEnv.call_cls("Doors", "blast", [x, y, z, R, D])   # breakable doors in reach
	WeaponsEnv.fx("puff", [x, y + 0.2, z, 3 if small != null else 6, c, 0.14, 0.45, 3.0])
	WeaponsEnv.hear(x, z, 18.0)
	if small != null:
		return
	if elem == "shock":
		WeaponsEnv.boom("zap", [x, y, z, R * 0.45, c])
		# arcs jump to the nearest robots just outside the blast
		var near: Array = []
		for o in WeaponsEnv.robots():
			if not lockable(o) or hits.has(o):
				continue
			var od := Vector2(float(WeaponsEnv.g(o, "x")) - x, float(WeaponsEnv.g(o, "z")) - z).length()
			if od < float(el["arcRange"]) + R:
				near.append({"r": o, "d": od})
		near.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return float(a["d"]) < float(b["d"]))
		for nn: Dictionary in near.slice(0, int(InkWeapons.nz(el.get("arcs"), 3.0))):
			var cyy := center(nn["r"])
			var ad: float = D * InkWeapons.nz(el.get("arcMul"), 0.35)
			var np := WeaponsEnv.pos(nn["r"])
			WeaponsEnv.boom("lightning", [x, y, z, np.x, cyy, np.z])
			var ai := info.duplicate()
			ai["kind"] = "shock"; ai["element"] = "shock"; ai["point"] = Vector3(np.x, cyy, np.z)
			var k3 := WeaponsEnv.damage(nn["r"], ad, {"stagger": false}, on_kill, ai)
			dmg_num(nn["r"], ad, "shock")
			if not k3:
				WeaponsEnv.status_apply(nn["r"], "shock", ad * float(el["dot"]) / float(el["dur"]), el["dur"])
		Sfx.play("zap", {"pos": Vector2(x, z)})
	elif elem == "acid":
		WeaponsEnv.boom("sparks", [x, y, z, 0.0, 0.8, 0.0, 14, c])
		var fy := WeaponsEnv.floor_at(x, z, y + 0.3)
		if y - fy < 1.6:
			WeaponsEnv.call_cls("SkillFX", "acid_pool", [x, z, D * float(el["dot"]) / float(el["poolLife"]) * 0.6, el["poolLife"], el["pool"]])
		Sfx.play("sizzle", {"pos": Vector2(x, z)})
	elif elem == "boom":
		# bomblets: small blasts scattered around, a moment later
		for i in int(InkWeapons.nz(el.get("bomblets"), 3.0)):
			var b: Variant = null
			for k in BOMB_CAP:
				if not bomblets[k]["on"]:
					b = bomblets[k]
					break
			if b == null:
				break
			var a: float = float(rand.call()) * PI * 2.0
			var rr: float = R * (0.45 + float(rand.call()) * 0.4)
			var bx := x + cos(a) * rr
			var bz := z + sin(a) * rr
			var by := WeaponsEnv.floor_at(bx, bz, y + 0.5) + 0.3
			b["on"] = true; b["t"] = 0.14 + i * 0.09 + float(rand.call()) * 0.06; b["x"] = bx; b["y"] = by; b["z"] = bz; b["def"] = def; b["mul"] = mul
			b["R"] = InkWeapons.nz(el.get("bombletR"), 1.6) / (InkWeapons.nz(def.get("radius"), 3.0) * InkWeapons.nz(el.get("radiusMul"), 1.0))
			b["D"] = float(def["splash"]) * InkWeapons.nz(el.get("splashMul"), 1.0) * InkWeapons.nz(el.get("bombletMul"), 0.25)
			b["el"] = el
			WeaponsEnv.fx("chunk", [x, y, z, 1, 6.0])


# ---------------- simulation ----------------
func update(dt: float, ctx: Dictionary) -> void:
	# salvo missiles leave the tubes one after another
	var i := salvo.size() - 1
	while i >= 0:
		var sv: Dictionary = salvo[i]
		sv["t"] = float(sv["t"]) - dt
		if float(sv["t"]) <= 0.0:
			salvo.remove_at(i)
			spawn_rocket(sv["def"], sv["x"], sv["y"], sv["z"], sv["dx"], sv["dy"], sv["dz"], InkWeapons.nz(sv["def"].get("speed"), 30.0) * 0.45, {"elem": sv["el"], "mul": sv["mul"], "lock": sv["lock"], "sc": 0.55})
			Sfx.play("missile", {"pitch": 0.9 + float(rand.call()) * 0.25, "gain": 0.7})
		i -= 1
	for b: Dictionary in bomblets:
		if b["on"]:
			b["t"] = float(b["t"]) - dt
			if float(b["t"]) <= 0.0:
				b["on"] = false
				blast(b["x"], b["y"], b["z"], b["def"], b["el"], b["mul"], null, ctx, {"R": b["R"], "D": b["D"]})
	for r: Dictionary in rockets:
		if not r["on"]:
			continue
		r["t"] = float(r["t"]) + dt
		var d: Dictionary = r["def"]
		var rx: float = r["x"]; var ry: float = r["y"]; var rz: float = r["z"]
		if r["homing"] and float(r["t"]) > 0.1:
			var lk: Dictionary = r["lock"]
			var has_robot: bool = lk["robot"] != null and lockable(lk["robot"])
			if has_robot:
				var lp := WeaponsEnv.pos(lk["robot"])
				lk["x"] = lp.x; lk["y"] = center(lk["robot"]); lk["z"] = lp.z
			var tx: float = lk["x"]; var ty: float = lk["y"]; var tz: float = lk["z"]
			var ex := tx - rx; var ey := ty - ry; var ez := tz - rz
			var el2 := sqrt(ex * ex + ey * ey + ez * ez)
			if el2 == 0.0:
				el2 = 1.0
			var sp0: float = r["sp"]
			var turn := minf(1.0, InkWeapons.nz(d.get("turn"), 6.0) * dt * (0.6 + minf(1.2, float(r["t"]))))
			var nx: float = float(r["vx"]) / sp0 + (ex / el2 - float(r["vx"]) / sp0) * turn
			var ny: float = float(r["vy"]) / sp0 + (ey / el2 - float(r["vy"]) / sp0) * turn
			var nz: float = float(r["vz"]) / sp0 + (ez / el2 - float(r["vz"]) / sp0) * turn
			var nl := sqrt(nx * nx + ny * ny + nz * nz)
			if nl == 0.0:
				nl = 1.0
			r["sp"] = minf(InkWeapons.nz(d.get("speed"), 30.0) * 1.3, sp0 + 34.0 * dt)
			r["vx"] = nx / nl * float(r["sp"]); r["vy"] = ny / nl * float(r["sp"]); r["vz"] = nz / nl * float(r["sp"])
			# proximity fuse on its own target
			if has_robot and el2 < float(WeaponsEnv.vis(lk["robot"])["radius"]) + 0.45:
				r["on"] = false
				blast(rx, ry, rz, d, r["elem"], r["mul"], lk["robot"], ctx)
				_lock_done(lk)
				continue
			if lk["robot"] == null and el2 < 0.5:
				r["on"] = false
				blast(tx, ty, tz, d, r["elem"], r["mul"], null, ctx)
				_lock_done(lk)
				continue
		if float(r["t"]) > float(r["life"]):
			r["on"] = false
			blast(rx, ry, rz, d, r["elem"], r["mul"], null, ctx)
			if r["lock"] != null:
				_lock_done(r["lock"])
			continue
		var sp: float = r["sp"]
		var sx: float = rx + float(r["vx"]) * dt; var sy: float = ry + float(r["vy"]) * dt; var sz: float = rz + float(r["vz"]) * dt
		var ux: float = float(r["vx"]) / sp; var uy: float = float(r["vy"]) / sp; var uz: float = float(r["vz"]) / sp
		var step := sp * dt
		var pr: float = InkWeapons.nz(d.get("projRadius"), 0.12) * float(r["sc"])
		# robots along the step (capsule test, as the robots' own bolts do)
		var hit_r: Variant = null
		for o in WeaponsEnv.robots():
			if not lockable(o):
				continue
			var v := WeaponsEnv.vis(o)
			var op := WeaponsEnv.pos(o)
			var rad: float = v["radius"]
			if InkProjectiles.seg_hits_capsule(rx, ry, rz, sx, sy, sz, op.x, op.y + float(v["y0"]) + rad * 0.5, op.y + float(v["y1"]) - rad * 0.5, op.z, rad, pr):
				hit_r = o
				break
		if hit_r != null:
			r["on"] = false
			blast(sx - ux * 0.1, sy - uy * 0.1, sz - uz * 0.1, d, r["elem"], r["mul"], hit_r, ctx)
			if r["lock"] != null:
				_lock_done(r["lock"])
			continue
		var h: Variant = WeaponsEnv.ray(Vector3(rx, ry, rz), Vector3(ux, uy, uz), step + pr)
		if h != null:
			r["on"] = false
			var ht: float = WeaponsEnv.bf(h, "t", 0.0)
			var hx: float = rx + ux * ht + float(WeaponsEnv.bf(h, "nx", 0.0)) * 0.12
			var hy: float = ry + uy * ht + float(WeaponsEnv.bf(h, "ny", 0.0)) * 0.12
			var hz: float = rz + uz * ht + float(WeaponsEnv.bf(h, "nz", 0.0)) * 0.12
			var box: Variant = WeaponsEnv.bf(h, "box")
			if box != null and str(WeaponsEnv.bf(box, "kind", "")) == "canister":
				WeaponsEnv.boom("hit_can", [box, 999.0])
			blast(hx, hy, hz, d, r["elem"], r["mul"], null, ctx)
			if r["lock"] != null:
				_lock_done(r["lock"])
			continue
		r["x"] = sx; r["y"] = sy; r["z"] = sz


# ---------------- lock brackets (over the HUD) ----------------
class LockMark:
	extends Control
	## launchers.js .lk: a 46 px box of four corner brackets (13 px, 3.5 px amber stroke with an ink drop shadow), a
	## red 'LOCK' tag above; .pre = preview (55 % opacity, 2.5 px cream stroke, no tag), .on = red, .spot = dashed
	var live := false
	var spot := false
	var font: Font
	func _draw() -> void:
		var col := Color.html("#F0443A") if live else Color.html("#FFE7A8")
		var w := 3.5 if live else 2.5
		var ink := Color.html("#15121C")
		for pass_i in 2:
			var off := Vector2(1.5, 1.5) if pass_i == 0 else Vector2.ZERO
			var c := ink if pass_i == 0 else col
			for sx in [-1.0, 1.0]:
				for sy in [-1.0, 1.0]:
					var corner := Vector2(sx * 23.0, sy * 23.0) + off
					_seg(corner, corner + Vector2(-sx * 13.0, 0), c, w)
					_seg(corner, corner + Vector2(0, -sy * 13.0), c, w)
		if live and font != null:
			var txt := "LOCK"
			var sz := font.get_string_size(txt, HORIZONTAL_ALIGNMENT_LEFT, -1, 12)
			var r := Rect2(Vector2(-sz.x / 2.0 - 5.0, -23.0 - 17.0 - 2.0), Vector2(sz.x + 10.0, 16.0))
			draw_rect(r, Color.html("#F0443A"))
			draw_rect(r, ink, false, 2.0)
			draw_string(font, Vector2(-sz.x / 2.0, r.position.y + 12.5), txt, HORIZONTAL_ALIGNMENT_LEFT, -1, 12, Color.html("#FFFDF7"))
	func _seg(a: Vector2, b: Vector2, c: Color, w: float) -> void:
		if spot:
			draw_dashed_line(a, b, c, w, 4.0)
		else:
			draw_line(a, b, c, w)


func _init_locks() -> void:
	_lock_layer = CanvasLayer.new()
	_lock_layer.layer = 6
	add_child(_lock_layer)
	var font: Font = load("res://assets/fonts/barlow-condensed-600.woff2") if ResourceLoader.exists("res://assets/fonts/barlow-condensed-600.woff2") else ThemeDB.fallback_font
	for i in LOCK_CAP:
		var el := LockMark.new()
		el.font = font
		el.visible = false
		el.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_lock_layer.add_child(el)
		locks.append({"on": false, "el": el, "t": 0.0, "lock": null, "live": false, "pre": false, "left": 0.0, "pending": 0})


func show_locks(list: Array, live: bool) -> void:
	for i in LOCK_CAP:
		var k: Dictionary = locks[i]
		if i >= list.size():
			if not live or not k["live"]:
				k["on"] = false
				(k["el"] as Control).visible = false
			continue
		var lk: Dictionary = list[i]
		k["on"] = true; k["lock"] = lk; k["live"] = live; k["pre"] = not live; k["t"] = 0.0; k["left"] = 2.6 if live else 0.3
		if live:
			lk["marker"] = k
			Sfx.play_later(i * 0.04, "lock", {"gain": 0.6})


func _lock_done(lk: Variant) -> void:
	if not (lk is Dictionary) or not lk.has("marker"):
		return
	var k: Dictionary = lk["marker"]
	if k["lock"] == lk:
		k["pending"] = int(k.get("pending", 0)) + 1
		k["left"] = minf(float(k["left"]), 0.18)


func _sync_locks(dt: float, cam: Camera3D) -> void:
	var w: Variant = W.current(ws) if (W != null and not ws.is_empty()) else null
	# preview while the Murmur is up and ready (a few times a second)
	var ready: bool = w != null and w["def"].get("launcher") == "homing" and ws["state"] == "idle" and not InkWeapons.truthy(game_player.get("sprinting")) and bool(game_player.get("alive", true)) and mode_play and ws["melee"] == null
	pre_t -= dt
	var any_live := false
	for k: Dictionary in locks:
		if k["on"] and k["live"]:
			any_live = true
	if ready and not any_live and pre_t <= 0.0 and cam != null:
		# preview the robots it would lock (just the aim point when there are none; the spots around it only at launch)
		pre_t = 0.2
		var pv := compute_locks(w["def"], cam)
		var rb := pv.filter(func(k: Dictionary) -> bool: return k["robot"] != null)
		show_locks(rb if not rb.is_empty() else pv.slice(0, 1), false)
	if not ready and not any_live:
		for k: Dictionary in locks:
			if k["pre"]:
				k["on"] = false
				(k["el"] as Control).visible = false
	for k: Dictionary in locks:
		if not k["on"]:
			continue
		var el: LockMark = k["el"]
		k["t"] = float(k["t"]) + dt
		k["left"] = float(k["left"]) - dt
		if float(k["left"]) <= 0.0 and k["live"]:
			k["on"] = false; el.visible = false; k["live"] = false; k["pending"] = 0
			continue
		if k["pre"] and float(k["left"]) <= 0.0 and not ready:
			k["on"] = false; el.visible = false
			continue
		var lk: Dictionary = k["lock"]
		var p := Vector3(lk["x"], lk["y"], lk["z"])
		if lk["robot"] != null and lockable(lk["robot"]):
			var rp := WeaponsEnv.pos(lk["robot"])
			p = Vector3(rp.x, center(lk["robot"]), rp.z)
		if cam == null or cam.is_position_behind(p):
			el.visible = false
			continue
		var kt: float = k["t"]
		var sc: float = (1.9 - 0.9 * kt / 0.16 if kt < 0.16 else 1.0) if k["live"] else 0.8
		var rot: float = 45.0 * (1.0 - kt / 0.16) if (k["live"] and kt < 0.16) else 0.0
		el.visible = true
		if el.live != k["live"] or el.spot != (lk["robot"] == null):
			el.live = k["live"]
			el.spot = lk["robot"] == null
			el.queue_redraw()
		el.position = cam.unproject_position(p)
		el.rotation_degrees = rot
		el.scale = Vector2.ONE * sc
		el.modulate.a = (float(k["left"]) / 0.2 if (k["live"] and float(k["left"]) < 0.2) else 1.0) * (1.0 if k["live"] else 0.55)


# ---------------- rocket crates (dropped by soldiers) ----------------
func pending() -> float:
	var n := 0.0
	for c: Dictionary in crates:
		if c["on"]:
			n += float(c["n"])
	return n


func spawn_crate(x: float, z: float, y: float, n: float) -> Dictionary:
	var c: Dictionary = {}
	var found := false
	for i in CRATE_CAP:
		if not crates[i]["on"]:
			c = crates[i]
			found = true
			break
	if not found:
		c = crates[0]
		for i in range(1, CRATE_CAP):
			if float(crates[i]["t"]) > float(c["t"]):
				c = crates[i]
	var fy := WeaponsEnv.floor_at(x, z, y + 0.6)
	c["on"] = true; c["x"] = x; c["z"] = z; c["y"] = fy; c["n"] = n; c["t"] = 0.0; c["fullT"] = 0.0
	(c["mesh"] as Node3D).visible = true
	(c["mesh"] as Node3D).position = Vector3(x, fy + 0.25, z)
	stats["crates"] = int(stats["crates"]) + 1
	stats["crateRockets"] = int(stats["crateRockets"]) + int(n)
	WeaponsEnv.fx("puff", [x, fy + 0.4, z, 5, 0xFF7A2E, 0.12, 0.4, 1.8])
	return c


func _sync_crates(dt: float, t: float) -> void:
	var p := game_player
	var cap := rocket_cap()
	for i in CRATE_CAP:
		var c: Dictionary = crates[i]
		if not c["on"]:
			continue
		c["t"] = float(c["t"]) + dt
		var m: Node3D = c["mesh"]
		m.rotation.y = t * 1.3 + i
		m.position.y = float(c["y"]) + 0.25 + sin(t * 3.0 + i) * 0.03
		WeaponsEnv.fx("blob", [c["x"], c["y"], c["z"], 0.38])
		if p.is_empty() or not bool(p.get("alive", true)) or Vector2(float(p["x"]) - float(c["x"]), float(p["z"]) - float(c["z"])).length() > 0.95 or float(p["y"]) > float(c["y"]) + 1.0 or float(p["y"]) < float(c["y"]) - 0.8:
			continue
		var room := cap - total()
		if room <= 0.0:
			if float(c["fullT"]) <= 0.0:
				WeaponsEnv.hud_call("toast", ["Rockets full (%d)" % int(cap), 1.2, "call"])
			c["fullT"] = 3.0 - dt
			continue
		var take := minf(room, float(c["n"]))
		pool()["rocket"] = float(pool()["rocket"]) + take
		c["n"] = float(c["n"]) - take
		WeaponsEnv.hud_call("toast", ["+%d rocket%s" % [int(take), "s" if take > 1.0 else ""], 1.2, "tick:ammo"])
		Sfx.play("pickup", {"pitch": 0.8})
		if float(c["n"]) <= 0.0:
			c["on"] = false
			m.visible = false
	for c: Dictionary in crates:
		if c["on"] and float(c["fullT"]) > 0.0:
			c["fullT"] = float(c["fullT"]) - dt


func radar() -> Array:
	var out: Array = []
	for c: Dictionary in crates:
		if c["on"]:
			out.append({"x": c["x"], "z": c["z"], "kind": "rockets"})
	return out


## the director's view of the player right now (InkGunLevel.rocket_need / rocket_drop)
func director_state() -> Dictionary:
	var owned := false
	for id in slot.get("arsenal", []):
		if InkGunLevel.is_launcher(InkWeapons.WEAPONS.get(id)):
			owned = true
	var per := 0.0
	var carried := false
	if not ws.is_empty():
		for id: String in (ws["guns"] as Dictionary):
			var d: Dictionary = ws["guns"][id]["def"]
			if InkWeapons.truthy(d.get("ammo")):
				carried = true
				per = maxf(per, InkWeapons.nz(d.get("ammoPer"), 1.0))
	var win: float = InkGunLevel.ROCKET["useWindow"]
	while not used.is_empty() and float(used[0]) < run_time - win:
		used.pop_front()
	return {"owned": owned, "carried": carried, "ammo": total(), "pending": pending(), "used": used.size(), "per": per if per != 0.0 else 1.0, "dry": dry, "dropped": dropped, "budget": budget, "cap": rocket_cap()}


func on_kill(r: Variant, rng: InkRng = null) -> void:
	WeaponsEnv.call_cls("WeaponDrops", "roll_launcher", [r])
	var w := InkGunLevel.rocket_drop_weight(str(WeaponsEnv.g(r, "type", "")))   # soldiers 4, melee bladers 1
	if w <= 0.0:
		return
	var st := director_state()
	st["w"] = w
	var n := InkGunLevel.rocket_drop(st, rng if rng != null else InkRng.from_seq([rand.call(), rand.call(), rand.call(), rand.call()]))
	if n > 0.0:
		var rp := WeaponsEnv.pos(r)
		spawn_crate(rp.x + 0.5, rp.z + 0.3, float(WeaponsEnv.g(r, "fy", rp.y)), n)
		dropped += n
		dry = 0.0
	elif st["owned"]:
		dry += 1.0


# ---------------- render ----------------
# the Hothead's element canister glows in its element's colour (viewmodel, at the WPN_HOTHEAD_ELEM socket)
func _glow_for() -> void:
	if W == null or not W.models.has("hothead"):
		return
	var m: Dictionary = W.models["hothead"]
	if _elem_glow == null:
		var sock: Node3D = (m["mesh"] as Node3D).get_node_or_null("WPN_HOTHEAD_ELEM")
		if sock == null:
			return
		var cyl := CylinderMesh.new()
		cyl.top_radius = 0.0128
		cyl.bottom_radius = 0.0128
		cyl.height = 0.13
		cyl.radial_segments = 10
		cyl.rings = 1
		var gm := ShaderMaterial.new()
		gm.shader = load("res://shaders/weapons/unlit.gdshader")
		gm.set_shader_parameter("u_display_out", InkLook.display_buffer)
		_elem_glow = MeshInstance3D.new()
		_elem_glow.mesh = cyl
		_elem_glow.material_override = gm
		_elem_glow.rotation.x = PI / 2.0
		_elem_glow.layers = 2
		_elem_glow.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		sock.add_child(_elem_glow)
	var el := _elem_of(InkWeapons.WEAPONS["hothead"], W.roll_of.call("hothead"))
	var hex := Color.html("#FFD86A" if el["id"] == "none" else str(el["color"]))
	var k := 0.8 + 0.2 * sin(run_time * 7.0)
	(_elem_glow.material_override as ShaderMaterial).set_shader_parameter("u_color", Vector3(hex.r, hex.g, hex.b) * k)


func sync(dt: float, t: float, cam: Camera3D = null) -> void:
	settle()
	var n := 0
	for r: Dictionary in rockets:
		if not r["on"]:
			continue
		var sp: float = r["sp"] if float(r["sp"]) != 0.0 else 1.0
		var d := Vector3(r["vx"], r["vy"], r["vz"]) / sp
		var nzv := Vector3(0, 0, -1)
		var q := Quaternion(nzv, d) if absf(d.dot(nzv)) < 0.999999 else (Quaternion.IDENTITY if d.z < 0.0 else Quaternion(Vector3(1, 0, 0), PI))
		var bas := Basis(q)
		var sc: float = r["sc"]
		var pos := Vector3(r["x"], r["y"], r["z"])
		_mm.set_instance_transform(n, Transform3D(bas * Basis.from_scale(Vector3.ONE * sc), pos))
		var fl: float = 0.075 * sc * (0.85 + float(rand.call()) * 0.4)
		var tail := pos - d * 0.27 * sc
		_glow.set_instance_transform(n, Transform3D(bas * Basis.from_scale(Vector3(fl, fl, fl * 1.8)), tail))
		var col := Color.html(str(r["color"]))
		_glow.set_instance_color(n, col)
		n += 1
		# smoke trail: grey puffs with a touch of the element colour
		r["puff"] = float(r["puff"]) - dt
		if float(r["puff"]) <= 0.0:
			r["puff"] = 0.045 if sc < 1.0 else 0.03
			WeaponsEnv.fx("puff", [tail.x, tail.y, tail.z, 1, (col.to_rgba32() >> 8) if float(rand.call()) < 0.3 else 0xE9E4F0, 0.07 * sc + 0.05, 0.26 * sc + 0.1, 0.25, -0.4])
	_mm.visible_instance_count = n
	_glow.visible_instance_count = n
	_sync_crates(dt, t)
	_sync_locks(dt, cam)
	_glow_for()
	if not ws.is_empty():
		slot["rockets"] = total()
