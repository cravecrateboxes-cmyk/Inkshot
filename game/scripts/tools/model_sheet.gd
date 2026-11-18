extends Node3D
## Renders a contact sheet of a GLB's top-level nodes. Args: -- --glb=res://... --out=/path.png [--filter=WPN_]

func _ready() -> void:
	var glb := ""; var out := ""; var filt := ""
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--glb="): glb = a.substr(6)
		elif a.begins_with("--out="): out = a.substr(6)
		elif a.begins_with("--filter="): filt = a.substr(9)
	var env := WorldEnvironment.new(); var e := Environment.new()
	e.background_mode = Environment.BG_COLOR; e.background_color = Color(0.85, 0.87, 0.9)
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; e.ambient_light_color = Color(1, 1, 1); e.ambient_light_energy = 0.6
	env.environment = e; add_child(env)
	var sun := DirectionalLight3D.new(); sun.rotation_degrees = Vector3(-40, -30, 0); add_child(sun)
	var root: Node3D = (load(glb) as PackedScene).instantiate()
	# Group parts by their first two name tokens (BOT_GUNNER_Body + BOT_GUNNER_Gun -> one item).
	var groups := {}
	for c in root.get_children():
		if c is Node3D and (filt == "" or String(c.name).begins_with(filt)):
			var t := String(c.name).split("_")
			var key := t[0] + "_" + (t[1] if t.size() > 1 else "")
			if not groups.has(key):
				var g := Node3D.new(); g.name = key; groups[key] = g
	var items: Array = []
	for c in root.get_children().duplicate():
		if c is Node3D and (filt == "" or String(c.name).begins_with(filt)):
			var t := String(c.name).split("_")
			var key := t[0] + "_" + (t[1] if t.size() > 1 else "")
			root.remove_child(c)
			groups[key].add_child(c)
	for k in groups: items.append(groups[k])
	print("items: ", items.size(), " ", items.slice(0, 40).map(func(n): return n.name))
	var cols := int(ceil(sqrt(items.size())))
	var i := 0
	for n in items:
		add_child(n)
		var aabb := _aabb(n)
		var s: float = 1.6 / max(aabb.size.x, max(aabb.size.y, aabb.size.z), 0.01)
		n.scale *= s
		n.position = Vector3((i % cols) * 2.0, -(i / cols) * 2.0, 0) - aabb.get_center() * s
		i += 1
	var cam := Camera3D.new(); add_child(cam)
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	cam.size = cols * 2.0 + 0.5
	cam.position = Vector3((cols - 1), -(cols - 1), 20)
	for k in 8: await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png(out)
	get_tree().quit()

func _aabb(n: Node) -> AABB:
	var box := AABB(); var first := true
	for m in n.find_children("*", "MeshInstance3D", true, false) + ([n] if n is MeshInstance3D else []):
		var a: AABB = (m as MeshInstance3D).global_transform * (m as MeshInstance3D).get_aabb()
		box = a if first else box.merge(a); first = false
	return box
