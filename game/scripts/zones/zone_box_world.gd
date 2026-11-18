class_name ZoneBoxWorld
extends RefCounted
## Inkbolt's collision world (src/game/zones.js "World"): axis-aligned boxes in a 2 m XZ hash grid, the ground
## (plane y = 0, terrain heightfields, void / sunk-floor masks), box queries, rays, sight lines and floor_at().
## Ported 1:1; every number is a 64-bit float as in JavaScript, so results are bit-equal to the game's.
##
## Boxes live in parallel arrays indexed by box id (the JS box object's `id`):
##   bx0 by0 bz0 bx1 by1 bz1   corners            on      1 = solid now (gates, doors and lift doors switch it)
##   walk    1 = robots may walk on its top       no_ray  1 = movement-only boundary (kind "bound"): rays pass
##   kind    index into `kinds` ("wall", "cover", "bound", "gate", "deck", "step" ...)
##   zone    zone index (-1: hatch room)          piece   index into ZoneWorld.piece_names (-1: none)
##   door    index of the breakable door the box belongs to in its zone (-1: none)

const CELL := 2.0
const BOUND_TOP := 400.0
const KEY := 73856

var count := 0
var bx0 := PackedFloat64Array()
var by0 := PackedFloat64Array()
var bz0 := PackedFloat64Array()
var bx1 := PackedFloat64Array()
var by1 := PackedFloat64Array()
var bz1 := PackedFloat64Array()
var on := PackedByteArray()
var walk := PackedByteArray()
var no_ray := PackedByteArray()
var kind := PackedByteArray()
var zone := PackedInt32Array()
var piece := PackedInt32Array()
var door := PackedInt32Array()
var kinds := PackedStringArray()
var extra := {}                       # box id -> Dictionary of any other property the builder hung on the box

var grid := {}                        # cell key (i * 73856 + k) -> PackedInt32Array of box ids, in insertion order
var walk_n := 0
var terrains: Array[Dictionary] = []  # { ox, oz, w, h, hf: PackedFloat32Array ((w + 1) * (h + 1) corner heights) }
var voids: Array[Dictionary] = []     # { ox, oz, w, h, d: PackedFloat32Array (NaN = solid floor), floor: bool }
var has_voids := false
var terrain_top := 0.0
var sunk_floor := false

## result of the last ray() that returned true
var hit_t := 0.0
var hit_box := -1                     # box id, or -1 for the ground / terrain
var hit_nx := 0.0
var hit_ny := 0.0
var hit_nz := 0.0

var _stamp := 1
var _seen := PackedInt32Array()
var _gn := [0.0, 1.0, 0.0]


func kind_index(k: String) -> int:
	var i := kinds.find(k)
	if i < 0:
		kinds.append(k)
		i = kinds.size() - 1
	return i


func kind_of(id: int) -> String:
	return kinds[kind[id]]


## World.prototype.add
func add(x0: float, y0: float, z0: float, x1: float, y1: float, z1: float, k := "wall", zone_idx := -1) -> int:
	var id := count
	count += 1
	bx0.append(minf(x0, x1)); by0.append(y0); bz0.append(minf(z0, z1))
	bx1.append(maxf(x0, x1)); by1.append(y1); bz1.append(maxf(z0, z1))
	on.append(1); walk.append(0); no_ray.append(0)
	kind.append(kind_index(k)); zone.append(zone_idx); piece.append(-1); door.append(-1)
	_seen.append(0)
	var cx0 := floori(bx0[id] / CELL)
	var cx1 := floori(bx1[id] / CELL)
	var cz0 := floori(bz0[id] / CELL)
	var cz1 := floori(bz1[id] / CELL)
	for i in range(cx0, cx1 + 1):
		for kk in range(cz0, cz1 + 1):
			var key := i * KEY + kk
			var a: PackedInt32Array = grid.get(key, PackedInt32Array())
			a.append(id)
			grid[key] = a
	return id


## World.prototype.bound: a movement-only boundary (players, robots and bouncing grenades collide, rays pass)
func bound(x0: float, y0: float, z0: float, x1: float, y1: float, z1: float, zone_idx := -1) -> int:
	var id := add(x0, y0, z0, x1, y1, z1, "bound", zone_idx)
	no_ray[id] = 1
	return id


## World.prototype.addVoid. d: one value per cell, NaN = solid floor at 0.
func add_void(ox: float, oz: float, w: int, h: int, d: PackedFloat32Array, is_floor: bool) -> void:
	voids.append({"ox": ox, "oz": oz, "w": w, "h": h, "d": d, "floor": is_floor})
	has_voids = true


## World.prototype.groundAt: 0, a terrain heightfield (1 m corners, bilinear), or a void mask's ground
func ground_at(x: float, z: float) -> float:
	if has_voids:
		var vy := void_at(x, z)
		if not is_nan(vy):
			return vy
	for T: Dictionary in terrains:
		var u: float = x - float(T["ox"])
		var v: float = z - float(T["oz"])
		var tw: int = T["w"]
		var th: int = T["h"]
		if u < 0.0 or v < 0.0 or u >= tw or v >= th:
			continue
		var c := floori(u)
		var r := floori(v)
		var fu := u - c
		var fv := v - r
		var W := tw + 1
		var H: PackedFloat32Array = T["hf"]
		var a: float = H[r * W + c]
		var b: float = H[r * W + c + 1]
		var d: float = H[(r + 1) * W + c]
		var e: float = H[(r + 1) * W + c + 1]
		return (a * (1.0 - fu) + b * fu) * (1.0 - fv) + (d * (1.0 - fu) + e * fu) * fv
	return 0.0


## World.prototype.voidAt: the ground height of a void cell, NAN where there is none (JS returns null)
func void_at(x: float, z: float) -> float:
	for V: Dictionary in voids:
		var c := floori(x - float(V["ox"]))
		var r := floori(z - float(V["oz"]))
		var vw: int = V["w"]
		if c < 0 or r < 0 or c >= vw or r >= int(V["h"]):
			continue
		var d: PackedFloat32Array = V["d"]
		return d[r * vw + c]
	return NAN


## World.prototype.voidFloor
func void_floor(x: float, z: float) -> bool:
	for V: Dictionary in voids:
		var c := floori(x - float(V["ox"]))
		var r := floori(z - float(V["oz"]))
		if c >= 0 and r >= 0 and c < int(V["w"]) and r < int(V["h"]):
			return V["floor"]
	return false


## World.prototype.groundNormal -> [x, y, z] (a shared array, as in JS)
func ground_normal(x: float, z: float) -> Array:
	var hx := ground_at(x + 0.25, z) - ground_at(x - 0.25, z)
	var hz := ground_at(x, z + 0.25) - ground_at(x, z - 0.25)
	var L := sqrt(hx * hx * 4.0 + 1.0 + hz * hz * 4.0)
	_gn[0] = -hx * 2.0 / L
	_gn[1] = 1.0 / L
	_gn[2] = -hz * 2.0 / L
	return _gn


## World.prototype.rayTerrain: first t where the ray dips under the terrain (march 0.35 m, then bisect), or INF
func ray_terrain(ox: float, oy: float, oz: float, dx: float, dy: float, dz: float, max_t: float) -> float:
	if terrains.is_empty():
		return INF
	var top := terrain_top
	var step := 0.35
	var prev := 0.0
	var t := 0.0
	while t <= max_t:
		var y := oy + dy * t
		if y > top + 0.01 and dy >= 0.0:
			return INF
		if y < ground_at(ox + dx * t, oz + dz * t):
			var lo := prev
			var hi := t
			for k in 8:
				var m := (lo + hi) / 2.0
				if oy + dy * m < ground_at(ox + dx * m, oz + dz * m):
					hi = m
				else:
					lo = m
			return hi
		prev = t
		t += step
	return INF


## World.prototype.query: ids of the solid boxes whose grid cells touch the rectangle, in Inkbolt's order
func query(x0: float, z0: float, x1: float, z1: float, out: PackedInt32Array) -> PackedInt32Array:
	out.clear()
	_stamp += 1
	var cx0 := floori(x0 / CELL)
	var cx1 := floori(x1 / CELL)
	var cz0 := floori(z0 / CELL)
	var cz1 := floori(z1 / CELL)
	for i in range(cx0, cx1 + 1):
		for k in range(cz0, cz1 + 1):
			var a: PackedInt32Array = grid.get(i * KEY + k, _EMPTY)
			for id in a:
				if _seen[id] == _stamp:
					continue
				_seen[id] = _stamp
				if on[id]:
					out.append(id)
	return out

var _EMPTY := PackedInt32Array()


## World.prototype.ray: ray against the boxes (grid DDA on XZ), the ground plane y = 0 (or the void floor under it)
## and the terrain. Returns true on a hit before max_t and fills hit_t / hit_box / hit_nx / hit_ny / hit_nz.
## skip_kind: boxes of that kind are ignored ("" = none). Movement-only bounds never stop a ray.
func ray(ox: float, oy: float, oz: float, dx: float, dy: float, dz: float, max_t: float, skip_kind := "") -> bool:
	var best := max_t
	var bb := -1
	var bnx := 0.0
	var bny := 0.0
	var bnz := 0.0
	if dy < -1e-6:
		var tg := -oy / dy
		if has_voids and tg > 0.0:
			var vg := void_at(ox + dx * tg, oz + dz * tg)
			if not is_nan(vg):
				tg = (vg - oy) / dy
		if tg > 0.0 and tg < best:
			best = tg; bb = -1; bnx = 0.0; bny = 1.0; bnz = 0.0
	if not terrains.is_empty():
		var tt0 := ray_terrain(ox, oy, oz, dx, dy, dz, best)
		if tt0 < best:
			var tn := ground_normal(ox + dx * tt0, oz + dz * tt0)
			best = tt0; bb = -1; bnx = tn[0]; bny = tn[1]; bnz = tn[2]
	_stamp += 1
	var skip := kinds.find(skip_kind) if skip_kind != "" else -1
	var cx := floori(ox / CELL)
	var cz := floori(oz / CELL)
	var step_x := 1 if dx > 0.0 else -1
	var step_z := 1 if dz > 0.0 else -1
	var adx := absf(dx)
	var adz := absf(dz)
	var t_dx := CELL / adx if adx > 1e-9 else 1e9
	var t_dz := CELL / adz if adz > 1e-9 else 1e9
	var t_mx := (((cx + 1) * CELL - ox if dx > 0.0 else ox - cx * CELL) / adx) if adx > 1e-9 else 1e9
	var t_mz := (((cz + 1) * CELL - oz if dz > 0.0 else oz - cz * CELL) / adz) if adz > 1e-9 else 1e9
	var t_cur := 0.0
	var guard := 0
	var ix := 1.0 / (dx if dx != 0.0 else 1e-12)
	var iy := 1.0 / (dy if dy != 0.0 else 1e-12)
	var iz := 1.0 / (dz if dz != 0.0 else 1e-12)
	while t_cur <= best and guard < 400:
		guard += 1
		var a: PackedInt32Array = grid.get(cx * KEY + cz, _EMPTY)
		for id in a:
			if _seen[id] == _stamp:
				continue
			_seen[id] = _stamp
			if on[id] == 0 or no_ray[id] == 1 or kind[id] == skip:
				continue
			# slab test
			var t0 := 0.0
			var t1 := best
			var n := 0
			var ta := (bx0[id] - ox) * ix
			var tb := (bx1[id] - ox) * ix
			if ta > tb:
				var tt := ta; ta = tb; tb = tt
			if ta > t0:
				t0 = ta; n = 0
			if tb < t1:
				t1 = tb
			if t0 > t1:
				continue
			ta = (by0[id] - oy) * iy
			tb = (by1[id] - oy) * iy
			if ta > tb:
				var tt2 := ta; ta = tb; tb = tt2
			if ta > t0:
				t0 = ta; n = 1
			if tb < t1:
				t1 = tb
			if t0 > t1:
				continue
			ta = (bz0[id] - oz) * iz
			tb = (bz1[id] - oz) * iz
			if ta > tb:
				var tt3 := ta; ta = tb; tb = tt3
			if ta > t0:
				t0 = ta; n = 2
			if tb < t1:
				t1 = tb
			if t0 > t1:
				continue
			if t0 > 0.0 and t0 < best:
				best = t0; bb = id; bnx = 0.0; bny = 0.0; bnz = 0.0
				if n == 0:
					bnx = -1.0 if dx > 0.0 else 1.0
				elif n == 1:
					bny = -1.0 if dy > 0.0 else 1.0
				else:
					bnz = -1.0 if dz > 0.0 else 1.0
		if t_mx < t_mz:
			t_cur = t_mx; t_mx += t_dx; cx += step_x
		else:
			t_cur = t_mz; t_mz += t_dz; cz += step_z
	if best >= max_t:
		return false
	hit_t = best; hit_box = bb; hit_nx = bnx; hit_ny = bny; hit_nz = bnz
	return true


## World.prototype.floorAt: top of the highest walkable box under (x, z) at or below y; the ground when none
func floor_at(x: float, z: float, y: float) -> float:
	var g0 := ground_at(x, z) if (not terrains.is_empty() or has_voids) else 0.0
	if walk_n == 0:
		return g0
	var key := floori(x / CELL) * KEY + floori(z / CELL)
	if not grid.has(key):
		return g0
	var a: PackedInt32Array = grid[key]
	var best := g0
	for id in a:
		if walk[id] == 0 or on[id] == 0 or by1[id] > y or by1[id] <= best or x < bx0[id] or x > bx1[id] or z < bz0[id] or z > bz1[id]:
			continue
		best = by1[id]
	return best


## World.prototype.los
func los(ax: float, ay: float, az: float, bx: float, by: float, bz: float) -> bool:
	var dx := bx - ax
	var dy := by - ay
	var dz := bz - az
	var d := sqrt(dx * dx + dy * dy + dz * dz)
	if d < 1e-4:
		return true
	return not ray(ax, ay, az, dx / d, dy / d, dz / d, d - 0.05)


## a box as a Dictionary (tools, tests, debug draws)
func box(id: int) -> Dictionary:
	return {"id": id, "x0": bx0[id], "y0": by0[id], "z0": bz0[id], "x1": bx1[id], "y1": by1[id], "z1": bz1[id], "on": on[id] == 1,
		"kind": kinds[kind[id]], "zone": zone[id], "walk": walk[id] == 1, "no_ray": no_ray[id] == 1, "piece": piece[id], "door": door[id]}


func aabb(id: int) -> AABB:
	return AABB(Vector3(bx0[id], by0[id], bz0[id]), Vector3(bx1[id] - bx0[id], by1[id] - by0[id], bz1[id] - bz0[id]))
