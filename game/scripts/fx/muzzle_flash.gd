class_name MuzzleFlash
extends Node3D
## Port of the player gun's muzzle flash of Inkbolt src/game/weapons.js (W.flash): a layered flat comic star (ink rim,
## amber star, paper core) with side flares and a forward cone, unlit, never depth tested, parented to the active
## weapon's MUZZLE socket; scaled per class, two frames (full, then smaller), a random roll each frame.
## Kept with the effects so the viewmodel code can drop it in:
##   var mf := MuzzleFlash.new(); muzzle_socket.add_child(mf)      # one for the viewmodel
##   mf.set_tier("purple")                                          # the amber layers in the gun's rarity flash tint
##   mf.tick(flash_t, cls, revolver, aim)                           # every frame; flash_t = 0.055 on a shot, counted down
## cls: the weapon class ('handcannon' for that gun); aim 0..1 (never shown over the sights).

const FLASH_SCALE := {"pistol": 0.95, "smg": 1.0, "rifle": 1.2, "sniper": 1.55, "shotgun": 1.7, "rocket": 1.4, "handcannon": 1.45}
const FLASH_SIDE := {"smg": true, "rifle": true, "sniper": true, "shotgun": true}
const REV_FLASH := 1.35   # revolver shots: the flash is this much bigger on top of FLASH_SCALE
const FLASH_T := 0.055

var star: MeshInstance3D
var side: MeshInstance3D
var cone: MeshInstance3D
var tier := ""
static var _mat9: ShaderMaterial
static var _mat10: ShaderMaterial
static var _sets := {}


func _init() -> void:
	star = MeshInstance3D.new()
	side = MeshInstance3D.new()
	cone = MeshInstance3D.new()
	if _mat9 == null:
		_mat9 = FxAssets.material("fx_flat_overlay", {}, false, 9)
		_mat10 = FxAssets.material("fx_flat_overlay", {}, false, 10)
	star.material_override = _mat10
	side.material_override = _mat9
	cone.material_override = _mat9
	for m: MeshInstance3D in [side, cone, star]:
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		m.custom_aabb = AABB(Vector3(-1, -1, -1), Vector3(2, 2, 2))
		add_child(m)
	visible = false
	set_tier("gray")


# THREE.Shape star: n points, radii r0 / r1, every other outer point pushed out by jit
static func _star(n: int, r0: float, r1: float, jit: float) -> PackedVector2Array:
	var pts := PackedVector2Array()
	for i in n * 2:
		var a := float(i) / (n * 2) * PI * 2.0
		var r := (r1 if i % 2 else r0) * (1.0 + (jit if i % 4 == 0 else 0.0))
		pts.append(Vector2(cos(a) * r, sin(a) * r))
	return pts


# the petal: moveTo(0, 0) quadraticCurveTo(0.07, 0.03, 0.16, 0) quadraticCurveTo(0.07, -0.03, 0, 0), 12 divisions a curve
static func _petal() -> PackedVector2Array:
	var pts := PackedVector2Array()
	var a := Vector2(0, 0)
	var b := Vector2(0.16, 0)
	for i in 12:
		var t := i / 12.0
		pts.append(a.lerp(Vector2(0.07, 0.03), t).lerp(Vector2(0.07, 0.03).lerp(b, t), t))
	for i in 12:
		var t2 := i / 12.0
		pts.append(b.lerp(Vector2(0.07, -0.03), t2).lerp(Vector2(0.07, -0.03).lerp(a, t2), t2))
	return pts


# weapons.js layers(list): flat shapes merged into one mesh, vertex coloured, drawn in list order.
# each layer: [points, colour, Vector2 scale, z, Vector3 euler]
static func _layers(list: Array) -> ArrayMesh:
	var verts := PackedVector3Array()
	var cols := PackedColorArray()
	for L: Array in list:
		var pts: PackedVector2Array = L[0]
		var c := InkLook.rgb(L[1])
		var col := Color(c.x, c.y, c.z)
		var sc: Vector2 = L[2]
		var e: Vector3 = L[4] if L.size() > 4 else Vector3.ZERO
		var xf := Transform3D((Basis.from_euler(e, EULER_ORDER_XYZ) * Basis.from_scale(Vector3(sc.x, sc.y, 1.0))), Vector3(0, 0, L[3] if L.size() > 3 else 0.0))
		var ctr := Vector2.ZERO
		for p in pts:
			ctr += p
		ctr /= pts.size()
		for i in pts.size():
			var p0 := pts[i]
			var p1 := pts[(i + 1) % pts.size()]
			verts.append(xf * Vector3(ctr.x, ctr.y, 0)); verts.append(xf * Vector3(p0.x, p0.y, 0)); verts.append(xf * Vector3(p1.x, p1.y, 0))
			cols.append(col); cols.append(col); cols.append(col)
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = verts
	arr[Mesh.ARRAY_COLOR] = cols
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	return m


## the flash set of a rarity tier (Tuned and up: the amber layers in the tier's flash tint, core/gunskins.js FEEL)
func set_tier(t: String) -> void:
	if t == "":
		t = "gray"
	if t == tier:
		return
	tier = t
	if not _sets.has(t):
		var tc: Variant = InkLook.PAL["amber"] if t == "gray" else str(InkGunSkins.feel(t)["flash"])
		var ink: int = InkLook.PAL["ink"]
		var pg := _petal()
		var ONE := Vector2.ONE
		_sets[t] = [
			_layers([[_star(6, 0.12, 0.058, 0.18), ink, ONE], [_star(6, 0.095, 0.04, 0.18), tc, ONE], [_star(5, 0.05, 0.028, 0.0), InkLook.PAL["paper"], ONE]]),
			_layers([[pg, ink, Vector2(1.12, 1.7)], [pg, ink, Vector2(1.12, 1.7), 0.0, Vector3(0, 0, PI)], [pg, tc, ONE], [pg, tc, ONE, 0.0, Vector3(0, 0, PI)]]),
			_layers([[pg, ink, Vector2(1.5, 2.2), 0.002, Vector3(0, PI / 2.0, 0)], [pg, tc, Vector2(1.4, 1.5), 0.0, Vector3(0, PI / 2.0, 0)]]),
		]
	var s: Array = _sets[t]
	star.mesh = s[0]
	side.mesh = s[1]
	cone.mesh = s[2]


## weapons.js update: W.flash.visible = s.flashT > 0 && s.aim < 0.3, then the frame's random roll and size
func tick(flash_t: float, cls: String, revolver := false, aim := 0.0) -> void:
	visible = flash_t > 0.0 and aim < 0.3   # never over the sights when aiming
	if not visible:
		return
	var big := 1.0 if flash_t > 0.028 else 0.62   # frame 1 full, frame 2 smaller
	position = Vector3(0, 0, -0.03)
	rotation.z = FxRand.r() * 6.28
	var fs: float = float(FLASH_SCALE.get(cls, 1.0)) * (0.85 + FxRand.r() * 0.4) * big * (REV_FLASH if revolver else 1.0)
	scale = Vector3(fs, fs, fs)
	side.visible = FLASH_SIDE.has(cls)
	side.rotation.z = -rotation.z + (FxRand.r() - 0.5) * 0.3   # flares stay level
	cone.visible = big == 1.0
