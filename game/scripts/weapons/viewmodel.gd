extends Node3D
## First-person arms + guns from Inkbolt's fps-weapons.glb (ARMS_Rig, 41 bones, <WEAPON>_<Action> clips).
## Child of the player camera. Port of Inkbolt game/weapons.js W.init / model / pose (simplified).

const GLB := preload("res://assets/models/fps-weapons.glb")
const VM_SCALE := 0.85
const HIP := Vector3(0.19, -0.13, -0.5)
const ADS_DIST := {"pistol": 0.34, "smg": 0.27, "rifle": 0.29, "sniper": 0.13, "shotgun": 0.29, "rocket": 0.29}
const DEFAULT_SIGHT := {"pistol": Vector3(0, 0.055, -0.06), "smg": Vector3(0, 0.075, -0.1), "rifle": Vector3(0, 0.085, -0.1), "sniper": Vector3(0, 0.1, -0.1)}

var root: Node3D
var skel: Skeleton3D
var anim: AnimationPlayer
var weapon_att: BoneAttachment3D
var mag_att: BoneAttachment3D
var models := {}          # id -> {mesh, mag, muzzle, sight, key}
var current := ""
var ads := 0.0            # 0 hip .. 1 aimed (set by the weapon system)
var kick := 0.0           # recoil spring
var bob_t := 0.0
var sway := Vector2.ZERO


func _ready() -> void:
	root = GLB.instantiate()
	add_child(root)
	scale = Vector3.ONE * VM_SCALE
	position = HIP
	skel = root.get_node("ARMS_Rig/Skeleton3D")
	anim = root.get_node("AnimationPlayer")
	weapon_att = _attach("Weapon")
	mag_att = _attach("Mag")
	# Everything except the arms rig starts hidden; guns are moved onto the bones on first use.
	for c in root.get_children():
		if c is Node3D and c.name != "ARMS_Rig":
			(c as Node3D).visible = false
	_layer(root)
	# Inkbolt look (weapons.js W.vmMat / W.vmSkinMat): tactical viewmodel material on the arms, held items and melee
	# weapons; each gun takes its skin in model().
	InkLook.convert(root, "viewmodel")


func _attach(bone: String) -> BoneAttachment3D:
	var b := BoneAttachment3D.new()
	b.bone_name = bone
	skel.add_child(b)
	return b


func _layer(n: Node) -> void:
	# Viewmodel draws on its own layer so it never clips into walls (see player camera setup).
	for m in n.find_children("*", "MeshInstance3D", true, false):
		(m as MeshInstance3D).layers = 2
		(m as MeshInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF


func _rest_global(bone: String) -> Transform3D:
	return skel.get_bone_global_rest(skel.find_bone(bone))


func model(id: String) -> Dictionary:
	if models.has(id):
		return models[id]
	var key := "WPN_" + id.to_upper()
	if not root.has_node(key):
		return {}
	var gun: Node3D = root.get_node(key)
	var mag: Node3D = root.get_node(key + "_Mag") if root.has_node(key + "_Mag") else null
	# Meshes are modelled in rig space: ride the bone, cancelling its rest pose (Inkbolt: restInv).
	gun.owner = null
	gun.reparent(weapon_att, false)
	gun.transform = _rest_global("Weapon").affine_inverse()
	if mag:
		mag.owner = null
		mag.reparent(mag_att, false)
		var r := _rest_global("Mag")
		mag.transform = r.affine_inverse() * Transform3D(Basis(), r.origin)
	# Gun skin material + rarity layer meshes (L5 / L45 / L345) of the tier (Inkbolt gunskins.js GS.dress).
	InkLook.skin_weapon(root, id, "gray")
	var muzzle: Node3D = gun.get_node_or_null(key + "_MUZZLE")
	var sight_n: Node3D = gun.get_node_or_null(key + "_SCOPE")
	if sight_n == null:
		sight_n = gun.get_node_or_null(key + "_SIGHT")
	var m := {"mesh": gun, "mag": mag, "muzzle": muzzle, "sight_node": sight_n, "key": id.to_upper()}
	models[id] = m
	return m


func show_weapon(id: String) -> void:
	for k in models:
		var mm: Dictionary = models[k]
		(mm.mesh as Node3D).visible = false
		if mm.mag:
			(mm.mag as Node3D).visible = false
	current = id
	var m := model(id)
	if m.is_empty():
		return
	(m.mesh as Node3D).visible = true
	if m.mag:
		(m.mag as Node3D).visible = true
	play("Draw", true)


## Rarity tier of a gun in the hands ("gray", "green", "blue", "purple", "orange"): skin material and layer meshes.
func set_tier(id: String, tier: String) -> void:
	if not model(id).is_empty():
		InkLook.skin_weapon(root, id, tier)


## Play <KEY>_<action>. Returns false when the clip does not exist.
func play(action: String, once := false, speed := 1.0) -> bool:
	if current == "":
		return false
	var clip := current.to_upper() + "_" + action
	if not anim.has_animation(clip):
		return false
	if once or anim.current_animation != clip:
		anim.play(clip, 0.08, speed)
		if once:
			anim.seek(0.0, true)
	return true


func clip_length(action: String) -> float:
	var clip := current.to_upper() + "_" + action
	return anim.get_animation(clip).length if anim.has_animation(clip) else 0.0


func muzzle_global() -> Vector3:
	var m: Dictionary = models.get(current, {})
	if m.is_empty() or m.muzzle == null:
		return global_position
	return (m.muzzle as Node3D).global_position


## Per-frame placement: hip/ADS blend, walk bob, look sway, recoil kick.
func pose(dt: float, cls: String, move_speed: float, look_delta: Vector2) -> void:
	bob_t += dt * clamp(move_speed / 8.5, 0.0, 1.6) * 9.0
	sway = sway.lerp(look_delta * 0.0006, clamp(dt * 10.0, 0.0, 1.0))
	kick = move_toward(kick, 0.0, dt * 6.0)
	var hip := HIP
	var target := hip
	var m: Dictionary = models.get(current, {})
	if ads > 0.001 and not m.is_empty():
		var sp: Vector3 = DEFAULT_SIGHT.get(cls, DEFAULT_SIGHT.rifle)
		if m.sight_node:
			sp = (m.sight_node as Node3D).position
		var ads_pos := Vector3(-sp.x * VM_SCALE, -sp.y * VM_SCALE, -ADS_DIST.get(cls, 0.29) - sp.z * VM_SCALE)
		target = hip.lerp(ads_pos, ads)
	var bob: float = (1.0 - ads * 0.9) * clamp(move_speed / 8.5, 0.0, 1.4)
	target += Vector3(sin(bob_t) * 0.006 * bob, -abs(cos(bob_t)) * 0.008 * bob, kick * 0.05)
	target += Vector3(-sway.x, sway.y, 0) * (1.0 - ads * 0.8)
	position = target
	rotation = Vector3(kick * 0.08, 0.06 * (1.0 - ads), -sway.x * 2.0)


func add_kick(amount: float) -> void:
	kick = min(kick + amount, 1.5)
