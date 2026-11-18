class_name EnemyWorld
extends RefCounted
## The ONE adapter between the robots (ai.js / troops.js / jets.js) and the map (zones.js: IB.Zones, level.world,
## level.zones, level.theme). Function names are the snake_case of the Zones / World functions the JS calls.
## Three implementations behind the same calls:
##   EnemyWorld.flat(size, boxes)     a flat test arena: one zone, a ZoneBoxWorld with a few boxes, its own nav grid
##   EnemyWorld.from_zone_world(zw)   pass-through to the running ZoneWorld (zw.world, zw.zones[i].nav, zw.theme)
##   EnemyWorld.open(box_world, areas)  an open map (no ZoneWorld): one zone per fight area, each with its own ZoneNav
##                                    (Inkbolt's nav grid + flow field) over the box world's terrain and boxes; no
##                                    ceiling, no spawn cans. zone_at(x, z) gives the area the player is in.
## Boxes are read through parallel arrays (x0 .. z1, walk, kind_id by box id), re-shared from the box world by sync()
## at the start of every AI update (copy-on-write: no copying), so a hot loop reads them without a call:
##     var ids := W.query(x0, z0, x1, z1)
##     for id in ids: if W.y1[id] < lo: ...
## Zones: zone_count(), zone_ox(i) / zone_oz / zone_w / zone_h, zone_layers(i) (zone.nav.layers), zone_ceiling_off(i)
## (zone.plan.ceiling === false), ceiling_height() (theme.env.ceiling.height or INF), spawn cans (zone.spawns[k].can).

var box: Object                      ## ZoneBoxWorld (level.world)
var zw: Object                       ## ZoneWorld or null (flat arena)
var zones: Array = []                ## records with ox, oz, w, h, nav (ZoneNav), plan, spawns: ZoneArea, or the flat arena's own
var x0 := PackedFloat64Array(); var y0 := PackedFloat64Array(); var z0 := PackedFloat64Array()
var x1 := PackedFloat64Array(); var y1 := PackedFloat64Array(); var z1 := PackedFloat64Array()
var walk := PackedByteArray()
var kind_id := PackedByteArray()
var kind_cover := -1
var kind_bound := -1
var hit_t := 0.0                     ## after ray(): distance of the hit
var dir_x := 0.0                     ## after flow_dir()
var dir_z := 0.0
var ceiling := INF                   ## level.theme.env.ceiling.height (INF: open sky)
var _ids := PackedInt32Array()
## open world: the areas as given, the margin within which the nearest area still counts as the player's, and
## whether flow fields run on a worker thread (the field is then up to one BFS old, about 1 to 3 frames)
var stub := false                    ## the reference capture's stub world: no ray ever hits, every sight line is clear
var open_world := false
var area_margin := 24.0
var threaded := true
var flow_ms := 0.0                   ## main-thread cost of the last flow field (ms): BFS when unthreaded, swap when threaded
var flow_ms_max := 0.0
var flow_bfs_ms := 0.0               ## measured duration of the last BFS itself (either thread)


class FlatZone:
	extends RefCounted
	var idx := 0
	var ox := 0.0
	var oz := 0.0
	var w := 0
	var h := 0
	var nav: Object
	var plan := {}
	var spawns: Array = []
	var group: Node3D


## an open-world fight area (EnemyWorld.open): the zone record ai.gd reads (ox, oz, w, h, nav, plan, spawns), plus a
## second nav that shares the grid and runs the next flow field on a worker thread, swapped in when done
class AreaZone:
	extends RefCounted
	var idx := 0
	var name := ""
	var ox := 0.0
	var oz := 0.0
	var w := 0
	var h := 0
	var nav: ZoneNav
	var back: ZoneNav
	var plan := {"ceiling": false}
	var spawns: Array = []
	var group: Node3D
	var task := -1
	var t := 0.0
	var t0 := 0


## an open map: box_world = the map's ZoneBoxWorld (terrains[] + obstacle boxes), areas = [{name, ox, oz, w, h}, ...]
## (axis-aligned rectangles in metres around each camp). One zone per area with its own ZoneNav grid (0.5 m cells,
## layered over the terrain as zones.js buildNavLayered does); robots belong to the area they spawn in.
## opts: {pad: extra metres of nav grid round every area (default 0), margin: zone_at() reach (default 24 m),
##        threaded: flow fields on a worker thread (default true)}
static func open(box_world: Object, areas: Array, opts: Dictionary = {}) -> EnemyWorld:
	var W := EnemyWorld.new()
	W.open_world = true
	W.box = box_world
	W.area_margin = float(opts.get("margin", 24.0))
	W.threaded = bool(opts.get("threaded", true))
	var pad := float(opts.get("pad", 0.0))
	var bw: ZoneBoxWorld = box_world
	var terrain := not bw.terrains.is_empty()
	for i in areas.size():
		var a: Dictionary = areas[i]
		var Z := AreaZone.new()
		Z.idx = i
		Z.name = str(a.get("name", "area%d" % i))
		Z.ox = float(a["ox"]) - pad; Z.oz = float(a["oz"]) - pad
		Z.w = int(a["w"]) + int(ceil(pad * 2.0)); Z.h = int(a["h"]) + int(ceil(pad * 2.0))
		var nav := ZoneNav.new()
		nav.setup(bw, i, Z.ox, Z.oz, Z.w, Z.h, terrain, false)
		nav.build()
		nav.dist.fill(ZoneNav.FAR)
		Z.nav = nav
		Z.back = W._twin(nav)
		W.zones.append(Z)
	W.sync()
	return W


## a second ZoneNav over the same grid (blocked / h / step links shared: the BFS writes only dist and queue)
func _twin(nav: ZoneNav) -> ZoneNav:
	if nav.layers > 0 and not nav._step_ok:
		nav._build_steps()
	var b := ZoneNav.new()
	b.setup(nav.world, nav.zone_idx, nav.ox, nav.oz, nav.zw, nav.zh, nav.has_terrain, nav.has_sunk)
	b.nx = nav.nx; b.nz = nav.nz; b.layers = nav.layers
	b.blocked = nav.blocked; b.h = nav.h
	b._step = nav._step; b._step_ok = nav._step_ok
	b.dist = PackedInt32Array(); b.dist.resize(nav.dist.size()); b.dist.fill(ZoneNav.FAR)
	b.queue = PackedInt32Array(); b.queue.resize(nav.queue.size())
	return b


## open world: the area (zone index) the point is in; else the nearest one within area_margin m; else -1
func zone_at(x: float, z: float) -> int:
	var best := -1
	var bd := area_margin
	for i in zones.size():
		var Z: Object = zones[i]
		var zx0 := float(Z.ox); var zz0 := float(Z.oz)
		var zx1 := zx0 + float(Z.w); var zz1 := zz0 + float(Z.h)
		var dx := maxf(maxf(zx0 - x, x - zx1), 0.0)
		var dz := maxf(maxf(zz0 - z, z - zz1), 0.0)
		var d := sqrt(dx * dx + dz * dz)
		if d == 0.0:
			return i
		if d < bd:
			bd = d; best = i
	return best


## a fight area changed (a door broke, a plank appeared): rebuild its grid (both navs)
func renav(i: int) -> void:
	var Z := zone(i)
	if Z == null:
		return
	if Z is AreaZone:
		var A: AreaZone = Z
		_join(A)
		A.nav.renav()
		A.back = _twin(A.nav)
		A.t = 0.0
	elif Z.nav != null:
		Z.nav.renav()


func _join(A: AreaZone) -> void:
	if A.task >= 0:
		WorkerThreadPool.wait_for_task_completion(A.task)
		A.task = -1


func _bfs(A: AreaZone, x: float, z: float, y: float) -> void:
	var t0 := Time.get_ticks_usec()
	A.back.flow_field(x, z, y)
	flow_bfs_ms = (Time.get_ticks_usec() - t0) / 1000.0


## stop any flow field still running (before the world is dropped)
func close() -> void:
	for Z: Object in zones:
		if Z is AreaZone:
			_join(Z)


## a flat arena centred on the origin: size x size metres, boxes = [[x0, y0, z0, x1, y1, z1, kind, walk?], ...]
static func flat(size := 60, boxes: Array = []) -> EnemyWorld:
	var W := EnemyWorld.new()
	var b: Object = ZoneBoxWorld.new()
	for q: Array in boxes:
		var id: int = b.add(q[0], q[1], q[2], q[3], q[4], q[5], q[6] if q.size() > 6 else "wall", 0)
		if q.size() > 7 and q[7]:
			b.walk[id] = 1
			b.walk_n += 1
	var Z := FlatZone.new()
	Z.ox = -size * 0.5; Z.oz = -size * 0.5; Z.w = size; Z.h = size
	var nav: Object = ZoneNav.new()
	nav.setup(b, 0, Z.ox, Z.oz, Z.w, Z.h, false, false)
	nav.build()
	Z.nav = nav
	W.box = b
	W.zones = [Z]
	W.sync()
	return W


static func from_zone_world(zone_world: Object) -> EnemyWorld:
	var W := EnemyWorld.new()
	W.zw = zone_world
	W.box = zone_world.get("world")
	var zs: Variant = zone_world.get("zones")
	W.zones = zs if zs is Array else []
	var th: Variant = zone_world.get("theme")
	if th is Dictionary:
		var env: Variant = (th as Dictionary).get("env")
		if env is Dictionary and (env as Dictionary).get("ceiling") is Dictionary:
			var hh: Variant = ((env as Dictionary)["ceiling"] as Dictionary).get("height")
			if hh != null and float(hh) > 0.0:
				W.ceiling = float(hh)
	W.sync()
	return W


## re-share the box arrays (gates, doors and lifts change them)
func sync() -> void:
	if box == null:
		return
	x0 = box.bx0; y0 = box.by0; z0 = box.bz0; x1 = box.bx1; y1 = box.by1; z1 = box.bz1
	walk = box.walk; kind_id = box.kind
	var ks: PackedStringArray = box.kinds
	kind_cover = ks.find("cover")
	kind_bound = ks.find("bound")


# ---------------------------------------------------------------- level.world
## world.query(x0, z0, x1, z1, out): ids of the solid boxes over the rectangle (valid until the next query)
func query(qx0: float, qz0: float, qx1: float, qz1: float) -> PackedInt32Array:
	if box == null:
		_ids.clear()
		return _ids
	return box.query(qx0, qz0, qx1, qz1, _ids)


## world.floorAt(x, z, y): top of the highest walkable box under (x, z) at or below y; the ground when none
func floor_at(x: float, z: float, y: float) -> float:
	return box.floor_at(x, z, y) if box != null else 0.0


## the ground (terrain heightfield, void mask, else 0) under (x, z), ignoring boxes
func ground_at(x: float, z: float) -> float:
	return box.ground_at(x, z) if box != null else 0.0


## world.los(ax, ay, az, bx, by, bz)
func los(ax: float, ay: float, az: float, bx: float, by: float, bz: float) -> bool:
	if stub:
		return true
	return box.los(ax, ay, az, bx, by, bz) if box != null else true


## world.ray(ox, oy, oz, dx, dy, dz, max): true on a hit (hit_t holds its distance)
func ray(ox: float, oy: float, oz: float, dx: float, dy: float, dz: float, max_t: float) -> bool:
	if box == null or stub:
		return false
	if box.ray(ox, oy, oz, dx, dy, dz, max_t):
		hit_t = box.hit_t
		return true
	return false


# ---------------------------------------------------------------- IB.Zones / level.zones
func zone_count() -> int:
	return zones.size()


func zone(i: int) -> Object:
	return zones[i] if i >= 0 and i < zones.size() else null


func zone_layers(i: int) -> int:
	var Z := zone(i)
	return int(Z.nav.layers) if Z != null and Z.nav != null else 0


## zone.plan.ceiling === false
func zone_ceiling_off(i: int) -> bool:
	var Z := zone(i)
	if Z == null:
		return false
	var pl: Variant = Z.get("plan")
	return pl is Dictionary and (pl as Dictionary).has("ceiling") and (pl as Dictionary)["ceiling"] is bool and (pl as Dictionary)["ceiling"] == false


## zone.nav.t countdown + IB.Zones.flowField(zone, x, z, y): ai.js recomputes the active zone's field every 0.25 s
func flow_tick(i: int, dt: float, x: float, z: float, y: float) -> void:
	var Z := zone(i)
	if Z == null or Z.nav == null:
		return
	if Z is AreaZone:
		_flow_tick_open(Z, dt, x, z, y)
		return
	Z.nav.t -= dt
	if Z.nav.t <= 0.0:
		Z.nav.t = 0.25
		Z.nav.flow_field(x, z, y)


func _flow_tick_open(A: AreaZone, dt: float, x: float, z: float, y: float) -> void:
	var t0 := Time.get_ticks_usec()
	# a finished field from the worker: swap it in (the robots read the new one from now on)
	if A.task >= 0 and WorkerThreadPool.is_task_completed(A.task):
		WorkerThreadPool.wait_for_task_completion(A.task)
		A.task = -1
		var f := A.nav; A.nav = A.back; A.back = f
	A.t -= dt
	if A.t <= 0.0 and A.task < 0:
		A.t = 0.25
		if threaded:
			A.task = WorkerThreadPool.add_task(_bfs.bind(A, x, z, y), true, "enemy flow field")
		else:
			_bfs(A, x, z, y)
			var f2 := A.nav; A.nav = A.back; A.back = f2
	flow_ms = (Time.get_ticks_usec() - t0) / 1000.0
	flow_ms_max = maxf(flow_ms_max, flow_ms)


## IB.Zones.flowDir(zone, x, z, out, y): false when there is no way; else dir_x / dir_z
func flow_dir(i: int, x: float, z: float, y: float) -> bool:
	var Z := zone(i)
	if Z == null or Z.nav == null:
		return false
	if Z.nav.flow_dir(x, z, y):
		dir_x = Z.nav.dir_x
		dir_z = Z.nav.dir_z
		return true
	return false


## IB.Zones.isOpen(zone, x, z)
func is_open(i: int, x: float, z: float) -> bool:
	var Z := zone(i)
	if Z == null or Z.nav == null:
		return true
	return Z.nav.is_open(x, z)


## the theme's ceiling over zone i (INF when the level has none or the zone plan switches it off)
func ceiling_height(i: int) -> float:
	if ceiling == INF or zone_ceiling_off(i):
		return INF
	return ceiling
