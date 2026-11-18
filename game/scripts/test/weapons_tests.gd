extends Node
## Headless tests of the weapons port against values dumped from the running Inkbolt page
## (scratchpad weapons/ref.js -> scripts/test/weapons_ref/*.json).
##   tools/gd.sh run res://scenes/test/weapons_tests.tscn [-- --ref <dir>] [--only frozen,nums,proj,gear]
## 1) frozen frames: root transform and every arm bone of each reference viewmodel frame
## 2) nums: fire interval, recoil and kick curves, reload stages, swap, aim, throw, melee, motion script, sounds
## 3) proj: frag can, robot bolt, rockets (straight, homing salvo) position over time
## 4) gear: attachment mount points

var ref_dir := "res://scripts/test/weapons_ref"
var W: InkWeapons
var checks := 0
var fails := 0
var lines: Array[String] = []
var worst := {}


func _arg(name: String, def: String) -> String:
	var a := OS.get_cmdline_user_args()
	var i := a.find("--" + name)
	return a[i + 1] if i >= 0 and i + 1 < a.size() else def


func _json(name: String) -> Variant:
	var p := ref_dir.path_join(name + ".json")
	if not FileAccess.file_exists(p):
		return null
	return JSON.parse_string(FileAccess.get_file_as_string(p))


func ok(name: String, cond: bool, info: String = "") -> void:
	checks += 1
	if not cond:
		fails += 1
		lines.append("FAIL " + name + "  " + info)


func near(name: String, a: float, b: float, tol: float) -> void:
	var d := absf(a - b)
	var key := name.get_slice(":", 0)
	if d > float(worst.get(key, 0.0)):
		worst[key] = d
	ok(name, d <= tol, "got %.6f want %.6f (tol %.6f)" % [a, b, tol])


## Math.random of the capture pages (mulberry32)
class Mulberry:
	var a := 0
	func _init(seed: int) -> void:
		a = seed
	func next() -> float:
		a = (a + 0x6D2B79F5) & 0xFFFFFFFF
		var t := _imul(a ^ (a >> 15), 1 | a)
		t = ((t + _imul(t ^ (t >> 7), 61 | t)) & 0xFFFFFFFF) ^ t
		return float((t ^ (t >> 14)) & 0xFFFFFFFF) / 4294967296.0
	static func _imul(x: int, y: int) -> int:
		x &= 0xFFFFFFFF
		y &= 0xFFFFFFFF
		return ((x & 0xFFFF) * y + ((((x >> 16) & 0xFFFF) * y & 0xFFFF) << 16)) & 0xFFFFFFFF


static func xf_of(m: Array) -> Transform3D:
	return Transform3D(Basis(Vector3(m[0], m[1], m[2]), Vector3(m[4], m[5], m[6]), Vector3(m[8], m[9], m[10])), Vector3(m[12], m[13], m[14]))


func _ready() -> void:
	ref_dir = _arg("ref", ref_dir)
	var only := _arg("only", "frozen,nums,proj,gear").split(",")
	W = InkWeapons.new()
	W.audio_on = false
	add_child(W)
	if only.has("frozen"):
		_frozen()
	if only.has("nums"):
		_nums()
	if only.has("proj"):
		_proj()
	if only.has("gear"):
		_gear()
	var agg := {}
	for l in lines:
		var k := l.get_slice("  ", 0)
		if not agg.has(k):
			agg[k] = [0, l]
		agg[k][0] += 1
	var shown := 0
	for k: String in agg:
		if shown < 80:
			print("%s   [x%d]" % [agg[k][1], agg[k][0]])
		shown += 1
	if shown > 80:
		print("... %d more kinds of failure" % (shown - 80))
	var ks := worst.keys()
	ks.sort()
	for k: String in ks:
		print("worst  %-28s %.6f" % [k, worst[k]])
	if checks < 200:
		fails += 1
		print("FAIL test run aborted early (%d checks)" % checks)
	print("WEAPONS TESTS: %d checks, %d failed -> %s" % [checks, fails, "FAILED" if fails > 0 else "ALL PASS"])
	get_tree().quit(1 if fails > 0 else 0)


const GUNS := ["pip", "handcannon", "twintap", "buzz", "whisk", "hornet", "rivet", "triplet", "longtom", "brick", "needle", "scrapper", "vanguard", "thunder", "railspike", "hothead", "murmur"]


## put the viewmodel in the state a reference frame dump describes (shared with the bench)
static func apply_dump(Wn: InkWeapons, s: Dictionary, d: Dictionary) -> void:
	var cur: String = d["cur"] if d["cur"] != null else "rivet"
	s["melee"] = null
	s["throwing"] = null
	s["cur"] = null
	Wn.equip(s, cur, true)
	s["state"] = d["state"]
	s["t"] = d["t"]
	if d["melee"] != null:
		var md: Dictionary = d["melee"]
		for k: String in Wn.models:
			Wn.show_model(k, false)
		Wn.model(md["id"])
		Wn.show_model(md["id"], true)
		s["melee"] = {"id": md["id"], "def": InkWeapons.WEAPONS[md["id"]], "t": md["t"], "dur": md["dur"], "hits": 2, "combo": md["combo"]}
	s["aim"] = d["aim"]
	s["sprintK"] = d["sprintK"]
	s["slideK"] = d["slideK"]
	s["flashT"] = d["flashT"]
	for k: String in d["kick"]:
		s[k] = d["kick"][k]
	var m: Dictionary = InkWeapons.mo(s)
	for k: String in d["vm"]:
		m[k] = d["vm"][k]
	# the clips on screen with their times and weights
	for a: InkWeapons.Act in Wn.acts:
		a.scheduled = false
	Wn.acts.clear()
	var seen := {}
	for ad: Dictionary in d["acts"]:
		var c: InkWeapons.Clip = Wn.clips[ad["clip"]]
		var act := Wn._action(c, seen.has(ad["clip"]))
		seen[ad["clip"]] = true
		act.reset()
		act.scheduled = true
		act.time = ad["time"]
		act.weight = ad["w"]
		act.w = ad["_w"]
		act.paused = true
		Wn.acts.append(act)
	Wn.anim_name = d["animName"] if d["animName"] != null else ""
	Wn.anim_once = d["animOnce"]
	Wn.action = Wn.acts[Wn.acts.size() - 1] if not Wn.acts.is_empty() else null
	for k: String in Wn.held:
		Wn.show_held(k, bool(d["held"].get(k, false)))


func _frozen() -> void:
	var index: Variant = _json("index")
	if index == null:
		ok("frozen: reference index found in " + ref_dir, false)
		return
	var s := W.create(GUNS)
	var n := 0
	for name: String in index:
		var d: Variant = _json(name)
		if d == null:
			continue
		var shot: Dictionary = d["shot"]
		apply_dump(W, s, d)
		var o: Dictionary = shot.get("o", {})
		var player := {"vx": 0.0, "vz": 0.0, "vy": 0.0, "yaw": 0.9, "onGround": true, "sprinting": false, "sliding": false, "bobT": 0.0}
		if shot["kind"] == "frozen":
			var sp := 7.2 if o.has("sprint") else 0.0
			player["vx"] = -sin(0.9) * sp
			player["vz"] = -cos(0.9) * sp
			player["sprinting"] = o.has("sprint")
			player["sliding"] = o.has("slide")
			W.pose(s, 0.0, player, 0.0, 0.0, true, 0.0)
		else:
			# a live frame: the dumped motion state through the placement half of pose (no clip advance)
			W.pose_place(s, 0.0, player, true, 0.0, false)
			W.evaluate()
		var want: Dictionary = d["vmRoot"]
		var tag := "frozen " + name
		if shot["kind"] == "frozen":   # live frames carry the idle-life clock and the bob phase of that frame: bones only
			for i in 3:
				near("root pos (m):" + tag, W.position[i], want["pos"][i], 0.00002)
				near("root rot (rad):" + tag, W.root_euler()[i], want["rot"][i], 0.00002)
		# every bone, in viewmodel-camera space, relative to the root (so live frames compare the arms alone)
		var root_ref := Transform3D(Basis.from_euler(Vector3(want["rot"][0], want["rot"][1], want["rot"][2]), EULER_ORDER_XYZ) * Basis.from_scale(Vector3.ONE * 0.85), Vector3(want["pos"][0], want["pos"][1], want["pos"][2]))
		var inv := root_ref.affine_inverse()
		for bn: String in d["bones"]:
			if not W.bone_idx.has(bn):
				continue
			var ref := inv * xf_of(d["bones"][bn])
			var got: Transform3D = W.skel.get_bone_global_pose(W.bone_idx[bn])
			near("bone pos (m):" + tag + " " + bn, got.origin.distance_to(ref.origin), 0.0, 0.00005)
			var ang := got.basis.get_rotation_quaternion().angle_to(ref.basis.get_rotation_quaternion())
			near("bone rot (rad):" + tag + " " + bn, ang, 0.0, 0.003)
		# the gun, magazine and muzzle socket (rig space)
		var mid: String = d["melee"]["id"] if d["melee"] != null else d["cur"]
		var md: Dictionary = W.models[mid]
		var vm_inv := W.global_transform.affine_inverse()
		for pair in [["gunM", md["mesh"]], ["magM", md["mag"]], ["muzzleM", md["muzzle"]]]:
			if d.has(pair[0]) and pair[1] != null:
				var gref := inv * xf_of(d[pair[0]])
				var ggot: Transform3D = vm_inv * (pair[1] as Node3D).global_transform
				near("%s pos (m):%s" % [pair[0], tag], ggot.origin.distance_to(gref.origin), 0.0, 0.00005)
		n += 1
	ok("frozen: at least 80 reference frames compared (%d)" % n, n >= 80)


# ---------------------------------------------------------------------------------------------- nums
var _rng: Mulberry
var _frame := 0
var _events: Array = []
var _audio: Array = []


func _P() -> Dictionary:
	return {"vx": 0.0, "vz": 0.0, "vy": 0.0, "yaw": 0.9, "onGround": true, "sprinting": false, "sliding": false, "moving": false, "bobT": 0.0, "alive": true}


func _reset(s: Dictionary, id: String, seed: int) -> Dictionary:
	_rng = Mulberry.new(seed)
	W.rand = _rng.next
	s["melee"] = null
	s["throwing"] = null
	s["pending"] = null
	s["fx"] = {}
	W.equip(s, id, true)
	s["state"] = "idle"
	var g: Dictionary = W.current(s)
	g["mag"] = W.mag_size(s, g["def"])
	if InkWeapons.truthy(g["def"].get("ammo")):
		s["ammo"]["rocket"] = 40.0
	elif not is_inf(InkWeapons.get_reserve(s, g)):
		InkWeapons.set_reserve(s, g, 999.0)
	for k: String in ["recoilP", "recoilY", "next", "flashT", "aim", "t", "shoveT", "kickZ", "kickZv", "kickR", "kickRv", "kickL", "kickLv", "kickS", "kickSv", "kzT", "kzTv", "krT", "krTv", "klT", "klTv", "ksT", "ksTv", "sprintK", "slideK"]:
		s[k] = 0.0
	s["sinceShot"] = 9.0
	s["shotsInRow"] = 0
	s["burst"] = 0
	s["aimT"] = 0
	s["comboT"] = 9.0
	s["combo"] = 0
	for a: InkWeapons.Act in W.acts:
		a.stop()
	W.acts.clear()
	W.anim_name = ""
	W.action = null
	W.fade_d = 0.0
	W.anim(s, "Idle", {"fade": 0.0})
	W.pose(s, 0.0, _P(), 0.0, 0.0, true, 0.0)
	_frame = 0
	_events = []
	_audio = []
	W.audio_log = []
	return g


func _root() -> Array:
	var e := W.root_euler()
	return [W.position.x, W.position.y, W.position.z, e.x, e.y, e.z]


func _acts() -> Array:
	var out: Array = []
	for a: InkWeapons.Act in W.acts:
		out.append([a.clip.name, a.time, a.w])
	return out


## one frame as the page's run(): update, pose, then the audio of that frame is stamped
func _step(s: Dictionary, i: int, inp: Dictionary, p: Dictionary) -> void:
	_frame = i
	var ctx := {"player": p, "cam": null, "input": inp,
		"shoot": func(_o: Vector3, _d: Vector3, _def: Dictionary, k: int) -> void: _events.append([i, k]),
		"rocket": func(_def: Dictionary, _c: Variant, _sp: float) -> void: _events.append([i, "rocket"]),
		"melee": func(_d: Dictionary, c: int, h: int) -> int:
			_events.append([i, "melee", c, h])
			return 0,
		"onThrow": func() -> void: _events.append([i, "throw"])}
	W.update(s, 1.0 / 60.0, ctx)
	W.pose(s, 1.0 / 60.0, p, float(inp.get("lookDX", 0.0)), float(inp.get("lookDY", 0.0)), true, i / 60.0)
	_stamp(i)


func _stamp(i: int) -> void:
	for e: Array in W.audio_log:
		_audio.append([i, e[0], e[1]])
	(W.audio_log as Array).clear()


func _cmp_row(tag: String, got: Array, want: Array, tol: float) -> void:
	for k in want.size():
		if want[k] is Array or want[k] is String or want[k] is bool or want[k] == null:
			continue
		near(tag, float(got[k]), float(want[k]), tol)


func _cmp_acts(tag: String, got: Array, want: Array) -> void:
	ok(tag + " clip count", got.size() == want.size(), "got %s want %s" % [got, want])
	if got.size() != want.size():
		return
	for k in want.size():
		ok(tag + " clip name", got[k][0] == want[k][0], "got %s want %s" % [got, want])
		near("clip time (s):" + tag, got[k][1], want[k][1], 0.00002)
		near("clip weight:" + tag, got[k][2], want[k][2], 0.00002)


func _cmp_events(tag: String, got: Array, want: Array) -> void:
	ok(tag, str(got) == str(want).replace(".0,", ",").replace(".0]", "]"), "got %s want %s" % [got, want])


func _cmp_audio(tag: String, want: Array) -> void:
	ok(tag + " sound count", _audio.size() == want.size(), "got %s want %s" % [_audio, want])
	if _audio.size() != want.size():
		return
	for k in want.size():
		var w: Array = want[k]
		var g: Array = _audio[k]
		ok(tag + " sound %d" % k, int(g[0]) == int(w[0]) and g[1] == w[1], "got %s want %s" % [g, w])
		var wo: Variant = w[2]
		var go: Dictionary = g[2]
		if wo is Dictionary:
			if wo.get("pitch") != null:
				near("sound pitch:" + tag, float(go.get("pitch", 1.0)), float(wo["pitch"]), 0.00002)
			if wo.get("gain") != null:
				near("sound gain:" + tag, float(go.get("gain", 1.0)), float(wo["gain"]), 0.00002)
		else:
			ok(tag + " sound %d has no options" % k, go.is_empty(), str(go))


func _nums() -> void:
	var N: Variant = _json("nums")
	if N == null:
		ok("nums.json found in " + ref_dir, false)
		return
	# the page's save had rolled magazines on some guns (IB.WeaponDrops.rollOf): the same rolls here
	var rolls := {}
	for id: String in GUNS:
		rolls[id] = {"mag": N["guns"][id]["magSize"]}
	W.roll_of = func(id: String) -> Variant: return rolls.get(id)
	var s := W.create(GUNS)
	var DT := 1.0 / 60.0
	var idle := {"fire": false, "firePressed": false, "aim": false}
	# clip lengths and track counts, sight points, class rows
	for cn: String in N["clips"]:
		ok("clip exists " + cn, W.clips.has(cn))
		if W.clips.has(cn):
			near("clip length (s):" + cn, (W.clips[cn] as InkWeapons.Clip).duration, N["clips"][cn][0], 0.00001)
	ok("clip count", W.clips.size() == (N["clips"] as Dictionary).size(), "%d vs %d" % [W.clips.size(), (N["clips"] as Dictionary).size()])
	for id: String in N["sights"]:
		if N["sights"][id] == null:
			continue
		W.model(id)
		var sp: Vector3 = W.sight_of(id)
		for k in 3:
			near("sight point (m):" + id, sp[k], N["sights"][id][k], 0.00001)
	for c: String in N["classes"]:
		var row := InkWeapons.vm_class(c)
		for k: String in N["classes"][c]:
			near("class row:" + c + "." + k, float(row[k]), float(N["classes"][c][k]), 1e-9)
	for id: String in N["spread"]:
		_reset(s, id, 51)
		var p := _P()
		var want: Array = N["spread"][id]
		near("spread (deg):" + id, W.spread(s, p), want[0], 0.00001)
		s["sinceShot"] = 0.1
		s["shotsInRow"] = 3
		near("spread (deg):" + id, W.spread(s, p), want[1], 0.00001)
		p["moving"] = true
		near("spread (deg):" + id, W.spread(s, p), want[2], 0.00001)
		p["onGround"] = false
		near("spread (deg):" + id, W.spread(s, p), want[3], 0.00001)
		s["aim"] = 1.0
		near("spread (deg):" + id, W.spread(s, p), want[4], 0.00001)
		s["aim"] = 0.0
	for id: String in GUNS:
		var R: Dictionary = N["guns"][id]
		# tap: one trigger pull, 60 frames: recoil, kick springs, flash timer, magazine, cycle timer, root transform
		var g := _reset(s, id, 11)
		var p := _P()
		for i in 60:
			_step(s, i, {"fire": i == 0, "firePressed": i == 0, "aim": false}, p)
			var w: Array = R["tap"][i]
			_cmp_row("tap recoil / kick:" + id, [s["recoilP"], s["recoilY"], s["kickZ"], s["kickR"], s["kickL"], s["kickS"], s["flashT"], g["mag"], s["next"]], w.slice(0, 9), 0.00002)
			_cmp_row("tap root (m, rad):" + id, _root(), w.slice(9, 15), 0.00003)
		_cmp_events("tap shots " + id, _events, R["tapShots"])
		_cmp_audio("tap " + id, R["tapAudio"])
		# hold: trigger held 150 frames: every shot's frame, the recoil climb, the clip blend of the first half second
		g = _reset(s, id, 12)
		p = _P()
		for i in 150:
			_step(s, i, {"fire": true, "firePressed": i == 0, "aim": false}, p)
			var w: Array = R["hold"][i]
			near("hold recoilP (rad):" + id, s["recoilP"], w[0], 0.00002)
			ok("hold mag/state/row " + id, int(g["mag"]) == int(w[1]) and s["state"] == w[2] and int(s["shotsInRow"]) == int(w[3]), "frame %d got %s %s %s want %s" % [i, g["mag"], s["state"], s["shotsInRow"], w])
			if i < 30:
				_cmp_acts("hold " + id + " f%d" % i, _acts(), R["holdActs"][i])
		_cmp_events("hold shot frames " + id, _events, R["holdShots"])
		_cmp_audio("hold " + id, R["holdAudio"])
		# reload from empty
		g = _reset(s, id, 13)
		p = _P()
		g["mag"] = 0.0
		W.reload(s)
		near("reload time (s):" + id, s["reloadT"], R["reloadT"], 0.00001)
		near("mag size:" + id, W.mag_size(s, g["def"]), R["magSize"], 0.0)
		var states: Array = []
		var last := ""
		for i in (R["reload"] as Array).size():
			_step(s, i, idle, p)
			if s["state"] != last:
				last = s["state"]
				states.append([i, last])
			var w: Array = R["reload"][i]
			ok("reload mag " + id, int(g["mag"]) == int(w[0]), "frame %d got %s want %s" % [i, g["mag"], w[0]])
			near("reload clock (s):" + id, s["t"], w[1], 0.00002)
			if w.size() > 2:
				_cmp_acts("reload " + id + " f%d" % i, _acts(), w[2])
				_cmp_row("reload root (m, rad):" + id, _root(), w[3], 0.00003)
		_cmp_events("reload stages " + id, states, R["reloadStates"])
		_cmp_audio("reload " + id, R["reloadAudio"])
		# swap to another gun
		g = _reset(s, id, 14)
		p = _P()
		W.equip(s, "rivet" if id == "pip" else "pip", false)
		_stamp(0)
		states = []
		last = ""
		for i in 60:
			_step(s, i, idle, p)
			var key: String = str(s["state"]) + ":" + str(s["cur"])
			if key != last:
				last = key
				states.append([i, s["state"], s["cur"]])
			var w: Array = R["swap"][i]
			near("swap stow:" + id, s["vm"]["stow"], w[0], 0.00002)
			_cmp_row("swap root (m, rad):" + id, _root(), w.slice(1, 7), 0.00003)
			_cmp_acts("swap " + id + " f%d" % i, _acts(), w[7])
		_cmp_events("swap stages " + id, states, R["swapStates"])
		var sa: Array = (R["swapAudio"] as Array).duplicate()
		if not sa.is_empty() and int(sa[sa.size() - 1][0]) == 59:
			sa.pop_back()   # the page logged the next scenario's instant equip into this list
		_cmp_audio("swap " + id, sa)
		# aim in 40 frames, out 40
		g = _reset(s, id, 15)
		p = _P()
		for i in 80:
			_step(s, i, {"fire": false, "firePressed": false, "aim": i < 40}, p)
			var w: Array = R["ads"][i]
			near("aim (gameplay):" + id, s["aim"], w[0], 0.00002)
			near("aim (viewmodel ease):" + id, s["vm"]["ads"], w[1], 0.00002)
			_cmp_row("aim root (m, rad):" + id, _root(), w.slice(2, 8), 0.00003)
		# frag throw
		g = _reset(s, id, 16)
		p = _P()
		W.throw_start(s)
		near("throw length (s):" + id, s["throwing"]["dur"], R["throwDur"], 0.00001)
		for i in 60:
			_step(s, i, idle, p)
			var w: Array = R["throwRows"][i]
			ok("throw state " + id, (s["throwing"] != null) == bool(w[0]) and (W.held["Frag"] as Node3D).visible == bool(w[1]), "frame %d" % i)
			if w.size() > 2:
				_cmp_acts("throw " + id + " f%d" % i, _acts(), w[2])
				_cmp_row("throw root (m, rad):" + id, _root(), w[3], 0.00003)
		_cmp_events("throw release " + id, _events, R["throwEvents"])
		_cmp_audio("throw " + id, R["throwAudio"])
	# motion script: run, sprint, stop, jump, land, strafe, look turn
	for id: String in ["rivet", "pip", "hothead"]:
		_reset(s, id, 21)
		var p := _P()
		var rows: Array = N["motion"][id]
		for i in 240:
			_step(s, i, {"fire": false, "firePressed": false, "aim": false, "lookDX": 12.0 if (i >= 180 and i < 200) else 0.0, "lookDY": -6.0 if (i >= 190 and i < 200) else 0.0}, p)
			var w: Array = rows[i]
			_cmp_row("motion root (m, rad):" + id, _root(), w.slice(0, 6), 0.00003)
			near("motion sprint blend:" + id, s["sprintK"], w[6], 0.00002)
			_cmp_acts("motion " + id + " f%d" % i, _acts(), w[7])
			var n := i + 1
			var sp := 0.0
			var side := 0.0
			if n >= 30 and n < 60:
				sp = 6.0
			elif n >= 60 and n < 90:
				sp = 7.2
			elif n >= 150 and n < 180:
				side = 5.0
			p["sprinting"] = n >= 60 and n < 90
			var yaw: float = p["yaw"]
			p["vx"] = -sin(yaw) * sp + cos(yaw) * side
			p["vz"] = -cos(yaw) * sp + -sin(yaw) * side
			p["moving"] = sp + side > 0.0
			p["bobT"] = float(p["bobT"]) + Vector2(p["vx"], p["vz"]).length() * DT * 1.9
			if n == 120:
				p["onGround"] = false
				p["vy"] = 6.5
			if not p["onGround"]:
				p["vy"] = float(p["vy"]) - 22.0 * DT
				if n > 121 and float(p["vy"]) < -6.5:
					p["onGround"] = true
			else:
				p["vy"] = 0.0
	_reset(s, "rivet", 22)
	var ps := _P()
	for i in 90:
		_step(s, i, idle, ps)
		var w: Array = N["motion"]["rivetSlide"][i]
		_cmp_row("slide root (m, rad):rivet", _root(), w.slice(0, 6), 0.00003)
		near("slide blend:rivet", s["slideK"], w[6], 0.00002)
		_cmp_acts("slide f%d" % i, _acts(), w[7])
		ps["sliding"] = i + 1 >= 10 and i + 1 < 50
		ps["vx"] = -sin(0.9) * 8.0 if ps["sliding"] else 0.0
		ps["vz"] = -cos(0.9) * 8.0 if ps["sliding"] else 0.0
	# melee: four swings pressed 2 frames after each one ends (combos), hit frames, the drop-out, the re-draw
	for id: String in ["dagger", "nunchucks", "katana", "eaxe"]:
		var R: Dictionary = N["melee"][id]
		_reset(s, "rivet", 31)
		var p := _P()
		W.melee_start(s, id)
		_stamp(0)
		near("swing time (s):" + id, s["melee"]["dur"], R["dur"], 0.00001)
		var states: Array = []
		var last := ""
		var again := -1
		var swings := 1
		for i in 260:
			_step(s, i, idle, p)
			var key: String = ("melee%d" % int(s["melee"]["combo"]) if s["melee"] != null else str(s["state"])) + ":" + str(s["cur"])
			if key != last:
				last = key
				states.append([i, key])
			var w: Array = R["rows"][i]
			near("melee drop-out:" + id, s["vm"]["out"], w[0], 0.00002)
			near("melee stow:" + id, s["vm"]["stow"], w[1], 0.00002)
			_cmp_row("melee root (m, rad):" + id, _root(), w.slice(2, 8), 0.00003)
			if w.size() > 8:
				_cmp_acts("melee " + id + " f%d" % i, _acts(), w[8])
			if s["melee"] == null and again < 0 and swings < 4:
				again = i + 2
			if i == again:
				W.melee_start(s, id)
				_stamp(i)
				swings += 1
				again = -1
		_cmp_events("melee stages " + id, states, R["states"])
		_cmp_events("melee hit frames " + id, _events, R["events"])
		_cmp_audio("melee " + id, R["audio"])
	# shove
	_reset(s, "rivet", 41)
	var pv := _P()
	W.shove(s)
	for i in 40:
		_step(s, i, idle, pv)
		var w: Array = N["shove"][i]
		_cmp_row("shove kick:rivet", [s["kickZ"], s["kickR"], s["shoveT"]], w.slice(0, 3), 0.00002)
		_cmp_row("shove root (m, rad):rivet", _root(), w.slice(3, 9), 0.00003)
	W.rand = func() -> float: return randf()
	W.roll_of = func(_id: String) -> Variant: return null
	W.audio_log = null


# ---------------------------------------------------------------------------------------------- projectiles
class FakeWorld:
	extends RefCounted
	var box := {}
	func ray(_x: float, _y: float, _z: float, _dx: float, _dy: float, _dz: float, _m: float) -> Variant:
		return null
	func los(_ax: float, _ay: float, _az: float, _bx: float, _by: float, _bz: float) -> bool:
		return true
	func floor_at(_x: float, _z: float, _y: float) -> float:
		return 0.0
	func query(x0: float, _z0: float, x1: float, _z1: float) -> Array:
		if not box.is_empty() and x1 > float(box["x0"]) and x0 < float(box["x1"]):
			return [box]
		return []


func _proj() -> void:
	var N: Variant = _json("nums")
	if N == null or not (N as Dictionary).has("proj"):
		ok("nums.json with projectile dumps found", false)
		return
	var P: Dictionary = N["proj"]
	var DT := 1.0 / 60.0
	var fw := FakeWorld.new()
	WeaponsEnv.world = fw
	# frag can: flight, bounces, rest, fuse (flat empty world), then against a wall box
	var T := InkThrowables.new()
	add_child(T)
	for case: String in ["frag", "fragWall"]:
		if not P.has(case):
			continue
		var C: Dictionary = P[case]
		fw.box = C.get("box", {})
		var rng := Mulberry.new(61 if case == "frag" else 62)
		T.rand = rng.next
		T.clear()
		var boom: Array = []
		T.on_explode = func(x: float, y: float, z: float, R: float, D: float, Dr: float) -> void: boom.assign([x, y, z, R, D, Dr])
		var st: Array = C["start"]
		var g := T.throw(st[0], st[1], st[2], st[3], st[4], st[5], InkWeapons.data()["frag"], 1.0)
		var n := 0
		for i in 200:
			if not g["on"]:
				break
			T.update(DT)
			var w: Array = C["rows"][i]
			var got := [g["x"], g["y"], g["z"], g["vx"], g["vy"], g["vz"], 1.0 if g["rest"] else 0.0, g["bounces"]]
			if w.size() > 8:
				got.append_array([g["rx"], g["rz"]])
			_cmp_row("%s can (m, m/s):" % case, got, w, 0.00002)
			n += 1
		ok("%s: fuse length in frames" % case, n == (C["rows"] as Array).size(), "%d vs %d" % [n, (C["rows"] as Array).size()])
		if C.has("boom"):
			_cmp_row("frag blast (pos, R, D, Dr):", boom, C["boom"], 0.00002)
	fw.box = {}
	T.queue_free()
	# robot bolt
	if P.has("bolt"):
		var Pj := InkProjectiles.new()
		add_child(Pj)
		var st: Array = P["bolt"]["start"]
		var b := Pj.fire(st[0], st[1], st[2], st[3], st[4], st[5], st[6], st[7], null)
		var n := 0
		for i in 200:
			if not b["on"]:
				break
			Pj.update(DT, {})
			_cmp_row("bolt (m, s):", [b["x"], b["y"], b["z"], b["t"]], P["bolt"]["rows"][i], 0.00002)
			n += 1
		ok("bolt life in frames", n == int(P["bolt"]["life"]), "%d vs %d" % [n, int(P["bolt"]["life"])])
		var bd := [[0, 5, 100, false], [1, 5, 100, false], [2.5, 5, 100, true], [4.9, 5, 100, false], [5, 5, 100, false]]
		for i in bd.size():
			near("blast damage falloff:", InkProjectiles.blast_damage(bd[i][0], bd[i][1], bd[i][2], bd[i][3]), P["blastDamage"][i], 0.00001)
		var sh := [[0, 1, 0, 2, 1, 0, 1, 0, 2, 0.2, 0.35, 0.08], [0, 1, 0, 2, 1, 0, 1, 0, 2, 0.6, 0.35, 0.08], [0, 3, 0, 2, 3, 0, 1, 0, 2, 0, 0.35, 0.08]]
		for i in sh.size():
			var a: Array = sh[i]
			ok("segment vs capsule %d" % i, InkProjectiles.seg_hits_capsule(a[0], a[1], a[2], a[3], a[4], a[5], a[6], a[7], a[8], a[9], a[10], a[11]) == bool(P["segHits"][i]))
		Pj.queue_free()
	# rockets
	var L := InkLaunchers.new()
	add_child(L)
	L.W = W
	var none: Dictionary = InkData.launcher_elements()["none"]
	var snap := func(r: Dictionary) -> Array: return [r["x"], r["y"], r["z"], r["vx"], r["vy"], r["vz"], r["sp"], r["t"], 1.0 if r["on"] else 0.0]
	var flight := func(rows: Array, tag: String) -> void:
		var n := 0
		for i in rows.size():
			L.update(DT, {})
			var live: Array = L.rockets.filter(func(r: Dictionary) -> bool: return r["on"] or float(r["t"]) > 0.0).slice(0, 8)
			ok(tag + " rockets in flight", live.size() == (rows[i] as Array).size(), "frame %d: %d vs %d" % [i, live.size(), (rows[i] as Array).size()])
			for k in mini(live.size(), (rows[i] as Array).size()):
				_cmp_row(tag + " (m, m/s, s):", snap.call(live[k]), rows[i][k], 0.0002)
			n += 1
		ok(tag + ": flight compared", n == rows.size() and n > 100, str(n))
	if P.has("hothead"):
		var H: Dictionary = P["hothead"]
		var cam := Node3D.new()
		add_child(cam)
		var q: Array = H["cam"]["quat"]
		cam.global_transform = Transform3D(Basis(Quaternion(q[0], q[1], q[2], q[3])), Vector3(H["cam"]["pos"][0], H["cam"]["pos"][1], H["cam"]["pos"][2]))
		var mz := InkWeapons.muzzle_world(cam)
		for k in 3:
			near("muzzle point (m):hothead", mz[k], H["muzzle"][k], 0.00002)
		var d := -cam.global_transform.basis.z
		var st: Array = H["start"]
		for k in 3:
			near("rocket start (m):hothead", (mz + d * 0.25)[k], st[k], 0.00002)
		# the page aimed at the real map: the start direction must be the line from the muzzle to a point on the view ray
		var v := Vector3(st[3], st[4], st[5]).normalized()
		var o := cam.global_position
		var om := (o - (mz + d * 0.25)).cross(v)
		var dv := d.cross(v)
		var t := -om.dot(dv) / dv.length_squared()
		near("rocket start direction (rad off the aim line):hothead", (o + d * t - (mz + d * 0.25)).normalized().angle_to(v), 0.0, 0.0001)
		for r: Dictionary in L.rockets:
			r["t"] = 0.0
		L.clear()
		L.spawn_rocket(InkWeapons.data()["hothead"], st[0], st[1], st[2], st[3], st[4], st[5], st[6], {"elem": none, "mul": 1.0, "sc": 1.0})
		flight.call(H["rows"], "hothead rocket")
		cam.queue_free()
	if P.has("murmur"):
		var M: Dictionary = P["murmur"]
		var cam := Camera3D.new()
		add_child(cam)
		var q: Array = M["cam"]["quat"]
		cam.global_transform = Transform3D(Basis(Quaternion(q[0], q[1], q[2], q[3])), Vector3(M["cam"]["pos"][0], M["cam"]["pos"][1], M["cam"]["pos"][2]))
		var def: Dictionary = InkWeapons.data()["murmur"]
		# no robots: the aim point, then spots around it
		var lk := L.compute_locks(def, cam)
		ok("murmur lock count", lk.size() == (M["locks"] as Array).size())
		for i in mini(lk.size(), (M["locks"] as Array).size()):
			_cmp_row("murmur lock point (m):", [lk[i]["x"], lk[i]["y"], lk[i]["z"]], [M["locks"][i]["x"], M["locks"][i]["y"], M["locks"][i]["z"]], 0.0002)
		for r: Dictionary in L.rockets:
			r["t"] = 0.0
		L.clear()
		var rng := Mulberry.new(72)
		L.rand = rng.next
		var s0: Dictionary = M["salvo"][0]
		L.queue_salvo(def, cam.global_transform.basis, Vector3(s0["x"], s0["y"], s0["z"]), lk, InkLaunchers.missiles_for(def, "gray"), none, 1.0)
		ok("murmur salvo size", L.salvo.size() == (M["salvo"] as Array).size())
		for i in mini(L.salvo.size(), (M["salvo"] as Array).size()):
			var e: Dictionary = L.salvo[i]
			var w: Dictionary = M["salvo"][i]
			_cmp_row("murmur salvo (delay s, launch dir):", [e["t"], e["dx"], e["dy"], e["dz"], e["lock"]["x"], e["lock"]["y"], e["lock"]["z"]], [w["t"], w["dx"], w["dy"], w["dz"], w["lock"][0], w["lock"][1], w["lock"][2]], 0.0002)
		flight.call(M["rows"], "murmur missiles")
		cam.queue_free()
	L.queue_free()
	WeaponsEnv.world = null


func _gear() -> void:
	var G: Variant = _json("gear")
	if G == null:
		ok("gear.json found in " + ref_dir, false)
		return
	var gear := InkGear.new()
	gear.W = W
	var s := W.create(GUNS)
	# attachment mount points of every gun (muzzle can, scope, grip) from its sockets and mesh
	for id: String in G["mounts"]:
		var m: Variant = gear.mounts(id)
		ok("mounts " + id, m != null)
		if m == null:
			continue
		var want: Dictionary = G["mounts"][id]
		for k in 3:
			near("mount muzzle (m):" + id, (m["muzzle"] as Vector3)[k], want["muzzle"][k], 0.00001)
			near("mount scope (m):" + id, (m["scope"] as Vector3)[k], want["scope"][k], 0.00001)
			near("mount grip (m):" + id, (m["grip"] as Vector3)[k], want["grip"][k], 0.00001)
		near("mount sightZ (m):" + id, m["sightZ"], want["sightZ"], 0.00001)
	for n: String in G["tips"]:
		for k in 3:
			near("can tip (m):" + n, (gear._lib[n + "_TIP"]["pos"] as Vector3)[k], G["tips"][n][k], 0.00001)
	# dressed guns: part placement (the extended mag on the magazine's base plate), the scope's eye point, ADS eye relief
	for name: String in ["gear-rivet", "gear-pip", "gear-buzz", "gear-needle"]:
		var d: Variant = _json(name)
		if d == null:
			ok(name + ".json found", false)
			continue
		var id: String = d["shot"]["id"]
		W.equip(s, id, true)
		gear.bench_dress(id, d["shot"]["types"])
		var m: Dictionary = W.models[id]
		for key: String in d["parts"]:
			var want: Dictionary = d["parts"][key]
			var part: Variant = (m["gearParts"] as Dictionary).get(key)
			ok("%s part %s exists and shows" % [name, key], part != null and (part as Node3D).visible == bool(want["visible"]))
			if part == null:
				continue
			var node: Node3D = part
			ok("%s part %s rides the %s" % [name, key, want["parent"]], node.get_parent().get_parent() == (m["mag"] if want["parent"] == "mag" else m["mesh"]))
			var q := node.transform.basis.get_rotation_quaternion()
			var sc := node.transform.basis.get_scale()
			for k in 3:
				near("part position (m):%s %s" % [name, key], node.position[k], want["pos"][k], 0.00002)
				near("part scale:%s %s" % [name, key], sc[k], want["scale"][k], 0.0001)
			near("part rotation (rad):%s %s" % [name, key], q.angle_to(Quaternion(want["quat"][0], want["quat"][1], want["quat"][2], want["quat"][3])), 0.0, 0.001)
		if d["sight"] != null and (d["shot"]["types"] as Array).has("scope"):
			var sp: Vector3 = W.sight_of(id)
			for k in 3:
				near("scope eye point (m):" + name, sp[k], d["sight"][k], 0.00002)
			var mt: Dictionary = gear.mounts(id)
			near("scope ADS eye relief (m):" + name, float(InkGear.ADS_DIST.get(InkWeapons.WEAPONS[id]["cls"], 0.25)) + (float(mt["sightZ"]) - (mt["scope"] as Vector3).z) * 0.85, d["adsDist"], 0.00002)
		gear.bench_dress(id, [])
