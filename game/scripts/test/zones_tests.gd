extends Node
## Numeric parity of the map port with Inkbolt (headless): tools/gd.sh run res://scenes/test/zones_tests.tscn
##   -- --plans=greybox,mountains   (default: the three test maps)     --all (every level file in the levels dir)
##   -- --levels-dir=/abs/path/levels/   (a scratch export of every map: node tools/world/export_world.js --all --out <dir>)
##   -- --no-mesh   skip rebuilding the merged meshes (faster)      --no-physics   skip the Godot collider checks
## Two sources of truth, both computed by Inkbolt's own code:
##   1. fixtures from the REAL game running in a browser (scenes/test/zones_fixtures/<plan>.fixture.json, written by
##      tools/world/browser_dump.js): grid size, every collision box, ground masks, zones, gates, trails, hatch, the
##      full nav grids, full flow fields, every merged mesh (counts, bounds, 24 sampled vertices), and the check lists
##   2. the check values in each level file (tools/world/checks.js run on the level the exporter built): digests of
##      the nav grids and flow fields, 50 flow samples, flow directions, floor_at at 200 points, rays, queries ...
## Every check prints PASS / FAIL with counts. Floats must agree within 1e-4 (most agree exactly).

const FIX_DIR := "res://scenes/test/zones_fixtures/"
const EPS := 1e-4

var passed := 0
var failed := 0
var group_pass := 0
var group_fail := 0
var first_fail := ""
var summary: Array[String] = []


func _ready() -> void:
	var plans := PackedStringArray(["greybox", "mountains", "roboticslab"])
	var levels_dir := ZoneWorld.LEVELS_DIR
	var do_mesh := true
	var do_physics := true
	var all := false
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--plans="):
			plans = a.substr(8).split(",")
		elif a.begins_with("--levels-dir="):
			levels_dir = a.substr(13)
			if not levels_dir.ends_with("/"):
				levels_dir += "/"
		elif a == "--no-mesh":
			do_mesh = false
		elif a == "--all":
			all = true
		elif a == "--no-physics":
			do_physics = false
	if all:
		plans = PackedStringArray()
		for f in DirAccess.get_files_at(levels_dir):
			if f.ends_with(".json"):
				plans.append(f.get_basename())
		plans.sort()
	var levels_ok := 0
	for pid in plans:
		var before := failed
		_test_plan(pid, levels_dir, do_mesh)
		if do_physics:
			await _verify_physics(pid, levels_dir)
		if failed == before:
			levels_ok += 1
	print("")
	for s in summary:
		print(s)
	print("ZONES TESTS: %d checks, %d passed, %d failed; %d / %d levels clean" % [passed + failed, passed, failed, levels_ok, plans.size()])
	var min_checks := 400 * plans.size()
	if passed + failed < min_checks:
		print("ZONES TESTS: FAIL (only %d checks ran, expected at least %d: a script error?)" % [passed + failed, min_checks])
		failed += 1
	print("ZONES TESTS RESULT: %s" % ("PASS" if failed == 0 else "FAIL"))
	get_tree().quit(0 if failed == 0 else 1)


func _ok(cond: bool, what: String) -> void:
	if cond:
		passed += 1; group_pass += 1
	else:
		failed += 1; group_fail += 1
		if first_fail == "":
			first_fail = what


func _near(a: float, b: float) -> bool:
	return absf(a - b) <= EPS or (is_nan(a) and is_nan(b))


func _group(pid: String, name: String) -> void:
	var line := "%s  %-34s %s (%d / %d)%s" % ["PASS" if group_fail == 0 else "FAIL", pid + " " + name, "" if group_fail == 0 else "<<<", group_pass, group_pass + group_fail,
		"" if group_fail == 0 else "  first: " + first_fail]
	print(line)
	if group_fail > 0:
		summary.append(line)
	group_pass = 0; group_fail = 0; first_fail = ""


func _test_plan(pid: String, levels_dir: String, do_mesh: bool) -> void:
	var zw := ZoneWorld.new()
	zw.levels_dir = levels_dir
	zw.build_physics = false
	zw.build_can_lids = false
	add_child(zw)
	var t0 := Time.get_ticks_msec()
	var ok := zw.load_level(pid)
	_ok(ok, "load_level")
	_group(pid, "load (%d ms: %s)" % [Time.get_ticks_msec() - t0, JSON.stringify(zw.load_report.get("ms", {}))])
	if not ok:
		zw.queue_free()
		return
	# 2. the level file's own check values (Inkbolt's code in Node)
	_verify_checks(zw, zw.data["checks"], pid, "node")
	# 1. the real game in the browser
	var F: Variant = ZoneData.read_json(FIX_DIR + pid + ".fixture.json")
	if F is Dictionary:
		_verify_fixture(zw, F, pid, do_mesh)
	elif do_mesh:
		_verify_export_meshes(zw, pid)
	_verify_runtime(zw, pid)
	remove_child(zw)
	zw.free()


# ---- check lists (tools/world/checks.js) -------------------------------------------------------------------

func _verify_checks(zw: ZoneWorld, C: Dictionary, pid: String, src: String) -> void:
	var W := zw.world
	var zc_list: Array = C["zones"]
	_ok(zc_list.size() == zw.zones.size(), "zone count")
	for zi in mini(zc_list.size(), zw.zones.size()):
		var zc: Dictionary = zc_list[zi]
		var N := zw.zones[zi].nav
		var NC := N.nx * N.nz
		_ok(N.nx == int(zc["nx"]) and N.nz == int(zc["nz"]), "z%d nav grid size %d x %d, expected %d x %d" % [zi, N.nx, N.nz, int(zc["nx"]), int(zc["nz"])])
		_ok(N.layers == int(zc["layers"]), "z%d nav layers %d, expected %d" % [zi, N.layers, int(zc["layers"])])
		if N.layers != int(zc["layers"]) or N.nx != int(zc["nx"]):
			continue
		var open: Array = zc["open"]
		for L in open.size():
			var n := 0
			for c in NC:
				if N.blocked[L * NC + c] == 0:
					n += 1
			_ok(n == int(open[L]), "z%d layer %d walkable cells %d, expected %d" % [zi, L, n, int(open[L])])
		if zc.has("blocked"):
			_ok(ZoneData.sha(N.blocked) == String(zc["blocked"]), "z%d nav blocked digest" % zi)
		if zc.has("blockedData"):
			_ok(N.blocked == ZoneData.u8(zc["blockedData"]), "z%d nav blocked cells (every cell)" % zi)
		if zc.has("h"):
			_ok(ZoneData.sha(N.h.to_byte_array()) == String(zc["h"]), "z%d nav heights digest" % zi)
		if zc.has("hData"):
			_ok(N.h == ZoneData.f32(zc["hData"]), "z%d nav heights (every node)" % zi)
		var flows: Array = zc["flow"]
		for fi in flows.size():
			var f: Dictionary = flows[fi]
			var t: Array = f["t"]
			N.flow_field(float(t[0]), float(t[1]), float(t[2]))
			var reach := 0
			var mx := 0
			for d in N.dist:
				if d < 32767:
					reach += 1
					mx = maxi(mx, d)
			_ok(reach == int(f["reach"]), "z%d flow %d reachable nodes %d, expected %d" % [zi, fi, reach, int(f["reach"])])
			_ok(mx == int(f["max"]), "z%d flow %d longest distance %d, expected %d" % [zi, fi, mx, int(f["max"])])
			if f.has("dist"):
				_ok(ZoneData.sha(ZoneData.as_i16_bytes(N.dist)) == String(f["dist"]), "z%d flow %d distance digest" % [zi, fi])
			if f.has("distData"):
				_ok(N.dist == ZoneData.i16(f["distData"]), "z%d flow %d distances (every node)" % [zi, fi])
			var sm: Array = f["samples"]
			for k in range(0, sm.size(), 2):
				_ok(N.dist[int(sm[k])] == int(sm[k + 1]), "z%d flow %d node %d distance %d, expected %d" % [zi, fi, int(sm[k]), N.dist[int(sm[k])], int(sm[k + 1])])
			var dr: Array = f["dirs"]
			for k in range(0, dr.size(), 6):
				var got := N.flow_dir(float(dr[k]), float(dr[k + 1]), float(dr[k + 2]))
				var want := int(dr[k + 3]) == 1
				_ok(got == want and (not got or (_near(N.dir_x, float(dr[k + 4])) and _near(N.dir_z, float(dr[k + 5])))), "z%d flow %d dir at (%.2f, %.2f)" % [zi, fi, float(dr[k]), float(dr[k + 1])])
			if N.layers > 0 and fi == 0:   # the BFS over precomputed step links equals zones.js's loop
				var fast := N.dist.duplicate()
				N.flow_field_reference(float(t[0]), float(t[1]), float(t[2]))
				_ok(fast == N.dist, "z%d layered flow: step-link BFS equals the reference loop" % zi)
		var nn: Array = zc["navNode"]
		var io: Array = zc["isOpen"]
		for k in range(0, nn.size(), 4):
			_ok(N.nav_node(float(nn[k]), float(nn[k + 1]), float(nn[k + 2])) == int(nn[k + 3]), "z%d navNode" % zi)
			_ok(N.is_open(float(nn[k]), float(nn[k + 1])) == (int(io[k / 4]) == 1), "z%d isOpen" % zi)
	_group(pid, "nav + flow fields [" + src + "]")
	var fl: Array = C["floor"]
	for k in range(0, fl.size(), 4):
		_ok(_near(W.floor_at(float(fl[k]), float(fl[k + 1]), float(fl[k + 2])), float(fl[k + 3])), "floorAt(%.3f, %.3f, %.1f) = %.4f, expected %.4f" % [float(fl[k]), float(fl[k + 1]), float(fl[k + 2]),
			W.floor_at(float(fl[k]), float(fl[k + 1]), float(fl[k + 2])), float(fl[k + 3])])
	_group(pid, "floorAt x %d [%s]" % [fl.size() / 4, src])
	var gr: Array = C["ground"]
	for k in range(0, gr.size(), 6):
		_ok(_near(W.ground_at(float(gr[k]), float(gr[k + 1])), float(gr[k + 2])), "groundAt")
		var n3 := W.ground_normal(float(gr[k]), float(gr[k + 1]))
		_ok(_near(n3[0], float(gr[k + 3])) and _near(n3[1], float(gr[k + 4])) and _near(n3[2], float(gr[k + 5])), "groundNormal")
	var tmp := PackedInt32Array()
	var qr: Array = C["query"]
	for k in range(0, qr.size(), 7):
		W.query(float(qr[k]), float(qr[k + 1]), float(qr[k + 2]), float(qr[k + 3]), tmp)
		var sum := 0
		for id in tmp:
			sum += id
		_ok(tmp.size() == int(qr[k + 4]) and sum == int(qr[k + 5]) and (tmp[0] if tmp.size() > 0 else -1) == int(qr[k + 6]), "query boxes")
	var za: Array = C["zoneAt"]
	for k in range(0, za.size(), 3):
		_ok(zw.zone_at(float(za[k]), float(za[k + 1])) == int(za[k + 2]), "zoneAt")
	_group(pid, "groundAt, query, zoneAt [" + src + "]")
	var ry: Array = C["rays"]
	for k in range(0, ry.size(), 14):
		var hit := W.ray(float(ry[k]), float(ry[k + 1]), float(ry[k + 2]), float(ry[k + 3]), float(ry[k + 4]), float(ry[k + 5]), float(ry[k + 6]), "gate" if int(ry[k + 7]) == 1 else "")
		var want_t := float(ry[k + 8])
		var want_box := int(ry[k + 9])
		if want_box == -2:
			_ok(not hit, "ray %d: hit at %.4f, expected a miss" % [k / 14, W.hit_t])
		else:
			_ok(hit and _near(W.hit_t, want_t) and W.hit_box == want_box and _near(W.hit_nx, float(ry[k + 10])) and _near(W.hit_ny, float(ry[k + 11])) and _near(W.hit_nz, float(ry[k + 12])),
				"ray %d: t %.4f box %d, expected t %.4f box %d" % [k / 14, W.hit_t if hit else -1.0, W.hit_box if hit else -9, want_t, want_box])
		if int(ry[k + 13]) >= 0:
			var mt := float(ry[k + 6]) * 0.5
			var by := maxf(0.2, float(ry[k + 1]) + float(ry[k + 4]) * mt)
			_ok(W.los(float(ry[k]), float(ry[k + 1]), float(ry[k + 2]), float(ry[k]) + float(ry[k + 3]) * mt, by, float(ry[k + 2]) + float(ry[k + 5]) * mt) == (int(ry[k + 13]) == 1), "los %d" % (k / 14))
	_group(pid, "rays + sight lines x %d [%s]" % [ry.size() / 14, src])


# ---- the browser fixture --------------------------------------------------------------------------------------

func _verify_fixture(zw: ZoneWorld, F: Dictionary, pid: String, do_mesh: bool) -> void:
	var W := zw.world
	var B: Dictionary = F["boxes"]
	var n := int(B["n"])
	_ok(W.count == n, "box count %d, expected %d" % [W.count, n])
	var f := ZoneData.f64(B["f"])
	var kind := ZoneData.u8(B["kind"])
	var kinds: Array = B["kinds"]
	var zone := ZoneData.i16(B["zone"])
	var flags := ZoneData.u8(B["flags"])
	var walk_n := 0
	for i in mini(n, W.count):
		_ok(W.bx0[i] == f[i * 6] and W.by0[i] == f[i * 6 + 1] and W.bz0[i] == f[i * 6 + 2] and W.bx1[i] == f[i * 6 + 3] and W.by1[i] == f[i * 6 + 4] and W.bz1[i] == f[i * 6 + 5]
			and W.kinds[W.kind[i]] == String(kinds[kind[i]]) and W.zone[i] == zone[i]
			and W.on[i] == (flags[i] & 1) and W.walk[i] == ((flags[i] >> 1) & 1) and W.no_ray[i] == ((flags[i] >> 2) & 1), "box %d" % i)
		walk_n += W.walk[i]
	_ok(W.walk_n == int(F["walkN"]), "walkable box counter %d, expected %d" % [W.walk_n, int(F["walkN"])])
	_group(pid, "collision boxes x %d (%d walkable) [browser]" % [n, walk_n])
	var Ft: Array = F["terrains"]
	_ok(Ft.size() == W.terrains.size(), "terrain count")
	for i in mini(Ft.size(), W.terrains.size()):
		_ok(W.terrains[i]["hf"] == ZoneData.f32(Ft[i]["hf"]) and float(W.terrains[i]["ox"]) == float(Ft[i]["ox"]) and int(W.terrains[i]["w"]) == int(Ft[i]["w"]), "terrain %d" % i)
	var Fv: Array = F["voids"]
	_ok(Fv.size() == W.voids.size(), "void mask count")
	for i in mini(Fv.size(), W.voids.size()):
		_ok((W.voids[i]["d"] as PackedFloat32Array).to_byte_array() == ZoneData.raw(Fv[i]["d"]) and bool(W.voids[i]["floor"]) == bool(Fv[i]["floor"]), "void mask %d" % i)
	var Fz: Array = F["zones"]
	_ok(Fz.size() == zw.zones.size(), "zone count")
	for i in mini(Fz.size(), zw.zones.size()):
		var a: Dictionary = Fz[i]
		var z := zw.zones[i]
		_ok(z.ox == float(a["ox"]) and z.oz == float(a["oz"]) and z.w == int(a["w"]) and z.h == int(a["h"]) and z.map == String(a["map"]), "zone %d rectangle" % i)
		_ok(z.entry.x == float(a["entry"]["x"]) and z.entry.y == float(a["entry"]["z"]), "zone %d entry" % i)
		var sp: Array = a["spawns"]
		_ok(sp.size() == z.spawns.size(), "zone %d spawn count" % i)
		for k in mini(sp.size(), z.spawns.size()):
			_ok(float(z.spawns[k]["x"]) == float(sp[k]["x"]) and float(z.spawns[k]["y"]) == float(sp[k]["y"]) and float(z.spawns[k]["z"]) == float(sp[k]["z"]), "zone %d spawn %d" % [i, k])
		var pk: Array = a["pickups"]
		_ok(pk.size() == z.pickups.size(), "zone %d pickup count" % i)
		for k in mini(pk.size(), z.pickups.size()):
			_ok(String(z.pickups[k]["kind"]) == String(pk[k]["kind"]) and float(z.pickups[k]["x"]) == float(pk[k]["x"]) and float(z.pickups[k]["y"]) == float(pk[k]["y"]) and float(z.pickups[k]["z"]) == float(pk[k]["z"]), "zone %d pickup %d" % [i, k])
		var mo: Array = a["mounts"]
		_ok(mo.size() == z.mounts.size(), "zone %d mount count" % i)
		for k in mini(mo.size(), z.mounts.size()):
			_ok(_near(float(z.mounts[k]["x"]), float(mo[k]["x"])) and _near(float(z.mounts[k]["y"]), float(mo[k]["y"])) and _near(float(z.mounts[k]["z"]), float(mo[k]["z"])) and String(z.mounts[k]["kind"]) == String(mo[k]["kind"]), "zone %d mount %d" % [i, k])
		_ok(z.doors.size() == int(a["doors"]) and z.elevators.size() == int(a["elevators"]) and z.lines.size() == int(a["lines"]) and z.wall_mods.size() == int(a["wallMods"]), "zone %d doors / lifts / lines / wall modules" % i)
		for gk: String in ["exitGate", "entryGate"]:
			var g: Dictionary = z.exit_gate if gk == "exitGate" else z.entry_gate
			if a[gk] == null:
				_ok(g.is_empty(), "zone %d has no %s" % [i, gk])
			else:
				var e: Dictionary = a[gk]
				_ok(not g.is_empty() and float(g["x"]) == float(e["x"]) and float(g["z"]) == float(e["z"]) and float(g["w"]) == float(e["w"]) and _near(float(g["h"]), float(e["h"])) and _near(float(g["sy"]), float(e["sy"]))
					and int(g["box"]) == int(e["box"]) and float(g["open"]) == float(e["open"]) and float(g["target"]) == float(e["target"]) and String(g["kind"]) == String(e["kind"]), "zone %d %s" % [i, gk])
	var Ftr: Array = F["trails"]
	_ok(Ftr.size() == zw.trails.size(), "trail count")
	for i in mini(Ftr.size(), zw.trails.size()):
		_ok(float(zw.trails[i]["x"]) == float(Ftr[i]["x"]) and float(zw.trails[i]["z0"]) == float(Ftr[i]["z0"]) and float(zw.trails[i]["z1"]) == float(Ftr[i]["z1"]) and int(zw.trails[i]["count"]) == int(Ftr[i]["count"])
			and int(zw.trails[i]["verts_per"]) == int(Ftr[i]["vertsPer"]), "trail %d" % i)
	_ok(float(zw.hatch["x"]) == float(F["hatch"]["x"]) and float(zw.hatch["z"]) == float(F["hatch"]["z"]) and float(zw.hatch["r"]) == float(F["hatch"]["r"]) and float(zw.hatch["z0"]) == float(F["hatch"]["z0"]), "hatch")
	_group(pid, "zones, gates, spawns, trail, exit [browser]")
	_verify_checks(zw, F["checks"], pid, "browser")
	if do_mesh:
		_verify_meshes(zw, F["nodes"], pid, "browser")


## every merged mesh rebuilt from kit pieces: vertex / triangle counts, bounds and 24 sampled vertices
func _verify_meshes(zw: ZoneWorld, fn: Array, pid: String, src: String) -> void:
	var list: Array = zw.data["nodes"]
	_ok(fn.size() == list.size(), "scene node count %d, expected %d" % [list.size(), fn.size()])
	var meshes := 0
	var verts := 0
	var worst := 0.0
	var mean_off := 0.0
	for i in mini(fn.size(), list.size()):
		var a: Dictionary = fn[i]
		var nd: Dictionary = list[i]
		_ok(String(a["t"]) == String(nd["t"]), "node %d type" % i)
		if String(a["t"]) == "G" or nd.get("geo") == null:
			continue
		var geo: Dictionary = nd["geo"]
		var gk: String = geo["k"]
		var V := PackedVector3Array()
		var tris := 0
		if gk == "pieces":
			var R := ZoneMesher.merge(geo, zw.piece_names, false, true)
			V = R["v"]; tris = int(R["tris"])
		elif gk == "piece":
			var P := ZoneKits.piece(zw.piece_names[int(geo["piece"])])
			if P.is_empty():
				_ok(false, "node %d piece %s missing" % [i, zw.piece_names[int(geo["piece"])]])
				continue
			V = P["v"]; tris = (P["idx"] as PackedInt32Array).size() / 3
		elif gk == "raw":
			V = ZoneData.vec3s(geo["attr"]["position"]["d"])
			tris = ZoneData.i32(geo["index"]).size() / 3
		else:
			continue
		meshes += 1
		verts += V.size()
		_ok(V.size() == int(a["v"]), "node %d (%s) vertices %d, expected %d" % [i, gk, V.size(), int(a["v"])])
		_ok(tris == int(a["tr"]), "node %d (%s) triangles %d, expected %d" % [i, gk, tris, int(a["tr"])])
		if V.size() != int(a["v"]):
			continue
		# Godot's importer reorders the vertices inside a piece, so vertices are compared as a set: every sampled
		# Inkbolt vertex must exist in the mesh, and the sums over all vertices must agree
		var s: Array = a.get("s", [])
		if not s.is_empty():
			var cells := {}
			for v in V:
				cells[Vector3i(roundi(v.x * 1000.0), roundi(v.y * 1000.0), roundi(v.z * 1000.0))] = v
			for k in range(0, s.size(), 4):
				var want := Vector3(float(s[k + 1]), float(s[k + 2]), float(s[k + 3]))
				var c0 := Vector3i(roundi(want.x * 1000.0), roundi(want.y * 1000.0), roundi(want.z * 1000.0))
				var d := 1e9
				for dx in range(-1, 2):
					for dy in range(-1, 2):
						for dz in range(-1, 2):
							var cv: Variant = cells.get(c0 + Vector3i(dx, dy, dz))
							if cv != null:
								d = minf(d, ((cv as Vector3) - want).abs()[((cv as Vector3) - want).abs().max_axis_index()])
				if d < 1e8:
					worst = maxf(worst, d)
				_ok(d <= EPS, "node %d (%s): no vertex at (%.3f, %.3f, %.3f), nearest %.6f m away" % [i, gk, want.x, want.y, want.z, d])
		var lo := Vector3(INF, INF, INF)
		var hi := -lo
		var sx := 0.0
		var sy := 0.0
		var sz := 0.0
		var sq := 0.0
		for v in V:
			lo = lo.min(v); hi = hi.max(v)
			sx += v.x; sy += v.y; sz += v.z
			sq += v.x * v.x + v.y * v.y + v.z * v.z
		if gk != "piece" and a.has("min"):
			_ok((lo - ZoneData.v3(a["min"])).length() <= 3e-4 and (hi - ZoneData.v3(a["max"])).length() <= 3e-4, "node %d (%s) bounds" % [i, gk])
		if a.has("sum") and V.size() > 0:
			var su: Array = a["sum"]
			var nv := float(V.size())
			var off := maxf(absf(sx - float(su[0])), maxf(absf(sy - float(su[1])), absf(sz - float(su[2])))) / nv
			mean_off = maxf(mean_off, off)
			_ok(off <= 1e-4, "node %d (%s): vertex sum off by %.7f m per vertex" % [i, gk, off])
			_ok(absf(sq - float(su[3])) / nv <= 2e-2, "node %d (%s): sum of squares off by %.5f per vertex" % [i, gk, absf(sq - float(su[3])) / nv])
		# placement of stand-alone meshes (gate shutters, lift cabs, door leaves)
		var node: Node3D = zw.nodes[i]
		if node != null and a.has("pos"):
			_ok((node.position - ZoneData.v3(a["pos"])).length() <= EPS and (node.scale - ZoneData.v3(a["scl"], Vector3.ONE)).length() <= EPS and node.visible == (int(a["vis"]) == 1), "node %d placement" % i)
	_group(pid, "meshes x %d, %d vertices, worst sample %.6f m, worst mean %.7f m [%s]" % [meshes, verts, worst, mean_off, src])


## without a browser fixture: the merged meshes against the exporter's own numbers (counts, bounds, samples)
func _verify_export_meshes(zw: ZoneWorld, pid: String) -> void:
	var fn: Array = []
	for nd: Dictionary in zw.data["nodes"]:
		var a := {"t": nd["t"]}
		if nd.get("geo") != null and String(nd["geo"]["k"]) in ["pieces", "raw"]:
			var g: Dictionary = nd["geo"]
			a["v"] = g["v"]; a["tr"] = g["t"]; a["min"] = g["min"]; a["max"] = g["max"]; a["s"] = g.get("samples", [])
			if g.has("sum"):
				a["sum"] = g["sum"]
		elif nd.get("geo") != null and String(nd["geo"]["k"]) == "piece":
			var P := ZoneKits.piece(zw.piece_names[int(nd["geo"]["piece"])])
			a["v"] = (P["v"] as PackedVector3Array).size() if not P.is_empty() else -1
			a["tr"] = (P["idx"] as PackedInt32Array).size() / 3 if not P.is_empty() else -1
			a["s"] = []
		fn.append(a)
	if ZoneKits.missing.is_empty():
		_verify_meshes(zw, fn, pid, "node")
	else:
		print("SKIP  %s meshes: kit not in the project (%s)" % [pid, ", ".join(ZoneKits.missing.keys().slice(0, 3))])


# ---- the parts that run during play -------------------------------------------------------------------------

func _verify_runtime(zw: ZoneWorld, pid: String) -> void:
	var W := zw.world
	# gates: zones.js setGate / applyGate / game.js gate animation
	var z0 := zw.zones[0]
	var g := z0.exit_gate
	var bx: int = g["box"]
	_ok(W.on[bx] == 1 and float(g["open"]) == 0.0, "exit gate shut after the build")
	var nav_before := z0.nav.blocked.duplicate()
	zw.set_gate(g, true)
	_ok(float(g["target"]) == 1.0 and _near(float(g["speed"]), 1.0 / 1.2), "setGate(open): target and speed")
	var steps := 0
	while float(g["open"]) < 1.0 and steps < 200:
		zw.update_gates(1.0 / 60.0)
		steps += 1
		if float(g["open"]) < 0.7:
			_ok(W.on[bx] == 1, "gate box solid while under 70 % open")
	_ok(steps == 72 or steps == 73, "gate opens in 1.2 s (%d steps of 1/60)" % steps)
	_ok(W.on[bx] == 0 and not (g["shutter"] as Node3D).visible, "open gate: box off, shutter hidden")
	_ok(_near((g["shutter"] as Node3D).position.y, float(g["h"])) and _near((g["shutter"] as Node3D).scale.y, 0.02 * float(g["sy"])), "open gate: shutter rolled up")
	var slams := [0]
	var cb := func(_g: Dictionary) -> void: slams[0] += 1
	zw.gate_slammed.connect(cb)
	zw.set_gate(g, false)
	steps = 0
	while float(g["open"]) > 0.0 and steps < 200:
		zw.update_gates(1.0 / 60.0)
		steps += 1
	_ok(steps == 36 or steps == 37, "gate shuts in 0.6 s (%d steps)" % steps)
	_ok(W.on[bx] == 1 and slams[0] == 1 and _near((g["shutter"] as Node3D).scale.y, float(g["sy"])), "shut gate: box on, one slam, shutter full height")
	zw.gate_slammed.disconnect(cb)
	z0.nav.renav()
	_ok(z0.nav.blocked == nav_before, "renav leaves the grid as built")
	# level start state, clear a zone, trail arrows
	zw.reset_level_state()
	var okv := true
	for i in zw.zones.size():
		var z := zw.zones[i]
		okv = okv and W.on[int(z.exit_gate["box"])] == 1
		if not z.entry_gate.is_empty():
			okv = okv and (W.on[int(z.entry_gate["box"])] == (0 if i > 0 else 1))
		okv = okv and z.group.visible == (i <= 1 or bool(zw.theme_flags.get("showAllZones", false)))
	_ok(okv, "level start: exits shut, later entries open, zones 0 and 1 drawn")
	zw.clear_zone(0)
	var tr: Dictionary = zw.trails[0]
	zw.update_trails(0.0)
	_ok(int(tr["lit"]) == 1, "clearing a zone lights the first arrow")
	for k in 60:
		zw.update_trails(1.0 / 60.0)
	_ok(int(tr["lit"]) == mini(int(tr["count"]), floori(float(tr["lit_t"]) / 0.12) + 1), "one more arrow every 0.12 s (%d lit)" % int(tr["lit"]))
	_ok(int(tr["count"]) == floori((float(tr["z0"]) - float(tr["z1"])) / 2.0), "trail arrow count")
	_ok(zw.player_start() == Vector3(z0.entry.x, 0, z0.entry.y) and zw.zone_at(z0.entry.x, z0.entry.y) == 0, "player start in zone 0")
	var ex := zw.exit_progress(float(zw.hatch["x"]), float(zw.hatch["z"]))
	_ok(bool(ex["reached"]) and bool(ex["on_path"]), "standing on the hatch ends the level")
	# doors: break one, the nav grid opens, reset shuts it again
	for z in zw.zones:
		if z.doors.is_empty():
			continue
		var rec: Dictionary = z.doors[0]
		var open0 := 0
		for c in z.nav.blocked:
			open0 += 1 - c
		var b0: int = rec["boxes"][0]
		_ok(W.on[b0] == 1 and W.door[b0] == 0, "door box solid, tagged")
		_ok(ZoneDoors.hit(zw, b0, float(rec["hp0"]) * 0.4, float(rec["x"]), 1.0, float(rec["z"]), 0, 0, 1), "a hit on a door box counts")
		_ok(int(rec["state"]) == 1 and not rec["broken"], "40 % damage: first damage stage")
		ZoneDoors.blast(zw, float(rec["x"]), float(rec["y"]), float(rec["z"]), 4.0, float(rec["hp0"]))
		_ok(bool(rec["broken"]) and W.on[b0] == 0, "a blast at the door bursts it")
		var open1 := 0
		for c in z.nav.blocked:
			open1 += 1 - c
		_ok(open1 >= open0, "nav grid rebuilt after the burst (%d -> %d open nodes)" % [open0, open1])
		ZoneDoors.reset(zw)
		_ok(not rec["broken"] and W.on[b0] == 1 and z.nav.blocked == ZoneData.u8(zw.data["checks"]["zones"][z.idx].get("blockedData", "")) or not zw.data["checks"]["zones"][z.idx].has("blockedData"), "reset: door whole again")
		break
	# lifts: one full trip keeps the cab boxes with the cab
	if not zw.elevators.is_empty():
		var L: Dictionary = zw.elevators[0]
		var fl: int = L["moving"][0]["b"]
		var y_start := W.by1[fl]
		var rode := [0.0]
		var rider := {"x": float(L["x"]), "z": float(L["z"]), "y": y_start, "ride": func(dy: float) -> void: rode[0] += dy}
		var t := 0.0
		while t < float(L["wait"]) + float(L["door_t"]) * 2.0 + float(L["top"]) / float(L["speed"]) + 1.0:
			rider["y"] = y_start + rode[0]
			zw.update_lifts(1.0 / 60.0, [rider])
			t += 1.0 / 60.0
		_ok(_near(float(L["h"]), float(L["top"])) and _near(W.by1[fl], y_start + float(L["top"])) and _near(rode[0], float(L["top"])), "lift: cab floor and rider rose by %.2f m" % float(L["top"]))
	# moving lines: items stay on their run
	for z in zw.zones:
		if z.lines.is_empty():
			continue
		ZoneLines.place(zw, z, 3.7)
		var l: Dictionary = z.lines[0]
		var M: Dictionary = z.line_meshes[int(l["items"])]
		var shown := 0
		for p: MultiMeshInstance3D in M["parts"]:
			shown += p.multimesh.visible_instance_count
		_ok(shown == int(M["count"]), "moving line: every item drawn once (%d)" % shown)
		break
	# the per-frame path, portal culling and the look hook run without touching what is drawn when undone
	zw.reset_level_state()
	var player := {"x": z0.entry.x, "y": 0.0, "z": z0.entry.y, "on_ground": true, "radius": 0.35, "height": 1.8}
	for k in 30:
		zw.update(1.0 / 60.0, player)
	_ok(is_finite(float(player["x"])) and is_finite(float(player["z"])), "update(): player position stays finite")
	var vis_before := _visible_set(zw)
	for zi in zw.zones.size():
		zw.set_visible_zone(zi)
		var zz := zw.zones[zi]
		zw.portal_cull(Vector3(zz.entry.x, 1.55, zz.entry.y))
		zw.portal_cull(Vector3(zz.ox + zz.w * 0.5, 1.55, zz.oz + zz.h * 0.5))
	zw.portal_restore()
	zw.set_visible_zone(0)
	_ok(_visible_set(zw) == vis_before, "portal culling restores every mesh")
	var L := zw.begin_look()
	_ok(L.has("floor") and L.has("fog"), "begin_look() resolves the theme's look")
	# cost of one flow field (ai.js recomputes the active zone's every 0.25 s)
	var zl := zw.zones[0]
	var us := Time.get_ticks_usec()
	for k in 5:
		zl.nav.flow_field(zl.entry.x, zl.entry.y, 0.0)
	_group(pid, "gates, level flow, doors, lifts, lines; flow field %.1f ms (%d nodes)" % [(Time.get_ticks_usec() - us) / 5000.0, zl.nav.dist.size()])


# ---- Godot colliders (ZonePhysics) against Inkbolt's own ray code --------------------------------------------

func _verify_physics(pid: String, levels_dir: String) -> void:
	var zw := ZoneWorld.new()
	zw.levels_dir = levels_dir
	zw.build_nav = false
	zw.build_can_lids = false
	add_child(zw)
	if not zw.load_level(pid):
		zw.queue_free()
		return
	var ms: int = zw.load_report["ms"]["physics"]
	await get_tree().physics_frame
	await get_tree().physics_frame
	var W := zw.world
	var space := zw.get_world_3d().direct_space_state
	var ry: Array = zw.data["checks"]["rays"]
	var worst := 0.0
	var used := 0
	for k in range(0, ry.size(), 14):
		if int(ry[k + 7]) == 1:
			continue   # the "skip gates" rays have no physics twin
		var o := Vector3(float(ry[k]), float(ry[k + 1]), float(ry[k + 2]))
		var d := Vector3(float(ry[k + 3]), float(ry[k + 4]), float(ry[k + 5]))
		var max_t := float(ry[k + 6])
		var hit := W.ray(o.x, o.y, o.z, d.x, d.y, d.z, max_t)
		if hit and W.hit_box < 0 and not W.terrains.is_empty():
			continue   # terrain: Inkbolt marches a bilinear height field, the collider is its triangle mesh
		# not comparable: a ray that skims the terrain (bilinear field against triangles), and a ray that dips under
		# y = 0 beside a void (Inkbolt's ground is a height function without sides; the collider is slabs)
		var reach := W.hit_t if hit else max_t
		var skim := false
		var tt := 0.0
		while tt <= reach and not skim:
			var py := o.y + d.y * tt
			if (not W.terrains.is_empty() and py - W.ground_at(o.x + d.x * tt, o.z + d.z * tt) < 0.2) or (W.has_voids and py < 0.05):
				skim = true
			tt += 0.25
		if skim:
			continue
		var q := PhysicsRayQueryParameters3D.create(o, o + d * max_t, ZonePhysics.LAYER_RAY)
		q.hit_from_inside = false
		var r := space.intersect_ray(q)
		used += 1
		if not hit:
			_ok(r.is_empty() or (r["position"] as Vector3).distance_to(o) > max_t - 0.05, "physics ray %d hits at %.3f where Inkbolt's misses" % [k / 14, (r["position"] as Vector3).distance_to(o) if not r.is_empty() else -1.0])
		else:
			var pt := 1e9 if r.is_empty() else (r["position"] as Vector3).distance_to(o)
			worst = maxf(worst, absf(pt - W.hit_t)) if pt < 1e8 else worst
			_ok(absf(pt - W.hit_t) <= 0.02, "physics ray %d: %.4f m, Inkbolt's ray %.4f m" % [k / 14, pt, W.hit_t])
	# movement-only bounds: on the move layer, not on the ray layer
	var z0 := zw.zones[0]
	var from := Vector3(z0.ox + z0.w * 0.5, 200.0, z0.oz + z0.h * 0.5)
	var to := Vector3(z0.ox - 5.0, 200.0, z0.oz + z0.h * 0.5)
	var q1 := PhysicsRayQueryParameters3D.create(from, to, ZonePhysics.LAYER_MOVE)
	var q2 := PhysicsRayQueryParameters3D.create(from, to, ZonePhysics.LAYER_RAY)
	_ok(not space.intersect_ray(q1).is_empty(), "zone bounds stop movement high above the walls (layer 1)")
	_ok(space.intersect_ray(q2).is_empty(), "zone bounds let rays through (not on layer 2)")
	_ok(not W.ray(from.x, from.y, from.z, -1.0, 0.0, 0.0, z0.w * 0.5 + 5.0), "Inkbolt's ray passes the bounds too")
	# a gate's collider follows its box
	var g := z0.exit_gate
	var gp := Vector3(float(g["x"]), 1.0, float(g["z"]) + 2.0)
	var qg := PhysicsRayQueryParameters3D.create(gp, gp + Vector3(0, 0, -4.0), ZonePhysics.LAYER_RAY)
	_ok(not space.intersect_ray(qg).is_empty(), "shut gate: collider solid")
	zw.set_gate(g, true, true)
	await get_tree().physics_frame
	await get_tree().physics_frame
	_ok(space.intersect_ray(qg).is_empty() or (space.intersect_ray(qg)["position"] as Vector3).distance_to(gp) > 2.5, "open gate: collider off")
	_group(pid, "colliders: %d bodies, %d boxes, built in %d ms, %d rays, worst %.4f m" % [zw.physics.body_count, W.count, ms, used, worst])
	remove_child(zw)
	zw.free()
	await get_tree().physics_frame


func _visible_set(zw: ZoneWorld) -> Array:
	var out := []
	for z in zw.zones:
		for c in z.group.get_children():
			if c is Node3D and (c as Node3D).visible:
				out.append(c.get_path())
	return out
