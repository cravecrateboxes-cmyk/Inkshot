class_name EnemyTroops
extends RefCounted
## Port of Inkbolt src/game/troops.js (IB.Troops): the Soldier and its kin (Robot Trooper 'mech', Grenadier, Rocket
## Soldier: one brain, thinkSoldier), the Blade Bot (katana / Voltaxe / kusarigama), the Hawk, the enemy grenade pool
## (frag grenades and 40 mm launcher grenades, red rings), the blade smear arcs, and the damage over time the player
## takes from the Voltaxe and from special rounds (shock / acid). Registers its VIS / BEH entries into EnemyAI and
## rides its update / sync / clear, exactly as troops.js wraps the AI runtime.
## Test hooks: stats(), grenades, shells, rockets.

const G := 16.0
const KCHAIN := 16
const NR := 0.07
const SMEAR_CAP := 40
const BWEAP: Array[String] = ["Katana", "Axe", "Kusari", "Katana2", "Axe2", "Kusari2"]
const HAWK_KINDS: Array[String] = ["bullet", "shock", "acid", "boom"]
const SMEAR_COL := {"katana": 0xDCEBFF, "eaxe": 0x6FEFFF, "kusari": 0xFFE2D6}

class Nade:
	extends RefCounted
	var on := false
	var x := 0.0; var y := 0.0; var z := 0.0; var vx := 0.0; var vy := 0.0; var vz := 0.0
	var t := 0.0; var fuse := 2.0
	var rest := false
	var spin := 0.0; var rx := 0.0; var rz := 0.0; var R := 3.4; var dmg := 0.0; var rdmg := 0.0
	var impact := false
	var lx := 0.0; var ly := 0.0; var lz := 0.0; var shellFuse := 0.45
	var src := {"x": 0.0, "z": 0.0, "type": "soldier", "proj": true}

var ai: EnemyAI
var PAL: Dictionary
var grenades: Array[Nade] = []
var nadeCap := 12
var liveNadeMax := 2
var shock := {"left": 0.0, "tick": 0.0, "dps": 0.0, "src": {"x": 0.0, "z": 0.0, "type": "blader", "proj": true}}
var acid := {"left": 0.0, "tick": 0.0, "dps": 0.0, "src": {"x": 0.0, "z": 0.0, "type": "soldier", "proj": true}}
var shells := 0
var rockets := 0
var smear_count := 0
var _wx := 0.0; var _wy := 0.0; var _wz := 0.0
var _t := 0.0
var _smear_mm: MultiMesh; var _smear: MultiMeshInstance3D
var _ring_mm: MultiMesh; var _ring: MultiMeshInstance3D
var _nade_rids: Array[RID] = []
var _nade_shown := PackedByteArray()
var _nade_mesh: Mesh
var nade_xf: Array[Transform3D] = []


func _init(owner_ai: EnemyAI) -> void:
	ai = owner_ai
	PAL = InkLook.PAL
	var V := ai.VIS
	V["soldier"] = {
		"radius": 0.36, "y0": 0.05, "y1": 1.86, "coreR": 0.11, "shadow": 0.55, "eye": 1.7, "home": "keep",
		"parts": [["Hips", 1, "BOT_SOLDIER_Hips", {"tint": true}], ["Thigh", 2, "BOT_SOLDIER_Thigh", {"tint": true}],
			["Shin", 2, "BOT_SOLDIER_Shin", {"tint": true}],
			["TorsoA", 1, "BOT_SOLDIER_TorsoA", {"tint": true, "opt": true}], ["TorsoB", 1, "BOT_SOLDIER_TorsoB", {"tint": true, "opt": true}],
			["HelmA", 1, "BOT_SOLDIER_HelmA", {"tint": true, "opt": true}], ["HelmB", 1, "BOT_SOLDIER_HelmB", {"tint": true, "opt": true}],
			["HelmC", 1, "BOT_SOLDIER_HelmC", {"tint": true, "opt": true}],
			["ArmR", 1, "BOT_SOLDIER_ArmR", {"tint": true}], ["ArmL", 1, "BOT_SOLDIER_ArmL", {"tint": true}],
			["Nade", 1, "BOT_SOLDIER_Nade", {"opt": true}], ["Visor", 1, "BOT_SOLDIER_Visor", {"light": true}]],
		"sockets": _sock_soldier, "init": _init_soldier, "onDamage": _on_damage_soldier, "pose": _pose_soldier,
		"lightColor": _light_soldier, "corpse": _corpse_soldier, "face": _face_soldier}
	# Robot Trooper ('mech') and Grenadier: the Soldier's brain, rigid fallback parts, hit volumes and death
	V["mech"] = (V["soldier"] as Dictionary).duplicate()
	V["grenadier"] = (V["soldier"] as Dictionary).duplicate()
	# Rocket Soldier (levels 35+): the Soldier's body and brain, a Murmur or a Hothead on its shoulder (trooperrig)
	V["rocketeer"] = (V["soldier"] as Dictionary).duplicate()
	V["rocketeer"]["init"] = _init_rocketeer
	V["blader"] = {
		"radius": 0.48, "y0": 0.15, "y1": 0.95, "coreR": 0.16, "shadow": 0.6, "eye": 0.6, "home": "stalk",
		"parts": [["Body", 1, "BOT_BLADER_Body", {}], ["Hub", 1, "BOT_BLADER_Hub", {}],
			["Katana", 1, "BOT_BLADER_Katana", {"opt": true}], ["Axe", 1, "BOT_BLADER_Axe", {"opt": true}],
			["Fundo", 1, "BOT_BLADER_Fundo", {"opt": true}], ["Kusari", 1, "BOT_BLADER_Kusari", {"opt": true}],
			["Chain", KCHAIN, "BOT_BLADER_Chain", {"opt": true}],
			["Body2", 1, "BOT_BLADER_Body2", {"opt": true}], ["Hub2", 1, "BOT_BLADER_Hub2", {"opt": true}],
			["Katana2", 1, "BOT_BLADER_Katana2", {"opt": true}], ["Axe2", 1, "BOT_BLADER_Axe2", {"opt": true}],
			["Kusari2", 1, "BOT_BLADER_Kusari2", {"opt": true}],
			["Light", 1, "BOT_BLADER_Light", {"light": true}]],
		"sockets": _sock_blader, "init": _init_blader, "onDamage": _on_damage_blader, "noStagger": _no_stagger_blader,
		"onPlayerKill": _on_player_kill_blader, "pose": _pose_blader, "lightColor": _light_blader, "corpse": _corpse_blader, "face": _face_blader}
	V["hawk"] = {
		"radius": 0.42, "y0": 0.08, "y1": 0.56, "coreR": 0.13, "shadow": 0.55, "eye": 0.3, "home": "keep", "flying": true, "centre": 0.3,
		"parts": [["Body", 1, "BOT_HAWK_Body", {"tint": true}], ["Fan", 2, "BOT_HAWK_Fan", {"tint": true}],
			["Rotor", 2, "BOT_HAWK_Rotor", {}], ["Gun", 1, "BOT_HAWK_Gun", {"tint": true}],
			["Light", 1, "BOT_HAWK_Light", {"light": true}]],
		"sockets": _sock_hawk, "init": _init_hawk, "pose": _pose_hawk, "lightColor": _light_hawk, "corpse": _corpse_hawk}
	var B := ai.BEH
	B["soldier"] = {"think": _think_soldier, "tick": _tick_soldier}
	B["mech"] = B["soldier"]; B["grenadier"] = B["soldier"]; B["rocketeer"] = B["soldier"]
	B["blader"] = {"think": _think_blader_any, "tick": _tick_blader_any}
	B["hawk"] = {"think": _think_hawk, "tick": _tick_hawk}


static func _stat(r: EnemyRobot, k: String, f: float) -> float:
	var val: Variant = r.def.get(k)
	return f if val == null else float(val)


func _rnd(a: float, b: float) -> float:
	return a + ai.rnd() * (b - a)


static func _ease(k: float) -> float:
	k = 0.0 if k < 0.0 else (1.0 if k > 1.0 else k)
	return k * k * (3.0 - 2.0 * k)


func _sfx(name: String, x: float, z: float, gain := 1.0, pitch := 1.0) -> void:
	EnemyEnv.play(name, x, z, gain, pitch)


static func _hexrgb(hex: String) -> int:
	return hex.trim_prefix("#").hex_to_int()


## IB.pickOdds: weighted pick from {key: odds} with x in [0, 1)
static func pick_odds(odds: Dictionary, x: float) -> String:
	var keys := odds.keys()
	var tot := 0.0
	for k: String in keys:
		tot += float(odds[k])
	var acc := 0.0
	var t := x * tot
	for k: String in keys:
		acc += float(odds[k])
		if t < acc:
			return k
	return keys[keys.size() - 1]


# ======================================================================= SOLDIER
func _sk(n: String) -> Array:
	return ai.sock("BOT_SOLDIER_" + n)


func _sock_soldier(v: Dictionary) -> void:
	v["hips"] = [_sk("HIP0"), _sk("HIP1")]; v["waist"] = _sk("WAIST"); v["neck"] = _sk("NECK"); v["sh"] = [_sk("SHOULDER0"), _sk("SHOULDER1")]
	v["visor"] = _sk("VISOR"); v["muzzle"] = _sk("MUZZLE"); v["handL"] = _sk("HANDL")
	var c := _sk("CORE")
	v["coreY"] = float(v["waist"][1]) + float(c[1]); v["coreZ"] = c[2]


func _init_soldier(r: EnemyRobot, opts: Dictionary) -> void:
	var d := r.def
	var A: Array = d.get("armour", ["#EEF1F5"])
	r.has_tint = true
	r.armour = int(ai.rnd() * A.size())
	r.tintHex = _hexrgb(A[r.armour]); r.tint = InkLook.rgb(r.tintHex)
	var ts: Array = d.get("torsos", ["A"])
	r.torso = ts[int(ai.rnd() * ts.size())]
	var hs: Array = d.get("helmets", ["A"])
	r.helm = hs[int(ai.rnd() * hs.size())]
	r.shield = float(d.get("shield", 0.0)) * ai.hpMul; r.maxShield = r.shield; r.shT = 99.0; r.shFx = 0.0
	r.nades = int(d["grenades"]) if d.has("grenades") else 3
	r.ncool = _rnd(2.5, 5.0); r.mcool = 0.0; r.act = ""
	# overwhelm control: about 40 % of soldiers are poorer shots (core/damage.js sloppyAim / SLOPPY)
	ai.soldierSeq += 1
	r.sloppy = InkDamage.sloppy_aim(ai.soldierSeq) if not opts.get("pose", false) else false
	r.legRel = 0.0; r.legDir = 1.0; r.legMove = 0.0; r.aim = -0.25; r.rigPitch = 0.0; r.rigPush = 0.0; r.throwL = 0.0; r.holdNade = false; r.bit = false; r.twist = 0.0


func _init_rocketeer(r: EnemyRobot, opts: Dictionary) -> void:
	_init_soldier(r, opts)
	r.launcher = pick_odds(ai.ENEMIES["rocketeer"]["launchers"], ai.rnd())
	r.nades = 0


func _on_damage_soldier(r: EnemyRobot, dmg: float, _opts: Dictionary) -> float:
	if not (r.maxShield > 0.0):
		return dmg
	r.shT = 0.0   # any hit restarts the recharge delay
	if r.shield <= 0.0:
		return dmg
	var ab := minf(r.shield, dmg)
	var y := r.y + 1.2
	r.shield -= ab
	if EnemyEnv.boom_ready() and r.shFx <= 0.0:
		r.shFx = 0.08
		EnemyEnv.zap(r.x, y, r.z, 0.45, 0x8ED2FF)
	if r.shield <= 0.001:   # shield breaks: a blue burst and a crackle
		r.shield = 0.0
		if EnemyEnv.boom_ready():
			EnemyEnv.zap(r.x, y, r.z, 1.3, 0x5FC2FF)
			EnemyEnv.sparks(r.x, y, r.z, 0.0, 0.5, 0.0, 10, 0x8ED2FF)
		_sfx("boltHit", r.x, r.z, 0.9, 0.6)
	return dmg - ab


func _pose_soldier(r: EnemyRobot, Pz: EnemyAI.Poser) -> void:
	var v: Dictionary = ai.VIS["soldier"]
	var ph := r.walk * 1.9
	var mv := r.legMove
	var bob := absf(sin(ph)) * 0.035 * mv - r.crouch * 0.06
	# hips and legs face the way it walks (legRel off the torso yaw)
	Pz.root().ry(r.legRel).t(0.0, bob, 0.0).emit("Hips", 0)
	var hips: Array = v["hips"]
	for i in 2:
		var s := sin(ph + i * PI) * r.legDir
		var sw := s * 0.5 * mv
		var knee := maxf(0.0, cos(ph + i * PI) * r.legDir) * 0.95 * mv + r.crouch * 0.5
		Pz.push().tv(hips[i]).rx(-sw - r.crouch * 0.35).emit("Thigh", i).t(0.0, -0.43, 0.0).rx(knee).emit("Shin", i).pop()
	# torso turns to aim; arms + rifle pitch about the shoulder line
	Pz.root().t(0.0, bob, 0.0).tv(v["waist"]).ry(r.twist).rx(r.crouch * 0.12)
	Pz.emit("TorsoB" if r.torso == "B" else "TorsoA", 0)
	Pz.push().tv(v["neck"]).rx(-r.aim * 0.4).emit("Helm" + r.helm, 0)
	Pz.tv(v["visor"]).emit("Visor", 0).pop()
	var th := -r.aim + r.rigPitch
	var sh: Array = v["sh"]
	Pz.push().tv(sh[0]).rx(th).t(0.0, 0.0, r.rigPush - r.kick * 0.04).emit("ArmR", 0).pop()
	Pz.push().tv(sh[1]).rx(th + r.throwL).t(0.0, 0.0, r.rigPush).emit("ArmL", 0)
	if r.holdNade:
		Pz.tv(v["handL"]).ry(r.st * 6.0).emit("Nade", 0)
	Pz.pop()


func _light_soldier(r: EnemyRobot) -> int:
	if r.state == "windup" and int(r.st * 14.0) % 2 == 0:
		return PAL["red"]
	if r.alert > 0.0:
		return PAL["red"] if sin(r.alert * 40.0) > 0.0 else 0x7FE8FF
	return 0x3C7C8C if r.state == "idle" else 0x7FE8FF


static func _tr(x: float, y: float, z: float) -> Transform3D:
	return Transform3D(Basis.IDENTITY, Vector3(x, y, z))


func _corpse_soldier(v: Dictionary, add: Callable) -> void:
	var Wt: Array = v["waist"]; var nk: Array = v["neck"]; var sh: Array = v["sh"]
	add.call("BOT_SOLDIER_Hips", Transform3D.IDENTITY)
	for h: Array in v["hips"]:
		add.call("BOT_SOLDIER_Thigh", _tr(h[0], h[1], h[2]))
		add.call("BOT_SOLDIER_Shin", _tr(h[0], h[1] - 0.43, h[2]))
	add.call("BOT_SOLDIER_TorsoA", _tr(Wt[0], Wt[1], Wt[2]))
	add.call("BOT_SOLDIER_HelmA", _tr(Wt[0] + nk[0], Wt[1] + nk[1], Wt[2] + nk[2]))
	add.call("BOT_SOLDIER_ArmR", _tr(Wt[0] + sh[0][0], Wt[1] + sh[0][1], Wt[2] + sh[0][2]))
	add.call("BOT_SOLDIER_ArmL", _tr(Wt[0] + sh[1][0], Wt[1] + sh[1][1], Wt[2] + sh[1][2]))


# the torso aims at the target while the legs walk the way it moves (backwards when backing off)
func _face_soldier(r: EnemyRobot, dt: float, Pt: EnemyAI.Target, dx: float, dz: float, _dist: float, hs: float, _fwd: float, mode: String) -> void:
	var busy := r.state == "windup" or r.state == "attack"
	if r.state != "stagger" and r.state != "blinded":
		if Pt.alive and mode == "" and r.state != "idle" and (r.seesPlayer or busy or r.lost < 1.5):
			ai.turn_to(r, atan2(dx, dz), 9.0 if busy else 6.0, dt)
		elif hs > 0.3:
			ai.turn_to(r, atan2(r.vx, r.vz), 6.0, dt)
	if hs > 0.3:
		var rel := EnemyAI.wrap_angle(atan2(r.vx, r.vz) - r.yaw)
		var dir := 1.0
		if absf(rel) > PI * 0.6:
			rel = EnemyAI.wrap_angle(rel + PI); dir = -1.0
		r.legRel += (EnemyAI.clampf2(rel, -1.15, 1.15) - r.legRel) * minf(1.0, dt * 8.0); r.legDir = dir
	else:
		r.legRel *= maxf(0.0, 1.0 - dt * 4.0)
	r.legMove += ((minf(1.0, hs / 2.6) if hs > 0.3 else 0.0) - r.legMove) * minf(1.0, dt * 7.0)
	if not busy:
		r.crouch = maxf(0.0, r.crouch - dt * 3.0)
	r.twist += ((-0.35 if (r.state == "attack" and r.act == "melee") else 0.0) - r.twist) * minf(1.0, dt * 12.0)


# world position of a point given in a shoulder's arm space (aim rig rotated by th, pushed along its z)
func _arm_point(r: EnemyRobot, shi: int, pt: Array, th: float, push: float) -> void:
	var v: Dictionary = ai.VIS["soldier"]
	var s: Array = v["sh"][shi]
	var c := cos(th); var sn := sin(th)
	var pz: float = pt[2] + push
	var lx: float = s[0] + pt[0]
	var ly: float = float(v["waist"][1]) + s[1] + (pt[1] * c - pz * sn)
	var lz: float = s[2] + (pt[1] * sn + pz * c)
	var sy := sin(r.yaw); var cy := cos(r.yaw)
	_wx = r.x + lx * cy + lz * sy; _wy = r.y + ly; _wz = r.z - lx * sy + lz * cy


# r.muzzleW || armPoint(r, 0, VIS.soldier.muzzle, -r.aim + r.rigPitch, r.rigPush)
func _muzzle(r: EnemyRobot) -> void:
	if r.muzzleW_has:
		_wx = r.muzzleW.x; _wy = r.muzzleW.y; _wz = r.muzzleW.z
	else:
		_arm_point(r, 0, ai.VIS["soldier"]["muzzle"], -r.aim + r.rigPitch, r.rigPush)


static func _aim_at(r: EnemyRobot, p: EnemyAI.Target) -> float:
	return atan2(p.y + 1.15 - (r.y + 1.44), maxf(0.6, EnemyAI.hypot(p.x - r.x, p.z - r.z)))


func live_nades() -> int:
	var n := 0
	for g in grenades:
		if g.on:
			n += 1
	return n


func _think_soldier(r: EnemyRobot, dt: float, ctx: EnemyAI.Ctx, zone: int, dx: float, dz: float, dist: float) -> void:
	var p := ctx.player
	var def := r.def
	var speed := EnemyAI.dnum(def, "speed", 3.2)
	var T := ai.tempo_now
	var lv := ai.off_level(r, p, zone)
	var GL: bool = def.get("launcher", false)
	var RL: bool = def.get("rockets", false)
	var tm: float = T["tellMul"]
	var wuF := EnemyAI.dnum(def, "windup", 0.45) * tm
	var wuN := EnemyAI.dnum(def, "grenadeWindup", 0.6) * tm
	var wuM := EnemyAI.dnum(def, "meleeWindup", 0.4) * tm
	var k: float
	r.ncool -= dt; r.mcool -= dt
	if r.state != "windup" or r.act != "melee":
		r.rigPitch *= maxf(0.0, 1.0 - dt * 8.0); r.rigPush *= maxf(0.0, 1.0 - dt * 8.0)
	match r.state:
		"keep":
			r.aim += ((_aim_at(r, p) if r.seesPlayer else -0.3) - r.aim) * minf(1.0, dt * 5.0)
			r.throwL *= maxf(0.0, 1.0 - dt * 6.0)
			if not p.alive:
				return
			r.thinkT -= dt
			if r.thinkT <= 0.0 or (r.mode == "strafe" and r.bump > 0.25):
				if r.bump > 0.25:
					r.sdir = -r.sdir; r.bump = 0.0
				ai.plan_keep(r, ctx, zone, dist)
			ai.keep_move(r, ctx, zone, dx, dz, dist, speed)
			var gr: Array = def.get("grenadeRange", [6.0, 19.0])
			if r.seesPlayer and not lv and dist < EnemyAI.dnum(def, "meleeRange", 2.2) and r.mcool <= 0.0 and (ai.take_token(r) or dist < 1.6):
				r.act = "melee"; ai.set_state(r, "windup"); ai.play("servo", r, 0.6)
			elif r.seesPlayer and r.nades > 0 and r.ncool <= 0.0 and dist > float(gr[0]) and dist < float(gr[1]) and live_nades() < liveNadeMax and ai.take_token(r):
				r.act = "nade"; ai.set_state(r, "windup"); r.holdNade = true; ai.play("clank", r, 0.8)
			elif (not (GL or RL) or dist > float(def.get("minRange", 0.0))) and ai.can_fire(r, ctx, dist):
				r.act = "rl" if RL else ("gl" if GL else "fire")
				ai.set_state(r, "windup"); ai.play("clank" if (GL or RL) else "servo", r, 0.45)
		"windup":
			if r.act == "melee":
				ai.turn_to(r, atan2(dx, dz), 12.0, dt)
				k = _ease(r.st / wuM); r.rigPitch = 0.55 * k; r.rigPush = -0.14 * k; r.crouch = 0.4 * k
				ai.tell(r, r.st / wuM)
				if dist > 1.4:
					ai.move(dx, dz, speed * 0.8)   # step in
				if r.st >= wuM:
					ai.set_state(r, "attack"); r.bit = false; ai.play("shove", r, 0.9)
			elif r.act == "nade":
				ai.turn_to(r, atan2(dx, dz), 8.0, dt)
				r.aim += (_aim_at(r, p) - r.aim) * minf(1.0, dt * 6.0)
				r.throwL = -2.5 * _ease(r.st / wuN)
				ai.tell(r, r.st / wuN)
				if r.st >= wuN:
					_throw_nade(r, p); ai.set_state(r, "attack")
			elif r.act == "rl":   # Rocket Soldier: shoulders the launcher, aims, a long tell
				ai.turn_to(r, atan2(dx, dz), 8.0, dt)
				r.aim += (_aim_at(r, p) + (0.2 if r.launcher == "murmur" else 0.02) - r.aim) * minf(1.0, dt * 7.0)
				ai.tell(r, r.st / wuF)
				ai.move(-dz * r.sdir, dx * r.sdir, speed * 0.15)
				if r.st >= wuF:
					ai.set_state(r, "attack"); r.shots = 0; r.shotT = 0.0
			elif r.act == "gl":   # Grenadier: brings the launcher up, aims high, a longer tell
				ai.turn_to(r, atan2(dx, dz), 9.0, dt)
				r.aim += (_aim_at(r, p) + 0.12 - r.aim) * minf(1.0, dt * 7.0)
				ai.tell(r, r.st / wuF)
				ai.move(-dz * r.sdir, dx * r.sdir, speed * 0.2)
				if r.st >= wuF:
					_launch_shell(r, p); ai.set_state(r, "attack")
			else:
				r.aim += (_aim_at(r, p) - r.aim) * minf(1.0, dt * 9.0)
				ai.tell(r, r.st / wuF)
				ai.move(-dz * r.sdir, dx * r.sdir, speed * 0.3)   # keeps sidestepping while it brings the rifle up
				if r.st >= wuF:
					ai.set_state(r, "attack"); r.shots = 0; r.shotT = 0.0
		"attack":
			if r.act == "melee":
				k = minf(1.0, r.st / 0.1); r.rigPitch = 0.55 - 1.5 * k; r.rigPush = -0.14 + 0.5 * k; r.crouch = 0.4 * (1.0 - k)
				if not r.bit and r.st >= 0.06:
					r.bit = true
					var fx := sin(r.yaw); var fz := cos(r.yaw)
					var facing := (dx * fx + dz * fz) / dist
					if dist < EnemyAI.dnum(def, "meleeRange", 2.2) + 0.45 and facing > 0.4 and absf(p.y - r.fy) < 1.3:
						ctx.hurt.call(r, EnemyAI.dnum(def, "meleeDamage", 14.0) * r.dmgMul)
						if p.robot == null:
							var kb := EnemyAI.dnum(def, "meleeKnock", 6.0)
							p.knockX += dx / dist * kb; p.knockZ += dz / dist * kb
						if EnemyEnv.boom_ready():
							EnemyEnv.word("WHAM!", p.x, p.y + 1.9, p.z, 1.1)
							EnemyEnv.sparks(r.x + dx / dist * 1.0, r.y + 1.3, r.z + dz / dist * 1.0, -dx / dist, 0.3, -dz / dist, 6)
						ai.play("clank", r, 1.0)
				if r.st >= 0.22:
					ai.set_state(r, "recover")
			elif r.act == "nade":
				r.throwL += (0.5 - r.throwL) * minf(1.0, dt * 22.0)   # follow-through
				if r.st >= 0.25:
					ai.set_state(r, "recover")
			elif r.act == "rl":
				var RLd: Dictionary = def.get(r.launcher, def.get("hothead", {}))
				ai.turn_to(r, atan2(dx, dz), 6.0, dt)
				r.aim += (_aim_at(r, p) + (0.2 if r.launcher == "murmur" else 0.02) - r.aim) * minf(1.0, dt * 6.0)
				r.shotT -= dt
				if r.shots < float(RLd["rockets"]) and r.shotT <= 0.0:
					_fire_rocket(r, p, RLd); r.shots += 1; r.shotT = RLd["gap"]
				if r.shots >= float(RLd["rockets"]) and r.shotT <= -0.3:
					ai.set_state(r, "recover")
			elif r.act == "gl":
				r.kick *= maxf(0.0, 1.0 - dt * 5.0)
				if r.st >= 0.3:
					ai.set_state(r, "recover")
			else:
				r.aim += (_aim_at(r, p) - r.aim) * minf(1.0, dt * 6.0)
				ai.move(-dz * r.sdir, dx * r.sdir, speed * 0.3)
				r.shotT -= dt
				var bolts := EnemyAI.dnum(def, "bolts", 4.0)
				if r.shots < bolts and r.shotT <= 0.0:
					_muzzle(r)   # the carbine's muzzle (trooperrig)
					fire_round(r, _wx, _wy, _wz, p, EnemyAI.dnum(def, "boltSpeed", 58.0), EnemyAI.dnum(def, "damage", 6.0) * r.dmgMul, 0.4, 0.04 if r.shots != 0 else 0.01)
					r.shots += 1; r.shotT = 0.1
				if r.shots >= bolts and r.shotT <= -0.08:
					ai.set_state(r, "recover")
		"recover":
			if r.token:
				ai.release_token(r)
			r.throwL *= maxf(0.0, 1.0 - dt * 6.0)
			r.aim += ((_aim_at(r, p) if r.seesPlayer else -0.3) - r.aim) * minf(1.0, dt * 3.0)
			var rt := 0.6 if r.act == "melee" else (0.45 if r.act == "nade" else EnemyAI.dnum(def, "recover", 0.7))
			if r.st >= rt:
				ai.set_state(r, "keep"); r.thinkT = 0.0
				var cm: float = T["coolMul"]
				if r.act == "melee":
					r.mcool = 1.4 + ai.rnd() * 0.8
				elif r.act == "nade":
					var ge: Array = def.get("grenadeEvery", [6.0, 10.0])
					r.ncool = _rnd(ge[0], ge[1]) * cm * float(ai.late_boom()["cool"]); r.cool = maxf(r.cool, 0.6)
				elif r.act == "rl":
					var rf: Array = (def.get(r.launcher, def.get("hothead", {})) as Dictionary)["fireEvery"]
					r.cool = _rnd(rf[0], rf[1])   # flat: slower than every other soldier
				elif r.act == "gl":
					var fe: Array = def.get("fireEvery", [3.4, 5.0])
					r.cool = _rnd(fe[0], fe[1]) * cm * float(ai.late_boom()["cool"])
				else:
					r.cool = (1.1 + ai.rnd() * 1.3) * cm
				r.act = ""


func _tick_soldier(r: EnemyRobot, dt: float, _ctx: EnemyAI.Ctx) -> void:
	r.shFx -= dt
	if r.maxShield > 0.0:
		r.shT += dt
		if r.shT >= _stat(r, "shieldDelay", 3.5) and r.shield < r.maxShield:
			r.shield = minf(r.maxShield, r.shield + _stat(r, "shieldRate", 24.0) * ai.hpMul * dt)
	if r.state != "windup" or r.act != "nade":
		r.holdNade = false


## Rocket Soldier (levels 35+): a rocket from its launcher's muzzle (trooperrig r.muzzleW)
func _fire_rocket(r: EnemyRobot, p: EnemyAI.Target, L: Dictionary) -> void:
	if ai.jets == null:
		return
	_muzzle(r)
	var mx := _wx; var my := _wy; var mz := _wz
	var lb: float = ai.late_boom()["dmg"]
	var mul := ai.rogueDmgMul if r.rogue > 0.0 else 1.0
	var o := {"speed": float(L["speed"]), "turn": float(L["turn"]), "homeT": float(L["homeT"]), "R": float(L["radius"]), "dmg": float(L["damage"]) * r.dmgMul * lb,
		"rdmg": float(L["robotDamage"]) * ai.hpMul * mul, "sc": EnemyAI.dnum(L, "scale", 1.0)}
	var sy := sin(r.yaw); var cy := cos(r.yaw)
	var SL := 1.8 if r.sloppy else 1.0
	var dx: float; var dy: float; var dz: float; var tx: float; var ty: float; var tz: float
	if r.launcher == "murmur":
		var side := (1.0 if r.shots % 2 != 0 else -1.0) * _rnd(0.15, 0.4)
		dx = sy + cy * side; dy = 0.55; dz = cy - sy * side
		tx = p.x; ty = p.y + 1.0; tz = p.z
		o["track"] = true; o["color"] = 0xFFD86A; o["sound"] = "missile"
	else:
		var d := EnemyAI.hypot(p.x - mx, p.z - mz)
		var t := d / float(L["speed"])
		tx = p.x + p.vx * t * 0.4 + _rnd(-0.5, 0.5) * SL; tz = p.z + p.vz * t * 0.4 + _rnd(-0.5, 0.5) * SL; ty = p.y + 0.7
		dx = tx - mx; dy = ty - my; dz = tz - mz
		o["color"] = 0xFFB21E; o["sound"] = "rocket"
	ai.jets.er_fire(r, mx, my, mz, dx, dy, dz, tx, ty, tz, o)
	if EnemyEnv.fx_on():
		EnemyEnv.puff(mx, my, mz, 4, PAL["paper"], 0.1, 0.35, 1.6)
		EnemyEnv.puff(mx - sy * 0.9, my + 0.05, mz - cy * 0.9, 3, 0xE9E4F0, 0.12, 0.45, 1.2)   # back blast
	r.kick = 1.0; rockets += 1


## a carbine round: a fast tracer bullet; now and then (def.specialRounds odds) an explosive, shock or acid round
func fire_round(r: EnemyRobot, mx: float, my: float, mz: float, p: EnemyAI.Target, speed: float, dmg: float, lead: float, spread: float, kind0 := "") -> void:
	var T := ai.tempo_now
	var tx := p.x; var ty := p.y + 1.15; var tz := p.z
	var dx := tx - mx; var dy := ty - my; var dz := tz - mz
	var d := sqrt(dx * dx + dy * dy + dz * dz)
	if d == 0.0:
		d = 1.0
	lead = lead + float(T["leadAdd"]); spread = spread * float(T["aimMul"])
	if r.sloppy and p.robot == null:   # a poorer shot: wider spread, less lead
		var SL: Dictionary = InkDamage.SLOPPY
		spread = spread * float(SL["spreadMul"]) + float(SL["spreadAdd"]); lead *= float(SL["leadMul"])
	if lead != 0.0:
		var tt := d / speed
		tx += p.vx * tt * lead; tz += p.vz * tt * lead
		dx = tx - mx; dz = tz - mz
		d = sqrt(dx * dx + dy * dy + dz * dz)
		if d == 0.0:
			d = 1.0
	dx /= d; dy /= d; dz /= d
	if spread != 0.0:
		dx += (ai.rnd() - 0.5) * spread; dy += (ai.rnd() - 0.5) * spread * 0.6; dz += (ai.rnd() - 0.5) * spread
	var b: Variant = EnemyEnv.fire(mx, my, mz, dx, dy, dz, speed, dmg * ai.rogueDmgMul if r.rogue > 0.0 else dmg, r, 1 if r.rogue > 0.0 else (2 if p.robot != null else 0))
	if b != null or force_round_rolls:
		var sp: Dictionary = r.def.get("specialRounds", {})
		var x := ai.rnd()
		var acc := 0.0
		var kind := kind0 if kind0 != "" else "bullet"
		if kind0 == "":
			var bc: float = ai.late_boom()["cool"]
			for kk: String in sp:
				acc += float(sp[kk]) / bc if kk == "boom" else float(sp[kk])
				if x < acc:
					kind = kk
					break
		last_round_kind = kind
		if b is Dictionary:
			b["kind"] = kind
			if kind == "boom" and not (r.rogue > 0.0):
				b["dmg"] = float(b["dmg"]) * float(ai.late_boom()["dmg"])   # levels 20+: explosive rounds hit a little softer
	if EnemyEnv.boom_on():
		EnemyEnv.muzzle(mx, my, mz, 0.3)
	if EnemyEnv.fx_on():
		EnemyEnv.puff(mx, my, mz, 1, PAL["paper"], 0.06, 0.18, 1.4)
	_sfx("gun", r.x, r.z, 0.45, 1.25 + ai.rnd() * 0.15)
	r.kick = 1.0
	ai.shots_fired += 1
var force_round_rolls := false     ## tests: roll the round kind even without a projectile system (as if Pj.fire returned a bolt)
var last_round_kind := ""


## damage over time on the player from special rounds: 'shock' (shares the Voltaxe's shock) or 'acid'
func dot(kind: String, src: Variant, dps: float, time: float) -> void:
	var S := acid if kind == "acid" else shock
	S["dps"] = maxf(float(S["dps"]) if float(S["left"]) > 0.0 else 0.0, dps)
	S["left"] = maxf(float(S["left"]), time)
	if float(S["tick"]) <= 0.0:
		S["tick"] = 0.4
	if src != null:
		S["src"]["x"] = EnemyAI.FxLike.gx(src); S["src"]["z"] = EnemyAI.FxLike.gz(src)


# ---------------- enemy grenades ----------------
func _free_nade() -> Nade:
	for g in grenades:
		if not g.on:
			return g
	return null


func _throw_nade(r: EnemyRobot, p: EnemyAI.Target) -> void:
	if r.nades <= 0:
		return
	var g := _free_nade()
	r.holdNade = false
	if g == null:
		return
	r.nades -= 1
	var hx: float; var hy: float; var hz: float
	if r.handLW_has:
		hx = r.handLW.x; hy = r.handLW.y + 0.1; hz = r.handLW.z
	else:
		_arm_point(r, 1, ai.VIS["soldier"]["handL"], -r.aim + r.throwL, 0.0)
		hx = _wx; hy = _wy; hz = _wz
	var dx := p.x - hx
	var dz := p.z - hz
	var d := EnemyAI.hypot(dx, dz)
	var t := EnemyAI.clampf2(0.55 + d * 0.05, 0.7, 1.4)
	var lead := 0.5
	# aim a little short: the grenade skids on to the player's feet (plus a little scatter)
	var sh := minf(0.9, d * 0.1) / (d if d != 0.0 else 1.0)
	var tx := p.x - dx * sh + p.vx * t * lead + _rnd(-0.6, 0.6)
	var tz := p.z - dz * sh + p.vz * t * lead + _rnd(-0.6, 0.6)
	var ty := p.y + NR
	var def := r.def
	g.on = true; g.t = 0.0; g.x = hx; g.y = hy; g.z = hz; g.rest = false; g.spin = _rnd(8.0, 13.0); g.rx = 0.0; g.rz = 0.0; g.impact = false
	g.vx = (tx - hx) / t; g.vz = (tz - hz) / t; g.vy = (ty - hy + 0.5 * G * t * t) / t
	g.fuse = EnemyAI.dnum(def, "grenadeFuse", 2.1) * maxf(0.85, float(ai.tempo_now["tellMul"]))
	g.R = EnemyAI.dnum(def, "grenadeRadius", 3.4)
	g.dmg = 0.0 if r.rogue > 0.0 else EnemyAI.dnum(def, "grenadeDamage", 30.0) * r.dmgMul * float(ai.late_boom()["dmg"])
	g.rdmg = EnemyAI.dnum(def, "grenadeRobotDamage", 20.0) * ai.hpMul * (ai.rogueDmgMul if r.rogue > 0.0 else 1.0)
	g.src["x"] = r.x; g.src["z"] = r.z; g.src["type"] = r.type
	ai.play("shove", r, 0.7)


## Grenadier: a 40 mm grenade on a high arc from the launcher's muzzle at the player's feet; bursts on impact
func _launch_shell(r: EnemyRobot, p: EnemyAI.Target) -> void:
	var g := _free_nade()
	if g == null:
		return
	var def := r.def
	_muzzle(r)
	var mx := _wx; var my := _wy; var mz := _wz
	var dx := p.x - mx
	var dz := p.z - mz
	var d := EnemyAI.hypot(dx, dz)
	var t := EnemyAI.clampf2(0.6 + d * 0.032, 0.75, 1.35)
	var SL := 1.6 if r.sloppy else 1.0
	var tx := p.x + p.vx * t * 0.45 + _rnd(-0.7, 0.7) * SL
	var tz := p.z + p.vz * t * 0.45 + _rnd(-0.7, 0.7) * SL
	var ty := (ai.W.floor_at(tx, tz, p.y + 0.4) if ai.W != null else p.y) + NR
	g.on = true; g.t = 0.0; g.x = mx; g.y = my; g.z = mz; g.rest = false; g.spin = _rnd(14.0, 20.0); g.rx = 0.0; g.rz = 0.0
	g.vx = (tx - mx) / t; g.vz = (tz - mz) / t; g.vy = (ty - my + 0.5 * G * t * t) / t
	g.impact = true; g.lx = tx; g.ly = ty; g.lz = tz; g.fuse = t + 2.5; g.shellFuse = EnemyAI.dnum(def, "shellFuse", 0.45)
	g.R = EnemyAI.dnum(def, "shellRadius", 3.0)
	g.dmg = 0.0 if r.rogue > 0.0 else EnemyAI.dnum(def, "shellDamage", 26.0) * r.dmgMul * float(ai.late_boom()["dmg"])
	g.rdmg = EnemyAI.dnum(def, "shellRobotDamage", 14.0) * ai.hpMul * (ai.rogueDmgMul if r.rogue > 0.0 else 1.0)
	g.src["x"] = r.x; g.src["z"] = r.z; g.src["type"] = r.type
	r.kick = 1.0; shells += 1
	if EnemyEnv.boom_on():
		EnemyEnv.muzzle(mx, my, mz, 0.55)
	if EnemyEnv.fx_on():
		EnemyEnv.puff(mx, my, mz, 4, PAL["paper"], 0.1, 0.35, 1.6)
		EnemyEnv.puff(mx, my, mz, 2, PAL["ink"], 0.08, 0.3, 1.0)
	_sfx("gun", r.x, r.z, 0.7, 0.55)


func _bounce(g: Nade, nx: float, ny: float, nz: float) -> void:
	if g.impact and g.t > 0.06:
		g.t = g.fuse   # a launcher grenade bursts on impact
		return
	var e := 0.3
	var vn := g.vx * nx + g.vy * ny + g.vz * nz
	if vn >= 0.0:
		return
	g.vx -= (1.0 + e) * vn * nx; g.vy -= (1.0 + e) * vn * ny; g.vz -= (1.0 + e) * vn * nz
	var f := 0.45 if ny > 0.5 else 0.6
	g.vx *= f; g.vz *= f
	if ny < 0.5:
		g.vy *= f   # heavy can: it thuds and skids, not bowls
	g.spin *= 0.6
	if absf(vn) > 1.5:
		_sfx("step", g.x, g.z, minf(1.0, absf(vn) / 6.0), 1.7)


func _update_nades(dt: float, Pl: EnemyAI.Target) -> void:
	var W := ai.W
	for g in grenades:
		if not g.on:
			continue
		g.t += dt
		if g.impact:
			if Pl != null and Pl.alive and not g.rest and EnemyAI.hypot(g.x - Pl.x, g.z - Pl.z) < 0.5 and g.y > Pl.y - 0.1 and g.y < Pl.y + 1.8:
				g.t = g.fuse   # hits the player
			if g.rest and g.t < g.fuse - g.shellFuse:
				g.fuse = g.t + g.shellFuse
			if EnemyEnv.fx_on() and not g.rest and ai.rnd() < 0.6:
				EnemyEnv.puff(g.x, g.y, g.z, 1, PAL["paper"], 0.05, 0.16, 0.5)
		if g.t >= g.fuse:
			g.on = false; g.impact = false
			EnemyEnv.explode(g.x, maxf(0.3, g.y), g.z, g.R, g.dmg, g.rdmg, g.src)
			ai.hear(g.x, g.z, 25.0)
			continue
		if g.rest or W == null:
			continue
		g.vy -= G * dt; g.x += g.vx * dt; g.y += g.vy * dt; g.z += g.vz * dt
		var fl := W.floor_at(g.x, g.z, g.y + 0.3)
		if g.y < fl + NR:
			g.y = fl + NR
			_bounce(g, 0.0, 1.0, 0.0)
		var ids := W.query(g.x - NR, g.z - NR, g.x + NR, g.z + NR)
		for id in ids:
			var bx0: float = W.x0[id]; var bx1: float = W.x1[id]; var by0: float = W.y0[id]; var by1: float = W.y1[id]; var bz0: float = W.z0[id]; var bz1: float = W.z1[id]
			if g.x + NR <= bx0 or g.x - NR >= bx1 or g.z + NR <= bz0 or g.z - NR >= bz1 or g.y + NR <= by0 or g.y - NR >= by1:
				continue
			var px0 := g.x + NR - bx0; var px1 := bx1 - (g.x - NR); var pz0 := g.z + NR - bz0; var pz1 := bz1 - (g.z - NR); var py0 := g.y + NR - by0; var py1 := by1 - (g.y - NR)
			var m := minf(minf(minf(px0, px1), minf(pz0, pz1)), minf(py0, py1))
			if m == py1:
				g.y = by1 + NR; _bounce(g, 0.0, 1.0, 0.0)
			elif m == py0:
				g.y = by0 - NR; _bounce(g, 0.0, -1.0, 0.0)
			elif m == px0:
				g.x = bx0 - NR; _bounce(g, -1.0, 0.0, 0.0)
			elif m == px1:
				g.x = bx1 + NR; _bounce(g, 1.0, 0.0, 0.0)
			elif m == pz0:
				g.z = bz0 - NR; _bounce(g, 0.0, 0.0, -1.0)
			else:
				g.z = bz1 + NR; _bounce(g, 0.0, 0.0, 1.0)
		if g.y <= fl + NR + 0.01 and absf(g.vy) < 0.6 and EnemyAI.hypot(g.vx, g.vz) < 0.25:
			g.rest = true; g.vx = 0.0; g.vy = 0.0; g.vz = 0.0
		g.rx += g.spin * dt; g.rz += g.spin * 0.6 * dt


# ======================================================================= BLADE BOT
func _bk(n: String) -> Array:
	return ai.sock("BOT_BLADER_" + n)


func _sock_blader(v: Dictionary) -> void:
	var c := _bk("CORE")
	v["coreY"] = c[1]; v["coreZ"] = c[2]
	v["hub"] = _bk("HUB"); v["grip"] = _bk("GRIP"); v["light"] = _bk("LIGHT"); v["chain"] = _bk("CHAIN")


func _init_blader(r: EnemyRobot, _opts: Dictionary) -> void:
	r.weaponId = pick_odds(r.def.get("weaponOdds", {"katana": 1.0, "eaxe": 1.0}), ai.rnd())   # katana, Voltaxe or kusarigama
	r.reach = 1.32 if r.weaponId == "eaxe" else 1.5
	_kusari_init(r)
	r.hub = ai.rnd() * TAU; r.spinV = 3.0; r.bspin = 0.0; r.bspinV = 0.0; r.act = ""; r.hitT = 0.0; r.lean = 0.0; r.dashX = 0.0; r.dashZ = 1.0
	r.swishT = 0.0; r.starT = 0.0; r.skin = ai.blader_skin(ai.level if ai.level != 0 else 1)


func _on_damage_blader(r: EnemyRobot, dmg: float, _opts: Dictionary) -> float:
	return dmg * _stat(r, "dizzyMul", 1.35) if (r.state == "recover" and r.act == "dash") else dmg


func _no_stagger_blader(r: EnemyRobot) -> bool:
	return r.state == "windup" or r.state == "attack"


func _on_player_kill_blader(r: EnemyRobot) -> void:
	EnemyEnv.weapon_drops_melee(r, r.weaponId)


func _pose_blader(r: EnemyRobot, Pz: EnemyAI.Poser) -> void:
	var v: Dictionary = ai.VIS["blader"]
	var bob := sin(r.idleT * 2.6 + r.slot) * 0.03 - r.crouch * 0.08
	var s2 := "2" if r.skin == 1 else ""
	Pz.root().t(0.0, bob, 0.0).ry(r.bspin).rx(r.lean).rz(r.wob).emit("Body" + s2, 0)
	Pz.push().tv(v["light"]).emit("Light", 0).pop()
	if r.weaponId == "kusari":
		_pose_kusari(r, Pz, v, s2)
		return
	var wn := ("Axe" if r.weaponId == "eaxe" else "Katana") + s2
	Pz.tv(v["hub"]).ry(r.hub).emit("Hub" + s2, 0).tv(v["grip"]).rx(0.45).emit(wn, 0)


func _light_blader(r: EnemyRobot) -> int:
	if r.state == "windup" or r.state == "attack":
		return PAL["red"] if int(r.st * 16.0) % 2 != 0 else PAL["paper"]
	if r.state == "recover" and r.act == "dash":
		return PAL["amber"] if int(r.st * 6.0) % 2 != 0 else 0x7A6A4A
	return ai.light_default(r)


func _corpse_blader(v: Dictionary, add: Callable) -> void:
	var h: Array = v["hub"]
	add.call("BOT_BLADER_Body", Transform3D.IDENTITY)
	add.call("BOT_BLADER_Hub", _tr(h[0], h[1], h[2]))


func _face_blader(r: EnemyRobot, dt: float, Pt: EnemyAI.Target, dx: float, dz: float, _dist: float, hs: float, _fwd: float, mode: String) -> void:
	var dashing := r.state == "attack"
	if not dashing and r.state != "stagger" and r.state != "blinded":
		if Pt.alive and mode == "" and r.state != "idle" and r.seesPlayer:
			ai.turn_to(r, atan2(dx, dz), 5.0, dt)
		elif hs > 0.3:
			ai.turn_to(r, atan2(r.vx, r.vz), 5.0, dt)
	# body spin: whirls during the dash and the spin slash, settles back facing forward after
	if dashing and r.weaponId != "kusari":
		r.bspinV += (26.0 - r.bspinV) * minf(1.0, dt * 6.0)
	else:
		r.bspinV *= maxf(0.0, 1.0 - dt * 3.0)   # the kusarigama swings the chain, not the body
	r.bspin += r.bspinV * dt
	if r.bspinV < 2.0:
		r.bspin = EnemyAI.wrap_angle(r.bspin) * maxf(0.0, 1.0 - dt * 3.0)
	r.lean += ((0.22 if (dashing and r.act == "dash") else (-0.12 if r.state == "windup" else 0.0)) - r.lean) * minf(1.0, dt * 6.0)
	if r.state != "windup":
		r.crouch = maxf(0.0, r.crouch - dt * 3.0)
	if r.state != "recover" and r.state != "stagger":
		r.wob *= maxf(0.0, 1.0 - dt * 6.0)


func _blade_hit(r: EnemyRobot, ctx: EnemyAI.Ctx, dmg: float, dirx := NAN, dirz := NAN) -> bool:
	var p := ctx.player
	var dx := p.x - r.x
	var dz := p.z - r.z
	var d := EnemyAI.hypot(dx, dz)
	if d == 0.0:
		d = 0.01
	if d > r.reach + 0.35 or absf((p.y + 0.9) - (r.y + 0.84)) > 1.15:
		return false
	ctx.hurt.call(r, dmg)
	if p.robot == null:
		var kx := dirx * 0.6 + dx / d * 0.8 if not is_nan(dirx) else dx / d
		var kz := dirz * 0.6 + dz / d * 0.8 if not is_nan(dirz) else dz / d
		p.knockX += kx * 6.5; p.knockZ += kz * 6.5
		if r.weaponId == "eaxe":   # Voltaxe: shock on the player (damage over time)
			shock["left"] = _stat(r, "shockTime", 2.0); shock["dps"] = _stat(r, "shockDps", 4.0) * r.dmgMul
			shock["src"]["x"] = r.x; shock["src"]["z"] = r.z
			if float(shock["tick"]) <= 0.0:
				shock["tick"] = 0.4
	var hx := r.x + dx / d * minf(d, r.reach)
	var hz := r.z + dz / d * minf(d, r.reach)
	var hy := r.y + 0.9
	if EnemyEnv.boom_ready():
		EnemyEnv.sparks(hx, hy, hz, -dx / d, 0.3, -dz / d, 10, 0x8ED2FF if r.weaponId == "eaxe" else -1)
		if r.weaponId == "eaxe":
			EnemyEnv.zap(hx, hy, hz, 0.8)
		EnemyEnv.word("ZZAP!" if r.weaponId == "eaxe" else "KRAK!", p.x, p.y + 2.0, p.z, 1.1)
	_sfx("slash", r.x, r.z, 1.0)
	return true


func _think_blader(r: EnemyRobot, dt: float, ctx: EnemyAI.Ctx, zone: int, dx: float, dz: float, dist: float) -> void:
	var p := ctx.player
	var def := r.def
	var T := ai.tempo_now
	var lv := ai.off_level(r, p, zone)
	var top := _stat(r, "spinRev", 19.0) * TAU
	var wu := EnemyAI.dnum(def, "windup", 0.8) * float(T["tellMul"])
	var k: float
	r.hitT -= dt
	match r.state:
		"stalk":
			r.spinV += ((9.0 if r.seesPlayer else 3.0) - r.spinV) * minf(1.0, dt * 2.0)
			if not p.alive:
				return
			# seen: homes in fast; not seen: closes in on the flow field at patrol pace
			ai.toward_player(r, ctx, zone, dx, dz, dist, _stat(r, "stalkSpeed", 2.6) if r.seesPlayer else EnemyAI.dnum(def, "speed", 1.6))
			if r.seesPlayer and not lv and dist < _stat(r, "spinRange", 2.4) and (ai.take_token(r) or dist < 1.8):
				r.act = "spin"; ai.set_state(r, "windup"); _sfx("spinup", r.x, r.z, 0.6, 1.6)
			elif r.seesPlayer and not lv and not r.held and dist < EnemyAI.dnum(def, "range", 9.0) and dist > 3.2 and r.cool <= 0.0 and ai.take_token(r):
				r.act = "dash"; ai.set_state(r, "windup"); _sfx("spinup", r.x, r.z, 0.9, 1.0)
		"windup":
			var w := 0.32 * float(T["tellMul"]) if r.act == "spin" else wu
			k = minf(1.0, r.st / w)
			r.spinV += (top * (0.25 + 0.75 * k * k) - r.spinV) * minf(1.0, dt * 10.0)
			r.crouch = k; r.wob = sin(r.st * 60.0) * 0.05 * k
			ai.tell(r, k)
			if r.act == "dash":
				if dist < 3.0:
					ai.move(-dx, -dz, 1.5)   # backs off a touch while it winds up
			else:
				ai.move(dx, dz, 1.2)
			if r.st >= w:
				if r.act == "dash":
					var tx := p.x + p.vx * 0.22
					var tz := p.z + p.vz * 0.22
					var ddx := tx - r.x
					var ddz := tz - r.z
					var dl := EnemyAI.hypot(ddx, ddz)
					if dl == 0.0:
						dl = 1.0
					r.dashX = ddx / dl; r.dashZ = ddz / dl
					r.dashT = minf(EnemyAI.dnum(def, "dashTime", 1.1), (dl + 3.2) / EnemyAI.dnum(def, "chargeSpeed", 12.0))
					r.yaw = atan2(r.dashX, r.dashZ)
				ai.set_state(r, "attack"); r.hitT = 0.0; r.bump = 0.0
		"attack":
			r.spinV += (top - r.spinV) * minf(1.0, dt * 8.0)
			r.swishT -= dt
			if r.swishT <= 0.0:
				r.swishT = 0.11
				_sfx("swish", r.x, r.z, 0.55, 0.9 + ai.rnd() * 0.3)
			if r.act == "dash":
				ai.mv_x = r.dashX; ai.mv_z = r.dashZ; ai.mv_s = EnemyAI.dnum(def, "chargeSpeed", 12.0)
				if r.hitT <= 0.0 and _blade_hit(r, ctx, EnemyAI.dnum(def, "damage", 18.0) * r.dmgMul, r.dashX, r.dashZ):
					r.hitT = 0.45
				var past := (dx * r.dashX + dz * r.dashZ) < -2.5
				if r.st >= r.dashT or past or (r.st > 0.15 and r.bump > 0.1):
					ai.set_state(r, "recover")
					if r.bump > 0.1 and EnemyEnv.boom_ready():
						EnemyEnv.word("CLANG!", r.x, r.y + 1.4, r.z, 1.2)
			else:
				ai.move(dx, dz, 1.4)
				if r.hitT <= 0.0 and _blade_hit(r, ctx, EnemyAI.dnum(def, "spinDamage", 7.0) * r.dmgMul):
					r.hitT = 0.25
				if r.st >= 0.9:
					ai.set_state(r, "recover")
		"recover":
			if r.token:
				ai.release_token(r)
			var dz_ := EnemyAI.dnum(def, "recover", 1.4) if r.act == "dash" else 0.7
			r.spinV *= maxf(0.0, 1.0 - dt * 2.2)
			r.wob = sin(r.st * 9.0) * 0.2 * maxf(0.0, 1.0 - r.st / dz_)   # dizzy wobble
			if r.act == "dash":
				r.starT -= dt
				if r.starT <= 0.0 and EnemyEnv.fx_on():
					r.starT = 0.12
					var a := r.st * 9.0
					EnemyEnv.puff(r.x + cos(a) * 0.4, r.y + 1.15, r.z + sin(a) * 0.4, 1, PAL["amber"] if ai.rnd() < 0.5 else PAL["paper"], 0.05, 0.1, 0.4)
			if r.st >= dz_:
				ai.set_state(r, "stalk"); r.cool = (1.0 + ai.rnd() * 1.2) * float(T["coolMul"]); r.act = ""; r.wob = 0.0


func _tick_blader(r: EnemyRobot, dt: float) -> void:
	if r.state != "windup" and r.state != "attack" and r.state != "recover" and r.state != "stalk":
		r.spinV += (2.0 - r.spinV) * minf(1.0, dt * 2.0)
	r.hub += r.spinV * dt
	if r.hub > TAU * 64.0:
		r.hub -= TAU * 64.0


func _think_blader_any(r: EnemyRobot, dt: float, ctx: EnemyAI.Ctx, zone: int, dx: float, dz: float, dist: float) -> void:
	if r.weaponId == "kusari":
		_think_kusari(r, dt, ctx, zone, dx, dz, dist)
	else:
		_think_blader(r, dt, ctx, zone, dx, dz, dist)


func _tick_blader_any(r: EnemyRobot, dt: float, ctx: EnemyAI.Ctx) -> void:
	_tick_blader(r, dt)
	if r.weaponId == "kusari":
		_tick_kusari(r, dt, ctx)


# ---- the kusarigama (third Blade Bot weapon): the hub's clamp holds the weight, a chain runs to the sickle
func _kusari_init(r: EnemyRobot) -> void:
	r.km = "hang"; r.kR = 0.6; r.kang = 0.0; r.kangV = 0.0; r.kTick = 0.0; r.kTicks = 0; r.kHits = 0; r.kHit = false; r.kLen = 0.6; r.kFly = 0.0
	if not r.ks_has:
		r.ks_has = true
		r.kvx = 0.0; r.kvy = 0.0; r.kvz = 0.0; r.ktx = 0.0; r.kty = 0.0; r.ktz = 0.0
	r.ksx = r.x; r.ksy = r.y + 0.3; r.ksz = r.z; r.csx = r.x; r.csy = r.y + 0.84; r.csz = r.z


func _think_kusari(r: EnemyRobot, dt: float, ctx: EnemyAI.Ctx, zone: int, dx: float, dz: float, dist: float) -> void:
	var p := ctx.player
	var def := r.def
	var T := ai.tempo_now
	var lv := ai.off_level(r, p, zone)
	var R := _stat(r, "kusariRadius", 2.7)
	var tx := -dz / dist * r.sdir
	var tz := dx / dist * r.sdir
	match r.state:
		"stalk":
			r.spinV += ((5.0 if r.seesPlayer else 2.5) - r.spinV) * minf(1.0, dt * 2.0)
			if not p.alive:
				return
			ai.toward_player(r, ctx, zone, dx, dz, dist, _stat(r, "stalkSpeed", 2.6) if r.seesPlayer else EnemyAI.dnum(def, "speed", 1.6))
			if r.seesPlayer and not lv and dist < _stat(r, "kusariRange", 4.2) and r.cool <= 0.0 and (ai.take_token(r) or dist < 2.0):
				r.act = "whirl"; ai.set_state(r, "windup"); r.km = "whirl"; r.kang = atan2(-(r.ksz - r.z), r.ksx - r.x); r.kangV = 3.0
				_sfx("spinup", r.x, r.z, 0.8, 1.3)
		"windup":   # the chain pays out and spins up into a wide circle
			var w := 0.6 * float(T["tellMul"])
			r.kangV += (13.0 - r.kangV) * minf(1.0, dt * 4.0); r.kR += (R - r.kR) * minf(1.0, dt * 4.0)
			ai.tell(r, minf(1.0, r.st / w))
			if dist > R * 0.8:
				ai.move(dx, dz, 1.6)
			elif dist < 1.6:
				ai.move(-dx, -dz, 1.4)
			if r.st >= w:
				ai.set_state(r, "attack"); r.kTick = 0.1
		"attack":
			if r.act == "whirl":
				# circles around the player with the chain sweeping over him: a cut every kusariTick s while he is inside it
				var rad := EnemyAI.clampf2((dist - R * 0.65) / 1.5, -1.0, 1.0)
				ai.move(tx * 0.8 + dx / dist * rad, tz * 0.8 + dz / dist * rad, _stat(r, "stalkSpeed", 2.6))
				r.kTick -= dt
				if r.kTick <= 0.0 and dist <= R + 0.45 and dist > 0.5 and absf(p.y + 0.9 - r.ksy) < 1.4:
					r.kTick = _stat(r, "kusariTick", 0.4); r.kTicks += 1
					ctx.hurt.call(r, _stat(r, "kusariDamage", 5.0) * r.dmgMul)
					if EnemyEnv.boom_ready():
						EnemyEnv.sparks(p.x, p.y + 1.0, p.z, 0.0, 0.4, 0.0, 6)
					_sfx("slash", p.x, p.z, 0.5, 1.3)
				if r.st >= _stat(r, "kusariWhirl", 1.8):
					r.act = "tell"; r.st = 0.0; _sfx("spinup", r.x, r.z, 0.7, 2.0)
			elif r.act == "tell":   # the circle tightens, the slit flashes, it backs off to throwing range
				r.kangV += (17.0 - r.kangV) * minf(1.0, dt * 6.0); r.kR += (1.1 - r.kR) * minf(1.0, dt * 6.0)
				var tr := _stat(r, "kusariThrowRange", 4.5)
				if not r.seesPlayer:
					ai.move(dx, dz, _stat(r, "stalkSpeed", 2.6))   # backed out of sight: step back in to get the line again
				elif dist < tr:
					ai.move(-dx, -dz, _stat(r, "stalkSpeed", 2.6) * 1.6)
				var tt := _stat(r, "kusariTell", 0.45) * maxf(0.8, float(T["tellMul"]))
				ai.tell(r, minf(1.0, r.st / tt))
				if r.st >= tt and not r.seesPlayer and r.st >= tt + 1.0:
					r.km = "pull"; r.act = "pull"   # no clear line: reel in
				elif r.st >= tt and r.seesPlayer:
					# the sickle flies straight at where the player stands now (a touch of lead)
					var ax := p.x + p.vx * 0.12
					var ay := p.y + 1.0
					var az := p.z + p.vz * 0.12
					var ux := ax - r.ksx; var uy := ay - r.ksy; var uz := az - r.ksz
					var ul := EnemyAI.hypot3(ux, uy, uz)
					if ul == 0.0:
						ul = 1.0
					var sp := _stat(r, "kusariSpeed", 17.0)
					r.kvx = ux / ul * sp; r.kvy = uy / ul * sp; r.kvz = uz / ul * sp
					r.ktx = ax; r.kty = ay; r.ktz = az; r.kFly = ul + 1.5
					r.km = "throw"; r.act = "throw"; r.st = 0.0; r.kHit = false
					_sfx("slash", r.x, r.z, 1.0, 0.8)
			elif r.km == "hang":
				ai.set_state(r, "recover")   # thrown and reeled back in (tickKusari)
		"recover":
			if r.token:
				ai.release_token(r)
			r.spinV *= maxf(0.0, 1.0 - dt * 2.2)
			if r.st >= 0.6:
				var kc: Array = def.get("kusariCool", [1.6, 2.6])
				ai.set_state(r, "stalk"); r.cool = _rnd(kc[0], kc[1]) * float(T["coolMul"]); r.act = ""


func _tick_kusari(r: EnemyRobot, dt: float, ctx: EnemyAI.Ctx) -> void:
	var cx := r.x; var cy := r.y + 0.84; var cz := r.z
	if r.km == "throw" and r.state != "attack":
		r.km = "pull"   # staggered or blinded mid-throw: reel in
	if r.km == "whirl" and r.state != "windup" and r.state != "attack":
		r.km = "hang"
	if r.km == "whirl":
		r.kang += r.kangV * dt
		var tx := cx + cos(r.kang) * r.kR
		var ty := cy + 0.05 * sin(r.kang * 2.0)
		var tz := cz - sin(r.kang) * r.kR
		var f := minf(1.0, dt * 18.0)
		r.ksx += (tx - r.ksx) * f; r.ksy += (ty - r.ksy) * f; r.ksz += (tz - r.ksz) * f
		r.hub = r.kang - r.yaw - r.bspin   # the weight points at the sickle
		r.swishT -= dt
		if r.swishT <= 0.0:
			r.swishT = PI / maxf(4.0, r.kangV)
			_sfx("swish", r.x, r.z, 0.5, 0.7 + ai.rnd() * 0.2)
	elif r.km == "throw":
		var ox := r.ksx; var oy := r.ksy; var oz := r.ksz
		var sp := EnemyAI.hypot3(r.kvx, r.kvy, r.kvz)
		if sp == 0.0:
			sp = 1.0
		r.ksx += r.kvx * dt; r.ksy += r.kvy * dt; r.ksz += r.kvz * dt; r.kFly -= sp * dt
		var p := ctx.player
		if not r.kHit and p != null and p.alive and EnemyEnv.seg_hits_capsule(ox, oy, oz, r.ksx, r.ksy, r.ksz, p.x, p.y + 0.35, p.y + 1.35, p.z, 0.35, 0.3):
			r.kHit = true; r.kHits += 1
			ctx.hurt.call(r, _stat(r, "kusariThrow", 16.0) * r.dmgMul)
			if p.robot == null:   # the chain tugs him in
				var hx := r.x - p.x
				var hz := r.z - p.z
				var hl := EnemyAI.hypot(hx, hz)
				if hl == 0.0:
					hl = 1.0
				p.knockX += hx / hl * 3.0; p.knockZ += hz / hl * 3.0
			if EnemyEnv.boom_ready():
				EnemyEnv.sparks(r.ksx, r.ksy, r.ksz, -r.kvx / sp, 0.3, -r.kvz / sp, 10)
				EnemyEnv.word("SHNK!", p.x, p.y + 2.0, p.z, 1.1)
			_sfx("slash", p.x, p.z, 1.0, 1.1)
			r.km = "pull"
		var W := ai.W
		var wall: bool = W != null and W.ray(ox, oy, oz, r.kvx / sp, r.kvy / sp, r.kvz / sp, sp * dt + 0.05)
		var floor_y := W.floor_at(r.ksx, r.ksz, r.ksy + 0.3) if W != null else 0.0
		if r.km == "throw" and (wall or r.ksy < floor_y + 0.05):
			if EnemyEnv.boom_ready():
				EnemyEnv.sparks(r.ksx, r.ksy, r.ksz, 0.0, 0.5, 0.0, 6)
			_sfx("clank", r.ksx, r.ksz, 0.8)
			r.km = "pull"
		if r.kFly <= 0.0 or EnemyAI.hypot(r.ksx - cx, r.ksz - cz) > _stat(r, "kusariReach", 7.5):
			r.km = "pull"
		r.hub = atan2(-(r.ksz - cz), r.ksx - cx) - r.yaw - r.bspin
	elif r.km == "pull":
		var bx := r.csx - r.ksx
		var by := r.csy - 0.5 - r.ksy
		var bz := r.csz - r.ksz
		var bl := EnemyAI.hypot3(bx, by, bz)
		var step := 14.0 * dt
		if bl <= maxf(step, 0.3):
			r.km = "hang"
		else:
			r.ksx += bx / bl * step; r.ksy += by / bl * step; r.ksz += bz / bl * step
		r.hub = atan2(-(r.ksz - cz), r.ksx - cx) - r.yaw - r.bspin
	else:
		# hang: the sickle dangles half a metre under the weight and swings a little
		var sw := sin(r.idleT * 2.3 + r.slot) * 0.12
		var g := minf(1.0, dt * 7.0)
		var hx2 := r.csx + sw * cos(r.yaw)
		var hy2 := r.csy - 0.55
		var hz2 := r.csz - sw * sin(r.yaw)
		r.ksx += (hx2 - r.ksx) * g; r.ksy += (hy2 - r.ksy) * g; r.ksz += (hz2 - r.ksz) * g
		r.kangV *= maxf(0.0, 1.0 - dt * 3.0); r.kR += (0.6 - r.kR) * minf(1.0, dt * 3.0)
	r.kLen = EnemyAI.hypot3(r.ksx - r.csx, r.ksy - r.csy, r.ksz - r.csz)


var _kp: Array[Vector3] = []

## pose: the hub and the weight in the clamp (level), then the chain and the sickle in world space
func _pose_kusari(r: EnemyRobot, Pz: EnemyAI.Poser, v: Dictionary, s2: String) -> void:
	if _kp.is_empty():
		_kp.resize(KCHAIN + 1)
	Pz.tv(v["hub"]).ry(r.hub).emit("Hub" + s2, 0).tv(v["grip"]).emit("Fundo", 0).tv(v["chain"])
	var cs := Pz.pos()
	r.csx = cs.x; r.csy = cs.y; r.csz = cs.z
	var ax := r.csx; var ay := r.csy; var az := r.csz
	var Lx := r.ksx - ax; var Ly := r.ksy - ay; var Lz := r.ksz - az
	var L := EnemyAI.hypot3(Lx, Ly, Lz)
	if L == 0.0:
		L = 0.001
	var n := maxi(2, mini(KCHAIN, ceili(L / 0.2)))
	# a bend: the whirling chain trails its sweep, a thrown one ripples, a hanging one barely curves
	var hl := EnemyAI.hypot(Lx, Lz)
	if hl == 0.0:
		hl = 0.001
	var px := -Lz / hl
	var pz := Lx / hl
	var bend := -0.16 * L if r.km == "whirl" else (0.1 * L * sin(r.st * 22.0) if r.km == "throw" else 0.03)
	var sag := 0.0 if r.km == "hang" else (0.05 if r.km == "whirl" else 0.1)
	for i in n + 1:
		var t := float(i) / n
		var sn := sin(t * PI)
		_kp[i] = Vector3(ax + Lx * t + px * bend * sn, ay + Ly * t - sag * sn * L, az + Lz * t + pz * bend * sn)
	var kz: Vector3
	for i in KCHAIN:
		if i >= n:
			continue
		kz = _kp[i + 1] - _kp[i]
		var sl := kz.length()
		if sl == 0.0:
			sl = 0.001
		kz /= sl
		var q := _from_unit_vectors(Vector3(0, 0, 1), kz)
		Pz.mat(Transform3D(Basis(q) * Basis.from_scale(Vector3(1.0, 1.0, sl / 0.2)), _kp[i])).emit("Chain", i)
	# the sickle: its handle runs on along the chain, the blade lies flat and leads the swing
	kz = (_kp[n] - _kp[n - 1]).normalized()
	var kx: Vector3
	if r.km == "whirl":
		kx = Vector3(-sin(r.kang), 0.0, -cos(r.kang))
	else:
		kx = Vector3.UP.cross(kz)
	kx += kz * (-kx.dot(kz))
	if kx.length_squared() < 1e-6:
		kx = Vector3(1, 0, 0)
	kx = kx.normalized()
	var ky := kz.cross(kx)
	Pz.mat(Transform3D(Basis(kx, ky, kz), Vector3(r.ksx, r.ksy, r.ksz))).emit("Kusari" + s2, 0)


## THREE.Quaternion.setFromUnitVectors
static func _from_unit_vectors(a: Vector3, b: Vector3) -> Quaternion:
	var rr := a.dot(b) + 1.0
	var q: Quaternion
	if rr < 0.000001:
		rr = 0.0
		if absf(a.x) > absf(a.z):
			q = Quaternion(-a.y, a.x, 0.0, rr)
		else:
			q = Quaternion(0.0, -a.z, a.y, rr)
	else:
		q = Quaternion(a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x, rr)
	return q.normalized()


# ======================================================================= HAWK (levels 20+)
func _hk(n: String) -> Array:
	return ai.sock("BOT_HAWK_" + n)


func _sock_hawk(v: Dictionary) -> void:
	var c := _hk("CORE")
	v["coreY"] = c[1]; v["coreZ"] = c[2]
	v["fans"] = [_hk("FAN0"), _hk("FAN1")]; v["pivot"] = _hk("GUNPIVOT"); v["muzzle"] = _hk("GUN"); v["light"] = _hk("LIGHT")


func _init_hawk(r: EnemyRobot, _opts: Dictionary) -> void:
	var o: Dictionary = r.def.get("rounds", {"bullet": 1.0})
	var x := ai.rnd()
	var acc := 0.0
	r.round = "bullet"
	for k: String in o:
		acc += float(o[k])
		if x < acc:
			r.round = k
			break
	r.has_tint = true
	var rc: Dictionary = r.def.get("roundColors", {})
	r.tintHex = _hexrgb(rc.get(r.round, "#E6ECF5")); r.tint = InkLook.rgb(r.tintHex)
	r.fanT = 0.0; r.dodge = 0.0; r.dodgeT = 0.0; r.hit0 = r.hp


func _pose_hawk(r: EnemyRobot, Pz: EnemyAI.Poser) -> void:
	var v: Dictionary = ai.VIS["hawk"]
	var c: float = v["centre"]
	Pz.root().t(0.0, c, 0.0).rx(r.bankX).rz(r.bankZ + r.wob).t(0.0, -c, 0.0).emit("Body", 0)
	var fans: Array = v["fans"]
	for i in 2:
		Pz.push().tv(fans[i]).rx(r.fanT).rz((-1.0 if i != 0 else 1.0) * r.bankZ * 0.8).emit("Fan", i).ry((1.0 if i != 0 else -1.0) * r.spin * 1.6).emit("Rotor", i).pop()
	Pz.push().tv(v["pivot"]).rx(-r.aim).t(0.0, 0.0, -r.kick * 0.03).emit("Gun", 0).pop()
	Pz.tv(v["light"]).emit("Light", 0)


func _light_hawk(r: EnemyRobot) -> int:
	if r.state == "windup" and int(r.st * 14.0) % 2 == 0:
		return PAL["red"]
	if r.alert > 0.0:
		return PAL["red"] if sin(r.alert * 40.0) > 0.0 else r.tintHex
	return 0x4A5A66 if r.state == "idle" else r.tintHex


func _corpse_hawk(v: Dictionary, add: Callable) -> void:
	var pv: Array = v["pivot"]
	add.call("BOT_HAWK_Body", Transform3D.IDENTITY)
	for f: Array in v["fans"]:
		add.call("BOT_HAWK_Fan", _tr(f[0], f[1], f[2]))
	add.call("BOT_HAWK_Gun", _tr(pv[0], pv[1], pv[2]))


func _think_hawk(r: EnemyRobot, dt: float, ctx: EnemyAI.Ctx, zone: int, dx: float, dz: float, dist: float) -> void:
	var p := ctx.player
	var def := r.def
	var v: Dictionary = ai.VIS["hawk"]
	var T := ai.tempo_now
	var speed := EnemyAI.dnum(def, "speed", 5.4)
	var wu := EnemyAI.dnum(def, "windup", 0.4) * float(T["tellMul"])
	var kd: Array = def.get("keepDistance", [9.0, 17.0])
	var mid: float = (kd[0] + kd[1]) / 2.0
	# hit: a quick dodge to the side (a second at most every 2.5 s)
	r.dodgeT -= dt; r.dodge = maxf(0.0, r.dodge - dt)
	if r.hp < r.hit0 - 0.01:
		if r.dodgeT <= 0.0:
			r.dodge = 0.55; r.dodgeT = 2.5; r.sdir = -r.sdir
	r.hit0 = r.hp
	var boost := 1.8 if r.dodge > 0.0 else 1.0
	# orbit: tangential strafe + radial correction toward the middle of the band
	var rad := EnemyAI.clampf2((dist - mid) / 4.0, -1.0, 1.0)
	var tx := -dz / dist * r.sdir
	var tz := dx / dist * r.sdir
	var ox := tx * 0.85 + dx / dist * rad
	var oz := tz * 0.85 + dz / dist * rad
	r.thinkT -= dt
	if r.thinkT <= 0.0 or r.bump > 0.25:
		r.thinkT = 1.4 + ai.rnd() * 2.0
		if r.bump > 0.25 or ai.rnd() < 0.6:
			r.sdir = -r.sdir
		r.bump = 0.0
	if p.alive:
		ai.turn_to(r, atan2(dx, dz), 6.0, dt)
	match r.state:
		"keep":
			r.aim += (-0.25 - r.aim) * minf(1.0, dt * 4.0)
			if not p.alive:
				return
			if not r.seesPlayer and r.lost > 1.5:
				ai.toward_player(r, ctx, zone, dx, dz, dist, speed)
			else:
				ai.move(ox, oz, speed * boost)
			if ai.can_fire(r, ctx, dist):
				ai.set_state(r, "windup"); ai.play("rotor", r, 0.7)
		"windup":
			ai.move(ox, oz, speed * 0.5 * boost)
			r.aim += (ai.aim_pitch(r, v, p) - r.aim) * minf(1.0, dt * 9.0)
			ai.tell(r, r.st / wu)
			if r.st >= wu:
				ai.set_state(r, "attack"); r.shots = 0; r.shotT = 0.0
		"attack":
			ai.move(ox, oz, speed * boost)
			r.aim += (ai.aim_pitch(r, v, p) - r.aim) * minf(1.0, dt * 10.0)
			r.shotT -= dt
			var bolts := EnemyAI.dnum(def, "bolts", 3.0)
			var n := maxf(1.0, bolts - 1.0) if r.round == "boom" else bolts
			if r.shots < n and r.shotT <= 0.0:
				ai.muzzle_world(r, v, 0.0)
				fire_round(r, ai._mzx, ai._mzy, ai._mzz, p, EnemyAI.dnum(def, "boltSpeed", 30.0), EnemyAI.dnum(def, "damage", 5.0) * r.dmgMul, 0.2, 0.05 if r.shots != 0 else 0.02, r.round)
				r.shots += 1; r.shotT = 0.13
			if r.shots >= n and r.shotT <= -0.05:
				ai.set_state(r, "recover")
		"recover":
			if r.token:
				ai.release_token(r)
			ai.move(ox, oz, speed * 0.8 * boost)
			r.aim += (-0.25 - r.aim) * minf(1.0, dt * 3.0)
			if r.st >= EnemyAI.dnum(def, "recover", 0.75):
				ai.set_state(r, "keep")
				r.cool = (1.2 + ai.rnd() * 1.5) * float(T["coolMul"]) * (float(ai.late_boom()["cool"]) if r.round == "boom" else 1.0)


func _tick_hawk(r: EnemyRobot, dt: float, _ctx: EnemyAI.Ctx) -> void:
	# the fans vector with the flight: tipped forward when it flies forward, back when it brakes
	var fwd := r.vx * sin(r.yaw) + r.vz * cos(r.yaw)
	r.fanT += (EnemyAI.clampf2(fwd * 0.09, -0.45, 0.45) - r.fanT) * minf(1.0, dt * 6.0)
	r.kick = maxf(0.0, r.kick - dt * 6.0)


# ======================================================================= runtime: grenades, smears, shock
# smear arc: an annulus sector trailing the blade (local +X = the blade, the trail sweeps toward +Z behind it),
# alpha fading along the arc, a thin ink line at the outer edge (comic speed arc)
static func _smear_geometry() -> ArrayMesh:
	var SEG := 36
	var ARC := 5.4
	var rows := [[0.34, 0.0], [0.46, 0.5], [0.72, 0.62], [0.9, 0.9], [0.955, 0.95], [0.975, 1.0], [1.035, 1.0]]
	var ink := [0.0, 0.0, 0.0, 0.0, 0.0, 1.0, 1.0]
	var pos := PackedVector3Array()
	var uv := PackedVector2Array()
	var idx := PackedInt32Array()
	for i in SEG + 1:
		var th := float(i) / SEG * ARC
		var f := 0.18 + 0.82 * pow(1.0 - float(i) / SEG, 1.3)
		for j in rows.size():
			pos.append(Vector3(cos(th) * float(rows[j][0]), 0.0, sin(th) * float(rows[j][0])))
			uv.append(Vector2(float(rows[j][1]) * f, ink[j]))
	var Wd := rows.size()
	for i in SEG:
		for j in Wd - 1:
			var a := i * Wd + j
			var b := a + Wd
			idx.append_array(PackedInt32Array([a, b, a + 1, a + 1, b, b + 1]))
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = pos; arr[Mesh.ARRAY_TEX_UV] = uv; arr[Mesh.ARRAY_INDEX] = idx
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	return m


## THREE.RingGeometry(inner, 1, 40) rotated flat (facing +Y)
static func ring_mesh(inner: float, segs := 40) -> ArrayMesh:
	var pos := PackedVector3Array()
	var idx := PackedInt32Array()
	for j in 2:
		var rad := inner if j == 0 else 1.0
		for i in segs + 1:
			var a := float(i) / segs * TAU
			pos.append(Vector3(rad * cos(a), 0.0, -rad * sin(a)))   # (x, y, 0) rotated -90 deg about X -> (x, 0, -y)
	for i in segs:
		var a := i
		var b := i + segs + 1
		idx.append_array(PackedInt32Array([a, b, a + 1, b, b + 1, a + 1]))
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = pos; arr[Mesh.ARRAY_INDEX] = idx
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	return m


static func make_mm(mesh: Mesh, mat: Material, cap: int, colors: bool, parent: Node, nm: String, prio := 0) -> MultiMeshInstance3D:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = colors
	mm.mesh = mesh
	mm.instance_count = cap
	mm.visible_instance_count = 0
	mm.custom_aabb = AABB(Vector3(-4096, -512, -4096), Vector3(8192, 1024, 8192))
	var mi := MultiMeshInstance3D.new()
	mi.name = nm
	mi.multimesh = mm
	mi.material_override = mat
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.top_level = true
	mi.sorting_offset = float(prio)
	mi.visible = false
	parent.add_child(mi)
	return mi


static func flat_mat(color: int, alpha: float, cull_back: bool) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/enemies/flat.gdshader")
	m.set_shader_parameter("u_color", InkLook.rgb(color))
	m.set_shader_parameter("u_alpha", alpha)
	m.set_shader_parameter("u_cull_back", cull_back)
	m.render_priority = 2
	InkLook._register(m, "toon", "world")
	return m


func init_runtime() -> void:
	var sm := ShaderMaterial.new()
	sm.shader = load("res://shaders/enemies/smear.gdshader")
	sm.render_priority = 3
	InkLook._register(sm, "toon", "world")
	sm.set_meta("ink_no_fog", true)
	_smear = make_mm(_smear_geometry(), sm, SMEAR_CAP, true, ai, "bladeSmear", 3)
	_smear_mm = _smear.multimesh
	# grenades: the Soldier's grenade model in the robot material (u_fx.x blinks the fuse), red reach rings
	_nade_mesh = ai.asset_mesh("BOT_SOLDIER_Nade")
	_nade_rids.resize(nadeCap); _nade_shown.resize(nadeCap); nade_xf.resize(nadeCap)
	_ring = make_mm(ring_mesh(0.92), flat_mat(PAL["red"], 0.6, true), nadeCap, false, ai, "enemyNadeRings", 2)
	_ring_mm = _ring.multimesh
	for i in nadeCap:
		grenades.append(Nade.new())


func free_runtime() -> void:
	for i in _nade_rids.size():
		if _nade_rids[i].is_valid():
			RenderingServer.free_rid(_nade_rids[i])
			_nade_rids[i] = RID()


func sync_runtime() -> void:
	if _smear_mm == null:
		return
	_t += 1.0 / 60.0
	var n := 0
	var T: EnemyAI.TypeRec = ai.types.get("blader")
	if T != null:
		for i in range(0, T.hi + 1):
			var r := T.slots[i]
			if not r.on or n >= SMEAR_CAP:
				continue
			var kus := r.weaponId == "kusari"
			var k: float
			if kus:
				k = EnemyAI.clampf2((r.kangV - 6.0) / 8.0, 0.0, 1.0) * EnemyAI.clampf2((r.kR - 0.8) / 1.2, 0.0, 1.0) if r.km == "whirl" else 0.0
			else:
				k = EnemyAI.clampf2((r.spinV - 30.0) / 70.0, 0.0, 1.0)
			if k <= 0.02:
				continue
			var v: Dictionary = ai.VIS["blader"]
			var hub: Array = v["hub"]
			var bob := sin(r.idleT * 2.6 + r.slot) * 0.03 - r.crouch * 0.08
			var yaw := r.yaw + r.bspin
			var sy := sin(yaw); var cy := cos(yaw)
			var pos := Vector3(r.x + hub[0] * cy + hub[2] * sy, r.y + bob + hub[1] + 0.02, r.z - hub[0] * sy + hub[2] * cy)
			var q: Quaternion
			var sc: Vector3
			if kus:   # the whirling chain's sweep
				pos = Vector3(r.x, r.ksy, r.z); q = Quaternion(Vector3.UP, r.kang); sc = Vector3(r.kR + 0.25, 1.0, r.kR + 0.25)
			else:
				q = Quaternion(Vector3.UP, yaw + r.hub); sc = Vector3(r.reach + 0.04, 1.0, r.reach + 0.04)
			_smear_mm.set_instance_transform(n, Transform3D(Basis(q) * Basis.from_scale(sc), pos))
			var c: Vector3 = InkLook.rgb(SMEAR_COL.get(r.weaponId, SMEAR_COL["katana"]))
			_smear_mm.set_instance_color(n, Color(c.x, c.y, c.z, 0.92 * k))
			n += 1
	smear_count = n
	_smear_mm.visible_instance_count = n; _smear.visible = n > 0
	# grenades + rings (the ring shows the blast reach in the last 1.2 s, blinking faster near the end)
	var rn := 0
	var drawn: bool = ai.draw and ai._scenario.is_valid()
	for i in grenades.size():
		var g := grenades[i]
		if not g.on:
			if _nade_shown[i] != 0:
				_nade_shown[i] = 0
				RenderingServer.instance_set_visible(_nade_rids[i], false)
			continue
		var left := g.fuse - g.t
		var blink := 1.0 if sin(_t * (40.0 if left < 0.6 else (22.0 if left < 1.2 else 9.0))) > 0.3 else 0.0
		var b: Basis
		if g.rest:
			b = Basis(Vector3.RIGHT, PI / 2.0) * Basis(Vector3.UP, g.rx)
		else:
			b = Basis(Vector3.RIGHT, g.rx) * Basis(Vector3.BACK, g.rz)
		var gs := 0.95 if g.impact else 1.15
		var m := Transform3D(b * Basis.from_scale(Vector3(gs, gs, gs)), Vector3(g.x, g.y, g.z))
		nade_xf[i] = m
		if drawn:
			var rid := _nade_rids[i]
			if not rid.is_valid():
				rid = RenderingServer.instance_create2(_nade_mesh.get_rid(), ai._scenario)
				RenderingServer.instance_geometry_set_material_override(rid, ai.mat.get_rid())
				RenderingServer.instance_set_ignore_culling(rid, true)
				RenderingServer.instance_geometry_set_cast_shadows_setting(rid, RenderingServer.SHADOW_CASTING_SETTING_OFF)
				_nade_rids[i] = rid
			RenderingServer.instance_set_transform(rid, m)
			RenderingServer.instance_geometry_set_shader_parameter(rid, &"u_fx", Vector4(0.0 if g.impact else blink, 0.0, 0.0, 0.0))
			if _nade_shown[i] == 0:
				_nade_shown[i] = 1
				RenderingServer.instance_set_visible(rid, true)
		if g.impact and not g.rest:   # launcher grenade in flight: the ring waits where it will land
			if sin(_t * 26.0) > -0.3:
				_ring_mm.set_instance_transform(rn, Transform3D(Basis.from_scale(Vector3(g.R, 1.0, g.R)), Vector3(g.lx, g.ly - NR + 0.03, g.lz)))
				rn += 1
		elif left < 1.2 and sin(_t * (40.0 if left < 0.5 else 22.0)) > -0.2:
			_ring_mm.set_instance_transform(rn, Transform3D(Basis.from_scale(Vector3(g.R, 1.0, g.R)), Vector3(g.x, maxf(0.02, g.y - NR + 0.02), g.z)))
			rn += 1
		if EnemyEnv.fx_on() and ai.rnd() < 0.2:
			EnemyEnv.puff(g.x, g.y + 0.08, g.z, 1, PAL["paper"], 0.04, 0.12, 0.4)
	_ring_mm.visible_instance_count = rn; _ring.visible = rn > 0


# the Voltaxe's shock on the player: a hit every 0.4 s while it lasts
func _update_shock(dt: float, ctx: EnemyAI.Ctx) -> void:
	if float(shock["left"]) <= 0.0:
		return
	var p := ctx.player
	if p == null or not p.alive or p.robot != null:
		shock["left"] = 0.0
		return
	shock["left"] = float(shock["left"]) - dt; shock["tick"] = float(shock["tick"]) - dt
	if float(shock["tick"]) <= 0.0:
		shock["tick"] = 0.4
		ctx.hurt.call(shock["src"], float(shock["dps"]) * 0.4)
		if EnemyEnv.boom_ready():
			EnemyEnv.zap(p.x + _rnd(-0.3, 0.3), p.y + 0.7, p.z + _rnd(-0.3, 0.3), 0.5)
		_sfx("boltHit", p.x, p.z, 0.4, 1.6)


func _update_acid(dt: float, ctx: EnemyAI.Ctx) -> void:
	if float(acid["left"]) <= 0.0:
		return
	var p := ctx.player
	if p == null or not p.alive or p.robot != null:
		acid["left"] = 0.0
		return
	acid["left"] = float(acid["left"]) - dt; acid["tick"] = float(acid["tick"]) - dt
	if float(acid["tick"]) <= 0.0:
		acid["tick"] = 0.5
		ctx.hurt.call(acid["src"], float(acid["dps"]) * 0.5)
		if EnemyEnv.fx_on():
			EnemyEnv.puff(p.x + _rnd(-0.3, 0.3), p.y + 0.6 + _rnd(0.0, 0.6), p.z + _rnd(-0.3, 0.3), 3, 0x6BE03A, 0.08, 0.3, 1.2)
		_sfx("hit", p.x, p.z, 0.3, 0.7)


func clear_runtime() -> void:
	for g in grenades:
		g.on = false; g.impact = false
	shock["left"] = 0.0; shock["tick"] = 0.0; acid["left"] = 0.0; acid["tick"] = 0.0


func update_runtime(dt: float, ctx: EnemyAI.Ctx) -> void:
	_update_nades(dt, ctx.player)
	_update_shock(dt, ctx)
	_update_acid(dt, ctx)


func stats() -> Dictionary:
	var out := {"nades": live_nades(), "shock": snappedf(float(shock["left"]), 0.01), "acid": snappedf(float(acid["left"]), 0.01), "smears": smear_count,
		"soldiers": [], "bladers": [], "mechs": [], "grenadiers": [], "hawks": [], "rocketeers": [], "shells": shells, "rockets": rockets}
	for r in ai.robots:
		if not r.on:
			continue
		match r.type:
			"soldier":
				out["soldiers"].append({"slot": r.slot, "state": r.state, "act": r.act, "hp": r.hp, "shield": r.shield, "nades": r.nades, "armour": r.armour, "torso": r.torso, "helm": r.helm})
			"blader":
				out["bladers"].append({"slot": r.slot, "state": r.state, "act": r.act, "weapon": r.weaponId, "spinRev": r.spinV / TAU, "km": r.km, "chain": r.kLen, "kTicks": r.kTicks, "kHits": r.kHits})
			"rocketeer":
				out["rocketeers"].append({"slot": r.slot, "state": r.state, "act": r.act, "launcher": r.launcher, "hp": r.hp, "shield": r.shield, "shoulder": r.shoulder, "variant": r.trVariant})
			"mech", "grenadier":
				out[r.type + "s"].append({"slot": r.slot, "state": r.state, "act": r.act, "hp": r.hp, "shield": r.shield, "nades": r.nades, "variant": r.trVariant})
			"hawk":
				out["hawks"].append({"slot": r.slot, "state": r.state, "round": r.round, "tint": r.tintHex, "hp": r.hp, "y": r.y})
	return out
