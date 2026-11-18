class_name EnemyJets
extends RefCounted
## Port of Inkbolt src/game/jets.js (IB.Jets, IB.EnemyRockets): the Jet Trooper (levels 35+; rigid parts on springs,
## hover figure-8, boost dashes, the locked-on 6-rocket volley) and the pooled enemy rockets it shares with the
## Rocket Soldier (troops.js 'rocketeer'). Registers VIS.jet / BEH.jet into EnemyAI and rides its update / sync /
## clear, as jets.js wraps the AI runtime. Test hooks: er_stats(), stats().

const W8 := 1.45
const BOB_AIR := 0.24
const BOB_LOW := 0.04
const LAT_AIR := 0.24
const LAT_LOW := 0.05
const PITCH_K := 70.0
const PITCH_C := 10.0
const LEG_K := 28.0
const LEG_C := 3.6
const ARM_K := 36.0
const ARM_C := 5.0
const MAX_PITCH := 0.5
const MAX_ROLL := 0.55
const MAX_ACC := 25.0
const ROCKET_CAP := 48
const LOCK_CAP := 10
const PLAYER_R := 0.35
const PLAYER_H := 1.7
const ORDER: Array[int] = [0, 3, 1, 4, 2, 5]
const FLAME_COL: Array[int] = [0xFFE6A0, 0xFFB64A, 0xFFF4D8]

class Rocket:
	extends RefCounted
	var on := false
	var x := 0.0; var y := 0.0; var z := 0.0; var vx := 0.0; var vy := 0.0; var vz := 0.0
	var sp := 0.0; var sp1 := 0.0; var t := 0.0; var life := 4.0
	var tx := 0.0; var ty := 0.0; var tz := 0.0
	var turn := 0.0; var homeT := 0.0
	var track := false
	var dmg := 0.0; var rdmg := 0.0; var R := 2.0
	var elem := ""
	var color := 0xFFB21E
	var sc := 1.0
	var dot: Variant = null
	var vs := 0
	var puff := 0.0
	var src := {"x": 0.0, "z": 0.0, "type": "jet", "proj": true}

var ai: EnemyAI
var PAL: Dictionary
var rockets: Array[Rocket] = []
var fired := 0
var bursts := 0
var hits := 0
var locks := 0.0
var _player: EnemyAI.Target
var _t := 0.0
var _mzx := 0.0; var _mzy := 0.0; var _mzz := 0.0
var _rocket_mesh: Mesh
var _rocket_mat: ShaderMaterial
var _rocket_rids: Array[RID] = []
var _rocket_shown := PackedByteArray()
var _glow: MultiMeshInstance3D
var _ring: MultiMeshInstance3D
var _beam: MultiMeshInstance3D
var rocket_xf: Array[Transform3D] = []


func _init(owner_ai: EnemyAI) -> void:
	ai = owner_ai
	PAL = InkLook.PAL
	for i in ROCKET_CAP:
		rockets.append(Rocket.new())
	ai.VIS["jet"] = {
		"radius": 0.4, "y0": 0.05, "y1": 1.98, "coreR": 0.1, "shadow": 0.6, "eye": 1.75, "home": "keep", "flying": true, "centre": 0.0, "minFly": 0.0, "climb": 2.4,
		"parts": [
			["Hips", 1, "BOT_JET_Hips", {"tint": true}], ["Thigh", 2, "BOT_JET_Thigh", {"tint": true}],
			["Shin", 2, "BOT_JET_Shin", {"tint": true}], ["Torso", 1, "BOT_JET_Torso", {"tint": true}],
			["Head", 1, "BOT_JET_Head", {"tint": true}], ["ArmR", 1, "BOT_JET_ArmR", {"tint": true}],
			["ArmL", 1, "BOT_JET_ArmL", {"tint": true}], ["PodArm", 2, "BOT_JET_PodArm", {"tint": true}],
			["Pod", 2, "BOT_JET_Pod", {"tint": true}], ["Lid", 2, "BOT_JET_Lid", {"tint": true}],
			["Light", 1, "BOT_JET_Light", {"light": true, "lightColor": _slit_color}],
			["Seam", 1, "BOT_JET_Seam", {"light": true, "lightColor": _seam_color}],
			["Flame", 2, "BOT_JET_Flame", {"light": true, "lightColor": _flame_color}]],
		"sockets": _sock_jet, "init": _init_jet, "onDamage": _on_damage_jet, "noStagger": _no_stagger_jet, "bob": _bob_jet,
		"deathSpin": _death_spin_jet, "pose": _pose_jet, "lightColor": _slit_color, "corpse": _corpse_jet}
	ai.BEH["jet"] = {"think": _think_jet, "tick": _tick_jet}


func _rnd(a: float, b: float) -> float:
	return a + ai.rnd() * (b - a)


static func _stat(r: EnemyRobot, k: String, f: float) -> float:
	var val: Variant = r.def.get(k)
	return f if val == null else float(val)


func _sfx(name: String, x: float, z: float, gain := 1.0, pitch := 1.0) -> void:
	EnemyEnv.play(name, x, z, gain, pitch)


func _late_dmg() -> float:
	return ai.late_boom()["dmg"]


# ======================================================================= JET TROOPER
func _jk(n: String) -> Array:
	return ai.sock("BOT_JET_" + n)


func _sock_jet(v: Dictionary) -> void:
	v["hips"] = [_jk("HIP0"), _jk("HIP1")]; v["waist"] = _jk("WAIST"); v["neck"] = _jk("NECK"); v["sh"] = [_jk("SHOULDER0"), _jk("SHOULDER1")]
	v["arm"] = [_jk("ARM0"), _jk("ARM1")]; v["noz"] = [_jk("NOZ0"), _jk("NOZ1")]; v["slit"] = _jk("SLIT"); v["muzzle"] = _jk("MUZZLE")
	v["podTop"] = _jk("PODTOP")[1]; v["lid"] = _jk("LID"); v["tubes"] = [_jk("TUBE0"), _jk("TUBE1"), _jk("TUBE2")]
	var c := _jk("CORE")
	v["coreY"] = float(v["waist"][1]) + float(c[1]); v["coreZ"] = c[2]
	v["headY"] = float(v["waist"][1]) + float(v["neck"][1]) + 0.13; v["headR"] = 0.14; v["headZ"] = 0.0   # head crit sphere
	v["thigh"] = 0.48


func _init_jet(r: EnemyRobot, _opts: Dictionary) -> void:
	var d := r.def
	r.has_tint = true
	r.elem = EnemyTroops.pick_odds(ai.ENEMIES["jet"]["elements"], ai.rnd())
	var ec: Dictionary = d.get("elementColors", {})
	r.tintHex = EnemyTroops._hexrgb(ec.get(r.elem, "#FF7A1E")); r.tint = InkLook.rgb(r.tintHex)
	r.shield = float(d.get("shield", 0.0)) * ai.hpMul; r.maxShield = r.shield; r.shT = 99.0; r.shFx = 0.0
	r.hover = EnemyAI.dnum(d, "hover", 4.0) + ((r.slot % 3) - 1) * 0.45
	r.hy = r.hover; r.hyT = r.hover
	r.legDir = 1.0; r.pod = 0.0; r.lidA = 0.0; r.podAim = 0.0; r.thrust = 0.6; r.air = 1.0; r.legMove = 0.0; r.act = ""; r.low = false
	r.vcool = _rnd(2.5, 4.5); r.dashCool = _rnd(1.2, 2.6); r.dashX = 0.0; r.dashZ = 1.0; r.dashT = 0.0; r.lostT = 0.0; r.beepT = 0.0
	r.lockX = 0.0; r.lockY = 0.0; r.lockZ = 0.0; r.lockK = 0.0; r.puffT = 0.0; r.aim = -0.2; r.volleys = 0; r.dashes = 0; r.riseT = 0.0
	# motion state: body pitch / roll springs, leg and arm swing springs, figure-8 drift, thrust burst, recoil
	r.pitch = 0.0; r.pitchV = 0.0; r.roll = 0.0; r.rollV = 0.0; r.legP = 0.0; r.legPV = 0.0; r.legR = 0.0; r.legRV = 0.0; r.legK = 0.0
	r.armP = 0.0; r.armPV = 0.0; r.armR = 0.0; r.armRV = 0.0
	r.pvf = 0.0; r.pvs = 0.0; r.af = 0.0; r.as_ = 0.0; r.py = r.y; r.vy = 0.0; r.f8 = NAN; r.steady = 1.0; r.burst = 0.0; r.pk0 = 0.0; r.pk1 = 0.0; r.jolt = 0.0
	r.altOff = 0.0; r.altT = _rnd(1.5, 3.0); r.spdK = 1.0
	if not r.tube_has:
		r.tube_has = true
		r.muzzleW = Vector3.ZERO
		r.tubeW.resize(6)
	r.muzzleW_set = false


# a hit: the shield soaks it as a Soldier's does, and the body jolts away from it (springs settle it in ~0.4 s)
func _on_damage_jet(r: EnemyRobot, dmg: float, opts: Dictionary) -> float:
	var left: float = (ai.VIS["soldier"]["onDamage"] as Callable).call(r, dmg, opts)
	_jolt(r, minf(1.0, 0.35 + 5.0 * dmg / maxf(1.0, r.maxHp + r.maxShield)) * (1.0 if left > 0.0 else 0.75), opts)
	return left


func _no_stagger_jet(r: EnemyRobot) -> bool:
	return r.act == "rise" or (r.act == "volley" and (r.state == "windup" or r.state == "attack"))


# the hover bob: the up-and-down half of the figure-8 (calmer while it holds the volley steady)
func _bob_jet(r: EnemyRobot) -> float:
	return sin(r.idleT * W8 * 2.0 + r.slot * 3.4) * (BOB_AIR if r.hy > 0.6 else BOB_LOW) * r.steady


# shot out of the air it spins down (ai.js corpses): rad/s about its vertical, the way it was rolling
func _death_spin_jet(r: EnemyRobot) -> float:
	return (1.0 if r.roll >= 0.0 else -1.0) * _rnd(7.0, 10.0) if r.y - r.fy > 0.9 else 0.0


func _base(r: EnemyRobot, Pz: EnemyAI.Poser, cy: float, cz: float, pit: float, rol: float) -> EnemyAI.Poser:
	return Pz.root().t(0.0, cy, cz).rx(pit).rz(rol).t(0.0, -cy, -cz)


func _pose_jet(r: EnemyRobot, Pz: EnemyAI.Poser) -> void:
	var v: Dictionary = ai.VIS["jet"]
	var air := r.air
	var mv := r.legMove
	var ph := r.walk * 1.9
	var cy: float = v["coreY"]
	var cz: float = v["coreZ"]
	var pit := r.pitch
	var rol := r.roll + r.wob
	# the body pitches and rolls about the chest core, so the weak point stays where the game aims at it
	_base(r, Pz, cy, cz, pit, rol).emit("Hips", 0)
	# legs: walking on the ground; in the air a bent-knee hang that trails and swings behind the body's motion
	var hips: Array = v["hips"]
	var thigh: float = v["thigh"]
	for i in 2:
		var sd := 1.0 if i != 0 else -1.0
		var s := sin(ph + i * PI) * r.legDir
		var sw := s * 0.5 * mv
		var knee := maxf(0.0, cos(ph + i * PI) * r.legDir) * 0.9 * mv + air * (0.75 + 0.12 * i + 0.07 * sin(r.idleT * 2.1 + i * 1.3) + r.legK)
		var lp := air * (r.legP * (1.0 - 0.15 * i) + 0.05 * sin(r.idleT * 1.6 + i * 2.1))
		var lr := air * r.legR * (1.0 + 0.2 * sd)
		_base(r, Pz, cy, cz, pit, rol).tv(hips[i]).rz(sd * 0.07 * air + lr).rx(-sw - air * (0.32 + 0.1 * i) + lp).emit("Thigh", i).t(0.0, -thigh, 0.0).rx(knee).emit("Shin", i)
	# torso, seams, head (the slit tilts with the aim and keeps nearer level than the body)
	_base(r, Pz, cy, cz, pit, rol).tv(v["waist"]).emit("Torso", 0).emit("Seam", 0).push().tv(v["neck"]).rx(-r.aim * 0.4 - pit * 0.5).rz(-rol * 0.45).emit("Head", 0).tv(v["slit"]).emit("Light", 0).pop()
	# the launcher arm aims (the body's pitch and some of its roll taken out); the muzzle's world spot is kept for the shots
	var sh: Array = v["sh"]
	Pz.push().tv(sh[0]).rx(-r.aim * 0.9 - pit).rz(-rol * 0.5).t(0.0, 0.0, -r.kick * 0.03).emit("ArmR", 0).tv(v["muzzle"])
	r.muzzleW = Pz.pos()
	Pz.pop()
	r.muzzleW_set = true; r.muzzleW_has = true
	Pz.push().tv(sh[1]).rx(-air * 0.2 + sin(ph) * 0.25 * mv + air * (r.armP + 0.05 * sin(r.idleT * 1.3 + 0.7))).rz(air * (0.14 + r.armR)).emit("ArmL", 0).pop()
	# pods: the arms telescope up (and splay a little), the pods pitch to the target and kick back as they fire,
	# the lids flip open
	var e := r.pod
	var ext := 0.35 + 0.65 * e
	var arm: Array = v["arm"]
	var tubes: Array = v["tubes"]
	var pod_top: float = v["podTop"]
	for i in 2:
		var sx := 1.0 if i != 0 else -1.0
		_base(r, Pz, cy, cz, pit, rol).tv(v["waist"]).tv(arm[i]).rz(sx * 0.2 * e).push().s(1.0, ext, 1.0).emit("PodArm", i).pop() \
			.t(0.0, pod_top * ext, 0.0).rz(-sx * 0.2 * e).rx(-r.podAim * e).t(0.0, 0.0, -0.055 * (r.pk1 if i != 0 else r.pk0))
		Pz.emit("Pod", i)
		for k in 3:
			Pz.push().tv(tubes[k])
			r.tubeW[i * 3 + k] = Pz.pos()
			Pz.pop()
		Pz.tv(v["lid"]).rx(-1.95 * r.lidA).emit("Lid", i)
	# jet flames: length and width follow the effort (r.thrust), flickering; the nozzle on the outside of a roll
	# burns harder (none while it stands)
	var diff := EnemyAI.clampf2(r.rollV * 0.12, -0.35, 0.35)
	var noz: Array = v["noz"]
	for i in 2:
		var f := minf(2.0, r.thrust * (0.86 + 0.28 * ai.rnd()) * (1.0 + (diff if i != 0 else -diff)))
		if f < 0.04:
			continue
		_base(r, Pz, cy, cz, pit, rol).tv(v["waist"]).tv(noz[i]).s(0.7 + 0.42 * f, 0.35 + 1.25 * f, 0.7 + 0.42 * f).emit("Flame", i)


func _corpse_jet(v: Dictionary, add: Callable) -> void:
	var Wt: Array = v["waist"]; var nk: Array = v["neck"]; var sh: Array = v["sh"]
	var th: float = v["thigh"]
	add.call("BOT_JET_Hips", Transform3D.IDENTITY)
	for h: Array in v["hips"]:
		add.call("BOT_JET_Thigh", EnemyTroops._tr(h[0], h[1], h[2]))
		add.call("BOT_JET_Shin", EnemyTroops._tr(h[0], h[1] - th, h[2]))
	add.call("BOT_JET_Torso", EnemyTroops._tr(Wt[0], Wt[1], Wt[2]))
	add.call("BOT_JET_Head", EnemyTroops._tr(Wt[0] + nk[0], Wt[1] + nk[1], Wt[2] + nk[2]))
	add.call("BOT_JET_ArmR", EnemyTroops._tr(Wt[0] + sh[0][0], Wt[1] + sh[0][1], Wt[2] + sh[0][2]))
	add.call("BOT_JET_ArmL", EnemyTroops._tr(Wt[0] + sh[1][0], Wt[1] + sh[1][1], Wt[2] + sh[1][2]))
	for a: Array in v["arm"]:
		add.call("BOT_JET_Pod", EnemyTroops._tr(Wt[0] + a[0], Wt[1] + a[1] + float(v["podTop"]) * 0.35, Wt[2] + a[2]))


func _slit_color(r: EnemyRobot) -> int:
	if r.act == "volley" and r.state == "windup":
		return PAL["red"] if int(r.st * 18.0) % 2 != 0 else 0xFFFFFF
	if r.state == "windup" and int(r.st * 14.0) % 2 == 0:
		return PAL["red"]
	if r.alert > 0.0:
		return PAL["red"] if sin(r.alert * 40.0) > 0.0 else r.tintHex
	return 0x4A5A66 if r.state == "idle" else PAL["red"]


func _seam_color(r: EnemyRobot) -> int:
	return 0x3A4048 if r.state == "idle" else r.tintHex


func _flame_color(_r: EnemyRobot) -> int:
	return FLAME_COL[int(ai.rnd() * 3.0)]


# a hit's jolt (j 0..1): the body snaps away from the hit (knockback direction, else backward), dips, flames flare
func _jolt(r: EnemyRobot, j: float, opts: Dictionary) -> void:
	var kx := float(opts.get("kx", 0.0))
	var kz := float(opts.get("kz", 0.0))
	var sy := sin(r.yaw); var cy := cos(r.yaw)
	var kf := kx * sy + kz * cy
	var ks := kx * cy - kz * sy
	var kl := EnemyAI.hypot(kf, ks)
	if kl < 1e-3:
		kf = -1.0; ks = _rnd(-0.7, 0.7); kl = EnemyAI.hypot(kf, ks)
	r.pitchV += kf / kl * 6.0 * j; r.rollV -= ks / kl * 5.0 * j
	r.legPV -= kf / kl * 3.0 * j; r.jolt = maxf(r.jolt, j)
	if r.y - r.fy > 0.3:
		r.y -= 0.05 * j


static func _pitch_to(from_y: float, p: EnemyAI.Target, d: float) -> float:
	return atan2(p.y + 1.0 - from_y, maxf(0.6, d))


func _open(zone: int, x: float, z: float) -> bool:
	return zone < 0 or ai.W == null or ai.W.is_open(zone, x, z)


## a boost-dash sideways to the player (outdoors a short, fast snap in the air; indoors a ground boost with a hop)
func _start_dash(r: EnemyRobot, dx: float, dz: float, dist: float, rad: float, zone: int, air: bool) -> bool:
	var def := r.def
	var AD: Dictionary = def.get("airDash", {})
	var side := -r.sdir if ai.rnd() < 0.6 else r.sdir
	var ux := -dz / dist * side + dx / dist * rad * 0.4
	var uz := dx / dist * side + dz / dist * rad * 0.4
	var ul := EnemyAI.hypot(ux, uz)
	if ul == 0.0:
		ul = 1.0
	ux /= ul; uz /= ul
	if not _open(zone, r.x + ux * 5.0, r.z + uz * 5.0):
		ux = -ux; uz = -uz
		if air and not _open(zone, r.x + ux * 5.0, r.z + uz * 5.0):
			r.dashCool = 0.6
			return false
	var spd := EnemyAI.dnum(AD, "speed", 11.0) if air else EnemyAI.dnum(def, "dashSpeed", 10.0)
	r.dashX = ux; r.dashZ = uz; r.dashT = EnemyAI.dnum(AD, "time", 0.36) if air else EnemyAI.dnum(def, "dashTime", 0.6)
	r.act = "dash"; r.dashes += 1; r.burst = 1.0
	r.sdir = 1.0 if (ux * -dz + uz * dx) / dist >= 0.0 else -1.0   # carry on orbiting the way it dashed
	r.vx = ux * spd * 0.8; r.vz = uz * spd * 0.8                  # the snap: most of the speed at once
	var ls := ux * cos(r.yaw) - uz * sin(r.yaw)
	r.rollV -= ls * 2.4; r.legRV += ls * 2.0
	r.hyT = r.hyT + 0.25 if air else EnemyAI.dnum(def, "hopHeight", 0.7)
	ai.set_state(r, "attack"); ai.play("rotor", r, 0.9)
	var by := r.y + 1.05 if air else r.fy + 0.1
	var bx := r.x - sin(r.yaw) * 0.3
	var bz := r.z - cos(r.yaw) * 0.3
	if EnemyEnv.fx_on():
		EnemyEnv.puff(bx, by, bz, 5 if air else 6, 0xFFC060 if air else PAL["paper"], 0.1, 0.4, 2.5)
	if air and EnemyEnv.boom_on():
		EnemyEnv.muzzle(bx, r.y + 1.0, bz, 0.5)
	return true


func _think_jet(r: EnemyRobot, dt: float, ctx: EnemyAI.Ctx, zone: int, dx: float, dz: float, dist: float) -> void:
	var p := ctx.player
	var def := r.def
	var T := ai.tempo_now
	var speed := EnemyAI.dnum(def, "speed", 4.6)
	var VL: Dictionary = def["volley"]
	var AD: Dictionary = def.get("airDash", {})
	var wu := EnemyAI.dnum(def, "windup", 0.45) * float(T["tellMul"])
	var kd: Array = def.get("keepDistance", [9.0, 16.0])
	var mid: float = (kd[0] + kd[1]) / 2.0
	r.low = (r.ceil - r.fy) < EnemyAI.dnum(def, "lowCeiling", 6.5)
	r.vcool -= dt; r.dashCool -= dt
	# hover height: its own (outdoors, drifting up and down every few s) or a low skim indoors; higher for the volley
	r.altT -= dt
	if r.altT <= 0.0:
		r.altT = _rnd(2.2, 4.5); r.altOff = _rnd(-1.0, 0.4)
	var hb := EnemyAI.dnum(def, "skim", 0.22) if r.low else r.hover + r.altOff
	if r.act == "rise" or (r.act == "volley" and r.state != "recover"):
		hb = hb + 0.5 if r.low else r.hover + maxf(0.0, r.altOff) + EnemyAI.dnum(VL, "rise", 0.9)
	if r.act != "dash":
		r.hyT = hb
	var rad := EnemyAI.clampf2((dist - mid) / 4.0, -1.0, 1.0)
	var tx := -dz / dist * r.sdir
	var tz := dx / dist * r.sdir
	var ox := tx * 0.85 + dx / dist * rad
	var oz := tz * 0.85 + dz / dist * rad
	r.thinkT -= dt
	if r.thinkT <= 0.0 or r.bump > 0.25:
		r.thinkT = 1.5 + ai.rnd() * 2.0
		if r.bump > 0.25 or ai.rnd() < 0.6:
			r.sdir = -r.sdir
		r.bump = 0.0; r.spdK = _rnd(0.8, 1.2)
	if p.alive:
		ai.turn_to(r, atan2(dx, dz), 8.0 if (r.act == "volley" or r.act == "rise") else 6.0, dt)
	var above := r.y - p.y
	var podY := r.y + 1.75
	match r.state:
		"keep":
			# the gun arm follows the player, held a little low between bursts
			var aimT := _pitch_to(r.y + 1.3, p, dist) * 0.7 - 0.06 if (r.seesPlayer and p.alive) else -0.15
			r.aim += (aimT - r.aim) * minf(1.0, dt * 3.0)
			if r.act == "rise":
				# Flight Core: it climbs a little higher and steadies, then the pods snap open and the lock runs
				ai.move(ox, oz, speed * 0.15)
				r.riseT -= dt
				if not p.alive or (not r.token and not ai.take_token(r)):
					if r.token:
						ai.release_token(r)
					r.act = ""
					return
				if r.riseT <= 0.0:
					r.act = "volley"; ai.set_state(r, "windup"); r.lostT = 0.0; r.beepT = 0.0; r.lockK = 0.0; ai.play("servo", r, 0.8)
				return
			if not p.alive:
				return
			var inV := (dist >= 4.0 and dist <= float(VL["near"])) or (dist <= float(VL["far"]) and above >= float(VL["above"]))
			if r.vcool <= 0.0 and r.seesPlayer and inV and ai.take_token(r):
				r.act = "rise"; r.riseT = EnemyAI.dnum(VL, "riseTime", 0.35); r.burst = maxf(r.burst, 0.6)
				return
			# boost-dashes: outdoors a snap sideways every few s; indoors a ground boost across the room
			if r.dashCool <= 0.0 and r.seesPlayer and dist < 20.0 and _start_dash(r, dx, dz, dist, rad, zone, not r.low):
				return
			if not r.seesPlayer and r.lost > 1.5:
				ai.toward_player(r, ctx, zone, dx, dz, dist, speed)
			else:
				ai.move(ox, oz, speed * (0.6 if r.low else r.spdK))
			if ai.can_fire(r, ctx, dist):
				r.act = "gun"; ai.set_state(r, "windup"); ai.play("servo", r, 0.5)
		"windup":
			if r.act == "volley":
				ai.move(ox, oz, speed * 0.1)   # it holds steady while it locks on: readable, fair
				var lock := maxf(0.8, minf(1.0, EnemyAI.dnum(VL, "lock", 0.95) * float(T["tellMul"])))
				r.podAim += (_pitch_to(podY, p, dist) - r.podAim) * minf(1.0, dt * 8.0)
				r.lockX = p.x; r.lockY = p.y; r.lockZ = p.z; r.lockK = minf(1.0, r.st / lock)
				r.beepT -= dt
				if r.beepT <= 0.0:
					r.beepT = 0.24 - 0.17 * r.lockK
					_sfx("lock", r.x, r.z, 0.9, 0.85 + 0.5 * r.lockK)
				ai.tell(r, r.lockK)
				r.lostT = 0.0 if r.seesPlayer else r.lostT + dt
				if r.lostT > 0.5 or not p.alive:
					r.act = "abort"; ai.set_state(r, "recover")
					return
				if r.st >= lock and r.pod > 0.85:
					# the lock holds where the player is now (a touch of lead): the rockets go there
					r.lockX = p.x + p.vx * 0.25; r.lockZ = p.z + p.vz * 0.25
					ai.set_state(r, "attack"); r.shots = 0; r.shotT = 0.0; r.volleys += 1
					_sfx("lock", r.x, r.z, 1.0, 1.6)
			else:
				ai.move(ox, oz, speed * 0.5)
				r.aim += (_pitch_to(r.y + 1.3, p, dist) - r.aim) * minf(1.0, dt * 9.0)
				ai.tell(r, r.st / wu)
				if r.st >= wu:
					ai.set_state(r, "attack"); r.shots = 0; r.shotT = 0.0
		"attack":
			if r.act == "volley":
				ai.move(ox, oz, speed * 0.2)
				r.podAim += (_pitch_to(podY, p, dist) - r.podAim) * minf(1.0, dt * 4.0)
				r.shotT -= dt
				if r.shots < float(VL["rockets"]) and r.shotT <= 0.0:
					_fire_volley_rocket(r, r.shots); r.shots += 1; r.shotT = VL["gap"]
				if r.shots >= float(VL["rockets"]) and r.shotT <= -0.25:
					ai.set_state(r, "recover")
			elif r.act == "dash":
				ai.mv_x = r.dashX; ai.mv_z = r.dashZ; ai.mv_s = EnemyAI.dnum(def, "dashSpeed", 10.0) if r.low else EnemyAI.dnum(AD, "speed", 11.0)
				if r.low and r.st > r.dashT * 0.45:
					r.hyT = EnemyAI.dnum(def, "skim", 0.22)   # the hop comes down: it skims out of the boost
				if r.st >= r.dashT or (r.st > 0.12 and r.bump > 0.12):
					r.act = ""
					var ev: Array = AD.get("every", [1.6, 3.0])
					r.dashCool = _rnd(2.6, 4.6) if r.low else _rnd(ev[0], ev[1])
					ai.set_state(r, "keep"); r.thinkT = 0.0
			else:
				ai.move(ox, oz, speed)
				r.aim += (_pitch_to(r.y + 1.3, p, dist) - r.aim) * minf(1.0, dt * 10.0)
				r.shotT -= dt
				var bolts := EnemyAI.dnum(def, "bolts", 4.0)
				if r.shots < bolts and r.shotT <= 0.0:
					_muzzle(r)
					ai.fire_from(r, _mzx, _mzy, _mzz, p, EnemyAI.dnum(def, "boltSpeed", 40.0), EnemyAI.dnum(def, "damage", 5.0) * r.dmgMul, 0.25, 0.045 if r.shots != 0 else 0.02)
					r.shots += 1; r.shotT = 0.11
				if r.shots >= bolts and r.shotT <= -0.05:
					ai.set_state(r, "recover")
		"recover":
			if r.token:
				ai.release_token(r)
			ai.move(ox, oz, speed * 0.7)
			r.aim += (-0.15 - r.aim) * minf(1.0, dt * 3.0)
			var rt := 0.7 if (r.act == "volley" or r.act == "abort") else EnemyAI.dnum(def, "recover", 0.75)
			if r.st >= rt:
				if r.act == "volley":
					var vc: Array = VL["cool"]
					r.vcool = _rnd(vc[0], vc[1]); r.dashCool = minf(r.dashCool, _rnd(0.2, 0.7))   # then straight back to agile
				elif r.act == "abort":
					r.vcool = 2.5
				else:
					r.cool = (1.2 + ai.rnd() * 1.5) * float(T["coolMul"])
				r.act = ""; ai.set_state(r, "keep"); r.thinkT = 0.0


func _muzzle(r: EnemyRobot) -> void:
	if r.muzzleW_set:
		_mzx = r.muzzleW.x; _mzy = r.muzzleW.y; _mzz = r.muzzleW.z
		return
	var sy := sin(r.yaw); var cy := cos(r.yaw)
	_mzx = r.x + sy * 0.9 - cy * 0.3; _mzy = r.y + 1.15; _mzz = r.z + cy * 0.9 + sy * 0.3


# one rocket of the volley: tubes fire left / right in turn, at the locked spot with a little scatter
func _fire_volley_rocket(r: EnemyRobot, n: int) -> void:
	var def := r.def
	var VL: Dictionary = def["volley"]
	var ti := ORDER[n % 6]
	var t := r.tubeW[ti]
	var sy := sin(r.yaw); var cy := cos(r.yaw)
	var x: float = t.x; var y: float = t.y; var z: float = t.z
	if not r.muzzleW_set:
		var sx := -1.0 if ti < 3 else 1.0
		x = r.x - cy * 0.2 * sx + sy * 0.2; y = r.y + 1.85; z = r.z + sy * 0.2 * sx + cy * 0.2
	var a := ai.rnd() * TAU
	var sc := float(VL["scatter"]) * sqrt(ai.rnd())
	var tx := r.lockX + cos(a) * sc
	var tz := r.lockZ + sin(a) * sc
	var ty := r.lockY + 0.7
	# leave along the pod's line (forward, pitched to the target), then steer to the spot
	var cp := cos(r.podAim)
	var dx := sy * cp
	var dy := sin(r.podAim) + 0.12
	var dz := cy * cp
	var mul := ai.rogueDmgMul if r.rogue > 0.0 else 1.0
	var J := jet_rocket(r.elem, r.dmgMul * _late_dmg())
	er_fire(r, x, y, z, dx, dy, dz, tx, ty, tz, {
		"speed": float(VL["speed"]), "turn": float(VL["turn"]), "homeT": float(VL["homeT"]), "R": J["radius"], "dmg": J["damage"], "rdmg": float(VL["robotDamage"]) * ai.hpMul * mul,
		"elem": r.elem, "color": r.tintHex, "sc": 0.62, "dot": J["dot"]})
	if EnemyEnv.fx_on():
		EnemyEnv.puff(x, y, z, 2, PAL["paper"], 0.08, 0.25, 1.5)
	# recoil: the firing pod kicks back, the body rocks back and toward that side
	if ti < 3:
		r.pk0 = 1.0
	else:
		r.pk1 = 1.0
	r.pitchV -= 1.5; r.rollV += (1.0 if ti < 3 else -1.0) * 1.1
	r.kick = 1.0


## IB.jetRocket(elem, dmgMul) (data/enemies.js)
func jet_rocket(elem: String, dmg_mul: float) -> Dictionary:
	var J: Dictionary = ai.ENEMIES["jet"]
	var V: Dictionary = J["volley"]
	var boom := elem == "boom"
	var d: Variant = (J["elementDot"] as Dictionary).get(elem)
	var mulv := dmg_mul if dmg_mul != 0.0 else 1.0
	return {"damage": float(V["damage"]) * mulv * (float(J["boomMul"]) if boom else 1.0), "radius": float(V["radius"]) * (float(J["boomRadiusMul"]) if boom else 1.0),
		"dot": {"kind": elem, "dps": float(d["dps"]) * mulv, "time": float(d["time"])} if d is Dictionary else null}


func _tick_jet(r: EnemyRobot, dt: float, _ctx: EnemyAI.Ctx) -> void:
	r.shFx -= dt
	if r.maxShield > 0.0:
		r.shT += dt
		if r.shT >= _stat(r, "shieldDelay", 5.0) and r.shield < r.maxShield:
			r.shield = minf(r.maxShield, r.shield + _stat(r, "shieldRate", 14.0) * ai.hpMul * dt)
	var vol := r.act == "volley" and (r.state == "windup" or r.state == "attack" or (r.state == "recover" and r.st < 0.35))
	r.pod += ((1.0 if vol else 0.0) - r.pod) * minf(1.0, dt * (10.0 if vol else 4.0))            # the pods snap up and open
	r.lidA += ((1.0 if (vol and r.pod > 0.5) else 0.0) - r.lidA) * minf(1.0, dt * 14.0)
	if not vol:
		r.podAim *= maxf(0.0, 1.0 - dt * 3.0)
	r.pk0 = maxf(0.0, r.pk0 - dt * 7.0); r.pk1 = maxf(0.0, r.pk1 - dt * 7.0)
	# hover height eases to its target (a climb or a landing), never snaps
	var dh := r.hyT - r.hy
	var st := 2.4 * dt
	r.hy += st if dh > st else (-st if dh < -st else dh)
	# indoors a ground boost is a hop: an arc up to def.hopHeight m and back down over the boost
	if r.act == "dash" and r.low and r.state == "attack":
		var hop := r.fy + EnemyAI.dnum(r.def, "hopHeight", 0.7) * sin(PI * minf(1.0, r.st / r.dashT))
		if r.y < hop:
			r.y = hop
	var air := EnemyAI.clampf2((r.y - r.fy) / 0.45, 0.0, 1.0)
	r.air += (air - r.air) * minf(1.0, dt * 8.0)
	# steady while it climbs for and holds the volley; the figure-8's side-to-side half (the bob is VIS.jet.bob)
	var calm := r.act == "rise" or (r.act == "volley" and r.state != "recover")
	r.steady += ((0.3 if calm else 1.0) - r.steady) * minf(1.0, dt * 3.0)
	var sy := sin(r.yaw); var cy := cos(r.yaw)
	var lat := sin(r.idleT * W8 + r.slot * 1.7) * (LAT_AIR if r.hy > 0.6 else LAT_LOW) * r.steady
	if not is_nan(r.f8) and r.state != "stagger" and r.state != "blinded":
		r.x += cy * (lat - r.f8); r.z -= sy * (lat - r.f8)
	r.f8 = lat
	# local velocity (forward / to its left) and a smoothed acceleration; vertical speed
	var hs := EnemyAI.hypot(r.vx, r.vz)
	var vf := r.vx * sy + r.vz * cy
	var vs := r.vx * cy - r.vz * sy
	var idt := 1.0 / maxf(dt, 1e-4)
	r.af += (EnemyAI.clampf2((vf - r.pvf) * idt, -MAX_ACC, MAX_ACC) - r.af) * minf(1.0, dt * 8.0)
	r.as_ += (EnemyAI.clampf2((vs - r.pvs) * idt, -MAX_ACC, MAX_ACC) - r.as_) * minf(1.0, dt * 8.0)
	r.pvf = vf; r.pvs = vs
	r.vy += ((r.y - r.py) * idt - r.vy) * minf(1.0, dt * 6.0); r.py = r.y
	# body: pitch into the advance (back when it brakes), roll into the strafe; calmer while it holds the volley
	var bk := 0.45 if calm else 1.0
	r.pitchV += ((EnemyAI.clampf2(vf * 0.055 + r.af * 0.03, -0.35, 0.42) * bk - r.pitch) * PITCH_K - r.pitchV * PITCH_C) * dt; r.pitch += r.pitchV * dt
	r.rollV += ((EnemyAI.clampf2(-vs * 0.06 - r.as_ * 0.025, -0.5, 0.5) * bk - r.roll) * PITCH_K - r.rollV * PITCH_C) * dt; r.roll += r.rollV * dt
	r.pitch = EnemyAI.clampf2(r.pitch, -MAX_PITCH, MAX_PITCH); r.roll = EnemyAI.clampf2(r.roll, -MAX_ROLL, MAX_ROLL)
	# legs dangle on softer springs: dragged back by the speed, left behind by the acceleration, hanging nearer
	# plumb than the body; knees tuck as it climbs or boosts
	r.legPV += ((EnemyAI.clampf2(vf * 0.05 + r.af * 0.05, -0.35, 0.6) - r.pitch * 0.55 - r.legP) * LEG_K - r.legPV * LEG_C) * dt; r.legP += r.legPV * dt
	r.legRV += ((EnemyAI.clampf2(-vs * 0.04 - r.as_ * 0.04, -0.4, 0.4) - r.roll * 0.55 - r.legR) * LEG_K - r.legRV * LEG_C) * dt; r.legR += r.legRV * dt
	r.legK += (EnemyAI.clampf2(r.vy * 0.12, -0.15, 0.35) + (0.3 if r.act == "dash" else 0.0) - r.legK) * minf(1.0, dt * 6.0)
	r.armPV += ((EnemyAI.clampf2(vf * 0.03 + r.af * 0.04, -0.3, 0.4) - r.pitch * 0.3 - r.armP) * ARM_K - r.armPV * ARM_C) * dt; r.armP += r.armPV * dt
	r.armRV += ((EnemyAI.clampf2(-vs * 0.025 - r.as_ * 0.03, -0.25, 0.35) - r.armR) * ARM_K - r.armRV * ARM_C) * dt; r.armR += r.armRV * dt
	# thrust follows the effort: hovering, speed, climbing, braking or boosting hard; a flicker at idle
	r.burst = maxf(0.0, r.burst - dt * 2.5); r.jolt = maxf(0.0, r.jolt - dt * 4.0)
	var flying := air > 0.05 or r.hyT > r.hy + 0.05
	var acc := minf(1.0, EnemyAI.hypot(r.af, r.as_) / 10.0)
	var th := 0.0
	if flying:
		th = 0.5 + 0.3 * minf(1.0, hs / 5.0) + 0.6 * EnemyAI.clampf2(r.vy / 2.0, -0.4, 1.0) + 0.45 * acc + (0.7 if r.act == "dash" else 0.0) + 0.7 * r.burst + \
			0.4 * r.jolt + 0.1 * sin(r.idleT * 29.0 + r.slot) * sin(r.idleT * 7.3)
	r.thrust += (th - r.thrust) * minf(1.0, dt * 12.0)
	r.legDir = -1.0 if vf < -0.3 else 1.0
	r.legMove += (((1.0 - air) * minf(1.0, hs / 2.6)) - r.legMove) * minf(1.0, dt * 7.0)
	# exhaust: smoke puffs under the nozzles while it flies, a quick warm trail while it boosts
	r.puffT -= dt
	if r.thrust > 0.3 and r.puffT <= 0.0 and EnemyEnv.fx_on():
		var boost := r.act == "dash" or r.burst > 0.5
		r.puffT = 0.035 if boost else 0.09
		EnemyEnv.puff(r.x - sy * 0.32, r.y + 1.05, r.z - cy * 0.32, 1, 0xFFC060 if (boost or ai.rnd() < 0.35) else 0xE9E4F0, 0.1 if boost else 0.08, 0.3, 0.6, 1.5)


# ======================================================================= ENEMY ROCKETS
## ER.fire: src robot, start, launch direction, target point; o: {speed, turn, homeT, track, R, dmg, rdmg, elem,
## color, sc, dot: {kind, dps, time}, life, sound}
func er_fire(src: EnemyRobot, x: float, y: float, z: float, dx: float, dy: float, dz: float, tx: float, ty: float, tz: float, o: Dictionary) -> Rocket:
	var k: Rocket = null
	for q in rockets:
		if not q.on:
			k = q
			break
	if k == null:
		return null
	var L := EnemyAI.hypot3(dx, dy, dz)
	if L == 0.0:
		L = 1.0
	var sp0 := float(o["speed"]) * 0.6
	var src_rogue := src != null and src.rogue > 0.0
	k.on = true; k.t = 0.0; k.life = EnemyAI.dnum(o, "life", 4.0); k.x = x; k.y = y; k.z = z; k.sp = sp0; k.sp1 = float(o["speed"])
	k.vx = dx / L * sp0; k.vy = dy / L * sp0; k.vz = dz / L * sp0
	k.tx = tx; k.ty = ty; k.tz = tz; k.turn = EnemyAI.dnum(o, "turn", 0.0); k.homeT = EnemyAI.dnum(o, "homeT", 0.0); k.track = bool(o.get("track", false))
	k.R = EnemyAI.dnum(o, "R", 2.0); k.dmg = 0.0 if src_rogue else float(o["dmg"]); k.rdmg = EnemyAI.dnum(o, "rdmg", 0.0); k.elem = str(o.get("elem", ""))
	k.color = int(o["color"]) if o.has("color") else 0xFFB21E
	k.sc = EnemyAI.dnum(o, "sc", 1.0); k.dot = o.get("dot"); k.vs = 1 if src_rogue else 0; k.puff = 0.0
	k.src["x"] = src.x if src != null else x; k.src["z"] = src.z if src != null else z; k.src["type"] = src.type if src != null else "jet"
	fired += 1
	_sfx(str(o.get("sound", "missile")), x, z, 0.75, 1.1 + ai.rnd() * 0.2)
	if EnemyEnv.boom_on():
		EnemyEnv.muzzle(x, y, z, 0.35)
	return k


func _burst(k: Rocket, ctx: EnemyAI.Ctx) -> void:
	k.on = false; bursts += 1
	EnemyEnv.explode(k.x, k.y, k.z, k.R, k.dmg, k.rdmg, k.src)
	var p := ctx.player
	var col := k.color
	if k.elem == "shock" and EnemyEnv.boom_ready():
		EnemyEnv.zap(k.x, k.y, k.z, 1.2, col)
		EnemyEnv.sparks(k.x, k.y, k.z, 0.0, 0.6, 0.0, 8, 0x8ED2FF)
	if k.elem == "acid" and EnemyEnv.fx_on():
		EnemyEnv.puff(k.x, k.y, k.z, 10, col, 0.14, 0.5, 2.8)
		EnemyEnv.puff(k.x, maxf(k.y - 0.3, 0.05), k.z, 5, 0x3FAE2A, 0.2, 0.6, 1.2)
	# element damage over time on the player when the blast reaches him (not from a rogue's rockets)
	if k.dot is Dictionary and k.vs == 0 and p != null and p.alive and p.robot == null and ai.troops != null:
		var cy := maxf(p.y + PLAYER_R, minf(p.y + PLAYER_H - PLAYER_R, k.y))
		var d := EnemyAI.hypot3(p.x - k.x, cy - k.y, p.z - k.z) - PLAYER_R
		if d < k.R * 0.85:
			ai.troops.dot(k.dot["kind"], k.src, float(k.dot["dps"]), float(k.dot["time"]))
			hits += 1
	ai.hear(k.x, k.z, 20.0)


func er_update(dt: float, ctx: EnemyAI.Ctx) -> void:
	_player = ctx.player
	var p := ctx.player
	var W := ai.W
	for k in rockets:
		if not k.on:
			continue
		k.t += dt
		if k.t > k.life:
			_burst(k, ctx)
			continue
		# speed ramps up; steer toward the target (or the player) for the first homeT s, at most `turn` rad/s
		k.sp = minf(k.sp1, k.sp + k.sp1 * 1.6 * dt)
		var vl := EnemyAI.hypot3(k.vx, k.vy, k.vz)
		if vl == 0.0:
			vl = 1.0
		var ux := k.vx / vl; var uy := k.vy / vl; var uz := k.vz / vl
		if k.t < k.homeT and k.turn > 0.0:
			var trk := k.track and p != null
			var gx := p.x if trk else k.tx
			var gy := p.y + 1.0 if trk else k.ty
			var gz := p.z if trk else k.tz
			var wx := gx - k.x; var wy := gy - k.y; var wz := gz - k.z
			var wl := EnemyAI.hypot3(wx, wy, wz)
			if wl == 0.0:
				wl = 1.0
			wx /= wl; wy /= wl; wz /= wl
			var dotp := maxf(-1.0, minf(1.0, ux * wx + uy * wy + uz * wz))
			var ang := acos(dotp)
			var mx := k.turn * dt
			if ang > 1e-4:
				var f := minf(1.0, mx / ang)
				ux += (wx - ux) * f; uy += (wy - uy) * f; uz += (wz - uz) * f
				var ul := EnemyAI.hypot3(ux, uy, uz)
				if ul == 0.0:
					ul = 1.0
				ux /= ul; uy /= ul; uz /= ul
		elif k.t >= k.homeT:
			uy -= 0.6 * dt   # after the guidance, a slight drop
		k.vx = ux * k.sp; k.vy = uy * k.sp; k.vz = uz * k.sp
		var nx := k.x + k.vx * dt; var ny := k.y + k.vy * dt; var nz := k.z + k.vz * dt
		# the player (proximity fuse) or, for a rogue's rocket, a robot
		if k.vs == 0 and p != null and p.alive and EnemyEnv.seg_hits_capsule(k.x, k.y, k.z, nx, ny, nz, p.x, p.y + PLAYER_R, p.y + PLAYER_H - PLAYER_R, p.z, PLAYER_R, 0.3):
			k.x = nx; k.y = ny; k.z = nz
			_burst(k, ctx)
			continue
		if k.vs == 1:
			var hit_r := false
			for o in ai.robots:
				if hit_r:
					break
				if not o.on or o.rogue > 0.0 or o.state == "spawn" or o.state == "pose":
					continue
				var ov := o.v
				var orad: float = ov["radius"]
				if EnemyEnv.seg_hits_capsule(k.x, k.y, k.z, nx, ny, nz, o.x, o.y + float(ov["y0"]) + orad * 0.5, o.y + float(ov["y1"]) - orad * 0.5, o.z, orad, 0.25):
					hit_r = true
			if hit_r:
				k.x = nx; k.y = ny; k.z = nz
				_burst(k, ctx)
				continue
		# the world: a ray along the step
		var step := k.sp * dt
		var h: bool = W != null and W.ray(k.x, k.y, k.z, ux, uy, uz, step + 0.1)
		var fl := W.floor_at(nx, nz, ny + 0.3) if W != null else 0.0
		if h or ny <= fl + 0.05:
			if h:
				var ht := maxf(0.0, W.hit_t - 0.08)
				k.x += ux * ht; k.y += uy * ht; k.z += uz * ht
			else:
				k.x = nx; k.y = fl + 0.1; k.z = nz
			_burst(k, ctx)
			continue
		k.x = nx; k.y = ny; k.z = nz
		# smoke trail
		k.puff -= dt
		if k.puff <= 0.0 and EnemyEnv.fx_on():
			k.puff = 0.035
			EnemyEnv.puff(k.x - ux * 0.25 * k.sc, k.y - uy * 0.25 * k.sc, k.z - uz * 0.25 * k.sc, 1, k.color if ai.rnd() < 0.3 else 0xE9E4F0, 0.06 * k.sc + 0.05, 0.22 * k.sc + 0.1, 0.25, -0.4)


func er_clear() -> void:
	for k in rockets:
		k.on = false


func er_live() -> int:
	var n := 0
	for k in rockets:
		if k.on:
			n += 1
	return n


func er_stats() -> Dictionary:
	return {"live": er_live(), "fired": fired, "bursts": bursts, "dotHits": hits}


# ---- render: rocket bodies (the launchers' PROJ_Rocket), exhaust glows, lock rings and beams
## an open 6-sided tube along +Z from the origin (THREE.CylinderGeometry(1, 1, 1, 6, 1, true), moved and turned)
static func _beam_mesh() -> ArrayMesh:
	var pos := PackedVector3Array()
	var idx := PackedInt32Array()
	for i in 7:
		var th := float(i) / 6.0 * TAU
		pos.append(Vector3(sin(th), -cos(th), 0.0))
		pos.append(Vector3(sin(th), -cos(th), 1.0))
	for i in 6:
		var a := i * 2
		_tri_out(pos, idx, a, a + 1, a + 2)
		_tri_out(pos, idx, a + 1, a + 3, a + 2)
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = pos; arr[Mesh.ARRAY_INDEX] = idx
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	return m


# a triangle whose FRONT (Godot: clockwise) faces away from the Z axis
static func _tri_out(pos: PackedVector3Array, idx: PackedInt32Array, a: int, b: int, c: int) -> void:
	var n := (pos[b] - pos[a]).cross(pos[c] - pos[a])
	var mid := (pos[a] + pos[b] + pos[c]) / 3.0
	if n.dot(Vector3(mid.x, mid.y, 0.0)) > 0.0:
		idx.append(a); idx.append(c); idx.append(b)
	else:
		idx.append(a); idx.append(b); idx.append(c)


func init_runtime() -> void:
	if ai.has_asset("PROJ_Rocket"):
		_rocket_mesh = ai.asset_mesh("PROJ_Rocket")
		_rocket_mat = EnemyEnv.shadowed(InkLook.actor_material("weapons", {"uni": "world"}))
	_rocket_rids.resize(ROCKET_CAP); _rocket_shown.resize(ROCKET_CAP); rocket_xf.resize(ROCKET_CAP)
	var gm := ShaderMaterial.new()
	gm.shader = load("res://shaders/enemies/glow.gdshader")
	InkLook._register(gm, "toon", "world")
	var sph := SphereMesh.new()
	sph.radius = 1.0; sph.height = 2.0; sph.radial_segments = 8; sph.rings = 5
	_glow = EnemyTroops.make_mm(sph, gm, ROCKET_CAP, true, ai, "enemyRocketGlow")
	# lock-on: a red ring closing on the player's feet and a red beam from the trooper's slit
	_ring = EnemyTroops.make_mm(EnemyTroops.ring_mesh(0.86), EnemyTroops.flat_mat(PAL["red"], 0.85, false), LOCK_CAP * 2, false, ai, "jetLockRings", 2)
	_beam = EnemyTroops.make_mm(_beam_mesh(), EnemyTroops.flat_mat(PAL["red"], 0.55, true), LOCK_CAP, false, ai, "jetLockBeams", 2)


func free_runtime() -> void:
	for i in _rocket_rids.size():
		if _rocket_rids[i].is_valid():
			RenderingServer.free_rid(_rocket_rids[i])
			_rocket_rids[i] = RID()


func sync_runtime() -> void:
	if _glow == null:
		return
	_t += 1.0 / 60.0
	var n := 0
	var drawn: bool = ai.draw and ai._scenario.is_valid() and _rocket_mesh != null
	var gmm := _glow.multimesh
	for i in ROCKET_CAP:
		var k := rockets[i]
		if not k.on:
			if _rocket_shown[i] != 0:
				_rocket_shown[i] = 0
				RenderingServer.instance_set_visible(_rocket_rids[i], false)
			continue
		var vl := EnemyAI.hypot3(k.vx, k.vy, k.vz)
		if vl == 0.0:
			vl = 1.0
		var d := Vector3(k.vx / vl, k.vy / vl, k.vz / vl)
		var b := Basis(EnemyTroops._from_unit_vectors(Vector3(0, 0, -1), d))
		var m := Transform3D(b * Basis.from_scale(Vector3(k.sc, k.sc, k.sc)), Vector3(k.x, k.y, k.z))
		rocket_xf[i] = m
		if drawn:
			var rid := _rocket_rids[i]
			if not rid.is_valid():
				rid = RenderingServer.instance_create2(_rocket_mesh.get_rid(), ai._scenario)
				RenderingServer.instance_geometry_set_material_override(rid, _rocket_mat.get_rid())
				RenderingServer.instance_set_ignore_culling(rid, true)
				RenderingServer.instance_geometry_set_cast_shadows_setting(rid, RenderingServer.SHADOW_CASTING_SETTING_OFF)
				_rocket_rids[i] = rid
			RenderingServer.instance_set_transform(rid, m)
			if _rocket_shown[i] == 0:
				_rocket_shown[i] = 1
				RenderingServer.instance_set_visible(rid, true)
		var fl := 0.085 * k.sc * (0.85 + ai.rnd() * 0.4)
		gmm.set_instance_transform(n, Transform3D(b * Basis.from_scale(Vector3(fl, fl, fl * 1.9)), Vector3(k.x - d.x * 0.27 * k.sc, k.y - d.y * 0.27 * k.sc, k.z - d.z * 0.27 * k.sc)))
		var c: Vector3 = InkLook.rgb(k.color)
		gmm.set_instance_color(n, Color(c.x, c.y, c.z, 1.0))
		n += 1
	gmm.visible_instance_count = n; _glow.visible = n > 0
	# lock-on tells
	var T: EnemyAI.TypeRec = ai.types.get("jet")
	var rn := 0
	var bn := 0
	var p := _player
	var rmm := _ring.multimesh
	var bmm := _beam.multimesh
	if T != null and p != null:
		for i in range(0, T.hi + 1):
			var r := T.slots[i]
			if not r.on or r.act != "volley" or r.state != "windup" or rn >= LOCK_CAP * 2:
				continue
			var kk := r.lockK
			var blink := sin(_t * (14.0 + 30.0 * kk)) > -0.2
			var py := (ai.W.floor_at(p.x, p.z, p.y + 0.4) if ai.W != null else p.y) + 0.04
			if blink:
				var R := 2.4 - 1.75 * kk
				rmm.set_instance_transform(rn, Transform3D(Basis.from_scale(Vector3(R, 1.0, R)), Vector3(p.x, py, p.z)))
				rn += 1
				rmm.set_instance_transform(rn, Transform3D(Basis(Vector3.UP, _t * 3.0) * Basis.from_scale(Vector3(R * 0.55, 1.0, R * 0.55)), Vector3(p.x, py, p.z)))
				rn += 1
			# beam: slit -> chest, thin, flickering
			var v: Dictionary = ai.VIS["jet"]
			var sy := sin(r.yaw); var cy := cos(r.yaw)
			var ex := r.x + sy * 0.2
			var ey: float = r.y + float(v["waist"][1]) + float(v["neck"][1]) + 0.12
			var ez := r.z + cy * 0.2
			var bx := p.x - ex; var by := p.y + 1.1 - ey; var bz := p.z - ez
			var bl := EnemyAI.hypot3(bx, by, bz)
			if bl == 0.0:
				bl = 1.0
			if int(_t * 20.0) % 3 != 0:
				var q := EnemyTroops._from_unit_vectors(Vector3(0, 0, 1), Vector3(bx / bl, by / bl, bz / bl))
				var w := 0.012 + 0.01 * kk
				bmm.set_instance_transform(bn, Transform3D(Basis(q) * Basis.from_scale(Vector3(w, w, bl)), Vector3(ex, ey, ez)))
				bn += 1
	locks = rn / 2.0 if rn != 0 else 0.0
	rmm.visible_instance_count = rn; _ring.visible = rn > 0
	bmm.visible_instance_count = bn; _beam.visible = bn > 0


func stats() -> Dictionary:
	var out := []
	for r in ai.robots:
		if not r.on or r.type != "jet":
			continue
		out.append({"slot": r.slot, "state": r.state, "act": r.act, "elem": r.elem, "tint": r.tintHex, "hp": r.hp, "shield": r.shield, "y": r.y,
			"fy": r.fy, "low": r.low, "pod": r.pod, "lid": r.lidA, "volleys": r.volleys, "dashes": r.dashes, "vcool": r.vcool})
	return {"jets": out, "rockets": er_stats(), "locks": locks}
