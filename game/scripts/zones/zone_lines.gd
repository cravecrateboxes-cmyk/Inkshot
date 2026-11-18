class_name ZoneLines
extends RefCounted
## Moving lines (theme symbol option `conveyor`; zones.js addLine / buildLines / placeLines / Z.updateLines): belt
## cleats and items sliding along each run, items changing stage where they pass a station, closed test-track loops,
## and a player standing on a line top being carried. The runs themselves (where, how long, which items) are built by
## Inkbolt's addLine at export time; this draws and moves them.
## Inkbolt draws each moving symbol of a zone as one instanced atlas with a child mesh per item kind; here every kind
## is a MultiMesh under the exported line node (same items, same places, one draw per kind).


static func setup(zw: ZoneWorld, z: ZoneArea) -> void:
	var Zd: Dictionary = z.raw
	z.line_meshes = []
	for Md: Dictionary in Zd.get("lineMeshes", []):
		var host := zw._node(Md)
		var names: Array = []
		var parts: Array = []
		var count := int(Md["count"])
		for pi: Variant in Md["names"]:
			var nm: String = zw.piece_names[int(pi)]
			names.append(nm)
			var mmi := MultiMeshInstance3D.new()
			var mm := MultiMesh.new()
			mm.transform_format = MultiMesh.TRANSFORM_3D
			mm.mesh = ZoneKits.mesh(nm)
			mm.instance_count = count
			mm.visible_instance_count = 0
			mmi.multimesh = mm
			mmi.name = nm
			mmi.material_override = ZoneMesher.material({"k": "toon", "fam": ZoneKits.family_of(nm)})
			mmi.custom_aabb = AABB(Vector3(-1e4, -1e4, -1e4), Vector3(2e4, 2e4, 2e4))   # frustumCulled = false
			if host != null:
				host.add_child(mmi)
			parts.append(mmi)
		var xf: Array[Transform3D] = []
		xf.resize(count)
		var kind := PackedInt32Array()
		kind.resize(count)
		z.line_meshes.append({"node": host, "names": names, "parts": parts, "count": count, "xf": xf, "kind": kind})
	z.lines = []
	for Ld: Dictionary in Zd.get("lines", []):
		var l := Ld.duplicate(true)
		for k: String in ["cx", "cz", "yaw", "c", "s", "dir", "half", "len", "y", "t0", "span", "gap"]:
			l[k] = float(Ld.get(k, 0.0))
		for k: String in ["n", "nth", "base", "cn", "cbase", "items", "cleats"]:
			l[k] = int(Ld.get(k, 0 if k != "cleats" else -1))
		z.lines.append(l)
	# cleat meshes: every instance keeps the kind of its line's cleat piece
	for l: Dictionary in z.lines:
		if int(l["cleats"]) >= 0 and l.get("cleat") != null:
			var M: Dictionary = z.line_meshes[int(l["cleats"])]
			var k := (M["names"] as Array).find(String(l["cleat"]))
			for j in int(l["cn"]):
				M["kind"][int(l["cbase"]) + j] = k


## zones.js linePos -> [x, z, yaw]
static func line_pos(l: Dictionary, t: float) -> Array:
	var lx := 0.0
	var lz := 0.0
	var yaw: float = l["yaw"]
	if l.get("loop") != null:
		var P: Array = l["loop"]["pts"]
		var cum: Array = l["loop"]["cum"]
		var i := 0
		while i < P.size() - 1 and float(cum[i + 1]) < t:
			i += 1
		var a: Array = P[i]
		var b: Array = P[(i + 1) % P.size()]
		var f := (t - float(cum[i])) / maxf(1e-6, float(cum[i + 1]) - float(cum[i]))
		lx = float(a[0]) + (float(b[0]) - float(a[0])) * f
		lz = float(a[1]) + (float(b[1]) - float(a[1])) * f
		yaw += atan2(float(b[0]) - float(a[0]), float(b[1]) - float(a[1]))   # models face +Z: turn them along the path
	else:
		lx = float(l["dir"]) * (t - float(l["half"]))
	var c: float = l["c"]
	var s: float = l["s"]
	return [float(l["cx"]) + lx * c + lz * s, float(l["cz"]) - lx * s + lz * c, yaw]


## zones.js placeLines at line time T
static func place(_zw: ZoneWorld, z: ZoneArea, T: float) -> void:
	if z.lines.is_empty():
		return
	for l: Dictionary in z.lines:
		var C: Dictionary = l.get("C", {})
		var run := T * float(C.get("speed", 0.6))
		var M: Dictionary = z.line_meshes[int(l["items"])]
		var stations: Array = l.get("stations", [])
		var kinds: Array = l.get("kinds", [])
		for i in int(l["n"]):
			var t := float(l["t0"]) + fmod(i * float(l["gap"]) + run, float(l["span"]))
			var k: Array = kinds[i]
			var st := 0
			while st < stations.size() and float(stations[st]) < t:
				st += 1
			var p := line_pos(l, t)
			M["xf"][int(l["base"]) + i] = ZoneMesher.yaw_transform(p[0], float(l["y"]), p[1], p[2])
			M["kind"][int(l["base"]) + i] = int(k[mini(st, k.size() - 1)])
		if int(l["cleats"]) >= 0:
			var CM: Dictionary = z.line_meshes[int(l["cleats"])]
			var cy := float(C["cleatY"]) if C.get("cleatY") != null else float(l["y"])
			for j in int(l["cn"]):
				var p2 := line_pos(l, fmod(j * float(l["len"]) / float(l["cn"]) + run, float(l["len"])))
				CM["xf"][int(l["cbase"]) + j] = ZoneMesher.yaw_transform(p2[0], cy, p2[1], p2[2])
	# zones.js splitKinds: each kind's mesh takes the items that show that kind this frame
	for M: Dictionary in z.line_meshes:
		var parts: Array = M["parts"]
		var used := PackedInt32Array()
		used.resize(parts.size())
		used.fill(0)
		var kind: PackedInt32Array = M["kind"]
		var xf: Array = M["xf"]
		for i in int(M["count"]):
			var k := kind[i]
			if k < 0 or k >= parts.size():
				continue
			(parts[k] as MultiMeshInstance3D).multimesh.set_instance_transform(used[k], xf[i])
			used[k] += 1
		for k in parts.size():
			var mmi: MultiMeshInstance3D = parts[k]
			mmi.multimesh.visible_instance_count = used[k]
			mmi.visible = used[k] > 0


## zones.js Z.updateLines, the carry part: a player standing on a line's collision top is carried along it, never
## into a wall, a hood or a crate. player: { x, y, z, on_ground, radius (IB.MOVE.radius), height (IB.MOVE.height) }.
static func carry(zw: ZoneWorld, z: ZoneArea, dt: float, player: Dictionary) -> void:
	if z.lines.is_empty() or dt == 0.0 or not bool(player.get("on_ground", false)):
		return
	var W := zw.world
	var tmp := PackedInt32Array()
	var py := float(player["y"])
	var r := float(player.get("radius", 0.35))
	var ph := float(player.get("height", 1.8))
	for l: Dictionary in z.lines:
		var C: Dictionary = l.get("C", {})
		var K: Variant = C.get("carry")
		if not (K is Dictionary) or l.get("loop") != null or absf(py - float(K["top"])) > 0.05:
			continue
		var dx := float(player["x"]) - float(l["cx"])
		var dz := float(player["z"]) - float(l["cz"])
		var lc: float = l["c"]
		var ls: float = l["s"]
		var lx := dx * lc - dz * ls
		var lz := dx * ls + dz * lc
		if absf(lx) > float(l["half"]) or absf(lz) > float(K.get("width", 0.8)) / 2.0:
			continue
		var v := float(l["dir"]) * float(C.get("speed", 0.6)) * dt
		var nx := float(player["x"]) + v * lc
		var nz := float(player["z"]) - v * ls
		W.query(nx - r, nz - r, nx + r, nz + r, tmp)
		var blocked := false
		for b in tmp:
			if W.by1[b] > py + 0.05 and W.by0[b] < py + ph and nx + r > W.bx0[b] and nx - r < W.bx1[b] and nz + r > W.bz0[b] and nz - r < W.bz1[b]:
				blocked = true
				break
		if blocked:
			return
		player["x"] = nx
		player["z"] = nz
