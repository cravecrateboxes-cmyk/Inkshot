extends SceneTree
func _init() -> void:
	for f in ["fps-weapons.glb", "fps-gear.glb"]:
		var p: String = "res://assets/models/" + f
		if not ResourceLoader.exists(p):
			print("missing ", p); continue
		var r: Node = load(p).instantiate()
		print("== ", f)
		_dump(r, 0)
	quit()
func _dump(n: Node, d: int) -> void:
	if d <= 2:
		var extra := ""
		if n is Node3D: extra = " pos=%s" % [n.position]
		if n is MeshInstance3D: extra += " mesh aabb=%s mat=%s" % [n.mesh.get_aabb(), n.mesh.surface_get_material(0).resource_name if n.mesh.surface_get_material(0) else "-"]
		print("  ".repeat(d), n.name, " [", n.get_class(), "]", extra)
	for c in n.get_children(): _dump(c, d + 1)
