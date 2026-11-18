extends Node3D
## Look smoke bench: every shader variant in one small scene (code-built floor and box with an ink hull, a kit prop,
## a robot, a decal quad, a classic toon ball), drawn twice: without and with Godot sun shadows (the *_lit variants).
##   tools/gd.sh shot res://scenes/bench/look_smoke.tscn -- --out <dir>
## Saves <dir>/look_smoke_plain.png and <dir>/look_smoke_shadows.png.

var _cam: Camera3D
var _root: Node3D


func _arg(name: String, def: String) -> String:
	var a := OS.get_cmdline_user_args()
	var i := a.find("--" + name)
	return a[i + 1] if i >= 0 and i + 1 < a.size() else def


func _ready() -> void:
	_cam = Camera3D.new()
	add_child(_cam)
	_cam.current = true
	InkLook.setup_world_view(get_viewport(), _cam, "high", 0xD5E3F0)
	_cam.fov = InkLook.vfov(100.0, 16.0 / 9.0)
	_cam.look_at_from_position(Vector3(4.5, 2.6, 6.0), Vector3(0, 0.8, 0))
	var post := InkLook.install_post(_cam)
	post.noise = false
	var env := {"sky": ["#8ED2FF", "#FFF1D6"], "sun": [0.5, 0.8, 0.35], "fog": {"color": "#D5E3F0", "far": 420}}
	var out := _arg("out", "user://")
	for pass_name: String in ["plain", "shadows"]:
		InkLook.sun_shadows = pass_name == "shadows"
		if _root != null:
			_root.queue_free()
		_root = Node3D.new()
		add_child(_root)
		_build()
		InkLook.begin_level("mountains", env, post)
		for i in 6:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(out.path_join("look_smoke_%s.png" % pass_name))
		print("SMOKE saved ", pass_name)
	get_tree().quit()


func _box_mesh(size: Vector3, hull := true) -> ArrayMesh:
	var v := PackedVector3Array()
	var n := PackedVector3Array()
	var uv2 := PackedVector2Array()
	var col := PackedColorArray()
	var idx := PackedInt32Array()
	var h := size * 0.5
	# render.js Geo.box faces
	var faces := [
		[Vector3(1, 0, 0), [[1, -1, 1], [1, -1, -1], [1, 1, -1], [1, 1, 1]]],
		[Vector3(-1, 0, 0), [[-1, -1, -1], [-1, -1, 1], [-1, 1, 1], [-1, 1, -1]]],
		[Vector3(0, 1, 0), [[-1, 1, 1], [1, 1, 1], [1, 1, -1], [-1, 1, -1]]],
		[Vector3(0, -1, 0), [[-1, -1, -1], [1, -1, -1], [1, -1, 1], [-1, -1, 1]]],
		[Vector3(0, 0, 1), [[-1, -1, 1], [1, -1, 1], [1, 1, 1], [-1, 1, 1]]],
		[Vector3(0, 0, -1), [[1, -1, -1], [-1, -1, -1], [-1, 1, -1], [1, 1, -1]]]]
	for F: Array in faces:
		var b := v.size()
		for p: Array in F[1]:
			v.append(Vector3(p[0] * h.x, p[1] * h.y, p[2] * h.z))
			n.append(F[0])
			uv2.append(Vector2.ZERO)
		# three.js (b, b+1, b+2), (b, b+2, b+3) is counter-clockwise; Godot front faces are clockwise
		idx.append_array(PackedInt32Array([b, b + 2, b + 1, b, b + 3, b + 2]))
	if hull:
		InkLook.add_box_hull(v, n, uv2, idx, Vector3.ZERO, size)
	for i in v.size():
		col.append(Color.WHITE)
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = v
	arrays[Mesh.ARRAY_NORMAL] = n
	arrays[Mesh.ARRAY_TEX_UV2] = uv2
	arrays[Mesh.ARRAY_COLOR] = col
	arrays[Mesh.ARRAY_INDEX] = idx
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	return m


func _build() -> void:
	var sun := DirectionalLight3D.new()
	_root.add_child(sun)
	sun.look_at_from_position(Vector3(0.5, 0.8, 0.35) * 40.0, Vector3.ZERO)
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 60.0
	# code-built floor (zones.js Z.mat: toonMaterial({ look: 'world', surf: { flat } }))
	var floor_mi := MeshInstance3D.new()
	floor_mi.mesh = _box_mesh(Vector3(30, 0.2, 30), false)
	floor_mi.position.y = -0.1
	floor_mi.material_override = InkLook.toon_material({"look": "world", "surf": InkLook.surf_flat(13, 0.25), "color": 0xF2F4F8})
	_root.add_child(floor_mi)
	# a crate with its own ink shell, and a slab floating above the robot (shadow caster)
	var crate := MeshInstance3D.new()
	crate.mesh = _box_mesh(Vector3(1.2, 1.2, 1.2))
	crate.position = Vector3(-2.2, 0.6, 0.5)
	crate.material_override = InkLook.toon_material({"look": "world", "surf": InkLook.surf_flat(4, 0.16), "color": 0xC98A4B})
	_root.add_child(crate)
	var slab := MeshInstance3D.new()
	slab.mesh = _box_mesh(Vector3(1.6, 0.15, 1.6))
	slab.position = Vector3(1.4, 2.6, 0.6)
	slab.material_override = InkLook.toon_material({"look": "world", "surf": InkLook.surf_flat(3, 0.38), "color": 0x3B7BD9})
	_root.add_child(slab)
	# shared world props
	var common: Node3D = load("res://assets/models/fps-common.glb").instantiate()
	_root.add_child(common)
	InkLook.convert(common, "world")
	var x := -4.0
	for c in common.get_children():
		if c is MeshInstance3D and (c as MeshInstance3D).get_aabb().get_longest_axis_size() < 3.0:
			(c as Node3D).position = Vector3(x, 0, -3.0)
			x += 2.0
		elif c is Node3D:
			(c as Node3D).visible = false   # clouds, hills: backdrop pieces far larger than this scene
			print("SMOKE skipped ", c.name)
	# a robot, parts as they sit in the GLB
	var bots: Node3D = load("res://assets/models/fps-bots.glb").instantiate()
	_root.add_child(bots)
	var lights: Array = []
	for c in bots.get_children():
		var nm := String(c.name)
		if c is Node3D and not nm.begins_with("BOT_GUNNER"):
			(c as Node3D).visible = false
		if nm.ends_with("_Light"):
			lights.append(nm)
	InkLook.convert(bots, "actor", {"light_names": lights})
	bots.position = Vector3(0.6, 0, 0.8)
	bots.rotation.y = 0.6
	# a decal quad on the floor (dress.js), tinted through the vertex colour
	var img := Image.create(64, 64, true, Image.FORMAT_RGBA8)
	for py in 64:
		for px in 64:
			var d := Vector2(px - 31.5, py - 31.5).length() / 32.0
			img.set_pixel(px, py, Color(1, 1, 1, clampf(1.2 - d * 1.2, 0.0, 1.0)))
	img.generate_mipmaps()
	var quad := MeshInstance3D.new()
	var qm := PlaneMesh.new()
	qm.size = Vector2(2.2, 2.2)
	quad.mesh = qm
	quad.position = Vector3(2.6, 0.01, 2.6)
	var dmat := InkLook.toon_material({"look": "decal", "map": ImageTexture.create_from_image(img), "surf": InkLook.surf_flat(1, 0.12), "color": 0x4A3A2A, "vertex_colors": false})
	quad.material_override = dmat
	quad.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_root.add_child(quad)
	# classic toon ramp (look 'none'): a ball
	var ball := MeshInstance3D.new()
	var sm := SphereMesh.new()
	sm.radius = 0.5
	sm.height = 1.0
	ball.mesh = sm
	ball.position = Vector3(-0.8, 0.5, 2.6)
	ball.material_override = InkLook.toon_material({"color": InkLook.PAL["teal"], "vertex_colors": false})
	_root.add_child(ball)
