@tool
extends EditorScenePostImport
## Inkbolt GLBs store ink/AO data in vertex colour (COLOR_0); it must not tint the albedo.

func _post_import(scene: Node) -> Object:
	for m in scene.find_children("*", "MeshInstance3D", true, false):
		var mesh: Mesh = (m as MeshInstance3D).mesh
		if mesh == null:
			continue
		for i in mesh.get_surface_count():
			var mat := mesh.surface_get_material(i) as StandardMaterial3D
			if mat:
				mat.vertex_color_use_as_albedo = false
				mat.metallic = 0.0
				mat.roughness = 0.85
	return scene
