class_name FxAssets
extends RefCounted
## Shared assets of the effect port: the canvas-drawn textures of Inkbolt's effect files (dumped from the running
## game by scripts/bench/fx_ref_assets.js into assets/textures/fx: same pixels), the code-built meshes of boom.js
## (IB.Geo: gears, bolts, plates, springs, casings, canisters, the puff sphere; dumped vertex for vertex into
## scripts/fx/data/fx_geo.json), GLB meshes by node name (IB.Assets.get), three.js-shaped planes / rings / cylinders,
## and a small MultiMesh batch that is written like a three.js InstancedMesh.

const TEX_DIR := "res://assets/textures/fx/"
const DATA_DIR := "res://scripts/fx/data/"
const SH_DIR := "res://shaders/fx/"
const MODEL_DIR := "res://assets/models/"
const HUGE := AABB(Vector3(-1.0e5, -1.0e5, -1.0e5), Vector3(2.0e5, 2.0e5, 2.0e5))

static var _tex := {}
static var _geo := {}
static var _geo_json: Variant = null
static var _tables: Variant = null
static var _glb := {}
static var _shaders := {}


## a dumped canvas texture with mipmaps (three.js CanvasTexture: LinearMipmapLinear, straight alpha, no sRGB decode)
static func tex(name: String) -> Texture2D:
	if _tex.has(name):
		return _tex[name]
	var src: Texture2D = load(TEX_DIR + name + ".png")
	var img := src.get_image()
	if img == null:      # headless runs have no texture data
		_tex[name] = src
		return src
	if img.is_compressed():
		img.decompress()
	img.convert(Image.FORMAT_RGBA8)
	img.generate_mipmaps()
	var t := ImageTexture.create_from_image(img)
	_tex[name] = t
	return t


## an fx shader. With InkLook.display_buffer on, the variant that blends premultiplied display values straight into
## the buffer (FX_DISPLAY_BUFFER, shaders/fx/fx_blend.gdshaderinc); set display_buffer before the effects are built.
static func shader(name: String) -> Shader:
	var key := name + ("|d" if InkLook.display_buffer else "")
	if not _shaders.has(key):
		var sh: Shader = load(SH_DIR + name + ".gdshader")
		if InkLook.display_buffer and sh.code.contains("fx_blend.gdshaderinc"):
			var v := Shader.new()
			v.code = sh.code.replace('#include "res://shaders/fx/fx_blend.gdshaderinc"', '#define FX_DISPLAY_BUFFER\n#include "res://shaders/fx/fx_blend.gdshaderinc"')
			sh = v
		_shaders[key] = sh
	return _shaders[key]


## a ShaderMaterial on one of the fx shaders, registered with InkLook so it follows the level's fog, the ink
## outline set and the display-buffer switch (InkLook.refresh pushes them)
static func material(shader_name: String, params: Dictionary = {}, fog := true, priority := 0) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = shader(shader_name)
	for k: String in params.keys():
		m.set_shader_parameter(k, params[k])
	m.render_priority = priority
	if not fog:
		m.set_meta("ink_no_fog", true)
	InkLook._register(m, "fx", "world")
	return m


static func tables() -> Dictionary:
	if _tables == null:
		_tables = JSON.parse_string(FileAccess.get_file_as_string(DATA_DIR + "fx_tables.json"))
	return _tables


## IB.Assets.get(name): the mesh of a GLB node (node-local space, as Inkbolt's A.geo). fam: weapons | bots | gear | common
static func glb_mesh(fam: String, node_name: String) -> Mesh:
	if not _glb.has(fam):
		var d := {}
		var ps: PackedScene = load(MODEL_DIR + "fps-" + fam + ".glb")
		var root := ps.instantiate()
		_collect(root, d)
		root.free()
		_glb[fam] = d
	return (_glb[fam] as Dictionary).get(node_name)


static func has_mesh(fam: String, node_name: String) -> bool:
	return glb_mesh(fam, node_name) != null


static func _collect(n: Node, d: Dictionary) -> void:
	if n is MeshInstance3D:
		d[String(n.name)] = (n as MeshInstance3D).mesh
	for c in n.get_children():
		_collect(c, d)


## a code-built Inkbolt mesh (boom.js gearGeo / boltGeo / plateGeo / springGeo / casingGeo / canisterGeo / puffGeometry).
## Vertex colours as built; ink-shell vertices carry NORMAL = unit hull direction and UV2.x = its length (the InkLook
## mesh contract); triangles are re-wound for Godot (clockwise front faces).
static func geo(name: String) -> ArrayMesh:
	if _geo.has(name):
		return _geo[name]
	if _geo_json == null:
		_geo_json = JSON.parse_string(FileAccess.get_file_as_string(DATA_DIR + "fx_geo.json"))
	var g: Dictionary = _geo_json[name]
	var at: Dictionary = g["attrs"]
	var pos: Array = at["position"]["data"]
	var nor: Array = at["normal"]["data"]
	var hull: Array = at["aHull"]["data"]
	var n := pos.size() / 3
	var verts := PackedVector3Array()
	var normals := PackedVector3Array()
	var colors := PackedColorArray()
	var uv2 := PackedVector2Array()
	verts.resize(n)
	normals.resize(n)
	colors.resize(n)
	uv2.resize(n)
	var col: Array = at["color"]["data"] if at.has("color") else []
	for i in n:
		verts[i] = Vector3(pos[i * 3], pos[i * 3 + 1], pos[i * 3 + 2])
		var h := Vector3(hull[i * 3], hull[i * 3 + 1], hull[i * 3 + 2])
		var hl := h.length()
		if hl > 0.0:
			normals[i] = h / hl
			uv2[i] = Vector2(hl, 0.0)
		else:
			normals[i] = Vector3(nor[i * 3], nor[i * 3 + 1], nor[i * 3 + 2])
			uv2[i] = Vector2.ZERO
		colors[i] = Color(col[i * 3], col[i * 3 + 1], col[i * 3 + 2]) if not col.is_empty() else Color.WHITE
	var src: Array = g["index"]
	var idx := PackedInt32Array()
	idx.resize(src.size())
	for i in range(0, src.size(), 3):
		idx[i] = int(src[i])
		idx[i + 1] = int(src[i + 2])
		idx[i + 2] = int(src[i + 1])
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = verts
	arr[Mesh.ARRAY_NORMAL] = normals
	arr[Mesh.ARRAY_COLOR] = colors
	arr[Mesh.ARRAY_TEX_UV2] = uv2
	arr[Mesh.ARRAY_INDEX] = idx
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	_geo[name] = m
	return m


static func _mesh(verts: PackedVector3Array, uvs: PackedVector2Array, idx: PackedInt32Array, normal := Vector3(0, 0, 1)) -> ArrayMesh:
	var normals := PackedVector3Array()
	var colors := PackedColorArray()
	normals.resize(verts.size())
	colors.resize(verts.size())
	for i in verts.size():
		normals[i] = normal
		colors[i] = Color.WHITE
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = verts
	arr[Mesh.ARRAY_NORMAL] = normals
	arr[Mesh.ARRAY_TEX_UV] = uvs
	arr[Mesh.ARRAY_COLOR] = colors
	arr[Mesh.ARRAY_INDEX] = idx
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	return m


## THREE.PlaneGeometry(w, h) (+ translate): XY plane facing +Z; UV = three's uv (v up: the top edge has v = 1).
## floor = true: .rotateX(-PI / 2), lying on XZ, facing +Y.
static func plane(w := 1.0, h := 1.0, offset := Vector3.ZERO, floor := false) -> ArrayMesh:
	var p := [Vector3(-w / 2, h / 2, 0), Vector3(w / 2, h / 2, 0), Vector3(-w / 2, -h / 2, 0), Vector3(w / 2, -h / 2, 0)]
	var verts := PackedVector3Array()
	for v: Vector3 in p:
		var q := v + offset
		verts.append(Vector3(q.x, q.z, -q.y) if floor else q)
	var uvs := PackedVector2Array([Vector2(0, 1), Vector2(1, 1), Vector2(0, 0), Vector2(1, 0)])
	return _mesh(verts, uvs, PackedInt32Array([0, 1, 2, 2, 1, 3]), Vector3(0, 1, 0) if floor else Vector3(0, 0, 1))


## THREE.RingGeometry(inner, outer, theta_segments, 1).rotateX(-PI / 2) [.rotateY(rot_y)]
static func ring(inner: float, outer: float, segs: int, rot_y := 0.0) -> ArrayMesh:
	var verts := PackedVector3Array()
	var uvs := PackedVector2Array()
	var idx := PackedInt32Array()
	for j in 2:
		var radius := inner if j == 0 else outer
		for i in segs + 1:
			var a := float(i) / segs * TAU
			var x := radius * cos(a)
			var y := radius * sin(a)
			var v := Vector3(x, 0, -y).rotated(Vector3.UP, rot_y) if rot_y != 0.0 else Vector3(x, 0, -y)
			verts.append(v)
			uvs.append(Vector2((x / outer + 1.0) / 2.0, (y / outer + 1.0) / 2.0))
	for i in segs:
		var a := i
		var b := i + segs + 1
		var c := i + segs + 2
		var d := i + 1
		idx.append_array(PackedInt32Array([a, d, b, b, d, c]))
	return _mesh(verts, uvs, idx, Vector3(0, 1, 0))


## THREE.CylinderGeometry(r_top, r_bottom, height, segs, 1, true) (open ended), translated by offset
static func cylinder_open(r_top: float, r_bottom: float, height: float, segs: int, offset := Vector3.ZERO) -> ArrayMesh:
	var verts := PackedVector3Array()
	var uvs := PackedVector2Array()
	var idx := PackedInt32Array()
	for y in 2:
		var v := float(y)
		var radius := v * (r_bottom - r_top) + r_top
		for x in segs + 1:
			var u := float(x) / segs
			var th := u * TAU
			verts.append(Vector3(radius * sin(th), -v * height + height / 2.0, radius * cos(th)) + offset)
			uvs.append(Vector2(u, 1.0 - v))
	for x in segs:
		var a := x
		var b := x + segs + 1
		var c := x + segs + 2
		var d := x + 1
		idx.append_array(PackedInt32Array([a, d, b, b, d, c]))
	return _mesh(verts, uvs, idx)


## THREE.BoxGeometry(1, 1, 1) for flat-colour use (tracers)
static func unit_box() -> ArrayMesh:
	var bm := BoxMesh.new()
	bm.size = Vector3.ONE
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, bm.get_mesh_arrays())
	return m


## three.js Quaternion.setFromUnitVectors(from, to)
static func quat_unit_vectors(from: Vector3, to: Vector3) -> Quaternion:
	var r := from.dot(to) + 1.0
	var q: Quaternion
	if r < 0.000001:
		if absf(from.x) > absf(from.z):
			q = Quaternion(-from.y, from.x, 0.0, 0.0)
		else:
			q = Quaternion(0.0, -from.z, from.y, 0.0)
	else:
		q = Quaternion(from.y * to.z - from.z * to.y, from.z * to.x - from.x * to.z, from.x * to.y - from.y * to.x, r)
	return q.normalized()


## A MultiMesh written like a three.js InstancedMesh: per instance a transform, a colour and four custom floats, all
## kept in one float buffer that is handed to the renderer once a frame (flush). Never culled (frustumCulled = false).
class Batch:
	var node: MultiMeshInstance3D
	var mm: MultiMesh
	var buf: PackedFloat32Array
	var cap := 0
	const STRIDE := 20

	func _init(mesh: Mesh, mat: Material, capacity: int, parent: Node, node_name := "FxBatch") -> void:
		cap = capacity
		mm = MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_colors = true
		mm.use_custom_data = true
		mm.mesh = mesh
		mm.instance_count = capacity
		mm.visible_instance_count = 0
		mm.custom_aabb = FxAssets.HUGE
		buf = PackedFloat32Array()
		buf.resize(capacity * STRIDE)
		for i in capacity:
			buf[i * STRIDE + 12] = 1.0
			buf[i * STRIDE + 13] = 1.0
			buf[i * STRIDE + 14] = 1.0
			buf[i * STRIDE + 15] = 1.0
		node = MultiMeshInstance3D.new()
		node.name = node_name
		node.multimesh = mm
		node.material_override = mat
		node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		node.custom_aabb = FxAssets.HUGE
		node.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		node.visible = false
		if parent != null:
			parent.add_child(node)

	## three: setMatrixAt(i, ZERO)
	func zero(i: int) -> void:
		var o := i * STRIDE
		for k in 12:
			buf[o + k] = 0.0

	## basis axes X (ax..), Y (bx..), Z (nx..) and origin, as the three.js matrix columns
	func set_axes(i: int, ax: float, ay: float, az: float, bx: float, by: float, bz: float, nx: float, ny: float, nz: float, px: float, py: float, pz: float) -> void:
		var o := i * STRIDE
		buf[o] = ax; buf[o + 1] = bx; buf[o + 2] = nx; buf[o + 3] = px
		buf[o + 4] = ay; buf[o + 5] = by; buf[o + 6] = ny; buf[o + 7] = py
		buf[o + 8] = az; buf[o + 9] = bz; buf[o + 10] = nz; buf[o + 11] = pz

	func set_xform(i: int, b: Basis, p: Vector3) -> void:
		set_axes(i, b.x.x, b.x.y, b.x.z, b.y.x, b.y.y, b.y.z, b.z.x, b.z.y, b.z.z, p.x, p.y, p.z)

	func set_color(i: int, r: float, g: float, b: float, a := 1.0) -> void:
		var o := i * STRIDE + 12
		buf[o] = r; buf[o + 1] = g; buf[o + 2] = b; buf[o + 3] = a

	func set_custom(i: int, x: float, y: float, z := 0.0, w := 0.0) -> void:
		var o := i * STRIDE + 16
		buf[o] = x; buf[o + 1] = y; buf[o + 2] = z; buf[o + 3] = w

	## hand the buffer over; count = instances to draw (three: mesh.count), hidden when 0
	func flush(count: int) -> void:
		if count <= 0:
			if node.visible:
				node.visible = false
				mm.visible_instance_count = 0
			return
		mm.buffer = buf
		mm.visible_instance_count = count
		node.visible = true
