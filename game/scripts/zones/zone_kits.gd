class_name ZoneKits
extends RefCounted
## Kit pieces for the map builder: the role of Inkbolt's IB.Assets (src/game/assets.js) for the world families
## ("common" and "kit-*"). Loads a family's GLB (converted by tools/dequantize_glb.mjs, see tools/world/add_kit.sh),
## keeps every piece's vertex arrays for merging and its ArrayMesh for stand-alone meshes (gate shutters, lift cabs,
## door leaves, clouds, moving-line items), and registers the family's palette with InkLook.
##
## Mesh data per piece (Godot arrays, as imported): vertices, normals, uv (palette cell), uv2 (x > 0: ink-shell vertex,
## NORMAL * uv2.x = outline direction), colors (R = AO, G = ground AO, B = wear), indices (Godot winding).

const COMMON := "res://assets/models/fps-common.glb"
const KIT_DIR := "res://assets/models/kits/"

static var _families := {}     # family -> { ok: bool, palette: Texture2D, pieces: PackedStringArray }
static var _pieces := {}       # piece name -> { fam, v, n, uv, uv2, col, idx, mesh: ArrayMesh, aabb: AABB }
static var missing := {}       # piece / family names asked for and not found (reported once by ZoneWorld)

## ai.js CAN (spawn can lid hinge), set by _split_can() from the SpawnCan mesh as ai.js splitCan() does
static var can := {"hingeY": 0.95, "hingeZ": -0.5, "open": 1.95, "popV": 15.0, "spring": 70.0, "damp": 7.0, "bounce": 0.35, "ready": false}


static func family_path(fam: String) -> String:
	if fam == "common":
		return COMMON
	if not fam.begins_with("kit-"):   # shared families next to the common kit (dress: the look's clutter pieces)
		return "res://assets/models/fps-" + fam + ".glb"
	return KIT_DIR + "fps-" + fam + ".glb"


static func has_family(fam: String) -> bool:
	return ResourceLoader.exists(family_path(fam))


## assets.js loadFamily. Returns false (and notes it in `missing`) when the GLB is not in the project.
static func load_family(fam: String) -> bool:
	if _families.has(fam):
		return _families[fam]["ok"]
	var info := {"ok": false, "palette": null, "pieces": PackedStringArray()}
	_families[fam] = info
	var path := family_path(fam)
	if not ResourceLoader.exists(path):
		missing[fam] = "kit GLB not in the project: " + path + " (tools/world/add_kit.sh " + fam + ")"
		return false
	var ps := load(path) as PackedScene
	if ps == null:
		missing[fam] = "could not load " + path
		return false
	var root := ps.instantiate()
	var names := PackedStringArray()
	var stack: Array[Node] = [root]
	while not stack.is_empty():
		var nd: Node = stack.pop_back()
		for c in nd.get_children():
			stack.append(c)
		var mi := nd as MeshInstance3D
		if mi == null or mi.mesh == null:
			continue
		var am := mi.mesh as ArrayMesh
		if am == null or am.get_surface_count() == 0:
			continue
		var a := am.surface_get_arrays(0)
		var verts: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
		var nrm: PackedVector3Array = a[Mesh.ARRAY_NORMAL]
		var uv: PackedVector2Array = a[Mesh.ARRAY_TEX_UV] if a[Mesh.ARRAY_TEX_UV] != null else PackedVector2Array()
		var uv2: PackedVector2Array = a[Mesh.ARRAY_TEX_UV2] if a[Mesh.ARRAY_TEX_UV2] != null else PackedVector2Array()
		var col: PackedColorArray = a[Mesh.ARRAY_COLOR] if a[Mesh.ARRAY_COLOR] != null else PackedColorArray()
		var idx: PackedInt32Array = a[Mesh.ARRAY_INDEX] if a[Mesh.ARRAY_INDEX] != null else PackedInt32Array()
		if uv.size() != verts.size():
			uv.resize(verts.size())
		if uv2.size() != verts.size():
			uv2.resize(verts.size())
		if col.size() != verts.size():
			col.resize(verts.size()); col.fill(Color(1, 1, 1, 1))
		var nm := String(mi.name)
		_pieces[nm] = {"fam": fam, "v": verts, "n": nrm, "uv": uv, "uv2": uv2, "col": col, "idx": idx, "mesh": am, "aabb": am.get_aabb()}
		names.append(nm)
		if info["palette"] == null:
			var m := am.surface_get_material(0) as BaseMaterial3D
			if m != null and m.albedo_texture != null:
				info["palette"] = m.albedo_texture
	root.free()
	info["pieces"] = names
	info["ok"] = true
	if fam.begins_with("kit-") and info["palette"] != null:
		InkLook.register_palette(fam, info["palette"])
	if fam == "common":
		_split_can()
	return true


static func has_piece(name: String) -> bool:
	return _pieces.has(name)


## a piece's arrays ({} and a note in `missing` when the piece does not exist)
static func piece(name: String) -> Dictionary:
	if _pieces.has(name):
		return _pieces[name]
	if not missing.has(name):
		missing[name] = "kit piece not found"
	return {}


## assets.js A.get(name): the piece's own mesh (shared; never edit it)
static func mesh(name: String) -> ArrayMesh:
	var p := piece(name)
	return p.get("mesh") as ArrayMesh


static func family_of(name: String) -> String:
	return _pieces[name]["fam"] if _pieces.has(name) else ""


static func palette(fam: String) -> Texture2D:
	if not fam.begins_with("kit-"):
		return InkLook.palette(fam)
	return _families[fam]["palette"] if _families.has(fam) else null


## ai.js splitCan(): the common kit's SpawnCan becomes the body (what the zones merge) and SpawnCan_Lid (its own
## mesh, hinge at the origin: the lid's back rim). A triangle belongs to the lid when it lies wholly in the top 20 %
## of the can, except flat faces no wider than the body below; the body's own top face is left out (open can).
static func _split_can() -> void:
	if can["ready"] or not _pieces.has("SpawnCan"):
		return
	var P: Dictionary = _pieces["SpawnCan"]
	var pos: PackedVector3Array = P["v"]
	var uv2: PackedVector2Array = P["uv2"]
	var ix: PackedInt32Array = P["idx"]
	var y0 := INF
	var y1 := -INF
	for v in pos:
		y0 = minf(y0, v.y); y1 = maxf(y1, v.y)
	var ys := y0 + (y1 - y0) * 0.8
	var body_r := [0.0, 0.0]
	for t in range(0, ix.size(), 3):
		var lo := 1e9
		for k in 3:
			lo = minf(lo, pos[ix[t + k]].y)
		if lo >= ys:
			continue
		for k in 3:
			var v := ix[t + k]
			var hh := 1 if uv2[v].x > 0.0 else 0
			body_r[hh] = maxf(body_r[hh], Vector2(pos[v].x, pos[v].z).length())
	var body := PackedInt32Array()
	var lid := PackedInt32Array()
	var lid_lo := 1e9
	var lid_z := 0.0
	for t in range(0, ix.size(), 3):
		var mn := 1e9
		var mx := -1e9
		var rr := 0.0
		# every corner of a triangle is a shell vertex or none is; any corner answers for it (Godot's importer
		# reorders the corners, ai.js reads the first)
		var hh := 1 if uv2[ix[t]].x > 0.0 else 0
		for k in 3:
			var v := ix[t + k]
			mn = minf(mn, pos[v].y); mx = maxf(mx, pos[v].y)
			rr = maxf(rr, Vector2(pos[v].x, pos[v].z).length())
		var flat_top: bool = mn >= ys and mx - mn < 0.004 and rr <= float(body_r[hh]) + 0.005
		var is_lid := mn >= ys and not flat_top
		if flat_top and hh == 0:
			continue
		if is_lid:
			lid.append(ix[t]); lid.append(ix[t + 1]); lid.append(ix[t + 2])
			if hh == 0:
				lid_lo = minf(lid_lo, mn)
				for k in 3:
					lid_z = minf(lid_z, pos[ix[t + k]].z)
		else:
			body.append(ix[t]); body.append(ix[t + 1]); body.append(ix[t + 2])
	if lid.is_empty() or body.is_empty():
		return
	can["hingeY"] = lid_lo
	can["hingeZ"] = lid_z
	var lv := PackedVector3Array()
	lv.resize(pos.size())
	var off := Vector3(0, lid_lo, lid_z)
	for i in pos.size():
		lv[i] = pos[i] - off
	var src_mat := (P["mesh"] as ArrayMesh).surface_get_material(0)
	_pieces["SpawnCan_Lid"] = _make_piece("common", lv, P["n"], P["uv"], P["uv2"], P["col"], lid, src_mat)
	_pieces["SpawnCan"] = _make_piece("common", pos, P["n"], P["uv"], P["uv2"], P["col"], body, src_mat)
	can["ready"] = true


static func _make_piece(fam: String, v: PackedVector3Array, n: PackedVector3Array, uv: PackedVector2Array, uv2: PackedVector2Array, col: PackedColorArray, idx: PackedInt32Array, mat: Material) -> Dictionary:
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = v
	arr[Mesh.ARRAY_NORMAL] = n
	arr[Mesh.ARRAY_TEX_UV] = uv
	arr[Mesh.ARRAY_TEX_UV2] = uv2
	arr[Mesh.ARRAY_COLOR] = col
	arr[Mesh.ARRAY_INDEX] = idx
	var am := ArrayMesh.new()
	am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	if mat != null:
		am.surface_set_material(0, mat)
	return {"fam": fam, "v": v, "n": n, "uv": uv, "uv2": uv2, "col": col, "idx": idx, "mesh": am, "aabb": am.get_aabb()}
