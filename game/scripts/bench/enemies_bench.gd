extends Node3D
## ENEMIES bench + numeric comparison against the running Inkbolt (scripts/bench/enemies_ref.js makes the reference).
##   tools/gd.sh run  res://scenes/test/enemies_compare.tscn -- --ref=<enemies_ref.json>              numbers only
##   tools/gd.sh shot res://scenes/bench/enemies_bench.tscn  -- --ref=<enemies_ref.json> --out=<dir>  numbers + pictures
## Every run of the reference (one robot, a scripted player, a flat world, a seeded Math.random) is repeated here with
## the port and the same generator. Compared per frame: AI state and act, position, yaw, velocity, every animation
## value; every 3rd frame the instance matrix of every drawn part, the corpse matrix, the trooper rig's bone positions;
## and the event list (hurt, fire, explode, kill). --out: the frames the reference drew are drawn here with the same
## camera (PNG, same crop), for side-by-sides (scripts/bench/enemies_proof.py).
## Options: --only=<substring of the run name>  --level-look=mountains (default; the look uniforms of that map)

const VW := 1280
const VH := 720
const CROP := Rect2i(370, 60, 540, 600)

class Proj:
	extends RefCounted
	var ev: Array
	var f := [0]
	func fire(x: float, y: float, z: float, dx: float, dy: float, dz: float, speed: float, dmg: float, _src: Variant, vs: int) -> Dictionary:
		ev.append(["fire", f[0], x, y, z, dx, dy, dz, speed, dmg, vs])
		return {"dmg": dmg, "kind": ""}
	func explode(x: float, y: float, z: float, R: float, D: float, Dr: float, _src: Variant = null) -> void:
		ev.append(["explode", f[0], x, y, z, R, D, Dr])

var ai: EnemyAI
var ref := {}
var out_dir := ""
var only := ""
var cam: Camera3D
var _a := 0
var _ev: Array = []
var _f := [0]
var _k := 0
var _base := 1e6
var _proj := Proj.new()
var checks := 0
var fails := 0
var report: Array = []
var headless := false


func _arg(name: String, def := "") -> String:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--" + name + "="):
			return a.substr(name.length() + 3)
	return def


# ---- mulberry32, bit for bit the generator of enemies_ref.js
static func _mul32(x: int, y: int) -> int:
	return ((x & 0xFFFF) * y + ((((x >> 16) & 0xFFFF) * y & 0xFFFF) << 16)) & 0xFFFFFFFF


func _seed(a: int) -> void:
	_a = a & 0xFFFFFFFF
	_rn = 0


var _rn := 0
var _rn0 := 0
func _rand() -> float:
	_rn += 1
	_a = (_a + 0x6D2B79F5) & 0xFFFFFFFF
	var t := _mul32(_a ^ (_a >> 15), 1 | _a)
	t = ((t + _mul32(t ^ (t >> 7), 61 | t)) & 0xFFFFFFFF) ^ t
	return float((t ^ (t >> 14)) & 0xFFFFFFFF) / 4294967296.0


func _ready() -> void:
	headless = DisplayServer.get_name() == "headless"
	var path := _arg("ref", "res://scenes/test/enemies_fixtures/enemies_ref.json")
	out_dir = _arg("out", "")
	only = _arg("only", "")
	var txt := FileAccess.get_file_as_string(path)
	if txt == "":
		push_error("enemies_bench: no reference at " + path)
		print("FAIL no reference")
		get_tree().quit(1)
		return
	ref = JSON.parse_string(txt)
	EnemyEnv.mute = true
	EnemyEnv.force_fx = true
	EnemyEnv.rand = _rand
	_proj.ev = _ev; _proj.f = _f
	EnemyEnv.projectiles = _proj
	if not headless and out_dir != "":
		_stage()
	ai = EnemyAI.new()
	ai.hit_proxies = false
	ai.show_hpbars = _arg("hpbars", "") != ""   # enemies_ref.js steps AI.update / AI.sync only: FX.update (hp bars) never runs
	ai.draw = not headless
	add_child(ai)
	ai.set_world(EnemyWorld.flat(200, []))
	ai.W.stub = true   # as enemies_ref.js: ray -> null, los -> true, floorAt -> 0, query -> []
	ai.troops.force_round_rolls = false
	await get_tree().process_frame
	if _arg("turnaround-only", "") == "":
		await _run_all()
	if out_dir != "" and not headless and _arg("turnaround", "") != "":
		await _turnarounds()
	var summary := "enemies_bench: %d runs, %d checks, %d failed" % [report.size(), checks, fails]
	print(summary)
	if out_dir != "":
		DirAccess.make_dir_recursive_absolute(out_dir)
		var fa := FileAccess.open(out_dir.path_join("enemies_compare.json"), FileAccess.WRITE)
		fa.store_string(JSON.stringify({"summary": summary, "runs": report}, " "))
	print("PASS" if (fails == 0 and checks > 1000) else "FAIL")
	get_tree().quit(0 if fails == 0 else 1)


# the stage for pictures: the reference map itself (ZoneWorld + its look: sky, haze, sun shadow, the robots receive
# it) behind the robot, the game camera. The robots still run on the flat stub world, as in enemies_ref.js.
# --map=none: a plain ground plane with the map's look uniforms instead.
var zw: Node
func _stage() -> void:
	get_window().size = Vector2i(VW, VH)
	cam = Camera3D.new()
	cam.fov = float(ref["info"]["fov"])
	cam.keep_aspect = Camera3D.KEEP_HEIGHT
	cam.near = 0.1; cam.far = 560.0
	add_child(cam)
	cam.make_current()
	var map := _arg("map", "mountains")
	if map != "none" and EnemyEnv.cls("ZoneWorld") != null:
		InkLook.auto_update = false
		InkLook.setup_world_view(get_viewport(), cam, "high", 0xD5E3F0)
		var ipost: Variant = InkLook.install_post(cam)
		zw = EnemyEnv.cls("ZoneWorld").new()
		zw.set("build_physics", false)
		add_child(zw)
		if zw.call("load_level", map):
			var sp: Dictionary = ref["info"]["spot"]
			zw.call("begin_look", ipost, Vector3(float(sp["x"]), 0.0, float(sp["z"]) + 9.0))
			cam.environment = InkLook.make_environment(zw.get("look").call("clear_color"))
			zw.call("set_visible_zone", 0)
			if zw.has_method("reset_level_state"):
				zw.call("reset_level_state")
			return
		zw.queue_free(); zw = null
	var we := WorldEnvironment.new()
	we.environment = InkLook.make_environment(0xD5E3F0)
	add_child(we)
	InkLook.setup_world_view(get_viewport(), cam)
	var post: Variant = InkLook.install_post(cam)
	InkLook.begin_level(_arg("level-look", "mountains"), {}, post)
	var mi := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(400, 400)
	mi.mesh = pm
	mi.material_override = InkLook.toon_material({"look": "world", "color": 0xE9EEF2, "vertex_colors": false, "surf": InkLook.surf_flat(0, 0.1)})
	add_child(mi)


func _err(a: float, b: float) -> float:
	return absf(a - b)


func _run_all() -> void:
	for run: Dictionary in ref["runs"]:
		var spec: Dictionary = run["spec"]
		if only != "" and not String(spec["name"]).contains(only):
			continue
		await _run(run)


## the three 2.8 m review-pose views of tools/ref/enemies.js (close-front / close-34 / close-back: turned 0, 0.7, 2.5 rad)
## of every type in the reference, full frames <type>-close-<view>.png, for the library's <type>-turnaround.jpg
func _turnarounds() -> void:
	var done := {}
	for run: Dictionary in ref["runs"]:
		var t: String = run["spec"]["type"]
		if done.has(t) or (only != "" and not t.contains(only)):
			continue
		done[t] = true
		for vw: Array in [["close-front", 0.0], ["close-34", 0.7], ["close-back", 2.5]]:
			var spec := {"name": t + "-" + vw[0], "type": t, "seed": 5, "level": 1, "pose": true, "dist": 2.8, "turn": vw[1], "frames": 4}
			# --tv=type:variant,...: the trooper colourway of the library shot (rolled at random there)
			var hd := {}
			for kv: String in _arg("tv", "").split(",", false):
				if kv.get_slice(":", 0) == t:
					hd = {"tv0": int(kv.get_slice(":", 1)), "rn": 0, "rn0": 0}
			var r := _begin(spec, hd)
			# tools/ref/enemies.js shoots portraits before the run starts: the game loop only syncs (no AI.update),
			# so a flyer stays at the height the script gave it. --warm=n: n syncs instead of 4 (the library's trooper
			# rigs were already blended into their low-ready pose: a pooled rig, see enemies.md)
			var nsync := int(_arg("warm", "4")) if ai.rig != null and ai.rig.TYPES.has(t) else 4
			for i in nsync:
				_k += 1
				ai.sync(_tr_dt())
			await _shoot(spec, {"cam": _cam_for(spec, r), "file": t + "-" + vw[0] + ".png"})


func _begin(spec: Dictionary, head: Dictionary = {}) -> EnemyRobot:
	var sp: Dictionary = ref["info"]["spot"]
	ai.clear(); ai.tokens = 0; ai.soldierSeq = 0; ai.cloaked = false
	_ev.clear(); _f[0] = 0
	_seed(int(spec["seed"]))
	ai.set_level(int(spec.get("level", 1)))
	var dist := float(spec["dist"])
	var sx := float(sp["x"]); var sz := float(sp["z"]); var sa := float(sp["a"])
	var px := sx + sin(sa) * dist
	var pz := sz + cos(sa) * dist
	_pl = {"x": px, "y": 0.0, "z": pz, "vx": 0.0, "vz": 0.0, "alive": true}
	_px = px; _pz = pz
	var pose: bool = spec.get("pose", false)
	var r := ai.spawn(spec["type"], sx, sz, -1, px, pz, {"pose": true} if pose else {})
	var v := r.v
	r.zig = 1.3; r.idleT = 2.1; r.losT = 0.05; r.spin = 0.7; r.fizzT = 0.4; r.wanderT = 0.0; r.walk = 0.5
	if pose:
		r.x = sx; r.z = sz; r.vx = 0.0; r.vz = 0.0
		if v.get("flying", false):
			r.y = minf(r.hy, maxf(0.2, 1.45 - (float(v["y0"]) + float(v["y1"])) / 2.0))
		r.yaw = atan2(px - r.x, pz - r.z) + float(spec["turn"])
	else:
		r.state = "alert"; r.st = 0.0; r.x = sx; r.z = sz; r.y = r.hy if v.get("flying", false) else 0.0
		r.vx = 0.0; r.vz = 0.0; r.can = null; r.ceil = INF; r.landY = 0.0; r.fy = 0.0; r.gy = 0.0
	var st: Dictionary = spec.get("set", {})
	for k: String in st:
		r.set(k, st[k])
	# state that a pooled robot keeps from its earlier life (spawn never resets it in the JS): the trooper colourway,
	# drawn once per robot object (trooperrig.js dress: only while r.trVariant is undefined) -- the reference page had
	# used the slot before the capture, so it drew no random number for it there
	var hv0: Variant = head.get("variant")
	if head.has("tv0"):   # newer references record it before the pose pass: null = undefined (dress draws one)
		r.trVariant = -1 if head["tv0"] == null else int(head["tv0"])
	else:
		var hv: Variant = head.get("variant")
		if hv is Dictionary and (hv as Dictionary).get("trVariant") != null:
			r.trVariant = int(hv["trVariant"])
	if head.has("tv0") and head["tv0"] == null and hv0 is Dictionary and hv0.get("trVariant") != null:
		r.trVariant = int(hv0["trVariant"])   # drawn below with the reference's other draws of this pose pass
	var rn_pre := _rn
	_k += 1
	ai.sync(_tr_dt())
	# three.js draws Math.random() for the UUID of every Object3D / material / texture it makes (generateUUID): the
	# first rig of a trooper type, its kit materials and launcher are made in this pose pass, so the reference drew
	# that many numbers here (head.rn - head.rn0) that no Godot object draws. The same count is drawn and dropped.
	if head.has("rn") and head.has("rn0"):
		var extra := (int(head["rn"]) - int(head["rn0"])) - (_rn - rn_pre)
		for i in maxi(0, extra):
			_rand()
	_last = Vector3(r.x, r.y, r.z)
	return r
var _pl := {}
var _px := 0.0
var _pz := 0.0
var _last := Vector3.ZERO


# trooperrig.js measures its own dt from performance.now(): the reference sets that clock to base + k * 1000 / 60
func _tr_dt() -> float:
	return minf(0.1, ((_base + (_k * 1000.0) / 60.0) - (_base + ((_k - 1) * 1000.0) / 60.0)) / 1000.0)


func _hurt(src: Variant, dmg: float) -> void:
	_ev.append(["hurt", _f[0], dmg, str(src.type) if src is EnemyRobot else str((src as Dictionary).get("type", ""))])


func _on_kill(r: EnemyRobot) -> void:
	_ev.append(["kill", _f[0], r.type])


func _step(spec: Dictionary, r: EnemyRobot) -> void:
	_f[0] += 1
	var f: int = _f[0]
	if spec.get("player", "") == "strafe":
		var sa := float(ref["info"]["spot"]["a"])
		var t := f / 60.0
		var ux := cos(sa); var uz := -sin(sa)
		var s := 3.0 * sin(t * 1.2)
		var sv := 3.0 * 1.2 * cos(t * 1.2)
		_pl["x"] = _px + ux * s; _pl["z"] = _pz + uz * s; _pl["vx"] = ux * sv; _pl["vz"] = uz * sv
	for e: Array in spec.get("events", []):
		if int(e[0]) != f or not r.on:
			continue
		if e[1] == "damage":
			ai.damage(r, r.shield + r.maxHp * float(e[2]), {"kx": float(e[3]), "kz": float(e[4])}, _on_kill)
		if e[1] == "kill":
			ai.damage(r, 1e9, {}, _on_kill)
	ai.update(1.0 / 60.0, {"player": _pl, "activeZone": -1, "hurt": _hurt, "onKill": _on_kill})
	_k += 1
	ai.sync(_tr_dt())
	ai.update_corpses(1.0 / 60.0)


func _cam_for(spec: Dictionary, r: EnemyRobot) -> Dictionary:
	var v := r.v
	if spec.get("pose", false):
		return {"pos": [_px, 1.55, _pz], "at": [r.x, r.y + (float(v["y0"]) + float(v["y1"])) / 2.0, r.z]}
	if r.on:
		_last = Vector3(r.x, r.y, r.z)
	var dx := _px - _last.x
	var dz := _pz - _last.z
	var a := atan2(dx, dz) + deg_to_rad(50.0)
	var cy: float = _last.y + (float(v["y0"]) + float(v["y1"])) / 2.0
	var D := maxf(2.6, (float(v["y1"]) - float(v["y0"])) * 1.9)
	return {"pos": [_last.x + sin(a) * D, maxf(0.5, cy + 0.3), _last.z + cos(a) * D], "at": [_last.x, cy, _last.z]}


static func _m12(t: Transform3D) -> Array:
	var b := t.basis
	return [b.x.x, b.x.y, b.x.z, b.y.x, b.y.y, b.y.z, b.z.x, b.z.y, b.z.z, t.origin.x, t.origin.y, t.origin.z]


func _run(run: Dictionary) -> void:
	var spec: Dictionary = run["spec"]
	var frames: Array = run["frames"]
	var head: Dictionary = run["head"]
	var r := _begin(spec, head)
	_rn0 = _rn
	var res := {"name": spec["name"], "frames": frames.size(), "label_mismatch": 0, "first_label_mismatch": -1, "max": {}, "part_err": 0.0, "part_missing": 0, "part_n": 0,
		"bone_err": 0.0, "bone_n": 0, "corpse_err": 0.0, "corpse_n": 0, "events_ref": 0, "events_gd": 0, "event_err": 0.0, "event_mismatch": 0, "variant_ok": true, "vis_err": 0.0}
	# the variant the seeded spawn rolled, and the hit volumes
	var hv: Dictionary = head["variant"]
	for k: String in hv:
		if hv[k] == null:
			continue
		var mine: Variant = r.get(k)
		var same: bool = (absf(float(mine) - float(hv[k])) < 1e-6) if (hv[k] is float or hv[k] is int) and (mine is float or mine is int) else str(mine) == str(hv[k])
		if not same:
			res["variant_ok"] = false
			res["variant_diff"] = "%s: ref %s / here %s" % [k, str(hv[k]), str(mine)]
	var vv: Dictionary = head["vis"]
	for k: String in vv:
		if vv[k] != null and r.v.has(k):
			res["vis_err"] = maxf(res["vis_err"], absf(float(vv[k]) - float(r.v[k])))
	var mx: Dictionary = res["max"]
	var shots: Array = run.get("shots", [])
	var shot_i := 0
	var T: EnemyAI.TypeRec = ai.types[r.type]
	var is_tr: bool = ai.rig != null and ai.rig.ready and ai.rig.TYPES.has(r.type)
	var trace := _arg("trace", "") != ""
	var first := true
	for fr: Dictionary in frames:
		_step(spec, r)
		if first:
			# wheel roll (gunner, bomber) is never reset by AI.spawn: it carries on from the slot's earlier runs, including
			# the reference's picture pass (a second run of the same spec), so its start value is taken from frame 1
			first = false
			var sd0: Dictionary = fr["s"]
			if sd0.has("roll") and r.v.has("wheelR"):
				res["roll_offset"] = float(sd0["roll"]) - r.roll
				r.roll = float(sd0["roll"])
		if fr.has("rn") and int(fr["rn"]) != _rn and not res.has("first_rn"):
			res["first_rn"] = "f%d ref %d random numbers drawn / here %d" % [int(fr["f"]), int(fr["rn"]), _rn]
		var lab := (r.state + ((":" + r.act) if r.act != "" else "")) if r.on else "dead"
		var rlab: String = (str(fr["state"]) + ((":" + str(fr["act"])) if str(fr["act"]) != "" else "")) if fr["on"] else "dead"
		if lab != rlab:
			res["label_mismatch"] += 1
			if res["first_label_mismatch"] < 0:
				res["first_label_mismatch"] = int(fr["f"])
				res["first_labels"] = "ref %s / here %s" % [rlab, lab]
		if fr["on"] and r.on:
			for k: String in ["x", "y", "z", "yaw", "vx", "vz"]:
				mx[k] = maxf(mx.get(k, 0.0), _err(float(fr[k]), float(r.get(k))))
			var sd: Dictionary = fr["s"]
			for k: String in sd:
				var val: Variant = r.get(k)
				if k == "ksx" or k == "ksy" or k == "ksz":
					val = r.get(k)
				if val == null or sd[k] == null:
					continue
				var ek := _err(float(sd[k]), float(val))
				if ek > 1e-6 and not res.has("first_sim"):
					res["first_sim"] = "f%d %s ref %.6f here %.6f | ref vx %s vz %s yaw %s | here vx %s vz %s yaw %s" % [int(fr["f"]), k, float(sd[k]), float(val), str(fr["vx"]), str(fr["vz"]), str(fr["yaw"]), str(r.vx), str(r.vz), str(r.yaw)]
				mx[k] = maxf(mx.get(k, 0.0), ek)
		if fr.has("parts") and r.on:
			var parts: Dictionary = fr["parts"]
			var drawn := {}
			for Pt in T.part_list:
				for k in Pt.count:
					var idx := r.slot * Pt.count + k
					if Pt.stamp[idx] == ai._frame and not is_tr:
						drawn[Pt.name + ":" + str(k)] = _m12(Pt.xf[idx])
			for key: String in parts:
				res["part_n"] += 1
				if not drawn.has(key):
					res["part_missing"] += 1
					res["part_missing_first"] = "%s @%d (ref draws it)" % [key, int(fr["f"])]
					continue
				var a: Array = parts[key]
				var b: Array = drawn[key]
				for i in 12:
					res["part_err"] = maxf(res["part_err"], _err(float(a[i]), float(b[i])))
			for key: String in drawn:
				if not parts.has(key):
					res["part_missing"] += 1
					res["part_missing_first"] = "%s @%d (only here)" % [key, int(fr["f"])]
		if fr.has("bones") and is_tr:
			var bones: Dictionary = fr["bones"]
			var R: Variant = ai.rig.live.get(r.type + str(r.slot))
			if R == null and not ai.rig.dying.is_empty():
				R = ai.rig.dying[ai.rig.dying.size() - 1]
			if R != null:
				for bn: String in bones:
					var bi: int = R.sk.find_bone(_bone_name(R.sk, bn))
					if bi < 0:
						continue
					var wp: Vector3 = R.xf * ai.rig.bone_global(R, bi).origin
					var a: Array = bones[bn]
					var e := Vector3(float(a[0]), float(a[1]), float(a[2])).distance_to(wp)
					res["bone_err"] = maxf(res["bone_err"], e)
					res["bone_n"] += 1
					if trace and bn == "DEF-handL" and int(fr["f"]) == 1:
						var cb: int = R.sk.find_bone("DEF-hand.L")
						while cb >= 0:
							print("    bone %s q %s gp %s" % [R.sk.get_bone_name(cb), str(R.q[cb]), str(R.gp[cb].origin)])
							cb = R.sk.get_bone_parent(cb)
					if trace and e > 0.01:
						print("  f%d %s %s err %.3f ref %s here %s  w %s os %s xf %s death %s" % [int(fr["f"]), lab, bn, e, str(a), str(wp), str(R.w), str(R.os.clip.name if R.os != null else "-"), str(R.xf.basis.get_euler()), str([R.death.active, R.death.eff, R.death.time]) if R.death != null else "-"])
					var ph := "live" if r.on else "dying"
					res["bone_err_" + ph] = maxf(res.get("bone_err_" + ph, 0.0), e)
			else:
				res["bone_missing"] = int(res.get("bone_missing", 0)) + 1
		if fr.has("corpse"):
			var c: EnemyAI.Corpse = null
			for cc in T.corpses:
				if cc.on:
					c = cc
					break
			if c != null:
				var a: Array = fr["corpse"]
				var b := _m12(T.corpse_xf[c.idx])
				for i in 12:
					res["corpse_err"] = maxf(res["corpse_err"], _err(float(a[i]), float(b[i])))
				res["corpse_n"] += 1
			else:
				res["corpse_missing"] = int(res.get("corpse_missing", 0)) + 1
	# events
	var rev: Array = run["tail"]["ev"]
	res["events_ref"] = rev.size(); res["events_gd"] = _ev.size()
	for i in mini(rev.size(), _ev.size()):
		var a: Array = rev[i]
		var b: Array = _ev[i]
		if str(a[0]) != str(b[0]) or int(a[1]) != int(b[1]):
			res["event_mismatch"] += 1
			if not res.has("event_first"):
				res["event_first"] = "#%d ref %s@%d / here %s@%d" % [i, a[0], int(a[1]), b[0], int(b[1])]
			continue
		for j in range(2, mini(a.size(), b.size())):
			if a[j] is float or a[j] is int:
				var ee := _err(float(a[j]), float(b[j]))
				if ee > res["event_err"]:
					res["event_worst"] = "#%d %s@%d field %d: ref %s here %s" % [i, a[0], int(a[1]), j, str(a[j]), str(b[j])]
				res["event_err"] = maxf(res["event_err"], ee)
	res["event_mismatch"] += absi(rev.size() - _ev.size())
	var sim := 0.0
	for k: String in mx:
		sim = maxf(sim, mx[k])
	res["sim_err"] = sim
	# bones: 3 cm. The troopers' clips are resampled at 30 fps by the importer (fps-troopers.glb.import animation/fps=30)
	# while three.js plays the file's own keys: hands and feet of the death clip land up to 2.5 cm apart in between
	var ok: bool = res["label_mismatch"] == 0 and sim < 1e-3 and res["part_err"] < 1e-3 and res["part_missing"] == 0 and res["bone_err"] < 0.03 and res["corpse_err"] < 1e-3 \
		and res["event_mismatch"] == 0 and res["event_err"] < 1e-3 and res["variant_ok"] and res["vis_err"] < 1e-4
	res["ok"] = ok
	checks += frames.size() * 8 + int(res["part_n"]) + int(res["bone_n"]) + int(res["corpse_n"]) + rev.size()
	if not ok:
		fails += 1
	report.append(res)
	# pictures: enemies_ref.js draws them in a second run of the same spec (pass 2), after the numbers. That run starts
	# from what pass 1 left behind: the robot's colourway is set and the trooper rig and its materials exist, so three.js
	# draws no UUID random numbers there (pass 1 of a type's first run drew hundreds), and the wheels roll on from pass
	# 1. The pictures are made from the same kind of second run here.
	if out_dir != "" and not headless and not shots.is_empty():
		var r2 := _begin(spec, {"tv0": r.trVariant if r.trVariant >= 0 else null, "rn": 0, "rn0": 0})
		var f := 0
		for sh: Dictionary in shots:
			while f < int(sh["frame"]):
				_step(spec, r2)
				f += 1
			await _shoot(spec, sh)
	print("%-20s %s frames %d labels!= %d (first %d %s) sim %s parts %s (n %d, missing %d %s) bones %s (n %d) corpse %s (n %d) events %d/%d err %s mism %d %s%s" % [
		spec["name"], "ok  " if ok else "DIFF", frames.size(), res["label_mismatch"], res["first_label_mismatch"], res.get("first_labels", ""), _e(sim), _e(res["part_err"]), res["part_n"], res["part_missing"],
		res.get("part_missing_first", ""), _e(res["bone_err"]), res["bone_n"], _e(res["corpse_err"]), res["corpse_n"], res["events_gd"], res["events_ref"], _e(res["event_err"]), res["event_mismatch"],
		res.get("event_first", ""), "" if res["variant_ok"] else " VARIANT " + str(res.get("variant_diff", ""))] + ("  bones live %s dying %s" % [_e(res.get("bone_err_live", 0.0)), _e(res.get("bone_err_dying", 0.0))] if res["bone_n"] > 0 else ""))
	if not ok and res.has("event_worst") and res["event_err"] >= 1e-3:
		print("   worst event: ", res["event_worst"])
	if res.has("first_rn"):
		print("   first random-count difference: ", res["first_rn"], " (after the first pose pass: ref %s here %d)" % [str(head.get("rn", "?")), _rn0])
	if not ok and res.has("first_sim"):
		print("   first sim difference: ", res["first_sim"])
	if not ok and _arg("verbose", "") != "":
		print("   max: ", mx)


static func _e(x: float) -> String:
	if x == 0.0:
		return "0"
	var ex := int(floor(log(absf(x)) / log(10.0)))
	return "%.1fe%d" % [x / pow(10.0, ex), ex]


static func _bone_name(sk: Skeleton3D, clean: String) -> String:
	for i in sk.get_bone_count():
		var n := sk.get_bone_name(i)
		if n.replace(".", "") == clean:
			return n
	return clean


func _shoot(spec: Dictionary, shot: Dictionary) -> void:
	var c: Dictionary = shot["cam"]
	if _arg("debug", "") != "" and ai.rig != null:
		for id: String in ai.rig.live:
			var R: Variant = ai.rig.live[id]
			print("shot ", shot["file"], " rig ", id, " root ", R.root.global_position, " vis ", R.root.is_visible_in_tree(), " cam at ", c["at"])
	var pos := Vector3(c["pos"][0], c["pos"][1], c["pos"][2])
	var at := Vector3(c["at"][0], c["at"][1], c["at"][2])
	cam.global_position = pos
	cam.look_at(at, Vector3.UP)
	for i in 3:
		if zw != null:
			zw.call("update_look", 1.0 / 60.0, cam, Vector3(pos.x, 0.0, pos.z) if spec.get("pose", false) else Vector3(_px, 0.0, _pz))
		else:
			InkLook.update(1.0 / 60.0)
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	if not spec.get("pose", false):
		img = img.get_region(CROP)
	DirAccess.make_dir_recursive_absolute(out_dir.path_join("frames"))
	img.save_png(out_dir.path_join("frames").path_join(String(shot["file"])))
