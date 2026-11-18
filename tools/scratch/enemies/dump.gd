extends SceneTree
func walk(n: Node, d: int, maxd: int) -> void:
	var s := "  ".repeat(d) + n.name + " [" + n.get_class() + "]"
	if n is Node3D:
		s += " p=" + str((n as Node3D).position) + " r=" + str((n as Node3D).rotation) + " s=" + str((n as Node3D).scale)
	if n is MeshInstance3D:
		var mi := n as MeshInstance3D
		s += " aabb=" + str(mi.mesh.get_aabb()) + " surf=" + str(mi.mesh.get_surface_count()) + " skin=" + str(mi.skin != null)
	if n is Skeleton3D:
		s += " bones=" + str((n as Skeleton3D).get_bone_count())
	if n is AnimationPlayer:
		s += " anims=" + str((n as AnimationPlayer).get_animation_list())
	print(s)
	if d < maxd:
		for c in n.get_children():
			walk(c, d + 1, maxd)
func _init():
	for f in ["fps-bots", "fps-troopers"]:
		var p = load("res://assets/models/" + f + ".glb")
		var r = p.instantiate()
		print("==== ", f)
		walk(r, 0, 4)
	quit()
