class_name ZoneMesher
extends RefCounted
## Geometry and materials of a built level.
##   merge()     a list of placed kit pieces -> one ArrayMesh (Inkbolt: IB.Assets.placed() + merge(), zones.js meshesFor);
##               same vertices in the same order as the three.js mesh, with the piece transform, the outline direction
##               and the palette repaint (zones.js repaint) applied per piece
##   raw_mesh()  code-built geometry (IB.Geo: floors, lines, roofs, ceilings, decks, terrain, backdrop ground)
##   material()  THE material factory: every map material is made here, so a later stage swaps looks in one place

## zones.js: DULL / TEAL of the trail arrows (display values)
const ARROW_DULL := Color(0xE9 / 255.0, 0xDF / 255.0, 0xC8 / 255.0)
const ARROW_TEAL := Color(0x12 / 255.0, 0xC7 / 255.0, 0xB6 / 255.0)

## set to a Callable(desc: Dictionary) -> Material to replace material() (return null to keep the default)
static var material_override := Callable()
static var _mats := {}
static var _paint_uv := {}


## The material for an exported mesh description `desc` (level file, node.mat):
##   {k: "ground"}                         code-built geometry, vertex colours (zones.js Z.mat: toon, look "world", flat surface class 1, gloss 0.14)
##   {k: "kit", fam}                       a kit family's material on its palette (assets.js A.mat[fam])
##   {k: "toon", fam}                      moving-line items: the kit's toon material (zones.js lineMat)
##   {k: "cloud", emissive}                puff clouds: common palette, baked shell 0.06, no fog (Z.cloudMat)
##   {k: "vcol"}                           unlit vertex colours (the trail arrows)
##   {k: "unlit", fam, add, double, ...}   unlit palette (theme.glow companions, force-field door leaves)
##   {k: "shader"}                         the city below a tower (own shader in Inkbolt; not ported here)
static func material(desc: Dictionary) -> Material:
	if material_override.is_valid():
		var m: Variant = material_override.call(desc)
		if m is Material:
			return m
	var kind: String = desc.get("k", "ground")
	var fam: String = desc.get("fam", "") if desc.get("fam") != null else ""
	var key := "%s|%s|%s|%s" % [kind, fam, desc.get("add", false), desc.get("double", false)]
	if _mats.has(key) and is_instance_valid(_mats[key]):
		return _mats[key]
	var mat: Material
	match kind:
		"kit", "toon":
			# assets.js A.mat[fam] / zones.js lineMat: the family palette under the look's 'world' surface model; with
			# the look on it reads the sun shadow map (ZoneLook.with_shadow). A material of its own per family: the
			# shared InkLook.family_material() is left to props outside the level, which take no shadow in Inkbolt.
			var pal := InkLook.palette(fam)
			if pal == null:   # the kit's GLB is not in the project: nothing of it is drawn anyway
				return StandardMaterial3D.new()
			mat = ZoneLook.with_shadow(InkLook.toon_material({"map": pal, "baked": InkLook.BAKED.get(fam, 0.02), "look": "world", "surf": InkLook.surf_texture(fam)}))
		"cloud":
			mat = InkLook.toon_material({"map": InkLook.palette("common"), "baked": 0.06, "emissive": desc.get("emissive", "#7A7468"), "no_fog": true})
		"vcol", "unlit", "shader":
			# three.js MeshBasicMaterial (trail arrows: vertex colours; theme.glow companions and force-field leaves:
			# the kit palette, opaque or additive + double sided) with the scene fog. "shader" (a theme's own shader
			# material: water, the city below) is not ported: its vertex colours are drawn plain.
			var um := ShaderMaterial.new()
			var add := bool(desc.get("add", false))
			um.shader = load("res://shaders/world/zone_unlit_add.gdshader" if add else "res://shaders/world/zone_unlit.gdshader")
			if kind == "unlit":
				um.set_shader_parameter("u_map", ZoneKits.palette(fam))
				um.set_shader_parameter("u_has_map", true)
				um.set_shader_parameter("u_color", InkLook.rgb(desc.get("color", "#ffffff")))
			else:
				um.set_shader_parameter("u_vertex_colors", true)
			InkLook._register(um, "toon", "world")   # fog, display-buffer switch
			mat = um
		_:
			mat = ZoneLook.with_shadow(InkLook.toon_material({"look": "world", "surf": InkLook.surf_flat(1, 0.14)}))
	_mats[key] = mat
	return mat


## three.js Matrix4.compose(position, Quaternion.setFromAxisAngle(up, yaw), scale 1) as a Transform3D
static func yaw_transform(x: float, y: float, z: float, yaw: float) -> Transform3D:
	var s := sin(yaw / 2.0)
	var c := cos(yaw / 2.0)
	var yy := s * (s + s)
	var wy := c * (s + s)
	# column-major: (1 - yy, 0, -wy), (0, 1, 0), (wy, 0, 1 - yy)
	return Transform3D(Vector3(1.0 - yy, 0.0, -wy), Vector3(0.0, 1.0, 0.0), Vector3(wy, 0.0, 1.0 - yy), Vector3(x, y, z))


## zones.js repaint(): the piece's UVs with palette cells remapped ([[from, to], ...]); cached per piece and map
static func painted_uv(piece_name: String, uv: PackedVector2Array, pairs: Array) -> PackedVector2Array:
	var key := piece_name + JSON.stringify(pairs)
	if _paint_uv.has(key):
		return _paint_uv[key]
	var out := uv.duplicate()
	var from := PackedInt32Array()
	var to := PackedInt32Array()
	for p: Array in pairs:
		from.append(int(p[0])); to.append(int(p[1]))
	for i in out.size():
		var u := out[i]
		var cell := floori(u.x * 8.0) + 8 * floori((1.0 - u.y) * 8.0)
		var k := from.find(cell)
		if k >= 0:
			var t := to[k]
			out[i] = Vector2(((t % 8) + 0.5) / 8.0, 1.0 - (floorf(t / 8.0) + 0.5) / 8.0)
	_paint_uv[key] = out
	return out


## One mesh from placed kit pieces. geo: a level-file node's "geo" of kind "pieces"; names: the level's piece table.
## Returns { mesh: ArrayMesh, verts: int, tris: int, missing: int } (+ v, idx: the arrays, with keep_arrays).
static func merge(geo: Dictionary, names: Array, arrow_colors := false, keep_arrays := false) -> Dictionary:
	var pidx := ZoneData.u16(geo["names"])
	var kinds := ZoneData.u8(geo["kinds"])
	var xf := ZoneData.f64(geo["xf"])
	var paint: Dictionary = geo.get("paint", {})
	var V := PackedVector3Array()
	var N := PackedVector3Array()
	var UV := PackedVector2Array()
	var UV2 := PackedVector2Array()
	var C := PackedColorArray()
	var I := PackedInt32Array()
	I.resize(int(geo.get("t", 0)) * 3)
	var w := 0
	var o := 0
	var missing := 0
	for i in pidx.size():
		var nm: String = names[pidx[i]]
		var P := ZoneKits.piece(nm)
		var T: Transform3D
		var general := false
		if kinds[i] == 0:
			T = yaw_transform(xf[o], xf[o + 1], xf[o + 2], xf[o + 3])
			o += 4
		else:
			T = Transform3D(Vector3(xf[o], xf[o + 1], xf[o + 2]), Vector3(xf[o + 3], xf[o + 4], xf[o + 5]), Vector3(xf[o + 6], xf[o + 7], xf[o + 8]), Vector3(xf[o + 9], xf[o + 10], xf[o + 11]))
			o += 12
			general = true
		if P.is_empty():
			missing += 1
			continue
		var pv: PackedVector3Array = P["v"]
		var pn: PackedVector3Array = P["n"]
		var puv2: PackedVector2Array = P["uv2"]
		var base := V.size()
		V.append_array(T * pv)
		if not general:
			N.append_array(Transform3D(T.basis, Vector3.ZERO) * pn)
			UV2.append_array(puv2)
		else:
			# three.js: normals by the normal matrix (normalized), the outline direction aHull by the plain 3 x 3
			# (not normalized: a scaled piece gets a scaled outline). Shell vertices carry the direction in NORMAL.
			var B := T.basis
			var NB := B.inverse().transposed()
			var n2 := PackedVector3Array()
			var u2 := puv2.duplicate()
			n2.resize(pn.size())
			for k in pn.size():
				if puv2[k].x > 0.0:
					var hv := B * pn[k]
					var L := hv.length()
					n2[k] = hv / L if L > 0.0 else pn[k]
					u2[k] = Vector2(puv2[k].x * L, puv2[k].y)
				else:
					n2[k] = (NB * pn[k]).normalized()
			N.append_array(n2)
			UV2.append_array(u2)
		var key := str(i)
		if paint.has(key):
			UV.append_array(painted_uv(nm, P["uv"], paint[key]))
		else:
			UV.append_array(P["uv"])
		C.append_array(P["col"])
		var pi: PackedInt32Array = P["idx"]
		if w + pi.size() > I.size():
			I.resize(w + pi.size())
		for k in pi.size():
			I[w] = pi[k] + base
			w += 1
	if w != I.size():
		I.resize(w)
	if arrow_colors:
		C.fill(ARROW_DULL)
	var out := {"mesh": null, "verts": V.size(), "tris": w / 3, "missing": missing}
	if keep_arrays:
		out["v"] = V
		out["idx"] = I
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


## Code-built geometry (three.js attribute arrays: position, normal, color RGBA, aHull). three.js front faces are
## counter-clockwise, Godot's clockwise: every triangle's last two corners swap. aHull (outline direction, not unit)
## becomes NORMAL = unit direction and UV2.x = its length on shell vertices, as in the kit meshes.
static func raw_mesh(geo: Dictionary) -> ArrayMesh:
	var at: Dictionary = geo.get("attr", {})
	if not at.has("position"):
		return null
	var V := ZoneData.vec3s(at["position"]["d"])
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = V
	var N := PackedVector3Array()
	if at.has("normal"):
		N = ZoneData.vec3s(at["normal"]["d"])
	else:
		N.resize(V.size()); N.fill(Vector3.UP)
	var UV2 := PackedVector2Array()
	UV2.resize(V.size())
	if at.has("aHull"):
		var H := ZoneData.vec3s(at["aHull"]["d"])
		for i in H.size():
			var hv := H[i]
			if hv != Vector3.ZERO:
				var L := hv.length()
				N[i] = hv / L
				UV2[i] = Vector2(L, 0.0)
	arr[Mesh.ARRAY_NORMAL] = N
	arr[Mesh.ARRAY_TEX_UV2] = UV2
	if at.has("color"):
		var cd: Dictionary = at["color"]
		if int(cd["n"]) == 4:
			arr[Mesh.ARRAY_COLOR] = ZoneData.colors(cd["d"])
	if at.has("uv"):
		arr[Mesh.ARRAY_TEX_UV] = ZoneData.vec2s(at["uv"]["d"])
	if geo.get("index") != null:
		var I := ZoneData.i32(geo["index"])
		for t in range(0, I.size() - 2, 3):
			var b := I[t + 1]
			I[t + 1] = I[t + 2]
			I[t + 2] = b
		arr[Mesh.ARRAY_INDEX] = I
	var am := ArrayMesh.new()
	am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	return am
