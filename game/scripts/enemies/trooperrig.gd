class_name EnemyTrooperRig
extends RefCounted
## Port of Inkbolt src/game/trooperrig.js (IB.TrooperRig): the Soldier family drawn as a skinned, animated character
## (fps-troopers.glb: TROOPER_Rig skeleton, Quaternius clips). One pooled rig per live trooper; kit colourways by
## palette recolour; layered animation exactly as the JS drives three.js' AnimationMixer:
##   legs    idle / walk / jog / sprint / crouch cycles weighted by ground speed, played at a matching rate (backwards
##           when backing off), on the non-UPPER bones
##   upper   low ready or aim (up / level / down blended by pitch) on the UPPER bones
##   one-shots  hit flinches, rifle butt, grenade toss, reload (UPPER bones), with the JS fade envelope
##   death   Death01 on every bone; the body lies for a moment and sinks
## then the root faces the walk direction and the spine twists the chest back onto the aim, recoil kicks it.
## The mixer is re-implemented here (class Act + _mix): same weights, time scales, loop / clamp rules, weight fades
## and the same accumulation (sequential slerp by weight, remainder from the rest pose) as THREE.AnimationMixer r128.
## r.muzzleW / r.handLW: world positions of the muzzle and the left hand, used by troops.gd.

const KEYS: Array[String] = ["uniform", "uniform2", "vest", "vest2", "helmet", "pad"]
const BASEC: Array = ["#2B3445", "#222937", "#1E2128", "#2D323C", "#23262D", "#2F333C"]
const VARIANTS: Array = [
	{"name": "SWAT", "c": ["#2B3445", "#222937", "#1E2128", "#2D323C", "#23262D", "#2F333C"]},
	{"name": "Black ops", "c": ["#2A2C31", "#202126", "#17181C", "#2B2D33", "#1B1C20", "#33353B"]},
	{"name": "Woodland", "c": ["#56613F", "#475133", "#8C7A55", "#77684A", "#5D6745", "#6B5E44"]},
	{"name": "Urban", "c": ["#4C525B", "#3E444C", "#2E3238", "#3B4047", "#3A3F46", "#555B64"]}]
const MKEYS: Array = ["#E3AE2C", "#A2731F", "#F2C433"]
const MECH_VARIANTS: Array = [
	{"name": "Safety yellow", "c": ["#E3AE2C", "#A2731F", "#F2C433"]},
	{"name": "Hazard orange", "c": ["#E2772B", "#9A4A1E", "#F2C433"]},
	{"name": "Faded yellow", "c": ["#C9A443", "#86703A", "#EDC63F"]},
	{"name": "Yard orange", "c": ["#D06A2E", "#6F747B", "#F2C433"]}]
const HELMS: Array[String] = ["A", "B", "C"]
const TAGKEY := "#7FA8E0"
const TYPES := {"soldier": 1, "grenadier": 1, "mech": 1, "rocketeer": 1}
const TYPE_ORDER: Array[String] = ["soldier", "grenadier", "mech", "rocketeer"]
const LAUNCHER_SCALE := 1.3
const RL_REST := {"hothead": [0.0, -0.02, 0.24], "murmur": [0.0, -0.02, 0.17]}
const UPPER := "spine00[23]|neck|head|shoulder|upper_arm|forearm|hand|f_(index|middle|pinky|ring)|thumb"
const LOW_KEYS: Array[String] = ["idle", "walk", "jog", "sprint", "cidle", "cwalk"]
const LOW := {"idle": "Idle_Loop", "walk": "Walk_Loop", "jog": "Jog_Fwd_Loop", "sprint": "Sprint_Loop", "cidle": "Crouch_Idle_Loop", "cwalk": "Crouch_Fwd_Loop"}
const UP_KEYS: Array[String] = ["ready", "aimN", "aimU", "aimD"]
const UP := {"ready": "Pistol_Idle_Loop", "aimN": "Pistol_Aim_Neutral", "aimU": "Pistol_Aim_Up", "aimD": "Pistol_Aim_Down"}
const ONE_KEYS: Array[String] = ["hit", "hitH", "punch", "toss", "reload"]
const ONE := {"hit": "Hit_Chest", "hitH": "Hit_Head", "punch": "Punch_Cross", "toss": "Spell_Simple_Shoot", "reload": "Pistol_Reload"}

class Clip:
	extends RefCounted
	var name := ""
	var anim: Animation
	var duration := 0.0
	var rot_bones := PackedInt32Array()
	var rot_tracks := PackedInt32Array()       # -1: a track Godot's importer dropped (constant at the rest pose)
	var rot_static := PackedByteArray()        # 1: every key equal (three.js samples it bit-exact: slerpFlat of equal keys)
	var rot_const := PackedFloat64Array()      # x, y, z, w of that constant key
	var pos_bones := PackedInt32Array()
	var pos_tracks := PackedInt32Array()

## one THREE.AnimationAction
class Act:
	extends RefCounted
	var clip: Clip
	var time := 0.0
	var weight := 1.0
	var ts := 1.0
	var once := false
	var clamp := false
	var enabled := true
	var paused := false
	var active := false
	var fading := false
	var f_t := 0.0; var f_dur := 0.0; var f_a := 0.0; var f_b := 0.0
	var eff := 0.0
	func play() -> void:
		active = true
	func stop() -> void:
		active = false
		reset()
	func reset() -> void:
		paused = false; enabled = true; time = 0.0; fading = false
	func set_effective_weight(w: float) -> void:
		weight = w; fading = false
	func fade(dur: float, a: float, b: float) -> void:
		fading = true; f_t = 0.0; f_dur = dur; f_a = a; f_b = b

class Rig:
	extends RefCounted
	var root: Node3D
	var sk: Skeleton3D
	var mesh: MeshInstance3D; var mech: MeshInstance3D; var gl: MeshInstance3D
	var helms := {}
	var type := ""
	var b_muzzle := -1; var b_gl_muzzle := -1; var b_handL := -1; var b_handR := -1
	var spine := PackedInt32Array(); var b_neck := -1; var b_head := -1
	var arm := PackedInt32Array(); var fore := PackedInt32Array(); var thigh := PackedInt32Array(); var shin := PackedInt32Array()
	var pYaw := NAN
	var low := {}; var up := {}; var one := {}
	var death: Act
	var acts: Array[Act] = []
	var os: Act = null
	var osT := 0.0; var osDur := 0.0
	var r: EnemyRobot = null
	var t := 0.0; var sink := 0.0; var y0 := 0.0
	var w := {}
	var lastState := ""; var lastAct := ""
	var has_last := false
	var fx := Vector3.ZERO
	var rl: Node3D = null
	var rlId := ""
	var rls := {}
	var rl_rel := Transform3D.IDENTITY
	var rl_on_hand := false
	var mat_key := ""
	# pose buffers
	var q: Array[Quaternion] = []
	var acc := PackedFloat64Array()     # this frame's mixed value per bone, x y z w (PropertyMixer accu buffer, float64)
	var last := PackedFloat64Array()    # last frame's (the other accu buffer)
	var acc_w := PackedFloat64Array()
	var hip_p := Vector3.ZERO
	var hip_w := 0.0
	var xf := Transform3D.IDENTITY     # the root's world transform
	var gp: Array[Transform3D] = []    # bone poses in skeleton space this frame, worked out on demand (_gp)
	var gp_stamp := PackedInt32Array()
	var gp_frame := 0

var ai: EnemyAI
var live := {}
var pool: Array[Rig] = []
var dying: Array[Rig] = []
var ready := false
var count := 0
var clips := {"low": {}, "up": {}, "one": {}, "death": null}
var _scene: PackedScene
var _pal: Texture2D
var _ktex := {}
var _mtex: Array = []
var _mats := {}
var _rest_q: Array[Quaternion] = []
var _rest_p: Array[Vector3] = []
var _rest_s: Array[Vector3] = []
var _order := PackedInt32Array()
var _noisy := {}                      # bones whose tracks Godot dropped (written every frame, see _part)      # bones, parents first
var _parent := PackedInt32Array()
var _anim_bones := PackedInt32Array()
var _hip := -1
var _root_holder: Node3D
var _lmat: ShaderMaterial


func _init(owner_ai: EnemyAI) -> void:
	ai = owner_ai


static func _clean(n: String) -> String:
	return n.replace(".", "").replace(":", "").replace("/", "").replace("[", "").replace("]", "")


func _part(an: Animation, upper: int, nm: String, sk: Skeleton3D, re: RegEx) -> Clip:
	# upper: 1 = UPPER bones, 0 = the others, -1 = every bone but the root
	var c := Clip.new()
	c.name = nm; c.anim = an; c.duration = an.length
	for t in an.get_track_count():
		var path := String(an.track_get_path(t))
		var bn := path.get_slice(":", 1)
		if bn.begins_with("root"):
			continue
		var is_up := re.search(_clean(bn)) != null
		if upper >= 0 and is_up != (upper == 1):
			continue
		var bi := sk.find_bone(bn)
		if bi < 0:
			continue
		match an.track_get_type(t):
			Animation.TYPE_ROTATION_3D:
				c.rot_bones.append(bi); c.rot_tracks.append(t)
				var k0: Quaternion = an.track_get_key_value(t, 0)
				var st := 1
				for kk in range(1, an.track_get_key_count(t)):
					if an.track_get_key_value(t, kk) != k0:
						st = 0
						break
				c.rot_static.append(st)
				c.rot_const.append_array(PackedFloat64Array([k0.x, k0.y, k0.z, k0.w]))
			Animation.TYPE_POSITION_3D:
				c.pos_bones.append(bi); c.pos_tracks.append(t)
	# bones of the rig (DEF-*) the clip has no track for: Godot's importer drops a track that holds the rest pose all
	# through (DEF-spine.001 in every clip); three.js still has it, so the bone is bound and mixed like the others
	var have := {}
	for b in c.rot_bones:
		have[b] = true
	for bi in sk.get_bone_count():
		var bn := sk.get_bone_name(bi)
		if have.has(bi) or not bn.begins_with("DEF-"):
			continue
		var is_up := re.search(_clean(bn)) != null
		if upper >= 0 and is_up != (upper == 1):
			continue
		var rq := sk.get_bone_rest(bi).basis.get_rotation_quaternion()
		c.rot_bones.append(bi); c.rot_tracks.append(-1); c.rot_static.append(2)   # 2: held, but never "unchanged"
		c.rot_const.append_array(PackedFloat64Array([rq.x, rq.y, rq.z, rq.w]))
	return c


func _find_anim(ap: AnimationPlayer, nm: String) -> Animation:
	for cand: String in [nm, nm.trim_suffix("_Loop")]:
		if ap.has_animation(cand):
			var a: Animation = ap.get_animation(cand).duplicate()
			a.loop_mode = Animation.LOOP_NONE
			return a
	return null


## TR.init
func init_rig() -> void:
	ready = false; live = {}; pool = []; dying = []
	var path := "res://assets/models/fps-troopers.glb"
	if not ResourceLoader.exists(path):
		return
	_scene = load(path)
	var src: Node = _scene.instantiate()
	var sk: Skeleton3D = src.find_child("Skeleton3D", true, false)
	var ap: AnimationPlayer = src.find_child("AnimationPlayer", true, false)
	if sk == null or ap == null:
		src.free()
		return
	var re := RegEx.new()
	re.compile(UPPER)
	for k: String in LOW_KEYS:
		var a := _find_anim(ap, LOW[k])
		if a != null:
			clips["low"][k] = _part(a, 0, k, sk, re)
	for k: String in UP_KEYS:
		var a := _find_anim(ap, UP[k])
		if a != null:
			clips["up"][k] = _part(a, 1, k, sk, re)
	for k: String in ONE_KEYS:
		var a := _find_anim(ap, ONE[k])
		if a != null:
			clips["one"][k] = _part(a, 1, k, sk, re)
	var d := _find_anim(ap, "Death01")
	if d != null:
		clips["death"] = _part(d, -1, "death", sk, re)
	var n := sk.get_bone_count()
	_rest_q.resize(n); _rest_p.resize(n); _rest_s.resize(n); _parent.resize(n)
	var animated := {}
	for i in n:
		var rest := sk.get_bone_rest(i)
		_rest_q[i] = rest.basis.get_rotation_quaternion()
		_rest_p[i] = rest.origin
		_rest_s[i] = rest.basis.get_scale()
		_parent[i] = sk.get_bone_parent(i)
	var placed := {}
	while _order.size() < n:
		for i in n:
			if not placed.has(i) and (_parent[i] < 0 or placed.has(_parent[i])):
				placed[i] = true; _order.append(i)
	for grp: String in ["low", "up", "one"]:
		for k: String in clips[grp]:
			for b in (clips[grp][k] as Clip).rot_bones:
				animated[b] = true
	if clips["death"] != null:
		for b in (clips["death"] as Clip).rot_bones:
			animated[b] = true
	# the bones three.js' mixer binds (every DEF- bone; see _part for the ones Godot dropped the tracks of)
	for b: int in animated:
		_anim_bones.append(b)
	for grp: String in ["low", "up", "one"]:
		for k: String in clips[grp]:
			var cc: Clip = clips[grp][k]
			for i in cc.rot_bones.size():
				if cc.rot_static[i] == 2:
					_noisy[cc.rot_bones[i]] = true
	_hip = sk.find_bone("DEF-hips")
	_pal = InkLook.palette("troopers")
	_mtex = []
	for i in MECH_VARIANTS.size():
		_mtex.append(_pal if i == 0 else InkLook.recolour_palette(_pal, MECH_VARIANTS[i]["c"], MKEYS))
	# the troopers are drawn by this rig: their rigid parts never draw (EnemyAI.sync skips their pose), the ink corpse
	# is replaced by the death animation. Core (power cell on the back; the robot trooper's reactor) and head crit
	# sphere measured on the rig
	for t: String in TYPE_ORDER:
		if not ai.VIS.has(t):
			continue
		var V: Dictionary = ai.VIS[t]
		var cb := sk.find_bone("TROOPER_MECH_CORE") if t == "mech" else -1
		if cb < 0:
			cb = sk.find_bone("TROOPER_CORE")
		if cb >= 0:
			var gp := sk.get_bone_global_rest(cb).origin
			V["coreY"] = float(gp.y); V["coreZ"] = float(gp.z)
		V["headY"] = maxf(float(V.get("y1", 1.88)), 1.6) - 0.16; V["headR"] = 0.15; V["headZ"] = 0.02
	src.free()
	_lmat = EnemyEnv.shadowed(InkLook.actor_material("weapons", {"uni": "robot"}))
	ready = true


func _make_rig() -> Rig:
	var R := Rig.new()
	var root: Node3D = _scene.instantiate()
	var ap: Node = root.find_child("AnimationPlayer", true, false)
	if ap != null:
		ap.free()
	R.root = root
	R.sk = root.find_child("Skeleton3D", true, false)
	var sk := R.sk
	for m: MeshInstance3D in sk.find_children("*", "MeshInstance3D", true, false):
		m.extra_cull_margin = 16384.0
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var nm := String(m.name)
		match nm:
			"TROOPER": R.mesh = m
			"TROOPER_MECH": R.mech = m
			"TROOPER_GL": R.gl = m
			_:
				if nm.begins_with("TROOPER_HELM_"):
					R.helms[nm.trim_prefix("TROOPER_HELM_")] = m
					m.visible = false
	if R.mech != null:
		R.mech.visible = false
	if R.gl != null:
		R.gl.visible = false
	R.b_muzzle = sk.find_bone("TROOPER_MUZZLE"); R.b_gl_muzzle = sk.find_bone("TROOPER_GL_MUZZLE")
	R.b_handL = sk.find_bone("DEF-hand.L"); R.b_handR = sk.find_bone("DEF-hand.R")
	R.spine = PackedInt32Array([sk.find_bone("DEF-spine.001"), sk.find_bone("DEF-spine.002"), sk.find_bone("DEF-spine.003")])
	R.b_neck = sk.find_bone("DEF-neck"); R.b_head = sk.find_bone("DEF-head")
	R.arm = PackedInt32Array([sk.find_bone("DEF-upper_arm.L"), sk.find_bone("DEF-upper_arm.R")])
	R.fore = PackedInt32Array([sk.find_bone("DEF-forearm.L"), sk.find_bone("DEF-forearm.R")])
	R.thigh = PackedInt32Array([sk.find_bone("DEF-thigh.L"), sk.find_bone("DEF-thigh.R")])
	R.shin = PackedInt32Array([sk.find_bone("DEF-shin.L"), sk.find_bone("DEF-shin.R")])
	var n := sk.get_bone_count()
	R.q.resize(n); R.acc_w.resize(n); R.acc.resize(n * 4); R.last.resize(n * 4)
	for i in n:
		R.q[i] = _rest_q[i]
	_save_original(R)
	for k: String in LOW_KEYS:
		if clips["low"].has(k):
			var a := Act.new(); a.clip = clips["low"][k]; a.play(); a.set_effective_weight(0.0)
			R.low[k] = a; R.acts.append(a)
	for k: String in UP_KEYS:
		if clips["up"].has(k):
			var a := Act.new(); a.clip = clips["up"][k]; a.play(); a.set_effective_weight(0.0)
			R.up[k] = a; R.acts.append(a)
	for k: String in ONE_KEYS:
		if clips["one"].has(k):
			var a := Act.new(); a.clip = clips["one"][k]; a.once = true; a.clamp = true
			R.one[k] = a; R.acts.append(a)
	if clips["death"] != null:
		R.death = Act.new(); R.death.clip = clips["death"]; R.death.once = true; R.death.clamp = true
		R.acts.append(R.death)
	root.visible = false
	if _root_holder == null:
		_root_holder = Node3D.new()
		_root_holder.name = "TrooperRigs"
		_root_holder.top_level = true
		ai.add_child(_root_holder)
	_root_holder.add_child(root)
	count += 1
	return R


# the kit texture of a human trooper type in colourway v: the colourway's kit colours and the type's helmet tag
func _kit_tex(type: String, v: int) -> Texture2D:
	var k := type + str(v)
	if _ktex.has(k):
		return _ktex[k]
	var e: Variant = ai.ENEMIES.get(type)
	var tag: String = str((e as Dictionary).get("color", TAGKEY)) if e is Dictionary else TAGKEY
	var tex: Texture2D
	if v == 0 and tag.to_upper() == TAGKEY:
		tex = _pal
	else:
		tex = InkLook.recolour_palette(_pal, (VARIANTS[v]["c"] as Array) + [tag], BASEC + [TAGKEY])
	_ktex[k] = tex
	return tex


func _soldier_mat(key: String, tex: Texture2D, hide_gun: bool) -> ShaderMaterial:
	var k := key + ("g" if hide_gun else "")
	if not _mats.has(k):
		_mats[k] = EnemyEnv.shadowed(InkLook.actor_material("troopers", {"map": tex, "hide_mask": hide_gun}))
	return _mats[k]


# the rig's look for its robot: Soldier (kit colourway), Grenadier (launcher instead of the carbine) or Robot
# Trooper (robot body in a colourway of its own); every mesh of one robot shares one flash value (u_tr_fx)
func _dress(R: Rig, r: EnemyRobot) -> void:
	var mech: bool = r.type == "mech" and R.mech != null
	var gren: bool = r.type == "grenadier" and R.gl != null
	var rl := r.type == "rocketeer"
	var n := MECH_VARIANTS.size() if mech else VARIANTS.size()
	var v := r.trVariant
	if v < 0 or v >= n:
		v = int(ai.rnd() * n); r.trVariant = v
	R.mesh.visible = not mech
	if R.mech != null:
		R.mech.visible = mech
	if R.gl != null:
		R.gl.visible = gren
	var helm_mat: ShaderMaterial = null
	if mech:
		R.mech.material_override = _soldier_mat("m" + str(v), _mtex[v], false)
	else:
		var tex := _kit_tex(r.type, v)
		var tk := r.type + str(v)
		if gren or rl:
			R.mesh.material_override = _soldier_mat(tk, tex, true)   # the carbine's vertices are clipped away
			helm_mat = _soldier_mat(tk, tex, false)
			if gren:
				R.gl.material_override = helm_mat
		else:
			R.mesh.material_override = _soldier_mat(tk, tex, false)
			helm_mat = R.mesh.material_override
	var hk := "" if mech else (r.helm if HELMS.has(r.helm) else "A")
	for h: String in HELMS:
		var o: MeshInstance3D = R.helms.get(h)
		if o == null:
			continue
		o.visible = h == hk
		if h == hk:
			o.material_override = helm_mat
	R.type = r.type
	# the Rocket Soldier's launcher (one group per rig and launcher model, made on first use)
	if R.rl != null:
		R.rl.visible = false
	if rl:
		var id := "murmur" if r.launcher == "murmur" else "hothead"
		if not R.rls.has(id):
			R.rls[id] = _make_launcher(id)
		R.rl = R.rls[id]; R.rlId = id; R.rl_on_hand = false
		if R.rl != null:
			R.rl.visible = true
	else:
		R.rl = null; R.rlId = ""


# a launcher group in launcher space (forward -Z, grip at the origin) at LAUNCHER_SCALE: body + cassette, muzzle node
func _make_launcher(id: String) -> Node3D:
	var K := "WPN_" + id.to_upper()
	if not ai.has_asset(K):
		return null
	var g := Node3D.new()
	g.name = "Launcher_" + id
	g.top_level = true
	var body := MeshInstance3D.new()
	body.mesh = ai.asset_mesh(K); body.material_override = _lmat; body.extra_cull_margin = 16384.0
	body.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	g.add_child(body)
	if ai.has_asset(K + "_Mag") and ai.asset_node(K + "_MAG") != null:
		var mg := MeshInstance3D.new()
		mg.mesh = ai.asset_mesh(K + "_Mag"); mg.material_override = _lmat; mg.extra_cull_margin = 16384.0
		mg.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mg.position = (ai.asset_node(K + "_MAG") as Node3D).position
		g.add_child(mg)
	g.scale = Vector3.ONE * LAUNCHER_SCALE
	var mz := ai.asset_node(K + "_MUZZLE")
	g.set_meta("muzzle", (mz as Node3D).position if mz is Node3D else Vector3(0.0, 0.07, -0.4))
	var rest: Array = RL_REST[id]
	g.set_meta("rest", Vector3(rest[0], rest[1], rest[2]))
	g.visible = false
	_root_holder.add_child(g)
	return g


func _bone_world(R: Rig, b: int) -> Vector3:
	return R.xf * _gp(R, b).origin


## a bone's pose in skeleton space this frame (tests, benches)
func bone_global(R: Rig, b: int) -> Transform3D:
	return _gp(R, b) if b < R.gp.size() else R.sk.get_bone_global_pose(b)


# carry (hand, low and forward) <-> shoulder (stock on the right shoulder, the tube along the aim)
func _place_launcher(R: Rig, r: EnemyRobot, dt: float) -> void:
	var g := R.rl
	if g == null:
		return
	var up := r.act == "rl" and (r.state == "windup" or r.state == "attack" or (r.state == "recover" and r.st < 0.45))
	r.shoulder = r.shoulder + ((1.0 if up else 0.0) - r.shoulder) * minf(1.0, dt * (7.0 if up else 4.0))
	var k := r.shoulder * r.shoulder * (3.0 - 2.0 * r.shoulder)
	var yaw := r.yaw + PI
	# carry: grip in the right hand, tube level-ish and forward
	var lp := _bone_world(R, R.b_handR) if R.b_handR >= 0 else Vector3(r.x, r.y + 1.0, r.z)
	var lq := Basis.from_euler(Vector3(-0.3, yaw, 0.0), EULER_ORDER_YXZ).get_rotation_quaternion()
	# shoulder: the rest point on top of the right shoulder, tube along the aim (a little recoil kick)
	var lp2 := _bone_world(R, R.arm[1]) if R.arm[1] >= 0 else Vector3(r.x, r.y + 1.45, r.z)
	lp2.y += 0.1
	var lq2 := Basis.from_euler(Vector3(maxf(-0.6, minf(0.6, r.aim)) + r.kick * 0.12, yaw, 0.0), EULER_ORDER_YXZ).get_rotation_quaternion()
	var rest: Vector3 = g.get_meta("rest")
	lp2 -= lq2 * (rest * LAUNCHER_SCALE)
	var xf := Transform3D(Basis(lq.slerp(lq2, k)) * Basis.from_scale(Vector3.ONE * LAUNCHER_SCALE), lp.lerp(lp2, k))
	g.global_transform = xf
	var mz: Vector3 = xf * (g.get_meta("muzzle") as Vector3)
	r.muzzleW = mz; r.muzzleW_has = true


## make n rigs ahead (level start), so the first troopers of a fight do not instantiate their rig mid-frame
func prewarm(n: int) -> void:
	if not ready:
		return
	while pool.size() + live.size() + dying.size() < n:
		var R := _make_rig()
		R.root.visible = false
		pool.append(R)
	# and every kit colourway's texture + material (the palette recolour is the slow part of a first dress)
	for t: String in ["soldier", "grenadier", "rocketeer"]:
		for v in VARIANTS.size():
			var tex := _kit_tex(t, v)
			_soldier_mat(t + str(v), tex, false)
			if t != "soldier":
				_soldier_mat(t + str(v), tex, true)
	for v in MECH_VARIANTS.size():
		_soldier_mat("m" + str(v), _mtex[v], false)


func _take(r: EnemyRobot) -> Rig:
	var R: Rig = pool.pop_back() if not pool.is_empty() else _make_rig()
	R.r = r; R.t = 0.0; R.sink = 0.0; R.os = null; R.root.visible = true
	R.xf = Transform3D(Basis.IDENTITY, Vector3(r.x, r.y, r.z))
	_dress(R, r)
	if R.death != null:
		R.death.stop()
	for k: String in R.one:
		(R.one[k] as Act).stop()
	R.w = {}
	live[r.type + str(r.slot)] = R
	return R


func _release(R: Rig) -> void:
	R.root.visible = false; R.r = null
	for a in R.acts:
		a.stop()
	# stopAllAction: every binding goes idle (restoreOriginalState: the bones back to rest); played again, it saves
	# that state as the original and as both accu buffers
	for i in R.q.size():
		R.q[i] = _rest_q[i]
	_save_original(R)
	_restart(R)
	if R.rl != null:
		R.rl.visible = false; R.rl = null; R.rl_on_hand = false
	pool.append(R)


func _restart(R: Rig) -> void:
	for k: String in R.low:
		(R.low[k] as Act).play(); (R.low[k] as Act).set_effective_weight(0.0)
	for k: String in R.up:
		(R.up[k] as Act).play(); (R.up[k] as Act).set_effective_weight(0.0)


func _weight(R: Rig, act: Act, key: String, target: float, rate: float, dt: float) -> float:
	var w: float = R.w.get(key, 0.0)
	w += (target - w) * minf(1.0, dt * rate)
	R.w[key] = w
	if act != null:
		act.set_effective_weight(w)
	return w


# world rotation of a bone's parent (root yaw x the pose chain)
func _parent_world_q(R: Rig, b: int) -> Quaternion:
	var q := Quaternion.IDENTITY
	var p := _parent[b]
	while p >= 0:
		q = R.q[p] * q
		p = _parent[p]
	return (R.xf.basis.get_rotation_quaternion() * q).normalized()


# rotate a bone about a world axis (after the mixer): parent^-1 * Q * parent * local
func _turn_bone(R: Rig, b: int, axis: Vector3, ang: float) -> void:
	if b < 0 or ang == 0.0 or is_nan(ang):
		return
	var qp := _parent_world_q(R, b)
	var q := EnemyAI._axis_quat(axis, ang)
	R.q[b] = ((qp.inverse() * q * qp) * R.q[b]).normalized()


func _one_shot(R: Rig, key: String, speed: float) -> void:
	var a: Act = R.one.get(key)
	if a == null:
		return
	if R.os != null and not is_same(R.os, a):
		R.os.fade(0.12, 1.0, 0.0)
	a.reset(); a.ts = speed if speed != 0.0 else 1.0; a.set_effective_weight(1.0); a.fade(0.1, 0.0, 1.0); a.play()
	R.os = a; R.osT = 0.0; R.osDur = a.clip.duration / (speed if speed != 0.0 else 1.0)


## THREE.AnimationMixer.update(dt) for one rig: advance every active action, accumulate, write the pose buffers
## three.js Quaternion.slerpFlat(dst = src0 = acc[o..o+3], src1 = (x1, y1, z1, w1), t), float64, line for line
static func _slerp_flat(acc: PackedFloat64Array, o: int, x1: float, y1: float, z1: float, w1: float, t: float) -> void:
	var x0 := acc[o]; var y0 := acc[o + 1]; var z0 := acc[o + 2]; var w0 := acc[o + 3]
	if t == 0.0:
		return
	if t == 1.0:
		acc[o] = x1; acc[o + 1] = y1; acc[o + 2] = z1; acc[o + 3] = w1
		return
	if w0 != w1 or x0 != x1 or y0 != y1 or z0 != z1:
		var s := 1.0 - t
		var cs := x0 * x1 + y0 * y1 + z0 * z1 + w0 * w1
		var dr := 1.0 if cs >= 0.0 else -1.0
		var sqr := 1.0 - cs * cs
		if sqr > 2.220446049250313e-16:
			var sn := sqrt(sqr)
			var ln := atan2(sn, cs * dr)
			s = sin(s * ln) / sn
			t = sin(t * ln) / sn
		var td := t * dr
		x0 = x0 * s + x1 * td; y0 = y0 * s + y1 * td; z0 = z0 * s + z1 * td; w0 = w0 * s + w1 * td
		if s == 1.0 - t:
			var f := 1.0 / sqrt(x0 * x0 + y0 * y0 + z0 * z0 + w0 * w0)
			x0 *= f; y0 *= f; z0 *= f; w0 *= f
	acc[o] = x0; acc[o + 1] = y0; acc[o + 2] = z0; acc[o + 3] = w0


## saveOriginalState of every binding: both accu buffers := the original (rest) value
func _save_original(R: Rig) -> void:
	for b in R.q.size():
		var rq := _rest_q[b]
		var o := b * 4
		R.last[o] = rq.x; R.last[o + 1] = rq.y; R.last[o + 2] = rq.z; R.last[o + 3] = rq.w

func _mix(R: Rig, dt: float) -> void:
	var aw := R.acc_w      # packed arrays are shared by reference: these write straight into the rig's buffers
	var acc := R.acc
	for b in _anim_bones:
		aw[b] = 0.0
	R.hip_w = 0.0
	for a in R.acts:
		if not a.active:
			continue
		var w := 0.0
		if a.enabled:
			# time
			if not a.paused:
				var t := a.time + dt * a.ts
				var dur := a.clip.duration
				if a.once:
					if t >= dur or t < 0.0:
						t = dur if t >= dur else 0.0
						if a.clamp:
							a.paused = true
						else:
							a.enabled = false
				elif t >= dur or t < 0.0:
					t -= dur * floor(t / dur)
				a.time = t
			# weight (with its fade)
			if a.enabled:
				w = a.weight
				if a.fading:
					a.f_t += dt
					var k := 1.0 if a.f_dur <= 0.0 else clampf(a.f_t / a.f_dur, 0.0, 1.0)
					var iv := a.f_a + (a.f_b - a.f_a) * k
					w *= iv
					if a.f_t > a.f_dur:
						a.fading = false
						if iv == 0.0:
							a.enabled = false
		a.eff = w
		if not (w > 0.0):
			continue
		var c := a.clip
		var an := c.anim
		var tt := a.time
		var rb := c.rot_bones
		var rs := c.rot_static
		var rc := c.rot_const
		var rt := c.rot_tracks
		for i in rb.size():
			var b := rb[i]
			var x1: float; var y1: float; var z1: float; var w1: float
			if rs[i] != 0:
				var k4 := i * 4
				x1 = rc[k4]; y1 = rc[k4 + 1]; z1 = rc[k4 + 2]; w1 = rc[k4 + 3]
			else:
				var qv := an.rotation_track_interpolate(rt[i], tt)
				x1 = qv.x; y1 = qv.y; z1 = qv.z; w1 = qv.w
			var cw := aw[b]
			var o := b * 4
			if cw == 0.0:
				acc[o] = x1; acc[o + 1] = y1; acc[o + 2] = z1; acc[o + 3] = w1; aw[b] = w
				continue
			cw += w
			aw[b] = cw
			# Quaternion.slerpFlat(acc, acc, incoming, w / cw), inlined (see _slerp_flat)
			var t := w / cw
			if t == 1.0:
				acc[o] = x1; acc[o + 1] = y1; acc[o + 2] = z1; acc[o + 3] = w1
				continue
			var x0 := acc[o]; var y0 := acc[o + 1]; var z0 := acc[o + 2]; var w0 := acc[o + 3]
			if w0 == w1 and x0 == x1 and y0 == y1 and z0 == z1:
				continue
			var sc := 1.0 - t
			var cs := x0 * x1 + y0 * y1 + z0 * z1 + w0 * w1
			var dr := 1.0 if cs >= 0.0 else -1.0
			var sqr := 1.0 - cs * cs
			if sqr > 2.220446049250313e-16:
				var sn := sqrt(sqr)
				var ln := atan2(sn, cs * dr)
				sc = sin(sc * ln) / sn
				t = sin(t * ln) / sn
			var td := t * dr
			x0 = x0 * sc + x1 * td; y0 = y0 * sc + y1 * td; z0 = z0 * sc + z1 * td; w0 = w0 * sc + w1 * td
			if sc == 1.0 - t:
				var f := 1.0 / sqrt(x0 * x0 + y0 * y0 + z0 * z0 + w0 * w0)
				x0 *= f; y0 *= f; z0 *= f; w0 *= f
			acc[o] = x0; acc[o + 1] = y0; acc[o + 2] = z0; acc[o + 3] = w0
		for i in c.pos_bones.size():
			if c.pos_bones[i] != _hip:
				continue
			var pv := an.position_track_interpolate(c.pos_tracks[i], tt)
			if R.hip_w == 0.0:
				R.hip_p = pv; R.hip_w = w
			else:
				R.hip_w += w
				R.hip_p = R.hip_p.lerp(pv, w / R.hip_w)
	# apply (three.js PropertyMixer.apply): the remainder of a weight under 1 comes from the original (rest) state; the
	# bone is written only when the mixed value differs from last frame's -- else it keeps what it holds, last frame's
	# twists (_turn_bone) included, which then turn it further. All in float64 as three.js' mixer buffer.
	for b in _anim_bones:
		var cw := R.acc_w[b]
		var o := b * 4
		if _noisy.has(b):
			R.last[o] = NAN   # (see _part) its source track is not bit-constant: three.js rewrites it every frame
		if cw < 1.0:
			var rq := _rest_q[b]
			_slerp_flat(R.acc, o, rq.x, rq.y, rq.z, rq.w, 1.0 - cw)
		if R.acc[o] != R.last[o] or R.acc[o + 1] != R.last[o + 1] or R.acc[o + 2] != R.last[o + 2] or R.acc[o + 3] != R.last[o + 3]:
			R.q[b] = Quaternion(R.acc[o], R.acc[o + 1], R.acc[o + 2], R.acc[o + 3])
			R.last[o] = R.acc[o]; R.last[o + 1] = R.acc[o + 1]; R.last[o + 2] = R.acc[o + 2]; R.last[o + 3] = R.acc[o + 3]
	if _hip >= 0:
		if R.hip_w == 0.0:
			R.hip_p = _rest_p[_hip]
		elif R.hip_w < 1.0:
			R.hip_p = R.hip_p.lerp(_rest_p[_hip], 1.0 - R.hip_w)


func _write_pose(R: Rig) -> void:
	var sk := R.sk
	for b in _anim_bones:
		sk.set_bone_pose_rotation(b, R.q[b])
	if _hip >= 0:
		sk.set_bone_pose_position(_hip, R.hip_p)
	R.root.global_transform = R.xf
	_globals(R)


## the bones' skeleton-space poses from this frame's pose buffers (three.js: bone.matrixWorld after the mixer and the
## turns), worked out on demand (muzzle, hands, shoulder: a few chains per rig and frame) rather than read back from
## Skeleton3D, whose global poses are refreshed only once per frame (a read after set_bone_pose_rotation in the same
## frame can return the previous frame's pose)
func _globals(R: Rig) -> void:
	var n := _parent.size()
	if R.gp.size() != n:
		R.gp.resize(n); R.gp_stamp.resize(n)
	R.gp_frame += 1


func _gp(R: Rig, b: int) -> Transform3D:
	if R.gp_stamp[b] == R.gp_frame:
		return R.gp[b]
	var pos := R.hip_p if b == _hip else _rest_p[b]
	var loc := Transform3D(Basis(R.q[b]) * Basis.from_scale(_rest_s[b]), pos)
	var p := _parent[b]
	var g := loc if p < 0 else _gp(R, p) * loc
	R.gp[b] = g; R.gp_stamp[b] = R.gp_frame
	return g


func _animate(R: Rig, r: EnemyRobot, dt: float) -> void:
	var hs := EnemyAI.hypot(r.vx, r.vz)
	var crouch := 1.0 if r.crouch > 0.3 else 0.0
	var back := r.legDir < 0.0
	# legs: the cycle that matches the speed, played at a matching rate
	var wIdle := 1.0 if hs < 0.3 else 0.0
	var wWalk := 0.0; var wJog := 0.0; var wSprint := 0.0
	if wIdle == 0.0:
		if hs < 2.0:
			wWalk = 1.0
		elif hs < 2.8:
			wJog = (hs - 2.0) / 0.8; wWalk = 1.0 - wJog
		elif hs < 5.0:
			wJog = 1.0
		else:
			wSprint = 1.0
	var sgn := -1.0 if back else 1.0
	if R.low.has("walk"):
		(R.low["walk"] as Act).ts = sgn * maxf(0.6, hs / 1.5)
	if R.low.has("jog"):
		(R.low["jog"] as Act).ts = sgn * maxf(0.7, hs / 3.4)
	if R.low.has("sprint"):
		(R.low["sprint"] as Act).ts = sgn * maxf(0.8, hs / 5.6)
	if R.low.has("cwalk"):
		(R.low["cwalk"] as Act).ts = sgn * maxf(0.6, hs / 1.4)
	var c := crouch
	var s := 1.0 - c
	# dragged by a singularity: the stepping cycles give way to planted, dragging feet (the pulled layer below)
	var pl := r.pull
	var keep := 1.0 - minf(1.0, pl * 1.25)
	wWalk *= keep; wJog *= keep; wSprint *= keep; wIdle = wIdle * keep + (1.0 - keep)
	_weight(R, R.low.get("idle"), "idle", wIdle * s, 8.0, dt); _weight(R, R.low.get("walk"), "walk", wWalk * s, 8.0, dt)
	_weight(R, R.low.get("jog"), "jog", wJog * s, 8.0, dt); _weight(R, R.low.get("sprint"), "sprint", wSprint * s, 8.0, dt)
	if R.low.has("cidle"):
		_weight(R, R.low["cidle"], "cidle", wIdle * c, 8.0, dt)
	if R.low.has("cwalk"):
		_weight(R, R.low["cwalk"], "cwalk", (1.0 - wIdle) * c, 8.0, dt)
	# upper body: low ready while it patrols; aiming (pitch blend) once it is in the fight
	var fight := r.state != "idle" and (r.seesPlayer or r.state == "windup" or r.state == "attack" or r.state == "recover" or r.lost < 3.0)
	# one-shots: flinch on a stagger, rifle butt, grenade toss, a reload after some bursts
	if not R.has_last or r.state != R.lastState:
		if r.state == "stagger":
			_one_shot(R, "hit" if ai.rnd() < 0.5 else "hitH", 1.4)
		elif r.state == "windup" and r.act == "melee":
			_one_shot(R, "punch", 1.5)
		elif r.state == "windup" and r.act == "nade":
			_one_shot(R, "toss", 1.25)
		elif r.state == "recover" and R.lastAct == "fire" and ai.rnd() < 0.35:
			_one_shot(R, "reload", 2.2)
		R.lastState = r.state; R.has_last = true
	R.lastAct = r.act
	var osW := 0.0
	if R.os != null:
		R.osT += dt
		var left := R.osDur - R.osT
		osW = minf(1.0, minf(R.osT / 0.1, maxf(0.0, left / 0.15)))
		R.os.set_effective_weight(osW)
		if left <= 0.0:
			R.os.stop(); R.os = null; osW = 0.0
	var aim := r.aim
	var up := maxf(0.0, minf(1.0, aim / 0.6))
	var dn := maxf(0.0, minf(1.0, -(aim + 0.05) / 0.6))
	var nt := maxf(0.0, 1.0 - up - dn)
	var f := (1.0 if fight else 0.0) * (1.0 - osW) * keep
	var rd := (0.0 if fight else 1.0) * (1.0 - osW) * keep + (1.0 - keep) * (1.0 - osW)
	_weight(R, R.up.get("ready"), "ready", rd, 6.0, dt)
	_weight(R, R.up.get("aimN"), "aimN", f * nt, 10.0, dt); _weight(R, R.up.get("aimU"), "aimU", f * up, 10.0, dt); _weight(R, R.up.get("aimD"), "aimD", f * dn, 10.0, dt)
	_mix(R, dt)
	# the legs face the way it walks; the spine twists the chest back onto the aim, recoil kicks it
	var legRel := r.legRel
	var yaw := r.yaw + legRel
	if pl > 0.01:
		yaw = _pull_yaw(R, r, yaw, pl, dt); legRel *= 1.0 - pl
	else:
		R.pYaw = NAN
	R.xf = Transform3D(Basis(Vector3.UP, yaw), Vector3(r.x, r.y, r.z))
	if pl > 0.01:
		_pull_body(R, r, pl)
	for i in 3:
		_turn_bone(R, R.spine[i], Vector3.UP, -legRel * (0.4 if i == 2 else 0.3))
	if r.kick > 0.01:
		_turn_bone(R, R.spine[2], Vector3(cos(r.yaw), 0.0, -sin(r.yaw)), -r.kick * 0.12)   # about the soldier's right
	if pl > 0.01:
		_pull_limbs(R, r, pl, yaw)


# ---- the pulled layer (a Void can's singularity: r.pull 0..1 eased, r.pullX / pullZ the core) ----
var _pd := Vector3.ZERO
var _pa := Vector3.ZERO

func _pull_dir(r: EnemyRobot) -> void:
	var dx := (r.x if is_nan(r.pullX) else r.pullX) - r.x
	var dz := (r.z if is_nan(r.pullZ) else r.pullZ) - r.z
	var d := EnemyAI.hypot(dx, dz)
	if d < 1e-3:
		dx = -sin(r.yaw); dz = -cos(r.yaw); d = 1.0
	_pd = Vector3(dx / d, 0.0, dz / d)
	_pa = Vector3(_pd.z, 0.0, -_pd.x)   # up x (to the core): turning about it tips the top toward the core


func _pull_yaw(R: Rig, r: EnemyRobot, yaw: float, pl: float, dt: float) -> float:
	_pull_dir(r)
	var away := atan2(_pd.x, _pd.z)
	# brace three-quarters away from the core on the side it already faces: a quarter turn at most, never a spin
	var off := EnemyAI.wrap_angle(yaw - away)
	var tgt := away + maxf(-0.9, minf(0.9, off))
	if is_nan(R.pYaw):
		R.pYaw = yaw
	var dl := EnemyAI.wrap_angle(tgt - R.pYaw)
	var mx := dt * 2.2
	R.pYaw = EnemyAI.wrap_angle(R.pYaw + maxf(-mx, minf(mx, dl)))
	return yaw + EnemyAI.wrap_angle(R.pYaw - yaw) * minf(1.0, pl * 1.4)


func _pull_body(R: Rig, r: EnemyRobot, pl: float) -> void:
	var t := r.pullT
	var ph := r.slot * 1.3
	var air := maxf(0.0, pl - 0.45) / 0.55
	_pull_dir(r)
	# tip toward the core from the feet, rocking; airborne it tumbles a little further
	var q := EnemyAI._axis_quat(_pa, pl * (0.26 + 0.05 * sin(t * 7.1 + ph)) + air * 0.18)
	var rq := q * R.xf.basis.get_rotation_quaternion()
	q = EnemyAI._axis_quat(_pd, pl * 0.08 * sin(t * 5.3 + ph))
	rq = q * rq
	var o := R.xf.origin
	# skips off the ground, then floats
	o.y += pl * 0.05 * absf(sin(t * 8.4 + ph)) + air * air * (0.32 + 0.07 * sin(t * 3.1 + ph))
	R.xf = Transform3D(Basis(rq), o)


func _pull_limbs(R: Rig, r: EnemyRobot, pl: float, yaw: float) -> void:
	var t := r.pullT
	var ph := r.slot * 1.3
	var air := maxf(0.0, pl - 0.45) / 0.55
	_pull_dir(r)
	var pr := Vector3(cos(yaw), 0.0, -sin(yaw))    # the soldier's right
	var pf := Vector3(-sin(yaw), 0.0, -cos(yaw))   # and forward
	# spine arches toward the core, the head lags and whips
	for i in 3:
		_turn_bone(R, R.spine[i], _pa, pl * (0.07 + 0.02 * i) + pl * 0.03 * sin(t * 9.0 + ph + i))
	_turn_bone(R, R.b_neck, _pa, pl * 0.1)
	_turn_bone(R, R.b_head, _pa, pl * (0.12 + 0.1 * sin(t * 6.7 + ph)))
	for i in 2:
		var sd := 1.0 if i != 0 else -1.0   # L, R
		# arms thrown up and out, clawing forward out of phase
		var claw := sin(t * (10.5 + i * 1.7) + ph + i * 2.1)
		_turn_bone(R, R.arm[i], pr, pl * (0.95 + 0.45 * claw))
		_turn_bone(R, R.arm[i], pf, sd * pl * (0.45 + 0.2 * sin(t * 7.9 + i * 1.3 + ph)))
		_turn_bone(R, R.fore[i], pr, pl * (0.3 + 0.35 * maxf(0.0, -claw)))
		# legs trail away from the core and kick for footing; airborne they hang and bicycle
		var kick := sin(t * (8.2 + i * 0.9) + ph + i * PI)
		_turn_bone(R, R.thigh[i], _pa, -pl * (0.22 + 0.25 * air) + pl * 0.28 * kick)
		_turn_bone(R, R.shin[i], pr, -pl * (0.25 + 0.3 * air) * (0.6 + 0.4 * maxf(0.0, kick)))


func _set_fx(R: Rig, fx: Vector3) -> void:
	if fx == R.fx:
		return
	R.fx = fx
	for m: MeshInstance3D in [R.mesh, R.mech, R.gl, R.helms.get("A"), R.helms.get("B"), R.helms.get("C")]:
		if m != null:
			m.set_instance_shader_parameter("u_tr_fx", fx)
	for id: String in R.rls:
		var g: Node3D = R.rls[id]
		if g != null:
			for ch in g.get_children():
				(ch as MeshInstance3D).set_instance_shader_parameter("u_tr_fx", fx)


## TR.sync(dt)
func sync(dt: float) -> void:
	if not ready:
		return
	for t: String in TYPE_ORDER:
		_sync_type(t, dt)
	# the fallen: the death animation, a moment on the ground, then it sinks away
	for i in range(dying.size() - 1, -1, -1):
		var D := dying[i]
		D.t += dt
		_mix(D, dt)
		if D.t > 2.4:
			D.sink += dt * 0.7
			D.xf.origin.y = D.y0 - D.sink
		_write_pose(D)
		if D.rl != null and D.rl_on_hand and D.b_handR >= 0:
			D.rl.global_transform = D.xf * _gp(D, D.b_handR) * D.rl_rel
		if D.t > 3.4:
			dying.remove_at(i)
			_release(D)


func _sync_type(t: String, dt: float) -> void:
	if not ai.types.has(t):
		return
	var slots: Array[EnemyRobot] = (ai.types[t] as EnemyAI.TypeRec).slots
	for s in slots.size():
		var r := slots[s]
		var id := t + str(s)
		var R: Rig = live.get(id)
		if R != null and not is_same(R.r, r):
			live.erase(id); R = null
		if not r.on:
			if R != null:
				live.erase(id)
				_release(R)
			continue
		if R == null:
			R = _take(r)
		_animate(R, r, dt)
		_write_pose(R)
		_set_fx(R, Vector3(minf(1.0, r.flash * 9.0) * 0.85, (0.25 if (r.rogue < 3.0 and sin(r.rogue * 16.0) > 0.0) else 0.55) if r.rogue > 0.0 else 0.0, 0.0))
		var mz := R.b_gl_muzzle if (t == "grenadier" and R.b_gl_muzzle >= 0) else R.b_muzzle
		if t == "rocketeer" and R.rl != null:
			_place_launcher(R, r, dt); mz = -1
		if mz >= 0:
			r.muzzleW = _bone_world(R, mz); r.muzzleW_has = true
		if R.b_handL >= 0:
			r.handLW = _bone_world(R, R.b_handL); r.handLW_has = true


## a trooper went down: its rig plays the death and stays behind as the body
func die(r: EnemyRobot) -> bool:
	var id := r.type + str(r.slot)
	var R: Rig = live.get(id)
	if R == null or R.death == null:
		return false
	live.erase(id)
	for k: String in R.low:
		(R.low[k] as Act).fade(0.15, 1.0, 0.0)
	for k: String in R.up:
		(R.up[k] as Act).fade(0.15, 1.0, 0.0)
	if R.os != null:
		R.os.fade(0.1, 1.0, 0.0)
	if R.rl != null and R.b_handR >= 0 and R.rl.is_inside_tree():   # the launcher falls with the hand
		R.rl_rel = (R.xf * _gp(R, R.b_handR)).affine_inverse() * R.rl.global_transform
		R.rl_on_hand = true
	R.death.reset(); R.death.ts = 1.25; R.death.set_effective_weight(1.0); R.death.fade(0.1, 0.0, 1.0); R.death.play()
	_set_fx(R, Vector3.ZERO)
	R.t = 0.0; R.sink = 0.0
	R.y0 = r.fy if r.fy != 0.0 else r.y
	R.r = null
	dying.append(R)
	return true


func clear() -> void:
	for id: String in live:
		_release(live[id])
	live = {}
	for D in dying:
		_release(D)
	dying = []


## test hook: world position of a bone of a live trooper's rig
func bone_world(r: EnemyRobot, bone: String) -> Variant:
	var R: Rig = live.get(r.type + str(r.slot))
	if R == null:
		return null
	var b := R.sk.find_bone(bone)
	return _bone_world(R, b) if b >= 0 else null
