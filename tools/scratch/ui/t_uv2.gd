extends SceneTree
func _init() -> void:
	for spec: Array in [["weapons", "WPN_PIP"], ["weapons", "WPN_EAXE"], ["gear", "GEAR_Grip"], ["gear", "GEAR_Mag"], ["gear", "GEAR_Acid"]]:
		var r: Node = load("res://assets/models/fps-%s.glb" % spec[0]).instantiate()
		var mi: MeshInstance3D = r.find_child(spec[1], true, false)
		var arr: Array = mi.mesh.surface_get_arrays(0)
		var uv2: PackedVector2Array = arr[Mesh.ARRAY_TEX_UV2]
		var mn := 1e9; var mx := -1e9; var n := 0; var sum := 0.0
		for v in uv2:
			if v.x > 0.0:
				mn = minf(mn, v.x); mx = maxf(mx, v.x); n += 1; sum += v.x
		print(spec[1], " verts=", uv2.size(), " hull=", n, " uv2.x min=", mn, " max=", mx, " avg=", sum / maxf(n, 1))
	quit()
