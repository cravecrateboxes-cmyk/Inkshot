extends Node3D
## Effect bench: fires the scenes of fx_scenes.json on a plain stage (flat ground, flat background, the level look's
## post stack) in front of the camera the Inkbolt capture used (scripts/bench/fx_ref.js writes stage.json), steps
## exactly 1/60 s per frame in Inkbolt's update order, and saves one PNG per sampled frame plus the instance data of
## the effect batches for a number-by-number comparison (fx_proof.py).
##   tools/gd.sh shot res://scenes/bench/fx_bench.tscn -- --out=<dir> --stage=<stage.json> [--only=a,b] [--group=g] [--display-buffer]
## Without --stage a default stage is used (origin, looking down -Z).

const DT := 1.0 / 60.0
const FLASH_T := 0.055

class BenchAI:
	extends RefCounted
	var list: Array = []
	var rogueChance := 0.0
	var rogueTime := 0.0
	var rogueDmgMul := 1.0
	var rogueHpMul: Variant = null
	var cloaked := false
	func robots() -> Array:
		return list
	func damage(r: Variant, amt: float, opts: Dictionary, _on_kill: Callable) -> bool:
		r["hp"] = float(r["hp"]) - amt
		if opts.get("stagger", false):
			r["state"] = "stagger"
		return false

var out_dir := "user://fx_bench"
var stage := {}
var scenes: Array = []
var cam: Camera3D
var post: Variant
var home := Vector3.ZERO
var yaw := 0.0
var eye := 1.55
var fdx := 0.0
var fdz := -1.0
var T := 0.0
var robots := {}
var ai := BenchAI.new()
var flashes: Array = []
var flash_t := 0.0
var max_hp := 100.0
var checks := 0
var ib_dirs: Array = []
var dts: Array = []
var frame_i := 0


func _ready() -> void:
	var only: Array = []
	var groups: Array = []
	var stage_path := ""
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--out="):
			out_dir = a.substr(6)
		elif a.begins_with("--stage="):
			stage_path = a.substr(8)
		elif a.begins_with("--only="):
			only = Array(a.substr(7).split(","))
		elif a.begins_with("--group="):
			groups = Array(a.substr(8).split(","))
		elif a.begins_with("--ib="):
			ib_dirs = Array(a.substr(5).split(","))
		elif a == "--display-buffer":
			InkLook.display_buffer = true
	DirAccess.make_dir_recursive_absolute(out_dir)
	if stage_path != "":
		stage = JSON.parse_string(FileAccess.get_file_as_string(stage_path))
	var spec: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://scripts/bench/fx_scenes.json"))
	for s: Dictionary in spec["scenes"]:
		if (only.is_empty() or only.has(s["name"])) and (groups.is_empty() or groups.has(s.get("group", ""))):
			scenes.append(s)
	_setup()
	await get_tree().process_frame
	await get_tree().process_frame
	for s: Dictionary in scenes:
		await _run_scene(s)
	print("FX BENCH DONE scenes=%d shots=%d" % [scenes.size(), checks])
	if not OS.get_cmdline_user_args().has("--keep-ai"):
		FxEnv.ai = null
	if not OS.get_cmdline_user_args().has("--keep-statics"):
		FxEnv.light_sampler = Callable()
		FxEnv.camera = null
		FxEnv.player = {}
	get_tree().quit()


func _setup() -> void:
	InkLook.auto_update = false
	Fx.auto_update = false
	var facts: Dictionary = stage.get("facts", {})
	var h: Dictionary = stage.get("home", {"x": 0.0, "y": 0.0, "z": 0.0, "yaw": 0.0})
	home = Vector3(h["x"], h.get("y", 0.0), h["z"])
	yaw = h["yaw"]
	fdx = -sin(yaw)
	fdz = -cos(yaw)
	eye = float(facts.get("eye", 1.55))
	max_hp = float(facts.get("maxHp", 100.0))
	cam = Camera3D.new()
	cam.fov = float(facts["cam"]["fov"]) if facts.has("cam") else InkLook.vfov(100.0, 1280.0 / 720.0)
	cam.near = 0.1
	cam.far = 420.0
	add_child(cam)
	cam.current = true
	InkLook.setup_world_view(get_viewport(), cam, "high", int(stage.get("background", 0x8FA3B8)))
	cam.environment = InkLook.make_environment(int(stage.get("background", 0x8FA3B8)))
	post = InkLook.install_post(cam, "high")
	var env: Dictionary = stage.get("env", {}) if stage.get("env") != null else {}
	InkLook.begin_level(str(stage.get("themeId", "toytown")), env, post)
	# the plain ground
	var ground := MeshInstance3D.new()
	ground.mesh = FxAssets.plane(600, 600, Vector3.ZERO, true)
	ground.material_override = FxAssets.material("fx_flat", {"u_color": InkLook.rgb(int(stage.get("ground", 0xA9A396)))}, false)
	ground.position.y = -0.002
	add_child(ground)
	InkFX.init(self)
	Drops.init(self)
	WeaponDrops.init(self)
	FxEnv.camera = cam
	FxEnv.mode = "play"
	FxEnv.ai = ai
	FxEnv.VIS = FxAssets.tables()["VIS"]
	if facts.has("puffK"):
		Boom.puff_k_override = Vector3(facts["puffK"][0], facts["puffK"][1], facts["puffK"][2])
	if facts.get("lightAt") != null:
		var lt: Array = facts["lightAt"]
		FxEnv.light_sampler = func(_p: Vector3) -> Variant: return Vector3(lt[0], lt[1], lt[2])
	_place_cam(-0.08)


func _place_cam(pitch: float) -> void:
	cam.position = Vector3(home.x, home.y + eye, home.z)
	cam.rotation = Vector3(pitch, yaw, 0.0)
	FxEnv.player = {"x": home.x, "y": home.y, "z": home.z, "yaw": yaw, "alive": true, "health": max_hp, "maxHp": max_hp}


func _at(d: float, s: float) -> Vector2:
	return Vector2(home.x + fdx * d - fdz * s, home.z + fdz * d + fdx * s)


func _dir(f: float, r: float) -> Vector2:
	return Vector2(fdx * f - fdz * r, fdz * f + fdx * r)


func _robot(o: Dictionary) -> Dictionary:
	if robots.has(o["id"]):
		return robots[o["id"]]
	var q := _at(o["p"][0], o["p"][1])
	var r := {"on": true, "type": o["type"], "state": "idle", "x": q.x, "y": float(o["p"][2]), "z": q.y, "hp": 1.0e6, "maxHp": 1.0e6, "rogue": 0.0, "wet": 0.0}
	for k: String in o.keys():
		if not ["id", "type", "p", "real"].has(k):
			r[k] = _num(o[k])
	robots[o["id"]] = r
	if o.get("real", false):
		ai.list.append(r)
	return r


func _num(v: Variant) -> Variant:
	if v is float and floorf(v) == v and absf(v) < 1.0e9:
		return int(v)
	return v


func _args(list: Array) -> Array:
	var out: Array = []
	for a: Variant in list:
		if a is Dictionary:
			var d: Dictionary = a
			if d.has("p"):
				var q := _at(d["p"][0], d["p"][1])
				out.append_array([q.x, float(d["p"][2]), q.y])
			elif d.has("xz"):
				var q2 := _at(d["xz"][0], d["xz"][1])
				out.append_array([q2.x, q2.y])
			elif d.has("dir"):
				var q3 := _dir(d["dir"][0], d["dir"][2])
				out.append_array([q3.x, float(d["dir"][1]), q3.y])
			elif d.has("dirxz"):
				var q4 := _dir(d["dirxz"][0], d["dirxz"][1])
				out.append_array([q4.x, q4.y])
			elif d.has("robot"):
				out.append(_robot(d["robot"]))
			elif d.has("v3"):
				var q5 := _at(d["v3"][0], d["v3"][1])
				out.append(Vector3(q5.x, float(d["v3"][2]), q5.y))
			elif d.has("u"):
				out.append(-1)
			elif d.has("o"):
				var o: Dictionary = (d["o"] as Dictionary).duplicate()
				if o.has("gate"):
					var q6 := _at(o["gate"][0], o["gate"][1])
					o["x"] = q6.x
					o["z"] = q6.y
					o.erase("gate")
				for k: String in o.keys():
					o[k] = _num(o[k])
				out.append(o)
			else:
				out.append(d)
		else:
			out.append(_num(a))
	return out


static func _snake(s: String) -> String:
	return s.to_snake_case()


func _seed_motes(n: int, lo: float, span: float, wd: bool) -> Array:
	var st := FxRand.Stream.new(n)
	var seeds: Array = []
	for k in 10:
		if wd:
			seeds.append([st.next() * PI * 2.0, 0.2 + st.next() * 0.45, (k + st.next() * 0.8) / 10.0, 0.6 + st.next() * 0.8])
		else:
			seeds.append([st.next() * PI * 2.0, lo + st.next() * span, st.next(), 0.6 + st.next() * 0.7])
	seeds.append(st.next())
	return seeds


func _call(c: Array) -> void:
	var name: String = c[0]
	var a := _args(c.slice(1))
	match name:
		"Boom.zoneClear":
			Boom.zone_clear(a[0], a[1])
		"Boom.hitCan":
			Boom.hit_can(Boom.cans[int(a[0])], float(a[1]))
		"Boom.shatter":
			Boom.shatter(a[0], a[1], a[2], a[3], a[4], a[5], a[6], a[7], a[8], a[9], a[10], null)
		"Screen.hurt":
			Boom.screen.hurt(float(a[0]), bool(a[1]))
		"Screen.kick":
			Boom.screen.kick(float(a[0]))
		"SkillFX.touch":
			pass
		"SkillFX.onHit":
			SkillFX.on_hit(a[0], float(a[1]), str(a[2]), bool(a[3]), a[4], Callable(), a[6])
		"Drops.spawn":
			var d := Drops.spawn(a[0], a[1], a[2], float(a[3]))
			var sd := _seed_motes(900 + Drops.pool.find(d), 0.12, 0.3, false)
			sd.pop_back()
			d.seed = sd
		"WD.layDown":
			var w := WeaponDrops.lay_down(a[0], a[1], a[2], float(a[3]))
			var ws := _seed_motes(700 + WeaponDrops.list.find(w), 0.0, 0.0, true)
			w.phase = ws.pop_back()
			w.seed = ws
		"WD.melee":
			var m := WeaponDrops.spawn(str(a[0]), "gray", a[1], a[2], true, 0.0)
			var ms := _seed_motes(700 + WeaponDrops.list.find(m), 0.0, 0.0, true)
			m.phase = ms.pop_back()
			m.seed = ms
		_:
			var k := name.split(".")
			var script: Script
			match k[0]:
				"Boom": script = load("res://scripts/fx/boom.gd")
				"FX": script = load("res://scripts/fx/fx.gd")
				"Status": script = load("res://scripts/fx/status.gd")
				"SkillFX": script = load("res://scripts/fx/skillfx.gd")
			script.callv(_snake(k[1]), a)


func _reset(sc: Dictionary) -> void:
	for f: Dictionary in flashes:
		(f["holder"] as Node3D).queue_free()
	flashes.clear()
	robots.clear()
	ai.list.clear()
	InkFX.clear(); InkStatus.clear(); SkillFX.clear(); Drops.clear(); WeaponDrops.clear()
	InkFX.p_next = 0
	InkFX.c_next = 0
	SkillFX.force = sc.get("force", {})
	SkillFX.begin(sc.get("skills", {}))
	SkillFX.force = sc.get("force", {})
	_place_cam(float(sc.get("pitch", -0.08)))
	FxEnv.trauma = 0.0
	FxEnv.hitstop = 0.0
	FxEnv.level = int(sc.get("level", 1))
	FxRand.unseed()
	dts = []
	frame_i = 0
	for i in 20:
		_frame()


func _frame() -> void:
	# weapons.js update: the staged flashes roll every frame
	if not flashes.is_empty():
		for f: Dictionary in flashes:
			(f["mf"] as MuzzleFlash).tick(flash_t, str(f["cls"]))
		flash_t -= DT
	T += DT
	FxEnv.clock = T
	# the frame time Inkbolt's loop passed on this frame of the capture (1/60 s give or take a rounding error)
	var raw: float = float(dts[frame_i]) if frame_i < dts.size() else DT
	frame_i += 1
	var dt := raw
	# game.js playFrame order
	if FxEnv.hitstop > 0.0:
		FxEnv.hitstop -= dt
		dt = 0.0
	InkLook.update(raw)
	InkStatus.update(dt)
	SkillFX.update(dt, Callable(), FxEnv.player)
	SkillFX.sync_mesh(T)
	Drops.update(raw, T, FxEnv.player)
	WeaponDrops.update(raw, T, FxEnv.player)
	InkFX.update(raw, cam, FxEnv.player, 2.5, Callable())
	FxEnv.trauma = maxf(0.0, FxEnv.trauma - raw * 1.6)   # game.js: the camera code decays it


func _run_scene(sc: Dictionary) -> void:
	_reset(sc)
	if sc.has("health"):
		FxEnv.player["health"] = max_hp * float(sc["health"])
	T = 0.0
	FxEnv.clock = 0.0
	Boom.screen.beat = 0.0
	Boom.screen.low_t = 0.0
	dts = []
	frame_i = 0
	for d: String in ib_dirs:
		var pth := "%s/%s.json" % [d, sc["name"]]
		if FileAccess.file_exists(pth):
			var ref: Variant = JSON.parse_string(FileAccess.get_file_as_string(pth))
			if ref is Dictionary and (ref as Dictionary).has("dts"):
				dts = ref["dts"]
	# robots the scene needs, listed in the order Inkbolt's robot pool holds them (the capture wrote it down)
	var order: Array = []
	for d: String in ib_dirs:
		var pth2 := "%s/%s.json" % [d, sc["name"]]
		if FileAccess.file_exists(pth2):
			var ref2: Variant = JSON.parse_string(FileAccess.get_file_as_string(pth2))
			if ref2 is Dictionary and (ref2["start"] as Dictionary).has("robotOrder"):
				order = ref2["start"]["robotOrder"]
	if not order.is_empty():
		var defs := {}
		for c: Array in sc.get("calls", []):
			for a: Variant in c:
				if a is Dictionary and (a as Dictionary).has("robot"):
					defs[a["robot"]["id"]] = a["robot"]
		for id: Variant in order:
			if defs.has(id):
				_robot(defs[id])
	FxRand.seed_with(int(sc["seed"]))
	var cans: Array = []
	for c: Array in sc.get("cans", []):
		var q := _at(c[0], c[1])
		cans.append({"x": q.x, "z": q.y, "zone": 0, "cells": [], "box": {}})
	Boom.level_start({"theme": {"floor": {"color": stage.get("floorColor", "")}, "wall": {"roof": stage.get("wallRoof", "")}}, "cans": cans}, float(sc.get("level", 1)))
	for c: Array in sc.get("calls", []):
		_call(c)
	if sc.has("flash"):
		var list: Array = sc["flash"]
		for i in list.size():
			var q2 := _at(2.2, (i - (list.size() - 1) / 2.0) * 0.6)
			var holder := Node3D.new()
			add_child(holder)
			holder.position = Vector3(q2.x, 1.5, q2.y)
			holder.rotation.y = yaw
			holder.translate_object_local(Vector3(0, 0, 0.03))
			var mf := MuzzleFlash.new()
			holder.add_child(mf)
			mf.set_tier(str(sc.get("flash_tier", "gray")))
			flashes.append({"holder": holder, "mf": mf, "cls": list[i]})
		flash_t = FLASH_T
	var dump := {"name": sc["name"], "start": {"trauma": FxEnv.trauma, "hitstop": FxEnv.hitstop, "stats": Boom.stats(), "flashA": Boom.screen.flash_a, "linesA": Boom.screen.lines_a,
		"dust": Boom.dust_col, "wall": Boom.wall_col, "flashP": _v4s(InkLook.U["u_flash_p"]), "flashC": _v4s(InkLook.U["u_flash_c"]), "numbers": DmgNum.numbers_list(), "skillStats": SkillFX.stats}, "frames": {}}
	var at := 0
	for f: Variant in sc["frames"]:
		var n := int(f) - at
		at = int(f)
		for i in n:
			_frame()
		await RenderingServer.frame_post_draw
		await RenderingServer.frame_post_draw
		var img := get_viewport().get_texture().get_image()
		img.save_png("%s/%s_%03d.png" % [out_dir, sc["name"], int(f)])
		checks += 1
		dump["frames"][str(int(f))] = _dump()
	var fa := FileAccess.open("%s/%s.json" % [out_dir, sc["name"]], FileAccess.WRITE)
	fa.store_string(JSON.stringify(dump))
	fa.close()
	print("scene ", sc["name"], " ", dump["start"]["stats"])


static func _v4s(a: Array) -> Array:
	var out: Array = []
	for v: Vector4 in a:
		out.append([v.x, v.y, v.z, v.w])
	return out


static func _r5(v: float) -> float:
	return roundf(v * 1.0e5) / 1.0e5


# a batch as fx_ref.js dumps a three.js InstancedMesh: column-major 4 x 4 matrices, colours, extras
static func _batch(b: FxAssets.Batch, n: int, with_col: bool) -> Dictionary:
	var m: Array = []
	var c: Array = []
	var x: Array = []
	for i in n:
		var o := i * 20
		var zero := true
		for k in 12:
			if b.buf[o + k] != 0.0:
				zero = false
				break
		for col in 4:
			for row in 3:
				m.append(_r5(b.buf[o + row * 4 + col]))
			m.append(0.0 if (col < 3 or zero) else 1.0)
		if with_col:
			c.append_array([_r5(b.buf[o + 12]), _r5(b.buf[o + 13]), _r5(b.buf[o + 14])])
		x.append_array([_r5(b.buf[o + 16]), _r5(b.buf[o + 17]), _r5(b.buf[o + 18])])
	return {"n": n, "m": m, "c": c, "x": x}


static func _count(b: FxAssets.Batch) -> int:
	return b.mm.visible_instance_count if b.node.visible else 0


func _dump() -> Dictionary:
	var cards := _batch(Boom.card_mesh, _count(Boom.card_mesh), true)
	var a: Array = []
	var r: Array = []
	for i in int(cards["n"]):
		var cell := int(cards["x"][i * 3])
		a.append(cards["x"][i * 3 + 1])
		r.append_array([_r5((cell % 4) * 0.25 + 0.003), _r5(1.0 - (cell / 4 + 1) * 0.25 + 0.003), 0.244, 0.244])
	cards["a"] = a
	cards["r"] = r
	var puffs := _batch(Boom.puff_mesh, _count(Boom.puff_mesh), true)
	puffs["p"] = puffs["x"]
	var words := _batch(Boom.word_mesh, _count(Boom.word_mesh), false)
	var wa: Array = []
	for i in int(words["n"]):
		wa.append(words["x"][i * 3 + 1])
	words["a"] = wa
	return {"cards": cards, "puffs": puffs, "parts": _batch(InkFX.parts, _count(InkFX.parts), true), "gems": _batch(InkFX.gem_mesh, _count(InkFX.gem_mesh), false), "words": words,
		"stats": Boom.stats(), "trauma": FxEnv.trauma, "hitstop": FxEnv.hitstop, "numbers": DmgNum.numbers_list(), "status": InkStatus.active(),
		"cam": {"pos": [cam.global_position.x, cam.global_position.y, cam.global_position.z], "yaw": cam.rotation.y, "pitch": cam.rotation.x, "fov": cam.fov}}
