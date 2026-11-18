class_name InkWeapons
extends Node3D
## Port of Inkbolt Source/src/game/weapons.js (IB.Weapons, "W"): table-driven guns (semi / auto / burst), spread and
## recoil rules, reload / draw / holster, quick shove, melee swings and combos, the frag throw, and the first-person
## viewmodel: the Blender arm clips <KEY>_<Action> blended here (play / anim_tick, as W.play) with the procedural
## handling on top (pose, as W.pose). Constants, formulas and timings are the JS ones, line for line.
##
## This node IS W.vmRoot: add it under the viewmodel camera (render.js R.vmCam: at the origin of its own scene, 58 deg
## vertical, near 0.01, far 10; InkLook.setup_viewmodel_view()). Function names are the snake_case of the JS names with
## the same argument order; the weapon state `s` is a Dictionary with the JS field names (s.recoilP, s.kickZ, ...),
## a gun is s.guns[id] = {id, def, mag, reserve}. A reserve that is a shared pool is read / written with
## get_reserve() / set_reserve() (JS: property getters on the gun object).
##
## ctx of update(): {player, cam, input: {fire, firePressed, aim}, shoot: Callable(origin, dir, def, k),
##   melee: Callable(def, combo, hit_no), onThrow: Callable(), rocket: Callable(def, cam, spread),
##   torpedo: Callable(def, cam, spread), onFire: Callable(def)}
## player (Dictionary, the fields weapons.js reads from IB.Player's p): vx, vy, vz, yaw, onGround, sprinting, sliding,
##   moving, bobT; written: aiming, weaponMoveMul.

const GLB := preload("res://assets/models/fps-weapons.glb")
const CLIPS_RES := "res://scripts/weapons/data/weapon_clips.res"
const D2R := PI / 180.0
const INF_AMMO := INF

const FIRE_SND := {"pistol": ["pip", 1.0], "smg": ["buzz", 1.0], "rifle": ["gun", 1.05], "sniper": ["gun", 0.62], "handcannon": ["gun", 0.78], "twintap": ["pip", 1.12],
	"whisk": ["buzz", 1.18], "hornet": ["buzz", 0.9], "longtom": ["gun", 0.82], "brick": ["gun", 0.88], "triplet": ["gun", 1.12],
	"shotgun": ["gun", 0.66], "scrapper": ["gun", 0.6], "thunder": ["gun", 0.7], "vanguard": ["gun", 0.92], "railspike": ["gun", 1.3],
	"hothead": ["rocket", 1.05], "murmur": ["rocket", 0.82]}

# =====================================================================================================================
# VIEWMODEL MOTION TUNING (weapons.js VM_TUNE / VM_CLASS, unchanged). Metres and radians in viewmodel-camera space
# (+x right, +y up, +z toward the player; +rx muzzle up, +rz rolls the top of the gun to the left), seconds, springs
# as [frequency rad/s, damping ratio].
# =====================================================================================================================
const VM_SCALE := 0.85
static var VM_TUNE := {
	"drawTime": 0.3, "holsterTime": 0.2,
	"fade": {"loop": 0.14, "slideIn": 0.14, "slideOut": 0.18, "sprintOut": 0.9, "fire": 0.03, "fireFar": 0.08, "reload": 0.1, "reloadFar": 0.16,
		"shell": 0.04, "shellIn": 0.2, "holster": 0.07, "holsterFar": 0.11, "draw": 0.0, "melee": 0.0, "throwNear": 0.06, "throwFar": 0.11},
	"sway": [13.0, 0.5], "swayGain": 0.000011, "swayMaxX": 0.05, "swayMaxY": 0.04, "swayYaw": 1.6, "swayPitch": 1.4, "swayRoll": 1.1,
	"strafe": [10.0, 0.55], "strafeX": 0.012, "strafeRoll": 0.055,
	"move": [10.0, 0.5], "moveZ": 0.014, "moveY": 0.005, "movePitch": 0.012,
	"vert": [13.0, 0.55], "vertGain": 0.0045, "vertMax": 0.04, "vertPitch": 0.7, "apexFloat": 0.008, "apexSpeed": 3.5,
	"land": [17.0, 0.42], "landGain": 0.14, "landMin": 1.0, "landMaxV": 2.4, "landPitch": 0.9, "landRoll": 0.45,
	"landRate": 28.0,
	"bobX": 0.009, "bobY": 0.01, "bobPitch": 0.007, "bobYaw": 0.008, "bobRoll": 0.02, "bobLag": 0.6, "bobEase": 10.0,
	"sprint": [12.0, 0.65], "slide": [15.0, 0.5],
	"idle": 1.0, "idleClipDrift": 0.14,
	"adsSwayPos": 0.04, "adsSwayRot": 0.35,
	"bump": [15.0, 0.5],
	"dip": {"sprintIn": [-0.014, -0.03, 0.02], "sprintOut": [-0.008, 0.02, -0.015], "slideIn": [-0.02, 0.03, 0.04], "reload": [-0.006, -0.012, 0.025],
		"cancel": [-0.035, -0.06, 0.05], "throwIn": [-0.008, 0.0, 0.02], "drawEnd": [-0.004, -0.012, 0.0], "meleeIn": [-0.012, 0.0, -0.03]},
	"stowX": 0.02, "stowY": -0.1, "stowZ": 0.0, "stowPitch": 0.1, "stowRoll": 0.1, "stowRise": 22.0,
	"meleeOut": 0.8, "meleeDropY": -0.26, "meleeDropPitch": -0.35, "meleeDropRoll": 0.2,
	"kickSnap": [70.0, 0.6], "kickYaw": 3.0, "kickCap": 3.0,
	"shove": [-0.045, -0.06],
}
const VM_CLASS := {
	"rifle": {"ads": 0.29, "adsIn": 0.22, "adsOut": 0.2, "adsRoll": 0.05, "adsDip": 0.006, "adsKeep": 0.1, "sprintBob": 1.7, "sprintRoll": 1.0, "fade": 0.2,
		"hipX": 0.0, "hipY": 0.0, "hipZ": 0.0, "weight": 1.0, "stow": 1.0, "bob": 1.0,
		"kickBack": 0.008, "kickPitch": 0.014, "kickRoll": 0.012, "kickSide": 0.0025, "kickDrop": 0.15, "kickFreq": 15.0, "kickDamp": 0.5},
	"pistol": {"ads": 0.34, "adsIn": 0.17, "adsOut": 0.15, "adsRoll": 0.035, "sprintBob": 1.15, "sprintRoll": 0.45, "fade": 0.18, "weight": 0.75,
		"kickBack": 0.009, "kickPitch": 0.04, "kickRoll": 0.02, "kickSide": 0.003, "kickFreq": 17.0, "kickDamp": 0.45},
	"revolver": {"base": "pistol", "weight": 0.9, "kickBack": 0.016, "kickPitch": 0.075, "kickRoll": 0.03, "kickSide": 0.004, "kickDrop": 0.2, "kickFreq": 11.0, "kickDamp": 0.5},
	"smg": {"ads": 0.27, "adsIn": 0.19, "adsOut": 0.17, "sprintBob": 1.6, "fade": 0.16, "weight": 0.85,
		"kickBack": 0.0055, "kickPitch": 0.01, "kickRoll": 0.012, "kickSide": 0.003, "kickFreq": 17.0},
	"sniper": {"ads": 0.13, "adsIn": 0.27, "adsOut": 0.22, "adsRoll": 0.06, "fade": 0.22, "weight": 1.3,
		"kickBack": 0.03, "kickPitch": 0.055, "kickRoll": 0.03, "kickSide": 0.004, "kickDrop": 0.3, "kickFreq": 8.5, "kickDamp": 0.55},
	"shotgun": {"ads": 0.2, "adsIn": 0.23, "weight": 1.15,
		"kickBack": 0.028, "kickPitch": 0.055, "kickRoll": 0.035, "kickSide": 0.006, "kickDrop": 0.3, "kickFreq": 9.5},
	"rocket": {"ads": 0.34, "adsIn": 0.3, "adsOut": 0.25, "adsRoll": 0.07, "hipX": 0.035, "hipY": -0.03, "hipZ": -0.16, "weight": 1.5, "stow": 2.2,
		"kickBack": 0.03, "kickPitch": 0.04, "kickRoll": 0.045, "kickSide": 0.006, "kickDrop": 0.4, "kickFreq": 7.5, "kickDamp": 0.6},
}
const BUMP_GAIN := 15.0 / 0.546   # VM_TUNE.bump[0] / 0.546: spring impulse -> peak displacement at damping 0.5
const THROW_RELEASE := 0.52
const THROW_SHOW := 0.16
const TIER_MODS := {"purple": {"rate": 1.15, "pellets": 1.25, "spread": 1.2}, "orange": {"rate": 1.3, "pellets": 1.5, "spread": 1.4}}
const FLASH_SCALE := {"pistol": 0.95, "smg": 1.0, "rifle": 1.2, "sniper": 1.55, "shotgun": 1.7, "rocket": 1.4, "handcannon": 1.45}
const FLASH_SIDE := {"smg": true, "rifle": true, "sniper": true, "shotgun": true}
const REV_FLASH := 1.35
const DEFAULT_SIGHT := {"pistol": Vector3(0, 0.055, -0.06), "smg": Vector3(0, 0.075, -0.1), "rifle": Vector3(0, 0.085, -0.1), "sniper": Vector3(0, 0.1, -0.1)}

## IB.WEAPONS (data/inkbolt/weapons.json)
static var WEAPONS: Dictionary = {}
## IB.AMMO_MUL (game.js sets it from the player level: LV 20+ holds a third more spare ammo)
static var ammo_mul := 1.0
static var _vmc := {}

# ---- hooks to systems other files own (JS globals). Each has a faithful default for "not there". ----
## IB.GunSkins.tierOf(id) / IB.WeaponDrops.tierOf(id).id
var tier_of: Callable = func(_id: String) -> String: return "gray"
## IB.WeaponDrops.rollOf(id): the gun's roll ({mag, elem, ...}) or null
var roll_of: Callable = func(_id: String) -> Variant: return null
## IB.Launchers.magOf(def)
var launcher_mag_of: Callable = Callable()
## modded(id, def): the def a carried gun fights with (attachments applied, gear.gd sets it)
var modded_def: Callable = Callable()
## IB.Boom.onFire(s, d): shell casing from the EJECT socket, muzzle smoke, flash light
var boom_on_fire: Callable = Callable()
## Math.random (tests feed the page's seeded sequence)
var rand: Callable = func() -> float: return randf()
## false: no sound calls (headless timing tests log them instead through audio_log)
var audio_on := true
var audio_log: Variant = null   # Array to append [name, opts] to (tests)

# ---- viewmodel (W.init) ----
var glb_root: Node3D
var skel: Skeleton3D
var sockets := {}            # bone name -> Node3D riding that bone (Weapon, Mag, HOLD_L)
var bone_idx := {}
var rest_global := {}        # bone name -> Transform3D (rig space rest)
var models := {}             # id -> {mesh, mag, muzzle, key, sight, tier}
var held := {}               # "Frag" / "Shell" -> MeshInstance3D
var flash: Node3D            # W.flash
var flash_star: MeshInstance3D
var flash_side: MeshInstance3D
var flash_cone: MeshInstance3D
var flash_sets := {}         # tier -> [star, side, cone]
var portrait := false        # IB.Render.vmCam.aspect < 1

# ---- arm animation (W.clips, W.mixer, W.acts) ----
var clips := {}              # "<KEY>_<Action>" -> Clip
var acts: Array = []         # W.acts: Act on screen
var fade_t := 0.0            # W.fadeT
var fade_d := 0.0            # W.fadeD
var action: Act = null       # W.action
var anim_name := ""          # W.animName
var anim_once := false       # W.animOnce
var _actions := {}
var _n_bones := 0
var _acc_pos: Array[Vector3] = []
var _acc_rot: Array[Quaternion] = []
var _cw_pos := PackedFloat32Array()
var _cw_rot := PackedFloat32Array()
var _rest_pos: Array[Vector3] = []
var _rest_rot: Array[Quaternion] = []


class Clip:
	var name := ""
	var anim: Animation
	var duration := 0.0
	var pos := PackedInt32Array()   # [bone, track, bone, track, ...]
	var rot := PackedInt32Array()
	var scl := PackedInt32Array()


## one THREE.AnimationAction (the fields weapons.js uses)
class Act:
	var clip: Clip
	var twin := false
	var time := 0.0
	var time_scale := 1.0
	var w := 0.0        # _w
	var w0 := 0.0       # _w0
	var weight := 0.0
	var loop := true
	var clamp := false
	var paused := false
	var enabled := true
	var scheduled := false
	func reset() -> void:
		paused = false
		enabled = true
		time = 0.0
	func stop() -> void:
		scheduled = false
		reset()
	func is_running() -> bool:
		return enabled and not paused and time_scale != 0.0 and scheduled


static func data() -> Dictionary:
	if WEAPONS.is_empty():
		WEAPONS = InkData.weapons()
		for id: String in WEAPONS:
			(WEAPONS[id] as Dictionary)["id"] = id
	return WEAPONS


## JS `v || dflt` for numbers (null, 0 and NaN take the default)
static func nz(v: Variant, dflt: float) -> float:
	if v == null:
		return dflt
	if v is bool:
		return 1.0 if v else dflt
	if not (v is float or v is int):
		return dflt
	var f := float(v)
	return dflt if f == 0.0 or is_nan(f) else f


## JS truthiness of a table value
static func truthy(v: Variant) -> bool:
	if v == null:
		return false
	if v is bool:
		return v
	if v is float or v is int:
		return float(v) != 0.0 and not is_nan(float(v))
	if v is String:
		return v != ""
	return true


## the merged row for a class (W.vmClass; cached: do not change the Dictionary it returns)
static func vm_class(cls: String) -> Dictionary:
	if _vmc.has(cls):
		return _vmc[cls]
	var c: Dictionary = VM_CLASS.get(cls, {})
	var b: Dictionary = VM_CLASS.get(c.get("base", ""), {})
	var r: Dictionary = VM_CLASS["rifle"]
	var out := {}
	for k: String in r:
		out[k] = c[k] if c.has(k) else (b[k] if b.has(k) else r[k])
	_vmc[cls] = out
	return out


static func vm_of(def: Dictionary) -> Dictionary:
	return vm_class("revolver" if def.get("action") == "revolver" else str(def.get("cls", "rifle")))


static func new_motion() -> Dictionary:
	return {"swx": 0.0, "swxv": 0.0, "swy": 0.0, "swyv": 0.0, "str": 0.0, "strv": 0.0, "fwd": 0.0, "fwdv": 0.0, "vert": 0.0, "vertv": 0.0, "land": 0.0, "landv": 0.0, "spv": 0.0, "slv": 0.0,
		"by": 0.0, "byv": 0.0, "bp": 0.0, "bpv": 0.0, "br": 0.0, "brv": 0.0, "landq": 0.0, "bobA": 0.0, "ads": 0.0, "adsP": 1.0, "adsDir": -1, "stow": 0.0, "stow0": 0.0, "out": 0.0, "air": 0, "airVy": 0.0, "spr": 0, "sld": 0}


static func mo(s: Dictionary) -> Dictionary:
	if not s.has("vm") or s["vm"] == null:
		s["vm"] = new_motion()
	return s["vm"]


## one semi-implicit step of a spring o[x] (velocity o[v]) toward target; f = [frequency, damping ratio]
static func spr(o: Dictionary, x: String, v: String, target: float, f: Array, h: float) -> void:
	var f0: float = f[0]
	var f1: float = f[1]
	var vel: float = float(o[v]) + (f0 * f0 * (target - float(o[x])) - 2.0 * f1 * f0 * float(o[v])) * h
	o[v] = vel
	o[x] = float(o[x]) + vel * h


## a short dip of the whole viewmodel (VM_TUNE.dip rows): peaks at about the amounts given, then settles
static func bump(s: Dictionary, d: Array, k: float = 1.0) -> void:
	var m := mo(s)
	k *= BUMP_GAIN
	m["byv"] = float(m["byv"]) + float(d[0]) * k
	m["bpv"] = float(m["bpv"]) + float(d[1]) * k
	m["brv"] = float(m["brv"]) + float(d[2]) * k


func _rnd() -> float:
	return rand.call()


func _snd(sound: String, opts: Dictionary = {}) -> void:
	if audio_log != null:
		(audio_log as Array).append([sound, opts])
	if audio_on:
		Sfx.play(sound, opts)


# ---------------- viewmodel: Blender arms rig + weapon meshes from fps-weapons.glb (W.init) ----------------
func _init() -> void:
	data()
	init_viewmodel()


func init_viewmodel() -> void:
	if glb_root != null:
		return
	glb_root = GLB.instantiate()
	add_child(glb_root)
	skel = glb_root.get_node("ARMS_Rig/Skeleton3D")
	_n_bones = skel.get_bone_count()
	for i in _n_bones:
		bone_idx[skel.get_bone_name(i)] = i
		_rest_pos.append(skel.get_bone_rest(i).origin)
		_rest_rot.append(skel.get_bone_rest(i).basis.get_rotation_quaternion())
		_acc_pos.append(Vector3.ZERO)
		_acc_rot.append(Quaternion.IDENTITY)
	_cw_pos.resize(_n_bones)
	_cw_rot.resize(_n_bones)
	# everything except the arms rig starts hidden; guns are moved onto the bones on first use (model())
	for c in glb_root.get_children():
		if c is Node3D and c.name != "ARMS_Rig":
			(c as Node3D).visible = false
	for m in glb_root.find_children("*", "MeshInstance3D", true, false):
		(m as MeshInstance3D).layers = 2
		(m as MeshInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	# W.vmMat / W.vmSkinMat: the arms, melee weapons and held items take the guns' tactical shading
	InkLook.convert(glb_root, "viewmodel")
	for b: String in ["Weapon", "Mag", "HOLD_L"]:
		if not bone_idx.has(b):
			continue
		rest_global[b] = skel.get_bone_global_rest(bone_idx[b])
		var sock := Node3D.new()
		sock.name = "SOCK_" + b
		skel.add_child(sock)
		sock.transform = rest_global[b]
		sockets[b] = sock
	# W.clips: the raw glTF tracks (original keys, LINEAR / STEP as authored), built by tools/build_clips.gd. Godot's
	# importer re-bakes them to linear 30 fps keys, which ramps the stepped tracks: only a fallback here.
	var ap: AnimationPlayer = glb_root.get_node("AnimationPlayer")
	var lib: AnimationLibrary = load(CLIPS_RES) if ResourceLoader.exists(CLIPS_RES) else null
	if lib == null:
		push_warning("InkWeapons: %s is missing (run scripts/weapons/tools/build_clips.gd); using the importer's re-baked clips" % CLIPS_RES)
	var prefix := "ARMS_Rig/Skeleton3D:"
	var names: Array = lib.get_animation_list() if lib != null else Array(ap.get_animation_list())
	for n in names:
		var a: Animation = lib.get_animation(n) if lib != null else ap.get_animation(n)
		var c := Clip.new()
		c.name = n
		c.anim = a
		c.duration = a.length
		for t in a.get_track_count():
			var p := String(a.track_get_path(t))
			if not p.begins_with(prefix):
				continue
			var bi: int = bone_idx.get(p.substr(prefix.length()), -1)
			if bi < 0:
				continue
			match a.track_get_type(t):
				Animation.TYPE_POSITION_3D:
					c.pos.append(bi)
					c.pos.append(t)
				Animation.TYPE_ROTATION_3D:
					c.rot.append(bi)
					c.rot.append(t)
				Animation.TYPE_SCALE_3D:
					c.scl.append(bi)
					c.scl.append(t)
		clips[String(n)] = c
	ap.active = false
	_build_flash()
	# things the support hand holds (frag can for a throw, a shell while loading the pump gun) ride the HOLD_L socket
	if sockets.has("HOLD_L"):
		for n: String in ["Frag", "Shell"]:
			var src: MeshInstance3D = glb_root.get_node_or_null("HELD_" + n)
			if src == null:
				continue
			src.owner = null
			src.get_parent().remove_child(src)
			(sockets["HOLD_L"] as Node3D).add_child(src)
			src.transform = Transform3D.IDENTITY
			if n == "Frag":
				src.scale = Vector3.ONE * 0.75   # read at arm's length right in front of the lens: a little smaller
			src.visible = false
			held[n] = src
	scale = Vector3.ONE * VM_SCALE


# muzzle flash: layered flat comic star (ink rim, amber star, paper core) with side flares and a forward cone, unlit,
# parented to the active weapon's MUZZLE socket; scaled per class, two frames (full, then smaller)
static func _star_pts(n: int, r0: float, r1: float, jit: float) -> PackedVector2Array:
	var pts := PackedVector2Array()
	for i in n * 2:
		var a := float(i) / float(n * 2) * PI * 2.0
		var r := (r1 if i % 2 == 1 else r0) * (1.0 + (jit if i % 4 == 0 else 0.0))
		pts.append(Vector2(cos(a) * r, sin(a) * r))
	return pts


static func _quad_curve(p0: Vector2, c: Vector2, p1: Vector2, out: PackedVector2Array) -> void:
	for k in range(1, 13):   # ShapeGeometry curveSegments = 12
		var t := float(k) / 12.0
		out.append(p0 * (1.0 - t) * (1.0 - t) + c * 2.0 * (1.0 - t) * t + p1 * t * t)


static func _petal_pts() -> PackedVector2Array:
	var pts := PackedVector2Array([Vector2.ZERO])
	_quad_curve(Vector2.ZERO, Vector2(0.07, 0.03), Vector2(0.16, 0.0), pts)
	_quad_curve(Vector2(0.16, 0.0), Vector2(0.07, -0.03), Vector2.ZERO, pts)
	pts.remove_at(pts.size() - 1)   # the closing point
	return pts


# layers: [[points, colour hex, [sx, sy], z, rx, ry, rz], ...] merged into one mesh (vertex colours, drawn in order)
static func _layers(list: Array, priority: int) -> MeshInstance3D:
	var verts := PackedVector3Array()
	var cols := PackedColorArray()
	for L: Array in list:
		var pts: PackedVector2Array = L[0]
		var c := InkLook.rgb(L[1])
		var sc: Array = L[2]
		var z: float = L[3] if L.size() > 3 else 0.0
		var e := Vector3(L[4] if L.size() > 4 else 0.0, L[5] if L.size() > 5 else 0.0, L[6] if L.size() > 6 else 0.0)
		var xf := Transform3D(Basis.from_euler(e, EULER_ORDER_XYZ) * Basis.from_scale(Vector3(sc[0], sc[1], 1.0)), Vector3(0, 0, z))
		var tri := Geometry2D.triangulate_polygon(pts)
		for i in tri:
			verts.append(xf * Vector3(pts[i].x, pts[i].y, 0.0))
			cols.append(Color(c.x, c.y, c.z))
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = verts
	arr[Mesh.ARRAY_COLOR] = cols
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	var mat := ShaderMaterial.new()
	mat.shader = load("res://shaders/weapons/flash.gdshader")
	mat.set_shader_parameter("u_display_out", InkLook.display_buffer)
	mat.render_priority = priority
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	mi.material_override = mat
	mi.layers = 2
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.extra_cull_margin = 4.0
	return mi


func _flash_set(amber: Variant) -> Array:
	var ONE := [1.0, 1.0]
	var pg := _petal_pts()
	var ink: int = InkLook.PAL["ink"]
	var paper: int = InkLook.PAL["paper"]
	var st := _layers([[_star_pts(6, 0.12, 0.058, 0.18), ink, ONE], [_star_pts(6, 0.095, 0.04, 0.18), amber, ONE], [_star_pts(5, 0.05, 0.028, 0.0), paper, ONE]], 12)
	# side flares (rifles, SMGs, snipers, shotguns): two petals out to the sides
	var sd := _layers([[pg, ink, [1.12, 1.7]], [pg, ink, [1.12, 1.7], 0.0, 0.0, 0.0, PI], [pg, amber, ONE], [pg, amber, ONE, 0.0, 0.0, 0.0, PI]], 10)
	# a cone of fire forward along -z (seen edge-on from behind: a short spike)
	var cn := _layers([[pg, ink, [1.5, 2.2], 0.002, 0.0, PI / 2.0, 0.0], [pg, amber, [1.4, 1.5], 0.0, 0.0, PI / 2.0, 0.0]], 11)
	return [st, sd, cn]


func _build_flash() -> void:
	flash = Node3D.new()
	flash.name = "Flash"
	flash_sets["gray"] = _flash_set(InkLook.PAL["amber"])
	# rarity flash sets (Tuned and up): the amber layers in the tier's flash tint (core/gunskins.js FEEL)
	for t: String in ["green", "blue", "purple", "orange"]:
		flash_sets[t] = _flash_set(str(InkGunSkins.FEEL[t]["flash"]))
	for t: String in flash_sets:
		for o: MeshInstance3D in flash_sets[t]:
			o.visible = t == "gray"
			flash.add_child(o)
	flash_star = flash_sets["gray"][0]
	flash_side = flash_sets["gray"][1]
	flash_cone = flash_sets["gray"][2]
	flash.visible = false
	add_child(flash)


func show_held(n: String, on: bool) -> void:
	if held.has(n):
		(held[n] as Node3D).visible = on


func model(id: String) -> Dictionary:
	if models.has(id):
		return models[id]
	var key := "WPN_" + id.to_upper()
	var gun: Node3D = glb_root.get_node_or_null(key)
	if gun == null:
		return {}   # weapon without a Blender model
	var mag: Node3D = glb_root.get_node_or_null(key + "_Mag")
	# meshes are modelled in rig space: they ride the bone with its rest pose cancelled (W.restInv)
	gun.owner = null
	glb_root.remove_child(gun)
	(sockets["Weapon"] as Node3D).add_child(gun)
	gun.transform = (rest_global["Weapon"] as Transform3D).affine_inverse()
	gun.visible = false
	if mag != null:
		# the Mag bone is keyed onto each weapon's MAG socket; the mesh stays in rig orientation at the bone head
		mag.owner = null
		glb_root.remove_child(mag)
		(sockets["Mag"] as Node3D).add_child(mag)
		var r: Transform3D = rest_global["Mag"]
		mag.transform = r.affine_inverse() * Transform3D(Basis.IDENTITY, r.origin)
		mag.visible = false
	var m := {"mesh": gun, "mag": mag, "muzzle": gun.get_node_or_null(key + "_MUZZLE"), "key": id.to_upper(), "id": id, "tier": "", "sight": null}
	models[id] = m
	return m


func set_flash(tier: String) -> void:
	var st: Array = flash_sets.get(tier, flash_sets["gray"])
	if st[0] == flash_star:
		return
	for o: MeshInstance3D in [flash_star, flash_side, flash_cone]:
		o.visible = false
	flash_star = st[0]
	flash_side = st[1]
	flash_cone = st[2]
	flash_star.visible = true


## rarity skin (gunskins.js): checked every frame, so a tier upgrade shows at once
func skin_model(id: String) -> void:
	if not models.has(id) or str((WEAPONS[id] as Dictionary).get("cls")) == "melee":
		return
	var m: Dictionary = models[id]
	var tier: String = tier_of.call(id)
	if m["tier"] == tier:
		return
	m["tier"] = tier
	InkLook.skin_weapon(m["mesh"], id, tier)
	if m["mag"] != null:
		InkLook.skin_weapon(m["mag"], id, tier)
	set_flash(tier)


func show_model(id: String, on: bool) -> void:
	if not models.has(id):
		return
	var m: Dictionary = models[id]
	(m["mesh"] as Node3D).visible = on
	if m["mag"] != null:
		(m["mag"] as Node3D).visible = on
	if on:
		skin_model(id)
	if on and m["muzzle"] != null and str((WEAPONS[id] as Dictionary).get("cls")) != "melee":
		_flash_to(m["muzzle"])


func _flash_to(parent: Node3D) -> void:
	if flash.get_parent() != parent:
		if flash.get_parent() != null:
			flash.get_parent().remove_child(flash)
		parent.add_child(flash)


# ---------------- arm animation (Blender actions <WEAPON>_<Action>) ----------------
func anim(s: Dictionary, name: String, opts: Dictionary = {}) -> void:
	if s["cur"] == null or not models.has(s["cur"]):
		return
	play(str((models[s["cur"]] as Dictionary)["key"]), name, opts)


func _action(clip: Clip, twin: bool) -> Act:
	var k := clip.name + ("#twin" if twin else "")
	if not _actions.has(k):
		var a := Act.new()
		a.clip = clip
		a.twin = twin
		_actions[k] = a
	return _actions[k]


## play <KEY>_<name> on the arms rig (KEY: a gun or a melee weapon); false when there is no such clip.
## opts: once, fade (s), timeScale. Every clip on screen keeps a weight, the new clip eases from the weight it has to
## 1 while the others ease to 0, and the weights always add up to 1 (anim_tick). A loop that is still on screen keeps
## its phase. A once-clip asked for again while it is still on screen starts on a twin action.
func play(key: String, name: String, opts: Dictionary = {}) -> bool:
	if not clips.has(key + "_" + name):
		return false
	var clip: Clip = clips[key + "_" + name]
	var act := _action(clip, false)
	var fade: float = opts.get("fade", VM_TUNE["fade"]["reload"])
	var once: bool = opts.get("once", false)
	var live := acts.has(act) and act.scheduled
	if live and once:
		var twin := _action(clip, true)
		var twin_live := acts.has(twin) and twin.scheduled
		if not twin_live or twin.w < act.w:   # restart whichever shows less
			act = twin
			live = twin_live
	if not live or once:
		act.reset()
	if not live:
		act.w = 0.0
	if not acts.has(act):
		acts.append(act)
	act.enabled = true
	act.paused = false
	act.loop = not once
	act.clamp = once
	act.time_scale = nz(opts.get("timeScale"), 1.0)
	act.scheduled = true
	if not (fade > 0.0) or acts.size() == 1:   # nothing to blend from, or asked to cut
		for a: Act in acts:
			if a != act:
				if a.scheduled:
					a.stop()
				a.w = 0.0
		acts.clear()
		acts.append(act)
		act.w = 1.0
		fade_d = 0.0
	else:
		for a: Act in acts:
			a.w0 = a.w
		fade_t = 0.0
		fade_d = fade
	act.w0 = act.w
	act.weight = act.w
	action = act
	anim_name = name
	anim_once = once
	return true


## ease the clip weights along the running crossfade; clips that reach 0 stop
func anim_tick(dt: float) -> void:
	var k := 1.0
	if fade_d > 0.0:
		fade_t += dt
		k = minf(1.0, fade_t / fade_d)
		k = k * k * (3.0 - 2.0 * k)
		if k >= 1.0:
			fade_d = 0.0
	var i := acts.size() - 1
	while i >= 0:
		var a: Act = acts[i]
		if a == action:
			a.w = a.w0 + (1.0 - a.w0) * k
			a.weight = a.w
		else:
			var w := a.w0 * (1.0 - k)
			if w < 0.001 or not a.scheduled:
				if a.scheduled:
					a.stop()
				a.w = 0.0
				acts[i] = acts[acts.size() - 1]
				acts.pop_back()
			else:
				a.w = w
				a.weight = w
		i -= 1


## THREE.AnimationMixer.update(dt): advance every scheduled action, then blend them onto the bones by weight
## (PropertyMixer: lerp / slerp by weight / cumulative weight in activation order, the rest pose for what is left)
func mixer_update(dt: float) -> void:
	for a: Act in acts:
		if not a.scheduled or not a.enabled:
			continue
		var d := 0.0 if a.paused else dt * a.time_scale
		if d == 0.0:
			continue
		var t := a.time + d
		var dur := a.clip.duration
		if not a.loop:
			if t >= dur:
				t = dur
				if a.clamp:
					a.paused = true
				else:
					a.enabled = false
			elif t < 0.0:
				t = 0.0
				if a.clamp:
					a.paused = true
				else:
					a.enabled = false
			a.time = t
		else:
			if t >= dur or t < 0.0:
				t -= dur * floorf(t / dur)
			a.time = t
	evaluate()


## write the blended pose of the scheduled actions to the skeleton and move the sockets with their bones
func evaluate() -> void:
	_cw_pos.fill(0.0)
	_cw_rot.fill(0.0)
	for a: Act in acts:
		if not a.scheduled or not a.enabled or a.weight <= 0.0:
			continue
		var c := a.clip
		var an := c.anim
		var w := a.weight
		var t := a.time
		var i := 0
		var n := c.pos.size()
		while i < n:
			var b := c.pos[i]
			var v := an.position_track_interpolate(c.pos[i + 1], t)
			var cw := _cw_pos[b]
			if cw == 0.0:
				_acc_pos[b] = v
				_cw_pos[b] = w
			else:
				cw += w
				_acc_pos[b] = _acc_pos[b].lerp(v, w / cw)
				_cw_pos[b] = cw
			i += 2
		i = 0
		n = c.rot.size()
		while i < n:
			var b2 := c.rot[i]
			var q := an.rotation_track_interpolate(c.rot[i + 1], t)
			var cw2 := _cw_rot[b2]
			if cw2 == 0.0:
				_acc_rot[b2] = q
				_cw_rot[b2] = w
			else:
				cw2 += w
				_acc_rot[b2] = _acc_rot[b2].slerp(q, w / cw2)
				_cw_rot[b2] = cw2
			i += 2
	for b in _n_bones:
		var cp := _cw_pos[b]
		if cp <= 0.0:
			skel.set_bone_pose_position(b, _rest_pos[b])
		elif cp < 1.0:
			skel.set_bone_pose_position(b, _acc_pos[b].lerp(_rest_pos[b], 1.0 - cp))
		else:
			skel.set_bone_pose_position(b, _acc_pos[b])
		var cr := _cw_rot[b]
		if cr <= 0.0:
			skel.set_bone_pose_rotation(b, _rest_rot[b])
		elif cr < 1.0:
			skel.set_bone_pose_rotation(b, _acc_rot[b].slerp(_rest_rot[b], 1.0 - cr))
		else:
			skel.set_bone_pose_rotation(b, _acc_rot[b])
	for bn: String in sockets:
		(sockets[bn] as Node3D).transform = skel.get_bone_global_pose(bone_idx[bn])


## the fade into a once-clip: short when the arms are already in the gun's two-hand hold, longer from anywhere else
func fade_near(near: float, far: float) -> float:
	return near if anim_name == "Idle" or anim_name == "Fire" else far


## length (s) of a gun's clip, or dflt when it has none
func clip_len(id: Variant, name: String, dflt: float) -> float:
	if id == null or not models.has(id):
		return dflt
	var k: String = str((models[id] as Dictionary)["key"]) + "_" + name
	return (clips[k] as Clip).duration if clips.has(k) else dflt


func has_clip(id: Variant, name: String) -> bool:
	return id != null and models.has(id) and clips.has(str((models[id] as Dictionary)["key"]) + "_" + name)


# ---------------- state ----------------
## owned: array of weapon ids; fx: upgrade effects
func create(owned: Array, fx: Dictionary = {}) -> Dictionary:
	var s := {"guns": {}, "slots": {}, "cur": null, "state": "idle", "t": 0.0, "next": 0.0, "burst": 0, "sinceShot": 9.0, "shotsInRow": 0,
		"recoilP": 0.0, "recoilY": 0.0, "kickZ": 0.0, "kickZv": 0.0, "kickR": 0.0, "kickRv": 0.0, "swayX": 0.0, "swayY": 0.0, "flashT": 0.0, "reloadT": 0.0, "drawT": 0.0,
		"aim": 0.0, "shoveT": 0.0, "fx": fx, "triggerWas": false, "pending": null, "melee": null, "throwing": null, "combo": 0, "comboT": 9.0,
		"ammo": {"rocket": 0.0}, "pool": {},
		"aimT": 0, "kickL": 0.0, "kickLv": 0.0, "kickS": 0.0, "kickSv": 0.0, "kzT": 0.0, "kzTv": 0.0, "krT": 0.0, "krTv": 0.0, "klT": 0.0, "klTv": 0.0, "ksT": 0.0, "ksTv": 0.0,
		"kickW": VM_CLASS["rifle"]["kickFreq"], "kickD": VM_CLASS["rifle"]["kickDamp"], "vm": new_motion(),
		"sprintK": 0.0, "slideK": 0.0, "_magIn": false, "hidden": false, "flashCls": "", "flashRev": false}
	for id in owned:
		give(s, str(id))
	return s


## guns with a Blender model are playable: hitscan guns and the launchers (fire 'rocket'); not grenades, melee or the
## old RL-1 Canister ('projectile', no model)
func playable(id: String) -> bool:
	if not WEAPONS.has(id):
		return false
	var def: Dictionary = WEAPONS[id]
	if def.get("fire") in ["throw", "melee", "projectile"]:
		return false
	return models.has(id) or glb_root.has_node("WPN_" + id.to_upper())


static func _inf_reserve(def: Dictionary) -> bool:
	var r: Variant = def.get("reserve")
	return r == null or (r is float and is_inf(r)) or (r is String)


## slots are loadout positions: keys 1..n switch between the carried guns in loadout order
func give(s: Dictionary, id: String) -> void:
	if not playable(id) or model(id).is_empty():
		return
	var def: Dictionary = WEAPONS[id]
	var g := {"id": id, "def": def, "mag": mag_size(s, def), "reserve": INF_AMMO if _inf_reserve(def) else reserve_of(def), "pool": ""}
	(s["guns"] as Dictionary)[id] = g
	# guns of one type share one reserve: the gun's reserve reads and writes s.pool[type] (sharePool)
	if not truthy(def.get("ammo")) and not is_inf(float(g["reserve"])):
		var c: String = str(def["cls"])
		if not (s["pool"] as Dictionary).has(c):
			(s["pool"] as Dictionary)[c] = g["reserve"]
		g["pool"] = "pool:" + c
	if truthy(def.get("ammo")):   # launchers: the spare ammo is the shared pool (s.ammo.rocket), not per gun
		var kind: String = str(def["ammo"])
		if not ((s["ammo"] as Dictionary).has(kind) and float(s["ammo"][kind]) >= 0.0):
			(s["ammo"] as Dictionary)[kind] = 0.0
		g["pool"] = "ammo:" + kind
	if slot_of(s, id) < 0:
		var n := 1
		while (s["slots"] as Dictionary).has(n):
			n += 1
		(s["slots"] as Dictionary)[n] = id


## a gun's spare ammo (JS g.reserve: a getter onto the shared pool)
static func get_reserve(s: Dictionary, g: Dictionary) -> float:
	var p: String = g.get("pool", "")
	if p.begins_with("pool:"):
		return float((s["pool"] as Dictionary)[p.substr(5)])
	if p.begins_with("ammo:"):
		return float((s["ammo"] as Dictionary)[p.substr(5)])
	return float(g["reserve"])


static func set_reserve(s: Dictionary, g: Dictionary, v: float) -> void:
	var p: String = g.get("pool", "")
	if p.begins_with("pool:"):
		(s["pool"] as Dictionary)[p.substr(5)] = v
	elif p.begins_with("ammo:"):
		(s["ammo"] as Dictionary)[p.substr(5)] = maxf(0.0, v)
	else:
		g["reserve"] = v


func slot_of(s: Dictionary, id: Variant) -> int:
	for k: int in (s["slots"] as Dictionary):
		if s["slots"][k] == id:
			return k
	return -1


## carry exactly `ids` (in key order). Guns leaving the loadout park their ammo in `bank` and guns joining it take
## theirs back from there, so swapping in the Tab menu never refills a magazine.
func set_loadout(s: Dictionary, ids: Array, bank: Dictionary = {}) -> Dictionary:
	for k: String in (s["guns"] as Dictionary):
		bank[k] = {"mag": s["guns"][k]["mag"], "reserve": get_reserve(s, s["guns"][k])}
	var cur: Variant = s["cur"]
	s["guns"] = {}
	s["slots"] = {}
	for id0 in ids:
		var id := str(id0)
		give(s, id)
		if not (s["guns"] as Dictionary).has(id) or not bank.has(id):
			continue
		var g: Dictionary = s["guns"][id]
		var b: Dictionary = bank[id]
		if modded_def.is_valid():
			g["def"] = modded_def.call(id, g["def"])
		g["mag"] = minf(float(b["mag"]), mag_size(s, g["def"]))   # sized with the gun's attachments
		if truthy((g["def"] as Dictionary).get("ammo")):
			g["_fromBank"] = true
		elif is_inf(float(g["reserve"])):
			g["reserve"] = b["reserve"]
	if cur == null or not (s["guns"] as Dictionary).has(cur):
		var first: Variant = (s["slots"] as Dictionary).get(1)
		s["cur"] = null
		if first != null:
			equip(s, first, true)
		else:
			for k: String in models:
				show_model(k, false)
	return bank


func mag_size(s: Dictionary, def: Dictionary) -> float:
	if truthy(def.get("ammo")):   # a launcher's rolled magazine; no bench / skill bonus
		return float(launcher_mag_of.call(def)) if launcher_mag_of.is_valid() else float(def["mag"])
	var base: float = float(def["mag"])
	var rr: Variant = roll_of.call(str(def.get("id", ""))) if (truthy(def.get("wyrm")) or truthy(def.get("magRange"))) else null   # Wyrmforged / rolled magazine
	if rr != null and truthy((rr as Dictionary).get("mag")):
		base = float(rr["mag"])
		# an extended-mag attachment (core/loot applyMods) sized the plain def's magazine; size it on the rolled one instead
		var mods: Variant = def.get("mods")
		var mm: Variant = (mods as Dictionary).get("mag") if mods is Dictionary else null
		if mm is Dictionary and (mm as Dictionary).get("stats") is Dictionary:
			base = maxf(float(rr["mag"]) + 1.0, roundf(float(rr["mag"]) * (1.0 + float(mm["stats"]["mag"]))))
	var fx: Dictionary = s["fx"]
	var m: float = InkUpgrades.mag_size(base, nz(fx.get("magLevel"), 0.0))
	return ceilf(m * float(fx["magMul"]) - 1e-9) if truthy(fx.get("magMul")) and not is_inf(m) else m   # Overload skill


## player LV 20+: every gun type's spare ammo holds a third more; magazines stay as they are
static func capped(m: float) -> float:
	return m if is_inf(m) or ammo_mul == 1.0 else ceilf(m * ammo_mul - 1e-9)


static func reserve_of(def: Dictionary) -> float:
	return capped(InkLoadout.class_reserve(def))


## refill (respawn) and ammo boxes leave the launchers alone: rocket ammo only comes in rocket crates
func refill(s: Dictionary) -> void:
	for k: String in (s["guns"] as Dictionary):
		var g: Dictionary = s["guns"][k]
		if truthy((g["def"] as Dictionary).get("ammo")):
			continue
		g["mag"] = mag_size(s, g["def"])
		set_reserve(s, g, INF_AMMO if _inf_reserve(g["def"]) else reserve_of(g["def"]))


func add_ammo(s: Dictionary, frac: float) -> void:
	for k: String in (s["guns"] as Dictionary):
		var g: Dictionary = s["guns"][k]
		var r := get_reserve(s, g)
		if not is_inf(r) and not truthy((g["def"] as Dictionary).get("ammo")):
			set_reserve(s, g, minf(InkLoadout.reserve_cap(g["def"], ammo_mul), r + ceilf(reserve_of(g["def"]) * frac)))


## every gun that takes ammo boxes is at its reserve cap (an ammo box would add nothing)
func ammo_full(s: Dictionary) -> bool:
	var view := {}
	for k: String in (s["guns"] as Dictionary):
		var g: Dictionary = (s["guns"][k] as Dictionary).duplicate()
		g["reserve"] = get_reserve(s, s["guns"][k])
		view[k] = g
	return InkLoadout.ammo_full(view, ammo_mul)


func current(s: Dictionary) -> Variant:
	return (s["guns"] as Dictionary).get(s["cur"]) if s["cur"] != null else null


func owned_slots(s: Dictionary) -> Array:
	var a: Array = (s["slots"] as Dictionary).keys()
	a.sort()
	return a


func equip(s: Dictionary, id: Variant, instant: bool = false) -> void:
	if id == null or not (s["guns"] as Dictionary).has(id) or (s["cur"] == id and s["state"] != "holster"):
		return
	var sw: float = nz((s["fx"] as Dictionary).get("swapMul"), 1.0)   # Fast Fingers: quicker holster and draw
	var m := mo(s)
	var T := VM_TUNE
	if s["cur"] != null and not instant:
		# one sequenced move: the gun in hand is lowered out of frame (Holster clip + the procedural stow), then the
		# new one comes up. Asking for another gun while one is already going down only changes what comes up.
		if s["melee"] != null:   # mid-swing: this gun comes out after it
			s["cur"] = id
			s["pending"] = null
			return
		s["pending"] = id
		if s["state"] == "holster":
			return
		if s["state"] == "reload":
			s["_magIn"] = false
			show_held("Shell", false)
		s["state"] = "holster"
		s["t"] = 0.0
		m["stow0"] = m["stow"]
		var ht: float = T["holsterTime"]
		anim(s, "Holster", {"once": true, "fade": fade_near(T["fade"]["holster"], T["fade"]["holsterFar"]), "timeScale": clip_len(s["cur"], "Holster", ht) / (ht * sw)})
		return
	for k: String in models:
		show_model(k, false)
	show_held("Shell", false)
	s["cur"] = id
	s["state"] = "draw"
	s["t"] = 0.0
	s["burst"] = 0
	s["shotsInRow"] = 0
	s["recoilP"] = float(s["recoilP"]) * 0.5
	show_model(id, true)
	if instant:
		s["state"] = "idle"
		m["stow"] = 0.0
		anim(s, "Idle", {"fade": 0.0})
	else:   # starts out of frame
		m["stow"] = 1.0
		var dt0: float = T["drawTime"]
		anim(s, "Draw", {"once": true, "fade": T["fade"]["draw"], "timeScale": clip_len(id, "Draw", dt0) / (dt0 * sw)})
	_snd("draw")


func slot(s: Dictionary, n: int) -> void:
	if (s["slots"] as Dictionary).has(n):
		equip(s, s["slots"][n])


func cycle(s: Dictionary, dir: int) -> void:
	var sl := owned_slots(s)
	if sl.size() < 2:
		return
	var i := sl.find(slot_of(s, s["cur"]))
	slot(s, sl[(i + dir + sl.size()) % sl.size()])


func reload(s: Dictionary) -> void:
	var g0: Variant = current(s)
	if g0 == null or s["state"] != "idle":
		return
	var g: Dictionary = g0
	var def: Dictionary = g["def"]
	if float(g["mag"]) >= mag_size(s, def) or get_reserve(s, g) < nz(def.get("ammoPer"), 1.0):
		return
	s["state"] = "reload"
	s["t"] = 0.0
	s["reloadT"] = float(def["reload"]) * nz((s["fx"] as Dictionary).get("reloadMul"), 1.0)
	s["burst"] = 0
	s["_magIn"] = false
	var shell := truthy(def.get("reloadPerShell"))
	var rc := clip_len(s["cur"], "Reload", 0.0)
	# Fast Fingers rescales the clip
	anim(s, "Reload", {"once": true, "fade": VM_TUNE["fade"]["shellIn"] if shell else fade_near(VM_TUNE["fade"]["reload"], VM_TUNE["fade"]["reloadFar"]), "timeScale": rc / float(s["reloadT"]) if rc > 0.0 else 1.0})
	bump(s, VM_TUNE["dip"]["reload"], vm_of(def)["weight"])
	if shell:
		_snd("magIn", {"pitch": 1.3, "gain": 0.7})
	else:
		_snd("magOut")


func busy(s: Dictionary) -> bool:
	return s["melee"] != null or s["throwing"] != null


# ---------------- melee (V): the gun goes away for one swing of the melee weapon, then comes back ----------------
## V cuts into a reload, a draw or a holster (the swap finishes after the swing); never into another swing or a throw
func melee_ready(s: Dictionary) -> bool:
	return s["melee"] == null and s["throwing"] == null


## id: melee weapon id. Swings chain into a combo (each swing plays the next clip) when V comes again inside the
## weapon's comboWindow. ctx.melee(def, comboIndex, hitNo) is called when a blow lands.
func melee_start(s: Dictionary, id: String) -> bool:
	if not WEAPONS.has(id):
		return false
	var def: Dictionary = WEAPONS[id]
	var m := model(id)
	if m.is_empty() or not melee_ready(s):
		return false
	if s["state"] == "reload":
		s["state"] = "idle"
		s["_magIn"] = false
		show_held("Shell", false)
		bump(s, VM_TUNE["dip"]["cancel"], 0.6)
	if s["state"] == "holster" and s["pending"] != null:   # the swap target comes out after the swing
		s["cur"] = s["pending"]
		s["pending"] = null
	s["state"] = "idle"
	var cl: Array = def["clips"] if def.get("clips") is Array else ["Strike"]
	s["combo"] = (int(s["combo"]) + 1) % cl.size() if float(s["comboT"]) < nz(def.get("comboWindow"), 0.5) else 0
	var cn: String = str(m["key"]) + "_" + str(cl[s["combo"]])
	var rate: float = nz((s["fx"] as Dictionary).get("meleeRate"), 1.0)
	var dur: float = (clips[cn] as Clip).duration if clips.has(cn) else float(def["swing"])
	for k: String in models:
		show_model(k, false)
	show_model(id, true)
	# the arms blend into the swing (hit timing unchanged: the clip runs from its start) with a short dip on top; a
	# viewmodel still lowered from a swap or the last swing comes up with the strike (pose)
	play(str(m["key"]), str(cl[s["combo"]]), {"once": true, "fade": VM_TUNE["fade"]["melee"], "timeScale": dur / (float(def["swing"]) / rate)})
	bump(s, VM_TUNE["dip"]["meleeIn"])
	s["melee"] = {"id": id, "def": def, "t": 0.0, "dur": float(def["swing"]) / rate, "hits": 0, "combo": s["combo"]}
	s["burst"] = 0
	s["aim"] = 0.0
	s["aimT"] = 0
	_snd("shove", {"pitch": 0.7 if id == "eaxe" else (1.35 if id == "dagger" else 1.05), "gain": 1.1})
	return true


func _melee_update(s: Dictionary, dt: float, ctx: Dictionary) -> void:
	var mm: Dictionary = s["melee"]
	mm["t"] = float(mm["t"]) + dt
	var f: float = float(mm["t"]) / float(mm["dur"])
	var d: Dictionary = mm["def"]
	var cb: Callable = ctx.get("melee", Callable())
	if int(mm["hits"]) == 0 and f >= float(d["hit"]):
		mm["hits"] = 1
		if cb.is_valid():
			cb.call(d, mm["combo"], 0)
	if int(mm["hits"]) == 1 and truthy(d.get("hit2")) and f >= float(d["hit2"]):
		mm["hits"] = 2
		if cb.is_valid():
			cb.call(d, mm["combo"], 1)
	if float(mm["t"]) >= float(mm["dur"]):
		s["melee"] = null
		s["comboT"] = 0.0
		show_model(mm["id"], false)
		var cur: Variant = s["cur"]
		s["cur"] = null
		if cur != null:
			equip(s, cur, false)   # the gun is drawn again


# ---------------- grenade (G): the support hand throws a frag can while the gun dips ----------------
## the throw clip is generated per gun (<GUN>_Throw, 0.62 s, release at 52 %): ctx.onThrow() spawns the grenade
func throw_start(s: Dictionary) -> bool:
	if current(s) == null or s["melee"] != null or s["throwing"] != null or s["state"] == "holster":
		return false
	if s["state"] == "draw":
		s["state"] = "idle"
	var cancel: bool = s["state"] == "reload"
	if cancel:
		s["state"] = "idle"
		s["_magIn"] = false
		show_held("Shell", false)
	var key: String = (models[s["cur"]] as Dictionary)["key"]
	# the frag shows at 16 % of the clip, so the blend in stays shorter than that
	play(key, "Throw", {"once": true, "fade": fade_near(VM_TUNE["fade"]["throwNear"], VM_TUNE["fade"]["throwFar"])})
	bump(s, VM_TUNE["dip"]["cancel"] if cancel else VM_TUNE["dip"]["throwIn"], 0.7 if cancel else 1.0)
	s["throwing"] = {"t": 0.0, "dur": (clips[key + "_Throw"] as Clip).duration if clips.has(key + "_Throw") else 0.62, "released": false}
	s["burst"] = 0
	return true


func _throw_update(s: Dictionary, dt: float, ctx: Dictionary) -> void:
	var th: Dictionary = s["throwing"]
	th["t"] = float(th["t"]) + dt
	var f: float = float(th["t"]) / float(th["dur"])
	show_held("Frag", f >= THROW_SHOW and not th["released"])
	if not th["released"] and f >= THROW_RELEASE:
		th["released"] = true
		show_held("Frag", false)
		var cb: Callable = ctx.get("onThrow", Callable())
		if cb.is_valid():
			cb.call()
		_snd("shove", {"pitch": 1.4, "gain": 0.8})
	if float(th["t"]) >= float(th["dur"]):
		s["throwing"] = null


## Epic (purple) and Legendary (orange) pistols and shotguns are tuned up: a faster fire rate; shotguns also fire more
## pellets (damage per pellet unchanged) in a wider cone. {rate, pellets, spread} multipliers.
func tier_mods(d: Variant) -> Dictionary:
	var out := {"rate": 1.0, "pellets": 1.0, "spread": 1.0}
	if not (d is Dictionary) or not (d["cls"] in ["pistol", "shotgun"]):
		return out
	var m: Variant = TIER_MODS.get(tier_of.call(str(d["id"])))
	if m == null:
		return out
	out["rate"] = m["rate"]
	if d["cls"] == "shotgun":
		out["pellets"] = m["pellets"]
		out["spread"] = m["spread"]
	return out


## spread cone half-angle (deg) right now
func spread(s: Dictionary, player: Dictionary) -> float:
	var g: Variant = current(s)
	if g == null:
		return 0.0
	var d: Dictionary = g["def"]
	var base: float = float(d["spreadAim"] if float(s["aim"]) > 0.5 else d["spreadHip"]) * nz((s["fx"] as Dictionary).get("spreadMul"), 1.0) * float(tier_mods(d)["spread"])
	if truthy(player.get("moving")):
		base *= 1.5
	if not truthy(player.get("onGround")):
		base *= 2.0
	if float(s["sinceShot"]) > 0.4:
		base *= 0.25
	else:
		base *= 1.0 + minf(6.0, float(s["shotsInRow"])) * 0.05
	return base


## the fire-kick springs: each shot pushes the slow return springs (k?T, tuned per class), which swing back to rest
## with a little overshoot, and the gun (kick?) snaps onto them. Sub-stepped (one long frame must not blow them up).
static func _kick_springs(s: Dictionary, dt: float) -> void:
	var kdt := minf(dt, 0.1)
	var kW: float = s["kickW"]
	var kD: float = s["kickD"]
	var kw := kW * kW
	var kc := 2.0 * kD * kW
	var ks: Array = VM_TUNE["kickSnap"]
	var ksw: float = float(ks[0]) * float(ks[0])
	var ksc: float = 2.0 * float(ks[1]) * float(ks[0])
	var sn := maxi(1, ceili(kdt / 0.008))
	var sh := kdt / float(sn)
	var kzT: float = s["kzT"]; var kzTv: float = s["kzTv"]; var kickZ: float = s["kickZ"]; var kickZv: float = s["kickZv"]
	var krT: float = s["krT"]; var krTv: float = s["krTv"]; var kickR: float = s["kickR"]; var kickRv: float = s["kickRv"]
	var klT: float = s["klT"]; var klTv: float = s["klTv"]; var kickL: float = s["kickL"]; var kickLv: float = s["kickLv"]
	var ksT: float = s["ksT"]; var ksTv: float = s["ksTv"]; var kickS: float = s["kickS"]; var kickSv: float = s["kickSv"]
	for si in sn:
		kzTv -= (kw * kzT + kc * kzTv) * sh; kzT += kzTv * sh; kickZv += (ksw * (kzT - kickZ) - ksc * kickZv) * sh; kickZ += kickZv * sh
		krTv -= (kw * krT + kc * krTv) * sh; krT += krTv * sh; kickRv += (ksw * (krT - kickR) - ksc * kickRv) * sh; kickR += kickRv * sh
		klTv -= (kw * klT + kc * klTv) * sh; klT += klTv * sh; kickLv += (ksw * (klT - kickL) - ksc * kickLv) * sh; kickL += kickLv * sh
		ksTv -= (kw * ksT + kc * ksTv) * sh; ksT += ksTv * sh; kickSv += (ksw * (ksT - kickS) - ksc * kickSv) * sh; kickS += kickSv * sh
	s["kzT"] = kzT; s["kzTv"] = kzTv; s["kickZ"] = kickZ; s["kickZv"] = kickZv
	s["krT"] = krT; s["krTv"] = krTv; s["kickR"] = kickR; s["kickRv"] = kickRv
	s["klT"] = klT; s["klTv"] = klTv; s["kickL"] = kickL; s["kickLv"] = kickLv
	s["ksT"] = ksT; s["ksTv"] = ksTv; s["kickS"] = kickS; s["kickSv"] = kickSv


func update(s: Dictionary, dt: float, ctx: Dictionary) -> void:
	var g0: Variant = current(s)
	var p: Dictionary = ctx["player"]
	var inp: Dictionary = ctx["input"]
	var fx: Dictionary = s["fx"]
	s["t"] = float(s["t"]) + dt
	s["sinceShot"] = float(s["sinceShot"]) + dt
	s["next"] = float(s["next"]) - dt
	s["flashT"] = float(s["flashT"]) - dt
	s["shoveT"] = float(s["shoveT"]) - dt
	# recoil recovery: 12 deg/s, faster for small kicks so a single shot settles in ~0.18 s
	if float(s["sinceShot"]) > 0.06:
		var rate := maxf(12.0 * D2R, absf(float(s["recoilP"])) / 0.18)
		s["recoilP"] = maxf(0.0, float(s["recoilP"]) - rate * dt)
		s["recoilY"] = float(s["recoilY"]) * maxf(0.0, 1.0 - dt / 0.18 * 2.5)
		if float(s["sinceShot"]) > 0.3:
			s["shotsInRow"] = 0
	_kick_springs(s, dt)
	s["comboT"] = float(s["comboT"]) + dt
	if s["melee"] != null:
		_melee_update(s, dt, ctx)
		p["aiming"] = false
		s["aimT"] = 0
		s["aim"] = maxf(0.0, float(s["aim"]) - dt * 14.0)
		return
	if s["throwing"] != null:
		_throw_update(s, dt, ctx)
	var want_aim: bool = truthy(inp.get("aim")) and s["state"] != "reload" and not truthy(p.get("sprinting")) and s["throwing"] == null
	s["aimT"] = 1 if want_aim else 0   # pose eases the gun to the sights from this; s.aim stays the gameplay value (zoom, spread)
	s["aim"] = float(s["aim"]) + ((1.0 if want_aim else 0.0) - float(s["aim"])) * minf(1.0, dt * 14.0)
	p["aiming"] = float(s["aim"]) > 0.5
	if g0 == null:
		return
	var g: Dictionary = g0
	var d: Dictionary = g["def"]
	p["weaponMoveMul"] = nz(d.get("moveMul"), 1.0)
	var swap: float = nz(fx.get("swapMul"), 1.0)
	match s["state"]:
		"holster":
			if float(s["t"]) >= float(VM_TUNE["holsterTime"]) * swap:
				var nid: Variant = s["pending"]
				s["pending"] = null
				show_model(s["cur"], false)
				s["cur"] = null
				equip(s, nid, false)
			return
		"draw":
			if float(s["t"]) >= float(VM_TUNE["drawTime"]) * swap:   # the gun settles into the hands
				s["state"] = "idle"
				bump(s, VM_TUNE["dip"]["drawEnd"], vm_of(d)["weight"])
			return
		"reload":
			var rt: float = s["reloadT"]
			var stay := true
			if truthy(d.get("reloadPerShell")):
				# one shell per cycle (the clip loops); fire with a shell in the tube stops loading
				show_held("Shell", float(s["t"]) >= rt * 0.22 and float(s["t"]) < rt * 0.72)
				if truthy(inp.get("firePressed")) and float(g["mag"]) > 0.0:
					s["state"] = "idle"
					show_held("Shell", false)
					bump(s, VM_TUNE["dip"]["cancel"], 0.5)
					stay = false
				else:
					if float(s["t"]) >= rt:
						g["mag"] = float(g["mag"]) + 1.0
						var r1 := get_reserve(s, g)
						if not is_inf(r1):
							set_reserve(s, g, r1 - 1.0)
						_snd("magIn", {"pitch": 1.3, "gain": 0.7})
						show_held("Shell", false)
						if float(g["mag"]) < mag_size(s, d) and get_reserve(s, g) > 0.0:
							s["t"] = 0.0
							anim(s, "Reload", {"once": true, "fade": VM_TUNE["fade"]["shell"], "timeScale": clip_len(s["cur"], "Reload", rt) / rt})
						else:
							s["state"] = "idle"
							_snd("slide")
					return
			if stay:
				if float(s["t"]) >= rt * 0.55 and not s["_magIn"]:
					s["_magIn"] = true
					_snd("magIn")
				if float(s["t"]) >= rt:
					s["_magIn"] = false
					var per: float = nz(d.get("ammoPer"), 1.0)   # a Murmur salvo takes 2 rockets
					var need: float = mag_size(s, d) - float(g["mag"])
					var res := get_reserve(s, g)
					var take: float = minf(need, floorf(res / per))
					g["mag"] = float(g["mag"]) + take
					if not is_inf(res):
						set_reserve(s, g, res - take * per)
					s["state"] = "idle"
					_snd("slide")
				return
	if truthy(p.get("sprinting")) or s["throwing"] != null:
		s["burst"] = 0
		return
	var trig: bool = truthy(inp.get("fire")) if d["fire"] == "auto" else truthy(inp.get("firePressed"))
	var rm: float = nz(fx.get("rateMul"), 1.0) * float(tier_mods(d)["rate"])   # Rapid skill + Epic / Legendary pistols and shotguns
	var gap: float = nz(d.get("burstGap"), 60.0 / float(d["rpm"]))
	if int(s["burst"]) > 0 and float(s["next"]) <= 0.0:
		_fire(s, g, ctx)
		s["burst"] = int(s["burst"]) - 1
		s["next"] = (gap if int(s["burst"]) > 0 else maxf(0.0, float(d["cycle"]) - (nz(d.get("burst"), 0.0) - 1.0) * gap)) / rm
		return
	if trig and float(s["next"]) <= 0.0 and int(s["burst"]) == 0:
		if float(g["mag"]) <= 0.0:
			if truthy(inp.get("firePressed")):
				_snd("dry")
			reload(s)
			return
		if nz(d.get("burst"), 0.0) > 1.0:
			s["burst"] = int(d["burst"])
			s["next"] = 0.0
			_fire(s, g, ctx)
			s["burst"] = int(s["burst"]) - 1
			s["next"] = gap / rm
		else:
			_fire(s, g, ctx)
			s["next"] = nz(d.get("cycle"), 60.0 / float(d["rpm"])) / rm


func _fire(s: Dictionary, g: Dictionary, ctx: Dictionary) -> void:
	if float(g["mag"]) <= 0.0:
		s["burst"] = 0
		return
	var d: Dictionary = g["def"]
	var p: Dictionary = ctx["player"]
	var cam: Node3D = ctx.get("cam")
	var fx: Dictionary = s["fx"]
	# Torpedo (endgame): the last round of a magazine, fired with 1 left, is a torpedo; guns and rocket launchers, not grenades
	var torp: Callable = ctx.get("torpedo", Callable())
	var torpedo: bool = float(g["mag"]) == 1.0 and truthy(fx.get("torpedo")) and d["cls"] != "grenade" and d["cls"] != "melee" and torp.is_valid()
	g["mag"] = float(g["mag"]) - 1.0
	var sp := spread(s, p) * D2R
	s["sinceShot"] = 0.0
	s["shotsInRow"] = int(s["shotsInRow"]) + 1
	var basis := cam.global_transform.basis if cam != null else Basis.IDENTITY
	var org := cam.global_position if cam != null else Vector3.ZERO
	var fwd := -basis.z
	var right := basis.x
	var up := basis.y
	var rocket: Callable = ctx.get("rocket", Callable())
	if torpedo:
		torp.call(d, cam, sp)   # launchers.gd flies the torpedo
	elif d["fire"] == "rocket" and rocket.is_valid():
		rocket.call(d, cam, sp)   # launchers: launchers.gd flies the rockets
	else:
		var shoot: Callable = ctx.get("shoot", Callable())
		var np := roundi(nz(d.get("pellets"), 1.0) * float(tier_mods(d)["pellets"]))
		for k in np:
			var a := _rnd() * PI * 2.0
			var r := sqrt(_rnd()) * tan(sp)
			var dir := (fwd + right * (cos(a) * r) + up * (sin(a) * r)).normalized()
			if shoot.is_valid():
				shoot.call(org, dir, d, k)
	# recoil: climbs over the first 6 shots of auto weapons
	var rmul: float = nz(fx.get("recoilMul"), 1.0)
	var climb: float = 0.55 + 0.45 * minf(1.0, float(int(s["shotsInRow"]) - 1) / 5.0) if d["fire"] == "auto" else 1.0
	var rec: float = float(d["recoil"]) * rmul * climb * (0.75 if float(s["aim"]) > 0.5 else 1.0)
	s["recoilP"] = float(s["recoilP"]) + rec * D2R
	s["recoilY"] = float(s["recoilY"]) + (_rnd() * 2.0 - 1.0) * nz(d.get("recoilH"), 0.0) * rmul * D2R
	# viewmodel kick, shaped per class (VM_CLASS kick*; a revolver, def.action, has its own heavier row): a push back
	# and a muzzle flip onto the return springs plus a random roll and side push. Auto fire starts at 55 % and builds
	# with the recoil climb.
	var rev: bool = d.get("action") == "revolver"
	var vc := vm_of(d)
	var km: float = climb * minf(1.25, rmul)
	var cap: float = VM_TUNE["kickCap"]
	var kB: float = vc["kickBack"]
	var kP: float = vc["kickPitch"]
	var kR: float = vc["kickRoll"]
	var kS: float = vc["kickSide"]
	s["kzT"] = minf(float(s["kzT"]) + kB * km, kB * cap)
	s["krT"] = minf(float(s["krT"]) + kP * km, kP * cap)
	var sgn := -1.0 if _rnd() < 0.5 else 1.0
	s["klT"] = float(s["klT"]) + sgn * (0.4 + 0.6 * _rnd()) * kR * km
	sgn = -1.0 if _rnd() < 0.5 else 1.0
	s["ksT"] = float(s["ksT"]) + sgn * (0.4 + 0.6 * _rnd()) * kS * km
	s["klT"] = clampf(float(s["klT"]), -kR * 2.0, kR * 2.0)
	s["ksT"] = clampf(float(s["ksT"]), -kS * 2.0, kS * 2.0)
	s["kickW"] = vc["kickFreq"]
	s["kickD"] = vc["kickDamp"]
	s["flashT"] = 0.055
	s["flashCls"] = "handcannon" if d["id"] == "handcannon" else d["cls"]
	s["flashRev"] = rev
	# the Fire clip: a short blend from the two-hand hold (and from the last shot's clip: see play), a longer one when
	# the shot cuts into a sprint, slide or shell reload
	anim(s, "Fire", {"once": true, "fade": fade_near(VM_TUNE["fade"]["fire"], VM_TUNE["fade"]["fireFar"])})
	if boom_on_fire.is_valid():
		boom_on_fire.call(s, d)   # shell casing from the EJECT socket, muzzle smoke
	# layered shot per class; heavier guns pitch down, light ones up (+/-4% random per shot); rarer guns a touch deeper
	# and punchier, Epic / Legendary with a bright ring on top (core/gunskins.js FEEL)
	var snd: Array = FIRE_SND.get(d["id"], FIRE_SND.get(d["cls"], ["gun", 1.0]))
	var feel: Dictionary = InkGunSkins.feel(tier_of.call(str(d["id"])))
	_snd(str(snd[0]), {"pitch": float(snd[1]) * float(feel["pitch"]) * (1.0 + (_rnd() * 0.08 - 0.04)), "gain": float(feel["gain"])})
	if truthy(feel.get("ring")):
		_snd("pip", {"pitch": 1.9 + _rnd() * 0.1, "gain": float(feel["ring"])})
	var on_fire: Callable = ctx.get("onFire", Callable())
	if on_fire.is_valid():
		on_fire.call(d)


## quick shove with V when no melee weapon is equipped (20 damage)
func shove(s: Dictionary) -> bool:
	if float(s["shoveT"]) > 0.0:
		return false
	s["shoveT"] = 0.5
	s["kzT"] = float(s["kzT"]) + float(VM_TUNE["shove"][0])   # the gun punches forward on the kick springs
	s["krT"] = float(s["krT"]) + float(VM_TUNE["shove"][1])
	return true


## world-space muzzle point approximation for tracers
static func muzzle_world(cam: Node3D) -> Vector3:
	var b := cam.global_transform.basis
	return cam.global_position + b.x * 0.16 + b.y * -0.13 + -b.z * 0.55


# ---------------- viewmodel placement ----------------
func sight_of(id: String) -> Variant:
	if not models.has(id):
		return null
	var m: Dictionary = models[id]
	if m["sight"] == null:
		# scoped weapons aim through the eyepiece; everything else along the iron / red-dot sight line
		var mesh: Node3D = m["mesh"]
		var sk: Node3D = mesh.get_node_or_null("WPN_" + str(m["key"]) + "_SCOPE")
		if sk == null:
			sk = mesh.get_node_or_null("WPN_" + str(m["key"]) + "_SIGHT")
		m["sight"] = sk.position if sk != null else DEFAULT_SIGHT.get((WEAPONS[id] as Dictionary)["cls"], DEFAULT_SIGHT["rifle"])
	return m["sight"]


## Place the viewmodel for this frame: lookDX / lookDY (pixels this frame) for sway, player for bob / sprint / jump,
## t the clock for idle life. The arm clips give the poses (play); on top the root gets, all on damped springs or
## eased blends: look sway with overshoot and roll, strafe lean, start / stop inertia, a distance-phased walk bob,
## jump lag with a float at the apex, a landing push, the aim-down-sights blend (exact on the sight point, rotations
## about the sight while aimed), the fire-kick springs (stepped in update), short dips that cover clip changes and
## the stow that takes the viewmodel out of frame for a swap. dt <= 0 is a frozen review frame: the settled pose.
func pose(s: Dictionary, dt: float, player: Dictionary, look_dx: float, look_dy: float, head_bob: bool, t: float) -> void:
	pose_step(s, dt, player, look_dx, look_dy)
	pose_place(s, dt, player, head_bob, t)


## the first half of W.pose: events, springs, aim / stow blends (the motion state s.vm)
func pose_step(s: Dictionary, dt: float, player: Dictionary, look_dx: float, look_dy: float) -> void:
	var g: Variant = current(s)
	var T := VM_TUNE
	var vc: Dictionary = vm_of(g["def"]) if g != null else vm_class("rifle")
	var m := mo(s)
	var wg: float = vc["weight"]
	if s["melee"] != null:
		g = null   # melee swing: the arms play the swing clip; no gun handling, no flash
	var live := dt > 0.0
	var vx: float = player.get("vx", 0.0)
	var vz: float = player.get("vz", 0.0)
	var vy: float = player.get("vy", 0.0)
	var yaw: float = player.get("yaw", 0.0)
	var hs := Vector2(vx, vz).length()
	var cy := cos(yaw)
	var sy := sin(yaw)
	var right := vx * cy - vz * sy   # local velocity (m/s)
	var ahead := -(vx * sy + vz * cy)
	var ground: bool = truthy(player.get("onGround"))
	var sprinting: bool = truthy(player.get("sprinting"))
	var sliding: bool = truthy(player.get("sliding"))
	var move_t := minf(1.0, hs / 6.0) if ground and not sliding else 0.0
	var sw: float = nz((s["fx"] as Dictionary).get("swapMul"), 1.0)
	var u := 0.0
	if not live:
		# frozen frame: every spring at rest, the blends on their targets
		for k: String in ["swx", "swxv", "swy", "swyv", "str", "strv", "fwd", "fwdv", "vert", "vertv", "land", "landv", "spv", "slv", "by", "byv", "bp", "bpv", "br", "brv", "landq", "stow", "out"]:
			m[k] = 0.0
		m["bobA"] = move_t
		m["ads"] = float(s["aim"])
		m["adsP"] = 1.0
		m["adsDir"] = 1 if float(s["aim"]) > 0.5 else -1
		m["air"] = 0
		m["spr"] = 1 if sprinting else 0
		m["sld"] = 1 if sliding else 0
		return
	# events: landing (one push, scaled by how fast the player came down), sprint and slide entries
	if ground and int(m["air"]) != 0 and -float(m["airVy"]) > float(T["landMin"]):
		m["landq"] = float(m["landq"]) + minf(T["landMaxV"], -float(m["airVy"]) * float(T["landGain"])) * wg
	u = float(m["landq"]) * minf(1.0, dt * float(T["landRate"]))
	m["landq"] = float(m["landq"]) - u
	m["landv"] = float(m["landv"]) - u
	if not ground:
		m["airVy"] = vy
	m["air"] = 0 if ground else 1
	if sprinting != (int(m["spr"]) != 0):   # anticipation dip, settle
		m["spr"] = 1 if sprinting else 0
		if s["melee"] == null:
			bump(s, T["dip"]["sprintIn"] if sprinting else T["dip"]["sprintOut"], wg)
	if sliding != (int(m["sld"]) != 0):
		m["sld"] = 1 if sliding else 0
		if sliding:
			bump(s, T["dip"]["slideIn"], wg)
	# spring targets
	var lx := clampf(-look_dx / dt * float(T["swayGain"]), -float(T["swayMaxX"]), float(T["swayMaxX"]))
	var ly := clampf(look_dy / dt * float(T["swayGain"]), -float(T["swayMaxY"]), float(T["swayMaxY"]))
	var vT := clampf(-vy * float(T["vertGain"]), -float(T["vertMax"]), float(T["vertMax"]))
	if not ground:
		vT += float(T["apexFloat"]) * maxf(0.0, 1.0 - absf(vy) / float(T["apexSpeed"]))   # weightless at the top of a jump
	var sT := clampf(right / 6.0, -1.5, 1.5)
	var fT := clampf(ahead / 6.0, -1.5, 1.5)
	var n := mini(4, maxi(1, ceili(dt / 0.0167)))
	var h := minf(dt, 0.066) / float(n)
	var spf: Array = T["sprint"]
	var slf: Array = T["slide"]
	var sp0: float = spf[0]
	var sp1: float = spf[1]
	var sl0: float = slf[0]
	var sl1: float = slf[1]
	for i in n:
		spr(m, "swx", "swxv", lx, T["sway"], h)
		spr(m, "swy", "swyv", ly, T["sway"], h)
		spr(m, "str", "strv", sT, T["strafe"], h)
		spr(m, "fwd", "fwdv", fT, T["move"], h)
		spr(m, "vert", "vertv", vT * wg, T["vert"], h)
		spr(m, "land", "landv", 0.0, T["land"], h)
		spr(m, "by", "byv", 0.0, T["bump"], h)
		spr(m, "bp", "bpv", 0.0, T["bump"], h)
		spr(m, "br", "brv", 0.0, T["bump"], h)
		m["spv"] = float(m["spv"]) + (sp0 * sp0 * ((1.0 if sprinting else 0.0) - float(s["sprintK"])) - 2.0 * sp1 * sp0 * float(m["spv"])) * h
		s["sprintK"] = float(s["sprintK"]) + float(m["spv"]) * h
		m["slv"] = float(m["slv"]) + (sl0 * sl0 * ((1.0 if sliding else 0.0) - float(s["slideK"])) - 2.0 * sl1 * sl0 * float(m["slv"])) * h
		s["slideK"] = float(s["slideK"]) + float(m["slv"]) * h
	m["bobA"] = float(m["bobA"]) + (move_t - float(m["bobA"])) * minf(1.0, dt * float(T["bobEase"]))   # bob amplitude eases
	# aim: eased each way along 1 - (1 - p^1.5)^3; a change of mind picks up from where the gun is
	var dir := 1 if (int(s["aimT"]) != 0 and g != null) else -1
	if dir != int(m["adsDir"]):
		m["adsDir"] = dir
		m["adsP"] = pow(1.0 - pow(maxf(0.0, (1.0 - float(m["ads"])) if dir > 0 else float(m["ads"])), 1.0 / 3.0), 2.0 / 3.0)
	if float(m["adsP"]) < 1.0:
		m["adsP"] = minf(1.0, float(m["adsP"]) + dt / float(vc["adsIn"] if dir > 0 else vc["adsOut"]))
		u = 1.0 - float(m["adsP"]) * sqrt(float(m["adsP"]))
		u = u * u * u
		m["ads"] = 1.0 - u if dir > 0 else u
	# stow (1 = lowered): rises over a holster and falls over a draw; out (1 = dropped away): rises over the tail of a
	# melee swing. The weapon in hand always leaves before the next one arrives and no model swap is seen.
	m["out"] = 0.0
	if s["melee"] != null:
		var md: Dictionary = s["melee"]["def"]
		var f0 := minf(0.92, maxf(T["meleeOut"], nz(md.get("hit2"), nz(md.get("hit"), 0.0)) + 0.12))
		var fm: float = float(s["melee"]["t"]) / float(s["melee"]["dur"])
		if fm > f0:
			u = minf(1.0, (fm - f0) / (1.0 - f0))
			m["out"] = u * u
		m["stow"] = float(m["stow"]) - float(m["stow"]) * minf(1.0, dt * float(T["stowRise"]))
	elif s["state"] == "holster" and g != null:
		u = minf(1.0, float(s["t"]) / (float(T["holsterTime"]) * sw))
		m["stow"] = float(m["stow0"]) + (1.0 - float(m["stow0"])) * u * u
	elif s["state"] == "draw" and g != null:
		u = 1.0 - minf(1.0, float(s["t"]) / (float(T["drawTime"]) * sw))
		m["stow"] = minf(float(m["stow"]), u * u * u)
	else:
		m["stow"] = float(m["stow"]) - float(m["stow"]) * minf(1.0, dt * float(T["stowRise"]))


## the second half of W.pose: the root transform from the motion state, the arm clips, the flash
func pose_place(s: Dictionary, dt: float, player: Dictionary, head_bob: bool, t: float, run_clips: bool = true) -> void:
	var g: Variant = current(s)
	var T := VM_TUNE
	var vc: Dictionary = vm_of(g["def"]) if g != null else vm_class("rifle")
	var m := mo(s)
	var wg: float = vc["weight"]
	if s["melee"] != null:
		g = null
	var live := dt > 0.0
	var sprinting: bool = truthy(player.get("sprinting"))
	var sliding: bool = truthy(player.get("sliding"))
	var bob_t: float = nz(player.get("bobT"), 0.0)
	var u := 0.0
	var e: float = m["ads"]
	var hip := 1.0 - e
	var keep := 1.0 - e * (1.0 - float(vc["adsKeep"]))
	var half := 1.0 - e * 0.5
	var sk := clampf(float(s["sprintK"]), 0.0, 1.25)
	var sl := maxf(0.0, float(s["slideK"]))
	var x: float = (0.13 if portrait else 0.19) + float(vc["hipX"])
	var y: float = -0.13 + float(vc["hipY"])
	var z: float = -0.5 + float(vc["hipZ"])
	var rx := 0.0
	var ry := 0.06 * hip
	var rz := 0.0
	# aim down sights: blend toward the pose that puts the sight point on the screen centre
	var sp: Variant = sight_of(g["id"]) if (g != null and e > 0.0005) else null
	if sp != null:
		var spv: Vector3 = sp
		x += (-spv.x * VM_SCALE - x) * e
		y += (-spv.y * VM_SCALE - y) * e
		z += (-nz((g["def"] as Dictionary).get("adsDist"), vc["ads"]) - spv.z * VM_SCALE - z) * e   # adsDist: a mounted scope's eye relief
		u = 4.0 * e * hip   # the gun rolls and dips a little on its way up and down
		rz += float(vc["adsRoll"]) * u
		y -= float(vc["adsDip"]) * u
	# walk cycle, phase = distance moved: side sway and roll once per two steps, bounce and nod once per step (the
	# bounce trails the footfall a little: weight); bigger at sprint, nearly gone while aimed
	var amt: float = (1.0 if head_bob else 0.6) * float(m["bobA"]) * float(vc["bob"]) * (1.0 + (float(vc["sprintBob"]) - 1.0) * sk) * keep
	var ph := bob_t
	var p2 := 2.0 * ph - float(T["bobLag"])
	x += sin(ph) * float(T["bobX"]) * amt
	y -= (0.5 + 0.5 * cos(p2)) * float(T["bobY"]) * amt
	rx += sin(p2) * float(T["bobPitch"]) * amt
	ry += cos(ph) * float(T["bobYaw"]) * amt
	rz += sin(ph) * float(T["bobRoll"]) * amt * (1.0 + (float(vc["sprintRoll"]) - 1.0) * sk)
	# idle life: breathing plus slow micro-sway, sines with no common period; calmer on the move, none on the sights
	var il: float = float(T["idle"]) * hip * (1.0 - 0.5 * float(m["bobA"]))
	x += (sin(t * 0.83 + 1.3) * 0.0011 + sin(t * 1.37 + 0.4) * 0.0006) * il
	y += (sin(t * 1.55) * 0.0026 + sin(t * 0.61 + 2.1) * 0.0009) * il
	rx += (sin(t * 1.55 + 1.0) * 0.0038 + sin(t * 0.43 + 3.0) * 0.0015) * il
	ry += sin(t * 0.71 + 0.8) * 0.0022 * il
	rz += sin(t * 0.47 + 0.5) * 0.0035 * il
	# inertia: strafe lean, start / stop lag, jump lag and landing
	var mstr: float = m["str"]
	var mfwd: float = m["fwd"]
	var mvert: float = m["vert"]
	var mland: float = m["land"]
	x -= mstr * float(T["strafeX"]) * keep
	rz -= mstr * float(T["strafeRoll"]) * (0.3 + 0.7 * hip)
	z += mfwd * float(T["moveZ"]) * keep * wg
	y -= absf(mfwd) * float(T["moveY"]) * keep
	rx -= mfwd * float(T["movePitch"]) * hip
	y += (mvert + mland) * half
	rx += (mvert * float(T["vertPitch"]) + mland * float(T["landPitch"])) * half
	rz += mland * float(T["landRoll"]) * half
	# look sway
	var swx: float = m["swx"]
	var swy: float = m["swy"]
	u = 1.0 - e * (1.0 - float(T["adsSwayPos"]))
	x += swx * u
	y += swy * u
	u = 1.0 - e * (1.0 - float(T["adsSwayRot"]))
	ry += swx * float(T["swayYaw"]) * u
	rx += swy * float(T["swayPitch"]) * u
	rz += swx * float(T["swayRoll"]) * u
	# slide carry: the Slide action plus a small lean into the slide on top; procedural only for a weapon without a
	# Slide action. Aiming while sliding keeps the two-hand hold (no Slide clip under the sights).
	var slide_clip: bool = g != null and has_clip(g["id"], "Slide")
	if not slide_clip:
		rz += 0.5 * sl
		x -= 0.03 * sl
		y -= 0.035 * sl
	else:
		rz += 0.05 * sl * hip
		y -= 0.008 * sl * hip
		rx -= 0.02 * sl * hip
	# cover dips and the stow
	y += float(m["by"]) * half
	rx += float(m["bp"]) * half
	rz += float(m["br"]) * half
	u = float(m["stow"]) * float(vc["stow"])
	x += float(T["stowX"]) * u
	y += float(T["stowY"]) * u
	z += float(T["stowZ"]) * u
	rx += float(T["stowPitch"]) * u
	rz += float(T["stowRoll"]) * u
	u = m["out"]
	y += float(T["meleeDropY"]) * u
	rx += float(T["meleeDropPitch"]) * u
	rz += float(T["meleeDropRoll"]) * u
	# arm animation: once-clips (draw, fire, reload, holster) fall back to the Idle / Sprint / Slide loop
	if run_clips and (g != null or s["melee"] != null):
		if g != null:
			var want := "Slide" if (sliding and slide_clip and float(s["aim"]) < 0.5) else ("Sprint" if sprinting else "Idle")
			var from := anim_name
			var is_busy := anim_once and action != null and action.is_running()
			if not is_busy and from != want and s["state"] != "holster":
				var fd: float
				if want == "Slide":
					fd = T["fade"]["slideIn"]
				elif from == "Slide":
					fd = T["fade"]["slideOut"]
				elif want == "Sprint":
					fd = vc["fade"]
				elif from == "Sprint":
					fd = float(vc["fade"]) * float(T["fade"]["sprintOut"])
				else:
					fd = T["fade"]["loop"]
				anim(s, want, {"fade": fd})
			var la := action
			if live and la != null and not anim_once:
				# the sprint loop is phased by the distance run (two steps a loop), so the arms keep step with the bob
				# and the footfalls at any speed; the idle loop's speed wanders so its 2 s cycle never reads as a loop
				if anim_name == "Sprint":
					u = bob_t * 0.15915494
					la.time_scale = 0.0
					la.time = (u - floorf(u)) * la.clip.duration
				elif anim_name == "Idle":
					la.time_scale = 1.0 + float(T["idleClipDrift"]) * sin(t * 0.37)
		if live:
			anim_tick(dt)
		mixer_update(dt)
	# fire kick (springs stepped in update): back and down into the shoulder, muzzle flip, roll, side push
	var kz: float = s["kickZ"]
	var ksd: float = s["kickS"]
	z += kz * half
	y -= kz * float(vc["kickDrop"]) * hip
	rx += float(s["kickR"]) * (1.0 - e * 0.4)
	rz += float(s["kickL"]) * half
	x += ksd * (1.0 - e * 0.7)
	ry += ksd * float(T["kickYaw"]) * hip
	var pos := Vector3(x, y, z)
	var bas := Basis.from_euler(Vector3(rx, ry, rz), EULER_ORDER_XYZ)   # three.js Euler XYZ = Rx * Ry * Rz
	# while aimed the root turns about the sight point, so roll, kick and sway never take the sight off the centre
	if sp != null:
		var piv: Vector3 = (sp as Vector3) * VM_SCALE
		pos += (piv - bas * piv) * e
	transform = Transform3D(bas * Basis.from_scale(Vector3.ONE * VM_SCALE), pos)
	visible = (g != null or s["melee"] != null) and not truthy(s.get("hidden"))
	if g != null:
		skin_model(s["cur"])
	if g == null:
		flash.visible = false
	else:
		flash.visible = float(s["flashT"]) > 0.0 and float(s["aim"]) < 0.3   # never over the sights when aiming
		if flash.visible:
			var cls: String = s["flashCls"] if truthy(s.get("flashCls")) else str(g["def"]["cls"])
			var big := 1.0 if float(s["flashT"]) > 0.028 else 0.62   # frame 1 full, frame 2 smaller
			var rot := _rnd() * 6.28
			var fs: float = float(FLASH_SCALE.get(cls, 1.0)) * (0.85 + _rnd() * 0.4) * big * (REV_FLASH if truthy(s.get("flashRev")) else 1.0)
			set_flash_pose(rot, fs, FLASH_SIDE.has(cls), -rot + (_rnd() - 0.5) * 0.3, big == 1.0)   # flares stay level


## W.flash for one frame (pose_place draws the random values; the bench feeds dumped ones)
func set_flash_pose(rot_z: float, fs: float, side: bool, side_rot: float, cone: bool) -> void:
	flash.position = Vector3(0, 0, -0.03)
	flash.rotation = Vector3(0, 0, rot_z)
	flash.scale = Vector3.ONE * fs
	flash_side.visible = side
	flash_side.rotation = Vector3(0, 0, side_rot)
	flash_cone.visible = cone


## three.js Euler (XYZ order) of the root, as IB.Weapons.vmRoot.rotation reads (tests compare against the page)
func root_euler() -> Vector3:
	return transform.basis.orthonormalized().get_euler(EULER_ORDER_XYZ)
