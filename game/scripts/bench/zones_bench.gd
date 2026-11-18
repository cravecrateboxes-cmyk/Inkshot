extends Node3D
## Map bench: builds Inkbolt levels with ZoneWorld, dresses them with the map look (ZoneWorld.begin_look: sky, haze,
## surface detail, light volume, sun shadows, decals, clutter) and takes screenshots from fixed camera spots.
## The reference spots: python3 tools/world/ref_shots.py list <shots.json>, then
##   tools/gd.sh shot res://scenes/bench/zones_bench.tscn -- --shots=<shots.json> --out=<dir> --post --ref-shadow
##   tools/gd.sh shot res://scenes/bench/zones_bench.tscn -- --map=mountains --cam=0.5,1.55,-6.5,0,0 --shot=/abs/a.png [--cam=... --shot=...]
##   tools/gd.sh shot res://scenes/bench/zones_bench.tscn -- --shots=/abs/shots.json --out=/abs/dir [--map=greybox]
## --cam=x,y,z,yaw,pitch[,vfov]   camera position (m), yaw / pitch in radians as Inkbolt's camera.rotation.y / .x
##                                (yaw 0 looks along -Z, positive turns left; pitch positive looks up), rotation order YXZ
## --shots=file   a list written by tools/world/browser_dump.js: [{ plan, name, zone, cam: { pos, yaw, pitch, fov, far } }];
##                each becomes <out>/<plan>-<name>.png (only the plans named by --map when given)
## --zone=i       the zone the player is "in" for the next --cam (zones i - 1 .. i + 1 are drawn, as Z.setVisible);
##                default: the zone nearest to the camera
## --boxes        draw the collision boxes over the picture (solid: orange, walkable: green, bounds: blue, gates: red)
## --nav          draw the open nav nodes of the current zone
## --state=build  leave the level as zones.js buildLevel built it (default: the level-start state of game.js)
## --post         attach the look's post stack (bloom, grade, vignette, grain): needed to compare with game pictures
## --display      InkLook.display_buffer = true (colour buffer holds display values: blending / MSAA resolve as Inkbolt)
## --ref-shadow   keep the sun shadow box centred on the level's spawn point for every shot. This is the state of the
##                reference shots of tools/ref/maps.js: that script steps the game without drawing between spots, so
##                Inkbolt's two-frame shadow redraw never completes and every spot shows the map made at level start.
##                (In play, and here without this flag, the box follows the player.)
## --smoke        exercise the parts of the look no test map uses, in front of the first camera of each map: dust
##                motes ("motes"), three lamp cones over made-up lamps, an additive and an opaque unlit palette quad,
##                an actor-look quad with the sun shadow (checks that these shaders compile and draw; no reference)
## --frames=n     frames drawn before each screenshot (default 4; 1 shows what the very first frame after a move looks like)
## --portal       run Z.portalCull for the camera before each shot (as the game does every frame)
## --classic      the look off (Inkbolt's ?look=classic)     --tier=high|medium|low|potato
## --shadow-dump=dir   also save the sun shadow map (reduced, as a grey picture) next to each shot
## --time=s       advance clouds / moving lines by s seconds before each shot

var zw: ZoneWorld
var cam: Camera3D
var debug_root: Node3D
var cone_gain := 1.0


func _ready() -> void:
	var jobs: Array = []          # { map, cam: [x, y, z, yaw, pitch, fov], shot, zone, far }
	var maps := PackedStringArray()
	var shots_file := ""
	var out_dir := ""
	var boxes := false
	var nav := false
	var state := "start"
	var post := false
	var portal := false
	var ref_shadow := false
	var frames := 4
	var smoke := false
	var shadow_dump := ""
	var time := 0.0
	var cur_map := ""
	var cur_zone := -1
	var pending := []
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--map="):
			cur_map = a.substr(6); maps.append(cur_map); cur_zone = -1
		elif a.begins_with("--zone="):
			cur_zone = int(a.substr(7))
		elif a.begins_with("--cam="):
			pending = []
			for p in a.substr(6).split(","):
				pending.append(float(p))
		elif a.begins_with("--shot="):
			jobs.append({"map": cur_map, "cam": pending, "shot": a.substr(7), "zone": cur_zone, "far": 0.0})
		elif a.begins_with("--shots="):
			shots_file = a.substr(8)
		elif a.begins_with("--out="):
			out_dir = a.substr(6)
		elif a == "--boxes":
			boxes = true
		elif a == "--nav":
			nav = true
		elif a.begins_with("--state="):
			state = a.substr(8)
		elif a == "--post":
			post = true
		elif a == "--display":
			InkLook.display_buffer = true
		elif a.begins_with("--cone-gain="):
			cone_gain = float(a.substr(12))
		elif a == "--smoke":
			smoke = true
		elif a.begins_with("--frames="):
			frames = maxi(1, int(a.substr(9)))
		elif a == "--ref-shadow":
			ref_shadow = true
		elif a == "--portal":
			portal = true
		elif a == "--classic":
			InkLook.on = false
		elif a.begins_with("--tier="):
			ZoneLook.tier = a.substr(7)
		elif a.begins_with("--shadow-dump="):
			shadow_dump = a.substr(14)
		elif a.begins_with("--time="):
			time = float(a.substr(7))
	if shots_file != "":
		var list: Variant = JSON.parse_string(FileAccess.get_file_as_string(shots_file))
		if list is Array:
			for s: Dictionary in list:
				if not maps.is_empty() and not maps.has(String(s["plan"])):
					continue
				var c: Dictionary = s["cam"]
				jobs.append({"map": s["plan"], "cam": [float(c["pos"][0]), float(c["pos"][1]), float(c["pos"][2]), float(c["yaw"]), float(c["pitch"]), float(c["fov"])],
					"shot": out_dir.path_join("%s-%s.png" % [s["plan"], s["name"]]), "zone": int(s.get("zone", -1)), "far": float(c.get("far", 0.0))})
	if jobs.is_empty():
		print("zones_bench: nothing to do (see the header of scripts/bench/zones_bench.gd)")
		get_tree().quit(2)
		return
	cam = Camera3D.new()
	cam.keep_aspect = Camera3D.KEEP_HEIGHT
	cam.near = 0.1
	cam.rotation_order = EULER_ORDER_YXZ
	add_child(cam)
	cam.make_current()
	InkLook.auto_update = false
	InkLook.setup_world_view(get_viewport(), cam, "high", 0xD5E3F0)
	var ipost: InkPost = InkLook.install_post(cam) if post else null
	zw = ZoneWorld.new()
	zw.build_physics = false
	add_child(zw)
	var loaded := ""
	for job: Dictionary in jobs:
		var map: String = job["map"]
		if map != loaded:
			if not zw.load_level(map):
				print("zones_bench: FAILED to load ", map)
				continue
			loaded = map
			print("zones_bench: ", map, " ", JSON.stringify(zw.load_report))
			var c0: Array = job["cam"]
			zw.begin_look(ipost, zw.player_start() if ref_shadow or c0.size() < 3 else Vector3(c0[0], c0[1] - ZoneWorld.EYE, c0[2]))
			print("zones_bench: look ", JSON.stringify(zw.look.report))
			cam.environment = InkLook.make_environment(zw.look.clear_color())
			if smoke:
				_smoke(c0)
			if state != "build":
				zw.reset_level_state()
			if time > 0.0:
				zw.update(time)
			InkLook.update(0.0)
		var c: Array = job["cam"]
		if c.size() < 5:
			print("zones_bench: --cam needs x,y,z,yaw,pitch")
			continue
		cam.position = Vector3(c[0], c[1], c[2])
		cam.rotation = Vector3(c[4], c[3], 0.0)
		cam.fov = c[5] if c.size() > 5 else InkLook.vfov(100.0, 16.0 / 9.0)
		var far: float = job["far"]
		cam.far = far if far > 0.0 else float(zw.theme.get("env", {}).get("far", 420.0))
		var zi: int = job["zone"]
		if zi < 0:
			zi = zw.zone_near(cam.position.z)
		zw.set_visible_zone(zi)
		zw.update_below(cam.position.z)
		_debug(boxes, nav, zi)
		if portal:
			zw.portal_cull(cam.position)
		for i in frames:
			zw.update_look(1.0 / 60.0, cam, zw.player_start() if ref_shadow else cam.position - Vector3(0, ZoneWorld.EYE, 0))
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		if smoke and zw.look.cones != null:
			var cmm := zw.look.cones.multimesh
			print("zones_bench: smoke cones shown ", cmm.visible_instance_count, " first at ", cmm.get_instance_transform(0), " colour ", cmm.get_instance_custom_data(0), " in tree ", zw.look.cones.is_visible_in_tree())
		var img := get_viewport().get_texture().get_image()
		DirAccess.make_dir_recursive_absolute(String(job["shot"]).get_base_dir())
		img.save_png(job["shot"])
		if shadow_dump != "" and zw.look.shadows != null and zw.look.shadows.on:
			# the sun shadow map as the receivers read it: decoded depth (0 near .. 1 far) as a 16-bit grey EXR-free dump
			var sm := zw.look.shadows.texture().get_image()
			print("zones_bench: shadow map ", sm.get_size(), " format ", sm.get_format(), " centre texel ", sm.get_pixel(sm.get_width() / 2, sm.get_height() / 2), " matrix ", zw.look.shadows.matrix)
			sm.convert(Image.FORMAT_RGBAF)
			var small := Image.create(1024, 1024, false, Image.FORMAT_L8)
			for yy in 1024:
				for xx in 1024:
					var px := sm.get_pixel(xx * sm.get_width() / 1024, yy * sm.get_height() / 1024)
					small.set_pixel(xx, yy, Color(clampf((px.r + px.g / 1024.0) * 2.0 - 0.5, 0.0, 1.0), 0, 0))
			small.save_png(shadow_dump.path_join("%s-shadow.png" % String(job["shot"]).get_file().get_basename()))
		print("zones_bench: shot ", job["shot"])
	get_tree().quit()


func _smoke(c: Array) -> void:
	var L := zw.look
	var eye := Vector3(c[0], c[1], c[2])
	var fwd := Vector3(-sin(c[3]), 0.0, -cos(c[3]))
	var right := Vector3(fwd.z, 0.0, -fwd.x) * -1.0
	L.look["dust"] = "motes"
	L.lights = []
	for k in 3:
		var p := eye + fwd * (5.0 + 2.0 * k) + right * (k - 1) * 2.5
		L.lights.append([p.x, 3.2, p.z, 1.5, 1.0, 0.86 - 0.2 * k, 0.6, -1.0, 1.0])
	L._extras_begin(InkLooks.tier(ZoneLook.tier))
	print("zones_bench: smoke extras ", JSON.stringify(L.report))
	if cone_gain != 1.0 and L.cones != null:   # --cone-gain=k: cones are 3 % bright at most in Inkbolt; a gain makes their shape visible
		(L.cones.material_override as ShaderMaterial).set_shader_parameter("u_i", 0.18 * cone_gain)
	var quad := QuadMesh.new()
	quad.size = Vector2(1.2, 1.2)
	var mats: Array = [ZoneMesher.material({"k": "unlit", "fam": "common", "add": true, "double": true, "color": "#ffffff"}),
		ZoneMesher.material({"k": "unlit", "fam": "common", "add": false, "color": "#ffffff"}),
		ZoneLook.with_shadow(InkLook.actor_material("bots"))]
	for i in mats.size():
		var mi := MeshInstance3D.new()
		mi.mesh = quad
		mi.material_override = mats[i]
		add_child(mi)
		mi.global_position = eye + fwd * 4.0 + right * (i - 1) * 1.5 + Vector3(0, -0.4, 0)
		mi.look_at(eye, Vector3.UP, true)
		print("zones_bench: smoke quad ", (mats[i] as ShaderMaterial).shader.resource_path)


func _debug(boxes: bool, nav: bool, zi: int) -> void:
	if debug_root != null:
		debug_root.queue_free()
		debug_root = null
	if not boxes and not nav:
		return
	debug_root = Node3D.new()
	add_child(debug_root)
	var W := zw.world
	if boxes:
		var im := ImmediateMesh.new()
		var mat := StandardMaterial3D.new()
		mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		mat.vertex_color_use_as_albedo = true
		mat.no_depth_test = false
		im.surface_begin(Mesh.PRIMITIVE_LINES, mat)
		var gate := W.kinds.find("gate")
		for id in W.count:
			if W.on[id] == 0:
				continue
			if W.no_ray[id] == 1 and W.by1[id] >= 399.0:
				continue   # the tall movement-only bounds would fill the picture
			var col := Color(1.0, 0.45, 0.0)
			if W.walk[id] == 1:
				col = Color(0.1, 0.9, 0.2)
			elif W.kind[id] == gate:
				col = Color(1.0, 0.1, 0.1)
			elif W.no_ray[id] == 1:
				col = Color(0.2, 0.4, 1.0)
			var a := Vector3(W.bx0[id], W.by0[id], W.bz0[id])
			var b := Vector3(W.bx1[id], W.by1[id], W.bz1[id])
			var p := [Vector3(a.x, a.y, a.z), Vector3(b.x, a.y, a.z), Vector3(b.x, a.y, b.z), Vector3(a.x, a.y, b.z), Vector3(a.x, b.y, a.z), Vector3(b.x, b.y, a.z), Vector3(b.x, b.y, b.z), Vector3(a.x, b.y, b.z)]
			for e: Array in [[0, 1], [1, 2], [2, 3], [3, 0], [4, 5], [5, 6], [6, 7], [7, 4], [0, 4], [1, 5], [2, 6], [3, 7]]:
				im.surface_set_color(col); im.surface_add_vertex(p[e[0]])
				im.surface_set_color(col); im.surface_add_vertex(p[e[1]])
		im.surface_end()
		var mi := MeshInstance3D.new()
		mi.mesh = im
		debug_root.add_child(mi)
	if nav and zi >= 0 and zi < zw.zones.size() and zw.zones[zi].nav.nx > 0:
		var N := zw.zones[zi].nav
		var im2 := ImmediateMesh.new()
		var mat2 := StandardMaterial3D.new()
		mat2.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		mat2.vertex_color_use_as_albedo = true
		mat2.cull_mode = BaseMaterial3D.CULL_DISABLED
		im2.surface_begin(Mesh.PRIMITIVE_TRIANGLES, mat2)
		var NC := N.nx * N.nz
		for n in N.blocked.size():
			if N.blocked[n]:
				continue
			var p := N.node_pos(n)
			var L := n / NC
			var col := [Color(0.1, 0.8, 0.9), Color(0.9, 0.8, 0.1), Color(0.9, 0.3, 0.8), Color(0.3, 0.9, 0.3)][L % 4] as Color
			var y := p.y + 0.03
			var s := 0.12
			for q: Vector3 in [Vector3(-s, 0, -s), Vector3(s, 0, s), Vector3(s, 0, -s), Vector3(-s, 0, -s), Vector3(-s, 0, s), Vector3(s, 0, s)]:
				im2.surface_set_color(col); im2.surface_add_vertex(Vector3(p.x, y, p.z) + q)
		im2.surface_end()
		var mi2 := MeshInstance3D.new()
		mi2.mesh = im2
		debug_root.add_child(mi2)
