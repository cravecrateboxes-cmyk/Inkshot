extends SceneTree
func _init():
	var r: Node = (load("res://assets/models/fps-troopers.glb") as PackedScene).instantiate()
	root.add_child(r)
	var sk: Skeleton3D = r.find_child("Skeleton3D", true, false)
	var s1 := sk.find_bone("DEF-spine.001"); var hd := sk.find_bone("DEF-hand.L")
	sk.set_bone_pose_rotation(s1, Quaternion(Vector3.UP, 0.5))
	print("a ", sk.get_bone_global_pose(hd).origin)
	sk.force_update_bone_child_transform(s1)
	print("b ", sk.get_bone_global_pose(hd).origin)
	sk.force_update_all_bone_transforms()
	print("c ", sk.get_bone_global_pose(hd).origin)
	print("d ", sk.get_bone_global_pose_no_override(hd).origin if sk.has_method("get_bone_global_pose_no_override") else "-")
	var t := Transform3D()
	var b := hd
	while b >= 0:
		t = sk.get_bone_pose(b) * t
		b = sk.get_bone_parent(b)
	print("manual ", t.origin)
	quit()
