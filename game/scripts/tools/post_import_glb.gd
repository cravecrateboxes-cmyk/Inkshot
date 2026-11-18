@tool
extends EditorScenePostImport
## Post-import step for the Inkbolt model GLBs (assets/models/fps-*.glb, converted by tools/dequantize_glb.mjs).
##
## What Inkbolt's assets.js does at load time and where it lives here:
##   - attributes become plain floats, _HULL becomes aHull          -> tools/dequantize_glb.mjs (NORMAL + UV2.x on shell vertices)
##   - one toon material per family on its palette texture           -> InkLook.convert() at run time (scripts/look/ink_look.gd)
## This script only adds what the shaders need and the glTF importer cannot carry:
##   CUSTOM0.xyz = the vertex position in mesh space before skinning. three.js shaders read the raw `position`
##   attribute for object-space effects (gun grain, grime and skin patterns in gunskins.js: vIbP = position), and on a
##   skinned mesh Godot only hands the shader the skinned position.
## The imported StandardMaterial3D is left untouched: it only carries the palette texture; nothing renders with it
## after InkLook.convert().

func _post_import(scene: Node) -> Object:
	var done := {}
	for m in scene.find_children("*", "MeshInstance3D", true, false):
		var mesh := (m as MeshInstance3D).mesh as ArrayMesh
		if mesh == null or done.has(mesh):
			continue
		done[mesh] = true
		_add_rest_position(mesh)
	return scene


func _add_rest_position(mesh: ArrayMesh) -> void:
	var surfs: Array = []
	for i in mesh.get_surface_count():
		surfs.append({
			"arrays": mesh.surface_get_arrays(i),
			"format": mesh.surface_get_format(i),
			"prim": mesh.surface_get_primitive_type(i),
			"mat": mesh.surface_get_material(i),
			"name": mesh.surface_get_name(i),
		})
	mesh.clear_surfaces()
	for s: Dictionary in surfs:
		var arrays: Array = s["arrays"]
		var verts: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		var rest := PackedFloat32Array()
		rest.resize(verts.size() * 4)
		for k in verts.size():
			var v: Vector3 = verts[k]
			rest[k * 4] = v.x
			rest[k * 4 + 1] = v.y
			rest[k * 4 + 2] = v.z
			rest[k * 4 + 3] = 0.0
		arrays[Mesh.ARRAY_CUSTOM0] = rest
		var fmt: int = s["format"]
		var flags: int = Mesh.ARRAY_CUSTOM_RGBA_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT
		if fmt & Mesh.ARRAY_FLAG_USE_8_BONE_WEIGHTS:
			flags |= Mesh.ARRAY_FLAG_USE_8_BONE_WEIGHTS
		mesh.add_surface_from_arrays(s["prim"], arrays, [], {}, flags)
		var idx := mesh.get_surface_count() - 1
		mesh.surface_set_material(idx, s["mat"])
		mesh.surface_set_name(idx, s["name"])
