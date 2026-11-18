class_name FarmGround
extends RefCounted
## Meshes of the Farmlands ground: the near heightfield in 40 m tiles (1 m grid, the corners the box world and the
## colliders use), the far ring of hills out to the haze (a grid whose spacing grows with distance, as Inkbolt's own
## moorland ground builder does), and the stream's water ribbon. All ground meshes take the look's 'world' surface
## model through shaders/farmlands/farm_ground.gdshader (vertex colour albedo, per-corner class weights, detail array,
## sun shadow, haze); none of them casts into the sun shadow map (Inkbolt: the ground receives, never casts).

const GROUND_SHADER := "res://shaders/farmlands/farm_ground.gdshader"
const WATER_SHADER := "res://shaders/farmlands/farm_water.gdshader"
const REACH := 1500.0

static var _ground_mat: ShaderMaterial
static var _water_mat: ShaderMaterial


static func ground_material() -> ShaderMaterial:
	if _ground_mat != null and is_instance_valid(_ground_mat):
		return _ground_mat
	var m := ShaderMaterial.new()
	m.shader = load(GROUND_SHADER)
	m.set_shader_parameter("u_has_map", false)
	m.set_shader_parameter("u_vertex_colors", true)
	m.set_shader_parameter("u_surf_flat", InkLook.surf_flat(7, 0.06))
	m.set_shader_parameter("u_out_max", 1.0e6)
	InkLook._register(m, "surface", "world")
	_ground_mat = m
	return m


static func water_material() -> ShaderMaterial:
	if _water_mat != null and is_instance_valid(_water_mat):
		return _water_mat
	var m := ShaderMaterial.new()
	m.shader = load(WATER_SHADER)
	m.set_shader_parameter("u_has_map", false)
	m.set_shader_parameter("u_vertex_colors", true)
	m.set_shader_parameter("u_surf_flat", InkLook.surf_flat(14, 0.95))
	InkLook._register(m, "surface", "world")
	_water_mat = m
	return m


static func _mesh(V: PackedVector3Array, N: PackedVector3Array, C: PackedColorArray, Wt: PackedColorArray, I: PackedInt32Array) -> ArrayMesh:
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = V
	arr[Mesh.ARRAY_NORMAL] = N
	arr[Mesh.ARRAY_COLOR] = C
	var uv2 := PackedVector2Array()
	uv2.resize(V.size())
	arr[Mesh.ARRAY_TEX_UV2] = uv2
	var cw := PackedFloat32Array()
	cw.resize(Wt.size() * 4)
	for k in Wt.size():
		var w := Wt[k]
		cw[k * 4] = w.r; cw[k * 4 + 1] = w.g; cw[k * 4 + 2] = w.b; cw[k * 4 + 3] = w.a
	arr[Mesh.ARRAY_CUSTOM0] = cw
	arr[Mesh.ARRAY_INDEX] = I
	var am := ArrayMesh.new()
	am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr, [], {}, Mesh.ARRAY_CUSTOM_RGBA_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT)
	return am


static func _mi(parent: Node3D, nm: String, mesh: ArrayMesh, mat: Material) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.name = nm
	mi.mesh = mesh
	mi.material_override = mat
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.set_meta("noShadow", true)
	parent.add_child(mi)
	return mi


## the near ground: 40 m tiles of the 1 m heightfield, each in two versions: the full 1 m grid near the camera and a
## 4 m grid beyond LOD_RANGE (Godot visibility ranges, measured to the tile's centre). Every coarse tile and every
## tile on the field's edge has a skirt (1.5 m down) so no crack shows where resolutions or the far ring meet.
const LOD_RANGE := 150.0

static func build_near(T: FarmTerrain, parent: Node3D) -> Dictionary:
	var mat := ground_material()
	var n := 40
	var tiles := 0
	var tris := 0
	var tris_far := 0
	var W := T.W
	for tr in range(0, T.H - 1, n):
		for tc in range(0, W - 1, n):
			var c1 := mini(tc + n, W - 1)
			var r1 := mini(tr + n, T.H - 1)
			var ctr := Vector3(T.ox + (tc + c1) * 0.5, 0.0, T.oz + (tr + r1) * 0.5)
			var edge := [tr == 0, r1 == T.H - 1, tc == 0, c1 == W - 1]
			var fine := _tile(T, tc, tr, c1, r1, 1, ctr, edge)
			var coarse := _tile(T, tc, tr, c1, r1, 4, ctr, [true, true, true, true])
			var mi := _mi(parent, "Ground_%d_%d" % [tc / n, tr / n], fine, mat)
			mi.position = ctr
			mi.visibility_range_end = LOD_RANGE
			mi.visibility_range_end_margin = 10.0
			var mc := _mi(parent, "GroundLod_%d_%d" % [tc / n, tr / n], coarse, mat)
			mc.position = ctr
			mc.visibility_range_begin = LOD_RANGE
			mc.visibility_range_begin_margin = 10.0
			tiles += 1
			tris += fine.surface_get_array_index_len(0) / 3
			tris_far += coarse.surface_get_array_index_len(0) / 3
	return {"tiles": tiles, "tris": tris, "tris_lod": tris_far}


# one tile at a step of st corners, vertices relative to ctr; skirts on the edges flagged [north, south, west, east]
static func _tile(T: FarmTerrain, tc: int, tr: int, c1: int, r1: int, st: int, ctr: Vector3, edge: Array) -> ArrayMesh:
	var W := T.W
	var cols := PackedInt32Array()
	var c := tc
	while c < c1:
		cols.append(c)
		c += st
	cols.append(c1)
	var rows := PackedInt32Array()
	var r := tr
	while r < r1:
		rows.append(r)
		r += st
	rows.append(r1)
	var nw := cols.size()
	var V := PackedVector3Array()
	var N := PackedVector3Array()
	var C := PackedColorArray()
	var Wt := PackedColorArray()
	var I := PackedInt32Array()
	for rr in rows:
		for cc in cols:
			var i := rr * W + cc
			V.append(Vector3(T.ox + cc, T.hf[i], T.oz + rr) - ctr)
			var hx := T.hf[mini(i + 1, rr * W + W - 1)] - T.hf[maxi(i - 1, rr * W)]
			var hz := T.hf[mini(i + W, (T.H - 1) * W + cc)] - T.hf[maxi(i - W, cc)]
			N.append(Vector3(-hx * 0.5, 1.0, -hz * 0.5).normalized())
			C.append(T.col[i])
			Wt.append(T.wts[i])
	for j in rows.size() - 1:
		for k in nw - 1:
			var a := j * nw + k
			var b := a + 1
			var d := a + nw
			var e := d + 1
			if (j + k + tr + tc) % 2 == 0:
				I.append_array(PackedInt32Array([a, b, e, a, e, d]))
			else:
				I.append_array(PackedInt32Array([a, b, d, b, e, d]))
	# skirts: [along cols (0) or rows (1), the fixed row / col index in the tile grid]
	var sk := []
	if edge[0]:
		sk.append([0, 0])
	if edge[1]:
		sk.append([0, rows.size() - 1])
	if edge[2]:
		sk.append([1, 0])
	if edge[3]:
		sk.append([1, nw - 1])
	for E: Array in sk:
		var cnt := (nw - 1) if int(E[0]) == 0 else (rows.size() - 1)
		var base := V.size()
		for k in cnt + 1:
			var src := (int(E[1]) * nw + k) if int(E[0]) == 0 else (k * nw + int(E[1]))
			V.append(V[src] - Vector3(0, 1.5, 0)); N.append(N[src]); C.append(C[src]); Wt.append(Wt[src])
		for k in cnt:
			var s0 := (int(E[1]) * nw + k) if int(E[0]) == 0 else (k * nw + int(E[1]))
			var s1 := (int(E[1]) * nw + k + 1) if int(E[0]) == 0 else ((k + 1) * nw + int(E[1]))
			var b0 := base + k
			var b1 := base + k + 1
			# both windings: which side a skirt is seen from depends on the edge
			I.append_array(PackedInt32Array([s0, s1, b1, s0, b1, b0, s0, b1, s1, s0, b0, b1]))
	return _mesh(V, N, C, Wt, I)


static func _axis(a0: float, a1: float) -> PackedFloat32Array:
	var out := PackedFloat32Array()
	var lo := PackedFloat32Array()
	var hi := PackedFloat32Array()
	var v := a0
	while v <= a1 + 1e-6:
		out.append(v)
		v += 4.0
	if out[out.size() - 1] < a1:
		out.append(a1)
	var d := 0.0
	while d < REACH:
		var s := minf(40.0, 4.0 + d * 0.06)
		d += s
		lo.append(a0 - d)
		hi.append(a1 + d)
	lo.reverse()
	var res := PackedFloat32Array(lo)
	res.append_array(out)
	res.append_array(hi)
	return res


## the land beyond the near field: wooded hills, far fields in the low ground, high moor and plantations, out to
## REACH metres (the haze wall stands at 1400 m)
static func build_far(T: FarmTerrain, parent: Node3D) -> Dictionary:
	var R := FarmPlan.NEAR
	var xs := _axis(R.position.x, R.end.x)
	var zs := _axis(R.position.y, R.end.y)
	var NX := xs.size()
	var NZ := zs.size()
	var hh := PackedFloat32Array()
	hh.resize(NX * NZ)
	for j in NZ:
		for i in NX:
			hh[j * NX + i] = _ring_h(T, xs[i], zs[j])
	var V := PackedVector3Array()
	var N := PackedVector3Array()
	var C := PackedColorArray()
	var Wt := PackedColorArray()
	for j in NZ:
		for i in NX:
			var ia := maxi(0, i - 1)
			var ib := mini(NX - 1, i + 1)
			var ja := maxi(0, j - 1)
			var jb := mini(NZ - 1, j + 1)
			var gx := (hh[j * NX + ib] - hh[j * NX + ia]) / (xs[ib] - xs[ia])
			var gz := (hh[jb * NX + i] - hh[ja * NX + i]) / (zs[jb] - zs[ja])
			var nrm := Vector3(-gx, 1.0, -gz).normalized()
			var h := hh[j * NX + i]
			V.append(Vector3(xs[i], h, zs[j]))
			N.append(nrm)
			var cw := far_paint(T, xs[i], zs[j], h, 1.0 - nrm.y)
			C.append(cw[0])
			Wt.append(cw[1])
	var I := PackedInt32Array()
	for j in NZ - 1:
		for i in NX - 1:
			if xs[i] >= R.position.x - 0.01 and xs[i + 1] <= R.end.x + 0.01 and zs[j] >= R.position.y - 0.01 and zs[j + 1] <= R.end.y + 0.01:
				continue
			var a := j * NX + i
			var b := a + 1
			var d := a + NX
			var e := d + 1
			if (i + j) % 2:
				I.append_array(PackedInt32Array([a, b, e, a, e, d]))
			else:
				I.append_array(PackedInt32Array([a, b, d, b, e, d]))
	var mi := _mi(parent, "FarGround", _mesh(V, N, C, Wt, I), ground_material())
	mi.extra_cull_margin = 10.0
	return {"verts": V.size(), "tris": I.size() / 3}


static func _ring_h(T: FarmTerrain, x: float, z: float) -> float:
	var u := x - T.ox
	var v := z - T.oz
	if u >= -0.01 and v >= -0.01 and u <= T.W - 1 + 0.01 and v <= T.H - 1 + 0.01:
		var c := clampi(roundi(u), 0, T.W - 1)
		var r := clampi(roundi(v), 0, T.H - 1)
		if absf(u - c) < 0.01 and absf(v - r) < 0.01:
			return T.hf[r * T.W + c]
	return T.base_height(x, z)


## the far land's paint (Inkbolt's moorland ground builder cOut): gritstone edges, walled fields in the low ground,
## plantations, the far tops
static func far_paint(T: FarmTerrain, x: float, z: float, h: float, slope: float) -> Array:
	var n := T._n3.get_noise_2d(x * 0.21, z * 0.21) * 0.5 + 0.5
	var od := FarmTerrain.outside(x, z)
	if slope > 0.42:
		return [Color.html("#8C8576") if n > 0.5 else Color.html("#6E685B"), Color(0, 0.1, 0.9, 0)]
	if od < 60.0:
		var c := Color.html("#55703A").lerp(Color.html("#4A6334"), n)
		return [c, Color(0.7, 0.3, 0, 0)]
	if h < 40.0 and od > 90.0:
		var fx := floori((x + 3000.0) / 55.0)
		var fz := floori((z + 3000.0) / 38.0)
		var fh := absf(sin(fx * 12.9898 + fz * 78.233) * 43758.5453)
		fh = fh - floorf(fh)
		var wx := fposmod(x + 3000.0, 55.0)
		var wz := fposmod(z + 3000.0, 38.0)
		if wx < 1.4 or wz < 1.4:
			return [Color.html("#5E6B44"), Color(1, 0, 0, 0)]
		var fc := Color.html("#C2B460") if fh > 0.72 else (Color.html("#7FA24B") if fh > 0.42 else (Color.html("#93B058") if fh > 0.18 else Color.html("#8A6A48")))
		return [fc, Color(1, 0, 0, 0) if fh > 0.18 else Color(0, 1, 0, 0)]
	if T._nf.get_noise_2d(x * 2.7 + 40.0, z * 2.7) > 0.25 and h < 120.0:
		return [Color.html("#3E5B3E") if n > 0.5 else Color.html("#344F35"), Color(1, 0, 0, 0)]
	if h > 90.0:
		return [Color.html("#9AA36A") if n > 0.55 else Color.html("#8A955C"), Color(0.8, 0, 0.2, 0)]
	return [Color.html("#B9AE60") if n > 0.7 else (Color.html("#6E9443") if n < 0.3 else Color.html("#82A24D")), Color(1, 0, 0, 0)]


## the stream's water: a ribbon along the centreline at the water height, a little wider than the bed (the banks
## close over its edges)
static func build_water(T: FarmTerrain, parent: Node3D) -> Dictionary:
	var pts: Array = FarmPlan.stream()
	var V := PackedVector3Array()
	var N := PackedVector3Array()
	var C := PackedColorArray()
	var Wt := PackedColorArray()
	var I := PackedInt32Array()
	var half := FarmPlan.STREAM_HALF + 0.9
	var deep := Color.html("#4F7F8E")
	var shallow := Color.html("#78A2A6")
	var row := 0
	for k in pts.size() - 1:
		var a: Vector3 = pts[k]
		var b: Vector3 = pts[k + 1]
		var L := Vector2(b.x - a.x, b.z - a.z).length()
		var steps := maxi(1, int(L / 2.0))
		for s in steps + (1 if k == pts.size() - 2 else 0):
			var t := float(s) / steps
			var p := a.lerp(b, t)
			var dir := Vector2(b.x - a.x, b.z - a.z).normalized()
			if s == 0 and k > 0:
				var pa: Vector3 = pts[k - 1]
				dir = (dir + Vector2(a.x - pa.x, a.z - pa.z).normalized()).normalized()
			var side := Vector2(-dir.y, dir.x)
			for q in [-1.0, -0.4, 0.4, 1.0]:
				V.append(Vector3(p.x + side.x * half * q, p.y, p.z + side.y * half * q))
				N.append(Vector3.UP)
				C.append(deep.lerp(shallow, absf(q) * 0.8))
				Wt.append(Color(0, 0, 0, 0))
			if row > 0:
				var b0 := (row - 1) * 4
				var b1 := row * 4
				for q in 3:
					I.append_array(PackedInt32Array([b0 + q, b1 + q, b1 + q + 1, b0 + q, b1 + q + 1, b0 + q + 1]))
			row += 1
	var am := _mesh(V, N, C, Wt, I)
	# winding: rows advance along the flow; make sure the top faces up
	var mi := _mi(parent, "Stream", am, water_material())
	mi.set_meta("noShadow", true)
	return {"tris": I.size() / 3}
