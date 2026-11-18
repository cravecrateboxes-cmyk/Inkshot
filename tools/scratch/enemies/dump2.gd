extends SceneTree
func walk(n: Node, d: int) -> void:
	if not (n is MeshInstance3D):
		var s := "  ".repeat(d) + n.name + " [" + n.get_class() + "]"
		if n is Node3D: s += " p=" + str((n as Node3D).position) + " r=" + str((n as Node3D).rotation)
		if n is BoneAttachment3D: s += " bone=" + (n as BoneAttachment3D).bone_name
		print(s)
	for c in n.get_children():
		walk(c, d + 1)
func _init():
	var r = load("res://assets/models/fps-troopers.glb").instantiate()
	walk(r, 0)
	var sk: Skeleton3D = r.find_child("Skeleton3D", true, false)
	var names := []
	for i in sk.get_bone_count():
		names.append("%d:%s<%d" % [i, sk.get_bone_name(i), sk.get_bone_parent(i)])
	print(" ".join(names))
	var ap: AnimationPlayer = r.find_child("AnimationPlayer", true, false)
	for a in ap.get_animation_list():
		var an := ap.get_animation(a)
		var kinds := {}
		for t in an.get_track_count():
			kinds[an.track_get_type(t)] = kinds.get(an.track_get_type(t), 0) + 1
		print(a, " len=", an.length, " tracks=", an.get_track_count(), " loop=", an.loop_mode, " kinds=", kinds, " first=", an.track_get_path(0))
	var m: MeshInstance3D = r.find_child("TROOPER", true, false)
	print("fmt ", m.mesh.surface_get_format(0), " skin binds ", m.skin.get_bind_count() if m.skin else -1)
	quit()
