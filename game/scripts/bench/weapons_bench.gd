extends Node3D
## Viewmodel bench: redraws Inkbolt's reference viewmodel frames (scratchpad weapons/ref.js: one PNG + one JSON state
## dump per frame, the world hidden behind a flat colour) with the Godot port, for side-by-side and difference images.
##   tools/gd.sh shot res://scenes/bench/weapons_bench.tscn -- --ref <dir with *.json> --out <dir> [--shots a,b,c]
## Frozen frames (one arm clip at a time fraction, W.pose with dt = 0) are produced by the port from the weapon id,
## the clip and the mode alone. Live frames (fire / swing) take the dumped spring state and clip weights and go
## through the placement half of pose(); the muzzle flash takes the dumped roll and size (random in the game).
## Without --ref it plays a short demo loop of every weapon (idle, fire, reload, swap) for eyeballing motion.

const Tests := preload("res://scripts/test/weapons_tests.gd")

var _cam: Camera3D
var _vm_cam: Camera3D
var _post: InkPost
var _vm_post: InkPost
var W: InkWeapons
var s: Dictionary
var _tier := "gray"
var _gear: InkGear
var _dressed := ""


func _arg(name: String, def: String) -> String:
	var a := OS.get_cmdline_user_args()
	var i := a.find("--" + name)
	return a[i + 1] if i >= 0 and i + 1 < a.size() else def


static func _v3(a: Variant) -> Vector3:
	return Vector3(a[0], a[1], a[2])


func _ready() -> void:
	InkLook.auto_update = false   # frames are rebuilt at the dumped time values
	_cam = Camera3D.new()
	add_child(_cam)
	_cam.current = true
	InkLook.setup_world_view(get_viewport(), _cam, "high", 0x7C8794)
	# the viewmodel overlay, as scripts/player/player.gd builds it
	var layer := CanvasLayer.new()
	layer.layer = -1
	add_child(layer)
	var box := SubViewportContainer.new()
	box.stretch = true
	box.set_anchors_preset(Control.PRESET_FULL_RECT)
	box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	layer.add_child(box)
	var sv := SubViewport.new()
	sv.own_world_3d = true
	box.add_child(sv)
	_vm_cam = Camera3D.new()
	sv.add_child(_vm_cam)
	_vm_cam.current = true
	InkLook.setup_viewmodel_view(sv, _vm_cam, "high")
	_post = InkLook.install_post(_cam)
	_vm_post = InkLook.install_post(_vm_cam, "high", true)
	_post.noise = false
	_vm_post.noise = false
	W = InkWeapons.new()
	W.audio_on = false
	W.tier_of = func(_id: String) -> String: return _tier
	_vm_cam.add_child(W)
	s = W.create(Tests.GUNS)
	_gear = InkGear.new()
	_gear.W = W
	var dir := _arg("ref", "")
	if dir == "":
		_demo()
		return
	_run(dir, _arg("out", dir), _arg("shots", ""))


func _apply_look(d: Dictionary) -> void:
	var ol: Dictionary = d["outline"]
	InkLook.outline["vm"] = {"ink": _v3(ol["ink"]), "base": ol["base"], "px": ol["px"]}
	InkLook.gun_time = d["gsTime"]
	InkLook.vm_light = {"lo": _v3(d["vmLight"]["lo"]), "hi": _v3(d["vmLight"]["hi"]), "flash": _v3(d["vmLight"]["flash"]),
		"sun": _v3(d["vmSun"]["color"]) * float(d["vmSun"]["intensity"])}
	var c: Dictionary = d["post"]["comp"]
	for p: InkPost in [_post, _vm_post]:
		p.identity = false
		p.exposure = c["uExpo"]
		p.bloom = d["post"]["bloomAmt"]
		p.saturation = c["uSat"]
		p.contrast = c["uCon"]
		p.vignette = c["uVig"]
		p.grain = c["uGrain"]
		p.lo = _v3(c["uLo"])
		p.hi = _v3(c["uHi"])
		p.threshold = d["post"]["thr"]
		p.knee = d["post"]["knee"]
		p.noise = false
		p.fixed_time = c["uTime"]
	_vm_cam.fov = d["vmCam"]["fov"]
	InkLook.refresh()
	InkLook.set_viewmodel_light(InkLook.vm_light["lo"], InkLook.vm_light["hi"], InkLook.vm_light["flash"], InkLook.vm_light["sun"])


func _run(dir: String, out: String, shots_arg: String) -> void:
	var shots: Array = []
	if shots_arg != "":
		shots = Array(shots_arg.split(","))
	else:
		for f in DirAccess.get_files_at(dir):
			if f.ends_with(".json") and not f.begins_with("_") and not (f in ["index.json", "nums.json", "gear.json"]):
				shots.append(f.trim_suffix(".json"))
	shots.sort()
	DirAccess.make_dir_recursive_absolute(out)
	for i in 3:
		await get_tree().process_frame
	var report := {}
	for shot: String in shots:
		var txt := FileAccess.get_file_as_string(dir.path_join(shot + ".json"))
		if txt == "":
			print("BENCH missing ", shot)
			continue
		var d: Dictionary = JSON.parse_string(txt)
		var info: Dictionary = d["shot"]
		_tier = d["tier"] if d.get("tier") != null else "gray"
		_apply_look(d)
		Tests.apply_dump(W, s, d)
		if _dressed != "":
			_gear.bench_dress(_dressed, [])
			_dressed = ""
		if info["kind"] == "gear":
			_gear.bench_dress(str(info["id"]), info["types"])
			_dressed = str(info["id"])
			if d.get("adsDist") != null:
				s["guns"][info["id"]]["def"] = (InkWeapons.WEAPONS[info["id"]] as Dictionary).duplicate()
				s["guns"][info["id"]]["def"]["adsDist"] = d["adsDist"]
		elif s["guns"].has(d["cur"]):
			s["guns"][d["cur"]]["def"] = InkWeapons.WEAPONS[d["cur"]]
		var o: Dictionary = info.get("o", {})
		if info["kind"] == "gear" and info.has("aim"):
			o = {"aim": 1}
		var player := {"vx": 0.0, "vz": 0.0, "vy": 0.0, "yaw": 0.9, "onGround": true, "sprinting": false, "sliding": false, "bobT": 0.0}
		if info["kind"] != "live":
			var sp := 7.2 if o.has("sprint") else 0.0
			player["vx"] = -sin(0.9) * sp
			player["vz"] = -cos(0.9) * sp
			player["sprinting"] = o.has("sprint")
			player["sliding"] = o.has("slide")
			W.pose(s, 0.0, player, 0.0, 0.0, true, 0.0)
		else:
			# the page's root transform holds that frame's idle-life clock; the arms and kick come from the port
			W.pose_place(s, 0.0, player, true, 0.0, false)
			W.evaluate()
			var want: Dictionary = d["vmRoot"]
			report[shot] = {"root_pos_err_m": W.position.distance_to(_v3(want["pos"])), "root_rot_err_rad": (W.root_euler() - _v3(want["rot"])).length()}
			W.transform = Transform3D(Basis.from_euler(_v3(want["rot"]), EULER_ORDER_XYZ) * Basis.from_scale(Vector3.ONE * 0.85), _v3(want["pos"]))
		W.visible = d["vmRoot"]["visible"]
		if d["flash"] != null:
			var fl: Dictionary = d["flash"]
			W.flash.visible = true
			W.set_flash_pose(fl["rotZ"], fl["scale"], fl["side"], fl["sideRot"], fl["cone"])
		else:
			W.flash.visible = false
		for i in 4:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var img := get_viewport().get_texture().get_image()
		img.save_png(out.path_join(shot + ".png"))
		print("BENCH saved ", shot)
	var f := FileAccess.open(out.path_join("_live_root.json"), FileAccess.WRITE)
	f.store_string(JSON.stringify(report, " "))
	f.close()
	print("BENCH done ", shots.size())
	get_tree().quit()


# a walk through every gun with the real update loop (no reference): for looking at motion in a window
func _demo() -> void:
	InkLook.auto_update = true
	InkLook.begin_level("mountains", {}, [_post, _vm_post])
	var t := 0.0
	var player := {"vx": 0.0, "vz": 0.0, "vy": 0.0, "yaw": 0.0, "onGround": true, "sprinting": false, "sliding": false, "bobT": 0.0, "moving": false}
	var idx := 0
	W.equip(s, Tests.GUNS[0], true)
	var phase := 0.0
	while true:
		await get_tree().process_frame
		var dt := get_process_delta_time()
		t += dt
		phase += dt
		var fire := phase > 1.0 and phase < 2.0
		if phase > 2.2 and phase < 2.3:
			W.reload(s)
		if phase > 6.0:
			phase = 0.0
			idx = (idx + 1) % Tests.GUNS.size()
			W.equip(s, Tests.GUNS[idx])
		W.update(s, dt, {"player": player, "cam": _cam, "input": {"fire": fire, "firePressed": fire and int(phase * 4.0) != int((phase - dt) * 4.0), "aim": phase > 4.5 and phase < 5.5}})
		W.pose(s, dt, player, 0.0, 0.0, true, t)
