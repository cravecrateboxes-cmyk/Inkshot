extends Node3D
## Look bench: rebuilds frames dumped from the running Inkbolt game (tools: scratchpad look_ref.js writes, per shot,
## <name>.json with every drawn toon mesh, its world matrix / bones / instances, material parameters and the look,
## light, outline and post uniforms) with InkLook materials, and saves screenshots for side-by-side comparison.
##   tools/gd.sh shot res://scenes/bench/look_bench.tscn -- --dir <ref dir> --out <out dir> [--shots a,b] [--modes raw,post]
## Without --dir it shows a small built-in line-up (arms + rivet, the robots) so the scene also opens in the editor.
## For each shot: <out>/<name>-raw.png (materials only, post identity) and <out>/<name>.png (with InkPost).

const FAMILIES := ["weapons", "bots", "troopers", "gear", "common", "dress"]
const U_MAP := {"uSunI": "u_sun_i", "uAmbSky": "u_amb_sky", "uAmbGround": "u_amb_ground", "uAmbI": "u_amb_i", "uAmbFloor": "u_amb_floor",
	"uIndoorAmb": "u_indoor_amb", "uAlbSat": "u_alb_sat", "uAlbGain": "u_alb_gain", "uAlbCeil": "u_alb_ceil", "uIndoor": "u_indoor",
	"uEmBoost": "u_em_boost", "uSunDirW": "u_sun_dir_w", "uSunFog": "u_sun_fog", "uInkFade": "u_ink_fade", "uWet": "u_wet", "uCaustic": "u_caustic",
	"uWaterBody": "u_water_body", "uWaterFlat": "u_water_flat", "uWaterCol": "u_water_col", "uWaterRefl": "u_water_refl", "uTime": "u_time",
	"uGExpo": "u_g_expo", "uGSat": "u_g_sat", "uGCon": "u_g_con", "uGLo": "u_g_lo", "uGHi": "u_g_hi"}

var _glb := {}          # family -> PackedScene
var _lib := {}          # asset name -> [Mesh, family]
var _cam: Camera3D
var _vm_cam: Camera3D
var _vm_box: SubViewportContainer
var _vm_root: Node3D
var _world_root: Node3D
var _post: InkPost
var _vm_post: InkPost
var _checks := 0
var _fails := 0


func _arg(name: String, def: String) -> String:
	var a := OS.get_cmdline_user_args()
	var i := a.find("--" + name)
	return a[i + 1] if i >= 0 and i + 1 < a.size() else def


func _ready() -> void:
	InkLook.auto_update = false   # frames are rebuilt at the dumped time values
	if _arg("display", "") != "":
		InkLook.display_buffer = _arg("display", "1") == "1"   # --display 0: linear-light colour buffer (the default is on)
	for fam: String in FAMILIES:
		var p := "res://assets/models/fps-%s.glb" % fam
		if not ResourceLoader.exists(p):
			continue
		_glb[fam] = load(p)
		var inst: Node = (_glb[fam] as PackedScene).instantiate()
		for m in inst.find_children("*", "MeshInstance3D", true, false):
			if not _lib.has(String(m.name)):
				_lib[String(m.name)] = [(m as MeshInstance3D).mesh, fam]
		inst.free()
	_cam = Camera3D.new()
	add_child(_cam)
	_cam.current = true
	InkLook.setup_world_view(get_viewport(), _cam, "high", 0x7C8794)
	_world_root = Node3D.new()
	add_child(_world_root)
	# the viewmodel overlay, as scripts/player/player.gd builds it
	var layer := CanvasLayer.new()
	layer.layer = -1
	add_child(layer)
	_vm_box = SubViewportContainer.new()
	_vm_box.stretch = true
	_vm_box.set_anchors_preset(Control.PRESET_FULL_RECT)
	_vm_box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	layer.add_child(_vm_box)
	var sv := SubViewport.new()
	sv.own_world_3d = true
	_vm_box.add_child(sv)
	_vm_cam = Camera3D.new()
	sv.add_child(_vm_cam)
	_vm_cam.current = true
	InkLook.setup_viewmodel_view(sv, _vm_cam, "high")
	_vm_root = Node3D.new()
	sv.add_child(_vm_root)
	_post = InkLook.install_post(_cam)
	_vm_post = InkLook.install_post(_vm_cam, "high", true)
	_post.noise = false
	_vm_post.noise = false
	var dir := _arg("dir", "")
	if dir == "":
		_demo()
		return
	_run(dir, _arg("out", dir), _arg("shots", ""), _arg("modes", "raw,post"))


func _run(dir: String, out: String, shots_arg: String, modes_arg: String) -> void:
	var shots: Array = []
	if shots_arg != "":
		shots = Array(shots_arg.split(","))
	else:
		for f in DirAccess.get_files_at(dir):
			if f.ends_with(".json") and not f.begins_with("_"):
				shots.append(f.trim_suffix(".json"))
	shots.sort()
	DirAccess.make_dir_recursive_absolute(out)
	for i in 3:
		await get_tree().process_frame
	for shot: String in shots:
		var txt := FileAccess.get_file_as_string(dir.path_join(shot + ".json"))
		if txt == "":
			print("BENCH missing ", shot)
			continue
		var dump: Dictionary = JSON.parse_string(txt)
		_build(dump, shot)
		for mode: String in modes_arg.split(","):
			_set_post(dump, mode == "raw")
			for i in 4:
				await get_tree().process_frame
			await RenderingServer.frame_post_draw
			var img := get_viewport().get_texture().get_image()
			var path := out.path_join(shot + ("-raw" if mode == "raw" else "") + ".png")
			img.save_png(path)
			print("BENCH saved ", path)
	print("BENCH checks ", _checks, " failed ", _fails)
	get_tree().quit()


static func _xf(m: Array) -> Transform3D:
	return Transform3D(Basis(Vector3(m[0], m[1], m[2]), Vector3(m[4], m[5], m[6]), Vector3(m[8], m[9], m[10])), Vector3(m[12], m[13], m[14]))


static func _v3(a: Variant) -> Vector3:
	return Vector3(a[0], a[1], a[2])


func _check(what: String, ok: bool) -> void:
	_checks += 1
	if not ok:
		_fails += 1
		print("BENCH CHECK FAILED: ", what)


func _same_tex(tex: Texture2D, info: Variant, what: String) -> void:
	if not (info is Dictionary) or not (info as Dictionary).has("data"):
		return
	var a := tex.get_image().get_data()
	var b: Array = info["data"]
	var bad := 0
	for i in mini(a.size(), b.size()):
		if absi(int(a[i]) - int(b[i])) > 0:
			bad += 1
	_check("%s texture bytes differ: %d of %d" % [what, bad, b.size()], bad == 0 and a.size() == b.size())


func _set_post(dump: Dictionary, raw: bool) -> void:
	var c: Dictionary = dump["post"]["comp"]
	# The reference "-raw" frames were drawn with Inkbolt's post switched off for that frame: its look materials then
	# compile with IB_GRADE_IN_MATERIAL (surface.js), so "raw" = the in-material grade on world / actor materials and
	# nothing on the viewmodel materials.
	# Frames captured with opt.rawId are raw through an identity composite instead: no grade anywhere.
	InkLook.set_u("u_grade_in_material", raw and not dump["opt"].get("rawId", false))
	for p: InkPost in [_post, _vm_post]:
		p.identity = raw
		p.exposure = c["uExpo"]
		p.bloom = dump["post"]["bloomAmt"]
		p.saturation = c["uSat"]
		p.contrast = c["uCon"]
		p.vignette = c["uVig"]
		p.grain = c["uGrain"]
		p.lo = _v3(c["uLo"])
		p.hi = _v3(c["uHi"])
		p.threshold = dump["post"]["thr"]
		p.knee = dump["post"]["knee"]
		p.noise = bool(dump["opt"].get("grain", false))
		p.fixed_time = c["uTime"]


func _build(dump: Dictionary, shot: String) -> void:
	for r: Node3D in [_world_root, _vm_root]:
		for c in r.get_children():
			r.remove_child(c)
			c.queue_free()
	var opt: Dictionary = dump["opt"]
	# shared state exactly as the page had it
	var ol: Dictionary = dump["outline"]
	InkLook.outline = {
		"world": {"ink": _v3(ol["world"]["ink"]), "base": ol["world"]["base"], "px": ol["world"]["px"]},
		"robot": {"ink": _v3(ol["robot"]["ink"])},
		"vm": {"ink": _v3(ol["vm"]["ink"]), "base": ol["vm"]["base"], "px": ol["vm"]["px"]},
	}
	var U: Dictionary = dump["U"]
	for k: String in U_MAP.keys():
		var v: Variant = U[k]
		if v is Array:
			v = Vector2(v[0], v[1]) if (v as Array).size() == 2 else _v3(v)
		InkLook.U[U_MAP[k]] = v
	InkLook.U["u_sun_color"] = _v3(dump["sun"]["color"]) * float(dump["sun"]["intensity"])
	InkLook.U["u_grid_on"] = 0.0 if opt["plain"] else float(U["uGridOn"])
	InkLook.fog = {"on": true, "color": _v3(dump["fog"]["color"]), "near": dump["fog"]["near"], "far": dump["fog"]["far"]}
	InkLook.gun_time = float(dump.get("gsAtDraw", dump["gsTime"])) + float(_arg("gsdt", "0"))
	InkLook.vm_light = {"lo": _v3(dump["vmLight"]["lo"]), "hi": _v3(dump["vmLight"]["hi"]), "flash": _v3(dump["vmLight"]["flash"]),
		"sun": _v3(dump["vmSun"]["color"]) * float(dump["vmSun"]["intensity"])}
	InkLook.cloak = dump["cloak"]
	InkLook.robot_hull = dump["robotHull"]
	# cameras
	var cd: Dictionary = dump["camera"]
	_cam.global_transform = _xf(cd["m"])
	_cam.fov = cd["fov"]
	_cam.near = cd["near"]
	_cam.far = cd["far"]
	_cam.environment.background_color = InkLook.buffer_color(_v3(dump["clear"]))
	_vm_cam.global_transform = _xf(dump["vmCam"]["m"])
	_vm_cam.fov = dump["vmCam"]["fov"]
	_vm_box.visible = bool(opt["vm"])
	if opt["ground"]:
		var g := MeshInstance3D.new()
		var pm := PlaneMesh.new()
		pm.size = Vector2(400, 400)
		g.mesh = pm
		var gm := StandardMaterial3D.new()
		gm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		gm.albedo_color = InkLook.buffer_color(0x808080)
		g.material_override = gm
		_world_root.add_child(g)
	# objects
	var mats := {}
	var dm: Dictionary = dump["materials"]
	for o: Dictionary in dump["objects"]:
		var vm: bool = o["scene"] == "vm"
		if vm and not opt["vm"]:
			continue
		var asset: Variant = o["asset"]
		if asset == null or not _lib.has(asset):
			_check("%s: asset '%s' (%s) not in the GLBs" % [shot, asset, o["name"]], false)
			continue
		var fam: String = _lib[asset][1]
		var mi: Dictionary = dm[o["mat"]]
		var mkey: String = o["mat"]
		if not mats.has(mkey):
			mats[mkey] = _material(mi, fam, shot)
		var mat: ShaderMaterial = mats[mkey]
		var parent: Node3D = _vm_root if vm else _world_root
		match String(o["type"]):
			"mesh":
				var m := MeshInstance3D.new()
				m.mesh = _lib[asset][0]
				m.material_override = mat
				m.extra_cull_margin = 1.0
				parent.add_child(m)
				m.global_transform = _xf(o["m"])
			"instanced":
				for I: Dictionary in o["inst"]:
					var m := MeshInstance3D.new()
					m.mesh = _lib[asset][0]
					m.material_override = mat
					m.extra_cull_margin = 1.0
					parent.add_child(m)
					m.global_transform = _xf(o["m"]) * _xf(I["m"])
					if I.has("fx"):
						var fx: Array = I["fx"]
						m.set_instance_shader_parameter("u_fx", Vector4(fx[0], fx[1], fx[2] if fx.size() > 2 else 0.0, fx[3] if fx.size() > 3 else 1.0))
					if I.has("tint"):
						m.set_instance_shader_parameter("u_tint", _v3(I["tint"]))
					if I.has("tint2"):
						m.set_instance_shader_parameter("u_tint2", _v3(I["tint2"]))
					if I.has("color"):
						m.set_instance_shader_parameter("u_inst_color", _v3(I["color"]))
			"skinned":
				_skinned(o, String(asset), fam, mat, parent, shot)
	InkLook.refresh()


func _material(mi: Dictionary, fam: String, shot: String) -> ShaderMaterial:
	var uni: String = mi["uni"] if mi["uni"] != null else "world"
	var kind: String = mi["kind"]
	var u: Dictionary = mi["uniforms"]
	var map: Texture2D = null
	var minfo: Variant = mi["map"]
	if minfo is Dictionary and (minfo as Dictionary).has("png"):
		var img := Image.new()
		img.load_png_from_buffer(Marshalls.base64_to_raw(String(minfo["png"]).get_slice(",", 1)))
		map = ImageTexture.create_from_image(img)
	elif minfo is Dictionary and (minfo as Dictionary).has("pal"):
		map = InkLook.palette(minfo["pal"])
	var mat: ShaderMaterial
	match kind:
		"gunskin":
			mat = InkLook.gun_material(mi["skin"]["gun"], mi["skin"]["tier"], uni)
			_same_tex(mat.get_shader_parameter("u_map"), mi["map"], "%s skin %s/%s map" % [shot, mi["skin"]["gun"], mi["skin"]["tier"]])
			_same_tex(mat.get_shader_parameter("u_surf"), mi["surf"], "%s skin %s/%s surf" % [shot, mi["skin"]["gun"], mi["skin"]["tier"]])
			for pair: Array in [["u_pat", "uPat"], ["u_pat_s", "uPatS"], ["u_shim", "uShim"], ["u_pat_glow", "uPatGlow"]]:
				_check("%s %s %s" % [shot, pair[1], mat.get_shader_parameter(pair[0])], absf(float(mat.get_shader_parameter(pair[0])) - float(u[pair[1]])) < 1e-5)
			for pair: Array in [["u_pat_c", "uPatC"], ["u_glow_c", "uGlowC"], ["u_shim_c", "uShimC"], ["u_grad_c", "uGradC"]]:
				_check("%s %s" % [shot, pair[1]], (mat.get_shader_parameter(pair[0]) as Vector3).distance_to(_v3(u[pair[1]])) < 1e-4)
		"tactical":
			mat = InkLook.tactical_material(fam, uni, InkLook.ARM_SURF if fam == "weapons" else null)
			_same_tex(mat.get_shader_parameter("u_surf"), mi["surf"], shot + " tactical surf")
		"ai":
			mat = InkLook.actor_material(fam)
			_same_tex(mat.get_shader_parameter("u_surf"), mi["surf"], shot + " actor surf " + fam)
		"ai-light":
			mat = InkLook.actor_material(fam, {"light": true})
			_same_tex(mat.get_shader_parameter("u_surf"), mi["surf"], shot + " light surf")
		"ai-key":
			mat = InkLook.actor_material(fam, {"key_tint": 1})
		"ai-key2":
			mat = InkLook.actor_material(fam, {"key_tint": 2})
		"trooper":
			mat = InkLook.actor_material(fam, {"map": map, "hide_mask": String(mi["key"]).ends_with("g")})
			_same_tex(mat.get_shader_parameter("u_surf"), mi["surf"], shot + " trooper surf")
		_:
			if mi["look"] == "actor":
				mat = InkLook.actor_material(fam, {"uni": uni, "map": map})
				_same_tex(mat.get_shader_parameter("u_surf"), mi["surf"], shot + " actor surf " + fam)
			else:
				mat = InkLook.toon_material({"uni": uni, "map": map, "baked": u.get("uBaked", 0.0)})
	_check("%s baked %s vs %s (%s)" % [shot, mat.get_shader_parameter("u_baked"), u.get("uBaked"), kind], absf(float(mat.get_shader_parameter("u_baked")) - float(u.get("uBaked", 0.0))) < 1e-6)
	return mat


func _skinned(o: Dictionary, asset: String, fam: String, mat: ShaderMaterial, parent: Node3D, shot: String) -> void:
	var inst: Node3D = (_glb[fam] as PackedScene).instantiate()
	parent.add_child(inst)
	var target: MeshInstance3D = null
	for m in inst.find_children("*", "MeshInstance3D", true, false):
		if String(m.name) == asset:
			target = m
		else:
			(m as MeshInstance3D).visible = false
	if target == null:
		_check(shot + ": skinned mesh " + asset + " not found", false)
		return
	var skel := target.get_node(target.skeleton) as Skeleton3D
	skel.top_level = true
	skel.global_transform = Transform3D.IDENTITY
	target.material_override = mat
	target.extra_cull_margin = 4.0
	var names := {}
	for b in skel.get_bone_count():
		names[skel.get_bone_name(b).replace(".", "")] = b
	var poses := {}
	for bd: Dictionary in o["bones"]:
		var n := String(bd["name"]).replace(".", "")
		if names.has(n):
			poses[names[n]] = _xf(bd["m"])
		else:
			_check("%s: bone %s not in the Godot skeleton" % [shot, bd["name"]], false)
	# parents first (bone indices are in hierarchy order after the glTF import)
	for b in skel.get_bone_count():
		if poses.has(b):
			skel.set_bone_global_pose(b, poses[b])
	_checks += 1


# no --dir: a small line-up with the look applied (also what the scene shows in the editor)
func _demo() -> void:
	_post.apply_look(InkLooks.resolve("mountains"))
	_vm_post.apply_look(InkLooks.resolve("mountains"))
	InkLook.begin_level("mountains", {"sky": ["#8ED2FF", "#FFF1D6"], "sun": [0.5, 0.8, 0.35], "fog": {"color": "#D5E3F0", "far": 420}})
	_cam.environment.background_color = InkLook.color(0x7C8794)
	_cam.position = Vector3(0, 1.2, 4.5)
	_cam.fov = 60
	var bots: Node3D = (_glb["bots"] as PackedScene).instantiate()
	_world_root.add_child(bots)
	InkLook.convert(bots, "actor")
	var guns: Node3D = (_glb["weapons"] as PackedScene).instantiate()
	_vm_root.add_child(guns)
	InkLook.convert(guns, "viewmodel")
	for c in guns.get_children():
		if c is MeshInstance3D and String(c.name) != "WPN_RIVET" and String(c.name) != "WPN_RIVET_Mag":
			(c as Node3D).visible = false
	InkLook.skin_weapon(guns, "rivet", "gray")
	guns.position = Vector3(0.19, -0.13, -0.5)
	guns.scale = Vector3.ONE * 0.85
	guns.rotation.y = 0.06
	var out := _arg("out", "")
	if out != "":
		for i in 6:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(out.path_join("look_demo.png"))
		print("BENCH saved demo")
		get_tree().quit()
