extends SceneTree
func _init():
	var r: Node = (load("res://assets/models/fps-troopers.glb") as PackedScene).instantiate()
	var sk: Skeleton3D = r.find_child("Skeleton3D", true, false)
	var ap: AnimationPlayer = r.find_child("AnimationPlayer", true, false)
	var all := []
	for i in sk.get_bone_count(): all.append(sk.get_bone_name(i))
	print("bones ", all.size())
	for a in ap.get_animation_list():
		var an := ap.get_animation(a)
		var have := {}
		for t in an.get_track_count():
			have[String(an.track_get_path(t)).get_slice(":", 1)] = true
		var miss := []
		for b in all:
			if not have.has(b): miss.append(b)
		print(a, " missing: ", miss.size(), " ", miss.slice(0, 12))
	quit()
