extends SceneTree
func _init():
	var r: Node = (load("res://assets/models/fps-troopers.glb") as PackedScene).instantiate()
	root.add_child(r)
	var sk: Skeleton3D = r.find_child("Skeleton3D", true, false)
	print("show_rest_only ", sk.show_rest_only, " modifiers ", sk.get_child_count(), " ", sk.get_children())
	var s1 := sk.find_bone("DEF-spine.001"); var hd := sk.find_bone("DEF-hand.L")
	print("p0 ", sk.get_bone_pose_rotation(s1), " hand ", sk.get_bone_global_pose(hd).origin)
	sk.set_bone_pose_rotation(s1, Quaternion(Vector3.UP, 0.5))
	print("p1 ", sk.get_bone_pose_rotation(s1), " hand ", sk.get_bone_global_pose(hd).origin, " s1g ", sk.get_bone_global_pose(s1).basis.get_euler())
	sk.set_bone_pose_rotation(s1, Quaternion(Vector3.RIGHT, 0.5))
	print("p2 hand ", sk.get_bone_global_pose(hd).origin)
	quit()
