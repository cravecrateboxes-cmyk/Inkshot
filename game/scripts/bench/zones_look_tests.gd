extends Node
## Map look tests (headless): ZoneLook against check values from the real Inkbolt game in a browser
## (scenes/bench/zones_look_fixture.json, made by tools/world/look_dump.js + look_fixture.js) and against the look
## files Inkbolt's own code produced (data/inkbolt/world/look, tools/world/export_look.js).
##   tools/gd.sh run res://scenes/bench/zones_look_tests.tscn
## Per test map: every shared look uniform, fog, ink widths, floor class, sky colours, sun shadow set-up and matrix at
## the spawn point, light volume (shape, lamp light cells bit for bit, sky visibility), CPU samples, decal and clutter
## counts, clutter geometry, surface class of every kit piece (impacts by material).
## Pixels are compared by the bench (zones_bench.tscn), not here.

const FIXTURE := "res://scenes/bench/zones_look_fixture.json"
const MIN_CHECKS := 900

var passed := 0
var failed := 0


func ok(cond: bool, what: String) -> void:
	if cond:
		passed += 1
	else:
		failed += 1
		print("FAIL  ", what)


func near(a: float, b: float, what: String, tol := 1e-6) -> void:
	ok(absf(a - b) <= tol * maxf(1.0, absf(b)), "%s: %s, expected %s" % [what, a, b])


static func snake(k: String) -> String:
	var out := ""
	for i in k.length():
		var ch := k[i]
		if ch != ch.to_lower():
			out += "_" + ch.to_lower()
		else:
			out += ch
	return out


static func comps(v: Variant) -> Array:
	if v is Vector2:
		return [v.x, v.y]
	if v is Vector3:
		return [v.x, v.y, v.z]
	if v is Vector4:
		return [v.x, v.y, v.z, v.w]
	if v is Array:
		return v
	return [float(v)]


func _ready() -> void:
	var F: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(FIXTURE))
	InkLook.auto_update = false
	var zw := ZoneWorld.new()
	zw.build_physics = false
	add_child(zw)
	for plan: String in F.keys():
		var X: Dictionary = F[plan]
		var p0 := passed
		var f0 := failed
		ok(zw.load_level(plan), plan + " loads")
		var pl: Array = X["shadows"]["player"]
		zw.begin_look(null, Vector3(pl[0], pl[1], pl[2]))
		var L := zw.look
		# --- shared uniforms (look.js Look.U) ---
		for k: String in (X["U"] as Dictionary).keys():
			if k == "uTime":
				continue
			var name := snake(k)
			if not InkLook.U.has(name):
				ok(false, "%s: InkLook.U has no %s" % [plan, name])
				continue
			var want := comps(X["U"][k])
			var got := comps(InkLook.U[name])
			ok(want.size() == got.size(), "%s %s size" % [plan, name])
			for i in mini(want.size(), got.size()):
				near(float(got[i]), float(want[i]), "%s %s[%d]" % [plan, name, i])
		# --- fog, ink, floor class ---
		ok(InkLook.rgb(InkLook.fog["color"]).is_equal_approx(InkLook.rgb(X["fog"]["color"])), plan + " fog colour")
		near(float(InkLook.fog["near"]), float(X["fog"]["near"]), plan + " fog near (haze length)")
		near(float(InkLook.fog["far"]), float(X["fog"]["far"]), plan + " fog far")
		ok(InkLook.rgb(L.clear_color()).is_equal_approx(InkLook.rgb(X["fog"]["clear"])), plan + " clear colour")
		near(L.camera_far(), float(X["fog"]["camFar"]), plan + " camera far")
		var ow: Dictionary = InkLook.outline["world"]
		ok(InkLook.rgb(ow["ink"]).is_equal_approx(InkLook.rgb(X["ink"]["ink"])), plan + " ink colour")
		near(float(ow["base"]), float(X["ink"]["base"]), plan + " ink base")
		near(float(ow["px"]), float(X["ink"]["px"]), plan + " ink px")
		var gm := ZoneMesher.material({"k": "ground"}) as ShaderMaterial
		var sf: Vector4 = gm.get_shader_parameter("u_surf_flat")
		for i in 4:
			near(sf[i], float(X["floor"][i]), "%s floor surface[%d]" % [plan, i])
		ok(gm.shader.resource_path.ends_with("zone_world.gdshader"), plan + " floors use the shadowed world shader")
		# --- sky ---
		ok((L.sky != null) == bool(X["sky"]["visible"]), plan + " sky dome present")
		if L.sky != null:
			var sm := L.sky.material_override as ShaderMaterial
			ok((sm.get_shader_parameter("top") as Vector3).is_equal_approx(InkLook.rgb(X["sky"]["top"])), plan + " sky top")
			ok((sm.get_shader_parameter("horizon") as Vector3).is_equal_approx(InkLook.rgb(X["sky"]["horizon"])), plan + " sky horizon")
			near(float(sm.get_shader_parameter("u_clouds")), float(X["sky"]["clouds"]), plan + " sky clouds")
			near(float(sm.get_shader_parameter("u_disc")), float(X["sky"]["disc"]), plan + " sky sun disc")
		# --- sun shadows (shadows.js) ---
		var S: Dictionary = X["shadows"]
		ok(L.shadows.on == bool(S["on"]), plan + " shadows on")
		if L.shadows.on:
			near(L.shadows.span, float(S["span"]), plan + " shadow span")
			ok(L.shadows.map_size == int(S["mapSize"]), plan + " shadow map size")
			near(ZoneShadows.BIAS, float(S["bias"]), plan + " shadow bias")
			near(ZoneShadows.NORMAL_BIAS, float(S["normalBias"]), plan + " shadow normal bias")
			# stored as 32-bit floats here (and uploaded as such by three.js): equal to float precision
			for i in 3:
				ok(absf(L.shadows.target[i] - float(S["target"][i])) <= 1e-6, "%s shadow target[%d]: %s, expected %s" % [plan, i, L.shadows.target[i], S["target"][i]])
			var M := L.shadows.matrix
			for c in 4:
				for r in 4:
					var want_m := float(S["matrix"][c * 4 + r])
					ok(absf(M[c][r] - want_m) <= 1.2e-7 * maxf(absf(want_m), 1e-3), "%s shadow matrix[%d][%d]: %s, expected %s" % [plan, c, r, M[c][r], want_m])
			print("      ", plan, " shadow casters: ", L.shadows._twins.size(), " (Inkbolt: ", int(S["casters"]), ")")
			ok(L.shadows._twins.size() == int(S["casters"]), "%s shadow caster count %d, Inkbolt %d" % [plan, L.shadows._twins.size(), int(S["casters"])])
		# --- light volume (lightgrid.js) ---
		var G: Dictionary = X["grid"]
		ok(not L.grid.is_empty(), plan + " light volume loaded")
		if not L.grid.is_empty():
			ok(int(L.grid["W"]) == int(G["W"]) and int(L.grid["H"]) == int(G["H"]) and int(L.grid["n"]) == int(G["n"]), plan + " light volume shape")
			near(float(L.grid["ox"]), float(G["ox"]), plan + " light volume origin x")
			near(float(L.grid["oz"]), float(G["oz"]), plan + " light volume origin z")
			var data: PackedFloat32Array = L.grid["data"]
			var rgb := PackedFloat32Array()
			rgb.resize(data.size() / 4 * 3)
			for i in data.size() / 4:
				rgb[i * 3] = data[i * 4]; rgb[i * 3 + 1] = data[i * 4 + 1]; rgb[i * 3 + 2] = data[i * 4 + 2]
			ok(ZoneData.sha(rgb.to_byte_array()) == String(G["lightSha"]), plan + " lamp light of every cell equals the browser's (SHA-256 of the float cells)")
			# the atlas bytes are what lightgrid.js encodes from the float cells
			var bytes := (L.grid["tex"] as ImageTexture).get_image().get_data()
			var enc_bad := 0
			var sky_ref := ZoneData.u8(G["sky"])
			var sky_diff := 0
			var sky_max := 0
			for i in data.size() / 4:
				for ch in 3:
					if bytes[i * 4 + ch] != roundi(sqrt(minf(1.0, data[i * 4 + ch] / 4.0)) * 255.0):
						enc_bad += 1
				if bytes[i * 4 + 3] != roundi(clampf(data[i * 4 + 3], 0.0, 1.0) * 255.0):
					enc_bad += 1
				var dv := absi(int(bytes[i * 4 + 3]) - int(sky_ref[i]))
				if dv > 0:
					sky_diff += 1
					sky_max = maxi(sky_max, dv)
			ok(enc_bad == 0, "%s atlas bytes = encode(float cells): %d off" % [plan, enc_bad])
			print("      ", plan, " sky visibility cells differing from the browser's: ", sky_diff, " of ", sky_ref.size(), ", largest ", sky_max, " / 255")
			ok(sky_diff <= sky_ref.size() * 0.015 and sky_max <= 48, "%s sky visibility: %d cells differ, largest %d / 255" % [plan, sky_diff, sky_max])
			# CPU sample at cell centres = the cell (lightgrid.js sampleAt)
			var W: int = L.grid["W"]
			var H: int = L.grid["H"]
			for k in 40:
				var i := (k * 7919) % W
				var j := (k * 104729) % H
				var s := (k * 31) % int(L.grid["n"])
				var smp := L.sample_at(float(L.grid["ox"]) + i + 0.5, float(L.grid["y0"]) + s * ZoneLook.SLICE_DY, float(L.grid["oz"]) + j + 0.5)
				var c := (s * W * H + j * W + i) * 4
				ok(is_equal_approx(float(smp["local"][0]), data[c]) and is_equal_approx(float(smp["local"][2]), data[c + 2]) and is_equal_approx(float(smp["sky"]), data[c + 3]), "%s sample_at cell %d,%d,%d" % [plan, i, j, s])
			ok(L.lights.size() == int(X["lights"]), "%s emitters %d, Inkbolt %d" % [plan, L.lights.size(), int(X["lights"])])
		# --- dressing (dress.js) ---
		var zl: Array = L.data.get("zones", [])
		for i in (X["dress"] as Array).size():
			var want: Dictionary = X["dress"][i]
			var Zd: Dictionary = zl[i] if i < zl.size() else {}
			var dn := int(Zd["decals"]["t"]) / 2 if Zd.get("decals") is Dictionary else 0
			var cn := int(Zd["clutter"]["n"]) if Zd.get("clutter") is Dictionary else 0
			ok(dn == int(want["decals"]), "%s zone %d decals %d, Inkbolt %d" % [plan, i, dn, int(want["decals"])])
			ok(cn == int(want["clutter"]), "%s zone %d clutter %d, Inkbolt %d" % [plan, i, cn, int(want["clutter"])])
			var dm := zw.zones[i].group.get_node_or_null("Decals%d" % i) as MeshInstance3D
			ok((dm != null) == (dn > 0), "%s zone %d decal mesh" % [plan, i])
			if dm != null:
				ok(dm.mesh.surface_get_array_len(0) == int(Zd["decals"]["v"]), "%s zone %d decal vertices" % [plan, i])
				ok((dm.material_override as ShaderMaterial).shader.resource_path.ends_with("zone_decal.gdshader"), "%s zone %d decal shader" % [plan, i])
			var cm := zw.zones[i].group.get_node_or_null("Clutter%d" % i) as MeshInstance3D
			ok((cm != null) == (cn > 0), "%s zone %d clutter mesh" % [plan, i])
			if cm != null:
				var V: PackedVector3Array = cm.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
				ok(V.size() == int(Zd["clutter"]["v"]), "%s zone %d clutter vertices %d, Inkbolt %d" % [plan, i, V.size(), int(Zd["clutter"]["v"])])
				var sx := 0.0; var sy := 0.0; var sz := 0.0; var sq := 0.0
				for v in V:
					sx += v.x; sy += v.y; sz += v.z; sq += v.length_squared()
				var sum: Array = Zd["clutter"]["sum"]
				ok(absf(sx - float(sum[0])) < 0.05 and absf(sy - float(sum[1])) < 0.05 and absf(sz - float(sum[2])) < 0.05 and absf(sq - float(sum[3])) < maxf(1.0, absf(float(sum[3])) * 1e-5),
					"%s zone %d clutter geometry sums (%.3f %.3f %.3f %.1f), Inkbolt %s" % [plan, i, sx, sy, sz, sq, sum])
		ok(String(L.report["dust"]) == (String(X["extras"]["kind"]) if X["extras"]["kind"] != null else ""), plan + " dust kind")
		ok(int(L.report["cones"]) == int(X["extras"]["cones"]), plan + " lamp cone lamps")
		# --- impacts by material (surface.js pieceClass / hitClass) ---
		var pc: Dictionary = L.data.get("pieceClass", {})
		var n_pc := 0
		for nm: String in pc.keys():
			if ZoneKits.has_piece(nm):
				n_pc += 1
				ok(ZoneLook.piece_class(nm) == int(pc[nm]), "%s piece class of %s: %d, Inkbolt %d" % [plan, nm, ZoneLook.piece_class(nm), int(pc[nm])])
		ok(n_pc > 50, "%s piece classes checked: %d" % [plan, n_pc])
		ok(L.hit_class(-1) == int(L.look["floor"]["cls"]), plan + " ground hit class")
		var wall := zw.world.kinds.find("wall")
		for id in zw.world.count:
			if zw.world.kind[id] == wall and zw.world.piece[id] < 0:
				ok(L.hit_class(id) == int(L.data.get("wallClass", -9)), "%s wall hit class %d, Inkbolt %s" % [plan, L.hit_class(id), L.data.get("wallClass")])
				break
		print("%s  %s  (%d / %d)" % ["PASS" if failed == f0 else "FAIL", plan, passed - p0, passed - p0 + failed - f0])
	print("")
	print("ZONES LOOK TESTS: %d checks, %d passed, %d failed" % [passed + failed, passed, failed])
	if passed + failed < MIN_CHECKS:
		print("ZONES LOOK TESTS RESULT: FAIL (only %d checks ran, %d expected: a script error stopped the run)" % [passed + failed, MIN_CHECKS])
	else:
		print("ZONES LOOK TESTS RESULT: ", "PASS" if failed == 0 else "FAIL")
	get_tree().quit(0 if failed == 0 and passed >= MIN_CHECKS else 1)
