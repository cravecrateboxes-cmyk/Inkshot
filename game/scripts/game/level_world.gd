class_name LevelWorld
extends RefCounted
## The map as the weapons, effects and loot code read it (zones.js level.world: WeaponsEnv.world / FxEnv.world), over
## the Farmlands box world (ZoneBoxWorld: terrain heightfield + obstacle boxes) and its look (surface classes).
##   ray(ox, oy, oz, dx, dy, dz, max) -> {t, nx, ny, nz, box} | null      box: {id, kind, cls, x0..z1, noRay}
##                                                                           (the ground: {id: -1, kind "ground", cls})
##   los(ax, ay, az, bx, by, bz) ; floor_at(x, z, y) / floor_y(x, z, y) ; ground_at(x, z)
##   query(x0, z0, x1, z1) -> Array of box dictionaries (solid boxes; "bound" boxes carry noRay = true)
## Box dictionaries are made once per box and kept (the boxes of this map never move).

var bw: ZoneBoxWorld
var look: Object                ## FarmLook: hit_class(box_id, x, z)
var _ids := PackedInt32Array()
var _box := {}                  ## box id -> Dictionary
var _hit := {"t": 0.0, "nx": 0.0, "ny": 1.0, "nz": 0.0, "box": null}
var _bound := -1


func _init(box_world: ZoneBoxWorld, farm_look: Object = null) -> void:
	bw = box_world
	look = farm_look
	_bound = bw.kinds.find("bound")


func box(id: int) -> Dictionary:
	if _box.has(id):
		return _box[id]
	var k := bw.kinds[bw.kind[id]]
	var cx := (bw.bx0[id] + bw.bx1[id]) * 0.5
	var cz := (bw.bz0[id] + bw.bz1[id]) * 0.5
	var b := {"id": id, "kind": k, "x0": bw.bx0[id], "y0": bw.by0[id], "z0": bw.bz0[id], "x1": bw.bx1[id], "y1": bw.by1[id], "z1": bw.bz1[id],
		"noRay": bw.no_ray[id] == 1 or k == "bound", "walk": bw.walk[id] == 1,
		"cls": int(look.call("hit_class", id, cx, cz)) if look != null else 1}
	_box[id] = b
	return b


## level.world.ray: the first box or terrain hit before max_t. A fresh result Dictionary per hit (callers keep them).
func ray(ox: float, oy: float, oz: float, dx: float, dy: float, dz: float, max_t: float) -> Variant:
	if not bw.ray(ox, oy, oz, dx, dy, dz, max_t):
		return null
	var b: Variant
	if bw.hit_box >= 0:
		b = box(bw.hit_box)
	else:
		var hx := ox + dx * bw.hit_t
		var hz := oz + dz * bw.hit_t
		b = {"id": -1, "kind": "ground", "cls": int(look.call("hit_class", -1, hx, hz)) if look != null else 7}
	return {"t": bw.hit_t, "nx": bw.hit_nx, "ny": bw.hit_ny, "nz": bw.hit_nz, "box": b}


func los(ax: float, ay: float, az: float, bx: float, by: float, bz: float) -> bool:
	return bw.los(ax, ay, az, bx, by, bz)


func floor_at(x: float, z: float, y: float = 1e9) -> float:
	return bw.floor_at(x, z, y)


func floor_y(x: float, z: float, y: float = 1e9) -> float:
	return bw.floor_at(x, z, y)


func ground_at(x: float, z: float) -> float:
	return bw.ground_at(x, z)


func query(x0: float, z0: float, x1: float, z1: float) -> Array:
	bw.query(x0, z0, x1, z1, _ids)
	var out: Array = []
	for id in _ids:
		out.append(box(id))
	return out
