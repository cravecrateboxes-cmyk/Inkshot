class_name EnemyAI
extends Node3D
## Port of Inkbolt src/game/ai.js (IB.AI): the robots. Rigid parts posed every frame with a small matrix stack, the AI
## state machine (spawn, idle, alert, stagger, blinded, pose + per type chase / keep, windup, attack, recover),
## hitscan tests, ink-silhouette corpses, spawn cans, attack tokens, overwhelm control, rogue robots, flyers.
## troops.js (EnemyTroops), jets.js (EnemyJets) and trooperrig.js (EnemyTrooperRig) register into it exactly as in
## Inkbolt (VIS / BEH entries, wrapped init / update / sync / clear / despawn / kill).
##
## USE (game loop, see game.js):
##   var ai := EnemyAI.new(); add_child(ai)                  # AI.init(scene): builds every type's parts and pools
##   ai.set_world(EnemyWorld.from_zone_world(zw))            # or EnemyWorld.flat(...)
##   ai.setup_cans(); ai.set_level(L)
##   ai.spawn(type, x, z, zone, tx, tz, {y, pose, dmgScale}) # AI.spawn; ai.spawn_at(type, pos, opts) for Vector3 callers
##   fixed 60 Hz step:  ai.update(1.0 / 60.0, {player: {x, y, z, vx, vz, alive}, activeZone: i, hurt: Callable(src, dmg),
##                                             shake: Callable(trauma), onKill: Callable(robot)})
##   every frame:       ai.sync(delta); ai.update_corpses(delta)
## Drawing: one RenderingServer instance per part per live robot (Inkbolt: InstancedMesh per part), InkLook actor
## materials with the per-instance uniforms u_fx / u_tint / u_tint2 / u_inst_color. No nodes, no per-frame allocation.
## Random numbers come from EnemyEnv.rnd() in the same order as the JS calls Math.random().
## Property names read by effect / weapon code keep Inkbolt's spelling (robots, VIS, hpMul, rogueChance, cloaked ...).

signal robot_spawned(r: EnemyRobot)
signal robot_died(r: EnemyRobot, paid: bool)     ## paid: a kill the player earned (onKill ran)

const CAP := 40
const CORPSE_CAP := 16
const STEP_UP := 0.4
const LIGHT_DIM := 0x7A6A4A
const SKIN2_LEVEL := 20
const SKIN2 := {"grey": 0x9AA1AB, "black": 0x2A2D34, "specks": 1.0 / 3.0}
const BLADER_SKIN2_LEVEL := 30
const SPAWN_T := 0.95
const TEMPO1 := {"coolMul": 1.0, "aimMul": 1.0, "leadAdd": 0.0, "tellMul": 1.0, "speedMul": 1.0}
const HOLD0 := {"ringIn": 6.0, "ringOut": 8.5}
const MELEE := {"crawler": 1, "bomber": 1, "blader": 1}
const HITBOX_LAYER := 8
static var PAL: Dictionary = InkLook.PAL

class Target:
	extends RefCounted
	var x := 0.0; var y := 0.0; var z := 0.0; var vx := 0.0; var vz := 0.0
	var alive := true
	var robot: EnemyRobot = null
	var knockX := 0.0; var knockZ := 0.0

class Ctx:
	extends RefCounted
	var player: Target
	var activeZone := -1
	var hurt: Callable
	var shake: Callable
	var onKill: Variant = null

class Part:
	extends RefCounted
	var name := ""
	var mesh: Mesh
	var mat: Material
	var count := 1
	var light := false
	var tint := 0
	var opt := false
	var used := false
	var lc: Variant = null            # a light part's own colour Callable(r) -> int
	var rids: Array[RID] = []
	var shown := PackedByteArray()
	var stamp := PackedInt32Array()
	var xf: Array[Transform3D] = []   # last emitted matrix per instance (tests, ghosts)
	var fx: Array[Vector4] = []

class Corpse:
	extends RefCounted
	var on := false
	var t := 0.0; var x := 0.0; var y := 0.0; var z := 0.0; var vy := 0.0; var yaw := 0.0; var tip := 1.0; var fy := 0.0; var spin := 0.0
	var idx := 0

class TypeRec:
	extends RefCounted
	var id := ""
	var vis := {}
	var parts := {}
	var part_list: Array[Part] = []
	var slots: Array[EnemyRobot] = []
	var corpse_mesh: ArrayMesh
	var corpse_rids: Array[RID] = []
	var corpse_shown := PackedByteArray()
	var corpse_xf: Array[Transform3D] = []
	var corpses: Array[Corpse] = []
	var hi := -1

## the matrix stack of ai.js (AI.poser): root() = the robot's transform; t / rx / ry / rz / s multiply in place
class Poser:
	extends RefCounted
	var ai: EnemyAI
	var base := Transform3D.IDENTITY
	var cur := Transform3D.IDENTITY
	var stk: Array[Transform3D] = [Transform3D(), Transform3D(), Transform3D(), Transform3D(), Transform3D(), Transform3D()]
	var sp := 0
	func root() -> Poser:
		cur = base; sp = 0
		return self
	func t(x: float, y: float, z: float) -> Poser:
		cur.origin += cur.basis * Vector3(x, y, z)
		return self
	func tv(a: Array) -> Poser:
		cur.origin += cur.basis * Vector3(a[0], a[1], a[2])
		return self
	func rx(a: float) -> Poser:
		if a != 0.0 and not is_nan(a):
			cur.basis = cur.basis * Basis(Vector3.RIGHT, a)
		return self
	func ry(a: float) -> Poser:
		if a != 0.0 and not is_nan(a):
			cur.basis = cur.basis * Basis(Vector3.UP, a)
		return self
	func rz(a: float) -> Poser:
		if a != 0.0 and not is_nan(a):
			cur.basis = cur.basis * Basis(Vector3.BACK, a)
		return self
	func s(x: float, y: float, z: float) -> Poser:
		cur.basis = cur.basis * Basis.from_scale(Vector3(x, y, z))
		return self
	func push() -> Poser:
		stk[sp] = cur; sp += 1
		return self
	func pop() -> Poser:
		sp -= 1; cur = stk[sp]
		return self
	func emit(name: String, k: int) -> Poser:
		ai._emit(name, k, cur)
		return self
	func hide(_name: String, _k := 0) -> Poser:
		return self          # an instance that is not emitted this frame is not drawn
	func pos() -> Vector3:
		return cur.origin
	func mat(m: Transform3D) -> Poser:
		cur = m
		return self
	func set_part(name: String, k: int, lx: float, ly: float, lz: float, rxa: float, sy: float) -> Poser:
		return root().t(lx, ly, lz).rx(rxa).s(1.0, sy, 1.0).emit(name, k)

# ---------------------------------------------------------------- state (Inkbolt names)
var robots: Array[EnemyRobot] = []
var types := {}
var typeList: Array[TypeRec] = []
var VIS := {}
var BEH := {}
var tokens := 0
var tokenMax := 3
var level := 1
var cloaked := false
var lkx := 0.0
var lkz := 0.0
var rogueChance := 0.0
var rogueTime := 15.0
var rogueDmgMul := 2.0
var rogueHpMul: Array = [1.0, 1.0]
var hitRogues := false
var hpMul := 1.0
var dmgMul := 1.0
var rangedMul := 1.0
var tempo_now: Dictionary = TEMPO1
var soldierSeq := 0
var cans: Array = []
var CAN := {"hingeY": 0.95, "hingeZ": -0.5, "open": 1.95, "popV": 15.0, "spring": 70.0, "damp": 7.0, "bounce": 0.35, "ready": false}
## the one tunable on top of Inkbolt's numbers: multiplies every robot's health and shield (set before set_level())
var hp_scale := 1.0
## draw the robots (false: logic only, as the headless tests run)
var draw := true
## Area3D hit proxies on physics layer 8 (meta "target" / "part", target.take_hit(info)) for code that shoots with
## Godot physics instead of AI.raycast
var hit_proxies := true

## hpbars.js rides FX.update in Inkbolt; here sync() updates the bars with the viewport's current camera
var show_hpbars := true
var hpbars: Object

var W: EnemyWorld
var ENEMIES := {}
var troops: Object
var jets: Object
var rig: Object
var mv_x := 0.0; var mv_z := 0.0; var mv_s := 0.0
var P: Poser
var mat: ShaderMaterial; var light_mat: ShaderMaterial; var key_mat: ShaderMaterial; var key_mat2: ShaderMaterial
var corpse_mat: ShaderMaterial
var ready_ok := false

var _bots: Node3D
var _nodes := {}
var _tp := Target.new()
var _pl := Target.new()
var _ctx := Ctx.new()
var _rctx := Ctx.new()
var _rogues: Array[EnemyRobot] = []
var _push: Array[EnemyRobot] = []
var _sep: Array[EnemyRobot] = []
var _free_token := false
var _hit := {"robot": null, "t": 0.0, "zone": "body"}
var _rob: EnemyRobot
var _T: TypeRec
var _tk := 0.0
var _ta := 0.0
var _frame := 0
var _scenario: RID
var _ax := Vector3.ZERO          # ai.js: `_ax` is re-declared as a zero vector before pulled() and only pulled() sets it
var _q := Quaternion.IDENTITY
var _v := Vector3.ZERO
var _s := Vector3.ONE
var _proxy_root: Node3D
var _proxies: Array = []


# ---------------------------------------------------------------- helpers
func stat(id: String, key: String, fallback: float) -> float:
	var e: Variant = ENEMIES.get(id)
	if e is Dictionary and (e as Dictionary).has(key):
		return float(e[key])
	return fallback


## JS `def.key || fallback`
static func dnum(d: Dictionary, key: String, fallback: float) -> float:
	var val: Variant = d.get(key)
	if val == null or not (val is float or val is int) or float(val) == 0.0:
		return fallback
	return float(val)


func asset_node(name: String) -> Node:
	if _nodes.has(name):
		return _nodes[name]
	return null


func has_asset(name: String) -> bool:
	return _nodes.has(name) and _nodes[name] is MeshInstance3D


func asset_mesh(name: String) -> Mesh:
	var n := asset_node(name)
	assert(n is MeshInstance3D, "INKBOLT asset missing: " + name)
	return (n as MeshInstance3D).mesh


## IB.Assets.socket(name): position local to its parent part, [x, y, z]
func sock(name: String) -> Array:
	var n := asset_node(name)
	assert(n is Node3D, "INKBOLT socket missing: " + name)
	var p: Vector3 = (n as Node3D).position
	return [float(p.x), float(p.y), float(p.z)]


static func clampf2(xx: float, a: float, b: float) -> float:
	return a if xx < a else (b if xx > b else xx)


static func wrap_angle(d: float) -> float:
	while d > PI:
		d -= TAU
	while d < -PI:
		d += TAU
	return d


static func hypot(a: float, b: float) -> float:
	return sqrt(a * a + b * b)


static func hypot3(a: float, b: float, c: float) -> float:
	return sqrt(a * a + b * b + c * c)


func rnd() -> float:
	return EnemyEnv.rand.call()


## windup tell (brief 4.4): the body flashes Paper White twice
func tell(r: EnemyRobot, ph: float) -> void:
	if (ph > 0.05 and ph < 0.3) or (ph > 0.55 and ph < 0.8):
		r.flash = maxf(r.flash, 0.02)


func play(name: String, r: EnemyRobot, gain := 1.0) -> void:
	EnemyEnv.play(name, r.x, r.z, gain)


func tempo() -> Dictionary:
	return tempo_now


func late_boom() -> Dictionary:
	return InkDamage.late_boom(level)


func light_default(r: EnemyRobot) -> int:
	var lit: bool
	if r.alert > 0.0:
		lit = sin(r.alert * 40.0) > 0.0
	else:
		lit = r.state == "chase" or r.state == "keep" or r.state == "windup" or r.state == "attack" or r.state == "recover"
	return PAL["amber"] if lit else LIGHT_DIM


func old_share(L: int) -> float:
	return 1.0 if L < SKIN2_LEVEL else (0.5 if L == SKIN2_LEVEL else (0.25 if L == SKIN2_LEVEL + 1 else 0.0))


func blader_skin(L: int) -> int:
	return 1 if L >= BLADER_SKIN2_LEVEL else 0


# ---------------------------------------------------------------- visual definitions
func _vis_base() -> void:
	VIS["crawler"] = {
		"radius": 0.42, "y0": 0.12, "y1": 0.86, "coreR": 0.17, "shadow": 0.5, "eye": 0.8, "home": "chase",
		"parts": [["Body", 1, "BOT_CRAWLER_Body", {}], ["Leg", 4, "BOT_CRAWLER_Leg", {}], ["Light", 1, "BOT_CRAWLER_Light", {"light": true}],
			["Body2", 1, "BOT_CRAWLER_Body2", {"tint": 2, "opt": true}], ["Leg2", 4, "BOT_CRAWLER_Leg2", {"tint": 2, "opt": true}],
			["Specks", 1, "BOT_CRAWLER_Specks", {"opt": true}]],
		"sockets": _sock_crawler, "init": _init_crawler, "pose": _pose_crawler, "corpse": _corpse_crawler}
	VIS["gunner"] = {
		"radius": 0.44, "y0": 0.22, "y1": 0.86, "coreR": 0.17, "shadow": 0.62, "eye": 1.1, "home": "keep", "wheelR": 0.125,
		"parts": [["Body", 1, "BOT_GUNNER_Body", {}], ["Lid", 1, "BOT_GUNNER_Lid", {}], ["Gun", 1, "BOT_GUNNER_Gun", {}],
			["Wheel", 2, "BOT_GUNNER_Wheel", {}], ["Light", 1, "BOT_GUNNER_Light", {"light": true}]],
		"sockets": _sock_gunner, "pose": _pose_gunner, "corpse": _corpse_gunner}
	VIS["bomber"] = {
		"radius": 0.3, "y0": 0.15, "y1": 0.9, "coreR": 0.13, "shadow": 0.42, "eye": 0.8, "home": "chase", "wheelR": 0.13,
		"parts": [["Body", 1, "BOT_BOMBER_Body", {}], ["Roller", 1, "BOT_BOMBER_Roller", {}], ["Cap", 1, "BOT_BOMBER_Cap", {}],
			["Light", 1, "BOT_BOMBER_Light", {"light": true}]],
		"sockets": _sock_bomber, "pose": _pose_bomber, "lightColor": _light_bomber, "corpse": _corpse_bomber, "onDeath": _on_death_bomber}
	VIS["drone"] = {
		"radius": 0.34, "y0": 0.1, "y1": 0.58, "coreR": 0.13, "shadow": 0.45, "eye": 0.3, "home": "keep", "flying": true, "centre": 0.3,
		"parts": [["Body", 1, "BOT_DRONE_Body", {}], ["Lid", 1, "BOT_DRONE_Lid", {}], ["Rotor", 4, "BOT_DRONE_Rotor", {}],
			["Gun", 1, "BOT_DRONE_Gun", {}], ["Light", 1, "BOT_DRONE_Light", {"light": true}]],
		"sockets": _sock_drone, "pose": _pose_drone, "corpse": _corpse_drone}
	BEH["crawler"] = {"think": _think_crawler}
	BEH["gunner"] = {"think": _think_gunner}
	BEH["bomber"] = {"think": _think_bomber, "tick": _tick_bomber}
	BEH["drone"] = {"think": _think_drone}


func _sock_crawler(v: Dictionary) -> void:
	v["hips"] = [sock("BOT_CRAWLER_HIP0"), sock("BOT_CRAWLER_HIP1"), sock("BOT_CRAWLER_HIP2"), sock("BOT_CRAWLER_HIP3")]
	var c := sock("BOT_CRAWLER_CORE")
	v["coreY"] = c[1]; v["coreZ"] = 0.0


func _init_crawler(r: EnemyRobot, _opts: Dictionary) -> void:
	r.skin = 1 if rnd() >= old_share(level if level != 0 else 1) else 0
	if r.skin == 0:
		return
	var dark := rnd() < 0.5
	r.has_tint = true
	r.tint = InkLook.rgb(SKIN2["black"] if dark else SKIN2["grey"])
	r.tint2 = InkLook.rgb(SKIN2["grey"] if dark else SKIN2["black"])
	r.split = "black" if dark else "grey"
	r.specks = rnd() < float(SKIN2["specks"])


func _pose_crawler(r: EnemyRobot, Pz: Poser) -> void:
	var v: Dictionary = VIS["crawler"]
	var bob := absf(sin(r.walk * 2.0)) * 0.05
	var crouch := r.crouch
	var bodyY := bob - crouch * 0.12
	var sk := r.skin == 1
	var B := "Body2" if sk else "Body"
	var L := "Leg2" if sk else "Leg"
	Pz.set_part(B, 0, 0.0, bodyY, 0.0, 0.0, 1.0)
	if sk and r.specks:
		Pz.set_part("Specks", 0, 0.0, bodyY, 0.0, 0.0, 1.0)
	var hips: Array = v["hips"]
	for i in 4:
		var h: Array = hips[i]
		var ph := sin(r.walk * 2.0 + (i % 2) * PI)
		var sc: float = (h[1] + bodyY) / h[1] * (1.0 + ph * 0.06)
		Pz.set_part(L, i, h[0], h[1] + bodyY, h[2], 0.0, maxf(0.5, sc))
	Pz.set_part("Light", 0, 0.12, 1.08 + bodyY, -0.08, 0.0, 1.0)


func _corpse_crawler(v: Dictionary, add: Callable) -> void:
	add.call("BOT_CRAWLER_Body", Transform3D.IDENTITY)
	for h: Array in v["hips"]:
		add.call("BOT_CRAWLER_Leg", Transform3D(Basis.IDENTITY, Vector3(h[0], h[1], h[2])))


func _sock_gunner(v: Dictionary) -> void:
	var c := sock("BOT_GUNNER_CORE")
	v["coreY"] = c[1]; v["coreZ"] = c[2]
	v["hinge"] = sock("BOT_GUNNER_HINGE"); v["pivot"] = sock("BOT_GUNNER_GUNPIVOT"); v["light"] = sock("BOT_GUNNER_LIGHT")
	v["muzzle"] = sock("BOT_GUNNER_GUN"); v["wheels"] = [sock("BOT_GUNNER_WHEEL0"), sock("BOT_GUNNER_WHEEL1")]


func _pose_gunner(r: EnemyRobot, Pz: Poser) -> void:
	var v: Dictionary = VIS["gunner"]
	var wheels: Array = v["wheels"]
	var w: Array = wheels[0]
	for i in 2:
		Pz.root().tv(wheels[i]).rx(r.roll).emit("Wheel", i)
	var bob := absf(sin(r.roll * 2.5)) * 0.012 * minf(1.0, r.tilt * 8.0)
	Pz.root().t(0.0, w[1] + bob, w[2]).rx(-r.tilt).rz(r.wob).t(0.0, -w[1], -w[2]).emit("Body", 0)
	Pz.push().tv(v["hinge"]).rx(-r.lid).emit("Lid", 0).pop()
	Pz.push().tv(v["pivot"]).rx(-r.aim).t(0.0, 0.0, r.gunOut - r.kick * 0.06).emit("Gun", 0).pop()
	Pz.tv(v["light"]).emit("Light", 0)


func _corpse_gunner(v: Dictionary, add: Callable) -> void:
	var hg: Array = v["hinge"]; var pv: Array = v["pivot"]
	add.call("BOT_GUNNER_Body", Transform3D.IDENTITY)
	add.call("BOT_GUNNER_Lid", Transform3D(Basis.IDENTITY, Vector3(hg[0], hg[1], hg[2])))
	add.call("BOT_GUNNER_Gun", Transform3D(Basis(Vector3.RIGHT, 0.4), Vector3(pv[0], pv[1], pv[2])))
	for h: Array in v["wheels"]:
		add.call("BOT_GUNNER_Wheel", Transform3D(Basis.IDENTITY, Vector3(h[0], h[1], h[2])))


func _sock_bomber(v: Dictionary) -> void:
	var c := sock("BOT_BOMBER_CORE")
	v["coreY"] = c[1]; v["coreZ"] = c[2]
	v["axle"] = sock("BOT_BOMBER_AXLE"); v["cap"] = sock("BOT_BOMBER_CAP"); v["wick"] = sock("BOT_BOMBER_WICK")


func _pose_bomber(r: EnemyRobot, Pz: Poser) -> void:
	var v: Dictionary = VIS["bomber"]
	var a: Array = v["axle"]
	var lit := r.fuse > 0.0
	Pz.root().tv(a).rx(r.roll).emit("Roller", 0)
	var jit := sin(r.st * 70.0) * 0.05 if lit else sin(r.idleT * 9.0) * 0.012
	var sw := 0.06 * (1.0 - r.fuse / r.fuse0) if lit else 0.0
	Pz.root().tv(a).rx(r.tilt).rz(jit + r.wob).t(-a[0], -a[1], -a[2]).s(1.0 + sw, 1.0 + sw * 0.5, 1.0 + sw).emit("Body", 0)
	Pz.tv(v["cap"]).t(0.0, r.capPop * 0.07, 0.0).ry(r.capPop * r.st * 9.0).rx(r.capPop * 0.25).emit("Cap", 0)
	var spk: float
	if lit:
		spk = 0.9 + rnd() * 0.8
	else:
		spk = 0.55 if (r.state == "chase" or r.alert > 0.0) else 0.35
	Pz.tv(v["wick"]).ry(r.st * 13.0).s(spk, spk, spk).emit("Light", 0)


func _light_bomber(r: EnemyRobot) -> int:
	if r.fuse > 0.0:
		var k := int(r.st * 25.0)
		return PAL["paper"] if k % 3 == 0 else (PAL["amber"] if k % 3 == 1 else PAL["red"])
	return light_default(r)


func _corpse_bomber(v: Dictionary, add: Callable) -> void:
	var a: Array = v["axle"]; var c: Array = v["cap"]
	add.call("BOT_BOMBER_Body", Transform3D.IDENTITY)
	add.call("BOT_BOMBER_Roller", Transform3D(Basis.IDENTITY, Vector3(a[0], a[1], a[2])))
	add.call("BOT_BOMBER_Cap", Transform3D(Basis.IDENTITY, Vector3(c[0], c[1], c[2])))


func _on_death_bomber(r: EnemyRobot, quiet: bool) -> void:
	if quiet or not EnemyEnv.can_explode():
		return
	var d := r.def
	EnemyEnv.explode(r.x, r.y + 0.45, r.z, dnum(d, "blastRadius", 3.0), 0.0 if (r.rogue > 0.0 or r.rogueEnd) else dnum(d, "damage", 35.0) * r.dmgMul,
		dnum(d, "robotDamage", 45.0) * hpMul, r)


func _sock_drone(v: Dictionary) -> void:
	var c := sock("BOT_DRONE_CORE")
	v["coreY"] = c[1]; v["coreZ"] = c[2]
	v["lid"] = sock("BOT_DRONE_LID"); v["pivot"] = sock("BOT_DRONE_GUNPIVOT"); v["muzzle"] = sock("BOT_DRONE_GUN"); v["light"] = sock("BOT_DRONE_LIGHT")
	v["rotors"] = [sock("BOT_DRONE_ROTOR0"), sock("BOT_DRONE_ROTOR1"), sock("BOT_DRONE_ROTOR2"), sock("BOT_DRONE_ROTOR3")]


func _pose_drone(r: EnemyRobot, Pz: Poser) -> void:
	var v: Dictionary = VIS["drone"]
	var c: float = v["centre"]
	Pz.root().t(0.0, c, 0.0).rx(r.bankX).rz(r.bankZ + r.wob).t(0.0, -c, 0.0).emit("Body", 0)
	Pz.push().tv(v["pivot"]).rx(-r.aim).t(0.0, 0.0, -r.kick * 0.04).emit("Gun", 0).pop()
	Pz.tv(v["lid"]).t(0.0, r.lid * 0.13, 0.0).emit("Lid", 0)
	var rotors: Array = v["rotors"]
	for i in 4:
		Pz.push().tv(rotors[i]).ry((r.spin if (i & 1) else -r.spin) + i).emit("Rotor", i).pop()
	Pz.tv(v["light"]).emit("Light", 0)


func _corpse_drone(v: Dictionary, add: Callable) -> void:
	var l: Array = v["lid"]; var pv: Array = v["pivot"]
	add.call("BOT_DRONE_Body", Transform3D.IDENTITY)
	add.call("BOT_DRONE_Lid", Transform3D(Basis.IDENTITY, Vector3(l[0], l[1], l[2])))
	var rotors: Array = v["rotors"]
	for i in 4:
		var q: Array = rotors[i]
		add.call("BOT_DRONE_Rotor", Transform3D(Basis(Vector3.UP, i * 0.8), Vector3(l[0] + q[0], l[1] + q[1], l[2] + q[2])))
	add.call("BOT_DRONE_Gun", Transform3D(Basis.IDENTITY, Vector3(pv[0], pv[1], pv[2])))


# ---------------------------------------------------------------- init (AI.init)
func _init() -> void:
	name = "EnemyAI"
	P = Poser.new()
	P.ai = self
	_ctx.player = _pl
	_rctx.player = _tp
	_rctx.hurt = _hurt_target
	ENEMIES = InkData.enemies()
	_vis_base()
	troops = load("res://scripts/enemies/troops.gd").new(self) if ResourceLoader.exists("res://scripts/enemies/troops.gd") else null
	jets = load("res://scripts/enemies/jets.gd").new(self) if ResourceLoader.exists("res://scripts/enemies/jets.gd") else null


func _ready() -> void:
	init_ai()


func _exit_tree() -> void:
	_free_instances()


func _load_assets() -> void:
	if _bots != null:
		return
	_bots = (load("res://assets/models/fps-bots.glb") as PackedScene).instantiate()
	for n in _bots.find_children("*", "", true, false):
		_nodes[String(n.name)] = n
	# launcher models and the rocket (fps-weapons.glb): the Rocket Soldier's launcher, enemy rockets
	if ResourceLoader.exists("res://assets/models/fps-weapons.glb"):
		var w: Node = (load("res://assets/models/fps-weapons.glb") as PackedScene).instantiate()
		for n in w.find_children("*", "", true, false):
			var nm := String(n.name)
			if nm.begins_with("WPN_HOTHEAD") or nm.begins_with("WPN_MURMUR") or nm == "PROJ_Rocket":
				_nodes[nm] = n
		_weapons_scene = w
var _weapons_scene: Node


func init_ai() -> void:
	if ready_ok:
		return
	_load_assets()
	if is_inside_tree():
		_scenario = get_world_3d().scenario
	mat = EnemyEnv.shadowed(InkLook.actor_material("bots"))
	light_mat = EnemyEnv.shadowed(InkLook.actor_material("bots", {"light": true}))
	key_mat = EnemyEnv.shadowed(InkLook.actor_material("bots", {"key_tint": 1}))
	key_mat2 = EnemyEnv.shadowed(InkLook.actor_material("bots", {"key_tint": 2}))
	corpse_mat = ShaderMaterial.new()
	corpse_mat.shader = load("res://shaders/enemies/corpse.gdshader")
	InkLook._register(corpse_mat, "toon", "robot")
	for id: String in VIS.keys():
		var v: Dictionary = VIS[id]
		var T := TypeRec.new()
		T.id = id; T.vis = v
		(v["sockets"] as Callable).call(v)
		for pd: Array in v["parts"]:
			var o: Dictionary = pd[3]
			var Pt := Part.new()
			Pt.name = pd[0]; Pt.count = pd[1]; Pt.mesh = asset_mesh(pd[2])
			Pt.light = o.get("light", false)
			var tn: Variant = o.get("tint", 0)
			Pt.tint = (1 if tn else 0) if tn is bool else int(tn)
			Pt.opt = o.get("opt", false)
			Pt.lc = o.get("lightColor")
			Pt.mat = light_mat if Pt.light else (key_mat2 if Pt.tint == 2 else (key_mat if Pt.tint != 0 else mat))
			var n: int = CAP * Pt.count
			Pt.rids.resize(n); Pt.shown.resize(n); Pt.stamp.resize(n); Pt.xf.resize(n); Pt.fx.resize(n)
			T.parts[Pt.name] = Pt
			T.part_list.append(Pt)
		# corpse geometry: whole robot in rest pose, all ink
		var verts := PackedVector3Array()
		var idx := PackedInt32Array()
		(v["corpse"] as Callable).call(v, func(asset: String, m: Transform3D) -> void: _merge(verts, idx, asset_mesh(asset), m))
		var am := ArrayMesh.new()
		var arr := []
		arr.resize(Mesh.ARRAY_MAX)
		arr[Mesh.ARRAY_VERTEX] = verts
		arr[Mesh.ARRAY_INDEX] = idx
		am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
		T.corpse_mesh = am
		T.corpse_rids.resize(CORPSE_CAP); T.corpse_shown.resize(CORPSE_CAP); T.corpse_xf.resize(CORPSE_CAP)
		for k in CORPSE_CAP:
			T.corpses.append(Corpse.new())
		for sl in CAP:
			var r := _new_robot(id, sl)
			T.slots.append(r); robots.append(r)
		types[id] = T; typeList.append(T)
	if troops != null:
		troops.init_runtime()
	if jets != null:
		jets.init_runtime()
	if ResourceLoader.exists("res://scripts/enemies/trooperrig.gd"):
		rig = load("res://scripts/enemies/trooperrig.gd").new(self)
		rig.init_rig()
	ready_ok = true


static func _merge(verts: PackedVector3Array, idx: PackedInt32Array, mesh: Mesh, m: Transform3D) -> void:
	var a := mesh.surface_get_arrays(0)
	var pv: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
	var pi: PackedInt32Array = a[Mesh.ARRAY_INDEX]
	var base := verts.size()
	for p in pv:
		verts.append(m * p)
	for i in pi:
		idx.append(base + i)


func _new_robot(type: String, slot: int) -> EnemyRobot:
	var r := EnemyRobot.new()
	r.type = type; r.slot = slot
	var d: Variant = ENEMIES.get(type)
	r.def = d if d is Dictionary else {}
	r.v = VIS[type]
	r.losT = rnd() * 0.2
	r.zig = rnd() * 6.0
	r.idleT = rnd() * 5.0
	r.spin = rnd() * 6.0
	r.fizzT = rnd()
	return r


func set_world(w: EnemyWorld) -> void:
	W = w


func clear() -> void:
	for r in robots:
		r.on = false; r.state = "off"; r.token = false; r.fuse = 0.0; r.rogue = 0.0; r.wet = 0.0; r.tgt = null
	cloaked = false
	for T in typeList:
		for c in T.corpses:
			c.on = false
	tokens = 0
	if troops != null:
		troops.clear_runtime()
	if jets != null:
		jets.er_clear()
	if rig != null:
		rig.clear()
	if hpbars != null:
		hpbars.clear()


func set_level(L: int) -> void:
	level = L
	tokenMax = 3 + int(floor(L / 5.0))
	hpMul = InkDamage.enemy_hp_mul(L) * hp_scale
	dmgMul = InkDamage.enemy_dmg_mul(L)
	rangedMul = 0.75 if L <= 7 else 1.0
	tempo_now = InkDamage.enemy_tempo(L)
	var pj := EnemyEnv.proj()
	if pj != null and pj.get("ranged_mul") != null:
		pj.set("ranged_mul", rangedMul)


# ---------------------------------------------------------------- spawn cans
## AI.setupCans(level): the hinged lids of the level's spawn cans (the map port builds them: zone.spawns[k].can)
func setup_cans() -> void:
	cans = []
	if W == null:
		return
	var zk := EnemyEnv.cls("ZoneKits")
	if zk != null and zk.get("can") is Dictionary:
		var c0: Dictionary = zk.get("can")
		for k: String in ["hingeY", "hingeZ"]:
			CAN[k] = float(c0[k])
		CAN["ready"] = bool(c0.get("ready", false))
	for Z: Object in W.zones:
		var sps: Variant = Z.get("spawns")
		if not (sps is Array):
			continue
		var i := 0
		for sp: Variant in sps:
			if sp is Dictionary and (sp as Dictionary).get("can") is Dictionary:
				var c: Dictionary = sp["can"]
				_can_yaw(c, fmod(i * 2.39996, TAU))
				cans.append(c)
			i += 1


func _can_yaw(c: Dictionary, yaw: float) -> void:
	c["yaw"] = yaw
	var piv: Variant = c.get("piv")
	if piv is Node3D and is_instance_valid(piv):
		(piv as Node3D).rotation.y = yaw
		(piv as Node3D).position = Vector3(float(c["x"]) + sin(yaw) * float(CAN["hingeZ"]), float(c["y"]) + float(CAN["hingeY"]), float(c["z"]) + cos(yaw) * float(CAN["hingeZ"]))


func _can_at(x: float, z: float) -> Variant:
	var best := 0.36
	var bc: Variant = null
	for c: Dictionary in cans:
		var d := absf(float(c["x"]) - x) + absf(float(c["z"]) - z)
		if d < best:
			best = d; bc = c
	return bc


## lid: kicked open when a robot pops out, held open while it climbs out, then swings shut with a clatter and settles
func update_cans(dt: float) -> void:
	for c: Dictionary in cans:
		var hold: float = c["hold"]; var a: float = c["a"]; var vv: float = c["v"]
		if hold <= 0.0 and a == 0.0 and vv == 0.0:
			continue
		hold -= dt
		var tgt: float = CAN["open"] if hold > 0.0 else 0.0
		vv += (float(CAN["spring"]) * (tgt - a) - float(CAN["damp"]) * vv) * dt
		a += vv * dt
		if a > float(CAN["open"]) + 0.25:
			a = float(CAN["open"]) + 0.25; vv = minf(0.0, vv)
		if a < 0.0:
			if vv < -2.5:
				if EnemyEnv.fx_on():
					EnemyEnv.puff(c["x"], float(c["y"]) + float(CAN["hingeY"]), c["z"], 3, PAL["ink"], 0.1, 0.3, 1.2)
				EnemyEnv.play("clank", c["x"], c["z"], 0.35)
			a = 0.0
			vv = -vv * float(CAN["bounce"]) if absf(vv) > 1.2 else 0.0
		if hold <= 0.0 and absf(a) < 0.004 and absf(vv) < 0.05:
			a = 0.0; vv = 0.0
		c["hold"] = hold; c["a"] = a; c["v"] = vv
		var piv: Variant = c.get("piv")
		if piv is Node3D and is_instance_valid(piv):
			(piv as Node3D).rotation.x = -a


func can_state() -> Array:
	var out := []
	for c: Dictionary in cans:
		out.append({"a": snappedf(float(c["a"]), 0.001), "hold": float(c["hold"]) > 0.0})
	return out


static func ease3(xx: float) -> float:
	return xx * xx * (3.0 - 2.0 * xx)


func _spawn_pose(r: EnemyRobot, dt: float, fly: bool) -> void:
	var t := r.st
	var sy := r.canY
	var rim: float = sy + float(CAN["hingeY"]) + 0.05
	var c: Variant = r.can
	if c != null and t < 0.6:
		c["hold"] = maxf(float(c["hold"]), 0.45)
	if t < 0.2:
		var k0 := t / 0.2
		r.x = r.canX; r.z = r.canZ; r.y = sy + 0.05 + 0.15 * k0; r.crouch = 1.0; r.squash = 0.35 * (1.0 - k0)
		if c != null and t >= 0.06 and float(c["v"]) == 0.0 and float(c["a"]) < 0.1:
			_can_yaw(c, atan2(r.tx - r.canX, r.tz - r.canZ))   # hinge on the side away from the hop: the lid flips back
			c["v"] = CAN["popV"]
			if EnemyEnv.fx_on():
				EnemyEnv.puff(r.canX, rim, r.canZ, 5, PAL["ink"], 0.14, 0.4, 2.2)
	elif t < 0.45:
		var k1 := ease3((t - 0.2) / 0.25)
		r.x = r.canX; r.z = r.canZ; r.y = sy + 0.2 + (rim - 0.15 - (sy + 0.2)) * k1; r.crouch = 1.0 - k1 * 0.4; r.squash = -0.18 * sin(k1 * PI)
	else:
		var k := minf(1.0, (t - 0.45) / (SPAWN_T - 0.45))
		var kk := ease3(k)
		r.x = r.canX + (r.tx - r.canX) * kk; r.z = r.canZ + (r.tz - r.canZ) * kk
		if fly:
			var hov := r.landY + r.hy
			if r.ceil < INF:
				hov = minf(hov, maxf(r.landY + 0.5, r.ceil - float(r.v["y1"]) - 0.2))
			r.y = rim - 0.15 + (hov - (rim - 0.15)) * kk + sin(k * PI) * 0.35
			r.crouch = 0.0; r.squash = 0.0
		else:
			var a := rim - 0.15
			var b := r.landY
			r.y = a + (b - a) * k + sin(k * PI) * (0.7 + maxf(0.0, a - b) * 0.25)
			r.crouch = maxf(0.0, 0.6 - k * 1.5)
			r.squash = -0.12 * (1.0 - k / 0.25) if k < 0.25 else 0.0
	r.walk += dt * 6.0


## AI.spawn(type, x, z, zone, tx, tz, opts): opts {pose, y, dmgScale}
func spawn(type: String, x: float, z: float, zone: int, tx: float, tz: float, opts: Dictionary = {}) -> EnemyRobot:
	if not ready_ok:
		init_ai()
	if not types.has(type):
		return null
	var T: TypeRec = types[type]
	var r: EnemyRobot = null
	for i in CAP:
		if not T.slots[i].on:
			r = T.slots[i]
			break
	if r == null:
		return null
	var v: Dictionary = VIS[type]
	var pose: bool = opts.get("pose", false)
	var fly: bool = v.get("flying", false)
	r.on = true; r.zone = zone; r.state = "pose" if pose else "spawn"; r.st = 0.0; r.pose = pose
	r.hp = stat(type, "hp", 30.0) * hpMul; r.maxHp = r.hp
	r.sx = x; r.sz = z; r.x = x; r.z = z; r.tx = tx; r.tz = tz
	r.hy = stat(type, "hover", 3.0) - float(v["centre"]) if fly else 0.0
	r.sy = dnum(opts, "y", 0.0)
	r.y = r.sy + (r.hy if pose else 1.0)
	r.vx = 0.0; r.vz = 0.0; r.kx = 0.0; r.kz = 0.0; r.flash = 0.0; r.crouch = 0.0; r.token = false; r.alert = 0.0; r.blind = 0.0
	r.cool = 0.6 + rnd() * 1.2; r.thinkT = 0.0; r.mode = "approach"; r.sdir = -1.0 if rnd() < 0.5 else 1.0; r.bump = 0.0; r.lost = 0.0
	r.tilt = 0.0; r.wob = 0.0; r.pull = 0.0; r.pullTgt = 0.0; r.lid = 0.0; r.aim = -0.45; r.gunOut = 0.0; r.kick = 0.0; r.bankX = 0.0; r.bankZ = 0.0; r.fuse = 0.0; r.capPop = 0.0
	r.yaw = atan2(tx - x, tz - z); r.walk = rnd() * 3.0; r.dmgMul = dmgMul * dnum(opts, "dmgScale", 1.0)
	r.rogue = 0.0; r.rogueEnd = false; r.wet = 0.0; r.tgt = null; r.tgtT = 0.0; r.slowT = 0.0
	r.fy = 0.0; r.gy = 0.0; r.fvy = 0.0; r.hop = 0.0
	r.close = true; r.held = false; r.navT = 0.0; r.ign = null; r.ignT = 0.0; r.rtT = 0.0; r.ceil = INF; r.ceilT = 0.0; r.squash = 0.0
	r.canX = x; r.canZ = z; r.canY = r.sy
	r.leash = 0.0
	r.maxShield = 0.0; r.shield = 0.0
	if v.has("init"):
		(v["init"] as Callable).call(r, opts)
	r.can = null if pose else _can_at(x, z)
	if not pose:
		r.landY = W.floor_at(tx, tz, r.sy + STEP_UP) if W != null else r.sy
		r.fy = r.landY
		r.ceil = fly_ceil(r) if (fly and W != null) else INF
		r.x = x; r.z = z; r.y = r.sy + 0.05
	robot_spawned.emit(r)
	return r


## spawn(type, pos, opts): the game loop's entry. opts: zone (default: the zone containing pos, else 0), tx / tz
## (where it hops to; default pos), pose, dmgScale. pos.y = the floor the spawn can stands on.
func spawn_at(type: String, pos: Vector3, opts: Dictionary = {}) -> EnemyRobot:
	var zi: int = opts.get("zone", -2)
	if zi == -2:
		zi = 0
		if W != null:
			for i in W.zone_count():
				var Z := W.zone(i)
				if pos.x > float(Z.ox) and pos.x < float(Z.ox) + float(Z.w) and pos.z > float(Z.oz) and pos.z < float(Z.oz) + float(Z.h):
					zi = i
					break
	var o := opts.duplicate()
	o["y"] = pos.y
	return spawn(type, pos.x, pos.z, zi, float(opts.get("tx", pos.x)), float(opts.get("tz", pos.z)), o)


## Open-world garrison (no spawn can): a robot standing at (x, z) on the floor there, facing yaw, belonging to fight
## area `area` (EnemyWorld.open zone index; -2: the area containing the spot, -1: none), in state 'idle' (ai.js idle:
## wanders, wakes on sight in its 60 degree cone, on hearing (hear()) and on damage). It is set up exactly as a robot
## that has just climbed out of its can (ai.js 'spawn' landing) minus the hop, the dust and the landing squash.
## opts: the spawn opts (dmgScale; y: the floor height it stands on, default the ground there: pass a deck's top to
## post it up on a deck or a roof), plus
##   state  "idle" (default) | "alert" (awake now)
##   leash  metres: idle wander goals are picked within this radius of the post instead of round the robot's
##          current spot (an open-world addition: ai.js' idle walk drifts without limit). 0 = ai.js exactly. Default 5.
## Returns the robot (null: the type's 40 slots are all in use).
func spawn_garrison(type: String, x: float, z: float, yaw: float, area := -2, opts: Dictionary = {}) -> EnemyRobot:
	if area == -2:
		area = W.zone_at(x, z) if W != null else 0
	var o := opts.duplicate()
	if W != null and not o.has("y"):
		o["y"] = W.ground_at(x, z)   # spawn() stands it on the floor at most a step above this
	var r := spawn(type, x, z, area, x, z, o)
	if r == null:
		return null
	var fly: bool = r.v.get("flying", false)
	r.x = x; r.z = z
	r.fy = W.floor_at(x, z, r.sy + STEP_UP) if W != null else 0.0
	r.gy = r.fy; r.fvy = 0.0; r.hop = 0.0; r.landY = r.fy
	r.crouch = 0.0; r.squash = 0.0; r.can = null
	if fly:
		r.ceil = fly_ceil(r); r.y = fly_y(r)
	else:
		r.y = r.gy
	r.yaw = yaw
	r.wx = x; r.wz = z; r.wanderT = rnd() * 2.0
	r.seesPlayer = false; r.lost = 0.0   # a reused slot keeps its last sight result (a can spawn refreshes it while it hops)
	r.postX = x; r.postZ = z; r.leash = dnum(opts, "leash", 5.0)
	set_state(r, str(opts.get("state", "idle")))
	return r


## level start: build n trooper rigs ahead (instantiating one costs a few ms; three.js clones them on first use too)
func prewarm(n_rigs: int) -> void:
	if not ready_ok:
		init_ai()
	if rig != null:
		rig.prewarm(n_rigs)


func alive(zone := -99) -> int:
	var n := 0
	for r in robots:
		if r.on and r.state != "pose" and not (r.rogue > 0.0) and (zone == -99 or r.zone == zone):
			n += 1
	return n


func kill_all(zone := -99, cb: Variant = null) -> void:
	for r in robots:
		if r.on and r.state != "pose" and not (r.rogue > 0.0) and (zone == -99 or r.zone == zone):
			kill(r, cb, true)


func despawn(zone := -99) -> void:
	for r in robots:
		if r.on and (zone == -99 or r.zone == zone):
			release_token(r)
			r.on = false; r.state = "off"; r.fuse = 0.0
	if troops != null:
		troops.clear_runtime()
	if jets != null:
		jets.er_clear()
	if rig != null:
		rig.clear()


func release_token(r: EnemyRobot) -> void:
	if r.token:
		r.token = false
		tokens = maxi(0, tokens - 1)


func set_state(r: EnemyRobot, s: String) -> void:
	if (s != "windup" and s != "attack") and r.token and s != "recover":
		release_token(r)
	r.state = s; r.st = 0.0


## attack tokens ration the robots attacking the player at once; robot-vs-robot fights (rogues) need none
func take_token(r: EnemyRobot) -> bool:
	if _free_token:
		return true
	if r.token or tokens >= tokenMax:
		return r.token
	r.token = true; tokens += 1
	return true


## hearing: wake robots within radius
func hear(x: float, z: float, radius: float) -> void:
	for r in robots:
		if not r.on or r.state != "idle":
			continue
		var dx := r.x - x
		var dz := r.z - z
		if dx * dx + dz * dz < radius * radius:
			set_state(r, "alert")


## Pop Flash: stop attacking, spin slowly for secs
func blind(r: EnemyRobot, secs := 0.0) -> void:
	if not r.on or r.state == "spawn" or r.state == "pose":
		return
	set_state(r, "blinded")
	r.blind = secs if secs != 0.0 else 3.5


static func _valid(cb: Variant) -> bool:
	return cb is Callable and (cb as Callable).is_valid()


## AI.damage(r, dmg, opts, onKill): true if killed. opts: {stagger, kx, kz}
func damage(r: EnemyRobot, dmg: float, opts: Dictionary = {}, on_kill: Variant = null) -> bool:
	if r == null or not r.on or r.state == "spawn" or r.state == "pose":
		return false
	if r.rogue > 0.0:
		on_kill = null
	var vd := r.v
	if vd.has("onDamage"):
		dmg = (vd["onDamage"] as Callable).call(r, dmg, opts)
		if not (dmg > 0.0):
			r.flash = 0.06
			if r.state == "idle":
				set_state(r, "alert")
			return false
	r.hp -= dmg; r.flash = 0.06
	if r.state == "idle":
		set_state(r, "alert")
	if r.hp <= 0.0:
		if _valid(on_kill) and rogueChance > 0.0 and not r.def.get("boss", false) and rnd() < rogueChance:
			make_rogue(r, rogueTime)
			(on_kill as Callable).call(r)
			_paid(r)
			return true
		kill(r, on_kill)
		return true
	if (dmg >= r.maxHp * 0.25 or opts.get("stagger", false)) and not (vd.has("noStagger") and (vd["noStagger"] as Callable).call(r)):
		set_state(r, "stagger")
		r.kx = float(opts.get("kx", 0.0)); r.kz = float(opts.get("kz", 0.0)); r.crouch = 0.0
	return false


## AI.kill: ink silhouette + chunks; onKill only for kills the player earned; quiet skips death effects
func kill(r: EnemyRobot, on_kill: Variant = null, quiet := false) -> void:
	if not r.on:
		return
	var soldier: bool = rig != null and rig.ready and rig.TYPES.has(r.type)
	var x0 := r.x
	var z0 := r.z
	release_token(r)
	r.on = false; r.state = "off"
	var T: TypeRec = types[r.type]
	var c: Corpse = null
	var v := r.v
	for i in CORPSE_CAP:
		if not T.corpses[i].on:
			c = T.corpses[i]; c.idx = i
			break
	if c == null:
		var oldest := 0
		for i in range(1, CORPSE_CAP):
			if T.corpses[i].t > T.corpses[oldest].t:
				oldest = i
		c = T.corpses[oldest]; c.idx = oldest
	c.on = true; c.t = 0.0; c.x = r.x; c.y = r.y; c.vy = 0.0; c.z = r.z; c.yaw = r.yaw; c.tip = 1.0 if rnd() < 0.5 else -1.0; c.fy = r.fy
	c.spin = (v["deathSpin"] as Callable).call(r) if v.has("deathSpin") else 0.0
	var my := r.y + 0.5
	if EnemyEnv.boom_ready():
		EnemyEnv.robot_death(r, quiet)
	elif EnemyEnv.fx_on():
		EnemyEnv.chunk(r.x, my, r.z, 3 + int(rnd() * 4.0), 3.0)
		EnemyEnv.puff(r.x, my, r.z, 6, PAL["ink"], 0.25, 0.7, 3.0)
	r.fuse = 0.0
	var was_rogue := r.rogue > 0.0 or r.rogueEnd
	if v.has("onDeath"):
		(v["onDeath"] as Callable).call(r, quiet)
	# a rogue self-destructs: a blast that only hurts robots
	if was_rogue and not quiet and not v.has("onDeath") and EnemyEnv.can_explode():
		EnemyEnv.explode(r.x, r.y + 0.45, r.z, 2.6, 0.0, 30.0 * hpMul, r)
	r.rogue = 0.0; r.rogueEnd = false; r.wet = 0.0; r.tgt = null
	var paid := false
	if _valid(on_kill) and not was_rogue:
		(on_kill as Callable).call(r)
		_paid(r)
		paid = true
	# trooperrig.js: no ink corpse for the troopers, the rig is the body
	if soldier and rig.die(r):
		for cc in T.corpses:
			if cc.on and cc.t == 0.0 and cc.x == x0 and cc.z == z0:
				cc.on = false
	robot_died.emit(r, paid)


func _paid(r: EnemyRobot) -> void:
	if r.v.has("onPlayerKill"):
		(r.v["onPlayerKill"] as Callable).call(r)


## Handy Helpers: r fights for the player until destroyed
func make_rogue(r: EnemyRobot, t := 0.0) -> bool:
	if not r.on or r.state == "pose":
		return false
	release_token(r)
	r.rogue = t if t != 0.0 else (rogueTime if rogueTime != 0.0 else 15.0)
	r.rogueEnd = false
	var hm: Array = rogueHpMul if rogueHpMul.size() >= 2 else [1.0, 1.0]
	r.maxHp *= float(hm[0]) + rnd() * (float(hm[1]) - float(hm[0])); r.hp = r.maxHp
	r.crouch = 0.0; r.kx = 0.0; r.kz = 0.0
	if not r.v.get("flying", false):
		r.hop = 0.0; r.y = r.gy
	set_state(r, "alert"); r.flash = 0.25
	EnemyEnv.status_clear_robot(r)
	var y := r.y + 0.6
	if EnemyEnv.boom_ready():
		EnemyEnv.zap(r.x, y, r.z, 1.3, PAL["teal"])
		EnemyEnv.word("CLANG!", r.x, y + 0.9, r.z, 1.5)
	if EnemyEnv.fx_on():
		EnemyEnv.puff(r.x, y, r.z, 8, PAL["teal"], 0.12, 0.4, 3.0)
	play("clank", r, 0.9)
	return true


func _rogue_end(r: EnemyRobot) -> void:
	r.rogue = 0.0; r.rogueEnd = true
	kill(r, null)


# ---------------------------------------------------------------- hitscan
static func ray_capsule(ox: float, oy: float, oz: float, dx: float, dy: float, dz: float, cx: float, cz: float, y0: float, y1: float, rad: float) -> float:
	var best := INF
	var px := ox - cx
	var pz := oz - cz
	var a := dx * dx + dz * dz
	if a > 1e-8:
		var b := 2.0 * (px * dx + pz * dz)
		var c := px * px + pz * pz - rad * rad
		var disc := b * b - 4.0 * a * c
		if disc >= 0.0:
			var t := (-b - sqrt(disc)) / (2.0 * a)
			if t > 0.0:
				var y := oy + dy * t
				if y >= y0 and y <= y1:
					best = t
	var ts := ray_sphere(ox, oy, oz, dx, dy, dz, cx, y0, cz, rad)
	if ts < best:
		best = ts
	ts = ray_sphere(ox, oy, oz, dx, dy, dz, cx, y1, cz, rad)
	if ts < best:
		best = ts
	return best


static func ray_sphere(ox: float, oy: float, oz: float, dx: float, dy: float, dz: float, cx: float, cy: float, cz: float, rad: float) -> float:
	var px := ox - cx; var py := oy - cy; var pz := oz - cz
	var b := px * dx + py * dy + pz * dz
	var c := px * px + py * py + pz * pz - rad * rad
	var disc := b * b - c
	if disc < 0.0:
		return INF
	var t := -b - sqrt(disc)
	return t if t > 0.0 else INF


## AI.raycast(ox, oy, oz, dx, dy, dz, maxT, skip): {robot, t, zone: 'body' | 'core' | 'head'} or null.
## skip: a robot or an Array of robots
func raycast(ox: float, oy: float, oz: float, dx: float, dy: float, dz: float, max_t: float, skip: Variant = null) -> Variant:
	var best := max_t
	var br: EnemyRobot = null
	var bz := "body"
	var skip_arr: Array = skip if skip is Array else []
	for r in robots:
		if not r.on or r.state == "pose" or is_same(r, skip) or (r.rogue > 0.0 and not hitRogues) or (not skip_arr.is_empty() and skip_arr.has(r)):
			continue
		var v := r.v
		var rad: float = v["radius"]
		var bodyY := r.y - r.crouch * 0.12
		var tb := ray_capsule(ox, oy, oz, dx, dy, dz, r.x, r.z, bodyY + float(v["y0"]) + rad * 0.5, bodyY + float(v["y1"]) - rad * 0.5, rad)
		var sy := sin(r.yaw)
		var cy := cos(r.yaw)
		var cz: float = v["coreZ"]
		var tc := ray_sphere(ox, oy, oz, dx, dy, dz, r.x + sy * cz, bodyY + float(v["coreY"]), r.z + cy * cz, v["coreR"])
		var th := INF
		if v.has("headR") and float(v["headR"]) != 0.0:
			var hz: float = v.get("headZ", 0.0)
			th = ray_sphere(ox, oy, oz, dx, dy, dz, r.x + sy * hz, bodyY + float(v["headY"]), r.z + cy * hz, v["headR"])
		var t := minf(tb, minf(tc, th))
		if t < best:
			best = t; br = r
			bz = "head" if th < INF else ("core" if tc <= tb + 0.12 else "body")
	if br == null:
		return null
	_hit["robot"] = br; _hit["t"] = best; _hit["zone"] = bz
	return _hit


func nearest(x: float, z: float, max_d: float, filter: Variant = null) -> EnemyRobot:
	var best := max_d * max_d
	var br: EnemyRobot = null
	for r in robots:
		if not r.on or r.state == "pose":
			continue
		if _valid(filter) and not (filter as Callable).call(r):
			continue
		var d := (r.x - x) * (r.x - x) + (r.z - z) * (r.z - z)
		if d < best:
			best = d; br = r
	return br


# ---------------------------------------------------------------- movement helpers
## circle vs AABBs on XZ; boxes lower than ylo (or 0.3 m) are stepped over / flown over
func _collide(r: EnemyRobot, rad: float, ylo: float, base: float, yhi: float, has_yhi: bool) -> void:
	if W == null:
		return
	var ids := W.query(r.x - rad, r.z - rad, r.x + rad, r.z + rad)
	var no_ylo := ylo == 0.0 or is_nan(ylo)
	var lo := maxf(0.3, 0.0 if no_ylo else ylo) + base
	var top := 1.2 + base
	for id in ids:
		var by1: float = W.y1[id]
		var by0: float = W.y0[id]
		if by1 < lo or (no_ylo and by0 > top) or (has_yhi and by0 > yhi):
			continue
		if W.walk[id] != 0 and no_ylo and by1 <= base + STEP_UP:
			continue
		var bx0: float = W.x0[id]; var bx1: float = W.x1[id]; var bz0: float = W.z0[id]; var bz1: float = W.z1[id]
		var cx := maxf(bx0, minf(r.x, bx1))
		var cz := maxf(bz0, minf(r.z, bz1))
		var dx := r.x - cx
		var dz := r.z - cz
		var d2 := dx * dx + dz * dz
		if d2 >= rad * rad:
			continue
		if d2 > 1e-8:
			var d := sqrt(d2)
			r.x += dx / d * (rad - d); r.z += dz / d * (rad - d)
		else:
			r.x += (-1.0 if r.x < (bx0 + bx1) / 2.0 else 1.0) * 0.05


func turn_to(r: EnemyRobot, yaw: float, rate: float, dt: float) -> void:
	var d := wrap_angle(yaw - r.yaw)
	var m := rate * dt
	r.yaw += maxf(-m, minf(m, d))


## world position of a gun muzzle: pivot (body), gun pitch `aim` (up +), slide `out`, muzzle (gun local)
func muzzle_world(r: EnemyRobot, v: Dictionary, out: float) -> Vector3:
	var pv: Array = v["pivot"]; var mz: Array = v["muzzle"]
	var ca := cos(r.aim); var sa := sin(r.aim)
	var L: float = mz[2] + out
	var lx: float = pv[0] + mz[0]
	var ly: float = pv[1] + mz[1] * ca + L * sa
	var lz: float = pv[2] - mz[1] * sa + L * ca
	var sy := sin(r.yaw); var cy := cos(r.yaw)
	_mzx = r.x + lx * cy + lz * sy; _mzy = r.y + ly; _mzz = r.z - lx * sy + lz * cy
	return Vector3(_mzx, _mzy, _mzz)
var _mzx := 0.0; var _mzy := 0.0; var _mzz := 0.0


## pitch (up +) from a robot's gun pivot to the player's chest
func aim_pitch(r: EnemyRobot, v: Dictionary, p: Target) -> float:
	var pv: Array = v["pivot"]
	var sy := sin(r.yaw); var cy := cos(r.yaw)
	var px: float = r.x + pv[2] * sy
	var pz: float = r.z + pv[2] * cy
	var py: float = r.y + pv[1]
	return atan2(p.y + 1.15 - py, maxf(0.5, hypot(p.x - px, p.z - pz)))


## one bolt from the muzzle at the player's chest; lead = fraction of the player's velocity to lead by
func _fire_bolt(r: EnemyRobot, v: Dictionary, p: Target, speed: float, dmg: float, lead: float, spread: float) -> void:
	muzzle_world(r, v, r.gunOut)
	fire_from(r, _mzx, _mzy, _mzz, p, speed, dmg, lead, spread)


func fire_from(r: EnemyRobot, mx: float, my: float, mz: float, p: Target, speed: float, dmg: float, lead: float, spread: float) -> void:
	var tx := p.x; var ty := p.y + 1.15; var tz := p.z
	var dx := tx - mx; var dy := ty - my; var dz := tz - mz
	var d := sqrt(dx * dx + dy * dy + dz * dz)
	if d == 0.0:
		d = 1.0
	var T := tempo_now
	lead = lead + float(T["leadAdd"]); spread = spread * float(T["aimMul"])
	if lead != 0.0:
		var tt := d / speed
		tx += p.vx * tt * lead; tz += p.vz * tt * lead
		dx = tx - mx; dz = tz - mz
		d = sqrt(dx * dx + dy * dy + dz * dz)
		if d == 0.0:
			d = 1.0
	dx /= d; dy /= d; dz /= d
	if spread != 0.0:
		dx += (rnd() - 0.5) * spread; dy += (rnd() - 0.5) * spread * 0.6; dz += (rnd() - 0.5) * spread
	# bolts in a robot fight: a rogue's hit other robots only (vs 1, x rogueDmgMul), bolts at a rogue hit rogues (vs 2)
	EnemyEnv.fire(mx, my, mz, dx, dy, dz, speed, dmg * rogueDmgMul if r.rogue > 0.0 else dmg, r, 1 if r.rogue > 0.0 else (2 if p.robot != null else 0))
	if EnemyEnv.fx_on():
		EnemyEnv.puff(mx, my, mz, 2, PAL["amber"], 0.1, 0.22, 1.2)
		EnemyEnv.puff(mx, my, mz, 1, PAL["ink"], 0.1, 0.3, 0.8)
	if EnemyEnv.boom_on():
		EnemyEnv.muzzle(mx, my, mz, 0.32 if r.type == "drone" else 0.42)
	play("bolt", r, 0.8)
	r.kick = 1.0
	shots_fired += 1
var shots_fired := 0       ## test hook: bolts fired by fire_from / fire_round


# ---------------------------------------------------------------- behaviours
func move(x: float, z: float, s: float) -> void:
	var l := hypot(x, z)
	if l > 1e-6:
		mv_x = x / l; mv_z = z / l; mv_s = s


## the target stands on another level: only in zones with walkable surfaces (layered nav)
func off_level(r: EnemyRobot, Pt: Target, zone: int) -> bool:
	return zone >= 0 and W != null and W.zone_layers(zone) != 0 and not r.v.get("flying", false) and absf(Pt.y - r.fy) > 0.9


## chase the player: straight at him while he is in sight, else (or while blocked) along the zone's flow field
func toward_player(r: EnemyRobot, ctx: Ctx, zone: int, dx: float, dz: float, dist: float, s: float) -> void:
	if hold_ring(r, ctx, dx, dz, dist, s):
		return
	if r.bump > 0.35 and ctx.player.robot == null:
		r.navT = 1.6; r.bump = 0.0
	var nav := ctx.player.robot == null and zone >= 0 and r.zone == ctx.activeZone
	if not nav or (r.seesPlayer and not (r.navT > 0.0) and not off_level(r, ctx.player, zone)) or not W.flow_dir(zone, r.x, r.z, 0.0 if r.v.get("flying", false) else r.fy):
		move(dx, dz, s)
	else:
		move(W.dir_x, W.dir_z, s)


## overwhelm control: a melee robot without a close-range slot circles at the ring (6-8.5 m); true when it did
func hold_ring(r: EnemyRobot, ctx: Ctx, dx: float, dz: float, dist: float, s: float) -> bool:
	var H: Dictionary = InkDamage.HOLD
	if r.close or ctx.player.robot != null or dist > float(H["ringOut"]):
		return false
	var rad := -1.0 if dist < float(H["ringIn"]) else (0.35 if dist > float(H["ringIn"]) + 1.5 else 0.0)
	if r.bump > 0.3:
		r.sdir = -r.sdir; r.bump = 0.0
	move(-dz / dist * r.sdir * 0.8 + dx / dist * rad, dx / dist * r.sdir * 0.8 + dz / dist * rad, s * 0.6)
	r.held = true
	return true


# Crawler: chase with a zigzag, 0.35 s crouch windup, lunge bite
func _think_crawler(r: EnemyRobot, dt: float, ctx: Ctx, zone: int, dx: float, dz: float, dist: float) -> void:
	var p := ctx.player
	var def := r.def
	var v: Dictionary = VIS["crawler"]
	var speed := dnum(def, "speed", 5.0)
	match r.state:
		"chase":
			if not p.alive:
				return
			var lv := off_level(r, p, zone)
			if hold_ring(r, ctx, dx, dz, dist, speed):
				return
			if r.seesPlayer and dist < 14.0 and not lv and not (r.navT > 0.0) and r.bump < 0.35:
				var mvx := dx / dist
				var mvz := dz / dist
				var zz := sin(r.zig + r.st * 5.5) * minf(1.0, (dist - 2.0) / 5.0) * 0.75
				move(mvx - mvz * zz, mvz + mvx * zz, speed)
			else:
				toward_player(r, ctx, zone, dx, dz, dist, speed)
			if dist < dnum(def, "reach", 2.3) and r.seesPlayer and not lv and take_token(r):
				set_state(r, "windup"); r.lx = dx / dist; r.lz = dz / dist
		"windup":
			var wu := dnum(def, "windup", 0.35) * float(tempo_now["tellMul"])
			turn_to(r, atan2(dx, dz), 10.0, dt)
			r.crouch = minf(1.0, r.st / wu)
			tell(r, r.st / wu)
			r.lx = dx / dist; r.lz = dz / dist
			if r.st >= wu:
				set_state(r, "attack"); r.bit = false; r.crouch = 0.0
		"attack":
			mv_x = r.lx; mv_z = r.lz; mv_s = 9.5
			r.hop = sin(minf(1.0, r.st / 0.24) * PI) * 0.35; r.y = r.gy + r.hop
			if not r.bit and dist < float(v["radius"]) + 0.35 + 0.45 and absf(p.y - r.y) < 1.2:
				r.bit = true
				ctx.hurt.call(r, dnum(def, "damage", 8.0) * r.dmgMul)
			if r.st >= 0.24:
				r.hop = 0.0; r.y = r.gy
				set_state(r, "recover")
		"recover":
			if r.token:
				release_token(r)
			r.crouch = maxf(0.0, r.crouch - dt * 3.0)
			if r.st >= 0.6:
				set_state(r, "chase")


# Bomber: rush (faster when close), light the fuse in reach (needs a token), keep rolling at the player, blow up
func _think_bomber(r: EnemyRobot, _dt: float, ctx: Ctx, zone: int, dx: float, dz: float, dist: float) -> void:
	var p := ctx.player
	var def := r.def
	var speed := dnum(def, "speed", 4.2)
	var reach := dnum(def, "range", 2.0) + 0.6
	match r.state:
		"chase":
			if not p.alive:
				return
			var rush := 1.35 if (r.seesPlayer and dist < 7.0) else 1.0
			var blv := off_level(r, p, zone)
			if r.fuse <= 0.0 and hold_ring(r, ctx, dx, dz, dist, speed):
				return
			if r.seesPlayer and dist < 16.0 and not blv and not (r.navT > 0.0) and r.bump < 0.35:
				var w := sin(r.zig + r.st * 3.1) * 0.25 * minf(1.0, (dist - 2.0) / 6.0)
				move(dx / dist - dz / dist * w, dz / dist + dx / dist * w, speed * rush)
			else:
				toward_player(r, ctx, zone, dx, dz, dist, speed)
			if r.fuse > 0.0:
				move(dx, dz, speed * 0.55)
			elif dist < reach and r.seesPlayer and not blv:
				if take_token(r):
					set_state(r, "windup")
					r.fuse = dnum(def, "fuse", dnum(def, "windup", 0.6)); r.fuse0 = r.fuse
					play("fuse", r)
				else:
					move(-dz * r.sdir + dx * (dist - 2.6), dx * r.sdir + dz * (dist - 2.6), speed * 0.5)
		"windup":
			tell(r, 1.0 - r.fuse / r.fuse0)
			if p.alive:
				move(dx, dz, speed * 0.55)


func _tick_bomber(r: EnemyRobot, dt: float, _ctx: Ctx) -> void:
	r.capPop += ((1.0 if r.fuse > 0.0 else 0.0) - r.capPop) * minf(1.0, dt * 18.0)
	if r.fuse > 0.0:
		r.fuse -= dt; r.fizzT -= dt
		if r.fizzT <= 0.0 and EnemyEnv.fx_on():
			r.fizzT = 0.05
			var sy := sin(r.yaw); var cy := cos(r.yaw)
			var v: Dictionary = VIS["bomber"]
			var cap: Array = v["cap"]; var wick: Array = v["wick"]
			var wy: float = r.y + cap[1] + wick[1] + 0.07
			EnemyEnv.puff(r.x + wick[0] * cy, wy, r.z - wick[0] * sy, 1, PAL["amber"] if rnd() < 0.5 else PAL["paper"], 0.05, 0.12, 2.5, -4.0)
		if r.fuse <= 0.0:
			kill(r, null)
	elif r.state == "chase" and EnemyEnv.fx_on():
		r.fizzT -= dt
		if r.fizzT <= 0.0:
			r.fizzT = 0.35 + rnd() * 0.4
			EnemyEnv.puff(r.x, r.y + 0.95, r.z, 1, PAL["paper"], 0.04, 0.1, 0.6, -1.5)


# Gunner / Drone: keep 8 to 16 m (Gunner prefers cover), windup, volley / strafing burst, recover
func _find_cover(r: EnemyRobot, ctx: Ctx, zone: int, lo: float, hi: float) -> bool:
	var p := ctx.player
	var v := r.v
	var found := false
	var bs := INF
	var ids := W.query(r.x - 8.0, r.z - 8.0, r.x + 8.0, r.z + 8.0).duplicate()
	for id in ids:
		if W.kind_id[id] != W.kind_cover or W.y1[id] < 0.9:
			continue
		var cx: float = (W.x0[id] + W.x1[id]) / 2.0
		var cz: float = (W.z0[id] + W.z1[id]) / 2.0
		var hx: float = (W.x1[id] - W.x0[id]) / 2.0
		var hz: float = (W.z1[id] - W.z0[id]) / 2.0
		var ux := cx - p.x
		var uz := cz - p.z
		var ul := hypot(ux, uz)
		if ul == 0.0:
			ul = 1.0
		ux /= ul; uz /= ul
		var t := minf(hx / absf(ux) if absf(ux) > 1e-3 else 1e9, hz / absf(uz) if absf(uz) > 1e-3 else 1e9)
		var sx: float = cx + ux * (t + float(v["radius"]) + 0.3)
		var sz: float = cz + uz * (t + float(v["radius"]) + 0.3)
		var dp := hypot(sx - p.x, sz - p.z)
		if dp < lo - 1.0 or dp > hi + 2.0:
			continue
		if zone >= 0 and not W.is_open(zone, sx, sz):
			continue
		var dr := hypot(sx - r.x, sz - r.z)
		if dr > 10.0:
			continue
		var taken := false   # one Gunner per cover spot
		for o in robots:
			if taken:
				break
			if not is_same(o, r) and o.on and o.type == r.type and (o.mode == "cover" or o.mode == "hold") and absf(o.gx - sx) + absf(o.gz - sz) < 1.5:
				taken = true
		if taken:
			continue
		var sc: float = dr + absf(dp - (lo + hi) / 2.0) * 0.5 + (0.0 if W.y1[id] >= 1.8 else 1.5)
		if sc < bs:
			bs = sc; found = true; r.gx = sx; r.gz = sz
	return found


func plan_keep(r: EnemyRobot, ctx: Ctx, zone: int, dist: float) -> void:
	var def := r.def
	var kd: Array = def.get("keepDistance", [8.0, 16.0])
	var lo: float = kd[0]
	var hi: float = kd[1]
	r.thinkT = 0.5 + rnd() * 0.6
	if dist > hi or (not r.seesPlayer and r.lost > 1.2 and r.mode != "hold" and r.mode != "cover"):
		r.mode = "approach"
		return
	if dist < lo:
		r.mode = "retreat"
		return
	if def.get("usesCover", false):
		if r.mode == "hold":
			if not r.seesPlayer and rnd() < 0.45:
				r.mode = "strafe"; r.thinkT = 0.7 + rnd() * 0.5   # peek out
			return
		if r.mode != "cover" and W != null and _find_cover(r, ctx, zone, lo, hi):
			r.mode = "cover"; r.thinkT = 3.0
			return
		if r.mode == "cover":
			return
	r.mode = "strafe"
	if rnd() < 0.35:
		r.sdir = -r.sdir


func keep_move(r: EnemyRobot, ctx: Ctx, zone: int, dx: float, dz: float, dist: float, speed: float) -> void:
	match r.mode:
		"approach":
			toward_player(r, ctx, zone, dx, dz, dist, speed)
		"retreat":
			move(-dx / dist - dz / dist * r.sdir * 0.5, -dz / dist + dx / dist * r.sdir * 0.5, speed)
		"cover":
			var gx := r.gx - r.x
			var gz := r.gz - r.z
			var gl := hypot(gx, gz)
			if gl < 0.35:
				r.mode = "hold"; r.thinkT = 1.2 + rnd()
			else:
				move(gx, gz, speed)
		"strafe":
			move(-dz * r.sdir, dx * r.sdir, speed * 0.75)


func can_fire(r: EnemyRobot, ctx: Ctx, dist: float) -> bool:
	return r.cool <= 0.0 and r.seesPlayer and ctx.player.alive and dist <= dnum(r.def, "range", 20.0) and dist >= 3.0 and take_token(r)


func _think_gunner(r: EnemyRobot, dt: float, ctx: Ctx, zone: int, dx: float, dz: float, dist: float) -> void:
	var p := ctx.player
	var def := r.def
	var v: Dictionary = VIS["gunner"]
	var speed := dnum(def, "speed", 3.0)
	var wu := dnum(def, "windup", 0.5) * float(tempo_now["tellMul"])
	var up := r.state == "windup" or r.state == "attack"
	r.lid += ((0.55 if up else 0.0) - r.lid) * minf(1.0, dt * (14.0 if up else 6.0))
	r.gunOut += ((0.07 if up else 0.0) - r.gunOut) * minf(1.0, dt * 10.0)
	match r.state:
		"keep":
			r.aim += (-0.45 - r.aim) * minf(1.0, dt * 4.0)
			if not p.alive:
				return
			r.thinkT -= dt
			if r.thinkT <= 0.0 or (r.mode == "strafe" and r.bump > 0.25):
				if r.bump > 0.25:
					r.sdir = -r.sdir; r.bump = 0.0
				plan_keep(r, ctx, zone, dist)
			keep_move(r, ctx, zone, dx, dz, dist, speed)
			if can_fire(r, ctx, dist):
				set_state(r, "windup"); play("servo", r, 0.5)
		"windup":
			turn_to(r, atan2(dx, dz), 6.0, dt)
			r.aimTo = aim_pitch(r, v, p)
			r.aim += (r.aimTo - r.aim) * minf(1.0, dt * 9.0)
			tell(r, r.st / wu)
			if r.st >= wu:
				set_state(r, "attack"); r.shots = 0; r.shotT = 0.0
		"attack":
			turn_to(r, atan2(dx, dz), 3.0, dt)
			r.aim += (aim_pitch(r, v, p) - r.aim) * minf(1.0, dt * 6.0)
			r.shotT -= dt
			var bolts := dnum(def, "bolts", 3.0)
			if r.shots < bolts and r.shotT <= 0.0:
				_fire_bolt(r, v, p, dnum(def, "boltSpeed", 22.0), dnum(def, "damage", 6.0) * r.dmgMul, 0.45, 0.035 if r.shots != 0 else 0.0)
				r.shots += 1; r.shotT = 0.14
			if r.shots >= bolts and r.shotT <= -0.1:
				set_state(r, "recover")
		"recover":
			if r.token:
				release_token(r)
			r.aim += (-0.45 - r.aim) * minf(1.0, dt * 3.0)
			if r.st >= dnum(def, "recover", 0.8):
				set_state(r, "keep"); r.cool = (1.0 + rnd() * 1.4) * float(tempo_now["coolMul"]); r.thinkT = 0.0


func _think_drone(r: EnemyRobot, dt: float, ctx: Ctx, zone: int, dx: float, dz: float, dist: float) -> void:
	var p := ctx.player
	var def := r.def
	var v: Dictionary = VIS["drone"]
	var speed := dnum(def, "speed", 4.5)
	var wu := dnum(def, "windup", 0.45) * float(tempo_now["tellMul"])
	var up := r.state == "windup" or r.state == "attack"
	r.lid += ((1.0 if up else 0.0) - r.lid) * minf(1.0, dt * (12.0 if up else 5.0))
	var kd: Array = def.get("keepDistance", [8.0, 16.0])
	var mid: float = (kd[0] + kd[1]) / 2.0
	# orbit: tangential strafe + radial correction toward the middle of the band
	var rad := clampf2((dist - mid) / 4.0, -1.0, 1.0)
	var tx := -dz / dist * r.sdir
	var tz := dx / dist * r.sdir
	var ox := tx * 0.85 + dx / dist * rad
	var oz := tz * 0.85 + dz / dist * rad
	r.thinkT -= dt
	if r.thinkT <= 0.0 or r.bump > 0.25:
		r.thinkT = 1.8 + rnd() * 2.2
		if r.bump > 0.25 or rnd() < 0.6:
			r.sdir = -r.sdir
		r.bump = 0.0
	if p.alive:
		turn_to(r, atan2(dx, dz), 5.0, dt)
	match r.state:
		"keep":
			r.aim += (-0.25 - r.aim) * minf(1.0, dt * 4.0)
			if not p.alive:
				return
			if not r.seesPlayer and r.lost > 1.5:
				toward_player(r, ctx, zone, dx, dz, dist, speed)
			else:
				move(ox, oz, speed)
			if can_fire(r, ctx, dist):
				set_state(r, "windup"); play("rotor", r, 0.7)
		"windup":
			move(ox, oz, speed * 0.5)
			r.aim += (aim_pitch(r, v, p) - r.aim) * minf(1.0, dt * 9.0)
			tell(r, r.st / wu)
			if r.st >= wu:
				set_state(r, "attack"); r.shots = 0; r.shotT = 0.0
		"attack":
			move(ox, oz, speed)
			r.aim += (aim_pitch(r, v, p) - r.aim) * minf(1.0, dt * 10.0)
			r.shotT -= dt
			var bolts := dnum(def, "bolts", 4.0)
			if r.shots < bolts and r.shotT <= 0.0:
				_fire_bolt(r, v, p, dnum(def, "boltSpeed", 22.0), dnum(def, "damage", 5.0) * r.dmgMul, 0.0, 0.05)
				r.shots += 1; r.shotT = 0.1
			if r.shots >= bolts and r.shotT <= -0.05:
				set_state(r, "recover")
		"recover":
			if r.token:
				release_token(r)
			move(ox, oz, speed * 0.8)
			r.aim += (-0.25 - r.aim) * minf(1.0, dt * 3.0)
			if r.st >= dnum(def, "recover", 0.8):
				set_state(r, "keep"); r.cool = (1.3 + rnd() * 1.6) * float(tempo_now["coolMul"])


# ---------------------------------------------------------------- targets: the player, or a robot in a rogue fight
func _hurt_target(src: Variant, dmg: float) -> void:
	var t := _tp.robot
	if t == null or not t.on:
		return
	var sx: float = FxLike.gx(src); var sz: float = FxLike.gz(src)
	var dx := t.x - sx
	var dz := t.z - sz
	var d := hypot(dx, dz)
	if d == 0.0:
		d = 1.0
	var src_rogue: bool = src is EnemyRobot and (src as EnemyRobot).rogue > 0.0
	damage(t, dmg * rogueDmgMul if src_rogue else dmg, {"kx": dx / d * 3.0, "kz": dz / d * 3.0}, _rctx.onKill if src_rogue else null)
	play("bite", t, 0.7)


class FxLike:
	static func gx(o: Variant) -> float:
		if o is EnemyRobot:
			return (o as EnemyRobot).x
		if o is Dictionary:
			return float((o as Dictionary).get("x", 0.0))
		return 0.0
	static func gz(o: Variant) -> float:
		if o is EnemyRobot:
			return (o as EnemyRobot).z
		if o is Dictionary:
			return float((o as Dictionary).get("z", 0.0))
		return 0.0


func _fill_target(t: EnemyRobot) -> void:
	var v := t.v
	_tp.x = t.x; _tp.z = t.z; _tp.y = t.y + (float(v["y0"]) + float(v["y1"])) * 0.5 - 1.15; _tp.vx = t.vx; _tp.vz = t.vz; _tp.alive = t.on; _tp.robot = t


static func _fightable(o: EnemyRobot) -> bool:
	return o != null and o.on and o.state != "pose" and o.state != "spawn"


func _can_fight(r: EnemyRobot, o: EnemyRobot) -> bool:
	if o.zone != r.zone or is_same(o, r.ign):
		return false
	if W == null:
		return true
	var vo := o.v
	return W.los(r.x, r.y + float(r.v["eye"]), r.z, o.x, o.y + (float(vo["y0"]) + float(vo["y1"])) * 0.5, o.z)


func _enemy_for(r: EnemyRobot) -> EnemyRobot:
	var best := 900.0
	var br: EnemyRobot = null
	for o in robots:
		if is_same(o, r) or not _fightable(o) or o.rogue > 0.0:
			continue
		var d := (o.x - r.x) * (o.x - r.x) + (o.z - r.z) * (o.z - r.z)
		if d < best and _can_fight(r, o):
			best = d; br = o
	return br


func _rogue_for(r: EnemyRobot, dist_p: float, p: Target) -> EnemyRobot:
	var lim := 25.0 if (cloaked or not p.alive) else minf(25.0, dist_p)
	var best := lim * lim
	var br: EnemyRobot = null
	for o in _rogues:
		if not o.on or not (o.rogue > 0.0):
			continue
		var d := (o.x - r.x) * (o.x - r.x) + (o.z - r.z) * (o.z - r.z)
		if d < best and _can_fight(r, o):
			best = d; br = o
	return br


## the player moved on to zone zi: helpers left behind power down; the ones that came along belong to the new zone
func drop_rogues(zi: int) -> int:
	var n := 0
	var Z: Object = W.zone(zi) if W != null else null
	for r in robots:
		if not r.on or not (r.rogue > 0.0):
			continue
		var inside: bool = Z != null and r.x > float(Z.ox) + 0.3 and r.x < float(Z.ox) + float(Z.w) - 0.3 and r.z > float(Z.oz) + 0.3 and r.z < float(Z.oz) + float(Z.h) - 0.3
		if inside:
			r.zone = zi
			continue
		release_token(r)
		r.on = false; r.state = "off"; r.fuse = 0.0; r.rogue = 0.0; r.rogueEnd = false; r.tgt = null; n += 1
		EnemyEnv.status_clear_robot(r)
	for o in robots:
		if o.tgt != null and not o.tgt.on:
			o.tgt = null
	return n


func _search_move(r: EnemyRobot, dt: float, mode: String, dx: float, dz: float, dist: float, speed: float) -> void:
	if mode == "follow":
		if dist > 4.0:
			move(dx, dz, speed * 0.9)
			return
		r.wanderT -= dt
		if r.wanderT <= 0.0:
			r.wanderT = 1.5 + rnd() * 1.5
			var b := rnd() * TAU
			r.wx = r.x + dx + cos(b) * 2.5; r.wz = r.z + dz + sin(b) * 2.5
	else:
		r.wanderT -= dt
		if r.wanderT <= 0.0:
			r.wanderT = 1.4 + rnd() * 1.8
			var a := rnd() * TAU
			var rad := 1.5 + rnd() * 5.0
			r.wx = lkx + cos(a) * rad; r.wz = lkz + sin(a) * rad
	var wx := r.wx - r.x
	var wz := r.wz - r.z
	if hypot(wx, wz) > 0.4:
		move(wx, wz, speed * (0.6 if mode == "follow" else 0.5))


## Undercover on / off; (x, z) is where the robots last saw the player
func cloak(on: bool, x := 0.0, z := 0.0) -> void:
	cloaked = on
	if on:
		lkx = x; lkz = z
		for r in robots:
			if r.on and not (r.rogue > 0.0):
				r.wanderT = rnd() * 0.6; r.seesPlayer = false


func _by_dist(a: EnemyRobot, b: EnemyRobot) -> bool:
	return a.pd < b.pd


func _close_slots(p: Target) -> void:
	var cap := InkDamage.close_cap(level)
	var used := 0
	_push.clear()
	for r in robots:
		r.close = true
		if not r.on or not MELEE.has(r.type) or r.rogue > 0.0 or r.tgt != null or r.state == "spawn" or r.state == "pose" or r.state == "idle" or not p.alive or cloaked:
			continue
		if r.state == "windup" or r.state == "attack" or r.fuse > 0.0:
			used += 1
			continue
		r.pd = (r.x - p.x) * (r.x - p.x) + (r.z - p.z) * (r.z - p.z)
		_push.append(r)
	var n := _push.size()
	if n + used <= cap:
		return
	_push.sort_custom(_by_dist)
	for i in n:
		_push[i].close = i < cap - used


## robots (not rogues) within rad m of (x, z)
func crowd(p: Variant, rad: float) -> int:
	var px: float = FxLike.gx(p) if not (p is Vector3) else (p as Vector3).x
	var pz: float = FxLike.gz(p) if not (p is Vector3) else (p as Vector3).z
	var n := 0
	var r2 := rad * rad
	for r in robots:
		if r.on and r.state != "pose" and not (r.rogue > 0.0) and (r.x - px) * (r.x - px) + (r.z - pz) * (r.z - pz) < r2:
			n += 1
	return n


## flyers: the lowest thing overhead at (x, z): the zone's ceiling plane, or the underside of a box above the floor
func fly_ceil(r: EnemyRobot) -> float:
	var c := W.ceiling_height(r.zone) if W != null else INF
	if W == null:
		return c
	var rad: float = float(r.v["radius"]) + 0.15
	var lo := r.fy + 1.0
	var ids := W.query(r.x - rad, r.z - rad, r.x + rad, r.z + rad)
	for id in ids:
		var by0: float = W.y0[id]
		if W.kind_id[id] == W.kind_bound or by0 < lo or by0 >= c:
			continue
		if r.x + rad < W.x0[id] or r.x - rad > W.x1[id] or r.z + rad < W.z0[id] or r.z - rad > W.z1[id]:
			continue
		c = by0
	return c


## the height a flyer hovers at here: its hover over the floor, kept under the ceiling
func fly_y(r: EnemyRobot) -> float:
	var y := r.fy + r.hy
	var top: float = r.ceil - float(r.v["y1"]) - 0.2
	if y > top:
		y = maxf(r.fy + 0.5, top)
	return y


# ---------------------------------------------------------------- update (AI.update)
## ctx: {player: {x, y, z, vx, vz, alive, knockX, knockZ}, activeZone, hurt: Callable(src, dmg), shake, onKill}
func update(dt: float, ctx: Dictionary) -> void:
	if not ready_ok:
		init_ai()
	var pd: Dictionary = ctx.get("player", {})
	var p := _pl
	p.x = float(pd.get("x", 0.0)); p.y = float(pd.get("y", 0.0)); p.z = float(pd.get("z", 0.0))
	p.vx = float(pd.get("vx", 0.0)); p.vz = float(pd.get("vz", 0.0)); p.alive = bool(pd.get("alive", true)); p.robot = null
	p.knockX = 0.0; p.knockZ = 0.0
	if ctx.has("activeZone"):
		_ctx.activeZone = int(ctx["activeZone"])
	else:   # open world: the fight area the player stands in (or the nearest within the margin)
		_ctx.activeZone = W.zone_at(p.x, p.z) if (W != null and W.open_world) else -1
	var hurt: Variant = ctx.get("hurt")
	_ctx.hurt = hurt if _valid(hurt) else _no_hurt
	var shake: Variant = ctx.get("shake")
	_ctx.shake = shake if _valid(shake) else Callable()
	_ctx.onKill = ctx.get("onKill")
	if W != null:
		W.sync()
	_update_core(dt, _ctx)
	if troops != null:
		troops.update_runtime(dt, _ctx)
	if jets != null:
		jets.er_update(dt, _ctx)
	if p.knockX != 0.0 or p.knockZ != 0.0:
		pd["knockX"] = float(pd.get("knockX", 0.0)) + p.knockX
		pd["knockZ"] = float(pd.get("knockZ", 0.0)) + p.knockZ


func _no_hurt(_src: Variant, _dmg: float) -> void:
	pass


func _update_core(dt: float, ctx: Ctx) -> void:
	var p := ctx.player
	_rogues.clear()
	for r in robots:
		if r.on and r.rogue > 0.0:
			_rogues.append(r)
	var nR := _rogues.size()
	_rctx.activeZone = ctx.activeZone; _rctx.shake = ctx.shake; _rctx.onKill = ctx.onKill
	var zone := ctx.activeZone if (W != null and ctx.activeZone >= 0 and ctx.activeZone < W.zone_count()) else -1
	if zone >= 0:
		W.flow_tick(zone, dt, p.x, p.z, p.y)
	_close_slots(p)
	update_cans(dt)
	for r in robots:
		if not r.on:
			continue
		var def := r.def
		var v := r.v
		var B: Dictionary = BEH[r.type]
		r.held = false
		if r.navT > 0.0:
			r.navT -= dt
		if r.squash > 0.0 and r.state != "spawn":
			r.squash = maxf(0.0, r.squash - dt * 4.5)
		var speed := dnum(def, "speed", 5.0)
		var fly: bool = v.get("flying", false)
		r.st += dt; r.flash = maxf(0.0, r.flash - dt); r.idleT += dt; r.cool -= dt
		r.kick = maxf(0.0, r.kick - dt * 6.0)
		# target: the player; a robot (rogue fights); or nobody (player cloaked -> search, rogue with no enemy -> follow)
		var Pt := p
		var C := ctx
		var mode := ""
		var tgt: EnemyRobot = null
		var dxp := p.x - r.x
		var dzp := p.z - r.z
		var distP := sqrt(dxp * dxp + dzp * dzp)
		if distP == 0.0:
			distP = 0.001
		if r.rogue > 0.0:
			r.rogue -= dt
			if r.rogue <= 0.0:
				_rogue_end(r)
				continue
			r.tgtT -= dt; r.ignT -= dt
			if r.ignT <= 0.0:
				r.ign = null
			if r.tgt != null and r.lost > 2.0 and r.tgtT <= 0.0:
				r.ign = r.tgt; r.ignT = 4.0; r.tgt = null
			if r.tgtT <= 0.0 or not _fightable(r.tgt) or r.tgt.rogue > 0.0:
				r.tgtT = 0.3; r.tgt = _enemy_for(r)
			tgt = r.tgt
			if tgt == null:
				mode = "follow"
		elif r.state != "pose":
			r.rtT -= dt; r.ignT -= dt
			if r.ignT <= 0.0:
				r.ign = null
			tgt = r.tgt if (r.tgt != null and r.tgt.on and r.tgt.rogue > 0.0 and r.tgt.zone == r.zone) else null
			if tgt != null and r.lost > 1.5:
				r.ign = tgt; r.ignT = 4.0; tgt = null; r.rtT = 0.0
			if nR == 0 or r.state == "spawn":
				tgt = null
			elif r.rtT <= 0.0:
				r.rtT = 0.3; tgt = _rogue_for(r, distP, p)
			if not is_same(tgt, r.tgt):
				r.lost = 0.0
			r.tgt = tgt
			if tgt == null and cloaked:
				mode = "search"
		if tgt != null:
			_fill_target(tgt); Pt = _tp; C = _rctx
		_free_token = tgt != null
		var dx := Pt.x - r.x
		var dz := Pt.z - r.z
		var dist := sqrt(dx * dx + dz * dz)
		if dist == 0.0:
			dist = 0.001
		mv_x = 0.0; mv_z = 0.0; mv_s = 0.0
		# periodic sight check (staggered)
		r.losT -= dt
		if mode != "":
			r.seesPlayer = false
			if r.state == "windup" or r.state == "attack" or r.state == "recover":
				r.fuse = 0.0
				if not fly:
					r.hop = 0.0; r.y = r.gy
				r.crouch = 0.0
				set_state(r, v["home"])
		elif r.losT <= 0.0 and r.state != "pose":
			r.losT = 0.2
			r.seesPlayer = Pt.alive and dist < 25.0 and (W == null or W.los(r.x, r.y + float(v["eye"]), r.z, Pt.x, Pt.y + 1.4, Pt.z))
		r.lost = 0.0 if r.seesPlayer else r.lost + dt
		match r.state:
			"pose":
				r.walk += dt * 0.6
				r.crouch = 0.15 + sin(r.idleT * 2.2 + r.slot) * 0.12 if r.type == "crawler" else 0.0
				if fly:
					r.y = r.hy + sin(r.idleT * 1.7 + r.slot) * 0.08
			"spawn":
				_spawn_pose(r, dt, fly)
				if r.st >= SPAWN_T:
					r.x = r.tx; r.z = r.tz
					r.fy = W.floor_at(r.x, r.z, r.sy + STEP_UP) if W != null else 0.0
					r.gy = r.fy; r.fvy = 0.0; r.hop = 0.0
					if fly:
						r.ceil = fly_ceil(r); r.y = fly_y(r); r.squash = 0.0
					else:
						r.y = r.gy; r.squash = 1.0; r.crouch = 0.0
						if EnemyEnv.fx_on():
							EnemyEnv.puff(r.x, r.gy + 0.1, r.z, 6, PAL["ink"], 0.15, 0.45, 2.4)
						play("land", r, 0.5)
					set_state(r, "alert" if (zone >= 0 and r.zone == ctx.activeZone) else "idle")
			"idle":
				# wander between nearby points at 40% speed
				r.wanderT -= dt
				if r.wanderT <= 0.0:
					r.wanderT = 2.0 + rnd() * 2.0
					var a := rnd() * TAU
					if r.leash > 0.0:   # a garrison (spawn_garrison) keeps near its post
						var lr := minf(3.0, r.leash)
						var cx := r.x if hypot(r.x - r.postX, r.z - r.postZ) + lr <= r.leash else r.postX
						var cz := r.z if cx == r.x else r.postZ
						r.wx = cx + cos(a) * lr; r.wz = cz + sin(a) * lr
					else:
						r.wx = r.x + cos(a) * 3.0; r.wz = r.z + sin(a) * 3.0
				var wx := r.wx - r.x
				var wz := r.wz - r.z
				var wl := hypot(wx, wz)
				if wl > 0.3:
					move(wx, wz, speed * 0.4)
				var fyaw := wrap_angle(atan2(dx, dz) - r.yaw)
				if r.seesPlayer and absf(fyaw) < PI / 3.0:
					set_state(r, "alert")
			"alert":
				if mode == "":
					turn_to(r, atan2(dx, dz), 8.0, dt)
				r.alert = 0.4
				if r.st >= 0.4:
					set_state(r, v["home"]); r.thinkT = 0.0
			"stagger":
				r.x += r.kx * dt; r.z += r.kz * dt; r.kx *= maxf(0.0, 1.0 - 6.0 * dt); r.kz *= maxf(0.0, 1.0 - 6.0 * dt)
				if r.type == "crawler" or fly:
					r.yaw += dt * 3.0
				r.wob = sin(r.st * 28.0) * 0.16 * (1.0 - r.st / 0.6)
				if fly:
					r.y -= dt * 0.8 * (1.0 - r.st / 0.6)
				if r.st >= 0.6:
					r.wob = 0.0
					set_state(r, v["home"]); r.thinkT = 0.0
			"blinded":
				r.yaw += dt * 1.5
				if fly:
					r.y += ((fly_y(r) - 0.5) - r.y) * minf(1.0, dt * 2.0)
				if r.st >= r.blind:
					set_state(r, v["home"]); r.thinkT = 0.0
			_:
				if mode != "":
					_search_move(r, dt, mode, dx, dz, dist, speed)
				else:
					(B["think"] as Callable).call(r, dt, C, zone, dx, dz, dist)
		_free_token = false
		if r.state == "spawn" or r.state == "pose":
			continue
		if B.has("tick"):
			(B["tick"] as Callable).call(r, dt, C)
			if not r.on:
				continue
		# movement: smooth velocity toward the wish, collide, face
		if r.slowT > 0.0:
			r.slowT -= dt
		var sm: float = (1.0 if r.state == "attack" else float(tempo_now["speedMul"])) * (1.0 - r.slowMul if r.slowT > 0.0 else 1.0)
		var tvx := mv_x * mv_s * sm
		var tvz := mv_z * mv_s * sm
		var blend := minf(1.0, dt * (30.0 if (r.state == "attack" and r.type == "crawler") else (4.0 if fly else 10.0)))
		r.vx += (tvx - r.vx) * blend; r.vz += (tvz - r.vz) * blend
		var ox := r.x
		var oz := r.z
		r.x += r.vx * dt; r.z += r.vz * dt
		var rad: float = float(v["radius"]) * 0.9
		if fly:
			_collide(r, rad, r.y - 0.1, 0.0, r.y + float(v["y1"]) + 0.1, true)
		else:
			_collide(r, rad, 0.0, maxf(r.fy, r.gy), 0.0, false)
		if not fly:
			# walkable surfaces: the floor under the robot; glide up onto a step, fall off an edge
			r.fy = W.floor_at(r.x, r.z, maxf(r.fy, r.gy) + STEP_UP) if W != null else 0.0
			if r.gy < r.fy:
				r.gy += (r.fy - r.gy) * minf(1.0, dt * 14.0)
				if r.fy - r.gy < 0.004:
					r.gy = r.fy
				r.fvy = 0.0
			elif r.gy > r.fy:
				r.fvy -= 18.0 * dt
				r.gy = maxf(r.fy, r.gy + r.fvy * dt)
				if r.gy <= r.fy:
					r.fvy = 0.0
			r.y = r.gy + r.hop
		else:
			r.fy = W.floor_at(r.x, r.z, r.y + 0.3) if W != null else 0.0
			r.ceilT -= dt
			if r.ceilT <= 0.0:
				r.ceilT = 0.25; r.ceil = fly_ceil(r)
		if fly and W != null:
			var Z := W.zone(r.zone)
			if Z != null:
				r.x = clampf2(r.x, float(Z.ox) + 1.2, float(Z.ox) + float(Z.w) - 1.2)
				r.z = clampf2(r.z, float(Z.oz) + 1.2, float(Z.oz) + float(Z.h) - 1.2)
		# wall bump: moving much slower than wished -> strafe direction flips
		var want := hypot(r.vx, r.vz) * dt
		var got := hypot(r.x - ox, r.z - oz)
		if want > 0.004 and got < want * 0.4:
			r.bump += dt
		else:
			r.bump = maxf(0.0, r.bump - dt)
		var hs := hypot(r.vx, r.vz)
		r.walk += dt * hs * 1.6
		var fwd := r.vx * sin(r.yaw) + r.vz * cos(r.yaw)
		if v.has("wheelR"):
			r.roll += fwd * dt / float(v["wheelR"])
		if fly:
			# hover: altitude bob, bank into the strafe, rotors
			if r.state != "stagger" and r.state != "blinded":
				var bob: float = (v["bob"] as Callable).call(r) if v.has("bob") else sin(r.idleT * 1.7 + r.slot) * 0.1
				r.y += ((fly_y(r) + bob) - r.y) * minf(1.0, dt * float(v.get("climb", 3.0)))
			# never into the ceiling / a deck overhead, never through the floor
			var fmin: float = v.get("minFly", 0.15)
			r.y = clampf2(r.y, r.fy + fmin, maxf(r.fy + fmin, r.ceil - float(v["y1"]) - 0.1))
			var side := r.vx * cos(r.yaw) - r.vz * sin(r.yaw)
			r.bankX += (clampf2(fwd * 0.05, -0.3, 0.3) - r.bankX) * minf(1.0, dt * 5.0)
			r.bankZ += (clampf2(-side * 0.05, -0.3, 0.3) - r.bankZ) * minf(1.0, dt * 5.0)
			r.spin += dt * (46.0 if r.lid > 0.5 else 30.0)
		elif r.type == "gunner":
			r.tilt += ((0.17 if (absf(fwd) > 0.4 and r.state != "windup" and r.state != "attack") else 0.0) - r.tilt) * minf(1.0, dt * 6.0)
			if r.state != "windup" and r.state != "attack" and r.state != "stagger" and r.state != "blinded":
				if hs > 0.3:
					# roll backward (facing the player) when backing off, else face the way it rolls
					if (r.vx * dx + r.vz * dz) / (hs * dist) < -0.3:
						turn_to(r, atan2(-r.vx, -r.vz), 5.0, dt)
					else:
						turn_to(r, atan2(r.vx, r.vz), 5.0, dt)
				elif Pt.alive and r.state != "idle" and mode == "":
					turn_to(r, atan2(dx, dz), 4.0, dt)
		elif v.has("face"):
			(v["face"] as Callable).call(r, dt, Pt, dx, dz, dist, hs, fwd, mode)
		else:
			if r.type == "bomber":
				r.tilt += ((clampf2(fwd * 0.03, -0.1, 0.16) if (r.state == "chase" or r.state == "windup") else 0.0) - r.tilt) * minf(1.0, dt * 6.0)
			if hs > 0.3 and r.state != "stagger" and r.state != "blinded":
				turn_to(r, atan2(r.vx, r.vz), 9.0, dt)
			if r.state != "windup" and r.state != "attack":
				r.crouch = maxf(0.0, r.crouch - dt * 4.0)
		r.alert = maxf(0.0, r.alert - dt)
	# soft separation (60% of overlap); flyers only separate from flyers. Only the robots that take part, in pool
	# order (the JS loops over every slot and skips the rest: same pairs, same order, same result)
	_sep.clear()
	for r in robots:
		if r.on and r.state != "spawn":
			_sep.append(r)
	var n := _sep.size()
	for i in n:
		var A := _sep[i]
		if not A.on or A.state == "spawn":
			continue
		var ra: float = A.v["radius"]
		for j in range(i + 1, n):
			var b := _sep[j]
			if not b.on or b.state == "spawn" or absf(A.y - b.y) > 1.2:
				continue
			var sx := b.x - A.x
			var sz := b.z - A.z
			var rr: float = ra + float(b.v["radius"])
			var d2 := sx * sx + sz * sz
			if d2 < rr * rr and d2 > 1e-6:
				var d := sqrt(d2)
				var push := (rr - d) * 0.3 / d
				A.x -= sx * push; A.z -= sz * push; b.x += sx * push; b.z += sz * push


# ---------------------------------------------------------------- render sync (AI.sync)
func _inst(Pt: Part, idx: int) -> RID:
	var rid := Pt.rids[idx]
	if rid.is_valid():
		return rid
	rid = RenderingServer.instance_create2(Pt.mesh.get_rid(), _scenario)
	RenderingServer.instance_geometry_set_material_override(rid, Pt.mat.get_rid())
	RenderingServer.instance_set_ignore_culling(rid, true)
	RenderingServer.instance_geometry_set_cast_shadows_setting(rid, RenderingServer.SHADOW_CASTING_SETTING_OFF)
	RenderingServer.instance_set_visible(rid, false)
	Pt.rids[idx] = rid
	Pt.fx[idx] = Vector4(-1, -1, -1, -1)
	return rid


func _emit(name: String, k: int, m: Transform3D) -> void:
	var Pt: Part = _T.parts[name]
	var idx := _rob.slot * Pt.count + k
	Pt.used = true
	Pt.xf[idx] = m
	Pt.stamp[idx] = _frame
	if not draw or not _scenario.is_valid():
		if Pt.light:
			_light_color(Pt)   # keeps the Math.random() order of light colours that draw one (jet flames)
		return
	var rid := _inst(Pt, idx)
	RenderingServer.instance_set_transform(rid, m)
	if Pt.shown[idx] == 0:
		Pt.shown[idx] = 1
		RenderingServer.instance_set_visible(rid, true)
	if Pt.tint != 0 and _rob.has_tint:
		RenderingServer.instance_geometry_set_shader_parameter(rid, &"u_tint", _rob.tint)
		if Pt.tint == 2:
			RenderingServer.instance_geometry_set_shader_parameter(rid, &"u_tint2", _rob.tint2)
	if not Pt.light:
		var fx := Vector4(1.0 if _rob.flash > 0.0 else 0.0, 0.0, _tk, _ta)
		if fx != Pt.fx[idx]:
			Pt.fx[idx] = fx
			RenderingServer.instance_geometry_set_shader_parameter(rid, &"u_fx", fx)
	else:
		RenderingServer.instance_geometry_set_shader_parameter(rid, &"u_inst_color", InkLook.rgb(_light_color(Pt)))


func _light_color(Pt: Part) -> int:
	if Pt.lc != null:
		return (Pt.lc as Callable).call(_rob)
	if _T.vis.has("lightColor"):
		return (_T.vis["lightColor"] as Callable).call(_rob)
	return light_default(_rob)


## dragged by a singularity (gear.js, r.pull 0..1): the body tips toward the core from its feet, rocks and skips
func _pulled(r: EnemyRobot) -> void:
	var p := r.pull
	var t := r.pullT
	var ph := r.slot * 1.7
	var dx := (r.x if (is_nan(r.pullX) or r.pullX == 0.0) else r.pullX) - r.x
	var dz := (r.z if (is_nan(r.pullZ) or r.pullZ == 0.0) else r.pullZ) - r.z
	var d := hypot(dx, dz)
	if d == 0.0:
		d = 1.0
	_ax = Vector3(dz / d, 0.0, -dx / d)
	var qa := _axis_quat(_ax, p * (0.3 + 0.07 * sin(t * 8.5 + ph)))
	_q = qa * _q
	_ax = Vector3(dx / d, 0.0, dz / d)
	qa = _axis_quat(_ax, p * 0.1 * sin(t * 6.1 + ph))
	_q = qa * _q
	_v.y += p * p * (0.06 + 0.1 * absf(sin(t * 7.3 + ph)))
	_s.y *= 1.0 + 0.07 * p; _s.x *= 1.0 - 0.035 * p; _s.z *= 1.0 - 0.035 * p


## THREE.Quaternion.setFromAxisAngle (the axis is NOT normalised there: a zero axis gives (0, 0, 0, cos(a / 2)))
static func _axis_quat(axis: Vector3, angle: float) -> Quaternion:
	var h := angle / 2.0
	var s := sin(h)
	return Quaternion(axis.x * s, axis.y * s, axis.z * s, cos(h))


## THREE.Matrix4.compose for a quaternion that may not be unit length (as three.js computes it)
static func _compose(pos: Vector3, q: Quaternion, sc: Vector3) -> Transform3D:
	var x := q.x; var y := q.y; var z := q.z; var w := q.w
	var x2 := x + x; var y2 := y + y; var z2 := z + z
	var xx := x * x2; var xy := x * y2; var xz := x * z2
	var yy := y * y2; var yz := y * z2; var zz := z * z2
	var wx := w * x2; var wy := w * y2; var wz := w * z2
	var bx := Vector3((1.0 - (yy + zz)) * sc.x, (xy + wz) * sc.x, (xz - wy) * sc.x)
	var by := Vector3((xy - wz) * sc.y, (1.0 - (xx + zz)) * sc.y, (yz + wx) * sc.y)
	var bz := Vector3((xz + wy) * sc.z, (yz - wx) * sc.z, (1.0 - (xx + yy)) * sc.z)
	return Transform3D(Basis(bx, by, bz), pos)


## AI.sync(): pose every live robot. dt: the frame's time step (trooperrig.js measures it itself; 0 while paused)
func sync(dt := 0.016) -> void:
	if not ready_ok:
		return
	_frame += 1
	if not _scenario.is_valid() and is_inside_tree():
		_scenario = get_world_3d().scenario
	var rig_on: bool = rig != null and rig.ready
	for T in typeList:
		var hi := -1
		for s in range(CAP - 1, -1, -1):
			if T.slots[s].on:
				hi = s
				break
		_T = T
		for Pt in T.part_list:
			Pt.used = false
		var vis := T.vis
		var skip_pose: bool = rig_on and rig.TYPES.has(T.id)   # trooperrig.js: V.pose = function () {}
		for s in range(0, hi + 1):
			var r := T.slots[s]
			if not r.on:
				continue
			_rob = r
			# tint: rogue teal (blinks in its last 3 s), wet blue while a Hydrate coat lasts
			if r.rogue > 0.0:
				_tk = 1.0; _ta = 0.25 if (r.rogue < 3.0 and sin(r.rogue * 16.0) > 0.0) else 0.62
			elif r.wet > 0.0:
				_tk = 2.0; _ta = minf(1.0, r.wet * 1.5) * 0.85
			else:
				_tk = 0.0; _ta = 0.0
			var sq := r.squash
			_q = Quaternion(Vector3.UP, r.yaw); _v = Vector3(r.x, r.y, r.z); _s = Vector3(1.0 + sq * 0.22, 1.0 - sq * 0.3, 1.0 + sq * 0.22)
			if r.pull > 0.01 and not vis.get("flying", false):
				_pulled(r)
			P.base = _compose(_v, _q, _s)
			if not skip_pose:
				(vis["pose"] as Callable).call(r, P)
			if EnemyEnv.fx_on():
				EnemyEnv.blob(r.x, r.fy, r.z, float(vis["shadow"]) * (0.8 if vis.get("flying", false) else 1.0 - minf(0.5, r.y - r.fy)))
		# instances not emitted this frame are not drawn
		for Pt in T.part_list:
			var n := (maxi(hi, T.hi) + 1) * Pt.count
			for i in n:
				if Pt.shown[i] != 0 and Pt.stamp[i] != _frame:
					Pt.shown[i] = 0
					RenderingServer.instance_set_visible(Pt.rids[i], false)
		T.hi = hi
	if troops != null:
		troops.sync_runtime()
	if jets != null:
		jets.sync_runtime()
	if rig_on:
		rig.sync(dt)
	if hit_proxies:
		_sync_proxies()
	if show_hpbars and draw and is_inside_tree():
		if hpbars == null and ResourceLoader.exists("res://scripts/enemies/hpbars.gd"):
			hpbars = load("res://scripts/enemies/hpbars.gd").new(self)
		if hpbars != null:
			hpbars.update(dt, get_viewport().get_camera_3d())


## corpses: pop 0.3 m up (0.12 s), tip over (0.5 s), fade + sink (0.6 s); flyers drop to the ground meanwhile
func update_corpses(dt: float) -> void:
	for T in typeList:
		for i in CORPSE_CAP:
			var c := T.corpses[i]
			if not c.on:
				_corpse_hide(T, i)
				continue
			c.t += dt
			if c.y > c.fy:
				c.vy -= 16.0 * dt; c.y = maxf(c.fy, c.y + c.vy * dt); c.yaw += c.spin * dt
			var y: float
			var tip: float
			var alpha := 1.0
			if c.t < 0.12:
				y = c.y + sin(c.t / 0.12 * PI / 2.0) * 0.3; tip = 0.0
			elif c.t < 0.62:
				var k := (c.t - 0.12) / 0.5
				y = c.y + 0.3 * (1.0 - k * k); tip = k * k * (PI / 2.0)
			elif c.t < 1.22:
				var f := (c.t - 0.62) / 0.6
				y = c.y - f * 0.35; tip = PI / 2.0; alpha = 1.0 - f
			else:
				c.on = false
				_corpse_hide(T, i)
				continue
			var q := Quaternion(Vector3.UP, c.yaw)
			var q2 := _axis_quat(_ax, tip * c.tip)
			q = _qmul(q, q2)
			var m := _compose(Vector3(c.x, y + (0.3 * sin(tip) if tip > 0.0 else 0.0), c.z), q, Vector3.ONE)
			T.corpse_xf[i] = m
			if draw and _scenario.is_valid():
				var rid := T.corpse_rids[i]
				if not rid.is_valid():
					rid = RenderingServer.instance_create2(T.corpse_mesh.get_rid(), _scenario)
					RenderingServer.instance_geometry_set_material_override(rid, corpse_mat.get_rid())
					RenderingServer.instance_set_ignore_culling(rid, true)
					RenderingServer.instance_geometry_set_cast_shadows_setting(rid, RenderingServer.SHADOW_CASTING_SETTING_OFF)
					T.corpse_rids[i] = rid
					T.corpse_shown[i] = 0
					RenderingServer.instance_set_visible(rid, false)
				RenderingServer.instance_set_transform(rid, m)
				RenderingServer.instance_geometry_set_shader_parameter(rid, &"u_op", alpha)
				if T.corpse_shown[i] == 0:
					T.corpse_shown[i] = 1
					RenderingServer.instance_set_visible(rid, true)


## quaternion product without normalising (THREE.Quaternion.multiply)
static func _qmul(a: Quaternion, b: Quaternion) -> Quaternion:
	return Quaternion(
		a.x * b.w + a.w * b.x + a.y * b.z - a.z * b.y,
		a.y * b.w + a.w * b.y + a.z * b.x - a.x * b.z,
		a.z * b.w + a.w * b.z + a.x * b.y - a.y * b.x,
		a.w * b.w - a.x * b.x - a.y * b.y - a.z * b.z)


func _corpse_hide(T: TypeRec, i: int) -> void:
	if T.corpse_shown[i] != 0:
		T.corpse_shown[i] = 0
		RenderingServer.instance_set_visible(T.corpse_rids[i], false)


func _free_instances() -> void:
	for T in typeList:
		for Pt in T.part_list:
			for i in Pt.rids.size():
				if Pt.rids[i].is_valid():
					RenderingServer.free_rid(Pt.rids[i])
					Pt.rids[i] = RID()
					Pt.shown[i] = 0
		for i in T.corpse_rids.size():
			if T.corpse_rids[i].is_valid():
				RenderingServer.free_rid(T.corpse_rids[i])
				T.corpse_rids[i] = RID()
				T.corpse_shown[i] = 0
	if troops != null:
		troops.free_runtime()
	if jets != null:
		jets.free_runtime()
	if _bots != null:
		_bots.free(); _bots = null
	if _weapons_scene != null:
		_weapons_scene.free(); _weapons_scene = null


# ---------------------------------------------------------------- Area3D hit proxies (the physics hit contract)
## One pooled proxy per live robot: a Node3D in group "enemies" with take_hit(info) and three Area3D hit zones on
## physics layer 8 (meta "target" = the proxy, "part" = 'body' | 'core' | 'head'), the same volumes AI.raycast tests.
func _sync_proxies() -> void:
	if not is_inside_tree():
		return
	if _proxy_root == null:
		_proxy_root = Node3D.new()
		_proxy_root.name = "HitProxies"
		_proxy_root.top_level = true
		add_child(_proxy_root)
	var n := 0
	var scr: GDScript = load("res://scripts/enemies/enemy_hit_proxy.gd")
	for r in robots:
		if not r.on or r.state == "pose" or r.state == "spawn":
			continue
		if n >= _proxies.size():
			var px: Node3D = scr.new()
			_proxy_root.add_child(px)
			_proxies.append(px)
		var pr: Node3D = _proxies[n]
		pr.call("bind", self, r)
		n += 1
	for i in range(n, _proxies.size()):
		(_proxies[i] as Node3D).call("unbind")
