class_name InkThumbs
extends Node
## Port of Inkbolt src/ui/thumbs.js (IB.Thumbs): item pictures for the field kit. The REAL gun and gear meshes
## (assets/models/fps-weapons.glb, fps-gear.glb) with the ink look, rendered side on by an orthographic camera into a
## transparent picture with a thick comic ink contour, cropped to the drawing. Cached per key.
##   InkThumbs.pic(kind, id)   Texture2D when cached, else null; the picture is then drawn in the background (one every
##                             few frames) and `drawn(key)` fires (InkThumbs.node().drawn.connect(...))
##   InkThumbs.url(kind, id)   the cached Texture2D or null (thumbs.js T.url: the data URL)
##   InkThumbs.key(kind, id)   'gun:<id>' | 'gear:<id>'
## kind 'gun': WPN_<ID> + its magazine, muzzle to the right ('<id>@<tier>': that tier's rarity skin and layer meshes).
## kind 'gear': shield ('shield.epic': that rarity's own cell, InkLoot.model_of), grip, scope, acid / shock / blast /
## void / muzzle, mag, armor.
## Pipeline (same steps as thumbs.js): 840 x 420 render (SS = 2, no MSAA) -> 420 x 210 box filter -> ink contour of
## 3 px (16 copies on a circle + one at (0, 4)) -> crop to alpha > 8 with a 3 px margin.

signal drawn(key: String)

const W := 420
const H := 210
const SS := 2
const GEAR_NODE := {"shield": "GEAR_ShieldCell", "grip": "GEAR_Grip", "scope": "GEAR_Scope", "acid": "GEAR_Acid", "shock": "GEAR_Shock",
	"blast": "GEAR_Blast", "void": "GEAR_Void", "muzzle": "GEAR_Acid", "mag": "GEAR_Mag", "armor": "GEAR_Vest"}
const VIEW := {
	"shield": {"yaw": -0.6, "pitch": 0.0, "tilt": -0.5, "pad": 1.18, "outline": 0.02, "ink": 3},
	"armor": {"yaw": -0.55, "pitch": 0.22, "pad": 1.18, "outline": 0.02, "ink": 3},
	"mag": {"yaw": -0.75, "pitch": 0.3, "pad": 1.18, "outline": 0.02, "ink": 3},
	"def": {"yaw": -0.5, "pitch": 0.3, "pad": 1.15, "outline": 0.016, "ink": 3},
}
const GUN_VIEW := {"yaw": -0.22, "pitch": 0.1, "pad": 1.06, "outline": 0.012, "ink": 3}
## the key light of the thumbnail scene (thumbs.js setup(): DirectionalLight at (0.6, 0.9, 0.5), white, 1.0)
const KEY_LIGHT := Vector3(0.6, 0.9, 0.5)

static var cache := {}            # key -> Texture2D | null (no model)
static var _node: InkThumbs
static var _models := {}          # "weapons" | "gear" -> instantiated GLB root (kept out of the tree)
static var _mats := {}

var _queue: Array = []
var _job := {}                    # the picture in the pipeline
var _vp3: SubViewport
var _cam: Camera3D
var _top: Node3D
var _root3: Node3D
var _vp_small: SubViewport
var _vp_ink: SubViewport
var _ink_mat: ShaderMaterial


static func node() -> InkThumbs:
	if is_instance_valid(_node):
		return _node
	var tree := Engine.get_main_loop() as SceneTree
	if tree == null or tree.root == null:
		return null
	_node = InkThumbs.new()
	_node.name = "InkThumbs"
	tree.root.add_child.call_deferred(_node)
	return _node


static func key(kind: String, id: String) -> String:
	return ("gun:" if kind == "gun" else "gear:") + id


static func url(kind: String, id: String) -> Texture2D:
	return cache.get(key(kind, id))


## thumbs.js T.pic: the cached picture, or null while it is being drawn (callers show their fallback glyph)
static func pic(kind: String, id: String) -> Texture2D:
	var k := key(kind, id)
	if cache.has(k):
		return cache[k]
	var n := node()
	if n != null and not n._queue.has(k) and n._job.get("k", "") != k:
		if parts(kind, id).is_empty():
			cache[k] = null
		else:
			n._queue.append(k)
	return null


static func busy() -> bool:
	return is_instance_valid(_node) and (not _node._queue.is_empty() or not _node._job.is_empty())


static func _model(fam: String) -> Node:
	if not _models.has(fam):
		var ps: PackedScene = load("res://assets/models/fps-%s.glb" % fam)
		_models[fam] = ps.instantiate() if ps != null else null
	return _models[fam]


static func _mesh(fam: String, name: String) -> MeshInstance3D:
	var m := _model(fam)
	if m == null:
		return null
	var n := m.find_child(name, true, false)
	return n as MeshInstance3D


## thumbs.js material(fam) / GunSkins.material(gid, tier, uni): a private copy carrying the thumbnail's own outline
## set (uInk #15121C, uOutBase per picture, uOutK 0) and its key light, so level changes never touch it.
static func _material(kind: String, gid: String, tier: String) -> ShaderMaterial:
	var mk := kind + "|" + gid + "|" + tier
	if _mats.has(mk):
		return _mats[mk]
	var src: ShaderMaterial
	if kind == "skin":
		src = InkLook.gun_material(gid, tier, "world")
	else:   # R.toonMaterial({uni, map: palette[fam], baked: BAKED[fam] || 0}): the classic toon ramp
		src = InkLook.toon_material({"map": InkLook.palette(gid), "baked": InkLook.BAKED.get(gid, 0.0) if gid == "weapons" else 0.0})
	var mat: ShaderMaterial = src.duplicate()
	mat.set_shader_parameter("u_ink", InkLook.rgb(0x15121C))
	mat.set_shader_parameter("u_out_px", 0.0)
	mat.set_shader_parameter("u_out_max", 1.0e6)
	mat.set_shader_parameter("u_hull_k", 1.0)
	mat.set_shader_parameter("u_cloak", 0.0)
	mat.set_shader_parameter("u_display_out", false)
	mat.set_shader_parameter("u_fog_on", false)
	mat.set_shader_parameter("u_view_light", false)
	mat.set_shader_parameter("u_light_dir", KEY_LIGHT.normalized())
	mat.set_shader_parameter("u_light_color", Vector3.ONE)
	mat.set_shader_parameter("u_grid_on", 0.0)
	mat.set_shader_parameter("u_time", 0.0)
	_mats[mk] = mat
	return mat


## thumbs.js parts(kind, id): {fam, skin, list: [{mesh, pos}], view} or {} when there is no model
static func parts(kind: String, id: String) -> Dictionary:
	if kind == "gun":
		var at := id.find("@")
		var gid := id.substr(0, at) if at > 0 else id
		var tier := id.substr(at + 1) if at > 0 else "gray"
		var k := "WPN_" + gid.to_upper()
		var gun := _mesh("weapons", k)
		if gun == null:
			return {}
		var list: Array = [{"mesh": gun.mesh, "pos": Vector3.ZERO}]
		var sock := gun.find_child(k + "_MAG", false, false) as Node3D
		var mag := _mesh("weapons", k + "_Mag")
		if mag != null and sock != null:
			list.append({"mesh": mag.mesh, "pos": sock.position})
		# that tier's extra parts (GunSkins.layerNames): *_L<tiers> children of the gun and of the magazine
		for c in gun.get_children():
			if c is MeshInstance3D and InkLook.layer_on(String(c.name), tier) and String(c.name).contains("_L"):
				list.append({"mesh": (c as MeshInstance3D).mesh, "pos": Vector3.ZERO})
		if sock != null and mag != null:
			for c in mag.get_children():
				if c is MeshInstance3D and InkLook.layer_on(String(c.name), tier) and String(c.name).contains("_L"):
					list.append({"mesh": (c as MeshInstance3D).mesh, "pos": sock.position})
		var def: Dictionary = InkData.weapons().get(gid, {})
		var melee: bool = def.get("cls", "") == "melee" or def.is_empty()
		return {"fam": "weapons", "skin": "" if melee else gid, "tier": tier, "list": list, "view": GUN_VIEW}
	var dot := id.find(".")
	var type := id.substr(0, dot) if dot > 0 else id
	var n: String = GEAR_NODE.get(type, "")
	if dot > 0:
		var mn := InkLoot.model_of({"type": type, "rarity": id.substr(dot + 1)})
		if mn != "" and _mesh("gear", mn) != null:
			n = mn
	if n == "" or _mesh("gear", n) == null:
		return {}
	var gl: Array = [{"mesh": _mesh("gear", n).mesh, "pos": Vector3.ZERO}]
	var glow := _mesh("gear", n + "_Glow")   # muzzle cans: the glass core
	if glow != null:
		gl.append({"mesh": glow.mesh, "pos": Vector3.ZERO})
	return {"fam": "gear", "skin": "", "tier": "gray", "list": gl, "view": VIEW.get(type, VIEW["def"])}


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	_vp3 = SubViewport.new()
	_vp3.size = Vector2i(W * SS, H * SS)
	_vp3.transparent_bg = true
	_vp3.own_world_3d = true
	_vp3.msaa_3d = Viewport.MSAA_DISABLED
	_vp3.screen_space_aa = Viewport.SCREEN_SPACE_AA_DISABLED
	_vp3.use_taa = false
	_vp3.positional_shadow_atlas_size = 0
	_vp3.render_target_update_mode = SubViewport.UPDATE_DISABLED
	add_child(_vp3)
	var env := Environment.new()
	env.background_mode = Environment.BG_CLEAR_COLOR
	env.ambient_light_source = Environment.AMBIENT_SOURCE_DISABLED
	env.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	var we := WorldEnvironment.new()
	we.environment = env
	_vp3.add_child(we)
	_cam = Camera3D.new()
	_cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	_cam.near = 0.01
	_cam.far = 20.0
	_vp3.add_child(_cam)
	_top = Node3D.new()
	_vp3.add_child(_top)
	_root3 = Node3D.new()
	_top.add_child(_root3)
	_vp_small = _stage(_vp3.get_texture(), "thumb_small")
	_vp_ink = _stage(_vp_small.get_texture(), "thumb_ink")
	_ink_mat = (_vp_ink.get_child(0) as ColorRect).material


func _stage(src: Texture2D, shader_name: String) -> SubViewport:
	var vp := SubViewport.new()
	vp.size = Vector2i(W, H)
	vp.transparent_bg = true
	vp.disable_3d = true
	vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
	add_child(vp)
	var r := ColorRect.new()
	r.size = Vector2(W, H)
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/ui/%s.gdshader" % shader_name)
	m.set_shader_parameter("u_src" if shader_name == "thumb_small" else "u_small", src)
	r.material = m
	vp.add_child(r)
	return vp


func _process(_dt: float) -> void:
	if _job.is_empty():
		while not _queue.is_empty() and _job.is_empty():
			var k: String = _queue.pop_front()
			if cache.has(k):
				continue
			var i := k.find(":")
			var p := parts(k.substr(0, i), k.substr(i + 1))
			if p.is_empty():
				cache[k] = null
				continue
			_shoot(p)
			_job = {"k": k, "step": 0, "ink": float(p["view"]["ink"])}
		return
	_job["step"] = int(_job["step"]) + 1
	match int(_job["step"]):
		1:
			_vp_small.render_target_update_mode = SubViewport.UPDATE_ONCE
		2:
			_ink_mat.set_shader_parameter("u_ink", _job["ink"])
			_vp_ink.render_target_update_mode = SubViewport.UPDATE_ONCE
		4:
			var k: String = _job["k"]
			var img := _vp_ink.get_texture().get_image()
			cache[k] = _crop(img)
			_job = {}
			for c in _root3.get_children():
				c.queue_free()
			drawn.emit(k)


## thumbs.js shoot(): place the parts, frame them, set the outline width, render once
func _shoot(p: Dictionary) -> void:
	for c in _root3.get_children():
		_root3.remove_child(c)
		c.queue_free()
	var view: Dictionary = p["view"]
	var mat := _material("skin", p["skin"], p["tier"]) if p["skin"] != "" else _material("toon", p["fam"], "")
	# root.rotation.set(pitch, yaw, 0, 'YXZ'); tilt: a turn about Z of the parent (leans the top toward the camera)
	_root3.transform = Transform3D(Basis.from_euler(Vector3(float(view.get("pitch", 0.0)), float(view.get("yaw", 0.0)), 0.0), EULER_ORDER_YXZ), Vector3.ZERO)
	_top.transform = Transform3D(Basis(Vector3(0, 0, 1), float(view.get("tilt", 0.0))), Vector3.ZERO)
	var box := AABB()
	var first := true
	for part: Dictionary in p["list"]:
		var mi := MeshInstance3D.new()
		mi.mesh = part["mesh"]
		mi.material_override = mat
		mi.position = part["pos"]
		mi.extra_cull_margin = 16384.0   # frustumCulled = false
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		_root3.add_child(mi)
		# Box3.setFromObject: the geometry's bounding box moved by the world matrix (the box of its 8 corners)
		var b: AABB = (_top.transform * _root3.transform * mi.transform) * mi.mesh.get_aabb()
		box = b if first else box.merge(b)
		first = false
	var c := box.get_center()
	var s := box.size
	var aspect := float(W) / float(H)
	var pad: float = view.get("pad", 1.1)
	var hw: float = maxf(s.z / 2.0, s.y / 2.0 * aspect) * pad
	var hh := hw / aspect
	# camera on +X looking down -X: screen right is -Z (the muzzle), up is +Y
	_cam.size = hh * 2.0
	_cam.keep_aspect = Camera3D.KEEP_HEIGHT
	_cam.transform = Transform3D(Basis.IDENTITY, Vector3(c.x + 5.0, c.y, c.z)).looking_at(c, Vector3.UP)
	# uni.uOutBase = outline * max(s.y, s.z). MEASURED in Inkbolt's own pictures: every gear picture (grip, mag, cans,
	# vest, shield cells) shows the modelled shell only (its size equals this render with a zero shell width to the
	# pixel; with the width applied it comes out 7 to 15 px larger), while guns and melee weapons carry the width.
	var ob: float = float(view.get("outline", 0.012)) * maxf(s.y, s.z)
	mat.set_shader_parameter("u_out_base", 0.0 if p["fam"] == "gear" else ob)
	_vp3.render_target_update_mode = SubViewport.UPDATE_ONCE


## thumbs.js toUrl(): crop to the pixels with alpha > 8, 3 px margin
static func _crop(img: Image) -> Texture2D:
	if img == null:
		return null
	img.convert(Image.FORMAT_RGBA8)
	var w := img.get_width()
	var h := img.get_height()
	var d := img.get_data()
	var x0 := w
	var y0 := h
	var x1 := -1
	var y1 := -1
	for y in h:
		var row := y * w * 4 + 3
		var any := false
		for x in w:
			if d[row + x * 4] > 8:
				any = true
				if x < x0:
					x0 = x
				break
		if not any:
			continue
		for x in range(w - 1, -1, -1):
			if d[row + x * 4] > 8:
				if x > x1:
					x1 = x
				break
		if y < y0:
			y0 = y
		y1 = y
	if x1 < 0:
		return null
	var m := 3
	x0 = maxi(0, x0 - m)
	y0 = maxi(0, y0 - m)
	x1 = mini(w - 1, x1 + m)
	y1 = mini(h - 1, y1 + m)
	var out := img.get_region(Rect2i(x0, y0, x1 - x0 + 1, y1 - y0 + 1))
	return ImageTexture.create_from_image(out)
