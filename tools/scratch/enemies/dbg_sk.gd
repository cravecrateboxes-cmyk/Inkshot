extends SceneTree
func _init():
	var r: Node = (load("res://assets/models/fps-troopers.glb") as PackedScene).instantiate()
	root.add_child(r)
	var sk: Skeleton3D = r.find_child("Skeleton3D", true, false)
	var s1 := sk.find_bone("DEF-spine.001"); var hd := sk.find_bone("DEF-hand.L"); var s2 := sk.find_bone("DEF-spine.002"); var s3 := sk.find_bone("DEF-spine.003")
	print("rest s1 ", sk.get_bone_rest(s1).origin, " s2 ", sk.get_bone_rest(s2).origin, " s3 ", sk.get_bone_rest(s3).origin)
	print("glob s1 ", sk.get_bone_global_pose(s1).origin, " s2 ", sk.get_bone_global_pose(s2).origin, " s3 ", sk.get_bone_global_pose(s3).origin, " hand ", sk.get_bone_global_pose(hd).origin)
	sk.set_bone_pose_rotation(s1, Quaternion(Vector3.UP, 0.5) * sk.get_bone_pose_rotation(s1))
	sk.force_update_all_bone_transforms()
	print("after s1 turn hand ", sk.get_bone_global_pose(hd).origin)
	sk.set_bone_pose_rotation(s3, Quaternion(Vector3.UP, 0.5) * sk.get_bone_pose_rotation(s3))
	print("after s3 turn hand ", sk.get_bone_global_pose(hd).origin)
	quit()
