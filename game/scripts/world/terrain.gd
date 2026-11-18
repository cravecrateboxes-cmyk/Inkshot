extends StaticBody3D
## Heightmap terrain for open regions: a bowl-shaped valley ringed by hills (natural borders, no walls),
## rolling noise, and flattened pads where buildings stand. Collision: HeightMapShape3D. Visual: one ArrayMesh.

@export var size := 257              ## vertices per side (odd for HeightMapShape3D)
@export var cell := 1.75             ## metres between vertices (257 * 1.75 = ~450 m)
@export var rim_height := 55.0       ## how high the surrounding hills rise
@export var seed_value := 7

var heights := PackedFloat32Array()
var pads: Array = []                 ## [Vector3 centre, radius, height]
var noise := FastNoiseLite.new()
var paths: Array = []                ## [[Vector2 a, Vector2 b, width]] flattened dirt roads


func add_pad(center: Vector3, radius: float) -> void:
	pads.append([center, radius])


func add_path(a: Vector2, b: Vector2, width := 6.0) -> void:
	paths.append([a, b, width])


func half() -> float:
	return (size - 1) * cell * 0.5


## World height at x,z (bilinear on the grid).
func height_at(x: float, z: float) -> float:
	var gx: float = clamp((x + half()) / cell, 0.0, size - 1.001)
	var gz: float = clamp((z + half()) / cell, 0.0, size - 1.001)
	var ix := int(gx)
	var iz := int(gz)
	var fx := gx - ix
	var fz := gz - iz
	var h00 := heights[iz * size + ix]
	var h10 := heights[iz * size + ix + 1]
	var h01 := heights[(iz + 1) * size + ix]
	var h11 := heights[(iz + 1) * size + ix + 1]
	return lerp(lerp(h00, h10, fx), lerp(h01, h11, fx), fz)


func _raw(x: float, z: float) -> float:
	var r := Vector2(x, z).length() / half()
	# Valley floor gently rolling, then rising into hills past 70% of the radius.
	var rim: float = smoothstep(0.62, 1.0, r) * rim_height
	var roll: float = noise.get_noise_2d(x, z) * 6.0 + noise.get_noise_2d(x * 3.1, z * 3.1) * 1.2
	var ridges: float = max(0.0, noise.get_noise_2d(x * 0.5 + 300.0, z * 0.5)) * 18.0 * smoothstep(0.2, 0.6, r)
	return roll + ridges + rim


func build() -> void:
	noise.seed = seed_value
	noise.frequency = 0.006
	noise.fractal_octaves = 3
	heights.resize(size * size)
	for iz in size:
		for ix in size:
			var x := ix * cell - half()
			var z := iz * cell - half()
			var h := _raw(x, z)
			# Building pads: blend toward the pad height (taken from the raw terrain at its centre).
			for p in pads:
				var c: Vector3 = p[0]
				var rad: float = p[1]
				var d := Vector2(x - c.x, z - c.z).length()
				if d < rad * 1.6:
					var k: float = 1.0 - smoothstep(rad, rad * 1.6, d)
					h = lerp(h, c.y, k)
			for pa in paths:
				var a: Vector2 = pa[0]
				var b: Vector2 = pa[1]
				var w: float = pa[2]
				var q := Vector2(x, z)
				var t: float = clamp((q - a).dot(b - a) / max(0.001, (b - a).length_squared()), 0.0, 1.0)
				var dd := q.distance_to(a.lerp(b, t))
				if dd < w * 1.5:
					h -= (1.0 - smoothstep(w * 0.5, w * 1.5, dd)) * 0.25
			heights[iz * size + ix] = h
	_collision()
	_mesh()


## Resolve pad heights from the raw terrain before build(): call after adding pads with y = NAN.
func settle_pads() -> void:
	noise.seed = seed_value
	noise.frequency = 0.006
	noise.fractal_octaves = 3
	for p in pads:
		var c: Vector3 = p[0]
		if is_nan(c.y):
			p[0] = Vector3(c.x, _raw(c.x, c.z), c.z)


func _collision() -> void:
	var shape := HeightMapShape3D.new()
	shape.map_width = size
	shape.map_depth = size
	shape.map_data = heights
	var cs := CollisionShape3D.new()
	cs.shape = shape
	cs.scale = Vector3(cell, 1.0, cell)
	add_child(cs)


func _mesh() -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var grass := Color(0.46, 0.62, 0.32)
	var grass2 := Color(0.56, 0.68, 0.36)
	var dirt := Color(0.62, 0.52, 0.38)
	var rock := Color(0.52, 0.5, 0.48)
	for iz in size:
		for ix in size:
			var x := ix * cell - half()
			var z := iz * cell - half()
			var h := heights[iz * size + ix]
			var c := grass.lerp(grass2, clamp(noise.get_noise_2d(x * 4.0, z * 4.0) * 0.5 + 0.5, 0.0, 1.0))
			# Slope -> rock.
			var hx := heights[iz * size + min(ix + 1, size - 1)] - h
			var hz := heights[min(iz + 1, size - 1) * size + ix] - h
			var slope: float = Vector2(hx, hz).length() / cell
			c = c.lerp(rock, smoothstep(0.55, 0.9, slope))
			for pa in paths:
				var a: Vector2 = pa[0]
				var b: Vector2 = pa[1]
				var q := Vector2(x, z)
				var t: float = clamp((q - a).dot(b - a) / max(0.001, (b - a).length_squared()), 0.0, 1.0)
				if q.distance_to(a.lerp(b, t)) < float(pa[2]) * 0.6:
					c = dirt
			var hl := heights[iz * size + max(ix - 1, 0)]
			var hr := heights[iz * size + min(ix + 1, size - 1)]
			var hd := heights[max(iz - 1, 0) * size + ix]
			var hu := heights[min(iz + 1, size - 1) * size + ix]
			st.set_normal(Vector3(hl - hr, 2.0 * cell, hd - hu).normalized())
			st.set_color(c)
			st.add_vertex(Vector3(x, h, z))
	for iz in size - 1:
		for ix in size - 1:
			var i := iz * size + ix
			st.add_index(i)
			st.add_index(i + size)
			st.add_index(i + 1)
			st.add_index(i + 1)
			st.add_index(i + size)
			st.add_index(i + size + 1)
	var mi := MeshInstance3D.new()
	mi.mesh = st.commit()
	var m := StandardMaterial3D.new()
	m.vertex_color_use_as_albedo = true
	m.roughness = 1.0
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	mi.material_override = m
	add_child(mi)
