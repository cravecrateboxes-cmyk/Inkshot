class_name EnemyWorld
extends RefCounted
## The ONE adapter between the robots (ai.js / troops.js / jets.js) and the map (zones.js: IB.Zones, level.world,
## level.zones, level.theme). Function names are the snake_case of the Zones / World functions the JS calls.
## Two implementations behind the same calls:
##   EnemyWorld.flat(size, boxes)     a flat test arena: one zone, a ZoneBoxWorld with a few boxes, its own nav grid
##   EnemyWorld.from_zone_world(zw)   pass-through to the running ZoneWorld (zw.world, zw.zones[i].nav, zw.theme)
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


## world.los(ax, ay, az, bx, by, bz)
func los(ax: float, ay: float, az: float, bx: float, by: float, bz: float) -> bool:
	return box.los(ax, ay, az, bx, by, bz) if box != null else true


## world.ray(ox, oy, oz, dx, dy, dz, max): true on a hit (hit_t holds its distance)
func ray(ox: float, oy: float, oz: float, dx: float, dy: float, dz: float, max_t: float) -> bool:
	if box == null:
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
	Z.nav.t -= dt
	if Z.nav.t <= 0.0:
		Z.nav.t = 0.25
		Z.nav.flow_field(x, z, y)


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
