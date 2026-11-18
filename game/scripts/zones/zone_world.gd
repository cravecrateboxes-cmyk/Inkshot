class_name ZoneWorld
extends Node3D
## An Inkbolt level in Godot: the same zones, pieces, collision and navigation as Inkbolt builds them.
##
## HOW A LEVEL GETS HERE. Inkbolt builds a level at load time in JavaScript (src/game/zones.js driven by each theme's
## own code in src/data/themes/*.js, plus rooftops.js and doors.js). tools/world/export_world.js runs that very code
## in Node and writes what it built to data/inkbolt/world/levels/<plan>.json: every collision box, the ground masks,
## which kit piece stands where (position, turn, repaint), the code-built floor geometry, gates, trails, the hatch,
## spawns, pickups, mounts, doors, lifts and moving lines. load_level() rebuilds the scene from that file. Everything
## that RUNS during play is ported here 1:1 and computed live: the box world (ZoneBoxWorld: queries, rays, floor_at),
## nav grids and flow fields (ZoneNav), gates, trail arrows, zone visibility, portal culling, lifts, moving lines,
## breakable doors (ZoneDoors), clouds.
##
## QUICK USE
##   var zw := ZoneWorld.new(); add_child(zw)
##   zw.load_level("mountains")                 # a plan id (data/inkbolt/world/plans.json) or a campaign level number
##   var start := zw.player_start()             # Vector3 feet position, yaw 0 (looks north, -Z)
##   zw.reset_level_state()                     # gates shut / open as at a level start, trail arrows dull, zone 0 shown
##   zw.update(delta, player_dict)              # every frame: gates, trail arrows, clouds, moving lines
##   zw.world.ray(...) / zw.world.los(...) / zw.floor_at(x, z, y) / zw.zone_at(x, z)
##   var nav := zw.zones[i].nav; nav.flow_field(px, pz, py); if nav.flow_dir(x, z, y): dir = Vector2(nav.dir_x, nav.dir_z)
##   zw.clear_zone(i)                           # the zone's robots are gone: exit gate opens, arrows light up
##
## THE LOOK (ZoneLook, zone_look.gd): begin_look() dresses the level as Inkbolt's tactical look does at level start
## (sky dome, haze, surface detail, light volume, decals and clutter, sun shadow map, dust, lamp cones) and
## update_look() runs its per-frame part. Map materials are made in one place: ZoneMesher.material().

signal level_loaded(plan_id: String)
signal level_unloaded
## a gate's shutter moved (every step while it opens / shuts): gate = zones[i].entry_gate / exit_gate
signal gate_moved(gate: Dictionary)
## a shutter hit the floor (Inkbolt: Boom.gateSlam: dust, chips, CLANG!)
signal gate_slammed(gate: Dictionary)
signal trail_lit(trail_index: int, arrows: int)
## Z.setVisible ran: the zone the player is in changed, or a zone was cleared
signal zones_shown(current: int)
## a zone's nav grid was rebuilt (a door broke, a plank landed): flow fields are due
signal nav_changed(zone_index: int)
## breakable doors (ZoneDoors): a door took a new damage stage (1, 2) or burst (3)
signal door_damaged(door: Dictionary, stage: int)
signal door_broken(door: Dictionary, from_x: float, from_z: float)
signal door_sparks(door: Dictionary, pos: Vector3, dir: Vector3, count: int)
## a lift reached a stop (Inkbolt plays 'pickup' there)
signal lift_arrived(lift: Dictionary)

const LEVELS_DIR := "res://data/inkbolt/world/levels/"
const TRAIL_LEN := 12.0
const EYE := 1.55

## where level files are read from (tests point this at a scratch export of every map)
var levels_dir := LEVELS_DIR
## build Godot colliders (ZonePhysics) on load
var build_physics := true
## build the nav grids on load (needed for robots; a pure viewer can skip it)
var build_nav := true
## draw the hinged spawn-can lids (ai.js setupCans) so the cans look as in the game until the AI port takes them over
var build_can_lids := true

var plan_id := ""
var theme_id := ""
var data := {}                         # the level file
var plan := {}                         # the level plan (plans.json): name, level, zones (waves), start, weapons, next
var theme := {}                        # the theme definition, data only (themes.json): env, floor, wall, gate, trail, symbols ...
var theme_flags := {}                  # per-level theme facts: showAllZones, portal, portalOver, gateTop, wallHeight, gateHeight, below
var piece_names: Array = []
var world: ZoneBoxWorld
var zones: Array[ZoneArea] = []
var trails: Array[Dictionary] = []     # { group, arrows, count, verts_per, lit, lit_t, x, z0, z1 }: trails[i] leaves zone i; the last one is the exit path
var hatch := {}                        # { group, x, z, r, z0 }
var elevators: Array[Dictionary] = []
var glows: Array[Dictionary] = []      # theme.glow meshes { mesh, piece, group, zone, def } for a theme's blink / pulse code
var clouds: Array[Dictionary] = []
var below_group: Node3D                # theme.below.levels: everything outside, lifted per zone (update_below)
var root: Node3D                       # the level's scene tree (Inkbolt: level.root)
var physics: ZonePhysics
var nodes: Array = []                  # exported node id -> Node (null where a node was skipped)
var current_zone := 0
var line_t := 0.0
var look: ZoneLook                     # the map look once begin_look() ran (sky, light volume, shadows, dressing)
var load_report := {}                  # { ms: {...}, verts, tris, meshes, missing: [...] } of the last load_level()

var _portal_hidden: Array = []
var _below_at := -1
var _dynamic := {}


# ------------------------------------------------------------------------------------------------ loading

## Build a level. id: a plan id ("mountains", "greybox", "roboticslab" ...) or a campaign level number (1 = the first
## map of plans.json "campaign"). Returns false when the level file is missing or broken (see load_report.error).
func load_level(id: Variant) -> bool:
	unload()
	var pid := ZoneData.plan_of_level(int(id)) if (id is int or id is float) else String(id)
	var t0 := Time.get_ticks_msec()
	load_report = {"ms": {}, "verts": 0, "tris": 0, "meshes": 0, "missing": [], "error": ""}
	var v: Variant = ZoneData.read_json(levels_dir + pid + ".json")
	if not (v is Dictionary) or int((v as Dictionary).get("format", 0)) != 1:
		load_report["error"] = "level file missing or not format 1: " + levels_dir + pid + ".json (node tools/world/export_world.js --plans " + pid + ")"
		push_error("ZoneWorld: " + load_report["error"])
		return false
	data = v
	plan_id = pid
	theme_id = data["themeId"]
	plan = ZoneData.plan(pid)
	theme = ZoneData.theme(theme_id)
	theme_flags = data.get("theme", {})
	piece_names = data["pieces"]
	for fam: String in data["families"]:
		ZoneKits.load_family(fam)
	load_report["ms"]["json+kits"] = Time.get_ticks_msec() - t0
	var t1 := Time.get_ticks_msec()
	_build_boxes()
	load_report["ms"]["boxes"] = Time.get_ticks_msec() - t1
	t1 = Time.get_ticks_msec()
	_build_nodes()
	load_report["ms"]["meshes"] = Time.get_ticks_msec() - t1
	_build_records()
	t1 = Time.get_ticks_msec()
	if build_nav:
		for z in zones:
			z.nav.build()
	load_report["ms"]["nav"] = Time.get_ticks_msec() - t1
	t1 = Time.get_ticks_msec()
	if build_physics:
		physics = ZonePhysics.new()
		physics.name = "Colliders"
		add_child(physics)
		physics.build(world, _dynamic)
	load_report["ms"]["physics"] = Time.get_ticks_msec() - t1
	if build_can_lids:
		_build_can_lids()
	for k: String in ZoneKits.missing:
		load_report["missing"].append(k + ": " + String(ZoneKits.missing[k]))
	load_report["ms"]["total"] = Time.get_ticks_msec() - t0
	# The level now stands exactly as zones.js buildLevel leaves it (exit gates shut, every box as built); game.js
	# resetLevelState then sets the level-start state: call reset_level_state() for that.
	for L in elevators:
		ZoneLifts.door_state(self, L)
	for z in zones:
		ZoneLines.place(self, z, 0.0)
	update_clouds(0.0)
	level_loaded.emit(plan_id)
	return true


func unload() -> void:
	if look != null:
		look.end()
	if root != null:
		root.queue_free()
		remove_child(root)
		root = null
	if physics != null:
		physics.queue_free()
		remove_child(physics)
		physics = null
	if not data.is_empty():
		level_unloaded.emit()
	data = {}; plan = {}; theme = {}; zones = []; trails = []; hatch = {}; elevators = []; glows = []; clouds = []
	nodes = []; world = null; below_group = null; _portal_hidden = []; _below_at = -1; _dynamic = {}; current_zone = 0; line_t = 0.0
	plan_id = ""; theme_id = ""


func _build_boxes() -> void:
	var B: Dictionary = data["boxes"]
	var n := int(B["n"])
	var f := ZoneData.f64(B["f"])
	var kind := ZoneData.u8(B["kind"])
	var kinds: Array = B["kinds"]
	var zone := ZoneData.i16(B["zone"])
	var flags := ZoneData.u8(B["flags"])
	var piece := ZoneData.i32(B["piece"])
	var W := ZoneBoxWorld.new()
	for k: String in kinds:
		W.kind_index(k)
	for i in n:
		var id := W.add(f[i * 6], f[i * 6 + 1], f[i * 6 + 2], f[i * 6 + 3], f[i * 6 + 4], f[i * 6 + 5], kinds[kind[i]], zone[i])
		var fl := flags[i]
		W.on[id] = fl & 1
		W.walk[id] = (fl >> 1) & 1
		W.no_ray[id] = (fl >> 2) & 1
		W.piece[id] = piece[i]
	W.walk_n = int(data.get("walkN", 0))
	W.sunk_floor = bool(data.get("sunkFloor", false))
	W.terrain_top = float(data.get("terrainTop", 0.0))
	for T: Dictionary in data.get("terrains", []):
		W.terrains.append({"ox": float(T["ox"]), "oz": float(T["oz"]), "w": int(T["w"]), "h": int(T["h"]), "hf": ZoneData.f32(T["hf"])})
	for V: Dictionary in data.get("voids", []):
		W.add_void(float(V["ox"]), float(V["oz"]), int(V["w"]), int(V["h"]), ZoneData.f32(V["d"]), bool(V["floor"]))
	var ex: Dictionary = B.get("extra", {})
	for k: String in ex:
		W.extra[int(k)] = ex[k]
	world = W


## the level's scene tree, node for node as three.js held it (level.root): zone groups, trail groups, the hatch
## room, the backdrop, clouds. HOOK (surfaces / light): every MeshInstance3D made here takes its material from
## ZoneMesher.material(desc) and carries meta "zone_mat" (the description) and "zone_geo" (pieces | piece | raw).
func _build_nodes() -> void:
	var list: Array = data["nodes"]
	nodes = []
	nodes.resize(list.size())
	for nd: Dictionary in list:
		var id := int(nd["id"])
		var parent := int(nd["p"])
		var t: String = nd["t"]
		var geo: Dictionary = nd["geo"] if nd.get("geo") != null else {}
		var gk: String = geo.get("k", "")
		var node: Node3D = null
		if t == "G":
			node = Node3D.new()
		elif t == "I":
			var mm := MultiMeshInstance3D.new()
			if gk == "piece":   # clouds: instances of one piece
				var m := MultiMesh.new()
				m.transform_format = MultiMesh.TRANSFORM_3D
				m.mesh = ZoneKits.mesh(piece_names[int(geo["piece"])])
				m.instance_count = int(nd.get("count", 0))
				mm.multimesh = m
				mm.material_override = ZoneMesher.material(nd["mat"])
				mm.custom_aabb = AABB(Vector3(-1e4, -1e4, -1e4), Vector3(2e4, 2e4, 2e4))   # frustumCulled = false
			node = mm   # moving lines ("inst") are filled by ZoneLines from the zone's line records
		else:
			var mi := MeshInstance3D.new()
			var mesh: ArrayMesh = null
			if gk == "pieces":
				var R := ZoneMesher.merge(geo, piece_names, bool(geo.get("arrows", false)))
				mesh = R["mesh"]
				load_report["verts"] += int(R["verts"]); load_report["tris"] += int(R["tris"])
				mi.set_meta("zone_verts", R["verts"])
			elif gk == "piece":
				mesh = ZoneKits.mesh(piece_names[int(geo["piece"])])
			elif gk == "raw":
				mesh = ZoneMesher.raw_mesh(geo)
			mi.mesh = mesh
			if mesh != null:
				mi.material_override = ZoneMesher.material(nd["mat"])
				load_report["meshes"] += 1
			mi.set_meta("zone_mat", nd["mat"])
			mi.set_meta("zone_geo", gk)
			var ud: Dictionary = nd.get("ud", {})
			for k: String in ud:
				mi.set_meta(k, ud[k])
			node = mi
		node.name = "%s%d" % [String(nd.get("role", String(nd.get("name", "n")))), int(nd.get("ri", id))]
		if nd.has("pos"):
			node.position = ZoneData.v3(nd["pos"])
		if nd.has("quat"):
			var q: Array = nd["quat"]
			node.quaternion = Quaternion(float(q[0]), float(q[1]), float(q[2]), float(q[3]))
		if nd.has("scl"):
			node.scale = ZoneData.v3(nd["scl"], Vector3.ONE)
		if int(nd.get("vis", 1)) == 0:
			node.visible = false
		if nd.has("ro") and node is GeometryInstance3D:
			(node as GeometryInstance3D).sorting_offset = float(nd["ro"])   # three.js renderOrder 2: drawn after the rest
		nodes[id] = node
		if parent < 0:
			root = node
			root.name = "Level"
			add_child(root)
		else:
			(nodes[parent] as Node).add_child(node)
		if String(nd.get("role", "")) == "below":
			below_group = node


func _node(ref: Variant) -> Node3D:
	if ref is Dictionary and (ref as Dictionary).has("node"):
		return nodes[int(ref["node"])]
	return null


static func _box(ref: Variant) -> int:
	if ref is Dictionary and (ref as Dictionary).has("box"):
		return int(ref["box"])
	return -1


func _gate(g: Variant) -> Dictionary:
	if not (g is Dictionary):
		return {}
	var G: Dictionary = g
	var out := {"group": _node(G["group"]), "shutter": _node(G["shutter"]), "box": _box(G["box"]), "open": float(G["open"]), "target": float(G["target"]),
		"x": float(G["x"]), "z": float(G["z"]), "w": float(G["w"]), "kind": String(G["kind"]), "speed": float(G["speed"]), "h": float(G["h"]), "sy": float(G["sy"]), "was": -1.0}
	_dynamic[out["box"]] = true
	return out


func _build_records() -> void:
	zones = []
	for Zd: Dictionary in data["zones"]:
		var z := ZoneArea.new()
		z.raw = Zd
		z.idx = int(Zd["idx"]); z.ox = float(Zd["ox"]); z.oz = float(Zd["oz"]); z.w = int(Zd["w"]); z.h = int(Zd["h"])
		z.map = Zd["map"]
		z.rows = PackedStringArray(Zd["rows"])
		z.layers = Zd.get("layers", [])
		z.plan = Zd.get("plan", {})
		z.entry = Vector2(float(Zd["entry"]["x"]), float(Zd["entry"]["z"]))
		z.spawns = (Zd.get("spawns", []) as Array).duplicate(true)
		z.pickups = Zd.get("pickups", [])
		z.mounts = Zd.get("mounts", [])
		z.wall_mods = Zd.get("wallMods", [])
		z.group = _node(Zd["group"])
		z.ground = _node(Zd.get("ground")) as MeshInstance3D
		for m: Variant in Zd.get("meshes", []):
			z.meshes.append(_node(m))
		z.entry_gate = _gate(Zd.get("entryGate"))
		z.exit_gate = _gate(Zd.get("exitGate"))
		z.has_terrain = bool(Zd.get("terrain", false))
		z.has_sunk = Zd.has("sunk")
		z.tris = int(Zd.get("tris", 0))
		for e: Variant in Zd.get("elevators", []):
			z.elevators.append(int(e))
		z.nav = ZoneNav.new()
		z.nav.setup(world, z.idx, z.ox, z.oz, z.w, z.h, z.has_terrain, z.has_sunk)
		zones.append(z)
	for z in zones:
		ZoneDoors.setup(self, z)
		ZoneLines.setup(self, z)
	elevators = []
	for Ld: Dictionary in data.get("elevators", []):
		elevators.append(ZoneLifts.setup(self, Ld))
	trails = []
	for Td: Dictionary in data.get("trails", []):
		var arrows := _node(Td["arrows"]) as MeshInstance3D
		var tr := {"group": _node(Td["group"]), "arrows": arrows, "count": int(Td["count"]), "verts_per": int(Td["vertsPer"]), "lit": 0, "lit_t": -1.0,
			"x": float(Td["x"]), "z0": float(Td["z0"]), "z1": float(Td["z1"])}
		trails.append(tr)
	var Hd: Dictionary = data.get("hatch", {})
	hatch = {"group": _node(Hd.get("group")), "x": float(Hd.get("x", 0)), "z": float(Hd.get("z", 0)), "r": float(Hd.get("r", 1.2)), "z0": float(Hd.get("z0", 0))}
	glows = []
	for Gd: Dictionary in data.get("glows", []):
		glows.append({"mesh": _node(Gd["mesh"]), "piece": Gd["piece"], "group": int(Gd["group"]), "zone": int(Gd["zone"]), "def": Gd.get("def", {})})
	clouds = []
	for Cd: Dictionary in data.get("clouds", []):
		var c := Cd.duplicate()
		c["mesh"] = _node(Cd["mesh"])
		c["i"] = int(Cd["i"])
		clouds.append(c)


## ai.js setupCans: one hinged lid per spawn can, in its zone's group (so it shows and hides with the zone).
## spawn.can = { piv: Node3D (rotation order YXZ: y = yaw, x = -a opens it), yaw, a, v, hold, x, y, z, zone }.
func _build_can_lids() -> void:
	var lid := ZoneKits.mesh("SpawnCan_Lid")
	if lid == null:
		return
	var can: Dictionary = ZoneKits.can
	var mat := ZoneMesher.material({"k": "kit", "fam": "common"})
	for z in zones:
		for i in z.spawns.size():
			var sp: Dictionary = z.spawns[i]
			var piv := Node3D.new()
			piv.name = "CanLid%d" % i
			piv.rotation_order = EULER_ORDER_YXZ
			var mi := MeshInstance3D.new()
			mi.mesh = lid
			mi.material_override = mat
			piv.add_child(mi)
			z.group.add_child(piv)
			var yaw := fmod(i * 2.39996, TAU)
			var sy := float(sp.get("y", 0.0))
			piv.rotation.y = yaw
			piv.position = Vector3(float(sp["x"]) + sin(yaw) * float(can["hingeZ"]), sy + float(can["hingeY"]), float(sp["z"]) + cos(yaw) * float(can["hingeZ"]))
			sp["can"] = {"x": float(sp["x"]), "y": sy, "z": float(sp["z"]), "zone": z.idx, "piv": piv, "yaw": yaw, "a": 0.0, "v": 0.0, "hold": 0.0}


# ------------------------------------------------------------------------------------------------ look

## look.js Look.begin(level): everything the tactical look does to a level when it starts (ZoneLook.begin): the
## theme's look is resolved and written to the shared uniforms (InkLook.begin_level: sun, ambient, haze, ink, grade),
## code-built floors take the look's floor class, the sky dome replaces the comic puff clouds, decals and clutter are
## added to the zone groups, the sun shadow map is set up round `player` (feet position; default: the level's start),
## the light volume is loaded, dust and lamp cones start. post: an InkPost (or Array of them) that takes the level's
## grade. Returns the resolved look. Afterwards: cam.environment = InkLook.make_environment(look.clear_color()),
## cam.far = look.camera_far(), and update_look() every frame.
func begin_look(post: Variant = null, player: Variant = null) -> Dictionary:
	if look == null:
		look = ZoneLook.new()
		look.name = "Look"
		add_child(look)
	return look.begin(self, post, player if player is Vector3 else player_start())


## look.js Look.update for the level: sky, sun shadow box, viewmodel light link, dust, lamp cones. Call every frame
## after update(); cam = the world camera, feet = the player's feet position.
func update_look(dt: float, cam: Camera3D, feet: Variant = null) -> void:
	if look != null:
		look.update(dt, cam, feet)


# ------------------------------------------------------------------------------------------------ queries

## where the player starts (game.js: zone 0's entry, y 0, yaw 0 = looking north along -Z)
func player_start() -> Vector3:
	return Vector3(zones[0].entry.x, 0.0, zones[0].entry.y) if not zones.is_empty() else Vector3.ZERO


## zones.js Z.floorY: the floor under (x, z) at or below y (default: the highest)
func floor_at(x: float, z: float, y := 1e9) -> float:
	return world.floor_at(x, z, y) if world != null else 0.0


func ground_at(x: float, z: float) -> float:
	return world.ground_at(x, z) if world != null else 0.0


## zones.js Z.zoneAt: the zone whose rectangle holds (x, z), -1 in a trail or outside
func zone_at(x: float, z: float) -> int:
	for i in zones.size():
		if zones[i].contains(x, z):
			return i
	return -1


## the zone nearest to z along the level (zone rectangles are stacked north of each other): for a player in a trail
func zone_near(z: float) -> int:
	var best := 0
	var bd := 1e9
	for i in zones.size():
		var d := maxf(0.0, maxf(zones[i].oz - z, z - (zones[i].oz + zones[i].h)))
		if d < bd - 1e-6:
			bd = d; best = i
	return best


## the level's bounds on XZ: every zone, the trails and the hatch room
func bounds() -> Rect2:
	var r := Rect2()
	for i in zones.size():
		var zr := Rect2(zones[i].ox, zones[i].oz, zones[i].w, zones[i].h)
		r = zr if i == 0 else r.merge(zr)
	if not hatch.is_empty():
		r = r.merge(Rect2(float(hatch["x"]) - 3.25, float(hatch["z"]) - 3.2, 6.5, 6.0))
	return r


## a box switched on / off (gates, doors, lift doors): the box world and the Godot collider together
func set_box_on(id: int, on: bool) -> void:
	if id < 0 or world == null:
		return
	if (world.on[id] == 1) == on:
		return
	world.on[id] = 1 if on else 0
	if physics != null:
		physics.set_on(id, on)


## a box's height changed (a lift cab)
func set_box_y(id: int, y0: float, y1: float) -> void:
	world.by0[id] = y0
	world.by1[id] = y1
	if physics != null:
		physics.move(id)


## a box added at run time (rooftops.js planks): world.add / world.bound first, then this for its collider
func register_runtime_box(id: int) -> void:
	if physics != null:
		physics.add_runtime_box(id)


# ------------------------------------------------------------------------------------------------ gates

## zones.js Z.setGate
func set_gate(gate: Dictionary, open: bool, instant := false) -> void:
	if gate.is_empty():
		return
	gate["target"] = 1.0 if open else 0.0
	gate["speed"] = 1.0 / 1.2 if open else 1.0 / 0.6
	if instant:
		gate["open"] = gate["target"]
		gate["was"] = gate["open"]
	apply_gate(gate)


## zones.js Z.applyGate: shutter scale / height from gate.open, the gate's box solid while less than 70 % open
func apply_gate(gate: Dictionary) -> void:
	var o: float = gate["open"]
	if o <= 0.0 and float(gate["target"]) == 0.0 and float(gate["was"]) > 0.0:
		gate_slammed.emit(gate)
	gate["was"] = o
	var sh: Node3D = gate["shutter"]
	if sh != null:
		sh.scale.y = maxf(0.02, 1.0 - o) * float(gate["sy"])
		sh.position.y = o * float(gate["h"])
		sh.visible = o < 0.98
	set_box_on(gate["box"], o < 0.7)
	gate_moved.emit(gate)


## game.js update: gates animate toward their target
func update_gates(dt: float) -> void:
	for z in zones:
		for g: Dictionary in [z.entry_gate, z.exit_gate]:
			if g.is_empty() or float(g["open"]) == float(g["target"]):
				continue
			var o: float = g["open"]
			var tg: float = g["target"]
			o += signf(tg - o) * float(g["speed"]) * dt
			if (tg == 1.0 and o > 1.0) or (tg == 0.0 and o < 0.0):
				o = tg
			g["open"] = o
			apply_gate(g)


# ------------------------------------------------------------------------------------------------ trails

## zones.js Z.lightTrail: the first n arrows teal, the rest dull
func light_trail(trail: Dictionary, n: int) -> void:
	var mi: MeshInstance3D = trail["arrows"]
	if mi != null and mi.mesh != null:
		var am := mi.mesh as ArrayMesh
		var arr := am.surface_get_arrays(0)
		var col: PackedColorArray = arr[Mesh.ARRAY_COLOR]
		var per: int = trail["verts_per"]
		for i in int(trail["count"]):
			var c := ZoneMesher.ARROW_TEAL if i < n else ZoneMesher.ARROW_DULL
			for v in per:
				col[i * per + v] = c
		arr[Mesh.ARRAY_COLOR] = col
		am.clear_surfaces()
		am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	trail["lit"] = n
	trail_lit.emit(trails.find(trail), n)


## game.js update: a trail whose lit_t >= 0 lights one more arrow every 0.12 s
func update_trails(dt: float) -> void:
	for t in trails:
		if float(t["lit_t"]) < 0.0:
			continue
		t["lit_t"] = float(t["lit_t"]) + dt
		var n := mini(int(t["count"]), floori(float(t["lit_t"]) / 0.12) + 1)
		if n != int(t["lit"]):
			light_trail(t, n)


# ------------------------------------------------------------------------------------------------ zone flow (game.js)

## zones.js Z.setVisible: the zone behind, this one and the next are drawn (every zone for showAllZones themes)
func set_visible_zone(cur: int) -> void:
	portal_restore()
	var all := bool(theme_flags.get("showAllZones", false))
	var back := 0 if below_group != null else 1
	for i in zones.size():
		zones[i].group.visible = all or (i >= cur - back and i <= cur + 1)
	for i in trails.size():
		(trails[i]["group"] as Node3D).visible = (i == cur or (back > 0 and i == cur - 1))
	if hatch.get("group") != null:
		(hatch["group"] as Node3D).visible = cur >= zones.size() - 1
	# theme.below bridge openings: a plug closes the hole in a tower's skin while its zone is not drawn
	for p: Variant in data.get("extra", {}).get("plugs", []):
		var pm := _node((p as Dictionary).get("mesh")) if p is Dictionary else null
		if pm != null:
			pm.visible = not zones[int(p["zone"])].group.visible
	current_zone = cur
	zones_shown.emit(cur)


## the zone part of game.js resetLevelState: zone 0's entry stays shut, later entries open, exits shut, arrows dull
func reset_level_state() -> void:
	for i in zones.size():
		var z := zones[i]
		z.state = "idle"
		if not z.entry_gate.is_empty():
			set_gate(z.entry_gate, i > 0, true)
		set_gate(z.exit_gate, false, true)
	for t in trails:
		light_trail(t, 0)
		t["lit_t"] = -1.0
	ZoneDoors.reset(self)
	set_visible_zone(0)


## the zone part of game.js clearZone: the exit gate opens, the trail behind it lights up, this zone and the next show
func clear_zone(i: int) -> void:
	var z := zones[i]
	z.state = "cleared"
	set_gate(z.exit_gate, true)
	if i < trails.size():
		trails[i]["lit_t"] = 0.0
	set_visible_zone(i)


## the zone part of game.js enterZone: the player walked into zone i, its entry gate shuts behind them
func enter_zone(i: int) -> void:
	set_visible_zone(i)
	var z := zones[i]
	z.state = "active"
	if not z.entry_gate.is_empty() and i > 0:
		set_gate(z.entry_gate, false)


## how far along the exit path the player is (0 at the last gate .. 1 at the hatch), and whether they reached it
## (game.js: the screen dims with pow(f, 1.4) * 0.96; the level ends at f >= 0.95 or within hatch.r of the hatch)
func exit_progress(px: float, pz: float) -> Dictionary:
	var f := clampf((float(hatch["z0"]) - pz) / (float(hatch["z0"]) - float(hatch["z"])), 0.0, 1.0)
	var on_path := pz < float(hatch["z0"]) and absf(px - float(hatch["x"])) < 3.0
	var done := f >= 0.95 or Vector2(px - float(hatch["x"]), pz - float(hatch["z"])).length() < float(hatch["r"])
	return {"f": f, "on_path": on_path, "reached": done}


# ------------------------------------------------------------------------------------------------ per-frame

## Everything zones.js / game.js move each frame, in Inkbolt's order. player (optional, for moving lines that carry
## the player and for theme.below): { x, y, z, on_ground, radius, height }; lines write x / z back into it.
## Lifts step separately (update_lifts) because Inkbolt runs them in the fixed 60 Hz step with the riders.
func update(dt: float, player := {}) -> void:
	if world == null:
		return
	update_trails(dt)
	update_gates(dt)
	update_clouds(dt)
	if not player.is_empty():
		update_below(float(player.get("z", 0.0)))
	line_t += dt
	for z in zones:
		if z.group.visible:
			ZoneLines.place(self, z, line_t)
			if not player.is_empty():
				ZoneLines.carry(self, z, dt, player)
	ZoneDoors.update(self, dt, player)


## zones.js Z.updateElevators. riders: Array of { x, z, y (feet), ride: Callable(dy) }
func update_lifts(dt: float, riders: Array) -> void:
	for L in elevators:
		ZoneLifts.update(self, L, dt, riders)


## zones.js Z.updateClouds (the theme's own backdrop tick functions are JavaScript and are not run here)
func update_clouds(dt: float) -> void:
	for cl in clouds:
		if String(cl.get("axis", "")) == "z":
			cl["z"] = float(cl["z"]) - dt * float(cl["v"])
			if float(cl["z"]) < float(cl["lo"]):
				cl["z"] = cl["hi"]
		else:
			cl["x"] = float(cl["x"]) + dt * 0.6
			if float(cl["x"]) > 140.0:
				cl["x"] = -140.0
		var mm := cl["mesh"] as MultiMeshInstance3D
		if mm != null and mm.multimesh != null and int(cl["i"]) < mm.multimesh.instance_count:
			var s := float(cl["s"])
			var T := ZoneMesher.yaw_transform(float(cl["x"]), float(cl["y"]), float(cl["z"]), float(cl["yaw"]))
			T.basis = T.basis.scaled(Vector3(s, s, s))
			mm.multimesh.set_instance_transform(int(cl["i"]), T)


## zones.js Z.updateBelow (theme.below.levels): the outside group is lifted so the street lies the right depth under
## the zone the player is nearest
func update_below(pz: float) -> void:
	var C: Variant = theme_flags.get("below")
	if below_group == null or not (C is Dictionary) or (C as Dictionary).get("levels") == null:
		return
	var best := zone_near(pz)
	if best == _below_at:
		return
	_below_at = best
	var lv: Array = C["levels"]
	below_group.position.y = float(C.get("depth", 170.0)) - float(lv[mini(best, lv.size() - 1)])


# ------------------------------------------------------------------------------------------------ portal culling

## zones.js Z.portalRestore
func portal_restore() -> void:
	for o: Node3D in _portal_hidden:
		if is_instance_valid(o):
			o.visible = true
	_portal_hidden.clear()


func _portal_planes(eye: Vector3, gate: Dictionary, side: float) -> Array:
	var gz: float = gate["z"]
	var d := (eye.z - gz) * side
	if d < 0.35:
		return []
	var gx: float = gate["x"]
	var hw := float(gate["w"]) / 2.0 + 0.5
	var gt: Variant = theme_flags.get("gateTop")
	var top := maxf(maxf(float(gate["h"]) if float(gate["h"]) != 0.0 else 3.2, float(gt) if gt != null else 0.0), float(theme_flags.get("gateHeight", 3.2))) + 0.5
	var P := [Vector3(gx - hw, -0.5, gz), Vector3(gx + hw, -0.5, gz), Vector3(gx + hw, top, gz), Vector3(gx - hw, top, gz)]
	var mid := Vector3(gx - eye.x, (top - 0.5) / 2.0 - eye.y, gz - eye.z)
	var out := []
	for i in 4:
		var a: Vector3 = P[i] - eye
		var b: Vector3 = P[(i + 1) % 4] - eye
		var n := a.cross(b)
		var nl := n.length()
		if nl < 1e-9:
			return []
		if n.dot(mid) < 0.0:
			n = -n
		out.append(n / nl)
	return out


static func _over_wall(eye: Vector3, c: Vector3, radius: float, gz: float, side: float, wall_h: float) -> bool:
	var near := c.z + side * radius
	var de := (eye.z - gz) * side
	var dn := (gz - near) * side
	if dn <= 0.0:
		return true
	var top := c.y + radius
	if top <= eye.y:
		return false
	return eye.y + (top - eye.y) * de / (de + dn) > wall_h - 0.05


func _cull_through(zone: ZoneArea, planes: Array, eye: Vector3, gate: Dictionary, side: float, wall_h: float) -> void:
	for o in zone.group.get_children():
		var mi := o as MeshInstance3D
		if mi == null or not mi.visible or not mi.has_meta("staticMerge") or mi.mesh == null:
			continue
		# three.js tests the mesh's bounding sphere; the sphere round the bounding box used here is never smaller,
		# so nothing Inkbolt draws is hidden
		var bb := mi.mesh.get_aabb()
		var c := mi.global_transform * bb.get_center() - eye
		var radius := bb.size.length() * 0.5
		var out := false
		for p: Vector3 in planes:
			if c.dot(p) < -radius:
				out = true
				break
		if out and wall_h > 0.0 and _over_wall(eye, c + eye, radius, gate["z"], side, wall_h):
			out = false
		if out:
			mi.visible = false
			_portal_hidden.append(mi)


## zones.js Z.portalCull: call right before the frame is drawn with the camera's world position; portal_restore()
## (called here first) puts everything back. Themes whose zones are closed rooms only (theme_flags.portal).
func portal_cull(eye: Vector3) -> void:
	portal_restore()
	if world == null:
		return
	var far_detail := bool(theme_flags.get("farDetail", false))
	if not bool(theme_flags.get("portal", false)) and not far_detail:
		return
	var cur := zone_at(eye.x, eye.z)
	if far_detail:
		for nz in zones:
			if not nz.group.visible:
				continue
			var dx := maxf(maxf(nz.ox - eye.x, eye.x - nz.ox - nz.w), 0.0)
			var dz := maxf(maxf(nz.oz - eye.z, eye.z - nz.oz - nz.h), 0.0)
			if dx * dx + dz * dz < 36.0:
				continue
			for o in nz.group.get_children():
				if o is MeshInstance3D and o.has_meta("farDetail") and (o as Node3D).visible:
					(o as Node3D).visible = false
					_portal_hidden.append(o)
	if cur < 0 or not bool(theme_flags.get("portal", false)):
		return
	var zone := zones[cur]
	var ov := float(theme_flags.get("portalOver", 0))
	var wall_h := 0.0
	if ov > 0.0:
		wall_h = ov if ov > 1.0 else float(theme_flags.get("wallHeight", 3.0))
	if wall_h > 0.0 and eye.y > wall_h - 0.1:
		return   # above the walls: the neighbours are in plain sight
	# the exit gate is on the zone's -Z edge (the next zone lies beyond it), the entry gate on its +Z edge
	if cur + 1 < zones.size() and zones[cur + 1].group.visible and not zone.exit_gate.is_empty():
		var pl := _portal_planes(eye, zone.exit_gate, 1.0)
		if not pl.is_empty():
			_cull_through(zones[cur + 1], pl, eye, zone.exit_gate, 1.0, wall_h)
	if cur > 0 and zones[cur - 1].group.visible and not zone.entry_gate.is_empty():
		var pl2 := _portal_planes(eye, zone.entry_gate, -1.0)
		if not pl2.is_empty():
			_cull_through(zones[cur - 1], pl2, eye, zone.entry_gate, -1.0, wall_h)


# ------------------------------------------------------------------------------------------------ nav shortcuts

## zones.js Z.renav: rebuild a zone's nav grid from the boxes as they are now
func renav(zone_index: int) -> void:
	zones[zone_index].nav.renav()
	nav_changed.emit(zone_index)
