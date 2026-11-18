class_name FarmKit
extends RefCounted
## Places kit pieces on the Farmlands map and turns them into draw calls and collision, the way zones.js does for
## Inkbolt's levels: pieces at their authored scale; their _COL / _WCOL boxes (data/farmlands/pieces.json, extracted
## from the kit by tools/farmlands/extract_pieces.py) go into the box world as axis-aligned boxes; the drawn pieces
## are merged into one mesh per family and 40 m tile (zones.js meshesFor) with the family's material (ZoneMesher:
## palette, surface classes, look 'world' with the sun shadow). Pieces placed many times (trees, crop plants, grass)
## go into MultiMeshes per piece and 80 m block instead.
##
## Piece names: "<family>:<Piece>" for kit pieces (e.g. "frontier:House" = KIT_FRONTIER_House of kit-frontier),
## "farm:<Piece>" for the pieces built in code by FarmPieces (same mesh contract: palette UV, COLOR AO / ground AO /
## wear, ink shell in UV2.x with NORMAL as its direction, shell baked 0.02 m).

const PIECES_FILE := "res://data/farmlands/pieces.json"
const TILE := 40.0
const BLOCK := 80.0

var world: ZoneBoxWorld
var terrain: FarmTerrain
var piece_names: Array = []          # box world piece index -> full piece name (FarmLook.hit_class)
var table := {}                      # full name -> {fam, min, max, cols}
var placed := 0
var boxes := 0
var _lists := {}                     # "fam|tx|tz" -> {fam, items: [[arrays, Transform3D]]}
var _multi := {}                     # "name|bx|bz" -> {name, fam, xf: [Transform3D]}
var _name_idx := {}
var report := {}


func _init(w: ZoneBoxWorld, t: FarmTerrain) -> void:
	world = w
	terrain = t
	var v: Variant = ZoneData.read_json(PIECES_FILE)
	if v is Dictionary:
		table = (v as Dictionary).get("pieces", {})


static func full_name(short: String) -> String:
	var k := short.find(":")
	if k < 0:
		return short
	var fam := short.substr(0, k)
	if fam == "farm":
		return short
	return "KIT_" + fam.to_upper() + "_" + short.substr(k + 1)


static func family(short: String) -> String:
	var k := short.find(":")
	var fam := short.substr(0, k)
	return fam if fam == "farm" or fam == "dress" else "kit-" + fam


## the piece's arrays (kit or code-built)
func arrays(short: String) -> Dictionary:
	if short.begins_with("farm:"):
		return FarmPieces.piece(short.substr(5))
	var fam := family(short)
	if not ZoneKits.load_family(fam):
		return {}
	return ZoneKits.piece(full_name(short))


## authored bounds of a piece (piece-local), AABB
func bounds(short: String) -> AABB:
	var fn := full_name(short)
	if table.has(fn):
		var t: Dictionary = table[fn]
		var mn := Vector3(t["min"][0], t["min"][1], t["min"][2])
		var mx := Vector3(t["max"][0], t["max"][1], t["max"][2])
		return AABB(mn, mx - mn)
	var P := arrays(short)
	return P.get("aabb", AABB()) as AABB


static func xform(x: float, y: float, z: float, yaw: float, s := 1.0) -> Transform3D:
	var t := ZoneMesher.yaw_transform(x, y, z, yaw)
	if s != 1.0:
		t.basis = t.basis.scaled(Vector3(s, s, s))
	return t


## the ground under a footprint: lowest corner height (things stand on their lowest corner and sink into the rise)
func ground_under(x: float, z: float, hx: float, hz: float, yaw: float) -> float:
	var lo := terrain.height_at(x, z)
	var cs := cos(yaw)
	var sn := sin(yaw)
	for q: Vector2 in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1), Vector2(0, 1), Vector2(0, -1), Vector2(1, 0), Vector2(-1, 0)]:
		var lx := q.x * hx
		var lz := q.y * hz
		lo = minf(lo, terrain.height_at(x + lx * cs + lz * sn, z - lx * sn + lz * cs))
	return lo


## the ground over a footprint: highest corner height (flat things that must not sink: pads, plates)
func ground_over(x: float, z: float, hx: float, hz: float, yaw: float) -> float:
	var hi := terrain.height_at(x, z)
	var cs := cos(yaw)
	var sn := sin(yaw)
	for q: Vector2 in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1), Vector2(0, 1), Vector2(0, -1), Vector2(1, 0), Vector2(-1, 0)]:
		var lx := q.x * hx
		var lz := q.y * hz
		hi = maxf(hi, terrain.height_at(x + lx * cs + lz * sn, z - lx * sn + lz * cs))
	return hi


## Place a piece. opts: y (absolute), dy (added), s (scale), kind ("cover" default; "wall", "prop", "none" = no
## collision), fit ("min": stand on the lowest ground under the footprint, default for anything wider than 2 m;
## "centre"), multi (true: MultiMesh), shade (ground contact shade strength, default 0.35), no_shadow (true: do not
## cast into the sun shadow map). Returns the transform.
func put(short: String, x: float, z: float, yaw := 0.0, opts := {}) -> Transform3D:
	var s := float(opts.get("s", 1.0))
	var b := bounds(short)
	var hx := maxf(absf(b.position.x), absf(b.end.x)) * s
	var hz := maxf(absf(b.position.z), absf(b.end.z)) * s
	var y: float
	if opts.has("y"):
		y = float(opts["y"])
	else:
		var fit: String = opts.get("fit", "min" if maxf(hx, hz) > 1.0 else "centre")
		if fit == "min":
			y = ground_under(x, z, hx * 0.8, hz * 0.8, yaw)
		elif fit == "max":
			y = ground_over(x, z, hx, hz, yaw)
		else:
			y = terrain.height_at(x, z)
		y += float(opts.get("dy", 0.0))
	var T := xform(x, y, z, yaw, s)
	var fam := family(short)
	if opts.get("multi", false):
		var blk := float(opts.get("block", BLOCK))
		var bx := floori(x / blk)
		var bz := floori(z / blk)
		var ctr := Vector3((bx + 0.5) * blk, 0.0, (bz + 0.5) * blk)
		if opts.has("lod"):
			# near piece to the range, a light far piece beyond (both MultiMeshes of the block)
			var lod: Array = opts["lod"]
			for v in 2:
				var nm2: String = short if v == 0 else String(lod[0])
				var k2 := "%s|%d|%d|L%d" % [nm2, bx, bz, v]
				if not _multi.has(k2):
					_multi[k2] = {"name": nm2, "fam": family(nm2), "xf": [], "no_shadow": bool(opts.get("no_shadow", false)) or v == 1, "range": 0.0,
						"lod": v, "lod_range": float(lod[1]), "centre": ctr}
				(_multi[k2]["xf"] as Array).append(Transform3D(T.basis, T.origin - ctr))
		else:
			var key := "%s|%d|%d" % [short, bx, bz]
			if not _multi.has(key):
				_multi[key] = {"name": short, "fam": fam, "xf": [], "no_shadow": bool(opts.get("no_shadow", false)), "range": float(opts.get("range", 0.0)), "centre": ctr,
					"fade": opts.get("fade", Vector2.ZERO), "crop": opts.get("crop", false), "range_begin": float(opts.get("range_begin", 0.0)), "block": blk}
			(_multi[key]["xf"] as Array).append(Transform3D(T.basis, T.origin - ctr))
	elif opts.has("lod"):
		# two versions: this piece up to the range, a lighter one beyond (lod: [far piece, range m])
		var lod: Array = opts["lod"]
		var r := float(lod[1])
		for v in 2:
			var key3 := "%s|%d|%d|%s|L%d|%d" % [fam, floori(x / TILE), floori(z / TILE), "n" if opts.get("no_shadow", false) else "s", v, int(r)]
			if not _lists.has(key3):
				_lists[key3] = {"fam": fam, "items": [], "no_shadow": bool(opts.get("no_shadow", false)) or v == 1, "lod": v, "range": r,
					"centre": Vector3((floori(x / TILE) + 0.5) * TILE, 0.0, (floori(z / TILE) + 0.5) * TILE)}
			(_lists[key3]["items"] as Array).append([short if v == 0 else String(lod[0]), T])
	else:
		var key2 := "%s|%d|%d|%s" % [fam, floori(x / TILE), floori(z / TILE), "n" if opts.get("no_shadow", false) else "s"]
		if not _lists.has(key2):
			_lists[key2] = {"fam": fam, "items": [], "no_shadow": bool(opts.get("no_shadow", false))}
		(_lists[key2]["items"] as Array).append([short, T])
	placed += 1
	var kind: String = opts.get("kind", "cover")
	if kind != "none":
		_collide(short, T, kind)
	var sh := float(opts.get("shade", 0.35))
	if sh > 0.0 and terrain != null:
		var size := b.size * s
		terrain.stamp_shade(x + (b.position.x + b.end.x) * 0.5 * s * cos(yaw) + (b.position.z + b.end.z) * 0.5 * s * sin(yaw),
			z - (b.position.x + b.end.x) * 0.5 * s * sin(yaw) + (b.position.z + b.end.z) * 0.5 * s * cos(yaw),
			size.x * 0.5, size.z * 0.5, sh, yaw)
	return T


## place a piece with any transform (sheared spans, scaled pieces); drawn only (merged), no collision
func put_xform(short: String, T: Transform3D, opts := {}) -> void:
	var fam := family(short)
	var o := T.origin
	var key2 := "%s|%d|%d|%s" % [fam, floori(o.x / TILE), floori(o.z / TILE), "n" if opts.get("no_shadow", false) else "s"]
	if not _lists.has(key2):
		_lists[key2] = {"fam": fam, "items": [], "no_shadow": bool(opts.get("no_shadow", false))}
	(_lists[key2]["items"] as Array).append([short, T])
	placed += 1


func _piece_index(fn: String) -> int:
	if not _name_idx.has(fn):
		_name_idx[fn] = piece_names.size()
		piece_names.append(fn)
	return _name_idx[fn]


## the piece's authored collision boxes, turned and moved, as axis-aligned boxes in the box world
func _collide(short: String, T: Transform3D, kind: String) -> void:
	var fn := full_name(short)
	var cols: Array = []
	if table.has(fn):
		cols = table[fn]["cols"]
	elif short.begins_with("farm:"):
		cols = FarmPieces.cols(short.substr(5))
	for c: Array in cols:
		var ctr := T * Vector3(c[0], c[1], c[2])
		var e := Vector3(c[3], c[4], c[5])
		var B := T.basis
		var hx := absf(B.x.x) * e.x + absf(B.y.x) * e.y + absf(B.z.x) * e.z
		var hy := absf(B.x.y) * e.x + absf(B.y.y) * e.y + absf(B.z.y) * e.z
		var hz := absf(B.x.z) * e.x + absf(B.y.z) * e.y + absf(B.z.z) * e.z
		add_box(ctr.x - hx, ctr.y - hy, ctr.z - hz, ctr.x + hx, ctr.y + hy, ctr.z + hz, kind, int(c[6]) == 1, fn)


## a box of the world (also used for things without authored boxes)
func add_box(x0: float, y0: float, z0: float, x1: float, y1: float, z1: float, kind := "cover", walk := false, piece := "") -> int:
	var id := world.add(x0, y0, z0, x1, y1, z1, kind)
	if walk:
		world.walk[id] = 1
		world.walk_n += 1
	if piece != "":
		world.piece[id] = _piece_index(piece)
	boxes += 1
	return id


# ------------------------------------------------------------------------------------------------ meshes

## merge every list into meshes under parent; MultiMeshes for the instanced pieces
func build(parent: Node3D) -> Dictionary:
	var meshes := 0
	var tris := 0
	var per := {}
	var verts := 0
	for key: String in _lists:
		var L: Dictionary = _lists[key]
		var ctr: Vector3 = L.get("centre", Vector3.ZERO)
		var R := merge(L["items"], ctr)
		if R["mesh"] == null:
			continue
		var mi := MeshInstance3D.new()
		mi.name = key.replace("|", "_")
		mi.mesh = R["mesh"]
		mi.position = ctr
		if L.has("lod"):
			# distance to the tile's centre: near version to the range, the light one beyond
			if int(L["lod"]) == 0:
				mi.visibility_range_end = float(L["range"])
				mi.visibility_range_end_margin = 10.0
			else:
				mi.visibility_range_begin = float(L["range"])
				mi.visibility_range_begin_margin = 10.0
		mi.material_override = material(L["fam"])
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mi.set_meta("staticMerge", true)
		if L["no_shadow"]:
			mi.set_meta("noShadow", true)
		parent.add_child(mi)
		meshes += 1
		tris += int(R["tris"])
		per["merged:" + String(L["fam"])] = int(per.get("merged:" + String(L["fam"]), 0)) + int(R["tris"])
		verts += int(R["verts"])
	var multis := 0
	var inst := 0
	for key: String in _multi:
		var M: Dictionary = _multi[key]
		var P := arrays(M["name"])
		if P.is_empty():
			continue
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = P["mesh"]
		var xf: Array = M["xf"]
		mm.instance_count = xf.size()
		for k in xf.size():
			mm.set_instance_transform(k, xf[k])
		var mmi := MultiMeshInstance3D.new()
		mmi.name = key.replace("|", "_").replace(":", "_")
		mmi.multimesh = mm
		mmi.position = M.get("centre", Vector3.ZERO)
		var fade: Vector2 = M.get("fade", Vector2.ZERO)
		if fade != Vector2.ZERO:
			# thins out by dither from fade.x to fade.y (per pixel distance); the block itself stops being drawn once
			# its nearest corner is beyond fade.y
			var crop: Variant = M.get("crop", false)
			mmi.material_override = FarmPieces.crop_material(fade, String(crop) == "cards") if (crop is String or bool(crop)) else fade_material(M["fam"], fade)
			mmi.visibility_range_end = fade.y + float(M.get("block", BLOCK)) * 0.71   # the block's half diagonal
		if float(M.get("range_begin", 0.0)) > 0.0:
			mmi.visibility_range_begin = float(M["range_begin"])
			mmi.visibility_range_begin_margin = 6.0
		if M.has("lod"):
			if int(M["lod"]) == 0:
				mmi.visibility_range_end = float(M["lod_range"])
				mmi.visibility_range_end_margin = 12.0
			else:
				mmi.visibility_range_begin = float(M["lod_range"])
				mmi.visibility_range_begin_margin = 12.0
		mmi.material_override = material(M["fam"])
		mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if M["no_shadow"]:
			mmi.set_meta("noShadow", true)
		if float(M["range"]) > 0.0:
			# small things (grass, flowers, clutter) are not drawn beyond their range (Inkbolt only scatters them
			# inside the zones; this map is open)
			mmi.visibility_range_end = float(M["range"])
			mmi.visibility_range_end_margin = 8.0
		parent.add_child(mmi)
		multis += 1
		inst += xf.size()
		var tt := xf.size() * (P["idx"] as PackedInt32Array).size() / 3
		tris += tt
		per[M["name"]] = int(per.get(M["name"], 0)) + tt
	var top := per.keys()
	top.sort_custom(func(a: String, b: String) -> bool: return int(per[a]) > int(per[b]))
	var heavy := {}
	for k in mini(14, top.size()):
		heavy[top[k]] = per[top[k]]
	report = {"heavy": heavy, "merged_meshes": meshes, "multimeshes": multis, "instances": inst, "tris": tris, "verts": verts, "placed": placed, "boxes": boxes, "missing": ZoneKits.missing.keys()}
	return report


static var _fade_mats := {}

## a kit family's material for small scattered pieces: the same surface model and palette, dither-faded with distance
func fade_material(fam: String, fade: Vector2) -> ShaderMaterial:
	var key := fam + str(fade)
	if _fade_mats.has(key) and is_instance_valid(_fade_mats[key]):
		return _fade_mats[key]
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/farmlands/farm_kit_fade.gdshader")
	m.set_shader_parameter("u_map", ZoneKits.palette(fam) if fam != "farm" else FarmPieces.palette())
	m.set_shader_parameter("u_has_map", true)
	m.set_shader_parameter("u_vertex_colors", true)
	m.set_shader_parameter("u_surf", InkLook.surf_texture(fam) if fam != "farm" else FarmPieces.surf())
	m.set_shader_parameter("u_color", Vector3.ONE)
	m.set_shader_parameter("u_baked", float(InkLook.BAKED.get(fam, 0.02)))
	m.set_shader_parameter("u_out_max", 1.0e6)
	m.set_shader_parameter("u_fade", fade)
	InkLook._register(m, "surface", "world")
	_fade_mats[key] = m
	return m


func material(fam: String) -> Material:
	if fam == "farm":
		return FarmPieces.material()
	if fam == "dress":
		return InkLook.family_material("dress")   # assets.js A.mat.dress: the classic toon ramp, as ZoneLook's clutter
	return ZoneMesher.material({"k": "kit", "fam": fam})


## one mesh from placed pieces (ZoneMesher.merge with Transform3D placements): positions and normals turned, the
## outline direction carried in NORMAL with its length in UV2.x scaled by the placement's scale
func merge(items: Array, origin := Vector3.ZERO) -> Dictionary:
	var V := PackedVector3Array()
	var N := PackedVector3Array()
	var UV := PackedVector2Array()
	var UV2 := PackedVector2Array()
	var C := PackedColorArray()
	var I := PackedInt32Array()
	for it: Array in items:
		var P := arrays(it[0])
		if P.is_empty():
			continue
		var T: Transform3D = it[1]
		T.origin -= origin
		var base := V.size()
		V.append_array(T * (P["v"] as PackedVector3Array))
		var B := T.basis
		var sc := B.x.length()
		var u2: PackedVector2Array = P["uv2"]
		var uniform := absf(B.x.length() - B.y.length()) < 1e-4 and absf(B.y.length() - B.z.length()) < 1e-4 and absf(B.x.dot(B.y)) < 1e-4 and absf(B.y.dot(B.z)) < 1e-4
		if uniform:
			var rot := Transform3D(B.orthonormalized(), Vector3.ZERO)
			N.append_array(rot * (P["n"] as PackedVector3Array))
			if absf(sc - 1.0) > 1e-4:
				u2 = u2.duplicate()
				for k in u2.size():
					if u2[k].x > 0.0:
						u2[k].x *= sc
		else:
			# three.js: normals by the normal matrix, the outline direction by the plain 3 x 3 (ZoneMesher.merge)
			var NB := B.inverse().transposed()
			var pn: PackedVector3Array = P["n"]
			var n2 := PackedVector3Array()
			n2.resize(pn.size())
			u2 = u2.duplicate()
			for k in pn.size():
				if u2[k].x > 0.0:
					var hv := B * pn[k]
					var L := hv.length()
					n2[k] = hv / L if L > 0.0 else pn[k]
					u2[k].x *= L
				else:
					n2[k] = (NB * pn[k]).normalized()
			N.append_array(n2)
		UV2.append_array(u2)
		UV.append_array(P["uv"])
		C.append_array(P["col"])
		var pi: PackedInt32Array = P["idx"]
		var off := I.size()
		I.resize(off + pi.size())
		for k in pi.size():
			I[off + k] = pi[k] + base
	var out := {"mesh": null, "verts": V.size(), "tris": I.size() / 3}
	if V.is_empty():
		return out
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = V
	arr[Mesh.ARRAY_NORMAL] = N
	arr[Mesh.ARRAY_TEX_UV] = UV
	arr[Mesh.ARRAY_TEX_UV2] = UV2
	arr[Mesh.ARRAY_COLOR] = C
	arr[Mesh.ARRAY_INDEX] = I
	var am := ArrayMesh.new()
	am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	out["mesh"] = am
	return out
