class_name ZoneNav
extends RefCounted
## One zone's nav grid and flow field (src/game/zones.js: buildNav, buildNavLayered, renav, navCell, navNode,
## flowField, flowDir, isOpen), ported 1:1. Cells are 0.5 m; node n = layer * nx * nz + cell (cell = j * nx + i).
##   layers == 0   single-layer grid (zones without walkable boxes, terrain or sunk floors): blocked[cell]
##   layers == 4   layered grid: blocked[node], h[node] = surface height (Float32, as Inkbolt's Float32Array)
## dist[node] = steps to the flow field's target (32767 = unreachable), as Inkbolt's Int16Array.

const NAV := 0.5
const NAV_STEP := 0.4
const NAV_LAYERS := 4
const FAR := 32767

var world: ZoneBoxWorld
var zone_idx := 0
var ox := 0.0
var oz := 0.0
var zw := 0
var zh := 0
var has_terrain := false
var has_sunk := false

var nx := 0
var nz := 0
var layers := 0
var blocked := PackedByteArray()
var h := PackedFloat32Array()
var dist := PackedInt32Array()
var queue := PackedInt32Array()
var t := 0.0                          # seconds until the AI recomputes the flow field (ai.js: every 0.25 s)

## result of the last flow_dir() that returned true (unit vector on XZ)
var dir_x := 0.0
var dir_z := 0.0

var _tmp := PackedInt32Array()
var _step := PackedInt32Array()       # layered grids: the node reached from node n going west / east / north / south (-1: none)
var _step_ok := false


func setup(w: ZoneBoxWorld, idx: int, zone_ox: float, zone_oz: float, zone_w: int, zone_h: int, terrain: bool, sunk: bool) -> void:
	world = w; zone_idx = idx; ox = zone_ox; oz = zone_oz; zw = zone_w; zh = zone_h; has_terrain = terrain; has_sunk = sunk


## zones.js buildNav
func build() -> void:
	nx = ceili(zw / NAV)
	nz = ceili(zh / NAV)
	_step_ok = false
	if has_terrain or has_sunk:
		_build_layered()
		return
	var W := world
	for b in W.count:
		if W.walk[b] == 1 and W.zone[b] == zone_idx:
			_build_layered()
			return
	layers = 0
	h = PackedFloat32Array()
	blocked = PackedByteArray()
	blocked.resize(nx * nz)
	blocked.fill(0)
	var gate := W.kinds.find("gate")
	var inf := 0.3
	var x0 := W.bx0; var x1 := W.bx1; var z0 := W.bz0; var z1 := W.bz1; var y0 := W.by0; var y1 := W.by1; var kd := W.kind
	for j in nz:
		var z := oz + (j + 0.5) * NAV
		for i in nx:
			var x := ox + (i + 0.5) * NAV
			W.query(x - inf, z - inf, x + inf, z + inf, _tmp)
			for b in _tmp:
				if y1[b] < 0.35 or y0[b] > 1.2 or kd[b] == gate:
					continue   # walk under raised boxes (desks, beds)
				if x + inf > x0[b] and x - inf < x1[b] and z + inf > z0[b] and z - inf < z1[b]:
					blocked[j * nx + i] = 1
					break
			if i == 0 or j == 0 or i == nx - 1 or j == nz - 1:
				blocked[j * nx + i] = 1
	dist.resize(nx * nz)
	queue.resize(nx * nz)
	t = 0.0


## zones.js buildNavLayered
func _build_layered() -> void:
	var W := world
	var NL := NAV_LAYERS
	var NC := nx * nz
	layers = NL
	blocked = PackedByteArray()
	blocked.resize(NC * NL)
	blocked.fill(1)
	h = PackedFloat32Array()
	h.resize(NC * NL)
	h.fill(0.0)
	var gate := W.kinds.find("gate")
	var inf := 0.3
	var x0 := W.bx0; var x1 := W.bx1; var z0 := W.bz0; var z1 := W.bz1; var y0 := W.by0; var y1 := W.by1; var kd := W.kind; var wk := W.walk
	var wb: Array[int] = []
	var surf: Array[float] = []
	for j in range(1, nz - 1):
		var z := oz + (j + 0.5) * NAV
		for i in range(1, nx - 1):
			var c := j * nx + i
			var x := ox + (i + 0.5) * NAV
			W.query(x - inf, z - inf, x + inf, z + inf, _tmp)
			wb.clear()
			for b in _tmp:
				if wk[b] == 1 and x >= x0[b] and x <= x1[b] and z >= z0[b] and z <= z1[b]:
					# stable insertion by y0 (JS Array.prototype.sort is stable)
					var p := wb.size()
					wb.append(b)
					while p > 0 and y0[wb[p - 1]] > y0[b]:
						wb[p] = wb[p - 1]
						p -= 1
					wb[p] = b
			surf.clear()
			surf.append(W.ground_at(x, z))
			for b in wb:
				var on_s := -1
				for s in surf.size():
					if y0[b] <= surf[s] + 0.35 and y1[b] > surf[s]:
						on_s = s
				if on_s >= 0:
					surf[on_s] = maxf(surf[on_s], y1[b])
				elif y1[b] > surf[surf.size() - 1]:
					surf.append(y1[b])
			var L := 0
			var last := -9.0
			var vf := W.void_at(x, z) if W.has_voids else NAN
			if not is_nan(vf) and W.void_floor(x, z):
				vf = NAN   # a sunk floor (theme.sunk) is walkable ground
			for s in surf.size():
				if L >= NL:
					break
				var hh := surf[s]
				var open := hh - last >= 1.2 and not (not is_nan(vf) and hh <= vf + 0.01)   # open air: nothing to stand on
				if open:
					for b in _tmp:
						if kd[b] == gate or y1[b] < hh + 0.35 or y0[b] > hh + 1.2 or (wk[b] == 1 and y1[b] <= hh + NAV_STEP):
							continue
						if x + inf > x0[b] and x - inf < x1[b] and z + inf > z0[b] and z - inf < z1[b]:
							open = false
							break
				if not open:
					continue
				blocked[L * NC + c] = 0
				h[L * NC + c] = hh
				last = hh
				L += 1
	dist.resize(NC * NL)
	queue.resize(NC * NL)
	t = 0.0


## zones.js Z.renav: rebuild from the world's boxes as they are now (a door broke); the flow field is due at once
func renav() -> void:
	build()
	t = 0.0


## zones.js Z.rebuildNav: a walkable surface appeared at run time (a plank across a gap)
func rebuild() -> void:
	var t0 := t
	build()
	t = minf(t0, 0.0)


## zones.js Z.navCell
func nav_cell(x: float, z: float) -> int:
	var i := floori((x - ox) / NAV)
	var j := floori((z - oz) / NAV)
	if i < 0 or j < 0 or i >= nx or j >= nz:
		return -1
	return j * nx + i


## zones.js nodeAt: the open node of cell c whose surface is nearest to height y (within max_dy), or -1
func node_at(c: int, y: float, max_dy: float) -> int:
	var NC := nx * nz
	var best := -1
	var bd := max_dy
	for L in layers:
		var n := L * NC + c
		if blocked[n]:
			continue
		var d := absf(h[n] - y)
		if d < bd:
			bd = d
			best = n
	return best


## zones.js stepNode: the open node of cell c a robot standing at height y can step to (|dh| <= NAV_STEP), or -1
func step_node(c: int, y: float) -> int:
	var NC := nx * nz
	for L in layers:
		var n := L * NC + c
		if blocked[n] == 0 and absf(h[n] - y) <= NAV_STEP:
			return n
	return -1


## zones.js Z.navNode
func nav_node(x: float, z: float, y := 0.0) -> int:
	var c := nav_cell(x, z)
	if c < 0:
		return -1
	if layers > 0:
		return node_at(c, y, 1.0)
	return -1 if blocked[c] else c


## world position of a node's centre and its surface height
func node_pos(n: int) -> Vector3:
	var NC := nx * nz
	var c := n % NC
	return Vector3(ox + (c % nx + 0.5) * NAV, h[n] if layers > 0 else 0.0, oz + (c / nx + 0.5) * NAV)


## zones.js Z.flowField: BFS distances from the target over the whole grid (ty: the target's height, layered zones)
func flow_field(tx: float, tz: float, ty := 0.0) -> void:
	if layers > 0:
		_flow_layered(tx, tz, ty)
		return
	var d := dist
	var q := queue
	d.fill(FAR)
	var s := nav_cell(tx, tz)
	if s < 0:
		return
	if blocked[s]:   # nearest open cell
		var best := -1
		var bd := 1e9
		var si := s % nx
		var sj := s / nx
		for r in range(1, 6):
			if best >= 0:
				break
			for dj in range(-r, r + 1):
				for di in range(-r, r + 1):
					var ii := si + di
					var jj := sj + dj
					if ii < 0 or jj < 0 or ii >= nx or jj >= nz:
						continue
					var c := jj * nx + ii
					if blocked[c] == 0 and di * di + dj * dj < bd:
						bd = di * di + dj * dj
						best = c
		if best < 0:
			return
		s = best
	var bl := blocked
	var head := 0
	var tail := 0
	q[tail] = s; tail += 1
	d[s] = 0
	var nxm := nx - 1
	var nzm := nz - 1
	while head < tail:
		var cur := q[head]; head += 1
		var ci := cur % nx
		var cj := cur / nx
		var cd := d[cur] + 1
		if ci > 0 and bl[cur - 1] == 0 and d[cur - 1] > cd:
			d[cur - 1] = cd; q[tail] = cur - 1; tail += 1
		if ci < nxm and bl[cur + 1] == 0 and d[cur + 1] > cd:
			d[cur + 1] = cd; q[tail] = cur + 1; tail += 1
		if cj > 0 and bl[cur - nx] == 0 and d[cur - nx] > cd:
			d[cur - nx] = cd; q[tail] = cur - nx; tail += 1
		if cj < nzm and bl[cur + nx] == 0 and d[cur + nx] > cd:
			d[cur + nx] = cd; q[tail] = cur + nx; tail += 1
	dist = d
	queue = q


## the four step links of every open node (west, east, north, south: the order of flowFieldLayered's loop).
## stepNode(neighbour cell, h[node]) depends only on the grid, so it is worked out once per build instead of once
## per BFS visit; the BFS then walks exactly the same links in the same order.
func _build_steps() -> void:
	var NC := nx * nz
	var N := NC * layers
	_step.resize(N * 4)
	_step.fill(-1)
	var bl := blocked
	var hh := h
	for n in N:
		if bl[n]:
			continue
		var cc := n % NC
		var ci := cc % nx
		var cj := cc / nx
		var ch := hh[n]
		for e in 4:
			var ni := ci + (-1 if e == 0 else (1 if e == 1 else 0))
			var nj := cj + (-1 if e == 2 else (1 if e == 3 else 0))
			if ni < 0 or nj < 0 or ni >= nx or nj >= nz:
				continue
			var c := nj * nx + ni
			for L in layers:
				var m := L * NC + c
				if bl[m] == 0 and absf(hh[m] - ch) <= NAV_STEP:
					_step[n * 4 + e] = m
					break
	_step_ok = true


## zones.js flowFieldLayered
func _flow_layered(tx: float, tz: float, ty: float) -> void:
	var d := dist
	var q := queue
	d.fill(FAR)
	var c0 := nav_cell(tx, tz)
	if c0 < 0:
		return
	var s := node_at(c0, ty, 1.0)
	if s < 0:   # nearest open node on the target's level
		var bd := 1e9
		var si := c0 % nx
		var sj := c0 / nx
		for r in range(1, 6):
			if s >= 0:
				break
			for dj in range(-r, r + 1):
				for di in range(-r, r + 1):
					var ii := si + di
					var jj := sj + dj
					if ii < 0 or jj < 0 or ii >= nx or jj >= nz:
						continue
					var n := node_at(jj * nx + ii, ty, 1.0)
					if n >= 0 and di * di + dj * dj < bd:
						bd = di * di + dj * dj
						s = n
		if s < 0:
			return
	if not _step_ok:
		_build_steps()
	var st := _step
	var head := 0
	var tail := 0
	q[tail] = s; tail += 1
	d[s] = 0
	while head < tail:
		var cur := q[head]; head += 1
		var cd := d[cur] + 1
		var k := cur * 4
		var m := st[k]
		if m >= 0 and d[m] > cd:
			d[m] = cd; q[tail] = m; tail += 1
		m = st[k + 1]
		if m >= 0 and d[m] > cd:
			d[m] = cd; q[tail] = m; tail += 1
		m = st[k + 2]
		if m >= 0 and d[m] > cd:
			d[m] = cd; q[tail] = m; tail += 1
		m = st[k + 3]
		if m >= 0 and d[m] > cd:
			d[m] = cd; q[tail] = m; tail += 1
	dist = d
	queue = q


## flowFieldLayered exactly as written in zones.js (stepNode per visit). Same result as flow_field(); kept for the tests.
func flow_field_reference(tx: float, tz: float, ty := 0.0) -> void:
	if layers == 0:
		flow_field(tx, tz, ty)
		return
	var NC := nx * nz
	dist.fill(FAR)
	var c0 := nav_cell(tx, tz)
	if c0 < 0:
		return
	var s := node_at(c0, ty, 1.0)
	if s < 0:
		var bd := 1e9
		var si := c0 % nx
		var sj := c0 / nx
		for r in range(1, 6):
			if s >= 0:
				break
			for dj in range(-r, r + 1):
				for di in range(-r, r + 1):
					var ii := si + di
					var jj := sj + dj
					if ii < 0 or jj < 0 or ii >= nx or jj >= nz:
						continue
					var n := node_at(jj * nx + ii, ty, 1.0)
					if n >= 0 and di * di + dj * dj < bd:
						bd = di * di + dj * dj
						s = n
		if s < 0:
			return
	var head := 0
	var tail := 0
	queue[tail] = s; tail += 1
	dist[s] = 0
	while head < tail:
		var cur := queue[head]; head += 1
		var cc := cur % NC
		var ci := cc % nx
		var cj := cc / nx
		var cd := dist[cur] + 1
		var ch := h[cur]
		for e in 4:
			var ni := ci + (-1 if e == 0 else (1 if e == 1 else 0))
			var nj := cj + (-1 if e == 2 else (1 if e == 3 else 0))
			if ni < 0 or nj < 0 or ni >= nx or nj >= nz:
				continue
			var m := step_node(nj * nx + ni, ch)
			if m >= 0 and dist[m] > cd:
				dist[m] = cd
				queue[tail] = m; tail += 1


## zones.js Z.flowDir: direction toward the target along the flow field from (x, z); y: the robot's floor height
## (layered zones). Returns false when there is none; otherwise dir_x / dir_z hold the unit direction.
func flow_dir(x: float, z: float, y := 0.0) -> bool:
	var c := nav_cell(x, z)
	if c < 0:
		return false
	var ci := c % nx
	var cj := c / nx
	var bi := -1
	var bj := -1
	if layers > 0:
		# the step-reachable neighbour node with the least distance (a robot on a blocked node still finds its way out)
		var me := step_node(c, y)
		var hy: float = h[me] if me >= 0 else y
		var best: float = dist[me] if me >= 0 else 32767.0
		for dj in range(-1, 2):
			for di in range(-1, 2):
				if di == 0 and dj == 0:
					continue
				var ii := ci + di
				var jj := cj + dj
				if ii < 0 or jj < 0 or ii >= nx or jj >= nz:
					continue
				var k := step_node(jj * nx + ii, hy)
				if k < 0:
					continue
				if di != 0 and dj != 0 and (step_node(cj * nx + ii, hy) < 0 or step_node(jj * nx + ci, hy) < 0):
					continue   # no corner cutting
				var v: float = dist[k] + (0.4 if (di != 0 and dj != 0) else 0.0)
				if v < best:
					best = v; bi = ii; bj = jj
	else:
		var best2: float = dist[c]
		for dj in range(-1, 2):
			for di in range(-1, 2):
				if di == 0 and dj == 0:
					continue
				var ii := ci + di
				var jj := cj + dj
				if ii < 0 or jj < 0 or ii >= nx or jj >= nz:
					continue
				var k := jj * nx + ii
				if blocked[k]:
					continue
				if di != 0 and dj != 0 and (blocked[cj * nx + ii] or blocked[jj * nx + ci]):
					continue   # no corner cutting
				var v: float = dist[k] + (0.4 if (di != 0 and dj != 0) else 0.0)
				if v < best2:
					best2 = v; bi = ii; bj = jj
	if bi < 0:
		return false
	var vx := ox + (bi + 0.5) * NAV - x
	var vz := oz + (bj + 0.5) * NAV - z
	var L := sqrt(vx * vx + vz * vz)
	if L == 0.0:
		L = 1.0
	dir_x = vx / L
	dir_z = vz / L
	return true


## zones.js Z.isOpen: open ground (in layered zones: layer 0 at ground level, not a stair step or a platform top)
func is_open(x: float, z: float) -> bool:
	var c := nav_cell(x, z)
	if c < 0 or blocked[c]:
		return false
	if layers == 0:
		return true
	return h[c] - world.ground_at(x, z) < 0.05
