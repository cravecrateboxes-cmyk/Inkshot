extends Node3D
## Farmlands bench: builds the Farmlands map (FarmlandsWorld) with the map look and the post grade, and saves
## screenshots from named viewpoints, an overhead map, performance numbers, or contact sheets of kit pieces.
##   tools/gd.sh shot res://scenes/bench/farmlands_bench.tscn -- --views --out=/abs/dir [--only=drop,village] [--boxes]
##   tools/gd.sh shot res://scenes/bench/farmlands_bench.tscn -- --overhead --out=/abs/dir
##   tools/gd.sh shot res://scenes/bench/farmlands_bench.tscn -- --perf --out=/abs/dir     (monitors at every view)
##   tools/gd.sh shot res://scenes/bench/farmlands_bench.tscn -- --cam=x,y,z,yaw,pitch --shot=/abs/a.png
##   W=640 H=480 tools/gd.sh shot res://scenes/bench/farmlands_bench.tscn -- --sheet=/abs/list.txt --out=/abs/dir
##       (one picture per piece of the list, named <piece>.png, framed from the front-left above, on grass)
## --frames=n frames drawn before each shot (default 6). --nopost: no post grade. --time=s: rotors / clouds advanced.

## named viewpoints: [name, x, y (eye above ground when < 0: -eye), z, yaw, pitch, note]
const VIEWS := [
	["drop", 0.0, -1.7, 166.0, 0.06, -0.02, "the drop point: turbines left, the factory stacks ahead, the relay tower right"],
	["village", -29.0, -1.6, 66.0, 0.55, -0.05, "the village square from the main road"],
	["fields", 14.1, -1.55, 140.4, -1.45, -0.12, "wheat, hedgerows, the ploughed field"],
	["stream", -8.0, -1.6, 136.0, 0.55, -0.06, "the stream and the main road bridge"],
	["windmills", -92.0, -1.6, 12.0, 0.8, 0.1, "the windmill ridge from the west road"],
	["factory", -4.0, -1.6, -50.0, 0.1, 0.06, "the factory yard from the gate"],
	["relay", 87.0, -1.6, 21.0, -1.0, -0.02, "the relay camp on the east ridge"],
	["evac", -87.9, -1.7, 123.1, -2.11, -0.12, "the evac field"],
	["wheat_40m", 8.0, -1.55, 160.0, -0.87, -0.1, "the wheat field by the drop from 40 m"],
	["corn", -6.0, -1.55, 18.0, 0.15, -0.1, "standing in the maize north of the village"],
	["cabbage", -68.0, -1.55, 84.0, 0.9, -0.3, "the cabbage field west of the village"],
	["border", -150.0, -1.6, 70.0, 1.9, 0.04, "the west woods: wooded hills, the far mountains, no wall"],
	["border_n", 20.0, -1.6, -150.0, 0.2, 0.05, "north edge behind the factory"],
]

var fw: FarmlandsWorld
var cam: Camera3D
var post: InkPost
var frames := 6


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var out := "/tmp"
	var views := false
	var only := PackedStringArray()
	var sheet := ""
	var overhead := false
	var perf := false
	var use_post := true
	var cams: Array = []
	var boxes := false
	var check := false
	var time := 0.0
	for a in args:
		if a.begins_with("--out="):
			out = a.substr(6)
		elif a == "--views":
			views = true
		elif a.begins_with("--only="):
			only = a.substr(7).split(",")
		elif a.begins_with("--sheet="):
			sheet = a.substr(8)
		elif a == "--overhead":
			overhead = true
		elif a == "--perf":
			perf = true
		elif a == "--nopost":
			use_post = false
		elif a == "--check":
			check = true
		elif a == "--boxes":
			boxes = true
		elif a.begins_with("--frames="):
			frames = maxi(1, int(a.substr(9)))
		elif a.begins_with("--time="):
			time = float(a.substr(7))
		elif a.begins_with("--cam="):
			var c := []
			for p in a.substr(6).split(","):
				c.append(float(p))
			cams.append({"cam": c})
		elif a.begins_with("--shot="):
			if not cams.is_empty():
				cams[cams.size() - 1]["shot"] = a.substr(7)
	DirAccess.make_dir_recursive_absolute(out)
	cam = Camera3D.new()
	cam.keep_aspect = Camera3D.KEEP_HEIGHT
	cam.near = 0.1
	cam.rotation_order = EULER_ORDER_YXZ
	cam.fov = InkLook.vfov(100.0, 16.0 / 9.0)
	add_child(cam)
	cam.make_current()
	InkLook.auto_update = false
	InkLook.setup_world_view(get_viewport(), cam, "high", 0xD3E0E8)
	post = InkLook.install_post(cam) if use_post else null
	if sheet != "":
		await _sheet(sheet, out)
		get_tree().quit()
		return
	var t0 := Time.get_ticks_msec()
	fw = FarmlandsWorld.new()
	add_child(fw)
	fw.build(true)
	print("farmlands_bench: built ", JSON.stringify(fw.report))
	if check:
		await _check()
		get_tree().quit()
		return
	fw.begin_look(post, fw.player_start["pos"])
	print("farmlands_bench: look ", JSON.stringify(fw.look.report), " total ", Time.get_ticks_msec() - t0, " ms")
	cam.environment = InkLook.make_environment(fw.look.clear_color())
	cam.far = fw.look.camera_far()
	if time > 0.0:
		fw.update(time, cam, fw.player_start["pos"])
	if boxes:
		_boxes()
	var jobs: Array = []
	if views:
		for v: Array in VIEWS:
			if only.is_empty() or only.has(String(v[0])):
				jobs.append({"name": v[0], "cam": [v[1], v[2], v[3], v[4], v[5]], "shot": out.path_join("farm-%s.png" % v[0])})
	for c: Dictionary in cams:
		jobs.append({"name": String(c.get("shot", "cam")).get_file().get_basename(), "cam": c["cam"], "shot": c.get("shot", out.path_join("cam.png"))})
	var perf_rows: Array = []
	for j: Dictionary in jobs:
		var c: Array = j["cam"]
		var y: float = c[1]
		var px: float = c[0]
		var pz: float = c[2]
		if y < 0.0:
			# a named view stands where a player could: the first spot near the asked one with 14 m clear ahead
			var eye := -y
			var p2 := _clear_eye(px, pz, eye, c[3], c[4])
			px = p2.x
			pz = p2.y
			y = fw.floor_at(px, pz) + eye
		cam.position = Vector3(px, y, pz)
		cam.rotation = Vector3(c[4], c[3], 0.0)
		var feet := cam.position - Vector3(0, ZoneWorld.EYE, 0)
		for i in frames:
			fw.update(1.0 / 60.0, cam, feet)
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var img := get_viewport().get_texture().get_image()
		img.save_png(j["shot"])
		print("farmlands_bench: shot ", j["shot"])
		if perf:
			perf_rows.append(await _measure(String(j["name"]), feet))
	if overhead:
		await _overhead(out)
	if perf:
		var f := FileAccess.open(out.path_join("perf.json"), FileAccess.WRITE)
		f.store_string(JSON.stringify(perf_rows, "  "))
		print("farmlands_bench: perf ", JSON.stringify(perf_rows))
	get_tree().quit()


## the enemy contract: the box world (what EnemyWorld reads) against Godot physics (what bullets and the player
## meet) and against the drawn ground; garrison posts free and on the map. Headless:
##   tools/gd.sh run res://scenes/bench/farmlands_bench.tscn -- --check
func _check() -> void:
	await get_tree().physics_frame
	await get_tree().physics_frame
	var W := fw.box_world
	var space := get_world_3d().direct_space_state
	var rng := RandomNumberGenerator.new()
	rng.seed = 7
	var n := 400
	var agree := 0
	var both_miss := 0
	var worst := 0.0
	var fails: Array = []
	for i in n:
		var A: Dictionary = fw.fight_areas[rng.randi() % fw.fight_areas.size()]
		var ox := float(A["ox"]) + rng.randf() * float(A["w"])
		var oz := float(A["oz"]) + rng.randf() * float(A["h"])
		var oy := fw.height_at(ox, oz) + rng.randf_range(0.6, 2.0)
		var a := rng.randf() * TAU
		var d := Vector3(sin(a), rng.randf_range(-0.12, 0.05), cos(a)).normalized()
		var L := 60.0
		var hit_bw := W.ray(ox, oy, oz, d.x, d.y, d.z, L)
		var t_bw := W.hit_t if hit_bw else INF
		var q := PhysicsRayQueryParameters3D.create(Vector3(ox, oy, oz), Vector3(ox, oy, oz) + d * L, 2)
		var r := space.intersect_ray(q)
		var t_ph := (r["position"] as Vector3).distance_to(Vector3(ox, oy, oz)) if not r.is_empty() else INF
		if not hit_bw and r.is_empty():
			both_miss += 1
			agree += 1
		elif hit_bw and not r.is_empty() and absf(t_bw - t_ph) < 0.6:
			agree += 1
			worst = maxf(worst, absf(t_bw - t_ph))
		else:
			fails.append([snappedf(ox, 0.1), snappedf(oy, 0.1), snappedf(oz, 0.1), snappedf(a, 0.01), t_bw, t_ph])
	print("farmlands_bench: CHECK rays box world vs physics: ", agree, " / ", n, " agree (", both_miss, " both clear), worst gap ", snappedf(worst, 0.01), " m")
	for f in fails.slice(0, 8):
		print("farmlands_bench: CHECK ray mismatch ", f)
	# floor_at against the drawn ground (bilinear field vs the mesh's triangles: both on the same 1 m corners)
	var dmax := 0.0
	var nchk := 0
	for i in 2000:
		var x := rng.randf_range(-180.0, 180.0)
		var z := rng.randf_range(-180.0, 200.0)
		var q2 := PhysicsRayQueryParameters3D.create(Vector3(x, 300, z), Vector3(x, -10, z), 1)
		var r2 := space.intersect_ray(q2)
		if not r2.is_empty() and (r2["collider"] as Node).name == "Ground":
			dmax = maxf(dmax, absf(float((r2["position"] as Vector3).y) - W.ground_at(x, z)))
			nchk += 1
	print("farmlands_bench: CHECK ground_at vs the physics height map at ", nchk, " open points: worst ", snappedf(dmax, 0.001), " m")
	var bad := 0
	for g: Dictionary in fw.garrisons:
		var out := PackedInt32Array()
		W.query(float(g["x"]) - 0.5, float(g["z"]) - 0.5, float(g["x"]) + 0.5, float(g["z"]) + 0.5, out)
		for id in out:
			if W.no_ray[id] == 0 and float(g["x"]) > W.bx0[id] and float(g["x"]) < W.bx1[id] and float(g["z"]) > W.bz0[id] and float(g["z"]) < W.bz1[id] and W.by0[id] < fw.height_at(g["x"], g["z"]) + 1.8:
				bad += 1
				print("farmlands_bench: CHECK garrison inside a box ", g)
				break
	var types := {}
	for g: Dictionary in fw.garrisons:
		types[g["type"]] = int(types.get(g["type"], 0)) + 1
	print("farmlands_bench: CHECK garrisons ", fw.garrisons.size(), " (", bad, " inside boxes) ", JSON.stringify(types), " areas ", fw.fight_areas.size())


func _clear_eye(x: float, z: float, eye: float, yaw: float, pitch: float) -> Vector2:
	var W := fw.box_world
	var d := Vector3(-sin(yaw) * cos(pitch), sin(pitch), -cos(yaw) * cos(pitch))
	for r in range(0, 24, 2):
		for k in (1 if r == 0 else 8):
			var a := TAU * k / 8.0
			var px := x + cos(a) * r
			var pz := z + sin(a) * r
			var py := fw.floor_at(px, pz) + eye
			var out := PackedInt32Array()
			W.query(px - 1.0, pz - 1.0, px + 1.0, pz + 1.0, out)
			var inside := false
			for id in out:
				if W.no_ray[id] == 0 and px > W.bx0[id] - 0.8 and px < W.bx1[id] + 0.8 and pz > W.bz0[id] - 0.8 and pz < W.bz1[id] + 0.8 and W.by1[id] > py - eye:
					inside = true
			if inside:
				continue
			if W.ray(px, py, pz, d.x, d.y, d.z, 14.0) and W.hit_box >= 0:
				continue
			if r > 0:
				print("farmlands_bench: view moved %d m to (%.1f, %.1f) for a clear sight line" % [r, px, pz])
			return Vector2(px, pz)
	return Vector2(x, z)


## Godot's monitors at the current view, averaged over a few frames (software rendering here: frame times are of
## this machine, draw calls / primitives / objects are what a GPU would get)
func _measure(name: String, feet: Vector3) -> Dictionary:
	var acc := {"draw_calls": 0.0, "primitives": 0.0, "objects": 0.0}
	var n := 6
	var t_cpu := 0.0
	for i in n:
		var t := Time.get_ticks_usec()
		fw.update(1.0 / 60.0, cam, feet)
		t_cpu += Time.get_ticks_usec() - t
		await get_tree().process_frame
		await RenderingServer.frame_post_draw
		acc["draw_calls"] += Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)
		acc["primitives"] += Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)
		acc["objects"] += Performance.get_monitor(Performance.RENDER_TOTAL_OBJECTS_IN_FRAME)
	# what the frame holds, by kind (frustum + visibility range test on every mesh of the level)
	var planes := cam.get_frustum()
	var by := {}
	var stack: Array[Node] = [fw.level_root]
	while not stack.is_empty():
		var nd: Node = stack.pop_back()
		for c in nd.get_children():
			stack.append(c)
		var gi := nd as GeometryInstance3D
		if gi == null or not gi.is_visible_in_tree():
			continue
		var bb := gi.global_transform * gi.get_aabb()
		var inside := true
		for pl: Plane in planes:
			var pv := bb.get_support(-pl.normal)
			if pl.is_point_over(pv):
				inside = false
				break
		if not inside:
			continue
		var dc := cam.global_position.distance_to(bb.get_center())
		if (gi.visibility_range_end > 0.0 and dc > gi.visibility_range_end) or dc < gi.visibility_range_begin:
			continue
		var tris := 0
		if gi is MeshInstance3D:
			var m := (gi as MeshInstance3D).mesh
			if m is ArrayMesh:
				tris = (m as ArrayMesh).surface_get_array_index_len(0) / 3
		elif gi is MultiMeshInstance3D:
			var mm := (gi as MultiMeshInstance3D).multimesh
			tris = mm.instance_count * (mm.mesh as ArrayMesh).surface_get_array_index_len(0) / 3
		var k := String(gi.name).split("_")[0]
		if gi is MultiMeshInstance3D:
			k = String(gi.name).rsplit("_", true, 2)[0]
		by[k] = int(by.get(k, 0)) + tris
	var ks := by.keys()
	ks.sort_custom(func(a: String, b: String) -> bool: return int(by[a]) > int(by[b]))
	var top := {}
	for i in mini(10, ks.size()):
		top[ks[i]] = by[ks[i]]
	return {"view": name, "breakdown": top, "draw_calls": acc["draw_calls"] / n, "primitives": acc["primitives"] / n, "objects": acc["objects"] / n,
		"update_ms": t_cpu / n / 1000.0, "frame_ms_software": Performance.get_monitor(Performance.TIME_PROCESS) * 1000.0,
		"video_mem_mb": Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0}


func _overhead(out: String) -> void:
	var c2 := Camera3D.new()
	c2.projection = Camera3D.PROJECTION_ORTHOGONAL
	c2.keep_aspect = Camera3D.KEEP_HEIGHT
	c2.size = 430.0
	c2.near = 1.0
	c2.far = 900.0
	add_child(c2)
	c2.environment = cam.environment
	c2.global_transform = Transform3D(Basis.from_euler(Vector3(-PI / 2, 0, 0)), Vector3(0, 400, 15))
	c2.make_current()
	if post != null:
		InkLook.install_post(c2)
	InkLook.fog["on"] = false
	InkLook.refresh()
	# the sky dome is a sphere round the origin: an orthographic camera 400 m up sees it from outside (the sun's
	# glow showed as a white blob in the middle of the map)
	# (the dust motes, a box round the camera, likewise: seen from 400 m they bloom into a white blob)
	var sky := fw.look.zl.sky if fw.look != null and fw.look.zl != null else null
	var dust := fw.look.zl.dust if fw.look != null and fw.look.zl != null else null
	if sky != null:
		sky.visible = false
	if dust != null:
		dust.visible = false
	for i in frames:
		fw.update(1.0 / 60.0, c2, Vector3(0, 0, 0))
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(out.path_join("farm-overhead.png"))
	print("farmlands_bench: shot ", out.path_join("farm-overhead.png"))
	InkLook.fog["on"] = true
	InkLook.refresh()
	if sky != null:
		sky.visible = true
	if dust != null:
		dust.visible = true
	cam.make_current()


func _boxes() -> void:
	var W := fw.box_world
	var im := ImmediateMesh.new()
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.vertex_color_use_as_albedo = true
	im.surface_begin(Mesh.PRIMITIVE_LINES, mat)
	for id in W.count:
		var col := Color(1.0, 0.45, 0.0)
		if W.walk[id] == 1:
			col = Color(0.1, 0.9, 0.2)
		elif W.no_ray[id] == 1:
			col = Color(0.2, 0.4, 1.0)
		elif W.kinds[W.kind[id]] == "wall":
			col = Color(1.0, 0.1, 0.1)
		var a := Vector3(W.bx0[id], W.by0[id], W.bz0[id])
		var b := Vector3(W.bx1[id], minf(W.by1[id], W.by0[id] + 40.0), W.bz1[id])
		var p := [Vector3(a.x, a.y, a.z), Vector3(b.x, a.y, a.z), Vector3(b.x, a.y, b.z), Vector3(a.x, a.y, b.z), Vector3(a.x, b.y, a.z), Vector3(b.x, b.y, a.z), Vector3(b.x, b.y, b.z), Vector3(a.x, b.y, b.z)]
		for e: Array in [[0, 1], [1, 2], [2, 3], [3, 0], [4, 5], [5, 6], [6, 7], [7, 4], [0, 4], [1, 5], [2, 6], [3, 7]]:
			im.surface_set_color(col); im.surface_add_vertex(p[e[0]])
			im.surface_set_color(col); im.surface_add_vertex(p[e[1]])
	im.surface_end()
	var mi := MeshInstance3D.new()
	mi.mesh = im
	add_child(mi)


# ------------------------------------------------------------------------------------------------ contact sheets

func _sheet(list_file: String, out: String) -> void:
	var names: Array = []
	for line in FileAccess.get_file_as_string(list_file).split("\n"):
		line = line.strip_edges()
		if line != "" and not line.begins_with("#"):
			names.append(line)
	var root := Node3D.new()
	root.name = "SheetRoot"
	add_child(root)
	# a grass floor 400 m wide
	var T := FarmTerrain.new()
	var V := PackedVector3Array()
	var N := PackedVector3Array()
	var C := PackedColorArray()
	var Wt := PackedColorArray()
	var I := PackedInt32Array()
	var n := 40
	for r in n + 1:
		for c in n + 1:
			V.append(Vector3(-200 + c * 10.0, 0.0, -200 + r * 10.0)); N.append(Vector3.UP)
			C.append(Color.html("#82A24D").lerp(Color.html("#93AE58"), randf() * 0.5)); Wt.append(Color(1, 0, 0, 0))
	for r in n:
		for c in n:
			var a := r * (n + 1) + c
			I.append_array(PackedInt32Array([a, a + 1, a + n + 2, a, a + n + 2, a + n + 1]))
	FarmGround._mi(root, "Floor", FarmGround._mesh(V, N, C, Wt, I), FarmGround.ground_material())
	var kit := FarmKit.new(ZoneBoxWorld.new(), null)
	var nodes := {}
	for nm: String in names:
		var P := kit.arrays(nm)
		if P.is_empty():
			print("farmlands_bench: sheet: no piece ", nm)
			continue
		var mi := MeshInstance3D.new()
		mi.mesh = P["mesh"]
		mi.material_override = kit.material(FarmKit.family(nm))
		mi.visible = false
		root.add_child(mi)
		nodes[nm] = mi
	var lk := FarmLook.new()
	add_child(lk)
	lk.begin(root, ZoneBoxWorld.new(), [], post, Vector3.ZERO)
	cam.environment = InkLook.make_environment(lk.clear_color())
	cam.far = 3000.0
	for nm: String in nodes:
		var mi: MeshInstance3D = nodes[nm]
		mi.visible = true
		var bb := mi.get_aabb()
		var r := maxf(bb.size.length() * 0.5, 0.5)
		var ctr := bb.get_center()
		var yaw := 0.6
		var pitch := -0.3
		var dist := r / tan(deg_to_rad(cam.fov) * 0.5) * 1.05
		var dir := Vector3(-sin(yaw) * cos(pitch), sin(pitch), -cos(yaw) * cos(pitch))
		cam.position = ctr - dir * dist
		cam.rotation = Vector3(pitch, yaw, 0.0)
		if lk.shadows != null and lk.shadows.on:
			lk.shadows.refit(ctr, true)
		for i in 3:
			lk.update(1.0 / 60.0, cam, ctr)
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var img := get_viewport().get_texture().get_image()
		img.save_png(out.path_join(nm.replace(":", "__") + ".png"))
		mi.visible = false
	print("farmlands_bench: sheet done ", nodes.size())
