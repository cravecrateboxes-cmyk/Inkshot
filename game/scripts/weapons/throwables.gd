class_name InkThrowables
extends Node3D
## Port of Inkbolt Source/src/game/throwables.js (IB.Throwables): the player's frag cans (G). A thrown can flies on a
## ballistic arc, bounces off the ground, walls, cover and robots (losing energy each bounce), rolls to a stop, and
## goes off when its fuse runs out: a blast through InkProjectiles.explode. The fuse ring blinks faster as it runs
## down and shows the blast reach.
##   throw(x, y, z, vx, vy, vz, def, mul)    def: WEAPONS.frag
##   update(dt)                              fixed step (1/60 s in Inkbolt)
##   sync(t)                                 render side: meshes, rings
##   clear(), live()

const CAP := 6
const R := 0.07
const G := 16.0

var list: Array = []
var projectiles: InkProjectiles
var rand: Callable = func() -> float: return randf()
var on_explode: Callable = Callable()   # tests: (x, y, z, R, D, Dr) instead of projectiles.explode


func _init() -> void:
	var src: MeshInstance3D = null
	var glb: Node = load("res://assets/models/fps-weapons.glb").instantiate()
	src = glb.get_node_or_null("HELD_Frag")
	# the can in the world: the weapons palette with the actor surface model (throwables.js T.init)
	var mat: Material = InkLook.actor_material("weapons", {"uni": "world"}) if src != null else null
	var ring_mat := ShaderMaterial.new()
	ring_mat.shader = load("res://shaders/weapons/ring.gdshader")
	ring_mat.set_shader_parameter("u_color", InkLook.rgb(InkLook.PAL["red"]))
	ring_mat.set_shader_parameter("u_display_out", InkLook.display_buffer)
	ring_mat.render_priority = 2
	var ring_mesh := _ring_geo(0.92, 1.0, 40)
	for i in CAP:
		var m := MeshInstance3D.new()
		if src != null:
			m.mesh = src.mesh
			m.material_override = mat
		m.visible = false
		m.scale = Vector3.ONE * 1.7
		add_child(m)
		var ring := MeshInstance3D.new()
		ring.mesh = ring_mesh
		ring.material_override = ring_mat
		ring.rotation.x = -PI / 2.0
		ring.visible = false
		ring.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(ring)
		list.append({"on": false, "mesh": m, "ring": ring, "x": 0.0, "y": 0.0, "z": 0.0, "vx": 0.0, "vy": 0.0, "vz": 0.0, "t": 0.0, "fuse": 2.2, "rx": 0.0, "rz": 0.0, "spin": 0.0, "def": {}, "mul": 1.0, "rest": false, "bounces": 0})
	glb.free()


# THREE.RingGeometry(inner, outer, segments) in the XY plane
static func _ring_geo(r0: float, r1: float, seg: int) -> ArrayMesh:
	var v := PackedVector3Array()
	for i in seg:
		var a0 := float(i) / seg * TAU
		var a1 := float(i + 1) / seg * TAU
		var p00 := Vector3(cos(a0) * r0, sin(a0) * r0, 0); var p01 := Vector3(cos(a0) * r1, sin(a0) * r1, 0)
		var p10 := Vector3(cos(a1) * r0, sin(a1) * r0, 0); var p11 := Vector3(cos(a1) * r1, sin(a1) * r1, 0)
		v.append_array([p00, p01, p11, p00, p11, p10])
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = v
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	return m


func clear() -> void:
	for g: Dictionary in list:
		g["on"] = false
		(g["mesh"] as Node3D).visible = false
		(g["ring"] as Node3D).visible = false


func live() -> int:
	var n := 0
	for g: Dictionary in list:
		if g["on"]:
			n += 1
	return n


func throw(x: float, y: float, z: float, vx: float, vy: float, vz: float, def: Dictionary, mul: float = 1.0) -> Dictionary:
	var g: Dictionary = {}
	var found := false
	for i in CAP:
		if not list[i]["on"]:
			g = list[i]
			found = true
			break
	if not found:
		g = list[0]
		for i in range(1, CAP):
			if float(list[i]["t"]) > float(g["t"]):
				g = list[i]
	g["on"] = true; g["t"] = 0.0; g["x"] = x; g["y"] = y; g["z"] = z; g["vx"] = vx; g["vy"] = vy; g["vz"] = vz; g["def"] = def
	g["fuse"] = InkWeapons.nz(def.get("fuse"), 2.2)
	g["mul"] = mul if mul != 0.0 else 1.0
	g["rest"] = false; g["bounces"] = 0; g["spin"] = 9.0 + float(rand.call()) * 5.0; g["rx"] = 0.0; g["rz"] = 0.0
	(g["mesh"] as Node3D).visible = true
	return g


func _bounce(g: Dictionary, nx: float, ny: float, nz: float) -> void:
	var e: float = InkWeapons.nz((g["def"] as Dictionary).get("restitution"), 0.35)
	var vn: float = float(g["vx"]) * nx + float(g["vy"]) * ny + float(g["vz"]) * nz
	if vn >= 0.0:
		return
	g["vx"] = float(g["vx"]) - (1.0 + e) * vn * nx
	g["vy"] = float(g["vy"]) - (1.0 + e) * vn * ny
	g["vz"] = float(g["vz"]) - (1.0 + e) * vn * nz
	var f := 0.72   # scrape: tangential speed lost per bounce
	g["vx"] = float(g["vx"]) * f
	g["vz"] = float(g["vz"]) * f
	if ny < 0.5:
		g["vy"] = float(g["vy"]) * f
	g["spin"] = float(g["spin"]) * 0.6
	if absf(vn) > 1.5:
		g["bounces"] = int(g["bounces"]) + 1
		Sfx.at("step", Vector2(g["x"], g["z"]), minf(1.0, absf(vn) / 6.0), 1.8)


func update(dt: float) -> void:
	for i in CAP:
		var g: Dictionary = list[i]
		if not g["on"]:
			continue
		g["t"] = float(g["t"]) + dt
		if float(g["t"]) >= float(g["fuse"]):
			_detonate(g)
			continue
		if g["rest"]:
			continue
		g["vy"] = float(g["vy"]) - G * dt
		g["x"] = float(g["x"]) + float(g["vx"]) * dt
		g["y"] = float(g["y"]) + float(g["vy"]) * dt
		g["z"] = float(g["z"]) + float(g["vz"]) * dt
		# ground
		if float(g["y"]) < R:
			g["y"] = R
			_bounce(g, 0, 1, 0)
		# boxes (walls, cover, gates, decks): push out along the shallowest axis and bounce off that face
		for b in WeaponsEnv.query(float(g["x"]) - R, float(g["z"]) - R, float(g["x"]) + R, float(g["z"]) + R):
			var x0: float = WeaponsEnv.bf(b, "x0", 0.0); var x1: float = WeaponsEnv.bf(b, "x1", 0.0)
			var y0: float = WeaponsEnv.bf(b, "y0", 0.0); var y1: float = WeaponsEnv.bf(b, "y1", 0.0)
			var z0: float = WeaponsEnv.bf(b, "z0", 0.0); var z1: float = WeaponsEnv.bf(b, "z1", 0.0)
			var gx: float = g["x"]; var gy: float = g["y"]; var gz: float = g["z"]
			if gx + R <= x0 or gx - R >= x1 or gz + R <= z0 or gz - R >= z1 or gy + R <= y0 or gy - R >= y1:
				continue
			var px0 := gx + R - x0; var px1 := x1 - (gx - R); var pz0 := gz + R - z0; var pz1 := z1 - (gz - R); var py0 := gy + R - y0; var py1 := y1 - (gy - R)
			var m := minf(minf(minf(px0, px1), minf(pz0, pz1)), minf(py0, py1))
			if m == py1:
				g["y"] = y1 + R; _bounce(g, 0, 1, 0)
			elif m == py0:
				g["y"] = y0 - R; _bounce(g, 0, -1, 0)
			elif m == px0:
				g["x"] = x0 - R; _bounce(g, -1, 0, 0)
			elif m == px1:
				g["x"] = x1 + R; _bounce(g, 1, 0, 0)
			elif m == pz0:
				g["z"] = z0 - R; _bounce(g, 0, 0, -1)
			else:
				g["z"] = z1 + R; _bounce(g, 0, 0, 1)
		# robots: a can thrown at a robot clonks off it
		for r in WeaponsEnv.robots():
			if not WeaponsEnv.fightable(r) or WeaponsEnv.rogue(r):
				continue
			var v := WeaponsEnv.vis(r)
			var rp := WeaponsEnv.pos(r)
			var dx: float = float(g["x"]) - rp.x; var dz: float = float(g["z"]) - rp.z
			var d := sqrt(dx * dx + dz * dz)
			var rad: float = v["radius"]
			if d > rad + R or float(g["y"]) < rp.y + float(v["y0"]) - R or float(g["y"]) > rp.y + float(v["y1"]) + R:
				continue
			if d == 0.0:
				d = 1.0
			g["x"] = rp.x + dx / d * (rad + R)
			g["z"] = rp.z + dz / d * (rad + R)
			_bounce(g, dx / d, 0, dz / d)
		# settled on a surface: stop simulating (it waits for its fuse)
		var hv := sqrt(float(g["vx"]) * float(g["vx"]) + float(g["vz"]) * float(g["vz"]))
		if float(g["y"]) <= R + 0.01 and absf(float(g["vy"])) < 0.6 and hv < 0.25:
			g["rest"] = true; g["vx"] = 0.0; g["vz"] = 0.0; g["vy"] = 0.0
		if sqrt(float(g["vx"]) * float(g["vx"]) + float(g["vz"]) * float(g["vz"])) < 0.25 and absf(float(g["vy"])) < 0.6:
			g["vx"] = float(g["vx"]) * 0.9
			g["vz"] = float(g["vz"]) * 0.9
		g["rx"] = float(g["rx"]) + float(g["spin"]) * dt
		g["rz"] = float(g["rz"]) + float(g["spin"]) * 0.6 * dt


func _detonate(g: Dictionary) -> void:
	g["on"] = false
	(g["mesh"] as Node3D).visible = false
	(g["ring"] as Node3D).visible = false
	var d: Dictionary = g["def"]
	var Rb: float = InkWeapons.nz(d.get("radius"), 5.0)
	# the player takes at most selfCap (35) from their own can; robots the full splash (scaled with robot health)
	var D: float = InkWeapons.nz(d.get("selfCap"), 35.0)
	var Dr: float = InkWeapons.nz(d.get("splash"), InkWeapons.nz(d.get("damage"), 0.0)) * float(g["mul"]) * WeaponsEnv.skill_mul("boom_mul")
	var y := maxf(0.3, float(g["y"]))
	if on_explode.is_valid():
		on_explode.call(g["x"], y, g["z"], Rb, D, Dr)
	elif projectiles != null:
		projectiles.explode(g["x"], y, g["z"], Rb, D, Dr, {"type": "frag", "x": g["x"], "z": g["z"], "player": true})
	WeaponsEnv.hear(g["x"], g["z"], 30.0)


func sync(t: float) -> void:
	for i in CAP:
		var g: Dictionary = list[i]
		if not g["on"]:
			continue
		var mesh: Node3D = g["mesh"]
		var ring: Node3D = g["ring"]
		mesh.position = Vector3(g["x"], g["y"], g["z"])
		# three.js Euler XYZ
		mesh.basis = (Basis.from_euler(Vector3(PI / 2.0, g["rx"], 0.0), EULER_ORDER_XYZ) if g["rest"] else Basis.from_euler(Vector3(g["rx"], 0.0, g["rz"]), EULER_ORDER_XYZ)) * Basis.from_scale(Vector3.ONE * 1.7)
		# the blast reach shows on the floor in the last second, blinking faster as the fuse runs down
		var left: float = float(g["fuse"]) - float(g["t"])
		var show := left < 1.2
		ring.visible = show and sin(t * (40.0 if left < 0.5 else 22.0)) > -0.2
		if show:
			var rr: float = InkWeapons.nz((g["def"] as Dictionary).get("radius"), 5.0)
			ring.position = Vector3(g["x"], maxf(0.02, float(g["y"]) - R + 0.02), g["z"])
			ring.scale = Vector3.ONE * rr
		if float(rand.call()) < 0.25:
			WeaponsEnv.fx("puff", [g["x"], float(g["y"]) + 0.08, g["z"], 1, InkLook.PAL["paper"], 0.04, 0.12, 0.4])
